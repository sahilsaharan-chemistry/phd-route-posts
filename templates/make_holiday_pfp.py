import math, sys
from PIL import Image, ImageDraw, ImageFilter
src, out = sys.argv[1], sys.argv[2]
S = 2
base = Image.open(src).convert("RGBA").resize((2160, 2160), Image.LANCZOS)
W = base.width
cx = cy = W / 2
COLS = [(230, 45, 60), (35, 165, 85), (250, 195, 35), (45, 125, 240), (245, 125, 35)]
glow = Image.new("RGBA", base.size, (0, 0, 0, 0))
top = Image.new("RGBA", base.size, (0, 0, 0, 0))
g, d = ImageDraw.Draw(glow), ImageDraw.Draw(top)

def strand(pts, every, size, start=0):
    d.line(pts, fill=(30, 70, 45, 255), width=int(5 * S), joint="curve")
    bulbs = []
    for k in range(start, len(pts) - 1, every):
        (x0, y0), (x1, y1) = pts[k], pts[k + 1]
        ang = math.atan2(y1 - y0, x1 - x0)
        bulbs.append((x0, y0, ang + math.pi / 2))
    for i, (x, y, a) in enumerate(bulbs):
        c = COLS[i % len(COLS)]
        r = size * S
        nx, ny = math.cos(a), math.sin(a)
        bx, by = x + nx * r * 1.9, y + ny * r * 1.9
        g.ellipse([bx - r * 3.2, by - r * 3.2, bx + r * 3.2, by + r * 3.2], fill=c + (150,))
        # cap
        d.line([(x, y), (x + nx * r * 0.9, y + ny * r * 0.9)], fill=(95, 105, 95, 255), width=int(r * 0.9))
        # bulb (ellipse along the hanging direction)
        pts_b = []
        for t in range(24):
            u = 2 * math.pi * t / 24
            px, py = math.cos(u) * r * 1.15, math.sin(u) * r * 0.78
            pts_b.append((bx + px * nx - py * ny, by + px * ny + py * nx))
        d.polygon(pts_b, fill=c + (255,), outline=(25, 35, 60, 255))
        d.ellipse([bx - r * 0.35 - nx * r * 0.2, by - r * 0.35 - ny * r * 0.2, bx + r * 0.05, by + r * 0.05], fill=(255, 255, 255, 190))

# 1) lights around the ring (just outside the teal ring), bulbs pointing outward
R = 492 * S
ring = [(cx + (R + 6 * S * math.sin(i * 0.9)) * math.cos(2 * math.pi * i / 240 - math.pi / 2),
         cy + (R + 6 * S * math.sin(i * 0.9)) * math.sin(2 * math.pi * i / 240 - math.pi / 2)) for i in range(241)]
strand(ring, 10, 15)
# 2) a strand draped across the penguin's chest, under the face, above the book
drape = [(560 + 160 * S * 0 + x, 0) for x in []]
xs = [300 * S + i * (480 * S) / 60 for i in range(61)]
drape = [(x, 708 * S + 55 * S * math.sin(math.pi * (x - 300 * S) / (480 * S))) for x in xs]
d2 = drape
strand(d2, 8, 13, start=4)

out_img = Image.alpha_composite(base, glow.filter(ImageFilter.GaussianBlur(22)))
out_img = Image.alpha_composite(out_img, top)
out_img = out_img.resize((1080, 1080), Image.LANCZOS).convert("RGB")
out_img.save(out, quality=95)
# circle-cropped preview like Instagram, small
m = Image.new("L", (1080, 1080), 0); ImageDraw.Draw(m).ellipse([0, 0, 1079, 1079], fill=255)
pv = Image.new("RGB", (1080, 1080), "white"); pv.paste(out_img, (0, 0), m)
pv.resize((320, 320), Image.LANCZOS).save(out.replace(".png", "_preview_small.png"))
