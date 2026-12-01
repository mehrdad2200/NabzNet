import random
import time

import pytest
from PyQt6.QtWidgets import QScrollArea

from nabznet.config import PROTECTED
from nabznet.theme import STYLES
from nabznet.ui.floating import NewAppCard
from nabznet.ui.pill import PILL_SHAPES
from nabznet.ui.widgets import ChoiceGrid, NumStepper, Slider


def _feed(engine):
    engine.online, engine.sys_down, engine.sys_up, engine.latency = True, 2.5e6, 3.4e5, 45.0
    for _ in range(60):
        engine.hist_down.append(random.random() * 3e6)
        engine.hist_up.append(random.random() * 5e5)


def test_all_tabs_render(ctrl, qapp):
    for i in range(7):
        ctrl.panel.set_tab(i)
        qapp.processEvents()
        assert ctrl.panel.grab().width() > 100


@pytest.mark.parametrize("style", sorted(STYLES))
def test_theme_switch_rebuilds_panel_and_keeps_tab(ctrl, engine, qapp, style):
    ctrl.panel.set_tab(6)
    engine.cfg["style"] = style
    ctrl.on_cfg("style")
    qapp.processEvents()
    assert ctrl.panel.stack.currentIndex() == 6


def test_settings_content_never_wider_than_panel(ctrl, qapp):
    ctrl.panel.set_tab(6)
    qapp.processEvents()
    inner = ctrl.panel.settings.findChild(QScrollArea).widget()
    assert inner.minimumSizeHint().width() <= 400


def test_every_pill_shape_renders_both_and_single(ctrl, engine, qapp):
    _feed(engine)
    engine.cfg["pill_anim"] = False
    for shape in PILL_SHAPES:
        for mode in ("both", "down", "up", "sum"):
            engine.cfg.update(pill_style=shape, pill_mode=mode)
            ctrl.pill.apply_cfg()
            ctrl.pill.refresh()
            img = ctrl.pill.grab().toImage()
            assert img.width() > 10 and img.height() > 10
    engine.cfg.update(pill_style="capsule", pill_mode="both")
    ctrl.pill.apply_cfg()


def test_pill_scale_font_and_pulse(ctrl, engine):
    engine.cfg.update(pill_style="capsule", pill_mode="both", pill_anim=True)
    ctrl.pill.apply_cfg()
    base = ctrl.pill.width()
    engine.cfg.update(pill_scale=150, pill_font="Tahoma")
    ctrl.pill.apply_cfg()
    assert ctrl.pill.width() > base * 1.4
    engine.cfg.update(pill_scale=100, pill_font="")
    ctrl.pill.apply_cfg()
    ctrl.pill.refresh()
    engine.data["peak"][0] = max(engine.data["peak"][0], 1) * 3
    ctrl.pill.refresh()
    assert ctrl.pill._pulse > 0.9


def test_sliders_apply_live(ctrl, engine):
    ctrl.panel.set_tab(6)
    for s in ctrl.panel.settings.findChildren(Slider):
        s.value = 33
        s.changed.emit(33)
        s.done.emit()
    for key in ("frost_level", "panel_alpha", "opacity", "idle_opacity"):
        assert engine.cfg[key] == 33


def test_time_stepper_wraps_around_midnight(ctrl):
    ctrl.panel.set_tab(6)
    st = [s for s in ctrl.panel.settings.findChildren(NumStepper) if s.wrap][0]
    st.value = 1439
    st._bump(1, 1)
    assert st.value == 0


def test_choice_grid_is_flexible(ctrl):
    ctrl.panel.set_tab(6)
    grids = ctrl.panel.settings.findChildren(ChoiceGrid)
    assert grids and all(g.minimumWidth() < g.sizeHint().width() for g in grids)


def test_new_app_prompt_flow(ctrl, engine, qapp):
    ctrl._first_run = False
    ctrl._on_new_app({"key": "zzapp", "name": "ZZApp", "path": "/bin/ls"})
    assert isinstance(ctrl.newapp_card, NewAppCard)
    ctrl.newapp_card._decide("block1h")
    qapp.processEvents()
    assert engine.data["decisions"]["zzapp"] == "block1h" and ctrl.newapp_card is None
    ctrl._on_new_app({"key": "yyapp", "name": "YY", "path": "/bin/ls"})
    ctrl.newapp_card._decide("allow")
    qapp.processEvents()
    ctrl._on_new_app({"key": "yyapp", "name": "YY", "path": "/bin/ls"})        # already decided: must not ask again
    assert ctrl.newapp_card is None
    engine.cfg["newapp_mode"] = "block"
    ctrl._on_new_app({"key": "blk", "name": "B", "path": "/bin/ls"})
    assert engine.data["decisions"]["blk"] == "block"
    engine.cfg["newapp_mode"] = "ask"


def test_protected_apps_are_listed():
    assert "svchost.exe" in {p.lower() for p in PROTECTED}


def test_big_widget_and_overlay(ctrl, engine, qapp):
    ctrl.show_big(True)
    qapp.processEvents()
    assert ctrl.big is not None and ctrl.big.grab().width() > 100
    ctrl.show_big(False)
    assert ctrl.big is None
    engine.cfg.update(ov_on=True, ov_mode="always")
    ctrl.overlay.check()
    assert ctrl.overlay.isVisible()
    engine.cfg["ov_on"] = False
    ctrl.overlay.check()


def test_dns_list_add_and_remove(ctrl, engine):
    tools = ctrl.panel.tools
    tools._fill_dns()
    n0 = tools.dns_list.count()
    engine.cfg["dns_custom"] = [["My", "10.1.1.1", ""]]
    tools._fill_dns()
    assert tools.dns_list.count() == n0 + 1
    tools.dns_list.setCurrentRow(tools.dns_list.count() - 1)
    tools._dns_del()
    assert tools.dns_list.count() == n0
    tools._dns_reset_list()
    assert tools.dns_list.count() == n0


def test_connections_map_view(ctrl, engine, qapp):
    engine.geo.mem["8.8.8.8"] = {"t": time.time(), "d": {"cc": "US", "country": "United States", "lat": 37.4,
                                                          "lon": -122.0, "city": "Mountain View"}}
    engine.map_ips["8.8.8.8"] = [1e6, 2e5]
    ctrl.panel.set_tab(2)
    conns = ctrl.panel.conns
    conns.view.set_value("map")
    conns._on_view()
    conns._refresh_map()
    qapp.processEvents()
    assert conns.mapw.marks
    conns.view.set_value("conn")
    conns._on_view()
