"""Short fun-fact reel: WHY SNOWFLAKES HAVE SIX ARMS, light theme, ~28 s.
Facts (Univ. at Buffalo / UK Met Office): in ice, water molecules arrange in a lattice of hexagonal rings;
limbs sprout from the crystal's hexagonal base; temperature and humidity along the fall shape each design.
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from short_runner import main_cli, ease, W  # noqa: E402
from reel_short_ice import label, NAVY, MINT  # noqa: E402

ICE = (70, 150, 230)
ICE_L = (205, 232, 255)
O_COL, H_COL = (230, 70, 70), (205, 214, 230)

SCENES = [
    ("fall", "ALWAYS 6 ARMS. WHY?", "Look closely at any snowflake. It has six arms. Why always six?"),
    ("hexes", "HEXAGONS INSIDE", "In ice, water molecules lock together in a lattice of hexagonal rings."),
    ("grow", "ARMS SPROUT", "As the tiny crystal falls and grows, arms sprout from the corners of that hexagon."),
    ("unique", "EVERY PATH DIFFERS", "Temperature and humidity change along each flake's fall, so flakes grow into different designs. Follow P H D route!"),
]


def flake(img, cx, cy, R, rot=0.0, grow=1.0, seed=0, col=ICE, width=None, alpha=255):
    """Six-fold dendrite: main arms + side branches, drawn with 6-fold symmetry."""
    rng = np.random.default_rng(seed)
    branches = [(rng.uniform(0.25, 0.75), rng.uniform(0.18, 0.45), rng.uniform(40, 65)) for _ in range(3)]
    width = width or max(4, int(R / 22))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    c = col + (alpha,)
    L = R * grow
    for k in range(6):
        a = rot + k * math.pi / 3
        ex, ey = cx + L * math.cos(a), cy + L * math.sin(a)
        d.line([(cx, cy), (ex, ey)], fill=c, width=width)
        for pos, ln, ang in branches:
            if grow < pos:
                continue
            bl = R * ln * min(1.0, (grow - pos) / 0.3)
            px, py = cx + R * pos * math.cos(a), cy + R * pos * math.sin(a)
            for s in (1, -1):
                b = a + s * math.radians(ang)
                d.line([(px, py), (px + bl * math.cos(b), py + bl * math.sin(b))], fill=c, width=max(3, width - 2))
        d.ellipse([ex - width, ey - width, ex + width, ey + width], fill=c)
    hx = [(cx + R * 0.16 * math.cos(rot + k * math.pi / 3), cy + R * 0.16 * math.sin(rot + k * math.pi / 3)) for k in range(6)]
    d.polygon(hx, fill=ICE_L + (alpha,), outline=c, width=max(3, width - 1))
    img.alpha_composite(lay)


def mini_flakes(img, t, n=14, seed=5):
    rng = np.random.default_rng(seed)
    for i in range(n):
        x0, sp, r, ph = rng.uniform(60, W - 60), rng.uniform(90, 170), rng.uniform(22, 48), rng.uniform(0, 1)
        y = 380 + ((ph * 1100 + t * sp) % 1100)
        x = x0 + 30 * math.sin(t * 1.3 + i)
        flake(img, x, y, r, rot=t * 0.8 + i, grow=1.0, seed=i, col=(150, 195, 240), width=4, alpha=200)


class Scenes:
    def _fall(self, img, t):
        mini_flakes(img, t)
        # glow disc behind the hero flake
        flake(img, 540, 900 + 18 * math.sin(t * 2), 300, rot=0.35 * t, grow=1.0, seed=11)
        # count the arms 1..6 as they light up
        for k in range(6):
            kk = ease((t - 0.3 - k * 0.22) / 0.2)
            if kk <= 0:
                continue
            a = 0.35 * t + k * math.pi / 3
            x, y = 540 + 360 * math.cos(a), 900 + 18 * math.sin(t * 2) + 360 * math.sin(a)
            d = ImageDraw.Draw(img)
            d.ellipse([x - 36, y - 36, x + 36, y + 36], fill=MINT + (int(255 * kk),))
            label(img, str(k + 1), x, y - 28, (255, 255, 255), 44, kk, "Inter-ExtraBold.otf")

    def fall(self, img, t, dur):
        self._fall(img, t)

    def loop(self, img, t):
        self._fall(img, t)

    def hexes(self, img, t, dur):
        # honeycomb of O atoms with H bridges, rings appearing one by one
        d = ImageDraw.Draw(img)
        r = 110
        centers = []
        for row in range(-2, 3):
            for col in range(-2, 3):
                x = 540 + col * r * 1.5
                y = 900 + row * r * math.sqrt(3) + (col % 2) * r * math.sqrt(3) / 2
                if abs(x - 540) < 430 and abs(y - 900) < 360:
                    centers.append((math.hypot(x - 540, y - 900), x, y))
        centers.sort()
        drawn = set()
        for i, (_, x, y) in enumerate(centers):
            k = ease((t - i * 0.18) / 0.35)
            if k <= 0:
                continue
            pts = [(x + r * math.cos(j * math.pi / 3), y + r * math.sin(j * math.pi / 3)) for j in range(6)]
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(lay).polygon(pts, fill=ICE_L + (int(150 * k),))
            img.alpha_composite(lay)
            d = ImageDraw.Draw(img)
            for j in range(6):
                p, q = pts[j], pts[(j + 1) % 6]
                d.line([p, q], fill=(120, 160, 210, int(255 * k)), width=6)
                mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
                d.ellipse([mx - 11, my - 11, mx + 11, my + 11], fill=H_COL + (int(255 * k),), outline=(60, 75, 110, 160), width=2)
            for p in pts:
                key = (round(p[0]), round(p[1]))
                if key in drawn and k < 1:
                    continue
                drawn.add(key)
                d.ellipse([p[0] - 22, p[1] - 22, p[0] + 22, p[1] + 22], fill=O_COL + (int(255 * k),), outline=(60, 75, 110, 200), width=3)
        label(img, "O = oxygen   H = hydrogen", 540, 1400, (90, 100, 130), 40, ease((t - 1.0) / 0.5))

    def grow(self, img, t, dur):
        g = ease(t / (dur * 0.75))
        cx, cy = 540, 900
        # hexagonal plate first, then arms grow out of its corners
        plate = 120
        pts = [(cx + plate * math.cos(k * math.pi / 3 + math.pi / 6), cy + plate * math.sin(k * math.pi / 3 + math.pi / 6)) for k in range(6)]
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).polygon(pts, fill=ICE_L + (230,), outline=ICE + (255,), width=8)
        img.alpha_composite(lay)
        flake(img, cx, cy, 400, rot=math.pi / 6, grow=0.3 + 0.7 * g, seed=11)
        for k, p in enumerate(pts):
            pk = 0.5 + 0.5 * math.sin(t * 5 + k)
            d = ImageDraw.Draw(img)
            d.ellipse([p[0] - 14, p[1] - 14, p[0] + 14, p[1] + 14], fill=MINT + (int(150 + 100 * pk),))

    def unique(self, img, t, dur):
        specs = [(280, 600, 3), (800, 600, 21), (280, 1010, 8), (800, 1010, 40)]
        for i, (x, y, sd) in enumerate(specs):
            k = ease((t - i * 0.3) / 0.5)
            if k <= 0:
                continue
            flake(img, x, y, 170 * k, rot=0.3 * t + i, grow=1.0, seed=sd)
        label(img, "temperature + humidity", 540, 782, MINT, 44, ease((t - 1.4) / 0.4))


if __name__ == "__main__":
    main_cli(SCENES, Scenes(), respell={"P H D route": "P H D route"})
