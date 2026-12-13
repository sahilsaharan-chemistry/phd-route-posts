"""Short fun-fact reel: HOW HAND WARMERS WORK, light theme, ~30 s.
Facts (HowStuffWorks / The Weather Network): oxygen reacts with iron powder, water and salt in the packet,
oxidising (rusting) the iron and releasing heat; activated charcoal helps disperse the heat evenly;
vermiculite absorbs water; packs usually last about 8-10 hours.
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from short_runner import main_cli, ease, W  # noqa: E402
from reel_short_ice import label, NAVY, MINT, font, INTER  # noqa: E402

IRON, RUST, O2, HEAT = (120, 128, 140), (190, 90, 45), (230, 70, 70), (245, 120, 40)
PACK = (240, 236, 226)

SCENES = [
    ("pack", "HEAT IN A BAG", "Open a hand warmer and it starts heating up. No battery. No flame."),
    ("rust", "IT'S RUSTING", "Inside is iron powder. Oxygen from the air makes it rust, and rusting releases heat."),
    ("recipe", "THE RECIPE", "Water and salt join the reaction, charcoal spreads the heat evenly, and a mineral called vermiculite holds the water."),
    ("hours", "8-10 HOURS", "A typical pack keeps going for about eight to ten hours. Follow P H D route!"),
]


def heat_waves(img, cx, top, t, n=3, h=220, alpha=220):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i in range(n):
        x0 = cx + (i - (n - 1) / 2) * 90
        ph = (t * 1.4 + i * 0.33) % 1.0
        a = int(alpha * math.sin(math.pi * ph))
        y0 = top - ph * 120
        pts = [(x0 + 18 * math.sin(s / 22 + t * 6 + i), y0 - s) for s in range(0, h, 6)]
        d.line(pts, fill=HEAT + (a,), width=12, joint="curve")
    img.alpha_composite(lay)


def packet(img, cx, cy, t, shake=0.0, glow=0.0):
    dx = shake * 22 * math.sin(t * 28)
    ang = shake * 6 * math.sin(t * 22)
    p = Image.new("RGBA", (520, 640), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    col = tuple(int(PACK[c] + (255 * (c == 0) + 200 * (c == 1) + 170 * (c == 2) - PACK[c]) * glow * 0.35) for c in range(3))
    d.rounded_rectangle([20, 20, 500, 620], 40, fill=col, outline=NAVY, width=9)
    for y in (60, 580):  # crimped seals
        for x in range(40, 490, 24):
            d.line([(x, y - 14), (x + 12, y + 14)], fill=(170, 165, 150), width=4)
    f = font(INTER + "Inter-ExtraBold.otf", 64)
    d.text((260, 250), "WARM", font=f, fill=HEAT, anchor="mm")
    f2 = font(INTER + "Inter-Bold.otf", 34)
    d.text((260, 330), "iron · salt · water", font=f2, fill=NAVY, anchor="mm")
    d.text((260, 380), "charcoal · vermiculite", font=f2, fill=NAVY, anchor="mm")
    p = p.rotate(ang, resample=Image.BICUBIC, expand=False)
    img.alpha_composite(p, (int(cx - 260 + dx), int(cy - 320)))


def thermo(img, x, y0, y1, k):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x - 26, y0, x + 26, y1], 26, fill=(255, 255, 255), outline=NAVY, width=7)
    d.ellipse([x - 46, y1 - 40, x + 46, y1 + 52], fill=HEAT, outline=NAVY, width=7)
    top = y1 - (y1 - y0 - 30) * k
    d.rounded_rectangle([x - 12, top, x + 12, y1], 12, fill=HEAT)


class Scenes:
    def _pack(self, img, t):
        k = ease(t / 2.5)
        packet(img, 470, 990, t, shake=max(0.0, 1 - t / 1.2), glow=k)
        heat_waves(img, 470, 650, t, h=140)
        thermo(img, 880, 720, 1250, 0.15 + 0.75 * k)

    def pack(self, img, t, dur):
        self._pack(img, t)

    def loop(self, img, t):
        self._pack(img, t)

    def rust(self, img, t, dur):
        d = ImageDraw.Draw(img)
        rng = np.random.default_rng(4)
        grains = rng.uniform([200, 640], [880, 1180], (26, 2))
        for i, (gx, gy) in enumerate(grains):
            k = ease((t - 0.8 - i * 0.07) / 0.6)
            col = tuple(int(IRON[c] + (RUST[c] - IRON[c]) * k) for c in range(3))
            r = 34 + 6 * math.sin(i)
            d.ellipse([gx - r, gy - r, gx + r, gy + r], fill=col, outline=NAVY, width=4)
            if k > 0.2 and k < 1:
                lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
                ImageDraw.Draw(lay).ellipse([gx - r - 26, gy - r - 26, gx + r + 26, gy + r + 26], fill=HEAT + (int(120 * math.sin(math.pi * k)),))
                img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10)))
                d = ImageDraw.Draw(img)
        # O2 molecules drifting in from the top
        for i in range(7):
            u = (t * 0.45 + i / 7) % 1.0
            x = 200 + i * 110 + 30 * math.sin(t * 2 + i)
            y = 470 + u * 560
            for dx in (-20, 20):
                d.ellipse([x + dx - 22, y - 22, x + dx + 22, y + 22], fill=O2, outline=NAVY, width=3)
        label(img, "iron  +  oxygen  →  rust  +  HEAT", 540, 1250, NAVY, 48, ease((t - 0.4) / 0.4))

    def recipe(self, img, t, dur):
        items = [("Iron powder", "rusts = heat", IRON), ("Water + salt", "join the reaction", (90, 160, 235)),
                 ("Charcoal", "spreads heat evenly", (60, 60, 70)), ("Vermiculite", "holds the water", (200, 170, 110))]
        for i, (name, what, col) in enumerate(items):
            k = ease((t - i * 0.55) / 0.4)
            if k <= 0:
                continue
            y = 520 + i * 190
            x = 120 + (1 - k) * -200
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ld = ImageDraw.Draw(lay)
            ld.rounded_rectangle([x, y, x + 840, y + 150], 30, fill=(255, 255, 255, int(240 * k)), outline=NAVY + (int(255 * k),), width=5)
            ld.ellipse([x + 30, y + 30, x + 120, y + 120], fill=col + (int(255 * k),), outline=NAVY + (int(255 * k),), width=4)
            img.alpha_composite(lay)
            d = ImageDraw.Draw(img)
            d.text((x + 150, y + 24), name, font=font(INTER + "Inter-ExtraBold.otf", 50), fill=NAVY + (int(255 * k),))
            d.text((x + 150, y + 88), what, font=font(INTER + "Inter-Medium.otf", 38), fill=(70, 85, 120, int(255 * k)))

    def hours(self, img, t, dur):
        d = ImageDraw.Draw(img)
        cx, cy, r = 420, 920, 250
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=NAVY, width=10)
        k = ease(t / 2.4)
        # orange sweep = time elapsed (up to ~10 of 12 hours)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).pieslice([cx - r + 20, cy - r + 20, cx + r - 20, cy + r - 20], -90, -90 + 300 * k, fill=HEAT + (110,))
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img)
        for h in range(12):
            a = math.radians(h * 30 - 90)
            d.line([(cx + (r - 40) * math.cos(a), cy + (r - 40) * math.sin(a)), (cx + (r - 12) * math.cos(a), cy + (r - 12) * math.sin(a))], fill=NAVY, width=8)
        a = math.radians(-90 + 300 * k)
        d.line([(cx, cy), (cx + (r - 70) * math.cos(a), cy + (r - 70) * math.sin(a))], fill=NAVY, width=14)
        d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=NAVY)
        heat_waves(img, cx, cy - r - 20, t, n=3, h=100, alpha=180)
        label(img, "about 8-10 hours", cx, cy + r + 40, HEAT, 56, ease((t - 0.8) / 0.4), "Inter-ExtraBold.otf")


if __name__ == "__main__":
    main_cli(SCENES, Scenes(), respell={"P H D route": "P H D route", "vermiculite": "ver-MICK-you-light"})
