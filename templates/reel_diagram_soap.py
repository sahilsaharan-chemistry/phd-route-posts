"""Everyday chemistry, labelled diagram: how soap lifts grease. Source: OpenStax Organic Chemistry 27.2.
Usage: reel_diagram_soap.py out.mp4 | --preview out.mp4 0.3 0.9"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from reel_story import *  # noqa
STEPS = ["Water alone can't lift this grease. Soap can. Here's how.",
         "A soap molecule has two ends. The head loves water. The tail avoids water, but mixes with grease.",
         "So the tails dive into the grease, while the heads stay out in the water.",
         "As you scrub, the grease breaks into tiny coated balls, called micelles.",
         "Now water can carry them away. What should we explain next: shampoo or bleach? Follow P H D route!"]
X0, Y0, X1, Y1 = 50, 390, 1030, 1470
PY = 1290; CX = 540; RX, RY = 270, 190
rng = random.Random(3)


def base():
    g = np.linspace(0, 1, H)[:, None, None]
    a = (np.array([226, 241, 255]) * (1 - g) + np.array([190, 220, 246]) * g) * np.ones((1, W, 1))
    im = Image.fromarray(a.astype("uint8")).convert("RGBA")
    g = np.linspace(0, 1, Y1 - Y0)[:, None, None]
    w = (np.array([38, 150, 214]) * (1 - g) + np.array([8, 62, 128]) * g) * np.ones((1, X1 - X0, 1))
    wat = Image.fromarray(w.astype("uint8")).convert("RGBA")
    ray = Image.new("RGBA", wat.size); d = ImageDraw.Draw(ray)
    for x, s in ((120, 70), (330, 110), (600, 60), (800, 90)): d.polygon([(x, 0), (x + s, 0), (x + s - 190, 1000), (x - 260, 1000)], fill=(255, 255, 255, 34))
    wat.alpha_composite(ray.filter(ImageFilter.GaussianBlur(22)))
    d = ImageDraw.Draw(wat); p = PY - Y0
    d.ellipse([30, p - 40, X1 - X0 - 30, p + 150], fill=(176, 192, 212)); d.ellipse([30, p - 60, X1 - X0 - 30, p + 118], fill=(246, 249, 253)); d.ellipse([120, p - 34, X1 - X0 - 120, p + 80], fill=(226, 234, 244))
    m = Image.new("L", wat.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, wat.width - 1, wat.height - 1], 46, fill=255)
    im.paste(wat, (X0, Y0), m); d = ImageDraw.Draw(im)
    d.rounded_rectangle([X0, Y0, X1, Y1], 46, outline=NAVY, width=7)
    f = A(118); a_, b_ = "SOAP ", "VS GREASE"; w1 = d.textlength(a_, font=f); x = (W - w1 - d.textlength(b_, font=f)) / 2
    d.text((x, 170), a_, font=f, fill=(20, 100, 205)); d.text((x + w1, 170), b_, font=f, fill=(196, 116, 12))
    return im


BASE = base()


def orb(r, c):  # glossy grease ball
    s = 2; n = int(r * 2 * s); y, x = np.mgrid[0:n, 0:n] / (n / 2) - 1; q = x * x + y * y
    l = np.clip(1.12 - 0.62 * np.sqrt((x + .35) ** 2 + (y + .4) ** 2), .66, 1.18)
    a = np.dstack([np.clip(c[k] * l, 0, 255) for k in range(3)] + [np.clip((1 - q) * n / 3, 0, 1) * 248])
    im = Image.fromarray(a.astype("uint8"), "RGBA"); ImageDraw.Draw(im).ellipse([n * .24, n * .18, n * .44, n * .32], fill=(255, 246, 205, 215))
    return im.resize((int(r * 2),) * 2, Image.LANCZOS)


GREASE = (240, 172, 38); BALL = orb(92, GREASE)
DOME = orb(RX, GREASE).resize((RX * 2, RY * 2)).crop((0, 0, RX * 2, RY + 48))
_m = Image.new("L", DOME.size); _k = ImageDraw.Draw(_m); _k.pieslice([0, 0, RX * 2, RY * 2], 180, 360, fill=255); _k.ellipse([0, RY - 48, RX * 2 - 1, RY + 47], fill=255)
_f = Image.new("RGBA", DOME.size, (196, 132, 30, 250)); _f.alpha_composite(DOME); _f.putalpha(_m.filter(ImageFilter.GaussianBlur(1))); DOME = _f
HEADS = {}


def head(img, x, y, r):
    r = int(r)
    if r not in HEADS: HEADS[r] = R.sphere_sprite((70, 175, 255), r)
    s = HEADS[r]; img.alpha_composite(s, (max(0, int(x - s.width / 2)), max(0, int(y - s.height / 2))))


def soap(img, x, y, ang, s=1.0, wob=0.0):
    """Head centre (x, y); the tail points along ang."""
    d = ImageDraw.Draw(img); L = 88 * s; pts = []
    for i in range(61):
        u = i / 60; o = math.sin(u * 13 + wob) * 8 * s
        pts.append((x + math.cos(ang) * u * L - math.sin(ang) * o, y + math.sin(ang) * u * L + math.cos(ang) * o))
    d.line(pts, fill=(92, 52, 10), width=int(13 * s), joint="curve"); d.line(pts, fill=(255, 226, 150), width=int(7 * s), joint="curve")
    head(img, x, y, 23 * s)


def tag(img, n, text, x, y, col):
    d = ImageDraw.Draw(img); f = F(36, "ExtraBold"); w = d.textlength(text, font=f)
    d.rounded_rectangle([x, y, x + w + 92, y + 68], 20, fill=(255, 255, 255), outline=col, width=5)
    d.ellipse([x - 16, y + 6, x + 40, y + 62], fill=col); d.text((x + 12, y + 34), str(n), font=f, fill="white", anchor="mm")
    d.text((x + 60, y + 34), text, font=f, fill=NAVY, anchor="lm")


N = 17; ANG = [math.pi + math.pi * (i + .5) / N for i in range(N)]
START = [(rng.uniform(110, 970), rng.uniform(470, 760), rng.uniform(0, 6.3), rng.uniform(0, .35)) for _ in range(N)]
DROPS = [(275, 790), (560, 660), (810, 850)]


def draw(img, i, t, dur, tg):
    img.paste(BASE); d = ImageDraw.Draw(img); u = t / dur; bob = math.sin(tg * 2) * 6
    layer = Image.new("RGBA", img.size); ld = ImageDraw.Draw(layer)
    for k in range(16):  # small bubbles
        y = Y1 - 40 - ((tg * 46 + k * 67) % (Y1 - Y0 - 90)); x = 90 + (k * 173) % 900 + 8 * math.sin(tg * 2 + k)
        ld.ellipse([x - 6, y - 6, x + 6, y + 6], outline=(255, 255, 255, 110), width=2)
    img.alpha_composite(layer)
    lift = ease((u - .05) / .8) if i == 3 else (1 if i == 4 else 0)
    if lift < 1:
        k = 1 - .97 * lift; w, h = max(2, int(DOME.width * k)), max(2, int(DOME.height * k)); wob = 1 + .012 * math.sin(tg * 3)
        dm = DOME.resize((w, max(2, int(h * wob)))); img.alpha_composite(dm, (int(CX - w / 2), int(PY + 72 - dm.height)))
    if i == 0:
        for k in range(9):  # water drops bounce off the grease
            q = (tg * .75 + k / 9) % 1; a = math.pi + math.pi * (k * 4 % 9 + .5) / 9; dist = 1.12 + abs(q - .5) * 2.2
            x, y = CX + math.cos(a) * RX * dist, PY + 10 + math.sin(a) * RY * 1.12 * dist
            if X0 + 30 < x < X1 - 30:
                d.ellipse([x - 17, y - 13, x + 17, y + 21], fill=(214, 238, 255), outline=(255, 255, 255), width=3); d.polygon([(x - 12, y - 7), (x, y - 32), (x + 12, y - 7)], fill=(214, 238, 255))
        tag(img, "?", "Water slides off", 330, 480, (20, 100, 205))
    if i == 1:
        q = ease(t / .6); soap(img, 300, 700 + bob, 0, 4.4 * (0.55 + .45 * q), tg * 2)
        if u > .30: tag(img, 1, "Head loves water", 110, 850, (20, 100, 205))
        if u > .58: tag(img, 2, "Tail loves grease", 545, 535, (196, 116, 12))
    if i in (2, 3) and lift < .75:
        for (sx, sy, sa, dl), a in zip(START, ANG):
            q = ease((u - dl) / .5) if i == 2 else 1; k = 1 - .97 * lift
            ex, ey = CX + math.cos(a) * (RX + 34) * k, PY + 62 + math.sin(a) * (RY + 62) * k
            ta = math.atan2(PY + 40 - ey, CX - ex); da = (ta - sa + math.pi) % (2 * math.pi) - math.pi
            soap(img, sx + (ex - sx) * q, sy + (ey - sy) * q, sa + da * q, 1.0 if i == 2 else max(.45, k), tg * 3)
        if i == 2 and u > .55: tag(img, 3, "Tails in, heads out", 300, 480, (15, 130, 100))
    if i >= 3:
        for n, (x, y) in enumerate(DROPS):
            q = ease((u - .12 - n * .13) / .55) if i == 3 else 1
            if q <= 0: continue
            px, py = CX + (x - CX) * q, PY - 40 + (y - PY + 40) * q + math.sin(tg * 2 + n) * 9
            if i == 4: px += ease((u - .04 - (2 - n) * .06) / .42) * 1100
            if px > 1180: continue
            s = .35 + .65 * q; lay = Image.new("RGBA", img.size)
            for m in range(14):
                a = m * math.tau / 14 + tg * .35; soap(lay, px + math.cos(a) * 142 * s, py + math.sin(a) * 142 * s, a + math.pi, .8 * s, tg * 3)
            b = BALL.resize((int(184 * s * .82),) * 2); lay.alpha_composite(b, (max(0, int(px - b.width / 2)), int(py - b.height / 2)))
            clip = Image.new("L", img.size); ImageDraw.Draw(clip).rounded_rectangle([X0 + 5, Y0 + 5, X1 - 5, Y1 - 5], 42, fill=255)
            img.paste(Image.alpha_composite(img, lay), (0, 0), clip)
        if i == 3 and u > .62: tag(img, 4, "Micelle: grease trapped inside", 215, 1040, (120, 70, 200))
    if i == 4:
        d = ImageDraw.Draw(img)
        for k in range(7):
            x = X0 + 60 + ((tg * 620 + k * 260) % 760); y = 560 + k * 85; d.line([(x, y), (x + 120, y)], fill=(190, 228, 255), width=5)
        if u > .3:
            tag(img, 5, "Rinsed clean", 385, 1010, (15, 130, 100))
            for k, (x, y) in enumerate([(330, 1270), (540, 1240), (770, 1290)]):
                r = 34 * abs(math.sin(tg * 3 + k)); d.polygon([(x, y - r), (x + r / 5, y - r / 5), (x + r, y), (x + r / 5, y + r / 5), (x, y + r), (x - r / 5, y + r / 5), (x - r, y), (x - r / 5, y - r / 5)], fill=(255, 205, 50), outline=NAVY)


if __name__ == "__main__": cli(STEPS, draw)
