"""Short fun-fact reel: FLAME TEST COLOURS, light theme, ~30 s.
Colours (RSC Education): lithium red, sodium bright yellow, potassium lilac, calcium orange-red,
strontium red/crimson, barium pale (apple) green, copper blue-green. No magnesium.
"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from short_runner import main_cli, ease, W  # noqa: E402
from reel_short_ice import label, NAVY, MINT  # noqa: E402

METALS = [("Li", "lithium", "red", (225, 40, 70)), ("Na", "sodium", "yellow", (255, 190, 20)),
          ("K", "potassium", "lilac", (190, 140, 235)), ("Ca", "calcium", "orange-red", (240, 100, 40)),
          ("Sr", "strontium", "crimson", (200, 20, 50)), ("Ba", "barium", "pale green", (150, 220, 90)),
          ("Cu", "copper", "blue-green", (40, 190, 170))]
BLUE_FLAME = (90, 150, 255)

SCENES = [
    ("dip", "SAME FIRE. NEW COLOUR.", "Drop a pinch of a metal salt into a flame, and the colour changes."),
    ("row", "EVERY METAL, ITS OWN", "Lithium burns red, sodium yellow, potassium lilac, and copper blue green."),
    ("jump", "ELECTRONS JUMP UP", "Heat kicks electrons up to higher energy levels."),
    ("fall", "...THEN FALL BACK", "When they fall back, they give off light. Each metal's energy gaps set the exact colour."),
    ("fireworks", "HELLO, FIREWORKS", "That's how fireworks get their colours. Follow P H D route!"),
]


def flame(img, cx, base, h, col, t, seed=0, wide=1.0):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for layer, (scale, alpha, c) in enumerate([(1.0, 150, col), (0.7, 200, col), (0.4, 230, (255, 245, 220))]):
        hh = h * scale * (1 + 0.06 * math.sin(t * 9 + seed + layer))
        ww = h * 0.32 * scale * wide
        sway = 10 * math.sin(t * 6 + seed)
        pts = []
        for i in range(25):
            u = i / 24
            ang = math.pi * u
            x = cx + sway * (1 - math.cos(ang)) / 2 - ww * math.sin(ang) * (1 - 0.15 * u)
            pts.append((x, base - hh * u ** 1.4 * 0.0 - ww * 0.4 * math.sin(ang) * 0))
        # teardrop: bottom round, top pointed
        pts = []
        for i in range(60):
            a = 2 * math.pi * i / 60
            y = math.cos(a)  # 1 bottom .. -1 top
            r = ww * math.sin(a) * (0.55 + 0.45 * (y + 1) / 2) ** 1.0
            px = cx + r + sway * (1 - y) / 2
            py = base - hh * (1 - y) / 2
            pts.append((px, py))
        d.polygon(pts, fill=c + (alpha,))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))


def burner(d, cx, base):
    d.rounded_rectangle([cx - 34, base, cx + 34, base + 170], 10, fill=(170, 178, 195), outline=NAVY, width=6)
    d.rounded_rectangle([cx - 80, base + 160, cx + 80, base + 200], 14, fill=(150, 158, 178), outline=NAVY, width=6)


class Scenes:
    def _dip(self, img, t):
        d = ImageDraw.Draw(img)
        cx, base = W / 2, 1180
        burner(d, cx, base)
        idx = int(t / 1.1) % len(METALS)
        local = (t % 1.1) / 1.1
        k = ease(local / 0.35)
        col = tuple(int(BLUE_FLAME[c] + (METALS[idx][3][c] - BLUE_FLAME[c]) * k) for c in range(3))
        flame(img, cx, base, 520, col, t, wide=1.1)
        d = ImageDraw.Draw(img)
        # wire loop dipping in
        wx = cx + 260 - 120 * k
        d.line([(wx + 300, 640), (wx, 900)], fill=(120, 120, 130), width=8)
        d.ellipse([wx - 22, 890, wx + 22, 934], outline=(120, 120, 130), width=7)
        label(img, f"{METALS[idx][1]}", cx, 440, NAVY, 60, k)

    def dip(self, img, t, dur):
        self._dip(img, t)

    def loop(self, img, t):
        self._dip(img, t)

    def row(self, img, t, dur):
        n = len(METALS)
        for i, (sym, name, cname, col) in enumerate(METALS):
            k = ease((t - i * 0.35) / 0.4)
            if k <= 0:
                continue
            cx = 90 + i * (900 / (n - 1))
            flame(img, cx, 1080, 300 * k, col, t, seed=i, wide=0.8)
            label(img, sym, cx, 1110, NAVY, 54, k)
        label(img, "Li  Na  K  Ca  Sr  Ba  Cu", W / 2, 1230, (90, 100, 130), 1, 0)

    def _levels(self, img, t, up=True):
        d = ImageDraw.Draw(img)
        x0, x1 = 230, 850
        ys = [1180, 960, 800, 700]
        for j, y in enumerate(ys):
            d.line([(x0, y), (x1, y)], fill=NAVY, width=8)
            label(img, ["ground", "", "", "higher"][j], x0 - 100, y - 26, (90, 100, 130), 34)
        return d, ys

    def jump(self, img, t, dur):
        d, ys = self._levels(img, t)
        k = ease((t - 0.6) / 1.2)
        ex, ey = 540, ys[0] + (ys[2] - ys[0]) * k
        if t < 1.8:  # heat arrows
            for i in range(3):
                x = 420 + i * 120
                y0 = 1330 - ((t * 400 + i * 60) % 150)
                d.line([(x, y0), (x, y0 - 60)], fill=(240, 110, 50), width=10)
                d.polygon([(x - 18, y0 - 60), (x + 18, y0 - 60), (x, y0 - 90)], fill=(240, 110, 50))
        d.ellipse([ex - 30, ey - 30, ex + 30, ey + 30], fill=(40, 120, 230), outline=NAVY, width=5)
        label(img, "heat in", 760, 1250, (240, 110, 50), 46)

    def fall(self, img, t, dur):
        d, ys = self._levels(img, t)
        # three falls, each releasing a different coloured photon
        cols = [METALS[0][3], METALS[1][3], METALS[6][3]]
        cyc = 1.8
        i = int(t / cyc) % 3
        u = (t % cyc) / cyc
        k = ease(u / 0.4)
        top = [ys[1], ys[2], ys[3]][i]
        ex, ey = 540, top + (ys[0] - top) * k
        d.ellipse([ex - 30, ey - 30, ex + 30, ey + 30], fill=(40, 120, 230), outline=NAVY, width=5)
        if k > 0.95:  # wavy photon heading out
            px0 = 600 + (u - 0.4) * 900
            pts = [(px0 + s, (ys[0] + top) / 2 + 26 * math.sin(s / 18)) for s in range(0, 220, 4)]
            d.line(pts, fill=cols[i], width=10)
        label(img, "light out", 800, 1250, cols[i], 46)

    def fireworks(self, img, t, dur):
        d = ImageDraw.Draw(img)
        bursts = [(300, 700, 0.0, 1), (760, 620, 0.5, 6), (540, 950, 1.0, 2), (250, 1150, 1.6, 5), (820, 1080, 2.1, 3)]
        for bx, by, t0, ci in bursts:
            u = (t - t0) % 2.6
            if u < 0:
                continue
            r = 220 * ease(u / 1.0)
            a = max(0.0, 1 - u / 2.2)
            col = METALS[ci][3]
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ld = ImageDraw.Draw(lay)
            for s in range(18):
                ang = 2 * math.pi * s / 18
                x, y = bx + r * math.cos(ang), by + r * math.sin(ang) + 30 * u * u
                ld.line([(bx + r * 0.6 * math.cos(ang), by + r * 0.6 * math.sin(ang) + 30 * u * u), (x, y)], fill=col + (int(255 * a),), width=8)
                ld.ellipse([x - 9, y - 9, x + 9, y + 9], fill=col + (int(255 * a),))
            img.alpha_composite(lay)


if __name__ == "__main__":
    main_cli(SCENES, Scenes(), respell={"P H D route": "P H D route"})
