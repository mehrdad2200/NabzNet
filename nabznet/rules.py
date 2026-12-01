"""گروه‌ها، پروفایل‌ها و زمان‌بندی قطع اینترنت."""
import datetime
import random
import time

from nabznet.config import PROTECTED, WD_FULL, WD_ORDER
from nabznet.i18n import LANG, T
from nabznet.utils import minutes_of, rtl


GROUP_DEFS = [
    ("messengers", ["telegram", "whatsapp", "signal", "discord", "skype", "viber", "wechat", "eitaa", "bale",
                    "rubika", "soroush", "igap", "messenger", "teams", "slack"]),
    ("browsers", ["chrome", "firefox", "msedge", "opera", "brave", "vivaldi", "iexplore", "yandex"]),
    ("games", ["steam", "epicgames", "epic games", "origin", "battle.net", "blizzard", "riot", "valorant", "league",
               "ubisoft", "uplay", "gog", "fortnite", "minecraft", "roblox", "genshin", "dota", "csgo", "cs2",
               "pubg", "rockstar", "eadesktop", "ea desktop"]),
    ("updaters", ["update", "updater", "adobe", "creative cloud", "officeclicktorun"]),
    ("cloud", ["onedrive", "dropbox", "googledrive", "drivefs", "icloud", "megasync", "syncthing", "backup"]),
    ("torrent", ["qbittorrent", "utorrent", "bittorrent", "transmission", "deluge", "vuze", "idman",
                 "freedownloadmanager"]),
    ("mail", ["outlook", "thunderbird", "mailspring", "mailbird", "foxmail"]),
    ("remote", ["anydesk", "teamviewer", "rustdesk", "ultraviewer", "mstsc", "parsec"]),
]


PROFILE_DEFS = [
    ("work", ["games", "torrent"], False),
    ("game", ["updaters", "cloud", "torrent"], True),
    ("saver", ["games", "updaters", "cloud", "torrent"], False),
    ("movie", ["messengers", "updaters", "cloud", "torrent"], True),
    ("personal", ["messengers", "mail", "remote", "cloud"], True),
    ("night", ["messengers", "games", "updaters"], True),
]


ALL_DAYS = list(range(7))


WORK_DAYS = [5, 6, 0, 1, 2]            # شنبه تا چهارشنبه (دوشنبه=۰)


RULE_DEFS = [
    ("rn_upd", "updaters", ALL_DAYS, "01:00", "07:00", "allow"),
    ("rn_games", "games", WORK_DAYS, "09:00", "17:00", "block"),
    ("rn_msg", "messengers", ALL_DAYS, "00:00", "07:00", "block"),
    ("rn_focus", "messengers", WORK_DAYS, "10:00", "12:00", "block"),
    ("rn_tor", "torrent", ALL_DAYS, "01:00", "07:00", "allow"),
]


def new_id():
    return f"{int(time.time() * 1000)}{random.randint(100, 999)}"


def default_groups():
    return [{"id": gid, "name": T["g_" + gid], "kw": list(kw), "builtin": True} for gid, kw in GROUP_DEFS]


def default_profiles():
    return [{"id": pid, "name": T["pf_" + pid], "desc": T["pd_" + pid], "groups": list(gs), "apps": [],
             "dnd": dnd, "builtin": True} for pid, gs, dnd in PROFILE_DEFS]


def default_rules():
    return [{"id": "def_" + k, "name": T[k], "target": {"type": "group", "id": gid}, "days": list(days),
             "from": f, "to": t, "action": act, "enabled": False, "builtin": True}
            for k, gid, days, f, t, act in RULE_DEFS]


def seed_defaults(engine):
    """بار اول (یا بعد از ارتقا) گروه‌ها، پروفایل‌ها و قانون‌های پیش‌فرض را می‌سازد."""
    d = engine.data
    if d.get("seeded"):
        return
    profs = default_profiles()
    for p in d.get("profiles") or []:                  # مهاجرت از قالب قدیمی
        if "id" in p:
            profs.append(p)
            continue
        apps = [{"key": k, "n": a.get("n", k), "p": a.get("p")} for k, a in (p.get("apps") or {}).items()]
        profs.append({"id": new_id(), "name": p.get("name", "?"), "desc": "", "groups": [], "apps": apps, "dnd": False})
    scheds = []
    for r in d.get("schedules") or []:
        if "target" in r:
            scheds.append(r)
            continue
        scheds.append({"id": r.get("id", new_id()), "name": r.get("name", "?"),
                       "target": {"type": "app", "key": r.get("key", ""), "n": r.get("name", ""), "p": r.get("path")},
                       "days": r.get("days", ALL_DAYS), "from": r.get("from", "00:00"), "to": r.get("to", "00:00"),
                       "action": r.get("action", "block"), "enabled": True})
    d["groups"] = default_groups()
    d["profiles"] = profs
    d["schedules"] = scheds + default_rules()
    d["seeded"] = True
    engine.save()


def restore_defaults(engine, what):
    d = engine.data
    if what == "groups":
        d["groups"] = default_groups()
    elif what == "profiles":
        d["profiles"] = default_profiles() + [p for p in d["profiles"] if not p.get("builtin")]
    elif what == "rules":
        d["schedules"] = default_rules() + [r for r in d["schedules"] if not r.get("builtin")]
    engine.save()


def known_apps(engine):
    """همه‌ی برنامه‌های دیده‌شده: {key: {n, p}} (به‌جز پروسه‌های حیاتی)"""
    pool = {}
    for src in (engine.data["app_reg"], engine.data["apps"], engine.data["blocked"]):
        for k, a in src.items():
            if a.get("p") and (a.get("n") or "").lower() not in PROTECTED:
                pool[k] = {"n": a.get("n", k), "p": a["p"]}
    return pool


def find_group(engine, gid):
    return next((g for g in engine.data["groups"] if g["id"] == gid), None)


def group_matches(engine, g):
    kws = [k.strip().lower() for k in g.get("kw", []) if k.strip()]
    if not kws:
        return []
    out = []
    for key, a in known_apps(engine).items():
        hay = (a["n"] or "").lower() + " " + a["p"].lower()
        if any(k in hay for k in kws):
            out.append((key, a["n"], a["p"]))
    return out


def rule_targets(engine, r):
    t = r.get("target") or {}
    if t.get("type") == "app":
        return [(t["key"], t.get("n", t["key"]), t.get("p"))] if t.get("p") else []
    g = find_group(engine, t.get("id"))
    return group_matches(engine, g) if g else []


def profile_targets(engine, p):
    out, seen = [], set()
    for gid in p.get("groups", []):
        g = find_group(engine, gid)
        for k, n, path in (group_matches(engine, g) if g else []):
            if k not in seen:
                seen.add(k)
                out.append((k, n, path))
    for a in p.get("apps", []):
        if a.get("key") and a.get("p") and a["key"] not in seen:
            seen.add(a["key"])
            out.append((a["key"], a.get("n", a["key"]), a["p"]))
    return out


def profile_summary(engine, p):
    names = []
    for gid in p.get("groups", []):
        g = find_group(engine, gid)
        if g:
            names.append(g["name"])
    t = profile_targets(engine, p)
    lines = []
    if p.get("desc"):
        lines.append(p["desc"])
    lines.append(f"{T['r_groups_pick']}: " + (("، " if LANG == "fa" else ", ").join(names) or "—"))
    if t:
        lines.append(f"{T['r_matches']} {len(t)} {T['r_apps_n']}: " + ", ".join(x[1] for x in t[:8]) + (" …" if len(t) > 8 else ""))
    else:
        lines.append(T["r_no_match"])
    if p.get("dnd"):
        lines.append("🔕 " + T["r_dnd_check"])
    return "\n".join(x for x in lines if x.strip())


def sched_active(rule, now=None):
    now = now or datetime.datetime.now()
    f, t = minutes_of(rule.get("from", "00:00")), minutes_of(rule.get("to", "00:00"))
    cur = now.hour * 60 + now.minute
    days = rule.get("days") or list(range(7))
    wd = now.weekday()
    if f == t:
        return wd in days
    if f < t:
        return f <= cur < t and wd in days
    if cur >= f:
        return wd in days
    return cur < t and ((wd - 1) % 7) in days


def sched_wants_block(rule, now=None):
    inside = sched_active(rule, now)
    return inside if rule.get("action", "block") == "block" else not inside


def rule_text(engine, r):
    days = r.get("days") or list(range(7))
    dtxt = T["every_day"] if len(days) == 7 else "، ".join(WD_FULL[LANG][d] for d in WD_ORDER[LANG] if d in days)
    beh = T["r_block"] if r.get("action", "block") == "block" else T["r_allow"]
    t = r.get("target") or {}
    if t.get("type") == "group":
        g = find_group(engine, t.get("id"))
        who = f"[{g['name']}]" if g else "[?]"
    else:
        who = t.get("n", "")
    parts = ["\u200e" + r["name"] + "\u200e", "\u200e" + who + "\u200e", dtxt,
             "\u200e" + f"{r['from']}–{r['to']}" + "\u200e", beh]
    return rtl("  ·  ".join(parts))
