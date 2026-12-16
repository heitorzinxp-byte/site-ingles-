"""Golden Freddy V2 — redesenhado a partir da referência 3D: pelagem amarelo-oliva manchada, órbitas pretas com brilho,
sobrancelhas pesadas, orelhas com miolo escuro, sardas no focinho, cartola e gravata cinza-escuras. Mesmo esqueleto/escala do Freddy."""
import sys,random,functools
sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/cup/cupcake/prod/lib')
import chars_fnaf1 as F
from PIL import Image,ImageDraw
import numpy as np
FBG=("#5a4808","#a68a12","#d2b73a"); FTG=("#8a7210","#c6a826","#e6cd62")
HAT=("#1c1a22","#38343f","#625c72")
def _poses(arm):
    cx=70
    return {
        0:None,
        1:((cx-31,142),(cx+54,96)),         # aponta/oferece com o braço direito
        2:((cx+2,98),(cx+31,142)),          # mão no peito
        3:((cx-31,142),(cx+64,88)),         # aponta longe
        4:((cx-31,142),(cx+48,62)),         # acena
        5:((cx-31,142),(cx+40,140))}.get(arm)
@functools.lru_cache(maxsize=64)
def golden(arm=0,tilt=0,blink=False):
    oFB,oFT,oBLK=F.FB,F.FT,F.BLK; oH=F.HANDS
    F.FB,F.FT,F.BLK=FBG,FTG,HAT
    h=_poses(arm); F.HANDS=h
    try: sp=F.freddy(arm=0,mic=False,tilt=tilt,eyes="on")
    finally: F.FB,F.FT,F.BLK,F.HANDS=oFB,oFT,oBLK,oH
    sp=sp.copy(); d=ImageDraw.Draw(sp); hx,hy=70+tilt,50
    # nariz preto de verdade e focinho
    d.ellipse([hx-5,hy-4,hx+5,hy+2],fill=(8,6,6,255))
    # órbitas pretas grandes com brilho pequeno (referência); pálpebra se piscar
    for s in (-1,1):
        ex=hx+s*10
        d.ellipse([ex-6,hy-16,ex+6,hy-5],fill=(6,5,5,255))
        if blink: d.rectangle([ex-6,hy-11,ex+6,hy-8],fill=(60,46,6,255)); d.line([ex-6,hy-9,ex+6,hy-9],fill=(6,5,5,255),width=1)
        else: d.rectangle([ex+1,hy-12,ex+3,hy-10],fill=(250,250,245,255)); d.point((ex-3,hy-7),fill=(200,200,195,255))
        # sobrancelha pesada: mais baixa no meio (cara fechada)
        d.polygon([(ex+s*8,hy-21),(ex-s*7,hy-15),(ex-s*7,hy-12),(ex+s*8,hy-18)],fill=(20,15,2,255))
    # sardas e pintinhas do focinho
    for q in ((-13,3),(-11,6),(-9,4),(11,3),(13,6),(9,4)): d.point((hx+q[0],hy+q[1]),fill=(70,54,6,255))
    # miolo escuro das orelhas
    for s in (-1,1):
        d.ellipse([hx+s*22-5,hy-19,hx+s*22+5,hy-9],fill=(52,40,6,255)); d.ellipse([hx+s*22-3,hy-17,hx+s*22+3,hy-11],fill=(34,26,4,255))
    # gravata cinza-escura com brilho
    a=np.array(sp)
    # manchas esverdeadas e ferrugem na pelagem (como no modelo)
    r=random.Random(7); fur=(a[...,3]>0)&(abs(a[...,0].astype(int)-0xa6)<28)&(abs(a[...,1].astype(int)-0x8a)<28)&(a[...,2]<70)
    ys,xs=np.where(fur)
    for i in range(len(ys)):
        u=r.random()
        if u<.07: a[ys[i],xs[i],:3]=(98,102,18)
        elif u<.10: a[ys[i],xs[i],:3]=(176,104,22)
        elif u<.14: a[ys[i],xs[i],:3]=(128,104,14)
    return Image.fromarray(a)
if __name__=='__main__':
    S=Image.new('RGBA',(6*210,300),(40,30,50,255))
    for i in range(6): S.alpha_composite(golden(arm=i).resize((210,300),Image.NEAREST),(210*i,0))
    S.convert('RGB').save('/tmp/claude-0/s/519464560504/scratchpad/fn7/golden_new.png')
