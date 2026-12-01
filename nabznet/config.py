"""ثابت‌ها، مسیرها و تنظیمات پیش‌فرض برنامه."""
import os
from pathlib import Path


APP_NAME = "NabzNet"


APP_VERSION = "3.3"


AUTHOR_FA, AUTHOR_EN = "مهرداد آزادگان", "Mehrdad Azadegan"


AUTHOR_TELEGRAM = "https://t.me/favme"


AUTHOR_GITHUB = "https://github.com/mehrdad2200/"


AUTHOR_EMAIL = "mehrdad2200@gmail.com"


HIST = 60              # ثانیه‌های نمودار زنده


MAX_ROWS = 80


TRAY_OFFSET = 275


NOWIN = 0x08000000


GB = 1024 ** 3


DEFAULT_CFG = {
    "lang": "fa", "bits": False, "pill_mode": "both", "pill_style": "capsule", "style": "aurora",
    "mode": "auto", "opacity": 92, "idle_opacity": 45, "mini_graph": True, "frost": True,
    "panel_alpha": 78, "pill_lat": True, "pinned": False, "ping_host": "1.1.1.1",
    "daily_gb": 0, "monthly_gb": 0,
    "alert_quota": True, "alert_offline": True, "alert_speed": False, "alert_speed_mb": 10,
    "alert_new": False, "alert_forecast": True,
    "fade_delay": 30, "ping_mode": "icmp",
    "ping_list": ["1.1.1.1", "8.8.8.8", "178.22.122.100", "digikala.com", "aparat.com"],
    "cycle_day": 1, "night_on": False, "night_start": 0, "night_end": 360, "night_gb": 0, "night_free": True,
    "quota_action": "none", "speed_every_h": 0, "speed_provider": "cloudflare", "speed_server": None,
    "speed_url": "", "speed_secs": 7, "hotkey": True, "panel_pos": None, "taskbar_blocked": False,
    "dnd": False, "quiet_on": False, "quiet_start": 1380, "quiet_end": 420,
    "alert_quality": False, "alert_ip": False, "web_on": False, "web_port": 8765, "web_token": "",
    "price_gb": 0,
    "frost_level": 35, "tm_v": 2, "cycle_cal": "gregorian", "nic_mode": "auto", "hotkey_key": "N",
    "geo_on": True, "dns_custom": [], "dns_hidden": [],
    "pill_scale": 100, "pill_font": "", "pill_anim": True,
    "big_on": False, "big_geom": [],
    "ov_on": False, "ov_mode": "fullscreen", "ov_corner": "tr", "ov_opacity": 75, "ov_scale": 100,
    "newapp_mode": "ask", "newapp_hold": True, "newapp_timeout": 45, "newapp_default": "allow",
    "alert_port": True, "wu_block": False, "wu_until": 0, "lan_watch": True,
    "report_auto": "off", "report_last": "", "webhook_on": False, "webhook_url": "", "ping_group": "custom",
}


PROTECTED = {"system", "svchost.exe", "lsass.exe", "services.exe", "wininit.exe",
             "csrss.exe", "smss.exe", "winlogon.exe", "other"}


DATA_DIR = Path(os.environ.get("APPDATA", str(Path.home()))) / "NabzNet"
LEGACY_DATA_DIR = Path(os.environ.get("APPDATA", str(Path.home()))) / "NetPulse"


def migrate_legacy_data():
    """اگر نسخه‌ی قدیمی (NetPulse) داده داشت، یک‌بار به پوشه‌ی NabzNet کپی می‌شود (داده‌ی قدیمی دست‌نخورده می‌ماند)."""
    try:
        if LEGACY_DATA_DIR.is_dir() and not DATA_DIR.exists():
            import shutil
            shutil.copytree(str(LEGACY_DATA_DIR), str(DATA_DIR))
    except Exception:
        pass


DATA_FILE = DATA_DIR / "data.json"


TASK_NAME = "NabzNet"


IPC_NAME = "NabzNet_ipc"


FA_MONTHS = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
             "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"]


EN_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


COMMON_PORTS = {20, 21, 22, 25, 53, 80, 110, 123, 143, 443, 465, 587, 853, 993, 995, 1883, 3478, 5222, 5228,
                5353, 5355, 8080, 8443, 8883, 19302}


SCAN_PORTS = {21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS", 80: "HTTP", 110: "POP3", 111: "RPC",
              135: "MS-RPC", 139: "NetBIOS", 143: "IMAP", 161: "SNMP", 443: "HTTPS", 445: "SMB", 465: "SMTPS",
              515: "LPD", 548: "AFP", 554: "RTSP", 587: "SMTP", 631: "IPP", 993: "IMAPS", 995: "POP3S",
              1080: "SOCKS", 1433: "MSSQL", 1723: "PPTP", 1883: "MQTT", 2049: "NFS", 3000: "Dev", 3306: "MySQL",
              3389: "RDP", 5000: "UPnP/Web", 5060: "SIP", 5353: "mDNS", 5432: "PostgreSQL", 5555: "ADB",
              5900: "VNC", 5985: "WinRM", 6379: "Redis", 8000: "HTTP-alt", 8008: "HTTP-alt", 8080: "HTTP-proxy",
              8081: "HTTP-alt", 8443: "HTTPS-alt", 8888: "HTTP-alt", 9000: "Web", 9090: "Web", 9100: "Printer",
              9200: "Elastic", 27017: "MongoDB", 32400: "Plex", 49152: "UPnP", 62078: "iPhone-sync"}


PING_GROUPS = {
    "iran": ["digikala.com", "aparat.com", "divar.ir", "snapp.ir", "178.22.122.100"],
    "world": ["1.1.1.1", "8.8.8.8", "9.9.9.9", "google.com", "cloudflare.com"],
    "gaming": ["steampowered.com", "epicgames.com", "riotgames.com", "ea.com", "blizzard.com"],
    "cdn": ["cloudflare.com", "fastly.com", "akamai.com", "cdn.jsdelivr.net", "cdnjs.cloudflare.com"],
}


# پیشنهادهای آماده برای پینگ و DNS (شامل ایران)
PING_PRESETS = [("Cloudflare", "1.1.1.1"), ("Google", "8.8.8.8"), ("Quad9", "9.9.9.9"),
                ("شکن", "178.22.122.100"), ("الکترو", "78.157.42.100"),
                ("digikala", "digikala.com"), ("aparat", "aparat.com"), ("snapp", "snapp.ir")]


DNS_SERVERS = [("Google", "8.8.8.8", "8.8.4.4"), ("Cloudflare", "1.1.1.1", "1.0.0.1"),
               ("Quad9", "9.9.9.9", "149.112.112.112"), ("OpenDNS", "208.67.222.222", "208.67.220.220"),
               ("AdGuard", "94.140.14.14", "94.140.15.15"), ("Shecan", "178.22.122.100", "185.51.200.2"),
               ("Electro", "78.157.42.100", "78.157.42.101"), ("Radar", "10.202.10.10", "10.202.10.11"),
               ("403", "10.202.10.202", "10.202.10.102")]


IR_CITIES = ["Tehran", "Mashhad", "Isfahan", "Shiraz", "Tabriz", "Ahvaz", "Rasht", "Kermanshah", "Qom", "Karaj"]


WD_SHORT = {"fa": ["د", "س", "چ", "پ", "ج", "ش", "ی"], "en": ["M", "T", "W", "T", "F", "S", "S"]}


WD_FULL = {"fa": ["دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه", "شنبه", "یکشنبه"],
           "en": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]}


WD_ORDER = {"fa": [5, 6, 0, 1, 2, 3, 4], "en": [0, 1, 2, 3, 4, 5, 6]}


STATES = {"ESTABLISHED": "Connected", "SYN_SENT": "Connecting", "SYN_RECV": "Connecting",
          "FIN_WAIT1": "Closing", "FIN_WAIT2": "Closing", "TIME_WAIT": "Closing",
          "CLOSE_WAIT": "Closing", "LAST_ACK": "Closing", "CLOSING": "Closing",
          "LISTEN": "Listening", "NONE": "UDP"}


PILL_MODES = ["both", "down", "up", "sum"]


WEB_SETTINGS = ("alert_quota", "alert_offline", "alert_quality", "alert_ip", "alert_speed", "alert_new", "alert_forecast",
                "alert_port", "lan_watch", "geo_on", "daily_gb", "monthly_gb", "newapp_mode", "pill_mode", "pill_style",
                "bits", "dnd", "quiet_on")


WEB_CMDS = ("block", "speedtest", "dns_bench", "lan_scan", "mtr", "ports", "profile", "wu_allow", "set")
