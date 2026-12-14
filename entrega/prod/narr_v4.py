#!/usr/bin/env python3
"""Narração v4: remove a frase da Chica; trechos 38-51 s regravados com a voz clonada Heitor (audio/v4); resto da v2_agil original.
Saídas: audio/narracao_v4.wav, prod/palavras_v4.json, prod/anchors_v4.json (pares tempo_novo -> tempo_antigo para sincronizar as cenas)."""
import subprocess, numpy as np, json, wave, os
H=os.path.dirname(os.path.abspath(__file__)); A=H+'/../audio'; V=A+'/v4/'; SR=44100; TEMPO=1.18
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def words_from_alignment(al, texts=None):
    ch=al['characters']; st=al['character_start_times_seconds']; en=al['character_end_times_seconds']; out=[]; cur=''; s=None; e=None
    for c,a,b in zip(ch,st,en):
        if c in ' \n':
            if cur: out.append([cur,s,e]); cur=''; s=None
            continue
        if c in '.…' and not cur: e=b; 
        if s is None: s=a
        cur+=c; e=b
    if cur: out.append([cur,s,e])
    return out
def proc(x, words, TEMPO=TEMPO):
    """encurta pausas longas (como a narração ágil original) e acelera 1,18x; remapeia os tempos das palavras"""
    hop=SR//100; e=np.sqrt(np.convolve(x**2,np.ones(hop)/hop,'same'))[::hop]; sil=e<max(e.max()*.03,.004)
    # corta silêncio inicial/final
    idx=np.where(~sil)[0]; i0=max(0,idx[0]-3); i1=min(len(sil),idx[-1]+8)
    x=x[i0*hop:i1*hop]; sil=sil[i0:i1]; off=i0/100
    gaps=[]; i=0
    while i<len(sil):
        if sil[i]:
            j=i
            while j<len(sil) and sil[j]: j+=1
            if j-i>=15 and i>0 and j<len(sil)-3: gaps.append((i/100,j/100))
            i=j
        else: i+=1
    out=[]; op=[0.]; npt=[0.]; pos=0.; nt=0.
    for (a,b) in gaps+[(len(x)/SR,len(x)/SR)]:
        out.append(x[int(pos*SR):int(a*SR)]); nt+=a-pos; op.append(a); npt.append(nt)
        g=b-a; ng=(.50 if g>=.6 else max(.10,g*.55)) if g>0 else 0; out.append(np.zeros(int(ng*SR),np.float32)); nt+=ng; op.append(b); npt.append(nt); pos=b
    y=np.concatenate(out); tmp='/tmp/claude-0/s/519464560504/scratchpad/trim4.raw'
    p=subprocess.run(['ffmpeg','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'atempo={TEMPO}','-f','f32le','-'],input=y.tobytes(),capture_output=True); y=np.frombuffer(p.stdout,np.float32).copy()
    f=lambda t: float(np.interp(t-off,op,npt))/TEMPO
    cl={'Três...':'3...','Dois...':'2...','Um...':'1...'}
    return y,[(cl.get(w,w),f(s),f(e)) for w,s,e in words if not w.startswith('[') and w.strip('.…')]
def rms_to(y,r,lim=.92):
    y=y*(r/max(np.sqrt((y[np.abs(y)>.01]**2).mean()),1e-6)); pk=np.abs(y).max()
    return y*(lim/pk) if pk>lim else y
head_src=load(A+'/narracao_heitor_v2_agil.wav'); W0=json.load(open(H+'/palavras_v2.json'))
CUT=33.40; head=head_src[:int(CUT*SR)].copy(); head[-int(.04*SR):]*=np.linspace(1,0,int(.04*SR))
# fala 6 = take aprovado do Heitor (v3) + frase "Mas antes de eu revelar..." gerada com o Heitor (audio/v4/frase_v3)
r3=load(V+'linha6_v3.mp3'); w3=words_from_alignment(json.load(open(V+'linha6_v3.json'))); rp=load(V+'frase_v3.mp3'); wp=words_from_alignment(json.load(open(V+'frase_v3.json')))
i3=[k for k,w in enumerate(w3) if w[0].startswith('cupcake')][0]; d3=[k for k,w in enumerate(w3) if w[0].startswith('Deixe')][0]
cut3=w3[i3][2]+.06; res3=w3[d3][1]-.04; ps=max(0,wp[0][1]-.04); pe=min(len(rp)/SR,wp[-1][2]+.12); GAP=.12
rp=rp*(np.sqrt((r3[np.abs(r3)>.01]**2).mean())/max(np.sqrt((rp[np.abs(rp)>.01]**2).mean()),1e-6))
xf=int(.012*SR); fo=np.linspace(1,0,xf); fi=1-fo
A_=r3[:int(cut3*SR)].copy(); P_=rp[int(ps*SR):int(pe*SR)].copy(); B_=r3[int(res3*SR):].copy()
A_[-xf:]*=fo; P_[:xf]*=fi; P_[-xf:]*=fo; B_[:xf]*=fi
raw=np.concatenate([A_,np.zeros(int(GAP*SR),np.float32),P_,np.zeros(int(.12*SR),np.float32),B_])
off_p=cut3+GAP-ps; off_b=cut3+GAP+(pe-ps)+.12-res3
wr=[w for w in w3[:i3+1]]+[[w[0],w[1]+off_p,w[2]+off_p] for w in wp]+[[w[0],w[1]+off_b,w[2]+off_b] for w in w3[d3:]]
l6,w6=proc(raw,wr,1.18); l6=rms_to(l6,.20)
ct,wc=proc(load(V+'contagem_v3.mp3'),words_from_alignment(json.load(open(V+'contagem_v3.json')))); ct=rms_to(ct,.19)
sw,ws=proc(load(V+'sussurro.mp3'),words_from_alignment(json.load(open(V+'sussurro.json')))); sw=rms_to(sw,.16)
TAIL_OLD=51.25; tail=head_src[int(TAIL_OLD*SR):]
z=lambda s: np.zeros(int(s*SR),np.float32)
t=33.85; blocks=[]; words=[k for k in W0 if k['s']<CUT]; anchors=[(0.,0.),(CUT,CUT)]
def add(y,ws_,line,gap_after,old_start,old_end):
    global t
    for w,s,e in ws_: words.append({'w':w,'line':line,'s':round(t+s,3),'e':round(t+e,3)})
    anchors.append((t,old_start)); anchors.append((t+len(y)/SR,old_end)); blocks.append((t,y)); t+=len(y)/SR+gap_after
add(l6,w6,6,.45,37.728,45.44); add(ct,wc,7,.25,46.11,48.12); add(sw,ws,8,.40,48.29,50.92)
shift=TAIL_OLD-t; anchors.append((t,TAIL_OLD))
for k in W0:
    if k['s']>=TAIL_OLD-.05: k=dict(k); k['s']=round(k['s']-shift,3); k['e']=round(k['e']-shift,3); words.append(k)
total=len(tail)/SR+t; anchors.append((total,total+shift))
y=np.zeros(int((total+.1)*SR),np.float32); y[:len(head)]=head
for ts,b in blocks: i=int(ts*SR); y[i:i+len(b)]+=b
i=int(t*SR); y[i:i+len(tail)]+=tail[:len(y)-i]
w=wave.open(A+'/narracao_v4.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes()); w.close()
json.dump(words,open(H+'/palavras_v4.json','w'),ensure_ascii=False); json.dump(anchors,open(H+'/anchors_v4.json','w'))
print('dur %.2f shift %.3f'%(total,shift)); print([ (round(a,2),round(b,2)) for a,b in anchors])
print([ (w['w'],w['s']) for w in words if 33.5<w['s']<52])
