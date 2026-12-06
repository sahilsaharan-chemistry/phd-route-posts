"""TEMPLATE 5 — "Year Wrapped" for @phd.route_ (music-recap parody, no third-party logos).

Look: black background, glowing neon ribbons (lime / purple / orange / pink) flowing across corners,
lime sound-wave badge top-left, lime italic kicker with a dash, huge white italic headline, lime
outline icons, the official penguin mascot, italic white closing line with a lime swoosh underline.
Special slides: music-player card (album frame, title, progress bar, controls), ranked "top 5" list.

Usage:  python3 template5_wrapped.py slides.json outdir prefix
Slides (type):
  cover    {"title1": "PhD APPLICANT", "title2": "WRAPPED", "year": "2026", "line": "..."}
  stat     {"kicker": "YOUR TOP ARTIST", "head": "Your Dream\\nSupervisor", "visual": "mascot|inbox|clock|globe",
            "big": "optional big number", "line": "closing line", "mood": "...", "prop": "..."}
  player   {"kicker": "YOUR MOST PLAYED TRACK", "file": "SOP_final_FINAL_v7", "note": "final?!", "title": "...", "line": "..."}
  top5     {"kicker": "YOUR TOP 5 TRACKS", "sub": "...", "rows": [["globe", "Lab websites", "412 visits"], ...], "line": "..."}
  list     {"kicker": "YOUR 2027 PLAYLIST", "head": "...", "rows": ["...", ...], "line": "..."}
  cta      {"head": "...", "line": "...", "tag": "Follow @phd.route_"}
"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from penguins import mascot  # noqa: E402

W, H = 1080, 1350
LIME, PURPLE, ORANGE, PINK, BLACK, WHITE = "#C6F432", "#8B2BE2", "#FF6A2B", "#FF2E93", "#050505", "#FFFFFF"
ARCHIVO = "/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
INTER = "/usr/share/fonts/opentype/inter/"


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def italic_text(img, xy, text, font, fill, shear=0.22, shadow=False):
    d = ImageDraw.Draw(img)
    w = int(d.textlength(text, font=font)) + 80
    h = int(font.size * 1.4)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.text((20, int(font.size * 0.1)), text, font=font, fill=fill)
    layer = layer.transform(layer.size, Image.AFFINE, (1, shear, -shear * h * 0.6, 0, 1, 0), Image.BICUBIC)
    if shadow:
        sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        sh.paste((0, 0, 0, 180), (0, 0), layer.split()[3])
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)), (int(xy[0]) - 20 + 4, int(xy[1]) + 6))
    img.alpha_composite(layer, (int(xy[0]) - 20, int(xy[1])))
    return d.textlength(text, font=font)


def ribbon_layer(seed):
    """Glowing gradient ribbons along random corners."""
    rnd = random.Random(seed)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grads = [(PURPLE, ORANGE, LIME), (LIME, PURPLE, PINK), (ORANGE, PINK, PURPLE), (PURPLE, LIME, ORANGE)]
    corners = rnd.sample([(0, 0), (W, 0), (0, H), (W, H), (0, H * 0.55), (W, H * 0.45)], 4)
    for k, (cx, cy) in enumerate(corners):
        g = grads[(seed + k) % len(grads)]
        band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(band)
        ang = math.atan2(H / 2 - cy, W / 2 - cx) + rnd.uniform(-0.6, 0.6)
        length = rnd.randint(500, 760)
        width = rnd.randint(150, 260)
        pts_top, pts_bot = [], []
        for t in range(0, 41):
            u = t / 40
            px = cx + math.cos(ang) * length * u - math.sin(ang) * 80 * math.sin(u * math.pi * 1.4)
            py = cy + math.sin(ang) * length * u + math.cos(ang) * 80 * math.sin(u * math.pi * 1.4)
            wv = width * math.sin(u * math.pi) ** 0.7 * (1 - 0.6 * u) + 6
            pts_top.append((px - math.sin(ang) * wv, py + math.cos(ang) * wv))
            pts_bot.append((px + math.sin(ang) * wv * 0.35, py - math.cos(ang) * wv * 0.35))
            col = [int(a + (b - a) * min(1, u * 2)) if u < 0.5 else int(b + (c - b) * (u - 0.5) * 2)
                   for a, b, c in zip(hexrgb(g[0]), hexrgb(g[1]), hexrgb(g[2]))]
            if t:
                bd.polygon([pts_top[-2], pts_top[-1], pts_bot[-1], pts_bot[-2]], fill=tuple(col) + (255,))
        glow = band.filter(ImageFilter.GaussianBlur(28))
        lay.alpha_composite(glow)
        lay.alpha_composite(band.filter(ImageFilter.GaussianBlur(3)))
    # pixel-step edge accent
    d = ImageDraw.Draw(lay)
    sx, sy = rnd.choice([(W - 120, 250), (60, 700), (W - 160, 900)])
    for k in range(10):
        d.rectangle([sx + k * 12, sy + k * 14, sx + k * 12 + 12, sy + k * 14 + 14], fill=hexrgb(LIME) + (220,))
    return lay


def badge(img, x=60, y=60, r=52):
    d = ImageDraw.Draw(img)
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=LIME)
    cx, cy = x + r, y + r
    for k, hgt in enumerate((18, 34, 50, 34, 18)):
        bx = cx - 40 + k * 20
        d.rounded_rectangle([bx - 5, cy - hgt / 2, bx + 5, cy + hgt / 2], radius=5, fill=BLACK)


def kicker(img, y, text):
    f = ImageFont.truetype(ARCHIVO, 50)
    w = italic_text(img, (60, y), text, f, LIME)
    d = ImageDraw.Draw(img)
    d.line([(60 + w + 30, y + 40), (60 + w + 130, y + 40)], fill=WHITE, width=5)


def headline(img, y, text, size=118):
    f = ImageFont.truetype(ARCHIVO, size)
    for ln in text.split("\n"):
        italic_text(img, (55, y), ln, f, WHITE, shadow=True)
        y += int(size * 1.02)
    return y


def closing(img, y, text):
    f = ImageFont.truetype(INTER + "Inter-SemiBold.otf", 52)
    d = ImageDraw.Draw(img)
    for ln in text.split("\n"):
        italic_text(img, (90, y), ln, f, WHITE, shear=0.18)
        y += 64
    pts = [(95 + k * 20, y + 22 - 10 * math.sin(k / 22 * math.pi)) for k in range(23)]
    d.line(pts, fill=LIME, width=9, joint="curve")
    return y


# ---------- lime outline icons ----------
def icon(d, name, cx, cy, s=1.0, col=LIME, w=8):
    def L(pts):
        d.line([(cx + x * s, cy + y * s) for x, y in pts], fill=col, width=w, joint="curve")

    def E(x0, y0, x1, y1, **kw):
        d.ellipse([cx + x0 * s, cy + y0 * s, cx + x1 * s, cy + y1 * s], outline=col, width=w, **kw)
    if name == "flask":
        L([(-14, -70), (-14, -25), (-60, 55), (60, 55), (14, -25), (14, -70)]); L([(-26, -70), (26, -70)])
        d.polygon([(cx - 40 * s, cy + 20 * s), (cx + 40 * s, cy + 20 * s), (cx + 55 * s, cy + 50 * s), (cx - 55 * s, cy + 50 * s)], fill=col)
    elif name == "benzene":
        pts = [(60 * math.cos(math.radians(60 * k + 30)), 60 * math.sin(math.radians(60 * k + 30))) for k in range(7)]
        L(pts); E(-30, -30, 30, 30)
    elif name == "headphones":
        d.arc([cx - 70 * s, cy - 70 * s, cx + 70 * s, cy + 60 * s], 180, 360, fill=col, width=w)
        for sx in (-1, 1):
            d.rounded_rectangle([cx + sx * 70 * s - 22 * s, cy - 5 * s, cx + sx * 70 * s + 22 * s, cy + 60 * s], radius=16 * s, outline=col, width=w)
        for k, ang in enumerate((-30, 0, 30)):
            a = math.radians(ang - 90)
            d.line([(cx + 95 * s + 0 * k, cy - 80 * s + ang), (cx + 120 * s, cy - 95 * s + ang)], fill=col, width=w - 2)
    elif name == "cap":
        L([(-90, -10), (0, -50), (90, -10), (0, 30), (-90, -10)]); L([(-50, 10), (-50, 55), (0, 75), (50, 55), (50, 10)]); L([(75, -4), (75, 60)])
    elif name == "envelope":
        d.rounded_rectangle([cx - 80 * s, cy - 55 * s, cx + 80 * s, cy + 55 * s], radius=10 * s, outline=col, width=w)
        L([(-80, -55), (0, 10), (80, -55)])
    elif name == "globe":
        E(-70, -70, 70, 70); E(-30, -70, 30, 70); L([(-70, 0), (70, 0)]); L([(-60, -35), (60, -35)]); L([(-60, 35), (60, 35)])
    elif name == "calendar":
        d.rounded_rectangle([cx - 65 * s, cy - 55 * s, cx + 65 * s, cy + 65 * s], radius=10 * s, outline=col, width=w)
        L([(-65, -20), (65, -20)]); L([(-35, -75), (-35, -40)]); L([(35, -75), (35, -40)])
        for gx in (-35, 0, 35):
            for gy in (10, 40):
                d.ellipse([cx + (gx - 6) * s, cy + (gy - 6) * s, cx + (gx + 6) * s, cy + (gy + 6) * s], fill=col)
    elif name == "doc":
        L([(-50, -70), (25, -70), (55, -40), (55, 70), (-50, 70), (-50, -70)]); L([(-25, -20), (30, -20)]); L([(-25, 10), (30, 10)]); L([(-25, 40), (10, 40)])
    elif name == "book":
        L([(0, -50), (-70, -65), (-70, 55), (0, 70), (70, 55), (70, -65), (0, -50), (0, 70)])
    elif name == "pencil":
        L([(-60, 60), (40, -40), (60, -20), (-40, 80), (-65, 85), (-60, 60)])
    elif name == "clock":
        E(-70, -70, 70, 70); L([(0, -40), (0, 0), (30, 20)])
    elif name == "chart":
        L([(-70, 70), (-70, -70)]); L([(-70, 70), (70, 70)])
        for k, hgt in enumerate((40, 80, 60, 110)):
            d.rectangle([cx + (-50 + k * 32) * s, cy + (70 - hgt) * s, cx + (-30 + k * 32) * s, cy + 66 * s], outline=col, width=w - 3)
    elif name == "play":
        E(-34, -34, 34, 34)
        d.polygon([(cx - 10 * s, cy - 16 * s), (cx + 18 * s, cy), (cx - 10 * s, cy + 16 * s)], fill=col)
    elif name == "sparkle":
        r = 40
        d.polygon([(cx, cy - r * s), (cx + r * 0.22 * s, cy - r * 0.22 * s), (cx + r * s, cy), (cx + r * 0.22 * s, cy + r * 0.22 * s), (cx, cy + r * s), (cx - r * 0.22 * s, cy + r * 0.22 * s), (cx - r * s, cy), (cx - r * 0.22 * s, cy - r * 0.22 * s)], fill=col)
    elif name == "waves":
        for k, hgt in enumerate((40, 90, 140, 90, 60, 120, 40)):
            bx = cx + (k - 3) * 22 * s
            d.rounded_rectangle([bx - 6 * s, cy - hgt / 2 * s, bx + 6 * s, cy + hgt / 2 * s], radius=6 * s, fill=col)


def base(seed):
    img = Image.new("RGBA", (W, H), BLACK)
    img.alpha_composite(ribbon_layer(seed))
    # darken centre so text stays readable
    v = Image.new("L", (W, H), 0)
    ImageDraw.Draw(v).ellipse([120, 220, W - 120, H - 220], fill=200)
    v = v.filter(ImageFilter.GaussianBlur(140))
    img.paste((5, 5, 5, 255), (0, 0), v)
    badge(img)
    return img


def handle(img):
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(INTER + "Inter-Bold.otf", 30)
    t = "@phd.route_"
    d.text((W - 60 - d.textlength(t, font=f), 88), t, font=f, fill=WHITE)


def draw(s, i, N):
    img = base(i * 7 + 3)
    d = ImageDraw.Draw(img)
    t = s["type"]
    if t == "cover":
        icon(d, "flask", 300, 330, 1.3)
        icon(d, "benzene", 820, 330, 1.2)
        icon(d, "sparkle", 470, 300, 0.8, WHITE)
        f1, f2 = ImageFont.truetype(ARCHIVO, 104), ImageFont.truetype(ARCHIVO, 150)
        italic_text(img, (60, 470), s["title1"], f1, LIME, shadow=True)
        italic_text(img, (55, 590), s["title2"], f2, LIME, shadow=True)
        italic_text(img, (60, 760), s["year"], ImageFont.truetype(ARCHIVO, 170), PURPLE, shadow=True)
        icon(d, "sparkle", 640, 870, 0.7, LIME)
        m = mascot("happy", "none")
        m = m.resize((int(m.width * 0.62), int(m.height * 0.62)), Image.LANCZOS)
        img.alpha_composite(m, (W - m.width + 20, 760))
        closing(img, 1010, s["line"])
    elif t == "stat":
        kicker(img, 200, s["kicker"])
        y = headline(img, 270, s["head"], s.get("size", 118))
        vis = s.get("visual", "mascot")
        vy = y + 30
        if vis == "mascot":
            fr = (150, vy, 930, vy + 480)
            d.rounded_rectangle(fr, radius=30, fill="#141414", outline=LIME, width=8)
            m = mascot(s.get("mood", "happy"), s.get("prop", "none"))
            m = m.resize((int(m.width * 0.66), int(m.height * 0.66)), Image.LANCZOS)
            img.alpha_composite(m, (int(930 - m.width + 30), int(vy + 480 - m.height - 10)))
            d = ImageDraw.Draw(img)
            for k, txt in enumerate(s.get("board", [])):
                d.text((190, vy + 40 + k * 60), txt, font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf", 40), fill="#DADADA")
        else:
            if s.get("big"):
                italic_text(img, (90, vy + 10), s["big"], ImageFont.truetype(ARCHIVO, 190), LIME, shadow=True)
                if s.get("bigsub"):
                    italic_text(img, (100, vy + 240), s["bigsub"], ImageFont.truetype(INTER + "Inter-Bold.otf", 50), WHITE)
            icon(d, vis, 820 if not s.get("big") else 860, vy + 150 if not s.get("big") else vy + 430, 1.5)
            icon(d, s.get("icon2", "sparkle"), 860 if not s.get("big") else 300, vy + 400, 0.8, WHITE)
            if not s.get("big"):
                m = mascot(s.get("mood", "happy"), s.get("prop", "none"))
                m = m.resize((int(m.width * 0.7), int(m.height * 0.7)), Image.LANCZOS)
                img.alpha_composite(m, (120, int(vy)))
        closing(img, 1110, s["line"])
    elif t == "player":
        kicker(img, 200, s["kicker"])
        fx0, fy0, fx1, fy1 = 250, 290, 830, 780
        d.rounded_rectangle([fx0, fy0, fx1, fy1], radius=30, fill="#F4EFE6", outline=LIME, width=10)
        # desk scene: document + sticky note + mug drawn flat
        d.polygon([(330, 360), (650, 330), (690, 700), (370, 730)], fill="#FFFFFF", outline="#333333")
        df = ImageFont.truetype(INTER + "Inter-Bold.otf", 28)
        italic_text(img, (370, 380), s["file"] + ".docx", df, "#1A1A1A", shear=0.0)
        d = ImageDraw.Draw(img)
        for k in range(7):
            d.line([(385, 450 + k * 34), (640, 430 + k * 34)], fill="#C9C9C9", width=6)
        d.polygon([(600, 560), (780, 545), (790, 690), (610, 705)], fill="#FFE45C")
        italic_text(img, (625, 590), s["note"], ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf", 40), "#222222", shear=0.0)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([680, 420, 770, 520], radius=14, fill="#FFFFFF", outline="#333333", width=4)
        d.arc([750, 440, 800, 495], 270, 90, fill="#333333", width=6)
        icon(d, "flask", 725, 470, 0.36, "#333333", 4)
        tf = ImageFont.truetype(INTER + "Inter-Bold.otf", 62)
        tw = d.textlength(s["title"], font=tf)
        d.text(((W - tw) / 2, 805), s["title"], font=tf, fill=WHITE)
        d.rounded_rectangle([200, 905, 880, 917], radius=6, fill="#3A3A3A")
        d.rounded_rectangle([200, 905, 560, 917], radius=6, fill=LIME)
        d.ellipse([546, 897, 574, 925], fill=LIME)
        sf = ImageFont.truetype(INTER + "Inter-Medium.otf", 30)
        d.text((200, 932), "2:47 am", font=sf, fill=WHITE)
        d.text((880 - d.textlength("∞", font=sf), 928), "∞", font=sf, fill=WHITE)
        cy = 1030
        d.ellipse([W / 2 - 55, cy - 55, W / 2 + 55, cy + 55], fill=LIME)
        d.polygon([(W / 2 - 16, cy - 26), (W / 2 + 28, cy), (W / 2 - 16, cy + 26)], fill=BLACK)
        for sx in (-1, 1):
            x = W / 2 + sx * 160
            d.polygon([(x - sx * 18, cy - 24), (x + sx * 18, cy), (x - sx * 18, cy + 24)], fill=WHITE)
            d.rectangle([x + sx * 18 - (4 if sx > 0 else 0), cy - 24, x + sx * 18 + (0 if sx > 0 else 4) + (4 if sx > 0 else 0) * 0, cy + 24], fill=WHITE)
        icon(d, "waves", 130, 560, 1.0)
        icon(d, "waves", 950, 560, 1.0)
        closing(img, 1140, s["line"])
    elif t == "top5":
        kicker(img, 190, s["kicker"])
        sf = ImageFont.truetype(INTER + "Inter-SemiBold.otf", 36)
        italic_text(img, (60, 270), s["sub"], sf, WHITE, shear=0.15)
        d = ImageDraw.Draw(img)
        y = 350
        nf = ImageFont.truetype(ARCHIVO, 56)
        tf = ImageFont.truetype(INTER + "Inter-Bold.otf", 46)
        pf = ImageFont.truetype(INTER + "Inter-Medium.otf", 32)
        for k, (ic, title, plays) in enumerate(s["rows"], 1):
            d.rounded_rectangle([50, y, W - 50, y + 130], radius=22, fill="#161616")
            d.rounded_rectangle([75, y + 30, 145, y + 100], radius=14, fill=LIME)
            d.text((110 - d.textlength(str(k), font=nf) / 2, y + 28), str(k), font=nf, fill=BLACK)
            d.rounded_rectangle([170, y + 12, 290, y + 118], radius=14, fill="#262626")
            icon(d, ic, 230, y + 65, 0.55, LIME, 6)
            d.text((320, y + 18), title, font=tf, fill=WHITE)
            d.polygon([(322, y + 86), (342, y + 97), (322, y + 108)], fill=WHITE)
            d.text((356, y + 76), plays, font=pf, fill="#D8D8D8")
            icon(d, "play", W - 125, y + 65, 1.0, LIME, 6)
            y += 148
        closing(img, y + 40, s["line"])
    elif t == "list":
        kicker(img, 200, s["kicker"])
        y = headline(img, 270, s["head"], 96) + 10
        rf = ImageFont.truetype(INTER + "Inter-SemiBold.otf", 40)
        nf = ImageFont.truetype(ARCHIVO, 44)
        for k, txt in enumerate(s["rows"], 1):
            d.ellipse([70, y, 140, y + 70], fill=LIME)
            d.text((105 - d.textlength(str(k), font=nf) / 2, y + 6), str(k), font=nf, fill=BLACK)
            words, cur, lines = txt.split(), "", []
            for w_ in words:
                tt = (cur + " " + w_).strip()
                if d.textlength(tt, font=rf) <= 820 or not cur:
                    cur = tt
                else:
                    lines.append(cur); cur = w_
            lines.append(cur)
            for j, ln in enumerate(lines):
                d.text((170, y + 12 + j * 50), ln, font=rf, fill=WHITE)
            y += max(84, len(lines) * 50 + 30)
        closing(img, min(max(y + 10, 1110), H - 170), s["line"])
    elif t == "cta":
        m = mascot("happy", "none")
        m = m.resize((int(m.width * 0.85), int(m.height * 0.85)), Image.LANCZOS)
        img.alpha_composite(m, (int((W - m.width) / 2) + 50, 170))
        y = headline(img, 660, s["head"], 104)
        f = ImageFont.truetype(INTER + "Inter-SemiBold.otf", 46)
        d = ImageDraw.Draw(img)
        for ln in s["line"].split("\n"):
            d.text((60, y + 20), ln, font=f, fill=WHITE)
            y += 60
        tf = ImageFont.truetype(INTER + "Inter-Bold.otf", 50)
        tw = d.textlength(s["tag"], font=tf)
        d.rounded_rectangle([60, y + 70, 60 + tw + 80, y + 170], radius=50, fill=LIME)
        d.text((100, y + 92), s["tag"], font=tf, fill=BLACK)
    handle(img)
    return img.convert("RGB")


if __name__ == "__main__":
    slides = json.load(open(sys.argv[1]))
    outdir, prefix = sys.argv[2], sys.argv[3]
    for i, s in enumerate(slides, 1):
        draw(s, i, len(slides)).save(f"{outdir}/{prefix}_slide{i}.jpg", quality=93)
    print("ok", len(slides))
