"""تب قوانین."""
from PyQt6.QtCore import QSize, QTimer, Qt, pyqtSignal
from PyQt6.QtWidgets import QDialog, QHBoxLayout, QListWidgetItem, QVBoxLayout, QWidget

from nabznet.i18n import LANG, T
from nabznet.rules import find_group, profile_summary, restore_defaults, rule_text
from nabznet.theme import MUTED, TEAL, TEXT
from nabznet.ui.dialogs import GroupDialog, ProfileDialog, ScheduleDialog
from nabznet.ui.widgets import Card, FlatButton, SvgIcon, Toggle, card_title, make_list, mklabel


class RulesTab(QWidget):
    profile_toggle = pyqtSignal(str)
    changed = pyqtSignal()
    cfg_changed = pyqtSignal(str)
    ip_unblock = pyqtSignal(str)

    def __init__(self, engine, host):
        super().__init__()
        self.engine, self.host = engine, host
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 4, 0)
        v.setSpacing(10)

        # ── بی‌صدا + پروفایل فعال ──
        c0 = Card()
        r = QHBoxLayout()
        r.addWidget(SvgIcon("bell", 15, TEAL, 2.0))
        r.addWidget(mklabel(T["r_dnd"], 9.8, TEXT, 600), 1)
        self.dnd_t = Toggle()
        self.dnd_t.on = bool(engine.cfg.get("dnd"))
        self.dnd_t.clicked.connect(self._flip_dnd)
        r.addWidget(self.dnd_t)
        c0.lay.addLayout(r)
        self.active_lbl = mklabel("", 9, MUTED, rich=True)
        self.active_lbl.setWordWrap(True)
        c0.lay.addWidget(self.active_lbl)
        v.addWidget(c0)

        # ── پروفایل‌ها ──
        c2 = Card()
        t, h = card_title(T["r_prof"], "shield-check")
        c2.lay.addWidget(t)
        hint = mklabel(T["r_prof_hint"], 8.4, MUTED)
        hint.setWordWrap(True)
        c2.lay.addWidget(hint)
        self.prof_list = make_list(170)
        self.prof_list.currentItemChanged.connect(lambda *_: self._prof_detail())
        c2.lay.addWidget(self.prof_list)
        self.prof_detail = mklabel("", 8.8, TEXT)
        self.prof_detail.setWordWrap(True)
        c2.lay.addWidget(self.prof_detail)
        r = QHBoxLayout()
        self.b_apply = FlatButton(T["r_apply"], icon="play")
        self.b_apply.clicked.connect(self._toggle_profile)
        b = FlatButton(T["r_edit"], icon="settings")
        b.clicked.connect(self._edit_profile)
        r.addWidget(self.b_apply)
        r.addWidget(b)
        c2.lay.addLayout(r)
        r = QHBoxLayout()
        b = FlatButton(T["r_add_prof"], icon="check")
        b.clicked.connect(self._add_profile)
        b2 = FlatButton(T["r_del"], danger=True, icon="trash-2")
        b2.clicked.connect(self._del_profile)
        r.addWidget(b)
        r.addWidget(b2)
        c2.lay.addLayout(r)
        b3 = FlatButton(T["r_restore"], icon="rotate-cw")
        b3.clicked.connect(lambda: self._restore("profiles"))
        c2.lay.addWidget(b3)
        v.addWidget(c2)

        # ── زمان‌بندی ──
        c1 = Card()
        t, h = card_title(T["r_sched"], "clock")
        c1.lay.addWidget(t)
        hint = mklabel(T["r_sched_list_hint"], 8.4, MUTED)
        hint.setWordWrap(True)
        c1.lay.addWidget(hint)
        self.sched_list = make_list(190)
        self.sched_list.itemChanged.connect(self._rule_checked)
        c1.lay.addWidget(self.sched_list)
        r = QHBoxLayout()
        b1 = FlatButton(T["r_add"], icon="check")
        b1.clicked.connect(self._add_rule)
        b4 = FlatButton(T["r_edit"], icon="settings")
        b4.clicked.connect(self._edit_rule)
        b2 = FlatButton(T["r_del"], danger=True, icon="trash-2")
        b2.clicked.connect(self._del_rule)
        r.addWidget(b1)
        r.addWidget(b4)
        r.addWidget(b2)
        c1.lay.addLayout(r)
        b3 = FlatButton(T["r_restore"], icon="rotate-cw")
        b3.clicked.connect(lambda: self._restore("rules"))
        c1.lay.addWidget(b3)
        self.sched_msg = mklabel("", 8.6, MUTED)
        c1.lay.addWidget(self.sched_msg)
        v.addWidget(c1)

        # ── گروه‌ها ──
        c3 = Card()
        t, h = card_title(T["r_groups"], "layout-grid")
        c3.lay.addWidget(t)
        hint = mklabel(T["r_group_hint"], 8.4, MUTED)
        hint.setWordWrap(True)
        c3.lay.addWidget(hint)
        self.group_list = make_list(150)
        c3.lay.addWidget(self.group_list)
        r = QHBoxLayout()
        g1 = FlatButton(T["r_add"], icon="check")
        g1.clicked.connect(self._add_group)
        g2 = FlatButton(T["r_edit"], icon="settings")
        g2.clicked.connect(self._edit_group)
        g3 = FlatButton(T["r_del"], danger=True, icon="trash-2")
        g3.clicked.connect(self._del_group)
        r.addWidget(g1)
        r.addWidget(g2)
        r.addWidget(g3)
        c3.lay.addLayout(r)
        g4 = FlatButton(T["r_restore"], icon="rotate-cw")
        g4.clicked.connect(lambda: self._restore("groups"))
        c3.lay.addWidget(g4)
        v.addWidget(c3)

        # ── IP‌های مسدود ──
        c4 = Card()
        t, h = card_title(T["r_ipblocks"], "ban")
        c4.lay.addWidget(t)
        self.ip_list = make_list(90)
        c4.lay.addWidget(self.ip_list)
        b = FlatButton(T["r_ip_release"], icon="play")
        b.clicked.connect(self._release_ip)
        c4.lay.addWidget(b)
        v.addWidget(c4)
        v.addStretch(1)
        self.sync()

    def on_show(self):
        self.sync()

    def refresh(self):
        self._update_active()

    # ── همگام‌سازی فهرست‌ها ──
    def _sel_id(self, lw):
        it = lw.currentItem()
        return it.data(Qt.ItemDataRole.UserRole) if it else None

    def _fill(self, lw, rows, keep):
        lw.blockSignals(True)
        lw.clear()
        for text, rid, checked in rows:
            it = QListWidgetItem(text)
            it.setData(Qt.ItemDataRole.UserRole, rid)
            if checked is not None:
                it.setFlags(it.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                it.setCheckState(Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked)
            lw.addItem(it)
            if rid == keep:
                lw.setCurrentItem(it)
        lw.blockSignals(False)

    def sync(self):
        e = self.engine
        act = e.data.get("active_profile")
        self._fill_profiles(act)
        self._fill(self.sched_list, [(rule_text(e, r), r["id"], r.get("enabled", True)) for r in e.data["schedules"]],
                   self._sel_id(self.sched_list))
        self._fill(self.group_list, [(f"{g['name']}  —  " + ", ".join(g["kw"][:6]) + (" …" if len(g["kw"]) > 6 else ""),
                                      g["id"], None) for g in e.data["groups"]], self._sel_id(self.group_list))
        self.ip_list.clear()
        for b in e.data["ip_blocks"]:
            it = QListWidgetItem(b["ip"])
            it.setData(Qt.ItemDataRole.UserRole, b["ip"])
            self.ip_list.addItem(it)
        if not e.data["ip_blocks"]:
            self.ip_list.addItem(T["r_ip_none"])
        self._update_active()
        self._prof_detail()

    def _fill_profiles(self, act):
        lw = self.prof_list
        keep = self._sel_id(lw)
        lw.blockSignals(True)
        lw.clear()
        for pr in self.engine.data["profiles"]:
            it = QListWidgetItem()
            it.setData(Qt.ItemDataRole.UserRole, pr["id"])
            lw.addItem(it)
            w = QWidget()
            w.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
            v = QVBoxLayout(w)
            v.setContentsMargins(6, 3, 6, 3)
            v.setSpacing(0)
            active = pr["id"] == act
            v.addWidget(mklabel(("● " if active else "") + pr["name"], 10, TEAL if active else TEXT, 700))
            if pr.get("desc"):
                d = mklabel(pr["desc"], 8.4, MUTED)
                d.setWordWrap(True)
                v.addWidget(d)
            it.setSizeHint(QSize(100, 66 if pr.get("desc") else 30))
            lw.setItemWidget(it, w)
            if pr["id"] == keep:
                lw.setCurrentItem(it)
        lw.blockSignals(False)

    def _update_active(self):
        e = self.engine
        self.dnd_t.on = bool(e.cfg.get("dnd"))
        self.dnd_t.update()
        act = next((p for p in e.data["profiles"] if p["id"] == e.data.get("active_profile")), None)
        if act:
            self.active_lbl.setText(("\u200f" if LANG == "fa" else "") +
                                    f"{T['r_active_prof']}: <b style='color:{TEAL}'>{act['name']}</b>")
        else:
            self.active_lbl.setText(T["r_none_prof"])
        sel = self._sel_id(self.prof_list)
        self.b_apply.set_text(T["r_deactivate"] if (act and sel == act["id"]) else T["r_apply"])

    def _prof_detail(self):
        pid = self._sel_id(self.prof_list)
        p = next((x for x in self.engine.data["profiles"] if x["id"] == pid), None)
        self.prof_detail.setText(profile_summary(self.engine, p) if p else "")
        self._update_active()

    # ── بی‌صدا ──
    def _flip_dnd(self):
        self.engine.cfg["dnd"] = not self.engine.cfg.get("dnd")
        self.engine.save()
        self._update_active()
        self.cfg_changed.emit("dnd")

    # ── پروفایل‌ها ──
    def _toggle_profile(self):
        pid = self._sel_id(self.prof_list)
        if not pid:
            self.sched_msg.setText(T["r_sel"])
            return
        act = self.engine.data.get("active_profile")
        self.profile_toggle.emit("" if act == pid else pid)
        QTimer.singleShot(400, self.sync)

    def _add_profile(self):
        dlg = ProfileDialog(self.engine)
        with self.host.modal():
            ok = dlg.exec() == QDialog.DialogCode.Accepted
        p = dlg.result_profile() if ok else None
        if p:
            self.engine.data["profiles"].append(p)
            self.engine.save()
            self.sync()

    def _edit_profile(self):
        pid = self._sel_id(self.prof_list)
        p = next((x for x in self.engine.data["profiles"] if x["id"] == pid), None)
        if not p:
            return
        dlg = ProfileDialog(self.engine, p)
        with self.host.modal():
            ok = dlg.exec() == QDialog.DialogCode.Accepted
        np_ = dlg.result_profile() if ok else None
        if np_:
            self.engine.data["profiles"] = [np_ if x["id"] == pid else x for x in self.engine.data["profiles"]]
            self.engine.save()
            self.sync()
            if self.engine.data.get("active_profile") == pid:
                self.changed.emit()

    def _del_profile(self):
        pid = self._sel_id(self.prof_list)
        if not pid:
            return
        if self.engine.data.get("active_profile") == pid:
            self.profile_toggle.emit("")
        self.engine.data["profiles"] = [x for x in self.engine.data["profiles"] if x["id"] != pid]
        self.engine.save()
        self.sync()

    # ── قانون‌های زمان‌بندی ──
    def _rule_checked(self, item):
        rid = item.data(Qt.ItemDataRole.UserRole)
        for r in self.engine.data["schedules"]:
            if r["id"] == rid:
                r["enabled"] = item.checkState() == Qt.CheckState.Checked
        self.engine.save()
        self.changed.emit()

    def _add_rule(self):
        dlg = ScheduleDialog(self.engine)
        with self.host.modal():
            ok = dlg.exec() == QDialog.DialogCode.Accepted
        r = dlg.result_rule() if ok else None
        if r:
            self.engine.data["schedules"].append(r)
            self.engine.save()
            self.sync()
            self.changed.emit()

    def _edit_rule(self):
        rid = self._sel_id(self.sched_list)
        r = next((x for x in self.engine.data["schedules"] if x["id"] == rid), None)
        if not r:
            self.sched_msg.setText(T["r_sel"])
            return
        dlg = ScheduleDialog(self.engine, r)
        with self.host.modal():
            ok = dlg.exec() == QDialog.DialogCode.Accepted
        nr = dlg.result_rule() if ok else None
        if nr:
            nr["builtin"] = r.get("builtin", False)
            self.engine.data["schedules"] = [nr if x["id"] == rid else x for x in self.engine.data["schedules"]]
            self.engine.save()
            self.sync()
            self.changed.emit()

    def _del_rule(self):
        rid = self._sel_id(self.sched_list)
        if not rid:
            self.sched_msg.setText(T["r_sel"])
            return
        self.engine.data["schedules"] = [r for r in self.engine.data["schedules"] if r["id"] != rid]
        self.engine.save()
        self.sync()
        self.changed.emit()

    # ── گروه‌ها ──
    def _add_group(self):
        dlg = GroupDialog()
        with self.host.modal():
            ok = dlg.exec() == QDialog.DialogCode.Accepted
        g = dlg.result_group() if ok else None
        if g:
            self.engine.data["groups"].append(g)
            self.engine.save()
            self.sync()

    def _edit_group(self):
        gid = self._sel_id(self.group_list)
        g = find_group(self.engine, gid)
        if not g:
            return
        dlg = GroupDialog(g)
        with self.host.modal():
            ok = dlg.exec() == QDialog.DialogCode.Accepted
        ng = dlg.result_group() if ok else None
        if ng:
            self.engine.data["groups"] = [ng if x["id"] == gid else x for x in self.engine.data["groups"]]
            self.engine.save()
            self.sync()
            self.changed.emit()

    def _del_group(self):
        gid = self._sel_id(self.group_list)
        if not gid:
            return
        self.engine.data["groups"] = [g for g in self.engine.data["groups"] if g["id"] != gid]
        self.engine.save()
        self.sync()
        self.changed.emit()

    def _restore(self, what):
        restore_defaults(self.engine, what)
        self.sync()
        self.changed.emit()

    def _release_ip(self):
        ip = self._sel_id(self.ip_list)
        if ip:
            self.ip_unblock.emit(ip)
            QTimer.singleShot(600, self.sync)
