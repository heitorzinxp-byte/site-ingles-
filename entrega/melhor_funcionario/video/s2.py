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
def soda_arc(im,a,b,u,n=24):
    """jato contínuo e grosso de refrigerante, em arco, da boca do copo até o rosto (guia 12)"""
    d=ImageDraw.Draw(im); pts=[]
    for i in range(n+1):
        s=i/n
        if s>u: break
        pts.append((lerp(a[0],b[0],s),lerp(a[1],b[1],s)-math.sin(s*math.pi)*30))
    if len(pts)>1:
        d.line(pts,fill=(110,44,12),width=7,joint='curve'); d.line(pts,fill=(170,70,20),width=5,joint='curve'); d.line(pts,fill=(215,120,50),width=2,joint='curve')
def reach(im,hand,tgt,col=(228,214,96),dk=(120,100,30),w=7):
    """antebraço que prolonga a mão do sprite até o objeto (pano, boné, prato): peça única ligada à mão"""
    d=ImageDraw.Draw(im); mx=(hand[0]+tgt[0])/2; my=(hand[1]+tgt[1])/2+3
    for c,ww in ((dk,w+2),(col,w)): d.line([hand[0],hand[1],mx,my,tgt[0],tgt[1]],fill=c,width=ww,joint='curve')
    d.ellipse([tgt[0]-w/2-1,tgt[1]-w/2-1,tgt[0]+w/2+1,tgt[1]+w/2+1],fill=col,outline=dk)
FYX=380; FYC=373          # pés do Foxy e da Chica no chão (xadrez) — guia 20
CHEEK=(KX+10,KY-55)
def cap_prop(dd,cx,cy):
    dd.pieslice([cx-9,cy-5,cx+9,cy+9],180,360,fill=CAPG[1],outline=CAPG[0]); dd.polygon([(cx,cy+2),(cx+14,cy+3),(cx+14,cy+6),(cx,cy+5)],fill=CAPG[0])
@functools.lru_cache(maxsize=4)
def chica_one():
    """Chica com UM braço erguido (esquerdo da tela) e o outro abaixado: reaproveita os dois braços do próprio sprite"""
    a2_=spr('chica',arm=2).copy(); a0=spr('chica',arm=0); a2_.paste(a0.crop((98,0,140,200)),(98,0)); return a2_
def chica_col():
    a=np.array(spr('chica',arm=0)); reg=a[80:110,104:120]; m=reg[...,3]>0; return tuple(int(v) for v in np.median(reg[m][:,:3],axis=0))
def mesa(t):
    im=sal().copy(); board2(im,5)
    if 13.5<=t<34.5:                                                   # chapéu de festa da mesa do fundo some atrás da cabeça da Chica (guia 18)
        dd0=ImageDraw.Draw(im); wl=im.getpixel((186,222)); tb=im.getpixel((186,238)); dd0.rectangle([194,217,211,229],fill=wl); dd0.rectangle([194,230,211,238],fill=tb)
    wv=[]; ops=[]; A=lambda fy,fn:ops.append((fy,fn)); front=[]; F=lambda fy,fn:front.append((fy,fn))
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
        n=4 if t<24.4 else 5; blink=1 if t>=24.4 else 0
        kw.update(cap=False,hair=1,mouth=(4 if t>=24.6 else 0),eyes=(1 if t>=24.2 else 0),tears=(1 if t>=25.2 else 0))
        if t<24.4: n=4
    elif t<29.0:
        n=5 if t<27.0 else 3; kw.update(cap=t>=28.3,hair=0 if t>=28.3 else 1,mouth=4 if t<26.7 else 0,eyes=1 if t<27.0 else 0,tears=1 if t<27.4 else 0)
        blink=1 if t<27.0 else 0
        if 26.6<=t<27.0: n=5
    elif t<32.5:
        n=3 if t<29.4 else (2 if t<32.0 else 1); kw.update(mouth=0,eyes=0,cap=True,arms=(2 if 29.6<=t<31.8 else 0))
    else:
        n=1 if t<33.2 else 0; kw.update(mouth=(2 if t<33.0 else 1),eyes=3 if t>=33.6 else 0,cap=True)
    if t>=32.0: n=1 if t<33.2 else 0
    MS['n']=n; MS['blink']=blink
    kx,ky=KX,KY
    if t>=33.9:
        u=(t-33.9)/.6; kx=KX+u*150; ky=KY-abs(math.sin(u*9))*14; kw.update(mouth=1,eyes=3,arms=1 if int(t*10)%2 else 0)
    A(KY-5,lambda:kidd(im,kx,ky,1.0,v=0,**kw))
    def fWet():
        if 24.82<=t<27.95:
            d=ImageDraw.Draw(im); nw=int(cl((t-26.7)/1.2)*3.2); nd=max(0,7-nw*3)
            for i in range(nd):
                yy=ky-72+(i*7+int((t-24.9)*14))%40; d.line([kx-9+i*3,yy,kx-9+i*3,yy+4],fill=(150,60,16),width=1)
            if nd>0: sodadrop(im,kx-6,ky-60+((t*30)%30),1.2)
        if 24.78<=t<24.9:                                             # respingo no rosto
            d=ImageDraw.Draw(im)
            for a_ in range(6): d.ellipse([kx-4+math.cos(a_)*(t-24.78)*120,ky-58+math.sin(a_)*(t-24.78)*120-2,kx-1+math.cos(a_)*(t-24.78)*120,ky-58+math.sin(a_)*(t-24.78)*120+1],fill=(170,70,20))
    A(KY-4,fWet)
    table_over(im)
    d=ImageDraw.Draw(im)
    if t<33.9:
        if kw.get('arms',0)==0:                                       # manga laranja descendo do ombro, antebraço reto e UMA mão apoiada na mesa (guia 09)
            for sx in ((-1,) if 32.5<=t<34.4 else (-1,1)):
                d.line([kx+sx*10,ky-44,kx+sx*17,245],fill=SH[1],width=6); d.ellipse([kx+sx*17-4,241,kx+sx*17+4,249],fill=SK,outline=(150,100,70))
        if t<31.7 and not (29.0<=t) : pass
    d=None
    # ---- boné
    dd=ImageDraw.Draw(im)
    if 19.6<=t<21.4:
        u=(t-19.6)/1.8; cap_prop(dd,lerp(kx,183,u),lerp(ky-62,254,u)-math.sin(u*math.pi)*60)
    elif 21.4<=t<28.0: cap_prop(dd,183,254)
    # ---- Freddy no escuro (14.5–19.05)
    fl=None
    if 14.5<=t<19.05:
        u=cl((t-14.5)/.6); x=135; fy=436; rot=0
        if t>=18.66: v=ease((t-18.66)/.38); x=lerp(135,345,v); rot=14*v
        fl=Image.new('RGBA',(W,H),(0,0,0,0))
        draw(fl,'freddy',x,fy,.9,lean=int(6*u),crouch=int(8*u),jaw=(3 if t<17.8 else 0),tilt=-3,rot=rot,badge=(t>=18.4))
        MS['fx']=(x,fy)
    # ---- Bonnie (18.4–23.8)
    if 18.4<=t<23.9:
        s=.62; fy=262; x=118; rot=0; lean=3
        if t<18.9:
            u=ease(cl((t-18.4)/.2)); x=lerp(-40,92,u); fy=436; s=.9; lean=8       # entra de ombro; encosta no Freddy e segura 2 quadros
        elif t<19.5:
            u=(t-18.9)/.6; x=lerp(92,118,u); fy=lerp(436,262,u)-math.sin(u*math.pi)*110; s=lerp(.9,.62,u)
        elif t>=23.5:                                                     # fisgada pelo gancho do Foxy, deitada, arrastada para a esquerda
            u=cl((t-23.5)/.3); fx_=lerp(340,-70,(t-23.3)/.45); x=min(118,fx_+16); rot=-78*ease(cl((t-23.5)/.12)); fy=262-6*math.sin(u*3)
        bx,by,bs,brot,bl=x,fy,s,rot,lean
        def fB():
            draw(im,'bonnie',bx,by,bs,arm=1,lean=bl,rot=brot)
            if brot==0:
                ox,oy,sp=pos('bonnie',bx,by,bs,arm=1,lean=bl); wob=math.sin(t*45)*5 if 19.5<=t<23.0 else 0
                guitar(im,ox+72*bs,oy+108*bs,14+wob,1.15*bs/.72); hand_paste(im,sp,ox,oy,bs,[(38,80,62,104),(84,80,108,104)])
                if 19.5<=t<20.4: wv.append((ox,oy,bs))                    # ondas desenhadas por cima do menino (guia 10)
        (F if t<19.5 else A)(by,fB)
    def waves():
        for ox,oy,bs in wv:
            dd=ImageDraw.Draw(im); gx0,gy0=ox+92*bs,oy+104*bs; th=math.degrees(math.atan2((KY-60)-gy0,KX-gx0))
            for k in range(3):
                r=((t-19.5)*70+k*14)%46+8; dd.arc([gx0-r,gy0-r,gx0+r,gy0+r],th-32,th+32,fill=(255,255,255),width=3)
    F(900,waves)
    # ---- Foxy
    if 23.3<=t<26.6:
        rot=0; st=0; flipf=True; run=False
        if t<23.75: fx=lerp(340,-70,(t-23.3)/.45); fy=FYX; flipf=False; run=True; st=(int(t*14)%2)*2-1
        elif t<23.85: fx=-90; fy=FYX
        elif t<24.3: fx=lerp(-70,205,ease((t-23.85)/.45)); fy=FYX; st=(int(t*14)%2)*2-1
        elif t<26.1: fx=205; fy=FYX
        else: u=cl((t-26.1)/.27); fx=lerp(205,-70,ease(u)); fy=FYX; rot=-16*math.sin(min(1,u)*math.pi) if u<1 else 0
        flipf=flipf and t>=23.85
        def fX():
            if run and not flipf: draw(im,'foxy',fx,fy,.7,run=True,lean=14,step=st,crouch=5)
            else: draw(im,'foxy',fx,fy,.7,flip=flipf,hook=1,step=st,rot=-rot if rot else 0)
            if t>=23.85 and not rot:
                ox,oy,sp=pos('foxy',fx,fy,.7,flip=True,hook=1)
                cx,cy=Hp('foxy',ox,oy,.7,(103,126),True); tl=0
                if t>=24.5: tl=70*ease(cl((t-24.5)/.2))
                cup2(im,cx,cy-9,1.15,tilt=tl); hand_paste(im,sp,ox,oy,.7,[(95,118,114,136)],flip=True)
                if 24.6<=t<24.84: soda_arc(im,(cx-6,cy-14),(kx+2,ky-52),cl((t-24.6)/.18))
        F(fy-(10 if t>=26.1 else 0),fX)
    # ---- Chica
    if 25.7<=t<34.6:
        cxx=200; cfy=FYC; s=.74; arm=2; fl_=False
        if t<26.0: cxx=lerp(340,230,ease((t-25.7)/.3)); arm=0; fl_=True
        elif t<26.5: cxx=lerp(230,200,ease((t-26.0)/.5)); arm=0
        if 32.0<=t: cxx=lerp(205,340,cl((t-32.2)/.7)); arm=0
        elif 29.0<=t: cxx=205; arm=1
        elif 28.6<=t: arm=0
        sqc=1+.05*math.sin(t*25) if 30.0<=t<32.0 else 1.0
        wip=26.6<=t<28.0; cap_=28.0<=t<28.55
        def fC():
            draw(im,'chica',cxx,cfy,s,arm=arm,sq=sqc,flip=fl_,**(dict(_sp=chica_one()) if (arm==2 and 26.5<=t<28.6) else {}))
            ox,oy,sp=pos('chica',cxx,cfy,s,arm=arm)
            hl=Hp('chica',ox,oy,s,(36,62)); 
            if wip and arm==2:                                           # pano na mão estendida até a bochecha; três esfregadas
                w_=math.sin((t-26.6)*17)*5; tg=(CHEEK[0]+w_,CHEEK[1]+3); reach(im,hl,tg,col=chica_col(),dk=(14,10,6),w=9); dd=ImageDraw.Draw(im); dd.rectangle([tg[0]-8,tg[1]-6,tg[0]+7,tg[1]+6],fill=(245,245,250),outline=(150,150,165))
            if cap_ and arm in (0,2):                                    # mão pega o boné na mesa, leva à cabeça (mesmo boné, tamanho final)
                u=ease(cl((t-28.0)/.35)); hl2=Hp('chica',ox,oy,s,(36,62)); tg=((lerp(183,192,u/.5) if u<.5 else lerp(192,kx,(u-.5)/.5)),(lerp(254,ky-100,u/.5) if u<.5 else lerp(ky-100,ky-84,(u-.5)/.5)))
                reach(im,hl2,(tg[0],tg[1]+4),col=chica_col(),dk=(14,10,6),w=9); dd=ImageDraw.Draw(im); cap_prop(dd,tg[0],tg[1])
            if 29.0<=t<31.55:                                            # prato nas duas mãos; vai e volta 2x; um prato só
                plx,ply=pl_pos(t,cxx,cfy,s,ox,oy); 
                lh=Hp('chica',ox,oy,s,(52,92)); rh=Hp('chica',ox,oy,s,(96,92))
                if plx<cxx-12: reach(im,lh,(plx-9,ply)); reach(im,rh,(plx+9,ply))
                plate(im,plx,ply,1.1,pizza=1.0); hand_paste(im,sp,ox,oy,s,[(42,82,66,104),(78,82,102,104)]) if plx>=cxx-12 else None
            if 31.6<=t<32.2:                                             # uma lágrima
                ex=ox+60*s; ey=oy+40*s; dd=ImageDraw.Draw(im); dd.polygon([(ex,ey),(ex+1.5,ey+3),(ex,ey+5),(ex-1.5,ey+3)],fill=(140,200,255))
        F(cfy,fC)
    def plz():
        pass
    # ---- prato na mesa (mesmo prato/pizza, k=1.1) + o menino come (guia 23/24)
    if 31.95<=t<34.5:
        def fP():
            ate=t>=32.5
            plate(im,kx if t<33.9 else KX,266,1.1,pizza=0 if ate else 1.0)
            if 32.5<=t<34.4:
                if t<32.9: u=ease((t-32.5)/.4); px_,py_=lerp(kx,kx+3,u),lerp(260,ky-48,u); pizza_slice(im,px_,py_,.935)
                elif t<33.1: px_,py_=kx+3,ky-48; pizza_slice(im,px_,py_,.935)
                else:
                    u=ease(cl((t-33.1)/.3)); px_,py_=lerp(kx+3,kx+16,u),lerp(ky-48,ky-36,u); pizza_bitten(im,px_,py_,.935)
                dh=ImageDraw.Draw(im); dh.line([kx+10,ky-44,px_+1,py_+11],fill=SH[1],width=6); dh.ellipse([px_-3,py_+8,px_+5,py_+16],fill=SK,outline=(150,100,70))      # uma mão segura a fatia pela borda (guia 19)
        F(266,fP)
    for fy_,fn in sorted(ops,key=lambda o:o[0]): fn()
    for fy_,fn in sorted(front,key=lambda o:o[0]): fn()
    if fl is not None:
        if t<18.4:
            im.alpha_composite(fl); a=np.array(fl).astype(int); m=((a[...,3]>0)&(a[...,:3].min(-1)>215)).astype(float); m[int(436-188*.9+75*.9+4):]=0
            m=np.array(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))).astype(float)/255
            if int(t*6)%4==3: m=m*0
            im=dark(im,m)
        else: im.alpha_composite(fl)
    return im
def pl_pos(t,cx,cy,s,ox,oy):
    """posição única do prato: peito -> estendido -> vai e volta 3x -> entregue na mesa do menino"""
    cxn=ox+70*s; cyn=oy+96*s
    if t<29.4: return cxn,cyn
    if t<29.8: u=ease((t-29.4)/.4); return lerp(cxn,KX+22,u),lerp(cyn,270,u)
    if t<31.5:
        u=(t-29.8)/1.7; hp=abs(math.sin(u*2*math.pi)); return lerp(cxn,KX+22,hp),lerp(cyn,270,hp)
    u=ease(cl((t-31.5)/.3)); return lerp(KX+40,KX,u),270-0*u
