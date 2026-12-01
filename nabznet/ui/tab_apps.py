"""تب برنامه‌ها."""
import os
import subprocess
import sys
from pathlib import Path

from PyQt6.QtCore import QFileInfo, Qt, pyqtSignal
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QApplication, QFileIconProvider, QFrame, QHBoxLayout, QLabel, QLineEdit, QMessageBox,
    QScrollArea, QVBoxLayout, QWidget)

from nabznet.config import APP_NAME, MAX_ROWS, PROTECTED
from nabznet.i18n import LANG, T
from nabznet.theme import MUTED, ROSE, tq
from nabznet.ui.widgets import AppRow, EDIT_QSS, SCROLL_QSS, Seg, add_act, make_menu, mklabel


class AppsTab(QWidget):
    block_request = pyqtSignal(str, bool, int)     # key, want_block, minutes
    show_conns = pyqtSignal(str)

    def __init__(self, engine, host):
        super().__init__()
        self.engine, self.host = engine, host
        self.rows, self.order = {}, []
        self.icons = {}
        self._n = 0
        self._force = True
        self._icon_provider = QFileIconProvider()

        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(8)

        self.search = QLineEdit()
        self.search.setPlaceholderText(T["search"])
        self.search.setStyleSheet(tq(EDIT_QSS))
        self.search.setClearButtonEnabled(True)
        if LANG == "fa":
            self.search.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.search.textChanged.connect(self._changed)
        v.addWidget(self.search)

        r = QHBoxLayout()
        self.f_seg = Seg([("all", T["f_all"]), ("active", T["f_active"]), ("blocked", T["f_blocked"])], "all", 56)
        self.s_seg = Seg([("speed", T["sort_speed"]), ("usage", T["sort_usage"]), ("name", T["sort_name"])],
                         "speed", 56)
        self.f_seg.changed.connect(self._changed)
        self.s_seg.changed.connect(self._changed)
        self.count_lbl = mklabel("", 9, MUTED)
        r.addWidget(self.f_seg)
        r.addStretch(1)
        r.addWidget(self.count_lbl)
        r.addStretch(1)
        r.addWidget(self.s_seg)
        v.addLayout(r)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setStyleSheet(tq(SCROLL_QSS))
        inner = QWidget()
        self.list_lay = QVBoxLayout(inner)
        self.list_lay.setContentsMargins(0, 0, 4, 0)
        self.list_lay.setSpacing(2)
        self.empty = QLabel(T["empty"])
        self.empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty.setStyleSheet(f"color:{MUTED};font-size:9.5pt;padding:30px;")
        self.list_lay.addWidget(self.empty)
        self.list_lay.addStretch(1)
        self.scroll.setWidget(inner)
        v.addWidget(self.scroll, 1)

        self.note = QLabel()
        self.note.setWordWrap(True)
        self.note.setStyleSheet(f"color:{ROSE};font-size:8.5pt;")
        self.note.hide()
        v.addWidget(self.note)
        self.fw_error = False

    def _changed(self, *_):
        self._force = True
        self.refresh()

    def _icon_for(self, path):
        if path not in self.icons:
            try:
                if path and os.path.exists(path):
                    ic = self._icon_provider.icon(QFileInfo(path))
                else:
                    ic = self._icon_provider.icon(QFileIconProvider.IconType.File)
            except Exception:
                ic = QIcon()
            self.icons[path] = ic
        return self.icons[path]

    @staticmethod
    def is_protected(name, path):
        if not path or (name or "").lower() in PROTECTED:
            return True
        own = {os.path.normcase(sys.executable),
               os.path.normcase(str(Path(sys.executable).with_name("pythonw.exe")))}
        return os.path.normcase(path) in own

    def entries(self):
        e = self.engine
        out = {}
        for key, a in e.data["apps"].items():
            out[key] = (a["n"], a["p"], a["d"], a["u"])
        for key, b in e.data["blocked"].items():
            out.setdefault(key, (b["n"], b["p"], 0, 0))
        return out

    def refresh(self):
        e = self.engine
        if e.sniff_state == "failed":
            self.note.setText(T["no_sniff"] + "\n" + e.sniff_error[:150])
            self.note.show()
        elif self.fw_error:
            self.note.setText(T["fw_fail"])
            self.note.show()
        else:
            self.note.hide()

        entries = self.entries()
        q = self.search.text().strip().lower()
        flt, srt = self.f_seg.value, self.s_seg.value

        def keep(k):
            name, path, d, u = entries[k]
            rd, ru = e.rates.get(k, (0, 0))
            if q and q not in name.lower():
                return False
            if flt == "active" and rd + ru < 512:
                return False
            if flt == "blocked" and k not in e.data["blocked"]:
                return False
            return True

        def sort_key(k):
            name, _, d, u = entries[k]
            rd, ru = e.rates.get(k, (0, 0))
            if srt == "name":
                return (name.lower(),)
            if srt == "usage":
                return (-(d + u),)
            act = rd + ru >= 512
            return (0 if act else 1, -(rd + ru) if act else -(d + u))

        shown = sorted([k for k in entries if keep(k)], key=sort_key)[:MAX_ROWS]
        self._n += 1

        for k in shown:
            if k not in self.rows:
                name, path = entries[k][0], entries[k][1]
                row = AppRow(k, name, path, self._icon_for(path), self.is_protected(name, path))
                row.toggled.connect(self._on_toggle)
                row.menu_req.connect(self._menu)
                self.rows[k] = row
        for k in [k for k in self.rows if k not in shown]:
            w = self.rows.pop(k)
            self.list_lay.removeWidget(w)
            w.setParent(None)
            w.deleteLater()

        if shown != self.order and (self._force or set(shown) != set(self.order) or self._n % 3 == 0):
            for k in self.order:
                if k in self.rows:
                    self.list_lay.removeWidget(self.rows[k])
            for i, k in enumerate(shown):
                self.list_lay.insertWidget(i, self.rows[k])
                self.rows[k].show()
            self.order = shown
        self._force = False

        self.empty.setVisible(not self.rows)
        self.count_lbl.setText(str(len(self.rows)))
        for k, row in self.rows.items():
            rd, ru = e.rates.get(k, (0, 0))
            _, _, d, u = entries[k]
            b = e.data["blocked"].get(k)
            row.set_state(rd, ru, d, u, b is not None, k in e.busy, (b or {}).get("until", 0))

    # ── قطع / وصل ──
    def _on_toggle(self, key):
        e = self.engine
        row = self.rows.get(key)
        if not row or row.protected or key in e.busy:
            return
        self.fw_error = False
        self.block_request.emit(key, key not in e.data["blocked"], 0)

    def _menu(self, key, gpos):
        e = self.engine
        ent = self.entries().get(key)
        if not ent:
            return
        name, path = ent[0], ent[1]
        protected = self.is_protected(name, path)
        blocked = key in e.data["blocked"]
        m = make_menu()
        if not protected:
            if blocked:
                add_act(m, "play", T["m_unblock"], lambda: self.block_request.emit(key, False, 0))
            else:
                add_act(m, "ban", T["m_block"], lambda: self.block_request.emit(key, True, 0))
                add_act(m, "clock", T["m_b15"], lambda: self.block_request.emit(key, True, 15))
                add_act(m, "clock", T["m_b60"], lambda: self.block_request.emit(key, True, 60))
                add_act(m, "clock", T["m_b240"], lambda: self.block_request.emit(key, True, 240))
            m.addSeparator()
        add_act(m, "network", T["m_conns"], lambda: self.show_conns.emit(key))
        if path:
            add_act(m, "folder-open", T["m_folder"], lambda: subprocess.Popen(["explorer", "/select," + path]))
            add_act(m, "copy", T["m_copy"], lambda: QApplication.clipboard().setText(path))
            if not protected:
                m.addSeparator()
                add_act(m, "power", T["m_kill"], lambda: self._kill(path))
        m.exec(gpos)

    def _kill(self, path):
        with self.host.modal():
            ok = QMessageBox.question(None, APP_NAME, T["kill_q"]) == QMessageBox.StandardButton.Yes
        if ok:
            self.engine.kill_app(path)
