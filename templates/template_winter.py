"""WINTER TEMPLATE for @phd.route_ (no mascot by default; set "mascot": true on a slide to add the lab-coat penguin).
Winter-theme carousel (light blue sky, snow, white cards) with an original penguin mascot in a graduation cap.
Usage: python3 make_carousel_winter.py slides.json outdir date
Slide keys: kicker?, title, body?, tip?, mood (happy|think|excited|wave|point), prop (envelope|paper|cv|question|clock|globe|check|heart|none)
"""
import json, sys, math, random
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
SKY, NAVY, INK, BLUE, BLUE_L = "#C6DEFA", "#12467F", "#1E2A3A", "#5B8FD6", "#E3EEFC"
ORANGE, RED, GOLD = "#F59E0B", "#E2524A", "#F5C542"
F = "/usr/share/fonts/opentype/inter/"
M = 80


def font(n, s):
    return ImageFont.truetype(F + n, s)


def wrap(d, text, f, maxw):
    out = []
    for para in text.split("\n"):
        line = ""
        for w in para.split():
            t = (line + " " + w).strip()
            if d.textlength(t, font=f) <= maxw:
                line = t
            else:
                out.append(line)
                line = w
        out.append(line)
    return out


def epoly(cx, cy, rx, ry, ang, n=40):
    a = math.radians(ang)
    pts = []
    for k in range(n):
        t = 2 * math.pi * k / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
    return pts


def snowflake(d, x, y, r, col, w=3):
    for k in range(6):
        a = math.radians(60 * k)
        ex, ey = x + r * math.cos(a), y + r * math.sin(a)
        d.line([(x, y), (ex, ey)], fill=col, width=w)
        for f in (0.55,):
            bx, by = x + r * f * math.cos(a), y + r * f * math.sin(a)
            for s in (-1, 1):
                b = a + s * math.radians(40)
                d.line([(bx, by), (bx + r * 0.3 * math.cos(b), by + r * 0.3 * math.sin(b))], fill=col, width=w)
    d.ellipse([x - w, y - w, x + w, y + w], fill=col)


# ---------------- penguin mascot ----------------
def _old_penguin(mood="happy", prop="none"):
    S = 2
    w, h = 520 * S, 440 * S
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    o = 6 * S
    cx = 210 * S
    # feet
    for dx in (-40, 40):
        d.ellipse([cx + (dx - 32) * S, 400 * S, cx + (dx + 32) * S, 432 * S], fill=ORANGE, outline=INK, width=4 * S)
    # right flipper / sleeve (behind body)
    rang = {"wave": -40, "excited": -40, "point": -70}.get(mood, -15)
    rx_ = cx + (135 if mood == "point" else 115) * S
    ry_ = (200 if mood in ("wave", "excited") else 255 if mood == "point" else 285) * S
    d.polygon(epoly(rx_, ry_, 30 * S, 75 * S, rang), fill="white", outline=INK)
    d.line(epoly(rx_, ry_, 30 * S, 75 * S, rang) + [epoly(rx_, ry_, 30 * S, 75 * S, rang)[0]], fill=INK, width=4 * S)
    # body
    d.ellipse([cx - 120 * S, 110 * S, cx + 120 * S, 415 * S], fill=INK)
    # lab coat
    d.rounded_rectangle([cx - 124 * S, 225 * S, cx + 124 * S, 408 * S], radius=70 * S, fill="white", outline=INK, width=4 * S)
    d.polygon([(cx - 42 * S, 238 * S), (cx + 42 * S, 238 * S), (cx, 350 * S)], fill=BLUE_L)
    d.line([(cx - 42 * S, 238 * S), (cx, 350 * S), (cx + 42 * S, 238 * S)], fill=INK, width=4 * S)
    d.line([(cx, 350 * S), (cx, 405 * S)], fill="#CBD5E1", width=4 * S)
    for by in (368, 392):
        d.ellipse([cx - 22 * S, (by - 6) * S, cx - 10 * S, (by + 6) * S], fill=BLUE)
    d.rounded_rectangle([cx + 45 * S, 300 * S, cx + 92 * S, 345 * S], radius=6 * S, outline=INK, width=4 * S)
    d.line([(cx + 58 * S, 286 * S), (cx + 58 * S, 315 * S)], fill=RED, width=6 * S)
    d.line([(cx + 74 * S, 290 * S), (cx + 74 * S, 315 * S)], fill=BLUE, width=6 * S)
    # face
    d.ellipse([cx - 80 * S, 120 * S, cx - 2 * S, 215 * S], fill="white")
    d.ellipse([cx + 2 * S, 120 * S, cx + 80 * S, 215 * S], fill="white")
    ey = 175 * S
    for dx in (-38, 38):
        ex = cx + dx * S
        if mood == "wave" and dx > 0:
            d.arc([ex - 16 * S, ey - 10 * S, ex + 16 * S, ey + 16 * S], 200, 340, fill=INK, width=6 * S)
            continue
        py = ey - 6 * S if mood == "think" else ey
        d.ellipse([ex - 13 * S, py - 15 * S, ex + 13 * S, py + 15 * S], fill=INK)
        d.ellipse([ex - 5 * S, py - 10 * S, ex + 3 * S, py - 2 * S], fill="white")
    for dx in (-58, 58):
        d.ellipse([cx + (dx - 14) * S, 196 * S, cx + (dx + 14) * S, 210 * S], fill=(242, 140, 150, 170))
    if mood == "excited":
        d.polygon([(cx - 20 * S, 198 * S), (cx + 20 * S, 198 * S), (cx, 212 * S)], fill=ORANGE)
        d.polygon([(cx - 15 * S, 215 * S), (cx + 15 * S, 215 * S), (cx, 226 * S)], fill=ORANGE)
    else:
        d.polygon([(cx - 20 * S, 198 * S), (cx + 20 * S, 198 * S), (cx, 222 * S)], fill=ORANGE, outline="#C47A06")
    # scarf
    d.rounded_rectangle([cx - 100 * S, 226 * S, cx + 100 * S, 262 * S], radius=16 * S, fill=BLUE)
    for k in range(-80, 100, 36):
        d.line([(cx + k * S, 230 * S), (cx + (k + 10) * S, 260 * S)], fill="white", width=5 * S)
    # safety goggles on forehead
    d.line([(cx - 112 * S, 138 * S), (cx + 112 * S, 138 * S)], fill=BLUE, width=8 * S)
    for gx in (-38, 38):
        d.rounded_rectangle([cx + (gx - 30) * S, 120 * S, cx + (gx + 30) * S, 152 * S], radius=12 * S, fill="#D6F0FF", outline=INK, width=4 * S)
        d.line([(cx + (gx - 18) * S, 128 * S), (cx + (gx - 6) * S, 128 * S)], fill="white", width=4 * S)
    # left sleeve holding an Erlenmeyer flask (in front)
    lp = epoly(cx - 108 * S, 300 * S, 30 * S, 72 * S, 30)
    d.polygon(lp, fill="white")
    d.line(lp + [lp[0]], fill=INK, width=4 * S)
    fx, fy = cx - 150 * S, 225 * S
    d.rectangle([fx - 12 * S, fy, fx + 12 * S, fy + 45 * S], fill="#EAF6FF", outline=INK, width=4 * S)
    d.rectangle([fx - 18 * S, fy - 10 * S, fx + 18 * S, fy + 2 * S], fill="#EAF6FF", outline=INK, width=4 * S)
    body = [(fx - 12 * S, fy + 45 * S), (fx + 12 * S, fy + 45 * S), (fx + 55 * S, fy + 130 * S), (fx - 55 * S, fy + 130 * S)]
    d.polygon(body, fill="#EAF6FF")
    d.polygon([(fx - 31 * S, fy + 83 * S), (fx + 31 * S, fy + 83 * S), (fx + 53 * S, fy + 127 * S), (fx - 53 * S, fy + 127 * S)], fill="#34D399")
    d.line(body + [body[0]], fill=INK, width=4 * S)
    for bx, by, br in ((-15, 105, 6), (14, 112, 4), (4, 68, 5), (-5, 28, 6), (9, 0, 4), (-8, -22, 5)):
        d.ellipse([fx + (bx - br) * S, fy + (by - br) * S, fx + (bx + br) * S, fy + (by + br) * S], outline="#10B981", width=3 * S)
    d.ellipse([cx - 128 * S, 318 * S, cx - 94 * S, 352 * S], fill=INK)
    # props
    hx = cx + 170 * S
    px0, py0 = 420 * S, 60 * S
    if prop == "envelope":
        x, y = 345 * S, 110 * S
        d.rounded_rectangle([x, y, x + 120 * S, y + 82 * S], radius=8 * S, fill="white", outline=INK, width=5 * S)
        d.line([(x, y), (x + 60 * S, y + 46 * S), (x + 120 * S, y)], fill=INK, width=5 * S)
        d.ellipse([x + 95 * S, y - 20 * S, x + 135 * S, y + 20 * S], fill=RED)
    elif prop in ("paper", "cv"):
        x, y = 350 * S, 150 * S
        d.rounded_rectangle([x, y, x + 100 * S, y + 130 * S], radius=8 * S, fill="white", outline=INK, width=5 * S)
        if prop == "cv":
            d.ellipse([x + 16 * S, y + 16 * S, x + 42 * S, y + 42 * S], fill=BLUE)
        for k in range(4):
            yy = y + (60 if prop == "cv" else 28) * S + k * 18 * S
            d.line([(x + 16 * S, yy), (x + 84 * S, yy)], fill=BLUE, width=5 * S)
    elif prop == "question":
        d.ellipse([px0 - 55 * S, py0, px0 + 55 * S, py0 + 90 * S], fill="white", outline=INK, width=5 * S)
        for bx, by, br in ((350, 165, 11), (330, 192, 7)):
            d.ellipse([(bx - br) * S, (by - br) * S, (bx + br) * S, (by + br) * S], fill="white", outline=INK, width=4 * S)
        d.text((px0 - 17 * S, py0 + 8 * S), "?", font=font("Inter-Bold.otf", 66 * S), fill=BLUE)
    elif prop == "clock":
        d.ellipse([px0 - 55 * S, py0, px0 + 55 * S, py0 + 110 * S], fill="white", outline=INK, width=5 * S)
        c0 = (px0, py0 + 55 * S)
        d.line([c0, (px0, py0 + 22 * S)], fill=INK, width=6 * S)
        d.line([c0, (px0 + 28 * S, py0 + 66 * S)], fill=RED, width=6 * S)
    elif prop == "globe":
        d.ellipse([px0 - 58 * S, py0, px0 + 58 * S, py0 + 116 * S], fill=BLUE_L, outline=INK, width=5 * S)
        d.ellipse([px0 - 26 * S, py0, px0 + 26 * S, py0 + 116 * S], outline=INK, width=4 * S)
        d.line([(px0 - 58 * S, py0 + 58 * S), (px0 + 58 * S, py0 + 58 * S)], fill=INK, width=4 * S)
    elif prop == "check":
        d.ellipse([px0 - 52 * S, py0, px0 + 52 * S, py0 + 104 * S], fill=BLUE, outline=INK, width=5 * S)
        d.line([(px0 - 24 * S, py0 + 54 * S), (px0 - 6 * S, py0 + 74 * S), (px0 + 26 * S, py0 + 34 * S)], fill="white", width=10 * S)
    elif prop == "heart":
        x, y = px0, py0 + 20 * S
        d.ellipse([x - 46 * S, y, x, y + 46 * S], fill=RED)
        d.ellipse([x, y, x + 46 * S, y + 46 * S], fill=RED)
        d.polygon([(x - 44 * S, y + 31 * S), (x + 44 * S, y + 31 * S), (x, y + 82 * S)], fill=RED)
    return im.resize((w // S, h // S), Image.LANCZOS)


import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from penguins import mascot as _mascot  # noqa: E402


def penguin(mood="happy", prop="none"):
    """Official mascot (Chibi scholar penguin). Scaled to the old penguin's height (~440 px)."""
    m = _mascot(mood, prop)
    k = 440 / m.height
    return m.resize((int(m.width * k), 440), Image.LANCZOS)


def background(seed):
    img = Image.new("RGB", (W, H), SKY)
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    for _ in range(170):
        x, y, r = rnd.randint(0, W), rnd.randint(0, H), rnd.choice((2, 3, 3, 4, 5))
        d.ellipse([x - r, y - r, x + r, y + r], fill="white")
    for (x, y, r) in ((60, 70, 34), (1010, 380, 26), (40, 640, 22), (1030, 120, 18)):
        snowflake(d, x, y, r, "#8FB4E8", 4)
    # snow drift
    pts = [(0, H)]
    for x in range(0, W + 1, 20):
        pts.append((x, 1185 + 22 * math.sin(x / 120) + 12 * math.sin(x / 47)))
    pts.append((W, H))
    d.polygon(pts, fill="#F8FBFF")
    return img, d


def draw(s, i, N):
    img, d = background(i * 7)
    maxw = W - 2 * M - 100
    big = i in (1, N)
    hf = font("Inter-Bold.otf", 104 if big else 72)
    bf = font("Inter-Regular.otf", 47)
    bbf = font("Inter-SemiBold.otf", 42)
    tf = font("Inter-Bold.otf", 42)
    kf = font("Inter-Bold.otf", 32)
    tl = []
    for part in s["title"].split("\n"):
        tl += wrap(d, part, hf, maxw)
    rows = s.get("rows", [])
    bl = wrap(d, s.get("body", ""), bf, maxw) if s.get("body") else []
    rl = [wrap(d, r, bf, maxw - 50) for r in rows]
    pl = wrap(d, s["tip"], tf, maxw - 50) if s.get("tip") else []
    h = 60 + (72 if s.get("kicker") else 0) + len(tl) * int(hf.size * 1.15) + 30
    h += len(bl) * 66 + sum(len(r) * 64 + 26 for r in rl) + ((len(pl) * 56 + 44 + 30) if pl else 0) + 50
    mascot = s.get("mascot", False)
    area_top, area_bot = 120, 1150
    top = area_top + max(0, (area_bot - area_top - h) // 2) if not mascot else 110
    x0, x1 = M, W - M
    d.rectangle([x0 + 10, top + 10, x1 + 10, top + h + 10], fill="#A9C6EE")
    d.rectangle([x0, top, x1, top + h], fill="white", outline=INK, width=3)
    # little snow cap on the card
    for k in range(x0 + 20, x1 - 20, 60):
        d.ellipse([k, top - 16, k + 70, top + 14], fill="#F8FBFF")
    y = top + 50
    if s.get("kicker"):
        t = s["kicker"].upper()
        tw = d.textlength(t, font=kf)
        d.rounded_rectangle([(W - tw) / 2 - 24, y, (W + tw) / 2 + 24, y + 52], radius=26, fill=BLUE)
        d.text(((W - tw) / 2, y + 10), t, font=kf, fill="white")
        y += 72
    for ln in tl:
        d.text(((W - d.textlength(ln, font=hf)) / 2, y), ln, font=hf, fill=NAVY)
        y += int(hf.size * 1.15)
    y += 30
    for ln in bl:
        f = bf
        d.text(((W - d.textlength(ln, font=f)) / 2 if s.get("center_body") else M + 50, y), ln, font=f, fill=INK)
        y += 66
    for r in rl:
        snowflake(d, M + 70, y + 29, 17, BLUE, 4)
        for ln in r:
            d.text((M + 100, y), ln, font=bf, fill=INK)
            y += 64
        y += 26
    if pl:
        y += 30
        bh = len(pl) * 56 + 44
        d.rounded_rectangle([M + 50, y, W - M - 50, y + bh], radius=20, fill=BLUE_L, outline=BLUE, width=3)
        yy = y + 20
        for ln in pl:
            d.text(((W - d.textlength(ln, font=tf)) / 2, yy), ln, font=tf, fill=NAVY)
            yy += 56
    assert top + h < 1180, f"slide {i} card too tall ({top + h})"
    if mascot:
        m = penguin(s.get("mood", "happy"), s.get("prop", "none"))
        img.paste(m, (W - m.width + 20, 1250 - m.height + 30), m)
    d.text((M, 1262), "@phd.route_", font=font("Inter-Bold.otf", 34), fill=NAVY)
    c = f"{i}/{N}"
    cf = font("Inter-Bold.otf", 30)
    d.text((W - M - d.textlength(c, font=cf), 1268), c, font=cf, fill=BLUE)
    return img


if __name__ == "__main__":
    slides = json.load(open(sys.argv[1]))
    outdir, date = sys.argv[2], sys.argv[3]
    for i, s in enumerate(slides, 1):
        draw(s, i, len(slides)).save(f"{outdir}/{date}_slide{i}.jpg", quality=92)
    print("ok", len(slides))
