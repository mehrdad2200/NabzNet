"""ابزارهای نقاشی: SVG، شیشه، سایه، تاری."""
import ctypes
from pathlib import Path

from PyQt6.QtCore import QByteArray, QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush, QColor, QIcon, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap,
    QRadialGradient)

from nabznet.theme import (
    BG1, BG2, BLOBS, DARK, SOLID_STYLES, STYLE, TEAL, TEXT, VIOLET, ov, qcolor)
from nabznet.ui.icons import ICONS


try:
    from PyQt6.QtSvg import QSvgRenderer
except Exception:               # pragma: no cover
    QSvgRenderer = None


_SVG_CACHE = {}


def _renderer(name, color, sw):
    key = (name, color, sw)
    r = _SVG_CACHE.get(key)
    if r is None and QSvgRenderer is not None:
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" '
               'stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round">%s</svg>'
               % (color, sw, ICONS.get(name, "")))
        r = QSvgRenderer(QByteArray(svg.encode("utf-8")))
        _SVG_CACHE[key] = r
    return r


def draw_svg(p, name, rect, color, sw=1.9, opacity=1.0):
    r = _renderer(name, QColor(color).name(), sw)
    if r is None:
        return
    p.save()
    p.setOpacity(p.opacity() * opacity)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    r.render(p, QRectF(rect))
    p.restore()


def svg_pixmap(name, color, size=18, sw=1.9, dpr=2):
    pm = QPixmap(int(size * dpr), int(size * dpr))
    pm.setDevicePixelRatio(dpr)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    draw_svg(p, name, QRectF(0, 0, size, size), color, sw)
    p.end()
    return pm


def svg_icon(name, color=None, size=18):
    return QIcon(svg_pixmap(name, color or TEXT, size))


def icon_at(p, name, cx, cy, size, color, sw=1.9, opacity=1.0):
    draw_svg(p, name, QRectF(cx - size / 2, cy - size / 2, size, size), color, sw, opacity)


def is_rtl(w):
    return w.layoutDirection() == Qt.LayoutDirection.RightToLeft


def pill_occluded(widget):
    """آیا نوار وظیفه‌ی ویندوز روی این پنجره کشیده شده است؟ (z-order)"""
    try:
        from ctypes import wintypes
        u = ctypes.windll.user32
        u.GetWindow.restype = ctypes.c_void_p
        u.GetWindow.argtypes = [ctypes.c_void_p, ctypes.c_uint]
        u.IsWindowVisible.argtypes = [ctypes.c_void_p]
        u.GetClassNameW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int]
        u.GetWindowRect.argtypes = [ctypes.c_void_p, ctypes.POINTER(wintypes.RECT)]
        hwnd = int(widget.winId())
        r = wintypes.RECT()
        u.GetWindowRect(hwnd, ctypes.byref(r))
        h = u.GetWindow(hwnd, 3)                   # GW_HWNDPREV: پنجره‌های بالاتر
        buf = ctypes.create_unicode_buffer(64)
        n = 0
        while h and n < 300:
            n += 1
            if u.IsWindowVisible(h):
                u.GetClassNameW(h, buf, 64)
                if buf.value in ("Shell_TrayWnd", "Shell_SecondaryTrayWnd"):
                    r2 = wintypes.RECT()
                    u.GetWindowRect(h, ctypes.byref(r2))
                    if r.left < r2.right and r.right > r2.left and r.top < r2.bottom and r.bottom > r2.top:
                        return True
            h = u.GetWindow(h, 3)
    except Exception:
        return False
    return False


def blur_pixmap(pm, div=7):
    """تاری سریع: کوچک‌کردن و بزرگ‌کردن نرم (بدون وابستگی)."""
    if pm is None or pm.isNull():
        return None
    img = pm.toImage()
    w, h = img.width(), img.height()
    k = Qt.TransformationMode.SmoothTransformation
    ig = Qt.AspectRatioMode.IgnoreAspectRatio
    div = max(1.0, float(div))
    sm = img.scaled(max(2, int(w / div)), max(2, int(h / div)), ig, k)
    sm = sm.scaled(max(2, int(w / (div * 2))), max(2, int(h / (div * 2))), ig, k)
    sm = sm.scaled(max(2, int(w / div)), max(2, int(h / div)), ig, k)
    return QPixmap.fromImage(sm.scaled(w, h, ig, k))


def paint_glass(p, rect, radius, strength=1.0, frost=None, border=True, blobs=True):
    """پس‌زمینه‌ی شیشه‌ای: گرادیان تم + لکه‌های نور + بازتاب بالا + لبه‌ی روشن."""
    path = QPainterPath()
    path.addRoundedRect(rect, radius, radius)
    if STYLE in SOLID_STYLES:                              # تم ساده/کنتراست: رنگ تخت سیاه/سفید، بدون شیشه و بازتاب
        a = int(255 * max(0.0, min(1.0, strength)))
        p.fillPath(path, QBrush(qcolor(BG1, a)))
        if border:
            p.setPen(QPen(QColor(TEXT), 2) if STYLE == "contrast" else QPen(ov(60), 1))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawPath(path)
        return
    p.save()
    p.setClipPath(path)
    if frost is not None:
        p.drawPixmap(rect.toRect(), frost)
    a = int(255 * max(0.0, min(1.0, strength)))
    g = QLinearGradient(rect.topLeft(), rect.bottomRight())
    g.setColorAt(0, qcolor(BG1, a))
    g.setColorAt(1, qcolor(BG2, a))
    p.fillPath(path, QBrush(g))
    if blobs:
        big = max(rect.width(), rect.height())
        for cx, cy, rr, col, al in BLOBS:
            rg = QRadialGradient(rect.left() + cx * rect.width(), rect.top() + cy * rect.height(), rr * big)
            c1, c2 = QColor(col), QColor(col)
            c1.setAlpha(int(al * (0.6 + 0.4 * strength)))
            c2.setAlpha(0)
            rg.setColorAt(0, c1)
            rg.setColorAt(1, c2)
            p.fillPath(path, QBrush(rg))
    hl = QLinearGradient(rect.topLeft(), QPointF(rect.left(), rect.top() + rect.height() * 0.5))
    hl.setColorAt(0, QColor(255, 255, 255, 38 if DARK else 130))
    hl.setColorAt(1, QColor(255, 255, 255, 0))
    p.fillPath(path, QBrush(hl))
    p.restore()
    if border:
        bg = QLinearGradient(rect.topLeft(), rect.bottomRight())
        bg.setColorAt(0, QColor(255, 255, 255, 120 if DARK else 200))
        bg.setColorAt(0.5, ov(26))
        bg.setColorAt(1, QColor(255, 255, 255, 40 if DARK else 90))
        p.setPen(QPen(QBrush(bg), 1))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPath(path)


def paint_shadow(p, body, radius, spread=16):
    p.setPen(Qt.PenStyle.NoPen)
    for i in range(1, spread + 1):
        a = max(1, int(6 * (1 - i / (spread + 1)) ** 1.6))
        p.setBrush(QColor(0, 0, 0, a))
        p.drawRoundedRect(body.adjusted(-i, -i + 4, i, i + 4), radius + i, radius + i)


def make_icon():
    png = Path(__file__).resolve().parents[1] / "assets" / "nabznet.png"     # generated by tools/make_icon.py
    try:
        if png.exists():
            return QIcon(str(png))
    except Exception:
        pass
    pm = QPixmap(128, 128)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    g = QLinearGradient(0, 0, 128, 128)
    g.setColorAt(0, QColor(TEAL))
    g.setColorAt(1, QColor(VIOLET))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(g))
    p.drawRoundedRect(8, 8, 112, 112, 34, 34)
    icon_at(p, "activity", 64, 64, 74, "#0b0f1a", 2.3)
    p.end()
    return QIcon(pm)
