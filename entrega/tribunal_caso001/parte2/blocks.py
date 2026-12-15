"""Parte 2 — blocos visuais independentes do áudio: cena inédita CAM 04 (cozinha 15:58) e abertura 'PARTE 2'."""
import sys,math,random; sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/caso')
import numpy as np
from PIL import Image,ImageDraw
import expr_lib as X, fx as FX
from pxfont import pxtext
W,H=270,480
KIT=Image.open('/tmp/claude-0/s/519464560504/scratchpad/pack/cupcake_design/imagens/cenarios/cozinha.png').convert('RGBA')
def spr(who,name,speak=None,f=0,arm=0):
    s=X.make(who,name,f,speak,arm)
    try: s=FX.polish(s,who,name)
    except Exception: pass
    return s
def seccam(im,t,label='CAM 04  15:58'):
    a=np.array(im.convert('RGB')).astype(np.float32); g=a.mean(2,keepdims=True)
    a=a*.30+g*.70*np.array([.85,1.05,.9]); a[::3]*=.80; r=np.random.RandomState(int(t*30)); a+=r.randn(*a.shape[:2],1)*8
    if int(t*30)%47<2: a+=40*np.exp(-((np.arange(a.shape[0])-(t*300)%a.shape[0])/6.0)**2)[:,None,None]   # faixa de interferência
    o=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('RGBA'); d=ImageDraw.Draw(o)
    if int(t*2)%2==0: d.ellipse([12,64,20,72],fill=(230,30,30))
    pxtext(o,'REC',36,68,1,(255,255,255),out=(0,0,0)); pxtext(o,label,200,68,1,(255,255,255),out=(0,0,0)); return o
def cena_cam4(t):
    """t em segundos desde o início da fita. Balloon Boy cochicha 'o tesouro' para o Foxy, que ganha olhos de moeda."""
    im=KIT.copy(); L=Image.new('RGBA',(W,H),(0,0,0,0))
    bob=int(2*math.sin(t*5)); fx=84; bx=190
    fo=spr('foxy','moeda' if t>1.6 else 'boca_fechada',None); fo=fo.resize((int(fo.width*1.05),int(fo.height*1.05)),Image.NEAREST)
    bb=spr('bb','malevolente' if t<1.4 else 'boca_fechada',None,0,3 if t<1.4 else 0).transpose(Image.FLIP_LEFT_RIGHT)
    foot=395
    im.alpha_composite(fo,(fx-fo.width//2+(int(3*math.sin(t*18)) if t>1.6 else 0),foot-fo.height+bob))
    lean=-int(10*min(1,t/.6)) if t<1.4 else 0
    im.alpha_composite(bb,(bx-bb.width//2+lean,foot-bb.height))
    d=ImageDraw.Draw(im)
    if 1.6<t<3.2:  # brilho + "$" sobre a cabeça do Foxy
        for k in range(5): a_=t*7+k*1.26; d.rectangle([fx+math.cos(a_)*26,150+math.sin(a_)*9-int((t-1.6)*14),fx+math.cos(a_)*26+2,152+math.sin(a_)*9-int((t-1.6)*14)],fill=(255,235,120))
        pxtext(im,'$',fx-4,118-int((t-1.6)*10),2,(255,214,50),out=(90,50,0))
    return seccam(im,t)
def abertura(t):
    """0–1,5 s: carimbo 'PARTE 2' + flash da parte 1 (bolo na cabeça do Freddy) + chip fixo."""
    base=Image.new('RGBA',(W,H),(14,10,24,255)); d=ImageDraw.Draw(base)
    fr=int(t/.18)%3
    fre=spr('freddy','gritando',1)
    big=fre.resize((fre.width*2,fre.height*2),Image.NEAREST); base.alpha_composite(big,(135-big.width//2,150))
    cr=(252,200,224)
    for k in range(9): d.rectangle([100+k*8,175+(k%3)*3,105+k*8,181+(k%3)*3],fill=cr)    # creme na peruca
    k=min(1,t/.22); s=1.8-.8*k
    pxtext(base,'PARTE 2',135,50,int(3*s) if s>1.2 else 3,(255,230,60),out=(120,0,0))
    pxtext(base,'O BOLO CAIU. QUEM FOI?',135,110,1,(255,255,255),out=(0,0,0))
    return chip(base)
def chip(im):
    d=ImageDraw.Draw(im); d.rounded_rectangle([6,8,118,22],4,fill=(20,20,20,230),outline=(255,60,60)); pxtext(im,'< PARTE 1 NO CANAL',62,12,1,(255,255,255)); return im
if __name__=='__main__':
    S=Image.new('RGB',(270*4,480),(0,0,0))
    for i,t in enumerate((.5,1.2,2.5)): S.paste(cena_cam4(t).convert('RGB'),(270*i,0))
    S.paste(abertura(.9).convert('RGB'),(270*3,0)); S.save('/tmp/claude-0/s/519464560504/scratchpad/caso/p2/prev_blocks.png')
