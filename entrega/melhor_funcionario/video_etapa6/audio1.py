import sys
import numpy as np,wave,sys
sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/fn7')
import warp
from warp import new_of_old
sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/caso')
import sfxlib as S, elev as EL, gavel as GV
SR=S.SR; TEND=warp.TEND; N=int(TEND*SR)
sfx=np.zeros(N); mus=np.zeros(N)
def add(buf,x,t,g=1.0):
    i=int(new_of_old(t)*SR); x=np.asarray(x)*g
    if i<0 or i>=len(buf): return
    e=min(len(buf)-i,len(x)); buf[i:i+e]+=x[:e]
A=lambda f,t,g=1.0: add(sfx,f,t,g)
def noteb(m,d,g=.3): 
    f=440*2**((m-69)/12); t=S.t_(d); return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-t*5)*g
def scream(d=1.0,g=.4):
    t=S.t_(d); f=1500+500*np.sin(t*18); return S.norm(S.sine(f,d)*np.exp(-t*1.2)+S.hp(S.noise(d),2500)*.25*np.exp(-t*1.5),g)
def crowd(d,g=.3):
    n=S.bp(S.noise(d),300,1800); m=(.6+.4*np.sin(np.linspace(0,d*9,len(n)))); return S.norm(n*m,g)*S.env(len(n),.5,.3)
def rumble(d,g=.5): return S.norm(S.lp(S.noise(d),90)*(.6+.4*np.sin(np.linspace(0,d*30,int(d*SR)))),g)*S.env(int(d*SR),.1,.2)
def scribble(d,g=.35):
    n=S.hp(S.noise(d),2500); m=(np.sin(np.linspace(0,d*60,len(n)))>0)*1.0; return S.norm(n*m,g)
def whistle(d,g=.3,f0=1500,f1=500): return S.norm(S.sine(np.linspace(f0,f1,int(d*SR)),d)*S.env(int(d*SR),.05,.2),g)
# ===== efeitos =====
A(scream(.6,.45),.05); A(S.boom(.6,70,.9),.7,.9); A(S.hit(.4,120,.9),.71,.8); A(S.thud(.25,90,.6),.78,.7); A(S.whoosh(.3,300,2500,.4),.82,.5); A(S.whoosh(.25,2400,600,.4),.95,.5); A(S.ding(260,1.4,.5),.95,.6); A(S.ding(1320,1.0,.4),.95,.5); A(S.static(.25,.5),1.5,.6)

A(S.ding(1200,1.0,.4),2.1,.4); A(S.ding(1500,.8,.3),3.3,.35)                          # troféu brilha
A(S.whoosh(.35,500,3000,.4),5.5,.4); A(S.ding(1300,1.2,.4),5.55,.5)
A(S.whoosh(.4,300,2000,.4),6.6,.5); 
for t in (6.9,7.05,7.2): A(S.thud(.2,110,.5),t,.6)
for t in (7.4,7.62): A(S.click(.05,1800,.6),t,.8)
A(S.flour(.3,.3),7.95,.5)
A(S.whoosh(1.2,300,2500,.5),8.5,.6); A(S.clink(.4,.5),9.1,.7)
add(sfx,np.sum([S.saw(f,.7)*S.env(int(.7*SR),.005,.5) for f in (146.8,185,220,293.7)],0)*.18,10.1,1.0); A(S.twang(196,.9,.5),10.1,.6)
A(S.whoosh(.5,300,3000,.5),10.2,.6); A(S.hit(.3,100,.8),10.9,.8); A(S.flour(.5,.35),10.5,.4)
A(rumble(1.0,.5),12.4,.7); A(rumble(.8,.4),13.0,.5)
A(S.static(.35,.5),13.5,.7); 
# música da caixinha (Freddy) e tensão
box=[76,72,76,79,76,72,76,69]; 
for i in range(26): add(sfx,noteb(box[i%8]+12,.45,.22),14.6+i*.15,1.0)
A(S.click(.1,500,.8),14.52,.7); A(S.sting(1.6,.4),15.3,.5); A(S.heart(3.0,100,.4),15.2,.5)
A(S.ding(1400,.7,.35),18.0,.4)
A(S.whoosh(.4,300,2200,.4),18.4,.5); A(S.thud(.3,110,.8),18.62,.8); A(S.squeak(.3,500,.5),18.7,.6); A(S.whoosh(.4,400,1800,.4),18.72,.5); A(S.whoosh(.5,300,2600,.5),18.95,.6); A(S.thud(.25,100,.6),19.5,.8); A(S.hit(.25,100,.6),19.55,.6)
# parabéns em heavy metal
mel=[(0,.25),(0,.15),(2,.4),(0,.4),(5,.4),(4,.8)]
pf=[98.0,98.0,110.0,98.0,130.8,123.5]; tt=19.55
for (n,(m,d)),f in zip(enumerate(mel),pf):
    add(sfx,S.norm(np.tanh(3*(S.saw(f,.5)+S.sq(f*2,.5)*.5))*S.env(int(.5*SR),.003,.35),.34),tt,1.0); tt+=d+.1
A(S.boom(.5,60,.8),19.5,.5); A(S.pop(.2,600,.6),19.6,.6); A(S.whoosh(.5,600,2500,.3),19.62,.4)
A(S.ding(1400,.7,.35),22.0,.4)
A(S.static(.25,.5),22.5,.6)
for i in range(18): A(S.step(.4),22.6+i*.045,.35)
A(S.whoosh(.5,300,3000,.5),22.9,.5); A(S.static(.2,.5),23.3,.6)
A(S.whoosh(.7,400,2500,.5),23.5,.6); A(S.chain(.5,.5,12),23.52,.7); A(S.clink(.3,.5),23.55,.7); A(S.whoosh(.5,300,2200,.4),23.85,.5); A(S.squeak(.5,500,.5),24.25,.6)
A(S.squeak(.2,900,.3),24.5,.4); A(S.flour(.35,.5),24.62,.6); A(S.pop(.3,300,.7),24.82,.6); A(S.heart(2.0,150,.4),25.0,.5); A(S.ding(1400,.7,.35),25.2,.4)
A(S.thud(.3,80,.8),26.02,.9); A(S.hit(.2,90,.6),26.05,.6); A(S.whoosh(.5,300,2500,.5),26.12,.5)
A(S.flour(.8,.25),27.2,.5); A(S.pop(.2,700,.6),28.2,.5)
A(S.clink(.5,.5),29.0,.6); A(rumble(.9,.5),29.8,.6); A(rumble(1.0,.5),31.0,.6); A(S.squeak(.25,1200,.3),32.0,.4)
for t in (32.6,32.95,33.3): A(S.flour(.2,.4),t,.5); A(S.click(.04,900,.5),t,.5)
A(S.heart(1.5,120,.4),33.0,.4); A(S.coin(.4),33.6,.6); A(S.ding(1760,2.0,.4),33.6,.5); A(S.ding(2200,1.5,.25),33.7,.4)
A(S.static(.25,.5),34.5,.6); A(S.pop(.2,500,.5),35.0,.5)
for t in (35.6,36.3): A(S.step(.4),t,.4)
A(S.click(.06,1600,.7),35.4,.7); A(S.pop(.15,800,.4),35.12,.4); A(scribble(.5,.4),36.95,.8)
A(S.sting(1.4,.45),38.0,.6)
for i in range(8): A(S.squeak(.12,900+i*40,.3),38.5+i*.12,.45)
A(S.hit(.2,80,.8),39.3,.8); A(S.whoosh(.5,2000,3800,.25),39.45,.35); A(S.whoosh(.6,200,1800,.4),40.0,.5)
A(S.whoosh(.4,300,1500,.3),41.0,.5); A(S.sting(2.2,.5),41.15,.6); A(S.click(.05,2000,.6),42.9,.7); A(S.whoosh(.35,400,2000,.35),42.0,.45); A(S.thud(.15,200,.4),42.4,.5)
A(whistle(.9,.3),43.1,.8); 
A(S.click(.06,1500,.7),43.7,.9); A(S.riser(1.2,.5),43.6,.5); A(S.laser(.5,.4),44.1,.5); A(rumble(1.8,.7),44.0,.8)
A(S.static(.2,.5),45.0,.6); A(S.balloon_pop(.5),45.0,.7); A(S.clatter(.8,.6),45.0,.6)
A(crowd(7.5,.5),45.1,.8); A(rumble(7.0,.6),46.0,.6)
A(S.heart(3.4,120,.5),47.0,.5)
A(scream(1.8,.5),50.5,.7); A(S.step(.4),47.7,.4); A(S.whoosh(1.5,200,2000,.5),50.6,.6); A(S.boom(1.2,50,.95),52.0,.9)

# ===== V8: camada nova de som (tempos NOVOS) =====
import r1 as _r1
def AN(f,tn,g=1.0): 
    i=int(tn*SR); x=np.asarray(f)*g
    if i<0 or i>=N: return
    e=min(N-i,len(x)); sfx[i:i+e]+=x[:e]
def nz(d): return S.noise(d)
def swell(d,lo,hi,rate,g=.4):
    n=S.bp(nz(d),lo,hi); t=S.t_(d); return S.norm(n*(.5+.5*np.sin(2*np.pi*rate*t))**1.5,g)*S.env(len(n),.04,.08)
def crunch(g=.5):
    d=.07; n=S.bp(nz(d),1200,7000)*np.exp(-S.t_(d)*45); return S.norm(n,g)
def gulp(g=.5): d=.16; t=S.t_(d); return S.norm(np.sin(2*np.pi*np.cumsum(np.linspace(320,110,len(t)))/SR)*np.exp(-t*12),g)
def splash(d=.3,g=.5): n=S.lp(nz(d),5000)*np.exp(-S.t_(d)*9); return S.norm(n,g)
def scratch(g=.55):
    d=.42; t=S.t_(d); ph=np.cumsum(np.linspace(1600,180,len(t)))/SR; y=(np.sign(np.sin(2*np.pi*ph))*.5+S.bp(nz(d),800,5000)*.4)*np.exp(-t*3.5); return S.norm(y,g)
def horn(d=.7,g=.45):
    t=S.t_(d); f=420+25*np.sin(2*np.pi*12*t); ph=np.cumsum(f)/SR; y=S.lp(np.sign(np.sin(2*np.pi*ph))*.6+np.sin(2*np.pi*ph*2)*.3,3200)*S.env(len(t),.02,.12); return S.norm(y,g)
def trombone(g=.45):
    out=[]
    for f,d in ((311,.45),(294,.45),(277,.45),(233,1.1)):
        t=S.t_(d); fv=f*(1+.012*np.sin(2*np.pi*5.5*t))*(np.linspace(1,.97,len(t)) if d>1 else 1); ph=np.cumsum(fv)/SR
        out.append(S.lp(2*((ph)%1)-1,1100)*S.env(len(t),.03,.12))
    return S.norm(np.concatenate(out),g)
def crickets(g=.3):
    y=np.zeros(int(1.6*SR))
    for k in range(6):
        i=int((.0+k*.22+(.5 if k>=3 else 0)*0)*SR); d=.07; t=S.t_(d); y[i:i+len(t)]+=np.sin(2*np.pi*4300*t)*np.sin(np.pi*t/d)
    return S.norm(y,g)
def cashreg(g=.5): return S.norm(np.concatenate([S.click(.05,2400,1),np.zeros(int(.05*SR)),(S.ding(2093,.9,.6)+S.ding(2637,.8,.4)[:int(.9*SR)] if False else S.ding(2093,.9,.6))])[:int(1.0*SR)],g)
def slide(d=.4,g=.35): return S.norm(S.lp(S.noise(d),1800)*S.env(int(d*SR),.1,.1),g)
def bellshake(g=.3): return S.norm(sum(S.ding(f,.5,.5)*np.exp(-S.t_(.5)*4) for f in (2400,3100)),g)
# --- ambiente contínuo (nunca silêncio): zumbido de lâmpada, murmúrio do salão, fliperama distante
t_all=np.arange(N)/SR
amb=S.norm(S.lp(S.noise(TEND),140),.5)*(.9+.1*np.sin(t_all*2*np.pi*.25))*.10
amb+=np.sin(2*np.pi*120*t_all)*.012+np.sin(2*np.pi*240*t_all)*.006
mur=S.bp(S.noise(TEND),350,1700); mur=mur*(.55+.45*np.sin(2*np.pi*.13*t_all+1))*(.6+.4*np.sin(2*np.pi*.41*t_all)); amb+=S.norm(mur,.10)
for k in range(int(TEND*1.3)):                                      # pios e blips de fliperama ao longe
    tt=np.random.RandomState(k).uniform(0,TEND-1); f=np.random.RandomState(k+99).choice([523,659,784,880,988,1175]); AN(S.blip(f,.06,.07),tt,1.0)
# --- cada fala: marcador de legenda + whoosh curto na troca de câmera
for (a,b,_,txt,*who) in _r1.CAP:
    AN(S.pop(.08,700+hash(txt)%5*90,.3),a-.02,.5); AN(S.whoosh(.22,500,2600,.25),max(0,a-.18),.45)
def ANo(f,tn,g=1.0): AN(f,warp.O13(tn),g)               # tempos do v13 -> tempo novo
# --- piadas e ações (tempos novos)
ANo(scratch(),8.3,.8); ANo(S.ding(1760,.6,.3),8.8,.4)                       # "Quem merece?"
ANo(S.stamp(.5),9.45,.6); ANo(S.whoosh(.3,400,2500,.3),14.9,.5)
ANo(horn(),34.6,.9); ANo(S.pop(.2,500,.5),34.55,.6)                           # parabéns: apito de festa
ANo(crickets(),37.35,.9); ANo(S.squeak(.3,300,.4),37.2,.5)                    # "não é meu aniversário"
ANo(S.stir(.6,.3),37.8,.5)
for k,tt in enumerate((40.6,40.85,41.1,41.3)): ANo(S.step(.45),tt,.8)       # Chica chegando
for k in range(3): ANo(swell(.28,700,3200,3.5,.5),41.2+k*.38,.9)             # pano esfregando 3x
ANo(S.pop(.25,350,.5),42.9,.8); ANo(S.thud(.2,200,.4),43.05,.6)               # boné na cabeça
for tt in (43.5,44.7): ANo(slide(.45,.4),tt,.8); ANo(S.clink(.3,.45),tt+.4,.7)  # prato vai e volta
ANo(splash(.35,.5),39.32,.9); ANo(S.squeak(.2,1500,.3),39.3,.5)               # refrigerante
for k in range(7): ANo(crunch(.5),47.35+k*.2,.9)                              # menino mastiga
ANo(gulp(),48.9,.9)
ANo(S.coin(.4),39.75,.6); ANo(S.heart(2.0,110,.5),49.4,.6)                    # tensão da prancheta
for tt in (50.2,50.5,51.1,51.6): ANo(S.scribble if False else scribble(.12,.3),tt,.7)
ANo(cashreg(),51.9,.8) if False else None
for tt in (57.95,58.6,59.2): ANo(S.click(.05,900,.7),tt,.9)
ANo(bellshake(),58.8,.9); ANo(S.stamp(.5),58.9,.7); ANo(S.hit(.3,100,.8),59.6,.9)
ANo(S.ding(1400,.7,.4),61.5,.6)
for tt in (62.5,62.8,63.1): ANo(S.step(.4),tt,.5)
sfx_amb=amb

# ===== música de fundo =====
m=EL.elev(TEND,92,1.0); m=m[:N] if len(m)>=N else np.pad(m,(0,N-len(m)))
def dip(a,b,lv): 
    i,j=int(new_of_old(a)*SR),int(new_of_old(b)*SR); m[i:j]*=lv
dip(14.4,18.6,.0); dip(19.0,21.6,.08); dip(37.9,41.2,.1); dip(43.5,52.6,.0); dip(24.0,24.5,.0)
for a,b in ((13.5,14.4),(18.6,19.0),(21.6,22.5)): pass
dc=np.ones(N); 
for a,b in ((43.4,44.0),): pass
tension=np.zeros(N)
add(tension,S.hum(14.0,55,.25),warp.O13(38.0),.6)
mus=m*.55+tension
# ===== Etapa 2: cortes secos, notas do Golden, olhar do Freddy =====
import json as _J
_cl=sorted(_J.load(open('voz2.json'))['clips'],key=lambda c:c['s']); _pw=None
for c_ in _cl:
    if _pw is not None and c_['who']!=_pw and c_['s']>2.0: A(S.whoosh(.14,900,3500,.3),max(0,c_['s']-.03),.35)      # "vuf" em cada troca de quem fala
    _pw=c_['who']
_SH=warp.D-20.112; A(S.whoosh(.22,400,4500,.5),30.39+_SH,.7); A(S.thud(.12,140,.5),30.4+_SH,.5)      # splash do refrigerante no rosto (30,39 s)
A(S.hit(.4,110,.9),31.712+_SH,.9); A(S.thud(.3,70,.8),31.715+_SH,.7)      # impacto do quadril da Chica no Foxy (congela 3 quadros)
for t_ in (23.76+_SH,27.6+_SH,30.8+_SH,warp.new_of_old(33.9)):
    A(scribble(.4,.3),t_+.03,.6); A(S.click(.05,1800,.5),t_+.38,.7); A(S.thud(.12,160,.5),t_+.41,.6)      # escrita + carimbo
A(S.sting(.5,.4),warp.new_of_old(33.9)+.388,.45); A(S.step(.3),warp.new_of_old(33.9)+.588,.3)                                                         # Freddy olha o troféu
for t_ in (57.015,58.515,60.015,61.515): A(S.sting(.35,.5),t_,.5); A(S.whoosh(.12,700,3000,.3),t_-.03,.4) # closes de pânico
import r2 as _R2
for _i in range(4): AN(S.sting(.3,.5),_R2.TFRZ+_i*(_R2.TSCR-_R2.TFRZ)/4,.5); AN(S.whoosh(.1,700,3000,.3),_R2.TFRZ+_i*(_R2.TSCR-_R2.TFRZ)/4-.02,.4)   # 4 closes gritando
AN(S.boom(1.0,55,.95),_R2.TSCR,.95); AN(S.hit(.3,90,.9),_R2.TSCR,.9); AN(S.whoosh(.25,300,2500,.5),_R2.TSCR-.05,.5)   # impacto da cartela (zoom de soco)
# fade de entrada/saída
mus*=np.minimum(1,np.arange(N)/(SR*.4))
# ===== vozes (do usuário) + abaixa música e efeitos enquanto alguém fala =====
voz=np.zeros(N); duck=np.ones(N); sd=np.ones(N); mduck=np.ones(N); _EX={round(e_['s'],3):e_ for e_ in warp.EXTRA}
for x,t0,w in warp.clips():
    _a=x[np.abs(x)>.02]; _r=np.sqrt(np.mean(_a**2)) if len(_a) else 1e-3
    _g=min(10**((-19-20*np.log10(_r+1e-9))/20),3.5,.97/(np.abs(x).max()+1e-9))      # nivela todas as falas (menino e Chica estavam muito baixos)
    x=x*_g*(2.4 if (w=='M' and t0>50) else 2.0 if (w=='G' and t0>50) else 1.0)      # menino (51 s) e Golden (53 s) no fim estavam baixos: +7.6 / +6 dB
    x=np.clip(x,-.97,.97)
    _e6=_EX.get(round(t0,3))
    if _e6 is not None:                                          # Etapa 6: mesmo nivel das falas existentes (+3 dB nos sussurros f1-f3); so a musica abaixa (-8 dB), volta em 0,2 s
        _rm=np.sqrt(np.mean(x**2))+1e-9; x=x*(10**((-10.5+_e6['boost_db'])/20)/1.5)/_rm       # mesmo nivel do menino/Golden do final (-10,5 dB na trilha de voz); sussurros +3 dB
        _ax=np.abs(x); x=np.where(_ax>.8,np.sign(x)*(.8+.17*np.tanh((_ax-.8)/.17)),x)         # limitador suave, sem estourar
        i=int(t0*SR); e=min(N,i+len(x)); voz[i:e]+=x[:e-i]
        _r2=int(.15*SR); _j0=max(0,i-int(.05*SR)); sd[_j0:e]=np.minimum(sd[_j0:e],.5)      # efeitos e ambiente -6 dB so durante a fala (nada e removido)
        for q_ in range(_r2):
            if e+q_<N: sd[e+q_]=min(sd[e+q_],.5+.5*q_/_r2)
        r_=int(.2*SR); j0=max(0,i-int(.05*SR)); mduck[j0:e]=np.minimum(mduck[j0:e],.398)
        for q_ in range(r_): 
            if e+q_<N: mduck[e+q_]=min(mduck[e+q_],.398+(1-.398)*q_/r_)
        continue
    i=int(t0*SR); e=min(N,i+len(x)); voz[i:e]+=x[:e-i]*1.0
    j0=max(0,i-int(.12*SR)); j1=min(N,e+int(.25*SR)); duck[j0:j1]=np.minimum(duck[j0:j1],.30)
    if t0>50 and w in ('M','G'): duck[j0:j1]=np.minimum(duck[j0:j1],.12); sd[j0:j1]=.35
k=int(.12*SR); duck=np.convolve(duck,np.ones(k)/k,mode='same'); sd=np.convolve(sd,np.ones(k)/k,mode='same'); mus[int(59.0*SR):]*=np.linspace(.5,.3,N-int(59.0*SR))      # trilha do final mais baixa
mix=mus*duck*mduck+amb*(.55+.45*duck)*sd+sfx*(.55+.45*duck)*1.7*sd+voz*1.5
mix=np.tanh(mix*1.1)*.92
pk=np.abs(mix).max(); mix=mix/pk*.9
with wave.open('mix1.wav','w') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype('<i2').tobytes())
print('audio ok',round(pk,2))
if 'dbg2' in sys.argv:
    rr=lambda sg,a,b:round(20*np.log10(np.sqrt(np.mean(sg[int(a*SR):int(b*SR)]**2))+1e-9),1)
    vz=voz*1.5; mu=mus*duck*mduck; sf=sfx*(.55+.45*duck)*1.7*sd; am=amb*(.55+.45*duck)*sd
    for e_ in warp.EXTRA:
        a,b=e_['s'],e_['s']+e_['dur']; print(e_['name'],'voz',rr(vz,a,b),'mus',rr(mu,a,b),'sfx',rr(sf,a,b),'amb',rr(am,a,b))
    for nm,a,b in (('menino',51.1,52.0),('golden',53.2,56.1)): print(nm,'voz',rr(vz,a,b),'sfx',rr(sf,a,b),'mus',rr(mu,a,b))
import sys
if 'dbg' in sys.argv:
    for nm,sg in (('mus',mus*duck),('sfx',sfx*(.55+.45*duck)*1.7*sd),('amb',amb*(.55+.45*duck)),('voz',voz*1.5)):
        print(nm,[round(20*np.log10(np.sqrt(np.mean(sg[int(a*SR):int((a+2)*SR)]**2))+1e-9),1) for a in (49,51,53,55,57,60,63,65)])
