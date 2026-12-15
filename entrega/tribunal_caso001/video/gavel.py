"""Martelo de juiz: batida seca de madeira (cabo no bloco), 2 batidas opcionais + eco de sala. Sem nada de construção."""
import numpy as np
from scipy.signal import butter,lfilter
SR=44100
def _bp(x,lo,hi): b,a=butter(2,[lo/(SR/2),hi/(SR/2)],'band'); return lfilter(b,a,x)
def _lp(x,f): b,a=butter(2,f/(SR/2)); return lfilter(b,a,x)
def knock(seed=1,g=1.0,pitch=1.0):
    r=np.random.RandomState(seed); d=.34; n=int(d*SR); t=np.arange(n)/SR
    # 1) transiente: clique curtíssimo da cabeça do martelo na madeira
    cl=_bp(r.randn(n),2200,6500)*np.exp(-t*420)*.55
    # 2) corpo de madeira maciça: modos ressoantes com decaimento rápido (toc seco)
    body=0
    for f,a,k in ((410,1.0,55),(690,.7,70),(1120,.45,95),(1710,.25,130)):
        f*=pitch*(1+.01*r.randn()); body=body+a*np.sin(2*np.pi*f*t+r.rand()*6.28)*np.exp(-t*k)
    # 3) bloco oco embaixo: batida grave curtinha (o "pof" do bloco de som)
    th=np.sin(2*np.pi*(150*pitch)*t*(1-.35*t/d))*np.exp(-t*34)*.9
    y=cl+body*.55+th
    y=y/np.abs(y).max()
    # 4) sala de tribunal: reflexões curtas e escuras (madeira/pedra)
    out=np.zeros(n+int(.7*SR)); out[:n]+=y
    for dl,gg in ((.058,.30),(.121,.2),(.205,.13),(.31,.08),(.46,.045)):
        i=int(dl*SR); out[i:i+n]+=_lp(y,2600-dl*2600)*gg
    return out/np.abs(out).max()*g
def gavel(n=1,gap=.30,seed=1,g=1.0):
    parts=[knock(seed+k,g*(1-.12*k),1-.03*k) for k in range(n)]
    tot=int(((n-1)*gap+.9)*SR); o=np.zeros(tot)
    for k,p in enumerate(parts): i=int(k*gap*SR); o[i:i+len(p)]+=p[:tot-i]
    return o
