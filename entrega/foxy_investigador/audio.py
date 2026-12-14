import sys,subprocess,wave,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/foxy/work')
from sfxlib import *
from tmap import to_out as NT
TEND=108.0; N=int(TEND*SR); out=np.zeros(N)
v=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i','narr3.wav','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,dtype=np.float32).astype(float)
V=np.zeros(N); V[:min(N,len(v))]=v[:N]
w=int(.05*SR); e=np.sqrt(np.convolve(V**2,np.ones(w)/w,'same')); e=lp(e,6,1); duck=lp(np.clip(e/.04,0,1),3,1); duck=np.clip(duck,0,1)
def put(x,t,g=1.,dk=0.):
    s=int(t*SR)
    if s>=N or s<0: return
    x=x[:N-s]; seg_=np.arange(s,s+len(x)); out[s:s+len(x)]+=x*g*(1-dk*duck[seg_])
def music(a,b,x,g,fi=.6,fo=.8,dk=.62):
    d=b-a; m=x(d)[:int(d*SR)]; n=min(len(m),N-int(a*SR)); m=m[:n]*np.minimum(1,np.arange(n)/(fi*SR))*np.minimum(1,(n-np.arange(n))/(fo*SR)); s=int(a*SR); seg_=np.arange(s,s+n); out[s:s+n]+=m*g*(1-dk*duck[seg_])
def amb(a,b,fn,g,dk=.5): d=b-a; x=fn(d); put(x*np.minimum(1,np.arange(len(x))/(.8*SR))*np.minimum(1,(len(x)-np.arange(len(x)))/(.8*SR)),a,g,dk)
def rainamb(d,g=.5): n=noise(d); y=bp(n,1500,7000)*.7+hp(n,6000)*.25; return norm(y*(.8+.2*np.sin(t_(d)*2*np.pi*.4)),g)
def wind(d,g=.5): n=lp(noise(d),500); return norm(n*(.6+.4*np.sin(t_(d)*2*np.pi*.17+1)),g)
def thunder(g=.8): d=2.8; t=t_(d); n=lp(noise(d),260)*np.exp(-t*1.1)*(1+.6*np.sin(t*9)); n+=sine(np.linspace(80,35,len(t)),d)*np.exp(-t*1.6)*.7; return norm(n*env(len(t),.03,.8),g)
def metalclank(g=.6): return norm(sine(520,.5)*np.exp(-t_(.5)*9)+sine(1330,.5)*np.exp(-t_(.5)*14)*.6+hp(noise(.5),3000)*np.exp(-t_(.5)*50)*.5,g)
def bite(g=.5): d=.18; t=t_(d); return norm(hp(noise(d),600)*np.exp(-t*30)+sine(180,d)*np.exp(-t*25)*.5,g)
def chew(g=.4): return norm(lp(noise(.1),900)*np.sin(np.linspace(0,np.pi,int(.1*SR)))**2,g)
def paper(g=.4): return norm(hp(noise(.35),2500)*(np.random.RandomState(2).rand(int(.35*SR))>.4)*np.exp(-t_(.35)*6),g)
def scrape(d=.5,g=.4): return norm(bp(noise(d),2500,6000)*(.6+.4*np.sin(t_(d)*2*np.pi*14))*np.exp(-t_(d)*2),g)
# ---------------- música ----------------
music(0,9.1,lambda d:mus_hook(d,.6),.40,.5,.8); music(9.1,66.9,lambda d:mus_invest(d,92,.6),.38,.8,.6)
music(66.9,69.4,lambda d:mus_tension(d,.6),.4,.3,.3)
music(72.6,102.3,lambda d:mus_tension(d,.6),.42,.8,.4)
music(102.5,108,lambda d:mus_end(d,.6),.5,.1,.8)
amb(0,108,lambda d:hum(d,55,.5),.07,.4)
for a,b in ((0,9.1),(88,97.1)): amb(a,b,lambda d:wind(d,.6),.12)
amb(29.0,32.5,lambda d:rainamb(d,.6),.2); amb(88,97.1,lambda d:rainamb(d,.6),.22); amb(69.6,72.4,lambda d:rainamb(d,.5),.07,.2); amb(83.1,88,lambda d:rainamb(d,.5),.1)
amb(32.5,37.5,lambda d:hum(d,110,.4),.05,.4); amb(22.9,29.0,lambda d:hum(d,70,.4),.05,.4)       # zumbido do duto / escuridão
def E(t,x,g=1.,dk=0.): put(x,NT(t),g,dk)
def steps(a,b,dt,g=.3,dk=.5,var=.0):
    t=a; i=0
    while t<b: E(t,step(.5+.2*(i%2)),g*(1-.15*(i%2)),dk); t+=dt; i+=1
def S_(a,b,dt,fn,g,dk=.5):
    t=a
    while t<b: E(t,fn(),g,dk); t+=dt
for t in (3.4,6.9,20.3,22.0,38.8,86.7,89.4,92.9,94.4): E(t,thunder(.8),.55,.4)
# transições de cena: whoosh suave
for tb in (9.1,14.6,19.6,22.9,29.0,32.5,37.5,42.4,52.0,57.2,66.9,73.4,83.1,88.0,97.1,102.4): put(whoosh(.35,260,1800,.5),tb-.08,.16,.4)
# fotinhas (balão de menção)
for t0 in (17.74,18.42,34.12,59.58,60.28,83.88): E(t0-.05,pop(.12,740,.7),.4,.5); E(t0+.02,ding(1320,.35,.35),.14,.5)
# ---- cena 1: Pirate Cove
put(click(.03,2400,.9),.05,.5); put(blip(880,.08,.5),.12,.3); put(hit(.3,70,.6),.2,.3)
put(servo(.6,140,360,.5),1.12,.4,.4); put(metalclank(.5),1.4,.3,.4); put(servo(.5,200,400,.5),3.1,.35,.4); put(chain(.4,.5,6),3.3,.3,.4)
put(metalclank(.7),4.4,.55,.2); put(boom(.6,70,.7),4.4,.4,.2)
for t in (5.4,5.9,6.4,6.9): put(scrape(.3,.4),t,.18,.5); put(rattle(.4,.4),t+.1,.18,.5)       # apalpa o chão
for k in range(6): put(step(.7),8.3+k*.17,.35,.4)
put(sting(1.6,.7),9.14,.45,.3)
steps(9.7,10.7,.3,.25)
# ---- mural
for i in range(6): put(ding(660+i*55,.5,.4),11.82+.4*i if False else 11.82+.2*i,.22,.5); put(paper(.3),11.8+.2*i,.2,.5)
# ---- Toy Chica
E(14.7,thud(.3,100,.7),.5,.4); E(15.1,paper(.5),.5,.5); E(15.45,clink(.4,.5),.35,.5); E(15.5,servo(.5,200,380,.4),.25,.5)
E(16.3,clink(.3,.5),.22,.5); E(17.78,clatter(.4,.5),.3,.5); E(17.74,servo(.4,300,200,.4),.25,.5); E(18.42,servo(.4,300,200,.4),.25,.5); E(17.7,whoosh(.25,300,1200,.5),.12,.5)
# ---- Freddy / palco
E(23.4,servo(.5,150,300,.5),.25,.5); E(23.7,scrape(.5,.5),.38,.5); E(24.6,thud(.2,150,.6),.3,.5); E(24.9,paper(.4),.35,.5); E(25.3,bite(.7),.5,.4)
for k in range(5): E(25.55+k*.16,chew(.5),.4,.5)
E(25.0,servo(.4,180,260,.4),.2,.5); E(24.7,clink(.3,.5),.2,.5)
# ---- Toy Bonnie e Balloon Boy
E(26.55,click(.03,1500,.9),.5); E(26.85,click(.03,1900,.9),.5)
steps(26.7,28.0,.24,.26); steps(26.7,28.0,.28,.22)
E(27.3,whoosh(.5,500,1400,.5),.14,.5); E(28.4,whoosh(.5,500,1400,.5),.14,.5)
E(28.9,squeak(.25,900,.4),.3,.5); E(29.0,gasp() if False else noise(.2)*0,.0,.5)
steps(29.0,29.7,.22,.24)
E(29.7,squeak(.3,1100,.4),.3,.5); E(29.95,thud(.2,130,.5),.4,.4); E(30.45,thud(.2,130,.5),.4,.4)
steps(30.2,30.7,.18,.25); steps(31.4,32.0,.2,.25)
E(30.6,sting(.6,.5),.3,.4); E(30.62,click(.03,2500,.9),.3,.5); E(30.7,ding(1760,.5,.4),.2,.5)
for t in (31.6,31.95,32.2): E(t,thud(.2,130,.5),.35,.4)
E(31.45,click(.03,1700,.9),.4,.5); E(31.8,whoosh(.4,400,1600,.5),.14,.5); E(32.1,whoosh(.4,400,1600,.5),.14,.5)
S_(31.5,32.4,.3,lambda:blip(1000+int(np.random.rand()*600),.05,.3),.12,.5)
# ---- Withered na tempestade (relato)
for t in (20.3,22.0): E(t,rattle(.5,.5),.4,.4); E(t+.05,squeak(.3,260,.3),.2,.5)
E(19.8,servo(.6,140,220,.4),.22,.4); E(21.0,metalclank(.3),.12,.5)
# ---- Mangle no duto + Toy Chica cozinhando
E(32.6,metalclank(.7),.28,.4); E(32.65,servo(.6,90,200,.4),.22,.4); E(33.0,chain(.6,.5,7),.22,.5)
S_(32.8,34.3,.43,lambda:stir(.4,.4),.3,.55)
E(34.3,clink(.4,.5),.4,.5); E(34.35,servo(.4,200,300,.4),.2,.5)
for i,t in enumerate((34.9,35.2,35.5)): E(t,lp(noise(.3),700)*np.hanning(int(.3*SR))*.5,.5,.5); E(t+.18,clink(.2,.4),.2,.5)
E(34.5,chain(.7,.5,8),.2,.5); E(35.6,chain(.5,.5,6),.2,.5)
for i,t in enumerate((36.0,36.5,37.0)): E(t,pop(.2,300,.7),.35,.5); E(t+.05,sweep(900,200,.4)*.3,.25,.5); E(t+.42,ding(1760+i*220,.5,.4),.18,.5); E(t+.45,click(.02,2400,.9),.2,.5)
steps(32.5,32.5,1)
# ---- Foxy ouve / CTA
E(38.9,servo(.5,150,260,.4),.18,.4)
put(riser(1.4,.4,200,1800),42.0,.25,.4)
put(pop(.14,700,.8),45.1,.5); put(click(.03,2200,.9),45.15,.5); put(pop(.14,560,.8),47.2,.5); put(click(.03,2000,.9),47.25,.5)
put(whoosh(.3,400,2400,.5),43.6,.2,.4); put(whoosh(.3,400,2400,.5),43.9,.2,.4); put(whoosh(.3,400,2400,.5),46.0,.2,.4); put(servo(.3,300,500,.4),44.9,.2,.4); put(servo(.3,300,500,.4),47.0,.2,.4)
put(hit(.35,150,.9),48.58,.7); put(hit(.35,130,.9),49.64,.7); put(hit(.35,110,.9),50.54,.75)
put(sweep(2000,200,.8)*.3*env(int(.8*SR),.02,.5),51.3,.5,.3)
S_(53.4,55.0,.5,lambda:paper(.3),.22,.5)
put(ding(1760,.9,.4),55.66,.25,.4)
for t in (57.24,61.38,63.88): put(sweep(1800,150,.55)*.35*env(int(.55*SR),.02,.3),t-.2,.5,.3); put(glitch(.25,.5),t,.3,.3); put(static(.5,.3),t-.4,.25,.4)
put(boom(1.6,45,.9),69.38,.7); put(metalclank(.8),69.5,.35)
# ---- flashback: Withered Chica come o cupcake
steps(75.0,76.4,.3,.22); steps(75.0,76.2,.26,.2)
E(76.3,servo(.4,200,320,.4),.22,.5); E(76.7,clink(.3,.5),.3,.5); E(76.8,paper(.5),.4,.5); E(77.3,bite(.7),.45,.4)
for k in range(6): E(77.45+k*.17,chew(.5),.35,.5)
E(78.2,squeak(.3,500,.3),.2,.5)
S_(79.4,80.4,.12,lambda:scrape(.1,.4),.16,.5); E(80.5,servo(.4,300,200,.4),.2,.5)
# ---- Freddy ocupado / Withered corre
steps(83.2,85.6,.16,.32); steps(85.6,88.0,.14,.34)
for t in (84.5,84.95,85.4): E(t,thud(.2,150,.6),.4,.4); E(t+.03,clatter(.25,.5),.2,.5)
# ---- roubo na Pirate Cove
S_(88.3,94.0,1.1,lambda:lp(noise(.7),260)*np.hanning(int(.7*SR))*.5,.3,.5)      # Foxy ronca
steps(88.2,90.5,.55,.14); steps(90.5,91.2,.3,.12)
put(servo(.5,200,320,.5),90.5,.3,.4); put(click(.02,1800,.9),94.1,.4,.3); put(metalclank(.4),94.16,.4,.3); put(servo(.5,250,400,.4),94.3,.25,.3)
steps(95.5,96.4,.2,.14)
# ---- esconderijo: limpa o dente com o gancho
steps(97.2,98.8,.28,.22)
S_(99.9,101.75,.24,lambda:scrape(.18,.5),.3,.5)
S_(100.0,101.7,.48,lambda:ding(2600,.3,.3),.1,.5)
E(101.9,servo(.6,120,200,.4),.3,.4); put(metalclank(.4),102.2,.35,.3)

# ---------------- v7: mais efeitos / fluidez ----------------
for t in (74.4,74.7): E(t,thud(.15,200,.5),.25,.5)
steps(75.0,76.3,.3,.3,.5)                       # Withered entra na cozinha
E(76.5,servo(.4,150,300,.5),.3,.5); E(77.0,servo(.4,200,350,.5),.3,.5); E(77.55,bite(.5),.55,.4)
for i in range(5): E(77.7+i*.2,chew(.4),.35,.5)
E(78.2,pop(.15,500,.6),.3,.5); E(79.7,servo(.5,260,380,.5),.25,.5)
for i in range(6): E(79.7+i*.45,scrape(.25,.3),.15,.5)           # esfrega o dente desesperada
steps(83.1,85.6,.26,.32,.4); steps(85.6,88.0,.22,.34,.4)           # corre
for t in (90.2,90.75,91.3,91.85): E(t,step(.5),.22,.5)              # anda de mansinho
E(92.4,servo(.7,120,260,.4),.3,.5); E(93.45,rattle(.4,.4),.3,.5); E(94.14,metalclank(.5),.7,.2); E(94.18,bite(.5),.5,.3)
steps(95.0,97.0,.5,.22,.5); steps(97.1,98.9,.34,.3,.5)
E(99.15,servo(.5,200,330,.5),.3,.5); E(99.3,metalclank(.3),.3,.5)
for i in range(7): E(99.98+i*.25,scrape(.2,.5),.3,.5)
E(101.74,servo(.5,300,200,.5),.3,.5); E(102.0,squeak(.5,180,.5),.4,.3); E(102.22,metalclank(.4),.5,.3)
# batimento de tensão na investigação e no close
t=57.5
while t<66.5: E(t,thud(.22,60,.8),.22,.5); E(t+.28,thud(.18,55,.6),.14,.5); t+=1.05
t=69.7
while t<72.8: E(t,thud(.22,55,.9),.3,.5); E(t+.25,thud(.18,50,.7),.2,.5); t+=.75
# ambiente: madeira / vento curto entre cenas
for t in (12.6,41.0,56.0,64.0,75.4,89.0,100.4): E(t,squeak(.6,140,.5),.12,.5)
# ---- final
put(servo(.4,150,300,.5),102.15,.3,.3)
steps(102.5,103.2,.28,.22)
put(sting(1.6,.8),102.64,.55,.2); put(hit(.3,90,.9),103.45,.6,.2); put(metalclank(.5),105.0,.45,.3); put(pop(.14,620,.8),106.66,.5)
out=out+V*(0. if __import__('os').environ.get('SFXONLY') else 1.0); out=np.tanh(out*.9)/np.tanh(.9)
pcm=(np.clip(out,-1,1)*32767).astype('<i2')
with wave.open('sfx.wav' if __import__('os').environ.get('SFXONLY') else 'mix.wav','wb') as wv: wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes(pcm.tobytes())
w=SR//2; r=[float(np.sqrt((out[i:i+w]**2).mean())) for i in range(0,int(107.5*SR)-w,w)]; print('min rms',round(min(r),3),'median',round(float(np.median(r)),3),'peak',round(float(np.abs(out).max()),2))
