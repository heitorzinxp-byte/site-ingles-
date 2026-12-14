#!/usr/bin/env python3
"""Narração mais ágil SEM nova geração de voz: encurta pausas (mantém as dramáticas) e acelera 1,18x com ffmpeg atempo (tom preservado).
Gera audio/narracao_heitor_v2_agil.wav e prod/palavras_v2.json (tempos remapeados)."""
import subprocess, numpy as np, json, wave, os
H=os.path.dirname(os.path.abspath(__file__)); A=H+'/../audio'; SR=16000; TEMPO=1.18; SR_O=44100
x=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',A+'/narracao_heitor_v1.mp3','-ar',str(SR_O),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32)
hop=SR_O//100; e=np.sqrt(np.convolve(x**2,np.ones(hop)/hop,'same'))[::hop]; sil=e<e.max()*.02
gaps=[]; i=0
while i<len(sil):
    if sil[i]:
        j=i
        while j<len(sil) and sil[j]: j+=1
        if j-i>=15 and i>0 and j<len(sil)-5: gaps.append((i/100,j/100))
        i=j
    else: i+=1
def newgap(g): return .50 if g>=.6 else max(.10,g*.55)
out=[]; old_pts=[0.]; new_pts=[0.]; pos=0.; new_t=0.
for (a,b) in gaps+[(len(x)/SR_O,len(x)/SR_O)]:
    out.append(x[int(pos*SR_O):int(a*SR_O)]); new_t+=a-pos; old_pts.append(a); new_pts.append(new_t)
    g=b-a; ng=newgap(g) if g>0 else 0; out.append(np.zeros(int(ng*SR_O),np.float32)); new_t+=ng; old_pts.append(b); new_pts.append(new_t); pos=b
y=np.concatenate(out); old_pts=np.array(old_pts); new_pts=np.array(new_pts)
w=wave.open('/tmp/claude-0/s/725701429072/scratchpad/trim.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR_O); w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes()); w.close()
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/claude-0/s/725701429072/scratchpad/trim.wav','-af',f'atempo={TEMPO}','-ar',str(SR_O),A+'/narracao_heitor_v2_agil.wav'],check=True)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',A+'/narracao_heitor_v2_agil.wav','-b:a','192k',A+'/narracao_heitor_v2_agil.mp3'],check=True)
f=lambda t: float(np.interp(t,old_pts,new_pts))/TEMPO
W=json.load(open(H+'/palavras.json'))
for w_ in W: w_['s']=round(f(w_['s']),3); w_['e']=round(f(w_['e']),3)
json.dump(W,open(H+'/palavras_v2.json','w'),ensure_ascii=False)
print('duração nova: %.1f s (antes %.1f s)'%(len(y)/SR_O/TEMPO,len(x)/SR_O))
