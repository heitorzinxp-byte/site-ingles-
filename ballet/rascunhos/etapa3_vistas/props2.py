import math
from PIL import Image, ImageDraw
import estilo as E
from estilo import *
from props import placa, caixa, palco
TN=("#9c5232","#dc8a5a","#f6b88a"); TD="#5c2c1a"; MK=("#c8a0b4","#f6e0ea","#ffffff"); GR=("#3c3c44","#7c7c88","#b8b8c4")
def jball(d,x,y,r=7): d.ellipse([x-r,y-r,x+r,y+r],fill=TD); d.ellipse([x-r+1,y-r+1,x+r-3,y+r-3],fill="#8a4a2a")
def seg(d,a,b,w): E.limb(d,a,b,w,TN)
def minireena(sign_l=None,sign_r=None,eyes="mask"):
    """Minireena (jurada) pela referência: boneca de madeira, máscara rosa-branca, saia de babados, sapatilhas de ponta."""
    W,H=300,380; L=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(L); cx=150
    # pernas finas com juntas
    for s in(-1,1):
        x=cx+s*12; seg(d,(x,238),(x+s*2,292),15); jball(d,x+s*2,294,8); seg(d,(x+s*2,296),(x+s*2,346),13)
        d.polygon([(x+s*2-9,342),(x+s*2+9,342),(x+s*2+6,364),(x+s*2,376),(x+s*2-6,364)],fill=MK[0]); d.polygon([(x+s*2-9,342),(x+s*2+6,342),(x+s*2+3,364),(x+s*2-3,374),(x+s*2-6,364)],fill=MK[1])
    # pelve, tronco com busto, cintura
    d.ellipse([cx-24,214,cx+24,250],fill=TD); d.ellipse([cx-22,214,cx+20,246],fill=TN[1])
    E.part(d,[cx-30,150,cx+30,206],TN,ell=True,o=4); d.polygon([(cx-26,196),(cx+26,196),(cx+16,222),(cx-16,222)],fill=TN[0]); d.polygon([(cx-26,196),(cx+22,196),(cx+13,220),(cx-14,220)],fill=TN[1])
    d.ellipse([cx-20,160,cx-4,180],fill=TN[2])
    # saia curta de babados com interior escuro
    pts=[(cx-64,230),(cx-46,246),(cx-30,226),(cx-14,246),(cx,226),(cx+14,246),(cx+30,226),(cx+46,246),(cx+64,230)]
    d.polygon([(cx-20,206),(cx+20,206)]+pts[::-1],fill="#3a2230")
    for i in range(0,8,2): d.polygon([pts[i],pts[i+1],pts[i+2]],fill=MK[0])
    d.polygon([(cx-22,206),(cx+18,206),(cx+60,228),(cx-60,228)],fill=MK[1]); d.line([(cx-56,228),(cx+56,228)],fill=MK[0],width=3)
    for i in range(0,8): d.line([pts[i],pts[i+1]],fill="#fff6fa",width=2)
    # braços (cada um segura uma placa)
    for s,sg in((-1,sign_l),(1,sign_r)):
        sh=(cx+s*32,164); el=(cx+s*78,132); wr=(cx+s*104,90)
        jball(d,*sh,8); seg(d,sh,el,14); jball(d,*el,7); seg(d,el,wr,12); jball(d,*wr,6)
        # punho fechado em volta do cabo (dedos cruzam o cabo)
        d.ellipse([wr[0]-11,wr[1]-12,wr[0]+11,wr[1]+10],fill=TN[1],outline=TN[0],width=2)
        for k in range(3): d.line([wr[0]-9,wr[1]-6+k*5,wr[0]+9,wr[1]-6+k*5],fill=TN[0],width=2)
        d.ellipse([wr[0]-9,wr[1]-10,wr[0]-1,wr[1]-2],fill=TN[2])
    # pescoço de metal e cabeça-máscara
    d.rectangle([cx-5,128,cx+5,152],fill=GR[1]); d.line([cx-5,134,cx+5,134],fill=GR[0],width=2)
    E.part(d,[cx-32,40,cx+32,134],MK,ell=True,o=5); d.arc([cx-30,46,cx+8,70],190,250,fill=MK[2],width=3)
    for s in(-1,1):
        d.polygon([(cx+s*7,78),(cx+s*24,80),(cx+s*22,92),(cx+s*8,90)],fill="#18101a") if eyes=="mask" else d.arc([cx+s*8,76,cx+s*26,94],200,340,fill="#18101a",width=3)
    d.chord([cx-14,104,cx+14,128],0,180,fill="#18101a"); d.rectangle([cx-10,106,cx+10,110],fill="#f4e8ee")
    return E.finish(L), sign_l, sign_r
def com_placas(n_l=None,n_r=None,eyes="mask"):
    """sinais atrás do braço: o cabo passa dentro do punho (placa primeiro, boneca por cima)"""
    m,_,_=minireena(eyes=eyes); sc=E.FS; TOP=int(130*sc/0.3)+10
    S=Image.new("RGBA",(m.width*2,m.height+TOP)); ox=m.width//2
    for s,n in((-1,n_l),(1,n_r)):
        if n is None: continue
        pl=placa(n); wx=(150+s*104)*sc; wy=90*sc
        S.alpha_composite(pl,(int(ox+wx-pl.width/2),int(TOP+wy-(170+98)*sc)))
    S.alpha_composite(m,(ox,TOP))
    # punhos por cima do cabo (redesenha só as mãos)
    return S
def girar_mao(frame,hand,pivot,at,angles=(-70,-35,0),alpha=(70,130,255)):
    """cola cópias da mão giradas ao redor do punho: movimento de hélice (vrrr)"""
    for ang,a in zip(angles,alpha):
        w=hand.copy(); w.putalpha(w.getchannel("A").point(lambda v:int(v*a/255)))
        pad=60; big=Image.new("RGBA",(hand.width+2*pad,hand.height+2*pad)); big.alpha_composite(w,(pad,pad))
        r=big.rotate(ang,center=(pad+pivot[0],pad+pivot[1]),resample=Image.NEAREST)
        frame.alpha_composite(r,(int(at[0]-pad-pivot[0]),int(at[1]-pad-pivot[1])))
if __name__=="__main__":
    import sys
    E.FS=0.3
    # Foxy caída: pernas para cima, mão separada (peça) girando
    E.EX.clear(); E.EX.update(nohand=1,eye='wide',mouth=8); F=E.foxy(arm_l='down',arm_r='down'); E.EX.clear()
    hand,piv=E.hand_sprite()
    Ba=E.ballora(); C=caixa()
    mn,_,_=minireena(); Mi=com_placas(0,None); Mi2=com_placas(0,0)
    print(F.size,Ba.size,hand.size,Mi.size,C.size)
    Bg=palco(); fr=Bg.copy(); W,H=Bg.size
    # caixa grande no alto (dentro da área segura: y lógico >= 180)
    cxp=W//2-C.width//2+10; cyp=300
    dd=ImageDraw.Draw(fr)
    px0,px1=cxp+22,cxp+C.width-22
    dd.rectangle([px0,cyp+C.height-6,px1,690],fill=(46,24,42)); dd.rectangle([px0,cyp+C.height-6,px1-8,690],fill=(78,40,66))
    dd.rectangle([px0-14,676,px1+14,694],fill=(34,18,32)); dd.rectangle([px0-14,676,px1+10,690],fill=(94,50,78))
    for yy in range(cyp+C.height+14,676,26): dd.line([px0+4,yy,px1-12,yy],fill=(60,32,54),width=2)
    fr.alpha_composite(C,(cxp,cyp))
    fr.alpha_composite(Mi,(W//2+10-Mi.width//2,cyp-Mi.height+36)); base=fr.copy()
    # Ballora na ponta dos pés, à direita embaixo
    fr.alpha_composite(Ba,(W-Ba.width-40,H//2+330-Ba.height+0)) if False else None
    by=708-Ba.height; fr.alpha_composite(Ba,(W-Ba.width-50,by))
    # Foxy caída, encostada na lateral da caixa, pernas para cima
    fx=F.rotate(180,expand=True); fy=708-fx.height; fxp=cxp-30
    fr.alpha_composite(fx,(fxp,fy))
    for sgn in(1,-1):
        # mão: posição do punho no sprite girado
        x,y=(354*E.FS if sgn==1 else (500-354)*E.FS),396*E.FS
        hx,hy=F.width-x,F.height-y
        if sgn==1: girar_mao(fr,hand,piv,(fxp+hx,fy+hy-0))
    fr.convert("RGB").save("frame_t1.png")
    f2=fr.copy(); f2.paste(Bg.crop((W//2-100,cyp-Mi.height+20,W//2+120,cyp+40)),(W//2-100,cyp-Mi.height+20)); f2.alpha_composite(C.crop((0,0,C.width,C.height)).crop((0,0,C.width,40)),(cxp,cyp)); f2.alpha_composite(Mi2,(W//2+10-Mi2.width//2,cyp-Mi2.height+36)); f2.convert("RGB").save("frame_t15.png")
    # frame 0: placa 0 batendo na tela (sprite grande, cobre o centro)
    big=placa(0).resize((placa(0).width*4,placa(0).height*4),Image.NEAREST); f0=Bg.copy(); f0.alpha_composite(big,(W//2-big.width//2,200)); f0.convert("RGB").save("frame_t0.png")
    # escala final 1080x1920
    for n in("frame_t0","frame_t1","frame_t15"):
        Image.open(n+".png").resize((1080,1920),Image.NEAREST).save(n+"_1080.png")
    # folha da Minireena
    mm=Image.new("RGBA",(900,420),(26,20,40,255))
    for i,(a,b) in enumerate(((None,None),(0,0),(10,3))):
        im=com_placas(a,b); b_=im.resize((im.width*2,im.height*2),Image.NEAREST); mm.alpha_composite(b_,(10+i*300,0))
    mm.convert("RGB").save("minireena_v2.png")
