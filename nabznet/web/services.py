"""آب‌وهوا و رادیو اینترنتی برای داشبورد وب."""
import time

from nabznet.netutil import http_json
from nabznet.utils import log_exc


class WeatherService:
    """آب‌وهوا از Open-Meteo (بدون کلید API)؛ نتیجه ۱۵ دقیقه کش می‌شود."""

    def __init__(self):
        self.cache = {}

    def get(self, city):
        key = (city or "").strip().lower() or "@auto"
        c = self.cache.get(key)
        if c and time.time() - c[0] < (900 if c[1] else 120):
            return c[1] or {"err": "weather"}
        data = None
        try:
            data = self._fetch((city or "").strip())
        except Exception:
            log_exc("weather")
        self.cache[key] = (time.time(), data)
        if len(self.cache) > 40:
            self.cache.pop(next(iter(self.cache)))
        return data or {"err": "weather"}

    @staticmethod
    def _fetch(city):
        from urllib.parse import quote
        if city:
            g = http_json("https://geocoding-api.open-meteo.com/v1/search?count=1&language=en&format=json&name="
                          + quote(city), 8)
            r = (g.get("results") or [None])[0]
            if not r:
                return None
            lat, lon, name, country = r["latitude"], r["longitude"], r["name"], r.get("country", "")
        else:
            j = http_json("http://ip-api.com/json?fields=status,city,country,lat,lon", 8)
            if j.get("status") != "success":
                return None
            lat, lon, name, country = j["lat"], j["lon"], j["city"], j["country"]
        w = http_json("https://api.open-meteo.com/v1/forecast?latitude=%s&longitude=%s&current=temperature_2m,"
                      "relative_humidity_2m,apparent_temperature,is_day,weather_code,wind_speed_10m,surface_pressure"
                      "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max"
                      "&timezone=auto&forecast_days=6" % (lat, lon), 8)
        cur, d = w["current"], w["daily"]
        return {"city": name, "country": country, "lat": lat, "lon": lon, "temp": cur["temperature_2m"],
                "feels": cur["apparent_temperature"], "hum": cur["relative_humidity_2m"],
                "wind": cur["wind_speed_10m"], "pres": cur.get("surface_pressure"), "code": cur["weather_code"],
                "day": cur["is_day"], "tz": w.get("timezone"),
                "daily": [{"d": d["time"][i], "code": d["weather_code"][i], "max": d["temperature_2m_max"][i],
                           "min": d["temperature_2m_min"][i],
                           "p": (d.get("precipitation_probability_max") or [None] * 9)[i]}
                          for i in range(len(d["time"]))]}


RADIO_DEFAULT = [
    {"name": "SomaFM Groove Salad", "url": "https://ice1.somafm.com/groovesalad-128-mp3", "tags": "ambient, chill", "cc": "US"},
    {"name": "SomaFM DEF CON Radio", "url": "https://ice1.somafm.com/defcon-128-mp3", "tags": "electronic, hacker", "cc": "US"},
    {"name": "SomaFM Secret Agent", "url": "https://ice1.somafm.com/secretagent-128-mp3", "tags": "lounge", "cc": "US"},
    {"name": "Radio Paradise", "url": "https://stream.radioparadise.com/mp3-128", "tags": "eclectic rock", "cc": "US"},
    {"name": "KEXP 90.3", "url": "https://kexp.streamguys1.com/kexp160.aac", "tags": "indie", "cc": "US"},
    {"name": "NTS Radio 1", "url": "https://stream-relay-geo.ntslive.net/stream", "tags": "eclectic", "cc": "GB"},
    {"name": "BBC World Service", "url": "http://stream.live.vc.bbcmedia.co.uk/bbc_world_service", "tags": "news", "cc": "GB"},
]


class RadioService:
    """جست‌وجوی ایستگاه‌های رادیو اینترنتی (radio-browser.info)؛ پخش مستقیم در مرورگر دستگاه انجام می‌شود."""
    HOSTS = ("de1.api.radio-browser.info", "nl1.api.radio-browser.info", "at1.api.radio-browser.info")

    def __init__(self):
        self.cache = {}

    def search(self, q, cc, tag):
        from urllib.parse import urlencode
        key = (q or "", cc or "", tag or "")
        c = self.cache.get(key)
        if c and time.time() - c[0] < 600:
            return c[1]
        params = {"limit": 40, "hidebroken": "true", "order": "clickcount", "reverse": "true"}
        if q:
            params["name"] = q[:60]
        if cc:
            params["countrycode"] = cc[:2].upper()
        if tag:
            params["tag"] = tag[:40]
        res = []
        for host in self.HOSTS:
            try:
                rows = http_json(f"https://{host}/json/stations/search?" + urlencode(params), 8)
                for r in rows:
                    url = r.get("url_resolved") or r.get("url")
                    if url and url.startswith(("http://", "https://")):
                        res.append({"name": (r.get("name") or "").strip()[:60], "url": url, "cc": r.get("countrycode", ""),
                                    "tags": (r.get("tags") or "")[:50].replace(",", ", "), "kbps": r.get("bitrate") or 0,
                                    "codec": r.get("codec", ""), "icon": r.get("favicon") or ""})
                break
            except Exception:
                continue
        self.cache[key] = (time.time(), res)
        if len(self.cache) > 60:
            self.cache.pop(next(iter(self.cache)))
        return res
