"""Funtime Foxy e Ballora no método do canal (ver animacao_modelo/ff/chars_ff.py): formas simples em 3 tons,
tela 2x, LANCZOS + alfa binário + contorno. Helpers SE/SR/part/limb/finish seguem o idioma dos arquivos do canal."""
import math
from PIL import Image, ImageDraw, ImageFilter
OL=(18,10,8,255); INK="#0e070e"
def part(d,box,pal,r=None,ell=False,o=4):
    x0,y0,x1,y1=box; f=(lambda bb,c:d.ellipse(bb,fill=c)) if ell else (lambda bb,c:d.rounded_rectangle(bb,r or 8,fill=c))
    f([x0,y0,x1,y1],pal[0]); f([x0,y0,x1-o,y1-o],pal[1]); w,h=x1-x0,y1-y0
    if w>16 and h>16: f([x0+w*.12,y0+h*.10,x0+w*.42,y0+h*.38],pal[2]) if ell or True else None
def limb(d,a,b,w,pal):
    d.line([a,b],fill=pal[0],width=w+4); d.line([(a[0]-2,a[1]-2),(b[0]-2,b[1]-2)],fill=pal[1],width=w)
    for p in(a,b): d.ellipse([p[0]-w//2,p[1]-w//2,p[0]+w//2,p[1]+w//2],fill=pal[1])
    d.line([(a[0]-w//4,a[1]-w//4),(b[0]-w//4,b[1]-w//4)],fill=pal[2],width=max(2,w//5))
def poly(d,pts,pal,o=3):
    d.polygon(pts,fill=pal[0]); d.polygon([(x-(o if x<sum(p[0] for p in pts)/len(pts) else o//2),y-o//2) for x,y in pts],fill=pal[1])
POLISH=True
import numpy as np
def polish(img,grain=7,seed=1):
    a=np.array(img).astype(np.int16); al=a[...,3]>0; H,W=al.shape
    up=np.zeros_like(al); up[1:,1:]=al[:-1,:-1]; dn=np.zeros_like(al); dn[:-1,:-1]=al[1:,1:]
    rim=al&~up; sh=al&~dn
    rng=np.random.RandomState(seed); n=rng.randint(-grain,grain+1,size=(H,W))
    for c in range(3):
        ch=a[...,c]; ch=np.where(al,ch+n//2,ch)
        ch=np.where(rim,ch*1.18+14,ch); ch=np.where(sh&~rim,ch*.74,ch); a[...,c]=ch
    a=np.clip(a,0,255).astype(np.uint8); a[...,3]=np.where(al,255,0)
    out=Image.fromarray(a,"RGBA")
    # preserva o contorno escuro (pixels já na cor do contorno)
    src=np.array(img); isol=(abs(src[...,0].astype(int)-18)<6)&(abs(src[...,1].astype(int)-10)<6)&(src[...,3]>0)
    o=np.array(out); o[isol]=src[isol]; return Image.fromarray(o,"RGBA")
FS=0.5
def finish(L,scale=None):
    scale=scale or FS
    L=L.resize((max(1,round(L.width*scale)),max(1,round(L.height*scale))),Image.LANCZOS)
    a=L.getchannel("A").point(lambda v:255 if v>110 else 0); L.putalpha(a)
    out=Image.new("RGBA",L.size); ol=Image.new("RGBA",L.size,OL); ol.putalpha(a.filter(ImageFilter.MaxFilter(3))); out.alpha_composite(ol); out.alpha_composite(L); return polish(out) if POLISH else out
# paletas (escuro, base, brilho)
WH=("#8e8a9a","#e6e4ea","#fbfbfd"); PK=("#a43a64","#ea7aa0","#ffb4cc"); PD=("#5a0828","#b01c58","#e0508c"); MT=("#4a4a52","#8c8c98","#d0d0dc")
BKP=("#060408","#1e1a24","#46404e"); RD=("#6a0c0c","#e03030","#ff8080"); AM=("#8a4a10","#eaa22e","#ffe090")
NV=("#1e2a7a","#4c5cb8","#9aacf0"); MG=("#601a7c","#a42cb4","#d472e0"); GD=("#9a5a10","#f0a63a","#ffe090"); LV=("#7a7092","#c4bad0","#e8e2f0")
SK=("#a8909c","#f2e2e0","#fff6f2"); TEETH="#fff4f0"

BE={}
EX={}
def foxy_head(d,hx,hy,eyes="on",mouth=6):
    eyes=EX.get('eye',eyes); mouth=EX.get('mouth',mouth)
    # orelhas altas de raposa (aro branco, interior rosa)
    for s in(-1,1):
        poly(d,[(hx+s*60,hy-26),(hx+s*84,hy-96),(hx+s*70,hy-124),(hx+s*28,hy-70)],WH,3)
        d.polygon([(hx+s*58,hy-42),(hx+s*74,hy-92),(hx+s*66,hy-106),(hx+s*38,hy-66)],fill=(WH[2] if EX.get('back') else PK[1])); d.line([(hx+s*54,hy-48),(hx+s*66,hy-92)],fill=(WH[0] if EX.get('back') else PK[2]),width=3)
    for s_ in(-1,1): d.line([(hx+s_*52,hy-34),(hx+s_*60,hy-14)],fill=MT[0],width=4)
    fx=hx+EX.get('yaw',0)
    if EX.get('back'):
        part(d,[hx-66,hy-64,hx+66,hy+54],WH,ell=True,o=5); d.line([hx,hy-62,hx,hy+30],fill=WH[0],width=2)
        for s_ in(-1,1): d.ellipse([hx+s_*62-12,hy+6,hx+s_*62+12,hy+34],fill=PK[1],outline=PK[0])
        d.line([(hx-4,hy-64),(hx-2,hy-84),(hx+12,hy-96),(hx+24,hy-90)],fill=WH[0],width=7); d.line([(hx-4,hy-64),(hx-2,hy-84),(hx+12,hy-96),(hx+24,hy-90)],fill=WH[1],width=4)
        return
    # crânio e bochechas
    part(d,[hx-66,hy-64,hx+66,hy+54],WH,ell=True,o=5); d.line([hx,hy-62,hx,hy-30],fill=WH[0],width=2)
    for s in(-1,1): part(d,[hx+EX.get('yaw',0)//2+s*58-18,hy+4,hx+EX.get('yaw',0)//2+s*58+18,hy+40],("#5a0c38","#c02870","#f060a8"),ell=True,o=4)
    # focinho rosa em escudo
    MZ=[(fx-46,hy+4),(fx-26,hy-8),(fx+26,hy-8),(fx+46,hy+4),(fx+44,hy+42),(fx+22,hy+66),(fx-22,hy+66),(fx-44,hy+42)]
    d.polygon(MZ,fill=PK[0]); d.polygon([(x-(2 if x<fx else 1),y-2) for x,y in MZ],fill=PK[1]); d.line([(fx-34,hy+8),(fx-14,hy-2)],fill=PK[2],width=4)
    d.rounded_rectangle([fx-16,hy-2,fx+16,hy+18],8,fill=INK); d.ellipse([fx-10,hy+1,fx-2,hy+6],fill="#8a8a96")
    for q in((-14,24),(-8,28),(14,24),(8,28)): d.ellipse([fx+q[0]-2,hy+q[1]-2,fx+q[0]+2,hy+q[1]+2],fill="#6a2a8a")
    # boca aberta com dentes
    mo=18+mouth
    d.rounded_rectangle([fx-36,hy+32,fx+36,hy+32+mo],6,fill="#240812")
    for i,x in enumerate(range(fx-34,fx+34,9)): d.polygon([(x,hy+32),(x+8,hy+32),(x+4,hy+44)],fill=TEETH,outline="#8a7c80")
    for x in range(fx-30,fx+30,9): d.polygon([(x,hy+32+mo),(x+8,hy+32+mo),(x+4,hy+32+mo-10)],fill=TEETH,outline="#8a7c80")
    if EX.get('frown'): d.arc([fx-30,hy+36,fx+30,hy+70],200,340,fill=INK,width=4)
    # olhos: soquete rosa, esclera, íris âmbar
    for s in(-1,1):
        ex,ey=fx+s*28,hy-14
        d.ellipse([ex-21,ey-19,ex+21,ey+19],fill=PK[0]); d.ellipse([ex-19,ey-17,ex+19,ey+17],fill=PK[1])
        et=eyes
        if et=="happy": d.arc([ex-16,ey-8,ex+16,ey+10],200,340,fill=INK,width=4)
        elif et=="closed": d.arc([ex-16,ey-8,ex+16,ey+10],20,160,fill=INK,width=4)
        else:
            big=3 if et=="wide" else 0
            d.ellipse([ex-16-big,ey-16-big,ex+16+big,ey+16+big],fill="#f6eaf0",outline=INK,width=2)
            if et=="spiral":
                pts=[(ex+ (0.8+i*0.62)*math.cos(i*0.55)*(1 if s>0 else -1), ey+(0.8+i*0.62)*math.sin(i*0.55)) for i in range(26)]
                d.line(pts,fill=INK,width=2)
            else:
                lx,ly=EX.get('look',(0,0)); px,py=ex+lx,ey+ly
                d.ellipse([px-11-big//2,py-11-big//2,px+11+big//2,py+11+big//2],fill="#e8a020",outline="#7a3a08",width=2); d.ellipse([px-5,py-4,px+5,py+6],fill=INK); d.ellipse([px-9,py-10,px-2,py-3],fill="#fff")
            d.chord([ex-17,ey-17,ex+17,ey+17],195,345,fill=WH[1]); d.arc([ex-17,ey-17,ex+17,ey+17],195,345,fill=PD[1],width=3)
            if et in("squint","narrow"):
                d.polygon([(ex-22,ey-20),(ex+22,ey-20),(ex+22,ey-3),(ex-22,ey+(-3 if et=="squint" else -8))],fill=PK[1]); d.line([(ex-20,ey-4),(ex+20,ey-4)],fill=INK,width=3)
        bo,bi=EX.get('bl' if s<0 else 'br',EX.get('brow',(0,0)))
        d.polygon([(ex+s*24,ey-28+bo),(ex-s*22,ey-30+bi),(ex-s*22,ey-22+bi),(ex+s*24,ey-21+bo)],fill=PD[1])
        if EX.get('sweat') and s>0: d.polygon([(ex+30,ey-30),(ex+36,ey-18),(ex+30,ey-12),(ex+24,ey-18)],fill="#8ad0f0",outline="#2a6a9a")
    # cacho de antena
    d.line([(hx-4,hy-64),(hx-2,hy-84),(hx+12,hy-96),(hx+24,hy-90)],fill=WH[0],width=7); d.line([(hx-4,hy-64),(hx-2,hy-84),(hx+12,hy-96),(hx+24,hy-90)],fill=WH[1],width=4)

import math
def hand_fn(d,p,kind):
    x,y=p
    if kind=="open":
        part(d,[x-17,y-8,x+17,y+22],WH,ell=True,o=3); d.rounded_rectangle([x-15,y+12,x+15,y+26],5,fill=PK[1],outline=PK[0])
        for t,(a1,a2,ln) in zip((-12,-4,4,12),((-24,-34,30),(-8,-14,38),(8,14,38),(24,34,30))):
            p0=(x+t,y-2); p1=(p0[0]+math.sin(math.radians(a1))*ln*0.55,p0[1]-math.cos(math.radians(a1))*ln*0.55)
            p2=(p1[0]+math.sin(math.radians(a2))*ln*0.5,p1[1]-math.cos(math.radians(a2))*ln*0.5)
            limb(d,p0,p1,9,WH); limb(d,p1,p2,8,WH); d.ellipse([p2[0]-3,p2[1]-6,p2[0]+3,p2[1]],fill=PD[1])
    else:
        part(d,[x-20,y-14,x+20,y+22],WH,ell=True,o=3); d.rounded_rectangle([x-16,y-20,x+16,y-6],5,fill=PK[1],outline=PK[0])
        for t in(-9,-2,5,12): d.line([x+t,y+8,x+t,y+22],fill=WH[0],width=3); d.ellipse([x+t-3,y+20,x+t+3,y+27],fill=PD[1])

def hand_sprite(kind="open"):
    L=Image.new("RGBA",(120,140)); d=ImageDraw.Draw(L); hand_fn(d,(60,92),kind)
    img=finish(L); return img, (60*FS, 118*FS)      # imagem, pivô (punho)

def foxy(arm_l="wave",arm_r="hip",eyes="on",mouth=6,step=0):
    W,H=480,600; L=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(L); cx=250; hx,hy=cx,150
    # cauda (nas costas é desenhada depois do corpo, no centro)
    import math
    def tail(bk):
        C=[(cx-50-165*math.sin(t*1.25), 404-175*t**1.25-6*t) for t in [i/40 for i in range(41)]]
        Wd=[4+31*math.sin(math.pi*min(1,i/40*0.9+0.12))**0.8 for i in range(41)]
        def edge(sgn,off=0,rng=range(41)):
            out=[]
            for i in rng:
                j=min(40,i+1); k=max(0,i-1); dx=C[j][0]-C[k][0]; dy=C[j][1]-C[k][1]; n=math.hypot(dx,dy) or 1
                nx,ny=-dy/n,dx/n; w=Wd[i]-off; out.append((C[i][0]+sgn*nx*w,C[i][1]+sgn*ny*w))
            return out
        def sick(col,off=0,rng=range(41)):
            e1=edge(1,off,rng); e2=edge(-1,off,rng); d.polygon(e1+e2[::-1],fill=col)
        sick(PD[0]); sick(PD[1],3)
        sick(PD[2],12,range(4,18))        # brilho
        r_=range(22,38); e1=edge(-1,2,r_); cl=[C[i] for i in r_]
        d.polygon(e1+cl[::-1],fill=WH[1]); d.line(e1,fill=WH[0],width=2)   # mancha branca só de um lado

    if not EX.get('back') and not EX.get('notail'): tail(False)
    if EX.get('onlytail'): return L
    # pernas
    for s in(-1,1):
        fx=cx+s*38+step*s*8; ty=548
        part(d,[cx+s*34-26,396,cx+s*34+26,456],WH,12); d.rounded_rectangle([cx+s*34-17,404,cx+s*34+13,444],6,fill=WH[2],outline=WH[0],width=2); d.line([cx+s*34-26,430,cx+s*34+26,430],fill=WH[0],width=2); part(d,[cx+s*34-27,450,cx+s*34+27,472],MT,8,o=3)
        part(d,[cx+s*34-30,468,cx+s*34+30,500],PK,14,o=4)                                  # joelheira rosa
        part(d,[fx-23,494,fx+23,556],WH,10)
        for i in range(3): d.ellipse([fx+s*21-4,508+i*16,fx+s*21+4,516+i*16],fill=BKP[0])  # rebites
        part(d,[fx-34,540,fx+34,580],WH,14)
        for t in(-20,-7,7,20): d.line([fx+t,566,fx+t,578],fill=WH[0],width=2); d.polygon([(fx+t-4,574),(fx+t+4,574),(fx+t,584)],fill=PD[1])
    # pelve segmentada com painel rosa e cinto cinza
    part(d,[cx-68,350,cx+68,424],WH,ell=True,o=6)
    if not EX.get('back'): part(d,[cx-38,360,cx+38,414],PK,14,o=4)
    d.arc([cx-56,356,cx+56,420],200,340,fill=WH[0],width=3); d.line([cx-34,388,cx+34,388],fill=PK[0],width=2); d.ellipse([cx-6,372,cx+6,384],fill=PK[2])
    d.rounded_rectangle([cx-58,340,cx+58,358],6,fill=MT[0]); d.rounded_rectangle([cx-58,340,cx+54,354],6,fill=MT[1]); d.line([cx-50,344,cx+50,344],fill=MT[2],width=2)
    # tronco
    poly(d,[(cx-74,226),(cx+74,226),(cx+66,320),(cx+54,360),(cx-54,360),(cx-66,320)],WH,4)
    if EX.get('back'):
        d.line([cx,236,cx,356],fill=WH[0],width=3)
        for yy in range(250,350,22): d.line([cx-30,yy,cx+30,yy],fill=WH[0],width=2)
        d.rounded_rectangle([cx-16,246,cx+16,300],6,fill=MT[1],outline=MT[0],width=2)
    else:
        poly(d,[(cx-34,234),(cx+34,234),(cx+28,320),(cx+22,358),(cx-22,358),(cx-28,320)],PK,3)
        part(d,[cx-30,250,cx+30,310],WH,ell=True,o=4); d.ellipse([cx-22,258,cx+22,302],fill="#706a78"); d.ellipse([cx-16,264,cx+16,296],fill="#a8a2b0")
        for x in range(cx-12,cx+14,6):
            for y in range(268,296,6): d.point((x,y),fill="#5a5462")
    # costuras do tronco
    for sg in(-1,1): d.line([cx+sg*56,236,cx+sg*50,330],fill=WH[0],width=3)
    d.line([cx-34,300,cx+34,300],fill=PK[0],width=2)
    # ombros e braços
    hand=lambda p,kind: hand_fn(d,p,kind)
    for s,(arm) in((-1,arm_l),(1,arm_r)):
        sh=(cx+s*80,246)
        if EX.get('noarms'): part(d,[sh[0]-30,sh[1]-30,sh[0]+30,sh[1]+30],WH,ell=True,o=4); continue
        if arm=="wave": el=(cx+s*122,314); ha=(cx+s*128,236)
        elif arm=="hip": el=(cx+s*124,322); ha=(cx+s*70,356)
        else: el=(cx+s*100,330); ha=(cx+s*104,396)
        limb(d,sh,el,34,WH); d.ellipse([el[0]-17,el[1]-17,el[0]+17,el[1]+17],fill=MT[1],outline=MT[0],width=2); d.ellipse([el[0]-8,el[1]-9,el[0]+4,el[1]+3],fill=MT[2]); limb(d,el,ha,30,WH); d.line([(el[0]+(ha[0]-el[0])*.45,el[1]+(ha[1]-el[1])*.45)]*2+[(el[0]+(ha[0]-el[0])*.45+3,el[1]+(ha[1]-el[1])*.45+3)],fill=WH[0],width=3)
        part(d,[sh[0]-30,sh[1]-30,sh[0]+30,sh[1]+30],WH,ell=True,o=4); d.ellipse([sh[0]-9,sh[1]-3,sh[0]+9,sh[1]+15],fill=MT[1],outline=MT[0]); d.arc([sh[0]-30,sh[1]-30,sh[0]+30,sh[1]+30],20,100,fill=WH[0],width=3)
        if EX.get('nohand') and (s==1 or EX.get('nohand')==2): pass
        else: hand(ha,"open" if arm=="wave" else "fist")
    # pescoço e gravata vermelha
    d.rectangle([cx-14,hy+50,cx+14,hy+88],fill=MT[1]); d.line([cx-14,hy+60,cx+14,hy+60],fill=MT[0],width=2)
    if EX.get('back'): tail(True)
    foxy_head(d,hx,hy,eyes,mouth)
    by=hy+84
    if not EX.get('back'):
        for s in(-1,1): d.polygon([(cx,by),(cx+s*38,by-18),(cx+s*42,by+2),(cx+s*38,by+22)],fill=RD[1],outline=RD[0])
        d.ellipse([cx-11,by-10,cx+11,by+12],fill=RD[0])
    if EX.get('raw'): return L
    return finish(L)

def ballora(eyes="closed",mouth=4):
    W,H=480,780; L=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(L); cx=240; hx,hy=cx,232
    # pernas: coxas, joelho, caneleira de treliça, sapatilha de ponta
    for s in(-1,1):
        lx=cx+s*30
        part(d,[lx-26,540,lx+26,618],SK,12); d.rounded_rectangle([lx-20,556,lx+20,602],6,fill=LV[1]); d.rounded_rectangle([lx-20,556,lx+12,598],6,fill=LV[2],outline=LV[0],width=2); d.line([lx-4,548,lx-4,610],fill=SK[0],width=2); d.line([lx+14,548,lx+14,610],fill=SK[0],width=2)
        
        part(d,[lx-22,610,lx+22,636],LV,10,o=3)
        # caneleira (treliça desenhada em camada própria e recortada)
        bx0,bx1=lx-24,lx+24; d.rounded_rectangle([bx0,630,bx1,696],6,fill=NV[0]); d.rounded_rectangle([bx0+2,632,bx1-2,694],6,fill=SK[1])
        lat=Image.new("RGBA",L.size); ld=ImageDraw.Draw(lat)
        for k in range(-4,6):
            ld.line([(bx0+k*18,632),(bx0+k*18+40,694)],fill=NV[1],width=4); ld.line([(bx1-k*18,632),(bx1-k*18-40,694)],fill=NV[1],width=4)
        mk=Image.new("L",L.size,0); ImageDraw.Draw(mk).rounded_rectangle([bx0+2,632,bx1-2,694],6,fill=255); L.paste(lat,(0,0),Image.composite(lat.getchannel("A"),Image.new("L",L.size,0),mk))
        d=ImageDraw.Draw(L)
        d.rectangle([bx0-3,628,bx1+3,640],fill=NV[1],outline=NV[0]); d.rectangle([bx0-3,686,bx1+3,698],fill=NV[1],outline=NV[0])
        poly(d,[(lx-26,696),(lx+26,696),(lx+22,734),(lx+12,756),(lx-10,758),(lx-22,742)],NV,3); d.polygon([(lx-18,742),(lx-10,758),(lx+4,757),(lx,742)],fill="#ece4f0")
        d.ellipse([lx+s*14-5,702,lx+s*14+5,712],fill=GD[1],outline=GD[0])
        d.line([(lx-22,704),(lx+22,704)],fill=NV[2],width=4)
    # short azul e tronco
    part(d,[cx-66,500,cx+66,572],NV,ell=True,o=6)
    part(d,[cx-36,430,cx+36,500],SK,12); d.line([cx-34,448,cx+34,454],fill=BKP[0],width=3)
    part(d,[cx-66,334,cx+66,442],SK,ell=True,o=6)
    for s in(-1,1):
        if not BE.get('back'): part(d,[cx+s*34-32,340,cx+s*34+32,420],NV,ell=True,o=5); d.ellipse([cx+s*34-10,350,cx+s*34-2,364],fill=NV[2])
    d.line([cx,344,cx,436],fill=SK[0],width=2)
    if not BE.get('back'):
        for sg in(-1,1): d.arc([cx+sg*34-26,350,cx+sg*34+26,414],200,300,fill=NV[2],width=4)
        for xx in(-8,0,8): d.ellipse([cx+xx-3,448,cx+xx+3,454],fill=SK[2],outline=SK[0])
    else:
        for yy in range(352,440,12): d.line([cx-6,yy,cx+6,yy],fill=SK[0],width=2)
    # saia: borda ondulada com pontas, camada de trás escura, pregas, brilho e bolinhas pendentes
    def hem(y0,amp,n,x0,x1,ph=0):
        pts=[]
        for i in range(n*8+1):
            t=i/(n*8); x=x0+(x1-x0)*t; w=abs(((t*n+ph)%1)-0.5)*2     # onda triangular -> pontas
            pts.append((x,y0+amp*(1-w)**0.7+4*math.sin(t*6.28)))
        return pts
    back=hem(496,26,7,cx-142,cx+142,0.5); d.polygon([(cx-64,444),(cx+64,444)]+back[::-1],fill=MG[0])
    front=hem(486,30,6,cx-126,cx+126,0.0); body=[(cx-56,444),(cx+56,444)]
    d.polygon(body+front[::-1],fill=MG[0]); d.polygon([(x-3,y-3) for x,y in body+front[::-1]],fill=MG[1])
    for k in range(-6,7):
        x1=cx+k*20; d.line([(cx+k*4,446),(x1,486)],fill=MG[0],width=3)
        if k%2==0: d.line([(cx+k*4-3,448),(x1-5,484)],fill=MG[2],width=3)
    d.line([(cx-54,448),(cx+54,448)],fill=MG[2],width=3)
    d.line(front,fill="#f4e8f6",width=4)
    tips=[front[i] for i in range(4,len(front),8)]
    for i,(x,y) in enumerate(tips):
        ox=(x-cx)*0.10; d.line([(x,y),(x+ox,y+18)],fill="#d8d0d8",width=2)
        d.ellipse([x+ox-9,y+16,x+ox+9,y+34],fill=GD[1],outline=GD[0],width=2); d.ellipse([x+ox-5,y+19,x+ox-1,y+23],fill=GD[2])
    # braços em arco (quinta posição) com mãos se tocando acima do coque
    def arc(p0,p1,p2,n=10):
        return [((1-t)**2*p0[0]+2*(1-t)*t*p1[0]+t*t*p2[0],(1-t)**2*p0[1]+2*(1-t)*t*p1[1]+t*t*p2[1]) for t in [i/n for i in range(n+1)]]
    for s_ in(() if BE.get('noarcs') else (-1,1)):
        sh=(cx+s_*74,352); pts=arc(sh,(cx+s_*172,250),(cx+s_*28,52),48)
        for p in pts: d.ellipse([p[0]-19,p[1]-19,p[0]+19,p[1]+19],fill=SK[0])
        for p in pts: d.ellipse([p[0]-18,p[1]-18,p[0]+14,p[1]+14],fill=SK[1])
        for p in pts[::4]: d.ellipse([p[0]-13,p[1]-13,p[0]-6,p[1]-6],fill=SK[2])
        em=pts[20]; d.rounded_rectangle([em[0]-22,em[1]-9,em[0]+22,em[1]+9],4,fill=BKP[1],outline=INK)
        for pi in (9,10,11,12,13,14): pp=pts[pi]; d.rounded_rectangle([pp[0]-9,pp[1]-9,pp[0]+9,pp[1]+9],5,fill=LV[1])
        for pi in (28,29,30,31): pp=pts[pi]; d.rounded_rectangle([pp[0]-8,pp[1]-8,pp[0]+8,pp[1]+8],5,fill=LV[1])
        d.ellipse([sh[0]-17,sh[1]-15,sh[0]+17,sh[1]+13],fill=BKP[1],outline=INK)
        wr=pts[-1]; d.ellipse([wr[0]-23,wr[1]-18,wr[0]+23,wr[1]+18],fill=SK[1],outline=SK[0],width=2)
        for k,ang in enumerate((-s_*8,-s_*22,-s_*36,-s_*50)):
            ln=40-k*4; p0=(wr[0]-s_*(6-k*4),wr[1]-8); p1=(p0[0]+math.sin(math.radians(ang))*ln,p0[1]-math.cos(math.radians(ang))*ln)
            limb(d,p0,p1,10,SK); d.ellipse([p1[0]-4,p1[1]-4,p1[0]+3,p1[1]+2],fill="#4a7ae0")
    # pescoço, orelhas e brincos, rosto
    d.rectangle([cx-14,hy+62,cx+14,hy+104],fill="#3a3340"); [d.line([cx-14,y,cx+14,y],fill="#6a6272",width=2) for y in(hy+72,hy+82,hy+92)]
    for s in(-1,1):
        part(d,[hx+s*58-12,hy-18,hx+s*58+12,hy+30],SK,ell=True,o=3); d.ellipse([hx+s*60-8,hy+34,hx+s*60+8,hy+50],fill=GD[1],outline=GD[0],width=2)
    part(d,[hx-60,hy-82,hx+60,hy+70],SK,ell=True,o=6)
    # cabelo azul em cúpula + coque + arco de contas
    part(d,[hx-26,hy-142,hx+26,hy-96],NV,ell=True,o=5)
    d.pieslice([hx-64,hy-112,hx+64,hy+22],180,360,fill=NV[0]); d.pieslice([hx-62,hy-112,hx+60,hy+18],180,360,fill=NV[1]); d.polygon([(hx-62,hy-45),(hx-52,hy-26),(hx+52,hy-26),(hx+62,hy-45)],fill=NV[1])
    d.line([hx,hy-112,hx,hy-26],fill=NV[0],width=3)
    for i in range(9):
        t=i/8; x=hx-48+t*96; y=hy-70-26*(1-(2*t-1)**2); d.ellipse([x-4,y-4,x+4,y+4],fill="#f0e4f4")
    for dx in(-8,0,8): d.ellipse([hx+dx-5,hy-34,hx+dx+5,hy-24],fill="#f4e8f8")
    if BE.get('back'):
        part(d,[hx-60,hy-82,hx+60,hy+66],NV,ell=True,o=6); d.line([hx,hy-84,hx,hy+30],fill=NV[0],width=3)
        for i in range(9):
            t=i/8; x=hx-46+t*92; y=hy-66-26*(1-(2*t-1)**2); d.ellipse([x-4,y-4,x+4,y+4],fill="#f0e4f4")
        part(d,[hx-26,hy-142,hx+26,hy-96],NV,ell=True,o=5)
        for sg in(-1,1): part(d,[hx+sg*60-10,hy-6,hx+sg*60+10,hy+30],SK,ell=True,o=3); d.ellipse([hx+sg*62-7,hy+32,hx+sg*62+7,hy+46],fill=GD[1],outline=GD[0],width=2)
        return finish(L)
    fxx=hx+BE.get('yaw',0)
    BX=BE
    for s_ in(-1,1):
        bo,bi=BX.get('brow',(0,0)); d.line([(fxx+s_*10,hy-16+bi),(fxx+s_*28,hy-22+(bo+bi)//2),(fxx+s_*46,hy-14+bo)],fill=NV[1],width=7)
        ex=fxx+s_*28
        if BX.get('eye')=="open":
            d.ellipse([ex-20,hy-10,ex+20,hy+14],fill="#f6eaf0",outline=INK,width=2); d.ellipse([ex-9,hy-7,ex+9,hy+11],fill="#3a5ac8",outline=INK,width=2); d.ellipse([ex-3,hy-3,ex+3,hy+3],fill=INK)
            d.chord([ex-22,hy-12,ex+22,hy+14],180,360,fill=NV[1],outline=NV[0])
        else:
            d.ellipse([ex-22,hy-8,ex+22,hy+14],fill=NV[1],outline=NV[0],width=2); d.arc([ex-22,hy-2,ex+22,hy+22],10,170,fill=INK,width=3)
        for k in(0,1,2): d.line([(ex+s_*(18+k*3),hy+8+k*2),(ex+s_*(26+k*4),hy+6+k*7)],fill=INK,width=2)
        d.ellipse([fxx+s_*40-14,hy+26,fxx+s_*40+14,hy+54],fill="#d0409a")
    d.ellipse([fxx-3,hy+24,fxx+3,hy+30],fill="#c9a0b0")
    m=BX.get('mouth','serene')
    if m=="smile":
        d.chord([fxx-30,hy+40,fxx+30,hy+78],0,180,fill="#c8307a",outline="#6a0c40",width=2); d.chord([fxx-22,hy+46,fxx+22,hy+72],0,180,fill="#2a1626")
        for x in range(fxx-19,fxx+21,5): d.line([x,hy+52,x,hy+58],fill="#e8e0e8",width=2)
    elif m=="flat":
        d.rounded_rectangle([fxx-24,hy+54,fxx+24,hy+62],4,fill="#c8307a",outline="#6a0c40",width=2); d.line([fxx-20,hy+58,fxx+20,hy+58],fill="#2a1626",width=2)
    elif m=="open":
        d.ellipse([fxx-28,hy+42,fxx+28,hy+76],fill="#c8307a",outline="#6a0c40",width=2); d.ellipse([fxx-20,hy+48,fxx+20,hy+70],fill="#2a1626")
        for x in range(fxx-17,fxx+19,5): d.line([x,hy+49,x,hy+55],fill="#e8e0e8",width=2)
    else:
        d.ellipse([fxx-28,hy+44,fxx+28,hy+68],fill="#c8307a",outline="#6a0c40",width=2); d.rounded_rectangle([fxx-20,hy+51,fxx+20,hy+62],4,fill="#2a1626")
        for x in range(fxx-17,fxx+19,5): d.line([x,hy+52,x,hy+61],fill="#e8e0e8",width=2)
    for y in range(hy-60,hy+72,6): d.line([fxx,y,fxx,y+3],fill=BKP[1],width=2)
    for sg in(-1,1):
        for k in range(5): d.line([(fxx+sg*(10+k*8),hy+10),(fxx+sg*(8+k*8),hy+17)],fill=INK,width=2)
    if BE.get("raw"): return L
    return finish(L)

def sheet(imgs,scale,out,bg=(26,20,40)):
    pad=20; w=sum(i.width*scale for i in imgs)+pad*(len(imgs)+1); h=max(i.height for i in imgs)*scale+2*pad
    s=Image.new("RGB",(w,h),bg); x=pad
    for i in imgs: b=i.resize((i.width*scale,i.height*scale),Image.NEAREST); s.paste(b,(x,pad),b); x+=b.width+pad
    s.save(out)
def headcrop(img,cx,cy,w,h): return img.crop((cx-w//2,cy-h//2,cx+w//2,cy+h//2))
def expressoes(out):
    F=[('curiosa',dict(eye='wide',mouth=0,bl=(-6,-2),br=(4,0),look=(3,-2))),
       ('esforço',dict(eye='closed',mouth=16,brow=(-2,8),sweat=1)),
       ('tontura',dict(eye='spiral',mouth=4,brow=(2,2),sweat=1)),
       ('frustração',dict(eye='narrow',mouth=0,brow=(-6,8),frown=1)),
       ('orgulho',dict(eye='happy',mouth=10,brow=(-3,-5)))]
    B=[('serena',dict()),('aprovação',dict(mouth='smile',brow=(-4,-4))),('correção',dict(eye='open',mouth='flat',brow=(-4,6))),('palmas',dict(eye='open',mouth='open',brow=(-5,-6)))]
    ims=[]
    for n,k in F:
        EX.clear(); EX.update(k); ims.append(headcrop(foxy(),125,78,110,120))
    EX.clear()
    for n,k in B:
        BE.clear(); BE.update(k); ims.append(headcrop(ballora(),120,98,100,140))
    BE.clear()
    sheet(ims,4,out) if False else None
    sc=4; pad=14; cols=5; w=cols*(110*sc)+pad*(cols+1); h=(120*sc)+(140*sc)+pad*3
    S=Image.new("RGB",(w,h),(26,20,40))
    for i,im in enumerate(ims):
        r,c=divmod(i,cols); b=im.resize((im.width*sc,im.height*sc),Image.NEAREST); S.paste(b,(pad+c*(110*sc+pad),pad+r*(120*sc+pad)),b)
    S.save(out)
if __name__=="__main__":
    import sys
    if len(sys.argv)>1: expressoes(sys.argv[1]); sys.exit()
    f=foxy(); b=ballora(); print(f.size,b.size)
    sheet([f,b],3,'c10.png')
