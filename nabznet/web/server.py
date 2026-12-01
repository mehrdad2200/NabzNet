"""سرور داشبورد وب (API، فایل‌های استاتیک، خروجی CSV)."""
import base64
import collections
import csv
import datetime
import hmac
import io
import json
import os
import secrets
import socket
import threading
import time
from pathlib import Path

from PyQt6.QtCore import QBuffer, QByteArray

from nabznet.config import APP_VERSION, DATA_DIR, DEFAULT_CFG, STATES, WEB_CMDS, WEB_SETTINGS
from nabznet.geodata import world_land
from nabznet.i18n import LANG, T
from nabznet.netutil import default_gateway, primary_adapter
from nabznet.reports import build_report
from nabznet.system import run_quiet
from nabznet.ui.draw import make_icon
from nabznet.ui.tab_apps import AppsTab
from nabznet.utils import is_private_ip, log, log_exc
from nabznet.web.services import RADIO_DEFAULT, RadioService, WeatherService
from nabznet.web.sysmon import SysMon


def _csv_safe(v):
    s = "" if v is None else str(v)
    return "'" + s if s[:1] in ("=", "+", "-", "@") else s


def csv_text(header, rows):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(header)
    for r in rows:
        w.writerow([_csv_safe(x) for x in r])
    return "\ufeff" + buf.getvalue()


WEB_STATIC = Path(os.environ.get("NP_WEB_STATIC") or (Path(__file__).resolve().parent / "static"))


WEB_MIME = {".css": "text/css; charset=utf-8", ".js": "application/javascript; charset=utf-8",
            ".html": "text/html; charset=utf-8", ".png": "image/png", ".svg": "image/svg+xml",
            ".ttf": "font/ttf", ".woff2": "font/woff2", ".json": "application/json; charset=utf-8",
            ".ico": "image/x-icon"}


def web_live(e):
    top = sorted(list(e.rates.items()), key=lambda kv: -(kv[1][0] + kv[1][1]))[:6]
    gx = e.data["gx"]
    return {"down": e.sys_down, "up": e.sys_up, "today": list(e.data["sys"]), "peak": list(e.data["peak"]),
            "ping": e.latency, "online": e.online,
            "quota": [{"k": T[k], "u": u, "l": l} for k, u, l in e.quota_info()],
            "gx": {k: sum(gx[k]) for k in ("ir", "world", "lan")},
            "hd": list(e.hist_down)[-120:], "hu": list(e.hist_up)[-120:], "hl": list(e.lat_hist)[-120:],
            "conns": len(e.conns), "apps_n": len(e.data["apps"]), "ip": e.data.get("last_ip", ""),
            "version": APP_VERSION, "name": socket.gethostname(),
            "top": [{"n": e.data["apps"].get(k, {}).get("n", k), "r": r[0] + r[1]} for k, r in top],
            "events": [{"t": t, "k": k, "m": m} for t, k, m in list(e.evlog)[-40:]][::-1]}


def web_apps(e):
    out = {}
    for k, a in list(e.data["apps"].items()):
        out[k] = {"k": k, "n": a["n"], "d": a["d"], "u": a["u"], "r": sum(e.rates.get(k, (0, 0))),
                  "b": k in e.data["blocked"], "p": AppsTab.is_protected(a["n"], a.get("p"))}
    for k, b in list(e.data["blocked"].items()):
        if k not in out:
            out[k] = {"k": k, "n": b.get("n", k), "d": 0, "u": 0, "r": 0, "b": True, "p": False}
    return sorted(out.values(), key=lambda x: -(x["d"] + x["u"]))


def web_conns(e):
    out = []
    for pid, proto, lip, lport, rip, rport, status in list(e.conns)[:600]:
        if not rip or rip.startswith("127.") or rip == "::1":
            continue
        key, name, _ = e.proc_info(pid)
        g = (e.geo.mem.get(rip) or {}).get("d") or {}
        out.append({"n": name, "ip": rip, "port": rport, "st": STATES.get(status, (status or "").title()),
                    "h": e.host_for(rip) or "", "cc": g.get("cc") or ("LAN" if is_private_ip(rip) else ""),
                    "country": g.get("country") or "", "city": g.get("city") or "", "isp": g.get("isp") or ""})
        if len(out) >= 200:
            break
    return out


def web_history(e, days):
    days = max(1, min(60, days))
    ds, apps, doms = [], {}, {}
    for i in range(days - 1, -1, -1):
        iso = e._iso_back(i)
        r = e.day_record(iso)
        ds.append({"l": iso[5:], "d": r["d"] if r else 0, "u": r["u"] if r else 0})
        if r:
            for k, v in (r.get("a") or {}).items():
                a = apps.setdefault(k, [v[0], 0])
                a[1] += v[1] + v[2]
            for k, v in (r.get("dm") or {}).items():
                x = doms.setdefault(k, [k, 0])
                x[1] += v[0] + v[1]
    cyc, s = [], e.cycle_start()
    today = datetime.date.fromisoformat(e.data["date"])
    for _ in range(6):
        nxt, tot, d = e.cycle_next(s), 0, s
        while d < nxt and d <= today:
            r = e.day_record(d.isoformat())
            tot += (r["d"] + r["u"]) if r else 0
            d += datetime.timedelta(days=1)
        cyc.append({"l": s.isoformat()[5:], "v": tot})
        s = e.cycle_start(s - datetime.timedelta(days=1))
    cyc.reverse()
    return {"days": ds, "hours": [h[0] + h[1] for h in e.data["hours"]], "cycles": cyc,
            "apps": [{"n": a[0], "v": a[1]} for a in sorted(apps.values(), key=lambda a: -a[1])[:8]],
            "doms": [{"n": a[0], "v": a[1]} for a in sorted(doms.values(), key=lambda a: -a[1])[:8]]}


def web_map(e):
    agg, byc = {}, {}
    for ip, (d, u) in list(e.map_ips.items()):
        gd = (e.geo.mem.get(ip) or {}).get("d")
        if not gd:
            continue
        cc = gd.get("cc") or "—"
        c = byc.setdefault(cc, {"n": gd.get("country") or cc, "cc": cc, "b": 0})
        c["b"] += d + u
        if gd.get("lat") is None or gd.get("lon") is None:
            continue
        k = (round(float(gd["lat"]), 1), round(float(gd["lon"]), 1))
        agg[k] = agg.get(k, 0) + d + u
    return {"mask": base64.b64encode(world_land()).decode(),
            "marks": [{"lat": k[0], "lon": k[1], "b": v} for k, v in agg.items()],
            "countries": sorted(byc.values(), key=lambda c: -c["b"])[:8]}


def export_apps(e):
    rows = [(a["n"], a["d"], a["u"], a["d"] + a["u"], "yes" if a["b"] else "") for a in web_apps(e)]
    return csv_text(("app", "download_bytes", "upload_bytes", "total_bytes", "blocked"), rows)


def export_history(e, days):
    rows = []
    for i in range(max(1, min(400, days)) - 1, -1, -1):
        iso = e._iso_back(i)
        r = e.day_record(iso)
        rows.append((iso, r["d"] if r else 0, r["u"] if r else 0, (r["d"] + r["u"]) if r else 0,
                     (r.get("pk") or [0, 0])[0] if r else 0, (r.get("pk") or [0, 0])[1] if r else 0))
    return csv_text(("date", "download_bytes", "upload_bytes", "total_bytes", "peak_down_Bps", "peak_up_Bps"), rows)


def export_conns(e):
    rows = [(c["n"], c["ip"], c["port"], c["st"], c["cc"], c["country"], c["city"], c["isp"], c["h"]) for c in web_conns(e)]
    return csv_text(("app", "remote_ip", "port", "state", "cc", "country", "city", "isp", "host"), rows)


def export_system(mon):
    h = mon.data()["hist"]
    rows = list(zip(*[h[k] for k in ("cpu", "ram", "gpu", "ctemp", "gtemp")]))
    return csv_text(("cpu_pct", "ram_pct", "gpu_pct", "cpu_temp_c", "gpu_temp_c"), rows)


def web_settings(e):
    return {k: e.cfg.get(k, DEFAULT_CFG.get(k)) for k in WEB_SETTINGS}


def web_log(n=100):
    try:
        return {"lines": (DATA_DIR / "nabznet.log").read_text("utf-8", "ignore").splitlines()[-n:]}
    except Exception:
        return {"lines": []}


def new_web_token():
    return "".join(secrets.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(12))


def web_url(cfg):
    _, ip, _ = primary_adapter()
    return f"http://{ip or 'PC-IP'}:{cfg.get('web_port', 8765)}/?t={cfg.get('web_token', '')}"


class WebDash:
    """داشبورد وب محلی (فقط شبکه‌ی خانگی/داخلی) با API کامل و فایل‌های استاتیک: http://IP:پورت/?t=توکن"""

    def __init__(self, engine, ctrl=None):
        self.engine, self.ctrl, self.srv, self.port = engine, ctrl, None, 0
        self._gw = ("", 0.0)
        self.icon_png = b""
        self.mon = None
        self.weather = WeatherService()
        self.radio = RadioService()

    def gateway(self):
        if time.time() - self._gw[1] > 120:
            self._gw = (default_gateway(), time.time())
        return self._gw[0]

    def tools(self):
        e = self.engine
        e.multi_until = time.time() + 15                       # پینگ هم‌زمان فقط وقتی کسی نگاه می‌کند
        wt = e.web_tools
        res = lambda k: (wt.get(k) or {}).get("res")
        mtr = [{"ttl": h["ttl"], "ip": h["ip"], "loss": 100.0 * h["lost"] / max(1, h["sent"]),
                "avg": (h["sum"] / (h["sent"] - h["lost"])) if h["sent"] > h["lost"] else None}
               for h in ((res("mtr") or {}).get("hops") or [])]
        return {"ping": [{"h": h, "ms": m["ms"], "hist": list(m["hist"])} for h, m in list(e.multi.items())],
                "speed": list(e.data["speed"])[-12:], "dns": [list(x) for x in (res("dns") or [])],
                "lan": (res("lan") or {}).get("list") or [], "mtr": mtr, "ports": res("ports"), "gw": self.gateway()}

    def rules(self):
        e = self.engine
        act = e.data.get("active_profile")
        return {"profiles": [{"id": p["id"], "name": p["name"], "active": p["id"] == act} for p in e.data["profiles"]],
                "schedules": [{"name": x.get("name", ""), "enabled": bool(x.get("enabled")), "start": x.get("from", ""),
                               "end": x.get("to", "")} for x in e.data["schedules"]],
                "ips": [b["ip"] for b in e.data["ip_blocks"]]}

    def start(self, port, token):
        if self.srv:
            return
        if not token:
            log("web dashboard refused: empty token")
            return
        from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
        from urllib.parse import urlparse, parse_qs
        try:
            ba = QByteArray()
            buf = QBuffer(ba)
            buf.open(QBuffer.OpenModeFlag.WriteOnly)
            make_icon().pixmap(192, 192).save(buf, "PNG")
            self.icon_png = bytes(ba)
        except Exception:
            log_exc("web icon")
        self.mon = SysMon()
        index = (WEB_STATIC / "index.html").read_text("utf-8") if (WEB_STATIC / "index.html").exists() else "<h1>NabzNet</h1>"
        page = (index.replace("__TOKEN__", token).replace("__LANG__", LANG).replace("__VERSION__", APP_VERSION)
                .replace("__DIR__", "rtl" if LANG == "fa" else "ltr"))
        manifest = json.dumps({"name": "NabzNet", "short_name": "NabzNet", "display": "fullscreen",
                               "start_url": f"/?t={token}&display=1", "background_color": "#070b16",
                               "theme_color": "#070b16", "orientation": "any",
                               "icons": [{"src": f"/icon.png?t={token}", "sizes": "192x192", "type": "image/png"}]}).encode()
        me, eng, static_root = self, self.engine, WEB_STATIC.resolve()
        fails = collections.defaultdict(list)
        tok = token.encode()
        CSP = ("default-src 'none'; img-src 'self' data: http: https:; style-src 'self' 'unsafe-inline'; "
               "script-src 'self'; connect-src 'self'; media-src http: https:; font-src 'self'; "
               "manifest-src 'self'; base-uri 'none'; form-action 'none'")

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _send(self, code, body, ctype="text/plain; charset=utf-8", extra=None):
                self.send_response(code)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("Referrer-Policy", "no-referrer")
                self.send_header("Content-Security-Policy", CSP)
                for k, v in (extra or {}).items():
                    self.send_header(k, v)
                self.end_headers()
                self.wfile.write(body)

            def _json(self, obj):
                self._send(200, json.dumps(obj, ensure_ascii=False, default=str).encode("utf-8"),
                           "application/json; charset=utf-8")

            def _csv(self, name, text):
                self._send(200, text.encode("utf-8"), "text/csv; charset=utf-8",
                           {"Content-Disposition": f'attachment; filename="{name}"'})

            def _auth(self, u):
                ip = self.client_address[0]
                if ip.startswith("::ffff:"):
                    ip = ip[7:]
                if not is_private_ip(ip):                       # فقط شبکه‌ی محلی
                    self._send(403, b"forbidden")
                    return False
                now = time.time()
                if len(fails) > 200:
                    fails.clear()
                recent = [t for t in fails[ip] if now - t < 60]
                fails[ip] = recent
                if len(recent) >= 10:
                    self._send(429, b"too many attempts")
                    return False
                given = parse_qs(u.query).get("t", [""])[0]
                if not hmac.compare_digest(given.encode(), tok):
                    recent.append(now)
                    self._send(403, b"forbidden")
                    return False
                return True

            def _static(self, rel):
                f = (static_root / rel).resolve()
                if static_root not in f.parents or not f.is_file() or f.suffix.lower() not in WEB_MIME:
                    return self._send(404, b"not found")
                data = f.read_bytes()
                if f.suffix.lower() == ".css":                  # آدرس فونت‌ها هم به توکن نیاز دارد
                    data = data.replace(b"__TOKEN__", token.encode())
                self._send(200, data, WEB_MIME[f.suffix.lower()])

            def do_GET(self):
                u = urlparse(self.path)
                if not self._auth(u):
                    return
                try:
                    p, q = u.path, parse_qs(u.query)
                    arg = lambda k, d="": (q.get(k) or [d])[0]
                    if p == "/":
                        return self._send(200, page.encode("utf-8"), "text/html; charset=utf-8")
                    if p.startswith("/static/"):
                        return self._static(p[8:])
                    if p == "/manifest.json":
                        return self._send(200, manifest, "application/manifest+json")
                    if p == "/icon.png":
                        return self._send(200, me.icon_png or b"", "image/png")
                    if p == "/report":
                        return self._send(200, build_report(eng, 7).encode("utf-8"), "text/html; charset=utf-8")
                    if p == "/export/apps.csv":
                        return self._csv("nabznet-apps.csv", export_apps(eng))
                    if p == "/export/history.csv":
                        return self._csv("nabznet-history.csv", export_history(eng, int(arg("days", "30"))))
                    if p == "/export/conns.csv":
                        return self._csv("nabznet-connections.csv", export_conns(eng))
                    if p == "/export/system.csv":
                        return self._csv("nabznet-system.csv", export_system(me.mon))
                    api = {"/api/live": lambda: web_live(eng), "/api/apps": lambda: web_apps(eng),
                           "/api/conns": lambda: web_conns(eng), "/api/map": lambda: web_map(eng),
                           "/api/tools": me.tools, "/api/rules": me.rules, "/api/settings": lambda: web_settings(eng),
                           "/api/log": web_log, "/api/system": lambda: me.mon.data(),
                           "/api/weather": lambda: me.weather.get(arg("city")),
                           "/api/radio": lambda: me.radio.search(arg("q"), arg("cc"), arg("tag")) if (arg("q") or arg("cc") or arg("tag")) else RADIO_DEFAULT,
                           "/api/history": lambda: web_history(eng, int(arg("days", "14")))}
                    fn = api.get(p)
                    if fn is None:
                        return self._send(404, b"not found")
                    self._json(fn())
                except Exception:
                    log_exc("web GET " + self.path[:40])
                    self._send(500, b"error")

            def do_POST(self):
                u = urlparse(self.path)
                if not self._auth(u):
                    return
                if self.headers.get("X-NP") != "1" or u.path != "/api/cmd":
                    return self._send(400, b"bad request")
                try:
                    n = int(self.headers.get("Content-Length", "0"))
                    if n <= 0 or n > 4096:
                        return self._send(413, b"too large")
                    d = json.loads(self.rfile.read(n).decode("utf-8"))
                    c = str(d.pop("cmd", ""))
                    if me.ctrl is None or c not in WEB_CMDS:
                        return self._send(400, b"unknown command")
                    me.ctrl.web_cmd.emit(c, d)
                    self._json({"ok": True})
                except Exception:
                    log_exc("web POST")
                    self._send(400, b"bad request")

        try:
            self.srv = ThreadingHTTPServer(("0.0.0.0", int(port)), H)
        except Exception as ex:
            log(f"web dashboard failed: {ex}")
            self.srv = None
            return
        self.port = int(port)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        run_quiet(["netsh", "advfirewall", "firewall", "delete", "rule", "name=NabzNet Web"], timeout=15)
        run_quiet(["netsh", "advfirewall", "firewall", "add", "rule", "name=NabzNet Web", "dir=in",
                   "action=allow", "protocol=TCP", f"localport={port}", "profile=private",
                   "remoteip=LocalSubnet"], timeout=15)
        log(f"web dashboard on port {port}")

    def stop(self):
        if self.mon:
            self.mon.stop()
            self.mon = None
        if self.srv:
            try:
                self.srv.shutdown()
                self.srv.server_close()
            except Exception:
                pass
            self.srv = None
            run_quiet(["netsh", "advfirewall", "firewall", "delete", "rule", "name=NabzNet Web"], timeout=15)
