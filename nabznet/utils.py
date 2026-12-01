"""ابزارهای عمومی: لاگ، قالب‌بندی، تقویم شمسی."""
import ctypes
import datetime
import ipaddress
import os
import sys
import threading
import time

from nabznet.config import DATA_DIR, EN_MONTHS, FA_MONTHS
from nabznet.i18n import BITS, LANG


def log(msg):
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        f = DATA_DIR / "nabznet.log"
        if f.exists() and f.stat().st_size > 300000:
            os.replace(f, f.with_suffix(".old"))
        with open(f, "a", encoding="utf-8") as fh:
            fh.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")
    except Exception:
        pass


_EXC_SEEN = {}


def log_exc(ctx):
    """ثبت خطا در لاگ (حداکثر هر ۶۰ ثانیه یک بار برای هر بخش، تا لاگ پر نشود)."""
    import traceback
    now = time.time()
    if now - _EXC_SEEN.get(ctx, 0) < 60:
        return
    _EXC_SEEN[ctx] = now
    log(f"ERR [{ctx}] " + traceback.format_exc())


def _excepthook(t, v, tb):
    import traceback
    log("EXC " + "".join(traceback.format_exception(t, v, tb)))


sys.excepthook = _excepthook          # بدون این، PyQt6 با هر خطا برنامه را می‌بندد


threading.excepthook = lambda a: _excepthook(a.exc_type, a.exc_value, a.exc_traceback)


def message_box(text, title="NabzNet"):
    try:
        ctypes.windll.user32.MessageBoxW(None, text, title, 0x40)
    except Exception:
        print(text)


def split_bytes(n):
    v = float(max(n, 0))
    units = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while v >= 1024 and i < 4:
        v /= 1024
        i += 1
    s = f"{v:.0f}" if (i == 0 or v >= 100) else f"{v:.1f}"
    return s, units[i]


def split_rate(n):
    if BITS:
        v, units, base = max(n, 0) * 8.0, ["bps", "Kbps", "Mbps", "Gbps"], 1000.0
    else:
        v, units, base = float(max(n, 0)), ["B/s", "KB/s", "MB/s", "GB/s"], 1024.0
    i = 0
    while v >= base and i < 3:
        v /= base
        i += 1
    s = f"{v:.0f}" if (i == 0 or v >= 100) else f"{v:.1f}"
    return s, units[i]


def short_rate(n):
    """سرعت فشرده برای قرص‌های کوچک: 2.5M ، 340K ، 12B"""
    s, u = split_rate(n)
    return f"{s}{u[0]}"


def fmt_bytes(n):
    s, u = split_bytes(n)
    return f"{s} {u}"


def fmt_rate(n):
    s, u = split_rate(n)
    return f"{s} {u}"


def g2j(gy, gm, gd):
    """میلادی → شمسی"""
    g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    gy2 = gy + 1 if gm > 2 else gy
    days = (355666 + 365 * gy + (gy2 + 3) // 4 - (gy2 + 99) // 100 + (gy2 + 399) // 400
            + gd + g_d_m[gm - 1])
    jy = -1595 + 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        jm, jd = 1 + days // 31, 1 + days % 31
    else:
        jm, jd = 7 + (days - 186) // 30, 1 + (days - 186) % 30
    return jy, jm, jd


def j2g(jy, jm, jd):
    """شمسی → میلادی"""
    jy += 1595
    days = (-355668 + 365 * jy + (jy // 33) * 8 + ((jy % 33) + 3) // 4 + jd
            + ((jm - 1) * 31 if jm < 7 else (jm - 7) * 30 + 186))
    gy = 400 * (days // 146097)
    days %= 146097
    if days > 36524:
        days -= 1
        gy += 100 * (days // 36524)
        days %= 36524
        if days >= 365:
            days += 1
    gy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        gy += (days - 1) // 365
        days = (days - 1) % 365
    gd = days + 1
    leap = (gy % 4 == 0 and gy % 100 != 0) or gy % 400 == 0
    sal = [0, 31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    gm = 0
    while gm < 13 and gd > sal[gm]:
        gd -= sal[gm]
        gm += 1
    return gy, gm, gd


def jalali_month_len(jy, jm):
    if jm <= 6:
        return 31
    if jm <= 11:
        return 30
    return 30 if g2j(*j2g(jy, 12, 30)) == (jy, 12, 30) else 29


def rtl(s):
    """متن فارسیِ ترکیبی (عدد + کلمه) را با ترتیب درست راست‌به‌چپ نشان می‌دهد."""
    return "\u202b" + s + "\u202c" if LANG == "fa" else s


def fmt_date(iso, short=False, embed=True):
    try:
        d = datetime.date.fromisoformat(iso)
    except Exception:
        return iso
    if LANG == "fa":
        jy, jm, jd = g2j(d.year, d.month, d.day)
        if short:
            return str(jd)
        s = f"{jd} {FA_MONTHS[jm - 1]}"
        return rtl(s) if embed else s
    return str(d.day) if short else f"{EN_MONTHS[d.month - 1]} {d.day}"


def fmt_duration(sec):
    sec = int(sec)
    h, m = sec // 3600, (sec % 3600) // 60
    return f"{h}:{m:02d}" if h else f"{m}m"


def is_private_ip(ip):
    try:
        a = ipaddress.ip_address(ip)
        return a.is_private or a.is_loopback or a.is_link_local or a.is_multicast
    except Exception:
        return True


def minutes_of(hhmm):
    try:
        h, m = hhmm.split(":")
        return int(h) * 60 + int(m)
    except Exception:
        return 0
