"""Lab Notes series, part 1 (FT-IR): "Acetone or ethanol?" - notebook-style labelled reel that draws itself.
Look: Template 2 notebook paper in 9:16, Kalam handwriting (Google Fonts, OFL). Runner: reel_story.py.
Curves are simplified sketches; band positions follow OpenStax Organic Chemistry 12.7 and published liquid spectra.
Usage: reel_notes_ftir.py out.mp4 | --preview out.mp4 0.3 0.9"""
import math, os, sys
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.environ.get("PHD_TEMPLATES", os.path.dirname(os.path.abspath(__file__))))
import reel_story as S  # noqa: E402
from reel_story import W, H, ease  # noqa: E402

STEPS = ["One is acetone, one is ethanol. Infrared light can tell them apart.",
         "Bonds act like tiny springs. Different bonds absorb different infrared frequencies.",
         "F T I R sends infrared through a sample. Each dip is light the bonds absorbed.",
         "A has a strong, sharp dip near 1715. That's C double bond O. So A is acetone.",
         "B has a strong, wide dip near 3300. That's O H. So B is ethanol.",
         "Now you try. Pure acetic acid: O H, C double bond O, or both?"]
SUB = [("F T I R", "FT-IR"), ("C double bond O", "C=O"), ("O H", "O–H")]
_cap = S.caption


def caption(img, text, y=1615):
    for a, b in SUB: text = text.replace(a, b)
    _cap(img, text, y)


S.caption = caption
K = "/usr/share/fonts/truetype/google-fonts/ofl/kalam/Kalam-"
RED, INK, BLUE, GREEN = (214, 40, 40), (31, 42, 122), (39, 66, 201), (10, 125, 90)


@lru_cache(None)
def f(s, b=True): return ImageFont.truetype(K + ("Bold" if b else "Regular") + ".ttf", s)


def txt(d, x, y, s, size, col=INK, p=1.0, bold=True, anchor="l"):
    """Handwritten text written on by fraction p; ^{..} is superscript."""
    parts, rest = [], s
    while "^{" in rest:
        a, r = rest.split("^{", 1); b, rest = r.split("}", 1); parts += [(a, 0), (b, 1)]
    parts.append((rest, 0)); fs = [f(size, bold), f(int(size * .62), bold)]
    w = sum(d.textlength(a, font=fs[k]) for a, k in parts)
    if anchor == "m": x -= w / 2
    n = int(round(sum(len(a) for a, _ in parts) * max(0, min(1, p))))
    for a, k in parts:
        a = a[:n]; n -= len(a)
        d.text((x, y - (size * .30 if k else 0)), a, font=fs[k], fill=col, anchor="ls"); x += d.textlength(a, font=fs[k])
    return w


def poly(d, pts, col, w, p=1.0):
    n = max(2, int(len(pts) * max(0, min(1, p)))); d.line(pts[:n], fill=col, width=w, joint="curve")


def box(d, x0, y0, x1, y1, col, w=5, fill=None):
    d.rounded_rectangle([x0, y0, x1, y1], 18, outline=col, width=w, fill=fill)


def arrow(d, x0, y0, x1, y1, col, w=6, both=False):
    a = math.atan2(y1 - y0, x1 - x0); d.line([(x0, y0), (x1, y1)], fill=col, width=w)
    for x, y, b in ((x1, y1, a),) + (((x0, y0, a + math.pi),) if both else ()):
        d.polygon([(x + 8 * math.cos(b), y + 8 * math.sin(b))] + [(x - 22 * math.cos(b + s), y - 22 * math.sin(b + s)) for s in (.5, -.5)], fill=col)


def paper():
    im = Image.new("RGBA", (W, H), (238, 241, 251)); d = ImageDraw.Draw(im)
    for y in range(150, H, 62): d.line([(0, y), (W, y)], fill=(199, 210, 240), width=2)
    d.line([(74, 0), (74, H)], fill=(228, 106, 106), width=4)
    for y in range(80, H, 140):
        d.ellipse([-24, y - 18, 26, y + 18], fill="white", outline=(154, 163, 191), width=2); d.arc([-8, y - 26, 38, y + 26], 250, 110, fill=(26, 26, 26), width=6)
    a, b, c = "Acetone", " or ", "ethanol?"; fo = f(92); ws = [d.textlength(q, font=fo) for q in (a, b, c)]; x = (W + 40 - sum(ws)) / 2
    box(d, x - 34, 172, x + sum(ws) + 34, 312, RED, 5); box(d, x - 24, 182, x + sum(ws) + 24, 302, RED, 2)
    for q, w, col in zip((a, b, c), ws, (RED, INK, BLUE)): d.text((x, 272), q, font=fo, fill=col, anchor="ls"); x += w
    txt(d, 560, 140, "Lab Notes 1: FT-IR", 42, INK, anchor="m")
    return im


BASE = paper()
# band: centre cm-1, depth, half width (Gaussian). Simplified liquid-phase sketch.
ACETONE = [(3005, .07, 28), (2925, .06, 30), (1715, .86, 24), (1420, .30, 24), (1363, .56, 18), (1222, .62, 20), (1092, .22, 18), (902, .10, 16), (530, .36, 16)]
ETHANOL = [(3330, .70, 150), (2974, .52, 24), (2895, .36, 34), (1450, .22, 30), (1380, .28, 24), (1090, .52, 20), (1048, .80, 20), (880, .42, 16), (650, .20, 90)]


def curve(b, v): return .95 * math.prod(1 - a * math.exp(-((v - c) / w) ** 2) for c, a, w in b)


def panel(d, y0, h, name, bands, p, col=BLUE, glow=None, gp=0):
    """Transmittance vs wavenumber, 4000 to 500 left to right. Returns x(v), y(T)."""
    x0, x1 = 175, 1000; X = lambda v: x0 + (4000 - v) / 3500 * (x1 - x0); Y = lambda T: y0 + h - T * h
    if glow and gp > 0:
        a, b = X(glow[0]), X(glow[1]); d.rectangle([a, y0 + 4, b, y0 + 4 + (h - 8) * gp], fill=(255, 226, 120))
    d.line([(x0, y0 - 8), (x0, y0 + h), (x1 + 8, y0 + h)], fill=INK, width=5)
    for v in (4000, 3000, 2000, 1000):
        d.line([(X(v), y0 + h), (X(v), y0 + h + 12)], fill=INK, width=4); txt(d, X(v), y0 + h + 46, str(v), 32, INK, bold=False, anchor="m")
    txt(d, 755, y0 + h + 84, "wavenumber (cm^{-1})", 32, INK, bold=False, anchor="m")
    txt(d, x0, y0 + h + 84, "simplified sketch", 32, (90, 100, 150), bold=False)
    lab = Image.new("RGBA", (int(h), 50)); txt(ImageDraw.Draw(lab), h / 2, 36, "light through", 32, INK, bold=False, anchor="m")
    d._image.alpha_composite(lab.rotate(90, expand=True), (112, int(y0)))
    pts = [(X(v), Y(curve(bands, v))) for v in range(4000, 499, -5)]; poly(d, pts, col, 6, p)
    if 0 < p < 1:
        x, y = pts[min(len(pts) - 1, int(len(pts) * p))]; d.polygon([(x, y), (x + 14, y - 34), (x + 74, y - 94), (x + 94, y - 74), (x + 34, y - 14)], fill=(255, 196, 60), outline=INK)
    if name:
        d.ellipse([x0 + 14, y0 + h - 84, x0 + 80, y0 + h - 18], fill=RED); txt(d, x0 + 47, y0 + h - 32, name, 48, "white", anchor="m")
    return X, Y


def vial(d, cx, y, name, tg, s=1.0, glow=0):
    w, h = 105 * s, 330 * s
    d.rounded_rectangle([cx - w, y + 60 * s, cx + w, y + h], int(34 * s), fill=(255, 255, 255), outline=INK, width=6)
    lv = y + 140 * s; pts = [(cx - w + 8 + k * (2 * w - 16) / 24, lv + 5 * s * math.sin(tg * 3 + k * .5)) for k in range(25)]
    d.polygon(pts + [(cx + w - 8, y + h - 30 * s), (cx + w - 28 * s, y + h - 8), (cx - w + 28 * s, y + h - 8), (cx - w + 8, y + h - 30 * s)], fill=(205, 232, 250))
    d.rounded_rectangle([cx - 62 * s, y, cx + 62 * s, y + 62 * s], 10, fill=(120, 134, 170), outline=INK, width=6)
    r = 48 * s; cy = y + 235 * s; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED); txt(d, cx, cy + 25 * s, name, int(72 * s), "white", anchor="m")


def wave(d, x0, x1, y, tg, amp=20, col=RED):
    if x1 - x0 < 12: return
    d.line([(x, y + amp * math.sin(x / 15 - tg * 9)) for x in range(int(x0), int(x1), 4)], fill=col, width=7, joint="curve")


def spring(d, x0, x1, y, col, n=7, amp=20, w=7):
    p = [(x0, y)] + [(x0 + (x1 - x0) * (k + .5) / (2 * n), y + (amp if k % 2 else -amp)) for k in range(2 * n)] + [(x1, y)]; d.line(p, fill=col, width=w, joint="curve")


def atom(d, x, y, s, col, r=56):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=INK, width=5); txt(d, x, y + r * .38, s, int(r * 1.15), "white" if col != (255, 255, 255) else INK, anchor="m")


CC, OC, HC = (70, 76, 92), (226, 60, 60), (255, 255, 255)


def bond(d, a, b, n=1, col=INK, w=7):
    t = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2
    for o in ((0,) if n == 1 else (-9, 9)): d.line([(a[0] + o * math.cos(t), a[1] + o * math.sin(t)), (b[0] + o * math.cos(t), b[1] + o * math.sin(t))], fill=col, width=w)


def acetone(d, x, y, tg):
    o = 6 * math.sin(tg * 9); g = [(x - 150, y + 72), (x + 150, y + 72)]
    d.ellipse([x - 62, y - 175, x + 62, y + 52], fill=(255, 226, 120))
    for q in g: bond(d, (x, y), q)
    bond(d, (x, y), (x, y - 118 + o), 2, RED, 8)
    for cx, cy, s, c in ((x, y, "C", INK), (x, y - 124 + o, "O", RED)): d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=(255, 226, 120)); txt(d, cx, cy + 22, s, 62, c, anchor="m")
    for (gx, gy), s in zip(g, ("H3C", "CH3")):
        d.rectangle([gx - 62, gy - 34, gx + 62, gy + 34], fill=(238, 241, 251)); w = 100; xx = gx - w / 2
        for ch in s:
            sub = ch == "3"; d.text((xx, gy + 20 + (12 if sub else 0)), ch, font=f(36 if sub else 56), fill=INK, anchor="ls"); xx += d.textlength(ch, font=f(36 if sub else 56))


def draw(img, i, t, dur, tg):
    img.paste(BASE); d = ImageDraw.Draw(img); u = t / dur
    if i == 0:
        for cx, n in ((330, "A"), (790, "B")): vial(d, cx, 540, n, tg, 1.35)
        q = .35 + .65 * ease(u / .3); txt(d, 560, 430, "They look exactly the same", 58, INK, max(q, .99), anchor="m")
        for cx in (330, 790): txt(d, cx, 1080, "?", 110, RED, anchor="m")
        g = ease((u - .52) / .2)
        if g > 0:
            wave(d, 110, 110 + 900 * g, 1200, tg); txt(d, 560, 1330, "infrared light", 60, RED, (u - .55) / .2, anchor="m")
            txt(d, 560, 1410, "invisible to us, but bonds absorb it", 46, INK, (u - .68) / .22, False, anchor="m")
    if i == 1:
        txt(d, 560, 420, "Bonds = tiny springs", 66, RED, u / .15, anchor="m")
        a = 1 if u > .12 else 0; o1 = 24 * math.sin(tg * 6.5) * a; o2 = 24 * math.sin(tg * 12.5) * a  # O-H vibrates about twice as fast as C=O
        for dy in (-24, 24): spring(d, 410, 710 + o1, 620 + dy, INK, 7, 14, 6)
        atom(d, 380, 620, "C", CC, 74); atom(d, 740 + o1, 620, "O", OC, 74); arrow(d, 670, 505, 820, 505, RED, both=True)
        spring(d, 410, 710 + o2, 1070, INK, 7, 24, 7); atom(d, 380, 1070, "O", OC, 74); atom(d, 740 + o2, 1070, "H", HC, 54); arrow(d, 670, 965, 820, 965, RED, both=True)
        if u > .4:
            txt(d, 200, 780, "C=O absorbs near 1715 cm^{-1}", 54, INK, (u - .4) / .22)
        if u > .62:
            txt(d, 200, 1220, "O–H absorbs near 3300 cm^{-1}", 54, INK, (u - .62) / .22)
        if u > .84: txt(d, 230, 1345, "higher number = faster vibration", 46, RED, (u - .84) / .12)
    if i == 2:
        for k, (x, s) in enumerate(((205, "IR source"), (455, "mirrors"), (705, "thin film"), (930, "detector"))):
            txt(d, x, 660, s, 42, INK, (u - .03 - .05 * k) / .08, anchor="m")
        g = ease((u - .08) / .3); wave(d, 250, 250 + 600 * g, 510, tg, 16)
        d.ellipse([150, 455, 260, 565], fill=(255, 150, 60), outline=INK, width=6)
        for k in range(8): b = k * math.pi / 4 + tg; d.line([(205 + 64 * math.cos(b), 510 + 64 * math.sin(b)), (205 + 82 * math.cos(b), 510 + 82 * math.sin(b))], fill=(230, 110, 30), width=6)
        box(d, 375, 425, 535, 595, INK, 6, (250, 251, 255)); d.line([(420, 550), (490, 480)], fill=BLUE, width=9); d.line([(420, 445), (490, 445)], fill=INK, width=10)
        m = 506 + 10 * math.sin(tg * 3); d.line([(m, 480), (m, 550)], fill=INK, width=10)
        d.line([(395, 515), (m - 8, 515)], fill=RED, width=5); d.line([(455, 515), (455, 452)], fill=RED, width=5); d.line([(455, 515), (455, 588)], fill=RED, width=5)
        d.rectangle([690, 430, 720, 590], fill=(150, 205, 245))
        for x in (662, 720): d.rectangle([x, 415, x + 28, 605], fill=(226, 238, 250), outline=INK, width=5)
        d.ellipse([681, 360, 729, 408], fill=RED); txt(d, 705, 397, "A", 36, "white", anchor="m"); box(d, 860, 450, 1000, 570, INK, 6, (31, 42, 122)); d.ellipse([885, 475, 935, 545], fill=(255, 226, 120)); txt(d, 966, 528, "IR", 40, "white", anchor="m")
        X, Y = panel(d, 850, 430, "A", ACETONE, (u - .26) / .5)
        if u > .74:
            arrow(d, 560, 1130, X(1715) - 22, Y(.22), RED); txt(d, 232, 1105, "dip = light", 50, RED, (u - .74) / .1); txt(d, 232, 1160, "absorbed", 50, RED, (u - .82) / .08)
        if u > .5: txt(d, 560, 1450, "A Fourier transform (the FT) draws this", 44, INK, (u - .5) / .2, False, anchor="m")
    if i == 3:
        X, Y = panel(d, 400, 430, "A", ACETONE, 1, glow=(1790, 1640), gp=ease((u - .12) / .12))
        if u > .3: txt(d, 262, 610, "sharp, 1715", 54, RED, (u - .3) / .12); arrow(d, 560, 595, X(1715) - 22, Y(.45), RED)
        if u > .36:
            acetone(d, 325, 1250, tg); txt(d, 540, 1160, "C=O found", 60, RED, (u - .42) / .12)
        if u > .78:
            box(d, 565, 1210, 1010, 1340, GREEN, 7, (226, 246, 236)); txt(d, 788, 1300, "A = acetone", 68, GREEN, anchor="m")
    if i == 4:
        X, Y = panel(d, 400, 290, "A", ACETONE, 1); txt(d, 262, 580, "acetone", 50, GREEN)
        X, Y = panel(d, 860, 390, "B", ETHANOL, u / .26, glow=(3620, 3040), gp=ease((u - .26) / .12))
        if u > .34: txt(d, 545, 1100, "wide, 3300", 50, RED, (u - .34) / .12); arrow(d, 535, 1084, X(3330) + 66, Y(.42), RED)
        if u > .52: txt(d, 545, 1165, "= O–H bond", 50, RED, (u - .52) / .1)
        if u > .78: box(d, 330, 1358, 790, 1470, GREEN, 7, (226, 246, 236)); txt(d, 560, 1436, "B = ethanol", 68, GREEN, anchor="m")
    if i == 5:
        def mini(y, bands, lo, hi, p):
            x0 = 160; w = 330; h = 230; d.line([(x0, y), (x0, y + h), (x0 + w, y + h)], fill=INK, width=5)
            poly(d, [(x0 + 6 + k * (w - 12) / 120, y + h - curve(bands, hi - k * (hi - lo) / 120) * h) for k in range(121)], BLUE, 8, p)
        txt(d, 560, 420, "How to read it", 68, RED, .3 + u / .06, anchor="m")
        mini(480, [ETHANOL[0]], 2650, 4000, u / .15); txt(d, 550, 580, "WIDE near 3300", 58, INK, u / .15); txt(d, 550, 665, "= O–H", 72, RED, (u - .1) / .08)
        if u > .24: mini(800, [ACETONE[2]], 1040, 2390, (u - .24) / .12); txt(d, 550, 900, "SHARP near 1715", 58, INK, (u - .24) / .12); txt(d, 550, 985, "= C=O", 72, RED, (u - .34) / .08)
        if u > .52:
            box(d, 130, 1110, 1000, 1470, RED, 6, (255, 250, 225)); txt(d, 565, 1195, "Your turn: acetic acid", 64, INK, (u - .52) / .12, anchor="m")
            for (x, s, c), q in zip(((265, "O–H", BLUE), (490, "C=O", RED), (745, "both", GREEN)), (.68, .74, .8)):
                if u > q: w = d.textlength(s, font=f(64)) / 2 + 34; box(d, x - w, 1255, x + w, 1365, c, 6, (255, 255, 255)); txt(d, x, 1332, s, 64, c, anchor="m")
            if u > .84: txt(d, 565, 1438, "answer in the comments", 46, INK, (u - .84) / .1, False, anchor="m")


if __name__ == "__main__": S.cli(STEPS, draw)
