"""Circus Baby — pixel art procedural (nativo 2x). 3 vistas: frente, perfil, costas. Luz vinda da esquerda, contorno escuro, rampas de cor por material."""
import math,random,numpy as np
from PIL import Image,ImageDraw
CW,CH=180,340; CX=90
OUT=(46,18,32)
C=dict(skin=(246,232,216),skin_s=(214,190,176),hair=(214,72,40),hair_d=(150,38,30),hair_l=(246,126,70),red=(204,34,52),red_d=(140,20,38),red_l=(244,90,100),
       white=(240,236,238),grey=(176,172,186),grey_d=(116,112,130),dark=(52,46,60),green=(86,206,120),green_d=(30,120,80),pink=(244,130,150),gold=(240,190,60),blue=(70,130,220))
def shade(c,k): return tuple(int(np.clip(v+(255-v)*k if k>0 else v*(1+k),0,255)) for v in c)
def ell(d,cx,cy,rx,ry,fill): d.ellipse([cx-rx,cy-ry,cx+rx,cy+ry],fill=fill)
def draw_body(d,view):
    f=view=='front'; s=view=='side'; b=view=='back'
    sx=0 if not s else -8
    # pernas/botas
    for k,(lx) in enumerate((CX-17,CX+17) if not s else (CX-6,CX+2)):
        d.rectangle([lx-11,226,lx+11,300],fill=C['white']); d.rectangle([lx-11,238,lx+11,246],fill=C['red']); d.rectangle([lx-11,262,lx+11,268],fill=C['red'])   # meia com listras
        d.rectangle([lx-13,296,lx+14,326],fill=C['red']); d.rectangle([lx-13,318,lx+16,332],fill=C['white']); d.rectangle([lx-8,300,lx+8,302],fill=C['white'])             # botas com sola
        for y in (304,310): d.line([lx-6,y,lx+6,y],fill=C['red_d'])
    # saia em camadas com bolinhas
    for k,(y0,w,col) in enumerate(((176,52,C['red']),(194,62,C['red_l']),(212,70,C['red']))):
        ww=w if not s else int(w*.62)
        d.polygon([(CX+sx-ww+6,y0),(CX+sx+ww-6,y0),(CX+sx+ww,y0+30),(CX+sx-ww,y0+30)],fill=col)
        for x in range(CX+sx-ww+6,CX+sx+ww-4,12): d.polygon([(x,y0+30),(x+6,y0+36),(x+12,y0+30)],fill=C['white'])
        d.rectangle([CX+sx-ww+4,y0,CX+sx+ww-4,y0+3],fill=C['red_d'])
        for x in range(CX+sx-ww+10,CX+sx+ww-8,14): d.line([x,y0+4,x-2,y0+28],fill=C['red_d'])
        for x in range(CX+sx-ww+12,CX+sx+ww-6,16):
            for y in (y0+8,y0+20): d.ellipse([x-2,y-2,x+2,y+2],fill=C['white'])
    # torso: corpete vermelho, centro branco, cintura preta
    tw=34 if not s else 20
    d.polygon([(CX+sx-tw,118),(CX+sx+tw,118),(CX+sx+tw-6,176),(CX+sx-tw+6,176)],fill=C['white'])
    d.polygon([(CX+sx-tw+3,128),(CX+sx+tw-3,128),(CX+sx+tw-8,172),(CX+sx-tw+8,172)],fill=C['red'])
    if f:
        d.line([CX,128,CX,172],fill=C['dark']); 
        for y in (138,150,162): d.ellipse([CX-3,y-2,CX+3,y+2],fill=C['white'])
        d.polygon([(CX-18,128),(CX,138),(CX+18,128),(CX+18,134),(CX,146),(CX-18,134)],fill=C['white'])
        d.rectangle([CX-9,160,CX+9,170],fill=C['gold'],outline=(150,100,20)); d.polygon([(CX,161),(CX+2,165),(CX+6,165),(CX+3,168),(CX+4,172),(CX,169),(CX-4,172),(CX-3,168),(CX-6,165),(CX-2,165)],fill=(255,236,150))
    if b: d.line([CX,122,CX,174],fill=C['grey_d']); d.rectangle([CX-8,140,CX+8,158],outline=C['grey_d'],fill=C['grey'])
    d.rectangle([CX+sx-tw+4,172,CX+sx+tw-4,180],fill=C['dark'])
    # braços
    for side in ((-1,1) if not s else (1,)):
        ax=CX+sx+side*(tw+4) if not s else CX-2
        d.ellipse([ax-9,112,ax+9,128],fill=C['white'],outline=None)                                        # ombro
        d.polygon([(ax-5,122),(ax+5,122),(ax+6+side*4,170),(ax-6+side*4,170)],fill=C['white']); ell(d,ax+side*4,172,7,6,C['grey_d'])             # braço
        d.rectangle([ax-8+side*3,138,ax+8+side*3,144],fill=C['red'])
        d.polygon([(ax-6+side*4,172),(ax+6+side*4,172),(ax+6+side*6,210),(ax-6+side*6,210)],fill=C['grey'])  # antebraço
        d.rectangle([ax-8+side*5,176,ax+8+side*5,181],fill=C['dark'])
        hx=ax+side*6; d.ellipse([hx-8,208,hx+8,226],fill=C['white'])                                        # mão
        for fx in (-5,-2,1,4): d.rectangle([hx+fx-1,222,hx+fx+1,232],fill=C['white']); d.rectangle([hx+fx-1,229,hx+fx+1,232],fill=C['red'])
    # pescoço mecânico
    d.rectangle([CX+sx-7,100,CX+sx+7,118],fill=C['dark'])
    for y in (103,108,113): d.line([CX+sx-7,y,CX+sx+7,y],fill=C['grey_d'])
def draw_head(d,view):
    f=view=='front'; s=view=='side'; b=view=='back'; sx=0 if not s else -6
    hx,hy=CX+sx,62
    # rabo de cavalo: espiral grossa feita de círculos (mais escuro atrás, realce na frente)
    dirn=-1 if s else 1; base=(hx+dirn*6,46)
    for i in range(46):
        t=i/45.0; ang=-1.1+t*5.2; rad=19*(1-t*.72); px_=base[0]+dirn*(12+math.cos(ang)*rad*.9); py_=base[1]-6+math.sin(ang)*rad*.9-(1-t)*6; r_=int(9-5*t)
        ell(d,px_,py_,r_,r_,C['hair_d'] if t<.25 else C['hair']); 
    for i in range(0,46,2):
        t=i/45.0; ang=-1.1+t*5.2; rad=19*(1-t*.72); px_=base[0]+dirn*(12+math.cos(ang)*rad*.9)-2; py_=base[1]-8+math.sin(ang)*rad*.9-(1-t)*6; r_=max(1,int(5-3*t)); ell(d,px_,py_,r_,r_,C['hair_l'])
    ell(d,base[0]+dirn*10,base[1]+6,6,5,C['red']); ell(d,base[0]+dirn*10,base[1]+5,2,2,(255,150,150))                       # laço
    # cabeça
    rx=34 if not s else 26; ell(d,hx,hy,rx,38,C['skin']); d.pieslice([hx-rx+10,hy-30,hx+rx+2,hy+38],300,100,fill=C['skin_s']) if not b else None; ell(d,hx-rx//3,hy-14,rx//2,10,shade(C['skin'],.25)) if not b else None
    # cabelo: franja e laterais
    if b: ell(d,hx,hy-4,rx+1,34,C['hair']); d.arc([hx-rx+4,hy-30,hx+rx-4,hy+20],200,340,fill=C['hair_d'],width=2)
    else:
        d.pieslice([hx-rx-1,hy-37,hx+rx+1,hy+12],180,360,fill=C['hair']); 
        d.polygon([(hx-rx,hy-8),(hx-rx+8,hy+26),(hx-rx+14,hy-2)],fill=C['hair']); d.polygon([(hx+rx,hy-8),(hx+rx-8,hy+26),(hx+rx-14,hy-2)],fill=C['hair']) if f else None
        [d.arc([hx-rx+2+i*5,hy-40,hx+rx-2-i*3,hy+6],200+i*6,330-i*4,fill=C['hair_d'] if i%2 else C['hair_l'],width=1) for i in range(6)]
        d.polygon([(hx-8,hy-30),(hx+18,hy-2),(hx+4,hy-24)],fill=C['hair_d']); d.polygon([(hx-22,hy-14),(hx-4,hy-4),(hx-12,hy-24)],fill=C['hair_l'])
        if f:
            for sd in (-1,1):
                for k in range(4): ell(d,hx+sd*(rx-2),hy+8+k*9,6-k//2,6,C['hair'] if k%2 else C['hair_d']); ell(d,hx+sd*(rx-4),hy+6+k*9,2,2,C['hair_l'])
    if f:
        for ex in (-12,12):
            ell(d,hx+ex,hy+2,9,8,(250,250,252)); ell(d,hx+ex,hy+3,6,6,C['green']); ell(d,hx+ex,hy+4,3,3,(18,40,30)); d.point((hx+ex-2,hy+1),fill=(255,255,255))
            d.arc([hx+ex-10,hy-8,hx+ex+10,hy+10],200,340,fill=OUT,width=2); d.arc([hx+ex-11,hy-16,hx+ex+11,hy-2],200,340,fill=C['hair_d'],width=2); d.line([hx+ex-9,hy-2,hx+ex-12,hy-5],fill=OUT); d.line([hx+ex+9,hy-2,hx+ex+12,hy-5],fill=OUT)   # cílios
            ell(d,hx+ex*1.35,hy+14,6,4,C['pink'])                                                                   # bochechas
            for fx in (-3,0,3): d.point((hx+ex*1.2+fx,hy+12+(fx%2)),fill=(200,130,120))                              # sardas
        d.polygon([(hx-1,hy+8),(hx+1,hy+8),(hx+1,hy+12),(hx-1,hy+12)],fill=C['skin_s'])
        d.pieslice([hx-9,hy+16,hx+9,hy+30],0,180,fill=C['red']); d.line([hx-8,hy+23,hx+8,hy+23],fill=C['red_d']); d.line([hx-6,hy+23,hx+6,hy+23],fill=(255,255,255))   # batom + dentes
    if s:
        ell(d,hx-10,hy+2,8,8,(250,250,252)); ell(d,hx-12,hy+3,5,6,C['green']); ell(d,hx-13,hy+4,2,3,(18,40,30)); ell(d,hx-12,hy+14,5,4,C['pink'])
        d.polygon([(hx-rx-2,hy+8),(hx-rx-6,hy+12),(hx-rx,hy+14)],fill=C['skin']); ell(d,hx-rx+3,hy+23,3,2,C['red'])
    # orelhas mecânicas
    for ex in ((-1,1) if f or b else (1,)): d.rectangle([hx+ex*(rx+1)-3,hy-3,hx+ex*(rx+1)+3,hy+9],fill=C['grey_d'],outline=OUT)
def render(view):
    im=Image.new('RGBA',(CW,CH),(0,0,0,0)); d=ImageDraw.Draw(im); draw_body(d,view); draw_head(d,view)
    a=np.array(im).astype(float); al=a[...,3]>0
    # luz da esquerda: gradiente horizontal + realce na borda de cima/esquerda e sombra embaixo/direita
    xs=np.linspace(-1,1,CW)[None,:]; k=-.16*xs
    a[...,:3]=np.where(k[...,None]>0,a[...,:3]*(1-k[...,None]),a[...,:3]+(255-a[...,:3])*(-k[...,None]))
    up=np.zeros_like(al); up[1:]=al[:-1]; lf=np.zeros_like(al); lf[:,1:]=al[:,:-1]; dn=np.zeros_like(al); dn[:-1]=al[1:]; rt=np.zeros_like(al); rt[:,:-1]=al[:,1:]
    hi=al&(~up|~lf); sh=al&(~dn|~rt)
    a[hi,:3]=a[hi,:3]+(255-a[hi,:3])*.28; a[sh,:3]*=.8
    out=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
    # contorno externo escuro
    m=np.array(out)[...,3]>0; dil=m.copy(); 
    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)): dil|=np.roll(np.roll(m,dy,0),dx,1)
    ol=np.zeros((CH,CW,4),np.uint8); ol[dil&~m]=(*OUT,255); lay=Image.fromarray(ol); lay.alpha_composite(out); return lay
if __name__=='__main__':
    S=Image.new('RGBA',(CW*3+40,CH),(26,20,40,255))
    for i,v in enumerate(('front','side','back')): S.alpha_composite(render(v),(i*(CW+20),0))
    S.convert('RGB').resize((S.width*2,S.height*2),Image.NEAREST).save('baby_prev.png')
