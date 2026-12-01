"""گزارش HTML روزانه/هفتگی."""
import datetime
import socket

from nabznet.config import DATA_DIR
from nabznet.i18n import LANG, T
from nabznet.utils import fmt_bytes, g2j


def build_report(e, days=7, title=None, end_offset=0):
    """گزارش مستقل HTML (بدون وابستگی) برای n روز اخیر + مقایسه‌ی دوره‌های سهمیه"""
    import html as _h
    esc = lambda s: _h.escape(str(s))
    today = datetime.date.fromisoformat(e.data["date"])
    recs = [(e._iso_back(i + end_offset), e.day_record(e._iso_back(i + end_offset))) for i in range(days - 1, -1, -1)]
    tot_d = sum(r["d"] for _, r in recs if r)
    tot_u = sum(r["u"] for _, r in recs if r)
    apps, doms, hrs = {}, {}, [0] * 24
    gx = {"ir": [0, 0], "world": [0, 0], "lan": [0, 0]}
    for _, r in recs:
        if not r:
            continue
        for k, v in (r.get("a") or {}).items():
            a = apps.setdefault(k, [v[0], 0, 0])
            a[1] += v[1]
            a[2] += v[2]
        for k, v in (r.get("dm") or {}).items():
            x = doms.setdefault(k, [0, 0])
            x[0] += v[0]
            x[1] += v[1]
        for i, h in enumerate(r.get("h") or []):
            hrs[i] += h[0] + h[1]
        for k in gx:
            g = (r.get("gx") or {}).get(k)
            if g:
                gx[k][0] += g[0]
                gx[k][1] += g[1]
    top_apps = sorted(apps.values(), key=lambda a: -(a[1] + a[2]))[:12]
    top_doms = sorted(doms.items(), key=lambda kv: -(kv[1][0] + kv[1][1]))[:12]
    # دوره‌های سهمیه
    cyc, s = [], e.cycle_start()
    for _ in range(6):
        nxt, tot, d = e.cycle_next(s), 0, s
        while d < nxt and d <= today:
            r = e.day_record(d.isoformat())
            if r:
                tot += r["d"] + r["u"]
            d += datetime.timedelta(days=1)
        cyc.append((s, tot))
        s = e.cycle_start(s - datetime.timedelta(days=1))
    cyc.reverse()

    def bars(items, w=640, h=150, col="#38bdf8"):
        mx = max([v for _, v in items] + [1])
        n = max(1, len(items))
        bw = (w - 20) / n
        out = [f'<svg viewBox="0 0 {w} {h + 22}" width="100%" role="img">']
        for i, (lbl, v) in enumerate(items):
            bh = (h - 10) * v / mx
            x = 10 + i * bw
            out.append(f'<rect x="{x + 2:.1f}" y="{h - bh:.1f}" width="{max(2, bw - 4):.1f}" height="{bh:.1f}" '
                       f'rx="3" fill="{col}"><title>{esc(lbl)}: {esc(fmt_bytes(v))}</title></rect>')
            if n <= 14 or i % 3 == 0:
                out.append(f'<text x="{x + bw / 2:.1f}" y="{h + 14}" font-size="10" text-anchor="middle" '
                           f'fill="#94a3b8">{esc(lbl)}</text>')
        out.append("</svg>")
        return "".join(out)

    def table(rows, head):
        t = ["<table><tr>" + "".join(f"<th>{esc(x)}</th>" for x in head) + "</tr>"]
        for r in rows:
            t.append("<tr>" + "".join(f"<td>{esc(x)}</td>" for x in r) + "</tr>")
        return "".join(t) + "</table>"

    def dlabel(d):
        if e.cfg.get("cycle_cal") == "jalali":
            jy, jm, jd = g2j(d.year, d.month, d.day)
            return f"{jy}/{jm:02d}/{jd:02d}"
        return d.isoformat()

    day_items = [(dlabel(datetime.date.fromisoformat(i)) [-5:], (r["d"] + r["u"]) if r else 0) for i, r in recs]
    hour_items = [(f"{h:02d}", v) for h, v in enumerate(hrs)]
    cyc_items = [(dlabel(a)[-5:], v) for a, v in cyc]
    split_total = sum(sum(v) for v in gx.values()) or 1
    ttl = title or T["rp_title"]
    html_ = f"""<!doctype html><html lang="{LANG}" dir="{'rtl' if LANG == 'fa' else 'ltr'}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(ttl)}</title><style>
:root{{--bg:#f4f6fb;--card:#fff;--tx:#0f172a;--mu:#64748b;--ln:#e2e8f0}}
@media(prefers-color-scheme:dark){{:root{{--bg:#0b1020;--card:#141a2f;--tx:#e8ecf8;--mu:#94a3b8;--ln:#26304d}}}}
body{{margin:0;background:var(--bg);color:var(--tx);font-family:Vazirmatn,Tahoma,Segoe UI,sans-serif;padding:20px}}
.w{{max-width:860px;margin:auto}}.c{{background:var(--card);border:1px solid var(--ln);border-radius:16px;padding:16px;margin-bottom:14px}}
h1{{margin:0 0 4px}}h2{{margin:0 0 10px;font-size:16px}}.m{{color:var(--mu);font-size:13px}}
.g{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}}.k b{{display:block;font-size:22px}}
table{{width:100%;border-collapse:collapse;font-size:14px}}th,td{{padding:6px 8px;border-bottom:1px solid var(--ln);text-align:start}}
th{{color:var(--mu);font-weight:600}}</style></head><body><div class="w">
<div class="c"><h1>{esc(ttl)}</h1><div class="m">{esc(dlabel(datetime.date.fromisoformat(recs[0][0])))} → {esc(dlabel(datetime.date.fromisoformat(recs[-1][0])))}
 · {esc(socket.gethostname())} · {esc(datetime.datetime.now().strftime('%Y-%m-%d %H:%M'))}</div></div>
<div class="c g"><div class="k"><span class="m">{esc(T['down'])}</span><b>{esc(fmt_bytes(tot_d))}</b></div>
<div class="k"><span class="m">{esc(T['up'])}</span><b>{esc(fmt_bytes(tot_u))}</b></div>
<div class="k"><span class="m">{esc(T['rp_total'])}</span><b>{esc(fmt_bytes(tot_d + tot_u))}</b></div>
<div class="k"><span class="m">{esc(T['rp_avg'])}</span><b>{esc(fmt_bytes((tot_d + tot_u) / max(1, len(recs))))}</b></div></div>
<div class="c"><h2>{esc(T['rp_daily'])}</h2>{bars(day_items)}</div>
<div class="c"><h2>{esc(T['rp_hours'])}</h2>{bars(hour_items, col="#a78bfa")}</div>
<div class="c"><h2>{esc(T['rp_split'])}</h2>{table([(T['rp_ir'], fmt_bytes(sum(gx['ir'])), f"{100 * sum(gx['ir']) / split_total:.0f}%"),
 (T['rp_world'], fmt_bytes(sum(gx['world'])), f"{100 * sum(gx['world']) / split_total:.0f}%"),
 (T['rp_lan'], fmt_bytes(sum(gx['lan'])), f"{100 * sum(gx['lan']) / split_total:.0f}%")], (T['rp_kind'], T['rp_total'], '%'))}</div>
<div class="c"><h2>{esc(T['rp_apps'])}</h2>{table([(a[0], fmt_bytes(a[1]), fmt_bytes(a[2]), fmt_bytes(a[1] + a[2])) for a in top_apps],
 (T['c_app'], T['down'], T['up'], T['rp_total']))}</div>
<div class="c"><h2>{esc(T['rp_doms'])}</h2>{table([(k, fmt_bytes(v[0]), fmt_bytes(v[1])) for k, v in top_doms], (T['rp_domain'], T['down'], T['up']))}</div>
<div class="c"><h2>{esc(T['rp_cycles'])}</h2>{bars(cyc_items, col="#34d399")}</div>
<div class="m">NabzNet</div></div></body></html>"""
    return html_


def save_report(e, kind, days, end_offset=0):
    """ذخیره‌ی گزارش در پوشه‌ی reports و برگرداندن مسیر آن"""
    d = DATA_DIR / "reports"
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"nabznet-{kind}-{e.data['date']}.html"
    path.write_text(build_report(e, days, end_offset=end_offset), "utf-8")
    old = sorted(d.glob("nabznet-*.html"), key=lambda p: p.stat().st_mtime)[:-40]
    for p in old:
        try:
            p.unlink()
        except Exception:
            pass
    return path
