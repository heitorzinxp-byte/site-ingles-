"""FNAF: Desafio de Atenção — render (270x480 nativo, ×4 inteiro, 30 fps) + áudio procedural + narração do Heitor."""
import sys, math, random, subprocess, wave
sys.path.insert(0,'.')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from room import *
FPS=30; NF=945; DURV=NF/FPS; T0=858   # 945 quadros (31,5 s): o fim ganha espaço para a nova fala de CTA; teaser de olhos a partir do quadro 858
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
    if T0<=n<NF:    # teaser: fresta na porta e dois olhos brilhando
        d.rectangle([27,164,31,290],fill=(34,24,60)); d.line([29,164,29,290],fill=(4,3,10))
        if (n-T0)%22<15:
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
    if 576<=nn<767:    # pergunta dos comentários: balão com cronômetro e interrogação
        k=nn-576; sc=1+0.12*math.exp(-k/4.0)*math.cos(k*.9)+0.03*math.sin(k*.15); bw,bh=int(46*sc),int(26*sc); cx0,cy0=135,322
        ch=lambda a,b,c,e,r_=5:[(a+r_,b),(c-r_,b),(c,b+r_),(c,e-r_),(c-r_,e),(a+r_,e),(a,e-r_),(a,b+r_)]
        d.polygon([(px+2,py+3) for px,py in ch(cx0-bw,cy0-bh,cx0+bw,cy0+bh)],fill=(5,3,14)); d.polygon(ch(cx0-bw,cy0-bh,cx0+bw,cy0+bh),fill=(255,255,255)); d.polygon(ch(cx0-bw+2,cy0-bh+2,cx0+bw-2,cy0+bh-2,4),fill=(255,236,120)); d.polygon(ch(cx0-bw+2,cy0-bh+2,cx0+bw-2,cy0-2,3),fill=(255,248,180))
        d.polygon([(cx0-18,cy0+bh-1),(cx0-8,cy0+bh-1),(cx0-20,cy0+bh+10)],fill=(255,255,255)); d.polygon([(cx0-17,cy0+bh-3),(cx0-10,cy0+bh-3),(cx0-18,cy0+bh+6)],fill=(255,236,120))
        sx,sy=cx0-16,cy0+1; d.ellipse([sx-13,sy-13,sx+13,sy+13],fill=(30,22,60),outline=(12,6,28)); d.ellipse([sx-10,sy-10,sx+10,sy+10],fill=(240,240,250)); d.rectangle([sx-2,sy-17,sx+2,sy-13],fill=(30,22,60))
        for tk in range(12): a_=tk*math.pi/6; d.point((sx+int(8.5*math.sin(a_)),sy-int(8.5*math.cos(a_))),fill=(40,30,70))
        ha=k*.22; d.line([sx,sy,sx+int(8*math.sin(ha)),sy-int(8*math.cos(ha))],fill=(220,30,70),width=1); d.point((sx,sy),fill=(12,6,28))
        txt(im,"?",cx0+22,cy0,26,(12,6,28),(255,236,120))
    if nn>=767:    # curtir e inscrever-se: botões em pixel art com ícone, chanfro, sombra, brilho e faíscas
        k0=nn-767; sc=(1+0.14*math.exp(-k0/3.0)*math.cos(k0*.9)) if k0<15 else 1+0.04*math.sin(k0*.18)
        def thumb(ix,iy,c): d.rectangle([ix,iy+5,ix+3,iy+12],fill=c); d.polygon([(ix+5,iy+5),(ix+8,iy),(ix+10,iy+1),(ix+9,iy+5),(ix+13,iy+5),(ix+13,iy+12),(ix+5,iy+12)],fill=c)
        def bell(ix,iy,c): d.polygon([(ix+6,iy),(ix+9,iy+3),(ix+10,iy+8),(ix+12,iy+10),(ix,iy+10),(ix+2,iy+8),(ix+3,iy+3)],fill=c); d.rectangle([ix+5,iy+11,ix+7,iy+12],fill=c)
        for cxb,lab,col,hi,lo,icon,fs in((75,"LIKE",CY,(170,245,255),(20,120,160),thumb,12),(195,"INSCREVA-SE",(255,60,70),(255,150,150),(130,10,30),bell,10)):
            w,h=int(52*sc),int(23*sc); x0,y0,x1,y1=cxb-w,337-h,cxb+w,337+h
            ch=lambda a,b,c,e,r=4:[(a+r,b),(c-r,b),(c,b+r),(c,e-r),(c-r,e),(a+r,e),(a,e-r),(a,b+r)]
            d.polygon([(px+2,py+3) for px,py in ch(x0,y0,x1,y1)],fill=(5,3,14))
            d.polygon(ch(x0,y0,x1,y1),fill=(255,255,255)); d.polygon(ch(x0+1,y0+1,x1-1,y1-1,3),fill=lo); d.polygon(ch(x0+2,y0+2,x1-2,y1-4,3),fill=col); d.polygon(ch(x0+3,y0+3,x1-3,y0+h//2,2),fill=hi); d.polygon(ch(x0+3,y0+h//2-1,x1-3,y1-5,2),fill=col)
            for kk in range(x0+8,x1-8,6): d.point((kk,y1-6),fill=lo)
            icon(x0+8,337-7,(12,6,28)); txt(im,lab,cxb+8,337-1,fs,(12,6,28),hi)
            if k0>=15:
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
for c0 in(576,767): add(M,c0/FPS,tone(880,.07,"sq",.001,.04),.25); add(M,c0/FPS+.07,tone(1320,.1,"sq",.001,.05),.25)
for q in range(4): add(M,T0/FPS+q*.42,tone(58,.3,"sin",.004,.1,fe=38),.8)         # passos graves
bre=noise(1.4,.3,.5)*np.sin(2*np.pi*3*np.arange(int(1.4*SR))/SR)**2; bre=np.convolve(bre,np.ones(40)/40,'same'); add(M,(T0+2)/FPS,bre,.5)   # respiração metálica
add(M,T0/FPS,tone(44,1.2,"sin",.3,.5,fe=70),.45)
# narração
w=wave.open('narr.wav'); V=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)/32768; V/=np.abs(V).max()
import subprocess as sp
def fast(a,b,k=1.25):
    sp.run(["ffmpeg","-y","-loglevel","error","-i","narr.wav","-af",f"atrim=start={a}:end={b},asetpts=PTS-STARTPTS,atempo={k}","-ar","44100","seg_tmp.wav"],check=True)
    w2=wave.open('seg_tmp.wav'); return np.frombuffer(w2.readframes(w2.getnframes()),dtype=np.int16).astype(float)/32768/np.abs(V).max()
PLACE=[((0.00,2.40),0.13),((2.77,3.95),2.50),((4.49,5.13),3.95),((5.56,7.46),4.85),((7.77,9.48),7.00),((9.82,13.24),12.30),((13.58,15.57),17.00)]
P8=(fast(17.91,20.16,1.0),T0/FPS+.3)   # P7B ('Comenta: antes ou depois?') removida a pedido
VO=np.zeros(N)
for sg,tv in(P8,):
    sg=sg.copy(); f=int(.02*SR); sg[:f]*=np.linspace(0,1,f); sg[-f:]*=np.linspace(1,0,f); add(VO,tv,sg,.9)
w3=wave.open('heitor_cta.wav'); OU=np.frombuffer(w3.readframes(w3.getnframes()),dtype=np.int16).astype(float)/32768
act=lambda x:np.sqrt(np.mean(x[np.abs(x)>0.02]**2)); OU=OU*(act(V)/act(OU))*0.95; OU=OU.copy(); f=int(.02*SR); OU[:f]*=np.linspace(0,1,f); OU[-f:]*=np.linspace(1,0,f); add(VO,576/FPS,OU,.9)   # CTA nova (voz do Heitor, ElevenLabs enviada pelo usuário)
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
