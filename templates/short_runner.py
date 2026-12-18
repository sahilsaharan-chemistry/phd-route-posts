"""Shared runner for short light-theme fun-fact reels (model: reel_short_ice.py).
A topic script defines SCENES = [(method_name, KEYWORD, voice line), ...], a Scenes object with one
method per scene (img, t, dur) and optionally a loop(img, t) method that redraws the opening shot.
    from short_runner import run
    run(SCENES, MyScenes(), out_path, preview=None, respell={})
"""
import os, subprocess, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reel3d as R  # noqa: E402
from reel_short_ice import background, keyword, caption, end_strip, ease, font, W, H, FPS, INTER  # noqa: E402
from reel_explainer_ice import build_audio  # noqa: E402


XMAS = [(220, 40, 50), (30, 150, 80), (250, 190, 30), (40, 120, 230), (240, 120, 30)]


def christmas_lights(img, tg):
    """Seasonal decor (REEL_THEME=christmas): twinkling string lights across the top + small holly by the handle."""
    import math
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    pts = []
    for i in range(61):
        x = -20 + i * (W + 40) / 60
        u = (i % 20) / 20
        pts.append((x, 40 + 70 * math.sin(math.pi * u)))
    d.line(pts, fill=(40, 70, 50, 255), width=5)
    for k in range(1, 60, 4):
        x, y = pts[k]
        c = XMAS[(k // 4) % len(XMAS)]
        on = 0.55 + 0.45 * math.sin(tg * 4 + k * 1.7)
        d.ellipse([x - 34, y - 16, x + 34, y + 54], fill=c + (int(70 * on),))
        d.rounded_rectangle([x - 7, y, x + 7, y + 12], 3, fill=(90, 100, 90, 255))
        d.ellipse([x - 13, y + 8, x + 13, y + 42], fill=tuple(int(v * (0.7 + 0.3 * on)) for v in c) + (255,))
        d.ellipse([x - 6, y + 13, x + 1, y + 22], fill=(255, 255, 255, int(160 * on)))
    img.alpha_composite(lay)


DECOR = christmas_lights if os.environ.get("REEL_THEME") == "christmas" else None


def run(SCENES, S, out_path, preview=None, respell=None, loop_len=1.4):
    lines = []
    for s in SCENES:
        tx = s[2]
        for k, v in (respell or {}).items():
            tx = tx.replace(k, v)
        lines.append(tx)
    wavs = R.kokoro_lines(lines, "af_heart", 1.0, out_path)
    if wavs is None:
        raise SystemExit("Kokoro not available: run templates/setup_kokoro.sh first")
    durs = [float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", w]).decode()) for w in wavs]
    lead = 0.25
    scene_len = [max(4.0, d + 0.7) for d in durs]
    scene_len[-1] += 1.2
    starts, acc = [], 0.0
    for L in scene_len:
        starts.append(acc + lead); acc += L
    has_loop = hasattr(S, "loop")
    total = acc + (loop_len if has_loop else 0)
    print("scene lengths", [round(x, 1) for x in scene_len], "total", round(total, 1))
    bg = background()

    def frame(tg):
        img = bg.copy()
        if DECOR:
            DECOR(img, tg)
        if has_loop and tg >= acc:
            t = tg - acc
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            S.loop(lay, t)
            img.alpha_composite(lay)
            keyword(img, SCENES[0][1], ease(t / 0.3))
            return img.convert("RGB")
        si, t0 = 0, 0.0
        while si < len(scene_len) - 1 and tg >= t0 + scene_len[si]:
            t0 += scene_len[si]; si += 1
        t = tg - t0
        name, kw, text = SCENES[si]
        a = ease(t / 0.25) * (1 - ease((t - (scene_len[si] - 0.25)) / 0.25))
        if si == 0:
            a = 1 - ease((t - (scene_len[si] - 0.25)) / 0.25)
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        getattr(S, name)(layer, t, scene_len[si])
        layer.putalpha(layer.split()[3].point(lambda v: int(v * a)))
        img.alpha_composite(layer)
        keyword(img, kw, a)
        if tg >= starts[si] - 0.1:
            caption(img, text.replace("P H D route", "@phd.route_"), a)
        if si == len(SCENES) - 1:
            end_strip(img, ease((t - (scene_len[si] - 2.2)) / 0.4))
        hf = font(INTER + "Inter-Bold.otf", 34)
        d = ImageDraw.Draw(img)
        d.text(((W - d.textlength("@phd.route_", font=hf)) / 2, H - 130), "@phd.route_", font=hf, fill=(19, 37, 74, 170))
        return img.convert("RGB")

    if preview:
        base = os.path.splitext(os.path.basename(out_path))[0]
        for tg in preview:
            frame(tg).save(f"/tmp/{base}_{tg}.jpg", quality=88)
        for w in wavs:
            os.remove(w)
        return scene_len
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


def main_cli(SCENES, S, respell=None):
    if len(sys.argv) > 2 and sys.argv[1] == "--preview":
        out = sys.argv[2]
        run(SCENES, S, out, preview=[float(x) for x in sys.argv[3:]], respell=respell)
    else:
        run(SCENES, S, sys.argv[1], respell=respell)
