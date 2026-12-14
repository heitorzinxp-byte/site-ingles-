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
def spr(kind,**kw):
    stain=kw.pop('stain',False); key=(kind,stain,tuple(sorted(kw.items())))
    if key not in _C:
        f={'foxy':CL.foxy,'freddy':CL.freddy,'wchica':C5.w_chica,'tchica':lambda **k:C5.toy('chica',**k),'tbonnie':lambda **k:C5.toy('bonnie',**k),'tfreddy':lambda **k:C5.toy('freddy',**k),'mangle':C5.mangle,'bb':C5.bb}[kind]
        im=f(**kw).copy()
        if stain:
            px=im.load()
            for x,y in ((71,50),(72,50),(71,51)): px[x,y]=(255,110,160,255)
        _C[key]=im
    return _C[key]
def put(im,s,x,fy,k=1.5,rot=0,flip=False,sx=1,sy=1,alpha=255,dark=None):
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
