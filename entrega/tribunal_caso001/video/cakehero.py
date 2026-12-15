import random, math
from PIL import Image, ImageDraw
from pxfont import pxtext
def P(c): return tuple(c)
GOLD=((255,226,120),(236,180,64),(168,112,32),(98,58,16))
PINK=((255,196,214),(247,140,178),(206,86,132),(140,48,92))
CREAM=((255,252,244),(240,224,214),(212,190,186),(170,146,148))
CHOC=((150,92,64),(106,60,40),(70,36,26),(40,18,14))
RED=((255,120,130),(226,34,56),(160,14,36),(96,6,22))
OUT=(52,22,40)
def ell(d,box,fill,outl=OUT): d.ellipse(box,fill=fill,outline=outl)
def tier(s,cx,ytop,w,h,pal,dripcol,seed,sprink=True):
    d=ImageDraw.Draw(s); x0,x1=cx-w//2,cx+w//2; ry=max(4,w//7)
    # corpo
    d.rectangle([x0,ytop,x1,ytop+h],fill=pal[1],outline=OUT)
    ell(d,[x0,ytop+h-ry,x1,ytop+h+ry],pal[1]); d.rectangle([x0+1,ytop+h-ry+1,x1-1,ytop+h],fill=pal[1])
    # volume: luz à esquerda, sombra à direita (faixas pixel)
    d.rectangle([x0+1,ytop+1,x0+3,ytop+h],fill=pal[0]); d.rectangle([x0+4,ytop+1,x0+5,ytop+h],fill=tuple((a+b)//2 for a,b in zip(pal[0],pal[1])))
    d.rectangle([x1-5,ytop+1,x1-1,ytop+h],fill=pal[2]); d.rectangle([x1-2,ytop+1,x1-1,ytop+h],fill=pal[3])
    ell(d,[x0,ytop-ry,x1,ytop+ry],pal[0]); d.arc([x0,ytop-ry,x1,ytop+ry],0,180,fill=OUT)
    ell(d,[x0+3,ytop-ry+2,x1-3,ytop+ry-2],tuple((a+b)//2 for a,b in zip(pal[0],CREAM[0])),outl=pal[1])
    rr=random.Random(seed)
    # cobertura escorrendo (drips) na borda superior
    x=x0+3
    while x<x1-3:
        L=rr.choice((4,7,10,5,8)); wd=rr.choice((3,4)); 
        d.rectangle([x,ytop+ry-2,x+wd,ytop+ry-2+L],fill=dripcol[1]); d.ellipse([x-1,ytop+ry-2+L-2,x+wd+1,ytop+ry-2+L+2],fill=dripcol[1])
        d.line([x+1,ytop+ry-1,x+1,ytop+ry-2+L-1],fill=dripcol[0]); x+=wd+rr.choice((3,4,6))
    ell(d,[x0,ytop-ry,x1,ytop+ry],dripcol[1]); ell(d,[x0+2,ytop-ry+1,x1-2,ytop+ry-1],dripcol[0],outl=dripcol[2])
    # granulado
    if sprink:
        for _ in range(w//3):
            px=rr.randint(x0+5,x1-6); py=rr.randint(ytop+ry+10,ytop+h-ry-2) if h>ry+14 else ytop+h-3
            d.line([px,py,px+1,py],fill=rr.choice(((255,214,64),(90,200,255),(120,240,150),(255,90,110))))
    # rosetas na base
    for px in range(x0+2,x1,6):
        ell(d,[px-3,ytop+h-1,px+3,ytop+h+ry//2+1],CREAM[0],outl=CREAM[2]); d.point([px-1,ytop+h],fill=(255,255,255))
def build(seed=3):
    s=Image.new('RGBA',(104,124),(0,0,0,0)); d=ImageDraw.Draw(s); cx=52
    # pedestal dourado
    ell(d,[10,106,94,121],GOLD[2]); ell(d,[8,102,96,116],GOLD[1]); d.arc([8,102,96,116],200,340,fill=GOLD[0]); d.ellipse([14,104,90,112],fill=GOLD[0],outline=GOLD[2])
    # camadas
    tier(s,cx,66,78,34,PINK,CHOC,seed)                  # base rosa com cobertura de chocolate
    tier(s,cx,40,56,24,CREAM,PINK,seed+1,sprink=False)  # meio creme com cobertura rosa
    tier(s,cx,18,36,17,PINK,CREAM,seed+2)               # topo
    # faixa/laço no meio e nome em glacê
    d=ImageDraw.Draw(s); d.rectangle([cx-27,52,cx+27,56],fill=RED[1],outline=OUT); d.line([cx-27,53,cx+27,53],fill=RED[0]); 
    pxtext(s,'FREDDY',cx,89,1,CHOC[2],out=CREAM[0])
    # morangos em volta do meio
    for px in (cx-20,cx-9,cx+2,cx+13,cx+23):
        d.polygon([(px-4,46),(px+4,46),(px,53)],fill=RED[1],outline=RED[3]); d.point([px-2,47],fill=RED[0]); d.rectangle([px-2,44,px+2,46],fill=(60,160,80)); 
    # cereja no topo + velas
    d.ellipse([cx-7,6,cx+5,17],fill=RED[1],outline=RED[3]); d.ellipse([cx-5,8,cx-2,11],fill=(255,190,196)); d.line([cx-1,6,cx+5,0],fill=(70,130,60),width=1)
    for i,px in enumerate((cx-15,cx+11)):
        d.rectangle([px,4,px+3,18],fill=(120,190,255) if i==0 else (255,226,120),outline=OUT); 
        for yy in range(6,18,4): d.line([px+1,yy,px+3,yy+2],fill=CREAM[0])
        d.line([px+1,3,px+1,4],fill=(40,20,10))
    return s
def flame(t,seed):
    f=Image.new('RGBA',(8,12),(0,0,0,0)); d=ImageDraw.Draw(f); h=int(5+1.6*math.sin(t*14+seed)); sw=int(math.sin(t*9+seed*2)*1)
    d.polygon([(4+sw,12-h-3),(7,12-1),(1,12-1)],fill=(255,140,40)); d.polygon([(4+sw,12-h),(6,12-1),(2,12-1)],fill=(255,214,80)); d.point([(4,11)],fill=(255,255,230)); return f
