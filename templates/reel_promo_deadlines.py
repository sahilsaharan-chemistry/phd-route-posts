"""Tracker ad A, no voice: where are your deadlines? Email, sticky note, my head... then one sheet. Example data only."""
from reel_silent import *
T=13.0; INK=NAVY; ST=(0,2.0,4.0); SH=6.2
def card(im,cx,cy,k,fn,ang=0):
    if k<=0: return
    lay=Image.new("RGBA",(900,320)); fn(ImageDraw.Draw(lay),lay)
    if ang: lay=lay.rotate(ang,resample=Image.BICUBIC)
    s=.6+.4*k; lay=lay.resize((int(900*s),int(320*s)),Image.LANCZOS)
    if k<1: lay.putalpha(lay.getchannel("A").point(lambda a:int(a*k)))
    im.alpha_composite(lay,(int(cx-lay.width/2),int(cy-lay.height/2)))
def mail(d,l):
    d.rounded_rectangle([20,30,880,290],34,fill="white",outline=INK,width=7); d.rounded_rectangle([60,85,250,235],14,fill=(206,226,255),outline=INK,width=7); d.line([(62,92),(155,168),(248,92)],fill=INK,width=7,joint="curve")
    d.text((290,76),"One is in an email.",font=F(56,"ExtraBold"),fill=INK); d.text((290,160),"2,314 unread",font=F(48,"ExtraBold"),fill=(230,60,60))
def note(d,l):
    d.rectangle([60,20,840,300],fill=(255,226,96),outline=INK,width=6); d.text((450,100),"One is on a sticky note.",font=K(66),fill=INK,anchor="mm"); d.text((450,210),"PhD deadline: 1st??",font=K(66),fill=(210,50,60),anchor="mm")
def head(d,l):
    d.rounded_rectangle([20,20,640,240],90,fill="white",outline=INK,width=7)
    for x,y,r in ((660,225,18),(690,262,11)): d.ellipse([x-r,y-r,x+r,y+r],fill="white",outline=INK,width=5)
    d.text((330,92),"One is in my head.",font=F(52,"ExtraBold"),fill=INK,anchor="mm"); d.text((330,170),"March... or May?",font=F(48,"ExtraBold"),fill=(120,70,200),anchor="mm")
    m=penguin(250); l.alpha_composite(m,(690,60))
RED,YEL,GRN=(226,62,62),(255,206,70),(40,160,100)
ROWS=(("University A","15 Jan",7,RED,"white"),("University B","29 Jan",21,YEL,INK),("University C","1 Mar",52,(236,241,248),INK),("University D","1 Dec","Sent",(208,240,220),(16,110,70)))
def sheet(im,t):
    q=ease((t-SH)/.45)
    if q<=0: return
    x0,y0,x1=60,int(470+900*(1-q)),1020; d=ImageDraw.Draw(im)
    d.rounded_rectangle([x0,y0,x1,y0+760],26,fill="white",outline=INK,width=7); d.rounded_rectangle([x0+4,y0+4,x1-4,y0+110],22,fill=(24,120,78)); d.rectangle([x0+4,y0+80,x1-4,y0+110],fill=(24,120,78))
    d.text((x0+36,y0+57),"PhD Application Tracker",font=F(50,"ExtraBold"),fill="white",anchor="lm")
    X=(x0+36,x0+450,x0+710)
    for a,b in zip(X,("Program","Deadline","Days left")): d.text((a,y0+160),b,font=F(40,"ExtraBold"),fill=(90,104,130),anchor="lm")
    for i,(n,dl,k,c,tc) in enumerate(ROWS):
        y=y0+200+i*128; d.line([(x0+8,y),(x1-8,y)],fill=(206,214,228),width=4); d.text((X[0],y+64),n,font=F(48,"ExtraBold"),fill=INK,anchor="lm"); d.text((X[1],y+64),dl,font=F(44,"Bold"),fill=INK,anchor="lm")
        if t>SH+.6+i*.3:
            b=[X[2]-6,y+16,x1-28,y+112]
            if i==0 and t>SH+1.8: g=int(6+5*math.sin(t*7)); b=[b[0]-g,b[1]-g/2,b[2]+g,b[3]+g/2]
            d.rounded_rectangle(b,18,fill=c,outline=INK,width=4); d.text(((X[2]-6+x1-28)/2,y+64),str(k),font=F(54,"ExtraBold"),fill=tc,anchor="mm")
    d.text((W/2,y0+738),"example data",font=F(28,"Bold"),fill=(120,132,154),anchor="mm")
def frame(t):
    im=Image.new("RGBA",(W,H),(196,236,216)); d=ImageDraw.Draw(im); s=t<SH
    a,b=("Where are your","PhD deadlines?") if s else ("All of them,","in one sheet.")
    for i,q in enumerate((a,b)): d.text((W/2,180+i*108),q,font=F(92,"ExtraBold"),fill=NAVY,anchor="ma")
    out=1-ease((t-(SH-.35))/.3)
    for k,(fn,cy,an) in enumerate(((mail,620,0),(note,960,-3),(head,1310,0))):
        v=1 if k==0 else ease((t-ST[k])/.35); card(im,W/2,cy,v*out,fn,an)
    sheet(im,t); d=ImageDraw.Draw(im)
    if t>SH+2.2:
        q=ease((t-SH-2.2)/.35); y=int(1275+50*(1-q)); d.rounded_rectangle([60,y,1020,y+230],44,fill=NAVY)
        d.text((W/2,y+72),"₹99. Comment TRACKER",font=F(66,"ExtraBold"),fill=(255,214,92),anchor="mm"); d.text((W/2,y+160),"or use the link in our bio",font=F(48,"ExtraBold"),fill="white",anchor="mm")
    d.text((W/2,1600),"@phd.route",font=F(38,"ExtraBold"),fill=NAVY,anchor="mm")
    return im
if __name__=="__main__": go(frame,T,[0,3.0,5.4,7.6,11])
