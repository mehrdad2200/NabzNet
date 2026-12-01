"""تست سرعت چندسرویسه."""
import os
import threading
import time

from PyQt6.QtCore import QObject, pyqtSignal

from nabznet.netutil import _UA, http_json


class SpeedTester(QObject):
    """Cloudflare • Ookla (سرورهای ایران و جستجوی شهر) • LibreSpeed • آدرس دلخواه"""
    progress = pyqtSignal(str, float)      # phase, مقدار
    finished = pyqtSignal(object)
    servers_ready = pyqtSignal(object)
    running = False

    # ── فهرست سرورها ──
    def fetch_servers(self, kind, query=""):
        threading.Thread(target=lambda: self.servers_ready.emit(self._servers(kind, query)), daemon=True).start()

    def _servers(self, kind, query):
        import urllib.parse
        import urllib.request
        out = {"kind": kind, "query": query, "list": [], "err": ""}
        try:
            if kind in ("ookla_near", "ookla_search"):
                url = "https://www.speedtest.net/api/js/servers?engine=js&limit=15"
                if kind == "ookla_search":
                    url += "&search=" + urllib.parse.quote(query)
                for s in http_json(url):
                    out["list"].append(self._norm_ookla(s))
            elif kind == "ookla_iran":
                import xml.etree.ElementTree as ET
                r = urllib.request.urlopen(urllib.request.Request(
                    "https://www.speedtest.net/speedtest-servers-static.php", headers=_UA), timeout=15)
                root = ET.fromstring(r.read())
                for el in root.iter("server"):
                    a = el.attrib
                    if a.get("cc") == "IR" or a.get("country") == "Iran":
                        out["list"].append(self._norm_ookla(a))
                out["list"].sort(key=lambda s: (s["city"], s["sponsor"]))
            elif kind == "libre":
                for s in http_json("https://librespeed.org/backend-servers/servers.php"):
                    base = s.get("server", "")
                    base = ("https:" + base) if base.startswith("//") else base
                    if base and not base.endswith("/"):
                        base += "/"
                    out["list"].append({"provider": "libre", "label": f"{s.get('name', '')}",
                                        "city": s.get("name", ""), "sponsor": s.get("sponsorName", ""),
                                        "base": base, "dl": s.get("dlURL", "garbage.php"),
                                        "ul": s.get("ulURL", "empty.php"), "ping": s.get("pingURL", "empty.php")})
        except Exception as e:
            out["err"] = f"{type(e).__name__}: {str(e)[:60]}"
        return out

    @staticmethod
    def _norm_ookla(s):
        city, sponsor = s.get("name", ""), s.get("sponsor", "")
        dist = s.get("distance")
        label = f"{city} · {sponsor}"
        try:
            if dist not in (None, ""):
                label += f" · {float(dist):.0f} km"
        except Exception:
            pass
        return {"provider": "ookla", "label": label, "city": city, "sponsor": sponsor,
                "host": s.get("host", ""), "url": s.get("url", "")}

    # ── اجرای تست ──
    def start(self, provider, server=None, url="", secs=7):
        if self.running:
            return
        self.running = True
        threading.Thread(target=self._run, args=(provider, server, url, int(secs)), daemon=True).start()

    def _plan(self, provider, server, url):
        import urllib.request
        import random
        rnd = lambda: random.randint(0, 10 ** 9)
        if provider == "cloudflare":
            return {"name": "Cloudflare", "ping": "https://speed.cloudflare.com/__down?bytes=0",
                    "dl": lambda: urllib.request.Request("https://speed.cloudflare.com/__down?bytes=40000000", headers=_UA),
                    "ul": lambda blob: urllib.request.Request("https://speed.cloudflare.com/__up", data=blob,
                                                              headers=_UA, method="POST")}
        if provider == "ookla" and server:
            base = f"http://{server['host']}/speedtest/"
            return {"name": server["label"], "ping": base + f"latency.txt?x={rnd()}",
                    "dl": lambda: urllib.request.Request(base + f"random3000x3000.jpg?x={rnd()}", headers=_UA),
                    "ul": lambda blob: urllib.request.Request(server["url"], data=b"content0=" + blob,
                                                              headers=_UA, method="POST")}
        if provider == "libre" and server:
            base = server["base"]
            return {"name": server["label"], "ping": base + server["ping"] + f"?r={rnd()}",
                    "dl": lambda: urllib.request.Request(base + server["dl"] + f"?ckSize=100&r={rnd()}", headers=_UA),
                    "ul": lambda blob: urllib.request.Request(base + server["ul"], data=blob, headers=_UA,
                                                              method="POST")}
        if provider == "custom" and url:
            return {"name": url[:40], "ping": url, "ul": None,
                    "dl": lambda: urllib.request.Request(url, headers=_UA)}
        raise RuntimeError("no server")

    def _run(self, provider, server, url, secs):
        res = {"dl": None, "ul": None, "ping": None, "jitter": None, "err": "", "t": time.time(),
               "provider": provider, "server": ""}
        try:
            plan = self._plan(provider, server, url)
            res["server"] = plan["name"]
            res["ping"], res["jitter"] = self._ping(plan["ping"])
            if res["ping"] is not None:
                self.progress.emit("ping", res["ping"])
            res["dl"] = self._measure("dl", plan, secs, 4)
            if plan.get("ul"):
                try:
                    res["ul"] = self._measure("ul", plan, max(4, secs - 1), 3)
                except Exception:
                    res["ul"] = None
        except Exception as e:
            res["err"] = str(e)[:80]
        res["t"] = time.time()
        self.running = False
        self.finished.emit(res)

    @staticmethod
    def _ping(url):
        import urllib.request
        ts = []
        for _ in range(4):
            t0 = time.perf_counter()
            try:
                urllib.request.urlopen(urllib.request.Request(url, headers=_UA), timeout=5).read(64)
                ts.append((time.perf_counter() - t0) * 1000)
            except Exception:
                pass
        if not ts:
            return None, None
        jit = sum(abs(a - b) for a, b in zip(ts, ts[1:])) / (len(ts) - 1) if len(ts) > 1 else 0.0
        return min(ts), jit

    def _measure(self, kind, plan, secs, streams):
        import urllib.request
        total = [0]
        stop = time.time() + secs
        blob = os.urandom(1_000_000) if kind == "ul" else None

        def worker():
            try:
                while time.time() < stop:
                    if kind == "dl":
                        with urllib.request.urlopen(plan["dl"](), timeout=8) as r:
                            while time.time() < stop:
                                b = r.read(65536)
                                if not b:
                                    break
                                total[0] += len(b)
                    else:
                        urllib.request.urlopen(plan["ul"](blob), timeout=10).read()
                        total[0] += len(blob)
            except Exception:
                pass

        ths = [threading.Thread(target=worker, daemon=True) for _ in range(streams)]
        t0 = time.time()
        for t in ths:
            t.start()
        while any(t.is_alive() for t in ths):
            time.sleep(0.25)
            el = max(time.time() - t0, 0.1)
            self.progress.emit(kind, total[0] * 8 / el / 1e6)
        el = max(time.time() - t0, 0.1)
        if total[0] == 0:
            raise RuntimeError("no data")
        return total[0] * 8 / el / 1e6
