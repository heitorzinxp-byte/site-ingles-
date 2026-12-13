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
FX,FY=186,292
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
def build():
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
    # ===== primeiro plano (piso): mesa redonda, cadeiras, pizzas, presentes, lixeira, carrinho
    d.ellipse([22,332,102,352],fill=hx('#5a3a74'),outline=INK); d.ellipse([26,334,98,348],fill=hx('#7a5a94')); rect(d,[58,350,66,380],hx('#2a1c40')); d.ellipse([46,378,78,386],fill=hx('#1c1230'))
    d.ellipse([34,336,52,344],fill=hx('#e0d4c0'),outline=INK); d.ellipse([38,337,48,342],fill=hx('#c0482a')); [d.point(p,fill=hx('#802010')) for p in((41,339),(44,340),(45,338))]   # pizza
    d.ellipse([58,336,76,344],fill=hx('#e8e0ea'),outline=INK); d.polygon([(82,338),(88,338),(85,328)],fill=PINK,outline=INK); d.polygon([(70,334),(76,334),(73,324)],fill=CY,outline=INK)
    for cx_,cy_ in((12,344),(100,344)): d.polygon([(cx_,cy_),(cx_+6,cy_),(cx_+5,cy_-14),(cx_+1,cy_-14)],fill=RED if cx_<50 else hx('#2a4a8a'),outline=INK)
    chair(d,-4,316); chair(d,108,320)
    for k,(bx,by,bw,bh) in enumerate(((120,352,30,8),(122,360,26,8),(121,368,28,8))): rect(d,[bx,by,bx+bw,by+bh],CB[1],CB[0]); d.line([bx+1,by+1,bx+bw-1,by+1],fill=CB[2]); d.ellipse([bx+bw//2-6,by+2,bx+bw//2+6,by+6],fill=hx('#b8482a') if k==0 else CB[0])   # caixas de pizza
    gift(d,196,352,26,22,hx('#8a2a5a')); gift(d,224,358,22,16,hx('#2a6a8a')); gift(d,206,334,20,16,hx('#6a5a2a')); gift(d,232,340,16,16,hx('#2a8a5a')); plush(d,248,342,hx('#2c2a5a'))
    rect(d,[156,330,176,368],hx('#44445a'),INK); rect(d,[154,326,178,331],hx('#5a5a72'),INK); d.line([160,332,160,366],fill=hx('#2a2a40')); d.line([166,332,166,366],fill=hx('#2a2a40')); [d.line([x,326,x+4,316],fill=hx('#2a2640')) for x in(160,168,172)]   # lixeira com fios
    rect(d,[84,396,122,410],hx('#8a2a3a'),INK); d.ellipse([88,408,98,418],fill=hx('#14101c'),outline=INK); d.ellipse([108,408,118,418],fill=hx('#14101c'),outline=INK); rect(d,[92,390,110,397],hx('#a0485a'),INK)   # carrinho de brinquedo
    d.ellipse([20,404,44,414],fill=hx('#0a0814')); d.ellipse([160,420,200,432],fill=hx('#0a0814'))   # manchas escuras no chão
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
def front():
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
def front_dyn(n):
    """cabos, cordões e balões em movimento suave na frente do esconderijo"""
    L=Image.new("RGBA",(NW,NH)); d=ImageDraw.Draw(L)
    for x,sag in((178,26),(190,18),(204,22)):
        pts=[(x+8*math.sin(t*5+n*.05)+(x-186)*t*.3,180+t*sag*3) for t in [i/16 for i in range(17)]]; d.line(pts,fill=hx('#241f3c'),width=1)
    for bx,by,ph in((176,196,0),(212,206,2)):
        o=int(round(1.2*math.sin(n*.06+ph))); d.ellipse([bx+o,by,bx+9+o,by+12],fill=hx('#1a1634'),outline=hx('#2c2650')); d.line([bx+4+o,by+12,bx+3,by+34],fill=hx('#2c2650'))
    d.line([172,150,172,258],fill=hx('#1a1634'),width=1); d.line([199,150,199,244],fill=hx('#1a1634'),width=1)
    return L
