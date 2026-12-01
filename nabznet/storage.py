"""تاریخچه‌ی روزانه در SQLite."""
import json
import sqlite3
import threading
import time

from nabznet.config import DATA_DIR
from nabznet.utils import log_exc


class HistoryDB:
    def __init__(self, path):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.lock = threading.Lock()
        self.conn = sqlite3.connect(str(path), check_same_thread=False)
        self.conn.execute("CREATE TABLE IF NOT EXISTS days(date TEXT PRIMARY KEY, js TEXT NOT NULL)")
        self.conn.execute("CREATE TABLE IF NOT EXISTS geo(ip TEXT PRIMARY KEY, js TEXT NOT NULL, ts REAL NOT NULL)")
        self.conn.commit()

    def geo_load(self):
        out = {}
        try:
            with self.lock:
                for ip, js, ts in self.conn.execute("SELECT ip, js, ts FROM geo"):
                    try:
                        out[ip] = {"t": ts, "d": json.loads(js)}
                    except Exception:
                        pass
        except Exception:
            log_exc("geo_load")
        return out

    def geo_put(self, rows):
        try:
            with self.lock:
                self.conn.executemany("INSERT OR REPLACE INTO geo(ip, js, ts) VALUES (?, ?, ?)",
                                      [(ip, json.dumps(d, ensure_ascii=False), ts) for ip, d, ts in rows])
                self.conn.execute("DELETE FROM geo WHERE ts < ?", (time.time() - 30 * 86400,))
                self.conn.commit()
        except Exception:
            log_exc("geo_put")

    def load_all(self):
        out = {}
        with self.lock:
            for d, js in self.conn.execute("SELECT date, js FROM days"):
                try:
                    out[d] = json.loads(js)
                except Exception:
                    pass
        return out

    def put(self, date, rec):
        try:
            with self.lock:
                self.conn.execute("INSERT OR REPLACE INTO days(date, js) VALUES (?, ?)",
                                  (date, json.dumps(rec, ensure_ascii=False)))
                self.conn.commit()
        except Exception:
            log_exc("db.put")

    def delete_before(self, date):
        with self.lock:
            self.conn.execute("DELETE FROM days WHERE date < ?", (date,))
            self.conn.commit()

    def clear(self):
        with self.lock:
            self.conn.execute("DELETE FROM days")
            self.conn.commit()
