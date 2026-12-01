"""توابع مخصوص ویندوز: ادمین، اجرای خودکار، اجرای فرمان."""
import ctypes
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

from nabznet.config import NOWIN, TASK_NAME


def foreground_fullscreen():
    """آیا پنجره‌ی فعال تمام‌صفحه است؟ (بازی/ویدیو) فقط ویندوز"""
    if os.name != "nt":
        return False
    try:
        from ctypes import wintypes
        u = ctypes.windll.user32
        hwnd = u.GetForegroundWindow()
        if not hwnd:
            return False
        cls = ctypes.create_unicode_buffer(64)
        u.GetClassNameW(hwnd, cls, 64)
        if cls.value in ("WorkerW", "Progman", "Shell_TrayWnd", "Shell_SecondaryTrayWnd"):
            return False
        rc = wintypes.RECT()
        u.GetWindowRect(hwnd, ctypes.byref(rc))

        class MI(ctypes.Structure):
            _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT), ("rcWork", wintypes.RECT),
                        ("dwFlags", wintypes.DWORD)]
        mi = MI()
        mi.cbSize = ctypes.sizeof(MI)
        mon = u.MonitorFromWindow(hwnd, 2)
        if not u.GetMonitorInfoW(mon, ctypes.byref(mi)):
            return False
        m = mi.rcMonitor
        return rc.left <= m.left and rc.top <= m.top and rc.right >= m.right and rc.bottom >= m.bottom
    except Exception:
        return False


def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def _entry_script():
    """مسیر اسکریپت راه‌انداز: run_nabznet.pyw کنار بسته (وقتی با python -m nabznet اجرا شده باشد)."""
    argv0 = Path(os.path.abspath(sys.argv[0]))
    if argv0.name == "__main__.py":
        script = argv0.parent.parent / "run_nabznet.pyw"
        if script.exists():
            return str(script)
    return str(argv0)


def launch_command():
    if getattr(sys, "frozen", False):
        return sys.executable, ""
    exe = sys.executable
    pw = Path(exe).with_name("pythonw.exe")
    if pw.exists():
        exe = str(pw)
    return exe, f'"{_entry_script()}"'


def launch_argv():
    if getattr(sys, "frozen", False):
        return [sys.executable]
    exe = sys.executable
    pw = Path(exe).with_name("pythonw.exe")
    if pw.exists():
        exe = str(pw)
    return [exe, _entry_script()]


def relaunch_as_admin():
    exe, args = launch_command()
    return ctypes.windll.shell32.ShellExecuteW(None, "runas", exe, args, None, 1)


def run_quiet(args, timeout=None):
    try:
        r = subprocess.run(args, capture_output=True, text=True, errors="ignore", timeout=timeout,
                           creationflags=NOWIN if os.name == "nt" else 0)
    except subprocess.TimeoutExpired:
        return 1, "timeout"
    except OSError as ex:                      # برنامه‌ی مورد نظر وجود ندارد (مثلاً netsh روی سیستم غیرویندوزی)
        return 127, str(ex)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def keep_on_top(widget):
    try:
        hwnd = int(widget.winId())
        ctypes.windll.user32.SetWindowPos(hwnd, -1, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010)
    except Exception:
        pass


def open_path(path):
    try:
        os.startfile(path)            # noqa
    except Exception:
        pass


def autostart_enabled():
    try:
        return run_quiet(["schtasks", "/query", "/tn", TASK_NAME])[0] == 0
    except Exception:
        return False


def set_autostart(on):
    try:
        if not on:
            run_quiet(["schtasks", "/delete", "/tn", TASK_NAME, "/f"])
            return True
        exe, args = launch_command()
        user = f"{os.environ.get('USERDOMAIN', '')}\\{os.environ.get('USERNAME', '')}"
        workdir = os.path.dirname(os.path.abspath(sys.argv[0]))
        xml = f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.4" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <Triggers><LogonTrigger><Enabled>true</Enabled><UserId>{xml_escape(user)}</UserId></LogonTrigger></Triggers>
  <Principals><Principal id="Author"><UserId>{xml_escape(user)}</UserId>
    <LogonType>InteractiveToken</LogonType><RunLevel>HighestAvailable</RunLevel></Principal></Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <ExecutionTimeLimit>PT0S</ExecutionTimeLimit>
    <Enabled>true</Enabled>
  </Settings>
  <Actions Context="Author"><Exec><Command>{xml_escape(exe)}</Command>
    <Arguments>{xml_escape(args)}</Arguments><WorkingDirectory>{xml_escape(workdir)}</WorkingDirectory></Exec></Actions>
</Task>"""
        tmp = Path(tempfile.gettempdir()) / "nabznet_task.xml"
        tmp.write_text(xml, encoding="utf-16")
        code, _ = run_quiet(["schtasks", "/create", "/tn", TASK_NAME, "/xml", str(tmp), "/f"])
        return code == 0
    except Exception:
        return False
