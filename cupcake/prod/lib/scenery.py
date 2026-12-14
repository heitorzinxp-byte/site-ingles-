"""Cenários FNAF 1 em pixel art (grade 270x480). Cada função devolve (fundo_RGBA, dict de âncoras). FL = chão onde os pés ficam."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
W,H=270,480; FL=300
def hx(c):
    c=c.lstrip("#"); c=c if len(c)==6 else "".join(ch*2 for ch in c)
    return tuple(int(c[i:i+2],16) for i in (0,2,4))
def box(d,x0,y0,x1,y1,c,line=None):
    """retângulo em 3 tons: c=(sombra,base,luz) com luz no topo/esquerda, sombra embaixo/direita"""
    d.rectangle([x0,y0,x1,y1],fill=c[1]); d.line([x0,y0,x1,y0],fill=c[2]); d.line([x0,y0,x0,y1],fill=c[2]); d.line([x0,y1,x1,y1],fill=c[0]); d.line([x1,y0,x1,y1],fill=c[0])
    if line: d.rectangle([x0,y0,x1,y1],outline=line)
def dith(im,box_,c,amt=.5,seed=1):
    r=random.Random(seed); d=ImageDraw.Draw(im)
    for y in range(box_[1],box_[3]):
        for x in range(box_[0],box_[2]):
            if (x+y)%2==0 and r.random()<amt: d.point((x,y),fill=c)
def bricks(d,y0,y1,c,seed=3,w=18,h=9):
    r=random.Random(seed); d.rectangle([0,y0,W,y1],fill=c[0])
    for row,y in enumerate(range(y0,y1,h)):
        off=(w//2 if row%2 else 0)
        for x in range(-w,W+w,w):
            t=r.choice((c[1],c[1],c[2],c[1])); d.rectangle([x+off+1,y+1,x+off+w-1,y+h-1],fill=t)
            if r.random()<.18: d.rectangle([x+off+3,y+3,x+off+7,y+4],fill=c[0])
def checker(im,y0,sz,c1,c2,vp=(135,None),k=1.0):
    """piso xadrez em perspectiva real (ponto de fuga em vp): ladrilhos grandes perto, pequenos longe, com névoa no fundo"""
    yh=y0-120; yy,xx=np.mgrid[y0:H,0:W].astype(float); z=1800.0/(yy-yh); T=sz/26.0
    wx=(xx-vp[0])*z/500.0/T*1.0; ck=((np.floor(wx).astype(int)+np.floor(z/T).astype(int))%2==0)
    a=np.where(ck[...,None],np.array(c1,float),np.array(c2,float)); f=np.clip((yy-y0)/(H-y0),0,1)[...,None]; a=a*(.62+.5*f)
    haze=np.clip(1-(yy-y0)/90,0,1)[...,None]*.5; a=a*(1-haze)+np.array((14,10,22),float)*haze
    base=np.array(im); base[y0:H,:,:3]=np.clip(a,0,255).astype(np.uint8); base[y0:H,:,3]=255; im.paste(Image.fromarray(base))
def grad(im,y0,y1,ca,cb):
    d=ImageDraw.Draw(im)
    for y in range(y0,y1): t=(y-y0)/max(1,y1-y0); d.line([0,y,W,y],fill=tuple(int(ca[i]+(cb[i]-ca[i])*t) for i in range(3)))
def lamp(im,x,y,rad,col,a=60):
    L=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
    for i in range(6,0,-1): rr=rad*i//6; d.ellipse([x-rr,y-rr,x+rr,y+rr],fill=col+(a//4+ (6-i)*a//12,))
    im.alpha_composite(L)
def vign(im,k=110):
    L=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
    for i in range(22): d.rectangle([i,i,W-1-i,H-1-i],outline=(0,0,0,max(0,k-i*5)))
    im.alpha_composite(L)
def pennants(d,y,col):
    for x in range(-10,W+10,14):
        yy=y+int(6*math.sin(x/38*3.14)); d.polygon([(x,yy),(x+12,yy),(x+6,yy+10)],fill=col[(x//14)%len(col)]); d.line([x,yy,x+12,yy],fill=(20,14,18))
def tabledraw(d,x,y,w,cloth=("#7a1a28","#b02a3c","#d8505e"),h=34):
    c=[hx(i) for i in cloth]; box(d,x,y,x+w,y+7,c)
    d.polygon([(x,y+7),(x+w,y+7),(x+w-4,y+h),(x+4,y+h)],fill=c[1]); d.line([x+w//3,y+7,x+w//3-1,y+h],fill=c[0]); d.line([x+2*w//3,y+7,x+2*w//3+1,y+h],fill=c[0]); d.line([x+4,y+h,x+w-4,y+h],fill=c[0])
def chair(d,x,y):
    c=[hx("#3a2410"),hx("#6a4420"),hx("#8e6030")]; box(d,x,y,x+16,y+5,c); d.rectangle([x+1,y+5,x+3,y+22],fill=c[0]); d.rectangle([x+13,y+5,x+15,y+22],fill=c[0]); box(d,x+1,y-20,x+15,y-3,c)
def cupcake(d,x,y,s=1):
    """cupcake do FNAF: forminha, massa, cobertura rosa e vela"""
    d.polygon([(x-6,y),(x+6,y),(x+4,y-7),(x-4,y-7)],fill=hx("#a8642a")); d.line([x-2,y,x-2,y-7],fill=hx("#7a4418")); d.line([x+2,y,x+2,y-7],fill=hx("#7a4418"))
    d.ellipse([x-7,y-14,x+7,y-6],fill=hx("#e8408a"),outline=hx("#a01a5a")); d.ellipse([x-4,y-19,x+4,y-11],fill=hx("#f070a8"),outline=hx("#a01a5a"))
    d.point([(x-2,y-13),(x+2,y-11),(x-4,y-9)],fill=hx("#fff")); d.line([x,y-24,x,y-18],fill=hx("#f0e0a0")); d.point((x,y-25),fill=hx("#ffb030"))
def hood(d,x,y,fold=0):
    """capuz escuro de tecido: cúpula suave sobre a mesa (mesmo objeto da mesa, do ladrão e do Bonnie)"""
    c=[hx("#0e0e12"),hx("#1c1c22"),hx("#2c2c34")]
    d.ellipse([x-15,y-10,x+15,y+3],fill=c[0]); d.pieslice([x-13,y-20,x+13,y+6],180,360,fill=c[1]); d.rectangle([x-13,y-7,x+12,y-2],fill=c[1])
    d.arc([x-9,y-18,x+5,y-6],200,300,fill=c[2],width=2); d.line([x-6,y-3,x+8,y-3],fill=c[0]); d.ellipse([x-6,y-9,x+6,y-2],fill=hx("#08080b"))
def arcade(d,x,y,clock="16:20",screen=0,t=0):
    """gabinete de arcade (x,y = canto sup. esq.; 52x108); relógio digital integrado no topo"""
    c=[hx("#1a1230"),hx("#3a2670"),hx("#5e46a8")]; box(d,x,y,x+52,y+108,c); d.polygon([(x,y),(x+52,y),(x+46,y-8),(x+6,y-8)],fill=c[2])
    box(d,x+6,y+4,x+46,y+14,[hx("#050505"),hx("#0c0c10"),hx("#202028")]); 
    d.rectangle([x+8,y+5,x+44,y+13],fill=hx("#100404")); 
    return (x,y)
