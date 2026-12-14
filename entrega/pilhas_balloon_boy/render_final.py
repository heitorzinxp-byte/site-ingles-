#!/usr/bin/env python3
"""Pilhas do Balloon Boy — ETAPA 2 (0–52,9 s): roubo, investigação, depoimentos, chamada e contagem. Uso: python3 render_p2.py [frames t...]"""
import sys,os,json,math,subprocess,random
sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/cup/cupcake/prod/lib')
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from pxfont import pxtext
H=os.path.dirname(os.path.abspath(__file__)); E=H+'/e1/'; FPS=30; TEND=69.75; W,Hh=270,480; NE=Image.NEAREST
WORDS=[w for w in json.load(open(H+'/narr_final.json'))['words'] if w['type']=='word']
NEWW=json.load(open(H+'/narr_new.json'))['words']
_ns=[w['start'] for w in NEWW]; _os=[w['old'] for w in NEWW]
def OLDT(t):
    return float(np.interp(t,_ns,_os)) if t<=_ns[-1] else _os[-1]+(t-_ns[-1])
def NEWT(o):
    return float(np.interp(o,_os,_ns)) if o<=_os[-1] else _ns[-1]+(o-_os[-1])
def tw(txt,nth=0):
    c=[w for w in WORDS if w['text'].strip('.,?!"').lower()==txt.lower()]; return c[nth]['start']
cl=lambda x,a=0.,b=1.: max(a,min(b,x)); ease=lambda x:(lambda x:x*x*(3-2*x))(cl(x)); lerp=lambda a,b,t:a+(b-a)*t
_C={}
def img(p):
    if p not in _C: _C[p]=Image.open(E+p).convert('RGBA')
    return _C[p]
def sc(p,k):
    key=(p,round(k,3))
    if key not in _C: im=img(p); _C[key]=im.resize((max(1,int(im.width*k)),max(1,int(im.height*k))),NE)
    return _C[key]
def put(im,p,cx,fy,k=.5,rot=0,flip=False,sx=1,sy=1,alpha=255,tint=None):
    s=sc(p,k)
    if flip: s=s.transpose(Image.FLIP_LEFT_RIGHT)
    if sx!=1 or sy!=1: s=s.resize((max(1,int(s.width*sx)),max(1,int(s.height*sy))),NE)
    if tint: s=Image.composite(Image.new('RGBA',s.size,tint+(255,)),s,s.split()[3].point(lambda v:v and 255)) if False else s
    if rot:
        pad=Image.new('RGBA',(s.width*2,s.height*2),(0,0,0,0)); pad.paste(s,(s.width//2,s.height)) ; pad=pad.rotate(rot,resample=Image.NEAREST,center=(s.width,2*s.height-0)); 
        im.alpha_composite(pad,(int(cx-s.width),int(fy-2*s.height)));return
    if alpha<255: s=s.copy(); s.putalpha(s.split()[3].point(lambda v:v*alpha//255))
    im.alpha_composite(s,(int(cx-s.width/2),int(fy-s.height)))
def bg(n): return img('cenarios/'+n+'.png').copy()
def flash(im,t,t0,d=.12):
    if t0<=t<t0+d: return Image.blend(im.convert('RGB'),Image.new('RGB',im.size,(255,255,255)),.7*(1-(t-t0)/d)).convert('RGBA')
    return im
def camfx(im,t,strength=1.):
    a=np.array(im.convert('RGB')).astype(float); rr=random.Random(int(t*30))
    a[::3]*=.82; a+=np.array([rr.gauss(0,5*strength) for _ in range(1)])[0]
    if rr.random()<.12*strength:
        y=0
        for k in range(rr.randint(2,6)):
            yy=min(Hh-1,y*0+rr.randint(0,Hh-1)); a[yy]=np.roll(a[yy],rr.randint(-14,14),axis=0)
    return Image.fromarray(a.clip(0,255).astype('uint8')).convert('RGBA')
BLUE=(40,90,255)
def shadow_sil(k,alpha=170):
    key=('sh',k)
    if key not in _C:
        s=sc('personagens/mangle.png',k); m=s.split()[3].point(lambda v:alpha if v else 0); b=Image.new('RGBA',s.size,BLUE+(0,)); b.putalpha(m); _C[key]=b.filter(ImageFilter.GaussianBlur(1.5))
    return _C[key]

# ================================================================ novas cenas
P0='/tmp/claude-0/s/519464560504/scratchpad/pack/cupcake_design/imagens/'
SUSP=[('toy_bonnie','TOY BONNIE'),('withered_bonnie','WITHERED'),('toy_freddy','TOY FREDDY'),('mangle','MANGLE')]
def clock(t,t0=0.):  return None
def corr_bg(hud=False,empty=False,box=True):
    im=Image.open(E+'cenarios/corredor_camera_0600.png').convert('RGBA'); d=ImageDraw.Draw(im)
    if not hud: d.rectangle([0,20,270,64],fill=(14,20,26,255))
    if empty or not box: d.rectangle([38,190,104,229],fill=(14,20,26,255))
    return im
BOX=lambda: img('props/caixa_pilhas.png').resize((60,31),NE)
def zoom(im,z,cx,cy):
    w,h=im.size; cw,ch=int(w/z),int(h/z); x0=int(cl(cx-cw/2,0,w-cw)); y0=int(cl(cy-ch/2,0,h-ch)); return im.crop((x0,y0,x0+cw,y0+ch)).resize((w,h),NE)
def static(im,t,label='SEM SINAL'):
    rr=np.random.RandomState(int(t*30)%97); a=rr.randint(20,200,(Hh//2,W//2)).astype('uint8'); n=Image.fromarray(a).convert('RGB').resize((W,Hh),NE).convert('RGBA')
    d=ImageDraw.Draw(n)
    if label: d.rectangle([60,226,210,252],fill=(0,0,0,230)); pxtext(n,label,135,239,2,(255,60,60),None)
    pxtext(n,'CAM 05  CORREDOR',70,36,1,(235,235,235),(0,0,0)); return n
# ---- S1a/b gancho 0–8.4
def s1(t):
    if t<2.9:
        im=corr_bg(hud=True); d=ImageDraw.Draw(im)
        sec=int(55+ t/2.9*5); d.rectangle([166,28,252,56],fill=(14,20,26,255)); pxtext(im,'05:59:%02d'%min(59,sec) if t<2.45 else '06:00:00',215,36,1,(235,235,235),(0,0,0))
        z=lerp(1.0,1.9,ease(t/2.5)) if t<2.5 else 1.9; im=zoom(im,z,70,205)    # crash zoom na caixa
        if t<2.45: im=camfx(im,t,.6)
        else: im=static(im,t,'')  # falha
        return im
    if t<5.0:
        im=static(corr_bg(hud=True),t,'SEM SINAL'); 
        if int(t*4)%2==0: pxtext(im,'● REC',230,50,1,(230,40,40),(0,0,0))
        return im
    # BB chega à prateleira vazia
    im=corr_bg(hud=False,empty=True).convert('RGBA'); a=np.array(im).astype(float); a*=np.array([1.5,1.5,1.55,1]); im=Image.fromarray(a.clip(0,255).astype('uint8'))
    lt=t-5.0; x=lerp(330,185,ease(lt/.9)) if lt<.9 else 185
    put(im,'personagens/balloon_boy.png',x,468+int(3*abs(math.sin(lt*10)))*(lt<.9),.5,rot=2*math.sin(t*3) if lt>=.9 else 4*math.sin(lt*10),sy=1+.012*math.sin(t*5),flip=True)
    d=ImageDraw.Draw(im)
    if lt>=1.0:  # ! e ?
        k=1+.2*max(0,1-(lt-1.0)/.15); pxtext(im,'!',185,250,int(5*k),(255,214,64),(0,0,0))
    if lt>=1.9: pxtext(im,'?',215,236,int(5),(255,255,255),(0,0,0))
    return vig_(im)
# ---- polaroids no mural de cortiça (estilo vídeo do cupcake)
def board(im,t0,stamp=None,xs=()):
    d=ImageDraw.Draw(im); d.rectangle([6,78,264,212],fill=(176,118,52),outline=(110,70,28),width=3)
    for i,(p,nm) in enumerate(SUSP):
        ap=cl((t-t0-i*.25)/.18) if False else 1
    return im
def polaroid(im,x,y,p,nm,ap=1.,state=None,t=0.):
    if ap<=0: return
    ox=0; oy=int((1-ap)*-14); d=ImageDraw.Draw(im); X,Y=x,y+oy
    d.rectangle([X,Y,X+54,Y+70],fill=(238,236,228),outline=(60,50,40)); d.rectangle([X+4,Y+4,X+50,Y+52],fill=(12,8,20))
    s=img('personagens/'+p+'.png'); h=int(s.height*.42); head=s.crop((0,0,s.width,int(s.height*.42))); k=44/head.width; head=head.resize((44,max(1,int(head.height*k))),NE)
    im.alpha_composite(head,(X+5,Y+5+max(0,(46-head.height)//2)-0))
    pxtext(im,nm.split()[-1] if p!='withered_bonnie' else 'WITHERED',X+27,Y+61,1,(30,20,20)); d.ellipse([X+23,Y-2,X+31,Y+4],fill=(200,30,40))
    if state=='x': d.line([(X+4,Y+4),(X+50,Y+52)],fill=(210,20,30),width=3); d.line([(X+50,Y+4),(X+4,Y+52)],fill=(210,20,30),width=3)
    if state=='glow': d.rectangle([X-2,Y-2,X+56,Y+72],outline=(255,214,64),width=2)
def office(t,t0,state=None,glow=-1,stamp=None):
    im=Image.open(P0+'cenarios/escritorio_freddy.png').convert('RGBA'); d=ImageDraw.Draw(im); d.rectangle([6,78,264,212],fill=(176,118,52),outline=(110,70,28),width=3)
    for i,(p,nm) in enumerate(SUSP):
        st=state[i] if state else None; polaroid(im,16+i*62,100,p,nm,cl((t-t0-i*.25)/.18),'glow' if glow==i else st,t)
    if stamp is not None and stamp>=0:
        k=ease(stamp/.12); s=Image.new('RGBA',(80,22),(0,0,0,0)); sd=ImageDraw.Draw(s); sd.rectangle([0,0,79,21],outline=(210,20,30),width=3); pxtext(s,'CULPADA',40,11,2,(210,20,30)); s=s.rotate(8,expand=True,resample=NE); im.alpha_composite(s,(int(229-s.width/2),int(140-s.height/2)))
    return im
def s2(t):  # 8.5–11.3: BB e os quatro suspeitos
    im=office(t,9.6); put(im,'personagens/balloon_boy.png',135,470,.46,rot=1.5*math.sin(t*3),sy=1+.01*math.sin(t*4))
    pxtext(im,'SUSPEITOS',135,66,2,(255,214,64),(0,0,0)); return vig_(im)
def pill(im,y,txt,col,age):
    if age<0: return
    k=ease(age/.18); w=int(86*k); d=ImageDraw.Draw(im); d.rounded_rectangle([14,y,14+w,y+14],4,fill=col,outline=(255,255,255))
    if k>.9: pxtext(im,txt,57,y+7,1,(255,255,255),(0,0,0))
def s7(t):  # 28.2–37.3
    glow=int((t-29.6)*3)%4 if 29.6<=t<31.0 else -1
    im=office(t,0,None,glow); put(im,'personagens/balloon_boy.png',135,470,.46,rot=1.5*math.sin(t*3),sy=1+.01*math.sin(t*4))
    d_=ImageDraw.Draw(im); d_.rectangle([30,18,240,40],fill=(0,0,0,185),outline=(255,214,64)); pxtext(im,'QUEM ROUBOU AS PILHAS?',135,29,1,(255,214,64),(0,0,0))
    pill(im,236,'LIKE',(200,30,70),t-tw('curta'));pill(im,256,'INSCREVA-SE',(200,50,50),t-tw('inscreva-se'));pill(im,276,'COMENTE',(40,110,200),t-tw('comentários'))
    for txt,t0 in (('3',34.7),('2',35.6),('1',36.5)):
        a=t-t0
        if 0<=a<.85:
            k=int(10*(1+.4*max(0,1-a/.12))); pxtext(im,txt,205,262,k,(255,214,64),(0,0,0),(120,20,20)); r=int(24+a*110); ImageDraw.Draw(im).ellipse([205-r,262-r,205+r,262+r],outline=(255,214,64,int(255*(1-a/.85))),width=2)
    return vig_(im)
# ---- S8 gancho da revelação 37.3–42.6
def partycam(t,fall_hi=False):
    im=Image.open(E+'cenarios/sala_festas_baloes.png').convert('RGBA'); return im
def rewind(im,t,t0,d=.9):
    a=cl((t-t0)/d); 
    if a<=0 or a>=1: return im
    arr=np.array(im.convert('RGB')); rr=np.random.RandomState(int(t*30))
    for _ in range(14):
        y=rr.randint(0,Hh-8); h=rr.randint(3,9); arr[y:y+h]=np.roll(arr[y:y+h],rr.randint(-40,40),axis=1)
    o=Image.fromarray(arr).convert('RGBA'); pxtext(o,'<< REPLAY',58,40,1,(255,255,255),(0,0,0)); return o
def s8(t):
    lt=t-37.3
    if lt<1.2:   # volta na câmera: rebobinar, chiado e zoom do monitor da sala de festas
        sec=Image.open(E+'cenarios/sala_seguranca_monitores.png').convert('RGBA'); z=lerp(1,3.3,ease(lt/1.0)) if lt<1.0 else 3.3
        im=zoom(sec,z,135,185) if lt<1.0 else zoom(sec,3.3,136,188); im=rewind(im,t,37.3,1.2); 
        if lt<.15: im=flash(im,t,37.3,.15)
        return im
    im=partycam(t); lt2=t-38.5; z=1.0
    if t>=41.0: z=lerp(1.0,2.1,ease((t-41.0)/1.0))
    if z>1: im=zoom(im,z,100,384)
    im=camfx(im,t,.4); d=ImageDraw.Draw(im); pxtext(im,'CAM 04  FESTAS',70,36,1,(235,235,235),(0,0,0)); pxtext(im,'05:50',226,36,1,(235,235,235),(0,0,0))
    if t>=40.7:   # o balão no chão: círculo (agora a pista pode ser destacada)
        r=int(30+4*math.sin(t*6)); cx,cy=(100,384)
        if z>1:
            cw,ch=270/z,480/z; x0=cl(100-cw/2,0,270-cw); y0=cl(384-ch/2,0,480-ch); cx,cy=(100-x0)*z,(384-y0)*z; r=int(r*z/1.4)
        d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(255,214,64,255),width=2)
    return im
# ---- S9 flashback “Hi, hello” 42.6–47.5
def sepia(im):
    a=np.array(im.convert('RGB')).astype(float); g=a.mean(2,keepdims=True); a=g*np.array([1.18,1.0,.78]); return Image.fromarray(a.clip(0,255).astype('uint8')).convert('RGBA')
def clear_balloon(im,x,y):
    d=ImageDraw.Draw(im)
    for yy in range(40,y+28): d.rectangle([x-14,yy,x+16,yy],fill=(44+yy//20,24,52+yy//25,255))
def s9(t):
    im=partycam(t); lt=t-42.6; im=sepia(im); d=ImageDraw.Draw(im)
    # BB passa várias vezes por Mangle; cada passada diz “HI! HELLO!”
    cyc=(lt%1.5)/1.5; dirn=1 if int(lt/1.5)%2==0 else -1
    bx=lerp(310,-40,cyc) if dirn==1 else lerp(-40,310,cyc)
    put(im,'personagens/balloon_boy.png',bx,470+int(4*abs(math.sin(lt*11))),.46,flip=(dirn==1),rot=3*math.sin(lt*11))
    if 12<bx<200: 
        bub=Image.new('RGBA',(78,18),(0,0,0,0)); bd=ImageDraw.Draw(bub); bd.rounded_rectangle([0,0,77,17],5,fill=(255,255,255,255),outline=(0,0,0)); pxtext(bub,'HI! HELLO!',39,9,1,(0,0,0)); im.alpha_composite(bub,(int(bx-39),300))
    irr=cl((lt-.5)/3.6); sh=int(irr*3*math.sin(t*30))
    put(im,'personagens/mangle.png',70+sh,440,.5,rot=irr*4*math.sin(t*20)+0)
    if irr>.5: 
        for i in range(2): pxtext(im,'#',34+i*14,218-int(4*math.sin(t*14+i)),2,(230,40,40),(0,0,0))
    if lt>=4.3:  # ideia
        k=ease((lt-4.3)/.15); pxtext(im,'!',70,196,int(6*k),(255,230,80),(0,0,0))
    pxtext(im,'TARDE ANTERIOR',135,36,1,(255,230,160),(0,0,0)); return vig_(im,.5)
# ---- S10 Mangle pega o barbante do balão 47.5–49.4
def s10(t):
    im=partycam(t); lt=t-47.5; clear_balloon(im,136,100) if lt>=.9 else None
    im=sepia(im); d=ImageDraw.Draw(im)
    reach=ease(lt/.5)
    put(im,'personagens/mangle.png',150,440,.5,rot=-3*reach+2*math.sin(t*9)*(lt>.5))
    hx,hy=lerp(150,136,reach),lerp(300,48,reach)   # mão sobe até o barbante
    d.line([(150,300),(int(hx),int(hy))],fill=(210,205,200),width=3); d.ellipse([hx-4,hy-4,hx+4,hy+4],fill=(245,245,245),outline=(80,80,80))
    if lt<.9:  # puxando: balão sacode
        pass
    else:
        fall=cl((lt-.9)/.5); by=lerp(104,372,fall*fall); 
        if fall<1 or True: d.ellipse([124,by-12,148,by+12],fill=(228,140,60),outline=(120,70,30)); 
        d.line([(int(hx),int(hy)),(int(lerp(hx,150,ease((lt-.9)/.6))),int(lerp(hy,330,ease((lt-.9)/.6))))],fill=(235,235,225),width=1)
    pxtext(im,'TARDE ANTERIOR',135,36,1,(255,230,160),(0,0,0)); return vig_(im,.5)
# ---- S11 Mangle quebra os fios da câmera 49.4–53.4
def s11(t):
    lt=t-49.4; im=corr_bg(hud=False,box=True).convert('RGBA'); d=ImageDraw.Draw(im); d=ImageDraw.Draw(im)
    cut=lt>=1.9
    # câmera de parede e fios
    d.rectangle([30,62,70,78],fill=(40,42,48),outline=(110,114,120)); d.rectangle([66,66,76,74],fill=(26,28,32)); d.ellipse([32,66,40,74],fill=(230,40,40) if (not cut and int(t*4)%2==0) else (50,10,10))
    if not cut:
        for k_,c in enumerate(((220,60,60),(60,120,220),(235,200,60))): d.line([(40+k_*4,78),(40+k_*4,120+10*k_)],fill=c,width=2)
    else:
        for k_,c in enumerate(((220,60,60),(60,120,220),(235,200,60))): 
            fall=cl((lt-1.9)/.5); d.line([(40+k_*4,78),(40+k_*4,84)],fill=c,width=2); d.line([(40+k_*4+int(8*fall),84+int(80*fall*fall)),(40+k_*4+int(8*fall),120+int(60*fall*fall))],fill=c,width=2)
        if lt<2.5:
            for i in range(10): d.point((46+int(14*math.cos(i*1.3+lt*20)),82+int(10*math.sin(i*1.7+lt*30))),fill=(255,240,140))
    # braço de Mangle sai da ventilação e alcança os fios
    reach=ease((lt-.2)/1.2) if lt<1.9 else 1-ease((lt-2.6)/.8)
    sx,sy=190,150; ex,ey=lerp(190,80,reach),lerp(150,98,reach); d.line([(sx,sy),(int((sx+ex)/2),int((sy+ey)/2)-6),(int(ex),int(ey))],fill=(230,230,235),width=3)
    d.ellipse([ex-5,ey-5,ex+5,ey+5],fill=(250,250,250),outline=(80,80,80)); 
    if 1.7<lt<2.1: d.line([(int(ex)-6,int(ey)-6),(int(ex)+6,int(ey)+6)],fill=(255,255,200),width=1); d.line([(int(ex)+6,int(ey)-6),(int(ex)-6,int(ey)+6)],fill=(255,255,200),width=1)
    im=camfx(im,t,.3); return vig_(im,.45)
# ---- S12 amarra o barbante e passa até a ventilação 53.4–56.9
def s12(t):
    lt=t-53.4; im=corr_bg(hud=False).convert('RGBA'); d=ImageDraw.Draw(im)
    # barbante: da caixa até o gradil da ventilação, crescendo
    p=ease(lt/2.4); x1,y1=100,204; x2,y2=lerp(100,168,p),lerp(204,170,p); 
    d.line([(x1,y1),(int(x2),int(y2))],fill=(235,235,225),width=1)
    # nó na caixa
    d.ellipse([96,200,104,208],outline=(235,235,225))
    # mão de Mangle na ventilação puxando o fio
    ax,ay=lerp(190,x2+4,ease((lt-.1)/.6)),lerp(150,y2,ease((lt-.1)/.6)); d.line([(190,150),(int(ax),int(ay))],fill=(230,230,235),width=3); d.ellipse([ax-4,ay-4,ax+4,ay+4],fill=(250,250,250),outline=(80,80,80))
    pxtext(im,'ARMADILHA',135,36,1,(255,214,64),(0,0,0)); return vig_(im,.45)
# ---- S13 puxa a caixa e pega as pilhas 56.9–60.8
def s13(t):
    lt=t-56.9; im=corr_bg(hud=False,empty=True).convert('RGBA'); d=ImageDraw.Draw(im)
    slide=ease((lt-.8)/1.2); bx=lerp(40,100,slide); by=194
    im.alpha_composite(BOX(),(int(bx),by))
    # barbante da caixa até a mão na ventilação
    hx,hy=lerp(190,168,ease((lt-.7)/.4)),170 ; d.line([(int(bx+60),204),(int(hx),int(hy))],fill=(235,235,225),width=1)
    arm=ease((lt-2.1)/.6); ex,ey=lerp(hx,bx+52,arm),lerp(hy,196,arm)
    d.line([(190,150),(int((190+ex)/2),int((150+ey)/2)),(int(ex),int(ey))],fill=(230,230,235),width=3); d.ellipse([ex-5,ey-5,ex+5,ey+5],fill=(250,250,250),outline=(80,80,80))
    if lt>=2.6:  # pilhas saem da caixa e vão para o duto
        q=ease((lt-2.6)/1.1)
        for i in range(3): 
            px=lerp(bx+16+i*12,176+i*6,q); py=lerp(194,150-i*3,q)-12*math.sin(q*math.pi); im.alpha_composite(img('props/pilha.png').resize((8,18),NE),(int(px),int(py)))
    pxtext(im,'06:00  RECONSTRUCAO',135,36,1,(255,214,64),(0,0,0)); return vig_(im,.45)
# ---- S14 acordada 60.8–64.6
def s14(t):
    im=Image.open(E+'cenarios/ventilacao.png').convert('RGBA'); lt=t-60.8
    put(im,'personagens/mangle.png',135+10*math.sin(t*2.2),372,.62,rot=7*math.sin(t*2.7),sy=1+.02*math.sin(t*3))
    d=ImageDraw.Draw(im)
    for dx in (-5,5): d.rectangle([127+dx+ (8 if False else 0),262,131+dx,265],fill=(255,230,120) if int(t*8)%6 else (255,255,255))
    d.line([(150,300),(190+int(10*math.sin(t*4)),330)],fill=(235,235,225),width=1)  # segurando o barbante
    pxtext(im,'CAM 06  VENTILACAO',80,36,1,(235,235,235),(0,0,0)); pxtext(im,'05:58',226,36,1,(235,235,235),(0,0,0))
    if int(t*2)%2==0: pxtext(im,'● REC',230,50,1,(230,40,40),(0,0,0))
    if lt>=1.5: 
        tag=Image.new('RGBA',(92,20),(0,0,0,0)); td=ImageDraw.Draw(tag); td.rectangle([0,0,91,19],fill=(0,0,0,200),outline=(255,60,60)); pxtext(tag,'ACORDADA!',46,10,1,(255,80,80)); im.alpha_composite(tag,(90,440))
    return camfx(im,t,.8)
# ---- S15 revelação 64.6–68.6
def s15(t):
    lt=t-64.6; im=office(t,-9,['x','x','x','x'] if False else None,-1,None)
    st=['x','x','x',None] if lt>=.6 else [None]*4; im=office(t,-9,st,-1,(lt-.9) if lt>=.9 else None)
    put(im,'personagens/balloon_boy.png',90,470,.46,rot=4*math.sin(t*14)*(lt<2.2),sy=1+.012*math.sin(t*5))
    put(im,'personagens/mangle.png',205,470,.46,rot=2*math.sin(t*3),flip=True)
    d=ImageDraw.Draw(im); d.rectangle([232,356,240,372],fill=(235,215,60))  # pilha na mão
    return vig_(im)

# ---------------------------------------------------------------- S3 cozinha 13.9–26.9
def table(im):
    d=ImageDraw.Draw(im); d.rectangle([40,335,230,347],fill=(150,100,55),outline=(70,45,22)); d.rectangle([44,347,226,405],fill=(110,74,40),outline=(70,45,22))
def s3(t):
    im=Image.open(E+'cenarios/cozinha_reutilizado.png').convert('RGBA'); lt=float(np.interp(t-11.3,[0,1,2,3,3.8,5.5],[0,4.6,7.1,8.7,10.6,13])); chx,bnx=70,200
    # Chica e Bonnie atrás da mesa
    tilt_b=-4 if lt<4.6 else (6 if 7<lt<8.2 else 2*math.sin(t*6))
    put(im,'personagens/toy_chica.png',chx+3*math.sin(t*2),418,.5,rot=2*math.sin(t*3.1)+(5 if 7.2<lt<9 else 0),sy=1+.01*math.sin(t*4))
    bj=lerp(0,-18,ease((lt-4.6)/.6))*(lt<7) # pega o ingrediente
    put(im,'personagens/toy_bonnie.png',bnx-(10 if 7.1<lt<8.4 else 0),418,.5,rot=tilt_b,sy=1+.015*math.sin(t*5))
    table(im); d=ImageDraw.Draw(im)
    # tigela
    d.ellipse([112,322,158,342],fill=(235,235,235),outline=(120,120,130)); d.rectangle([116,330,154,340],fill=(235,235,235)); d.ellipse([116,324,154,336],fill=(228,210,150) if lt>8 else (200,200,205))
    # receita (Chica)
    if lt<4.7:
        py=225+int(2*math.sin(t*3)); d.rectangle([92,py,118,py+34],fill=(240,236,214),outline=(100,90,60)); [d.line([(96,py+6+i*6),(114,py+6+i*6)],fill=(90,90,90)) for i in range(5)]
    # ingrediente errado (frasco de sal) levantado
    if 4.6<=lt<7.1:
        j=lerp(300,262,ease((lt-4.6)/.8)); d.rectangle([160,j,174,j+22],fill=(200,230,255),outline=(80,100,130)); d.rectangle([160,j-4,174,j],fill=(180,60,60)); pxtext(im,'SAL',167,j+11,1,(40,50,80))
    # saco de farinha tomba e farinha cai
    if lt>=7.1:
        q=lt-7.1; rng=random.Random(5)
        ang=cl(q/.5)*70; sx=190; 
        d.polygon([(sx,262),(sx+22,262-int(ang/4)),(sx+30,300-int(ang/6)),(sx+4,306)],fill=(245,240,220),outline=(110,100,80)); pxtext(im,'FARINHA',sx+17,284,1,(90,60,40))
        for i in range(int(cl(q/2.2)*120)):
            px=rng.randint(120,190)+int(rng.random()*0); py=rng.randint(262,334); age=(q*30-i*.6)
            if age>0: d.point((px+int(math.sin(i)*4),min(334,int(py-20+ (q*60+i)%80))),fill=(250,250,245,255))
        cloud=cl(q/1.5)*40
        L=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(L).ellipse([135-cloud*1.6,310-cloud*1.3,135+cloud*1.6,345],fill=(255,255,250,int(150*(1-cl((q-2)/2.5)))) ); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(3)))
    # ingredientes trocados: ícones se cruzando 22.6–24.4
    if 8.7<=lt<10.6:
        q=(lt-8.7)/1.9
        for i,c in enumerate(((255,230,90),(120,200,255),(255,120,120))):
            x=lerp(95+i*30,215-i*30,ease(q)); y=275-int(18*math.sin(q*math.pi)); d.ellipse([x-6,y-7,x+6,y+7],fill=c,outline=(60,50,40))
        pxtext(im,'?!',135,235,2,(255,214,64),(0,0,0))
    # mexendo: colher
    if 10.6<=lt<12.0:
        a=(lt-10.6)*9; d.line([(135+int(8*math.cos(a)),300),(135+int(10*math.cos(a)),330)],fill=(190,190,200),width=2); d.ellipse([131+int(9*math.cos(a)),296,139+int(9*math.cos(a)),304],fill=(190,190,200))
        for i in range(4): d.point((135+int(16*math.cos(a+i*1.6)),324-i),fill=(228,210,150))
    # Chica salva o prato: pano limpando + brilho
    if lt>=10.6:
        q=lt-10.6; cx_=100+int(40*math.sin(q*6)); d.rectangle([cx_,336,cx_+26,342],fill=(255,170,200),outline=(180,90,120)) if lt<12.4 else None
        if lt>=12.0:
            for i in range(5): 
                ph=(q*3+i*.4)%1; x=118+i*9; y=315-ph*16; d.line([(x-2,y),(x+2,y)],fill=(255,240,160,int(255*(1-ph)))); d.line([(x,y-2),(x,y+2)],fill=(255,240,160,int(255*(1-ph))))
    return camfx(im,t,.15)
# ---------------------------------------------------------------- S4 arcade 27.1–33.7
def withered_back():
    if 'wb' not in _C:
        b=Image.open('/tmp/claude-0/s/519464560504/scratchpad/pack/cupcake_design/imagens/personagens/bonnie_de_costas.png').convert('RGBA'); a=np.array(b).astype(float); a[...,:3]*=np.array([.62,.66,.85]); b=Image.fromarray(a.clip(0,255).astype('uint8')); d=ImageDraw.Draw(b)
        for x,y in ((60,110),(80,96),(70,140),(88,126)): d.rectangle([x,y,x+7,y+5],fill=(30,32,40))
        d.line([(41,84),(32,120)],fill=(150,154,164),width=2); _C['wb']=b
    return _C['wb']
def s4(t):
    im=Image.open(E+'cenarios/sala_de_jogos_reutilizado.png').convert('RGBA'); lt=t-27.1
    ar=img('props/arcade_star_run.png').copy(); d=ImageDraw.Draw(ar); d.rectangle([40,6,56,15],fill=(14,6,20))   # visor do relógio quebrado
    on=[(41,7,43,7),(46,12,49,12),(52,9,52,14)]; 
    for i,(a,b,c,e) in enumerate(on):
        if int(t*5+i*3)%4 not in (0,): d.rectangle([a,b,c,e],fill=(150,30,30))
    k=1.45; ar=ar.resize((int(96*k),int(196*k)),NE); im.alpha_composite(ar,(135-ar.width//2,300-ar.height))
    bk=Image.open('/tmp/claude-0/s/519464560504/scratchpad/pack/cupcake_design/imagens/personagens/bonnie_de_costas.png').convert('RGBA'); wb=withered_back()
    put(im,'personagens/withered_bonnie_braco.png',58,420,.55,rot=2.5*math.sin(t*5),sy=1+.01*math.sin(t*7))
    for sp_,cx,ph in ((bk,204,1.3),):
        s=sp_.resize((int(140*.78),int(200*.78)),NE); lean=3*math.sin(t*5+ph); rot=lean
        pad=Image.new('RGBA',(s.width*2,s.height*2),(0,0,0,0)); pad.paste(s,(s.width//2,s.height)); pad=pad.rotate(rot,resample=NE,center=(s.width,2*s.height)); im.alpha_composite(pad,(int(cx-s.width),int(420+2*math.sin(t*9+ph)-2*s.height)))
        # mãos nos controles
    d=ImageDraw.Draw(im); 
    for i in range(3): 
        if int(t*6+i*2)%3==i: d.rectangle([118+i*13,284,124+i*13,288],fill=(255,240,120))
    return vig_(im)
def vig_(im,k=.35):
    a=np.array(im.convert('RGB')).astype(float); yy,xx=np.mgrid[0:Hh,0:W]; a*=(1-k*np.clip(((xx-135)/150.)**2+((yy-240)/270.)**2,0,1))[...,None]; return Image.fromarray(a.clip(0,255).astype('uint8')).convert('RGBA')
# ---------------------------------------------------------------- S5 Toy Freddy 33.8–37.7
def s5(t):
    im=Image.open(E+'cenarios/sala_seguranca_monitores.png').convert('RGBA'); lt=t-22.3
    mon=[(12,60),(98,60),(184,60),(12,150),(98,150),(184,150)]; seq=[0,1,2,3,4,5]
    cur=int(lt/.45)%6 if lt<2.2 else 4   # varre as câmeras e fica na sala de festas
    d=ImageDraw.Draw(im)
    if lt<2.2: x,y=mon[cur]; d.rectangle([x-5,y-5,x+79,y+79],outline=(255,255,255),width=1)
    put(im,'personagens/toy_freddy.png',135+(2*math.sin(t*2)),500,.55,rot=-1.5*math.sin(t*1.7),sy=1+.01*math.sin(t*3))
    return camfx(vig_(im),t,.2)
# ---------------------------------------------------------------- S6 Mangle ventilação 37.8–42.4
def s6(t):
    im=Image.open(E+'cenarios/ventilacao.png').convert('RGBA'); lt=t-37.8
    put(im,'personagens/mangle.png',135+6*math.sin(t*.9),372,.62,rot=4*math.sin(t*1.1),sy=1+.012*math.sin(t*1.3))
    d=ImageDraw.Draw(im)
    if int(t*3)%5==0: d.rectangle([138,258,141,261],fill=(255,230,120))  # brilho discreto do olho
    L=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(L).ellipse([135-80,330-120,135+80,330+110],fill=(120,150,200,18)); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(10)))
    pxtext(im,'CAM 06  VENTILACAO',80,36,1,(235,235,235),(0,0,0)); pxtext(im,'05:12',226,36,1,(235,235,235),(0,0,0)); 
    if int(t*2)%2==0: pxtext(im,'● REC',230,50,1,(230,40,40),(0,0,0))
    return camfx(im,t,.9)

# ---------------------------------------------------------------- legendas
FONT=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',70); FW=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf',30)
KW={'barbante':(255,214,64),'fios':(255,214,64),'culpada':(255,84,84),'06h':(255,214,64),'pilhas':(255,214,64),'bonnie':(190,150,255),'freddy':(255,160,90),'mangle':(255,110,150),'chica':(255,214,64),'toy':(255,255,255),'withered':(190,150,255),'balloon':(90,200,255)}
CH=[];cur=[]
for w in NEWW:
    cur.append(w); tx=w['text']
    if len(cur)>=3 or sum(len(x['text'])+1 for x in cur)>=17 or tx[-1] in '.?!,' : CH.append(cur); cur=[]
if cur: CH.append(cur)
def subs(im,t):
    ch=None
    for i,c in enumerate(CH):
        end=CH[i+1][0]['start'] if i+1<len(CH) else c[-1]['end']
        if c[0]['start']-.05<=t<min(end,c[-1]['end']+.5): ch=c;break
    if not ch: return im
    txt=' '.join(w['text'].upper() for w in ch); d=ImageDraw.Draw(im); F_=FONT; wd=d.textlength(txt,font=F_)
    if wd>960: F_=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',int(70*960/wd)); wd=d.textlength(txt,font=F_)
    x=540-wd/2
    for w in ch:
        s=w['text'].upper(); col=KW.get(w['text'].strip('.,?!"').lower(),(255,255,255)); 
        if w['start']>t: col=(200,200,200) if col==(255,255,255) else col
        d.text((x,1385),s,font=F_,fill=col,stroke_width=7,stroke_fill=(0,0,0),anchor='ls'); x+=d.textlength(s+' ',font=F_)
    return im

# ===== overrides v2 (melhorias) =====
import gfx2
def s4(t):
    im=Image.open(E+'cenarios/sala_de_jogos_reutilizado.png').convert('RGBA'); lt=t-16.8
    k=0.95; AX=138; AFY=410
    jx=math.sin(t*3.2)*.9; press=int(t*4.5)%3 if int(t*9)%2==0 or True else -1; 
    pr=press if (t*4.5)%1<.55 else -1
    ar=gfx2.arcade(t,jx,pr,pr>=0 and press==0).resize((int(144*k),int(300*k)),NE); ax0=AX-ar.width//2; ay0=AFY-ar.height
    # sombra e arcade
    L=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(L).ellipse([ax0-10,AFY-8,ax0+ar.width+10,AFY+10],fill=(0,0,0,110)); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(3)))
    im.alpha_composite(ar,(ax0,ay0))
    def loc(p): return (ax0+p[0]*k, ay0+p[1]*k)
    kc=.6
    # Withered Bonnie (esq.) mexe o joystick; Toy Bonnie (dir.) aperta os botões
    # Withered Bonnie (esq.) mexe o joystick
    sp=sc('personagens/withered_bonnie_braco.png',kc); hx,hy=gfx2.hand_of(sp,'right'); tx,ty=(loc(gfx2.JOY)[0]+5*jx*k,loc(gfx2.JOY)[1]-14*k)
    im.alpha_composite(sp,(int(tx-hx),int(ty-hy)))
    # Bonnie original (dir.) aperta os botões com o braço desenhado
    kb=1.12; bsp=img('personagens/bonnie_original.png'); bsp=bsp.resize((int(bsp.width*kb),int(bsp.height*kb)),NE).transpose(Image.FLIP_LEFT_RIGHT)
    bx0=int(228-bsp.width/2); by0=int(432-bsp.height-int(2*abs(math.sin(t*9+1.3)))); im.alpha_composite(bsp,(bx0,by0))
    shx,shy=bx0+bsp.width/2+ (28*kb)*(-1)+(0), by0+78*kb       # ombro esquerdo (do espectador)
    bx_,by_=loc(gfx2.BTN[max(pr,0)]); hxp,hyp=bx_+10,by_-(1 if pr>=0 else 6)+4
    d=ImageDraw.Draw(im); mid=((shx+hxp)/2,(shy+hyp)/2+6)
    for col,w_ in (((20,14,40),9),((90,60,170),6),((130,100,210),3)): d.line([(int(shx),int(shy)),(int(mid[0]),int(mid[1])),(int(hxp),int(hyp))],fill=col,width=w_)
    d.ellipse([hxp-6,hyp-6,hxp+6,hyp+6],fill=(140,110,215),outline=(20,14,40))
    return vig_(im,.4)

# ===== overrides v2b: polaroids, legendas, Toy Freddy, balão/barbante, descoberta =====
LAB={'toy_bonnie':('TOY','BONNIE'),'withered_bonnie':('WITHERED','BONNIE'),'toy_freddy':('TOY','FREDDY'),'mangle':('','MANGLE')}
def polaroid(im,x,y,p,nm,ap=1.,state=None,t=0.):
    if ap<=0: return
    oy=int((1-ap)*-16); c=Image.new('RGBA',(66,90),(0,0,0,0)); d=ImageDraw.Draw(c)
    d.rectangle([5,5,60,82],fill=(30,22,16,90)); d.rectangle([2,2,57,79],fill=(240,238,228),outline=(70,60,50)); d.rectangle([6,6,53,54],fill=(10,8,18))
    s=img('personagens/'+p+'.png'); top=s.crop((0,0,s.width,int(s.height*.40))); kk=min(46/top.width,46/top.height); top=top.resize((max(1,int(top.width*kk)),max(1,int(top.height*kk))),NE); c.alpha_composite(top,(30-top.width//2,6+(48-top.height)//2))
    l1,l2=LAB[p]
    if l1: pxtext(c,l1,30,62,1,(40,26,20)); pxtext(c,l2,30,72,1,(40,26,20))
    else: pxtext(c,l2,30,67,1,(40,26,20))
    d.ellipse([26,-1,34,7],fill=(210,36,46),outline=(100,10,20)); d.point((28,1),fill=(255,170,170))
    if state=='x': d.line([(6,6),(53,54)],fill=(210,20,30),width=3); d.line([(53,6),(6,54)],fill=(210,20,30),width=3)
    if state=='glow': d.rectangle([0,0,59,81],outline=(255,214,64),width=2)
    c=c.rotate([-2.5,1.5,-1.2,2.2][int(x)//62%4],resample=NE,expand=True); im.alpha_composite(c,(int(x-3),int(y+oy)))
def office(t,t0,state=None,glow=-1,stamp=None):
    im=Image.open(P0+'cenarios/escritorio_freddy.png').convert('RGBA'); d=ImageDraw.Draw(im)
    d.rectangle([3,70,267,214],fill=(96,62,30),outline=(58,36,16),width=2); d.rectangle([8,75,262,209],fill=(184,128,62))
    rr=random.Random(4)
    for _ in range(420): d.point((rr.randint(9,261),rr.randint(76,208)),fill=(rr.choice([(150,100,46),(206,150,80),(130,86,36)])))
    d.rectangle([84,60,186,76],fill=(30,22,18),outline=(150,120,60)); pxtext(im,'SUSPEITOS',135,68,1,(255,214,64))
    for i,(p,nm) in enumerate(SUSP):
        st=state[i] if state else None; polaroid(im,12+i*64,92,p,nm,cl((t-t0-i*.25)/.18),'glow' if glow==i else st,t)
    if stamp is not None and stamp>=0:
        s=Image.new('RGBA',(88,26),(0,0,0,0)); sd=ImageDraw.Draw(s); sd.rectangle([0,0,87,25],fill=(255,245,235,235),outline=(210,20,30),width=3); pxtext(s,'CULPADA',44,13,2,(210,20,30)); s=s.rotate(9,expand=True,resample=NE); im.alpha_composite(s,(int(12+3*64+30-s.width/2),int(130-s.height/2)))
    return im
FNT_C=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',74)
def subs(im,t):
    ch=None
    for i,c in enumerate(CH):
        end=CH[i+1][0]['start'] if i+1<len(CH) else c[-1]['end']
        if c[0]['start']-.05<=t<min(end,c[-1]['end']+.5): ch=c;break
    if not ch: return im
    d=ImageDraw.Draw(im,'RGBA'); words=[w['text'].upper() for w in ch]; fs=74
    def wid(sz): f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',sz); return f,sum(d.textlength(w+' ',font=f) for w in words)-d.textlength(' ',font=f)
    f,total=wid(fs)
    while total>980 and fs>40: fs-=4; f,total=wid(fs)
    fb=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf' if os.path.exists('/usr/share/fonts/opentype/inter/Inter-Black.otf') else '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',int(fs*1.1))
    x=540-total/2; base=1385
    for w in ch:
        s=w['text'].upper(); key=w['text'].strip('.,?!"').lower(); active=w['start']<=t<w['end']+.12; spoken=w['start']<=t
        col=KW.get(key,(255,255,255)); 
        if active: col=(255,214,64) if col==(255,255,255) else col
        ff=f; adv=d.textlength(s+' ',font=f)
        yy=base-(6 if active else 0)
        d.text((x+0,yy+7),s,font=ff,fill=(0,0,0,150),stroke_width=9,stroke_fill=(0,0,0,150),anchor='ls')    # sombra
        d.text((x,yy),s,font=ff,fill=col if spoken else (int(col[0]*.72),int(col[1]*.72),int(col[2]*.72)),stroke_width=8,stroke_fill=(14,8,24),anchor='ls')
        if active: d.rounded_rectangle([x,base+16,x+d.textlength(s,font=f),base+23],3,fill=(255,214,64,255))
        x+=adv
    return im
def camview(name,t,label,tm,hud=True):
    im=Image.open(E+'cenarios/'+name+'.png').convert('RGBA')
    if name in ('corredor_camera_0600',): d=ImageDraw.Draw(im); d.rectangle([0,20,270,64],fill=(14,20,26,255))
    im=camfx(im,t,.6); pxtext(im,label,80,36,1,(235,235,235),(0,0,0)); pxtext(im,tm,226,36,1,(235,235,235),(0,0,0))
    if int(t*2)%2==0: pxtext(im,'● REC',230,50,1,(230,40,40),(0,0,0))
    return im
def hudcam(im,t,label,tm='05:50'):
    im=camfx(im.convert('RGBA'),t,.45); d=ImageDraw.Draw(im); d.rectangle([0,24,270,60],fill=(0,0,0,120)); pxtext(im,label,80,36,1,(235,235,235),(0,0,0)); pxtext(im,tm,226,36,1,(255,255,255),(0,0,0))
    if int(t*2)%2==0: pxtext(im,'● REC',230,50,1,(230,40,40),(0,0,0))
    return im
def s5(t):  # Toy Freddy vendo as câmeras 22.3–25.3 (todas às 05:50)
    lt=t-22.3
    if lt<.55:
        im=Image.open(E+'cenarios/sala_seguranca_monitores.png').convert('RGBA'); d=ImageDraw.Draw(im); mon=[(12,60),(98,60),(184,60),(12,150),(98,150),(184,150)]
        x,y=mon[int(lt/.1)%6]; d.rectangle([x-6,y-6,x+80,y+80],outline=(255,255,255),width=2)
        put(im,'personagens/toy_freddy.png',135+2*math.sin(t*2),510,.62,rot=-1.5*math.sin(t*1.7)); pxtext(im,'05:50',135,40,2,(255,255,255),(0,0,0)); return camfx(vig_(im),t,.15)
    if lt<1.25: return hudcam(s3(11.3+(lt-.55)*3.4),t,'CAM 01  COZINHA')
    if lt<1.95: return hudcam(s4(17.0+(lt-1.25)*2),t,'CAM 02  JOGOS')
    if lt<2.45:
        im=Image.open(E+'cenarios/ventilacao.png').convert('RGBA'); put(im,'personagens/mangle_odio.png',135+4*math.sin(t*14),372,.62,rot=3*math.sin(t*17),sy=1+.015*math.sin(t*9))
        L=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(L).ellipse([60,120,210,330],fill=(255,0,0,int(30+18*math.sin(t*12)))); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(12)))
        return hudcam(im,t,'CAM 06  VENTILACAO')
    # câmera dos balões: o balão caído fica bem evidente
    base=Image.open(E+'cenarios/sala_festas_baloes.png').convert('RGBA'); ext=Image.new('RGBA',(270,700)); ext.paste(base,(0,0)); ext.paste(base.crop((0,320,270,480)).transpose(Image.FLIP_TOP_BOTTOM),(0,480)); ext.paste(base.crop((0,320,270,480)),(0,640)) if False else None
    q=ease((lt-2.45)/.55); z=lerp(1.0,1.6,q); ty=lerp(384,250,q); ch=480/z; y0=int(384-ty/z) if q>0 else 0; y0=max(0,min(700-int(ch),y0)); cwid=270/z; x0=int(100-(135/z)+ (35/z)*0); x0=max(0,min(270-int(cwid),int(100-135/z+0)))
    im=ext.crop((x0,y0,x0+int(cwid),y0+int(ch))).resize((270,480),NE); cx,cy=(100-x0)*z,(384-y0)*z
    L=Image.new('RGBA',im.size,(0,0,0,int(120*q))); ImageDraw.Draw(L).ellipse([cx-60,cy-60,cx+60,cy+60],fill=(0,0,0,0)); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(10)))   # escurece o resto
    d=ImageDraw.Draw(im); r=int(40+5*math.sin(t*10))
    d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(255,40,50),width=3); d.ellipse([cx-r-5,cy-r-5,cx+r+5,cy+r+5],outline=(255,214,64),width=1)
    ax=cx+r+14+int(4*math.sin(t*10)); d.polygon([(ax,cy),(ax+22,cy-12),(ax+22,cy+12)],fill=(255,40,50),outline=(255,255,255)); d.rectangle([ax+22,cy-5,ax+50,cy+5],fill=(255,40,50),outline=(255,255,255))
    pxtext(im,'BALAO CAIDO!',135,cy-r-18,1,(255,255,255),(0,0,0),(200,20,30))
    return hudcam(im,t,'CAM 04  FESTAS')
# ---- balão e barbante com design melhor
def curve(d,p0,p1,sag=0,col=(238,238,230),w=1,n=18):
    pts=[(p0[0]+(p1[0]-p0[0])*i/n, p0[1]+(p1[1]-p0[1])*i/n+sag*4*(i/n)*(1-i/n)) for i in range(n+1)]; d.line([(int(a),int(b)) for a,b in pts],fill=col,width=w); return pts
def balloon_gfx(d,x,y,c,r=13,knot=True):
    d.ellipse([x-r,y-r-1,x+r,y+r+9],fill=c,outline=tuple(int(v*.5) for v in c)); d.ellipse([x-r+5,y-r+4,x-r+10,y-r+11],fill=tuple(min(255,v+95) for v in c)); d.point((x+r-6,y+r),fill=tuple(int(v*.65) for v in c))
    if knot: d.polygon([(x-3,y+r+8),(x+3,y+r+8),(x,y+r+13)],fill=tuple(int(v*.78) for v in c))
def s8(t):  # gancho da revelação 37.3–42.6
    lt=t-37.3
    if lt<1.2:
        sec=Image.open(E+'cenarios/sala_seguranca_monitores.png').convert('RGBA'); z=lerp(1,3.3,ease(lt/1.0)) if lt<1.0 else 3.3
        im=zoom(sec,z,136,188); im=rewind(im,t,37.3,1.2)
        if lt<.15: im=flash(im,t,37.3,.15)
        return im
    im=Image.open(E+'cenarios/sala_festas_baloes.png').convert('RGBA'); z=1.0
    if t>=41.0: z=lerp(1.0,2.2,ease((t-41.0)/1.0))
    if z>1: im=zoom(im,z,100,384)
    im=camfx(im,t,.35); d=ImageDraw.Draw(im); pxtext(im,'CAM 04  FESTAS',70,36,1,(235,235,235),(0,0,0)); pxtext(im,'05:50',226,36,1,(235,235,235),(0,0,0))
    if t>=40.4:
        cw,ch=270/z,480/z; x0=cl(100-cw/2,0,270-cw); y0=cl(384-ch/2,0,480-ch); cx,cy=(100-x0)*z,(384-y0)*z; r=int(30*z/1.3)
        ang=cl((t-40.4)/.5)*6.28   # círculo desenhado à mão
        for a in np.linspace(0,ang,40): d.point((int(cx+r*math.cos(a-1.57)),int(cy+r*math.sin(a-1.57)*.92)),fill=(255,214,64,255)); d.point((int(cx+(r+1)*math.cos(a-1.57)),int(cy+(r+1)*math.sin(a-1.57)*.92)),fill=(255,214,64,255))
    if t>=41.6:   # lupa: nó do balão sem barbante
        k=ease((t-41.6)/.25); R_=int(52*k); lx,ly=200,150
        if R_>6:
            lens=Image.new('RGBA',(R_*2,R_*2),(0,0,0,0)); ld=ImageDraw.Draw(lens); ld.ellipse([0,0,R_*2-1,R_*2-1],fill=(60,120,230,255)); ld.ellipse([R_//3,R_//5,R_//2+8,R_//3+10],fill=(170,200,255,255))
            ld.polygon([(R_-9,R_+30*k),(R_+9,R_+30*k),(R_,R_+46*k)],fill=(50,100,200,255)); ld.rectangle([R_-12,R_+40*k,R_+12,R_+46*k],fill=(40,80,170,255))
            msk=Image.new('L',lens.size,0); ImageDraw.Draw(msk).ellipse([0,0,R_*2-1,R_*2-1],fill=255); im.paste(lens,(lx-R_,ly-R_),msk); d.ellipse([lx-R_,ly-R_,lx+R_,ly+R_],outline=(255,214,64),width=3)
            if k>.9: pxtext(im,'SEM FIO!',lx,ly+R_+8,1,(255,214,64),(0,0,0))
    return im
def clear_balloon(im,x,y):
    d=ImageDraw.Draw(im)
    for yy in range(40,y+34):
        q=yy//6*6; d.line([(x-16,yy),(x+16,yy)],fill=(40+q//12,22+q//40,56+q//14,255))
    for gx in range(0,270,30):
        if x-16<=gx<=x+16: d.line([(gx,40),(gx,y+34)],fill=(54,32,70))
def s9(t):
    im=Image.open(E+'cenarios/sala_festas_baloes.png').convert('RGBA'); lt=t-42.6; im=sepia(im); d=ImageDraw.Draw(im)
    cyc=(lt%1.5)/1.5; dirn=1 if int(lt/1.5)%2==0 else -1; bx=lerp(310,-40,cyc) if dirn==1 else lerp(-40,310,cyc)
    put(im,'personagens/balloon_boy.png',bx,470+int(4*abs(math.sin(lt*11))),.46,flip=(dirn==1),rot=3*math.sin(lt*11))
    if 12<bx<200:
        bub=Image.new('RGBA',(80,20),(0,0,0,0)); bd=ImageDraw.Draw(bub); bd.rounded_rectangle([0,0,79,19],5,fill=(255,255,255,255),outline=(0,0,0)); pxtext(bub,'HI! HELLO!',40,10,1,(0,0,0)); im.alpha_composite(bub,(int(bx-40),296))
    irr=cl((lt-.5)/3.6); sh=int(irr*3*math.sin(t*30))
    put(im,'personagens/mangle.png',70+sh,440,.5,rot=irr*4*math.sin(t*20))
    if irr>.5:
        for i in range(2): pxtext(im,'#',34+i*14,218-int(4*math.sin(t*14+i)),2,(230,40,40),(0,0,0))
    if lt>=4.3: k=ease((lt-4.3)/.15); pxtext(im,'!',70,196,int(6*k),(255,230,80),(0,0,0))
    pxtext(im,'TARDE ANTERIOR',135,36,1,(255,230,160),(0,0,0)); return vig_(im,.5)
def s10(t):  # Mangle puxa o barbante do balão azul 47.5–49.4
    lt=t-47.5; im=Image.open(E+'cenarios/sala_festas_baloes.png').convert('RGBA')
    if lt>=.9: clear_balloon(im,80,140)
    im=sepia(im); d=ImageDraw.Draw(im); reach=ease(lt/.5)
    put(im,'personagens/mangle.png',108,440,.5,rot=-2*reach+1.5*math.sin(t*9)*(lt>.5))
    sx,sy=118,305; hx,hy=lerp(sx,82,reach),lerp(sy,150,reach)
    d.line([(sx,sy),(int((sx+hx)/2)-8,int((sy+hy)/2)),(int(hx),int(hy))],fill=(236,236,240),width=3); d.ellipse([hx-4,hy-4,hx+4,hy+4],fill=(250,250,250),outline=(70,70,70))
    if lt<.9:
        d.line([(int(hx),int(hy)),(80,44)],fill=(238,238,230),width=1)   # barbante esticado
    else:
        q=cl((lt-.9)/.55); bx=lerp(80,100,q); by=lerp(165,384,q*q)-18*math.sin(q*3.14)
        balloon_gfx(d,int(bx),int(by),(220,170,90),12)    # balão (sépia) caindo
        end=(int(hx),int(hy)); curve(d,(80,44),end,sag=-8*(1-q),w=1)   # barbante solto na mão
    pxtext(im,'TARDE ANTERIOR',135,36,1,(255,230,160),(0,0,0)); return vig_(im,.5)
def s12(t):  # amarra e passa o barbante 53.4–56.9
    lt=t-53.4; im=Image.open(E+'cenarios/corredor_camera_0600.png').convert('RGBA'); d=ImageDraw.Draw(im); d.rectangle([0,20,270,64],fill=(14,20,26,255))
    p=ease(lt/2.4); x2,y2=lerp(104,172,p),lerp(206,170,p)
    curve(d,(104,206),(int(x2),int(y2)),sag=10*(1-p)+2,w=1)
    d.ellipse([98,198,110,210],outline=(238,238,230),width=1); d.line([(102,202),(110,212)],fill=(238,238,230))   # nó
    ax,ay=lerp(190,x2+4,ease((lt-.1)/.6)),lerp(150,y2,ease((lt-.1)/.6)); d.line([(190,150),(int(ax),int(ay))],fill=(230,230,235),width=3); d.ellipse([ax-4,ay-4,ax+4,ay+4],fill=(250,250,250),outline=(80,80,80))
    pxtext(im,'ARMADILHA',135,36,1,(255,214,64),(0,0,0)); return vig_(im,.45)
def s13(t):  # puxa a caixa e pega as pilhas 56.9–60.8
    lt=t-56.9; im=Image.open(E+'cenarios/corredor_camera_0600.png').convert('RGBA'); d=ImageDraw.Draw(im); d.rectangle([0,20,270,64],fill=(14,20,26,255)); d.rectangle([38,190,104,229],fill=(14,20,26,255))
    slide=ease((lt-.8)/1.2); bx=lerp(40,100,slide); im.alpha_composite(BOX(),(int(bx),194))
    hx,hy=lerp(190,170,ease((lt-.7)/.4)),170; curve(d,(int(bx+60),205),(int(hx),int(hy)),sag=(1-slide)*2+0,w=1)
    arm=ease((lt-2.1)/.6); ex,ey=lerp(hx,bx+52,arm),lerp(hy,196,arm)
    d.line([(190,150),(int((190+ex)/2),int((150+ey)/2)),(int(ex),int(ey))],fill=(230,230,235),width=3); d.ellipse([ex-5,ey-5,ex+5,ey+5],fill=(250,250,250),outline=(80,80,80))
    if lt>=2.6:
        q=ease((lt-2.6)/1.1)
        for i in range(3): px=lerp(bx+16+i*12,176+i*6,q); py=lerp(194,150-i*3,q)-12*math.sin(q*math.pi); im.alpha_composite(img('props/pilha.png').resize((8,18),NE),(int(px),int(py)))
    pxtext(im,'06:00  RECONSTRUCAO',135,36,1,(255,214,64),(0,0,0)); return vig_(im,.45)

# ===== v3: rig da Mangle (cabeça articulada + braços de corrente) e cenas de ação =====
def _mparts():
    if 'mp' not in _C:
        m=img('personagens/mangle.png').copy(); head=m.crop((0,0,194,126)); body=m.copy(); ImageDraw.Draw(body).rectangle([0,0,194,125],fill=(0,0,0,0)); _C['mp']=(body,head)
    return _C['mp']
def draw_mangle(im,cx,fy,k=.5,head=0.,lean=0.,flip=False,sy=1.,red=False,only_head=False,hdx=0,hdy=0):
    """corpo + cabeça articulada. Retorna função de ponto: (x,y) do sprite -> mundo (sem rotação do corpo)."""
    body,hd=_mparts()
    if red: hd=img('personagens/mangle_odio.png').crop((0,0,194,126))
    B=body.resize((int(194*k),int(374*k)),NE); Hh_=hd.resize((int(194*k),int(126*k)),NE)
    if flip: B=B.transpose(Image.FLIP_LEFT_RIGHT); Hh_=Hh_.transpose(Image.FLIP_LEFT_RIGHT)
    if sy!=1: B=B.resize((B.width,int(B.height*sy)),NE)
    x0=int(cx-B.width/2); y0=int(fy-B.height)
    if not only_head:
        if lean:
            pad=Image.new('RGBA',(B.width*2,B.height*2),(0,0,0,0)); pad.paste(B,(B.width//2,B.height)); pad=pad.rotate(lean,resample=NE,center=(B.width,2*B.height)); im.alpha_composite(pad,(x0-B.width//2,y0-B.height))
        else: im.alpha_composite(B,(x0,y0))
    pv=(Hh_.width/2,Hh_.height-int(6*k)); pad=Image.new('RGBA',(Hh_.width*2,Hh_.height*2),(0,0,0,0)); pad.paste(Hh_,(Hh_.width//2,Hh_.height//2)); pad=pad.rotate(head+lean,resample=NE,center=(Hh_.width/2+Hh_.width//2,Hh_.height-int(6*k)+Hh_.height//2))
    im.alpha_composite(pad,(int(x0-Hh_.width//2+hdx),int(y0-Hh_.height//2+hdy)))
    return lambda p:(x0+p[0]*k*(-1 if flip else 1)+(B.width if flip else 0),y0+p[1]*k*sy)
SH_L=(66,150); SH_R=(130,150)
def hand(d,p,ang,state='open',s=1.):
    x,y=p; cs,sn=math.cos(ang),math.sin(ang); 
    if state=='open':
        for a in (-.7,-.25,.25,.7): d.line([(x,y),(x+int(8*s*math.cos(ang+a)),y+int(8*s*math.sin(ang+a)))],fill=(240,240,246),width=2)
        d.ellipse([x-4*s,y-4*s,x+4*s,y+4*s],fill=(250,250,252),outline=(60,60,72))
    elif state=='grab':
        d.ellipse([x-5*s,y-5*s,x+5*s,y+5*s],fill=(250,250,252),outline=(60,60,72))
        for a in (-.5,0,.5): d.ellipse([x+7*s*math.cos(ang+a)-2,y+7*s*math.sin(ang+a)-2,x+7*s*math.cos(ang+a)+2,y+7*s*math.sin(ang+a)+2],fill=(235,235,240),outline=(60,60,72))
    else: d.ellipse([x-5*s,y-5*s,x+5*s,y+5*s],fill=(250,250,252),outline=(60,60,72))
def chain_arm(im,p0,p1,t=0.,bend=16,wob=3,state='open',link=7.5,s=1.):
    d=ImageDraw.Draw(im); x0,y0=p0; x1,y1=p1; L=math.hypot(x1-x0,y1-y0)+1e-6; nx,ny=-(y1-y0)/L,(x1-x0)/L
    cxp=(x0+x1)/2+nx*bend+nx*wob*math.sin(t*9); cyp=(y0+y1)/2+ny*bend+ny*wob*math.sin(t*9)+6
    pts=[((1-u)**2*x0+2*u*(1-u)*cxp+u*u*x1,(1-u)**2*y0+2*u*(1-u)*cyp+u*u*y1) for u in np.linspace(0,1,max(6,int(L/link)))]
    for i in range(len(pts)-1): d.line([pts[i],pts[i+1]],fill=(70,72,82),width=2)
    for i,(x,y) in enumerate(pts[:-1]):
        if i%2==0: d.ellipse([x-3,y-2,x+3,y+2],fill=(176,180,192),outline=(52,54,62))
        else: d.ellipse([x-2,y-3,x+2,y+3],fill=(150,154,166),outline=(52,54,62))
    ang=math.atan2(pts[-1][1]-pts[-3][1],pts[-1][0]-pts[-3][0]); hand(d,pts[-1],ang,state,s); return pts[-1]
def overshoot(q,a=1.15): q=cl(q); return 1+ (a+1)*(q-1)**3 + a*(q-1)**2 if q<1 else 1.
def spr_str(d,p0,p1,sag=0,col=(238,238,230),w=1): return curve(d,p0,p1,sag,col,w)
# ---- S9: flashback — irritação crescente
def s9(t):
    im=Image.open(E+'cenarios/sala_festas_baloes.png').convert('RGBA'); lt=t-42.6; im=sepia(im)
    cyc=(lt%1.5)/1.5; dirn=1 if int(lt/1.5)%2==0 else -1; bx=lerp(310,-40,cyc) if dirn==1 else lerp(-40,310,cyc)
    put(im,'personagens/balloon_boy.png',bx,470+int(4*abs(math.sin(lt*11))),.46,flip=(dirn==1),rot=3*math.sin(lt*11))
    if 12<bx<200:
        bub=Image.new('RGBA',(80,20),(0,0,0,0)); bd=ImageDraw.Draw(bub); bd.rounded_rectangle([0,0,79,19],5,fill=(255,255,255,255),outline=(0,0,0)); pxtext(bub,'HI! HELLO!',40,10,1,(0,0,0)); im.alpha_composite(bub,(int(bx-40),296))
    irr=cl((lt-.4)/3.6); sh=irr*3*math.sin(t*28)
    f=draw_mangle(im,75+sh,440,.5,head=irr*9*math.sin(t*(8+irr*14)),lean=-irr*2,red=irr>.75,sy=1-.012*irr*math.sin(t*20))
    d=ImageDraw.Draw(im)
    # punhos de corrente cerrando conforme a raiva sobe
    for sgn,sh_ in ((-1,SH_L),(1,SH_R)):
        s0=f(sh_); tgt=(s0[0]+sgn*(22-irr*10),s0[1]-26-irr*18+4*math.sin(t*12+sgn)); chain_arm(im,s0,tgt,t,bend=10,state='grab' if irr>.3 else 'open')
    if irr>.45:
        for i in range(3): px,py=75+(-30+i*30),208-int(8*abs(math.sin(t*10+i))); pxtext(im,'#',px,py,2,(230,40,40),(0,0,0))
    if lt>=4.3: k=ease((lt-4.3)/.15); pxtext(im,'!',75,196,int(6*k),(255,230,80),(0,0,0))
    pxtext(im,'TARDE ANTERIOR',135,36,1,(255,230,160),(0,0,0)); return vig_(im,.5)
# ---- S10: pega o barbante do balão e arranca
def s10(t):
    lt=t-47.5; im=Image.open(E+'cenarios/sala_festas_baloes.png').convert('RGBA')
    if lt>=1.25: clear_balloon(im,80,140)
    im=sepia(im); d=ImageDraw.Draw(im)
    ant=ease(lt/.35)*(lt<.35)+(1 if lt>=.35 else 0)
    head=lerp(0,-10,ease(lt/.4)) if lt<1.3 else lerp(-10,6,ease((lt-1.3)/.3))
    f=draw_mangle(im,108,440,.5,head=head,lean=(-3*ease(lt/.4) if lt<1.25 else 4*ease((lt-1.25)/.2)*(1-ease((lt-1.5)/.5))),red=lt>1.25)
    sh=f(SH_R)
    rk=overshoot((lt-.35)/.55) if lt>=.35 else 0
    if lt<.35: tgt=(sh[0]-6,sh[1]-14*ease(lt/.35))
    elif lt<.9: tgt=(lerp(sh[0],80,rk),lerp(sh[1]-14,100,rk))
    elif lt<1.25: pull=ease((lt-.9)/.35); tgt=(80-6*pull,100+26*pull)
    else: tgt=(lerp(74,sh[0]-6,ease((lt-1.25)/.45)),lerp(126,sh[1]-34,ease((lt-1.25)/.45)))
    # barbante e balão
    if lt<1.25:
        tension=cl((lt-.9)/.35); end=(tgt[0],tgt[1]) if lt>=.9 else (80,100)
        curve(d,(80,44),(80 if lt<.9 else tgt[0],140 if lt<.9 else tgt[1]) if False else (80,126+int(10*tension)),sag=0,w=1)
        by=140+int(8*tension*math.sin(min(1,tension)*3)); squash=1+.08*tension
        balloon_gfx(d,80,by,(222,172,92),12)
    else:
        q=cl((lt-1.25)/.5); bx=lerp(80,100,q); by=lerp(145,384,q*q)
        if lt>=1.75:
            bb=cl((lt-1.75)/.5); by=384-int(22*abs(math.sin(bb*3.14*1.6))*(1-bb))
        balloon_gfx(d,int(bx),int(by),(222,172,92),12)
        curve(d,(int(tgt[0]),int(tgt[1])),(int(tgt[0]+8*math.sin(t*14)*(1-ease((lt-1.25)/.6))),int(tgt[1]+36)),sag=6*math.sin(t*18),w=1)   # ponta solta do barbante
    st='open' if lt<.75 else 'grab'
    chain_arm(im,sh,tgt,t,bend=-18 if lt<.9 else -10,wob=2,state=st)
    pxtext(im,'TARDE ANTERIOR',135,36,1,(255,230,160),(0,0,0)); return vig_(im,.5)
# ---- S11: quebra os fios da câmera
def vent_peek(im,t,show=1.,red=True,clip=(152,122,236,176)):
    L=Image.new('RGBA',im.size,(0,0,0,0)); head=img('personagens/mangle_odio.png' if red else 'personagens/mangle.png').crop((0,0,194,126)); kk=.34
    h=head.resize((int(194*kk),int(126*kk)),NE); L.alpha_composite(h,(int(194-h.width/2+2*math.sin(t*3)),int(176-h.height*show)))
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rectangle(clip,fill=255); L.putalpha(Image.composite(L.split()[3],Image.new('L',im.size,0),m)); im.alpha_composite(L)
    d=ImageDraw.Draw(im)
    for x in range(156,236,9): d.rectangle([x,124,x+3,174],fill=(46,52,58)); d.line([(x,124),(x,174)],fill=(78,86,94))
def s11(t):
    lt=t-49.4; im=Image.open(E+'cenarios/corredor_camera_0600.png').convert('RGBA'); d=ImageDraw.Draw(im); d.rectangle([0,20,270,64],fill=(14,20,26,255)); im.alpha_composite(BOX(),(40,200)); cut=lt>=2.0
    vent_peek(im,t,ease(lt/.4))
    d=ImageDraw.Draw(im); d.rectangle([28,60,72,80],fill=(36,38,44),outline=(110,114,120)); d.rectangle([66,66,78,74],fill=(22,24,28),outline=(90,94,100)); d.ellipse([32,66,40,74],fill=(230,40,40) if (not cut and int(t*4)%2==0) else (60,10,10))
    W_=[(220,60,60),(60,120,220),(235,200,60)]
    pull=ease((lt-1.4)/.6) if 1.4<=lt<2.0 else 0
    if not cut:
        for i,c in enumerate(W_): curve(d,(40+i*4,80),(40+i*4-int(pull*4)+int(2*math.sin(t*5)),118+10*i+int(pull*6)),sag=3*(1-pull),col=c,w=2)
    else:
        q=cl((lt-2.0)/.5)
        for i,c in enumerate(W_):
            d.line([(40+i*4,80),(40+i*4+int(2*math.sin(i)),88)],fill=c,width=2)
            curve(d,(48+i*4+int(q*8),100+int(q*q*70)),(56+i*3+int(q*10),128+int(q*q*60)),sag=6,col=c,w=2)
        if lt<2.6:
            for j in range(14): d.point((50+int(16*math.cos(j*1.9+lt*40)),88+int(12*math.sin(j*1.3+lt*55))),fill=(255,240,140))
    reach=overshoot((lt-.35)/.8) if lt<1.4 else (1 if lt<2.0 else 1-ease((lt-2.1)/.6))
    if lt>=.35:
        tgt=(lerp(190,60,reach),lerp(158,92,reach)) ; chain_arm(im,(196,156),tgt,t,bend=-14,wob=2,state='open' if lt<1.4 else 'grab')
    if 1.9<lt<2.1: d.line([(52,86),(68,98)],fill=(255,255,210),width=1); d.line([(68,86),(52,98)],fill=(255,255,210),width=1)
    pxtext(im,'CORREDOR  05:59',135,36,1,(255,214,64),(0,0,0)); im=camfx(im,t,.3); return vig_(im,.45)
# ---- S12: amarra o barbante na caixa e passa até a ventilação
def s12(t):
    lt=t-53.4; im=Image.open(E+'cenarios/corredor_camera_0600.png').convert('RGBA'); d=ImageDraw.Draw(im); d.rectangle([0,20,270,64],fill=(14,20,26,255)); vent_peek(im,t,1.); im.alpha_composite(BOX(),(40,200))
    d=ImageDraw.Draw(im); hx0=(196,158)
    if lt<1.0:   # leva a ponta do barbante até a caixa
        r=ease(lt/1.0); tgt=(lerp(190,104,r),lerp(160,212,r)); end=chain_arm(im,hx0,tgt,t,bend=-18,wob=3,state='grab'); curve(d,(int(end[0]),int(end[1])),(int(end[0]+24),int(end[1]-20)),sag=-8,w=1)
    elif lt<2.0:   # laça e dá o nó
        a=(lt-1.0)*14; tgt=(104+int(5*math.cos(a)),212+int(4*math.sin(a))); end=chain_arm(im,hx0,tgt,t,bend=-14,wob=1,state='grab')
        k=cl((lt-1.0)/1.0); n=int(k*28)
        for i in range(n): ang=i*.55; d.point((104+int(7*math.cos(ang)*(1-i/60)),212+int(5*math.sin(ang)*(1-i/60))),fill=(238,238,230))
        if lt>1.8: d.ellipse([99,208,109,217],outline=(238,238,230),width=2)
    else:          # puxa a linha de volta até a ventilação
        p=ease((lt-2.0)/1.2); x2,y2=lerp(104,176,p),lerp(212,172,p); d.ellipse([99,208,109,217],outline=(238,238,230),width=2)
        sag=lerp(18,3,ease((lt-2.0)/.5)); curve(d,(104,212),(int(x2),int(y2)),sag=sag,w=1); chain_arm(im,hx0,(x2+2,y2),t,bend=-8,wob=1,state='grab')
        if .9<(lt-2.0)<1.3: d.line([(100,209),(96,204)],fill=(255,255,255),width=1)   # tranco
    pxtext(im,'ARMADILHA',135,36,1,(255,214,64),(0,0,0)); return vig_(im,.45)
# ---- S13: puxa a caixa e pega as pilhas
def s13(t):
    lt=t-56.9; im=Image.open(E+'cenarios/corredor_camera_0600.png').convert('RGBA'); d=ImageDraw.Draw(im); d.rectangle([0,20,270,64],fill=(14,20,26,255)); vent_peek(im,t,1.)
    d=ImageDraw.Draw(im); steps=int(cl(lt/2.0)*10); bx=40+steps*6+int(3*ease(((lt/2.0*10)%1)*2 if lt<2.0 else 0)); bx=min(bx,100) if lt<2.0 else 100
    # tranco da caixa: cada puxada leva ~.2 s
    box=BOX().copy(); 
    if lt>=2.4:  # tampa aberta
        bd=ImageDraw.Draw(box); bd.rectangle([2,2,57,10],fill=(14,10,6)); 
    im.alpha_composite(box,(int(bx),200))
    d=ImageDraw.Draw(im)
    if lt<2.1:   # puxando mão-sobre-mão: barbante tensionado até a caixa
        phase=(lt*5)%1; handA=(176+int(10*phase),166) ; handB=(176+int(10*(1-phase)),170)
        curve(d,(int(bx+60),213),(176,168),sag=0,w=1)
        for hh,st in ((handA,'grab'),(handB,'grab')): chain_arm(im,(196,158),hh,t,bend=-6,wob=1,state=st,s=.9)
        for i in range(4): d.point((int(bx+62+((i*20+lt*160)%max(1,176-bx-62))),200),fill=(255,255,255)) if False else None
    else:
        r=ease((lt-2.1)/.6)
        if lt<3.4:
            tgt=(lerp(180,bx+30,r),lerp(166,192,r)); 
            if lt>=2.7: dip=ease((lt-2.7)/.25); tgt=(bx+30,192+int(14*dip))
            st='open' if lt<2.9 else 'grab'
            if lt>=3.0:   # sai com as pilhas
                up=ease((lt-3.0)/.4); tgt=(lerp(bx+30,178,up),lerp(206,150,up)); 
            end=chain_arm(im,(196,158),tgt,t,bend=-14,wob=1,state=st)
            if lt>=2.9:
                for i in range(3): px,py=end[0]-8+i*5,end[1]-14+int(2*math.sin(t*8+i)); im.alpha_composite(img('props/pilha.png').resize((6,14),NE),(int(px),int(py)))
            if 2.7<=lt<3.0:
                for j in range(5): d.point((int(bx+20+j*8),200-int((lt-2.7)*40)-j%3),fill=(255,240,140))
        else:
            r=ease((lt-3.4)/.4); end=chain_arm(im,(196,158),(lerp(178,196,r),lerp(150,158,r)),t,bend=-10,state='grab')
            for i in range(3): im.alpha_composite(img('props/pilha.png').resize((6,14),NE),(int(end[0]-8+i*5),int(end[1]-14)))
    pxtext(im,'06:00  RECONSTRUCAO',135,36,1,(255,214,64),(0,0,0)); return vig_(im,.45)
# ---- S14: acordada, inquieta
def s14(t):
    im=Image.open(E+'cenarios/ventilacao.png').convert('RGBA'); lt=t-60.8
    f=draw_mangle(im,135+6*math.sin(t*1.7),372,.62,head=8*math.sin(t*2.4),lean=2*math.sin(t*1.3),red=True)
    for sgn,sh_ in ((-1,SH_L),(1,SH_R)):
        s0=f(sh_); chain_arm(im,s0,(s0[0]+sgn*(30+6*math.sin(t*5+sgn)),s0[1]+22+5*math.sin(t*6)),t,bend=8,state='open' if int(t*4)%2 else 'grab',s=.9)
    d=ImageDraw.Draw(im); 
    pxtext(im,'CAM 06  VENTILACAO',80,36,1,(235,235,235),(0,0,0)); pxtext(im,'05:58',226,36,1,(235,235,235),(0,0,0))
    if int(t*2)%2==0: pxtext(im,'● REC',230,50,1,(230,40,40),(0,0,0))
    if lt>=1.5: tag=Image.new('RGBA',(92,20),(0,0,0,0)); td=ImageDraw.Draw(tag); td.rectangle([0,0,91,19],fill=(0,0,0,200),outline=(255,60,60)); pxtext(tag,'ACORDADA!',46,10,1,(255,80,80)); im.alpha_composite(tag,(90,440))
    return camfx(im,t,.8)

# ===== v4: correções =====
def _mparts():
    if 'mp' not in _C:
        m=img('personagens/mangle.png').copy(); head=m.crop((0,0,194,126)); body=m.copy(); bd=ImageDraw.Draw(body)
        bd.rectangle([0,0,194,125],fill=(0,0,0,0))
        bd.rectangle([0,162,78,262],fill=(0,0,0,0)); bd.rectangle([122,100,194,262],fill=(0,0,0,0))   # tira os braços/mãos do sprite (desenhados no rig)
        hm=Image.new('L',(194,126),0); ImageDraw.Draw(hm).rectangle([42,0,160,125],fill=255); head.putalpha(Image.composite(head.split()[3],Image.new('L',(194,126),0),hm))
        _C['mp']=(body,head)
    return _C['mp']
SH_L=(84,168); SH_R=(116,168)
def _bonnie_1arm():
    if 'b1' not in _C:
        b=img('personagens/bonnie_original.png').copy(); ImageDraw.Draw(b).rectangle([93,106,140,142],fill=(0,0,0,0)); _C['b1']=b
    return _C['b1']
def s4(t):
    im=Image.open(E+'cenarios/sala_de_jogos_reutilizado.png').convert('RGBA'); lt=t-16.8
    k=0.95; AX=138; AFY=410; FLOOR=416
    jx=math.sin(t*3.2)*.9; press=int(t*4.5)%3; pr=press if (t*4.5)%1<.55 else -1
    ar=gfx2.arcade(t,jx,pr,pr>=0 and press==0).resize((int(144*k),int(300*k)),NE); ax0=AX-ar.width//2; ay0=AFY-ar.height
    L=Image.new('RGBA',im.size,(0,0,0,0)); dl=ImageDraw.Draw(L); dl.ellipse([ax0-10,AFY-8,ax0+ar.width+10,AFY+10],fill=(0,0,0,110))
    dl.ellipse([8,FLOOR-14,100,FLOOR+2],fill=(0,0,0,130)); dl.ellipse([168,FLOOR-14,262,FLOOR+2],fill=(0,0,0,130)); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(3)))
    im.alpha_composite(ar,(ax0,ay0))
    def loc(p): return (ax0+p[0]*k, ay0+p[1]*k)
    jx0,jy0=loc(gfx2.JOY); jx0+=5*jx*k; jy0-=14*k
    # Withered: escala resolvida para que os pés fiquem no chão e a mão alcance o joystick
    sp1=img('personagens/withered_bonnie_braco.png'); hx1,hy1=gfx2.hand_of(sp1,'right'); kc=.6
    kc=(FLOOR-jy0)/(sp1.height-hy1); kc=min(.75,max(.5,kc)); sp=sc('personagens/withered_bonnie_braco.png',kc); hx,hy=gfx2.hand_of(sp,'right')
    wx=int(jx0-hx); wy=FLOOR-sp.height-int(1*abs(math.sin(t*7))); im.alpha_composite(sp,(wx,wy+ (0)))
    # mão do Withered encosta no joystick
    # Bonnie: um braço do sprite + um braço desenhado
    kb=1.12; bs=_bonnie_1arm(); bsp=bs.resize((int(bs.width*kb),int(bs.height*kb)),NE).transpose(Image.FLIP_LEFT_RIGHT)
    bb=bsp.split()[3].getbbox(); bob=int(2*abs(math.sin(t*9+1.3)))
    bx0=int(214-bsp.width/2); by0=FLOOR-bb[3]-bob; im.alpha_composite(bsp,(bx0,by0))
    # braço do design: dois segmentos (braço + antebraço/punho) movidos do ombro até o botão
    src=img('personagens/bonnie_original.png').crop((93,106,118,142)).transpose(Image.FLIP_LEFT_RIGHT)
    src=src.resize((int(src.width*kb),int(src.height*kb)),NE); hh=src.height//2; up=src.crop((0,0,src.width,hh)); lo=src.crop((0,hh,src.width,src.height))
    shx,shy=bx0+(139-117)*kb+src.width/2, by0+106*kb+1
    bx_,by_=loc(gfx2.BTN[max(pr,0)]); hxp,hyp=bx_+8,by_+(0 if pr>=0 else -5)+6
    dx,dy=hxp-shx,hyp-shy; dist=max(8,math.hypot(dx,dy)); l=max(hh*1.15,dist*.56); dist=min(dist,2*l-1)
    base=math.atan2(dy,dx); hgt=math.sqrt(max(0,l*l-(dist/2)**2)); ex=shx+math.cos(base)*dist/2+math.sin(base)*hgt*-1; ey=shy+math.sin(base)*dist/2+math.cos(base)*hgt*1
    if ey<shy+dist*.3*math.sin(base): ex=shx+math.cos(base)*dist/2+math.sin(base)*hgt; ey=shy+math.sin(base)*dist/2-math.cos(base)*hgt
    def seg(pc,p0,p1):
        L_=max(2,int(math.hypot(p1[0]-p0[0],p1[1]-p0[1])+2)); pcs=pc.resize((pc.width,L_),NE); ang=math.degrees(math.atan2(p1[1]-p0[1],p1[0]-p0[0]))-90
        pad=Image.new('RGBA',(pcs.width*4+L_*2,pcs.width*4+L_*2),(0,0,0,0)); c=(pad.width//2,pad.height//2); pad.alpha_composite(pcs,(c[0]-pcs.width//2,c[1])); pad=pad.rotate(-ang,resample=Image.BICUBIC if False else NE,center=c)
        im.alpha_composite(pad,(int(p0[0]-c[0]),int(p0[1]-c[1])))
    seg(up,(shx,shy),(ex,ey)); seg(lo,(ex,ey),(hxp,hyp))
    return vig_(im,.4)
# ---- Toy Freddy nas 6 câmeras (cada quadradinho com cena ao vivo)
def _tile(i,t):
    if i==0: im=s3(11.3+((t*1.1)%5)); c=(0,150,270,420)
    elif i==1: im=s4(17.0+((t*1.0)%5)); c=(0,200,270,470)
    elif i==2: im=Image.open(E+'cenarios/sala_festas_baloes.png').convert('RGBA'); put(im,'personagens/toy_freddy.png',135,440,.5); c=(0,200,270,470)
    elif i==3: im=Image.open(E+'cenarios/corredor_camera_0600.png').convert('RGBA'); c=(0,150,270,420)
    elif i==4: im=Image.open(E+'cenarios/sala_festas_baloes.png').convert('RGBA'); c=(0,200,270,470)
    else:
        im=Image.open(E+'cenarios/ventilacao.png').convert('RGBA'); put(im,'personagens/mangle_odio.png',135+3*math.sin(t*14),372,.62,rot=3*math.sin(t*17)); L_=Image.new('RGBA',im.size,(255,0,0,int(55+30*math.sin(t*12)))); im.alpha_composite(L_); c=(62,118,208,264)
    return im.crop(c).resize((74,74),NE)
def _cursor(im,x,y,click=0):
    d=ImageDraw.Draw(im); P=[(0,0),(0,13),(4,10),(7,16),(9,15),(6,9),(11,9)]; Q=[(int(x+a),int(y+b)) for a,b in P]
    d.polygon([(a+1,b+1) for a,b in Q],fill=(0,0,0)); d.polygon(Q,fill=(255,255,255),outline=(0,0,0))
    if click>0: d.ellipse([x-5-click*10,y-5-click*10,x+5+click*10,y+5+click*10],outline=(255,255,255),width=1)
def s5(t):  # 22.3–25.3
    lt=t-22.3; MON=[(12,60),(98,60),(184,60),(12,150),(98,150),(184,150)]
    # cronograma: (início,fim,tipo,índice)
    TL=[(0,.45,'g',0),(.45,1.05,'c',0),(1.05,1.19,'g',1),(1.19,1.79,'c',1),(1.79,1.93,'g',5),(1.93,2.48,'c',5),(2.48,2.62,'g',4),(2.62,3.15,'c',4)]
    for a,b,k,i in TL:
        if a<=lt<b: break
    if k=='g':
        im=Image.open(E+'cenarios/sala_seguranca_monitores.png').convert('RGBA')
        for j,(x,y) in enumerate(MON):
            tl=_tile(j,t); tl=camfx(tl.resize((74,74)),t+j,.4) if False else tl
            ov=Image.new('RGBA',(74,74),(40,90,70,38)); tl=tl.convert('RGBA'); tl.alpha_composite(ov)
            for yy in range(0,74,3): ImageDraw.Draw(tl).line([(0,yy),(73,yy)],fill=(0,0,0,50))
            im.alpha_composite(tl,(x,y))
        d=ImageDraw.Draw(im); x,y=MON[i]; d.rectangle([x-3,y-3,x+77,y+77],outline=(255,255,255),width=2)
        # cursor: sai da posição anterior e chega no quadradinho
        prev=[j for a2,b2,k2,j in TL if b2<=a and k2=='c']; px,py=(MON[prev[-1]][0]+37,MON[prev[-1]][1]+37) if prev else (135,235)
        q=ease((lt-a)/max(.01,(b-a)*.7)); cx_=lerp(px,x+40,q); cy_=lerp(py,y+42,q); _cursor(im,cx_,cy_,click=max(0,(lt-(a+(b-a)*.7))/((b-a)*.3)) if q>=1 else 0)
        put(im,'personagens/toy_freddy.png',135+2*math.sin(t*2),510,.62,rot=-1.5*math.sin(t*1.7)); pxtext(im,'05:50',135,40,2,(255,255,255),(0,0,0)); return camfx(vig_(im),t,.15)
    u=(lt-a)/(b-a); zin=ease(u*4) if u<.25 else 1
    if i==0: fr=hudcam(s3(11.3+(lt-a)*1.6),t,'CAM 01  COZINHA')
    elif i==1: fr=hudcam(s4(17.0+(lt-a)*1.1),t,'CAM 02  JOGOS')
    elif i==5:
        im=Image.open(E+'cenarios/ventilacao.png').convert('RGBA'); put(im,'personagens/mangle_odio.png',135+4*math.sin(t*14),372,.62,rot=3*math.sin(t*17),sy=1+.015*math.sin(t*9))
        L=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(L).ellipse([60,120,210,330],fill=(255,0,0,int(30+18*math.sin(t*12)))); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(12))); fr=hudcam(im,t,'CAM 06  VENTILACAO')
    else:   # balões: só um leve zoom no balão caído
        base=Image.open(E+'cenarios/sala_festas_baloes.png').convert('RGBA'); z=lerp(1.0,1.22,ease(u)); cw,chh=270/z,480/z; fx,fy=100,384
        x0=max(0,min(270-cw,fx-cw*.45)); y0=max(0,min(480-chh,fy-chh*.78)); fr=hudcam(base.crop((int(x0),int(y0),int(x0+cw),int(y0+chh))).resize((270,480),NE),t,'CAM 05  FESTAS')
    if u<.25:   # expansão a partir do quadradinho
        x,y=MON[i]; s_=lerp(74/270,1,zin); w_,h_=max(8,int(270*s_)),max(8,int(480*s_)); bg=Image.open(E+'cenarios/sala_seguranca_monitores.png').convert('RGBA'); sm=fr.resize((w_,h_),NE)
        cx_=lerp(x+37,135,zin); cy_=lerp(y+37,240,zin); bg.alpha_composite(sm,(int(cx_-w_/2),int(cy_-h_/2))); return bg
    return fr

# ===== v9: final comemorativo da Mangle (últimos 2 s) =====
T16=OLDT(67.75)
def _star(d,x,y,r,c):
    d.polygon([(x,y-r),(x+r*.3,y-r*.3),(x+r,y),(x+r*.3,y+r*.3),(x,y+r),(x-r*.3,y+r*.3),(x-r,y),(x-r*.3,y-r*.3)],fill=c)
def _heart(d,x,y,r,c):
    d.ellipse([x-r,y-r,x,y],fill=c); d.ellipse([x,y-r,x+r,y],fill=c); d.polygon([(x-r,y-r*.45),(x+r,y-r*.45),(x,y+r*.9)],fill=c)
def s16(t):
    lt=cl(NEWT(t)-67.75)/1 if False else max(0.,NEWT(t)-67.75)
    W_,H_=270,480; im=Image.new('RGBA',(W_,H_),(255,150,200,255)); d=ImageDraw.Draw(im)
    for y in range(H_):   # degradê rosa
        k=y/H_; d.line([(0,y),(W_,y)],fill=(int(255-10*k),int(120+70*k),int(185+30*k),255))
    # raios girando
    ov=Image.new('RGBA',(W_,H_),(0,0,0,0)); od=ImageDraw.Draw(ov); cx,cy=135,250; n=14
    for i in range(n):
        a0=lt*.9+i*2*math.pi/n; a1=a0+math.pi/n; R_=420
        od.polygon([(cx,cy),(cx+R_*math.cos(a0),cy+R_*math.sin(a0)),(cx+R_*math.cos(a1),cy+R_*math.sin(a1))],fill=(255,235,245,70))
    im.alpha_composite(ov); d=ImageDraw.Draw(im)
    # bolinhas
    for i in range(36):
        rr=random.Random(i); x=rr.randint(0,270); y=(rr.randint(0,480)+lt*10*(1+i%3)*.5)%480; r=rr.randint(2,5); d.ellipse([x-r,y-r,x+r,y+r],fill=(255,255,255,90))
    # brilho atrás da Mangle
    gl=Image.new('RGBA',(W_,H_),(0,0,0,0)); ImageDraw.Draw(gl).ellipse([20,150,250,420],fill=(255,245,200,int(110+40*math.sin(lt*8)))); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(22)))
    # Mangle: entra com pop, dança
    pop=overshoot(lt/.35,1.9) if lt<.35 else 1.
    bob=abs(math.sin(lt*7.5)); k=.72*max(.05,pop); fy=424-int(22*bob)
    sq=1+.05*(1-bob)*math.sin(lt*7.5)
    sh=Image.new('RGBA',(W_,H_),(0,0,0,0)); ImageDraw.Draw(sh).ellipse([75+int(14*bob),418,195-int(14*bob),434],fill=(150,30,90,90)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)))
    f=draw_mangle(im,135+int(8*math.sin(lt*3.7)),fy,k,head=10*math.sin(lt*7.5+.6),lean=4*math.sin(lt*3.75),sy=sq)
    for sgn,sh_ in ((-1,SH_L),(1,SH_R)):
        s0=f(sh_); w_=math.sin(lt*7.5+(0 if sgn<0 else math.pi))
        tgt=(s0[0]+sgn*(54*k/.8+10*w_),s0[1]-(70*k/.8)-18*w_); chain_arm(im,s0,tgt,lt,bend=sgn*10,wob=3,state='open',s=1.3)
    # confete
    cols=[(255,255,255),(255,220,60),(120,220,255),(180,255,160),(255,90,150),(190,130,255)]
    for i in range(70):
        rr=random.Random(100+i); x0=rr.randint(0,270); sp=rr.uniform(70,160); ph=rr.uniform(0,6.28); y=(-20+(lt*sp+rr.randint(0,480)))%520-20; x=x0+10*math.sin(lt*3+ph); c=cols[i%6]
        if i%7==0: _star(d,x,y,rr.randint(3,5),c)
        elif i%7==3: _heart(d,x,y,rr.randint(3,4),(255,80,140))
        else: d.rectangle([x,y,x+3,y+2+int(2*abs(math.sin(lt*9+ph)))],fill=c)
    # estrelinhas piscando em volta
    for i,(x,y) in enumerate(((40,200),(230,210),(55,330),(215,340),(135,150))):
        a=abs(math.sin(lt*6+i*1.3)); _star(d,x,y,int(3+6*a),(255,255,255))
    # CULPADA! (onda + pop)
    txt=Image.new('RGBA',(270,70),(0,0,0,0)); k_t=int(lerp(.2,1,cl(lt/.3))*5); 
    if k_t>0: pxtext(txt,'CULPADA!',135,35,k_t,(255,255,255),(150,20,90),(90,0,50))
    out=Image.new('RGBA',txt.size,(0,0,0,0))
    for x in range(txt.width): out.alpha_composite(txt.crop((x,0,x+1,70)),(x,int(5*math.sin(lt*8-x*.06))))
    im.alpha_composite(out,(0,34))
    # faixa MANGLE
    if lt>.45:
        q=ease((lt-.45)/.25); bw=int(160*q); rb=Image.new('RGBA',(270,30),(0,0,0,0)); rd=ImageDraw.Draw(rb)
        rd.rectangle([135-bw//2,3,135+bw//2,27],fill=(255,255,255,255),outline=(150,20,90),width=2)
        if q>.95: pxtext(rb,'MANGLE',135,15,2,(200,30,110))
        im.alpha_composite(rb,(0,108))
    # entrada: flash rosa
    if lt<.12: im=Image.blend(im,Image.new('RGBA',im.size,(255,255,255,255)),1-lt/.12)
    return im

SCN=[(0,8.4,s1),(8.4,11.3,s2),(11.3,16.8,s3),(16.8,22.3,s4),(22.3,25.45,s5),(25.45,28.2,s6),(28.2,37.3,s7),(37.3,42.6,s8),(42.6,47.5,s9),(47.5,49.4,s10),(49.4,53.4,s11),(53.4,56.9,s12),(56.9,60.8,s13),(60.8,64.6,s14),(64.6,T16,s15),(T16,99,s16)]

def frame(n):
    tn=n/FPS; t=OLDT(tn)
    for a,b,f in SCN:
        if a<=t<b: im=f(t); break
    cut=[a for a,b,f in SCN]
    for c in cut[1:]: im=flash(im,t,c)
    if tn<.3: im=Image.blend(Image.new('RGBA',im.size,(0,0,0,255)),im,ease(tn/.3))
    big=im.convert('RGB').resize((1080,1920),NE); big=subs(big,tn); d=ImageDraw.Draw(big,'RGBA'); d.text((540,1830),'heitorzinxp',font=FW,fill=(255,255,255,90),anchor='mm'); return big
if len(sys.argv)>1 and sys.argv[1]=='frames':
    for t in sys.argv[2:]: frame(int(float(t)*FPS)).resize((360,640)).save(f'/tmp/claude-0/s/519464560504/scratchpad/p2/fr_{t}.png')
    sys.exit()
os.makedirs(H+'/out',exist_ok=True); N=int(TEND*FPS)
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),'-i','-','-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p',H+'/out/v.mp4'],stdin=subprocess.PIPE)
for n in range(N): p.stdin.write(frame(n).tobytes())
p.stdin.close(); p.wait()
import build_mix
build_mix.write(H+'/out/mix.wav',build_mix.build(NEWT,TEND,H+'/narr_new.wav'))
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',H+'/out/mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-c:a','aac','-b:a','192k',H+'/out/a.m4a'],check=True)
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',H+'/out/v.mp4','-i',H+'/out/a.m4a','-c:v','copy','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',H+'/out/video_final.mp4'],check=True); print('ok')
