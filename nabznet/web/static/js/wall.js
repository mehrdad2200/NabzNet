/* NabzNet web dashboard — wall (live dashboard of widgets), 10 presets, display (kiosk) mode */
"use strict";
(function () {
  var NP = window.NP, h = NP.h, t = function (k, v) { return NP.t(k, v); };
  NP.pages = NP.pages || {};

  /* presets: layout [widget, span(of 12 columns), rows], theme = same id, gauge style */
  var P = function (id, name, gauge, sw, items) { return { id: id, name: name, gauge: gauge, sw: sw, items: items }; };
  NP.PRESETS = [
    P("aurora", "Aurora", "ring", ["#5eead4", "#a78bfa", "#38bdf8"], [["clock", 4, 2], ["net", 8, 2], ["weather", 4, 2], ["cpu", 2, 3], ["ram", 2, 3], ["gpu", 2, 3], ["quota", 4, 3], ["ping", 4, 2], ["apps", 4, 2], ["map", 8, 2], ["radio", 4, 2], ["temp", 4, 2], ["disk", 4, 2], ["procs", 4, 2], ["conns", 4, 2], ["events", 4, 2], ["speed", 4, 2], ["sysinfo", 4, 2]]),
    P("cockpit", "Cockpit", "dial", ["#ff9f1c", "#00e5ff", "#27e0a0"], [["net", 8, 2], ["clock", 4, 2], ["cpu", 3, 3], ["gpu", 3, 3], ["ram", 3, 3], ["temp", 3, 3], ["ping", 6, 2], ["quota", 6, 2], ["procs", 6, 2], ["disk", 6, 2]]),
    P("neon", "Neon Grid", "seg", ["#00f0ff", "#ff2bd6", "#39ff88"], [["clock", 4, 2], ["net", 8, 2], ["cpu", 4, 3], ["gpu", 4, 3], ["ram", 4, 3], ["weather", 4, 2], ["ping", 4, 2], ["radio", 4, 2], ["map", 8, 2], ["events", 4, 2]]),
    P("mono", "Mono", "bar", ["#ffffff", "#9a9a9a", "#444"], [["clock", 6, 2], ["net", 6, 2], ["quota", 6, 2], ["weather", 6, 2], ["cpu", 4, 2], ["ram", 4, 2], ["ping", 4, 2]]),
    P("rgb", "Gamer RGB", "ring", ["#ff0080", "#39ffb0", "#7b2ff7"], [["cpu", 3, 3], ["gpu", 3, 3], ["ram", 3, 3], ["net", 3, 3], ["ping", 6, 2], ["temp", 6, 2], ["procs", 6, 2], ["radio", 6, 2]]),
    P("terminal", "Terminal", "bar", ["#33ff66", "#ffe66d", "#1fa845"], [["sysinfo", 6, 2], ["net", 6, 2], ["cpu", 4, 2], ["ram", 4, 2], ["gpu", 4, 2], ["procs", 6, 2], ["disk", 6, 2], ["events", 12, 2]]),
    P("paper", "Paper", "arc", ["#0b6e4f", "#c2410c", "#efeae0"], [["clock", 4, 2], ["weather", 4, 2], ["net", 4, 2], ["cpu", 4, 3], ["ram", 4, 3], ["quota", 4, 3], ["apps", 6, 2], ["disk", 6, 2]]),
    P("sunset", "Sunset", "ring", ["#ff7a59", "#ffd166", "#2a0e3d"], [["clock", 5, 2], ["weather", 7, 2], ["net", 8, 2], ["radio", 4, 2], ["cpu", 3, 3], ["ram", 3, 3], ["gpu", 3, 3], ["quota", 3, 3]]),
    P("ocean", "Ocean", "dial", ["#22d3ee", "#60a5fa", "#03111f"], [["net", 8, 3], ["clock", 4, 2], ["weather", 4, 2], ["cpu", 4, 3], ["ram", 4, 3], ["gpu", 4, 3], ["ping", 6, 2], ["map", 6, 2]]),
    P("lcd", "Retro LCD", "seg", ["#ffb000", "#ff6a00", "#120a00"], [["clock", 6, 2], ["net", 6, 2], ["cpu", 4, 3], ["ram", 4, 3], ["temp", 4, 3], ["ping", 6, 2], ["apps", 6, 2]])
  ];
  NP.presetById = function (id) { for (var i = 0; i < NP.PRESETS.length; i++) if (NP.PRESETS[i].id === id) return NP.PRESETS[i]; return NP.PRESETS[0]; };

  NP.setPreset = function (id) {
    NP.preset = NP.presetById(id);
    NP.prefs.preset = NP.preset.id; NP.savePrefs();
    document.body.setAttribute("data-theme", NP.preset.id);
    NP.resetColors();
    var m = document.querySelector("meta[name=theme-color]");
    if (m) m.setAttribute("content", getComputedStyle(document.body).getPropertyValue("--bg").trim() || "#070b16");
    if (NP.pageInst && NP.pageInst.relayout) NP.pageInst.relayout(); else if (NP.pageInst && NP.pageInst.redraw) NP.pageInst.redraw();
    if (NP.onPreset) NP.onPreset();
  };
  NP.nextPreset = function (d) {
    var i = NP.PRESETS.indexOf(NP.preset); NP.setPreset(NP.PRESETS[(i + (d || 1) + NP.PRESETS.length) % NP.PRESETS.length].id);
  };

  function colsFor(w) { return w >= 1000 ? 12 : w >= 700 ? 6 : w >= 480 ? 4 : 2; }
  function spanFor(s, cols) {
    if (cols === 12) return s;
    if (cols === 6) return Math.min(6, Math.max(1, Math.round(s / 2)));
    if (cols === 4) return s >= 6 ? 4 : 2;
    return s >= 6 ? 2 : 1;
  }

  /* effective items for current preset honoring per-widget visibility */
  NP.effectiveItems = function (p) {
    var show = (NP.prefs.show || {})[p.id] || {}, out = [], seen = {};
    p.items.forEach(function (it) { seen[it[0]] = 1; if (show[it[0]] !== false) out.push(it); });
    Object.keys(NP.widgets).forEach(function (id) { if (!seen[id] && show[id] === true) out.push([id, 4, 2]); });
    return out;
  };

  NP.pages.wall = function (view) {
    var grid = h("div", { class: "grid" }), insts = [];
    view.appendChild(grid);
    function destroy() { insts.forEach(function (i) { if (i.inst.destroy) try { i.inst.destroy(); } catch (e) { } }); insts = []; NP.clear(grid); }
    /* greedy dense packing; in display mode we drop widgets that do not fit the screen height */
    function pack(items, cols, maxRows) {
      var occ = [], out = [], used = 0;
      function free(r, c, sp, rs) { for (var y = r; y < r + rs; y++) for (var x = c; x < c + sp; x++) if (occ[y] && occ[y][x]) return false; return true; }
      items.forEach(function (it) {
        var sp = spanFor(it[1], cols), rs = it[2], done = false;
        for (var r = 0; r < 60 && !done; r++) for (var c = 0; c + sp <= cols && !done; c++) {
          if (free(r, c, sp, rs)) {
            if (maxRows && r + rs > maxRows) { done = true; break; }
            for (var y = r; y < r + rs; y++) { occ[y] = occ[y] || []; for (var x = c; x < c + sp; x++) occ[y][x] = 1; }
            out.push({ it: it, r: r, c: c, sp: sp, rs: rs }); used = Math.max(used, r + rs); done = true;
          }
        }
      });
      return { cells: out, rows: used };
    }
    function layout() {
      destroy();
      var kiosk = document.body.classList.contains("kiosk"), cols = colsFor(kiosk ? window.innerWidth : (view.clientWidth || window.innerWidth));
      grid.style.gridTemplateColumns = "repeat(" + cols + ",minmax(0,1fr))";
      var items = NP.effectiveItems(NP.preset).filter(function (it) { return NP.widgets[it[0]]; }), cells;
      if (kiosk) {
        var avail = window.innerHeight - 20, maxRows = Math.max(3, Math.floor(avail / 84)), pk = pack(items, cols, maxRows);
        grid.style.gridTemplateRows = "repeat(" + Math.max(1, pk.rows) + ",minmax(0,1fr))"; grid.style.gridAutoRows = ""; cells = pk.cells;
      } else {
        grid.style.gridTemplateRows = ""; grid.style.gridAutoRows = "104px";
        cells = items.map(function (it) { return { it: it, sp: spanFor(it[1], cols), rs: it[2] }; });
      }
      cells.forEach(function (cl) {
        var def = NP.widgets[cl.it[0]];
        var body = h("div", { class: "cb", style: "height:calc(100% - 28px)" });
        var card = h("section", { class: "card w-" + def.id + " widget" }, h("div", { class: "ch" }, h("span", { class: "ci" }, NP.icon(def.icon, 16)), h("h3", null, t(def.title))), body);
        if (cl.r != null) { card.style.gridColumn = (cl.c + 1) + " / span " + cl.sp; card.style.gridRow = (cl.r + 1) + " / span " + cl.rs; }
        else { card.style.gridColumn = "span " + cl.sp; card.style.gridRow = "span " + cl.rs; }
        grid.appendChild(card);
        try { insts.push({ id: def.id, inst: def.build(body, card) }); } catch (e) { body.textContent = e.message; }
      });
      update();
    }
    function update() { insts.forEach(function (i) { try { i.inst.update(NP.data); } catch (e) { if (window.console) console.error(i.id, e); } }); }
    var rs = NP.debounce(function () { var c = colsFor(view.clientWidth || window.innerWidth); if (c !== grid._cols) { grid._cols = c; layout(); } else insts.forEach(function (i) { if (i.inst.redraw) i.inst.redraw(); }); }, 150);
    window.addEventListener("resize", rs); window.addEventListener("orientationchange", rs);
    grid._cols = colsFor(view.clientWidth || window.innerWidth);
    layout();
    return { update: update, redraw: function () { insts.forEach(function (i) { if (i.inst.redraw) i.inst.redraw(); }); }, relayout: layout, destroy: function () { window.removeEventListener("resize", rs); window.removeEventListener("orientationchange", rs); destroy(); } };
  };

  /* ---------- display (kiosk) mode ---------- */
  var K = NP.kiosk = { on: false, rot: null, shift: null, dimT: null, hideT: null, lock: null };
  function fsEl() { return document.fullscreenElement || document.webkitFullscreenElement || document.msFullscreenElement; }
  function reqFs() { var e = document.documentElement, f = e.requestFullscreen || e.webkitRequestFullscreen || e.msRequestFullscreen || e.mozRequestFullScreen; if (f) try { var p = f.call(e); if (p && p.catch) p.catch(function () { }); } catch (x) { } }
  function exitFs() { var f = document.exitFullscreen || document.webkitExitFullscreen || document.msExitFullscreen; if (f && fsEl()) try { f.call(document); } catch (x) { } }
  function wake() { try { if (navigator.wakeLock) navigator.wakeLock.request("screen").then(function (l) { K.lock = l; }).catch(function () { }); } catch (e) { } }
  function bar() {
    var b = NP.$("#kbar");
    NP.setKids(b, [h("button", { class: "ib", onclick: function () { NP.nextPreset(-1); } }, NP.icon("chevron-left", 18)), h("span", { class: "chip" }, NP.preset.name), h("button", { class: "ib", onclick: function () { NP.nextPreset(1); } }, NP.icon("chevron-right", 18)),
      h("button", { class: "ib", onclick: function () { NP.prefs.rotate = NP.prefs.rotate ? 0 : 2; NP.savePrefs(); K.setupRotate(); bar(); } }, [NP.icon("repeat", 17), NP.prefs.rotate ? " " + NP.prefs.rotate + "m" : ""]),
      h("button", { class: "ib", onclick: function () { NP.prefs.dim = !NP.prefs.dim; NP.savePrefs(); K.checkDim(); } }, NP.icon("moon", 17)),
      h("button", { class: "ib", onclick: function () { K.exit(); } }, NP.icon("x", 18))]);
  }
  K.setupRotate = function () {
    clearInterval(K.rot); K.rot = null;
    if (K.on && NP.prefs.rotate > 0) K.rot = setInterval(function () { NP.nextPreset(1); }, NP.prefs.rotate * 60000);
  };
  K.checkDim = function () {
    var hr = new Date().getHours(), a = NP.prefs.dimFrom, b = NP.prefs.dimTo, night = a > b ? (hr >= a || hr < b) : (hr >= a && hr < b);
    document.body.classList.toggle("dim", !!(K.on && NP.prefs.dim && night));
  };
  K.enter = function () {
    if (K.on) return; K.on = true; document.body.classList.add("kiosk"); reqFs(); wake(); bar();
    if (NP.pageInst && NP.pageInst.relayout) NP.pageInst.relayout();
    K.setupRotate(); K.checkDim(); K.dimT = setInterval(K.checkDim, 60000);
    K.shift = setInterval(function () { var v = NP.$("#view"); if (v) v.style.transform = "translate(" + (Math.random() * 6 - 3).toFixed(1) + "px," + (Math.random() * 6 - 3).toFixed(1) + "px)"; }, 60000);
    document.addEventListener("visibilitychange", K.vis);
  };
  K.vis = function () { if (K.on && document.visibilityState === "visible") wake(); };
  K.exit = function () {
    if (!K.on) return; K.on = false; document.body.classList.remove("kiosk", "dim"); exitFs();
    clearInterval(K.rot); clearInterval(K.dimT); clearInterval(K.shift); NP.$("#kbar").classList.remove("show");
    var v = NP.$("#view"); if (v) v.style.transform = "";
    try { if (K.lock) K.lock.release(); } catch (e) { } K.lock = null; document.removeEventListener("visibilitychange", K.vis);
    if (NP.pageInst && NP.pageInst.relayout) NP.pageInst.relayout();
  };
  /* tap on the screen shows the small control bar for a few seconds */
  document.addEventListener("click", function (e) {
    if (!K.on) return; var b = NP.$("#kbar"); if (b.contains(e.target)) { clearTimeout(K.hideT); K.hideT = setTimeout(function () { b.classList.remove("show"); }, 4000); return; }
    bar(); b.classList.add("show"); clearTimeout(K.hideT); K.hideT = setTimeout(function () { b.classList.remove("show"); }, 4000);
  });
  document.addEventListener("fullscreenchange", function () { if (K.on && !fsEl()) { /* user left fullscreen: keep layout, show bar */ } });
})();
