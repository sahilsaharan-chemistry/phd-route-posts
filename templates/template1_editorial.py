"""Editorial carousel: cream grid paper, bold navy serif headlines, mint highlighter swipes,
hand-drawn arrow, line-icon tiles with a divider, penguin mascot on cover/CTA.
Usage: python3 make_carousel_editorial.py slides.json outdir date
Slide: {"type": "cover"|"text"|"list"|"cta", "title": "...", "hl": "word(s) in title to highlight",
        "body": "rich text with **keywords**", "rows": [{"icon": "...", "text": "rich **text**"}],
        "mood": ..., "prop": ...}
"""
import json, sys, math, random
from PIL import Image, ImageDraw, ImageFont


W, H = 1080, 1350
BG, GRID, INK, HL, TILE = "#FBF8F1", "#EEE8DB", "#13254A", (150, 222, 210, 150), "#DCF2EE"
LORA = "/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf"
LORA_I = "/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf"
M = 90


def lora(size, weight="Regular", italic=False):
    f = ImageFont.truetype(LORA_I if italic else LORA, size)
    name = (weight + " Italic" if weight != "Regular" else "Italic") if italic else weight
    try:
        f.set_variation_by_name(name)
    except Exception:
        pass
    return f


# ---------- rich text: **bold italic highlighted** ----------
def tokens(text):
    out, bold = [], False
    for i, part in enumerate(text.split("**")):
        for w in part.split(" "):
            if w:
                if out and w[0] in ".,;:!?)" and len(w) <= 3:
                    out[-1] = (out[-1][0] + w, out[-1][1])
                else:
                    out.append((w, bold))
        bold = not bold if i < len(text.split("**")) - 1 else bold
    return out


def layout(text, size, maxw, d):
    reg, bi = lora(size), lora(size, "Bold", True)
    lines, line, lw = [], [], 0
    sp = d.textlength(" ", font=reg)
    for para in text.split("\n"):
        for w, b in tokens(para):
            f = bi if b else reg
            ww = d.textlength(w, font=f)
            if line and lw + sp + ww > maxw:
                lines.append(line)
                line, lw = [], 0
            line.append((w, b, ww))
            lw += (sp if len(line) > 1 else 0) + ww
        lines.append(line)
        line, lw = [], 0
    return lines, reg, bi, sp


def draw_rich(img, x, y, text, size, maxw, lh=1.35):
    d = ImageDraw.Draw(img)
    lines, reg, bi, sp = layout(text, size, maxw, d)
    over = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(over)
    yy = y
    for line in lines:
        xx = x
        for k, (w, b, ww) in enumerate(line):
            if b:  # highlighter swipe, slightly irregular
                nxt = sp if k + 1 < len(line) and line[k + 1][1] else 0
                od.rounded_rectangle([xx - 4, yy + size * 0.55, xx + ww + nxt + 4, yy + size * 1.12], radius=8, fill=HL)
            xx += ww + sp
        yy += int(size * lh)
    img.paste(Image.alpha_composite(img.convert("RGBA"), over).convert("RGB"))
    d = ImageDraw.Draw(img)
    yy = y
    for line in lines:
        xx = x
        for w, b, ww in line:
            d.text((xx, yy), w, font=bi if b else reg, fill=INK)
            xx += ww + sp
        yy += int(size * lh)
    return yy


def text_height(text, size, maxw, lh=1.35):
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    return len(layout(text, size, maxw, d)[0]) * int(size * lh)


# ---------- arrow ----------
def arrow(d, x0, y0, x1, y1):
    d.ellipse([x0 - 7, y0 - 7, x0 + 7, y0 + 7], fill=INK)
    mid = x0 + (x1 - x0) * 0.42
    pts = [(x0, y0), (mid, y0)]
    for t in range(1, 21):
        u = t / 20
        pts.append((mid + (x1 - 70 - mid) * u, y0 + (y1 - y0) * (0.5 - 0.5 * math.cos(math.pi * u))))
    pts.append((x1, y1))
    d.line(pts, fill=INK, width=4, joint="curve")
    d.polygon([(x1 + 6, y1), (x1 - 22, y1 - 12), (x1 - 22, y1 + 12)], fill=INK)


# ---------- line icons (drawn in a 64x64 box centered at cx,cy) ----------
def icon(d, name, cx, cy):
    s, w = 1.0, 5
    L = lambda pts: d.line([(cx + a * s, cy + b * s) for a, b in pts], fill=INK, width=w, joint="curve")
    E = lambda x0, y0, x1, y1, **k: d.ellipse([cx + x0, cy + y0, cx + x1, cy + y1], outline=INK, width=w, **k)
    R = lambda x0, y0, x1, y1, r=6: d.rounded_rectangle([cx + x0, cy + y0, cx + x1, cy + y1], radius=r, outline=INK, width=w)
    if name == "search":
        E(-26, -26, 10, 10); L([(6, 6), (26, 26)])
    elif name == "pencil":
        L([(-22, 22), (-16, 4), (14, -26), (26, -14), (-4, 16), (-22, 22)]); L([(8, -20), (20, -8)])
    elif name == "globe":
        E(-26, -26, 26, 26); d.ellipse([cx - 11, cy - 26, cx + 11, cy + 26], outline=INK, width=4); L([(-26, 0), (26, 0)])
    elif name == "envelope":
        R(-28, -19, 28, 19, 4); L([(-28, -19), (0, 4), (28, -19)])
    elif name == "check":
        R(-24, -24, 24, 24, 6); L([(-12, 0), (-3, 10), (14, -10)])
    elif name == "clock":
        E(-26, -26, 26, 26); L([(0, -14), (0, 0), (12, 8)])
    elif name == "user":
        E(-12, -26, 12, -2); d.arc([cx - 24, cy + 2, cx + 24, cy + 46], 180, 360, fill=INK, width=w)
    elif name == "flask":
        L([(-8, -26), (-8, -6), (-24, 22), (24, 22), (8, -6), (8, -26)]); L([(-13, -26), (13, -26)]); L([(-15, 8), (15, 8)])
    elif name == "star":
        pts = []
        for k in range(10):
            r = 27 if k % 2 == 0 else 11
            a = math.radians(-90 + 36 * k)
            pts.append((r * math.cos(a), r * math.sin(a)))
        L(pts + [pts[0]])
    elif name == "question":
        E(-26, -26, 26, 26); d.text((cx - 10, cy - 24), "?", font=lora(38, "Bold"), fill=INK)
    elif name == "doc":
        L([(-18, -26), (8, -26), (20, -14), (20, 26), (-18, 26), (-18, -26)]); L([(-8, -6), (10, -6)]); L([(-8, 6), (10, 6)]); L([(-8, 16), (4, 16)])
    elif name == "cap":
        L([(-28, -6), (0, -20), (28, -6), (0, 8), (-28, -6)]); L([(-16, 0), (-16, 14), (0, 22), (16, 14), (16, 0)]); L([(24, -4), (24, 14)])
    elif name == "inbox":
        L([(-26, 0), (-16, -22), (16, -22), (26, 0), (26, 22), (-26, 22), (-26, 0), (-10, 0), (-6, 8), (6, 8), (10, 0), (26, 0)])
    elif name == "list":
        for yy in (-16, 0, 16):
            d.ellipse([cx - 26, cy + yy - 4, cx - 18, cy + yy + 4], fill=INK); L([(-10, yy), (26, yy)])


def background():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 45):
        d.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 45):
        d.line([(0, y), (W, y)], fill=GRID, width=1)
    return img


def title_block(img, s, y, size):
    """Draw serif title with highlighted phrase and an arrow off the last line. Returns bottom y."""
    d = ImageDraw.Draw(img)
    f = lora(size, "Bold")
    lines = []
    for part in s["title"].split("\n"):
        line = ""
        for w in part.split():
            t = (line + " " + w).strip()
            if d.textlength(t, font=f) <= W - 2 * M or not line:
                line = t
            else:
                lines.append(line); line = w
        lines.append(line)
    lh = int(size * 1.12)
    hl = s.get("hl")
    over = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(over)
    for k, ln in enumerate(lines):
        if hl and hl in ln:
            x0 = M + d.textlength(ln[: ln.index(hl)], font=f)
            x1 = x0 + d.textlength(hl, font=f)
            yy = y + k * lh
            od.polygon([(x0 - 6, yy + size * 0.80), (x1 + 10, yy + size * 0.74), (x1 + 4, yy + size * 1.08), (x0 - 2, yy + size * 1.12)], fill=HL)
    img.paste(Image.alpha_composite(img.convert("RGBA"), over).convert("RGB"))
    d = ImageDraw.Draw(img)
    for k, ln in enumerate(lines):
        d.text((M, y + k * lh), ln, font=f, fill=INK)
    last_w = d.textlength(lines[-1], font=f)
    ay = y + (len(lines) - 1) * lh + int(size * 0.62)
    if M + last_w + 40 < W - M - 200:
        arrow(d, M + last_w + 24, ay, W - M, ay + 70)
        bottom = y + len(lines) * lh + 60
    else:
        arrow(d, M + 10, ay + lh * 0.7, W - M, ay + lh * 0.7 + 60)
        bottom = y + len(lines) * lh + 90
    return bottom


def draw(s, i, N):
    img = background()
    d = ImageDraw.Draw(img)
    t = s.get("type", "list")
    if t == "cover":
        y = title_block(img, s, 430, 112)
        if s.get("body"):
            draw_rich(img, M, y + 20, s["body"], 50, W - 2 * M)
        d = ImageDraw.Draw(img)
        d.text((M, 330), s.get("kicker", "PHD APPLICATIONS"), font=lora(30, "Bold"), fill="#0F766E")
        d.line([(M, 376), (M + 70, 376)], fill="#0F766E", width=4)
        sf = lora(34, "SemiBold", True)
        sw = d.textlength("Swipe", font=sf)
        sx, sy = W - M - sw - 70, H - 200
        d.text((sx, sy), "Swipe", font=sf, fill=INK)
        d.line([(sx + sw + 14, sy + 24), (W - M, sy + 24)], fill=INK, width=4)
        d.polygon([(W - M + 6, sy + 24), (W - M - 14, sy + 14), (W - M - 14, sy + 34)], fill=INK)
    elif t in ("text", "cta"):
        tsize = 96 if t == "text" else 86
        th = 2 * int(tsize * 1.12)
        y = title_block(img, s, 420 if t == "text" else 300, tsize)
        draw_rich(img, M, y + 40, s["body"], 50, W - 2 * M - 40, lh=1.45)
    else:
        rows = s["rows"]
        tw = W - 2 * M - 170
        hs = [max(110, text_height(r["text"], 44, tw)) for r in rows]
        total_rows = sum(hs) + 50 * (len(rows) - 1)
        title_h = 2 * int(92 * 1.12) + 60
        y0 = max(150, (H - 170 - title_h - 60 - total_rows) // 2 + 40)
        y = title_block(img, s, y0, 92) + 50
        for r, h in zip(rows, hs):
            d = ImageDraw.Draw(img)
            ty = y + (h - 110) // 2 if h > 110 else y
            d.rounded_rectangle([M, ty, M + 110, ty + 110], radius=24, fill=TILE)
            icon(d, r["icon"], M + 55, ty + 55)
            d.line([(M + 140, y + 4), (M + 140, y + h - 4)], fill=INK, width=3)
            th = text_height(r["text"], 44, tw)
            draw_rich(img, M + 170, y + max(0, (h - th) // 2), r["text"], 44, tw)
            y += h + 50
        assert y < H - 140, f"slide {i} overflows: {y}"
    d = ImageDraw.Draw(img)
    hf = lora(32, "SemiBold")
    tag = "@phd.route_"
    d.text(((W - d.textlength(tag, font=hf)) / 2, H - 95), tag, font=hf, fill=INK)
    return img


if __name__ == "__main__":
    slides = json.load(open(sys.argv[1]))
    outdir, date = sys.argv[2], sys.argv[3]
    for i, s in enumerate(slides, 1):
        draw(s, i, len(slides)).save(f"{outdir}/{date}_slide{i}.jpg", quality=93)
    print("ok", len(slides))
