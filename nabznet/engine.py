"""موتور اصلی: شمارش ترافیک، برنامه‌ها، سهمیه، هشدارها."""
import calendar
import collections
import csv
import datetime
import json
import os
import shutil
import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import psutil

from nabznet.config import DATA_DIR, DATA_FILE, DEFAULT_CFG, GB, HIST
from nabznet.geo import GeoCache
from nabznet.i18n import T
from nabznet.netutil import (
    VIRTUAL_NIC_RE, base_domain, parse_sni, ping_once, primary_adapter, wifi_info)
from nabznet.storage import HistoryDB
from nabznet.theme import OLD_THEMES, STYLES
from nabznet.utils import fmt_date, g2j, is_private_ip, j2g, jalali_month_len, log, log_exc


class Engine:
    """
    • سرعت کل سیستم: psutil          • سهم هر برنامه: WinDivert (pydivert) + نگاشت پورت→PID
    • دامنه‌ها: SNI در TLS ClientHello    • تأخیر: ICMP/TCP به هر مقصد
    • تاریخچه‌ی ۳۶۵ روزه: SQLite     • سهمیه: دوره‌ی دلخواه + بسته‌ی شبانه + پیش‌بینی
    """
    RETENTION = 365

    def __init__(self):
        self.lock = threading.Lock()
        self.running = True
        self.win_down = collections.defaultdict(int)
        self.win_up = collections.defaultdict(int)
        self.win_ip = collections.defaultdict(lambda: [0, 0])
        self.sni_cache = {}
        self.meta = {}
        self.rates = {}
        self.port_map = {}
        self.pid_info = {}
        self.pending = {}
        self.sniff_state = "starting"
        self.sniff_error = ""
        self._w = None
        self._last_prune = 0.0

        self.sys_down = 0.0
        self.sys_up = 0.0
        self.hist_down = collections.deque([0.0] * HIST, maxlen=HIST)
        self.hist_up = collections.deque([0.0] * HIST, maxlen=HIST)
        self.sess = [0, 0]
        self.t_start = time.time()

        self.latency = None
        self.jitter = None
        self.samples = collections.deque(maxlen=20)
        self.online = True
        self.lat_hist = collections.deque([0.0] * HIST, maxlen=HIST)
        self.lat_sent = 0
        self.lat_lost = 0
        self.multi = {}
        self.multi_until = 0.0
        self.wifi = None
        self.wifi_hist = collections.deque([0.0] * HIST, maxlen=HIST)

        self.events = []
        self.map_ips = {}                      # ip -> [دریافت، ارسال] امروز (برای نقشه)
        self.pend_ip = {}                      # IPهایی که هنوز کشورشان معلوم نشده
        self.evlog = collections.deque(maxlen=300)   # رویدادها برای داشبورد وب
        self.web_tools = {}                    # آخرین نتیجه‌ی ابزارها برای وب
        self.busy = set()
        self.quota_level = 0
        self.conns = []
        self.rdns_cache = {}
        self._rdns_pending = set()
        self._pool = ThreadPoolExecutor(max_workers=4)
        self._ppool = ThreadPoolExecutor(max_workers=8)

        self.data = {"date": "", "sys": [0, 0], "apps": {}, "blocked": {}, "pos": None,
                     "mode": "taskbar", "cfg": dict(DEFAULT_CFG), "hours": [[0, 0] for _ in range(24)],
                     "peak": [0, 0], "days": {}, "known": [], "speed": [], "domains": {},
                     "schedules": [], "profiles": [], "known_dev": [], "prof_blocked": [],
                     "groups": [], "seeded": False, "active_profile": None, "prof_keys": [],
                     "ip_blocks": [], "last_ip": "", "app_reg": {}, "mins": [0] * 1440,
                     "gx": {"ir": [0, 0], "world": [0, 0], "lan": [0, 0]}, "decisions": {}, "lan_alerted": []}
        self._last_bak = 0.0
        self._last_prune_t = time.time()
        self._prev_nic, self._nic_t, self._nic_set = {}, 0.0, None
        self.load()
        self.known = set(self.data["known"])
        self.db = HistoryDB(DATA_DIR / "history.db")
        self._load_days()
        self._roll_day()
        self.geo = GeoCache(self.db)
        self.geo.enabled = bool(self.cfg.get("geo_on", True))

        self._io()                                   # مقدار اولیه‌ی شمارنده‌ها
        self._t = time.time()

        for fn in (self._sniff_loop, self._port_loop, self._ping_loop, self._multi_loop, self._wifi_loop):
            threading.Thread(target=fn, daemon=True).start()

    @property
    def cfg(self):
        return self.data["cfg"]

    # ── ذخیره / بارگذاری ──
    def load(self):
        d = None
        for f in (DATA_FILE, DATA_FILE.with_suffix(".bak")):
            if not f.exists():
                continue
            try:
                d = json.loads(f.read_text("utf-8"))
                if f != DATA_FILE:
                    log("data.json was unreadable -> restored from data.bak")
                break
            except Exception:
                log_exc("load " + f.name)
                if f == DATA_FILE:                       # فایل خراب را کنار می‌گذاریم تا از بین نرود
                    try:
                        os.replace(f, DATA_DIR / f"data.corrupt-{int(time.time())}.json")
                    except Exception:
                        pass
        d = d if isinstance(d, dict) else {}
        for k in self.data:
            if k != "cfg" and k in d:
                self.data[k] = d[k]
        saved = d.get("cfg") or {}
        self.data["cfg"] = {**DEFAULT_CFG, **saved}
        c = self.data["cfg"]
        if "theme" in c:
            c["style"] = OLD_THEMES.get(c.pop("theme"), "aurora")
        if c.get("style") not in STYLES:
            c["style"] = "aurora"
        if saved.get("tm_v") != 2:                       # مهاجرت: ساعت → دقیقه
            for k in ("night_start", "night_end", "quiet_start", "quiet_end"):
                if k in saved:
                    try:
                        c[k] = int(saved[k]) * 60
                    except Exception:
                        c[k] = DEFAULT_CFG[k]
            c["tm_v"] = 2
        if "frost_level" not in saved and saved.get("frost") is False:
            c["frost_level"] = 0
        self._validate()

    def _validate(self):
        if not isinstance(self.data["days"], dict):
            self.data["days"] = {}
        h = self.data.get("hours")
        if not (isinstance(h, list) and len(h) == 24):
            self.data["hours"] = [[0, 0] for _ in range(24)]
        m = self.data.get("mins")
        if not (isinstance(m, list) and len(m) == 1440):
            self.data["mins"] = [0] * 1440
        gx = self.data.get("gx")
        if not (isinstance(gx, dict) and all(isinstance(gx.get(k), list) and len(gx[k]) == 2
                                             for k in ("ir", "world", "lan"))):
            self.data["gx"] = {"ir": [0, 0], "world": [0, 0], "lan": [0, 0]}
        if not isinstance(self.data.get("decisions"), dict):
            self.data["decisions"] = {}
        if not isinstance(self.data.get("lan_alerted"), list):
            self.data["lan_alerted"] = []
        if not (isinstance(self.data.get("peak"), list) and len(self.data["peak"]) == 2):
            self.data["peak"] = [0, 0]
        for k in ("schedules", "profiles", "known_dev", "speed", "groups", "prof_keys", "ip_blocks"):
            if not isinstance(self.data.get(k), list):
                self.data[k] = []
        if not isinstance(self.data.get("app_reg"), dict):
            self.data["app_reg"] = {}
        if not isinstance(self.data.get("domains"), dict):
            self.data["domains"] = {}

    def _load_days(self):
        old = self.data.get("days") or {}
        for d, rec in old.items():                  # مهاجرت از data.json قدیمی
            try:
                self.db.put(d, rec)
            except Exception:
                pass
        self.data["days"] = self.db.load_all()

    def save(self):
        try:
            DATA_DIR.mkdir(parents=True, exist_ok=True)
            self.data["known"] = list(self.known)[-3000:]
            d = {k: v for k, v in self.data.items() if k != "days"}
            tmp = DATA_FILE.with_suffix(".tmp")
            tmp.write_text(json.dumps(d, ensure_ascii=False), "utf-8")
            now = time.time()
            if DATA_FILE.exists() and now - self._last_bak > 600:      # نسخه‌ی پشتیبان چرخشی
                shutil.copy2(DATA_FILE, DATA_FILE.with_suffix(".bak"))
                self._last_bak = now
            os.replace(tmp, DATA_FILE)
        except Exception:
            log_exc("save")

    def _roll_day(self):
        today = datetime.date.today().isoformat()
        old = self.data.get("date")
        if old == today:
            return
        if old and (self.data["sys"][0] + self.data["sys"][1] > 0):
            top = sorted(self.data["apps"].items(), key=lambda kv: -(kv[1]["d"] + kv[1]["u"]))[:40]
            doms = sorted(self.data["domains"].items(), key=lambda kv: -(kv[1][0] + kv[1][1]))[:60]
            rec = {"d": self.data["sys"][0], "u": self.data["sys"][1], "h": self.data["hours"],
                   "a": {k: [v["n"], v["d"], v["u"], v.get("p")] for k, v in top},
                   "dm": {k: v for k, v in doms}, "pk": self.data["peak"],
                   "m": [x >> 10 for x in self.data["mins"]], "mu": 1024, "gx": self.data["gx"]}
            self.data["days"][old] = rec
            self.db.put(old, rec)
        cutoff = (datetime.date.today() - datetime.timedelta(days=self.RETENTION)).isoformat()
        for k in [k for k in self.data["days"] if k < cutoff]:
            self.data["days"].pop(k, None)
        self.db.delete_before(cutoff)
        self.data.update({"date": today, "sys": [0, 0], "apps": {}, "domains": {},
                          "hours": [[0, 0] for _ in range(24)], "peak": [0, 0], "mins": [0] * 1440,
                          "gx": {"ir": [0, 0], "world": [0, 0], "lan": [0, 0]}})
        self.map_ips.clear()
        self.pend_ip.clear()

    def reset_stats(self):
        self.data.update({"sys": [0, 0], "apps": {}, "hours": [[0, 0] for _ in range(24)], "domains": {},
                          "peak": [0, 0], "days": {}, "speed": [], "mins": [0] * 1440,
                          "gx": {"ir": [0, 0], "world": [0, 0], "lan": [0, 0]}})
        self.map_ips.clear()
        self.pend_ip.clear()
        self.db.clear()
        self.sess = [0, 0]
        self.save()

    # ── پشتیبان‌گیری ──
    def export_backup(self, path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"app": "nabznet", "version": 3, "data": self.data}, f, ensure_ascii=False)

    def import_backup(self, path):
        with open(path, encoding="utf-8") as f:
            j = json.load(f)
        d = j["data"]
        if j.get("app") != "nabznet" or not isinstance(d, dict):
            raise ValueError("bad backup")
        days = d.pop("days", {}) or {}
        for k, v in d.items():
            if k in self.data:
                self.data[k] = v
        self.data["cfg"] = {**DEFAULT_CFG, **(d.get("cfg") or {})}
        self.db.clear()
        for k, v in days.items():
            self.db.put(k, v)
        self.data["days"] = days
        self._validate()
        self.save()

    # ── تاریخچه و سهمیه ──
    def day_record(self, iso):
        if iso == self.data["date"]:
            return {"d": self.data["sys"][0], "u": self.data["sys"][1], "h": self.data["hours"],
                    "a": {k: [v["n"], v["d"], v["u"], v.get("p")] for k, v in self.data["apps"].items()},
                    "dm": self.data["domains"], "pk": self.data["peak"], "m": self.data["mins"], "mu": 1, "gx": self.data["gx"]}
        return self.data["days"].get(iso)

    def _iso_back(self, i):
        today = datetime.date.fromisoformat(self.data["date"])
        return (today - datetime.timedelta(days=i)).isoformat()

    def series(self, n):
        out = []
        for i in range(n - 1, -1, -1):
            iso = self._iso_back(i)
            r = self.day_record(iso)
            out.append((iso, r["d"] if r else 0, r["u"] if r else 0))
        return out

    def rolling(self, n):
        return sum(d + u for _, d, u in self.series(n))

    def top_apps(self, n):
        agg = {}
        for i in range(n):
            r = self.day_record(self._iso_back(i))
            if not r:
                continue
            for k, (name, d, u, p) in r["a"].items():
                a = agg.setdefault(k, [name, 0, 0, p])
                a[1] += d
                a[2] += u
        return sorted(agg.values(), key=lambda a: -(a[1] + a[2]))

    def top_domains(self, n, limit=100):
        agg = {}
        for i in range(n):
            r = self.day_record(self._iso_back(i))
            if not r:
                continue
            for k, (d, u) in (r.get("dm") or {}).items():
                a = agg.setdefault(k, [0, 0])
                a[0] += d
                a[1] += u
        rows = [(k, v[0], v[1]) for k, v in agg.items()]
        rows.sort(key=lambda r: -(r[1] + r[2]))
        return rows[:limit]

    def heatmap(self, weeks=4):
        """ماتریس ۷×۲۴ میانگین مصرف (بایت) بر حسب روز هفته (دوشنبه=۰) و ساعت."""
        sums = [[0.0] * 24 for _ in range(7)]
        counts = [0] * 7
        for i in range(weeks * 7):
            iso = self._iso_back(i)
            r = self.day_record(iso)
            wd = datetime.date.fromisoformat(iso).weekday()
            if not r:
                continue
            counts[wd] += 1
            for h, (d, u) in enumerate(r["h"]):
                sums[wd][h] += d + u
        return [[sums[w][h] / counts[w] if counts[w] else 0.0 for h in range(24)] for w in range(7)]

    # ── بسته‌ی شبانه و دوره‌ی سهمیه ──
    def night_ranges(self):
        """بازه‌های دقیقه‌ای بسته‌ی شبانه (۰ تا ۱۴۴۰)"""
        s, e = int(self.cfg["night_start"]) % 1440, int(self.cfg["night_end"]) % 1440
        if s == e:
            return []
        return [(s, e)] if s < e else [(s, 1440), (0, e)]

    def night_of(self, rec):
        if not rec or not self.cfg["night_on"]:
            return 0
        rg = self.night_ranges()
        m = rec.get("m")
        if isinstance(m, list) and len(m) == 1440:
            return int(sum(sum(m[a:b]) for a, b in rg) * rec.get("mu", 1024))
        tot = 0.0                                    # رکوردهای قدیمی (فقط ساعتی): تقسیم نسبی
        for a, b in rg:
            for h in range(a // 60, (b - 1) // 60 + 1):
                lo, hi = max(a, h * 60), min(b, h * 60 + 60)
                tot += (hi - lo) / 60.0 * (rec["h"][h][0] + rec["h"][h][1])
        return int(tot)

    def main_of(self, rec):
        if not rec:
            return 0
        tot = rec["d"] + rec["u"]
        if self.cfg["night_on"] and self.cfg["night_free"]:
            tot -= self.night_of(rec)
        return max(0, tot)

    def _cd(self):
        return max(1, min(29, int(self.cfg["cycle_day"])))

    def _cyc_g(self, y, m):
        return datetime.date(y, m, min(self._cd(), calendar.monthrange(y, m)[1]))

    def _cyc_j(self, jy, jm):
        return datetime.date(*j2g(jy, jm, min(self._cd(), jalali_month_len(jy, jm))))

    def cycle_start(self, ref=None):
        ref = ref or datetime.date.fromisoformat(self.data["date"])
        if self.cfg.get("cycle_cal") == "jalali":
            jy, jm, _ = g2j(ref.year, ref.month, ref.day)
            s = self._cyc_j(jy, jm)
            if s > ref:
                jy, jm = (jy - 1, 12) if jm == 1 else (jy, jm - 1)
                s = self._cyc_j(jy, jm)
            return s
        s = self._cyc_g(ref.year, ref.month)
        if s > ref:
            y, m = (ref.year - 1, 12) if ref.month == 1 else (ref.year, ref.month - 1)
            s = self._cyc_g(y, m)
        return s

    def cycle_next(self, start):
        if self.cfg.get("cycle_cal") == "jalali":
            jy, jm, _ = g2j(start.year, start.month, start.day)
            jy, jm = (jy + 1, 1) if jm == 12 else (jy, jm + 1)
            return self._cyc_j(jy, jm)
        y, m = (start.year + 1, 1) if start.month == 12 else (start.year, start.month + 1)
        return self._cyc_g(y, m)

    def cycle_isos(self):
        s = self.cycle_start()
        today = datetime.date.fromisoformat(self.data["date"])
        return [(s + datetime.timedelta(days=i)).isoformat() for i in range((today - s).days + 1)]

    def cycle_main(self):
        return sum(self.main_of(self.day_record(i)) for i in self.cycle_isos())

    def cycle_night(self):
        return sum(self.night_of(self.day_record(i)) for i in self.cycle_isos())

    def records(self):
        """رکوردها: پرمصرف‌ترین روز، پرمصرف‌ترین برنامه‌ی تمام دوران و اوج سرعت."""
        best, app_tot, pk = ("", 0), {}, [0, 0]
        items = list(self.data["days"].items()) + [(self.data["date"], self.day_record(self.data["date"]))]
        for iso, r in items:
            if not r:
                continue
            t = r["d"] + r["u"]
            if t > best[1]:
                best = (iso, t)
            for k, (n, d, u, p) in (r.get("a") or {}).items():
                a = app_tot.setdefault(k, [n, 0])
                a[1] += d + u
            q = r.get("pk")
            if q:
                pk[0], pk[1] = max(pk[0], q[0]), max(pk[1], q[1])
        top = max(app_tot.values(), key=lambda x: x[1]) if app_tot else None
        return {"day": best, "app": top, "peak": pk}

    def quota_info(self):
        c, out = self.cfg, []
        if c["daily_gb"] > 0:
            out.append(("quota_day", self.main_of(self.day_record(self.data["date"])), c["daily_gb"] * GB))
        if c["monthly_gb"] > 0:
            out.append(("quota_month", self.cycle_main(), c["monthly_gb"] * GB))
        if c["night_on"] and c["night_gb"] > 0:
            out.append(("quota_night", self.cycle_night(), c["night_gb"] * GB))
        return out

    def forecast(self):
        """پیش‌بینی مصرف پایان دوره و تعداد روز تا پر شدن سهمیه‌ی دوره."""
        c = self.cfg
        if c["monthly_gb"] <= 0:
            return None
        start = self.cycle_start()
        nxt = self.cycle_next(start)
        today = datetime.date.fromisoformat(self.data["date"])
        total_days = (nxt - start).days
        left = max(0, total_days - ((today - start).days + 1))
        used = self.cycle_main()
        last7 = sum(self.main_of(self.day_record(self._iso_back(i))) for i in range(7))
        avg = last7 / 7.0
        limit = c["monthly_gb"] * GB
        full_in = None
        if avg > 0 and used < limit:
            full_in = (limit - used) / avg
        return {"projected": used + avg * left, "avg": avg, "left": left, "limit": limit,
                "used": used, "full_in": full_in}

    def export_csv(self, path, n):
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["date", "jalali", "download_bytes", "upload_bytes", "total_bytes"])
            for iso, d, u in self.series(n):
                w.writerow([iso, fmt_date(iso, embed=False), d, u, d + u])
            w.writerow([])
            w.writerow(["app", "path", "download_bytes", "upload_bytes", "total_bytes"])
            for name, d, u, p in self.top_apps(n):
                w.writerow([name, p or "", d, u, d + u])
            w.writerow([])
            w.writerow(["domain", "download_bytes", "upload_bytes", "total_bytes"])
            for name, d, u in self.top_domains(n):
                w.writerow([name, d, u, d + u])

    # ── شنود بسته‌ها ──
    def _sniff_loop(self):
        import traceback
        while self.running:
            try:
                import pydivert
                w, last = None, None
                for flt in ("not loopback", "true"):         # لوپ‌بک را همان ابتدا حذف می‌کنیم (CPU کمتر)
                    try:
                        cand = pydivert.WinDivert(flt, layer=pydivert.Layer.NETWORK, flags=pydivert.Flag.SNIFF)
                        cand.open()
                        w = cand
                        break
                    except Exception as ex:
                        last = ex
                if w is None:
                    raise last
                self._w = w
            except Exception as e:
                self.sniff_state = "failed"
                self.sniff_error = f"{type(e).__name__}: {e}"
                log("SNIFF open failed: " + traceback.format_exc())
                for _ in range(10):
                    if not self.running:
                        return
                    time.sleep(1)
                continue
            self.sniff_state, self.sniff_error = "ok", ""
            log("SNIFF started")
            while self.running:
                try:
                    pkt = w.recv()
                except Exception:
                    if not self.running:
                        return
                    log("SNIFF recv failed: " + traceback.format_exc())
                    break
                try:
                    self._account(pkt)
                except Exception:
                    pass
            try:
                w.close()
            except Exception:
                pass
            time.sleep(1)

    def _account(self, pkt):
        src, dst = pkt.src_addr, pkt.dst_addr
        if src.startswith("127.") or dst.startswith("127.") or src == "::1" or dst == "::1":
            return
        size = len(pkt.raw)
        out = pkt.is_outbound
        remote = dst if out else src
        with self.lock:
            self.win_ip[remote][1 if out else 0] += size
        hdr, proto = None, 0
        if pkt.tcp is not None:
            hdr, proto = pkt.tcp, 6
        elif pkt.udp is not None:
            hdr, proto = pkt.udp, 17
        if hdr is None:
            self._add("other", T["other"], None, size, out)
            return
        if proto == 6 and out:
            pl = pkt.payload
            if pl and len(pl) > 47 and pl[0] == 0x16:
                host = parse_sni(pl)
                if host:
                    with self.lock:
                        if len(self.sni_cache) > 4000:
                            self.sni_cache.clear()
                        self.sni_cache[dst] = host
        port = hdr.src_port if out else hdr.dst_port
        ent = self.port_map.get((proto, port))
        if ent:
            self._add_pid(ent[0], size, out)
        else:
            with self.lock:
                k = (proto, port, out)
                p = self.pending.get(k)
                if p:
                    p[0] += size
                elif len(self.pending) < 5000:
                    self.pending[k] = [size, time.time()]

    def _add_pid(self, pid, size, out):
        key, name, path = self.proc_info(pid)
        self._add(key, name, path, size, out)

    def _add(self, key, name, path, size, out):
        with self.lock:
            self.meta[key] = (name, path)
            if out:
                self.win_up[key] += size
            else:
                self.win_down[key] += size

    def proc_info(self, pid):
        now = time.time()
        inf = self.pid_info.get(pid)
        if inf and now - inf[3] < 120:
            return inf[:3]
        name = path = None
        if pid in (0, 4):
            name = "System"
        else:
            try:
                p = psutil.Process(pid)
                name = p.name()
                try:
                    path = p.exe() or None
                except Exception:
                    path = None
            except Exception:
                name = f"PID {pid}"
        key = (path or name).lower()
        if len(self.pid_info) > 3000:
            for k in [k for k, v in self.pid_info.items() if now - v[3] > 120]:
                self.pid_info.pop(k, None)
        self.pid_info[pid] = (key, name, path, now)
        return key, name, path

    # ── نگاشت پورت→PID و فهرست اتصال‌ها ──
    def _port_loop(self):
        while self.running:
            t0 = time.perf_counter()
            try:
                self._refresh_ports()
            except Exception:
                log_exc("ports")
            took = time.perf_counter() - t0
            time.sleep(max(0.5, min(3.0, took * 4)))          # اگر لیست اتصال‌ها سنگین بود، کمتر می‌پرسیم

    def _refresh_ports(self):
        now = time.time()
        conns = []
        for c in psutil.net_connections(kind="inet"):
            if not c.laddr or not c.pid:
                continue
            proto = 6 if c.type == socket.SOCK_STREAM else 17
            self.port_map[(proto, c.laddr.port)] = (c.pid, now)
            r = c.raddr
            conns.append((c.pid, "TCP" if proto == 6 else "UDP", c.laddr.ip, c.laddr.port,
                          r.ip if r else "", r.port if r else 0, c.status))
        self.conns = conns
        if now - self._last_prune > 5:
            self._last_prune = now
            for k in [k for k, v in self.port_map.items() if now - v[1] > 15]:
                self.port_map.pop(k, None)

        with self.lock:
            items = list(self.pending.items())
        done = []
        for k, (size, ts) in items:
            ent = self.port_map.get((k[0], k[1]))
            if ent:
                self._add_pid(ent[0], size, k[2])
                done.append(k)
            elif now - ts > 1.5:
                self._add("other", T["other"], None, size, k[2])
                done.append(k)
        if done:
            with self.lock:
                for k in done:
                    self.pending.pop(k, None)

    def rdns(self, ip):
        if not ip or is_private_ip(ip):
            return ""
        v = self.rdns_cache.get(ip)
        if v is not None:
            return v
        if ip not in self._rdns_pending and len(self._rdns_pending) < 200:
            self._rdns_pending.add(ip)
            self._pool.submit(self._do_rdns, ip)
        return ""

    def _do_rdns(self, ip):
        try:
            host = socket.gethostbyaddr(ip)[0]
        except Exception:
            host = ""
        with self.lock:
            if len(self.rdns_cache) > 3000:
                self.rdns_cache.clear()
            self.rdns_cache[ip] = host
        self._rdns_pending.discard(ip)

    def host_for(self, ip):
        """بهترین نام برای یک IP: SNI، وگرنه reverse DNS."""
        return self.sni_cache.get(ip) or self.rdns(ip)

    def domain_for(self, ip):
        if is_private_ip(ip):
            return "__lan__"
        h = self.sni_cache.get(ip) or self.rdns_cache.get(ip)
        if h:
            return base_domain(h)
        self.rdns(ip)
        return ip

    def kill_app(self, path):
        n = 0
        norm = os.path.normcase(path)
        for p in psutil.process_iter(["exe"]):
            try:
                if p.info["exe"] and os.path.normcase(p.info["exe"]) == norm:
                    p.kill()
                    n += 1
            except Exception:
                pass
        return n

    # ── تأخیر، جیتر و پینگ چندمقصدی ──
    def _ping_loop(self):
        fails = 0
        while self.running:
            c = self.cfg
            host, mode = c.get("ping_host", "1.1.1.1"), c.get("ping_mode", "icmp")
            ms = ping_once(host, mode)
            if ms is None and mode == "icmp":
                ms = ping_once(host, "tcp")
            reach = ms is not None
            if not reach:
                for h in ("1.1.1.1", "8.8.8.8"):
                    if h != host and ping_once(h, "tcp", 1.5) is not None:
                        reach = True
                        break
            self.lat_sent += 1
            if ms is None:
                self.lat_lost += 1
            else:
                self.samples.append(ms)
                s = list(self.samples)
                self.jitter = (sum(abs(a - b) for a, b in zip(s, s[1:])) / (len(s) - 1)) if len(s) > 1 else 0.0
            fails = 0 if reach else fails + 1
            self.latency = ms
            self.lat_hist.append(ms if ms is not None else 0.0)
            now_online = fails < 3
            if now_online != self.online:
                self.online = now_online
                self.events.append(("online" if now_online else "offline", None))
            time.sleep(2)

    def _multi_loop(self):
        while self.running:
            if time.time() < self.multi_until:
                hosts = [h for h in self.cfg.get("ping_list", []) if h][:10]
                mode = self.cfg.get("ping_mode", "icmp")

                def probe(h):
                    ms = ping_once(h, mode)
                    return ms if ms is not None or mode != "icmp" else ping_once(h, "tcp")
                futs = {h: self._ppool.submit(probe, h) for h in hosts}
                for h, f in futs.items():
                    try:
                        ms = f.result(timeout=8)
                    except Exception:
                        ms = None
                    m = self.multi.setdefault(h, {"ms": None, "hist": collections.deque([0.0] * 20, maxlen=20)})
                    m["ms"] = ms
                    m["hist"].append(ms or 0.0)
            time.sleep(2.5)

    def _wifi_loop(self):
        while self.running:
            if time.time() < self.multi_until and os.name == "nt":
                info = wifi_info()
                self.wifi = info
                self.wifi_hist.append(float(info.get("signal", 0)) if info else 0.0)
            time.sleep(5)

    def avg_latency(self):
        v = [x for x in self.lat_hist if x > 0]
        return sum(v) / len(v) if v else None

    def _classify(self, wi):
        """ترافیک را به «داخلی (ایران)»، «بین‌المللی» و «شبکه‌ی محلی» تقسیم می‌کند (بر اساس کشور IP مقصد)."""
        if not self.geo.enabled:
            return
        gx, now = self.data["gx"], time.time()
        for ip, (dd, uu) in wi.items():
            if is_private_ip(ip):
                gx["lan"][0] += dd
                gx["lan"][1] += uu
                continue
            m = self.map_ips.get(ip)
            if m is None and len(self.map_ips) < 600:
                m = self.map_ips[ip] = [0, 0]
            if m is not None:
                m[0] += dd
                m[1] += uu
            g = self.geo.get(ip)
            if g is None:
                if len(self.pend_ip) < 800 or ip in self.pend_ip:
                    p = self.pend_ip.setdefault(ip, [0, 0, now])
                    p[0] += dd
                    p[1] += uu
            else:
                k = "ir" if g.get("cc") == "IR" else "world"
                gx[k][0] += dd
                gx[k][1] += uu
        for ip in list(self.pend_ip):
            d0, u0, t0 = self.pend_ip[ip]
            e = self.geo.mem.get(ip)
            if e is not None or now - t0 > 45:
                k = "ir" if (e and e["d"].get("cc") == "IR") else "world"
                gx[k][0] += d0
                gx[k][1] += u0
                del self.pend_ip[ip]

    # ── شمارش ترافیک فقط از آداپتورهای واقعی ──
    def _nic_filter(self):
        """مجموعه‌ی نام آداپتورهایی که شمرده می‌شوند (None = همه). هر ۱۰ ثانیه تازه می‌شود."""
        now = time.time()
        if now - self._nic_t < 10:
            return self._nic_set
        mode = self.cfg.get("nic_mode", "auto")
        names = None
        try:
            if mode == "primary":
                n, _, _ = primary_adapter()
                names = {n} if n else None
            elif mode == "auto":
                stats, addrs = psutil.net_if_stats(), psutil.net_if_addrs()
                names = set()
                for n, st in stats.items():
                    if not st.isup or VIRTUAL_NIC_RE.search(n):
                        continue
                    if any(a.family == socket.AF_INET and a.address and not a.address.startswith(("169.254.", "127."))
                           for a in addrs.get(n, [])):
                        names.add(n)
                if not names:
                    names = None
        except Exception:
            log_exc("nic filter")
            names = None
        self._nic_set, self._nic_t = names, now
        return names

    def _io(self):
        """(دریافت، ارسال) بایت از آخرین بار؛ هر آداپتور جداگانه تا با کم/زیاد شدن آداپتورها پرش نداشته باشیم."""
        names = self._nic_filter()
        cur = {n: (c.bytes_recv, c.bytes_sent) for n, c in psutil.net_io_counters(pernic=True).items()
               if names is None or n in names}
        d = u = 0
        for n, (r, s) in cur.items():
            p = self._prev_nic.get(n)
            if p:
                d += max(0, r - p[0])
                u += max(0, s - p[1])
        self._prev_nic = cur
        return d, u

    def _prune(self):
        now = time.time()
        if now - self._last_prune_t < 300:
            return
        self._last_prune_t = now
        with self.lock:
            if len(self.meta) > 1500:
                keep = set(self.data["apps"]) | set(self.data["blocked"])
                self.meta = {k: v for k, v in self.meta.items() if k in keep}
        if len(self.known) > 6000:
            self.known = set(list(self.known)[-3000:])

    # ── تیک هر ثانیه ──
    def tick(self):
        now = time.time()
        dt = max(now - self._t, 0.25)
        self._t = now

        d, u = self._io()
        self.sys_down, self.sys_up = d / dt, u / dt
        self.hist_down.append(self.sys_down)
        self.hist_up.append(self.sys_up)

        self._roll_day()
        self.data["sys"][0] += d
        self.data["sys"][1] += u
        self.sess[0] += d
        self.sess[1] += u
        nowdt = datetime.datetime.now()
        hr = nowdt.hour
        self.data["hours"][hr][0] += d
        self.data["hours"][hr][1] += u
        self.data["mins"][hr * 60 + nowdt.minute] += d + u
        self.geo.enabled = bool(self.cfg.get("geo_on", True))
        self._prune()
        pk = self.data["peak"]
        pk[0] = max(pk[0], self.sys_down)
        pk[1] = max(pk[1], self.sys_up)

        with self.lock:
            wd, wu = self.win_down, self.win_up
            wi = self.win_ip
            self.win_down = collections.defaultdict(int)
            self.win_up = collections.defaultdict(int)
            self.win_ip = collections.defaultdict(lambda: [0, 0])
            meta = dict(self.meta)

        dom = self.data["domains"]
        for ip, (dd, uu) in wi.items():
            name = self.domain_for(ip)
            e = dom.get(name)
            if e is None:
                if len(dom) > 3000:
                    continue
                e = dom[name] = [0, 0]
            e[0] += dd
            e[1] += uu

        self._classify(wi)
        rates = {}
        apps = self.data["apps"]
        for key in set(wd) | set(wu):
            name, path = meta.get(key, (key, None))
            a = apps.get(key)
            if path and key not in self.data["app_reg"] and len(self.data["app_reg"]) < 800:
                self.data["app_reg"][key] = {"n": name, "p": path}
            if a is None:
                a = apps[key] = {"n": name, "p": path, "d": 0, "u": 0}
                if key not in self.known:
                    self.known.add(key)
                    if key != "other":
                        self.events.append(("new", {"key": key, "name": name, "path": path}))
            a["d"] += wd.get(key, 0)
            a["u"] += wu.get(key, 0)
            rates[key] = (wd.get(key, 0) / dt, wu.get(key, 0) / dt)
        self.rates = rates

        lvl = 0
        for key, used, limit in self.quota_info():
            if key == "quota_night":
                continue
            f = used / limit
            lvl = max(lvl, 2 if f >= 1 else 1 if f >= 0.8 else 0)
        self.quota_level = lvl

    def stop(self):
        self.running = False
        try:
            self.geo.stop()
        except Exception:
            pass
        try:
            if self._w:
                self._w.close()
        except Exception:
            pass
        self.save()
        try:
            self.db.conn.close()
        except Exception:
            pass
