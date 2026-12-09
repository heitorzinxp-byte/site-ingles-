import math, subprocess, wave, random, numpy as np
from PIL import Image, ImageDraw, ImageFont
import estilo as E
import sys; sys.path.insert(0,'/home/user/site-ingles-/ballet/rig')
from rig import Rig
import numpy as np
from props import caixa, palco
from vistas_sheet import vistas_foxy, vistas_ballora, mirror
E.FS=0.4; FPS=30; DUR=49.5; CARD=45.0
Bg=palco(); W,H=Bg.size; NE=Image.NEAREST

def decor(bg):
    """Cortinas de veludo com pregas, sanefa recortada com franja dourada e luzes de rampa (melhora do cenário)."""
    bg=bg.convert("RGBA"); d=ImageDraw.Draw(bg); Wb,Hb=bg.size; x0,x1=30,510; yt=107
    for side in(0,1):
        for i in range(34):
            xx=(x0+i*2) if side==0 else (x1-i*2-2); depth=560-int(i*5.5)+int(10*math.sin(i*.7)); sh=int(60+50*(0.5+0.5*math.sin(i*.9+(0 if side==0 else 2))))
            d.rectangle([xx,yt,xx+2,yt+depth],fill=(sh+40,12,22+sh//6,255))
        for i in range(0,34,4):
            xx=(x0+i*2) if side==0 else (x1-i*2-2); d.line([xx,yt,xx,yt+470-i*4],fill=(255,150,150,40),width=1)
    d.rectangle([x0,yt,x1,yt+22],fill=(110,14,30,255)); d.rectangle([x0,yt+20,x1,yt+23],fill=(224,168,40,255))
    for i in range((x1-x0)//24+1):
        cx=x0+12+i*24; d.pieslice([cx-12,yt+10,cx+12,yt+40],0,180,fill=(150,20,40,255),outline=(224,168,40,255)); d.line([cx,yt+28,cx,yt+34],fill=(224,168,40,255),width=2)
    for xs in range(x0+14,x1,40):    # luzes de rampa
        d.rectangle([xs-8,744,xs+8,752],fill=(70,50,40,255)); d.pieslice([xs-8,738,xs+8,758],180,360,fill=(255,214,120,255))
    return bg
Bg=decor(Bg)
FP="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; F=lambda n: ImageFont.truetype(FP,n)
cl=lambda x,a=0,b=1:max(a,min(b,x)); ease=lambda x:(lambda y:y*y*(3-2*y))(cl(x)); pr=lambda t,a,b:cl((t-a)/(b-a))
# ---------- sprites
# ---------- RIG: Foxy e Ballora articuladas (ballet/rig). Casaco/faixa são variantes pintadas das peças.
RF=Rig("foxy"); RB=Rig("ballora"); JB=[False,False]; TT=[0.0]; _fx={}
def _paint(im,region,col):
    a=np.array(im); Hh,Ww=a.shape[:2]; m=Image.new("L",(Ww,Hh),0); region(ImageDraw.Draw(m)); m=np.array(m)>0
    isd=(abs(a[...,0].astype(int)-18)<12)&(abs(a[...,1].astype(int)-10)<12)&(abs(a[...,2].astype(int)-8)<12); sel=m&(a[...,3]>0)&~isd
    lum=a[...,:3].mean(axis=2)/255
    for c in range(3): a[...,c]=np.where(sel,np.clip(col[c]*(0.5+0.65*lum),0,255),a[...,c])
    return Image.fromarray(a.astype(np.uint8),"RGBA")
def _g2s(part,var,g,gp):
    pv=RF.P[part].get("pivots",{}).get(var) or RF.P[part]["pivot"]; return (pv[0]+(g[0]-gp[0])*E.FS,pv[1]+(g[1]-gp[1])*E.FS)
def _dress_rig():
    cx,hy=250,150
    im=RF.img["torso"]["base"]; gp=(250,400); poly=[_g2s("torso","base",p,gp) for p in[(cx-74,232),(cx+74,232),(cx+66,352),(cx-66,352)]]
    j=_paint(im,lambda d:d.polygon(poly),(206,38,44)); d=ImageDraw.Draw(j); z0=_g2s("torso","base",(cx,236),gp); z1=_g2s("torso","base",(cx,350),gp); d.line([z0,z1],fill=(250,250,250,255),width=1)
    for sg in(-1,1): d.line([z0,_g2s("torso","base",(cx+sg*26,250),gp)],fill=(250,250,250,255),width=1)
    RF.img["torso"]["jacket"]=j
    for n,sg in(("L",-1),("R",1)): RF.img["uarm"+n]["jacket"]=_paint(RF.img["uarm"+n]["base"],lambda d:d.rectangle([0,0,999,999]),(206,38,44))
    for v,im in list(RF.img["head"].items()):
        gp=(250,228); y0=_g2s("head",v,(0,hy-52),gp)[1]; y1=_g2s("head",v,(0,hy-34),gp)[1]
        b=_paint(im,lambda d:d.rectangle([0,y0,999,y1]),(250,250,252)); dd=ImageDraw.Draw(b); c=_g2s("head",v,(cx,hy-43),gp); dd.ellipse([c[0]-2.5,c[1]-2.5,c[0]+2.5,c[1]+2.5],fill=(214,36,48,255))
        RF.img["head"][v+"_band"]=b
        if v+"_band" not in RF.P["head"]["files"]: RF.P["head"]["files"][v+"_band"]=RF.P["head"]["files"][v]
    for n in("torso","uarmL","uarmR"): RF.P[n]["files"]["jacket"]=RF.P[n]["files"]["base"]
_dress_rig()
def fpose(arms,t,expr="wide",jacket=None,band=None):
    s_=math.sin; b=s_(t*3.1); p={'root':(150,170),'ground':258,'tail':7*s_(t*3.4),'head':2.5*s_(t*2.1)+1.5*b,'rootang':.8*s_(t*2.0)}
    jk=JB[0] if jacket is None else jacket; bd=JB[1] if band is None else band
    p['var']={'head':expr+("_band" if bd else ""),'torso':"jacket" if jk else "base",'uarmL':"jacket" if jk else "base",'uarmR':"jacket" if jk else "base",'handL':"fist",'handR':"fist"}
    if arms=="up": a=96+10*s_(t*8); p.update(uarmL=a,uarmR=-a,farmL=24*s_(t*9),farmR=-24*s_(t*9+1)); p['var'].update(handL="open",handR="open"); p['uarmL']=a; 
    elif arms=="hip": p.update(uarmL=40,farmL=-108,uarmR=-40,farmR=108)
    else: p.update(uarmL=7+3*b,uarmR=-7-3*b,farmL=5,farmR=-5)
    return p
def FX(expr="wide",arms="down",noarms=False): return RF.render(fpose(arms,TT[0],expr),(300,260))
def bpose(t,mode="idle",head="serene"):
    s_=math.sin; p={'root':(150,200),'ground':328,'head':3*s_(t*2.3),'rootang':.6*s_(t*2),'var':{'head':head}}
    if mode=="dance":
        k=max(0,s_(t*5.2)); am=.5+.5*s_(t*2.6); p.update(thighL=22*k,shinL=-30*k,thighR=-22*k,shinR=30*k,uarmL=22+128*am,farmL=10-100*am,uarmR=-22-128*am,farmR=-10+100*am)
    elif mode=="up": p.update(uarmL=130,farmL=-50,uarmR=-130,farmR=50)
    else: p.update(uarmL=18+3*s_(t*2),farmL=8,uarmR=-18-3*s_(t*2),farmR=-8)
    return p
def BR(t,mode="idle",head="serene"): return RB.render(bpose(t,mode,head),(300,330))
VF=vistas_foxy(); VB=vistas_ballora()
hand,piv=E.hand_sprite(); BOX=caixa()
def pick(vs,th,mirror_fn=mirror):
    k=int(((th%360)+22.5)//45)%8; seq=[("frente",0),("tres_quartos",0),("perfil",0),("costas",0),("costas",0),("costas",1),("perfil",1),("tres_quartos",1)]
    n,m=seq[k]; im=vs[n]
    if k in(3,5): im=im.resize((int(im.width*.88),im.height),NE)
    return mirror_fn(im) if m else im
def dress(im,jacket,band):
    im=im.copy(); oa=im.getchannel('A'); d=ImageDraw.Draw(im)
    if jacket: d.polygon([(70,102),(130,102),(127,146),(73,146)],fill=(200,40,40),outline=(60,10,10)); d.line([(100,102),(100,146)],fill=(255,255,255),width=2); d.rectangle([73,134,127,140],fill=(20,14,14))
    if band: d.rectangle([73,34,127,42],fill=(240,240,240),outline=(30,20,20)); d.rectangle([73,36,127,39],fill=(210,40,40)); d.polygon([(127,36),(142,44),(138,50),(127,42)],fill=(210,40,40),outline=(30,20,20))
    im.putalpha(oa); return im
def put(fr,im,x,yb,ang=0,sx=1,sy=1,flip=False):
    if flip: im=mirror(im)
    if sx!=1 or sy!=1: im=im.resize((max(1,int(im.width*sx)),max(1,int(im.height*sy))),NE)
    if ang:
        S=int(max(im.size)*2.2); c=Image.new("RGBA",(S,S)); c.alpha_composite(im,(S//2-im.width//2,S//2-im.height)); im=c.rotate(ang,center=(S//2,S//2),resample=NE)
        fr.alpha_composite(im,(int(x-S/2),int(yb-S/2)))
    else: fr.alpha_composite(im,(int(x-im.width/2),int(yb-im.height)))
# ---------- efeitos
def bubble(fr,x,y,kind,s=1.0,col=(255,255,255)):
    if s<=0: return
    L=Image.new("RGBA",(120,110)); d=ImageDraw.Draw(L)
    d.rounded_rectangle([4,4,116,80],20,fill=col,outline=(20,14,24),width=4); d.polygon([(30,78),(52,78),(26,104)],fill=col,outline=(20,14,24))
    d.rectangle([32,74,50,80],fill=col)
    txt,c,sz={"!":("!",(220,30,30),64),"?":("?",(40,80,200),64),"heart":("♥",(230,40,110),60),"note":("♪",(60,60,160),60),"dots":("...",(30,30,30),52),"kkk":("KKK",(30,30,30),32),"star":("★",(240,180,20),58),"x":("✖",(200,30,30),48)}[kind]
    d.text((60,42),txt,font=F(sz),fill=c,anchor="mm")
    L=L.resize((int(120*s),int(110*s)),NE); fr.alpha_composite(L,(int(x-30*s),int(y-104*s)))
def stars(fr,x,y,t,n=3):
    d=ImageDraw.Draw(fr)
    for k in range(n):
        a=t*6+k*2*math.pi/n; sx,sy=x+22*math.cos(a),y+7*math.sin(a); d.text((sx,sy),"★",font=F(15),fill=(250,200,30),anchor="mm")
def sparks(fr,x,y,u,n=8,r=40,col=(255,230,90)):
    if not 0<=u<.6: return
    d=ImageDraw.Draw(fr)
    for k in range(n):
        a=k*2*math.pi/n; rr=r*ease(u/.6); d.rectangle([x+rr*math.cos(a)-2,y+rr*math.sin(a)-2,x+rr*math.cos(a)+2,y+rr*math.sin(a)+2],fill=col)
def card(fr,t,txt,a,b):
    if not a<=t<b: return
    u=t-a; k=min(1,u/.2,(b-t)/.2); d=ImageDraw.Draw(fr); w=int(78*ease(k)); n=txt.split()[-1]
    d.rounded_rectangle([W//2-w,176,W//2+w,258],10,fill=(250,248,240),outline=(20,14,30),width=3)
    if k>.8:
        d.rounded_rectangle([W//2-w,176,W//2+w,200],10,fill=(220,40,50),outline=(20,14,30),width=3)
        for rx in(-34,34): d.rectangle([W//2+rx-3,168,W//2+rx+3,184],fill=(40,40,50))
        d.text((W//2,230),n,font=F(40),fill=(30,24,40),anchor="mm")
def wm(fr,t):
    lay=Image.new("RGBA",fr.size); d=ImageDraw.Draw(lay); ph=(t%30)/15; f=ph if ph<1 else 2-ph; y=int(130+f*(940-130)); x=W//2
    d.text((x+1,y+1),"heitorzinxp",font=F(15),fill=(10,10,16,70),anchor="mm"); d.text((x,y),"heitorzinxp",font=F(15),fill=(190,190,205,95),anchor="mm"); fr.alpha_composite(lay); return fr
# ---------- cena
BXP=(8,708-BOX.height*1)   # caixa grande à esquerda (esconderijo)
def ballora_state(t):
    if t<27:
        c=t%4.8; th=(c-1.4)*620 if 1.4<=c<3.0 else None
        return (pick(VB,th) if th is not None else BR(t,"dance")),0
    if t<31: return BR(t,"up","open"),0
    if 31<=t<37.4: return pick(VB,(t-31)*320),0
    if t<39.2: return BR(t,"idle","serene"),0
    return BR(t,"idle","open" if t<41 else "flat"),(int(5*math.sin(t*9)) if 41.2<=t<42.6 else 0)
def cena(t,i):
    fr=Bg.copy(); d=ImageDraw.Draw(fr); TT[0]=t; JB[0]=(12.5<=t<39.2) and not (22.5<=t<22.9); JB[1]=(7.9<=t<39.2)
    if t>=CARD: return wm(final(fr,t-CARD),t).crop((30,107,510,960))
    # ---- Ballora
    b,_=ballora_state(t); bx=385; off=int(2*math.sin(t*6)) if t<27 else 0
    if 41.2<=t<42.6: put(fr,b,bx,708,ang=2*math.sin(t*14))
    else: put(fr,b,bx,708+off)
    # ---- Foxy
    fx,fy,ang,sx,sy,flip=270,708,0,1,1,False; img=None; bub=None; extra=None
    jacket=(12.5<=t<39.2) and not (22.5<=t<22.9); band=(7.9<=t<39.2)
    if t<4.5:   # espiando atrás da caixa
        rise=ease(pr(t,.4,1.4)); fx=110+int(7*math.sin(t*2.1)); fy=708+int(150*(1-rise)); img=FX("wide")
        if 1.6<=t<2.6: bub=("!",pr(t,1.6,1.9))
        elif 3.0<=t<4.3: bub=("heart",pr(t,3.0,3.3)); img=FX("happy")
    elif t<8:   # sai de trás da caixa, quer imitar
        u=pr(t,4.5,6.3); fx=110+int(130*ease(u)); fy=708-int(abs(math.sin(u*math.pi*3))*10); img=FX("happy","down")
        if t>=6.3:
            w=t-6.3; img=FX("wide","up"); ang=8*math.sin(w*9)*(1-pr(t,6.3,8)); fx=240
            if 6.5<=t<7.7: bub=("note",pr(t,6.5,6.8))
    elif t<27:  # montagem
        if t<12.5:      # DIA 1: cai
            w=t-8.4; fx=240; img=FX("effort","up")
            if w<0: img=FX("wide","down")
            elif w<2.4: ang=-(5+3*w)*math.sin(w*5)*0.8-pr(w,1.6,2.4)*70; 
            elif w<4.1: img=FX("dizzy"); ang=-88; fx=230; fy=708; bub=("x",pr(t,10.9,11.2)) if t<12 else None; stars(fr,fx+60,708-24,t)
            if 12.2<=t<12.5: ang=-88*(1-pr(t,12.2,12.5)); img=FX("effort")
            if 8.4<=t<8.7: fy-=int(6*math.sin((t-8.4)/.3*math.pi))
        elif t<17:      # DIA 7: gira desajeitado
            w=t-12.5; fx=240; th=None
            if 0.7<=w<3.0: th=(w-.7)*(160+60*w)
            ang=14*math.sin(w*6)*(0.4+0.6*pr(w,0,3)) if th is not None else 0
            img=(pick(VF,th) if th is not None else FX("effort","up"))
            if 3.0<=w<4.5: img=FX("dizzy"); ang=7*math.sin(w*5); stars(fr,fx+4,708-250,t)
        elif t<22:      # DIA 15: gira bem mas com braços soltos
            w=t-17; fx=240; th=(w-.4)*420 if .4<=w<3.6 else None
            img=pick(VF,th) if th is not None else FX("effort","up"); ang=5*math.sin(w*7) if th is not None else 0
            if 3.6<=w<4.4: img=FX("dizzy","up"); ang=4*math.sin(w*6)
            elif w>=4.4: img=FX("happy","up")
        else:           # DIA 30: gira limpo e posa
            w=t-22; fx=240; th=(w-.4)*620 if .4<=w<3.0 else None
            img=pick(VF,th) if th is not None else FX("proud","up")
            if w>=3.2: img=FX("proud","hip")
            if w>=3.6: bub=("star",pr(t,25.6,25.9))
    elif t<31:      # Ballora abre os olhos
        fx=240; img=FX("proud","hip"); bub=None
    elif t<39.2:    # dueto e tropeço
        fx=290; th=(t-31)*320
        if t<37.4: img=pick(VF,th); fx=290
        elif t<38.3: img=FX("proud","up"); fx=290
        else:
            u=pr(t,38.3,38.95); fx=290+int(40*u); img=FX("proud","hip")
            if t>=38.9: ang=-pr(t,38.9,39.2)**2*90
            else: ang=-6*math.sin((t-38.3)*20)
    else:           # caído, silêncio
        fx=150; ang=-90; img=FX("dizzy"); stars(fr,fx+62,708-26,t)
        if t>=42.5: img=FX("cry")
    if t>=1.6 and 31>t>=27: pass
    if img is None: img=FX("wide")
    if t<4.5:
        put(fr,img,fx,fy)
    else:
        put(fr,dress(img,jacket,band) if img.width==192 and (jacket or band) else img,fx,fy,ang=ang)
    if t<4.5: fr.alpha_composite(BOX,(BXP[0],708-BOX.height)) 
    elif t<6.5: fr.alpha_composite(BOX,(BXP[0],708-BOX.height))
    else: fr.alpha_composite(BOX,(BXP[0],708-BOX.height))
    # balões
    if bub: bubble(fr,fx+10 if t>=4.5 else 160,(708-150-int(0)) if t>=4.5 else 420,bub[0],bub[1])
    if 27.3<=t<30.3: bubble(fr,bx-20,708-330,"!",pr(t,27.3,27.6))
    if 31<=t<31.2: pass
    if 30<=t<31: bubble(fr,bx-20,708-330,"star",pr(t,30,30.3))
    if 39.4<=t<42: bubble(fr,bx-20,708-330,"dots",pr(t,39.4,39.7))
    if 42.2<=t<45: bubble(fr,bx-20,708-330,"kkk",pr(t,42.2,42.5))
    if 12.5<=t<12.9 or 22.5<=t<22.9 or 7.9<=t<8.2: sparks(fr,fx,708-120,(t%100)-int(t%100) if False else (t-(12.5 if t<20 and t>=12 else (22.5 if t>=22 else 7.9)))/.6)
    # cartões de dia
    for a,b,tx in((8.4,12.4,"DIA 1"),(12.6,16.8,"DIA 7"),(17.2,21.8,"DIA 15"),(22.2,26.8,"DIA 30")): card(fr,t,tx,a,b)
    # zoom dramático no tropeço
    if 39.0<=t<39.5:
        z=1+.25*ease(pr(t,39,39.3)); fr=fr.crop((int(W/2-W/2/z),int(H*.62-H*.62/z),int(W/2+W/2/z),int(H*.62+H*.38/z))).resize((W,H),NE)
    return wm(fr,t).crop((30,107,510,960)) if True else wm(fr,t)
# ---------- final (curtir / inscrever / sino) com clique animado
def ik(S,T,L1=44,L2=44,side=1):
    out=side
    dx,dy=T[0]-S[0],T[1]-S[1]; dist=max(1e-3,min(math.hypot(dx,dy),L1+L2-.5)); ux,uy=dx/math.hypot(dx,dy) if math.hypot(dx,dy)>1e-3 else 1,dy/math.hypot(dx,dy) if math.hypot(dx,dy)>1e-3 else 0
    a=(L1*L1-L2*L2+dist*dist)/(2*dist); h=math.sqrt(max(0,L1*L1-a*a)); ex,ey=S[0]+ux*a,S[1]+uy*a
    c1=(ex-uy*h,ey+ux*h); c2=(ex+uy*h,ey-ux*h)
    return max((c1,c2),key=lambda c:c[1]+.9*out*c[0])
def arm(fr,S,T,side=1):
    d=ImageDraw.Draw(fr); El=ik(S,T,side=side); 
    for pts in((S,El),(El,T)): d.line(pts,fill=(20,10,8),width=15)
    for pts in((S,El),(El,T)): d.line(pts,fill=(236,233,242),width=10)
    d.ellipse([El[0]-7,El[1]-7,El[0]+7,El[1]+7],fill=(150,148,160),outline=(20,10,8),width=2)
    ang=math.degrees(math.atan2(-(T[0]-El[0]),-(T[1]-El[1]))); hs=hand.resize((max(1,int(hand.width*.65)),max(1,int(hand.height*.65))),NE); pv=(piv[0]*.65,piv[1]*.65); S2=int(max(hs.size)*3); c=Image.new("RGBA",(S2,S2)); c.alpha_composite(hs,(S2//2-int(pv[0]),S2//2-int(pv[1]))); c=c.rotate(ang,center=(S2//2,S2//2),resample=NE)
    fr.alpha_composite(c,(int(T[0]-S2/2),int(T[1]-S2/2)))
def pop(u):   # squash/overshoot do botão ao ser pressionado
    if u<0: return 1.0
    return [1.0,.8,1.28,.96,1.06,1.0][min(5,int(u/.07))] if u<.42 else 1.0
def btn(fr,cx,cy,w,h,s,draw_fn):
    L=Image.new("RGBA",(w+8,h+8)); d=ImageDraw.Draw(L); draw_fn(d,4,4,w,h); L=L.resize((max(1,int((w+8)*s)),max(1,int((h+8)*s))),NE); fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def thumb(d,x,y,s,col):
    d.rectangle([x+s*.14,y+s*.46,x+s*.30,y+s*.82],fill=col); d.polygon([(x+s*.36,y+s*.46),(x+s*.5,y+s*.16),(x+s*.62,y+s*.2),(x+s*.56,y+s*.42),(x+s*.84,y+s*.42),(x+s*.84,y+s*.8),(x+s*.36,y+s*.82)],fill=col)
def final(fr,u):
    fr=Image.blend(fr.convert("RGB"),Image.new("RGB",fr.size,(10,8,18)),.62*min(1,u/.4)).convert("RGBA"); d=ImageDraw.Draw(fr)
    drop=ease(pr(u,.1,.6)); py=-40+int(228*drop)+(int(8*math.sin((u-.6)*18)*max(0,1-(u-.6)*2)) if u>.6 else 0)
    for cxx in(W//2-44,W//2+44):
        for yy in range(0,max(0,py-14),6): d.rectangle([cxx-2,yy,cxx+2,yy+5],fill=(230,190,40) if (yy//6)%2 else (30,26,20))
    d.rounded_rectangle([W//2-76,py-16,W//2+76,py+18],8,fill=(224,168,40),outline=(20,14,4),width=2); d.text((W//2,py+1),"heitorzinxp",font=F(20),fill=(255,255,255),anchor="mm")
    Lc=(150,560); Rc=(390,560); slide=1-ease(pr(u,.5,1.0))
    likeP=pop(u-1.5); subP=pop(u-2.6); bellP=pop(u-3.5); liked=u>=1.5; subd=u>=2.6; flip=u>=2.75
    hlL=(.8<=u<1.5) and int(u*8)%2==0; hlR=(1.9<=u<2.6 or 2.9<=u<3.5) and int(u*8)%2==0
    def like(dd,x,y,w,h): dd.rectangle([x,y,x+w,y+h],fill=(32,100,230) if liked else (16,16,24),outline=(255,255,255) if (liked or hlL) else (90,90,100),width=3); thumb(dd,x,y,w,(255,255,255))
    def subs(dd,x,y,w,h): dd.rectangle([x,y,x+w,y+h],fill=(255,40,40),outline=(255,210,60) if hlR else (255,255,255),width=3); dd.polygon([(x+w*.36,y+h*.2),(x+w*.36,y+h*.8),(x+w*.7,y+h*.5)],fill=(255,255,255))
    def bell(dd,x,y,w,h): dd.rectangle([x,y,x+w,y+h],fill=(80,80,92),outline=(255,210,60) if hlR else (255,255,255),width=3)
    btn(fr,Lc[0]-int(220*slide),Lc[1],70,70,likeP,like)
    if not flip: btn(fr,Rc[0]+int(220*slide),Rc[1],88,56,(subP if u>=2.6 else 1.0)*(max(.05,1-pr(u,2.6,2.75)) if u>=2.6 else 1),subs)
    else:
        btn(fr,Rc[0],Rc[1],88,56,pr(u,2.75,2.9)+.0 if u<2.9 else bellP,bell)
        sw=0 if u<3.5 else 38*math.exp(-(u-3.5)*2.2)*math.sin((u-3.5)*16); L=Image.new("RGBA",(60,64)); dd=ImageDraw.Draw(L)
        dd.ellipse([14,4,46,38],fill=(240,180,40),outline=(120,70,10),width=2); dd.rectangle([14,24,46,40],fill=(240,180,40)); dd.rectangle([10,38,50,44],fill=(240,180,40),outline=(120,70,10)); dd.ellipse([26,44,36,56],fill=(240,180,40))
        L=L.rotate(sw,center=(30,4),resample=NE); fr.alpha_composite(L,(Rc[0]-30,Rc[1]-30))
        if u>=3.5 and u<4.2:
            for r in(34,48): 
                for sgn in(-1,1): dd2=ImageDraw.Draw(fr); dd2.arc([Rc[0]-r+sgn*r//2,Rc[1]-r,Rc[0]+r+sgn*r//2,Rc[1]+r],-40 if sgn>0 else 140,40 if sgn>0 else 220,fill=(255,230,90),width=3)
    sparks(fr,*Lc,u-1.5); sparks(fr,*Rc,u-2.6,col=(255,120,120)); sparks(fr,*Rc,u-3.5)
    # Foxy: anda entre os botões e clica com o braço (IK)
    px=270
    hop=int(abs(math.sin(u*9))*5) if (.9<=u<1.4 or 1.9<=u<2.4 or 3.0<=u<3.4) else 0
    if u>=3.6: hop=int(abs(math.sin(u*10))*8)
    JB[0]=JB[1]=False; yb=708-hop; p0=fpose("proud" and "down",u,"proud",False,False); RF.render(p0,(300,260)); Wd=RF.last
    sh=lambda k:(px-150+Wd[k][0][0],yb-260+Wd[k][0][1]); shL,shR=sh("uarmL"),sh("uarmR")
    lerp=lambda a,b,p:(a[0]+(b[0]-a[0])*p,a[1]+(b[1]-a[1])*p)
    restL=(shL[0]-4,shL[1]+50); restR=(shR[0]+4,shR[1]+50)
    pL=ease(pr(u,.9,1.4))*(1-ease(pr(u,1.55,2.0))); pR=ease(pr(u,1.9,2.4))*(1-ease(pr(u,2.65,2.8)))+ease(pr(u,3.0,3.4))*(1-ease(pr(u,3.55,3.9)))
    tL=(Lc[0]+26,Lc[1]); tR=(Rc[0]-30,Rc[1]); TL=lerp(restL,tL,pL); TR=lerp(restR,tR,pR); p1=dict(p0)
    for n,S_,T_,sg in(("L",shL,TL,1),("R",shR,TR,-1)):
        Em=ik(S_,T_,L1=34,L2=26,side=sg); a1=math.degrees(math.atan2(-(Em[0]-S_[0]),Em[1]-S_[1])); a2=math.degrees(math.atan2(-(T_[0]-Em[0]),T_[1]-Em[1]))
        p1["uarm"+n]=a1; p1["farm"+n]=a2-a1
    put(fr,RF.render(p1,(300,260)),px,yb)
    return fr
# ---------- áudio
SR=48000; N=int(SR*DUR); au=np.zeros(N,np.float32)
def tone(t0,f,dur=.5,amp=.2,harm=(1,.35,.15),decay=6):
    i0=int(t0*SR); n=int(min(dur,DUR-t0)*SR)
    if n<=0 or i0<0: return
    tt=np.arange(n)/SR; au[i0:i0+n]+=(amp*sum(a*np.sin(2*np.pi*f*(k+1)*tt) for k,a in enumerate(harm))*np.exp(-decay*tt)).astype(np.float32)
def noise(t0,dur,amp):
    i0=int(t0*SR); n=int(dur*SR); x=np.random.randn(n)*np.exp(-np.arange(n)/(SR*dur/4)); x=np.convolve(x,np.ones(8)/8,'same'); au[i0:i0+n]+=(amp*x).astype(np.float32)
def thud(t0): noise(t0,.2,.9); tone(t0,70,.25,.5,(1,.4),14)
def scratch(t0,dur=.5):
    n=int(dur*SR); tt=np.arange(n)/SR; f=900*np.exp(-tt*5); ph=np.cumsum(2*np.pi*f/SR); i0=int(t0*SR); au[i0:i0+n]+=(.3*np.sign(np.sin(ph))*np.exp(-tt*3)).astype(np.float32)
MEL=[0,2,4,7,4,2,0,2,4,5,4,2,0,-1,0,2]; nota=lambda i,o=0:261.6*2**((MEL[i%16]+o)/12)
def musica(a,b,beat,extra=0,full=0,amp=.16):
    t=a; i=0
    while t<b-.05:
        tone(t,nota(i)*2,.6,amp,decay=5)
        if extra and i%2==0: tone(t,nota(i,-12),.5,.12,(1,.5),6)
        if full and i%4==0: tone(t,nota(i,-24),.8,.15,(1,.4,.2),4); tone(t,nota(i,7)*2,.4,.08)
        t+=beat; i+=1
musica(0.2,12.5,.30); musica(12.5,27,.26,extra=1); musica(27,39,.2,extra=1,full=1)
scratch(39.0,.6); [thud(x) for x in(9.6,10.9,39.25)]
for k,f in enumerate((392,370,349,330)): tone(41.8+k*.45,f,.6,.2,(1,.3),3)
[tone(8.0+x*.05,880+x*220,.25,.12,(1,.3),8) for x in range(4)]; [tone(12.5+x*.05,880+x*220,.25,.12,(1,.3),8) for x in range(4)]; [tone(22.5+x*.05,880+x*220,.25,.12,(1,.3),8) for x in range(4)]
tone(27.3,1100,.3,.2,(1,.3),8); tone(1.7,900,.3,.15,(1,.3),8)
for k in range(24): tone(CARD+.3+k*.18,[523,659,784,988][k%4]*(1+(k//8)*.25),.3,.12,(1,.3),5)
[tone(CARD+x,660,.12,.35,(1,.3),30) for x in(1.5,2.6)]; [tone(CARD+3.5+k*.08,1568*(1+k%2*.5),.5,.15,(1,.3),6) for k in range(5)]
au=np.tanh(au*1.4); au/=max(1e-6,np.abs(au).max())/.85
with wave.open("filme3.wav","wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((au*32767).astype(np.int16).tobytes())
import sys
if len(sys.argv)>1:   # modo teste: salva quadros
    for t in map(float,sys.argv[1:]): cena(t,int(t*30)).convert("RGB").resize((540,960),NE).save(f"f2_{t}.png")
    sys.exit()
cmd=["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-i","filme3.wav","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-preset","medium","-c:a","aac","-b:a","192k","-af","loudnorm=I=-14:TP=-1.5,alimiter=limit=0.84","-shortest","-movflags","+faststart","filme_bale_v3.mp4"]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for i in range(int(FPS*DUR)): p.stdin.write(cena(i/FPS,i).convert("RGB").resize((1080,1920),NE).tobytes())
p.stdin.close(); p.wait(); print("ok")
