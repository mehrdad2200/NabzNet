<div align="center">

<img src="docs/logo.png" alt="NabzNet logo" width="110">

# NabzNet · نبض‌نت

**Real-time internet traffic monitor and per-app firewall for Windows — with a glass UI and a live web dashboard.**

[English](README.md) · [فارسی](README.fa.md)

![License](https://img.shields.io/badge/license-GPL--3.0-blue)
![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-0078d4)
![Python](https://img.shields.io/badge/python-3.9%2B-3776ab)
![UI](https://img.shields.io/badge/UI-PyQt6-41cd52)
![Languages](https://img.shields.io/badge/UI%20languages-فارسی%20%7C%20English-8a2be2)

<img src="docs/screenshots/ui-en-aurora-dark-overview.png" alt="NabzNet panel" width="330">
<img src="docs/screenshots/web-en-wall.png" alt="NabzNet web dashboard" width="640">

</div>

> Screenshots in this repository are generated from the real application code running on **synthetic demo data**
> (`tools/make_screenshots.py`), so they never contain private information. The glass blur of the Windows desktop is simulated.

## What is NabzNet?

NabzNet ("nabz" = *pulse* in Persian) sits quietly next to your system tray as a tiny speed pill. Click it and a glass panel
shows what is using your internet **right now**, how much each app has used, where the traffic goes (country, city, provider),
and lets you **cut any app off the internet with one click**. Turn on the web dashboard and the same data is live on your phone,
an old tablet, or a wall display.

It belongs to the same family of tools as DU Meter, NetWorx or GlassWire (bandwidth meter + per-app firewall), built as a free,
open-source, Persian-first alternative with Jalali-calendar quotas and domestic/international traffic split.

### Highlights

| | |
|---|---|
| **Speed pill** | 15 shapes, size/font/opacity, fade when idle, record pulse, download / upload / both / total, draggable |
| **Glass panel** | 9 glass styles × dark/light/auto, seven tabs: Overview · Apps · Connections · History · Tools · Rules · Settings |
| **Per-app usage** | Live and cumulative traffic per program (WinDivert + port→PID mapping), top talkers, 365-day history in SQLite |
| **Firewall control** | Block/unblock any app (permanent or timed), block IPs, ask on new apps, schedules, profiles (work / game / movie / personal…) |
| **Quotas** | Daily and cycle quota, Gregorian **or Jalali** cycle, minute-precise **night package**, forecast, cost estimate, auto-block when full |
| **Destinations** | Country flag, city, ISP for every connection, world map, **domestic (Iran) vs international** split, SNI/rDNS domain names |
| **Network tools** | Ping (ICMP/TCP, multi-target), speed test (selectable provider, optional automatic schedule), DNS benchmark & switch, LAN scan, MTR, port scan, Wi-Fi channel advisor |
| **Alerts** | Quota, outage, quality drop, public-IP change, unknown LAN device, unusual port, new app — notifications **and webhooks** |
| **Windows Update guard** | Block update downloads (services + registry + firewall + watchdog) with a 1-hour temporary allow |
| **Web dashboard** | 10 themes/layouts, kiosk **display mode** for old phones/tablets, CPU/RAM/GPU/temperature, weather, internet radio, CSV export, QR pairing |
| **Extras** | Big desktop widget, in-game overlay, automatic daily/weekly HTML reports, global hotkey (Ctrl+Alt+N), backup & restore |
| **Bilingual** | Full Persian (RTL) and English UI — both in the desktop app and in the web dashboard |

## Screenshots

### Desktop panel

<table>
<tr>
<td align="center"><img src="docs/screenshots/ui-en-aurora-dark-overview.png" width="230"><br><b>Overview</b><br>live speed, chart, quotas, top apps</td>
<td align="center"><img src="docs/screenshots/ui-en-aurora-dark-apps.png" width="230"><br><b>Apps</b><br>per-app usage, one-click block</td>
<td align="center"><img src="docs/screenshots/ui-en-aurora-dark-connections.png" width="230"><br><b>Connections</b><br>IP, country, state</td>
<td align="center"><img src="docs/screenshots/ui-en-aurora-dark-history.png" width="230"><br><b>History</b><br>daily/hourly charts, heatmap</td>
</tr>
<tr>
<td align="center"><img src="docs/screenshots/ui-en-aurora-dark-tools.png" width="230"><br><b>Tools</b><br>ping, speed test, DNS, LAN</td>
<td align="center"><img src="docs/screenshots/ui-en-aurora-dark-rules.png" width="230"><br><b>Rules</b><br>profiles, schedules, groups</td>
<td align="center"><img src="docs/screenshots/ui-en-aurora-dark-settings.png" width="230"><br><b>Settings</b><br>look, pill, quota, alerts</td>
<td align="center"><img src="docs/screenshots/big-widget-en-aurora-dark.png" width="230"><br><b>Big widget</b><br>resizable live chart</td>
</tr>
</table>

### Persian (RTL) interface

<table>
<tr>
<td align="center"><img src="docs/screenshots/ui-fa-aurora-dark-overview.png" width="230"></td>
<td align="center"><img src="docs/screenshots/ui-fa-aurora-dark-apps.png" width="230"></td>
<td align="center"><img src="docs/screenshots/ui-fa-aurora-dark-rules.png" width="230"></td>
<td align="center"><img src="docs/screenshots/ui-fa-aurora-dark-settings.png" width="230"></td>
</tr>
</table>

### Glass styles and the speed pill

<table>
<tr>
<td align="center"><img src="docs/screenshots/ui-en-neon-dark-overview.png" width="200"><br>Neon</td>
<td align="center"><img src="docs/screenshots/ui-fa-sunset-dark-overview.png" width="200"><br>Sunset</td>
<td align="center"><img src="docs/screenshots/ui-en-ocean-dark-overview.png" width="200"><br>Ocean</td>
<td align="center"><img src="docs/screenshots/ui-en-frosted-light-overview.png" width="200"><br>Frosted (light)</td>
<td align="center"><img src="docs/screenshots/pill-shapes-en-aurora-dark.png" width="150"><br>15 pill shapes</td>
</tr>
</table>

### Web dashboard

Open it from any device on your local network (phone, tablet, another PC). Every page below is a real screenshot of the dashboard.

<table>
<tr>
<td><img src="docs/screenshots/web-en-monitor.png" width="420"><br><b>Live monitor</b></td>
<td><img src="docs/screenshots/web-en-apps.png" width="420"><br><b>Apps</b> — block / allow from the browser</td>
</tr>
<tr>
<td><img src="docs/screenshots/web-en-map.png" width="420"><br><b>World map</b> of today's destinations</td>
<td><img src="docs/screenshots/web-en-history.png" width="420"><br><b>History</b> and quota cycles</td>
</tr>
<tr>
<td><img src="docs/screenshots/web-en-tools.png" width="420"><br><b>Tools</b> — speed test, DNS, LAN, MTR</td>
<td><img src="docs/screenshots/web-fa-wall.png" width="420"><br><b>Persian</b> dashboard (RTL, Jalali date)</td>
</tr>
</table>

**Display (kiosk) mode** — 10 presets for wall displays and old tablets (`/?t=TOKEN&display=1&preset=cockpit`):

<table>
<tr>
<td><img src="docs/screenshots/web-display-cockpit.png" width="300"></td>
<td><img src="docs/screenshots/web-display-neon.png" width="300"></td>
<td><img src="docs/screenshots/web-display-terminal.png" width="300"></td>
</tr>
<tr>
<td><img src="docs/screenshots/web-display-paper.png" width="300"></td>
<td><img src="docs/screenshots/web-display-lcd.png" width="300"></td>
<td><img src="docs/screenshots/web-display-rgb.png" width="300"></td>
</tr>
</table>

<img src="docs/screenshots/web-en-phone-monitor.png" width="200"> <img src="docs/screenshots/web-en-phone-apps.png" width="200">

More images (all pages × both languages): [`docs/screenshots/`](docs/screenshots).

## Install

### Option A — installer (recommended)
Download **`NabzNet-Setup-x.y.z.exe`** from the [Releases](../../releases) page and run it.

- Installs to `C:\Program Files\NabzNet`, adds a Start-menu entry (optional desktop icon) and a proper uninstaller (*Settings → Apps*).
- **Starts automatically with Windows** — a checkbox in the wizard (on by default). It uses a scheduled task, so there is no UAC prompt at every logon.
- Installing a newer version over an old one keeps your settings and statistics.
- Uninstalling asks whether to remove the firewall rules NabzNet created (and undo the Windows Update guard) and whether to delete your data.
- Silent install for IT use: `NabzNet-Setup-x.y.z.exe /VERYSILENT /TASKS="autostart"`.
- A `.sha256` file is attached to each release so you can verify the download.

NabzNet needs Administrator rights to count per-app traffic and edit firewall rules; the installer sets this up for you.

### Option B — from source
```bat
git clone https://github.com/mehrdad2200/NabzNet.git
cd NabzNet
install_requirements.bat          :: or: pip install -r requirements.txt
pythonw run_nabznet.pyw           :: no console; or: python -m nabznet
python -m nabznet --diag          :: diagnostics (run in an Administrator CMD)
```

Requirements: **Windows 10/11**, **Python 3.9+**, Administrator rights. Dependencies: `PyQt6`, `psutil`, `pydivert`
(its WinDivert driver is installed with it). Counting per-app traffic needs `pydivert`; without it you still get total speed.

> NabzNet is Windows-only. The test-suite and the demo tools run on Linux/macOS (headless), but the traffic engine does not.

### Build your own installer
```bat
build_exe.bat          :: dist\NabzNet\NabzNet.exe  (PyInstaller one-dir, UAC admin manifest, app icon)
build_installer.bat    :: dist\NabzNet-Setup-<version>.exe  (needs Inno Setup 6)
```
Pushing a tag such as `v3.3.0` makes GitHub Actions run the tests, build the installer and attach it (plus its SHA-256) to a new Release
(`.github/workflows/release.yml`). The tag must match the version in `pyproject.toml`.

## Quick tour

1. **Start** the app — a speed pill appears on your desktop (right-click it for the menu, scroll the mouse wheel over it to switch download/upload/both/total).
2. **Click the pill** (or press **Ctrl+Alt+N**) to open the panel. Pin it with the pin button if you want it to stay open.
3. **Apps tab** → flip a toggle to cut that app's internet; hover a row for details; sort by speed, usage or name.
4. **Settings → Web dashboard** → turn it on, scan the **QR code** with your phone (same Wi-Fi).
5. **Rules tab** → pick a profile such as *Game mode* or *Movie mode*, or create schedules like "no games 09:00–17:00".

Full guides:

| Guide | |
|---|---|
| [User guide](docs/en/user-guide.md) | pill, panel tabs, widgets, settings, hotkeys |
| [Firewall, rules & profiles](docs/en/firewall-and-rules.md) | blocking, new-app prompt, schedules, Windows Update guard |
| [Web dashboard](docs/en/web-dashboard.md) | pages, presets, display mode, security, HTTP API |
| [FAQ & troubleshooting](docs/en/faq-troubleshooting.md) | common problems, privacy, data locations |
| [Architecture](docs/architecture.md) | for contributors |

## Security & privacy

- All statistics stay on your PC in `%APPDATA%\NabzNet` (SQLite + JSON). Nothing is uploaded anywhere by NabzNet itself.
- The web dashboard is reachable **only from private/LAN addresses and only with the secret token** in the link.
  Anyone who has the link can see your stats and block/unblock apps — treat it like a password; regenerate it in Settings.
- Optional online lookups (each can be switched off in Settings): IP geolocation (ip-api.com), weather (Open-Meteo),
  public IP (ipify / ipwho.is), country flags (flagcdn.com), MAC vendor names (macvendors.com), speed-test servers and radio streams.
  See [FAQ → Privacy](docs/en/faq-troubleshooting.md#privacy-what-leaves-my-pc).
- Found a vulnerability? Read [SECURITY.md](SECURITY.md).

## Development

```bat
pip install -r requirements-dev.txt
python -m pytest -q            :: 49 tests (headless Qt, throw-away data dir)
python -m pyflakes nabznet tests tools
python tools/demo_harness.py serve --lang en     :: run the real UI/web code on synthetic data (any OS)
python tools/make_screenshots.py all             :: regenerate docs/screenshots
python tools/make_icon.py                        :: regenerate the app icon (.ico/.png)
```
Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md). Version history: [CHANGELOG.md](CHANGELOG.md).

## Author

**Mehrdad Azadegan (مهرداد آزادگان)** · [GitHub](https://github.com/mehrdad2200) · [Telegram channel](https://t.me/favme) · [mehrdad2200@gmail.com](mailto:mehrdad2200@gmail.com)

## License

[GPL-3.0-or-later](LICENSE). NabzNet uses PyQt6 (GPL v3 / commercial), so the project as a whole is distributed under the GPL.
Third-party components and their licenses: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
DU Meter, GlassWire and NetWorx are trademarks of their respective owners; NabzNet is not affiliated with them.
