"""Trilha de investigação/detetive (noir, Dó menor, 104 bpm): contrabaixo andando, pizzicato 'sorrateiro', vassourinha, pad tenso. Original."""
import numpy as np
SR=44100
def mid(m): return 440*2**((m-69)/12)
def pluck(f,d,g=1.0,bright=1.0):
    n=int(d*SR); t=np.arange(n)/SR; y=0
    for h,a in ((1,1.0),(2,.5),(3,.28*bright),(4,.16*bright),(5,.09*bright),(6,.05*bright)): y=y+a*np.sin(2*np.pi*f*h*t)*np.exp(-t*(7+h*5.5))
    return y*np.minimum(1,t/.002)*g
def upright(f,d,g=1.0):
    n=int(d*SR); t=np.arange(n)/SR; y=np.sin(2*np.pi*f*t)*np.exp(-t*6.5)+.5*np.sin(2*np.pi*f*2*t)*np.exp(-t*10)+.2*np.sin(2*np.pi*f*3*t)*np.exp(-t*14)
    return y*np.minimum(1,t/.004)*g
def brush(g=1.0,seed=1):
    n=int(.14*SR); t=np.arange(n)/SR; r=np.random.RandomState(seed); x=r.randn(n); x=x-np.convolve(x,np.ones(8)/8,'same')
    x=np.convolve(x,np.ones(3)/3,'same'); return x*np.exp(-t*26)*np.minimum(1,t/.006)*g
def tick(g=1.0):
    n=int(.03*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*1900*t)*np.exp(-t*220)*g
PROG=('Cm','Cm','Fm','Fm','G7','G7','Cm','G7')
BASS={'Cm':(36,39,43,46),'Fm':(41,44,48,47),'G7':(43,47,50,53)}
MEL=[ [(0,1,60),(2,1,62),(3,1,63),(4,2,67),(8,1,66),(10,1,67),(12,2,63)],
      [(0,1,60),(2,1,62),(3,1,63),(4,1,67),(6,1,70),(8,4,67)],
      [(0,1,65),(2,1,67),(3,1,68),(4,2,72),(8,1,71),(10,1,72),(12,2,68)],
      [(0,1,65),(2,1,67),(3,1,68),(4,1,72),(6,1,75),(8,4,72)],
      [(0,2,67),(2,1,71),(3,1,74),(4,2,71),(8,1,68),(10,1,67),(12,2,65)],
      [(0,1,67),(2,1,71),(4,2,74),(8,2,72),(10,1,71),(12,2,68)],
      [(0,2,63),(2,1,67),(4,1,72),(6,1,67),(8,4,60)],
      [(0,1,67),(2,1,66),(4,1,67),(6,1,71),(8,1,74),(10,1,71),(12,2,67)] ]
CH={'Cm':(48,51,55),'Fm':(53,56,60),'G7':(55,59,62,65)}
def detective(dur,bpm=104,g=1.0):
    st=60/bpm/4; N=int(dur*SR); o=np.zeros(N)
    def put(x,t,v=1.0):
        i=int(t*SR)
        if 0<=i<N: e=min(N-i,len(x)); o[i:i+e]+=x[:e]*v
    for b in range(int(dur/(st*16))+1):
        ch=PROG[b%8]; T0=b*16*st; sw=lambda s: s*st+(st*.28 if s%2 else 0)     # swing leve
        for q,n in enumerate(BASS[ch]): put(upright(mid(n),st*3.4,.9),T0+q*4*st)
        for s,l,m in MEL[b%8]:
            put(pluck(mid(m),max(.16,l*st*.9),.55,1.0),T0+sw(s))
            if (b//8)%2 and s in(0,4,8): put(pluck(mid(m-12),l*st*.9,.18,.6),T0+sw(s))   # 2ª volta: dobra grave
        for k,n in enumerate(CH[ch]): put(pluck(mid(n),st*2.2,.16,.4),T0+8*st+k*.012)     # stab no tempo 3
        for s in (4,12): put(brush(.20,3+s),T0+s*st); put(tick(.14),T0+s*st)                # vassourinha + estalo no 2 e 4
        for s in (0,6,10): put(brush(.05,9+s),T0+s*st)
        for k,n in enumerate(CH[ch]):                                                         # pad tenso muito baixo
            nn=int(st*16*SR); t=np.arange(nn)/SR; put(np.sin(2*np.pi*mid(n-12)*t)*(.5+.5*np.sin(2*np.pi*.35*t+k))*np.minimum(1,t/.8)*np.minimum(1,(st*16-t)/.8)*.05,T0)
    return o/np.abs(o).max()*g
