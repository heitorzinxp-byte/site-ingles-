#!/usr/bin/env python3
"""Parte 2 — mixagem: voz (seus áudios) + música (chefão/elevador/abafada na fita) + efeitos procedurais sincronizados. Sem ElevenLabs."""
import os,sys,json,wave,numpy as np
CASO='/tmp/claude-0/s/519464560504/scratchpad/caso'; P2V='/tmp/claude-0/s/519464560504/scratchpad/p2v'
sys.path.insert(0,CASO); os.chdir(P2V)
import sfxlib as S, boss as B, elev as E, gavel as GV
from scipy.signal import lfilter,butter,sosfilt
SR=44100
TL=json.load(open('tl3.json')); TEND=TL['TEND']; WORDS=TL['words']; N=int(TEND*SR)
LW={i:(t0,t0+d) for i,w,t0,d in TL['TL']}
def wt(line,word): return next(w['s'] for w in WORDS if w['line']==line and w['w'].lower().startswith(word.lower()))
voz=np.pad(np.load('voz3.npy'),(0,max(0,N-len(np.load('voz3.npy')))))[:N]
def add(buf,x,t,g=1.0):
    i=int(t*SR)
    if i<0 or i>=len(buf): return
    x=np.asarray(x)*g; e=min(len(buf)-i,len(x)); buf[i:i+e]+=x[:e]
sfx=np.zeros(N); mus=np.zeros(N)
A=lambda f,t,g=1.0: add(sfx,f,t,g)
a=lambda i:LW[i][0]; b=lambda i:LW[i][1]
T_HIT1=wt('F7','culpado')-.08; T_HIT2=wt('F8','cúmplice')-.08
TAPE0=b('F4')+.08; TB3=a('B3'); TX3=a('X3'); TB4e=b('B4'); TAPE1=TB4e+.10
# ---- abertura: carimbo "PARTE 2" + impacto do bolo ----
A(S.boom(1.6,48,.95),0.0,.95); A(S.thud(.3,110,.8),0.0,.8); A(S.hit(.3,150,.9),0.0,.55); A(S.stamp(.9),0.02,.55)       # impacto grave do carimbo "PARTE 2"
A(S.sting(1.8,.6,(110,130.8,164.8,196)),0.0,.40)                                                                          # acorde dramático
import scipy.signal as _sg
_n=S.noise(.45); _sp=_sg.lfilter(*_sg.butter(2,1400/(SR/2)),_n)*np.exp(-np.arange(len(_n))/SR*9)*(1+.6*np.sin(np.arange(len(_n))/SR*70)); A(_sp/np.abs(_sp).max(),0.0,.55)   # splat de creme
A(S.whoosh(.9,300,3800,.8),1.25,.34)                                                                                       # a câmera recua para o tribunal
A(S.clink(.5,.55),0.12,.18)
# ---- troca de câmera: whoosh curto antes de cada fala + pop quando a expressão muda ----
cuts=[a(i) for i in ('N1','X1','B1','X2','F2','B2','F3','F4','X5','F5','F6a','X6','X7','B6')]
for t in cuts: A(S.whoosh(.32,500,4200,.8),t-.2,.20)
for t in (a('X1'),a('B1'),a('X2'),a('F2'),a('B2'),a('F3'),a('X5'),a('F5')): A(S.pop(.1,420,.5),t-.03,.14)
# ---- N1: prato de virada + música de desafio ----
A(B.crash(1.4,.33),a('N1'))
# ---- tela dividida / briga ----
A(S.hit(.2,170,.8),a('X4'),.28); A(S.hit(.2,190,.8),a('B5'),.24)
A(S.whoosh(.3,400,3600,.8),a('X4')-.15,.22)
# ---- fita: rebobinar + chiado só nas transições ----
A(S.static(.9,.5),b('F4')-.1,.28); A(S.glitch(.6,.6),b('F4')-.05,.40); A(S.whoosh(.9,2600,260,.8),b('F4')-.05,.30)   # varredura descendente = rebobinar
A(S.click(.05,900,.8),TAPE0+.55,.5); A(S.twang(150,.5,.3),TAPE0+.5,.18)
A(S.static(.5,.4),TB3-.45,.18)
# ---- tesouro: moeda + brilho ----
A(S.coin(.5),TX3-.02,.55); A(S.ding(1318,1.4,.5),TX3+.05,.38); A(S.ding(1760,1.2,.4),TX3+.22,.26)
for k in range(6): A(S.blip(1400+k*160,.06,.3),TX3+.1+k*.07,.14)
# ---- saída da fita ----
A(S.static(.9,.5),TAPE1-.5,.30); A(S.glitch(.6,.6),TAPE1-.45,.40); A(S.whoosh(.8,300,3000,.8),TAPE1-.45,.28)
# ---- F5: cartões pop-up (plantou / puxou / bolo voou) ----
for ln,w in (('F5','plantou'),('F5','puxou')): A(S.pop(.16,560,.7),wt(ln,w)-.05,.34); A(S.click(.05,2200,.7),wt(ln,w)-.04,.20)
tb=wt('F5','bolo'); A(S.pop(.16,640,.7),tb-.05,.34); A(S.whoosh(.7,300,3600,.8),tb,.30); A(S.balloon_pop(.5),tb+.55,.18)
# ---- cereja: toque na peruca, mordida e mastigada ----
tw_=a('F6a')+.35; A(S.thud(.2,300,.5),tw_,.22); A(S.click(.04,1300,.7),tw_+.05,.2)
tc=a('F6b')+.10; A(S.tick(.05,.8),tc,.40); A(S.bounce(.4),tc-.05,.0)
rng=np.random.RandomState(4)
for k in range(5): A(S.tick(.06,.8),tc+.28+k*.17,.26); A(S.thud(.1,250+rng.randint(0,80),.4),tc+.28+k*.17,.14)
A(S.sting(1.2,.4,(196,233.1,294)),a('F6b')+.7,.14)       # decepção
# ---- veredito: martelo, carimbos, stinger ----
import gavel as GV
A(GV.gavel(1,.34,31,1.0),T_HIT1,1.0); A(S.boom(.8,70,.9),T_HIT1,.50); A(S.stamp(.8),T_HIT1+.02,.40)
A(GV.gavel(1,.34,32,1.0),T_HIT2,.95); A(S.boom(.7,75,.9),T_HIT2,.42); A(S.stamp(.8),T_HIT2+.02,.34)
tw3=wt('F8','Três'); A(S.pop(.14,500,.7),tw3-.04,.30); A(S.click(.05,1800,.7),tw3,.18)
# ---- Foxy desespera / BB malévolo ----
A(S.gameover(.7),a('X7')-.02,.20); A(S.sting(1.6,.5,(98,116.5,164.8,233.1)),a('B6')+.55,.22); A(S.twang(110,1.2,.4),a('B6')+.05,.20)
# ---- encerramento: cartões ----
tn=a('N2'); A(S.pop(.16,520,.7),tn+.05,.28); A(S.boom(.9,60,.8),tn+.02,.30)
A(S.pop(.16,560,.7),tn+1.6,.26); A(S.ding(988,1.4,.5),tn+3.2,.34); A(S.ding(1318,1.4,.5),tn+3.32,.26)
# ---- música: abertura silenciosa (só impacto); chefão do N1 até F6a; vazio cômico; chefão no veredito; elevador no encerramento ----
tt=np.arange(N)/SR
def ramp(t,a_,b_,v0,v1): return np.clip((t-a_)/(b_-a_),0,1)*(v1-v0)+v0
t_boss0=a('N1'); T_SW=31.0
import detective as DT
BO=B.boss(TEND-t_boss0)*.13; BOf=np.zeros(N); i0=int(t_boss0*SR); BOf[i0:i0+len(BO)]=BO[:N-i0]
DE=DT.detective(TEND-T_SW+1.0)*.115; DEf=np.zeros(N); j0=int(T_SW*SR); DEf[j0:j0+len(DE)]=DE[:N-j0]
Kb=((t_boss0,.95),(a('X1'),.82),(a('F4'),.78),(T_SW-.15,.78),(T_SW+.25,0.0))
gb=np.interp(tt,[k[0] for k in Kb],[k[1] for k in Kb])
Kd=((T_SW-.3,0.0),(T_SW+.3,.95),(TAPE0,.60),(TB3,.65),(TX3,.72),(TAPE1,.95),(a('X4'),1.05),(a('F5'),.90),(b('F5'),.55),(a('F6a'),0.0),(a('F6b')+.6,0.0),(a('F7')-.4,0.0),(T_HIT1,.95),(b('F8'),.90),(a('X7'),.80),(a('N2')-.2,.70),(TEND-.9,.35),(TEND,0.0))
gd=np.interp(tt,[k[0] for k in Kd],[k[1] for k in Kd])
def muffle(x):
    s=sosfilt(butter(2,[300,1800],'band',fs=SR,output='sos'),x); return s*1.5
w_=np.clip((tt-TAPE0)/.25,0,1)*np.clip((TAPE1-tt)/.25,0,1)
mus+=BOf*gb+(DEf*(1-w_)+muffle(DEf)*w_)*gd
for k,n_ in enumerate((72,76,79,83,84)): add(mus,E.vibes(n_,1.3)*.14,TEND-1.7+k*.11)
# ---- mixagem com ducking sob a voz ----
env=np.abs(voz); k=int(.12*SR); env=np.convolve(env,np.ones(k)/k,'same'); env=np.clip(env/np.percentile(env[env>0],90),0,1)
duck=1-.55*env
out=voz*1.0+mus*duck*.9+sfx*(1-.25*env)
out=np.tanh(out*.9)/np.tanh(.9)
with wave.open('mix3.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out,-1,1)*32767).astype('<i2').tobytes())
print('ok',len(out)/SR)
