"""تب تنظیمات."""
import threading
from pathlib import Path

from PyQt6.QtCore import QTimer, QUrl, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QDesktopServices, QPalette
from PyQt6.QtWidgets import (
    QApplication, QFileDialog, QHBoxLayout, QLabel, QMessageBox, QSizePolicy, QVBoxLayout,
    QWidget)

from nabznet.config import (
    APP_NAME, APP_VERSION, AUTHOR_EMAIL, AUTHOR_EN, AUTHOR_FA, AUTHOR_GITHUB,
    AUTHOR_TELEGRAM, DATA_DIR)
from nabznet.i18n import LANG, T
from nabznet.system import autostart_enabled, open_path, set_autostart
from nabznet.theme import MUTED, TEAL, TEXT
from nabznet.ui.dialogs import QrDialog
from nabznet.ui.pill import PILL_SHAPES
from nabznet.ui.widgets import (
    Card, ChoiceGrid, FlatButton, IconButton, Logo, NumStepper, Seg, Slider, Stepper,
    SvgIcon, Swatches, Toggle, make_edit, mklabel, scroll_wrap)
from nabznet.utils import log
from nabznet.web.server import web_url


class SettingsTab(QWidget):
    cfg_changed = pyqtSignal(str)
    action = pyqtSignal(str, object)

    def __init__(self, engine, host):
        super().__init__()
        self.engine, self.host = engine, host
        c = engine.cfg
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        inner = QWidget()
        v = QVBoxLayout(inner)
        v.setContentsMargins(0, 0, 4, 0)
        v.setSpacing(4)
        self.v = v
        hm = lambda x: f"{x // 60:02d}:{x % 60:02d}"
        qf = lambda x: T["q_off"] if x == 0 else f"{x} GB"

        # ── ظاهر ──
        self._section(T["s_look"], "sparkles")
        self._row(T["s_mode"], self._seg([("auto", T["md_auto"]), ("dark", T["md_dark"]),
                                          ("light", T["md_light"])], c["mode"], "mode", 64), "mode")
        sw = Swatches(c["style"])
        sw.changed.connect(lambda val: self._set("style", val))
        self._row(T["s_style"], sw, "style")
        self._row(T["s_frost_lvl"], self._slider(c["frost_level"], "frost_level"), "frost_level")
        self._row(T["s_palpha"], self._slider(c["panel_alpha"], "panel_alpha"), "panel_alpha")

        # ── قرص ──
        self._section(T["s_pill_sec"], "activity")
        grid = ChoiceGrid([(k, T["ps_" + k]) for k in PILL_SHAPES], c["pill_style"], cols=4, cell_w=98,
                          tips={k: T["tip_ps_" + k] for k in PILL_SHAPES})
        grid.changed.connect(lambda val: self._set("pill_style", val))
        self._row_wide(T["s_pstyle"], grid, "pill_style")
        self._row(T["s_pill"], self._seg([("both", T["pm_both"]), ("down", T["pm_down"]),
                                          ("up", T["pm_up"]), ("sum", T["pm_sum"])], c["pill_mode"], "pill_mode", 56),
                  "pill_mode")
        self._row(T["s_fade"], self._slider(c["idle_opacity"], "idle_opacity", hi_text=T["fade_off"]), "idle_opacity")
        self._row(T["s_fdelay"], self._seg([(0, T["fd_0"]), (30, T["fd_30"]), (60, T["fd_60"]), (120, T["fd_120"])],
                                           c["fade_delay"], "fade_delay", 62), "fade_delay")
        self._row(T["s_opacity"], self._slider(c["opacity"], "opacity"), "opacity")
        self._row(T["s_pscale"], self._num(c["pill_scale"], "pill_scale", 50, 250, lambda x: f"{x}%", steps=(5, 10, 25)),
                  "pill_scale")
        fg = ChoiceGrid([("", T["font_default"]), ("Segoe UI", "Segoe UI"), ("Tahoma", "Tahoma"),
                         ("Consolas", "Consolas"), ("Arial", "Arial"), ("Georgia", "Georgia")],
                        c["pill_font"], cols=3, cell_w=130)
        fg.changed.connect(lambda val: self._set("pill_font", val))
        self._row_wide(T["s_pfont"], fg, "pill_font")
        self._row(T["s_panim"], self._toggle(c["pill_anim"], "pill_anim"), "pill_anim")
        self._row(T["s_minigraph"], self._toggle(c["mini_graph"], "mini_graph"), "mini_graph")
        self._row(T["s_lat"], self._toggle(c["pill_lat"], "pill_lat"), "pill_lat")
        pl = Seg([("taskbar", T["p_tb"]), ("float", T["p_fl"])], engine.data.get("mode", "taskbar"), 72)
        pl.changed.connect(lambda val: self.action.emit("mode", val))
        self._row(T["s_place"], pl, "place")

        # ── ویجت بزرگ و نمایش روی بازی ──
        self._section(T["s_sec_widgets"], "layout-grid")
        self._row(T["s_big"], self._toggle(c["big_on"], "big_on"), "big_on")
        self._row(T["s_ov"], self._toggle(c["ov_on"], "ov_on"), "ov_on")
        self._row(T["s_ov_mode"], self._seg([("fullscreen", T["ov_full"]), ("always", T["ov_always"])], c["ov_mode"],
                                            "ov_mode", 96), "ov_mode")
        cg = ChoiceGrid([("tl", T["oc_tl"]), ("tr", T["oc_tr"]), ("bl", T["oc_bl"]), ("br", T["oc_br"])], c["ov_corner"],
                        cols=2, cell_w=130)
        cg.changed.connect(lambda val: self._set("ov_corner", val))
        self._row_wide(T["s_ov_corner"], cg, "ov_corner")
        self._row(T["s_ov_op"], self._slider(c["ov_opacity"], "ov_opacity"), "ov_opacity")
        self._row(T["s_ov_scale"], self._num(c["ov_scale"], "ov_scale", 60, 250, lambda x: f"{x}%", steps=(5, 10, 25)),
                  "ov_scale")

        # ── نمایش ──
        self._section(T["s_display"], "gauge")
        self._row(T["s_units"], self._seg([(False, T["s_bytes"]), (True, T["s_bits"])], c["bits"], "bits", 92), "bits")
        self._row(T["s_pin"], self._toggle(c["pinned"], "pinned"), "pinned")

        # ── سهمیه ──
        self._section(T["s_quota"], "bar-chart")
        self._row(T["s_qday"], self._num(c["daily_gb"], "daily_gb", 0, 10000, qf, steps=(1, 5, 25)), "daily_gb")
        self._row(T["s_qmonth"], self._num(c["monthly_gb"], "monthly_gb", 0, 100000, qf, steps=(1, 10, 50)),
                  "monthly_gb")
        self._row(T["s_cycle"], self._num(c["cycle_day"], "cycle_day", 1, 29, str, steps=(1, 1, 1)), "cycle_day")
        self._row(T["s_cal"], self._seg([("gregorian", T["cal_g"]), ("jalali", T["cal_j"])], c["cycle_cal"],
                                        "cycle_cal", 72, {"gregorian": T["tip_cal_g"], "jalali": T["tip_cal_j"]}),
                  "cycle_cal")
        qa = ChoiceGrid([("none", T["qa_none"]), ("heavy", T["qa_heavy"]), ("all", T["qa_all"])], c["quota_action"],
                        cols=1, cell_w=380, tips={"none": T["tip_qa_none"], "heavy": T["tip_qa_heavy"],
                                                  "all": T["tip_qa_all"]})
        qa.changed.connect(lambda val: self._set("quota_action", val))
        self._row_wide(T["s_qaction"], qa, "quota_action")
        self._row(T["s_price"], self._num(c["price_gb"], "price_gb", 0, 10000000,
                                          lambda x: "—" if x == 0 else f"{x:,}", steps=(100, 1000, 10000), width=170),
                  "price_gb")
        self._row(T["s_nic"], self._seg([("auto", T["nic_auto"]), ("all", T["nic_all"]),
                                         ("primary", T["nic_primary"])], c["nic_mode"], "nic_mode", 84,
                                        {"auto": T["tip_nic_auto"], "all": T["tip_nic_all"],
                                         "primary": T["tip_nic_primary"]}), "nic_mode")

        # ── بسته‌ی شبانه ──
        self._section(T["s_night"], "moon")
        self._row(T["s_night_on"], self._toggle(c["night_on"], "night_on"), "night_on")
        self._row(T["s_night_from"], self._num(c["night_start"], "night_start", 0, 1439, hm, (1, 5, 15), True),
                  "night_start")
        self._row(T["s_night_to"], self._num(c["night_end"], "night_end", 0, 1439, hm, (1, 5, 15), True),
                  "night_end")
        self._row(T["s_night_gb"], self._num(c["night_gb"], "night_gb", 0, 10000, qf, steps=(1, 5, 25)), "night_gb")
        self._row(T["s_night_free"], self._toggle(c["night_free"], "night_free"), "night_free")

        # ── اعلان‌ها ──
        self._section(T["s_notif"], "bell")
        self._row(T["s_quiet_on"], self._toggle(c["quiet_on"], "quiet_on"), "quiet_on")
        self._row(T["s_quiet_from"], self._num(c["quiet_start"], "quiet_start", 0, 1439, hm, (1, 5, 15), True),
                  "quiet_start")
        self._row(T["s_quiet_to"], self._num(c["quiet_end"], "quiet_end", 0, 1439, hm, (1, 5, 15), True),
                  "quiet_end")
        self._row(T["s_a_quota"], self._toggle(c["alert_quota"], "alert_quota"), "alert_quota")
        self._row(T["s_a_fc"], self._toggle(c["alert_forecast"], "alert_forecast"), "alert_forecast")
        self._row(T["s_a_off"], self._toggle(c["alert_offline"], "alert_offline"), "alert_offline")
        self._row(T["s_a_quality"], self._toggle(c["alert_quality"], "alert_quality"), "alert_quality")
        self._row(T["s_a_ip"], self._toggle(c["alert_ip"], "alert_ip"), "alert_ip")
        self._row(T["s_a_speed"], self._toggle(c["alert_speed"], "alert_speed"), "alert_speed")
        self._row(T["s_a_speed_mb"], self._num(c["alert_speed_mb"], "alert_speed_mb", 1, 5000,
                                               lambda x: f"{x} MB/s", steps=(1, 5, 25)), "alert_speed_mb")
        self._row(T["s_a_new"], self._toggle(c["alert_new"], "alert_new"), "alert_new")
        self._row(T["s_lanwatch"], self._toggle(c["lan_watch"], "lan_watch"), "lan_watch")
        self._row(T["s_webhook_on"], self._toggle(c["webhook_on"], "webhook_on"), "webhook_on")
        wh = make_edit("https://…")
        wh.setText(c.get("webhook_url", ""))
        wh.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        wh.editingFinished.connect(lambda: self._set("webhook_url", wh.text().strip()))
        self._row_wide(T["s_webhook_url"], wh, "webhook_url")
        bwt = FlatButton(T["s_webhook_test"], icon="play")
        bwt.clicked.connect(lambda: self.action.emit("webhook_test", None))
        bwt.setToolTip(T["tip_webhook_test"])
        v.addWidget(bwt)
        self._row(T["s_report"], self._seg([("off", T["rpa_off"]), ("daily", T["rpa_daily"]), ("weekly", T["rpa_weekly"])],
                                           c["report_auto"], "report_auto", 64), "report_auto")
        brp = FlatButton(T["s_report_now"], icon="download")
        brp.clicked.connect(lambda: self.action.emit("report_now", None))
        brp.setToolTip(T["tip_report_now"])
        v.addWidget(brp)

        # ── برنامه‌ی جدید ──
        self._section(T["s_sec_newapp"], "shield-check")
        self._row(T["s_na_mode"], self._seg([("off", T["nam_off"]), ("ask", T["nam_ask"]), ("block", T["nam_block"])],
                                            c["newapp_mode"], "newapp_mode", 64), "newapp_mode")
        self._row(T["s_na_hold"], self._toggle(c["newapp_hold"], "newapp_hold"), "newapp_hold")
        self._row(T["s_na_timeout"], self._num(c["newapp_timeout"], "newapp_timeout", 0, 600,
                                               lambda x: T["na_wait"] if x == 0 else f"{x} s", steps=(5, 15, 30), width=170),
                  "newapp_timeout")
        self._row(T["s_na_default"], self._seg([("allow", T["nad_allow"]), ("block", T["nad_block"])],
                                               c["newapp_default"], "newapp_default", 72), "newapp_default")
        self._row(T["s_a_port"], self._toggle(c["alert_port"], "alert_port"), "alert_port")

        # ── ویندوز ──
        self._section(T["s_sec_win"], "settings")
        self.wu_t = Toggle()
        self.wu_t.on = bool(c.get("wu_block"))
        self.wu_t.clicked.connect(self._wu_flip)
        self._row(T["s_wu"], self.wu_t, "wu_block")
        wh_ = mklabel(T["wu_hint"], 8.4, MUTED)
        wh_.setWordWrap(True)
        v.addWidget(wh_)
        bwu = FlatButton(T["s_wu_temp"], icon="clock")
        bwu.clicked.connect(lambda: self.action.emit("wu_allow", None))
        bwu.setToolTip(T["tip_wu_allow"])
        v.addWidget(bwu)

        # ── عمومی ──
        self._section(T["s_general"], "settings")
        self._row(T["s_lang"], self._seg([("fa", "فارسی"), ("en", "English")], c["lang"], "lang", 72), "lang")
        self._row(T["s_hotkey"], self._toggle(c["hotkey"], "hotkey"), "hotkey")
        keys = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ") + [f"F{i}" for i in range(1, 13)]
        hk = Stepper(keys, c["hotkey_key"], lambda x: "Ctrl+Alt+" + x, 150)
        hk.changed.connect(lambda val: self._set("hotkey_key", val))
        self._row(T["s_hotkey_key"], hk, "hotkey_key")
        self._row(T["s_speed_sched"], self._stepper([0, 3, 6, 12, 24], c["speed_every_h"], "speed_every_h",
                                                    lambda x: T["ss_0"] if x == 0 else f"{x} {T['ss_h']}"),
                  "speed_every_h")
        self.auto_t = Toggle()
        self.auto_t.on = False
        self.auto_t.clicked.connect(self._flip_auto)
        self._row(T["s_autostart"], self.auto_t, "autostart")
        self._auto_loaded = False
        self._row(T["s_geo"], self._toggle(c["geo_on"], "geo_on"), "geo_on")

        # ── داشبورد وب ──
        self._section(T["s_misc"], "globe")
        self._row(T["s_web"], self._toggle(c["web_on"], "web_on"), "web_on")
        self.web_row = QWidget()
        wh = QHBoxLayout(self.web_row)
        wh.setContentsMargins(0, 0, 0, 0)
        wh.setSpacing(4)
        self.web_lbl = QLabel()
        self.web_lbl.setTextFormat(Qt.TextFormat.RichText)
        self.web_lbl.setOpenExternalLinks(True)
        self.web_lbl.setWordWrap(True)
        self.web_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.LinksAccessibleByMouse |
                                             Qt.TextInteractionFlag.TextSelectableByMouse)
        self.web_lbl.setStyleSheet(f"font-size:8.6pt;color:{TEAL};")
        pal = self.web_lbl.palette()
        pal.setColor(QPalette.ColorRole.Link, QColor(TEAL))
        self.web_lbl.setPalette(pal)
        self.web_lbl.setToolTip(T["tip_web_link"])
        self.qr_btn = IconButton("qr-code")
        self.qr_btn.setToolTip(T["tip_web_qr"])
        self.qr_btn.clicked.connect(self._qr)
        self.tok_btn = IconButton("rotate-cw")
        self.tok_btn.setToolTip(T["tip_web_newtok"])
        self.tok_btn.clicked.connect(self._new_token)
        wh.addWidget(self.web_lbl, 1)
        wh.addWidget(self.qr_btn)
        wh.addWidget(self.tok_btn)
        v.addWidget(self.web_row)
        self._update_web()

        # ── داده‌ها ──
        self._section(T["s_data"], "folder-open")
        b = QHBoxLayout()
        b1 = FlatButton(T["s_log"], icon="info")
        b1.clicked.connect(lambda: open_path(str(DATA_DIR / "nabznet.log")))
        b1.setToolTip(T["tip_s_log"])
        b2 = FlatButton(T["s_folder"], icon="folder-open")
        b2.clicked.connect(lambda: open_path(str(DATA_DIR)))
        b2.setToolTip(T["tip_s_folder"])
        b.addWidget(b1)
        b.addWidget(b2)
        v.addLayout(b)
        b = QHBoxLayout()
        b3 = FlatButton(T["s_backup"], icon="download")
        b3.clicked.connect(self._backup)
        b3.setToolTip(T["tip_s_backup"])
        b4 = FlatButton(T["s_restore"], icon="upload")
        b4.clicked.connect(self._restore)
        b4.setToolTip(T["tip_s_restore"])
        b.addWidget(b3)
        b.addWidget(b4)
        v.addLayout(b)
        b5 = FlatButton(T["s_pos_reset"], icon="rotate-cw")
        b5.clicked.connect(lambda: self.action.emit("reset_panel_pos", None))
        b5.setToolTip(T["tip_s_pos_reset"])
        v.addWidget(b5)
        self.b_fw = FlatButton(T["s_fw_clear"], danger=True, icon="shield-check")
        self.b_fw.clicked.connect(self._fw)
        self.b_fw.setToolTip(T["tip_fw_clear"])
        self._fw_armed = False
        v.addWidget(self.b_fw)
        self.b_reset = FlatButton(T["s_reset"], danger=True, icon="trash-2")
        self.b_reset.clicked.connect(self._reset)
        self.b_reset.setToolTip(T["tip_s_reset"])
        self._reset_armed = False
        v.addWidget(self.b_reset)
        self.msg = mklabel("", 8.8, MUTED)
        v.addWidget(self.msg)

        # ── درباره ──
        self._section(T["about"], "info")
        card = Card()
        top = QHBoxLayout()
        top.addWidget(Logo(34))
        col = QVBoxLayout()
        col.setSpacing(0)
        col.addWidget(mklabel(f"{APP_NAME}  v{APP_VERSION}", 11, TEXT, 700))
        col.addWidget(mklabel(f"{T['about_by']}: {AUTHOR_FA if LANG == 'fa' else AUTHOR_EN}", 9.4, MUTED))
        top.addLayout(col, 1)
        card.lay.addLayout(top)
        mail = mklabel(f"{T['ab_mail']}: {AUTHOR_EMAIL}", 8.8, MUTED)
        mail.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        card.lay.addWidget(mail)
        r = QHBoxLayout()
        bt = FlatButton(T["ab_tg"], icon="globe")
        bt.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(AUTHOR_TELEGRAM)))
        bg = FlatButton(T["ab_gh"], icon="globe")
        bg.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(AUTHOR_GITHUB)))
        bm = FlatButton(T["ab_mail"], icon="copy")
        bm.clicked.connect(self._mail)
        r.addWidget(bt)
        r.addWidget(bg)
        r.addWidget(bm)
        card.lay.addLayout(r)
        v.addWidget(card)
        v.addStretch(1)
        outer.addWidget(scroll_wrap(inner))

    def _mail(self):
        if "@" in AUTHOR_EMAIL:
            QDesktopServices.openUrl(QUrl("mailto:" + AUTHOR_EMAIL))
        else:
            QApplication.clipboard().setText(AUTHOR_EMAIL)
            self.msg.setText(T["copied"] + f": {AUTHOR_EMAIL}")

    def _update_web(self):
        c = self.engine.cfg
        on = bool(c.get("web_on") and c.get("web_token"))
        self.web_row.setVisible(on)
        if on:
            url = web_url(c)
            self.web_lbl.setText(f'<a href="{url}" style="color:{TEAL};text-decoration:none;">'
                                 f'\u200e{T["web_url"]}: {url}</a>')

    def _qr(self):
        c = self.engine.cfg
        if not (c.get("web_on") and c.get("web_token")):
            self.msg.setText(T["qr_off"])
            return
        dlg = QrDialog(web_url(c))
        with self.host.modal():
            dlg.exec()

    def _new_token(self):
        self.action.emit("web_token_new", None)
        QTimer.singleShot(700, self._update_web)

    def _fw(self):
        if not self._fw_armed:
            self._fw_armed = True
            self.b_fw.set_text(T["s_sure"])
            QTimer.singleShot(4000, self._fw_disarm)
            return
        self._fw_disarm()
        self.action.emit("fw_clear", None)

    def _wu_flip(self):
        c = self.engine.cfg
        if not c.get("wu_block"):
            with self.host.modal():
                ok = QMessageBox.question(self, T["wu_t"], T["wu_warn"],
                                          QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                                          ) == QMessageBox.StandardButton.Yes
            if not ok:
                return
        self.wu_t.on = not c.get("wu_block")
        self.wu_t.update()
        self._set("wu_block", self.wu_t.on)

    def _fw_disarm(self):
        self._fw_armed = False
        self.b_fw.set_text(T["s_fw_clear"])

    def on_show(self):
        self._update_web()
        if not self._auto_loaded:
            self._auto_loaded = True
            self.auto_t.on = autostart_enabled()
            self.auto_t.update()

    def _section(self, text, icon):
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(0, 12, 0, 2)
        h.setSpacing(6)
        h.addWidget(SvgIcon(icon, 14, TEAL, 2.0))
        h.addWidget(mklabel(text, 9.2, TEAL, 700))
        h.addStretch(1)
        self.v.addWidget(w)

    def _row(self, label, widget, tip=None):
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(0, 3, 0, 3)
        lb = mklabel(label, 9.5, TEXT)
        lb.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        h.addWidget(lb, 1)
        h.addWidget(widget)
        if tip:
            w.setToolTip(T["tip_" + tip])
        self.v.addWidget(w)

    def _row_wide(self, label, widget, tip=None):
        w = QWidget()
        h = QVBoxLayout(w)
        h.setContentsMargins(0, 3, 0, 3)
        h.setSpacing(4)
        h.addWidget(mklabel(label, 9.5, TEXT))
        h.addWidget(widget)
        if tip:
            w.setToolTip(T["tip_" + tip])
        self.v.addWidget(w)

    def _seg(self, options, value, key, seg_w, tips=None):
        s = Seg(options, value, seg_w, tips)
        s.changed.connect(lambda val: self._set(key, val))
        return s

    def _slider(self, value, key, hi_text=None):
        s = Slider(value, hi_text=hi_text)
        s.changed.connect(lambda val: self._live(key, val))      # اثر آنی هنگام کشیدن
        s.done.connect(self.engine.save)
        return s

    def _num(self, value, key, lo, hi, fmt, steps=(1, 5, 10), wrap=False, width=150):
        s = NumStepper(value, lo, hi, fmt, width, steps, wrap)
        s.changed.connect(lambda val: self._set(key, int(val)))
        return s

    def _live(self, key, val):
        self.engine.cfg[key] = int(val)
        self.cfg_changed.emit(key)

    def _stepper(self, values, value, key, fmt):
        s = Stepper(values, value, fmt)
        s.changed.connect(lambda val: self._set(key, val))
        return s

    def _toggle(self, value, key):
        t = Toggle()
        t.on = bool(value)

        def flip():
            t.on = not t.on
            t.update()
            self._set(key, t.on)
        t.clicked.connect(flip)
        return t

    def _set(self, key, val):
        self.engine.cfg[key] = val
        self.engine.save()
        self.cfg_changed.emit(key)
        if key == "web_on":
            QTimer.singleShot(500, self._update_web)

    def _flip_auto(self):
        self.auto_t.on = not self.auto_t.on
        self.auto_t.update()
        want = self.auto_t.on
        threading.Thread(target=lambda: set_autostart(want), daemon=True).start()

    def _reset(self):
        if not self._reset_armed:
            self._reset_armed = True
            self.b_reset.set_text(T["s_sure"])
            QTimer.singleShot(4000, self._disarm)
            return
        self._disarm()
        self.engine.reset_stats()

    def _disarm(self):
        self._reset_armed = False
        self.b_reset.set_text(T["s_reset"])

    def _backup(self):
        default = str(Path.home() / "Documents" / "nabznet_backup.json")
        with self.host.modal():
            path, _ = QFileDialog.getSaveFileName(None, T["s_backup"], default, "JSON (*.json)")
        if path:
            try:
                self.engine.export_backup(path)
                self.msg.setText(T["h_saved"] + "  ✓")
            except Exception as ex:
                log(f"backup failed: {ex}")
                self.msg.setText(T["t_fail"])

    def _restore(self):
        with self.host.modal():
            path, _ = QFileDialog.getOpenFileName(None, T["s_restore"], str(Path.home() / "Documents"),
                                                  "JSON (*.json)")
        if path:
            try:
                self.engine.import_backup(path)
                self.msg.setText(T["restored"])
                self.action.emit("restart", None)
            except Exception as ex:
                log(f"restore failed: {ex}")
                self.msg.setText(T["t_fail"])
