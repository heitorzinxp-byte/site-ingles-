from r1b import *
def table_front(im):
    b=cam1_base(); im.alpha_composite(b.crop((60,258,210,318)),(60,258))
def guitar(im,x,y,ang=0,k=1.0):
    g=Image.new('RGBA',(70,40),(0,0,0,0)); d=ImageDraw.Draw(g)
    d.line([6,20,46,20],fill=(90,50,24),width=4); d.ellipse([34,6,66,34],fill=(200,28,28),outline=(90,10,10)); d.ellipse([46,14,54,26],fill=(40,10,10)); d.polygon([(2,16),(10,16),(10,24),(2,24)],fill=(60,30,14))
    g=g.rotate(ang,expand=True,resample=Image.NEAREST); g=sc(g,k); im.alpha_composite(g,(int(x-g.width/2),int(y-g.height/2)))
def pizza_slice(im,x,y,k=1.0):
    d=ImageDraw.Draw(im); d.polygon([(x-10*k,y-6*k),(x+10*k,y-6*k),(x,y+12*k)],fill=(236,170,50),outline=(150,90,20)); d.arc([x-10*k,y-9*k,x+10*k,y-3*k],180,360,fill=(250,210,120))
    for dx,dy in ((-4,-2),(3,-3),(0,4)): d.ellipse([x+dx*k-2*k,y+dy*k-2*k,x+dx*k+2*k,y+dy*k+2*k],fill=(190,40,30))
def mesa(t):
    """13.5–34.5: o teste. Câmera 1, mesa do menino."""
    im=cam1_base().copy(); board(im,0)
    # menino à mesa
    kx,ky=135,300
    kw=dict(mouth=0,cap=True,tears=0,arms=0,eyes=0,hair=0)
    mt=0; sqk=1.0; meterN=0; blink=0
    if t<14.5: meterN=0
    elif t<18.5: meterN=int(2*cl((t-15.0)/1.5)) if t<17 else 2; kw.update(eyes=1 if t>16 else 0,mouth=4 if t>17 else 0)
    elif t<22.5:
        meterN=2 if t<19.5 else 4
        if 19.0<=t<20.2: kw.update(mouth=3,eyes=1); sqk=1.0
        if t>=20.3: kw.update(cap=False,hair=1,eyes=0,mouth=0)
        elif t>=19.2: kw.update(cap=True)
    elif t<26.0:
        meterN=4 if t<24.4 else 5; blink=1 if t>=24.6 else 0
        kw.update(cap=False,hair=1,mouth=(4 if t>=24.6 else 0),eyes=(1 if t>=24.2 else 0),tears=(1 if t>=25.2 else 0))
    elif t<29.0:
        meterN=5 if t<27.0 else 3; kw.update(mouth=4 if t<27.0 else 0,tears=1 if t<27.4 else 0,cap=t>=28.2,hair=0 if t>=28.2 else 1,eyes=0)
    elif t<32.5: meterN=3 if t<29.4 else 2; kw.update(mouth=0,eyes=0,cap=True)
    else:
        meterN=max(0,3-int((t-32.5)/.4)) if t<34.5 else 0; kw.update(mouth=2 if t<33.4 else 1,eyes=3 if t>=33.6 else 0,cap=True)
    ops=[]; A=lambda fy,fn: ops.append((fy,fn))
    A(300,lambda:drawkid(im,kx,ky,1.0,**kw))
    # Golden assistindo (cadeira à esquerda)
    A(FY-.5,lambda:(chair_high(im,32,FY),draw(im,'golden',32,FY,S0)))
    A(FY-.4,lambda:chair_front(im,32,FY))
    # ---------- Freddy 14.5–19.2
    if 14.5<=t<19.4:
        u=cl((t-14.5)/.6); x=135; fy=436
        if t>=18.6: x=lerp(135,320,cl((t-18.6)/.7)); 
        A(fy,lambda:draw(im,'freddy',x,fy,.9,lean=int(6*u),crouch=int(8*u),jaw=(3 if t<17.8 else 0),tilt=-3))
    # ---------- Bonnie 18.6–24.0 (em cima da mesa)
    if 18.6<=t<24.0:
        u=ease((t-18.6)/.7); x=lerp(-30,135,u); fy=lerp(436,282,cl((t-19.0)/.4)) if t>=19.0 else 436
        if t>=23.4: x=lerp(135,330,cl((t-23.4)/.6))
        A(fy+2,lambda:(draw(im,'bonnie',x,fy,.72,arm=1,lean=3),guitar(im,x+14,fy-48,18,.9)))
        if 19.2<=t<20.3:                                              # onda sonora
            for r in range(3): 
                rr=(t*60+r*18)%60+6; d=ImageDraw.Draw(im); d.arc([x+30-rr,fy-48-rr*.7,x+30+rr,fy-48+rr*.7],-40,40,fill=(255,255,255),width=2)
    # tampa do boné voando
    if 19.3<=t<21.0:
        u=(t-19.3)/1.5; cx=135-u*150; cy=ky-76-math.sin(u*3)*20; d=ImageDraw.Draw(im); d.pieslice([cx-9,cy-5,cx+9,cy+9],180,360,fill=CAPG[1],outline=CAPG[0]); d.polygon([(cx,cy+2),(cx+14,cy+3),(cx+14,cy+6),(cx,cy+5)],fill=CAPG[0])
    # ---------- Foxy 23.3–26.4
    if 23.3<=t<26.6:
        if t<24.2: x=lerp(-30,135,cl((t-23.3)/.9)); fy=412
        elif t<26.0: x=135; fy=412
        else: x=lerp(135,-60,cl((t-26.0)/.5)); fy=412
        A(fy+2,lambda:(draw(im,'foxy',x,fy,.72,arm=1,run=False,step=0 if t>=24.2 else (int(t*14)%2)*2-1) if False else draw(im,'foxy',x,fy,.72,arm=1)))
        if t<24.8 or True:
            A(fy+3,lambda:cupf(im,x+16,fy-100,t))
    for fy,fn in sorted(ops,key=lambda o:o[0]): fn()
    table_front(im)
    # chlap do refrigerante
    if 24.8<=t<26.0:
        d=ImageDraw.Draw(im); u=cl((t-24.8)/.3)
        for i in range(10):
            rx=135+(i-5)*5*u; ry=ky-58+i%3*6+8*u; d.ellipse([rx-3,ry-3,rx+3,ry+3],fill=(170,70,20))
        d.rectangle([kx-20,ky-60,kx+20,ky-40],fill=(170,70,20,)) if False else None
    # Chica 26.2–34.5
    if 26.2<=t<34.5:
        if t<26.8: x=lerp(300,185,ease((t-26.2)/.6)); 
        elif t<32.5: x=185 if t<27.0 else lerp(185,150,ease((t-27.0)/.5))
        else: x=lerp(150,215,ease((t-32.5)/.8))
        fy=436; s=.9
        sqc=1.0; 
        if 30.0<=t<32.0: sqc=1+.05*math.sin(t*25)
        def fC():
            draw(im,'chica',x,fy,s,arm=1 if 26.8<=t<32.6 else 0,sq=sqc)
            if 26.8<=t<28.0:
                u=(t-27.0)/1.0; ax=135+math.sin(u*14)*16; d=ImageDraw.Draw(im); d.rectangle([ax-11,ky-48,ax+11,ky-28],fill=(240,240,240),outline=(150,150,160))      # avental na cara
            if 29.0<=t<32.0: pizza_slice(im,x-14,fy-92+int(math.sin(t*30)*1),1.0)
            if 32.0<=t<34.5: pizza_slice(im,135,ky-24,1.0)
            if 30.5<=t<33.0: d=ImageDraw.Draw(im); d.line([x-8,fy-132,x-9,fy-122],fill=(120,200,255),width=2)
        fC()
        if t<26.7: draw(im,'foxy',lerp(135,-60,cl((t-26.0)/.5)) if False else -80,FY,.72)
    # medidor e notas
    meter(im,135,ky-90,meterN,blink,t)
    if 14.5<=t<18.5: im=dark_eyes(im,t)
    return im
def cupf(im,x,y,t):
    d=ImageDraw.Draw(im); d.polygon([(x-6,y-14),(x+6,y-14),(x+4,y+2),(x-4,y+2)],fill=(220,60,50),outline=(110,20,20)); d.line([x-6,y-14,x+6,y-14],fill=(255,255,255)); d.line([x+2,y-14,x+6,y-24],fill=(240,240,240))
def dark_eyes(im,t):
    a=np.array(im).astype(float); a[...,:3]*=.10; out=Image.fromarray(a.astype(np.uint8),'RGBA'); d=ImageDraw.Draw(out)
    u=cl((t-14.5)/.6); x=135; fy=436; s=.9
    hy=fy-188*s+45*s+8*u*s
    on=int(t*6)%4!=3
    if on:
        for ex in (-8,8): d.ellipse([x+ex*1.1-4,hy-14-4,x+ex*1.1+4,hy-14+3],fill=(255,255,255))
        if t>=15.2: 
            for i in range(-6,7): d.rectangle([x+i*2.6-1,hy+4,x+i*2.6+1,hy+8],fill=(255,255,240))
    return out
