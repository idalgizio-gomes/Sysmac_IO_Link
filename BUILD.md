# Building `Sysmac-IO-Link.exe`

Onefile PyInstaller build, **Python 3.12** (same as the original executable).

## Prerequisites

```powershell
py -3.12 -m venv venv
venv\Scripts\python -m pip install -r requirements.txt pyinstaller
```

You also need, next to `src/`:

- `assets/` — application icon (`Sysmac-IO-Link.ico`)
- `factoryio-sdk-master/` — contains `Engine IO.dll` (from the Factory I/O SDK)
- `omron_sysmac_simulator-main/` — only if you keep the original `-main/src`
  layout; with this repo's `src/omron_sysmac_simulator/` package it is bundled
  via the hidden import below.

## Command

```powershell
venv\Scripts\pyinstaller --onefile --windowed --name "Sysmac-IO-Link" `
  --icon "assets/Sysmac-IO-Link.ico" `
  --paths src `
  --add-data "src/i18n.py;." `
  --add-data "src/omron_sysmac_simulator;omron_sysmac_simulator" `
  --add-data "factoryio-sdk-master;factoryio-sdk-master" `
  --add-data "assets;assets" `
  --hidden-import factoryio_sysmac_bridge `
  --hidden-import omron_sysmac_simulator `
  --hidden-import i18n `
  --hidden-import clr `
  --collect-all customtkinter `
  --collect-all pythonnet `
  --collect-all clr_loader `
  --copy-metadata pythonnet `
  src/sysmac_io_link_app.py
```

The executable is produced in `dist/Sysmac-IO-Link.exe`.

## How it runs

- The GUI process is lightweight (no .NET loaded).
- The simulation runs in a **subprocess** (`Sysmac-IO-Link.exe --bridge-mode …`),
  which loads `clr` / `Engine IO.dll` only when started.
- `--factory-test` runs a short SDK memory-map probe (used by *Test Factory I/O*).

## Test hooks (env vars)

- `SYSMAC_SELFTEST=<ms>` — print mapping count + peak RAM and auto-close.
- `SYSMAC_STRESS=<N>` — generate N synthetic mappings (scaling test).
- `SYSMAC_DEBUG_TRACEBACK=1` — full traceback in bridge mode.
