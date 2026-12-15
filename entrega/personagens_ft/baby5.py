"""Circus Baby v3 — proporções 'boneca gordinha' como nas referências: cabeça larga (≈ largura do peito), pernas/coxas grossas, mãos grandes, saia em sino de babados,
corpete abaulado com babados, oval laranja com ventilação, juntas prateadas, sapatos grandes. Volume por sombreamento de 3 tons (base/luz/sombra) em cada forma."""
import math,numpy as np
from PIL import Image,ImageDraw
CW,CH=250,400; CX=125
def sh(c,k): return tuple(int(np.clip(v+(255-v)*k if k>0 else v*(1+k),0,255)) for v in c)
WH=(244,238,244); GR=(172,168,186); RD=(210,58,34); OR=(246,140,30); SIL=(214,218,230); DK=(40,32,52); GRN=(126,158,112); BLU=(96,102,208); GOLD=(244,196,64); PINK=(204,54,64)
def ell3(d,x,y,rx,ry,c,hi=.30,lo=-.26):                      # esfera/elipse com 3 tons (luz de cima-esquerda)
    d.ellipse([x-rx,y-ry,x+rx,y+ry],fill=sh(c,lo)); d.ellipse([x-rx,y-ry,x+rx-max(1,rx*.18),y+ry-max(1,ry*.18)],fill=c)
    d.ellipse([x-rx*.7,y-ry*.75,x+rx*.1,y-ry*.05],fill=sh(c,hi*.55)); d.ellipse([x-rx*.55,y-ry*.65,x-rx*.1,y-ry*.3],fill=sh(c,hi))
def cap3(d,p,q,r,c,hi=.28,lo=-.24):
    n=max(2,int(math.hypot(q[0]-p[0],q[1]-p[1])/1.2))
    for i in range(n+1): t=i/n; x=p[0]+(q[0]-p[0])*t; y=p[1]+(q[1]-p[1])*t; d.ellipse([x-r,y-r,x+r,y+r],fill=sh(c,lo))
    for i in range(n+1): t=i/n; x=p[0]+(q[0]-p[0])*t; y=p[1]+(q[1]-p[1])*t; d.ellipse([x-r+1,y-r+1,x+r-2,y+r-2],fill=c)
    for i in range(n+1): t=i/n; x=p[0]+(q[0]-p[0])*t; y=p[1]+(q[1]-p[1])*t; d.ellipse([x-r*.55,y-r*.7,x-r*.05,y-r*.1],fill=sh(c,hi))
def bez(P,t): u=1-t; return (u**3*P[0][0]+3*u*u*t*P[1][0]+3*u*t*t*P[2][0]+t**3*P[3][0], u**3*P[0][1]+3*u*u*t*P[1][1]+3*u*t*t*P[2][1]+t**3*P[3][1])
def pigtail(d,s):
    P=[(CX+s*34,50),(CX+s*74,0),(CX+s*118,26),(CX+s*100,84)]
    pts=[bez(P,i/80.0) for i in range(81)]
    for i,(x,y) in enumerate(pts): r=21-13*(i/80.0)**1.25; d.ellipse([x-r,y-r,x+r,y+r],fill=sh(RD,-.30))
    for i,(x,y) in enumerate(pts): r=21-13*(i/80.0)**1.25; d.ellipse([x-r+1,y-r+1,x+r-3,y+r-3],fill=RD)
    for i,(x,y) in enumerate(pts):
        if i%2==0: r=21-13*(i/80.0)**1.25; d.ellipse([x-r*.55-1,y-r*.75,x+r*.05,y-r*.05],fill=sh(RD,.30))
    for t in (.30,.62):                                                       # cortes/segmentos do cabelo
        x,y=pts[int(t*80)]; r=21-13*t**1.25; d.line([x-s*r*.8,y-r*.9,x+s*r*.8,y+r*.9],fill=DK,width=2)
def head(d):
    hy=84
    d.ellipse([CX-52,hy-46,CX+52,hy+44],fill=sh(WH,-.2)); d.ellipse([CX-52,hy-46,CX+49,hy+40],fill=WH); d.ellipse([CX-44,hy-40,CX-8,hy-8],fill=(255,255,255))
    for sd in (-1,1): d.ellipse([CX+sd*52-5,hy-8,CX+sd*52+5,hy+10],fill=BLU,outline=DK)                         # encaixes azuis
    # cabelo (duas metades) com franja ondulada
    d.pieslice([CX-54,hy-52,CX+54,hy+2],180,360,fill=sh(RD,-.30)); d.pieslice([CX-54,hy-52,CX+51,hy-1],180,360,fill=RD)
    for i in range(9): x=CX-50+i*12.5; d.pieslice([x-7,hy-34,x+7,hy-16],0,180,fill=RD)
    d.pieslice([CX-44,hy-48,CX-6,hy-20],200,300,fill=sh(RD,.32)); d.pieslice([CX+4,hy-48,CX+42,hy-20],240,330,fill=sh(RD,.18))
    d.line([CX,hy-52,CX,hy-14],fill=DK,width=2)
    d.line([CX,hy-8,CX,hy+42],fill=DK,width=2)                                                                 # divisão central do rosto
    for sd in (-1,1):                                                                                          # costuras da máscara (como na referência)
        d.line([CX+sd*3,hy-6,CX+sd*20,hy-20],fill=DK); d.line([CX+sd*40,hy-8,CX+sd*52,hy-14],fill=DK,width=2)
        d.arc([CX+sd*8-18,hy+16,CX+sd*8+34,hy+60],(0 if sd>0 else 90),(90 if sd>0 else 180),fill=DK); d.line([CX+sd*50,hy+6,CX+sd*53,hy+22],fill=DK)
    d.pieslice([CX-48,hy-30,CX+54,hy+48],330,110,fill=sh(WH,-.10))                                             # sombra no lado inferior-direito do rosto
    d.arc([CX-50,hy-30,CX+50,hy+36],0,180,fill=(150,144,160))                                                  # linha da mandíbula
    for sd in (-1,1):
        ex=CX+sd*22; d.rounded_rectangle([ex-17,hy-12,ex+17,hy+22],12,fill=(232,230,240),outline=DK,width=2)    # órbita escura
        d.ellipse([ex-13,hy-9,ex+13,hy+19],fill=(246,248,244),outline=DK); d.ellipse([ex-11,hy-7,ex+11,hy+17],fill=sh(GRN,-.38)); d.ellipse([ex-10,hy-6,ex+10,hy+16],fill=GRN); d.pieslice([ex-13,hy-9,ex+13,hy+19],200,340,fill=sh(WH,-.35))
        d.ellipse([ex-3,hy+2,ex+3,hy+8],fill=(22,34,26)); d.ellipse([ex-7,hy-4,ex-2,hy+1],fill=(238,252,230)); d.ellipse([ex+3,hy+10,ex+6,hy+13],fill=(190,220,180))
        for k in range(4): a_=math.radians(215+k*34); d.line([ex+math.cos(a_)*15,hy+5+math.sin(a_)*14,ex+math.cos(a_)*20,hy+5+math.sin(a_)*19],fill=DK,width=1)   # cílios
        d.arc([ex-15,hy-24,ex+15,hy-10],205,335,fill=BLU,width=2)                                               # sobrancelha azul
        ell3(d,CX+sd*37,hy+24,14,12,PINK,.38,-.3); d.ellipse([CX+sd*38-9,hy+14,CX+sd*38-4,hy+19],fill=(255,170,176))   # bochechas com brilho
    ell3(d,CX,hy+20,6,5,(214,86,94),.3,-.3)                                                                    # nariz
    pts=[(CX+t,hy+31+6*(1-(t/24.0)**2)) for t in range(-24,25,2)]
    d.line(pts,fill=DK,width=2)                                                         # linha do sorriso
    for (x,y) in pts[3:-3:2]: d.rectangle([x-1,y+1,x+1,y+4],fill=(250,248,250))         # dentinhos pequenos
    d.line([(x,y+5) for x,y in pts[3:-3]],fill=(120,60,70))                             # lábio inferior sutil
def body(d):
    d.rectangle([CX-5,244,CX+5,304],fill=(60,54,76))                                                          # vão escuro entre as pernas
    # pernas grossas
    for sd in (-1,1):
        lx=CX+sd*36
        cap3(d,(lx,244),(lx,280),22,WH); d.rounded_rectangle([lx-(18 if sd>0 else 4),236,lx+(4 if sd>0 else 18)-(0),282],10,fill=GR)         # placa cinza na face interna
        d.rounded_rectangle([lx-20,284,lx+20,306],10,fill=WH,outline=DK,width=2); ell3(d,lx,298,9,9,SIL); ell3(d,lx,298,5,5,(120,124,140),.4,-.2)  # joelho: capa branca + bola
        cap3(d,(lx,312),(lx,336),18,WH); d.rounded_rectangle([lx-14,312,lx+14,338],8,fill=GR); d.arc([lx-12,316,lx+12,338],270,90,fill=WH,width=3)   # canela com painel em S
        d.polygon([(lx-24,338),(lx+24,338),(lx+30,376),(lx-30,376)],fill=sh(RD,-.28)); d.polygon([(lx-23,338),(lx+22,338),(lx+27,372),(lx-29,372)],fill=RD)
        d.polygon([(lx-12,356),(lx+12,356),(lx+27,372),(lx-29,372)],fill=WH); ell3(d,lx,344,8,8,GOLD,.45,-.3)
    # quadril/saia em sino de babados (3 camadas), cada uma com borda ondulada e sombra sob a anterior
    for k,(y0,wt,wb,c) in enumerate(((194,48,76,RD),(206,60,94,sh(RD,.10)),(220,70,106,RD))):
        n=44; edge=[(CX+wb*math.cos(math.pi*i/n)*1.0, y0+16+8*math.sin(math.pi*i/n)**0.7+5*abs(math.sin(i*math.pi/(n/7.0)))) for i in range(n+1)]
        top=[(CX+wt*math.cos(math.pi*i/n), y0-2-2*math.sin(math.pi*i/n)) for i in range(n+1)]
        d.polygon(top+edge[::-1],fill=sh(c,-.30)); d.polygon([(x-1,y) for x,y in top]+[(x-2,y-2) for x,y in edge[::-1]],fill=c)
        for i in range(5,n-4,2):
            x0,y0e=edge[i]; d.line([x0,y0+2,x0+(x0-CX)*.03,y0e-3],fill=sh(c,-.34)); 
        for i in range(0,n,4): d.line([edge[i][0]-3,y0+5,edge[i][0]-5,edge[i][1]-5],fill=sh(c,.30))
        d.arc([CX-wt,y0-8,CX+wt,y0+6],200,340,fill=sh(c,.38),width=2)
    # tronco: barriga branca, corpete laranja-avermelhado abaulado, oval laranja com ventilador
    d.rounded_rectangle([CX-40,164,CX+40,206],12,fill=WH); d.rounded_rectangle([CX-40,164,CX+40,206],12,outline=DK,width=2)
    d.rounded_rectangle([CX-50,122,CX+50,172],20,fill=sh(RD,-.28)); d.rounded_rectangle([CX-50,122,CX+46,168],20,fill=RD); d.ellipse([CX-42,126,CX-4,148],fill=sh(RD,.28)); d.ellipse([CX+6,128,CX+40,146],fill=sh(RD,.14))
    for (x,y,L) in ((CX-30,150,12),(CX+14,136,14),(CX+28,156,10),(CX-6,160,12)): d.line([x,y,x+L,y+4],fill=sh(RD,-.35)); d.line([x+3,y+2,x+L-2,y-3],fill=sh(RD,-.35))
    d.polygon([(CX-30,122),(CX,138),(CX+30,122),(CX+22,116),(CX,124),(CX-22,116)],fill=WH)               # gola branca
    d.ellipse([CX-24,160,CX+24,214],fill=sh(OR,-.25)); d.ellipse([CX-24,160,CX+21,211],fill=OR); d.ellipse([CX-16,166,CX-2,180],fill=sh(OR,.4))
    ell3(d,CX,190,13,13,(110,112,128),.35,-.2); d.ellipse([CX-10,180,CX+10,200],fill=(60,62,74))
    for a in (0,90,180,270): d.line([CX,190,CX+9*math.cos(math.radians(a)),190+9*math.sin(math.radians(a))],fill=(176,178,192),width=4)
    d.ellipse([CX-3,187,CX+3,193],fill=(100,102,118))
    # babados nos ombros
    for sd in (-1,1):
        for k,(dx,dy,rx,ry) in enumerate(((46,124,22,9),(54,133,19,8))):
            x=CX+sd*dx; d.ellipse([x-rx,dy-ry,x+rx,dy+ry],fill=sh(RD,-.28)); d.ellipse([x-rx+1,dy-ry,x+rx-2,dy+ry-2],fill=sh(RD,.12*(k%2)))
            d.arc([x-rx,dy-ry,x+rx,dy+ry],200,340,fill=sh(RD,.35),width=2)
def arm(d,sd):
    sx=CX+sd*60; ell3(d,sx,156,19,19,WH,.35,-.25)                                                           # ombro esférico
    ex=sx+sd*12; ey=196; cap3(d,(sx,162),(ex,ey-4),13,GR); cap3(d,(sx-sd*2,162),(ex-sd*2,ey-10),10,WH)      # braço (placa cinza + branco)
    ell3(d,ex,ey,13,13,WH,.35,-.25); d.arc([ex-13,ey-13,ex+13,ey+13],0,360,fill=DK)                         # cotovelo
    hx=ex+sd*12; hy=232; cap3(d,(ex,ey+8),(hx-sd*2,hy-10),11,WH); d.rounded_rectangle([min(ex,hx)-6,ey+16,max(ex,hx)+6,ey+30],5,fill=GR)
    ell3(d,hx,hy,14,12,WH,.3,-.25)                                                                          # palma
    if sd<0:                                                                                                # mão aberta (dedos grossos para baixo, polegar para fora)
        for ang in (-28,-9,10,28):
            a_=math.radians(ang); p=(hx+math.sin(a_)*8,hy+8)
            for seg in range(2):
                q=(p[0]+math.sin(a_)*10,p[1]+math.cos(a_)*10); cap3(d,p,q,4.4,WH); p=q
            ell3(d,hx+math.sin(a_)*6,hy+7,3.2,3.2,SIL,.4,-.1)
        cap3(d,(hx+12,hy-2),(hx+22,hy+10),4.8,WH); ell3(d,hx+12,hy-2,3.4,3.4,SIL,.4,-.1); ell3(d,hx+22,hy+10,3,3,WH)
    else:                                                                                                   # punho: nós prateados em cima, dedos dobrados
        for ox in (-9,-3,3,9): cap3(d,(hx+ox,hy+2),(hx+ox*.85,hy+16),4.8,WH); ell3(d,hx+ox,hy+4,3.4,3.4,SIL,.4,-.1)
        cap3(d,(hx-13,hy-1),(hx-8,hy+11),4.8,WH)
def pins(d):
    for (x,y,dx,dy) in ((CX-98,112,-12,-6),(CX+100,110,12,-6),(CX-86,252,-14,2),(CX+88,252,14,2),(CX-84,340,-14,4),(CX+84,340,14,4)):
        d.line([x,y,x+dx,y+dy],fill=(150,150,166),width=2); d.ellipse([x+dx-3,y+dy-3,x+dx+3,y+dy+3],fill=BLU)
def render():
    im=Image.new('RGBA',(CW,CH+12),(0,0,0,0)); d=ImageDraw.Draw(im)
    for sg in (-1,1): pigtail(d,sg)
    bl=Image.new('RGBA',(CW,CH),(0,0,0,0)); bd=ImageDraw.Draw(bl); pins(bd); body(bd)
    for sg in (-1,1): arm(bd,sg)
    im.alpha_composite(bl,(0,12))
    d=ImageDraw.Draw(im)                                                                  # pescoço mecânico com anéis, sobre a gola
    d.rounded_rectangle([CX-9,122,CX+9,142],4,fill=(86,80,102)); d.rounded_rectangle([CX-9,122,CX+5,142],4,fill=(112,106,128))
    for y in (128,133,138): d.line([CX-9,y,CX+9,y],fill=(48,42,60))
    hl=Image.new('RGBA',(CW,CH+12),(0,0,0,0)); head(ImageDraw.Draw(hl)); im.alpha_composite(hl)
    return im
def crackle(im,seed=5):
    import random; rr=random.Random(seed); a=np.array(im); r,g,b,al=[a[...,i].astype(int) for i in range(4)]
    red=(al>0)&(r>g+70)&(r>b+70)&(r>120); out=im.copy(); dd=ImageDraw.Draw(out); H_,W_=red.shape
    for _ in range(int(red.sum()/26)):
        x=rr.randrange(W_); y=rr.randrange(H_)
        if not red[y,x]: continue
        L=rr.randint(2,5); dx=rr.choice((-1,1))*rr.randint(1,3); dy=rr.choice((-1,0,1))
        x2=min(W_-1,max(0,x+dx*L//2)); y2=min(H_-1,max(0,y+dy*L//2))
        if red[y2,x2]: dd.line([x,y,x2,y2],fill=(max(0,int(r[y,x]*.62)),int(g[y,x]*.5),int(b[y,x]*.5),255))
    return out
if __name__=='__main__':
    b=crackle(render()); bb=b.getbbox(); b=b.crop(bb); big=b.resize((b.width*2,b.height*2),Image.NEAREST)
    import enhance as EN; e=EN.enhance(EN.pad(big),'foxy'); S=Image.new('RGBA',e.size,(26,20,40,255)); S.alpha_composite(e); S.convert('RGB').save('baby5_prev.png'); big.save('baby5_raw.png'); print(e.size)
