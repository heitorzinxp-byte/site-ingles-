"""FNAF: Desafio de Atenção — render (270x480 nativo, ×4 inteiro, 30 fps) + áudio procedural + narração do Heitor."""
import sys, math, random, subprocess, wave
sys.path.insert(0,'.')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from room import *
FPS=30; NF=735; DURV=NF/FPS
NE=Image.NEAREST; FP="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BG=build(); SPR=foxy_sprite(); T=tint(SPR); FRONT=front(); SW,SH=SPR.size; OX,OY=FX-SW//2,FY-SH
EYES=[(OX+19,OY+12),(OX+25,OY+12)]
amask=Image.new("L",(NW,NH),0); amask.paste(SPR.getchannel("A"),(OX,OY)); fa=FRONT.getchannel("A")
RING=np.array(amask.filter(ImageFilter.MaxFilter(3)))>0; RING&=~(np.array(amask)>0); RING&=~(np.array(fa)>0)
rnd=random.Random(7); PULSES=set(); p=240
while p<580: PULSES.add(p); p+=rnd.choice([14,15,16])
DUST=[(rnd.random()*NW,rnd.random()*340+50,rnd.random()*.3+.1,rnd.random()*.2+.05) for _ in range(16)]
def txt(im,s,cx,cy,size,col,out=INK):
    m=Image.new("L",(NW,NH),0); ImageDraw.Draw(m).text((cx,cy),s,font=ImageFont.truetype(FP,size),fill=255,anchor="mm"); m=m.point(lambda v:255 if v>110 else 0)
    im.paste(out,(0,0),m.filter(ImageFilter.MaxFilter(3))); im.paste(col,(0,0),m)
def base(n):
    im=BG.copy(); d=ImageDraw.Draw(im)
    # ventilador de teto
    a=n*.22; cx,cy=135,70; d.ellipse([cx-3,cy-2,cx+3,cy+2],fill=(40,34,70))
    for k in range(3):
        x=cx+math.cos(a+k*2.094)*26; y=cy+math.sin(a+k*2.094)*5; d.line([cx,cy,int(x),int(y)],fill=(34,30,60),width=2)
    # neon que pisca e tela do arcade
    if (n//3)*7919%11>1: d.ellipse([33,94,45,106],outline=PINK); d.point((39,100),fill=PINK)
    d.rectangle([20,178,50,214],fill=(6,18,28) if (n//5)%3 else (8,34,48),outline=CY)
    d.line([24,196+int(8*math.sin(n*.2)),46,196+int(8*math.sin(n*.2))],fill=(30,120,150))
    im.paste(T,(OX,OY),T)
    if n in PULSES or (n>=375 and n<580 and n in PULSES):
        for e in EYES: im.putpixel(e,(255,214,72))
    im.paste(FRONT,(0,0),FRONT)
    if 375<=n<580:    # contorno pulsante de 1 px nativo
        c=(255,226,70) if (n//5)%2 else (255,255,255); px=im.load()
        for y,x in zip(*np.nonzero(RING)): px[int(x),int(y)]=c
    for x0,y0,sx,sy in DUST: im.putpixel((int((x0+n*sx)%NW),int((y0+n*sy*.5)%340+50)),(70,68,120))
    # sombra cruzando a porta (frames 625–630)
    if 625<=n<=630:
        k=(n-625)/5; x=int(214+k*22); d.ellipse([x-4,170,x+4,180],fill=(2,1,6),outline=(70,30,90)); d.rectangle([x-5,180,x+5,230],fill=(2,1,6),outline=(70,30,90))
    return im
def frame(n):
    nn=365 if 366<=n<=374 else n; im=base(nn); zoom=375<=nn<489
    if zoom:
        im=im.crop((FX-67,142,FX+68,382)).resize((NW,NH),NE)
    d=ImageDraw.Draw(im)
    if nn<150: txt(im,"ENCONTRE O ANIMATRÔNICO",135,52,11,(255,255,255),(150,20,80))
    if 216<=nn<=365:
        k=nn-216; dig=5-k//30; txt(im,str(dig),127,54,30,(255,255,255),(150,20,80))
        frac=1-k/150; d.rectangle([47,80,207,84],fill=(20,16,40)); d.rectangle([47,80,47+int(160*frac),84],fill=CY if frac>.4 else PINK)
    if zoom: txt(im,"ESTAVA AQUI!",135,66,14,(255,230,70),(80,20,10))
    if nn>=580:
        k=min(1,(nn-580)/15); sc=0.2+0.8*(1-(1-k)**3)+(0.08*math.sin(k*math.pi) if k<1 else 0.03*math.sin((nn-595)*.18))
        for cxb,lab,col in((75,"ANTES",PINK),(195,"DEPOIS",CY)):
            w,h=int(100*sc/2),int(22*sc); d.rounded_rectangle([cxb-w,337-h,cxb+w,337+h],6,fill=col,outline=(255,255,255))
            if k>.85: txt(im,f"[ {lab} ]",cxb,337,12,(10,6,24),col)
    if nn in(375,376): im=Image.blend(im,Image.new("RGB",im.size,(255,255,255)),.9 if nn==375 else .55)
    im=im.resize((1080,1920),NE); return im
def wm(im,n):
    t=n/FPS; ph=(t%30)/15; f=ph if ph<1 else 2-ph; y=int(130+f*(1790-130)); L=Image.new("RGBA",im.size); dd=ImageDraw.Draw(L)
    ft=ImageFont.truetype(FP,30); dd.text((541,y+1),"@heitorzinxp",font=ft,fill=(10,10,16,60),anchor="mm"); dd.text((540,y),"@heitorzinxp",font=ft,fill=(200,200,215,90),anchor="mm")
    return Image.alpha_composite(im.convert("RGBA"),L).convert("RGB")
# ---------------- áudio
SR=44100; N=int(DURV*SR); t_=np.arange(N)/SR; M=np.zeros(N); rng=np.random.RandomState(3)
def add(buf,t0,x,g=1.0):
    i=int(t0*SR); j=min(N,i+len(x)); 
    if i<N: buf[i:j]+=g*x[:j-i]
def env(n,a,r): e=np.ones(n); na=int(a*SR); e[:na]=np.linspace(0,1,na); e[na:]=np.exp(-np.arange(n-na)/(r*SR)); return e
def tone(f,d,sh="sin",a=.005,r=.1,fe=None):
    n=int(d*SR); tt=np.arange(n)/SR; ff=f if fe is None else f+(fe-f)*tt/d; ph=2*np.pi*np.cumsum(ff)/SR
    w=np.sin(ph) if sh=="sin" else np.sign(np.sin(ph))*.6; return w*env(n,a,r)
def noise(d,a=.002,r=.05): n=int(d*SR); return rng.randn(n)*env(n,a,r)*.5
# música/ambiente
drone=(np.sin(2*np.pi*55*t_)+np.sin(2*np.pi*55.8*t_)*.8+np.sin(2*np.pi*110.3*t_)*.3)*.6; drone*=np.clip(.35+t_/12.2*.55,0,1)*np.where(t_<12.2,1,0)
M+=drone*.11
add(M,0.0,noise(.35,.001,.12)*np.sin(2*np.pi*(np.arange(int(.35*SR))/SR)*40),.8)         # estalo elétrico
for f in (216,246,276,306,336): add(M,f/FPS,tone(2100,.1,"sin",.001,.02)+tone(1400,.1,"sin",.001,.03)*.6,.35)
t0=375/FPS; add(M,t0,tone(48,1.4,"sin",.002,.5,fe=36),.9); add(M,t0,sum(tone(f,.9,"sin",.001,.18)*a for f,a in((523,1),(1180,.7),(1710,.5),(2310,.3))),.35); add(M,t0,noise(.12,.0005,.03),.7)
for k,f in enumerate((659,988,1318)): add(M,t0+.08+k*.14,tone(f,.9,"sin",.003,.3),.22)
pad=np.sin(2*np.pi*82*t_)*.5; add(M,375/FPS,pad[:int(3.8*SR)]*np.linspace(1,0,int(3.8*SR)),.07)
add(M,489/FPS,drone[int(2*SR):int(2*SR)+int(1.0*SR)]*0+ (np.sin(2*np.pi*55*t_[:int(1.0*SR)])*.5),.05)
bt=60/124
tb=519/FPS; k=0
while tb<DURV-.6:
    add(M,tb,tone(120,.18,"sin",.001,.06,fe=45),.55)
    if k%2: add(M,tb,noise(.05,.0005,.015),.25)
    for q,f in enumerate((220,261.6,329.6,261.6)): add(M,tb+q*bt/4,tone(f*(2 if k%4>1 else 1),bt/4*.9,"sq",.002,.08),.07)
    tb+=bt; k+=1
add(M,581/FPS,tone(880,.07,"sq",.001,.04),.25); add(M,581/FPS+.07,tone(1320,.1,"sq",.001,.05),.25)
add(M,625/FPS,tone(44,.9,"sin",.2,.4,fe=70),.5); add(M,625/FPS,noise(.6,.2,.3),.12)
# narração
w=wave.open('narr.wav'); V=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)/32768; V/=np.abs(V).max()
PLACE=[((0.00,2.40),0.10),((2.77,3.95),2.80),((4.49,5.13),4.20),((5.56,7.46),5.15),((7.77,9.48),7.20),((9.82,13.24),12.50),((13.58,15.57),17.30),((15.73,17.68),19.30),((17.91,20.16),21.45)]
VO=np.zeros(N)
for (a,b),tv in PLACE:
    seg=V[int(a*SR):int(b*SR)].copy(); f=int(.02*SR); seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f); add(VO,tv,seg,.9)
ve=np.convolve(np.abs(VO),np.ones(int(.06*SR))/int(.06*SR),'same'); ve=np.clip(ve/(ve.max()*.5),0,1)
mix=M*(1-.55*ve)+VO
mask=np.ones(N); mask[int(366/FPS*SR):int(375/FPS*SR)]=0; mix*=mask           # pausa seca (silêncio absoluto)
mix*=np.clip((DURV-t_)/.5,0,1); mix=np.clip(mix/ max(1,np.abs(mix).max()/.95),-1,1)
wv=wave.open('audio.wav','wb'); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix*32767).astype(np.int16).tobytes()); wv.close()
if len(sys.argv)>1 and sys.argv[1]=="audio": sys.exit()
if len(sys.argv)>1 and sys.argv[1]=="t":
    for n in map(int,sys.argv[2:]): wm(frame(n),n).resize((540,960),NE).save(f"t_{n}.png")
    sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r",str(FPS),"-i","-","-i","audio.wav","-filter_complex","[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.8[a]","-map","0:v","-map","[a]","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-c:a","aac","-b:a","192k","-shortest","desafio_atencao.mp4"],stdin=subprocess.PIPE)
cache=None
for n in range(NF): p.stdin.write(wm(frame(n),n).tobytes())
p.stdin.close(); p.wait(); print("ok")
