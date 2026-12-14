import subprocess,numpy as np,json,wave,unicodedata,re
SR=44100
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
rms=lambda x: float(np.sqrt((x[np.abs(x)>.01]**2).mean()))
a1=load('aud1.mp3'); a2=load('aud2.mp3'); W1=json.load(open('aud1.json'))['words']; W2=json.load(open('aud2.json'))['words']
# aud1: corta silêncio final
e=np.sqrt(np.convolve(a1**2,np.ones(441)/441,'same')); idx=np.where(e>.01)[0]; a1=a1[:min(len(a1),idx[-1]+int(.12*SR))]
CUT=4.02; a2c=a2[int(CUT*SR):]; a2c=a2c*(rms(a1)/rms(a2c)) if False else a2c
a1=a1*(rms(a2c)/rms(a1)); f=int(.01*SR); a1[-f:]*=np.linspace(1,0,f); a2c=a2c.copy(); a2c[:f]*=np.linspace(0,1,f)
GAP=.20; off2=len(a1)/SR+GAP-CUT
y=np.concatenate([a1,np.zeros(int(GAP*SR),np.float32),a2c]); print('dur',len(y)/SR)
w=wave.open('narr_new.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes()); w.close()
# ---- alinhamento com os tokens do roteiro antigo
OLD=json.load(open('narr_final.json'))['words']
def norm(s):
    s=unicodedata.normalize('NFD',s.lower()); s=''.join(c for c in s if unicodedata.category(c)!='Mn'); s=re.sub(r'[^a-z0-9]','',s); return {'3':'tres','2':'dois','1':'um','6':'seis','6h':'6h'}.get(s,s)
new=[dict(w) for w in W2 if w['start']>=CUT-.01]
mg=[]
for w in new:
    if w['text'].startswith('-') and mg: mg[-1]['text']+=w['text']; mg[-1]['end']=w['end']
    else: mg.append(w)
new=mg
import difflib
S=[norm(w['text']) for w in OLD if w['start']>=3.7]   # a partir de "E a câmera"
oldtail=[w for w in OLD if w['start']>=3.7]
N=[norm(w['text']) for w in new]
def sim(a,b):
    if a==b: return 2.0
    if a in ('6h','seis') and b in ('6h','seis','as','as6'): return 1
    return difflib.SequenceMatcher(None,a,b).ratio()*1.6-.5
n,m=len(S),len(N); G=-.7; D=np.zeros((n+1,m+1)); D[:,0]=np.arange(n+1)*G; D[0,:]=np.arange(m+1)*G
for i in range(1,n+1):
    for j in range(1,m+1): D[i,j]=max(D[i-1,j-1]+sim(S[i-1],N[j-1]),D[i-1,j]+G,D[i,j-1]+G)
i,j=n,m; pair={}
while i>0 and j>0:
    if abs(D[i,j]-(D[i-1,j-1]+sim(S[i-1],N[j-1])))<1e-9: pair[i-1]=j-1; i-=1; j-=1
    elif abs(D[i,j]-(D[i-1,j]+G))<1e-9: i-=1
    else: j-=1
st=[None]*n; en=[None]*n
for i,j in pair.items(): st[i]=new[j]['start']+off2; en[i]=new[j]['end']+off2
# interpola faltantes
xs=[k for k in range(n) if st[k] is not None]
for k in range(n):
    if st[k] is None:
        a=max([x for x in xs if x<k],default=None); b=min([x for x in xs if x>k],default=None)
        if a is None: st[k]=st[b]-.2*(b-k); elif_=1
        elif b is None: st[k]=en[a]+.2*(k-a)
        else: st[k]=st[a]+(st[b]-st[a])*(k-a)/(b-a)
        en[k]=st[k]+.25
words=[]; 
# aud1 manual
for t_,s_,e_ in (('Às',0,.15),('6h,',.16,.9),('as',1.18,1.36),('pilhas',1.38,1.72),('reservas',1.74,2.3),('de',2.32,2.4),('Balloon',2.42,2.72),('Boy',2.74,2.96),('sumiram.',2.98,3.6)): words.append({'text':t_,'start':s_,'end':e_,'type':'word','old':OLD[len(words)]['start']})
for k,w in enumerate(oldtail): words.append({'text':w['text'],'start':round(st[k],3),'end':round(en[k],3),'type':'word','old':w['start']})
last=words[-1]['old']
extra=[n_ for n_ in new if n_['start']+off2>words[-1]['start']+.3]; 
print([ (w['text'],round(w['start'],2),round(w['old'],2)) for w in words][:20])
tail=[w for w in new if norm(w['text']) in ('e','ai','voce','descobriu','antes')][-5:]
for k,w in enumerate(tail): words.append({'text':['E','aí,','você','descobriu','antes?'][k],'start':round(w['start']+off2,3),'end':round(w['end']+off2,3),'type':'word','old':last+.5+k*.4})
json.dump({'words':words},open('narr_new.json','w'),ensure_ascii=False)
print(' '.join(f"{w['text']}@{w['start']:.1f}/{w['old']:.1f}" for w in words))
