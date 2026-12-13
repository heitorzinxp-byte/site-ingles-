"""FNAF: Desafio de Atenção — render (270x480 nativo, ×4 inteiro, 30 fps) + áudio procedural + narração do Heitor."""
import sys, math, random, subprocess, wave
sys.path.insert(0,'.')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from room import *
FPS=30; NF=675; DURV=NF/FPS
NE=Image.NEAREST; FP="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BG=build(); SPR=foxy_sprite(); T=tint(SPR); FRONT=front(); SW,SH=SPR.size; OX,OY=FX-SW//2,FY-SH+4
VIG=vignette()
EYES=[(OX+int(p[0]),OY+int(p[1])) for p in eye_pixels(SPR)]
_tp=T.load()
for (ex,ey) in eye_pixels(SPR):                      # olhos apagados: só o brilho de 1 px os revela
    for dx in range(-2,3):
        for dy in range(-2,3):
            x,y=int(ex)+dx,int(ey)+dy
            if 0<=x<T.width and 0<=y<T.height:
                p=_tp[x,y]
                if p[3]>0 and p[0]>p[2]-8: _tp[x,y]=(26,20,48,p[3])
amask=Image.new("L",(NW,NH),0); amask.paste(SPR.getchannel("A"),(OX,OY)); fa=FRONT.getchannel("A")
VIS=(np.array(amask)>0); RING=np.array(Image.fromarray((VIS*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)))>0; RING&=~VIS
rnd=random.Random(7); PULSES=set(); p=240
while p<576: PULSES.add(p); p+=rnd.choice([14,15,16])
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
    im.paste(T,(OX,OY),T)
    if n in PULSES:
        for e in EYES: im.putpixel(e,(255,236,200))
    im.paste(FRONT,(0,0),FRONT); fd=front_dyn(n); im.paste(fd,(0,0),fd); ex_=extras_dyn(n); im.paste(ex_,(0,0),ex_); d2=dyn2(n); im.paste(d2,(0,0),d2)
    if lamp_on(n): im.paste(glow(),(0,0),glow())
    if 369<=n<576:    # contorno amarelo #FFD700 pulsante de 1 px + seta indicativa
        c=(255,215,0) if (n//4)%2 else (255,244,150); px=im.load()
        for y,x in zip(*np.nonzero(RING)): px[int(x),int(y)]=c
        ay=OY-9-int(2*math.sin(n*.5)); d.polygon([(FX-4,ay),(FX+4,ay),(FX,ay+6)],fill=(255,215,0),outline=(70,40,0))
    for x0,y0,sx,sy in DUST: im.putpixel((int((x0+n*sx)%NW),int((y0+n*sy*.5)%340+50)),(70,68,120))
    # sombra cruzando a porta (frames 625–630)
    if 630<=n<=674:    # teaser: fresta na porta e dois olhos brilhando
        d.rectangle([27,164,31,290],fill=(34,24,60)); d.line([29,164,29,290],fill=(4,3,10))
        if (n-630)%22<15:
            for ex in(26,31): d.rectangle([ex,198,ex+1,199],fill=(255,70,40)); d.point((ex,197),fill=(120,20,20))
    arr=np.asarray(im.convert('RGB'),dtype=np.float32)*VIG*(1.0 if lamp_on(n) else 0.5); return Image.fromarray(np.clip(arr,0,255).astype(np.uint8))
def frame(n):
    nn=359 if 360<=n<=368 else n; im=base(nn); zoom=369<=nn<480
    if zoom:
        cx0=max(0,min(FX-67,135)); cy0=FY-175; im=im.crop((cx0,cy0,cx0+135,cy0+240)).resize((NW,NH),NE)
    d=ImageDraw.Draw(im)
    if nn<135: txt(im,"ENCONTRE O ANIMATRÔNICO",135,52,11,(255,255,255),(150,20,80))
    if 210<=nn<=359:
        k=nn-210; dig=5-k//30; txt(im,str(dig),127,54,30+max(0,8-(k%30)),(255,255,255),(150,20,80))
        frac=1-k/150; d.rectangle([47,80,207,84],fill=(20,16,40)); d.rectangle([47,80,47+int(160*frac),84],fill=CY if frac>.4 else PINK)
    if zoom: txt(im,"ESTAVA AQUI!",135,66,14,(255,230,70),(80,20,10))
    if nn>=576:    # retângulos e textos entram juntos no quadro 576; botões em pixel art com chanfro, sombra, brilho e faíscas
        sc=(1+0.14*math.exp(-(nn-576)/3.0)*math.cos((nn-576)*.9)) if nn<591 else 1+0.04*math.sin((nn-576)*.18)
        for cxb,lab,col,hi,lo in((75,"ANTES",PINK,(255,150,200),(160,20,80)),(195,"DEPOIS",CY,(170,245,255),(20,120,160))):
            w,h=int(52*sc),int(23*sc); x0,y0,x1,y1=cxb-w,337-h,cxb+w,337+h
            ch=lambda a,b,c,e,r=4:[(a+r,b),(c-r,b),(c,b+r),(c,e-r),(c-r,e),(a+r,e),(a,e-r),(a,b+r)]
            d.polygon([(px+2,py+3) for px,py in ch(x0,y0,x1,y1)],fill=(5,3,14))                       # sombra
            d.polygon(ch(x0,y0,x1,y1),fill=(255,255,255))                                            # contorno branco
            d.polygon(ch(x0+1,y0+1,x1-1,y1-1,3),fill=lo)                                              # base escura
            d.polygon(ch(x0+2,y0+2,x1-2,y1-4,3),fill=col)                                            # corpo
            d.polygon(ch(x0+3,y0+3,x1-3,y0+h//2,2),fill=hi)                                          # brilho superior
            d.polygon(ch(x0+3,y0+h//2-1,x1-3,y1-5,2),fill=col)
            for k in range(x0+8,x1-8,6): d.point((k,y1-6),fill=lo)                                  # textura inferior
            txt(im,f"[ {lab} ]",cxb,337-1,12,(12,6,28),hi)
            if nn>=591:
                tw=(nn//5)%2; d.point((x0+4,y0+4+tw),fill=(255,255,255)); d.point((x1-5,y1-6-tw),fill=(255,255,255))
                gl=(255,255,255) if (nn//6)%2 else hi; d.line([x0+4,y0-2,x1-4,y0-2],fill=gl); d.line([x0+4,y1+2,x1-4,y1+2],fill=gl)
    if nn in(369,370): im=Image.blend(im,Image.new("RGB",im.size,(255,255,255)),.9 if nn==375 else .55)
    return wmark(im,n)
WMF=ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf",44)
def wmark(im,n):
    """marca 'heitorzinxp' no estilo do vídeo de referência: sans suave, cinza claro translúcido (~0,40), centrada, deslizando na vertical (15 s de ponta a ponta da zona livre)"""
    t=n/FPS; ph=(t%30)/15; f=ph if ph<1 else 2-ph; f=f*f*(3-2*f)*0.0+f
    cy=int((100+f*190)*4)
    big=im.resize((1080,1920),NE).convert("RGBA"); L=Image.new("RGBA",big.size,(0,0,0,0)); ImageDraw.Draw(L).text((540,cy),"heitorzinxp",font=WMF,fill=(214,212,222,104),anchor="mm")
    return Image.alpha_composite(big,L).convert("RGB")
wm=lambda im,n: im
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
drone=(np.sin(2*np.pi*55*t_)+np.sin(2*np.pi*55.8*t_)*.8+np.sin(2*np.pi*110.3*t_)*.3)*.6; drone*=np.clip(.35+t_/12.0*.55,0,1)*np.where(t_<12.0,1,0)
M+=drone*.11
for f_ in lamp_frames():    # lâmpada do teto pisca a cada 3,25 s: zumbido elétrico curto
    if f_<NF: add(M,f_/FPS,tone(118,.16,'sin',.001,.06)*.6+noise(.16,.0005,.05)*.5,.22); add(M,(f_+2)/FPS,tone(1900,.03,'sin',.0005,.01),.12)
add(M,0.0,noise(.35,.001,.12)*np.sin(2*np.pi*(np.arange(int(.35*SR))/SR)*40),.8)         # estalo elétrico
for f in (210,240,270,300,330): add(M,f/FPS,tone(2100,.1,"sin",.001,.02)+tone(1400,.1,"sin",.001,.03)*.6,.35)
t0=369/FPS; add(M,t0,tone(48,1.4,"sin",.002,.5,fe=36),.9); add(M,t0,sum(tone(f,.9,"sin",.001,.18)*a for f,a in((523,1),(1180,.7),(1710,.5),(2310,.3))),.35); add(M,t0,noise(.12,.0005,.03),.7)
for k,f in enumerate((659,988,1318)): add(M,t0+.08+k*.14,tone(f,.9,"sin",.003,.3),.22)
pad=np.sin(2*np.pi*82*t_)*.5; add(M,369/FPS,pad[:int(3.6*SR)]*np.linspace(1,0,int(3.6*SR)),.07)
add(M,480/FPS,np.sin(2*np.pi*55*t_[:int(1.0*SR)])*.5,.05)
bt=60/124
tb=510/FPS; k=0
while tb<DURV-.6:
    add(M,tb,tone(120,.18,"sin",.001,.06,fe=45),.55)
    if k%2: add(M,tb,noise(.05,.0005,.015),.25)
    for q,f in enumerate((220,261.6,329.6,261.6)): add(M,tb+q*bt/4,tone(f*(2 if k%4>1 else 1),bt/4*.9,"sq",.002,.08),.07)
    tb+=bt; k+=1
add(M,576/FPS,tone(880,.07,"sq",.001,.04),.25); add(M,576/FPS+.07,tone(1320,.1,"sq",.001,.05),.25)
for q in range(4): add(M,630/FPS+q*.42,tone(58,.3,"sin",.004,.1,fe=38),.8)         # passos graves
bre=noise(1.4,.3,.5)*np.sin(2*np.pi*3*np.arange(int(1.4*SR))/SR)**2; bre=np.convolve(bre,np.ones(40)/40,'same'); add(M,632/FPS,bre,.5)   # respiração metálica
add(M,630/FPS,tone(44,1.2,"sin",.3,.5,fe=70),.45)
# narração
w=wave.open('narr.wav'); V=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)/32768; V/=np.abs(V).max()
import subprocess as sp
def fast(a,b,k=1.25):
    sp.run(["ffmpeg","-y","-loglevel","error","-i","narr.wav","-af",f"atrim=start={a}:end={b},asetpts=PTS-STARTPTS,atempo={k}","-ar","44100","seg_tmp.wav"],check=True)
    w2=wave.open('seg_tmp.wav'); return np.frombuffer(w2.readframes(w2.getnframes()),dtype=np.int16).astype(float)/32768/np.abs(V).max()
PLACE=[((0.00,2.40),0.13),((2.77,3.95),2.50),((4.49,5.13),3.95),((5.56,7.46),4.85),((7.77,9.48),7.00),((9.82,13.24),12.30),((13.58,15.57),17.00)]
P8=(fast(17.91,20.16,1.32),20.72)   # P7B ('Comenta: antes ou depois?') removida a pedido
VO=np.zeros(N)
for sg,tv in(P8,):
    sg=sg.copy(); f=int(.02*SR); sg[:f]*=np.linspace(0,1,f); sg[-f:]*=np.linspace(1,0,f); add(VO,tv,sg,.9)
for (a,b),tv in PLACE:
    seg=V[int(a*SR):int(b*SR)].copy(); f=int(.02*SR); seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f); add(VO,tv,seg,.9)
ve=np.convolve(np.abs(VO),np.ones(int(.06*SR))/int(.06*SR),'same'); ve=np.clip(ve/(ve.max()*.5),0,1)
mix=M*(1-.55*ve)+VO
mask=np.ones(N); mask[int(360/FPS*SR):int(369/FPS*SR)]=0; mix*=mask           # pausa seca (silêncio absoluto)
mix*=np.clip((DURV-t_)/.5,0,1); mix=np.clip(mix/ max(1,np.abs(mix).max()/.95),-1,1)
wv=wave.open('audio.wav','wb'); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix*32767).astype(np.int16).tobytes()); wv.close()
if len(sys.argv)>1 and sys.argv[1]=="audio": sys.exit()
if len(sys.argv)>1 and sys.argv[1]=="t":
    for n in map(int,sys.argv[2:]): wm(frame(n),n).resize((540,960),NE).save(f"t_{n}.png")
    sys.exit()
import os; RUN=os.environ.get('RUN','run2'); os.makedirs(f'runs/{RUN}',exist_ok=False) if not os.path.isdir(f'runs/{RUN}') else None; OUT=f'runs/{RUN}/desafio_atencao.mp4'
p=subprocess.Popen(["ffmpeg","-n","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r",str(FPS),"-i","-","-i","audio.wav","-filter_complex","[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.8:level=0[a]","-map","0:v","-map","[a]","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-c:a","aac","-b:a","192k","-shortest",OUT],stdin=subprocess.PIPE)
cache=None
for n in range(NF): p.stdin.write(wm(frame(n),n).tobytes())
p.stdin.close(); p.wait(); print("ok")
