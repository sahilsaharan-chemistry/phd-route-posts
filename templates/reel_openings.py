"""Daily subject PhD-opening reel in the TEMPLATE 3 "retro flyer" look (1080x1920, ~25-30 s).
One reel = ONE opening: the verified position with the soonest upcoming deadline in that day's subject.

Usage:
    python3 templates/reel_openings.py opening.json out.mp4
    python3 templates/reel_openings.py --preview opening.json out.mp4 0.2 7 14   (frames to /tmp)
Needs Kokoro (run templates/setup_kokoro.sh first).

opening.json:
{
  "post_date": "2026-12-18", "day": "Fri", "next_subject": "Engineering",
  "subject": "Computer Science & AI", "subject_spoken": "computer science and AI",
  "field": "MACHINE\\nLEARNING",            # big marquee text on the opening slide (2 lines if long)
  "name": "Dr Ekta Vats", "name_spoken": "Doctor Ekta Vats",   # "Prof." only for professors
  "university": "Uppsala University", "country": "Sweden",
  "topic": "Trustworthy multimodal AI",       # under 8 words
  "about": "Building trustworthy AI that reads images and text together, to study zebrafish",
  "deadline": "4 January 2027", "deadline_iso": "2027-01-04", "deadline_spoken": "January 4th"
}
No links, websites or source names anywhere. Never the owner's personal info.
"""
import datetime as dt, json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import template3_flyer as T  # noqa: E402
import reel3d as R  # noqa: E402
from reel_explainer_ice import build_audio  # noqa: E402

W, H, FPS = 1080, 1920, 30
SLIDE_Y = 110  # Template 3 slide (1080x1350, exactly as in the feed) pasted onto taller paper
CAP_Y = 1650  # subtitle centre, under the slide
NAVY, RED, CREAM = (30, 42, 74), (201, 80, 47), (255, 246, 230)


def days_left(d):
    return (dt.date.fromisoformat(d["deadline_iso"]) - dt.date.fromisoformat(d["post_date"])).days


def slides(d):
    n = days_left(d)
    return [
        {"type": "cover", "kicker": f"Only {n} days left", "big": "PhD\nOPENING",
         "line": d["subject"], "tab": [f"Deadline {d['deadline']}", "Watch to the end"]},
        {"type": "opening", "kicker": "New PhD opening", "big": d["field"],
         "lines": [d["name"], f"{d['university']}, {d['country']}", f"Topic: {d['topic']}"], "tab": ["Deadline", d["deadline"]]},
        {"type": "opening", "kicker": "The project", "big": "WHAT\nYOU'LL DO", "lines": [d["about"]],
         "tab": ["Apply by", d["deadline"]]},
        {"type": "cta", "kicker": "Don't miss out", "big": "SAVE &\nSHARE", "line": "A new field every day",
         "tab": ["Follow @phd.route_", f"Tomorrow: {d['next_subject']}"]},
    ]


def voice(d):
    n = days_left(d)
    return [
        f"New PhD opening in {d['subject_spoken']}, and only {n} days left to apply!",
        f"{d.get('name_spoken', d['name'])} at {d['university']}, {d['country']}, is looking for a PhD student.",
        f"The project: {d['about']}. Apply by {d['deadline_spoken']}.",
        f"Supervisor verified. Follow P H D route for a new field every day. Tomorrow: {d['next_subject']}!",
    ]


def render_slide(s, i):
    probe = T.draw(s, i, 4)
    h = probe.info["content_bottom"] - 150
    y0 = int(max(130, (T.H - 120 - h) / 2 - 10))
    slide = T.draw(s, i, 4, y0)
    page = T.background(100 + i).resize((W, H)) if False else Image.new("RGB", (W, H), T.CREAM)
    paper = T.background(100 + i)
    page.paste(paper, (0, 0)); page.paste(paper.crop((0, 0, W, H - T.H)), (0, T.H))
    page.paste(slide, (0, SLIDE_Y))
    return page


def caption(img, text, a):
    f = ImageFont.truetype(T.INTER + "Inter-Bold.otf", 44)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    lines, cur = [], ""
    for w_ in text.split():
        t = (cur + " " + w_).strip()
        if ld.textlength(t, font=f) <= W - 240 or not cur:
            cur = t
        else:
            lines.append(cur); cur = w_
    lines.append(cur)
    hgt = len(lines) * 58 + 40
    y = CAP_Y - hgt / 2
    ld.rounded_rectangle([90, y, W - 90, y + hgt], 28, fill=CREAM + (int(240 * a),), outline=NAVY + (int(255 * a),), width=4)
    for k, ln in enumerate(lines):
        ld.text(((W - ld.textlength(ln, font=f)) / 2, y + 20 + k * 58), ln, font=f, fill=NAVY + (int(255 * a),))
    img.alpha_composite(lay)


def twinkle(img, t):
    d = ImageDraw.Draw(img)
    for k, (x, y, r, col) in enumerate(((930, 60, 30, RED), (150, 70, 24, NAVY), (960, 1530, 28, NAVY), (120, 1545, 22, RED))):
        rr = r * (0.55 + 0.45 * abs(math.sin(t * 2.2 + k * 1.3)))
        T.sparkle(d, x, y, rr, col)


def ease(x):
    return R.ease(max(0.0, min(1.0, x)))


def run(data, out_path, preview=None):
    lines = [v.replace("PhD", "P H D") for v in voice(data)]
    wavs = R.kokoro_lines(lines, "af_heart", 1.0, out_path)
    if wavs is None:
        raise SystemExit("Kokoro not available: run templates/setup_kokoro.sh first")
    durs = [float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", w]).decode()) for w in wavs]
    lead, loop_len = 0.25, 1.0
    scene_len = [max(4.0, x + 0.8) for x in durs]
    scene_len[-1] += 1.0
    starts, acc = [], 0.0
    for L in scene_len:
        starts.append(acc + lead); acc += L
    total = acc + loop_len
    print("scene lengths", [round(x, 1) for x in scene_len], "total", round(total, 1))
    bases = [render_slide(s, i + 1).convert("RGBA") for i, s in enumerate(slides(data))]
    subs = voice({**data, "name_spoken": data["name"]})  # subtitles show the written name

    def zoomed(im, z):
        w, h = int(W / z), int(H / z)
        x, y = (W - w) // 2, (H - h) // 2
        return im.crop((x, y, x + w, y + h)).resize((W, H), Image.BILINEAR)

    def frame(tg):
        if tg >= acc:  # loop: fade back to the opening shot
            t = tg - acc
            img = Image.blend(zoomed(bases[-1], 1.04), zoomed(bases[0], 1.0), ease(t / loop_len))
            twinkle(img, tg)
            return img.convert("RGB")
        si, t0 = 0, 0.0
        while si < len(scene_len) - 1 and tg >= t0 + scene_len[si]:
            t0 += scene_len[si]; si += 1
        t = tg - t0
        img = zoomed(bases[si], 1.0 + 0.04 * t / scene_len[si])
        if si > 0 and t < 0.35:
            img = Image.blend(zoomed(bases[si - 1], 1.04), img, ease(t / 0.35))
        twinkle(img, tg)
        if tg >= starts[si] - 0.1:
            a = ease((tg - starts[si] + 0.1) / 0.2) * (1 - ease((t - scene_len[si] + 0.2) / 0.2))
            caption(img, subs[si].replace("P H D route", "@phd.route_"), a)
        return img.convert("RGB")

    if preview:
        base = os.path.splitext(os.path.basename(out_path))[0]
        for tg in preview:
            frame(tg).save(f"/tmp/{base}_{tg}.jpg", quality=88)
        for w in wavs:
            os.remove(w)
        return
    tmp_v = out_path[:-4] + ".v.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp_v], stdin=subprocess.PIPE)
    for fi in range(int(total * FPS)):
        p.stdin.write(frame(fi / FPS).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    audio = build_audio(out_path, total, starts, wavs)
    final_tmp = out_path[:-4] + ".final.tmp.mp4"
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp_v, "-i", audio, "-c:v", "copy", "-af", "apad", "-c:a", "aac", "-b:a", "160k",
                           "-t", f"{total:.2f}", "-movflags", "+faststart", final_tmp])
    os.replace(final_tmp, out_path)
    for f_ in [tmp_v, audio, out_path + ".music.wav"] + wavs:
        if os.path.exists(f_):
            os.remove(f_)
    print("ok", out_path, round(total, 1), "s")


if __name__ == "__main__":
    a = sys.argv[1:]
    prev = None
    if a[0] == "--preview":
        prev = [float(x) for x in a[3:]]; a = a[1:3]
    run(json.load(open(a[0])), a[1], prev)
