from lib import *
from lib import _C
PINK=(255,110,160,255); NIGHT=(.55,.62,.9)
def cupcake(d,x,y,s=1,bitten=0):
    d.polygon([(x-5*s,y),(x+5*s,y),(x+4*s,y+6*s),(x-4*s,y+6*s)],fill=(190,140,80),outline=(110,70,30))
    for k in (-2,0,2): d.line([(x+k*s,y+1*s),(x+k*s,y+5*s)],fill=(150,100,50))
    d.ellipse([x-6*s,y-6*s,x+6*s,y+1*s],fill=PINK,outline=(190,60,110)); d.ellipse([x-4*s,y-10*s,x+4*s,y-3*s],fill=(255,150,190),outline=(190,60,110)); d.ellipse([x-1*s,y-12*s,x+2*s,y-9*s],fill=(255,190,215))
    d.ellipse([x-3*s,y-9*s,x-1*s,y-7*s],fill=(255,235,245)); d.point((x+3*s,y-4*s),fill=(220,40,40))
    if bitten: d.pieslice([x+1*s,y-12*s,x+8*s,y-2*s],90,270,fill=(0,0,0,0)) if False else d.polygon([(x+2*s,y-12*s),(x+7*s,y-6*s),(x+3*s,y-1*s)],fill=(190,140,80))
def counter(im,x0,x1,y):
    d=ImageDraw.Draw(im); d.rectangle([x0,y,x1,y+8],fill=(150,100,58),outline=(70,44,22)); d.rectangle([x0+2,y+8,x1-2,y+70],fill=(100,66,38),outline=(60,38,20))
    for k in range(x0+10,x1-8,26): d.rectangle([k,y+16,k+18,y+60],outline=(70,44,22),fill=(112,76,44))
def tray(im,x,y,n=2,t=0,bitten=False):
    d=ImageDraw.Draw(im); d.rectangle([x-24,y,x+24,y+4],fill=(180,184,196),outline=(80,84,96)); d.line([(x-22,y+1),(x+22,y+1)],fill=(230,232,240))
    for i in range(n): cupcake(d,x-12+i*24,y-6,1)
def kitchen_bg(t=0):
    im=salao_view(0,warm=True); d=ImageDraw.Draw(im)
    # prateleira e utensílios no fundo
    d.rectangle([14,150,120,154],fill=(90,64,40)); 
    for i,x in enumerate((20,44,70,96)): d.rectangle([x,128,x+14,150],fill=[(180,90,50),(70,110,150),(200,170,60),(140,140,150)][i],outline=(30,20,10))
    for k in range(6): d.line([(180+k*14,100),(180+k*14,100+20+k%3*8)],fill=(150,150,160)); d.ellipse([176+k*14,120+k%3*8,184+k*14,128+k%3*8],fill=(120,120,130))
    return im
def salao_view(x0,warm=False,dim=1.0):
    base=Image.new('RGBA',(540,480)); base.alpha_composite(img('salao_fundo.png')); base.alpha_composite(img('salao_mesas.png'))
    v=base.crop((x0,0,x0+270,480)); v=tint(v,(.62*dim,.66*dim,.95*dim) if not warm else (.85*dim,.78*dim,.7*dim)); return v
def corr_view(x0,dim=1.0):
    v=img('corredor.png').crop((x0,0,x0+270,480)); return tint(v,(.5*dim,.56*dim,.9*dim))
def window(im,t,wx,wy=150,storm=0,seed=3,fl=0):
    d=ImageDraw.Draw(im); w,h=58,86
    d.rectangle([wx-4,wy-4,wx+w+4,wy+h+4],fill=(30,26,34)); d.rectangle([wx,wy,wx+w,wy+h],fill=(14+int(60*fl),24+int(70*fl),50+int(90*fl)))
    for i in range(14):
        rr=random.Random(seed+i); x=wx+rr.random()*w; sp=rr.uniform(70,130); y=wy+((rr.random()*h+t*sp)%h); 
        if y+6<wy+h: d.line([(x,y),(x-1,y+6)],fill=(160,190,230))
    d.line([(wx+w//2,wy),(wx+w//2,wy+h)],fill=(30,26,34),width=3); d.line([(wx,wy+h//2),(wx+w,wy+h//2)],fill=(30,26,34),width=3)
    if fl>.3: d.polygon([(wx+8,wy+h),(wx+w-8,wy+h),(wx+w+40,wy+h+60),(wx-30,wy+h+60)],fill=(190,210,255,int(40*fl)))
def cove_bg(t,curt=0.5,fl=0):
    im=img('cove_palco.png').copy(); im=tint(im,(.5,.55,.85))
    # cortinas em camadas, com oscilação
    sw=math.sin(t*1.1)*3; e=img('cove_cortina_esq.png'); dr=img('cove_cortina_dir.png')
    im.alpha_composite(tint(e,(.7,.7,.95)),(int(-70+curt*75+sw),0)); im.alpha_composite(tint(dr,(.7,.7,.95)),(int(210-curt*75-sw),0))
    return flash(im,fl)
# ----- gancho (peça separada)
def hook_img():
    if 'hk' not in _C:
        im=Image.new('RGBA',(30,40),(0,0,0,0)); d=ImageDraw.Draw(im); MT=CL.MT; hy=28
        d.rectangle([12,28,22,34],fill=MT[1]); d.line([(17,hy),(17,hy-12)],fill=MT[1],width=4); d.arc([1,hy-26,19,hy-8],180,360,fill=MT[2],width=4); d.line([(2,hy-17),(4,hy-12)],fill=MT[2],width=3); d.point((11,hy-25),fill='#ffffff')
        _C['hk']=im
    return _C['hk']
# ---- Foxy helpers
def foxy_at(im,x,fy,k=1.5,flip=False,rot=0,hv=False,**kw):
    s=spr('foxy',hook_visible=hv,**kw); put(im,s,x,fy,k,rot=rot,flip=flip,dark=None); return s
def tex_zzz(im,t,x,y):
    d=ImageDraw.Draw(im)
    for i in range(3):
        a=(t*.8+i/3)%1; zx=x+a*18+i*2; zy=y-a*34; s=2+int(2*a); 
        d.line([(zx,zy),(zx+s,zy),(zx,zy+s),(zx+s,zy+s)],fill=(200,220,255,int(255*(1-a))),width=1)
# ============ cenas
def sc1(t,lt):  # Pirate Cove: Foxy acorda sem o gancho 0–9.1
    fl=lightning(t,[3.4,6.9]); im=cove_bg(t,curt=seg(t,[(0,.35),(2,.5),(6,.45),(8,.1)]),fl=fl*.6)
    # relógio digital
    # foxy acordando
    aw=cl((t-1.12)/.9)  # abre os olhos antes
    eye='off' if t<1.12 else ('glow' if t<1.5 else 'on')
    rise=ease((t-1.6)/1.0); 
    if t<8.2:
        crouch=int(lerp(16,0,rise)); lean=int(lerp(-6,0,rise)); rot=lerp(-9,0,rise)
        tilt=int(seg(t,[(0,-4),(1.5,-4),(2.0,5),(2.9,-5),(3.6,0),(5.3,-6),(6.2,6),(7.0,0),(7.7,-4)]))
        hook=1 if 3.1<t<5.4 else (0 if t<3.1 else (1 if t<6.5 else 0))
        # arm up near face at 3.1–5.2
        jaw=int(6+3*abs(math.sin(t*3))) if 3<t<6 else 6
        if t<1.12: eye='off'
        foxy_at(im,135,306,1.15,rot=rot,eye=eye,crouch=crouch,lean=lean,tilt=tilt,hook=hook,jaw=jaw)
        shadow(im,135,306,70)
        if t<1.6: tex_zzz(im,t,160,196)
    else:   # sai caminhando para o corredor
        p=(t-8.2)/1.0; st,bob=walk(t,2.2); foxy_at(im,lerp(135,330,ease(p)),306+int(bob),1.15+0*p,flip=True,eye='on',step=st,lean=8,run=False)
    # impacto de percepção em 4.4 (“sem o gancho”)
    im=vig(im,.55)
    cx,cy=135,200
    if 3.1<=t<5.3: z=lerp(1,1.9,ease((t-3.1)/.7)) if t<4.6 else lerp(1.9,1.0,ease((t-4.9)/.4)); im=zoom(im,max(1,z),90,230)
    if 4.35<t<4.5: im=ImageChops.offset(im,2,0)   # impacto
    # relógio
    if t<2.6:
        a=ease(t/.3)*(1-ease((t-2.2)/.4)); title('00:00',70,130,(255,70,70),10,a)
    return im
def suspects_group(im,t,lt,n):  # grupo dos 6 suspeitos
    pos=[('tchica',{},60,250),('wchica',{},125,250),('freddy',{},190,250),('bb',{},60,330),('tbonnie',{},125,330),('mangle',{},190,330)]
def sc2(t,lt):   # salão: Foxy examina os suspeitos 9.1–14.6
    im=salao_view(60,dim=.9); 
    S=[('tchica',{'arm':0},196,300),('wchica',{'arm':5},146,288),('tfreddy',{},96,296),('bb',{},222,382),('tbonnie',{'arm':0},172,384),('mangle',{},122,384)]
    appear=[11.82+.2*i for i in range(6)]
    for i,(kind,kw,x,fy) in enumerate(S):
        if t<appear[i]-.0 and t>0: 
            if t<11.4: continue
        a=ease((t-appear[i])/.15) if t>=11.4 else 1.
        kk=dict(kw); bob=int(1.5*math.sin(t*3+i*1.3)); 
        if kind=='tchica': kk['arm']=int(2 if int(t*1.7)%2 else 0)
        if kind=='bb': kk['jump']=0
        s=spr(kind,**kk); shadow(im,x,fy,50,70); put(im,s,x,fy+bob,.72,alpha=int(255*a))
        if t>=11.4 and (t-appear[i])<.15: ImageDraw.Draw(im).ellipse([x-4,fy-120,x+4,fy-112],fill=(255,255,255))
    # Foxy examina (cabeça gira acompanhando)
    ph=cl((t-11.8)/3.0); tilt=int(round(lerp(-8,8,ph))*1 ) if t>11.8 else 0
    fx=lerp(-30,50,ease((t-9.1)/1.2)); st,bob=walk(t,2.3) if t<10.4 else (0,0)
    foxy_at(im,fx,400+int(bob),1.35,flip=True,tilt=-tilt//2 if False else 0,eye='on',step=st if t<10.4 else 0,lean=4)
    if 9.14<=t<10.3: title('QUEM PEGOU?',260,92,(255,230,70),10,ease((t-9.14)/.15)*(1-ease((t-10.0)/.3)))
    return vig(im,.5)
def sc3(t,lt):   # Toy Chica: bandeja de dois cupcakes 14.6–19.6
    im=kitchen_bg(t)
    arm=2
    face_left = 17.74<=t<18.3
    bob=int(1.5*math.sin(t*3))
    s=spr('tchica',arm=2 if (t<17.6 or t>18.4) else 1,mood='smile',tilt=int(seg(t,[(14.6,0),(16.3,3),(17.7,-4),(18.4,4),(19.6,0)]))); put(im,s,185,352+bob,1.4,flip=(18.3<t<19.3))
    counter(im,100,270,310); tray(im,160,306-int(5*ease((t-14.8)/.4)) ,2,t)
    cu=ImageDraw.Draw(im)
    # foxy escutando, em primeiro plano na esquerda
    foxy_at(im,38,402,1.3,flip=True,eye='on',tilt=int(2*math.sin(t*1.5)),lean=2)
    return vig(im,.5)
def sc4(t,lt,rewind=False):  # corredor com janela, Withered Chica 19.6–23.1
    fl=lightning(t,[20.3,22.0]); im=corr_view(380,dim=.8)
    window(im,t,60,150,fl=fl); im=flash(im,fl*.35)
    sh=int(2*math.sin(t*30)) if fl>0 or (t%1.5)<.3 else 0; look=int(seg(t,[(19.6,0),(20.8,-6),(21.4,0),(22.2,-6),(23.1,0)]))
    s=spr('wchica',arm=0,stain=True,tilt=look//2,lean=0,jaw=2); put(im,s,175+sh*0,392+int(1.2*math.sin(t*4)),1.5,rot=1.5*math.sin(t*28)*(1 if fl>0.2 else .2))
    shadow(im,175,392,70)
    foxy_at(im,35,404,1.3,flip=True,eye='on',lean=2)
    return vig(im,.55)
def sc5(t,lt):   # Freddy arruma o palco e come 23.1–26.4
    im=salao_view(270,dim=.9); d=ImageDraw.Draw(im)
    # palco com peça de cenário
    px=int(150+14*ease((t-23.6)/.6)) if t<24.6 else int(164-0)
    d.rectangle([px,225,px+26,258],fill=(150,110,60),outline=(60,40,20)); d.rectangle([px+8,212,px+18,225],fill=(190,60,60),outline=(60,20,20))
    ph=cl((t-24.7)/.7); arm=1 if 24.7<t<25.9 else 0
    ch=int(3*abs(math.sin((t-25.2)*10))) if 25.2<t<26.3 else 0
    d.rectangle([70,330,130,340],fill=(120,80,44),outline=(60,40,20)); cupcake(d,100,324,1,bitten=1 if t>25.3 else 0) if t<24.7 or t>=25.9 else None
    s=spr('tfreddy',arm=arm,jaw=ch,tilt=int(2*math.sin(t*2))); put(im,s,170,398+int(1.5*abs(math.sin(t*2))),1.45)
    if 24.7<=t<25.9:
        hx=lerp(140,170,ease((t-24.7)/.6)); hy=lerp(330,300,ease((t-24.7)/.6)); cupcake(d,int(hx),int(hy-15*0),1,bitten=1 if t>25.3 else 0)
    foxy_at(im,32,404,1.3,flip=True,eye='on',lean=2,tilt=-2)
    return vig(im,.5)
def beam(im,x,y,ang,length=190,spread=.26,col=(235,245,255),a=110):
    L=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(L)
    d.polygon([(x,y),(x+length*math.cos(ang-spread),y+length*math.sin(ang-spread)),(x+length*math.cos(ang+spread),y+length*math.sin(ang+spread))],fill=col+(a,)); im.alpha_composite(L)
def sc6(t,lt):   # lanternas 26.4–32.5
    im=salao_view(0,dim=.35)
    ls=t-26.4
    # BB varre o chão; Toy Bonnie aponta para a parede; cruzam
    a1=seg(t,[(26.4,.9),(28.6,.55),(30,.2),(32.5,.1)]) ; a2=seg(t,[(26.4,-.2),(28.6,-.5),(30,.2+0),(32.5,.3)])
    st1=int(math.sin(t*3)>0)-int(math.sin(t*3)<0)
    bx,tbx=58,214
    s=spr('bb',arms='hold',mouth='smile',balloon=False); bs=spr('tbonnie',arm=1,tilt=int(2*math.sin(t*2)))
    beam(im,bx+26,338,seg(t,[(26.4,.7),(28.5,.45),(30.2,.15),(32.5,.05)])+.15*math.sin(t*1.3),170); beam(im,tbx-26,322,math.pi-seg(t,[(26.4,.55),(28.5,.8),(30.2,.2),(32.5,.12)]),170)
    cross=cl((t-29.8)/.5)
    put(im,s,bx,396+int(2*abs(math.sin(t*2.3))),1.15,rot=2*math.sin(t*2.3)); put(im,bs,tbx,396+int(2*abs(math.sin(t*2.7+1))),1.15,flip=True,rot=2*math.sin(t*2.7))
    if 30.2<t<31.4:   # ambos se olham
        pass
    ImageDraw.Draw(im).ellipse([bx+22,333,bx+30,342],fill=(255,255,255)); ImageDraw.Draw(im).ellipse([tbx-30,317,tbx-22,326],fill=(255,255,255))
    foxy_at(im,-10,420,1.3,flip=True,eye='on',lean=2)
    return vig(im,.6)
def sc7(t,lt):   # Mangle observa a cozinha 32.5–37.5
    im=kitchen_bg(t); d=ImageDraw.Draw(im)
    # porta à direita
    d.rectangle([196,120,262,330],fill=(10,8,12),outline=(60,44,30),width=3)
    counter(im,20,170,330)
    s=spr('tchica',arm=int(2 if int(t*2)%2 else 0),tilt=int(3*math.sin(t*2.4)),mood='smile'); put(im,s,95,328,1.2,rot=1.5*math.sin(t*3))
    d=ImageDraw.Draw(im); d.ellipse([85,300,115,310],fill=(220,220,230),outline=(90,90,100))   # tigela
    m=spr('mangle',sway=int(3*math.sin(t*1.7)),jaw=0); 
    # cabeça inclinada acompanhando Toy Chica
    put(im,m,225,352,1.25,rot=-5+4*math.sin(t*1.2),flip=True)
    for i in range(3):   # fios que balançam
        x=232+i*3; d.line([(x,330),(x+int(6*math.sin(t*2+i)),352)],fill=(170,170,180))
    return vig(im,.55)
def sc8(t,lt):   # Foxy ouviu todos / precisa de pista 37.5–42.4
    im=corr_view(100,dim=.7); fl=lightning(t,[38.8])
    ph=t-37.5; tilt=int(seg(t,[(37.5,0),(39,-5),(40,3),(41,-4),(42.4,0)]))
    foxy_at(im,135,420,1.7,eye='on',tilt=tilt,lean=int(2*math.sin(t*.9)),jaw=int(6+2*math.sin(t*2)))
    return flash(vig(im,.6),fl*.3)
def icon_like(d,x,y,s=1):
    d.rounded_rectangle([x-22*s,y-22*s,x+22*s,y+22*s],6,fill=(40,60,160),outline=(255,255,255),width=2)
    d.polygon([(x-10*s,y-2*s),(x-3*s,y-2*s),(x+2*s,y-14*s),(x+8*s,y-8*s),(x+4*s,y-1*s),(x+13*s,y-1*s),(x+13*s,y+11*s),(x-10*s,y+11*s)],fill=(255,255,255))
def icon_sub(d,x,y,s=1):
    d.rounded_rectangle([x-30*s,y-18*s,x+30*s,y+18*s],6,fill=(210,30,40),outline=(255,255,255),width=2); d.polygon([(x-6*s,y-8*s),(x-6*s,y+8*s),(x+9*s,y)],fill=(255,255,255))
def sc9(t,lt):   # CTA 42.4–48.55
    im=salao_view(130,dim=.55); d=ImageDraw.Draw(im); lt=t-42.4
    foxy_at(im,70,415,1.6,flip=False,eye='on',tilt=int(2*math.sin(t*2)),hook=int(seg(t,[(42.4,1),(43.8,1),(44.2,0),(45.4,0),(46.4,0),(48.5,0)])))
    # ícones
    a1=ease((t-43.9)/.3); a2=ease((t-46.0)/.3)
    lx,ly=205,170; sx_,sy_=205,255
    # botão dourado heitorzinxp
    bw=ease((t-43.6)/.3)
    if bw>0:
        d.rounded_rectangle([150,70,262,96],8,fill=(250,200,40),outline=(150,100,10),width=2); d.rounded_rectangle([154,73,258,81],4,fill=(255,235,130)); 
        POST.append(('p','heitorzinxp',(206,84),13))
    if a1>0:
        pr=1.0-.12*(1 if 45.1<t<45.4 else 0)
        icon_like(d,lx,ly,1.25*a1*pr)
    if a2>0:
        pr=1.0-.12*(1 if 47.2<t<47.5 else 0)
        icon_sub(d,sx_,sy_,1.2*a2*pr)
    # braço livre aponta/clica: desenhado do ombro de Foxy até o ícone
    def arm_to(tx,ty,amt):
        sx0,sy0=108,262; px=lerp(sx0,tx,amt); py=lerp(sy0,ty,amt); mid=((sx0+px)/2,(sy0+py)/2+10)
        for col,w in (((20,12,10),9),((150,70,60),6),((200,120,100),2)): d.line([(sx0,sy0),mid,(px,py)],fill=col,width=w)
        d.ellipse([px-5,py-5,px+5,py+5],fill=(190,190,205),outline=(30,30,40))
    if 44.9<=t<46.0: arm_to(lx-18,ly+14,ease((t-44.9)/.3)*(1-ease((t-45.6)/.3)))
    if 47.0<=t<48.1: arm_to(sx_-22,sy_+10,ease((t-47.0)/.3)*(1-ease((t-47.7)/.3)))
    if 43.9<t<44.8: # aponta p/ baixo (comentários)
        pass
    if 43.9<t<44.9:
        for i in range(3): 
            yy=400+int(6*math.sin(t*8+i)); d.polygon([(190+i*14,yy-8),(204+i*14,yy-8),(197+i*14,yy+2)],fill=(255,230,70))
    return vig(im,.5)
def count_shot(t,which):   # 3: bandeja 2: Freddy 1: Withered
    if which==3: return sc3(14.6+((t*1)%4.0),0)
    if which==2: return sc5(23.1+((t*1)%3.0),0)
    return sc4(19.6+((t*1)%3.4),0)
def sc10(t,lt):   # contagem 48.55–52.0
    w=3 if t<49.62 else (2 if t<50.52 else 1); t0={3:48.58,2:49.64,1:50.54}[w]; im=count_shot(t-t0+.2,w); a=t-t0
    k=int(150*(1+.4*max(0,1-a/.12))); title(str(w),230,k,(255,214,64),14,1.)
    if a<.1: im=ImageChops.offset(im,3,0)
    if t>51.2: im=tint(im,(1-.3*ease((t-51.2)/.8),)*3)
    return im
def sc11(t,lt):   # Foxy volta a analisar 52.0–57.2
    im=corr_view(380,dim=.5); d=ImageDraw.Draw(im); lt=t-52.0
    # três quadros pequenos no topo (revisão): bandeja, Freddy, Withered
    for i in range(3):
        a=ease((t-53.4-i*.5)/.3); x=30+i*80; 
        if a>0:
            d.rectangle([x,70,x+70,150],fill=(240,236,224),outline=(60,40,20),width=2); d.rectangle([x+4,74,x+66,146],fill=(20,16,22))
            f=[sc3,sc5,sc4][i](14.6+1.5 if i==0 else (24.2 if i==1 else 20.9),0).crop((20,120,250,420)).resize((62,72),NE); im.alpha_composite(f,(x+4,74)) if False else None
            fr=[sc3(15.5,0),sc5(24.2,0),sc4(21.0,0)][i].crop((0,120,270,420)).resize((62,72),NE); im.alpha_composite(fr,(x+4,74))
    eye_x=seg(t,[(52,0),(54.5,0),(55.1,-1),(56.3,1),(57.2,0)])
    foxy_at(im,135,420,1.7,eye='on',tilt=int(seg(t,[(52,0),(53.6,-4),(55,4),(56.4,-3),(57.2,0)])),jaw=int(6+2*math.sin(t*3)))
    if 55.64<t<56.1: d=ImageDraw.Draw(im); d.polygon([(130,40),(140,40),(137,64),(133,64)],fill=(255,230,70)); d.ellipse([132,68,138,74],fill=(255,230,70))
    return vig(im,.6)
def rewind_fx(im,t,k):
    a=np.array(im).astype(float); rr=np.random.RandomState(int(t*24)%97)
    for y in range(0,H,3): a[y,:,:3]*=.78
    sh=rr.randint(-6,6); im=Image.fromarray(a.clip(0,255).astype('uint8')); return ImageChops.offset(im,int(sh*k),0)
def sc12(t,lt):   # replay dos depoimentos 57.2–66.9
    if t<60.6: im=sc3(14.6+(t-57.24)*.9+.8,0); im=rewind_fx(im,t,1 if t<57.7 else 0)
    elif t<63.5:  im=sc5(23.1+(t-61.38)*.9+.2 if t>61.2 else 25.0,0); im=rewind_fx(im,t,1 if t<61.7 else 0)
    else:
        sl=1 if t<64 else (.5 if t<65 else .2); im=sc4(19.9+ (t-63.88)*sl,0); im=rewind_fx(im,t,1 if t<64.2 else 0)
    if t>=64.5: im=zoom(im,lerp(1,1.35,ease((t-64.5)/2.4)),175,300)
    return im
def sc13(t,lt):   # Foxy nota a mancha 66.9–73.4
    if t<69.6:
        im=corr_view(100,dim=.6); d=ImageDraw.Draw(im)
        wc=sc4(21.0,0)
        # painel com os suspeitos, Foxy observa
        fx=lerp(100,70,ease((t-66.9)/1.5))
        foxy_at(im,70,420,1.55,flip=False,eye='on',tilt=int(seg(t,[(66.9,0),(68,-5),(69,3),(69.6,0)])),lean=2)
        st=spr('wchica',arm=0,stain=True,jaw=2); put(im,st,200,410,1.25,rot=1.2*math.sin(t*3))
        if 69.38<=t<69.6: im=ImageChops.offset(im,2,0)
        return vig(im,.55)
    # close do rosto da Withered Chica (mesmo enquadramento do depoimento, aproxima)
    q=ease((t-69.6)/1.6); im=sc4(21.0,0); z=lerp(1,4.0,q); cx=lerp(135,176,q); cy=lerp(240,180,q)
    im=zoom(im,z,cx,cy)
    return im
def sc14(t,lt):  # flashback na cozinha 73.4–83.1
    im=kitchen_bg(t); counter(im,100,270,300); d=ImageDraw.Draw(im); lt=t-73.4
    tc_x=seg(t,[(73.4,185),(75.0,185),(76.0,330)])   # Toy Chica sai
    if tc_x<300: put(im,spr('tchica',arm=0,tilt=int(2*math.sin(t*2))),tc_x,300,1.4)
    counter(im,100,270,300)
    has2=t<76.7; tray(im,160,296,2 if t<76.7 else 1,t)
    wx=seg(t,[(73.4,-60),(75.2,-60),(76.2,95),(81,95),(83.1,95)])
    wf=int(seg(t,[(73.4,0),(75.6,0)])) 
    look=0
    if 76.3<t<76.9: look=int(6*math.sin((t-76.3)*10))
    jaw=int(3+3*abs(math.sin((t-77.3)*9))) if 77.0<t<78.6 else 2
    tilt=look//2 if t<77 else int(2*math.sin(t*5))
    stain=t>=78.2
    s=spr('wchica',arm=5 if t<76.5 else 1,stain=stain,tilt=tilt,jaw=jaw,lean=int(seg(t,[(73.4,0),(76,6),(77,0)])))
    st=walk(t,2.2)[0] if t<76.2 else 0
    put(im,s,wx,300+int(walk(t)[1]) if t<76.2 else 300,1.45,flip=True)
    if 76.9<t<77.2: cupcake(d,int(wx+30),262,1)
    # tenta limpar o dente 79.2+
    if t>79.6: 
        y=int(300-150*1.45*0.0)
    if stain and t<83: POST.append(('x',))
    # texto-lembrança: nenhum
    return vig(tint(im,(.95,.9,1.0)),.55)
def sc15(t,lt):   # Freddy ocupado / Withered corre até a Cove 83.1–88.0
    if t<85.6:
        im=salao_view(270,dim=.9); d=ImageDraw.Draw(im); px=int(150+8*math.sin(t*5))
        d.rectangle([px,225,px+26,258],fill=(150,110,60),outline=(60,40,20)); put(im,spr('tfreddy',arm=int(int(t*3)%2)*3,tilt=int(3*math.sin(t*3))),170,398,1.45)
        wx=seg(t,[(83.1,-50),(84.5,40)]); st,bob=walk(t,3.4); put(im,spr('wchica',arm=0,stain=True,step=st,lean=10),wx,404+int(bob),1.0,flip=True,alpha=170)
        return vig(im,.5)
    im=corr_view(int(seg(t,[(85.6,0),(88.0,540)])),dim=.7); fl=lightning(t,[86.7])
    st,bob=walk(t,3.6); x=seg(t,[(85.6,40),(88.0,200)]); put(im,spr('wchica',arm=0,stain=True,step=st,lean=14,crouch=6),x,400+int(bob),1.5,flip=True)
    return flash(vig(im,.55),fl*.4)
def sc16(t,lt):  # roubo na Pirate Cove 88.0–97.1
    fl=lightning(t,[89.4,92.9,94.4]); im=cove_bg(t,curt=seg(t,[(88,.3),(97,.35)]),fl=fl*.8)
    rain(im,t,(0,0,270,330),30,5)
    th=lightning(t,[89.4,92.9,94.4]); tw=int(2*math.sin(t*40)) if th>.2 else 0
    # hook state
    sep=t>=94.14; rot=-7+ (2*math.sin(t*1.4))
    sl=lambda: None
    foxy_at(im,190+tw,306,1.15,rot=rot,eye='off',crouch=14,lean=-5,hook=0,hv=not sep)
    if not sep: pass
    shadow(im,190,306,70)
    wx=seg(t,[(88,-80),(90.0,-80),(91.0,60),(92.4,118),(94.2,118),(95.4,100),(96.2,-80),(97.1,-80)])
    crouch=int(seg(t,[(88,0),(90.3,0),(91.4,10),(94.6,10),(95.4,0)])); st,bob=walk(t,3.4) if (88<t<91 or t>95.3) else (0,0)
    head=int(seg(t,[(90.0,0),(90.5,-6),(91.2,6),(91.7,0),(92.4,0)])) 
    jaw=int(2+4*ease((t-92.5)/.3))*(t<94.2) if t>92.5 else 2
    wf=spr('wchica',arm=0,stain=True,step=st,lean=int(seg(t,[(90,0),(92.4,-8),(94,-14),(94.3,-4),(95.4,0)])),crouch=crouch,jaw=jaw,tilt=head)
    put(im,wf,wx+0,306+ int(bob),1.15,flip=False if wx>205 else False)
    # gancho: preso -> puxado -> no bico
    hx0,hy0=153,243
    bx,by=wx+6,306-(188-48)*1.15
    if t>=94.14:
        a=ease((t-94.14)/.4); hxx=lerp(hx0,bx,a); hyy=lerp(hy0,by,a)-4*math.sin(a*3.14)
        if t>=95.4: hxx,hyy=bx,by
        im.alpha_composite(hook_img().resize((48,64),NE),(int(hxx-26),int(hyy-52)))
    return vig(flash(im,fl*.0),.55)
