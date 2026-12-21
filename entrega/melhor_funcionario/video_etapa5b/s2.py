from s1 import *
KX,KY=165,283           # menino sentado atrás da mesa (pés em KY; a mesa cobre da cintura para baixo)
MS={}                   # estado exportado p/ HUD (medidor)
def kid_arm(im,sh,el,ha):
    """braço do menino: manga laranja curta no ombro, antebraço de pele reto até UMA mão (guias 09/18)"""
    d=ImageDraw.Draw(im); m=(sh[0]+(el[0]-sh[0])*.45,sh[1]+(el[1]-sh[1])*.45)
    d.line([sh,m],fill=SH[0],width=8); d.line([sh,m],fill=SH[1],width=6)
    d.line([m,el,ha],fill=(150,100,70),width=6,joint='curve'); d.line([m,el,ha],fill=SK,width=4,joint='curve')
    d.ellipse([ha[0]-4,ha[1]-4,ha[0]+4,ha[1]+4],fill=SK,outline=(150,100,70))
def table_over(im):
    b=sal(); im.alpha_composite(b.crop((60,246,210,318)),(60,246))
def dark(im,mask=None,k=.10):
    a=np.array(im).astype(float); base=a.copy(); a[...,:3]*=k
    if mask is not None:
        m=mask[...,None]; a[...,:3]=a[...,:3]*(1-m)+base[...,:3]*m
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGBA')
def soda_arc(im,a,b,u,n=60):
    """jato marrom liso saindo da boca do copo em curva até o rosto: fino na saída, mais largo na ponta, com gotas soltas (guia 13)"""
    d=ImageDraw.Draw(im); pts=[]
    for i in range(n+1):
        s_=i/n
        if s_>u: break
        if s_<u-.38: continue          # só o trecho da frente: um esguicho em voo, não uma corda
        pts.append((lerp(a[0],b[0],s_),lerp(a[1],b[1],s_)-4*s_*(1-s_)*(14+max(0,a[1]-b[1])*.18),s_))
    for x,y,s_ in pts:
        r=.8+1.4*s_; d.ellipse([x-r-1,y-r-1,x+r+1,y+r+1],fill=(100,40,10))
    for x,y,s_ in pts:
        r=.8+1.4*s_; d.ellipse([x-r,y-r,x+r,y+r],fill=(150,66,18))
    for x,y,s_ in pts[::3]: d.ellipse([x-1.2,y-1.6,x+.2,y-.2],fill=(205,110,44))
    if pts and u>.25:
        x,y,_=pts[-1]; rs=random.Random(5)
        for i in range(6):
            ang=rs.uniform(0,6.28); rr=rs.uniform(5,11)*min(1,u*1.2); gx=x+math.cos(ang)*rr; gy=y+math.sin(ang)*rr-2
            d.ellipse([gx-1.2,gy-1.2,gx+1.2,gy+1.2],fill=(150,66,18))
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
        n=5 if t<27.0 else 3; kw.update(cap=t>=28.167,hair=0 if t>=28.167 else 1,mouth=4 if t<26.7 else 0,eyes=1 if t<27.0 else 0,tears=1 if t<27.4 else 0)
        blink=1 if t<27.0 else 0
        if 26.6<=t<27.0: n=5
    elif t<32.5:
        n=3 if t<29.4 else (2 if t<32.0 else 1); kw.update(mouth=0,eyes=0,cap=True,arms=(2 if 29.6<=t<31.8 else 0))
    else:
        n=1 if t<33.2 else 0; kw.update(mouth=(2 if t<33.0 else 1),eyes=3 if t>=33.6 else 0,cap=True)
    if t>=32.0: n=1 if t<33.2 else 0
    MS['n']=n; MS['blink']=blink
    kx,ky=KX,KY
    if 24.78<=t<24.9: kx=KX+(2 if int((t-24.78)*30)%2 else -2)                  # tremor de 4 quadros no respingo
    if t>=33.9:
        u=(t-33.9)/.6; kx=KX+u*150; ky=KY-abs(math.sin(u*9))*14; kw.update(mouth=1,eyes=3,arms=1 if int(t*10)%2 else 0)
    A(KY-5,lambda:kidd(im,kx,ky,1.0,v=0,**kw))
    def fWet():
        d=ImageDraw.Draw(im); fxc,fyc=kx-1,ky-56                                  # centro do rosto do menino
        if 24.78<=t<24.9:                                                     # respingo de 3 quadros (pequeno -> medio -> grande), 8 gotas abrindo em volta
            fr=min(2,int((t-24.78)/.04)); r=(5,9,13)[fr]; rr=(9,15,22)[fr]
            d.ellipse([fxc-r,fyc-r*.8,fxc+r,fyc+r*.8],fill=(120,52,14),outline=(70,28,8))
            for k in range(8):
                ang=k*math.pi/4+.3; px=fxc+math.cos(ang)*rr; py=fyc+math.sin(ang)*rr*.9
                d.ellipse([px-2,py-2,px+2,py+2],fill=(150,66,18))
        if 24.9<=t<27.95:                                                     # so manchas e gotas escorrendo
            fade=1-cl((t-26.9)/1.0)
            if fade>0:
                for (dx,dy,r) in ((-7,-4,4),(5,-7,3),(0,3,5),(-3,-10,3)): d.ellipse([fxc+dx-r,fyc+dy-r*.8,fxc+dx+r,fyc+dy+r*.8],fill=(130,58,16),outline=(90,40,10))
                for i in range(3):
                    u=((t-24.9)*0.55+i*.33)%1.0; yy=fyc-4+u*26*(1-.6*i/3); xx=fxc-7+i*7
                    d.line([xx,fyc-4+0,xx,yy],fill=(130,58,16),width=1); d.ellipse([xx-1.5,yy-1.5,xx+1.5,yy+2],fill=(150,66,18))
    A(KY-4,fWet)
    table_over(im)
    d=ImageDraw.Draw(im)
    if t<33.9:
        if kw.get('arms',0)==0:                                       # uma manga curta, antebraço reto e UMA mão apoiada na mesa (guia 09)
            for sx in ((-1,) if 32.5<=t<34.4 else (-1,1)):
                kid_arm(im,(kx+sx*10,ky-44),(kx+sx*15,ky-38),(kx+sx*19,247))
        if t<31.7 and not (29.0<=t) : pass
    d=None
    # ---- boné
    dd=ImageDraw.Draw(im)
    if 19.6<=t<21.4:
        u=(t-19.6)/1.8; cap_prop(dd,lerp(kx,183,u),lerp(ky-62,254,u)-math.sin(u*math.pi)*60)
    elif 21.4<=t<27.9: cap_prop(dd,183,254)
    # ---- Freddy no escuro (14.5–19.05)
    fl=None
    if 14.5<=t<19.05:
        u=cl((t-14.5)/.6); x=135; fy=436; rot=0
        if t>=18.66: v=ease((t-18.66)/.38); x=lerp(135,345,v); rot=14*v
        fl=Image.new('RGBA',(W,H),(0,0,0,0))
        import r1 as _r1, mouth as _mo
        _orig=_r1.VISF; _kw=dict(lean=int(6*u),crouch=int(8*u),jaw=0,tilt=-3)
        _fz=lambda w,tt:(lambda v:('m',0) if (not v or (v[0]!='m' and not v[1])) else v)(_orig(w,tt)); _r1.VISF=_fz                      # a boca do escuro e SEMPRE a mesma: abre e fecha com a fala (labios fechados quando cala)
        try: draw(fl,'freddy',x,fy,.9,rot=rot,badge=(t>=18.4),**_kw)
        finally: _r1.VISF=_orig
        # mascara da boca = o que o desenho da boca muda no MESMO sprite sem boca (mesma batida/rotacao), menos o enchimento cor de pele
        _fill=_mo.CAV['freddy'][4][:3]
        _fm=Image.new('RGBA',(W,H),(0,0,0,0)); _om=_r1.open_mouth; _r1.VISF=_fz; _r1.open_mouth=lambda sp,w,lv:sp
        try: draw(_fm,'freddy',x,fy,.9,rot=rot,badge=(t>=18.4),**_kw)
        finally: _r1.VISF=_orig; _r1.open_mouth=_om
        _A=np.array(fl).astype(int); _d=np.abs(_A-np.array(_fm).astype(int)).sum(-1)>0
        _skin=(np.abs(_A[...,:3]-np.array(_fill)).sum(-1)<=6)
        MOUTHM=(_d&(_A[...,3]>0)&~_skin).astype(float)
        _ys=int(436-188*.9+50*.9); MOUTHM[:_ys]=0
        MS['fx']=(x,fy); MS['mm']=MOUTHM
    # ---- Bonnie (18.4–23.8)
    if 18.4<=t<23.6:
        s=.62; fy=262; x=118; rot=0; lean=3
        if t<18.9:
            u=ease(cl((t-18.4)/.2)); x=lerp(-40,92,u); fy=436; s=.9; lean=8       # entra de ombro; encosta no Freddy e segura 2 quadros
        elif t<19.5:
            u=(t-18.9)/.6; x=lerp(92,118,u); fy=lerp(436,262,u)-math.sin(u*math.pi)*110; s=lerp(.9,.62,u)
        elif t>=23.4:                                                     # fisgada pelo gancho do Foxy (borrao vermelho em 5 quadros), deitada, levada para a esquerda
            u=cl((t-23.4)/.17); fx_=lerp(340,-70,(t-23.4)/.17); x=min(118,fx_+16); rot=-78*ease(cl((t-23.45)/.07)); fy=262-6*math.sin(u*3)
        bx,by,bs,brot,bl=x,fy,s,rot,lean
        def fB():
            draw(im,'bonnie',bx,by,bs,arm=1,lean=bl,rot=brot)
            if brot==0:
                ox,oy,sp=pos('bonnie',bx,by,bs,arm=1,lean=bl); wob=math.sin(t*45)*5 if 19.5<=t<23.0 else 0
                guitar(im,ox+72*bs,oy+108*bs,14+wob,1.15*bs/.72); hand_paste(im,sp,ox,oy,bs,[(38,80,62,104),(84,80,108,104)])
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
        if t<23.4: fx=340; fy=FYX; flipf=False; run=True                     # fora da tela, a direita, com a camera parada no menino
        elif t<23.57: fx=lerp(340,-70,(t-23.4)/.17); fy=FYX; flipf=False; run=True; st=(int(t*14)%2)*2-1     # borrao vermelho cruza em 5 quadros
        elif t<26.1: fx=205; fy=FYX                                         # corte seco: Foxy ja parado, cara a cara com o menino
        elif t<26.1: fx=205; fy=FYX
        else: u=cl((t-26.1)/.27); fx=lerp(205,-70,ease(u)); fy=FYX; rot=-16*math.sin(min(1,u)*math.pi) if u<1 else 0
        flipf=flipf and t>=23.57
        def fX():
            hf=(103,126)                                                      # mão livre em repouso (coords do sprite sem espelhar)
            if 24.25<=t<24.55: u=ease((t-24.25)/.3); hf=(lerp(103,112,u),lerp(126,80,u))
            elif 24.55<=t<24.95: hf=(112,80)
            elif 24.95<=t<25.3: u=ease((t-24.95)/.35); hf=(lerp(112,103,u),lerp(80,126,u))
            if run and not flipf:
                for _g,_al in ((70,60),(40,110),(18,170)): draw(im,'foxy',fx+_g,fy,.7,run=True,lean=14,step=st,crouch=5,alpha=_al)     # rastro de movimento
                draw(im,'foxy',fx,fy,.7,run=True,lean=14,step=st,crouch=5)
            else: draw(im,'foxy',fx,fy,.7,flip=flipf,hook=1,step=st,rot=-rot if rot else 0,handsf=hf if t>=23.57 else None)
            if t>=23.57 and not rot:
                ox,oy,sp=pos('foxy',fx,fy,.7,flip=True,hook=1,handsf=hf)
                cx,cy=Hp('foxy',ox,oy,.7,hf,True); tl=0
                if t>=24.5: tl=70*ease(cl((t-24.5)/.2))
                if t>=25.1: tl=70*(1-ease(cl((t-25.1)/.2)))
                cup2(im,cx,cy-6,1.15,tilt=tl); hand_paste(im,sp,ox,oy,.7,[(int(hf[0])-9,int(hf[1])-3,int(hf[0])+9,int(hf[1])+9)],flip=True)
        F(fy-(10 if t>=26.1 else 0),fX)
    # ---- Chica (guias 14–17): ela chega perto da mesa e usa os dois braços do próprio sprite (ombro-cotovelo-mão)
    if 25.7<=t<34.6:
        s_c=.74; cxx=212; cfy=FYC
        if t<26.1: cxx=lerp(340,246,ease((t-25.7)/.4))                         # entra correndo 12 quadros ANTES do arremesso
        elif t<26.8: cxx=lerp(246,212,ease((t-26.1)/.7)); cfy=lerp(FYC,332,ease(cl((t-26.4)/.4)))
        else: cfy=332
        if 32.0<=t: cxx=lerp(212,340,cl((t-32.2)/.7)); cfy=lerp(332,FYC,cl((t-32.0)/.5))
        sqc=1+.05*math.sin(t*25) if 30.0<=t<32.0 else 1.0
        wip=26.8<=t<27.9; cap_=27.9<=t<28.55; plate_on=28.85<=t<31.55
        def fC():
            ox,oy,_sp=pos('chica',cxx,cfy,s_c)
            S2=lambda p:((p[0]-ox)/s_c,(p[1]-oy)/s_c)                    # tela -> coordenadas do sprite
            rest=(106,126); lh=(34,126); rh=rest; cloth=None; capp=None; plx=ply=None
            if wip:
                w_=math.sin((t-26.8)*19)*4; tgt=(CHEEK[0]+w_*.8,CHEEK[1]+14+abs(w_)*.4); lh=S2(tgt); cloth=tgt         # mão esquerda esfrega a bochecha 3x com o pano
            if cap_:                                                            # 3 poses fixas de 4 quadros; a mao fica SEMPRE dentro do sprite (alcance real) e o bone nasce da mao (etapa 5, corr. 02)
                if t<28.033: tgt=(183,254); lh=S2(tgt); capp=tgt                  # pose 1: mao fechada sobre o bone na mesa
                elif t<28.167: tgt=(178,ky-92); lh=S2(tgt); capp=tgt              # pose 2: mao (redonda, dentro do sprite) levanta o bone ao lado da cabeca
                else: tgt=(kx,ky-98); lh=S2(tgt)                                  # pose 3: mao em cima da cabeca; o bone ja esta encaixado nele (so existe um)
            if plate_on:
                plx,ply=pl_pos(t,cxx,cfy,s_c,ox,oy); lh=S2((plx-10,ply+1)); rh=S2((plx+10,ply+1))
            draw(im,'chica',cxx,cfy,s_c,sq=sqc,hands=(lh,rh))
            dd=ImageDraw.Draw(im)
            if cloth: dd.rectangle([cloth[0]-6,cloth[1]-9,cloth[0]+6,cloth[1]+4],fill=(245,245,250),outline=(150,150,165)); dd.line([cloth[0]-5,cloth[1]-4,cloth[0]+5,cloth[1]-4],fill=(205,205,220))
            if capp:
                from chars_fnaf1 import _clamp as _cl_; _hx,_hy=_cl_((42,78),lh); _hx=min(max(_hx,10),130); capp=(ox+_hx*s_c-(3 if t<28.033 else 12),oy+_hy*s_c-(9 if t<28.033 else 3)); cap_prop(dd,capp[0],capp[1])
                hand_paste(im,spr('chica',hands=(lh,rh)),ox,oy,s_c,[(int(_hx)-9,int(_hy)-8,int(_hx)+10,int(_hy)+11)])      # dedos por cima: a mao segura o bone
            if 27.9<=t<28.55: dd.rectangle([170,257,185,261],fill=(245,245,250),outline=(150,150,165)); dd.line([172,259,183,259],fill=(205,205,220))   # pano largado na mesa (nao some no ar)
            if plate_on:
                plate(im,plx,ply,1.1,pizza=1.0)
                hand_paste(im,spr('chica',hands=(lh,rh)),ox,oy,s_c,[(int(lh[0])-8,int(lh[1])-7,int(lh[0])+8,int(lh[1])+8),(int(rh[0])-8,int(rh[1])-7,int(rh[0])+8,int(rh[1])+8)])
            if 31.6<=t<32.2:                                             # uma lágrima
                ex=ox+60*s_c; ey=oy+40*s_c; dd.polygon([(ex,ey),(ex+1.5,ey+3),(ex,ey+5),(ex-1.5,ey+3)],fill=(140,200,255))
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
                kid_arm(im,(kx+10,ky-44),(kx+24,ky-34-max(0,(260-py_))*.3),(px_+1,py_+11))      # o braço que já existe sobe dobrado e leva a fatia até a boca (guia 18)
        F(266,fP)
    for fy_,fn in sorted(ops,key=lambda o:o[0]): fn()
    for fy_,fn in sorted(front,key=lambda o:o[0]): fn()
    if fl is not None:
        if t<18.4:
            im.alpha_composite(fl); a=np.array(fl).astype(int); m=((a[...,3]>0)&(a[...,:3].min(-1)>215)).astype(float); m[int(436-188*.9+56*.9):]=0                                                         # olhos acendem; a boca NAO sai mais do limiar de brancos (era a barra lisa)
            m=np.array(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))).astype(float)/255
            mm=MOUTHM.copy()
            if int(t*6)%4==3: m=m*0; mm=mm*0
            im=dark(im,np.maximum(m,mm))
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
