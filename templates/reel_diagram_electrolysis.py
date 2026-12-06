"""Diagram explainer reel (style: one detailed labelled process diagram, gentle animation, zoom circles,
numbered callouts, equation footer) + Kokoro narration that walks through the numbered parts.
Topic: ELECTROLYSIS OF WATER. 1080x1920, 30 fps, sky background, -16 LUFS.
Chemistry: cathode (-) reduction 2H2O + 2e- -> H2 + 2OH-; anode (+) oxidation 2H2O -> O2 + 4H+ + 4e-;
overall 2H2O -> 2H2 + O2 (H2 volume = 2x O2). A dissolved electrolyte (e.g. Na2SO4) lets water conduct.
Usage: python3 reel_diagram_electrolysis.py out.mp4 | --preview out.mp4 t1 t2 ...
"""
import math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reel3d as R  # noqa: E402
from reel_bg import bg  # noqa: E402
from reel_explainer_ice import build_audio  # noqa: E402
from penguins import mascot  # noqa: E402

W, H, FPS = 1080, 1920, 30
NAVY, MINT, MINT_L = (19, 37, 74), (20, 150, 135), (166, 238, 216)
RED_L, BLUE_L, YEL_L, LAV_L = (255, 214, 214), (206, 228, 255), (255, 240, 190), (226, 218, 252)
WATER = (120, 185, 245)
ANTON, INTER = R.ANTON, R.INTER
O_COL, H_COL = (230, 70, 70), (210, 218, 232)


def F(name, size):
    return ImageFont.truetype(INTER + name if not name.endswith("ttf") else name, size)


def ease(t):
    return R.ease(max(0.0, min(1.0, t)))


# narration: (text, focus) ; focus = set of callout ids to highlight (0 = everything)
STEPS = [
    ("How do you split water into hydrogen and oxygen? With electricity.", {0}),
    ("A power supply pushes electrons into the negative electrode, called the cathode.", {1}),
    ("There, water molecules grab electrons and release bubbles of hydrogen gas.", {1, 3}),
    ("At the positive electrode, the anode, water gives up electrons and releases oxygen.", {2, 4}),
    ("Two water molecules make two hydrogen molecules but only one oxygen. So you get twice as much hydrogen.", {5}),
    ("A pinch of salt in the water helps it carry the current. Follow P H D route for more!", {6}),
]

# layout
TANK = (130, 820, 950, 1390)        # x0, y0, x1, y1
SURF = 880
CATH_X, ANOD_X = 330, 750
EL_TOP, EL_BOT = 760, 1300
PSU = (390, 640, 690, 750)
ZL, ZR, ZRAD = (240, 488), (840, 488), 150


def sphere(img, x, y, r, col):
    spr = R.sphere_sprite(col, max(4, int(r)))
    img.alpha_composite(spr, (int(x - spr.width / 2), int(y - spr.height / 2)))


def badge(d, x, y, n, col, scale=1.0):
    r = 24 * scale
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=(255, 255, 255), width=4)
    d.text((x, y + 1), str(n), font=F("Inter-ExtraBold.otf", int(28 * scale)), fill=(255, 255, 255), anchor="mm")


def callout(img, box, n, col, fill, lines, focus, t):
    """Rounded label with a numbered badge; pulses when focused, dims when another step is focused."""
    on = 0 in focus or n in focus
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = box
    a = 255 if on else 110
    if on and 0 not in focus:
        p = 6 + 4 * math.sin(t * 6)
        d.rounded_rectangle([x0 - p, y0 - p, x1 + p, y1 + p], 22, outline=MINT + (200,), width=6)
    d.rounded_rectangle(box, 18, fill=fill + (int(235 * a / 255),), outline=NAVY + (a,), width=3)
    yy = y0 + 12
    for k, (txt, size, bold) in enumerate(lines):
        f = F("Inter-ExtraBold.otf" if bold else "Inter-SemiBold.otf", size)
        d.text(((x0 + x1) / 2 + 14, yy), txt, font=f, fill=NAVY + (a,), anchor="ma")
        yy += int(size * 1.22)
    img.alpha_composite(lay)
    badge(ImageDraw.Draw(img), x0 + 4, y0 + 4, n, col if on else (170, 175, 190), 0.95)


class Diagram:
    def __init__(self):
        rng = random.Random(4)
        self.bub_c = [(rng.uniform(-30, 30), rng.uniform(0, 1), rng.uniform(5, 11)) for _ in range(28)]
        self.bub_a = [(rng.uniform(-30, 30), rng.uniform(0, 1), rng.uniform(6, 12)) for _ in range(14)]
        avoid = [(130, 1160, 320, 1270), (770, 1160, 950, 1270), (380, 980, 700, 1100), (400, 1270, 680, 1390),
                 (CATH_X - 80, 760, CATH_X + 80, 1320), (ANOD_X - 70, 760, ANOD_X + 70, 1320)]
        self.ions = []
        while len(self.ions) < 8:
            x, y = rng.uniform(TANK[0] + 50, TANK[2] - 50), rng.uniform(SURF + 50, TANK[3] - 50)
            if any(a - 40 < x < c + 40 and b - 40 < y < d_ + 40 for a, b, c, d_ in avoid):
                continue
            self.ions.append((x, y, ["Na⁺", "SO₄²⁻"][len(self.ions) % 2], rng.uniform(0, 6.28)))
        self.zl = [(0.0, -0.55), (0.34, 0.1), (0.67, 0.7)]
        self.zr = [(0.15, -0.5), (0.5, 0.15), (0.83, 0.75)]

    # ---------- parts ----------
    def header(self, img):
        d = ImageDraw.Draw(img)
        tf = ImageFont.truetype(ANTON, 112)
        t1, t2 = "ELECTROLYSIS", " OF WATER"
        w1, w2 = d.textlength(t1, font=tf), d.textlength(t2, font=tf)
        x = (W - w1 - w2) / 2
        d.rounded_rectangle([x - 16, 160, x + w1 + 12, 252], 18, fill=MINT_L)
        d.text((x, 120), t1, font=tf, fill=NAVY)
        d.text((x + w1, 120), t2, font=tf, fill=(30, 110, 200))
        sf = F("Inter-Bold.otf", 36)
        st = "Splitting H₂O into H₂ and O₂"
        d.rounded_rectangle([(W - d.textlength(st, font=sf)) / 2 - 26, 262, (W + d.textlength(st, font=sf)) / 2 + 26, 314], 26, fill=(255, 255, 255, 230), outline=NAVY, width=3)
        d.text((W / 2, 288), st, font=sf, fill=NAVY, anchor="mm")

    def tank(self, img, t, gas_k):
        x0, y0, x1, y1 = TANK
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        # water with gentle surface wave
        pts = [(x0 + 8, y1 - 8)]
        for x in range(int(x0 + 8), int(x1 - 7), 12):
            pts.append((x, SURF + 5 * math.sin(x / 60 + t * 2)))
        pts.append((x1 - 8, y1 - 8))
        d.polygon(pts, fill=WATER + (150,))
        # light streaks
        for k in range(5):
            xx = x0 + 120 + k * 160
            d.line([(xx, SURF + 30), (xx - 60, y1 - 30)], fill=(255, 255, 255, 40), width=18)
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img)
        # glass
        d.rounded_rectangle([x0, y0, x1, y1], 26, outline=NAVY, width=8)
        d.line([(x0 + 22, y0 + 30), (x0 + 22, y1 - 40)], fill=(255, 255, 255), width=8)
        # spectator ions drifting
        fi = F("Inter-Bold.otf", 24)
        for (ix, iy, lab, ph) in self.ions:
            xx = ix + 10 * math.sin(t * 0.8 + ph)
            yy = iy + 8 * math.cos(t * 0.6 + ph)
            col = (150, 110, 230) if lab == "Na⁺" else (240, 170, 60)
            d.ellipse([xx - 22, yy - 22, xx + 22, yy + 22], fill=col + (180,))
            d.text((xx, yy), lab, font=fi, fill=(255, 255, 255), anchor="mm")

    def electrodes_and_wires(self, img, t, focus):
        d = ImageDraw.Draw(img)
        # power supply
        x0, y0, x1, y1 = PSU
        d.rounded_rectangle([x0, y0, x1, y1], 18, fill=(90, 98, 118), outline=NAVY, width=6)
        d.rounded_rectangle([x0 + 20, y0 + 16, x1 - 20, y0 + 56], 10, fill=(40, 46, 60))
        d.text(((x0 + x1) / 2, y0 + 36), "DC POWER", font=F("Inter-ExtraBold.otf", 28), fill=(140, 240, 200), anchor="mm")
        d.ellipse([x0 + 30, y1 - 44, x0 + 66, y1 - 8], fill=(40, 40, 50)); d.text((x0 + 48, y1 - 27), "−", font=F("Inter-ExtraBold.otf", 30), fill=(255, 255, 255), anchor="mm")
        d.ellipse([x1 - 66, y1 - 44, x1 - 30, y1 - 8], fill=(220, 50, 50)); d.text((x1 - 48, y1 - 27), "+", font=F("Inter-ExtraBold.otf", 30), fill=(255, 255, 255), anchor="mm")
        # wires
        d.line([(x0 + 48, y1 - 10), (x0 + 48, y1 + 20), (CATH_X, y1 + 20), (CATH_X, EL_TOP)], fill=(30, 30, 40), width=9, joint="curve")
        d.line([(x1 - 48, y1 - 10), (x1 - 48, y1 + 20), (ANOD_X, y1 + 20), (ANOD_X, EL_TOP)], fill=(210, 40, 40), width=9, joint="curve")
        # electrons moving along the black wire toward cathode
        path = [(x0 + 48, y1 + 20), (CATH_X, y1 + 20), (CATH_X, EL_TOP + 40)]
        segs = [(path[0], path[1]), (path[1], path[2])]
        lens = [math.dist(*s) for s in segs]
        tot = sum(lens)
        for k in range(5):
            u = ((t * 160 + k * tot / 5) % tot)
            for (pa, pb), L in zip(segs, lens):
                if u <= L:
                    px, py = pa[0] + (pb[0] - pa[0]) * u / L, pa[1] + (pb[1] - pa[1]) * u / L
                    break
                u -= L
            d.ellipse([px - 10, py - 10, px + 10, py + 10], fill=(255, 210, 40), outline=NAVY, width=2)
        # electrodes (graphite/platinum plates)
        for x, lab in ((CATH_X, "−"), (ANOD_X, "+")):
            d.rounded_rectangle([x - 24, EL_TOP, x + 24, EL_BOT], 10, fill=(120, 126, 140), outline=NAVY, width=5)
            d.line([(x - 10, EL_TOP + 20), (x - 10, EL_BOT - 20)], fill=(170, 176, 190), width=6)

    def bubbles(self, img, t, gas_k):
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for x_el, bub, speed in ((CATH_X, self.bub_c, 0.55), (ANOD_X, self.bub_a, 0.5)):
            for (dx, ph, r) in bub:
                u = (t * speed + ph) % 1.0
                y = EL_BOT - 30 - u * (EL_BOT - 30 - SURF)
                x = x_el + dx + 6 * math.sin(u * 12 + ph * 6)
                if y < SURF + 4:
                    continue
                d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 150), outline=(255, 255, 255, 240), width=2)
        img.alpha_composite(lay)
        # gas labels rising above the surface
        d = ImageDraw.Draw(img)
        for x_el, lab, col in ((CATH_X, "H₂", (40, 110, 220)), (ANOD_X, "O₂", (220, 60, 60))):
            u = (t * 0.6) % 1.0
            y = SURF - 20 - u * 70
            a = int(255 * (1 - u))
            img2 = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(img2).text((x_el + 70, y), lab, font=F("Inter-ExtraBold.otf", 40), fill=col + (a,), anchor="mm")
            img.alpha_composite(img2)

    def zoom(self, img, centre, side, t, focus, nfocus):
        cx, cy = centre
        r = ZRAD
        on = 0 in focus or nfocus in focus
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(214, 236, 255, 255))
        # electrode surface inside the circle
        if side == "L":
            d.rectangle([cx + r * 0.45, cy - r, cx + r, cy + r], fill=(120, 126, 140, 255))
        else:
            d.rectangle([cx - r, cy - r, cx - r * 0.45, cy + r], fill=(120, 126, 140, 255))
        mask = Image.new("L", img.size, 0)
        ImageDraw.Draw(mask).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
        mol = Image.new("RGBA", img.size, (0, 0, 0, 0))
        # molecules: water drifts to the surface, reacts, product rises
        a = math.radians(104.5 / 2)
        for k, (ph, oy) in enumerate(self.zl if side == "L" else self.zr):
            u = (t * 0.35 + ph) % 1.0
            sgn = 1 if side == "L" else -1
            surface = cx + sgn * r * 0.45
            if u < 0.55:  # water approaches
                x = cx - sgn * r * 0.75 + (surface - sgn * 40 - (cx - sgn * r * 0.75)) * (u / 0.55)
                y = cy + oy * r * 0.6
                ox, oyy = x, y
                sphere(mol, ox, oyy, 22, O_COL)
                sphere(mol, ox - 22 * math.sin(a) * 1.3, oyy + 22, 14, H_COL)
                sphere(mol, ox + 22 * math.sin(a) * 1.3, oyy + 22, 14, H_COL)
            else:  # product rises along the surface
                v = (u - 0.55) / 0.45
                x = surface - sgn * 34
                y = cy + oy * r * 0.6 - v * r * 0.9
                if side == "L":
                    sphere(mol, x - 12, y, 14, H_COL); sphere(mol, x + 12, y, 14, H_COL)  # H2
                    ImageDraw.Draw(mol).ellipse([x - 9 - sgn * 60 * v, y + 40 - 8, x + 9 - sgn * 60 * v, y + 40 + 8], fill=(150, 110, 230, 255))  # OH- drifting away
                else:
                    sphere(mol, x - 16, y, 20, O_COL); sphere(mol, x + 16, y, 20, O_COL)  # O2
                    ImageDraw.Draw(mol).ellipse([x - 7 - sgn * 60 * v, y + 40 - 7, x + 7 - sgn * 60 * v, y + 40 + 7], fill=(255, 150, 60, 255))  # H+ drifting away
        # electrons hopping in/out of the surface
        md = ImageDraw.Draw(mol)
        for k in range(3):
            u = (t * 0.9 + k / 3) % 1.0
            sgn = 1 if side == "L" else -1
            ex = cx + sgn * (r * 0.75 - u * r * 0.42) if side == "L" else cx + sgn * (r * 0.33 + u * r * 0.42)
            ey = cy - r * 0.5 + k * r * 0.5
            md.ellipse([ex - 9, ey - 9, ex + 9, ey + 9], fill=(255, 210, 40, 255), outline=NAVY + (255,), width=2)
        lay.alpha_composite(mol)
        circ = Image.new("RGBA", img.size, (0, 0, 0, 0))
        circ.paste(lay, (0, 0), mask)
        if not on:
            circ.putalpha(circ.split()[3].point(lambda v: int(v * 0.45)))
        img.alpha_composite(circ)
        d = ImageDraw.Draw(img)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=NAVY, width=7)
        if on and 0 not in focus:
            p = 8 + 5 * math.sin(t * 6)
            d.ellipse([cx - r - p, cy - r - p, cx + r + p, cy + r + p], outline=MINT, width=6)
        # dashed pointer to the electrode
        ex = CATH_X if side == "L" else ANOD_X
        sx, sy = cx, cy + r
        for k in range(0, 14, 2):
            a0, a1 = k / 14, (k + 1) / 14
            d.line([(sx + (ex - sx) * a0, sy + (EL_TOP + 120 - sy) * a0), (sx + (ex - sx) * a1, sy + (EL_TOP + 120 - sy) * a1)], fill=NAVY, width=4)

    def footer(self, img, focus):
        d = ImageDraw.Draw(img)
        cells = [((60, 1430, 370, 1560), RED_L, "Cathode (−) · reduction", "2H₂O + 2e⁻ →", "H₂ + 2OH⁻", {1, 3}),
                 ((385, 1430, 695, 1560), BLUE_L, "Anode (+) · oxidation", "2H₂O →", "O₂ + 4H⁺ + 4e⁻", {2, 4}),
                 ((710, 1430, 1020, 1560), YEL_L, "Overall", "2H₂O →", "2H₂ + O₂", {5})]
        for box, col, head, l1, l2, ids in cells:
            on = 0 in focus or bool(ids & focus)
            a = 255 if on else 120
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ld = ImageDraw.Draw(lay)
            ld.rounded_rectangle(box, 16, fill=col + (a,), outline=NAVY + (a,), width=3)
            cx = (box[0] + box[2]) / 2
            ld.text((cx, box[1] + 16), head, font=F("Inter-Bold.otf", 22), fill=NAVY + (a,), anchor="ma")
            ld.text((cx, box[1] + 52), l1, font=F("Inter-ExtraBold.otf", 28), fill=NAVY + (a,), anchor="ma")
            ld.text((cx, box[1] + 88), l2, font=F("Inter-ExtraBold.otf", 28), fill=NAVY + (a,), anchor="ma")
            img.alpha_composite(lay)

    def ratio(self, img, t, focus):
        """Callout 5: H2 : O2 = 2 : 1 gas columns, filling."""
        on = 0 in focus or 5 in focus
        k = 0.5 + 0.5 * ease((t % 6) / 4) if on else 1.0
        d = ImageDraw.Draw(img)
        for x, frac, lab, col in ((470, 1.0, "H₂", (40, 110, 220)), (610, 0.5, "O₂", (220, 60, 60))):
            hh = 150 * frac * k
            d.rounded_rectangle([x - 34, 1380 - 150, x + 34, 1380], 14, outline=NAVY, width=4, fill=(255, 255, 255))
            d.rounded_rectangle([x - 30, 1376 - hh, x + 30, 1376], 12, fill=col)
            d.text((x, 1380 - 175), lab, font=F("Inter-ExtraBold.otf", 32), fill=NAVY, anchor="mm")

    def draw(self, t, focus):
        img = bg().copy() if not hasattr(self, "_bg") else self._bg.copy()
        self.header(img)
        self.tank(img, t, 1)
        self.electrodes_and_wires(img, t, focus)
        self.bubbles(img, t, 1)
        if 5 in focus:
            self.ratio(img, t, focus)
        self.zoom(img, ZL, "L", t, focus, 3)
        self.zoom(img, ZR, "R", t, focus, 4)
        # callouts
        callout(img, (40, 300 + 40, 300, 300 + 40 + 64), 1, (220, 60, 80), RED_L, [("Cathode (−)", 26, True), ("gains electrons", 22, False)], focus, t) if False else None
        callout(img, (60, 650, 300, 740), 1, (220, 60, 80), RED_L, [("Cathode (−)", 27, True), ("water gains e⁻", 22, False)], focus, t)
        callout(img, (780, 650, 1020, 740), 2, (40, 110, 220), BLUE_L, [("Anode (+)", 27, True), ("water loses e⁻", 22, False)], focus, t)
        callout(img, (150, 1180, 300, 1250), 3, (220, 60, 80), RED_L, [("H₂ gas", 28, True)], focus, t)
        callout(img, (790, 1180, 930, 1250), 4, (40, 110, 220), BLUE_L, [("O₂ gas", 28, True)], focus, t)
        callout(img, (420, 1290, 660, 1370), 5, (230, 160, 30), YEL_L, [("H₂ : O₂", 26, True), ("= 2 : 1", 24, True)], focus, t) if 5 not in focus else None
        callout(img, (400, 1000, 680, 1080), 6, (120, 80, 200), LAV_L, [("Electrolyte", 26, True), ("salt ions carry current", 20, False)], focus, t)
        self.footer(img, focus)
        return img


def caption(img, text, a):
    d = ImageDraw.Draw(img)
    f = F("Inter-Bold.otf", 40)
    lines, cur = [], ""
    for w_ in text.split():
        tt = (cur + " " + w_).strip()
        if d.textlength(tt, font=f) <= W - 200 or not cur:
            cur = tt
        else:
            lines.append(cur); cur = w_
    lines.append(cur)
    hgt = len(lines) * 54 + 36
    y = 1700 - hgt / 2
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle([70, y, W - 70, y + hgt], 28, fill=(255, 255, 255, int(245 * a)), outline=NAVY + (int(255 * a),), width=4)
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    for k, ln in enumerate(lines):
        d.text((W / 2, y + 18 + k * 54), ln, font=f, fill=NAVY + (int(255 * a),), anchor="ma")


def main(out_path, preview=None):
    texts = [s[0] for s in STEPS]
    wavs = R.kokoro_lines([tx.replace("P H D route", "P H D route") for tx in texts], "af_heart", 1.0, out_path)
    if wavs is None:
        raise SystemExit("Kokoro not available: run templates/setup_kokoro.sh first")
    durs = [float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", w]).decode()) for w in wavs]
    seg = [d + 0.55 for d in durs]
    seg[-1] += 2.0
    starts, acc = [], 0.4
    for L in seg:
        starts.append(acc); acc += L
    total = acc
    print("segments", [round(x, 1) for x in seg], "total", round(total, 1))
    D = Diagram()
    D._bg = bg()

    def frame(tg):
        si = 0
        while si < len(starts) - 1 and tg >= starts[si + 1]:
            si += 1
        focus = STEPS[si][1] if tg >= starts[0] else {0}
        img = D.draw(tg, focus)
        if tg >= starts[0] - 0.1:
            caption(img, STEPS[si][0].replace("P H D route", "@phd.route_"), 1.0)
        if si == len(STEPS) - 1 and tg > total - 2.4:
            a = ease((tg - (total - 2.4)) / 0.4)
            m = mascot("happy", "none")
            m = m.resize((int(m.width * 0.42), int(m.height * 0.42)), Image.LANCZOS)
            m.putalpha(m.split()[3].point(lambda v: int(v * a)))
            img.alpha_composite(m, (W - m.width - 30, 1590 - m.height))
        d = ImageDraw.Draw(img)
        d.text((W / 2, H - 100), "@phd.route_", font=F("Inter-Bold.otf", 34), fill=NAVY + (180,), anchor="mm")
        return img.convert("RGB")

    if preview:
        for tg in preview:
            frame(tg).save(f"/tmp/elec_{tg}.jpg", quality=88)
        for w in wavs:
            os.remove(w)
        return
    tmp_v = out_path[:-4] + ".v.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp_v], stdin=subprocess.PIPE)
    for fi in range(int(total * FPS)):
        p.stdin.write(frame(fi / FPS).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    audio = build_audio(out_path, total, starts, wavs)
    final_tmp = out_path[:-4] + ".final.tmp.mp4"
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp_v, "-i", audio, "-c:v", "copy", "-af", "apad", "-c:a", "aac", "-b:a", "160k",
                           "-t", f"{total:.2f}", "-movflags", "+faststart", final_tmp])
    os.replace(final_tmp, out_path)
    for f_ in [tmp_v, audio, out_path + ".music.wav"] + wavs:
        if os.path.exists(f_):
            os.remove(f_)
    print("ok", out_path, round(total, 1), "s")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--preview":
        main(sys.argv[2], preview=[float(x) for x in sys.argv[3:]])
    else:
        main(sys.argv[1])
