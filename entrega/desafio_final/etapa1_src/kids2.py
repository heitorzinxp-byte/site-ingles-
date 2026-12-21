"""Criancas sentadas no estilo do Menino do Bone Verde (assets.kid): cabeca grande, bone, bochechas, tronco e bracos."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/fn7')
import assets, numpy as np
from PIL import Image, ImageDraw
CAPS=[((20,90,40),(40,150,70),(90,210,110)),((150,30,40),(214,60,70),(250,130,130)),((170,130,10),(240,196,40),(255,236,130)),((30,70,150),(60,120,210),(140,180,250))]
SHIRTS=[((170,70,20),(230,120,40),(255,170,80)),((90,40,130),(150,80,200),(200,150,240)),((30,110,100),(50,170,150),(130,230,210)),((140,40,70),(210,80,120),(250,150,180)),((60,90,40),(110,160,70),(170,220,120))]
def _swap(sp,src,dst):
    a=np.array(sp); 
    for s,d in zip(src,dst):
        m=(a[...,0]==s[0])&(a[...,1]==s[1])&(a[...,2]==s[2])&(a[...,3]>0); a[m,:3]=d
    return Image.fromarray(a)
_C={}
def sprite(v,mood='smile',blink=False,arms='down'):
    """v: (cap_idx, shirt_idx, party_hat_bool). retorna 56x84"""
    key=(v,mood,blink,arms)
    if key in _C: return _C[key]
    ci,si,hat=v
    mouth,eyes={'smile':(1,0),'happy':(1,3),'scare':(2,1),'shout':(3,1)}.get(mood,(1,0))
    if blink and mood in('smile',): eyes=2
    ar=0 if arms=='down' else 1
    sp=assets.kid(mouth=mouth,cap=not hat,eyes=eyes,arms=ar)
    sp=_swap(sp,assets.SH,SHIRTS[si%len(SHIRTS)])
    if not hat: sp=_swap(sp,assets.CAPG,CAPS[ci%len(CAPS)])
    else:
        d=ImageDraw.Draw(sp); c=CAPS[ci%len(CAPS)]
        d.polygon([(28,-1),(40,16),(16,16)],fill=c[1],outline=c[0]); d.line([22,10,34,10],fill=c[2]); d.ellipse([25,-4,31,2],fill=(250,230,120),outline=c[0])
    _C[key]=sp; return sp
