from r1c import *
def clipboard(t):
    """close na prancheta 36.6–38.0: Freddy risca CHICA ao lado do 10"""
    im=Image.new('RGBA',(W,H),(30,22,18,255)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([20,70,250,420],10,fill=(110,70,36),outline=(50,30,14),width=3); d.rectangle([40,100,230,400],fill=(244,240,226),outline=(150,140,120)); d.rounded_rectangle([100,80,170,110],6,fill=(180,180,190),outline=(80,80,90))
    pxtext(im,"NOTAS",135,128,3,(40,60,150))
    rows=[("FREDDY","3"),("BONNIE","2"),("FOXY","1"),("CHICA","10")]
    for i,(n,v) in enumerate(rows):
        y=170+i*54; pxtext(im,n,95,y,2,(40,60,150)); pxtext(im,v,200,y,3,(40,60,150)); d.line([50,y+22,220,y+22],fill=(190,190,200))
    u=cl((t-36.8)/.9)
    if u>0: d.line([50,170+3*54-3,50+170*u,170+3*54+2],fill=(220,30,30),width=5)
    # caneta
    px=50+170*u; py=170+3*54; d.polygon([(px,py),(px+34,py-62),(px+42,py-58),(px+8,py+6)],fill=(210,40,40),outline=(110,10,10))
    return im
def hat_black(t):
    """39.5–41.0: tela preta (forro do chapéu)"""
    im=Image.new('RGBA',(W,H),(4,3,6,255)); d=ImageDraw.Draw(im)
    for y in range(0,H,12):
        for x in range((y//12%2)*8,W,16): d.point((x,y),fill=(22,18,30))
    d.rectangle([40,170,230,300],fill=(230,225,205),outline=(80,70,60),width=2)
    pxtext(im,"CHAPEU",135,210,4,(200,30,30)); pxtext(im,"DO JERENTE",135,252,4,(200,30,30))
    if t>=40.2:
        for i in range(8): 
            y=330+(i%4)*6; d.line([60+i*14,y,66+i*14,y+3],fill=(180,30,30),width=1)
    return im
def hatprop(im,x,y,k=1.0,rot=0):
    d=ImageDraw.Draw(im); d.rectangle([x-8*k,y-18*k,x+8*k,y],fill=(40,36,48),outline=(88,82,100)); d.ellipse([x-14*k,y-4*k,x+14*k,y+4*k],fill=(40,36,48),outline=(88,82,100)); d.rectangle([x-8*k,y-6*k,x+8*k,y-3*k],fill=(70,40,40))
def golden_face(t):
    """41–43.5: rosto do Golden Freddy ocupando a tela; Freddy escondendo a caneta atrás"""
    im=Image.new('RGBA',(W,H),(6,5,8,255)); d=ImageDraw.Draw(im)
    u=cl((t-41.0)/.6); 
    draw(im,'freddy',210,420,.5,tilt=-3,arm=0)                       # Freddy ao fundo
    sp=gold(arm=0,jaw=(3 if t>=42.6 else 0)); sp=sc(sp,2.6); im.alpha_composite(sp,(135-sp.width//2-10,int(260-sp.height*.5)))
    if t<42.5: hatprop(im,135,150+int(8*math.sin(t*10)),2.0)       # chapéu volta à cabeça
    return im
def tiptoe(t):
    """38.0–39.5 Freddy percebe a câmera, anda na ponta dos pés até o focinho encher a tela"""
    im=cam1_base().copy(); board(im,0); 
    u=cl((t-38.5)/1.0); s=lerp(.72,3.6,u*u); fy=lerp(412,700,u*u); x=lerp(190,135,u)
    if t<38.4: draw(im,'freddy',190,412,.72,tilt=-3,crouch=int(2*math.sin(t*20)),arm=0)
    else: draw(im,'freddy',x,fy,s,tilt=0,jaw=0)
    # luzinha vermelha da câmera
    if 38.0<=t<38.6 and int(t*10)%2==0: d=ImageDraw.Draw(im); d.ellipse([123,30,147,54],fill=(240,40,40))
    return im
@functools.lru_cache(maxsize=4)
def foxrun(step):
    """Foxy correndo com o copo NA MÃO do braço livre (copo e mão crescem junto com ele — guia 12)"""
    sp=spr('foxy',run=True,lean=14,step=step,crouch=5,handsf=(104,112)).copy(); d=ImageDraw.Draw(sp); hx,hy=104+14,112+5
    d.polygon([(hx-5,hy-15),(hx+5,hy-15),(hx+3,hy+1),(hx-3,hy+1)],fill=(220,60,50),outline=(110,20,20)); d.line([hx-5,hy-15,hx+5,hy-15],fill=(255,255,255))
    for k in range(3): d.ellipse([hx-5+k*3,hy-4,hx-2+k*3,hy+3],fill=(160,168,180),outline=(70,74,82))                               # dedos metálicos por cima do copo
    return sp
def cam4s(t):
    im=cam4_base().copy(); sd=ImageDraw.Draw(im); sd.line([(134,221),(136,219)],fill=(150,255,200),width=1)      # acento em SAÍDA
    u=cl((t-22.5)/.9); s=lerp(.15,1.1,u*u*u); fy=lerp(300,470,u*u*u); x=135
    for i in range(1,5):
        uu=cl(u-i*.05); ss=lerp(.15,1.1,uu**3); ffy=lerp(300,470,uu**3)
        sp=sc(foxrun(1 if int(t*14)%2 else -1),max(.05,ss)); sp=sp.copy(); sp.putalpha(sp.getchannel('A').point(lambda v:v*(60-i*10)//100)); im.alpha_composite(sp,(int(x-sp.width/2),int(ffy-sp.height*188/200)))
    sp=sc(foxrun(1 if int(t*14)%2 else -1),max(.05,s)); im.alpha_composite(sp,(int(x-sp.width/2),int(fy-sp.height*188/200)))
    return im
def counter(t,cluster=False):
    im=cam2_base().copy(); d=ImageDraw.Draw(im)
    lit=t>=44.0
    # letreiro
    d.rounded_rectangle([40,24,230,84],8,fill=(24,10,10),outline=(80,40,40),width=3)
    col=(255,220,60) if lit and int(t*6)%2==0 else (255,90,60) if lit else (70,40,40)
    pxtext(im,"RODIZIO",135,44,4,col); pxtext(im,"GRATIS",135,68,4,col)
    # torre de pratos
    for i in range(7): d.ellipse([196,225-i*9,236,236-i*9],fill=(236,236,244),outline=(130,130,150))
    # botão
    d.ellipse([112,262,128,276],fill=(220,40,40) if t<43.9 else (120,20,20),outline=(40,10,10))
    return im
def door(t):
    im=cam3_base().copy(); d=ImageDraw.Draw(im)
    u=cl((t-45.0)/.6)
    # multidão atrás da porta
    for i in range(12):
        bx=60+i*14; by=340; 
        d.ellipse([bx-8,by-80+(i%3)*6,bx+8,by-64+(i%3)*6],fill=(60+i*10%90,30,50)); d.rectangle([bx-8,by-64+(i%3)*6,bx+8,by],fill=(40+i*7%80,30,60+i*5%90))
    if t>=45.0:
        k=ease(u)
        for x0 in (52,138):
            pan=Image.new('RGBA',(80,248),(40,70,110,int(255*(1-k)))); im.alpha_composite(pan,(x0,132+int(120*k)))
        for i in range(8):
            fx=60+i*22+int(math.sin(i*5)*6); fyy=140+int(k*230*(1+(i%3)*.15)); d.polygon([(fx,fyy),(fx+7,fyy+3),(fx+2,fyy+10)],fill=(150,190,230))
    if t>=45.4:
        drawkid(im,135,382,1.5,mouth=3,arms=1,eyes=1,step=2 if int(t*10)%2 else -2)
    return im
