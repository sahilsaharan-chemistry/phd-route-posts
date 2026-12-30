"""Two kinds of chemist, A or B, no voice: split screen, three rounds (label, notes, glassware), then a vote."""
import sys; sys.path.insert(0,"/home/user/phd-route-posts/templates")
from reel_silent import *
T=12.5; INK=NAVY; CA=(36,107,230); CB=(236,96,48); ST=(0,3.2,6.4); END=9.6
ROUNDS=(("THE LABEL",("Name, date,","page 32."),("Clear","stuff 2.")),("THE NOTES",("2.003 g,","10:42."),("Added","some.")),("THE GLASSWARE",("Washed and","put away."),("Soaking since","Monday.")))
def flask(d,x,y,s,liq=None,out=INK,level=.5,wob=0):
    p=[(x-26*s,y-150*s),(x+26*s,y-150*s),(x+26*s,y-60*s),(x+110*s,y+100*s),(x-110*s,y+100*s),(x-26*s,y-60*s)]
    d.polygon(p,fill=(244,249,255))
    if liq:
        yl=y+100*s-160*s*level; hw=26*s+(yl-(y-60*s))/(160*s)*84*s
        d.polygon([(x-hw,yl+wob),(x+hw,yl-wob),(x+108*s,y+98*s),(x-108*s,y+98*s)],fill=liq)
    d.line(p+[p[0]],fill=out,width=int(8*s),joint="curve"); d.rounded_rectangle([x-36*s,y-164*s,x+36*s,y-144*s],8,fill="white",outline=out,width=int(6*s))
def a_label(d,x,y,u,t):
    flask(d,x,y,1.15,(120,190,250)); d.rounded_rectangle([x-84,y-8,x+84,y+92],8,fill="white",outline=INK,width=4)
    for i,s in enumerate(("A. Chemist","4 Jan 2027","p. 32")): 
        if u>i/3: d.text((x,y+14+i*29),s,font=F(24,"ExtraBold"),fill=INK,anchor="mm")
def b_label(d,x,y,u,t):
    flask(d,x,y,1.15,(200,226,240),wob=5*math.sin(t*5)); lay=Image.new("RGBA",(230,90)); e=ImageDraw.Draw(lay); e.rectangle([4,8,226,82],fill=(250,226,130),outline=INK,width=4)
    e.text((115,46),"clear stuff 2",font=K(36),fill=INK,anchor="mm"); return lay.rotate(8,expand=True,resample=Image.BICUBIC),(x-118,y-10)
def book(d,x,y): 
    d.rounded_rectangle([x-150,y-130,x+150,y+130],14,fill=(255,253,244),outline=INK,width=6); d.rectangle([x-150,y-124,x-122,y+124],fill=(190,200,216))
def a_notes(d,x,y,u,t):
    book(d,x,y); L=("10:42  acid, 2.003 g","10:47  water, 50 mL","10:55  25.1 °C","11:20  clear")
    for i in range(4):
        Y=y-84+i*56; d.line([(x-108,Y+24),(x+132,Y+24)],fill=(196,208,224),width=3)
        if u*4>i: d.text((x-106,Y),L[i],font=F(24,"Bold"),fill=INK,anchor="lm")
def b_notes(d,x,y,u,t):
    book(d,x,y)
    for i in range(4): d.line([(x-108,y-60+i*56),(x+132,y-60+i*56)],fill=(196,208,224),width=3)
    d.ellipse([x+36,y+40,x+116,y+120],outline=(176,128,84),width=9); d.text((x-104,y-62),"added some",font=K(42),fill=INK,anchor="lm")
    if u>.6: d.text((x-104,y-4),"it went pink?",font=K(36),fill=(200,60,90),anchor="lm")
def a_glass(d,x,y,u,t):
    d.rectangle([x-170,y+108,x+170,y+126],fill=(196,150,96),outline=INK,width=4)
    for k in range(3): 
        X=x-108+k*108; flask(d,X,y+50,.52)
        if u>k/3:
            r=16*abs(math.sin(t*4+k))+4; Y=y-60; d.polygon([(X+34,Y-r),(X+34+r*.25,Y-r*.25),(X+34+r,Y),(X+34+r*.25,Y+r*.25),(X+34,Y+r),(X+34-r*.25,Y+r*.25),(X+34-r,Y),(X+34-r*.25,Y-r*.25)],fill=(255,200,40))
def b_glass(d,x,y,u,t):
    for k,(dx,an) in enumerate(((-90,-1),(0,1),(86,-1))): flask(d,x+dx,y-6-10*k%14,.62,(186,160,110),level=.3)
    d.rounded_rectangle([x-172,y+10,x+172,y+128],20,fill=(168,196,214),outline=INK,width=6)
    for k in range(11):
        X=x-150+k*30; r=13+4*math.sin(t*3+k*1.7); d.ellipse([X-r,y+4-r,X+r,y+4+r],fill="white",outline=(150,176,200),width=2)
    d.text((x,y+76),"do not touch",font=K(40),fill=INK,anchor="mm")
ART=((a_label,b_label),(a_notes,b_notes),(a_glass,b_glass))
PEN=penguin(385); PEN=PEN.crop(PEN.getbbox())
def frame(t):
    im=Image.new("RGBA",(W,H),(255,214,92)); d=ImageDraw.Draw(im)
    d.text((W/2,150),"Two kinds of chemist",font=F(90,"ExtraBold"),fill=NAVY,anchor="ma")
    k=max(i for i in range(3) if t>=ST[i]); v=t-ST[k]; end=t>END
    u=1 if (k==0 and v<.02) else min(1,v/.9)
    if k==0: u=max(u,.67)
    d.rounded_rectangle([240,278,840,378],50,fill=NAVY); d.text((W/2,328),ROUNDS[k][0],font=F(62,"ExtraBold"),fill="white",anchor="mm")
    for s,(x0,x1,c,l) in enumerate(((40,530,CA,"A"),(550,1040,CB,"B"))):
        cx=(x0+x1)//2; late=v>(.0 if s==0 else .9) or (k==0)
        d.rounded_rectangle([x0,402,x1,1170],36,fill="white",outline=NAVY,width=7); d.rounded_rectangle([x0+4,406,x1-4,524],32,fill=c); d.rectangle([x0+4,490,x1-4,524],fill=c)
        d.text((cx,464),l,font=F(100,"ExtraBold"),fill="white",anchor="mm")
        if late:
            r=ART[k][s](d,cx,745,u if s==0 or k==0 else min(1,(v-.9)/.9),t)
            if r: im.alpha_composite(r[0],r[1]); d=ImageDraw.Draw(im)
            for i,q in enumerate(ROUNDS[k][1+s]): d.text((cx,970+i*82),q,font=F(64,"ExtraBold"),fill=NAVY,anchor="ma")
        else: d.text((cx,790),"?",font=F(200,"ExtraBold"),fill=(214,222,234),anchor="mm")
    m=PEN; hop=int(abs(math.sin(t*(7 if end else 3)))*16); im.alpha_composite(m,(40,1590-m.height-hop)); d=ImageDraw.Draw(im)
    X=40+m.width+(1040-40-m.width)//2
    if not end:
        for i,q in enumerate(("Pick one","per round.")): d.text((X,1290+i*112),q,font=F(104,"ExtraBold"),fill=NAVY,anchor="mm")
    else:
        q=ease((t-END)/.3); y=int(1220+40*(1-q)); d.rounded_rectangle([X-300,y,X+300,y+250],50,fill=NAVY)
        d.text((X,y+82),"A or B?",font=F(112,"ExtraBold"),fill="white",anchor="mm"); d.text((X,y+186),"Be honest.",font=F(80,"ExtraBold"),fill=(255,214,92),anchor="mm")
    d.text((X,1548),"@phd.route",font=F(50,"ExtraBold"),fill=NAVY,anchor="mm")
    return im
if __name__=="__main__": go(frame,T,[0,3.0,5.8,9,12])
