"""نمونه‌گیری CPU/RAM/GPU/دما برای داشبورد وب."""
import collections
import os
import platform
import shutil
import socket
import threading
import time

import psutil

from nabznet.system import run_quiet
from nabznet.utils import log_exc


class SysMon:
    """نمونه‌گیری سبک و ایمن از CPU، RAM، GPU، دما، دیسک، باتری و پرمصرف‌ترین پردازه‌ها (هر ۲ ثانیه، در یک ترد جدا)."""
    N = 90

    def __init__(self):
        self.snap = {}
        self.hist = {k: collections.deque([0.0] * self.N, maxlen=self.N) for k in ("cpu", "ram", "gpu", "ctemp", "gtemp")}
        self.running = True
        self._nv = shutil.which("nvidia-smi")
        self._last = {"temp": 0.0, "disk": 0.0, "proc": 0.0, "gpu": 0.0, "name": 0.0}
        self._temp = None
        self._disks = []
        self._gpu = None
        self._gpu_name = ""
        self._procs = {}
        self._top = {"cpu": [], "mem": []}
        self._dio = None
        self._dio_rate = (0.0, 0.0)
        self.paused = False
        psutil.cpu_percent(None, percpu=True)                      # مقدار اولیه
        threading.Thread(target=self._loop, daemon=True).start()

    def stop(self):
        self.running = False

    def _loop(self):
        while self.running:
            if not self.paused:
                try:
                    self._sample()
                except Exception:
                    log_exc("sysmon")
            time.sleep(2.0)

    # ── منابع ──
    def _sample(self):
        now = time.time()
        cores = psutil.cpu_percent(None, percpu=True) or [0.0]
        cpu = sum(cores) / len(cores)
        try:
            fr = psutil.cpu_freq()
            freq = round(fr.current) if fr else None
        except Exception:
            freq = None
        vm, sw = psutil.virtual_memory(), psutil.swap_memory()
        if now - self._last["disk"] > 20:
            self._last["disk"] = now
            self._disks = self._read_disks()
        try:
            io_ = psutil.disk_io_counters()
            if io_ and self._dio:
                dt = max(0.5, now - self._dio[0])
                self._dio_rate = (max(0, io_.read_bytes - self._dio[1]) / dt, max(0, io_.write_bytes - self._dio[2]) / dt)
            if io_:
                self._dio = (now, io_.read_bytes, io_.write_bytes)
        except Exception:
            pass
        if now - self._last["proc"] > 6:
            self._last["proc"] = now
            self._top = self._read_procs()
        if now - self._last["temp"] > 15:
            self._last["temp"] = now
            self._temp = self._read_temp()
        if self._nv and now - self._last["gpu"] > 3:
            self._last["gpu"] = now
            self._gpu = self._read_nvidia()
        elif not self._nv and os.name == "nt" and now - self._last["gpu"] > 10:
            self._last["gpu"] = now
            self._gpu = self._read_gpu_counter()
        if not self._gpu_name and os.name == "nt" and now - self._last["name"] > 300:
            self._last["name"] = now
            self._gpu_name = self._read_gpu_name()
        gpu = dict(self._gpu) if self._gpu else None
        if gpu is None and self._gpu_name:
            gpu = {"name": self._gpu_name, "load": None}
        elif gpu is not None and not gpu.get("name"):
            gpu["name"] = self._gpu_name
        try:
            bat = psutil.sensors_battery()
            battery = {"pct": round(bat.percent), "plugged": bool(bat.power_plugged),
                       "left": bat.secsleft if isinstance(bat.secsleft, int) and bat.secsleft > 0 else None} if bat else None
        except Exception:
            battery = None
        ctemp = (self._temp or {}).get("cpu")
        gtemp = (gpu or {}).get("temp") if gpu else None
        for k, v in (("cpu", cpu), ("ram", vm.percent), ("gpu", (gpu or {}).get("load") or 0.0),
                     ("ctemp", ctemp or 0.0), ("gtemp", gtemp or 0.0)):
            self.hist[k].append(float(v))
        self.snap = {"t": now, "cpu": round(cpu, 1), "cores": [round(c, 1) for c in cores], "freq": freq,
                     "cpu_n": psutil.cpu_count(logical=True), "cpu_name": self._cpu_name(),
                     "ram": {"used": vm.used, "total": vm.total, "pct": vm.percent},
                     "swap": {"used": sw.used, "total": sw.total, "pct": sw.percent},
                     "gpu": gpu, "temps": {"cpu": ctemp, "gpu": gtemp}, "disks": self._disks,
                     "dio": {"r": self._dio_rate[0], "w": self._dio_rate[1]}, "battery": battery,
                     "uptime": now - psutil.boot_time(), "procs": self._top,
                     "os": f"{platform.system()} {platform.release()}", "host": socket.gethostname()}

    _cpu_label = ""

    def _cpu_name(self):
        if not SysMon._cpu_label:
            SysMon._cpu_label = platform.processor() or platform.machine() or "CPU"
        return SysMon._cpu_label

    @staticmethod
    def _read_disks():
        out = []
        try:
            for p in psutil.disk_partitions(all=False):
                if os.name == "nt" and ("cdrom" in p.opts or not p.fstype):
                    continue
                try:
                    u = psutil.disk_usage(p.mountpoint)
                except Exception:
                    continue
                out.append({"m": p.mountpoint.rstrip("\\") or p.mountpoint, "used": u.used, "total": u.total,
                            "pct": u.percent})
        except Exception:
            pass
        return out[:6]

    def _read_procs(self):
        rows, n = [], psutil.cpu_count(logical=True) or 1
        seen = set()
        for i, p in enumerate(psutil.process_iter()):
            if i > 500:
                break
            try:
                pr = self._procs.get(p.pid)
                if pr is None:
                    pr = self._procs[p.pid] = p
                seen.add(p.pid)
                rows.append((pr.name(), pr.cpu_percent(None) / n, pr.memory_info().rss))
            except Exception:
                continue
        for pid in [k for k in self._procs if k not in seen]:
            self._procs.pop(pid, None)
        agg_c, agg_m = {}, {}
        for name, c, m in rows:
            agg_c[name] = agg_c.get(name, 0.0) + c
            agg_m[name] = agg_m.get(name, 0) + m
        top_c = sorted(agg_c.items(), key=lambda kv: -kv[1])[:6]
        top_m = sorted(agg_m.items(), key=lambda kv: -kv[1])[:6]
        return {"cpu": [{"n": k, "v": round(v, 1)} for k, v in top_c if k != "System Idle Process"],
                "mem": [{"n": k, "v": v} for k, v in top_m]}

    @staticmethod
    def _read_temp():
        out = {"cpu": None}
        try:
            st = psutil.sensors_temperatures()                      # لینوکس/مک
            vals = [t.current for arr in st.values() for t in arr if t.current]
            if vals:
                out["cpu"] = round(max(vals), 1)
                return out
        except Exception:
            pass
        if os.name == "nt":
            code, txt = run_quiet(["powershell", "-NoProfile", "-NonInteractive", "-Command",
                                   "Get-CimInstance -Namespace root/wmi -ClassName MSAcpi_ThermalZoneTemperature "
                                   "-ErrorAction SilentlyContinue | ForEach-Object "
                                   "{ [math]::Round($_.CurrentTemperature/10-273.15,1) }"], timeout=12)
            try:
                v = [float(x) for x in txt.split() if x.replace(".", "", 1).isdigit()]
                v = [x for x in v if 5 < x < 120]
                if code == 0 and v:
                    out["cpu"] = max(v)
            except Exception:
                pass
        return out

    def _read_nvidia(self):
        code, txt = run_quiet([self._nv, "--query-gpu=name,utilization.gpu,memory.used,memory.total,temperature.gpu,"
                               "fan.speed,power.draw", "--format=csv,noheader,nounits"], timeout=6)
        if code != 0 or not txt.strip():
            return None
        p = [x.strip() for x in txt.strip().splitlines()[0].split(",")]

        def num(x):
            try:
                return float(x)
            except Exception:
                return None
        if len(p) < 7:
            return None
        return {"name": p[0], "load": num(p[1]), "mem_used": (num(p[2]) or 0) * 1048576,
                "mem_total": (num(p[3]) or 0) * 1048576, "temp": num(p[4]), "fan": num(p[5]), "power": num(p[6])}

    @staticmethod
    def _read_gpu_counter():
        code, txt = run_quiet(["powershell", "-NoProfile", "-NonInteractive", "-Command",
                               "(Get-Counter '\\GPU Engine(*engtype_3D)\\Utilization Percentage' -ErrorAction "
                               "SilentlyContinue).CounterSamples | Measure-Object CookedValue -Sum | "
                               "ForEach-Object { [math]::Round($_.Sum,1) }"], timeout=15)
        try:
            return {"name": "", "load": min(100.0, float(txt.strip().split()[0]))} if code == 0 else None
        except Exception:
            return None

    @staticmethod
    def _read_gpu_name():
        code, txt = run_quiet(["powershell", "-NoProfile", "-NonInteractive", "-Command",
                               "(Get-CimInstance Win32_VideoController | Select-Object -First 1).Name"], timeout=12)
        return txt.strip().splitlines()[0][:60] if code == 0 and txt.strip() else ""

    def data(self):
        return {"snap": self.snap, "hist": {k: list(v) for k, v in self.hist.items()}}
