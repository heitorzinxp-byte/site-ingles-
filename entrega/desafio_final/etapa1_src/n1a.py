import sys,json,wave,numpy as np,subprocess
sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/caso')
import sfxlib as S, elev as EL
SR=S.SR; P2='/tmp/claude-0/s/519464560504/scratchpad/p2n'
T=json.load(open(P2+'/timeline.json')); TEND=T['TEND']; N=int(TEND*SR)
voz=np.zeros(N); duck=np.ones(N); mus=np.zeros(N); sfx=np.zeros(N)
def add(buf,x,t,g=1.0):
    i=int(t*SR); x=np.asarray(x)*g; e=min(len(buf),i+len(x))
    if i>=0 and e>i: buf[i:e]+=x[:e-i]
m=EL.elev(TEND,100,1.0); mus[:]=m[:N]*.55 if len(m)>=N else np.pad(m,(0,N-len(m)))*.55
for l in T['lines']:
    x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',l['wav'],'-f','f32le','-ac','1','-ar',str(SR),'-']),dtype='<f4').copy()
    a=x[np.abs(x)>.02]; r=np.sqrt(np.mean(a**2)) if len(a) else 1e-3
    g=min(10**((-19-20*np.log10(r+1e-9))/20),3.5,.97/(np.abs(x).max()+1e-9)); x=x*g
    i=int(l['t0']*SR); e=min(N,i+len(x)); voz[i:e]+=x[:e-i]
    j0=max(0,i-int(.12*SR)); j1=min(N,e+int(.25*SR)); duck[j0:j1]=np.minimum(duck[j0:j1],.30)
k=int(.12*SR); duck=np.convolve(duck,np.ones(k)/k,mode='same')
add(sfx,S.sting(.8,.5),0.0,.5)                                   # abertura
mus*=np.minimum(1,np.arange(N)/(SR*.4)); mus*=np.minimum(1,(N-np.arange(N))/(SR*1.2))
mix=mus*duck+sfx+voz*1.5; mix=np.tanh(mix*1.1)*.92; mix=mix/np.abs(mix).max()*.9
with wave.open(P2+'/mix1.wav','w') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype('<i2').tobytes())
print('audio ok',TEND)
