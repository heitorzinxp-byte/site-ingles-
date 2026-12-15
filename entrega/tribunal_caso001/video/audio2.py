import numpy as np,wave,sys
sys.path.insert(0,'.')
import sfxlib as S
SR=S.SR; TEND=56.0; N=int(TEND*SR)
voz=np.load('voz.npy'); voz=np.pad(voz,(0,max(0,N-len(voz))))[:N]; 
def add(buf,x,t,g=1.0):
    i=int(t*SR); 
    if i<0 or i>=len(buf): return
    x=np.asarray(x)*g; e=min(len(buf)-i,len(x)); buf[i:i+e]+=x[:e]
sfx=np.zeros(N); mus=np.zeros(N)
A=lambda f,t,g=1.0: add(sfx,f,t,g)
# martelo (madeira seca) + estalo
def gav(g=1.0): return S.hit(.22,210,.9)*g+S.click(.04,1500,.5)[:int(.22*SR)].tolist().__len__()*0 if False else S.hit(.22,210,.9)*g
import gavel as GV
for t,g,n in ((.65,.9,1),(9.30,.95,1),(42.0,1.0,2)): A(GV.gavel(n,.34,int(t*10),1.0),t,g)
A(S.bounce(.4),42.1,.5)
# glacê: forma, gota, splat
A(S.pop(.1,900,.35),1.0,.6); A(S.whoosh(.35,2500,900,.18),1.8,.5); A(S.thud(.18,130,.4),2.15,.7); A(S.flour(.25,.3),2.17,.6)
# transições de câmera
A(S.whoosh(.5,300,3500,.5),4.6,.6); A(S.whoosh(.5,300,3500,.5),7.3,.5)
for t in (9.0,13.35,18.10): A(S.pop(.12,500,.4),t-.05,.5)
A(S.whoosh(.35,400,2500,.4),12.95,.4); A(S.whoosh(.35,400,2500,.4),17.8,.4)
# pergunta ao júri: respiro e glitch para gravação
A(S.glitch(.6,.5),27.65,.8); A(S.static(.9,.35),27.7,.45); A(S.click(.05,2400,.6),28.35,.8)
# gravação: gancho, fita, bolo desliza, BB, balões
A(S.servo(.5,180,380,.3),29.6,.5); A(S.clink(.5,.5),30.9,.8); A(S.twang(260,.8,.4),31.0,.7); A(S.whoosh(.5,200,1200,.3),31.2,.6)
for t in (32.35,32.7,33.0): A(S.step(.45),t,.7)
A(S.balloon_pop(.5),33.25,.5); A(S.whoosh(1.4,500,2200,.3),33.35,.55); A(S.squeak(.35,700,.35),33.8,.5); A(S.squeak(.4,1000,.3),34.6,.4); A(S.twang(440,1.2,.35),35.2,.5)
A(S.whoosh(.4,200,1800,.3),36.2,.4); A(S.squeak(.2,1300,.3),36.4,.4)
# volta ao tribunal: tensão, estalo, queda, impacto
A(S.riser(1.9,.5,150,3000),38.6,.6); A(S.heart(1.8,100,.45),38.6,.5)
A(S.click(.03,3200,.9),40.45,1.0); A(S.twang(900,.35,.5),40.46,.5)
A(S.whoosh(.45,2500,200,.3),40.62,.55)            # queda
A(S.thud(.4,70,.9),41.05,1.0); A(S.boom(.7,60,.8),41.06,.7); A(S.flour(.5,.8),41.07,.9); A(S.pop(.2,260,.5),41.2,.5)
A(S.bounce(.45),41.3,.6); A(S.stamp(.7),42.0,.35)
# final
A(S.whoosh(.4,500,3000,.4),49.35,.5); A(S.pop(.14,600,.45),49.9,.8); A(S.pop(.14,720,.45),50.3,.8); A(S.ding(990,1.0,.4),50.9,.5)
# música por trechos
def mix(f,a,b,g,**k):
    d=b-a; x=f(d,g=g,**k) if k else f(d,g=g); add(mus,x,a)
import elev as _E
from scipy.signal import lfilter as _lf
EL=_E.elev(56.0)*.22
tt=np.arange(len(EL))/SR
# dinâmica da trilha: sobe e desce com a cena + respiração a cada 2 compassos (92 bpm)
_K=((0,.70),(4,.80),(6.8,.55),(9.3,.60),(14,.78),(20,.62),(23,.66),(27.8,1.0),(33,.80),(37.6,1.18),(41.9,.95),(46,.78),(49,.55),(53,.50),(56,.50))
_dyn=np.interp(tt,[k[0] for k in _K],[k[1] for k in _K])*(1+.14*np.sin(2*np.pi*tt/(2*4*60/92)))
EL=EL*_dyn
# === a partir de "Ordem no tribunal!" (10.0 s) a trilha muda: música de desafio/chefão ===
import boss as _B
T_SW=10.0
EL=EL*np.clip((T_SW-tt)/.12,0,1)
_BK=((10,.95),(13.5,.82),(23,.80),(27.8,.98),(33,.90),(37.6,1.12),(41.9,.92),(47,.78),(50,.62),(52.8,.30),(53.5,0))
_bd=np.interp(tt,[k[0] for k in _BK],[k[1] for k in _BK])
BO=_B.boss(56.0-T_SW)*.19
BOf=np.zeros_like(EL); i0=int(T_SW*SR); BOf[i0:]=BO[:len(EL)-i0]
EL=EL+BOf*_bd
add(sfx,_B.crash(1.4,.33),T_SW)      # prato de virada marcando a troca
g_=np.ones_like(tt)
def _ramp(t,a,b,v0,v1): return np.clip((t-a)/(b-a),0,1)*(v1-v0)+v0
g_=np.where((tt>=38.55)&(tt<40.45),_ramp(tt,38.55,40.45,1,.0),g_)       # a música esvazia na tensão do cordão
g_=np.where((tt>=40.45)&(tt<41.15),0.0,g_)                              # silêncio no impacto
g_=np.where((tt>=41.15)&(tt<41.9),_ramp(tt,41.15,41.9,0,1),g_)         # volta suave no tribunal
# na gravação a música sai "abafada", como de um alto-falante pequeno da câmera
a_=np.exp(-2*np.pi*1800/SR); EL_lp=_lf([1-a_],[1,-a_],EL); EL_hp=EL_lp-_lf([1-np.exp(-2*np.pi*300/SR)],[1,-np.exp(-2*np.pi*300/SR)],EL_lp)
w_=np.clip((tt-28.3)/.3,0,1)*np.clip((37.9-tt)/.3,0,1)
EL=EL*(1-w_)+EL_hp*w_*1.3
mus[:len(EL)]+=EL*g_
# jingle final (53-56): acorde de Dó maior 7 cintilando
for k,n in enumerate((72,76,79,83,84)): add(mus,_E.vibes(n,1.3)*.28,53.15+k*.11)

import sys as _s; _s.argv=['x']
from scipy.signal import lfilter
rng=np.random.RandomState(7)
def nz(d): return rng.randn(int(d*SR))
def lpf(x,fc): a=np.exp(-2*np.pi*fc/SR); return lfilter([1-a],[1,-a],x)
def hpf(x,fc): return x-lpf(x,fc)
def bp(x,lo,hi): return lpf(hpf(x,lo),hi)
def env_ad(n,a,r): 
    e=np.ones(n); na=max(1,int(a*SR)); nr=max(1,int(r*SR)); e[:na]=np.linspace(0,1,na); e[-nr:]*=np.linspace(1,0,nr); return e
def tone(f0,f1,d,wave='sin'):
    n=int(d*SR); f=np.linspace(f0,f1,n); ph=2*np.pi*np.cumsum(f)/SR; return np.sin(ph) if wave=='sin' else np.sign(np.sin(ph))*.6
amb=np.zeros(N)
def AM(x,t,g=1.0): add(amb,x,t,g)
def sg(x,t,g=1.0): add(sfx,x,t,g)
# ---- ambiente do tribunal (0-28.4 e 41.9-49.4): sala grande + murmúrio distante + estalos de madeira + cadeira
def roomtone(d): 
    x=lpf(nz(d),380)*.5+hpf(lpf(nz(d),2400),900)*.04
    n=len(x); lfo=.75+.25*np.sin(np.linspace(0,d*1.3,n)); return x*lfo*.8
def murmur(d,lvl=1.0):
    n=int(d*SR); x=bp(nz(d),180,950)*(.45+.55*np.abs(lpf(nz(d)*30,1.6))); return x*lvl*.8
for a,b in ((0,28.4),(41.9,49.4)):
    AM(roomtone(b-a)*.07,a); AM(murmur(b-a,.20),a)
for t in (2.3,6.6,12.0,20.8,25.5,44.5,48.0): sg(lpf(nz(.28)*env_ad(int(.28*SR),.01,.2),700)*.7+tone(190,150,.28)*.15*env_ad(int(.28*SR),.01,.25),t,.35)   # rangidos de madeira/cadeira
for t in (3.9,15.5,21.9): sg(bp(nz(.22),300,1100)*env_ad(int(.22*SR),.02,.15)*.6,t,.3)                                                          # tosse/pigarro distante
# gaveta/papéis (farfalhar) quando o juiz cobra
for t in (9.1,10.5,41.8): sg(hpf(nz(.35),2500)*env_ad(int(.35*SR),.04,.28)*.4,t,.25)
# ---- pizzaria (28.4-41.9): zumbido de lâmpada, chiado de fita (só gravação), música de festa distante, balões rangendo
d=41.9-28.4
AM(hpf(nz(37.75-28.4),3000)*.5,28.4,.035)           # só um leve chiado de fita
for k in range(14): 
    t=29+k*.9+(k%3)*.15; f=(523,659,784,659,587)[k%5]; sg(tone(f,f,.12,'sq')*env_ad(int(.12*SR),.005,.1),t,.025)     # caixinha de música/arcade distante
AM(murmur(d,.2),28.4)
for t in (33.4,33.9,34.5,35.1): sg(hpf(nz(.3),3500)*env_ad(int(.3*SR),.02,.25)*np.sin(np.linspace(0,12,int(.3*SR)))*.5,t,.25)
# ---- passos do Freddy chegando (37.85-38.7) + tecido
for k in range(3): A(S.step(.5),37.9+.33*k,.8)
sg(hpf(nz(.9),1800)*env_ad(int(.9*SR),.2,.5)*.3,37.9,.3)
# ---- SFX por expressão (acompanha a troca de expressão de cada personagem)
import json as _j
def kindsfx(nm,t,who):
    g=.8
    if nm=='raiva': sg(lpf(nz(.7),500)*env_ad(int(.7*SR),.05,.5)*.9+tone(90,55,.7)*.5*env_ad(int(.7*SR),.05,.5),t,.5); sg(hpf(nz(.5),4000)*env_ad(int(.5*SR),.02,.4)*.5,t+.05,.25)
    elif nm=='medo': sg(bp(nz(.35),600,2800)*np.linspace(0,1,int(.35*SR))*env_ad(int(.35*SR),.3,.04),t-.05,.6); sg(tone(1800,1800,.5)*np.sin(np.linspace(0,60,int(.5*SR)))*env_ad(int(.5*SR),.01,.4)*.2,t+.1,.25)
    elif nm=='gritando': A(S.boom(.5,70,.8),t,.55); sg(lpf(nz(.8),900)*env_ad(int(.8*SR),.01,.7)*.6,t,.4)
    elif nm=='alterado': sg(hpf(nz(.6),3000)*env_ad(int(.6*SR),.02,.5)*.5,t,.4); sg(tone(240,200,.25,'sq')*env_ad(int(.25*SR),.01,.2)*.5,t,.2)
    elif nm=='revoltado': A(S.thud(.3,110,.7),t,.55); sg(bp(nz(.25),300,900)*env_ad(int(.25*SR),.02,.2),t,.4)
    elif nm=='vergonha': sg(tone(520,180,.22)*env_ad(int(.22*SR),.005,.2)*.7,t,.55); sg(tone(1200,1500,.18)*env_ad(int(.18*SR),.01,.15)*.3,t+.12,.3)
    elif nm=='disposicao': sg(tone(220,660,.25)*env_ad(int(.25*SR),.01,.2)*.6,t,.5); A(S.pop(.1,900,.35),t+.2,.5)
    elif nm=='malevolente': sg((tone(110,110,1.0)+tone(116,116,1.0)+tone(165,165,1.0))*.3*env_ad(int(1.0*SR),.05,.8),t,.55)
    elif nm=='se_contendo': sg(lpf(nz(.5),1200)*np.sin(np.linspace(0,14,int(.5*SR)))*env_ad(int(.5*SR),.1,.3)*.5,t,.35)
    elif nm=='coitado': sg(tone(480,300,.5)*(.6+.4*np.sin(np.linspace(0,40,int(.5*SR))))*env_ad(int(.5*SR),.03,.4)*.6,t,.45); A(S.squeak(.12,1700,.3),t+.1,.3)
    elif nm=='defensivo': sg(bp(nz(.3),700,2600)*np.linspace(0,1,int(.3*SR))*env_ad(int(.3*SR),.25,.04),t-.04,.5); sg(tone(420,150,.2)*env_ad(int(.2*SR),.005,.18)*.7,t+.35,.45)
    elif nm=='tremendo': sg(tone(130,130,.6)*np.sign(np.sin(np.linspace(0,150,int(.6*SR))))*env_ad(int(.6*SR),.01,.4)*.3,t,.3)

import render2 as R2
for who,ch,fn,g in (('f',R2.CHF,R2.expr_freddy,1.0),('x',R2.CHX,R2.expr_foxy,.9),('b',R2.CHB,R2.expr_bb,.9)):
    for t in ch:
        nm=fn(t+.01)
        if t>.2 and nm not in('boca_fechada',): kindsfx(nm,t,who)
# martelo: eco de tribunal (reverb simples)
# (eco do martelo já está dentro de gavel.py)
# veredito: gasp + murmúrio de plateia + palmas curtas
sg(bp(nz(.5),500,2600)*np.linspace(0,1,int(.5*SR))*env_ad(int(.5*SR),.4,.08),41.9,.5)
sg(murmur(3.6,1.0)*env_ad(int(3.6*SR),.6,1.4),42.5,.55)
for k in range(26): sg(bp(nz(.05),1500,5000)*env_ad(int(.05*SR),.002,.04),45.6+rng.rand()*1.2,.14*(1-k/40))
# câmera: whoosh em cada movimento de zoom/corte
for t in (4.2,5.6,7.8,9.4,13.6,18.3,24.2,27.0,34.0,38.5,40.55): A(S.whoosh(.35,300,2600,.3),t,.32)
# holofotes ligando, revelação do bolo, luz central no juiz, outro
for t in (3.95,23.95): A(S.click(.05,900,.8),t,.7); sg(tone(70,70,.7)*env_ad(int(.7*SR),.02,.5)*.7,t,.45); sg(hpf(nz(.5),5000)*env_ad(int(.5*SR),.05,.4)*.3,t+.05,.25)
A(S.whoosh(.4,300,3000,.35),6.85,.5); A(S.ding(1320,1.6,.5),7.0,.5)
for k in range(9): A(S.ding(1760+k*180,.5,.25),7.15+k*.16,.3)
A(S.riser(1.2,.4,300,2600),7.4,.4)
A(S.whoosh(.35,2500,300,.25),8.72,.4)
A(S.whoosh(.4,300,2600,.3),15.9,.4)
# outro: like
A(S.pop(.14,700,.5),53.1,.8); A(S.whoosh(.5,300,3000,.4),53.0,.6); A(S.ding(1046,1.3,.5),53.3,.6); A(S.ding(1568,1.6,.5),53.55,.6)
for t in (54.0,54.7,55.3): A(S.pop(.1,900,.4),t,.4)
# atuação 29-56: foley dos gestos
A(S.servo(.35,150,420,.3),29.6,.5); A(S.servo(.45,420,200,.3),29.95,.4)                 # Foxy agacha e estica o braço
sg(lpf(nz(.5),700)*np.sin(np.linspace(0,30,int(.5*SR)))*env_ad(int(.5*SR),.05,.4)*.5,31.1,.35); A(S.twang(180,.5,.3),31.4,.3)   # tensão da fita
for t in (32.15,32.5,32.85): A(S.step(.4),t,.55)                                          # BB anda até o bolo
A(S.squeak(.25,520,.3),33.0,.5); A(S.pop(.12,640,.4),33.28,.6)                              # agacha e solta
A(S.whoosh(.5,300,1500,.3),33.5,.4); A(S.squeak(.2,1200,.3),33.8,.4)                       # Foxy é erguido
A(S.thud(.3,110,.7),34.25,.6); A(S.bounce(.4),34.3,.4); A(S.squeak(.12,900,.3),34.45,.3)   # Foxy cai
for t in (36.9,37.25): A(S.step(.4),t,.5)                                                  # BB volta
A(S.thud(.3,90,.6),38.7,.5); sg(hpf(nz(.3),1800)*env_ad(int(.3*SR),.02,.25)*.3,38.7,.25)   # Freddy para pesado
for t in (39.2,39.9): A(S.step(.3),t,.25)                                                  # passos curtos olhando em volta
A(S.squeak(.12,1400,.3),40.25,.45); A(S.squeak(.12,1700,.3),40.3,.4)                       # Foxy e BB olham para cima
A(S.pop(.1,500,.4),40.75,.5)                                                                # Freddy finalmente olha
for t in (42.8,43.0): A(S.whoosh(.25,1800,500,.3),t,.4)                                     # acusações cruzadas
A(S.squeak(.15,1300,.3),43.1,.45); A(S.servo(.3,300,500,.25),42.8,.4)
A(S.thud(.2,100,.5),44.5,.35)                                                               # ombros caem
# gancho (chicote, anel) e balão do BB amarrado no bolo
A(S.whoosh(.18,2400,700,.3),30.12,.5); A(S.clink(.5,.6),30.88,.7); A(S.click(.03,3400,.6),30.9,.6)
for k in range(5): A(S.click(.04,1500+k*160,.3),32.98+k*.06,.5)                       # nó sendo amarrado
A(S.squeak(.35,900,.3),33.4,.4); A(S.whoosh(.9,200,900,.2),33.4,.35)                     # o balão puxa o bolo para cima
# fala: pequenos sons de personagem (Balloon Boy borracha, Foxy servo, Freddy madeira/cadeira)
for t in (18.2,20.2,21.7): A(S.squeak(.12,1500,.3),t,.5)
for t in (13.5,15.2): A(S.servo(.3,160,300,.25),t,.45)

# ducking: reduz música/efeitos de fundo sob a voz (suavizado)
env=np.abs(voz); k=int(.12*SR); env=np.convolve(env,np.ones(k)/k,'same'); env=np.clip(env/np.percentile(env[env>0],90),0,1)
duck=1-.55*env
out=voz*1.0+mus*duck*.9+amb*duck*1.0+sfx*(1-.25*env)
# micro-pausa da música antes da queda
i0=int(40.30*SR); i1=int(40.55*SR); out[i0:i1]-=mus[i0:i1]*duck[i0:i1]*.9
out=np.tanh(out*.9)/np.tanh(.9)
with wave.open('mix2.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out,-1,1)*32767).astype('<i2').tobytes())
print('ok',len(out)/SR)
