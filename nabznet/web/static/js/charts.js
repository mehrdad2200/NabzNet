/* NabzNet web dashboard — canvas charts: line/area, bars, gauges (ring/arc/seg/dial/bar), donut, spark, heat, world map */
"use strict";
(function () {
  var NP = window.NP, C = NP.chart = {};
  var PI = Math.PI;

  function dpr() { return Math.min(window.devicePixelRatio || 1, NP.lite ? 1.5 : 2.5); }
  function font(px, weight) { return (weight || 600) + " " + px + "px " + (NP.fontFamily || "sans-serif"); }
  function niceMax(m) {
    if (!(m > 0)) return 1;
    m *= 1.12;
    var p = Math.pow(10, Math.floor(Math.log(m) / Math.LN10)), n = m / p;
    return (n <= 1 ? 1 : n <= 2 ? 2 : n <= 5 ? 5 : 10) * p;
  }
  C.niceMax = niceMax;

  /* prepare a canvas: matches CSS size, HiDPI, cleared; returns {g,w,h} in CSS pixels */
  C.fit = function (cv) {
    var r = cv.getBoundingClientRect(), w = Math.max(10, Math.floor(r.width)), h = Math.max(10, Math.floor(r.height)), d = dpr();
    if (cv._w !== w || cv._h !== h || cv._d !== d) { cv.width = Math.round(w * d); cv.height = Math.round(h * d); cv._w = w; cv._h = h; cv._d = d; }
    var g = cv.getContext("2d");
    g.setTransform(d, 0, 0, d, 0, 0);
    g.clearRect(0, 0, w, h);
    return { g: g, w: w, h: h };
  };

  function alpha(col, a) {
    if (col.charAt(0) === "#") {
      var c = col.length === 4 ? "#" + col[1] + col[1] + col[2] + col[2] + col[3] + col[3] : col;
      return "rgba(" + parseInt(c.slice(1, 3), 16) + "," + parseInt(c.slice(3, 5), 16) + "," + parseInt(c.slice(5, 7), 16) + "," + a + ")";
    }
    if (col.indexOf("hsl(") === 0) return col.replace("hsl(", "hsla(").replace(")", "," + a + ")");
    if (col.indexOf("rgb(") === 0) return col.replace("rgb(", "rgba(").replace(")", "," + a + ")");
    return col;
  }
  C.alpha = alpha;

  function smooth(g, pts) {
    g.moveTo(pts[0][0], pts[0][1]);
    for (var i = 1; i < pts.length - 1; i++) {
      var mx = (pts[i][0] + pts[i + 1][0]) / 2, my = (pts[i][1] + pts[i + 1][1]) / 2;
      g.quadraticCurveTo(pts[i][0], pts[i][1], mx, my);
    }
    var l = pts[pts.length - 1];
    g.lineTo(l[0], l[1]);
  }

  /* line/area chart. series:[{d:[..], c:"#hex"|fn(last)->color, fill:true}], o:{max,min,grid,label,left,right,top,bottom,smooth,dots} */
  C.line = function (cv, series, o) {
    o = o || {};
    var f = C.fit(cv), g = f.g, w = f.w, h = f.h, col = NP.colors();
    var pl = o.left || 0, pr = o.right || 0, pt = o.top == null ? 8 : o.top, pb = o.bottom == null ? 4 : o.bottom;
    var max = o.max;
    if (max == null) { max = 0; series.forEach(function (s) { s.d.forEach(function (v) { if (v > max) max = v; }); }); max = niceMax(max); }
    var min = o.min || 0, span = (max - min) || 1, ph = h - pt - pb, pw = w - pl - pr;
    var ng = o.grid == null ? 3 : o.grid, i;
    g.lineWidth = 1; g.strokeStyle = col.line; g.fillStyle = col.mu; g.font = font(10, 500); g.textBaseline = "middle";
    for (i = 0; i <= ng; i++) {
      var y = pt + ph * i / ng;
      g.globalAlpha = i === ng ? .9 : .55;
      g.beginPath(); g.moveTo(pl, y + .5); g.lineTo(w - pr, y + .5); g.stroke();
      if (o.label && i < ng) { g.globalAlpha = .85; g.textAlign = o.labelRight ? "right" : "left"; g.fillText(o.label(max - span * i / ng), o.labelRight ? w - 2 : pl + 3, y + 8); }
    }
    g.globalAlpha = 1;
    series.forEach(function (s) {
      var d = s.d, n = d.length;
      if (n < 2) return;
      var last = d[n - 1], c = typeof s.c === "function" ? s.c(last) : s.c, pts = [];
      for (i = 0; i < n; i++) pts.push([pl + i * pw / (n - 1), pt + ph * (1 - NP.clamp((d[i] - min) / span, 0, 1))]);
      g.beginPath();
      if (o.smooth === false || n < 4) { g.moveTo(pts[0][0], pts[0][1]); for (i = 1; i < n; i++) g.lineTo(pts[i][0], pts[i][1]); } else smooth(g, pts);
      if (s.fill !== false) {
        g.save();
        g.lineTo(pts[n - 1][0], pt + ph); g.lineTo(pts[0][0], pt + ph); g.closePath();
        var gr = g.createLinearGradient(0, pt, 0, pt + ph);
        gr.addColorStop(0, alpha(c, .34)); gr.addColorStop(1, alpha(c, .02));
        g.fillStyle = gr; g.fill(); g.restore();
        g.beginPath();
        if (o.smooth === false || n < 4) { g.moveTo(pts[0][0], pts[0][1]); for (i = 1; i < n; i++) g.lineTo(pts[i][0], pts[i][1]); } else smooth(g, pts);
      }
      g.lineWidth = 2; g.lineJoin = "round"; g.lineCap = "round"; g.strokeStyle = c; g.stroke();
      var lp = pts[n - 1];
      if (!NP.lite && o.dots !== false) {
        g.beginPath(); g.fillStyle = alpha(c, .25); g.arc(lp[0], lp[1], 6, 0, PI * 2); g.fill();
        g.beginPath(); g.fillStyle = c; g.arc(lp[0], lp[1], 2.8, 0, PI * 2); g.fill();
      }
    });
  };

  /* bar chart with auto label thinning. o:{color(fn(v,i)|str), fmt, labelEvery} */
  C.bars = function (cv, vals, labels, o) {
    o = o || {};
    var f = C.fit(cv), g = f.g, w = f.w, h = f.h, col = NP.colors(), n = vals.length;
    if (!n) return;
    var max = o.max != null ? o.max : niceMax(Math.max.apply(null, vals.concat([1])) / 1.12);
    var pb = labels ? 16 : 4, pt = 8, ph = h - pt - pb, bw = w / n, i;
    g.lineWidth = 1; g.strokeStyle = col.line;
    for (i = 0; i <= 3; i++) { var y = pt + ph * i / 3; g.globalAlpha = .5; g.beginPath(); g.moveTo(0, y + .5); g.lineTo(w, y + .5); g.stroke(); }
    g.globalAlpha = 1;
    var gap = Math.max(1.5, bw * .18), step = 1;
    if (labels) {
      g.font = font(10, 500);
      var mw = 0; labels.forEach(function (l) { mw = Math.max(mw, g.measureText(String(l)).width); });
      step = Math.max(1, Math.ceil((mw + 8) / bw));
    }
    for (i = 0; i < n; i++) {
      var v = vals[i], bh = Math.max(v > 0 ? 2 : 0, ph * NP.clamp(v / max, 0, 1)), x = i * bw + gap / 2, yy = pt + ph - bh;
      var c = typeof o.color === "function" ? o.color(v, i) : (o.color || col.a1);
      var gr = g.createLinearGradient(0, yy, 0, pt + ph);
      gr.addColorStop(0, c); gr.addColorStop(1, alpha(c, .35));
      g.fillStyle = gr;
      var r = Math.min(4, (bw - gap) / 2, bh);
      g.beginPath();
      g.moveTo(x, pt + ph); g.lineTo(x, yy + r); g.quadraticCurveTo(x, yy, x + r, yy);
      g.lineTo(x + bw - gap - r, yy); g.quadraticCurveTo(x + bw - gap, yy, x + bw - gap, yy + r);
      g.lineTo(x + bw - gap, pt + ph); g.closePath(); g.fill();
      if (labels && (i % step === 0)) { g.fillStyle = col.mu; g.textAlign = "center"; g.textBaseline = "alphabetic"; g.fillText(String(labels[i]), x + (bw - gap) / 2, h - 3); }
    }
  };

  /* gauges. v in 0..1.  o:{style:"ring|arc|seg|dial|bar", color, text, sub, lw} */
  C.gauge = function (cv, v, o) {
    o = o || {};
    var f = C.fit(cv), g = f.g, w = f.w, h = f.h, col = NP.colors(), c = o.color || col.a1, st = o.style || "ring";
    v = NP.clamp(v || 0, 0, 1);
    var cx = w / 2, cy = h / 2, r, lw, i;
    g.lineCap = "round"; g.textAlign = "center";
    if (st === "bar") {
      var bh = Math.max(8, Math.min(h * .5, 18)), by = (h - bh) / 2, br = bh / 2;
      g.fillStyle = col.track; g.beginPath(); g.moveTo(br, by); g.arcTo(w, by, w, by + bh, br); g.arcTo(w, by + bh, 0, by + bh, br); g.arcTo(0, by + bh, 0, by, br); g.arcTo(0, by, w, by, br); g.fill();
      if (v > 0.001) {
        var vw = Math.max(bh, (w) * v), gr = g.createLinearGradient(0, 0, vw, 0);
        gr.addColorStop(0, alpha(c, .7)); gr.addColorStop(1, c);
        g.fillStyle = gr; g.beginPath(); g.moveTo(br, by); g.arcTo(vw, by, vw, by + bh, br); g.arcTo(vw, by + bh, 0, by + bh, br); g.arcTo(0, by + bh, 0, by, br); g.arcTo(0, by, vw, by, br); g.fill();
      }
      return;
    }
    if (st === "dial") {
      lw = o.lw || Math.max(7, Math.min(w, h * 1.6) * .07);
      r = Math.min(w / 2, h * .62) - lw;
      cy = h * .66;
    } else if (st === "arc") {
      lw = o.lw || Math.max(7, Math.min(w, h * 1.6) * .08);
      r = Math.min(w / 2, h * .92) - lw;
      cy = h * .88;
    } else {
      lw = o.lw || Math.max(7, Math.min(w, h) * .085);
      r = Math.min(w, h) / 2 - lw;
    }
    var a0 = st === "arc" || st === "dial" ? PI : PI * .75, sw = st === "arc" || st === "dial" ? PI : PI * 1.5;
    if (st === "seg") {
      var N = 28, lit = Math.round(v * N);
      g.lineWidth = lw;
      for (i = 0; i < N; i++) {
        var aa = a0 + sw * (i + .1) / N, ab = a0 + sw * (i + .82) / N;
        g.beginPath(); g.strokeStyle = i < lit ? c : col.track; g.lineCap = "butt"; g.arc(cx, cy, r, aa, ab); g.stroke();
      }
    } else {
      g.lineWidth = lw; g.strokeStyle = col.track; g.beginPath(); g.arc(cx, cy, r, a0, a0 + sw); g.stroke();
      if (v > 0.002) {
        if (!NP.lite) { g.shadowColor = alpha(c, .55); g.shadowBlur = lw * .9; }
        g.strokeStyle = c; g.beginPath(); g.arc(cx, cy, r, a0, a0 + sw * v); g.stroke();
        g.shadowBlur = 0; g.shadowColor = "transparent";
      }
      if (st === "dial") {
        var ang = a0 + sw * v;
        g.strokeStyle = col.tx; g.lineWidth = 2.5;
        g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + Math.cos(ang) * (r - lw), cy + Math.sin(ang) * (r - lw)); g.stroke();
        g.fillStyle = col.tx; g.beginPath(); g.arc(cx, cy, 4, 0, PI * 2); g.fill();
      }
    }
    if (o.text != null) {
      var big = Math.max(11, r * (st === "arc" || st === "dial" ? .46 : .5));
      g.fillStyle = col.tx; g.textBaseline = "middle"; g.font = font(big, 700);
      var ty = st === "dial" ? cy + r * .42 : st === "arc" ? cy - r * .38 : cy - (o.sub ? big * .18 : 0);
      g.fillText(o.text, cx, ty);
      if (o.sub) { g.fillStyle = col.mu; g.font = font(Math.max(9, big * .42), 500); g.fillText(o.sub, cx, ty + big * .78); }
    }
  };

  /* animated gauge: tweens from the last drawn value */
  C.gaugeTo = function (cv, v, o, textFn) {
    var from = cv._gv == null ? v : cv._gv;
    cv._gt = v;
    if (NP.lite || Math.abs(from - v) < .004) { cv._gv = v; o.text = textFn ? textFn(v) : o.text; C.gauge(cv, v, o); return; }
    if (cv._gr) cancelAnimationFrame(cv._gr);
    var t0 = Date.now(), dur = 450;
    (function step() {
      var k = NP.clamp((Date.now() - t0) / dur, 0, 1), e = 1 - Math.pow(1 - k, 3), cur = from + (cv._gt - from) * e;
      cv._gv = cur;
      var oo = {}; for (var kk in o) oo[kk] = o[kk];
      if (textFn) oo.text = textFn(cv._gt);
      C.gauge(cv, cur, oo);
      if (k < 1) cv._gr = requestAnimationFrame(step);
    })();
  };

  C.donut = function (cv, parts, o) {
    o = o || {};
    var f = C.fit(cv), g = f.g, w = f.w, h = f.h, col = NP.colors(), cx = w / 2, cy = h / 2, lw = Math.max(8, Math.min(w, h) * .14), r = Math.min(w, h) / 2 - lw / 2 - 2;
    var tot = 0; parts.forEach(function (p) { tot += p.v; });
    g.lineWidth = lw; g.lineCap = "butt"; g.strokeStyle = col.track; g.beginPath(); g.arc(cx, cy, r, 0, PI * 2); g.stroke();
    if (tot > 0) {
      var a = -PI / 2;
      parts.forEach(function (p) {
        var sw = PI * 2 * p.v / tot; if (sw <= 0) return;
        g.strokeStyle = p.c; g.beginPath(); g.arc(cx, cy, r, a + .02, a + sw - .02); g.stroke(); a += sw;
      });
    }
    if (o.text) { g.fillStyle = col.tx; g.textAlign = "center"; g.textBaseline = "middle"; g.font = font(Math.max(11, r * .4), 700); g.fillText(o.text, cx, cy - (o.sub ? 5 : 0)); if (o.sub) { g.fillStyle = col.mu; g.font = font(10, 500); g.fillText(o.sub, cx, cy + r * .3); } }
  };

  C.spark = function (cv, d, color) { C.line(cv, [{ d: d, c: color || NP.colors().a1 }], { grid: 0, top: 3, bottom: 3, dots: false }); };

  /* 24-cell heat strip */
  C.heat = function (cv, vals, color) {
    var f = C.fit(cv), g = f.g, w = f.w, h = f.h, col = NP.colors(), n = vals.length, mx = Math.max.apply(null, vals.concat([1])), cw = w / n, i;
    for (i = 0; i < n; i++) {
      var k = vals[i] / mx;
      g.fillStyle = alpha(color || col.a1, .08 + .92 * k);
      g.fillRect(i * cw + 1, 2, cw - 2, h - 18);
      if (i % 3 === 0) { g.fillStyle = col.mu; g.font = font(9, 500); g.textAlign = "left"; g.fillText(NP.pad(i), i * cw + 2, h - 4); }
    }
  };

  /* dotted world map. mask: base64 of 180x90 bit grid; marks:[{lat,lon,b}] */
  var _mask = null;
  C.map = function (cv, maskB64, marks, o) {
    o = o || {};
    var f = C.fit(cv), g = f.g, w = f.w, h = f.h, col = NP.colors();
    if (maskB64 && (!_mask || _mask.src !== maskB64)) _mask = { src: maskB64, bin: atob(maskB64) };
    var mw = w, mh = w / 2;
    if (mh > h) { mh = h; mw = h * 2; }
    var ox = (w - mw) / 2, oy = (h - mh) / 2, cw = mw / 180, ch = mh / 90;
    if (_mask) {
      g.fillStyle = col.track;
      var bin = _mask.bin, rr = Math.max(.7, Math.min(cw, ch) * .38), i;
      for (i = 0; i < 16200; i++) {
        if (((bin.charCodeAt(i >> 3) >> (7 - (i & 7))) & 1) === 0) continue;
        var x = i % 180, y = (i / 180) | 0; if (y > 80) continue;
        if (NP.lite) g.fillRect(ox + x * cw, oy + y * ch, cw * .75, ch * .75);
        else { g.beginPath(); g.arc(ox + (x + .5) * cw, oy + (y + .5) * ch, rr, 0, PI * 2); g.fill(); }
      }
    }
    var mx = 1; (marks || []).forEach(function (m) { if (m.b > mx) mx = m.b; });
    (marks || []).forEach(function (m) {
      var x = ox + (m.lon + 180) / 360 * mw, y = oy + (90 - m.lat) / 180 * mh, r = 3 + 8 * Math.sqrt(m.b / mx);
      g.fillStyle = alpha(col.a1, .22); g.beginPath(); g.arc(x, y, r * 1.9, 0, PI * 2); g.fill();
      g.fillStyle = alpha(col.a1, .75); g.beginPath(); g.arc(x, y, r, 0, PI * 2); g.fill();
      g.fillStyle = col.tx; g.beginPath(); g.arc(x, y, 1.8, 0, PI * 2); g.fill();
    });
  };
})();
