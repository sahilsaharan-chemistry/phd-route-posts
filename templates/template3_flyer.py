"""TEMPLATE 3 — "Retro flyer" for @phd.route_ PhD-opening posts.

Look: warm cream speckled paper, navy script-style kicker, huge red-orange marquee letters with
light-bulb dots, navy + red line-art doodles (flask, grad cap, book stack, atom, pencil), 4-point
sparkles and stars, wavy ribbons in the corners, a navy rounded tab holding the key info
(deadline), @phd.route_ footer. All artwork is original and drawn in code.

Usage:  python3 template3_flyer.py slides.json outdir prefix
Slide types:
  {"type": "cover", "kicker": "Fresh this week", "big": "PhD\\nOPENINGS", "line": "...", "tab": ["Dec 3 - Dec 6", "Swipe to see all"]}
  {"type": "opening", "kicker": "New PhD opening", "big": "CHEMISTRY",
   "lines": ["Prof. Jane Doe", "University of X, Country", "Topic: ..."], "tab": ["Deadline", "15 January 2027"]}
  {"type": "cta", "kicker": "Don't miss out", "big": "SAVE &\\nSHARE", "line": "...", "tab": ["Follow @phd.route_", "New openings every 3 days"]}
"""
import json, math, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H = 1080, 1350
CREAM, NAVY, RED, BULB = "#F8E7C9", "#1E2A4A", "#C9502F", "#FBEFD9"
GF = "/usr/share/fonts/truetype/google-fonts/"
ARCHIVO = GF + "ofl/archivoblack/ArchivoBlack-Regular.ttf"
LORA_I = GF + "Lora-Italic-Variable.ttf"
LORA = GF + "Lora-Variable.ttf"
INTER = "/usr/share/fonts/opentype/inter/"


def lora(size, weight="Bold", italic=True):
    f = ImageFont.truetype(LORA_I if italic else LORA, size)
    try:
        f.set_variation_by_name((weight + " Italic") if italic else weight)
    except Exception:
        pass
    return f


def background(seed):
    rnd = random.Random(seed)
    img = Image.new("RGB", (W, H), CREAM)
    noise = Image.effect_noise((W, H), 18).convert("L")
    tint = Image.new("RGB", (W, H), "#E9D3AE")
    img = Image.composite(tint, img, noise.point(lambda v: 60 if v > 150 else 0))
    d = ImageDraw.Draw(img)
    for _ in range(260):
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        d.point((x, y), fill="#D9BF95")
    return img


def ribbon(d, pts, color, width=26):
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for k in range(12):
            t = k / 12
            out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    out.append(pts[-1])
    # smooth with Chaikin
    for _ in range(3):
        sm = [out[0]]
        for a, b in zip(out, out[1:]):
            sm += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        out = sm + [out[-1]]
    d.line(out, fill=color, width=width, joint="curve")
    for p in (out[0], out[-1]):
        d.ellipse([p[0] - width / 2, p[1] - width / 2, p[0] + width / 2, p[1] + width / 2], fill=color)


def sparkle(d, x, y, r, color):
    d.polygon([(x, y - r), (x + r * 0.22, y - r * 0.22), (x + r, y), (x + r * 0.22, y + r * 0.22), (x, y + r), (x - r * 0.22, y + r * 0.22), (x - r, y), (x - r * 0.22, y - r * 0.22)], fill=color)


def star(d, x, y, r, color, w=5):
    pts = []
    for k in range(11):
        rr = r if k % 2 == 0 else r * 0.45
        a = math.radians(-90 + 36 * k)
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.line(pts, fill=color, width=w, joint="curve")


# ---------- line-art doodles (drawn on a transparent 2x layer) ----------
def doodle(name, color, size=260, rot=0):
    S = 2
    im = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w = 7 * S
    c = size * S / 2
    u = size * S / 260
    P = lambda pts: [(c + x * u, c + y * u) for x, y in pts]
    if name == "flask":
        d.line(P([(-22, -110), (-22, -40), (-90, 85), (-70, 105), (70, 105), (90, 85), (22, -40), (22, -110)]), fill=color, width=w, joint="curve")
        d.line(P([(-38, -110), (38, -110)]), fill=color, width=w)
        d.line(P([(-62, 40), (62, 40)]), fill=color, width=w)
        for (bx, by, br) in ((-25, 70, 12), (20, 60, 9), (35, 85, 7), (0, -70, 8), (10, -95, 6)):
            d.ellipse([c + (bx - br) * u, c + (by - br) * u, c + (bx + br) * u, c + (by + br) * u], outline=color, width=int(w * 0.7))
        for k in range(-50, 60, 22):
            d.line(P([(k, 52), (k + 12, 92)]), fill=color, width=int(w * 0.6))
    elif name == "cap":
        d.polygon(P([(-120, -20), (0, -75), (120, -20), (0, 35)]), outline=color, width=w)
        d.line(P([(-120, -20), (0, -75), (120, -20), (0, 35), (-120, -20)]), fill=color, width=w, joint="curve")
        d.line(P([(-70, 5), (-70, 70), (0, 100), (70, 70), (70, 5)]), fill=color, width=w, joint="curve")
        d.line(P([(100, -12), (100, 70)]), fill=color, width=w)
        d.polygon(P([(90, 70), (110, 70), (115, 110), (85, 110)]), outline=color, width=int(w * 0.8))
        for k in range(-40, 50, 20):
            d.line(P([(k, 20), (k + 20, 60)]), fill=color, width=int(w * 0.5))
    elif name == "books":
        for k, (x0, x1, yy) in enumerate(((-110, 100, 60), (-95, 110, 10), (-105, 90, -40))):
            d.rounded_rectangle([c + x0 * u, c + yy * u, c + x1 * u, c + (yy + 48) * u], radius=10 * S, outline=color, width=w)
            d.line(P([(x0 + 25, yy + 6), (x0 + 25, yy + 42)]), fill=color, width=int(w * 0.6))
            for s in range(3):
                d.line(P([(x0 + 45, yy + 14 + s * 10), (x1 - 15, yy + 14 + s * 10)]), fill=color, width=int(w * 0.4))
        d.line(P([(-60, -40), (-30, -100), (0, -40)]), fill=color, width=w, joint="curve")  # bookmark tent
    elif name == "atom":
        for ang in (0, 60, 120):
            e = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(e).ellipse([c - 120 * u, c - 45 * u, c + 120 * u, c + 45 * u], outline=color, width=w)
            im = Image.alpha_composite(im, e.rotate(ang, resample=Image.BICUBIC, center=(c, c)))
        d = ImageDraw.Draw(im)
        d.ellipse([c - 22 * u, c - 22 * u, c + 22 * u, c + 22 * u], outline=color, width=w)
        for (ex, ey) in ((120, 0), (-60, 104), (-60, -104)):
            d.ellipse([c + (ex - 12) * u, c + (ey - 12) * u, c + (ex + 12) * u, c + (ey + 12) * u], fill=color)
    elif name == "pencil":
        d.line(P([(-110, 60), (60, -110), (100, -70), (-70, 100), (-110, 110), (-110, 60)]), fill=color, width=w, joint="curve")
        d.line(P([(-110, 60), (-70, 100)]), fill=color, width=w)
        d.line(P([(40, -90), (80, -50)]), fill=color, width=w)
        d.line(P([(-100, 90), (-118, 118)]), fill=color, width=w)
    im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)


def marquee(img, text, cx, y, maxw, maxh, color=RED):
    """Big block letters with bulb dots inside, centered at cx. Returns bottom y."""
    lines = text.split("\n")
    size = 210
    d = ImageDraw.Draw(img)
    while size > 70:
        f = ImageFont.truetype(ARCHIVO, size)
        widest = max(d.textlength(l, font=f) for l in lines)
        if widest <= maxw and len(lines) * size * 1.02 <= maxh:
            break
        size -= 6
    f = ImageFont.truetype(ARCHIVO, size)
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    yy = y
    for l in lines:
        md.text((cx - md.textlength(l, font=f) / 2, yy), l, font=f, fill=255)
        yy += int(size * 1.02)
    shadow = mask.filter(ImageFilter.GaussianBlur(0)).transform(mask.size, Image.AFFINE, (1, 0, -6, 0, 1, -6))
    img.paste(Image.new("RGB", img.size, NAVY), (0, 0), shadow.point(lambda v: int(v * 0.25)))
    img.paste(Image.new("RGB", img.size, color), (0, 0), mask)
    # bulb dots: grid of dots kept only well inside the letters
    inner = mask.filter(ImageFilter.MinFilter(int(size * 0.14) | 1))
    dots = Image.new("L", img.size, 0)
    dd = ImageDraw.Draw(dots)
    step = max(16, int(size * 0.13))
    r = max(4, int(size * 0.032))
    for gy in range(y, yy, step):
        for gx in range(0, W, step):
            dd.ellipse([gx - r, gy - r, gx + r, gy + r], fill=255)
    dots = ImageChops.multiply(dots, inner)
    img.paste(Image.new("RGB", img.size, BULB), (0, 0), dots)
    return yy


def nav_tab(img, cx, y, lines):
    d = ImageDraw.Draw(img)
    f1, f2 = lora(54, "Bold", False), lora(40, "SemiBold", False)
    w = max(d.textlength(lines[0], font=f1), d.textlength(lines[1], font=f2) if len(lines) > 1 else 0) + 120
    w = max(w, 520)
    h = 80 + 64 + (54 if len(lines) > 1 else 0)
    x0, x1 = cx - w / 2, cx + w / 2
    d.rounded_rectangle([x0, y, x1, y + h], radius=70, fill=NAVY, corners=(True, False, True, False))
    d.text((cx - d.textlength(lines[0], font=f1) / 2, y + 36), lines[0], font=f1, fill="#FFF6E6")
    if len(lines) > 1:
        d.text((cx - d.textlength(lines[1], font=f2) / 2, y + 108), lines[1], font=f2, fill="#FFF6E6")
    return y + h


def centered(d, text, y, font, fill):
    d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)


def draw(s, i, N, y0=150):
    img = background(i)
    d = ImageDraw.Draw(img)
    rnd = random.Random(i * 5)
    # corner ribbons
    def wave(x0, y0, length, amp, ang, col):
        a = math.radians(ang)
        pts = []
        for k in range(0, 121):
            t = k / 120
            px, py = t * length, amp * math.sin(t * 2.6 * math.pi)
            pts.append((x0 + px * math.cos(a) - py * math.sin(a), y0 + px * math.sin(a) + py * math.cos(a)))
        d.line(pts, fill=col, width=24, joint="curve")
        for p_ in (pts[0], pts[-1]):
            d.ellipse([p_[0] - 12, p_[1] - 12, p_[0] + 12, p_[1] + 12], fill=col)
    wave(-40, 150, 300, 34, -32, NAVY)
    wave(W - 300, H - 40, 360, 30, -24, RED)
    # doodles around the edges (rotate set by slide index for variety)
    sets = [("flask", NAVY), ("atom", RED), ("books", RED), ("cap", NAVY), ("pencil", NAVY)]
    k = i % len(sets)
    picks = sets[k:] + sets[:k]
    spots = [(-70, 560, 220, -12), (W - 170, 520, 230, 14), (-60, 960, 240, 10), (W - 200, 930, 240, -10)]
    for (name, col), (x, y, sz, rot) in zip(picks, spots):
        im = doodle(name, col, sz, rot)
        img.paste(im, (int(x), int(y)), im)
    for (x, y, r, col) in ((870, 150, 34, RED), (930, 230, 52, NAVY), (170, 1170, 40, NAVY), (250, 1240, 52, RED)):
        sparkle(d, x, y, r, col)
    star(d, 860, 1080, 46, RED)
    star(d, 120, 760, 30, RED, 4)
    # content
    kf = lora(76, "Bold")
    centered(d, s.get("kicker", ""), y0, kf, NAVY)
    t = s.get("type", "opening")
    big_h = 500 if t != "opening" else 440
    y = marquee(img, s["big"], W / 2, y0 + 120, 760, big_h)
    d = ImageDraw.Draw(img)
    y += 36
    if t == "opening":
        lf_bold = ImageFont.truetype(INTER + "Inter-SemiBold.otf", 56)
        lf = ImageFont.truetype(INTER + "Inter-Regular.otf", 46)
        for j, ln in enumerate(s["lines"]):
            f = lf_bold if j == 0 else lf
            words, cur, rows = ln.split(), "", []
            for w_ in words:
                tt = (cur + " " + w_).strip()
                if d.textlength(tt, font=f) <= 700 or not cur:
                    cur = tt
                else:
                    rows.append(cur); cur = w_
            rows.append(cur)
            for r_ in rows:
                centered(d, r_, y, f, NAVY)
                y += int(f.size * 1.3)
            y += 6
        y += 24
    elif s.get("line"):
        lf = ImageFont.truetype(INTER + "Inter-Regular.otf", 44)
        centered(d, s["line"], y, lf, NAVY)
        y += 90
    if s.get("tab"):
        y = nav_tab(img, W / 2, y + 30, s["tab"])
    assert y < H - 110, f"slide {i} overflows: {y}"
    img.info["content_bottom"] = y
    d = ImageDraw.Draw(img)
    ff = ImageFont.truetype(INTER + "Inter-Bold.otf", 32)
    centered(d, "@phd.route_", H - 92, ff, NAVY)
    return img


if __name__ == "__main__":
    slides = json.load(open(sys.argv[1]))
    outdir, prefix = sys.argv[2], sys.argv[3]
    for i, s in enumerate(slides, 1):
        probe = draw(s, i, len(slides))
        h = probe.info["content_bottom"] - 150
        y0 = int(max(130, (H - 120 - h) / 2 - 10))
        draw(s, i, len(slides), y0).save(f"{outdir}/{prefix}_slide{i}.jpg", quality=93)
    print("ok", len(slides))
