"""Everyday-chemistry reel on top of templates/reel3d.py. Fixes: true handedness (no mirror image),
double bonds drawn double, question title on the first frame, facts clear of the handle."""
import sys, json, os, math
T="/home/user/phd-route-posts/templates"; sys.path.insert(0,T)
import numpy as np, reel3d as R
from PIL import Image, ImageDraw, ImageFont
from rdkit import Chem
from rdkit.Chem import AllChem
W,H=R.W,R.H
def mol(smi):
    m=Chem.AddHs(Chem.MolFromSmiles(smi)); assert AllChem.EmbedMolecule(m,randomSeed=7)==0; AllChem.MMFFOptimizeMolecule(m)
    p=m.GetConformer().GetPositions(); p=p-p.mean(axis=0); _,_,vt=np.linalg.svd(p,full_matrices=False)
    if np.linalg.det(vt)<0: vt[2]*=-1          # rotation only, never a reflection
    p=p@vt.T
    k=Chem.Mol(m); Chem.Kekulize(k,clearAromaticFlags=True)
    b=[(x.GetBeginAtomIdx(),x.GetEndAtomIdx(),int(x.GetBondTypeAsDouble())) for x in k.GetBonds()]
    # self-check: chirality from the final coordinates must equal the SMILES
    c=m.GetConformer(); [c.SetAtomPosition(i,[float(v) for v in p[i]]) for i in range(len(p))]
    t=Chem.Mol(m); Chem.RemoveStereochemistry(t); Chem.AssignStereochemistryFrom3D(t)
    a=Chem.MolToInchi(Chem.RemoveHs(t)); w=Chem.MolToInchi(Chem.MolFromSmiles(smi)); assert a==w,(a,w); print("structure ok",a)
    return [(x.GetSymbol(),tuple(p[x.GetIdx()])) for x in m.GetAtoms()],b
R.get_mol=mol
def wrap(d,t,f,w):
    o,c=[], ""
    for q in t.split():
        n=(c+" "+q).strip()
        if d.textlength(n,font=f)<=w or not c:c=n
        else:o.append(c);c=q
    return o+[c]
def text(spec,t,total):
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay); d._image=lay
    kf=ImageFont.truetype(R.INTER+"Inter-Bold.otf",40); tf=ImageFont.truetype(R.ANTON,112); sf=ImageFont.truetype(R.INTER+"Inter-SemiBold.otf",46)
    k=spec["kicker"]; w=d.textlength(k,font=kf); d.rounded_rectangle([(W-w)/2-30,170,(W+w)/2+30,234],radius=32,fill=R.MINT+(255,)); d.text((W/2,202),k,font=kf,fill="white",anchor="mm")
    y=262
    for l in spec["title"].split("|"): d.text((W/2,y),l,font=tf,fill=R.TXT(1),anchor="ma"); y+=132
    if t>2.2: d.text((W/2,y+18),spec["subtitle"],font=sf,fill=R.ACC(R.ease((t-2.2)/.5)),anchor="ma")
    t0=spec['facts'][0][0]
    if t<t0+.3: prop(d,spec['prop'],t,1-R.ease((t-t0+.3)/.5))
    end=total-spec.get("endlen",4.2); ff=ImageFont.truetype(R.INTER+"Inter-Bold.otf",58); yy=1290; out=1-R.ease((t-end)/.35) if t>end else 1
    for (tt,tx) in spec["facts"]:
        if t<tt: continue
        a=R.ease((t-tt)/.45)*out; x=80+(1-a)*50
        ls=wrap(d,tx,ff,W-270); h=len(ls)*70+34
        d.rounded_rectangle([x,yy,W-80,yy+h],radius=26,fill=(255,255,255,int(245*a)),outline=R.NAVY+(int(255*a),),width=4); d.ellipse([x+26,yy+h/2-11,x+48,yy+h/2+11],fill=R.ACC(a))
        for j,l in enumerate(ls): d.text((x+72,yy+14+j*70),l,font=ff,fill=R.TXT(a))
        yy+=h+18
    if t>end:
        a=R.ease((t-end)/.5); qf=ImageFont.truetype(R.ANTON,104); A,B=spec["ask"]; big=ImageFont.truetype(R.INTER+"Inter-Bold.otf",42)
        for i,(s,c) in enumerate(((A,(20,100,205)),(B,(196,96,12)))):
            cx=290 if i==0 else 790; f=qf; 
            while d.textlength(s,font=f)>360: f=ImageFont.truetype(R.ANTON,f.size-4)
            d.rounded_rectangle([cx-205,1330,cx+205,1500],radius=36,fill=c+(int(255*a),)); d.text((cx,1415),s,font=f,fill=(255,255,255,int(255*a)),anchor="mm")
        d.text((W/2,1285),spec["askline"],font=big,fill=R.TXT(a),anchor="mm"); d.text((W/2,1415),"or",font=big,fill=R.TXT(a),anchor="mm"); d.text((W/2,1560),"One word in the comments",font=big,fill=R.ACC(a),anchor="mm")
    d.text((W/2,H-190),"@phd.route",font=ImageFont.truetype(R.INTER+"Inter-Bold.otf",36),fill=R.TXT(.8),anchor="mm")
    return lay
def prop(d,kind,t,a):
    c=lambda r,g,b:(r,g,b,int(255*a)); I=c(19,37,74)
    if kind=="chai":
        for i,x in enumerate((455,525,595)):
            pts=[(x+16*math.sin(y/22+t*4+i),1385-y) for y in range(0,100,4)]; d.line(pts,fill=c(150,165,190),width=9,joint="curve")
        d.arc([590,1430,720,1550],-90,90,fill=I,width=18)
        d.polygon([(380,1410),(670,1410),(635,1610),(415,1610)],fill=c(255,255,255),outline=I,width=7); d.polygon([(389,1440),(661,1440),(635,1602),(415,1602)],fill=c(190,120,62)); d.ellipse([340,1604,710,1644],fill=c(214,224,238),outline=I,width=6)
    if kind=="orange":
        s=1+.04*math.sin(t*5); d.ellipse([190,1370,450,1630],fill=c(245,142,30),outline=I,width=7); d.polygon([(320,1372),(385,1310),(430,1345)],fill=c(60,160,70),outline=I)
        for k in range(5):
            q=(t*1.2+k/5)%1; x=460+q*150; y=1470+(k-2)*20*q; d.ellipse([x-8,y-8,x+8,y+8],fill=c(250,190,60))
        rx,ry=115*s,140*s; d.line([(750,1440+ry-10),(740,1650)],fill=I,width=5); d.ellipse([750-rx,1430-ry,750+rx,1430+ry],fill=c(222,60,80),outline=I,width=7); d.ellipse([690,1345,725,1395],fill=c(255,190,200)); d.polygon([(750,1428+ry),(732,1455+ry),(768,1455+ry)],fill=c(222,60,80),outline=I)
    if kind=="grass":
        for k in range(24):
            x=130+k*36; h=120+45*math.sin(k*2.3); w=14*math.sin(t*2+k*.5); g=c(60+(k%3)*18,150+(k%4)*14,62)
            if t>1.2 and k<12: h=70
            d.polygon([(x-15,1640),(x+15,1640),(x+(4 if h!=70 else 12)+w*(h/160),1640-h),(x-(4 if h!=70 else 8)+w*(h/160),1640-h+(10 if h==70 else 0))],fill=g)
            if t>1.2 and k<12:
                q=min(1.,(t-1.2)/.7); yy=1540-150*q+190*q*q; d.line([(x+30*q,yy),(x+30*q+34,yy-22)],fill=g,width=11)
        d.rectangle([90,1636,990,1652],fill=c(120,82,48))
    if kind=="peanut":
        for i,(x,y,r) in enumerate(((330,1500,-18),(560,1450,12),(770,1530,-8))):
            y+=8*math.sin(t*6+i*2); L=Image.new("RGBA",(300,200),(0,0,0,0)); e=ImageDraw.Draw(L)
            for g,cc in ((0,I),(8,c(214,160,92))): e.ellipse([10+g,35+g,150-g,165-g],fill=cc); e.ellipse([130+g,25+g,290-g,175-g],fill=cc); e.rectangle([95,55+g,185,145-g],fill=cc)
            for u in range(40,270,38): e.line([(u,70),(u+10,95)],fill=c(170,115,58),width=6); e.line([(u+8,118),(u-2,138)],fill=c(170,115,58),width=6)
            L=L.rotate(r,expand=True,resample=Image.BICUBIC); d._image.alpha_composite(L,(int(x-L.width/2),int(y-L.height/2)))
        for i,x in enumerate((330,560,770)): d.line([(x+16*math.sin(y/22+t*4+i),1395-y) for y in range(0,90,4)],fill=c(150,165,190),width=9,joint="curve")
    if kind=="fire":
        for k,(cc,h,w) in enumerate(((c(236,98,30),300,150),(c(250,160,40),215,105),(c(255,224,120),125,58))):
            pts=[]
            for u in range(-20,21):
                q=u/20; y=h*(1-abs(q)**1.5)*(1+.10*math.sin(t*9+u*.7+k)); pts.append((540+q*w+14*math.sin(t*6+y/60)*(y/h),1580-y))
            d.polygon(pts+[(540+w,1590),(540-w,1590)],fill=cc)
        for x0,y0,x1,y1 in ((350,1640,720,1560),(360,1560,730,1640)): d.line([(x0,y0),(x1,y1)],fill=I,width=52); d.line([(x0+4,y0),(x1-4,y1)],fill=c(142,92,52),width=38)
    if kind=="turmeric":
        d.rounded_rectangle([250,1300,830,1640],radius=30,fill=c(255,255,255),outline=I,width=7)
        q=R.ease((t-1.6)/1.6); m=lambda a_,b_:int(a_+(b_-a_)*q); cc=c(m(244,196),m(186,46),m(30,38))
        for x,y,r in ((540,1470,105),(450,1440,62),(630,1510,72),(600,1400,46),(470,1540,44)): d.ellipse([x-r,y-r,x+r,y+r],fill=cc)
        if q<1:
            y=1290+min(1,t/1.6)*110; d.ellipse([505,y,575,y+70],fill=c(150,205,245),outline=I,width=4)
def frame(bg,atoms,bonds,t,total,spec,parts):
    img=bg.copy().convert("RGBA"); pos=np.array([a[1] for a in atoms]); ext=np.max(np.linalg.norm(pos,axis=1))+.6
    sc=330*spec.get("zoom",1.3)/ext; P=pos@R.rot(.5+t*.6,.3+.2*math.sin(t*.5)).T; f=9/(9-P[:,2]/ext*3)
    sx=W/2+P[:,0]*sc*f; sy=900-P[:,1]*sc*f            # y up: keeps the true handedness
    z0,z1=P[:,2].min(),P[:,2].max()+1e-6
    items=[(P[k,2],"a",k) for k in range(len(P))]+[((P[i,2]+P[j,2])/2-.01,"b",(i,j,o)) for i,j,o in bonds]; d=ImageDraw.Draw(img)
    for z,kind,x in sorted(items,key=lambda q:q[0]):
        q=(z-z0)/(z1-z0)
        if kind=="b":
            i,j,o=x; c=int(150-60*q); col=(c,c+10,min(255,c+40),255); L=max(1,math.hypot(sx[j]-sx[i],sy[j]-sy[i])); nx,ny=-(sy[j]-sy[i])/L,(sx[j]-sx[i])/L
            for off in ([0] if o==1 else [-9,9]): d.line([(sx[i]+nx*off,sy[i]+ny*off),(sx[j]+nx*off,sy[j]+ny*off)],fill=col,width=int((11 if o==1 else 8)+6*q))
        else:
            el=atoms[x][0]; r=int(R.RADII[el]*sc*f[x]*.6)+5; s=R.sphere_sprite(tuple(int(v*(.65+.35*q)) for v in R.COLORS[el]),max(6,r)); img.alpha_composite(s,(int(sx[x]-s.width/2),int(sy[x]-s.height/2)))
    img.alpha_composite(text(spec,t,total)); return img.convert("RGB")
R.render_frame=frame
if __name__=="__main__":
    spec=json.load(open(sys.argv[1]))
    if len(sys.argv)>3:
        R.LIGHT=True; R.COLORS["H"]=(196,205,220); a,b=mol(spec["molecule"]); bg=R.background(); n=6; sh=Image.new("RGB",(540*n,960))
        for i,t in enumerate([0,2.6,8,13,17,spec["seconds"]-.5]): sh.paste(frame(bg,a,b,t,spec["seconds"],spec,[]).resize((540,960)),(540*i,0))
        sh.save(sys.argv[2],quality=88)
    else: R.main(sys.argv[1],sys.argv[2])
