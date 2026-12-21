import subprocess,numpy as np,json,wave
SR=44100
SRC={'f1':'730907e5','f2':'f70f3428','f3':'525d039a','f4':'e9a097ec','f5':'a4cec216','f6':'1421375f','f7':'f3cd7e48','f8':'b85542b5','f9':'ff99e645'}
# nome: (quem, inicio, fala, velocidade, boca?, reforco dB, palavras do Whisper (inicio,fim) no arquivo original)
CFG={'f1':('F',42.80,'Ninguém vai saber…',1.15,True,3,[('Ninguém',0,.58),('vai',.58,.82),('saber',.82,1.22)]),
 'f2':('F',44.17,'Gerente Freddy. Perfeito.',1.15,True,3,[('Gerente',0,.62),('Freddy',.62,1.16),('Perfeito',1.6,2.44)]),
 'f3':('F',45.55,'Shhh!',1.0,False,3,[('Shhh',0,.66)]),
 'f4':('G',47.20,'Hehehe…',1.15,True,0,[('Hehehehe',0,2.0)]),
 'f5':('G',49.20,'Hora do teste final.',1.15,True,0,[('Hora',0,.66),('do',.66,.96),('teste',.96,1.5),('final',1.5,2.06)]),
 'f6':('B',57.05,'Minha guitarra não!',1.0,True,0,[('Minha',0,.32),('guitarra',.32,.84),('não',.84,1.02)]),
 'f7':('X',58.55,'Recuar, marujos!',1.15,True,0,[('Recuar',0,.66),('marujos',.66,1.56)]),
 'f8':('C',60.10,'Tem pizza pra todos?!',1.15,True,0,[('Tem',0,.18),('pizza',.18,.58),('pra',.58,.8),('todos',.8,1.24)]),
 'f9':('F',61.55,'Meu dez!',1.0,True,0,[('Meu',0,.4),('dez',.4,.8)])}
out=[]
for k,(who,t0,txt,sp,mouth,db,ws) in CFG.items():
    x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',SRC[k]+'.mp3','-ac','1','-ar',str(SR),'-f','f32le','-']),dtype='<f4').copy()
    pk=np.abs(x).max(); idx=np.where(np.abs(x)>pk*.035)[0]; a=max(0,idx[0]-int(.012*SR)); b=min(len(x),idx[-1]+int(.045*SR))
    y=x[a:b].copy(); n=int(.008*SR); y[:n]*=np.linspace(0,1,n); n=int(.04*SR); y[-n:]*=np.linspace(1,0,n)
    open(f'{k}_trim.raw','wb').write(y.tobytes())
    if sp!=1.0:
        y=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i',f'{k}_trim.raw','-af',f'atempo={sp}','-f','f32le','-']),dtype='<f4').copy()
    w=wave.open(f'{k}.wav','w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes()); w.close()
    off=a/SR; dur=len(y)/SR
    words=[[wd,round(max(0,s0-off)/sp,3),round(min(max(0,e0-off)/sp,dur),3)] for wd,s0,e0 in ws]
    if k=='f4': words=[['hehehehe',0.0,round(dur,3)]]
    out.append(dict(name=k,who=who,s=t0,dur=round(dur,3),wav='/tmp/claude-0/s/519464560504/scratchpad/e6/%s.wav'%k,text=txt,words=words,mouth=mouth,boost_db=db,speed=sp,trim=[round(off,3),round(b/SR,3)]))
    print(k,who,'inicio %.2f fim %.2f dur %.2f vel %.2f'%(t0,t0+dur,dur,sp))
json.dump(out,open('e6.json','w'),ensure_ascii=False,indent=1)
