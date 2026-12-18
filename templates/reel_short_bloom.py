"""Short fun-fact reel: WHY OLD CHOCOLATE TURNS WHITE (chocolate bloom), light theme, ~27 s.
Facts (standard food science): fat bloom = cocoa butter migrates to the surface and recrystallises after temperature
swings / poor tempering (greyish-white film); sugar bloom = moisture (e.g. condensation after the fridge) dissolves
surface sugar that recrystallises as a dry, gritty white layer. Bloomed chocolate is safe to eat; only look/texture change.
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from short_runner import main_cli, ease, W  # noqa: E402
from reel_short_ice import label, NAVY  # noqa: E402

CHOC, CHOC_D, CHOC_L = (110, 62, 38), (78, 42, 26), (140, 85, 55)
BLOOM = (236, 228, 218)
FAT = (250, 215, 120)
WATER = (90, 160, 240)

SCENES = [
    ("bar", "WHY IS IT WHITE?", "Your Christmas chocolate turned white? It's usually not mould."),
    ("fat", "1. FAT BLOOM", "Warm, then cool, then warm again: cocoa butter creeps to the surface and crystallises."),
    ("sugar", "2. SUGAR BLOOM", "Or moisture, like fridge condensation, dissolves surface sugar, which dries as white crystals."),
    ("safe", "STILL SAFE TO EAT", "It's safe to eat. Only the look and texture change. Follow P H D route!"),
]


def bar(img, cx, cy, w, h, bloom=0.0, seed=4, kind="fat"):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([cx - w / 2 + 10, cy - h / 2 + 14, cx + w / 2 + 10, cy + h / 2 + 14], 26, fill=NAVY + (50,))
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 26, fill=CHOC_D + (255,), outline=NAVY + (255,), width=6)
    nx, ny = 4, 3
    pw, ph = (w - 60) / nx, (h - 60) / ny
    for i in range(nx):
        for j in range(ny):
            x0, y0 = cx - w / 2 + 30 + i * pw, cy - h / 2 + 30 + j * ph
            d.rounded_rectangle([x0 + 8, y0 + 8, x0 + pw - 8, y0 + ph - 8], 14, fill=CHOC + (255,))
            d.line([(x0 + 20, y0 + 18), (x0 + pw - 30, y0 + 18)], fill=CHOC_L + (255,), width=6)
    if bloom > 0:
        rng = np.random.default_rng(seed)
        n = int(500 * bloom)
        pts = rng.uniform([cx - w / 2 + 20, cy - h / 2 + 20], [cx + w / 2 - 20, cy + h / 2 - 20], (500, 2))[:n]
        for x, y in pts:
            r = rng.uniform(3, 9) if kind == "fat" else rng.uniform(4, 7)
            if kind == "sugar":
                d.rectangle([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 235))
            else:
                d.ellipse([x - r * 2, y - r, x + r * 2, y + r], fill=BLOOM + (170,))
    img.alpha_composite(lay)


def thermo(img, x, y, level):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x - 26, y - 230, x + 26, y + 40], 26, fill=(255, 255, 255), outline=NAVY, width=6)
    d.ellipse([x - 48, y + 10, x + 48, y + 106], fill=(230, 70, 60), outline=NAVY, width=6)
    top = y + 20 - 230 * level
    d.rectangle([x - 12, top, x + 12, y + 30], fill=(230, 70, 60))


class Scenes:
    def _bar(self, img, t):
        bar(img, 540, 900, 760, 520, bloom=0.25 + 0.75 * ease(t / 2.2))

    def bar(self, img, t, dur):
        self._bar(img, t + 0.6)
        label(img, "bloom", 540, 1200, (120, 110, 100), 56, ease((t - 0.8) / 0.4), "Inter-ExtraBold.otf")

    def loop(self, img, t):
        self._bar(img, t + 0.6)

    def fat(self, img, t, dur):
        bar(img, 600, 980, 640, 440, bloom=ease((t - 1.0) / max(1.0, dur - 1.5)), seed=5)
        lvl = 0.5 + 0.38 * math.sin(t * 3.2)
        thermo(img, 160, 860, lvl)
        d = ImageDraw.Draw(img)
        rng = np.random.default_rng(9)
        for i in range(14):  # cocoa butter droplets rising to the top
            x = 330 + rng.uniform(0, 560)
            ph = (t * 0.6 + i / 14) % 1.0
            y = 1180 - ph * 430
            d.ellipse([x - 14, y - 10, x + 14, y + 10], fill=FAT, outline=(180, 140, 40), width=3)
        label(img, "cocoa butter rises", 600, 640, (170, 120, 20), 46, ease((t - 0.4) / 0.4))

    def sugar(self, img, t, dur):
        bar(img, 540, 1010, 700, 440, bloom=ease((t - 1.6) / max(1.0, dur - 2.0)), seed=6, kind="sugar")
        d = ImageDraw.Draw(img)
        for i in range(7):  # condensation drops fall and spread
            x = 260 + i * 92
            ph = (t * 0.9 + i * 0.37) % 1.0
            y = 520 + ph * 260
            s = 1 - max(0.0, ph - 0.85) / 0.15
            d.polygon([(x, y - 30 * s), (x - 18 * s, y + 6 * s), (x + 18 * s, y + 6 * s)], fill=WATER)
            d.ellipse([x - 18 * s, y - 12 * s, x + 18 * s, y + 24 * s], fill=WATER)
        label(img, "moisture + sugar", 540, 1260, WATER, 46, ease((t - 0.4) / 0.4))

    def safe(self, img, t, dur):
        bar(img, 540, 880, 700, 480, bloom=1.0, seed=4)
        k = ease(t / 0.5)
        d = ImageDraw.Draw(img)
        r = 120 * k
        cx, cy = 820, 1100
        if r > 2:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(20, 150, 100), outline=NAVY, width=6)
            d.line([(cx - r * 0.45, cy), (cx - r * 0.1, cy + r * 0.38), (cx + r * 0.5, cy - r * 0.35)], fill=(255, 255, 255), width=max(3, int(r * 0.2)), joint="curve")


if __name__ == "__main__":
    main_cli(SCENES, Scenes(), respell={"P H D route": "P H D route"})
