# FAQ & troubleshooting

[فارسی](../fa/faq-troubleshooting.md) · [Back to README](../../README.md)

## Setup

**Why does NabzNet need Administrator?** Counting per-app traffic (WinDivert) and creating firewall rules both require it.
It relaunches itself elevated; the optional autostart uses a scheduled task so you don't get a UAC prompt on every boot.

**Per-app numbers are empty / only total speed shows.** `pydivert` or its WinDivert driver is missing or blocked.
Run `pip install pydivert`, start as Administrator, and run `python -m nabznet --diag`. Some antivirus products block WinDivert — add an exception.

**Does it work with a VPN?** Yes; choose the adapter in *Settings → General → Traffic source* (auto / a specific adapter) if numbers look doubled or missing.

**The pill disappeared.** Right-click the tray icon → **Show pill / reset position**, or press **Ctrl+Alt+N** to open the panel and check *Settings → On-screen pill* (placement: tray / floating).
Windows doesn't keep third-party widgets on the taskbar, so NabzNet places the pill beside it. *Settings → Data → Reset panel position* fixes a lost panel.

**The hotkey does nothing.** Another program owns the combination — pick another key in *Settings → General*.

## Installing, upgrading, uninstalling

**Does the installer start NabzNet with Windows?** Yes, if you keep the *Start NabzNet automatically* box ticked (default). It creates a scheduled task named `NabzNet` that runs elevated at logon, so Windows shows no UAC prompt. You can also switch it in *Settings → General → Start with Windows*.

**Upgrade:** run the new Setup over the old version; settings and statistics are kept.

**Uninstall:** *Settings → Apps → NabzNet → Uninstall*. You are asked (1) whether to remove the firewall rules NabzNet created and undo the Windows Update guard — answer *Yes* unless you want blocked apps to stay blocked — and (2) whether to delete your settings and statistics.

**Silent install / uninstall (IT):** `NabzNet-Setup-x.y.z.exe /VERYSILENT /TASKS="autostart"` and `"C:\Program Files\NabzNet\unins000.exe" /VERYSILENT` (silent uninstall always cleans up firewall rules).

**SmartScreen / antivirus warns about the installer.** The installer is not code-signed (certificates cost money), so Windows SmartScreen may show "unknown publisher" — choose *More info → Run anyway*. Compare the SHA-256 shown in the Release with `certutil -hashfile NabzNet-Setup-x.y.z.exe SHA256`. Because NabzNet loads a packet-capture driver (WinDivert), some antivirus products flag it; the source is open and you can build the installer yourself.

## Blocking

**I blocked an app but it still connects.** Some apps use several executables or services (browsers, Store apps). Block each in the list, or use a
group/profile. Check the rule in *Windows Defender Firewall with Advanced Security* (filter `NabzNet`). Make sure no other firewall/VPN overrides it.

**How do I remove every rule NabzNet made?** *Settings → Data → Clear firewall rules*, or delete rules named `NabzNet …` manually.

**I uninstalled NabzNet and an app is still blocked.** Rules persist by design. Open NabzNet and clean the firewall, or remove the rules manually.

## Quotas & statistics

**Why don't my numbers match my ISP?** NabzNet counts at your PC. Router traffic, other devices, ISP overhead and free/"night" traffic differ.
Use *Night package* for free hours and *price per GB* for cost estimates.

**Jalali (Persian) month quota?** *Settings → Quota → Quota cycle calendar → Jalali* and set the cycle start day.

**Can I move my data to another PC?** *Settings → Data → Back up*, then *Restore* on the new machine.

## Web dashboard

**The page doesn't open from my phone.** Same Wi-Fi/LAN? Correct IP and port? The Windows network profile must be **Private** (NabzNet's allow rule is private-only).
A VPN on the PC or "client isolation" on the router can also block it.

**"Forbidden".** The token in the link is wrong or was regenerated, or the request didn't come from a private address.

**Weather/radio don't load.** They need internet access from the **PC** (the PC fetches them for the page). Check your city name in the web settings.

## Privacy: what leaves my PC?

NabzNet has no account, no telemetry and no cloud. Statistics stay in `%APPDATA%\NabzNet`. Optional online lookups made **by your PC**:

| Feature | Service | Switch off |
|---|---|---|
| IP → country/city/ISP | ip-api.com / ipwho.is | *Settings → General → Destination IP location & flag* |
| Public IP | ipify | public-IP alerts off |
| Country flags | flagcdn.com | with the location switch |
| Weather (web dashboard) | open-meteo.com | don't open the weather widget |
| MAC vendor names (LAN scan) | macvendors.com | don't run LAN scan |
| Speed test | the provider you choose | don't run tests |
| Internet radio | stream/station servers | don't use the radio |
| Webhook | URL you enter | leave empty |

Domains are learned locally from TLS SNI and reverse DNS; packet contents are not stored.

## Still stuck?

Run `python -m nabznet --diag` (Administrator CMD) and open an [issue](../../../../issues) with the output and your Windows version.
Remove anything private first. Logs: `%APPDATA%\NabzNet\nabznet.log`.
