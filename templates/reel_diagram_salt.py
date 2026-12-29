"""Everyday chemistry, labelled diagram: how salt melts ice.
Sources: General Chemistry Online (Frostburg State): melting and freezing rates, floor -21.1 °C; US FHWA 95-202: NaCl eutectic -21 °C, slow below about -9.5 °C."""
from diagram_kit import *  # noqa
STEPS = ["Salt isn't hot, but it melts ice. Here's how.",
         "At zero degrees Celsius, ice and water keep swapping. Some ice melts, and some water freezes, at the same speed.",
         "Now add salt. It dissolves in the water, and gets in the way. Less water can freeze back onto the ice.",
         "But the ice keeps melting. So melting wins, and the ice shrinks.",
         "There's a limit. Below about minus 21 degrees Celsius, table salt stops working.",
         "Does it snow where you live? Comment one for yes, two for no, and follow P H D route!"]
BASE = panel("SALT ", "VS ICE", (20, 74, 140), (70, 160, 220), AMBER, BLUE)
ICE, WAT, NA, CL = (206, 236, 255), (60, 150, 240), (150, 90, 220), (40, 175, 100)


def ice(img, top, wob):
    lay = Image.new("RGBA", img.size); d = ImageDraw.Draw(lay)
    d.rectangle([X0 + 6, top - 26, X1 - 6, Y1 - 50], fill=(226, 244, 255, 90)); d.rounded_rectangle([X0 + 6, top - 26, X1 - 6, Y1 - 7], 42, fill=(226, 244, 255, 90)); img.alpha_composite(lay)
    r = 0
    y = Y1 - 62
    while y > top:
        for k in range(12): ball(img, 98 + k * 80 + (0 if r % 2 else 24) + (3 * math.sin(wob * 5 + k + r)) - 12, y, 31, ICE)
        y -= 72; r += 1


def arrow(img, x, y0, y1, col, w):
    d = ImageDraw.Draw(img); s = 1 if y1 > y0 else -1
    d.line([(x, y0), (x, y1 - s * 30)], fill="white", width=w + 12); d.polygon([(x - w * 1.35 - 9, y1 - s * 42), (x + w * 1.35 + 9, y1 - s * 42), (x, y1 + s * 12)], fill="white")
    d.line([(x, y0 + s * 5), (x, y1 - s * 30)], fill=col, width=w); d.polygon([(x - w * 1.35, y1 - s * 36), (x + w * 1.35, y1 - s * 36), (x, y1)], fill=col)


def thermo(img, x, y0, y1, val):  # -30..+10
    d = ImageDraw.Draw(img); Y = lambda v: y1 - (v + 30) / 40 * (y1 - y0)
    d.rounded_rectangle([x - 44, y0 - 34, x + 44, y1 + 30], 44, fill="white", outline=NAVY, width=7); d.ellipse([x - 72, y1 - 10, x + 72, y1 + 134], fill="white", outline=NAVY, width=7)
    c = RED if val > -21 else BLUE; d.ellipse([x - 52, y1 + 10, x + 52, y1 + 114], fill=c); d.rounded_rectangle([x - 20, Y(val), x + 20, y1 + 40], 18, fill=c)
    for v, s in ((0, "0 °C: water freezes"), (-21, "About −21 °C")):
        d.line([(x + 44, Y(v)), (x + 96, Y(v))], fill=NAVY, width=7); f = F(40, "ExtraBold"); w = d.textlength(s, font=f); d.rounded_rectangle([x + 104, Y(v) - 36, x + 136 + w, Y(v) + 36], 18, fill="white", outline=NAVY, width=4); d.text((x + 120, Y(v)), s, font=f, fill=NAVY, anchor="lm")


def grain(d, x, y, s): d.rectangle([x - s, y - s, x + s, y + s], fill="white", outline=(150, 170, 200), width=3)


def snow(img, x, y, t):
    d = ImageDraw.Draw(img)
    for k in range(6):
        a = k * math.tau / 6 + t * .25; e = (x + math.cos(a) * 150, y + math.sin(a) * 150); d.line([(x, y), e], fill=(60, 150, 235), width=14)
        for r in (75, 115):
            for s in (-1, 1): b = a + s * .9; px, py = x + math.cos(a) * r, y + math.sin(a) * r; d.line([(px, py), (px + math.cos(b) * 42, py + math.sin(b) * 42)], fill=(60, 150, 235), width=11)


def sun(img, x, y, t):
    d = ImageDraw.Draw(img)
    for k in range(12): a = k * math.tau / 12 + t * .25; d.line([(x + math.cos(a) * 105, y + math.sin(a) * 105), (x + math.cos(a) * 155, y + math.sin(a) * 155)], fill=(245, 160, 30), width=14)
    d.ellipse([x - 85, y - 85, x + 85, y + 85], fill=(255, 206, 60), outline=NAVY, width=6)


def draw(img, i, t, dur, tg):
    img.paste(BASE); u = t / dur
    if i == 5: ask(img, ("Does it snow", "where you live?"), "Yes", "No", snow, sun, t); return
    if i == 0:
        d = ImageDraw.Draw(img); m = ease(u / 1.0); s = 250 - 60 * m; cx, by = 540, 1330
        d.ellipse([cx - 330 - 90 * m, by - 50, cx + 330 + 90 * m, by + 70], fill=(120, 200, 250), outline="white", width=5)
        x0, y0, x1, y1 = cx - s, by - 2 * s + 60, cx + s, by + 10
        d.rounded_rectangle([x0, y0, x1, y1], 60, fill=(208, 238, 255), outline=NAVY, width=7); d.rounded_rectangle([x0 + 40, y0 + 36, x0 + 110, y1 - 90], 30, fill=(246, 252, 255)); d.line([(x1 - 60, y0 + 70), (x1 - 120, y0 + 170), (x1 - 70, y0 + 250)], fill="white", width=9, joint="curve")
        for k in range(26):
            q = (tg * .9 + k * .077) % 1; x = 430 + (k * 97) % 240; yy = 640 + q * (y0 - 650)
            grain(d, x, yy, 8)
        for k in range(18): grain(d, x0 + 45 + k * (2 * s - 90) / 17, y0 - 4 - 8 * (k % 3), 8)
        lay = Image.new("RGBA", (300, 260)); e = ImageDraw.Draw(lay); e.rounded_rectangle([50, 10, 250, 200], 30, fill=(236, 242, 250), outline=NAVY, width=7); e.rectangle([42, 180, 258, 236], fill=(150, 162, 182), outline=NAVY, width=6); e.text((150, 100), "SALT", font=F(58, "ExtraBold"), fill=NAVY, anchor="mm")
        for k in range(5): e.ellipse([72 + k * 36, 214, 84 + k * 36, 226], fill=NAVY)
        lay = lay.rotate(8 * math.sin(tg * 14), resample=Image.BICUBIC); img.alpha_composite(lay, (400, 400)); return
    if i == 4:
        q = ease((u - .06) / .5); v = 4 - 31 * q; thermo(img, 330, 560, 1190, v)
        if v > -21: tag(img, 5, "Salt can melt ice", 470, 1290, GREEN)
        else: tag(img, 5, "Table salt stops working", 445, 1290, RED)
        tag(img, "!", "It slows down well before that", None, 425, AMBER); return
    top = 1150 + (150 * ease((u - .05) / .85) if i == 3 else 0); ice(img, top, tg)
    for k in range(26 + (10 if i == 3 else 0)):  # liquid water
        x = 100 + (k * 173) % 880; y = 590 + (k * .37 % 1) * (top - 680); ball(img, x + 20 * math.sin(tg * 1.6 + k * 1.3), y + 18 * math.cos(tg * 1.4 + k * 2.1), 27, WAT)
    if i >= 2:
        for k in range(16):
            q = ease((u - .08 - k * .02) / .3) if i == 2 else 1; x = 110 + (k * 337) % 860; ty = (top - 85 - (k * 5 % 4) * 62) if k % 4 else 640 + k * 12; y = 470 + (ty - 470) * q
            if q > 0: ball(img, x + 15 * math.sin(tg * 1.5 + k), y + 10 * math.cos(tg * 1.8 + k), 36 if k % 2 else 27, CL if k % 2 else NA, "−" if k % 2 else "+")
    up, dn = (1, 1) if i == 1 else (1, .45 if i == 3 else 1 - .55 * ease((u - .35) / .3)); b = 8 * math.sin(tg * 5)
    if i == 1 and u < .3: pass
    arrow(img, 300, top + 70, top - 190 + b, RED, 44)
    arrow(img, 780, top - 190 - b, top - 190 + 260 * (.55 + .45 * dn), (20, 90, 220), int(44 * dn))
    tag(img, 1, "Melts", 190, top - 290, RED); tag(img, 2, "Freezes" if i == 1 else "Freezes less", 660 if i == 1 else 600, top - 290, (20, 90, 220))
    if i == 1: tag(img, "=", "Same speed at 0 °C", None, 430, VIOLET)
    if i == 2: tag(img, 3, "Dissolved salt in the way", None, 430, GREEN)
    if i == 3: tag(img, 4, "Melting wins", None, 430, GREEN)


if __name__ == "__main__": cli(STEPS, draw)
