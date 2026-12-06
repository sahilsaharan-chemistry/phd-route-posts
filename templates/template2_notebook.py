"""TEMPLATE 2 — "Handwritten notebook notes" for @phd.route_.

Look: ruled blue-lavender notebook paper, red double margin line, spiral punch holes on the left,
red handwritten headings with arrows and underlines, navy handwritten body text, red boxed equations,
red check-boxes, simple hand-drawn diagrams, @phd.route_ tag top-right. Slight slant and per-word
wobble so the text reads as handwriting.

Fonts: Comic Relief (handwriting stand-in) with per-character fallback to DejaVu Sans Oblique for
symbols such as -> subscripts and superscripts. If a real handwriting .ttf (e.g. Kalam, Caveat) is
available, set HAND / HAND_BOLD to it.

Usage:  python3 template2_notebook.py slides.json outdir prefix
slides.json = list of slides; each slide = {"blocks": [...]} with blocks:
  {"cover": "Big title", "sub": "subtitle"}        red framed title for slide 1
  {"title": "1. Section title"}                     red boxed section title
  {"h": "Heading"}                                  red arrow + underlined heading
  {"p": "Paragraph text"}                           navy text (prefix "* " for a bullet)
  {"bullets": ["...", "..."]}
  {"num": ["...", "..."]}                           circled numbers
  {"checks": ["...", "..."]}                        red ticked boxes
  {"eq": "A = e l c", "note": "where ..."}          red rounded box, optional note lines to its right
  {"two": [[blocks...], [blocks...]]}               two columns with a dashed divider
  {"spectrum": {"x": "Wavelength (nm)", "y": "Absorbance", "peaks": [[0.3, 0.9, "lambda max"], ...], "inverted": false}}
  {"gap": 20}
"""
import json, math, random, sys
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

W, H = 1080, 1350
PAPER, RULE, MARGIN = "#EEF1FB", "#C7D2F0", "#E46A6A"
RED, NAVY, HOLE = "#D62828", "#1F2A7A", "#1A1A1A"
HAND = "/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Regular.ttf"
HAND_BOLD = "/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf"
FALLBACK = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"
FALLBACK_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf"
LEFT, RIGHT = 120, W - 60
LINE = 44  # ruled line spacing
SLANT = 0.18
_cmap = set(TTFont(HAND).getBestCmap().keys())
_fonts = {}
rnd = random.Random(7)


def F(size, bold=False, fb=False):
    key = (size, bold, fb)
    if key not in _fonts:
        path = (FALLBACK_BOLD if bold else FALLBACK) if fb else (HAND_BOLD if bold else HAND)
        _fonts[key] = ImageFont.truetype(path, size)
    return _fonts[key]


def word_width(w, size, bold):
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    return sum(d.textlength(c, font=F(size, bold, ord(c) not in _cmap)) for c in w)


def draw_word(img, x, y, w, size, color, bold=False):
    """Render a word with slant + tiny rotation/baseline jitter. Returns advance width."""
    ww = int(word_width(w, size, bold)) + 20
    hh = int(size * 1.6)
    layer = Image.new("RGBA", (ww + 20, hh), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx = 10
    for c in w:
        fb = ord(c) not in _cmap
        f = F(size, bold, fb)
        d.text((cx, int(size * 0.25) + (int(size * 0.08) if fb else 0)), c, font=f, fill=color)
        cx += d.textlength(c, font=f)
    layer = layer.transform(layer.size, Image.AFFINE, (1, SLANT, -SLANT * hh * 0.5, 0, 1, 0), Image.BICUBIC)
    layer = layer.rotate(rnd.uniform(-1.3, 1.3), resample=Image.BICUBIC, expand=False)
    img.paste(layer, (int(x - 10), int(y - size * 0.25 + rnd.uniform(-1.5, 1.5))), layer)
    return ww - 20


def wrap(text, size, maxw, bold=False):
    space = word_width(" ", size, bold) * 1.15
    lines, cur, cw = [], [], 0
    for w in text.split():
        ww = word_width(w, size, bold)
        if cur and cw + space + ww > maxw:
            lines.append(cur); cur, cw = [], 0
        cur.append(w); cw += (space if len(cur) > 1 else 0) + ww
    if cur:
        lines.append(cur)
    return lines, space


def write(img, x, y, text, size, color, maxw, bold=False, lh=None):
    lh = lh or LINE
    lines, space = wrap(text, size, maxw, bold)
    for ln in lines:
        xx = x
        for w in ln:
            xx += draw_word(img, xx, y, w, size, color, bold) + space
        y += lh
    return y


def wobble_line(d, pts, color, width=4):
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 25))
        for k in range(n):
            t = k / n
            out.append((x0 + (x1 - x0) * t + rnd.uniform(-0.8, 0.8), y0 + (y1 - y0) * t + rnd.uniform(-0.8, 0.8)))
    out.append(pts[-1])
    d.line(out, fill=color, width=width, joint="curve")


def arrow_mark(d, x, y, color=RED):
    wobble_line(d, [(x, y), (x + 34, y)], color, 4)
    wobble_line(d, [(x, y - 6), (x + 30, y - 6)], color, 3)
    d.polygon([(x + 44, y - 3), (x + 28, y - 15), (x + 28, y + 9)], fill=color)


def wobble_rect(d, x0, y0, x1, y1, color, width=3, double=False):
    wobble_line(d, [(x0 + 10, y0), (x1 - 10, y0), (x1, y0 + 10), (x1, y1 - 10), (x1 - 10, y1), (x0 + 10, y1), (x0, y1 - 10), (x0, y0 + 10), (x0 + 10, y0)], color, width)
    if double:
        wobble_line(d, [(x0 + 16, y0 + 6), (x1 - 16, y0 + 6), (x1 - 6, y0 + 16), (x1 - 6, y1 - 16), (x1 - 16, y1 - 6), (x0 + 16, y1 - 6), (x0 + 6, y1 - 16), (x0 + 6, y0 + 16), (x0 + 16, y0 + 6)], color, 2)


def paper():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    for y in range(140, H, LINE):
        d.line([(0, y), (W, y)], fill=RULE, width=2)
    d.line([(96, 0), (96, H)], fill=MARGIN, width=3)
    d.line([(103, 0), (103, H)], fill=MARGIN, width=1)
    for y in range(70, H, 98):
        d.ellipse([-22, y - 14, 22, y + 14], fill="#FFFFFF", outline="#9AA3BF", width=2)
        d.arc([-6, y - 20, 30, y + 20], 250, 110, fill=HOLE, width=5)
    # brand tag top-right: tiny atom + handle
    ax, ay = W - 300, 62
    for ang in (0, 60, 120):
        e = Image.new("RGBA", (90, 90), (0, 0, 0, 0))
        ImageDraw.Draw(e).ellipse([5, 30, 85, 60], outline=RED if ang else NAVY, width=3)
        e = e.rotate(ang, resample=Image.BICUBIC)
        img.paste(e, (ax - 45, ay - 45), e)
    d.ellipse([ax - 7, ay - 7, ax + 7, ay + 7], fill=RED)
    write(img, ax + 50, ay - 26, "@phd.route_", 34, NAVY, 300, bold=True)
    return img


def spectrum(img, x, y, wdt, hgt, spec):
    d = ImageDraw.Draw(img)
    wobble_line(d, [(x, y + hgt), (x + wdt, y + hgt)], NAVY, 3)
    wobble_line(d, [(x, y + hgt), (x, y)], NAVY, 3)
    d.polygon([(x + wdt + 12, y + hgt), (x + wdt - 4, y + hgt - 8), (x + wdt - 4, y + hgt + 8)], fill=NAVY)
    d.polygon([(x, y - 12), (x - 8, y + 4), (x + 8, y + 4)], fill=NAVY)
    inv = spec.get("inverted", False)
    pts = []
    for k in range(0, 201):
        t = k / 200
        v = 0.06
        for (c, hgt_, _lbl) in spec["peaks"]:
            v += hgt_ * math.exp(-((t - c) / 0.05) ** 2)
        v = min(v, 0.98)
        yy = y + hgt - v * hgt if not inv else y + v * hgt * 0.9 + hgt * 0.05
        pts.append((x + 8 + t * (wdt - 20), yy))
    d.line(pts, fill="#2742C9", width=4, joint="curve")
    for (c, hgt_, lbl) in spec["peaks"]:
        if not lbl:
            continue
        px = x + 8 + c * (wdt - 20)
        py = (y + hgt - min(hgt_ + 0.06, 0.98) * hgt) if not inv else (y + min(hgt_ + 0.06, 0.98) * hgt * 0.9 + hgt * 0.05)
        ly = py - 50 if not inv else py + 20
        d.line([(px, py - 8 if not inv else py + 8), (px, ly + (30 if not inv else 0))], fill=RED, width=3)
        write(img, px - word_width(lbl, 26, False) / 2, ly - 6 if not inv else ly + 4, lbl, 26, RED, 300)
    write(img, x + wdt / 2 - word_width(spec["x"], 28, False) / 2, y + hgt + 14, spec["x"], 28, NAVY, wdt)
    lab = Image.new("RGBA", (int(word_width(spec["y"], 28, False)) + 40, 60), (0, 0, 0, 0))
    write(lab, 10, 8, spec["y"], 28, NAVY, 600)
    lab = lab.rotate(90, expand=True)
    img.paste(lab, (int(x - 58), int(y + hgt / 2 - lab.height / 2)), lab)


def render_blocks(img, blocks, x, y, maxw):
    d = ImageDraw.Draw(img)
    for b in blocks:
        if "cover" in b:
            size = 84
            tw = word_width(b["cover"], size, True)
            bx0, bx1 = (LEFT + RIGHT) / 2 - tw / 2 - 50, (LEFT + RIGHT) / 2 + tw / 2 + 50
            wobble_rect(d, bx0, y, bx1, y + 150, RED, 4, double=True)
            for s in (-1, 1):  # banner ribbon tails
                ex = bx0 if s < 0 else bx1
                wobble_line(d, [(ex, y + 40), (ex + 30 * s, y + 75), (ex, y + 110)], RED, 3)
            write(img, (LEFT + RIGHT) / 2 - tw / 2, y + 30, b["cover"], size, RED, 2000, bold=True)
            y += 190
            if b.get("sub"):
                sw = word_width(b["sub"], 44, False)
                sx = (LEFT + RIGHT) / 2 - sw / 2
                write(img, sx, y, b["sub"], 44, RED, 2000)
                wobble_line(d, [(sx - 10, y + 54), (sx + sw + 10, y + 54)], RED, 3)
                y += 90
        elif "title" in b:
            size = 52
            tw = word_width(b["title"], size, True)
            wobble_rect(d, x, y, x + tw + 50, y + 82, RED, 3, double=True)
            write(img, x + 25, y + 14, b["title"], size, RED, 2000, bold=True)
            y += 112
        elif "h" in b:
            arrow_mark(d, x, y + 24)
            hw = word_width(b["h"], 40, False)
            write(img, x + 56, y, b["h"] + " :", 40, RED, maxw)
            wobble_line(d, [(x + 56, y + 48), (x + 56 + hw, y + 48)], RED, 3)
            y += 62
        elif "p" in b:
            t = b["p"]
            if t.startswith("* "):
                d.ellipse([x + 16, y + 18, x + 26, y + 28], fill=NAVY)
                y = write(img, x + 44, y, t[2:], 32, NAVY, maxw - 44)
            else:
                y = write(img, x + 10, y, t, 32, NAVY, maxw - 10)
            y += 6
        elif "bullets" in b:
            for t in b["bullets"]:
                y = render_blocks(img, [{"p": "* " + t}], x, y, maxw)
        elif "num" in b:
            for k, t in enumerate(b["num"], 1):
                d.ellipse([x + 8, y + 4, x + 40, y + 36], outline=RED, width=3)
                write(img, x + 17, y + 2, str(k), 26, RED, 40)
                y = write(img, x + 54, y, t, 32, NAVY, maxw - 54) + 6
        elif "checks" in b:
            for t in b["checks"]:
                wobble_rect(d, x + 8, y + 6, x + 38, y + 36, RED, 3)
                wobble_line(d, [(x + 14, y + 20), (x + 23, y + 31), (x + 44, y - 2)], RED, 4)
                y = write(img, x + 56, y, t, 32, NAVY, maxw - 56) + 6
        elif "eq" in b:
            ew = word_width(b["eq"], 42, False)
            ex = x + 40
            wobble_rect(d, ex, y, ex + ew + 50, y + 76, RED, 3)
            write(img, ex + 25, y + 14, b["eq"], 42, NAVY, 2000)
            if b.get("note"):
                ny = y - 6
                nx = ex + ew + 90
                wobble_line(d, [(nx - 14, ny + 4), (nx - 22, ny + 20), (nx - 22, ny + 66), (nx - 14, ny + 82)], NAVY, 3)
                for ln in b["note"].split("\n"):
                    ny = write(img, nx, ny, ln, 26, NAVY, RIGHT - nx, lh=32)
                y = max(y + 96, ny + 10)
            else:
                y += 100
        elif "two" in b:
            cw = (maxw - 40) / 2
            y1 = render_blocks(img, b["two"][0], x, y, cw)
            y2 = render_blocks(img, b["two"][1], x + cw + 40, y, cw)
            yy = y
            while yy < max(y1, y2) - 10:
                d.line([(x + cw + 20, yy), (x + cw + 20, yy + 12)], fill=NAVY, width=2)
                yy += 22
            y = max(y1, y2)
        elif "spectrum" in b:
            spectrum(img, x + 70, y + 20, maxw - 110, 260, b["spectrum"])
            y += 360
        elif "gap" in b:
            y += b["gap"]
    return y


def draw_slide(slide):
    img = paper()
    y = render_blocks(img, slide["blocks"], LEFT, slide.get("top", 170), RIGHT - LEFT)
    assert y < H - 40, f"slide overflows: {y}"
    return img


if __name__ == "__main__":
    slides = json.load(open(sys.argv[1]))
    outdir, prefix = sys.argv[2], sys.argv[3]
    for i, s in enumerate(slides, 1):
        rnd.seed(i * 11)
        draw_slide(s).save(f"{outdir}/{prefix}_slide{i}.jpg", quality=93)
    print("ok", len(slides))
