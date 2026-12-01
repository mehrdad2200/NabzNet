"""موقعیت جغرافیایی IP و پرچم کشورها (کش ۲۴ ساعته)."""
import collections
import json
import threading
import time

from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QPainter, QPen, QPixmap

from nabznet.config import DATA_DIR
from nabznet.netutil import _UA, http_json
from nabznet.theme import FONT_FAMILY, TEXT, ov
from nabznet.utils import is_private_ip, log, log_exc


class GeoCache:
    """کشور/شهر/ارائه‌دهنده‌ی هر IP. هر IP یک بار پرس‌وجو می‌شود، در SQLite می‌ماند و هر ۲۴ ساعت تازه می‌شود.
    پرچم‌ها هم یک بار دانلود و روی دیسک ذخیره می‌شوند (ویندوز پرچم ایموجی ندارد)."""
    TTL = 24 * 3600
    BATCH_URL = "http://ip-api.com/batch?fields=status,country,countryCode,regionName,city,isp,org,as,lat,lon,query"

    def __init__(self, db):
        self.db = db
        self.mem = db.geo_load()
        self.queue = collections.deque()
        self.queued = set()
        self.failed = {}
        self.flag_dir = DATA_DIR / "flags"
        self.flag_px = {}
        self.badge_px = {}
        self.flag_fail = {}
        self.flag_q = collections.deque()
        self.enabled = True
        self.running = True
        self.wake = threading.Event()
        self.lock = threading.Lock()
        threading.Thread(target=self._loop, daemon=True).start()

    def stop(self):
        self.running = False
        self.wake.set()

    def get(self, ip):
        """نتیجه‌ی ذخیره‌شده (یا None). اگر نبود/منقضی بود در صف پرس‌وجو می‌گذارد."""
        if not self.enabled or not ip or is_private_ip(ip):
            return None
        now = time.time()
        e = self.mem.get(ip)
        if ((e is None or now - e["t"] > self.TTL) and ip not in self.queued
                and now - self.failed.get(ip, 0) > 600 and len(self.queue) < 500):
            with self.lock:
                self.queued.add(ip)
                self.queue.append(ip)
            self.wake.set()
        return e["d"] if e else None

    # ── ترد پس‌زمینه ──
    def _loop(self):
        while self.running:
            self.wake.wait(5)
            self.wake.clear()
            try:
                self._do_geo()
                self._do_flags()
            except Exception:
                log_exc("geo loop")

    def _do_geo(self):
        with self.lock:
            batch = []
            while self.queue and len(batch) < 100:
                batch.append(self.queue.popleft())
        if not batch:
            return
        res, pause = {}, 4.5
        try:
            res = self._batch(batch)
        except Exception as ex:
            code = getattr(ex, "code", 0)
            log(f"geo batch failed: {type(ex).__name__} {code}")
            pause = 30 if code == 429 else 4.5
            for ip in batch[:4]:                           # راه‌ی جایگزین: تک‌به‌تک
                try:
                    res[ip] = self._single(ip)
                except Exception:
                    pass
        now = time.time()
        rows = []
        for ip in batch:
            d = res.get(ip)
            if d is None:
                self.failed[ip] = now
            else:
                self.mem[ip] = {"t": now, "d": d}
                rows.append((ip, d, now))
            self.queued.discard(ip)
        if rows:
            self.db.geo_put(rows)
        if len(self.mem) > 5000:
            for k in sorted(self.mem, key=lambda k: self.mem[k]["t"])[:1000]:
                self.mem.pop(k, None)
        if self.queue:
            time.sleep(pause)                              # حد مجاز سرویس: ۱۵ درخواست در دقیقه

    def _batch(self, ips):
        import urllib.request
        req = urllib.request.Request(self.BATCH_URL, data=json.dumps(ips).encode(),
                                     headers={**_UA, "Content-Type": "application/json"}, method="POST")
        r = urllib.request.urlopen(req, timeout=10)
        left, ttl = r.headers.get("X-Rl"), r.headers.get("X-Ttl")
        out = {}
        for it in json.loads(r.read().decode("utf-8", "ignore")):
            ip = it.get("query")
            if not ip:
                continue
            if it.get("status") == "success":
                out[ip] = {"cc": it.get("countryCode", ""), "country": it.get("country", ""),
                           "region": it.get("regionName", ""), "city": it.get("city", ""),
                           "isp": it.get("isp", ""), "org": it.get("org", ""), "as": it.get("as", ""),
                           "lat": it.get("lat"), "lon": it.get("lon")}
            else:
                out[ip] = {}
        try:
            if left is not None and int(left) <= 1:
                time.sleep(int(ttl or 5) + 1)
        except Exception:
            pass
        return out

    @staticmethod
    def _single(ip):
        j = http_json("https://ipwho.is/" + ip, 7)
        if not j.get("success", True):
            return {}
        cn = j.get("connection") or {}
        asn = f"AS{cn['asn']} {cn.get('org', '')}".strip() if cn.get("asn") else ""
        return {"cc": j.get("country_code", ""), "country": j.get("country", ""), "region": j.get("region", ""),
                "city": j.get("city", ""), "isp": cn.get("isp", ""), "org": cn.get("org", ""), "as": asn,
                "lat": j.get("latitude"), "lon": j.get("longitude")}

    def _do_flags(self):
        n = 0
        while self.flag_q and n < 6 and self.running:
            cc = self.flag_q.popleft()
            n += 1
            try:
                import urllib.request
                self.flag_dir.mkdir(parents=True, exist_ok=True)
                r = urllib.request.urlopen(urllib.request.Request(f"https://flagcdn.com/w40/{cc}.png", headers=_UA),
                                           timeout=8)
                data = r.read()
                if data[:4] == b"\x89PNG":
                    (self.flag_dir / f"{cc}.png").write_bytes(data)
                else:
                    self.flag_fail[cc] = time.time()
            except Exception:
                self.flag_fail[cc] = time.time()

    # ── فقط از ترد رابط کاربری ──
    def flag_pixmap(self, cc):
        cc = (cc or "").lower()
        if len(cc) != 2 or not cc.isalpha():
            return None
        px = self.flag_px.get(cc)
        if px is not None:
            return px
        f = self.flag_dir / f"{cc}.png"
        try:
            if f.exists():
                pm = QPixmap(str(f))
                if not pm.isNull():
                    pm = pm.scaledToHeight(14, Qt.TransformationMode.SmoothTransformation)
                    self.flag_px[cc] = pm
                    return pm
        except Exception:
            pass
        if cc not in self.flag_q and time.time() - self.flag_fail.get(cc, 0) > 3600:
            self.flag_q.append(cc)
            self.wake.set()
        return self._badge(cc)

    def _badge(self, cc):
        pm = self.badge_px.get(cc)
        if pm is None:
            pm = QPixmap(44, 28)
            pm.setDevicePixelRatio(2)
            pm.fill(Qt.GlobalColor.transparent)
            p = QPainter(pm)
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.setPen(QPen(ov(60), 1))
            p.setBrush(ov(28))
            p.drawRoundedRect(QRectF(0.5, 0.5, 21, 13), 3, 3)
            f = QFont(FONT_FAMILY)
            f.setPointSizeF(6.2)
            f.setWeight(QFont.Weight.Bold)
            p.setFont(f)
            p.setPen(QColor(TEXT))
            p.drawText(QRectF(0, 0, 22, 14), Qt.AlignmentFlag.AlignCenter, cc.upper())
            p.end()
            self.badge_px[cc] = pm
        return pm

    @staticmethod
    def describe(ip, host, g):
        """متن چندخطی برای راهنمای ابزار و نوار جزئیات"""
        lines = [ip + (f"   {host}" if host else "")]
        if g:
            place = ", ".join(x for x in (g.get("city"), g.get("region"), g.get("country")) if x)
            if place:
                lines.append(place)
            org = g.get("isp") or g.get("org")
            if org:
                lines.append(org + (f"   ({g['as'].split(' ')[0]})" if g.get("as") else ""))
        return lines
