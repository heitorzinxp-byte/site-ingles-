from s2 import *
from r1d import hatprop
# ------------------------------------------------ 34.5–36.6 solo: Freddy pega chapéu->caneta, prancheta (erros 32,33,35)
def solo(t):
    im=sal().copy(); board2(im,5)
    x0,x1=190,150; fy=FY; fx=190
    chair_high(im,135,FY); chair_front(im,135,FY)
    clip_x,clip_y=135,FY-48
    st=dict(arm=0,hat=True)
    if t<35.0: pass
    elif t<35.5: st=dict(arm=1,hat=False)                      # tira o chapéu
    elif t<35.9: st=dict(arm=1,hat=False); fx=lerp(190,160,(t-35.5)/.4)
    else: st=dict(arm=2,hat=True); fx=lerp(160,175,cl((t-35.9)/.5))
    ox,oy,sp=pos('freddy',fx,fy,S0,arm=st['arm'],hat=st['hat'])
    if t<35.9:
        draw_clip=True; clip_x,clip_y=135,FY-48
        clip_prop(im,clip_x,clip_y,1.0)                          # prancheta pousada na cadeira, igual à do close
    draw(im,'freddy',fx,fy,S0,arm=st['arm'],hat=st['hat'],tilt=-3 if t<35.5 else 0)
    if 35.0<=t<35.5:                                             # chapéu sobe na mão; caneta aparece
        u=ease((t-35.0)/.5); hx,hy=Hp('freddy',ox,oy,S0,(17,68)); hatprop(im,lerp(fx,hx,u),lerp(oy+16*S0,hy-8,u),1.0); pen(im,fx,oy+22*S0,-20,1.0)
    if 35.5<=t<35.9: hx,hy=Hp('freddy',ox,oy,S0,(17,68)); hatprop(im,hx,hy-8,1.0)
    if t>=35.9:                                                  # prancheta na mão + caneta
        u=ease((t-35.9)/.4); hx,hy=Hp('freddy',ox,oy,S0,(70,95)); clip_prop(im,lerp(135,hx,u),lerp(FY-48,hy-8,u),1.0)
        rx,ry=Hp('freddy',ox,oy,S0,(127,92)); pen(im,rx,ry,-50,1.0)
    return im
def clipboard(t):
    im=Image.new('RGBA',(W,H),(30,22,18,255)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([20,70,250,420],10,fill=(110,70,36),outline=(50,30,14),width=3); d.rectangle([40,100,230,400],fill=(244,240,226),outline=(150,140,120)); d.rounded_rectangle([100,80,170,110],6,fill=(180,180,190),outline=(80,80,90))
    pxtext(im,"NOTAS",135,128,3,(40,60,150))
    rows=[("FREDDY","3"),("BONNIE","2"),("FOXY","1"),("CHICA","10")]
    for i,(n,v) in enumerate(rows):
        y=170+i*54; pxtext(im,n,50+len(n)*7,y,2,(40,60,150)); pxtext(im,v,205,y,3,(40,60,150)); d.line([50,y+22,220,y+22],fill=(190,190,200))
    u=cl((t-36.8)/.7); wchica=5*14
    ypos=170+3*54
    if u>0: d.line([50,ypos,50+(len("CHICA")*14+6)*u,ypos+1],fill=(220,30,30),width=4)       # risca só o nome CHICA (erro 34)
    px=50+(len("CHICA")*14+6)*u; py=ypos
    pen(im,px+22,py-24,-60,1.6)
    d.ellipse([px+30,py-72,px+52,py-50],fill=(150,100,60),outline=(90,56,30))                    # mão do Freddy segurando a caneta
    return im
# ------------------------------------------------ 38–41: Freddy vê a câmera, shhh, tira o chapéu (erros 35,36)
def tiptoe(t):
    im=sal().copy(); board2(im,5); chair_high(im,135,FY); chair_front(im,135,FY)
    u=cl((t-38.5)/1.0); s=lerp(.72,3.6,u*u); fy=lerp(412,700,u*u); x=lerp(175,135,u)
    kw=dict(tilt=-3 if t<38.4 else 0,arm=2 if t<38.5 else 0)
    ox,oy,sp=pos('freddy',x,fy,s,**kw)
    draw(im,'freddy',x,fy,s,**kw)
    if t<38.5:                                                   # prancheta ainda na mão do Freddy
        hx,hy=Hp('freddy',ox,oy,s,(70,95)); clip_prop(im,hx,hy-6,s*1.0)
    elif t<39.5:
        pass
    if 38.0<=t<38.6 and int(t*10)%2==0: d=ImageDraw.Draw(im); d.ellipse([123,30,147,54],fill=(240,40,40))
    return im
def shhh(t):
    """39.3–40.4: rosto gigante, dedo na boca, tira o chapéu e ele cresce até cobrir a lente"""
    im=sal().copy(); board2(im,5); s=3.6; x=135; fy=700
    hat=t<39.95
    draw(im,'freddy',x,fy,s,hat=hat,tilt=0)
    ox,oy,sp=pos('freddy',x,fy,s,hat=hat)
    mx,my=Hp('freddy',ox,oy,s,(70,60))
    d=ImageDraw.Draw(im)
    if t>=39.45:                                                 # dedo em frente à boca
        u=ease((t-39.45)/.25); fx=lerp(mx+60,mx,u); fyy=my+8
        d.rounded_rectangle([fx-10,fyy-52,fx+10,fyy+30],10,fill=(150,100,60),outline=(80,48,24),width=3); d.line([fx-5,fyy-20,fx+5,fyy-20],fill=(90,56,30))
        d.ellipse([fx+8,fyy+14,fx+34,fyy+40],fill=(150,100,60),outline=(80,48,24),width=3)
    if t>=39.95:                                                 # chapéu sobe e cresce
        u=ease((t-39.95)/.5); k=lerp(2.2,14,u); hy=lerp(oy+30*s,H*.4,u); hatprop(im,135,hy,k)
    return im
def hat_black(t):
    im=Image.new('RGBA',(W,H),(4,3,6,255)); d=ImageDraw.Draw(im)
    for y in range(0,H,12):
        for x in range((y//12%2)*8,W,16): d.point((x,y),fill=(22,18,30))
    d.rectangle([22,170,248,300],fill=(230,225,205),outline=(80,70,60),width=2)
    pxtext(im,"CHAPEU",135,208,4,(200,30,30)); acute(im,135-4,184,(200,30,30)) if False else None
    pxtext(im,"DO JERENTE",135,252,3,(200,30,30))
    # acento em CHAPÉU (erro 37): 6 letras, k=4 -> largura 6*(5*4+4)-4
    wch=6*24-4; ex=135-wch//2+4*24+10; acute(im,ex,176,(200,30,30))
    return im
def golden_face(t):
    """41–43.5: Golden (grande, à esquerda) devolve o chapéu ao Freddy, ao fundo à direita, no salão (erros 38,39)"""
    im=sal().copy(); board2(im,5); chair_high(im,225,FY); 
    dark_over=Image.new('RGBA',(W,H),(0,0,0,70)); 
    k=2.0; gx=88; gfy=520
    kwg=dict(arm=3 if t<41.9 else 0,jaw=(3 if t>=42.6 else 0)) if False else dict(arm=1 if t<42.0 else 0)
    # Freddy ao fundo (lado livre, proporcional, pés no chão)
    hatq=t>=42.5
    draw(im,'freddy',225,448,.95,hat=hatq,tilt=-3)
    tx,ty=gdraw(im,gx,gfy,k/1.12,sit=False,**kwg)
    if t<41.5:
        u=ease((t-41.0)/.5); hatprop(im,tx-14,ty-6-u*400,2.2)             # chapéu sobe saindo da lente na mão dele
    elif t<42.5:
        u=ease((t-41.8)/.7) if t>=41.8 else 0
        if t>=41.8: hatprop(im,lerp(220,225,u),lerp(-40,448-188*.95+8,u),lerp(2.0,1.4,u))
    im.alpha_composite(dark_over)
    return im
# ------------------------------------------------ 43.5–52: balcão, porta, multidão (erros 41–47)
def counter(t,lit=False):
    im=cam2_base().copy(); d=ImageDraw.Draw(im)
    lit=lit or t>=44.1
    d.rounded_rectangle([34,14,236,106],8,fill=(24,10,10),outline=(80,40,40),width=3)
    col=(255,220,60) if lit and int(t*6)%2==0 else (255,100,60) if lit else (70,40,40)
    pxtext(im,"RODIZIO",135,42,4,col); pxtext(im,"GRATIS",135,86,4,col)
    if lit:
        from pxfont import _mask
        w1=_mask("RODIZIO",4).shape[1]; w2=_mask("GRATIS",4).shape[1]
        acute(im,int(135-w1/2+(3.5)*w1/7)-2,18,col); acute(im,int(135-w2/2+(2.5)*w2/6)-2,64,col)
    for i in range(7): d.ellipse([228,254-i*9-12,266,254-i*9+0],fill=(236,236,244),outline=(130,130,150))    # pratos apoiados no tampo
    pressed=44.0<=t<44.3
    d.ellipse([123,262,147,276],fill=(120,16,16) if pressed else (235,40,40),outline=(40,10,10),width=2); d.ellipse([127,262,143,270],fill=(255,130,120)) if not pressed else None
    return im
def door(t):
    im=cam3_base().copy(); d=ImageDraw.Draw(im)
    d.ellipse([196,86,236,126],fill=im.getpixel((236,90)))                                   # apaga o círculo escuro sobre a placa (erro 43)
    if t<45.0: return im
    # vão aberto: noite lá fora
    d.rectangle([52,132,218,380],fill=(14,16,26))
    u=cl((t-45.0)/.6)
    # multidão recortada no batente
    crowd=Image.new('RGBA',(166,250),(0,0,0,0)); cd=ImageDraw.Draw(crowd)
    for i in range(16):
        bx=8+i*10; by=240-(i%3)*4; cd.ellipse([bx-7,by-86+(i%3)*5,bx+7,by-70+(i%3)*5],fill=(70+i*9%90,36,56)); cd.rectangle([bx-7,by-70+(i%3)*5,bx+7,by],fill=(46+i*7%80,34,66+i*5%90))
    im.alpha_composite(crowd,(52,132))
    # painéis de vidro caem e somem (sem cópia da porta original)
    k=ease(u)
    if u<1:
        for x0 in (52,138):
            pan=Image.new('RGBA',(80,248),(40,70,110,int(210*(1-k)))); im.alpha_composite(pan,(x0,132+int(160*k)))
    for i in range(8):
        fx=60+i*20+int(math.sin(i*5)*6); fyy=140+int(k*230*(1+(i%3)*.15)); d.polygon([(fx,fyy),(fx+7,fyy+3),(fx+2,fyy+10)],fill=(150,190,230))
    if t>=45.4:
        uu=cl((t-45.4)/.8); drawkid(im,135,lerp(330,398,uu),lerp(1.1,1.7,uu),mouth=3,arms=1,eyes=1,step=2 if int(t*10)%2 else -2,cap=True)
    return im
def final_scene(t):
    """50.5–52.5: os quatro abraçados gritando; a onda vem de frente, crescendo, e congela"""
    im=cam2_base().copy(); tt=min(t,52.0); u=cl((tt-50.5)/1.5)
    hug=[('foxy',92),('freddy',128),('bonnie',166),('chica',204)]
    for k,(w,x0) in enumerate(hug):
        kw=dict(jaw=8) if w!='foxy' else dict(jaw=8)
        if w!='foxy': kw['arm']=1
        draw(im,w,x0+int(math.sin(tt*28+k)*2),330,.66,**kw)
    im.alpha_composite(cam2_base().crop((0,300,W,342)),(0,300)) if False else None
    # onda de crianças vindo de frente, crescendo (erro 46)
    rs=random.Random(7)
    for rowi,(row_y,sc0) in enumerate(((360,.3),(380,.45),(405,.6),(430,.85))):
        for i in range(9):
            vv=(i+rowi)%5; xx=-20+i*36+rs.randint(-8,8)+rowi*9; k2=sc0+u*(1.1-sc0)*.9; yy=row_y+u*(60+rowi*20)
            kidd(im,xx,yy,k2*1.0,v=vv,mouth=3,arms=1,eyes=1,cap=(vv!=2),step=2 if int(tt*12+i)%2 else -2)
    return im
