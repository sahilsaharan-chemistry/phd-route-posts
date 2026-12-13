"""Short fun-fact reel: HOW GLOW STICKS GLOW, light theme, ~28 s.
Facts (Univ. of Washington lecture demos / HowStuffWorks): a thin glass vial holds dilute hydrogen peroxide;
around it is a solution of a phenyl oxalate ester and a fluorescent dye; bending breaks the vial and the
solutions mix; the reaction transfers energy to the dye, which emits light; warm = brighter but shorter,
cold = dimmer and the reaction drags on (lasts longer).
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from short_runner import main_cli, ease, W  # noqa: E402
from reel_short_ice import label, NAVY, MINT  # noqa: E402

GLOW = (60, 230, 120)
PEROX, ESTER = (140, 190, 255), (245, 200, 90)

SCENES = [
    ("snap", "SNAP = LIGHT", "Snap a glow stick and it lights up. No battery, no bulb."),
    ("inside", "TWO LIQUIDS", "Inside, a thin glass vial holds hydrogen peroxide. Around it is an oxalate ester and a dye."),
    ("energy", "ENERGY → DYE", "Bending breaks the vial. The two mix, and the reaction hands its energy to the dye, which gives it off as light."),
    ("temp", "COLD = LONGER", "Warm it and it glows brighter but fades sooner. Freeze it and it glows dimmer but lasts longer. Follow P H D route!"),
]


def glow_blob(img, pts, col, width, strength):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).line(pts, fill=col + (int(200 * strength),), width=width + 90, joint="curve")
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(40)))


def stick(img, cx, cy, length, ang, bend, lit, col=GLOW, width=70):
    """Stick as a polyline; bend in 0..1 kinks the middle."""
    n = 30
    pts = []
    for i in range(n + 1):
        u = i / n - 0.5
        off = bend * 90 * (1 - abs(u) * 2) ** 2
        x, y = u * length, -off
        ca, sa = math.cos(ang), math.sin(ang)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    if lit > 0:
        glow_blob(img, pts, col, width, lit)
    d = ImageDraw.Draw(img)
    d.line(pts, fill=NAVY, width=width + 14, joint="curve")
    base = (225, 232, 240)
    fill = tuple(int(base[c] + (col[c] - base[c]) * lit) for c in range(3))
    d.line(pts, fill=fill, width=width, joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0] - (width + 14) / 2, p[1] - (width + 14) / 2, p[0] + (width + 14) / 2, p[1] + (width + 14) / 2], fill=NAVY)
        d.ellipse([p[0] - width / 2, p[1] - width / 2, p[0] + width / 2, p[1] + width / 2], fill=fill)
    return pts


class Scenes:
    def _snap(self, img, t):
        bend = math.sin(math.pi * min(1.0, t / 0.6)) if t < 0.6 else 0.0
        lit = ease((t - 0.45) / 0.5)
        stick(img, 540, 900, 760, -0.5, bend, lit)
        if 0.35 < t < 0.9:  # snap burst
            d = ImageDraw.Draw(img)
            k = (t - 0.35) / 0.55
            for s in range(8):
                a = s * math.pi / 4
                r0, r1 = 70 + 80 * k, 110 + 110 * k
                d.line([(540 + r0 * math.cos(a), 900 + r0 * math.sin(a)), (540 + r1 * math.cos(a), 900 + r1 * math.sin(a))], fill=NAVY + (int(255 * (1 - k)),), width=8)

    def snap(self, img, t, dur):
        self._snap(img, t)

    def loop(self, img, t):
        self._snap(img, t)

    def inside(self, img, t, dur):
        d = ImageDraw.Draw(img)
        x0, x1, y0, y1 = 180, 900, 700, 1050
        k = ease(t / 0.5)
        d.rounded_rectangle([x0, y0, x1, y1], 175, fill=ESTER, outline=NAVY, width=10)
        kv = ease((t - 0.6) / 0.5)
        d.rounded_rectangle([x0 + 120, y0 + 110, x1 - 120, y1 - 110], 65, fill=PEROX + (int(255 * kv),), outline=(70, 90, 130, int(255 * kv)), width=6)
        # glint on glass
        d.line([(x0 + 170, y0 + 130), (x1 - 300, y0 + 130)], fill=(255, 255, 255, int(220 * kv)), width=8)
        label(img, "glass vial: hydrogen peroxide", 540, y0 - 130, (50, 110, 210), 44, ease((t - 0.9) / 0.4))
        label(img, "outside: oxalate ester + dye", 540, y1 + 50, (190, 130, 20), 44, ease((t - 2.2) / 0.4))
        d = ImageDraw.Draw(img)
        d.line([(540, y0 - 66), (540, y0 + 105)], fill=(50, 110, 210, int(255 * ease((t - 0.9) / 0.4))), width=5)

    def energy(self, img, t, dur):
        d = ImageDraw.Draw(img)
        rng = np.random.default_rng(2)
        n = 16
        base = rng.uniform([170, 560], [910, 1240], (n, 2))
        mixk = ease(t / 1.5)
        for i in range(n):
            x, y = base[i]
            x += 20 * math.sin(t * 3 + i)
            y += 20 * math.cos(t * 2.5 + i)
            if i % 2 == 0:  # dye molecules: light up in turn
                ph = ((t - 1.4) * 0.9 + i * 0.13) % 1.0 if t > 1.4 else 1.0
                on = max(0.0, 1 - ph * 2.5) if t > 1.4 else 0.0
                if on > 0:
                    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
                    ImageDraw.Draw(lay).ellipse([x - 90, y - 90, x + 90, y + 90], fill=GLOW + (int(200 * on),))
                    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(25)))
                    d = ImageDraw.Draw(img)
                    for s in range(6):  # photon rays
                        a = s * math.pi / 3 + i
                        r0, r1 = 46, 46 + 80 * (1 - on)
                        d.line([(x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + r1 * math.cos(a), y + r1 * math.sin(a))], fill=GLOW, width=6)
                col = tuple(int(200 + (GLOW[c] - 200) * on) for c in range(3))
                d.ellipse([x - 38, y - 38, x + 38, y + 38], fill=col, outline=NAVY, width=5)
            else:
                col = PEROX if i % 4 == 1 else ESTER
                xx = x + (1 - mixk) * (-250 if i % 4 == 1 else 250)
                d.ellipse([xx - 28, y - 28, xx + 28, y + 28], fill=col, outline=NAVY, width=4)
        label(img, "dye", 300, 1300, (40, 170, 90), 44, ease((t - 1.4) / 0.4))
        label(img, "peroxide", 540, 1300, (50, 110, 210), 44, ease((t - 0.2) / 0.4))
        label(img, "ester", 780, 1300, (190, 130, 20), 44, ease((t - 0.2) / 0.4))

    def temp(self, img, t, dur):
        k = ease(t / 0.6)
        u = min(1.0, t / (dur * 0.8))
        warm = max(0.0, 1 - u * 1.4)  # warm stick fades out fast
        cold = 0.45 * (1 - 0.2 * u)  # cold stick stays dim but steady
        stick(img, 190, 820, 520 * k + 1, -1.5708, 0, 0.3 + 0.7 * warm, col=GLOW)
        stick(img, 530, 820, 520 * k + 1, -1.5708, 0, cold, col=GLOW)
        label(img, "warm", 190, 1130, (230, 100, 40), 52, k, "Inter-ExtraBold.otf")
        label(img, "brighter, shorter", 190, 1200, NAVY, 38, k)
        label(img, "cold", 530, 1130, (60, 130, 230), 52, k, "Inter-ExtraBold.otf")
        label(img, "dimmer, longer", 530, 1200, NAVY, 38, k)


if __name__ == "__main__":
    main_cli(SCENES, Scenes(), respell={"P H D route": "P H D route"})
