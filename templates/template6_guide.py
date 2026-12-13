"""Template 6 - "Clean Grid Guide" for PhD admission posts (USA, Canada, Europe, Australia & NZ).
White grid paper, teal wave on the left edge, big green Poppins titles with a two-tone icon,
a drawn infographic panel (no screenshots), four icon cards, and a mint key-fact pill.
Cover: heavy black headline with a blue band + yellow highlight, mascot at a desk with a
labelled book stack. CTA: icon rows + mascot + navy pill.

Usage: python3 template6_guide.py slides.json outdir
Slides (JSON list):
 {"type":"cover","lines":["PHD IN","THE USA:","WHAT TO KNOW"],"band":1,"hl":"USA","sub":"...",
  "books":["Funding","SOP","LORs","Visa","Deadlines"],"badge":"$"}
 {"type":"topic","title":"Funding","icon":"money","sub":"one-line description",
  "panel":{"kind":"stats"|"timeline"|"checklist"|"compare", ...},
  "cards":[{"icon":"doc","label":"SOP","cap":"optional small caption"} x4],
  "pill":{"icon":"bulb","text":"Key tip in one line"}}
 {"type":"cta","pre":"Use These","hl":"5 Steps","post":"to Build a Stronger\nPhD Application!",
  "rows":[{"icon":"doc","text":"Shortlist"}...],"button":"SAVE this","button2":"& follow @phd.route_ for more"}
Panel kinds:
 stats:     {"items":[{"value":"5-6 yrs","label":"Duration"}...]}  (up to 6 bubbles)
 timeline:  {"items":[{"when":"Aug-Sep","what":"Shortlist labs"}...]} (3-5 steps)
 checklist: {"items":["text", ...]} (3-5)
 compare:   {"left":{"head":"MSc route","items":[...]},"right":{"head":"Direct PhD","items":[...]}}
"""
import json, os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import penguins

W, H = 1080, 1350
S = 4  # icon supersampling
WHITE, GRID = "#FFFFFF", "#E9EDF1"
GREEN, NAVY, TEAL, MINT = "#0B6E55", "#14213D", "#12A89E", "#A6EED8"
YEL, BLUE, LBLUE = "#FFD21F", "#1652C8", "#DCEBFA"
BUBBLES = ["#2BAE66", "#0E7C7B", "#F2A541", "#E4572E", "#7A4EAB", "#3A86FF"]
GF = "/usr/share/fonts/truetype/google-fonts/"
INTER = "/usr/share/fonts/opentype/inter/"


def F(name, size):
    paths = {"pb": GF + "Poppins-Bold.ttf", "pm": GF + "Poppins-Medium.ttf",
             "arch": GF + "ofl/archivoblack/ArchivoBlack-Regular.ttf",
             "im": INTER + "Inter-Medium.otf", "isb": INTER + "Inter-SemiBold.otf",
             "ib": INTER + "Inter-Bold.otf", "ixb": INTER + "Inter-ExtraBold.otf"}
    return ImageFont.truetype(paths[name], size)


def wrap(d, text, font, maxw):
    out = []
    for para in text.split("\n"):
        line = ""
        for w in para.split():
            t = (line + " " + w).strip()
            if d.textlength(t, font=font) <= maxw or not line:
                line = t
            else:
                out.append(line)
                line = w
        out.append(line)
    return out


def fit(d, text, fname, size, maxw, maxlines, minsize=20):
    while size > minsize:
        f = F(fname, size)
        ls = wrap(d, text, f, maxw)
        if len(ls) <= maxlines and all(d.textlength(l, font=f) <= maxw for l in ls):
            return f, ls
        size -= 2
    f = F(fname, minsize)
    return f, wrap(d, text, f, maxw)


# ------------------------------------------------------------------ icons (two-tone)
def icon(name, size, ink=NAVY, fill=YEL):
    """Navy outline icon with yellow accent fill, returns RGBA of size x size."""
    n = 100 * S
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 7 * S

    def R(x0, y0, x1, y1, r=8, f=None, o=ink, w=lw):
        d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], r * S, fill=f, outline=o, width=w)

    def C(cx, cy, r, f=None, o=ink, w=lw):
        d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=f, outline=o, width=w)

    def Ln(pts, w=lw, c=ink):
        p = [(x * S, y * S) for x, y in pts]
        d.line(p, fill=c, width=w, joint="curve")
        for x, y in (p[0], p[-1]):
            d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=c)

    def Pg(pts, f=None, o=ink, w=lw):
        p = [(x * S, y * S) for x, y in pts]
        if f:
            d.polygon(p, fill=f)
        if o:
            d.line(p + [p[0]], fill=o, width=w, joint="curve")

    if name == "cap":
        Pg([(50, 18), (94, 38), (50, 58), (6, 38)], f=fill)
        Pg([(26, 48), (26, 70), (74, 70), (74, 48)], o=None)
        d.chord([26 * S, 52 * S, 74 * S, 84 * S], 0, 180, outline=ink, width=lw)
        Ln([(26, 48), (26, 68)]); Ln([(74, 48), (74, 68)])
        Ln([(86, 41), (86, 72)]); C(86, 76, 5, f=fill)
    elif name == "flask":
        Pg([(40, 14), (40, 40), (16, 82), (84, 82), (60, 40), (60, 14)], o=None)
        Pg([(25, 66), (75, 66), (84, 82), (16, 82)], f=fill, o=None)
        Ln([(40, 14), (40, 40), (16, 84), (84, 84), (60, 40), (60, 14)]); Ln([(34, 14), (66, 14)])
        C(42, 74, 4, f=WHITE, w=3 * S); C(58, 72, 3, f=WHITE, w=3 * S)
    elif name == "globe":
        C(50, 50, 38, f=fill); d.ellipse([28 * S, 12 * S, 72 * S, 88 * S], outline=ink, width=lw)
        Ln([(12, 50), (88, 50)]); Ln([(50, 12), (50, 88)])
        d.arc([16 * S, 22 * S, 84 * S, 40 * S], 0, 180, fill=ink, width=lw - S)
        d.arc([16 * S, 60 * S, 84 * S, 78 * S], 180, 360, fill=ink, width=lw - S)
    elif name == "money":
        R(8, 26, 92, 74, 8); C(50, 50, 14, f=fill)
        d.text((50 * S, 51 * S), "$", font=F("ib", 20 * S), fill=ink, anchor="mm")
        C(22, 50, 3, f=ink, w=S); C(78, 50, 3, f=ink, w=S)
    elif name == "doc":
        Pg([(22, 10), (62, 10), (80, 28), (80, 90), (22, 90)], f=WHITE)
        Pg([(62, 10), (62, 28), (80, 28)], f=fill)
        for y in (44, 58, 72):
            Ln([(34, y), (68, y)], w=5 * S)
    elif name == "calendar":
        R(10, 18, 90, 88, 10, f=WHITE); d.rounded_rectangle([10 * S + lw // 2, 18 * S + lw // 2, 90 * S - lw // 2, 38 * S], 8 * S, fill=fill)
        Ln([(10, 38), (90, 38)]); Ln([(30, 8), (30, 26)]); Ln([(70, 8), (70, 26)])
        for x in (28, 50, 72):
            for y in (54, 72):
                C(x, y, 4, f=ink, w=S)
    elif name == "target":
        C(50, 52, 38); C(50, 52, 24, f=fill); C(50, 52, 9, f=WHITE)
        Ln([(50, 52), (86, 16)]); Pg([(86, 16), (74, 14), (88, 6), (94, 22), (86, 16)], f=fill)
    elif name == "chart":
        for i, (x, h) in enumerate([(14, 22), (36, 38), (58, 54), (80, 70)]):
            R(x - 8, 88 - h, x + 8, 88, 3, f=fill if i % 2 else WHITE)
    elif name == "bulb":
        C(50, 40, 26, f=fill); R(38, 66, 62, 80, 4, f=WHITE); Ln([(42, 88), (58, 88)])
        for a in (200, 240, 300, 340):
            r = math.radians(a)
            Ln([(50 + 34 * math.cos(r), 40 + 34 * math.sin(r)), (50 + 44 * math.cos(r), 40 + 44 * math.sin(r))], w=5 * S)
    elif name == "shield":
        Pg([(50, 8), (86, 22), (82, 58), (50, 92), (18, 58), (14, 22)], f=fill)
        Ln([(32, 50), (46, 64), (70, 36)], w=9 * S)
    elif name == "laptop":
        R(18, 18, 82, 64, 6, f=WHITE); Pg([(8, 70), (92, 70), (86, 84), (14, 84)], f=fill)
        Pg([(44, 30), (44, 52), (60, 41)], f=fill, w=4 * S)
    elif name == "book":
        Pg([(50, 24), (50, 86), (10, 76), (10, 14)], f=WHITE); Pg([(50, 24), (90, 14), (90, 76), (50, 86)], f=fill)
        for y in (34, 48, 62):
            Ln([(20, y - 4), (40, y)], w=4 * S); Ln([(60, y), (80, y - 4)], w=4 * S)
    elif name == "mail":
        R(8, 22, 92, 78, 8, f=WHITE); Pg([(8, 24), (50, 56), (92, 24)], f=fill)
    elif name == "plane":
        Pg([(8, 46), (92, 12), (64, 88), (48, 58)], f=WHITE); Pg([(48, 58), (92, 12), (40, 76)], f=fill)
    elif name == "passport":
        R(20, 8, 80, 92, 8, f=fill); C(50, 42, 16, f=WHITE)
        Ln([(34, 42), (66, 42)], w=4 * S); Ln([(36, 72), (64, 72)], w=5 * S)
    elif name == "people":
        C(36, 34, 13, f=fill); C(68, 38, 11, f=WHITE)
        d.chord([12 * S, 54 * S, 60 * S, 104 * S], 180, 360, outline=ink, width=lw, fill=fill)
        d.arc([50 * S, 58 * S, 90 * S, 100 * S], 180, 360, fill=ink, width=lw)
    elif name == "clock":
        C(50, 50, 38, f=fill); C(50, 50, 28, f=WHITE, w=S); Ln([(50, 30), (50, 50), (66, 60)])
    elif name == "star":
        pts = []
        for i in range(10):
            r = 40 if i % 2 == 0 else 17
            a = math.radians(-90 + 36 * i)
            pts.append((50 + r * math.cos(a), 52 + r * math.sin(a)))
        Pg(pts, f=fill)
    elif name == "pin":
        d.pieslice([22 * S, 10 * S, 78 * S, 66 * S], 150, 390, fill=fill)
        Pg([(26, 52), (50, 92), (74, 52)], f=fill, o=None)
        d.arc([22 * S, 10 * S, 78 * S, 66 * S], 150, 390, fill=ink, width=lw)
        Ln([(26, 52), (50, 92), (74, 52)]); C(50, 38, 10, f=WHITE)
    elif name == "chat":
        R(10, 16, 90, 70, 26, f=fill); Pg([(26, 66), (20, 90), (46, 70)], f=fill, o=None)
        Ln([(30, 68), (22, 88), (46, 70)])
        for x in (32, 50, 68):
            C(x, 43, 5, f=ink, w=S)
    elif name == "link":
        d.rounded_rectangle([6 * S, 34 * S, 58 * S, 66 * S], 16 * S, outline=ink, width=lw)
        d.rounded_rectangle([42 * S, 34 * S, 94 * S, 66 * S], 16 * S, outline=ink, width=lw)
        im = im.rotate(-40, resample=Image.BICUBIC)
    elif name == "check":
        C(50, 50, 38, f=fill); Ln([(32, 50), (46, 64), (70, 36)], w=9 * S)
    else:  # fallback dot
        C(50, 50, 30, f=fill)
    return im.resize((size, size), Image.LANCZOS)


def paste_icon(img, name, cx, cy, size, **kw):
    ic = icon(name, size, **kw)
    img.alpha_composite(ic, (int(cx - size / 2), int(cy - size / 2)))


# ------------------------------------------------------------------ chrome
def background(wave=True):
    img = Image.new("RGBA", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 36):
        d.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 36):
        d.line([(0, y), (W, y)], fill=GRID, width=1)
    if wave:
        pts = [(0, 0)]
        for y in range(0, 721, 8):
            pts.append((46 + 28 * math.sin(y / 720 * math.pi * 1.6 + 0.4) - (y / 720) ** 3 * 46, y))
        pts.append((0, 720))
        d.polygon(pts, fill=TEAL)
    return img


def header(img, i, n, dark_counter=True):
    d = ImageDraw.Draw(img)
    # brand lockup: mascot head + handle
    m = penguins.mascot("happy", "none")
    head = m.crop((0, 0, m.height, m.height)).resize((74, 63), Image.LANCZOS)
    img.alpha_composite(head, (70, 34))
    d.text((152, 44), "phd.route_", font=F("pb", 30), fill=NAVY)
    d.text((153, 82), "PhD ADMISSIONS GUIDE", font=F("isb", 14), fill=NAVY)
    d.line([(400, 68), (900, 68)], fill=NAVY, width=4)
    d.rounded_rectangle([912, 40, 1030, 96], 28, fill="#3B3B3B")
    d.text((971, 68), f"{i}/{n}", font=F("isb", 28), fill=WHITE, anchor="mm")


def shadow_card(img, box, r=22, fill=WHITE, blur=10, off=6, alpha=40):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([box[0], box[1] + off, box[2], box[3] + off], r, fill=(20, 33, 61, alpha))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(img).rounded_rectangle(box, r, fill=fill, outline="#DDE3EA", width=2)


# ------------------------------------------------------------------ panels
def panel(img, p, box):
    shadow_card(img, box, r=18)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    k = p.get("kind", "checklist")
    if p.get("head"):
        d.rounded_rectangle([x0, y0, x1, y0 + 64], 18, fill=GREEN)
        d.rectangle([x0, y0 + 40, x1, y0 + 64], fill=GREEN)
        d.text((x0 + 30, y0 + 32), p["head"], font=F("pb", 28), fill=WHITE, anchor="lm")
        y0 += 64
    cx0, cy0, cx1, cy1 = x0 + 30, y0 + 24, x1 - 30, y1 - 24
    if k == "stats":
        items = p["items"][:6]
        n = len(items)
        cols = 3 if n > 4 else (2 if n == 4 else n)
        rows = math.ceil(n / cols)
        cw, rh = (cx1 - cx0) / cols, (cy1 - cy0) / rows
        rad = int(min(cw, rh) * 0.42)
        for j, it in enumerate(items):
            r_, c_ = divmod(j, cols)
            inrow = min(cols, n - r_ * cols)
            cx = cx0 + (cx1 - cx0 - cw * inrow) / 2 + cw * (c_ + 0.5)
            cy = cy0 + rh * (r_ + 0.5)
            rr = rad * (1.0 if j % 3 != 1 else 0.9)
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=BUBBLES[j % len(BUBBLES)])
            fv, lv = fit(d, it["value"], "ixb", int(rr * 0.5), rr * 1.6, 1)
            fl, ll = fit(d, it["label"], "isb", int(rr * 0.24), rr * 1.6, 2, 14)
            hv = fv.size
            hl = len(ll) * fl.size * 1.15
            ty = cy - (hv + 6 + hl) / 2
            d.text((cx, ty + hv / 2), lv[0], font=fv, fill=WHITE, anchor="mm")
            for q, l in enumerate(ll):
                d.text((cx, ty + hv + 6 + fl.size * 1.15 * (q + 0.5)), l, font=fl, fill=WHITE, anchor="mm")
    elif k == "timeline" and (cy1 - cy0) > 380:
        items = p["items"][:5]
        n = len(items)
        rh = (cy1 - cy0) / n
        lx = cx0 + 46
        d.line([(lx, cy0 + rh / 2), (lx, cy1 - rh / 2)], fill=NAVY, width=5)
        for j, it in enumerate(items):
            cy = cy0 + rh * (j + 0.5)
            r = min(38, rh * 0.36)
            d.ellipse([lx - r, cy - r, lx + r, cy + r], fill=BUBBLES[j % 6], outline=WHITE, width=5)
            d.text((lx, cy), str(j + 1), font=F("ixb", int(r * 0.95)), fill=WHITE, anchor="mm")
            fw, lw_ = fit(d, it["when"], "ib", 34, 230, 1, 18)
            d.text((lx + 70, cy), lw_[0], font=fw, fill=GREEN, anchor="lm")
            ft, lt = fit(d, it["what"], "isb", 32, cx1 - (lx + 320), 2, 18)
            th = len(lt) * ft.size * 1.2
            for q, l in enumerate(lt):
                d.text((lx + 320, cy - th / 2 + ft.size * 1.2 * (q + 0.5)), l, font=ft, fill=NAVY, anchor="lm")
    elif k == "timeline":
        items = p["items"][:5]
        n = len(items)
        ly = (cy0 + cy1) / 2 - 30
        d.line([(cx0 + 40, ly), (cx1 - 40, ly)], fill=NAVY, width=5)
        step = (cx1 - cx0 - 80) / max(n - 1, 1)
        for j, it in enumerate(items):
            cx = cx0 + 40 + step * j if n > 1 else (cx0 + cx1) / 2
            d.ellipse([cx - 40, ly - 40, cx + 40, ly + 40], fill=BUBBLES[j % 6], outline=WHITE, width=6)
            d.text((cx, ly), str(j + 1), font=F("ixb", 36), fill=WHITE, anchor="mm")
            fw, lw_ = fit(d, it["when"], "ib", 34, step * 0.95 if n > 1 else 300, 1, 16)
            d.text((cx, ly - 80), lw_[0], font=fw, fill=GREEN, anchor="mm")
            ft, lt = fit(d, it["what"], "isb", 30, step * 0.98 if n > 1 else 300, 4, 15)
            for q, l in enumerate(lt):
                d.text((cx, ly + 76 + q * ft.size * 1.25), l, font=ft, fill=NAVY, anchor="mm")
    elif k == "checklist":
        items = p["items"][:5]
        n = len(items)
        rh = (cy1 - cy0) / n
        for j, t in enumerate(items):
            cy = cy0 + rh * (j + 0.5)
            paste_icon(img, "check", cx0 + 30, cy, 58, fill=MINT)
            f, ls = fit(d, t, "isb", 38, cx1 - cx0 - 80, 2, 20)
            th = len(ls) * f.size * 1.25
            for q, l in enumerate(ls):
                d.text((cx0 + 72, cy - th / 2 + f.size * 1.25 * (q + 0.5)), l, font=f, fill=NAVY, anchor="lm")
    elif k == "compare":
        mid = (cx0 + cx1) / 2
        d.line([(mid, cy0), (mid, cy1)], fill="#DDE3EA", width=3)
        for side, (a, b, col) in (("left", (cx0, mid - 20, BLUE)), ("right", (mid + 20, cx1, GREEN))):
            s = p[side]
            d.rounded_rectangle([a, cy0, b, cy0 + 60], 30, fill=col)
            fh, lh = fit(d, s["head"], "pb", 30, b - a - 30, 1, 16)
            d.text(((a + b) / 2, cy0 + 31), lh[0], font=fh, fill=WHITE, anchor="mm")
            its = s["items"][:4]
            rh = (cy1 - cy0 - 70) / max(len(its), 1)
            for j, t in enumerate(its):
                cy = cy0 + 70 + rh * (j + 0.5)
                d.ellipse([a + 2, cy - 9, a + 20, cy + 9], fill=YEL, outline=NAVY, width=2)
                f, ls = fit(d, t, "isb", 30, b - a - 34, 3, 16)
                th = len(ls) * f.size * 1.22
                for q, l in enumerate(ls):
                    d.text((a + 32, cy - th / 2 + f.size * 1.22 * (q + 0.5)), l, font=f, fill=NAVY, anchor="lm")


def cards(img, items, y0, y1):
    d = ImageDraw.Draw(img)
    items = items[:4]
    n = len(items)
    gap, x0, x1 = 14, 70, 1010
    cw = (x1 - x0 - gap * (n - 1)) / n
    has_cap = any(c.get("cap") for c in items)
    for j, c in enumerate(items):
        a = x0 + j * (cw + gap)
        shadow_card(img, [a, y0, a + cw, y1], r=16, blur=6, off=4, alpha=30)
        isz = 78 if has_cap else 92
        iy = y0 + (58 if has_cap else (y1 - y0) * 0.36)
        paste_icon(img, c.get("icon", "star"), a + cw / 2, iy, isz)
        fl, ll = fit(d, c["label"], "ib", 27, cw - 20, 2, 17)
        ly = iy + isz / 2 + 12
        for q, l in enumerate(ll):
            d.text((a + cw / 2, ly + q * fl.size * 1.15), l, font=fl, fill=NAVY, anchor="ma")
        if c.get("cap"):
            fc, lc = fit(d, c["cap"], "im", 19, cw - 24, 3, 13)
            cy = ly + len(ll) * fl.size * 1.15 + 6
            for q, l in enumerate(lc):
                d.text((a + cw / 2, cy + q * fc.size * 1.2), l, font=fc, fill="#3D4A63", anchor="ma")


def pill(img, p, y0, y1, color=MINT, ink=NAVY):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([62, y0, 1018, y1], (y1 - y0) // 2, fill=color)
    cy = (y0 + y1) / 2
    paste_icon(img, p.get("icon", "bulb"), 128, cy, 60, ink=ink)
    d.line([(178, cy - 24), (178, cy + 24)], fill=ink, width=3)
    f, ls = fit(d, p["text"], "ib", 36, 800, 2, 20)
    th = len(ls) * f.size * 1.2
    for q, l in enumerate(ls):
        d.text((200, cy - th / 2 + f.size * 1.2 * (q + 0.5)), l, font=f, fill=ink, anchor="lm")


# ------------------------------------------------------------------ slides
def topic(s, i, n):
    img = background(True)
    header(img, i, n)
    d = ImageDraw.Draw(img)
    has_icon = bool(s.get("icon"))
    tf, tl = fit(d, s["title"], "pb", 104, 720 if has_icon else 900, 2, 54)
    y = 128
    for l in tl:
        d.text((86, y), l, font=tf, fill=GREEN)
        y += int(tf.size * 1.02)
    if has_icon:
        top = 128 + (y - 128) / 2
        paste_icon(img, s["icon"], 900, top, 150)
    y += 34  # room for descenders (g, y, p) before the subtitle
    sf, sl = fit(d, s.get("sub", ""), "im", 36, 900, 2, 24)
    for l in sl:
        d.text((88, y), l, font=sf, fill=NAVY)
        y += int(sf.size * 1.2)
    y += 26
    has_cards = bool(s.get("cards"))
    card_h = 190 if any(c.get("cap") for c in s.get("cards", [])) else 165
    bottom = 1290 - (110 + 30) - ((card_h + 30) if has_cards else 0)
    panel(img, s["panel"], [56, y, 1024, bottom])
    if has_cards:
        cards(img, s["cards"], bottom + 30, bottom + 30 + card_h)
    if s.get("pill"):
        pill(img, s["pill"], 1180, 1290)
    return img


def desk_scene(img, books, badge, y0):
    """Mascot at a desk with laptop, flask and a labelled book stack."""
    d = ImageDraw.Draw(img)
    d.ellipse([20, y0 + 20, 1060, y0 + 560], fill=LBLUE)
    # mascot
    m = penguins.mascot("happy", "none")
    mw = 470
    m = m.resize((mw, int(m.height * mw / m.width)), Image.LANCZOS)
    img.alpha_composite(m, (300, y0 + 40))
    desk_y = y0 + 450
    # laptop (back facing viewer)
    d.polygon([(200, desk_y - 10), (470, desk_y - 10), (440, desk_y - 170), (230, desk_y - 170)], fill="#C9D3DF", outline=NAVY)
    d.line([(200, desk_y - 10), (470, desk_y - 10), (440, desk_y - 170), (230, desk_y - 170), (200, desk_y - 10)], fill=NAVY, width=6)
    paste_icon(img, "cap", 335, desk_y - 92, 80)
    # desk
    d.rounded_rectangle([60, desk_y - 12, 1020, desk_y + 14], 12, fill="#D6DCE4", outline=NAVY, width=5)
    # flask
    paste_icon(img, "flask", 130, desk_y - 64, 120, fill="#4CC9F0")
    # book stack
    cols = ["#7FD3F7", "#FFD21F", "#C7A6F2", "#7FD3F7", "#9BE38F", "#FFB4A2"]
    bx0, bx1, bh = 680, 1010, 58
    for j, b in enumerate(books[:6][::-1]):
        top = desk_y - 12 - (j + 1) * bh
        off = (j % 2) * 10 - 5
        d.rounded_rectangle([bx0 + off, top, bx1 + off, top + bh - 4], 8, fill=cols[j % 6], outline=NAVY, width=4)
        d.line([(bx1 + off - 24, top + 4), (bx1 + off - 24, top + bh - 8)], fill=NAVY, width=3)
        f, ls = fit(d, b, "pb", 34, bx1 - bx0 - 60, 1, 16)
        d.text(((bx0 + bx1) / 2 + off - 10, top + bh / 2), ls[0], font=f, fill=NAVY, anchor="mm")
    # flying doodles: little paper planes + sparks
    for (x, y, sz, r) in [(90, y0 + 70, 70, -15), (200, y0 + 10, 56, 10), (60, y0 + 190, 50, 25)]:
        ic = icon("plane", sz, fill="#9BE38F").rotate(r, expand=True, resample=Image.BICUBIC)
        img.alpha_composite(ic, (x, y))
    for a in (200, 230, 260):
        r = math.radians(a)
        d.line([(300 + 40 * math.cos(r), y0 + 120 + 40 * math.sin(r)),
                (300 + 70 * math.cos(r), y0 + 120 + 70 * math.sin(r))], fill=YEL, width=7)


def cover(s, i, n):
    img = background(False)
    header(img, i, n)
    d = ImageDraw.Draw(img)
    y = 150
    lines = s["lines"]
    band = s.get("band", 1)
    hl = s.get("hl", "")
    for j, line in enumerate(lines):
        big = j == 0
        size = 190 if big else 120
        f = F("arch", size)
        # condensed look: render wide, squeeze horizontally
        tw = d.textlength(line, font=f)
        sq = 0.82
        maxw = 940
        if tw * sq > maxw:
            sq = maxw / tw
        tmp = Image.new("RGBA", (int(tw) + 20, int(size * 1.35)), (0, 0, 0, 0))
        td = ImageDraw.Draw(tmp)
        col = WHITE if j == band else NAVY
        td.text((10, 0), line, font=f, fill=col)
        bb = tmp.getbbox()
        tmp = tmp.crop((0, bb[1], tmp.width, bb[3]))
        tmp = tmp.resize((max(1, int(tmp.width * sq)), tmp.height), Image.LANCZOS)
        x = (W - tmp.width) // 2
        if j == band:
            d.rounded_rectangle([x - 28, y - 18, x + tmp.width + 28, y + tmp.height + 18], 26, fill=BLUE)
        if hl and hl in line and j != band:
            pre = line[:line.index(hl)]
            px = d.textlength(pre, font=f) * sq
            hw = d.textlength(hl, font=f) * sq
            d.rounded_rectangle([x + px - 6, y - 6, x + px + hw + 18, y + tmp.height + 10], 14, fill=YEL)
        img.alpha_composite(tmp, (x, y))
        y += tmp.height + (48 if j == band or j + 1 == band else 30)
    if s.get("sub"):
        f, ls = fit(d, s["sub"], "isb", 34, 880, 2, 22)
        for l in ls:
            d.text((W // 2, y + 4), l, font=f, fill=NAVY, anchor="ma")
            y += int(f.size * 1.25)
    desk_scene(img, s.get("books", ["Funding", "SOP", "LORs", "Visa", "Deadlines"]), s.get("badge"), min(max(y + 20, 640), 800))
    return img


def cta(s, i, n):
    img = background(False)
    header(img, i, n)
    d = ImageDraw.Draw(img)
    # teal blob behind mascot
    d.ellipse([560, 560, 1240, 1180], fill=TEAL)
    y = 150
    fp = F("pb", 76)
    d.text((70, y), s.get("pre", "Use These"), font=fp, fill=NAVY)
    y += 100
    hl = s.get("hl", "5 Steps")
    fh = F("pb", 92)
    hw = d.textlength(hl, font=fh)
    d.rounded_rectangle([56, y - 4, 56 + hw + 32, y + 112], 26, fill=YEL)
    d.text((72, y), hl, font=fh, fill=NAVY)
    post = s.get("post", "")
    first, *rest = post.split("\n") if post else [""]
    d.text((56 + hw + 52, y + 26), first, font=F("pb", 62), fill=NAVY)
    y += 128
    for l in rest:
        f, ls = fit(d, l, "pb", 72, 940, 1, 40)
        d.text((70, y), ls[0], font=f, fill=GREEN)
        y += int(f.size * 1.2)
    y += 30
    rows = s.get("rows", [])[:5]
    for r in rows:
        paste_icon(img, r.get("icon", "check"), 118, y + 40, 84, ink=GREEN, fill=MINT)
        f, ls = fit(d, r["text"], "pb", 44, 420, 2, 26)
        th = len(ls) * f.size * 1.1
        for q, l in enumerate(ls):
            d.text((180, y + 40 - th / 2 + f.size * 1.1 * (q + 0.5)), l, font=f, fill=NAVY, anchor="lm")
        y += 104
    m = penguins.mascot("happy", "check")
    mw = 470
    m = m.resize((mw, int(m.height * mw / m.width)), Image.LANCZOS)
    img.alpha_composite(m, (590, 1120 - m.height))
    # bottom navy pill
    y0, y1 = 1150, 1290
    d.rounded_rectangle([40, y0, 1040, y1], 70, fill=NAVY)
    paste_icon(img, "chat", 130, (y0 + y1) / 2, 92, ink=NAVY)
    f1, l1 = fit(d, s.get("button", "SAVE this post"), "ixb", 52, 780, 1, 28)
    f2, l2 = fit(d, s.get("button2", "& follow @phd.route_ for weekly guides"), "isb", 32, 780, 1, 20)
    d.text((200, y0 + 28), l1[0], font=f1, fill=YEL)
    d.text((200, y0 + 32 + f1.size + 6), l2[0], font=f2, fill=WHITE)
    return img


def render(slides, out):
    os.makedirs(out, exist_ok=True)
    n = len(slides)
    paths = []
    for i, s in enumerate(slides, 1):
        fn = {"cover": cover, "topic": topic, "cta": cta}[s["type"]]
        p = os.path.join(out, f"slide{i:02d}.png")
        fn(s, i, n).convert("RGB").save(p, quality=95)
        paths.append(p)
    return paths


if __name__ == "__main__":
    slides = json.load(open(sys.argv[1]))
    for p in render(slides, sys.argv[2]):
        print(p)
