"""3D CHEMISTRY REEL for @phd.route — rotating, shaded ball-and-stick molecules rendered in code.

1080x1920, 30 fps MP4 with a soft generated ambient soundtrack (no copyrighted music).
Look: deep navy gradient with drifting particles, glossy 3D atoms (depth-sorted, perspective, specular
highlight), depth-faded bonds, kicker + title at top, facts that slide in one by one at the bottom,
@phd.route and the penguin badge at the end.

Usage:  python3 reel3d.py spec.json out.mp4
AUDIO: narration with Kokoro TTS — spec "voice_engine": "kokoro" (default), "voice": "af_heart" | "bm_george" | "am_michael",
"speed": 1.0, "voiceover": [{"t": 0.5, "text": "..."}], "respell": {"word": "phonetic spelling"} for names/technical terms.
Soft ambient music sits under the voice and is ducked during speech; the final mix is normalised to -16 LUFS.
If Kokoro is not installed the reel is rendered MUSIC ONLY (it never falls back to a robotic voice unless "voice_engine": "flite").
spec = {"molecule": "C60", "kicker": "MOLECULE IN 3D", "title": "Buckminsterfullerene",
        "subtitle": "C60", "facts": ["60 carbon atoms", "..."], "seconds": 20, "end": "Follow for more 3D chemistry"}
Molecules in the library: C60, benzene, methane, water, CO2, ammonia, SF6, ethanol, NaCl, diamond, graphene, caffeine
+ SMILES-built (needs rdkit): menthol, vanillin, cinnamaldehyde, aspirin, capsaicin, or any SMILES string as "molecule"
"""
import json, math, os, subprocess, sys, random, wave, struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
INTER = "/usr/share/fonts/opentype/inter/"
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
LIME, MINT, WHITE = (198, 244, 50), (20, 184, 166), (255, 255, 255)

COLORS = {"C": (70, 76, 92), "H": (235, 238, 245), "O": (230, 64, 64), "N": (70, 110, 240), "S": (240, 210, 60),
          "F": (110, 220, 110), "Na": (160, 100, 230), "Cl": (60, 210, 120)}
RADII = {"C": 0.36, "H": 0.24, "O": 0.36, "N": 0.36, "S": 0.48, "F": 0.32, "Na": 0.42, "Cl": 0.5}


# ---------------- molecule library (Å-ish units) ----------------
def _bonds_by_distance(atoms, maxd):
    b = []
    for i in range(len(atoms)):
        for j in range(i + 1, len(atoms)):
            if np.linalg.norm(np.array(atoms[i][1]) - np.array(atoms[j][1])) < maxd:
                b.append((i, j))
    return b


def mol_C60():
    phi = (1 + 5 ** 0.5) / 2
    base = [(0, 1, 3 * phi), (1, 2 + phi, 2 * phi), (phi, 2, phi ** 3)]
    pts = set()
    for v in base:
        for perm in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):  # even permutations
            p = [v[perm[0]], v[perm[1]], v[perm[2]]]
            for sx in (1, -1):
                for sy in (1, -1):
                    for sz in (1, -1):
                        q = (round(p[0] * sx, 6), round(p[1] * sy, 6), round(p[2] * sz, 6))
                        pts.add(q)
    pts = [np.array(p) * 0.7 for p in pts]
    atoms = [("C", tuple(p)) for p in pts]
    return atoms, _bonds_by_distance(atoms, 1.45)


def mol_benzene():
    atoms = []
    for k in range(6):
        a = math.radians(60 * k)
        atoms.append(("C", (1.4 * math.cos(a), 1.4 * math.sin(a), 0)))
    for k in range(6):
        a = math.radians(60 * k)
        atoms.append(("H", (2.48 * math.cos(a), 2.48 * math.sin(a), 0)))
    bonds = [(k, (k + 1) % 6) for k in range(6)] + [(k, k + 6) for k in range(6)]
    return atoms, bonds


def mol_methane():
    t = 1.09 / math.sqrt(3)
    atoms = [("C", (0, 0, 0))] + [("H", (sx * t, sy * t, sz * t)) for sx, sy, sz in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))]
    return atoms, [(0, k) for k in range(1, 5)]


def mol_water():
    a = math.radians(104.5 / 2)
    return [("O", (0, 0, 0)), ("H", (0.96 * math.sin(a), -0.96 * math.cos(a), 0)), ("H", (-0.96 * math.sin(a), -0.96 * math.cos(a), 0))], [(0, 1), (0, 2)]


def mol_CO2():
    return [("C", (0, 0, 0)), ("O", (1.16, 0, 0)), ("O", (-1.16, 0, 0))], [(0, 1), (0, 2)]


def mol_ammonia():
    atoms = [("N", (0, 0.38, 0))]
    for k in range(3):
        a = math.radians(120 * k)
        atoms.append(("H", (0.94 * math.cos(a), 0, 0.94 * math.sin(a))))
    return atoms, [(0, 1), (0, 2), (0, 3)]


def mol_SF6():
    d = 1.56
    atoms = [("S", (0, 0, 0))] + [("F", p) for p in ((d, 0, 0), (-d, 0, 0), (0, d, 0), (0, -d, 0), (0, 0, d), (0, 0, -d))]
    return atoms, [(0, k) for k in range(1, 7)]


def mol_ethanol():
    atoms = [("C", (-0.75, 0, 0)), ("C", (0.75, 0, 0)), ("O", (1.25, 1.2, 0)), ("H", (2.2, 1.2, 0)),
             ("H", (-1.15, 1.0, 0.1)), ("H", (-1.15, -0.5, 0.9)), ("H", (-1.15, -0.5, -0.9)),
             ("H", (1.15, -0.5, 0.9)), ("H", (1.15, -0.5, -0.9))]
    return atoms, [(0, 1), (1, 2), (2, 3), (0, 4), (0, 5), (0, 6), (1, 7), (1, 8)]


def mol_NaCl():
    atoms = []
    n = 3
    for x in range(n):
        for y in range(n):
            for z in range(n):
                el = "Na" if (x + y + z) % 2 == 0 else "Cl"
                atoms.append((el, ((x - 1) * 1.6, (y - 1) * 1.6, (z - 1) * 1.6)))
    return atoms, _bonds_by_distance(atoms, 1.7)


def mol_diamond():
    basis = [(0, 0, 0), (0, .5, .5), (.5, 0, .5), (.5, .5, 0), (.25, .25, .25), (.25, .75, .75), (.75, .25, .75), (.75, .75, .25)]
    pts = set()
    for i in range(2):
        for j in range(2):
            for k in range(2):
                for b in basis:
                    p = (b[0] + i, b[1] + j, b[2] + k)
                    if max(p) <= 2.0:
                        pts.add(tuple(round(v, 3) for v in p))
    a = 2.6
    atoms = [("C", ((p[0] - 1) * a, (p[1] - 1) * a, (p[2] - 1) * a)) for p in pts]
    return atoms, _bonds_by_distance(atoms, 1.2)


def mol_graphene():
    atoms = []
    a = 1.42
    for i in range(-3, 4):
        for j in range(-3, 4):
            x0 = i * 1.5 * a
            y0 = j * math.sqrt(3) * a + (i % 2) * math.sqrt(3) / 2 * a
            for dx, dy in ((0, 0), (a, 0)):
                p = (x0 + dx, y0 + dy, 0)
                if math.hypot(p[0], p[1]) < 6.2:
                    atoms.append(("C", p))
    # dedupe
    uniq = []
    for el, p in atoms:
        if all(np.linalg.norm(np.array(p) - np.array(q)) > 0.3 for _, q in uniq):
            uniq.append((el, p))
    return uniq, _bonds_by_distance(uniq, 1.5)


def mol_caffeine():
    """Caffeine, 1,3,7-trimethylxanthine (C8H10N4O2), planar purine core built from a regular
    hexagon (N1 C2 N3 C4 C5 C6) fused at C4-C5 to a regular pentagon (C4 C5 N7 C8 N9);
    C2=O, C6=O, N-methyls on N1, N3, N7 (with H), H on C8."""
    import numpy as _np
    b6 = 1.39
    hexn = ["C4", "C5", "C6", "N1", "C2", "N3"]
    P = {}
    # hexagon centred at origin, C4-C5 edge vertical on the left
    for k, n in enumerate(hexn):
        ang = _np.radians(150 + 60 * k) if False else None
    ring = {}
    R6 = b6
    angs = {"C4": 210, "C5": 150, "C6": 90, "N1": 30, "C2": -30, "N3": -90}
    for n, a_ in angs.items():
        ring[n] = _np.array([R6 * _np.cos(_np.radians(a_)), R6 * _np.sin(_np.radians(a_))])
    P.update(ring)
    # pentagon on edge C4-C5 (outside, to the left)
    c4, c5 = ring["C4"], ring["C5"]
    mid = (c4 + c5) / 2
    out = mid / _np.linalg.norm(mid)  # points away from hexagon centre
    s5 = _np.linalg.norm(c5 - c4)
    rc = s5 / (2 * _np.sin(_np.pi / 5))
    apo = rc * _np.cos(_np.pi / 5)
    cen5 = mid + out * apo
    def rot2(v, deg):
        t = _np.radians(deg); c, s_ = _np.cos(t), _np.sin(t)
        return _np.array([c * v[0] - s_ * v[1], s_ * v[0] + c * v[1]])
    v5 = c5 - cen5
    P["N7"] = cen5 + rot2(v5, 72)
    P["C8"] = cen5 + rot2(v5, 144)
    P["N9"] = cen5 + rot2(v5, 216)
    # check orientation: N9 should neighbour C4
    if _np.linalg.norm(P["N9"] - c4) > _np.linalg.norm(P["N7"] - c4):
        P["N7"], P["N9"] = P["N9"], P["N7"]
    def outward(atom, centre, d):
        v = P[atom] - centre
        return P[atom] + v / _np.linalg.norm(v) * d
    O = _np.zeros(2)
    P["O2"] = outward("C2", O, 1.23)
    P["O6"] = outward("C6", O, 1.23)
    P["Me1"] = outward("N1", O, 1.47)
    P["Me3"] = outward("N3", O, 1.47)
    P["Me7"] = outward("N7", cen5, 1.47)
    P["H8"] = outward("C8", cen5, 1.08)
    names = list(P)
    atoms = []
    for n in names:
        e = "C" if n.startswith("Me") else n[0]
        atoms.append((e, (float(P[n][0]), float(P[n][1]), 0.0)))
    idx = {n: k for k, n in enumerate(names)}
    pairs = [("N1", "C2"), ("C2", "N3"), ("N3", "C4"), ("C4", "C5"), ("C5", "C6"), ("C6", "N1"),
             ("C5", "N7"), ("N7", "C8"), ("C8", "N9"), ("N9", "C4"), ("C2", "O2"), ("C6", "O6"),
             ("N1", "Me1"), ("N3", "Me3"), ("N7", "Me7"), ("C8", "H8")]
    bonds = [(idx[a], idx[b]) for a, b in pairs]
    # methyl hydrogens: tetrahedral around each methyl carbon, pointing away from its N
    for me, nn in (("Me1", "N1"), ("Me3", "N3"), ("Me7", "N7")):
        c = _np.array([*P[me], 0.0]); nv = _np.array([*P[nn], 0.0])
        u = (c - nv) / _np.linalg.norm(c - nv)
        perp1 = _np.cross(u, [0, 0, 1.0]); perp1 /= _np.linalg.norm(perp1)
        perp2 = _np.cross(u, perp1)
        for k in range(3):
            phi = 2 * _np.pi * k / 3 + 0.5
            h = c + 1.09 * (u * 0.333 + 0.943 * (_np.cos(phi) * perp1 + _np.sin(phi) * perp2))
            atoms.append(("H", tuple(float(x) for x in h)))
            bonds.append((idx[me], len(atoms) - 1))
    return atoms, bonds


LIB = {"C60": mol_C60, "benzene": mol_benzene, "methane": mol_methane, "water": mol_water, "CO2": mol_CO2,
       "ammonia": mol_ammonia, "SF6": mol_SF6, "ethanol": mol_ethanol, "NaCl": mol_NaCl, "diamond": mol_diamond,
       "graphene": mol_graphene, "caffeine": mol_caffeine}

# Extra molecules built from SMILES with RDKit (pip install rdkit); 3D coordinates from ETKDG + MMFF.
SMILES = {"menthol": "CC(C)[C@@H]1CC[C@@H](C)C[C@H]1O",            # (-)-menthol (1R,2S,5R)
          "vanillin": "COc1cc(C=O)ccc1O",
          "cinnamaldehyde": "O=C/C=C/c1ccccc1",                    # trans-cinnamaldehyde
          "aspirin": "CC(=O)Oc1ccccc1C(=O)O", "capsaicin": "COc1cc(CNC(=O)CCCC/C=C/C(C)C)ccc1O"}


def mol_from_smiles(smi):
    from rdkit import Chem
    from rdkit.Chem import AllChem
    m = Chem.AddHs(Chem.MolFromSmiles(smi))
    AllChem.EmbedMolecule(m, randomSeed=7)
    AllChem.MMFFOptimizeMolecule(m)
    pos = m.GetConformer().GetPositions()
    pos = pos - pos.mean(axis=0)
    # align longest axis horizontally (PCA) so the molecule fills a portrait frame nicely
    u, sv, vt = np.linalg.svd(pos, full_matrices=False)
    pos = pos @ vt.T
    atoms = [(a.GetSymbol(), tuple(pos[a.GetIdx()])) for a in m.GetAtoms()]
    bonds = [(b.GetBeginAtomIdx(), b.GetEndAtomIdx()) for b in m.GetBonds()]
    return atoms, bonds


def get_mol(name):
    if name in LIB:
        return LIB[name]()
    return mol_from_smiles(SMILES.get(name, name))


# ---------------- rendering ----------------
_sprite_cache = {}


def sphere_sprite(color, r):
    key = (color, r)
    if key in _sprite_cache:
        return _sprite_cache[key]
    s = 2 * r + 4
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    cx = cy = s / 2
    dx, dy = (xx - cx) / r, (yy - cy) / r
    d2 = dx * dx + dy * dy
    mask = d2 <= 1.0
    dz = np.sqrt(np.clip(1 - d2, 0, 1))
    L = np.array([-0.45, -0.55, 0.70]); L = L / np.linalg.norm(L)
    diff = np.clip(dx * L[0] + dy * L[1] + dz * L[2], 0, 1)
    spec = np.clip(dx * L[0] + dy * L[1] + dz * L[2], 0, 1) ** 28
    rim = (1 - dz) ** 3 * 0.35
    col = np.array(color, dtype=np.float32)
    rgb = col[None, None, :] * (0.28 + 0.78 * diff[..., None]) + 255 * spec[..., None] * 0.85 + np.array([90, 200, 255]) * rim[..., None]
    rgb = np.clip(rgb, 0, 255)
    alpha = np.clip((1.0 - d2) * r * 1.5, 0, 1) * mask
    img = np.dstack([rgb, alpha * 255]).astype(np.uint8)
    spr = Image.fromarray(img, "RGBA")
    _sprite_cache[key] = spr
    return spr


LIGHT = False
NAVY = (19, 37, 74)


def TXT(a):
    return (NAVY if LIGHT else (255, 255, 255)) + (int(255 * a),)


def ACC(a):
    return ((20, 150, 135) if LIGHT else LIME) + (int(255 * a),)


def background():
    if LIGHT:
        from reel_bg import bg
        return bg()
    yy = np.linspace(0, 1, H)[:, None]
    top = np.array([12, 20, 48]); bot = np.array([4, 8, 20])
    grad = top * (1 - yy[..., None]) + bot * yy[..., None]
    img = np.repeat(grad, W, axis=1).astype(np.uint8)
    base = Image.fromarray(img, "RGB").convert("RGBA")
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([140, 560, 940, 1360], fill=(40, 90, 200, 70))
    base.alpha_composite(glow.filter(ImageFilter.GaussianBlur(160)))
    return base


def rot(angle_y, angle_x):
    cy, sy = math.cos(angle_y), math.sin(angle_y)
    cx, sx = math.cos(angle_x), math.sin(angle_x)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    return Rx @ Ry


def ease(t):
    t = min(max(t, 0), 1)
    return t * t * (3 - 2 * t)


def text_layer(spec, t, total):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    a_in = ease(t / 0.8)
    kf = ImageFont.truetype(INTER + "Inter-Bold.otf", 40)
    tf = ImageFont.truetype(ANTON, 118)
    sf = ImageFont.truetype(INTER + "Inter-SemiBold.otf", 50)
    k = spec.get("kicker", "MOLECULE IN 3D")
    kw = d.textlength(k, font=kf)
    d.rounded_rectangle([(W - kw) / 2 - 30, 150, (W + kw) / 2 + 30, 214], radius=32, fill=MINT + (int(230 * a_in),))
    d.text(((W - kw) / 2, 160), k, font=kf, fill=(255, 255, 255, int(255 * a_in)))
    ttl = spec["title"]
    size = 118
    while d.textlength(ttl, font=tf) > W - 120 and size > 60:
        size -= 6
        tf = ImageFont.truetype(ANTON, size)
    d.text(((W - d.textlength(ttl, font=tf)) / 2, 245 - (1 - a_in) * 30), ttl, font=tf, fill=TXT(a_in))
    if spec.get("subtitle"):
        st = spec["subtitle"]
        d.text(((W - d.textlength(st, font=sf)) / 2, 245 + size + 20), st, font=sf, fill=ACC(a_in))
    # facts: each appears in its time slot
    facts = spec.get("facts", [])
    end_t = total - 3.0
    slot = (end_t - 2.0) / max(1, len(facts))
    ff = ImageFont.truetype(INTER + "Inter-Bold.otf", 52)
    y0 = 1340
    shown = [k for k in range(len(facts)) if t >= 2.0 + k * slot]
    fade_out = 1 - ease((t - end_t) / 0.4) if t > end_t else 1
    yy = y0
    for row, k in enumerate(shown[-3:]):
        age = t - (2.0 + k * slot)
        a = ease(age / 0.5) * fade_out
        txt = facts[k]
        lines, cur = [], ""
        for w_ in txt.split():
            tt = (cur + " " + w_).strip()
            if d.textlength(tt, font=ff) <= W - 260 or not cur:
                cur = tt
            else:
                lines.append(cur); cur = w_
        lines.append(cur)
        hgt = len(lines) * 64 + 36
        x = 80 + (1 - a) * 60
        d.rounded_rectangle([x, yy, W - 80, yy + hgt], radius=28, fill=(255, 255, 255, int((240 if LIGHT else 28) * a)), outline=(NAVY + (int(255 * a),)) if LIGHT else (LIME + (int(200 * a),)), width=4 if LIGHT else 3)
        d.ellipse([x + 26, yy + hgt / 2 - 12, x + 50, yy + hgt / 2 + 12], fill=ACC(a))
        for j, ln in enumerate(lines):
            d.text((x + 76, yy + 18 + j * 64), ln, font=ff, fill=TXT(a))
        yy += hgt + 22
    # end card
    if t > end_t:
        a = ease((t - end_t) / 0.6)
        ov = Image.new("RGBA", (W, H), ((251, 248, 241, int(235 * a)) if LIGHT else (4, 8, 20, int(200 * a))))
        lay = Image.alpha_composite(lay, ov)
        d = ImageDraw.Draw(lay)
        try:
            from penguins import mascot
            m = mascot("happy", "none")
            m = m.resize((int(m.width * 0.9), int(m.height * 0.9)), Image.LANCZOS)
            m.putalpha(m.split()[3].point(lambda v: int(v * a)))
            lay.alpha_composite(m, (int((W - m.width) / 2 + 60), 560))
        except Exception:
            pass
        ef = ImageFont.truetype(ANTON, 96)
        et = spec.get("end", "Follow for more 3D chemistry")
        lines, cur = [], ""
        for w_ in et.split():
            tt = (cur + " " + w_).strip()
            if d.textlength(tt, font=ef) <= W - 160 or not cur:
                cur = tt
            else:
                lines.append(cur); cur = w_
        lines.append(cur)
        for j, ln in enumerate(lines):
            d.text(((W - d.textlength(ln, font=ef)) / 2, 1130 + j * 110), ln, font=ef, fill=TXT(a))
        hf = ImageFont.truetype(INTER + "Inter-Bold.otf", 60)
        d.text(((W - d.textlength("@phd.route", font=hf)) / 2, 1160 + len(lines) * 110), "@phd.route", font=hf, fill=ACC(a))
    hf = ImageFont.truetype(INTER + "Inter-Bold.otf", 34)
    d.text(((W - d.textlength("@phd.route", font=hf)) / 2, H - 120), "@phd.route", font=hf, fill=TXT(0.65))
    return lay


def render_frame(bg, atoms, bonds, t, total, spec, particles):
    img = bg.copy()
    if LIGHT and os.environ.get("REEL_THEME") == "christmas":  # seasonal string lights (same as short reels)
        from short_runner import christmas_lights
        mode = img.mode
        img = img.convert("RGBA")
        christmas_lights(img, t)
        img = img.convert(mode)
    d = ImageDraw.Draw(img)
    for (px, py, ps, sp) in (particles if not LIGHT else []):  # drifting particles
        yy = (py - t * sp * 40) % H
        d.ellipse([px - ps, yy - ps, px + ps, yy + ps], fill=(120, 180, 255, 70))
    pos = np.array([a[1] for a in atoms], dtype=np.float64)
    pos -= pos.mean(axis=0)
    extent = np.max(np.linalg.norm(pos, axis=1)) + 0.6
    scale = 330 * float(spec.get("zoom", 1.0)) / extent * (0.85 + 0.15 * ease(t / 1.2))
    R = rot(t * 0.75, 0.35 + 0.25 * math.sin(t * 0.5))
    P = pos @ R.T
    cam = 9.0
    f = cam / (cam - P[:, 2] / extent * 3.0)
    sx = W / 2 + P[:, 0] * scale * f
    sy = 900 - P[:, 1] * scale * f
    order = np.argsort(P[:, 2])
    zmin, zmax = P[:, 2].min(), P[:, 2].max() + 1e-6
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    # bonds (draw behind atoms; depth-faded), sorted by mean depth
    for i, j in sorted(bonds, key=lambda b: (P[b[0], 2] + P[b[1], 2])):
        z = ((P[i, 2] + P[j, 2]) / 2 - zmin) / (zmax - zmin)
        c = int(150 - 60 * z) if LIGHT else int(110 + 120 * z)
        ld.line([(sx[i], sy[i]), (sx[j], sy[j])], fill=(c, c + 10, min(255, c + 40), 255), width=int(10 + 8 * z))
    img.alpha_composite(lay)
    for k in order:
        el = atoms[k][0]
        r = int(RADII.get(el, 0.35) * scale * f[k] * 0.55) + 4
        z = (P[k, 2] - zmin) / (zmax - zmin)
        col = tuple(int(v * (0.65 + 0.35 * z)) for v in COLORS.get(el, (180, 180, 180)))
        spr = sphere_sprite(col, max(6, r))
        img.alpha_composite(spr, (int(sx[k] - spr.width / 2), int(sy[k] - spr.height / 2)))
    img.alpha_composite(text_layer(spec, t, total))
    return img.convert("RGB")


def soundtrack(path, seconds):
    sr = 44100
    n = int(sr * seconds)
    tt = np.arange(n) / sr
    chords = [(220.0, 277.18, 329.63), (196.0, 246.94, 293.66), (174.61, 220.0, 261.63), (196.0, 246.94, 329.63)]
    out = np.zeros(n)
    seg = seconds / len(chords)
    for ci, ch in enumerate(chords * 2):
        s0 = int(ci * seg / 2 * sr * 2 / 2)
    for ci in range(int(math.ceil(seconds / seg))):
        ch = chords[ci % len(chords)]
        a, b = int(ci * seg * sr), min(n, int((ci + 1) * seg * sr + sr))
        seg_t = tt[a:b] - tt[a]
        env = np.minimum(1, seg_t / 1.0) * np.exp(-np.maximum(0, seg_t - seg) * 2)
        for fq in ch:
            out[a:b] += 0.09 * env * (np.sin(2 * np.pi * fq * tt[a:b]) + 0.3 * np.sin(2 * np.pi * fq * 2 * tt[a:b]))
    # soft plucks
    rng = random.Random(4)
    for k in range(int(seconds * 2)):
        t0 = k * 0.5
        fq = rng.choice([440, 523.25, 659.25, 587.33, 783.99])
        a = int(t0 * sr)
        b = min(n, a + int(sr * 0.6))
        st = tt[a:b] - tt[a]
        out[a:b] += 0.05 * np.sin(2 * np.pi * fq * tt[a:b]) * np.exp(-st * 6)
    for k in range(int(seconds / 0.5)):  # soft kick + hat for gentle energy
        a = int(k * 0.5 * sr)
        b = min(n, a + int(sr * 0.25))
        st = tt[a:b] - tt[a]
        if k % 2 == 0:
            out[a:b] += 0.22 * np.sin(2 * np.pi * (55 + 60 * np.exp(-st * 30)) * st) * np.exp(-st * 14)
        else:
            out[a:b] += 0.03 * np.random.default_rng(k).standard_normal(b - a) * np.exp(-st * 40)
    fade = np.minimum(1, np.minimum(tt / 1.5, (seconds - tt) / 1.5))
    out = np.clip(out * fade * float(os.environ.get("REEL_MUSIC", "1")), -1, 1)  # REEL_MUSIC=0: voice only
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((out * 32000).astype(np.int16).tobytes())


def kokoro_lines(lines, voice, speed, out_path):
    """Synthesize each line with Kokoro TTS. Returns wav paths, or None if Kokoro is unavailable.
    Supports the `kokoro` package (KPipeline) or `kokoro_onnx` (needs kokoro-v1.0.onnx + voices-v1.0.bin in
    templates/models/ or the paths in KOKORO_MODEL / KOKORO_VOICES)."""
    out = []
    if os.environ.get("VOICE_REF"):  # owner's voice, see voice_clone.py; stops on failure so the default voice can't slip in
        import tempfile
        out = [f"{out_path}.vo{k}.wav" for k in range(len(lines))]
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as jf:
            json.dump({"lines": list(lines), "out": out}, jf)
        subprocess.check_call([os.environ.get("VOICE_PY", "python3"), os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice_clone.py"), jf.name])
        os.remove(jf.name)
        return out
    try:
        from kokoro import KPipeline  # type: ignore
        pipe = KPipeline(lang_code="a" if voice.startswith("a") else "b")
        for k, txt in enumerate(lines):
            chunks = [a for _, _, a in pipe(txt, voice=voice, speed=speed)]
            audio = np.concatenate([np.asarray(c, dtype=np.float32) for c in chunks])
            out.append(_write_wav(f"{out_path}.vo{k}.wav", audio, 24000))
        return out
    except Exception:
        pass
    try:
        from kokoro_onnx import Kokoro  # type: ignore
        here = os.path.dirname(os.path.abspath(__file__))
        model = os.environ.get("KOKORO_MODEL", os.path.join(here, "models", "kokoro-v1.0.onnx"))
        voices = os.environ.get("KOKORO_VOICES", os.path.join(here, "models", "voices-v1.0.bin"))
        kk = Kokoro(model, voices)
        lang = "en-us" if voice.startswith("a") else "en-gb"
        for k, txt in enumerate(lines):
            audio, sr = kk.create(txt, voice=voice, speed=speed, lang=lang)
            out.append(_write_wav(f"{out_path}.vo{k}.wav", np.asarray(audio, dtype=np.float32), sr))
        return out
    except Exception:
        return None


def _write_wav(path, audio, sr):
    audio = np.clip(audio, -1, 1)
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((audio * 32000).astype(np.int16).tobytes())
    return path


def main(spec_path, out_path):
    spec = json.load(open(spec_path))
    global LIGHT
    LIGHT = spec.get("theme", "light") == "light"
    if LIGHT:
        COLORS["H"] = (196, 205, 220)
    atoms, bonds = get_mol(spec["molecule"])
    total = float(spec.get("seconds", 20))
    frames = int(total * FPS)
    bg = background()
    rng = random.Random(1)
    particles = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1.5, 4), rng.uniform(0.5, 1.5)) for _ in range(70)]
    tmp_v = out_path + ".video.tmp.mp4"
    tmp_a = out_path + ".audio.wav"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp_v],
                         stdin=subprocess.PIPE)
    for fi in range(frames):
        p.stdin.write(render_frame(bg, atoms, bonds, fi / FPS, total, spec, particles).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    soundtrack(tmp_a, total)
    vo = spec.get("voiceover")  # list of {"t": seconds, "text": "..."}
    engine = spec.get("voice_engine", "kokoro")
    if vo:
        respell = spec.get("respell", {})  # e.g. {"buckminsterfullerene": "buck-min-ster-FULL-er-een"}

        def fix(txt):
            for k_, v_ in respell.items():
                txt = txt.replace(k_, v_)
            return txt
        wavs = []
        if engine == "kokoro":
            wavs = kokoro_lines([fix(l["text"]) for l in vo], spec.get("voice", "af_heart"), float(spec.get("speed", 1.0)), out_path)
            if wavs is None:
                print("WARNING: Kokoro TTS is not available here -> rendering MUSIC ONLY (no voiceover).")
                vo = None
        else:
            voice = spec.get("voice", "slt")
            for k, line in enumerate(vo):
                txt = fix(line["text"]).replace("'", "").replace(":", " ").replace(",", " ,")
                wav = f"{out_path}.vo{k}.wav"
                subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"flite=text='{txt}':voice={voice}",
                                       "-af", "aresample=44100", wav])
                wavs.append(wav)
    if vo:
        inputs, filters, labels = ["-i", tmp_a], [], []
        prev_end = 0.0
        for k, (line, wav) in enumerate(zip(vo, wavs)):
            inputs += ["-i", wav]
            dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav]).decode().strip())
            start = max(line["t"], prev_end + 0.3)  # never let lines overlap
            if start + dur > total - 0.2:
                print(f"warning: voice line {k} runs past the end; shorten it or add seconds")
            prev_end = start + dur
            ms = int(start * 1000)
            filters.append(f"[{k + 1}:a]aresample=44100,adelay={ms}|{ms},volume=1.6[v{k}]")
            labels.append(f"[v{k}]")
        mix = f"{''.join(labels)}amix=inputs={len(vo)}:normalize=0[vo];[vo]asplit[vo1][vo2];" \
              f"[0:a]volume=0.55[bed];[bed][vo1]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=450[duck];[duck][vo2]amix=inputs=2:normalize=0[out]"
        mixed = out_path + ".mix.wav"
        subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", ";".join(filters) + ";" + mix,
                               "-map", "[out]", "-t", str(total), mixed])
        for w_ in wavs:
            os.remove(w_)
        os.replace(mixed, tmp_a)
    # normalise loudness to -16 LUFS (true peak -1.5 dBTP)
    normed = out_path + ".norm.wav"
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp_a, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100", normed])
    os.replace(normed, tmp_a)
    final_tmp = out_path + ".final.tmp.mp4"
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp_v, "-i", tmp_a, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                           "-shortest", "-movflags", "+faststart", final_tmp])
    os.replace(final_tmp, out_path)
    os.remove(tmp_v); os.remove(tmp_a)
    print("ok", out_path)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--frame":  # preview one frame: --frame spec.json t
        spec = json.load(open(sys.argv[2]))
        LIGHT = spec.get("theme", "light") == "light"
        globals()["LIGHT"] = LIGHT
        if LIGHT:
            COLORS["H"] = (196, 205, 220)
        atoms, bonds = get_mol(spec["molecule"])
        rng = random.Random(1)
        parts = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1.5, 4), rng.uniform(0.5, 1.5)) for _ in range(70)]
        t = float(sys.argv[3])
        render_frame(background(), atoms, bonds, t, float(spec.get("seconds", 20)), spec, parts).save(f"/tmp/frame_{t}.jpg", quality=90)
        print("frame saved")
    else:
        main(sys.argv[1], sys.argv[2])
