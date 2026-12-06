"""Short fun-fact reel: ACID + BASE (HCl + NaOH -> NaCl + H2O), light theme, ~30 s."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from short_runner import main_cli, ease, W  # noqa: E402
from reel_short_ice import draw_atoms, label, NAVY, MINT  # noqa: E402

ACID, BASE, NEUTRAL = (235, 80, 80), (130, 90, 210), (70, 180, 110)
NA, CL = (150, 110, 230), (60, 190, 110)

SCENES = [
    ("pour", "ACID + BASE = ?", "Mix an acid with a base, and you make something you drink every day."),
    ("ions", "H+ MEETS OH-", "The acid gives hydrogen ions. The base gives hydroxide ions."),
    ("water", "THEY MAKE WATER", "They snap together into water molecules."),
    ("salt", "SALT IS LEFT OVER", "Sodium and chloride ions are left behind. That's salt."),
    ("ph", "pH 7 + HEAT", "Mix equal amounts and you get neutral pH seven, and it warms up. Follow P H D route!"),
]


def mix(c1, c2, k):
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))


def beaker(d, img, cx, top, w, h, fill_frac, col, label_txt=None):
    x0, x1, y1 = cx - w / 2, cx + w / 2, top + h
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ly = y1 - (h - 20) * fill_frac
    ld.rectangle([x0 + 8, ly, x1 - 8, y1 - 6], fill=col + (190,))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    d.line([(x0, top), (x0, y1), (x1, y1), (x1, top)], fill=NAVY, width=9, joint="curve")
    d.line([(x0 - 14, top), (x0, top)], fill=NAVY, width=9)
    if label_txt:
        label(img, label_txt, cx, y1 + 16, NAVY, 40)


def ion(d, x, y, r, col, txt, size=40):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=NAVY, width=4)
    from reel_short_ice import font, INTER
    f = font(INTER + "Inter-ExtraBold.otf", size)
    d.text((x, y), txt, font=f, fill=(255, 255, 255), anchor="mm")


class Scenes:
    def __init__(self):
        rng = np.random.default_rng(3)
        self.p = rng.uniform([-1, -1], [1, 1], (8, 2))
        self.v = rng.normal(0, 1, (8, 2))

    def _pour(self, img, t):
        d = ImageDraw.Draw(img)
        k = ease(t / 2.6)
        # left beaker (acid) tilts and pours into the big one
        tilt = min(1.0, t / 0.4)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        small = Image.new("RGBA", (300, 340), (0, 0, 0, 0))
        sd = ImageDraw.Draw(small)
        sd.rectangle([30, 120 + 180 * k, 270, 320], fill=ACID + (200,))
        sd.line([(20, 20), (20, 330), (280, 330), (280, 20)], fill=NAVY, width=9)
        small = small.rotate(-55 * tilt, expand=True, resample=Image.BICUBIC)
        lay.alpha_composite(small, (90, 420))
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img)
        if k < 0.98:  # stream
            for i in range(14):
                yy = 690 + i * 30 + (t * 600) % 30
                d.ellipse([505 - 12, yy - 14, 505 + 12, yy + 14], fill=ACID)
        col = mix(BASE, (60, 140, 230), min(1, k * 2)) if k < 0.5 else mix((60, 140, 230), NEUTRAL, (k - 0.5) * 2)
        beaker(d, img, 600, 760, 420, 560, 0.45 + 0.3 * k, col, "base + acid")
        # bubbles
        for i in range(10):
            bx = 430 + (i * 37) % 340
            by = 1290 - ((t * 160 + i * 53) % (260 + 120 * k))
            d.ellipse([bx - 8, by - 8, bx + 8, by + 8], outline=(255, 255, 255), width=3)

    def pour(self, img, t, dur):
        self._pour(img, t)

    def loop(self, img, t):
        self._pour(img, 0.2 + t)

    def ions(self, img, t, dur):
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([90, 520, 990, 1340], 40, fill=(255, 255, 255, 230), outline=NAVY, width=6)
        pos = self.p * 0.9 + 0.08 * np.sin(t * 2 + self.v * 4)
        labels = [("H⁺", ACID, 62), ("OH⁻", BASE, 78), ("Na⁺", NA, 70), ("Cl⁻", CL, 74)] * 2
        k = ease((t - 0.6) / 0.8)
        for j, (txt, col, r) in enumerate(labels):
            x = 540 + pos[j, 0] * 340
            y = 930 + pos[j, 1] * 300
            if txt in ("Na⁺", "Cl⁻"):
                col = mix((210, 210, 220), col, 0.35)  # spectators dimmed
            ion(d, x, y, r * (0.8 + 0.2 * k), col, txt, 44)
        label(img, "from HCl          from NaOH", 540, 1270, NAVY, 38, ease((t - 1) / 0.4))

    def water(self, img, t, dur):
        k = ease(t / 1.6)
        a = math.radians(104.5 / 2)
        mols = []
        for j, (cx, cy) in enumerate([(-2.4, -1.2), (2.4, -0.9), (0, 1.3)]):
            o = np.array([cx, cy, 0])
            h1 = o + np.array([0.96 * math.sin(a), 0.96 * math.cos(a), 0])
            h2 = o + np.array([-0.96 * math.sin(a), 0.96 * math.cos(a), 0])
            # H+ flies in from far away
            far = o + np.array([(-1) ** j * 4.0, -3.0, 0])
            h2 = far + (h2 - far) * k
            mols.append((o, h1, h2))
        pos, els, bonds = [], [], []
        for o, h1, h2 in mols:
            b = len(pos)
            pos += [o, h1, h2]; els += ["O", "H", "H"]
            bonds += [(b, b + 1)] + ([(b, b + 2)] if k > 0.9 else [])
        P = np.array(pos)
        rot = np.array([[math.cos(t * 0.6), 0, math.sin(t * 0.6)], [0, 1, 0], [-math.sin(t * 0.6), 0, math.cos(t * 0.6)]])
        draw_atoms(img, P @ rot.T, els, 150, W / 2, 900, bonds, (), 1.4)
        label(img, "H⁺  +  OH⁻  →  H₂O", W / 2, 1340, NAVY, 52, ease((t - 0.8) / 0.4))

    def salt(self, img, t, dur):
        d = ImageDraw.Draw(img)
        k = ease(t / 1.8)
        n = 4
        for i in range(n):
            for j in range(n):
                tx, ty = 540 + (i - 1.5) * 120, 900 + (j - 1.5) * 120
                sx = tx + (1 - k) * math.sin(i * 3 + j * 5 + t) * 260
                sy = ty + (1 - k) * math.cos(i * 7 + j * 2 + t) * 260
                is_na = (i + j) % 2 == 0
                ion(d, sx, sy, 50 if is_na else 58, NA if is_na else CL, "Na⁺" if is_na else "Cl⁻", 30)
        label(img, "NaCl = table salt", W / 2, 1290, NAVY, 50, ease((t - 1.0) / 0.4))

    def ph(self, img, t, dur):
        d = ImageDraw.Draw(img)
        beaker(d, img, 330, 820, 380, 460, 0.7, NEUTRAL)
        for i in range(3):  # heat waves
            x = 260 + i * 70
            pts = [(x + 14 * math.sin((y + t * 300) / 40), y) for y in range(560, 780, 10)]
            d.line(pts, fill=(240, 120, 60), width=7)
        # pH meter dial
        cx, cy, r = 740, 1060, 210
        d.pieslice([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=(255, 255, 255), outline=NAVY, width=6)
        for v in range(15):
            ang = math.radians(180 + v / 14 * 180)
            col = mix(ACID, BASE, v / 14) if v != 7 else NEUTRAL
            d.line([(cx + (r - 40) * math.cos(ang), cy + (r - 40) * math.sin(ang)), (cx + (r - 8) * math.cos(ang), cy + (r - 8) * math.sin(ang))], fill=col, width=10)
        val = 1 + 6 * ease(t / 1.6)
        ang = math.radians(180 + val / 14 * 180)
        d.line([(cx, cy), (cx + (r - 50) * math.cos(ang), cy + (r - 50) * math.sin(ang))], fill=NAVY, width=9)
        d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=NAVY)
        label(img, f"pH {val:.0f}", cx, cy + 30, NAVY, 64)


if __name__ == "__main__":
    main_cli(SCENES, Scenes(), respell={"P H D route": "P H D route"})
