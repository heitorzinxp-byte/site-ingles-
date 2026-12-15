"""Assets do 'Melhor Funcionário da Pizzaria' (V7.0): câmeras, Golden Freddy, menino, props."""
import sys,math,functools
P='/tmp/claude-0/s/519464560504/scratchpad/cup/cupcake/prod/lib'; sys.path.insert(0,P)
from cupgfx import *
import dining_room as DR
from pxfont import pxtext
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
W,H=270,480
def sc(im,k): return im.resize((max(1,int(im.width*k)),max(1,int(im.height*k))),Image.NEAREST)
SERIF=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',40)
TAGF=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
BIG=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',220)
MID=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',120)
# ---------------- Golden Freddy (sprites 140x200 enviados pelo usuário) ----------------
import os
GD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'golden')
@functools.lru_cache(maxsize=40)
def _g(n):
    im=Image.open(os.path.join(GD,n+'.png')).convert('RGBA'); a=np.array(im)
    # lágrima azul solta abaixo do rosto (erro 40/41)
    b=(a[...,2]>190)&(a[...,0]<150)&(a[...,3]>0); b[:86]=False; a[b]=(0,0,0,0)
    # buraco/remendo escuro no ombro: preenche com a cor do corpo (erro 40)
    box=(slice(94,122),slice(78,106)); sub=a[box]; dark=(sub[...,:3].sum(-1)<150)|((sub[...,0]>150)&(sub[...,1]<110)&(sub[...,2]<110)); dark&=(sub[...,3]>0)
    ref=a[100:118,66:80]; m=ref[...,3]>0
    if m.any():
        col=np.median(ref[m][:,:3],axis=0).astype(np.uint8); sub[dark,:3]=col; sub[dark,3]=255
    return Image.fromarray(a)
def gold(arm=0,jaw=0,lean=0,crouch=0,tilt=0,blink=False):
    """arm 0 neutro, 1 aponta, 2 mão no peito, 3 aponta longe, 4 acena, 5 braço baixo; jaw>0 boca/olhos abertos; tilt cabeça inclinada"""
    n={0:'C0',1:'D2',2:'D1',3:'D3',4:'B0',5:'D5'}[arm]
    if arm==0 and tilt: n='E2'
    if arm==0 and jaw: n='E3'
    if arm==0 and blink: n='C2'
    return _g(n)
# ---------------- Menino do Boné Verde (56x84) ----------------
SK=(238,190,150); CAPG=((20,90,40),(40,150,70),(90,210,110)); SH=((170,70,20),(230,120,40),(255,170,80)); PN=((24,40,92),(40,70,150),(70,110,200))
@functools.lru_cache(maxsize=800)
def kid(mouth=0,cap=True,tears=0,arms=0,eyes=0,step=0,hair=0):
    """mouth 0 fechada,1 sorriso,2 aberta,3 gritando,4 tremendo; arms 0 baixo,1 erguidos,2 mexendo; eyes 0 normal,1 arregalado,2 fechado,3 feliz; hair 1=cabelo penteado p/trás"""
    L=Image.new('RGBA',(56,84),(0,0,0,0)); d=ImageDraw.Draw(L)
    # pernas
    for sx in (-1,1):
        y=60+(step if sx>0 else -step)*0; d.rectangle([28+sx*8-4,58,28+sx*8+4,78+(step*sx)],fill=PN[1],outline=PN[0]); d.rectangle([28+sx*8-6,76+(step*sx),28+sx*8+6,82+(step*sx)],fill=(240,240,240),outline=(90,90,100))
    d.rounded_rectangle([17,36,39,64],5,fill=SH[1],outline=SH[0]); d.line([20,40,36,40],fill=SH[2])
    ay={0:56,1:26,2:46}[arms]
    for sx in (-1,1):
        x2=28+sx*(15 if arms!=1 else 17); d.line([28+sx*10,40,x2,ay],fill=SH[1],width=6); d.ellipse([x2-4,ay-4,x2+4,ay+4],fill=SK,outline=(150,100,70))
    # cabeça
    d.ellipse([12,8,44,40],fill=SK,outline=(150,100,70)); 
    d.ellipse([10,6,46,22],fill=(90,50,20)) if not cap else None
    if hair: d.pieslice([10,4,46,28],180,360,fill=(70,40,18))
    if cap:
        d.pieslice([10,2,46,30],180,360,fill=CAPG[1],outline=CAPG[0]); d.rectangle([10,15,46,18],fill=CAPG[1]); d.polygon([(30,16),(52,17),(52,21),(30,20)],fill=CAPG[0]); d.line([14,8,28,6],fill=CAPG[2]); d.ellipse([27,2,31,6],fill=CAPG[0])
    ex=(21,35)
    for x in ex:
        if eyes==2: d.line([x-3,24,x+3,24],fill=(40,20,10),width=2)
        elif eyes==3: d.arc([x-3,21,x+3,27],200,340,fill=(40,20,10),width=2)
        else:
            r=3 if eyes==0 else 4; d.ellipse([x-r,24-r,x+r,24+r],fill=(255,255,255),outline=(60,30,20)); d.ellipse([x-1,23,x+1,25+(1 if eyes==1 else 0)],fill=(20,10,10))
    d.ellipse([14,28,19,32],fill=(250,140,130)); d.ellipse([37,28,42,32],fill=(250,140,130))
    m=[(0,0),(1,1),(2,2),(3,3),(4,4)][mouth][1]
    if m==0: d.line([24,33,32,33],fill=(120,40,40),width=2)
    elif m==1: d.arc([22,28,34,38],20,160,fill=(120,40,40),width=2); d.arc([22,28,34,37],30,150,fill=(250,250,250),width=1)
    elif m==2: d.ellipse([25,31,31,37],fill=(100,20,30))
    elif m==3: d.ellipse([22,30,34,42],fill=(100,20,30)); d.rectangle([24,30,32,32],fill=(250,250,250))
    else: d.line([22,35,25,33,28,35,31,33,34,35],fill=(120,40,40),width=2)
    for i in range(tears): d.line([16,28+i*4,15,34+i*4],fill=(120,200,255),width=2); d.line([40,28+i*4,41,34+i*4],fill=(120,200,255),width=2)
    return L
# ---------------- câmeras ----------------
def _mk():
    return Image.new('RGBA',(W,H),(8,6,12,255))
@functools.lru_cache(maxsize=1)
def cam1_base():
    return DR.dining(cam=True).copy()
@functools.lru_cache(maxsize=1)
def cam2_base():
    im=Image.new('RGBA',(W,H),(12,10,18,255)); d=ImageDraw.Draw(im)
    for y in range(0,300):
        c=int(26+y*.05); d.line([0,y,W,y],fill=(c,c-6,c+6))
    for x in range(0,W,22): d.line([x,0,x,300],fill=(20,16,28))          # ripas da parede
    for x in range(8,W,38): d.rectangle([x,40,x+26,76],fill=(36,30,50),outline=(60,50,80))   # painéis de cardápio
    d.rectangle([0,300,W,H],fill=(30,24,36)); 
    for y in range(300,H,18):
        for x in range((y//18%2)*18-18,W,36): d.rectangle([x,y,x+17,y+17],fill=(40,34,48) if ((x//18+y//18)%2) else (24,20,30))
    # balcão
    d.rectangle([0,250,W,330],fill=(90,52,26),outline=(40,22,10),width=2); d.rectangle([0,250,W,262],fill=(150,96,52)); 
    for x in range(8,W,34): d.rectangle([x,268,x+28,322],outline=(60,34,16)); d.rectangle([x+10,290,x+18,294],fill=(200,170,90))
    d.rectangle([0,330,W,342],fill=(50,28,14))
    # amplificador
    d.rectangle([14,170,66,252],fill=(24,22,30),outline=(70,70,84),width=2); d.ellipse([20,182,60,222],fill=(46,44,54),outline=(110,110,124)); d.ellipse([34,196,46,208],fill=(20,18,24))
    for i in range(4): d.ellipse([22+i*10,232,28+i*10,238],fill=(200,60,50))
    d.text((16,160),"AMP",fill=(150,150,160))
    return im
@functools.lru_cache(maxsize=1)
def cam3_base():
    im=Image.new('RGBA',(W,H),(10,8,14,255)); d=ImageDraw.Draw(im)
    for y in range(0,380): c=int(22+y*.04); d.line([0,y,W,y],fill=(c+4,c-4,c+10))
    d.rectangle([0,380,W,H],fill=(40,36,48))
    for y in range(380,H,16):
        for x in range((y//16%2)*16-16,W,32): d.rectangle([x,y,x+15,y+15],fill=(56,50,66) if ((x//16+y//16)%2) else (34,30,42))
    d.rectangle([40,120,230,382],fill=(60,36,18),outline=(30,16,8),width=4)      # batente
    d.rectangle([52,132,132,380],fill=(40,70,110),outline=(20,34,60),width=3); d.rectangle([138,132,218,380],fill=(40,70,110),outline=(20,34,60),width=3)   # portas de vidro
    for x0 in (52,138):
        d.polygon([(x0+10,140),(x0+34,140),(x0+10,230)],fill=(70,110,160)); d.rectangle([x0+66,250,x0+72,290],fill=(190,190,200))
    d.rectangle([40,96,230,120],fill=(200,50,60),outline=(90,20,26),width=2); pxtext(im,"ENTRADA",135,108,2,(255,240,200))
    d.rectangle([0,190,36,300],fill=(80,40,60)); d.ellipse([200,90,230,120],fill=(40,30,26))
    return im
@functools.lru_cache(maxsize=1)
def cam4_base():
    im=Image.new('RGBA',(W,H),(6,5,10,255)); d=ImageDraw.Draw(im)
    vp=(135,210)
    d.polygon([(0,0),(W,0),(W,H),(0,H)],fill=(24,20,32))
    d.polygon([(0,0),(92,150),(92,330),(0,H)],fill=(34,28,44))            # parede esq
    d.polygon([(W,0),(178,150),(178,330),(W,H)],fill=(34,28,44))          # parede dir
    d.polygon([(0,0),(W,0),(178,150),(92,150)],fill=(18,14,24))           # teto
    d.polygon([(0,H),(W,H),(178,330),(92,330)],fill=(46,40,56))           # chão
    d.rectangle([92,150,178,330],fill=(6,4,10))                           # fundo escuro
    for i in range(1,8):                                                  # lajotas
        u=i/8; y=330+(H-330)*u*u; d.line([int(92-92*u*u),y,int(178+92*u*u),y],fill=(30,26,38))
    for x in range(0,W+1,34): d.line([x,H,int(92+ (x/W)*86),330],fill=(34,30,44))
    for k,(y0) in enumerate((60,110,140)):                                # luminárias
        d.rectangle([118,y0,152,y0+4],fill=(220,220,180))
    for sx in (0,1):                                                      # cartazes de crianças
        for j,(yy,w) in enumerate(((120,34),(180,26))):
            x0=14+j*5 if sx==0 else W-14-w-j*5; d.rectangle([x0,yy,x0+w,yy+w+10],fill=(120,60,70),outline=(60,30,36))
    d.rectangle([108,232,162,330],outline=(20,16,26)); pxtext(im,"SAIDA",135,226,1,(80,255,120))
    return im
def cam_filter(im,t,label,rec=True,seed=0):
    """filtro de câmera de segurança: tom frio, scanlines, vinheta, REC, hora."""
    a=np.array(im.convert('RGB')).astype(float)
    g=(a[...,0]*.3+a[...,1]*.55+a[...,2]*.15)[...,None]; a=a*.55+g*np.array([.75,1.0,.9])*.45
    a[::3]*=.86
    yy,xx=np.mgrid[0:H,0:W]; v=1-.5*(((xx-W/2)/(W/1.6))**2+((yy-H/2)/(H/1.6))**2); a*=np.clip(v,.4,1)[...,None]
    out=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('RGBA'); d=ImageDraw.Draw(out)
    if label: pxtext(out,label,70,12,1,(235,235,235),out=(0,0,0))
    if rec and int(t*2)%2==0: d.ellipse([W-22,8,W-14,16],fill=(235,30,30)); pxtext(out,"REC",W-40,12,1,(235,235,235),out=(0,0,0))
    return out
