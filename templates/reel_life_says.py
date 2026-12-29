"""PhD life, chat style: what your supervisor says and what you hear. Light humour, no real people.
Usage: reel_life_says.py out.mp4 | --preview out.mp4 0.3 0.9
Other topics: add --spec topic.json {title, left, right, hook:[a,b], pairs:[[a,b] x4], steps:[6 voice lines]}"""
import json, math, sys
from reel_story import *  # noqa
from penguins import mascot
STEPS = ["What your P H D supervisor says, and what you actually hear.",
         "Interesting result! You hear: repeat it three times.",
         "Just a few small comments. You hear: rewrite chapter two.",
         "No rush at all. You hear: Friday.",
         "Quick chat? You hear: cancel your afternoon.",
         "Which one did you get this week: one, two, three or four? Send this to your lab, and follow P H D route!"]
PAIRS = [("Interesting result!", "Repeat it. 3 times."), ("Just a few small comments.", "Rewrite chapter 2."), ("No rush at all.", "Friday."), ("Quick chat?", "Cancel your afternoon.")]
TITLE, LEFT, RIGHT, HOOK = "PhD TRANSLATOR", "SUPERVISOR SAYS", "YOU HEAR", ("Can we talk?", "PANIC.")
if "--spec" in sys.argv:
    _k = sys.argv.index("--spec"); _s = json.load(open(sys.argv[_k + 1])); del sys.argv[_k:_k + 2]
    TITLE, LEFT, RIGHT, HOOK, PAIRS, STEPS = _s["title"], _s["left"], _s["right"], _s["hook"], _s["pairs"], _s["steps"]
BG = Image.new("RGBA", (W, H), (255, 214, 92)); _d = ImageDraw.Draw(BG)
for _y in range(0, H, 60):
    for _x in range((_y // 60 % 2) * 30, W, 60): _d.ellipse([_x - 4, _y - 4, _x + 4, _y + 4], fill=(250, 196, 58))
P = mascot("happy", "none"); P = P.crop(P.getbbox())
ORANGE, BLUE = (240, 90, 50), (36, 107, 230)


def pop(x):
    x = max(0, min(1, x)); return 0 if x <= 0 else 1 + 1.7 * (x - 1) ** 3 + .7 * (x - 1) ** 2


def bubble(img, box, text, col, label, k, right=False, size=66):
    if k <= 0: return
    x0, y0, x1, y1 = box; lay = Image.new("RGBA", (x1 - x0 + 60, y1 - y0 + 110)); d = ImageDraw.Draw(lay); w, h = x1 - x0, y1 - y0
    d.text((w - 6 if right else 36, 4), label, font=F(32, "ExtraBold"), fill=NAVY, anchor="ra" if right else "la")
    d.rounded_rectangle([10, 52, w + 10, h + 52], 44, fill=col, outline=NAVY, width=6)
    tx = w - 90 if right else 60; d.polygon([(tx, h + 48), (tx + 46, h + 48), (tx + (50 if right else -4), h + 96)], fill=col); d.line([(tx, h + 50), (tx + (50 if right else -4), h + 96), (tx + 46, h + 50)], fill=NAVY, width=6)
    f = F(size, "ExtraBold"); ls, cur = [], ""
    for a in text.split():
        t = (cur + " " + a).strip()
        if d.textlength(t, font=f) <= w - 90 or not cur: cur = t
        else: ls.append(cur); cur = a
    ls.append(cur)
    for i, l in enumerate(ls): d.text((w / 2 + 10, 52 + h / 2 + (i - (len(ls) - 1) / 2) * size * 1.18), l, font=f, fill="white", anchor="mm")
    s = lay.resize((max(1, int(lay.width * k)), max(1, int(lay.height * k))), Image.LANCZOS)
    img.alpha_composite(s, (int(x1 + 10 - s.width) if right else x0 - 10, int(y1 + 60 - s.height)))


def draw(img, i, t, dur, tg):
    img.paste(BG); d = ImageDraw.Draw(img); u = t / dur
    fs = 118
    while d.textlength(TITLE, font=A(fs)) > W - 110: fs -= 4
    f = A(fs); d.text((W / 2, 165), TITLE, font=f, fill=NAVY, anchor="ma")
    d.rounded_rectangle([330, 318, 750, 330], 6, fill=ORANGE)
    if i == 0:
        bubble(img, (60, 430, 800, 660), HOOK[0], BLUE, LEFT, 1); bubble(img, (280, 800, 1020, 1030), HOOK[1], ORANGE, RIGHT, 1 + .03 * math.sin(tg * 9), True, 110)
    elif i <= 4:
        a, b = PAIRS[i - 1]
        d.ellipse([W / 2 - 38, 352, W / 2 + 38, 428], fill=NAVY); d.text((W / 2, 390), str(i), font=F(42, "ExtraBold"), fill="white", anchor="mm")
        bubble(img, (60, 450, 860, 690), a, BLUE, LEFT, pop(t / .35)); bubble(img, (220, 830, 1020, 1070), b, ORANGE, RIGHT, pop((t - dur * .36) / .35), True, 76)
    else:
        for k, (a, b) in enumerate(PAIRS):
            q = ease((t - k * .18) / .3); y = 390 + k * 172; x = 70 - (1 - q) * 1100
            d.rounded_rectangle([x, y, x + 940, y + 148], 30, fill="white", outline=NAVY, width=5); d.ellipse([x + 24, y + 38, x + 96, y + 110], fill=ORANGE)
            d.text((x + 60, y + 74), str(k + 1), font=F(42, "ExtraBold"), fill="white", anchor="mm"); d.text((x + 125, y + 24), a, font=F(38, "ExtraBold"), fill=BLUE); d.text((x + 125, y + 80), b, font=F(38, "ExtraBold"), fill=ORANGE)
    h = 360; shock = 1 <= i <= 4 and t > dur * .36
    m = P.resize((int(P.width * h / P.height), h), Image.LANCZOS)
    if shock: m = m.rotate(5 * math.sin(tg * 22) * math.exp(-2.2 * (t - dur * .36)), expand=False, resample=Image.BICUBIC)
    mx = int(W / 2 - m.width / 2) if i == 5 else 640; my = int(1150 + 7 * math.sin(tg * 3)); img.alpha_composite(m, (mx, my))
    if shock:  # sweat drops
        for k in range(3):
            v = ((tg * 1.4 + k / 3) % 1); x, y = mx - 14 - k * 24, my + 70 + v * 120; ImageDraw.Draw(img).ellipse([x - 9, y - 13, x + 9, y + 13], fill=(80, 170, 255), outline=NAVY, width=3)


if __name__ == "__main__": cli(STEPS, draw)
