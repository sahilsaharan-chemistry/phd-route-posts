"""Short fun-fact reel (Christmas): WHY CHRISTMAS LIGHTS COME IN DIFFERENT COLOURS (LED chemistry), light theme, ~28 s.
Facts: LED colour is set by the semiconductor band gap (bigger gap -> shorter, bluer wavelength; Toshiba e-learning);
red/amber from AlGaInP, blue/green from InGaN; efficient blue LEDs won the 2014 Nobel Prize in Physics
(Akasaki, Amano, Nakamura; APS News); US DOE: residential LEDs use at least 75% less energy than incandescent bulbs.
"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from short_runner import main_cli, ease, W  # noqa: E402
from reel_short_ice import label, NAVY, font, ANTON  # noqa: E402

RED, GRN, BLU, GOLD = (225, 40, 55), (30, 170, 80), (40, 110, 240), (240, 185, 30)
SCENES = [
    ("string", "WHY SO MANY COLOURS?", "Christmas lights glow red, green and blue. The colour comes from chemistry."),
    ("gap", "ELECTRONS DROP A GAP", "In an LED, electrons drop across an energy gap in the material and give off light."),
    ("bigger", "BIGGER GAP = BLUER", "A bigger gap means bluer light, so each colour needs a different material."),
    ("nobel", "BLUE WON A NOBEL", "Bright blue LEDs were so hard to make, they won the 2014 Nobel Prize in Physics."),
    ("energy", "75% LESS ENERGY", "And LEDs use at least 75 percent less energy than old bulbs. Follow P H D route!"),
]


def bulb(img, x, y, col, on, size=1.0, ang=0.0):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    r = 70 * size
    d.ellipse([x - r * 1.6, y - r * 0.9, x + r * 1.6, y + r * 2.6], fill=col + (int(120 * on),))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(28 * size)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x - 22 * size, y - 30 * size, x + 22 * size, y + 14 * size], 6, fill=(80, 95, 85), outline=NAVY, width=4)
    body = tuple(int(v * (0.55 + 0.45 * on)) for v in col)
    d.ellipse([x - 38 * size, y + 4 * size, x + 38 * size, y + 120 * size], fill=body, outline=NAVY, width=5)
    d.ellipse([x - 20 * size, y + 22 * size, x - 4 * size, y + 50 * size], fill=(255, 255, 255, int(200 * on)))


def bands(img, cx, top, gap, col, t, w=260, show_photon=True):
    d = ImageDraw.Draw(img)
    y_up, y_lo = top, top + gap
    d.rounded_rectangle([cx - w / 2, y_up - 40, cx + w / 2, y_up], 12, fill=(215, 225, 245), outline=NAVY, width=4)
    d.rounded_rectangle([cx - w / 2, y_lo, cx + w / 2, y_lo + 40], 12, fill=(225, 230, 240), outline=NAVY, width=4)
    ph = (t * 0.8) % 1.0
    ey = y_up - 20 + ph * (gap + 40)
    d.ellipse([cx - 60 - 16, ey - 16, cx - 60 + 16, ey + 16], fill=(70, 150, 255), outline=NAVY, width=3)
    if show_photon and ph > 0.75:  # wavy photon out to the right
        k = (ph - 0.75) / 0.25
        pts = [(cx - 40 + i * 6, y_lo - 10 + 14 * math.sin(i * (0.9 + gap / 300.0))) for i in range(int(40 * k) + 2)]
        d.line(pts, fill=col, width=7)


class Scenes:
    def _string(self, img, t):
        d = ImageDraw.Draw(img)
        pts = [(80 + i * 23, 760 + 140 * math.sin(math.pi * i / 40)) for i in range(41)]
        d.line(pts, fill=(40, 80, 55), width=8)
        cols = [RED, GRN, BLU, GOLD, RED, GRN, BLU]
        for k, c in enumerate(cols):
            x, y = pts[3 + k * 6]
            on = 0.5 + 0.5 * math.sin(t * 5 + k * 1.3)
            bulb(img, x, y + 6, c, on, 1.0)

    def string(self, img, t, dur):
        self._string(img, t)

    def loop(self, img, t):
        self._string(img, t)

    def gap(self, img, t, dur):
        bands(img, 480, 640, 420, BLU, t, w=420)
        label(img, "high energy", 480, 540, NAVY, 40, ease(t / 0.4))
        label(img, "low energy", 480, 1120, NAVY, 40, ease(t / 0.4))
        label(img, "GAP", 800, 830, (200, 60, 60), 64, ease((t - 0.5) / 0.4), "Inter-ExtraBold.otf")
        label(img, "light!", 820, 980, BLU, 50, ease((t - 1.2) / 0.4), "Inter-ExtraBold.otf")

    def bigger(self, img, t, dur):
        for j, (gap, col, name) in enumerate([(200, RED, "red"), (280, GRN, "green"), (380, BLU, "blue")]):
            cx = 200 + j * 340
            a = ease((t - j * 0.5) / 0.4)
            if a <= 0:
                continue
            bands(img, cx, 1000 - gap, gap, col, t + j * 0.3, w=200, show_photon=False)
            bulb(img, cx + 10, 1110, col, 0.6 + 0.4 * math.sin(t * 4 + j), 0.8)
            label(img, name, cx, 1220, col, 48, a, "Inter-ExtraBold.otf")

    def nobel(self, img, t, dur):
        d = ImageDraw.Draw(img)
        k = ease(t / 0.5)
        r = 230 * k
        cx, cy = 540, 860
        if r > 2:
            d.ellipse([cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14], fill=(200, 150, 20))
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD, outline=NAVY, width=6)
            f = font(ANTON, int(150 * k) + 1)
            tw = d.textlength("2014", font=f)
            d.text((cx - tw / 2, cy - 110 * k), "2014", font=f, fill=NAVY)
        bulb(img, 540, 1110, BLU, 0.7 + 0.3 * math.sin(t * 5), 0.9)
        label(img, "Physics: the blue LED", 540, 560, NAVY, 46, ease((t - 0.6) / 0.4), "Inter-ExtraBold.otf")

    def energy(self, img, t, dur):
        d = ImageDraw.Draw(img)
        base, H0 = 1260, 600
        k = ease(t / 1.0)
        for j, (val, col, name) in enumerate([(1.0, (240, 160, 40), "old bulb"), (0.25, GRN, "LED")]):
            x = 330 + j * 420
            h = H0 * val * k
            d.rounded_rectangle([x - 110, base - h, x + 110, base], 18, fill=col, outline=NAVY, width=5)
            label(img, name, x, base + 20, NAVY, 44, k, "Inter-ExtraBold.otf")
        label(img, "≥75% less", 750, base - H0 * 0.25 - 110, GRN, 56, ease((t - 1.0) / 0.4), "Inter-ExtraBold.otf")


if __name__ == "__main__":
    main_cli(SCENES, Scenes(), respell={"P H D route": "P H D route", "75 percent": "seventy-five percent"})
