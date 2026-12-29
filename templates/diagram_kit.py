"""Shared drawing kit for the "everyday chemistry" diagram reels (look of reel_diagram_soap.py): two-colour title, one panel, numbered tags."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from reel_story import *  # noqa
X0, Y0, X1, Y1 = 50, 390, 1030, 1470
BLUE, AMBER, GREEN, VIOLET, RED = (20, 100, 205), (196, 116, 12), (15, 130, 100), (120, 70, 200), (200, 50, 50)


def grad(w, h, c0, c1):
    g = np.linspace(0, 1, h)[:, None, None]
    return Image.fromarray(((np.array(c0) * (1 - g) + np.array(c1) * g) * np.ones((1, w, 1))).astype("uint8")).convert("RGBA")


def panel(title_a, title_b, c0, c1, ca=BLUE, cb=AMBER):
    im = grad(W, H, (226, 241, 255), (190, 220, 246)); p = grad(X1 - X0, Y1 - Y0, c0, c1)
    m = Image.new("L", p.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, p.width - 1, p.height - 1], 46, fill=255)
    im.paste(p, (X0, Y0), m); d = ImageDraw.Draw(im); d.rounded_rectangle([X0, Y0, X1, Y1], 46, outline=NAVY, width=7)
    s = 118
    while d.textlength(title_a + title_b, font=A(s)) > W - 110: s -= 4
    f = A(s); wa = d.textlength(title_a, font=f); x = (W - d.textlength(title_a + title_b, font=f)) / 2
    d.text((x, 170), title_a, font=f, fill=ca); d.text((x + wa, 170), title_b, font=f, fill=cb)
    return im


def tag(img, n, text, x, y, col):
    d = ImageDraw.Draw(img); f = F(36, "ExtraBold"); w = d.textlength(text, font=f)
    if x is None: x = (W - w - 76) / 2
    d.rounded_rectangle([x, y, x + w + 92, y + 68], 20, fill=(255, 255, 255), outline=col, width=5)
    d.ellipse([x - 16, y + 6, x + 40, y + 62], fill=col); d.text((x + 12, y + 34), str(n), font=f, fill="white", anchor="mm")
    d.text((x + 60, y + 34), text, font=f, fill=NAVY, anchor="lm")


_S = {}


def ball(img, x, y, r, col, letter=None):
    k = (int(r), tuple(int(c) // 6 * 6 for c in col))
    if k[0] < 2: return
    if k not in _S: _S[k] = R.sphere_sprite(k[1], k[0])
    s = _S[k]; img.alpha_composite(s, (max(0, int(x - s.width / 2)), max(0, int(y - s.height / 2))))
    if letter: ImageDraw.Draw(img).text((x, y), letter, font=F(int(r * .95), "ExtraBold"), fill="white", anchor="mm", stroke_width=2, stroke_fill=NAVY)


def mix(a, b, k):
    k = max(0, min(1, k)); return tuple(int(p + (q - p) * k) for p, q in zip(a, b))


def ask(img, title, a, b, art_a, art_b, t):
    """Closing question that explains itself: a full question on top, two drawn choices, "comment 1 or 2" below."""
    d = ImageDraw.Draw(img); d.rounded_rectangle([X0, Y0, X1, Y1], 46, fill=(255, 250, 236), outline=NAVY, width=7)
    for k, s in enumerate(title): d.text((W / 2, 435 + k * 78), s, font=F(60, "ExtraBold"), fill=NAVY, anchor="ma")
    for k, (x0, name, art, c) in enumerate(((90, a, art_a, BLUE), (560, b, art_b, RED))):
        q = ease((t - .15 - .25 * k) / .3); y0 = int(640 + 40 * (1 - q)); y1 = y0 + 600; cx = x0 + 215
        if q <= 0: continue
        d.rounded_rectangle([x0, y0, x0 + 430, y1], 36, fill="white", outline=c, width=9); art(img, cx, y0 + 270, t); d = ImageDraw.Draw(img)
        d.ellipse([x0 - 18, y0 - 28, x0 + 82, y0 + 72], fill=c, outline="white", width=6); d.text((x0 + 32, y0 + 22), str(k + 1), font=F(58, "ExtraBold"), fill="white", anchor="mm")
        d.text((cx, y1 - 66), name, font=F(58, "ExtraBold"), fill=NAVY, anchor="mm")
    if t > .9: d.rounded_rectangle([250, 1300, 830, 1410], 50, fill=NAVY); d.text((W / 2, 1355), "Comment 1 or 2", font=F(58, "ExtraBold"), fill="white", anchor="mm")
