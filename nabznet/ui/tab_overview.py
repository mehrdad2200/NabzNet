"""تب نمای کلی."""
import time

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QGridLayout, QHBoxLayout, QVBoxLayout, QWidget

from nabznet.config import GB
from nabznet.i18n import LANG, T
from nabznet.theme import AMBER, MUTED, ROSE, TEAL, TEXT, VIOLET, lat_color
from nabznet.ui.widgets import Chip, ProgressBar, ShareBars, Spark, StatLine, SvgIcon, mklabel
from nabznet.utils import fmt_bytes, fmt_duration, fmt_rate, split_rate


class OverviewTab(QWidget):
    def __init__(self, engine, host):
        super().__init__()
        self.engine, self.host = engine, host
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(10)

        cards = QHBoxLayout()
        cards.setSpacing(14)
        self.down_lbl = self._card(cards, "arrow-down", T["down"], TEAL)
        self.up_lbl = self._card(cards, "arrow-up", T["up"], VIOLET)
        v.addLayout(cards)

        self.spark = Spark(66)
        v.addWidget(self.spark)

        tr = QHBoxLayout()
        tr.addWidget(mklabel(T["today"], 9, MUTED))
        tr.addStretch(1)
        self.today_lbl = StatLine(9.6, True, "right")
        tr.addWidget(self.today_lbl, 1)
        v.addLayout(tr)

        self.quota_box = QWidget()
        qv = QVBoxLayout(self.quota_box)
        qv.setContentsMargins(0, 0, 0, 0)
        qv.setSpacing(4)
        self.q_wrap, self.q_name, self.q_val, self.q_bar = [], [], [], []
        for _ in range(3):
            w = QWidget()
            wv = QVBoxLayout(w)
            wv.setContentsMargins(0, 0, 0, 0)
            wv.setSpacing(3)
            hr = QHBoxLayout()
            nm = mklabel("", 8.5, MUTED)
            vl = mklabel("", 8.5, TEXT, rich=True, align=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            hr.addWidget(nm)
            hr.addStretch(1)
            hr.addWidget(vl)
            bar = ProgressBar()
            wv.addLayout(hr)
            wv.addWidget(bar)
            qv.addWidget(w)
            self.q_wrap.append(w)
            self.q_name.append(nm)
            self.q_val.append(vl)
            self.q_bar.append(bar)
        v.addWidget(self.quota_box)
        self.fc_lbl = mklabel("", 8.8, MUTED, rich=True)
        self.fc_lbl.setWordWrap(True)
        v.addWidget(self.fc_lbl)
        self.cost_lbl = mklabel("", 8.8, MUTED, rich=True)
        v.addWidget(self.cost_lbl)
        self.gx_box = QWidget()
        gv = QVBoxLayout(self.gx_box)
        gv.setContentsMargins(0, 0, 0, 0)
        gv.setSpacing(3)
        self.gx_lbl = mklabel("", 8.6, MUTED, rich=True)
        self.gx_lbl.setWordWrap(True)
        self.gx_bar = ProgressBar()
        gv.addWidget(self.gx_lbl)
        gv.addWidget(self.gx_bar)
        self.gx_box.setToolTip(T["tip_gx"])
        v.addWidget(self.gx_box)

        grid = QGridLayout()
        grid.setSpacing(8)
        self.c_pd = Chip(T["peak_down"])
        self.c_pu = Chip(T["peak_up"])
        self.c_ping = Chip(T["ping"])
        self.c_sess = Chip(T["session"])
        grid.addWidget(self.c_pd, 0, 0)
        grid.addWidget(self.c_pu, 0, 1)
        grid.addWidget(self.c_ping, 1, 0)
        grid.addWidget(self.c_sess, 1, 1)
        v.addLayout(grid)

        v.addWidget(mklabel(T["top_now"], 10.5, TEXT, 600))
        self.top = ShareBars(3)
        v.addWidget(self.top)
        v.addStretch(1)

    def _card(self, layout, icon, title, color):
        box = QVBoxLayout()
        box.setSpacing(0)
        cap = QHBoxLayout()
        cap.setSpacing(4)
        cap.addWidget(SvgIcon(icon, 14, color, 2.2))
        cap.addWidget(mklabel(title, 9, color, 600))
        cap.addStretch(1)
        val = mklabel("", 9, TEXT, rich=True)
        box.addLayout(cap)
        box.addWidget(val)
        layout.addLayout(box, 1)
        return val

    @staticmethod
    def _big(val, color):
        s, u = split_rate(val)
        return (f"<span style='font-size:24pt;font-weight:600;color:{color}'>{s}</span>"
                f"<span style='font-size:10pt;color:{MUTED}'> {u}</span>")

    def refresh(self):
        e = self.engine
        self.down_lbl.setText(self._big(e.sys_down, TEAL))
        self.up_lbl.setText(self._big(e.sys_up, VIOLET))
        self.spark.set_series([(list(e.hist_up), VIOLET), (list(e.hist_down), TEAL)], 64 * 1024)
        sd, su = e.data["sys"]
        self.today_lbl.set_segments([("arrow-down", TEAL, fmt_bytes(sd)), ("arrow-up", VIOLET, fmt_bytes(su))])
        gx = e.data["gx"]
        ir, wd, lan = sum(gx["ir"]), sum(gx["world"]), sum(gx["lan"])
        self.gx_box.setVisible(e.geo.enabled and (ir + wd + lan) > 0)
        if self.gx_box.isVisible():
            self.gx_lbl.setText(f"{T['rp_ir']} <b style='color:{TEAL}'>{fmt_bytes(ir)}</b> &nbsp;·&nbsp; "
                                f"{T['rp_world']} <b style='color:{VIOLET}'>{fmt_bytes(wd)}</b> &nbsp;·&nbsp; "
                                f"{T['rp_lan']} {fmt_bytes(lan)}")
            self.gx_bar.set_frac(ir / float(ir + wd) if (ir + wd) else 0.0)

        info = e.quota_info()
        self.quota_box.setVisible(bool(info))
        for i in range(3):
            show = i < len(info)
            self.q_wrap[i].setVisible(show)
            if show:
                key, used, limit = info[i]
                f = used / limit
                col = ROSE if f >= 1 else AMBER if f >= 0.8 else TEXT
                self.q_name[i].setText("\u200e" + T[key])
                self.q_val[i].setText(
                    f"\u200e<span style='color:{col};font-weight:600'>{fmt_bytes(used)}</span>"
                    f" / {fmt_bytes(limit)} &nbsp;·&nbsp; {f * 100:.0f}%")
                self.q_bar[i].set_frac(f)

        fc = e.forecast()
        if fc:
            over = fc["projected"] > fc["limit"]
            col = ROSE if over else TEXT
            txt = (f"{T['forecast']}: \u200e<span style='color:{col};font-weight:600'>\u200e{fmt_bytes(fc['projected'])}\u200e</span>"
                   f" / {fmt_bytes(fc['limit'])}\u200e")
            if fc["full_in"] is not None and fc["full_in"] < fc["left"]:
                txt += (f" &nbsp;·&nbsp; <span style='color:{AMBER}'>{T['full_in']}: "
                        f"\u200e{max(1, round(fc['full_in']))} {T['days']}</span>")
            self.fc_lbl.setText(("\u200f" if LANG == "fa" else "") + txt)
            self.fc_lbl.show()
        else:
            self.fc_lbl.hide()

        price = e.cfg.get("price_gb", 0)
        if price > 0:
            cost = e.cycle_main() / GB * price
            self.cost_lbl.setText(("\u200f" if LANG == "fa" else "") + f"{T['cost']}: \u200e<b>{cost:,.0f}</b> {T['toman']}")
            self.cost_lbl.show()
        else:
            self.cost_lbl.hide()

        pk = e.data["peak"]
        self.c_pd.set_value(f"<span style='color:{TEAL}'>{fmt_rate(pk[0])}</span>")
        self.c_pu.set_value(f"<span style='color:{VIOLET}'>{fmt_rate(pk[1])}</span>")
        ms = e.latency
        loss = (e.lat_lost / e.lat_sent * 100) if e.lat_sent else 0
        if ms is None:
            ptxt = f"<span style='color:{ROSE}'>—</span>"
        else:
            ptxt = f"<span style='color:{lat_color(e)}'>{ms:.0f} ms</span>"
        if loss >= 1:
            ptxt += f" <span style='color:{MUTED};font-size:8pt'>· {T['t_loss']}\u200e {loss:.0f}%</span>"
        self.c_ping.set_value(ptxt)
        self.c_sess.set_segments([("arrow-down", TEAL, fmt_bytes(e.sess[0])),
                                  (None, MUTED, fmt_duration(time.time() - e.t_start))])

        rows = []
        apps = e.data["apps"]
        for key, (rd, ru) in sorted(e.rates.items(), key=lambda kv: -(kv[1][0] + kv[1][1]))[:3]:
            if rd + ru < 512:
                continue
            name = apps.get(key, {}).get("n") or e.meta.get(key, (key,))[0]
            rows.append((name, rd + ru, fmt_rate(rd + ru), TEAL if rd >= ru else VIOLET))
        self.top.set_items(rows)
