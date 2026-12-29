"""Shared runner for the 2027 sample styles: one continuous scene per reel, narrated step by step.
STEPS = [voice line, ...]; draw(img, step, t, dur, tg) paints everything; captions, voice, music and handle are added here.
"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import reel3d as R  # noqa: E402
from reel_explainer_ice import build_audio  # noqa: E402
W, H, FPS = 1080, 1920, 30
NAVY = (19, 37, 74)


def F(size, w="Bold"):
    return ImageFont.truetype(R.INTER + f"Inter-{w}.otf", size)


def A(size):
    return ImageFont.truetype(R.ANTON, size)


def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def caption(img, text, y=1615):
    d = ImageDraw.Draw(img); f = F(43); lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= 840 or not cur: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); h = len(lines) * 56 + 34; y0 = y - h / 2
    d.rounded_rectangle([75, y0, W - 75, y0 + h], 28, fill=(255, 255, 255), outline=NAVY, width=4)
    for i, l in enumerate(lines): d.text((W / 2, y0 + 17 + i * 56), l, font=f, fill=NAVY, anchor="ma")


def run(steps, draw, out, preview=None, handle=NAVY):
    wavs = R.kokoro_lines(steps, "af_heart", 1.0, out)
    if wavs is None: raise SystemExit("Run templates/setup_kokoro.sh first")
    dur = [float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", w])) for w in wavs]
    seg = [d + 0.5 for d in dur]; seg[-1] += 1.0
    t0, acc = [], 0.0
    for s in seg: t0.append(acc); acc += s
    print("segments", [round(s, 1) for s in seg], "total", round(acc, 1))

    def frame(tg):
        i = max(k for k in range(len(seg)) if tg >= t0[k])
        img = Image.new("RGBA", (W, H)); draw(img, i, tg - t0[i], seg[i], tg)
        caption(img, steps[i].replace("P H D route", "@phd.route").replace("P H D", "PhD"))
        ImageDraw.Draw(img).text((W / 2, 1765), "@phd.route", font=F(34), fill=handle, anchor="mm")
        return img.convert("RGB")
    if preview:
        for i, s in enumerate(seg):
            for u in preview: frame(t0[i] + s * u).resize((405, 720)).save(f"{out[:-4]}_{i}_{int(u*100):02d}.jpg", quality=90)
        for w in wavs: os.remove(w)
        return
    v = out[:-4] + ".v.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", v], stdin=subprocess.PIPE)
    for n in range(int(acc * FPS)): p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0
    a = build_audio(out, acc, [t + 0.15 for t in t0], wavs)
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", v, "-i", a, "-c:v", "copy", "-af", "apad", "-c:a", "aac", "-b:a", "160k", "-t", f"{acc:.2f}", "-movflags", "+faststart", out])
    for f in [v, a, out + ".music.wav"] + wavs:
        if os.path.exists(f): os.remove(f)
    print("ok", out)


def cli(steps, draw, handle=NAVY):
    if sys.argv[1] == "--preview": run(steps, draw, sys.argv[2], [float(x) for x in sys.argv[3:]], handle)
    else: run(steps, draw, sys.argv[1], None, handle)
