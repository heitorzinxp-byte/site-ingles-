import sys,subprocess,numpy as np,wave
sys.path.insert(0,'.')
from sfxlib import *
from scipy import signal as sg

EL='/tmp/claude-0/s/519464560504/scratchpad/cup/cupcake/audio/eleven/'
_EC={}
def eleven(n):
    if n not in _EC:
        r=subprocess.run(['ffmpeg','-loglevel','error','-i',EL+n+'.mp3','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
        _EC[n]=np.frombuffer(r,dtype=np.float32).astype(float)
    return _EC[n]
def hiss(d,g=.5):
    n=noise(d); y=hp(n,1200)*.6+bp(n,3000,9000)*.5; y*= (.75+.25*np.sin(t_(d)*2*np.pi*7+np.cumsum(R.randn(len(y)))*.0003)); y*=env(len(y),.05,.15); return norm(y,g)
def metal(d=.9,g=.6,f=410):
    t=t_(d); y=np.zeros(len(t))
    for r,a in ((1,1),(1.52,.8),(2.31,.6),(3.07,.45),(4.18,.3),(5.43,.2)): y+=a*sine(f*r*(1+R.rand()*.01),d)*np.exp(-t*(5+r*2.5))
    y+=hp(noise(d),2500)*np.exp(-t*60)*.7; return norm(y,g)
def tinks(d=.35,g=.5): return norm(metal(.15,1,1300)+0*sine(1,.15),g)[:int(d*SR)]
def mouse(g=.55): return norm(click(.012,3200,1)+np.concatenate([np.zeros(int(.085*SR)),click(.012,2200,.8)]) [:int(.012*SR)+int(.085*SR)+0].sum()*0 if False else np.concatenate([click(.015,3200,1),np.zeros(int(.07*SR)),click(.015,2300,.8)]),g)
def shuffle(d=.35,g=.5): n=lp(noise(d),1800)*np.sin(np.linspace(0,np.pi,int(d*SR)))**2; return norm(n,g)
def tap(g=.5): return thud(.12,220,g)
def build(NEWT,TEND,voice_wav):
    N=int(TEND*SR); out=np.zeros(N)
    v=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',voice_wav,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,dtype=np.float32).astype(float)
    V=np.zeros(N); V[:min(N,len(v))]=v[:N]
    # envelope da voz -> ducking
    w=int(.05*SR); e=np.sqrt(np.convolve(V**2,np.ones(w)/w,'same')); e=lp(e,6,1); duck=np.clip(e/.04,0,1); duck=lp(duck,3,1); duck=np.clip(duck,0,1)
    def put(x,t,g=1.,dk=0.):
        s=int(t*SR); 
        if s>=N or s<0: return
        x=x[:N-s]; seg=np.arange(s,s+len(x)); out[s:s+len(x)]+=x*g*(1-dk*duck[seg])
    def at(to,x,g=1.,dk=0.): put(x,NEWT(to),g,dk)
    # ---------------- música (tempo novo) ----------------
    def music(a,b,x,g,fi=.6,fo=.6):
        ta,tb=NEWT(a),NEWT(b); d=tb-ta; m=x(d)[:int(d*SR)]; n=len(m); m=m*np.minimum(1,np.arange(n)/(fi*SR))*np.minimum(1,(n-np.arange(n))/(fo*SR))
        s=int(ta*SR); n=min(n,N-s); m=m[:n]; seg=np.arange(s,s+n); out[s:s+n]+=m*g*(1-.62*duck[seg])
    music(0,8.4,lambda d:mus_hook(d,.6),.55,.3,.4)
    music(8.4,37.3,lambda d:mus_invest(d,96,.6),.5,.5,.5)
    music(37.3,42.6,lambda d:mus_hook(d,.6)*1.0,.55,.2,.3)
    music(42.6,64.6,lambda d:mus_tension(d,.6),.55,.6,.3)
    music(64.6,99,lambda d:mus_end(d,.6),.5,.1,.8)
    # ---------------- ambiente ----------------
    for a,b,f,g in ((0,8.4,70,.10),(8.4,37.3,60,.07),(42.6,64.6,50,.10)):
        ta,tb=NEWT(a),NEWT(b); put(hum(tb-ta,f,.5),ta,g,.5)
    at(47.5,hum(14,40,.5),.08,.5)
    # ---------------- cena 1: gancho / câmera falha ----------------
    at(0.0,riser(2.4,.6,150,2200),.55,.4); at(2.4,boom(1.2,50,.9),.6); at(2.45,glitch(.5,.7),.55,.3); at(2.7,static(.8,.5),.35,.5)
    for k,t in enumerate((.9,1.6,2.0)): at(t,tick(.06,.5),.5)
    at(3.4,step(.6),.35); at(3.9,step(.6),.35); at(4.4,step(.6),.35); at(5.1,sting(1.6,.7),.5,.3); at(5.9,heart(2.4,80,.6),.35,.6)
    at(8.0,whoosh(.5,300,3500,.6),.45)
    # ---------------- cena 2: suspeitos (polaroids) ----------------
    at(8.4,whoosh(.6,200,3000,.6),.4)
    for t in (9.0,9.7,10.4,11.0): at(t,pop(.14,520,.7),.45); at(t-.03,squeak(.2,1400,.3),.2)
    # ---------------- cena 3: cozinha ----------------
    at(11.3,whoosh(.5,300,3000,.6),.4)
    for t in (11.9,12.5): at(t,clatter(.6,.6),.35,.5)
    at(12.2,stir(1.0,.5),.3,.6); at(13.2,flour(.7,.7),.55,.3); at(13.2,thud(.3,100,.7),.4); at(14.3,clink(.5,.6),.4,.4); at(15.0,rattle(.6,.6),.35,.5); at(15.8,stir(1.0,.5),.3,.6); at(16.2,pop(.14,700,.6),.4)
    # ---------------- cena 4: arcade ----------------
    at(16.8,whoosh(.5,300,3000,.6),.4)
    import random; rr=random.Random(3)
    for k in range(34):
        t=17.0+k*.16; at(t,blip(rr.choice((523,659,784,880)),.07,.4),.28,.4)
        if k%2==0: at(t+.05,button(.6),.4,.3)
    for t in (18.0,19.1,20.3): at(t,laser(.18,.5),.35,.4)
    at(21.1,coin(.5),.45); at(21.7,gameover(.6),.5,.3); at(20.8,hit(.3,160,.7),.4)
    # ---------------- cena 5: Toy Freddy nas câmeras ----------------
    at(22.3,whoosh(.5,300,3000,.6),.4)
    for t in (22.5,22.8,23.1,23.4,23.7,24.0): at(t,click(.03,1800,.6),.5); at(t+.01,tick(.06,.5),.3)
    at(24.0,riser(1.3,.5,200,2000),.35,.4); at(24.2,glitch(.3,.6),.4)
    # ---------------- cena 6/7: chamada ao público ----------------
    at(25.3,whoosh(.5,300,3000,.6),.4); at(26.4,servo(.6,150,320,.5),.3,.5)
    at(27.1,glitch(.4,.5),.35); at(27.1,riser(1.0,.5,150,1500),.3,.5)
    for t in (31.2,31.7,33.7): at(t,pop(.14,620,.7),.5); at(t+.02,ding(1320,.5,.4),.25)
    for k,t in enumerate((34.7,35.7,36.5)): at(t,hit(.35,200-30*k,.8),.55); at(t,tick(.08,.7),.4)
    at(36.9,riser(.45,.6,300,3000),.5)
    # ---------------- cena 8: gancho / replay ----------------
    at(37.3,riser(.8,.6,2000,200),.55); at(37.3,boom(1.4,45,.9),.6); at(37.3,glitch(.6,.6),.4)
    for k in range(6): at(37.5+k*.18,tick(.06,.7),.35)
    at(39.0,sine(np.linspace(2200,400,int(1.2*SR)),1.2)*.3*env(int(1.2*SR),.05,.6),.18)
    at(39.5,heart(3,100,.7),.4,.5)
    for t in (40.4,40.8): at(t,ding(660,.9,.5),.3,.3)
    at(40.7,sting(1.6,.8),.5,.3); at(41.2,static(.5,.4),.15)
    # ---------------- cena 9: flashback ----------------
    at(42.6,whoosh(.6,200,3500,.6),.5); at(42.6,riser(.6,.4,400,2500),.2)
    for k in range(3):
        base=42.6+k*1.5; at(base+.4,squeak(.3,1000,.5),.35,.4); at(base+.7,bounce(.5),.3,.5); at(base+.2,step(.5),.3)
    for k,t in enumerate((43.8,44.8,45.8,46.5)): at(t,servo(.4,220+k*40,300+k*50,.5),.3,.4); at(t+.1,chain(.4,.5,6),.3,.5)
    at(46.9,sting(1.2,.8),.5,.3); at(46.9,ding(1760,.8,.4),.2)
    # ---------------- cena 10: arranca o barbante ----------------
    at(47.5,whoosh(.4,300,3000,.6),.35); at(47.85,servo(.5,160,420,.6),.4,.4); at(47.85,chain(.5,.5,8),.35,.5)
    at(48.4,clink(.3,.6),.35); at(48.5,squeak(.4,700,.5),.35); at(48.6,twang(300,.6,.6),.45,.3)
    at(48.75,twang(520,.9,.7),.55,.3); at(48.75,snip(.5),.4,.4); at(48.9,whoosh(.4,1500,400,.5),.3)
    at(49.2,thud(.3,90,.9),.45); at(49.28,bounce(.7),.35)
    # ---------------- cena 11: quebra os fios ----------------
    at(49.4,static(.5,.5),.2); at(49.4,sting(1.2,.5),.3); at(49.45,hum(2,70,.5),.2)
    at(49.75,servo(.8,120,380,.6),.4,.4); at(49.8,chain(.8,.5,12),.35,.5)
    at(50.8,clink(.3,.5),.3); at(51.2,twang(260,.5,.5),.4,.4)
    for t in (51.4,): at(t,snip(.6),.7,.3); at(t,spark(.6,.7),.5,.3); at(t+.05,glitch(.5,.6),.4)
    at(51.5,whoosh(.4,1500,300,.5),.3); at(51.7,spark(.4,.5),.3); at(52.0,thud(.2,200,.5),.2); at(52.2,static(.6,.5),.2)
    # ---------------- cena 12: amarra o barbante ----------------
    at(53.4,whoosh(.4,300,3000,.6),.3); at(53.5,servo(.8,150,350,.6),.35,.4); at(53.5,chain(.9,.5,10),.3,.5)
    for k in range(10): at(54.4+k*.1,rattle(.12,.4),.2,.5)
    at(55.4,click(.04,1500,.8),.45); at(55.6,twang(240,.6,.6),.35,.4)
    at(55.4,servo(1.0,200,300,.5),.25,.5); at(56.2,chain(.7,.5,8),.3,.5); at(56.6,twang(440,.9,.7),.45,.3); at(56.6,squeak(.3,1200,.3),.2)
    # ---------------- cena 13: puxa a caixa e pega pilhas ----------------
    at(56.9,whoosh(.4,300,3000,.6),.3)
    for k in range(10): at(57.0+k*.2,thud(.2,70+(k%2)*10,.7),.45); at(57.0+k*.2,rattle(.15,.5),.2,.4); at(57.0+k*.2,servo(.18,200,260,.4),.2,.5)
    at(59.3,boom(.6,80,.6),.35); at(59.3,thud(.3,110,.8),.35)
    at(59.4,squeak(.4,500,.4),.3); at(59.6,servo(.4,150,330,.5),.35,.4)
    at(59.9,clink(.4,.7),.5,.3); at(60.0,clatter(.4,.5),.3,.5); at(60.1,ding(2093,.6,.4),.25)
    at(60.35,servo(.4,330,150,.5),.3,.4); at(60.6,chain(.4,.5,6),.25,.5)
    # ---------------- cena 14: acordada ----------------
    at(60.8,static(.5,.5),.18); at(60.8,riser(.8,.4,200,1800),.25); at(61.1,heart(3.3,70,.7),.45,.5)
    at(61.8,servo(.6,100,260,.5),.3,.5); at(62.3,sting(1.6,.9),.65,.3); at(62.3,ding(220,1.5,.5),.3,.3)
    # ---------------- cena 15: revelação ----------------
    at(64.6,boom(1.6,45,.95),.8); at(64.6,sting(1.6,.8),.5); at(64.6,glitch(.4,.6),.35)
    at(65.2,whoosh(.6,500,2500,.6),.3); at(65.9,boom(.7,70,.8),.5); at(65.9,hit(.2,200,.6),.4)
    at(66.4,pop(.14,520,.7),.4); at(66.5,ding(1318.5,1.4,.5),.35); at(66.6,ding(1760,1.2,.4),.25)

    # ============ v4: camadas ElevenLabs do vídeo anterior (arquivos já existentes) + novos efeitos ============
    def el(to,n,g=.5,dk=.3,mx=None):
        x=eleven(n); x=x[:int(mx*SR)] if mx else x; put(x,NEWT(to),g,dk)
    # cama contínua: trilha de mistério do vídeo anterior, em loop sob tudo
    mm=eleven('musica_misterio'); rep=int(np.ceil(N/len(mm)))+1; bed=np.tile(mm,rep)[:N]; bed=bed*np.minimum(1,np.arange(N)/(1.5*SR)); out+=bed*.30*(1-.55*duck)
    el(0,'sfx_riser',.4,.4); el(2.45,'sfx_glitch_cam',.55,.3); el(5.1,'sfx_sting',.4,.3); el(3.4,'sfx_passos',.35,.5,2.5)
    el(8.4,'sfx_whoosh',.35,.3); el(16.8,'sfx_arcade',.35,.5,5.0); el(21.5,'sfx_gameover',.35,.4)
    el(34.7,'sfx_contagem',.45,.2); el(37.3,'sfx_rewind',.5,.2); el(37.3,'sfx_boom',.45,.2); el(40.7,'sfx_sting',.4,.3)
    el(42.6,'sfx_flash',.35,.3); el(54.0,'sfx_riser',.3,.4); el(59.9,'sfx_pegar_cupcake',.45,.3); el(61.0,'sfx_cadeira_tremolo',.35,.5,3.0)
    el(60.8,'sfx_relogio',.35,.4,3.5); el(62.3,'sfx_sting',.4,.3); el(64.6,'sfx_boom',.5,.1); el(64.6,'sfx_sting',.4,.1)
    for t in (31.2,31.7,33.7,66.4): el(t,'sfx_pop',.4,.3)
    # chiado do "sem sinal"
    at(2.45,hiss(3.2,.7),.55,.25); at(51.4,hiss(2.2,.7),.5,.25); at(0.0,hiss(1.0,.3),.18,.5); at(54.0,hiss(.5,.4),.2,.5)
    # metal quando a Mangle mexe na tubulação e nas câmeras
    for t,g in ((49.45,.5),(49.8,.45),(50.8,.5),(51.4,.7),(51.55,.5),(53.6,.45),(54.5,.35),(55.4,.5),(56.2,.4),(56.6,.5),(59.3,.6),(59.6,.4),(60.0,.4),(62.0,.45)): at(t,metal(.9,1,380+int(t*13)%140),g,.3)
    for k in range(10): at(57.0+k*.2,tinks(.2,.6),.30,.4)
    for t in (49.9,50.3,54.1,54.8,55.0): at(t,tinks(.25,.7),.35,.4)
    # mouse (clique duplo) nas câmeras do Toy Freddy
    for tt in (22.62,23.45,24.19,24.88): at(tt,mouse(.8),.6,.1)
    for tt in (22.35,22.45,23.15,23.9,24.45): at(tt,tick(.04,.5),.2)
    for tt in (22.7,23.5,24.2,24.85): at(tt,static(.1,.5),.18)
    # movimentos do Toy Bonnie e da Toy Chica na cozinha / Withered e Bonnie no arcade
    for k in range(14): at(11.5+k*.38,shuffle(.3,.6),.22,.5)
    for k in range(10): at(11.8+k*.5,tap(.5),.22,.5)
    for t in (12.1,12.6,13.0,13.9,14.5,15.2): at(t,rattle(.3,.5),.18,.5)
    for k in range(12): at(17.2+k*.42,servo(.14,170+k%3*30,240,.4),.18,.5)
    for k in range(8): at(17.4+k*.6,shuffle(.25,.5),.15,.5)

    # ============ final comemorativo da Mangle (67.75 – fim) ============
    put(whoosh(.5,300,4000,.6),67.7,.4); put(pop(.14,700,.7),67.78,.5); put(boom(.8,90,.7),67.78,.3)
    for k,f in enumerate((784,988,1175,1568,1976,2349)): put(ding(f,.9,.5),67.82+k*.09,.28)
    for k in range(10): put(pop(.1,500+80*k,.5),67.95+k*.15,.18)
    put(ding(1046.5,1.6,.5),68.5,.3); put(ding(1318.5,1.6,.5),68.5,.25); put(ding(1568,1.6,.5),68.5,.22)
    for k in range(14): put(click(.02,3500+100*k,.6),67.9+k*.12,.2)
    # voz e limiter
    out=out+V*1.0
    out=np.tanh(out*.9)/np.tanh(.9)
    return out
def write(path,x):
    pcm=(np.clip(x,-1,1)*32767).astype('<i2')
    with wave.open(path,'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
