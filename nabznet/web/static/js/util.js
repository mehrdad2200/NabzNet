/* NabzNet web dashboard — core helpers (ES2015, runs on old phones: Chrome 57+, Safari 11+) */
"use strict";
var NP = window.NP = {};
NP.token = document.body.getAttribute("data-t") || "";
NP.version = document.body.getAttribute("data-v") || "";
NP.serverLang = document.body.getAttribute("data-lang") || "fa";

NP.$ = function (s, r) { return (r || document).querySelector(s); };
NP.$$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

/* tiny DOM builder: h("div", {class:"x", onclick:fn}, "text", child, [children]) */
NP.h = function (tag, attrs) {
  var e = document.createElement(tag), i, k, v;
  if (attrs) for (k in attrs) {
    v = attrs[k];
    if (v === false || v == null) continue;
    if (k === "class") e.className = v;
    else if (k.slice(0, 2) === "on") e.addEventListener(k.slice(2), v);
    else if (k === "html") e.innerHTML = v;            /* only used with trusted, static markup */
    else e.setAttribute(k, v === true ? "" : v);
  }
  var add = function (c) {
    if (c == null || c === false) return;
    if (Array.isArray(c)) { c.forEach(add); return; }
    e.appendChild(c && c.nodeType ? c : document.createTextNode(String(c)));
  };
  for (i = 2; i < arguments.length; i++) add(arguments[i]);
  return e;
};
NP.clear = function (el) { while (el.firstChild) el.removeChild(el.firstChild); return el; };
NP.setKids = function (el, kids) {
  NP.clear(el);
  (Array.isArray(kids) ? kids : [kids]).forEach(function (c) { if (c != null && c !== false) el.appendChild(c.nodeType ? c : document.createTextNode(String(c))); });
  return el;
};

/* storage (safe in private mode) */
NP.store = {
  get: function (k, d) { try { var v = localStorage.getItem("np_" + k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
  set: function (k, v) { try { localStorage.setItem("np_" + k, JSON.stringify(v)); } catch (e) { } }
};

/* network */
NP.url = function (path) { return path + (path.indexOf("?") >= 0 ? "&" : "?") + "t=" + encodeURIComponent(NP.token); };
NP.api = function (path, body) {
  var opt = body ? { method: "POST", headers: { "X-NP": "1", "Content-Type": "application/json" }, body: JSON.stringify(body) } : undefined;
  return fetch(NP.url("/api/" + path), opt).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); });
};
NP.cmd = function (c, d) { var o = { cmd: c }; if (d) for (var k in d) o[k] = d[k]; return NP.api("cmd", o); };

/* formatting */
NP.pad = function (n, w) { var s = String(n); while (s.length < (w || 2)) s = "0" + s; return s; };
NP.num = function (n, d) { n = +n; return isFinite(n) ? n.toFixed(d == null ? 0 : d) : "—"; };
NP.bytes = function (n) {
  n = +n || 0; var u = ["B", "KB", "MB", "GB", "TB"], i = 0;
  while (n >= 1024 && i < 4) { n /= 1024; i++; }
  return (i === 0 ? n.toFixed(0) : n.toFixed(n >= 100 ? 0 : n >= 10 ? 1 : 2)) + " " + u[i];
};
NP.rate = function (n) {
  if (NP.prefs && NP.prefs.bits) {
    var b = (+n || 0) * 8, u = ["bps", "Kbps", "Mbps", "Gbps"], i = 0;
    while (b >= 1000 && i < 3) { b /= 1000; i++; }
    return (i === 0 ? b.toFixed(0) : b.toFixed(b >= 100 ? 0 : 1)) + " " + u[i];
  }
  return NP.bytes(n) + "/s";
};
NP.rateParts = function (n) {                         /* [number, unit] for big displays */
  var s = NP.rate(n), i = s.indexOf(" ");
  return [s.slice(0, i), s.slice(i + 1)];
};
NP.dur = function (s) {
  s = Math.max(0, Math.floor(s || 0));
  var d = Math.floor(s / 86400), h = Math.floor(s % 86400 / 3600), m = Math.floor(s % 3600 / 60);
  return (d ? d + "d " : "") + NP.pad(h) + ":" + NP.pad(m);
};
NP.clamp = function (v, a, b) { return Math.max(a, Math.min(b, v)); };

/* speed -> color (teal → amber → red); value in bytes/s */
NP.speedColor = function (bps) {
  var mb = (+bps || 0) / 1048576, t = NP.clamp(Math.log(1 + mb * 4) / Math.log(1 + 40 * 4), 0, 1);
  var hue = 175 - t * 175;
  return "hsl(" + Math.round(hue) + ",85%," + (t > .6 ? 58 : 55) + "%)";
};
NP.loadColor = function (pct) { var c = NP.colors(); return pct >= 90 ? c.er : pct >= 70 ? c.wa : c.ok; };
NP.tempColor = function (t) { var c = NP.colors(); return t >= 85 ? c.er : t >= 70 ? c.wa : c.ok; };

/* theme colors resolved from CSS variables (cached until the theme changes) */
NP._colors = null;
NP.colors = function () {
  if (NP._colors) return NP._colors;
  var cs = getComputedStyle(document.body), g = function (n, d) { var v = cs.getPropertyValue(n).trim(); return v || d; };
  NP._colors = { a1: g("--a1", "#5eead4"), a2: g("--a2", "#a78bfa"), ok: g("--ok", "#34d399"), wa: g("--wa", "#fbbf24"),
    er: g("--er", "#fb7185"), tx: g("--tx", "#eef1fb"), mu: g("--mu", "#94a3c4"), line: g("--line", "rgba(255,255,255,.12)"),
    track: g("--track", "rgba(255,255,255,.10)") };
  return NP._colors;
};
NP.resetColors = function () { NP._colors = null; };

/* detect weak devices -> disable heavy effects */
NP.lite = (function () {
  var ua = navigator.userAgent || "", mem = navigator.deviceMemory, cores = navigator.hardwareConcurrency || 4;
  var m = /Android [2-6]\.|iPhone OS (9|10|11|12)_|CPU OS (9|10|11|12)_|MSIE|Trident/.test(ua);
  return m || (mem && mem <= 2) || cores <= 2;
})();

NP.dateFmt = function (d, locale, opt) { try { return new Intl.DateTimeFormat(locale, opt).format(d); } catch (e) { return ""; } };
NP.debounce = function (fn, ms) { var t; return function () { var a = arguments, c = this; clearTimeout(t); t = setTimeout(function () { fn.apply(c, a); }, ms); }; };
NP.esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
