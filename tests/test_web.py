import json
import threading
import time
import urllib.error
import urllib.request

import pytest

TOKEN, PORT = "tokentoken12", 18780
BASE = f"http://127.0.0.1:{PORT}"


@pytest.fixture(scope="module")
def server(ctrl):
    ctrl.engine.cfg.update(web_port=PORT, web_token=TOKEN)
    ctrl.web.start(PORT, TOKEN)
    assert ctrl.web.srv
    yield ctrl
    ctrl.web.stop()


def _run_in_thread(qapp, fn, timeout=30):
    """HTTP calls run in a worker thread while the Qt loop keeps processing queued signals."""
    box = {}

    def work():
        try:
            box["v"] = fn()
        except Exception as ex:                     # noqa: BLE001
            box["err"] = ex
    th = threading.Thread(target=work)
    th.start()
    t0 = time.time()
    while th.is_alive() and time.time() - t0 < timeout:
        qapp.processEvents()
        time.sleep(0.02)
    th.join()
    for _ in range(20):
        qapp.processEvents()
        time.sleep(0.01)
    if "err" in box:
        raise box["err"]
    return box["v"]


def _get(path, token=TOKEN):
    sep = "&" if "?" in path else "?"
    with urllib.request.urlopen(f"{BASE}{path}{sep}t={token}", timeout=8) as r:
        return r.status, r.read(), r.headers


def _status(path, token=TOKEN):
    try:
        return _get(path, token)[0]
    except urllib.error.HTTPError as e:
        return e.code


def test_pages_and_static_assets(server, qapp):
    def go():
        st, body, _ = _get("/")
        assert st == 200 and TOKEN in body.decode() and "/static/js/main.js" in body.decode()
        for p in ("/static/css/base.css", "/static/css/themes.css", "/static/js/charts.js", "/static/js/widgets.js",
                  "/static/fonts/Vazirmatn-Bold.ttf", "/manifest.json", "/icon.png"):
            assert _status(p) == 200, p
        css = _get("/static/css/base.css")[1].decode()
        assert TOKEN in css and "__TOKEN__" not in css              # font URLs carry the token
        return True
    assert _run_in_thread(qapp, go)


def test_every_api_endpoint_returns_json(server, qapp):
    def go():
        out = {}
        for ep in ("live", "apps", "conns", "map", "tools", "rules", "settings", "log", "system", "history?days=7",
                   "radio", "weather"):
            st, body, _ = _get("/api/" + ep)
            out[ep] = json.loads(body)
            assert st == 200
        return out
    data = _run_in_thread(qapp, go)
    assert "hd" in data["live"] and "hl" in data["live"] and data["live"]["version"]
    assert "snap" in data["system"] and "cpu" in data["system"]["hist"]
    assert data["map"]["mask"] and isinstance(data["radio"], list) and data["radio"]


def test_csv_exports(server, qapp):
    def go():
        res = {}
        for p in ("apps", "history", "conns", "system"):
            st, body, hdr = _get(f"/export/{p}.csv")
            res[p] = (st, body.decode("utf-8"), hdr.get("Content-Disposition"))
        return res
    res = _run_in_thread(qapp, go)
    for p, (st, text, disp) in res.items():
        assert st == 200 and text.startswith("\ufeff") and "attachment" in disp


def test_security(server, qapp):
    def go():
        res = {"bad_token": _status("/api/live", "nope"), "traversal": _status("/static/../config.py"),
               "bad_ext": _status("/static/js/../../__init__.py")}
        req = urllib.request.Request(f"{BASE}/api/cmd?t={TOKEN}", data=b"{}", method="POST")
        try:
            urllib.request.urlopen(req, timeout=5)
        except urllib.error.HTTPError as e:
            res["no_header"] = e.code
        return res
    res = _run_in_thread(qapp, go)
    assert res["bad_token"] == 403 and res["traversal"] == 404 and res["bad_ext"] == 404 and res["no_header"] == 400


def test_post_command_changes_setting(server, qapp, engine):
    def go():
        body = json.dumps({"cmd": "set", "key": "alert_port", "value": False}).encode()
        req = urllib.request.Request(f"{BASE}/api/cmd?t={TOKEN}", data=body, method="POST",
                                     headers={"X-NP": "1", "Content-Type": "application/json"})
        return json.loads(urllib.request.urlopen(req, timeout=5).read())
    assert _run_in_thread(qapp, go)["ok"] is True
    assert engine.cfg["alert_port"] is False
