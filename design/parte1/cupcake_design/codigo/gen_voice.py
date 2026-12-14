#!/usr/bin/env python3
"""Regenera com a voz clonada Heitor as falas flagradas (com timestamps). A chave vem de ELEVENLABS_API_KEY (nunca impressa)."""
import os, sys, json, base64, urllib.request
K=os.environ['ELEVENLABS_API_KEY']; VID='KAPjQ8EyAuAPkzzkTRKx'; OUT=os.path.dirname(os.path.abspath(__file__))+'/../audio/v4/'
def tts(name,text,model='eleven_multilingual_v2',st=.55,sim=.85,sty=.2,seed=7):
    body=json.dumps({'text':text,'model_id':model,'seed':seed,'voice_settings':{'stability':st,'similarity_boost':sim,'style':sty,'use_speaker_boost':True},'language_code':'pt' if model!='eleven_multilingual_v2' else None} if False else {'text':text,'model_id':model,'seed':seed,'voice_settings':{'stability':st,'similarity_boost':sim,'style':sty,'use_speaker_boost':True}}).encode()
    r=urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VID}/with-timestamps?output_format=mp3_44100_128',body,{'xi-api-key':K,'Content-Type':'application/json'})
    d=json.load(urllib.request.urlopen(r,timeout=120))
    open(OUT+name+'.mp3','wb').write(base64.b64decode(d['audio_base64'])); json.dump(d['alignment'],open(OUT+name+'.json','w'))
    print(name,len(text),'chars ok')
if __name__=='__main__':
    tts('linha6','Mas agora queremos saber sua opinião! Quem você acha que roubou o cupcake? Deixe seu like, inscreva-se no canal e comente seu palpite. Você tem três segundos!')
    tts('contagem','Três... ... Dois... ... Um...')
