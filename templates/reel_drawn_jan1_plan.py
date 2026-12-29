"""Joke as a handwritten day plan, no voice: a PhD student's January 1."""
from reel_silent import *
T=13.0; INK=(30,36,60); ORG=(232,86,44); BLUE=(40,90,200)
BG=Image.new("RGBA",(W,H),(24,34,70)); d=ImageDraw.Draw(BG); random.seed(4)
for _ in range(90):
    x,y=random.randrange(W),random.randrange(H); r=random.choice((3,4,6)); d.ellipse([x-r,y-r,x+r,y+r],fill=random.choice(((255,214,92),(240,110,130),(90,200,190),(255,255,255))))
d.rounded_rectangle([62,182,1034,1510],26,fill=(12,18,42)); d.rounded_rectangle([50,168,1022,1496],26,fill=(255,252,242))
for y in range(520,1300,128): d.line([(80,y),(992,y)],fill=(206,220,240),width=3)
d.line([(268,400),(268,1470)],fill=(244,160,160),width=4)
for x in range(130,980,90): d.rounded_rectangle([x-9,132,x+9,214],9,fill=(190,196,210),outline=INK,width=3)
ROWS=[("8:00","New year, new me.",0),("8:05","Check last year's reaction.",1),("10:00","Start the thesis early.",0),("10:10","Choose the font.",1),("12:00","Reply to October emails.",0),("3:00","Lab, for five minutes.",0),("9:00","Still in the lab.",1)]
def frame(t):
    im=BG.copy(); d=ImageDraw.Draw(im)
    d.text((536,232),"My plan for January 1",font=K(84),fill=INK,anchor="ma"); d.line([(200+i*14,352+5*math.sin(i*.4)) for i in range(49)],fill=ORG,width=8)
    now=0
    for k,(h,s,j) in enumerate(ROWS):
        st=k*1.35-.9; u=max(0,min(1,(t-st)/.7))
        if u<=0: continue
        now=k; y=512+k*128; c=ORG if j else INK
        d.text((248,y),h,font=K(48),fill=BLUE,anchor="rs"); d.text((296,y),s[:max(1,int(len(s)*u+.5))],font=K(54),fill=c,anchor="ls")
    if t>9.3:
        q=ease((t-9.3)/.35); d.text((536,1420+int(30*(1-q))),"Same plan as last year.",font=K(66),fill=ORG,anchor="mm")
    m=penguin(230); m=m.rotate(5*math.sin(t*(9 if ROWS[now][2] else 3)),resample=Image.BICUBIC); im.alpha_composite(m,(820,1478 if t<9.3 else int(1478-abs(math.sin(t*6))*20))); d=ImageDraw.Draw(im)
    if t>10.3:
        d.rounded_rectangle([70,1540,770,1630],40,fill="white"); d.text((420,1585),"Send this to your lab mate",font=F(46,"ExtraBold"),fill=NAVY,anchor="mm")
    d.text((420,1690),"@phd.route",font=F(38,"ExtraBold"),fill="white",anchor="mm")
    return im
if __name__=="__main__": go(frame,T,[0,3,6,9,12.5])
