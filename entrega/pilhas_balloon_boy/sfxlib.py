import numpy as np
from scipy import signal
SR=44100; R=np.random.RandomState(5)
def t_(d): return np.arange(int(d*SR))/SR
def env(n,a=.005,r=.05,curve=1.):
    e=np.ones(n); na=max(1,int(a*SR)); nr=max(1,int(r*SR)); e[:na]=np.linspace(0,1,na); e[-nr:]*=np.linspace(1,0,nr)**curve; return e
def lp(x,f,o=2): b,a=signal.butter(o,min(f,SR/2-100)/(SR/2)); return signal.lfilter(b,a,x)
def hp(x,f,o=2): b,a=signal.butter(o,f/(SR/2),'high'); return signal.lfilter(b,a,x)
def bp(x,f0,f1,o=2): b,a=signal.butter(o,[f0/(SR/2),min(f1,SR/2-100)/(SR/2)],'band'); return signal.lfilter(b,a,x)
def noise(d): return R.randn(int(d*SR))
def sine(f,d,ph=0): t=t_(d); return np.sin(2*np.pi*f*t+ph) if np.isscalar(f) else np.sin(2*np.pi*np.cumsum(f)/SR+ph)
def sweep(f0,f1,d,exp=True):
    t=t_(d); f=f0*(f1/f0)**(t/d) if exp else f0+(f1-f0)*t/d; return np.sin(2*np.pi*np.cumsum(f)/SR)
def saw(f,d): t=t_(d); return 2*((f*t)%1)-1
def sq(f,d,duty=.5): t=t_(d); return np.where((f*t)%1<duty,1.,-1.)
def norm(x,g=.8): m=np.abs(x).max(); return x*(g/m) if m>0 else x
def whoosh(d=.6,f0=300,f1=3500,g=.7): n=noise(d); y=np.zeros_like(n); 
def whoosh(d=.6,f0=300,f1=3500,g=.7):
    n=noise(d); t=t_(d); out=np.zeros(len(t)); seg=24
    for i in range(seg):
        a=int(i*len(t)/seg); b=int((i+1)*len(t)/seg); f=f0*(f1/f0)**(i/seg); out[a:b]=bp(n,f*.7,f*1.4,2)[a:b]
    e=np.sin(np.pi*np.linspace(0,1,len(t)))**1.5; return norm(out*e,g)
def boom(d=1.2,f=55,g=.9): t=t_(d); y=sine(np.linspace(f*2.4,f,len(t))**1,d)*np.exp(-t*3.2); y+=lp(noise(d),200)*np.exp(-t*8)*.8; y+=.4*sine(f*.5,d)*np.exp(-t*2.2); return norm(y*env(len(t),.002,.2),g)
def hit(d=.35,f=140,g=.8): t=t_(d); y=sine(np.linspace(f*3,f,len(t)),d)*np.exp(-t*14); y+=hp(noise(d),1800)*np.exp(-t*40)*.4; return norm(y,g)
def sting(d=1.6,g=.7,notes=(220,233.1,329.6,466.2)):
    t=t_(d); y=sum(saw(f,d)*.3+sq(f*1.005,d)*.2 for f in notes); y=lp(y,2200)*np.exp(-t*2.4)*(1-np.exp(-t*80)); return norm(y,g)
def riser(d=3.,g=.6,f0=120,f1=2400):
    n=noise(d); t=t_(d); y=sweep(f0,f1,d)*.5+sweep(f0*1.5,f1*1.5,d)*.3
    out=np.zeros(len(t)); seg=40
    for i in range(seg):
        a=int(i*len(t)/seg); b=int((i+1)*len(t)/seg); out[a:b]=bp(n,f0*(f1/f0)**(i/seg)*.6,f0*(f1/f0)**(i/seg)*1.6)[a:b]
    y=(y+out*.8)*(t/d)**1.6; return norm(y*env(len(t),.01,.05),g)
def click(d=.03,f=2200,g=.5): t=t_(d); return norm(sine(f,d)*np.exp(-t*160)+hp(noise(d),3000)*np.exp(-t*220)*.5,g)
def pop(d=.14,f=520,g=.6): t=t_(d); return norm(sine(np.linspace(f*1.8,f,len(t)),d)*np.exp(-t*30)+hp(noise(d),2500)*np.exp(-t*90)*.3,g)
def tick(d=.05,g=.5): t=t_(d); return norm(bp(noise(d),1500,5000)*np.exp(-t*100),g)
def glitch(d=.5,g=.6):
    n=noise(d); y=np.zeros(len(n)); p=0
    while p<len(n):
        L=int(R.uniform(.004,.04)*SR); y[p:p+L]=n[p:p+L]*R.uniform(.2,1)*(R.rand()>.35); p+=L+int(R.uniform(0,.02)*SR)
    y=hp(y,500)+.3*sq(R.choice([90,120,180]),d)*(R.rand(len(n))>.5); return norm(y*env(len(n),.002,.08),g)
def static(d=1.,g=.4): return norm(hp(noise(d),800)*(.6+.4*np.sin(np.linspace(0,60,int(d*SR)))),g)
def servo(d=.5,f0=180,f1=420,g=.5):
    t=t_(d); f=np.linspace(f0,f1,len(t)); y=saw(1,d)*0; y=np.sin(2*np.pi*np.cumsum(f)/SR)+.5*np.sin(4*np.pi*np.cumsum(f)/SR); y*=(0.6+.4*np.sin(2*np.pi*38*t)); y=lp(y,2500)+hp(noise(d),3000)*.05; return norm(y*env(len(t),.03,.08),g)
def chain(d=.5,g=.55,hits=9):
    y=np.zeros(int(d*SR))
    for i in range(hits):
        s=int(R.uniform(0,d-.06)*SR); f=R.uniform(2500,6000); h=bp(noise(.06),f,f*1.5)*np.exp(-t_(.06)*60)+.4*sine(R.choice([3100,4200,5300]),.06)*np.exp(-t_(.06)*70); y[s:s+len(h)]+=h*R.uniform(.4,1)
    return norm(y,g)
def twang(f=330,d=.9,g=.55):
    n=int(SR/f); buf=R.uniform(-1,1,n); out=np.zeros(int(d*SR))
    for i in range(len(out)): out[i]=buf[i%n]; buf[i%n]=.5*(buf[i%n]+buf[(i+1)%n])*.996
    return norm(out*env(len(out),.001,.2),g)
def squeak(d=.4,f=900,g=.45):
    t=t_(d); vib=1+.12*np.sin(2*np.pi*(14+20*t)*t); fr=np.linspace(f,f*1.6,len(t))*vib; y=np.sin(2*np.pi*np.cumsum(fr)/SR)+.4*np.sin(4*np.pi*np.cumsum(fr)/SR); y*=(1+.5*np.sin(2*np.pi*70*t)); return norm(lp(y,5000)*env(len(t),.02,.12),g)
def balloon_pop(g=.7): d=.25; t=t_(d); return norm(hp(noise(d),400)*np.exp(-t*34)+sine(110,d)*np.exp(-t*18)*.6,g)
def thud(d=.3,f=90,g=.7): t=t_(d); return norm(sine(np.linspace(f*1.8,f,len(t)),d)*np.exp(-t*16)+lp(noise(d),300)*np.exp(-t*40)*.3,g)
def bounce(g=.55): y=np.zeros(int(.9*SR)); 
def bounce(g=.55):
    y=np.zeros(int(1.0*SR)); t0=0.; v=1.
    for i in range(5): s=int(t0*SR); h=thud(.22,110+i*15,g*v); y[s:s+len(h)]+=h; t0+=.26*(.62**i)+.04; v*=.55
    return y
def snip(g=.6): y=np.zeros(int(.4*SR)); y[:int(.05*SR)]+=click(.05,3800,.7)[:int(.05*SR)]; s=int(.07*SR); h=click(.06,3000,.8); y[s:s+len(h)]+=h; r=sine(5200,.3)*np.exp(-t_(.3)*14)*.25; y[:len(r)]+=r; return norm(y,g)
def spark(d=.5,g=.5):
    y=np.zeros(int(d*SR))
    for i in range(int(d*40)): s=R.randint(0,len(y)-300); y[s:s+200]+=hp(R.randn(200),4000)*np.exp(-np.arange(200)/40)*R.uniform(.3,1)
    return norm(y,g)
def clink(d=.5,g=.55):
    t=t_(d); y=sum(sine(f,d)*np.exp(-t*k)*a for f,k,a in ((1800,12,1),(2900,18,.6),(4300,25,.4),(5600,30,.3))); return norm(y,g)
def step(g=.5): return thud(.14,150,g)
def stamp(g=.8): return norm(boom(.7,70,.9)+hit(.2,200,.6)[:int(.7*SR)].tolist()+[0]*0 if False else boom(.7,70,.9),g)
def ding(f=880,d=1.2,g=.5): t=t_(d); y=sine(f,d)*np.exp(-t*3.5)+.4*sine(f*2.76,d)*np.exp(-t*7)+.25*sine(f*5.4,d)*np.exp(-t*11); return norm(y,g)
def hum(d=4.,f=60,g=.35):
    t=t_(d); y=sine(f,d)+.5*sine(f*2,d)+.25*sine(f*3,d); y+=lp(noise(d),500)*.4; y*=(.85+.15*np.sin(2*np.pi*.5*t)); return norm(y*env(len(t),.4,.4),g)
def heart(d=3.,bpm=75,g=.6):
    y=np.zeros(int(d*SR)); p=0.
    while p<d-.4: 
        for off,v in ((0,1),(.22,.65)): s=int((p+off)*SR); h=thud(.2,70,v); y[s:s+len(h)]+=h
        p+=60/bpm
    return norm(y,g)
def rattle(d=.5,g=.5): y=np.zeros(int(d*SR)); 
def rattle(d=.5,g=.5):
    y=np.zeros(int(d*SR))
    for i in range(int(d*30)): s=R.randint(0,len(y)-900); y[s:s+800]+=bp(R.randn(800),400,2500)*np.exp(-np.arange(800)/150)*R.uniform(.3,1)
    return norm(y,g)
def clatter(d=.6,g=.55): return norm(rattle(d,1)+chain(d,.6,10),g)
def flour(d=.6,g=.5): n=lp(noise(d),3500)*np.exp(-t_(d)*5); return norm(n*env(len(n),.01,.2),g)
def stir(d=1.,g=.4):
    y=np.zeros(int(d*SR)); 
    for i in range(int(d*7)): s=int(i/7*SR); h=bp(noise(.12),800,3000)*np.hanning(int(.12*SR)); y[s:s+len(h)]+=h
    return norm(y,g)
def laser(d=.18,g=.35): t=t_(d); return norm(sweep(1800,300,d)*np.exp(-t*8)*(sq(40,d)*.3+.7),g)
def coin(g=.4): y=np.concatenate([sq(988,.07)*np.exp(-t_(.07)*10),sq(1319,.25)*np.exp(-t_(.25)*8)]); return norm(y,g)
def button(g=.45): return norm(click(.04,1200,1)+sq(660,.06)*np.exp(-t_(.06)*40)*.6 if False else click(.04,1400,1),g)
def gameover(g=.4):
    y=np.concatenate([sq(f,.18)*np.exp(-t_(.18)*6) for f in (392,330,262,196)]); return norm(y,g)
def blip(f=660,d=.08,g=.35): return norm(sq(f,d)*np.exp(-t_(d)*20),g)
# ---------------- música
def pad(chord,d,g=.35,det=.004,f_lp=1400):
    t=t_(d); y=np.zeros(len(t))
    for f in chord:
        for dt in (-det,0,det): y+=saw(f*(1+dt),d)*.33
    y=lp(y,f_lp)*(1-np.exp(-t*3))*np.exp(-np.maximum(0,t-(d-.6))*5); return norm(y,g)
def bass(f,d,g=.5): t=t_(d); return norm((sine(f,d)+.4*saw(f,d))*np.exp(-t*3.5)*(1-np.exp(-t*200)),g)
def mus_invest(d,bpm=96,g=.6):
    """pulso de mistério em Lá menor (investigação)"""
    y=np.zeros(int(d*SR)); beat=60/bpm; prog=[(110,(220,261.6,329.6)),(87.3,(174.6,220,261.6)),(98,(196,246.9,293.7)),(82.4,(164.8,207.7,246.9))]
    bars=int(d/(beat*4))+1
    for b in range(bars):
        root,ch=prog[b%4]; t0=b*beat*4
        for k in range(8):
            s=int((t0+k*beat/2)*SR)
            if s<len(y): h=bass(root,beat*.45,.5 if k%2==0 else .3); y[s:s+len(h)]+=h[:len(y)-s]
        s=int(t0*SR); pd=pad(ch,beat*4,.28,f_lp=900); y[s:s+len(pd)]+=pd[:max(0,len(y)-s)]
        for k in range(16):
            s=int((t0+k*beat/4)*SR); 
            if k%2==1 and s<len(y): h=tick(.04,.1); y[s:s+len(h)]+=h[:len(y)-s]
        for k,note in ((3,ch[2]*2),(5,ch[1]*2),(6,ch[2]*2),(7,ch[0]*2)):
            s=int((t0+k*beat/2)*SR)
            if s<len(y): h=twang(note,.5,.18); y[s:s+len(h)]+=h[:len(y)-s]
    return norm(y,g)
def mus_tension(d,g=.6):
    t=t_(d); y=pad((110,116.5,164.8),d,.5,.008,700)+pad((220,233.1,329.6),d,.3,.01,1200)*(t/d)
    y=y*(.5+.5*t/d)+heart(d,70+40*0,.5)*(.4)+lp(noise(d),400)*.1*(t/d)
    for k in range(int(d*2)):
        s=int(k*.5*SR); h=tick(.05,.12*(1+t[min(s,len(t)-1)]/d)); y[s:s+len(h)]+=h[:len(y)-s]
    for k in range(int(d/ .75)):
        s=int(k*.75*SR); h=bass(55+ (k%2)*5,.5,.45*(.4+.6*t[min(s,len(t)-1)]/d)); y[s:s+len(h)]+=h[:len(y)-s]
    return norm(y,g)
def mus_hook(d,g=.6):
    y=np.zeros(int(d*SR)); t=t_(d)
    for k in range(int(d*4)):
        s=int(k*.25*SR); h=tick(.05,.25); y[s:s+len(h)]+=h[:len(y)-s]
    for k in range(int(d/.5)):
        s=int(k*.5*SR); h=bass(55,.4,.55); y[s:s+len(h)]+=h[:len(y)-s]
    y+=pad((110,130.8,164.8),d,.4,.006,800)*(t/d)**.6
    return norm(y,g)
def mus_end(d,g=.6):
    y=np.zeros(int(d*SR))
    for k,(f,v) in enumerate(((220,1),(277.2,.8),(329.6,.8),(440,1))): 
        s=int(k*.16*SR); h=twang(f,.7,.35*v); y[s:s+len(h)]+=h[:len(y)-s]
    y+=pad((110,138.6,164.8,220),d,.4,.005,1600)
    return norm(y,g)
