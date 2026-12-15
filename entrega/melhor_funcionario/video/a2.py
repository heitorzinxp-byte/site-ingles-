"""Assets v2: base do salão limpa, menino com variantes, Golden sentado, mãos/adereços."""
from r1 import *
from r1b import vw,stat,flash,note
from r1c import guitar,pizza_slice,cupf
import random
# ------------------------------------------------ salão: remove texto duplicado de CELEBRATE / EXIT (erro 02)
@functools.lru_cache(maxsize=1)
def sal():
    im=cam1_base().copy(); d=ImageDraw.Draw(im)
    wall=im.getpixel((120,100)); d.rectangle([128,90,246,110],fill=(30,24,42)); d.rectangle([128,90,246,110],outline=(90,70,110))
    for i,c in enumerate(((240,90,120),(250,210,60),(80,190,250),(90,220,120),(240,90,120),(250,210,60))): d.rectangle([132+i*18,93,144+i*18,97],fill=c)
    pxtext(im,"CELEBRATE!",187,103,1,(250,240,200))
    ex=im.getpixel((170,135)); d.rectangle([178,112,216,128],fill=ex); pxtext(im,"EXIT",197,120,1,(90,255,120))
    return im
# ------------------------------------------------ menino com variantes (erros 03, 45)
CAPS={'g':((20,90,40),(40,150,70),(90,210,110))}
VAR={0:{},
 1:dict(cap=((110,20,20),(200,40,40),(240,100,90)),sh=((20,90,90),(40,150,150),(90,200,190)),pn=((60,60,70),(100,100,115),(140,140,160)),hair=((40,30,20),(30,20,12))),
 2:dict(cap=((20,40,110),(40,90,200),(100,150,240)),sh=((120,20,40),(200,40,70),(240,110,130)),pn=((90,70,30),(140,110,50),(190,160,90)),hair=((20,20,20),(14,14,14))),
 3:dict(cap=((120,90,10),(230,190,30),(255,235,110)),sh=((100,30,120),(160,70,190),(210,140,230)),pn=((30,70,40),(50,120,70),(90,170,110)),hair=((140,80,30),(110,60,20))),
 4:dict(cap=((80,30,10),(150,80,30),(210,140,80)),sh=((30,100,40),(60,170,80),(130,220,140)),pn=((20,30,70),(40,60,130),(90,110,190)),hair=((200,170,60),(170,140,40)))}
def kidv(v=0,**kw):
    sp=kid(**kw)
    if v==0: return sp
    a=np.array(sp); o=a.copy(); P=VAR[v]
    pairs=list(zip(CAPG,P['cap']))+list(zip(SH,P['sh']))+list(zip(PN,P['pn']))+[((90,50,20),P['hair'][0]),((70,40,18),P['hair'][1])]
    for s_,t_ in pairs:
        m=(a[...,0]==s_[0])&(a[...,1]==s_[1])&(a[...,2]==s_[2])&(a[...,3]>0); o[m,:3]=t_
    return Image.fromarray(o)
def kidd(im,x,fy,s=1.0,v=0,flip=False,**kw):
    sp=kidv(v,**kw)
    if flip: sp=sp.transpose(Image.FLIP_LEFT_RIGHT)
    sp=sc(sp,s); im.alpha_composite(sp,(int(x-sp.width/2),int(fy-sp.height)))
# ------------------------------------------------ Golden sentado (erro 05)
@functools.lru_cache(maxsize=40)
def gold_sit(arm=0,jaw=0,tilt=0,blink=False):
    sp=gold(arm=arm,jaw=jaw,tilt=tilt,blink=blink); a=np.array(sp)
    L=Image.new('RGBA',(140,200),(0,0,0,0)); L.alpha_composite(sp.crop((0,0,140,134)),(0,22))
    d=ImageDraw.Draw(L); ref=a[150:180,50:74]; m=ref[...,3]>0
    leg=tuple(int(v) for v in np.median(ref[m][:,:3],axis=0)) if m.any() else (190,160,60)
    dk=tuple(max(0,c-70) for c in leg)
    for cx in (50,90): d.rounded_rectangle([cx-17,142,cx+17,166],9,fill=leg,outline=dk)           # coxas à frente
    sh=sp.crop((26,152,114,188)); L.alpha_composite(sh,(26,162))                                   # canelas + pés
    return L
def tip(sp,side=1):
    """ponta (x,y) do ponto mais à direita (side=1) ou esquerda (-1) do sprite"""
    a=np.array(sp)[...,3]>0; ys,xs=np.where(a)
    x=xs.max() if side>0 else xs.min(); sel=ys[np.abs(xs-x)<=2]; return int(x),int(sel.mean())
def gdraw(im,x,fy,s,sit=True,**kw):
    """desenha Golden (sentado ou em pé) e devolve a ponta da mão direita em coordenadas de tela"""
    sp=gold_sit(**kw) if sit else gold(**kw); s2=s*1.12; big=sc(sp,s2); ox=int(x-big.width/2); oy=int(fy-big.height*(188/200))
    im.alpha_composite(big,(ox,oy)); tx,ty=tip(sp,1); return ox+tx*s2,oy+ty*s2
# ------------------------------------------------ adereços
def acute(im,cx,y,col):
    d=ImageDraw.Draw(im); d.polygon([(cx+3,y),(cx+9,y),(cx+3,y+7),(cx-2,y+7)],fill=col)
def hand_paste(im,sp,ox,oy,s,boxes,flip=False):
    """repõe as mãos do sprite por cima de um adereço (para parecer que segura)"""
    for (x0,y0,x1,y1) in boxes:
        if flip: x0,x1=140-x1,140-x0
        c=sp.crop((x0,y0,x1,y1)); c=sc(c,s); im.alpha_composite(c,(int(ox+x0*s),int(oy+y0*s)))
def pos(who,x,fy,s,flip=False,**kw):
    """(ox,oy,sprite escalado) para o sprite colocado em (x,fy)"""
    if who=='foxy':
        kw={k:v for k,v in kw.items() if k in ('lean','crouch','jaw','step','hook','eye','tilt','run')}; sp=spr('foxy',**kw)
    elif who=='freddy': kw.setdefault('mic',False); sp=spr('freddy',**kw)
    else: sp=spr(who,**kw)
    if flip: sp=sp.transpose(Image.FLIP_LEFT_RIGHT)
    b=sc(sp,s); return int(x-b.width/2),int(fy-b.height*(188/200)),sp
def Hp(who,ox,oy,s,pt,flip=False):
    """ponto do sprite (px,py) -> tela"""
    px,py=pt
    if flip: px=140-px
    return ox+px*s,oy+py*s
# mãos (coord. sprite 140x200, medidas nas planilhas)
HANDS={('freddy',0):((34,127),(106,127)),('freddy',1):((17,68),(123,68)),('freddy',2):((70,95),(127,92)),
 ('bonnie',0):((26,127),(100,127)),('bonnie',1):((50,92),(95,92)),('bonnie',2):((25,62),(115,62)),
 ('chica',0):((40,127),(103,127)),('chica',1):((52,92),(96,92)),('chica',2):((36,62),(104,62))}
def hit(im,x,fy,s,who,arm,side,**kw):
    pass
# ------------------------------------------------ objetos
def guitar2(im,x,y,ang=0,k=1.0,wob=0):
    guitar(im,x,y,ang+wob,k)
def clip_prop(im,x,y,k=1.0,sheet=True):
    """prancheta igual à do close: madeira, papel claro, presilha"""
    d=ImageDraw.Draw(im); w=int(22*k); h=int(30*k)
    d.rounded_rectangle([x-w//2-1,y-h//2-1,x+w//2+1,y+h//2+1],2,fill=(110,70,36),outline=(50,30,14)); d.rectangle([x-w//2+2,y-h//2+5,x+w//2-2,y+h//2-2],fill=(244,240,226))
    d.rectangle([x-5*k,y-h//2,x+5*k,y-h//2+4],fill=(180,180,190),outline=(80,80,90))
    for i in range(4): d.line([x-w//2+4,y-h//2+10+i*5*k,x+w//2-4,y-h//2+10+i*5*k],fill=(60,80,160))
def pen(im,x,y,ang=-35,k=1.0):
    L=Image.new('RGBA',(50,10),(0,0,0,0)); d=ImageDraw.Draw(L); d.rectangle([2,3,40,7],fill=(210,40,40),outline=(110,10,10)); d.polygon([(40,3),(48,5),(40,7)],fill=(240,240,240))
    L=L.rotate(ang,expand=True,resample=Image.NEAREST); L=sc(L,k); im.alpha_composite(L,(int(x-L.width/2),int(y-L.height/2)))
def plate(im,x,y,k=1.0,pizza=1.0,bites=0):
    d=ImageDraw.Draw(im); d.ellipse([x-14*k,y-4*k,x+14*k,y+5*k],fill=(236,236,244),outline=(130,130,150)); d.ellipse([x-9*k,y-2*k,x+9*k,y+3*k],fill=(210,210,222))
    if pizza>0:
        pizza_slice(im,x,y-6*k,k*.85*pizza)
        for i in range(bites): d.ellipse([x+(i*5-6)*k,y-14*k,x+(i*5-1)*k,y-8*k],fill=(210,210,222))
def cup2(im,x,y,k=1.0,tilt=0):
    d=ImageDraw.Draw(im); d.polygon([(x-5*k,y-12*k),(x+5*k,y-12*k),(x+3.5*k,y+2*k),(x-3.5*k,y+2*k)],fill=(220,60,50),outline=(110,20,20)); d.line([x-5*k,y-12*k,x+5*k,y-12*k],fill=(255,255,255))
def hudmeter(out,n,blink=0,t=0):
    d=ImageDraw.Draw(out); cols=[(60,200,90),(140,210,60),(240,220,50),(250,150,40),(230,40,40)]
    cx,cy=540,226; d.rounded_rectangle([cx-250,cy-58,cx+250,cy+58],18,fill=(12,8,20,230),outline=(214,176,84),width=4)
    pf=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26); d.text((cx,cy-38),"MEDIDOR DE SUSTO",font=pf,fill=(230,220,200),anchor='mm')
    for i in range(5):
        on=i<n
        if on and blink and int(t*8)%2: on=False
        d.rounded_rectangle([cx-228+i*92,cy-18,cx-150+i*92,cy+38],8,fill=cols[i] if on else (46,40,58),outline=(10,6,14),width=3)
def sodadrop(im,x,y,k=1.0):
    d=ImageDraw.Draw(im); d.ellipse([x-2*k,y-3*k,x+2*k,y+3*k],fill=(170,70,20))
def guitar(im,x,y,ang=0,k=1.0):
    g=Image.new('RGBA',(96,50),(0,0,0,0)); d=ImageDraw.Draw(g)
    d.rectangle([8,22,56,26],fill=(120,74,36),outline=(60,34,14)); d.rectangle([0,19,10,29],fill=(50,26,12),outline=(20,10,6))
    for i in range(3): d.point((3,21+i*3),fill=(220,200,120))
    d.ellipse([50,13,74,39],fill=(200,30,30),outline=(90,10,10)); d.ellipse([62,5,92,45],fill=(210,36,34),outline=(90,10,10))
    d.ellipse([68,17,82,33],fill=(30,6,6),outline=(120,20,20)); d.line([60,25,90,25],fill=(235,225,190)); d.rectangle([82,21,86,29],fill=(60,30,14))
    d.arc([66,9,86,25],200,300,fill=(255,150,140))
    g=g.rotate(ang,expand=True,resample=Image.NEAREST); g=sc(g,k*.62); im.alpha_composite(g,(int(x-g.width/2),int(y-g.height/2)))
