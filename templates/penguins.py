"""Penguin mascot options for @phd.route_. Each function returns an RGBA image (about 500x560).
A: Classic cute   B: Professor   C: Flat modern   D: Chibi scholar
"""
import math
from PIL import Image, ImageDraw, ImageFont

INK, WHITE, ORANGE, BELLY = "#1C2433", "#FFFFFF", "#F59E0B", "#F4F7FB"
S = 3  # supersampling


def _canvas(w=500, h=560):
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def _done(im):
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)


def E(d, box, **kw):
    d.ellipse([v * S for v in box], **kw)


def P(d, pts, **kw):
    d.polygon([(x * S, y * S) for x, y in pts], **kw)


def L(d, pts, width, **kw):
    d.line([(x * S, y * S) for x, y in pts], width=width * S, joint="curve", **kw)


def rot_ellipse(cx, cy, rx, ry, ang, n=48):
    a = math.radians(ang)
    return [(cx + rx * math.cos(t) * math.cos(a) - ry * math.sin(t) * math.sin(a),
             cy + rx * math.cos(t) * math.sin(a) + ry * math.sin(t) * math.cos(a))
            for t in [2 * math.pi * k / n for k in range(n)]]


def eye(d, x, y, r, shine=True, look=(0, 0)):
    E(d, [x - r, y - r, x + r, y + r], fill=INK)
    if shine:
        E(d, [x - r * 0.45 + look[0], y - r * 0.6 + look[1], x + r * 0.05 + look[0], y - r * 0.1 + look[1]], fill=WHITE)
        E(d, [x + r * 0.2, y + r * 0.2, x + r * 0.45, y + r * 0.45], fill=WHITE)


# ---------------- A: Classic cute ----------------
def penguin_a():
    im, d = _canvas()
    cx = 250
    E(d, [130, 520, 370, 548], fill=(0, 0, 0, 40))
    for dx in (-55, 55):
        E(d, [cx + dx - 42, 495, cx + dx + 42, 535], fill=ORANGE)
    P(d, rot_ellipse(cx - 150, 330, 34, 95, 25), fill=INK)
    P(d, rot_ellipse(cx + 150, 330, 34, 95, -25), fill=INK)
    E(d, [cx - 165, 110, cx + 165, 520], fill=INK)
    E(d, [cx - 120, 200, cx + 120, 510], fill=BELLY)
    # face mask (heart shape)
    E(d, [cx - 112, 150, cx + 4, 290], fill=BELLY)
    E(d, [cx - 4, 150, cx + 112, 290], fill=BELLY)
    eye(d, cx - 50, 225, 20)
    eye(d, cx + 50, 225, 20)
    for dx in (-82, 82):
        E(d, [cx + dx - 20, 255, cx + dx + 20, 275], fill="#FFB3BE")
    P(d, [(cx - 22, 258), (cx + 22, 258), (cx, 284)], fill=ORANGE)
    # small mortarboard tilted
    cap = Image.new("RGBA", im.size, (0, 0, 0, 0))
    cd = ImageDraw.Draw(cap)
    P(cd, [(cx - 120, 110), (cx, 62), (cx + 120, 110), (cx, 152)], fill=INK)
    P(cd, [(cx - 60, 118), (cx + 60, 118), (cx + 60, 150), (cx - 60, 150)], fill="#2B3547")
    L(cd, [(cx + 95, 108), (cx + 105, 175)], 6, fill="#F5C542")
    E(cd, [cx + 94, 168, cx + 116, 190], fill="#F5C542")
    im.alpha_composite(cap.rotate(-8, center=(cx * S, 110 * S), resample=Image.BICUBIC))
    return _done(im)


# ---------------- B: Professor ----------------
def penguin_b():
    im, d = _canvas()
    cx = 250
    E(d, [120, 522, 380, 550], fill=(0, 0, 0, 40))
    for dx in (-50, 50):
        E(d, [cx + dx - 40, 500, cx + dx + 40, 536], fill=ORANGE)
    E(d, [cx - 150, 90, cx + 150, 520], fill=INK)
    # lab coat: long white coat with lapels
    P(d, [(cx - 155, 520), (cx - 150, 300), (cx - 95, 245), (cx - 30, 330), (cx, 520)], fill=WHITE, outline="#9AA6B8")
    P(d, [(cx + 155, 520), (cx + 150, 300), (cx + 95, 245), (cx + 30, 330), (cx, 520)], fill=WHITE, outline="#9AA6B8")
    P(d, [(cx - 95, 245), (cx - 30, 330), (cx - 60, 340), (cx - 112, 262)], fill="#E8EDF4")
    P(d, [(cx + 95, 245), (cx + 30, 330), (cx + 60, 340), (cx + 112, 262)], fill="#E8EDF4")
    E(d, [cx - 70, 250, cx + 70, 500], fill=BELLY)
    # bow tie
    P(d, [(cx, 262), (cx - 34, 246), (cx - 34, 280)], fill="#C9502F")
    P(d, [(cx, 262), (cx + 34, 246), (cx + 34, 280)], fill="#C9502F")
    E(d, [cx - 8, 254, cx + 8, 270], fill="#9E3B22")
    # pocket + pens
    d.rectangle([(cx + 70) * S, 370 * S, (cx + 120) * S, 410 * S], outline="#9AA6B8", width=3 * S)
    L(d, [(cx + 82, 355), (cx + 82, 380)], 5, fill="#2E6FD8")
    L(d, [(cx + 100, 352), (cx + 100, 380)], 5, fill="#C9502F")
    # face
    E(d, [cx - 95, 125, cx + 95, 245], fill=BELLY)
    # round glasses
    for dx in (-42, 42):
        E(d, [cx + dx - 30, 160, cx + dx + 30, 220], outline=INK, width=6 * S)
        eye(d, cx + dx, 192, 12)
    L(d, [(cx - 12, 186), (cx + 12, 186)], 5, fill=INK)
    P(d, [(cx - 18, 214), (cx + 18, 214), (cx, 236)], fill=ORANGE)
    # flipper holding a test tube
    P(d, rot_ellipse(cx + 165, 330, 30, 85, -35), fill=INK)
    P(d, rot_ellipse(cx - 160, 360, 30, 85, 18), fill=INK)
    tube = [(cx + 185, 210), (cx + 215, 210), (cx + 215, 320), (cx + 200, 338), (cx + 185, 320)]
    P(d, tube, fill="#EAF6FF", outline="#7C8CA3")
    P(d, [(cx + 187, 270), (cx + 213, 270), (cx + 213, 318), (cx + 200, 334), (cx + 187, 318)], fill="#6C5CE7")
    E(d, [cx + 194, 248, cx + 204, 258], outline="#6C5CE7", width=2 * S)
    E(d, [cx + 200, 230, cx + 208, 238], outline="#6C5CE7", width=2 * S)
    return _done(im)


# ---------------- C: Flat modern ----------------
def penguin_c():
    im, d = _canvas()
    cx = 250
    E(d, [140, 522, 360, 548], fill=(0, 0, 0, 35))
    for dx in (-45, 45):
        P(d, [(cx + dx - 40, 535), (cx + dx + 40, 535), (cx + dx, 505)], fill=ORANGE)
    # egg body
    E(d, [cx - 140, 80, cx + 140, 530], fill="#22324D")
    E(d, [cx - 100, 210, cx + 100, 520], fill=WHITE)
    P(d, [(cx - 140, 300), (cx - 185, 420), (cx - 125, 400)], fill="#22324D")
    P(d, [(cx + 140, 300), (cx + 185, 420), (cx + 125, 400)], fill="#22324D")
    # simple dot eyes + chevron beak
    E(d, [cx - 58, 170, cx - 30, 198], fill=WHITE)
    E(d, [cx + 30, 170, cx + 58, 198], fill=WHITE)
    E(d, [cx - 50, 178, cx - 36, 192], fill=INK)
    E(d, [cx + 38, 178, cx + 52, 192], fill=INK)
    P(d, [(cx - 20, 205), (cx + 20, 205), (cx, 232)], fill=ORANGE)
    # teal scarf
    d.rounded_rectangle([(cx - 120) * S, 245 * S, (cx + 120) * S, 285 * S], radius=20 * S, fill="#14B8A6")
    P(d, [(cx + 50, 270), (cx + 92, 270), (cx + 104, 370), (cx + 62, 376)], fill="#14B8A6")
    P(d, [(cx + 62, 376), (cx + 104, 370), (cx + 108, 392), (cx + 64, 398)], fill="#0F766E")
    # little benzene-ring badge
    hx, hy, hr = cx - 30, 390, 22
    pts = [(hx + hr * math.cos(math.radians(60 * k + 30)), hy + hr * math.sin(math.radians(60 * k + 30))) for k in range(7)]
    L(d, pts, 4, fill="#F59E0B")
    E(d, [hx - 11, hy - 11, hx + 11, hy + 11], outline="#F59E0B", width=3 * S)
    return _done(im)


# ---------------- D: Chibi scholar ----------------
def penguin_d():
    im, d = _canvas()
    cx = 250
    E(d, [150, 524, 350, 550], fill=(0, 0, 0, 40))
    for dx in (-38, 38):
        E(d, [cx + dx - 30, 505, cx + dx + 30, 535], fill=ORANGE)
    # small body
    E(d, [cx - 105, 330, cx + 105, 530], fill=INK)
    E(d, [cx - 70, 360, cx + 70, 522], fill=BELLY)
    # book held in front
    P(d, [(cx - 95, 410), (cx, 430), (cx + 95, 410), (cx + 95, 490), (cx, 510), (cx - 95, 490)], fill="#C9502F")
    P(d, [(cx - 85, 418), (cx - 4, 436), (cx - 4, 500), (cx - 85, 482)], fill="#FFF6E6")
    P(d, [(cx + 85, 418), (cx + 4, 436), (cx + 4, 500), (cx + 85, 482)], fill="#FFF6E6")
    for k in range(3):
        L(d, [(cx - 72, 446 + k * 14), (cx - 18, 458 + k * 14)], 3, fill="#B7AFA0")
        L(d, [(cx + 18, 458 + k * 14), (cx + 72, 446 + k * 14)], 3, fill="#B7AFA0")
    E(d, [cx - 125, 420, cx - 80, 470], fill=INK)
    E(d, [cx + 80, 420, cx + 125, 470], fill=INK)
    # big head
    E(d, [cx - 175, 60, cx + 175, 380], fill=INK)
    E(d, [cx - 140, 130, cx + 4, 360], fill=BELLY)
    E(d, [cx - 4, 130, cx + 140, 360], fill=BELLY)
    # sparkly eyes
    for dx in (-62, 62):
        E(d, [cx + dx - 34, 205, cx + dx + 34, 285], fill=INK)
        E(d, [cx + dx - 20, 214, cx + dx + 2, 240], fill=WHITE)
        E(d, [cx + dx + 8, 258, cx + dx + 20, 270], fill=WHITE)
        E(d, [cx + dx - 26, 262, cx + dx + 26, 284], fill="#3B4A66")
    P(d, [(cx - 16, 300), (cx + 16, 300), (cx, 320)], fill=ORANGE)
    # graduation cap
    P(d, [(cx - 150, 85), (cx, 30), (cx + 150, 85), (cx, 140)], fill="#22324D")
    d.rectangle([(cx - 75) * S, 92 * S, (cx + 75) * S, 128 * S], fill="#2F4266")
    L(d, [(cx + 120, 84), (cx + 135, 160)], 7, fill="#F5C542")
    E(d, [cx + 122, 152, cx + 150, 180], fill="#F5C542")
    # sparkle
    for (x, y, r) in ((cx - 190, 120, 22), (cx + 190, 230, 16)):
        P(d, [(x, y - r), (x + r * 0.25, y - r * 0.25), (x + r, y), (x + r * 0.25, y + r * 0.25), (x, y + r), (x - r * 0.25, y + r * 0.25), (x - r, y), (x - r * 0.25, y - r * 0.25)], fill="#F5C542")
    return _done(im)


OPTIONS = {"A": penguin_a, "B": penguin_b, "C": penguin_c, "D": penguin_d}

if __name__ == "__main__":
    names = {"A": "Classic cute", "B": "Professor", "C": "Flat modern", "D": "Chibi scholar"}
    sheet = Image.new("RGB", (1200, 1400), "#FBF8F1")
    sd = ImageDraw.Draw(sheet)
    tf = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 44)
    lf = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 38)
    t = "Choose your mascot"
    sd.text(((1200 - sd.textlength(t, font=tf)) / 2, 40), t, font=tf, fill="#13254A")
    for k, (key, fn) in enumerate(OPTIONS.items()):
        x0, y0 = 40 + (k % 2) * 580, 130 + (k // 2) * 630
        sd.rounded_rectangle([x0, y0, x0 + 540, y0 + 600], radius=30, fill="#EAF2FB" if k in (0, 3) else "#FDF0E3")
        p = fn()
        sheet.paste(p, (x0 + 20, y0 + 10), p)
        lab = f"{key}  ·  {names[key]}"
        sd.text((x0 + (540 - sd.textlength(lab, font=lf)) / 2, y0 + 545), lab, font=lf, fill="#13254A")
    sheet.save("/home/claude/penguin_options.png")
    print("saved")


# ---------------- official mascot (option D, no cheeks) ----------------
def mascot(mood="happy", prop="none"):
    """Official @phd.route_ mascot: Chibi scholar penguin. Optional prop badge top-right."""
    base = penguin_d()
    W0, H0 = base.width + 160, base.height
    im = Image.new("RGBA", (W0 * S, H0 * S), (0, 0, 0, 0))
    im.paste(base.resize((base.width * S, base.height * S), Image.LANCZOS), (0, 0))
    d = ImageDraw.Draw(im)
    if prop and prop != "none":
        bx, by, br = 560, 120, 62
        E(d, [bx - br, by - br, bx + br, by + br], fill=WHITE, outline=INK, width=5 * S)
        if prop == "check":
            L(d, [(bx - 28, by), (bx - 8, by + 22), (bx + 30, by - 22)], 10, fill="#14B8A6")
        elif prop == "envelope":
            d.rectangle([(bx - 36) * S, (by - 24) * S, (bx + 36) * S, (by + 24) * S], outline=INK, width=5 * S)
            L(d, [(bx - 36, by - 24), (bx, by + 4), (bx + 36, by - 24)], 5, fill=INK)
        elif prop in ("paper", "cv"):
            d.rectangle([(bx - 26) * S, (by - 34) * S, (bx + 26) * S, (by + 34) * S], outline=INK, width=5 * S)
            for k in range(3):
                L(d, [(bx - 14, by - 14 + k * 14), (bx + 14, by - 14 + k * 14)], 4, fill="#2E6FD8")
        elif prop == "question":
            d.text(((bx - 16) * S, (by - 44) * S), "?", font=ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 80 * S), fill="#2E6FD8")
        elif prop == "clock":
            E(d, [bx - 34, by - 34, bx + 34, by + 34], outline=INK, width=5 * S)
            L(d, [(bx, by - 22), (bx, by), (bx + 16, by + 10)], 5, fill="#C9502F")
        elif prop == "globe":
            E(d, [bx - 34, by - 34, bx + 34, by + 34], outline=INK, width=5 * S)
            E(d, [bx - 14, by - 34, bx + 14, by + 34], outline=INK, width=4 * S)
            L(d, [(bx - 34, by), (bx + 34, by)], 4, fill=INK)
        elif prop == "heart":
            E(d, [bx - 30, by - 22, bx, by + 8], fill="#C9502F"); E(d, [bx, by - 22, bx + 30, by + 8], fill="#C9502F")
            P(d, [(bx - 29, by - 2), (bx + 29, by - 2), (bx, by + 32)], fill="#C9502F")
        elif prop == "flask":
            L(d, [(bx - 8, by - 34), (bx - 8, by - 10), (bx - 30, by + 30), (bx + 30, by + 30), (bx + 8, by - 10), (bx + 8, by - 34)], 5, fill=INK)
            P(d, [(bx - 22, by + 14), (bx + 22, by + 14), (bx + 28, by + 28), (bx - 28, by + 28)], fill="#14B8A6")
    out = _done(im)
    return out
