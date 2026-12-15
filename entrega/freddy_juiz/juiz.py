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
def wig(d):
    W=(240,240,246); L=(168,168,186)
    d.ellipse([42,12,98,46],fill=W,outline=L)                                  # topo, atrás da cabeça
    for x in (52,62,70,78,88): d.arc([x-6,11,x+6,24],200,340,fill=L)
    for sx in (34,96):                                                        # rolos laterais atrás das orelhas
        d.rectangle([sx,24,sx+10,66],fill=W,outline=L)
        for y in (28,38,48,58): d.ellipse([sx-1,y,sx+11,y+9],fill=W,outline=L)
def robe(arm):
    s=spr('freddy',arm=arm,mic=False).copy(); a=np.array(s); H,W=a.shape[:2]
    # tira a cartola (acima da cabeça)
    lum0=a[...,:3].astype(int).sum(2); a[:26,:,3]=np.where((lum0[:26]<200)|(np.arange(140)[None,:]<44)|(np.arange(140)[None,:]>96),0,a[:26,:,3]) if False else a[:26,:,3]
    hatm=(lum0<200)&(a[...,3]>0); hatm[:, :46]=False; hatm[:,95:]=False; hatm[38:]=False; a[hatm,3]=0     # tira só a cartola (preta); orelhas ficam
    hands=HANDS.get(arm,[]); yy,xx=np.mgrid[0:H,0:W]
    robe_m=(yy>=74)&(a[...,3]>0)
    for (hx,hy) in hands: robe_m&=~(((xx-hx)**2+(yy-hy)**2)<=10**2)
    lum=a[...,:3].sum(2)
    pal=np.array([BLK[0] if l<260 else BLK[1] if l<380 else BLK[2] for l in lum.ravel()],np.uint8).reshape(H,W,3)
    a[robe_m,:3]=pal[robe_m]
    spr_=Image.fromarray(a); im=Image.new('RGBA',spr_.size,(0,0,0,0)); d=ImageDraw.Draw(im)
    wig(d)
    im.alpha_composite(spr_); d=ImageDraw.Draw(im)
    # saia da toga até o chão (cobre as pernas)
    d.polygon([(40,118),(100,118),(112,184),(28,184)],fill=BLK[0])
    for x in (46,56,70,84,94): d.line([(x,124),(x+ (x-70)//3,182)],fill=BLK[2] if x%2 else BLK[3])
    d.line([(28,184),(112,184)],fill=(214,168,60)); d.line([(29,183),(111,183)],fill=(150,110,30))
    # babado branco (jabô) no pescoço, no lugar da gravata
    d.polygon([(56,74),(84,74),(78,100),(70,108),(62,100)],fill=(246,244,238),outline=(150,150,160))
    for y in (82,90,98): d.line([(62,y),(78,y)],fill=(200,200,212))
    d.rectangle([66,72,74,76],fill=(200,30,40))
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
def glow(im,box,col,a):
    L=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(L).ellipse(box,fill=col+(a,)); im.alpha_composite(L)
def draw_bench(d):
    d.rectangle([60,330,210,344],fill=(60,38,20),outline=(30,18,8))                               # degrau largo
    d.rectangle([72,236,198,262],fill=(104,66,38),outline=(40,24,12),width=2)
    d.rectangle([66,230,204,240],fill=(150,100,56),outline=(40,24,12)); d.line([68,232,202,232],fill=(190,136,80))
    d.rectangle([76,262,194,330],fill=(86,54,30),outline=(40,24,12),width=2)
    for x in range(82,194,20):
        d.rectangle([x,270,x+14,322],fill=(100,64,36),outline=(40,24,12)); d.rectangle([x+2,272,x+12,280],fill=(124,82,46))
    d.rectangle([112,246,158,258],fill=(220,176,64),outline=(120,86,24)); d.line([114,248,156,248],fill=(250,220,120))
    d.rectangle([72,262,198,266],fill=(214,168,60))                                                # friso dourado
    # em cima do banco: livros, bloco do martelo e copo
    d.rectangle([76,222,96,230],fill=(120,30,34),outline=(30,10,10)); d.rectangle([78,214,94,222],fill=(30,60,120),outline=(10,20,50))
    d.rectangle([172,224,192,230],fill=(214,168,60),outline=(120,86,24)); d.rectangle([176,219,188,224],fill=(150,100,56),outline=(40,24,12))
    d.rectangle([150,220,156,230],fill=(170,210,230),outline=(90,120,140))
def court(bench=True):
    im=Image.new('RGBA',(270,480),(0,0,0,255)); d=ImageDraw.Draw(im); rr=random.Random(7)
    # parede superior de gesso com janelas em arco
    d.rectangle([0,0,270,112],fill=(168,154,126))
    for y in range(0,112,8): d.line([0,y,270,y],fill=(158,144,118))
    for x in (30,84,186,240):
        d.rectangle([x-14,22,x+14,96],fill=(34,44,84),outline=(96,72,48),width=2); d.pieslice([x-14,10,x+14,34],180,360,fill=(34,44,84),outline=(96,72,48),width=2)
        d.line([x,22,x,96],fill=(96,72,48)); d.line([x-14,60,x+14,60],fill=(96,72,48)); d.rectangle([x-12,24,x-3,56],fill=(56,72,128))
    # pilastras caneladas
    for x in (4,60,210,266):
        d.rectangle([x-5,10,x+5,300],fill=(196,184,156),outline=(120,106,80))
        for xx in (x-3,x,x+3): d.line([xx,16,xx,296],fill=(170,158,130))
        d.rectangle([x-8,6,x+8,14],fill=(214,200,166),outline=(120,106,80)); d.rectangle([x-8,296,x+8,304],fill=(214,200,166),outline=(120,106,80))
    # lambri com painéis em relevo
    d.rectangle([0,112,270,300],fill=(66,42,26))
    for x in range(0,270,26):
        d.rectangle([x+3,128,x+23,290],fill=(80,52,32),outline=(40,24,14)); d.rectangle([x+6,132,x+20,170],outline=(104,70,44)); d.rectangle([x+6,176,x+20,284],outline=(104,70,44))
    d.rectangle([0,106,270,116],fill=(124,84,50),outline=(40,24,14)); d.line([0,108,270,108],fill=(170,120,72))
    d.rectangle([0,296,270,306],fill=(124,84,50),outline=(40,24,14))
    # frontão de madeira sobre o assento do juiz + brasão
    d.polygon([(74,120),(196,120),(186,104),(84,104)],fill=(110,72,42),outline=(40,24,14)); d.rectangle([84,96,186,106],fill=(130,88,52),outline=(40,24,14))
    cx=135; d.ellipse([cx-26,36,cx+26,88],fill=(220,178,66),outline=(120,86,24),width=2); d.ellipse([cx-21,41,cx+21,83],outline=(150,110,30))
    d.line([cx,48,cx,78],fill=(110,78,20),width=2); d.line([cx-16,56,cx+16,56],fill=(110,78,20),width=2)
    for sx in (-16,16): d.line([cx+sx,56,cx+sx-5,68],fill=(110,78,20)); d.line([cx+sx,56,cx+sx+5,68],fill=(110,78,20)); d.arc([cx+sx-6,64,cx+sx+6,74],0,180,fill=(110,78,20),width=2)
    d.rectangle([cx-9,78,cx+9,82],fill=(110,78,20))
    for sx in (-34,34):                                                                          # louros
        for i in range(6): y=44+i*7; d.ellipse([cx+sx-3+(i%2)*2*(1 if sx>0 else -1),y,cx+sx+3,y+5],fill=(70,120,60),outline=(30,70,30))
    # bandeiras
    for fx,col in ((22,(40,70,150)),(248,(170,30,40))):
        d.line([fx,60,fx,300],fill=(214,168,60),width=2); d.ellipse([fx-3,56,fx+3,62],fill=(236,200,90))
        d.polygon([(fx-9,72),(fx+9,72),(fx+9,156),(fx,146),(fx-9,156)],fill=col,outline=(20,20,30)); d.line([fx-6,86,fx+6,86],fill=(230,210,120)); d.line([fx-6,92,fx+6,92],fill=(230,210,120))
    # piso: parquet + tapete vermelho central
    for y in range(306,480,12):
        for x in range(0,270,18):
            c=(122,82,50) if ((x//18+y//12)%2==0) else (98,64,38); d.rectangle([x,y,x+17,y+11],fill=c); d.line([x,y,x+17,y],fill=(140,98,62))
    d.polygon([(100,306),(170,306),(210,480),(60,480)],fill=(120,26,34),outline=(70,12,18))
    d.polygon([(106,306),(164,306),(198,480),(72,480)],outline=(214,168,60))
    # balaustrada (grade do público) na frente
    d.rectangle([0,396,270,402],fill=(124,84,50),outline=(40,24,14))
    for x in range(4,270,12): d.rectangle([x,402,x+5,430],fill=(98,64,36),outline=(40,24,14))
    d.rectangle([0,430,270,438],fill=(124,84,50),outline=(40,24,14))
    if bench: draw_bench(d)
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
def post(im):
    d=ImageDraw.Draw(im)
    # lustres de bronze com brilho
    for x in (70,200):
        d.line([x,0,x,22],fill=(70,50,20)); d.arc([x-14,18,x+14,34],0,180,fill=(150,110,40),width=2); d.line([x-14,26,x+14,26],fill=(150,110,40))
        for dx in (-12,-4,4,12): d.rectangle([x+dx-1,20,x+dx+1,25],fill=(255,236,170))
        glow(im,[x-40,6,x+40,70],(255,214,120),46)
    # feixes de luz das janelas sobre o piso
    L=Image.new('RGBA',im.size,(0,0,0,0)); ld=ImageDraw.Draw(L)
    for x in (30,84,186,240): ld.polygon([(x-10,96),(x+10,96),(x+44,400),(x+6,400)],fill=(150,170,230,16))
    im.alpha_composite(L)
    # vinheta suave
    V=Image.new('RGBA',im.size,(0,0,0,0)); vd=ImageDraw.Draw(V)
    for i in range(14): vd.rectangle([i,i,269-i,479-i],outline=(0,0,0,int(5*(14-i))))
    im.alpha_composite(V)
def scene(bench=True):
    im,d=court(bench); post(im); stand(im,8,'REU 1'); stand(im,208,'REU 2'); return im

def scene_juiz(pose=None):
    im=scene(bench=False)
    # cadeira de espaldar alto atrás do juiz
    d=ImageDraw.Draw(im); d.rectangle([92,116,178,250],fill=(70,22,28),outline=(30,10,12),width=2); d.rectangle([98,122,172,244],outline=(120,40,48))
    for y in range(128,240,12): d.line([100,y,170,y],fill=(90,30,36))
    j=(pose or neutro); j=j.resize((int(140*.9),int(200*.9)),Image.NEAREST); im.alpha_composite(j,(135-j.width//2,128))
    d=ImageDraw.Draw(im); draw_bench(d)
    return im
