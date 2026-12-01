/* NabzNet web dashboard — management pages: monitor, apps, connections, map, history, tools, rules, events, settings */
"use strict";
(function () {
  var NP = window.NP, h = NP.h, C = NP.chart, t = function (k, v) { return NP.t(k, v); };
  NP.pages = NP.pages || {};

  function card(titleKey, icon, extra) {
    var body = h("div", { class: "cb" });
    return { el: h("section", { class: "card" }, h("div", { class: "ch" }, h("span", { class: "ci" }, icon ? NP.icon(icon, 16) : null), h("h3", null, t(titleKey)), extra ? h("span", { class: "cx" }, extra) : null), body), body: body };
  }
  function row(label, ctl) { return h("div", { class: "row" }, h("span", { class: "n" }, label), ctl); }
  function seg(opts, val, fn) {
    var box = h("div", { class: "seg" });
    opts.forEach(function (o) { box.appendChild(h("button", { class: "btn sm" + (o[0] === val ? " on" : ""), onclick: function () { NP.$$("button", box).forEach(function (b) { b.classList.remove("on"); }); this.classList.add("on"); fn(o[0]); } }, o[1])); });
    return box;
  }
  function sw(on, fn) { var e = h("div", { class: "sw" + (on ? " on" : ""), onclick: function () { e.classList.toggle("on"); fn(e.classList.contains("on")); } }); return e; }
  function dl(path, label) { return h("a", { class: "btn sm", href: NP.url(path), download: "" }, NP.icon("download", 13), label); }
  NP.ui = { card: card, row: row, seg: seg, sw: sw, dl: dl };

  /* sortable table: cols [{t, f(row)->node|string, v(row)->sortValue, r}] */
  function table(cols, opt) {
    opt = opt || {};
    var st = { k: opt.sort == null ? -1 : opt.sort, d: opt.dir || -1 }, rows = [], head = h("tr"), body = h("tbody"), tbl = h("table", { class: "tbl" }, h("thead", null, head), body);
    cols.forEach(function (c, i) {
      head.appendChild(h("th", { class: c.r ? "r" : "", onclick: function () { if (c.v === false) return; st.d = st.k === i ? -st.d : -1; st.k = i; render(); } }, t(c.t)));
    });
    function render() {
      var r = rows.slice();
      if (st.k >= 0 && cols[st.k].v) { var v = cols[st.k].v; r.sort(function (a, b) { var x = v(a), y = v(b); return (x > y ? 1 : x < y ? -1 : 0) * st.d; }); }
      NP.clear(body);
      r.slice(0, opt.max || 200).forEach(function (rw) { var tr = h("tr"); cols.forEach(function (c) { var td = h("td", { class: c.r ? "r" : "" }, c.f(rw)); tr.appendChild(td); }); body.appendChild(tr); });
      if (!r.length) body.appendChild(h("tr", null, h("td", { colspan: cols.length, class: "empty" }, t("none"))));
    }
    return { el: h("div", { class: "scroll" }, tbl), set: function (a) { rows = a || []; render(); } };
  }
  NP.ui.table = table;

  function poll(fn, ms) { var id = setInterval(fn, ms); fn(); return function () { clearInterval(id); }; }

  /* ---------- live monitor ---------- */
  NP.pages.monitor = function (view) {
    var defs = [["m_net", "activity"], ["m_ping", "timer"], ["m_cpu", "cpu"], ["m_ram", "memory"], ["m_gpu", "gamepad"], ["m_temp", "thermometer"]], cs = {}, g = h("div", { class: "g2" });
    var tools = h("div", { class: "toolbar" }, dl("/export/system.csv", t("export_sys")));
    defs.forEach(function (d) { var c = card(d[0], d[1]), v = h("div", { class: "num mid" }), cvv = h("div", { style: "height:150px;margin-top:6px" }, h("canvas", { class: "cv" })); c.body.appendChild(v); c.body.appendChild(cvv); g.appendChild(c.el); cs[d[0]] = { v: v, cv: cvv.firstChild }; });
    view.appendChild(tools); view.appendChild(g);
    function draw(d) {
      var l = d.live, s = d.sys, col = NP.colors();
      if (l) {
        NP.setKids(cs.m_net.v, NP.ud(NP.rate(l.down), NP.rate(l.up), 18)); cs.m_net.v.style.color = NP.speedColor(l.down);
        C.line(cs.m_net.cv, [{ d: l.hd, c: function (v) { return NP.speedColor(v); } }, { d: l.hu, c: col.a2 }], { label: function (v) { return NP.rate(v); } });
        cs.m_ping.v.textContent = l.ping ? Math.round(l.ping) + " ms" : "—";
        C.line(cs.m_ping.cv, [{ d: l.hl, c: col.wa }], { label: function (v) { return Math.round(v) + "ms"; } });
      }
      if (s) {
        var n = s.snap;
        cs.m_cpu.v.textContent = n.cpu != null ? n.cpu + "%" : "—"; C.line(cs.m_cpu.cv, [{ d: s.hist.cpu, c: col.a1 }], { max: 100, label: function (v) { return Math.round(v) + "%"; } });
        cs.m_ram.v.textContent = n.ram ? n.ram.pct + "%  ·  " + NP.bytes(n.ram.used) : "—"; C.line(cs.m_ram.cv, [{ d: s.hist.ram, c: col.a2 }], { max: 100, label: function (v) { return Math.round(v) + "%"; } });
        cs.m_gpu.v.textContent = n.gpu && n.gpu.load != null ? Math.round(n.gpu.load) + "%" : "—"; C.line(cs.m_gpu.cv, [{ d: s.hist.gpu, c: col.ok }], { max: 100, label: function (v) { return Math.round(v) + "%"; } });
        cs.m_temp.v.textContent = "CPU " + (n.temps.cpu != null ? Math.round(n.temps.cpu) + "°C" : "—") + "   GPU " + (n.temps.gpu != null ? Math.round(n.temps.gpu) + "°C" : "—");
        C.line(cs.m_temp.cv, [{ d: s.hist.ctemp, c: col.er }, { d: s.hist.gtemp, c: col.wa }], { label: function (v) { return Math.round(v) + "°"; } });
      }
    }
    return { update: draw, redraw: function () { draw(NP.data); }, destroy: function () { } };
  };

  /* ---------- apps ---------- */
  NP.pages.apps = function (view) {
    var q = h("input", { type: "search", placeholder: t("search"), class: "grow" }), only = false, data = [];
    var tb = table([
      { t: "c_app", f: function (a) { return h("span", null, a.n, a.b ? h("span", { class: "tag er", style: "margin:0 6px" }, t("blocked")) : null); }, v: function (a) { return a.n.toLowerCase(); } },
      { t: "download", r: true, f: function (a) { return NP.bytes(a.d); }, v: function (a) { return a.d; } },
      { t: "upload", r: true, f: function (a) { return NP.bytes(a.u); }, v: function (a) { return a.u; } },
      { t: "total", r: true, f: function (a) { return NP.bytes(a.d + a.u); }, v: function (a) { return a.d + a.u; } },
      { t: "live", r: true, f: function (a) { return h("b", { style: "color:" + NP.speedColor(a.r) }, a.r ? NP.rate(a.r) : "—"); }, v: function (a) { return a.r; } },
      { t: "action", v: false, f: function (a) {
        if (a.p) return h("span", { class: "tag" }, NP.icon("lock", 12));
        if (a.b) return h("button", { class: "btn sm p", onclick: function () { NP.cmd("block", { key: a.k, want: false }); setTimeout(load, 900); } }, t("unblock"));
        return h("span", { style: "display:flex;gap:4px" }, h("button", { class: "btn sm", onclick: function () { NP.cmd("block", { key: a.k, want: true, minutes: 60 }); setTimeout(load, 900); } }, t("h1")), h("button", { class: "btn sm d", onclick: function () { NP.cmd("block", { key: a.k, want: true, minutes: 0 }); setTimeout(load, 900); } }, t("block")));
      } }], { sort: 3, dir: -1 });
    var tools = h("div", { class: "toolbar" }, q, seg([["all", t("all")], ["blocked", t("blocked")]], "all", function (v) { only = v === "blocked"; show(); }), dl("/export/apps.csv", "CSV"));
    var c = card("apps", "wifi");
    c.body.appendChild(tb.el); view.appendChild(tools); view.appendChild(c.el);
    function show() { var s = q.value.toLowerCase(); tb.set(data.filter(function (a) { return (!s || a.n.toLowerCase().indexOf(s) >= 0) && (!only || a.b); })); }
    function load() { NP.api("apps").then(function (a) { data = a; show(); }).catch(function () { }); }
    q.addEventListener("input", show);
    var stop = poll(load, 2500);
    return { update: function () { }, redraw: function () { }, destroy: stop };
  };

  /* ---------- connections ---------- */
  NP.pages.conns = function (view) {
    var q = h("input", { type: "search", placeholder: t("search"), class: "grow" }), data = [];
    var tb = table([
      { t: "c_app", f: function (c) { return c.n; }, v: function (c) { return c.n.toLowerCase(); } },
      { t: "remote", f: function (c) { return c.ip + ":" + c.port + (c.h ? " · " + c.h : ""); }, v: function (c) { return c.ip; } },
      { t: "country", f: function (c) { return c.cc ? h("span", null, h("span", { class: "tag" }, c.cc), " ", c.country || "") : ""; }, v: function (c) { return c.cc; } },
      { t: "city", f: function (c) { return c.city; }, v: function (c) { return c.city; } },
      { t: "isp", f: function (c) { return c.isp; }, v: function (c) { return c.isp; } },
      { t: "state", f: function (c) { return h("span", { class: c.st === "Connected" ? "tag ok" : "tag" }, c.st); }, v: function (c) { return c.st; } }], { sort: 0, dir: 1 });
    var tools = h("div", { class: "toolbar" }, q, dl("/export/conns.csv", "CSV"));
    var c = card("conns", "link"); c.body.appendChild(tb.el); view.appendChild(tools); view.appendChild(c.el);
    function show() { var s = q.value.toLowerCase(); tb.set(data.filter(function (x) { return !s || (x.n + x.ip + x.h + x.cc + x.country + x.city + x.isp).toLowerCase().indexOf(s) >= 0; })); }
    q.addEventListener("input", show);
    var stop = poll(function () { NP.api("conns").then(function (a) { data = a; show(); }).catch(function () { }); }, 3000);
    return { update: function () { }, redraw: function () { }, destroy: stop };
  };

  /* ---------- map ---------- */
  NP.pages.map = function (view) {
    var big = h("div", { style: "height:min(56vh,520px)" }, h("canvas", { class: "cv" })), c = card("map", "globe"), tbl = table([{ t: "country", f: function (x) { return x.n + " (" + x.cc + ")"; }, v: function (x) { return x.n; } }, { t: "total", r: true, f: function (x) { return NP.bytes(x.b); }, v: function (x) { return x.b; } }], { sort: 1 });
    c.body.appendChild(big); view.appendChild(c.el); var c2 = card("countries", "globe"); c2.body.appendChild(tbl.el); view.appendChild(h("div", { style: "height:12px" })); view.appendChild(c2.el);
    var last = null;
    function draw() { if (last) C.map(big.firstChild, last.mask, last.marks); }
    var stop = poll(function () { NP.api("map").then(function (m) { last = m; NP.data.map = m; draw(); tbl.set(m.countries); }).catch(function () { }); }, 6000);
    return { update: function () { }, redraw: draw, destroy: stop };
  };

  /* ---------- history ---------- */
  NP.pages.history = function (view) {
    var days = NP.store.get("hd", 14), tools = h("div", { class: "toolbar" }), box = h("div", { class: "stack" });
    view.appendChild(tools); view.appendChild(box);
    var last = null, cvs = {};
    function setup() {
      NP.setKids(tools, [seg([[7, "7"], [14, "14"], [30, "30"], [60, "60"]], days, function (v) { days = v; NP.store.set("hd", v); load(); }), dl("/export/history.csv?days=" + days, "CSV"), h("a", { class: "btn sm p", href: NP.url("/report"), target: "_blank" }, NP.icon("file-text", 13), t("report"))]);
    }
    function mk(title, icon, ht) { var c = card(title, icon), cv = h("div", { style: "height:" + ht + "px" }, h("canvas", { class: "cv" })); c.body.appendChild(cv); return { c: c, cv: cv.firstChild }; }
    var a = mk("h_daily", "calendar", 190), b = mk("h_hours", "clock", 150), cy = mk("h_cycles", "database", 150);
    var tA = table([{ t: "c_app", f: function (x) { return x.n; }, v: function (x) { return x.n; } }, { t: "total", r: true, f: function (x) { return NP.bytes(x.v); }, v: function (x) { return x.v; } }], { sort: 1 }), tD = table([{ t: "domain", f: function (x) { return x.n; }, v: function (x) { return x.n; } }, { t: "total", r: true, f: function (x) { return NP.bytes(x.v); }, v: function (x) { return x.v; } }], { sort: 1 });
    var ca = card("apps", "wifi"), cd = card("domains", "globe"); ca.body.appendChild(tA.el); cd.body.appendChild(tD.el);
    var two = h("div", { class: "g2" }, ca.el, cd.el);
    box.appendChild(a.c.el); box.appendChild(b.c.el); box.appendChild(cy.c.el); box.appendChild(two);
    function draw() {
      if (!last) return; var col = NP.colors(), tot = last.days.map(function (x) { return x.d + x.u; }), mx = Math.max.apply(null, tot.concat([1]));
      C.bars(a.cv, tot, last.days.map(function (x) { return x.l; }), { color: function (v) { return v > mx * .8 ? col.er : v > mx * .5 ? col.wa : col.a1; } });
      C.heat(b.cv, last.hours, col.a2);
      C.bars(cy.cv, last.cycles.map(function (x) { return x.v; }), last.cycles.map(function (x) { return x.l; }), { color: col.ok });
    }
    function load() { setup(); NP.api("history?days=" + days).then(function (d) { last = d; draw(); tA.set(d.apps); tD.set(d.doms); }).catch(function () { }); }
    var stop = poll(load, 15000);
    return { update: function () { }, redraw: draw, destroy: stop };
  };

  /* ---------- tools ---------- */
  NP.pages.tools = function (view) {
    var host = h("input", { type: "text", value: "1.1.1.1", placeholder: t("host") }), out = h("div", { class: "stack" });
    view.appendChild(out);
    var cs = {
      ping: card("w_ping", "timer"), speed: card("w_speed", "rocket"), dns: card("dns", "compass"), lan: card("lanscan", "router"), mtr: card("mtr", "route")
    };
    var pingList = h("div"), spList = h("div"), dnsList = h("div"), lanList = h("div"), mtrList = h("div"), portOut = h("div", { class: "m", style: "margin-top:8px" });
    cs.ping.body.appendChild(pingList);
    cs.speed.body.appendChild(h("button", { class: "btn p", onclick: function () { NP.cmd("speedtest"); } }, NP.icon("play", 12), t("run"))); cs.speed.body.appendChild(spList);
    cs.dns.body.appendChild(h("button", { class: "btn p", onclick: function () { NP.cmd("dns_bench"); } }, NP.icon("play", 12), t("run"))); cs.dns.body.appendChild(dnsList);
    var gw = h("span");
    cs.lan.body.appendChild(h("div", { class: "toolbar" }, h("button", { class: "btn p", onclick: function () { NP.cmd("lan_scan"); } }, NP.icon("play", 12), t("run")), gw)); cs.lan.body.appendChild(lanList); cs.lan.body.appendChild(portOut);
    cs.mtr.body.appendChild(h("div", { class: "toolbar" }, host, h("button", { class: "btn p", onclick: function () { NP.cmd("mtr", { host: host.value }); } }, NP.icon("play", 12), t("run")))); cs.mtr.body.appendChild(mtrList);
    var wu = card("windows", "layout-grid"); wu.body.appendChild(h("button", { class: "btn", onclick: function () { NP.cmd("wu_allow", { minutes: 60 }); } }, t("wu")));
    var g = h("div", { class: "g2" }, cs.ping.el, cs.speed.el); out.appendChild(g); out.appendChild(h("div", { class: "g2" }, cs.dns.el, cs.lan.el)); out.appendChild(cs.mtr.el); out.appendChild(wu.el);
    function ms(v) { return v == null ? NP.colors().er : v > 150 ? NP.colors().er : v > 70 ? NP.colors().wa : NP.colors().ok; }
    function load() {
      NP.api("tools").then(function (x) {
        NP.setKids(pingList, x.ping.map(function (p) { return h("div", { class: "row" }, h("span", { class: "n" }, p.h), h("b", { style: "color:" + ms(p.ms) }, p.ms == null ? "—" : Math.round(p.ms) + " ms")); }));
        NP.setKids(spList, x.speed.slice().reverse().map(function (s) { return h("div", { class: "row" }, h("span", { class: "n" }, NP.dateFmt(new Date(s.t * 1000), "en-GB", { day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" })), h("span", null, NP.ud((+s.dl).toFixed(1), (s.ul == null ? "—" : (+s.ul).toFixed(1)), 12), " Mbps · " + (s.ping == null ? "—" : Math.round(s.ping) + " ms"))); }));
        NP.setKids(dnsList, x.dns.sort(function (a, b) { return (a[2] == null ? 1e9 : a[2]) - (b[2] == null ? 1e9 : b[2]); }).map(function (d) { return h("div", { class: "row" }, h("span", { class: "n" }, d[0] + " · " + d[1]), h("b", { style: "color:" + ms(d[2]) }, d[2] == null ? "timeout" : Math.round(d[2]) + " ms")); }));
        NP.setKids(lanList, x.lan.map(function (d) { return h("div", { class: "row" }, h("span", { class: "n" }, d.ip + " · " + [d.host, d.vendor].filter(Boolean).join(" · ") + " · " + (d.mac || "")), h("button", { class: "btn sm", onclick: function () { NP.cmd("ports", { ip: d.ip }); } }, t("ports"))); }));
        NP.setKids(gw, x.gw ? h("a", { class: "btn", href: "http://" + x.gw, target: "_blank" }, NP.icon("globe", 13), t("router")) : "");
        portOut.textContent = x.ports ? x.ports.ip + ": " + (x.ports.open.length ? x.ports.open.map(function (p) { return p[0] + " " + p[1]; }).join(" · ") : t("none")) : "";
        NP.setKids(mtrList, x.mtr.map(function (m) { return h("div", { class: "row" }, h("span", { class: "n" }, m.ttl + "   " + (m.ip || "*")), h("span", { class: "m" }, Math.round(m.loss) + "%"), h("b", { style: "color:" + ms(m.avg) }, m.avg == null ? "—" : Math.round(m.avg) + " ms")); }));
      }).catch(function () { });
    }
    var stop = poll(load, 2500);
    return { update: function () { }, redraw: function () { }, destroy: stop };
  };

  /* ---------- rules ---------- */
  NP.pages.rules = function (view) {
    var pc = card("profiles", "shield"), sc = card("scheds", "clock"), ic = card("ipb", "ban");
    view.appendChild(h("div", { class: "stack" }, pc.el, sc.el, ic.el));
    function load() {
      NP.api("rules").then(function (d) {
        NP.setKids(pc.body, d.profiles.map(function (p) { return h("div", { class: "row" }, h("span", { class: "n" }, p.name), p.active ? h("button", { class: "btn sm d", onclick: function () { NP.cmd("profile", { id: null }); setTimeout(load, 800); } }, t("off_p")) : h("button", { class: "btn sm p", onclick: function () { NP.cmd("profile", { id: p.id }); setTimeout(load, 800); } }, t("apply"))); }));
        NP.setKids(sc.body, d.schedules.map(function (x) { return h("div", { class: "row" }, h("span", { class: "n" }, x.name), h("span", { class: "m lab" }, h("i", { class: "dot" + (x.enabled ? "" : " off") }), (x.start || "") + " – " + (x.end || ""))); }));
        NP.setKids(ic.body, d.ips.length ? d.ips.map(function (x) { return h("div", { class: "row" }, h("span", { class: "n" }, x)); }) : h("div", { class: "empty" }, t("none")));
      }).catch(function () { });
    }
    var stop = poll(load, 5000);
    return { update: function () { }, redraw: function () { }, destroy: stop };
  };

  /* ---------- events + log ---------- */
  NP.pages.events = function (view) {
    var ec = card("events", "bell"), lc = card("log", "terminal"), pre = h("pre", { style: "white-space:pre-wrap;word-break:break-all;font-size:11px;margin:0;color:var(--mu)" });
    lc.body.appendChild(pre); view.appendChild(h("div", { class: "stack" }, ec.el, lc.el));
    var stop = poll(function () { NP.api("log").then(function (l) { pre.textContent = l.lines.join("\n"); }).catch(function () { }); }, 5000);
    return {
      update: function (d) { if (!d.live) return; NP.setKids(ec.body, d.live.events.length ? d.live.events.map(function (e) { return h("div", { class: "row" }, h("span", { class: "n", style: "white-space:normal" }, e.m), h("span", { class: "m" }, NP.dateFmt(new Date(e.t * 1000), "en-GB", { hour: "2-digit", minute: "2-digit", second: "2-digit" }) + " · " + e.k)); }) : h("div", { class: "empty" }, t("no_events"))); },
      redraw: function () { }, destroy: stop
    };
  };

  /* ---------- settings ---------- */
  NP.pages.settings = function (view) {
    var stack = h("div", { class: "stack" });
    view.appendChild(stack);
    function build() {
      NP.clear(stack);
      var p = NP.prefs, d1 = card("s_dash", "monitor"), d2 = card("s_themes", "palette"), d3 = card("s_widgets", "layout-dashboard"), d4 = card("s_display", "maximize"), d5 = card("s_pc", "sliders");
      d1.body.appendChild(row(t("language"), seg([["fa", "فارسی"], ["en", "English"]], NP.lang, function (v) { NP.setLang(v); })));
      d1.body.appendChild(row(t("units"), seg([[false, "MB/s"], [true, "Mbps"]], !!p.bits, function (v) { p.bits = v; NP.savePrefs(); })));
      d1.body.appendChild(row(t("clock24"), sw(p.h24 !== false, function (v) { p.h24 = v; NP.savePrefs(); })));
      d1.body.appendChild(row(t("fahrenheit"), sw(!!p.f, function (v) { p.f = v; NP.savePrefs(); })));
      var city = h("input", { type: "text", value: p.city || "", placeholder: t("city_ph"), style: "max-width:200px", onchange: function () { p.city = city.value.trim(); NP.savePrefs(); NP.loadWeather(true); } });
      d1.body.appendChild(row(t("city"), city));
      d1.body.appendChild(row(t("refresh"), seg([[1000, "1s"], [2000, "2s"], [5000, "5s"]], p.refresh, function (v) { p.refresh = v; NP.savePrefs(); NP.restartPolling(); })));
      var grid = h("div", { class: "themes" });
      NP.PRESETS.forEach(function (pr) {
        grid.appendChild(h("div", { class: "theme-pick" + (pr.id === NP.preset.id ? " on" : ""), onclick: function () { NP.setPreset(pr.id); build(); } }, h("div", { class: "sw3" }, pr.sw.map(function (c) { return h("i", { style: "background:" + c }); })), h("b", null, pr.name), h("div", { class: "m" }, t("gauge_" + pr.gauge))));
      });
      d2.body.appendChild(grid);
      var show = p.show[NP.preset.id] || (p.show[NP.preset.id] = {}), inP = {};
      NP.preset.items.forEach(function (it) { inP[it[0]] = 1; });
      Object.keys(NP.widgets).forEach(function (id) {
        var on = inP[id] ? show[id] !== false : show[id] === true;
        d3.body.appendChild(row([NP.icon(NP.widgets[id].icon, 15), "  " + t(NP.widgets[id].title)], sw(on, function (v) { show[id] = v; NP.savePrefs(); })));
      });
      d3.body.appendChild(h("div", { class: "m", style: "margin-top:8px" }, t("widgets_note")));
      d4.body.appendChild(h("button", { class: "btn p", onclick: function () { NP.go("wall"); NP.kiosk.enter(); } }, NP.icon("maximize", 15), t("start_display")));
      d4.body.appendChild(h("div", { class: "m", style: "margin:8px 0" }, t("display_note")));
      d4.body.appendChild(row(t("rotate"), seg([[0, t("off")], [1, "1m"], [2, "2m"], [5, "5m"], [15, "15m"]], p.rotate, function (v) { p.rotate = v; NP.savePrefs(); NP.kiosk.setupRotate(); })));
      d4.body.appendChild(row(t("auto_dim"), sw(!!p.dim, function (v) { p.dim = v; NP.savePrefs(); NP.kiosk.checkDim(); })));
      var a = h("input", { type: "number", min: 0, max: 23, value: p.dimFrom, style: "width:70px", onchange: function () { p.dimFrom = +a.value; NP.savePrefs(); } }), b = h("input", { type: "number", min: 0, max: 23, value: p.dimTo, style: "width:70px", onchange: function () { p.dimTo = +b.value; NP.savePrefs(); } });
      d4.body.appendChild(row(t("dim_hours"), h("span", { style: "display:flex;gap:6px" }, a, b)));
      d4.body.appendChild(h("div", { class: "m", style: "margin-top:8px" }, "URL: ?display=1&preset=" + NP.preset.id));
      stack.appendChild(d1.el); stack.appendChild(d2.el); stack.appendChild(d3.el); stack.appendChild(d4.el);
      NP.api("settings").then(function (s) {
        var keys = Object.keys(s);
        keys.forEach(function (k) {
          var v = s[k], lbl = t("set_" + k);
          if (typeof v === "boolean") d5.body.appendChild(row(lbl, sw(v, function (x) { NP.cmd("set", { key: k, value: x }); })));
          else if (typeof v === "number") d5.body.appendChild(row(lbl, h("input", { type: "number", value: v, style: "width:90px", onchange: function () { NP.cmd("set", { key: k, value: +this.value }); } })));
          else if (k === "newapp_mode") d5.body.appendChild(row(lbl, seg([["off", t("off")], ["ask", t("ask")], ["block", t("block")]], v, function (x) { NP.cmd("set", { key: k, value: x }); })));
          else if (k === "pill_mode") d5.body.appendChild(row(lbl, seg([["both", t("both")], ["down", t("download")], ["up", t("upload")], ["sum", t("sum")]], v, function (x) { NP.cmd("set", { key: k, value: x }); })));
        });
        d5.body.appendChild(h("div", { class: "toolbar", style: "margin-top:10px" }, dl("/export/apps.csv", "apps.csv"), dl("/export/conns.csv", "connections.csv"), dl("/export/history.csv?days=60", "history.csv"), dl("/export/system.csv", "system.csv")));
      }).catch(function () { });
      stack.appendChild(d5.el);
      stack.appendChild(h("div", { class: "m", style: "text-align:center" }, "NabzNet v" + NP.version));
    }
    build();
    return { update: function () { }, redraw: function () { }, destroy: function () { } };
  };
})();
