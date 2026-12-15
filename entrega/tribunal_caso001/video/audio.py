import numpy as np,wave,sys
sys.path.insert(0,'.')
import sfxlib as S
SR=S.SR; TEND=53.0; N=int(TEND*SR)
voz=np.load('voz.npy'); 
def add(buf,x,t,g=1.0):
    i=int(t*SR); 
    if i<0 or i>=len(buf): return
    x=np.asarray(x)*g; e=min(len(buf)-i,len(x)); buf[i:i+e]+=x[:e]
sfx=np.zeros(N); mus=np.zeros(N)
A=lambda f,t,g=1.0: add(sfx,f,t,g)
# martelo (madeira seca) + estalo
def gav(g=1.0): return S.hit(.22,210,.9)*g+S.click(.04,1500,.5)[:int(.22*SR)].tolist().__len__()*0 if False else S.hit(.22,210,.9)*g
for t,g in ((.65,.8),(9.30,.9),(42.0,1.0)): A(S.hit(.25,200,.9),t,g); A(S.click(.05,1800,.6),t,g*.7)
A(S.bounce(.4),42.1,.5)
# glacê: forma, gota, splat
A(S.pop(.1,900,.35),1.0,.6); A(S.whoosh(.35,2500,900,.18),1.8,.5); A(S.thud(.18,130,.4),2.15,.7); A(S.flour(.25,.3),2.17,.6)
# transições de câmera
A(S.whoosh(.5,300,3500,.5),4.6,.6); A(S.whoosh(.5,300,3500,.5),7.3,.5)
for t in (9.0,13.35,18.10): A(S.pop(.12,500,.4),t-.05,.5)
A(S.whoosh(.35,400,2500,.4),12.95,.4); A(S.whoosh(.35,400,2500,.4),17.8,.4)
# pergunta ao júri: respiro e glitch para gravação
A(S.glitch(.6,.5),27.65,.8); A(S.static(.9,.35),27.7,.45); A(S.click(.05,2400,.6),28.35,.8)
# gravação: gancho, fita, bolo desliza, BB, balões
A(S.servo(.5,180,380,.3),29.6,.5); A(S.clink(.5,.5),30.9,.8); A(S.twang(260,.8,.4),31.0,.7); A(S.whoosh(.5,200,1200,.3),31.2,.6)
for t in (32.35,32.7,33.0): A(S.step(.45),t,.7)
A(S.balloon_pop(.5),33.25,.5); A(S.whoosh(1.4,500,2200,.3),33.35,.55); A(S.squeak(.35,700,.35),33.8,.5); A(S.squeak(.4,1000,.3),34.6,.4); A(S.twang(440,1.2,.35),35.2,.5)
A(S.whoosh(.4,200,1800,.3),36.2,.4); A(S.squeak(.2,1300,.3),36.4,.4)
# volta ao tribunal: tensão, estalo, queda, impacto
A(S.riser(1.9,.5,150,3000),38.6,.6); A(S.heart(1.8,100,.45),38.6,.5)
A(S.click(.03,3200,.9),40.45,1.0); A(S.twang(900,.35,.5),40.46,.5)
A(S.whoosh(.45,2500,200,.3),40.62,.55)            # queda
A(S.thud(.4,70,.9),41.05,1.0); A(S.boom(.7,60,.8),41.06,.7); A(S.flour(.5,.8),41.07,.9); A(S.pop(.2,260,.5),41.2,.5)
A(S.bounce(.45),41.3,.6); A(S.stamp(.7),42.0,.35)
# final
A(S.whoosh(.4,500,3000,.4),49.35,.5); A(S.pop(.14,600,.45),49.9,.8); A(S.pop(.14,720,.45),50.3,.8); A(S.ding(990,1.0,.4),50.9,.5)
# música por trechos
def mix(f,a,b,g,**k):
    d=b-a; x=f(d,g=g,**k) if k else f(d,g=g); add(mus,x,a)
mix(S.mus_invest,0,27.7,.28); mix(S.mus_tension,28.4,40.3,.34); mix(S.mus_end,41.15,46.8,.30); mix(S.mus_invest,47.0,53.0,.22)
# ducking: reduz música/efeitos de fundo sob a voz (suavizado)
env=np.abs(voz); k=int(.12*SR); env=np.convolve(env,np.ones(k)/k,'same'); env=np.clip(env/np.percentile(env[env>0],90),0,1)
duck=1-.55*env
out=voz*1.0+mus*duck*.9+sfx*(1-.25*env)
# micro-pausa da música antes da queda
i0=int(40.30*SR); i1=int(40.55*SR); out[i0:i1]-=mus[i0:i1]*duck[i0:i1]*.9
out=np.tanh(out*.9)/np.tanh(.9)
with wave.open('mix.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out,-1,1)*32767).astype('<i2').tobytes())
print('ok',len(out)/SR)
