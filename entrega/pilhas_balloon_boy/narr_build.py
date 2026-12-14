import subprocess,numpy as np,json,wave
SR=44100
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def al(f):
    a=json.load(open(f)); out=[];cur='';s=e=None
    for c,st,en in zip(a['characters'],a['character_start_times_seconds'],a['character_end_times_seconds']):
        if c in ' \n':
            if cur: out.append([cur,s,e]); cur=''; s=None
            continue
        if s is None: s=st
        cur+=c; e=en
    if cur: out.append([cur,s,e])
    return out
rms=lambda x: float(np.sqrt((x[np.abs(x)>.01]**2).mean()))
user=load('new1.mp3'); UW=[(w['text'],w['start'],w['end']) for w in json.load(open('new1.json'))['words'] if w['type']=='word']
def gen(n,tgt):
    x=load(n+'.mp3'); w=al(n+'.json'); i0=max(0,int((w[0][1]-.05)*SR)); i1=min(len(x),int((w[-1][2]+.12)*SR)); x=x[i0:i1]*(tgt/rms(x[i0:i1])); return x,[[a,b-i0/SR,c-i0/SR] for a,b,c in w]
tgt=rms(user)
intro,wi=gen('p_intro',tgt); fios,wf=gen('p_fios',tgt)
def seg(a,b):
    x=user[int(a*SR):int(b*SR)].copy(); f=int(.012*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); return x,[(t,s-a,e-a) for t,s,e in UW if s>=a-.001 and e<=b+.05]
A,wA=seg(9.2,50.2); B,wB=seg(50.3,63.75)
parts=[(intro,wi,.30),(A,wA,.22),(fios,wf,.22),(B,wB,0)]
y=[];words=[];t=0.
for x,w,g in parts:
    words+= [{'text':a,'start':round(t+b,3),'end':round(t+c,3)} for a,b,c in w]; y.append(x); t+=len(x)/SR; y.append(np.zeros(int(g*SR),np.float32)); t+=g
y=np.concatenate(y); print('dur',len(y)/SR)
w=wave.open('narr_final.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes()); w.close()
json.dump({'words':[dict(w,type='word') for w in words]},open('narr_final.json','w'),ensure_ascii=False)
print(' '.join(f"{w['text']}@{w['start']:.1f}" for w in words))
