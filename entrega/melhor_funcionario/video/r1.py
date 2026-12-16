"""Parte 1 — O Melhor Funcionário da Pizzaria (V7.0), 52,5 s, sem falas (legendas no lugar)."""
import sys,os,math,json,subprocess,random
from assets import *
from pxfont import _mask
import warp
from warp import JAWF,new_of_old
FPS=30; TEND=52.5
cl=lambda v,a=0,b=1:max(a,min(b,v))
def K(t,k): return kf(t,k)
def HOLD(t,k): return hold(t,k)
FY=412; S0=.72
# ------------------------------------------------ props
def trophy(im,x,y,k=1.0,glow=0):
    d=ImageDraw.Draw(im)
    if glow: 
        g=Image.new('RGBA',(80,80),(0,0,0,0)); gd=ImageDraw.Draw(g)
        for r in range(36,0,-6): gd.ellipse([40-r,40-r,40+r,40+r],fill=(255,220,90,int(glow*22)))
        im.alpha_composite(g,(int(x-40),int(y-40)))
    d.polygon([(x-9*k,y-8*k),(x+9*k,y-8*k),(x,y+10*k)],fill=(255,205,60),outline=(150,100,10))     # fatia de pizza de ouro
    d.arc([x-9*k,y-12*k,x+9*k,y-4*k],180,360,fill=(255,240,150)); d.ellipse([x-2*k,y-4*k,x+k,y-k],fill=(200,60,40)); d.ellipse([x+2*k,y-k,x+5*k,y+2*k],fill=(200,60,40))
    d.line([x-6*k,y-7*k,x,y+7*k],fill=(255,248,190))
def meter(im,x,y,n,blink=0,t=0):
    d=ImageDraw.Draw(im); cols=[(60,200,90),(140,210,60),(240,220,50),(250,150,40),(230,40,40)]
    d.rounded_rectangle([x-30,y-9,x+30,y+9],3,fill=(14,10,20),outline=(200,200,210))
    for i in range(5):
        on=i<n
        if on and blink and int(t*8)%2: on=False
        d.rectangle([x-27+i*11,y-6,x-18+i*11,y+6],fill=cols[i] if on else (40,36,50))
def board(im,num,sx=0,flash=0):
    d=ImageDraw.Draw(im); x0,y0,x1,y1=14,92,126,158
    d.rectangle([x0-2,y0-2,x1+2,y1+2],fill=(60,36,18)); d.rectangle([x0,y0,x1,y1],fill=(20,60,40),outline=(120,160,130))
    pxtext(im,"DIAS SEM CLIENTE",(x0+x1)//2,y0+8,1,(235,235,215)); pxtext(im,"CHORAR",(x0+x1)//2,y0+18,1,(235,235,215))
    col=(255,80,70) if flash else (255,235,120)
    pxtext(im,str(num),(x0+x1)//2+sx,y0+42,6,col,out=(40,10,10))
def chair_high(im,x,fy,s=.72):
    d=ImageDraw.Draw(im); w=int(30*s*1.4)
    d.rounded_rectangle([x-w,fy-int(170*s),x+w,fy-int(60*s)],5,fill=(90,28,34),outline=(40,10,14),width=2)
    for k in (-1,0,1): d.line([x+k*w//2,fy-int(160*s),x+k*w//2,fy-int(70*s)],fill=(60,18,22))
def chair_front(im,x,fy,s=.72):
    d=ImageDraw.Draw(im); w=int(30*s*1.4)
    d.rounded_rectangle([x-w-4,fy-int(52*s)-2,x+w+4,fy-int(40*s)],4,fill=(120,38,44),outline=(40,10,14),width=2)
    for sx in (-1,1): d.rectangle([x+sx*(w-2)-2,fy-int(40*s),x+sx*(w-2)+2,fy-4],fill=(50,30,16))
def draw(im,who,x,fy,s=S0,flip=False,alpha=255,rot=0,sq=1.0,**kw):
    _sp=kw.pop('_sp',None); _nohat=(kw.get('hat',True) is False)
    _j=JAWF({'freddy':'F','bonnie':'B','chica':'C','foxy':'X'}.get(who,'?'))
    if _j is not None: kw['jaw']=_j
    if who=='foxy':
        a=kw.pop('arm',0); kw['hook']={0:1,1:1,2:2}.get(a,1) if False else 1
        kw={k_:v for k_,v in kw.items() if k_ in ('lean','crouch','jaw','step','hook','eye','tilt','run')}
        sp=spr('foxy',**kw)
    elif who=='golden': sp=gold(**kw)
    elif who=='freddy':
        badge_on=kw.pop('badge',True); kw.setdefault('mic',False); sp=spr('freddy',**kw)
    else: sp=spr(who,**kw)
    if _sp is not None: sp=_sp
    if _nohat and who=='freddy':                                   # o parâmetro hat do sprite é ignorado: apaga o chapéu do desenho (guia 22)
        sp=sp.copy(); ImageDraw.Draw(sp).rectangle([48,0,94,34],fill=(0,0,0,0))
    if flip: sp=sp.transpose(Image.FLIP_LEFT_RIGHT)
    sp=sc(sp,s)
    if who=='freddy' and badge_on:
        bl=Image.new('RGBA',sp.size,(0,0,0,0)); chest_badge(bl,70*s,106*s,s); sp=sp.copy(); sp.alpha_composite(bl)      # crachá colado no corpo (guia 07)
    if sq!=1.0: sp=sp.resize((int(sp.width/sq**.5),max(1,int(sp.height*sq))),Image.NEAREST)
    if rot: sp=sp.rotate(rot,expand=True,resample=Image.NEAREST,center=(sp.width//2,sp.height-2))
    if alpha<255: sp=sp.copy(); sp.putalpha(sp.getchannel('A').point(lambda v:v*alpha//255))
    warp.reg(who,x,fy-sp.height*(188/200)+sp.height*.2)
    im.alpha_composite(sp,(int(x-sp.width/2),int(fy-sp.height*(188/200))))
def bake_badge(sp):
    """crachá JERENTE colado no desenho do corpo (guia 07): mesmo tamanho (metade da barriga) em todas as cenas, gira e inclina junto"""
    sp=sp.copy(); tw=_mask("JERENTE",1).shape[1]; w=tw+4; h=9; cx,cy=70,106; d=ImageDraw.Draw(sp)
    d.rectangle([cx-w/2,cy-h/2,cx+w/2,cy+h/2],fill=(244,240,226),outline=(120,100,80)); d.rectangle([cx-w/2,cy-h/2,cx+w/2,cy-h/2+1],fill=(200,30,30))
    pxtext(sp,"JERENTE",int(cx),int(cy+1),1,(190,25,25)); return sp
def chest_badge(im,cx,cy,s):
    """crachá JERENTE pequeno e fixo no peito do Freddy (peça única, copiada para todas as poses)"""
    k=max(1,int(round(s*1.0))); tw=_mask("JERENTE",k).shape[1]; w=tw+4*k; h=9*k
    d=ImageDraw.Draw(im); d.rectangle([cx-w/2,cy-h/2,cx+w/2,cy+h/2],fill=(244,240,226),outline=(120,100,80),width=max(1,k//2+1)); d.rectangle([cx-w/2,cy-h/2,cx+w/2,cy-h/2+max(1,k)],fill=(200,30,30))
    pxtext(im,"JERENTE",int(cx),int(cy+k),k,(190,25,25))
def drawkid(im,x,fy,s=1.0,flip=False,**kw):
    sp=kid(**kw)
    if flip: sp=sp.transpose(Image.FLIP_LEFT_RIGHT)
    sp=sc(sp,s); im.alpha_composite(sp,(int(x-sp.width/2),int(fy-sp.height)))
# ------------------------------------------------ roteiro: legendas
_OLD=[(14.7,18.4,"","Bem-vindo à família. Daqui ninguém vai embora.",'F'),(18.7,20.8,"","PARABÉNS PRA VOCÊ!",'B'),
(21.0,22.7,"","Não é meu aniversário.",'M'),(23.9,25.2,"","Está entregue.",'X'),(45.0,46.4,"","É AQUI, GENTE!",'M')]
CAP=[(2.0,3.3,"","Quatro funcionários,",'G'),(3.55,4.3,"","um troféu,",'G'),(4.6,5.5,"","uma regra.",'G'),
(5.65,8.1,"","Não assustem o cliente até a morte.",'G'),(8.35,9.3,"","Quem merece?",'G'),
(9.5,12.0,"","Eu tenho postura de gerente,",'F'),(12.4,14.9,"","na Fazbear você é família.",'F'),
(15.1,17.1,"","Postura não entrega pedido.",'X'),(17.4,19.0,"","Velocidade entrega.",'X'),
(19.35,21.95,"","Eu cuido da trilha sonora!",'B'),(22.3,24.5,"","Eu só quero que a criança saia viva…",'C'),(25.0,26.6,"","…e de barriga cheia.",'C'),
(26.95,28.8,"","Atendam um por um.",'G'),(61.6,63.5,"","Teste final, todos juntos.",'G'),(63.9,66.3,"","Se um sair chorando, todos perdem.",'G')]
CAP+= [(new_of_old(a_),new_of_old(b_),c_,d_,e_) for a_,b_,c_,d_,e_ in _OLD]
TAGC={'G':('GOLDEN FREDDY',(255,205,70)),'F':('FREDDY',(200,130,70)),'B':('BONNIE',(150,120,230)),'C':('CHICA',(250,225,80)),'X':('FOXY',(230,90,70)),'M':('MENINO',(110,220,130))}
def speaker(tn):
    """quem está falando agora e quanto (0..1) a câmera já deve estar nele"""
    for t0,t1,_,txt,who in CAP:
        if t0-.2<=tn<t1+.25:
            w=min(1,(tn-(t0-.2))/.25,((t1+.25)-tn)/.25); w=max(0,w); return who,w*w*(3-2*w)
    return None,0
def caption(out,t):
    """legenda em pixel art: texto creme com contorno escuro, etiqueta colorida do falante (tudo em 270x480 e ampliado 4x)"""
    c=next((c for c in CAP if c[0]<=t<c[1]),None)
    if not c: return
    t0,t1,_,txt,who=c; lab,tc=TAGC[who]; lab=lab.title() if False else lab
    L=Image.new('RGBA',(270,480),(0,0,0,0)); d=ImageDraw.Draw(L); cx=135; y=441
    m=_mask(txt,1); tw=m.shape[1]
    txt=txt.replace('…','...'); tx=txt.replace('Ç','C').replace('ç','c'); tw=_mask(tx,1).shape[1]
    pxtext(L,tx,cx,y,1,(255,244,214),out=(16,10,24),shadow=(0,0,0))
    for i_,ch_ in enumerate(txt):                                   # cedilha desenhada à mão (a fonte pixel não tem Ç)
        if ch_ in 'Çç':
            xl_=cx-tw//2+_mask(tx[:i_],1).shape[1]+(1 if i_ else 0)+2; d.point((xl_,y+5),fill=(255,244,214)); d.point((xl_-1,y+6),fill=(255,244,214))
    lw=_mask(lab,1).shape[1]+8; ly=y-15
    d.rectangle([cx-lw//2,ly-5,cx+lw//2,ly+5],fill=(16,10,24)); d.rectangle([cx-lw//2+1,ly-4,cx+lw//2-1,ly+4],fill=tc)
    pxtext(L,lab,cx,ly+1,1,(16,10,24))
    for sx in (-1,1):                                             # setinhas laterais, detalhe pixel
        px=cx+sx*(max(tw,lw)//2+7); d.rectangle([px,y-1,px,y+1],fill=tc); d.point((px+sx,y),fill=tc)
    k=cl((t-t0)/.10); L=L.resize((1080,1920),Image.NEAREST)
    L.putalpha(L.getchannel('A').point(lambda v:int(v*k))); out.alpha_composite(L)
