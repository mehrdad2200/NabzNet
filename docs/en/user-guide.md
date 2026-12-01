# NabzNet user guide

[فارسی](../fa/user-guide.md) · [Back to README](../../README.md)

This guide walks through the desktop application: the **speed pill**, the **glass panel** with its seven tabs, the **big widget**
and **game overlay**, and every settings section. (Screenshots are generated from demo data.)

## 1. The speed pill

<img src="../screenshots/pill-en-aurora-dark.png" width="300">

A small always-on-top pill with your current speed.

| Action | Result |
|---|---|
| **Click** | open / close the panel |
| **Drag** | move it (position is remembered; *Show pill / reset position* brings it back) |
| **Mouse wheel** over it | cycle what it shows: download → upload → both → total |
| **Right-click** (pill or tray icon) | menu: open / close panel · show pill / reset position · placement *Next to the system tray* or *Floating above the taskbar* · quit |
| **Ctrl + Alt + N** | global hotkey to open/close the panel (key configurable in *Settings → General*) |

It can fade when idle and pulse when a new speed record is reached; it can also show a mini graph and a latency status dot.
All of this is set in *Settings → On-screen pill*.

**15 shapes** — capsule, compact, single line, orb, bars, ring, dot, badge, split, wave, gauge, stacked, LED, text only, micro:

<img src="../screenshots/pill-shapes-en-aurora-dark.png" width="260">

## 2. The panel

Click the pill to open the panel. The **pin** button keeps it open; **×** or **Esc** closes it; **double-click the header** to reset the panel position. The tab bar at the bottom switches tabs.

### 2.1 Overview
<img src="../screenshots/ui-en-aurora-dark-overview.png" width="330">

- **Download / Upload** — current speed, with a live chart of the last minute.
- **Today** — total transferred today.
- **Quota bars** — daily quota, cycle quota (Gregorian or Jalali month) and the **night package** (minute-precise window).
  Bars turn red when the limit is passed. The **cycle forecast** estimates the month-end total at the current pace.
- **Domestic vs international** — traffic split by destination (domestic = Iranian IP ranges, local network separate).
- **Peak down / Peak up**, **Latency** (with jitter and loss in *Tools*), **This session**.
- **Top talkers now** — the apps using the most bandwidth at this moment.

### 2.2 Apps
<img src="../screenshots/ui-en-aurora-dark-apps.png" width="330">

- Search box and filters: **All · Active · Blocked**; sort by **Speed · Usage · Name**.
- Each row: icon, name, live ↓/↑ rates, today's volume, and an **on/off switch**. Turning it off cuts that app from the
  internet through a Windows Firewall rule (see [Firewall & rules](firewall-and-rules.md)).
- Click a row for per-app details. (The web dashboard has extra **1 hour** temporary-block buttons.)

### 2.3 Connections
<img src="../screenshots/ui-en-aurora-dark-connections.png" width="330">

Three views — **Connections**, **Domains**, **Map**.
- *Connections*: app · type (TCP/UDP) · remote address · country flag · state. Filters **Active / Listening / All**.
  Select a row to see city, ISP, domain name (from TLS SNI or reverse DNS) and to **copy** or **block the IP**.
- *Domains*: traffic grouped by domain (e.g. googlevideo.com).
- *Map*: a dotted world map with a bubble per destination country/city.

### 2.4 History
<img src="../screenshots/ui-en-aurora-dark-history.png" width="330">

Daily bars for **7 / 14 / 30 days** or **hourly**, range total, daily average, busiest day, comparison with the previous period,
a **4-week heatmap**, top apps and top domains for the period, and **Export CSV**. NabzNet keeps 365 days.

### 2.5 Tools
<img src="../screenshots/ui-en-aurora-dark-tools.png" width="330">

- **Internet latency** — live ping graph (average, jitter, loss), target selector with presets, ICMP or TCP:443 mode.
- **Multi-target ping** — several hosts at once (custom / Iran / world / gaming / CDN presets).
- **Speed test** — pick a provider/server; results are stored; optional **automatic test every N hours**.
- **DNS** — benchmark public resolvers and switch your adapter's DNS.
- **LAN scan** — devices on your network (IP, MAC, vendor, host name); alerts for unknown devices.
- **MTR** (route + per-hop loss), **port scan**, **Wi-Fi channel advisor**, **Windows Update** state.

### 2.6 Rules
<img src="../screenshots/ui-en-aurora-dark-rules.png" width="330">

Quiet mode, **profiles**, **schedules**, **app groups**, **blocked IPs**. Details in [Firewall & rules](firewall-and-rules.md).

### 2.7 Settings
<img src="../screenshots/ui-en-aurora-dark-settings.png" width="330">

| Section | What you can set |
|---|---|
| **Appearance** | colour mode (Auto / Dark / Light), glass style (aurora, frosted, neon, sunset, ocean, forest, mono, plus the solid *simple* and *contrast*), panel background blur, panel glass density |
| **On-screen pill** | shape (15), mode (both / down / up / total), fade when idle and delay (instantly / 30 s / 1 min / 2 min), opacity, size, font, smooth animation & record pulse, mini graph inside the pill, latency status dot, placement (tray / floating), position |
| **Big widget & game overlay** | big desktop widget on/off; in-game overlay (show: fullscreen only / always), corner (4 choices), opacity, size |
| **Display** | speed unit (bytes MB/s or bits Mbps), keep panel open |
| **Quota** | daily quota, 30-day quota, cycle start day, calendar (Gregorian / Jalali), price per GB (toman) for the cost estimate, **what happens when full** (alert only / block top 3 apps / block all apps), traffic source (auto / all adapters / main adapter) |
| **Night package** | on/off, from–to hour, package size; night usage is not counted against the normal quota |
| **Alerts & quiet** | quiet hours, quota alerts, quota forecast, connection lost/back, quality drop (ping/loss), public-IP change, sudden heavy usage + threshold, new apps, unknown LAN device, **webhook** URL + test button, **automatic report** (off / daily / weekly) and *Build & open report* |
| **New apps** | when a new app first goes online: nothing / **ask me** / block; keep it offline until I decide; answer timeout and default action; alert on unusual port |
| **Windows** | block Windows Update downloads; allow updates temporarily (1 h) |
| **General** | language (Persian / English), global hotkey + key (Ctrl+Alt+…), automatic speed test (every N hours), start with Windows, destination IP location & flag |
| **More** | **Web dashboard** (on/off, URL, QR code, new token) |
| **Data** | open log, open data folder, **Back up / Restore**, reset panel position, **Clear firewall rules**, **Erase all statistics** |
| **About** | version, author, Telegram channel, GitHub, email |

## 3. Big widget & game overlay

<img src="../screenshots/big-widget-en-aurora-dark.png" width="380">

The **big widget** is a resizable glass card with the live chart, today's totals, peaks and quotas — good for a second monitor.
The **overlay** draws a small speed readout on top of windowed/borderless games. Both are enabled in *Settings → Big widget & game overlay*.

## 4. Notifications

NabzNet shows Windows toasts (and optional webhooks) for: quota 80 % / 100 %, quota forecast, internet lost / restored,
sudden heavy usage, quality drop, public-IP change, a new app going online, an unusual port, an unknown LAN device,
and finished speed tests. **Quiet mode** (Rules tab) and **quiet hours** (*Settings → Alerts & quiet*) silence them; profiles marked "quiet" switch quiet mode on.

## 5. Data & files

Everything lives in `%APPDATA%\NabzNet`: `data.json` (settings and recent stats), `history.db` (365-day history), logs.
Use *Settings → Data → Back up* to move to another PC. If you used the old name NetPulse, the first start copies its folder automatically.
