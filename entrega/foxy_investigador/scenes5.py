import scenes as SCN_
from scenes import *
from scenes2 import mirror_cab_bg,draw_cab
from scenes3 import cove2
import scenes4
from scenes4 import counter2,duct,liner,bowl,spoon,mini_tray,K
def KE(kind): return K*NORM.get(kind,1.0)*CAM
def hang(kind,x,fy,flip,ph,amp=8,drop=46):
    ke=KE(kind); out={}
    for side in (0,1):
        S=shoulder(kind,x,fy,K,flip,side); sg=1 if side==0 else -1
        out[side]=(S[0]+(-5 if side==0 else 5)*ke+sg*amp*math.sin(ph),S[1]+drop*ke-abs(amp*math.sin(ph))*.35)
    return out
def wpts(x,fy,crouch,lean):    # bico e dente da Withered Chica no canvas
    bx,by,tx,ty=wc_pts(crouch,lean); ke=KE('wchica'); return ((x+(bx-70)*ke,fy+(by-188)*ke),(x+(tx-70)*ke,fy+(ty-188)*ke))
# ================= sc5: Freddy (FNAF 1) arruma o palco e come o cupcake =================
def sc5(t,lt):   # 23.1–26.4
    im=salao_view(270,dim=.9); d=ImageDraw.Draw(im); FY=398; fxx=seg(t,[(23.1,150),(24.6,150),(24.95,150)])
    px=int(seg(t,[(23.1,150),(23.5,150),(24.6,170),(26.4,170)])); d.rectangle([px,225,px+26,258],fill=(150,110,60),outline=(60,40,20)); d.rectangle([px+8,212,px+18,225],fill=(190,60,60),outline=(60,20,20))
    d.rectangle([84,334,146,344],fill=(120,80,44),outline=(60,40,20)); d.rectangle([90,344,96,372],fill=(90,60,34)); d.rectangle([134,344,140,372],fill=(90,60,34))
    S0=shoulder('freddy',fxx,FY,K,False,0); S1=shoulder('freddy',fxx,FY,K,False,1)
    if t<24.7:   # empurra a peça do palco com as duas mãos
        wob=2*math.sin(t*9)*ease((t-23.5)/.2)*(1-ease((t-24.5)/.2)); L=(px-2,247+wob); R=(px+28,247-wob)
        tg={0:L,1:R}
    elif t<25.0: tg={0:(S0[0]-4,S0[1]+44),1:(S1[0]+5,S1[1]+46)}
    elif t<25.45:  # mão esquerda pega o cupcake na mesa
        u=ease((t-24.95)/.3); tg={0:(lerp(S0[0]-4,126,u),lerp(S0[1]+44,330,u)),1:(S1[0]+5,S1[1]+46)}
    elif t<26.0:   # leva à boca
        u=ease((t-25.45)/.3); mouth=(fxx-2,FY+(66-188)*KE('freddy')); tg={0:(lerp(126,mouth[0],u),lerp(330,mouth[1]+4,u)),1:(S1[0]+5,S1[1]+46)}
    else: u=ease((t-26.0)/.35); tg={0:(lerp(fxx-2,S0[0]-4,u),lerp(FY+(70-188)*KE('freddy'),S0[1]+44,u)),1:(S1[0]+5,S1[1]+46)}
    jaw=int(4*abs(math.sin((t-25.5)*11))) if 25.5<t<26.05 else 0
    tips=ch(im,'freddy',fxx,FY,K,tg=tg,hi=1.2,tilt=int(2*math.sin(t*2)),jaw=jaw,lean=int(seg(t,[(23.1,0),(23.5,3),(24.6,3),(24.8,-2),(26.4,0)])))
    if t<24.95: cupcake(d,126,330,1)
    elif 24.95<=t<26.0 and 0 in tips: 
        n=0 if t<25.5 else 1; cupcake(d,int(tips[0][0]),int(tips[0][1]-3),1,bitten=n)
    foxy_at(im,50,404,K,flip=True,eye='on',lean=2,tilt=-2)
    return vig(im,.6)
# ================= sc14: flashback — Withered Chica come o cupcake =================
def sc14(t,lt):   # 73.4–83.1
    im=kitchen_bg(t); d=ImageDraw.Draw(im); CT=300; FY=402; ke=KE('wchica')
    tcx=seg(t,[(73.4,172),(75.0,172),(76.4,340)])
    if tcx<320: ch(im,'tchica',tcx,372,K,tg=None,tilt=int(2*math.sin(t*2)),mood='smile',step=step_of(tcx,8) if 75<t<76.4 else 0)
    counter2(im,60,270,CT); 
    wx=seg(t,[(73.4,-70),(75.0,-70),(76.2,126),(83.1,126)]); walking=75.0<t<76.2
    cp=(170,CT-12); stain=t>=78.2; crouch=int(seg(t,[(73.4,0),(76.3,0),(76.6,6),(77.0,0)])); lean=int(seg(t,[(73.4,0),(76.4,2),(76.8,7),(77.2,3),(77.6,4),(78.6,0)]))
    beak,tooth=wpts(wx,FY,crouch,lean); mouth=(beak[0]+4,beak[1]+8)
    S1=shoulder('wchica',wx,FY,K,False,1); S0=shoulder('wchica',wx,FY,K,False,0)
    ph=wx/8*math.pi
    tg=hang('wchica',wx,FY,False,ph if walking else t*2,amp=12 if walking else 1.5)
    # braço direito: alcança a bandeja, pega, leva ao bico, come, depois mexe nervosa no dente
    if 76.5<=t<77.1: u=ease((t-76.5)/.6); tg[1]=(lerp(S1[0]+5,cp[0]-8,u),lerp(S1[1]+46*ke/1.4,cp[1]-10,u))
    elif 77.1<=t<77.55: u=ease((t-77.1)/.45); tg[1]=(lerp(cp[0]-8,mouth[0]+8,u),lerp(cp[1]-10,mouth[1]+6,u))
    elif 77.55<=t<78.7: tg[1]=(mouth[0]+8+int(2*math.sin(t*14)),mouth[1]+6)
    elif 78.7<=t<79.3: u=ease((t-78.7)/.6); tg[1]=(lerp(mouth[0]+8,S1[0]+6,u),lerp(mouth[1]+6,S1[1]+46*ke/1.4,u))
    elif 79.6<=t<82.6: u=ease((t-79.6)/.3); tg[1]=(mouth[0]+9+int(3*math.sin((t-79.6)*17)),mouth[1]+10+int(3*math.cos((t-79.6)*17)))
    if 80.2<=t<82.6: tg[0]=(mouth[0]-9-int(3*math.sin((t-80.2)*15)),mouth[1]+12+int(2*math.cos((t-80.2)*15)))   # as duas mãos tentam esfregar o dente
    look=int(6*math.sin((t-76.3)*10)) if 76.3<t<76.9 else (int(3*math.sin((t-81)*7)) if t>80.8 else int(1.5*math.sin(t*5)))
    jaw=int(3+4*abs(math.sin((t-77.55)*10))) if 77.55<t<78.7 else (4 if t>79.6 else 2)
    tips=ch(im,'wchica',wx,FY+int(abs(math.sin(ph))*1.5) if walking else FY,K,tg=tg,hi=1.2,lo=.35,stain=stain,tilt=look//2,jaw=jaw,lean=lean,crouch=crouch,step=step_of(wx,8) if walking else 0)
    if 76.2<=t<76.55: cupcake(d,cp[0],cp[1],1)
    elif 76.55<=t<77.9 and 1 in tips: cupcake(d,int(tips[1][0]),int(tips[1][1]-4),1,bitten=0 if t<77.6 else 1)
    elif 77.9<=t<78.7 and 1 in tips: cupcake(d,int(tips[1][0]),int(tips[1][1]-4),1,bitten=1) if False else None
    if t<76.2 or t>=76.55: pass
    if t<76.55: tray(im,170,CT-2,2,t)
    else: tray(im,170,CT-2,1,t)
    return vig(tint(im,(.95,.9,1.0)),.55)
# ================= sc15: Freddy ocupado / Withered corre até a Cove =================
def sc15(t,lt):   # 83.1–88.0
    FY=402
    if t<85.6:
        im=salao_view(270,dim=.9); d=ImageDraw.Draw(im); wob=2*math.sin(t*6); px=int(206+4*math.sin(t*5)); d.rectangle([px,225,px+26,258],fill=(150,110,60),outline=(60,40,20)); d.rectangle([px+8,212,px+18,225],fill=(190,60,60),outline=(60,20,20))
        fx_=222; S=shoulder('freddy',fx_,398,K,True,0)
        ch(im,'freddy',fx_,398,K,flip=True,tg={0:(px-1,248+wob),1:(px+27,248-wob)},tilt=int(2*math.sin(t*3)),hi=1.2)
        wx=seg(t,[(83.1,-60),(85.6,150)]); ph=wx/9*math.pi*1.0
        tgw=hang('wchica',wx,414,False,ph,amp=20,drop=34)
        ch(im,'wchica',wx,414,K,tg=tgw,hi=1.2,lo=.3,stain=True,step=step_of(wx,8),lean=12,crouch=4,jaw=2,tilt=2)
        return vig(im,.5)
    im=corr_view(int(seg(t,[(85.6,0),(88.0,540)])),dim=.7); fl=lightning(t,[86.7]); x=seg(t,[(85.6,40),(88.0,210)]); ph=x/9*math.pi
    tgw=hang('wchica',x,404,False,ph,amp=20,drop=34)
    ch(im,'wchica',x,404,K,tg=tgw,hi=1.2,lo=.3,stain=True,step=step_of(x,8),lean=14,crouch=6,jaw=2)
    return flash(vig(im,.55),fl*.4)
# ================= sc16: roubo na Pirate Cove =================
def sc16(t,lt):   # 88.0–97.1
    fl=lightning(t,[89.4,92.9,94.4]); im=cove2(t,curt=seg(t,[(88,.12),(97,.18)]),fl=fl*.8); rain(im,t,(0,0,270,330),30,5)
    FX=205; FYF=392; kf=K*NORM['foxy']*CAM; sep=t>=94.14
    fox=foxy_at(im,FX,FYF,K,rot=-2+1.5*math.sin(t*1.2),eye='off',crouch=8,lean=-3,hook=0,hv=not sep,tilt=int(2*math.sin(t*1.1)))
    shadow(im,FX,FYF,80)
    WX=146.5; FYW=399; ke=KE('wchica')
    # fases de Withered Chica
    if t<92.2:   x=seg(t,[(90.0,-70),(92.2,WX)]); crouch=int(seg(t,[(90.0,4),(91.4,10),(92.2,10)])); lean=int(seg(t,[(90,0),(92.2,0)]))
    elif t<94.14: x=WX; u=ease((t-92.2)/.9); crouch=int(lerp(10,34,u)); lean=int(lerp(0,14,u))
    elif t<94.9: x=WX; u=ease((t-94.14)/.7); crouch=int(lerp(34,8,u)); lean=int(lerp(14,-5,u))
    else: x=seg(t,[(94.9,WX),(95.4,WX),(97.0,-90)]); crouch=int(seg(t,[(94.9,8),(95.5,6),(97,6)])); lean=int(seg(t,[(94.9,-5),(95.5,-3),(97,-3)]))
    walking=(90.0<t<92.2) or t>95.4
    present=(t>=90.0) and x>-85
    if present:
        beak,tooth=wpts(x,FYW,crouch,lean); ph=x/9*math.pi
        S0=shoulder('wchica',x,FYW,K,False,0); S1=shoulder('wchica',x,FYW,K,False,1)
        tg=hang('wchica',x,FYW,False,ph if walking else t,amp=13 if walking else 1.5,drop=40)
        if 92.2<=t<94.9:     # agachada: as mãos descem aos joelhos para equilibrar
            tg={0:(S0[0]-10,S0[1]+30*ke/1.0),1:(S1[0]+8,S1[1]+28*ke/1.0)}
        flinch=1 if (0<t-92.9<.45 or 0<t-94.4<.4) else 0
        jaw=int(seg(t,[(92.2,2),(93.0,6),(93.95,6),(94.14,0),(94.9,0)])) if t<94.9 else 0
        tilt=int(3*math.sin(t*40)*flinch)
        # gancho no bico (depois de puxado)
        hang_P=(beak[0]-7,beak[1]+10)
        between=None
        if sep:
            hp0=(FX+(21-70)*kf+4*HKS,FYF+(92-188)*kf+16*HKS)
            u=ease((t-94.14)/.35); P=(lerp(hp0[0],hang_P[0],u),lerp(hp0[1],hang_P[1],u)) if t<94.5 else hang_P
            between=lambda im_:hook_prop(im_,P,0)
        ch(im,'wchica',x,FYW,K,tg=tg,hi=1.25,lo=.3,stain=True,jaw=jaw,crouch=crouch,lean=lean,tilt=tilt,step=step_of(x,8) if walking else 0,between=between)
    return vig(flash(im,fl*.0),.55)
# ================= sc17: limpa o dente com o gancho =================
def sc17(t,lt):   # 97.1–102.4
    im=mirror_cab_bg(t); d=ImageDraw.Draw(im); FY=402; ke=KE('wchica')
    wx=seg(t,[(97.1,330),(98.9,142),(101.74,142),(102.2,176)]); walking=(97.1<t<98.9) or (101.74<t<102.2); ph=wx/9*math.pi
    cab_open=cl(seg(t,[(101.9,0),(102.1,1),(102.35,1)])); draw_cab(im,cab_open if t<102.4 else 0,hook_in=t>=102.2 and cab_open>=1)
    clean=99.95<t<101.74; stain=t<101.74
    crouch=0; lean=int(seg(t,[(99.6,0),(100.0,3),(101.6,3),(101.9,0)])) 
    beak,tooth=wpts(wx,FY,crouch,lean)
    hangP=(beak[0]-7,beak[1]+10)
    tg=hang('wchica',wx,FY,False,ph if walking else t*1.5,amp=12 if walking else 1.2,drop=42); P=None; ang=0; between=None
    if t<99.1:                       # chega com o gancho pendurado no bico
        P=hangP
    elif t<99.95:                    # as duas mãos pegam o cabo e o tiram do bico, levando a ponta ao dente
        u=ease((t-99.1)/.85); P0=hangP; P1=(tooth[0]+1,tooth[1]+2); P=(lerp(P0[0],P1[0],u),lerp(P0[1],P1[1],u)); ang=lerp(0,-4,u)
    elif t<101.74:                   # raspa o dente em golpes curtos
        u=t-99.95; sw=math.sin(u*12); P=(tooth[0]+1+.8*sw,tooth[1]+2+3.6*sw); ang=-4+3*sw
    elif t<102.2:                    # abaixa o gancho e estende o braço ao armário
        u=ease((t-101.74)/.46); Pc=(tooth[0]+1,tooth[1]+2); P=(lerp(Pc[0],wx+44,u),lerp(Pc[1],FY+(110-188)*ke,u)); ang=lerp(-4,76,u)
    if P is not None:
        r1=hook_rod(P,ang,24); r2=hook_rod(P,ang,40)
        if t<99.1: r1=hook_rod(P,ang,34); r2=hook_rod(P,ang,50); u=0
        if t>=99.1 or True:
            if t>=99.1 or t<99.1: pass
        # as mãos só agarram depois de chegarem ao cabo
        g=ease((t-98.9)/.35) if t<99.95 else 1.
        tg[0]=(lerp(tg[0][0],r1[0],g),lerp(tg[0][1],r1[1],g)); tg[1]=(lerp(tg[1][0],r2[0],g),lerp(tg[1][1],r2[1],g))
        between=lambda im_:hook_prop(im_,P,ang)
    jaw=2 if not clean else 6
    tips=ch(im,'wchica',wx,FY,K,tg=tg,hi=1.25,lo=.25,stain=stain,jaw=jaw,lean=lean,tilt=int(2*math.sin((t-99.95)*12)) if clean else 0,step=step_of(wx,8) if walking else 0,between=between)
    if clean:
        for i in range(3):
            p=((t-99.95)*6+i*.33)%1; xx=P[0]+4+p*20; yy=P[1]+4+p*9-8*math.sin(p*3.14); d.rectangle([int(xx),int(yy),int(xx)+1,int(yy)+1],fill=(255,130,180))
    head=spr('wchica',arm=0,stain=stain,jaw=2).crop((36,0,106,72)); rf=head.transpose(Image.FLIP_LEFT_RIGHT); rf=rf.resize((int(rf.width*ke),int(rf.height*ke)),NE); rf=tint(rf,(.8,.9,1))
    if 98.9<t<101.9: im.alpha_composite(rf,(int(73-rf.width/2),150))
    return vig(im,.6)
# ================= sc18: Foxy encontra o gancho =================
def sc18(t,lt):   # 102.4–108
    im=mirror_cab_bg(t); d=ImageDraw.Draw(im); FY=402; ke=KE('wchica')
    fx=seg(t,[(102.4,-40),(103.2,168)]); st,bob=walk(t,2.6) if t<103.2 else (0,0)
    foxy_at(im,int(fx),402+int(bob),K,flip=False,eye='on',step=st,lean=int(2*math.sin(t*1.5)),tilt=int(seg(t,[(103.2,0),(104.4,-4),(105.4,0),(106.4,4),(107.6,0)])),hook=1 if 104.4<t<105.4 else 0,hv=t>=105.0)
    draw_cab(im,ease((t-103.6)/.4) if t>=103.6 else 0,hook_in=(t<104.4))
    wx=72; S0=shoulder('wchica',wx,FY,K,False,0); S1=shoulder('wchica',wx,FY,K,False,1)
    rub=math.sin(t*7) if t>103.4 else 0
    tg={0:(wx+4-int(3*rub),S0[1]+26*ke),1:(wx-4+int(3*rub),S1[1]+28*ke)}      # mãos juntas à frente, sem graça
    if t<103.4: tg=hang('wchica',wx,FY,False,t,amp=1,drop=42)
    ch(im,'wchica',wx,FY,K,tg=tg,hi=1.2,lo=.3,stain=False,jaw=int(3+3*(1 if 104.7<t<106.4 else 0)),tilt=int(seg(t,[(102.4,0),(104.7,0),(105.2,-6),(106.6,-6),(107.6,-3)])),lean=-2*int(t>104.7))
    if t>=106.6: y=130-int(6*math.sin(t*5)); cupcake(d,72,y,2)
    if 102.64<t<104.7: title('A CULPADA',80,130,(255,255,255),12,ease((t-102.64)/.2)); title('ERA WITHERED',150,100,(255,214,64),12,ease((t-102.9)/.2)); title('CHICA!',225,160,(255,80,120),12,ease((t-103.4)/.2))
    if 103.45<t<103.6: im=ImageChops.offset(im,3,2)
    return vig(im,.5)
for n in ('sc5','sc14','sc15','sc16','sc17','sc18'): setattr(SCN_,n,globals()[n])
# ================= sc9: CTA — Foxy clica nos ícones com o braço do sprite =================
from scenes import icon_like,icon_sub
def sc9(t,lt):   # 42.4–48.55
    im=salao_view(130,dim=.55); d=ImageDraw.Draw(im); FY=412; FX=96
    a1=ease((t-43.9)/.3); a2=ease((t-46.0)/.3); lx,ly=192,248; sx_,sy_=192,318; bw=ease((t-43.6)/.3)
    if bw>0:
        d.rounded_rectangle([150,70,262,96],8,fill=(250,200,40),outline=(150,100,10),width=2); d.rounded_rectangle([154,73,258,81],4,fill=(255,235,130)); POST.append(('p','heitorzinxp',(206,84),13))
    if a1>0: icon_like(d,lx,ly,1.25*a1*(1.0-.12*(1 if 45.1<t<45.4 else 0)))
    if a2>0: icon_sub(d,sx_,sy_,1.2*a2*(1.0-.12*(1 if 47.2<t<47.5 else 0)))
    S0=shoulder('foxy',FX,FY,K,True,0); tg={0:(S0[0]+2,S0[1]+46)}
    if 44.9<=t<46.0: u=ease((t-44.9)/.3)*(1-ease((t-45.6)/.3)); tg[0]=(lerp(tg[0][0],lx-20,u),lerp(tg[0][1],ly+6,u))
    if 47.0<=t<48.1: u=ease((t-47.0)/.3)*(1-ease((t-47.7)/.3)); tg[0]=(lerp(tg[0][0],sx_-20,u),lerp(tg[0][1],sy_+4,u))
    if 43.9<t<44.9: tg[0]=(S0[0]+24,S0[1]+30+10*math.sin(t*10))
    ch(im,'foxy',FX,FY,K,flip=True,tg=tg,rest=False,hi=1.5,lo=.2,tilt=int(2*math.sin(t*2)),hook_visible=False)
    if 43.9<t<44.9:
        for i in range(3): yy=400+int(6*math.sin(t*8+i)); d.polygon([(190+i*14,yy-8),(204+i*14,yy-8),(197+i*14,yy+2)],fill=(255,230,70))
    return vig(im,.5)
setattr(SCN_,'sc9',sc9)
