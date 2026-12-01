"""ویجت‌های سفارشی: نمودارها، لغزنده، کلیدها، دکمه‌ها."""
import time

from PyQt6.QtCore import QEvent, QPointF, QRectF, QSize, QTimer, Qt, pyqtSignal
from PyQt6.QtGui import (
    QBrush, QColor, QFont, QFontMetrics, QLinearGradient, QPainter, QPainterPath, QPen)
from PyQt6.QtWidgets import (
    QAbstractItemView, QFrame, QHBoxLayout, QLabel, QLineEdit, QListWidget, QMenu,
    QScrollArea, QSizePolicy, QToolTip, QVBoxLayout, QWidget)

from nabznet.config import WD_FULL, WD_ORDER, WD_SHORT
from nabznet.i18n import LANG, T
from nabznet.theme import AMBER, DARK, MUTED, ROSE, STYLES, TEAL, TEXT, VIOLET, ov, qcolor, tq
from nabznet.ui.draw import icon_at, is_rtl, svg_icon
from nabznet.utils import fmt_bytes, fmt_rate, rtl


class StatLine(QWidget):
    """یک خط شامل آیکون SVG و متن: segments = [(icon|None, color, text), ...]"""

    def __init__(self, size=9.5, bold=True, align="left"):
        super().__init__()
        self.segs, self.size, self.bold, self.align = [], size, bold, align
        self.setFixedHeight(int(size * 2.15))
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def set_segments(self, segs):
        if segs != self.segs:
            self.segs = segs
            self.update()

    def _font(self):
        f = QFont(self.font())
        f.setPointSizeF(self.size)
        if self.bold:
            f.setWeight(QFont.Weight.DemiBold)
        return f

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        f = self._font()
        p.setFont(f)
        fm = QFontMetrics(f)
        isz = fm.height() * 0.78
        gap = 7
        rtl = is_rtl(self)
        segs = list(self.segs)[::-1] if rtl else list(self.segs)
        align = {"left": "right", "right": "left", "center": "center"}[self.align] if rtl else self.align
        widths = []
        for icon, col, text in segs:
            widths.append((isz + 2 if icon else 0) + fm.horizontalAdvance(text))
        total = sum(widths) + gap * max(0, len(widths) - 1)
        x = {"left": 0, "right": self.width() - total, "center": (self.width() - total) / 2}[align]
        cy = self.height() / 2
        for (icon, col, text), w in zip(segs, widths):
            if icon:
                icon_at(p, icon, x + isz / 2, cy, isz, col, 2.1)
                x += isz + 2
            p.setPen(QColor(col))
            tw = fm.horizontalAdvance(text)
            p.drawText(QRectF(x, 0, tw + 2, self.height()),
                       Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, text)
            x += tw + gap


class Spark(QWidget):
    def __init__(self, height=66):
        super().__init__()
        self.setFixedHeight(height)
        self.series = []
        self.floor = 64 * 1024

    def set_series(self, series, floor):
        self.series, self.floor = series, floor
        self.update()

    @staticmethod
    def _curve(data, r, vmax):
        n = len(data)
        step = r.width() / (n - 1)
        pts = [QPointF(r.left() + i * step, r.bottom() - min(v / vmax, 1.0) * r.height())
               for i, v in enumerate(data)]
        path = QPainterPath(pts[0])
        for i in range(1, n):
            a, b = pts[i - 1], pts[i]
            cx = (a.x() + b.x()) / 2
            path.cubicTo(QPointF(cx, a.y()), QPointF(cx, b.y()), b)
        return path

    def paintEvent(self, e):
        if not self.series:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(2, 6, self.width() - 4, self.height() - 10)
        vmax = max(max(max(s[0]) for s in self.series), self.floor) * 1.15
        p.setPen(QPen(ov(16), 1, Qt.PenStyle.DashLine))
        for fr in (0.0, 0.5, 1.0):
            y = r.bottom() - fr * r.height()
            p.drawLine(QPointF(r.left(), y), QPointF(r.right(), y))
        for data, col in self.series:
            path = self._curve(list(data), r, vmax)
            fill = QPainterPath(path)
            fill.lineTo(r.right(), r.bottom())
            fill.lineTo(r.left(), r.bottom())
            fill.closeSubpath()
            g = QLinearGradient(0, r.top(), 0, r.bottom())
            g.setColorAt(0, qcolor(col, 95))
            g.setColorAt(1, qcolor(col, 0))
            p.fillPath(fill, QBrush(g))
            p.setBrush(Qt.BrushStyle.NoBrush)
            glow = QPen(qcolor(col, 50), 4.5)
            glow.setCapStyle(Qt.PenCapStyle.RoundCap)
            p.setPen(glow)
            p.drawPath(path)
            p.setPen(QPen(QColor(col), 1.8))
            p.drawPath(path)


class BarChart(QWidget):
    def __init__(self, height=140):
        super().__init__()
        self.setFixedHeight(height)
        self.setMouseTracking(True)
        self.items = []
        self.every = 1
        self.hot = -1

    def set_items(self, items, every=1):
        self.items, self.every = items, max(1, every)
        self.update()

    def _geom(self):
        left, top, bottom = 4, 16, 18
        n = max(len(self.items), 1)
        return left, top, bottom, (self.width() - left * 2) / n

    def _idx(self, x):
        left, _, _, bw = self._geom()
        i = int((x - left) / bw) if bw else -1
        return i if 0 <= i < len(self.items) else -1

    def mouseMoveEvent(self, e):
        i = self._idx(e.position().x())
        if i != self.hot:
            self.hot = i
            self.update()
        if i >= 0:
            it = self.items[i]
            QToolTip.showText(e.globalPosition().toPoint(),
                              f"{it[3]}\n↓ {fmt_bytes(it[1])}   ↑ {fmt_bytes(it[2])}", self)

    def leaveEvent(self, e):
        self.hot = -1
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        left, top, bottom, bw = self._geom()
        ch = self.height() - top - bottom
        base_y = top + ch
        vmax = max([d + u for _, d, u, _ in self.items] + [1])
        f = QFont(self.font())
        f.setPointSizeF(7.5)
        p.setFont(f)
        p.setPen(QColor(MUTED))
        p.drawText(QRectF(left, 0, 120, 14), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                   fmt_bytes(vmax))
        p.setPen(QPen(ov(18), 1, Qt.PenStyle.DashLine))
        p.drawLine(QPointF(left, top), QPointF(self.width() - left, top))
        p.setPen(QPen(ov(30), 1))
        p.drawLine(QPointF(left, base_y), QPointF(self.width() - left, base_y))
        for i, (lab, d, u, _) in enumerate(self.items):
            x = left + i * bw + bw * 0.16
            w = bw * 0.68
            hu, hd = ch * u / vmax, ch * d / vmax
            dim = 255 if self.hot in (-1, i) else 110
            p.setPen(Qt.PenStyle.NoPen)
            if hu > 0.5:
                g = QLinearGradient(0, base_y - hu, 0, base_y)
                g.setColorAt(0, qcolor(VIOLET, dim))
                g.setColorAt(1, qcolor(VIOLET, dim * 0.6))
                p.setBrush(QBrush(g))
                p.drawRoundedRect(QRectF(x, base_y - hu, w, hu), 2.5, 2.5)
            if hd > 0.5:
                g = QLinearGradient(0, base_y - hu - hd, 0, base_y - hu)
                g.setColorAt(0, qcolor(TEAL, dim))
                g.setColorAt(1, qcolor(TEAL, dim * 0.65))
                p.setBrush(QBrush(g))
                p.drawRoundedRect(QRectF(x, base_y - hu - hd, w, hd), 2.5, 2.5)
            if i % self.every == 0:
                p.setPen(QColor(MUTED))
                p.drawText(QRectF(x - bw * 0.5, base_y + 2, w + bw, 14), Qt.AlignmentFlag.AlignCenter, lab)


class ShareBars(QWidget):
    def __init__(self, rows=5):
        super().__init__()
        self.rows = rows
        self.row_h = 26
        self.items = []
        self.setFixedHeight(rows * self.row_h)

    def set_items(self, items):
        self.items = items[:self.rows]
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        f = QFont(self.font())
        f.setPointSizeF(9)
        p.setFont(f)
        fm = QFontMetrics(f)
        vmax = max([v for _, v, _, _ in self.items] + [1])
        w = self.width()
        rtl = is_rtl(self)
        L, R = Qt.AlignmentFlag.AlignLeft, Qt.AlignmentFlag.AlignRight
        V = Qt.AlignmentFlag.AlignVCenter
        for i, (name, v, text, col) in enumerate(self.items):
            y = i * self.row_h
            p.setPen(QColor(TEXT))
            nr = QRectF(w - 128, y, 128, self.row_h) if rtl else QRectF(0, y, 128, self.row_h)
            p.drawText(nr, V | (R if rtl else L), fm.elidedText(name, Qt.TextElideMode.ElideRight, 124))
            bwid = w - 134 - 74
            bx = 74 if rtl else 134
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(ov(16))
            p.drawRoundedRect(QRectF(bx, y + 9, bwid, 8), 4, 4)
            if v > 0:
                fw = max(6, bwid * v / vmax)
                fx = bx + bwid - fw if rtl else bx
                g = QLinearGradient(fx, 0, fx + fw, 0)
                g.setColorAt(0, qcolor(col, 235 if rtl else 140))
                g.setColorAt(1, qcolor(col, 140 if rtl else 235))
                p.setBrush(QBrush(g))
                p.drawRoundedRect(QRectF(fx, y + 9, fw, 8), 4, 4)
            p.setPen(QColor(MUTED))
            vr = QRectF(0, y, 70, self.row_h) if rtl else QRectF(w - 70, y, 70, self.row_h)
            p.drawText(vr, V | (L if rtl else R), text)


class ProgressBar(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedHeight(8)
        self.frac = 0.0

    def set_frac(self, f):
        self.frac = max(0.0, f)
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(0, 0, self.width(), self.height())
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(ov(18))
        p.drawRoundedRect(r, 4, 4)
        col = ROSE if self.frac >= 1 else AMBER if self.frac >= 0.8 else TEAL
        w = max(8.0, r.width() * min(self.frac, 1.0))
        g = QLinearGradient(0, 0, r.width(), 0)
        g.setColorAt(0, qcolor(col, 150))
        g.setColorAt(1, QColor(col))
        p.setBrush(QBrush(g))
        p.drawRoundedRect(QRectF(0, 0, w, r.height()), 4, 4)


class Toggle(QWidget):
    clicked = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setFixedSize(40, 22)
        self.on = True
        self.busy = False
        self.locked = False
        self.invert_color = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        if self.busy or self.locked:
            p.setOpacity(0.4)
        col = QColor(TEAL if self.on else (ROSE if self.invert_color else MUTED))
        p.setBrush(qcolor(col, 70))
        p.setPen(QPen(col, 1.2))
        p.drawRoundedRect(QRectF(0.6, 0.6, 38.8, 20.8), 10.4, 10.4)
        x = 20.5 if self.on else 3.5
        p.setBrush(col)
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(QRectF(x, 3.5, 15, 15))

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton and not self.busy and not self.locked:
            self.clicked.emit()


class Seg(QWidget):
    changed = pyqtSignal(object)

    def __init__(self, options, value, seg_w=62, tips=None):
        super().__init__()
        self.options, self.value = options, value
        self.tips = tips or {}                      # راهنمای هر گزینه: {مقدار: متن}
        self.setFixedSize(seg_w * len(options), 28)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def _index_at(self, x):
        n = len(self.options)
        i = max(0, min(n - 1, int(x / (self.width() / n))))
        return n - 1 - i if is_rtl(self) else i

    def event(self, ev):
        if ev.type() == QEvent.Type.ToolTip and self.tips:
            tip = self.tips.get(self.options[self._index_at(ev.pos().x())][0])
            if tip:
                QToolTip.showText(ev.globalPos(), tip, self)
                return True
        return super().event(ev)

    def set_value(self, v):
        self.value = v
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        p.setPen(QPen(ov(26), 1))
        p.setBrush(ov(12))
        p.drawRoundedRect(r, 9, 9)
        n = len(self.options)
        sw = r.width() / n
        f = QFont(self.font())
        f.setPointSizeF(8.6)
        p.setFont(f)
        rtl = is_rtl(self)
        for i, (val, label) in enumerate(self.options):
            vi = n - 1 - i if rtl else i
            sr = QRectF(r.left() + vi * sw + 2, r.top() + 2, sw - 4, r.height() - 4)
            sel = val == self.value
            if sel:
                p.setPen(QPen(qcolor(TEAL, 150), 1))
                p.setBrush(qcolor(TEAL, 48))
                p.drawRoundedRect(sr, 7, 7)
            p.setPen(QColor(TEXT if sel else MUTED))
            p.drawText(sr, Qt.AlignmentFlag.AlignCenter, label)

    def mouseReleaseEvent(self, e):
        if e.button() != Qt.MouseButton.LeftButton:
            return
        n = len(self.options)
        i = max(0, min(n - 1, int(e.position().x() / (self.width() / n))))
        if is_rtl(self):
            i = n - 1 - i
        v = self.options[i][0]
        if v != self.value:
            self.value = v
            self.update()
            self.changed.emit(v)


class Slider(QWidget):
    """لغزنده‌ی خطی و مدرن: changed هنگام کشیدن (آنی)، done هنگام رها کردن."""
    changed = pyqtSignal(int)
    done = pyqtSignal()

    def __init__(self, value, lo=0, hi=100, width=210, suffix="%", hi_text=None):
        super().__init__()
        self.lo, self.hi, self.suffix, self.hi_text = lo, hi, suffix, hi_text
        self.value = max(lo, min(hi, int(value)))
        self.hover = self.drag = False
        self.setFixedSize(width, 30)
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def _track(self):
        return QRectF(10, self.height() / 2 - 3, self.width() - 10 - 52, 6)

    def _frac(self):
        return (self.value - self.lo) / float(max(1, self.hi - self.lo))

    def _set_from_x(self, x):
        t = self._track()
        f = (x - t.left()) / max(1.0, t.width())
        if is_rtl(self):
            f = 1.0 - f
        v = self.lo + int(round(max(0.0, min(1.0, f)) * (self.hi - self.lo)))
        if v != self.value:
            self.value = v
            self.update()
            self.changed.emit(v)

    def set_value(self, v):
        self.value = max(self.lo, min(self.hi, int(v)))
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        t, rtl = self._track(), is_rtl(self)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(ov(26))
        p.drawRoundedRect(t, 3, 3)
        f = self._frac()
        fw = t.width() * f
        fill = QRectF(t.right() - fw, t.top(), fw, t.height()) if rtl else QRectF(t.left(), t.top(), fw, t.height())
        if fw > 0.5:
            g = QLinearGradient(t.topLeft(), t.topRight())
            g.setColorAt(0, QColor(TEAL))
            g.setColorAt(1, QColor(VIOLET))
            if rtl:
                g = QLinearGradient(t.topRight(), t.topLeft())
                g.setColorAt(0, QColor(TEAL))
                g.setColorAt(1, QColor(VIOLET))
            p.setBrush(QBrush(g))
            p.drawRoundedRect(fill, 3, 3)
        kx = (t.right() - fw) if rtl else (t.left() + fw)
        ky = self.height() / 2
        rad = 8.5 if (self.hover or self.drag) else 7.5
        p.setBrush(QColor(0, 0, 0, 40))
        p.drawEllipse(QPointF(kx, ky + 1.5), rad, rad)
        p.setBrush(QColor("#ffffff" if DARK else "#fdfdff"))
        p.setPen(QPen(qcolor(TEAL, 230), 2.0))
        p.drawEllipse(QPointF(kx, ky), rad - 1, rad - 1)
        txt = self.hi_text if (self.hi_text and self.value >= self.hi) else f"{self.value}{self.suffix}"
        fnt = QFont(self.font())
        fnt.setPointSizeF(8.8)
        fnt.setWeight(QFont.Weight.DemiBold)
        p.setFont(fnt)
        p.setPen(QColor(TEXT))
        side = QRectF(self.width() - 50, 0, 50, self.height())
        p.drawText(side, Qt.AlignmentFlag.AlignCenter, txt)

    def enterEvent(self, e):
        self.hover = True
        self.update()

    def leaveEvent(self, e):
        self.hover = False
        self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.drag = True
            self._set_from_x(e.position().x())

    def mouseMoveEvent(self, e):
        if self.drag:
            self._set_from_x(e.position().x())

    def mouseReleaseEvent(self, e):
        if self.drag:
            self.drag = False
            self.update()
            self.done.emit()

    def wheelEvent(self, e):
        d = 1 if e.angleDelta().y() > 0 else -1
        v = max(self.lo, min(self.hi, self.value + d))
        if v != self.value:
            self.value = v
            self.update()
            self.changed.emit(v)
            self.done.emit()
        e.accept()


class NumStepper(QWidget):
    """گام‌شمار دقیق: با نگه داشتن دکمه سریع‌تر می‌شود، با چرخ ماوس یک‌به‌یک و با دوبل‌کلیک عدد تایپ می‌شود."""
    changed = pyqtSignal(int)

    def __init__(self, value, lo, hi, fmt, width=150, steps=(1, 5, 10), wrap=False):
        super().__init__()
        self.lo, self.hi, self.fmt, self.steps, self.wrap = lo, hi, fmt, steps, wrap
        self.value = max(lo, min(hi, int(value)))
        self.setFixedSize(width, 28)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._dir = 0
        self._n = 0
        self._rep = QTimer(self)
        self._rep.timeout.connect(self._tick)
        self._emit = QTimer(self)
        self._emit.setSingleShot(True)
        self._emit.setInterval(300)
        self._emit.timeout.connect(lambda: self.changed.emit(self.value))
        self._edit = None

    def _bump(self, d, step):
        v = self.value + d * step
        if self.wrap:
            v = (v - self.lo) % (self.hi - self.lo + 1) + self.lo
        else:
            v = max(self.lo, min(self.hi, v))
        if v != self.value:
            self.value = v
            self.update()
            self._emit.start()

    def _tick(self):
        self._n += 1
        self._rep.setInterval(70)
        st = self.steps[0] if self._n < 10 else self.steps[1] if self._n < 28 else self.steps[2]
        self._bump(self._dir, st)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        p.setPen(QPen(ov(26), 1))
        p.setBrush(ov(12))
        p.drawRoundedRect(r, 9, 9)
        pen = QPen(QColor(TEXT), 1.8)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(pen)
        cy = self.height() / 2
        lx, rx = (self.width() - 16, 16) if is_rtl(self) else (16, self.width() - 16)
        p.drawLine(QPointF(lx - 4, cy), QPointF(lx + 4, cy))
        p.drawLine(QPointF(rx - 4, cy), QPointF(rx + 4, cy))
        p.drawLine(QPointF(rx, cy - 4), QPointF(rx, cy + 4))
        f = QFont(self.font())
        f.setPointSizeF(9)
        f.setWeight(QFont.Weight.DemiBold)
        p.setFont(f)
        p.drawText(QRectF(30, 0, self.width() - 60, self.height()), Qt.AlignmentFlag.AlignCenter, self.fmt(self.value))

    def _side(self, x):
        left = x < 34
        right = x > self.width() - 34
        if is_rtl(self):
            left, right = right, left
        return -1 if left else (1 if right else 0)

    def mousePressEvent(self, e):
        if e.button() != Qt.MouseButton.LeftButton:
            return
        d = self._side(e.position().x())
        if d:
            self._dir, self._n = d, 0
            self._bump(d, self.steps[0])
            self._rep.start(380)

    def mouseReleaseEvent(self, e):
        self._rep.stop()
        self._dir = 0
        if self._emit.isActive():
            self._emit.stop()
            self.changed.emit(self.value)

    def wheelEvent(self, e):
        self._bump(1 if e.angleDelta().y() > 0 else -1, self.steps[0])
        e.accept()

    def mouseDoubleClickEvent(self, e):
        if self._side(e.position().x()) == 0 and self._edit is None:
            ed = QLineEdit(self)
            ed.setStyleSheet(tq(EDIT_QSS))
            ed.setAlignment(Qt.AlignmentFlag.AlignCenter)
            ed.setGeometry(30, 2, self.width() - 60, self.height() - 4)
            ed.setText(self.fmt(self.value) if self.wrap else str(self.value))
            ed.selectAll()
            ed.returnPressed.connect(self._commit)
            ed.editingFinished.connect(self._commit)
            ed.show()
            ed.setFocus()
            self._edit = ed

    def _commit(self):
        ed, self._edit = self._edit, None
        if ed is None:
            return
        txt = ed.text().strip().replace("٫", ".")
        ed.hide()
        ed.deleteLater()
        try:
            if ":" in txt:
                h, m = txt.split(":")[:2]
                v = int(h) * 60 + int(m)
            else:
                v = int(float(txt))
        except Exception:
            return
        v = max(self.lo, min(self.hi, v))
        if v != self.value:
            self.value = v
            self.update()
            self.changed.emit(v)


class ChoiceGrid(QWidget):
    """انتخاب از بین چندین گزینه در چند ردیف (مثل Seg ولی چندسطری)."""
    changed = pyqtSignal(object)

    def __init__(self, options, value, cols=4, cell_w=98, cell_h=28, tips=None):
        super().__init__()
        self.options, self.value, self.cols, self.cw, self.ch = options, value, cols, cell_w, cell_h
        self.tips = tips or {}
        rows = (len(options) + cols - 1) // cols
        self._hint = QSize(cols * cell_w, rows * cell_h)
        self.setMinimumWidth(cols * 56)                           # عرض انعطاف‌پذیر؛ هیچ‌وقت صفحه را عریض‌تر از پنل نمی‌کند
        self.setFixedHeight(rows * cell_h)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def sizeHint(self):
        return self._hint

    def _cell(self, i):
        r, c = divmod(i, self.cols)
        if is_rtl(self):
            c = self.cols - 1 - c
        cw = self.width() / float(self.cols)
        return QRectF(c * cw + 2, r * self.ch + 2, cw - 4, self.ch - 4)

    def _idx(self, pt):
        for i in range(len(self.options)):
            if self._cell(i).contains(QPointF(pt)):
                return i
        return -1

    def event(self, ev):
        if ev.type() == QEvent.Type.ToolTip and self.tips:
            i = self._idx(ev.pos())
            tip = self.tips.get(self.options[i][0]) if i >= 0 else None
            if tip:
                QToolTip.showText(ev.globalPos(), tip, self)
                return True
        return super().event(ev)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        f = QFont(self.font())
        f.setPointSizeF(8.6)
        p.setFont(f)
        for i, (val, label) in enumerate(self.options):
            r = self._cell(i)
            sel = val == self.value
            p.setPen(QPen(qcolor(TEAL, 150) if sel else ov(26), 1))
            p.setBrush(qcolor(TEAL, 48) if sel else ov(10))
            p.drawRoundedRect(r, 8, 8)
            p.setPen(QColor(TEXT if sel else MUTED))
            p.drawText(r, Qt.AlignmentFlag.AlignCenter, label)

    def mouseReleaseEvent(self, e):
        if e.button() != Qt.MouseButton.LeftButton:
            return
        i = self._idx(e.position().toPoint())
        if i >= 0 and self.options[i][0] != self.value:
            self.value = self.options[i][0]
            self.update()
            self.changed.emit(self.value)


class QrWidget(QWidget):
    def __init__(self, matrix, side=280):
        super().__init__()
        self.m = matrix
        self.setFixedSize(side, side)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#ffffff"))
        p.drawRoundedRect(QRectF(self.rect()), 14, 14)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        n = len(self.m)
        s = max(1, int(min(self.width(), self.height()) // (n + 6)))
        ox, oy = (self.width() - n * s) // 2, (self.height() - n * s) // 2
        p.setBrush(QColor("#000000"))
        for y, row in enumerate(self.m):
            for x, v in enumerate(row):
                if v:
                    p.drawRect(ox + x * s, oy + y * s, s, s)


class Swatches(QWidget):
    """انتخاب سبک شیشه‌ای با دایره‌های گرادیانی"""
    changed = pyqtSignal(object)

    def __init__(self, value):
        super().__init__()
        self.value = value
        self.keys = list(STYLES)
        self.setMouseTracking(True)
        self.setFixedSize(len(self.keys) * 28, 28)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        for i, k in enumerate(self.keys):
            a, b = STYLES[k][0], STYLES[k][1]
            bg = STYLES[k][2 if DARK else 3][0]
            vi = len(self.keys) - 1 - i if is_rtl(self) else i
            cx, cy = 13 + vi * 28, 14
            g = QLinearGradient(cx - 9, cy - 9, cx + 9, cy + 9)
            g.setColorAt(0, QColor(a))
            g.setColorAt(1, QColor(b))
            p.setPen(QPen(QColor(bg), 2))
            p.setBrush(QBrush(g))
            p.drawEllipse(QPointF(cx, cy), 8, 8)
            if k == self.value:
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.setPen(QPen(QColor(TEXT), 1.5))
                p.drawEllipse(QPointF(cx, cy), 11.5, 11.5)

    def _idx(self, x):
        i = max(0, min(len(self.keys) - 1, int(x // 28)))
        return len(self.keys) - 1 - i if is_rtl(self) else i

    def mouseMoveEvent(self, e):
        QToolTip.showText(e.globalPosition().toPoint(), T["st_" + self.keys[self._idx(e.position().x())]], self)

    def mouseReleaseEvent(self, e):
        k = self.keys[self._idx(e.position().x())]
        if k != self.value:
            self.value = k
            self.update()
            self.changed.emit(k)


class Stepper(QWidget):
    changed = pyqtSignal(object)

    def __init__(self, values, value, fmt, width=134):
        super().__init__()
        self.values, self.fmt = values, fmt
        self.i = values.index(value) if value in values else 0
        self.setFixedSize(width, 28)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    @property
    def value(self):
        return self.values[self.i]

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        p.setPen(QPen(ov(26), 1))
        p.setBrush(ov(12))
        p.drawRoundedRect(r, 9, 9)
        pen = QPen(QColor(TEXT), 1.8)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(pen)
        cy = self.height() / 2
        p.drawLine(QPointF(12, cy), QPointF(20, cy))
        p.drawLine(QPointF(self.width() - 20, cy), QPointF(self.width() - 12, cy))
        p.drawLine(QPointF(self.width() - 16, cy - 4), QPointF(self.width() - 16, cy + 4))
        f = QFont(self.font())
        f.setPointSizeF(9)
        f.setWeight(QFont.Weight.DemiBold)
        p.setFont(f)
        p.drawText(QRectF(28, 0, self.width() - 56, self.height()), Qt.AlignmentFlag.AlignCenter,
                   self.fmt(self.value))

    def mouseReleaseEvent(self, e):
        x = e.position().x()
        n = self.i
        if x < 38:
            n = max(0, self.i - 1)
        elif x > self.width() - 38:
            n = min(len(self.values) - 1, self.i + 1)
        if n != self.i:
            self.i = n
            self.update()
            self.changed.emit(self.value)


class FlatButton(QWidget):
    clicked = pyqtSignal()

    def __init__(self, text, danger=False, width=None, icon=None):
        super().__init__()
        self.text, self.danger, self.hover, self.icon = text, danger, False, icon
        self.setFixedHeight(32)
        if width:
            self.setFixedWidth(width)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover, True)

    def set_text(self, t):
        self.text = t
        self.update()

    def enterEvent(self, e):
        self.hover = True
        self.update()

    def leaveEvent(self, e):
        self.hover = False
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        col = ROSE if self.danger else TEAL
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        g = QLinearGradient(r.topLeft(), r.bottomRight())
        g.setColorAt(0, qcolor(col, 70 if self.hover else 40))
        g.setColorAt(1, qcolor(col, 36 if self.hover else 16))
        p.setPen(QPen(qcolor(col, 130), 1))
        p.setBrush(QBrush(g))
        p.drawRoundedRect(r, 11, 11)
        f = QFont(self.font())
        f.setPointSizeF(9)
        f.setWeight(QFont.Weight.DemiBold)
        p.setFont(f)
        fm = QFontMetrics(f)
        tw = fm.horizontalAdvance(self.text)
        iw = 18 if self.icon else 0
        x = r.center().x() - (tw + iw) / 2
        if self.icon:
            icon_at(p, self.icon, x + 7, r.center().y(), 14, col, 2.0)
        p.setPen(QColor(col))
        p.drawText(QRectF(x + iw, 0, tw + 4, self.height()), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                   self.text)

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton and self.rect().contains(e.position().toPoint()):
            self.clicked.emit()


class IconButton(QWidget):
    clicked = pyqtSignal()

    def __init__(self, kind):
        super().__init__()
        self.kind, self.active, self.hover = kind, False, False
        self.setFixedSize(30, 30)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover, True)

    def enterEvent(self, e):
        self.hover = True
        self.update()

    def leaveEvent(self, e):
        self.hover = False
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        if self.hover or self.active:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(qcolor(TEAL, 40) if self.active else ov(20))
            p.drawRoundedRect(QRectF(self.rect()), 9, 9)
        icon_at(p, self.kind, 15, 15, 16, TEAL if self.active else MUTED, 2.0)

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()


class TabBar(QWidget):
    changed = pyqtSignal(int)
    ICONS = ["activity", "layout-grid", "network", "history", "gauge", "shield-check", "sliders"]
    KEYS = ["tab_overview", "tab_apps", "tab_conn", "tab_hist", "tab_tools", "tab_rules", "tab_set"]

    def __init__(self):
        super().__init__()
        self.cur = 0
        self.setFixedHeight(58)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_current(self, i):
        self.cur = i
        self.update()

    def event(self, ev):
        if ev.type() == QEvent.Type.ToolTip:
            n = len(self.ICONS)
            i = max(0, min(n - 1, int(ev.pos().x() / (self.width() / n))))
            if is_rtl(self):
                i = n - 1 - i
            QToolTip.showText(ev.globalPos(), T["tip_" + self.KEYS[i]], self)
            return True
        return super().event(ev)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        n = len(self.ICONS)
        w = self.width() / n
        f = QFont(self.font())
        f.setPointSizeF(7.1)
        p.setFont(f)
        p.setPen(QPen(ov(22), 1))
        p.setBrush(ov(10))
        p.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), 18, 18)
        rtl = is_rtl(self)
        for i, ic in enumerate(self.ICONS):
            vi = n - 1 - i if rtl else i
            r = QRectF(vi * w + 4, 4, w - 8, self.height() - 8)
            sel = i == self.cur
            if sel:
                g = QLinearGradient(r.topLeft(), r.bottomRight())
                g.setColorAt(0, qcolor(TEAL, 58))
                g.setColorAt(1, qcolor(VIOLET, 38))
                p.setPen(QPen(qcolor(TEAL, 90), 1))
                p.setBrush(QBrush(g))
                p.drawRoundedRect(r, 14, 14)
            icon_at(p, ic, r.center().x(), r.top() + 17, 19, TEAL if sel else MUTED, 1.9)
            p.setPen(QColor(TEXT if sel else MUTED))
            p.drawText(QRectF(r.left(), r.top() + 28, r.width(), 16), Qt.AlignmentFlag.AlignCenter, T[self.KEYS[i]])

    def mouseReleaseEvent(self, e):
        if e.button() != Qt.MouseButton.LeftButton:
            return
        n = len(self.ICONS)
        i = max(0, min(n - 1, int(e.position().x() / (self.width() / n))))
        if is_rtl(self):
            i = n - 1 - i
        if i != self.cur:
            self.cur = i
            self.update()
            self.changed.emit(i)


class AppRow(QWidget):
    toggled = pyqtSignal(str)
    menu_req = pyqtSignal(str, object)

    def __init__(self, key, name, path, icon, protected):
        super().__init__()
        self.key = key
        self.hover = False
        self.protected = protected
        self._full_name = name
        self.setFixedHeight(58)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover, True)

        h = QHBoxLayout(self)
        h.setContentsMargins(12, 6, 12, 6)
        h.setSpacing(12)
        ico = QLabel()
        ico.setFixedSize(32, 32)
        pm = icon.pixmap(32, 32)
        if not pm.isNull():
            ico.setPixmap(pm)
        h.addWidget(ico)

        mid = QVBoxLayout()
        mid.setSpacing(0)
        mid.setContentsMargins(0, 0, 0, 0)
        self.name = QLabel(name)
        self.name.setStyleSheet(f"color:{TEXT};font-size:10pt;font-weight:600;")
        self.name.setToolTip(path or name)
        self.rate = StatLine(8.6, False)
        self.name.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        mid.addWidget(self.name)
        mid.addWidget(self.rate)
        h.addLayout(mid, 1)

        right = QVBoxLayout()
        right.setSpacing(0)
        right.setContentsMargins(0, 0, 0, 0)
        self.total = QLabel()
        self.total.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.total.setStyleSheet(f"color:{TEXT};font-size:9.5pt;font-weight:600;")
        self.total.setFixedWidth(70)
        sub = QLabel("\u200e" + T["today"])
        sub.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        sub.setStyleSheet(f"color:{MUTED};font-size:8pt;")
        right.addWidget(self.total)
        right.addWidget(sub)
        h.addLayout(right)

        self.toggle = Toggle()
        self.toggle.invert_color = True
        self.toggle.locked = protected
        self.toggle.clicked.connect(lambda: self.toggled.emit(self.key))
        h.addWidget(self.toggle)

    def resizeEvent(self, e):
        fm = QFontMetrics(self.name.font())
        self.name.setText(fm.elidedText(self._full_name, Qt.TextElideMode.ElideRight,
                                        max(60, self.name.width())))
        super().resizeEvent(e)

    def enterEvent(self, e):
        self.hover = True
        self.update()

    def leaveEvent(self, e):
        self.hover = False
        self.update()

    def contextMenuEvent(self, e):
        self.menu_req.emit(self.key, e.globalPos())

    def paintEvent(self, e):
        if self.hover:
            p = QPainter(self)
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.setPen(QPen(ov(14), 1))
            p.setBrush(ov(14))
            p.drawRoundedRect(QRectF(self.rect()).adjusted(2, 1, -2, -1), 13, 13)

    def set_state(self, rd, ru, d_total, u_total, blocked, busy, until=0):
        if blocked:
            extra = ""
            if until:
                extra = f" {T['until']} {time.strftime('%H:%M', time.localtime(until))}"
            self.rate.set_segments([("ban", ROSE, rtl(T["blocked"] + extra))])
        elif rd + ru < 512:
            self.rate.set_segments([(None, MUTED, T["idle"])])
        else:
            self.rate.set_segments([("arrow-down", TEAL, fmt_rate(rd)), ("arrow-up", VIOLET, fmt_rate(ru))])
        self.total.setText(fmt_bytes(d_total + u_total))
        self.total.setToolTip(f"↓ {fmt_bytes(d_total)}    ↑ {fmt_bytes(u_total)}")
        self.toggle.on = not blocked
        self.toggle.busy = busy
        self.toggle.setToolTip(T["protected"] if self.protected
                               else (T["unblock_tip"] if blocked else T["block_tip"]))
        self.toggle.update()


class HeatMap(QWidget):
    """نقشه‌ی حرارتی ۷×۲۴: روز هفته × ساعت"""

    def __init__(self):
        super().__init__()
        self.m = [[0.0] * 24 for _ in range(7)]
        self.setFixedHeight(7 * 17 + 22)
        self.setMouseTracking(True)

    def set_matrix(self, m):
        self.m = m
        self.update()

    def _layout(self):
        rtl = is_rtl(self)
        lab = 22
        x0 = 0 if rtl else lab
        cw = (self.width() - lab) / 24.0
        return rtl, lab, x0, cw

    def paintEvent(self, e):
        import math
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        rtl, lab, x0, cw = self._layout()
        vmax = max(max(r) for r in self.m) or 1.0
        f = QFont(self.font())
        f.setPointSizeF(7.5)
        p.setFont(f)
        order = WD_ORDER[LANG]
        for ri, wd in enumerate(order):
            y = ri * 17
            p.setPen(QColor(MUTED))
            lr = QRectF(self.width() - lab, y, lab, 15) if rtl else QRectF(0, y, lab, 15)
            p.drawText(lr, Qt.AlignmentFlag.AlignCenter, WD_SHORT[LANG][wd])
            for h in range(24):
                v = self.m[wd][h]
                fr = math.sqrt(v / vmax) if vmax else 0
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(qcolor(TEAL, 22 + int(fr * 215)) if v > 0 else ov(10))
                p.drawRoundedRect(QRectF(x0 + h * cw + 1, y + 1, cw - 2, 14), 3, 3)
        p.setPen(QColor(MUTED))
        for h in (0, 6, 12, 18, 23):
            p.drawText(QRectF(x0 + h * cw - 8, 7 * 17 + 2, cw + 16, 14), Qt.AlignmentFlag.AlignCenter, str(h))

    def mouseMoveEvent(self, e):
        rtl, lab, x0, cw = self._layout()
        h = int((e.position().x() - x0) / cw)
        ri = int(e.position().y() // 17)
        if 0 <= h < 24 and 0 <= ri < 7:
            wd = WD_ORDER[LANG][ri]
            QToolTip.showText(e.globalPosition().toPoint(),
                              f"{WD_FULL[LANG][wd]}  {h:02d}:00\n{T['h_avg_hour']} {fmt_bytes(self.m[wd][h])}", self)


MENU_QSS = """
QMenu{background:@solid@;color:@text@;border:1px solid rgba(255,255,255,40);border-radius:12px;padding:6px;}
QMenu::item{padding:7px 14px 7px 12px;border-radius:7px;margin:1px 0;}
QMenu::item:selected{background:rgba(255,255,255,26);}
QMenu::separator{height:1px;background:rgba(255,255,255,30);margin:5px 8px;}
QMenu::indicator{width:14px;height:14px;}
"""


EDIT_QSS = """
QLineEdit{background:rgba(255,255,255,14);border:1px solid rgba(255,255,255,26);border-radius:10px;
  padding:6px 10px;color:@text@;font-size:9.5pt;}
QLineEdit:focus{border:1px solid rgba(255,255,255,80);}
"""


SCROLL_QSS = """
QScrollArea{background:transparent;border:none;}
QScrollArea>QWidget>QWidget{background:transparent;}
QScrollBar:vertical{background:transparent;width:6px;margin:2px 0;}
QScrollBar::handle:vertical{background:rgba(255,255,255,50);border-radius:3px;min-height:30px;}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{height:0;}
QScrollBar::add-page:vertical,QScrollBar::sub-page:vertical{background:transparent;}
"""


def tooltip_qss():
    return tq("QToolTip{background:@solid@;color:@text@;border:1px solid rgba(255,255,255,40);"
              "padding:5px 8px;border-radius:7px;}")


def add_act(menu, icon, text, cb):
    a = menu.addAction(svg_icon(icon, TEXT, 16), text)
    a.triggered.connect(lambda *_: cb())
    return a


def make_menu():
    m = QMenu()
    m.setStyleSheet(tq(MENU_QSS))
    m.setWindowFlags(m.windowFlags() | Qt.WindowType.FramelessWindowHint |
                     Qt.WindowType.NoDropShadowWindowHint)
    m.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
    if LANG == "fa":
        m.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    return m


def mklabel(text="", size=9, color=None, weight=400, align=None, rich=False):
    lb = QLabel(("\u200f" if LANG == "fa" else "") + text if text else text)
    lb.setStyleSheet(f"color:{color or MUTED};font-size:{size}pt;font-weight:{weight};")
    lb.setAlignment(align or (Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter))
    if rich:
        lb.setTextFormat(Qt.TextFormat.RichText)
    return lb


def scroll_wrap(inner):
    sc = QScrollArea()
    sc.setWidgetResizable(True)
    sc.setFrameShape(QFrame.Shape.NoFrame)
    sc.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    sc.setStyleSheet(tq(SCROLL_QSS))
    sc.setWidget(inner)
    return sc


class SvgIcon(QWidget):
    def __init__(self, name, size=14, color=None, sw=2.0):
        super().__init__()
        self.name, self.size, self.color, self.sw = name, size, color, sw
        self.setFixedSize(size + 2, size + 2)

    def paintEvent(self, e):
        p = QPainter(self)
        icon_at(p, self.name, self.width() / 2, self.height() / 2, self.size, self.color or TEXT, self.sw)


class Logo(QWidget):
    """لوگوی برنامه: مربع گرادیانی با آیکون فعالیت"""

    def __init__(self, size=26):
        super().__init__()
        self.setFixedSize(size, size)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect())
        g = QLinearGradient(r.topLeft(), r.bottomRight())
        g.setColorAt(0, QColor(TEAL))
        g.setColorAt(1, QColor(VIOLET))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(g))
        p.drawRoundedRect(r, r.width() * 0.3, r.width() * 0.3)
        icon_at(p, "activity", r.center().x(), r.center().y(), r.width() * 0.62, "#0b0f1a", 2.4)


class Chip(QWidget):
    """کارت کوچک آمار"""

    def __init__(self, title):
        super().__init__()
        v = QVBoxLayout(self)
        v.setContentsMargins(12, 8, 12, 8)
        v.setSpacing(1)
        self.t = mklabel(title, 8, MUTED)
        self.v = mklabel("", 10.5, TEXT, 600, rich=True)
        self.s = StatLine(10.2, True)
        self.s.hide()
        v.addWidget(self.t)
        v.addWidget(self.v)
        v.addWidget(self.s)

    def set_value(self, html):
        self.s.hide()
        self.v.show()
        self.v.setText(html)

    def set_segments(self, segs):
        self.v.hide()
        self.s.show()
        self.s.set_segments(segs)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        g = QLinearGradient(QPointF(0, 0), QPointF(0, self.height()))
        g.setColorAt(0, ov(20))
        g.setColorAt(1, ov(8))
        p.setPen(QPen(ov(22), 1))
        p.setBrush(QBrush(g))
        p.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), 14, 14)


LIST_QSS = """
QListWidget{background:rgba(255,255,255,8);border:1px solid rgba(255,255,255,22);border-radius:10px;
  color:@text@;font-size:8.8pt;outline:none;padding:2px;}
QListWidget::item{padding:5px 8px;border-radius:6px;}
QListWidget::item:selected{background:rgba(255,255,255,34);color:@text@;}
"""


def make_list(height):
    lw = QListWidget()
    lw.setFixedHeight(height)
    lw.setStyleSheet(tq(LIST_QSS + SCROLL_QSS))
    lw.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
    lw.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    lw.setTextElideMode(Qt.TextElideMode.ElideRight)
    lw.setWordWrap(True)
    return lw


def make_edit(placeholder):
    ed = QLineEdit()
    ed.setPlaceholderText(placeholder)
    ed.setStyleSheet(tq(EDIT_QSS))
    ed.setClearButtonEnabled(True)
    if LANG == "fa":
        ed.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    return ed


class Card(QWidget):
    def __init__(self):
        super().__init__()
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(14, 12, 14, 12)
        self.lay.setSpacing(8)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        g = QLinearGradient(QPointF(0, 0), QPointF(0, self.height()))
        g.setColorAt(0, ov(16))
        g.setColorAt(1, ov(7))
        p.setPen(QPen(ov(20), 1))
        p.setBrush(QBrush(g))
        p.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), 16, 16)


def card_title(text, icon):
    w = QWidget()
    h = QHBoxLayout(w)
    h.setContentsMargins(0, 0, 0, 0)
    h.setSpacing(6)
    h.addWidget(SvgIcon(icon, 15, TEAL, 2.0))
    h.addWidget(mklabel(text, 10.5, TEXT, 700))
    h.addStretch(1)
    return w, h


def chips_rows(items, cb, per_row=4, width=84):
    """ردیف دکمه‌های کوچک: items = [(متن, مقدار)]"""
    box = QWidget()
    v = QVBoxLayout(box)
    v.setContentsMargins(0, 0, 0, 0)
    v.setSpacing(5)
    for i in range(0, len(items), per_row):
        h = QHBoxLayout()
        h.setSpacing(5)
        for text, val in items[i:i + per_row]:
            b = FlatButton(text, width=width)
            b.setFixedHeight(26)
            b.clicked.connect(lambda v_=val: cb(v_))
            h.addWidget(b)
        h.addStretch(1)
        v.addLayout(h)
    return box
