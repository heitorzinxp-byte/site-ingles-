import numpy as np,subprocess,json,os
SR=44100; FPS=30
AUD='/tmp/claude-0/s/519464560504/scratchpad/caso/aud/'
# (nome, arquivo, ini, fim, início no vídeo)
CL=[('N1','narr.mp3',0.00,8.72,0.00),
    ('F1','freddy2.mp3',0.00,4.15,9.00),
    ('X' ,'freddy.mp3',0.00,4.40,13.35),
    ('B' ,'bb.mp3',0.00,5.15,18.10),
    ('N2','narr.mp3',8.90,13.66,23.50),
    ('N3','narr.mp3',13.66,22.80,28.40),
    ('N4','narr.mp3',22.80,26.20,37.75),
    ('F2','freddy2.mp3',5.30,10.03,41.90),
    ('N5','narr.mp3',26.20,31.79,47.00)]
TEND=53.0
def load(f,a,b):
    r=subprocess.run(['ffmpeg','-loglevel','error','-ss',str(a),'-t',str(b-a),'-i',AUD+f,'-af','loudnorm=I=-16:TP=-2:LRA=7,aresample=44100','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32).copy()
def build():
    voz=np.zeros(int(TEND*SR)); env={}
    for n,f,a,b,t0 in CL:
        x=load(f,a,b); i=int(t0*SR); fade=int(.01*SR); x[:fade]*=np.linspace(0,1,fade); x[-fade:]*=np.linspace(1,0,fade)
        voz[i:i+len(x)]+=x[:len(voz)-i]
        # envelope por quadro (fala=1) com histerese
        h=SR//FPS; fr=len(x)//h; r=np.array([np.sqrt((x[k*h:(k+1)*h]**2).mean()) for k in range(fr)]); thr=max(.02,r.max()*.14)
        s=[];on=0
        for v in r:
            on=1 if v>thr*1.0 else (0 if v<thr*.6 else on); s.append(on)
        env[n]=(t0,s)
    return voz,env
if __name__=='__main__':
    voz,env=build(); np.save('voz.npy',voz.astype(np.float32)); json.dump({k:[v[0],v[1]] for k,v in env.items()},open('env.json','w'))
    print({k:(round(v[0],2),len(v[1]),sum(v[1])) for k,v in env.items()}, len(voz)/SR)
