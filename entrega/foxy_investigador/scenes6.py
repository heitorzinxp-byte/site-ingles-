# v7: Withered Chica reanimada do zero (corpo inclina, braços do sprite com cotovelo, gancho preso às mãos)
import scenes as SCN_
from scenes import *
from scenes2 import mirror_cab_bg,draw_cab
from scenes3 import cove2
from scenes4 import counter2,K
import scenes5
from scenes5 import KE,wpts
WK_=0.965
def sh(x,fy,rot,side,flip=False): return rotpt(shoulder('wchica',x,fy,K,flip,side),(x,fy),rot)
def rest(x,fy,rot,side,sw=0.,drop=62,out=7):   # mão relaxada ao lado do corpo
    S=sh(x,fy,rot,side); return (S[0]+(-out if side==0 else out)+sw,S[1]+drop)
def swing(x,fy,rot,ph,amp=16,drop=60):          # braços alternados na caminhada
    return {0:(sh(x,fy,rot,0)[0]-6+amp*math.sin(ph)*.35,sh(x,fy,rot,0)[1]+drop-amp*.5*abs(math.sin(ph))),
            1:(sh(x,fy,rot,1)[0]+6-amp*math.sin(ph)*.35,sh(x,fy,rot,1)[1]+drop-amp*.5*abs(math.sin(ph+1.57)))}
def wc(im,x,fy,rot=0,tg=None,between=None,**kw): return ch2(im,'wchica',x,fy,K,tg=tg,rot=rot,between=between,**kw)
def beakpt(x,fy,rot,**kw): return wc_head(x,fy,rot,0,0)
# ================= sc14: flashback — come o cupcake =================
def sc14(t,lt):   # 73.4–83.1
    im=kitchen_bg(t); d=ImageDraw.Draw(im); CT=300; FY=402
    tcx=seg(t,[(73.4,172),(75.0,172),(76.4,340)])
    if tcx<320: ch(im,'tchica',tcx,372,K,tg=None,tilt=int(2*math.sin(t*2)),mood='smile',step=step_of(tcx,8) if 75<t<76.4 else 0)
    counter2(im,60,270,CT)
    wx=seg(t,[(73.4,-70),(75.0,-70),(76.3,126),(83.1,126)]); walking=75.0<t<76.3; ph=wx/8*math.pi
    stain=t>=78.2; cp=(170,CT-14); tray(im,170,CT-2,2 if t<76.7 else 1,t)
    bob=abs(math.sin(ph))*1.6 if walking else 0
    rot=seg(t,[(73.4,0),(76.3,0),(76.8,-8),(77.1,-8),(77.5,-2),(83.1,-2)])+(.8*math.sin(t*20) if 79.6<t<82.6 else 0)
    dip=seg(t,[(76.9,0),(77.4,1),(78.6,1),(79.1,0),(79.6,0),(80.0,.8),(82.5,.8),(83.0,0)])   # abaixa a cabeça até a mão, como o Freddy
    cr=int(11*dip); ln=int(5*dip)
    beak,tooth=wc_head(wx,FY,rot,cr,ln); mouth=(beak[0]+10,beak[1]+15)
    tg=swing(wx,FY,rot,ph) if walking else {0:rest(wx,FY,rot,0,drop=62),1:rest(wx,FY,rot,1,drop=62)}
    S1=sh(wx,FY,rot,1)
    if 76.4<=t<77.0:    u=ease((t-76.4)/.6); tg[1]=(lerp(S1[0]+7,cp[0]-6,u),lerp(S1[1]+48,cp[1]-6,u))              # estica a mão até a bandeja
    elif 77.0<=t<77.5:  u=ease((t-77.0)/.5); tg[1]=(lerp(cp[0]-6,mouth[0]+4,u),lerp(cp[1]-6,mouth[1]+6,u))          # leva o cupcake ao bico
    elif 77.5<=t<78.7:  tg[1]=(mouth[0]+4+int(1.5*math.sin(t*14)),mouth[1]+6)
    elif 78.7<=t<79.4:  u=ease((t-78.7)/.7); tg[1]=(lerp(mouth[0]+4,S1[0]+8,u),lerp(mouth[1]+6,S1[1]+44,u))
    elif 79.6<=t<79.9:  u=ease((t-79.6)/.3); tg[1]=(lerp(S1[0]+8,mouth[0]+4,u),lerp(S1[1]+44,mouth[1]+6,u))
    elif 79.9<=t<82.7:  tg[1]=(mouth[0]+4+1.8*math.sin((t-79.9)*7),mouth[1]+6+1.2*math.sin((t-79.9)*7+1))           # esfrega o dente devagar, com uma só mão
    if 82.7<=t<83.1:    u=ease((t-82.7)/.4); tg[1]=(lerp(mouth[0]+4,S1[0]+8,u),lerp(mouth[1]+6,S1[1]+44,u))
    jaw=int(3+4*abs(math.sin((t-77.5)*10))) if 77.5<t<78.7 else (4 if t>79.6 else 2)
    look=int(5*math.sin((t-76.3)*9)) if 76.3<t<76.9 else (int(3*math.sin((t-81)*6)) if t>80.8 else 0)
    tips=wc(im,wx,FY-int(bob),rot,tg,stain=stain,jaw=jaw,crouch=cr,lean=ln,tilt=look//2,step=step_of(wx,8) if walking else 0)
    if 76.4<=t<77.0 or t<76.4: pass
    if 77.0<=t<78.7 and 1 in tips: cupcake(d,int(tips[1][0]),int(tips[1][1]-4),1,bitten=0 if t<77.6 else 1)
    return vig(tint(im,(.95,.9,1.0)),.55)
# ================= sc15: Freddy ocupado / Withered corre =================
def sc15(t,lt):   # 83.1–88.0
    FY=402
    if t<85.6:
        im=salao_view(270,dim=.9); d=ImageDraw.Draw(im); wob=2*math.sin(t*6); px=int(206+4*math.sin(t*5))
        d.rectangle([px,225,px+26,258],fill=(150,110,60),outline=(60,40,20)); d.rectangle([px+8,212,px+18,225],fill=(190,60,60),outline=(60,20,20))
        ch(im,'freddy',222,398,K,flip=True,tg={0:(px-1,248+wob),1:(px+27,248-wob)},tilt=int(2*math.sin(t*3)),hi=1.2)
        wx=seg(t,[(83.1,-60),(85.6,150)]); ph=wx/8*math.pi; rot=-4
        wc(im,wx,FY-int(abs(math.sin(ph))*2),rot,swing(wx,FY,rot,ph,amp=26),stain=True,step=step_of(wx,8),jaw=2,tilt=2)
        return vig(im,.5)
    im=corr_view(int(seg(t,[(85.6,0),(88.0,540)])),dim=.7); fl=lightning(t,[86.7]); x=seg(t,[(85.6,40),(88.0,210)]); ph=x/8*math.pi; rot=-5
    wc(im,x,FY-int(abs(math.sin(ph))*2),rot,swing(x,FY,rot,ph,amp=26),stain=True,step=step_of(x,8),jaw=2)
    return flash(vig(im,.55),fl*.4)
# ================= sc16: roubo na Pirate Cove =================
def sc16(t,lt):   # 88.0–97.1
    fl=lightning(t,[89.4,92.9,94.4]); im=cove2(t,curt=seg(t,[(88,.12),(97,.18)]),fl=fl*.8); rain(im,t,(0,0,270,330),30,5)
    FX=205; FYF=392; kf=K*NORM['foxy']*CAM; sep=t>=94.14
    foxy_at(im,FX,FYF,K,rot=-2+1.2*math.sin(t*1.2),eye='off',crouch=6,lean=-3,hook=0,hv=not sep,tilt=int(2*math.sin(t*1.1)))
    shadow(im,FX,FYF,80)
    hp0=(FX+(21-70)*kf+4*HKS,FYF+(92-188)*kf+16*HKS)      # ponta do gancho na mão do Foxy
    FYW=399; RB=-13                                          # inclinação ao morder
    # x de parada: o bico (inclinado RB) cai sobre a ponta do gancho
    b0,_=wc_head(0,FYW,RB); XS=hp0[0]-8-b0[0]
    if t<92.2: x=seg(t,[(90.0,-70),(92.2,XS-24)]); rot=-1.5*math.sin(t*8)
    elif t<93.5: u=ease((t-92.2)/1.3); x=lerp(XS-24,XS,u); rot=lerp(0,RB,u)
    elif t<94.14: x=XS; rot=RB
    elif t<95.0: u=ease((t-94.14)/.86); x=lerp(XS,XS-18,u); rot=lerp(RB,-2,u)
    else: x=seg(t,[(95.0,XS-18),(97.0,-90)]); rot=-2
    walking=(90.0<t<92.2) or t>95.0; ph=x/8*math.pi
    if x>-85:
        flinch=1 if (0<t-92.9<.4 or 0<t-94.4<.35) else 0
        tg=swing(x,FYW,rot,ph,amp=18) if walking else {0:rest(x,FYW,rot,0,sw=-3,drop=62,out=12),1:rest(x,FYW,rot,1,sw=3,drop=62,out=12)}
        if flinch: tg={0:rest(x,FYW,rot,0,drop=44,out=16),1:rest(x,FYW,rot,1,drop=44,out=16)}
        beak,tooth=wc_head(x,FYW,rot)
        jaw=int(seg(t,[(92.2,2),(93.0,6),(94.0,7),(94.14,0),(95,0)])) if t<95 else 0
        between=None
        if sep:       # gancho preso no bico: deitado, atravessando o bico (cabo na horizontal)
            P=hook_from_hand((beak[0]+1,beak[1]+7),-90,26)
            if t<94.5:   # sai da mão do Foxy para o bico
                u=ease((t-94.14)/.36); P=(lerp(hp0[0],P[0],u),lerp(hp0[1],P[1],u))
            between=lambda im_,P=P:None
            hookP=P
        wc(im,x,FYW-int(abs(math.sin(ph))*1.5) if walking else FYW,rot,tg,stain=True,jaw=jaw,tilt=int(3*math.sin(t*40)*flinch)+(0),step=step_of(x,8) if walking else 0)
        if sep: hook_prop(im,hookP,-90 if t>=94.5 else lerp(0,-90,ease((t-94.14)/.36)))     # gancho por cima do rosto: preso entre as duas bicadas
    return vig(im,.55)
# ================= sc17: limpa o dente e guarda o gancho =================
TDX,TDY,TANG=-2,12,52
def sc17(t,lt):   # 97.1–102.4
    im=mirror_cab_bg(t); d=ImageDraw.Draw(im); FY=402; ke=KE('wchica')
    wx=seg(t,[(97.1,330),(98.9,142),(101.74,142),(102.2,160)]); walking=(97.1<t<98.9) or (101.74<t<102.2); ph=wx/8*math.pi
    cab_open=cl(seg(t,[(101.9,0),(102.1,1),(102.35,1)])); draw_cab(im,cab_open if t<102.4 else 0,hook_in=t>=102.2 and cab_open>=1)
    clean=99.95<t<101.74; stain=t<101.74; rot=0.
    beak,tooth=wc_head(wx,FY,rot)
    S0=sh(wx,FY,rot,0); S1=sh(wx,FY,rot,1)
    P=None; ang=0; hold=0; between=None
    tg=swing(wx,FY,rot,ph,amp=18) if walking else {0:rest(wx,FY,rot,0,drop=62),1:rest(wx,FY,rot,1,drop=62)}
    SA,SB=30,46
    if t<99.1:        # hook deitado no bico, anda assim
        P=hook_from_hand((beak[0]+1,beak[1]+7),-90,26); ang=-90
    elif t<99.95:     # as duas mãos sobem, pegam o cabo e giram o gancho até o dente
        u=ease((t-99.1)/.85); A=ang_=lerp(-90,TANG,u); Pt=(tooth[0]+TDX,tooth[1]+TDY)
        Pb=hook_from_hand((beak[0]+1,beak[1]+7),-90,26); P=(lerp(Pb[0],Pt[0],u),lerp(Pb[1],Pt[1],u)); ang=A; hold=ease((t-99.1)/.5)
    elif t<101.74:    # raspa
        u=t-99.95; sw=math.sin(u*12); Pt=(tooth[0]+TDX,tooth[1]+TDY); P=(Pt[0]+.6*sw,Pt[1]+3.4*sw); ang=TANG+3*sw; hold=1
    elif t<102.2:     # braço direito leva o gancho ao armário
        u=ease((t-101.74)/.46); Pt=(tooth[0]+TDX,tooth[1]+TDY); Pc=(wx+46,FY+(104-188)*ke); P=(lerp(Pt[0],Pc[0],u),lerp(Pt[1],Pc[1],u)); ang=lerp(TANG,78,u); hold=1
    if P is not None:
        a_=hook_rod(P,ang,SA); b_=hook_rod(P,ang,SB)
        if hold>0:
            tg[0]=(lerp(tg[0][0],a_[0],hold),lerp(tg[0][1],a_[1],hold)); tg[1]=(lerp(tg[1][0],b_[0],hold),lerp(tg[1][1],b_[1],hold))
            if t>=101.74:   # só a direita segura; a esquerda cai
                tg[0]=rest(wx,FY,rot,0,drop=62)
            H0=tipH('wchica',wx,FY,K,False,0,tg[0],S=S0); H1=tipH('wchica',wx,FY,K,False,1,tg[1],S=S1)
            Hg=H1 if t>=101.74 else H0
            P=hook_from_hand(Hg,ang,SB if t>=101.74 else SA)      # o gancho acompanha as mãos reais
        between=lambda im_:hook_prop(im_,P,ang)
    jaw=6 if clean else 2
    tips=wc(im,wx,FY,rot,tg,stain=stain,jaw=jaw,tilt=int(2*math.sin((t-99.95)*12)) if clean else 0,step=step_of(wx,8) if walking else 0,between=between)
    if hold>0: wc(im,wx,FY,rot,tg,stain=stain,jaw=jaw,tilt=0,step=0) if False else None
    if clean:
        for i in range(3):
            p=((t-99.95)*6+i*.33)%1; xx=P[0]+4+p*20; yy=P[1]+4+p*9-8*math.sin(p*3.14); d.rectangle([int(xx),int(yy),int(xx)+1,int(yy)+1],fill=(255,130,180))
    head=spr('wchica',arm=0,stain=stain,jaw=2).crop((36,0,106,72)); rf=head.transpose(Image.FLIP_LEFT_RIGHT); rf=rf.resize((int(rf.width*ke),int(rf.height*ke)),NE); rf=tint(rf,(.8,.9,1))
    if 98.9<t<101.9: im.alpha_composite(rf,(int(73-rf.width/2),150))
    return vig(im,.6)
# ================= sc18: Foxy encontra o gancho =================
def sc18(t,lt):   # 102.4–108
    im=mirror_cab_bg(t); d=ImageDraw.Draw(im); FY=402
    fx=seg(t,[(102.4,-40),(103.2,168)]); st,bob=walk(t,2.6) if t<103.2 else (0,0)
    foxy_at(im,int(fx),402+int(bob),K,flip=False,eye='on',step=st,lean=int(2*math.sin(t*1.5)),tilt=int(seg(t,[(103.2,0),(104.4,-4),(105.4,0),(106.4,4),(107.6,0)])),hook=1 if 104.4<t<105.4 else 0,hv=t>=105.0)
    draw_cab(im,ease((t-103.6)/.4) if t>=103.6 else 0,hook_in=(t<104.4))
    wx=72; rot=-2.*(t>104.7); ru=math.sin(t*6.5) if t>103.4 else 0
    S0=sh(wx,FY,rot,0); S1=sh(wx,FY,rot,1)
    tg={0:(wx+7-2.5*ru,S0[1]+32),1:(wx-7+2.5*ru,S1[1]+34)} if t>103.4 else {0:rest(wx,FY,rot,0,drop=62),1:rest(wx,FY,rot,1,drop=62)}
    wc(im,wx,FY,rot,tg,stain=False,jaw=int(3+3*(1 if 104.7<t<106.4 else 0)),tilt=int(seg(t,[(102.4,0),(104.7,0),(105.2,-6),(106.6,-6),(107.6,-3)])))
    if t>=106.6: y=130-int(6*math.sin(t*5)); cupcake(d,72,y,2)
    if 102.64<t<104.7: title('A CULPADA',80,130,(255,255,255),12,ease((t-102.64)/.2)); title('ERA WITHERED',150,100,(255,214,64),12,ease((t-102.9)/.2)); title('CHICA!',225,160,(255,80,120),12,ease((t-103.4)/.2))
    if 103.45<t<103.6: im=ImageChops.offset(im,3,2)
    return vig(im,.5)


# ================= Freddy FNAF 1 com poses prontas (sem desmontar o sprite) =================
def sc5(t,lt):   # 23.1–26.4
    im=salao_view(270,dim=.9); d=ImageDraw.Draw(im); FYF=398; fxx=170
    px=int(seg(t,[(23.1,150),(23.5,150),(24.6,170),(26.4,170)])); d.rectangle([px,225,px+26,258],fill=(150,110,60),outline=(60,40,20)); d.rectangle([px+8,212,px+18,225],fill=(190,60,60),outline=(60,20,20))
    d.rectangle([84,334,146,344],fill=(120,80,44),outline=(60,40,20)); d.rectangle([90,344,96,372],fill=(90,60,34)); d.rectangle([134,344,140,372],fill=(90,60,34))
    arm=2 if t<24.7 else 0
    jaw=int(4*abs(math.sin((t-25.5)*11))) if 25.5<t<26.05 else 0
    lean=int(seg(t,[(23.1,0),(23.5,3),(24.6,3),(24.8,-2),(26.4,0)])); bob=int(1.2*abs(math.sin(t*2)))
    s=spr('freddy',arm=arm,jaw=jaw,tilt=int(2*math.sin(t*2)),lean=lean,mic=False)
    put(im,s,fxx,FYF+bob,K)
    ke=K*NORM['freddy']*CAM; hand=(fxx+(33-70)*ke,FYF+(108-188)*ke); mouth=(fxx-3*ke,FYF+(78-188)*ke)
    if t<24.95: cupcake(d,126,330,1)                                    # cupcake na mesa
    elif t<25.45: u=ease((t-24.95)/.5); cupcake(d,int(lerp(126,hand[0],u)),int(lerp(330,hand[1],u)),1)
    elif t<26.0: u=ease((t-25.45)/.4); cupcake(d,int(lerp(hand[0],mouth[0]+4,u)),int(lerp(hand[1],mouth[1]+6,u)),1,bitten=1 if u>.6 else 0)
    else: cupcake(d,int(mouth[0]+4),int(mouth[1]+6),1,bitten=1)
    foxy_at(im,50,404,K,flip=True,eye='on',lean=2,tilt=-2)
    return vig(im,.6)
def sc15(t,lt):   # 83.1–88.0
    FY=402
    if t<85.6:
        im=salao_view(270,dim=.9); d=ImageDraw.Draw(im); px=int(206+4*math.sin(t*5))
        d.rectangle([px,225,px+26,258],fill=(150,110,60),outline=(60,40,20)); d.rectangle([px+8,212,px+18,225],fill=(190,60,60),outline=(60,20,20))
        put(im,spr('freddy',arm=2 if int(t*3)%2==0 else 0,tilt=int(2*math.sin(t*3)),mic=False),222,398,K,flip=True)
        wx=seg(t,[(83.1,-60),(85.6,150)]); ph=wx/8*math.pi; rot=-4
        wc(im,wx,FY-int(abs(math.sin(ph))*2),rot,swing(wx,FY,rot,ph,amp=26),stain=True,step=step_of(wx,8),jaw=2,tilt=2)
        return vig(im,.5)
    im=corr_view(int(seg(t,[(85.6,0),(88.0,540)])),dim=.7); fl=lightning(t,[86.7]); x=seg(t,[(85.6,40),(88.0,210)]); ph=x/8*math.pi; rot=-5
    wc(im,x,FY-int(abs(math.sin(ph))*2),rot,swing(x,FY,rot,ph,amp=26),stain=True,step=step_of(x,8),jaw=2)
    return flash(vig(im,.55),fl*.4)

# ================= v9b =================
from scenes4 import sc3 as _sc3_old
def sc3(t,lt):   # 14.6–19.6: bandeja apoiada no balcão / segurada pelas duas mãos
    im=kitchen_bg(t); cx=172; fy=366
    tx=cx; ty=seg(t,[(14.6,300),(15.5,300),(16.3,262),(17.6,258),(17.78,300),(19.6,300)])
    L=(tx-27,ty+4); R=(tx+27,ty+4)
    if t>=17.74: R=(seg(t,[(17.74,tx+27),(18.1,246)]),seg(t,[(17.74,ty),(18.1,236)]))
    if t>=18.2: R=(tx+27,ty+4)
    if t>=18.42: L=(seg(t,[(18.42,tx-27),(18.8,82)]),seg(t,[(18.42,ty),(18.8,238)]))
    if t>=19.1: L=(tx-27,ty+4)
    gesture=(17.74<=t<18.2) or (18.42<=t<19.1)
    # a bandeja só sobe se as duas mãos estão nela; nos gestos ela fica apoiada no balcão
    tyy=ty if not gesture else 300
    ch(im,'tchica',cx,fy,K,tg={0:L,1:R},tilt=int(seg(t,[(14.6,0),(16.3,3),(17.7,-5),(18.4,5),(19.6,0)])),mood='smile',between=lambda im_:tray(im_,int(tx),int(tyy+2),2,t))
    counter2(im,70,270,306)
    foxy_at(im,50,404,K,flip=True,eye='on',tilt=int(seg(t,[(14.6,0),(17.0,-3),(18.2,3),(19.6,0)])),lean=2)
    return vig(im,.6)
def sc5(t,lt):   # 23.1–26.4: Freddy empurra a peça e leva o cupcake à boca com o braço
    im=salao_view(270,dim=.9); d=ImageDraw.Draw(im); FYF=398; fxx=170; ke=K*NORM['freddy']*CAM
    px=int(seg(t,[(23.1,150),(23.5,150),(24.6,170),(26.4,170)])); d.rectangle([px,225,px+26,258],fill=(150,110,60),outline=(60,40,20)); d.rectangle([px+8,212,px+18,225],fill=(190,60,60),outline=(60,20,20))
    d.rectangle([84,334,146,344],fill=(120,80,44),outline=(60,40,20)); d.rectangle([90,344,96,372],fill=(90,60,34)); d.rectangle([134,344,140,372],fill=(90,60,34))
    cup=(126,334); sp=lambda cx,cy:(70+(cx-fxx)/ke,188+(cy-FYF)/ke)         # canvas -> sprite
    tab=sp(cup[0],cup[1]-4); mouth=(60,70); rest=(34,118)
    if t<24.7: arm=2; hand=None
    else:
        arm=3
        if t<25.0:  u=ease((t-24.7)/.3); hand=(lerp(rest[0],tab[0],u),lerp(rest[1],tab[1],u))
        elif t<25.25: hand=tab
        elif t<25.8: u=ease((t-25.25)/.55); hand=(lerp(tab[0],mouth[0],u),lerp(tab[1],mouth[1],u))
        elif t<26.1: hand=mouth
        else: u=ease((t-26.1)/.3); hand=(lerp(mouth[0],rest[0],u),lerp(mouth[1],rest[1],u))
    jaw=int(4*abs(math.sin((t-25.8)*11))) if 25.85<t<26.2 else (3 if 25.5<t<25.85 else 0)
    s=spr('freddy',arm=arm,jaw=jaw,tilt=int(2*math.sin(t*2)),mic=False,**({'hand':(round(hand[0]),round(hand[1]))} if hand else {}))
    put(im,s,fxx,FYF+int(1.2*abs(math.sin(t*2))),K)
    hc=(fxx+(hand[0]-70)*ke,FYF+(hand[1]-188)*ke) if hand else None
    if t<24.7: cupcake(d,cup[0],cup[1],1)
    elif t<25.25: cupcake(d,cup[0],cup[1],1) if t<25.0 or True else None
    elif t<26.1: cupcake(d,int(hc[0]),int(hc[1]-3),1,bitten=1 if t>25.85 else 0)
    foxy_at(im,50,404,K,flip=True,eye='on',lean=2,tilt=-2)
    return vig(im,.6)
# ---- roubo: o bico fecha de verdade sobre o gancho (bico de cima e de baixo por cima dele)
def _hook_mouth(im_,P,ang,x,FY,rot,bkw):
    hook_prop(im_,P,ang); put(im_,wc_overlay(x,FY,rot,**bkw),x,FY,K,rot=rot,sh=False)
def sc16(t,lt):   # 88.0–97.1
    fl=lightning(t,[89.4,92.9,94.4]); im=cove2(t,curt=seg(t,[(88,.12),(97,.18)]),fl=fl*.8); rain(im,t,(0,0,270,330),30,5)
    FX=205; FYF=392; kf=K*NORM['foxy']*CAM; sep=t>=94.14
    foxy_at(im,FX,FYF,K,rot=-2+1.2*math.sin(t*1.2),eye='off',crouch=6,lean=-3,hook=0,hv=not sep,tilt=int(2*math.sin(t*1.1)))
    shadow(im,FX,FYF,80)
    hp0=(FX+(21-70)*kf+4*HKS,FYF+(92-188)*kf+16*HKS)
    cuff0=hook_rod(hp0,0,10)                      # bico pega o gancho logo abaixo da mão
    FYW=399; RB=-7; CR=38; LN=16
    m0=wc_head(0,FYW,RB,CR,LN)[1]; XS=cuff0[0]-m0[0]-3
    if t<92.2: x=seg(t,[(90.0,-70),(92.2,XS-30)]); rot=-1.5*math.sin(t*8); crouch=0
    elif t<93.6: u=ease((t-92.2)/1.4); x=lerp(XS-30,XS,u); rot=lerp(0,RB,u); crouch=int(lerp(0,CR,u))
    elif t<94.14: x=XS; rot=RB; crouch=CR
    elif t<95.0: u=ease((t-94.14)/.86); x=lerp(XS,XS-20,u); rot=lerp(RB,-2,u); crouch=int(lerp(CR,0,u))
    else: x=seg(t,[(95.0,XS-20),(97.0,-90)]); rot=-2; crouch=0
    walking=(90.0<t<92.2) or t>95.0; ph=x/8*math.pi
    if x>-85:
        flinch=1 if (0<t-92.9<.4 or 0<t-94.4<.35) else 0
        tg=swing(x,FYW,rot,ph,amp=18) if walking else {0:rest(x,FYW,rot,0,sw=-3,out=12),1:rest(x,FYW,rot,1,sw=3,out=12)}
        if flinch: tg={0:rest(x,FYW,rot,0,drop=44,out=16),1:rest(x,FYW,rot,1,drop=44,out=16)}
        jaw=int(seg(t,[(92.2,2),(93.2,6),(93.9,9),(94.14,0),(95,0)])) if t<95 else 0
        bkw=dict(stain=True,jaw=jaw,lean=int(LN*(crouch/CR)),tilt=int(3*math.sin(t*40)*flinch),step=step_of(x,8) if walking else 0,crouch=crouch)
        mc=wc_head(x,FYW,rot,crouch,int(LN*(crouch/CR)))[1]
        between=None
        if sep:
            u=ease((t-94.14)/.4); ang=lerp(0,-90,u); Pm=hook_from_hand(mc,ang,34)
            between=lambda im_,P=Pm,a=ang:_hook_mouth(im_,P,a,x,FYW-(int(abs(math.sin(ph))*1.5) if walking else 0),rot,bkw)
        wc(im,x,FYW-int(abs(math.sin(ph))*1.5) if walking else FYW,rot,tg,between=between,**bkw)
    return vig(im,.55)
for n in ('sc3','sc5','sc14','sc15','sc16','sc17','sc18'): setattr(SCN_,n,globals()[n])
