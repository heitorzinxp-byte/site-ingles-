"""Refeitório da pizzaria (FNAF 1): cenário principal. Três planos de profundidade: fundo (parede, palco), meio (mesas), frente (cadeiras e mesa principal)."""
from cupgfx import *
from props import cupcake_k
from pxfont import pxtext
import functools
def tab3(im,cx,y,s,cloth,items=True,seed=0):
    d=ImageDraw.Draw(im); c=[hx(i) for i in cloth]; w=int(66*s); h=int(15*s); sk=int(46*s)
    d.ellipse([cx-w-6*s,y+sk-4*s,cx+w+6*s,y+sk+16*s],fill=(3,2,6,150))            # sombra no chão
    d.polygon([(cx-w,y),(cx+w,y),(cx+w-5*s,y+sk),(cx-w+5*s,y+sk)],fill=c[1])      # saia da toalha
    for k in range(-3,4): xx=cx+k*w//3.2; d.line([xx,y+h//2,xx+k*s,y+sk-3*s],fill=c[0]); 
    for k in range(-5,6): d.ellipse([cx+k*w/5.5-5*s,y+sk-5*s,cx+k*w/5.5+5*s,y+sk+3*s],fill=c[1],outline=c[0])
    d.ellipse([cx-w,y-h,cx+w,y+h],fill=c[2],outline=c[0]); d.ellipse([cx-w+5*s,y-h+3*s,cx+w-5*s,y+h-3*s],fill=c[1])   # tampo em elipse
    d.arc([cx-w+3,y-h+1,cx+w-3,y+h-1],200,340,fill=hx("#ffffff") if False else c[2],width=2)
def hat3(d,x,y,s,cols):
    return
    d.polygon([(x-5*s,y),(x+5*s,y),(x,y-14*s)],fill=cols[0]); d.line([x-3*s,y-3*s,x+2*s,y-9*s],fill=cols[1],width=max(1,int(s))); d.ellipse([x-2*s,y-16*s,x+2*s,y-12*s],fill=hx("#fff"))
def plate3(d,x,y,s,food=True):
    d.ellipse([x-9*s,y-3*s,x+9*s,y+3*s],fill=hx("#e8e8f0"),outline=hx("#8a8a98"))
    if food: d.pieslice([x-6*s,y-9*s,x+6*s,y+3*s],200,340,fill=hx("#e8a030")); d.point((x-2*s,y-5*s),fill=hx("#c03020"))
def cup3(d,x,y,s,col): d.polygon([(x-3*s,y-9*s),(x+3*s,y-9*s),(x+2*s,y),(x-2*s,y)],fill=col); d.line([x-3*s,y-9*s,x+3*s,y-9*s],fill=hx("#fff"))
def balloon3(d,x,y,s,col,top=70):
    d.line([x,y,x+3*s,top+24*s],fill=hx("#c8c8d0")); 
    d.ellipse([x-10*s+3*s,top-14*s,x+10*s+3*s,top+24*s],fill=col[1],outline=col[0]); d.ellipse([x-5*s+3*s,top-9*s,x+s,top+4*s],fill=col[2])
def chair3(d,x,y,s,flip=1):
    c=[hx("#2a1608"),hx("#5a3818"),hx("#7e5026")]; w=int(18*s); h=int(26*s)
    d.ellipse([x-w-3,y+18*s,x+w+3,y+26*s],fill=(3,2,6,140)); d.rectangle([x-w+2,y,x-w+5,y+22*s],fill=c[0]); d.rectangle([x+w-5,y,x+w-2,y+22*s],fill=c[0])
    d.rounded_rectangle([x-w,y-4*s,x+w,y+5*s],3,fill=c[1],outline=c[0]); d.rounded_rectangle([x-w+2,y-h,x+w-2,y-6*s],3,fill=c[1],outline=c[0]); d.line([x-w+4,y-h+3,x+w-4,y-h+3],fill=c[2])
    for k in (-1,0,1): d.line([x+k*w//2,y-h+4,x+k*w//2,y-8*s],fill=c[0])
def dining(cam=False, skip=()):
    im=Image.new("RGBA",(W,H),(8,6,12,255)); d=ImageDraw.Draw(im)
    # ---- PLANO DE FUNDO: parede de tijolo, ceiling, palco, corredor, cartazes
    bricks(d,0,214,[hx("#1a1424"),hx("#2a2038"),hx("#3a2e4c")],seed=5,w=20,h=10)
    grad(im,0,60,(4,2,8),(26,18,38)); d=ImageDraw.Draw(im); a=np.array(im).astype(float); a[0:214,:,:3]*=np.linspace(.7,1,214)[:,None,None]; im=Image.fromarray(a.astype(np.uint8),"RGBA"); d=ImageDraw.Draw(im)
    box(d,6,70,124,214,[hx("#0c0812"),hx("#1c1426"),hx("#2c2240")]); box(d,10,76,120,168,[hx("#06040a"),hx("#0a0810"),hx("#140e1c")])      # palco
    for x in range(10,120,14): d.polygon([(x,76),(x+14,76),(x+12,168),(x+2,168)],fill=hx("#5e1628") if (x//14)%2==0 else hx("#7e1e34"))
    d.polygon([(10,76),(26,76),(14,130),(10,130)],fill=hx("#8a2038")); d.polygon([(120,76),(104,76),(116,130),(120,130)],fill=hx("#8a2038"))   # cortinas abertas
    d.polygon([(65,94),(70,106),(83,106),(73,114),(77,127),(65,119),(53,127),(57,114),(47,106),(60,106)],fill=hx("#e0b828"),outline=hx("#8a6a08"))
    for sx,sc in ((34,"#4a2e1c"),(66,"#2a1c3a"),(98,"#4a3a10")): d.ellipse([sx-9,136,sx+9,156],fill=hx(sc)); d.rectangle([sx-11,152,sx+11,168],fill=hx(sc))   # silhuetas no palco
    box(d,6,168,124,184,[hx("#2a1c0c"),hx("#4a3018"),hx("#6a4828")]); [d.line([x,168,x,184],fill=hx("#2a1c0c")) for x in range(14,124,16)]
    d.rectangle([128,92,250,108],fill=hx("#1a1220")); [d.rectangle([132+i*14,95,142+i*14,105],fill=[hx("#e04870"),hx("#e8c040"),hx("#38a8e8"),hx("#40d880")][i%4]) for i in range(8)]   # faixa festiva
    pxtext(im,"FESTA!",190,100,1,(255,245,200),None,False)
    box(d,150,112,246,170,[hx("#08060c"),hx("#100c18"),hx("#1c1428")]); d.rectangle([156,118,240,170],fill=hx("#030204")); d.rectangle([186,119,208,126],fill=hx("#0e3a14")); pxtext(im,"SAÍDA",197,122,1,(60,255,100),None,False)   # corredor
    d.rectangle([132,134,146,162],fill=hx("#d8c8a0")); d.rectangle([134,136,144,160],fill=hx("#b02a4a")); d.rectangle([250,120,266,160],fill=hx("#c8b890")); d.rectangle([252,122,264,158],fill=hx("#3a68b0"))   # cartazes
    pennants(d,56,[hx("#c02848"),hx("#2858c0"),hx("#d8b020"),hx("#28a058")]); pennants(d,74,[hx("#2858c0"),hx("#c02848"),hx("#d8b020")])
    # ---- PISO em perspectiva (névoa ao fundo)
    checker(im,214,28,hx("#e8e4ec") if False else hx("#2e2a3a"),hx("#0c0a12"),vp=(135,0),k=1.0); d=ImageDraw.Draw(im)
    # ---- MEIO: mesas do fundo (pequenas e envoltas em névoa) + cadeiras
    for cx in (46,224): tab3(im,cx,236,.55,("#1e1430","#32244a","#4a3868")); d=ImageDraw.Draw(im); hat3(d,cx-22,234,.7,(hx("#e04870"),hx("#fff"))); hat3(d,cx+18,235,.7,(hx("#4890e0"),hx("#fff"))); plate3(d,cx,236,.6)
    for cx in (18,76,196,252): chair3(d,cx,260,.62)
    # lâmpadas de teto com cone de luz
    for lx in (60,135,210): d.line([lx,0,lx,22],fill=hx("#202028")); d.polygon([(lx-9,22),(lx+9,22),(lx+5,30),(lx-5,30)],fill=hx("#4a4a54")); d.ellipse([lx-4,28,lx+4,34],fill=hx("#fff2c0"))
    for lx,rad in ((60,70),(135,110),(210,70)): lamp(im,lx,34,rad,(255,230,150),55)
    d=ImageDraw.Draw(im)
    # ---- FRENTE: mesa principal (grande) com cupcake no centro, e lateral esquerda/direita cortadas
    for cx in (20,250): tab3(im,cx,318,.95,("#2a1a40","#42305e","#5e4880"))
    d=ImageDraw.Draw(im)
    for cx,col in ((16,(hx("#c02848"),hx("#e04870"),hx("#ff90b0"))),(256,(hx("#2858c0"),hx("#4890e0"),hx("#a0d0ff")))): balloon3(d,cx,262,1.0,col,top=214)
    for cx_ in (100,135,170): chair3(d,cx_,243,.8)
    for cx_ in (30,62,208,240): chair3(d,cx_,228,.5)
    if 'main' not in skip: tab3(im,135,262,1.0,("#3a1a1e","#7a2a34","#a8505a"))
    d=ImageDraw.Draw(im)
    if 'main' in skip: pass
    else: hat3(d,78,258,1.1,(hx("#e8c040"),hx("#fff"))); hat3(d,196,260,1.1,(hx("#40a8e8"),hx("#fff"))); plate3(d,100,266,1.1); plate3(d,172,268,1.1); cup3(d,92,258,1.1,hx("#e04040")); cup3(d,184,260,1.1,hx("#4080e0"))
    if 'main' not in skip: d.rectangle([108,246,126,254],fill=hx("#e8e0d0")); d.rectangle([146,248,162,256],fill=hx("#c8402c"))     # caixas de pizza
    if 'main' not in skip: d.ellipse([112,252,138,262],fill=hx("#f4f0f8"),outline=hx("#8a8a98")); d.ellipse([116,254,134,260],fill=hx("#dcd8e8"))           # prato do cupcake
    for cx in (92,178): chair3(d,cx,330,1.05)
    for k in range(40): d.rectangle([(k*47)%W,(214+(k*61)%210),(k*47)%W+2,(214+(k*61)%210)+1],fill=[hx("#e04870"),hx("#e8c040"),hx("#38a8e8"),hx("#40d880")][k%4])   # confete no chão
    # ---- primeiro plano: cadeiras viradas e sombras fortes (profundidade)
    lamp(im,135,260,120,(255,220,150),34); vign(im,130)
    return im
