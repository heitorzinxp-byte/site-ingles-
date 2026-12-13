"""Trilha e efeitos procedurais (NumPy) do Desafio de Atenção, sincronizados com a linha do tempo e com as falas do Heitor."""
import numpy as np
SR=44100; FPS=30
rng=np.random.RandomState(5)
def env(n,a,r): e=np.ones(n); na=max(1,int(a*SR)); e[:na]=np.linspace(0,1,na); e[na:]=np.exp(-np.arange(n-na)/(r*SR)); return e
def sine(f,d,a=.004,r=.1,fe=None,ph0=0):
    n=int(d*SR); tt=np.arange(n)/SR; ff=f if fe is None else f+(fe-f)*tt/d; return np.sin(2*np.pi*np.cumsum(ff)/SR+ph0)*env(n,a,r)
def pulse(f,d,duty=.25,a=.002,r=.08):
    n=int(d*SR); ph=(np.cumsum(np.full(n,f))/SR)%1.0; return np.where(ph<duty,1.0,-1.0)*env(n,a,r)*.5
def noise(d,a=.002,r=.05): n=int(d*SR); return rng.randn(n)*env(n,a,r)*.5
def hp(x,k=6): return x-np.convolve(x,np.ones(k)/k,'same')
def lp(x,k=12): return np.convolve(x,np.ones(k)/k,'same')
def kick(): return sine(150,.24,.001,.07,fe=42)*1.0+np.pad(noise(.01,.0003,.004)*.3,(0,int(.24*SR)-int(.01*SR)))
def snare(): return hp(noise(.16,.001,.05))*1.2+np.pad(sine(190,.1,.001,.04,fe=140)*.5,(0,int(.16*SR)-int(.1*SR)))
def hat(o=False): return hp(noise(.22 if o else .05,.0005,.09 if o else .016),3)*.55
def crash(): return hp(noise(1.3,.001,.4),3)*.5
def pluck(f,d=.35,g=1): return (sine(f,d,.002,.12)+.4*sine(f*2,d,.002,.06)+.2*sine(f*3,d,.002,.04))*g
def bell(f,d=1.0): return (sine(f,d,.001,.35)+.5*sine(f*2.76,d,.001,.2)+.3*sine(f*5.4,d,.001,.12))*.7
def pop(f=520,d=.09): return sine(f,d,.001,.03,fe=f*2.2)*.9
def boing(f=300,d=.28): return sine(f,d,.004,.12,fe=f*2.2)*.8
def whoosh(d=.5,up=True):
    n=int(d*SR); x=rng.randn(n); k=np.linspace(40,4,n) if up else np.linspace(4,40,n)
    out=np.zeros(n); acc=0.0
    for i in range(n): acc+=(x[i]-acc)/max(1.0,k[i]); out[i]=acc
    return out*np.sin(np.linspace(0,np.pi,n))**1.5*2.5
def riser(d,f0,f1,g=1.0):
    n=int(d*SR); ff=np.linspace(f0,f1,n); s=np.sin(2*np.pi*np.cumsum(ff)/SR); nz=hp(rng.randn(n),4)*.25; a=np.linspace(0,1,n)**2
    return (s*.5+nz)*a*g
def build(N,NF,T0,lamp_frames,V_trig=None,CTA0=576,MB=510,ZE=480):
    M=np.zeros(N); T=lambda f:f/FPS
    def add(t,x,g=1.0):
        i=int(t*SR); j=min(N,i+len(x))
        if 0<=i<N: M[i:j]+=g*x[:j-i]
    t_=np.arange(N)/SR
    # --- tensão (0–12 s): zumbido grave, estalo elétrico, batimentos que aceleram
    drone=(np.sin(2*np.pi*55*t_)+np.sin(2*np.pi*55.8*t_)*.8+np.sin(2*np.pi*110.3*t_)*.3)*.6; drone*=np.clip(.35+t_/12.0*.55,0,1)*np.where(t_<12.0,1,0); M+=drone*.11
    add(0,noise(.35,.001,.12)*np.sin(2*np.pi*np.arange(int(.35*SR))/SR*40),.8)
    hb=3.0
    while hb<11.9: add(hb,sine(62,.16,.004,.06,fe=40),.55); add(hb+.2,sine(58,.14,.004,.05,fe=38),.35); hb+=1.0-0.45*(hb-3)/9
    for f in(210,240,270,300,330):                                          # cada número da contagem: tique agudo + estalo de relógio + pancada
        add(T(f),sine(2100,.1,.001,.02)+sine(1400,.1,.001,.03)*.6,.3); add(T(f),sine(95,.25,.002,.08,fe=50),.8); add(T(f)+.0,pop(900,.05),.25)
    add(8.0,riser(4.0,180,1500),.22)                                       # sobe até a pausa seca
    # --- revelação (369)
    t0=T(369); add(t0,sine(48,1.4,.002,.5,fe=36),.9); add(t0,sum(sine(f,.9,.001,.18)*a for f,a in((523,1),(1180,.7),(1710,.5),(2310,.3))),.33); add(t0,noise(.12,.0005,.03),.7)
    for k,f in enumerate((659,988,1318,1760)): add(t0+.08+k*.14,sine(f,.9,.003,.3),.2)
    add(t0-.02,whoosh(.4,False),.35)
    pad=np.sin(2*np.pi*82*t_)*.5; add(t0,pad[:int(3.6*SR)]*np.linspace(1,0,int(3.6*SR)),.07)
    for k,f in enumerate((392,494,587,784,988)): add(t0+.5+k*.1,pluck(f,.5,.5),.16)     # arpejo de descoberta
    add(T(ZE),np.sin(2*np.pi*55*t_[:int(1.0*SR)])*.5,.05)
    # --- prova: acorde brilhante em "Mandou bem" (510) e subida até a batida
    for k,f in enumerate((440,554.4,659.3,880)): add(T(MB)+k*.07,pluck(f,.5,.7),.2)
    add(T(CTA0-40),riser(1.2,300,2400),.2)
    for k in range(10): add(T(CTA0-28)+k*(1.0/10)*(1-.35*k/10),snare(),.12+.05*k)           # rufar de caixa acelerando
    # --- CTA (576): groove 120 bpm, 15 quadros por tempo
    G0=T(CTA0); beat=.5; END=T(T0)-.02
    add(G0,crash(),.45); add(G0,sine(40,1.2,.003,.6,fe=30),.6)
    chords=[(110,(220,261.6,329.6,440)),(87.3,(174.6,220,261.6,349.2)),(130.8,(261.6,329.6,392,523.3)),(98,(196,246.9,293.7,392))]
    pat=[0,1,2,3,2,1,2,3,0,1,2,3,3,2,1,2]
    nb=int((END-G0)/beat)+1
    for b in range(nb):
        tb=G0+b*beat
        if tb>=END: break
        bar=(b//4)%4; root,arp=chords[bar]; q=b%4
        add(tb,kick(),.75); 
        if q in(1,3): add(tb,snare(),.5)
        add(tb,hat(),.30); add(tb+beat/2,hat(q==3),.3 if q!=3 else .35)
        add(tb,pluck(root,.28,1)*.9,.42); add(tb+beat/2,pluck(root*(2 if q%2 else 1),.2,1),.30)
        for s in range(4): add(tb+s*beat/4,pulse(arp[pat[(q*4+s)%16]]*1.0,.11),.11)
        if q==0: 
            for f in arp: add(tb,sine(f/2,beat*2,.02,.9),.04)
    # corte da groove: queda de fita antes do teaser
    add(END-.02,sine(520,.55,.003,.4,fe=40),.35); add(END-.02,whoosh(.5,False),.25)
    # --- efeitos amarrados às animações do CTA (quadros desde 576)
    ev=lambda k:T(CTA0+k)
    add(ev(3),pop(520),.55); add(ev(3),boing(420,.2),.2)
    for k in range(5): add(ev(20+k*9),pop(700+k*40,.05),.18)                    # digitando...
    add(ev(53),bell(1318,.6),.5); add(ev(53),pop(900),.4)                      # ✓ em "achou"
    add(ev(71),pop(480),.5)                                                    # cronômetro aparece
    for k in range(13): add(ev(72+k*6),sine(2400,.03,.0005,.01),.28)             # tique-taque do cronômetro
    add(ev(143),bell(1568,.9),.55); add(ev(143),boing(300,.3),.2)               # cronômetro para
    add(ev(156),boing(260,.32),.6); add(ev(168),boing(220,.3),.5)               # "achou difícil?" (careta + ?)
    add(ev(210),pop(600),.5); add(ev(210),bell(1760,.5),.3); add(ev(210),hp(noise(.3,.001,.1),4),.2)   # LIKE
    add(ev(233),pop(720),.5); add(ev(233),bell(988,1.0),.55); add(ev(236),bell(1244,.9),.4)            # sino do INSCREVA-SE
    for k in range(6): add(ev(245+k*3),pluck(1046*(1+.12*k),.15,.6),.12)                                 # faíscas finais
    # --- teaser: groove some, passos graves, respiração, zumbido
    for q in range(4): add(T(T0)+q*.42,sine(58,.3,.004,.1,fe=38),.8)
    bre=noise(1.4,.3,.5)*np.sin(2*np.pi*3*np.arange(int(1.4*SR))/SR)**2; bre=np.convolve(bre,np.ones(40)/40,'same'); add(T(T0+2),bre,.5)
    add(T(T0),sine(44,1.2,.3,.5,fe=70),.45)
    for f_ in lamp_frames:
        if f_<NF: add(T(f_),sine(118,.16,.001,.06)*.6+noise(.16,.0005,.05)*.5,.2); add(T(f_+2),sine(1900,.03,.0005,.01),.1)
    return M
