"""Four chemists, "Are you home for dinner?", no voice. Same layout as reel_relatable_four_chemists.py."""
import reel_relatable_four_chemists as B
from reel_silent import *
INK=NAVY; C=B.COL
B.Q=("Are you home","for dinner?")
B.SAYS=(("After the","column."),("48 samples","left."),("The laser just","warmed up."),("Already home.","Still running."))
def column(d,x,y,u,t):
    d.rounded_rectangle([x-46,y-125,x+46,y+75],12,fill=(248,248,244),outline=INK,width=6)
    d.rectangle([x-40,y-95,x+40,y-72],fill=(205,228,250)); d.rectangle([x-40,y-72,x+40,y+69],fill=(238,234,222))
    f=.5*u  # half run
    for b,c,h in ((.62,(240,180,40),18),(.30,(130,80,200),20),(.02,(22,150,120),16)):
        yy=y-62+120*(b*.9*(.4+f*1.2)); d.rectangle([x-40,yy,x+40,yy+h],fill=c)
    d.polygon([(x-14,y+75),(x+14,y+75),(x+5,y+100),(x-5,y+100)],fill=(248,248,244),outline=INK); d.rectangle([x-24,y+80,x+24,y+88],fill=INK)
    v=(t*.9)%1; d.ellipse([x-5,y+100+v*14,x+5,y+112+v*14],fill=(240,180,40))
    for k in range(5):
        X=x-160+k*22 if k<3 else x+70+(k-3)*22; d.rounded_rectangle([X-8,y+40,X+8,y+118],7,fill=(232,240,250),outline=INK,width=3)
    d.rounded_rectangle([x-20,y+116,x+20,y+140],6,fill=(232,240,250),outline=INK,width=3)
def tray(d,x,y,u,t):
    d.rounded_rectangle([x-178,y-112,x+178,y+118],18,fill=(222,230,242),outline=INK,width=6)
    for k in range(48):
        X=x-154+(k%8)*44; Y=y-86+(k//8)*36; on=k<48*u
        d.ellipse([X-14,Y-14,X+14,Y+14],fill=C[1] if on else (246,249,253),outline=INK,width=3)
def laser(d,x,y,u,t):
    d.rounded_rectangle([x-175,y+10,x-60,y+75],10,fill=(70,78,96),outline=INK,width=5); d.rectangle([x-60,y+30,x-46,y+55],fill=C[2])
    e=x-46+int(215*u); d.line([(x-46,y+42),(e,y+42)],fill=(255,170,140),width=16); d.line([(x-46,y+42),(e,y+42)],fill=(230,40,40),width=7)
    if u>=1:
        r=16+4*math.sin(t*12); d.ellipse([e-r,y+42-r,e+r,y+42+r],fill=(255,90,60))
    cx,cy=x+20,y-55; d.ellipse([cx-58,cy-58,cx+58,cy+58],fill="white",outline=INK,width=6)
    for k in range(12): a=k*math.tau/12; d.line([(cx+46*math.sin(a),cy-46*math.cos(a)),(cx+52*math.sin(a),cy-52*math.cos(a))],fill=INK,width=3)
    a=math.tau*8/12; d.line([(cx,cy),(cx+28*math.sin(a),cy-28*math.cos(a))],fill=INK,width=7); d.line([(cx,cy),(cx,cy-42)],fill=INK,width=5)  # 8 o'clock
    d.text((cx+72,cy),"8 PM",font=F(34,"ExtraBold"),fill=INK,anchor="lm")
def sofa(d,x,y,u,t):
    d.rounded_rectangle([x-160,y-70,x+160,y+80],36,fill=(168,128,226),outline=INK,width=6)
    d.rounded_rectangle([x-180,y-10,x-120,y+100],26,fill=(150,108,214),outline=INK,width=6); d.rounded_rectangle([x+120,y-10,x+180,y+100],26,fill=(150,108,214),outline=INK,width=6)
    d.rounded_rectangle([x-122,y+30,x+122,y+100],16,fill=(188,152,238),outline=INK,width=6)
    d.rounded_rectangle([x-74,y-72,x+74,y+30],10,fill=(38,42,54),outline=INK,width=5); d.polygon([(x-92,y+48),(x+92,y+48),(x+74,y+30),(x-74,y+30)],fill=(150,158,172),outline=INK)
    d.rounded_rectangle([x-56,y-8,x+56,y+12],10,outline="white",width=3); d.rounded_rectangle([x-52,y-4,x-52+int(104*.62*max(.1,u)),y+8],6,fill=(190,150,250))
    d.text((x,y-38),"running"+"."*(int(t*3)%4),font=F(24,"ExtraBold"),fill="white",anchor="mm")
B.ART=(column,tray,laser,sofa)
if __name__=="__main__": go(B.frame,B.T,[0,3.4,5.6,7.8,12])
