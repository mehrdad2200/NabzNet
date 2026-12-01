"""ابزارهای شبکه: DNS، اسکن شبکه، MTR، اسکن پورت."""
import ipaddress
import os
import re
import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import psutil
from PyQt6.QtCore import QObject, pyqtSignal

from nabznet.config import SCAN_PORTS
from nabznet.netutil import (
    _ICMP, _UA, dns_query_ms, http_json, icmp_ping, icmp_probe, primary_adapter,
    vendor_lookup, wifi_channel_advice)
from nabznet.system import run_quiet


class NetTools(QObject):
    info_ready = pyqtSignal(object)
    public_ready = pyqtSignal(object)
    dns_ready = pyqtSignal(object)
    dns_set = pyqtSignal(bool)
    lan_ready = pyqtSignal(object)
    watch_ready = pyqtSignal(object)
    mtr_ready = pyqtSignal(object)
    port_ready = pyqtSignal(object)
    vendor_ready = pyqtSignal(str, str)
    wifi_advice = pyqtSignal(object)

    def __init__(self):
        super().__init__()
        self.vendors = {}

    def _bg(self, fn):
        threading.Thread(target=fn, daemon=True).start()

    def fetch_info(self):
        self._bg(lambda: self.info_ready.emit(self._collect()))

    def fetch_public(self):
        self._bg(lambda: self.public_ready.emit(self._public()))

    def fetch_wifi_advice(self):
        self._bg(lambda: self.wifi_advice.emit(wifi_channel_advice() if os.name == "nt" else None))

    @staticmethod
    def _collect():
        out = {"adapters": [], "ssid": "", "signal": ""}
        try:
            stats, addrs = psutil.net_if_stats(), psutil.net_if_addrs()
            for name, st in stats.items():
                if not st.isup:
                    continue
                ip = ""
                for a in addrs.get(name, []):
                    if a.family == socket.AF_INET and not a.address.startswith(("169.254", "127.")):
                        ip = a.address
                if ip:
                    out["adapters"].append((name, ip, st.speed))
        except Exception:
            pass
        return out

    @staticmethod
    def _public():
        try:
            j = http_json("https://ipwho.is/", 7)
            if j.get("success", True) and j.get("ip"):
                return {"ip": j.get("ip"), "country": j.get("country", ""), "city": j.get("city", ""),
                        "isp": (j.get("connection") or {}).get("isp", "")}
        except Exception:
            pass
        try:
            import urllib.request
            r = urllib.request.urlopen(urllib.request.Request("https://api.ipify.org", headers=_UA), timeout=7)
            return {"ip": r.read().decode().strip()}
        except Exception as e:
            return {"err": str(e)[:60]}

    # ── مقایسه و تغییر DNS ──
    def dns_bench(self, servers):
        servers = list(servers)

        def run():
            def one(entry):
                name, ip, _ = entry
                ts = [dns_query_ms(ip, d) for d in ("google.com", "digikala.com", "aparat.com")]
                ts = sorted(t for t in ts if t is not None)
                return (name, ip, ts[len(ts) // 2] if ts else None)
            with ThreadPoolExecutor(max_workers=9) as ex:
                res = list(ex.map(one, servers))
            res.sort(key=lambda r: (r[2] is None, r[2] or 0))
            self.dns_ready.emit(res)
        self._bg(run)

    def set_dns(self, primary, secondary):
        def run():
            name, _, _ = primary_adapter()
            ok = False
            if name:
                c1, _ = run_quiet(["netsh", "interface", "ip", "set", "dns", f"name={name}", "source=static",
                                   f"address={primary}", "validate=no"], timeout=15)
                c2 = 0
                if secondary:
                    c2, _ = run_quiet(["netsh", "interface", "ip", "add", "dns", f"name={name}",
                                       f"addr={secondary}", "index=2", "validate=no"], timeout=15)
                ok = c1 == 0
                run_quiet(["ipconfig", "/flushdns"], timeout=10)
            self.dns_set.emit(ok)
        self._bg(run)

    def reset_dns(self):
        def run():
            name, _, _ = primary_adapter()
            ok = False
            if name:
                c, _ = run_quiet(["netsh", "interface", "ip", "set", "dns", f"name={name}", "source=dhcp"], timeout=15)
                ok = c == 0
                run_quiet(["ipconfig", "/flushdns"], timeout=10)
            self.dns_set.emit(ok)
        self._bg(run)

    # ── اسکن شبکه‌ی محلی ──
    def lan_scan(self, known):
        self._bg(lambda: self._lan_scan(set(known)))

    def lan_watch(self, known):
        """اسکن بی‌صدا برای تشخیص دستگاه ناشناس تازه (نتیجه در watch_ready)"""
        self._bg(lambda: self._lan_scan(set(known), True))

    # ── MTR: traceroute + آمار هر هاپ ──
    def mtr(self, host, rounds=8):
        self._bg(lambda: self._mtr(host, rounds))

    def _mtr(self, host, rounds):
        try:
            ip = socket.gethostbyname(host)
        except Exception:
            self.mtr_ready.emit({"host": host, "ip": "", "hops": [], "done": True, "err": "dns"})
            return
        hops, reached = {}, None

        def probe(ttl):
            try:
                st, addr, ms = icmp_probe(ip, ttl, 1.0)
                return ttl, st, addr, ms
            except Exception:
                return ttl, "err", "", 0

        for rnd in range(rounds):
            top = reached or 30
            with ThreadPoolExecutor(max_workers=min(30, top)) as ex:
                res = list(ex.map(probe, range(1, top + 1)))
            if rnd == 0 and any(r[1] == "err" for r in res):
                self._tracert(host, ip)
                return
            for ttl, st, addr, ms in res:
                h = hops.setdefault(ttl, {"ip": "", "sent": 0, "lost": 0, "sum": 0.0, "best": None,
                                          "worst": 0.0, "last": None})
                h["sent"] += 1
                if st is None:
                    h["lost"] += 1
                else:
                    if addr:
                        h["ip"] = addr
                    h["sum"] += ms
                    h["last"] = ms
                    h["best"] = ms if h["best"] is None else min(h["best"], ms)
                    h["worst"] = max(h["worst"], ms)
                if st == 0 and (reached is None or ttl < reached):
                    reached = ttl
            out = [dict(ttl=t, **hops[t]) for t in sorted(hops) if reached is None or t <= reached]
            self.mtr_ready.emit({"host": host, "ip": ip, "hops": out, "done": rnd == rounds - 1, "err": ""})

    def _tracert(self, host, ip):
        """راه‌ی جایگزین: خروجی tracert ویندوز (یک دور)"""
        _, out = run_quiet(["tracert", "-d", "-h", "30", "-w", "800", host], timeout=90)
        hops = []
        for line in out.splitlines():
            m = re.match(r"\s*(\d+)\s+(.*)$", line)
            if not m:
                continue
            ms = [float(x) for x in re.findall(r"(\d+)\s*ms", m.group(2))]
            ms += [0.5 for _ in re.findall(r"<\s*1\s*ms", m.group(2))]
            lost = len(re.findall(r"\*", m.group(2)))
            a = re.findall(r"(\d+\.\d+\.\d+\.\d+)", m.group(2))
            n = len(ms) + lost
            hops.append({"ttl": int(m.group(1)), "ip": a[-1] if a else "", "sent": max(1, n), "lost": lost,
                         "sum": sum(ms), "best": min(ms) if ms else None, "worst": max(ms) if ms else 0.0,
                         "last": ms[-1] if ms else None})
        self.mtr_ready.emit({"host": host, "ip": ip, "hops": hops, "done": True, "err": ""})

    # ── اسکن پورت دستگاه‌های شبکه‌ی محلی (فقط IP خصوصی) ──
    def port_scan(self, ip):
        self._bg(lambda: self._port_scan(ip))

    def _port_scan(self, ip):
        try:
            ok = ipaddress.ip_address(ip).is_private
        except Exception:
            ok = False
        if not ok:
            self.port_ready.emit({"ip": ip, "open": [], "err": "private-only"})
            return

        def one(p):
            try:
                with socket.create_connection((ip, p), timeout=0.6):
                    return p
            except Exception:
                return None
        with ThreadPoolExecutor(max_workers=64) as ex:
            openp = [p for p in ex.map(one, sorted(SCAN_PORTS)) if p]
        self.port_ready.emit({"ip": ip, "open": [(p, SCAN_PORTS[p]) for p in openp], "err": ""})

    def _lan_scan(self, known, silent=False):
        import ipaddress
        name, ip, mask = primary_adapter()
        if not ip:
            if not silent:
                self.lan_ready.emit({"err": "no adapter", "list": []})
            return
        try:
            net = ipaddress.ip_network(f"{ip}/{mask}", strict=False)
            if net.prefixlen < 24:
                net = ipaddress.ip_network(f"{ip}/24", strict=False)
            hosts = [str(h) for h in net.hosts()][:254]
        except Exception:
            if not silent:
                self.lan_ready.emit({"err": "bad network", "list": []})
            return

        def probe(h):
            if os.name == "nt":
                if _ICMP["bad"]:
                    run_quiet(["ping", "-n", "1", "-w", "350", h], timeout=4)
                else:
                    try:
                        icmp_ping(h, 0.35)
                    except Exception:
                        _ICMP["bad"] = True
            else:
                try:
                    socket.create_connection((h, 80), timeout=0.3).close()
                except Exception:
                    pass
        with ThreadPoolExecutor(max_workers=64) as ex:
            list(ex.map(probe, hosts))

        gw = ""
        try:
            _, rt = run_quiet(["route", "print", "-4", "0.0.0.0"], timeout=6)
            for line in rt.splitlines():
                p = line.split()
                if len(p) >= 4 and p[0] == "0.0.0.0" and p[1] == "0.0.0.0":
                    gw = p[2]
                    break
        except Exception:
            pass
        _, arp = run_quiet(["arp", "-a"], timeout=8)
        found = {}
        for m in re.finditer(r"(\d+\.\d+\.\d+\.\d+)\s+([0-9a-fA-F]{2}(?:[-:][0-9a-fA-F]{2}){5})\s+(\w+)", arp):
            a, mac, kind = m.group(1), m.group(2).replace("-", ":").lower(), m.group(3).lower()
            if a in hosts and kind != "static" and not mac.startswith("ff:ff"):
                found[a] = mac
        found.setdefault(ip, "")
        devices = []
        def host_of(a):
            try:
                return socket.gethostbyaddr(a)[0]
            except Exception:
                return ""
        with ThreadPoolExecutor(max_workers=16) as ex:
            names = dict(zip(found, ex.map(host_of, found)))
        for a, mac in sorted(found.items(), key=lambda kv: tuple(int(x) for x in kv[0].split("."))):
            rand = bool(mac) and mac[1] in "26ae"
            devices.append({"ip": a, "mac": mac, "host": names.get(a, ""), "rand": rand, "me": a == ip,
                            "gw": a == gw, "new": bool(mac) and mac not in known and a != ip,
                            "vendor": self.vendors.get(mac, "")})
        if silent:
            self.watch_ready.emit({"err": "", "list": devices})
            return
        self.lan_ready.emit({"err": "", "list": devices})
        # سازنده‌ی دستگاه (آنلاین، با فاصله‌ی ۱ ثانیه برای رعایت محدودیت سرویس)
        for d in devices:
            mac = d["mac"]
            if not mac or d["rand"] or mac in self.vendors:
                continue
            v = vendor_lookup(mac)
            self.vendors[mac] = v
            if v:
                self.vendor_ready.emit(mac, v)
            time.sleep(1.1)
