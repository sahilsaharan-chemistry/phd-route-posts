"""60-second explainer reel: DIAMOND vs GRAPHITE — same carbon, why so different?
(1080x1920, 30 fps, Kokoro af_heart narration, ducked ambient music, -16 LUFS, burnt-in captions).
Built on templates/reel3d.py helpers; format copied from reel_explainer_ice.py.

Scenes (each timed to its narration line):
 1 hook        diamond lattice and graphite stack rotating side by side, "C" between them
 2 everyday    pencil leaving a grey trail vs a diamond scratching glass
 3 diamond     rotating diamond network (a = 3.567 A, C-C 1.54 A), one tetrahedron highlighted
 4 graphite    three ABAB graphite sheets (C-C 1.42 A, 3.35 A apart), weak dashed links, top sheet slides
 5 numbers     Mohs scale bar: graphite 1-2 vs diamond 10, plus 0.142 nm vs 0.335 nm spacing diagram
 6 matters     cutting tools vs pencils/lubricants; end card with mascot and @phd.route_
Sources: IAEA graphite knowledge base (structure), Physics Factbook (hypertextbook.com), LibreTexts Mineralogy
(Mohs: graphite 1-2, diamond 10), Britannica (Mohs scale).
"""
import math, os, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reel3d as R  # noqa: E402
from penguins import mascot  # noqa: E402

W, H, FPS = 1080, 1920, 30
INTER, ANTON = R.INTER, R.ANTON
LIME, MINT = R.LIME, R.MINT
ICE_BLUE = (120, 200, 255)
DIA = (165, 215, 255)     # diamond carbon (light, so it reads on the dark background)
GRA = (150, 156, 172)     # graphite carbon
R.COLORS["Cd"], R.COLORS["Cg"], R.COLORS["Ch"] = DIA, GRA, LIME
R.RADII["Cd"] = R.RADII["Cg"] = R.RADII["Ch"] = 0.36
TOPIC = "DIAMOND vs GRAPHITE"

SCENES = [
    ("hook", "SAME ATOMS?!", "Diamond and graphite are both pure carbon. So why is one super hard, and the other soft enough for pencils?"),
    ("everyday", "SOFT vs HARD", "Graphite rubs off onto paper, but diamond can scratch glass. The difference isn't the atoms. It's how they're connected."),
    ("diamond", "DIAMOND: 3D NETWORK", "In diamond, every carbon bonds to four others in a tetrahedron, building one giant, rigid network of strong covalent bonds."),
    ("graphite", "GRAPHITE: STACKED SHEETS", "In graphite, each carbon bonds to just three neighbours, making flat hexagonal sheets. Only weak forces hold the sheets together, so they slide."),
    ("numbers", "HARDNESS: 10 vs 1–2", "On the Mohs hardness scale, diamond scores ten, the very top. Graphite scores one to two, and its sheets sit over twice as far apart as its bonded atoms."),
    ("matters", "WHY IT MATTERS", "Structure decides properties: diamond tips cut glass and stone, while graphite makes pencils and lubricants. Follow P H D route for more."),
]
RESPELL = {"P H D route": "P H D route", "Mohs": "Moes"}


# ---------------- geometry ----------------
def prune(pos, maxd, minb=2):
    """Drop dangling atoms (fewer than minb bonds) repeatedly; return atoms + bonds."""
    pos = np.array(pos)
    while True:
        D = np.linalg.norm(pos[:, None] - pos[None], axis=2)
        nb = ((D < maxd) & (D > 0.1)).sum(1)
        keep = nb >= minb
        if keep.all():
            break
        pos = pos[keep]
    bonds = [(i, j) for i in range(len(pos)) for j in range(i + 1, len(pos)) if D[i, j] < maxd]
    return pos, bonds


def diamond_lattice(radius=4.9):
    """Diamond cubic, a = 3.567 A (nearest C-C = a*sqrt(3)/4 = 1.545 A), cut to a sphere."""
    a = 3.567
    basis = [(0, 0, 0), (0, .5, .5), (.5, 0, .5), (.5, .5, 0), (.25, .25, .25), (.25, .75, .75), (.75, .25, .75), (.75, .75, .25)]
    pts = []
    for i in range(-2, 2):
        for j in range(-2, 2):
            for k in range(-2, 2):
                for b in basis:
                    p = (np.array(b) + (i, j, k)) * a - a * 0.125  # centre on a bond midpoint region
                    if np.linalg.norm(p) < radius:
                        pts.append(p)
    pos, bonds = prune(pts, 1.7)
    pos -= pos.mean(axis=0)
    return pos, bonds


def graphite_stack(radius=5.2, layers=3):
    """ABAB graphite: hexagonal sheets (C-C 1.42 A) 3.35 A apart. Returns layer index per atom.
    Sheet plane = x/z, stacking along -y (screen up)."""
    a = 1.42
    sheet = []
    for i in range(-6, 7):
        for j in range(-6, 7):
            x0 = i * 1.5 * a
            y0 = j * math.sqrt(3) * a + (i % 2) * math.sqrt(3) / 2 * a
            for dx in (0, a):
                p = np.array([x0 + dx, y0])
                if all(np.linalg.norm(p - q) > 0.3 for q in sheet):
                    sheet.append(p)
    sheet = np.array(sheet)
    pos, lay = [], []
    for L in range(layers):
        shift = np.array([a, 0]) if L % 2 else np.array([0, 0])   # B layer offset by one C-C vector
        for p in sheet + shift:
            if np.hypot(*p) < radius:
                pos.append([p[0], (L - (layers - 1) / 2) * -3.35, p[1]])
                lay.append(L)
    pos = np.array(pos); lay = np.array(lay)
    # prune dangling within each sheet
    keep = np.ones(len(pos), bool)
    for _ in range(4):
        for i in range(len(pos)):
            if not keep[i]:
                continue
            same = (lay == lay[i]) & keep
            dd = np.linalg.norm(pos[same] - pos[i], axis=1)
            if ((dd < 1.6) & (dd > 0.1)).sum() < 2:
                keep[i] = False
    pos, lay = pos[keep], lay[keep]
    bonds = [(i, j) for i in range(len(pos)) for j in range(i + 1, len(pos)) if lay[i] == lay[j] and np.linalg.norm(pos[i] - pos[j]) < 1.6]
    weak = [(i, j) for i in range(len(pos)) for j in range(i + 1, len(pos))
            if abs(lay[i] - lay[j]) == 1 and np.hypot(pos[i, 0] - pos[j, 0], pos[i, 2] - pos[j, 2]) < 0.2 and np.hypot(pos[i, 0], pos[i, 2]) < 3.6]
    return pos, bonds, weak, lay


# ---------------- drawing helpers ----------------
def project(P, scale, cx, cy, extent):
    f = 9.0 / (9.0 - P[:, 2] / extent * 3.0)
    return cx + P[:, 0] * scale * f, cy + P[:, 1] * scale * f, f


def draw_atoms(img, pos, els, scale, cx, cy, bonds=(), hbonds=(), size=1.0):
    extent = max(1.0, np.max(np.linalg.norm(pos - pos.mean(axis=0), axis=1)))
    sx, sy, f = project(pos, scale, cx, cy, extent)
    z = pos[:, 2]
    zmin, zmax = z.min(), z.max() + 1e-6
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i, j in hbonds:  # dashed hydrogen bonds
        n = 9
        for k in range(n):
            if k % 2:
                continue
            t0, t1 = k / n, (k + 1) / n
            d.line([(sx[i] + (sx[j] - sx[i]) * t0, sy[i] + (sy[j] - sy[i]) * t0), (sx[i] + (sx[j] - sx[i]) * t1, sy[i] + (sy[j] - sy[i]) * t1)],
                   fill=ICE_BLUE + (200,), width=5)
    for i, j in bonds:
        zz = ((z[i] + z[j]) / 2 - zmin) / (zmax - zmin)
        cval = int(150 + 90 * zz)
        d.line([(sx[i], sy[i]), (sx[j], sy[j])], fill=(cval, cval, min(255, cval + 20), 255), width=int(7 + 5 * zz))
    img.alpha_composite(lay)
    for k in np.argsort(z):
        el = els[k]
        r = int(R.RADII.get(el, 0.35) * scale * f[k] * 0.55 * size) + 3
        zz = (z[k] - zmin) / (zmax - zmin)
        col = tuple(int(v * (0.78 + 0.22 * zz)) for v in R.COLORS.get(el, (170, 140, 230)))
        spr = R.sphere_sprite(col, max(5, r))
        img.alpha_composite(spr, (int(sx[k] - spr.width / 2), int(sy[k] - spr.height / 2)))


def ease(t):
    return R.ease(t)


def header(img, kicker_text, title, a):
    d = ImageDraw.Draw(img)
    kf = ImageFont.truetype(INTER + "Inter-Bold.otf", 38)
    kw = d.textlength(kicker_text, font=kf)
    d.rounded_rectangle([(W - kw) / 2 - 28, 150, (W + kw) / 2 + 28, 212], radius=31, fill=MINT + (int(230 * a),))
    d.text(((W - kw) / 2, 160), kicker_text, font=kf, fill=(255, 255, 255, int(255 * a)))
    size = 112
    tf = ImageFont.truetype(ANTON, size)
    while d.textlength(title, font=tf) > W - 100:
        size -= 6; tf = ImageFont.truetype(ANTON, size)
    d.text(((W - d.textlength(title, font=tf)) / 2, 240 - (1 - a) * 30), title, font=tf, fill=(255, 255, 255, int(255 * a)))


def caption(img, text, a):
    """Burnt-in subtitle box near the bottom (helps reach: most people watch muted)."""
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(INTER + "Inter-Bold.otf", 46)
    lines, cur = [], ""
    for w_ in text.split():
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) <= W - 200 or not cur:
            cur = t
        else:
            lines.append(cur); cur = w_
    lines.append(cur)
    hgt = len(lines) * 60 + 40
    y = 1540 - hgt / 2
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([70, y, W - 70, y + hgt], radius=26, fill=(0, 0, 0, int(150 * a)))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    for k, ln in enumerate(lines):
        d.text(((W - d.textlength(ln, font=f)) / 2, y + 20 + k * 60), ln, font=f, fill=(255, 255, 255, int(255 * a)))


def label(img, text, x, y, color=LIME, size=44, a=1.0):
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(INTER + "Inter-Bold.otf", size)
    d.text((x - d.textlength(text, font=f) / 2, y), text, font=f, fill=color + (int(255 * a),))


# ---------------- scenes ----------------
def pencil(d, x, y, ang=-0.6, L=330):
    """Simple pencil whose tip is at (x, y), body pointing up-right."""
    ux, uy = math.cos(ang), math.sin(ang)
    px, py = -uy, ux
    w = 26
    tip = (x, y)
    c0 = (x + ux * 60, y + uy * 60)
    c1 = (x + ux * L, y + uy * L)
    d.polygon([tip, (c0[0] + px * w, c0[1] + py * w), (c0[0] - px * w, c0[1] - py * w)], fill=(235, 200, 150, 255))
    d.polygon([tip, (x + ux * 22 + px * 9, y + uy * 22 + py * 9), (x + ux * 22 - px * 9, y + uy * 22 - py * 9)], fill=(60, 64, 76, 255))
    d.polygon([(c0[0] + px * w, c0[1] + py * w), (c1[0] + px * w, c1[1] + py * w), (c1[0] - px * w, c1[1] - py * w), (c0[0] - px * w, c0[1] - py * w)], fill=(255, 196, 40, 255))
    e = (c1[0] + ux * 40, c1[1] + uy * 40)
    d.polygon([(c1[0] + px * w, c1[1] + py * w), (e[0] + px * w, e[1] + py * w), (e[0] - px * w, e[1] - py * w), (c1[0] - px * w, c1[1] - py * w)], fill=(240, 120, 140, 255))


def gem(d, cx, cy, s, a=1.0):
    """Brilliant-cut diamond icon."""
    al = int(255 * a)
    top = cy - 0.35 * s; mid = cy; bot = cy + 0.75 * s
    d.polygon([(cx - 0.55 * s, mid), (cx - 0.3 * s, top), (cx + 0.3 * s, top), (cx + 0.55 * s, mid)], fill=(200, 235, 255, al))
    d.polygon([(cx - 0.55 * s, mid), (cx + 0.55 * s, mid), (cx, bot)], fill=(140, 200, 250, al))
    for x2 in (-0.3, 0, 0.3):
        d.line([(cx + x2 * s * 0.6, top), (cx + x2 * s, mid)], fill=(255, 255, 255, al), width=3)
    d.line([(cx - 0.55 * s, mid), (cx + 0.55 * s, mid)], fill=(255, 255, 255, al), width=3)
    d.line([(cx - 0.2 * s, mid), (cx, bot)], fill=(255, 255, 255, int(al * 0.7)), width=3)
    d.line([(cx + 0.2 * s, mid), (cx, bot)], fill=(255, 255, 255, int(al * 0.7)), width=3)


class Scenes:
    def __init__(self):
        self.dia, self.dia_b = diamond_lattice(4.9)
        self.gra, self.gra_b, self.gra_w, self.gra_l = graphite_stack(5.2, 3)
        # one highlighted tetrahedron: atom nearest the centre with 4 bonds
        D = np.linalg.norm(self.dia[:, None] - self.dia[None], axis=2)
        nb = [list(np.where((D[i] < 1.7) & (D[i] > 0.1))[0]) for i in range(len(self.dia))]
        cands = [i for i in range(len(self.dia)) if len(nb[i]) == 4]
        self.tc = min(cands, key=lambda i: np.linalg.norm(self.dia[i]))
        self.tet = [self.tc] + nb[self.tc]

    def _graphite(self, img, t, scale, cx, cy, ay, ax, slide=0.0, size=1.0, weak=True):
        pos = self.gra.copy()
        pos[self.gra_l == 0, 0] += slide
        P = pos @ R.rot(ay, ax).T
        draw_atoms(img, P, ["Cg"] * len(P), scale, cx, cy, bonds=self.gra_b, hbonds=self.gra_w if weak else (), size=size)

    def _diamond(self, img, t, scale, cx, cy, ay, ax, size=1.0, hl=False):
        els = ["Cd"] * len(self.dia)
        if hl:
            for i in self.tet:
                els[i] = "Ch"
        P = self.dia @ R.rot(ay, ax).T
        draw_atoms(img, P, els, scale, cx, cy, bonds=self.dia_b, size=size)

    def hook(self, img, t, dur):
        k = ease(t / 1.2)
        self._diamond(img, t, 36, 300, 860, t * 0.6, 0.45, size=1.2)
        self._graphite(img, t, 36, 780, 860, t * 0.5, 0.42, size=1.2, weak=False)
        label(img, "DIAMOND", 300, 1110, DIA, 46, k)
        label(img, "GRAPHITE", 780, 1110, (205, 210, 225), 46, k)
        d = ImageDraw.Draw(img)
        f = ImageFont.truetype(ANTON, 120)
        d.text(((W - d.textlength("C", font=f)) / 2, 790), "C", font=f, fill=LIME + (int(255 * k),))
        label(img, "100% carbon", W / 2, 1210, LIME, 44, ease((t - 0.8) / 1))

    def everyday(self, img, t, dur):
        d = ImageDraw.Draw(img)
        # left: paper + pencil trail
        d.rounded_rectangle([70, 560, 510, 1160], radius=20, fill=(245, 242, 232, 255))
        prog = ease((t - 0.3) / 3.5)
        pts = []
        n = int(80 * prog) + 1
        for i in range(n):
            u = i / 80
            pts.append((120 + u * 340, 860 + 90 * math.sin(u * 10) * (0.5 + 0.5 * math.cos(u * 3))))
        if len(pts) > 1:
            d.line(pts, fill=(95, 98, 110, 255), width=12, joint="curve")
        tx, ty = pts[-1]
        pencil(d, tx, ty, -1.1, 200)
        label(img, "GRAPHITE: rubs off", 290, 1190, (210, 215, 230), 36)
        # right: glass pane scratched by a diamond
        d.rounded_rectangle([570, 560, 1010, 1160], radius=20, fill=(140, 200, 255, 70), outline=(220, 240, 255, 200), width=5)
        d.line([(600, 600), (700, 580)], fill=(255, 255, 255, 120), width=6)
        sp = ease((t - 0.8) / 3.0)
        x0, y0, x1, y1 = 640, 1060, 940, 700
        xe, ye = x0 + (x1 - x0) * sp, y0 + (y1 - y0) * sp
        if sp > 0.01:
            d.line([(x0, y0), (xe, ye)], fill=(255, 255, 255, 255), width=5)
            for s in range(0, int(sp * 10)):
                u = s / 10
                xx, yy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
                d.line([(xx - 8, yy - 10), (xx + 8, yy + 10)], fill=(255, 255, 255, 140), width=2)
        gem(d, xe + 10, ye - 70, 90)
        label(img, "DIAMOND: scratches glass", 790, 1190, DIA, 36)
        label(img, "Same atoms · different connections", W / 2, 1270, LIME, 42, ease((t - 3.2) / 1))

    def diamond(self, img, t, dur):
        k = ease((t - 1.6) / 1.0)
        self._diamond(img, t, 66, W / 2, 870, t * 0.35, 0.5, size=1.25, hl=k > 0.5)
        label(img, "4 bonds per carbon · tetrahedral (109.5°)", W / 2, 1270, LIME, 38, ease(t / 1.0))

    def graphite(self, img, t, dur):
        slide = 1.8 * ease((t - 3.5) / 2.5)
        self._graphite(img, t, 66, W / 2, 860, 0.35 + 0.25 * math.sin(t * 0.4), 0.38, slide=slide, size=1.2)
        label(img, "3 bonds per carbon · flat hexagonal sheets", W / 2, 1250, LIME, 38, ease(t / 1.0))
        label(img, "- - -  weak forces between sheets", W / 2, 1305, ICE_BLUE, 36, ease((t - 2.0) / 1.0))

    def numbers(self, img, t, dur):
        d = ImageDraw.Draw(img)
        # Mohs scale bar
        x0, x1, y = 120, 960, 600
        k = ease((t - 0.3) / 2.5)
        label(img, "MOHS HARDNESS SCALE", W / 2, 450, (220, 230, 250), 40)
        d.rounded_rectangle([x0, y, x1, y + 44], radius=22, fill=(255, 255, 255, 40))
        xf = x0 + (x1 - x0) * k
        d.rounded_rectangle([x0, y, max(x0 + 44, xf), y + 44], radius=22, fill=MINT + (230,))
        for n in range(1, 11):
            xx = x0 + (x1 - x0) * (n - 1) / 9
            label(img, str(n), xx, y + 60, (200, 210, 230), 32)
        # graphite marker 1-2, diamond 10
        g0, g1 = x0, x0 + (x1 - x0) / 9
        ag = ease((t - 0.8) / 0.8)
        d.rounded_rectangle([g0 - 10, y - 16, g1 + 10, y + 60], radius=16, outline=(205, 210, 225, int(255 * ag)), width=5)
        label(img, "GRAPHITE 1–2", (g0 + g1) / 2 + 80, y + 110, (210, 215, 230), 42, ag)
        ad = ease((t - 2.3) / 0.8)
        gem(d, x1, y - 80, 70, ad)
        label(img, "DIAMOND 10", x1 - 110, y + 110, DIA, 42, ad)
        # spacing diagram: two sheets edge-on
        a2 = ease((t - 4.0) / 1.0)
        sx0, sx1 = 170, 910
        ys = [930, 1150]
        for yy in ys:
            pts = [(sx0 + i * 74, yy) for i in range(11)]
            for p, q in zip(pts, pts[1:]):
                d.line([p, q], fill=(200, 205, 220, int(255 * a2)), width=6)
            for p in pts:
                d.ellipse([p[0] - 16, p[1] - 16, p[0] + 16, p[1] + 16], fill=GRA + (int(255 * a2),))
        # in-plane bond arrow
        d.line([(sx0 + 74 * 4, ys[0] - 50), (sx0 + 74 * 5, ys[0] - 50)], fill=LIME + (int(255 * a2),), width=4)
        label(img, "0.142 nm bond", sx0 + 74 * 4.5, ys[0] - 110, LIME, 36, a2)
        ax_ = sx0 + 74 * 9.5
        d.line([(ax_, ys[0] + 22), (ax_, ys[1] - 22)], fill=ICE_BLUE + (int(255 * a2),), width=4)
        for yy, dirn in ((ys[0] + 22, 1), (ys[1] - 22, -1)):
            d.polygon([(ax_, yy), (ax_ - 12, yy + 18 * dirn), (ax_ + 12, yy + 18 * dirn)], fill=ICE_BLUE + (int(255 * a2),))
        label(img, "0.335 nm", ax_ - 150, (ys[0] + ys[1]) / 2 - 24, ICE_BLUE, 40, a2)
        label(img, "between sheets", W / 2 - 60, (ys[0] + ys[1]) / 2 - 24, (170, 190, 220), 34, a2)

    def matters(self, img, t, dur):
        d = ImageDraw.Draw(img)
        k = ease(t / 1.0)
        self._diamond(img, t, 30, 300, 760, t * 0.6, 0.45, size=1.2)
        self._graphite(img, t, 30, 780, 760, t * 0.5, 0.42, size=1.2, weak=False)
        gem(d, 300, 1000, 80, k)
        pencil(d, 740, 1080, -0.7, 220)
        label(img, "cutting tools", 300, 1130, DIA, 42, k)
        label(img, "pencils · lubricants", 780, 1130, (210, 215, 230), 42, k)
        label(img, "STRUCTURE → PROPERTIES", W / 2, 1230, LIME, 50, ease((t - 0.8) / 1))


def end_card(img, a):
    ov = Image.new("RGBA", img.size, (4, 8, 20, int(215 * a)))
    img.alpha_composite(ov)
    d = ImageDraw.Draw(img)
    m = mascot("happy", "none")
    m = m.resize((int(m.width * 0.9), int(m.height * 0.9)), Image.LANCZOS)
    m.putalpha(m.split()[3].point(lambda v: int(v * a)))
    img.alpha_composite(m, (int((W - m.width) / 2 + 60), 560))
    ef = ImageFont.truetype(ANTON, 96)
    for j, ln in enumerate(["Follow for more", "chemistry explained"]):
        d.text(((W - d.textlength(ln, font=ef)) / 2, 1130 + j * 110), ln, font=ef, fill=(255, 255, 255, int(255 * a)))
    hf = ImageFont.truetype(INTER + "Inter-Bold.otf", 60)
    d.text(((W - d.textlength("@phd.route_", font=hf)) / 2, 1380), "@phd.route_", font=hf, fill=LIME + (int(255 * a),))


def build_audio(out, total, starts, wavs):
    R.soundtrack(out + ".music.wav", total)
    inputs, filters, labels = ["-i", out + ".music.wav"], [], []
    for k, (st, w) in enumerate(zip(starts, wavs)):
        inputs += ["-i", w]
        ms = int(st * 1000)
        filters.append(f"[{k + 1}:a]aresample=44100,adelay={ms}|{ms},volume=1.6[v{k}]")
        labels.append(f"[v{k}]")
    mix = f"{''.join(labels)}amix=inputs={len(wavs)}:normalize=0,apad[vo];[vo]asplit[vo1][vo2];" \
          f"[0:a]volume=0.5[bed];[bed][vo1]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=450[duck];" \
          f"[duck][vo2]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5:LRA=11[out]"
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", ";".join(filters) + ";" + mix,
                           "-map", "[out]", "-ar", "44100", "-t", str(total), out + ".audio.wav"])
    return out + ".audio.wav"


def main(out_path, preview=None):
    texts = [s[2] for s in SCENES]
    fixed = []
    for tx in texts:
        for k_, v_ in RESPELL.items():
            tx = tx.replace(k_, v_)
        fixed.append(tx)
    wavs = R.kokoro_lines(fixed, "af_heart", 1.0, out_path)
    if wavs is None:
        raise SystemExit("Kokoro not available: run templates/setup_kokoro.sh first")
    durs = [float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", w]).decode()) for w in wavs]
    scene_len = [max(7.0, d + 2.0) for d in durs]
    scene_len[-1] += 3.0  # room for the end card
    starts, acc = [], 0.0
    for L in scene_len:
        starts.append(acc + 0.5); acc += L
    total = acc
    print("scene lengths", [round(x, 1) for x in scene_len], "total", round(total, 1))
    S = Scenes()
    bg = R.background()
    rng = random.Random(1)
    parts = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1.5, 4), rng.uniform(0.5, 1.5)) for _ in range(70)]

    def frame(tg):
        si = 0
        t0 = 0.0
        while si < len(scene_len) - 1 and tg >= t0 + scene_len[si]:
            t0 += scene_len[si]; si += 1
        t = tg - t0
        img = bg.copy()
        d = ImageDraw.Draw(img)
        for (px, py, ps, sp) in parts:
            yy = (py - tg * sp * 40) % H
            d.ellipse([px - ps, yy - ps, px + ps, yy + ps], fill=(120, 180, 255, 70))
        name, title, text = SCENES[si]
        a_in = ease(t / 0.6)
        a_out = 1 - ease((t - (scene_len[si] - 0.5)) / 0.5) if si < len(SCENES) - 1 else 1
        a = a_in * a_out
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        getattr(S, name)(layer, t, scene_len[si])
        layer.putalpha(layer.split()[3].point(lambda v: int(v * a)))
        img.alpha_composite(layer)
        header(img, f"{TOPIC}  ·  {si + 1}/6" if si else "CHEMISTRY EXPLAINED", title, a)
        if tg >= starts[si] - 0.2:
            caption(img, text.replace("P H D route", "@phd.route_"), a)
        if si == len(SCENES) - 1 and t > scene_len[si] - 3.2:
            end_card(img, ease((t - (scene_len[si] - 3.2)) / 0.6))
        hf = ImageFont.truetype(INTER + "Inter-Bold.otf", 34)
        ImageDraw.Draw(img).text(((W - ImageDraw.Draw(img).textlength("@phd.route_", font=hf)) / 2, H - 120), "@phd.route_", font=hf, fill=(255, 255, 255, 150))
        return img.convert("RGB")

    if preview:
        for tg in preview:
            frame(tg).save(f"/tmp/carbon_{tg}.jpg", quality=88)
        for w in wavs:
            os.remove(w)
        return
    tmp_v = out_path + ".v.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp_v], stdin=subprocess.PIPE)
    for fi in range(int(total * FPS)):
        p.stdin.write(frame(fi / FPS).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    audio = build_audio(out_path, total, starts, wavs)
    final_tmp = out_path + ".final.tmp.mp4"
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp_v, "-i", audio, "-c:v", "copy", "-af", "apad", "-c:a", "aac", "-b:a", "160k",
                           "-t", f"{total:.2f}", "-movflags", "+faststart", final_tmp])
    os.replace(final_tmp, out_path)
    for f_ in [tmp_v, audio, out_path + ".music.wav"] + wavs:
        if os.path.exists(f_):
            os.remove(f_)
    print("ok", out_path, round(total, 1), "s")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--preview":
        main("/tmp/carbon_preview.mp4", preview=[float(x) for x in sys.argv[2:]])
    else:
        main(sys.argv[1])
