"""Everyday chemistry diagram: why cut apples turn brown. Sources: Scientific American (enzymatic browning by polyphenol oxidase), Science Buddies.
Usage: reel_diagram_apple.py out.mp4 | --preview out.mp4 0.3 0.9"""
from diagram_kit import *  # noqa
STEPS = ["You cut an apple, and soon it turns brown. It isn't dirt. It's chemistry.",
         "Inside each cell, an enzyme and natural compounds called phenols are kept apart.",
         "Your knife breaks the cells open. The two mix, and air brings in oxygen.",
         "With oxygen, the enzyme changes the phenols, and they end up as brown pigments.",
         "Lemon juice is acidic, so it slows the enzyme down. Do you still eat brown apples: yes or no? Follow P H D route!"]
BASE = panel("APPLE ", "VS AIR", (214, 240, 200), (120, 184, 120), (196, 40, 48), (128, 84, 30))
FLESH, BROWN, SKIN = (255, 246, 212), (176, 116, 56), (206, 40, 50)
ENZ, PHE, OX, PIG = (40, 120, 230), (245, 200, 60), (232, 70, 70), (120, 70, 30)


def outline(cx, cy, s, k=1.0):
    pts = []
    for i in range(121):
        a = i / 120 * math.tau; sx, sy = math.sin(a), -math.cos(a)
        r = 1 - .20 * math.exp(-((min(a, math.tau - a)) / .34) ** 2) - .08 * math.exp(-((a - math.pi) / .25) ** 2)
        pts.append((cx + sx * r * s * 1.02 * k * (1 - .10 * max(0, sy)), cy + sy * r * s * .98 * k))
    return pts


def apple(img, cx, cy, s, brown, seed=0):
    lay = Image.new("RGBA", img.size); d = ImageDraw.Draw(lay)
    d.ellipse([cx - s * .9, cy + s * .86, cx + s * .9, cy + s * 1.08], fill=(40, 80, 40, 70))
    d.line([(cx, cy - s * .74), (cx + s * .05, cy - s * 1.02), (cx + s * .14, cy - s * 1.16)], fill=(100, 66, 34), width=int(s * .08), joint="curve")
    d.polygon([(cx + s * .1, cy - s * 1.0), (cx + s * .32, cy - s * 1.24), (cx + s * .62, cy - s * 1.16), (cx + s * .4, cy - s * .96)], fill=(70, 160, 70), outline=NAVY)
    d.polygon(outline(cx, cy, s), fill=SKIN, outline=NAVY, width=6); d.polygon(outline(cx, cy, s, .92), fill=FLESH)
    if brown > 0:
        b = Image.new("L", img.size, 0); bd = ImageDraw.Draw(b)
        bd.polygon(outline(cx, cy, s, .92), fill=int(150 * brown))
        for k in range(16):
            a = k * 2.4 + seed; q = s * .74 * math.sqrt((k + .5) / 16); r = s * (.10 + .15 * brown)
            bd.ellipse([cx + math.cos(a) * q - r, cy + math.sin(a) * q - r, cx + math.cos(a) * q + r, cy + math.sin(a) * q + r], fill=int(235 * brown))
        b = b.filter(ImageFilter.GaussianBlur(s * .07)); m = Image.new("L", img.size, 0); ImageDraw.Draw(m).polygon(outline(cx, cy, s, .92), fill=255)
        from PIL import ImageChops
        lay.paste(Image.new("RGBA", img.size, BROWN + (255,)), (0, 0), ImageChops.multiply(b, m)); d = ImageDraw.Draw(lay)
    d.ellipse([cx - s * .2, cy - s * .26, cx + s * .2, cy + s * .3], outline=mix((214, 196, 140), (120, 76, 36), brown), width=5)
    for sx in (-1, 1): d.ellipse([cx + sx * s * .1 - s * .05, cy - s * .1, cx + sx * s * .1 + s * .05, cy + s * .12], fill=(92, 54, 26), outline=NAVY, width=3)
    img.alpha_composite(lay)


BX = [170, 560, 910, 1290]  # the cell
P_E = [(300 + 62 * (k % 2), 760 + 92 * k) for k in range(5)]
P_P = [(625 + 88 * (k % 3), 740 + 105 * (k // 3) + 18 * (k % 2)) for k in range(12)]


def cell(img, brk, t):
    lay = Image.new("RGBA", img.size); d = ImageDraw.Draw(lay); f = int(255 * (1 - .75 * brk))
    d.rounded_rectangle(BX, 90, fill=(236, 252, 224, 235), outline=(60, 130, 60, 255), width=14)
    d.rounded_rectangle([225, 690, 430, 1200], 80, fill=(206, 226, 255, f), outline=BLUE + (f,), width=8)
    d.rounded_rectangle([540, 665, 865, 1210], 100, fill=(255, 244, 204, f), outline=AMBER + (f,), width=8)
    img.alpha_composite(lay)
    if brk > 0:
        d = ImageDraw.Draw(img); y = 540 + 780 * min(1, brk * 1.3)
        z = [(540 + (22 if k % 2 else -22), 540 + k * 60) for k in range(14) if 540 + k * 60 <= y]
        if len(z) > 1: d.line(z, fill=(120, 184, 120), width=34, joint="curve"); d.line(z, fill=(255, 255, 255), width=6)


def draw(img, i, t, dur, tg):
    img.paste(BASE); u = t / dur
    if i == 0:
        apple(img, 540, 950, 340, .25 + .75 * ease(u / .8))
        tag(img, "?", "Why does it go brown?", None, 1370, RED); return
    if i == 4:
        apple(img, 300, 960, 205, .95, 1); apple(img, 780, 960, 205, .10, 2); d = ImageDraw.Draw(img)
        d.ellipse([700, 455, 890, 595], fill=(255, 222, 60), outline=NAVY, width=6); d.ellipse([878, 505, 906, 545], fill=(255, 222, 60), outline=NAVY, width=5)
        for k in range(4):
            q = (tg * .8 + k / 4) % 1; x, y = 735 + k * 36, 600 + q * 190
            d.ellipse([x - 11, y - 9, x + 11, y + 15], fill=(255, 236, 110), outline=AMBER, width=3); d.polygon([(x - 8, y - 5), (x, y - 24), (x + 8, y - 5)], fill=(255, 236, 110))
        tag(img, "✗".replace("✗", "1"), "No lemon", 190, 1235, (128, 84, 30))
        if u > .12: tag(img, 2, "Lemon juice", 650, 1235, GREEN)
        return
    brk = ease((u - .05) / .3) if i == 2 else (1 if i == 3 else 0); cell(img, brk, t)
    go = ease((u - .3) / .6) if i == 2 else (1 if i == 3 else 0)
    for k, (x, y) in enumerate(P_E):
        tx, ty = 320 + (k * 239) % 480, 730 + k * 108
        ball(img, x + (tx - x) * go + 9 * math.sin(tg * 2 + k), y + (ty - y) * go + 9 * math.cos(tg * 1.7 + k), 40, ENZ)
    for k, (x, y) in enumerate(P_P):
        tx, ty = 255 + (k * 193) % 570, 690 + (k * 97) % 520
        c = mix(PHE, PIG, (u - .12 - k * .045) / .15) if i == 3 else PHE
        ball(img, x + (tx - x) * go + 8 * math.sin(tg * 2.3 + k * 2), y + (ty - y) * go + 8 * math.cos(tg * 2 + k), 28, c)
    if i >= 2:
        for k in range(6):
            q = ease((u - .35 - k * .05) / .4) if i == 2 else 1 - ease((u - .1 - k * .1) / .15)
            if q <= 0: continue
            x = 230 + k * 125 + 8 * math.sin(tg * 2 + k); y = 440 + ((400 + (k * 131) % 380) * (q if i == 2 else 1)); r = 20 * (1 if i == 2 else q)
            ball(img, x - r * .75, y, r, OX); ball(img, x + r * .75, y, r, OX)
    if i == 1:
        if u > .12: tag(img, 1, "Enzyme", 215, 590 - 0, BLUE)
        if u > .5: tag(img, 2, "Phenols", 585, 590, AMBER)
        tag(img, "+", "Inside one apple cell", None, 440, GREEN)
    if i == 2 and u > .5: tag(img, 3, "Mixed, plus oxygen", None, 1370, RED)
    if i == 3 and u > .45: tag(img, 4, "Brown pigments", None, 1370, (128, 84, 30))


if __name__ == "__main__": cli(STEPS, draw)
