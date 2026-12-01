# Security policy / سیاست امنیتی

## Supported versions
Only the latest release receives security fixes.

## Reporting a vulnerability · گزارش آسیب‌پذیری
Please **do not open a public issue** for security problems. Report privately through GitHub →
*Security → Report a vulnerability* on this repository, or e-mail the author at mehrdad2200@gmail.com, or contact via the Telegram channel
[t.me/favme](https://t.me/favme) asking for a private channel. Include the NabzNet version, Windows version, steps to reproduce and impact.
You can expect an acknowledgement within a few days.

لطفاً مشکل امنیتی را در issue عمومی گزارش نکنید؛ از بخش *Security ← Report a vulnerability* گیت‌هاب استفاده کنید یا از طریق کانال
تلگرام [t.me/favme](https://t.me/favme) درخواست مسیر خصوصی بدهید.

## Threat model (short)
- NabzNet runs elevated (Administrator) to count traffic and edit firewall rules — keep your copy up to date and download releases only from this repository.
- The **web dashboard** is plain HTTP on the LAN, protected by a secret token and a private-IP check. Anyone with the link can read statistics and block/unblock apps.
  Never expose its port to the internet; regenerate the token if the link leaks.
- Statistics are stored unencrypted in `%APPDATA%\NabzNet`. Packet contents are never stored.
- Optional online lookups are listed in [docs/en/faq-troubleshooting.md](docs/en/faq-troubleshooting.md#privacy-what-leaves-my-pc).
