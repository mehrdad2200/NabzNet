<div align="center">

<img src="docs/logo.png" alt="لوگوی نبض‌نت" width="110">

# نبض‌نت · NabzNet

**مانیتور لحظه‌ای ترافیک اینترنت و فایروال برنامه‌به‌برنامه برای ویندوز — با رابط شیشه‌ای و داشبورد وب زنده**

[فارسی](README.fa.md) · [English](README.md)

![License](https://img.shields.io/badge/license-GPL--3.0-blue)
![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-0078d4)
![Python](https://img.shields.io/badge/python-3.9%2B-3776ab)
![UI](https://img.shields.io/badge/UI-PyQt6-41cd52)

<img src="docs/screenshots/ui-fa-aurora-dark-overview.png" alt="پنل نبض‌نت" width="330">
<img src="docs/screenshots/web-fa-wall.png" alt="داشبورد وب نبض‌نت" width="640">

</div>

<div dir="rtl" align="right">

> همه‌ی اسکرین‌شات‌های این مخزن از کد واقعی برنامه و با **داده‌ی نمایشی ساختگی** ساخته شده‌اند
> (`tools/make_screenshots.py`)؛ بنابراین هیچ اطلاعات شخصی‌ای در آن‌ها نیست. تاری شیشه‌ی ویندوز در تصاویر شبیه‌سازی شده است.

## نبض‌نت چیست؟

نبض‌نت یک «قرص سرعت» کوچک روی دسکتاپ شماست. با یک کلیک، پنل شیشه‌ای باز می‌شود و نشان می‌دهد **همین الان** چه برنامه‌ای
از اینترنت استفاده می‌کند، هر برنامه چقدر مصرف کرده، ترافیک به کجا می‌رود (کشور، شهر، ارائه‌دهنده) و با **یک کلیک می‌توانید
اینترنت هر برنامه را قطع کنید**. اگر داشبورد وب را روشن کنید، همین اطلاعات روی گوشی، یک تبلت قدیمی یا مانیتور دیواری هم زنده است.

این برنامه هم‌دسته‌ی ابزارهایی مثل DU Meter، NetWorx و GlassWire (کنتور مصرف + فایروال برنامه‌به‌برنامه) است؛
نسخه‌ای رایگان، متن‌باز و فارسی‌محور با سهمیه‌ی تقویم شمسی و تفکیک ترافیک داخلی/خارجی.

### امکانات اصلی

| | |
|---|---|
| **قرص سرعت** | ۱۵ شکل، اندازه/فونت/شفافیت، محو شدن در بیکاری، پالس رکورد، دانلود / آپلود / هر دو / مجموع، قابل جابه‌جایی |
| **پنل شیشه‌ای** | ۹ سبک شیشه‌ای × تیره/روشن/خودکار، هفت تب: نمای کلی · برنامه‌ها · اتصال‌ها · تاریخچه · ابزارها · قوانین · تنظیمات |
| **مصرف هر برنامه** | ترافیک لحظه‌ای و تجمعی هر برنامه (WinDivert + نگاشت پورت به PID)، پرمصرف‌ترین‌ها، تاریخچه‌ی ۳۶۵ روزه در SQLite |
| **کنترل فایروال** | قطع/وصل هر برنامه (دائم یا زمان‌دار)، مسدودسازی IP، پرسش برای برنامه‌ی جدید، زمان‌بندی، پروفایل‌ها (کار / بازی / فیلم / …) |
| **سهمیه** | سهمیه‌ی روزانه و دوره‌ای، دوره‌ی میلادی **یا شمسی**، **بسته‌ی شبانه** با دقت دقیقه، پیش‌بینی، برآورد هزینه، قطع خودکار هنگام پر شدن |
| **مقصد ترافیک** | پرچم کشور، شهر و ISP برای هر اتصال، نقشه‌ی جهان، **تفکیک داخلی (ایران) و خارجی**، نام دامنه (SNI/rDNS) |
| **ابزار شبکه** | پینگ (ICMP/TCP، چندهدفه)، تست سرعت (انتخاب سرویس، اجرای زمان‌بندی‌شده)، بنچمارک و تغییر DNS، اسکن LAN، MTR، اسکن پورت، پیشنهاد کانال وای‌فای |
| **هشدارها** | سهمیه، قطعی، افت کیفیت، تغییر IP عمومی، دستگاه ناشناس در LAN، پورت غیرعادی، برنامه‌ی جدید — اعلان **و وب‌هوک** |
| **نگهبان آپدیت ویندوز** | جلوگیری از دانلود آپدیت (سرویس‌ها + رجیستری + فایروال + نگهبان) با اجازه‌ی موقت یک‌ساعته |
| **داشبورد وب** | ۱۰ تم/چیدمان، **حالت نمایش** (کیوسک) برای گوشی/تبلت قدیمی، CPU/RAM/GPU/دما، آب‌وهوا، رادیو اینترنتی، خروجی CSV، اتصال با QR |
| **بیشتر** | ویجت بزرگ دسکتاپ، اورلی داخل بازی، گزارش HTML خودکار، میان‌بر سراسری (Ctrl+Alt+N)، پشتیبان‌گیری و بازیابی |
| **دوزبانه** | رابط کامل فارسی (راست‌به‌چپ) و انگلیسی — هم در برنامه‌ی دسکتاپ و هم در داشبورد وب |

## اسکرین‌شات‌ها

### پنل دسکتاپ

<table>
<tr>
<td align="center"><img src="docs/screenshots/ui-fa-aurora-dark-overview.png" width="230"><br><b>نمای کلی</b><br>سرعت زنده، نمودار، سهمیه، پرمصرف‌ها</td>
<td align="center"><img src="docs/screenshots/ui-fa-aurora-dark-apps.png" width="230"><br><b>برنامه‌ها</b><br>مصرف هر برنامه، مسدودسازی با یک کلیک</td>
<td align="center"><img src="docs/screenshots/ui-fa-aurora-dark-connections.png" width="230"><br><b>اتصال‌ها</b><br>IP، کشور، وضعیت</td>
<td align="center"><img src="docs/screenshots/ui-fa-aurora-dark-history.png" width="230"><br><b>تاریخچه</b><br>نمودار روزانه/ساعتی، نقشه‌ی حرارتی</td>
</tr>
<tr>
<td align="center"><img src="docs/screenshots/ui-fa-aurora-dark-tools.png" width="230"><br><b>ابزارها</b><br>پینگ، تست سرعت، DNS، LAN</td>
<td align="center"><img src="docs/screenshots/ui-fa-aurora-dark-rules.png" width="230"><br><b>قوانین</b><br>پروفایل، زمان‌بندی، گروه‌ها</td>
<td align="center"><img src="docs/screenshots/ui-fa-aurora-dark-settings.png" width="230"><br><b>تنظیمات</b><br>ظاهر، قرص، سهمیه، هشدار</td>
<td align="center"><img src="docs/screenshots/big-widget-fa-aurora-dark.png" width="230"><br><b>ویجت بزرگ</b><br>نمودار زنده‌ی قابل تغییر اندازه</td>
</tr>
</table>

### رابط انگلیسی

<table>
<tr>
<td align="center"><img src="docs/screenshots/ui-en-aurora-dark-overview.png" width="230"></td>
<td align="center"><img src="docs/screenshots/ui-en-aurora-dark-apps.png" width="230"></td>
<td align="center"><img src="docs/screenshots/ui-en-aurora-dark-rules.png" width="230"></td>
<td align="center"><img src="docs/screenshots/ui-en-aurora-dark-settings.png" width="230"></td>
</tr>
</table>

### سبک‌های شیشه‌ای و قرص سرعت

<table>
<tr>
<td align="center"><img src="docs/screenshots/ui-en-neon-dark-overview.png" width="200"><br>نئون</td>
<td align="center"><img src="docs/screenshots/ui-fa-sunset-dark-overview.png" width="200"><br>غروب</td>
<td align="center"><img src="docs/screenshots/ui-en-ocean-dark-overview.png" width="200"><br>اقیانوس</td>
<td align="center"><img src="docs/screenshots/ui-en-frosted-light-overview.png" width="200"><br>مات (روشن)</td>
<td align="center"><img src="docs/screenshots/pill-shapes-fa-aurora-dark.png" width="150"><br>۱۵ شکل قرص</td>
</tr>
</table>

### داشبورد وب

از هر دستگاه در شبکه‌ی محلی (گوشی، تبلت، کامپیوتر دیگر) باز می‌شود. همه‌ی تصاویر زیر نمای واقعی داشبورد هستند.

<table>
<tr>
<td><img src="docs/screenshots/web-fa-monitor.png" width="420"><br><b>مانیتور زنده</b></td>
<td><img src="docs/screenshots/web-fa-apps.png" width="420"><br><b>برنامه‌ها</b> — مسدود/آزاد از مرورگر</td>
</tr>
<tr>
<td><img src="docs/screenshots/web-fa-map.png" width="420"><br><b>نقشه‌ی جهان</b> مقصدهای امروز</td>
<td><img src="docs/screenshots/web-fa-history.png" width="420"><br><b>تاریخچه</b> و دوره‌های سهمیه</td>
</tr>
<tr>
<td><img src="docs/screenshots/web-fa-tools.png" width="420"><br><b>ابزارها</b> — تست سرعت، DNS، LAN، MTR</td>
<td><img src="docs/screenshots/web-en-wall.png" width="420"><br><b>نسخه‌ی انگلیسی</b></td>
</tr>
</table>

**حالت نمایش (کیوسک)** — ۱۰ پریست برای مانیتور دیواری و تبلت قدیمی (`/?t=TOKEN&display=1&preset=cockpit`):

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

<img src="docs/screenshots/web-fa-phone-monitor.png" width="200"> <img src="docs/screenshots/web-fa-phone-apps.png" width="200">

تصاویر بیشتر (همه‌ی صفحه‌ها × دو زبان): [`docs/screenshots/`](docs/screenshots)

## نصب

### روش الف — نصاب (پیشنهادی)
فایل **`NabzNet-Setup-x.y.z.exe`** را از صفحه‌ی [Releases](../../releases) دانلود و اجرا کنید.

- در `C:\Program Files\NabzNet` نصب می‌شود، میان‌بر منوی Start (و اختیاری آیکون دسکتاپ) و حذف‌کننده‌ی استاندارد (*Settings ← Apps*) می‌سازد.
- **با روشن شدن ویندوز خودکار اجرا می‌شود** — یک گزینه در ویزارد (به‌صورت پیش‌فرض روشن). از «وظیفه‌ی زمان‌بندی‌شده» استفاده می‌کند و در هر ورود به ویندوز پنجره‌ی UAC نمی‌آید.
- نصب نسخه‌ی جدید روی قدیمی، تنظیمات و آمار شما را نگه می‌دارد.
- هنگام حذف، می‌پرسد قانون‌های فایروالی که نبض‌نت ساخته حذف شود (و نگهبان آپدیت ویندوز برگردد) و آیا داده‌هایتان هم پاک شود.
- نصب بی‌صدا برای مدیران شبکه: `NabzNet-Setup-x.y.z.exe /VERYSILENT /TASKS="autostart"`.
- کنار هر Release یک فایل `.sha256` هست تا صحت دانلود را بررسی کنید.

نبض‌نت برای شمارش ترافیک هر برنامه و ساخت قانون فایروال به دسترسی Administrator نیاز دارد؛ نصاب این را خودش تنظیم می‌کند.

### روش ب — از سورس
</div>

```bat
git clone https://github.com/mehrdad2200/NabzNet.git
cd NabzNet
install_requirements.bat          :: یا: pip install -r requirements.txt
pythonw run_nabznet.pyw           :: بدون کنسول؛ یا: python -m nabznet
python -m nabznet --diag          :: عیب‌یابی (در CMD با دسترسی Administrator)
```

<div dir="rtl" align="right">

نیازمندی‌ها: **ویندوز ۱۰/۱۱**، **پایتون ۳.۹ به بالا**، دسترسی Administrator. وابستگی‌ها: `PyQt6`، `psutil`، `pydivert`
(درایور WinDivert همراه آن نصب می‌شود). شمارش ترافیک هر برنامه به `pydivert` نیاز دارد؛ بدون آن فقط سرعت کل را می‌بینید.

> نبض‌نت فقط برای ویندوز است. تست‌ها و ابزارهای دمو روی لینوکس/مک (بدون نمایشگر) هم اجرا می‌شوند، اما موتور ترافیک نه.

### ساخت نصاب شخصی
</div>

```bat
build_exe.bat          :: dist\NabzNet\NabzNet.exe  (PyInstaller یک‌پوشه‌ای، مانیفست UAC، آیکون برنامه)
build_installer.bat    :: dist\NabzNet-Setup-<version>.exe  (به Inno Setup 6 نیاز دارد)
```

<div dir="rtl" align="right">

با push کردن یک تگ مثل `v3.3.0` گیت‌هاب اکشنز تست‌ها را اجرا می‌کند، نصاب را می‌سازد و همراه SHA-256 به یک Release تازه اضافه می‌کند
(`.github/workflows/release.yml`). تگ باید با نسخه‌ی `pyproject.toml` یکی باشد.

## تور سریع

۱. برنامه را **اجرا کنید** — یک قرص سرعت روی دسکتاپ ظاهر می‌شود (راست‌کلیک = منو، چرخ ماوس روی قرص = تغییر دانلود/آپلود/هر دو/مجموع).
۲. **روی قرص کلیک کنید** (یا **Ctrl+Alt+N**) تا پنل باز شود. با دکمه‌ی سنجاق می‌توانید بازش نگه دارید.
۳. **تب برنامه‌ها** ← کلید کنار هر برنامه را بزنید تا اینترنتش قطع شود؛ مرتب‌سازی بر اساس سرعت، مصرف یا نام.
۴. **تنظیمات ← داشبورد وب** ← روشن کنید و **کد QR** را با گوشی (روی همان وای‌فای) اسکن کنید.
۵. **تب قوانین** ← پروفایلی مثل «حالت بازی» یا «حالت فیلم» را اعمال کنید، یا زمان‌بندی بسازید؛ مثلاً «بازی‌ها ۹ تا ۱۷ ممنوع».

راهنماهای کامل:

| راهنما | |
|---|---|
| [راهنمای کاربر](docs/fa/user-guide.md) | قرص، تب‌های پنل، ویجت‌ها، تنظیمات، میان‌برها |
| [فایروال، قوانین و پروفایل‌ها](docs/fa/firewall-and-rules.md) | مسدودسازی، پرسش برنامه‌ی جدید، زمان‌بندی، نگهبان آپدیت ویندوز |
| [داشبورد وب](docs/fa/web-dashboard.md) | صفحه‌ها، پریست‌ها، حالت نمایش، امنیت، API |
| [پرسش‌های متداول و عیب‌یابی](docs/fa/faq-troubleshooting.md) | مشکلات رایج، حریم خصوصی، محل داده‌ها |
| [معماری](docs/architecture.md) | برای مشارکت‌کنندگان (انگلیسی) |

## امنیت و حریم خصوصی

- همه‌ی آمار روی کامپیوتر خودتان در `%APPDATA%\NabzNet` می‌ماند (SQLite + JSON). خود نبض‌نت چیزی را جایی آپلود نمی‌کند.
- داشبورد وب **فقط از آدرس‌های خصوصی/شبکه‌ی محلی و فقط با توکن مخفی** داخل لینک باز می‌شود.
  هر کس لینک را داشته باشد می‌تواند آمار را ببیند و برنامه‌ها را مسدود/آزاد کند — مثل رمز عبور با آن رفتار کنید؛ در تنظیمات توکن جدید بسازید.
- جست‌وجوهای آنلاین اختیاری (هرکدام در تنظیمات قابل خاموش شدن است): موقعیت جغرافیایی IP (ip-api.com)، آب‌وهوا (Open-Meteo)،
  IP عمومی (ipify / ipwho.is)، پرچم کشورها (flagcdn.com)، سازنده‌ی MAC (macvendors.com)، سرورهای تست سرعت و رادیو.
  جزئیات: [پرسش‌های متداول ← حریم خصوصی](docs/fa/faq-troubleshooting.md).
- آسیب‌پذیری پیدا کردید؟ [SECURITY.md](SECURITY.md) را بخوانید.

## توسعه

</div>

```bat
pip install -r requirements-dev.txt
python -m pytest -q            :: ۴۹ تست (Qt بدون نمایشگر، پوشه‌ی داده‌ی موقت)
python -m pyflakes nabznet tests tools
python tools/demo_harness.py serve --lang fa     :: اجرای کد واقعی رابط/وب روی داده‌ی ساختگی (هر سیستم‌عاملی)
python tools/make_screenshots.py all             :: ساخت دوباره‌ی docs/screenshots
python tools/make_icon.py                        :: ساخت دوباره‌ی آیکون برنامه (.ico/.png)
```

<div dir="rtl" align="right">

مشارکت شما خوش‌آمد است — [CONTRIBUTING.md](CONTRIBUTING.md). تاریخچه‌ی نسخه‌ها: [CHANGELOG.md](CHANGELOG.md).

## سازنده

**مهرداد آزادگان (Mehrdad Azadegan)** · [GitHub](https://github.com/mehrdad2200) · [کانال تلگرام](https://t.me/favme) · [mehrdad2200@gmail.com](mailto:mehrdad2200@gmail.com)

## مجوز

[GPL-3.0-or-later](LICENSE). نبض‌نت از PyQt6 (GPL v3 / تجاری) استفاده می‌کند و بنابراین کل پروژه تحت GPL منتشر می‌شود.
اجزای شخص ثالث و مجوزهایشان: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
DU Meter، GlassWire و NetWorx علامت تجاری صاحبانشان هستند و نبض‌نت هیچ وابستگی‌ای به آن‌ها ندارد.

</div>
