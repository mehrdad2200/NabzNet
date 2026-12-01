# -*- coding: utf-8 -*-
"""
Demo harness for NabzNet (screenshots / docs / manual UI testing on any OS).

It runs the REAL application code (engine tick, controller, panel, web dashboard) but replaces
the Windows-only data sources (WinDivert, psutil counters, ping, connection table) with synthetic,
deterministic-looking demo traffic. Nothing here touches your network or your real data:
a throw-away data directory is used.

    python tools/demo_harness.py serve --lang en --style aurora --port 8765
    python tools/make_screenshots.py            # drives this harness and writes docs/screenshots/*

Not part of the shipped application.
"""
import argparse
import datetime
import json
import math
import os
import random
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# ───────────────────────── synthetic world ─────────────────────────
# key, display name, exe path, avg down KB/s, avg up KB/s
APPS = [
    ("chrome.exe",      "Google Chrome",     r"C:\Program Files\Google\Chrome\Application\chrome.exe", 820, 60),
    ("telegram.exe",    "Telegram",          r"C:\Users\Demo\AppData\Roaming\Telegram Desktop\Telegram.exe", 210, 140),
    ("steam.exe",       "Steam",             r"C:\Program Files (x86)\Steam\steam.exe", 1650, 25),
    ("spotify.exe",     "Spotify",           r"C:\Users\Demo\AppData\Roaming\Spotify\Spotify.exe", 160, 8),
    ("code.exe",        "Visual Studio Code", r"C:\Users\Demo\AppData\Local\Programs\Microsoft VS Code\Code.exe", 70, 22),
    ("onedrive.exe",    "OneDrive",          r"C:\Program Files\Microsoft OneDrive\OneDrive.exe", 90, 310),
    ("zoom.exe",        "Zoom",              r"C:\Users\Demo\AppData\Roaming\Zoom\bin\Zoom.exe", 260, 240),
    ("firefox.exe",     "Firefox",           r"C:\Program Files\Mozilla Firefox\firefox.exe", 300, 30),
    ("discord.exe",     "Discord",           r"C:\Users\Demo\AppData\Local\Discord\Discord.exe", 55, 18),
    ("svchost.exe",     "svchost.exe",       r"C:\Windows\System32\svchost.exe", 40, 12),
]
BLOCKED = [("qbittorrent.exe", "qBittorrent", r"C:\Program Files\qBittorrent\qbittorrent.exe"),
           ("adobeupdater.exe", "Adobe Updater", r"C:\Program Files\Common Files\Adobe\Updater\AdobeUpdater.exe")]
# host, base domain, ip, cc, country, city, isp, lat, lon, weight
DOMAINS = [
    ("rr3.googlevideo.com", "googlevideo.com", "142.250.185.14", "DE", "Germany", "Frankfurt", "Google LLC", 50.11, 8.68, 9),
    ("api.telegram.org",    "telegram.org",    "149.154.167.220", "NL", "Netherlands", "Amsterdam", "Telegram Messenger", 52.37, 4.89, 5),
    ("cdn.cloudflare.net",  "cloudflare.net",  "104.16.132.229", "US", "United States", "San Francisco", "Cloudflare, Inc.", 37.77, -122.42, 6),
    ("steamcontent.com",    "steamcontent.com", "162.254.197.40", "AT", "Austria", "Vienna", "Valve Corporation", 48.2, 16.37, 8),
    ("aparat.com",          "aparat.com",      "185.147.178.21", "IR", "Iran", "Tehran", "Aparat", 35.69, 51.39, 4),
    ("digikala.com",        "digikala.com",    "5.202.100.100",  "IR", "Iran", "Tehran", "Digikala", 35.7, 51.42, 3),
    ("spotify.com",         "spotify.com",     "35.186.224.25",  "SE", "Sweden", "Stockholm", "Spotify AB", 59.33, 18.07, 3),
    ("zoom.us",             "zoom.us",         "170.114.52.2",   "US", "United States", "Ashburn", "Zoom Video", 39.04, -77.49, 3),
    ("github.com",          "github.com",      "140.82.121.4",   "GB", "United Kingdom", "London", "GitHub, Inc.", 51.5, -0.12, 2),
    ("onedrive.live.com",   "live.com",        "13.107.42.12",   "IE", "Ireland", "Dublin", "Microsoft", 53.35, -6.26, 3),
    ("discord.gg",          "discord.gg",      "162.159.128.233", "FR", "France", "Paris", "Cloudflare, Inc.", 48.85, 2.35, 2),
    ("firefox.com",         "firefox.com",     "34.107.221.82",  "BE", "Belgium", "Brussels", "Google LLC", 50.85, 4.35, 1),
]
LOCAL_IP = "192.168.1.23"
PIDS = {1000 + i: a for i, a in enumerate(APPS)}


def _wave(t, period, phase=0.0):
    return 0.5 + 0.5 * math.sin(2 * math.pi * t / period + phase)


def prepare_env(lang="fa", style="aurora", mode="dark", extra_cfg=None):
    os.environ["APPDATA"] = tempfile.mkdtemp(prefix="nabznet-demo-")
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    d = Path(os.environ["APPDATA"]) / "NabzNet"
    d.mkdir(parents=True, exist_ok=True)
    cfg = {"lang": lang, "style": style, "mode": mode, "pinned": True, "web_on": False,
           "daily_gb": 6, "monthly_gb": 150, "night_on": True, "night_gb": 40, "price_gb": 0,
           "geo_on": True, "hotkey": False, "newapp_mode": "allow", "alert_new": False, "lan_watch": False,
           "cycle_cal": "jalali" if lang == "fa" else "gregorian", "cycle_day": 1}
    cfg.update(extra_cfg or {})
    (d / "data.json").write_text(json.dumps({"cfg": cfg, "seeded": False}), "utf-8")


def patch_engine():
    from nabznet import engine as E

    def io(self):
        t = time.time()
        d = u = 0
        with self.lock:
            for i, (key, name, path, kd, ku) in enumerate(APPS):
                burst = 0.35 + 1.3 * _wave(t, 23 + i * 7, i) * (0.6 + 0.8 * random.random())
                dd, uu = int(kd * 1024 * burst), int(ku * 1024 * burst)
                self.meta[key] = (name, path)
                self.win_down[key] += dd
                self.win_up[key] += uu
                d += dd
                u += uu
            for host, base, ip, *_r, w in DOMAINS:
                self.sni_cache[ip] = host
                self.win_ip[ip][0] += int(w * 40 * 1024 * random.random())
                self.win_ip[ip][1] += int(w * 5 * 1024 * random.random())
        return d, u

    def noop_loop(self):
        self.sniff_state = "running"

    def ping_loop(self):
        while self.running:
            ms = 24 + 14 * random.random() + (60 if random.random() < 0.03 else 0)
            self.samples.append(ms)
            s = list(self.samples)
            self.jitter = sum(abs(a - b) for a, b in zip(s, s[1:])) / max(1, len(s) - 1)
            self.latency, self.online = ms, True
            self.lat_sent += 1
            self.lat_hist.append(ms)
            self.multi = {h: 20 + 40 * random.random() for h in self.cfg.get("ping_list", [])}
            self.multi_until = time.time() + 9999
            time.sleep(1)

    def refresh_ports(self):
        conns = []
        n = 0
        for pid, a in PIDS.items():
            for host, base, ip, *_ in random.Random(pid).sample(DOMAINS, 3):
                n += 1
                conns.append((pid, "TCP", LOCAL_IP, 50000 + n, ip, 443, "ESTABLISHED"))
        self.conns = conns

    def proc_info(self, pid):
        a = PIDS.get(pid)
        return (a[0], a[1], a[2]) if a else (f"pid{pid}", f"PID {pid}", None)

    E.Engine._io = io
    E.Engine._sniff_loop = noop_loop
    E.Engine._multi_loop = noop_loop
    E.Engine._wifi_loop = noop_loop
    E.Engine._ping_loop = ping_loop
    E.Engine._refresh_ports = refresh_ports
    E.Engine.proc_info = proc_info


def patch_sysmon():
    """Fake CPU/RAM/GPU/disks/processes so screenshots never show the machine they were made on."""
    from nabznet.web import server as S, sysmon as M, services as V
    GB = 1024 ** 3

    def sample(self):
        now = time.time()
        cpu = 18 + 22 * _wave(now, 31) + 6 * random.random()
        ram = 46 + 8 * _wave(now, 47, 1)
        gl = 14 + 30 * _wave(now, 41, 2)
        ct, gt = 52 + 10 * _wave(now, 37), 49 + 9 * _wave(now, 29)
        for k, v in (("cpu", cpu), ("ram", ram), ("gpu", gl), ("ctemp", ct), ("gtemp", gt)):
            self.hist[k].append(float(v))
        self.snap = {
            "t": now, "cpu": round(cpu, 1), "cores": [round(max(0, cpu + random.uniform(-14, 14)), 1) for _ in range(12)],
            "freq": 3700 + int(600 * _wave(now, 20)), "cpu_n": 12, "cpu_name": "Intel(R) Core(TM) i7-12700H",
            "ram": {"used": int(ram / 100 * 32 * GB), "total": 32 * GB, "pct": round(ram, 1)},
            "swap": {"used": int(1.2 * GB), "total": 6 * GB, "pct": 20.0},
            "gpu": {"name": "NVIDIA GeForce RTX 3060", "load": round(gl, 1), "mem_used": int(2.4 * GB),
                    "mem_total": 6 * GB, "temp": round(gt, 1), "fan": 38.0, "power": 41.0},
            "temps": {"cpu": round(ct, 1), "gpu": round(gt, 1)},
            "disks": [{"m": "C:", "used": int(312 * GB), "total": int(476 * GB), "pct": 65.5},
                      {"m": "D:", "used": int(1100 * GB), "total": int(1863 * GB), "pct": 59.0}],
            "dio": {"r": 6.5e6 * random.random(), "w": 2.2e6 * random.random()},
            "battery": None, "uptime": 3 * 3600 + 1260,
            "procs": {"cpu": [{"n": n, "v": round(v * (0.7 + 0.6 * random.random()), 1)} for n, v in
                              (("chrome.exe", 6.1), ("Code.exe", 3.4), ("steam.exe", 2.2), ("Telegram.exe", 1.1), ("explorer.exe", 0.7))],
                      "mem": [{"n": n, "v": int(v * GB)} for n, v in
                              (("chrome.exe", 3.4), ("Code.exe", 1.6), ("Telegram.exe", 0.6), ("steam.exe", 0.5), ("explorer.exe", 0.3))]},
            "os": "Windows 11", "host": "DESKTOP-DEMO"}

    M.SysMon._sample = sample
    M.SysMon._read_disks = staticmethod(lambda: [])

    def weather(self, city):
        d = [(0, 14, 5, 0), (2, 15, 6, 10), (3, 12, 4, 20), (61, 10, 3, 70), (1, 13, 4, 0), (0, 16, 6, 0)]
        base = datetime.date.today()
        return {"city": "Tehran", "country": "Iran", "lat": 35.69, "lon": 51.39, "temp": 11.4, "feels": 9.8, "hum": 48,
                "wind": 9.0, "pres": 1018, "code": 2, "day": 0, "tz": "Asia/Tehran",
                "daily": [{"d": (base + datetime.timedelta(days=i)).isoformat(), "code": c, "max": mx, "min": mn, "p": p}
                          for i, (c, mx, mn, p) in enumerate(d)]}

    V.WeatherService.get = weather
    S.socket.gethostname = lambda: "DESKTOP-DEMO"


def seed_history(ctrl, lang):
    e = ctrl.engine
    rnd = random.Random(7)
    today = datetime.date.fromisoformat(e.data["date"])
    for back in range(1, 61):
        iso = (today - datetime.timedelta(days=back)).isoformat()
        weekend = (today - datetime.timedelta(days=back)).weekday() >= 4
        k = (1.5 if weekend else 1.0) * (0.6 + 0.8 * rnd.random())
        apps, td, tu = {}, 0, 0
        for key, name, path, kd, ku in APPS:
            d, u = int(kd * 1024 * 1500 * k * rnd.random()), int(ku * 1024 * 1500 * k * rnd.random())
            apps[key] = [name, d, u, path]
            td += d
            tu += u
        dm = {base: [int(w * 90e6 * k * rnd.random()), int(w * 8e6 * rnd.random())] for _h, base, _i, *_x, w in DOMAINS}
        hours = [[int(td / 24 * (0.2 + 1.6 * _wave(h, 24, -2.2)) * rnd.random()), int(tu / 24 * rnd.random())] for h in range(24)]
        rec = {"d": td, "u": tu, "h": hours, "a": apps, "dm": dm, "pk": [td / 4000, tu / 4000],
               "m": [0] * 1440, "mu": 1, "gx": {"ir": [td // 6, tu // 6], "world": [td * 5 // 6, tu * 5 // 6], "lan": [td // 40, tu // 40]}}
        e.db.put(iso, rec)
    e.data["days"] = e.db.load_all()
    now = time.time()
    for host, base, ip, cc, country, city, isp, lat, lon, w in DOMAINS:
        e.geo.mem[ip] = {"t": now, "d": {"cc": cc, "country": country, "city": city, "isp": isp, "lat": lat, "lon": lon}}
        e.map_ips[ip] = [int(w * 60e6), int(w * 6e6)]
    e.data["hours"] = [[int(2e8 * (0.2 + 1.6 * _wave(h, 24, -2.2))), int(2e7 * _wave(h, 24, -2))] for h in range(24)]
    e.data["peak"] = [6.4e6, 1.1e6]
    e.data["gx"] = {"ir": [3.1e9, 2e8], "world": [9.4e9, 8e8], "lan": [4e8, 2e8]}
    e.data["blocked"] = {k: {"n": n, "p": p} for k, n, p in BLOCKED}
    e.data["last_ip"] = "91.98.14.77"
    e.data["sys"] = [int(3.2e9), int(4.1e8)]
    for t, k, m in ((-4200, "new", "New app: Zoom"), (-3100, "quota", "80% of the daily quota used"),
                    (-1800, "online", "Connection restored"), (-900, "offline", "Connection lost"),
                    (-300, "port", "Unusual port 4444 used by an unknown process")):
        e.evlog.append((now + t, k, m))
    for i in range(60):
        e.hist_down.append(1.2e6 * (0.3 + 0.7 * _wave(i, 28)) * (0.8 + 0.4 * random.random()))
        e.hist_up.append(2.2e5 * (0.3 + 0.7 * _wave(i, 17, 1)) * (0.8 + 0.4 * random.random()))
        e.lat_hist.append(26 + 12 * random.random())


def build_controller(lang="fa", style="aurora", mode="dark", extra_cfg=None):
    """Returns (QApplication, Controller) running on demo data."""
    prepare_env(lang, style, mode, extra_cfg)
    patch_engine()
    patch_sysmon()
    from PyQt6.QtWidgets import QApplication
    from nabznet.controller import Controller
    from nabznet.theme import load_fonts
    from nabznet.ui.widgets import tooltip_qss
    app = QApplication.instance() or QApplication([])
    app.setQuitOnLastWindowClosed(False)
    load_fonts()
    app.setStyleSheet(tooltip_qss())
    ctrl = Controller(app)
    seed_history(ctrl, lang)
    return app, ctrl


def serve(args):
    app, ctrl = build_controller(args.lang, args.style, args.mode)
    ctrl.engine.cfg.update(web_port=args.port, web_token=args.token, web_on=True)
    ctrl.web.start(args.port, args.token)
    print(f"READY http://127.0.0.1:{args.port}/?t={args.token}", flush=True)
    sys.exit(app.exec())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["serve"])
    ap.add_argument("--lang", default="en")
    ap.add_argument("--style", default="aurora")
    ap.add_argument("--mode", default="dark")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--token", default="demo-token-1234")
    serve(ap.parse_args())
