"""Sysmac I/O Link - bridge engine (Factory I/O <-> Sysmac PLC simulator).

Copyright (C) 2026 Idalgizio Gomes
Based on the original Sysmac I/O Link by JoaquinDillen
(https://github.com/JoaquinDillen/sysmac-io-link-release).

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version. See LICENSE for the full text.

Changes in this version vs. the original bridge:
- Only mapped variables are resolved at startup (was: every exported
  global), which removes most of the round-trips that made large
  projects slow to start.
- Writes to Sysmac/Factory I/O are skipped when the value has not
  changed since the last cycle (was: written every cycle regardless).
- The SDK MemoryMap.Update() call is skipped when the bridge has no
  `to_sysmac` mappings, and skipped a second time per cycle when
  nothing changed.
- Default poll interval raised 50ms -> 100ms (min 10ms -> 20ms) to
  reduce idle CPU without adding perceptible latency.
- `--log` reuses the values already read/written in the main cycle
  instead of re-reading everything a second time.
"""

import argparse
import json
import os
import socket
import struct
import sys
import time
import unicodedata

BASE_DIR = os.path.dirname(__file__)

DEFAULT_ENGINE_IO_DLL = os.path.join(
    BASE_DIR,
    "factoryio-sdk-master",
    "factoryio-sdk-master",
    "lib",
    "Engine IO.dll",
)
DEFAULT_SYSMAC_SRC = os.path.join(
    BASE_DIR,
    "omron_sysmac_simulator-main",
    "src",
)
DEFAULT_CONFIG_PATH = os.path.join(BASE_DIR, "config", "factoryio_sysmac_map.json")
DEFAULT_GLOBALS_PATH = os.path.join(BASE_DIR, "omron_sysmac_simulator-main", "global_variables.txt")

MEMORY_TYPE_MAP = {
    "input": "Input",
    "output": "Output",
    "memory": "Memory",
}

GETTER_MAP = {
    "bit": "GetBit",
    "byte": "GetByte",
    "short": "GetShort",
    "int": "GetInt",
    "long": "GetLong",
    "float": "GetFloat",
    "double": "GetDouble",
    "string": "GetString",
    "datetime": "GetDateTime",
    "timespan": "GetTimeSpan",
}


class ModbusTcpClient:
    def __init__(self, host, port=502, unit_id=1, timeout_s=1.0):
        self.host = host
        self.port = int(port)
        self.unit_id = int(unit_id)
        self.timeout_s = float(timeout_s)
        self.sock = None
        self._tid = 1

    def connect(self):
        if self.sock:
            return
        self.sock = socket.create_connection((self.host, self.port), timeout=self.timeout_s)
        self.sock.settimeout(self.timeout_s)

    def close(self):
        if self.sock:
            try:
                self.sock.close()
            except Exception:
                pass
            self.sock = None

    def _next_tid(self):
        self._tid = (self._tid + 1) & 0xFFFF
        if self._tid == 0:
            self._tid = 1
        return self._tid

    def _recv_exact(self, n):
        chunks = []
        remaining = n
        while remaining > 0:
            chunk = self.sock.recv(remaining)
            if not chunk:
                raise ConnectionError("Modbus TCP connection closed")
            chunks.append(chunk)
            remaining -= len(chunk)
        return b"".join(chunks)

    def _request(self, pdu):
        if not self.sock:
            self.connect()
        tid = self._next_tid()
        mbap = struct.pack(">HHHB", tid, 0, len(pdu) + 1, self.unit_id)
        self.sock.sendall(mbap + pdu)
        header = self._recv_exact(7)
        r_tid, _pid, length, _uid = struct.unpack(">HHHB", header)
        if r_tid != tid:
            raise RuntimeError("Modbus TCP transaction id mismatch")
        body = self._recv_exact(length - 1)
        if not body:
            raise RuntimeError("Empty Modbus response")
        fc = body[0]
        if fc & 0x80:
            exc = body[1] if len(body) > 1 else 0
            raise RuntimeError(f"Modbus exception code {exc} for function {fc & 0x7F}")
        return body

    def read_bits(self, address, count=1, use_discrete_inputs=False):
        fc = 0x02 if use_discrete_inputs else 0x01
        pdu = struct.pack(">BHH", fc, int(address), int(count))
        body = self._request(pdu)
        byte_count = body[1]
        data = body[2 : 2 + byte_count]
        bits = []
        for i in range(count):
            bits.append(bool(data[i // 8] & (1 << (i % 8))))
        return bits

    def write_single_coil(self, address, value):
        raw = 0xFF00 if value else 0x0000
        pdu = struct.pack(">BHH", 0x05, int(address), raw)
        self._request(pdu)

    def read_registers(self, address, count=1, use_input_registers=False):
        fc = 0x04 if use_input_registers else 0x03
        pdu = struct.pack(">BHH", fc, int(address), int(count))
        body = self._request(pdu)
        byte_count = body[1]
        if byte_count != count * 2:
            raise RuntimeError("Invalid Modbus register payload length")
        regs = []
        payload = body[2 : 2 + byte_count]
        for i in range(0, len(payload), 2):
            regs.append(struct.unpack(">H", payload[i : i + 2])[0])
        return regs

    def write_single_register(self, address, value):
        pdu = struct.pack(">BHH", 0x06, int(address), int(value) & 0xFFFF)
        self._request(pdu)

def parse_globals_file(path):
    names = {}
    with open(path, "r", encoding="utf-8-sig") as f:
        for line in f:
            raw_line = line.rstrip("\r\n")
            if not raw_line.strip():
                continue
            # Ignore rows explicitly marked as non-publishable by Sysmac Studio.
            if "do not publish" in raw_line.lower():
                continue

            if "\t" in raw_line:
                columns = [column.strip() for column in raw_line.split("\t")]
                if len(columns) >= 3:
                    header = [column.upper() for column in columns[:3]]
                    if header == ["HOST", "NAME", "DATATYPE"]:
                        continue
                    if columns[1]:
                        names[columns[1]] = columns[2] if columns[2] else "UNKNOWN"
                        continue

            tokens = raw_line.split()
            if not tokens:
                continue
            first = tokens[0].upper()
            # Skip Sysmac export header rows.
            if first in {"HOST", "NAME", "DATATYPE"}:
                continue
            if first == "HOST" or (len(tokens) >= 2 and tokens[1].upper() == "NAME"):
                continue
            if first in {"RW", "IN", "OUT"}:
                continue

            name = tokens[0]
            # Support both full export rows and plain one-name-per-line files.
            data_type = tokens[1] if len(tokens) >= 2 else "UNKNOWN"
            names[name] = data_type
    return names


def _describe_non_ascii(text):
    for index, char in enumerate(str(text)):
        if ord(char) > 127:
            name = unicodedata.name(char, "unknown character")
            return f"{char!r} at position {index + 1} ({name}, U+{ord(char):04X})"
    return None


def _validate_ascii_text(text, label):
    issue = _describe_non_ascii(text)
    if issue:
        raise ValueError(
            f"{label} contains a character outside ASCII: {issue}. "
            "Sysmac simulator commands only support ASCII names/strings. "
            "Rename the variable or replace the character before starting the simulation."
        )


def load_engine_io(engine_io_path):
    try:
        import clr  # type: ignore
    except Exception as exc:
        raise RuntimeError(
            "pythonnet is required. Install with: pip install pythonnet"
        ) from exc

    if not os.path.exists(engine_io_path):
        raise FileNotFoundError(f"Engine IO.dll not found: {engine_io_path}")

    clr.AddReference(engine_io_path)

    from EngineIO import MemoryMap, MemoryType  # type: ignore

    return MemoryMap, MemoryType


def _to_signed_16(raw):
    return raw - 0x10000 if raw & 0x8000 else raw


def _to_unsigned_16(value):
    return int(value) & 0xFFFF


def _modbus_registers_for_type(io_type):
    io_type = io_type.lower()
    if io_type in {"byte", "short", "int"}:
        return 1
    if io_type == "long":
        return 2
    if io_type == "float":
        return 2
    if io_type == "double":
        return 4
    raise ValueError(f"Type '{io_type}' not supported in Modbus backend")


def _decode_modbus_value(io_type, regs):
    io_type = io_type.lower()
    if io_type == "byte":
        return int(regs[0] & 0xFF)
    if io_type in {"short", "int"}:
        return _to_signed_16(regs[0])
    if io_type == "long":
        return struct.unpack(">i", struct.pack(">HH", regs[0], regs[1]))[0]
    if io_type == "float":
        return struct.unpack(">f", struct.pack(">HH", regs[0], regs[1]))[0]
    if io_type == "double":
        return struct.unpack(">d", struct.pack(">HHHH", regs[0], regs[1], regs[2], regs[3]))[0]
    raise ValueError(f"Type '{io_type}' not supported in Modbus backend")


def _encode_modbus_value(io_type, value):
    io_type = io_type.lower()
    if io_type == "byte":
        return [_to_unsigned_16(int(value) & 0xFF)]
    if io_type in {"short", "int"}:
        return [_to_unsigned_16(int(value))]
    if io_type == "long":
        packed = struct.pack(">i", int(value))
        return list(struct.unpack(">HH", packed))
    if io_type == "float":
        packed = struct.pack(">f", float(value))
        return list(struct.unpack(">HH", packed))
    if io_type == "double":
        packed = struct.pack(">d", float(value))
        return list(struct.unpack(">HHHH", packed))
    raise ValueError(f"Type '{io_type}' not supported in Modbus backend")


def load_sysmac(sysmac_src_path):
    # Already importable (repo layout, or frozen with the package bundled)?
    try:
        from omron_sysmac_simulator import SysmacSimulator  # type: ignore
        return SysmacSimulator
    except Exception:
        pass

    if not os.path.isdir(sysmac_src_path):
        raise FileNotFoundError(f"Sysmac simulator src not found: {sysmac_src_path}")

    if sysmac_src_path not in sys.path:
        sys.path.insert(0, sysmac_src_path)

    from omron_sysmac_simulator import SysmacSimulator  # type: ignore

    return SysmacSimulator


def _format_dotnet_exception(exc):
    if exc is None:
        return "None"
    details = [f"{type(exc).__name__}: {exc}"]
    inner = getattr(exc, "InnerException", None)
    while inner is not None:
        details.append(f"InnerException: {inner}")
        inner = getattr(inner, "InnerException", None)
    cause = getattr(exc, "__cause__", None)
    if cause is not None:
        details.append(f"Cause: {type(cause).__name__}: {cause}")
    context = getattr(exc, "__context__", None)
    if context is not None and context is not cause:
        details.append(f"Context: {type(context).__name__}: {context}")
    return " | ".join(details)


def get_memory_map_instance(
    memory_map, retries=50, delay_ms=200, wait_forever=False, log_wait=False, log_interval_s=2
):
    last_exc = None
    last_log = 0.0
    while True:
        try:
            return memory_map.Instance
        except Exception as exc:
            last_exc = exc
            now = time.time()
            if log_wait and (now - last_log) >= log_interval_s:
                last_log = now
                print(
                    "Waiting for Factory I/O SDK memory map... "
                    "Ensure Factory I/O is running, driver is set to None, scene loaded, and in Run mode. "
                    f"Last error: {_format_dotnet_exception(last_exc)}"
                )
            time.sleep(delay_ms / 1000.0)
            if not wait_forever:
                retries -= 1
                if retries <= 0:
                    break
    raise RuntimeError(
        "Failed to access EngineIO.MemoryMap.Instance after waiting. "
        "Make sure Factory I/O is running, I/O driver is set to None, "
        "the scene is loaded, and Factory I/O is in Run mode. "
        f"Last error: {_format_dotnet_exception(last_exc)}"
    ) from last_exc


def build_memory(memory_map, memory_type_enum, mapping, wait_forever=False, log_wait=False):
    instance = get_memory_map_instance(
        memory_map, wait_forever=wait_forever, log_wait=log_wait
    )

    group = mapping["factoryio"]["group"].lower()
    io_type = mapping["factoryio"]["type"].lower()
    address = int(mapping["factoryio"]["address"])

    if group not in MEMORY_TYPE_MAP:
        raise ValueError(f"Unknown factoryio group: {group}")
    if io_type not in GETTER_MAP:
        raise ValueError(f"Unknown factoryio type: {io_type}")

    getter_name = GETTER_MAP[io_type]
    getter = getattr(instance, getter_name)
    mem_type = getattr(memory_type_enum, MEMORY_TYPE_MAP[group])

    return getter(address, mem_type)


def _modbus_bit_mode(group, direction):
    group = group.lower()
    direction = direction.lower()
    if group == "input":
        # Factory inputs are produced by simulation, consume as discrete inputs.
        return "di", None
    # output/memory read from coils; writes also go to coils.
    return "coil", "coil"


def _mapping_label(mapping):
    factory = mapping.get("factoryio", {})
    sysmac = mapping.get("sysmac", {})
    return (
        f"{factory.get('group', '?')}:{factory.get('type', '?')}:{factory.get('address', '?')}"
        f" -> {sysmac.get('name', '?')}"
    )


def _load_config_file(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Mapping JSON not found: {path}")
    try:
        with open(path, "r", encoding="utf-8-sig") as f:
            config = json.load(f)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Mapping JSON is invalid: {path}. Open the configurator, choose a data folder, and save again."
        ) from exc
    except OSError as exc:
        raise OSError(f"Could not read mapping JSON: {path}. {exc}") from exc
    if not isinstance(config, dict):
        raise ValueError("Mapping JSON is invalid: the root value must be an object.")
    if not isinstance(config.get("mappings", []), list):
        raise ValueError("Mapping JSON is invalid: 'mappings' must be a list.")
    return config


def _validate_mapping(mapping, index):
    if not isinstance(mapping, dict):
        raise ValueError(f"Mapping row {index} is invalid. Delete it and create it again.")
    factory = mapping.get("factoryio")
    sysmac = mapping.get("sysmac")
    if not isinstance(factory, dict) or not isinstance(sysmac, dict):
        raise ValueError(f"Mapping row {index} is incomplete. It needs Factory I/O and Sysmac fields.")
    group = str(factory.get("group", "")).lower()
    io_type = str(factory.get("type", "")).lower()
    direction = str(mapping.get("direction", "to_sysmac")).lower()
    sysmac_name = str(sysmac.get("name", "")).strip()
    if group not in MEMORY_TYPE_MAP:
        raise ValueError(f"Mapping row {index} has an invalid Factory I/O group: {group}")
    if io_type not in GETTER_MAP:
        raise ValueError(f"Mapping row {index} has an invalid Factory I/O type: {io_type}")
    if direction not in {"to_sysmac", "from_sysmac"}:
        raise ValueError(f"Mapping row {index} has an invalid direction: {direction}")
    if not sysmac_name:
        raise ValueError(f"Mapping row {index} is missing the Sysmac variable name.")
    _validate_ascii_text(sysmac_name, f"Mapping row {index} Sysmac variable name {sysmac_name!r}")
    try:
        address = int(factory.get("address"))
    except Exception as exc:
        raise ValueError(f"Mapping row {index} has an invalid address. Use a whole number.") from exc
    if address < 0:
        raise ValueError(f"Mapping row {index} has an invalid address. Use 0 or higher.")


class ModbusMemory:
    def __init__(self, client, mapping):
        self.client = client
        self.group = mapping["factoryio"]["group"].lower()
        self.io_type = mapping["factoryio"]["type"].lower()
        self.address = int(mapping["factoryio"]["address"])
        self.direction = mapping.get("direction", "to_sysmac").lower()

    @property
    def Value(self):
        if self.io_type == "bit":
            bit_mode, _write_mode = _modbus_bit_mode(self.group, self.direction)
            bits = self.client.read_bits(
                self.address,
                count=1,
                use_discrete_inputs=(bit_mode == "di"),
            )
            return bool(bits[0])

        regs_count = _modbus_registers_for_type(self.io_type)
        use_input = self.group == "input"
        regs = self.client.read_registers(
            self.address,
            count=regs_count,
            use_input_registers=use_input,
        )
        return _decode_modbus_value(self.io_type, regs)

    @Value.setter
    def Value(self, value):
        if self.io_type == "bit":
            _bit_mode, write_mode = _modbus_bit_mode(self.group, self.direction)
            if write_mode != "coil":
                raise RuntimeError("This mapping cannot be written in Modbus backend")
            self.client.write_single_coil(self.address, bool(value))
            return

        if self.group == "input":
            raise RuntimeError("Input register mappings are read-only in Modbus backend")

        regs = _encode_modbus_value(self.io_type, value)
        for idx, reg in enumerate(regs):
            self.client.write_single_register(self.address + idx, reg)


def main():
    parser = argparse.ArgumentParser(description="Factory I/O <-> Sysmac Simulator bridge")
    parser.add_argument(
        "--engine-io",
        default=DEFAULT_ENGINE_IO_DLL,
        help="Path to Engine IO.dll",
    )
    parser.add_argument(
        "--sysmac-src",
        default=DEFAULT_SYSMAC_SRC,
        help="Path to omron_sysmac_simulator src folder",
    )
    parser.add_argument(
        "--globals",
        default=DEFAULT_GLOBALS_PATH,
        help="Path to Sysmac Studio exported global variables file",
    )
    parser.add_argument(
        "--config",
        default=DEFAULT_CONFIG_PATH,
        help="Path to I/O mapping JSON",
    )
    parser.add_argument(
        "--factory-backend",
        choices=["sdk", "modbus"],
        default="sdk",
        help="Factory I/O backend mode (default: sdk)",
    )
    parser.add_argument("--modbus-host", default="127.0.0.1", help="Factory I/O Modbus host")
    parser.add_argument("--modbus-port", type=int, default=502, help="Factory I/O Modbus port")
    parser.add_argument("--modbus-unit-id", type=int, default=1, help="Factory I/O Modbus unit id")
    parser.add_argument("--modbus-timeout", type=float, default=1.0, help="Factory I/O Modbus timeout seconds")
    parser.add_argument("--poll-ms", type=int, default=100, help="Poll period in milliseconds")
    parser.add_argument("--log", action="store_true", help="Log values each poll (prints on change)")
    parser.add_argument("--wait", action="store_true", help="Wait indefinitely for Factory I/O SDK to become ready")

    args = parser.parse_args()

    config = _load_config_file(args.config)

    mappings = config.get("mappings", [])
    if not mappings:
        raise ValueError("No mappings configured. Add at least one mapping before starting the bridge.")
    for idx, mapping in enumerate(mappings, start=1):
        _validate_mapping(mapping, idx)
    try:
        poll_ms = int(config.get("poll_ms", args.poll_ms))
    except Exception as exc:
        raise ValueError("Poll interval must be a whole number of milliseconds.") from exc
    if poll_ms < 20:
        raise ValueError("Poll interval must be at least 20 ms.")
    factory_backend = str(config.get("factory_backend", args.factory_backend)).lower()
    modbus_cfg = config.get("factory_modbus", {})
    if not isinstance(modbus_cfg, dict):
        modbus_cfg = {}
    modbus_host = modbus_cfg.get("host", args.modbus_host)
    try:
        modbus_port = int(modbus_cfg.get("port", args.modbus_port))
        modbus_unit = int(modbus_cfg.get("unit_id", args.modbus_unit_id))
        modbus_timeout = float(modbus_cfg.get("timeout_s", args.modbus_timeout))
    except Exception as exc:
        raise ValueError("Modbus settings are invalid. Check host, port, unit ID, and timeout.") from exc
    if not 1 <= modbus_port <= 65535:
        raise ValueError("Modbus port must be between 1 and 65535.")
    if not 0 <= modbus_unit <= 255:
        raise ValueError("Modbus unit ID must be between 0 and 255.")
    if modbus_timeout < 0.1:
        raise ValueError("Modbus timeout must be at least 0.1 seconds.")

    if factory_backend not in {"sdk", "modbus"}:
        raise ValueError(f"Invalid factory backend: {factory_backend}")

    MemoryMap = None
    MemoryType = None
    modbus_client = None

    if factory_backend == "sdk":
        try:
            MemoryMap, MemoryType = load_engine_io(args.engine_io)
            print("Factory backend selected: SDK (native memory map)")
            print(
                "  -> In Factory I/O set the I/O driver to 'None'. "
                "The bridge talks to Factory I/O directly through the SDK memory map, "
                "so no Modbus driver must be configured for this mode."
            )
        except Exception as sdk_exc:
            raise RuntimeError(f"Factory SDK backend selected but unavailable: {sdk_exc}") from sdk_exc

    if factory_backend == "modbus":
        modbus_client = ModbusTcpClient(
            host=modbus_host,
            port=modbus_port,
            unit_id=modbus_unit,
            timeout_s=modbus_timeout,
        )
        try:
            modbus_client.connect()
        except OSError as exc:
            raise ConnectionError(
                f"Could not open the Modbus TCP connection to {modbus_host}:{modbus_port}. "
                "In Factory I/O set the I/O driver to 'Modbus TCP/IP Server' (or point this bridge "
                "at the PLC/HMI Modbus endpoint) and make sure it is running. "
                f"Underlying error: {exc}"
            ) from exc
        print(f"Factory backend selected: Modbus TCP ({modbus_host}:{modbus_port}, unit={modbus_unit})")
        print(
            "  -> In Factory I/O set the I/O driver to 'Modbus TCP/IP Server' (native communication "
            "between PLCs, HMI and Factory I/O). Use this mode only when you want native Modbus, "
            "not the SDK 'None' driver mode."
        )

    SysmacSimulator = load_sysmac(args.sysmac_src)

    globals_path = config.get("globals", args.globals)
    if not globals_path or not os.path.exists(globals_path):
        raise FileNotFoundError(
            "Sysmac global variables file not found. "
            "Export globals from Sysmac Studio and set the 'globals' path in the JSON."
        )

    globals_map = parse_globals_file(globals_path)
    missing = []
    for mapping in mappings:
        sysmac_name = mapping["sysmac"]["name"]
        _validate_ascii_text(sysmac_name, f"Sysmac variable name {sysmac_name!r}")
        if sysmac_name not in globals_map:
            missing.append(sysmac_name)
    if missing:
        missing_list = ", ".join(missing)
        raise KeyError(f"Sysmac variable(s) not found in globals file: {missing_list}")

    sim = SysmacSimulator()
    sim.connect()
    # Only resolve the Sysmac variables actually used by the mappings. Resolving
    # every exported global costs one simulator round-trip each and was the main
    # reason startup got slower (and CPU spiked) as projects grew.
    mapped_names = {mapping["sysmac"]["name"] for mapping in mappings}
    sim.populate_from_file(globals_path, allowed_names=mapped_names)

    unresolved_types = []
    for mapping in mappings:
        sysmac_name = mapping["sysmac"]["name"]
        variable_info = sim.variable_dictionary.get(sysmac_name)
        if variable_info is None or variable_info.type is None:
            unresolved_types.append(sysmac_name)
    if unresolved_types:
        unresolved_list = ", ".join(unresolved_types)
        raise ValueError(
            "Failed to resolve Sysmac variable type(s) from globals file: "
            f"{unresolved_list}. Re-import globals using a format that includes datatype information."
        )

    # Prebuild memory objects
    mem_objects = []
    for mapping in mappings:
        if factory_backend == "sdk":
            mem = build_memory(
                MemoryMap, MemoryType, mapping, wait_forever=args.wait, log_wait=args.wait
            )
        else:
            mem = ModbusMemory(modbus_client, mapping)
        mem_objects.append((mapping, mem))

    # Precompute per-mapping data once so the hot loop does no repeated dict
    # lookups, .lower() calls or label formatting (small but constant CPU win
    # that adds up at every poll on large projects).
    bridge_items = []
    for mapping, mem in mem_objects:
        direction = str(mapping.get("direction", "to_sysmac")).lower()
        sysmac_name = mapping["sysmac"]["name"]
        label = _mapping_label(mapping)
        bridge_items.append((mapping, mem, direction, sysmac_name, label))

    has_to_sysmac = any(item[2] == "to_sysmac" for item in bridge_items)

    last_to_sysmac = {}
    last_from_sysmac = {}

    try:
        while True:
            factory_outputs_dirty = False
            # Pull latest values from Factory I/O (SDK backend only). This is only
            # needed when at least one mapping reads from Factory I/O (to_sysmac);
            # a from_sysmac-only bridge does not need to refresh Factory inputs.
            if factory_backend == "sdk":
                factory_instance = MemoryMap.Instance
                if has_to_sysmac:
                    factory_instance.Update()

            for mapping, mem, direction, sysmac_name, label in bridge_items:
                if direction != "to_sysmac":
                    continue
                value = mem.Value
                if value is None:
                    raise RuntimeError(
                        "Factory I/O returned no value for mapping "
                        f"{label}. Check the backend, address, and type."
                    )
                if last_to_sysmac.get(label) == value:
                    continue
                try:
                    sim.write_variable(sysmac_name, value)
                except Exception as exc:
                    raise RuntimeError(
                        f"Failed writing mapping {label} with value {value!r}: {exc}"
                    ) from exc
                last_to_sysmac[label] = value
                if args.log:
                    print(f"to_sysmac {sysmac_name} <- {label} = {value}")

            for mapping, mem, direction, sysmac_name, label in bridge_items:
                if direction != "from_sysmac":
                    continue
                try:
                    value = sim.read_variable(sysmac_name)
                except Exception as exc:
                    raise RuntimeError(
                        f"Failed reading Sysmac variable for mapping {label}: {exc}"
                    ) from exc
                if value is None:
                    raise RuntimeError(
                        "Sysmac returned no value for mapping "
                        f"{label}. Check the variable type in the globals export."
                    )
                if last_from_sysmac.get(label) == value:
                    continue
                mem.Value = value
                last_from_sysmac[label] = value
                factory_outputs_dirty = True
                if args.log:
                    print(f"from_sysmac {sysmac_name} -> {label} = {value}")

            # Push outputs to Factory I/O (SDK backend only).
            if factory_backend == "sdk" and factory_outputs_dirty:
                factory_instance.Update()

            time.sleep(poll_ms / 1000.0)
    except KeyboardInterrupt:
        pass
    finally:
        if factory_backend == "sdk" and MemoryMap is not None:
            try:
                MemoryMap.Instance.Dispose()
            except Exception:
                pass
        if modbus_client is not None:
            modbus_client.close()
        sim.disconnect()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except Exception as exc:
        print(f"Bridge failed: {exc}")
        if os.environ.get("SYSMAC_DEBUG_TRACEBACK") == "1":
            import traceback
            traceback.print_exc()
        sys.exit(1)
