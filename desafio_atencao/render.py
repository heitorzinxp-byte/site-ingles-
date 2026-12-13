"""FNAF: Desafio de Atenção — render (270x480 nativo, ×4 inteiro, 30 fps) + áudio procedural + narração do Heitor."""
import sys, math, random, subprocess, wave
sys.path.insert(0,'.')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from room import *
from pxfont import pxtext
import sound, cta, fx
FPS=30; ZE=440; MB=445; CTA0=511; T0=793; NF=865; DURV=NF/FPS; cta.CTA0=CTA0   # run16: 'Mandou bem' emendado logo após a revelação (quadro 445) e todo o resto adiantado 65 quadros (28,8 s)
D0=0   # 945 quadros (31,5 s): o fim ganha espaço para a nova fala de CTA; teaser de olhos a partir do quadro 858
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
while p<CTA0: PULSES.add(p); p+=rnd.choice([14,15,16])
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
    if lamp_on(n): im.paste(fx.GLOW,(0,0),fx.GLOW)
    fx.draw(im,d,n,lamp_on(n))
    if 369<=n<CTA0:    # contorno amarelo #FFD700 pulsante de 1 px + seta indicativa
        c=(255,215,0) if (n//4)%2 else (255,244,150); px=im.load()
        for y,x in zip(*np.nonzero(RING)): px[int(x),int(y)]=c
        ay=OY-9-int(2*math.sin(n*.5)); d.polygon([(FX-4,ay),(FX+4,ay),(FX,ay+6)],fill=(255,215,0),outline=(70,40,0))
    for x0,y0,sx,sy in DUST: im.putpixel((int((x0+n*sx)%NW),int((y0+n*sy*.5)%340+50)),(70,68,120))
    # sombra cruzando a porta (frames 625–630)
    if T0<=n<NF:    # teaser: fresta na porta e dois olhos brilhando
        d.rectangle([27,164,31,290],fill=(34,24,60)); d.line([29,164,29,290],fill=(4,3,10))
        if (n-T0)%22<15:
            for ex in(26,31): d.rectangle([ex,198,ex+1,199],fill=(255,70,40)); d.point((ex,197),fill=(120,20,20))
    pulse=0.10*math.exp(-((n-CTA0)%15)/4.0) if CTA0<=n<T0-6 else 0.0    # luzes pulsam na batida do CTA
    arr=fx.grade(np.asarray(im.convert('RGB'),dtype=np.float32),lamp_on(n),pulse); return Image.fromarray(arr.astype(np.uint8))
def frame(n):
    nn=359 if 360<=n<=368 else n; im=base(nn); zoom=369<=nn<ZE
    if zoom:
        cx0=max(0,min(FX-67,135)); cy0=FY-175; im=im.crop((cx0,cy0,cx0+135,cy0+240)).resize((NW,NH),NE)
    d=ImageDraw.Draw(im)
    if nn<135:
        pxtext(im,"ENCONTRE O",135,30,2,(255,255,255),(150,20,80),(5,3,14)); pxtext(im,"ANIMATRÔNICO",135,50,2,(255,255,255),(150,20,80),(5,3,14))
    if 210<=nn<=359:
        k=nn-210; dig=5-k//30; pxtext(im,str(dig),135,44,5+(1 if (k%30)<4 else 0),(255,255,255),(150,20,80),(5,3,14))
        frac=1-k/150; d.rectangle([47,67,207,71],fill=(20,16,40),outline=(5,3,14)); d.rectangle([48,68,48+int(158*frac),70],fill=CY if frac>.4 else PINK)
    if zoom: pxtext(im,"ESTAVA AQUI!",135,34,2,(255,230,70),(120,40,10),(5,3,14))
    if nn>=CTA0 and nn<T0-6: cta.draw(im,d,nn)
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
# música e efeitos: módulo sound.py (groove de 120 bpm no CTA, riser, estalos e efeitos amarrados às animações)
M=sound.build(N,NF,T0,lamp_frames(),CTA0=CTA0,MB=MB,ZE=ZE); M[int(CTA0/FPS*SR):int((CTA0/FPS+9.3)*SR)]*=.78   # groove um pouco abaixo da voz
# narração
w=wave.open('narr.wav'); V=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)/32768; V/=np.abs(V).max()
import subprocess as sp
def fast(a,b,k=1.25):
    sp.run(["ffmpeg","-y","-loglevel","error","-i","narr.wav","-af",f"atrim=start={a}:end={b},asetpts=PTS-STARTPTS,atempo={k}","-ar","44100","seg_tmp.wav"],check=True)
    w2=wave.open('seg_tmp.wav'); return np.frombuffer(w2.readframes(w2.getnframes()),dtype=np.int16).astype(float)/32768/np.abs(V).max()
PLACE=[((0.00,2.40),0.13),((2.77,3.95),2.50),((4.49,5.13),3.95),((5.56,7.46),4.85),((7.77,9.48),7.00),((9.82,11.67),12.30),((11.99,13.24),MB/FPS)]   # 11,99–13,24 = 'Mandou bem se achou.' no quadro 510; o trecho 13,58–15,57 era 'Comenta: antes ou depois?' e saiu
P8=None   # a 2ª fala antiga ("Comenta: antes ou depois?" repetida) foi removida   # P7B ('Comenta: antes ou depois?') removida a pedido
VO=np.zeros(N)
w3=wave.open('heitor_cta.wav'); OU=np.frombuffer(w3.readframes(w3.getnframes()),dtype=np.int16).astype(float)/32768
act=lambda x:np.sqrt(np.mean(x[np.abs(x)>0.02]**2)); OU=OU*(act(V)/act(OU))*0.95; OU=OU.copy(); f=int(.02*SR); OU[:f]*=np.linspace(0,1,f); OU[-f:]*=np.linspace(1,0,f); add(VO,CTA0/FPS,OU,.9)   # CTA nova (voz do Heitor, ElevenLabs enviada pelo usuário)
for (a,b),tv in PLACE:
    seg=V[int(a*SR):int(b*SR)].copy(); f=int(.02*SR); seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f); add(VO,tv,seg,.9)
ve=np.convolve(np.abs(VO),np.ones(int(.06*SR))/int(.06*SR),'same'); ve=np.clip(ve/(ve.max()*.5),0,1)
mix=M*(1-.62*ve)+VO
VF=np.array([np.clip(np.sqrt(np.mean(VO[int(n/FPS*SR):int((n+1)/FPS*SR)]**2))/ (np.sqrt(np.mean(VO**2))*2.2),0,1) for n in range(NF)]); cta.VF=VF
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
