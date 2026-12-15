from s1 import *
KX,KY=165,283           # menino sentado atrás da mesa (pés em KY; a mesa cobre da cintura para baixo)
MS={}                   # estado exportado p/ HUD (medidor)
def table_over(im):
    b=sal(); im.alpha_composite(b.crop((60,246,210,318)),(60,246))
def dark(im,mask=None,k=.10):
    a=np.array(im).astype(float); base=a.copy(); a[...,:3]*=k
    if mask is not None:
        m=mask[...,None]; a[...,:3]=a[...,:3]*(1-m)+base[...,:3]*m
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGBA')
def soda_arc(im,a,b,u,n=14):
    """jato de refrigerante de a até b (parábola); u=quanto já saiu (0..1)"""
    d=ImageDraw.Draw(im)
    for i in range(n):
        s=i/n
        if s>u: break
        x=lerp(a[0],b[0],s); y=lerp(a[1],b[1],s)-math.sin(s*math.pi)*22
        d.ellipse([x-2,y-2,x+2,y+2],fill=(170,70,20))
def mesa(t):
    im=sal().copy(); board2(im,5)
    ops=[]; A=lambda fy,fn:ops.append((fy,fn)); front=[]; F=lambda fy,fn:front.append((fy,fn))
    # ----- estado do menino
    kw=dict(mouth=0,cap=True,tears=0,arms=0,eyes=0,hair=0); n=0; blink=0
    if t<14.5: n=0
    elif t<18.5:
        n=int(2*cl((t-15.0)/1.5)) if t<17 else 2; kw.update(eyes=1 if t>16 else 0,mouth=4 if t>17 else 0)
    elif t<22.5:
        n=2 if t<19.5 else 4
        if 19.4<=t<20.4: kw.update(mouth=3,eyes=1,arms=1)
        if t>=19.6: kw.update(cap=False,hair=1)
        if t>=20.4: kw.update(eyes=0,mouth=0,arms=0)
    elif t<26.0:
        n=4 if t<24.4 else 5; blink=1 if t>=24.6 else 0
        kw.update(cap=False,hair=1,mouth=(4 if t>=24.6 else 0),eyes=(1 if t>=24.2 else 0),tears=(1 if t>=25.2 else 0))
    elif t<29.0:
        n=5 if t<27.0 else 3; kw.update(cap=t>=28.4,hair=0 if t>=28.4 else 1,mouth=4 if t<27.0 else 0,eyes=1 if t<27.0 else 0,tears=1 if t<27.4 else 0)
    elif t<32.5:
        n=3 if t<29.4 else 2; kw.update(mouth=0,eyes=0,cap=True,arms=(2 if 29.6<=t<31.9 else 0))
    else:
        n=max(0,3-int((t-32.5)/.4)) if t<34.5 else 0; kw.update(mouth=2 if t<33.2 else 1,eyes=3 if t>=33.6 else 0,cap=True)
    MS['n']=n; MS['blink']=blink
    kx,ky=KX,KY
    if t>=33.9:                                                       # sai pulando (erro 31)
        u=(t-33.9)/.6; kx=KX+u*150; ky=KY-abs(math.sin(u*9))*14; kw.update(mouth=1,eyes=3,arms=1 if int(t*10)%2 else 0)
    # ----- cadeira do Golden à esquerda
    A(KY-5,lambda:kidd(im,kx,ky,1.0,v=0,**kw))
    # refrigerante no rosto até a Chica limpar
    def fWet():
        if 24.9<=t<27.9:
            d=ImageDraw.Draw(im)
            for i in range(7): 
                yy=ky-72+(i*7+int((t-24.9)*14))%40; d.line([kx-9+i*3,yy,kx-9+i*3,yy+4],fill=(150,60,16),width=1)
            sodadrop(im,kx-6,ky-60+((t*30)%30),1.2)
    A(KY-4,fWet)
    table_over(im)                                                   # a mesa cobre o menino da cintura para baixo
    d=ImageDraw.Draw(im)
    if t<33.9:                                                       # mãos e pratos NA mesa, na frente dele
        for hx in (kx-18,kx+18): d.ellipse([hx-4,258,hx+4,264],fill=SK,outline=(150,100,70))
        if t<32.0 or t>=33.6: d.ellipse([kx-12,264,kx+12,272],fill=(236,236,244),outline=(130,130,150))
    d=None
    # ----- boné caído
    if 19.6<=t<21.4:
        u=(t-19.6)/1.8; cx=lerp(kx,183,u); cy=lerp(ky-62,254,u)-math.sin(u*math.pi)*60; dd=ImageDraw.Draw(im); dd.pieslice([cx-9,cy-5,cx+9,cy+9],180,360,fill=CAPG[1],outline=CAPG[0]); dd.polygon([(cx,cy+2),(cx+14,cy+3),(cx+14,cy+6),(cx,cy+5)],fill=CAPG[0])
    elif 21.4<=t<27.9 and not (t>=27.9):
        dd=ImageDraw.Draw(im); cx,cy=183,254; dd.pieslice([cx-9,cy-5,cx+9,cy+9],180,360,fill=CAPG[1],outline=CAPG[0]); dd.polygon([(cx,cy+2),(cx+14,cy+3),(cx+14,cy+6),(cx,cy+5)],fill=CAPG[0])
    elif 27.9<=t<28.4:
        u=ease((t-27.9)/.5); cx=lerp(188,kx,u); cy=lerp(241,ky-82,u)-math.sin(u*math.pi)*14; dd=ImageDraw.Draw(im); dd.pieslice([cx-9,cy-5,cx+9,cy+9],180,360,fill=CAPG[1],outline=CAPG[0]); dd.polygon([(cx,cy+2),(cx+14,cy+3),(cx+14,cy+6),(cx,cy+5)],fill=CAPG[0])
    # ----- Freddy no escuro / luzes (14.5–19.0)
    fl=None
    if 14.5<=t<19.0:
        u=cl((t-14.5)/.6); x=135; fy=436
        if t>=18.4: x=lerp(135,335,ease((t-18.5)/.5))
        fl=Image.new('RGBA',(W,H),(0,0,0,0))
        draw(fl,'freddy',x,fy,.9,lean=int(6*u),crouch=int(8*u),jaw=(3 if t<17.8 else 0),tilt=-3)
        MS['fx']=(x,fy)
    # ----- Bonnie (18.5–26.7)
    if 18.4<=t<26.8:
        s=.62; fy=262; x=118; arm=1; extra=None
        if t<18.9: u=ease((t-18.4)/.4); x=lerp(-40,92,u); fy=436; s=.9
        elif t<19.5:
            u=(t-18.9)/.6; x=lerp(100,118,u); fy=lerp(436,262,u)-math.sin(u*math.pi)*110; s=lerp(.9,.62,u)
        elif t>=26.1:
            u=cl((t-26.1)/.6); x=lerp(118,330,u); fy=262-abs(math.sin(u*14))*10
        bx,by,bs=x,fy,s
        def fB():
            draw(im,'bonnie',bx,by,bs,arm=1,lean=3)
            ox,oy,sp=pos('bonnie',bx,by,bs,arm=1,lean=3); wob=math.sin(t*45)*5 if 19.5<=t<23.0 else 0
            guitar(im,ox+72*bs,oy+108*bs,14+wob,1.15*bs/.72); hand_paste(im,sp,ox,oy,bs,[(38,80,62,104),(84,80,108,104)])
            if 19.5<=t<20.4:                                         # ondas na direção do menino
                dd=ImageDraw.Draw(im); gx0,gy0=ox+90*bs,oy+104*bs
                for k in range(3):
                    r=((t-19.5)*70+k*14)%46+8; dd.arc([gx0-r*.6,gy0-r,gx0+r*.6+8,gy0+r],-50,50,fill=(255,255,255),width=2)
        (F if t<19.5 else A)(by,fB)
        if t<18.9 and fl is not None:                                # Bonnie puxa Freddy pela gravata
            fx,ffy=MS['fx']; hx,hy=bx+22*.9,ffy-188*.9+92*.9
            dd=ImageDraw.Draw(im); dd.line([fx+3,ffy-188*.9+78*.9,hx,hy],fill=(20,16,24),width=3)
    # ----- Foxy (23.3–26.7): chega pela direita com o copo, esguicha e é derrubado pela Chica
    if 23.3<=t<26.8:
        fx=205; fy=340; rot=0; st=0
        if t<24.0: fx=lerp(330,205,ease((t-23.3)/.7)); st=(int(t*14)%2)*2-1
        elif t>=26.0: u=cl((t-26.0)/.5); fx=lerp(205,340,u); rot=-((t-26.0)*700)%360 if u<1 else 0; fy=lerp(340,320,u)
        def fX():
            draw(im,'foxy',fx,fy,.64,flip=True,hook=1,step=st,rot=0 if rot==0 else -rot)
            ox,oy,sp=pos('foxy',fx,fy,.64,flip=True,hook=1)
            cx,cy=Hp('foxy',ox,oy,.64,(104,122),True); lift=-10*cl((t-24.2)/.3) if t<26 else -10
            cup2(im,cx,cy+lift,1.1)
            if 24.6<=t<25.6: soda_arc(im,(cx,cy+lift-12),(kx+2,ky-52),cl((t-24.6)/.35))
            if 25.6<=t<26.8:                                          # cabo da guitarra preso no gancho (erro 22)
                hx,hy=Hp('foxy',ox,oy,.64,(112,50),False) if False else Hp('foxy',ox,oy,.64,(28,50),True)
                bx2=bx; dd=ImageDraw.Draw(im); pts=[(hx,hy)]+[(lerp(hx,bx2+14,i/8),lerp(hy,254,i/8)+math.sin(i/8*3.14)*10) for i in range(1,9)]
                dd.line(pts,fill=(30,30,36),width=2)
        F(fy,fX)
    # ----- Chica (25.5–34.5)
    if 25.5<=t<34.6:
        cxx=212; cfy=330; s=.7; arm=2; cloth=None
        if t<26.2: cxx=lerp(-40,212,ease((t-25.5)/.7)); cfy=346; s=.74; arm=0
        elif t<26.6: cfy=lerp(346,330,(t-26.2)/.4); s=lerp(.74,.7,(t-26.2)/.4); cxx=212
        if t>=32.0:                                                   # sai pela direita
            cxx=lerp(212,330,cl((t-32.2)/.7)); arm=0
        if 29.0<=t<32.0: arm=1
        if 27.2<=t<28.0: cxx=212-6-math.sin((t-27.2)*28)*6           # esfrega o pano no rosto
        if 29.0<=t<31.5: cxx=212-cl((t-29.0)/1.5)*20
        sqc=1+.05*math.sin(t*25) if 30.0<=t<32.0 else 1.0
        def fC():
            draw(im,'chica',cxx,cfy,s,arm=arm,sq=sqc)
            ox,oy,sp=pos('chica',cxx,cfy,s,arm=arm)
            if 26.6<=t<28.1:
                hx,hy=Hp('chica',ox,oy,s,(36,62)); dd=ImageDraw.Draw(im); dd.rectangle([hx-9,hy-6,hx+4,hy+6],fill=(245,245,250),outline=(150,150,165)); 
                hand_paste(im,sp,ox,oy,s,[(26,52,48,74)])
            if 29.0<=t<32.0:
                hx,hy=Hp('chica',ox,oy,s,(70,96)); plate(im,hx,hy+6,1.1,pizza=1.0); hand_paste(im,sp,ox,oy,s,[(42,82,66,104),(78,82,102,104)])
        F(cfy,fC)
    if 31.9<=t<34.5 and t<33.9:                                       # prato já na mesa
        def fP(): 
            plate(im,kx,266,1.3,pizza=0 if t>=33.4 else 1.0,bites=2 if t>=33.4 else 0)
            if 32.8<=t<33.4:
                u=ease((t-32.8)/.6); pizza_slice(im,kx+3,lerp(258,ky-48,u),.9*(1-.4*u))
        A(KY+1,fP) if False else None
        F(266,fP)
    for fy_,fn in sorted(ops,key=lambda o:o[0]): fn()
    for fy_,fn in sorted(front,key=lambda o:o[0]): fn()
    # luz apagada: só olhos e dentes do Freddy brilham (erro 14)
    if fl is not None:
        if t<18.4:
            im.alpha_composite(fl); a=np.array(fl).astype(int); m=((a[...,3]>0)&(a[...,:3].min(-1)>215)).astype(float); m[int(436-188*.9+75*.9+4):]=0
            m=np.array(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))).astype(float)/255
            if int(t*6)%4==3: m=m*0
            im=dark(im,m)
        else: im.alpha_composite(fl)
    return im
