"""Trilha de desafio/chefão (chiptune animado, 156 bpm, Ré menor): lead pulse, baixo triângulo, stabs, bateria de ruído. Original."""
import numpy as np
SR=44100
def mid(m): return 440*2**((m-69)/12)
def pulse(f,d,duty=.5,a=.004,r=.04,g=1.0):
    n=int(d*SR); t=np.arange(n)/SR; y=np.where((t*f)%1<duty,1.,-1.)
    e=np.minimum(1,t/a)*np.minimum(1,np.maximum(0,(d-t))/r); return y*e*g
def tri(f,d,g=1.0):
    n=int(d*SR); t=np.arange(n)/SR; y=2*np.abs(2*((t*f)%1)-1)-1
    return y*np.minimum(1,t/.003)*np.minimum(1,np.maximum(0,(d-t))/.03)*g
def kick(g=1.0):
    n=int(.16*SR); t=np.arange(n)/SR; f=140*np.exp(-t*28)+45; ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t*22)*g
def snare(g=1.0,seed=3):
    n=int(.14*SR); t=np.arange(n)/SR; r=np.random.RandomState(seed)
    return (r.randn(n)*np.exp(-t*30)*.8+np.sin(2*np.pi*190*t)*np.exp(-t*40)*.5)*g
def hat(g=1.0,op=False,seed=5):
    d=.16 if op else .04; n=int(d*SR); t=np.arange(n)/SR; r=np.random.RandomState(seed)
    x=r.randn(n); x=x-np.convolve(x,np.ones(6)/6,'same'); return x*np.exp(-t*(18 if op else 90))*g
def crash(d=1.3,g=1.0):
    n=int(d*SR); t=np.arange(n)/SR; r=np.random.RandomState(9); x=r.randn(n); x=x-np.convolve(x,np.ones(5)/5,'same')
    return x*np.exp(-t*3.2)*(1-np.exp(-t*400))*g
LEAD={ # (passo, duração em passos, nota midi)
 'Dm':[(0,2,74),(2,1,74),(3,1,77),(4,2,81),(6,1,79),(7,1,77),(8,2,74),(10,1,77),(11,1,81),(12,2,84),(14,2,81)],
 'Bb':[(0,2,70),(2,1,74),(3,1,77),(4,2,82),(6,1,81),(7,1,79),(8,2,77),(10,1,74),(11,1,77),(12,2,79),(14,2,77)],
 'C' :[(0,2,72),(2,1,76),(3,1,79),(4,2,84),(6,1,82),(7,1,81),(8,2,79),(10,1,76),(11,1,79),(12,2,81),(14,2,79)],
 'A' :[(0,2,69),(2,1,73),(3,1,76),(4,2,81),(6,1,79),(7,1,76),(8,2,73),(10,1,76),(11,1,81),(12,2,85),(14,2,81)],
}
ROOT={'Dm':50,'Bb':46,'C':48,'A':45}; TRI={'Dm':(0,3,7),'Bb':(0,4,7),'C':(0,4,7),'A':(0,4,7)}
PROG=('Dm','Dm','Bb','C','Dm','Dm','Bb','A')
def boss(dur,bpm=156,g=1.0):
    st=60/bpm/4; N=int(dur*SR); o=np.zeros(N)
    def put(x,t,v=1.0):
        i=int(t*SR)
        if 0<=i<N: e=min(N-i,len(x)); o[i:i+e]+=x[:e]*v
    nb=int(dur/(st*16))+1
    for b in range(nb):
        ch=PROG[b%8]; T0=b*16*st; rep=(b//8)%2
        for s,l,m in LEAD[ch]:
            mm=m+(12 if (rep and b%8 in(4,5) and m<80) else 0)
            put(pulse(mid(mm),l*st*.92,.25,g=.30),T0+s*st)
            if rep: put(pulse(mid(mm-12+ (0 if ch!='Bb' else 0)),l*st*.9,.5,g=.10),T0+s*st)
        r=ROOT[ch]
        for e8 in range(8):   # baixo em colcheias saltitante
            n=r+(12 if e8%4==2 else (7 if e8==7 else 0)); put(tri(mid(n),st*1.8,.55),T0+e8*2*st)
        for s in (2,6,10,14): # stabs fora do tempo
            for k in TRI[ch]: put(pulse(mid(r+24+k),st*.7,.125,g=.075),T0+s*st)
        for s in (0,8,10): put(kick(.9),T0+s*st)
        for s in (4,12): put(snare(.55,3+s),T0+s*st)
        for s in range(0,16,2): put(hat(.10 if s%4 else .07,False,5+s),T0+s*st)
        put(hat(.12,True,77),T0+14*st)
        if b%8==7: # virada de bateria no fim do ciclo
            for k,s in enumerate((12,13,14,15)): put(snare(.5-.04*k,20+k),T0+s*st)
    return o/np.abs(o).max()*g
