"""تب ابزارها: پینگ، تست سرعت، DNS، شبکه‌ی محلی، MTR."""
import datetime
import time

from PyQt6.QtCore import QPointF, QRectF, QUrl, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QDesktopServices, QFont, QFontMetrics, QPainter
from PyQt6.QtWidgets import (
    QAbstractItemView, QDialog, QHBoxLayout, QHeaderView, QListWidgetItem, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget)

from nabznet.config import IR_CITIES, PING_GROUPS, PING_PRESETS
from nabznet.i18n import LANG, T
from nabznet.netutil import default_gateway, dns_servers
from nabznet.theme import AMBER, GREEN, MUTED, ROSE, TEAL, TEXT, VIOLET, lat_color, qcolor, tq
from nabznet.ui.dialogs import DnsDialog
from nabznet.ui.draw import icon_at, is_rtl
from nabznet.ui.widgets import (
    Card, FlatButton, SCROLL_QSS, Seg, Spark, StatLine, card_title, chips_rows, make_edit,
    make_list, mklabel, scroll_wrap)
from nabznet.utils import fmt_date, rtl


class MultiPing(QWidget):
    """ردیف‌های پینگ هم‌زمان: نام، نمودار کوچک، میلی‌ثانیه و دکمه‌ی حذف."""
    removed = pyqtSignal(str)

    def __init__(self, engine):
        super().__init__()
        self.engine = engine
        self.setMouseTracking(True)
        self.row_h = 28
        self.hosts = []

    def sync(self):
        self.hosts = [h for h in self.engine.cfg.get("ping_list", []) if h][:10]
        self.setFixedHeight(max(1, len(self.hosts)) * self.row_h)
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        f = QFont(self.font())
        f.setPointSizeF(9)
        p.setFont(f)
        fm = QFontMetrics(f)
        w = self.width()
        rtl_ = is_rtl(self)
        L, R, V = Qt.AlignmentFlag.AlignLeft, Qt.AlignmentFlag.AlignRight, Qt.AlignmentFlag.AlignVCenter

        def X(x, ww):
            return w - x - ww if rtl_ else x
        for i, h in enumerate(self.hosts):
            y = i * self.row_h
            m = self.engine.multi.get(h)
            ms = m["ms"] if m else None
            col = MUTED if (m is None) else (ROSE if ms is None else GREEN if ms < 80 else AMBER if ms < 200 else ROSE)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(col))
            p.drawEllipse(QPointF(X(5, 8) + 4, y + self.row_h / 2), 3.5, 3.5)
            p.setPen(QColor(TEXT))
            p.drawText(QRectF(X(16, 130), y, 130, self.row_h), V | (R if rtl_ else L),
                       fm.elidedText(h, Qt.TextElideMode.ElideRight, 126))
            if m:
                hist = list(m["hist"])
                vmax = max(max(hist), 60.0)
                bx = X(152, 96)
                for k, v_ in enumerate(hist):
                    bh = 2 + 14 * min(v_ / vmax, 1.0)
                    p.setBrush(qcolor(col, 120 if v_ > 0 else 40))
                    p.drawRoundedRect(QRectF(bx + k * 4.8, y + self.row_h / 2 + 7 - bh, 3.2, bh), 1, 1)
            txt = "—" if (m is None or ms is None) else f"{ms:.0f} ms"
            p.setPen(QColor(col if ms is not None else MUTED))
            p.drawText(QRectF(X(252, 60), y, 60, self.row_h), V | (R if rtl_ else L), txt)
            icon_at(p, "x", X(w - 20, 12) + 6 if False else (14 if rtl_ else w - 14), y + self.row_h / 2, 11, MUTED, 2.2)

    def mouseReleaseEvent(self, e):
        w = self.width()
        near = e.position().x() < 28 if is_rtl(self) else e.position().x() > w - 28
        i = int(e.position().y() // self.row_h)
        if near and 0 <= i < len(self.hosts):
            self.removed.emit(self.hosts[i])


class ToolsTab(QWidget):
    def __init__(self, engine, host, tester, nettools):
        super().__init__()
        self.engine, self.host = engine, host
        self.tester, self.nettools = tester, nettools
        self._loaded = False
        self._live = {"dl": None, "ul": None}
        self._srv_req = None
        self._servers = []
        self.cfg = engine.cfg

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        inner = QWidget()
        v = QVBoxLayout(inner)
        v.setContentsMargins(0, 0, 4, 0)
        v.setSpacing(10)

        # ── ۱) تأخیر و پینگ ──
        c1 = Card()
        t, h = card_title(T["t_latency"], "zap")
        self.lat_val = mklabel("", 13, TEXT, 600, rich=True)
        h.addWidget(self.lat_val)
        c1.lay.addWidget(t)
        self.lat_graph = Spark(56)
        c1.lay.addWidget(self.lat_graph)
        self.lat_sub = mklabel("", 8.5, MUTED, rich=True)
        c1.lay.addWidget(self.lat_sub)
        row = QHBoxLayout()
        self.host_edit = make_edit(T["pg_host"])
        self.host_edit.setText(self.cfg.get("ping_host", "1.1.1.1"))
        self.host_edit.returnPressed.connect(self._set_host)
        btn = FlatButton(T["pg_set"], width=78, icon="check")
        btn.clicked.connect(self._set_host)
        row.addWidget(self.host_edit, 1)
        row.addWidget(btn)
        c1.lay.addLayout(row)
        mrow = QHBoxLayout()
        mrow.addWidget(mklabel(T["s_ping_mode"], 9, MUTED))
        mrow.addStretch(1)
        self.mode_seg = Seg([("icmp", "ICMP"), ("tcp", "TCP:443")], self.cfg.get("ping_mode", "icmp"), 74)
        self.mode_seg.changed.connect(self._set_mode)
        mrow.addWidget(self.mode_seg)
        c1.lay.addLayout(mrow)
        c1.lay.addWidget(chips_rows(PING_PRESETS, self._preset))
        v.addWidget(c1)

        # ── ۲) پینگ چندمقصدی ──
        c2 = Card()
        t, h = card_title(T["pg_multi"], "network")
        c2.lay.addWidget(t)
        self.grp_seg = Seg([("custom", T["pgrp_custom"]), ("iran", T["pgrp_iran"]), ("world", T["pgrp_world"]),
                            ("gaming", T["pgrp_gaming"]), ("cdn", "CDN")], self.cfg.get("ping_group", "custom"), 60)
        self.grp_seg.changed.connect(self._grp_changed)
        c2.lay.addWidget(self.grp_seg)
        self.multi = MultiPing(engine)
        self.multi.removed.connect(self._multi_remove)
        c2.lay.addWidget(self.multi)
        row = QHBoxLayout()
        self.add_edit = make_edit(T["pg_host"])
        self.add_edit.returnPressed.connect(self._multi_add)
        b = FlatButton(T["pg_add"], width=78, icon="check")
        b.clicked.connect(self._multi_add)
        row.addWidget(self.add_edit, 1)
        row.addWidget(b)
        c2.lay.addLayout(row)
        v.addWidget(c2)

        # ── ۳) تست سرعت ──
        c3 = Card()
        t, h = card_title(T["t_speed"], "gauge")
        self.btn_speed = FlatButton(T["t_start"], width=124, icon="play")
        self.btn_speed.clicked.connect(self._start_speed)
        h.addWidget(self.btn_speed)
        c3.lay.addWidget(t)
        r = QHBoxLayout()
        r.addWidget(mklabel(T["sp_provider"], 9, MUTED))
        r.addStretch(1)
        self.prov = Seg([("cloudflare", "Cloudflare"), ("ookla", "Ookla"), ("libre", "LibreSpeed"),
                         ("custom", "URL")], self.cfg.get("speed_provider", "cloudflare"), 76)
        self.prov.changed.connect(self._prov_changed)
        r.addWidget(self.prov)
        c3.lay.addLayout(r)

        self.region_box = QWidget()
        rb = QVBoxLayout(self.region_box)
        rb.setContentsMargins(0, 0, 0, 0)
        rb.setSpacing(6)
        rr = QHBoxLayout()
        self.region = Seg([("near", T["sp_near"]), ("iran", T["sp_iran"]), ("search", T["sp_search"])],
                          "iran", 76)
        self.region.changed.connect(self._region_changed)
        rr.addWidget(self.region)
        rr.addStretch(1)
        rb.addLayout(rr)
        self.search_box = QWidget()
        sb = QVBoxLayout(self.search_box)
        sb.setContentsMargins(0, 0, 0, 0)
        sb.setSpacing(5)
        srow = QHBoxLayout()
        self.srv_edit = make_edit(T["sp_city"])
        self.srv_edit.returnPressed.connect(self._search_servers)
        sbtn = FlatButton(T["sp_search"], width=84, icon="search")
        sbtn.clicked.connect(self._search_servers)
        srow.addWidget(self.srv_edit, 1)
        srow.addWidget(sbtn)
        sb.addLayout(srow)
        sb.addWidget(chips_rows([(c, c) for c in IR_CITIES], self._city, per_row=5, width=70))
        rb.addWidget(self.search_box)
        c3.lay.addWidget(self.region_box)

        self.url_edit = make_edit(T["sp_url"])
        self.url_edit.setText(self.cfg.get("speed_url", ""))
        self.url_edit.textChanged.connect(lambda s: self._save_cfg("speed_url", s.strip()))
        c3.lay.addWidget(self.url_edit)

        self.srv_list = make_list(118)
        self.srv_list.itemClicked.connect(self._server_picked)
        c3.lay.addWidget(self.srv_list)
        self.srv_label = mklabel("", 8.6, MUTED)
        c3.lay.addWidget(self.srv_label)

        r = QHBoxLayout()
        r.addWidget(mklabel(T["sp_secs"], 9, MUTED))
        r.addStretch(1)
        self.secs = Seg([(5, "5"), (7, "7"), (12, "12"), (20, "20")], self.cfg.get("speed_secs", 7), 46)
        self.secs.changed.connect(lambda val: self._save_cfg("speed_secs", val))
        r.addWidget(self.secs)
        c3.lay.addLayout(r)

        self.speed_res = StatLine(13, True)
        c3.lay.addWidget(self.speed_res)
        self.speed_sub = StatLine(8.8, False)
        c3.lay.addWidget(self.speed_sub)
        c3.lay.addWidget(mklabel(T["sp_history"], 9, MUTED))
        self.sp_hist = Spark(54)
        c3.lay.addWidget(self.sp_hist)
        v.addWidget(c3)

        # ── ۴) مقایسه‌ی DNS ──
        c4 = Card()
        t, h = card_title(T["dns_title"], "globe")
        self.btn_dns = FlatButton(T["dns_run"], width=110, icon="play")
        self.btn_dns.clicked.connect(self._run_dns)
        h.addWidget(self.btn_dns)
        c4.lay.addWidget(t)
        self.dns_list = make_list(190)
        c4.lay.addWidget(self.dns_list)
        r = QHBoxLayout()
        b1 = FlatButton(T["dns_apply"], icon="check")
        b1.clicked.connect(self._apply_dns)
        b2 = FlatButton(T["dns_auto"], icon="rotate-cw")
        b2.clicked.connect(self.nettools.reset_dns)
        r.addWidget(b1)
        r.addWidget(b2)
        c4.lay.addLayout(r)
        r2 = QHBoxLayout()
        b3 = FlatButton(T["dns_add"], icon="plus")
        b3.clicked.connect(self._dns_add)
        b4 = FlatButton(T["dns_del"], danger=True, icon="trash-2")
        b4.clicked.connect(self._dns_del)
        b5 = FlatButton(T["dns_reset_list"], icon="rotate-cw")
        b5.clicked.connect(self._dns_reset_list)
        r2.addWidget(b3)
        r2.addWidget(b4)
        r2.addWidget(b5)
        c4.lay.addLayout(r2)
        self._dns_timed = {}
        self._fill_dns()
        self.dns_msg = mklabel("", 8.6, MUTED)
        c4.lay.addWidget(self.dns_msg)
        v.addWidget(c4)

        # ── ۵) دستگاه‌های شبکه‌ی محلی ──
        c5 = Card()
        t, h = card_title(T["lan_title"], "network")
        self.btn_lan = FlatButton(T["lan_scan"], width=112, icon="search")
        self.btn_lan.clicked.connect(self._scan_lan)
        h.addWidget(self.btn_lan)
        c5.lay.addWidget(t)
        self.lan_table = QTableWidget(0, 3)
        self.lan_table.setHorizontalHeaderLabels(["IP", T["c_app"].replace(T["c_app"], "نام" if LANG == "fa" else "Name"), "MAC"])
        self.lan_table.verticalHeader().setVisible(False)
        self.lan_table.setShowGrid(False)
        self.lan_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.lan_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        lh = self.lan_table.horizontalHeader()
        lh.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        lh.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        lh.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.lan_table.setColumnWidth(0, 104)
        self.lan_table.setColumnWidth(2, 118)
        lh.setHighlightSections(False)
        self.lan_table.setCornerButtonEnabled(False)
        self.lan_table.setFixedHeight(190)
        self.lan_table.setStyleSheet(tq(f"""
            QTableWidget{{background:transparent;border:none;color:{TEXT};font-size:8.6pt;
                selection-background-color:rgba(255,255,255,26);selection-color:{TEXT};}}
            QHeaderView{{background:transparent;border:none;}}
            QHeaderView::section{{background:transparent;color:{MUTED};border:none;padding:3px 6px;font-size:8.3pt;}}
            QTableWidget::item{{padding:2px 5px;border-bottom:1px solid rgba(255,255,255,12);}}
        """ + SCROLL_QSS))
        c5.lay.addWidget(self.lan_table)
        self.lan_msg = mklabel("", 8.6, MUTED)
        c5.lay.addWidget(self.lan_msg)
        pr = QHBoxLayout()
        self.port_edit = make_edit("IP")
        self.port_edit.returnPressed.connect(self._port_scan)
        self.btn_port = FlatButton(T["ps_scan"], width=112, icon="search")
        self.btn_port.clicked.connect(self._port_scan)
        self.btn_gw = FlatButton(T["gw_open"], width=100, icon="globe")
        self.btn_gw.clicked.connect(self._open_gw)
        self.btn_port.setFixedWidth(100)
        pr.addWidget(self.port_edit, 1)
        pr.addWidget(self.btn_port)
        pr.addWidget(self.btn_gw)
        c5.lay.addLayout(pr)
        self.port_msg = mklabel("", 8.6, TEXT, rich=True)
        self.port_msg.setWordWrap(True)
        c5.lay.addWidget(self.port_msg)
        self.lan_table.itemSelectionChanged.connect(self._lan_pick)
        v.addWidget(c5)

        # ── ۶) MTR / traceroute ──
        c6 = Card()
        t, h = card_title(T["mtr_title"], "network")
        c6.lay.addWidget(t)
        mr = QHBoxLayout()
        self.mtr_edit = make_edit(T["pg_host"])
        self.mtr_edit.setText(self.cfg.get("ping_host", "1.1.1.1"))
        self.mtr_edit.returnPressed.connect(self._mtr_start)
        self.btn_mtr = FlatButton(T["mtr_start"], width=104, icon="play")
        self.btn_mtr.clicked.connect(self._mtr_start)
        mr.addWidget(self.mtr_edit, 1)
        mr.addWidget(self.btn_mtr)
        c6.lay.addLayout(mr)
        self.mtr_table = QTableWidget(0, 5)
        self.mtr_table.setHorizontalHeaderLabels(["#", "IP", T["mtr_loss"], T["mtr_avg"], T["mtr_best"]])
        self.mtr_table.verticalHeader().setVisible(False)
        self.mtr_table.setShowGrid(False)
        self.mtr_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.mtr_table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        mh = self.mtr_table.horizontalHeader()
        mh.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        for ci, wd in ((0, 30), (2, 56), (3, 66), (4, 66)):
            mh.setSectionResizeMode(ci, QHeaderView.ResizeMode.Fixed)
            self.mtr_table.setColumnWidth(ci, wd)
        mh.setHighlightSections(False)
        self.mtr_table.setCornerButtonEnabled(False)
        self.mtr_table.setFixedHeight(230)
        self.mtr_table.setStyleSheet(self.lan_table.styleSheet())
        c6.lay.addWidget(self.mtr_table)
        self.mtr_msg = mklabel("", 8.6, MUTED)
        c6.lay.addWidget(self.mtr_msg)
        v.addWidget(c6)
        self._lan_devices = []

        # ── ۶) وای‌فای ──
        c6 = Card()
        t, h = card_title(T["wf_title"], "wifi")
        self.wf_val = mklabel("", 12, TEXT, 600, rich=True)
        h.addWidget(self.wf_val)
        c6.lay.addWidget(t)
        self.wf_graph = Spark(50)
        c6.lay.addWidget(self.wf_graph)
        self.wf_info = mklabel("", 8.8, TEXT, rich=True)
        self.wf_info.setWordWrap(True)
        c6.lay.addWidget(self.wf_info)
        r = QHBoxLayout()
        self.wf_advice = mklabel("", 8.8, MUTED, rich=True)
        self.wf_advice.setWordWrap(True)
        bw = FlatButton(T["wf_suggest"], icon="search")
        bw.clicked.connect(self.nettools.fetch_wifi_advice)
        r.addWidget(bw)
        c6.lay.addLayout(r)
        c6.lay.addWidget(self.wf_advice)
        v.addWidget(c6)

        # ── ۷) اطلاعات شبکه ──
        c7 = Card()
        t, h = card_title(T["t_info"], "info")
        self.btn_info = FlatButton(T["t_check"], width=96, icon="rotate-cw")
        self.btn_info.clicked.connect(self.nettools.fetch_info)
        h.addWidget(self.btn_info)
        c7.lay.addWidget(t)
        self.info_lbl = mklabel("", 9, TEXT, rich=True)
        self.info_lbl.setWordWrap(True)
        c7.lay.addWidget(self.info_lbl)
        h2 = QHBoxLayout()
        h2.addWidget(mklabel(T["t_public"], 9, MUTED))
        h2.addStretch(1)
        self.btn_pub = FlatButton(T["t_check"], width=96, icon="globe")
        self.btn_pub.clicked.connect(self._fetch_public)
        h2.addWidget(self.btn_pub)
        c7.lay.addLayout(h2)
        self.pub_lbl = mklabel("", 9, TEXT, rich=True)
        self.pub_lbl.setWordWrap(True)
        self.pub_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        c7.lay.addWidget(self.pub_lbl)
        v.addWidget(c7)
        v.addStretch(1)
        outer.addWidget(scroll_wrap(inner))

        tester.progress.connect(self._progress)
        tester.finished.connect(self._done)
        tester.servers_ready.connect(self._servers_ready)
        nettools.info_ready.connect(self._info)
        nettools.public_ready.connect(self._public)
        nettools.dns_ready.connect(self._dns_done)
        nettools.dns_set.connect(self._dns_set)
        nettools.lan_ready.connect(self._lan_done)
        nettools.vendor_ready.connect(self._vendor)
        nettools.mtr_ready.connect(self._mtr_update)
        nettools.port_ready.connect(self._port_done)
        nettools.wifi_advice.connect(self._advice)
        self.multi.sync()
        self._prov_visibility()
        self._show_last()
        self._render_hist()

    # ── کمکی ──
    def _save_cfg(self, k, val):
        self.engine.cfg[k] = val
        self.engine.save()

    def on_show(self):
        if not self._loaded:
            self._loaded = True
            self.nettools.fetch_info()
            if self.prov.value in ("ookla", "libre"):
                self._load_servers()

    def refresh(self):
        e = self.engine
        e.multi_until = time.time() + 8
        ms = e.latency
        if ms is None:
            self.lat_val.setText(f"<span style='color:{ROSE}'>{T['offline'] if not e.online else '—'}</span>")
        else:
            self.lat_val.setText(f"<span style='color:{lat_color(e)}'>{ms:.0f}</span>"
                                 f"<span style='font-size:9pt;color:{MUTED}'> ms</span>")
        self.lat_graph.set_series([(list(e.lat_hist), AMBER)], 50)
        avg = e.avg_latency()
        loss = (e.lat_lost / e.lat_sent * 100) if e.lat_sent else 0
        parts = [e.cfg.get("ping_host", "1.1.1.1")]
        if avg:
            parts.append(f"avg {avg:.0f} ms")
        if e.jitter is not None:
            parts.append(f"{T['pg_jitter']}\u200e {e.jitter:.1f} ms")
        parts.append(f"{T['pg_loss']}\u200e {loss:.0f}%")
        self.lat_sub.setText("\u200e" + "  ·  ".join(parts))
        self.multi.sync() if len(self.multi.hosts) != len([h for h in e.cfg.get("ping_list", []) if h][:10]) else self.multi.update()
        # وای‌فای
        w = e.wifi
        if w:
            sig = w.get("signal", 0)
            col = GREEN if sig >= 65 else AMBER if sig >= 35 else ROSE
            self.wf_val.setText(f"<span style='color:{col}'>{sig}%</span>")
            rows = [f"<span style='color:{MUTED}'>SSID</span>&nbsp; {w.get('ssid', '')}"]
            if w.get("channel"):
                rows.append(f"<span style='color:{MUTED}'>{T['wf_channel']}</span>&nbsp; {w['channel']}"
                            f"  ·  {w.get('radio', '')}")
            if w.get("rx"):
                rows.append(f"<span style='color:{MUTED}'>{T['wf_rate']}</span>&nbsp; ↓ {w['rx']} Mbps  ↑ {w.get('tx', '')} Mbps")
            self.wf_info.setText("\u200e" + "<br>".join(rows))
        else:
            self.wf_val.setText("")
            self.wf_info.setText(T["wf_none"])
        self.wf_graph.set_series([(list(e.wifi_hist), TEAL)], 100)

    # ── پینگ ──
    def _set_host(self):
        h = self.host_edit.text().strip()
        if h:
            self._save_cfg("ping_host", h)
            self.engine.lat_hist.extend([0.0] * 0)
            self.engine.samples.clear()

    def _preset(self, val):
        self.host_edit.setText(val)
        self._set_host()

    def _set_mode(self, val):
        self._save_cfg("ping_mode", val)

    def _multi_add(self):
        h = self.add_edit.text().strip()
        lst = list(self.engine.cfg.get("ping_list", []))
        if h and h not in lst and len(lst) < 10:
            lst.append(h)
            self._save_cfg("ping_list", lst)
            self.add_edit.clear()
            self.multi.sync()

    def _multi_remove(self, h):
        lst = [x for x in self.engine.cfg.get("ping_list", []) if x != h]
        self._save_cfg("ping_list", lst)
        self.engine.multi.pop(h, None)
        self.multi.sync()

    # ── تست سرعت ──
    def _prov_visibility(self):
        p = self.prov.value
        self.region_box.setVisible(p == "ookla")
        self.search_box.setVisible(p == "ookla" and self.region.value == "search")
        self.url_edit.setVisible(p == "custom")
        self.srv_list.setVisible(p in ("ookla", "libre"))
        self.srv_label.setVisible(p in ("ookla", "libre"))
        srv = self.cfg.get("speed_server")
        self.srv_label.setText(f"{T['sp_server']}: {srv['label']}" if srv and srv.get("provider") == p else T["sp_none"])

    def _prov_changed(self, val):
        self._save_cfg("speed_provider", val)
        self._prov_visibility()
        if val in ("ookla", "libre"):
            self._load_servers()

    def _region_changed(self, *_):
        self._prov_visibility()
        if self.region.value != "search":
            self._load_servers()

    def _load_servers(self, query=""):
        p = self.prov.value
        if p == "libre":
            kind = "libre"
        else:
            kind = {"near": "ookla_near", "iran": "ookla_iran", "search": "ookla_search"}[self.region.value]
        self._srv_req = (kind, query)
        self.srv_list.clear()
        self.srv_list.addItem(T["sp_loading"])
        self.tester.fetch_servers(kind, query)

    def _search_servers(self):
        q = self.srv_edit.text().strip()
        if q:
            self._load_servers(q)

    def _city(self, city):
        self.srv_edit.setText(city)
        self._load_servers(city)

    def _servers_ready(self, res):
        if self._srv_req != (res["kind"], res["query"]):
            return
        self.srv_list.clear()
        self._servers = res["list"]
        if res["err"]:
            self.srv_list.addItem(f"{T['t_fail']}: {res['err']}")
            return
        if not res["list"]:
            self.srv_list.addItem(T["sp_nolist"])
            return
        cur = self.cfg.get("speed_server")
        for s in res["list"]:
            it = QListWidgetItem(s["label"])
            it.setData(Qt.ItemDataRole.UserRole, s)
            self.srv_list.addItem(it)
            if cur and cur.get("label") == s["label"]:
                self.srv_list.setCurrentItem(it)

    def _server_picked(self, item):
        s = item.data(Qt.ItemDataRole.UserRole)
        if s:
            self._save_cfg("speed_server", s)
            self._prov_visibility()

    def _start_speed(self):
        if self.tester.running:
            return
        p = self.prov.value
        srv = self.cfg.get("speed_server")
        if p in ("ookla", "libre"):
            if not srv or srv.get("provider") != p:
                if self._servers:
                    srv = self._servers[0]
                    self._save_cfg("speed_server", srv)
                    self._prov_visibility()
                else:
                    self.speed_sub.set_segments([("ban", ROSE, T["sp_none"])])
                    return
        self.btn_speed.set_text(T["t_running"])
        self.speed_sub.set_segments([])
        self._live = {"dl": None, "ul": None}
        self._render_speed(None, None, None, None)
        self.tester.start(p, srv, self.cfg.get("speed_url", ""), self.cfg.get("speed_secs", 7))

    def _progress(self, phase, val):
        if phase == "ping":
            self._live["ping"] = val
        else:
            self._live[phase] = val
        self._render_speed(self._live.get("dl"), self._live.get("ul"), self._live.get("ping"), None)

    def _done(self, res):
        self.btn_speed.set_text(T["t_start"])
        if res.get("dl") is None:
            self.speed_res.set_segments([("ban", ROSE, T["t_fail"])])
            self.speed_sub.set_segments([(None, MUTED, res.get("err", "")[:60])])
            return
        self._render_speed(res["dl"], res.get("ul"), res.get("ping"), res.get("jitter"))
        self._show_last()
        self._render_hist()

    def _render_speed(self, dl, ul, ping, jitter):
        d = f"{dl:.1f}" if dl is not None else "—"
        u = f"{ul:.1f}" if ul is not None else "—"
        self.speed_res.set_segments([("arrow-down", TEAL, f"{d} Mbps"), ("arrow-up", VIOLET, f"{u} Mbps")])
        segs = []
        if ping is not None:
            segs.append(("zap", AMBER, f"{ping:.0f} ms"))
        if jitter is not None:
            segs.append((None, MUTED, f"{T['sp_jitter']}\u200e {jitter:.1f} ms"))
        if segs:
            self.speed_sub.set_segments(segs)

    def _show_last(self):
        sp = self.engine.data.get("speed") or []
        if sp:
            r = sp[-1]
            self._render_speed(r.get("dl"), r.get("ul"), r.get("ping"), r.get("jitter"))
            when = rtl(f"{T['t_last']}: {fmt_date(datetime.date.fromtimestamp(r['t']).isoformat(), embed=False)}"
                       f"  {time.strftime('%H:%M', time.localtime(r['t']))}")
            segs = list(self.speed_sub.segs) + [(None, MUTED, when + "  " + (r.get("server") or "")[:30])]
            self.speed_sub.set_segments(segs)

    def _render_hist(self):
        sp = (self.engine.data.get("speed") or [])[-20:]
        dl = [float(r.get("dl") or 0) for r in sp]
        ul = [float(r.get("ul") or 0) for r in sp]
        while len(dl) < 2:
            dl.insert(0, 0.0)
            ul.insert(0, 0.0)
        self.sp_hist.set_series([(ul, VIOLET), (dl, TEAL)], 10)

    # ── DNS ──
    def _fill_dns(self, res=None):
        """فهرست DNS: همیشه نمایش داده می‌شود؛ بعد از اندازه‌گیری مرتب و رنگی می‌شود."""
        cur = None
        it0 = self.dns_list.currentItem()
        if it0 and it0.data(Qt.ItemDataRole.UserRole):
            cur = it0.data(Qt.ItemDataRole.UserRole)[0]
        self.dns_list.clear()
        servers = dns_servers(self.engine.cfg)
        sec = {ip: s for _, ip, s in servers}
        names = {ip: n for n, ip, _ in servers}
        if res is not None:
            self._dns_timed = {ip: ms for _, ip, ms in res}
            rows = [(names.get(ip, n), ip, ms) for n, ip, ms in res if ip in sec]
        else:
            order = sorted(servers, key=lambda s: (self._dns_timed.get(s[1]) is None, self._dns_timed.get(s[1]) or 0))
            rows = [(n, ip, self._dns_timed.get(ip)) for n, ip, _ in (order if self._dns_timed else servers)]
        for name, ip, ms in rows:
            if ip in self._dns_timed or res is not None:
                txt = f"{name}   {ip}   —   " + (f"{ms:.0f} ms" if ms is not None else "timeout")
            else:
                txt = f"{name}   {ip}" + (f"   ·   {sec[ip]}" if sec.get(ip) else "")
            it = QListWidgetItem("\u200e" + txt)
            it.setData(Qt.ItemDataRole.UserRole, (ip, sec.get(ip, "")))
            it.setForeground(QColor(MUTED if ms is None else GREEN if ms < 60 else AMBER if ms < 150 else ROSE)
                             if (ms is not None or ip in self._dns_timed or res is not None) else QColor(TEXT))
            self.dns_list.addItem(it)
        row = next((i for i in range(self.dns_list.count())
                    if self.dns_list.item(i).data(Qt.ItemDataRole.UserRole)[0] == cur), 0)
        if self.dns_list.count():
            self.dns_list.setCurrentRow(row)

    def _run_dns(self):
        self.btn_dns.set_text(T["t_running"])
        self.nettools.dns_bench(dns_servers(self.engine.cfg))

    def _dns_done(self, res):
        self.btn_dns.set_text(T["dns_run"])
        self._fill_dns(res)

    def _dns_add(self):
        dlg = DnsDialog()
        with self.host.modal():
            ok = dlg.exec() == QDialog.DialogCode.Accepted
        if not ok:
            return
        name, a, b = dlg.result_dns()
        c = self.engine.cfg
        if any(a == x[1] for x in dns_servers(c)):
            self.dns_msg.setText(T["dns_dup"])
            return
        c["dns_hidden"] = [x for x in c.get("dns_hidden", []) if x != a]
        c["dns_custom"] = list(c.get("dns_custom", [])) + [[name, a, b]]
        self.engine.save()
        self._fill_dns()
        self.dns_msg.setText("")

    def _dns_del(self):
        it = self.dns_list.currentItem()
        if not it or not it.data(Qt.ItemDataRole.UserRole):
            self.dns_msg.setText(T["dns_none_sel"])
            return
        ip = it.data(Qt.ItemDataRole.UserRole)[0]
        c = self.engine.cfg
        if any(x[1] == ip for x in c.get("dns_custom", [])):
            c["dns_custom"] = [x for x in c["dns_custom"] if x[1] != ip]
        else:
            c["dns_hidden"] = list(c.get("dns_hidden", [])) + [ip]
        self._dns_timed.pop(ip, None)
        self.engine.save()
        self._fill_dns()
        self.dns_msg.setText("")

    def _dns_reset_list(self):
        c = self.engine.cfg
        c["dns_hidden"], c["dns_custom"] = [], []
        self.engine.save()
        self._fill_dns()

    def _apply_dns(self):
        it = self.dns_list.currentItem()
        if not it or not it.data(Qt.ItemDataRole.UserRole):
            return
        ip, sec = it.data(Qt.ItemDataRole.UserRole)
        self.dns_msg.setText(T["t_running"])
        self.nettools.set_dns(ip, sec)

    def _dns_set(self, ok):
        self.dns_msg.setText(T["dns_ok"] if ok else T["dns_fail"])

    # ── شبکه‌ی محلی ──
    def _grp_changed(self, val):
        c = self.engine.cfg
        if c.get("ping_group", "custom") == "custom":
            c["ping_list_custom"] = list(c.get("ping_list", []))
        c["ping_group"] = val
        c["ping_list"] = list(c.get("ping_list_custom", [])) if val == "custom" else list(PING_GROUPS[val])
        self.engine.multi.clear()
        self.engine.save()
        self.multi.sync()

    def _open_gw(self):
        gw = default_gateway()
        if gw:
            QDesktopServices.openUrl(QUrl("http://" + gw))
        else:
            self.lan_msg.setText(T["gw_none"])

    def _lan_pick(self):
        row = self.lan_table.currentRow()
        if 0 <= row < len(self._lan_devices):
            self.port_edit.setText(self._lan_devices[row]["ip"])

    def _port_scan(self):
        ip = self.port_edit.text().strip()
        if not ip:
            return
        self.btn_port.set_text(T["lan_scanning"])
        self.port_msg.setText("")
        self.nettools.port_scan(ip)

    def _port_done(self, res):
        self.btn_port.set_text(T["ps_scan"])
        if res.get("err"):
            self.port_msg.setText(f"<span style='color:{ROSE}'>{T['ps_private']}</span>")
            return
        op = res.get("open") or []
        if not op:
            self.port_msg.setText(f"{res['ip']}: {T['ps_none']}")
            return
        self.port_msg.setText(f"<b>{res['ip']}</b> — " + " &nbsp;·&nbsp; ".join(
            f"<span style='color:{TEAL}'>{p}</span> {n}" for p, n in op))

    def _mtr_start(self):
        host = self.mtr_edit.text().strip()
        if not host:
            return
        self.btn_mtr.set_text(T["t_running"])
        self.mtr_msg.setText("")
        self.nettools.mtr(host)

    def _mtr_update(self, res):
        if res.get("done"):
            self.btn_mtr.set_text(T["mtr_start"])
        if res.get("err"):
            self.mtr_msg.setText(T["mtr_dns"])
            return
        hops = res.get("hops", [])
        t = self.mtr_table
        t.setRowCount(len(hops))
        for i, hp in enumerate(hops):
            sent = max(1, hp["sent"])
            got = sent - hp["lost"]
            loss = 100.0 * hp["lost"] / sent
            avg = hp["sum"] / got if got else None
            col = MUTED if avg is None else GREEN if avg < 60 else AMBER if avg < 150 else ROSE
            vals = [str(hp["ttl"]), hp["ip"] or "*", f"{loss:.0f}%", f"{avg:.0f} ms" if avg is not None else "—",
                    f"{hp['best']:.0f} ms" if hp["best"] is not None else "—"]
            for c, txt in enumerate(vals):
                it = t.item(i, c)
                if it is None:
                    it = QTableWidgetItem()
                    t.setItem(i, c, it)
                it.setText(txt)
                it.setForeground(QColor(ROSE if (c == 2 and loss >= 20) else col if c >= 3 else TEXT if c < 2 else MUTED))
            t.setRowHeight(i, 24)
        self.mtr_msg.setText(f"{res.get('host', '')} → {res.get('ip', '')} · {len(hops)} {T['mtr_hops']}")

    def _scan_lan(self):
        self.btn_lan.set_text(T["lan_scanning"])
        self.lan_msg.setText("")
        self.nettools.lan_scan(self.engine.data.get("known_dev", []))

    def _lan_done(self, res):
        self.btn_lan.set_text(T["lan_scan"])
        devs = res.get("list", [])
        self._lan_devices = devs
        t = self.lan_table
        t.setRowCount(len(devs))
        if not devs:
            self.lan_msg.setText(T["lan_none"])
        known = self.engine.data.setdefault("known_dev", [])
        new_found = 0
        for i, d in enumerate(devs):
            tags = []
            if d["me"]:
                tags.append(T["lan_this"])
            if d["gw"]:
                tags.append(T["lan_gw"])
            if d["rand"]:
                tags.append(T["lan_rand"])
            if d["new"]:
                tags.append(T["lan_new"])
                new_found += 1
            name = d["host"] or d["vendor"] or ""
            if tags:
                name = (name + "  " if name else "") + "[" + " · ".join(tags) + "]"
            for c, txt in enumerate((d["ip"], name, d["mac"])):
                it = QTableWidgetItem(txt)
                it.setForeground(QColor(AMBER if (d["new"] and c == 1) else TEXT if c < 2 else MUTED))
                t.setItem(i, c, it)
            t.setRowHeight(i, 26)
            if d["mac"] and d["mac"] not in known:
                known.append(d["mac"])
        del known[:-300]
        self.engine.save()
        if devs:
            self.lan_msg.setText(f"{len(devs)} • " + (f"{T['lan_new']}: {new_found}" if new_found else ""))

    def _vendor(self, mac, vendor):
        for i, d in enumerate(self._lan_devices):
            if d["mac"] == mac:
                d["vendor"] = vendor
                it = self.lan_table.item(i, 1)
                if it is not None and not d["host"]:
                    tags = it.text().split("[")[1] if "[" in it.text() else ""
                    it.setText(vendor + ("  [" + tags if tags else ""))

    def _advice(self, res):
        if not res:
            self.wf_advice.setText(T["wf_none"])
            return
        ch, crowd, total = res
        self.wf_advice.setText(f"\u200e{T['wf_suggest']} (2.4 GHz): <b style='color:{TEAL}'>{ch}</b>"
                               f"  ·  {crowd}/{total} AP")

    # ── اطلاعات شبکه ──
    def _info(self, out):
        lines = []
        for name, ip, speed in out.get("adapters", [])[:5]:
            sp = f"  ·  {speed} Mbps" if speed else ""
            lines.append(f"<span style='color:{MUTED}'>{name[:22]}</span>&nbsp; {ip}{sp}")
        self.info_lbl.setText("\u200e" + "<br>".join(lines) if lines else T["t_none"])

    def _fetch_public(self):
        self.pub_lbl.setText(T["t_checking"])
        self.nettools.fetch_public()

    def _public(self, out):
        if out.get("err") or not out.get("ip"):
            self.pub_lbl.setText(f"<span style='color:{ROSE}'>{T['t_fail']}</span>")
            return
        extra = " · ".join(x for x in (out.get("country"), out.get("city"), out.get("isp")) if x)
        self.pub_lbl.setText(f"\u200e<b>{out['ip']}</b>" + (f"<br><span style='color:{MUTED}'>{extra}</span>" if extra else ""))
