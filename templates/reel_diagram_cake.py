"""Everyday chemistry diagram: how baking powder makes a cake rise. Sources: NC State University (baking soda vs powder), McGill OSS.
Usage: reel_diagram_cake.py out.mp4 | --preview out.mp4 0.3 0.9"""
from diagram_kit import *  # noqa
import random
STEPS = ["A cake rises because it fills up with gas. That gas comes from a spoon of white powder.",
         "Baking powder is baking soda plus dry acids. While it stays dry, they don't react.",
         "Add wet batter, and the first acid reacts with the soda. That makes bubbles of carbon dioxide.",
         "In the hot oven, a second acid starts to react. More gas, so the cake rises again.",
         "Then the batter sets around the bubbles, so the cake stays fluffy.",
         "Pancakes rise the same way! So, which one would you rather eat: cake, or pancakes? Comment one or two, and follow P H D route!"]
WARM = panel("WHY CAKE ", "RISES", (255, 206, 128), (226, 122, 62), (150, 70, 20), (214, 60, 50))
COOL = panel("WHY CAKE ", "RISES", (206, 232, 255), (128, 176, 226), (150, 70, 20), (214, 60, 50))
SODA, AC1, AC2 = (60, 130, 235), (244, 150, 30), (222, 60, 70)
TX0, TX1, TB, TT = 200, 880, 1330, 940
rng = random.Random(5)
BUB = [(rng.uniform(.06, .94), rng.uniform(.10, .92), rng.uniform(.6, 1.25), rng.uniform(0, .5)) for _ in range(34)]


def cake(img, rise, bub, tg, baked=0.0, wob=1.0):
    """rise 0..1 = height of the batter, bub 0..1 = bubble size/number, baked 0..1 = colour"""
    s = 2; w, h = X1 - X0, Y1 - Y0; lay = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(lay); ox, oy = X0, Y0
    top = 1160 - 400 * rise; dome = 20 + 100 * rise; col = mix((255, 236, 176), (238, 186, 104), baked); crust = mix((244, 214, 140), (160, 92, 36), baked)
    def xl(y): return TX0 + 14 + (TB - y) * -.06, TX1 - 14 + (TB - y) * .06
    pts = []
    for k in range(41):
        a = k / 40; xa, xb = xl(top); pts.append((xa + (xb - xa) * a - ox, top - dome * math.sin(math.pi * a) + 4 * wob * math.sin(tg * 3 + k * .5) - oy))
    xa, xb = xl(TB); body = pts + [(xb - ox, TB - oy), (xa - ox, TB - oy)]
    d.polygon(body, fill=col); d.line(pts, fill=crust, width=int(12 + 22 * baked), joint="curve")
    for x, y, r, dl in BUB:
        q = ease((bub - dl) / .5)
        if q <= 0: continue
        yy = TB - 30 - (TB - 30 - top + dome * math.sin(math.pi * x) * .8) * y * .92 + 5 * wob * math.sin(tg * 2 + x * 9); xa, xb = xl(yy); xx = xa + 30 + (xb - xa - 60) * x; rr = 24 * r * q * (.7 + .5 * rise)
        d.ellipse([xx - rr - ox, yy - rr - oy, xx + rr - ox, yy + rr - oy], fill=(255, 250, 232) if baked < .5 else (252, 226, 168), outline=mix((226, 180, 90), (180, 116, 50), baked), width=4)
    tin = [(TX0 - 30 - ox, TT + 40 - oy), (TX0 - 6 - ox, TT + 40 - oy), (TX0 + 14 - ox, TB - oy), (TX1 - 14 - ox, TB - oy), (TX1 + 6 - ox, TT + 40 - oy), (TX1 + 30 - ox, TT + 40 - oy), (TX1 + 6 - ox, TB + 26 - oy), (TX0 - 6 - ox, TB + 26 - oy)]
    d.polygon(tin, fill=(150, 162, 182), outline=NAVY, width=5); img.alpha_composite(lay, (X0, Y0))


def heat(img, tg):
    d = ImageDraw.Draw(img)
    for k in range(7):
        x = 150 + k * 130; d.line([(x + 14 * math.sin(tg * 4 + j * .7 + k), 1455 - j * 8) for j in range(10)], fill=(255, 92, 40), width=10, joint="curve")


def slice_(img, x, y, t):
    d = ImageDraw.Draw(img); d.ellipse([x - 170, y + 90, x + 170, y + 150], fill=(206, 216, 232), outline=NAVY, width=5)
    d.polygon([(x - 130, y - 40), (x + 130, y - 90), (x + 130, y + 110), (x - 130, y + 110)], fill=(238, 186, 104), outline=NAVY, width=5); d.polygon([(x - 130, y - 40), (x + 40, y - 130), (x + 130, y - 90)], fill=(160, 92, 36), outline=NAVY, width=5); d.rectangle([x - 127, y + 22, x + 127, y + 44], fill=(255, 246, 226))
    for a, b, r in ((-80, 72, 12), (-20, 80, 9), (50, 66, 14), (95, 0, 11), (20, -20, 13), (-60, -8, 9), (90, 86, 8)): d.ellipse([x + a - r, y + b - r, x + a + r, y + b + r], fill=(252, 226, 168), outline=(180, 116, 50), width=3)


def stack(img, x, y, t):
    d = ImageDraw.Draw(img); d.ellipse([x - 175, y + 80, x + 175, y + 150], fill=(206, 216, 232), outline=NAVY, width=5)
    for k in range(4):
        yy = y + 66 - k * 44; d.rounded_rectangle([x - 135, yy - 22, x + 135, yy + 26], 24, fill=(250, 214, 140), outline=NAVY, width=5); d.ellipse([x - 135, yy - 42, x + 135, yy + 6], fill=(206, 134, 60), outline=NAVY, width=5)
    d.ellipse([x - 90, y - 102, x + 90, y - 72], fill=(150, 76, 20)); d.rounded_rectangle([x + 44, y - 92, x + 72, y - 10], 14, fill=(150, 76, 20)); d.rounded_rectangle([x - 34, y - 122, x + 30, y - 84], 8, fill=(255, 236, 120), outline=NAVY, width=4)


def draw(img, i, t, dur, tg):
    img.paste(WARM if i in (0, 3) else COOL); u = t / dur
    if i == 5: ask(img, ("Which one would", "you rather eat?"), "Cake", "Pancakes", slice_, stack, t); return
    if i == 0:
        heat(img, tg); cake(img, .12 + .88 * ease(u / .85 + .08), .35 + .65 * ease(u / .7), tg, ease(u)); tag(img, "?", "Where does the gas come from?", None, 440, RED)
    if i == 1:
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([790, 868, 1000, 922], 26, fill=(176, 186, 204), outline=NAVY, width=5); d.ellipse([110, 700, 830, 1120], fill=(196, 206, 222), outline=NAVY, width=7); d.ellipse([150, 730, 790, 1070], fill=(248, 250, 253))
        for k in range(18):
            a = k * 2.4; q = 236 * math.sqrt((k + .5) / 18); c = (SODA, AC1, AC2)[(0, 1, 0, 2)[k % 4]]
            ball(img, 470 + math.cos(a) * q * 1.12, 895 + math.sin(a) * q * .55 + 3 * math.sin(tg * 2 + k), 37, c)
        if u > .08: tag(img, 1, "Baking soda", 130, 1180, SODA)
        if u > .28: tag(img, 2, "Dry acids", 590, 1180, AC1)
        if u > .55: tag(img, "=", "Dry: no reaction", None, 500, GREEN)
    if i == 2:
        cake(img, .05 + .30 * ease((u - .25) / .7), ease((u - .25) / .7) * .8, tg)
        for k in range(6):
            q = ease((u - k * .03) / .28); p = 1 - ease((u - .34 - k * .07) / .12)
            if p <= 0: continue
            x = 300 + k * 96; y = 560 + (640 + (k % 3) * 30 - 60) * q; ball(img, x - 26, y, 32 * p, SODA); ball(img, x + 26, y, 32 * p, AC1)
        if u > .3: tag(img, 3, "Wet: CO₂ bubbles form", None, 480, BLUE)
    if i == 3:
        heat(img, tg); r = ease((u - .12) / .75); cake(img, .35 + .65 * r, .8 + .2 * r, tg, .9 * r)
        for k in range(5):
            p = 1 - ease((u - .2 - k * .09) / .12)
            if p > 0: x = 320 + k * 110; y = 1240 - (k % 2) * 60; ball(img, x - 22, y, 28 * p, SODA); ball(img, x + 22, y, 28 * p, AC2)
        if u > .3: tag(img, 4, "Heat: second burst of gas", None, 460, RED)
    if i == 4:
        cake(img, 1, 1, 0, 1, 0)
        if u > .06: tag(img, 5, "Set: bubbles stay locked in", None, 470, GREEN)


if __name__ == "__main__": cli(STEPS, draw)
