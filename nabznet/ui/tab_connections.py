"""تب اتصال‌ها (جدول، دامنه‌ها، نقشه)."""
from PyQt6.QtCore import QSize, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QIcon
from PyQt6.QtWidgets import (
    QAbstractItemView, QApplication, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
    QTableWidget, QTableWidgetItem, QToolTip, QVBoxLayout, QWidget)

from nabznet.config import STATES
from nabznet.geo import GeoCache
from nabznet.i18n import LANG, T
from nabznet.theme import MUTED, TEAL, TEXT, VIOLET, tq
from nabznet.ui.floating import MapWidget
from nabznet.ui.widgets import (
    Card, EDIT_QSS, FlatButton, SCROLL_QSS, Seg, add_act, make_menu, mklabel)
from nabznet.utils import fmt_bytes, is_private_ip


class ConnectionsTab(QWidget):
    ip_block = pyqtSignal(str)

    def __init__(self, engine, host):
        super().__init__()
        self.engine, self.host = engine, host
        self.filter_key = None
        self.filter_name = ""
        self._sig = None

        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(8)
        self.search = QLineEdit()
        self.search.setPlaceholderText(T["search"])
        self.search.setStyleSheet(tq(EDIT_QSS))
        self.search.setClearButtonEnabled(True)
        if LANG == "fa":
            self.search.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.search.textChanged.connect(lambda *_: self.refresh(force=True))
        v.addWidget(self.search)

        r = QHBoxLayout()
        self.view = Seg([("conn", T["cv_conn"]), ("dom", T["cv_dom"]), ("map", T["cv_map"])], "conn", 62)
        self.view.changed.connect(self._on_view)
        r.addWidget(self.view)
        self.seg = Seg([("live", T["c_live"]), ("listen", T["c_listen"]), ("all", T["c_all"])], "live", 54)
        self.seg.changed.connect(lambda *_: self.refresh(force=True))
        self.chip = FlatButton("", width=170)
        self.chip.clicked.connect(self.clear_filter)
        self.chip.hide()
        self.count_lbl = mklabel("", 9, MUTED)
        r.addWidget(self.seg)
        r.addWidget(self.chip)
        r.addStretch(1)
        r.addWidget(self.count_lbl)
        v.addLayout(r)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels([T["c_app"], T["c_proto"], T["c_remote"], T["c_country"], T["c_state"]])
        self.table.setIconSize(QSize(21, 14))
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        hh.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        hh.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(0, 88)
        self.table.setColumnWidth(1, 46)
        self.table.setColumnWidth(3, 64)
        self.table.setColumnWidth(4, 84)
        hh.setHighlightSections(False)
        hh.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.table.setCornerButtonEnabled(False)
        self.table.setStyleSheet(tq(f"""
            QTableWidget{{background:transparent;border:none;color:{TEXT};font-size:8.8pt;
                selection-background-color:rgba(255,255,255,26);selection-color:{TEXT};}}
            QHeaderView{{background:transparent;border:none;}}
            QHeaderView::section{{background:transparent;color:{MUTED};border:none;padding:4px 6px;font-size:8.5pt;}}
            QTableCornerButton::section{{background:transparent;border:none;}}
            QTableWidget::item{{padding:2px 6px;border-bottom:1px solid rgba(255,255,255,12);}}
        """ + SCROLL_QSS))
        self.table.cellDoubleClicked.connect(self._copy)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._ctx)
        v.addWidget(self.table, 1)
        self._ips = []
        self._hosts = []

        # نوار جزئیات سرور مقصد (کشور، شهر، ارائه‌دهنده)
        self.detail = Card()
        self.detail.lay.setContentsMargins(10, 8, 10, 8)
        self.detail.lay.setSpacing(2)
        dh = QHBoxLayout()
        dh.setSpacing(8)
        self.d_flag = QLabel()
        self.d_flag.setFixedWidth(26)
        self.d_flag.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
        self.d_text = QLabel(T["c_sel"])
        self.d_text.setWordWrap(True)
        self.d_text.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.d_text.setStyleSheet(f"color:{TEXT};font-size:8.6pt;")
        dh.addWidget(self.d_flag)
        dh.addWidget(self.d_text, 1)
        self.detail.lay.addLayout(dh)
        v.addWidget(self.detail)
        self.table.itemSelectionChanged.connect(self._show_detail)

        self._dsig = None
        self.dtable = QTableWidget(0, 4)
        self.dtable.setHorizontalHeaderLabels([T["d_domain"], T["d_down"], T["d_up"], T["d_total"]])
        self.dtable.verticalHeader().setVisible(False)
        self.dtable.setShowGrid(False)
        self.dtable.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.dtable.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.dtable.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        dh = self.dtable.horizontalHeader()
        dh.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for c in (1, 2, 3):
            dh.setSectionResizeMode(c, QHeaderView.ResizeMode.Fixed)
            self.dtable.setColumnWidth(c, 74)
        dh.setHighlightSections(False)
        dh.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.dtable.setCornerButtonEnabled(False)
        self.dtable.setStyleSheet(self.table.styleSheet())
        self.dtable.hide()
        v.addWidget(self.dtable, 1)

        self.map_box = QWidget()
        mv = QVBoxLayout(self.map_box)
        mv.setContentsMargins(0, 0, 0, 0)
        mv.setSpacing(6)
        self.mapw = MapWidget(engine)
        mv.addWidget(self.mapw, 1)
        self.map_info = mklabel("", 8.8, TEXT, rich=True)
        self.map_info.setWordWrap(True)
        mv.addWidget(self.map_info)
        self.map_box.hide()
        v.addWidget(self.map_box, 1)

    def _on_view(self, *_):
        val = self.view.value
        dom, mp = val == "dom", val == "map"
        self.table.setVisible(val == "conn")
        self.detail.setVisible(val == "conn")
        self.dtable.setVisible(dom)
        self.map_box.setVisible(mp)
        self.seg.setVisible(val == "conn")
        self.chip.setVisible(val == "conn" and self.filter_key is not None)
        self.refresh(force=True)

    def _refresh_map(self):
        e = self.engine
        agg, byc = {}, {}
        for ip, (d, u) in e.map_ips.items():
            g = e.geo.mem.get(ip)
            gd = g["d"] if g else None
            if not gd:
                continue
            b = d + u
            cc = gd.get("cc") or "—"
            c = byc.setdefault(cc, [gd.get("country") or cc, 0])
            c[1] += b
            if gd.get("lat") is None or gd.get("lon") is None:
                continue
            key = (round(float(gd["lat"]), 1), round(float(gd["lon"]), 1))
            a = agg.setdefault(key, [0, gd.get("city") or gd.get("country") or cc, cc])
            a[0] += b
        marks = [((lon + 180.0) / 360.0, (90.0 - lat) / 180.0, a[0], f"{a[1]} ({a[2]}) · {fmt_bytes(a[0])}")
                 for (lat, lon), a in agg.items()]
        self.mapw.set_marks(marks)
        top = sorted(byc.values(), key=lambda x: -x[1])[:6]
        self.map_info.setText(" &nbsp;·&nbsp; ".join(f"<b>{n}</b> {fmt_bytes(b)}" for n, b in top) if top
                              else T["map_empty"])

    def _refresh_domains(self, force=False):
        e = self.engine
        q = self.search.text().strip().lower()
        lan = T["lan"]
        rows = sorted(((lan if k == "__lan__" else k, v[0], v[1]) for k, v in e.data["domains"].items()),
                      key=lambda r: -(r[1] + r[2]))
        if q:
            rows = [r for r in rows if q in r[0].lower()]
        rows = rows[:200]
        sig = hash(tuple((r[0], int(r[1]) >> 14, int(r[2]) >> 14) for r in rows))
        if sig == self._dsig and not force:
            return
        self._dsig = sig
        self.count_lbl.setText(str(len(rows)))
        t = self.dtable
        t.setUpdatesEnabled(False)
        sb = t.verticalScrollBar().value()
        t.setRowCount(len(rows))
        for i, (name, d, u) in enumerate(rows):
            vals = [name, fmt_bytes(d), fmt_bytes(u), fmt_bytes(d + u)]
            for c, txt in enumerate(vals):
                it = t.item(i, c)
                if it is None:
                    it = QTableWidgetItem()
                    t.setItem(i, c, it)
                it.setText(txt)
                it.setForeground(QColor(TEXT if c in (0, 3) else TEAL if c == 1 else VIOLET))
            t.setRowHeight(i, 28)
        t.verticalScrollBar().setValue(sb)
        t.setUpdatesEnabled(True)

    def set_filter(self, key, name):
        self.view.set_value("conn")
        self.table.show()
        self.dtable.hide()
        self.seg.show()
        self.filter_key, self.filter_name = key, name
        self.chip.set_text(f"✕  {name[:18]}")
        self.chip.show()
        self.refresh(force=True)

    def clear_filter(self):
        self.filter_key = None
        self.chip.hide()
        self.refresh(force=True)

    def _ctx(self, pos):
        row = self.table.rowAt(pos.y())
        if not (0 <= row < len(self._ips)) or not self._ips[row]:
            return
        ip = self._ips[row]
        m = make_menu()
        add_act(m, "copy", T["c_copy_ip"], lambda: QApplication.clipboard().setText(ip))
        if not is_private_ip(ip):
            add_act(m, "ban", T["ip_block"] + f"  {ip}", lambda: self.ip_block.emit(ip))
        m.exec(self.table.viewport().mapToGlobal(pos))

    def _geo_text(self, ip, host):
        """(کشور, خطوط توضیح) برای یک IP"""
        e = self.engine
        if not ip:
            return None, []
        if is_private_ip(ip):
            return None, [ip, T["lan"]]
        g = e.geo.get(ip) if e.geo.enabled else None
        lines = GeoCache.describe(ip, host, g)
        if e.geo.enabled and g is None:
            lines.append(T["c_wait"])
        elif g is not None and not g:
            lines.append(T["c_nogeo"])
        return (g or {}).get("cc"), lines

    def _show_detail(self):
        row = self.table.currentRow()
        if not (0 <= row < len(self._ips)) or not self._ips[row]:
            self.d_text.setText(T["c_sel"])
            self.d_flag.clear()
            return
        cc, lines = self._geo_text(self._ips[row], self._hosts[row])
        self.d_text.setText("\n".join("\u200e" + x for x in lines))
        pm = self.engine.geo.flag_pixmap(cc) if cc else None
        if pm is not None:
            self.d_flag.setPixmap(pm)
        else:
            self.d_flag.clear()

    def _copy(self, row, col):
        if 0 <= row < len(self._ips) and self._ips[row]:
            QApplication.clipboard().setText(self._ips[row])
            QToolTip.showText(QApplication.cursor().pos(), T["c_copied"], self)

    def refresh(self, force=False):
        if self.view.value == "dom":
            return self._refresh_domains(force)
        if self.view.value == "map":
            return self._refresh_map()
        e = self.engine
        q = self.search.text().strip().lower()
        mode = self.seg.value
        rows = []
        for pid, proto, lip, lport, rip, rport, status in e.conns:
            if mode == "live" and not rip:
                continue
            if mode == "listen" and (rip or status not in ("LISTEN", "NONE")):
                continue
            if rip and (rip.startswith("127.") or rip == "::1"):
                continue
            key, name, _ = e.proc_info(pid)
            if self.filter_key and key != self.filter_key:
                continue
            host = e.host_for(rip) if rip else ""
            g = e.geo.get(rip) if (rip and e.geo.enabled and not is_private_ip(rip)) else None
            ginfo = " ".join(str(x) for x in (g or {}).values()).lower()
            if q and q not in name.lower() and q not in rip and q not in host.lower() and q not in ginfo:
                continue
            remote = f"{rip}:{rport}" if rip else f"*:{lport}"
            st = "UDP" if proto == "UDP" and not rip else STATES.get(status, (status or "").title())
            if not rip:
                gk = ""
            elif is_private_ip(rip):
                gk = "LAN"
            elif g is None:
                gk = "…" if e.geo.enabled else ""
            else:
                gk = (g.get("cc") or "—") + "|" + (g.get("city") or "")
            rows.append((name.lower(), name, proto, remote, host, st, rip, gk))
        rows.sort()
        rows = rows[:300]
        sig = hash(tuple(rows))
        if sig == self._sig and not force:
            return
        self._sig = sig
        self.count_lbl.setText(str(len(rows)))
        self._ips = [r[6] for r in rows]
        self._hosts = [r[4] for r in rows]
        t = self.table
        t.setUpdatesEnabled(False)
        sb = t.verticalScrollBar().value()
        t.setRowCount(len(rows))
        for i, (_, name, proto, remote, host, st, rip, gk) in enumerate(rows):
            cc, lines = self._geo_text(rip, host)
            tip = "\n".join(lines)
            ctext = gk.split("|")[0] if gk else ""
            vals = [name, proto, remote, ctext, st]
            for c, txt in enumerate(vals):
                it = t.item(i, c)
                if it is None:
                    it = QTableWidgetItem()
                    t.setItem(i, c, it)
                it.setText(txt)
                it.setToolTip(tip if c in (2, 3) and rip else "")
                if c == 3:
                    pm = e.geo.flag_pixmap(cc) if cc else None
                    it.setIcon(QIcon(pm) if pm is not None else QIcon())
                it.setForeground(QColor(TEAL if (c == 4 and st == "Connected") else
                                        TEXT if c < 3 else MUTED))
            t.setRowHeight(i, 28)
        t.verticalScrollBar().setValue(sb)
        t.setUpdatesEnabled(True)
        self._show_detail()
