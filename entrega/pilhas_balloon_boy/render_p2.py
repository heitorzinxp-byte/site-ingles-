#!/usr/bin/env python3
"""Pilhas do Balloon Boy — ETAPA 2 (0–52,9 s): roubo, investigação, depoimentos, chamada e contagem. Uso: python3 render_p2.py [frames t...]"""
import sys,os,json,math,subprocess,random
sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/cup/cupcake/prod/lib')
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from pxfont import pxtext
H=os.path.dirname(os.path.abspath(__file__)); E=H+'/e1/'; FPS=30; TEND=38.2; W,Hh=270,480; NE=Image.NEAREST
WORDS=[w for w in json.load(open(H+'/new1.json'))['words'] if w['type']=='word']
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
# ---------------------------------------------------------------- S1 roubo 0–9.4
def s1(t):
    im=bg('cenarios/corredor_camera_0600'.split('/')[1]); im=Image.open(E+'cenarios/corredor_camera_0600.png').convert('RGBA')
    g0=5.4   # sombra entra
    x=lerp(300,104,ease((t-5.4)/1.8)) if t<7.5 else lerp(104,330,ease((t-7.7)/.5)) if t>7.7 else 104
    
    # caixa original some quando a sombra a pega; a sombra a carrega
    if t<8.55:
        box=img('props/caixa_pilhas.png').resize((60,31),NE); 
        # esconder a caixa já desenhada no cenário pintando prateleira vazia por cima quando pega
    if t>=7.4: ImageDraw.Draw(im).rectangle([38,190,104,229],fill=(14,20,26,255)); 
    if t>=5.4:
        s=shadow_sil(.45); fy=340; im.alpha_composite(s,(int(x-s.width/2),fy-s.height))
        if t>=7.4: bx=int(x-62); by=int(205+4*math.sin(t*9)); im.alpha_composite(img('props/caixa_pilhas.png').resize((60,31),NE),(bx,by))
    if t<6.0 or t>9.2: pass
    im=camfx(im,t,1.4 if 5.4<t<8.2 else .7)
    d=ImageDraw.Draw(im); d.rectangle([166,44,248,56],fill=(14,20,26,255)); pxtext(im,'06:00',224,36,1,(235,235,235),(0,0,0)); 
    if int(t*2)%2==0: pxtext(im,'● REC',230,50,1,(230,40,40),(0,0,0))
    return im
# ---------------------------------------------------------------- S2 investigação 9.5–13.8
SUSP=[('toy_bonnie','TOY BONNIE'),('withered_bonnie','WITHERED'),('toy_freddy','TOY FREDDY'),('mangle','MANGLE')]
def card(im,x,y,p,name,k,glow=0):
    d=ImageDraw.Draw(im); d.rectangle([x,y,x+56,y+92],fill=(10,8,20,235),outline=(240,220,120,255) if glow else (110,100,130,255),width=2 if glow else 1)
    s=sc('personagens/'+p+'.png',k); im.alpha_composite(s,(int(x+28-s.width/2),int(y+4+(80-s.height)/2)))
    pxtext(im,name.split()[-1],x+28,y+86,1,(240,240,240),(0,0,0))
def s2(t):
    im=Image.open(E+'cenarios/sala_seguranca_monitores.png').convert('RGBA')
    if t<10.5:
        lt=t-8.2; put(im,'personagens/balloon_boy.png',135+ (3 if int(t*4)%2 else -3)*0,430,.5,rot=2*math.sin(t*3),sy=1+.012*math.sin(t*5))
        d=ImageDraw.Draw(im); d.rectangle([150,330,196,382],fill=(130,92,52),outline=(60,40,20)); d.rectangle([154,336,192,378],fill=(240,236,220)); [d.line([(158,342+i*7),(188,342+i*7)],fill=(120,120,120)) for i in range(5)]   # prancheta
    else:
        lt=0
        for i,(p,nm) in enumerate(SUSP):
            ap=cl((t-(10.6+i*.3))/.2)
            if ap>0: card(im,14+i*64,150-int(8*(1-ap)),p,nm,.35 if p!='mangle' else .35,glow=0)
        put(im,'personagens/balloon_boy.png',135,470,.42,rot=1.5*math.sin(t*3))
        pxtext(im,'SUSPEITOS',135,120,2,(255,214,64),(0,0,0))
    return camfx(im,t,.3)
# ---------------------------------------------------------------- S3 cozinha 13.9–26.9
def table(im):
    d=ImageDraw.Draw(im); d.rectangle([40,335,230,347],fill=(150,100,55),outline=(70,45,22)); d.rectangle([44,347,226,405],fill=(110,74,40),outline=(70,45,22))
def s3(t):
    im=Image.open(E+'cenarios/cozinha_reutilizado.png').convert('RGBA'); lt=float(np.interp(t-12.3,[0,1,2,3,3.8,5.4],[0,4.6,7.1,8.7,10.6,13])); chx,bnx=70,200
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
    im=Image.open(E+'cenarios/sala_seguranca_monitores.png').convert('RGBA'); lt=t-23.3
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
# ---------------------------------------------------------------- S7 chamada + contagem 42.5–52.9
def pill(im,y,txt,col,age):
    if age<0: return
    k=ease(age/.18); w=int(86*k); d=ImageDraw.Draw(im); d.rounded_rectangle([14,y,14+w,y+14],4,fill=col,outline=(255,255,255)); 
    if k>.9: pxtext(im,txt,57,y+7,1,(255,255,255),(0,0,0))
def s7(t):
    im=Image.open(E+'cenarios/sala_seguranca_monitores.png').convert('RGBA'); lt=t-42.5
    d=ImageDraw.Draw(im); d.rectangle([4,70,266,214],fill=(60,40,26,255),outline=(150,110,60),width=2)
    for i,(p,nm) in enumerate(SUSP): card(im,14+i*64,80,p,nm,.34,glow=(t>=30.0+i*.2 and t<32.1)*1 and int(t*4)%4==i)
    pxtext(im,'QUEM ROUBOU AS PILHAS?',135,60,1,(255,214,64),(0,0,0))
    put(im,'personagens/balloon_boy.png',135,478,.5,rot=1.5*math.sin(t*3),sy=1+.01*math.sin(t*4))
    pill(im,250,'LIKE',(200,30,70),t-tw('curta'));pill(im,270,'INSCREVA-SE',(200,50,50),t-tw('inscreva-se'));pill(im,290,'COMENTE',(40,110,200),t-tw('comentários'))
    for n,(txt,t0) in enumerate((('3',35.6),('2',36.6),('1',37.5))):
        a=t-t0
        if 0<=a<.9:
            k=int(10*(1+.4*max(0,1-a/.12))); pxtext(im,txt,205,262,k,(255,214,64),(0,0,0),(120,20,20)); r=int(24+a*110); ImageDraw.Draw(im).ellipse([205-r,262-r,205+r,262+r],outline=(255,214,64,int(255*(1-a/.9))),width=2)
    return vig_(im)
SCN=[(0,8.2,s1),(8.2,12.3,s2),(12.3,17.8,s3),(17.8,23.3,s4),(23.3,26.4,s5),(26.4,29.2,s6),(29.2,99,s7)]
# ---------------------------------------------------------------- legendas
FONT=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',70); FW=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf',30)
KW={'06h':(255,214,64),'pilhas':(255,214,64),'bonnie':(190,150,255),'freddy':(255,160,90),'mangle':(255,110,150),'chica':(255,214,64),'toy':(255,255,255),'withered':(190,150,255),'balloon':(90,200,255)}
CH=[];cur=[]
for w in WORDS:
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
def frame(n):
    t=n/FPS
    for a,b,f in SCN:
        if a<=t<b: im=f(t); break
    cut=[a for a,b,f in SCN]
    for c in cut[1:]: im=flash(im,t,c)
    if t<.3: im=Image.blend(Image.new('RGBA',im.size,(0,0,0,255)),im,ease(t/.3))
    big=im.convert('RGB').resize((1080,1920),NE); big=subs(big,t); d=ImageDraw.Draw(big,'RGBA'); d.text((540,1830),'heitorzinxp',font=FW,fill=(255,255,255,90),anchor='mm'); return big
if len(sys.argv)>1 and sys.argv[1]=='frames':
    for t in sys.argv[2:]: frame(int(float(t)*FPS)).resize((360,640)).save(f'/tmp/claude-0/s/519464560504/scratchpad/p2/fr_{t}.png')
    sys.exit()
os.makedirs(H+'/out',exist_ok=True); N=int(TEND*FPS)
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),'-i','-','-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p',H+'/out/v.mp4'],stdin=subprocess.PIPE)
for n in range(N): p.stdin.write(frame(n).tobytes())
p.stdin.close(); p.wait()
A='/tmp/claude-0/s/519464560504/scratchpad/cup/cupcake/audio/eleven/'
sfx=[(0,'sfx_glitch_cam',.3),(5.4,'sfx_passos',.35),(8.2,'sfx_sting',.35),(12.3,'sfx_pop',.3),(14.3,'sfx_boom',.25),(17.8,'sfx_arcade',.3),(32.2,'sfx_pop',.4),(32.7,'sfx_pop',.4),(34.7,'sfx_pop',.4),(35.6,'sfx_contagem',.5)]
cmd=['ffmpeg','-loglevel','error','-y','-i',H+'/new1.mp3','-stream_loop','-1','-i',A+'musica_misterio.mp3']+sum([['-i',A+s+'.mp3'] for _,s,_ in sfx],[])
fl='[0]volume=1.0[v];[1]volume=.11,afade=t=in:d=1[m]'+''.join(f';[{i+2}]adelay={int(t*1000)}|{int(t*1000)},volume={g}[s{i}]' for i,(t,_,g) in enumerate(sfx))+';[v][m]'+''.join(f'[s{i}]' for i in range(len(sfx)))+f'amix=inputs={2+len(sfx)}:normalize=0,atrim=0:{TEND},loudnorm=I=-14:TP=-1.5[a]'
subprocess.run(cmd+['-filter_complex',fl,'-map','[a]',H+'/out/a.m4a'],check=True)
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',H+'/out/v.mp4','-i',H+'/out/a.m4a','-c:v','copy','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',H+'/out/etapa2_v2.mp4'],check=True); print('ok')
