"""Short fun-fact reel: WHY IS SNOW WHITE IF ICE IS CLEAR? light theme, ~28 s.
Facts: snow = many ice crystals + air gaps; light is scattered many times at crystal faces, all visible colours
about equally -> white. Water/ice absorb red light slightly more than blue; only visible over long paths
(thick, bubble-free glacier ice) -> blue. (Braun & Smirnov, J. Chem. Educ. 1993)
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from short_runner import main_cli, ease, W  # noqa: E402
from reel_short_ice import label, NAVY  # noqa: E402

ICEC = (200, 232, 252)
RAINBOW = [(230, 50, 60), (245, 140, 30), (250, 210, 30), (60, 180, 80), (40, 140, 230), (90, 70, 200), (160, 80, 200)]

SCENES = [
    ("cube", "ICE IS CLEAR. SNOW?", "A block of ice is see-through. So why is snow white?"),
    ("scatter", "LIGHT BOUNCES AROUND", "Snow is millions of tiny crystals and air gaps. Light bounces off every face."),
    ("mix", "ALL COLOURS = WHITE", "Every colour gets scattered about equally, so it all comes back to you as white."),
    ("glacier", "THICK ICE LOOKS BLUE", "In thick glacier ice, red light gets absorbed along the way, and blue is left. Follow P H D route!"),
]


def hexagon(d, cx, cy, r, ang, fill, outline, width=4):
    pts = [(cx + r * math.cos(ang + k * math.pi / 3), cy + r * math.sin(ang + k * math.pi / 3)) for k in range(6)]
    d.polygon(pts, fill=fill, outline=outline, width=width)


def ice_block(img, cx, cy, s, a=1.0):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([cx - s, cy - s, cx + s, cy + s], 40, fill=ICEC + (int(150 * a),), outline=(70, 130, 190, int(255 * a)), width=8)
    d.line([(cx - s + 50, cy - s + 60), (cx - s + 50, cy + s - 140)], fill=(255, 255, 255, int(230 * a)), width=14)
    d.line([(cx - s + 90, cy - s + 50), (cx + s - 120, cy - s + 50)], fill=(255, 255, 255, int(200 * a)), width=10)
    img.alpha_composite(lay)


def snow_pile(img, cx, base, w, h, t):
    d = ImageDraw.Draw(img)
    d.ellipse([cx - w, base - h, cx + w, base + h], fill=(255, 255, 255), outline=NAVY, width=6)
    rng = np.random.default_rng(3)
    for _ in range(40):
        x, y = rng.uniform(-w * 0.8, w * 0.8), rng.uniform(-h * 0.85, -h * 0.1)
        if (x / w) ** 2 + (y / h) ** 2 < 0.8:
            sp = 0.5 + 0.5 * math.sin(t * 5 + x)
            d.ellipse([cx + x - 5, base + y - 5, cx + x + 5, base + y + 5], fill=(170, 210, 245, int(255 * sp)))


def falling_snow(img, t, n=26, seed=1):
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    xs, sp, ph, r = rng.uniform(40, W - 40, n), rng.uniform(120, 260, n), rng.uniform(0, 1000, n), rng.uniform(16, 30, n)
    for i in range(n):
        y = 430 + (ph[i] + sp[i] * t) % 980
        x = xs[i] + 25 * math.sin(t * 2 + i)
        hexagon(d, x, y, r[i], t + i, (255, 255, 255), (90, 140, 200), 4)


class Scenes:
    def _cube(self, img, t):
        ice_block(img, 300, 900, 190)
        snow_pile(img, 790, 1030, 230, 150, t)
        falling_snow(img, t)
        label(img, "ice: clear", 300, 1140, (70, 130, 190), 50, 1.0, "Inter-ExtraBold.otf")
        label(img, "snow: white", 790, 1210, NAVY, 50, 1.0, "Inter-ExtraBold.otf")

    def cube(self, img, t, dur):
        self._cube(img, t + 0.8)

    def loop(self, img, t):
        self._cube(img, t + 0.8)

    def scatter(self, img, t, dur):
        d = ImageDraw.Draw(img)
        rng = np.random.default_rng(7)
        pts = rng.uniform([160, 560], [920, 1300], (34, 2))
        for i, (x, y) in enumerate(pts):
            hexagon(d, x, y, 42, i * 0.7 + 0.2 * math.sin(t + i), ICEC + (255,), (70, 130, 190), 4)
        # zig-zag light ray, drawn progressively
        path = [(60, 470)] + [tuple(pts[k]) for k in (3, 11, 5, 20, 8, 27, 14, 30)] + [(1020, 520)]
        k = ease(t / max(1.0, dur - 1.0)) * (len(path) - 1)
        seg = int(k)
        pp = path[:seg + 1]
        if seg < len(path) - 1:
            f = k - seg
            a, b = path[seg], path[seg + 1]
            pp.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
        if len(pp) > 1:
            d.line(pp, fill=(255, 200, 30), width=12, joint="curve")
            x, y = pp[-1]
            d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=(255, 220, 60), outline=NAVY, width=4)

    def mix(self, img, t, dur):
        d = ImageDraw.Draw(img)
        snow_pile(img, 540, 1180, 330, 170, t)
        k = ease(t / 1.2)
        for i, c in enumerate(RAINBOW):  # colours come in
            x0, y0 = 80 + i * 26, 470 + i * 20
            x1, y1 = 400 + i * 20, 1040
            d.line([(x0, y0), (x0 + (x1 - x0) * k, y0 + (y1 - y0) * k)], fill=c, width=10)
        k2 = ease((t - 1.3) / 1.0)
        if k2 > 0:  # all colours scattered back out equally
            for i, c in enumerate(RAINBOW):
                for j in range(3):
                    ang = math.radians(-150 + j * 55 + i * 6)
                    r = 380 * k2
                    d.line([(620, 1010), (620 + r * math.cos(ang), 1010 + r * math.sin(ang))], fill=c, width=6)
            label(img, "= white", 850, 520, NAVY, 76, k2, "Inter-ExtraBold.otf")

    def glacier(self, img, t, dur):
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        x0, x1, y0, y1 = 150, 690, 460, 1300
        for i in range(60):  # deeper = bluer
            u = i / 59
            c = (int(215 - 175 * u), int(240 - 130 * u), int(255 - 20 * u))
            yy = y0 + (y1 - y0) * u
            d.rectangle([x0, yy, x1, yy + (y1 - y0) / 59 + 1], fill=c + (255,))
        d.rectangle([x0, y0, x1, y1], outline=NAVY + (255,), width=6)
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img)
        k = ease(t / 2.0)
        for j, c in enumerate([(230, 50, 60), (60, 180, 80), (40, 120, 235)]):
            x = 260 + j * 160
            depth = (y1 - y0 - 40) * k
            fade = [0.05, 0.6, 1.0][j]
            for s in range(30):
                u = s / 29
                if u * (y1 - y0 - 40) > depth:
                    break
                alpha = max(0.0, 1 - u * (1 - fade))
                yy = y0 + 20 + u * (y1 - y0 - 40)
                d.ellipse([x - 13, yy - 13, x + 13, yy + 13], fill=c + (int(255 * alpha),))
        label(img, "red fades first", 420, 1325, (200, 40, 50), 40, ease((t - 2.0) / 0.4))


if __name__ == "__main__":
    main_cli(SCENES, Scenes(), respell={"P H D route": "P H D route"})
