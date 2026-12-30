"""Small pen sketches for the graph-paper look: navy line, a little mint. At most ONE per screen, none on screens with icon rows."""
import math,random
from PIL import Image,ImageDraw
INK=(19,37,74,255);MINT=(150,222,210,255);PAPER=(253,251,246,255);S=2
class Pen:
    """Draws in a w x h box; g (0..1) reveals strokes in order; frame seed makes the line breathe."""
    def __init__(s,w,h,g,seed,n): s.im=Image.new("RGBA",(w*S,h*S),(0,0,0,0)); s.d=ImageDraw.Draw(s.im); s.g=g*n; s.r=random.Random(seed); s.k=0; s.w=w; s.h=h
    def fill(s,p,c=MINT,dx=7,dy=7):
        if s.g>s.k: s.d.polygon([((x+dx)*S,(y+dy)*S) for x,y in p],fill=c)
    def line(s,p,w=6,c=INK,step=9,amp=1.5):
        q=min(1,max(0,s.g-s.k)); s.k+=1
        if q<=0: return
        o=[]
        for (a,b),(e,f) in zip(p,p[1:]):
            n=max(1,int(math.hypot(e-a,f-b)/step)); o+=[(a+(e-a)*i/n,b+(f-b)*i/n) for i in range(n)]
        o.append(p[-1]); ph=s.r.random()*9; o=[(x+amp*math.sin(i*.55+ph)+s.r.uniform(-.5,.5),y+amp*math.cos(i*.47+ph)) for i,(x,y) in enumerate(o)]
        o=o[:max(2,int(len(o)*q))]; o=[(x*S,y*S) for x,y in o]; s.d.line(o,fill=c,width=w*S,joint="curve")
        for x,y in (o[0],o[-1]): r=w*S/2-1; s.d.ellipse([x-r,y-r,x+r,y+r],fill=c)
    def ell(s,cx,cy,rx,ry,a0=0,a1=370,**k): s.line(E(cx,cy,rx,ry,a0,a1),**k)
    def out(s): return s.im.resize((s.w,s.h),Image.LANCZOS)
def E(cx,cy,rx,ry,a0=0,a1=360): return [(cx+rx*math.cos(math.radians(a)),cy+ry*math.sin(math.radians(a))) for a in range(a0,a1+1,8)]
def clip(poly,w,h): m=Image.new("L",(w*S,h*S),0); ImageDraw.Draw(m).polygon([(x*S,y*S) for x,y in poly],fill=255); return m
def penguin(g,seed,t=0):
    p=Pen(320,420,g,seed,20); body=E(160,300,82,92); head=E(160,168,112,104)
    p.fill(body,PAPER,0,0); p.fill(head,PAPER,0,0)
    if p.g>1: # pen hatching for the dark coat
        L=Image.new("RGBA",p.im.size,(0,0,0,0)); d=ImageDraw.Draw(L)
        for i in range(-420,420,9): d.line([(i*S,420*S),((i+420)*S,0)],fill=INK,width=4*S)
        m=clip(head,320,420); b=ImageDraw.Draw(m); b.polygon([(x*S,y*S) for x,y in body],fill=255)
        for q in (E(118,182,52,66),E(202,182,52,66),E(160,318,54,72)): b.polygon([(x*S,y*S) for x,y in q],fill=0)
        p.im.paste(L,(0,0),Image.composite(m,Image.new("L",m.size,0),L.split()[3])); p.d=ImageDraw.Draw(p.im)
    p.ell(160,168,112,104,150,390); p.ell(160,300,82,92,-40,220)
    p.ell(118,182,52,66,40,320,w=5); p.ell(202,182,52,66,-140,140,w=5); blink=(t%3.4)>3.25
    for x in (124,196):
        if blink: p.line([(x-20,188),(x+20,188)],w=6)
        else:
            if p.g>p.k: p.d.ellipse([(x-19)*S,166*S,(x+19)*S,212*S],fill=INK); p.d.ellipse([(x-10)*S,172*S,(x+3)*S,186*S],fill=PAPER)
    bk=[(146,216),(174,216),(160,240),(146,216)]; p.fill(bk,MINT,0,0); p.line(bk,w=5)
    cap=[(28,82),(160,30),(292,82),(160,130),(28,82)]; p.fill(cap,PAPER,0,0); p.fill(cap,MINT,0,0); p.line(cap,w=7); p.line([(160,80),(262,100),(264,142)],w=5); p.line([(256,142),(254,166)],w=5); p.line([(264,142),(266,168)],w=5); p.line([(270,142),(277,164)],w=5)
    b1=[(82,300),(160,318),(238,300),(238,360),(160,378),(82,360),(82,300)]; p.fill(b1,PAPER,0,0); p.line(b1,w=6); p.line([(160,318),(160,378)],w=5); p.line([(98,324),(144,334)],w=3); p.line([(176,334),(222,324)],w=3); p.line([(98,342),(144,352)],w=3); p.line([(176,352),(222,342)],w=3)
    p.ell(122,396,28,11,w=5); p.ell(198,396,28,11,w=5); return p.out()
def letter(p,x,y,ch):
    q=[(x,y),(x+150,y),(x+150,y+190),(x,y+190),(x,y)]; p.fill(q,MINT,10,10); p.fill(q,PAPER,0,0); p.line(q)
    for a,b in {"A":[((x+52,y+92),(x+76,y+28)),((x+76,y+28),(x+100,y+92)),((x+60,y+70),(x+92,y+70))],"B":[((x+56,y+28),(x+56,y+92))]}[ch]: p.line([a,b],w=7)
    if ch=="B": p.line([(x+56,y+28)]+E(x+72,y+44,20,16,-90,90)+[(x+56,y+60)],w=7); p.line([(x+56,y+60)]+E(x+74,y+76,22,16,-90,90)+[(x+56,y+92)],w=7)
    for i in (122,144,166): p.line([(x+26,y+i),(x+(124 if i<160 else 90),y+i)],w=4)
def coins(p,x,y,n):
    for i in range(n):
        e=E(x,y-i*22,62,17); p.fill(e,MINT if i%2 else PAPER,0,0); p.line(e+[e[0]],w=5)
def offers(p): letter(p,20,50,"A"); letter(p,225,50,"B")
def stacks(p): coins(p,100,215,4); coins(p,280,215,8)
def house(p):
    b=[(60,120),(60,250),(250,250),(250,120)]; p.fill(b,PAPER,0,0); p.line(b); r=[(34,128),(155,26),(276,128),(34,128)]; p.fill(r,MINT,0,0); p.line(r); p.line([(130,250),(130,178),(180,178),(180,250)],w=5)
    p.ell(338,180,42,42,w=6); p.line([(338,154),(338,206)],w=5); p.line([(354,166),(326,166),(322,178),(354,186),(350,198),(322,198)],w=5)
def sign(p):
    q=[(40,30),(250,30),(250,250),(40,250),(40,30)]; p.fill(q,PAPER,0,0); p.line(q)
    for y in (72,104,136): p.line([(70,y),(218,y)],w=4)
    p.line([(70,208),(92,186),(98,212),(120,188),(130,210),(160,200),(196,204)],w=5); n=[(200,200),(212,166),(322,56),(346,80),(236,190),(200,200)]; p.fill(n,MINT,0,0); p.line(n)
def note(p):
    q=[(20,90),(340,90),(340,240),(20,240),(20,90)]; p.fill(q,MINT,12,12); p.fill(q,PAPER,0,0); p.line(q); p.ell(180,165,44,48,w=6); p.line([(48,118),(84,118)],w=5); p.line([(276,212),(312,212)],w=5)
def board(p):
    q=[(30,40),(340,40),(340,210),(30,210),(30,40)]; p.fill(q,PAPER,0,0); p.line(q); p.line([(110,210),(86,262)]); p.line([(260,210),(284,262)])
    p.ell(110,125,34,34,w=5); p.line([(144,125),(200,125)],w=5); h=[(270+42*math.cos(math.radians(a)),125+42*math.sin(math.radians(a))) for a in range(30,391,60)]; p.fill(h,MINT,0,0); p.line(h,w=5); p.line([(200,125),(232,125)],w=5)
def laptop(p):
    q=[(60,40),(320,40),(320,205),(60,205),(60,40)]; p.fill(q,PAPER,0,0); p.line(q); b=[(60,205),(320,205),(358,246),(22,246),(60,205)]; p.fill(b,MINT,0,0); p.line(b); p.ell(178,112,36,36,w=6); p.line([(204,138),(236,172)],w=8)
N=dict(offers=17,stacks=12,house=6,sign=6,note=4,board=7,laptop=4)
def sketch(name,g,seed): p=Pen(400,275,g,seed,N[name]); globals()[name](p); return p.out()
