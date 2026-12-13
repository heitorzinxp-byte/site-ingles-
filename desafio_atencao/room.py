"""Sala de festa escura (grade nativa 270x480). Funtime Foxy escondida nas sombras, atrás de caixas."""
import sys, math, random
sys.path.insert(0,'/home/user/site-ingles-/ballet/rascunhos/etapa3_vistas')
import numpy as np
from PIL import Image, ImageDraw
import estilo as E
NW,NH=270,480
hx=lambda h:tuple(int(h[i:i+2],16) for i in(1,3,5))
INK=hx('#07060e'); W0=hx('#12102a'); W1=hx('#1b1840'); W2=hx('#262256'); FL0=hx('#0e0c1c'); FL1=hx('#1a1730')
PINK=hx('#ff3d8b'); CY=hx('#38e0ff'); GOLD=hx('#e0a838'); RED=hx('#8a1c34'); PUR=hx('#4a2a78')
FX,FY=182,292            # pés da Foxy escondida
def rect(d,b,c,o=None): d.rectangle(b,fill=c,outline=o)
def build():
    im=Image.new("RGB",(NW,NH),INK); d=ImageDraw.Draw(im)
    rect(d,[0,0,NW,64],hx('#0a0912'))                        # teto
    for y in range(64,292):                                  # parede com gradiente
        t=(y-64)/228; c=tuple(int(W0[i]*(1-t)+W1[i]*t) for i in range(3)); d.line([0,y,NW,y],fill=c)
    for x in range(0,NW,18): d.line([x,64,x,250],fill=W2 if (x//18)%2 else W0)   # listras do papel de parede
    rect(d,[0,250,NW,292],hx('#1d1030')); d.line([0,250,NW,250],fill=PUR)         # rodapé/lambri
    for y in range(292,NH):                                  # piso xadrez em perspectiva
        row=(y-292)//(8+(y-292)//18); h=8+(y-292)//18
        for x in range(0,NW,20):
            if y==292+sum(8+k//18 for k in range(0)) : pass
    y=292; r=0
    while y<NH:
        h=8+(y-292)//16
        for x in range(-20,NW,22+(y-292)//12*0):
            c=FL1 if ((x//22)+r)%2 else FL0; d.rectangle([x,y,x+21,y+h-1],fill=c)
        y+=h; r+=1
    rect(d,[156,196,210,292],(16,13,34)); [d.line([x,198,x,292],fill=(23,19,50)) for x in range(160,210,7)]   # cortina escura atrás das caixas
    # porta (direita)
    rect(d,[210,150,252,292],hx('#0b0916'),W2); rect(d,[218,162,244,214],hx('#05040a'),PUR); d.line([231,162,231,214],fill=PUR); d.line([218,188,244,188],fill=PUR)
    d.ellipse([240,240,244,244],fill=GOLD)
    # arcade (esquerda)
    rect(d,[14,168,56,292],hx('#1c1238'),PUR); rect(d,[20,178,50,214],hx('#06121c'),CY); rect(d,[18,222,52,236],hx('#2a1a50')); d.ellipse([26,226,32,232],fill=RED); d.ellipse([38,226,44,232],fill=GOLD); rect(d,[22,248,48,292],hx('#150e2c'))
    rect(d,[14,160,56,168],hx('#2c1a5a'))
    # mesa de festa
    rect(d,[70,262,160,272],hx('#3a1a52'),PUR); rect(d,[74,272,82,292],hx('#1a1030')); rect(d,[148,272,156,292],hx('#1a1030')); rect(d,[66,258,164,264],hx('#5a2a70'))
    rect(d,[100,244,128,260],hx('#d8c8e0'),W2); rect(d,[104,238,124,246],PINK); d.line([114,230,114,238],fill=GOLD,width=1); d.point((114,229),fill=hx('#ffd060'))   # bolo
    for hxx in(80,90,140):   # chapéus de festa
        d.polygon([(hxx,258),(hxx+8,258),(hxx+4,244)],fill=PINK if hxx!=90 else CY)
    # pôster 1 e 2
    for px,pc in((70,PINK),(150,CY)):
        rect(d,[px,92,px+34,138],hx('#0a0818'),pc); d.polygon([(px+17,102),(px+22,115),(px+12,115)],fill=pc); d.ellipse([px+9,118,px+25,132],outline=pc)
    # bichinho de pelúcia (coelho) decoy na mesa
    d.ellipse([60,246,72,260],fill=hx('#2a2a58')); d.rectangle([62,236,64,247],fill=hx('#2a2a58')); d.rectangle([67,236,69,247],fill=hx('#2a2a58'))
    # cabideiro com chapéu (decoy), balões e mop
    d.line([200,198,200,292],fill=hx('#16102a'),width=2); d.polygon([(193,198),(207,198),(200,186)],fill=hx('#1a1438'))
    d.line([172,200,168,292],fill=hx('#14102a'),width=3); rect(d,[162,196,180,204],hx('#14102a'))
    for bx,by,bc in((100,198,RED),(108,206,PUR),(94,212,hx('#1c3a6a'))):
        d.ellipse([bx,by,bx+10,by+12],fill=bc); d.line([bx+5,by+12,106,258],fill=hx('#241c40'))
    return im
def foxy_sprite():
    E.FS=0.1; E.EX.clear(); E.EX.update(eye='wide',mouth=8); s=E.foxy(arm_l='down',arm_r='down'); E.EX.clear()
    s=s.crop(s.getbbox()); return s
def eye_pixels(s):
    a=np.array(s); m=(a[...,3]>0)&(a[...,0]>190)&(a[...,1]>120)&(a[...,1]<200)&(a[...,2]<110)
    ys,xs=np.nonzero(m); return list(zip(xs,ys))
def tint(s,amt=.92):
    a=np.array(s).astype(float); sh=np.array([16,14,34.]); al=a[...,3]>0
    lum=a[...,:3].mean(axis=2,keepdims=True)/255
    a[...,:3]=np.where(al[...,None],sh*(1-amt)+(sh*0.6+np.array([60,54,110.])*lum)*amt*0.5+sh*0.5*amt,a[...,:3]); return Image.fromarray(np.clip(a,0,255).astype(np.uint8),"RGBA")
def front():
    L=Image.new("RGBA",(NW,NH)); d=ImageDraw.Draw(L)
    for (x,y,w,h,c) in((148,268,30,26,'#1a1236'),(176,262,28,32,'#161030')):
        rect(d,[x,y,x+w,y+h],hx(c),W2); d.line([x,y+h//2,x+w,y+h//2],fill=hx('#2a1c58')); d.rectangle([x+w//2-3,y,x+w//2+3,y+h//3],fill=hx('#2c1e60'))
    return L
