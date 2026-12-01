# Architecture (for contributors)

NabzNet is a PyQt6 desktop app with an embedded, dependency-free HTTP server for the web dashboard. ~11.5k lines of Python plus static JS/CSS.

```
run_nabznet.pyw         launcher (no console)             nabznet/__main__.py   `python -m nabznet`
nabznet/
├─ main.py              entry: elevation, single-instance (QLocalSocket), fonts, Controller
├─ cli.py               installer helpers: --autostart on|off, --uninstall-cleanup (no UI)
├─ config.py            APP_VERSION, DEFAULT config, constants (WEB_CMDS, WEB_SETTINGS, PROTECTED …), legacy-data migration
├─ engine.py            Engine: sniffing (WinDivert) → per-app/IP counters, 1 s tick, quotas, history, latency thread, port→PID refresh
├─ storage.py           SQLite day-record store (365-day retention)
├─ controller.py        Controller: wires Engine ⇄ UI ⇄ Web; notifications, tray, hotkey, blocker, speed tests, web commands
├─ firewall.py          Blocker: Windows Firewall rules (netsh), reconcile, Windows Update guard
├─ rules.py             groups, profiles, schedules (defaults + evaluation)
├─ geo.py / geodata.py  IP geolocation cache (24 h), flags, world-land bitmask for maps
├─ nettools.py, speedtest.py, netutil.py, system.py, hotkey.py, qr.py, reports.py
├─ i18n.py              Persian/English strings for the desktop UI (T[...])
├─ theme.py             glass styles, colours, fonts
├─ ui/                  panel, pill (15 shapes), floating widgets, 7 tabs, dialogs, drawing helpers, Lucide icons
└─ web/
   ├─ server.py         ThreadingHTTPServer, token + private-IP check, /api/* JSON, POST /api/cmd (X-NP header)
   ├─ sysmon.py         CPU/RAM/GPU/temperature/disk/process sampler
   ├─ services.py       weather (Open-Meteo), internet radio search
   └─ static/           index.html, css (base, themes), js (main, pages, wall, widgets, charts, i18n, radio …), fonts
tests/                  pytest (headless Qt; throw-away APPDATA) — engine, UI, utils, web, web assets
installer/              nabznet.iss — Inno Setup script for the Windows installer
tools/                  demo_harness.py, make_screenshots.py, make_icon.py, get_version.py
```

## Data flow

1. **Engine** counts bytes per process/IP (WinDivert + `psutil` connection table for port→PID) and fills 1-second windows; `tick()` folds
   them into today's record, graphs and quotas. Everything is guarded by `engine.lock`.
2. **Controller** (Qt main thread) polls the engine on a timer, updates the pill/panel/widgets, evaluates alerts and schedules, and
   executes commands (`web_cmd` signal) coming from the web thread.
3. **Web server** runs in its own thread, reads engine state through `web_live/web_apps/...` snapshot builders, and *never* touches Qt objects:
   commands are emitted as Qt signals to the Controller.
4. **Blocker** is the only component that changes the firewall; `reconcile()` keeps real rules and app data consistent.

## Conventions

- All user-visible text lives in `i18n.py` (desktop) and `web/static/js/i18n.js` (web) in **both** languages (the web test-suite checks that the `fa` and `en` key sets of `i18n.js` match; keep `i18n.py` in sync by hand).
- Persian UI is RTL; use the helpers in `utils.py` (`rtl`, Jalali conversion) instead of ad-hoc code.
- Blocking is by program path (`NabzNet Block <hash>`) or IP (`NabzNet IP <addr>`); never add a rule without that prefix.
- The web UI must stay dependency-free (no CDN, works offline on the LAN) and must keep the token + private-IP checks.

## Running without Windows

`tools/demo_harness.py` replaces the Windows-only data sources (sniffer, ping, connection table, system sensors, weather) with synthetic data
and runs the **real** controller, panel and web server — so UI work and screenshots don't need a Windows machine:

```bash
QT_QPA_PLATFORM=offscreen python tools/demo_harness.py serve --lang en --style aurora --port 8765
python tools/make_screenshots.py all      # needs: pip install playwright pillow && playwright install chromium
```
