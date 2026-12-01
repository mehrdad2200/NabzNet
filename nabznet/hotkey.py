"""میان‌بر سراسری صفحه‌کلید."""
import ctypes
import os
import threading

from PyQt6.QtCore import QObject, pyqtSignal

from nabznet.utils import log, log_exc


class Hotkey(QObject):
    """میان‌بر سراسری Ctrl+Alt+<کلید> برای باز و بسته کردن پنل."""
    pressed = pyqtSignal()
    failed = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._tid = None
        self._t = None
        self._vk = 0x4E

    @staticmethod
    def vk_of(key):
        key = (key or "N").upper()
        if len(key) == 1 and key.isalpha():
            return ord(key)
        if key.startswith("F") and key[1:].isdigit() and 1 <= int(key[1:]) <= 12:
            return 0x70 + int(key[1:]) - 1
        return 0x4E

    def start(self, key="N"):
        if os.name != "nt" or self._t is not None:
            return
        self._vk = self.vk_of(key)
        self._t = threading.Thread(target=self._loop, daemon=True)
        self._t.start()

    def _loop(self):
        try:
            from ctypes import wintypes
            u, k = ctypes.windll.user32, ctypes.windll.kernel32
            self._tid = k.GetCurrentThreadId()
            if not u.RegisterHotKey(None, 1, 0x0002 | 0x0001 | 0x4000, self._vk):
                log("global hotkey registration failed")
                self._t = None
                self.failed.emit()
                return
            msg = wintypes.MSG()
            while u.GetMessageW(ctypes.byref(msg), None, 0, 0) != 0:
                if msg.message == 0x0312:
                    self.pressed.emit()
            u.UnregisterHotKey(None, 1)
        except Exception:
            log_exc("hotkey thread")

    def stop(self):
        try:
            if self._tid:
                ctypes.windll.user32.PostThreadMessageW(self._tid, 0x0012, 0, 0)
        except Exception:
            pass
        self._tid, self._t = None, None
