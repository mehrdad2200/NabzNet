"""ترجمه‌ی فارسی/انگلیسی رابط (دیکشنری TXT و شیء T)."""
from nabznet._shared import publishes


BITS = False


LANG = "fa"


TXT = {
    "fa": {
        "apps": "برنامه‌ها", "today": "امروز", "blocked": "مسدود", "down": "دریافت", "up": "ارسال",
        "idle": "بدون ترافیک", "open": "باز / بستن پنل", "taskbar": "کنار سینی سیستم",
        "float": "شناور بالای نوار وظیفه", "quit": "خروج", "other": "سایر / سیستم",
        "block_tip": "برای قطع اینترنت این برنامه کلیک کنید",
        "unblock_tip": "اینترنت این برنامه قطع است؛ برای وصل کردن کلیک کنید",
        "protected": "پروسه حیاتی سیستم است و قابل مسدود شدن نیست",
        "no_sniff": "اندازه‌گیری هر برنامه فعال نیست. pydivert را نصب کنید و برنامه را با Administrator باز کنید.",
        "fw_fail": "تغییر قانون فایروال ناموفق بود. برنامه باید با Administrator اجرا شود.",
        "empty": "چیزی برای نمایش نیست",
        "tab_overview": "نمای کلی", "tab_apps": "برنامه‌ها", "tab_conn": "اتصال‌ها",
        "tab_hist": "تاریخچه", "tab_tools": "ابزارها", "tab_set": "تنظیمات",
        "top_now": "پرمصرف‌ترین الان", "peak_down": "اوج دریافت", "peak_up": "اوج ارسال",
        "ping": "تأخیر", "session": "این نشست", "quota_day": "سهمیه امروز",
        "quota_month": "سهمیه ۳۰ روز", "of": "از", "offline": "اتصال قطع است",
        "search": "جستجو…", "sort_speed": "سرعت", "sort_usage": "مصرف", "sort_name": "نام",
        "f_all": "همه", "f_active": "فعال", "f_blocked": "مسدود",
        "m_block": "قطع اینترنت", "m_unblock": "وصل اینترنت", "m_b15": "قطع برای ۱۵ دقیقه",
        "m_b60": "قطع برای ۱ ساعت", "m_b240": "قطع برای ۴ ساعت", "m_folder": "باز کردن محل فایل",
        "m_copy": "کپی مسیر", "m_kill": "بستن برنامه", "m_conns": "نمایش اتصال‌ها",
        "kill_q": "همه‌ی پروسه‌های این برنامه بسته شوند؟", "until": "تا",
        "c_app": "برنامه", "c_proto": "نوع", "c_remote": "مقصد", "c_state": "وضعیت",
        "c_live": "فعال", "c_all": "همه", "c_copied": "IP کپی شد",
        "h_7": "۷ روز", "h_14": "۱۴ روز", "h_30": "۳۰ روز", "h_hours": "ساعتی",
        "h_top": "پرمصرف‌ترین برنامه‌ها", "h_total": "جمع بازه", "h_avg": "میانگین روزانه",
        "h_export": "خروجی CSV", "h_saved": "ذخیره شد", "h_none": "هنوز داده‌ای ثبت نشده",
        "h_hours_today": "مصرف ساعتی امروز", "to": "تا",
        "t_latency": "تأخیر اینترنت", "t_loss": "افت", "t_speed": "تست سرعت",
        "t_start": "شروع تست", "t_running": "در حال تست…", "t_dl": "دانلود", "t_ul": "آپلود",
        "t_info": "اطلاعات شبکه", "t_public": "IP عمومی", "t_check": "بررسی",
        "t_checking": "در حال بررسی…", "t_ssid": "وای‌فای", "t_none": "—", "t_fail": "ناموفق",
        "t_adapters": "آداپتورها", "t_last": "آخرین تست",
        "s_display": "نمایش", "s_units": "واحد سرعت", "s_bytes": "بایت (MB/s)", "s_bits": "بیت (Mbps)",
        "s_pill": "حالت قرص", "pm_both": "هر دو", "pm_down": "دریافت", "pm_up": "ارسال",
        "pm_sum": "جمع", "s_theme": "رنگ‌بندی", "s_opacity": "شفافیت قرص",
        "s_lat": "نقطه‌ی وضعیت تأخیر", "s_pin": "پنل همیشه باز بماند",
        "s_quota": "سهمیه", "s_qday": "سهمیه روزانه", "s_qmonth": "سهمیه ۳۰ روزه", "q_off": "خاموش",
        "s_alerts": "هشدارها", "s_a_quota": "هشدار سهمیه", "s_a_off": "قطع و وصل اینترنت",
        "s_a_speed": "مصرف ناگهانی برنامه", "s_a_speed_mb": "آستانه‌ی مصرف", "s_a_new": "برنامه‌ی جدید",
        "s_general": "عمومی", "s_lang": "زبان", "s_place": "محل قرص", "s_autostart": "اجرا همراه ویندوز",
        "s_data": "داده‌ها", "s_log": "باز کردن لاگ", "s_folder": "پوشه‌ی داده",
        "s_reset": "پاک کردن همه‌ی آمار", "s_sure": "مطمئنی؟ دوباره بزنید",
        "restart": "برای اعمال زبان، برنامه دوباره باز می‌شود",
        "n_off_t": "اینترنت قطع شد", "n_off_m": "ارتباط با اینترنت برقرار نیست.",
        "n_on_t": "اینترنت وصل شد", "n_on_m": "ارتباط دوباره برقرار شد.",
        "n_q_t": "سهمیه‌ی مصرف", "n_q80": "{what} به ۸۰٪ رسید ({used} از {limit})",
        "n_q100": "{what} تمام شد ({used} از {limit})",
        "n_hot_t": "مصرف بالا", "n_hot_m": "{app} با سرعت {rate} از اینترنت استفاده می‌کند.",
        "n_new_t": "برنامه‌ی جدید", "n_new_m": "{app} برای اولین بار از اینترنت استفاده کرد.",
        "n_unb_t": "اینترنت وصل شد", "n_unb_m": "مسدودی موقت {app} تمام شد.",
    },
    "en": {
        "apps": "Apps", "today": "Today", "blocked": "Blocked", "down": "Download", "up": "Upload",
        "idle": "Idle", "open": "Open / close panel", "taskbar": "Next to the system tray",
        "float": "Floating above the taskbar", "quit": "Quit", "other": "Other / system",
        "block_tip": "Click to cut this app's internet access",
        "unblock_tip": "Internet is blocked for this app. Click to restore",
        "protected": "Critical system process, can't be blocked",
        "no_sniff": "Per-app measurement is off. Install pydivert and run as Administrator.",
        "fw_fail": "Couldn't change the firewall rule. Run as Administrator.",
        "empty": "Nothing to show",
        "tab_overview": "Overview", "tab_apps": "Apps", "tab_conn": "Connections",
        "tab_hist": "History", "tab_tools": "Tools", "tab_set": "Settings",
        "top_now": "Top talkers now", "peak_down": "Peak down", "peak_up": "Peak up",
        "ping": "Latency", "session": "This session", "quota_day": "Daily quota",
        "quota_month": "30-day quota", "of": "of", "offline": "Offline",
        "search": "Search…", "sort_speed": "Speed", "sort_usage": "Usage", "sort_name": "Name",
        "f_all": "All", "f_active": "Active", "f_blocked": "Blocked",
        "m_block": "Block internet", "m_unblock": "Unblock internet", "m_b15": "Block for 15 min",
        "m_b60": "Block for 1 hour", "m_b240": "Block for 4 hours", "m_folder": "Open file location",
        "m_copy": "Copy path", "m_kill": "Close app", "m_conns": "Show connections",
        "kill_q": "Close all processes of this app?", "until": "until",
        "c_app": "App", "c_proto": "Type", "c_remote": "Remote", "c_state": "State",
        "c_live": "Active", "c_all": "All", "c_copied": "IP copied",
        "h_7": "7 days", "h_14": "14 days", "h_30": "30 days", "h_hours": "Hourly",
        "h_top": "Top apps", "h_total": "Range total", "h_avg": "Daily average",
        "h_export": "Export CSV", "h_saved": "Saved", "h_none": "No data yet",
        "h_hours_today": "Today by hour", "to": "–",
        "t_latency": "Internet latency", "t_loss": "Loss", "t_speed": "Speed test",
        "t_start": "Start test", "t_running": "Testing…", "t_dl": "Download", "t_ul": "Upload",
        "t_info": "Network info", "t_public": "Public IP", "t_check": "Check",
        "t_checking": "Checking…", "t_ssid": "Wi-Fi", "t_none": "—", "t_fail": "Failed",
        "t_adapters": "Adapters", "t_last": "Last test",
        "s_display": "Display", "s_units": "Speed unit", "s_bytes": "Bytes (MB/s)", "s_bits": "Bits (Mbps)",
        "s_pill": "Pill mode", "pm_both": "Both", "pm_down": "Down", "pm_up": "Up",
        "pm_sum": "Total", "s_theme": "Colors", "s_opacity": "Pill opacity",
        "s_lat": "Latency status dot", "s_pin": "Keep panel open",
        "s_quota": "Quota", "s_qday": "Daily quota", "s_qmonth": "30-day quota", "q_off": "Off",
        "s_alerts": "Alerts", "s_a_quota": "Quota alerts", "s_a_off": "Connection lost / back",
        "s_a_speed": "Sudden heavy usage", "s_a_speed_mb": "Usage threshold", "s_a_new": "New apps",
        "s_general": "General", "s_lang": "Language", "s_place": "Pill position", "s_autostart": "Start with Windows",
        "s_data": "Data", "s_log": "Open log", "s_folder": "Data folder",
        "s_reset": "Erase all statistics", "s_sure": "Sure? Click again",
        "restart": "The app restarts to apply the language",
        "n_off_t": "Internet lost", "n_off_m": "No connection to the internet.",
        "n_on_t": "Internet is back", "n_on_m": "Connection restored.",
        "n_q_t": "Usage quota", "n_q80": "{what} reached 80% ({used} of {limit})",
        "n_q100": "{what} exhausted ({used} of {limit})",
        "n_hot_t": "Heavy usage", "n_hot_m": "{app} is using the internet at {rate}.",
        "n_new_t": "New app", "n_new_m": "{app} used the internet for the first time.",
        "n_unb_t": "Internet restored", "n_unb_m": "Temporary block for {app} ended.",
    },
}


class _Tr:
    def __getitem__(self, k):
        return TXT.get(LANG, TXT["en"]).get(k) or TXT["en"].get(k, k)


T = _Tr()


@publishes('LANG')
def set_lang(l):
    global LANG
    LANG = l if l in TXT else "fa"


@publishes('BITS')
def set_bits(b):
    global BITS
    BITS = bool(b)


TXT["fa"].update({
    "s_look": "ظاهر", "s_style": "سبک شیشه‌ای", "s_mode": "حالت رنگ", "md_auto": "خودکار",
    "md_dark": "تاریک", "md_light": "روشن", "s_pstyle": "شکل نمایش", "ps_capsule": "کپسول",
    "ps_compact": "جمع‌وجور", "ps_line": "تک‌خطی", "ps_orb": "دایره", "s_fade": "محو شدن در حالت بیکار",
    "fade_off": "خاموش", "s_minigraph": "نمودار کوچک داخل قرص", "s_frost": "پس‌زمینه‌ی تار پنل",
    "s_palpha": "غلظت شیشه‌ی پنل", "s_pill_sec": "قرص روی صفحه",
    "st_aurora": "شفق", "st_frosted": "یخی", "st_neon": "نئون", "st_sunset": "غروب",
    "st_ocean": "اقیانوس", "st_forest": "جنگل", "st_mono": "مونو", "st_simple": "ساده",
})


TXT["en"].update({
    "s_look": "Appearance", "s_style": "Glass style", "s_mode": "Color mode", "md_auto": "Auto",
    "md_dark": "Dark", "md_light": "Light", "s_pstyle": "Display shape", "ps_capsule": "Capsule",
    "ps_compact": "Compact", "ps_line": "Single line", "ps_orb": "Orb", "s_fade": "Fade when idle",
    "fade_off": "Off", "s_minigraph": "Mini graph inside pill", "s_frost": "Frosted panel background",
    "s_palpha": "Panel glass density", "s_pill_sec": "On-screen pill",
    "st_aurora": "Aurora", "st_frosted": "Frosted", "st_neon": "Neon", "st_sunset": "Sunset",
    "st_ocean": "Ocean", "st_forest": "Forest", "st_mono": "Mono", "st_simple": "Simple",
})


TXT["fa"].update({
    "tab_rules": "قوانین",
    "quota_month": "سهمیه‌ی دوره", "quota_night": "بسته‌ی شبانه", "forecast": "پیش‌بینی پایان دوره",
    "full_in": "پر شدن سهمیه", "days": "روز", "over": "بیشتر از سهمیه",
    "cv_conn": "اتصال‌ها", "cv_dom": "دامنه‌ها", "d_domain": "دامنه", "d_down": "دریافت", "d_up": "ارسال",
    "d_total": "کل", "lan": "شبکه‌ی داخلی",
    "h_heat": "نقشه‌ی حرارتی مصرف (۴ هفته‌ی اخیر)", "h_avg_hour": "میانگین",
    "pg_host": "آدرس یا IP دلخواه…", "pg_set": "تنظیم", "pg_multi": "پینگ هم‌زمان چند مقصد",
    "pg_add": "افزودن", "pg_jitter": "جیتر", "pg_loss": "افت",
    "sp_provider": "سرویس تست", "sp_near": "نزدیک", "sp_iran": "ایران", "sp_search": "جستجو",
    "sp_city": "شهر یا ارائه‌دهنده…", "sp_url": "آدرس مستقیم یک فایل حجیم…", "sp_secs": "مدت (ثانیه)",
    "sp_none": "سروری انتخاب نشده", "sp_loading": "در حال دریافت فهرست…", "sp_nolist": "سروری پیدا نشد",
    "sp_ping": "پینگ", "sp_jitter": "جیتر", "sp_history": "تاریخچه‌ی تست‌ها", "sp_auto": "نزدیک‌ترین (خودکار)",
    "sp_server": "سرور", "sp_cities": "شهرهای ایران",
    "dns_title": "مقایسه‌ی سرعت DNS", "dns_run": "اندازه‌گیری", "dns_apply": "اعمال DNS انتخابی",
    "dns_auto": "برگشت به خودکار", "dns_ok": "DNS تغییر کرد", "dns_fail": "تغییر DNS ناموفق بود",
    "lan_title": "دستگاه‌های شبکه‌ی محلی", "lan_scan": "اسکن شبکه", "lan_scanning": "در حال اسکن…",
    "lan_this": "این سیستم", "lan_gw": "مودم", "lan_new": "جدید", "lan_rand": "MAC تصادفی",
    "lan_none": "دستگاهی پیدا نشد",
    "wf_title": "وای‌فای", "wf_channel": "کانال", "wf_suggest": "کانال پیشنهادی", "wf_none": "وای‌فای فعال نیست",
    "wf_rate": "سرعت لینک",
    "r_sched": "زمان‌بندی اینترنت برنامه‌ها", "r_add": "افزودن قانون", "r_none": "قانونی ثبت نشده",
    "r_prof": "پروفایل‌ها", "r_save_prof": "ذخیره‌ی وضعیت فعلی", "r_prof_name": "نام پروفایل…",
    "r_apply": "اعمال", "r_del": "حذف", "p_work": "حالت کار", "p_game": "حالت بازی", "p_saver": "صرفه‌جویی",
    "p_applied": "پروفایل اعمال شد", "r_block": "مسدود در بازه", "r_allow": "فقط در بازه باز", "r_app": "برنامه",
    "r_days": "روزها", "r_from": "از ساعت", "r_to": "تا ساعت", "r_save": "ذخیره", "r_cancel": "انصراف",
    "r_action": "رفتار", "r_sched_hint": "برنامه فقط وقتی قانون فعال است مسدود/باز می‌شود",
    "s_fdelay": "شروع محو شدن بعد از", "fd_0": "فوری", "fd_30": "۳۰ ثانیه", "fd_60": "۱ دقیقه", "fd_120": "۲ دقیقه",
    "s_cycle": "روز شروع دوره‌ی سهمیه", "s_night": "بسته‌ی شبانه", "s_night_on": "فعال", "s_night_from": "شروع (ساعت)",
    "s_night_to": "پایان (ساعت)", "s_night_gb": "حجم بسته‌ی شبانه", "s_night_free": "مصرف شبانه از سهمیه کم نشود",
    "s_qaction": "وقتی سهمیه پر شد", "qa_none": "فقط هشدار", "qa_heavy": "قطع ۳ برنامه‌ی پرمصرف",
    "qa_all": "قطع همه‌ی برنامه‌ها", "s_a_fc": "هشدار پیش‌بینی سهمیه", "s_speed_sched": "تست سرعت خودکار",
    "ss_0": "خاموش", "ss_h": "ساعت", "s_hotkey": "میان‌بر Ctrl+Alt+N", "s_backup": "پشتیبان‌گیری",
    "s_restore": "بازیابی", "s_pos_reset": "بازنشانی جای پنل", "s_ping_mode": "نوع پینگ",
    "n_fc_t": "پیش‌بینی سهمیه", "n_fc_m": "با این روند سهمیه‌ات حدود {d} روز دیگر تمام می‌شود.",
    "n_qact": "سهمیه پر شد؛ {n} برنامه تا فردا مسدود شد.",
    "n_pill_t": "قرص نوار وظیفه", "n_pill_m": "ویندوز اجازه نمی‌دهد قرص روی نوار وظیفه بماند؛ بالای آن نمایش داده شد.",
    "n_sp_t": "تست سرعت", "n_sp_m": "دانلود {dl} · آپلود {ul} Mbps",
    "m_showpill": "نمایش قرص / بازنشانی جا", "restored": "بازیابی شد؛ برنامه دوباره باز می‌شود",
})


TXT["en"].update({
    "tab_rules": "Rules",
    "quota_month": "Cycle quota", "quota_night": "Night package", "forecast": "Cycle forecast",
    "full_in": "Quota full in", "days": "d", "over": "over quota",
    "cv_conn": "Connections", "cv_dom": "Domains", "d_domain": "Domain", "d_down": "Down", "d_up": "Up",
    "d_total": "Total", "lan": "Local network",
    "h_heat": "Usage heatmap (last 4 weeks)", "h_avg_hour": "avg",
    "pg_host": "Any IP or host…", "pg_set": "Set", "pg_multi": "Multi-target ping",
    "pg_add": "Add", "pg_jitter": "Jitter", "pg_loss": "Loss",
    "sp_provider": "Test service", "sp_near": "Nearby", "sp_iran": "Iran", "sp_search": "Search",
    "sp_city": "City or provider…", "sp_url": "Direct URL of a big file…", "sp_secs": "Duration (s)",
    "sp_none": "No server selected", "sp_loading": "Loading server list…", "sp_nolist": "No servers found",
    "sp_ping": "Ping", "sp_jitter": "Jitter", "sp_history": "Test history", "sp_auto": "Nearest (auto)",
    "sp_server": "Server", "sp_cities": "Iranian cities",
    "dns_title": "DNS speed comparison", "dns_run": "Measure", "dns_apply": "Apply selected DNS",
    "dns_auto": "Back to automatic", "dns_ok": "DNS changed", "dns_fail": "Couldn't change DNS",
    "lan_title": "Local network devices", "lan_scan": "Scan network", "lan_scanning": "Scanning…",
    "lan_this": "This PC", "lan_gw": "Router", "lan_new": "New", "lan_rand": "Random MAC",
    "lan_none": "No devices found",
    "wf_title": "Wi-Fi", "wf_channel": "Channel", "wf_suggest": "Suggested channel", "wf_none": "Wi-Fi is not active",
    "wf_rate": "Link speed",
    "r_sched": "App internet schedules", "r_add": "Add rule", "r_none": "No rules yet",
    "r_prof": "Profiles", "r_save_prof": "Save current state", "r_prof_name": "Profile name…",
    "r_apply": "Apply", "r_del": "Delete", "p_work": "Work mode", "p_game": "Game mode", "p_saver": "Saver",
    "p_applied": "Profile applied", "r_block": "Blocked in window", "r_allow": "Open only in window", "r_app": "App",
    "r_days": "Days", "r_from": "From", "r_to": "To", "r_save": "Save", "r_cancel": "Cancel",
    "r_action": "Behavior", "r_sched_hint": "The app is blocked/opened only while the rule applies",
    "s_fdelay": "Start fading after", "fd_0": "Instantly", "fd_30": "30 s", "fd_60": "1 min", "fd_120": "2 min",
    "s_cycle": "Quota cycle start day", "s_night": "Night package", "s_night_on": "Enabled", "s_night_from": "From (hour)",
    "s_night_to": "To (hour)", "s_night_gb": "Night package size", "s_night_free": "Night usage doesn't count",
    "s_qaction": "When quota is full", "qa_none": "Alert only", "qa_heavy": "Block top 3 apps",
    "qa_all": "Block all apps", "s_a_fc": "Quota forecast alert", "s_speed_sched": "Automatic speed test",
    "ss_0": "Off", "ss_h": "h", "s_hotkey": "Hotkey Ctrl+Alt+N", "s_backup": "Back up",
    "s_restore": "Restore", "s_pos_reset": "Reset panel position", "s_ping_mode": "Ping type",
    "n_fc_t": "Quota forecast", "n_fc_m": "At this pace your quota runs out in about {d} days.",
    "n_qact": "Quota full; {n} apps blocked until tomorrow.",
    "n_pill_t": "Taskbar pill", "n_pill_m": "Windows won't keep the pill on the taskbar; it was placed just above it.",
    "n_sp_t": "Speed test", "n_sp_m": "Download {dl} · Upload {ul} Mbps",
    "m_showpill": "Show pill / reset position", "restored": "Restored; the app restarts",
})


TXT["fa"].update({"p_tb": "کنار سینی", "p_fl": "شناور"})


TXT["en"].update({"p_tb": "Tray", "p_fl": "Floating"})


TXT["fa"].update({
    "every_day": "هر روز", "r_sel": "یک مورد را انتخاب کنید",
    "g_messengers": "پیام‌رسان‌ها", "g_browsers": "مرورگرها", "g_games": "بازی‌ها",
    "g_updaters": "به‌روزرسانی‌ها", "g_cloud": "همگام‌سازی ابری", "g_torrent": "تورنت و دانلودر",
    "g_mail": "ایمیل", "g_remote": "دسترسی از راه دور",
    "pf_work": "حالت کار", "pd_work": "بازی‌ها و تورنت قطع می‌شوند تا تمرکز و پهنای باند حفظ شود.",
    "pf_game": "حالت بازی", "pd_game": "به‌روزرسانی، ابر و تورنت قطع می‌شوند تا پینگ پایین بماند؛ اعلان‌ها ساکت.",
    "pf_saver": "صرفه‌جویی", "pd_saver": "بازی، به‌روزرسانی، ابر و تورنت قطع می‌شوند تا حجم کمتری مصرف شود.",
    "pf_movie": "حالت فیلم", "pd_movie": "پیام‌رسان‌ها، به‌روزرسانی، ابر و تورنت قطع؛ بدون مزاحمت و اعلان.",
    "pf_personal": "حالت شخصی", "pd_personal": "وقتی کس دیگری پای سیستم است: پیام‌رسان‌ها، ایمیل، ابر و ابزار ریموت قطع؛ اعلان‌ها ساکت.",
    "pf_night": "حالت شب", "pd_night": "پیام‌رسان‌ها، بازی و به‌روزرسانی قطع تا بدون مزاحمت بخوابید؛ اعلان‌ها ساکت.",
    "rn_upd": "به‌روزرسانی‌ها فقط شب‌ها", "rn_games": "بازی‌ها در ساعت کاری قطع",
    "rn_msg": "پیام‌رسان‌ها نیمه‌شب قطع", "rn_focus": "ساعت تمرکز (بدون پیام‌رسان)",
    "rn_tor": "تورنت فقط شب‌ها",
    "r_groups": "گروه‌های برنامه", "r_group_hint": "هر گروه با کلیدواژه‌های نام یا مسیر برنامه تشخیص داده می‌شود؛ قابل ویرایش است.",
    "r_edit": "ویرایش", "r_restore": "بازگرداندن پیش‌فرض‌ها", "r_dnd": "حالت بی‌صدا (اعلان‌های نبض‌نت)",
    "r_active_prof": "پروفایل فعال", "r_none_prof": "هیچ پروفایلی فعال نیست", "r_deactivate": "غیرفعال کردن",
    "r_prof_hint": "با اعمال یک پروفایل، برنامه‌های گروه‌هایش قطع می‌شوند و اگر «بی‌صدا» داشته باشد اعلان‌ها هم ساکت می‌شود. قطع کردن اینترنت پیام‌رسان‌ها یعنی پیام جدیدی نمی‌آید و اعلانی هم نمی‌آید.",
    "r_name": "نام", "r_desc": "توضیح", "r_groups_pick": "گروه‌هایی که قطع شوند", "r_apps_extra": "برنامه‌های اضافه",
    "r_kw": "کلیدواژه‌ها (با ویرگول جدا کنید)", "r_target": "هدف", "r_t_group": "گروه", "r_t_app": "برنامه",
    "r_enabled": "فعال", "r_dnd_check": "بی‌صدا (اعلان نبض‌نت نیاید)", "r_matches": "شامل",
    "r_no_match": "فعلاً برنامه‌ای از این گروه‌ها شناخته نشده", "r_apps_n": "برنامه",
    "r_ipblocks": "IP‌های مسدودشده", "r_ip_none": "IP مسدودی نیست", "r_ip_release": "آزاد کردن IP",
    "ip_block": "قطع این IP", "c_copy_ip": "کپی IP", "c_listen": "Listen",
    "r_add_group": "افزودن گروه", "r_add_prof": "افزودن پروفایل",
    "r_sched_list_hint": "تیک = قانون فعال. قانون‌های پیش‌فرض خاموش‌اند؛ روشن، ویرایش یا حذفشان کنید.",
    "about": "درباره‌ی برنامه", "about_by": "سازنده", "ab_tg": "کانال تلگرام", "ab_gh": "گیت‌هاب", "ab_mail": "ایمیل",
    "copied": "کپی شد",
    "s_quiet_on": "ساعات سکوت (بدون اعلان)", "s_quiet_from": "از ساعت", "s_quiet_to": "تا ساعت",
    "s_a_quality": "هشدار افت کیفیت (پینگ و افت بسته)", "s_a_ip": "هشدار تغییر IP عمومی",
    "s_web": "داشبورد وب (موبایل و شبکه)", "s_price": "قیمت هر گیگ (تومان)", "web_url": "آدرس",
    "n_q2_t": "کیفیت اینترنت", "n_q2_m": "پینگ بالا یا افت بسته شناسایی شد.",
    "n_ip_t": "IP عمومی تغییر کرد", "n_ip_m": "IP جدید: {ip}", "m_dnd": "حالت بی‌صدا",
    "n_ipb": "IP مسدود شد", "n_ipr": "IP آزاد شد",
    "h_records": "رکوردها", "h_busiest": "پرمصرف‌ترین روز", "h_vs": "نسبت به بازه‌ی قبل",
    "cost": "هزینه‌ی تخمینی دوره", "toman": "تومان", "s_notif": "اعلان‌ها و سکوت", "s_misc": "امکانات بیشتر",
})


TXT["en"].update({
    "every_day": "Every day", "r_sel": "Select an item",
    "g_messengers": "Messengers", "g_browsers": "Browsers", "g_games": "Games",
    "g_updaters": "Updaters", "g_cloud": "Cloud sync", "g_torrent": "Torrents & downloaders",
    "g_mail": "Email", "g_remote": "Remote access",
    "pf_work": "Work mode", "pd_work": "Games and torrents are cut to keep focus and bandwidth.",
    "pf_game": "Game mode", "pd_game": "Updaters, cloud and torrents are cut to keep ping low; alerts silenced.",
    "pf_saver": "Saver", "pd_saver": "Games, updaters, cloud and torrents are cut to save data.",
    "pf_movie": "Movie mode", "pd_movie": "Messengers, updaters, cloud and torrents cut; no interruptions or alerts.",
    "pf_personal": "Personal mode", "pd_personal": "When someone else uses your PC: messengers, mail, cloud and remote tools cut; alerts silenced.",
    "pf_night": "Night mode", "pd_night": "Messengers, games and updaters cut so you can sleep; alerts silenced.",
    "rn_upd": "Updaters only at night", "rn_games": "Games off during work hours",
    "rn_msg": "Messengers off at midnight", "rn_focus": "Focus hours (no messengers)",
    "rn_tor": "Torrents only at night",
    "r_groups": "App groups", "r_group_hint": "Each group is detected by keywords in the app name or path; editable.",
    "r_edit": "Edit", "r_restore": "Restore defaults", "r_dnd": "Quiet mode (NabzNet alerts)",
    "r_active_prof": "Active profile", "r_none_prof": "No profile is active", "r_deactivate": "Deactivate",
    "r_prof_hint": "Applying a profile cuts its groups' apps and, if marked quiet, silences alerts. Cutting messengers means no new messages and no notifications.",
    "r_name": "Name", "r_desc": "Description", "r_groups_pick": "Groups to cut", "r_apps_extra": "Extra apps",
    "r_kw": "Keywords (comma separated)", "r_target": "Target", "r_t_group": "Group", "r_t_app": "App",
    "r_enabled": "Enabled", "r_dnd_check": "Quiet (no NabzNet alerts)", "r_matches": "Includes",
    "r_no_match": "No app of these groups has been seen yet", "r_apps_n": "apps",
    "r_ipblocks": "Blocked IPs", "r_ip_none": "No blocked IPs", "r_ip_release": "Unblock IP",
    "ip_block": "Block this IP", "c_copy_ip": "Copy IP", "c_listen": "Listen",
    "r_add_group": "Add group", "r_add_prof": "Add profile",
    "r_sched_list_hint": "Checked = rule enabled. Default rules start off; enable, edit or delete them.",
    "about": "About", "about_by": "Author", "ab_tg": "Telegram channel", "ab_gh": "GitHub", "ab_mail": "Email",
    "copied": "Copied",
    "s_quiet_on": "Quiet hours (no alerts)", "s_quiet_from": "From", "s_quiet_to": "To",
    "s_a_quality": "Quality drop alert (ping / loss)", "s_a_ip": "Public IP change alert",
    "s_web": "Web dashboard (mobile & LAN)", "s_price": "Price per GB (toman)", "web_url": "URL",
    "n_q2_t": "Internet quality", "n_q2_m": "High latency or packet loss detected.",
    "n_ip_t": "Public IP changed", "n_ip_m": "New IP: {ip}", "m_dnd": "Quiet mode",
    "n_ipb": "IP blocked", "n_ipr": "IP released",
    "h_records": "Records", "h_busiest": "Busiest day", "h_vs": "vs previous period",
    "cost": "Estimated cycle cost", "toman": "toman", "s_notif": "Alerts & quiet", "s_misc": "More",
})


TXT["fa"].update({'s_frost_lvl': 'میزان تاری پس\u200cزمینه\u200cی پنل', 's_palpha': 'غلظت شیشه\u200cی پنل', 's_fade': 'محو شدن در حالت بیکار', 's_opacity': 'شفافیت قرص', 's_cal': 'تقویم دوره\u200cی سهمیه', 'cal_g': 'میلادی', 'cal_j': 'شمسی', 's_nic': 'منبع شمارش ترافیک', 'nic_auto': 'خودکار', 'nic_all': 'همه', 'nic_primary': 'آداپتور اصلی', 's_hotkey': 'میان\u200cبر سراسری باز/بستن پنل', 's_hotkey_key': 'کلید میان\u200cبر (Ctrl+Alt+…)', 's_geo': 'موقعیت و پرچم IP مقصد', 's_fw_clear': 'پاک\u200cسازی قانون\u200cهای فایروال', 'web_qr': 'کد QR', 'web_newtok': 'توکن جدید', 'web_open': 'باز کردن در مرورگر', 'qr_title': 'اتصال از موبایل', 'qr_hint': 'با دوربین گوشی اسکن کنید (گوشی باید به همین شبکه\u200cی وای\u200cفای وصل باشد).', 'qr_copy': 'کپی آدرس', 'qr_open': 'باز کردن', 'qr_off': 'داشبورد وب خاموش است', 'ps_bars': 'ستونی', 'ps_ring': 'حلقه\u200cای', 'ps_dot': 'نقطه\u200cای', 'ps_badge': 'نشان', 'ps_split': 'دوبخشی', 'ps_wave': 'موجی', 'ps_gauge': 'عقربه\u200cای', 'ps_stack': 'دوردیفه', 'ps_led': 'ال\u200cای\u200cدی', 'ps_text': 'فقط متن', 'n_hk_t': 'میان\u200cبر ثبت نشد', 'n_hk_m': 'این ترکیب کلید را برنامه\u200cی دیگری گرفته است؛ یک کلید دیگر انتخاب کنید.', 'fw_clear_t': 'فایروال پاک\u200cسازی شد', 'fw_clear_m': '{n} قانون NabzNet حذف شد. قانون\u200cهای زمان\u200cبندی دوباره اعمال می\u200cشوند.', 'c_country': 'کشور', 'c_wait': 'در حال دریافت موقعیت…', 'c_nogeo': 'اطلاعات موقعیت در دسترس نیست', 'c_sel': 'یک ردیف را انتخاب کنید تا مشخصات سرور مقصد نمایش داده شود', 'dns_add': 'افزودن', 'dns_del': 'حذف', 'dns_reset_list': 'فهرست پیش\u200cفرض', 'dns_new_title': 'افزودن DNS', 'dns_name': 'نام (مثلاً شرکت یا مودم)', 'dns_pri': 'DNS اصلی (IPv4 یا IPv6)', 'dns_sec': 'DNS ثانویه (اختیاری)', 'dns_bad': 'آدرس DNS معتبر نیست', 'dns_hint': 'برای حذف، یک مورد را انتخاب کنید', 'dns_dup': 'این DNS قبلاً در فهرست هست', 'dns_none_sel': 'اول یک DNS را از فهرست انتخاب کنید', 'tip_tab_overview': 'سرعت زنده، نمودار، سهمیه\u200cی مصرف و پرمصرف\u200cترین برنامه\u200cها', 'tip_tab_apps': 'مصرف هر برنامه؛ اینترنت هر برنامه را قطع یا وصل کنید', 'tip_tab_conn': 'همه\u200cی اتصال\u200cهای فعال با IP، کشور و مشخصات سرور مقصد', 'tip_tab_hist': 'نمودار مصرف روزانه/ساعتی، نقشه\u200cی حرارتی و خروجی CSV', 'tip_tab_tools': 'پینگ زنده، تست سرعت، DNS، اسکن شبکه\u200cی محلی و اطلاعات وای\u200cفای', 'tip_tab_rules': 'زمان\u200cبندی قطع اینترنت برنامه\u200cها، پروفایل\u200cها و گروه\u200cها', 'tip_tab_set': 'ظاهر، قرص، سهمیه، هشدارها و تنظیمات عمومی', 'tip_pin': 'ثابت نگه داشتن پنل: با کلیک بیرون از آن بسته نمی\u200cشود', 'tip_close': 'بستن پنل (کلید Esc هم همین کار را می\u200cکند)', 'tip_mode': 'حالت رنگ پنل: خودکار از تنظیم تاریک/روشن ویندوز پیروی می\u200cکند', 'tip_style': 'سبک رنگی پنل و قرص؛ با کلیک همان لحظه اعمال می\u200cشود. «ساده» یک پس\u200cزمینه\u200cی تخت سیاه/سفید و ۱۰۰٪ پررنگ است', 'tip_frost_level': 'میزان تاری پشت پنل (۰ تا ۱۰۰). صفر یعنی بدون تاری', 'tip_panel_alpha': 'غلظت شیشه\u200cی پنل (۰ تا ۱۰۰). عدد کمتر یعنی شفاف\u200cتر؛ در تم «ساده» اثری ندارد', 'tip_pill_style': 'شکل نمایش قرص روی صفحه یا نوار وظیفه؛ ۱۴ مدل', 'tip_pill_mode': 'چه چیزی روی قرص نشان داده شود: دریافت، ارسال، هر دو یا جمع. با چرخ ماوس روی قرص هم عوض می\u200cشود', 'tip_idle_opacity': 'شفافیت قرص وقتی ماوس نزدیکش نیست (۰ تا ۱۰۰). ۱۰۰ یعنی محو نشود', 'tip_fade_delay': 'چند ثانیه بعد از رفتن ماوس، قرص شروع به محو شدن کند', 'tip_opacity': 'شفافیت پس\u200cزمینه\u200cی قرص (۰ تا ۱۰۰)', 'tip_mini_graph': 'نمودار کوچک سرعت پشت متن قرص (مدل کپسول)', 'tip_pill_lat': 'نقطه\u200cی رنگی کنار قرص: سبز = تأخیر خوب، زرد = متوسط، قرمز = بد یا قطع', 'tip_place': 'قرص کنار سینی سیستم قرار بگیرد یا شناور بالای نوار وظیفه', 'tip_bits': 'واحد سرعت: بایت (MB/s) یا بیت (Mbps) مثل سرعت\u200cهای اعلام\u200cشده\u200cی اینترنت', 'tip_pinned': 'پنل با کلیک بیرون از آن بسته نشود', 'tip_daily_gb': 'سقف مصرف روزانه به گیگابایت؛ با نگه داشتن دکمه سریع\u200cتر تغییر می\u200cکند و با دوبل\u200cکلیک می\u200cتوانید عدد تایپ کنید. ۰ = خاموش', 'tip_monthly_gb': 'سقف مصرف دوره (ماهانه) به گیگابایت. ۰ = خاموش', 'tip_cycle_day': 'روزی از ماه که دوره\u200cی بسته\u200cی اینترنت شما شروع می\u200cشود', 'tip_cycle_cal': 'روز شروع دوره بر اساس ماه میلادی حساب شود یا ماه شمسی', 'tip_quota_action': 'وقتی سهمیه تمام شد چه شود: فقط هشدار، قطع ۳ برنامه\u200cی پرمصرف یا قطع همه تا نیمه\u200cشب', 'tip_price_gb': 'قیمت هر گیگابایت برای نمایش هزینه\u200cی تقریبی مصرف (اختیاری)', 'tip_nic_mode': 'ترافیک کدام آداپتورها شمرده شود. «خودکار» آداپتورهای مجازی و VPN را کنار می\u200cگذارد تا ترافیک دوبار شمرده نشود', 'tip_night_on': 'بسته\u200cی شبانه: بازه\u200cای از شب که حجم جدا یا رایگان دارد', 'tip_night_start': 'شروع بازه\u200cی شبانه (ساعت:دقیقه). دکمه را نگه دارید تا سریع\u200cتر برود؛ دوبل\u200cکلیک = تایپ', 'tip_night_end': 'پایان بازه\u200cی شبانه (ساعت:دقیقه)', 'tip_night_gb': 'حجم بسته\u200cی شبانه به گیگابایت. ۰ = خاموش', 'tip_night_free': 'مصرف بازه\u200cی شبانه از سهمیه\u200cی اصلی کم نشود', 'tip_quiet_on': 'در بازه\u200cی آرام، اعلان\u200cها نمایش داده نمی\u200cشوند', 'tip_quiet_start': 'شروع بازه\u200cی آرام (ساعت:دقیقه)', 'tip_quiet_end': 'پایان بازه\u200cی آرام (ساعت:دقیقه)', 'tip_alert_quota': 'هشدار رسیدن به ۸۰٪ و ۱۰۰٪ سهمیه', 'tip_alert_forecast': 'هشدار وقتی با روند فعلی، سهمیه\u200cی دوره زودتر از پایان دوره تمام می\u200cشود', 'tip_alert_offline': 'اعلان هنگام قطع و وصل شدن اینترنت', 'tip_alert_quality': 'هشدار افت کیفیت: پینگ بالا یا از دست رفتن بسته', 'tip_alert_ip': 'هشدار وقتی IP عمومی شما تغییر کرد (مثلاً وصل یا قطع شدن VPN)', 'tip_alert_speed': 'هشدار وقتی یک برنامه چند ثانیه پشت\u200cسرهم مصرف زیادی دارد', 'tip_alert_speed_mb': 'آستانه\u200cی «مصرف ناگهانی» بر حسب MB/s؛ با نگه داشتن دکمه سریع\u200cتر تغییر می\u200cکند', 'tip_alert_new': 'اعلان وقتی برنامه\u200cای برای اولین بار از اینترنت استفاده می\u200cکند', 'tip_lang': 'زبان برنامه؛ برای اعمال، برنامه دوباره باز می\u200cشود', 'tip_hotkey': 'فعال کردن میان\u200cبر صفحه\u200cکلید برای باز و بسته کردن پنل از هر جا', 'tip_hotkey_key': 'حرف یا کلید F میان\u200cبر؛ همیشه همراه Ctrl+Alt. اگر ثبت نشد، برنامه\u200cی دیگری آن را گرفته است', 'tip_speed_every_h': 'تست سرعت خودکار هر چند ساعت یک\u200cبار (نتیجه در تاریخچه\u200cی تست\u200cها ذخیره می\u200cشود)', 'tip_autostart': 'اجرا همراه ویندوز با دسترسی Administrator و بدون پنجره\u200cی UAC', 'tip_geo_on': 'نمایش کشور، شهر و ارائه\u200cدهنده\u200cی IP مقصد (هر IP فقط یک بار و هر ۲۴ ساعت تازه می\u200cشود)', 'tip_web_on': 'داشبورد وب فقط برای شبکه\u200cی محلی؛ برای دیدن آمار از گوشی', 'tip_web_link': 'برای باز کردن در مرورگر کلیک کنید', 'tip_web_qr': 'ساخت کد QR تا گوشی را به داشبورد وصل کنید', 'tip_web_newtok': 'ساخت توکن تازه؛ لینک قبلی از کار می\u200cافتد', 'tip_s_log': 'باز کردن فایل لاگ برای عیب\u200cیابی', 'tip_s_folder': 'باز کردن پوشه\u200cی داده\u200cهای برنامه', 'tip_s_backup': 'ذخیره\u200cی همه\u200cی تنظیمات و آمار در یک فایل', 'tip_s_restore': 'بازگرداندن از فایل پشتیبان', 'tip_s_pos_reset': 'برگرداندن پنل به جای پیش\u200cفرض (دوبل\u200cکلیک روی سرتیتر هم همین است)', 'tip_s_reset': 'پاک کردن همه\u200cی آمار مصرف؛ دو بار کلیک لازم است', 'tip_fw_clear': 'حذف همه\u200cی قانون\u200cهای فایروال که NabzNet ساخته (قطع اینترنت برنامه\u200cها و IPها). قانون\u200cهای زمان\u200cبندی\u200cشده دوباره اعمال می\u200cشوند', 'tip_ps_capsule': 'کپسول با نمودار کوچک', 'tip_ps_compact': 'جمع\u200cوجور، دو خط', 'tip_ps_line': 'تک\u200cخطی', 'tip_ps_orb': 'دایره با حلقه\u200cی سرعت', 'tip_ps_bars': 'میله\u200cهای تعادل\u200cسنج + عدد', 'tip_ps_ring': 'دو حلقه\u200cی هم\u200cمرکز: دریافت و ارسال', 'tip_ps_dot': 'کوچک\u200cترین: نقطه + عدد', 'tip_ps_badge': 'مربع گرد با عدد درشت', 'tip_ps_split': 'دو نیمه\u200cی رنگی برای دریافت/ارسال', 'tip_ps_wave': 'موج زنده\u200cی سرعت پشت عدد', 'tip_ps_gauge': 'سرعت\u200cسنج نیم\u200cدایره با عقربه', 'tip_ps_stack': 'دو ردیف با نوار پیشرفت', 'tip_ps_led': 'ارقام نئونی ال\u200cای\u200cدی روی زمینه\u200cی تیره', 'tip_ps_text': 'فقط متن با حاشیه، بدون پس\u200cزمینه', 'tip_nic_auto': 'آداپتورهای مجازی و VPN شمرده نمی\u200cشوند', 'tip_nic_all': 'همه\u200cی آداپتورها (ممکن است با VPN دوبار بشمارد)', 'tip_nic_primary': 'فقط آداپتوری که اینترنت از آن می\u200cرود', 'tip_qa_none': 'فقط هشدار داده شود', 'tip_qa_heavy': '۳ برنامه\u200cی پرمصرف تا نیمه\u200cشب قطع شوند', 'tip_qa_all': 'همه\u200cی برنامه\u200cها تا نیمه\u200cشب قطع شوند', 'tip_cal_g': 'ماه\u200cهای میلادی (ژانویه…)', 'tip_cal_j': 'ماه\u200cهای شمسی (فروردین…)', 'tip_btn_t_start': 'شروع تست سرعت دانلود و آپلود', 'tip_btn_t_check': 'بررسی یا تازه\u200cسازی این بخش', 'tip_btn_dns_run': 'اندازه\u200cگیری سرعت پاسخ\u200cگویی همه\u200cی DNSها', 'tip_btn_dns_apply': 'DNS انتخاب\u200cشده روی آداپتور اصلی تنظیم شود', 'tip_btn_dns_auto': 'برگشت به DNS خودکار (DHCP)', 'tip_btn_dns_add': 'افزودن یک DNS دلخواه به فهرست', 'tip_btn_dns_del': 'حذف DNS انتخاب\u200cشده از فهرست', 'tip_btn_dns_reset_list': 'برگرداندن فهرست DNS به حالت پیش\u200cفرض', 'tip_btn_lan_scan': 'پیدا کردن دستگاه\u200cهای وصل به مودم', 'tip_btn_wf_suggest': 'پیشنهاد کم\u200cازدحام\u200cترین کانال وای\u200cفای', 'tip_btn_pg_set': 'این آدرس به\u200cعنوان مقصد اصلی پینگ تنظیم شود', 'tip_btn_pg_add': 'افزودن مقصد به پینگ هم\u200cزمان', 'tip_btn_sp_search': 'جستجوی سرور تست سرعت بر اساس شهر یا ارائه\u200cدهنده', 'tip_btn_h_export': 'ذخیره\u200cی آمار این بازه در فایل CSV', 'tip_btn_r_apply': 'اعمال پروفایل انتخاب\u200cشده', 'tip_btn_r_edit': 'ویرایش مورد انتخاب\u200cشده', 'tip_btn_r_add': 'افزودن قانون زمان\u200cبندی', 'tip_btn_r_add_prof': 'افزودن پروفایل تازه', 'tip_btn_r_del': 'حذف مورد انتخاب\u200cشده', 'tip_btn_r_restore': 'برگرداندن موارد پیش\u200cفرض', 'tip_btn_r_ip_release': 'آزاد کردن IP مسدود\u200cشده', 'tip_opt_f_all': 'همه\u200cی برنامه\u200cها', 'tip_opt_f_active': 'فقط برنامه\u200cهایی که الان ترافیک دارند', 'tip_opt_f_blocked': 'فقط برنامه\u200cهای قطع\u200cشده', 'tip_opt_sort_speed': 'مرتب\u200cسازی بر اساس سرعت لحظه\u200cای', 'tip_opt_sort_usage': 'مرتب\u200cسازی بر اساس مصرف امروز', 'tip_opt_sort_name': 'مرتب\u200cسازی بر اساس نام', 'tip_opt_cv_conn': 'فهرست اتصال\u200cها', 'tip_opt_cv_dom': 'مصرف به تفکیک دامنه', 'tip_opt_c_live': 'اتصال\u200cهای برقرار', 'tip_opt_c_listen': 'پورت\u200cهای در حال گوش دادن', 'tip_opt_c_all': 'همه\u200cی اتصال\u200cها', 'tip_opt_h_7': 'نمودار ۷ روز اخیر', 'tip_opt_h_14': 'نمودار ۱۴ روز اخیر', 'tip_opt_h_30': 'نمودار ۳۰ روز اخیر', 'tip_opt_h_hours': 'مصرف ساعت\u200cبه\u200cساعت امروز', 'tip_opt_sp_near': 'نزدیک\u200cترین سرورها', 'tip_opt_sp_iran': 'سرورهای ایران', 'tip_opt_sp_search': 'جستجو بر اساس شهر', 'tip_chip_peak_down': 'بیشترین سرعت دریافت امروز', 'tip_chip_peak_up': 'بیشترین سرعت ارسال امروز', 'tip_chip_ping': 'تأخیر (پینگ) فعلی تا مقصد انتخابی', 'tip_chip_session': 'مصرف از زمان باز شدن برنامه', 'tip_search': 'جستجو در نام برنامه، آدرس یا نام میزبان', 'tip_pg_host': 'هر IP یا دامنه برای پینگ'})


TXT["en"].update({'s_frost_lvl': 'Panel background blur', 's_palpha': 'Panel glass density', 's_fade': 'Fade when idle', 's_opacity': 'Pill opacity', 's_cal': 'Quota cycle calendar', 'cal_g': 'Gregorian', 'cal_j': 'Jalali', 's_nic': 'Traffic source', 'nic_auto': 'Auto', 'nic_all': 'All', 'nic_primary': 'Main adapter', 's_hotkey': 'Global hotkey to open/close panel', 's_hotkey_key': 'Hotkey key (Ctrl+Alt+…)', 's_geo': 'Destination IP location & flag', 's_fw_clear': 'Clear firewall rules', 'web_qr': 'QR code', 'web_newtok': 'New token', 'web_open': 'Open in browser', 'qr_title': 'Connect from mobile', 'qr_hint': 'Scan with your phone camera (the phone must be on the same Wi-Fi network).', 'qr_copy': 'Copy address', 'qr_open': 'Open', 'qr_off': 'Web dashboard is off', 'ps_bars': 'Bars', 'ps_ring': 'Rings', 'ps_dot': 'Dot', 'ps_badge': 'Badge', 'ps_split': 'Split', 'ps_wave': 'Wave', 'ps_gauge': 'Gauge', 'ps_stack': 'Stacked', 'ps_led': 'LED', 'ps_text': 'Text only', 'n_hk_t': 'Hotkey not registered', 'n_hk_m': 'Another app uses this key combination; pick a different key.', 'fw_clear_t': 'Firewall cleaned', 'fw_clear_m': '{n} NabzNet rule(s) removed. Scheduled rules will apply again.', 'c_country': 'Country', 'c_wait': 'Fetching location…', 'c_nogeo': 'No location info available', 'c_sel': 'Select a row to see details of the destination server', 'dns_add': 'Add', 'dns_del': 'Remove', 'dns_reset_list': 'Default list', 'dns_new_title': 'Add DNS', 'dns_name': 'Name (e.g. company or router)', 'dns_pri': 'Primary DNS (IPv4 or IPv6)', 'dns_sec': 'Secondary DNS (optional)', 'dns_bad': 'Invalid DNS address', 'dns_hint': 'Select an entry to remove it', 'dns_dup': 'This DNS is already in the list', 'dns_none_sel': 'Select a DNS from the list first', 'tip_tab_overview': 'Live speed, chart, quota usage and top apps', 'tip_tab_apps': "Usage per app; cut or restore an app's internet", 'tip_tab_conn': 'All active connections with IP, country and destination server details', 'tip_tab_hist': 'Daily/hourly usage charts, heatmap and CSV export', 'tip_tab_tools': 'Live ping, speed test, DNS, LAN scan and Wi-Fi info', 'tip_tab_rules': 'Schedules, profiles and groups for blocking apps', 'tip_tab_set': 'Appearance, pill, quota, alerts and general settings', 'tip_pin': "Keep the panel open: clicking outside won't close it", 'tip_close': 'Close the panel (Esc does the same)', 'tip_mode': 'Panel color mode: Auto follows the Windows dark/light setting', 'tip_style': "Color style for panel and pill, applied instantly. 'Simple' is a flat solid black/white background, 100% opaque", 'tip_frost_level': 'How blurred the background behind the panel is (0–100). 0 = no blur', 'tip_panel_alpha': "Panel glass density (0–100). Lower = more transparent; no effect in the 'Simple' style", 'tip_pill_style': 'Shape of the on-screen pill; 14 designs', 'tip_pill_mode': 'What the pill shows: download, upload, both or total. The mouse wheel over the pill also cycles it', 'tip_idle_opacity': 'Pill opacity when the mouse is away (0–100). 100 = never fade', 'tip_fade_delay': 'Seconds after the mouse leaves before the pill starts fading', 'tip_opacity': 'Pill background opacity (0–100)', 'tip_mini_graph': 'Small speed graph behind the pill text (Capsule)', 'tip_pill_lat': 'Colored dot: green = good latency, yellow = so-so, red = bad or offline', 'tip_place': 'Pill next to the system tray, or floating above the taskbar', 'tip_bits': 'Speed unit: bytes (MB/s) or bits (Mbps) like advertised internet speeds', 'tip_pinned': "Don't close the panel when clicking outside it", 'tip_daily_gb': 'Daily usage limit in GB; hold a button to go faster, double-click to type a value. 0 = off', 'tip_monthly_gb': 'Cycle (monthly) usage limit in GB. 0 = off', 'tip_cycle_day': 'Day of the month your internet package cycle starts', 'tip_cycle_cal': 'Compute the cycle start day by Gregorian or Jalali (Persian) months', 'tip_quota_action': 'What happens when the quota is full: alert only, block top 3 apps or block everything until midnight', 'tip_price_gb': 'Price per GB to show an approximate cost (optional)', 'tip_nic_mode': "Which adapters are counted. 'Auto' skips virtual and VPN adapters so traffic isn't counted twice", 'tip_night_on': 'Night package: a part of the night with separate or free data', 'tip_night_start': 'Night window start (HH:MM). Hold a button to go faster; double-click to type', 'tip_night_end': 'Night window end (HH:MM)', 'tip_night_gb': 'Night package size in GB. 0 = off', 'tip_night_free': "Night usage isn't deducted from the main quota", 'tip_quiet_on': 'No notifications are shown during quiet hours', 'tip_quiet_start': 'Quiet hours start (HH:MM)', 'tip_quiet_end': 'Quiet hours end (HH:MM)', 'tip_alert_quota': 'Alert at 80% and 100% of the quota', 'tip_alert_forecast': 'Alert when the quota will run out before the cycle ends at the current pace', 'tip_alert_offline': 'Notify when the connection drops or comes back', 'tip_alert_quality': 'Alert on poor quality: high latency or packet loss', 'tip_alert_ip': 'Alert when your public IP changes (e.g. VPN on/off)', 'tip_alert_speed': 'Alert when an app keeps using a lot of bandwidth for several seconds', 'tip_alert_speed_mb': "'Sudden usage' threshold in MB/s; hold a button to go faster", 'tip_alert_new': 'Notify when an app uses the internet for the first time', 'tip_lang': 'App language; the app restarts to apply it', 'tip_hotkey': 'Enable the keyboard shortcut to open/close the panel from anywhere', 'tip_hotkey_key': 'Letter or F-key of the shortcut; always with Ctrl+Alt. If it fails, another app owns it', 'tip_speed_every_h': 'Run an automatic speed test every N hours (results go to the test history)', 'tip_autostart': 'Start with Windows with Administrator rights and no UAC prompt', 'tip_geo_on': 'Show country, city and provider of destination IPs (each IP is looked up once, refreshed every 24 h)', 'tip_web_on': 'Web dashboard for the local network only; view stats from your phone', 'tip_web_link': 'Click to open in the browser', 'tip_web_qr': 'Make a QR code to connect your phone to the dashboard', 'tip_web_newtok': 'Generate a new token; the old link stops working', 'tip_s_log': 'Open the log file for troubleshooting', 'tip_s_folder': 'Open the app data folder', 'tip_s_backup': 'Save all settings and stats to one file', 'tip_s_restore': 'Restore from a backup file', 'tip_s_pos_reset': 'Move the panel back to its default place (double-clicking the header does this too)', 'tip_s_reset': 'Erase all usage statistics; needs two clicks', 'tip_fw_clear': 'Remove every firewall rule NabzNet created (app and IP blocks). Scheduled rules will re-apply', 'tip_ps_capsule': 'Capsule with a mini graph', 'tip_ps_compact': 'Compact, two lines', 'tip_ps_line': 'Single line', 'tip_ps_orb': 'Circle with a speed ring', 'tip_ps_bars': 'Equalizer bars + number', 'tip_ps_ring': 'Two concentric rings: down and up', 'tip_ps_dot': 'Tiniest: dot + number', 'tip_ps_badge': 'Rounded square with a big number', 'tip_ps_split': 'Two colored halves for down/up', 'tip_ps_wave': 'Live speed wave behind the number', 'tip_ps_gauge': 'Half-circle speedometer with a needle', 'tip_ps_stack': 'Two rows with progress bars', 'tip_ps_led': 'Neon LED digits on a dark background', 'tip_ps_text': 'Outlined text only, no background', 'tip_nic_auto': "Virtual and VPN adapters aren't counted", 'tip_nic_all': 'Every adapter (may double-count with a VPN)', 'tip_nic_primary': 'Only the adapter internet traffic goes through', 'tip_qa_none': 'Only alert', 'tip_qa_heavy': 'Top 3 apps are blocked until midnight', 'tip_qa_all': 'All apps are blocked until midnight', 'tip_cal_g': 'Gregorian months (Jan…)', 'tip_cal_j': 'Jalali months (Farvardin…)', 'tip_btn_t_start': 'Start the download/upload speed test', 'tip_btn_t_check': 'Check or refresh this section', 'tip_btn_dns_run': 'Measure the response time of all DNS servers', 'tip_btn_dns_apply': 'Set the selected DNS on the main adapter', 'tip_btn_dns_auto': 'Back to automatic DNS (DHCP)', 'tip_btn_dns_add': 'Add a custom DNS to the list', 'tip_btn_dns_del': 'Remove the selected DNS from the list', 'tip_btn_dns_reset_list': 'Restore the default DNS list', 'tip_btn_lan_scan': 'Find devices connected to the router', 'tip_btn_wf_suggest': 'Suggest the least crowded Wi-Fi channel', 'tip_btn_pg_set': 'Use this address as the main ping target', 'tip_btn_pg_add': 'Add a target to the multi-ping', 'tip_btn_sp_search': 'Search speed test servers by city or provider', 'tip_btn_h_export': "Save this range's stats as a CSV file", 'tip_btn_r_apply': 'Apply the selected profile', 'tip_btn_r_edit': 'Edit the selected item', 'tip_btn_r_add': 'Add a schedule rule', 'tip_btn_r_add_prof': 'Add a new profile', 'tip_btn_r_del': 'Delete the selected item', 'tip_btn_r_restore': 'Restore the built-in items', 'tip_btn_r_ip_release': 'Release the blocked IP', 'tip_opt_f_all': 'All apps', 'tip_opt_f_active': 'Only apps with traffic right now', 'tip_opt_f_blocked': 'Only blocked apps', 'tip_opt_sort_speed': 'Sort by current speed', 'tip_opt_sort_usage': "Sort by today's usage", 'tip_opt_sort_name': 'Sort by name', 'tip_opt_cv_conn': 'Connection list', 'tip_opt_cv_dom': 'Usage per domain', 'tip_opt_c_live': 'Established connections', 'tip_opt_c_listen': 'Listening ports', 'tip_opt_c_all': 'All connections', 'tip_opt_h_7': 'Last 7 days chart', 'tip_opt_h_14': 'Last 14 days chart', 'tip_opt_h_30': 'Last 30 days chart', 'tip_opt_h_hours': 'Today hour by hour', 'tip_opt_sp_near': 'Nearest servers', 'tip_opt_sp_iran': 'Servers in Iran', 'tip_opt_sp_search': 'Search by city', 'tip_chip_peak_down': "Today's highest download speed", 'tip_chip_peak_up': "Today's highest upload speed", 'tip_chip_ping': 'Current latency to the chosen target', 'tip_chip_session': 'Usage since the app was started', 'tip_search': 'Search by app name, address or host name', 'tip_pg_host': 'Any IP or domain to ping'})


TXT["fa"].update({'ps_micro': 'فوق\u200cکوچک', 'st_contrast': 'کنتراست بالا', 'tip_ps_micro': 'کوچک\u200cترین شکل برای نوار وظیفه: فقط عدد', 's_pscale': 'اندازه\u200cی قرص', 's_pfont': 'فونت قرص', 'font_default': 'پیش\u200cفرض', 's_panim': 'انیمیشن نرم و ضربان رکورد', 's_sec_widgets': 'ویجت بزرگ و نمایش روی بازی', 's_big': 'ویجت بزرگ دسکتاپ', 's_ov': 'نمایش روی بازی (Overlay)', 's_ov_mode': 'زمان نمایش', 'ov_always': 'همیشه', 'ov_full': 'فقط تمام\u200cصفحه', 's_ov_corner': 'گوشه\u200cی نمایش', 'oc_tl': 'بالا\u200cچپ', 'oc_tr': 'بالا\u200cراست', 'oc_bl': 'پایین\u200cچپ', 'oc_br': 'پایین\u200cراست', 's_ov_op': 'شفافیت نمایش', 's_ov_scale': 'اندازه\u200cی نمایش', 'big_close': 'بستن ویجت', 's_sec_newapp': 'برنامه\u200cی جدید', 's_na_mode': 'وقتی برنامه\u200cی تازه به اینترنت وصل می\u200cشود', 'nam_off': 'هیچ', 'nam_ask': 'بپرس', 'nam_block': 'بلاک', 's_na_hold': 'تا تصمیم من، اینترنتش بسته بماند', 's_na_timeout': 'مهلت پاسخ', 'na_wait': 'تا پاسخ من', 's_na_default': 'اگر پاسخ ندادم', 'nad_allow': 'اجازه', 'nad_block': 'بلاک', 's_a_port': 'هشدار پورت غیرمعمول برنامه\u200cی جدید', 's_sec_win': 'ویندوز', 's_wu': 'جلوگیری از دانلود آپدیت ویندوز', 's_wu_temp': 'اجازه\u200cی موقت آپدیت (۱ ساعت)', 's_lanwatch': 'هشدار دستگاه ناشناس در شبکه', 's_webhook_on': 'ارسال رویدادها به وب\u200cهوک', 's_webhook_url': 'آدرس وب\u200cهوک', 's_webhook_test': 'ارسال آزمایشی', 's_report': 'گزارش خودکار', 'rpa_off': 'خاموش', 'rpa_daily': 'روزانه', 'rpa_weekly': 'هفتگی', 's_report_now': 'ساخت و باز کردن گزارش', 'na_title': 'برنامه\u200cی تازه می\u200cخواهد به اینترنت وصل شود', 'na_dest': 'مقصد', 'na_pub': 'سازنده', 'na_unusual': 'هشدار: پورت غیرمعمول است؛ ممکن است ارتباط مشکوک باشد.', 'na_allow': 'اجازه (همیشه)', 'na_once': 'فقط این بار', 'na_block1h': 'بلاک ۱ ساعت', 'na_block': 'بلاک دائمی', 'na_auto': 'اگر پاسخ ندهید، {s} ثانیه\u200cی دیگر: {act}', 'tip_na_allow': 'همیشه اجازه\u200cی اینترنت؛ دیگر نمی\u200cپرسد', 'tip_na_once': 'فقط الان اجازه؛ دفعه\u200cی بعد دوباره می\u200cپرسد', 'tip_na_block1h': 'اینترنت برنامه ۱ ساعت قطع می\u200cشود', 'tip_na_block': 'اینترنت برنامه تا وقتی خودتان باز نکنید قطع می\u200cماند', 'n_port_t': 'پورت غیرمعمول', 'n_port_m': 'برنامه\u200cی {app} به پورت غیرمعمول {port} وصل شد.', 'n_na_blk_t': 'برنامه\u200cی جدید بلاک شد', 'n_na_blk_m': 'اینترنت {app} خودکار قطع شد (تنظیمات: برنامه\u200cی جدید → بلاک).', 'n_dev_t': 'دستگاه ناشناس در شبکه', 'n_dev_m': 'دستگاه تازه\u200cای وصل شد: {ip} · {mac} · {host}', 'wu_t': 'آپدیت ویندوز', 'wu_reblocked': 'مهلت موقت تمام شد؛ دانلود آپدیت دوباره بسته شد.', 'wu_on_m': 'دانلود آپدیت ویندوز بسته شد و نگهبان فعال است.', 'wu_off_m': 'دانلود آپدیت ویندوز دوباره مجاز شد.', 'wu_temp_m': 'آپدیت ویندوز برای {m} دقیقه مجاز است؛ بعد خودکار بسته می\u200cشود.', 'wu_warn': 'با فعال کردن این گزینه، ویندوز آپدیت (از جمله آپدیت امنیتی) دانلود نمی\u200cکند و اگر دوباره روشنش کند، برنامه خاموشش می\u200cکند.\n\nادامه می\u200cدهید؟', 'wu_hint': 'سرویس\u200cها خاموش، سیاست رجیستری و قانون فایروال ساخته می\u200cشود و هر ۶۰ ثانیه چک می\u200cشود.', 'rp_title': 'گزارش مصرف اینترنت', 'rp_total': 'مجموع', 'rp_avg': 'میانگین روزانه', 'rp_daily': 'مصرف روزانه', 'rp_hours': 'مصرف به تفکیک ساعت', 'rp_split': 'داخلی / بین\u200cالمللی', 'rp_ir': 'داخلی (ایران)', 'rp_world': 'بین\u200cالمللی', 'rp_lan': 'شبکه\u200cی محلی', 'rp_kind': 'نوع', 'rp_apps': 'پرمصرف\u200cترین برنامه\u200cها', 'rp_doms': 'پرمصرف\u200cترین دامنه\u200cها', 'rp_domain': 'دامنه', 'rp_cycles': 'مقایسه\u200cی دوره\u200cهای سهمیه', 'rp_ready_t': 'گزارش آماده شد', 'rp_ready_m': 'برای باز کردن گزارش اینجا کلیک کنید.', 'cv_map': 'نقشه', 'map_empty': 'هنوز مقصدی با موقعیت شناخته\u200cشده ثبت نشده است', 'tip_gx': 'سهم ترافیک داخلی (ایران) و بین\u200cالمللی امروز بر اساس کشور IP مقصد', 'gw_open': 'صفحه\u200cی مودم', 'gw_none': 'آدرس مودم پیدا نشد', 'ps_scan': 'اسکن پورت', 'ps_private': 'فقط IPهای شبکه\u200cی محلی قابل اسکن هستند', 'ps_none': 'پورت بازی پیدا نشد', 'mtr_title': 'مسیر شبکه (MTR)', 'mtr_start': 'شروع', 'mtr_loss': 'افت', 'mtr_avg': 'میانگین', 'mtr_best': 'بهترین', 'mtr_hops': 'گام', 'mtr_dns': 'آدرس پیدا نشد', 'pgrp_custom': 'دلخواه', 'pgrp_iran': 'ایران', 'pgrp_world': 'جهانی', 'pgrp_gaming': 'بازی', 'tip_big': 'ویجت بزرگ: بکشید تا جابه\u200cجا شود، از گوشه\u200cی پایین\u200cراست اندازه\u200cاش را تغییر دهید، راست\u200cکلیک = بستن', 'tip_pill_scale': 'اندازه\u200cی کل قرص (۵۰ تا ۲۵۰٪)؛ برای صفحه\u200cهای بزرگ یا دسترس\u200cپذیری', 'tip_pill_font': 'فونت متن قرص', 'tip_pill_anim': 'عدد قرص نرم عوض می\u200cشود و با رکورد تازه\u200cی سرعت ضربان می\u200cزند', 'tip_big_on': 'ویجت بزرگ دسکتاپ با نمودار زنده، سهمیه و پرمصرف\u200cترین برنامه\u200cها', 'tip_ov_on': 'نمایش کوچک سرعت و پینگ روی بازی؛ فقط روی بازی\u200cهای Windowed/Borderless کار می\u200cکند', 'tip_ov_mode': 'همیشه نشان بده یا فقط وقتی برنامه\u200cی تمام\u200cصفحه (بازی) فعال است', 'tip_ov_corner': 'گوشه\u200cای از صفحه که نمایش در آن قرار می\u200cگیرد', 'tip_ov_opacity': 'شفافیت نمایش روی بازی (۰ تا ۱۰۰)', 'tip_ov_scale': 'اندازه\u200cی نمایش روی بازی', 'tip_newapp_mode': 'وقتی برنامه\u200cی تازه\u200cای اولین بار از اینترنت استفاده می\u200cکند: هیچ کاری نکن، بپرس، یا خودکار بلاکش کن', 'tip_newapp_hold': 'تا جواب ندهید اینترنت برنامه\u200cی تازه بسته می\u200cماند (برنامه\u200cهای سیستمی مستثنا هستند)', 'tip_newapp_timeout': 'چند ثانیه منتظر جواب بماند. ۰ = تا جواب ندهید منتظر می\u200cماند', 'tip_newapp_default': 'اگر در مهلت جواب ندادید چه شود', 'tip_alert_port': 'هشدار وقتی برنامه\u200cی تازه به پورتی غیر از پورت\u200cهای رایج (وب، ایمیل، DNS…) وصل شود', 'tip_wu_block': 'قطع دائمی دانلود آپدیت ویندوز: سرویس\u200cها خاموش، سیاست رجیستری و فایروال؛ نگهبان هر ۶۰ ثانیه چک می\u200cکند', 'tip_wu_allow': 'برای ۱ ساعت آپدیت را آزاد می\u200cکند و بعد خودکار دوباره می\u200cبندد', 'tip_lan_watch': 'هر ۵ دقیقه شبکه را بی\u200cصدا اسکن می\u200cکند و برای دستگاه ناشناس تازه اعلان می\u200cدهد', 'tip_webhook_on': 'هر اعلان مهم (قطعی، سهمیه، برنامه\u200cی جدید…) به\u200cصورت JSON به آدرس وب\u200cهوک فرستاده می\u200cشود (مثلاً ربات تلگرام یا Discord)', 'tip_webhook_url': 'آدرس http یا https که اعلان\u200cها به آن POST می\u200cشود', 'tip_webhook_test': 'یک پیام آزمایشی به وب\u200cهوک می\u200cفرستد', 'tip_report_auto': 'ساخت خودکار گزارش HTML: روزانه (دیروز) یا هفتگی (شنبه\u200cها)؛ با کلیک روی اعلان باز می\u200cشود', 'tip_report_now': 'همین حالا گزارش ۷ روز اخیر ساخته و در مرورگر باز می\u200cشود', 'tip_btn_gw_open': 'باز کردن صفحه\u200cی مدیریت مودم در مرورگر', 'tip_btn_ps_scan': 'اسکن پورت\u200cهای رایج دستگاه (فقط شبکه\u200cی محلی)', 'tip_btn_mtr_start': 'مسیر پکت\u200cها تا مقصد و افت و تأخیر هر گام', 'tip_opt_cv_map': 'نقشه\u200cی جهان مقصدهای امروز'})


TXT["en"].update({'ps_micro': 'Micro', 'st_contrast': 'High contrast', 'tip_ps_micro': 'Smallest shape for the taskbar: numbers only', 's_pscale': 'Pill size', 's_pfont': 'Pill font', 'font_default': 'Default', 's_panim': 'Smooth animation & record pulse', 's_sec_widgets': 'Big widget & game overlay', 's_big': 'Big desktop widget', 's_ov': 'In-game overlay', 's_ov_mode': 'Show', 'ov_always': 'Always', 'ov_full': 'Fullscreen only', 's_ov_corner': 'Overlay corner', 'oc_tl': 'Top-left', 'oc_tr': 'Top-right', 'oc_bl': 'Bottom-left', 'oc_br': 'Bottom-right', 's_ov_op': 'Overlay opacity', 's_ov_scale': 'Overlay size', 'big_close': 'Close widget', 's_sec_newapp': 'New apps', 's_na_mode': 'When a new app first goes online', 'nam_off': 'Nothing', 'nam_ask': 'Ask me', 'nam_block': 'Block', 's_na_hold': 'Keep it offline until I decide', 's_na_timeout': 'Answer timeout', 'na_wait': 'until I answer', 's_na_default': "If I don't answer", 'nad_allow': 'Allow', 'nad_block': 'Block', 's_a_port': 'Alert on unusual port of a new app', 's_sec_win': 'Windows', 's_wu': 'Block Windows Update downloads', 's_wu_temp': 'Allow updates temporarily (1 h)', 's_lanwatch': 'Alert on unknown LAN device', 's_webhook_on': 'Send events to a webhook', 's_webhook_url': 'Webhook URL', 's_webhook_test': 'Send a test', 's_report': 'Automatic report', 'rpa_off': 'Off', 'rpa_daily': 'Daily', 'rpa_weekly': 'Weekly', 's_report_now': 'Build & open report', 'na_title': 'A new app wants to go online', 'na_dest': 'Destination', 'na_pub': 'Publisher', 'na_unusual': 'Warning: unusual port — the connection may be suspicious.', 'na_allow': 'Allow (always)', 'na_once': 'Just this once', 'na_block1h': 'Block 1 hour', 'na_block': 'Block forever', 'na_auto': "If you don't answer, in {s}s: {act}", 'tip_na_allow': 'Always allow internet; never ask again', 'tip_na_once': 'Allow now; ask again next time', 'tip_na_block1h': "Cut the app's internet for 1 hour", 'tip_na_block': "Cut the app's internet until you unblock it", 'n_port_t': 'Unusual port', 'n_port_m': '{app} connected to unusual port {port}.', 'n_na_blk_t': 'New app blocked', 'n_na_blk_m': "{app}'s internet was cut automatically (Settings: New apps → Block).", 'n_dev_t': 'Unknown device on your network', 'n_dev_m': 'A new device joined: {ip} · {mac} · {host}', 'wu_t': 'Windows Update', 'wu_reblocked': 'Temporary window ended; update downloads are blocked again.', 'wu_on_m': 'Windows Update downloads are blocked and the guard is active.', 'wu_off_m': 'Windows Update downloads are allowed again.', 'wu_temp_m': 'Windows Update is allowed for {m} minutes, then it is blocked again automatically.', 'wu_warn': 'With this on, Windows will not download updates (including security updates) and the app switches it off again if Windows re-enables it.\n\nContinue?', 'wu_hint': 'Services are disabled, registry policy and a firewall rule are created, and checked every 60 seconds.', 'rp_title': 'Internet usage report', 'rp_total': 'Total', 'rp_avg': 'Daily average', 'rp_daily': 'Daily usage', 'rp_hours': 'Usage by hour', 'rp_split': 'Domestic / International', 'rp_ir': 'Domestic (Iran)', 'rp_world': 'International', 'rp_lan': 'Local network', 'rp_kind': 'Type', 'rp_apps': 'Top apps', 'rp_doms': 'Top domains', 'rp_domain': 'Domain', 'rp_cycles': 'Quota cycles comparison', 'rp_ready_t': 'Report ready', 'rp_ready_m': 'Click here to open the report.', 'cv_map': 'Map', 'map_empty': 'No destination with a known location yet', 'tip_gx': "Share of today's domestic (Iran) vs international traffic by destination IP country", 'gw_open': 'Router page', 'gw_none': 'Router address not found', 'ps_scan': 'Port scan', 'ps_private': 'Only local-network IPs can be scanned', 'ps_none': 'No open port found', 'mtr_title': 'Network path (MTR)', 'mtr_start': 'Start', 'mtr_loss': 'Loss', 'mtr_avg': 'Avg', 'mtr_best': 'Best', 'mtr_hops': 'hops', 'mtr_dns': 'Host not found', 'pgrp_custom': 'Custom', 'pgrp_iran': 'Iran', 'pgrp_world': 'World', 'pgrp_gaming': 'Gaming', 'tip_big': 'Big widget: drag to move, drag the bottom-right corner to resize, right-click to close', 'tip_pill_scale': 'Overall pill size (50–250%) for big screens or accessibility', 'tip_pill_font': 'Pill text font', 'tip_pill_anim': 'Numbers change smoothly and the pill pulses on a new speed record', 'tip_big_on': 'Big desktop widget with live chart, quota and top apps', 'tip_ov_on': 'Small speed & ping overlay over games; works on Windowed/Borderless games only', 'tip_ov_mode': 'Always show, or only while a fullscreen app (game) is active', 'tip_ov_corner': 'Screen corner for the overlay', 'tip_ov_opacity': 'Overlay opacity (0–100)', 'tip_ov_scale': 'Overlay size', 'tip_newapp_mode': 'When a new app uses the internet for the first time: do nothing, ask, or block automatically', 'tip_newapp_hold': 'The new app stays offline until you answer (system apps are exempt)', 'tip_newapp_timeout': 'How many seconds to wait. 0 = wait until you answer', 'tip_newapp_default': "What happens if you don't answer in time", 'tip_alert_port': 'Alert when a new app connects to a port other than common ones (web, mail, DNS…)', 'tip_wu_block': 'Permanently stop Windows Update downloads: services off, registry policy and firewall; a guard checks every 60 s', 'tip_wu_allow': 'Allow updates for 1 hour, then block them again automatically', 'tip_lan_watch': 'Quietly scans the network every 5 minutes and alerts on a new unknown device', 'tip_webhook_on': 'Every important alert (outage, quota, new app…) is POSTed as JSON to the webhook (e.g. a Telegram or Discord bot)', 'tip_webhook_url': 'http or https address the alerts are POSTed to', 'tip_webhook_test': 'Send a test message to the webhook', 'tip_report_auto': 'Auto-build an HTML report: daily (yesterday) or weekly (Saturdays); click the notification to open it', 'tip_report_now': 'Build the last-7-days report now and open it in the browser', 'tip_btn_gw_open': 'Open the router admin page in the browser', 'tip_btn_ps_scan': 'Scan common ports of a device (local network only)', 'tip_btn_mtr_start': 'Packet path to the destination with loss and latency per hop', 'tip_opt_cv_map': "World map of today's destinations"})
