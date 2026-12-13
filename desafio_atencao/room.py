"""Sala de festa em pixel art texturizada (grade nativa 270x480). Bonnie (sprite legado do canal) escondido atrás de uma pilha de caixas."""
import sys, math, random, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+"/legado_gfg")
import chars4 as C
NW,NH=270,480
hx=lambda h:tuple(int(h[i:i+2],16) for i in(1,3,5))
INK=hx('#07060e'); PINK=hx('#ff3d8b'); CY=hx('#38e0ff'); GOLD=hx('#e0a838'); PUR=hx('#4a2a78'); RED=hx('#8a1c34')
B0,B1,B2,B3=hx('#0d0b1e'),hx('#17142f'),hx('#211d44'),hx('#2c2760')           # rampa de tijolo (sombra→luz)
CB=(hx('#2a1c34'),hx('#47304c'),hx('#6a4a70'))                                  # papelão na rampa roxa (sombra, base, luz)
FX,FY=84,340; DY=48
R=random.Random(11)
def rect(d,b,c,o=None): d.rectangle(b,fill=c,outline=o)
def box(d,x,y,w,h,flaps=False,tape=True,tilt=0):
    """caixa de papelão em 3 tons, com fita, dobras e abas"""
    rect(d,[x,y,x+w,y+h],CB[1],CB[0]); rect(d,[x+1,y+1,x+3,y+h-1],CB[2]); rect(d,[x+w-5,y+1,x+w-1,y+h-1],CB[0]); d.line([x+1,y+1,x+w-1,y+1],fill=CB[2])
    for yy in range(y+4,y+h-2,6): d.line([x+4,yy,x+w-6,yy],fill=CB[0] if (yy//6)%2 else CB[1])
    if tape: rect(d,[x+w//2-3,y,x+w//2+3,y+h//2],hx('#50483c'),hx('#2c2630'))
    d.ellipse([x+w//2-7,y+h-12,x+w//2+7,y+h-6],fill=CB[0],outline=CB[2])         # alça
    if flaps:
        d.polygon([(x,y),(x+w//2,y),(x+w//2-4+tilt,y-14),(x-6+tilt,y-10)],fill=CB[2],outline=CB[0]); d.polygon([(x+w//2,y),(x+w,y),(x+w+7-tilt,y-12),(x+w//2+5-tilt,y-15)],fill=CB[1],outline=CB[0])
def plush(d,x,y,c=hx('#2c2a5a'),s=1):
    """pelúcia de coelho (isca: orelhas altas como o Bonnie)"""
    d.ellipse([x,y+10*s,x+12*s,y+24*s],fill=c,outline=INK); d.ellipse([x+1*s,y+2*s,x+11*s,y+14*s],fill=c,outline=INK)
    d.rectangle([x+2*s,y-8*s,x+4*s,y+3*s],fill=c); d.rectangle([x+8*s,y-8*s,x+10*s,y+3*s],fill=c); d.point((x+4*s,y+7*s),fill=hx('#9a9ad8')); d.point((x+8*s,y+7*s),fill=hx('#9a9ad8'))
def chair(d,x,y,c=hx('#1a1634')):
    d.rectangle([x,y,x+3,y+34],fill=c); d.rectangle([x+16,y,x+19,y+34],fill=c); d.rectangle([x,y+16,x+19,y+20],fill=hx('#241f46')); d.rectangle([x+1,y+20,x+18,y+22],fill=c); d.rectangle([x+1,y+22,x+2,y+44],fill=c); d.rectangle([x+17,y+22,x+18,y+44],fill=c)
def gift(d,x,y,w,h,c):
    d.rectangle([x,y,x+w,y+h],fill=c,outline=INK); d.rectangle([x+1,y+1,x+w//3,y+h-1],fill=tuple(min(255,v+22) for v in c)); d.rectangle([x+w-4,y+1,x+w-1,y+h-1],fill=tuple(int(v*.6) for v in c))
    d.rectangle([x+w//2-1,y,x+w//2+1,y+h],fill=hx('#d8c070')); d.rectangle([x,y+h//2-1,x+w,y+h//2+1],fill=hx('#d8c070')); d.polygon([(x+w//2,y),(x+w//2-6,y-5),(x+w//2-1,y)],fill=hx('#d8c070')); d.polygon([(x+w//2,y),(x+w//2+6,y-5),(x+w//2+1,y)],fill=hx('#d8c070'))
def mask(d,x,y):
    d.ellipse([x,y,x+12,y+14],fill=hx('#c8c0d0'),outline=INK); d.rectangle([x+3,y+4,x+4,y+6],fill=INK); d.rectangle([x+8,y+4,x+9,y+6],fill=INK); d.line([x+4,y+10,x+8,y+10],fill=INK)
def build0():
    im=Image.new("RGB",(NW,NH),INK); d=ImageDraw.Draw(im); rect(d,[0,0,NW,64],hx('#0a0912'))
    for r_,y in enumerate(range(64,252,9)):                                     # parede de tijolos
        for x in range(-8*(r_%2),NW,18):
            t=R.random(); c=B1 if t<.45 else B2 if t<.8 else B0 if t<.93 else B3
            rect(d,[x,y,x+16,y+7],c); d.line([x,y,x+16,y],fill=B3 if t>.3 else c); d.line([x,y+7,x+16,y+7],fill=B0)
            if R.random()<.05: rect(d,[x+4,y+2,x+11,y+6],INK)
    for _ in range(18): x=R.randint(4,260); y=R.randint(70,240); d.line([x,y,x+R.randint(-4,4),y+R.randint(6,16)],fill=B0)
    rect(d,[0,250,NW,292],hx('#1b0f2c')); [d.line([x,250,x,292],fill=hx('#2a1844')) for x in range(0,NW,10)]; d.line([0,250,NW,250],fill=PUR); d.line([0,251,NW,251],fill=hx('#150a22'))
    y=292; r=0                                                                    # piso (sala maior: vai até y=480)
    while y<NH:
        h=8+(y-292)//16
        for x in range(-20,NW,22):
            c=hx('#1b1833') if ((x//22)+r)%2 else hx('#0d0b1c'); rect(d,[x,y,x+21,y+h-1],c); d.line([x,y,x+21,y],fill=hx('#05040c')); d.line([x,y,x,y+h-1],fill=hx('#05040c'))
        y+=h; r+=1
    px=im.load()
    for yy in range(292,NH):
        for xx in range(NW):
            if (xx+yy)%2==0 and R.random()<.35 and yy<380: px[xx,yy]=tuple(max(0,v-6) for v in px[xx,yy])
    for _ in range(40): x=R.randint(0,260); y=R.randint(300,470); d.line([x,y,x+R.randint(3,10),y+R.randint(-1,1)],fill=hx('#241f40'))
    for _ in range(60): d.point((R.randint(0,269),R.randint(296,470)),fill=R.choice([PINK,CY,GOLD,hx('#7a4ac0')]))   # confete no chão
    # bandeirinhas e fiação
    for x0,x1,sag,col in((0,270,14,0),):
        for i in range(0,270,9):
            t=i/270; yy=int(68+sag*4*t*(1-t)); d.polygon([(i,yy),(i+7,yy),(i+3,yy+8)],fill=[hx('#7a2a5a'),hx('#2a5a7a'),hx('#8a7a2a'),hx('#4a2a8a')][(i//9)%4]); d.point((i+3,yy+3),fill=hx('#b8a8c8'))
    for x0,x1,sag in((8,92,26),(60,150,18),(150,262,30),(190,250,14)):
        pts=[(x0+(x1-x0)*t,80+sag*4*t*(1-t)+t*6) for t in [i/24 for i in range(25)]]; d.line(pts,fill=hx('#2c2a42'),width=1); [d.point((int(x),int(y)-1),fill=hx('#4a4868')) for x,y in pts[::5]]
    rect(d,[238,134,250,146],hx('#2a2640'),hx('#0a0914')); d.point((242,139),fill=INK); d.point((246,139),fill=INK)
    def poster(px_,py_,w,h,kind):
        rect(d,[px_,py_,px_+w,py_+h],hx('#c9bca8') if kind==0 else hx('#7a5aa0'),hx('#2a2030')); rect(d,[px_+1,py_+1,px_+w-1,py_+h-1],hx('#8c8272') if kind==0 else hx('#4c3478'))
        d.polygon([(px_+w,py_+h),(px_+w-12,py_+h),(px_+w,py_+h-14)],fill=B1); d.polygon([(px_,py_),(px_+9,py_),(px_,py_+8)],fill=B1)
        for tx,ty in((px_+w//2-5,py_-2),(px_+4,py_+h-4)): rect(d,[tx,ty,tx+10,ty+4],hx('#8a8466'))
        if kind==0:
            d.text((px_+w//2,py_+14),"CELEBRATE!",font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",7),fill=hx('#b02a60'),anchor="mm")
            d.polygon([(px_+w//2,py_+22),(px_+w//2+6,py_+36),(px_+w//2-6,py_+36)],fill=hx('#2a5a7a')); d.ellipse([px_+w//2-8,py_+36,px_+w//2+8,py_+50],fill=hx('#7a2a4a'))
        else:
            for k in range(7): d.point((px_+6+k*6,py_+8+(k*5)%20),fill=hx('#e0a838'))
            d.polygon([(px_+w//2,py_+14),(px_+w//2+10,py_+34),(px_+w//2-10,py_+34)],outline=hx('#9a7ac8'))
    poster(52,86,60,66,0); poster(126,98,38,50,1)
    d.ellipse([14,98,34,118],fill=hx('#c8c0b0'),outline=INK); d.line([24,108,24,101],fill=INK); d.line([24,108,29,110],fill=INK)   # relógio
    # prateleiras com máscaras, troféus, tambores e coelhos (iscas de orelhas)
    for sx,sy,sw in((60,176,64),(168,150,46),(170,190,50)):
        rect(d,[sx,sy,sx+sw,sy+3],hx('#3a2a54'),INK); rect(d,[sx+4,sy+3,sx+7,sy+8],hx('#241a3c')); rect(d,[sx+sw-8,sy+3,sx+sw-5,sy+8],hx('#241a3c'))
    mask(d,64,162); mask(d,80,162); plush(d,98,152,hx('#2e2c5e')); mask(d,114,162)
    for tx in(172,186,200): d.polygon([(tx,150),(tx+8,150),(tx+6,138),(tx+2,138)],fill=hx('#6a5a2a'),outline=INK); d.rectangle([tx+3,148,tx+5,150],fill=hx('#6a5a2a'))   # troféus
    d.ellipse([174,178,188,190],fill=hx('#7a2a3a'),outline=INK); d.ellipse([194,176,208,190],fill=hx('#2a3a7a'),outline=INK); plush(d,208,174,hx('#2a2a58'),1)
    # TV de tubo com estática (moldura; tela é dinâmica)
    rect(d,[228,98,258,128],hx('#1c1630'),INK); rect(d,[232,102,254,124],hx('#0a0a14'),B3)
    # arcade
    rect(d,[10,168,52,292],hx('#1c1238'),PUR); rect(d,[16,178,46,214],hx('#06121c'),CY); rect(d,[14,222,48,236],hx('#2a1a50')); d.ellipse([22,226,28,232],fill=RED); d.ellipse([34,226,40,232],fill=GOLD); rect(d,[18,248,44,292],hx('#150e2c')); rect(d,[10,160,52,168],hx('#2c1a5a'))
    # mesa de festa (fundo)
    rect(d,[66,268,146,276],hx('#4a2a62'),PUR)
    for x in range(66,146,8): rect(d,[x,276,x+3,296],hx('#7a3a6a')); rect(d,[x+4,276,x+7,296],hx('#e0c8d0') if (x//8)%2 else hx('#a85a88')); d.line([x,276,x,296],fill=hx('#3a1a44'))
    rect(d,[62,262,150,270],hx('#d0b8c0'),hx('#6a4a68')); d.line([62,262,150,262],fill=hx('#f0e0e4')); [d.line([x,263,x,269],fill=hx('#b898a4')) for x in range(66,150,6)]
    for px_ in(76,128): d.ellipse([px_,256,px_+14,263],fill=hx('#e8e0ea'),outline=hx('#6a6078')); d.ellipse([px_+3,257,px_+11,261],fill=hx('#b8b0c8'))
    for px_,pc in((96,hx('#c02a4a')),(114,hx('#2a6ac0'))): d.polygon([(px_,244),(px_+9,244),(px_+7,262),(px_+2,262)],fill=pc,outline=hx('#0a0614')); d.line([px_+2,246,px_+3,258],fill=hx('#f0a0b0'))
    for hxx,hc in((70,PINK),(150,CY),(104,GOLD)): d.polygon([(hxx,262),(hxx+9,262),(hxx+4,244)],fill=hc,outline=hx('#0a0614')); d.line([hxx+2,258,hxx+7,258],fill=(255,255,255)); d.line([hxx+3,252,hxx+6,252],fill=(255,255,255)); d.point((hxx+4,243),fill=(255,255,255))
    rect(d,[108,248,130,262],hx('#e0d0e0'),hx('#6a5a80')); rect(d,[110,242,128,250],PINK,hx('#6a1a40')); d.line([119,234,119,242],fill=GOLD); d.point((119,233),fill=hx('#ffd060'))
    gift(d,40,276,16,16,hx('#2a6a8a')); gift(d,28,282,12,10,hx('#8a2a5a'))
    plush(d,18,246,hx('#2a2a58'))
    # esconderijo: cabideiro, suportes e cordas
    d.line([166,196,164,292],fill=hx('#14102a'),width=3); rect(d,[158,192,174,200],hx('#14102a')); d.line([176,150,176,200],fill=hx('#18142c'),width=2); d.line([208,170,208,292],fill=hx('#16122c'),width=2); d.polygon([(201,172),(215,172),(208,160)],fill=hx('#1a1438'))
    # porta
    rect(d,[220,150,262,292],hx('#0b0916'),B3); rect(d,[228,162,254,214],hx('#05040a'),PUR); d.line([241,162,241,214],fill=PUR); d.line([228,188,254,188],fill=PUR); d.ellipse([250,240,254,244],fill=GOLD)
    for x in range(222,260,4): d.line([x,220,x,290],fill=hx('#120e24'))
    # lâmpadas pendentes (cone de luz fraco)
    for lx in(70,196):
        d.line([lx,64,lx,96],fill=hx('#2c2a42')); d.polygon([(lx-9,96),(lx+9,96),(lx+5,88),(lx-5,88)],fill=hx('#3a3050'),outline=INK); d.ellipse([lx-4,95,lx+4,100],fill=hx('#ffd890'))
    L=Image.new("RGB",im.size,(0,0,0)); ld=ImageDraw.Draw(L)
    for lx in(70,196): ld.polygon([(lx-5,100),(lx+5,100),(lx+46,300),(lx-46,300)],fill=(18,14,10))
    from PIL import ImageChops; im=ImageChops.add(im,L)
    px=im.load()
    for yy in range(64,292):                                                      # sombra funda no canto do esconderijo
        for xx in range(150,222):
            k=0.30*(1-abs(xx-186)/36); px[xx,yy]=tuple(int(v*(1-k)) for v in px[xx,yy])
    return im
def bonnie_sprite():
    s=C.classic("bonnie",prop=False); k=0.50; s=s.resize((int(s.width*k),int(s.height*k)),Image.LANCZOS)
    a=s.getchannel("A").point(lambda v:255 if v>110 else 0); s.putalpha(a); return s.crop(s.getbbox())
foxy_sprite=bonnie_sprite
def eye_pixels(s):
    a=np.array(s); m=(a[...,3]>0)&(a[...,0]>170)&(a[...,1]<100)&(a[...,2]<100); ys,xs=np.nonzero(m); sel=[(x,y) for x,y in zip(xs,ys) if y<s.height*.3]
    if not sel: return []
    xm=np.median([p[0] for p in sel]); L=[p for p in sel if p[0]<xm]; Rr=[p for p in sel if p[0]>=xm]
    pick=lambda g:min(g,key=lambda p:(p[1],p[0])) if g else None
    return [pick(L),pick(Rr)]
def tint(s,amt=.93):
    a=np.array(s).astype(float); sh=np.array([20,17,42.]); al=a[...,3]>0; lum=a[...,:3].mean(axis=2,keepdims=True)/255
    base=sh+np.array([40,34,84.])*lum*0.55
    a[...,:3]=np.where(al[...,None],a[...,:3]*(1-amt)+base*amt,a[...,:3]); return Image.fromarray(np.clip(a,0,255).astype(np.uint8),"RGBA")
def front0():
    """pilha irregular de caixas abertas, trapo pendurado, cabos e balões (mesma rampa roxa) na frente do esconderijo"""
    L=Image.new("RGBA",(NW,NH)); d=ImageDraw.Draw(L)
    box(d,146,264,30,28,flaps=True,tilt=2); box(d,200,262,24,30,flaps=False); box(d,172,252,36,40,flaps=True,tilt=-3); box(d,158,238,24,26,flaps=True,tilt=4); box(d,194,240,22,24,flaps=True,tilt=-2,tape=False)
    d.polygon([(168,224),(206,224),(210,252),(204,258),(198,250),(190,260),(182,250),(174,258),(166,250)],fill=hx('#17132c'),outline=hx('#0c0a1a'))   # trapo escuro pendurado
    for x in range(172,206,6): d.line([x,226,x+1,250],fill=hx('#241f44'))
    d.line([166,224,208,224],fill=hx('#2a2440'),width=2)
    plush(d,210,226,hx('#2a2858'),1)      # coelho de pelúcia ao lado: isca
    plush(d,151,226,hx('#28264e'),1); plush(d,224,236,hx('#2a2858'),1)    # mais iscas de orelhas
    d.rectangle([158,206,216,209],fill=hx('#1a1634')); d.line([158,210,216,210],fill=hx('#0c0a1a'))   # tábua baixa cruzando a testa
    d.rectangle([164,202,167,226],fill=hx('#17132c')); d.rectangle([206,200,209,226],fill=hx('#17132c'))   # montantes escuros nas laterais
    return L
def front_dyn0(n):
    """cabos, cordões e balões em movimento suave na frente do esconderijo"""
    L=Image.new("RGBA",(NW,NH)); d=ImageDraw.Draw(L)
    for x,sag in((178,26),(190,18),(204,22)):
        pts=[(x+8*math.sin(t*5+n*.05)+(x-186)*t*.3,180+t*sag*3) for t in [i/16 for i in range(17)]]; d.line(pts,fill=hx('#241f3c'),width=1)
    for bx,by,ph in((176,196,0),(212,206,2)):
        o=int(round(1.2*math.sin(n*.06+ph))); d.ellipse([bx+o,by,bx+9+o,by+12],fill=hx('#1a1634'),outline=hx('#2c2650')); d.line([bx+4+o,by+12,bx+3,by+34],fill=hx('#2c2650'))
    d.line([172,150,172,258],fill=hx('#1a1634'),width=1); d.line([199,150,199,244],fill=hx('#1a1634'),width=1)
    return L

# ================= versão 8: sala espelhada (esconderijo à esquerda e mais baixo), recepção e muito mais coisas =================
DW=(hx('#241632'),hx('#3e2652'),hx('#5c3c78')); GR=(hx('#10261a'),hx('#1a3e2a'),hx('#285c3c')); BRASS=(hx('#6a5018'),hx('#a07a2c'),hx('#d8b048'))
def fl(L): return L.transpose(Image.FLIP_LEFT_RIGHT)
def hhead(d,cx,cy,c=hx('#2e2a5e'),hc=hx('#9a9ad8')):
    """cabeça de coelho de fantasia (isca de orelhas)"""
    d.rectangle([cx-8,cy-22,cx-4,cy-4],fill=c,outline=INK); d.rectangle([cx+4,cy-22,cx+8,cy-4],fill=c,outline=INK); d.ellipse([cx-11,cy-8,cx+11,cy+12],fill=c,outline=INK)
    d.rectangle([cx-6,cy-1,cx-4,cy+1],fill=hc); d.rectangle([cx+4,cy-1,cx+6,cy+1],fill=hc); d.rectangle([cx-3,cy+5,cx+3,cy+8],fill=tuple(int(v*.7) for v in c),outline=INK)
def extras(im):
    d=ImageDraw.Draw(im)
    # --- parte de cima: grades de ventilação, caixa de fusíveis, prateleira alta, fantasias penduradas
    for vx in(150,64):
        rect(d,[vx,66,vx+26,76],hx('#0a0914'),hx('#3a3658'))
        for k in range(vx+3,vx+25,4): d.line([k,67,k,75],fill=hx('#2a2640'))
    rect(d,[56,96,82,124],hx('#2c2640'),hx('#0a0914')); rect(d,[60,100,78,120],hx('#14101e'),hx('#4a4668')); d.polygon([(78,100),(88,98),(88,122),(78,120)],fill=hx('#1c1830'),outline=hx('#0a0914')); d.line([62,110,76,110],fill=hx('#0a0614'))   # caixa de fusíveis entreaberta
    box(d,10,124,24,22,True); plush(d,36,126,hx('#2c2a5c')); box(d,226,138,24,22,True); plush(d,252,140,hx('#2a2858'))   # coisas em cima da porta e do arcade
    rect(d,[2,66,14,200],hx('#13102a')); [d.line([2,y,14,y],fill=hx('#241f44')) for y in range(80,200,12)]
    for hx_,hy_,ph in((34,84,0),(94,90,1),(196,74,2),(244,76,3)):
        d.line([hx_,66,hx_,hy_-18],fill=hx('#4a4668')); hhead(d,hx_,hy_)
    for bx,by,c in((236,150,hx('#2a1c58')),(246,144,hx('#4a1c48')),(256,152,hx('#1c2a58'))):   # balões no teto da direita
        d.ellipse([bx-7,by-9,bx+7,by+9],fill=c,outline=INK); d.line([bx,by+9,bx-2,by+30],fill=hx('#4a4668'))
    # --- recepção (frente, centro-direita): balcão em 3 tons, placa de sino, vão escuro com cabos
    rect(d,[126,328,266,336],DW[2],INK); d.line([126,329,266,329],fill=hx('#8a64a8'))                       # tampo
    rect(d,[128,336,264,392],DW[1],INK); rect(d,[128,336,136,392],DW[2]); rect(d,[256,336,264,392],DW[0])
    for x in range(140,256,16): rect(d,[x,342,x+11,386],DW[0],DW[2]); d.line([x+1,343,x+10,343],fill=DW[1])   # painéis
    rect(d,[168,346,222,388],hx('#080612'),BRASS[0]); [d.line([x,347,x+rng_,380],fill=hx('#1e1a36')) for x,rng_ in((176,3),(188,-2),(204,4))]   # vão escuro
    d.ellipse([186,358,204,384],fill=hx('#0c0a1a'))                                                         # sombra no vão
    rect(d,[128,336,264,339],BRASS[1]); rect(d,[190,328,200,336],BRASS[2],BRASS[0]); d.ellipse([192,331,198,335],fill=BRASS[2])                  # filete e placa de sino
    # --- coisas em cima do balcão
    rect(d,[134,296,160,322],hx('#241f3c'),INK); rect(d,[137,299,157,318],hx('#16241c'),hx('#06100a')); [d.line([137,y,157,y],fill=hx('#1e3a2a')) for y in range(301,318,4)]; rect(d,[142,322,152,328],hx('#241f3c'),INK)   # monitor de tubo
    d.polygon([(140,296),(150,296),(145,282)],fill=PINK,outline=INK); d.point((145,281),fill=(255,255,255))    # chapéu de festa no monitor
    d.ellipse([166,320,180,328],fill=BRASS[1],outline=BRASS[0]); rect(d,[163,326,183,329],BRASS[0],INK); d.point((173,319),fill=BRASS[2])     # sineta
    rect(d,[188,318,210,328],hx('#241c32'),INK); d.polygon([(190,318),(208,318),(204,310),(194,310)],fill=hx('#2c2440'),outline=INK); d.line([192,314,206,314],fill=hx('#4a4668'))   # telefone
    rect(d,[218,314,236,328],hx('#cfc4b4'),hx('#6a5a50')); [d.line([221,y,233,y],fill=hx('#8a7e70')) for y in(318,321,324)]; rect(d,[216,312,238,315],hx('#6a4a28'),INK)       # livro de visitas / prancheta
    d.line([246,328,248,306],fill=hx('#3a3658'),width=2); d.line([248,306,258,300],fill=hx('#3a3658'),width=2); d.polygon([(254,296),(266,302),(258,308)],fill=hx('#2c2440'),outline=INK)  # luminária
    rect(d,[238,320,246,328],hx('#4a2a62'),INK); [d.line([241+i,320,242+i,310],fill=c_) for i,c_ in((0,PINK),(2,CY),(4,GOLD))]     # copo com canetas
    plush(d,208,288,hx('#2c2a5c')); d.rectangle([212,310,218,318],fill=hx('#2c2a5c'))                         # coelho sentado
    box(d,236,288,24,24,True)
    # --- planta alta à esquerda (esconderijo clássico), cadeiras empilhadas e caixas
    d.polygon([(8,392),(36,392),(32,360),(12,360)],fill=hx('#4a2a62'),outline=INK); rect(d,[10,360,34,364],hx('#6a4a84'),INK)
    for ang,ln,c_ in((-70,40,GR[1]),(-40,52,GR[2]),(-90,56,GR[1]),(-120,46,GR[2]),(-145,38,GR[1]),(-20,30,GR[0]),(-160,26,GR[0])):
        ex,ey=22+ln*math.cos(math.radians(ang)),360+ln*math.sin(math.radians(ang)); mx,my=22+ln*.5*math.cos(math.radians(ang)+.5),360+ln*.5*math.sin(math.radians(ang)+.5)
        d.polygon([(22,360),(mx,my),(ex,ey),(mx+4,my+6)],fill=c_,outline=GR[0])
    for k in range(3): chair(d,98+k*3,330+k*5,hx('#1c1838'))
    box(d,2,300,26,22,False); box(d,4,282,22,20,True,False,3); box(d,30,306,18,16,False)
    gift(d,262,380,0,0,hx('#000000')) if False else None
    # --- chão de baixo (fora da área segura): mesa redonda, carrinho, tapete e manchas
    d.ellipse([150,420,236,444],fill=hx('#5a3a74'),outline=INK); d.ellipse([154,422,232,440],fill=hx('#7a5a94')); rect(d,[188,442,198,470],hx('#2a1c40')); d.ellipse([176,468,210,476],fill=hx('#1c1230'))
    d.ellipse([168,424,188,432],fill=hx('#e0d4c0'),outline=INK); d.ellipse([172,425,184,430],fill=hx('#c0482a'))
    rect(d,[38,420,80,432],hx('#8a2a3a'),INK); d.ellipse([42,430,52,440],fill=hx('#14101c'),outline=INK); d.ellipse([66,430,76,440],fill=hx('#14101c'),outline=INK); rect(d,[46,414,66,421],hx('#a0485a'),INK)
    gift(d,92,416,22,18,hx('#8a2a5a')); gift(d,118,422,18,14,hx('#2a6a8a')); gift(d,100,400,16,14,hx('#6a5a2a'))
    return im
def extras_dyn(n):
    """tela do monitor com estática, luminária tremendo, cabeças penduradas balançando e balões"""
    L=Image.new("RGBA",(NW,NH),(0,0,0,0)); d=ImageDraw.Draw(L); r=random.Random(n//2)
    for _ in range(22): x=r.randint(137,156); y=r.randint(299,317); v=r.choice([hx('#2c5a40'),hx('#1c3a2a'),hx('#3a7a54')]); d.point((x,y),fill=v)
    if (n//7)%9!=0: d.polygon([(254,300),(266,306),(290,330),(230,330)],fill=(60,52,20,26))
    for hx_,hy_,ph in((34,84,0),(94,90,1),(196,74,2),(244,76,3)):
        o=int(round(2*math.sin(n*.045+ph*2))); d.line([hx_,66,hx_+o,hy_-18],fill=hx('#4a4668'))
        d.rectangle([hx_-9+o,hy_-23,hx_+9+o,hy_+13],fill=(0,0,0,0))
        hhead(d,hx_+o,hy_)
    for bx,by,c in((100,214,hx('#2a1c58')),(110,208,hx('#4a1c48')),(120,216,hx('#1c2a58'))):
        o=int(round(1.5*math.sin(n*.05+bx))); d.ellipse([bx-7+o,by-9,bx+7+o,by+9],fill=c,outline=INK)
    # olhos pálidos de pelúcias piscando fora de sincronia com o animatrônico (iscas)
    for ex,ey,pp in((40,133,5),(256,147,19),(212,295,31),(108,347,11)):    # brilhos de iscas, fora de ritmo com os do Bonnie
        if (n+pp)%53<2: d.point((ex,ey),fill=(205,215,255)); d.point((ex+4,ey),fill=(205,215,255))
    return L
def build():
    im=build0().transpose(Image.FLIP_LEFT_RIGHT); o=build0()
    for (x0,y0,x1,y1) in((52,82,113,154),):
        im.paste(o.crop((x0,y0,x1,y1)),(NW-x1,y0))
    return extras2(extras(im))
def front():
    L=fl(front0()); out=Image.new("RGBA",L.size,(0,0,0,0)); out.paste(L,(0,DY)); return out
def front_dyn(n):
    L=fl(front_dyn0(n)); out=Image.new("RGBA",L.size,(0,0,0,0)); out.paste(L,(0,DY)); return out

# ================= versão 9: acabamento, luz, movimento =================
LAMPX,LAMPY=142,94
def lamp_frames(): return [int(97.5*k+.5) for k in range(1,10)]
def lamp_on(n):
    for f in lamp_frames():
        p=n-f
        if p in(0,1,3,4,5): return False
    return True
def extras2(im):
    d=ImageDraw.Draw(im)
    for side in(0,1):                                                        # cortinas de veludo nas bordas
        x0=0 if side==0 else NW-12
        for x in range(12):
            v=0.55+0.45*math.sin((x+side*3)*1.05); c=(int(54*v+16),int(14*v+4),int(46*v+22))
            d.line([x0+x,64,x0+x,300],fill=c)
        d.rectangle([x0,64,x0+11,72],fill=hx('#3a1230')); d.line([x0,72,x0+11,72],fill=hx('#6a2250'))
        for y in range(76,300,24): d.point((x0+(3 if side==0 else 8),y),fill=hx('#7a2a5a'))
    # luminária de teto central (a lâmpada que pisca) e bola de discoteca
    d.line([LAMPX,64,LAMPX,80],fill=hx('#4a4668'),width=1); d.polygon([(LAMPX-12,92),(LAMPX+12,92),(LAMPX+7,79),(LAMPX-7,79)],fill=hx('#3a3258'),outline=INK); d.line([LAMPX-10,90,LAMPX+10,90],fill=hx('#6a5a98')); d.rectangle([LAMPX-2,76,LAMPX+2,80],fill=hx('#2a2440'))
    d.line([176,64,176,76],fill=hx('#4a4668'))
    # sombras de contato e poças de luz no chão
    L=Image.new("RGBA",im.size,(0,0,0,0)); ld=ImageDraw.Draw(L)
    for (x0,y0,x1,y1) in((124,386,268,402),(40,336,126,352),(0,386,44,400),(130,293,206,300)): ld.ellipse([x0,y0,x1,y1],fill=(0,0,0,90))
    for (cx,cy,rx,ry,a) in((74,318,46,14,22),(200,322,50,15,22),(142,336,60,16,28)): ld.ellipse([cx-rx,cy-ry,cx+rx,cy+ry],fill=(255,206,120,a))
    im.paste(Image.alpha_composite(im.convert("RGBA"),L).convert("RGB"))
    d=ImageDraw.Draw(im)
    for x in range(124,268,6): d.point((x,330),fill=hx('#8a64a8'))                      # brilho no tampo do balcão
    d.line([132,232,132,246],fill=hx('#5a4a78'),width=1)                               # haste do cata-vento
    return im
def dyn2(n):
    L=Image.new("RGBA",(NW,NH),(0,0,0,0)); d=ImageDraw.Draw(L); on=lamp_on(n)
    # lâmpada
    if on:
        d.ellipse([LAMPX-6,89,LAMPX+6,99],fill=(255,244,190,255)); d.ellipse([LAMPX-3,91,LAMPX+3,97],fill=(255,255,255,255))
    else: d.ellipse([LAMPX-6,89,LAMPX+6,99],fill=(70,60,80,255)); d.ellipse([LAMPX-3,91,LAMPX+3,97],fill=(100,90,110,255))
    # bola de discoteca girando + manchas de luz
    rot=n*.07; cx,cy=176,86; d.ellipse([cx-9,cy-9,cx+9,cy+9],fill=(120,118,150,255),outline=(30,26,56,255))
    for i in range(7):
        a=rot+i*0.9; c=math.cos(a)
        if c>0.1:
            x=cx+int(8*math.sin(a)); 
            for j,yy in enumerate(range(cy-7,cy+8,4)): d.rectangle([x-1,yy,x,yy+1],fill=(230,230,255,255) if (i+j+n//4)%3==0 else (170,170,210,255))
    cols=[(255,80,150),(80,230,255),(255,220,90),(160,110,255)]
    for i in range(14):
        a=rot*1.3+i*2*math.pi/14; r=40+22*((i*7)%5); x=int(cx+r*math.cos(a)*1.1); y=int(150+ r*math.sin(a)*.7)
        if 70<y<290 and 8<x<262: d.rectangle([x,y,x+1,y+1],fill=cols[i%4]+(120,))
    # relógio: ponteiro dos segundos
    a=n/30*2*math.pi/1.0*0.5; d.line([246,108,246+int(7*math.sin(a)),108-int(7*math.cos(a))],fill=(60,20,30,255)); d.point((246,108),fill=(20,10,20,255))
    # TV de tubo: carinha piscando
    d.rectangle([16,102,38,124],fill=(10,26,22,255)); 
    for y in range(103,124,3): d.line([16,y,38,y],fill=(16,40,32,255))
    by=102+(n//2)%22; d.line([16,by,38,by],fill=(30,90,64,255))
    bl=(n%80)<4
    for ex in(22,32): d.rectangle([ex,109,ex+2,111 if not bl else 109],fill=(110,255,190,255))
    d.line([23,117,31,117],fill=(110,255,190,255)); 
    if (n//40)%2: d.point((22,116),fill=(110,255,190,255)); d.point((32,116),fill=(110,255,190,255))
    # fliperama: mini-jogo de invasores
    d.rectangle([225,179,253,213],fill=(6,18,28,255))
    ox=int(3*math.sin(n*.09)); 
    for r_ in range(3):
        for c_ in range(5):
            if not((n//50+r_+c_)%7==0 and r_==2): d.rectangle([228+c_*5+ox,184+r_*5,230+c_*5+ox,185+r_*5],fill=[(255,90,150,255),(90,230,255,255),(255,220,90,255)][r_])
    px_=232+int(10*math.sin(n*.05)); d.rectangle([px_,208,px_+3,209],fill=(120,255,160,255)); d.point((px_+1,207),fill=(120,255,160,255))
    if (n//6)%3==0: d.line([px_+1,206,px_+1,198],fill=(255,255,255,255))
    # fios de luzes pisca-pisca na porta e letreiro do fliperama correndo
    pts=[(8+i*5,150) for i in range(9)]+[(50,150+i*5) for i in range(1,28)]+[(8,150+i*5) for i in range(1,28)]
    for k,(x,y) in enumerate(pts):
        c=cols[(k+n//10)%4]; on_=((k*5+n//5)%7)<5; d.rectangle([x,y,x+1,y+1],fill=c+(255 if on_ else 70,))
    for k,x in enumerate(range(220,260,5)): d.rectangle([x,157,x+1,158],fill=(255,230,120,255) if (k+n//4)%3==0 else (90,60,30,255))
    # cata-vento girando na mesa da festa
    for k in range(4):
        a=n*.25+k*math.pi/2; d.polygon([(132,232),(132+int(6*math.cos(a)),232+int(6*math.sin(a))),(132+int(6*math.cos(a+.7)),232+int(6*math.sin(a+.7)))],fill=[(255,90,150,255),(90,230,255,255)][k%2])
    # robô de corda andando e bolinha quicando no chão da frente
    t=(n*0.7)%240; rx=8+int(t if t<120 else 240-t); step=(n//5)%2
    d.rectangle([rx,364,rx+9,376],fill=(150,60,70,255),outline=(20,8,16,255)); d.rectangle([rx+2,358,rx+7,364],fill=(190,110,100,255),outline=(20,8,16,255)); d.point((rx+3,361),fill=(255,230,120,255)); d.point((rx+6,361),fill=(255,230,120,255))
    d.line([rx+2,376,rx+2,380+step],fill=(30,20,40,255)); d.line([rx+7,376,rx+7,381-step],fill=(30,20,40,255)); d.line([rx+5,356,rx+5,353],fill=(200,200,210,255))
    bx=int(24+60*abs(math.sin(n*.012))); by=382-int(16*abs(math.sin(n*.2))); d.ellipse([bx,by-6,bx+6,by],fill=(220,60,100,255),outline=(20,8,16,255)); d.point((bx+2,by-4),fill=(255,200,220,255))
    # serpentinas penduradas na frente da cabeça do esconderijo (quebram a silhueta)
    d.rectangle([56,246,112,248],fill=(30,24,60,255))
    for k,x in enumerate(range(58,112,2)):
        sw=int(round(1.4*math.sin(n*.05+x*.35))); c=[(42,34,86),(66,26,70),(26,24,56),(52,44,96)][k%4]; ln=22+(k*7)%14
        d.line([x+sw,248,x+sw,248+ln],fill=c+(255,))
    return L
GLOW=None
def glow():
    global GLOW
    if GLOW is None:
        g=Image.new("RGBA",(NW,NH),(0,0,0,0)); gd=ImageDraw.Draw(g)
        for r,a in((70,7),(54,8),(40,9),(28,10),(18,14)): gd.ellipse([LAMPX-r,LAMPY-r,LAMPX+r,LAMPY+r],fill=(255,214,140,a))
        GLOW=g
    return GLOW
def vignette():
    y,x=np.mgrid[0:NH,0:NW]; r=np.sqrt(((x-135)/150.0)**2+((y-250)/260.0)**2); return np.clip(1.08-0.38*r**1.6,0.62,1.0)[...,None]
