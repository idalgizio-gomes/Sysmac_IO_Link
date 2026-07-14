# Authors & attribution

## This version (optimized rewrite)

**Idalgízio Gomes** — [github.com/idalgizio-gomes](https://github.com/idalgizio-gomes)
Automation engineering (IPCA). Author of this optimized version: requirements,
design, and all changes listed in [`CHANGELOG.md`](CHANGELOG.md), including:

- `sysmac_io_link_app.py` — complete rewrite of the configurator GUI
  (`ttk.Treeview`-based, was O(n²) widget-per-row).
- `i18n.py` — multi-language support (10 languages).
- `factoryio_sysmac_bridge.py` — performance and correctness fixes to the
  bridge engine (change-only writes, startup scoped to mapped variables,
  polling defaults, reused reads for `--log`).
- `omron_sysmac_simulator/sysmac_simulator.py` — communication fixes (see
  below; changes are also documented inline in the file).

## Original project

**JoaquinDillen** — [github.com/JoaquinDillen/sysmac-io-link-release](https://github.com/JoaquinDillen/sysmac-io-link-release)
Author of the original Sysmac I/O Link, which this project is based on and
optimizes.

## Bundled dependency

**Joseph Ryan** (2024) and **Simumatik AB** (2021) —
`omron_sysmac_simulator` (NexSocket protocol client), GPLv3.
Modified in this project — see file header and `CHANGELOG.md` for the
specific fixes (per-type byte width, robust `connect()`, clear errors,
scoped `populate_from_file`).

## License note

`omron_sysmac_simulator` is GPLv3. As a derivative work, this whole project
is distributed under GPLv3 — see [`LICENSE`](LICENSE). Modified files carry a
short header stating the change and the original copyright, as required by
the license.
