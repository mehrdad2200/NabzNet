"""رنگ‌ها، سبک‌های شیشه‌ای و فونت (تغییر تم در لحظه)."""
import re
import sys
from pathlib import Path

from PyQt6.QtGui import QColor, QFontDatabase

from nabznet._shared import publishes


FONT_FAMILY = "Vazirmatn"


#  نام: (دریافت, ارسال, تاریک(bg1,bg2), روشن(bg1,bg2), لکه‌های نور[(x,y,شعاع,رنگ,شفافیت)])
SOLID_STYLES = ("simple", "contrast")


STYLES = {
    "aurora":  ("#5EEAD4", "#A78BFA", ("#0a0f1f", "#171d3a"), ("#e8eeff", "#f7f0ff"),
                [(0.88, 0.05, 0.55, "#7c5cff", 80), (0.08, 0.95, 0.5, "#2dd4bf", 50), (0.5, 0.5, 0.35, "#f472b6", 22)]),
    "frosted": ("#7DD3FC", "#818CF8", ("#0e1626", "#1d2b45"), ("#dfe9fb", "#eef1ff"),
                [(0.15, 0.1, 0.6, "#9ec5ff", 60), (0.9, 0.9, 0.55, "#c4b5fd", 50)]),
    "neon":    ("#22E5FF", "#FF4FD8", ("#04050d", "#0c0722"), ("#f3ecff", "#e8fbff"),
                [(0.9, 0.05, 0.6, "#ff2bd6", 95), (0.05, 0.95, 0.6, "#00e5ff", 85), (0.5, 0.5, 0.3, "#7c5cff", 40)]),
    "sunset":  ("#FDBA74", "#F472B6", ("#1b0f24", "#3a1030"), ("#fff1e6", "#ffe3ef"),
                [(0.9, 0.05, 0.6, "#ff8a3d", 85), (0.1, 0.95, 0.55, "#ff3d81", 70)]),
    "ocean":   ("#67E8F9", "#60A5FA", ("#04141f", "#073b4c"), ("#e3f6ff", "#d9f0ff"),
                [(0.9, 0.05, 0.6, "#22d3ee", 80), (0.1, 0.95, 0.55, "#3b82f6", 70)]),
    "forest":  ("#86EFAC", "#BEF264", ("#07160f", "#0f2e1f"), ("#e8f7ec", "#f3fbe9"),
                [(0.9, 0.05, 0.6, "#34d399", 75), (0.1, 0.95, 0.55, "#a3e635", 55)]),
    "mono":    ("#E5E7EB", "#9CA3AF", ("#0d0d0f", "#1b1b21"), ("#f2f2f4", "#e6e6ea"),
                [(0.9, 0.05, 0.6, "#ffffff", 22)]),
    "simple":  ("#5EEAD4", "#A78BFA", ("#000000", "#000000"), ("#ffffff", "#ffffff"), []),
    "contrast": ("#00E5FF", "#FFE600", ("#000000", "#000000"), ("#ffffff", "#ffffff"), []),
}


OLD_THEMES = {"lime": "forest", "mono": "mono", "aurora": "aurora", "ocean": "ocean", "sunset": "sunset"}


STYLE = "aurora"


DARK = True


TEXT, MUTED = "#F2F2F8", "#8E8EA6"


OVR = (255, 255, 255)                  # رنگ لایه‌های شفاف (سفید در تاریک، سرمه‌ای در روشن)


ROSE, AMBER, GREEN = "#FB7185", "#FBBF24", "#4ADE80"


BG1, BG2, SOLID = "#0a0f1f", "#171d3a", "#171d3a"


BLOBS = []


TEAL, VIOLET = STYLES["aurora"][0], STYLES["aurora"][1]   # رنگ دریافت و ارسال


def system_is_dark():
    try:
        import winreg
        k = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                           r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")
        return winreg.QueryValueEx(k, "AppsUseLightTheme")[0] == 0
    except Exception:
        return True


def taskbar_is_light():
    try:
        import winreg
        k = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                           r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")
        return winreg.QueryValueEx(k, "SystemUsesLightTheme")[0] == 1
    except Exception:
        return False


@publishes('AMBER', 'BG1', 'BG2', 'BLOBS', 'DARK', 'GREEN', 'MUTED', 'OVR', 'ROSE', 'SOLID', 'STYLE', 'TEAL', 'TEXT', 'VIOLET')
def set_style(style, mode="auto"):
    """سبک شیشه‌ای + حالت تاریک/روشن را روی رنگ‌های سراسری اعمال می‌کند."""
    global STYLE, DARK, TEXT, MUTED, OVR, ROSE, AMBER, GREEN, BG1, BG2, SOLID, BLOBS, TEAL, VIOLET
    if style not in STYLES:
        style = OLD_THEMES.get(style, "aurora")
    STYLE = style
    DARK = system_is_dark() if mode == "auto" else mode == "dark"
    down, up, dk, lt, blobs = STYLES[style]
    BG1, BG2 = dk if DARK else lt
    BLOBS = [(x, y, r, QColor(c), int(a * (1.0 if DARK else 0.7))) for x, y, r, c, a in blobs]
    if DARK:
        TEXT, MUTED, OVR = "#F2F2F8", "#9aa4c8", (255, 255, 255)
        ROSE, AMBER, GREEN = "#FB7185", "#FBBF24", "#4ADE80"
        TEAL, VIOLET = down, up
        SOLID = BG2
    else:
        TEXT, MUTED, OVR = "#1a2040", "#5a6388", (30, 40, 90)
        ROSE, AMBER, GREEN = "#E11D48", "#D97706", "#16A34A"
        TEAL, VIOLET = QColor(down).darker(160).name(), QColor(up).darker(150).name()
        SOLID = "#ffffff" if style in SOLID_STYLES else "#f3f5ff"


def ov(a):
    return QColor(OVR[0], OVR[1], OVR[2], int(a))


def tq(qss):
    """قالب QSS را با رنگ‌های تم فعلی پر می‌کند."""
    qss = re.sub(r"rgba\(255,255,255,(\d+)\)",
                 lambda m: f"rgba({OVR[0]},{OVR[1]},{OVR[2]},{m.group(1)})", qss)
    return (qss.replace("@text@", TEXT).replace("@muted@", MUTED).replace("@solid@", SOLID)
            .replace("@accent@", TEAL))


@publishes('FONT_FAMILY')
def load_fonts():
    """وزیرمتن را از پوشه‌ی assets/fonts بسته (یا کنار فایل اجرایی) بارگذاری می‌کند."""
    global FONT_FAMILY
    dirs = [Path(__file__).resolve().parent / "assets" / "fonts"]
    if getattr(sys, "frozen", False):
        dirs.append(Path(sys.executable).parent / "assets" / "fonts")
    for d in dirs:
        try:
            for c in d.glob("Vazirmatn*.ttf"):
                QFontDatabase.addApplicationFont(str(c))
        except Exception:
            pass
    fams = set(QFontDatabase.families())
    for f in ("Vazirmatn", "Vazirmatn UI", "Vazir", "Segoe UI Variable Text", "Segoe UI", "Tahoma"):
        if f in fams:
            FONT_FAMILY = f
            break
    return FONT_FAMILY


def qcolor(c, alpha=None):
    q = QColor(c)
    if alpha is not None:
        q.setAlpha(int(alpha))
    return q


def lat_color(engine):
    if not engine.online:
        return ROSE
    ms = engine.latency
    if ms is None:
        return MUTED
    return GREEN if ms < 80 else AMBER if ms < 200 else ROSE
