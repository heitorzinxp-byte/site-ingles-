import subprocess,numpy as np,json,glob,os,wave
from faster_whisper import WhisperModel
SR=44100; m=WhisperModel('small',compute_type='int8')
WH={'Golden':'G','Freddy':'F','Foxy':'X','Bonnie':'B','Chica':'C','Crianca':'M'}
out=[]
for f in sorted(glob.glob('aud/z/*.mp3')):
    b=os.path.basename(f)[:-4]; n,who=b.split('_')[0],b.split('_')[1]
    x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-']),dtype='<f4').copy()
    pk=np.abs(x).max(); idx=np.where(np.abs(x)>pk*.03)[0]; a=max(0,idx[0]-int(.015*SR)); e=min(len(x),idx[-1]+int(.06*SR))
    y=x[a:e].copy(); k=int(.01*SR); y[:k]*=np.linspace(0,1,k); k=int(.05*SR); y[-k:]*=np.linspace(1,0,k)
    wv=f'aud/t_{n}.wav'; w=wave.open(wv,'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes()); w.close()
    y16=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',wv,'-ac','1','-ar','16000','-f','f32le','-']),dtype='<f4')
    seg,_=m.transcribe(y16,language='pt',word_timestamps=True)
    ws=[[w_.word.strip(),round(float(w_.start),3),round(float(w_.end),3)] for s in seg for w_ in s.words]
    out.append(dict(n=int(n),who=WH[who],name=b,wav=os.path.abspath(wv),dur=round(len(y)/SR,3),words=ws,text=' '.join(w_[0] for w_ in ws)))
    print(n,WH[who],round(len(y)/SR,2),out[-1]['text'])
json.dump(out,open('lines.json','w'),ensure_ascii=False,indent=1)
print('total',round(sum(o['dur'] for o in out),1))
