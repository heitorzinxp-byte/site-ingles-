"""Circus Baby v2 — refeita a partir da imagem de referência: boneca robô de porcelana, duas maria-chiquinhas em chifre, rosto segmentado, bochechas vermelhas,
corpete laranja-avermelhado com babados nos ombros, oval laranja com ventilação no abdômen, saia em babados, juntas prateadas e sapatos vermelhos com bola dourada."""
import math,numpy as np
from PIL import Image,ImageDraw
CW,CH=210,392; CX=105
WH=(246,240,242); WH_S=(214,208,224); GR=(176,172,188); GR_D=(128,124,142); DK=(44,38,56)
RD=(206,62,34); RD_D=(150,36,26); RD_L=(244,116,64); OR=(244,138,30); OR_L=(255,188,80)
GRN=(120,150,110); GRN_D=(50,76,58); BLU=(104,110,214); SIL=(210,214,226); GOLD=(240,192,60)
def ell(d,x,y,rx,ry,f,o=None): d.ellipse([x-rx,y-ry,x+rx,y+ry],fill=f,outline=o)
def cap(d,p,q,r,f):
    n=max(2,int(math.hypot(q[0]-p[0],q[1]-p[1])/1.5))
    for i in range(n+1): t=i/n; ell(d,p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,r,r,f)
def bez(p0,p1,p2,p3,t): u=1-t; return (u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0], u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1])
def pigtail(d,side):
    s=side; P=[(CX+s*30,56),(CX+s*62,14),(CX+s*98,28),(CX+s*84,82)]            # sobe, curva para fora e volta como chifre
    for i in range(61):
        t=i/60.0; x,y=bez(*P,t); r=18-10*t**1.3; ell(d,x,y,r,r,RD_D if t<.1 else RD)
    for i in range(0,61,1):
        t=i/60.0; x,y=bez(*P,t); r=18-10*t**1.3; ell(d,x-1.5,y-2,max(1,r*.45),max(1,r*.4),RD_L) if i%2==0 else None
    for t in (.32,.58):                                                         # faixas pretas do cabelo
        x,y=bez(*P,t); r=15-9*t**1.3; d.line([x-r*.7,y-r*.7,x+r*.7,y+r*.7],fill=DK,width=2) if s>0 else d.line([x+r*.7,y-r*.7,x-r*.7,y+r*.7],fill=DK,width=2)
    x,y=bez(*P,1.0); ell(d,x,y,3,3,RD_D)
def head(d):
    hy=82
    ell(d,CX,hy,36,34,WH); ell(d,CX-10,hy-14,18,10,(255,255,255))                       # rosto de porcelana + brilho
    d.pieslice([CX-30,hy-6,CX+36,hy+40],20,160,fill=WH_S)                               # sombra embaixo
    for sd in (-1,1): ell(d,CX+sd*37,hy+2,4,7,BLU,DK)                                  # encaixes azuis nas laterais
    # franja/boné de cabelo vermelho com divisão
    d.pieslice([CX-38,hy-42,CX+38,hy+4],180,360,fill=RD); d.polygon([(CX-38,hy-18),(CX-36,hy-8),(CX-24,hy-12),(CX-10,hy-6),(CX,hy-12),(CX+10,hy-6),(CX+24,hy-12),(CX+36,hy-8),(CX+38,hy-18)],fill=RD)
    d.line([CX,hy-40,CX,hy-10],fill=DK,width=2)
    for i in range(7): d.arc([CX-34+i*3,hy-42,CX+34-i*3,hy-6],205+i*2,335-i*2,fill=RD_L if i%2==0 else RD_D)
    # linhas de painel e órbitas
    d.line([CX,hy-8,CX,hy+36],fill=DK,width=2)
    for sd in (-1,1):
        ex=CX+sd*16; d.rounded_rectangle([ex-12,hy-7,ex+12,hy+11],8,fill=(236,232,240),outline=DK,width=2)
        ell(d,ex,hy+2,8,8,GRN_D); ell(d,ex,hy+2,6,6,GRN); ell(d,ex,hy+3,3,3,(22,34,26)); d.point((ex-2,hy),fill=(255,255,255)); d.point((ex+1,hy+1),fill=(220,240,210))
        d.arc([ex-12,hy-9,ex+12,hy+8],200,340,fill=DK,width=2); d.line([ex-11,hy-3,ex-14,hy-6],fill=DK); d.line([ex+11,hy-3,ex+14,hy-6],fill=DK)    # cílios
        d.line([ex-9,hy-13,ex+8,hy-15],fill=BLU,width=2)                                                                                              # sobrancelha azulada
        ell(d,CX+sd*26,hy+20,11,9,(196,52,64),(120,24,40)); ell(d,CX+sd*28,hy+17,4,3,(255,130,140))                                                   # bochechas vermelhas
    ell(d,CX,hy+14,5,4,(212,84,92),(130,40,50)); d.point((CX-1,hy+13),fill=(255,170,170))                                                           # nariz
    d.rounded_rectangle([CX-18,hy+24,CX+18,hy+32],4,fill=DK); d.rectangle([CX-16,hy+25,CX+16,hy+29],fill=(250,248,250))                              # sorriso com dentes
    for x in range(CX-14,CX+16,3): d.line([x,hy+25,x,hy+29],fill=(200,196,206))
    d.arc([CX-20,hy+18,CX+20,hy+36],20,160,fill=DK,width=2)
    d.rectangle([CX-8,hy+34,CX+8,hy+40],fill=DK)                                                                                                     # pescoço
def torso(d):
    d.polygon([(CX-30,128),(CX+30,128),(CX+34,170),(CX-34,170)],fill=WH_S)             # barriga branca
    # corpete laranja-avermelhado (peitoral abaulado) com rachaduras
    d.rounded_rectangle([CX-40,114,CX+40,164],14,fill=RD); d.rounded_rectangle([CX-36,116,CX+8,138],10,fill=RD_L)
    for (x,y,L) in ((CX-26,140,10),(CX+10,126,12),(CX+24,148,9),(CX-4,152,10)): d.line([x,y,x+L,y+4],fill=RD_D); d.line([x+3,y+2,x+L-3,y-3],fill=RD_D)
    d.polygon([(CX-26,114),(CX,126),(CX+26,114),(CX+18,110),(CX,118),(CX-18,110)],fill=WH)       # gola branca em V
    ell(d,CX,172,22,30,OR); ell(d,CX-6,160,10,10,OR_L); d.line([CX-12,184,CX+10,166],fill=(200,96,20))   # oval laranja do abdômen
    ell(d,CX,178,12,12,GR_D,DK); ell(d,CX,178,9,9,GR)
    for a in (0,90,180,270): cap(d,(CX,178),(CX+8*math.cos(math.radians(a)),178+8*math.sin(math.radians(a))),2,DK)
    ell(d,CX,178,3,3,WH_S)
    # babados nos ombros
    for sd in (-1,1):
        sx=CX+sd*44
        for k,(dy,rr) in enumerate(((112,14),(120,12),(128,10))): ell(d,sx+sd*(2-k),dy,rr,7,RD if k%2==0 else RD_L); d.arc([sx-rr+sd*(2-k),dy-7,sx+rr+sd*(2-k),dy+7],0,180,fill=RD_D)
def skirt(d):
    for k,(y0,wt,wb,col,hl) in enumerate(((192,46,76,RD,RD_L),(204,64,96,RD_L,(255,150,90)),(218,78,112,RD,RD_L))):
        ptsL=[];ptsR=[]
        n=40; pts=[(CX-wt,y0),(CX+wt,y0)]
        edge=[(CX+wb-(2*wb)*i/n, y0+26+4*math.sin(i*math.pi*(n/6.0)/ (n/6.0) *0.5*(2*math.pi/ (n/ (n/8.0))) /8.0*8)) for i in range(n+1)]
        edge=[(CX+wb-(2*wb)*i/n, y0+24+5*abs(math.sin(i*math.pi/ (n/7.0)))) for i in range(n+1)]
        d.polygon(pts+edge,fill=col)
        for i in range(0,n,2): d.line([edge[i][0],y0+4,edge[i][0],edge[i][1]-2],fill=RD_D) if i%4==0 else None
        d.line([CX-wt+4,y0+1,CX+wt-4,y0+1],fill=RD_D if k else hl)
        for i in range(n+1): d.point(edge[i],fill=RD_D)
def arm(d,sd):
    sx=CX+sd*50; ell(d,sx,128,15,15,WH); ell(d,sx-sd*3,124,6,5,(255,255,255))                       # ombro
    ex=sx+sd*14; ey=170; cap(d,(sx,134),(ex,ey),9,WH); d.polygon([(sx+sd*4,140),(sx+sd*14,150),(ex+sd*3,164),(ex-sd*6,156)],fill=GR)  # braço com placa cinza
    ell(d,ex,ey,10,10,SIL,DK); ell(d,ex-sd*2,ey-2,3,3,(255,255,255))                                # cotovelo prateado
    hx=ex+sd*14; hy=212; cap(d,(ex,ey+4),(hx,hy-6),8,WH); d.rounded_rectangle([min(ex,hx)-3,ey+14,max(ex,hx)+3,ey+28],4,fill=GR)
    ell(d,hx,hy,10,8,WH,DK)                                                                  # palma
    if sd<0:                                                                                 # mão aberta: dedos em leque, 3 falanges com juntas prateadas
        for ang in (-34,-14,6,24):
            a_=math.radians(ang); p=(hx+math.sin(a_)*6,hy+5)
            for seg in range(3):
                q=(p[0]+math.sin(a_)*7,p[1]+math.cos(a_)*7); cap(d,p,q,3.2,WH); ell(d,p[0],p[1],2.6,2.6,SIL); p=q
        cap(d,(hx+8,hy-2),(hx+16,hy+8),3.4,WH); ell(d,hx+8,hy-2,2.6,2.6,SIL)               # polegar
    else:                                                                                    # mão fechada: nós prateados e dedos dobrados
        for i,ox in enumerate((-7,-2.5,2,6.5)): cap(d,(hx+ox,hy+1),(hx+ox*0.8,hy+12),3.4,WH); ell(d,hx+ox,hy+3,2.7,2.7,SIL); ell(d,hx+ox*0.8,hy+12,2.4,2.4,WH_S)
        cap(d,(hx-9,hy-1),(hx-5,hy+8),3.4,WH); ell(d,hx-9,hy-1,2.6,2.6,SIL)
def leg(d,sd):
    lx=CX+sd*24
    cap(d,(lx,236),(lx+sd*2,294),15,WH); d.rounded_rectangle([lx-12+(sd>0)*2,240,lx+12-(sd<0)*2,276],8,fill=GR); ell(d,lx-4,248,4,6,(236,234,240))
    ell(d,lx+sd*2,306,16,13,WH,DK); ell(d,lx+sd*2,306,7,7,SIL,DK); ell(d,lx+sd*2-2,304,2,2,(255,255,255))   # joelho com tampa
    cap(d,(lx+sd*2,314),(lx+sd*3,346),13,WH); d.rounded_rectangle([lx-8+sd*3,322,lx+8+sd*3,346],6,fill=GR)
    d.arc([lx-8+sd*3,322,lx+8+sd*3,346],270,90,fill=WH_S)
    # sapato vermelho com bico branco e bola dourada
    d.polygon([(lx-18+sd*2,348),(lx+18+sd*2,348),(lx+22+sd*2,372),(lx-22+sd*2,372)],fill=RD); d.polygon([(lx-8+sd*2,360),(lx+8+sd*2,360),(lx+20+sd*2,372),(lx-20+sd*2,372)],fill=WH)
    ell(d,lx+sd*2,352,6,6,GOLD,(150,100,20)); ell(d,lx+sd*2-2,350,2,2,(255,240,170)); d.rectangle([lx-22+sd*2,370,lx+22+sd*2,374],fill=RD_D)
def pins(d):
    for (x,y,dx,dy) in ((CX-84,118,-10,-4),(CX+86,116,10,-4),(CX-62,238,-12,2),(CX+66,238,12,2),(CX-70,320,-12,4),(CX+72,322,12,4)):
        d.line([x,y,x+dx,y+dy],fill=GR_D); ell(d,x+dx,y+dy,2,2,BLU)
def render():
    im=Image.new('RGBA',(CW,CH),(0,0,0,0)); d=ImageDraw.Draw(im)
    pins(d)
    for sd in (-1,1): pigtail(d,sd)
    for sd in (-1,1): leg(d,sd)
    d.polygon([(CX-50,200),(CX+50,200),(CX+46,236),(CX-46,236)],fill=WH_S)                    # quadril
    torso(d); skirt(d)
    for sd in (-1,1): arm(d,sd)
    hl=Image.new('RGBA',(CW,CH),(0,0,0,0)); head(ImageDraw.Draw(hl)); bb=hl.getbbox(); hc=hl.crop(bb); hc=hc.resize((int(hc.width*1.22),int(hc.height*1.22)),Image.NEAREST)
    im.alpha_composite(hc,(CX-hc.width//2,bb[3]-hc.height+4))
    a=np.array(im).astype(float); al=a[...,3]>0
    xs=np.linspace(-1,1,CW)[None,:]; k=-.12*xs; a[...,:3]=np.where(k[...,None]>0,a[...,:3]*(1-k[...,None]),a[...,:3]+(255-a[...,:3])*(-k[...,None]))
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
if __name__=='__main__':
    b=render(); bb=b.getbbox(); b=b.crop(bb); big=b.resize((b.width*2,b.height*2),Image.NEAREST)
    import enhance as EN; e=EN.enhance(EN.pad(big),'foxy'); S=Image.new('RGBA',(e.width,e.height),(26,20,40,255)); S.alpha_composite(e); S.convert('RGB').save('baby2_prev.png'); big.save('baby2_raw.png'); print(e.size)
