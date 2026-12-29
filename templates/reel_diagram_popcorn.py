"""Everyday chemistry, labelled diagram: why popcorn pops.
Sources: Virot & Ponomarenko 2015, J. R. Soc. Interface (PMC4345489): about 180 °C, about 10 bar; Scientific American "Explore the POP in popcorn" (starch, cracked hulls)."""
from diagram_kit import *  # noqa
STEPS = ["Every popcorn kernel hides a little water. Heat turns it into a tiny pressure cooker.",
         "The hard shell is sealed. As the kernel heats up, the water turns to steam, and the steam is trapped.",
         "At about 180 degrees Celsius, the pressure inside is about ten times normal air pressure. The shell breaks!",
         "The steam rushes out. The soft, hot starch puffs up into foam, then sets as it cools.",
         "Kernels that don't pop? Often the shell is cracked, so the steam leaks out.",
         "How do you like your popcorn: one, salty, or two, sweet? Tell us below, and follow P H D route!"]
BASE = panel("WHY ", "POPCORN POPS", (255, 226, 170), (240, 150, 90), RED, AMBER)
GOLD, SHELL, STARCH = (250, 190, 50), (196, 116, 20), (255, 246, 214); CX, CY = 540, 880


def shape(cx, cy, s, k=1.0):
    pts = []
    for j in range(90):
        a = math.tau * j / 90; r = s * k * (1 + .16 * math.sin(a) - .05 * math.cos(2 * a)); pts.append((cx + math.cos(a) * r * .86, cy + math.sin(a) * r))
    return pts


def kernel(img, cx, cy, s, crack=False, glow=0):
    d = ImageDraw.Draw(img); d.ellipse([cx - s * .7, cy + s * 1.1, cx + s * .7, cy + s * 1.26], fill=(190, 100, 50))
    d.polygon(shape(cx, cy, s), fill=SHELL, outline=NAVY, width=7); d.polygon(shape(cx, cy, s, .88), fill=mix(GOLD, (255, 120, 40), glow)); d.polygon(shape(cx, cy + s * .02, s, .72), fill=mix(STARCH, (255, 214, 150), glow))
    d.polygon([(cx - s * .16, cy + s * 1.12), (cx + s * .16, cy + s * 1.12), (cx + s * .09, cy + s * .8), (cx - s * .09, cy + s * .8)], fill=(255, 236, 190), outline=NAVY)
    if crack: d.line([(cx + s * .30, cy - s * 1.0), (cx + s * .42, cy - s * .72), (cx + s * .26, cy - s * .52), (cx + s * .40, cy - s * .30)], fill=NAVY, width=9, joint="curve")


def flames(img, cx, w, y, tg):
    d = ImageDraw.Draw(img); n = max(2, int(w / 80))
    for k in range(n):
        x = cx - w / 2 + (k + .5) * w / n; h = 80 + 22 * math.sin(tg * 9 + k * 1.9)
        for z, c in ((1, (240, 90, 40)), (.58, (255, 206, 70))): d.polygon([(x - 32 * z, y), (x - 24 * z, y - h * .45 * z), (x + 5 * math.sin(tg * 8 + k), y - h * z), (x + 24 * z, y - h * .45 * z), (x + 32 * z, y)], fill=c)


FL = [(0, 0, 150), (-150, -40, 118), (140, -60, 124), (-80, -165, 116), (70, -175, 110), (-120, 105, 105), (115, 100, 112), (0, 135, 100), (0, -80, 130)]


def flake(img, cx, cy, s, k=1.0):
    d = ImageDraw.Draw(img); P = [(cx + a * s * k, cy + b * s * k, r * s * k) for a, b, r in FL]
    for x, y, r in P: d.ellipse([x - r - 7, y - r - 7, x + r + 7, y + r + 7], fill=NAVY)
    for x, y, r in P: d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 232))
    for x, y, r in P: d.arc([x - r * .8, y - r * .8, x + r * .8, y + r * .8], 25, 120, fill=(240, 214, 150), width=max(2, int(10 * s)))
    r = 44 * s * k; d.ellipse([cx - r, cy + 40 * s * k - r, cx + r, cy + 40 * s * k + r * .8], fill=SHELL)


def steam(img, x, y, r, a=190):
    if r < 2: return
    l = Image.new("RGBA", (int(r * 2) + 2,) * 2); ImageDraw.Draw(l).ellipse([0, 0, r * 2, r * 2], fill=(255, 255, 255, int(max(0, a)))); img.alpha_composite(l, (int(max(0, x - r)), int(max(0, y - r))))


def salty(img, x, y, t):
    flake(img, x, y, .55); d = ImageDraw.Draw(img)
    for k in range(14): a, r = k * 2.4, 34 * math.sqrt(k + 1); X, Y = x + math.cos(a) * r, y - 30 + math.sin(a) * r * .8; d.rectangle([X - 7, Y - 7, X + 7, Y + 7], fill="white", outline=(120, 140, 170), width=3)


def sweet(img, x, y, t):
    flake(img, x, y, .55); d = ImageDraw.Draw(img)
    for a, b, r, l in ((-62, -86, 34, 70), (0, -104, 40, 110), (62, -84, 34, 60)): d.ellipse([x + a - r - 6, y + b - r * .7, x + a + r + 6, y + b + r * .7], fill=(176, 92, 24)); d.rounded_rectangle([x + a - 14, y + b, x + a + 14, y + b + l], 14, fill=(176, 92, 24))


def draw(img, i, t, dur, tg):
    img.paste(BASE); u = t / dur
    if i == 5: ask(img, ("How do you like", "your popcorn?"), "Salty", "Sweet", salty, sweet, t); return
    if i == 4:
        flake(img, 300, 920, .78); kernel(img, 780, 900, 165, True); d = ImageDraw.Draw(img)
        for k in range(7):
            q = (tg * .55 + k / 7) % 1; steam(img, 780 + 60 + 40 * math.sin(k * 2 + tg) + q * 30, 740 - q * 230, 14 + 26 * q, 210 * (1 - q))
        tag(img, 1, "Sealed: pops", 165, 1215, GREEN)
        if u > .15: tag(img, 2, "Cracked: no pop", 595, 1215, RED)
        return
    pop = ease((u - .8) / .2) if i == 2 else (1 if i == 3 else 0)
    flames(img, CX, 560, 1455, tg)
    if i < 3 and pop < .35:
        sh = (3 + 14 * u) * math.sin(tg * 60) if i == 2 else 0; kernel(img, CX + sh, CY, 330, pop > .05, 0 if i < 1 else (.35 * u if i == 1 else .35 + .5 * u))
        for k in range(14):
            a = k * 2.4; q = 205 * math.sqrt((k + .5) / 14); x, y = CX + math.cos(a) * q * .8, CY + 10 + math.sin(a) * q
            gas = 0 if i == 0 else (ease((u - .25 - k * .04) / .15) if i == 1 else 1)
            sp = 1 + gas * (3 + (4 * u if i == 2 else 0)); amp = 5 + 24 * gas
            ball(img, x + amp * math.sin(tg * 2 * sp + k * 1.7), y + amp * math.cos(tg * 1.7 * sp + k * 2.3), 25, mix((40, 130, 235), (226, 240, 255), gas))
    else:
        k = pop if i == 2 else 1; g = .35 + .3 * k if i == 2 else .65 + .33 * ease(u / .45); flake(img, CX, CY + 40, 1.2, g)
        for n in range(16):
            a = n * math.tau / 16 + .3; q = ((tg * .8 + n * .13) % 1); r0 = 280 * g; steam(img, CX + math.cos(a) * (r0 + 170 * q), CY + math.sin(a) * (r0 + 170 * q), 16 + 24 * q, 200 * (1 - q))
        if i == 2:
            d = ImageDraw.Draw(img)
            for n in range(12):
                a = n * math.tau / 12; d.line([(CX + math.cos(a) * 300, CY + math.sin(a) * 300), (CX + math.cos(a) * 385, CY + math.sin(a) * 385)], fill=RED, width=14)
    if i == 0: tag(img, "?", "Blue = water inside", None, 425, BLUE)
    if i == 1:
        if u > .06: tag(img, 1, "Hard shell", 120, 440, (150, 84, 14))
        if u > .5: tag(img, 2, "Trapped steam", 610, 440, BLUE)
    if i == 2: 
        tag(img, 3, f"About {int(100 + 80 * min(1, u / .5))} °C", 110, 430, RED)
        if u > .4: tag(img, "P", "About 10x air pressure", 480, 430, VIOLET)
    if i == 3: tag(img, 4, "Puffed starch foam", None, 430, AMBER)


if __name__ == "__main__": cli(STEPS, draw)
