import sys,math,random; sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/foxy/work')
from lib import *
from PIL import Image,ImageDraw
import numpy as np
OUT='/tmp/claude-0/s/519464560504/scratchpad/juiz/'
HANDS={0:[(33,127),(107,127)],2:[(127,95)],4:[(18,70),(121,70)]}
BLK=[(22,22,30),(34,34,46),(48,48,64),(14,14,20)]
def gavel(w=34,h=30):
    g=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(g)
    d.rectangle([13,13,15,29],fill=(120,76,36),outline=(60,36,16))                   # cabo
    d.rectangle([1,3,27,12],fill=(150,96,46),outline=(60,36,16)); d.rectangle([1,3,27,5],fill=(190,130,70))  # cabeça
    d.rectangle([4,3,6,12],fill=(214,168,60)); d.rectangle([22,3,24,12],fill=(214,168,60))                    # aros dourados
    return g
def robe(arm):
    s=spr('freddy',arm=arm,mic=False).copy(); a=np.array(s); H,W=a.shape[:2]
    # tira a cartola (acima da cabeça)
    a[:30,:,3]=0
    hands=HANDS.get(arm,[]); yy,xx=np.mgrid[0:H,0:W]
    robe_m=(yy>=74)&(a[...,3]>0)
    for (hx,hy) in hands: robe_m&=~(((xx-hx)**2+(yy-hy)**2)<=10**2)
    lum=a[...,:3].sum(2)
    pal=np.array([BLK[0] if l<260 else BLK[1] if l<380 else BLK[2] for l in lum.ravel()],np.uint8).reshape(H,W,3)
    a[robe_m,:3]=pal[robe_m]
    im=Image.fromarray(a); d=ImageDraw.Draw(im)
    # saia da toga até o chão (cobre as pernas)
    d.polygon([(40,118),(100,118),(112,184),(28,184)],fill=BLK[0])
    for x in (46,56,70,84,94): d.line([(x,124),(x+ (x-70)//3,182)],fill=BLK[2] if x%2 else BLK[3])
    d.line([(28,184),(112,184)],fill=(214,168,60)); d.line([(29,183),(111,183)],fill=(150,110,30))
    # babado branco (jabô) no pescoço, no lugar da gravata
    d.polygon([(56,74),(84,74),(78,100),(70,108),(62,100)],fill=(246,244,238),outline=(150,150,160))
    for y in (82,90,98): d.line([(62,y),(78,y)],fill=(200,200,212))
    d.rectangle([66,72,74,76],fill=(200,30,40))
    # peruca branca de juiz: topo e laterais da cabeça
    d.ellipse([40,14,100,36],fill=(238,238,244),outline=(160,160,176)); d.rectangle([36,28,44,62],fill=(238,238,244)); d.rectangle([96,28,104,62],fill=(238,238,244))
    for x in (46,58,70,82,94): d.arc([x-7,12,x+7,28],200,340,fill=(170,170,190))
    for y in (40,50,60): d.ellipse([34,y,44,y+7],outline=(170,170,190)); d.ellipse([96,y,106,y+7],outline=(170,170,190))
    return im
def put_gavel(im,pos,ang):
    g=gavel().rotate(ang,expand=True,resample=Image.NEAREST,center=(14,25)); im.alpha_composite(g,(int(pos[0]-14),int(pos[1]-25)))
neutro=robe(0)
martelo=robe(2); put_gavel(martelo,(126,92),-25)
ordem=robe(0); put_gavel(ordem,(107,124),0)
sheet=Image.new('RGBA',(4*150,210),(60,60,72,255))
for i,(im) in enumerate((neutro,martelo,ordem)): sheet.alpha_composite(im,(150*i+5,5))
sheet.alpha_composite(gavel(),(150*3+50,90))
# ============ cenário de fórum 270x480 ============
def draw_bench(d):
    # banco do juiz (alto, no centro)
    d.rectangle([72,236,198,262],fill=(100,64,36),outline=(40,24,12),width=2)                 # tampo
    d.rectangle([68,232,202,240],fill=(140,92,52),outline=(40,24,12))                          # borda do tampo
    d.rectangle([76,262,194,330],fill=(84,52,28),outline=(40,24,12),width=2)                  # frente do banco
    for x in range(82,194,20): d.rectangle([x,270,x+14,322],outline=(40,24,12),fill=(96,62,34))
    d.rectangle([112,246,158,258],fill=(214,168,60),outline=(120,86,24))                       # placa
    d.rectangle([64,330,206,342],fill=(70,44,24),outline=(40,24,12))                           # degrau

def court(bench=True):
    im=Image.new('RGBA',(270,480),(0,0,0,255)); d=ImageDraw.Draw(im); rr=random.Random(7)
    d.rectangle([0,0,270,300],fill=(62,40,26))
    for x in range(0,270,18):                                                  # lambri vertical
        d.rectangle([x,110,x+16,300],fill=(78,50,32)); d.line([x+17,110,x+17,300],fill=(40,24,14)); d.line([x+3,114,x+3,296],fill=(94,62,40))
    d.rectangle([0,104,270,112],fill=(110,74,44)); d.rectangle([0,296,270,304],fill=(110,74,44))
    d.rectangle([0,0,270,104],fill=(150,138,114))                              # parede clara superior
    for x in range(10,270,54):                                                 # janelas altas
        d.rectangle([x,16,x+30,84],fill=(30,40,78),outline=(90,70,50),width=2); d.line([x+15,16,x+15,84],fill=(90,70,50)); d.line([x,50,x+30,50],fill=(90,70,50))
        d.rectangle([x+3,19,x+12,47],fill=(48,62,110))
    # brasão: balança da justiça sobre o banco
    cx=135; d.ellipse([cx-24,40,cx+24,88],fill=(210,170,60),outline=(120,86,24),width=2)
    d.line([cx,48,cx,80],fill=(120,86,24),width=2); d.line([cx-16,56,cx+16,56],fill=(120,86,24),width=2)
    for sx in (-16,16): d.line([sx+cx,56,sx+cx-5,68],fill=(120,86,24)); d.line([sx+cx,56,sx+cx+5,68],fill=(120,86,24)); d.arc([sx+cx-6,64,sx+cx+6,74],0,180,fill=(120,86,24),width=2)
    d.rectangle([cx-9,80,cx+9,84],fill=(120,86,24))
    # bandeiras laterais
    for fx,col in ((10,(40,70,150)),(252,(170,30,40))):
        d.line([fx,60,fx,300],fill=(200,160,60),width=2); d.polygon([(fx-8,70),(fx+8,70),(fx+8,150),(fx,140),(fx-8,150)],fill=col)
    # piso xadrez de madeira
    for y in range(304,480,16):
        for x in range(0,270,22):
            c=(120,80,48) if ((x//22+y//16)%2==0) else (96,62,38); d.rectangle([x,y,x+21,y+15],fill=c)
    if bench: draw_bench(d)
    # cadeira de espaldar alto atrás do banco
    return im,d
def stand(im,x,label):
    d=ImageDraw.Draw(im)
    d.rectangle([x,300,x+54,370],fill=(92,58,32),outline=(40,24,12),width=2)                   # corpo da tribuna
    for i in range(3): d.rectangle([x+6+i*16,308,x+16+i*16,362],outline=(40,24,12),fill=(106,68,38))
    d.rectangle([x-4,288,x+58,302],fill=(140,92,52),outline=(40,24,12),width=2)                 # tampo inclinado
    d.rectangle([x+8,276,x+46,288],fill=(230,226,214),outline=(90,80,70))                       # placa de papéis
    d.rectangle([x+14,252,x+40,274],fill=(110,76,44),outline=(40,24,12))                       # microfone/base
    d.line([x+27,252,x+27,240],fill=(60,60,70),width=2); d.ellipse([x+24,234,x+30,240],fill=(60,60,70))
    d.rectangle([x-2,370,x+56,378],fill=(70,44,24),outline=(40,24,12))
    from pxfont import pxtext
    pxtext(im,label,x+27,326,1,(232,200,100))
def scene(bench=True):
    im,d=court(bench); stand(im,8,'REU 1'); stand(im,208,'REU 2'); return im

def scene_juiz(pose=None):
    im=scene(bench=False)
    # cadeira de espaldar alto atrás do juiz
    d=ImageDraw.Draw(im); d.rectangle([92,116,178,250],fill=(70,22,28),outline=(30,10,12),width=2); d.rectangle([98,122,172,244],outline=(120,40,48))
    for y in range(128,240,12): d.line([100,y,170,y],fill=(90,30,36))
    j=(pose or neutro); j=j.resize((int(140*.9),int(200*.9)),Image.NEAREST); im.alpha_composite(j,(135-j.width//2,128))
    d=ImageDraw.Draw(im); draw_bench(d)
    return im
