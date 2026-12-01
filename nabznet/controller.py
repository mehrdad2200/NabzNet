"""کنترلر اصلی: اتصال موتور، رابط، هشدارها و داشبورد."""
import datetime
import os
import subprocess
import threading
import time

from PyQt6.QtCore import QObject, QPoint, QTimer, QUrl, pyqtSignal
from PyQt6.QtGui import QCursor, QDesktopServices
from PyQt6.QtNetwork import QLocalServer
from PyQt6.QtWidgets import QApplication, QScrollArea, QSystemTrayIcon

from nabznet.config import (
    APP_NAME, COMMON_PORTS, DEFAULT_CFG, IPC_NAME, PILL_MODES, PROTECTED, TRAY_OFFSET,
    WEB_SETTINGS)
from nabznet.engine import Engine
from nabznet.firewall import Blocker, UpdateGuard
from nabznet.hotkey import Hotkey
from nabznet.i18n import T, set_bits, set_lang
from nabznet.nettools import NetTools
from nabznet.netutil import dns_servers, fire_webhook
from nabznet.reports import save_report
from nabznet.rules import profile_targets, rule_targets, sched_wants_block, seed_defaults
from nabznet.speedtest import SpeedTester
from nabznet.system import keep_on_top, launch_argv
from nabznet.theme import set_style
from nabznet.ui.draw import make_icon, pill_occluded
from nabznet.ui.floating import BigWidget, GameOverlay, NewAppCard
from nabznet.ui.panel import Panel
from nabznet.ui.pill import Pill
from nabznet.ui.tab_apps import AppsTab
from nabznet.ui.widgets import add_act, make_menu, tooltip_qss
from nabznet.utils import fmt_bytes, fmt_rate, is_private_ip, log, log_exc
from nabznet.web.server import WebDash, new_web_token


class Controller(QObject):
    web_cmd = pyqtSignal(str, object)

    def __init__(self, app):
        super().__init__()
        self.app = app
        self.engine = Engine()
        c = self.engine.cfg
        set_lang(c["lang"])
        set_style(c["style"], c["mode"])
        set_bits(c["bits"])
        seed_defaults(self.engine)
        self.prof_keys = set(self.engine.data.get("prof_keys", []))
        ap = next((x for x in self.engine.data["profiles"] if x["id"] == self.engine.data.get("active_profile")), None)
        self.dnd_profile = bool(ap and ap.get("dnd"))
        self._last_alert = {}

        self.blocker = Blocker()
        self.blocker.done.connect(self._on_blocked)
        self.blocker.ip_done.connect(self._on_ip_done)
        self.blocker.cleared.connect(self._on_fw_cleared)
        self.pending_block = {}
        self.tester = SpeedTester()
        self.nettools = NetTools()
        self.tester.finished.connect(self._on_speed_done)
        self.nettools.public_ready.connect(self._on_public)
        self.web = WebDash(self.engine, self)
        self.web_cmd.connect(self._on_web_cmd)
        self.nettools.watch_ready.connect(self._on_lan_watch)
        self.nettools.dns_ready.connect(lambda r: self.engine.web_tools.__setitem__("dns", {"t": time.time(), "res": r}))
        self.nettools.lan_ready.connect(lambda r: self.engine.web_tools.__setitem__("lan", {"t": time.time(), "res": r}))
        self.nettools.mtr_ready.connect(lambda r: self.engine.web_tools.__setitem__("mtr", {"t": time.time(), "res": r}))
        self.nettools.port_ready.connect(lambda r: self.engine.web_tools.__setitem__("ports", {"t": time.time(), "res": r}))
        self.newapp_q, self.newapp_card, self.hold_keys, self.session_allowed = [], None, set(), set()
        self._started, self._first_run = time.time(), not bool(self.engine.known)
        self._last_report = None
        self.until = {}
        self.flags = {}
        self.meta_extra = {}
        self.expired = set()
        self.fired = set()
        self.hot = {}
        self.hot_fired = {}
        self._occ = 0
        self._sched_speed = False
        self._prime_quota()

        self.pill = Pill(self.engine)
        self.panel = Panel(self.engine, self.tester, self.nettools)
        self.pill.clicked.connect(self.toggle_panel)
        self.pill.menu_requested.connect(self.show_menu)
        self.pill.moved_by_user.connect(self.on_moved)
        self.pill.cycle_mode.connect(self.on_cycle)
        self._wire_panel()

        self.tray = QSystemTrayIcon(make_icon(), self)
        self.tray.activated.connect(self._tray_click)
        self.tray.show()

        self.server = QLocalServer(self)
        QLocalServer.removeServer(IPC_NAME)
        self.server.listen(IPC_NAME)
        self.server.newConnection.connect(self.on_ipc)

        self.place_pill()
        self.pill.show()
        self.big = None
        self.overlay = GameOverlay(self.engine)
        if c.get("big_on"):
            self.show_big(True)
        self.tray.messageClicked.connect(self._msg_clicked)
        log(f"UI started; pill at {self.pill.x()},{self.pill.y()} size {self.pill.width()}x{self.pill.height()}")
        try:
            QApplication.primaryScreen().availableGeometryChanged.connect(lambda *_: self.place_pill())
        except Exception:
            pass

        self.hotkey = Hotkey()
        self.hotkey.pressed.connect(self.toggle_panel)
        self.hotkey.failed.connect(lambda: self.notify(T["n_hk_t"], T["n_hk_m"], True, force=True))
        if c.get("hotkey"):
            self.hotkey.start(c.get("hotkey_key", "N"))
        if c.get("web_on"):
            self._start_web()

        self.t_tick = QTimer(self)
        self.t_tick.timeout.connect(self.on_tick)
        self.t_tick.start(1000)
        self.t_save = QTimer(self)
        self.t_save.timeout.connect(self.engine.save)
        self.t_save.start(30000)
        self.t_guard = QTimer(self)
        self.t_guard.timeout.connect(self._guard_pill)
        self.t_guard.start(250)
        self.t_sched = QTimer(self)
        self.t_sched.timeout.connect(self._periodic)
        self.t_sched.start(20000)
        QTimer.singleShot(3000, self.apply_schedules)
        QTimer.singleShot(15000, self._reconcile_fw)
        self.t_wu = QTimer(self)
        self.t_wu.timeout.connect(self._wu_watch)
        self.t_wu.start(60000)
        QTimer.singleShot(6000, self._wu_apply)
        self.t_lan = QTimer(self)
        self.t_lan.timeout.connect(self._lan_watch)
        self.t_lan.start(300000)
        QTimer.singleShot(45000, self._lan_watch)

    def _wire_panel(self):
        pn = self.panel
        pn.block_request.connect(self.on_block_request)
        pn.cfg_changed.connect(self.on_cfg)
        pn.action.connect(self.on_action)
        pn.profile_toggle.connect(self.on_profile_toggle)
        pn.rules_changed.connect(self.rules_changed)
        pn.ip_block.connect(lambda ip: self.blocker.apply_ip(ip, True))
        pn.ip_unblock.connect(lambda ip: self.blocker.apply_ip(ip, False))

    def rebuild_ui(self):
        """با عوض شدن سبک/حالت رنگ، پنل از نو ساخته می‌شود تا همه‌ی رنگ‌ها یکدست شوند."""
        old = self.panel
        vis, tab = old.isVisible(), old.stack.currentIndex()
        raw = old._frost_raw
        cw = old.stack.currentWidget()
        sc = cw if isinstance(cw, QScrollArea) else cw.findChild(QScrollArea)
        scroll = sc.verticalScrollBar().value() if sc else 0
        old.hide()
        old.deleteLater()
        self.panel = Panel(self.engine, self.tester, self.nettools)
        self._wire_panel()
        self.tray.setIcon(make_icon())
        QApplication.instance().setStyleSheet(tooltip_qss())
        self.pill.update()
        if vis:
            self.panel.stack.setCurrentIndex(tab)
            self.panel.popup_at(self.pill, animate=False, raw=raw)

            def restore():
                w2 = self.panel.stack.currentWidget()
                s2 = w2 if isinstance(w2, QScrollArea) else w2.findChild(QScrollArea)
                if s2:
                    s2.verticalScrollBar().setValue(scroll)
            restore()
            QTimer.singleShot(0, restore)
            QTimer.singleShot(60, restore)

    # ── محافظ قرص: همیشه بالا و همیشه دیده شود ──
    def _guard_pill(self):
        p = self.pill
        if not p.isVisible():
            p.show()
        keep_on_top(p)
        if os.name != "nt" or not p.on_taskbar():
            self._occ = 0
            return
        if pill_occluded(p):
            self._occ += 1
            if self._occ >= 6:                      # حدود ۱٫۵ ثانیه زیر نوار وظیفه ماند
                self._occ = 0
                log("pill is covered by the Windows taskbar -> falling back to floating placement")
                self.engine.cfg["taskbar_blocked"] = True
                self.engine.data["pos"] = None
                self.engine.save()
                self.place_pill()
                self.notify(T["n_pill_t"], T["n_pill_m"])
        else:
            self._occ = 0

    def reset_pill(self):
        self.engine.data["pos"] = None
        self.engine.cfg["taskbar_blocked"] = False
        self.engine.save()
        self.pill.show()
        self.place_pill()
        keep_on_top(self.pill)
        self.pill.last_activity = time.time()
        self.pill.set_active(True, force=True)

    # ── تیک ──
    def on_tick(self):
        import traceback
        for fn in (self._tick_core, self._alerts, self._temp_blocks, self._panel_refresh):
            try:
                fn()
            except Exception:
                log("tick error: " + traceback.format_exc())

    def _periodic(self):
        import traceback
        self._ip_tick = getattr(self, "_ip_tick", 0) + 1
        if self._ip_tick % 30 == 1:
            try:
                self._check_ip()
            except Exception:
                pass
        for fn in (self.apply_schedules, self._scheduled_speed, self._report_auto):
            try:
                fn()
            except Exception:
                log("periodic error: " + traceback.format_exc())

    def _tick_core(self):
        e = self.engine
        e.tick()
        self.pill.hold = self.panel.isVisible()
        self.pill.refresh()
        if self.big is not None:
            self.big.update()
        sd, su = e.data["sys"]
        ms = f"{e.latency:.0f} ms" if e.latency is not None else "—"
        tip = (f"{APP_NAME}\n↓ {fmt_rate(e.sys_down)}   ↑ {fmt_rate(e.sys_up)}\n"
               f"{T['today']}: ↓ {fmt_bytes(sd)}  ↑ {fmt_bytes(su)}\n{T['ping']}: {ms}")
        self.tray.setToolTip(tip)
        self.pill.setToolTip(tip)

    def _panel_refresh(self):
        if self.panel.isVisible():
            self.panel.refresh()

    # ── هشدارها ──
    def dnd_active(self):
        c = self.engine.cfg
        if c.get("dnd") or self.dnd_profile:
            return True
        if c.get("quiet_on"):
            nw = datetime.datetime.now()
            h, s_, e_ = nw.hour * 60 + nw.minute, int(c["quiet_start"]), int(c["quiet_end"])
            return (s_ <= h < e_) if s_ < e_ else (h >= s_ or h < e_)
        return False

    def notify(self, title, msg, warn=False, force=False, ev="notify"):
        e = self.engine
        e.evlog.append((time.time(), ev, f"{title}: {msg}"))
        if e.cfg.get("webhook_on") and e.cfg.get("webhook_url"):
            fire_webhook(e.cfg["webhook_url"], ev, title, msg)
        if self.dnd_active() and not force:
            return
        icon = QSystemTrayIcon.MessageIcon.Warning if warn else QSystemTrayIcon.MessageIcon.Information
        self.tray.showMessage(title, msg, icon, 8000)

    def _msg_clicked(self):
        if self._last_report:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(self._last_report)))

    # ── برنامه‌ی جدید: پرسش از کاربر ──
    def _remote_of(self, key):
        e = self.engine
        for pid, proto, lip, lport, rip, rport, status in e.conns:
            if rip and not rip.startswith("127.") and rip != "::1" and e.proc_info(pid)[0] == key:
                return rip, rport
        return None

    def _on_new_app(self, info):
        e, c = self.engine, self.engine.cfg
        key, name, path = info["key"], info["name"], info.get("path")
        if e.data["decisions"].get(key) or key in self.session_allowed:
            return
        if self._first_run and time.time() - self._started < 180:         # اولین اجرا: برنامه‌های در حال اجرا را بی‌صدا می‌پذیریم
            e.data["decisions"][key] = "allow"
            return
        remote = self._remote_of(key)
        unusual = bool(remote and remote[1] and remote[1] not in COMMON_PORTS)
        dest = "—"
        if remote:
            g = e.geo.get(remote[0]) if not is_private_ip(remote[0]) else None
            dest = f"{remote[0]}:{remote[1]}" + (f" · {g.get('country')}" if g and g.get("country") else "")
        mode = c.get("newapp_mode", "ask")
        if unusual and c.get("alert_port", True) and mode != "off":
            self.notify(T["n_port_t"], T["n_port_m"].format(app=name, port=remote[1]), True, ev="new_app_port")
        if mode == "off" or AppsTab.is_protected(name, path):
            if mode == "off" and c.get("alert_new"):
                self.notify(T["n_new_t"], T["n_new_m"].format(app=name), ev="new_app")
            return
        if mode == "block":
            e.data["decisions"][key] = "block"
            self._block(key, True)
            self.notify(T["n_na_blk_t"], T["n_na_blk_m"].format(app=name), True, ev="new_app_blocked")
            return
        self.notify(T["n_new_t"], T["n_new_m"].format(app=name), ev="new_app") if c.get("alert_new") else None
        if c.get("newapp_hold", True) and path:
            self.hold_keys.add(key)                                         # تا تصمیم، اینترنتش بسته می‌ماند
            self._block(key, True, 0, {"by": ["newapp"]})
        self.newapp_q.append({"key": key, "name": name, "path": path, "dest": dest, "unusual": unusual})
        self._next_newapp()

    def _next_newapp(self):
        if self.newapp_card is not None or not self.newapp_q:
            return
        info = self.newapp_q.pop(0)
        c = self.engine.cfg
        card = NewAppCard(info, c.get("newapp_timeout", 45), c.get("newapp_default", "allow"),
                          self.panel.apps._icon_provider)
        card.decided.connect(self._on_newapp_decision)
        self.newapp_card = card
        card.popup()

    def _release_hold(self, key):
        e = self.engine
        if e.data["blocked"].get(key):
            self._release(key, "newapp")
        elif key in e.busy:
            self.pending_block[key] = (False, 0, None)

    def _on_newapp_decision(self, key, act):
        e = self.engine
        held = key in self.hold_keys
        self.hold_keys.discard(key)
        self.newapp_card = None
        if act == "allow":
            e.data["decisions"][key] = "allow"
            if held:
                self._release_hold(key)
        elif act == "once":
            self.session_allowed.add(key)
            e.known.discard(key)                                            # دفعه‌ی بعد دوباره می‌پرسد
            if held:
                self._release_hold(key)
        else:
            minutes = 60 if act == "block1h" else 0
            e.data["decisions"][key] = "block1h" if minutes else "block"
            b = e.data["blocked"].get(key)
            until = time.time() + minutes * 60 if minutes else 0
            if b is not None:
                b["by"], b["until"] = ["manual"], until
            elif key in e.busy and key in self.flags:
                self.flags[key] = {"by": ["manual"]}
                self.until[key] = until
            else:
                self._block(key, True, minutes)
        e.save()
        QTimer.singleShot(300, self._next_newapp)

    # ── آپدیت ویندوز ──
    def _wu_apply(self):
        if self.engine.cfg.get("wu_block") and not self.engine.cfg.get("wu_until"):
            threading.Thread(target=UpdateGuard.enable, daemon=True).start()

    def _wu_watch(self):
        c = self.engine.cfg
        if not c.get("wu_block"):
            return
        until = c.get("wu_until", 0)
        if until:
            if time.time() < until:
                return
            c["wu_until"] = 0
            self.engine.save()
            threading.Thread(target=UpdateGuard.enable, daemon=True).start()
            self.notify(T["wu_t"], T["wu_reblocked"], ev="wu")
            return

        def run():
            d = UpdateGuard.drift()
            if d:
                UpdateGuard.enforce(d)
                log("windows update services re-disabled: " + ",".join(d))
        threading.Thread(target=run, daemon=True).start()

    def wu_set(self, on):
        c = self.engine.cfg
        c["wu_until"] = 0
        self.engine.save()
        threading.Thread(target=UpdateGuard.enable if on else UpdateGuard.disable, daemon=True).start()
        self.notify(T["wu_t"], T["wu_on_m"] if on else T["wu_off_m"], ev="wu", force=True)

    def wu_allow_temp(self, minutes=60):
        c = self.engine.cfg
        c["wu_until"] = time.time() + minutes * 60
        self.engine.save()
        threading.Thread(target=UpdateGuard.disable, daemon=True).start()
        self.notify(T["wu_t"], T["wu_temp_m"].format(m=minutes), ev="wu", force=True)

    # ── دستگاه ناشناس در شبکه ──
    def _lan_watch(self):
        if self.engine.cfg.get("lan_watch", True) and self.engine.online:
            self.nettools.lan_watch(self.engine.data.get("known_dev", []))

    def _on_lan_watch(self, res):
        e = self.engine
        known = e.data.setdefault("known_dev", [])
        alerted = e.data.setdefault("lan_alerted", [])
        devs = res.get("list", [])
        if not known:                                                       # اولین بار: فقط ثبت مبنا
            for d in devs:
                if d["mac"] and d["mac"] not in known:
                    known.append(d["mac"])
            e.save()
            return
        for d in devs:
            m = d["mac"]
            if not m or d["me"] or m in known or m in alerted:
                continue
            alerted.append(m)
            del alerted[:-200]
            self.notify(T["n_dev_t"], T["n_dev_m"].format(ip=d["ip"], mac=m, host=d["host"] or d["vendor"] or "—"),
                        True, ev="new_device")
        e.save()

    # ── گزارش خودکار ──
    def _report_auto(self):
        c, e = self.engine.cfg, self.engine
        mode = c.get("report_auto", "off")
        if mode == "off" or c.get("report_last") == e.data["date"]:
            return
        today = datetime.date.fromisoformat(e.data["date"])
        if mode == "weekly" and today.weekday() != 5:                       # شنبه
            return
        days = 1 if mode == "daily" else 7
        path = save_report(e, mode, days, end_offset=1)
        c["report_last"] = e.data["date"]
        e.save()
        self._last_report = path
        self.notify(T["rp_ready_t"], T["rp_ready_m"], ev="report")

    def make_report_now(self):
        path = save_report(self.engine, "manual", 7)
        self._last_report = path
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))

    # ── ویجت بزرگ ──
    def show_big(self, on):
        if on and self.big is None:
            self.big = BigWidget(self.engine)
            self.big.closed.connect(lambda: self._set_cfg_quiet("big_on", False))
            self.big.show()
        elif not on and self.big is not None:
            self.big.hide()
            self.big.deleteLater()
            self.big = None

    def _set_cfg_quiet(self, key, val):
        self.engine.cfg[key] = val
        self.engine.save()
        if key == "big_on":
            self.show_big(val)

    # ── فرمان‌های داشبورد وب (روی ترد اصلی اجرا می‌شوند) ──
    def _on_web_cmd(self, name, d):
        e, c = self.engine, self.engine.cfg
        try:
            if name == "block":
                self._block(d["key"], bool(d["want"]), int(d.get("minutes", 0)))
            elif name == "speedtest" and not self.tester.running:
                self.tester.start(c.get("speed_provider", "cloudflare"), c.get("speed_server"), c.get("speed_url", ""),
                                  c.get("speed_secs", 7))
            elif name == "dns_bench":
                self.nettools.dns_bench(dns_servers(c))
            elif name == "lan_scan":
                self.nettools.lan_scan(e.data.get("known_dev", []))
            elif name == "mtr":
                self.nettools.mtr(str(d.get("host", "1.1.1.1"))[:80])
            elif name == "ports":
                self.nettools.port_scan(str(d.get("ip", "")))
            elif name == "profile":
                self.on_profile_toggle(d.get("id"))
            elif name == "wu_allow":
                self.wu_allow_temp(int(d.get("minutes", 60)))
            elif name == "set":
                k, v = d["key"], d["value"]
                if k in WEB_SETTINGS and type(v) is type(DEFAULT_CFG[k]):
                    c[k] = v
                    self.on_cfg(k)
                    e.save()
        except Exception:
            log_exc("web cmd " + name)

    def _prime_quota(self):
        for key, used, limit in self.engine.quota_info():
            f = used / limit
            for th in (0.8, 1.0):
                if f >= th:
                    self.fired.add(f"{key}{th}{self.engine.data['date']}")

    def _alerts(self):
        e, c, now = self.engine, self.engine.cfg, time.time()
        if getattr(self, "_fired_day", None) != e.data["date"]:          # کلیدهای روزهای قبل را پاک می‌کنیم
            self._fired_day = e.data["date"]
            self.fired = {f for f in self.fired if f.endswith(e.data["date"])}
        while e.events:
            kind, arg = e.events.pop(0)
            if kind == "offline" and c["alert_offline"]:
                self.notify(T["n_off_t"], T["n_off_m"], True, ev="offline")
            elif kind == "online" and c["alert_offline"]:
                self.notify(T["n_on_t"], T["n_on_m"], ev="online")
            elif kind == "new":
                self._on_new_app(arg)
        if c["alert_quota"]:
            for key, used, limit in e.quota_info():
                if key == "quota_night":
                    continue
                f = used / limit
                for th, mk in ((1.0, "n_q100"), (0.8, "n_q80")):
                    if f >= th:
                        fk = f"{key}{th}{e.data['date']}"
                        if fk not in self.fired:
                            self.fired.add(fk)
                            self.fired.add(f"{key}0.8{e.data['date']}")
                            self.notify(T["n_q_t"], T[mk].format(what=T[key], used=fmt_bytes(used),
                                                                limit=fmt_bytes(limit)), True)
                            if th >= 1.0 and c["quota_action"] != "none":
                                self._quota_action(c["quota_action"])
                        break
        if c["alert_forecast"] and c["monthly_gb"] > 0:
            fk = f"fc{e.data['date']}"
            if fk not in self.fired and now - self._last_alert.get("fc", 0) > 60:
                self._last_alert["fc"] = now
                fc = e.forecast()
                if fc and fc["full_in"] is not None and fc["full_in"] < fc["left"] and fc["full_in"] <= 3:
                    self.fired.add(fk)
                    self.notify(T["n_fc_t"], T["n_fc_m"].format(d=max(1, round(fc["full_in"]))), True)
        if c["alert_speed"]:
            thr = c["alert_speed_mb"] * 1024 * 1024
            for k in list(self.hot):
                if k not in e.rates:
                    self.hot[k] = 0
            for key, (rd, ru) in e.rates.items():
                self.hot[key] = self.hot.get(key, 0) + 1 if rd + ru > thr else 0
                if self.hot[key] >= 5 and now - self.hot_fired.get(key, 0) > 3600:
                    self.hot_fired[key] = now
                    name = e.data["apps"].get(key, {}).get("n", key)
                    self.notify(T["n_hot_t"], T["n_hot_m"].format(app=name, rate=fmt_rate(rd + ru)), True)
        if c.get("alert_quality") and now - self._last_alert.get("q", 0) > 900:
            recent = list(e.lat_hist)[-15:]
            lost = sum(1 for x in recent if x == 0) / len(recent)
            avg = e.avg_latency()
            if e.online and (lost > 0.3 or (avg and avg > 250)):
                self._last_alert["q"] = now
                self.notify(T["n_q2_t"], T["n_q2_m"], True)

    def _quota_action(self, mode):
        """پر شدن سهمیه: برنامه‌های سنگین (یا همه) تا نیمه‌شب مسدود می‌شوند."""
        e = self.engine
        nxt = datetime.datetime.combine(datetime.date.today() + datetime.timedelta(days=1), datetime.time(0, 5))
        minutes = max(5, int((nxt - datetime.datetime.now()).total_seconds() / 60))
        cands = [(k, a) for k, a in e.data["apps"].items()
                 if a.get("p") and (a.get("n") or "").lower() not in PROTECTED and k not in e.data["blocked"]]
        cands.sort(key=lambda kv: -(kv[1]["d"] + kv[1]["u"]))
        if mode == "heavy":
            cands = cands[:3]
        n = 0
        for k, a in cands:
            self.meta_extra[k] = {"n": a["n"], "p": a["p"]}
            self._block_for(k, "quota", minutes)
            n += 1
        if n:
            self.notify(T["n_q_t"], T["n_qact"].format(n=n), True, force=True)

    def on_block_request(self, key, want, minutes):
        self._block(key, want, minutes)

    def _block(self, key, want, minutes=0, flags=None):
        e = self.engine
        a = (e.data["apps"].get(key) or e.data["blocked"].get(key) or self.meta_extra.get(key)
             or e.data["app_reg"].get(key))
        if not a or not a.get("p"):
            return
        if key in e.busy:                       # درخواست گم نشود: بعد از پایان کار فعلی اجرا می‌شود
            self.pending_block[key] = (want, minutes, flags)
            return
        e.busy.add(key)
        self.until[key] = time.time() + minutes * 60 if (want and minutes) else 0
        self.flags[key] = flags or {"by": ["manual"]}
        self.meta_extra.setdefault(key, {"n": a.get("n", key), "p": a["p"]})
        self.blocker.apply(key, a["p"], want)

    def _block_for(self, key, source, minutes=0):
        """مسدود کردن به‌نام یک منبع (manual/sched/prof/quota)؛ اگر از قبل مسدود است فقط منبع اضافه می‌شود."""
        b = self.engine.data["blocked"].get(key)
        if b is not None:
            by = set(b.get("by") or ["manual"])
            by.add(source)
            b["by"] = sorted(by)
            return
        self._block(key, True, minutes, {"by": [source]})

    def _release(self, key, source):
        b = self.engine.data["blocked"].get(key)
        if not b:
            return
        by = set(b.get("by") or ["manual"])
        by.discard(source)
        if by:
            b["by"] = sorted(by)
            return
        self._block(key, False)

    def _on_blocked(self, key, want, ok):
        e = self.engine
        e.busy.discard(key)
        until = self.until.pop(key, 0)
        flags = self.flags.pop(key, {})
        expired = key in self.expired
        self.expired.discard(key)
        if ok:
            if want:
                a = (e.data["apps"].get(key) or e.data["blocked"].get(key) or self.meta_extra.get(key)
                     or e.data["app_reg"].get(key) or {})
                e.data["blocked"][key] = {"n": a.get("n", key), "p": a.get("p"), "until": until,
                                          "by": flags.get("by") or ["manual"]}
            else:
                b = e.data["blocked"].pop(key, None)
                if expired and b:
                    self.notify(T["n_unb_t"], T["n_unb_m"].format(app=b.get("n", key)))
            e.save()
            self.panel.apps.fw_error = False
        else:
            self.panel.apps.fw_error = True
            log(f"firewall change failed for {key}")
        nxt = self.pending_block.pop(key, None)
        if nxt and nxt[0] != (key in e.data["blocked"]):
            self._block(key, nxt[0], nxt[1], nxt[2])

    def _temp_blocks(self):
        e, now = self.engine, time.time()
        for key, b in list(e.data["blocked"].items()):
            until = b.get("until", 0)
            if until and now >= until and key not in e.busy and b.get("p"):
                b["until"] = 0
                by = set(b.get("by") or ["manual"]) - {"manual", "quota"}
                if by:
                    b["by"] = sorted(by)
                else:
                    self.expired.add(key)
                    self._block(key, False)

    def apply_schedules(self):
        e, now = self.engine, datetime.datetime.now()
        wanted = {}
        for r in e.data["schedules"]:
            if not r.get("enabled", True):
                continue
            wb = sched_wants_block(r, now)
            for key, n, pth in rule_targets(e, r):
                wanted[key] = wanted.get(key, False) or wb
                self.meta_extra[key] = {"n": n, "p": pth}
        for key, wb in wanted.items():
            b = e.data["blocked"].get(key)
            has = b is not None and "sched" in (b.get("by") or [])
            if wb and not has:
                self._block_for(key, "sched")
            elif not wb and has:
                self._release(key, "sched")
        for key, b in list(e.data["blocked"].items()):
            if "sched" in (b.get("by") or []) and key not in wanted:
                self._release(key, "sched")

    def rules_changed(self):
        self.apply_schedules()
        pid = self.engine.data.get("active_profile")
        if pid:
            self._activate_profile(pid)

    def on_profile_toggle(self, pid):
        if pid:
            self._activate_profile(pid)
        else:
            self._deactivate_profile()

    def _activate_profile(self, pid):
        e = self.engine
        prof = next((x for x in e.data["profiles"] if x["id"] == pid), None)
        if not prof:
            return
        targets = profile_targets(e, prof)
        new = {k for k, _, _ in targets}
        for key in self.prof_keys - new:
            self._release(key, "prof")
        for key, n, pth in targets:
            self.meta_extra[key] = {"n": n, "p": pth}
            self._block_for(key, "prof")
        self.prof_keys = new
        e.data["active_profile"] = pid
        e.data["prof_keys"] = list(new)
        self.dnd_profile = bool(prof.get("dnd"))
        e.save()
        self.notify(prof["name"], T["p_applied"], force=True)

    def _deactivate_profile(self):
        e = self.engine
        for key in list(self.prof_keys):
            self._release(key, "prof")
        self.prof_keys = set()
        e.data["active_profile"] = None
        e.data["prof_keys"] = []
        self.dnd_profile = False
        e.save()

    def _on_ip_done(self, ip, block, ok):
        e = self.engine
        if not ok:
            log(f"ip rule failed: {ip}")
            return
        e.data["ip_blocks"] = [b for b in e.data["ip_blocks"] if b["ip"] != ip]
        if block:
            e.data["ip_blocks"].append({"ip": ip, "t": time.time()})
        e.save()
        self.notify(T["n_ipb"] if block else T["n_ipr"], ip, force=True)

    def _check_ip(self):
        if self.engine.cfg.get("alert_ip") and self.engine.online:
            self.nettools.fetch_public()

    def _on_public(self, out):
        ip = out.get("ip")
        if not ip:
            return
        e = self.engine
        last = e.data.get("last_ip", "")
        if last and last != ip and e.cfg.get("alert_ip"):
            self.notify(T["n_ip_t"], T["n_ip_m"].format(ip=ip), True)
        e.data["last_ip"] = ip

    def _start_web(self):
        c = self.engine.cfg
        if len(c.get("web_token") or "") < 12:               # توکن قدیمی کوتاه بود؛ توکن امن‌تر می‌سازیم
            c["web_token"] = new_web_token()
            self.engine.save()
        self.web.start(c.get("web_port", 8765), c["web_token"])

    def new_web_token(self):
        c = self.engine.cfg
        c["web_token"] = new_web_token()
        self.engine.save()
        if self.web.srv:
            self.web.stop()
            self._start_web()

    # ── فایروال: هماهنگ‌سازی و پاک‌سازی ──
    def _reconcile_fw(self):
        e = self.engine
        busy_paths = {(e.data["blocked"].get(k) or {}).get("p") for k in e.busy}
        paths = [b.get("p") for b in e.data["blocked"].values() if b.get("p") and b.get("p") not in busy_paths]
        self.blocker.reconcile(paths, [b["ip"] for b in e.data["ip_blocks"]])

    def _fw_clear(self):
        e = self.engine
        names = [Blocker.rule_name(b["p"]) for b in e.data["blocked"].values() if b.get("p")]
        names += ["NabzNet IP " + b["ip"] for b in e.data["ip_blocks"]]
        self.blocker.clear_all(names)

    def _on_fw_cleared(self, n):
        e = self.engine
        e.data["blocked"].clear()
        e.data["ip_blocks"] = []
        e.data["active_profile"], e.data["prof_keys"] = None, []
        self.prof_keys, self.dnd_profile = set(), False
        self.until.clear()
        self.flags.clear()
        self.pending_block.clear()
        e.save()
        self.notify(T["fw_clear_t"], T["fw_clear_m"].format(n=n), force=True)

    # ── تست سرعت خودکار و ذخیره‌ی نتیجه ──
    def _scheduled_speed(self):
        e, c = self.engine, self.engine.cfg
        hrs = c.get("speed_every_h", 0)
        if not hrs or self.tester.running:
            return
        last = (e.data["speed"][-1]["t"] if e.data["speed"] else 0)
        if time.time() - last >= hrs * 3600:
            p = c.get("speed_provider", "cloudflare")
            srv = c.get("speed_server")
            if p in ("ookla", "libre") and not (srv and srv.get("provider") == p):
                p = "cloudflare"
            self._sched_speed = True
            self.tester.start(p, srv, c.get("speed_url", ""), c.get("speed_secs", 7))

    def _on_speed_done(self, res):
        e = self.engine
        if res.get("dl") is not None:
            e.data["speed"].append({k: res.get(k) for k in ("t", "dl", "ul", "ping", "jitter", "server", "provider")})
            del e.data["speed"][:-200]
            e.save()
            if self._sched_speed:
                ul = f"{res['ul']:.1f}" if res.get("ul") is not None else "—"
                self.notify(T["n_sp_t"], T["n_sp_m"].format(dl=f"{res['dl']:.1f}", ul=ul))
        self._sched_speed = False

    # ── تنظیمات ──
    def on_cfg(self, key):
        c = self.engine.cfg
        if key in ("style", "mode"):
            set_style(c["style"], c["mode"])
            self.rebuild_ui()
            return
        elif key == "bits":
            set_bits(c["bits"])
        elif key in ("opacity",):
            self.pill.update()
        elif key == "idle_opacity":
            self.pill.preview_idle()
        elif key in ("frost_level", "panel_alpha"):
            self.panel.apply_glass()
        elif key in ("pill_style", "pill_mode", "pill_lat", "mini_graph", "fade_delay", "pill_scale", "pill_font"):
            self.pill.apply_cfg()
        elif key == "big_on":
            self.show_big(c["big_on"])
        elif key in ("ov_on", "ov_mode", "ov_corner", "ov_opacity", "ov_scale"):
            self.overlay.check()
        elif key == "wu_block":
            self.wu_set(c["wu_block"])
        elif key in ("hotkey", "hotkey_key"):
            self.hotkey.stop()
            if c["hotkey"]:
                self.hotkey.start(c.get("hotkey_key", "N"))
        elif key == "web_on":
            self._start_web() if c["web_on"] else self.web.stop()
        elif key == "lang":
            self.restart()
            return
        self.pill.update()
        self.panel.update()
        QTimer.singleShot(0, self._panel_refresh)

    def on_action(self, name, val):
        if name == "mode":
            self.set_mode(val)
        elif name == "fw_clear":
            self._fw_clear()
        elif name == "report_now":
            self.make_report_now()
        elif name == "wu_allow":
            self.wu_allow_temp(60)
        elif name == "webhook_test":
            fire_webhook(self.engine.cfg.get("webhook_url", ""), "test", "NabzNet", "Webhook OK")
        elif name == "web_token_new":
            self.new_web_token()
        elif name == "restart":
            QTimer.singleShot(600, self.restart)

    def on_cycle(self, step):
        c = self.engine.cfg
        i = PILL_MODES.index(c["pill_mode"]) if c["pill_mode"] in PILL_MODES else 0
        c["pill_mode"] = PILL_MODES[(i + step) % len(PILL_MODES)]
        self.engine.save()
        self.pill.apply_cfg()

    def restart(self):
        self.engine.save()
        try:
            self.server.close()
        except Exception:
            pass
        try:
            subprocess.Popen(launch_argv(), creationflags=0x00000008 if os.name == "nt" else 0)
        except Exception:
            log("restart failed")
            return
        self.quit()

    # ── جای قرص ──
    def place_pill(self):
        scr = QApplication.primaryScreen()
        full, av = scr.geometry(), scr.availableGeometry()
        w, h = self.pill.width(), self.pill.height()
        pos = self.engine.data.get("pos")
        if pos:
            pt = QPoint(int(pos[0]) + w // 2, int(pos[1]) + h // 2)
            if any(sc.geometry().contains(pt) for sc in QApplication.screens()):
                self.pill.move(int(pos[0]), int(pos[1]))
                return
            self.engine.data["pos"] = None
        tb = full.bottom() - av.bottom()
        use_taskbar = (self.engine.data.get("mode") == "taskbar" and tb >= 24
                       and not self.engine.cfg.get("taskbar_blocked"))
        if use_taskbar:
            x = full.right() - w - TRAY_OFFSET
            y = full.bottom() - tb + (tb - h) // 2 + 1
        else:
            x = av.right() - w - 14
            y = av.bottom() - h - 12
        self.pill.move(x, y)

    def on_moved(self, x, y):
        self.engine.data["pos"] = [x, y]
        self.engine.save()

    def set_mode(self, mode):
        self.engine.data["mode"] = mode
        self.engine.data["pos"] = None
        self.engine.cfg["taskbar_blocked"] = False       # با انتخاب دوباره، یک بار دیگر امتحان می‌شود
        self._occ = 0
        self.engine.save()
        self.place_pill()

    # ── پنل و منو ──
    def toggle_panel(self):
        if self.panel.isVisible():
            self.panel.hide()
            return
        if time.time() - self.panel.last_hide < 0.25:
            return
        self.panel.popup_at(self.pill)

    def on_ipc(self):
        c = self.server.nextPendingConnection()
        if c:
            c.close()
        self.reset_pill()
        if not self.panel.isVisible():
            self.panel.popup_at(self.pill)

    def _tray_click(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.toggle_panel()
        elif reason == QSystemTrayIcon.ActivationReason.Context:
            self.show_menu(QCursor.pos())

    def show_menu(self, gpos):
        m = make_menu()
        mode = self.engine.data.get("mode", "taskbar")
        add_act(m, "activity", T["open"], self.toggle_panel)
        add_act(m, "rotate-cw", T["m_showpill"], self.reset_pill)
        m.addSeparator()
        a1 = add_act(m, "layout-grid", T["taskbar"], lambda: self.set_mode("taskbar"))
        a1.setCheckable(True)
        a1.setChecked(mode == "taskbar")
        a2 = add_act(m, "layout-grid", T["float"], lambda: self.set_mode("float"))
        a2.setCheckable(True)
        a2.setChecked(mode == "float")
        m.addSeparator()
        add_act(m, "power", T["quit"], self.quit)
        m.exec(gpos)

    def quit(self):
        self.web.stop()
        self.hotkey.stop()
        self.engine.stop()
        self.tray.hide()
        self.app.quit()
