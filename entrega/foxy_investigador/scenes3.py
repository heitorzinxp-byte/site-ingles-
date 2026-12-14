import scenes as SCN_
from scenes import *
from lib import _C
from pxfont import pxtext
K=1.4
# ================= PIRATE COVE de verdade =================
def cove2(t,curt=.5,fl=0):
    im=Image.new('RGBA',(270,480),(10,8,16,255)); d=ImageDraw.Draw(im)
    # parede + piso de madeira
    base=img('cove_palco.png'); im.alpha_composite(base)
    d=ImageDraw.Draw(im)
    # mural do mar no fundo do palco: céu noturno, lua, ondas, mastro e vela
    d.rectangle([22,102,248,296],fill=(14,24,52)); 
    for y in range(102,200,2): d.line([(22,y),(248,y)],fill=(16+int((y-102)*.1),26+int((y-102)*.15),58+int((y-102)*.3)))
    d.ellipse([196,116,226,146],fill=(235,235,200)); d.ellipse([204,114,230,140],fill=(14,28,60))
    for i in range(30): d.point((22+(i*37)%226,104+(i*53)%80),fill=(220,220,255))
    for k in range(4):
        y=200+k*14; 
        for x in range(22,248,12): d.arc([x+int(3*math.sin(t*1.3+k+x*.1)),y,x+14+int(3*math.sin(t*1.3+k+x*.1)),y+8],0,180,fill=(40,80,140))
    d.rectangle([110,120,114,210],fill=(60,40,26)); d.polygon([(114,126),(164,150),(114,196)],fill=(180,170,150),outline=(60,40,26)); d.rectangle([108,206,170,222],fill=(70,44,26),outline=(30,18,10))
    d.rectangle([22,240,248,296],fill=(52,34,20)); 
    for x in range(22,248,18): d.line([(x,240),(x,296)],fill=(34,22,12))
    # baú do tesouro e barril
    d.rectangle([186,262,236,296],fill=(110,70,30),outline=(40,24,10),width=2); d.rectangle([186,262,236,274],fill=(140,92,40),outline=(40,24,10),width=2); d.rectangle([207,270,215,282],fill=(230,190,60),outline=(90,60,10))
    d.ellipse([34,256,70,296],fill=(90,58,30),outline=(36,22,10),width=2); d.line([(34,270),(70,270)],fill=(40,28,14),width=2); d.line([(34,282),(70,282)],fill=(40,28,14),width=2)
    # placa PIRATE COVE (cordas) e caveira
    d.line([(70,76),(80,64)],fill=(120,90,50)); d.line([(200,76),(190,64)],fill=(120,90,50))
    d.rectangle([66,66,204,98],fill=(110,72,34),outline=(40,24,10),width=3); pxtext(im,'PIRATE COVE',135,82,2,(255,214,64),(40,24,10)); 
    d.ellipse([20,70,40,90],fill=(235,235,225),outline=(0,0,0)); d.rectangle([26,88,34,96],fill=(235,235,225)); d.point((26,78),fill=(0,0,0)); d.point((34,78),fill=(0,0,0))
    im=tint(im,(.8,.86,1.15))
    sw=math.sin(t*1.1)*3; e=img('cove_cortina_esq.png'); dr=img('cove_cortina_dir.png')
    im.alpha_composite(tint(e,(.7,.7,.95)),(int(-70+curt*75+sw),0)); im.alpha_composite(tint(dr,(.7,.7,.95)),(int(210-curt*75-sw),0))
    return flash(im,fl)
SCN_.cove_bg=cove2
# ================= Pirate Cove 1: Foxy acorda =================
def sc1(t,lt):
    fl=lightning(t,[3.4,6.9]); im=cove2(t,curt=seg(t,[(0,.2),(2,.3),(6,.25),(8,.05)]),fl=fl*.6)
    FY=392
    eye='off' if t<1.12 else ('glow' if t<1.5 else 'on'); rise=ease((t-1.6)/1.0)
    if t<8.2:
        crouch=int(lerp(18,0,rise)); lean=int(lerp(-8,0,rise)); rot=lerp(-12,0,rise)
        tilt=int(seg(t,[(0,-4),(1.5,-4),(2.0,5),(2.9,-5),(3.6,0),(5.3,-7),(6.2,7),(7.0,0),(7.7,-5)]))
        # braço: 0 relaxado, 1 erguido (olha para o braço), 2 estendido (apalpa à procura)
        hook=int(seg(t,[(0,0),(2.9,0),(3.0,1),(5.2,1),(5.3,2),(5.9,0),(6.2,2),(6.7,0),(7.0,0)]))
        jaw=int(6+3*abs(math.sin(t*3))) if 3<t<6 else 6
        st=0
        if 5.5<t<7.7: st=[-1,0,1,0][int(t*3)%4]; lean+=int(4*math.sin(t*3))      # remexe, procurando pelo chão
        cr=crouch+(8 if 5.8<t<7.3 else 0)
        foxy_at(im,135,FY+int(2*math.sin(t*3)) if 5.5<t<7.7 else FY,K,rot=rot,eye=eye,crouch=cr,lean=lean,tilt=tilt,hook=hook,jaw=jaw,step=st)
        shadow(im,135,FY,80)
        if t<1.6: tex_zzz(im,t,175,FY-190)
    else:
        p=(t-8.2)/.9; st,bob=walk(t,2.2); foxy_at(im,lerp(135,330,ease(p)),FY+int(bob),K,flip=True,eye='on',step=st,lean=8)
    im=vig(im,.6)
    if 3.1<=t<5.3: z=lerp(1,1.8,ease((t-3.1)/.7)) if t<4.6 else lerp(1.8,1.0,ease((t-4.9)/.4)); im=zoom(im,max(1,z),90,230)
    if 4.35<t<4.5: im=ImageChops.offset(im,2,0)
    if t<2.6: title('00:00',70,130,(255,70,70),10,ease(t/.3)*(1-ease((t-2.2)/.4)))
    return im
# ================= Investigação: mural de cortiça (mesmo estilo do canal) =================
SUSP=[('tchica','TOY','CHICA',{}),('wchica','WITHERED','CHICA',{'arm':5}),('tfreddy','','FREDDY',{}),('bb','BALLOON','BOY',{}),('tbonnie','TOY','BONNIE',{}),('mangle','','MANGLE',{})]
def polaroid(im,x,y,k,l1,l2,ap=1.,glow=False,t=0):
    if ap<=0: return
    c=Image.new('RGBA',(60,80),(0,0,0,0)); d=ImageDraw.Draw(c)
    d.rectangle([5,5,57,77],fill=(30,22,16,90)); d.rectangle([2,2,54,74],fill=(240,238,228),outline=(70,60,50)); d.rectangle([6,6,50,48],fill=(10,8,18))
    s=spr(k[0],**k[3]); top=s.crop((0,0,s.width,int(s.height*.42))); kk=min(42/top.width,40/top.height); top=top.resize((max(1,int(top.width*kk)),max(1,int(top.height*kk))),NE); c.alpha_composite(top,(28-top.width//2,7+(40-top.height)//2))
    if l1: pxtext(c,l1,28,56,1,(40,26,20)); pxtext(c,l2,28,66,1,(40,26,20))
    else: pxtext(c,l2,28,61,1,(40,26,20))
    d.ellipse([24,-1,32,7],fill=(210,36,46),outline=(100,10,20)); d.point((26,1),fill=(255,170,170))
    if glow: d.rectangle([0,0,55,76],outline=(255,214,64),width=2)
    c=c.rotate([-2.5,1.5,-1.2,2.2,-1.8,1.6][int(x)//80%6],resample=NE,expand=True); im.alpha_composite(c,(int(x-3),int(y+(1-ap)*-14)))
def board(im,t,n,glow=-1,names=True):
    d=ImageDraw.Draw(im); d.rectangle([3,52,267,222],fill=(96,62,30),outline=(58,36,16),width=2); d.rectangle([8,57,262,217],fill=(184,128,62)); rr=random.Random(4)
    for _ in range(500): d.point((rr.randint(9,261),rr.randint(58,216)),fill=rr.choice([(150,100,46),(206,150,80),(130,86,36)]))
    d.rectangle([84,40,186,56],fill=(30,22,18),outline=(150,120,60)); pxtext(im,'SUSPEITOS',135,48,1,(255,214,64))
    for i,sp in enumerate(SUSP):
        if i<n: polaroid(im,16+(i%3)*84,66+(i//3)*76,sp,sp[1],sp[2],ap=cl((t-(11.9+.4*i))/.18) if n>=0 else 1,glow=(glow==i),t=t)
def sc2(t,lt):   # 9.1–14.6
    im=Image.open(WK+'/escritorio_freddy.png').convert('RGBA'); im=tint(im,(.9,.95,1.05)); board(im,t,6,glow=int((t-11.9)/.4) if 11.9<=t<14.3 else -1)
    # Foxy entra, para diante do mural e apresenta os suspeitos
    fx=lerp(-50,135,ease((t-9.1)/1.4)); st,bob=walk(t,2.4) if t<10.6 else (0,0)
    ph=int((t-11.9)/.4) if t>=11.9 else -1
    tilt=int(seg(t,[(10.6,0),(11.9,-6),(12.3,-3),(12.7,0),(13.1,3),(13.5,6),(13.9,7),(14.6,0)])); hook=1 if 11.8<t<14.4 else 0
    foxy_at(im,fx,470+int(bob),K,eye='on',step=st,tilt=tilt,lean=int(2*math.sin(t*1.4)),hook=hook,jaw=int(6+2*abs(math.sin(t*2.5))))
    if 9.14<=t<10.3: title('QUEM PEGOU?',300,92,(255,230,70),10,ease((t-9.14)/.15)*(1-ease((t-10.0)/.3)))
    return vig(im,.6)
# ================= Toy Chica: bandeja =================
def sc3(t,lt):   # 14.6–19.6
    im=kitchen_bg(t); lt=t-14.6
    arm=int(seg(t,[(14.6,2),(16.6,2),(16.7,1),(17.6,1),(17.7,2),(18.3,2),(18.4,5),(19.6,5)])); face_l=17.74<=t<18.35
    bob=int(1.5*math.sin(t*3)); step=[-1,0,1,0][int(t*2.4)%4] if (14.6<t<15.6) else 0
    s=spr('tchica',arm=arm,mood='smile',step=step,tilt=int(seg(t,[(14.6,0),(16.3,3),(17.7,-5),(18.4,5),(19.6,0)])))
    put(im,s,185,356+bob,K,flip=(18.35<t<19.4),rot=2*math.sin(t*2))
    counter(im,100,270,310); lift=int(10*ease((t-14.8)/.5)*(1-ease((t-17.6)/.4)) )
    tray(im,160,306-lift,2,t)
    foxy_at(im,34,404,K,flip=True,eye='on',tilt=int(seg(t,[(14.6,0),(17.0,-3),(18.2,3),(19.6,0)])),lean=2)
    return vig(im,.6)
def sc4(t,lt,rewind=False):  # Withered Chica na tempestade 19.6–23.1
    fl=lightning(t,[20.3,22.0]); im=corr_view(380,dim=.8); window(im,t,60,150,fl=fl); im=flash(im,fl*.35)
    look=int(seg(t,[(19.6,0),(20.8,-6),(21.4,0),(22.2,-6),(23.1,0)])); scare=1 if (0<t-20.3<.5 or 0<t-22<.5) else 0
    s=spr('wchica',arm=4,stain=True,tilt=look//2,lean=-4*scare,crouch=4*scare,jaw=2)
    put(im,s,175,392+int(1.2*math.sin(t*4)),K,rot=(1.5*math.sin(t*34)*(1 if scare else .25)))
    shadow(im,175,392,70); foxy_at(im,34,404,K,flip=True,eye='on',lean=2)
    return vig(im,.6)
def sc5(t,lt):   # Freddy arruma o palco e come 23.1–26.4
    im=salao_view(270,dim=.9); d=ImageDraw.Draw(im)
    px=int(150+14*ease((t-23.6)/.6)) if t<24.6 else 164
    d.rectangle([px,225,px+26,258],fill=(150,110,60),outline=(60,40,20)); d.rectangle([px+8,212,px+18,225],fill=(190,60,60),outline=(60,20,20))
    arm=int(seg(t,[(23.1,0),(23.5,3),(24.5,3),(24.6,0),(24.7,1),(25.9,1),(26.0,0)])); ch=int(3*abs(math.sin((t-25.2)*10))) if 25.2<t<26.3 else 0
    d.rectangle([70,330,130,340],fill=(120,80,44),outline=(60,40,20))
    fxx=int(seg(t,[(23.1,170),(24.6,170),(24.9,150),(25.9,150),(26.4,150)]))
    s=spr('tfreddy',arm=arm,jaw=ch,tilt=int(2*math.sin(t*2)),lean=int(seg(t,[(23.1,0),(23.6,4),(24.6,4),(24.8,-2),(26.4,0)]))); put(im,s,fxx,398+int(1.5*abs(math.sin(t*2))),K)
    if t<24.7: cupcake(d,100,324,1)
    elif t<25.3:
        a=ease((t-24.7)/.6); cupcake(d,int(lerp(100,fxx-4,a)),int(lerp(324,300,a)),1)
    elif t<26.0: cupcake(d,fxx-6,296,1,bitten=1)
    else: cupcake(d,fxx-6,296+int(10*ease((t-26.0)/.3)),1,bitten=1)
    foxy_at(im,34,404,K,flip=True,eye='on',lean=2,tilt=-2)
    return vig(im,.6)
def sc6(t,lt):   # lanternas 26.4–32.5
    im=salao_view(0,dim=.35); bx,tbx=58,214
    a1=seg(t,[(26.4,.7),(28.5,.45),(30.2,.15),(32.5,.05)])+.15*math.sin(t*1.3); a2=math.pi-seg(t,[(26.4,.55),(28.5,.8),(30.2,.2),(32.5,.12)])
    beam(im,bx+26,338,a1,190); beam(im,tbx-26,322,a2,190)
    cross=30.2<=t<31.4; jump=int(10*abs(math.sin((t-30.2)*9))) if 30.2<=t<30.65 else 0
    s=spr('bb',arms='hold',mouth='smile' if not cross else 'open',balloon=False,jump=0); bs=spr('tbonnie',arm=1,tilt=(3 if cross else int(2*math.sin(t*2))),mood='smile' if not cross else 'shock')
    put(im,s,bx,396+int(2*abs(math.sin(t*2.3)))-jump,K,rot=2*math.sin(t*2.3)+(5 if cross else 0)); put(im,bs,tbx,396+int(2*abs(math.sin(t*2.7+1)))-jump,K,flip=True,rot=2*math.sin(t*2.7)-(5 if cross else 0))
    d=ImageDraw.Draw(im); d.ellipse([bx+22,333,bx+30,342],fill=(255,255,255)); d.ellipse([tbx-30,317,tbx-22,326],fill=(255,255,255))
    if cross: pxtext(im,'?',bx+10,200,3,(255,230,70),(0,0,0)); pxtext(im,'!',tbx-10,200,3,(255,230,70),(0,0,0))
    foxy_at(im,-6,420,K,flip=True,eye='on',lean=2)
    return vig(im,.7)
def sc7(t,lt):   # Mangle observa 32.5–37.5
    im=kitchen_bg(t); d=ImageDraw.Draw(im); d.rectangle([196,120,262,330],fill=(10,8,12),outline=(60,44,30),width=3); counter(im,20,170,330)
    s=spr('tchica',arm=int(seg(t,[(32.5,2),(34,5),(35,2),(36,1),(37.5,2)])),tilt=int(3*math.sin(t*2.4)),mood='smile'); put(im,s,95,356,K,rot=1.5*math.sin(t*3))
    d=ImageDraw.Draw(im); d.ellipse([85,300,115,310],fill=(220,220,230),outline=(90,90,100)); 
    wob=int(4*math.sin(t*4)) ; d.line([(100,304),(100+wob,300)],fill=(200,200,210),width=2)   # colher mexendo
    m=spr('mangle',sway=int(3*math.sin(t*1.7)),jaw=0)
    put(im,m,226,356,K,rot=-6+5*math.sin(t*1.2)+(4 if 34.4<t<35.8 else 0),flip=True)
    return vig(im,.65)
for n in ('sc1','sc2','sc3','sc4','sc5','sc6','sc7'): setattr(SCN_,n,globals()[n])
