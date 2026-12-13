"""Utilitários de animação do projeto Cupcake: easing, keyframes, sprites com cache, ladrão encapuzado."""
import sys, os, math, functools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import numpy as np
import chars_fnaf1 as F, chars_classic as C
from scenery import *
def cl(x,a=0.,b=1.): return max(a,min(b,x))
def ease(x): x=cl(x); return x*x*(3-2*x)
def eo(x): x=cl(x); return 1-(1-x)**3
def ei(x): x=cl(x); return x**3
def lerp(a,b,t): return a+(b-a)*t
def kf(t,K,e=ease):
    """keyframes [(t,v),...]; v número ou tupla"""
    if t<=K[0][0]: return K[0][1]
    for (t0,v0),(t1,v1) in zip(K,K[1:]):
        if t<=t1:
            u=e((t-t0)/(t1-t0)) if t1>t0 else 1
            return tuple(lerp(a,b,u) for a,b in zip(v0,v1)) if isinstance(v0,tuple) else lerp(v0,v1,u)
    return K[-1][1]
def hold(t,K): # degrau
    v=K[0][1]
    for tt,vv in K:
        if t>=tt: v=vv
    return v
R=lambda *v: tuple(int(round(x)) for x in v)
@functools.lru_cache(maxsize=4000)
def _sp(who,kw):
    k=dict(kw); hands=k.pop('hands',None)
    if who=='freddy': F.HANDS=hands; im=F.freddy(**k); F.HANDS=None
    elif who=='foxy': F.HANDS=hands; im=F.foxy(**k); F.HANDS=None
    elif who in('bonnie','chica'): C.HANDS=hands; im=C.classic(who,prop=False,**k); C.HANDS=None
    elif who=='thief': im=_thief(**k)
    return im
def spr(who,**k):
    if 'hands' in k and k['hands'] is not None: k['hands']=tuple(R(*h) for h in k['hands'])
    return _sp(who,tuple(sorted(k.items())))
def _thief(step=0,lean=0,crouch=0,tilt=0,hands=None):
    """ladrão: silhueta do Bonnie, tudo cinza-escuro, capuz cobrindo cabeça e orelhas, rosto nas sombras"""
    C.HANDS=hands; b=C.classic("bonnie",prop=False,step=step,lean=lean,crouch=crouch,tilt=tilt,eyes="off"); C.HANDS=None
    big=Image.new("RGBA",(140,200)); big.alpha_composite(b)
    a=np.array(big).astype(float); lum=(a[...,0]*.3+a[...,1]*.5+a[...,2]*.2)/255
    g=(24+lum*34)[...,None]*np.array([1.0,1.0,1.12]); a[...,:3]=np.clip(g,0,255); big=Image.fromarray(a.astype(np.uint8),"RGBA")
    hxx=70+lean+tilt; hy=42+crouch
    hm=Image.new("L",(140,200),0); ImageDraw.Draw(hm).polygon([(hxx-30,hy+24),(hxx-31,hy-8),(hxx-22,hy-32),(hxx-4,hy-44),(hxx+14,hy-38),(hxx+27,hy-18),(hxx+31,hy+24)],fill=255)
    al=np.array(big.getchannel('A')); m=np.array(hm)>0; yy,xx=np.mgrid[0:200,0:140]; reg=(yy<hy+22)&(abs(xx-hxx)<46); al[reg&~m]=0; big.putalpha(Image.fromarray(al))
    d=ImageDraw.Draw(big); c=[hx("#0a0a0e"),hx("#17171d"),hx("#26262e")]
    d.rectangle([hxx-30,0,hxx+30,hy-30],fill=(0,0,0,0)) if False else None
    d.polygon([(hxx-30,hy+24),(hxx-31,hy-8),(hxx-22,hy-32),(hxx-4,hy-44),(hxx+14,hy-38),(hxx+27,hy-18),(hxx+31,hy+24)],fill=c[1]); d.polygon([(hxx-30,hy+24),(hxx-31,hy-8),(hxx-22,hy-32),(hxx-24,hy-4),(hxx-20,hy+24)],fill=c[0])
    d.polygon([(hxx-4,hy-44),(hxx+14,hy-38),(hxx+27,hy-18),(hxx+31,hy+24),(hxx+22,hy+24),(hxx+22,hy-14),(hxx+8,hy-34)],fill=c[2]) ; d.line([hxx-10,hy-38,hxx-2,hy-30],fill=c[2])
    d.ellipse([hxx-17,hy-14,hxx+17,hy+22],fill=(2,2,4,255)); d.line([hxx-26,hy+24,hxx+26,hy+24],fill=c[0],width=2)   # abertura do capuz: rosto escuro
    d.polygon([(hxx-31,hy+24),(hxx-24,hy+34),(hxx-6,hy+38),(hxx,hy+30),(hxx+6,hy+38),(hxx+24,hy+34),(hxx+31,hy+24)],fill=c[1])  # gola sobre os ombros
    return big
def put(im,sp,x,fy,flip=False,alpha=255):
    """cola sprite 140x200 com os pés (y≈188 no sprite) em fy e centro em x"""
    if flip: sp=sp.transpose(Image.FLIP_LEFT_RIGHT)
    if alpha<255: sp=sp.copy(); sp.putalpha(sp.getchannel('A').point(lambda v:v*alpha//255))
    im.alpha_composite(sp,(int(x-70),int(fy-188)))
