import sys; sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/foxy/work')
from scenes import *
import scenes3
from scenes3 import sc1,sc2,sc3,sc4,sc5,sc6,sc7
import scenes2,scenes4,scenes5
from scenes4 import sc3,sc6,sc7
from scenes5 import sc9
import scenes6
from scenes6 import sc3,sc5,sc14,sc15,sc16,sc17,sc18
from tmap import to_cont,to_out
from pxfont import pxtext
from lib import _C
TEND=107.65+.35
SCN=[(0,9.1,sc1),(9.1,14.6,sc2),(14.6,19.6,sc3),(19.6,23.1,sc4),(23.1,26.4,sc5),(26.4,32.5,sc6),(32.5,37.5,sc7),(37.5,42.4,sc8),(42.4,48.55,sc9),(48.55,52.0,sc10),(52.0,57.2,sc11),(57.2,66.9,sc12),(66.9,73.4,sc13),(73.4,83.1,sc14),(83.1,88.0,sc15),(88.0,97.1,sc16),(97.1,102.4,sc17),(102.4,TEND+1,sc18)]
FX=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',70); FB=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf',30)
WD=[w for w in json.load(open(WK+'/words.json')) if not (19.5<=w['s']<23.1)]
FIX={'Whither':'Withered','-noite,':'noite,','-se':'se','removê':'removê','-la':'-la','acordá':'acordá','-lo.':'-lo.','pirate':'Pirate','cove.':'Cove.','À':'À','meia':'meia','1...':'1...'}
for w in WD: w['w']=FIX.get(w['w'],w['w'])
# junta tokens com hífen
M=[]
for w in WD:
    if w['w'] in ('-se','-la','-lo.','-noite,') and M: M[-1]['w']+=w['w']; M[-1]['e']=w['e']
    else: M.append(dict(w))
for w in M:
    a_=w['s']; b_=w['e']; w['s']=to_out(a_); w['e']=to_out(max(a_,b_-1e-3))+(b_-max(a_,b_-1e-3)) if b_>a_ else w['s']+.1
from tmap import WL,DELTA
for w in json.load(open(WK+'/newwc_words.json')):
    tx={'Withertica':'Withered Chica'}.get(w['w'],w['w']); M.append({'w':tx,'s':29.1+w['s'],'e':29.1+w['e']})
M.sort(key=lambda w:w['s'])
# grupos de 3–5 palavras
CH=[];cur=[]
for w in M:
    cur.append(w); tx=' '.join(x['w'] for x in cur)
    if len(cur)>=4 or tx[-1] in '.?!' or (len(cur)>=3 and tx[-1]==',') :
        CH.append(cur); cur=[]
if cur: CH.append(cur)
def subs(big,t):
    c=None
    for i,g in enumerate(CH):
        a=g[0]['s']; b=(CH[i+1][0]['s'] if i+1<len(CH) else g[-1]['e']+.4)
        if a-.05<=t<min(b,g[-1]['e']+.7): c=g; break
    if not c: return big
    d=ImageDraw.Draw(big,'RGBA'); ws=[x['w'] for x in c]; txt=' '.join(ws); F_=FX
    wd=d.textlength(txt,font=F_)
    if wd>980: F_=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',int(70*980/wd)); wd=d.textlength(txt,font=F_)
    x=540-wd/2; y=1655; sp=d.textlength(' ',font=F_)
    for x_ in c:
        a=x_['s']; act=a<=t<x_['e']+.05 or (t>=a and x_ is c[-1])
        col=(255,222,60) if act else (255,255,255) if t>=a else (170,170,180)
        d.text((x,y),x_['w'],font=F_,fill=col,anchor='lm',stroke_width=9,stroke_fill=(10,6,14)); ww=d.textlength(x_['w'],font=F_)
        x+=ww+sp
    return big
def post(big,t):
    d=ImageDraw.Draw(big,'RGBA')
    for p in POST:
        if p[0]=='t':
            _,txt,y,size,col,st,a=p; f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',int(size*1.1)); L=Image.new('RGBA',big.size,(0,0,0,0)); ld=ImageDraw.Draw(L)
            wd=ld.textlength(txt,font=f)
            if wd>1000: f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',int(size*1.1*1000/wd))
            ld.text((540,y*4),txt,font=f,fill=col+(int(255*a),),anchor='mm',stroke_width=st,stroke_fill=(0,0,0,int(255*a))); big.alpha_composite(L) if big.mode=='RGBA' else big.paste(L,(0,0),L)
        elif p[0]=='p':
            _,txt,(x,y),size=p; f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',size*4); d.text((x*4,y*4),txt,font=f,fill=(90,50,0),anchor='mm')
    return big
GR=np.random.RandomState(7)
def grade(im,t,a,b):
    u=(t-a)/max(.1,b-a); z=1+.06*ease(u) if int(a*10)%2==0 else 1.06-.06*ease(u)
    im=zoom(im.convert('RGBA'),z,135,240) if z>1.003 else im
    arr=np.array(im.convert('RGB')).astype(float)
    arr*=np.array([.86,.94,1.06]); fl=1-.07*(1 if (int(t*24)%97 in (3,4,40)) else 0)
    arr=arr*.97*fl+GR.normal(0,5.5,arr.shape[:2])[...,None]
    y,x=np.mgrid[0:480,0:270]; d=np.sqrt(((x-135)/135)**2+((y-240)/240)**2); arr*=np.clip(1.15-d*.42,.45,1)[...,None]
    for i in range(14):   # poeira flutuando
        rr=random.Random(i); px=(rr.random()*270+t*(3+i%4)*(1 if i%2 else -1))%270; py=(rr.random()*480-t*(5+i%3))%480
        arr[int(py),int(px)]=arr[int(py),int(px)]*.4+np.array([200,210,230])*.6
    return Image.fromarray(arr.clip(0,255).astype('uint8')).convert('RGBA')
MENT=[(17.74,'freddy','FREDDY'),(18.42,'wchica','WITHERED CHICA'),(34.12,'tchica','TOY CHICA'),(59.58,'freddy','FREDDY'),(60.28,'wchica','WITHERED CHICA'),(83.88,'freddy','FREDDY')]
def bubble_img(kind,name):
    key=('bub',kind,name)
    if key not in _C:
        B=Image.new('RGBA',(76,92),(0,0,0,0)); d=ImageDraw.Draw(B)
        d.rounded_rectangle([2,2,73,70],8,fill=(34,26,20,255)); d.rounded_rectangle([4,4,71,68],7,fill=(250,246,236,255)); d.polygon([(14,66),(34,66),(10,84)],fill=(34,26,20,255)); d.polygon([(17,66),(31,66),(13,79)],fill=(250,246,236,255))
        d.rounded_rectangle([9,9,66,46],5,fill=(14,10,22,255))
        s=spr(kind,arm=0) if kind not in ('bb','mangle') else spr(kind); top=s.crop((18,0,122,86)); kk=min(54/top.width,36/top.height); top=top.resize((int(top.width*kk),int(top.height*kk)),NE); B.alpha_composite(top,(37-top.width//2,10+(36-top.height)//2))
        parts=name.split(' ')
        if len(parts)==1: pxtext(B,name,38,58,1,(40,26,20))
        else: pxtext(B,parts[0],38,53,1,(40,26,20)); pxtext(B,parts[1],38,62,1,(40,26,20))
        _C[key]=B
    return _C[key]
def bubbles(im,t):
    slot=0
    for i,(t0,kind,name) in enumerate(MENT):
        d=t-(to_out(t0)-.05)
        if 0<=d<1.55:
            a=ease(d/.16)*(1-ease((d-1.3)/.25)); s=.35+.65*ease(d/.18)+.06*math.sin(d*12)*(1 if d<.5 else 0)
            B=bubble_img(kind,name); w_,h_=max(1,int(B.width*s)),max(1,int(B.height*s)); B=B.resize((w_,h_),NE)
            if a<1: B=B.copy(); B.putalpha(B.getchannel('A').point(lambda v:int(v*a)))
            x=206 if i%2==0 else 62; y=112+(0 if i%2==0 else 0)
            im.alpha_composite(B,(int(x-w_/2),int(y-h_/2)))
    return im
def scene_big(n):
    t=n/FPS; POST.clear(); tc=to_cont(t)
    for a,b,f in SCN:
        if a<=tc<b: im=grade(f(tc,tc-a),tc,a,b); break
    im=bubbles(im.convert('RGBA'),t)
    return im.convert('RGBA').resize((1080,1920),NE)
def compose(big,t):
    # fade-in/out e transições
    if t<.4: big=Image.blend(Image.new('RGBA',big.size,(0,0,0,255)),big,ease(t/.4))
    post(big,t); big=big.convert('RGB'); big=subs(big,t); d=ImageDraw.Draw(big,'RGBA'); d.text((540,1840),'heitorzinxp',font=FB,fill=(255,255,255,90),anchor='mm'); return big
def frame_raw(n): return compose(scene_big(n),n/FPS)
BOUND=sorted(set(round(to_out(a),3) for a,bb,f in SCN[1:]))
def frame(n):
    t=n/FPS; big=scene_big(n)
    for B in BOUND:
        if B<=t<B+.22 and B>1:
            a=ease((t-B)/.22); pst=list(POST); prev=scene_big(max(0,int((B-.03)*FPS))); POST.clear(); POST.extend(pst)
            big=Image.blend(prev.convert('RGB'),big.convert('RGB'),a).convert('RGBA'); break
    return compose(big,t)
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='frames':
    for t in sys.argv[2:]: frame(int(float(t)*FPS)).resize((360,640)).save(WK+f'/fr_{t}.png')
