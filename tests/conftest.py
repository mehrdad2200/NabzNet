"""pytest setup: headless Qt, throw-away data directory, shared app/controller fixtures."""
import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["APPDATA"] = tempfile.mkdtemp(prefix="nabznet-test-")      # DATA_DIR is derived from it at import time
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest  # noqa: E402


@pytest.fixture(scope="session")
def qapp():
    from PyQt6.QtWidgets import QApplication
    from nabznet.theme import load_fonts
    app = QApplication.instance() or QApplication([])
    load_fonts()
    return app


@pytest.fixture(scope="session")
def ctrl(qapp):
    from nabznet.controller import Controller
    c = Controller(qapp)
    c.engine.cfg["pinned"] = True                    # the offscreen platform has no active window: keep the panel open
    c.panel.popup_at(c.pill)
    qapp.processEvents()
    return c


@pytest.fixture(scope="session")
def engine(ctrl):
    return ctrl.engine
