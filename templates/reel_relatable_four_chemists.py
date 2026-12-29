"""Four chemists, one question, no voice. Change Q, NAMES, SAYS and the four small drawings for the next one."""
from reel_silent import *
T=12.5; INK=NAVY
Q=("How do you know","the reaction is done?")
NAMES=("ORGANIC","ANALYTICAL","PHYSICAL","COMPUTATIONAL")
SAYS=(("The TLC","says so."),("Let me run","blank number 5."),("The fit is almost","a straight line."),("Still running.","Day 12."))
COL=((22,150,120),(36,107,230),(236,96,48),(130,80,200)); BOX=[(50,430,530,960),(550,430,1030,960),(50,985,530,1515),(550,985,1030,1515)]
def tlc(d,x,y,u,t):
    d.rectangle([x-75,y-115,x+75,y+115],fill=(250,250,246),outline=INK,width=6); d.line([(x-60,y+85),(x+60,y+85)],fill=(150,155,170),width=3); d.line([(x-60,y-88),(x+60,y-88)],fill=(150,155,170),width=3)
    for dx,r in ((-32,(.75,)),(32,(.28,))):
        for f in r: yy=y+85-170*f*u; d.ellipse([x+dx-15,yy-20,x+dx+15,yy+20],fill=(120,80,170) if dx<0 else (22,150,120))
def vials(d,x,y,u,t):
    n=max(1,math.ceil(5*u))
    for i in range(n):
        X=x-152+i*76; d.rounded_rectangle([X-26,y-50,X+26,y+80],10,fill=(232,240,250),outline=INK,width=5); d.rectangle([X-20,y+5,X+20,y+72],fill=(190,220,250)); d.rectangle([X-20,y-78,X+20,y-50],fill=COL[1],outline=INK,width=4)
        d.text((X,y+38),str(i+1),font=F(34,"ExtraBold"),fill=INK,anchor="mm")
def fit(d,x,y,u,t):
    d.line([(x-140,y-110),(x-140,y+100),(x+150,y+100)],fill=INK,width=6)
    P_=[(-110,72),(-65,50),(-20,8),(25,-12),(70,-46),(112,-72)]
    for i,(a,b) in enumerate(P_):
        if u*6>i: d.ellipse([x+a-11,y+b-11,x+a+11,y+b+11],fill=COL[2],outline=INK,width=3)
    if u>.9: d.line([(x-128,y+84),(x+132,y-88)],fill=INK,width=5)
    if u>=1:
        X,Y=x+95,y+58; d.ellipse([X-11,Y-11,X+11,Y+11],fill=(230,60,60),outline=INK,width=3); d.text((X,Y-22),"ignore",font=F(28,"ExtraBold"),fill=(230,60,60),anchor="mb")
def comp(d,x,y,u,t):
    d.rounded_rectangle([x-150,y-105,x+150,y+75],14,fill=(38,42,54),outline=INK,width=5); d.polygon([(x-190,y+110),(x+190,y+110),(x+150,y+75),(x-150,y+75)],fill=(150,158,172),outline=INK)
    d.rounded_rectangle([x-115,y-10,x+115,y+26],18,outline="white",width=4); d.rounded_rectangle([x-107,y-2,x-107+int(206*.62*max(.1,u)),y+18],10,fill=(190,150,250))
    d.text((x,y-52),"Step 4,211"+"."*(int(t*3)%4),font=F(32,"ExtraBold"),fill="white",anchor="mm")
ART=(tlc,vials,fit,comp)
def frame(t):
    im=Image.new("RGBA",(W,H),(196,226,250)); d=ImageDraw.Draw(im)
    for i,s in enumerate(Q): d.text((W/2,180+i*104),s,font=F(80,"ExtraBold"),fill=NAVY,anchor="ma")
    for k,(x0,y0,x1,y1) in enumerate(BOX):
        st=k*2.1; on=t>=st or k==0; cx=(x0+x1)//2
        d.rounded_rectangle([x0,y0,x1,y1],30,fill="white" if on else (222,238,252),outline=NAVY,width=6)
        d.rounded_rectangle([x0+3,y0+3,x1-3,y0+80],27,fill=COL[k] if on else (150,176,206)); d.rectangle([x0+3,y0+50,x1-3,y0+80],fill=COL[k] if on else (150,176,206))
        d.text((cx,y0+42),NAMES[k],font=F(42,"ExtraBold"),fill="white",anchor="mm")
        if not on: d.text((cx,y0+300),"?",font=F(150,"ExtraBold"),fill=(150,176,206),anchor="mm"); continue
        u=max(.5 if k==0 else 0,min(1,(t-st)/1.0)); ART[k](d,cx,y0+222,u,t)
        if t-st>.7 or (k==0):
            for i,s in enumerate(SAYS[k]): d.text((cx,y0+392+i*56),s,font=F(46,"ExtraBold"),fill=NAVY,anchor="ma")
    if t>8.9:
        q=ease((t-8.9)/.3); d.rounded_rectangle([90,1545+int(40*(1-q)),800,1640+int(40*(1-q))],42,fill=NAVY); d.text((445,1592+int(40*(1-q))),"Which one are you?",font=F(56,"ExtraBold"),fill="white",anchor="mm")
        m=penguin(180); im.alpha_composite(m,(845,int(1530-abs(math.sin(t*6))*16))); d=ImageDraw.Draw(im)
    d.text((445,1695),"@phd.route",font=F(38,"ExtraBold"),fill=NAVY,anchor="mm")
    return im
if __name__=="__main__": go(frame,T,[0,3.4,5.6,7.8,12])
