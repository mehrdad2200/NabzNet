/* NabzNet web dashboard — translations (fa / en) */
"use strict";
(function () {
  var NP = window.NP;
  var L = {
    fa: {
      wall: "داشبورد", monitor: "مانیتور زنده", apps: "برنامه‌ها", conns: "اتصال‌ها", map: "نقشه", history: "تاریخچه", tools: "ابزارها", rules: "قوانین", radio: "رادیو", events: "رویدادها", settings: "تنظیمات",
      w_clock: "ساعت و تاریخ", w_weather: "آب‌وهوا", w_net: "سرعت اینترنت", w_ping: "پینگ", w_quota: "سهمیه", w_cpu: "پردازنده", w_ram: "حافظه", w_gpu: "کارت گرافیک", w_temp: "دما", w_disk: "دیسک‌ها", w_procs: "پرمصرف‌ترین پردازه‌ها", w_apps: "پرمصرف‌ترین برنامه‌ها (شبکه)", w_conns: "اتصال‌ها", w_map: "نقشه‌ی مقصدها", w_radio: "رادیو اینترنتی", w_events: "رویدادها", w_sysinfo: "اطلاعات سیستم", w_speed: "تست سرعت",
      uptime: "روشن بودن سیستم", loading: "در حال دریافت…", w_err: "آب‌وهوا در دسترس نیست", w_feels: "احساس", w_hum: "رطوبت", w_wind: "باد",
      wmo_clear: "آسمان صاف", wmo_partly: "کمی ابری", wmo_cloud: "ابری", wmo_fog: "مه", wmo_drizzle: "نم‌نم باران", wmo_rain: "باران", wmo_snow: "برف", wmo_storm: "رعد و برق",
      download: "دریافت", upload: "ارسال", peak: "رکورد", today: "امروز", offline: "آفلاین", jitter: "نوسان", loss: "افت", no_quota: "سهمیه‌ای تنظیم نشده", domestic: "داخلی (ایران)", international: "بین‌المللی",
      cores: "هسته‌ها", temp: "دما", used: "مصرف", no_gpu: "کارت گرافیک پیدا نشد", fan: "فن", power: "توان", idle: "بدون ترافیک", connections: "اتصال", stations: "ایستگاه‌ها", no_station: "ایستگاهی انتخاب نشده", playing: "در حال پخش", paused: "متوقف", no_events: "رویدادی نیست", public_ip: "IP عمومی",
      run: "اجرا", running: "در حال اجرا…", search: "جستجو…", c_app: "برنامه", total: "مجموع", live: "لحظه‌ای", action: "عملیات", unblock: "وصل", block: "قطع", h1: "۱ ساعت", blocked: "قطع‌شده", all: "همه", remote: "مقصد", country: "کشور", city: "شهر", isp: "ارائه‌دهنده", state: "وضعیت", domain: "دامنه",
      h_daily: "مصرف روزانه", h_hours: "ساعت‌های پرمصرف امروز", h_cycles: "دوره‌های سهمیه", domains: "دامنه‌ها", countries: "کشورها", windows: "ویندوز", wu: "آپدیت ویندوز: ۱ ساعت اجازه", dns: "سنجش DNS", lanscan: "اسکن شبکه", mtr: "مسیر شبکه (MTR)", ports: "اسکن پورت", host: "آدرس یا IP", router: "صفحه‌ی مودم",
      profiles: "پروفایل‌ها", scheds: "زمان‌بندی‌ها", ipb: "IPهای بلاک‌شده", apply: "اعمال", off_p: "غیرفعال", log: "لاگ", none: "—", report: "گزارش کامل", export_sys: "خروجی CSV مانیتور",
      m_net: "سرعت شبکه", m_ping: "تأخیر (پینگ)", m_cpu: "پردازنده", m_ram: "حافظه", m_gpu: "گرافیک", m_temp: "دماها",
      s_dash: "این دستگاه", s_themes: "تم و چیدمان (۱۰ مدل)", s_widgets: "ابزارک‌های این چیدمان", s_display: "حالت نمایش (تمام‌صفحه)", s_pc: "تنظیمات NabzNet روی کامپیوتر",
      language: "زبان", units: "واحد سرعت", clock24: "ساعت ۲۴ ساعته", fahrenheit: "دمای فارنهایت", city_ph: "خالی = خودکار", refresh: "تازه‌سازی", widgets_note: "ابزارک‌ها فقط برای همین دستگاه و همین چیدمان ذخیره می‌شوند.",
      start_display: "شروع حالت نمایش", display_note: "برای دستگاه قدیمی/تبلت: صفحه را تمام‌صفحه می‌کند. با لمس صفحه، نوار کنترل ظاهر می‌شود. زمان خاموش شدن صفحه را در تنظیمات دستگاه روی «هرگز» بگذارید.",
      rotate: "چرخش خودکار چیدمان", off: "خاموش", auto_dim: "کم‌نور شدن شبانه", dim_hours: "از ساعت / تا ساعت",
      gauge_ring: "حلقه", gauge_arc: "نیم‌دایره", gauge_dial: "عقربه‌ای", gauge_seg: "قطعه‌ای", gauge_bar: "نواری",
      set_alert_quota: "هشدار سهمیه", set_alert_offline: "هشدار قطعی", set_alert_quality: "هشدار کیفیت", set_alert_ip: "هشدار تغییر IP", set_alert_speed: "هشدار مصرف ناگهانی", set_alert_new: "اعلان برنامه‌ی جدید", set_alert_forecast: "هشدار پیش‌بینی", set_alert_port: "هشدار پورت غیرمعمول", set_lan_watch: "هشدار دستگاه ناشناس", set_geo_on: "موقعیت IP", set_daily_gb: "سهمیه‌ی روزانه (GB)", set_monthly_gb: "سهمیه‌ی دوره (GB)", set_newapp_mode: "برنامه‌ی جدید", set_pill_mode: "حالت قرص", set_bits: "واحد بیت", set_dnd: "مزاحم نشو", set_quiet_on: "ساعات آرام", set_pill_style: "شکل قرص",
      ask: "بپرس", both: "هر دو", sum: "جمع",
      r_search: "جستجوی ایستگاه…", r_any: "همه‌ی کشورها", r_all: "نتایج", r_favs: "علاقه‌مندی‌ها", r_none: "ایستگاهی پیدا نشد", r_fail: "دریافت ایستگاه‌ها ناموفق بود", r_play_url: "پخش آدرس", r_sleep_off: "بدون تایمر خواب"
    },
    en: {
      wall: "Dashboard", monitor: "Live monitor", apps: "Apps", conns: "Connections", map: "Map", history: "History", tools: "Tools", rules: "Rules", radio: "Radio", events: "Events", settings: "Settings",
      w_clock: "Clock & date", w_weather: "Weather", w_net: "Internet speed", w_ping: "Ping", w_quota: "Quota", w_cpu: "CPU", w_ram: "Memory", w_gpu: "Graphics card", w_temp: "Temperatures", w_disk: "Disks", w_procs: "Top processes", w_apps: "Top apps (network)", w_conns: "Connections", w_map: "Destinations map", w_radio: "Internet radio", w_events: "Events", w_sysinfo: "System info", w_speed: "Speed test",
      uptime: "Uptime", loading: "Loading…", w_err: "Weather unavailable", w_feels: "Feels", w_hum: "Humidity", w_wind: "Wind",
      wmo_clear: "Clear sky", wmo_partly: "Partly cloudy", wmo_cloud: "Cloudy", wmo_fog: "Fog", wmo_drizzle: "Drizzle", wmo_rain: "Rain", wmo_snow: "Snow", wmo_storm: "Thunderstorm",
      download: "Download", upload: "Upload", peak: "Peak", today: "Today", offline: "Offline", jitter: "jitter", loss: "loss", no_quota: "No quota set", domestic: "Domestic (Iran)", international: "International",
      cores: "Cores", temp: "Temp", used: "Used", no_gpu: "No GPU found", fan: "Fan", power: "Power", idle: "No traffic", connections: "Connections", stations: "Stations", no_station: "No station selected", playing: "Playing", paused: "Paused", no_events: "No events", public_ip: "Public IP",
      run: "Run", running: "Running…", search: "Search…", c_app: "App", total: "Total", live: "Live", action: "Action", unblock: "Unblock", block: "Block", h1: "1 hour", blocked: "Blocked", all: "All", remote: "Remote", country: "Country", city: "City", isp: "Provider", state: "State", domain: "Domain",
      h_daily: "Daily usage", h_hours: "Today by hour", h_cycles: "Quota cycles", domains: "Domains", countries: "Countries", windows: "Windows", wu: "Windows Update: allow 1 h", dns: "DNS benchmark", lanscan: "LAN scan", mtr: "Network path (MTR)", ports: "Port scan", host: "Host or IP", router: "Router page",
      profiles: "Profiles", scheds: "Schedules", ipb: "Blocked IPs", apply: "Apply", off_p: "Deactivate", log: "Log", none: "—", report: "Full report", export_sys: "Monitor CSV",
      m_net: "Network speed", m_ping: "Latency", m_cpu: "CPU", m_ram: "Memory", m_gpu: "Graphics", m_temp: "Temperatures",
      s_dash: "This device", s_themes: "Theme & layout (10 designs)", s_widgets: "Widgets in this layout", s_display: "Display mode (fullscreen)", s_pc: "NabzNet settings on the PC",
      language: "Language", units: "Speed unit", clock24: "24-hour clock", fahrenheit: "Fahrenheit", city_ph: "empty = automatic", refresh: "Refresh", widgets_note: "Widget choices are saved for this device and layout only.",
      start_display: "Start display mode", display_note: "For an old phone/tablet: goes fullscreen. Tap the screen to show the control bar. Set the device's screen timeout to Never.",
      rotate: "Auto-rotate layouts", off: "Off", auto_dim: "Dim at night", dim_hours: "From hour / to hour",
      gauge_ring: "Ring", gauge_arc: "Arc", gauge_dial: "Dial", gauge_seg: "Segments", gauge_bar: "Bars",
      set_alert_quota: "Quota alerts", set_alert_offline: "Outage alerts", set_alert_quality: "Quality alerts", set_alert_ip: "IP change alerts", set_alert_speed: "Sudden usage alerts", set_alert_new: "New app notices", set_alert_forecast: "Forecast alerts", set_alert_port: "Unusual port alerts", set_lan_watch: "Unknown device alerts", set_geo_on: "IP location", set_daily_gb: "Daily quota (GB)", set_monthly_gb: "Cycle quota (GB)", set_newapp_mode: "New apps", set_pill_mode: "Pill mode", set_bits: "Bits unit", set_dnd: "Do not disturb", set_quiet_on: "Quiet hours", set_pill_style: "Pill shape",
      ask: "Ask", both: "Both", sum: "Sum",
      r_search: "Search stations…", r_any: "All countries", r_all: "Results", r_favs: "Favorites", r_none: "No stations found", r_fail: "Could not load stations", r_play_url: "Play URL", r_sleep_off: "No sleep timer"
    }
  };
  NP.t = function (k, v) {
    var s = (L[NP.lang] && L[NP.lang][k]) || L.en[k] || k;
    if (v) for (var i in v) s = s.replace("{" + i + "}", v[i]);
    return s;
  };
})();
