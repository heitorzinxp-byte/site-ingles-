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
def build():
    im=Image.new("RGB",(NW,NH),INK); d=ImageDraw.Draw(im); rect(d,[0,0,NW,64],hx('#0a0912'))
    # --- parede de tijolos desgastada (3 tons + argamassa)
    for r_,y in enumerate(range(64,252,9)):
        for x in range(-8*(r_%2),NW,18):
            t=R.random(); c=B1 if t<.45 else B2 if t<.8 else B0 if t<.93 else B3
            rect(d,[x,y,x+16,y+7],c); d.line([x,y,x+16,y],fill=B3 if t>.3 else c); d.line([x,y+7,x+16,y+7],fill=B0)
            if R.random()<.05: rect(d,[x+4,y+2,x+11,y+6],INK)                    # tijolo faltando
    for _ in range(14): x=R.randint(4,260); y=R.randint(70,240); d.line([x,y,x+R.randint(-4,4),y+R.randint(6,16)],fill=B0)   # rachaduras
    rect(d,[0,250,NW,292],hx('#1b0f2c')); [d.line([x,250,x,292],fill=hx('#2a1844')) for x in range(0,NW,10)]; d.line([0,250,NW,250],fill=PUR); d.line([0,251,NW,251],fill=hx('#150a22'))
    # --- piso quadriculado com rejunte e dithering
    y=292; r=0
    while y<NH:
        h=8+(y-292)//16
        for x in range(-20,NW,22):
            c=hx('#1b1833') if ((x//22)+r)%2 else hx('#0d0b1c'); rect(d,[x,y,x+21,y+h-1],c); d.line([x,y,x+21,y],fill=hx('#05040c')); d.line([x,y,x,y+h-1],fill=hx('#05040c'))
        y+=h; r+=1
    px=im.load()
    for yy in range(292,NH):
        for xx in range(NW):
            if (xx+yy)%2==0 and R.random()<.35 and yy<380: px[xx,yy]=tuple(max(0,v-6) for v in px[xx,yy])
    for _ in range(26): x=R.randint(0,260); y=R.randint(300,470); d.line([x,y,x+R.randint(3,10),y+R.randint(-1,1)],fill=hx('#241f40'))   # riscos
    # --- fiação pendurada e tomada
    for x0,x1,sag in((8,92,26),(60,150,18),(150,262,30),(190,250,14)):
        pts=[(x0+(x1-x0)*t,64+sag*4*t*(1-t)+t*6) for t in [i/24 for i in range(25)]]; d.line(pts,fill=hx('#2c2a42'),width=1); d.line([(x,y+1) for x,y in pts],fill=hx('#0a0914'),width=1)
        [d.point((int(x),int(y)-1),fill=hx('#4a4868')) for x,y in pts[::5]]
    rect(d,[238,130,250,142],hx('#2a2640'),hx('#0a0914')); d.point((242,135),fill=INK); d.point((246,135),fill=INK)
    # --- cartazes rasgados de pizzaria
    def poster(px_,py_,w,h,kind):
        rect(d,[px_,py_,px_+w,py_+h],hx('#c9bca8') if kind==0 else hx('#7a5aa0'),hx('#2a2030')); rect(d,[px_+1,py_+1,px_+w-1,py_+h-1],hx('#8c8272') if kind==0 else hx('#4c3478'))
        d.polygon([(px_+w,py_+h),(px_+w-12,py_+h),(px_+w,py_+h-14)],fill=B1)          # canto rasgado
        d.polygon([(px_,py_),(px_+9,py_),(px_,py_+8)],fill=B1)
        for tx,ty in((px_+w//2-5,py_-2),(px_+4,py_+h-4)): rect(d,[tx,ty,tx+10,ty+4],hx('#8a8466'))   # fita
        if kind==0:
            f=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",7); d.text((px_+w//2,py_+14),"CELEBRATE!",font=f,fill=hx('#b02a60'),anchor="mm")
            d.polygon([(px_+w//2,py_+22),(px_+w//2+6,py_+36),(px_+w//2-6,py_+36)],fill=hx('#2a5a7a')); d.ellipse([px_+w//2-8,py_+36,px_+w//2+8,py_+50],fill=hx('#7a2a4a'))
        else:
            for k in range(7): d.point((px_+6+k*6,py_+8+(k*5)%20),fill=hx('#e0a838'))
            d.polygon([(px_+w//2,py_+14),(px_+w//2+10,py_+34),(px_+w//2-10,py_+34)],outline=hx('#9a7ac8'))
    poster(52,86,60,66,0); poster(126,98,38,50,1)
    # --- porta
    rect(d,[220,150,262,292],hx('#0b0916'),B3); rect(d,[228,162,254,214],hx('#05040a'),PUR); d.line([241,162,241,214],fill=PUR); d.line([228,188,254,188],fill=PUR); d.ellipse([250,240,254,244],fill=GOLD)
    for x in range(222,260,4): d.line([x,220,x,290],fill=hx('#120e24'))
    # --- arcade
    rect(d,[10,168,52,292],hx('#1c1238'),PUR); rect(d,[16,178,46,214],hx('#06121c'),CY); rect(d,[14,222,48,236],hx('#2a1a50')); d.ellipse([22,226,28,232],fill=RED); d.ellipse([34,226,40,232],fill=GOLD); rect(d,[18,248,44,292],hx('#150e2c')); rect(d,[10,160,52,168],hx('#2c1a5a'))
    # --- mesa com toalha texturizada
    rect(d,[66,268,146,276],hx('#4a2a62'),PUR)
    for x in range(66,146,8): rect(d,[x,276,x+3,296],hx('#7a3a6a')); rect(d,[x+4,276,x+7,296],hx('#e0c8d0') if (x//8)%2 else hx('#a85a88'))   # toalha listrada caindo
    for x in range(66,146,8): d.line([x,276,x,296],fill=hx('#3a1a44'))
    rect(d,[62,262,150,270],hx('#d0b8c0'),hx('#6a4a68')); d.line([62,262,150,262],fill=hx('#f0e0e4')); [d.line([x,263,x,269],fill=hx('#b898a4')) for x in range(66,150,6)]
    for px_ in(76,128):   # pratos
        d.ellipse([px_,256,px_+14,263],fill=hx('#e8e0ea'),outline=hx('#6a6078')); d.ellipse([px_+3,257,px_+11,261],fill=hx('#b8b0c8'))
    for px_,pc in((96,hx('#c02a4a')),(114,hx('#2a6ac0'))):   # copos
        d.polygon([(px_,244),(px_+9,244),(px_+7,262),(px_+2,262)],fill=pc,outline=hx('#0a0614')); d.line([px_+2,246,px_+3,258],fill=hx('#f0a0b0'))
    rect(d,[82,244,100,252],hx('#d8c8e0'),W:=hx('#6a5a80')) if False else None
    for hxx,hc in((70,PINK),(150,CY),(104,GOLD)):   # chapéus de festa listrados com pompom
        d.polygon([(hxx,262),(hxx+9,262),(hxx+4,244)],fill=hc,outline=hx('#0a0614')); d.line([hxx+2,258,hxx+7,258],fill=(255,255,255)); d.line([hxx+3,252,hxx+6,252],fill=(255,255,255)); d.point((hxx+4,243),fill=(255,255,255))
    rect(d,[108,248,130,262],hx('#e0d0e0'),hx('#6a5a80')); rect(d,[110,242,128,250],PINK,hx('#6a1a40')); d.line([119,234,119,242],fill=GOLD); d.point((119,233),fill=hx('#ffd060'))   # bolo
    # presentes com fita (esquerda da mesa)
    for gx,gy,gw,gh,gc in((52,276,16,16,hx('#2a6a8a')),(40,282,12,10,hx('#8a2a5a'))):
        rect(d,[gx,gy,gx+gw,gy+gh],gc,hx('#0a0614')); rect(d,[gx+gw//2-1,gy,gx+gw//2+1,gy+gh],hx('#e0c868')); rect(d,[gx,gy+gh//2-1,gx+gw,gy+gh//2+1],hx('#e0c868')); d.line([gx+1,gy+1,gx+gw-1,gy+1],fill=tuple(min(255,v+40) for v in gc))
    # balões e pelúcia
    for bx,by,bc in((92,196,RED),(100,204,PUR),(86,208,hx('#1c3a6a'))):
        d.ellipse([bx,by,bx+11,by+14],fill=bc,outline=INK); d.point((bx+3,by+3),fill=tuple(min(255,v+60) for v in bc)); d.line([bx+5,by+14,98,244],fill=hx('#3a3258'))
    d.ellipse([20,252,30,266],fill=hx('#2a2a58')); d.rectangle([21,242,23,253],fill=hx('#2a2a58')); d.rectangle([27,242,29,253],fill=hx('#2a2a58'))     # coelho de pelúcia (decoy)
    # decoys na região do esconderijo: cabideiro, esfregão, suporte
    d.line([166,196,164,292],fill=hx('#14102a'),width=3); rect(d,[158,192,174,200],hx('#14102a')); d.line([176,150,176,200],fill=hx('#18142c'),width=2)
    d.line([208,170,208,292],fill=hx('#16122c'),width=2); d.polygon([(201,172),(215,172),(208,160)],fill=hx('#1a1438'))
    # sombra funda no canto
    px=im.load()
    for yy in range(64,292):
        for xx in range(150,222):
            k=0.30*(1-abs(xx-186)/36); px[xx,yy]=tuple(int(v*(1-k)) for v in px[xx,yy])
    return im
def bonnie_sprite():
    s=C.classic("bonnie",prop=False); k=0.58; s=s.resize((int(s.width*k),int(s.height*k)),Image.LANCZOS)
    a=s.getchannel("A").point(lambda v:255 if v>110 else 0); s.putalpha(a); return s.crop(s.getbbox())
foxy_sprite=bonnie_sprite
def eye_pixels(s):
    a=np.array(s); m=(a[...,3]>0)&(a[...,0]>170)&(a[...,1]<100)&(a[...,2]<100); ys,xs=np.nonzero(m); sel=[(x,y) for x,y in zip(xs,ys) if y<s.height*.3]
    if not sel: return []
    xm=np.median([p[0] for p in sel]); L=[p for p in sel if p[0]<xm]; Rr=[p for p in sel if p[0]>=xm]
    pick=lambda g:min(g,key=lambda p:(p[1],p[0])) if g else None
    return [pick(L),pick(Rr)]
def tint(s,amt=.84):
    a=np.array(s).astype(float); sh=np.array([20,17,42.]); al=a[...,3]>0; lum=a[...,:3].mean(axis=2,keepdims=True)/255
    base=sh+np.array([40,34,84.])*lum*0.55
    a[...,:3]=np.where(al[...,None],a[...,:3]*(1-amt)+base*amt,a[...,:3]); return Image.fromarray(np.clip(a,0,255).astype(np.uint8),"RGBA")
def front():
    """pilha irregular de caixas abertas, abas, cabos e balões na frente do esconderijo (mesma rampa roxa)"""
    L=Image.new("RGBA",(NW,NH)); d=ImageDraw.Draw(L)
    box(d,146,262,30,30,flaps=True,tilt=2); box(d,200,258,24,34,flaps=False); box(d,172,244,36,48,flaps=True,tilt=-3); box(d,160,226,24,22,flaps=True,tilt=4)
    box(d,196,238,20,22,flaps=False,tape=False)
    d.polygon([(214,222),(224,226),(222,232),(212,230)],fill=CB[2],outline=CB[0])
    for x,sag in((178,26),(190,18),(204,22)):          # cabos pendurados cruzando a cabeça/orelhas
        pts=[(x+8*math.sin(t*5)+ (x-186)*t*.3,180+t*sag*3+0) for t in [i/16 for i in range(17)]]
        d.line(pts,fill=hx('#241f3c'),width=1)
    for bx,by in((176,196),(210,200)):                 # balões escuros com cordão
        d.ellipse([bx,by,bx+9,by+12],fill=hx('#1a1634'),outline=hx('#2c2650')); d.line([bx+4,by+12,bx+3,by+30],fill=hx('#2c2650'))
    d.line([172,150,172,258],fill=hx('#1a1634'),width=1); d.line([199,150,199,244],fill=hx('#1a1634'),width=1)   # cordas
    return L
