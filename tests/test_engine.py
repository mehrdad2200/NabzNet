import datetime
import json
import time

from nabznet.config import DATA_DIR, DEFAULT_CFG
from nabznet.engine import Engine
from nabznet.reports import build_report, save_report


def _blank_engine():
    e = Engine.__new__(Engine)
    e.data = {"cfg": dict(DEFAULT_CFG), "days": {}, "hours": None, "peak": None, "mins": None, "app_reg": {},
              "domains": {}, "known": []}
    for k in ("schedules", "profiles", "known_dev", "speed", "groups", "prof_keys", "ip_blocks"):
        e.data[k] = []
    return e


def test_cycle_calendars(engine):
    cfg = engine.cfg
    cfg["cycle_cal"], cfg["cycle_day"] = "jalali", 1
    start = engine.cycle_start(datetime.date(2026, 11, 22))
    assert start == datetime.date(2026, 11, 22) and engine.cycle_next(start) == datetime.date(2026, 12, 22)
    cfg["cycle_cal"], cfg["cycle_day"] = "gregorian", 15
    assert engine.cycle_start(datetime.date(2026, 11, 22)) == datetime.date(2026, 11, 15)
    assert engine.cycle_start(datetime.date(2026, 11, 10)) == datetime.date(2026, 10, 15)


def test_night_window_is_minute_precise(engine):
    cfg = engine.cfg
    cfg.update(night_on=True, night_start=23 * 60 + 30, night_end=6 * 60 + 15)
    rec = {"d": 0, "u": 0, "h": [[0, 0]] * 24, "m": [1] * 1440, "mu": 1024}
    assert engine.night_of(rec) == ((1440 - (23 * 60 + 30)) + (6 * 60 + 15)) * 1024
    old = {"d": 0, "u": 0, "h": [[60, 60]] * 24}                # old records only have hourly buckets: prorated
    assert abs(engine.night_of(old) - 120 * ((1440 - (23 * 60 + 30) + 6 * 60 + 15) / 60)) < 1
    cfg["night_on"] = False


def test_config_migration_hours_to_minutes():
    e = _blank_engine()
    (DATA_DIR).mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "data.json").write_text(json.dumps(
        {"cfg": {"night_start": 0, "night_end": 6, "quiet_start": 23, "quiet_end": 7, "frost": False}}), "utf-8")
    e.load()
    c = e.data["cfg"]
    assert (c["night_end"], c["quiet_start"], c["quiet_end"], c["frost_level"]) == (360, 1380, 420, 0)


def test_corrupt_data_falls_back_to_backup():
    (DATA_DIR / "data.json").write_text("{broken", "utf-8")
    (DATA_DIR / "data.bak").write_text('{"cfg":{"daily_gb":7}}', "utf-8")
    e = _blank_engine()
    e.load()
    assert e.data["cfg"]["daily_gb"] == 7
    assert list(DATA_DIR.glob("data.corrupt-*.json"))


def test_domestic_international_split(engine):
    engine.geo.enabled = True
    now = time.time()
    engine.geo.mem["8.8.8.8"] = {"t": now, "d": {"cc": "US", "country": "United States"}}
    engine.geo.mem["37.1.1.1"] = {"t": now, "d": {"cc": "IR", "country": "Iran"}}
    engine.data["gx"] = {"ir": [0, 0], "world": [0, 0], "lan": [0, 0]}
    engine.map_ips.clear()
    engine._classify({"8.8.8.8": (1000, 500), "37.1.1.1": (2000, 100), "192.168.1.5": (10, 10)})
    gx = engine.data["gx"]
    assert gx["ir"] == [2000, 100] and gx["world"] == [1000, 500] and gx["lan"] == [10, 10]
    engine.pend_ip["9.9.9.9"] = [10, 10, now - 100]               # unresolved for too long -> counted as international
    engine._classify({})
    assert "9.9.9.9" not in engine.pend_ip


def test_html_report(engine):
    for d in range(1, 4):
        engine.data["days"][engine._iso_back(d)] = {
            "d": 5e8, "u": 1e8, "h": [[1e6, 1e5]] * 24, "a": {"chrome": ["Chrome", 3e8, 5e7, "/x"]},
            "dm": {"google.com": [1e8, 1e7]}, "pk": [1e6, 1e5], "gx": {"ir": [1e8, 1e7], "world": [3e8, 1e7], "lan": [1, 1]}}
    html = build_report(engine, 7)
    assert "<svg" in html and "Chrome" in html and html.rstrip().endswith("</html>")
    assert save_report(engine, "manual", 7).exists()
