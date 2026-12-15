"""Música de elevador (lounge/bossa suave): piano elétrico, baixo macio, vibrafone e vassourinha. Gerada por código."""
import numpy as np
SR=44100
def mf(m): return 440.0*2**((m-69)/12)
def _env(n,a=.004,k=5.0):
    t=np.arange(n)/SR; e=np.exp(-t*k); na=max(1,int(a*SR)); e[:na]*=np.linspace(0,1,na); return e
def rhodes(m,d,g=1.0):
    n=int(d*SR); t=np.arange(n)/SR; f=mf(m)
    y=np.sin(2*np.pi*f*t)+.38*np.sin(4*np.pi*f*t)*np.exp(-t*4)+.12*np.sin(6*np.pi*f*t)*np.exp(-t*7)+.09*np.sin(2*np.pi*f*7*t)*np.exp(-t*30)
    y*=_env(n,.004,2.6); r=max(1,int(.05*SR)); y[-r:]*=np.linspace(1,0,r); return y*g
def vibes(m,d,g=1.0):
    n=int(d*SR); t=np.arange(n)/SR; f=mf(m)
    y=(np.sin(2*np.pi*f*t)+.18*np.sin(2*np.pi*f*4*t)*np.exp(-t*8))*(1+.28*np.sin(2*np.pi*5.4*t))
    y*=_env(n,.003,3.2); r=max(1,int(.06*SR)); y[-r:]*=np.linspace(1,0,r); return y*g
def bass(m,d,g=1.0):
    n=int(d*SR); t=np.arange(n)/SR; f=mf(m); y=np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t); y*=_env(n,.01,3.5); return y*g
def brush(d,lo=3500,g=1.0):
    n=int(d*SR); x=np.random.RandomState(int(d*1000)).randn(n); a=np.exp(-2*np.pi*lo/SR); x=x-np.convolve(x,[1-a],'same')*0; 
    y=np.diff(x,prepend=0)*np.exp(-np.arange(n)/SR*55); return y*g*.5
# 8 compassos em Dó maior (ii–V–I jazzístico): [baixo, acorde(voicing), melodia por colcheias (None = pausa)]
PROG=[(48,(64,67,71,74),[76,None,79,None,83,81,79,None]),
      (45,(60,64,67,71),[76,None,72,None,76,79,76,None]),
      (50,(65,69,72,76),[77,None,81,None,79,77,76,74]),
      (43,(65,71,76),    [74,None,None,71,74,None,77,None]),
      (52,(67,71,74),    [79,None,83,None,81,79,76,None]),
      (45,(67,73,76),    [73,None,76,None,79,76,73,None]),
      (50,(65,69,72,76), [81,79,77,None,76,74,72,None]),
      (43,(65,71,74),    [71,None,74,None,67,None,None,None])]
def elev(dur,bpm=92,g=1.0):
    N=int(dur*SR)+SR*3; out=np.zeros(N); beat=60.0/bpm; bar=beat*4; nb=int(dur/bar)+2
    def put(x,t,gain=1.0):
        i=int(t*SR)
        if i<0 or i>=N: return
        e=min(N-i,len(x)); out[i:i+e]+=x[:e]*gain
    sw=lambda k: (k//2)*beat+(beat*.5*(.62*2) if k%2 else 0)      # colcheias com swing
    for b in range(nb):
        bs,ch,mel=PROG[b%8]; t0=b*bar
        for k,n in enumerate(ch): put(rhodes(n,1.6),t0+n%3*.012,.20)                       # acorde na cabeça do compasso
        for n in ch: put(rhodes(n,.9),t0+beat*2.5+ (n%3)*.01,.14)                          # contratempo "2 e"
        put(bass(bs,.9),t0,.55); put(bass(bs+7 if b%2 else bs,.7),t0+beat*2,.42); put(bass(bs+12,.45),t0+beat*3.5,.25)
        for k,n in enumerate(mel):
            if n is not None: put(vibes(n,.75),t0+sw(k)*.5*2/1.0*0.5*1.0 if False else t0+(k//2)*beat+(beat*.62 if k%2 else 0),.34)
        for k in range(8): put(brush(.07,5200,1.0),t0+(k//2)*beat+(beat*.62 if k%2 else 0),.03 if k%2 else .018)   # hi-hat de vassourinha
        for q in (1,3): put(brush(.16,2600,1.0),t0+q*beat,.05)                                  # swish no 2 e 4
    # reverb curto (ambiente de saguão)
    for dl,gg in ((.11,.22),(.19,.14),(.31,.08)):
        i=int(dl*SR); out[i:]+=out[:-i]*gg
    out=out[:int(dur*SR)]; return out/ max(1e-6,np.abs(out).max())*g
