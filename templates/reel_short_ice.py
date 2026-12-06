"""Short fun-fact reel (~30-35 s), LIGHT theme: WHY DOES ICE FLOAT?
Model for all fun-fact reels from Dec 2026: action in the first second, <=8-word on-screen
keywords, short voice lines, cream grid background, loops back to the opening shot.
1080x1920, 30 fps, Kokoro af_heart, ducked ambient music, -16 LUFS.

Scenes: drop (ice cube falls into a glass and floats) -> liquid (crowded molecules) ->
ice (open hexagonal cage) -> density (bars + floating cube) -> lake (fish under ice) -> loop (glass again).
Usage: python3 reel_short_ice.py out.mp4      |  python3 reel_short_ice.py --preview t1 t2 ...
"""
import math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reel3d as R  # noqa: E402
from reel_explainer_ice import water_at, rand_rot, ice_lattice, build_audio  # noqa: E402
from penguins import mascot  # noqa: E402

W, H, FPS = 1080, 1920, 30
BG, GRID = (251, 248, 241), (236, 230, 216)
NAVY, MINT, MINT_L, YEL = (19, 37, 74), (20, 168, 150), (166, 238, 216), (255, 210, 31)
WATER, ICE = (96, 170, 245), (214, 240, 255)
HB = (30, 120, 230)
ANTON, INTER = R.ANTON, R.INTER
ATOM = {"O": (230, 70, 70), "H": (205, 214, 230)}

# (scene, big keyword on screen, voice line)
SCENES = [
    ("drop", "ICE SHOULD SINK.", "Most solids sink in their own liquid. So why does ice float?"),
    ("liquid", "LIQUID: PACKED TIGHT", "In liquid water, molecules tumble and crowd close together."),
    ("ice", "ICE: OPEN CAGE", "When it freezes, hydrogen bonds lock them into open hexagons, full of empty space."),
    ("density", "9% LESS DENSE", "So ice is about nine percent less dense than water, and it floats."),
    ("lake", "LAKES FREEZE TOP-DOWN", "That's why fish survive winter under the ice. Follow P H D route for more!"),
]


def ease(t):
    return R.ease(max(0.0, min(1.0, t)))


def background():
    img = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(img)
    for x in range(0, W, 54):
        d.line([(x, 0), (x, H)], fill=GRID, width=2)
    for y in range(0, H, 54):
        d.line([(0, y), (W, y)], fill=GRID, width=2)
    return img


def font(path, size):
    return ImageFont.truetype(path, size)


def keyword(img, text, a, y=230):
    """Big navy Anton keyword with a mint highlighter swipe that wipes in."""
    d = ImageDraw.Draw(img)
    size = 132
    f = font(ANTON, size)
    while d.textlength(text, font=f) > W - 110:
        size -= 6; f = font(ANTON, size)
    tw = d.textlength(text, font=f)
    x = (W - tw) / 2
    k = ease(a * 1.6)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([x - 26, y + size * 0.42, x - 26 + (tw + 52) * k, y + size * 1.12], 18,
                                          fill=MINT_L + (int(255 * a),))
    img.alpha_composite(lay)
    d.text((x, y - (1 - a) * 24), text, font=f, fill=NAVY + (int(255 * a),))


def caption(img, text, a):
    """Short subtitle (voice line) in navy on a white pill - most people watch muted."""
    d = ImageDraw.Draw(img)
    f = font(INTER + "Inter-Bold.otf", 46)
    lines, cur = [], ""
    for w_ in text.split():
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) <= W - 220 or not cur:
            cur = t
        else:
            lines.append(cur); cur = w_
    lines.append(cur)
    hgt = len(lines) * 62 + 44
    y = 1560 - hgt / 2
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle([80, y + 8, W - 80, y + hgt + 8], 30, fill=(19, 37, 74, int(40 * a)))
    ld.rounded_rectangle([80, y, W - 80, y + hgt], 30, fill=(255, 255, 255, int(245 * a)), outline=NAVY + (int(255 * a),), width=4)
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    for k, ln in enumerate(lines):
        d.text(((W - d.textlength(ln, font=f)) / 2, y + 22 + k * 62), ln, font=f, fill=NAVY + (int(255 * a),))


def label(img, text, x, y, color=NAVY, size=44, a=1.0, fname="Inter-Bold.otf"):
    d = ImageDraw.Draw(img)
    f = font(INTER + fname, size)
    d.text((x - d.textlength(text, font=f) / 2, y), text, font=f, fill=color + (int(255 * max(0, min(1, a))),))


# ---------------- molecules on a light background ----------------
def draw_atoms(img, pos, els, scale, cx, cy, bonds=(), hbonds=(), size=1.0):
    extent = max(1.0, np.max(np.linalg.norm(pos - pos.mean(axis=0), axis=1)))
    f = 9.0 / (9.0 - pos[:, 2] / extent * 3.0)
    sx, sy = cx + pos[:, 0] * scale * f, cy + pos[:, 1] * scale * f
    z = pos[:, 2]
    zmin, zmax = z.min(), z.max() + 1e-6
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i, j in hbonds:
        n = 9
        for k in range(0, n, 2):
            t0, t1 = k / n, (k + 1) / n
            d.line([(sx[i] + (sx[j] - sx[i]) * t0, sy[i] + (sy[j] - sy[i]) * t0),
                    (sx[i] + (sx[j] - sx[i]) * t1, sy[i] + (sy[j] - sy[i]) * t1)], fill=HB + (230,), width=6)
    for i, j in bonds:
        zz = ((z[i] + z[j]) / 2 - zmin) / (zmax - zmin)
        c = int(150 - 50 * zz)
        d.line([(sx[i], sy[i]), (sx[j], sy[j])], fill=(c, c + 8, c + 25, 255), width=int(8 + 5 * zz))
    img.alpha_composite(lay)
    for k in np.argsort(z):
        el = els[k]
        r = int(R.RADII.get(el, 0.35) * scale * f[k] * 0.55 * size) + 3
        zz = (z[k] - zmin) / (zmax - zmin)
        col = tuple(int(v * (0.82 + 0.18 * zz)) for v in ATOM.get(el, (170, 140, 230)))
        spr = R.sphere_sprite(col, max(5, r))
        # thin navy outline so white-ish H atoms read on cream
        ImageDraw.Draw(img).ellipse([sx[k] - r - 1, sy[k] - r - 1, sx[k] + r + 1, sy[k] + r + 1], outline=(60, 75, 110, 140), width=2)
        img.alpha_composite(spr, (int(sx[k] - spr.width / 2), int(sy[k] - spr.height / 2)))


def glass(img, t, drop_t=None, cx=W / 2, top=640, w=420, h=600, cube=170):
    """Glass of water; if drop_t is given the cube falls in at t=0 and settles floating (~9/10 under)."""
    d = ImageDraw.Draw(img)
    x0, x1, y1 = cx - w / 2, cx + w / 2, top + h
    surf = top + 150
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.polygon([(x0 + 8, surf), (x1 - 8, surf), (x1 - 30, y1 - 6), (x0 + 30, y1 - 6)], fill=WATER + (150,))
    img.alpha_composite(lay)
    # cube position
    rest = surf - cube * 0.1
    if drop_t is None:
        cy0 = rest + math.sin(t * 2.2) * 6
        splash = 0
    else:
        tt = drop_t
        fall = 0.55
        if tt < fall:
            start = 400
            cy0 = start + (rest - start) * (tt / fall) ** 2
            splash = 0
        else:
            u = tt - fall
            cy0 = rest + 70 * math.exp(-3.2 * u) * math.cos(7 * u)  # dunk then bob up
            splash = max(0.0, 1 - u / 0.6)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle([cx - cube / 2, cy0, cx + cube / 2, cy0 + cube], 24, fill=ICE + (225,), outline=NAVY + (255,), width=6)
    ld.line([(cx - cube / 2 + 30, cy0 + 30), (cx - cube / 2 + 30, cy0 + 80)], fill=(255, 255, 255, 255), width=10)
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    d.line([(x0 - 10, surf), (x1 + 10, surf)], fill=(40, 110, 200, 180), width=4)
    if splash > 0:
        for k in range(7):
            ang = math.radians(200 + k * 23)
            rr = 60 + (1 - splash) * 130
            px, py = cx + rr * math.cos(ang) * 1.6, surf - 20 + rr * math.sin(ang) * 0.9
            d.ellipse([px - 11, py - 15, px + 11, py + 15], fill=WATER + (int(255 * splash),))
    # glass outline
    d.line([(x0, top), (x0 + 22, y1), (x1 - 22, y1), (x1, top)], fill=NAVY, width=9, joint="curve")


class Scenes:
    def __init__(self):
        rng = np.random.default_rng(7)
        cs = []
        while len(cs) < 30:
            p = rng.uniform(-4.0, 4.0, 3)
            if all(np.linalg.norm(p - q) > 2.75 for q in cs):
                cs.append(p)
        self.liq_c = np.array(cs)
        self.liq_r = [rand_rot(rng) for _ in cs]
        self.liq_v = rng.normal(0, 1, (len(cs), 3))
        self.ice_O, self.ice_hb, self.ice_H = ice_lattice(3, 3, 1)

    def drop(self, img, t, dur):
        glass(img, t, drop_t=t, top=700)
        label(img, "?", 860, 640, MINT, 150, ease((t - 1.0) / 0.4), "Inter-ExtraBold.otf")

    def liquid(self, img, t, dur):
        pos, els, bonds, hb = [], [], [], []
        cent = self.liq_c + 0.45 * np.sin(t * 2.4 + self.liq_v * 3)
        for c, rm, v in zip(cent, self.liq_r, self.liq_v):
            w = water_at(c, rm @ R.rot(t * 1.2 * v[0], t * 0.9 * v[1]))
            b = len(pos)
            pos += list(w); els += ["O", "H", "H"]; bonds += [(b, b + 1), (b, b + 2)]
        pos = np.array(pos)
        Os = np.arange(0, len(pos), 3)
        rng = random.Random(int(t * 4))
        for h in range(len(pos)):
            if h % 3:
                dist = np.linalg.norm(pos[Os] - pos[h], axis=1)
                j = Os[np.argmin(np.where(Os // 3 == h // 3, 99, dist))]
                if np.linalg.norm(pos[j] - pos[h]) < 2.3 and rng.random() < 0.5:
                    hb.append((h, j))
        P = pos @ R.rot(t * 0.3, 0.3).T
        draw_atoms(img, P, els, 84, W / 2, 920, bonds, hb, 1.1)

    def ice(self, img, t, dur):
        O = self.ice_O
        pos = list(O); els = ["O"] * len(O); bonds, hb = [], []
        for hpos, donor in self.ice_H:
            bonds.append((donor, len(pos))); pos.append(hpos); els.append("H")
        pos = np.array(pos)
        for i, j in self.ice_hb:
            for hi, (hpos, donor) in enumerate(self.ice_H):
                if donor in (i, j):
                    acc = j if donor == i else i
                    if np.linalg.norm(hpos - O[acc]) < 2.0:
                        hb.append((len(O) + hi, acc))
        k = ease(t / 1.2)
        P = (pos * (0.7 + 0.3 * k)) @ R.rot(0.45 * math.sin(t * 0.6), 0.22 + 0.18 * math.sin(t * 0.4)).T
        draw_atoms(img, P, els, 62, W / 2, 920, bonds, hb, 1.25)
        # pulse a highlight on one empty hexagonal channel
        a = 0.5 + 0.5 * math.sin(t * 4)
        label(img, "empty space", W / 2, 1345, MINT, 46, ease((t - 1.2) / 0.5) * (0.6 + 0.4 * a))

    def density(self, img, t, dur):
        d = ImageDraw.Draw(img)
        k = ease((t - 0.2) / 1.4)
        base, maxh = 1230, 520
        for x, val, lab, col in ((270, 0.917, "ICE", (150, 205, 245)), (480, 1.000, "WATER", (40, 120, 230))):
            h = maxh * val * k
            d.rounded_rectangle([x - 72, base - h, x + 72, base], 18, fill=col, outline=NAVY, width=5)
            label(img, f"{val * k:.3f}", x, base - h - 62, NAVY, 44)
            label(img, lab, x, base + 16, NAVY, 38)
        label(img, "g/cm³", 375, base + 66, (90, 100, 130), 32, 1, "Inter-SemiBold.otf")
        glass(img, t, None, cx=800, top=700, w=330, h=530, cube=130)

    def lake(self, img, t, dur):
        d = ImageDraw.Draw(img)
        x0, x1, y0 = 110, 970, 660
        d.rounded_rectangle([x0, y0 + 80, x1, 1260], 28, fill=(70, 150, 235), outline=NAVY, width=6)
        d.rounded_rectangle([x0, y0, x1, y0 + 96], 22, fill=ICE, outline=NAVY, width=6)
        label(img, "ICE", W / 2, y0 + 22, NAVY, 46)
        label(img, "liquid water below", W / 2, 1180, (255, 255, 255), 40)
        for k in range(3):
            dirn = 1 if k % 2 == 0 else -1
            span = x1 - x0 - 200
            fx = x0 + 100 + ((k * 270 + t * 90 * dirn) % span)
            fy = 890 + k * 85
            col = [(255, 190, 80), (255, 140, 120), (255, 220, 90)][k]
            d.ellipse([fx - 48, fy - 22, fx + 48, fy + 22], fill=col, outline=NAVY, width=4)
            tail = -1 if dirn > 0 else 1
            d.polygon([(fx + 48 * tail, fy), (fx + 82 * tail, fy - 24), (fx + 82 * tail, fy + 24)], fill=col, outline=NAVY)
            ex = fx - 26 * tail
            d.ellipse([ex - 6, fy - 9, ex + 6, fy + 3], fill=NAVY)


def end_strip(img, a):
    """Mascot + handle slide-up during the last ~2 s of the lake scene."""
    m = mascot("happy", "none")
    m = m.resize((int(m.width * 0.55), int(m.height * 0.55)), Image.LANCZOS)
    m.putalpha(m.split()[3].point(lambda v: int(v * a)))
    img.alpha_composite(m, (int(W - m.width - 60), int(1330 - m.height + (1 - a) * 120)))


def main(out_path, preview=None):
    lines = [s[2] for s in SCENES]
    wavs = R.kokoro_lines(lines, "af_heart", 1.0, out_path)
    if wavs is None:
        raise SystemExit("Kokoro not available: run templates/setup_kokoro.sh first")
    durs = [float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", w]).decode()) for w in wavs]
    lead = 0.25
    scene_len = [max(4.0, d + 0.7) for d in durs]
    scene_len[0] = max(scene_len[0], durs[0] + 0.6)
    scene_len[-1] += 1.2
    starts, acc = [], 0.0
    for L in scene_len:
        starts.append(acc + lead); acc += L
    loop_len = 1.4  # back to the glass so the reel loops
    total = acc + loop_len
    print("scene lengths", [round(x, 1) for x in scene_len], "total", round(total, 1))
    S = Scenes()
    bg = background()

    def frame(tg):
        img = bg.copy()
        if tg >= acc:  # loop shot: same glass, cube bobbing, keyword returns
            t = tg - acc
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            glass(lay, t + 5, drop_t=None, top=700)
            img.alpha_composite(lay)
            keyword(img, SCENES[0][1], ease(t / 0.3))
            return img.convert("RGB")
        si, t0 = 0, 0.0
        while si < len(scene_len) - 1 and tg >= t0 + scene_len[si]:
            t0 += scene_len[si]; si += 1
        t = tg - t0
        name, kw, text = SCENES[si]
        a = ease(t / 0.25) * (1 - ease((t - (scene_len[si] - 0.25)) / 0.25))
        if si == 0:
            a = 1 - ease((t - (scene_len[si] - 0.25)) / 0.25)  # action from frame 0
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        getattr(S, name)(layer, t, scene_len[si])
        layer.putalpha(layer.split()[3].point(lambda v: int(v * a)))
        img.alpha_composite(layer)
        keyword(img, kw, a if si else min(1.0, a) * 1.0)
        if tg >= starts[si] - 0.1:
            caption(img, text.replace("P H D route", "@phd.route_"), a)
        if si == len(SCENES) - 1:
            end_strip(img, ease((t - (scene_len[si] - 2.2)) / 0.4))
        hf = font(INTER + "Inter-Bold.otf", 34)
        d = ImageDraw.Draw(img)
        d.text(((W - d.textlength("@phd.route_", font=hf)) / 2, H - 130), "@phd.route_", font=hf, fill=(19, 37, 74, 170))
        return img.convert("RGB")

    if preview:
        for tg in preview:
            frame(tg).save(f"/tmp/ice_short_{tg}.jpg", quality=88)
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
        main("/tmp/ice_short_preview.mp4", preview=[float(x) for x in sys.argv[2:]])
    else:
        main(sys.argv[1])
