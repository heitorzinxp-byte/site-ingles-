"""Parte 2 — sincronia labial: níveis de abertura da boca (0 fechada,1 pequena,2 média,3 aberta) a 30 fps, a partir do áudio de cada fala."""
import numpy as np,json
SR=44100; FPS=30
TL=json.load(open('/tmp/claude-0/s/519464560504/scratchpad/p2v/tl3.json')); voz=np.load('/tmp/claude-0/s/519464560504/scratchpad/p2v/voz3.npy')
def feats(x,i):
    c=int((i/FPS+.030)*SR); h=int(.022*SR); seg=x[max(0,c-h):c+h]
    if len(seg)<h: seg=np.pad(seg,(0,2*h-len(seg)))
    rms=float(np.sqrt((seg**2).mean())); sp=np.abs(np.fft.rfft(seg*np.hanning(len(seg))))**2; fr=np.fft.rfftfreq(len(seg),1/SR); tot=sp.sum()+1e-12
    return rms,float(sp[fr>3500].sum()/tot),float((fr*sp).sum()/tot)
def line_levels(x,n):
    F=[feats(x,i) for i in range(n)]; rms=np.array([f[0] for f in F]); ref=np.percentile(rms[rms>1e-4],92) if (rms>1e-4).any() else 1.0
    L=[]
    for r,hf,cen in F:
        db=20*np.log10(max(r,1e-6)/ref)
        if db<-26: v=0
        elif hf>.45 and db<-5: v=1                 # fricativas (s, f, ch): boca pequena de dentes
        else:
            v=3 if db>-6 else 2 if db>-13 else 1
            if cen<650 and v==3: v=2               # vogais arredondadas (o, u): menos abertura
        L.append(v)
    L=np.array(L)
    # mediana de 3 quadros e remoção de picos de 1 quadro
    M=L.copy()
    for i in range(1,n-1):
        a,b,c=L[i-1],L[i],L[i+1]
        if abs(b-a)>=2 and abs(b-c)>=2 and abs(a-c)<=1: M[i]=int(round((a+c)/2))
    # limite de velocidade: no máx. 2 níveis por quadro (mandíbula tem massa)
    for i in range(1,n):
        if M[i]-M[i-1]>2: M[i]=M[i-1]+2
        if M[i-1]-M[i]>2: M[i]=M[i-1]-2
    return M.tolist()
out={}
for id_,who,t0,d in TL['TL']:
    x=voz[int(t0*SR):int((t0+d)*SR)+SR//10]; n=int(d*FPS)+3; out[id_]=(t0,line_levels(x,n))
json.dump(out,open('/tmp/claude-0/s/519464560504/scratchpad/p2v/vis3.json','w'))
if __name__=='__main__':
    W=TL['words']
    for ln in ('F1','F5','X1','B1'):
        t0,L=out[ln]; print(ln,'dur',len(L)/FPS); print(''.join(str(v) for v in L)); print(' '.join(f"{w['w']}@{w['s']-t0:.2f}" for w in W if w['line']==ln))
