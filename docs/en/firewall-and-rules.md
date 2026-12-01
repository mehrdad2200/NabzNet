# Firewall, rules & profiles

[فارسی](../fa/firewall-and-rules.md) · [Back to README](../../README.md)

NabzNet cuts internet access with **Windows Defender Firewall rules** — it does not install a driver for blocking.
Traffic *counting* uses WinDivert; *blocking* uses ordinary firewall rules, so blocks keep working even if NabzNet is closed.

## How blocking works

- Blocking an app creates two rules (outbound and inbound) named **`NabzNet Block <id>`** matching that program's path.
- Blocking an IP creates **`NabzNet IP <address>`** rules.
- On start and periodically, NabzNet **reconciles**: rules that no longer belong to anything it knows are removed and missing ones are re-created.
- *Settings → Data → Clear firewall rules* removes every rule NabzNet created (scheduled rules re-apply later).
- Needs Administrator rights; otherwise you get "Couldn't change the firewall rule. Run as Administrator".

<img src="../screenshots/ui-en-aurora-dark-apps.png" width="300">

### Block / unblock an app
Apps tab → switch off the toggle. For a **temporary** block use the row's details (e.g. 1 hour); NabzNet notifies you when it ends.
Certain protected system processes are never offered for blocking.

### Block an IP
Connections tab → select a row → **Block IP**. The *Rules → Blocked IPs* list shows all of them with **Unblock IP**.

## New-app prompt

*Settings → New apps → "When a new app first goes online"*:

| Mode | Behaviour |
|---|---|
| **Nothing** | no action (the app simply appears in the list) |
| **Ask me** | a dialog shows the app, destination, publisher and a warning if the port is unusual; you choose **Allow (always)**, **Just this once**, **Block 1 hour** or **Block forever** |
| **Block** | the app is cut automatically and you are notified |

Options: *keep it offline until I decide* (the app is held while the dialog is open), *answer timeout* and *if I don't answer* (default action).

## Schedules

*Rules tab → App internet schedules → Add rule*.
Pick a **target** (a group or a single app), **days**, **from–to** time and a **behaviour**:
- **Blocked in window** — e.g. *Games: Mon–Fri 09:00–17:00 blocked*.
- **Open only in window** — e.g. *Torrent client: open only 01:00–06:00*.

Rules can be enabled/disabled individually. The firewall follows the clock automatically.

## Default schedules

Out of the box (all editable, times local; "work days" = Saturday–Wednesday):

| Target | Behaviour | When |
|---|---|---|
| Updaters | open only in window | every day 01:00–07:00 |
| Torrent clients | open only in window | every day 01:00–07:00 |
| Games | blocked in window | work days 09:00–17:00 |
| Messengers | blocked in window | every day 00:00–07:00 |
| Messengers (focus) | blocked in window | work days 10:00–12:00 |

## App groups

Groups match apps by keywords in the name or path (comma separated). Built-in groups: **Messengers** (Telegram, WhatsApp, Signal, Discord, Eitaa, Bale, Rubika, Teams, Slack …),
**Browsers**, **Games** (Steam, Epic, Battle.net, Riot, Ubisoft, Minecraft …), **Updaters**, **Cloud** (OneDrive, Dropbox, Google Drive, iCloud …),
**Torrent / download managers**, **Mail**, **Remote desktop** (AnyDesk, TeamViewer, RustDesk …).
Use **Add group** / **Edit** / **Restore defaults**. The *Includes* list shows which already-seen apps match.

## Profiles

A profile = a set of groups (plus extra apps) to cut, optionally with **Quiet** (no NabzNet alerts).
Built-in profiles:

| Profile | Cuts | Quiet |
|---|---|---|
| Work mode | games, torrent | no |
| Game mode | updaters, cloud, torrent | yes |
| Saver | games, updaters, cloud, torrent | no |
| Movie mode | messengers, updaters, cloud, torrent | yes |
| Personal | messengers, mail, remote, cloud | yes |
| Night | messengers, games, updaters | yes |

Select one and press **Apply**; **Deactivate** restores access.
**Save current state** turns the apps you've blocked right now into a new profile. Profiles can also be applied from the web dashboard.

<img src="../screenshots/ui-en-aurora-dark-rules.png" width="300">

## Quota action

*Settings → Quota → When quota is full*: **Alert only**, **Block top 3 apps** or **Block all apps** — blocked until the next day, and the count is reported.

## Windows Update guard

*Settings → Windows → Block Windows Update downloads* stops update downloads using several layers (services, registry policy,
firewall rule) and a **watchdog** that re-applies them if Windows undoes them. From the Tools tab (or the web dashboard) you can
**allow updates for 1 hour**, after which the guard re-engages.

## Safety notes

- Blocking is per program path or per IP you chose — NabzNet doesn't touch DNS or routing.
- Blocking `svchost.exe` affects many Windows services — prefer the Windows Update guard.
- Rules created by NabzNet are visible in *Windows Defender Firewall with Advanced Security* (filter by name `NabzNet`).
