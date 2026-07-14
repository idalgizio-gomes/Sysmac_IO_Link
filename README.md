# Sysmac I/O Link — Optimized

A fast, modern bridge and configurator that connects **Factory I/O** to the
**Omron Sysmac Studio PLC simulator** (Sysmac I/O Link). This is an optimized
rewrite of the configurator front-end, focused on opening large projects
instantly, lower CPU during simulation, clear error reporting, and correct
sensor/actuator communication.

> Author of this optimized version: [**Idalgízio Gomes**](https://github.com/idalgizio-gomes)
> (automation engineering — IPCA). Based on the original
> [Sysmac I/O Link](https://github.com/JoaquinDillen/sysmac-io-link-release) by
> JoaquinDillen and on `omron_sysmac_simulator` (Joseph Ryan / Simumatik, GPLv3).
> See [`AUTHORS.md`](AUTHORS.md) for the full attribution breakdown.

---

## Why this rewrite

The original GUI built one heavy widget row per mapping at startup, which made
opening big projects O(n²) — *"slower to open as the project grows"*. Measured
with a real 93‑mapping project: the original GUI **did not finish opening in 91 s**;
this version opens it in **~1.5 s** and scales flat:

| Mappings | Build time | Peak RAM |
|---------:|:----------:|:--------:|
| 93       | 0.00 s     | ~46 MB   |
| 500      | 0.01 s     | ~46 MB   |
| 1000     | 0.02 s     | ~47 MB   |
| 2000     | 0.04 s     | ~49 MB   |

The mapping list uses a native `ttk.Treeview` (renders hundreds of rows
instantly) with side‑panel editing, instead of hundreds of live widgets.

## Features

- ⚡ **Fast open** even for huge factories (tested to 2000+ mappings, flat memory).
- 🔌 **Communication modes** mirroring the Factory I/O driver list. Functional:
  **None (Factory I/O SDK)** and **Modbus TCP/IP Server**. Other Factory drivers
  (Allen‑Bradley, Siemens S7, OPC, …) are listed for recognition and clearly
  marked as not carried by the Sysmac bridge.
- 🧪 **Real connection tests**: *Test Sysmac* and *Test Factory I/O* (the SDK test
  actually probes the Factory I/O memory map).
- 🌐 **Multi‑language UI** (PT, EN, ES, FR, DE, IT, NL, PL, GL, CA) with automatic
  fallback to English.
- 🌗 **Light / Dark / System** appearance.
- 🔎 **Search/filter** the mapping table; **duplicate Factory address** detection.
- 🔁 **Auto direction**: choosing Factory `input`/`output` sets sensor/actuator.
- 📋 **Import/Export CSV**, **paste globals** (paste the Sysmac export directly).
- 🔍 **Zoom** the table (A+/A−, `Ctrl`+wheel, `Ctrl` `+`/`-`/`0`).
- 🪟 **Responsive layout**: Start/Stop and the edit panel never disappear, even
  in split‑screen.
- ❗ **Clear errors**: non‑ASCII names (e.g. `ç`) and connection failures are
  reported in a popup, localized.

## Communication / drivers

This tool bridges **Factory I/O ↔ Omron Sysmac**. For that path the relevant
Factory I/O drivers are:

- **None** → Factory I/O SDK shared memory (default, recommended).
- **Modbus TCP/IP Server** → the bridge connects as a Modbus client.

The other Factory I/O drivers (Allen‑Bradley, Siemens, OPC, etc.) are for talking
to *different* controllers and are shown in the selector but not carried by this
bridge.

## Requirements

- Windows, **Python 3.12**
- [Factory I/O](https://factoryio.com/) and **Omron Sysmac Studio** (provides
  `NexSocket.dll` and the PLC simulator)
- Python packages: see [`requirements.txt`](requirements.txt)

## Run from source

```powershell
py -3.12 -m venv venv
venv\Scripts\python -m pip install -r requirements.txt
venv\Scripts\python src\sysmac_io_link_app.py
```

## Build the .exe

See [`BUILD.md`](BUILD.md).

## Usage

1. Choose the data folder with your `factoryio_sysmac_map.json`.
2. Import or paste the Sysmac global variables (Host / Name / Datatype).
3. Add mappings (direction is set automatically from the Factory group).
4. Pick the communication mode (None/SDK is default) and set the matching
   driver in Factory I/O.
5. Start the Sysmac Studio PLC simulator, then press **Start simulation**.

## License

GPLv3 — see [`LICENSE`](LICENSE). This project is a derivative work of the
GPLv3-licensed `omron_sysmac_simulator` (Copyright Joseph Ryan / Simumatik AB)
and of the original Sysmac I/O Link by JoaquinDillen; it is distributed under
the same license, as GPLv3 requires. See [`AUTHORS.md`](AUTHORS.md) for who
wrote what.
