<div dir="rtl" align="right">

# داشبورد وب

[English](../en/web-dashboard.md) · [بازگشت به README](../../README.fa.md)

نبض‌نت را از گوشی، تبلت یا کامپیوتر دیگرِ هم‌شبکه ببینید (و کنترل کنید).

## روشن کردن

*تنظیمات ← امکانات بیشتر ← داشبورد وب (موبایل و شبکه‌ی محلی)* را روشن کنید. نبض‌نت **آدرس** و **کد QR** را نشان می‌دهد:

</div>

```
http://<PC-IP>:8765/?t=<TOKEN>
```

<div dir="rtl" align="right">

- درگاه پیش‌فرض **۸۷۶۵** است (قابل تغییر). نبض‌نت فقط روی پروفایل **خصوصی** ویندوز یک قانون *اجازه* برای این درگاه می‌سازد.
- **توکن** اجباری است. **توکن جدید**، لینک قبلی را فوراً باطل می‌کند.
- فقط **آدرس‌های خصوصی/شبکه‌ی محلی** پذیرفته می‌شوند — درخواست از IP عمومی رد می‌شود.
- HTTP ساده در شبکه‌ی محلی است. هرگز این درگاه را روی اینترنت **باز (Port Forward) نکنید**.

## صفحه‌ها

<table>
<tr>
<td><img src="../screenshots/web-fa-wall.png" width="330"><br><b>داشبورد</b> (دیوار): ساعت، سرعت، CPU/RAM/GPU، آب‌وهوا، حلقه‌های سهمیه، پینگ، پرمصرف‌ها</td>
<td><img src="../screenshots/web-fa-monitor.png" width="330"><br><b>مانیتور زنده</b>: سرعت، تأخیر، CPU، حافظه، GPU، دماها</td>
</tr>
<tr>
<td><img src="../screenshots/web-fa-apps.png" width="330"><br><b>برنامه‌ها</b>: جدول قابل مرتب‌سازی، جست‌وجو، دکمه‌های «۱ ساعت» و «مسدود»، CSV</td>
<td><img src="../screenshots/web-fa-conns.png" width="330"><br><b>اتصال‌ها</b>: جدول زنده‌ی اتصال‌ها با پرچم</td>
</tr>
<tr>
<td><img src="../screenshots/web-fa-map.png" width="330"><br><b>نقشه</b>: مقصدهای امروز + جدول کشورها</td>
<td><img src="../screenshots/web-fa-history.png" width="330"><br><b>تاریخچه</b>: ستون روزانه، امروز به‌تفکیک ساعت، دوره‌های سهمیه، برنامه‌ها، دامنه‌ها، گزارش کامل</td>
</tr>
<tr>
<td><img src="../screenshots/web-fa-tools.png" width="330"><br><b>ابزارها</b>: پینگ، تست سرعت، DNS، اسکن LAN، MTR، پورت‌ها، آپدیت ویندوز</td>
<td><img src="../screenshots/web-fa-rules.png" width="330"><br><b>قوانین</b>: پروفایل‌ها، زمان‌بندی‌ها، IPهای مسدود</td>
</tr>
<tr>
<td><img src="../screenshots/web-fa-radio.png" width="330"><br><b>رادیو</b>: جست‌وجوی ایستگاه‌های اینترنتی با نام، کشور یا برچسب</td>
<td><img src="../screenshots/web-fa-settings.png" width="330"><br><b>تنظیمات</b>: زبان، تم، نرخ تازه‌سازی، بیت/بایت، ساعت ۲۴، شهر، ویجت‌ها</td>
</tr>
</table>

به‌علاوه **رویدادها** (لاگ هشدارها) و یک سربرگ با IP عمومی، تمام‌صفحه، انتخاب تم و کلید زبان (EN/FA).
داشبورد واکنش‌گراست؛ روی گوشی صفحه‌ها در یک ستون زیر هم قرار می‌گیرند:

<img src="../screenshots/web-fa-phone-monitor.png" width="190"> <img src="../screenshots/web-fa-phone-apps.png" width="190">

## تم‌ها و چیدمان‌ها (پریست)

ده پریست هم رنگ و هم چیدمان را عوض می‌کنند: `aurora`، `cockpit`، `neon`، `terminal`، `paper`، `sunset`، `ocean`، `mono`،
`rgb` (گیمینگ RGB) و `lcd` (LCD کهربایی قدیمی). از *تنظیمات* یا با لینک انتخاب کنید: `…/?t=TOKEN&preset=terminal`.

## حالت نمایش (کیوسک)

برای تبلت دیواری یا گوشی قدیمی:

</div>

```
http://<PC-IP>:8765/?t=<TOKEN>&display=1&preset=cockpit
```

<div dir="rtl" align="right">

صفحه‌ی *داشبورد* را تمام‌صفحه با پریست انتخابی باز می‌کند و ناوبری را پنهان می‌کند. در *تنظیمات* می‌توانید **چرخش خودکار چیدمان‌ها**
(تغییر پریست هر ۱ / ۲ / ۵ / ۱۵ دقیقه) و **کم‌نور شدن شبانه** (از ساعت / تا ساعت) را روشن کنید؛ صفحه از مرورگر می‌خواهد صفحه‌نمایش را روشن نگه دارد.
یک بار لمس کنید تا تمام‌صفحه شود (مرورگرها حرکت کاربر را لازم دارند). مانیفست PWA اجازه‌ی «افزودن به صفحه‌ی اصلی» می‌دهد.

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

## چه چیزهایی از راه دور قابل کنترل است

از طریق `POST /api/cmd` داشبورد می‌تواند: یک برنامه را **مسدود/آزاد** کند (`block`)، **تست سرعت**، **بنچمارک DNS**، **اسکن LAN**، **MTR**،
**اسکن پورت** اجرا کند، **پروفایل** اعمال کند، **آپدیت ویندوز را یک ساعت مجاز** کند و فهرست محدودی از **تنظیمات** را تغییر دهد (`set`).
بقیه‌چیز فقط‌خواندنی است. هر کس لینک را داشته باشد این کارها را می‌تواند بکند — خصوصی نگهش دارید.

## API (HTTP)

همه‌ی درخواست‌ها توکن می‌خواهند: `?t=<TOKEN>` (برای GET) و برای POST هدر `X-NP: 1`. پاسخ‌ها JSON هستند.

| مسیر | خروجی |
|---|---|
| `GET /api/live` | سرعت‌های فعلی، نمودار، سهمیه‌ها، تأخیر، مجموع امروز، نشست |
| `GET /api/apps` | مصرف امروز و سرعت زنده‌ی هر برنامه، وضعیت مسدود |
| `GET /api/conns` | اتصال‌های فعال با کشور/شهر/ISP/دامنه |
| `GET /api/map` | نقاط مقصد برای نقشه و جدول کشورها |
| `GET /api/history?days=14` | مجموع روزانه، ساعت‌ها، دوره‌های سهمیه، برنامه‌ها، دامنه‌ها |
| `GET /api/tools` | آخرین نتایج پینگ / تست سرعت / DNS / LAN / MTR / پورت‌ها |
| `GET /api/rules` | پروفایل‌ها، زمان‌بندی‌ها، گروه‌ها، IPهای مسدود |
| `GET /api/settings` | زیرمجموعه‌ای از تنظیمات که رابط وب نشان می‌دهد |
| `GET /api/log` | رویدادهای اخیر |
| `GET /api/system` | CPU، بار هر هسته، RAM، swap، GPU، دماها، دیسک‌ها، پرمصرف‌ترین فرایندها |
| `GET /api/weather?city=` | آب‌وهوای فعلی و پیش‌بینی ۶ روزه (Open-Meteo) |
| `GET /api/radio?q=&cc=&tag=` | جست‌وجوی ایستگاه رادیو |
| `POST /api/cmd` | `{"cmd": "block", ...}` — فرمان‌ها: `block speedtest dns_bench lan_scan mtr ports profile wu_allow set` |

مثال:

</div>

```bash
curl "http://192.168.1.23:8765/api/live?t=YOUR_TOKEN"
curl -X POST "http://192.168.1.23:8765/api/cmd?t=YOUR_TOKEN" -H "X-NP: 1" -H "Content-Type: application/json" \
     -d '{"cmd":"speedtest"}'
```

<div dir="rtl" align="right">

(شکل دقیق JSON هر فرمان در `nabznet/controller.py ← web_cmd` و `nabznet/web/server.py` تعریف شده است.)

## فهرست امنیتی

- با لینک مثل رمز عبور رفتار کنید؛ اگر لو رفت، **توکن جدید** بسازید.
- فقط روی شبکه‌های مورد اعتماد استفاده کنید؛ هرگز درگاه را روی اینترنت باز نکنید.
- وقتی لازم نیست داشبورد را خاموش کنید (*تنظیمات ← امکانات بیشتر*).

</div>
