"""Installer helpers (nabznet.cli) and the application icon files."""
from pathlib import Path

from PIL import Image

from nabznet import cli

ASSETS = Path(__file__).resolve().parents[1] / "nabznet" / "assets"


def test_no_flag_means_normal_start():
    assert cli.handle(["NabzNet.exe"]) is None


def test_autostart_flag(monkeypatch):
    calls = []
    monkeypatch.setattr(cli, "set_autostart", lambda on: calls.append(on) or True)
    assert cli.handle(["x", "--autostart", "on"]) == 0
    assert cli.handle(["x", "--autostart", "off"]) == 0
    assert calls == [True, False]


def test_autostart_failure_gives_nonzero(monkeypatch):
    monkeypatch.setattr(cli, "set_autostart", lambda on: False)
    assert cli.handle(["x", "--autostart", "on"]) == 1


def test_uninstall_cleanup_removes_everything(monkeypatch):
    removed, auto = [], []
    monkeypatch.setattr(cli.Blocker, "list_rules", staticmethod(lambda: {"NabzNet Block abc", "NabzNet IP 1.2.3.4"}))
    monkeypatch.setattr(cli.Blocker, "_fw_del", staticmethod(lambda n: removed.append(n)))
    monkeypatch.setattr(cli, "set_autostart", lambda on: auto.append(on) or True)
    assert cli.handle(["x", "--uninstall-cleanup"]) == 0
    assert set(removed) == {"NabzNet Block abc", "NabzNet IP 1.2.3.4", "NabzNet Web"}
    assert auto == [False]


def test_uninstall_cleanup_survives_unreadable_rule_list(monkeypatch):
    monkeypatch.setattr(cli.Blocker, "list_rules", staticmethod(lambda: None))
    monkeypatch.setattr(cli.Blocker, "_fw_del", staticmethod(lambda n: None))
    monkeypatch.setattr(cli, "set_autostart", lambda on: True)
    assert cli.handle(["x", "--uninstall-cleanup"]) == 0


def test_icon_files_exist_and_ico_has_all_sizes():
    ico = Image.open(ASSETS / "nabznet.ico")
    assert {(16, 16), (32, 32), (48, 48), (256, 256)} <= set(ico.info["sizes"])
    assert Image.open(ASSETS / "nabznet.png").size == (512, 512)
