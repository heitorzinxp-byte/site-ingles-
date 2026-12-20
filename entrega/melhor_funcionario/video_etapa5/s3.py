from s2 import *
from r1d import hatprop
# ------------------------------------------------ 34.5–36.6 solo: Freddy pega chapéu->caneta, prancheta (erros 32,33,35)
FUR=(120,84,52); FURD=(60,40,22)
def capsule(im,pts,w,col=FUR,dk=FURD):
    d=ImageDraw.Draw(im)
    for c,ww in ((dk,w+6),(col,w)):
        d.line(pts,fill=c,width=int(ww),joint='curve')
        for p in pts: d.ellipse([p[0]-ww/2,p[1]-ww/2,p[0]+ww/2,p[1]+ww/2],fill=c)
def solo(t):
    """34.5–36.6: Freddy pega a caneta de dentro do chapéu e a prancheta da cadeira (guia 26)"""
    im=sal().copy(); board2(im,5)
    fx=190; fy=FY; chair_high(im,135,FY); chair_front(im,135,FY)
    arm=0
    if 35.5<=t<35.9: fx=lerp(190,160,(t-35.5)/.4)
    elif t>=35.9: fx=lerp(160,175,cl((t-35.9)/.5))
    ox,oy,sp=pos('freddy',fx,fy,S0,arm=arm)
    if t<35.8: clip_prop(im,135,FY-48,1.0)                       # prancheta pousada na cadeira até ser pega
    draw(im,'freddy',fx,fy,S0,arm=arm,tilt=-3 if t<35.5 else 0)
    if t>=35.1:
        rx,ry=Hp('freddy',ox,oy,S0,(106,127)); pen(im,rx,ry,-50,.5)                          # caneta com tamanho FIXO (metade) desde o primeiro quadro, presa na mao (correcao 12)
    if t>=35.8:
        u=ease((t-35.8)/.3); hx,hy=Hp('freddy',ox,oy,S0,(34,127)); clip_prop(im,lerp(135,hx-4,u),lerp(FY-48,hy+8,u),1.0)   # prancheta ao lado do quadril, presa na mao esquerda: nao cobre rosto nem cracha
    return im
def clipboard(t):
    """36.6–38.0: prancheta inteira; a mão do Freddy entra por baixo com a caneta e risca só CHICA (guia 27)"""
    im=Image.new('RGBA',(W,H),(30,22,18,255)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([20,70,250,420],10,fill=(110,70,36),outline=(50,30,14),width=3); d.rectangle([40,100,230,400],fill=(244,240,226),outline=(150,140,120)); d.rounded_rectangle([100,80,170,110],6,fill=(180,180,190),outline=(80,80,90))
    pxtext(im,"NOTAS",135,128,3,(40,60,150))
    rows=[("FREDDY","3"),("BONNIE","2"),("FOXY","1"),("CHICA","10")]
    for i,(n,v) in enumerate(rows):
        y=170+i*54; pxtext(im,n,50+len(n)*7,y,2,(40,60,150)); pxtext(im,v,205,y,3,(40,60,150)); d.line([50,y+22,220,y+22],fill=(190,190,200))
    ypos=170+3*54; L=(len("CHICA")*14+6)
    u=cl((t-36.95)/.45); px=50+L*u; py=ypos+3
    if u>0: d.line([50,ypos+2,px,ypos+3],fill=(220,30,30),width=4)
    enter=ease(cl((t-36.6)/.3)); leave=ease(cl((t-37.55)/.3)); dy=int(230*(1-enter)+230*leave)
    tipx,tipy=px,py+dy                                           # a ponta da caneta, a mão e o risco compartilham o mesmo ponto
    ex,ey=tipx+34,tipy+84                                        # fim da caneta (lado da mão)
    capsule(im,[(ex,ey),(ex+16,ey+120),(ex+22,ey+260)],34)       # antebraço vindo de baixo
    d.line([tipx,tipy,ex,ey],fill=(110,10,10),width=10); d.line([tipx,tipy,ex,ey],fill=(210,40,40),width=6); d.polygon([(tipx-2,tipy+2),(tipx+4,tipy+2),(tipx+1,tipy-5)],fill=(240,240,240))
    fist(im,ex,ey,FUR,FURD)   # mão fechada segurando a caneta (sem dedo esticado)
    return im
def tiptoe(t):
    """38.0–39.3: Freddy percebe a câmera, esconde caneta e prancheta nas costas e vai até a lente"""
    im=sal().copy(); board2(im,5); chair_high(im,135,FY); chair_front(im,135,FY)
    u=cl((t-38.5)/1.0); s=lerp(.72,3.6,u*u); fy=lerp(412,700,u*u); x=lerp(175,135,u)
    hid=t>=38.4
    kw=dict(tilt=-3 if t<38.4 else 0,arm=0 if hid else 2)
    ox,oy,sp=pos('freddy',x,fy,s,**kw)
    if hid:                                                      # prancheta nas costas: só uma ponta aparece atrás do braço
        clip_prop(im,ox+112*s,oy+118*s,s*1.0)
    draw(im,'freddy',x,fy,s,**kw)
    if not hid:
        hx,hy=Hp('freddy',ox,oy,s,(70,95)); clip_prop(im,hx,hy-6,s*1.0); rx,ry=Hp('freddy',ox,oy,s,(127,92)); pen(im,rx,ry,-50,s*1.0)
    return im
def shhh(t):
    """39.3–40.4: rosto gigante, braço com cotovelo e punho, só o indicador na boca; a mão tira o chapéu"""
    im=sal().copy(); board2(im,5); s=3.6; x=135; fy=700
    hat=t<40.0
    draw(im,'freddy',x,fy,s,hat=hat,tilt=0,arm=0)
    ox,oy,sp=pos('freddy',x,fy,s,hat=hat)
    mx,my=Hp('freddy',ox,oy,s,(70,62)); S=(ox+118*s,oy+96*s)
    d=ImageDraw.Draw(im)
    if t>=39.4:
        u=ease((t-39.4)/.3); E=(lerp(S[0]+30,ox+150*s,u),lerp(S[1]+120,oy+140*s,u)); W=(lerp(mx+120,mx+12,u),lerp(my+160,my+44,u))
        if t>=39.85:                                             # a mão sobe até a aba do chapéu
            v=ease(cl((t-39.85)/.15)); hb=(135+14*4.75*.62,oy+32*s+2); W=(lerp(mx+12,hb[0],v),lerp(my+44,hb[1],v)); E=(lerp(ox+150*s,ox+185*s,v),lerp(oy+140*s,oy+90*s,v))
        fc=(138,82,38); fd=(30,18,10)
        if t>=40.0:
            u2=ease((t-40.0)/.4); k2=lerp(4.75,14,u2); hy2=lerp(oy+32*s,H*.45,u2); W=(135+14*k2*.62,hy2+2); E=(lerp(ox+185*s,W[0]+60,u2),lerp(oy+90*s,W[1]+170,u2))   # a MESMA mao leva o chapeu (nenhuma mao extra)
        d.ellipse([W[0]-30,W[1]-26,W[0]+30,W[1]+34],fill=fd)                                             # contorno so por fora: primeiro tudo escuro...
        if t<39.85: d.rounded_rectangle([W[0]-17,W[1]-66,W[0]+17,W[1]-4],12,fill=fd)
        capsule(im,[S,E,W],42,fc,fd)
        d.ellipse([W[0]-26,W[1]-22,W[0]+26,W[1]+30],fill=fc)                                             # ...depois o marrom: mao e braco numa peca so, sem anel no pulso
        if t<39.85: d.rounded_rectangle([W[0]-13,W[1]-62,W[0]+13,W[1]-6],10,fill=fc)                      # indicador marrom, mais grosso, encostado na boca
    if t>=40.0:
        u=ease((t-40.0)/.4); k=lerp(4.75,14,u); hy=lerp(oy+32*s,H*.45,u); hatprop(im,135,hy,k)      # sai no tamanho original (k 4,75 = copa de 83 px) e so cresce
        d.ellipse([W[0]-26,W[1]-22,W[0]+26,W[1]+30],fill=fc)                                          # punho (mesma peca do braco) por cima da aba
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
    """41–43.5: o chapéu sobe e revela o rosto do Golden; câmera abre: ele devolve o chapéu ao Freddy (guia 30)"""
    im=sal().copy(); board2(im,5)
    if t<41.6:
        im=Image.new('RGBA',(W,H),(12,10,16,255)); sp=sc(gold(arm=0,jaw=0),3.0); im.alpha_composite(sp,(135-70*3,int(235-44*3)))
        u=ease(cl((t-41.0)/.5)); hatprop(im,135,lerp(150,-120,u),8.0)
        return im
    chair_high(im,205,FY)
    dark_over=Image.new('RGBA',(W,H),(0,0,0,70)); k=.95
    u=cl((t-42.0)/.4)                                              # 0..1 durante o transporte do chapeu (42.0-42.4)
    gx=lerp(100,143,ease(cl(u/.45))) if t<42.4 else lerp(143,100,ease(cl((t-42.4)/.2)))      # os dois se aproximam; Golden NAO sobe na ponta dos pes (pes sempre no chao)
    carry=t<42.4
    ang=167*ease(cl(u/.9)) if carry else 167*(1-ease(cl((t-42.4)/.2)))        # so o BRACO gira (o do proprio desenho) em torno do ombro
    draw(im,'freddy',205,448,.95,hat=(t>=42.4),tilt=-3)
    tx,ty=gdraw_rot(im,gx,448,k,ang,jaw=(3 if t>=42.6 else 0))
    if carry: hatprop(im,tx+3,ty-9,1.3)                            # chapeu SEMPRE preso na mao do Golden (aba na mao); so solta quando encosta na cabeca
    im.alpha_composite(dark_over)
    return im
# ------------------------------------------------ 43.5–52: balcão, porta, multidão
def counter(t,lit=False,press=0):
    im=cam2_base().copy(); d=ImageDraw.Draw(im)
    lit=lit or t>=44.1
    d.rounded_rectangle([34,14,236,106],8,fill=(24,10,10),outline=(80,40,40),width=3)
    col=(255,220,60) if lit and int(t*6)%2==0 else (255,100,60) if lit else (70,40,40)
    pxtext(im,"RODIZIO",135,42,4,col); pxtext(im,"GRATIS",135,86,4,col)
    if lit:
        from pxfont import _mask
        w1=_mask("RODIZIO",4).shape[1]; w2=_mask("GRATIS",4).shape[1]
        acute(im,int(135-w1/2+(3.5)*w1/7)-2,18,col); acute(im,int(135-w2/2+(2.5)*w2/6)-2,64,col)
    for i in range(7): d.ellipse([228,252-i*9-12,266,252-i*9+0],fill=(236,236,244),outline=(130,130,150))
    # botão em cima do tampo, com base cinza; achata pela metade quando apertado (guia 32)
    d.ellipse([117,251,153,261],fill=(90,90,100),outline=(30,30,40),width=2); d.rectangle([119,254,151,257],fill=(90,90,100))
    h=6 if press else 12
    d.ellipse([122,252-h,148,258],fill=(120,16,16) if press else (235,40,40),outline=(40,10,10),width=2)
    if not press: d.ellipse([128,248-h+8,140,252-h+8],fill=(255,150,140))
    return im
def door(t):
    im=cam3_base().copy(); d=ImageDraw.Draw(im)
    for x_ in range(196,233):                                   # repete a coluna limpa da placa e do batente por cima do círculo (guia 25)
        for y_ in range(84,140): im.putpixel((x_,y_),im.getpixel((190,y_)))
    wl=im.getpixel((250,70)); d.rectangle([233,84,244,96],fill=wl)
    for x_ in range(212,236):                                   # peça azul no topo do batente (guia 24): refaz a madeira copiando a coluna logo abaixo
        for y_ in range(130,142): im.putpixel((x_,y_),im.getpixel((x_,143)) if x_>=219 else im.getpixel((x_,129)) if y_<132 else im.getpixel((x_,143)))
    if t<45.0: return im
    d.rectangle([52,132,218,380],fill=(14,16,26))
    u=cl((t-45.0)/.6)
    crowd=Image.new('RGBA',(166,250),(0,0,0,0)); cd=ImageDraw.Draw(crowd)
    for row,(by0,rs,sh) in enumerate(((230,.8,(40,28,60)),(246,1.0,(56,38,80)),(262,1.2,(74,50,100)))):
        for i in range(9-row):
            bx=int(10+i*(18-row*1.5)+row*7); bob=abs(math.sin(t*11+i*1.9+row*2.3))*(6+row*2); hy=by0-60*rs-bob
            col=(sh[0]+(i*13%30),sh[1]+(i*7%20),sh[2]+(i*11%30)); r=int(7*rs)
            cd.ellipse([bx-r,hy-r,bx+r,hy+r],fill=col); cd.rounded_rectangle([bx-int(9*rs),hy+r-1,bx+int(9*rs),by0+40],int(5*rs),fill=col)
    im.alpha_composite(crowd,(52,132))
    k=ease(u)
    if u<1:
        for x0 in (52,138):
            pan=Image.new('RGBA',(80,248),(40,70,110,int(210*(1-k)))); im.alpha_composite(pan,(x0,132+int(160*k)))
    for i in range(8):
        fx=60+i*20+int(math.sin(i*5)*6); fyy=140+int(k*230*(1+(i%3)*.15)); d.polygon([(fx,fyy),(fx+7,fyy+3),(fx+2,fyy+10)],fill=(150,190,230))
    if t>=45.4:
        uu=cl((t-45.4)/.8); drawkid(im,135,lerp(374,414,uu),lerp(1.0,1.7,uu),mouth=3,arms=1,eyes=1,step=2 if int(t*10)%2 else -2,cap=True)      # pés na linha do chão
    return im
def final_scene(t):
    """50.5–52.5: os quatro abraçados no centro, bocas abertas e tremendo; a onda de crianças avança para o balcão; Golden calmo no tampo"""
    im=cam2_base().copy(); tt=min(t,52.0); u=cl((tt-50.5)/1.5)
    sp=sc(gold_sit(arm=0,jaw=0),.66); im.alpha_composite(sp,(2,int(262-sp.height*188/200)))     # correcao 03: mesma escala do Freddy (.66), sentado na beira do balcao
    hug=[('foxy',112),('bonnie',166),('chica',194),('freddy',140)]
    import warp as _w; _T=_w.CUR['t']; tr=_T if _T<58 else 1e3
    solo=_w.CUR.get('solo')
    if solo:
        nm={'B':'bonnie','X':'foxy','C':'chica','F':'freddy'}[solo]; kw=dict(jaw=7)
        if nm!='foxy': kw['arm']=1
        draw(im,nm,135+int(math.sin(_T*60)*2),372,1.15,**kw)
        hug=[]
    for k,(w,x0) in enumerate(hug):
        kw=dict(jaw=7)
        if w!='foxy': kw['arm']=1
        draw(im,w,x0+int(math.sin(tr*60+k*2)*2),340,.66,**kw)
    if _T<55.9: return im                                                      # sem criancas ate depois de "todos perdem" (53.9 'todos juntos' = so os quatro)
    u=cl((_T-55.9)/1.5)
    rs=random.Random(7)
    for rowi,(row_y,sc0) in enumerate(((360,.3),(380,.45),(405,.6),(430,.85))):
        for i in range(9):
            vv=1+((i+rowi)%4); xx=22+i*27+rs.randint(-4,4)+(rowi%2)*10; k2=sc0+u*(1.0-sc0)*.9; yy=row_y+u*(50+rowi*18)
            if i==4 and rowi==3: vv=0
            kidb(im,xx,yy-abs(math.sin(_T*12+i))*4,k2*1.0,v=vv)               # continuam de costas, dentro do quadro (nenhuma cabeca cortada)
    return im

# ---------------------------------------------------------------- Etapa 2: reacoes
NOTE_ROWS=[("FREDDY","3"),("BONNIE","2"),("FOXY","1"),("CHICA","10")]
def fist(im,ex,ey,fill,edge):
    """etapa 5: mao FECHADA segurando a caneta (palma arredondada + 3 dedos enrolados + polegar sobre a caneta); nenhum dedo esticado"""
    d=ImageDraw.Draw(im)
    d.rounded_rectangle([ex-22,ey-14,ex+20,ey+24],radius=11,fill=fill,outline=edge,width=3)
    for k_ in (-3,6,15): d.line([ex-20,ey+k_,ex+2,ey+k_],fill=edge,width=2)
    d.ellipse([ex+2,ey-22,ex+24,ey-2],fill=fill,outline=edge,width=3)
def note_scene(u,idx):
    """0,5s: close na mao do Golden escrevendo a nota em azul; carimbo no fim (u = 0..1 dentro do plano)"""
    im=Image.new('RGBA',(W,H),(24,18,14,255)); d=ImageDraw.Draw(im)
    d.rectangle([0,300,W,H],fill=(70,46,26)); d.rectangle([0,296,W,302],fill=(40,26,14))
    d.rectangle([40,120,230,330],fill=(242,238,220),outline=(150,140,110),width=3)
    for yy in range(150,320,22): d.line([52,yy,218,yy],fill=(190,200,225))
    col=(30,70,190); pxtext(im,"NOTAS",135,138,2,col)
    for i in range(idx+1):
        n,v=NOTE_ROWS[i]; y=168+i*34
        if i<idx: pxtext(im,n,52+len(n)*5,y,2,col); pxtext(im,v,198,y,2,col); continue
        w=cl(u/.72); L=len(n)*10+6
        sub=Image.new('RGBA',(W,H),(0,0,0,0)); pxtext(sub,n,52+len(n)*5,y,2,col); pxtext(sub,v,200,y,2,col)
        cutx=int(52+(222-52)*w); sub.paste((0,0,0,0),(cutx,0,W,H)); im.alpha_composite(sub)
    px=int(52+(222-52)*cl(u/.72)); py=168+idx*34+6
    dy=int(math.sin(u*40)*2)
    ex,ey=px+20,py+40+dy
    capsule(im,[(ex,ey),(ex+30,ey+120),(ex+50,ey+260)],34,(228,198,70),(150,120,30))
    d.line([px,py+dy,ex-6,ey-8],fill=(20,30,110),width=5); fist(im,ex,ey,(228,198,70),(150,120,30))
    if u>.8:
        k=cl((u-.8)/.2); d.rectangle([40,168+idx*34+22,230,168+idx*34+24],fill=(30,70,190))      # sublinha de carimbo
    return im
def freddy_look(u):
    """0,5s: Freddy olha o trofeu com cobica (olhos para a esquerda, depois sobem e voltam)"""
    im=Image.new('RGBA',(W,H),(26,20,26,255)); d=ImageDraw.Draw(im)
    d.rectangle([0,380,W,H],fill=(60,40,28))
    import r1 as _r1
    _r1.trophy(im,52,300,2.4,glow=1)
    draw(im,'freddy',150,478,1.7,tilt=(-5 if u<.7 else 0),jaw=0,arm=1)
    return im
