#!/usr/bin/env python3
"""Efeitos/trilhas novos (ElevenLabs sound-generation). Chave via ELEVENLABS_API_KEY."""
import os, sys, json, urllib.request
K=os.environ['ELEVENLABS_API_KEY']; OUT=os.path.dirname(os.path.abspath(__file__))+'/../audio/v4/'
def sfx(name,text,dur,infl=.5,loop=False):
    b={'text':text,'duration_seconds':dur,'prompt_influence':infl}
    if loop: b['loop']=True
    r=urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128',json.dumps(b).encode(),{'xi-api-key':K,'Content-Type':'application/json'})
    try: open(OUT+name+'.mp3','wb').write(urllib.request.urlopen(r,timeout=180).read()); print(name,dur,'ok')
    except Exception as e: print(name,'ERRO',getattr(e,'code',e), getattr(e,'read',lambda:b'')()[:200])
def used():
    r=urllib.request.Request('https://api.elevenlabs.io/v1/user/subscription',headers={'xi-api-key':K}); return json.load(urllib.request.urlopen(r))['character_count']
if __name__=='__main__':
    a=used(); sfx('foxy_afiar_suave','Soft, gentle slow scraping of a metal hook gliding on a whetstone, subtle and smooth, low volume, rhythmic strokes, no harsh high-pitched screech',3.0); print('custo',used()-a)
