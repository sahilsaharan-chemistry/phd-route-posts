"""INFO REEL for @phd.route_ (from 2026-12-21 every post is a reel): admissions guides, Paper of the Week,
AI news / AI skills / application skills as native 9:16 kinetic-text reels in the light fun-fact style.
Same look and audio as the short fun-fact reels (short_runner.py): cream grid, big navy Anton keyword with
mint swipe, white subtitle pill, Kokoro af_heart voice, ducked ambient music, -16 LUFS, loops to scene 1.

Usage:  python3 reel_info.py spec.json out.mp4          |  python3 reel_info.py spec.json out.mp4 --preview 0.0 3.5 ...
spec = {"scenes": [{"kw": "BIG KEYWORD", "say": "Voice line (also the subtitle).", "vis": {...}}, ...],
        "respell": {"UBC": "U B C"}}
Visual kinds (all drawn inside y 440-1390, animated from t=0 so frame 1 already moves):
  {"kind":"title","lines":["PhD IN","GERMANY"],"tag":"2 ROUTES","mascot":true}
  {"kind":"stat","value":"€70–330","label":"semester contribution","sub":"small grey line","color":"green"}
  {"kind":"list","items":["...", "..."],"color":"mint"}               (2-4 items, check circles slide in)
  {"kind":"compare","left":{"head":"TA","items":[..]},"right":{"head":"RA","items":[..]}}
  {"kind":"steps","items":[{"when":"Day 0","what":"Send"}, ...]}      (2-4 steps)
  {"kind":"card","head":"Nature · Dec 2026","title":"Paper title","lines":["Authors","Institution"]}
Colors: green, mint, blue, coral, orange, violet.
"""
import json, math, os, re, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import short_runner  # noqa: E402
from short_runner import run, ease, W  # noqa: E402
# no corner mascot slide-up at the end: info visuals fill the frame (title scenes carry the mascot instead)
short_runner.end_strip = lambda img, a: None
from reel_short_ice import NAVY, MINT, MINT_L, YEL, font, ANTON, INTER  # noqa: E402
from penguins import mascot  # noqa: E402

COL = {"green": (11, 120, 85), "mint": MINT, "blue": (22, 82, 200), "coral": (228, 87, 46),
       "orange": (226, 140, 30), "violet": (122, 78, 171), "navy": NAVY}
TOP, BOT = 450, 1390
HEAD = 0.75  # scene 1 starts this far into its animation: frame 1 (thumbnail) already shows the hook


def wrap(d, text, f, maxw):
    out, cur = [], ""
    for w_ in text.split():
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            out.append(cur); cur = w_
    out.append(cur)
    return out


def fit(d, text, path, size, maxw, minsize=40):
    f = font(path, size)
    while d.textlength(text, font=f) > maxw and size > minsize:
        size -= 4; f = font(path, size)
    return f


def pop(t, delay=0.0, dur=0.45):
    """Overshoot pop-in 0->1 (with a little bounce)."""
    x = max(0.0, min(1.0, (t - delay) / dur))
    if x <= 0:
        return 0.0
    return 1 + 1.7 * (x - 1) ** 3 + 0.7 * (x - 1) ** 2 if x < 1 else 1.0


def paste_scaled(img, lay, s, cx, cy):
    if s <= 0.01:
        return
    w, h = lay.size
    sm = lay.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS)
    img.alpha_composite(sm, (int(cx - sm.width / 2), int(cy - sm.height / 2)))


def check(d, cx, cy, r, col, a=1.0):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (int(255 * a),))
    d.line([(cx - r * 0.45, cy + r * 0.02), (cx - r * 0.1, cy + r * 0.38), (cx + r * 0.5, cy - r * 0.35)],
           fill=(255, 255, 255, int(255 * a)), width=max(4, int(r * 0.22)), joint="curve")


# ---------------- visuals ----------------
def v_title(img, v, t, dur):
    lines = v["lines"]
    d = ImageDraw.Draw(img)
    size = 210 if len(lines) <= 2 else 170
    fs = [fit(d, ln, ANTON, size, W - 140) for ln in lines]
    hs = [f.size * 1.08 for f in fs]
    tag = v.get("tag")
    total_h = sum(hs) + (110 if tag else 0)
    y = (TOP + BOT) / 2 - total_h / 2 - (60 if v.get("mascot") else 0)
    for k, (ln, f) in enumerate(zip(lines, fs)):
        s = pop(t, 0.12 * k)
        lay = Image.new("RGBA", (W, int(f.size * 1.4)), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        tw = ld.textlength(ln, font=f)
        col = COL[v.get("color", "navy")] if k == len(lines) - 1 and v.get("color") else NAVY
        ld.text(((W - tw) / 2 + 7, 7), ln, font=f, fill=MINT_L)
        ld.text(((W - tw) / 2, 0), ln, font=f, fill=col)
        paste_scaled(img, lay, s, W / 2, y + lay.height / 2)
        y += hs[k]
    if tag:
        a = ease((t - 0.2 * len(lines)) / 0.3)
        f = fit(d, tag, INTER + "Inter-ExtraBold.otf", 46, W - 260)
        tw = d.textlength(tag, font=f)
        x0 = (W - tw) / 2 - 34
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).rounded_rectangle([x0, y + 24, x0 + (tw + 68) * a, y + 24 + 84], 42, fill=YEL + (255,))
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img)
        if a > 0.6:
            d.text((x0 + 34, y + 40), tag, font=f, fill=NAVY + (int(255 * (a - 0.6) / 0.4),))
    if v.get("mascot"):
        m = mascot("happy", "none")
        m = m.resize((int(m.width * 0.42), int(m.height * 0.42)), Image.LANCZOS)
        bob = 10 * math.sin(t * 4)
        a = ease((t - 0.3) / 0.4)
        m.putalpha(m.split()[3].point(lambda q: int(q * a)))
        img.alpha_composite(m, (int(W / 2 - m.width / 2), int(BOT - m.height + 20 + bob + (1 - a) * 80)))


def _count(value, k):
    """Count up the first number in value (keeps commas/decimals)."""
    m = re.search(r"\d[\d,]*\.?\d*", value)
    if not m or k >= 1:
        return value
    num = m.group(0)
    dec = len(num.split(".")[1]) if "." in num else 0
    x = float(num.replace(",", "")) * k
    s = f"{x:,.{dec}f}" if "," in num else f"{x:.{dec}f}"
    return value[:m.start()] + s + value[m.end():]


def v_stat(img, v, t, dur):
    col = COL[v.get("color", "green")]
    cx, cy = W / 2, 790
    d = ImageDraw.Draw(img)
    # rotating dashed ring = motion from frame 1
    R0 = 330
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    k = ease(t / 0.9)
    ld.ellipse([cx - R0, cy - R0, cx + R0, cy + R0], fill=(255, 255, 255, 235), outline=col + (60,), width=4)
    for i in range(36):
        a0 = i * 10 + t * 25
        if i / 36 <= k:
            ld.arc([cx - R0 - 22, cy - R0 - 22, cx + R0 + 22, cy + R0 + 22], a0, a0 + 6, fill=col + (255,), width=14)
    img.alpha_composite(lay)
    val = _count(v["value"], ease(t / 0.9) if v.get("count", False) else 1)
    f = fit(d, v["value"], ANTON, 230, 2 * R0 - 70)
    s = pop(t, 0.0, 0.5)
    tl = Image.new("RGBA", (W, int(f.size * 1.35)), (0, 0, 0, 0))
    tdr = ImageDraw.Draw(tl)
    tw = tdr.textlength(val, font=f)
    tdr.text(((W - tw) / 2, 0), val, font=f, fill=col)
    paste_scaled(img, tl, s, cx, cy - 40)
    d = ImageDraw.Draw(img)
    a = ease((t - 0.5) / 0.4)
    fl = font(INTER + "Inter-ExtraBold.otf", 44)
    for i, ln in enumerate(wrap(d, v.get("label", ""), fl, 2 * R0 - 120)[:2]):
        d.text((cx - d.textlength(ln, font=fl) / 2, cy + 105 + i * 54 + (1 - a) * 20), ln, font=fl, fill=NAVY + (int(255 * a),))
    if v.get("sub"):
        a2 = ease((t - 0.9) / 0.4)
        fs = font(INTER + "Inter-SemiBold.otf", 38)
        for i, ln in enumerate(wrap(d, v["sub"], fs, W - 200)[:2]):
            d.text((cx - d.textlength(ln, font=fs) / 2, cy + R0 + 60 + i * 48), ln, font=fs, fill=(90, 100, 125, int(255 * a2)))


def _rows(img, items, t, dur, x0, x1, y0, col, size=44, gap=26, stagger=None):
    d = ImageDraw.Draw(img)
    f = font(INTER + "Inter-Bold.otf", size)
    n = len(items)
    st = stagger if stagger is not None else min(0.55, max(0.25, (dur - 1.6) / max(1, n)))
    wrapped = [wrap(d, it, f, x1 - x0 - 150) for it in items]
    hs = [len(w_) * int(size * 1.25) + 56 for w_ in wrapped]
    total = sum(hs) + gap * (n - 1)
    y = y0 if y0 is not None else (TOP + BOT) / 2 - total / 2
    for i, (lines, h) in enumerate(zip(wrapped, hs)):
        a = ease((t - 0.05 - i * st) / 0.35)
        if a <= 0:
            y += h + gap; continue
        dx = (1 - a) * 160
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle([x0 + dx + 6, y + 8, x1 + dx + 6, y + h + 8], 28, fill=NAVY + (int(30 * a),))
        ld.rounded_rectangle([x0 + dx, y, x1 + dx, y + h], 28, fill=(255, 255, 255, int(250 * a)), outline=NAVY + (int(255 * a),), width=4)
        check(ld, x0 + dx + 66, y + h / 2, 32, col, a)
        for k, ln in enumerate(lines):
            ld.text((x0 + dx + 124, y + 28 + k * int(size * 1.25)), ln, font=f, fill=NAVY + (int(255 * a),))
        img.alpha_composite(lay)
        y += h + gap


def v_list(img, v, t, dur):
    _rows(img, v["items"], t, dur, 80, W - 80, None, COL[v.get("color", "mint")], size=v.get("size", 44))


def v_compare(img, v, t, dur):
    cols = [COL[v.get("lcolor", "coral")], COL[v.get("rcolor", "green")]]
    d = ImageDraw.Draw(img)
    fh = font(ANTON, 76)
    fi = font(INTER + "Inter-Bold.otf", 38)
    xs = [(70, W / 2 - 18), (W / 2 + 18, W - 70)]
    blocks = []
    for side in ("left", "right"):
        b = v[side]
        blocks.append([wrap(d, it, fi, (xs[0][1] - xs[0][0]) - 90) for it in b["items"]])
    hmax = 420 if v.get("big") else max(sum(len(w_) * 48 + 30 for w_ in bl) for bl in blocks) + 170
    y0 = (TOP + BOT) / 2 - hmax / 2
    for j, side in enumerate(("left", "right")):
        a = ease((t - 0.05 - j * 0.35) / 0.4)
        if a <= 0:
            continue
        x0, x1 = xs[j]
        dy = (1 - a) * 90
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle([x0 + 6, y0 + dy + 8, x1 + 6, y0 + hmax + dy + 8], 30, fill=NAVY + (int(30 * a),))
        ld.rounded_rectangle([x0, y0 + dy, x1, y0 + hmax + dy], 30, fill=(255, 255, 255, int(250 * a)), outline=NAVY + (int(255 * a),), width=4)
        ld.rounded_rectangle([x0, y0 + dy, x1, y0 + dy + 120], 30, fill=cols[j] + (int(255 * a),))
        ld.rectangle([x0 + 2, y0 + dy + 90, x1 - 2, y0 + dy + 120], fill=cols[j] + (int(255 * a),))
        head = v[side]["head"]
        fhh = fit(ld, head, ANTON, 76, x1 - x0 - 40)
        ld.text(((x0 + x1) / 2 - ld.textlength(head, font=fhh) / 2, y0 + dy + 60 - fhh.size * 0.62), head, font=fhh, fill=(255, 255, 255, int(255 * a)))
        y = y0 + dy + 150
        if v.get("big"):  # one huge value per side (hook comparisons)
            val = v[side]["items"][0]
            fb = fit(ld, val, ANTON, 150, x1 - x0 - 50)
            ld.text(((x0 + x1) / 2 - ld.textlength(val, font=fb) / 2, y0 + dy + 150 + (hmax - 170) / 2 - fb.size * 0.62), val, font=fb, fill=cols[j] + (int(255 * a),))
            img.alpha_composite(lay)
            continue
        for i, lines in enumerate(blocks[j]):
            ai = a * ease((t - 0.4 - j * 0.35 - i * 0.25) / 0.3)
            ld.ellipse([x0 + 26, y + 16, x0 + 42, y + 32], fill=cols[j] + (int(255 * ai),))
            for k, ln in enumerate(lines):
                ld.text((x0 + 58, y + k * 48), ln, font=fi, fill=NAVY + (int(255 * ai),))
            y += len(lines) * 48 + 30
        img.alpha_composite(lay)


def v_steps(img, v, t, dur):
    items = v["items"]
    n = len(items)
    col = COL[v.get("color", "blue")]
    d = ImageDraw.Draw(img)
    fw, fx = font(ANTON, 64), font(INTER + "Inter-Bold.otf", 42)
    step = min(250, (BOT - TOP - 60) / n)
    y0 = (TOP + BOT) / 2 - step * (n - 1) / 2
    x = 190
    k = ease(t / max(0.6, min(2.4, dur - 1.2)))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.line([(x, y0), (x, y0 + step * (n - 1) * k)], fill=col + (255,), width=12)
    for i, it in enumerate(items):
        yy = y0 + step * i
        a = ease((k * (n - 1) - i + 0.6) / 0.6) if n > 1 else ease(t / 0.4)
        if a <= 0:
            continue
        r = 40 * pop(a, 0, 1)
        ld.ellipse([x - r, yy - r, x + r, yy + r], fill=col + (255,), outline=NAVY + (255,), width=5)
        ld.text((x + 80, yy - 70), it["when"], font=fw, fill=col + (int(255 * a),))
        for j, ln in enumerate(wrap(ld, it["what"], fx, W - x - 160)[:2]):
            ld.text((x + 82, yy + 6 + j * 52), ln, font=fx, fill=NAVY + (int(255 * a),))
    img.alpha_composite(lay)


def v_card(img, v, t, dur):
    d = ImageDraw.Draw(img)
    ft = font(INTER + "Inter-ExtraBold.otf", 54)
    fl = font(INTER + "Inter-SemiBold.otf", 40)
    fh = font(INTER + "Inter-Bold.otf", 36)
    tl = wrap(d, v["title"], ft, W - 360)
    ll = [ln for x in v.get("lines", []) for ln in wrap(d, x, fl, W - 360)]
    h = 150 + len(tl) * 68 + 30 + len(ll) * 54 + 50
    x0, x1 = 110, W - 110
    y0 = (TOP + BOT) / 2 - h / 2
    s = pop(t, 0, 0.5)
    lay = Image.new("RGBA", (W, int(h + 40)), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle([x0 + 10, 14, x1 + 10, h + 14], 34, fill=NAVY + (40,))
    ld.rounded_rectangle([x0, 0, x1, h], 34, fill=(255, 255, 255, 255), outline=NAVY + (255,), width=5)
    ld.rounded_rectangle([x0, 0, x0 + 26, h], 12, fill=COL[v.get("color", "violet")] + (255,))
    head = v.get("head", "")
    ld.rounded_rectangle([x0 + 60, 44, x0 + 60 + ld.textlength(head, font=fh) + 44, 104], 30, fill=YEL + (255,))
    ld.text((x0 + 82, 52), head, font=fh, fill=NAVY)
    y = 140
    for ln in tl:
        ld.text((x0 + 60, y), ln, font=ft, fill=NAVY); y += 68
    y += 30
    for ln in ll:
        ld.text((x0 + 60, y), ln, font=fl, fill=(80, 92, 120)); y += 54
    paste_scaled(img, lay, s, W / 2, y0 + lay.height / 2)


VIS = {"title": v_title, "stat": v_stat, "list": v_list, "compare": v_compare, "steps": v_steps, "card": v_card}


class InfoScenes:
    def __init__(self, scenes):
        self.sc = scenes
        for i, s in enumerate(scenes):
            setattr(self, f"s{i}", self._mk(s["vis"], HEAD if i == 0 else 0.0))

    def _mk(self, v, off):
        return lambda img, t, dur: VIS[v["kind"]](img, v, t + off, dur)

    def loop(self, img, t):
        # replays the opening (offset so frame 1 is already full and moving) for a seamless loop
        v = self.sc[0]["vis"]
        VIS[v["kind"]](img, v, t + HEAD, 3.0)


def main():
    args = sys.argv[1:]
    spec = json.load(open(args[0]))
    out = args[1]
    scenes = spec["scenes"]
    S = InfoScenes(scenes)
    SC = [(f"s{i}", s["kw"], s["say"]) for i, s in enumerate(scenes)]
    respell = dict(spec.get("respell", {}))
    respell.setdefault("P H D route", "P H D route")
    prev = [float(x) for x in args[3:]] if len(args) > 2 and args[2] == "--preview" else None
    run(SC, S, out, preview=prev, respell=respell)


if __name__ == "__main__":
    main()
