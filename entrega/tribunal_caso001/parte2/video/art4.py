"""Direção de arte v6 — cenários reconstruídos em pixel art procedural (270x480 nativo).
Componentes reutilizáveis: paleta por rampas, dither ordenado (Bayer), materiais (pedra, madeira, couro, mármore, metal, azulejo),
luzes (feixes coloridos, brilho de chama), sombras de contato e oclusão ambiente. Nada é desfocado: só pixels."""
import math,random,numpy as np
from PIL import Image,ImageDraw
W,H=270,480
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.0
def bay(h,w): return np.tile(BAY,(h//4+1,w//4+1))[:h,:w]
def ramp(cols,v):            # v em 0..1 -> cor interpolando a rampa (sem blur: usada com dither p/ degraus)
    v=np.clip(v,0,.9999)*(len(cols)-1); i=v.astype(int); f=(v-i)[...,None]; c=np.array(cols,float)
    return c[i]*(1-f)+c[np.minimum(i+1,len(cols)-1)]*f
def posterize(v,n): return np.floor(np.clip(v,0,.9999)*n)/n
def dgrad(h,w,axis,cols,steps=6,off=0.0):           # gradiente em degraus com dither de Bayer
    g=np.linspace(0,1,h)[:,None]*np.ones((1,w)) if axis=='v' else np.ones((h,1))*np.linspace(0,1,w)[None,:]
    g=g*(steps-1)+off; lo=np.floor(g); fr=g-lo; q=lo+(fr>bay(h,w)); q=np.clip(q/(steps-1),0,1)
    return ramp(cols,q).astype(np.uint8)
def rgba(a): 
    im=Image.fromarray(a.astype(np.uint8)); return im.convert('RGBA')
def lighten(c,k): return tuple(int(min(255,v+(255-v)*k)) for v in c)
def darken(c,k): return tuple(int(v*(1-k)) for v in c)
def shade(c,k): return darken(c,-k) if k<0 else lighten(c,k)
def hue_shift(c,sh): return (int(np.clip(c[0]+sh[0],0,255)),int(np.clip(c[1]+sh[1],0,255)),int(np.clip(c[2]+sh[2],0,255)))
# ---------------- materiais ----------------
def stone(w,h,base=(202,184,148),seed=1,bw=22,bh=10):
    rr=random.Random(seed); a=np.zeros((h,w,3),np.uint8); a[:]=base; im=Image.fromarray(a); d=ImageDraw.Draw(im)
    y=0;row=0
    while y<h:
        x=-(bw//2 if row%2 else 0)
        while x<w:
            t=rr.uniform(-9,9); c=(int(base[0]+t),int(base[1]+t*.9),int(base[2]+t*.8))
            d.rectangle([x,y,x+bw-1,y+bh-1],fill=c); d.line([x,y,x+bw-1,y],fill=lighten(c,.12)); d.line([x,y+bh-1,x+bw-1,y+bh-1],fill=darken(c,.16)); d.line([x+bw-1,y,x+bw-1,y+bh-1],fill=darken(c,.2))
            for _ in range(rr.randint(0,2)): d.point((x+rr.randint(1,bw-3),y+rr.randint(2,bh-3)),fill=darken(c,.12))
            x+=bw
        y+=bh;row+=1
    return im
def wood(w,h,base=(104,66,38),seed=2,vertical=False):
    rr=random.Random(seed); im=Image.new('RGB',(w,h),base); d=ImageDraw.Draw(im)
    n=h if not vertical else w
    for i in range(n):
        t=rr.uniform(-.14,.10); c=shade(base,t)
        if vertical: d.line([i,0,i,h],fill=c)
        else: d.line([0,i,w,i],fill=c)
    for _ in range(w*h//60):                             # veios (traços curtos alinhados)
        x=rr.randint(0,w-1);y=rr.randint(0,h-1);L=rr.randint(3,9);c=shade(base,rr.choice((-.18,-.12,.1)))
        if vertical: d.line([x,y,x,min(h-1,y+L)],fill=c)
        else: d.line([x,y,min(w-1,x+L),y],fill=c)
    for _ in range(max(1,w*h//900)):                      # nós
        x=rr.randint(3,w-4);y=rr.randint(3,h-4); d.ellipse([x-2,y-1,x+2,y+1],outline=shade(base,-.26)); d.point((x,y),fill=shade(base,-.35))
    return im
def bevel(d,box,col,k=.22,w=1):            # painel em relevo: luz vem de cima-esquerda
    x0,y0,x1,y1=box
    for i in range(w):
        d.line([x0+i,y0+i,x1-i,y0+i],fill=lighten(col,k)); d.line([x0+i,y0+i,x0+i,y1-i],fill=lighten(col,k*.7))
        d.line([x0+i,y1-i,x1-i,y1-i],fill=darken(col,k+.1)); d.line([x1-i,y0+i,x1-i,y1-i],fill=darken(col,k+.05))
def column(d,x,y0,y1,w,base=(206,194,166)):        # fuste cilíndrico (luz à esquerda), caneluras e capitel
    for i in range(w):
        u=i/(w-1); k=.22-.5*u+(.1 if i in(1,2) else 0); d.line([x+i,y0,x+i,y1],fill=shade(base,k))
    for fx in range(x+3,x+w-2,4): d.line([fx,y0+6,fx,y1-6],fill=darken(base,.18))
    d.rectangle([x-3,y0,x+w+2,y0+5],fill=lighten(base,.12)); d.line([x-3,y0+5,x+w+2,y0+5],fill=darken(base,.3)); d.line([x-3,y0,x+w+2,y0],fill=lighten(base,.3))
    for ox in (x-1,x+w-3): d.rectangle([ox,y0+6,ox+3,y0+9],fill=darken(base,.08))       # volutas
    d.rectangle([x-3,y1-5,x+w+2,y1],fill=lighten(base,.04)); d.line([x-3,y1-5,x+w+2,y1-5],fill=lighten(base,.28)); d.line([x-3,y1,x+w+2,y1],fill=darken(base,.35))
def glass_window(im,x0,x1,ytop,ybot,pal,seed):
    """janela em arco com vitral: caixilho de pedra, vidros coloridos com gradiente (mais claro no alto), chumbo escuro e reflexo diagonal."""
    d=ImageDraw.Draw(im); cx=(x0+x1)/2; r=(x1-x0)/2
    d.rectangle([x0-3,ytop+r-2,x1+3,ybot+3],fill=(150,132,102)); d.pieslice([x0-3,ytop-3,x1+3,ytop+2*r+3],180,360,fill=(150,132,102))   # moldura
    d.rectangle([x0,ytop+r,x1,ybot],fill=(20,28,60)); d.pieslice([x0,ytop,x1,ytop+2*r],180,360,fill=(20,28,60))
    rr=random.Random(seed)
    for y in range(int(ytop),int(ybot)):
        for x in range(int(x0),int(x1)+1):
            if y<ytop+r and ((x-cx)**2+(y-(ytop+r))**2)>r*r: continue
            u=(y-ytop)/(ybot-ytop); cell=((x-x0)//12+(y-ytop)//16+((y-ytop)//16)%2)
            base=pal[cell%len(pal)]; k=.26*(1-u)**1.4+rr.uniform(-.02,.02)
            c=lighten(base,k) if ((x+y)%2==0 or k>.2) else base
            im.putpixel((x,y),c)
    d=ImageDraw.Draw(im)
    for xx in range(int(x0)+12,int(x1),12): d.line([xx,ytop+r*.3,xx,ybot],fill=(26,22,30))                         # chumbo vertical
    for yy in range(int(ytop+r)+8,int(ybot),16): d.line([x0,yy,x1,yy],fill=(26,22,30))
    d.arc([x0,ytop,x1,ytop+2*r],180,360,fill=(26,22,30)); d.line([cx,ytop,cx,ytop+r],fill=(26,22,30))
    d.line([x0+2,ytop+r+3,x0+7,ytop+r+16],fill=(255,255,255)); d.line([x0+4,ytop+r+3,x0+9,ytop+r+16],fill=(210,230,255))
    d.rectangle([x0-5,ybot+3,x1+5,ybot+6],fill=(170,152,120)); d.line([x0-5,ybot+3,x1+5,ybot+3],fill=(220,206,176))   # peitoril
def chandelier(im,x,y,t=0):
    d=ImageDraw.Draw(im); br=(150,108,40); hi=(226,178,70)
    d.line([x,0,x,y-4],fill=(80,58,24)); d.ellipse([x-3,y-6,x+3,y]); d.arc([x-18,y-4,x+18,y+20],0,180,fill=br,width=2); d.arc([x-12,y-2,x+12,y+14],0,180,fill=hi)
    d.line([x-18,y+8,x+18,y+8],fill=br); d.rectangle([x-2,y,x+2,y+14],fill=br)
    for dx in (-16,-8,0,8,16):
        d.rectangle([x+dx-1,y+1,x+dx+1,y+7],fill=(244,236,206)); fl=int(1.2*math.sin(t*9+dx))+2
        d.polygon([(x+dx,y-3-fl),(x+dx-2,y+1),(x+dx+2,y+1)],fill=(255,184,56)); d.point((x+dx,y-1),fill=(255,244,170))
def contact_shadow(im,cx,cy,rx,ry,a=120,col=(10,4,16)):
    L=Image.new('RGBA',im.size,(0,0,0,0)); px=L.load()
    for y in range(int(cy-ry),int(cy+ry)+1):
        for x in range(int(cx-rx),int(cx+rx)+1):
            q=((x-cx)/rx)**2+((y-cy)/ry)**2
            if q<=1 and (1-q)*1.5>BAY[y%4][x%4]: px[x,y]=(*col,int(a*min(1,(1-q)*2.2)))
    im.alpha_composite(L)
# ---------------- TRIBUNAL ----------------
def build_court():
    im=Image.new('RGBA',(W,H),(0,0,0,255)); rgb=Image.new('RGB',(W,H),(0,0,0))
    # parede superior: pedra com gradiente de abóbada (mais escuro no teto, mais claro perto das janelas)
    st=stone(W,114,(196,178,142),seed=3); rgb.paste(st,(0,0))
    a=np.array(rgb).astype(float); gy=np.linspace(1,0,114)[:,None,None]; a[:114]*=(0.62+0.38*(1-gy)); a[:114,:,2]*=1.02
    a[:114]=np.clip(a[:114],0,255); rgb=Image.fromarray(a.astype(np.uint8)); d=ImageDraw.Draw(rgb)
    d.rectangle([0,0,W,5],fill=(86,70,54)); d.line([0,5,W,5],fill=(140,118,86))                           # cornija do teto
    for x in range(2,W,10): d.rectangle([x,6,x+4,9],fill=(120,98,70))                                     # dentículos
    # janelas com vitrais
    PAL=[(34,56,120),(40,86,140),(30,64,96),(150,52,70),(176,132,44),(34,100,96)]
    for i,(x0,x1) in enumerate(((14,52),(68,100),(170,202),(224,258))): glass_window(rgb,x0,x1,14,98,PAL[i%2:]+PAL[:i%2],i)
    d=ImageDraw.Draw(rgb)
    # pilastras de mármore claro com sombra à direita
    for x in (3,58,208,262): column(d,x-5,12,300,11,(214,204,178))
    # lambri de madeira escura (madeira real: veios + painéis em relevo)
    wd=wood(W,190,(84,52,30),seed=5,vertical=True); rgb.paste(wd,(0,112)); d=ImageDraw.Draw(rgb)
    d.rectangle([0,108,W,116],fill=(122,80,44)); d.line([0,108,W,108],fill=(198,150,88)); d.line([0,116,W,116],fill=(52,30,14))      # moldura superior
    for x0 in range(10,262,34):
        if 80<x0<190 or x0<8: pass
        d.rectangle([x0,128,x0+26,280],fill=(98,62,36)); bevel(d,(x0,128,x0+26,280),(98,62,36),.22,2); d.rectangle([x0+5,138,x0+21,270],outline=(60,36,18)); bevel(d,(x0+5,138,x0+21,270),(82,50,28),.14,1)
    d.rectangle([0,282,W,300],fill=(64,38,20)); d.line([0,282,W,282],fill=(150,104,58)); d.line([0,290,W,290],fill=(46,26,12))                  # rodapé
    # brasão (selo dourado com bisel e balança em relevo) + louros
    cx,cy,r=135,52,27
    for k,(rad,col) in enumerate(((r,(120,84,20)),(r-2,(190,146,44)),(r-4,(226,184,70)),(r-9,(170,126,36)),(r-11,(214,170,60)))): d.ellipse([cx-rad,cy-rad,cx+rad,cy+rad],fill=col)
    d.arc([cx-r+2,cy-r+2,cx+r-2,cy+r-2],200,300,fill=(255,236,150),width=2); d.arc([cx-r+3,cy-r+3,cx+r-3,cy+r-3],20,110,fill=(110,76,16),width=2)
    g1=(126,88,22); g2=(246,214,110)
    d.line([cx,cy-16,cx,cy+14],fill=g1,width=2); d.line([cx-1,cy-16,cx-1,cy+14],fill=g2); d.rectangle([cx-8,cy+14,cx+8,cy+17],fill=g1); d.line([cx-8,cy+14,cx+8,cy+14],fill=g2)
    d.line([cx-15,cy-8,cx+15,cy-8],fill=g1,width=2); d.line([cx-15,cy-9,cx+15,cy-9],fill=g2)
    for sx in (-15,15):
        d.line([cx+sx,cy-8,cx+sx-4,cy+4],fill=g1); d.line([cx+sx,cy-8,cx+sx+4,cy+4],fill=g1); d.pieslice([cx+sx-6,cy+1,cx+sx+6,cy+9],0,180,fill=g1); d.arc([cx+sx-6,cy+1,cx+sx+6,cy+9],0,180,fill=g2)
    for side in (-1,1):                                                              # ramos de louro
        for k in range(9):
            a_=math.radians(110+side*(k*13)); lx=cx+side*(r+5)+math.cos(a_)*3*side; ly=cy+14-k*4.5
            d.ellipse([lx-3,ly-2,lx+3,ly+2],fill=(56,112,52)); d.point((lx-side,ly-1),fill=(130,190,100))
    # dossel (cornija de madeira) e cadeira de espaldar alto com capitonê
    d.rectangle([76,98,194,112],fill=(124,82,46)); bevel(d,(76,98,194,112),(124,82,46),.26,2)
    for x in range(80,192,6): d.rectangle([x,112,x+3,116],fill=(96,62,34))                           # dentículos
    d.rectangle([90,116,180,252],fill=(66,20,26)); bevel(d,(90,116,180,252),(66,20,26),.3,2)
    for y in range(126,246,14):
        for x in range(98,176,14):
            xx=x+(7 if ((y-126)//14)%2 else 0)
            if xx<98 or xx>172: continue
            d.polygon([(xx,y-6),(xx+7,y),(xx,y+6),(xx-7,y)],outline=(104,34,42)); d.point((xx,y),fill=(214,170,60)); d.point((xx-1,y-1),fill=(255,230,140))
    for x in range(94,178,7): d.point((x,119),fill=(226,184,70)); d.point((x,249),fill=(226,184,70))
    # bandeiras
    for bx,c1 in ((8,(34,70,170)),(238,(178,28,44))):
        d.line([bx+14,56,bx+14,284],fill=(168,126,40),width=2); d.line([bx+13,56,bx+13,284],fill=(246,214,110)); d.ellipse([bx+11,50,bx+17,56],fill=(246,214,110),outline=(120,84,20))
        for y in range(70,158):
            wv=int(2*math.sin(y*.13)); 
            for x in range(bx+1,bx+25):
                u=(x-bx)/24; fold=math.sin((x-bx)*.9+y*.05)*.07; col=shade(c1,fold+(.08 if u<.35 else -.1 if u>.7 else 0)); rgb.putpixel((x+wv,y),col)
        d.polygon([(bx+1,158),(bx+13,168),(bx+25,158)],fill=shade(c1,-.12)); d.line([bx+1,70,bx+25,70],fill=(246,214,110))
        d.polygon([(bx+13,100),(bx+16,108),(bx+24,108),(bx+18,113),(bx+20,121),(bx+13,116),(bx+6,121),(bx+8,113),(bx+2,108),(bx+10,108)],fill=(246,214,110),outline=(150,110,30))
    # piso: tabuleiro de mármore em perspectiva (fuga no centro) com reflexo e juntas
    hf=H-300; yy,xx=np.mgrid[0:hf,0:W].astype(float); hz=-70.0            # horizonte virtual acima do piso -> perspectiva real
    z=1.0/((yy-hz)/200.0); col_=np.floor((xx-135)*z/22.0); row_=np.floor(z*5.0); chk=((col_+row_)%2==0)
    base=np.where(chk[...,None],np.array((150,118,84)),np.array((58,38,28))).astype(float)
    fade=np.clip(0.80+0.30*(yy/hf),0,1.05)[...,None]; base*=fade
    gx=np.abs(((xx-135)*z/22.0)%1.0); gy=np.abs((z*5.0)%1.0); joint=((gx<.045)|(gx>.955)|(gy<.05))
    base[joint]*=0.62; base[(chk)&((gy>.82)&(gy<.93))]*=1.07                               # juntas + brilho na borda dos ladrilhos claros
    rgb.paste(Image.fromarray(np.clip(base,0,255).astype(np.uint8)),(0,300))
    # tapete vermelho com bordado e franja
    d=ImageDraw.Draw(rgb)
    for y in range(300,H):
        u=(y-300)/(H-300); hw=int(24+u*92); c0=int(135-hw); c1=int(135+hw)
        base=shade((150,28,38),-.25+.3*u)
        d.line([c0,y,c1,y],fill=base)
        for x in range(c0,c1+1):
            if ((x//3+y//3)%7==0): rgb.putpixel((x,y),shade(base,.1))
        d.point((c0,y),fill=(226,184,70)); d.point((c1,y),fill=(226,184,70)); d.point((c0+3,y),fill=(250,224,130)); d.point((c1-3,y),fill=(250,224,130))
        if (y%9)==0: 
            for x in range(c0+6,c1-5,12): d.point((x,y),fill=(226,184,70)); d.point((x+1,y),fill=(226,184,70))
    # grade de madeira (balaustrada) em primeiro plano: balaústres torneados com luz/sombra
    d.rectangle([0,396,W,404],fill=(110,70,38)); d.line([0,396,W,396],fill=(196,146,84)); d.line([0,404,W,404],fill=(46,26,12))
    for x in range(2,W,8):
        for i in range(3): d.line([x+i,404,x+i,434],fill=shade((102,66,36),.18-.2*i))
        d.ellipse([x-1,412,x+5,420],fill=shade((110,72,40),.05)); d.point((x+1,414),fill=(198,148,86))
    d.rectangle([0,434,W,444],fill=(98,62,34)); d.line([0,434,W,434],fill=(190,140,80)); d.line([0,444,W,444],fill=(40,22,10))
    d.rectangle([0,444,W,H],fill=(36,22,18))
    im=rgb.convert('RGBA')
    # tribunas (desenho melhor: madeira, tampo inclinado, microfone com brilho, placa, papéis) — as mesmas posições de antes
    for x,label in ((8,'REU 1'),(208,'REU 2')): stand(im,x,label)
    return im
def stand(im,x,label):
    d=ImageDraw.Draw(im); from pxfont import pxtext
    w=wood(54,70,(96,60,34),seed=x,vertical=True); im.paste(w.convert('RGBA'),(x,300)); d=ImageDraw.Draw(im)
    d.rectangle([x,300,x+54,370],outline=(40,24,12),width=2)
    for i in range(3): d.rectangle([x+6+i*16,308,x+16+i*16,362],outline=(40,24,12),fill=(110,70,40)); bevel(d,(x+6+i*16,308,x+16+i*16,362),(110,70,40),.24,1)
    d.rectangle([x-4,288,x+58,302],fill=(150,98,54)); bevel(d,(x-4,288,x+58,302),(150,98,54),.3,2); d.rectangle([x-4,288,x+58,302],outline=(40,24,12))
    d.polygon([(x+6,288),(x+48,288),(x+46,276),(x+8,276)],fill=(232,226,210),outline=(90,80,70)); d.line([x+10,280,x+44,280],fill=(170,164,150)); d.line([x+10,283,x+40,283],fill=(170,164,150))   # papéis
    d.rectangle([x+14,252,x+40,274],fill=(110,76,44),outline=(40,24,12)); bevel(d,(x+14,252,x+40,274),(110,76,44),.22,1)
    d.line([x+27,252,x+27,238],fill=(70,72,82),width=2); d.line([x+26,252,x+26,239],fill=(180,184,196)); d.ellipse([x+23,233,x+31,241],fill=(60,62,72),outline=(20,20,26)); d.point((x+25,235),fill=(230,230,240))
    d.rectangle([x-2,370,x+56,378],fill=(70,44,24),outline=(40,24,12)); d.line([x-2,370,x+56,370],fill=(150,100,56))
    d.rectangle([x+8,321,x+46,333],fill=(60,36,18)); d.rectangle([x+8,321,x+46,321],fill=(150,100,54)); pxtext(im,label,x+27,324,1,(236,206,110))
def build_bench():
    return None

# ---------------- COZINHA (fita CAM 04) ----------------
def floor_persp(rgb,y0,c_a,c_b,hz,cw=26.0,rowk=5.0,fade0=.78):
    hf=H-y0; yy,xx=np.mgrid[0:hf,0:W].astype(float); z=1.0/((yy-hz)/200.0)
    col_=np.floor((xx-135)*z/cw); row_=np.floor(z*rowk); chk=((col_+row_)%2==0)
    base=np.where(chk[...,None],np.array(c_a),np.array(c_b)).astype(float); base*=np.clip(fade0+0.3*(yy/hf),0,1.05)[...,None]
    gx=np.abs(((xx-135)*z/cw)%1.0); gy=np.abs((z*rowk)%1.0); base[(gx<.04)|(gx>.96)|(gy<.05)]*=.62
    sh=np.exp(-((xx-135)/70.0)**2)*np.exp(-((yy-hf*.45)/(hf*.30))**2)*.30                         # reflexo da luz do teto no piso
    base=base*(1-sh[...,None])+np.array((220,236,230))*sh[...,None]
    rgb.paste(Image.fromarray(np.clip(base,0,255).astype(np.uint8)),(0,y0))
def build_kitchen():
    rgb=Image.new('RGB',(W,H),(90,110,106)); d=ImageDraw.Draw(rgb); rr=random.Random(11)
    # parede de azulejo brilhante: ladrilhos com junta, brilho no canto, sujeira esporádica e faixa decorativa
    for ty in range(0,230,12):
        for tx in range(0,W+12,12):
            off=6 if (ty//12)%2 else 0; x=tx-off; t=rr.uniform(-.05,.05); base=shade((150,176,168),t-(0.18*(1-ty/230.0)))
            d.rectangle([x,ty,x+10,ty+10],fill=base); d.line([x,ty,x+10,ty],fill=lighten(base,.28)); d.line([x,ty,x,ty+10],fill=lighten(base,.16)); d.point((x+2,ty+2),fill=(236,248,244))
            d.line([x,ty+10,x+10,ty+10],fill=darken(base,.18)); d.line([x+10,ty,x+10,ty+10],fill=darken(base,.14))
            if rr.random()<.04: d.rectangle([x+3,ty+4,x+8,ty+9],fill=darken(base,.10))
    for tx in range(0,W,12): d.rectangle([tx,96,tx+10,106],fill=(40,70,86)); d.line([tx,96,tx+10,96],fill=(86,120,138)); d.line([tx,106,tx+10,106],fill=(24,44,56))
    # luz fluorescente no teto + cone de luz
    d.rectangle([0,0,W,14],fill=(44,52,58)); d.line([0,14,W,14],fill=(120,134,140))
    for x0 in (30,150):
        d.rectangle([x0,3,x0+90,10],fill=(70,78,84)); d.rectangle([x0+4,5,x0+86,8],fill=(246,252,240)); d.line([x0+4,5,x0+86,5],fill=(255,255,255))
    # coifa e fogão (esquerda), com panela
    d.polygon([(6,40),(86,40),(98,84),(-6,84)],fill=(150,158,164)); d.line([6,40,86,40],fill=(220,228,232)); d.line([-6,84,98,84],fill=(70,76,84)); d.line([20,44,-2,82],fill=(196,204,210))
    d.rectangle([20,16,72,40],fill=(120,128,134)); bevel(d,(20,16,72,40),(120,128,134),.26,1)
    for x in range(26,68,6): d.line([x,18,x,38],fill=(96,104,110))
    # barra de utensílios pendurados com sombra na parede
    d.line([108,112,170,112],fill=(180,186,192)); d.line([108,113,170,113],fill=(70,76,84))
    for x,kind in ((114,'ladle'),(126,'whisk'),(140,'spat'),(154,'pan')):
        d.line([x+2,113,x+2,134],fill=(96,100,108)); 
        d.line([x+1,113,x+1,134],fill=(206,212,218))
        if kind=='ladle': d.ellipse([x-3,134,x+6,142],fill=(168,174,182),outline=(80,86,96))
        if kind=='whisk': d.ellipse([x-3,132,x+6,150],outline=(186,192,200)); d.line([x+1,132,x+1,150],fill=(186,192,200))
        if kind=='spat': d.rectangle([x-2,132,x+5,146],fill=(176,92,64),outline=(80,40,28))
        if kind=='pan': d.ellipse([x-6,132,x+10,146],fill=(60,64,72),outline=(20,22,26)); d.line([x+10,138,x+18,136],fill=(40,42,50),width=2)
        d.line([x+4,115,x+4,134],fill=(54,76,76))                                              # sombra na parede
    # prateleira de madeira com louça e potes
    sh_=wood(100,8,(120,78,40),seed=4); rgb.paste(sh_,(176,134)); d.line([176,134,276,134],fill=(206,152,84)); d.line([176,142,276,142],fill=(54,32,14))
    for x in (182,262): d.polygon([(x,142),(x+6,142),(x,152)],fill=(90,58,30))
    for i in range(5): d.ellipse([180+i*0,124-i*2,200,132-i*2],fill=lighten((220,224,230),-i*.04),outline=(120,126,140)) if i==0 else d.line([181,128-i*2,199,128-i*2],fill=(188,194,206))
    for x,c in ((208,(230,206,150)),(224,(180,70,60)),(242,(120,170,200))):
        d.rectangle([x,114,x+12,134],fill=c,outline=darken(c,.4)); d.rectangle([x+1,110,x+11,114],fill=(190,190,196),outline=(90,90,100)); d.line([x+2,116,x+2,130],fill=lighten(c,.4))
    # pia com torneira
    d.line([126,176,126,206],fill=(206,214,220),width=3); d.arc([112,166,140,194],180,360,fill=(206,214,220),width=3); d.line([112,180,112,188],fill=(206,214,220),width=3); d.rectangle([108,186,116,190],fill=(120,128,136)); d.line([127,176,127,206],fill=(90,98,106)); d.rectangle([122,206,132,212],fill=(150,158,164))
    # bancada de aço inox: tampo com reflexos, frente com portas, puxadores, rodapé escuro
    d.rectangle([0,226,W,244],fill=(168,178,184)); d.line([0,226,W,226],fill=(240,246,248)); d.line([0,244,W,244],fill=(76,84,92))
    for x in (30,92,170,230): d.line([x,229,x+22,229],fill=(255,255,255)); d.line([x+6,233,x+18,233],fill=(214,224,228))              # reflexos
    fr=Image.new('RGB',(W,86),(118,128,134)); fd=ImageDraw.Draw(fr)
    for i in range(0,W,68):
        fd.rectangle([i+2,4,i+64,74],fill=(130,140,146)); bevel(fd,(i+2,4,i+64,74),(130,140,146),.2,1)
        for y in range(8,72,2): fd.line([i+4,y,i+62,y],fill=shade((130,140,146),.05*math.sin(y*.9)))       # aço escovado
        fd.rectangle([i+28,10,i+38,12],fill=(214,222,226)); fd.line([i+28,12,i+38,12],fill=(60,66,74))     # puxador
    fd.rectangle([0,76,W,86],fill=(40,46,52)); fd.line([0,76,W,76],fill=(96,104,112))
    rgb.paste(fr,(0,244))
    d=ImageDraw.Draw(rgb); d.rectangle([116,214,142,226],fill=(104,112,120),outline=(50,56,64)); d.rectangle([120,217,138,222],fill=(22,26,32))     # cuba embutida
    # utensílios na bancada + respingos de creme (a trama)
    for x,y in ((38,226),(94,225),(180,226),(236,226)): d.ellipse([x-6,y-3,x+6,y+2],fill=(255,166,196),outline=(200,100,136)); d.point((x-2,y-2),fill=(255,226,240))
    d.ellipse([196,214,222,226],fill=(234,236,242),outline=(120,126,140)); d.ellipse([200,216,218,222],fill=(205,210,222))
    d.rectangle([226,212,246,226],fill=(168,174,182),outline=(80,86,96)); d.line([228,214,228,224],fill=(238,244,248))
    # piso brilhante em perspectiva
    floor_persp(rgb,330,(176,186,182),(48,56,58),-90.0,cw=44.0,rowk=2.6,fade0=.72)
    # carrinho de aço (onde o bolo repousa na cena da fita)
    d=ImageDraw.Draw(rgb); d.rectangle([198,300,266,306],fill=(184,194,200)); d.line([198,300,266,300],fill=(246,250,252)); d.line([198,306,266,306],fill=(70,78,86))
    for x in (202,260): d.line([x,306,x,344],fill=(150,160,166),width=2); d.ellipse([x-2,342,x+2,347],fill=(40,44,50))
    d.line([202,326,260,326],fill=(130,140,146),width=2)
    im=rgb.convert('RGBA')
    contact_shadow(im,232,348,38,5,110)
    return im
