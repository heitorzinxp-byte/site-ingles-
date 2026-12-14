import sys,subprocess,numpy as np,wave
sys.path.insert(0,'.')
from sfxlib import *
from scipy import signal as sg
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
    # voz e limiter
    out=out+V*1.0
    out=np.tanh(out*.9)/np.tanh(.9)
    return out
def write(path,x):
    pcm=(np.clip(x,-1,1)*32767).astype('<i2')
    with wave.open(path,'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
