# -*- coding: utf-8 -*-
"""
Generates the NabzNet application icon (pulse line on a dark glass tile) with Pillow only.

    python tools/make_icon.py        ->  nabznet/assets/nabznet.ico   (16-256 px, used by the exe + installer)
                                         nabznet/assets/nabznet.png   (512 px, used by the app window / tray)
                                         docs/logo.png                (256 px, README header)
"""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
TEAL, VIOLET = (94, 234, 212), (167, 139, 250)
# the pulse polyline, in unit coordinates
PULSE = [(0.12, 0.55), (0.33, 0.55), (0.41, 0.42), (0.50, 0.72), (0.60, 0.25), (0.68, 0.55), (0.88, 0.55)]


def _lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _hgrad(size, c1, c2):
    """horizontal gradient image"""
    row = Image.new("RGB", (size, 1))
    row.putdata([_lerp(c1, c2, x / (size - 1)) for x in range(size)])
    return row.resize((size, size))


def render(px, stroke):
    """one icon at `px` pixels; `stroke` is the line width as a fraction of the size"""
    S = 1024
    # --- tile -----------------------------------------------------------
    tile = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle((24, 24, S - 24, S - 24), radius=230, fill=255)
    bg = Image.new("RGB", (S, S))
    col = Image.new("RGB", (1, S))
    col.putdata([_lerp((17, 24, 52), (8, 12, 28), y / (S - 1)) for y in range(S)])
    bg = col.resize((S, S))
    # soft colour blobs for the "glass" feel
    glow = Image.new("RGB", (S, S), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-200, -260, 620, 480), fill=(24, 90, 96))
    gd.ellipse((520, 600, 1250, 1300), fill=(70, 48, 140))
    glow = glow.filter(ImageFilter.GaussianBlur(150))
    bg = ImageChops.add(bg, glow)
    tile.paste(bg, (0, 0), mask)
    # glass rim
    rim = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(rim).rounded_rectangle((24, 24, S - 24, S - 24), radius=230, outline=(255, 255, 255, 70), width=10)
    tile = Image.alpha_composite(tile, rim)
    # --- pulse line -----------------------------------------------------
    w = int(S * stroke)
    lm = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(lm)
    pts = [(x * S, y * S) for x, y in PULSE]
    d.line(pts, fill=255, width=w, joint="curve")
    for x, y in pts:                                   # round caps / joints
        d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=255)
    line = _hgrad(S, TEAL, VIOLET).convert("RGBA")
    # glow under the line
    halo = lm.filter(ImageFilter.GaussianBlur(S * 0.03)).point(lambda v: int(v * 0.85))
    halo_img = Image.new("RGBA", (S, S), TEAL + (0,))
    halo_img = Image.composite(_hgrad(S, TEAL, VIOLET).convert("RGBA"), halo_img, halo)
    halo_img.putalpha(halo)
    tile = Image.alpha_composite(tile, halo_img)
    line.putalpha(lm)
    tile = Image.alpha_composite(tile, line)
    return tile.resize((px, px), Image.LANCZOS)


def main():
    assets = ROOT / "nabznet" / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    big = render(512, 0.075)
    big.save(assets / "nabznet.png", optimize=True)
    (ROOT / "docs").mkdir(exist_ok=True)
    big.resize((256, 256), Image.LANCZOS).save(ROOT / "docs" / "logo.png", optimize=True)
    # small sizes get a thicker line so they stay readable
    sizes = {16: 0.14, 24: 0.12, 32: 0.105, 48: 0.09, 64: 0.085, 128: 0.08, 256: 0.075}
    imgs = [render(s, sizes[s]) for s in sorted(sizes)]
    imgs[-1].save(assets / "nabznet.ico", format="ICO", sizes=[(s, s) for s in sorted(sizes)],
                  append_images=imgs[:-1])
    print("written:", assets / "nabznet.ico", assets / "nabznet.png", ROOT / "docs" / "logo.png")


if __name__ == "__main__":
    main()
