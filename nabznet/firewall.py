"""قطع اینترنت با Windows Firewall و جلوگیری از آپدیت ویندوز."""
import hashlib
import os
import threading

import psutil
from PyQt6.QtCore import QObject, pyqtSignal

from nabznet.system import run_quiet
from nabznet.utils import log, log_exc


class Blocker(QObject):
    done = pyqtSignal(str, bool, bool)   # key, want_blocked, ok
    ip_done = pyqtSignal(str, bool, bool)
    cleared = pyqtSignal(int)

    @staticmethod
    def list_rules():
        """نام قانون‌های «NabzNet …» که واقعاً در فایروال وجود دارند (None = پرس‌وجو ممکن نشد)."""
        code, out = run_quiet(["powershell", "-NoProfile", "-NonInteractive", "-Command",
                               "Get-NetFirewallRule -DisplayName 'NabzNet*' -ErrorAction SilentlyContinue | "
                               "ForEach-Object { $_.DisplayName }"], timeout=40)
        if code != 0:
            return None
        return {ln.strip() for ln in out.splitlines() if ln.strip().startswith("NabzNet")}

    @staticmethod
    def _fw_add(name, match):
        ok = True
        for direction in ("out", "in"):
            code, _ = run_quiet(["netsh", "advfirewall", "firewall", "add", "rule", f"name={name}",
                                 f"dir={direction}", "action=block", match, "enable=yes", "profile=any"])
            ok = ok and code == 0
        return ok

    @staticmethod
    def _fw_del(name):
        run_quiet(["netsh", "advfirewall", "firewall", "delete", "rule", f"name={name}"])

    def reconcile(self, paths, ips):
        """هماهنگ‌سازی قانون‌های واقعی فایروال با داده‌های برنامه: قانون‌های یتیم پاک و قانون‌های گمشده ساخته می‌شوند."""
        threading.Thread(target=self._reconcile, args=(list(paths), list(ips)), daemon=True).start()

    def _reconcile(self, paths, ips):
        try:
            have = self.list_rules()
            if have is None:
                log("firewall reconcile skipped (cannot list rules)")
                return
            want = {self.rule_name(p): ("program=" + p) for p in paths if p}
            want.update({"NabzNet IP " + ip: ("remoteip=" + ip) for ip in ips})
            removed = added = 0
            for name in have:
                if name.startswith(("NabzNet Block ", "NabzNet IP ")) and name not in want:
                    self._fw_del(name)
                    removed += 1
            for name, match in want.items():
                if name not in have and self._fw_add(name, match):
                    added += 1
            log(f"firewall reconcile: removed {removed} orphan rule(s), re-added {added} missing rule(s)")
        except Exception:
            log_exc("reconcile")

    def clear_all(self, extra_names):
        threading.Thread(target=self._clear_all, args=(list(extra_names),), daemon=True).start()

    def _clear_all(self, extra):
        n = 0
        try:
            names = (self.list_rules() or set()) | set(extra)
            for name in names:
                if name.startswith(("NabzNet Block ", "NabzNet IP ")):
                    self._fw_del(name)
                    n += 1
        except Exception:
            log_exc("clear_all")
        self.cleared.emit(n)

    def apply_ip(self, ip, block):
        threading.Thread(target=self._run_ip, args=(ip, block), daemon=True).start()

    def _run_ip(self, ip, block):
        ok = True
        name = "NabzNet IP " + ip
        try:
            run_quiet(["netsh", "advfirewall", "firewall", "delete", "rule", f"name={name}"])
            if block:
                for direction in ("out", "in"):
                    code, _ = run_quiet(["netsh", "advfirewall", "firewall", "add", "rule", f"name={name}",
                                         f"dir={direction}", "action=block", f"remoteip={ip}", "enable=yes",
                                         "profile=any"])
                    ok = ok and code == 0
                if not ok:
                    run_quiet(["netsh", "advfirewall", "firewall", "delete", "rule", f"name={name}"])
        except Exception:
            ok = False
        self.ip_done.emit(ip, block, ok)

    @staticmethod
    def rule_name(path):
        return "NabzNet Block " + hashlib.md5(path.lower().encode("utf-8")).hexdigest()[:10]

    def apply(self, key, path, block):
        threading.Thread(target=self._run, args=(key, path, block), daemon=True).start()

    def _run(self, key, path, block):
        ok = True
        try:
            name = self.rule_name(path)
            run_quiet(["netsh", "advfirewall", "firewall", "delete", "rule", f"name={name}"])
            if block:
                for direction in ("out", "in"):
                    code, _ = run_quiet(["netsh", "advfirewall", "firewall", "add", "rule",
                                         f"name={name}", f"dir={direction}", "action=block",
                                         f"program={path}", "enable=yes", "profile=any"])
                    ok = ok and code == 0
                if not ok:
                    run_quiet(["netsh", "advfirewall", "firewall", "delete", "rule", f"name={name}"])
        except Exception:
            ok = False
        self.done.emit(key, block, ok)


WU_SERVICES = ("wuauserv", "UsoSvc", "BITS", "DoSvc", "WaaSMedicSvc")


WU_FW = ("wuauserv", "UsoSvc", "BITS", "DoSvc")


WU_POLICY = (
    (r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU", "NoAutoUpdate", 1),
    (r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU", "AUOptions", 1),
    (r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate", "DoNotConnectToWindowsUpdateInternetLocations", 1),
    (r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate", "DisableWindowsUpdateAccess", 1),
    (r"SOFTWARE\Policies\Microsoft\Windows\DeliveryOptimization", "DODownloadMode", 100),
)


class UpdateGuard:
    """قطع دائمی دانلود آپدیت ویندوز: سرویس‌ها + سیاست رجیستری + قانون فایروال؛ نگهبان هر ۶۰ ثانیه چک می‌کند."""

    @staticmethod
    def _policy(on):
        if os.name != "nt":
            return
        import winreg
        for path, name, val in WU_POLICY:
            try:
                if on:
                    k = winreg.CreateKeyEx(winreg.HKEY_LOCAL_MACHINE, path, 0,
                                           winreg.KEY_SET_VALUE | winreg.KEY_WOW64_64KEY)
                    winreg.SetValueEx(k, name, 0, winreg.REG_DWORD, val)
                else:
                    k = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path, 0,
                                       winreg.KEY_SET_VALUE | winreg.KEY_WOW64_64KEY)
                    winreg.DeleteValue(k, name)
                winreg.CloseKey(k)
            except FileNotFoundError:
                pass
            except OSError:
                log_exc("wu policy")

    @staticmethod
    def _svc(name, disabled):
        if os.name != "nt":
            return
        if disabled:
            run_quiet(["sc", "stop", name], timeout=25)
            code, _ = run_quiet(["sc", "config", name, "start=", "disabled"], timeout=20)
            if code != 0 and name == "WaaSMedicSvc":              # سرویس محافظت‌شده؛ از طریق رجیستری
                try:
                    import winreg
                    k = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Services\WaaSMedicSvc",
                                       0, winreg.KEY_SET_VALUE | winreg.KEY_WOW64_64KEY)
                    winreg.SetValueEx(k, "Start", 0, winreg.REG_DWORD, 4)
                    winreg.CloseKey(k)
                except Exception:
                    log("WaaSMedicSvc is protected; could not disable")
        else:
            run_quiet(["sc", "config", name, "start=", "delayed-auto" if name in ("BITS", "DoSvc") else "demand"],
                      timeout=20)

    @staticmethod
    def _fw(on):
        if os.name != "nt":
            return
        for s in WU_FW:
            nm = f"NabzNet WinUpdate {s}"
            run_quiet(["netsh", "advfirewall", "firewall", "delete", "rule", f"name={nm}"], timeout=15)
            if on:
                run_quiet(["netsh", "advfirewall", "firewall", "add", "rule", f"name={nm}", "dir=out",
                           "action=block", f"service={s}", "enable=yes", "profile=any"], timeout=15)

    @classmethod
    def enable(cls):
        cls._policy(True)
        for s in WU_SERVICES:
            cls._svc(s, True)
        cls._fw(True)
        log("windows update blocked")

    @classmethod
    def disable(cls):
        cls._fw(False)
        cls._policy(False)
        for s in WU_SERVICES:
            cls._svc(s, False)
        log("windows update allowed again")

    @staticmethod
    def drift():
        """سرویس‌هایی که ویندوز دوباره روشن یا فعال کرده"""
        out = []
        if os.name != "nt":
            return out
        for s in WU_SERVICES:
            try:
                sv = psutil.win_service_get(s).as_dict()
                if sv.get("status") == "running" or sv.get("start_type") != "disabled":
                    out.append(s)
            except Exception:
                pass
        return out

    @classmethod
    def enforce(cls, names):
        for s in names:
            cls._svc(s, True)
