import warp
import r1 as _r1
_g0=_r1.gold
def _gold_clean(**kw):
    from mouth import open_mouth
    _jl=kw.pop('jaw',0); _ex=kw.pop('expr',None); sp=_g0(jaw=0,**kw)
    import expr as _e; sp=_e.apply(sp,'gold',_ex)
    if False:
        A=np.array(sp)
        for y in range(112,138):
            row=A[y,:,3]>0; run=False; gap=0
            for x in range(70,125):
                if row[x]: 
                    if gap>0 and run: A[y,x:,3]=0; break
                    run=True; gap=0
                elif run: gap+=1
        sp=Image.fromarray(A)
    _dx=int(kw.get('tilt',0) or 0)
    if _dx and (isinstance(_jl,tuple) or _jl):
        from PIL import Image as _I
        tmp=_I.new('RGBA',sp.size,(0,0,0,0)); tmp.alpha_composite(sp,(-_dx,0)); r=open_mouth(tmp,'gold',_jl)
        out=_I.new('RGBA',sp.size,(0,0,0,0)); out.alpha_composite(r,(_dx,0)); return out
    return open_mouth(sp,'gold',_jl)
_r1.gold=_gold_clean; gold=_gold_clean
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
    _tclip=kw.pop('tclip',True)
    _j=warp.JAWF('M')
    if _j is not None: kw['mouth']=min(4,_j+1)
    sp=kidv(v,**kw)
    import expr as _e; sp=_e.apply(sp,'kid',warp.EXPR_AT('M',warp.CUR.get('t',0)))
    if flip: sp=sp.transpose(Image.FLIP_LEFT_RIGHT)
    sp=sc(sp,s); warp.reg('kid',x,fy-sp.height*.8); oy=int(fy-sp.height)
    if _tclip and 70<=x<=205 and fy>=270:                                   # menino ATRÁS da mesa: da cintura para baixo fica escondido pelo tampo
        keep=max(1,254-oy)
        if keep<sp.height: sp=sp.crop((0,0,sp.width,keep))
    im.alpha_composite(sp,(int(x-sp.width/2),oy))
# ------------------------------------------------ Golden sentado (erro 05)
@functools.lru_cache(maxsize=600)
def gold_sit(arm=0,jaw=0,tilt=0,blink=False,expr=None):
    """Golden V2 sentado: tronco/cabeça/braços do sprite novo (descidos 22 px), dois joelhos redondos e grandes, canelas curtas, pés do próprio sprite"""
    sp=gold(arm=arm,jaw=jaw,tilt=tilt,blink=blink,expr=expr); off=22
    leg=(166,138,18,255); legd=(110,90,10,255); hi=(210,182,60,255); dk=(18,12,4,255)
    L=Image.new('RGBA',(140,200),(0,0,0,0)); d=ImageDraw.Draw(L)
    L.alpha_composite(sp.crop((0,0,140,150)),(0,off))
    d=ImageDraw.Draw(L)
    for cx in (58,82):
        d.rectangle([cx-7,180,cx+7,190],fill=legd,outline=dk)
        d.ellipse([cx-12,160,cx+12,184],fill=leg,outline=dk,width=2); d.ellipse([cx-7,164,cx-3,168],fill=hi)
    for cx,x0 in ((58,45),(82,70)):                                      # correcao 15: DOIS pes arredondados (copiados dos pes dele em pe), um sob cada joelho, ligados por 3 px de canela
        ft=sp.crop((x0,179,x0+25,193)).resize((22,13),Image.NEAREST); mk=Image.new('L',(22,13),0); ImageDraw.Draw(mk).rounded_rectangle([0,0,21,12],radius=5,fill=255)
        pad=Image.new('RGBA',(22,13),(0,0,0,0)); pad.paste(ft,(0,0),mk); L.alpha_composite(pad,(cx-11,187))
        ImageDraw.Draw(L).rounded_rectangle([cx-11,187,cx+10,199],radius=5,outline=dk)
    return L
def tip(sp,side=1):
    """ponta (x,y) do ponto mais à direita (side=1) ou esquerda (-1) do sprite"""
    a=np.array(sp)[...,3]>0; ys,xs=np.where(a)
    x=xs.max() if side>0 else xs.min(); sel=ys[np.abs(xs-x)<=2]; return int(x),int(sel.mean())
def gdraw(im,x,fy,s,sit=True,**kw):
    """desenha Golden (sentado ou em pé) e devolve a ponta da mão direita em coordenadas de tela"""
    _j=VISF('G',warp.CUR.get('t',0))
    if _j is not None: kw['jaw']=_j
    kw['expr']=warp.EXPR_AT('G',warp.CUR.get('t',0))
    _noR=kw.pop('noarmR',False)
    sp=gold_sit(**kw) if sit else gold(**kw); s2=s*(1.25 if sit else 1.0)
    if _noR: sp=sp.copy(); ImageDraw.Draw(sp).rectangle([97,98,139,143],fill=(0,0,0,0))     # tira o braço direito pendurado (sera refeito pelo codigo da cena)
    big=sc(sp,s2); ox=int(x-big.width/2); oy=int(fy-big.height*(188/200))
    warp.reg('golden',x,oy+big.height*.2); im.alpha_composite(big,(ox,oy)); tx,ty=tip(sp,1); return ox+tx*s2,oy+ty*s2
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
        kw={k:v for k,v in kw.items() if k in ('lean','crouch','jaw','step','hook','eye','tilt','run','handsf')}; sp=spr('foxy',**kw)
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
    L=Image.new('RGBA',(40,40),(0,0,0,0)); d=ImageDraw.Draw(L); c=20; kk=k
    d.polygon([(c-5*kk,c-12*kk),(c+5*kk,c-12*kk),(c+3.5*kk,c+2*kk),(c-3.5*kk,c+2*kk)],fill=(220,60,50),outline=(110,20,20)); d.line([c-5*kk,c-12*kk,c+5*kk,c-12*kk],fill=(255,255,255))
    if tilt: L=L.rotate(tilt,resample=Image.NEAREST,center=(c,c+2*kk))
    im.alpha_composite(L,(int(x-c),int(y-c)))
def hudmeter(out,n,blink=0,t=0):
    d=ImageDraw.Draw(out); cols=[(60,200,90),(140,210,60),(240,220,50),(250,150,40),(230,40,40)]
    cx,cy=540,226; bc=(255,60,60) if (blink and int(t*8)%2) else (214,176,84); d.rounded_rectangle([cx-250,cy-58,cx+250,cy+58],18,fill=(12,8,20,230),outline=bc,width=6 if blink else 4)
    pf=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26); d.text((cx,cy-38),"MEDIDOR DE SUSTO",font=pf,fill=(230,220,200),anchor='mm')
    for i in range(5):
        on=i<n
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

def pizza_bite(im,x,y,k=1.0):
    d=ImageDraw.Draw(im); pizza_slice(im,x,y,k); d.ellipse([x+2*k,y-9*k,x+11*k,y+1*k],fill=(0,0,0,0)); 
def pizza_bitten(im,x,y,k=1.0):
    L=Image.new('RGBA',(60,60),(0,0,0,0)); pizza_slice(L,30,28,k)
    a=np.array(L); yy,xx=np.mgrid[0:60,0:60]; m=((xx-(30+7*k))**2+(yy-(28-8*k))**2)<(6.5*k)**2; a[m]=(0,0,0,0)
    d=ImageDraw.Draw(Image.fromarray(a)); L=Image.fromarray(a); im.alpha_composite(L,(int(x-30),int(y-28)))
# 10 guitarra nas costas (pescoço acima do ombro)
def guitar_back(im,x,y,k=1.0):
    guitar(im,x,y,58,k)
# 35 criança de costas (cabeça = cabelo; sem rosto)
@functools.lru_cache(maxsize=16)
def kid_back(v=0):
    sp=kidv(v,mouth=0,cap=True,eyes=0,arms=0); a=np.array(sp); h=VAR[v].get('hair',((90,50,20),(70,40,18)))[0] if v else (90,50,20)
    sk=np.array(SK); m=(np.abs(a[...,:3].astype(int)-sk).sum(-1)<40)&(a[...,3]>0); m[44:]=False
    # rosto, olhos, boca, bochechas -> cabelo
    face=np.zeros(a.shape[:2],bool); face[8:42,10:46]=True
    cap=np.zeros(a.shape[:2],bool); cp=np.array(CAPG[1]); cap=(np.abs(a[...,:3].astype(int)-cp).sum(-1)<30)|(np.abs(a[...,:3].astype(int)-np.array(CAPG[0])).sum(-1)<30)
    capc=(VAR[v]['cap'][1] if v else CAPG[1]); capd=(VAR[v]['cap'][0] if v else CAPG[0])
    keep=(np.abs(a[...,:3].astype(int)-np.array(capc)).sum(-1)<30)|(np.abs(a[...,:3].astype(int)-np.array(capd)).sum(-1)<30)|(np.abs(a[...,:3].astype(int)-np.array(VAR[v]['cap'][2] if v else CAPG[2])).sum(-1)<30)
    sel=face&(a[...,3]>0)&~keep&~((a[...,0]>235)&(a[...,1]>235)&False); a2=a.copy(); a2[sel,:3]=h; a2[sel,3]=255
    # aba do boné para trás: remove a aba lateral (cores da aba)
    return Image.fromarray(a2)
def kidb(im,x,fy,s=1.0,v=0):
    sp=sc(kid_back(v),s); im.alpha_composite(sp,(int(x-sp.width/2),int(fy-sp.height)))

def gdraw_rot(im,x,fy,s,ang,jaw=0):
    """Golden em pe com o braco direito do PROPRIO desenho girado ang graus em torno do ombro (mesmo contorno, textura e juntas); devolve o centro da mao na tela"""
    import math as _m
    _j=VISF('G',warp.CUR.get('t',0))
    if _j is not None: jaw=_j
    sp=gold(arm=0,jaw=jaw).copy(); arm=Image.new('RGBA',sp.size,(0,0,0,0)); arm.paste(sp.crop((97,83,139,140)),(97,83))
    ImageDraw.Draw(sp).rectangle([97,98,139,143],fill=(0,0,0,0)); ImageDraw.Draw(sp).rectangle([100,83,139,97],fill=(0,0,0,0))
    P=(103,90); arm=arm.rotate(ang,center=P,resample=Image.NEAREST); sp.alpha_composite(arm)
    big=sc(sp,s); ox=int(x-big.width/2); oy=int(fy-big.height*(188/200))
    warp.reg('golden',x,oy+big.height*.2); im.alpha_composite(big,(ox,oy))
    a=_m.radians(ang); hx=P[0]+(108-P[0])*_m.cos(a)+(128-P[1])*_m.sin(a); hy=P[1]-(108-P[0])*_m.sin(a)+(128-P[1])*_m.cos(a)
    return ox+hx*s,oy+hy*s
