"""قرص روی صفحه (۱۵ شکل)."""
import ctypes
import time

from PyQt6.QtCore import QPoint, QPointF, QPropertyAnimation, QRectF, QTimer, Qt, pyqtSignal
from PyQt6.QtGui import (
    QBrush, QColor, QCursor, QFont, QFontMetrics, QLinearGradient, QPainter, QPainterPath,
    QPen)
from PyQt6.QtWidgets import QApplication, QWidget

from nabznet.i18n import T
from nabznet.theme import (
    AMBER, MUTED, ROSE, TEAL, TEXT, VIOLET, lat_color, ov, qcolor, taskbar_is_light)
from nabznet.ui.draw import icon_at, paint_glass
from nabznet.ui.widgets import Spark
from nabznet.utils import fmt_rate, short_rate, split_rate


NEW_SHAPES = ("bars", "ring", "dot", "badge", "split", "wave", "gauge", "stack", "led", "text", "micro")


PILL_SHAPES = ("capsule", "compact", "line", "orb") + NEW_SHAPES


def pill_size(style, n, lat):
    """اندازه‌ی قرص برای هر شکل؛ n = تعداد مقدارها (۱ یا ۲)"""
    if style == "capsule":
        return 16 + n * 92 + 8 + lat, 34
    if style == "compact":
        return 100 + (10 if lat else 0), 40
    if style == "line":
        return 14 + n * 88 + lat, 28
    return {"orb": (42, 42), "bars": (168 if n == 1 else 204, 30), "ring": (58, 58) if n == 1 else (68, 68),
            "dot": (100 if n == 1 else 178, 26), "badge": (66, 46) if n == 1 else (80, 50),
            "split": (164 if n == 2 else 98, 30), "wave": (160 if n == 1 else 190, 34),
            "gauge": (80, 52) if n == 1 else (150, 52), "stack": (112, 50 if n == 2 else 30),
            "led": (150 if n == 2 else 94, 28), "text": (168 if n == 2 else 86, 24),
            "micro": ((56 if n == 1 else 100) + lat // 2, 20)}.get(style, (42, 42))


class Pill(QWidget):
    clicked = pyqtSignal()
    menu_requested = pyqtSignal(object)
    moved_by_user = pyqtSignal(int, int)
    cycle_mode = pyqtSignal(int)

    def __init__(self, engine):
        super().__init__(None, Qt.WindowType.FramelessWindowHint |
                         Qt.WindowType.WindowStaysOnTopHint |
                         Qt.WindowType.Tool |
                         Qt.WindowType.NoDropShadowWindowHint)
        self.engine = engine
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover, True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.hover = False
        self.hold = False                 # وقتی پنل باز است قرص فعال می‌ماند
        self.active = True
        self._ct = False
        self._press = None
        self._drag = False
        self._origin = QPoint()
        self._tb_cache = (0.0, False)
        self.last_activity = time.time()
        self._preview_until = 0.0
        self.sd = self.su = 0.0              # سرعت نمایشی (نرم‌شده)
        self._pulse = 0.0
        self._peak_seen = 0.0
        self._anim = QTimer(self)
        self._anim.timeout.connect(self._ease)
        self._fade = QPropertyAnimation(self, b"windowOpacity")
        self._fade.setDuration(170)
        self.apply_cfg()
        self.poll_timer = QTimer(self)
        self.poll_timer.timeout.connect(self.poll)
        self.poll_timer.start(60)

    # ── اندازه بر اساس شکل نمایش ──
    def apply_cfg(self):
        c = self.engine.cfg
        style, n = c["pill_style"], (2 if c["pill_mode"] == "both" else 1)
        if style not in PILL_SHAPES:
            style = c["pill_style"] = "capsule"
        w, h = pill_size(style, n, 14 if c["pill_lat"] else 0)
        k = max(0.5, min(2.5, c.get("pill_scale", 100) / 100.0))
        w, h = int(round(w * k)), int(round(h * k))
        self.setFont(QFont(c["pill_font"]) if c.get("pill_font") else QApplication.font())
        old_right = self.x() + self.width() if self.isVisible() else None
        self.setFixedSize(w, h)
        if old_right is not None:
            self.move(old_right - w, self.y())
        self.last_activity = time.time()
        self.set_active(True, force=True)
        self.update()

    # ── محو شدن و فعال شدن با موس ──
    def idle_value(self):
        return max(0.03, min(1.0, self.engine.cfg.get("idle_opacity", 100) / 100.0))

    def preview_idle(self):
        """هنگام کشیدن لغزنده‌ی «محو شدن»، همان لحظه اثرش روی قرص دیده می‌شود."""
        self._preview_until = time.time() + 1.3
        self._fade.stop()
        self.setWindowOpacity(self.idle_value())

    def set_active(self, on, force=False):
        if on == self.active and not force:
            return
        self.active = on
        idle = self.idle_value()
        target = 1.0 if (on or idle >= 1.0) else idle
        self._fade.stop()
        self._fade.setStartValue(self.windowOpacity())
        self._fade.setEndValue(target)
        self._fade.start()
        self._set_click_through(not on and idle < 1.0)
        self.update()

    def _set_click_through(self, on):
        if on == self._ct:
            return
        self._ct = on
        try:
            hwnd = int(self.winId())
            u = ctypes.windll.user32
            ex = u.GetWindowLongW(hwnd, -20) & 0xFFFFFFFF
            ex = (ex | 0x80020) if on else (ex & ~0x20)
            u.SetWindowLongW(hwnd, -20, ctypes.c_long(ex).value)
        except Exception:
            pass

    def poll(self):
        if not self.isVisible():
            return
        now = time.time()
        if now < self._preview_until:
            return
        if self._preview_until:
            self._preview_until = 0.0
            self.set_active(self.active, force=True)
        inside = self.frameGeometry().contains(QCursor.pos())
        self.hover = inside
        if inside or self._drag or self.hold:
            self.last_activity = now
        delay = self.engine.cfg.get("fade_delay", 30)
        self.set_active(inside or self._drag or self.hold or (now - self.last_activity) < delay)

    # ── کمکی‌های نقاشی ──
    def on_taskbar(self):
        try:
            av = self.screen().availableGeometry()
            cy = self.frameGeometry().center().y()
            return cy > av.bottom() or cy < av.top()
        except Exception:
            return False

    def taskbar_light(self):
        t, v = self._tb_cache
        if time.time() - t > 5:
            v = taskbar_is_light()
            self._tb_cache = (time.time(), v)
        return v

    def _mini_graph(self, p, r):
        data = [d + u for d, u in zip(list(self.engine.hist_down)[-32:], list(self.engine.hist_up)[-32:])]
        vmax = max(max(data), 96 * 1024) * 1.1
        rr = QRectF(r.left() + 4, r.top() + r.height() * 0.38, r.width() - 8, r.height() * 0.58)
        path = Spark._curve(data, rr, vmax)
        fill = QPainterPath(path)
        fill.lineTo(rr.right(), r.bottom())
        fill.lineTo(rr.left(), r.bottom())
        fill.closeSubpath()
        g = QLinearGradient(0, rr.top(), 0, r.bottom())
        g.setColorAt(0, qcolor(TEAL, 62))
        g.setColorAt(1, qcolor(TEAL, 0))
        p.fillPath(fill, QBrush(g))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(qcolor(TEAL, 110), 1.1))
        p.drawPath(path)

    def refresh(self):
        """هر ثانیه از کنترلر: مقدارهای جدید را (نرم یا فوری) روی قرص می‌گذارد"""
        eng = self.engine
        pk = max(eng.data["peak"])
        anim = eng.cfg.get("pill_anim", True)
        if anim and self._peak_seen and pk > self._peak_seen * 1.02:
            self._pulse = 1.0                                 # ضربان هنگام رکورد تازه‌ی سرعت
        self._peak_seen = pk
        if anim:
            if not self._anim.isActive():
                self._anim.start(33)
        else:
            self.sd, self.su = eng.sys_down, eng.sys_up
            self.update()

    def _ease(self):
        eng, moved = self.engine, False
        for attr, tgt in (("sd", eng.sys_down), ("su", eng.sys_up)):
            cur = getattr(self, attr)
            d = tgt - cur
            if abs(d) > max(64.0, abs(tgt) * 0.01):
                setattr(self, attr, cur + d * 0.3)
                moved = True
            elif cur != tgt:
                setattr(self, attr, tgt)
                moved = True
        if self._pulse > 0.02:
            self._pulse *= 0.88
            moved = True
        else:
            self._pulse = 0.0
        if moved:
            self.update()
        else:
            self._anim.stop()

    def paintEvent(self, e):
        c = self.engine.cfg
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        k = max(0.5, min(2.5, c.get("pill_scale", 100) / 100.0))
        if k != 1.0:
            p.scale(k, k)
        w, h = self.width() / k, self.height() / k
        self._paint_inner(p, w, h)
        if self._pulse > 0.02:
            rad = min(h / 2, 14)
            p.setPen(QPen(qcolor(TEAL, int(210 * self._pulse)), 1.2 + 3.0 * self._pulse))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(QRectF(1.5, 1.5, w - 3, h - 3), rad, rad)

    def _paint_inner(self, p, w, h):
        eng, c = self.engine, self.engine.cfg
        r = QRectF(0.5, 0.5, w - 1, h - 1)
        style = c["pill_style"]
        strength = min(1.0, c["opacity"] / 100.0 + (0.08 if self.hover else 0))
        lvl = eng.quota_level
        warn = ROSE if lvl == 2 else AMBER if lvl == 1 else None
        if style in NEW_SHAPES:
            return self._paint_new(p, style, r, w, h, strength, warn)
        radius = {"capsule": h / 2, "compact": 12, "line": h / 2, "orb": h / 2}[style]

        naked = style in ("compact", "line") and self.on_taskbar()
        if naked:
            fg = "#1a1a24" if self.taskbar_light() else "#f4f4fa"
            if self.hover:
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QColor(0, 0, 0, 30) if self.taskbar_light() else QColor(255, 255, 255, 30))
                p.drawRoundedRect(r, 9, 9)
            if warn:
                p.setPen(QPen(qcolor(warn, 170), 1.2))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawRoundedRect(r.adjusted(1, 1, -1, -1), 9, 9)
        else:
            fg = TEXT
            paint_glass(p, r, radius, strength)
            if style == "capsule" and c.get("mini_graph", True) and eng.online:
                p.save()
                path = QPainterPath()
                path.addRoundedRect(r, radius, radius)
                p.setClipPath(path)
                self._mini_graph(p, r)
                p.restore()
            if warn:
                p.setPen(QPen(qcolor(warn, 190), 1.4))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawRoundedRect(r.adjusted(0.5, 0.5, -0.5, -0.5), radius, radius)

        f = QFont(self.font())
        f.setPointSizeF({"capsule": 9.2, "compact": 8.6, "line": 8.8, "orb": 9.0}[style])
        f.setWeight(QFont.Weight.DemiBold)
        p.setFont(f)

        left = 14 if style != "compact" else 10
        if c["pill_lat"] and style != "orb":
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(lat_color(eng)))
            p.drawEllipse(QPointF(left + 1, h / 2), 3.2, 3.2)
            left += 13

        if not eng.online:
            self._paint_offline(p, style, left, w, h)
            return

        mode = c["pill_mode"]
        if mode == "both":
            segs = [(self.sd, TEAL, "arrow-down"), (self.su, VIOLET, "arrow-up")]
        elif mode == "down":
            segs = [(self.sd, TEAL, "arrow-down")]
        elif mode == "up":
            segs = [(self.su, VIOLET, "arrow-up")]
        else:
            segs = [(self.sd + self.su, TEAL, "activity")]

        if style == "orb":
            self._paint_orb(p, segs, fg, w, h)
        elif style == "compact":
            self._paint_compact(p, segs, fg, left, w, h)
        else:
            self._paint_row(p, segs, fg, left, w, h, 92 if style == "capsule" else 88)

    # ── ۱۰ شکل جدید ──
    def _main_val(self):
        mode = self.engine.cfg["pill_mode"]
        if mode == "down":
            return self.sd, TEAL, "arrow-down"
        if mode == "up":
            return self.su, VIOLET, "arrow-up"
        return self.sd + self.su, TEAL, "activity"

    @staticmethod
    def _frac(val):
        import math
        return min(1.0, math.log10(1 + val / 1024.0) / math.log10(1 + 100 * 1024.0))

    def _segs(self):
        mode = self.engine.cfg["pill_mode"]
        if mode == "both":
            return [(self.sd, TEAL, "arrow-down"), (self.su, VIOLET, "arrow-up")]
        return [self._main_val()]

    def _font(self, size, weight=QFont.Weight.DemiBold, family=None):
        f = QFont(family or self.font().family())
        f.setPointSizeF(size)
        f.setWeight(weight)
        return f

    def _paint_new(self, p, style, r, w, h, strength, warn):
        eng, c = self.engine, self.engine.cfg
        radius = {"bars": h / 2, "ring": h / 2, "dot": h / 2, "badge": 14, "split": h / 2, "wave": h / 2,
                  "gauge": 14, "stack": 14, "led": 8, "text": 0, "micro": h / 2}[style]
        if style == "led":
            p.setPen(QPen(QColor(57, 255, 136, 70), 1))
            p.setBrush(QColor("#04080a"))
            p.drawRoundedRect(r, radius, radius)
        elif style != "text":
            paint_glass(p, r, radius, strength)
        if warn and style != "text":
            p.setPen(QPen(qcolor(warn, 190), 1.4))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(r.adjusted(0.5, 0.5, -0.5, -0.5), radius, radius)
        if style == "led":
            fg = "#39ff88"
        elif style == "text":
            fg = ("#1a1a24" if self.taskbar_light() else "#f4f4fa") if self.on_taskbar() else "#ffffff"
        else:
            fg = TEXT
        dotc = QColor(lat_color(eng)) if c["pill_lat"] else QColor(TEAL)
        p.setFont(self._font(9.0))
        if not eng.online:
            if w >= 90:
                icon_at(p, "unplug", 16, h / 2, 14, ROSE, 2.1)
                p.setPen(QColor(ROSE))
                p.drawText(QRectF(28, 0, w - 34, h), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                           T["offline"])
            else:
                icon_at(p, "unplug", w / 2, h / 2, 16, ROSE, 2.1)
            return
        getattr(self, "_p_" + style)(p, r, w, h, fg, dotc)

    def _lat_dot(self, p, x, y, col):
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(col)
        p.drawEllipse(QPointF(x, y), 3.2, 3.2)

    def _hist(self, icon, n):
        eng = self.engine
        if icon == "arrow-down":
            return list(eng.hist_down)[-n:]
        if icon == "arrow-up":
            return list(eng.hist_up)[-n:]
        return [d + u for d, u in zip(list(eng.hist_down)[-n:], list(eng.hist_up)[-n:])]

    def _p_bars(self, p, r, w, h, fg, dotc):
        import math
        c = self.engine.cfg
        segs = self._segs()
        left = 12
        if c["pill_lat"]:
            self._lat_dot(p, left, h / 2, dotc)
            left += 12
        nb = 12 if len(segs) == 1 else 6
        cw = (w - left - 6) / len(segs)
        for si, (val, col, icon) in enumerate(segs):
            x0 = left + si * cw
            data = self._hist(icon, nb)
            vmax = max(max(data), 96 * 1024)
            p.setPen(Qt.PenStyle.NoPen)
            for i, v in enumerate(data):
                fr = math.sqrt(v / vmax)
                bh = max(2.5, fr * (h - 12))
                p.setBrush(qcolor(col, 110 + int(120 * fr)))
                p.drawRoundedRect(QRectF(x0 + i * 5.6, (h - bh) / 2, 3.6, bh), 1.8, 1.8)
            tx = x0 + nb * 5.6 + 4
            p.setPen(QColor(fg))
            p.drawText(QRectF(tx, 0, cw - (tx - x0) - 2, h), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                       fmt_rate(val) if len(segs) == 1 else short_rate(val))

    def _p_ring(self, p, r, w, h, fg, dotc):
        val = self._main_val()[0]
        outer = QRectF(5, 5, w - 10, h - 10)
        inner = outer.adjusted(6.5, 6.5, -6.5, -6.5)
        p.setBrush(Qt.BrushStyle.NoBrush)
        for rect, v, col in ((outer, self.sd, TEAL), (inner, self.su, VIOLET)):
            p.setPen(QPen(ov(30), 3.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawEllipse(rect)
            fr = self._frac(v)
            if fr > 0.01:
                p.setPen(QPen(QColor(col), 3.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                p.drawArc(rect, 90 * 16, int(-fr * 360 * 16))
        if self.engine.cfg["pill_mode"] == "both":
            p.setFont(self._font(6.8, QFont.Weight.Bold))
            for txt, col, dy in ((short_rate(self.sd), TEAL, -10), (short_rate(self.su), VIOLET, 0)):
                p.setPen(QColor(col))
                p.drawText(QRectF(0, h / 2 + dy, w, 11), Qt.AlignmentFlag.AlignCenter, txt)
            return
        s, u = split_rate(val)
        p.setFont(self._font(8.0, QFont.Weight.Bold))
        p.setPen(QColor(fg))
        p.drawText(QRectF(0, h / 2 - 11, w, 12), Qt.AlignmentFlag.AlignCenter, s)
        p.setFont(self._font(5.6, QFont.Weight.Medium))
        p.setPen(QColor(MUTED))
        p.drawText(QRectF(0, h / 2 + 1, w, 9), Qt.AlignmentFlag.AlignCenter, u)

    def _p_dot(self, p, r, w, h, fg, dotc):
        segs = self._segs()
        left = 8
        if len(segs) == 2:
            if self.engine.cfg["pill_lat"]:
                self._lat_dot(p, left + 1, h / 2, dotc)
                left += 9
            cw = (w - left - 4) / 2
            for i, (val, col, icon) in enumerate(segs):
                x = left + i * cw
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(qcolor(col, 60))
                p.drawEllipse(QPointF(x + 8, h / 2), 7, 7)
                p.setBrush(QColor(col))
                p.drawEllipse(QPointF(x + 8, h / 2), 4, 4)
                p.setPen(QColor(fg))
                p.drawText(QRectF(x + 19, 0, cw - 20, h), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                           fmt_rate(val))
            return
        val = segs[0][0]
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(qcolor(dotc, 60))
        p.drawEllipse(QPointF(14, h / 2), 7, 7)
        p.setBrush(dotc)
        p.drawEllipse(QPointF(14, h / 2), 4, 4)
        p.setPen(QColor(fg))
        p.drawText(QRectF(26, 0, w - 32, h), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, fmt_rate(val))

    def _p_badge(self, p, r, w, h, fg, dotc):
        segs = self._segs()
        if self.engine.cfg["pill_lat"]:
            self._lat_dot(p, w - 10, 10, dotc)
        if len(segs) == 2:
            p.setFont(self._font(9.2, QFont.Weight.Bold))
            for (val, col, icon), cy in zip(segs, (h * 0.31, h * 0.72)):
                icon_at(p, icon, 13, cy, 10, col, 2.5)
                p.setPen(QColor(fg))
                p.drawText(QRectF(24, cy - 9, w - 30, 18), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                           short_rate(val))
            return
        val, col, icon = segs[0]
        icon_at(p, icon, 12, 12, 11, col, 2.4)
        s, u = split_rate(val)
        p.setFont(self._font(11.5, QFont.Weight.Bold))
        p.setPen(QColor(fg))
        p.drawText(QRectF(0, 12, w, 20), Qt.AlignmentFlag.AlignCenter, s)
        p.setFont(self._font(6.4, QFont.Weight.Medium))
        p.setPen(QColor(MUTED))
        p.drawText(QRectF(0, 31, w, 12), Qt.AlignmentFlag.AlignCenter, u)

    def _p_split(self, p, r, w, h, fg, dotc):
        segs = self._segs()
        path = QPainterPath()
        path.addRoundedRect(r, h / 2, h / 2)
        p.save()
        p.setClipPath(path)
        cw = w / len(segs)
        for i, (val, col, icon) in enumerate(segs):
            cell = QRectF(i * cw, 0, cw, h)
            p.fillRect(cell, qcolor(col, 42))
            active = val >= 1024
            icon_at(p, icon, cell.left() + 17, h / 2, 13, col, 2.3, 1.0 if active else 0.45)
            tc = QColor(fg)
            if not active:
                tc.setAlpha(150)
            p.setPen(tc)
            p.drawText(QRectF(cell.left() + 27, 0, cw - 30, h), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                       fmt_rate(val))
        p.restore()
        if len(segs) == 2:
            p.setPen(QPen(ov(40), 1))
            p.drawLine(QPointF(w / 2, 6), QPointF(w / 2, h - 6))

    def _p_wave(self, p, r, w, h, fg, dotc):
        c = self.engine.cfg
        segs = self._segs()
        path = QPainterPath()
        path.addRoundedRect(r, h / 2, h / 2)
        p.save()
        p.setClipPath(path)
        rr = QRectF(w * 0.5, 5, w * 0.5 - 8, h - 9)
        series = [(self._hist(icon, 40), col) for _, col, icon in segs]
        vmax = max([max(s) for s, _ in series] + [96 * 1024]) * 1.1
        for data, col in series:
            line = Spark._curve(data, rr, vmax)
            fill = QPainterPath(line)
            fill.lineTo(rr.right(), h)
            fill.lineTo(rr.left(), h)
            fill.closeSubpath()
            g = QLinearGradient(0, rr.top(), 0, h)
            g.setColorAt(0, qcolor(col, 95))
            g.setColorAt(1, qcolor(col, 6))
            p.fillPath(fill, QBrush(g))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(qcolor(col, 225), 1.4))
            p.drawPath(line)
        p.restore()
        left = 14
        if c["pill_lat"]:
            self._lat_dot(p, left, h / 2, dotc)
            left += 12
        if len(segs) == 2:
            p.setFont(self._font(7.6, QFont.Weight.Bold))
            for (val, col, icon), cy in zip(segs, (h * 0.3, h * 0.72)):
                icon_at(p, icon, left + 4, cy, 8, col, 2.6)
                p.setPen(QColor(fg))
                p.drawText(QRectF(left + 11, cy - 7, w * 0.5 - left - 8, 14),
                           Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, short_rate(val))
            return
        p.setPen(QColor(fg))
        p.drawText(QRectF(left, 0, w * 0.5 - left, h), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                   fmt_rate(segs[0][0]))

    def _p_gauge(self, p, r, w, h, fg, dotc):
        import math
        segs = self._segs()
        cw = w / len(segs)
        for i, (val, col, icon) in enumerate(segs):
            cx = cw * i + cw / 2
            rad = min(cw / 2 - 8, h - 23)
            cy = h - 19
            rect = QRectF(cx - rad, cy - rad, rad * 2, rad * 2)
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(ov(30), 4.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawArc(rect, 0, 180 * 16)
            fr = self._frac(val)
            if fr > 0.01:
                p.setPen(QPen(QColor(col), 4.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                p.drawArc(rect, 180 * 16, int(-fr * 180 * 16))
            th = math.pi * (1 - fr)
            p.setPen(QPen(QColor(fg), 1.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(QPointF(cx, cy), QPointF(cx + (rad - 6) * math.cos(th), cy - (rad - 6) * math.sin(th)))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(fg))
            p.drawEllipse(QPointF(cx, cy), 2.2, 2.2)
            p.setFont(self._font(7.4, QFont.Weight.Bold))
            p.setPen(QColor(fg))
            p.drawText(QRectF(cw * i, h - 13, cw, 12), Qt.AlignmentFlag.AlignCenter,
                       fmt_rate(val) if len(segs) == 1 else short_rate(val))
        if self.engine.cfg["pill_lat"]:
            self._lat_dot(p, w - 9, 9, dotc)

    def _p_stack(self, p, r, w, h, fg, dotc):
        segs = self._segs()
        left = 12
        if self.engine.cfg["pill_lat"]:
            self._lat_dot(p, left, h / 2, dotc)
            left += 12
        ys = [h / 2 - 2] if len(segs) == 1 else [h * 0.27, h * 0.73 - 2]
        p.setFont(self._font(8.4))
        for (val, col, icon), cy in zip(segs, ys):
            active = val >= 1024
            icon_at(p, icon, left + 5, cy, 11, col, 2.4, 1.0 if active else 0.45)
            tc = QColor(fg)
            if not active:
                tc.setAlpha(150)
            p.setPen(tc)
            p.drawText(QRectF(left + 14, cy - 8, w - left - 18, 16), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                       fmt_rate(val))
            bar = QRectF(left, cy + 8, w - left - 10, 2.6)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(ov(28))
            p.drawRoundedRect(bar, 1.3, 1.3)
            fw = bar.width() * self._frac(val)
            if fw > 0.5:
                p.setBrush(QColor(col))
                p.drawRoundedRect(QRectF(bar.left(), bar.top(), fw, bar.height()), 1.3, 1.3)

    def _p_micro(self, p, r, w, h, fg, dotc):
        segs = self._segs()
        left = 8
        if self.engine.cfg["pill_lat"]:
            self._lat_dot(p, left, h / 2, dotc)
            left += 7
        p.setFont(self._font(7.4, QFont.Weight.Bold))
        cw = (w - left - 4) / len(segs)
        for i, (val, col, icon) in enumerate(segs):
            x = left + i * cw
            icon_at(p, icon, x + 4, h / 2, 7, col, 2.8)
            p.setPen(QColor(fg))
            p.drawText(QRectF(x + 9, 0, cw - 9, h), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                       short_rate(val))

    def _p_led(self, p, r, w, h, fg, dotc):
        segs = self._segs()
        p.setFont(self._font(9.6, QFont.Weight.Bold, "Consolas"))
        cw = (w - 8) / len(segs)
        for i, (val, col, icon) in enumerate(segs):
            c0 = QColor("#39ff88") if col == TEAL else QColor("#22e5ff")
            x = 8 + i * cw
            icon_at(p, icon, x + 5, h / 2, 10, c0, 2.6)
            txt = fmt_rate(val)
            for dx, a in ((0.0, 255), (-0.7, 55), (0.7, 55)):
                cc = QColor(c0)
                cc.setAlpha(a)
                p.setPen(cc)
                p.drawText(QRectF(x + 13 + dx, 0, cw - 14, h), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, txt)

    def _p_text(self, p, r, w, h, fg, dotc):
        segs = self._segs()
        font = self._font(9.4, QFont.Weight.Bold)
        fm = QFontMetrics(font)
        base = h / 2 + (fm.ascent() - fm.descent()) / 2
        outline = QColor(0, 0, 0, 190) if QColor(fg).lightness() > 128 else QColor(255, 255, 255, 200)
        cw = w / len(segs)
        for i, (val, col, icon) in enumerate(segs):
            x = 4 + i * cw
            icon_at(p, icon, x + 6, h / 2, 12, col, 2.6)
            path = QPainterPath()
            path.addText(QPointF(x + 16, base), font, fmt_rate(val))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(outline, 2.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            p.drawPath(path)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(fg))
            p.drawPath(path)

    def _paint_offline(self, p, style, left, w, h):
        if style == "orb":
            icon_at(p, "unplug", w / 2, h / 2, 18, ROSE, 2.0)
            return
        icon_at(p, "unplug", left + 7, h / 2, 14, ROSE, 2.1)
        p.setPen(QColor(ROSE))
        p.drawText(QRectF(left + 18, 0, w - left - 22, h), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                   T["offline"])

    def _paint_row(self, p, segs, fg, left, w, h, step):
        for i, (val, col, icon) in enumerate(segs):
            x0 = left + i * step
            active = val >= 1024
            icon_at(p, icon, x0 + 2, h / 2, 13, col, 2.2, 1.0 if active else 0.45)
            tc = QColor(fg)
            if not active:
                tc.setAlpha(150)
            p.setPen(tc)
            p.drawText(QRectF(x0 + 11, 0, step - 13, h),
                       Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, fmt_rate(val))

    def _paint_compact(self, p, segs, fg, left, w, h):
        rows_y = [h / 2] if len(segs) == 1 else [h / 2 - 9.5, h / 2 + 9.5]
        for (val, col, icon), cy in zip(segs, rows_y):
            active = val >= 1024
            icon_at(p, icon, left + 5, cy, 11, col, 2.4, 1.0 if active else 0.45)
            tc = QColor(fg)
            if not active:
                tc.setAlpha(150)
            p.setPen(tc)
            p.drawText(QRectF(left + 14, cy - 9, w - left - 16, 18),
                       Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, fmt_rate(val))

    def _paint_orb(self, p, segs, fg, w, h):
        import math
        val, col, icon = segs[0]
        frac = min(1.0, math.log10(1 + val / 1024.0) / math.log10(1 + 100 * 1024.0))
        rr = QRectF(4.5, 4.5, w - 9, h - 9)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(ov(34), 3.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawEllipse(rr)
        if frac > 0.01:
            p.setPen(QPen(QColor(col), 3.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawArc(rr, 90 * 16, int(-frac * 360 * 16))
        s, u = split_rate(val)
        f = QFont(self.font())
        f.setPointSizeF(9.4)
        f.setWeight(QFont.Weight.Bold)
        p.setFont(f)
        p.setPen(QColor(fg))
        p.drawText(QRectF(0, 8, w, 16), Qt.AlignmentFlag.AlignCenter, s)
        f.setPointSizeF(5.8)
        f.setWeight(QFont.Weight.Medium)
        p.setFont(f)
        p.setPen(QColor(MUTED))
        p.drawText(QRectF(0, 23, w, 10), Qt.AlignmentFlag.AlignCenter, u)

    # ── ماوس ──
    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self._press = e.globalPosition().toPoint()
            self._origin = self.pos()
            self._drag = False

    def mouseMoveEvent(self, e):
        if self._press is None or not (e.buttons() & Qt.MouseButton.LeftButton):
            return
        delta = e.globalPosition().toPoint() - self._press
        if self._drag or delta.manhattanLength() > 5:
            self._drag = True
            self.move(self._origin + delta)

    def mouseReleaseEvent(self, e):
        if e.button() != Qt.MouseButton.LeftButton or self._press is None:
            return
        if self._drag:
            self.moved_by_user.emit(self.x(), self.y())
        else:
            self.clicked.emit()
        self._press = None
        self._drag = False

    def wheelEvent(self, e):
        self.cycle_mode.emit(1 if e.angleDelta().y() < 0 else -1)

    def contextMenuEvent(self, e):
        self.menu_requested.emit(e.globalPos())
