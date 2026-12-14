import random,math,sys
sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/cup/cupcake/prod/lib')
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
from pxfont import pxtext
W,H=270,480; O='e1/cenarios/'; P='/tmp/claude-0/s/519464560504/scratchpad/pack/cupcake_design/imagens/cenarios/'
R=random.Random(11)
def grad(d,box,c1,c2):
    x0,y0,x1,y1=box
    for i in range(y1-y0): k=i/max(1,y1-y0-1); d.line([(x0,y0+i),(x1,y0+i)],fill=tuple(int(c1[j]+(c2[j]-c1[j])*k) for j in range(3)))
def noise(im,a=6,seed=1):
    r=np.random.RandomState(seed); arr=np.array(im.convert('RGB')).astype(float); arr+=r.randint(-a,a+1,arr.shape[:2])[...,None]; return Image.fromarray(arr.clip(0,255).astype('uint8')).convert('RGBA')
def light(im,cx,cy,rx,ry,col,al,blur=18):
    L=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(L).ellipse([cx-rx,cy-ry,cx+rx,cy+ry],fill=col+(al,)); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(blur)))
def vig(im,s=.6):
    a=np.array(im.convert('RGB')).astype(float); yy,xx=np.mgrid[0:H,0:W]; v=((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2; a*=(1-np.clip(v-.25,0,1)*s)[...,None]; return Image.fromarray(a.clip(0,255).astype('uint8')).convert('RGBA')
def bricks(d,y0,y1,c1,c2,mortar):
    d.rectangle([0,y0,W,y1],fill=mortar)
    for y in range(y0,y1,9):
        off=0 if ((y-y0)//9)%2==0 else 9
        for x in range(-off,W,18):
            c=c1 if R.random()<.65 else c2; d.rectangle([x+1,y+1,x+16,y+7],fill=c); d.line([(x+1,y+1),(x+16,y+1)],fill=tuple(min(255,v+10) for v in c))
# ---------- corredor
def corredor():
    im=Image.new('RGBA',(W,H),(10,14,18,255)); d=ImageDraw.Draw(im)
    bricks(d,0,300,(26,38,46),(22,32,40),(12,18,22))
    for x in (0,252): d.rectangle([x,0,x+17,300],fill=(20,28,34))                 # pilastras
    d.rectangle([0,0,W,16],fill=(16,22,28)); [d.rectangle([x,16,x+4,24],fill=(34,44,52)) for x in range(10,W,40)]    # canos / teto
    for lx in (60,200): d.rectangle([lx-18,26,lx+18,32],fill=(70,76,82)); light(im,lx,40,40,26,(190,210,230),50,10)   # luminárias
    d=ImageDraw.Draw(im)
    # piso em perspectiva
    d.rectangle([0,300,W,H],fill=(18,24,28))
    for i in range(13): y=300+i*i*1.3+i*4; d.line([(0,int(y)),(W,int(y))],fill=(26,34,38))
    for i in range(-8,9): d.line([(135+i*8,300),(135+i*34,H)],fill=(24,32,36))
    d.rectangle([0,296,W,302],fill=(34,42,46))                                      # rodapé
    # prateleira de metal
    d.rectangle([14,230,128,236],fill=(96,104,112)); d.line([(14,230),(128,230)],fill=(150,158,166)); d.rectangle([14,300,128,306],fill=(80,88,96))
    for x in (14,124): d.rectangle([x,236,x+4,306],fill=(70,78,86)); 
    for i in range(1,5): d.line([(14,236+i*14),(128,236+i*14)],fill=(52,58,64))
    d.rectangle([16,262,126,266],fill=(88,96,104)); 
    for x,w,c in ((22,14,(120,70,50)),(40,10,(70,90,120)),(94,22,(110,100,60)),(54,12,(90,60,90))): d.rectangle([x,248,x+w,262],fill=c,outline=(30,30,36)); d.rectangle([x+3,282,x+w+8,296],fill=tuple(int(v*.8) for v in c),outline=(30,30,36))
    # ventilação (alta, com profundidade)
    d.rectangle([146,116,242,182],fill=(30,34,40),outline=(88,94,102),width=3); d.rectangle([152,122,236,176],fill=(4,6,8))
    for x in range(156,236,9): d.rectangle([x,124,x+4,174],fill=(46,52,58)); d.line([(x,124),(x,174)],fill=(78,86,94))
    for p in ((149,119),(239,119),(149,179),(239,179)): d.ellipse([p[0]-2,p[1]-2,p[0]+2,p[1]+2],fill=(130,136,144))
    # placa e cartaz
    d.rectangle([186,60,242,84],fill=(18,56,34),outline=(80,150,100)); pxtext(im,'SAIDA',214,72,1,(220,255,230)); d.rectangle([40,86,84,138],fill=(90,70,40),outline=(40,30,18)); d.rectangle([44,90,80,134],fill=(130,50,60)); pxtext(im,'FREDDY',62,112,1,(255,230,160))
    d.ellipse([50,100,74,112],outline=(255,255,255)); 
    im=noise(im,4); light(im,70,250,70,40,(220,230,250),24,16); light(im,200,150,60,40,(120,160,200),18,16)
    d=ImageDraw.Draw(im)
    for y in range(0,H,4): d.line([(0,y),(W,y)],fill=(0,0,0,38))
    im=vig(im,.55); d=ImageDraw.Draw(im)
    pxtext(im,'CAM 05  CORREDOR',70,36,1,(235,235,235),(0,0,0)); pxtext(im,'06:00',224,36,1,(235,235,235),(0,0,0)); pxtext(im,'● REC',230,50,1,(230,40,40),(0,0,0)); im.save(O+'corredor_camera_0600.png')
# ---------- sala de segurança (monitores)
CAMS=[('COZINHA',(60,70,60)),('JOGOS',(50,50,86)),('PALCO',(86,56,60)),('CORREDOR',(52,70,78)),('FESTAS',(74,50,76)),('VENTIL.',(40,44,52))]
def cam_screen(i,w=74,h=74):
    s=Image.new('RGBA',(w,h),CAMS[i][1]+(255,)); d=ImageDraw.Draw(s); grad(d,(0,0,w-1,h-1),tuple(int(v*1.2) for v in CAMS[i][1]),tuple(int(v*.6) for v in CAMS[i][1]))
    if i==0: d.rectangle([0,44,w,52],fill=(120,120,126)); d.rectangle([0,52,w,h],fill=(70,70,78)); d.rectangle([14,28,26,44],fill=(190,190,196)); d.ellipse([40,34,54,44],fill=(230,230,230))
    if i==1: d.rectangle([20,12,50,56],fill=(60,40,120),outline=(140,100,220)); d.rectangle([24,16,46,34],fill=(8,10,30)); [d.rectangle([26+i_*7,40,29+i_*7,43],fill=c) for i_,c in enumerate(((235,40,60),(250,210,50),(70,150,250)))]
    if i==2: d.rectangle([4,4,70,10],fill=(150,30,50)); d.rectangle([0,50,w,h],fill=(60,36,30)); [d.rectangle([14+k*20,30,20+k*20,50],fill=c) for k,c in enumerate(((150,100,50),(120,150,220),(240,210,60)))]
    if i==3: d.polygon([(0,74),(28,40),(46,40),(74,74)],fill=(60,70,76)); d.rectangle([28,14,46,40],fill=(10,14,18)); d.rectangle([54,34,66,50],fill=(86,94,100))
    if i==4:
        d.rectangle([0,50,w,h],fill=(60,40,56)); d.rectangle([12,46,62,52],fill=(110,74,52)); d.rectangle([14,52,18,70],fill=(80,54,38)); d.rectangle([56,52,60,70],fill=(80,54,38))
        cols=[(220,40,60),(60,120,230),(240,210,50),(60,190,90),(220,40,60),(240,210,50)]
        for k,c in enumerate(cols):
            bx=6+k*11; by=6+(k%2)*6; d.line([(bx+4,by+10),(bx+4,by+30)],fill=(238,238,230)); d.ellipse([bx-1,by,bx+9,by+11],fill=c,outline=tuple(int(v*.55) for v in c)); d.point((bx+1,by+2),fill=(255,255,255)); d.point((bx+2,by+2),fill=(255,255,255))
        d.ellipse([54,62,66,72],fill=(60,120,230),outline=(30,60,120)); d.point((56,64),fill=(255,255,255))                      # balão caído SEM barbante (discreto)
        d.polygon([(59,72),(61,72),(60,74)],fill=(60,120,230))
    if i==5: d.rectangle([8,10,66,64],fill=(20,24,28),outline=(80,86,94)); [d.rectangle([12+k*9,12,15+k*9,62],fill=(46,52,58)) for k in range(6)]
    return s
def seguranca():
    im=Image.new('RGBA',(W,H),(14,12,24,255)); d=ImageDraw.Draw(im); bricks(d,0,340,(30,28,46),(24,22,38),(14,12,22))
    d.rectangle([0,0,W,12],fill=(20,18,32)); d.rectangle([0,12,W,16],fill=(46,40,66))
    d.rectangle([0,340,W,H],fill=(26,20,30)); [d.line([(0,y),(W,y)],fill=(32,26,36)) for y in range(340,H,10)]
    # painel de monitores com moldura
    d.rectangle([4,40,266,252],fill=(34,30,44),outline=(80,76,100),width=2)
    mon=[(12,60),(98,60),(184,60),(12,150),(98,150),(184,150)]
    for i,(x,y) in enumerate(mon):
        d.rectangle([x-5,y-5,x+79,y+79],fill=(12,12,16),outline=(90,92,104),width=2)
        s=cam_screen(i); im.alpha_composite(s,(x,y)); d=ImageDraw.Draw(im)
        for yy in range(y,y+74,3): d.line([(x,yy),(x+74,yy)],fill=(0,0,0,50))
        d.rectangle([x,y,x+74,y+10],fill=(0,0,0,150)); pxtext(im,'CAM %d  %s'%(i+1,CAMS[i][0]),x+37,y+5,1,(235,235,235))
        d.ellipse([x+4,y+78-2,x+8,y+82],fill=(60,220,90)) 
        light(im,x+37,y+37,55,55,(120,170,210),14,10); d=ImageDraw.Draw(im)
    # mesa, teclado, ventilador, cadeira
    d.rectangle([0,340,W,356],fill=(110,76,50)); d.line([(0,340),(W,340)],fill=(160,116,80)); d.rectangle([0,356,W,380],fill=(70,48,34))
    d.rectangle([20,330,92,340],fill=(40,40,48),outline=(90,90,100)); [d.point((24+k*4,334),fill=(130,130,140)) for k in range(16)]
    d.rectangle([210,318,246,340],fill=(34,36,42)); d.ellipse([214,300,244,322],outline=(130,134,142),width=2); [d.line([(229,311),(229+int(12*math.cos(a)),311+int(9*math.sin(a)))],fill=(150,154,162)) for a in (0,1.2,2.4,3.6,4.8)]
    d.ellipse([140,326,166,340],fill=(220,200,90)); d.rectangle([150,316,156,326],fill=(70,70,76))
    light(im,153,330,70,40,(255,220,120),34,14)
    im=noise(im,3); im=vig(im,.55); im.save(O+'sala_seguranca_monitores.png')
# ---------- ventilação (duto)
def vent():
    im=Image.new('RGBA',(W,H),(8,10,14,255)); d=ImageDraw.Draw(im)
    for i in range(18):
        k=i/18; x0=int(6+k*104); y0=int(30+k*136); x1=W-x0; y1=H-y0-30; c=int(58-k*44)
        d.rectangle([x0,y0,x1,y1],outline=(c,c+4,c+12),width=3)
        if i%2==0: d.line([(x0,y0),(x1,y0)],fill=(c+16,c+20,c+28))
    # painéis laterais com rebites
    for side in (0,1):
        for i in range(9):
            y=50+i*18; x=int(14+i*8) if not side else W-int(14+i*8); d.ellipse([x-2,y-2,x+2,y+2],fill=(110,116,126))
    # piso metálico com grade
    d.polygon([(0,H),(104,H-220),(166,H-220),(W,H)],fill=(46,50,60)); 
    for x in range(-20,W+40,26): d.line([(x,H),(112+(x-135)//5,H-220)],fill=(28,32,40),width=1)
    for i in range(1,9): y=H-i*i*3.2; d.line([(int(135-(135-18)*(y-(H-220))/220),int(y)),(int(135+(135-18)*(y-(H-220))/220),int(y))],fill=(32,36,44))
    # frestas de luz vindas do fundo e poeira
    light(im,135,H-224,60,40,(150,190,230),70,12)
    for x in range(30,240,10): d.line([(x,40),(x+6,60)],fill=(30,36,44))
    for _ in range(40): d.point((R.randint(20,250),R.randint(40,430)),fill=(140,150,170))
    d.rectangle([0,0,W,26],fill=(14,16,20)); d.rectangle([0,H-26,W,H],fill=(12,14,18))
    # LED de status e grade lateral
    d.rectangle([8,200,24,216],fill=(20,22,26),outline=(80,86,94)); d.ellipse([12,204,18,210],fill=(60,220,90)); 
    im=noise(im,4); im=vig(im,.7); im.save(O+'ventilacao.png')
# ---------- sala de festas
def festas():
    im=Image.new('RGBA',(W,H),(30,18,44,255)); d=ImageDraw.Draw(im)
    for y in range(0,300,6): c=(40+y//12,22+y//40,56+y//14); d.rectangle([0,y,W,y+5],fill=c)
    for x in range(0,W,30): d.line([(x,0),(x,300)],fill=(54,32,70))
    # faixa FELIZ ANIVERSARIO / bandeirinhas
    d.line([(0,40),(W,40)],fill=(220,220,210)); cols=[(210,50,70),(60,120,220),(235,200,50),(70,190,100)]
    for i,x in enumerate(range(6,W-12,18)): d.polygon([(x,40),(x+14,40),(x+7,60)],fill=cols[i%4])
    # parede inferior e piso quadriculado
    d.rectangle([0,300,W,H],fill=(60,40,52))
    for r in range(8):
        y0=300+r*r*3+r*8; y1=300+(r+1)**2*3+(r+1)*8
        for c in range(-6,12):
            x0=135+(c)*(24+r*4); x1=135+(c+1)*(24+r*4)
            col=(76,50,66) if (r+c)%2 else (54,34,48); d.polygon([(135+(x0-135)*.9,y0),(135+(x1-135)*.9,y0),(x1,y1),(x0,y1)],fill=col)
    # balões (mesmas posições)
    cols=[(220,40,60),(60,120,230),(240,210,50),(60,190,90)]; pos=[(30,110),(80,140),(130,100),(180,135),(230,105),(55,200),(115,215),(175,200),(225,215)]
    for i,(x,y) in enumerate(pos):
        c=cols[i%4]; d.line([(x,y+24),(x+(i%3-1)*6,44)],fill=(238,238,230),width=1); 
        d.polygon([(x-3,y+22),(x+3,y+22),(x,y+28)],fill=tuple(int(v*.8) for v in c))
        d.ellipse([x-13,y-14,x+13,y+23],fill=c,outline=tuple(int(v*.5) for v in c)); d.ellipse([x-8,y-9,x-3,y-1],fill=tuple(min(255,v+90) for v in c)); d.point((x+6,y+14),fill=tuple(int(v*.6) for v in c))
    # mesa de festa
    d.rectangle([34,322,236,340],fill=(120,80,52),outline=(60,38,24)); d.rectangle([34,340,236,346],fill=(86,56,38)); [d.rectangle([x,346,x+10,430],fill=(70,48,32)) for x in (46,214)]
    d.rectangle([34,322,236,326],fill=(232,60,100))   # toalha
    for x,c in ((80,(200,50,70)),(130,(60,120,220)),(176,(235,200,50))):
        d.polygon([(x,322),(x+12,322),(x+6,306)],fill=c); d.ellipse([x+2,310,x+10,314],fill=(255,255,255))
    d.rectangle([186,300,210,322],fill=(240,230,200),outline=(120,100,70)); d.rectangle([190,296,206,302],fill=(230,80,120))   # bolo/presente
    # balão caído, SEM barbante, no chão
    d.ellipse([86,372,114,398],fill=(60,120,230),outline=(30,60,120)); d.ellipse([91,376,98,384],fill=(150,190,255)); d.polygon([(98,396),(103,396),(100,402)],fill=(50,100,200)); d.ellipse([92,396,108,400],fill=(20,14,30))
    im=noise(im,4); light(im,135,160,120,90,(255,220,180),20,24); im=vig(im,.5); im.save(O+'sala_festas_baloes.png')
corredor(); seguranca(); vent(); festas()
