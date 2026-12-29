"""Relatable one-liner, no voice: 'My experiment finally worked. Now I have to do it two more times.'"""
from reel_silent import *
T=9.0
BG=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(BG)
for y in range(H):
    q=y/H; d.line([(0,y),(W,y)],fill=(int(44+24*q),int(78+26*q),int(138+30*q),255))
d.rectangle([0,1330,W,H],fill=(196,140,92)); d.rectangle([0,1330,W,1350],fill=(160,108,66))
# shelf with flasks
d.rectangle([60,748,1020,764],fill=(30,50,96))
for x,c in ((130,(90,200,190)),(260,(250,180,70)),(850,(240,110,130)),(960,(120,160,250))):
    d.polygon([(x-14,648),(x+14,648),(x+14,684),(x+46,748),(x-46,748),(x-14,684)],fill=(210,222,240)); d.polygon([(x-28,718),(x+28,718),(x+42,746),(x-42,746)],fill=c)
# laptop
d.rounded_rectangle([90,790,770,1270],24,fill=(38,42,54)); d.rounded_rectangle([114,814,746,1246],8,fill="white")
d.polygon([(60,1330),(800,1330),(770,1270),(90,1270)],fill=(150,158,172)); d.rounded_rectangle([40,1328,820,1356],12,fill=(112,120,134))
G=(170,870,720,1170)
def curve(k,x):
    if k==0: return .06+.86*math.exp(-((x-.5)/.055)**2)+.25*math.exp(-((x-.25)/.04)**2)
    if k==1: return .06+.012*math.sin(x*60)
    return .12+.30*abs(math.sin(x*23)+.6*math.sin(x*51+1))*(.5+x)
COL=((20,150,110),(230,70,70),(240,140,30)); ST=(0.0,3.2,5.4)
def frame(t):
    im=BG.copy(); d=ImageDraw.Draw(im)
    k=max(i for i in range(3) if t>=ST[i]); u=1 if k==0 and t<.01 else ease((t-ST[k])/1.1)
    if k==0: u=max(u,.55)
    x0,y0,x1,y1=G
    d.text((x0,826),f"Run {k+1}",font=F(36,"ExtraBold"),fill=COL[k])
    d.line([(x0,y0),(x0,y1),(x1,y1)],fill=NAVY,width=5)
    n=int(220*u); pts=[(x0+4+(x1-x0-8)*i/220,y1-6-(y1-y0-20)*min(1,curve(k,i/220))) for i in range(n+1)]
    if len(pts)>1: d.line(pts,fill=COL[k],width=8,joint="curve")
    if u>=1: d.text((x1,826),("Beautiful.","Nothing.","What is this?")[k],font=F(36,"ExtraBold"),fill=COL[k],anchor="ra")
    d.text(((x0+x1)/2,1188),"time",font=F(28),fill=(90,100,120),anchor="ma")
    # words
    d.text((W/2,185),"My experiment",font=F(84,"ExtraBold"),fill="white",anchor="ma"); d.text((W/2,285),"finally worked.",font=F(84,"ExtraBold"),fill="white",anchor="ma")
    if t>1.7:
        q=ease((t-1.7)/.35); lay=Image.new("RGBA",(W,230)); e=ImageDraw.Draw(lay)
        e.text((W/2,8),"Now I have to do it",font=F(78,"ExtraBold"),fill=(255,214,92),anchor="ma"); e.text((W/2,106),"two more times.",font=F(78,"ExtraBold"),fill=(255,214,92),anchor="ma")
        if q<1: lay.putalpha(lay.getchannel("A").point(lambda a:int(a*q)))
        im.alpha_composite(lay,(0,int(410+30*(1-q))))
    m=penguin(400); s=t-ST[k]-1.0
    if k and s>0: m=m.rotate(7*math.sin(s*24)*math.exp(-2.2*s),resample=Image.BICUBIC)
    hop=-abs(math.sin(t*7))*26 if k==0 else 0
    px,py=770,int(1010+hop); im.alpha_composite(m,(px,py)); d=ImageDraw.Draw(im)
    if k:
        for j in range(3):
            v=(t*1.3+j/3)%1; X,Y=px+4-j*16,py+60+v*110; d.ellipse([X-9,Y-13,X+9,Y+13],fill=(110,190,255),outline=NAVY,width=3)
    if t>6.9:
        d.rounded_rectangle([110,1440,970,1540],40,fill="white"); d.text((W/2,1490),"Send this to your lab mate",font=F(48,"ExtraBold"),fill=NAVY,anchor="mm")
    d.text((W/2,1600),"@phd.route",font=F(38,"ExtraBold"),fill=NAVY,anchor="mm")
    return im
if __name__=="__main__": go(frame,T,[0,2.4,4.6,6.7,8.5])
