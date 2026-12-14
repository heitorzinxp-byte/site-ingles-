import numpy as np,subprocess,wave,sys
sys.path.insert(0,'.')
from tmap import WL,WS,DELTA
SR=44100
def rd(f,extra=()): return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,*extra,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).astype(float)
nar=rd('narr3.wav'); sfx=rd('sfx.wav'); new=rd('newwc.mp3')*1.22
a=int(29.0*SR); b=int(32.5*SR)
# narração: antes + fala nova + depois
nar4=np.concatenate([nar[:a],np.zeros(int(.1*SR)),new,np.zeros(int(WL*SR)-int(.1*SR)-len(new)),nar[b:]])
# efeitos: o trecho 29.0–32.5 é esticado (câmera lenta) e o resto desloca
f=WS/WL; seg=sfx[a:b]; import subprocess as sp
open('seg.f32','wb').write(seg.astype(np.float32).tobytes())
chain=f"atempo={f**.5:.5f},atempo={f**.5:.5f}"
st=np.frombuffer(sp.run(['ffmpeg','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','1','-i','seg.f32','-af',chain,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).astype(float)
n=int(WL*SR); st=np.pad(st,(0,max(0,n-len(st))))[:n]
sfx4=np.concatenate([sfx[:a],st,sfx[b:]])
N=max(len(nar4),len(sfx4)); out=np.zeros(N); out[:len(sfx4)]+=sfx4; out[:len(nar4)]+=nar4
out=np.tanh(out*.9)/np.tanh(.9)
with wave.open('mix.wav','wb') as wv: wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((np.clip(out,-1,1)*32767).astype('<i2').tobytes())
print(len(out)/SR)
