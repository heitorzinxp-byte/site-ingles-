import math, subprocess, wave, struct, numpy as np
from PIL import Image, ImageDraw, ImageFont
import estilo as E, props2 as P
from props import caixa, palco, placa
from vistas_sheet import vistas_foxy, vistas_ballora, mirror
E.FS=0.3; FPS=30; DUR=53
Bg=palco(); W,H=Bg.size; C=caixa(); cxp=W//2-C.width//2+10; cyp=300
FN=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",34)
# ---- sprites
def fx(**k):
    E.EX.clear(); E.EX.update(nohand=1,**k); im=E.foxy(arm_l='down',arm_r='down'); E.EX.clear(); return im
FOX={n:fx(eye=e,mouth=m,**kw) for n,(e,m,kw) in dict(wide=('wide',8,{}),effort=('closed',16,dict(brow=(-2,8))),happy=('happy',10,{}),mad=('narrow',0,dict(brow=(-6,8),frown=1)),dizzy=('spiral',4,{}),ind=('wide',22,dict(brow=(-6,8)))).items()}
hand,piv=E.hand_sprite(); BV=vistas_ballora()
E.BE.clear(); E.BE.update(eye='open',mouth='open',brow=(-5,-6)); BOPEN=E.ballora(); E.BE.clear()
MI={}
def mini(l,r):
    if (l,r) not in MI: MI[(l,r)]=P.com_placas(l,r)
    return MI[(l,r)]
def pickB(th):
    k=int(((th%360)+22.5)//45)%8; seq=[("frente",0),("tres_quartos",0),("perfil",0),("costas",0),("costas",0),("costas",1),("perfil",1),("tres_quartos",1)]
    n,m=seq[k]; im=BV[n]
    if k in(3,5): im=im.resize((int(im.width*.88),im.height),Image.NEAREST)
    return mirror(im) if m else im
def pedestal(fr):
    dd=ImageDraw.Draw(fr); px0,px1=cxp+22,cxp+C.width-22
    dd.rectangle([px0,cyp+C.height-6,px1,690],fill=(46,24,42)); dd.rectangle([px0,cyp+C.height-6,px1-8,690],fill=(78,40,66))
    dd.rectangle([px0-14,676,px1+14,694],fill=(34,18,32)); dd.rectangle([px0-14,676,px1+10,690],fill=(94,50,78))
    for yy in range(cyp+C.height+14,676,26): dd.line([px0+4,yy,px1-12,yy],fill=(60,32,54),width=2)
    fr.alpha_composite(C,(cxp,cyp))
def spin(fr,at,t,rate=900,n=3):
    a=-(t*rate)%360; P.girar_mao(fr,hand,piv,at,angles=tuple(a-40*k for k in range(n-1,-1,-1)),alpha=tuple([60,120,255][-n:]))
def judge(t):
    for a,b,l,r in((0,9,0,None),(9,11,0,None),(11,17,0,None),(17.6,19,0,0),(19,20,None,None),(20,22,3,None),(22,25,6,None),(25,27,9,None),(27,30.5,None,None),(30.5,32,10,None),(32,39,None,None),(39,43.4,0,None),(43.4,47,1,0),(47,49,None,0)): 
        if a<=t<b: return l,r
    if 2.6<=t<6: return 10,None
    return None,None
JL={}
def judge_sprite(t):
    l,r=judge(t)
    if 2.6<=t<6: l,r=10,None
    if 6.8<=t<8.4: l,r=3,None
    if 9<=t<11: l,r=0,None
    return mini(l,r)
# ---- cena
def cena0(t,i):
    if t<0.35:
        b=placa(0).resize((placa(0).width*4,placa(0).height*4),Image.NEAREST); f=Bg.copy(); f.alpha_composite(b,(W//2-b.width//2+(i%2)*3,200))
        return Image.blend(f.convert("RGB"),Image.new("RGB",f.size,(255,255,255)),.5).convert("RGBA") if t<0.07 else f
    if t>=50: return cartao(t)
    fr=Bg.copy(); pedestal(fr)
    mi=judge_sprite(t); bob=int(round(math.sin(t*5)))
    if t>=49.0:   # a jurada joga o 0 na câmera
        mi=mini(None,None); u=(t-49)/1.0; s=1+u*5; p=placa(0); p=p.resize((int(p.width*s),int(p.height*s)),Image.NEAREST)
    fr.alpha_composite(mi,(W//2+10-mi.width//2,cyp-mi.height+36+bob))
    # Ballora
    tempo=1.0
    if 11<=t<14: tempo=max(.2,1-(t-11)/3)
    th=None
    if 16<=t<19 or 40<=t<43 or 14.5<=t<15: th=t*900
    if 27<=t<32: th=(t-27)*140
    bx=W-100; by=708
    if 33<=t<39:
        bx=W-150
        ang=min(40,(t-33)*14) if t<37 else 40; im=BV["frente"]; im=im.rotate(-ang,expand=True,center=(im.width//2,im.height),resample=Image.NEAREST)
    elif th is not None: im=pickB(th)
    elif t>=43: im=BOPEN
    else: im=BV["frente"]
    off=int(1.5*math.sin(t*6*tempo)); 
    if 2.2<=t<2.6: off-=4
    fr.alpha_composite(im,(int(bx-im.width/2),by-im.height+off))
    # Foxy
    if t<6: kind="fall"
    else: kind="stand"
    exp="wide"
    if 2<=t<6: exp="wide" if t<3 else "happy"
    if 6<=t<11: exp="effort" if t<7.5 else ("happy" if t<9 else "mad")
    if 16<=t<19: exp="dizzy"
    if 19<=t<32: exp="effort" if t<27 else "happy"
    if 37<=t<39: exp="mad"
    if 45<=t<50: exp="happy" if t<47 else "ind"
    spinning= (t<6) or (9<=t<10.3) or (14.5<=t<17.5) or (37<=t<39) or (45.5<=t<46.5)
    if kind=="fall":
        fxr=FOX[exp].rotate(180,expand=True); fy=708-fxr.height; fxp=cxp-30; fr.alpha_composite(fxr,(fxp+int(math.sin(t*40)),fy))
        if spinning: spin(fr,(fxp+fxr.width-354*E.FS,fy+fxr.height-396*E.FS),t)
    else:
        sp=FOX[exp]; dip=0
        if 6.5<=t<7.3: dip=int(6*math.sin((t-6.5)/0.8*math.pi))
        sway=int(2*math.sin(t*4)) if 27<=t<32 else 0
        px=110+(110 if 14.5<=t<17.5 else 0)+sway; fr.alpha_composite(sp,(px-sp.width//2,708-sp.height+dip))
        if spinning: spin(fr,(px-sp.width//2+354*E.FS,708-sp.height+dip+396*E.FS),t)
        elif 19<=t<37: pass   # mão presa atrás das costas (fita)
        else: P_=None
    if 14.5<=t<17.5:   # manivela girando
        a=t*14; cx_,cy_=cxp+C.width-6,cyp+int(C.height*.45); pygame=None
        ImageDraw.Draw(fr).ellipse([cx_+8*math.cos(a)-4,cy_+8*math.sin(a)-4,cx_+8*math.cos(a)+4,cy_+8*math.sin(a)+4],fill=(224,48,48))
    z=max(0,1-(t-0.35)/0.5)
    if z>0:
        s_=1+.35*z; c=fr.crop((int(W/2-W/2/s_),int(H*.45-H*.45/s_),int(W/2+W/2/s_),int(H*.45+H*.55/s_))); fr=c.resize((W,H),Image.NEAREST)
    if t>=49.0:
        s=1+(t-49)*5; p=placa(0); p=p.resize((int(p.width*s),int(p.height*s)),Image.NEAREST); fr.alpha_composite(p,(W//2-p.width//2,int(300-(t-49)*120)))
    return fr
WMF=ImageFont.truetype(FN.path,15)
def wm(fr,t):
    fr=fr.convert("RGBA"); lay=Image.new("RGBA",fr.size); d=ImageDraw.Draw(lay)
    y=int(H*(0.80+0.07*math.sin(t*.55))); x=W//2+int(40*math.sin(t*.31))
    d.text((x+1,y+1),"heitorzinxp",font=WMF,fill=(10,10,16,70),anchor="mm"); d.text((x,y),"heitorzinxp",font=WMF,fill=(190,190,205,95),anchor="mm")
    fr.alpha_composite(lay); return fr
def thumb(d,x,y,s,col):
    d.rectangle([x+s*.14,y+s*.46,x+s*.30,y+s*.82],fill=col); d.polygon([(x+s*.36,y+s*.46),(x+s*.5,y+s*.16),(x+s*.62,y+s*.2),(x+s*.56,y+s*.42),(x+s*.84,y+s*.42),(x+s*.84,y+s*.8),(x+s*.36,y+s*.82)],fill=col)
def cartao(t):
    u=t-50; f=Bg.copy(); pedestal(f); f=Image.blend(f.convert("RGB"),Image.new("RGB",f.size,(10,8,18)),min(.62,.62*u/.3)).convert("RGBA"); d=ImageDraw.Draw(f)
    for cxx in(W//2-44,W//2+44):
        for yy in range(0,176,6): d.rectangle([cxx-2,yy,cxx+2,yy+5],fill=(230,190,40) if (yy//6)%2 else (30,26,20))
    d.rounded_rectangle([W//2-76,172,W//2+76,206],8,fill=(224,168,40),outline=(20,14,4),width=2); d.text((W//2,189),"heitorzinxp",font=ImageFont.truetype(FN.path,20),fill=(255,255,255),anchor="mm")
    Lx,Ly,Sx,Sy=60,590,92,92; Rx,Ry=390,600; hl=lambda a,b:a<=u<b
    liked=u>=0.95; subd=u>=1.65; belld=u>=2.35
    # curtir
    d.rectangle([Lx,Ly,Lx+Sx,Ly+Sy],fill=(32,100,230) if liked else (16,16,24),outline=(255,255,255) if (hl(.3,.95) or liked) else (90,90,100),width=3); thumb(d,Lx,Ly,Sx,(255,255,255))
    # inscrever-se -> sino
    if not subd: d.rectangle([Rx,Ry,Rx+Ry*0+Sx+28,Ry+Sy-20],fill=(255,40,40),outline=(255,210,60) if hl(1.0,1.65) else (255,255,255),width=3); d.polygon([(Rx+40,Ry+16),(Rx+40,Ry+56),(Rx+82,Ry+36)],fill=(255,255,255))
    else:
        d.rectangle([Rx,Ry,Rx+120,Ry+72],fill=(80,80,92),outline=(255,210,60) if (u<2.35) else (255,255,255),width=3); k=int(3*math.sin(u*50)) if belld and u<2.9 else 0
        d.ellipse([Rx+42+k,Ry+14,Rx+78+k,Ry+50],fill=(240,180,40)); d.rectangle([Rx+42+k,Ry+34,Rx+78+k,Ry+50],fill=(240,180,40)); d.ellipse([Rx+54+k,Ry+50,Rx+66+k,Ry+60],fill=(240,180,40))
    # Foxy no centro, clicando com a mão separada
    sp=FOX["happy"]; px=W//2; ty=708-sp.height; f.alpha_composite(sp,(px-sp.width//2,ty))
    side=-1 if u<1.3 else 1; sh=(px+side*int(sp.width*.30),ty+int(75*E.FS/0.3))
    tgt=(Lx+Sx//2,Ly+Sy//2) if u<1.3 else ((Rx+60,Ry+36) if u<2.0 else (Rx+60,Ry+36))
    p=min(1,max(0,(u-.35)/.45)) if u<1.3 else (min(1,max(0,(u-1.1)/.45)) if u<2.0 else min(1,max(0,(u-1.9)/.4)))
    rest=(px+side*int(sp.width*.35),ty+int(396*E.FS)); pos=(rest[0]+(tgt[0]-rest[0])*p,rest[1]+(tgt[1]-rest[1])*p)
    if u>.3 and not (belld and u>2.9):
        d.line([sh,pos],fill=(20,10,8),width=9); d.line([sh,pos],fill=(235,232,240),width=6); f.alpha_composite(hand,(int(pos[0]-piv[0]),int(pos[1]-piv[1])))
    return f
def cena(t,i): return wm(cena0(t,i),t)
# ---- áudio procedural
SR=48000; N=SR*DUR; au=np.zeros(N,np.float32)
def tone(t0,f,dur=.5,amp=.2,harm=(1,.35,.15),decay=6):
    i0=int(t0*SR); n=int(min(dur,DUR-t0)*SR); 
    if n<=0: return
    tt=np.arange(n)/SR; w=sum(a*np.sin(2*np.pi*f*(k+1)*tt) for k,a in enumerate(harm))*np.exp(-decay*tt); au[i0:i0+n]+=(amp*w).astype(np.float32)
def noise(t0,dur,amp,lp=.3):
    i0=int(t0*SR); n=int(dur*SR); x=np.random.randn(n)*np.exp(-np.arange(n)/(SR*dur/4)); 
    for _ in range(int(1/lp)): x=np.convolve(x,np.ones(8)/8,'same')
    au[i0:i0+n]+=(amp*x).astype(np.float32)
def clack(t0): noise(t0,.12,.9,.5); tone(t0,180,.1,.4,(1,.5),30)
def vrrr(t0,dur,f=70,amp=.22):
    n=int(dur*SR); tt=np.arange(n)/SR; saw=2*((f*tt)%1)-1; am=.6+.4*np.sin(2*np.pi*28*tt); env=np.minimum(1,tt*40)*np.minimum(1,(dur-tt)*20)
    i0=int(t0*SR); au[i0:i0+n]+=(amp*saw*am*env).astype(np.float32)
SC=[261.6,293.7,329.6,392.0,440.0,392.0,329.6,293.7]*1; MEL=[0,2,4,7,4,2,0,2,4,5,4,2,0,-1,0,2]
def nota(i,off=0): return 261.6*2**((MEL[i%len(MEL)]+off)/12)
def musica(a,b,beat,pitchbend=0,extra=0,full=0):
    t=a; i=0
    while t<b-.05:
        bf=beat*(1+pitchbend*(t-a)/(b-a)); tone(t,nota(i)*2,.6,.16,decay=5)
        if extra and i%2==0: tone(t,nota(i,-12),.5,.12,(1,.5),6)
        if full and i%4==0: tone(t,nota(i,-24),.8,.14,(1,.4,.2),4); tone(t,nota(i,7)*2,.4,.07)
        t+=bf; i+=1
musica(.5,2.2,.28); musica(2.2,11,.28); musica(11,14,.28,pitchbend=2.2)
musica(14,16,.4); musica(16,19,.2,pitchbend=-.3)
musica(19,27,.28,extra=1); musica(27,32,.28,extra=1,full=1); 
for tt in(32,): tone(tt,nota(3)*2,1.5,.18,decay=1.6)
musica(39,50,.28,extra=1,full=1)
for t0 in(0,9.0,39,43.4,49.5): clack(t0)
clack(2.6); clack(6.8); clack(20); clack(22); clack(25); clack(30.5); clack(17.6); clack(18.2)
vrrr(.3,1.6); vrrr(9,1.3); vrrr(14.5,3,f=60); vrrr(37,2,f=90,amp=.3); vrrr(45.5,1)
tone(3,880,.6,.15,(1,.2),4); tone(46.6,196,.5,.3,(1,.5),5)
[tone(50+x,660,.12,.3,(1,.3),30) for x in(.95,1.65)]; [tone(52.35+k*.07,1568*(1+k%2*.5),.5,.12,(1,.3),6) for k in range(4)]
au=np.tanh(au*1.4); au/=max(1e-6,np.abs(au).max())/.85
with wave.open("filme_audio.wav","wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((au*32767).astype(np.int16).tobytes())
# ---- vídeo
cmd=["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r",str(FPS),"-i","-","-i","filme_audio.wav","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-preset","medium","-c:a","aac","-b:a","192k","-af","loudnorm=I=-14:TP=-1.5,alimiter=limit=0.84","-shortest","-movflags","+faststart","filme_balé_53s.mp4"]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for i in range(FPS*DUR):
    fr=cena(i/FPS,i).convert("RGB").resize((1080,1920),Image.NEAREST); p.stdin.write(fr.tobytes())
p.stdin.close(); p.wait(); print("ok")
