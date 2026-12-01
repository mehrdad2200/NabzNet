"""پنل اصلی."""
import contextlib
import time

from PyQt6.QtCore import QEvent, QPoint, QPropertyAnimation, QRectF, QTimer, Qt, pyqtSignal
from PyQt6.QtGui import QPainter
from PyQt6.QtWidgets import (
    QApplication, QHBoxLayout, QLineEdit, QStackedWidget, QVBoxLayout, QWidget)

from nabznet.config import APP_NAME
from nabznet.i18n import LANG, T
from nabznet.theme import MUTED, ROSE, SOLID_STYLES, STYLE, TEXT, lat_color
from nabznet.ui.draw import blur_pixmap, paint_glass, paint_shadow
from nabznet.ui.tab_apps import AppsTab
from nabznet.ui.tab_connections import ConnectionsTab
from nabznet.ui.tab_history import HistoryTab
from nabznet.ui.tab_overview import OverviewTab
from nabznet.ui.tab_rules import RulesTab
from nabznet.ui.tab_settings import SettingsTab
from nabznet.ui.tab_tools import ToolsTab
from nabznet.ui.widgets import (
    Chip, FlatButton, IconButton, Logo, Seg, TabBar, mklabel, scroll_wrap)


class Panel(QWidget):
    block_request = pyqtSignal(str, bool, int)
    cfg_changed = pyqtSignal(str)
    action = pyqtSignal(str, object)
    profile_toggle = pyqtSignal(str)
    rules_changed = pyqtSignal()
    ip_block = pyqtSignal(str)
    ip_unblock = pyqtSignal(str)

    M = 18                      # حاشیه‌ی سایه
    BW, BH = 452, 660           # اندازه‌ی بدنه‌ی شیشه‌ای

    def __init__(self, engine, tester, nettools):
        super().__init__(None, Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint |
                         Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.NoDropShadowWindowHint)
        self.engine = engine
        self.last_hide = 0.0
        self.sticky = 0
        self._frost = None
        self._frost_raw = None
        self._drag_off = None
        self._anchor = None
        M = self.M
        if LANG == "fa":
            self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)     # راست‌چین کامل برای فارسی
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedWidth(self.BW + 2 * M)
        self.setFixedHeight(self.BH + 2 * M)

        self.tester = tester
        self.nettools = nettools

        root = QVBoxLayout(self)
        root.setContentsMargins(18 + M, 14 + M, 18 + M, 10 + M)
        root.setSpacing(8)

        head = QHBoxLayout()
        head.setSpacing(6)
        self.title = mklabel(APP_NAME, 11.5, TEXT, 700)
        self.status = mklabel("", 8.5, MUTED, rich=True)
        self.pin = IconButton("pin")
        self.pin.clicked.connect(self._toggle_pin)
        self.close_btn = IconButton("x")
        self.close_btn.clicked.connect(self.hide)
        head.addWidget(Logo(26))
        head.addWidget(self.title)
        head.addSpacing(6)
        head.addWidget(self.status)
        head.addStretch(1)
        head.addWidget(self.pin)
        head.addWidget(self.close_btn)
        root.addLayout(head)

        self.overview = OverviewTab(engine, self)
        self.apps = AppsTab(engine, self)
        self.conns = ConnectionsTab(engine, self)
        self.hist = HistoryTab(engine, self)
        self.tools = ToolsTab(engine, self, self.tester, self.nettools)
        self.rules = RulesTab(engine, self)
        self.settings = SettingsTab(engine, self)
        self.tabs = [self.overview, self.apps, self.conns, self.hist, self.tools, self.rules, self.settings]

        self.stack = QStackedWidget()
        for i, t in enumerate(self.tabs):
            self.stack.addWidget(scroll_wrap(t) if i in (0, 3, 5) else t)
        root.addWidget(self.stack, 1)

        self.tabbar = TabBar()
        self.tabbar.changed.connect(self.set_tab)
        root.addWidget(self.tabbar)

        self.apps.block_request.connect(self.block_request)
        self.apps.show_conns.connect(self._show_conns)
        self.conns.ip_block.connect(self.ip_block)
        self.settings.cfg_changed.connect(self.cfg_changed)
        self.settings.action.connect(self._on_action)
        self.rules.profile_toggle.connect(self.profile_toggle)
        self.rules.changed.connect(self.rules_changed)
        self.rules.cfg_changed.connect(self.cfg_changed)
        self.rules.ip_unblock.connect(self.ip_unblock)

        self.anim = QPropertyAnimation(self, b"windowOpacity")
        self.anim.setDuration(160)
        self._apply_tips()

    def _apply_tips(self):
        """راهنمای موس برای همه‌ی دکمه‌ها، گزینه‌ها، کارت‌ها و کادرهای جستجو"""
        btn = {T[k]: T["tip_btn_" + k] for k in (
            "t_start", "t_check", "dns_run", "dns_apply", "dns_auto", "dns_add", "dns_del", "dns_reset_list",
            "lan_scan", "wf_suggest", "pg_set", "pg_add", "sp_search", "h_export", "r_apply", "r_edit", "r_add",
            "r_add_prof", "r_del", "r_restore", "r_ip_release", "gw_open", "ps_scan", "mtr_start")}
        opt = {T[k]: T["tip_opt_" + k] for k in (
            "f_all", "f_active", "f_blocked", "sort_speed", "sort_usage", "sort_name", "cv_conn", "cv_dom",
            "c_live", "c_listen", "c_all", "h_7", "h_14", "h_30", "h_hours", "sp_near", "sp_iran", "sp_search", "cv_map")}
        chips = {T[k]: T["tip_chip_" + k] for k in ("peak_down", "peak_up", "ping", "session")}
        self.pin.setToolTip(T["tip_pin"])
        self.close_btn.setToolTip(T["tip_close"])
        self.status.setToolTip(T["tip_chip_ping"])
        for b in self.findChildren(FlatButton):
            if not b.toolTip() and b.text in btn:
                b.setToolTip(btn[b.text])
        for s in self.findChildren(Seg):
            if not s.tips:
                s.tips = {val: opt[label] for val, label in s.options if label in opt}
        for ch in self.findChildren(Chip):
            tip = chips.get(ch.t.text().lstrip("\u200f"))
            if tip:
                ch.setToolTip(tip)
        for ed in self.findChildren(QLineEdit):
            ph = ed.placeholderText()
            if ph == T["search"]:
                ed.setToolTip(T["tip_search"])
            elif ph == T["pg_host"]:
                ed.setToolTip(T["tip_pg_host"])

    def _on_action(self, name, val):
        if name == "reset_panel_pos":
            self.engine.cfg["panel_pos"] = None
            self.engine.save()
            if self._anchor is not None and self.isVisible():
                self.popup_at(self._anchor)
        else:
            self.action.emit(name, val)

    @contextlib.contextmanager
    def modal(self):
        self.sticky += 1
        try:
            yield
        finally:
            self.sticky -= 1
            if self.isVisible():
                self.activateWindow()

    @property
    def pinned(self):
        return bool(self.engine.cfg.get("pinned"))

    def _toggle_pin(self):
        self.engine.cfg["pinned"] = not self.pinned
        self.engine.save()
        self.cfg_changed.emit("pinned")

    def set_tab(self, i):
        self.tabbar.set_current(i)
        self.stack.setCurrentIndex(i)
        t = self.tabs[i]
        if hasattr(t, "on_show"):
            t.on_show()
        self.refresh()

    def _show_conns(self, key):
        ent = self.apps.entries().get(key)
        self.conns.set_filter(key, ent[0] if ent else key)
        self.set_tab(2)

    # ── جابه‌جایی پنل با کشیدن سرتیتر ──
    def _in_header(self, e):
        return e.position().y() < self.M + 54

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton and self._in_header(e):
            self._drag_off = e.globalPosition().toPoint() - self.frameGeometry().topLeft()
            if self._frost is not None:
                self._frost = None
                self._frost_raw = None
                self.update()
            e.accept()
        else:
            super().mousePressEvent(e)

    def mouseMoveEvent(self, e):
        if self._drag_off is not None and (e.buttons() & Qt.MouseButton.LeftButton):
            self.move(e.globalPosition().toPoint() - self._drag_off)
        else:
            super().mouseMoveEvent(e)

    def mouseReleaseEvent(self, e):
        if self._drag_off is not None:
            self._drag_off = None
            self.engine.cfg["panel_pos"] = [self.x() + self.M, self.y() + self.M]
            self.engine.save()
        else:
            super().mouseReleaseEvent(e)

    def mouseDoubleClickEvent(self, e):
        if self._in_header(e):
            self._on_action("reset_panel_pos", None)
        else:
            super().mouseDoubleClickEvent(e)

    def keyPressEvent(self, e):
        if e.key() == Qt.Key.Key_Escape:
            self.hide()
        else:
            super().keyPressEvent(e)

    def event(self, ev):
        if ev.type() == QEvent.Type.WindowDeactivate and self.isVisible():
            QTimer.singleShot(80, self._maybe_hide)
        return super().event(ev)

    def _maybe_hide(self):
        if (self.isVisible() and not self.pinned and self.sticky == 0 and not self.isActiveWindow()
                and QApplication.activePopupWidget() is None and QApplication.activeModalWidget() is None):
            self.hide()

    def hideEvent(self, e):
        self.last_hide = time.time()
        super().hideEvent(e)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        M = self.M
        body = QRectF(self.rect()).adjusted(M, M, -M, -M)
        paint_shadow(p, body, 24, M - 2)
        base = self.engine.cfg.get("panel_alpha", 78) / 100.0
        strength = 1.0 if STYLE in SOLID_STYLES else base       # تم ساده/کنتراست همیشه ۱۰۰٪ پررنگ است
        paint_glass(p, body, 24, strength, self._frost)

    def _rebuild_frost(self):
        """تاری پس‌زمینه از روی عکس خام صفحه، با شدت ۰ تا ۱۰۰ (۰ = بدون تاری)."""
        lvl = int(self.engine.cfg.get("frost_level", 35))
        if STYLE in SOLID_STYLES or lvl <= 0 or self._frost_raw is None:
            self._frost = None
        else:
            self._frost = blur_pixmap(self._frost_raw, 1.0 + lvl * 0.2)

    def apply_glass(self):
        """تغییر آنی تاری و غلظت شیشه هنگام کشیدن لغزنده"""
        self._rebuild_frost()
        self.update()

    def _grab_frost(self, x, y, w, h, raw=None):
        self._frost_raw = raw
        if raw is None:
            try:
                scr = QApplication.screenAt(QPoint(x + w // 2, y + h // 2)) or QApplication.primaryScreen()
                g = scr.geometry()
                self._frost_raw = scr.grabWindow(0, x - g.x(), y - g.y(), w, h)
            except Exception:
                self._frost_raw = None
        self._rebuild_frost()

    def popup_at(self, anchor, animate=True, raw=None):
        self._anchor = anchor
        M = self.M
        scr = anchor.screen().availableGeometry()
        bh = max(420, min(self.BH, scr.height() - 24))
        self.setFixedHeight(bh + 2 * M)
        g = anchor.frameGeometry()
        bx = max(scr.left() + 8, min(g.right() - self.BW + 1, scr.right() - self.BW - 8))
        by = g.top() - bh - 10
        if by < scr.top() + 8:
            by = g.bottom() + 10
        by = max(scr.top() + 8, min(by, scr.bottom() - bh - 8))
        pp = self.engine.cfg.get("panel_pos")
        if pp:
            pt = QPoint(int(pp[0]) + self.BW // 2, int(pp[1]) + bh // 2)
            if any(sc.availableGeometry().contains(pt) for sc in QApplication.screens()):
                bx, by = int(pp[0]), int(pp[1])
        self._grab_frost(bx, by, self.BW, bh, raw)
        self.move(bx - M, by - M)
        self.setWindowOpacity(0.0 if animate else 1.0)
        self.show()
        self.raise_()
        self.activateWindow()
        if animate:
            self.anim.stop()
            self.anim.setStartValue(0.0)
            self.anim.setEndValue(1.0)
            self.anim.start()
        self.set_tab(self.stack.currentIndex())

    def refresh(self):
        e = self.engine
        self.pin.active = self.pinned
        self.pin.update()
        if not e.online:
            self.status.setText(f"<span style='color:{ROSE}'>● {T['offline']}</span>")
        elif e.latency is not None:
            self.status.setText(f"<span style='color:{lat_color(e)}'>●</span> {e.latency:.0f} ms")
        else:
            self.status.setText("")
        t = self.tabs[self.stack.currentIndex()]
        if hasattr(t, "refresh"):
            t.refresh()
