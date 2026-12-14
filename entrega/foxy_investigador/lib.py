import sys,os,math,random,json,subprocess
R='/tmp/claude-0/s/519464560504/scratchpad/foxy/repo/animacao_modelo'; WK='/tmp/claude-0/s/519464560504/scratchpad/foxy/work'
for p in ('fvf','gfg','sbj','tvw'): sys.path.insert(0,R+'/'+p)
sys.path.insert(0,WK)
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
import numpy as np
import chars_local as CL, chars5 as C5
NE=Image.NEAREST; W,H=270,480; FPS=24
CEN=R+'/fvf/cen/'
def cl(x,a=0,b=1): return max(a,min(b,x))
def ease(x): x=cl(x); return x*x*(3-2*x)
def lerp(a,b,t): return a+(b-a)*t
def seg(t,pts):  # interpolação por keyframes [(t,v),...]
    ts=[p[0] for p in pts]; vs=[p[1] for p in pts]; return float(np.interp(t,ts,vs))
_C={}
_KIND={}
NORM={'foxy':1.07,'tchica':.97,'wchica':.965,'tfreddy':.97,'tbonnie':.955,'mangle':.97,'bb':1.03,'freddy':1.0}
def spr(kind,**kw):
    stain=kw.pop('stain',False); key=(kind,stain,tuple(sorted(kw.items())))
    if key not in _C:
        f={'foxy':CL.foxy,'freddy':CL.freddy,'wchica':C5.w_chica,'tchica':lambda **k:C5.toy('chica',**k),'tbonnie':lambda **k:C5.toy('bonnie',**k),'tfreddy':lambda **k:C5.toy('freddy',**k),'mangle':C5.mangle,'bb':C5.bb}[kind]
        im=f(**kw).copy()
        if stain:
            px=im.load()
            for x,y in ((70,49),(71,49),(70,50),(71,50),(72,50),(71,51),(72,51),(70,51)): px[x,y]=(255,120,170,255)
            for x,y in ((70,52),(71,52),(73,50)): px[x,y]=(214,70,120,255)
            px[70,49]=(255,200,225,255)
        _C[key]=im; _KIND[id(im)]=kind
    return _C[key]
def put(im,s,x,fy,k=1.5,rot=0,flip=False,sx=1,sy=1,alpha=255,dark=None,sh=True):
    k=k*NORM.get(_KIND.get(id(s)),1.0)
    if sh and alpha>200: shadow(im,x,fy,int(56*k),105)
    key=(id(s),k,flip)
    if key not in _C:
        t=s.resize((int(s.width*k),int(s.height*k)),NE); _C[key]=t.transpose(Image.FLIP_LEFT_RIGHT) if flip else t; _C[('keep',id(s))]=s
    t=_C[key]; px_,py_=(70*k if not flip else (140-70)*k),188*k
    if sx!=1 or sy!=1: t=t.resize((max(1,int(t.width*sx)),max(1,int(t.height*sy))),NE); px_*=sx; py_*=sy
    if dark: t=_tint(t,dark)
    if alpha<255: t=t.copy(); t.putalpha(t.getchannel('A').point(lambda v:v*alpha//255))
    if rot:
        P=Image.new('RGBA',(t.width*2+4,t.height*2+4),(0,0,0,0)); c=(P.width//2,P.height//2); P.alpha_composite(t,(int(c[0]-px_),int(c[1]-py_))); P=P.rotate(rot,resample=NE,center=c); im.alpha_composite(P,(int(x-c[0]),int(fy-c[1])))
    else: im.alpha_composite(t,(int(x-px_),int(fy-py_)))
def _tint(t,c):
    a=np.array(t).astype(float); a[...,:3]*=np.array(c); return Image.fromarray(a.clip(0,255).astype('uint8'))
def tint(im,c):
    a=np.array(im).astype(float); a[...,:3]*=np.array(c); return Image.fromarray(a.clip(0,255).astype('uint8'))
def img(p):
    if p not in _C: _C[p]=Image.open(CEN+p).convert('RGBA')
    return _C[p]
def vig(im,s=.5):
    if 'vg' not in _C:
        y,x=np.mgrid[0:H,0:W]; d=np.sqrt(((x-W/2)/(W/2))**2+((y-H/2)/(H/2))**2); _C['vg']=np.clip(1-(d-.45)*.55,.35,1)[...,None]
    a=np.array(im).astype(float); a[...,:3]*=1-(1-_C['vg'])*(s/.5); return Image.fromarray(a.clip(0,255).astype('uint8'))
def zoom(im,z,cx,cy):
    if z<=1: return im
    w,h=int(W/z),int(H/z); x0=int(cl(cx-w/2,0,W-w)); y0=int(cl(cy-h/2,0,H-h)); return im.crop((x0,y0,x0+w,y0+h)).resize((W,H),NE)
def flash(im,a):
    if a<=0.01: return im
    return Image.blend(im,Image.new('RGBA',im.size,(210,225,255,255)),cl(a)*.55)
def lightning(t,times):
    a=0
    for t0 in times:
        d=t-t0
        if 0<=d<.45: a=max(a,(1 if d<.06 else 0)*1.0+(.7 if .1<d<.16 else 0)+max(0,.35-d)*.5)
    return cl(a)
def rain(im,t,box,dens=40,seed=1,col=(150,175,215,170)):
    d=ImageDraw.Draw(im); x0,y0,x1,y1=box; rr=random.Random(seed)
    for i in range(dens):
        x=x0+rr.random()*(x1-x0); sp=rr.uniform(90,150); y=y0+((rr.random()*(y1-y0)+t*sp)%(y1-y0))
        if y+5<y1: d.line([(x,y),(x-1,y+5)],fill=col)
def walk(t,sp=2.4): ph=(t*sp)%1; return [-1,0,1,0][int(ph*4)],abs(math.sin(ph*math.pi*2))*1.6
FT=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',120)
POST=[]
def title(txt,y,size,col=(255,255,255),st=10,a=1.):
    POST.append(('t',txt,y,size,col,st,a))
def shadow(im,x,fy,w=60,a=90):
    L=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(L).ellipse([x-w/2,fy-5,x+w/2,fy+5],fill=(0,0,0,a)); im.alpha_composite(L)

# ================= v3: braços DO PRÓPRIO SPRITE, rotacionados/encurtados em torno do ombro =================
SHO={'tchica':((50,77),(92,77)),'wchica':((49,79),(93,79)),'tbonnie':((44,86),(97,86)),'tfreddy':((43,88),(97,88)),'bb':((46,106),(94,106))}
POSES={'tchica':('arm',(0,2,5)),'wchica':('arm',(0,2,5)),'tbonnie':('arm',(0,2,5)),'tfreddy':('arm',(0,2,5)),'bb':('arms',('none','hold','up','point'))}
_ARM={}
def _pose(kind,p,**kw):
    key,vals=POSES[kind]; kw={a:b for a,b in kw.items() if a!=key}; return spr(kind,**{key:p},**kw)
def armless(kind,**kw):
    k_=(kind,tuple(sorted(kw.items())))
    if k_ not in _ARM:
        key,vals=POSES[kind]; kw2=dict(kw); kw2.setdefault('balloon',False) if kind=='bb' else None; ims=[np.array(_pose(kind,p,**kw2)) for p in vals]
        base=ims[0].copy(); same=np.ones(base.shape[:2],bool)
        for im in ims[1:]: same&=(np.abs(im.astype(int)-base.astype(int)).sum(2)<12)
        body=base.copy(); body[~same]=0; bi=Image.fromarray(body); _KIND[id(bi)]=kind
        layers={}
        for p,im in zip(vals,ims):
            dif=(np.abs(im.astype(int)-body.astype(int)).sum(2)>=12)&(im[...,3]>0); L=im.copy(); L[~dif]=0
            for side in (0,1):
                M=L.copy(); M[:,(70 if side==0 else 0):(140 if side==0 else 70)]=0   # esquerdo x<70, direito x>=70
                if M[...,3].any():
                    sh=SHO[kind][side]; yy,xx=np.nonzero(M[...,3]); d=np.hypot(xx-sh[0],yy-sh[1]); j=d.argmax(); layers[(p,side)]=(Image.fromarray(M),(float(xx[j]),float(yy[j])),float(d[j]))
        _ARM[k_]=(bi,layers)
    return _ARM[k_]
def shoulder(kind,x,fy,k,flip,i):
    sx,sy=SHO[kind][i]; k=k*NORM.get(kind,1.0)
    return (x+((70-sx) if flip else (sx-70))*k, fy+(sy-188)*k)
def draw_arm(im,kind,x,fy,k,flip,side,target,pose=None,lo=.55,hi=1.1,**kw):
    """Desenha o braço (lado do sprite 0=esq,1=dir) do próprio sprite, girado/encurtado para a mão alcançar 'target' (coordenadas do canvas)."""
    bi,layers=armless(kind,**kw); k=k*NORM.get(kind,1.0)
    cand=[(p,sd) for (p,sd) in layers if sd==side]
    # pose-base: a que exige menor rotação
    S0=SHO[kind][side]
    Sc=shoulder(kind,x,fy,k,flip,side); want=math.atan2(target[1]-Sc[1],target[0]-Sc[0]); best=None
    for c in cand:
        L,tip,ln=layers[c]; tx=140-tip[0] if flip else tip[0]; sx_=140-S0[0] if flip else S0[0]
        a0=math.atan2(tip[1]-S0[1],(tx-sx_)); da=abs((want-a0+math.pi)%(2*math.pi)-math.pi)
        if best is None or da<best[0]: best=(da,c,a0)
    _,c,a0=best; L,tip,ln=layers[c]
    if flip: L=L.transpose(Image.FLIP_LEFT_RIGHT); sx_=140-S0[0]
    else: sx_=S0[0]
    Ls=L.resize((int(L.width*k),int(L.height*k)),NE); S=(sx_*k,S0[1]*k); length=ln*k
    dist=math.hypot(target[0]-Sc[0],target[1]-Sc[1]); sc=cl(dist/length,lo,hi); da=want-a0
    # mapeamento inverso: saída -> entrada  (rotação -a0, escala em x do eixo do braço, rotação +want)
    ca,sa=math.cos(want),math.sin(want); c0,s0=math.cos(a0),math.sin(a0)
    # M = R(want)·D(sc)·R(-a0) ; inverso = R(a0)·D(1/sc)·R(-want)
    Mi=np.array([[c0,-s0],[s0,c0]])@np.diag([1/sc,1])@np.array([[ca,sa],[-sa,ca]])
    W_,H_=im.size; a,b,d_,e=Mi[0,0],Mi[0,1],Mi[1,0],Mi[1,1]
    # saída em coords do canvas: p_out = Sc + M (p_in - S)   => p_in = S + Mi (p_out - Sc)
    cx_=S[0]-(a*Sc[0]+b*Sc[1]); cy_=S[1]-(d_*Sc[0]+e*Sc[1])
    out=Ls.transform((W_,H_),Image.AFFINE,(a,b,cx_,d_,e,cy_),resample=NE)
    # ancora no pivô do pé: Ls está no espaço do sprite*k com origem no canto; precisa deslocar para a posição de (x,fy)
    tipa=(Sc[0]+math.cos(want)*length*sc,Sc[1]+math.sin(want)*length*sc)
    return out,tipa

def ch(im,kind,x,fy,k=1.4,flip=False,tg=None,lo=.55,hi=1.1,rest=True,gy=None,between=None,**kw):
    """personagem sem braços + braços do sprite apontando para tg={0:(x,y),1:(x,y)}; devolve pontas das mãos"""
    bi,_=armless(kind,**kw)
    if gy is not None: shadow(im,x,gy,int(56*k*NORM.get(kind,1)),105)
    put(im,bi,x,fy,k,flip=flip,sh=gy is None); tg=tg or {}; tips={}
    if between: between(im)
    for side in (0,1):
        t=tg.get(side)
        if t is None and rest:
            S=shoulder(kind,x,fy,k,flip,side); t=(S[0]+(-6 if side==0 else 6)*(-1 if flip else 1)*k/1.4,S[1]+64*k/1.4)
        if t is None: continue
        L,tip=draw_arm(im,kind,x,fy,k,flip,side,t,lo=lo,hi=hi,**kw); im.alpha_composite(L); tips[side]=tip
    return tips
def step_of(x,stride=11): return [-1,0,1,0][int(abs(x)//stride)%4]
