/* NabzNet web dashboard — bootstrap: preferences, header, navigation, polling, routing */
"use strict";
(function () {
  var NP = window.NP, h = NP.h;
  var DEF = { preset: "aurora", lang: NP.serverLang, bits: false, h24: true, f: false, city: "", refresh: 1000, rotate: 0, dim: false, dimFrom: 23, dimTo: 7, show: {} };
  var saved = NP.store.get("prefs", {}), k;
  NP.prefs = {};
  for (k in DEF) NP.prefs[k] = saved[k] !== undefined ? saved[k] : DEF[k];
  if (!NP.prefs.show || typeof NP.prefs.show !== "object") NP.prefs.show = {};
  NP.savePrefs = function () { NP.store.set("prefs", NP.prefs); };
  NP.lang = NP.prefs.lang === "en" ? "en" : "fa";
  function applyLang() { document.documentElement.lang = NP.lang; document.documentElement.dir = NP.lang === "fa" ? "rtl" : "ltr"; }
  if (NP.lite) document.body.classList.add("lite");

  var PICON = { wall: "layout-dashboard", monitor: "activity", apps: "wifi", conns: "link", map: "globe", history: "history", tools: "wrench", rules: "shield", radio: "radio", events: "bell", settings: "sliders" };
  var PAGES = ["wall", "monitor", "apps", "conns", "map", "history", "tools", "rules", "radio", "events", "settings"];
  var statusDot = h("i", { class: "dot" }), statusTxt = h("b", null, "…");

  function header() {
    var hdr = NP.$("#hdr");
    NP.setKids(hdr, [h("div", { class: "logo" }, h("i", null, NP.icon("activity", 16)), "NabzNet"), h("span", { class: "chip" }, statusDot, statusTxt), h("span", { class: "sp" }),
      h("span", { class: "chip hide-s", id: "ipchip" }),
      h("button", { class: "ib", title: "Display mode", onclick: function () { NP.go("wall"); NP.kiosk.enter(); } }, NP.icon("maximize", 17)),
      h("button", { class: "ib", title: "Theme", onclick: function () { NP.nextPreset(1); } }, NP.icon("palette", 17)),
      h("button", { class: "ib", title: "Language", onclick: function () { NP.setLang(NP.lang === "fa" ? "en" : "fa"); } }, NP.lang === "fa" ? "EN" : "FA")]);
  }
  function nav() {
    var n = NP.$("#nav");
    NP.setKids(n, PAGES.map(function (p) { return h("button", { class: p === NP.page ? "on" : "", "data-p": p, onclick: function () { NP.go(p); } }, NP.icon(PICON[p], 15), NP.t(p)); }));
  }
  NP.setLang = function (l) { NP.lang = l; NP.prefs.lang = l; NP.savePrefs(); applyLang(); header(); nav(); NP.go(NP.page, true); };

  NP.go = function (p, force) {
    if (PAGES.indexOf(p) < 0) p = "wall";
    if (!force && p === NP.page && NP.pageInst) return;
    if (NP.pageInst && NP.pageInst.destroy) try { NP.pageInst.destroy(); } catch (e) { }
    NP.page = p; NP.pageInst = null;
    var v = NP.$("#view"); NP.clear(v);
    NP.store.set("page", p);
    if (location.hash !== "#/" + p) { try { history.replaceState(null, "", "#/" + p); } catch (e) { location.hash = "#/" + p; } }
    nav();
    try { NP.pageInst = NP.pages[p](v); } catch (e) { v.appendChild(h("div", { class: "card" }, e.message)); if (window.console) console.error(e); }
    if (NP.pageInst && NP.data.live) { try { NP.pageInst.update(NP.data); } catch (e) { } }
    window.scrollTo(0, 0);
  };
  window.addEventListener("hashchange", function () { var p = (location.hash || "").replace("#/", ""); if (p && p !== NP.page) NP.go(p); });

  /* ---------- polling ---------- */
  var timers = [], busy = { live: false, sys: false, map: false };
  function upd() { if (NP.pageInst && NP.pageInst.update) try { NP.pageInst.update(NP.data); } catch (e) { if (window.console) console.error(e); } }
  function fetchLive() {
    if (busy.live) return; busy.live = true;
    NP.api("live").then(function (d) {
      NP.data.live = d; statusDot.className = "dot" + (d.online ? "" : " bad"); statusTxt.textContent = d.online ? (d.ping ? Math.round(d.ping) + " ms" : "online") : NP.t("offline");
      var c = NP.$("#ipchip"); if (c) NP.setKids(c, d.ip ? [NP.icon("globe", 13), " " + d.ip] : "");
      busy.live = false; upd();
    }).catch(function () { busy.live = false; statusDot.className = "dot bad"; statusTxt.textContent = "—"; });
  }
  function fetchSys() {
    if (busy.sys) return; busy.sys = true;
    NP.api("system").then(function (d) { NP.data.sys = d; busy.sys = false; upd(); }).catch(function () { busy.sys = false; });
  }
  function fetchMap() {
    if (busy.map || (NP.page !== "wall")) return; busy.map = true;
    NP.api("map").then(function (d) { NP.data.map = d; busy.map = false; upd(); }).catch(function () { busy.map = false; });
  }
  NP.loadWeather = function (force) {
    if (!force && NP.data.weather && !NP.data.weather.err && Date.now() - (NP.data.weather._t || 0) < 600000) return;
    NP.api("weather?city=" + encodeURIComponent(NP.prefs.city || "")).then(function (w) { w._t = Date.now(); NP.data.weather = w; upd(); }).catch(function () { NP.data.weather = { err: 1, _t: Date.now() }; upd(); });
  };
  NP.restartPolling = function () {
    timers.forEach(clearInterval); timers = [];
    var r = Math.max(1000, NP.prefs.refresh | 0);
    timers.push(setInterval(fetchLive, r)); timers.push(setInterval(fetchSys, Math.max(2000, r))); timers.push(setInterval(fetchMap, 15000));
    timers.push(setInterval(function () { NP.loadWeather(false); }, 60000));
    fetchLive(); fetchSys(); fetchMap(); NP.loadWeather(false);
  };

  /* ---------- start ---------- */
  var qs = {}; location.search.replace(/^\?/, "").split("&").forEach(function (p) { var kv = p.split("="); if (kv[0]) qs[kv[0]] = decodeURIComponent(kv[1] || ""); });
  NP.fontFamily = getComputedStyle(document.body).fontFamily;
  applyLang();
  NP.setPreset(qs.preset || NP.prefs.preset);
  header();
  var start = (location.hash || "").replace("#/", "") || (qs.display === "1" ? "wall" : NP.store.get("page", "wall"));
  NP.go(start, true);
  NP.radio.load();
  NP.restartPolling();
  if (qs.display === "1") {
    NP.go("wall"); NP.kiosk.enter();
    var once = function () { document.removeEventListener("click", once); var e = document.documentElement, f = e.requestFullscreen || e.webkitRequestFullscreen; if (f) try { f.call(e); } catch (x) { } };
    document.addEventListener("click", once);
  }
  if ("serviceWorker" in navigator) { /* intentionally not used: dashboard is served over plain HTTP on the LAN */ }
})();
