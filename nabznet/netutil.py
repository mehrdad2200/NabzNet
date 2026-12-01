"""ابزارهای شبکه بدون وابستگی: پینگ ICMP، DNS، SNI، وای‌فای."""
import collections
import ctypes
import datetime
import json
import os
import re
import socket
import threading
import time

import psutil

from nabznet.config import DNS_SERVERS
from nabznet.system import run_quiet
from nabznet.utils import log_exc


def default_gateway():
    try:
        _, rt = run_quiet(["route", "print", "-4", "0.0.0.0"], timeout=6)
        for line in rt.splitlines():
            p = line.split()
            if len(p) >= 4 and p[0] == "0.0.0.0" and p[1] == "0.0.0.0":
                return p[2]
    except Exception:
        pass
    return ""


def fire_webhook(url, event, title="", msg="", extra=None):
    """ارسال رویداد به وب‌هوک (JSON) در یک ترد جدا؛ فقط http/https."""
    if not url or not url.lower().startswith(("http://", "https://")):
        return

    def run():
        try:
            import urllib.request
            body = json.dumps({"app": "NabzNet", "event": event, "title": title, "message": msg,
                               "time": datetime.datetime.now().isoformat(timespec="seconds"),
                               "host": socket.gethostname(), **(extra or {})}, ensure_ascii=False).encode("utf-8")
            req = urllib.request.Request(url, data=body, method="POST",
                                         headers={**_UA, "Content-Type": "application/json; charset=utf-8"})
            urllib.request.urlopen(req, timeout=8).read(200)
        except Exception:
            log_exc("webhook")
    threading.Thread(target=run, daemon=True).start()


def parse_sni(b):
    """نام دامنه (SNI) را از اولین بسته‌ی TLS ClientHello بیرون می‌کشد."""
    try:
        if len(b) < 48 or b[0] != 0x16 or b[5] != 0x01:
            return None
        i = 9 + 2 + 32
        i += 1 + b[i]                                   # session id
        i += 2 + int.from_bytes(b[i:i + 2], "big")      # cipher suites
        i += 1 + b[i]                                   # compression
        ext_len = int.from_bytes(b[i:i + 2], "big")
        i += 2
        end = min(len(b), i + ext_len)
        while i + 4 <= end:
            et = int.from_bytes(b[i:i + 2], "big")
            el = int.from_bytes(b[i + 2:i + 4], "big")
            i += 4
            if et == 0:
                ln = int.from_bytes(b[i + 3:i + 5], "big")
                name = bytes(b[i + 5:i + 5 + ln]).decode("ascii", "ignore").lower()
                return name or None
            i += el
    except Exception:
        return None
    return None


_SLD = {"co", "com", "org", "net", "gov", "ac", "edu", "sch", "id", "ltd", "plc"}


def base_domain(h):
    h = (h or "").lower().strip(".")
    parts = h.split(".")
    if len(parts) <= 2 or parts[-1].isdigit() or ":" in h:
        return h
    if len(parts[-1]) == 2 and parts[-2] in _SLD and len(parts) >= 3:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def dns_query_ms(server, name="google.com", timeout=1.5):
    """زمان پاسخ یک سرور DNS با یک پرسش UDP خام (ms) یا None."""
    import struct
    import random
    try:
        tid = random.randint(0, 65535)
        q = struct.pack(">HHHHHH", tid, 0x0100, 1, 0, 0, 0)
        q += b"".join(bytes([len(p)]) + p.encode() for p in name.split(".")) + b"\x00" + struct.pack(">HH", 1, 1)
        s = socket.socket(socket.AF_INET6 if ":" in server else socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(timeout)
        t0 = time.perf_counter()
        s.sendto(q, (server, 53))
        data, _ = s.recvfrom(1024)
        dt = (time.perf_counter() - t0) * 1000
        s.close()
        if data[:2] == q[:2] and (data[3] & 0x0F) in (0, 3):
            return dt
    except Exception:
        pass
    return None


_PING_RE = re.compile(r"[=<]\s*(\d+)\s*ms", re.I)


_ICMP = {"dll": None, "bad": False}


def _icmp_dll():
    if _ICMP["dll"] is None:
        d = ctypes.WinDLL("iphlpapi", use_last_error=True)
        d.IcmpCreateFile.restype = ctypes.c_void_p
        d.IcmpCloseHandle.argtypes = [ctypes.c_void_p]
        d.IcmpSendEcho.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_void_p, ctypes.c_ushort,
                                   ctypes.c_void_p, ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong]
        d.IcmpSendEcho.restype = ctypes.c_ulong
        _ICMP["dll"] = d
    return _ICMP["dll"]


class _IpOpt(ctypes.Structure):
    _fields_ = [("Ttl", ctypes.c_ubyte), ("Tos", ctypes.c_ubyte), ("Flags", ctypes.c_ubyte),
                ("OptionsSize", ctypes.c_ubyte), ("OptionsData", ctypes.c_void_p)]


def icmp_probe(ip, ttl, timeout=1.0):
    """یک بسته‌ی ICMP با TTL مشخص (برای traceroute): (وضعیت, آدرس پاسخ‌دهنده, ms).
    وضعیت ۰ = به مقصد رسید، ۱۱۰۱۳ = TTL در مسیر تمام شد، None = بی‌پاسخ."""
    import struct
    d = _icmp_dll()
    h = d.IcmpCreateFile()
    if not h or h == ctypes.c_void_p(-1).value:
        raise OSError("IcmpCreateFile failed")
    try:
        opt = _IpOpt(ttl, 0, 0, 0, None)
        buf = ctypes.create_string_buffer(512)
        dest = struct.unpack("<L", socket.inet_aton(ip))[0]
        payload = b"NabzNet-trace-012345"
        t0 = time.perf_counter()
        n = d.IcmpSendEcho(h, dest, payload, len(payload), ctypes.byref(opt), buf, len(buf), int(timeout * 1000))
        dt = (time.perf_counter() - t0) * 1000
        if n == 0:
            return None, "", dt
        status = struct.unpack_from("<L", buf, 4)[0]
        return status, socket.inet_ntoa(bytes(buf[0:4])), dt
    finally:
        d.IcmpCloseHandle(h)


def icmp_ping(host, timeout=2.0):
    """پینگ ICMP بدون ساختن پروسه (iphlpapi.IcmpSendEcho)؛ زمان به میلی‌ثانیه یا None. خطا → Exception."""
    import struct
    ip = socket.gethostbyname(host)
    d = _icmp_dll()
    h = d.IcmpCreateFile()
    if not h or h == ctypes.c_void_p(-1).value:
        raise OSError("IcmpCreateFile failed")
    try:
        payload = b"NabzNet-ping-0123456789"
        buf = ctypes.create_string_buffer(512)
        dest = struct.unpack("<L", socket.inet_aton(ip))[0]
        t0 = time.perf_counter()
        n = d.IcmpSendEcho(h, dest, payload, len(payload), None, buf, len(buf), int(timeout * 1000))
        dt = (time.perf_counter() - t0) * 1000
        if n == 0:
            return None
        status = struct.unpack_from("<L", buf, 4)[0]          # IP_SUCCESS = 0
        return dt if status == 0 else None
    finally:
        d.IcmpCloseHandle(h)


def ping_once(host, mode="icmp", timeout=2.0):
    """پینگ به هر IP یا دامنه. mode=icmp (ping ویندوز) یا tcp (host[:port])."""
    host = (host or "").strip()
    if not host:
        return None
    if mode == "icmp" and os.name == "nt":
        if not _ICMP["bad"]:
            try:
                return icmp_ping(host, timeout)
            except Exception:
                _ICMP["bad"] = True
                log_exc("icmp_ping")
        code, out = run_quiet(["ping", "-n", "1", "-w", str(int(timeout * 1000)), host], timeout=timeout + 3)
        m = _PING_RE.search(out)
        return float(m.group(1)) if (code == 0 and m) else None
    h, port = host, 443
    if host.count(":") == 1 and host.rsplit(":", 1)[1].isdigit():
        h, port = host.rsplit(":", 1)[0], int(host.rsplit(":", 1)[1])
    t0 = time.perf_counter()
    try:
        s = socket.create_connection((h, port), timeout=timeout)
        s.close()
        return (time.perf_counter() - t0) * 1000
    except Exception:
        return None


def vendor_lookup(mac):
    try:
        import urllib.request
        r = urllib.request.urlopen(urllib.request.Request("https://api.macvendors.com/" + mac,
                                                          headers={"User-Agent": "Mozilla/5.0"}), timeout=4)
        return r.read().decode("utf-8", "ignore").strip()[:40]
    except Exception:
        return ""


def dns_servers(cfg):
    """فهرست DNS: پیش‌فرض‌های نمایش‌داده‌شده + موارد دستی کاربر"""
    hidden = set(cfg.get("dns_hidden") or [])
    out = [tuple(x) for x in DNS_SERVERS if x[1] not in hidden]
    for x in cfg.get("dns_custom") or []:
        if len(x) >= 2 and all(x[1] != y[1] for y in out):
            out.append((x[0], x[1], x[2] if len(x) > 2 else ""))
    return out


VIRTUAL_NIC_RE = re.compile(
    r"loopback|pseudo|vmware|virtualbox|vbox|vethernet|hyper-v|vmnet|npcap|bluetooth|isatap|teredo|6to4|miniport|"
    r"wintun|\btap\b|tap-|\btun\b|wireguard|openvpn|nordlynx|proton|expressvpn|surfshark|warp|zerotier|"
    r"tailscale|hamachi|radmin|docker|\bwsl\b|sstp|l2tp|pptp|ikev2|\bvpn\b|tunnel", re.I)


def wifi_info():
    """اطلاعات اتصال وای‌فای فعلی (netsh)."""
    code, txt = run_quiet(["netsh", "wlan", "show", "interfaces"], timeout=6)
    if code != 0:
        return None
    d = {}
    for line in txt.splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        k, v = k.strip().lower(), v.strip()
        if k == "ssid":
            d["ssid"] = v
        elif k == "channel":
            d["channel"] = v
        elif k == "signal":
            try:
                d["signal"] = int(v.strip("% "))
            except Exception:
                pass
        elif k.startswith("receive rate"):
            d["rx"] = v
        elif k.startswith("transmit rate"):
            d["tx"] = v
        elif k == "radio type":
            d["radio"] = v
    return d if d.get("ssid") else None


def wifi_channel_advice():
    """کم‌ازدحام‌ترین کانال ۲.۴ گیگاهرتز بر اساس شبکه‌های اطراف."""
    code, txt = run_quiet(["netsh", "wlan", "show", "networks", "mode=bssid"], timeout=10)
    chans = collections.Counter()
    for line in txt.splitlines():
        if ":" in line and line.split(":", 1)[0].strip().lower() == "channel":
            try:
                chans[int(line.split(":", 1)[1].strip())] += 1
            except Exception:
                pass
    if not chans:
        return None
    best = min((1, 6, 11), key=lambda c: sum(chans[x] for x in range(c - 4, c + 5)))
    return best, sum(chans[x] for x in range(best - 4, best + 5)), sum(chans.values())


_UA = {"User-Agent": "Mozilla/5.0 (NabzNet)"}


def http_json(url, timeout=10):
    import urllib.request
    r = urllib.request.urlopen(urllib.request.Request(url, headers=_UA), timeout=timeout)
    return json.loads(r.read().decode("utf-8", "ignore"))


def primary_adapter():
    """(نام آداپتور، IP، نت‌ماسک) آداپتوری که ترافیک اینترنت از آن می‌رود."""
    ip = ""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
    except Exception:
        pass
    try:
        for name, addrs in psutil.net_if_addrs().items():
            for a in addrs:
                if a.family == socket.AF_INET and (a.address == ip or (not ip and not a.address.startswith(("127.", "169.254")))):
                    return name, a.address, a.netmask or "255.255.255.0"
    except Exception:
        pass
    return None, "", ""
