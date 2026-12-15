"""Parte 2 — linha do tempo de voz: corta as falas dos 4 áudios, ordena, nivela e gera voz3.npy + env3.json + words3.json."""
import numpy as np,subprocess,json
SR=44100; FPS=30
A='/tmp/claude-0/s/519464560504/scratchpad/p2v/aud/'
W=json.load(open(A+'words.json'))
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',A+f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
SRCV={k:load(k+'.mp3') for k in ('freddy','foxy','bb','narr')}
# (id, personagem, arquivo, início, fim, pausa depois, frase-chave para legenda)
L=[('F1','freddy','freddy',0.00,2.48,.12),('N1','narr','narr',0.00,4.70,.14),('X1','foxy','foxy',0.00,3.42,.12),('B1','bb','bb',0.00,3.78,.12),
   ('X2','foxy','foxy',3.76,5.06,.12),('F2','freddy','freddy',3.02,5.60,.12),('B2','bb','bb',4.00,6.78,.12),('F3','freddy','freddy',6.06,8.60,.16),
   ('F4','freddy','freddy',9.14,14.26,1.05),   # pausa: transição para a fita
   ('B3','bb','bb',7.18,11.46,.14),('X3','foxy','foxy',5.54,6.14,.14),('B4','bb','bb',11.94,15.12,.95),   # pausa: volta ao tribunal
   ('X4','foxy','foxy',6.46,7.58,.10),('B5','bb','bb',15.36,17.48,.10),('X5','foxy','foxy',7.90,10.70,.16),
   ('F5','freddy','freddy',14.96,20.98,.18),('F6a','freddy','freddy',21.44,22.90,.30),('F6b','freddy','freddy',23.48,24.64,.18),
   ('X6','foxy','foxy',11.02,11.66,.22),('F7','freddy','freddy',25.02,31.24,.14),('F8','freddy','freddy',31.66,34.52,.12),
   ('X7','foxy','foxy',12.16,14.56,.12),('B6','bb','bb',17.90,19.80,.30),('N2','narr','narr',4.98,9.90,.25)]
def rms(x): 
    a=x[np.abs(x)>.02]; return float(np.sqrt((a**2).mean())) if len(a) else .1
GOAL={'freddy':.115,'foxy':.115,'bb':.115,'narr':.10}
T=.28; clips={}; t=T; words=[]; ENV={}; TL=[]
for id_,who,f,a,b,gap in L:
    x=SRCV[f][int(max(0,a-.05)*SR):int((b+.12)*SR)].copy()
    x*=min(3.0,GOAL[who]/rms(x))
    fi=int(.012*SR); fo=int(.04*SR); x[:fi]*=np.linspace(0,1,fi); x[-fo:]*=np.linspace(1,0,fo)
    clips[id_]=x; TL.append((id_,who,t,len(x)/SR))
    for w,wa,wb in W[f]['words']:
        if a-.05<=wa<b+.02: words.append(dict(line=id_,who=who,w=w,s=round(t+wa-(a-.05),3),e=round(t+min(wb,b+.1)-(a-.05),3)))
    t+=len(x)/SR+gap
TEND=round(t+.55,2)
voz=np.zeros(int(TEND*SR)+SR)
for id_,who,t0,d in TL: voz[int(t0*SR):int(t0*SR)+len(clips[id_])]+=clips[id_]
for id_,who,t0,d in TL:
    x=clips[id_]; n=int(d*FPS)+1; e=[]
    for i in range(n):
        s=x[int(i/FPS*SR):int((i+1)/FPS*SR)]; e.append(1 if len(s) and np.sqrt((s**2).mean())>.012 else 0)
    ENV[id_]=(t0,e)
np.save('voz3.npy',voz[:int(TEND*SR)]); json.dump(ENV,open('env3.json','w')); json.dump(dict(TL=TL,TEND=TEND,words=words),open('tl3.json','w'),ensure_ascii=False)
print('TEND',TEND); print({a:(round(b,2),round(c,2)) for a,_,b,c in TL})
