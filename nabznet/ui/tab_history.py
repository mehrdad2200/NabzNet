"""تب تاریخچه."""
from pathlib import Path

from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtWidgets import QFileDialog, QGridLayout, QHBoxLayout, QVBoxLayout, QWidget

from nabznet.i18n import LANG, T
from nabznet.theme import GREEN, MUTED, ROSE, TEAL, TEXT, VIOLET
from nabznet.ui.widgets import BarChart, Chip, FlatButton, HeatMap, Seg, ShareBars, mklabel
from nabznet.utils import fmt_bytes, fmt_date, log, rtl


class HistoryTab(QWidget):
    def __init__(self, engine, host):
        super().__init__()
        self.engine, self.host = engine, host
        self._n = 0
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(10)

        top = QHBoxLayout()
        self.seg = Seg([(7, T["h_7"]), (14, T["h_14"]), (30, T["h_30"]), (0, T["h_hours"])], 7, 62)
        self.seg.changed.connect(lambda *_: self.refresh(force=True))
        top.addWidget(self.seg)
        top.addStretch(1)
        v.addLayout(top)
        self.title = mklabel("", 9, MUTED)
        v.addWidget(self.title)
        self.chart = BarChart(150)
        v.addWidget(self.chart)

        grid = QGridLayout()
        grid.setSpacing(8)
        self.c_total = Chip(T["h_total"])
        self.c_avg = Chip(T["h_avg"])
        self.c_vs = Chip(T["h_vs"])
        self.c_rec = Chip(T["h_records"])
        grid.addWidget(self.c_total, 0, 0)
        grid.addWidget(self.c_avg, 0, 1)
        grid.addWidget(self.c_vs, 1, 0)
        grid.addWidget(self.c_rec, 1, 1)
        v.addLayout(grid)

        v.addWidget(mklabel(T["h_heat"], 10, TEXT, 600))
        self.heat = HeatMap()
        v.addWidget(self.heat)

        v.addWidget(mklabel(T["h_top"], 10.5, TEXT, 600))
        self.topbars = ShareBars(6)
        v.addWidget(self.topbars)
        v.addWidget(mklabel(T["cv_dom"], 10.5, TEXT, 600))
        self.domsbars = ShareBars(6)
        v.addWidget(self.domsbars)
        self.none = mklabel(T["h_none"], 9, MUTED, align=Qt.AlignmentFlag.AlignCenter)
        v.addWidget(self.none)

        self.btn = FlatButton(T["h_export"], icon="download")
        self.btn.clicked.connect(self._export)
        v.addWidget(self.btn)
        v.addStretch(1)

    def refresh(self, force=False):
        self._n += 1
        if not force and self._n % 2:
            return
        e = self.engine
        n = self.seg.value
        if n == 0:
            hrs = e.data["hours"]
            items = [(str(h), hrs[h][0], hrs[h][1], f"{h:02d}:00") for h in range(24)]
            self.chart.set_items(items, 3)
            self.title.setText(T["h_hours_today"])
            tot_d = sum(x[0] for x in hrs)
            tot_u = sum(x[1] for x in hrs)
            days, top_n = 1, 1
        else:
            ser = e.series(n)
            items = [(fmt_date(iso, True), d, u, fmt_date(iso)) for iso, d, u in ser]
            self.chart.set_items(items, 1 if n == 7 else 2 if n == 14 else 3)
            self.title.setText(rtl(f"{fmt_date(ser[0][0], embed=False)} {T['to']} {fmt_date(ser[-1][0], embed=False)}"))
            tot_d = sum(x[1] for x in ser)
            tot_u = sum(x[2] for x in ser)
            days, top_n = n, n
        self.c_total.set_segments([("arrow-down", TEAL, fmt_bytes(tot_d)), ("arrow-up", VIOLET, fmt_bytes(tot_u))])
        self.c_avg.set_value(fmt_bytes((tot_d + tot_u) / days) if n else fmt_bytes(tot_d + tot_u))
        if n:
            ser2 = e.series(2 * n)
            prev = sum(x[1] + x[2] for x in ser2[:n])
            cur = tot_d + tot_u
            if prev > 0:
                pct = (cur - prev) / prev * 100
                col = ROSE if pct > 0 else GREEN
                self.c_vs.set_segments([("arrow-up" if pct > 0 else "arrow-down", col, f"{abs(pct):.0f}%")])
            else:
                self.c_vs.set_segments([(None, MUTED, "—")])
        else:
            self.c_vs.set_segments([(None, MUTED, "—")])
        rec = e.records()
        parts = []
        if rec["day"][1]:
            parts.append((None, TEXT, f"{fmt_date(rec['day'][0], embed=False)}  {fmt_bytes(rec['day'][1])}"))
        self.c_rec.set_segments(parts or [(None, MUTED, "—")])
        self.c_rec.t.setText(("\u200f" if LANG == "fa" else "") + T["h_busiest"])
        self.heat.set_matrix(e.heatmap(4))
        apps = e.top_apps(top_n)
        self.topbars.set_items([(a[0], a[1] + a[2], fmt_bytes(a[1] + a[2]), TEAL if a[1] >= a[2] else VIOLET)
                                for a in apps])
        doms = e.top_domains(top_n, 6)
        self.domsbars.set_items([(T["lan"] if k == "__lan__" else k, d + u, fmt_bytes(d + u),
                                  TEAL if d >= u else VIOLET) for k, d, u in doms])
        self.none.setVisible(not apps and not doms)

    def _export(self):
        n = self.seg.value or 30
        default = str(Path.home() / "Documents" / "nabznet_usage.csv")
        with self.host.modal():
            path, _ = QFileDialog.getSaveFileName(None, T["h_export"], default, "CSV (*.csv)")
        if not path:
            return
        try:
            self.engine.export_csv(path, n)
            self.btn.set_text(T["h_saved"] + "  ✓")
        except Exception as ex:
            log(f"export failed: {ex}")
            self.btn.set_text(T["t_fail"])
        QTimer.singleShot(2200, lambda: self.btn.set_text(T["h_export"]))
