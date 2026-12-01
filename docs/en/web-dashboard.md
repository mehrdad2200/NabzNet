# Web dashboard

[فارسی](../fa/web-dashboard.md) · [Back to README](../../README.md)

Watch (and control) NabzNet from a phone, tablet or another PC on the same network.

## Turn it on

*Settings → More → Web dashboard (mobile & LAN)* → enable. NabzNet shows the **URL** and a **QR code**:

```
http://<PC-IP>:8765/?t=<TOKEN>
```

- Default port **8765** (changeable). NabzNet adds a Windows Firewall *allow* rule for that port on the **private** profile only.
- The **token** is mandatory. **New token** invalidates the old link immediately.
- Only **private / LAN source addresses** are accepted — requests from public IPs are refused.
- Plain HTTP on the local network. Do **not** port-forward it to the internet.

## Pages

<table>
<tr>
<td><img src="../screenshots/web-en-wall.png" width="330"><br><b>Dashboard</b> (wall): clock, speed, CPU/RAM/GPU, weather, quota rings, ping, top apps</td>
<td><img src="../screenshots/web-en-monitor.png" width="330"><br><b>Live monitor</b>: speed, latency, CPU, memory, GPU, temperatures</td>
</tr>
<tr>
<td><img src="../screenshots/web-en-apps.png" width="330"><br><b>Apps</b>: sortable table, search, <i>1 hour</i> / <i>Block</i> buttons, CSV</td>
<td><img src="../screenshots/web-en-conns.png" width="330"><br><b>Connections</b>: live connection table with flags</td>
</tr>
<tr>
<td><img src="../screenshots/web-en-map.png" width="330"><br><b>Map</b>: today's destinations + countries table</td>
<td><img src="../screenshots/web-en-history.png" width="330"><br><b>History</b>: daily bars, today by hour, quota cycles, apps, domains, full report</td>
</tr>
<tr>
<td><img src="../screenshots/web-en-tools.png" width="330"><br><b>Tools</b>: ping, speed test, DNS benchmark, LAN scan, MTR, ports, Windows Update</td>
<td><img src="../screenshots/web-en-rules.png" width="330"><br><b>Rules</b>: profiles, schedules, blocked IPs</td>
</tr>
<tr>
<td><img src="../screenshots/web-en-radio.png" width="330"><br><b>Radio</b>: search internet stations by name, country or tag</td>
<td><img src="../screenshots/web-en-settings.png" width="330"><br><b>Settings</b>: language, theme, refresh rate, bits/bytes, 24h clock, city, widgets</td>
</tr>
</table>

Also: **Events** (alert log) and a header with public IP, fullscreen, theme picker and language (EN/FA) switch.
The dashboard is responsive; on a phone the pages stack into one column:

<img src="../screenshots/web-en-phone-monitor.png" width="190"> <img src="../screenshots/web-en-phone-apps.png" width="190">

## Themes and layouts (presets)

Ten presets change both colours and layout: `aurora`, `cockpit`, `neon`, `terminal`, `paper`, `sunset`, `ocean`, `mono`,
`rgb` (gaming RGB) and `lcd` (retro amber LCD). Pick one in *Settings* or via the link: `…/?t=TOKEN&preset=terminal`.

## Display (kiosk) mode

For a wall-mounted tablet or an old phone:

```
http://<PC-IP>:8765/?t=<TOKEN>&display=1&preset=cockpit
```

It opens the *Dashboard* page in fullscreen with the chosen preset and hides navigation. In *Settings* you can **auto-rotate layouts**
(switch preset every 1 / 2 / 5 / 15 minutes) and **dim at night** (from/to hour); the page asks the browser to keep the screen awake. Tap once to enter fullscreen (browsers require a user gesture).
The PWA manifest lets you "Add to Home screen" for an app-like launcher.

<table>
<tr>
<td><img src="../screenshots/web-display-cockpit.png" width="250"></td>
<td><img src="../screenshots/web-display-neon.png" width="250"></td>
<td><img src="../screenshots/web-display-terminal.png" width="250"></td>
<td><img src="../screenshots/web-display-paper.png" width="250"></td>
</tr>
<tr>
<td><img src="../screenshots/web-display-sunset.png" width="250"></td>
<td><img src="../screenshots/web-display-ocean.png" width="250"></td>
<td><img src="../screenshots/web-display-rgb.png" width="250"></td>
<td><img src="../screenshots/web-display-lcd.png" width="250"></td>
</tr>
</table>

## What can be controlled remotely

Through `POST /api/cmd` the dashboard can: **block/unblock** an app (`block`), run a **speed test**, **DNS benchmark**,
**LAN scan**, **MTR**, **port scan**, apply a **profile**, **allow Windows Update** for an hour, and change a whitelist of **settings** (`set`).
Everything else is read-only. Anyone holding the link can do these — keep it private.

## HTTP API

All requests need the token: `?t=<TOKEN>` (GET) and, for POST, the header `X-NP: 1`. Responses are JSON.

| Endpoint | Returns |
|---|---|
| `GET /api/live` | current speeds, history graph, quotas, latency, today totals, session |
| `GET /api/apps` | per-app usage today and live rates, blocked state |
| `GET /api/conns` | active connections with country/city/ISP/domain |
| `GET /api/map` | destination points for the world map and the country table |
| `GET /api/history?days=14` | daily totals, hours, quota cycles, apps, domains |
| `GET /api/tools` | latest results of ping / speed test / DNS / LAN / MTR / ports |
| `GET /api/rules` | profiles, schedules, groups, blocked IPs |
| `GET /api/settings` | the subset of settings exposed to the web UI |
| `GET /api/log` | recent events |
| `GET /api/system` | CPU, per-core load, RAM, swap, GPU, temperatures, disks, top processes |
| `GET /api/weather?city=` | current weather and a 6-day forecast (Open-Meteo) |
| `GET /api/radio?q=&cc=&tag=` | radio-station search |
| `POST /api/cmd` | `{"cmd": "block", ...}` — commands: `block speedtest dns_bench lan_scan mtr ports profile wu_allow set` |

Example:
```bash
curl "http://192.168.1.23:8765/api/live?t=YOUR_TOKEN"
curl -X POST "http://192.168.1.23:8765/api/cmd?t=YOUR_TOKEN" -H "X-NP: 1" -H "Content-Type: application/json" \
     -d '{"cmd":"speedtest"}'
```
(The exact JSON shape of each command is defined in `nabznet/controller.py → web_cmd` and `nabznet/web/server.py`.)

## Security checklist

- Treat the link like a password; regenerate the token if it leaks (*New token*).
- Use only on trusted networks; never expose the port to the internet.
- Disable the dashboard when not needed (*Settings → More*).
