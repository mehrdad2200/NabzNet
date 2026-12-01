/* NabzNet web dashboard — dashboard widgets. Each widget: build(body, card) -> {update(data), redraw(), destroy()} */
"use strict";
(function () {
  var NP = window.NP, h = NP.h, C = NP.chart, t = function (k, v) { return NP.t(k, v); };
  NP.widgets = {};
  NP.data = { live: null, sys: null, weather: null, map: null, tools: null };

  function W(id, icon, title, build, opts) { NP.widgets[id] = { id: id, icon: icon, title: title, build: build, opts: opts || {} }; }
  function cv() { return h("canvas", { class: "cv" }); }
  function kvRow(pairs) { var s = h("div", { class: "kv" }); pairs.forEach(function (p) { s.appendChild(h("span", null, p[0])); s.appendChild(h("span", null, p[1])); }); return s; }
  function gstyle() { return (NP.preset && NP.preset.gauge) || "ring"; }
  function gaugeBox(h0) { var b = h("div", { class: "gbox", style: "min-height:" + (h0 || 110) + "px" }), c = cv(); b.appendChild(c); return { box: b, cv: c }; }
  function pctText(v) { return Math.round(v * 100) + "%"; }
  function drawGauge(c, v, color, sub, text) {
    C.gaugeTo(c, v, { style: gstyle(), color: color, sub: sub }, text || pctText);
  }

  /* ---------- clock ---------- */
  W("clock", "clock", "w_clock", function (body) {
    var time = h("div", { class: "num time" }), date = h("div", { class: "mid", style: "margin-top:4px;font-weight:700" }),
      sub = h("div", { class: "m" }), bar = h("div", { class: "bar", style: "margin-top:10px" }, h("i")), up = h("div", { class: "m", style: "margin-top:8px" });
    body.appendChild(time); body.appendChild(date); body.appendChild(sub); body.appendChild(bar); body.appendChild(up);
    function tick() {
      var d = new Date(), use24 = NP.prefs.h24 !== false;
      var hh = d.getHours(), mm = NP.pad(d.getMinutes()), ss = NP.pad(d.getSeconds()), suf = "";
      if (!use24) { suf = hh >= 12 ? " PM" : " AM"; hh = hh % 12 || 12; }
      NP.setKids(time, [NP.pad(hh) + ":" + mm, h("small", null, ss + suf)]);
      var loc = NP.lang === "fa" ? "fa-IR" : "en-GB";
      date.textContent = NP.dateFmt(d, loc, { weekday: "long", day: "numeric", month: "long", year: "numeric" });
      var other = NP.lang === "fa" ? NP.dateFmt(d, "en-GB", { day: "numeric", month: "long", year: "numeric" }) : NP.dateFmt(d, "fa-IR-u-ca-persian", { weekday: "long", day: "numeric", month: "long", year: "numeric" });
      sub.textContent = other + (NP.data.weather && NP.data.weather.city ? "  ·  " + NP.data.weather.city : "");
      bar.firstChild.style.width = ((d.getHours() * 3600 + d.getMinutes() * 60 + d.getSeconds()) / 864) + "%";
      var s = NP.data.sys && NP.data.sys.snap;
      up.textContent = s && s.uptime ? t("uptime") + ": " + NP.dur(s.uptime) : "";
    }
    tick(); var tm = setInterval(tick, 1000);
    return { update: function () { }, redraw: function () { }, destroy: function () { clearInterval(tm); } };
  });

  /* ---------- weather ---------- */
  var WMO = function (c, day) {
    if (c === 0) return [day ? "sun" : "moon", "wmo_clear"];
    if (c <= 2) return ["cloud-sun", "wmo_partly"];
    if (c === 3) return ["cloud", "wmo_cloud"];
    if (c === 45 || c === 48) return ["cloud-fog", "wmo_fog"];
    if (c >= 51 && c <= 57) return ["cloud-drizzle", "wmo_drizzle"];
    if ((c >= 61 && c <= 67) || (c >= 80 && c <= 82)) return ["cloud-rain", "wmo_rain"];
    if ((c >= 71 && c <= 77) || c === 85 || c === 86) return ["cloud-snow", "wmo_snow"];
    if (c >= 95) return ["cloud-lightning", "wmo_storm"];
    return ["cloud", "wmo_cloud"];
  };
  W("weather", "cloud-sun", "w_weather", function (body) {
    var top = h("div", { style: "display:flex;align-items:center;gap:12px" }), ic = h("div", { class: "wi" }), tp = h("div", { class: "num big" }), ds = h("div", { class: "m" }), days = h("div", { class: "days" }), info = h("div", { class: "kv", style: "margin-top:8px" });
    top.appendChild(ic); top.appendChild(h("div", null, tp, ds));
    body.appendChild(top); body.appendChild(info); body.appendChild(days);
    return {
      update: function (d) {
        var w = d.weather;
        if (!w) { ds.textContent = t("loading"); return; }
        if (w.err) { ds.textContent = t("w_err"); NP.clear(days); NP.clear(info); tp.textContent = "—"; return; }
        var m = WMO(w.code, w.day), deg = NP.prefs.f ? "°F" : "°C", cv_ = function (x) { return NP.prefs.f ? x * 9 / 5 + 32 : x; };
        NP.setKids(ic, NP.icon(m[0], 56)); tp.textContent = Math.round(cv_(w.temp)) + deg; ds.textContent = t(m[1]) + " · " + w.city;
        NP.setKids(info, [h("span", null, t("w_feels")), h("span", null, Math.round(cv_(w.feels)) + deg), h("span", null, NP.icon("droplets", 13), " ", t("w_hum")), h("span", null, w.hum + "%"), h("span", null, NP.icon("wind", 13), " ", t("w_wind")), h("span", null, NP.num(w.wind) + " km/h")]);
        NP.setKids(days, w.daily.slice(1, 6).map(function (x) {
          var dn = NP.dateFmt(new Date(x.d + "T12:00:00"), NP.lang === "fa" ? "fa-IR" : "en-GB", { weekday: "short" });
          return h("div", null, dn, h("b", null, NP.icon(WMO(x.code, 1)[0], 20)), Math.round(cv_(x.max)) + "° / " + Math.round(cv_(x.min)) + "°");
        }));
      }, redraw: function () { }
    };
  });

  /* ---------- network speed ---------- */
  W("net", "activity", "w_net", function (body) {
    var top = h("div", { style: "display:flex;gap:18px;flex-wrap:wrap;align-items:flex-end" }),
      dn = h("div", { class: "num big" }), up = h("div", { class: "num big" }), chart = h("div", { style: "flex:1;min-height:90px;margin:8px 0 6px" }, cv()), foot = h("div", { class: "m", style: "display:flex;gap:14px;flex-wrap:wrap" });
    top.appendChild(h("div", null, h("div", { class: "m lab" }, NP.icon("arrow-down", 13, "dn"), t("download")), dn));
    top.appendChild(h("div", null, h("div", { class: "m lab" }, NP.icon("arrow-up", 13, "up"), t("upload")), up));
    body.style.display = "flex"; body.style.flexDirection = "column";
    body.appendChild(top); body.appendChild(chart); body.appendChild(foot);
    function put(el, v) { var p = NP.rateParts(v); el.style.color = NP.speedColor(v); NP.setKids(el, [p[0], h("span", { class: "unit" }, p[1])]); }
    var last = null;
    function draw() {
      if (!last) return;
      C.line(chart.firstChild, [{ d: last.hd, c: function (v) { return NP.speedColor(v); } }, { d: last.hu, c: NP.colors().a2 }], { label: function (v) { return NP.rate(v); } });
    }
    return {
      update: function (d) {
        var l = d.live; if (!l) return; last = l;
        put(dn, l.down); put(up, l.up);
        NP.setKids(foot, [h("span", { class: "lab" }, t("peak") + ": ", NP.ud(NP.rate(l.peak[0]), NP.rate(l.peak[1]), 11)), h("span", { class: "lab" }, t("today") + ": ", NP.ud(NP.bytes(l.today[0]), NP.bytes(l.today[1]), 11)), h("span", { class: "lab" }, l.ping ? [NP.icon("timer", 12), Math.round(l.ping) + " ms"] : (l.online ? "" : [NP.icon("alert", 12), t("offline")]))]);
        draw();
      }, redraw: draw
    };
  });

  /* ---------- ping / latency ---------- */
  W("ping", "timer", "w_ping", function (body) {
    var big = h("div", { class: "num big" }), chart = h("div", { style: "min-height:80px;flex:1" }, cv()), st = h("div", { class: "m", style: "margin-top:4px" }), list = h("div", { style: "margin-top:6px" });
    body.style.display = "flex"; body.style.flexDirection = "column";
    body.appendChild(big); body.appendChild(chart); body.appendChild(st); body.appendChild(list);
    var last = null, tool = null, tt = 0;
    function draw() { if (last) C.line(chart.firstChild, [{ d: last.hl, c: function (v) { return v > 150 ? NP.colors().er : v > 70 ? NP.colors().wa : NP.colors().ok; } }], { label: function (v) { return Math.round(v) + "ms"; } }); }
    return {
      update: function (d) {
        var l = d.live; if (!l) return; last = l;
        var v = l.hl.filter(function (x) { return x > 0; }), lost = l.hl.length - v.length, avg = v.length ? v.reduce(function (a, b) { return a + b; }, 0) / v.length : 0;
        var jit = 0; for (var i = 1; i < v.length; i++) jit += Math.abs(v[i] - v[i - 1]); jit = v.length > 1 ? jit / (v.length - 1) : 0;
        big.style.color = l.ping > 150 ? NP.colors().er : l.ping > 70 ? NP.colors().wa : NP.colors().ok;
        NP.setKids(big, [l.ping ? Math.round(l.ping) : "—", h("span", { class: "unit" }, "ms")]);
        st.textContent = "avg " + Math.round(avg) + " · " + t("jitter") + " " + jit.toFixed(1) + " · " + t("loss") + " " + Math.round(100 * lost / Math.max(1, l.hl.length)) + "%";
        draw();
        if (Date.now() - tt > 5000) { tt = Date.now(); NP.api("tools").then(function (x) { tool = x; NP.setKids(list, x.ping.slice(0, 5).map(function (p) { return h("div", { class: "row" }, h("span", { class: "n" }, p.h), h("b", { style: "color:" + (p.ms == null ? NP.colors().er : p.ms > 150 ? NP.colors().er : p.ms > 70 ? NP.colors().wa : NP.colors().ok) }, p.ms == null ? "—" : Math.round(p.ms) + " ms")); })); }).catch(function () { }); }
      }, redraw: draw
    };
  });

  /* ---------- quota ---------- */
  W("quota", "database", "w_quota", function (body) {
    var wrap = h("div", { style: "display:flex;gap:14px;flex-wrap:wrap;justify-content:space-around;align-items:center" }), gx = h("div", { style: "margin-top:10px" });
    body.appendChild(wrap); body.appendChild(gx);
    var cells = [], key = "";
    return {
      update: function (d) {
        var l = d.live; if (!l) return;
        var k = l.quota.map(function (q) { return q.k; }).join("|");
        if (k !== key) {
          key = k; NP.clear(wrap); cells = [];
          l.quota.forEach(function (q) { var g = gaugeBox(96); g.box.style.width = "110px"; g.box.style.flex = "none"; var c = h("div", { style: "text-align:center" }, g.box, h("div", { class: "m" }, q.k), h("div", { class: "m q" })); wrap.appendChild(c); cells.push({ g: g, c: c }); });
          if (!l.quota.length) wrap.appendChild(h("div", { class: "empty" }, t("no_quota")));
        }
        l.quota.forEach(function (q, i) {
          var f = q.l ? q.u / q.l : 0, col = f >= 1 ? NP.colors().er : f >= .8 ? NP.colors().wa : NP.colors().a1;
          drawGauge(cells[i].g.cv, Math.min(1, f), col, "", pctText);
          cells[i].c.lastChild.textContent = NP.bytes(q.u) + " / " + NP.bytes(q.l);
        });
        var g = l.gx, tot = (g.ir + g.world) || 1;
        NP.setKids(gx, [h("div", { class: "bar" }, h("i", { style: "width:" + (100 * g.ir / tot) + "%;background:" + NP.colors().a1 })),
          h("div", { class: "row" }, h("span", { class: "n" }, t("domestic")), h("b", null, NP.bytes(g.ir))), h("div", { class: "row" }, h("span", { class: "n" }, t("international")), h("b", null, NP.bytes(g.world)))]);
      }, redraw: function () { }
    };
  });

  /* ---------- CPU ---------- */
  W("cpu", "cpu", "w_cpu", function (body) {
    var g = gaugeBox(110), info = h("div", { class: "kv", style: "margin-top:6px" }), cores = h("div", { class: "cores" }), sp = h("div", { style: "height:34px;margin-top:6px" }, cv());
    body.style.display = "flex"; body.style.flexDirection = "column";
    body.appendChild(g.box); body.appendChild(info); body.appendChild(cores); body.appendChild(sp);
    var last = null;
    function draw() { if (last) C.spark(sp.firstChild, last.hist.cpu, NP.colors().a1); }
    return {
      update: function (d) {
        var s = d.sys; if (!s || !s.snap.cpu_n) return; last = s; var n = s.snap;
        drawGauge(g.cv, n.cpu / 100, NP.loadColor(n.cpu), n.freq ? (n.freq / 1000).toFixed(1) + " GHz" : "", function (v) { return Math.round(v * 100) + "%"; });
        NP.setKids(info, [h("span", null, t("cores")), h("span", null, String(n.cpu_n)), h("span", null, t("temp")), h("span", null, n.temps.cpu != null ? Math.round(n.temps.cpu) + "°C" : "—")]);
        var kids = n.cores.map(function (c) { var i = h("i"); i.style.height = Math.max(6, c) + "%"; i.style.background = NP.loadColor(c); return i; });
        NP.setKids(cores, kids); draw();
      }, redraw: draw
    };
  });

  /* ---------- RAM ---------- */
  W("ram", "memory", "w_ram", function (body) {
    var g = gaugeBox(110), info = h("div", { class: "kv", style: "margin-top:6px" }), sw = h("div", { class: "bar", style: "margin-top:8px" }, h("i")), sp = h("div", { style: "height:34px;margin-top:6px" }, cv());
    body.style.display = "flex"; body.style.flexDirection = "column";
    body.appendChild(g.box); body.appendChild(info); body.appendChild(sw); body.appendChild(sp);
    var last = null;
    function draw() { if (last) C.spark(sp.firstChild, last.hist.ram, NP.colors().a2); }
    return {
      update: function (d) {
        var s = d.sys; if (!s || !s.snap.ram) return; last = s; var r = s.snap.ram, w = s.snap.swap;
        drawGauge(g.cv, r.pct / 100, NP.loadColor(r.pct), NP.bytes(r.used), function (v) { return Math.round(v * 100) + "%"; });
        NP.setKids(info, [h("span", null, t("used")), h("span", null, NP.bytes(r.used) + " / " + NP.bytes(r.total)), h("span", null, "Swap"), h("span", null, NP.bytes(w.used) + " / " + NP.bytes(w.total))]);
        sw.firstChild.style.width = w.pct + "%"; draw();
      }, redraw: draw
    };
  });

  /* ---------- GPU ---------- */
  W("gpu", "gamepad", "w_gpu", function (body) {
    var g = gaugeBox(110), name = h("div", { class: "m", style: "text-align:center;margin-top:4px" }), info = h("div", { class: "kv", style: "margin-top:6px" }), vr = h("div", { class: "bar", style: "margin-top:8px" }, h("i"));
    body.style.display = "flex"; body.style.flexDirection = "column";
    body.appendChild(g.box); body.appendChild(name); body.appendChild(info); body.appendChild(vr);
    return {
      update: function (d) {
        var s = d.sys; if (!s) return; var gp = s.snap.gpu;
        if (!gp || gp.load == null) { C.gauge(g.cv, 0, { style: gstyle(), color: NP.colors().mu, text: "—" }); name.textContent = gp && gp.name ? gp.name : t("no_gpu"); NP.clear(info); vr.firstChild.style.width = "0"; return; }
        drawGauge(g.cv, gp.load / 100, NP.loadColor(gp.load), gp.temp != null ? Math.round(gp.temp) + "°C" : "", function (v) { return Math.round(v * 100) + "%"; });
        name.textContent = gp.name || "GPU";
        var rows = []; if (gp.mem_total) rows.push(h("span", null, "VRAM"), h("span", null, NP.bytes(gp.mem_used) + " / " + NP.bytes(gp.mem_total)));
        if (gp.fan != null) rows.push(h("span", null, t("fan")), h("span", null, Math.round(gp.fan) + "%")); if (gp.power != null) rows.push(h("span", null, t("power")), h("span", null, Math.round(gp.power) + " W"));
        NP.setKids(info, rows); vr.firstChild.style.width = (gp.mem_total ? 100 * gp.mem_used / gp.mem_total : 0) + "%";
      }, redraw: function () { }
    };
  });

  /* ---------- temperatures + battery ---------- */
  W("temp", "thermometer", "w_temp", function (body) {
    var wrap = h("div", { style: "display:flex;gap:10px;justify-content:space-around" }), a = gaugeBox(100), b = gaugeBox(100), bat = h("div", { class: "m", style: "margin-top:8px;text-align:center" });
    var la = h("div", { class: "m", style: "text-align:center" }, "CPU"), lb = h("div", { class: "m", style: "text-align:center" }, "GPU");
    wrap.appendChild(h("div", { style: "flex:1;display:flex;flex-direction:column" }, a.box, la)); wrap.appendChild(h("div", { style: "flex:1;display:flex;flex-direction:column" }, b.box, lb));
    body.appendChild(wrap); body.appendChild(bat);
    function one(c, v) { if (v == null) { C.gauge(c, 0, { style: gstyle(), color: NP.colors().mu, text: "—" }); return; } drawGauge(c, v / 110, NP.tempColor(v), "", function () { return Math.round(v) + "°"; }); }
    return {
      update: function (d) {
        var s = d.sys; if (!s) return; var n = s.snap; one(a.cv, n.temps.cpu); one(b.cv, n.temps.gpu);
        NP.setKids(bat, n.battery ? [NP.icon("battery", 14), " " + n.battery.pct + "% ", n.battery.plugged ? NP.icon("zap", 13) : ""] : "");
      }, redraw: function () { }
    };
  });

  /* ---------- disks ---------- */
  W("disk", "hard-drive", "w_disk", function (body) {
    var list = h("div"), io = h("div", { class: "m", style: "margin-top:6px" });
    body.appendChild(list); body.appendChild(io);
    return {
      update: function (d) {
        var s = d.sys; if (!s) return; var n = s.snap;
        NP.setKids(list, (n.disks || []).map(function (k) { return h("div", { style: "margin:6px 0" }, h("div", { class: "row", style: "border:0;padding:0" }, h("b", null, k.m), h("span", { class: "m" }, NP.bytes(k.used) + " / " + NP.bytes(k.total))), h("div", { class: "bar", style: "margin-top:4px" }, h("i", { style: "width:" + k.pct + "%;background:" + NP.loadColor(k.pct) }))); }));
        io.textContent = n.dio ? "R " + NP.rate(n.dio.r) + "   W " + NP.rate(n.dio.w) : "";
      }, redraw: function () { }
    };
  });

  /* ---------- top processes ---------- */
  W("procs", "bar-chart", "w_procs", function (body) {
    var mode = "cpu", seg = h("div", { class: "seg", style: "margin-bottom:6px" }), list = h("div"), last = null;
    ["cpu", "mem"].forEach(function (m) { seg.appendChild(h("button", { class: "btn sm" + (m === mode ? " on" : ""), "data-m": m, onclick: function () { mode = m; NP.$$("button", seg).forEach(function (b) { b.classList.toggle("on", b.getAttribute("data-m") === mode); }); render(); } }, m === "cpu" ? "CPU" : "RAM")); });
    body.appendChild(seg); body.appendChild(list);
    function render() {
      if (!last) return; var rows = last.snap.procs[mode] || [], mx = Math.max.apply(null, rows.map(function (r) { return r.v; }).concat([1]));
      NP.setKids(list, rows.map(function (r) { return h("div", { style: "margin:5px 0" }, h("div", { class: "row", style: "border:0;padding:0" }, h("span", { class: "n" }, r.n), h("b", null, mode === "cpu" ? r.v.toFixed(1) + "%" : NP.bytes(r.v))), h("div", { class: "bar", style: "height:5px;margin-top:3px" }, h("i", { style: "width:" + (100 * r.v / mx) + "%" }))); }));
    }
    return { update: function (d) { if (d.sys) { last = d.sys; render(); } }, redraw: function () { } };
  });

  /* ---------- top network apps ---------- */
  W("apps", "wifi", "w_apps", function (body) {
    var list = h("div");
    body.appendChild(list);
    return {
      update: function (d) {
        var l = d.live; if (!l) return; var mx = Math.max.apply(null, l.top.map(function (a) { return a.r; }).concat([1]));
        NP.setKids(list, l.top.length ? l.top.map(function (a) { return h("div", { style: "margin:5px 0" }, h("div", { class: "row", style: "border:0;padding:0" }, h("span", { class: "n" }, a.n), h("b", { style: "color:" + NP.speedColor(a.r) }, NP.rate(a.r))), h("div", { class: "bar", style: "height:5px;margin-top:3px" }, h("i", { style: "width:" + (100 * a.r / mx) + "%;background:" + NP.speedColor(a.r) }))); }) : h("div", { class: "empty" }, t("idle")));
      }, redraw: function () { }
    };
  });

  /* ---------- connections / countries ---------- */
  W("conns", "link", "w_conns", function (body) {
    var top = h("div", { style: "display:flex;gap:20px" }), c1 = h("div", { class: "num mid" }), c2 = h("div", { class: "num mid" }), list = h("div", { style: "margin-top:8px" });
    top.appendChild(h("div", null, h("div", { class: "m" }, t("connections")), c1)); top.appendChild(h("div", null, h("div", { class: "m" }, t("apps")), c2));
    body.appendChild(top); body.appendChild(list);
    return {
      update: function (d) {
        if (d.live) { c1.textContent = d.live.conns; c2.textContent = d.live.apps_n; }
        var m = d.map; if (m) NP.setKids(list, m.countries.slice(0, 5).map(function (c) { return h("div", { class: "row" }, h("span", { class: "n" }, c.n), h("span", { class: "m" }, NP.bytes(c.b))); }));
      }, redraw: function () { }
    };
  });

  /* ---------- world map ---------- */
  W("map", "globe", "w_map", function (body) {
    var c = h("div", { style: "flex:1;min-height:150px" }, cv()); body.style.display = "flex"; body.style.flexDirection = "column"; body.appendChild(c);
    var last = null; function draw() { if (last) C.map(c.firstChild, last.mask, last.marks); }
    return { update: function (d) { if (d.map) { last = d.map; draw(); } }, redraw: draw };
  });

  /* ---------- radio mini player ---------- */
  W("radio", "radio", "w_radio", function (body) {
    var pi = h("div", { class: "pi" }, NP.icon("music", 22)), nm = h("div", { class: "n", style: "font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis" }), sub = h("div", { class: "m" });
    var prev = h("button", { class: "ib", onclick: function () { NP.radio.step(-1); } }, NP.icon("skip-back", 16)), play = h("button", { class: "ib", onclick: function () { NP.radio.toggle(); } }, NP.icon("play", 16)), next = h("button", { class: "ib", onclick: function () { NP.radio.step(1); } }, NP.icon("skip-forward", 16));
    var vol = h("input", { type: "range", min: 0, max: 100, value: Math.round(NP.radio.volume() * 100), oninput: function () { NP.radio.setVolume(vol.value / 100); } });
    var more = h("a", { class: "btn sm", href: "#/radio" }, t("stations"));
    body.appendChild(h("div", { class: "player" }, pi, h("div", { style: "min-width:0;flex:1" }, nm, sub))); body.appendChild(h("div", { style: "display:flex;gap:6px;align-items:center;margin-top:10px" }, prev, play, next, vol)); body.appendChild(h("div", { style: "margin-top:8px" }, more));
    function sync() { var s = NP.radio.current(); nm.textContent = s ? s.name : t("no_station"); sub.textContent = NP.radio.playing() ? t("playing") : t("paused"); NP.setKids(play, NP.icon(NP.radio.playing() ? "pause" : "play", 16)); }
    var off = NP.radio.on(sync); sync();
    return { update: function () { }, redraw: function () { }, destroy: off };
  });

  /* ---------- events ---------- */
  W("events", "bell", "w_events", function (body) {
    var list = h("div"); body.appendChild(list);
    return { update: function (d) { if (!d.live) return; var ev = d.live.events.slice(0, 6); NP.setKids(list, ev.length ? ev.map(function (e) { return h("div", { class: "row" }, h("span", { class: "n" }, e.m), h("span", { class: "m" }, NP.dateFmt(new Date(e.t * 1000), "en-GB", { hour: "2-digit", minute: "2-digit" }))); }) : h("div", { class: "empty" }, t("no_events"))); }, redraw: function () { } };
  });

  /* ---------- system info ---------- */
  W("sysinfo", "server", "w_sysinfo", function (body) {
    var kv = h("div", { class: "kv" }); body.appendChild(kv);
    return {
      update: function (d) {
        var s = d.sys && d.sys.snap, l = d.live; if (!s || !l) return;
        NP.setKids(kv, [["Host", s.host], ["OS", s.os], ["CPU", s.cpu_name || "—"], ["GPU", s.gpu && s.gpu.name ? s.gpu.name : "—"], [t("public_ip"), l.ip || "—"], [t("uptime"), NP.dur(s.uptime)], ["NabzNet", "v" + l.version]].map(function (p) { return [h("span", null, p[0]), h("span", null, p[1])]; }).reduce(function (a, b) { return a.concat(b); }, []));
      }, redraw: function () { }
    };
  });

  /* ---------- speed test ---------- */
  W("speed", "rocket", "w_speed", function (body) {
    var big = h("div", { class: "num mid" }), list = h("div", { style: "margin-top:6px" }), btn = h("button", { class: "btn p sm", onclick: function () { NP.cmd("speedtest"); btn.textContent = t("running"); setTimeout(function () { btn.textContent = t("run"); }, 15000); } }, t("run")), tt = 0;
    body.appendChild(big); body.appendChild(list); body.appendChild(h("div", { style: "margin-top:8px" }, btn));
    return {
      update: function () {
        if (Date.now() - tt < 8000) return; tt = Date.now();
        NP.api("tools").then(function (x) {
          var s = x.speed.slice(-1)[0];
          NP.setKids(big, s ? [NP.icon("arrow-down", 16, "dn"), (+s.dl).toFixed(1), h("span", { class: "unit" }, "Mbps"), "  ", NP.icon("arrow-up", 16, "up"), (s.ul == null ? "—" : (+s.ul).toFixed(1))] : "—");
          NP.setKids(list, x.speed.slice(-4).reverse().map(function (r) { return h("div", { class: "row" }, h("span", { class: "n" }, NP.dateFmt(new Date(r.t * 1000), "en-GB", { day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" })), h("span", { class: "m" }, NP.ud((+r.dl).toFixed(1), (r.ul == null ? "—" : (+r.ul).toFixed(1)), 11), " · " + (r.ping == null ? "—" : Math.round(r.ping) + "ms"))); }));
        }).catch(function () { });
      }, redraw: function () { }
    };
  });
})();
