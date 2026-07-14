# Changelog

## Optimized rewrite (2026-06)

### Performance
- Mapping list rewritten on `ttk.Treeview`: opening a 93-mapping project went
  from **not finishing in 91 s** to **~1.5 s**; scales flat to 2000+ mappings
  (~49 MB RAM).
- Bridge resolves only mapped variables at startup (was one network round-trip
  per global) → much faster simulation start on large projects.
- Writes only on value change; default poll 100 ms (min 20 ms).

### Communication fixes
- Correct per-type byte width for Sysmac reads/writes (was hard-coded to 2
  bytes), fixing BOOL/SINT/DINT/REAL/LREAL/STRING sensors and actuators.
- Removed a false-positive "command send" rejection that wrongly blocked valid
  variables.
- Robust `connect()` with clear errors when `NexSocket.dll` / the PLC simulator
  is missing; clear error when a variable is not published.

### UI / UX
- Multi-language UI (PT, EN, ES, FR, DE, IT, NL, PL, GL, CA).
- Light / Dark / System appearance.
- Communication mode selector mirroring the Factory I/O driver list.
- Real *Test Sysmac* / *Test Factory I/O* (SDK memory-map probe).
- Search/filter, duplicate Factory-address detection.
- Auto direction from Factory group; import/export CSV; paste-globals dialog.
- Table zoom (A+/A−, Ctrl+wheel); responsive layout that never hides Start/Stop
  or the edit panel (split-screen safe).
- Errors/warnings shown in popups, localized; non-ASCII names (e.g. `ç`) clearly
  reported before start.
