"""Short fun-fact reel (Christmas dinner): DOES TURKEY MAKE YOU SLEEPY? light theme, ~25 s.
Facts (Scientific American "Fact or Fiction: Does Turkey Make You Sleepy?"; Harvard Health "The turkey coma"):
turkey has tryptophan but comparable amounts to chicken/beef (~250 mg per 3 oz turkey, similar to chicken or beef);
tryptophan competes with other amino acids for transport into the brain and mostly loses ("crowded bus", Wurtman, MIT);
the sleepiness is more likely from digesting a big meal and alcohol; tip: smaller portions, less alcohol, a walk.
"""
import math, os, sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from short_runner import main_cli, ease, W  # noqa: E402
from reel_short_ice import label, NAVY, font, ANTON  # noqa: E402

MEAT, MEAT_D, BONE = (205, 130, 70), (160, 90, 45), (250, 244, 230)
TRP = (130, 70, 200)
SCENES = [
    ("plate", "TURKEY = SLEEPY?", "Christmas dinner makes you sleepy. Blame the turkey's tryptophan, right? Not really."),
    ("same", "SAME AS CHICKEN", "Turkey has about as much tryptophan as chicken or beef."),
    ("bus", "A CROWDED BUS", "And tryptophan has to compete with other amino acids to reach your brain. It mostly loses."),
    ("real", "THE REAL REASON", "The likely culprits: a huge meal and a glass of wine. Try a walk after dinner! Follow P H D route!"),
]


def drumstick(img, cx, cy, s=1.0, ang=-0.5):
    d = ImageDraw.Draw(img)
    ca, sa = math.cos(ang), math.sin(ang)
    def P(x, y):
        return (cx + (x * ca - y * sa) * s, cy + (x * sa + y * ca) * s)
    d.line([P(60, 0), P(230, 0)], fill=NAVY, width=int(44 * s))
    d.line([P(60, 0), P(230, 0)], fill=BONE, width=int(32 * s))
    for yy in (-26, 26):
        x, y = P(240, yy)
        r = 30 * s
        d.ellipse([x - r, y - r, x + r, y + r], fill=BONE, outline=NAVY, width=4)
    pts = [P(130 * math.cos(a) - 40, 100 * math.sin(a)) for a in [i * 2 * math.pi / 40 for i in range(40)]]
    d.polygon(pts, fill=MEAT, outline=NAVY, width=5)
    x, y = P(-70, -30)
    d.ellipse([x - 30 * s, y - 18 * s, x + 30 * s, y + 18 * s], fill=(235, 170, 110))


def plate(img, cx, cy, r):
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r, cy - r * 0.62, cx + r, cy + r * 0.62], fill=(255, 255, 255), outline=NAVY, width=6)
    d.ellipse([cx - r * 0.75, cy - r * 0.45, cx + r * 0.75, cy + r * 0.45], outline=(200, 210, 225), width=4)


def zzz(img, x, y, t):
    d = ImageDraw.Draw(img)
    for i in range(3):
        ph = (t * 0.5 + i / 3) % 1.0
        f = font(ANTON, int(50 + 60 * ph))
        d.text((x + 60 * ph + i * 10, y - 260 * ph), "Z", font=f, fill=(90, 110, 170, int(255 * (1 - ph))))


class Scenes:
    def _plate(self, img, t):
        plate(img, 520, 980, 380)
        drumstick(img, 500, 950, 1.1)
        zzz(img, 760, 760, t)

    def plate(self, img, t, dur):
        self._plate(img, t + 0.7)

    def loop(self, img, t):
        self._plate(img, t + 0.7)

    def same(self, img, t, dur):
        d = ImageDraw.Draw(img)
        base, Hb = 1230, 520
        for j, (name, col) in enumerate([("turkey", (205, 130, 70)), ("chicken", (240, 190, 90)), ("beef", (170, 60, 60))]):
            k = ease((t - j * 0.25) / 0.7)
            x = 230 + j * 310
            h = Hb * (0.95 + 0.05 * (j == 1)) * k
            d.rounded_rectangle([x - 100, base - h, x + 100, base], 18, fill=col, outline=NAVY, width=5)
            label(img, name, x, base + 20, NAVY, 46, k, "Inter-ExtraBold.otf")
        label(img, "≈ same tryptophan", 540, 590, TRP, 56, ease((t - 1.0) / 0.4), "Inter-ExtraBold.otf")

    def bus(self, img, t, dur):
        d = ImageDraw.Draw(img)
        x0, x1, y0, y1 = 300, 1000, 700, 1080
        d.rounded_rectangle([x0, y0, x1, y1], 40, fill=(250, 200, 40), outline=NAVY, width=7)
        for i in range(4):
            wx = x0 + 50 + i * 160
            d.rounded_rectangle([wx, y0 + 40, wx + 130, y0 + 170], 16, fill=(210, 235, 255), outline=NAVY, width=4)
            for j in range(3):  # crowd of other amino acids
                bx = wx + 28 + j * 38
                by = y0 + 120 + 6 * math.sin(t * 6 + i + j)
                d.ellipse([bx - 17, by - 17, bx + 17, by + 17], fill=[(60, 170, 120), (60, 130, 230), (230, 110, 60)][(i + j) % 3], outline=NAVY, width=3)
        for wx in (x0 + 140, x1 - 140):
            d.ellipse([wx - 50, y1 - 40, wx + 50, y1 + 60], fill=(60, 60, 70), outline=NAVY, width=5)
        # tryptophan left outside, bouncing
        by = 1000 - abs(math.sin(t * 4)) * 120
        d.ellipse([170 - 50, by - 50, 170 + 50, by + 50], fill=TRP, outline=NAVY, width=5)
        f = font("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", 34)
        d.text((170 - d.textlength("Trp", font=f) / 2, by - 22), "Trp", font=f, fill=(255, 255, 255))
        label(img, "to the brain →", 650, 600, NAVY, 46, ease(t / 0.4), "Inter-ExtraBold.otf")
        label(img, "no room!", 170, 1150, TRP, 44, ease((t - 1.0) / 0.4), "Inter-ExtraBold.otf")

    def real(self, img, t, dur):
        plate(img, 430, 1000, 340)
        d = ImageDraw.Draw(img)
        for (x, y, c) in [(330, 960, (250, 210, 120)), (470, 930, (60, 150, 70)), (420, 1060, (240, 170, 90)), (560, 1030, (200, 60, 70))]:
            d.ellipse([x - 70, y - 40, x + 70, y + 40], fill=c, outline=NAVY, width=4)
        # wine glass
        gx, gy = 870, 900
        d.polygon([(gx - 70, gy - 160), (gx + 70, gy - 160), (gx + 40, gy - 30), (gx - 40, gy - 30)], fill=(180, 30, 60), outline=NAVY)
        d.line([(gx, gy - 30), (gx, gy + 110)], fill=NAVY, width=8)
        d.line([(gx - 60, gy + 110), (gx + 60, gy + 110)], fill=NAVY, width=8)
        zzz(img, 560, 720, t)
        label(img, "big meal + wine", 540, 1280, NAVY, 48, ease((t - 0.5) / 0.4), "Inter-ExtraBold.otf")


if __name__ == "__main__":
    main_cli(SCENES, Scenes(), respell={"P H D route": "P H D route"})
