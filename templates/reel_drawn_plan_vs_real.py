"""One idea, one drawing, no voice: the PhD you plan and the PhD you get."""
from reel_silent import *
T=12.0; INK=(30,32,40); TEAL=(12,140,130); ORG=(236,96,48)
BG=Image.new("RGBA",(W,H),(255,252,244)); d=ImageDraw.Draw(BG)
for y in range(60,H,60):
    for x in range(60,W,60): d.ellipse([x-2,y-2,x+2,y+2],fill=(222,216,200))
def smooth(p,n=40):
    o=[]; p=[p[0]]+p+[p[-1]]
    for i in range(1,len(p)-2):
        a,b,c,e=p[i-1:i+3]
        for k in range(n):
            u=k/n; o.append(tuple(.5*(2*b[j]+(c[j]-a[j])*u+(2*a[j]-5*b[j]+4*c[j]-e[j])*u*u+(3*b[j]-a[j]-3*c[j]+e[j])*u**3) for j in (0,1)))
    return o+[p[-1]]
PLAN=[(150+780*i/80,640+3*math.sin(i*.5)) for i in range(81)]
REAL=smooth([(150,1400),(300,1330),(400,1180),(290,1060),(190,1160),(330,1290),(520,1330),(640,1200),(560,1050),(470,1120),(600,1240),(780,1330),(880,1200),(800,1060),(900,980),(935,960)])
STOPS=[(.27,(300,985),"idea fails"),(.40,(420,1410),"new idea"),(.63,(590,975),"machine breaks"),(.76,(790,1410),"paper rejected")]
def flag(d,x,y):
    d.line([(x,y),(x,y-110)],fill=INK,width=8); d.polygon([(x,y-110),(x+76,y-84),(x,y-58)],fill=(255,206,70),outline=INK)
    d.line([(x,y-110),(x+76,y-84),(x,y-58)],fill=INK,width=6)
def path(d,pts,u,col):
    n=max(2,int(len(pts)*u)); d.line(pts[:n],fill=col,width=15,joint="curve")
    for x,y in (pts[0],pts[n-1]): d.ellipse([x-8,y-8,x+8,y+8],fill=col)
    return pts[n-1]
def hl(d,box,c): d.rounded_rectangle(box,34,fill=c)
def frame(t):
    im=BG.copy(); d=ImageDraw.Draw(im)
    d.text((W/2,170),"Two roads to a PhD",font=K(100),fill=INK,anchor="ma")
    d.line([(190+i*14,322+7*math.sin(i*.35)) for i in range(51)],fill=ORG,width=9)
    hl(d,(90,420,520,510),(196,238,230)); d.text((305,465),"The one you plan",font=K(48),fill=INK,anchor="mm")
    flag(d,935,632); h=path(d,PLAN,max(.4,ease((t+.7)/1.5)),TEAL); d.text((150,664),"start",font=K(42),fill=INK,anchor="ma"); d.text((935,664),"degree",font=K(42),fill=INK,anchor="ma")
    v=max(0,min(1,(t-1.4)/6.8))
    if t>1.0:
        hl(d,(90,800,520,890),(255,220,200)); d.text((305,845),"The one you get",font=K(48),fill=INK,anchor="mm")
        flag(d,935,952); d.text((150,1424),"start",font=K(42),fill=INK,anchor="ma"); d.text((990,985),"degree",font=K(42),fill=INK,anchor="ma")
        if v>0: h=path(d,REAL,v,ORG)
        for a,(x,y),s in STOPS:
            if v>=a: d.text((x,y),s,font=K(46),fill=(40,90,200),anchor="mm")
    if t>1.0:
        q=REAL[0] if v<=0 else h
        m=penguin(120)
        if v<1: m=m.rotate(6*math.sin(t*12),resample=Image.BICUBIC)
        im.alpha_composite(m,(int(q[0]-m.width/2) if v<1 else 790,int(q[1]-112) if v<1 else 850)); d=ImageDraw.Draw(im)
    if t>8.8:
        d.text((W/2,1550),"Both end at the same flag.",font=K(62),fill=INK,anchor="mm")
        d.text((W/2,1630),"Save this for a bad week.",font=K(48),fill=ORG,anchor="mm")
    d.text((W/2,1715),"@phd.route",font=F(36,"ExtraBold"),fill=INK,anchor="mm")
    return im
if __name__=="__main__": go(frame,T,[0,3.2,5.2,7.2,11])
