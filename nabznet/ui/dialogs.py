"""پنجره‌های ویرایش و QR."""
import ipaddress

from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QDialog, QGridLayout, QHBoxLayout, QLabel,
    QLineEdit, QListWidget, QListWidgetItem, QVBoxLayout, QWidget)

from nabznet.config import WD_FULL, WD_ORDER
from nabznet.i18n import LANG, T
from nabznet.qr import qr_matrix
from nabznet.rules import ALL_DAYS, known_apps, new_id
from nabznet.theme import MUTED, ROSE, TEAL, TEXT, tq
from nabznet.ui.widgets import FlatButton, QrWidget, SCROLL_QSS, Seg, Stepper


def dialog_qss():
    return tq("""
        QDialog{background:@solid@;}
        QLabel{color:@text@;font-size:9.5pt;}
        QLineEdit,QComboBox{background:rgba(255,255,255,14);border:1px solid rgba(255,255,255,40);
          border-radius:8px;padding:5px 8px;color:@text@;font-size:9.5pt;}
        QComboBox QAbstractItemView{background:@solid@;color:@text@;selection-background-color:rgba(255,255,255,40);}
        QCheckBox{color:@text@;font-size:9pt;spacing:6px;}
        QListWidget{background:rgba(255,255,255,8);border:1px solid rgba(255,255,255,30);border-radius:8px;
          color:@text@;font-size:9pt;}
        QListWidget::item{padding:3px 6px;}
    """) + tq(SCROLL_QSS)


class TimePick(QWidget):
    """انتخاب ساعت با دو گام‌شمار (جایگزین QTimeEdit که ظاهر خرابی داشت)"""

    def __init__(self, hhmm="00:00"):
        super().__init__()
        self.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        h, m = (int(x) for x in (hhmm.split(":") + ["0"])[:2])
        m = min(range(0, 60, 5), key=lambda x: abs(x - m))
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)
        self.h = Stepper(list(range(24)), h, lambda x: f"{x:02d}", 92)
        self.m = Stepper(list(range(0, 60, 5)), m, lambda x: f"{x:02d}", 92)
        sep = QLabel(":")
        sep.setStyleSheet(f"color:{TEXT};font-size:12pt;font-weight:700;")
        lay.addWidget(self.h)
        lay.addWidget(sep)
        lay.addWidget(self.m)

    def value(self):
        return f"{self.h.value:02d}:{self.m.value:02d}"


class BaseDialog(QDialog):
    def __init__(self, title, width=400):
        super().__init__(None, Qt.WindowType.Dialog | Qt.WindowType.WindowStaysOnTopHint)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setMinimumWidth(width)
        self.setStyleSheet(dialog_qss())
        if LANG == "fa":
            self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.v = QVBoxLayout(self)
        self.v.setSpacing(9)

    def label(self, text, muted=False):
        lb = QLabel(text)
        if muted:
            lb.setStyleSheet(f"color:{MUTED};font-size:8.6pt;")
            lb.setWordWrap(True)
        self.v.addWidget(lb)
        return lb

    def buttons(self):
        br = QHBoxLayout()
        ok = FlatButton(T["r_save"], icon="check")
        ok.clicked.connect(self.accept)
        no = FlatButton(T["r_cancel"], danger=True, icon="x")
        no.clicked.connect(self.reject)
        br.addWidget(ok)
        br.addWidget(no)
        self.v.addLayout(br)


class DnsDialog(BaseDialog):
    def __init__(self):
        super().__init__(T["dns_new_title"], 380)
        self.setLayoutDirection(Qt.LayoutDirection.LeftToRight if LANG != "fa" else Qt.LayoutDirection.RightToLeft)
        self.name = QLineEdit()
        self.name.setPlaceholderText(T["dns_name"])
        self.p1 = QLineEdit()
        self.p1.setPlaceholderText(T["dns_pri"])
        self.p2 = QLineEdit()
        self.p2.setPlaceholderText(T["dns_sec"])
        for e in (self.p1, self.p2):
            e.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        for e in (self.name, self.p1, self.p2):
            self.v.addWidget(e)
        self.err = QLabel("")
        self.err.setStyleSheet(f"color:{ROSE};font-size:8.6pt;")
        self.v.addWidget(self.err)
        self.buttons()

    @staticmethod
    def _valid(s):
        try:
            ipaddress.ip_address(s.strip())
            return True
        except Exception:
            return False

    def accept(self):
        a, b = self.p1.text().strip(), self.p2.text().strip()
        if not self._valid(a) or (b and not self._valid(b)):
            self.err.setText(T["dns_bad"])
            return
        super().accept()

    def result_dns(self):
        a, b = self.p1.text().strip(), self.p2.text().strip()
        return (self.name.text().strip() or a, a, b)


class ScheduleDialog(BaseDialog):
    def __init__(self, engine, rule=None):
        super().__init__(T["r_add"] if not rule else T["r_edit"])
        self.engine, self.rule_id = engine, (rule or {}).get("id")
        rule = rule or {"name": "", "target": {"type": "group", "id": ""}, "days": ALL_DAYS, "from": "22:00",
                        "to": "06:00", "action": "block", "enabled": True}
        self.label(T["r_name"])
        self.name = QLineEdit(rule["name"])
        self.v.addWidget(self.name)
        self.label(T["r_target"])
        self.kind = Seg([("group", T["r_t_group"]), ("app", T["r_t_app"])], rule["target"].get("type", "group"), 100)
        self.kind.changed.connect(self._vis)
        self.v.addWidget(self.kind)
        self.gcombo = QComboBox()
        for g in engine.data["groups"]:
            self.gcombo.addItem(g["name"], g["id"])
            if g["id"] == rule["target"].get("id"):
                self.gcombo.setCurrentIndex(self.gcombo.count() - 1)
        self.v.addWidget(self.gcombo)
        self.acombo = QComboBox()
        apps = sorted(known_apps(engine).items(), key=lambda kv: kv[1]["n"].lower())
        for k, a in apps:
            self.acombo.addItem(a["n"], (k, a["n"], a["p"]))
            if k == rule["target"].get("key"):
                self.acombo.setCurrentIndex(self.acombo.count() - 1)
        self.v.addWidget(self.acombo)
        self.label(T["r_action"])
        self.action = Seg([("block", T["r_block"]), ("allow", T["r_allow"])], rule["action"], 150)
        self.v.addWidget(self.action)
        self.label(T["r_sched_hint"], True)
        self.label(T["r_days"])
        dr = QGridLayout()
        self.days = {}
        for i, wd in enumerate(WD_ORDER[LANG]):
            cb = QCheckBox(WD_FULL[LANG][wd])
            cb.setChecked(wd in (rule.get("days") or ALL_DAYS))
            self.days[wd] = cb
            dr.addWidget(cb, i // 4, i % 4)
        self.v.addLayout(dr)
        tr = QHBoxLayout()
        tr.addWidget(QLabel(T["r_from"]))
        self.t_from = TimePick(rule["from"])
        tr.addWidget(self.t_from)
        tr.addWidget(QLabel(T["r_to"]))
        self.t_to = TimePick(rule["to"])
        tr.addWidget(self.t_to)
        self.v.addLayout(tr)
        self.enabled = QCheckBox(T["r_enabled"])
        self.enabled.setChecked(rule.get("enabled", True))
        self.v.addWidget(self.enabled)
        self.buttons()
        self._vis()

    def _vis(self, *_):
        g = self.kind.value == "group"
        self.gcombo.setVisible(g)
        self.acombo.setVisible(not g)

    def result_rule(self):
        if self.kind.value == "group":
            gid = self.gcombo.currentData()
            if not gid:
                return None
            target = {"type": "group", "id": gid}
            default_name = self.gcombo.currentText()
        else:
            d = self.acombo.currentData()
            if not d:
                return None
            target = {"type": "app", "key": d[0], "n": d[1], "p": d[2]}
            default_name = d[1]
        return {"id": self.rule_id or new_id(), "name": self.name.text().strip() or default_name,
                "target": target, "days": [d for d, cb in self.days.items() if cb.isChecked()] or ALL_DAYS,
                "from": self.t_from.value(), "to": self.t_to.value(), "action": self.action.value,
                "enabled": self.enabled.isChecked()}


class ProfileDialog(BaseDialog):
    def __init__(self, engine, prof=None):
        super().__init__(T["r_add_prof"] if not prof else T["r_edit"], 440)
        prof = prof or {"name": "", "desc": "", "groups": [], "apps": [], "dnd": False}
        self.pid = prof.get("id")
        self.builtin = prof.get("builtin", False)
        self.label(T["r_name"])
        self.name = QLineEdit(prof["name"])
        self.v.addWidget(self.name)
        self.label(T["r_desc"])
        self.desc = QLineEdit(prof.get("desc", ""))
        self.v.addWidget(self.desc)
        self.label(T["r_groups_pick"])
        gr = QGridLayout()
        self.gcb = {}
        for i, g in enumerate(engine.data["groups"]):
            cb = QCheckBox(g["name"])
            cb.setChecked(g["id"] in prof.get("groups", []))
            self.gcb[g["id"]] = cb
            gr.addWidget(cb, i // 2, i % 2)
        self.v.addLayout(gr)
        self.label(T["r_apps_extra"])
        self.alist = QListWidget()
        self.alist.setFixedHeight(130)
        chosen = {a["key"] for a in prof.get("apps", [])}
        for k, a in sorted(known_apps(engine).items(), key=lambda kv: kv[1]["n"].lower()):
            it = QListWidgetItem(a["n"])
            it.setData(Qt.ItemDataRole.UserRole, (k, a["n"], a["p"]))
            it.setFlags(it.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            it.setCheckState(Qt.CheckState.Checked if k in chosen else Qt.CheckState.Unchecked)
            self.alist.addItem(it)
        self.v.addWidget(self.alist)
        self.dnd = QCheckBox(T["r_dnd_check"])
        self.dnd.setChecked(bool(prof.get("dnd")))
        self.v.addWidget(self.dnd)
        self.buttons()

    def result_profile(self):
        name = self.name.text().strip()
        if not name:
            return None
        apps = []
        for i in range(self.alist.count()):
            it = self.alist.item(i)
            if it.checkState() == Qt.CheckState.Checked:
                k, n, p = it.data(Qt.ItemDataRole.UserRole)
                apps.append({"key": k, "n": n, "p": p})
        return {"id": self.pid or new_id(), "name": name, "desc": self.desc.text().strip(),
                "groups": [g for g, cb in self.gcb.items() if cb.isChecked()], "apps": apps,
                "dnd": self.dnd.isChecked(), "builtin": self.builtin}


class GroupDialog(BaseDialog):
    def __init__(self, group=None):
        super().__init__(T["r_add_group"] if not group else T["r_edit"], 420)
        group = group or {"name": "", "kw": []}
        self.gid = group.get("id")
        self.builtin = group.get("builtin", False)
        self.label(T["r_name"])
        self.name = QLineEdit(group["name"])
        self.v.addWidget(self.name)
        self.label(T["r_kw"])
        self.kw = QLineEdit(", ".join(group.get("kw", [])))
        self.v.addWidget(self.kw)
        self.buttons()

    def result_group(self):
        name = self.name.text().strip()
        kws = [k.strip().lower() for k in self.kw.text().replace("،", ",").split(",") if k.strip()]
        if not name or not kws:
            return None
        return {"id": self.gid or ("g" + new_id()), "name": name, "kw": kws, "builtin": self.builtin}


class QrDialog(BaseDialog):
    """نمایش QR آدرس داشبورد وب برای اسکن با گوشی"""

    def __init__(self, url):
        super().__init__(T["qr_title"], 340)
        self.url = url
        self.v.addWidget(QrWidget(qr_matrix(url)), 0, Qt.AlignmentFlag.AlignHCenter)
        self.label(T["qr_hint"], muted=True)
        lb = QLabel("\u200e" + url)
        lb.setWordWrap(True)
        lb.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        lb.setStyleSheet(f"color:{TEAL};font-size:8.6pt;")
        self.v.addWidget(lb)
        br = QHBoxLayout()
        b1 = FlatButton(T["qr_copy"], icon="copy")
        b1.clicked.connect(lambda: QApplication.clipboard().setText(url))
        b2 = FlatButton(T["qr_open"], icon="globe")
        b2.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(url)))
        b3 = FlatButton(T["r_cancel"], danger=True, icon="x")
        b3.clicked.connect(self.accept)
        for b in (b1, b2, b3):
            br.addWidget(b)
        self.v.addLayout(br)
