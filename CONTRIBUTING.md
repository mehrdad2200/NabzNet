# Contributing / مشارکت

Thank you for helping! · ممنون که کمک می‌کنید!

## Quick start

```bat
git clone https://github.com/mehrdad2200/NabzNet.git
cd NabzNet
pip install -r requirements-dev.txt
python -m pytest -q
python -m pyflakes nabznet tests tools
```
Tests run headless on any OS (`QT_QPA_PLATFORM=offscreen` is set by the test-suite). The traffic engine itself needs Windows + Administrator;
for UI work on any OS use `python tools/demo_harness.py serve` (see [docs/architecture.md](docs/architecture.md)).

## Guidelines

- **Both languages**: every user-visible string needs a Persian and an English version (`nabznet/i18n.py`, `nabznet/web/static/js/i18n.js`).
- **Small, focused pull requests** with a clear description; add or update tests when behaviour changes.
- **No new heavy dependencies.** The web dashboard must remain self-contained (no CDN).
- **Security first**: never weaken the token / private-IP checks, never add network calls that send user data.
- **Icon / installer**: `python tools/make_icon.py` regenerates the icon; `build_installer.bat` builds the Setup exe (Inno Setup 6). Keep `installer/nabznet.iss` UTF-8 *with BOM* (it contains Persian text).
- **UI changes** → regenerate screenshots: `python tools/make_screenshots.py all`, and update the docs in `docs/en` and `docs/fa`.
- By contributing you agree your work is released under **GPL-3.0-or-later** (see [LICENSE](LICENSE)).

## گزارش خطا و پیشنهاد

از قالب‌های issue استفاده کنید و حتماً خروجی `python -m nabznet --diag` و نسخه‌ی ویندوز را بگذارید (اطلاعات خصوصی را پاک کنید).
ترجمه‌ی اصلاحی و بهبود متن فارسی هم بسیار ارزشمند است.
