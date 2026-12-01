"""پنجره‌های شناور: کارت برنامه‌ی جدید، ویجت بزرگ، نمایش روی بازی، نقشه."""
import os
import threading

from PyQt6.QtCore import QFileInfo, QPointF, QRectF, QTimer, Qt, pyqtSignal
from PyQt6.QtGui import (
    QBrush, QColor, QFont, QFontMetrics, QLinearGradient, QPainter, QPainterPath, QPen)
from PyQt6.QtWidgets import (
    QApplication, QHBoxLayout, QLabel, QMenu, QSizeGrip, QToolTip, QVBoxLayout, QWidget)

from nabznet.geodata import world_cells
from nabznet.i18n import T
from nabznet.system import foreground_fullscreen, run_quiet
from nabznet.theme import (
    AMBER, MUTED, ROSE, SOLID_STYLES, STYLE, TEAL, TEXT, VIOLET, lat_color, ov, qcolor)
from nabznet.ui.draw import icon_at, paint_glass
from nabznet.ui.widgets import FlatButton, Spark, mklabel, tooltip_qss
from nabznet.utils import fmt_bytes, fmt_rate, short_rate


def file_publisher(path):
    """نام شرکت سازنده‌ی فایل اجرایی (از اطلاعات نسخه) — کند است؛ فقط در ترد جدا صدا زده شود."""
    if os.name != "nt" or not path:
        return ""
    try:
        q = path.replace("'", "''")
        code, out = run_quiet(["powershell", "-NoProfile", "-NonInteractive", "-Command",
                               f"(Get-Item -LiteralPath '{q}').VersionInfo.CompanyName"], timeout=8)
        lines = [x.strip() for x in out.splitlines() if x.strip()]
        return lines[0][:60] if code == 0 and lines else ""
    except Exception:
        return ""


class NewAppCard(QWidget):
    """کارت پرسش وقتی برنامه‌ی تازه‌ای می‌خواهد برای اولین بار به اینترنت وصل شود."""
    decided = pyqtSignal(str, str)           # key, action: allow | once | block1h | block
    pub_ready = pyqtSignal(str)

    def __init__(self, info, timeout, default, provider):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint |
                         Qt.WindowType.Tool | Qt.WindowType.NoDropShadowWindowHint)
        self.key, self.info, self._left, self._default, self._done = info["key"], info, int(timeout), default, False
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setFixedWidth(404)
        v = QVBoxLayout(self)
        v.setContentsMargins(20, 16, 20, 14)
        v.setSpacing(6)
        head = QHBoxLayout()
        head.setSpacing(10)
        ic = QLabel()
        ic.setFixedSize(34, 34)
        try:
            if info.get("path"):
                ic.setPixmap(provider.icon(QFileInfo(info["path"])).pixmap(32, 32))
        except Exception:
            pass
        head.addWidget(ic)
        col = QVBoxLayout()
        col.setSpacing(0)
        col.addWidget(mklabel(T["na_title"], 8.8, MUTED))
        col.addWidget(mklabel(info.get("name", ""), 12.5, TEXT, 700))
        head.addLayout(col, 1)
        v.addLayout(head)
        pl = mklabel("", 8.2, MUTED)
        pl.setText("\u200e" + QFontMetrics(pl.font()).elidedText(info.get("path") or "", Qt.TextElideMode.ElideMiddle, 360))
        pl.setToolTip(info.get("path") or "")
        v.addWidget(pl)
        self.dest = mklabel("", 8.8, TEXT, rich=True)
        self.dest.setWordWrap(True)
        col_ = ROSE if info.get("unusual") else TEXT
        self.dest.setText(f"<span style='color:{MUTED}'>{T['na_dest']}:</span> "
                          f"<span style='color:{col_}'>\u200e{info.get('dest', '—')}</span>")
        v.addWidget(self.dest)
        self.pub = mklabel("", 8.6, MUTED)
        v.addWidget(self.pub)
        if info.get("unusual"):
            w = mklabel(T["na_unusual"], 8.8, ROSE)
            w.setWordWrap(True)
            v.addWidget(w)
        r1, r2 = QHBoxLayout(), QHBoxLayout()
        for row, items in ((r1, (("allow", "na_allow", "check", False), ("once", "na_once", "clock", False))),
                           (r2, (("block1h", "na_block1h", "ban", True), ("block", "na_block", "ban", True)))):
            for act, tk, icon, danger in items:
                b = FlatButton(T[tk], danger=danger, icon=icon)
                b.setToolTip(T["tip_" + tk])
                b.clicked.connect(lambda a=act: self._decide(a))
                row.addWidget(b)
        v.addLayout(r1)
        v.addLayout(r2)
        self.count = mklabel("", 8.4, MUTED)
        v.addWidget(self.count)
        self.pub_ready.connect(lambda s: self.pub.setText(f"{T['na_pub']}: {s}" if s else ""))
        threading.Thread(target=lambda: self.pub_ready.emit(file_publisher(info.get("path"))), daemon=True).start()
        self._t = QTimer(self)
        self._t.timeout.connect(self._tick)
        if self._left > 0:
            self._tick_text()
            self._t.start(1000)
        self.adjustSize()

    def _tick_text(self):
        self.count.setText(T["na_auto"].format(s=self._left, act=T["na_" + ("allow" if self._default == "allow" else "block")]))

    def _tick(self):
        self._left -= 1
        if self._left <= 0:
            self._decide(self._default)
        else:
            self._tick_text()

    def _decide(self, act):
        if self._done:
            return
        self._done = True
        self._t.stop()
        self.decided.emit(self.key, act)
        self.close()

    def popup(self):
        scr = QApplication.primaryScreen().availableGeometry()
        self.adjustSize()
        self.move(scr.right() - self.width() - 16, scr.bottom() - self.height() - 16)
        self.show()
        self.raise_()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(0.5, 0.5, self.width() - 1, self.height() - 1)
        paint_glass(p, r, 20, 1.0 if STYLE in SOLID_STYLES else 0.95)
        if self.info.get("unusual"):
            p.setPen(QPen(qcolor(ROSE, 200), 2))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(r.adjusted(1, 1, -1, -1), 20, 20)


class MapWidget(QWidget):
    """نقشه‌ی جهان (نقطه‌چین خشکی)؛ مقصدهای امروز با اندازه‌ی متناسب با حجم ترافیک."""

    def __init__(self, engine):
        super().__init__()
        self.engine = engine
        self.cells = world_cells()
        self.marks = []            # (nx, ny, bytes, label)
        self.setMinimumHeight(200)
        self.setMouseTracking(True)

    def set_marks(self, marks):
        self.marks = marks
        self.update()

    def _frame(self):
        w, h = self.width(), self.height()
        mw = w
        mh = w / 2.0
        if mh > h:
            mh, mw = h, h * 2.0
        return QRectF((w - mw) / 2, (h - mh) / 2, mw, mh)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        fr = self._frame()
        s = fr.width() / 180.0
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(ov(34))
        rad = s * 0.42
        for cx, cy in self.cells:
            if cy > 80:                                   # قطب جنوب را حذف می‌کنیم
                continue
            p.drawEllipse(QPointF(fr.left() + (cx + 0.5) * s, fr.top() + (cy + 0.5) * s), rad, rad)
        if not self.marks:
            return
        mx = max(m[2] for m in self.marks) or 1
        for nx, ny, b, _ in sorted(self.marks, key=lambda m: m[2]):
            x, y = fr.left() + nx * fr.width(), fr.top() + ny * fr.height()
            r = 3.0 + 8.0 * (b / mx) ** 0.5
            p.setBrush(qcolor(TEAL, 46))
            p.drawEllipse(QPointF(x, y), r * 1.9, r * 1.9)
            p.setBrush(qcolor(TEAL, 120))
            p.drawEllipse(QPointF(x, y), r, r)
            p.setBrush(QColor(TEXT))
            p.drawEllipse(QPointF(x, y), 1.8, 1.8)

    def mouseMoveEvent(self, e):
        fr = self._frame()
        best, bd = None, 18.0
        for nx, ny, b, lbl in self.marks:
            x, y = fr.left() + nx * fr.width(), fr.top() + ny * fr.height()
            d = ((x - e.position().x()) ** 2 + (y - e.position().y()) ** 2) ** 0.5
            if d < bd:
                best, bd = lbl, d
        if best:
            QToolTip.showText(e.globalPosition().toPoint(), best, self)
        else:
            QToolTip.hideText()


class BigWidget(QWidget):
    """ویجت بزرگ دسکتاپ: نمودار زنده، عددها، سهمیه و پرمصرف‌ترین برنامه‌ها؛ جابه‌جایی با کشیدن، تغییر اندازه از گوشه."""
    closed = pyqtSignal()

    def __init__(self, engine):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint |
                         Qt.WindowType.Tool | Qt.WindowType.NoDropShadowWindowHint)
        self.engine = engine
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setMinimumSize(300, 230)
        g = engine.cfg.get("big_geom") or []
        if len(g) == 4:
            self.setGeometry(*[int(x) for x in g])
        else:
            self.resize(400, 320)
            self.move(60, 60)
        self.grip = QSizeGrip(self)
        self._drag = None
        self._save_t = QTimer(self)
        self._save_t.setSingleShot(True)
        self._save_t.timeout.connect(self._save_geom)
        self.setToolTip(T["tip_big"])

    def _save_geom(self):
        g = self.geometry()
        self.engine.cfg["big_geom"] = [g.x(), g.y(), g.width(), g.height()]
        self.engine.save()

    def resizeEvent(self, e):
        self.grip.move(self.width() - 20, self.height() - 20)
        self._save_t.start(500)

    def moveEvent(self, e):
        self._save_t.start(500)

    def contextMenuEvent(self, e):
        m = QMenu(self)
        m.setStyleSheet(tooltip_qss())
        act = m.addAction(T["big_close"])
        if m.exec(e.globalPos()) is act:
            self.closed.emit()

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self._drag = e.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, e):
        if self._drag is not None:
            self.move(e.globalPosition().toPoint() - self._drag)

    def mouseReleaseEvent(self, e):
        self._drag = None

    def paintEvent(self, e):
        eng, c = self.engine, self.engine.cfg
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        w, h = self.width(), self.height()
        r = QRectF(0.5, 0.5, w - 1, h - 1)
        paint_glass(p, r, 22, 1.0 if STYLE in SOLID_STYLES else max(0.6, c.get("panel_alpha", 78) / 100.0))
        pad = 16
        f = QFont(self.font())
        # سرتیتر + پینگ
        f.setPointSizeF(9.5)
        f.setWeight(QFont.Weight.Bold)
        p.setFont(f)
        p.setPen(QColor(TEXT))
        p.drawText(QRectF(pad, 10, 120, 22), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, "NabzNet")
        f.setPointSizeF(8.6)
        p.setFont(f)
        p.setPen(QColor(lat_color(eng)))
        ping = f"{eng.latency:.0f} ms" if (eng.online and eng.latency) else ("OFFLINE" if not eng.online else "")
        p.drawText(QRectF(w - 120 - pad, 10, 120, 22), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, ping)
        # عددهای بزرگ
        half = (w - pad * 2) / 2
        for i, (val, col, icon, lbl) in enumerate(((eng.sys_down, TEAL, "arrow-down", T["down"]),
                                                   (eng.sys_up, VIOLET, "arrow-up", T["up"]))):
            x = pad + i * half
            icon_at(p, icon, x + 8, 50, 14, col, 2.4)
            f.setPointSizeF(8.4)
            f.setWeight(QFont.Weight.Medium)
            p.setFont(f)
            p.setPen(QColor(MUTED))
            p.drawText(QRectF(x + 20, 38, half - 24, 16), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, lbl)
            f.setPointSizeF(17)
            f.setWeight(QFont.Weight.Bold)
            p.setFont(f)
            p.setPen(QColor(col))
            p.drawText(QRectF(x, 52, half - 4, 30), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, fmt_rate(val))
        # نمودار زنده
        quota = eng.quota_info()
        top = sorted(eng.rates.items(), key=lambda kv: -(kv[1][0] + kv[1][1]))[:4]
        tail_h = 18 + 18 * len(quota) + (22 + 18 * len(top) if h > 330 else 0)
        ch = QRectF(pad, 92, w - pad * 2, max(60, h - 92 - 44 - tail_h))
        p.setPen(QPen(ov(18), 1))
        for gy in range(1, 4):
            p.drawLine(QPointF(ch.left(), ch.top() + ch.height() * gy / 4), QPointF(ch.right(), ch.top() + ch.height() * gy / 4))
        dd, uu = list(eng.hist_down)[-120:], list(eng.hist_up)[-120:]
        vmax = max(max(dd), max(uu), 96 * 1024) * 1.1
        for data, col in ((dd, TEAL), (uu, VIOLET)):
            line = Spark._curve(data, ch, vmax)
            fill = QPainterPath(line)
            fill.lineTo(ch.right(), ch.bottom())
            fill.lineTo(ch.left(), ch.bottom())
            fill.closeSubpath()
            g = QLinearGradient(0, ch.top(), 0, ch.bottom())
            g.setColorAt(0, qcolor(col, 80))
            g.setColorAt(1, qcolor(col, 4))
            p.fillPath(fill, QBrush(g))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(qcolor(col, 230), 1.6))
            p.drawPath(line)
        f.setPointSizeF(7.4)
        f.setWeight(QFont.Weight.Medium)
        p.setFont(f)
        p.setPen(QColor(MUTED))
        p.drawText(QRectF(ch.left() + 4, ch.top(), 120, 14), Qt.AlignmentFlag.AlignLeft, fmt_rate(vmax / 1.1))
        # امروز / رکورد
        y = ch.bottom() + 8
        f.setPointSizeF(8.4)
        p.setFont(f)
        sd = eng.data["sys"]
        pk = eng.data["peak"]
        p.setPen(QColor(TEXT))
        p.drawText(QRectF(pad, y, w - pad * 2, 16), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                   f"\u200e{T['today']}:  \u2193 {fmt_bytes(sd[0])}   \u2191 {fmt_bytes(sd[1])}")
        p.setPen(QColor(MUTED))
        p.drawText(QRectF(pad, y + 16, w - pad * 2, 16), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                   f"\u200e{T['peak_down']} {fmt_rate(pk[0])}   {T['peak_up']} {fmt_rate(pk[1])}")
        y += 36
        # سهمیه‌ها
        for key, used, limit in quota:
            if y + 18 > h - 8:
                break
            fr = min(1.0, used / float(limit))
            p.setPen(QColor(MUTED))
            p.drawText(QRectF(pad, y, 110, 14), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, T[key])
            bar = QRectF(pad + 112, y + 4, w - pad * 2 - 112 - 90, 6)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(ov(26))
            p.drawRoundedRect(bar, 3, 3)
            p.setBrush(QColor(ROSE if fr >= 1 else AMBER if fr >= 0.8 else TEAL))
            p.drawRoundedRect(QRectF(bar.left(), bar.top(), bar.width() * fr, bar.height()), 3, 3)
            p.setPen(QColor(TEXT))
            p.drawText(QRectF(w - pad - 86, y, 86, 14), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                       f"{fmt_bytes(used)}")
            y += 18
        # پرمصرف‌ها
        if h > 330 and top:
            y += 6
            p.setPen(QColor(MUTED))
            p.drawText(QRectF(pad, y, w, 14), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, T["apps"])
            y += 18
            for key, (rd, ru) in top:
                if y + 16 > h - 22:
                    break
                nm = eng.data["apps"].get(key, {}).get("n", key)
                p.setPen(QColor(TEXT))
                p.drawText(QRectF(pad, y, w - pad * 2 - 90, 16), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                           QFontMetrics(f).elidedText(nm, Qt.TextElideMode.ElideRight, int(w - pad * 2 - 96)))
                p.setPen(QColor(TEAL))
                p.drawText(QRectF(w - pad - 86, y, 86, 16), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                           fmt_rate(rd + ru))
                y += 18


class GameOverlay(QWidget):
    """نمایش کوچک سرعت و پینگ روی بازی (پنجره‌ی شفاف، بدون دریافت کلیک). روی بازی‌های حالت Borderless/Windowed کار می‌کند."""

    def __init__(self, engine):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint |
                         Qt.WindowType.Tool | Qt.WindowType.NoDropShadowWindowHint |
                         Qt.WindowType.WindowTransparentForInput)
        self.engine = engine
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.t = QTimer(self)
        self.t.timeout.connect(self.check)
        self.t.start(1000)

    def _place(self):
        c = self.engine.cfg
        k = max(0.6, min(2.5, c.get("ov_scale", 100) / 100.0))
        w, h = int(230 * k), int(30 * k)
        self.setFixedSize(w, h)
        scr = QApplication.primaryScreen().geometry()
        corner = c.get("ov_corner", "tr")
        x = scr.left() + 14 if corner.endswith("l") else scr.right() - w - 14
        y = scr.top() + 14 if corner.startswith("t") else scr.bottom() - h - 14
        self.move(x, y)

    def check(self):
        c = self.engine.cfg
        want = bool(c.get("ov_on")) and (c.get("ov_mode") == "always" or foreground_fullscreen())
        if want:
            self._place()
            if not self.isVisible():
                self.show()
            self.update()
        elif self.isVisible():
            self.hide()

    def paintEvent(self, e):
        eng, c = self.engine, self.engine.cfg
        k = max(0.6, min(2.5, c.get("ov_scale", 100) / 100.0))
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        p.scale(k, k)
        w, h = self.width() / k, self.height() / k
        op = max(0.1, min(1.0, c.get("ov_opacity", 75) / 100.0))
        p.setOpacity(op)
        p.setPen(QPen(QColor(255, 255, 255, 40), 1))
        p.setBrush(QColor(8, 10, 18, 190))
        p.drawRoundedRect(QRectF(0.5, 0.5, w - 1, h - 1), h / 2, h / 2)
        f = QFont(self.font())
        f.setPointSizeF(8.8)
        f.setWeight(QFont.Weight.Bold)
        p.setFont(f)
        x = 12.0
        if eng.online:
            for val, col, icon in ((eng.sys_down, TEAL, "arrow-down"), (eng.sys_up, VIOLET, "arrow-up")):
                icon_at(p, icon, x + 5, h / 2, 10, col, 2.6)
                p.setPen(QColor("#f4f4fa"))
                p.drawText(QRectF(x + 12, 0, 64, h), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, short_rate(val))
                x += 72
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(lat_color(eng)))
            p.drawEllipse(QPointF(x + 4, h / 2), 3.4, 3.4)
            p.setPen(QColor("#f4f4fa"))
            p.drawText(QRectF(x + 12, 0, w - x - 12, h), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                       f"{eng.latency:.0f} ms" if eng.latency else "—")
        else:
            p.setPen(QColor(ROSE))
            p.drawText(QRectF(0, 0, w, h), Qt.AlignmentFlag.AlignCenter, T["offline"])
