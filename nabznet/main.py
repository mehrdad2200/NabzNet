"""نقطه‌ی ورود برنامه."""
import os
import sys
import threading
import time

from PyQt6.QtGui import QFont
from PyQt6.QtNetwork import QLocalSocket
from PyQt6.QtWidgets import QApplication

from nabznet.cli import handle as handle_cli
from nabznet.config import APP_NAME, DATA_DIR, IPC_NAME, migrate_legacy_data
from nabznet.controller import Controller
from nabznet.system import is_admin, relaunch_as_admin, run_quiet
from nabznet.theme import load_fonts
from nabznet.ui.draw import make_icon
from nabznet.ui.widgets import tooltip_qss
from nabznet.utils import log, message_box


def diagnose():
    """python nabznet.py --diag   (در CMD با Administrator)"""
    import traceback
    print("Admin:", is_admin())
    print("Python:", sys.version)
    print("Log file:", DATA_DIR / "nabznet.log")
    try:
        import pydivert
        print("pydivert import: OK", getattr(pydivert, "__version__", ""))
    except Exception:
        traceback.print_exc()
        return
    try:
        w = pydivert.WinDivert("true", layer=pydivert.Layer.NETWORK, flags=pydivert.Flag.SNIFF)
        w.open()
        print("WinDivert open: OK")
    except Exception:
        traceback.print_exc()
        return
    cnt = {"n": 0}

    def reader():
        try:
            while True:
                w.recv()
                cnt["n"] += 1
        except Exception:
            pass
    threading.Thread(target=reader, daemon=True).start()
    print("Capturing 5 seconds - open a website now...")
    time.sleep(5)
    print("Packets seen:", cnt["n"])
    try:
        w.close()
    except Exception:
        pass
    code, out = run_quiet(["netsh", "advfirewall", "show", "currentprofile", "state"])
    print("Firewall query code:", code)
    print(out.strip()[:300])


def main():
    rc = handle_cli(sys.argv)          # installer helpers: --autostart on|off, --uninstall-cleanup
    if rc is not None:
        sys.exit(rc)
    migrate_legacy_data()
    if "--diag" in sys.argv:
        diagnose()
        return
    log(f"start admin={is_admin()} frozen={getattr(sys, 'frozen', False)} argv={sys.argv}")
    if os.name == "nt" and not is_admin():
        r = relaunch_as_admin()
        if r <= 32:
            message_box("NabzNet needs Administrator access.\nنبض‌نت برای کار کردن به دسترسی Administrator نیاز دارد.")
        sys.exit(0)
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    sock = QLocalSocket()
    sock.connectToServer(IPC_NAME)
    if sock.waitForConnected(500):
        sock.write(b"show")
        sock.flush()
        sock.waitForBytesWritten(500)
        log("second instance: asked the running one to show itself")
        sys.exit(0)

    app.setApplicationName(APP_NAME)
    fam = load_fonts()
    f = QFont(fam, 9)
    f.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
    f.setHintingPreference(QFont.HintingPreference.PreferNoHinting)
    app.setFont(f)
    try:
        app.controller = Controller(app)   # keeps the controller alive
        app.setWindowIcon(make_icon())
        app.setStyleSheet(tooltip_qss())
    except Exception:
        import traceback
        log("FATAL in Controller: " + traceback.format_exc())
        message_box("NabzNet failed to start. Details:\n" + str(DATA_DIR / "nabznet.log"))
        sys.exit(1)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
