import scenes as SCN_
from scenes import *
from scenes2 import mirror_cab_bg,draw_cab
import scenes3
from scenes3 import cove2,SUSP,polaroid,board
from pxfont import pxtext
K=1.4
def counter2(im,x0,x1,y,h=88):
    d=ImageDraw.Draw(im); d.rectangle([x0,y,x1,y+8],fill=(160,108,62),outline=(70,44,22)); d.rectangle([x0+2,y+8,x1-2,y+h],fill=(100,66,38),outline=(60,38,20))
    for k_ in range(x0+10,x1-8,30): d.rectangle([k_,y+16,k_+22,y+h-8],outline=(70,44,22),fill=(112,76,44)); d.rectangle([k_+9,y+22,k_+13,y+26],fill=(210,180,70))
def liner(d,x,y,fill=0.,ice=0.,s=1):
    d.polygon([(x-6*s,y),(x+6*s,y),(x+5*s,y+8*s),(x-5*s,y+8*s)],fill=(196,150,90),outline=(110,70,30))
    for k_ in (-3,0,3): d.line([(x+k_*s,y+1*s),(x+k_*s,y+7*s)],fill=(150,100,50))
    if fill>0: d.ellipse([x-6*s,y-3*s*fill,x+6*s,y+2*s],fill=(246,216,150),outline=(190,150,80))
    if ice>0:
        for i,(w,hh,c) in enumerate(((7,4,(255,120,170)),(5,4,(255,150,190)),(3,3,(255,185,210)))):
            if ice>i*.33: d.ellipse([x-w*s,y-(3+i*4)*s-hh,x+w*s,y-(3+i*4)*s+hh],fill=c,outline=(190,60,110))
        if ice>.95: d.point((x-1*s,y-9*s),fill=(255,240,248)); d.point((x+2*s,y-7*s),fill=(90,200,255)); d.point((x-2*s,y-5*s),fill=(255,230,90))
def bowl(im,x,y,rot=0,batter=1.,w=40):
    L=Image.new('RGBA',(120,90),(0,0,0,0)); d=ImageDraw.Draw(L); cx,cy=60,45
    d.pieslice([cx-w//2,cy-14,cx+w//2,cy+30],0,180,fill=(226,226,238),outline=(80,84,100)); d.ellipse([cx-w//2,cy-18,cx+w//2,cy-8],fill=(198,200,214),outline=(80,84,100))
    d.ellipse([cx-w//2+3,cy-16,cx+w//2-3,cy-9],fill=(246,216,150))
    d.arc([cx-w//2+6,cy-4,cx-w//2+14,cy+14],200,330,fill=(255,255,255)); d.rectangle([cx-12,cy+29,cx+12,cy+32],fill=(160,164,180))
    L=L.rotate(rot,resample=NE,center=(cx,cy)); im.alpha_composite(L,(int(x-cx),int(y-cy)))
    return (x+math.cos(math.radians(-rot))*(w//2),y-math.sin(math.radians(-rot))*(w//2)-14)
def spoon(im,h,t_,col=(180,184,196)):
    d=ImageDraw.Draw(im); d.line([h,t_],fill=(60,60,70),width=4); d.line([h,t_],fill=col,width=2); d.ellipse([t_[0]-4,t_[1]-3,t_[0]+4,t_[1]+3],fill=col,outline=(60,60,70))
def duct(im,t,open_=1):
    d=ImageDraw.Draw(im)
    d.rectangle([100,0,270,40],fill=(82,90,108),outline=(20,22,28),width=2); d.rectangle([100,0,270,6],fill=(110,118,136))
    for x in range(106,268,22): d.line([(x,2),(x,38)],fill=(52,56,68)); d.ellipse([x-2,5,x+2,9],fill=(120,126,140)); d.ellipse([x-2,31,x+2,35],fill=(120,126,140))
    d.rectangle([150,40,262,54],fill=(30,32,40),outline=(16,16,22),width=2)
    for gx in range(156,260,10): d.line([(gx,42),(gx,52)],fill=(60,64,78))
def mini_tray(im,x,y,n,s=1):
    d=ImageDraw.Draw(im); d.rectangle([x-20,y,x+20,y+4],fill=(184,188,200),outline=(80,84,96))
    for i in range(n): cupcake(d,x-12+i*12,y-6,.9)
# ================= sc3: Toy Chica oferece a bandeja =================
def sc3(t,lt):   # 14.6–19.6
    im=kitchen_bg(t); d=ImageDraw.Draw(im); cx=172; fy=366
    counter2(im,70,270,300) if False else None
    tx=cx; ty=seg(t,[(14.6,300),(15.5,300),(16.3,262),(17.6,258),(17.78,300),(19.6,300)])
    L=(tx-27,ty+4); R=(tx+27,ty+4)
    if t>=17.74: R=(seg(t,[(17.74,tx+27),(18.1,246)]),seg(t,[(17.74,ty),(18.1,236)]))
    if t>=18.2: R=(tx+27,ty+4)
    if t>=18.42: L=(seg(t,[(18.42,tx-27),(18.8,82)]),seg(t,[(18.42,ty),(18.8,238)]))
    if t>=19.1: L=(tx-27,ty+4)
    # corpo + braços do próprio sprite (atrás do balcão)
    ch(im,'tchica',cx,fy,K,tg={0:L,1:R},hi=1.25,gy=None,tilt=int(seg(t,[(14.6,0),(16.3,3),(17.7,-5),(18.4,5),(19.6,0)])),mood='smile')
    counter2(im,70,270,306)
    tray(im,int(tx),int(ty+2),2,t)
    foxy_at(im,50,404,K,flip=True,eye='on',tilt=int(seg(t,[(14.6,0),(17.0,-3),(18.2,3),(19.6,0)])),lean=2)
    return vig(im,.6)
# ================= sc6: lanternas (Toy Bonnie e Balloon Boy brincam) =================
def flashlight(im,tip,ang,length=200,spread=.17,a=118,mode='both'):
    d=ImageDraw.Draw(im); dx,dy=math.cos(ang),math.sin(ang); p1=(tip[0]-dx*3,tip[1]-dy*3); p2=(tip[0]+dx*13,tip[1]+dy*13)
    h=(tip[0]+dx*14,tip[1]+dy*14)
    if mode in ('beam','both'): beam(im,h[0],h[1],ang,length,spread,(240,246,255),a)
    if mode in ('body','both'):
        d.line([p1,p2],fill=(40,44,56),width=8); d.line([p1,p2],fill=(130,134,150),width=5); d.line([p1,p2],fill=(200,204,216),width=2)
        d.ellipse([h[0]-5,h[1]-5,h[0]+5,h[1]+5],fill=(255,250,205),outline=(120,120,100))
    return h
def sc6(t,lt):   # 26.4–32.5
    im=salao_view(0,dim=.32); FY=408
    def pos(ts,vs): return seg(t,list(zip(ts,vs)))
    bx=pos([26.4,28.0,28.9,29.7,30.2,30.7,31.4,32.0,32.5],[-50,70,76,62,62,100,100,80,80])
    tx=pos([26.4,28.0,28.9,29.7,30.2,30.7,31.4,32.0,32.5],[330,200,198,214,214,172,172,190,190])
    def vel(f): return (f(t)-f(t-.06))/.06
    stb=0 if abs(bx-pos([26.4,28.0,28.9,29.7,30.2,30.7,31.4,32.0,32.5],[-50,64,70,52,52,98,98,70,70]) )>1e9 else 0
    def stp(x,xp): 
        v=abs(x-xp)/.06; return [-1,0,1,0][int(abs(x)//9)%4] if v>6 else 0
    bxp=seg(t-.06,list(zip([26.4,28.0,28.9,29.7,30.2,30.7,31.4,32.0,32.5],[-50,70,76,62,62,100,100,80,80]))); txp=seg(t-.06,list(zip([26.4,28.0,28.9,29.7,30.2,30.7,31.4,32.0,32.5],[330,200,198,214,214,172,172,190,190])))
    sb,stt=stp(bx,bxp),stp(tx,txp)
    jb=int(14*abs(math.sin((t-30.25)*7))) if 30.25<t<30.7 else (int(10*abs(math.sin((t-31.6)*6))) if 31.55<t<32.4 else 0)
    jt=int(14*abs(math.sin((t-29.75)*7))) if 29.75<t<30.2 else (int(10*abs(math.sin((t-31.7)*6))) if 31.65<t<32.5 else 0)
    shb=shoulder('bb',bx,FY-jb,K,False,1); sht=shoulder('tbonnie',tx,FY-jt,K,True,1)
    # direções das lanternas
    hd_b=(tx,FY-jt-140); hd_t=(bx,FY-jb-138)
    a_b=seg(t,[(26.4,.95),(27.2,.5),(28.0,.8),(28.7,.4),(28.9,.0)]) if t<28.9 else (math.atan2(hd_b[1]-shb[1],hd_b[0]-shb[0]) if t<30.6 else seg(t,[(30.6,-.5),(31.4,-1.05),(31.9,-.8),(32.5,-1.0)]))
    a_t=seg(t,[(26.4,math.pi-.8),(27.4,math.pi-.45),(28.4,math.pi-.9),(29.4,math.pi-.4),(29.7,math.pi)]) if t<29.7 else (math.atan2(hd_t[1]-sht[1],hd_t[0]-sht[0]) if t<30.6 else seg(t,[(30.6,math.pi+.5),(31.4,math.pi+1.05),(31.9,math.pi+.8),(32.5,math.pi+1.0)]))
    if t>=31.4: a_b+=.28*math.sin((t-31.4)*8); a_t-=.28*math.sin((t-31.4)*8+1)
    # sombras no chão
    shadow(im,bx,FY,76,110); shadow(im,tx,FY,76,110)
    # alvo da mão = ao longo da lanterna
    R_=46; tgb={1:(shb[0]+R_*math.cos(a_b),shb[1]+R_*math.sin(a_b))}; tgt={1:(sht[0]+R_*math.cos(a_t),sht[1]+R_*math.sin(a_t))}
    covB=29.7<=t<30.6          # Balloon Boy protege os olhos
    covT=28.9<=t<29.7          # Toy Bonnie protege os olhos
    if covB: tgb[0]=(bx+4,FY-jb-146)
    if covT: tgt[0]=(tx+6,FY-jt-150)
    mT='shock' if (covT or 30.6<=t<31.0) else 'smile'
    L_=Image.new('RGBA',im.size,(0,0,0,0)); im_=im; im=L_
    tb=ch(im,'bb',bx,FY-jb,K,tg=tgb,hi=1.2,gy=None,arms='none',mouth='open' if (covB or 30.6<=t<31.1) else 'smile',balloon=False,step=sb,jump=0)
    tt=ch(im,'tbonnie',tx,FY-jt,K,flip=True,tg=tgt,hi=1.2,mood=mT,step=stt)
    im=im_
    if 1 in tb: flashlight(im,tb[1],a_b,mode='beam')
    if 1 in tt: flashlight(im,tt[1],a_t,mode='beam')
    im.alpha_composite(L_)
    if 1 in tb: flashlight(im,tb[1],a_b,mode='body')
    if 1 in tt: flashlight(im,tt[1],a_t,mode='body')
    if 30.6<=t<31.6:
        cxp=(bx+tx)/2; ImageDraw.Draw(im).ellipse([cxp-5,170,cxp+5,180],fill=(255,255,255,255))
        pxtext(im,'?',bx+8,215,3,(255,230,70),(0,0,0)); pxtext(im,'!',tx-8,215,3,(255,230,70),(0,0,0))
    foxy_at(im,-2,430,K,flip=True,eye='on',lean=2) if False else None
    return vig(im,.7)
# ================= sc7: Mangle no duto observa Toy Chica cozinhar =================
def sc7(t,lt):   # 32.5–37.5
    im=kitchen_bg(t); d=ImageDraw.Draw(im)
    CT=282
    # Mangle pendurada de cabeça para baixo no duto
    sw=math.sin(t*1.3)
    m=spr('mangle',sway=int(3*sw),jaw=0)
    put(im,m,205,14,K,rot=180+10+5*sw+(5 if 34.2<t<35.4 else 0),flip=True,sh=False)
    duct(im,t)
    for i in range(3):   # fios soltos pingando do duto
        x=190+i*16; d=ImageDraw.Draw(im); d.line([(x,46),(x+int(3*math.sin(t*2+i)),62+i*3)],fill=(170,172,184),width=1)
    # Toy Chica atrás do balcão
    cx=112; fy=366; ph=1 if t<34.3 else (2 if t<35.8 else 3)
    bw=(80,CT-4)    # tigela
    if ph==1:
        a=t*7; lh=(bw[0]-16,CT-8); rh=(bw[0]+22+7*math.cos(a),CT-24+3*math.sin(a)); b_pos=(bw[0],CT-4); rot=0
    elif ph==2:
        u=ease((t-34.3)/.5); v=ease((t-35.5)/.3)
        b_pos=(lerp(80,163,u)+0*v,lerp(CT-4,CT-30,u)); rot=lerp(0,-52,ease((t-34.7)/.4))*(1-v)
        lh=(b_pos[0]-19,b_pos[1]+6); rh=(b_pos[0]+22,b_pos[1]-4+3*math.sin(t*8))
    else:
        b_pos=(lerp(163,80,ease((t-35.8)/.5)),lerp(CT-30,CT-4,ease((t-35.8)/.5))); rot=0
        j=min(2,int((t-36.0)/.5)); px_=[170,194,218][j]; rh=(px_-8,CT-52+2*math.sin(t*10)); lh=(130,CT-6)
    tilt=int(3*math.sin(t*1.6)) if ph==1 else int(seg(t,[(34.3,-4),(35.2,4),(36.4,-3),(37.5,2)]))
    ch(im,'tchica',cx,fy,K,tg={0:lh,1:rh},hi=1.3,lo=.4,tilt=tilt,mood='smile')
    counter2(im,20,270,CT)
    # utensílios e cupcakes sobre o balcão
    d=ImageDraw.Draw(im)
    mini_tray(im,46,CT-2,3)
    for i,xx in enumerate((170,194,218)):
        f=1.0 if (ph>=3 or (ph==2 and t>[34.9,35.2,35.5][i])) else 0.
        ice=0. if ph<3 else (1. if (t-36.0)>(i+1)*.5-.02 else (cl((t-36.0-i*.5)/.5) if (t-36.0)>=i*.5 else 0.))
        liner(d,xx,CT-9,f,ice,1)
    if ph==1:
        b_=bowl(im,b_pos[0],b_pos[1],rot); sp_t=(b_pos[0]+5*math.cos(t*7),b_pos[1]-9+2*math.sin(t*7)); spoon(im,rh,sp_t)
        if int(t*14)%4==0: d.point((int(b_pos[0]+random.Random(int(t*14)).randint(-12,12)),int(b_pos[1]-18)),fill=(246,216,150))
    elif ph==2:
        b_=bowl(im,b_pos[0],b_pos[1],rot); spoon(im,rh,(b_pos[0]+8,b_pos[1]-8))
        u=cl((t-34.8)/.8)
        if 34.7<t<35.6:
            lx=[170,194,218][min(2,int((t-34.8)/.3))]; d.line([(b_pos[0]+17,b_pos[1]-2),(lx,CT-12)],fill=(246,216,150),width=2)
    else:
        b_=bowl(im,b_pos[0],b_pos[1],0); j=min(2,int((t-36.0)/.5)); px_=[170,194,218][j]
        # saco de confeitar
        d.polygon([(rh[0]-4,rh[1]-12),(rh[0]+9,rh[1]-12),(px_,CT-22)],fill=(240,240,246),outline=(90,90,110)); d.line([(rh[0]+2,rh[1]-12),(px_-1,CT-22)],fill=(255,120,170),width=2)
    return vig(im,.6)
# ================= sc14: flashback (Withered Chica come o cupcake na cozinha) =================
def sc14(t,lt):   # 73.4–83.1
    im=kitchen_bg(t); d=ImageDraw.Draw(im); CT=300
    tcx=seg(t,[(73.4,172),(75.0,172),(76.4,340)]); tst=step_of(tcx*1.0,8) if 75<t<76.4 else 0
    if tcx<320: ch(im,'tchica',tcx,372,K,tg={},tilt=int(2*math.sin(t*2)),mood='smile',step=tst)
    counter2(im,60,270,CT); tray(im,170,CT-2,2 if t<76.9 else 1,t)
    wx=seg(t,[(73.4,-70),(75.0,-70),(76.2,128),(83.1,128)]); st=step_of(wx,9) if (75.0<t<76.2) else 0
    stain=t>=78.2; ph=(t-76.2)
    # pega o cupcake (76.6–77.2), leva ao bico (77.2–77.6), mastiga até 78.4
    cp=(170,CT-12)
    beak=(wx+3,402+(50-188)*K*NORM['wchica']*CAM)
    if t<76.7: tgR=(cp[0]-6,cp[1]-16) if t>=76.3 else (wx+22,330)
    elif t<77.3: tgR=(lerp(cp[0],beak[0]+8,ease((t-76.7)/.6)),lerp(cp[1],beak[1]+14,ease((t-76.7)/.6)))
    elif t<78.4: tgR=(beak[0]+8,beak[1]+14)
    else: tgR=(wx+22,330) if t>=80.4 else (beak[0]+12,beak[1]+20)
    if t>=79.4 and t<80.4: tgR=(beak[0]+10,beak[1]+16+int(3*math.sin((t-79.4)*20)))   # tenta limpar com o dedo
    look=int(6*math.sin((t-76.3)*10)) if 76.3<t<76.9 else (int(2*math.sin(t*5)))
    jaw=int(3+3*abs(math.sin((t-77.3)*9))) if 77.3<t<78.6 else 2
    tg={1:tgR,0:(wx-18,330)}
    if 80.4<t: tg[0]=(wx-18+int(4*math.sin(t*9)),322)
    tips=ch(im,'wchica',wx,402,K,tg=tg,hi=1.25,lo=.35,stain=stain,tilt=look//2,jaw=jaw,lean=int(seg(t,[(73.4,0),(76,6),(77,0)])),step=st)
    if 76.7<=t<78.4 and 1 in tips:
        hp=tips[1]; eaten=cl((t-77.4)/1.0); 
        if eaten<1: cupcake(d,int(hp[0]),int(hp[1]-4),1,bitten=1 if eaten>.1 else 0)
    elif 76.3<=t<76.7: cupcake(d,cp[0],cp[1],1)
    return vig(tint(im,(.95,.9,1.0)),.55)
# ================= sc17: Withered Chica limpa o dente com o gancho (braços do sprite com cotovelo) =================
_HK={}
def hook_spr():
    if 'h' not in _HK:
        MT=CL.MT; L=Image.new('RGBA',(60,100),(0,0,0,0)); d=ImageDraw.Draw(L)
        P=(20,26)                                   # ponta do gancho (ponto de contato)
        d.line([(34,28),(34,86)],fill=(26,26,36),width=7); d.arc([20,16,48,40],180,360,fill=(26,26,36),width=7); d.line([(21,28),(21,P[1])],fill=(26,26,36),width=7)
        d.line([(34,28),(34,86)],fill=MT[1],width=4); d.arc([20,16,48,40],180,360,fill=MT[2],width=4); d.line([(21,28),(21,P[1])],fill=MT[2],width=4); d.line([(33,30),(33,84)],fill=(220,224,236),width=1)
        d.rectangle([30,70,38,92],fill=(64,42,26),outline=(24,14,8)); d.rectangle([30,74,38,76],fill=(120,84,50))
        _HK['h']=(L,P)
    return _HK['h']
def draw_hook(im,P,ang):
    L,pp=hook_spr(); S=Image.new('RGBA',(160,160),(0,0,0,0)); S.alpha_composite(L,(80-pp[0],80-pp[1])); S=S.rotate(ang,resample=NE,center=(80,80)); im.alpha_composite(S,(int(P[0])-80,int(P[1])-80))
def shaft_pt(P,ang,s): a=math.radians(ang); return (P[0]+s*math.sin(a),P[1]+s*math.cos(a))
def sc17(t,lt):   # 97.1–102.4
    im=mirror_cab_bg(t); d=ImageDraw.Draw(im); FY=402; ke=K*NORM['wchica']*CAM
    wx=seg(t,[(97.1,330),(98.8,142),(101.7,142),(102.2,156)]); mv=(97.1<t<98.8) or (101.7<t<102.2); st=step_of(wx,8) if mv else 0
    cab_open=cl(seg(t,[(101.9,0),(102.1,1),(102.35,1)])); draw_cab(im,cab_open if t<102.4 else 0,hook_in=t>=102.2 and cab_open>=1)
    tooth=(wx+1.2*ke,FY+(50-188)*ke); clean=99.8<t<101.74; stain=t<101.74
    TIPE=(wx-9,FY+(52-188)*ke+2)                              # no bico (carregando)
    if t<99.4: P=TIPE; ang=82; hook_on=True
    elif t<99.8:    # leva o gancho do bico até o dente com as duas mãos
        u=ease((t-99.4)/.4); P=(lerp(TIPE[0],tooth[0]+2,u),lerp(TIPE[1],tooth[1]+1,u)); ang=lerp(82,0,u); hook_on=True
    elif clean:
        u=t-99.8; sw=math.sin(u*13); P=(tooth[0]+2+.9*sw,tooth[1]+1+4.2*sw+ .7*math.sin(u*26)); ang=-2+2.5*sw; hook_on=True
    elif t<102.2:
        u=ease((t-101.74)/.4); P=(lerp(tooth[0]+2,wx+30,u),lerp(tooth[1]+1,FY-92*ke/ke*1.0,u)); ang=lerp(0,70,u); hook_on=True
    else: hook_on=False
    tg={}
    if hook_on:
        s1,s2=(26,46) if ang<40 else (34,52)
        h1=shaft_pt(P,ang,s1*1.0); h2=shaft_pt(P,ang,s2*1.0)
        if t<99.4: h1=(wx-20,FY-70*ke/1.0*0+(-38)); h2=(wx-12,FY+(100-188)*ke)       # mãos na altura do peito, prontas
        tg={0:h1,1:h2}
    jaw=2 if not clean else int(2+3*abs(math.sin((t-99.8)*13)))
    tips=ch(im,'wchica',wx,FY,K,tg=tg or None,stain=stain,jaw=jaw,tilt=int(2*math.sin((t-99.8)*13)) if clean else 0,step=st,between=(lambda im_:draw_hook(im_,P,ang)) if hook_on else None)
    if clean:
        for i in range(3):
            p=((t-99.8)*6.5+i*.33)%1; xx=P[0]+3+p*20; yy=P[1]+2+p*9-8*math.sin(p*3.14)
            d.rectangle([int(xx),int(yy),int(xx)+1,int(yy)+1],fill=(255,130,180))
        if (t-99.8)*13/(2*math.pi)%1<.12: d.point((int(P[0]),int(P[1])-2),fill=(255,255,255))
    head=spr('wchica',arm=0,stain=stain,jaw=2).crop((36,0,106,72)); rf=head.transpose(Image.FLIP_LEFT_RIGHT); rf=rf.resize((int(rf.width*ke),int(rf.height*ke)),NE); rf=tint(rf,(.8,.9,1))
    if 98.9<t<101.9: im.alpha_composite(rf,(int(73-rf.width/2),150))
    return vig(im,.6)
for n in ('sc3','sc6','sc7','sc14','sc17'): setattr(SCN_,n,globals()[n])
