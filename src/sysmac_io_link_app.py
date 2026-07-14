"""Sysmac I/O Link - fast configurator GUI.

Copyright (C) 2026 Idalgizio Gomes
Based on the original Sysmac I/O Link by JoaquinDillen
(https://github.com/JoaquinDillen/sysmac-io-link-release).

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version. See LICENSE for the full text.

A clean rewrite of the configurator front-end. The original GUI built one
heavy widget row per mapping at startup, which made opening large projects
O(n^2) ("slow to open as projects grow"). This version uses a native
``ttk.Treeview`` table, which renders hundreds of rows instantly, and edits a
single selected mapping through a side panel.

It reuses the patched bridge/simulator backend unchanged and reads/writes the
same ``factoryio_sysmac_map.json`` format, so existing projects work as-is.

Run modes:
- default: launches the GUI.
- ``--bridge-mode``: runs the bridge engine in-process (used internally when the
  GUI starts the simulation as a subprocess, and matches the original app).
"""

import json
import os
import re
import subprocess
import sys
import threading
import unicodedata
import webbrowser

# Project credits shown in the About dialog. The first entry is this project's
# author/maintainer.
CREATORS = [
    ("Idalgízio Gomes — autor desta versão otimizada", "https://github.com/idalgizio-gomes"),
    ("JoaquinDillen — autor original do Sysmac I/O Link", "https://github.com/JoaquinDillen/sysmac-io-link-release"),
    ("omron_sysmac_simulator — Joseph Ryan / Simumatik (GPLv3)", "https://github.com/simumatik"),
]

# Map common (English) backend error fragments to translation keys so the popup
# can be shown in the user's language even though the bridge runs as a separate
# process and emits English.
BRIDGE_ERROR_PATTERNS = [
    ("outside ASCII", "ascii_only"),
    ("rejected command send", None),
    ("not reachable", None),
]

APP_DIR = os.path.dirname(os.path.abspath(__file__))
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

try:
    from i18n import LANGUAGES, tr
except Exception:  # pragma: no cover - fallback if i18n missing
    LANGUAGES = {"en": "English"}

    def tr(lang, key, **fmt):
        return key


DEFAULT_DATA_DIR = os.path.join(os.path.expanduser("~"), "Documents", "Sysmac IO Link")
CONFIG_NAME = "factoryio_sysmac_map.json"
GLOBALS_NAME = "global_variables.txt"
SETTINGS_PATH = os.path.join(
    os.path.expanduser("~"), ".sysmac_io_link", "app_settings.json"
)

GROUPS = ["input", "output", "memory"]
TYPES = ["bit", "byte", "short", "int", "long", "float", "double", "string"]
DIRECTIONS = ["to_sysmac", "from_sysmac"]

# Communication modes mirror the Factory I/O driver list so the choice matches
# what the user selects inside Factory I/O. The third field is the bridge
# backend that actually carries the data:
#   "sdk"    -> Factory I/O SDK shared memory (driver None)   [functional]
#   "modbus" -> Modbus TCP client to Factory's Modbus server  [functional]
#   None     -> recognised but not carried by this bridge (Factory talks that
#               protocol to a *different* controller; Omron Sysmac uses None or
#               Modbus). Shown so the list is complete and honest.
COMM_MODES = [
    ("none", "None (Factory I/O SDK nativo)", "sdk"),
    ("modbus_tcp_server", "Modbus TCP/IP Server", "modbus"),
    ("modbus_tcp_client", "Modbus TCP/IP Client", None),
    ("opc_da_ua", "OPC Client DA/UA", None),
    ("advantech", "Advantech USB 4704 & USB 4750", None),
    ("ab_logix5000", "Allen-Bradley Logix5000", None),
    ("ab_micro800", "Allen-Bradley Micro800", None),
    ("ab_micrologix", "Allen-Bradley MicroLogix", None),
    ("ab_slc505", "Allen-Bradley SLC 5/05", None),
    ("automgen", "Automgen Server", None),
    ("control_io", "Control I/O", None),
    ("mhj", "MHJ", None),
    ("siemens_logo", "Siemens LOGO!", None),
    ("siemens_s7_300400", "Siemens S7-200/300/400", None),
    ("siemens_s7_1200_1500", "Siemens S7-1200/1500", None),
    ("siemens_s7_plcsim", "Siemens S7-PLCSIM", None),
]
MODE_TO_BACKEND = {key: backend for key, _label, backend in COMM_MODES}
FUNCTIONAL_MODES = {key for key, _label, backend in COMM_MODES if backend}


# --------------------------------------------------------------------------- #
# Config persistence (compatible with the original format).
# --------------------------------------------------------------------------- #
def load_settings():
    try:
        with open(SETTINGS_PATH, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return {}


def save_settings(data):
    try:
        os.makedirs(os.path.dirname(SETTINGS_PATH), exist_ok=True)
        with open(SETTINGS_PATH, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)
    except Exception:
        pass


def default_config():
    return {
        "globals": "",
        "poll_ms": 100,
        "factory_backend": "sdk",
        "factory_modbus": {"host": "127.0.0.1", "port": 502, "unit_id": 1, "timeout_s": 1.0},
        "mappings": [],
    }


def load_config(data_dir):
    path = os.path.join(data_dir, CONFIG_NAME)
    if not os.path.exists(path):
        return default_config(), path
    with open(path, "r", encoding="utf-8-sig") as fh:
        cfg = json.load(fh)
    base = default_config()
    base.update(cfg)
    if not isinstance(base.get("mappings"), list):
        base["mappings"] = []
    if not isinstance(base.get("factory_modbus"), dict):
        base["factory_modbus"] = default_config()["factory_modbus"]
    return base, path


def save_config(data_dir, cfg):
    os.makedirs(data_dir, exist_ok=True)
    path = os.path.join(data_dir, CONFIG_NAME)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh, indent=2, ensure_ascii=True)
    return path


def has_non_ascii(text):
    for i, ch in enumerate(str(text)):
        if ord(ch) > 127:
            name = unicodedata.name(ch, "unknown")
            return f"{ch!r} (pos {i + 1}, {name}, U+{ord(ch):04X})"
    return None


# --------------------------------------------------------------------------- #
# Bridge subprocess management.
# --------------------------------------------------------------------------- #
def _process_running(*needles):
    """True if a running process's tasklist line contains ALL needles.

    Matched per line (so 'FgwGlobalFactory.exe' does not satisfy
    'factory'+'io'). Returns None if the check itself could not run.
    """
    try:
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
        out = subprocess.run(["tasklist"], capture_output=True, text=True,
                             timeout=8, creationflags=flags).stdout.lower()
    except Exception:
        return None
    needles = [n.lower() for n in needles]
    for line in out.splitlines():
        if all(n in line for n in needles):
            return True
    return False


def _factory_io_running():
    # 'Factory IO.exe' -> line contains both 'factory' and 'io'.
    r = _process_running("factory", "io")
    return True if r is None else r


def _sysmac_studio_running():
    # The PLC simulator is hosted by Sysmac Studio ('Sysmac Studio.exe').
    r = _process_running("sysmac", "studio")
    return True if r is None else r


def _run_factory_sdk_test():
    """Probe the Factory I/O SDK memory map and print a single result line.

    Used by the GUI's 'Test Factory I/O' button in SDK mode so the test really
    connects (driver None) instead of only showing a hint.
    """
    if not _factory_io_running():
        print("FACTORY_SDK_FAIL: Factory I/O is not running. Open Factory I/O, "
              "load the scene with driver 'None', and put it in RUN.", flush=True)
        sys.exit(2)
    try:
        import factoryio_sysmac_bridge as bridge
        MemoryMap, MemoryType = bridge.load_engine_io(bridge.DEFAULT_ENGINE_IO_DLL)
        inst = bridge.get_memory_map_instance(MemoryMap, retries=8, delay_ms=200)
        inst.Update()
        sample = inst.GetBit(0, MemoryType.Input).Value
        try:
            inst.Dispose()
        except Exception:
            pass
        print(f"FACTORY_SDK_OK sample_input0={sample}", flush=True)
    except Exception as exc:
        print(f"FACTORY_SDK_FAIL: {exc}", flush=True)
        sys.exit(2)


def factory_test_command():
    if getattr(sys, "frozen", False):
        return [sys.executable, "--factory-test"]
    return [sys.executable, os.path.abspath(__file__), "--factory-test"]


def _run_sysmac_test():
    """Probe the real Sysmac simulator via NexSocket and print a result line.

    A plain TCP probe to port 7000 is unreliable (the simulator is reached
    through NexSocket.dll, not a raw socket), so this actually connects.
    """
    if not _sysmac_studio_running():
        print("SYSMAC_FAIL: Sysmac Studio is not running. Open the project and "
              "run the PLC simulation.", flush=True)
        sys.exit(2)
    try:
        import factoryio_sysmac_bridge as bridge
        Sim = bridge.load_sysmac(bridge.DEFAULT_SYSMAC_SRC)
        sim = Sim()
        sim.connect()
    except Exception as exc:
        print(f"SYSMAC_FAIL: {exc}", flush=True)
        sys.exit(2)
    # Sysmac Studio can be open with the PLC simulation NOT running. The only
    # reliable proof that the simulation is actually running (and the project
    # matches) is resolving a real, published variable. If one is provided,
    # require it to resolve; otherwise fall back to a generic probe.
    probe_var = None
    if "--probe-var" in sys.argv:
        i = sys.argv.index("--probe-var")
        if i + 1 < len(sys.argv):
            probe_var = sys.argv[i + 1]
    try:
        if probe_var:
            sim.get_variable_info(probe_var)  # raises if not resolvable
            ok, detail = True, ""
        else:
            resp, _err = sim.send_command('GetVarAddrText 1 VAR://__probe__')
            ok, detail = bool(resp), ""
    except Exception as exc:
        ok, detail = False, str(exc)
    try:
        sim.disconnect()
    except Exception:
        pass
    if ok:
        print("SYSMAC_OK", flush=True)
    else:
        if detail:
            print(f"SYSMAC_FAIL: {detail}", flush=True)
        else:
            print("SYSMAC_FAIL: the Sysmac PLC simulation does not seem to be "
                  "running. Press Run in Sysmac Studio's simulator.", flush=True)
        sys.exit(2)


def sysmac_test_command(probe_var=None):
    args = ["--sysmac-test"]
    if probe_var:
        args += ["--probe-var", probe_var]
    if getattr(sys, "frozen", False):
        return [sys.executable] + args
    return [sys.executable, os.path.abspath(__file__)] + args


def bridge_command(config_path, backend):
    """Command to run the bridge engine for the given config."""
    args = ["--bridge-mode", "--config", config_path, "--factory-backend", backend, "--log"]
    if getattr(sys, "frozen", False):
        return [sys.executable] + args
    return [sys.executable, os.path.abspath(__file__)] + args


def _run_bridge_mode():
    """Run the patched bridge engine in-process.

    Mirrors the bridge's own ``__main__`` error handling so the GUI log shows a
    single clear "Bridge failed: …" line instead of a Python traceback.
    """
    import factoryio_sysmac_bridge as bridge

    # Strip the --bridge-mode flag so the bridge's own argparse is happy.
    sys.argv = [sys.argv[0]] + [a for a in sys.argv[1:] if a != "--bridge-mode"]
    try:
        bridge.main()
    except KeyboardInterrupt:
        pass
    except Exception as exc:
        print(f"Bridge failed: {exc}", flush=True)
        if os.environ.get("SYSMAC_DEBUG_TRACEBACK") == "1":
            import traceback
            traceback.print_exc()
        sys.exit(1)


# --------------------------------------------------------------------------- #
# GUI
# --------------------------------------------------------------------------- #
def run_gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    import customtkinter as ctk

    settings = load_settings()
    lang = settings.get("language", "pt")
    appearance = settings.get("appearance", "system")
    data_dir = settings.get("data_dir", DEFAULT_DATA_DIR)

    ctk.set_appearance_mode(appearance)
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.title(tr(lang, "app_title"))
    app.geometry("1080x720")
    # Keep a sensible floor; below this the responsive bars wrap instead of
    # clipping, and the edit panel stays visible.
    app.minsize(560, 560)

    state = {
        "lang": lang,
        "data_dir": data_dir,
        "config": default_config(),
        "config_path": os.path.join(data_dir, CONFIG_NAME),
        "bridge_proc": None,
        "font_size": int(settings.get("font_size", 11) or 11),
    }

    # ---- helpers -------------------------------------------------------- #
    def t(key, **fmt):
        return tr(state["lang"], key, **fmt)

    def log(msg):
        log_box.configure(state="normal")
        log_box.insert("end", msg + "\n")
        log_box.see("end")
        log_box.configure(state="disabled")

    def set_status(msg):
        status_var.set(msg)

    # Visible popups for errors/warnings (the user asked that these be shown in a
    # window, not only in the log). Each also writes to the log for history.
    def show_error(msg, title=None):
        log("[ERROR] " + msg)
        messagebox.showerror(title or t("error"), msg)

    def show_warning(msg, title=None):
        log("[WARN] " + msg)
        messagebox.showwarning(title or t("warning"), msg)

    def show_info(msg, title=None):
        messagebox.showinfo(title or t("info"), msg)

    def localize_bridge_message(line):
        """Translate a backend (English) error line to the UI language.

        The bridge runs as a separate process and emits English; the popup is
        shown by the GUI, so we map the known causes to a localized explanation
        and keep the raw technical detail underneath.
        """
        low = line.lower()
        # Variable name in quotes, if any (language-neutral detail to keep).
        m = re.search(r'"([^"]+)"', line)
        var = ("«" + m.group(1) + "»\n") if m else ""
        if "outside ascii" in low:
            return t("ascii_only")
        if "does not recognize variable" in low or "not published" in low \
                or "did not return address information" in low:
            return var + t("err_not_recognized")
        if "refused to write" in low or "invalid parameter" in low or "0105" in low \
                or "not network-writable" in low:
            return var + t("err_not_writable")
        if "returned no data" in low:
            return var + t("err_no_data")
        if "not running" in low or "does not seem to be running" in low \
                or "press run" in low:
            return t("err_sim_not_running")
        if "could not connect to the sysmac" in low or "did not respond" in low \
                or "rejected command send" in low:
            return t("err_sim_not_running")
        if "factory i/o" in low and ("not reachable" in low or "memorymap" in low or "modbus" in low):
            return t("test_factory_fail", err="")
        # No translation available -> show the raw detail (rare).
        return line

    def style_treeview():
        # Match the Treeview (native ttk) to the current light/dark mode and the
        # current zoom level (font size is user-adjustable for readability).
        mode = ctk.get_appearance_mode()
        if mode == "Dark":
            bg, fg, sel = "#2b2b2b", "#e6e6e6", "#1f6aa5"
            head_bg, head_fg = "#3a3a3a", "#ffffff"
        else:
            bg, fg, sel = "#fbfbfb", "#1a1a1a", "#3b8ed0"
            head_bg, head_fg = "#e4e4e4", "#000000"
        font_size = state["font_size"]
        row_height = max(20, font_size + 14)
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("Treeview", background=bg, foreground=fg, fieldbackground=bg,
                        rowheight=row_height, borderwidth=0, font=("Segoe UI", font_size))
        style.map("Treeview", background=[("selected", sel)], foreground=[("selected", "#ffffff")])
        style.configure("Treeview.Heading", background=head_bg, foreground=head_fg,
                        relief="flat", font=("Segoe UI", font_size + 1, "bold"))

    def apply_zoom(delta):
        state["font_size"] = max(7, min(26, state["font_size"] + delta))
        settings["font_size"] = state["font_size"]
        save_settings(settings)
        style_treeview()

    def reset_zoom():
        state["font_size"] = 11
        settings["font_size"] = 11
        save_settings(settings)
        style_treeview()

    # ---- responsive button bar ----------------------------------------- #
    class FlowBar(ctk.CTkFrame):
        """A button bar that reflows its widgets into as many rows as needed so
        nothing is ever clipped when the window is narrow (e.g. split screen)."""

        def __init__(self, master, pad=3, **kw):
            super().__init__(master, **kw)
            self._items = []
            self._pad = pad
            self._cols = 0
            self._max_cols_seen = 0
            self.bind("<Configure>", self._reflow)

        def add(self, widget):
            self._items.append(widget)
            self.after(10, lambda: self._reflow(force=True))
            return widget

        def _reflow(self, _event=None, force=False):
            if not self._items:
                return
            width = self.winfo_width()
            unit = max((w.winfo_reqwidth() for w in self._items), default=80) + 2 * self._pad
            cols = max(1, width // max(1, unit))
            cols = min(cols, len(self._items))
            if cols == self._cols and not force:
                return
            self._cols = cols
            # Only `cols` columns get weight/uniform. Critically we do NOT force a
            # larger column count, otherwise uniform columns would impose a min
            # width of cols*button and stop the window from shrinking (clipping
            # buttons in split-screen). Clear any previously-used columns.
            self._max_cols_seen = max(self._max_cols_seen, cols)
            for c in range(self._max_cols_seen + 1):
                if c < cols:
                    self.grid_columnconfigure(c, weight=1, uniform="flow")
                else:
                    self.grid_columnconfigure(c, weight=0, uniform="")
            for idx, w in enumerate(self._items):
                r, c = divmod(idx, cols)
                w.grid(row=r, column=c, sticky="ew", padx=self._pad, pady=self._pad)

    # ---- top bar -------------------------------------------------------- #
    top = ctk.CTkFrame(app)
    top.pack(fill="x", padx=10, pady=(10, 4))

    top_left = ctk.CTkFrame(top, fg_color="transparent")
    top_left.pack(side="top", fill="x")
    folder_btn = ctk.CTkButton(top_left, text=t("choose_folder"), width=130, command=lambda: choose_folder())
    folder_btn.pack(side="left", padx=4)
    folder_var = tk.StringVar(value=data_dir)
    ctk.CTkLabel(top_left, textvariable=folder_var, anchor="w").pack(side="left", padx=8, fill="x", expand=True)

    top_controls = FlowBar(top)
    top_controls.pack(side="top", fill="x", pady=(4, 0))

    # appearance + language selectors (right)
    def on_lang(choice):
        code = next((c for c, n in LANGUAGES.items() if n == choice), "en")
        state["lang"] = code
        settings["language"] = code
        save_settings(settings)
        relabel()

    def on_appearance(choice):
        mapping = {t("light"): "light", t("dark"): "dark", t("system"): "system"}
        mode = mapping.get(choice, "system")
        ctk.set_appearance_mode(mode)
        settings["appearance"] = mode
        save_settings(settings)
        style_treeview()

    lang_menu = top_controls.add(ctk.CTkOptionMenu(top_controls, values=list(LANGUAGES.values()),
                                                   command=on_lang, width=130))
    lang_menu.set(LANGUAGES.get(lang, "English"))
    appearance_menu = top_controls.add(ctk.CTkOptionMenu(
        top_controls, values=[t("light"), t("dark"), t("system")], command=on_appearance, width=120))
    appearance_menu.set({"light": t("light"), "dark": t("dark"), "system": t("system")}.get(appearance, t("system")))
    help_btn = top_controls.add(ctk.CTkButton(top_controls, text=t("menu_help"), command=lambda: show_help()))
    about_btn = top_controls.add(ctk.CTkButton(top_controls, text=t("menu_about"), command=lambda: show_about()))
    zoom_in_btn = top_controls.add(ctk.CTkButton(top_controls, text="A+", command=lambda: apply_zoom(1)))
    zoom_out_btn = top_controls.add(ctk.CTkButton(top_controls, text="A-", command=lambda: apply_zoom(-1)))

    # ---- main split (table fills, edit panel always visible) ------------ #
    body = ctk.CTkFrame(app)
    body.pack(fill="both", expand=True, padx=10, pady=4)

    # The edit/insertion panel is packed first on the right with a fixed width
    # and propagation disabled, so it can NEVER be squeezed out when the window
    # is narrow. The table takes the remaining width and scrolls horizontally.
    panel_holder = ctk.CTkFrame(body, width=290)
    panel_holder.pack(side="right", fill="y", padx=(6, 0))
    panel_holder.pack_propagate(False)

    table_frame = ctk.CTkFrame(body)
    table_frame.pack(side="left", fill="both", expand=True)
    table_header = ctk.CTkFrame(table_frame, fg_color="transparent")
    table_header.pack(fill="x", padx=8, pady=(8, 2))
    table_title = ctk.CTkLabel(table_header, text=t("mappings"), font=("Segoe UI", 14, "bold"))
    table_title.pack(side="left")
    search_var = tk.StringVar(value="")
    search_entry = ctk.CTkEntry(table_header, textvariable=search_var, width=200,
                                placeholder_text="🔎")
    search_entry.pack(side="right")
    search_var.trace_add("write", lambda *_: refresh_table())

    columns = ("idx", "direction", "group", "type", "address", "sysmac")
    tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="extended")
    for col, w in zip(columns, (40, 170, 90, 70, 80, 200)):
        tree.column(col, width=w, anchor="w")

    def set_headings():
        tree.heading("idx", text="#")
        tree.heading("direction", text=t("direction"))
        tree.heading("group", text=t("group"))
        tree.heading("type", text=t("type"))
        tree.heading("address", text=t("address"))
        tree.heading("sysmac", text=t("sysmac_name"))

    set_headings()
    vsb = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
    hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
    vsb.pack(side="right", fill="y", pady=8)
    hsb.pack(side="bottom", fill="x", padx=(8, 0))
    tree.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)

    # Ctrl + mouse wheel zooms the table font.
    def _on_ctrl_wheel(event):
        apply_zoom(1 if event.delta > 0 else -1)
        return "break"
    tree.bind("<Control-MouseWheel>", _on_ctrl_wheel)
    app.bind("<Control-plus>", lambda e: apply_zoom(1))
    app.bind("<Control-minus>", lambda e: apply_zoom(-1))
    app.bind("<Control-0>", lambda e: reset_zoom())
    # Press Delete (with rows selected in the table) to remove them.
    tree.bind("<Delete>", lambda e: delete_mapping())
    app.bind("<Control-a>", lambda e: (tree.selection_set(tree.get_children()), "break")[1])

    # --- edit panel (always-visible, fixed width) --- #
    panel = ctk.CTkScrollableFrame(panel_holder, label_text=t("settings"))
    panel.pack(fill="both", expand=True)

    edit_title = ctk.CTkLabel(panel, text=t("mappings"), font=("Segoe UI", 13, "bold"))
    edit_title.pack(anchor="w", pady=(4, 6))

    dir_label = ctk.CTkLabel(panel, text=t("direction"))
    dir_label.pack(anchor="w")
    dir_var = tk.StringVar(value="to_sysmac")
    dir_menu = ctk.CTkOptionMenu(panel, values=DIRECTIONS, variable=dir_var, width=220)
    dir_menu.pack(anchor="w", pady=(0, 6))

    group_label = ctk.CTkLabel(panel, text=t("group"))
    group_label.pack(anchor="w")
    group_var = tk.StringVar(value="input")

    def on_group_change(choice):
        # Intuitive default: Factory inputs are sensors read into Sysmac;
        # Factory outputs are actuators driven from Sysmac. Only fires on a
        # real user selection (not when a row is loaded into the form).
        if choice == "input":
            dir_var.set("to_sysmac")
        elif choice == "output":
            dir_var.set("from_sysmac")

    group_menu = ctk.CTkOptionMenu(panel, values=GROUPS, variable=group_var,
                                   command=on_group_change, width=220)
    group_menu.pack(anchor="w", pady=(0, 6))

    type_label = ctk.CTkLabel(panel, text=t("type"))
    type_label.pack(anchor="w")
    type_var = tk.StringVar(value="bit")
    type_menu = ctk.CTkOptionMenu(panel, values=TYPES, variable=type_var, width=220)
    type_menu.pack(anchor="w", pady=(0, 6))

    addr_label = ctk.CTkLabel(panel, text=t("address"))
    addr_label.pack(anchor="w")
    addr_var = tk.StringVar(value="0")
    addr_entry = ctk.CTkEntry(panel, textvariable=addr_var, width=220)
    addr_entry.pack(anchor="w", pady=(0, 6))

    name_label = ctk.CTkLabel(panel, text=t("sysmac_name"))
    name_label.pack(anchor="w")
    name_var = tk.StringVar(value="")
    name_entry = ctk.CTkEntry(panel, textvariable=name_var, width=220)
    name_entry.pack(anchor="w", pady=(0, 8))

    btn_row = ctk.CTkFrame(panel, fg_color="transparent")
    btn_row.pack(anchor="w", fill="x")
    add_btn = ctk.CTkButton(btn_row, text=t("add"), width=70, command=lambda: add_mapping())
    add_btn.pack(side="left", padx=2)
    update_btn = ctk.CTkButton(btn_row, text=t("update"), width=80, command=lambda: update_mapping())
    update_btn.pack(side="left", padx=2)
    delete_btn = ctk.CTkButton(btn_row, text=t("delete"), width=70, fg_color="#b04a4a",
                               hover_color="#923c3c", command=lambda: delete_mapping())
    delete_btn.pack(side="left", padx=2)

    confirm_del_var = tk.BooleanVar(value=bool(settings.get("confirm_delete", True)))
    def _on_confirm_toggle():
        settings["confirm_delete"] = bool(confirm_del_var.get())
        save_settings(settings)
    confirm_del_chk = ctk.CTkCheckBox(panel, text=t("confirm_before_delete"),
                                      variable=confirm_del_var, command=_on_confirm_toggle)
    confirm_del_chk.pack(anchor="w", pady=(6, 0))
    multi_hint = ctk.CTkLabel(panel, text=t("multi_select_hint"), text_color="#3b8ed0",
                              wraplength=250, justify="left", font=("Segoe UI", 10))
    multi_hint.pack(anchor="w", pady=(2, 0))

    # --- settings (right, below edit) --- #
    sep = ctk.CTkLabel(panel, text="── " + t("settings") + " ──")
    sep.pack(anchor="w", pady=(12, 4))

    backend_label = ctk.CTkLabel(panel, text=t("backend"))
    backend_label.pack(anchor="w")
    backend_var = tk.StringVar(value="none")
    backend_menu = ctk.CTkOptionMenu(panel, values=[lbl for _k, lbl, _b in COMM_MODES],
                                     command=lambda *_: on_backend_change(), width=250,
                                     dynamic_resizing=False)
    backend_menu.pack(anchor="w", pady=(0, 6))
    driver_hint = ctk.CTkLabel(panel, text="", text_color="#3b8ed0", wraplength=220, justify="left")
    driver_hint.pack(anchor="w", pady=(0, 6))

    poll_label = ctk.CTkLabel(panel, text=t("poll_ms"))
    poll_label.pack(anchor="w")
    poll_var = tk.StringVar(value="100")
    poll_entry = ctk.CTkEntry(panel, textvariable=poll_var, width=220)
    poll_entry.pack(anchor="w", pady=(0, 6))

    globals_label = ctk.CTkLabel(panel, text=t("globals_file"))
    globals_label.pack(anchor="w")
    globals_var = tk.StringVar(value="")
    globals_entry = ctk.CTkEntry(panel, textvariable=globals_var, width=220)
    globals_entry.pack(anchor="w", pady=(0, 2))
    globals_btn = ctk.CTkButton(panel, text=t("import_globals"), width=220, command=lambda: import_globals())
    globals_btn.pack(anchor="w", pady=(0, 2))
    paste_globals_btn = ctk.CTkButton(panel, text=t("paste_globals"), width=220, command=lambda: paste_globals())
    paste_globals_btn.pack(anchor="w", pady=(0, 6))

    mh_label = ctk.CTkLabel(panel, text=t("modbus_host"))
    mh_label.pack(anchor="w")
    mhost_var = tk.StringVar(value="127.0.0.1")
    ctk.CTkEntry(panel, textvariable=mhost_var, width=220).pack(anchor="w", pady=(0, 4))
    mp_label = ctk.CTkLabel(panel, text=t("modbus_port"))
    mp_label.pack(anchor="w")
    mport_var = tk.StringVar(value="502")
    ctk.CTkEntry(panel, textvariable=mport_var, width=220).pack(anchor="w", pady=(0, 6))

    # ---- bottom: simulation controls (always visible) + actions + log -- #
    # Start/Stop live in their own always-visible bar so they can never be
    # clipped, regardless of window width.
    sim_bar = FlowBar(app)
    sim_bar.pack(fill="x", padx=10, pady=(4, 0))
    start_btn = sim_bar.add(ctk.CTkButton(sim_bar, text=t("start_bridge"), fg_color="#2e8b57",
                                          hover_color="#256f46", height=36, command=lambda: start_bridge()))
    stop_btn = sim_bar.add(ctk.CTkButton(sim_bar, text=t("stop_bridge"), fg_color="#b04a4a",
                                         hover_color="#923c3c", height=36, command=lambda: stop_bridge()))

    actions = FlowBar(app)
    actions.pack(fill="x", padx=10, pady=(2, 2))
    save_btn = actions.add(ctk.CTkButton(actions, text=t("save"), command=lambda: do_save()))
    reload_btn = actions.add(ctk.CTkButton(actions, text=t("reload"), command=lambda: do_reload()))
    csv_btn = actions.add(ctk.CTkButton(actions, text=t("import_csv"), command=lambda: import_csv()))
    export_csv_btn = actions.add(ctk.CTkButton(actions, text=t("export_csv"), command=lambda: export_csv()))
    test_sysmac_btn = actions.add(ctk.CTkButton(actions, text=t("test_sysmac"), command=lambda: test_sysmac()))
    test_factory_btn = actions.add(ctk.CTkButton(actions, text=t("test_factory"), command=lambda: test_factory()))

    log_box = ctk.CTkTextbox(app, height=140)
    log_box.pack(fill="both", expand=False, padx=10, pady=(2, 4))
    log_box.configure(state="disabled")

    status_var = tk.StringVar(value=t("ready"))
    status = ctk.CTkLabel(app, textvariable=status_var, anchor="w")
    status.pack(fill="x", padx=12, pady=(0, 8))

    # ---- behaviour ------------------------------------------------------ #
    def mode_key_from_label(label):
        for key, lbl, _backend in COMM_MODES:
            if lbl == label:
                return key
        return "none"

    def label_from_mode_key(key):
        for k, lbl, _backend in COMM_MODES:
            if k == key:
                return lbl
        return COMM_MODES[0][1]

    def backend_for_label(label):
        return MODE_TO_BACKEND.get(mode_key_from_label(label))

    def on_backend_change():
        backend = backend_for_label(backend_menu.get())
        if backend == "modbus":
            driver_hint.configure(text=t("driver_hint_modbus"))
        elif backend == "sdk":
            driver_hint.configure(text=t("driver_hint_sdk"))
        else:
            driver_hint.configure(text=t("comm_help") + ": " +
                                  backend_menu.get() + " — " + t("driver_not_bridged"))

    def refresh_table():
        tree.delete(*tree.get_children())
        query = search_var.get().strip().lower()
        mappings = state["config"]["mappings"]
        # Count Factory I/O targets so duplicates (a common source of silent
        # conflicts in large projects) can be flagged.
        seen = {}
        for m in mappings:
            f = m.get("factoryio", {})
            seen[(f.get("group"), f.get("type"), f.get("address"))] = \
                seen.get((f.get("group"), f.get("type"), f.get("address")), 0) + 1
        shown = 0
        for i, m in enumerate(mappings, start=1):
            f = m.get("factoryio", {})
            name = m.get("sysmac", {}).get("name", "?")
            if query:
                hay = "%s %s %s %s %s" % (m.get("direction", ""), f.get("group", ""),
                                         f.get("type", ""), f.get("address", ""), name)
                if query not in hay.lower():
                    continue
            key = (f.get("group"), f.get("type"), f.get("address"))
            tags = ("dup",) if seen.get(key, 0) > 1 else ()
            tree.insert("", "end", iid=str(i - 1), tags=tags, values=(
                i,
                t(m.get("direction", "to_sysmac")),
                f.get("group", "?"),
                f.get("type", "?"),
                f.get("address", "?"),
                name,
            ))
            shown += 1
        tree.tag_configure("dup", background="#7a4a1a", foreground="#ffd9a0")
        total = len(mappings)
        label = t("mappings") + "  (" + t("count_mappings", n=total) + ")"
        if query and shown != total:
            label += f"  ·  {shown}/{total}"
        table_title.configure(text=label)

    def load_into_form(m):
        f = m.get("factoryio", {})
        dir_var.set(m.get("direction", "to_sysmac"))
        group_var.set(f.get("group", "input"))
        type_var.set(f.get("type", "bit"))
        addr_var.set(str(f.get("address", 0)))
        name_var.set(m.get("sysmac", {}).get("name", ""))

    def on_select(_event=None):
        sel = tree.selection()
        # Only mirror a single selection into the edit form; with multiple
        # rows selected the form is left alone (multi-delete use-case).
        if len(sel) != 1:
            return
        idx = int(sel[0])
        if 0 <= idx < len(state["config"]["mappings"]):
            load_into_form(state["config"]["mappings"][idx])

    tree.bind("<<TreeviewSelect>>", on_select)

    def form_to_mapping():
        name = name_var.get().strip()
        if not name:
            messagebox.showerror(t("error"), t("name_required"))
            return None
        issue = has_non_ascii(name)
        if issue:
            messagebox.showerror(t("error"), t("ascii_only") + "\n" + issue)
            return None
        try:
            addr = int(addr_var.get())
            assert addr >= 0
        except Exception:
            messagebox.showerror(t("error"), t("addr_int"))
            return None
        return {
            "direction": dir_var.get(),
            "factoryio": {"group": group_var.get(), "type": type_var.get(), "address": addr},
            "sysmac": {"name": name},
        }

    def add_mapping():
        m = form_to_mapping()
        if m:
            state["config"]["mappings"].append(m)
            refresh_table()
            set_status(t("count_mappings", n=len(state["config"]["mappings"])))

    def update_mapping():
        sel = tree.selection()
        if not sel:
            messagebox.showwarning(t("warning"), t("select_row"))
            return
        m = form_to_mapping()
        if m:
            state["config"]["mappings"][int(sel[0])] = m
            refresh_table()
            tree.selection_set(sel[0])

    def delete_mapping():
        sel = tree.selection()
        if not sel:
            show_warning(t("select_row"))
            return
        idxs = sorted((int(s) for s in sel), reverse=True)
        if confirm_del_var.get() and not messagebox.askyesno(
                t("delete"), t("confirm_delete_n", n=len(idxs))):
            return
        for i in idxs:  # delete high-to-low so indices stay valid
            if 0 <= i < len(state["config"]["mappings"]):
                del state["config"]["mappings"][i]
        refresh_table()
        set_status(t("count_mappings", n=len(state["config"]["mappings"])))

    def collect_config():
        cfg = state["config"]
        cfg["globals"] = globals_var.get().strip()
        try:
            cfg["poll_ms"] = max(20, int(poll_var.get()))
        except Exception:
            cfg["poll_ms"] = 100
        mode = mode_key_from_label(backend_menu.get())
        cfg["factory_driver"] = mode
        cfg["factory_backend"] = MODE_TO_BACKEND.get(mode) or "sdk"
        try:
            cfg["factory_modbus"]["host"] = mhost_var.get().strip() or "127.0.0.1"
            cfg["factory_modbus"]["port"] = int(mport_var.get())
        except Exception:
            pass
        return cfg

    def fill_settings_form():
        cfg = state["config"]
        globals_var.set(cfg.get("globals", ""))
        poll_var.set(str(cfg.get("poll_ms", 100)))
        # Prefer the saved UI driver; fall back to inferring from the backend.
        mode = cfg.get("factory_driver")
        if not mode:
            mode = "modbus_tcp_server" if cfg.get("factory_backend") == "modbus" else "none"
        backend_menu.set(label_from_mode_key(mode))
        mb = cfg.get("factory_modbus", {})
        mhost_var.set(str(mb.get("host", "127.0.0.1")))
        mport_var.set(str(mb.get("port", 502)))
        on_backend_change()

    def do_load(folder):
        try:
            cfg, path = load_config(folder)
        except Exception as exc:
            show_error(t("err_op") + "\n\n" + str(exc))
            return
        state["config"] = cfg
        state["config_path"] = path
        state["data_dir"] = folder
        folder_var.set(folder)
        # default globals to the file in the folder if present and unset
        if not cfg.get("globals"):
            gp = os.path.join(folder, GLOBALS_NAME)
            if os.path.exists(gp):
                cfg["globals"] = gp
        refresh_table()
        fill_settings_form()
        set_status(t("loaded_folder", n=len(cfg["mappings"]), path=folder))
        log(t("loaded_folder", n=len(cfg["mappings"]), path=folder))

    def choose_folder():
        folder = filedialog.askdirectory(initialdir=state["data_dir"])
        if folder:
            settings["data_dir"] = folder
            save_settings(settings)
            do_load(folder)

    def do_reload():
        do_load(state["data_dir"])

    def do_save():
        cfg = collect_config()
        try:
            path = save_config(state["data_dir"], cfg)
        except Exception as exc:
            show_error(t("err_op") + "\n\n" + str(exc))
            return
        state["config_path"] = path
        set_status(t("saved"))
        log(t("saved") + " -> " + path)

    def import_globals():
        path = filedialog.askopenfilename(
            initialdir=state["data_dir"], filetypes=[("Globals", "*.txt *.csv *.tsv"), ("All", "*.*")]
        )
        if path:
            globals_var.set(path)
            set_status(t("globals_set", path=path))

    def import_csv():
        import csv
        path = filedialog.askopenfilename(filetypes=[("CSV", "*.csv"), ("All", "*.*")])
        if not path:
            return
        # Importing REPLACES the current mappings (ask first if there are any).
        existing = len(state["config"]["mappings"])
        if existing and not messagebox.askyesno(
                t("import_csv"), t("import_replace_confirm", n=existing)):
            return
        new_maps = []
        try:
            with open(path, "r", encoding="utf-8-sig", newline="") as fh:
                for row in csv.DictReader(fh):
                    name = (row.get("sysmac") or row.get("name") or "").strip()
                    if not name:
                        continue
                    new_maps.append({
                        "direction": (row.get("direction") or "to_sysmac").strip(),
                        "factoryio": {
                            "group": (row.get("group") or "input").strip(),
                            "type": (row.get("type") or "bit").strip(),
                            "address": int(row.get("address") or 0),
                        },
                        "sysmac": {"name": name},
                    })
        except Exception as exc:
            show_error(t("err_op") + "\n\n" + str(exc))
            return
        state["config"]["mappings"] = new_maps
        refresh_table()
        set_status(t("csv_imported", n=len(new_maps)))

    def export_csv():
        import csv
        path = filedialog.asksaveasfilename(
            initialdir=state["data_dir"], defaultextension=".csv",
            initialfile="sysmac_mappings.csv", filetypes=[("CSV", "*.csv")]
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8", newline="") as fh:
                writer = csv.writer(fh)
                writer.writerow(["direction", "group", "type", "address", "sysmac"])
                for m in state["config"]["mappings"]:
                    f = m.get("factoryio", {})
                    writer.writerow([
                        m.get("direction", "to_sysmac"),
                        f.get("group", ""), f.get("type", ""), f.get("address", ""),
                        m.get("sysmac", {}).get("name", ""),
                    ])
        except Exception as exc:
            show_error(t("err_op") + "\n\n" + str(exc))
            return
        set_status(t("exported_csv", n=len(state["config"]["mappings"]), path=path))
        log(t("exported_csv", n=len(state["config"]["mappings"]), path=path))

    def paste_globals():
        # Re-creates the old workflow: a window where you paste the exported
        # globals text; it is saved as the globals file in the data folder.
        win = ctk.CTkToplevel(app)
        win.title(t("paste_globals_title"))
        win.geometry("640x460")
        win.transient(app)
        ctk.CTkLabel(win, text=t("paste_globals_hint"), wraplength=600, justify="left").pack(
            anchor="w", padx=12, pady=(12, 6))
        box = ctk.CTkTextbox(win, height=320)
        box.pack(fill="both", expand=True, padx=12, pady=6)
        box.focus_set()

        def save_pasted():
            text = box.get("1.0", "end").strip()
            if not text:
                win.destroy()
                return
            os.makedirs(state["data_dir"], exist_ok=True)
            gp = os.path.join(state["data_dir"], GLOBALS_NAME)
            try:
                with open(gp, "w", encoding="utf-8") as fh:
                    fh.write(text + "\n")
            except Exception as exc:
                show_error(t("err_op") + "\n\n" + str(exc))
                return
            globals_var.set(gp)
            set_status(t("globals_set", path=gp))
            log(t("globals_set", path=gp))
            win.destroy()

        row = ctk.CTkFrame(win, fg_color="transparent")
        row.pack(fill="x", padx=12, pady=(0, 12))
        ctk.CTkButton(row, text=t("save"), command=save_pasted).pack(side="right", padx=4)
        ctk.CTkButton(row, text=t("close"), fg_color="gray", command=win.destroy).pack(side="right", padx=4)
        win.after(120, win.lift)

    def _socket_probe(host, port, timeout=2.0):
        import socket
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        try:
            s.connect((host, int(port)))
            return True, None
        except Exception as exc:
            return False, str(exc)
        finally:
            s.close()

    def test_sysmac():
        maps = state["config"].get("mappings", [])
        probe_var = maps[0]["sysmac"]["name"] if maps else None
        def work():
            try:
                creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
                res = subprocess.run(sysmac_test_command(probe_var), capture_output=True, text=True,
                                     timeout=25, creationflags=creationflags)
                out = (res.stdout or "") + (res.stderr or "")
                if any("SYSMAC_OK" in ln for ln in out.splitlines()):
                    app.after(0, set_status, t("test_sysmac_ok"))
                    app.after(0, show_info, t("test_sysmac_ok"))
                else:
                    fail = next((ln for ln in out.splitlines() if "SYSMAC_FAIL" in ln), out)
                    detail = fail.replace("SYSMAC_FAIL:", "").strip()[:400] or out.strip()[:400]
                    app.after(0, show_error, localize_bridge_message(detail))
            except subprocess.TimeoutExpired:
                app.after(0, show_error, t("test_sysmac_fail",
                          err="NexSocket / Sysmac PLC Simulator did not respond. "
                              "Make sure the PLC simulation is running in Sysmac Studio."))
            except Exception as exc:
                app.after(0, show_error, t("test_sysmac_fail", err=str(exc)))
        threading.Thread(target=work, daemon=True).start()

    def test_factory():
        backend = backend_for_label(backend_menu.get())
        if backend is None:
            show_warning(backend_menu.get() + " — " + t("driver_not_bridged"))
            return
        def work():
            if backend == "modbus":
                ok, err = _socket_probe(mhost_var.get() or "127.0.0.1", mport_var.get() or 502)
                if ok:
                    set_status(t("test_factory_ok", mode="Modbus TCP"))
                    log(t("test_factory_ok", mode="Modbus TCP"))
                else:
                    app.after(0, show_error, t("err_factory_not_running"))
            else:
                # SDK mode: actually probe the Factory I/O memory map (driver
                # None) via a short-lived subprocess, so the user gets a real
                # pass/fail instead of only a reminder.
                log(t("driver_hint_sdk"))
                try:
                    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
                    res = subprocess.run(factory_test_command(), capture_output=True, text=True,
                                         timeout=20, creationflags=creationflags)
                    out = (res.stdout or "") + (res.stderr or "")
                    ok_line = next((ln for ln in out.splitlines() if "FACTORY_SDK_OK" in ln), None)
                    fail_line = next((ln for ln in out.splitlines() if "FACTORY_SDK_FAIL" in ln), None)
                    if ok_line:
                        app.after(0, set_status, t("test_factory_ok", mode="SDK / None"))
                        app.after(0, show_info, t("test_factory_ok", mode="SDK / None"))
                    else:
                        detail = (fail_line or out)
                        if "not running" in detail.lower():
                            app.after(0, show_error, t("err_factory_not_running"))
                        else:
                            app.after(0, show_error, t("test_factory_fail", err=detail.strip()[:300]))
                except Exception as exc:
                    app.after(0, show_error, t("err_factory_not_running"))
        threading.Thread(target=work, daemon=True).start()

    def start_bridge():
        if state["bridge_proc"] and state["bridge_proc"].poll() is None:
            log(t("bridge_running"))
            return
        cfg = collect_config()
        backend = MODE_TO_BACKEND.get(cfg.get("factory_driver", "none"))
        if backend is None:
            show_warning(label_from_mode_key(cfg.get("factory_driver", "none")) + " — " +
                         t("driver_not_bridged"))
            return
        if not cfg.get("mappings"):
            show_warning(t("count_mappings", n=0))
            return
        path = save_config(state["data_dir"], cfg)
        state["config_path"] = path
        cmd = bridge_command(path, backend)
        log("> " + " ".join(cmd))
        try:
            creationflags = 0
            if os.name == "nt":
                creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            proc = subprocess.Popen(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, bufsize=1, creationflags=creationflags,
            )
        except Exception as exc:
            show_error(t("err_op") + "\n\n" + str(exc))
            return
        state["bridge_proc"] = proc
        set_status(t("bridge_running"))

        def localize_log_line(clean):
            """Translate known English bridge stdout lines so the log stays in
            one language. Data lines (values) are left as-is."""
            low = clean.lower()
            if "set the i/o driver to 'none'" in low:
                return "→ " + t("driver_hint_sdk")
            if "modbus tcp/ip server" in low and "driver" in low:
                return "→ " + t("driver_hint_modbus")
            return clean

        def pump():
            for line in proc.stdout:
                clean = line.rstrip()
                if not clean:
                    continue
                # A failure: show ONE localized popup and log only the localized
                # line (never the raw English one -> no duplicate languages).
                if clean.startswith("Bridge failed:") or clean.startswith("Bridge mode failed:"):
                    detail = clean.split(":", 1)[1].strip() if ":" in clean else clean
                    app.after(0, lambda d=detail: show_error(localize_bridge_message(d),
                                                             title=t("bridge_error_title")))
                else:
                    app.after(0, log, localize_log_line(clean))
            app.after(0, set_status, t("bridge_stopped"))
        threading.Thread(target=pump, daemon=True).start()

    def stop_bridge():
        proc = state["bridge_proc"]
        if proc and proc.poll() is None:
            try:
                proc.terminate()
            except Exception:
                pass
        state["bridge_proc"] = None
        set_status(t("bridge_stopped"))
        log(t("bridge_stopped"))

    # ---- About / Help dialogs ------------------------------------------ #
    def _open_dialog(title, body, with_creators=False):
        win = ctk.CTkToplevel(app)
        win.title(title)
        win.geometry("620x520")
        win.transient(app)
        ctk.CTkLabel(win, text=title, font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=16, pady=(14, 4))
        box = ctk.CTkTextbox(win, wrap="word")
        box.pack(fill="both", expand=True, padx=16, pady=8)
        box.insert("1.0", body)
        box.configure(state="disabled")
        if with_creators:
            creators = ctk.CTkFrame(win, fg_color="transparent")
            creators.pack(fill="x", padx=16, pady=(0, 6))
            ctk.CTkLabel(creators, text=t("creators") + ":", font=("Segoe UI", 12, "bold")).pack(anchor="w")
            for name, url in CREATORS:
                rowf = ctk.CTkFrame(creators, fg_color="transparent")
                rowf.pack(fill="x", pady=2)
                ctk.CTkLabel(rowf, text=name, anchor="w").pack(side="left")
                ctk.CTkButton(rowf, text=t("open_github"), width=110,
                              command=lambda u=url: webbrowser.open(u)).pack(side="right")
        ctk.CTkButton(win, text=t("close"), command=win.destroy).pack(pady=(0, 12))
        win.after(120, win.lift)

    def show_help():
        _open_dialog(t("help_title"), t("help_body"))

    def show_about():
        _open_dialog(t("about_title"), t("about_body"), with_creators=True)

    # ---- relabel (language switch) ------------------------------------- #
    def relabel():
        app.title(t("app_title"))
        folder_btn.configure(text=t("choose_folder"))
        table_title.configure(text=t("mappings"))
        edit_title.configure(text=t("mappings"))
        dir_label.configure(text=t("direction"))
        group_label.configure(text=t("group"))
        type_label.configure(text=t("type"))
        addr_label.configure(text=t("address"))
        name_label.configure(text=t("sysmac_name"))
        add_btn.configure(text=t("add"))
        update_btn.configure(text=t("update"))
        delete_btn.configure(text=t("delete"))
        sep.configure(text="── " + t("settings") + " ──")
        backend_label.configure(text=t("backend"))
        poll_label.configure(text=t("poll_ms"))
        globals_label.configure(text=t("globals_file"))
        globals_btn.configure(text=t("import_globals"))
        paste_globals_btn.configure(text=t("paste_globals"))
        mh_label.configure(text=t("modbus_host"))
        mp_label.configure(text=t("modbus_port"))
        save_btn.configure(text=t("save"))
        reload_btn.configure(text=t("reload"))
        csv_btn.configure(text=t("import_csv"))
        export_csv_btn.configure(text=t("export_csv"))
        test_sysmac_btn.configure(text=t("test_sysmac"))
        test_factory_btn.configure(text=t("test_factory"))
        start_btn.configure(text=t("start_bridge"))
        stop_btn.configure(text=t("stop_bridge"))
        help_btn.configure(text=t("menu_help"))
        about_btn.configure(text=t("menu_about"))
        confirm_del_chk.configure(text=t("confirm_before_delete"))
        multi_hint.configure(text=t("multi_select_hint"))
        appearance_menu.configure(values=[t("light"), t("dark"), t("system")])
        # Also update the CURRENT shown value to the new language.
        _mode = settings.get("appearance", "system")
        appearance_menu.set({"light": t("light"), "dark": t("dark"),
                             "system": t("system")}.get(_mode, t("system")))
        lang_menu.set(LANGUAGES.get(state["lang"], "English"))
        panel.configure(label_text=t("settings"))
        set_headings()
        on_backend_change()
        refresh_table()

    def on_close():
        stop_bridge()
        app.destroy()

    app.protocol("WM_DELETE_WINDOW", on_close)

    style_treeview()

    stress = int(os.environ.get("SYSMAC_STRESS", "0") or "0")
    if stress > 0:
        # Generate N synthetic mappings to test scaling without touching real data.
        import time as _time
        _t0 = _time.time()
        state["config"] = default_config()
        for i in range(stress):
            state["config"]["mappings"].append({
                "direction": "to_sysmac" if i % 2 == 0 else "from_sysmac",
                "factoryio": {"group": GROUPS[i % 3], "type": TYPES[i % len(TYPES)], "address": i},
                "sysmac": {"name": f"VAR_{i:04d}"},
            })
        refresh_table()
        fill_settings_form()
        _dt = _time.time() - _t0
        print(f"STRESS: built {stress} rows in {_dt:.2f}s treeview_rows={len(tree.get_children())}", flush=True)
    else:
        do_load(state["data_dir"])

    if os.environ.get("SYSMAC_SELFTEST") or stress > 0:
        n = len(state["config"]["mappings"])
        rows = len(tree.get_children())
        print(f"SELFTEST: mappings={n} treeview_rows={rows} mem_peak_mb={_peak_working_set_mb():.1f}", flush=True)

        narrow = os.environ.get("SYSMAC_NARROW")
        if narrow:
            # Verify critical widgets stay visible and within bounds when the
            # window is narrow (split-screen scenario).
            app.geometry(f"{narrow}x720")

            def _check():
                app.update_idletasks()
                app.update()
                w = app.winfo_width()
                def vis(widget):
                    try:
                        if not widget.winfo_viewable() or widget.winfo_width() <= 1:
                            return False
                        right = widget.winfo_rootx() - app.winfo_rootx() + widget.winfo_width()
                        return right <= w + 2  # not clipped past the right edge
                    except Exception:
                        return False
                print("NARROW width=%d start=%s stop=%s panel=%s add=%s update=%s" % (
                    w, vis(start_btn), vis(stop_btn), vis(panel), vis(add_btn),
                    vis(update_btn)), flush=True)
                app.destroy()
            app.after(1200, _check)
        else:
            ms = int(os.environ.get("SYSMAC_SELFTEST", "1200") or "1200")
            app.after(ms, app.destroy)

    app.mainloop()


def _peak_working_set_mb():
    """Peak working-set (RAM) of this process in MB, via Windows PSAPI."""
    try:
        import ctypes
        from ctypes import wintypes

        class PMC(ctypes.Structure):
            _fields_ = [
                ("cb", wintypes.DWORD),
                ("PageFaultCount", wintypes.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
            ]

        counters = PMC()
        counters.cb = ctypes.sizeof(PMC)
        handle = ctypes.windll.kernel32.GetCurrentProcess()
        fn = None
        try:
            fn = ctypes.windll.kernel32.K32GetProcessMemoryInfo
        except Exception:
            try:
                fn = ctypes.windll.psapi.GetProcessMemoryInfo
            except Exception:
                fn = None
        if fn is not None:
            fn.argtypes = [wintypes.HANDLE, ctypes.POINTER(PMC), wintypes.DWORD]
            fn.restype = wintypes.BOOL
            if fn(handle, ctypes.byref(counters), counters.cb):
                return counters.PeakWorkingSetSize / (1024 * 1024)
    except Exception:
        pass
    return 0.0


def main():
    if "--bridge-mode" in sys.argv:
        _run_bridge_mode()
        return
    if "--factory-test" in sys.argv:
        _run_factory_sdk_test()
        return
    if "--sysmac-test" in sys.argv:
        _run_sysmac_test()
        return
    run_gui()


if __name__ == "__main__":
    try:
        import multiprocessing
        multiprocessing.freeze_support()
    except Exception:
        pass
    main()
