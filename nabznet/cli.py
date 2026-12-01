"""Command-line helpers used by the Windows installer / uninstaller (no UI, no Qt event loop).

    NabzNet.exe --autostart on|off     create / remove the "start with Windows" scheduled task
    NabzNet.exe --uninstall-cleanup    remove NabzNet firewall rules, undo the Windows Update guard, remove the autostart task
"""
import json

from nabznet.config import DATA_FILE
from nabznet.firewall import Blocker, UpdateGuard
from nabznet.system import set_autostart
from nabznet.utils import log, log_exc


def autostart(argv):
    i = argv.index("--autostart")
    val = argv[i + 1].lower() if len(argv) > i + 1 else "on"
    ok = set_autostart(val in ("on", "1", "true", "yes"))
    log(f"cli --autostart {val}: {'ok' if ok else 'failed'}")
    return 0 if ok else 1


def uninstall_cleanup():
    """Leave the PC as it was before NabzNet: no leftover blocks, no disabled Windows Update, no autostart task."""
    try:
        names = set(Blocker.list_rules() or set()) | {"NabzNet Web"}
        for name in names:
            Blocker._fw_del(name)
        log(f"cli cleanup: {len(names)} firewall rule name(s) removed")
    except Exception:
        log_exc("cli cleanup firewall")
    try:
        cfg = json.loads(DATA_FILE.read_text("utf-8")).get("cfg", {}) if DATA_FILE.exists() else {}
        if cfg.get("wu_block"):
            UpdateGuard.disable()
    except Exception:
        log_exc("cli cleanup update guard")
    try:
        set_autostart(False)
    except Exception:
        log_exc("cli cleanup autostart")
    return 0


def handle(argv):
    """Returns an exit code if a CLI flag was handled, else None."""
    if "--autostart" in argv:
        return autostart(argv)
    if "--uninstall-cleanup" in argv:
        return uninstall_cleanup()
    return None
