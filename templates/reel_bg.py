"""Background styles for reels (1080x1920). Select with env REEL_BG or bg(name)."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920


def _grad(top, bot):
    yy = np.linspace(0, 1, H)[:, None, None]
    g = np.array(top)[None, None, :] * (1 - yy) + np.array(bot)[None, None, :] * yy
    return Image.fromarray(np.repeat(g, W, axis=1).astype(np.uint8), "RGB").convert("RGBA")


def grid():
    img = Image.new("RGBA", (W, H), (251, 248, 241, 255))
    d = ImageDraw.Draw(img)
    for x in range(0, W, 54):
        d.line([(x, 0), (x, H)], fill=(236, 230, 216), width=2)
    for y in range(0, H, 54):
        d.line([(0, y), (W, y)], fill=(236, 230, 216), width=2)
    return img


def pastel():
    """White base with large soft mint, lavender and peach blobs."""
    img = Image.new("RGB", (W, H), (252, 252, 255))
    d = ImageDraw.Draw(img)
    for (cx, cy, r, col) in [(120, 260, 420, (196, 240, 228)), (1000, 700, 460, (226, 218, 252)),
                             (160, 1300, 480, (255, 230, 214)), (950, 1750, 420, (196, 240, 228))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    return img.filter(ImageFilter.GaussianBlur(160)).convert("RGBA")


def sky():
    """Pale blue-to-white gradient with a faint hexagon (chemistry) pattern."""
    img = _grad((222, 238, 252), (250, 252, 255))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    r = 60
    hw = r * math.sqrt(3)
    for row in range(-1, int(H / (1.5 * r)) + 2):
        for col in range(-1, int(W / hw) + 2):
            cx = col * hw + (row % 2) * hw / 2
            cy = row * 1.5 * r
            pts = [(cx + r * math.cos(math.radians(60 * k + 30)), cy + r * math.sin(math.radians(60 * k + 30))) for k in range(7)]
            d.line(pts, fill=(120, 160, 210, 38), width=3)
    img.alpha_composite(lay)
    return img


def mint():
    """Soft mint-to-cream vertical gradient with a gentle glow behind the centre."""
    img = _grad((214, 244, 236), (253, 250, 243)).convert("RGB")
    glow = img.copy()
    ImageDraw.Draw(glow).ellipse([90, 520, 990, 1420], fill=(250, 254, 252))
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    return glow.convert("RGBA")


STYLES = {"grid": grid, "pastel": pastel, "sky": sky, "mint": mint}


def bg(name=None):
    name = name or os.environ.get("REEL_BG", "sky")
    return STYLES.get(name, grid)()
