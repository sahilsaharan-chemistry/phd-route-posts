"""Short fun-fact reel (Christmas Day): WHAT ACTUALLY BURNS IN A CANDLE? light theme, ~30 s.
Facts (Faraday, The Chemical History of a Candle; RSC Education "The chemistry of candles"): the flame burns wax
VAPOUR, not liquid or solid wax; melted wax rises up the wick by capillary action and is vaporised by the heat;
the yellow glow is tiny hot soot (carbon) particles glowing; the white smoke after blowing out is wax vapour and a
lit match in that trail relights the wick. Faraday first gave candle Christmas Lectures at the Royal Institution in 1848.
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from short_runner import main_cli, ease, W  # noqa: E402
from reel_short_ice import label, NAVY, font, ANTON  # noqa: E402

WAX, WAX_D = (250, 240, 222), (215, 196, 165)
SCENES = [
    ("flame", "WHAT ACTUALLY BURNS?", "Your candle isn't burning solid wax. It burns wax vapour."),
    ("wick", "THE WICK IS A PUMP", "Melted wax climbs the wick, and the heat turns it into vapour."),
    ("glow", "WHY IT GLOWS YELLOW", "That yellow glow? Tiny bits of hot soot, glowing."),
    ("relight", "THE SMOKE TRICK", "Blow it out, then hold a match in the smoke. The flame jumps back down."),
    ("faraday", "A CHRISTMAS LECTURE", "Michael Faraday explained it all in a Christmas lecture in 1848. Follow P H D route!"),
]


def flame(img, cx, base, h, t, glow=1.0, seed=0):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse([cx - h * 0.9, base - h * 1.5, cx + h * 0.9, base + h * 0.2], fill=(255, 200, 80, int(90 * glow)))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(img)
    for sc, col in [(1.0, (255, 170, 40)), (0.72, (255, 215, 80)), (0.42, (255, 250, 220))]:
        hh = h * sc * (1 + 0.07 * math.sin(t * 11 + seed))
        ww = h * 0.3 * sc
        sway = 8 * math.sin(t * 7 + seed)
        pts = []
        for i in range(31):
            a = 2 * math.pi * i / 30
            x = math.sin(a) * ww * (1 - 0.0)
            y = -math.cos(a)
            # teardrop: stretch top
            yy = (y * 0.5 + 0.5)
            px = cx + x * (1 - yy) ** 0.6 + sway * yy
            py = base - hh * yy * 1.0 - ww * 0.35
            pts.append((px, py))
        d.polygon(pts, fill=col)
    d.ellipse([cx - h * 0.12, base - h * 0.28, cx + h * 0.12, base - h * 0.02], fill=(90, 140, 255))


def candle(img, cx, top, w=170, h=520, wick_h=40):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([cx - w / 2, top, cx + w / 2, top + h], 20, fill=WAX, outline=NAVY, width=6)
    d.ellipse([cx - w / 2 + 6, top - 18, cx + w / 2 - 6, top + 22], fill=WAX_D, outline=NAVY, width=4)
    d.line([(cx, top), (cx, top - wick_h)], fill=NAVY, width=9)
    # holly
    d.ellipse([cx - 40, top + 300, cx - 10, top + 330], fill=(210, 40, 50))
    d.ellipse([cx - 5, top + 300, cx + 25, top + 330], fill=(210, 40, 50))
    d.polygon([(cx - 90, top + 300), (cx - 40, top + 270), (cx - 30, top + 310)], fill=(30, 130, 70))
    d.polygon([(cx + 80, top + 300), (cx + 30, top + 270), (cx + 20, top + 310)], fill=(30, 130, 70))


class Scenes:
    def _flame(self, img, t):
        candle(img, 540, 860)
        flame(img, 540, 830, 230, t)
        d = ImageDraw.Draw(img)
        a = 0.6 + 0.4 * math.sin(t * 3)
        d.line([(700, 620), (610, 700)], fill=NAVY + (int(255 * a),), width=6)
        label(img, "wax VAPOUR", 790, 560, NAVY, 46, a, "Inter-ExtraBold.otf")

    def flame(self, img, t, dur):
        self._flame(img, t)

    def loop(self, img, t):
        self._flame(img, t)

    def wick(self, img, t, dur):
        d = ImageDraw.Draw(img)
        # close-up of wick in a pool of melted wax
        d.rounded_rectangle([200, 1020, 880, 1300], 30, fill=WAX, outline=NAVY, width=6)
        d.rectangle([206, 1020, 874, 1080], fill=(250, 215, 140))
        d.line([(540, 1060), (540, 650)], fill=NAVY, width=34)
        d.line([(540, 1060), (540, 650)], fill=(70, 60, 60), width=22)
        for i in range(8):  # wax rising up the wick
            ph = (t * 0.7 + i / 8) % 1.0
            y = 1060 - ph * 400
            d.ellipse([528, y - 12, 552, y + 12], fill=(255, 205, 90), outline=NAVY, width=2)
        for i in range(6):  # vapour wisps at the top
            ph = (t * 0.8 + i / 6) % 1.0
            x = 540 + 70 * math.sin(i * 2 + t * 2) * ph
            y = 640 - ph * 170
            r = 14 + 20 * ph
            d.ellipse([x - r, y - r, x + r, y + r], outline=(150, 160, 190, int(255 * (1 - ph))), width=5)
        label(img, "liquid wax climbs", 760, 880, (190, 130, 20), 40, ease((t - 0.3) / 0.4))
        label(img, "→ vapour", 760, 560, (110, 120, 160), 44, ease((t - 1.2) / 0.4), "Inter-ExtraBold.otf")

    def glow(self, img, t, dur):
        flame(img, 540, 1200, 520, t, glow=1.2)
        d = ImageDraw.Draw(img)
        rng = np.random.default_rng(2)
        for i in range(36):
            x = 540 + rng.uniform(-95, 95)
            y = 1060 - rng.uniform(0, 380)
            tw = 0.5 + 0.5 * math.sin(t * 9 + i)
            r = 7 + 4 * tw
            d.ellipse([x - r, y - r, x + r, y + r], fill=(60, 40, 30), outline=(255, 120, 20), width=3)
        label(img, "hot soot = light", 540, 520, (200, 110, 10), 50, ease((t - 0.4) / 0.4), "Inter-ExtraBold.otf")

    def relight(self, img, t, dur):
        candle(img, 400, 980, h=380)
        d = ImageDraw.Draw(img)
        relit = t > dur * 0.62
        if not relit:
            for i in range(14):  # smoke trail rising
                ph = (t * 0.5 + i / 14) % 1.0
                x = 400 + 40 * math.sin(ph * 6 + t)
                y = 930 - ph * 380
                r = 16 + 26 * ph
                d.ellipse([x - r, y - r, x + r, y + r], fill=(235, 238, 245, int(200 * (1 - ph))), outline=(170, 175, 195, int(180 * (1 - ph))), width=3)
        # match moving in
        k = ease((t - 0.3) / 1.4)
        mx, my = 900 - 440 * k, 540
        d.line([(mx, my), (mx + 300, my + 160)], fill=(200, 150, 90), width=16)
        flame(img, mx, my + 10, 70, t, seed=2)
        if relit:
            flame(img, 400, 940, 230, t)
        label(img, "it relights!", 760, 1080, (200, 40, 50), 56, 1.0 if relit else 0.0, "Inter-ExtraBold.otf")

    def faraday(self, img, t, dur):
        candle(img, 540, 1000, w=150, h=380)
        flame(img, 540, 970, 190, t)
        d = ImageDraw.Draw(img)
        f = font(ANTON, 230)
        k = ease(t / 0.5)
        txt = "1848"
        tw = d.textlength(txt, font=f)
        d.text(((W - tw) / 2, 470 + (1 - k) * 40), txt, font=f, fill=(200, 40, 50, int(255 * k)))


if __name__ == "__main__":
    main_cli(SCENES, Scenes(), respell={"P H D route": "P H D route"})
