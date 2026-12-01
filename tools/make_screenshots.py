# -*- coding: utf-8 -*-
"""
Generates every screenshot used in README / docs from the demo harness (no Windows needed).

    pip install pyqt6 psutil playwright && playwright install chromium
    python tools/make_screenshots.py all          # desktop + web
    python tools/make_screenshots.py desktop      # only the Qt UI
    python tools/make_screenshots.py web          # only the web dashboard
"""
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "screenshots"
TOKEN, PORT = "demo-token-1234", 18911


def pump(app, secs):
    t0 = time.time()
    while time.time() - t0 < secs:
        app.processEvents()
        time.sleep(0.03)


def wallpaper(w, h, style):
    from PyQt6.QtCore import QPointF, Qt
    from PyQt6.QtGui import QColor, QImage, QLinearGradient, QPainter, QRadialGradient
    from nabznet import theme
    img = QImage(w, h, QImage.Format.Format_ARGB32)
    p = QPainter(img)
    g = QLinearGradient(0, 0, w, h)
    g.setColorAt(0, QColor(theme.BG1))
    g.setColorAt(1, QColor(theme.BG2))
    p.fillRect(0, 0, w, h, g)
    p.setPen(Qt.PenStyle.NoPen)
    for x, y, r, c, a in theme.BLOBS:
        rg = QRadialGradient(QPointF(x * w, y * h), r * max(w, h))
        c1 = QColor(c)
        c1.setAlpha(min(255, a * 2))
        c2 = QColor(c)
        c2.setAlpha(0)
        rg.setColorAt(0, c1)
        rg.setColorAt(1, c2)
        p.setBrush(rg)
        p.drawRect(0, 0, w, h)
    p.end()
    return img


def compose(widget_pm, name, pad=40, extra=None, style="aurora"):
    from PyQt6.QtGui import QPainter
    w, h = widget_pm.width() + pad * 2, widget_pm.height() + pad * 2
    img = wallpaper(w, h, style)
    p = QPainter(img)
    p.drawPixmap(pad, pad, widget_pm)
    p.end()
    OUT.mkdir(parents=True, exist_ok=True)
    img.save(str(OUT / name))
    print("saved", name)


def desktop(lang, style, mode, full=True):
    sys.path.insert(0, str(ROOT / "tools"))
    import demo_harness as H
    app, ctrl = H.build_controller(lang, style, mode)
    from nabznet.ui.pill import PILL_SHAPES
    tag = f"{lang}-{style}-{mode}"
    pump(app, 9)                                  # let the live graphs fill
    ctrl.engine.cfg["pinned"] = True
    ctrl.panel.popup_at(ctrl.pill, animate=False)
    pump(app, 0.5)
    names = ["overview", "apps", "connections", "history", "tools", "rules", "settings"]
    pills_only = bool(os.environ.get("NN_PILLS_ONLY"))     # sharp (2x) pill / widget shots: QT_SCALE_FACTOR=2 NN_PILLS_ONLY=1
    for i, n in enumerate([] if pills_only else (names if full else names[:1])):
        ctrl.panel.set_tab(i)
        pump(app, 1.6)
        compose(ctrl.panel.grab(), f"ui-{tag}-{n}.png", style=style)
    if full:
        ctrl.panel.hide()
        pump(app, 0.3)
        shapes = list(PILL_SHAPES)
        from PyQt6.QtGui import QPainter
        pms = []
        for sh in shapes:
            ctrl.engine.cfg["pill_style"] = sh
            ctrl.pill.update()
            pump(app, 1.2)
            pms.append((sh, ctrl.pill.grab()))
        W = max(pm.width() for _, pm in pms) + 60
        H_ = sum(pm.height() + 18 for _, pm in pms) + 40
        img = wallpaper(W, H_, style)
        p = QPainter(img)
        y = 22
        for sh, pm in pms:
            p.drawPixmap((W - pm.width()) // 2, y, pm)
            y += pm.height() + 18
        p.end()
        OUT.mkdir(parents=True, exist_ok=True)
        img.save(str(OUT / f"pill-shapes-{tag}.png"))
        print("saved pill-shapes", [s for s, _ in pms])
        ctrl.engine.cfg["pill_style"] = "capsule"
        pump(app, 0.5)
        compose(ctrl.pill.grab(), f"pill-{tag}.png", pad=30, style=style)
        try:
            ctrl.show_big(True)
            pump(app, 4)
            if ctrl.big is not None:
                compose(ctrl.big.grab(), f"big-widget-{tag}.png", style=style)
        except Exception as ex:                    # noqa: BLE001
            print("big widget failed:", ex)
    ctrl.engine.running = False
    os._exit(0)


def web():
    from playwright.sync_api import sync_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [("en", "aurora"), ("fa", "aurora")]
    for lang, style in jobs:
        srv = subprocess.Popen([sys.executable, str(ROOT / "tools" / "demo_harness.py"), "serve", "--lang", lang,
                                "--style", style, "--port", str(PORT), "--token", TOKEN],
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                               env={**os.environ, "QT_QPA_PLATFORM": "offscreen"})
        for line in srv.stdout:
            if "READY" in line:
                break
        time.sleep(10)
        base = f"http://127.0.0.1:{PORT}/?t={TOKEN}"
        try:
            with sync_playwright() as pw:
                b = pw.chromium.launch()
                # desktop browser
                pg = b.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
                pg.goto(base)
                pg.wait_for_timeout(3500)
                for page in ["wall", "monitor", "apps", "conns", "map", "history", "tools", "rules", "radio", "events", "settings"]:
                    pg.evaluate(f"NP.go('{page}')")
                    pg.wait_for_timeout(2500 if page in ("map", "monitor", "history") else 1500)
                    pg.screenshot(path=str(OUT / f"web-{lang}-{page}.png"))
                    print("saved", f"web-{lang}-{page}.png")
                pg.close()
                # phone
                ph = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True)
                ph.goto(base)
                ph.wait_for_timeout(3500)
                for page in ["monitor", "apps"]:
                    ph.evaluate(f"NP.go('{page}')")
                    ph.wait_for_timeout(1800)
                    ph.screenshot(path=str(OUT / f"web-{lang}-phone-{page}.png"))
                ph.close()
                # kiosk/display mode on a tablet
                tb = b.new_page(viewport={"width": 1024, "height": 768})
                for preset in ["cockpit", "neon", "terminal", "paper", "sunset", "ocean", "mono", "rgb", "lcd", "aurora"]:
                    if lang != "en":
                        break
                    tb.goto(base + f"&display=1&preset={preset}")
                    tb.wait_for_timeout(3500)
                    tb.screenshot(path=str(OUT / f"web-display-{preset}.png"))
                    print("saved", f"web-display-{preset}.png")
                b.close()
        finally:
            srv.terminate()
            time.sleep(1)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd == "web":
        web()
    elif cmd == "desktop-one":
        desktop(sys.argv[2], sys.argv[3], sys.argv[4], full=(len(sys.argv) < 6))
    else:
        if cmd in ("all", "desktop"):
            for lang, style, mode, full in [("fa", "aurora", "dark", True), ("en", "aurora", "dark", True),
                                            ("en", "neon", "dark", False), ("fa", "sunset", "dark", False),
                                            ("en", "ocean", "dark", False), ("en", "frosted", "light", False)]:
                args = [sys.executable, __file__, "desktop-one", lang, style, mode] + ([] if full else ["brief"])
                subprocess.run(args, env={**os.environ, "QT_QPA_PLATFORM": "offscreen"}, timeout=400)
        if cmd in ("all", "web"):
            web()
