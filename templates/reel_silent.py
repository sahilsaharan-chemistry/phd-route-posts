"""Shared runner for short reels with music and no voice: go(frame, seconds, preview_times)."""
import sys, os, subprocess, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel3d as R
from reel_story import F, A, ease, NAVY, W, H, FPS
from penguins import mascot
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
def K(s): return ImageFont.truetype(os.path.join(HERE, "fonts", "kalam", "Kalam-Bold.ttf"), s)
P = mascot("happy", "none"); P = P.crop(P.getbbox())
def penguin(h): return P.resize((int(P.width*h/P.height), h), Image.LANCZOS)
def render(frame, total, out, previews=None):
    if previews:
        ims=[frame(t).convert("RGB").resize((432,768)) for t in previews]
        s=Image.new("RGB",(432*len(ims),768))
        for i,m in enumerate(ims): s.paste(m,(432*i,0))
        s.save(out); return
    v=out+".v.mp4"; w=out+".wav"
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p",v],stdin=subprocess.PIPE)
    for n in range(int(total*FPS)): p.stdin.write(frame(n/FPS).convert("RGB").tobytes())
    p.stdin.close(); assert p.wait()==0
    R.soundtrack(w,total)
    subprocess.check_call(["ffmpeg","-y","-loglevel","error","-i",v,"-i",w,"-c:v","copy","-af","loudnorm=I=-16:TP=-1.5","-ar","44100","-c:a","aac","-b:a","160k","-t",str(total),"-movflags","+faststart",out])
    os.remove(v); os.remove(w); print("ok",out)
def go(frame,total,previews):
    if sys.argv[1]=="--preview": render(frame,total,sys.argv[2],previews)
    else: render(frame,total,sys.argv[1])
