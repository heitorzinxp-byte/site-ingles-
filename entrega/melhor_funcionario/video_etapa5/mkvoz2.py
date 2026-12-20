"""Etapa 1 / lição 2: cópias das vozes 25% mais rápidas (tom preservado, atempo), pausas internas curtas,
fala da Chica dividida na pausa; calcula a nova colocação das falas e os mapas de tempo. Originais ficam intactos."""
import json,subprocess,numpy as np,wave,os,sys
sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/fn7')
SR=44100; V='/tmp/claude-0/s/519464560504/scratchpad/fn7/voz/'; OUT='/tmp/claude-0/s/519464560504/scratchpad/fn7/voz2/'
os.makedirs(OUT,exist_ok=True)
W13=json.load(open('/tmp/claude-0/s/519464560504/scratchpad/fn7/words_v8.json'))
VOZ13=[('gold.mp3',0,3.5,2.0,'G'),('gold.mp3',3.75,6.2,5.65,'G'),('gold.mp3',6.6,7.5,8.35,'G'),
 ('freddy.mp3',0,5.4,9.5,'F'),('foxy.mp3',0,3.97,15.1,'X'),('bonnie.mp3',0,2.6,19.35,'B'),('chica.mp3',0,4.36,22.2,'C'),
 ('gold.mp3',7.98,9.7,26.95,'G'),('gold.mp3',10.1,14.75,61.6,'G'),
 ('freddy2.mp3',0,3.55,29.2,'F'),('bonnie2.mp3',0,1.65,33.2,'B'),('crianca2.mp3',0,1.8,35.5,'M'),
 ('foxy2.mp3',0,1.31,38.4,'X'),('crianca2.mp3',1.85,3.1,59.5,'M')]
FACT=float(os.environ.get('FACT','1.25')); GAPMAX=.20; GAPKEEP=.12
FACT_CLIP={3:1.30,4:1.30}   # sobrescritas por clipe (fala difícil de entender -> 1.15 a 1.20)
def load(f,a,b):
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',V+f,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32).copy()
def atempo(x,f):
    if abs(f-1)<1e-6: return x
    r=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-filter:a',f'atempo={f}','-f','f32le','-ar',str(SR),'-ac','1','-'],input=x.tobytes(),capture_output=True).stdout
    return np.frombuffer(r,np.float32).copy()
def energy_span(x,thr=.06):
    hop=int(.01*SR); e=np.array([np.sqrt(np.mean(x[i:i+hop]**2)) for i in range(0,max(1,len(x)-hop),hop)])
    if len(e)==0: return 0,len(x)/SR
    th=thr*np.percentile(e,95); idx=np.where(e>th)[0]
    return (idx[0]*hop)/SR,((idx[-1]+1)*hop)/SR
def build(x,words,f,keep_end=.05,pause_after=None):
    """words: [(w,a,b)] relativos ao início do recorte (tempo v13). devolve áudio novo, palavras novas, mapa v13->novo"""
    es,ee=energy_span(x)
    ivs=[]; a0=max(0,min(words[0][1],es)-.02)
    cur=a0
    for i in range(len(words)-1):
        g=words[i+1][1]-words[i][2]
        if g>GAPMAX:
            ivs.append((cur,words[i][2]+GAPKEEP/2)); cur=words[i+1][1]-GAPKEEP/2
    ivs.append((cur,min(len(x)/SR,max(words[-1][2]+keep_end,ee+.03))))
    out=[]; mp=[]; acc=0.0; fade=int(.004*SR)
    for (a,b) in ivs:
        s=x[int(a*SR):int(b*SR)].copy(); s[:fade]*=np.linspace(0,1,fade); s[-fade:]*=np.linspace(1,0,fade)
        mp.append((a,acc)); out.append(s); acc+=len(s)/SR; mp.append((b,acc))
    y=np.concatenate(out); y=atempo(y,f)
    def m(t):   # v13 (relativo) -> novo (relativo), antes do atempo é 'acc'
        for (s0,d0),(s1,d1) in zip(mp[0::2],mp[1::2]):
            if t<=s1+1e-9: return (d0+max(0,t-s0))/f if t>=s0 else d0/f
        return mp[-1][1]/f
    nw=[(w,round(m(a),3),round(m(b),3)) for w,a,b in words]
    brk=[(0.0,0.0)]+[(round(a,3),round(m(a),3)) for _,a,b in words]+[(round(b,3),round(m(b),3)) for _,a,b in words]
    brk=sorted(set(brk)); 
    return y,nw,brk,len(y)/SR
clips=[]
for idx,(f,a,b,s13,w) in enumerate(VOZ13):
    cw=next(c for c in W13 if c['file']==f and abs(c['t0']-s13)<1e-6)
    words=[(t,x-s13,y-s13) for t,x,y in cw['words']]
    x=load(f,a,b)
    parts=[(f'{idx:02d}',words,x,s13,FACT_CLIP.get(idx,FACT))]
    if f=='chica.mp3':
        # divide na pausa antes de "e de barriga cheia": menor energia entre "viva" e "e"
        k=len(words)-4; ga,gb=words[k-1][2],words[k][1]
        seg=x[int(ga*SR):int(gb*SR)]; hop=int(.005*SR); en=[np.sqrt(np.mean(seg[i:i+hop]**2)) for i in range(0,max(1,len(seg)-hop),hop)]
        cut=ga+ (int(np.argmin(en))*hop+hop//2)/SR
        w1=words[:k]; w2=[(t,a-cut,b_-cut) for t,a,b_ in words[k:]]
        parts=[(f'{idx:02d}a',w1,x[:int(cut*SR)],s13,FACT),(f'{idx:02d}b',w2,x[int(cut*SR):],s13+cut,1.0)]
    for name,ww,xx,ss,ff in parts:
        y,nw,brk,dur=build(xx,ww,ff)
        wav=OUT+f'c{name}.wav'
        with wave.open(wav,'w') as o: o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes())
        clips.append(dict(name=name,who=w,file=f,src=[a,b],s13=ss,dur=dur,factor=ff,wav=wav,words=nw,brk=brk,idx=idx))
# ---- colocação (tempo novo) ----
by={c['name']:c for c in clips}
t=2.0; place={}
def put(n,start): place[n]=start; return start+by[n]['dur']
GAP=.06
t=put('00',2.0); t=put('01',t+GAP); t=put('02',t+GAP); t=put('03',t+GAP)
t=put('04',t-.20)                     # Foxy: "Postura" entra em cima do fim de "família" (corte seco)
t=put('05',t-.067)                    # discussão: a próxima começa 2 quadros antes
t=put('06a',t-.067)
# pausa de exatamente 0,40s entre "viva" e "e de barriga cheia" (medida na energia real)
t=put('06b',t+.095-.02-.02+.04)
t=put('07',t+GAP); Dpost=t+.60        # referencia antiga (fim das cenas do teste e final nao se mexem)
_um=[w for w in by['07']['words'] if w[0].startswith('um')][-1]
D=place['07']+_um[1]+.03               # corte seco para o escuro DURANTE o ultimo "um" (item 7)
DEL=D-29.0; DELpost=Dpost-29.0
for n in ('09','10','11','12'):
    c=by[n]; place[n]=c['s13']+DEL
for n in ('08','13'):
    c=by[n]; place[n]=c['s13']+DELpost
for c in clips:
    c['s']=round(place[c['name']],3)
json.dump(dict(clips=clips,D=round(D,3),DEL=round(DELpost,3),X=round(Dpost-D,3),P=33.9),open('voz2.json','w'),ensure_ascii=False)
for c in clips: print(c['name'],c['who'],'s13 %.2f -> s %.2f dur %.2f (v13 %.2f)'%(c['s13'],c['s'],c['dur'],(c['src'][1]-c['src'][0]) if c['name'][-1] not in 'ab' else 0))
print('D (primeiro teste) =',round(D,2),' DEL =',round(DEL,2))
