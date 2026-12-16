import sys; sys.path.insert(0,"/tmp/claude-0/s/519464560504/scratchpad/fn7")
import json,numpy as np,subprocess,warp
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8')
out=[]
for f,a,b,t0,w in warp.VOZ:
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',warp.V+f,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout
    x=np.frombuffer(r,np.float32).copy()
    segs,_=m.transcribe(x,language='pt',word_timestamps=True,beam_size=5)
    ws=[(wd.word.strip(),round(t0+wd.start,3),round(t0+wd.end,3)) for s in segs for wd in s.words]
    out.append({'who':w,'file':f,'t0':t0,'words':ws}); print(w,ws)
json.dump(out,open('words_v8.json','w'),ensure_ascii=False)
