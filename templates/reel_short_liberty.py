"""Short fun-fact reel: WHY IS THE STATUE OF LIBERTY GREEN? light theme, ~28 s.
Facts (NPS statue statistics; ACS infographic): copper skin 3/32 inch (~2.4 mm) thick; dedicated 1886 as shiny
copper; turned green gradually over ~20-30 years as air, water and pollutants reacted with the copper; the patina is
mostly brochantite (a copper sulfate mineral, Cu4SO4(OH)6); the stable patina protects the copper beneath.
"""
import math, os, sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from short_runner import main_cli, ease, W  # noqa: E402
from reel_short_ice import label, NAVY, font, ANTON  # noqa: E402

COPPER, GREEN = (200, 110, 60), (95, 180, 150)
SCENES = [
    ("shine", "LIBERTY WAS COPPER", "The Statue of Liberty wasn't green in 1886. It was shiny copper. So what happened?"),
    ("air", "AIR + WATER + POLLUTION", "Over about 20 to 30 years, air, water and pollution reacted with its copper skin."),
    ("patina", "A GREEN MINERAL", "That made a green layer called patina, mostly brochantite, a copper sulfate mineral."),
    ("shield", "A NATURAL SHIELD", "The patina protects the copper underneath, which is only 2.4 millimetres thick. Follow P H D route!"),
]


def mix(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


def sheet(img, cx, cy, s, green, t, glint=True):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([cx - s + 12, cy - s + 16, cx + s + 12, cy + s + 16], 30, fill=NAVY + (50,))
    col = mix(COPPER, GREEN, green)
    d.rounded_rectangle([cx - s, cy - s, cx + s, cy + s], 30, fill=col + (255,), outline=NAVY + (255,), width=7)
    for i in range(4):  # rivets
        for j in range(4):
            x, y = cx - s + 60 + i * (2 * s - 120) / 3, cy - s + 60 + j * (2 * s - 120) / 3
            d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=mix(col, (60, 40, 30), 0.35))
    if glint:  # sweeping shine = motion from frame 1
        x = cx - s + ((t * 0.7) % 1.0) * (2 * s + 300) - 150
        d.polygon([(x, cy - s + 8), (x + 70, cy - s + 8), (x - 60, cy + s - 8), (x - 130, cy + s - 8)], fill=(255, 255, 255, int(110 * (1 - green))))
    img.alpha_composite(lay)


def molecule(img, x, y, txt, col):
    d = ImageDraw.Draw(img)
    d.ellipse([x - 58, y - 58, x + 58, y + 58], fill=col, outline=NAVY, width=5)
    f = font("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", 38)
    d.text((x - d.textlength(txt, font=f) / 2, y - 24), txt, font=f, fill=(255, 255, 255))


class Scenes:
    def _shine(self, img, t):
        sheet(img, 290, 860, 200, 0.0, t)
        sheet(img, 790, 860, 200, 1.0, t, glint=False)
        d = ImageDraw.Draw(img)
        k = (t * 0.8) % 1.0
        d.line([(510, 860), (560 + 20 * k, 860)], fill=NAVY, width=12)
        d.polygon([(580 + 20 * k, 860), (550 + 20 * k, 835), (550 + 20 * k, 885)], fill=NAVY)
        label(img, "1886", 290, 1090, COPPER, 64, 1.0, "Inter-ExtraBold.otf")
        label(img, "today", 790, 1090, (40, 130, 100), 64, 1.0, "Inter-ExtraBold.otf")

    def shine(self, img, t, dur):
        self._shine(img, t)

    def loop(self, img, t):
        self._shine(img, t)

    def air(self, img, t, dur):
        g = 0.45 * ease((t - 1.0) / max(1.0, dur - 1.2))
        sheet(img, 540, 1000, 270, g, t, glint=False)
        for i, (txt, col) in enumerate([("O₂", (80, 140, 230)), ("H₂O", (40, 170, 220)), ("SO₂", (220, 170, 40))]):
            ph = (t * 0.45 + i / 3) % 1.0
            x = 220 + i * 320
            y = 520 + ph * 420
            molecule(img, x, y, txt, col)

    def patina(self, img, t, dur):
        g = 0.45 + 0.55 * ease(t / max(1.0, dur - 1.0))
        sheet(img, 540, 900, 300, g, t, glint=False)
        d = ImageDraw.Draw(img)
        k = ease((t - 0.8) / 0.4)
        label(img, "brochantite", 540, 1250, (40, 130, 100), 60, k, "Inter-ExtraBold.otf")
        label(img, "Cu₄SO₄(OH)₆", 540, 1330, NAVY, 42, k)

    def shield(self, img, t, dur):
        d = ImageDraw.Draw(img)
        x0, x1 = 110, 790
        d.rectangle([x0, 960, x1, 1120], fill=COPPER, outline=NAVY, width=6)  # copper cross-section
        k = ease(t / 0.6)
        d.rectangle([x0, 960 - 90 * k, x1, 960], fill=GREEN, outline=NAVY, width=6)
        label(img, "green patina", 450, 885, (255, 255, 255), 44, k, "Inter-ExtraBold.otf")
        label(img, "copper: 2.4 mm", 450, 1010, (255, 255, 255), 50, ease((t - 0.6) / 0.4), "Inter-ExtraBold.otf")
        for i in range(5):  # attacks bounce off
            ph = (t * 0.8 + i / 5) % 1.0
            x = 190 + i * 150
            y = 520 + (1 - abs(1 - 2 * ph)) * 290
            d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=(80, 140, 230), outline=NAVY, width=4)


if __name__ == "__main__":
    main_cli(SCENES, Scenes(), respell={"P H D route": "P H D route", "brochantite": "BROKE-an-tite", "2.4": "two point four"})
