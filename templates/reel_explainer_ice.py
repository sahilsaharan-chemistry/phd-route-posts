"""60-second explainer reel: WHY DOES ICE FLOAT?  (1080x1920, 30 fps, Kokoro af_heart narration,
ducked ambient music, -16 LUFS, burnt-in captions). Built on templates/reel3d.py helpers.

Scenes (each timed to its narration line):
 1 hook        rotating water molecule
 2 most solids generic particles go from loose liquid to a tight solid lattice (solid = denser, sinks)
 3 liquid      jostling water molecules packed close, flickering H-bonds
 4 ice         rotating hexagonal ice (ice Ih) lattice with dashed hydrogen bonds — open cages
 5 density     density bars 0.917 vs 1.000 g/cm3 + floating ice cube (about 9/10 below the surface)
 6 matters     lakes freeze from the top; end card with mascot and @phd.route_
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

SCENES = [
    ("hook", "WHY DOES ICE FLOAT?", "Ice is a solid. So why doesn't it sink like most solids do?"),
    ("solids", "MOST SOLIDS SINK", "In most substances, the particles pack tighter when they freeze, so the solid is denser and sinks."),
    ("liquid", "LIQUID WATER", "Water is different. In the liquid, molecules tumble around, constantly making and breaking hydrogen bonds, so they can crowd close together."),
    ("ice", "ICE: AN OPEN CAGE", "When water freezes, each molecule locks onto four neighbours with hydrogen bonds, forming an open, hexagonal structure full of empty space."),
    ("density", "LESS DENSE = FLOATS", "That makes ice about nine percent less dense than liquid water. So it floats, with roughly nine tenths sitting below the surface."),
    ("matters", "WHY IT MATTERS", "That's why lakes freeze from the top down, and life survives in the water underneath. Follow P H D route for more."),
]
RESPELL = {"P H D route": "P H D route"}


# ---------------- geometry ----------------
def water_at(center, rotm):
    """O + 2 H for one water molecule (104.5 deg, 0.96 A) at center with rotation matrix."""
    a = math.radians(104.5 / 2)
    local = np.array([[0, 0, 0], [0.96 * math.sin(a), -0.96 * math.cos(a), 0], [-0.96 * math.sin(a), -0.96 * math.cos(a), 0]])
    return local @ rotm.T + center


def rand_rot(rng):
    q = rng.normal(size=4); q /= np.linalg.norm(q)
    a, b, c, d = q
    return np.array([[a*a+b*b-c*c-d*d, 2*(b*c-a*d), 2*(b*d+a*c)], [2*(b*c+a*d), a*a-b*b+c*c-d*d, 2*(c*d-a*b)], [2*(b*d-a*c), 2*(c*d+a*b), a*a-b*b-c*c+d*d]])


def ice_lattice(nx=2, ny=2, nz=1):
    """Oxygen positions of hexagonal ice (ice Ih, wurtzite-like), a=4.52 A, c=7.36 A, u=3/8."""
    a, c, u = 4.52, 7.36, 0.375
    A = np.array([a, 0, 0]); B = np.array([-a / 2, a * math.sqrt(3) / 2, 0]); C = np.array([0, 0, c])
    frac = [(1/3, 2/3, 0), (2/3, 1/3, 0.5), (1/3, 2/3, u), (2/3, 1/3, 0.5 + u)]
    pts = []
    for i in range(nx):
        for j in range(ny):
            for k in range(nz):
                for f in frac:
                    pts.append((f[0] + i) * A + (f[1] + j) * B + (f[2] + k) * C)
    pts = np.array(pts)
    pts -= pts.mean(axis=0)
    bonds = [(i, j) for i in range(len(pts)) for j in range(i + 1, len(pts)) if np.linalg.norm(pts[i] - pts[j]) < 3.0]
    # place one H per bond near one end, at most 2 H per O (ice rules, greedy)
    rng = random.Random(3)
    count = [0] * len(pts)
    hs = []
    for i, j in rng.sample(bonds, len(bonds)):
        donor = i if count[i] <= count[j] else j
        acc = j if donor == i else i
        if count[donor] < 2:
            count[donor] += 1
            v = pts[acc] - pts[donor]
            hs.append((pts[donor] + v / np.linalg.norm(v) * 0.98, donor))
    return pts, bonds, hs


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
class Scenes:
    def __init__(self):
        rng = np.random.default_rng(7)
        # liquid water: 40 molecules, random but close (no overlaps)
        cs = []
        while len(cs) < 34:
            p = rng.uniform(-4.3, 4.3, 3)
            if all(np.linalg.norm(p - q) > 2.75 for q in cs):
                cs.append(p)
        self.liq_centers = np.array(cs)
        self.liq_rots = [rand_rot(rng) for _ in cs]
        self.liq_vel = rng.normal(0, 1, (len(cs), 3))
        # ice lattice
        self.ice_O, self.ice_hb, self.ice_H = ice_lattice(3, 3, 1)
        # generic particles for "most solids"
        grid = np.array([[x, y, z] for x in range(-2, 3) for y in range(-2, 3) for z in range(-1, 2)], dtype=float) * 1.15
        self.solid_grid = grid
        self.solid_loose = grid * 1.9 + rng.normal(0, 0.9, grid.shape)
        self.single_rot = 0

    def hook(self, img, t, dur):
        a = math.radians(104.5 / 2)
        pos = np.array([[0, 0.25, 0], [0.96 * math.sin(a), -0.6, 0], [-0.96 * math.sin(a), -0.6, 0]])
        P = pos @ R.rot(t * 0.9, 0.3).T
        draw_atoms(img, P, ["O", "H", "H"], 360, W / 2, 900, bonds=[(0, 1), (0, 2)], size=1.6)
        label(img, "H2O  ·  104.5°", W / 2, 1110, LIME, 44, ease(t / 1.0))

    def solids(self, img, t, dur):
        k = ease((t - 0.8) / (dur * 0.55))
        pos = self.solid_loose * (1 - k) + self.solid_grid * k
        P = pos @ R.rot(0.3 + t * 0.35, 0.35).T
        els = ["Na"] * len(P)
        draw_atoms(img, P, els, 70, W / 2, 900, size=1.1)
        label(img, "LIQUID", W / 2, 1210, (200, 200, 220), 44, 1 - k)
        label(img, "SOLID  =  DENSER  ↓", W / 2, 1210, LIME, 48, k)

    def liquid(self, img, t, dur):
        pos, els, bonds, hb = [], [], [], []
        cent = self.liq_centers + 0.35 * np.sin(t * 1.7 + self.liq_vel * 3)
        for c, rm, v in zip(cent, self.liq_rots, self.liq_vel):
            spin = R.rot(t * 0.8 * v[0], t * 0.6 * v[1])
            w = water_at(c, rm @ spin)
            base = len(pos)
            pos += list(w); els += ["O", "H", "H"]; bonds += [(base, base + 1), (base, base + 2)]
        pos = np.array(pos)
        # flickering H-bonds: H to nearby O of other molecules
        Os = np.arange(0, len(pos), 3)
        rng = random.Random(int(t * 3))
        for h in range(len(pos)):
            if h % 3 == 0:
                continue
            dists = np.linalg.norm(pos[Os] - pos[h], axis=1)
            j = Os[np.argmin(np.where(Os // 3 == h // 3, 99, dists))]
            if np.linalg.norm(pos[j] - pos[h]) < 2.3 and rng.random() < 0.55:
                hb.append((h, j))
        P = pos @ R.rot(t * 0.25, 0.3).T
        draw_atoms(img, P, els, 64, W / 2, 880, bonds=bonds, hbonds=hb, size=1.15)
        label(img, "Close-packed · bonds break and re-form", W / 2, 1290, LIME, 40, ease(t / 1.0))

    def ice(self, img, t, dur):
        O = self.ice_O
        pos = list(O); els = ["O"] * len(O); bonds = []; hb = []
        for hpos, donor in self.ice_H:
            idx = len(pos)
            pos.append(hpos); els.append("H"); bonds.append((donor, idx))
        pos = np.array(pos)
        for i, j in self.ice_hb:  # dashed H-bond between H and acceptor O where an H sits on the bond
            for hi, (hpos, donor) in enumerate(self.ice_H):
                if donor in (i, j):
                    acc = j if donor == i else i
                    if np.linalg.norm(hpos - O[acc]) < 2.0:
                        hb.append((len(O) + hi, acc))
        k = ease(t / 1.4)
        # view down the c-axis so the hexagonal channels show, with a gentle wobble
        P = (pos * (0.75 + 0.25 * k)) @ R.rot(0.45 * math.sin(t * 0.5), 0.22 + 0.18 * math.sin(t * 0.35)).T
        draw_atoms(img, P, els, 66, W / 2, 880, bonds=bonds, hbonds=hb, size=1.2)
        label(img, "4 hydrogen bonds each · open hexagons", W / 2, 1290, LIME, 40, ease((t - 1) / 1.0))

    def density(self, img, t, dur):
        d = ImageDraw.Draw(img)
        k = ease((t - 0.3) / 2.0)
        # bars
        base_y, maxh = 1180, 520
        for x, val, lab, col in ((300, 0.917, "ICE", ICE_BLUE), (520, 1.000, "WATER", (60, 140, 255))):
            h = maxh * val * k
            d.rounded_rectangle([x - 70, base_y - h, x + 70, base_y], radius=16, fill=col + (255,))
            label(img, f"{val:.3f}" if k > 0.95 else f"{val * k:.3f}", x, base_y - h - 60, (255, 255, 255), 42)
            label(img, lab, x, base_y + 16, (220, 230, 250), 38)
        label(img, "g/cm³", 410, base_y + 70, (160, 180, 210), 32)
        # glass with floating cube
        gx0, gx1, gy0, gy1 = 680, 960, 640, 1180
        d.line([(gx0, gy0), (gx0 + 20, gy1), (gx1 - 20, gy1), (gx1, gy0)], fill=(220, 235, 255, 230), width=7)
        water_top = 760
        d.polygon([(gx0 + 5, water_top), (gx1 - 5, water_top), (gx1 - 22, gy1 - 4), (gx0 + 22, gy1 - 4)], fill=(60, 140, 255, 150))
        bob = math.sin(t * 2.0) * 6
        cube = 150
        sub = 0.9 * cube
        cy0 = water_top - (cube - sub) + bob
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).rounded_rectangle([820 - cube / 2, cy0, 820 + cube / 2, cy0 + cube], radius=18, fill=(220, 245, 255, 210), outline=(255, 255, 255, 255), width=4)
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img)
        d.line([(gx0 - 30, water_top), (gx1 + 30, water_top)], fill=(255, 255, 255, 120), width=2)
        label(img, "≈ 9/10 below", 820, 1200, LIME, 40, ease((t - 2) / 1))
        label(img, "≈ 9% LESS DENSE", W / 2, 1290, LIME, 54, ease((t - 1.2) / 1))

    def matters(self, img, t, dur):
        d = ImageDraw.Draw(img)
        # lake cross-section: ice layer on top, water and fish below
        x0, x1, y0 = 140, 940, 700
        d.rounded_rectangle([x0, y0, x1, y0 + 70], radius=12, fill=(225, 245, 255, 240))
        label(img, "ICE (0 °C)", W / 2, y0 + 12, (40, 70, 110), 40)
        d.rectangle([x0, y0 + 70, x1, 1180], fill=(40, 110, 220, 200))
        label(img, "WATER BELOW STAYS LIQUID", W / 2, 1080, (230, 240, 255), 38)
        for k in range(3):  # simple fish
            fx = (x0 + 120 + k * 260 + t * 60 * (1 if k % 2 == 0 else -1)) % (x1 - x0 - 120) + x0 + 60
            fy = 880 + k * 60
            d.ellipse([fx - 40, fy - 18, fx + 40, fy + 18], fill=(255, 190, 80, 255))
            d.polygon([(fx - 40, fy), (fx - 70, fy - 20), (fx - 70, fy + 20)], fill=(255, 190, 80, 255))
            d.ellipse([fx + 18, fy - 6, fx + 28, fy + 4], fill=(30, 30, 30, 255))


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
    scene_len = [max(7.0, d + 2.4) for d in durs]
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
        header(img, f"WHY DOES ICE FLOAT?  ·  {si + 1}/6" if si else "CHEMISTRY EXPLAINED", title, a)
        if tg >= starts[si] - 0.2:
            caption(img, text.replace("P H D route", "@phd.route_"), a)
        if si == len(SCENES) - 1 and t > scene_len[si] - 3.2:
            end_card(img, ease((t - (scene_len[si] - 3.2)) / 0.6))
        hf = ImageFont.truetype(INTER + "Inter-Bold.otf", 34)
        ImageDraw.Draw(img).text(((W - ImageDraw.Draw(img).textlength("@phd.route_", font=hf)) / 2, H - 120), "@phd.route_", font=hf, fill=(255, 255, 255, 150))
        return img.convert("RGB")

    if preview:
        for tg in preview:
            frame(tg).save(f"/tmp/ice_{tg}.jpg", quality=88)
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
        main("/tmp/ice_preview.mp4", preview=[float(x) for x in sys.argv[2:]])
    else:
        main(sys.argv[1])
