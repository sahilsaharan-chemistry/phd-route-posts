"""TEMPLATE 5 — "Paper of the Week" (pastel sticker-notes style) for @phd.route_.

Look: pale blue-lavender paper, soft watercolor wisps at the sides, lavender/blue brush-stroke
highlights behind titles, tall bubbly ALL-CAPS lettering with thick outlines (white fill + violet,
magenta or teal outline), pastel hand-drawn DNA/molecule bands, a row of line-art chemistry doodles
at the bottom with the penguin mascot inside a scribbled lavender heart in the centre.

Usage:  python3 template5_paper.py slides.json outdir prefix
Slides (type):
  cover  {"kicker": "PAPER OF THE WEEK", "title": "A MOBILE\\nROBOTIC CHEMIST", "sub": "NATURE · 2020"}
  text   {"title": "THE BIG IDEA", "title2": "optional magenta line", "body": "...", "close": "optional lavender line",
          "doodles": ["flask", "robot"]}
  points {"title": "KEY FINDINGS", "points": ["...", "..."], "close": "...", "doodles": [...]}
  figure {"title": "FIGURE 2", "title2": "optional", "image": "path/to/figure.jpg", "caption": "one-sentence explanation",
          "credit": "Figure: Author et al., Journal (Year), CC BY 4.0"}   (only CC BY / CC0 figures)
  cite   {"title": "READ IT YOURSELF", "card_title": "...", "card_lines": ["authors", "journal", "DOI ..."], "close": "...", "cta": "..."}
Doodles: flask, beaker, benzene, magnifier, robot, tubes, molecule, sun, battery, laptop
"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from penguins import mascot  # noqa: E402

W, H = 1080, 1350
BG = "#EEF4FB"
VIOLET, MAGENTA, TEAL, LAV, INK = "#5B3FB5", "#B83DBA", "#2B8A8A", "#8E7CD6", "#2A2440"
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
INTER = "/usr/share/fonts/opentype/inter/"


def F(size):
    return ImageFont.truetype(ANTON, size)


def outlined(d, xy, text, size, stroke_col, stroke=None, fill="#FFFFFF"):
    f = F(size)
    stroke = stroke or max(3, size // 14)
    d.text(xy, text, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_col)


def centered_lines(d, y, lines, size, stroke_col, fill="#FFFFFF", lh=1.08, maxw=980):
    f = F(size)
    out = []
    for ln in lines:
        words, cur = ln.split(), ""
        for w in words:
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= maxw or not cur:
                cur = t
            else:
                out.append(cur); cur = w
        out.append(cur)
    for ln in out:
        outlined(d, ((W - d.textlength(ln, font=f)) / 2, y), ln, size, stroke_col, fill=fill)
        y += int(size * lh)
    return y


def brush(img, x0, y0, x1, y1, color, seed):
    rnd = random.Random(seed)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    r, g, b = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    for k in range(int((y1 - y0) / 9) + 1):
        yy = y0 + k * 9
        d.line([(x0 + rnd.randint(-30, 20), yy), (x1 + rnd.randint(-20, 30), yy + rnd.randint(-2, 2))], fill=(r, g, b, rnd.randint(190, 240)), width=16)
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(2)))


def wisps(img, seed):
    rnd = random.Random(seed)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for side in (0, 1):
        x = -60 if side == 0 else W - 160
        for col in ((255, 120, 180, 110), (90, 205, 215, 110), (160, 135, 240, 110)):
            yy = rnd.randint(760, 900)
            d.ellipse([x + rnd.randint(-40, 40), yy, x + 200 + rnd.randint(-40, 40), yy + rnd.randint(40, 80)], fill=col)
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(40)))


def chem_band(img, y, seed=0, faded=False):
    """Pastel band of linked benzene rings and ball-and-stick atoms (chemistry, not DNA)."""
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    fills = ["#B8A6F0", "#9AD8D8", "#F7E08A", "#F28CA8", "#A8E6B0"]
    line = INK if not faded else "#B9BED0"
    r = 44
    x = -30
    k = 0
    prev = None
    while x < W + 60:
        cy = y + (18 if k % 2 else -18)
        pts = [(x + r * math.cos(math.radians(60 * j + 30)), cy + r * math.sin(math.radians(60 * j + 30))) for j in range(6)]
        if prev:
            d.line([prev, pts[3]], fill=line, width=6)
        col = rnd.choice(fills) if not faded else "#E3E6F2"
        d.polygon(pts, fill=col)
        d.line(pts + [pts[0]], fill=line, width=5, joint="curve")
        d.ellipse([x - r * 0.5, cy - r * 0.5, x + r * 0.5, cy + r * 0.5], outline=line, width=4)
        # side group: ball-and-stick atom
        ax, ay = pts[1]
        ex, ey = ax, ay + 38
        d.line([(ax, ay), (ex, ey)], fill=line, width=5)
        acol = rnd.choice(fills) if not faded else "#E3E6F2"
        d.ellipse([ex - 14, ey - 14, ex + 14, ey + 14], fill=acol, outline=line, width=4)
        prev = pts[0]
        x += 2 * r + 46
        k += 1


def helix(img, y, amp=46, seed=0, faded=False):
    d = ImageDraw.Draw(img)
    rungs = ["#F28CA8", "#9AD8D8", "#F7E08A", "#B8A6F0", "#A8E6B0"]
    rnd = random.Random(seed)
    a_pts, b_pts = [], []
    for x in range(-20, W + 21, 6):
        ph = x / 95
        a_pts.append((x, y + amp * math.sin(ph)))
        b_pts.append((x, y + amp * math.sin(ph + math.pi)))
    for x in range(-20, W + 21, 22):
        ph = x / 95
        ya, yb = y + amp * math.sin(ph), y + amp * math.sin(ph + math.pi)
        d.line([(x, ya), (x, yb)], fill=rnd.choice(rungs) if not faded else "#D8DDEB", width=7)
    d.line(a_pts, fill="#7FC7D3" if not faded else "#C9D3E6", width=14, joint="curve")
    d.line(b_pts, fill="#A898E0" if not faded else "#CFC8EA", width=14, joint="curve")
    d.line(a_pts, fill=INK if not faded else "#B9BED0", width=2)
    d.line(b_pts, fill=INK if not faded else "#B9BED0", width=2)


# ---------- line-art doodles (ink outline + pastel fill), ~260 px box ----------
def doodle(name, cx, cy, s=1.0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    w = int(5 * s)

    def P(pts, fill=None):
        pp = [(cx + x * s, cy + y * s) for x, y in pts]
        d.polygon(pp, fill=fill)
        d.line(pp + [pp[0]], fill=INK, width=w, joint="curve")

    def Ell(x0, y0, x1, y1, fill=None):
        d.ellipse([cx + x0 * s, cy + y0 * s, cx + x1 * s, cy + y1 * s], fill=fill, outline=INK, width=w)

    def Ln(pts, col=INK, ww=None):
        d.line([(cx + x * s, cy + y * s) for x, y in pts], fill=col, width=ww or w, joint="curve")
    if name == "flask":
        P([(-22, -110), (22, -110), (22, -40), (90, 95), (-90, 95), (-22, -40)], "#F4F6FB")
        P([(-58, 30), (58, 30), (90, 95), (-90, 95)], "#B8A6F0")
        Ln([(-34, -110), (34, -110)])
        for bx, by, br in ((-20, 60, 10), (25, 50, 7), (5, 10, 8), (-8, -30, 6)):
            Ell(bx - br, by - br, bx + br, by + br)
    elif name == "beaker":
        P([(-70, -90), (70, -90), (60, 100), (-60, 100)], "#F4F6FB")
        P([(-66, 10), (66, 10), (60, 100), (-60, 100)], "#9AD8D8")
        for k in range(4):
            Ln([(-70, -60 + k * 30), (-45, -60 + k * 30)], ww=int(3 * s))
    elif name == "benzene":
        pts = [(80 * math.cos(math.radians(60 * k + 30)), 80 * math.sin(math.radians(60 * k + 30))) for k in range(6)]
        P(pts, "#F7E08A")
        Ell(-42, -42, 42, 42)
        for k in range(0, 6, 2):
            x, y = pts[k]
            Ln([(x, y), (x * 1.5, y * 1.5)])
            Ell(x * 1.5 - 14, y * 1.5 - 14, x * 1.5 + 14, y * 1.5 + 14, "#F28CA8")
    elif name == "magnifier":
        Ln([(55, 55), (120, 120)], ww=int(18 * s))
        Ell(-90, -90, 75, 75, "#DDF1F3")
        # molecule inside
        for (x0, y0), (x1, y1) in (((-40, -20), (0, 10)), ((0, 10), (35, -25)), ((0, 10), (5, 50))):
            Ln([(x0, y0), (x1, y1)])
        for x, y, c in ((-40, -20, "#F28CA8"), (0, 10, "#7FC7D3"), (35, -25, "#B8A6F0"), (5, 50, "#F7E08A")):
            Ell(x - 14, y - 14, x + 14, y + 14, c)
    elif name == "robot":
        P([(-90, 100), (90, 100), (80, 70), (-80, 70)], "#B8A6F0")
        Ln([(-20, 70), (-40, -10), (40, -70)], ww=int(26 * s))
        Ln([(-20, 70), (-40, -10), (40, -70)], col="#F4F6FB", ww=int(16 * s))
        Ell(-55, -25, -25, 5, "#7FC7D3")
        Ell(25, -85, 55, -55, "#7FC7D3")
        Ln([(55, -70), (85, -90)]); Ln([(55, -70), (90, -60)])
        P([(70, -40), (100, -40), (95, 0), (75, 0)], "#F4F6FB")
        P([(72, -20), (98, -20), (95, 0), (75, 0)], "#F28CA8")
    elif name == "tubes":
        P([(-100, 40), (100, 40), (100, 70), (-100, 70)], "#F7E08A")
        for k, col in enumerate(("#F28CA8", "#9AD8D8", "#B8A6F0", "#A8E6B0")):
            x = -75 + k * 50
            P([(x - 14, -90), (x + 14, -90), (x + 14, 60), (x, 75), (x - 14, 60)], "#F4F6FB")
            P([(x - 14, -10 - k * 12), (x + 14, -10 - k * 12), (x + 14, 60), (x, 75), (x - 14, 60)], col)
    elif name == "molecule":
        nodes = [(-80, 30), (-30, -40), (30, 20), (85, -45), (40, 90)]
        for a, b in ((0, 1), (1, 2), (2, 3), (2, 4)):
            Ln([nodes[a], nodes[b]], ww=int(8 * s))
        for (x, y), c in zip(nodes, ("#F28CA8", "#7FC7D3", "#B8A6F0", "#F7E08A", "#A8E6B0")):
            Ell(x - 26, y - 26, x + 26, y + 26, c)
    elif name == "sun":
        Ell(-55, -55, 55, 55, "#F7E08A")
        for k in range(10):
            a = math.radians(36 * k)
            Ln([(75 * math.cos(a), 75 * math.sin(a)), (105 * math.cos(a), 105 * math.sin(a))])
    elif name == "battery":
        P([(-60, -95), (60, -95), (60, 100), (-60, 100)], "#F4F6FB")
        P([(-25, -115), (25, -115), (25, -95), (-25, -95)], "#B8A6F0")
        P([(-50, 20), (50, 20), (50, 90), (-50, 90)], "#A8E6B0")
        Ln([(0, -60), (-20, -10), (15, -10), (-5, 40)], ww=int(7 * s))
    elif name == "laptop":
        P([(-90, -70), (90, -70), (90, 50), (-90, 50)], "#DDF1F3")
        P([(-115, 50), (115, 50), (125, 80), (-125, 80)], "#B8A6F0")
        for k in range(4):
            Ln([(-65, -45 + k * 22), (-65 + [110, 70, 90, 50][k], -45 + k * 22)], col="#7FC7D3", ww=int(6 * s))
    return lay


def heart_logo(img, cx, cy):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rnd = random.Random(3)
    for k in range(260):  # scribbled lavender heart
        t = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.2, 1.0)
        x = 16 * math.sin(t) ** 3 * r
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * r
        d.line([(cx + x * 10, cy + y * 10), (cx + x * 10 + 30, cy + y * 10 - 18)], fill=(190, 175, 235, 150), width=6)
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.2)))
    m = mascot("happy", "none")
    m = m.resize((int(m.width * 0.42), int(m.height * 0.42)), Image.LANCZOS)
    img.alpha_composite(m, (int(cx - m.width / 2 + 30), int(cy - m.height / 2 + 10)))


def bottom_row(img, names, y=1180):
    left, right = (names + ["flask", "molecule"])[:2]
    img.alpha_composite(doodle(left, 150, y, 1.05))
    heart_logo(img, W / 2, y - 10)
    img.alpha_composite(doodle(right, W - 150, y, 1.05))


BODY = "#1D4B57"


def wrap_plain(d, text, f, maxw):
    out = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= maxw or not cur:
                cur = t
            else:
                out.append(cur); cur = w
        out.append(cur)
    return out


def card(img, x0, y0, x1, y1):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([x0, y0, x1, y1], radius=36, fill=(255, 255, 255, 215), outline=(196, 186, 236, 255), width=4)
    img.alpha_composite(lay)


def body_text(img, y, text, size=44, maxw=860):
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(INTER + "Inter-SemiBold.otf", size)
    lines = wrap_plain(d, text, f, maxw)
    lh = int(size * 1.42)
    card(img, 70, y - 10, W - 70, y + len(lines) * lh + 40)
    d = ImageDraw.Draw(img)
    yy = y + 22
    for ln in lines:
        d.text(((W - d.textlength(ln, font=f)) / 2, yy), ln, font=f, fill=BODY)
        yy += lh
    return y + len(lines) * lh + 40


def draw(s, i, N):
    img = Image.new("RGBA", (W, H), BG)
    # faint grid of tiny dots for texture
    d = ImageDraw.Draw(img)
    for yy in range(0, H, 36):
        for xx in range(0, W, 36):
            d.point((xx, yy), fill="#E0E8F3")
    wisps(img, i)
    d = ImageDraw.Draw(img)
    t = s["type"]
    if t == "cover":
        d = ImageDraw.Draw(img)
        centered_lines(d, 105, [s["kicker"]], 76, TEAL)
        chem_band(img, 275, seed=i)
        brush(img, 160, 430, 920, 490, "#CFE3F3", i)
        brush(img, 90, 510, 990, 580, "#D6CCF2", i + 1)
        brush(img, 160, 600, 920, 670, "#CFE3F3", i + 2)
        d = ImageDraw.Draw(img)
        y = centered_lines(d, 420, s["title"].split("\n"), 138, VIOLET, lh=1.02)
        y2 = centered_lines(d, y + 40, s["sub"].split("\n"), 64, MAGENTA, lh=1.1)
        for k, nm in enumerate(["flask", "benzene", "tubes", "beaker", "molecule"]):
            img.alpha_composite(doodle(nm, 170 + k * 185, y2 + 75, 0.42))
        bottom_row(img, s.get("doodles", ["robot", "sun"]))
    elif t in ("text", "points"):
        brush(img, 40, 170, 1040, 330 if s.get("title2") else 260, "#D6CCF2", i)
        d = ImageDraw.Draw(img)
        y = centered_lines(d, 150, [s["title"]], 104, VIOLET)
        if s.get("title2"):
            y = centered_lines(d, y - 6, [s["title2"]], 84, MAGENTA)
        y += 30
        if t == "text":
            y = body_text(img, y, s["body"])
            d = ImageDraw.Draw(img)
        else:
            f = ImageFont.truetype(INTER + "Inter-SemiBold.otf", 44)
            blocks = [wrap_plain(d, p, f, 760) for p in s["points"]]
            hgt = sum(len(b) * 58 + 28 for b in blocks) + 30
            card(img, 60, y - 10, W - 60, y + hgt)
            d = ImageDraw.Draw(img)
            y += 22
            for k, lines in enumerate(blocks, 1):
                d.ellipse([95, y, 155, y + 60], fill=MAGENTA)
                d.text((125 - d.textlength(str(k), font=F(40)) / 2, y + 3), str(k), font=F(40), fill="#FFFFFF")
                for ln in lines:
                    d.text((185, y + 4), ln, font=f, fill=BODY)
                    y += 58
                y += 28
            y += 10
        if s.get("close"):
            y = centered_lines(d, max(y + 20, 900 - 60 * len(s["close"].split("\n"))), s["close"].split("\n"), 72, LAV, lh=1.05)
        assert y < 1040, f"slide {i} text too long ({y})"
        bottom_row(img, s.get("doodles", ["flask", "molecule"]))
    elif t == "figure":
        brush(img, 40, 130, 1040, 230 if not s.get("title2") else 300, "#D6CCF2", i)
        d = ImageDraw.Draw(img)
        y = centered_lines(d, 115, [s["title"]], 96, VIOLET)
        if s.get("title2"):
            y = centered_lines(d, y - 6, [s["title2"]], 70, MAGENTA)
        y += 20
        fig = Image.open(s["image"]).convert("RGB")
        box_w, box_h = W - 140, 1240 - y - 260
        k = min(box_w / fig.width, box_h / fig.height)
        fig = fig.resize((int(fig.width * k), int(fig.height * k)), Image.LANCZOS)
        fx = (W - fig.width) // 2
        card(img, fx - 24, y - 4, fx + fig.width + 24, y + fig.height + 44)
        img.paste(fig, (fx, y + 20))
        d = ImageDraw.Draw(img)
        y += fig.height + 70
        cf = ImageFont.truetype(INTER + "Inter-SemiBold.otf", 38)
        for ln in wrap_plain(d, s.get("caption", ""), cf, 900):
            d.text(((W - d.textlength(ln, font=cf)) / 2, y), ln, font=cf, fill=BODY)
            y += 50
        crf = ImageFont.truetype(INTER + "Inter-Regular.otf", 26)
        for ln in wrap_plain(d, s["credit"], crf, 940):
            d.text(((W - d.textlength(ln, font=crf)) / 2, y + 8), ln, font=crf, fill="#5A6475")
            y += 34
        assert y < 1250, f"slide {i} figure slide too tall ({y})"
    elif t == "cite":
        brush(img, 40, 160, 1040, 260, "#D6CCF2", i)
        d = ImageDraw.Draw(img)
        y = centered_lines(d, 140, [s["title"]], 104, VIOLET) + 30
        # white citation card
        cx0, cx1 = 60, W - 60
        tf = ImageFont.truetype(INTER + "Inter-Bold.otf", 40)
        lf = ImageFont.truetype(INTER + "Inter-Regular.otf", 33)
        lines = []
        for ln in [s["card_title"]] + s["card_lines"]:
            f = tf if not lines else lf
            cur = ""
            for wd in ln.split():
                tt = (cur + " " + wd).strip()
                if d.textlength(tt, font=f) <= cx1 - cx0 - 330 or not cur:
                    cur = tt
                else:
                    lines.append((cur, f)); cur = wd
            lines.append((cur, f))
        ch = max(290, 60 + sum(int(f.size * 1.35) for _, f in lines))
        d.rectangle([cx0, y, cx1, y + ch], fill="#FFFFFF", outline="#E3E6EF", width=3)
        # mini cover thumbnail
        d.rectangle([cx0 + 25, y + 25, cx0 + 255, y + ch - 25], fill="#EEF4FB", outline=MAGENTA, width=3)
        thumb = doodle("robot", 0, 0, 0.7).crop((0, 0, 1, 1))  # placeholder no-op
        img.alpha_composite(doodle("robot", cx0 + 140, y + ch / 2, 0.75))
        d = ImageDraw.Draw(img)
        ty = y + 35
        for ln, f in lines:
            d.text((cx0 + 285, ty), ln, font=f, fill="#1E1E1E")
            ty += int(f.size * 1.35)
        y += ch + 50
        if s.get("close"):
            y = centered_lines(d, y, s["close"].split("\n"), 64, TEAL, lh=1.08)
        if s.get("cta"):
            y = centered_lines(d, y + 20, s["cta"].split("\n"), 84, MAGENTA, lh=1.05)
        assert y < 1040, f"slide {i} text too long ({y})"
        bottom_row(img, s.get("doodles", ["magnifier", "tubes"]))
    d = ImageDraw.Draw(img)
    hf = ImageFont.truetype(INTER + "Inter-Bold.otf", 28)
    d.text((W - 60 - d.textlength("@phd.route_", font=hf), 60), "@phd.route_", font=hf, fill=VIOLET)
    return img.convert("RGB")


if __name__ == "__main__":
    slides = json.load(open(sys.argv[1]))
    outdir, prefix = sys.argv[2], sys.argv[3]
    for i, s in enumerate(slides, 1):
        draw(s, i, len(slides)).save(f"{outdir}/{prefix}_slide{i}.jpg", quality=93)
    print("ok", len(slides))
