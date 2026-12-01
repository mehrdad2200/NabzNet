/* NabzNet web dashboard — internet radio (plays on this device; stations from radio-browser.info + defaults) */
"use strict";
(function () {
  var NP = window.NP, h = NP.h, t = function (k, v) { return NP.t(k, v); };
  var aud = NP.$("#aud"), list = [], idx = -1, subs = [], sleepT = null, sleepAt = 0;
  var R = NP.radio = {};
  aud.volume = NP.store.get("vol", 0.7);
  function emit() { subs.forEach(function (f) { try { f(); } catch (e) { } }); }
  ["play", "pause", "playing", "ended", "error", "waiting"].forEach(function (ev) { aud.addEventListener(ev, emit); });
  R.on = function (fn) { subs.push(fn); return function () { subs = subs.filter(function (f) { return f !== fn; }); }; };
  R.playing = function () { return !aud.paused && !aud.ended; };
  R.current = function () { return idx >= 0 ? list[idx] : NP.store.get("last", null); };
  R.volume = function () { return aud.volume; };
  R.setVolume = function (v) { aud.volume = NP.clamp(v, 0, 1); NP.store.set("vol", aud.volume); };
  R.list = function () { return list; };
  R.setList = function (a) { list = a || []; };
  R.favs = function () { return NP.store.get("favs", []); };
  R.isFav = function (s) { return R.favs().some(function (f) { return f.url === s.url; }); };
  R.toggleFav = function (s) {
    var f = R.favs(), i = -1; f.forEach(function (x, k) { if (x.url === s.url) i = k; });
    if (i >= 0) f.splice(i, 1); else f.unshift({ name: s.name, url: s.url, cc: s.cc || "", tags: s.tags || "" });
    NP.store.set("favs", f.slice(0, 60)); emit();
  };
  R.play = function (s, arr) {
    if (arr) list = arr;
    idx = -1; list.forEach(function (x, i) { if (x.url === s.url) idx = i; });
    if (idx < 0) { list.push(s); idx = list.length - 1; }
    aud.src = s.url;
    var p = aud.play(); if (p && p.catch) p.catch(function () { emit(); });
    NP.store.set("last", { name: s.name, url: s.url, cc: s.cc || "", tags: s.tags || "" }); emit();
  };
  R.toggle = function () {
    if (R.playing()) { aud.pause(); return; }
    if (aud.src) { var p = aud.play(); if (p && p.catch) p.catch(function () { }); return; }
    var s = R.current() || list[0]; if (s) R.play(s);
  };
  R.step = function (d) {
    if (!list.length) return; var i = (idx < 0 ? 0 : idx + d + list.length) % list.length; R.play(list[i]);
  };
  R.sleep = function (min) {
    clearTimeout(sleepT); sleepAt = 0;
    if (min > 0) { sleepAt = Date.now() + min * 60000; sleepT = setTimeout(function () { aud.pause(); sleepAt = 0; emit(); }, min * 60000); }
    emit();
  };
  R.sleepLeft = function () { return sleepAt ? Math.max(0, Math.round((sleepAt - Date.now()) / 60000)) : 0; };
  R.load = function () { return NP.api("radio").then(function (a) { if (!list.length) list = a; return a; }).catch(function () { }); };
  R.search = function (q, cc, tag) { return NP.api("radio?q=" + encodeURIComponent(q || "") + "&cc=" + encodeURIComponent(cc || "") + "&tag=" + encodeURIComponent(tag || "")); };

  /* full radio page */
  NP.pages.radio = function (view) {
    var q = h("input", { type: "search", placeholder: t("r_search"), style: "flex:1;min-width:160px" });
    var cc = h("select", { style: "width:auto" }, [["", t("r_any")], ["IR", "Iran"], ["US", "USA"], ["GB", "UK"], ["DE", "Germany"], ["FR", "France"], ["TR", "Turkey"], ["AF", "Afghanistan"], ["AZ", "Azerbaijan"], ["AE", "UAE"], ["IT", "Italy"], ["ES", "Spain"]].map(function (x) { return h("option", { value: x[0] }, x[1]); }));
    var tags = ["news", "pop", "rock", "jazz", "classical", "ambient", "electronic", "hiphop", "talk"], tag = "";
    var chips = h("div", { class: "seg", style: "margin:8px 0" }, tags.map(function (g) { return h("button", { class: "btn sm", "data-g": g, onclick: function () { tag = tag === g ? "" : g; NP.$$("button", chips).forEach(function (b) { b.classList.toggle("on", b.getAttribute("data-g") === tag); }); go(); } }, g); }));
    var box = h("div", { class: "stations" }), now = h("div", { class: "card", style: "margin-bottom:12px" }), mode = "all", res = [];
    var segs = h("div", { class: "seg" }, [["all", t("r_all")], ["favs", t("r_favs")]].map(function (m) { return h("button", { class: "btn sm" + (m[0] === mode ? " on" : ""), "data-m": m[0], onclick: function () { mode = m[0]; NP.$$("button", segs).forEach(function (b) { b.classList.toggle("on", b.getAttribute("data-m") === mode); }); render(); } }, m[1]); }));
    var custom = h("input", { type: "url", placeholder: "https://…/stream.mp3", style: "flex:1" });
    var sl = h("select", { style: "width:auto", onchange: function () { R.sleep(+sl.value); } }, [[0, t("r_sleep_off")], [15, "15 min"], [30, "30 min"], [60, "60 min"], [90, "90 min"]].map(function (x) { return h("option", { value: x[0] }, x[1]); }));
    function render() {
      var arr = mode === "favs" ? R.favs() : res;
      NP.setKids(box, arr.length ? arr.map(function (s) {
        var cur = R.current(), on = cur && cur.url === s.url && R.playing();
        return h("div", { class: "st" + (on ? " on" : ""), onclick: function () { R.play(s, arr.slice()); } }, h("span", { style: "width:20px;display:inline-flex;justify-content:center" }, on ? h("span", { class: "eq" }, h("i"), h("i"), h("i"), h("i")) : NP.icon("play", 14)),
          h("div", { style: "flex:1;min-width:0" }, h("div", { class: "n", style: "font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap" }, s.name), h("div", { class: "m" }, [s.cc, s.tags, s.kbps ? s.kbps + "k" : ""].filter(Boolean).join(" · "))),
          h("button", { class: "ib", onclick: function (e) { e.stopPropagation(); R.toggleFav(s); } }, NP.icon(R.isFav(s) ? "star-fill" : "star", 16)));
      }) : h("div", { class: "empty" }, t("r_none")));
    }
    function nowBar() {
      var s = R.current();
      NP.setKids(now, [h("div", { class: "player" }, h("div", { class: "pi" }, NP.icon("music", 22)), h("div", { style: "flex:1;min-width:0" }, h("div", { style: "font-weight:700;overflow:hidden;text-overflow:ellipsis;white-space:nowrap" }, s ? s.name : t("no_station")), h("div", { class: "m" }, R.playing() ? t("playing") : t("paused") + (R.sleepLeft() ? " · " + R.sleepLeft() + "m" : ""))),
        h("button", { class: "ib", onclick: function () { R.step(-1); } }, NP.icon("skip-back", 16)), h("button", { class: "ib", onclick: function () { R.toggle(); } }, NP.icon(R.playing() ? "pause" : "play", 16)), h("button", { class: "ib", onclick: function () { R.step(1); } }, NP.icon("skip-forward", 16))),
        h("div", { style: "display:flex;gap:10px;align-items:center;margin-top:10px" }, NP.icon("volume", 16), h("input", { type: "range", min: 0, max: 100, value: Math.round(R.volume() * 100), oninput: function () { R.setVolume(this.value / 100); } }), NP.icon("timer", 16), sl)]);
    }
    function go() { NP.setKids(box, h("div", { class: "empty" }, t("loading"))); R.search(q.value.trim(), cc.value, tag).then(function (a) { res = a; render(); }).catch(function () { NP.setKids(box, h("div", { class: "empty" }, t("r_fail"))); }); }
    var gd = NP.debounce(go, 450);
    q.addEventListener("input", gd); cc.addEventListener("change", go);
    view.appendChild(now);
    view.appendChild(h("div", { class: "card" }, h("div", { class: "toolbar" }, q, cc, segs), chips, box,
      h("div", { class: "toolbar", style: "margin-top:10px" }, custom, h("button", { class: "btn", onclick: function () { var u = custom.value.trim(); if (/^https?:\/\//i.test(u)) { R.play({ name: u.replace(/^https?:\/\//, "").slice(0, 40), url: u, cc: "", tags: "custom" }); custom.value = ""; } } }, t("r_play_url")))));
    NP.api("radio").then(function (a) { res = a; if (!R.list().length) R.setList(a); render(); }).catch(function () { render(); });
    nowBar(); var off = R.on(function () { nowBar(); render(); });
    return { update: function () { }, redraw: function () { }, destroy: off };
  };
})();
