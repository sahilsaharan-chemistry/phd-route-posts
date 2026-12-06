"""TEMPLATE 4 — "Sticker mascot on photo-style background" for @phd.route_.

Look: soft-focus scene background painted in code (library shelves, chalkboard with equations,
lab bench, warm bookshelves), a dark translucent text box, a bold yellow handwritten title,
white letter-spaced handwritten notes with yellow labels (Build / Tools / Learn ...), the lab-coat
penguin mascot (from the winter template) cut out as a sticker with a thick white outline, a white
"Swipe !!" note and a paper-plane + @phd.route_ tag. The last slide has a round penguin avatar with
curved "PhD Route" text, a question, like/comment/share/save icons and a follow line.

Usage:  python3 template4_sticker.py slides.json outdir prefix
Slides:
  {"type": "cover", "bg": "library", "title": "5 Chemistry Skills\\nTo Learn,", "sub": "That labs expect but lectures skip",
   "note": "Tips from a chemistry\\nPhD route", "mood": "wave", "prop": "none", "side": "left"}
  {"type": "item", "bg": "chalkboard", "title": "1- Python for Chemistry",
   "rows": [["Build", "..."], ["Tools", "..."], ["Learn", "..."]], "mood": "point", "prop": "paper", "side": "left"}
  {"type": "end", "bg": "shelves", "question": "Which one will you learn first?", "save": "Save this post for later",
   "follow": "Follow @phd.route_ for more PhD tips"}
bg: library | chalkboard | lab | shelves      side: left | right (where the penguin stands)
"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from template_winter import penguin  # noqa: E402

W, H = 1080, 1350
YEL, WHITE = "#FFD93D", "#FFFFFF"
GF = "/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/"
HAND, HAND_B = GF + "ComicRelief-Regular.ttf", GF + "ComicRelief-Bold.ttf"
LORA_I = "/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf"


def F(size, bold=False):
    return ImageFont.truetype(HAND_B if bold else HAND, size)


# ---------------- painted backgrounds ----------------
def bg_library(rnd, warm=False):
    img = Image.new("RGB", (W, H), "#6B4A2E" if warm else "#C9CDD3")
    d = ImageDraw.Draw(img)
    shelf_h = 230
    for row, y in enumerate(range(-40, H, shelf_h)):
        x = -20
        while x < W:
            w = rnd.randint(22, 58)
            pal = (["#7A2E22", "#8C5A2B", "#3F2A1C", "#A0522D", "#5C3A21", "#B08A57", "#2F3E46"] if warm
                   else ["#1F3A5F", "#C0392B", "#E8E3D5", "#2E86AB", "#7F8C8D", "#F4D35E", "#264653", "#E76F51", "#FFFFFF"])
            d.rectangle([x, y + rnd.randint(0, 30), x + w, y + shelf_h - 18], fill=rnd.choice(pal))
            x += w + rnd.randint(0, 4)
        d.rectangle([0, y + shelf_h - 18, W, y + shelf_h], fill="#4A3220" if warm else "#E9EBEE")
    img = img.filter(ImageFilter.GaussianBlur(9))
    floor = Image.new("RGB", (W, 360), "#A0603A" if not warm else "#5A3A22")
    img.paste(floor.filter(ImageFilter.GaussianBlur(4)), (0, H - 330)) if not warm else None
    return img


def bg_chalkboard(rnd):
    img = Image.new("RGB", (W, H), "#2F5D50")
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf", 50)
    eqs = ["PV = nRT", "ΔG = ΔH − TΔS", "k = A e^(−Ea/RT)", "pH = −log[H⁺]", "A = εlc", "E = E° − (RT/nF) ln Q",
           "C₆H₁₂O₆", "Kₑq", "∂u/∂t", "λ = h/p", "ΔE = hν", "rate = k[A]²", "H₂O ⇌ H⁺ + OH⁻"]
    for _ in range(28):
        t = rnd.choice(eqs)
        layer = Image.new("RGBA", (700, 100), (0, 0, 0, 0))
        ImageDraw.Draw(layer).text((10, 10), t, font=f, fill=(235, 240, 235, rnd.randint(60, 130)))
        layer = layer.rotate(rnd.uniform(-8, 8), expand=True)
        img.paste(layer, (rnd.randint(-100, W - 200), rnd.randint(0, H - 300)), layer)
    for _ in range(60):  # chalk smudges
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        d.ellipse([x, y, x + rnd.randint(40, 160), y + rnd.randint(10, 40)], fill="#3B6B5D")
    img = img.filter(ImageFilter.GaussianBlur(1.6))
    d = ImageDraw.Draw(img)
    d.rectangle([0, H - 150, W, H - 120], fill="#9C8F7A")
    d.rectangle([0, H - 120, W, H], fill="#3A3A3A")
    return img


def bg_lab(rnd):
    img = Image.new("RGB", (W, H), "#DCE6EE")
    d = ImageDraw.Draw(img)
    for y in range(0, 700, 120):  # wall tiles
        d.line([(0, y), (W, y)], fill="#C8D3DC", width=4)
    d.rectangle([0, 760, W, 830], fill="#2B2F36")  # bench top
    d.rectangle([0, 830, W, H], fill="#5B6573")
    for _ in range(14):  # glassware silhouettes
        x = rnd.randint(-40, W)
        hgt = rnd.randint(120, 300)
        col = rnd.choice(["#7FD1C8", "#F4A261", "#A8DADC", "#E9C46A", "#B5E48C"])
        if rnd.random() < 0.5:
            d.rectangle([x, 760 - hgt, x + 60, 760], fill="#F2F7FA", outline="#9FB3C1", width=4)
            d.rectangle([x + 4, 760 - hgt * 0.45, x + 56, 756], fill=col)
        else:
            d.polygon([(x + 20, 760 - hgt), (x + 50, 760 - hgt), (x + 50, 760 - hgt * 0.6), (x + 100, 760), (x - 30, 760), (x + 20, 760 - hgt * 0.6)], fill="#F2F7FA", outline="#9FB3C1")
            d.polygon([(x - 10, 760 - hgt * 0.25), (x + 80, 760 - hgt * 0.25), (x + 100, 760), (x - 30, 760)], fill=col)
    d.rectangle([700, 90, 1000, 420], fill="#F8FAFC", outline="#9FB3C1", width=6)  # window glow
    return img.filter(ImageFilter.GaussianBlur(8))


def background(kind, seed):
    rnd = random.Random(seed)
    img = {"library": lambda: bg_library(rnd), "shelves": lambda: bg_library(rnd, warm=True),
           "chalkboard": lambda: bg_chalkboard(rnd), "lab": lambda: bg_lab(rnd)}.get(kind, lambda: bg_library(rnd))()
    vign = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vign).ellipse([-300, -200, W + 300, H + 300], fill=255)
    vign = vign.filter(ImageFilter.GaussianBlur(160))
    dark = Image.new("RGB", (W, H), "#000000")
    return Image.composite(img, Image.blend(img, dark, 0.35), vign)


# ---------------- pieces ----------------
def spaced(d, xy, text, font, fill, spacing=4, shadow=True):
    x, y = xy
    for ch in text:
        if shadow:
            d.text((x + 2, y + 2), ch, font=font, fill=(0, 0, 0, 140))
        d.text((x, y), ch, font=font, fill=fill)
        x += d.textlength(ch, font=font) + spacing
    return x


def spaced_len(d, text, font, spacing=4):
    return sum(d.textlength(c, font=font) + spacing for c in text)


def wrap_spaced(d, text, font, maxw, spacing=4, first_offset=0):
    lines, cur = [], ""
    limit = maxw - first_offset
    for w in text.split():
        t = (cur + " " + w).strip()
        if spaced_len(d, t, font, spacing) <= limit or not cur:
            cur = t
        else:
            lines.append(cur); cur = w; limit = maxw
    lines.append(cur)
    return lines


def sticker(mood, prop, scale=1.25):
    p = penguin(mood, prop)
    p = p.resize((int(p.width * scale), int(p.height * scale)), Image.LANCZOS)
    pad = 30
    canvas = Image.new("RGBA", (p.width + 2 * pad, p.height + 2 * pad), (0, 0, 0, 0))
    canvas.paste(p, (pad, pad), p)
    a = canvas.split()[3]
    outline = a.filter(ImageFilter.MaxFilter(27))
    shadow = outline.filter(ImageFilter.GaussianBlur(10))
    out = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    out.paste(Image.new("RGBA", canvas.size, (0, 0, 0, 110)), (8, 10), shadow)
    out.paste(Image.new("RGBA", canvas.size, (255, 255, 255, 255)), (0, 0), outline)
    out.alpha_composite(canvas)
    return out


def swipe(img, x, y):
    layer = Image.new("RGBA", (330, 120), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    f = ImageFont.truetype(LORA_I, 72)
    try:
        f.set_variation_by_name("Bold Italic")
    except Exception:
        pass
    ld.text((14, 14), "Swipe !!", font=f, fill=(0, 0, 0, 120))
    ld.text((10, 10), "Swipe !!", font=f, fill=WHITE)
    layer = layer.rotate(4, resample=Image.BICUBIC, expand=True)
    img.paste(layer, (int(x), int(y)), layer)


def plane_tag(img, x, y):
    d = ImageDraw.Draw(img)
    d.polygon([(x, y + 22), (x + 52, y), (x + 30, y + 40)], outline=WHITE, width=4)
    d.line([(x + 52, y), (x + 22, y + 28), (x + 30, y + 40)], fill=WHITE, width=4)
    for k in range(3):
        d.line([(x - 30 + k * 10, y + 34), (x - 24 + k * 10, y + 34)], fill=WHITE, width=3)
    spaced(d, (x + 66, y), "@phd.route_", F(38), WHITE, 1)


def box(img, x0, y0, x1, y1, alpha=150):
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rectangle([x0, y0, x1, y1], fill=(20, 20, 20, alpha))
    return Image.alpha_composite(img.convert("RGBA"), ov)


def curved_text(img, cx, cy, r, text, start_deg, font, fill):
    d = ImageDraw.Draw(img)
    total = sum(d.textlength(c, font=font) for c in text) * 1.05
    ang = math.radians(start_deg)
    for ch in text:
        w = d.textlength(ch, font=font) * 1.05
        a = ang + (w / 2) / r
        layer = Image.new("RGBA", (90, 90), (0, 0, 0, 0))
        ImageDraw.Draw(layer).text((45 - w / 2, 20), ch, font=font, fill=fill)
        layer = layer.rotate(-math.degrees(a) - 90, resample=Image.BICUBIC)
        px, py = cx + r * math.cos(a) - 45, cy + r * math.sin(a) - 45
        img.paste(layer, (int(px), int(py)), layer)
        ang += w / r


def icons(d, cx, y):
    s = 70
    xs = [cx - 225, cx - 75, cx + 75, cx + 225]
    x = xs[0]  # heart
    d.ellipse([x - 34, y, x, y + 34], fill=WHITE); d.ellipse([x, y, x + 34, y + 34], fill=WHITE)
    d.polygon([(x - 33, y + 24), (x + 33, y + 24), (x, y + 62)], fill=WHITE)
    x = xs[1]  # bubble
    d.ellipse([x - 34, y - 2, x + 34, y + 60], fill=WHITE); d.polygon([(x + 10, y + 50), (x + 34, y + 66), (x + 26, y + 40)], fill=WHITE)
    x = xs[2]  # plane
    d.polygon([(x - 36, y + 8), (x + 36, y - 2), (x + 6, y + 64), (x - 2, y + 28)], fill=WHITE)
    x = xs[3]  # bookmark
    d.polygon([(x - 26, y - 2), (x + 26, y - 2), (x + 26, y + 64), (x, y + 44), (x - 26, y + 64)], fill=WHITE)


def draw(s, i, N):
    t = s.get("type", "item")
    img = background(s.get("bg", "library"), i * 13).convert("RGBA")
    d = ImageDraw.Draw(img)
    side = s.get("side", "left" if i % 2 else "right")
    if t == "end":
        img = box(img, 90, 140, W - 90, 1230, 170)
        d = ImageDraw.Draw(img)
        cx, cy, r = W / 2, 420, 165
        av = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0))
        ImageDraw.Draw(av).ellipse([0, 0, 2 * r, 2 * r], fill="#C6DEFA")
        p = penguin("wave", "none")
        p = p.crop((60, 40, 360, 300)).resize((300, 260), Image.LANCZOS)
        av.paste(p, (r - 150, r - 110), p)
        mask = Image.new("L", av.size, 0)
        ImageDraw.Draw(mask).ellipse([0, 0, 2 * r, 2 * r], fill=255)
        img.paste(av, (int(cx - r), int(cy - r)), mask)
        d = ImageDraw.Draw(img)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=WHITE, width=6)
        lf = ImageFont.truetype(LORA_I, 62)
        try:
            lf.set_variation_by_name("Bold Italic")
        except Exception:
            pass
        curved_text(img, cx, cy, r + 30, "PhD Route", -80, lf, WHITE)
        d = ImageDraw.Draw(img)
        y = cy + r + 70
        for ln in wrap_spaced(d, s["question"], F(46, True), 760, 3):
            spaced(d, ((W - spaced_len(d, ln, F(46, True), 3)) / 2, y), ln, F(46, True), WHITE, 3)
            y += 62
        icons(d, W / 2, y + 30)
        y += 140
        for key, size in (("save", 38), ("follow", 38)):
            for ln in wrap_spaced(d, s[key], F(size), 760, 3):
                spaced(d, ((W - spaced_len(d, ln, F(size), 3)) / 2, y), ln, F(size), WHITE, 3)
                y += 50
            y += 30
        return img.convert("RGB")

    # mascot sticker
    st = sticker(s.get("mood", "happy"), s.get("prop", "none"), 1.35 if t == "cover" else 1.2)
    if side == "left":
        st = st.transpose(Image.FLIP_LEFT_RIGHT) if s.get("prop", "none") == "none" else st
        sx = -60
    else:
        sx = W - st.width + 60
    sy = H - st.height + 10
    if t == "cover":
        tf = F(96, True)
        lines = s["title"].split("\n")
        y = 300
        for ln in lines:
            w = d.textlength(ln, font=tf)
            x = W - 80 - w
            d.text((x + 4, y + 5), ln, font=tf, fill=(0, 0, 0, 150))
            d.text((x, y), ln, font=tf, fill=WHITE)
            y += 110
        sf = F(50, True)
        w = d.textlength(s["sub"], font=sf)
        d.text((W - 80 - w + 3, y + 13), s["sub"], font=sf, fill=(0, 0, 0, 150))
        d.text((W - 80 - w, y + 10), s["sub"], font=sf, fill=YEL)
        # scribble underline
        pts = [(W - 80 - w + k * 12, y + 84 + (6 if k % 2 else 0)) for k in range(int(w / 12))]
        d.line(pts, fill=WHITE, width=4)
        if s.get("note"):
            ny = y + 170
            for ln in s["note"].split("\n"):
                spaced(d, (W - 470, ny), ln, F(38), WHITE, 4)
                ny += 50
            d.arc([W - 690, y + 120, W - 470, y + 260], 200, 330, fill=WHITE, width=4)
        img.alpha_composite(st, (int(sx), int(sy)))
    else:
        bx0 = 330 if side == "left" else 90
        bx1 = bx0 + 660
        # measure
        tf = F(64, True)
        bf = F(40)
        lf = F(40, True)
        tlines = wrap_spaced(d, s["title"], tf, bx1 - bx0 - 60, 1)
        h = 50 + len(tlines) * 76 + 30
        rows = []
        for lab, txt in s["rows"]:
            off = spaced_len(d, lab + ": ", lf, 4) + 30
            wl = wrap_spaced(d, txt, bf, bx1 - bx0 - 90, 4, first_offset=off - 30)
            rows.append((lab, wl, off))
            h += len(wl) * 54 + 36
        h += 30
        by0 = 240
        img = box(img, bx0, by0, bx1, by0 + h, 150)
        img.alpha_composite(st, (int(sx), int(sy)))
        d = ImageDraw.Draw(img)
        y = by0 + 40
        for ln in tlines:
            d.text((bx0 + 34, y + 4), ln, font=tf, fill=(0, 0, 0, 160))
            d.text((bx0 + 30, y), ln, font=tf, fill=YEL)
            y += 76
        y += 30
        for lab, wl, off in rows:
            d.ellipse([bx0 + 34, y + 20, bx0 + 46, y + 32], fill=WHITE)
            spaced(d, (bx0 + 60, y), lab + ":", lf, YEL, 4)
            for k, ln in enumerate(wl):
                spaced(d, (bx0 + 60 + (off - 30 if k == 0 else 0), y), ln, bf, WHITE, 4)
                y += 54
            y += 36
        assert by0 + h < H - 200, f"slide {i}: box too tall"
    swipe(img, W - 400 if side == "left" else 110, H - 330)
    plane_tag(img, W - 430 if side == "left" else 140, H - 150)
    return img.convert("RGB")


if __name__ == "__main__":
    slides = json.load(open(sys.argv[1]))
    outdir, prefix = sys.argv[2], sys.argv[3]
    for i, s in enumerate(slides, 1):
        draw(s, i, len(slides)).save(f"{outdir}/{prefix}_slide{i}.jpg", quality=92)
    print("ok", len(slides))
