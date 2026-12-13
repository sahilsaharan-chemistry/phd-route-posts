"""Short fun-fact reel: WHY ONIONS MAKE YOU CRY, light theme, ~30 s.
Facts (Library of Congress Everyday Mysteries / RSC Education, Magnificent molecules): cutting damages cells,
alliinase is released and acts on sulfur compounds; lachrymatory-factor synthase then makes
syn-propanethial-S-oxide, an airborne sulfur compound; it stimulates the eyes' lachrymal glands to release
tears that wash it away; chilling the onion and a very sharp knife may help.
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from short_runner import main_cli, ease, W  # noqa: E402
from reel_short_ice import label, NAVY, MINT  # noqa: E402

ONION, ONION_D, SKIN = (232, 205, 240), (170, 120, 190), (200, 140, 90)
GAS, TEAR, ENZ = (250, 205, 60), (80, 160, 245), (240, 110, 60)

SCENES = [
    ("chop", "WHY THE TEARS?", "Why does chopping an onion make you cry?"),
    ("cells", "CELLS BREAK OPEN", "Your knife breaks open onion cells, and enzymes spill out."),
    ("gas", "A SULFUR GAS", "They turn sulfur compounds into an irritating gas called propanethial S oxide."),
    ("eye", "TEARS WASH IT", "It floats up into your eyes, and your tear glands flush it away."),
    ("tips", "CHILL IT + SHARP KNIFE", "Tip: chill the onion first and use a really sharp knife. Fewer broken cells, less gas. Follow P H D route!"),
]


def onion(img, cx, cy, r, cut=0.0):
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r, cy - r * 0.9, cx + r, cy + r * 0.9], fill=ONION, outline=NAVY, width=8)
    for k in range(1, 4):
        rr = r * (1 - k * 0.22)
        d.arc([cx - rr, cy - r * 0.9 + (r - rr) * 0.5, cx + rr, cy + r * 0.9 - (r - rr) * 0.2], 200, 340, fill=ONION_D, width=6)
    d.polygon([(cx - 26, cy - r * 0.86), (cx + 26, cy - r * 0.86), (cx, cy - r * 1.25)], fill=SKIN, outline=NAVY)
    if cut > 0:
        n = int(cut)
        for i in range(n):
            x = cx - r * 0.6 + i * r * 0.3
            d.line([(x, cy - r * 0.7), (x, cy + r * 0.8)], fill=ONION_D, width=6)


def knife(img, x, y):
    d = ImageDraw.Draw(img)
    d.polygon([(x - 10, y), (x + 330, y - 40), (x + 330, y + 30), (x - 10, y + 40)], fill=(215, 222, 232), outline=NAVY, width=6)
    d.rounded_rectangle([x + 320, y - 46, x + 520, y + 36], 24, fill=NAVY)


def teardrop(img, x, y, s, a=255):
    d = ImageDraw.Draw(img)
    d.polygon([(x, y - 1.6 * s), (x - s * 0.85, y - 0.2 * s), (x + s * 0.85, y - 0.2 * s)], fill=TEAR + (a,))
    d.ellipse([x - s, y - s, x + s, y + s], fill=TEAR + (a,))


def face(img, cx, cy, t, crying=1.0):
    d = ImageDraw.Draw(img)
    d.ellipse([cx - 210, cy - 210, cx + 210, cy + 210], fill=(255, 224, 189), outline=NAVY, width=8)
    for ex in (-80, 80):
        d.arc([cx + ex - 45, cy - 60, cx + ex + 45, cy + 0], 200, 340, fill=NAVY, width=9)
    d.arc([cx - 70, cy + 70, cx + 70, cy + 140], 200, 340, fill=NAVY, width=9)
    if crying > 0:
        for i, ex in enumerate((-80, 80)):
            u = (t * 0.9 + i * 0.5) % 1.0
            teardrop(img, cx + ex + (-10 if ex < 0 else 10), cy - 10 + u * 200, 20, int(255 * crying * (1 - u * 0.6)))


class Scenes:
    def _chop(self, img, t):
        onion(img, 540, 1000, 300, cut=min(5, 1 + t * 3))
        down = abs(math.sin(t * 7))
        knife(img, 400 + (int(t * 3) % 5) * 60, 650 + 260 * down)
        for i in range(3):
            u = (t * 0.8 + i / 3) % 1.0
            teardrop(img, 230 + i * 300, 520 + u * 120, 22, int(255 * (1 - u)))

    def chop(self, img, t, dur):
        self._chop(img, t)

    def loop(self, img, t):
        self._chop(img, t)

    def cells(self, img, t, dur):
        d = ImageDraw.Draw(img)
        r = 100
        rng = np.random.default_rng(1)
        for row in range(4):
            for col in range(5):
                x = 170 + col * 185 + (row % 2) * 90
                y = 560 + row * 190
                if x > 960:
                    continue
                i = row * 5 + col
                broken = ease((t - 0.5 - i * 0.08) / 0.4)
                d = ImageDraw.Draw(img)
                if broken < 0.5:
                    d.rounded_rectangle([x - 80, y - 80, x + 80, y + 80], 26, fill=ONION, outline=ONION_D, width=6)
                    d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=ENZ)
                else:
                    off = 18 * broken
                    d.line([(x - 80 - off, y - 80), (x - 10, y - 80 - off), (x + 20, y - 60)], fill=ONION_D, width=6)
                    d.line([(x + 80 + off, y + 80), (x + 10, y + 80 + off), (x - 20, y + 60)], fill=ONION_D, width=6)
                    for s in range(4):
                        a = s * math.pi / 2 + i
                        rr = 30 + 60 * broken
                        d.ellipse([x + rr * math.cos(a) - 12, y + rr * math.sin(a) - 12, x + rr * math.cos(a) + 12, y + rr * math.sin(a) + 12], fill=ENZ)
        label(img, "enzymes", 540, 1330, ENZ, 46, ease((t - 1.2) / 0.4), "Inter-ExtraBold.otf")

    def gas(self, img, t, dur):
        onion(img, 540, 1150, 200, cut=5)
        d = ImageDraw.Draw(img)
        for i in range(12):
            u = (t * 0.35 + i / 12) % 1.0
            x = 360 + (i % 6) * 72 + 40 * math.sin(t * 2 + i)
            y = 930 - u * 470
            a = int(255 * math.sin(math.pi * u))
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(lay).ellipse([x - 30, y - 30, x + 30, y + 30], fill=GAS + (a,), outline=NAVY + (a,), width=4)
            img.alpha_composite(lay)
            if i % 3 == 0:
                label(img, "S", x, y - 22, NAVY, 34, a / 255, "Inter-ExtraBold.otf")
        label(img, "propanethial S-oxide", 540, 1360, (190, 140, 0), 46, ease((t - 0.8) / 0.4), "Inter-ExtraBold.otf")

    def eye(self, img, t, dur):
        face(img, 540, 830, t, crying=ease((t - 0.8) / 0.5))
        for i in range(6):
            u = (t * 0.45 + i / 6) % 1.0
            x = 300 + i * 95
            y = 1280 - u * 420
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(lay).ellipse([x - 24, y - 24, x + 24, y + 24], fill=GAS + (int(220 * (1 - u)),))
            img.alpha_composite(lay)

    def tips(self, img, t, dur):
        d = ImageDraw.Draw(img)
        k1, k2 = ease(t / 0.5), ease((t - 0.8) / 0.5)
        # fridge
        x, y = 290, 880
        d.rounded_rectangle([x - 170, y - 300, x + 170, y + 300], 30, fill=(235, 244, 252, int(255 * k1)), outline=NAVY + (int(255 * k1),), width=8)
        d.line([(x - 170, y - 60), (x + 170, y - 60)], fill=NAVY + (int(255 * k1),), width=8)
        onion(img, x, y + 120, 90) if k1 > 0.5 else None
        label(img, "chill it", x, y + 330, (60, 130, 230), 50, k1, "Inter-ExtraBold.otf")
        # sharp knife with sparkle
        knife(img, 520, 760) if k2 > 0.3 else None
        if k2 > 0.3:
            s = 30 + 14 * math.sin(t * 8)
            cx, cy = 780, 720
            d = ImageDraw.Draw(img)
            d.line([(cx - s, cy), (cx + s, cy)], fill=(255, 200, 40), width=8)
            d.line([(cx, cy - s), (cx, cy + s)], fill=(255, 200, 40), width=8)
        label(img, "sharp knife", 720, 880, NAVY, 50, k2, "Inter-ExtraBold.otf")


if __name__ == "__main__":
    main_cli(SCENES, Scenes(), respell={"P H D route": "P H D route", "propanethial S oxide": "pro-pane-THIGH-al ess oxide"})
