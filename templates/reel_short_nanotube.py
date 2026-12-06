"""Short fun-fact reel: CARBON NANOTUBES vs STEEL, light theme, ~30 s.
Numbers (verified): single multi-walled CNT measured at ~63 GPa tensile strength vs ~1.2 GPa for
high-carbon steel (~50x); CNT density ~1.3-1.4 g/cm3 vs steel ~7.8 (~1/6). Bundles/cables are much weaker.
"""
import math, os, sys
import numpy as np
from PIL import ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from short_runner import main_cli, ease, W  # noqa: E402
from reel_short_ice import label, NAVY, MINT  # noqa: E402
import reel3d as R  # noqa: E402

SCENES = [
    ("roll", "ROLL UP GRAPHENE", "Take one sheet of carbon atoms, just one atom thick, and roll it into a tube."),
    ("tube", "CARBON NANOTUBE", "That's a carbon nanotube, only a few nanometres wide."),
    ("hexbonds", "NO WEAK SPOTS", "Every carbon locks onto three neighbours with strong covalent bonds. No seams."),
    ("versus", "~50x STEEL", "In lab tests, a single nanotube was about fifty times stronger than strong steel, at a sixth of the weight."),
    ("catch", "THE CATCH", "But long cables made of many tubes are much weaker, for now. Follow P H D route!"),
]

CC = 1.42


def sheet(nx=14, ny=8):
    """Graphene (zigzag rows) as flat points in x (circumference) and y (axis)."""
    a = CC * math.sqrt(3)
    pts = []
    for j in range(ny):
        for i in range(nx):
            x0 = i * a + (j % 2) * a / 2
            y0 = j * 1.5 * CC
            pts.append((x0, y0))
            pts.append((x0 + a / 2, y0 + CC / 2))
    P = np.array(pts)
    width = nx * a
    bonds = [(i, j) for i in range(len(P)) for j in range(i + 1, len(P)) if abs(np.linalg.norm(P[i] - P[j]) - CC) < 0.15]
    return P, width, bonds


class Scenes:
    def __init__(self):
        self.P, self.width, self.bonds = sheet()
        # periodic bonds across the seam once rolled
        n = len(self.P)
        self.seam = [(i, j) for i in range(n) for j in range(n)
                     if i < j and abs(np.linalg.norm(self.P[i] - self.P[j] - np.array([self.width, 0])) - CC) < 0.15
                     or i < j and abs(np.linalg.norm(self.P[j] - self.P[i] - np.array([self.width, 0])) - CC) < 0.15]

    def rolled(self, k):
        x = self.P[:, 0] - self.width / 2
        y = self.P[:, 1] - self.P[:, 1].mean()
        if k < 1e-3:
            return np.stack([x, y, np.zeros_like(x)], 1)
        Rr = self.width / (2 * math.pi * k)
        th = x / Rr
        out = np.stack([Rr * np.sin(th), y, Rr * (1 - np.cos(th))], 1)
        return out - out.mean(axis=0)

    def draw(self, img, pos, rot, scale, cy=900, seam=False):
        P = pos @ rot.T
        els = ["C"] * len(P)
        bonds = self.bonds + (self.seam if seam else [])
        extent = max(1.0, np.max(np.linalg.norm(P, axis=1)))
        f = 9.0 / (9.0 - P[:, 2] / extent * 3.0)
        sx, sy = W / 2 + P[:, 0] * scale * f, cy + P[:, 1] * scale * f
        z = P[:, 2]; zmin, zmax = z.min(), z.max() + 1e-6
        d = ImageDraw.Draw(img)
        for i, j in sorted(bonds, key=lambda b: z[b[0]] + z[b[1]]):
            zz = ((z[i] + z[j]) / 2 - zmin) / (zmax - zmin)
            c = int(170 - 90 * zz)
            d.line([(sx[i], sy[i]), (sx[j], sy[j])], fill=(c, c + 6, c + 20), width=int(4 + 5 * zz))
        for kk in np.argsort(z):
            zz = (z[kk] - zmin) / (zmax - zmin)
            r = int(0.32 * scale * f[kk]) + 2
            col = tuple(int(v * (0.75 + 0.35 * zz)) for v in (70, 76, 92))
            spr = R.sphere_sprite(col, max(4, r))
            img.alpha_composite(spr, (int(sx[kk] - spr.width / 2), int(sy[kk] - spr.height / 2)))

    def _roll(self, img, t):
        k = ease(t / 3.0)
        pos = self.rolled(0.02 + 0.98 * k)
        rot = R.rot(0.25 + 0.2 * math.sin(t), 0.9 - 0.5 * k)
        self.draw(img, pos, rot, 18 + 18 * k, seam=k > 0.97)

    def roll(self, img, t, dur):
        self._roll(img, t)

    def loop(self, img, t):
        self._roll(img, t * 0.4)

    def tube(self, img, t, dur):
        pos = self.rolled(1.0)
        # stand the tube diagonally and spin it about its axis
        spin = np.array([[math.cos(t), 0, math.sin(t)], [0, 1, 0], [-math.sin(t), 0, math.cos(t)]])
        tilt = R.rot(0, 0.35)
        self.draw(img, pos @ spin.T, tilt, 40, seam=True)
        label(img, "≈ 1-2 nm wide (single-walled)", W / 2, 1300, NAVY, 40, ease((t - 0.8) / 0.4))

    def hexbonds(self, img, t, dur):
        d = ImageDraw.Draw(img)
        cx, cy, r = W / 2, 900, 230
        pulse = 0.5 + 0.5 * math.sin(t * 5)
        pts = [(cx + r * math.cos(math.radians(60 * i + 30)), cy + r * math.sin(math.radians(60 * i + 30))) for i in range(6)]
        for i in range(6):  # ring + outward bonds
            x, y = pts[i]
            d.line([pts[i], pts[(i + 1) % 6]], fill=(90, 100, 125), width=16)
            ox, oy = cx + (r + 150) * math.cos(math.radians(60 * i + 30)), cy + (r + 150) * math.sin(math.radians(60 * i + 30))
            d.line([(x, y), (ox, oy)], fill=(90, 100, 125), width=16)
        for i, (x, y) in enumerate(pts):
            rr = 46 + (10 * pulse if i == 0 else 0)
            spr = R.sphere_sprite((70, 76, 92), int(rr))
            img.alpha_composite(spr, (int(x - spr.width / 2), int(y - spr.height / 2)))
        x, y = pts[0]
        d = ImageDraw.Draw(img)
        d.ellipse([x - 80, y - 80, x + 80, y + 80], outline=MINT, width=6)
        label(img, "3 strong bonds each", W / 2, 1300, NAVY, 46, ease((t - 0.6) / 0.4))

    def versus(self, img, t, dur):
        d = ImageDraw.Draw(img)
        k = ease((t - 0.2) / 1.8)
        base, maxh = 1250, 620
        for x, val, name, col in ((330, 1.2, "STEEL", (150, 160, 180)), (750, 63, "NANOTUBE", (40, 160, 145))):
            h = max(10, maxh * val / 63 * k)
            d.rounded_rectangle([x - 110, base - h, x + 110, base], 22, fill=col, outline=NAVY, width=6)
            label(img, f"{val * k:.1f} GPa" if val < 5 else f"{val * k:.0f} GPa", x, base - h - 70, NAVY, 50)
            label(img, name, x, base + 18, NAVY, 42)
        label(img, "tensile strength, single tube in lab tests", W / 2, 1340, (90, 100, 130), 32, ease((t - 1) / 0.4), "Inter-SemiBold.otf")

    def catch(self, img, t, dur):
        d = ImageDraw.Draw(img)
        # one perfect tube vs a frayed rope of many tubes
        for i in range(9):
            y = 600 + i * 34
            slip = (i % 2) * 40 * ease((t - 0.8) / 1.5)
            d.line([(120 + slip, y), (960 + slip, y)], fill=(90 + i * 8, 100 + i * 6, 125), width=20)
        for (x, y) in [(560, 650), (620, 720), (500, 790)]:  # weak slip points
            d.ellipse([x - 34, y - 34, x + 34, y + 34], outline=(230, 80, 80), width=7)
        label(img, "many tubes slip past each other", W / 2, 940, NAVY, 46)
        label(img, "researchers are working on it", W / 2, 1020, MINT, 44, ease((t - 1.0) / 0.4))


if __name__ == "__main__":
    main_cli(SCENES, Scenes(), respell={"P H D route": "P H D route", "nanometres": "nano-meeters"})
