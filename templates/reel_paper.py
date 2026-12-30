"""GRAPH-PAPER INFO REEL (Sahil's pick, 2026-12-30): cream grid, navy serif title, moving mint highlighter,
one point per screen, large text, penguin. For guides, AI and information reels.
Usage: python3 reel_paper.py spec.json out.mp4 [--sheet sheet.jpg]
Scene: {"say","title","hl"(phrase in title), "tag"?, and one of "body"(rich **words**), "rows":[[icon,rich]], "sum":[[label,a,b],..]}
Run with REEL_MUSIC=0: no music under a voice. Keep y > 1620 empty: Instagram covers it."""
import json,sys,os,math,subprocess
T=os.environ.get("TPL","/home/user/phd-route-posts/templates"); sys.path.insert(0,T); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import reel3d as R
from reel_explainer_ice import build_audio
import sketch as K
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,30
BG,GRID,INK,HL,TILE,GRN=(251,248,241),(236,229,214),(19,37,74),(140,220,205,170),(214,241,236),(11,120,95)
G="/usr/share/fonts/truetype/google-fonts/"; C={}
def lora(s,w="Bold",i=False):
    k=(s,w,i)
    if k not in C: f=ImageFont.truetype(G+("Lora-Italic-Variable.ttf" if i else "Lora-Variable.ttf"),s); f.set_variation_by_name(w+" Italic" if i else w); C[k]=f
    return C[k]
E=lambda x:(lambda t:t*t*(3-2*t))(min(1,max(0,x)))
M=84
bg=Image.new("RGBA",(W,H),BG+(255,)); _d=ImageDraw.Draw(bg)
for v in range(0,H,54): _d.line([(0,v),(W,v)],fill=GRID,width=2); _d.line([(v,0),(v,H)],fill=GRID,width=2)
def rich(s):
    o=[];b=False
    for p in s.split("**"):
        o+=[(w,b) for w in p.split()]; b=not b
    return o  # keep punctuation inside the ** ** so no gap appears before it
def flow(img,x,y,s,size,maxw,t,lh=1.3,weight="Medium",allbold=False,hl=None):
    """Word-flow text. Highlighted words get a swipe that grows from the left; t = seconds since it appeared."""
    d=ImageDraw.Draw(img); reg=lora(size,"Bold" if allbold else weight); bi=lora(size,"Bold",not allbold); sp=d.textlength(" ",font=reg)
    ws=rich(s); L=[];cur=[];cw=0
    for w,b in ws:
        ww=d.textlength(w,font=bi if b else reg)
        if cur and cw+sp+ww>maxw: L.append(cur);cur=[];cw=0
        cur.append((w,b,ww)); cw+=ww+(sp if len(cur)>1 else 0)
    L.append(cur); a=int(255*E(t/.3)); ov=Image.new("RGBA",img.size,(0,0,0,0)); o=ImageDraw.Draw(ov); yy=y; seen=0; P=[]
    for ln in L:
        xx=x
        for k,(w,b,ww) in enumerate(ln):
            if b:
                g=E((t-.35-.18*seen)/.32); seen+=1; e=sp if k+1<len(ln) and ln[k+1][1] else 0
                if g>0: o.polygon([(xx-8,yy+size*.62),(xx-8+(ww+e+16)*g,yy+size*.58),(xx-4+(ww+e+16)*g,yy+size*1.12),(xx-4,yy+size*1.16)],fill=HL)
            P.append((xx,yy,w,b)); xx+=ww+sp
        yy+=int(size*lh)
    img.alpha_composite(ov); lay=Image.new("RGBA",img.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    for xx,Y,w,b in P: d.text((xx,Y),w,font=bi if b else reg,fill=INK+(a,))
    img.alpha_composite(lay); return yy,x+sum(q[2] for q in L[-1])+sp*(len(L[-1])-1)
def arrow(d,x0,y,x1,y1,g):
    if g<=0: return
    n=60; pts=[]
    for i in range(int(n*g)+1):
        u=i/n; pts.append((x0+(x1-x0)*u,y+(y1-y)*E((u-.45)/.45)))
    d.ellipse([x0-10,y-10,x0+10,y+10],fill=INK)
    if len(pts)>1: d.line(pts,fill=INK,width=6,joint="curve")
    if g>=1: d.polygon([(x1+10,y1),(x1-26,y1-17),(x1-26,y1+17)],fill=INK)
def icon(d,n,cx,cy,k=1.45):
    w=7; L=lambda p:d.line([(cx+a*k,cy+b*k) for a,b in p],fill=INK,width=w,joint="curve"); O=lambda a,b,c,e:d.ellipse([cx+a*k,cy+b*k,cx+c*k,cy+e*k],outline=INK,width=w)
    if n=="sun":
        O(-13,-13,13,13)
        for i in range(8): q=i*math.pi/4; L([(19*math.cos(q),19*math.sin(q)),(28*math.cos(q),28*math.sin(q))])
    elif n=="money": d.rounded_rectangle([cx-29*k,cy-18*k,cx+29*k,cy+18*k],8,outline=INK,width=w); O(-9,-9,9,9)
    elif n=="calendar": d.rounded_rectangle([cx-25*k,cy-20*k,cx+25*k,cy+26*k],8,outline=INK,width=w); L([(-25,-6),(25,-6)]); L([(-12,-27),(-12,-14)]); L([(12,-27),(12,-14)])
    elif n=="search": O(-26,-26,10,10); L([(6,6),(26,26)])
    elif n=="doc": L([(-18,-26),(8,-26),(20,-14),(20,26),(-18,26),(-18,-26)]); L([(-8,-4),(10,-4)]); L([(-8,10),(10,10)])
    elif n=="check": d.rounded_rectangle([cx-24*k,cy-24*k,cx+24*k,cy+24*k],8,outline=INK,width=w); L([(-12,0),(-3,10),(14,-10)])
def scene(img,s,t,dur,first):
    if first: t+=.45
    y=300; d=ImageDraw.Draw(img)
    if s.get("tag"):
        d.text((M,y-6),s["tag"],font=lora(42),fill=GRN); d.line([(M,y+54),(M+90*E(t/.4),y+54)],fill=GRN,width=6); y+=96
    title=s["title"]; h=s.get("hl"); title=title.replace(h,"**"+h+"**") if h else title
    y,xe=flow(img,M,y,title,s.get("size",124),W-2*M+20,t+.2,1.14,allbold=True); d=ImageDraw.Draw(img)
    arrow(d,M+6,y+34,W-M-14,y+84,E((t-.35)/.7)); y+=138
    if "body" in s: 
        for i,p in enumerate(s["body"].split("\n")): 
            if t>.6+i*1.4: y,_=flow(img,M,y,p,84,W-2*M,t-.6-i*1.4,1.32)
            y+=34
    if "rows" in s:
        n=len(s["rows"]); st=min(1.3,(dur-2.2)/n)
        for i,(ic,tx) in enumerate(s["rows"]):
            q=t-.6-i*st
            if q>0:
                a=E(q/.3); lay=Image.new("RGBA",img.size,(0,0,0,0)); e=ImageDraw.Draw(lay); X=M+(1-a)*60
                e.rounded_rectangle([X,y,X+132,y+132],26,fill=TILE+(255,)); icon(e,ic,X+66,y+66); lay.putalpha(lay.split()[3].point(lambda v:int(v*a))); img.alpha_composite(lay)
                flow(img,M+172,y+(16 if len(tx.replace('*',''))<22 else -6),tx,76,W-M-(M+172),q,1.16)
            y+=190
    if "sum" in s:
        for i,(l,a,b) in enumerate(s["sum"]):
            q=t-.5-i*(dur-2.6)/len(s["sum"]); last=i==len(s["sum"])-1; f=lora(112 if last else (58 if i==0 else 84)); g=int(255*E(q/.3)); lay=Image.new("RGBA",img.size,(0,0,0,0)); e=ImageDraw.Draw(lay)
            if last:
                e.line([(M,y+4),(W-M,y+4)],fill=INK+(g,),width=6); y+=30
                k=E((q-.4)/.4); w=e.textlength(b,font=f)
                if k>0: e.polygon([(880-w/2-14,y+72),(880-w/2-14+(w+28)*k,y+66),(880-w/2-14+(w+28)*k,y+134),(880-w/2-10,y+138)],fill=HL)
            if q>0:
                e.text((M,y+(24 if last else 6)),l,font=lora(60,"Medium"),fill=INK+(g,)); e.text((610,y),a,font=f,fill=INK+(g,),anchor="ma"); e.text((880,y),b,font=f,fill=(INK if i else GRN)+(g,),anchor="ma")
            img.alpha_composite(lay); y+=(104 if i==0 else 142)
    sd=int(t*5)%3; p=K.penguin(1,sd,t); p=p.crop((0,20,320,415)); ph=s.get("ph",420); p=p.resize((int(p.width*ph/p.height),ph),Image.LANCZOS)
    img.alpha_composite(p,(W-M-p.width-14,1590-ph+int(8*math.sin(t*3))))
    if s.get("draw"): # one small pen sketch, drawn on while the line is spoken
        k=K.sketch(s["draw"],1 if first else E((t-1.0)/1.6)*1.0,sd+7); img.alpha_composite(k,(M-6,1480-k.height))
    ImageDraw.Draw(img).text((M,1540),"@phd.route",font=lora(46),fill=INK,anchor="lm")
def main():
    sp=json.load(open(sys.argv[1])); out=sys.argv[2]; S=sp["scenes"]; lines=[]
    for s in S:
        x=s["say"]
        for a,b in sp.get("respell",{}).items(): x=x.replace(a,b)
        lines.append(x)
    wav=R.kokoro_lines(lines,"af_heart",1.0,out); assert wav
    du=[float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",w])) for w in wav]
    ln=[max(3.4,x+.55) for x in du]; ln[-1]+=.9; st=[];ac=0
    for l in ln: st.append(ac+.2); ac+=l
    def fr(t):
        i=0;z=0
        while i<len(S)-1 and t>=z+ln[i]: z+=ln[i];i+=1
        im=bg.copy(); scene(im,S[i],t-z,ln[i],i==0); return im.convert("RGB")
    if "--sheet" in sys.argv:
        ts=[0.0];z=0
        for l in ln: ts.append(z+l-.15); z+=l
        sh=Image.new("RGB",(432*len(ts),768))
        for i,t in enumerate(ts): sh.paste(fr(t).resize((432,768)),(432*i,0))
        sh.save(sys.argv[-1],quality=90)
    print("seconds",round(ac,1)); v=out[:-4]+".v.mp4"
    if "--only" in sys.argv: return
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p",v],stdin=subprocess.PIPE)
    for k in range(int(ac*FPS)): p.stdin.write(fr(k/FPS).tobytes())
    p.stdin.close(); assert p.wait()==0; au=build_audio(out,ac,st,wav)
    subprocess.check_call(["ffmpeg","-y","-loglevel","error","-i",v,"-i",au,"-c:v","copy","-af","apad","-c:a","aac","-b:a","160k","-t",f"{ac:.2f}","-movflags","+faststart",out])
    for f in [v,au,out+".music.wav"]+wav:
        if os.path.exists(f): os.remove(f)
main()
