import sys, math; sys.path.insert(0,'.')
from pxlib import *
K=3.2; W=260; SK=4.25/3.2
class RC:
    """desenha em coordenadas da imagem de referência; converte para o canvas lógico"""
    def __init__(s,h,xc):
        s.c=Canvas(W,int(h/K)+6); s.xc=xc
    def X(s,x): return W/2+(x-s.xc)/K
    def Y(s,y): return y/K+2
    def P(s,pts): return [(s.X(x),s.Y(y)) for x,y in pts]
    def E(s,cx,cy,rx,ry): return s.c.ell(s.X(cx),s.Y(cy),rx/K,ry/K)
    def G(s,pts): return s.c.poly(s.P(pts))
    def C(s,p0,p1,r0,r1): return s.c.cap(s.P([p0])[0],s.P([p1])[0],r0/K,r1/K)
    def L(s,pts,w=1): return s.c.line(s.P(pts),max(1,round(w*SK)))
    def dot(s,x,y,col):
        X=int(s.X(x));Y=int(s.Y(y))
        for dx in(0,1):
            for dy in(0,1): s.c.px(X+dx,Y+dy,col)
    def ch(s,pts,r0,r1):
        m=None;n=len(pts)-1
        for i in range(n):
            a=r0+(r1-r0)*i/n; b=r0+(r1-r0)*(i+1)/n
            mm=s.C(pts[i],pts[i+1],a,b); m=mm if m is None else m|mm
        return m
    def part(s,m,col,**kw):
        if not kw.get('flat'): kw['k']='auto'
        return s.c.part(m,col,**kw)

CRM=hx('#efe5ea'); CRM2=hx('#d9cbd4'); PK=hx('#e0508f'); PKD=hx('#9c2a62'); BK=hx('#1a1520'); GR=hx('#5e5864'); AMB=hx('#eaa22e'); RED=hx('#d8302c')

def foxy():
    r=RC(1117,440); c=r.c
    # ---- cauda
    r.part(r.ch([(345,520),(295,450),(245,370)],55,78),CRM,k=3)
    r.part(r.E(185,290,100,75)|r.G([(120,300),(240,250),(300,330),(250,400),(170,380)]),PK,k=3)
    r.part(r.G([(55,305),(125,285),(120,350),(70,365)]),PKD,k=2)
    for poly in([(205,235),(265,300),(245,335),(215,290)],[(145,290),(195,275),(185,335)],[(250,330),(300,390),(270,420)]):
        r.part(r.G(poly),hx('#f6e9f0'),outline=False,flat=True)
    # ---- pernas
    for (x0,x1,sx) in((318,415,-1),(430,530,1)):
        r.part(r.G([(x0,625),(x1,625),(x1-3,750),(x0+4,750)]),CRM)
        r.c.put(r.L([(x0+8,640),(x0+8,735)],1),CRM2)
        r.part(r.G([(x0+6,748),(x1-6,748),(x1-8,782),(x0+8,782)]),CRM2,k=2)
        kn=(x0+(x1-x0)//2,806)
        r.part(r.E(kn[0],kn[1],(x1-x0)*0.42,26),PK,k=3)
        r.part(r.G([(x0-4,830),(x1-8,830),(x1-12,1030),(x0+2,1030)]) if sx<0 else r.G([(x0+8,830),(x1-0,830),(x1-4,1030),(x0+12,1030)]),CRM)
        mid=(x0+x1)//2
        r.c.put(r.L([(mid,840),(mid,1020)],1),CRM2)
        ox=(x0+6) if sx<0 else (x1-6)
        for yy in(885,918,952): r.part(r.E(ox,yy,9,9),BK,flat=True,outline=False)
        # pé com 5 dedos e unhas rosa
        fx0,fx1=(x0-20,x0+98) if sx<0 else (x0-6,x0+108)
        r.part(r.G([(fx0+10,1030),(fx1-10,1030),(fx1,1095),(fx0,1095)]),CRM)
        n=5; w=(fx1-fx0)/n
        for i in range(n):
            r.c.put(r.L([(fx0+i*w+w/2,1070),(fx0+i*w+w/2,1092)],1),CRM2)
            r.part(r.G([(fx0+i*w+4,1086),(fx0+i*w+w-4,1086),(fx0+i*w+w-5,1096),(fx0+i*w+5,1096)]),PK,flat=True,outline=False)
    # ---- pelve e tronco
    r.part(r.G([(310,520),(520,520),(528,608),(500,628),(332,628),(312,608)]),CRM)
    r.part(r.G([(335,300),(522,300),(528,420),(518,525),(338,525),(333,420)]),CRM)
    r.part(r.G([(385,322),(498,322),(494,520),(390,520)]),PK,k=3)
    r.c.put(r.L([(441,322),(441,520)],1),PKD)
    # alto-falante circular
    r.part(r.E(450,362,40,40),hx('#f6f0f4'),k=2)
    r.part(r.E(450,362,30,30),hx('#6c6670'),outline=True,flat=True)
    for i in range(-3,4):
        for j in range(-3,4):
            if (i+j)%2==0 and i*i+j*j<=9: r.c.px(int(r.X(450+i*8)),int(r.Y(362+j*8)),hx('#c9c2cc'))
    # ---- ombro/braço da direita do espectador (mão na cintura)
    r.part(r.E(550,318,42,28),CRM,k=3)
    r.part(r.ch([(575,350),(622,440)],44,34),CRM)
    r.part(r.E(620,445,24,24),GR,k=2)
    r.part(r.ch([(620,445),(520,525)],32,27),CRM)
    r.part(r.G([(440,535),(528,525),(522,592),(448,602)]),PK,k=3)
    for i,(tx,ty) in enumerate([(372,640),(398,652),(425,655),(452,648)]):
        r.part(r.ch([(470-i*10,592),(tx,ty)],11,7),CRM,k=2)
        r.part(r.E(tx-3,ty+4,6,8),PK,flat=True,outline=False)
    # ---- laço
    # ---- braço erguido (acenando)
    r.part(r.E(300,322,38,28),CRM,k=3)
    r.part(r.ch([(298,372),(205,445)],48,38),CRM)
    r.part(r.E(212,460,24,22),GR,k=2)
    r.part(r.ch([(205,440),(140,290)],36,28),CRM)
    r.c.put(r.L([(165,350),(165,420)],1),CRM2)
    r.part(r.G([(100,268),(165,255),(172,312),(115,334)]),PK,k=3)
    for tip,w in(((25,280),9),((42,238),9),((82,196),9),((128,190),9),((158,240),9)):
        base=(135,275)
        r.part(r.ch([base,tip],11,6),CRM,k=2)
        r.part(r.E(tip[0],tip[1],8,8),PK,flat=True,outline=False)
    # ---- orelhas
    r.part(r.G([(212,92),(225,45),(275,38),(306,98),(286,128),(236,118)]),CRM)
    r.part(r.G([(232,88),(245,62),(275,62),(290,100),(262,112)]),PK,k=3,outline=False)
    r.part(r.G([(468,48),(505,12),(558,10),(574,58),(548,100),(495,98)]),CRM)
    r.part(r.G([(490,50),(516,30),(550,30),(552,62),(534,82),(508,80)]),PK,k=3,outline=False)
    # ---- cabeça
    r.part(r.E(422,168,128,108),CRM)
    r.part(r.G([(338,205),(505,198),(486,290),(402,326),(348,276)]),PK,k=3)
    r.part(r.E(478,190,24,24),PK,k=3); r.part(r.E(332,238,22,22),PK,k=3)
    r.c.put(r.L([(412,68),(406,204)],1),CRM2)
    # focinho: nariz e pintinhas
    r.part(r.G([(352,208),(402,204),(396,240),(372,250),(352,236)]),BK,flat=True)
    r.c.px(int(r.X(372)),int(r.Y(214)),hx('#8a8095'))
    for dx,dy in((352,262),(380,268),(405,260),(420,270),(365,285)): r.c.px(int(r.X(dx)),int(r.Y(dy)),hx('#6b2f8a'))
    # boca aberta com dentes
    r.part(r.G([(366,266),(452,240),(474,274),(446,312),(386,308)]),hx('#241220'),flat=True)
    for i in range(7):
        tx=370+i*14
        r.c.put(r.G([(tx,266-i*3),(tx+12,262-i*3),(tx+6,282-i*3)]),hx('#f6f0f4'))
        r.c.put(r.G([(tx+4,308-i*1),(tx+16,304-i*1),(tx+10,290-i*1)]),hx('#f6f0f4'))
    # olhos âmbar
    for (ex,ey,rx,ry,ir) in((362,180,42,38,21),(425,152,50,42,25)):
        r.part(r.E(ex,ey,rx,ry),hx('#3a2430'),k=2)
        r.part(r.E(ex,ey,ir,ir),AMB,outline=False,k=2)
        r.part(r.E(ex,ey,ir*0.45,ir*0.45),BK,outline=False,flat=True)
        r.c.px(int(r.X(ex-ir*0.35)),int(r.Y(ey-ir*0.4)),hx('#ffffff'))
        r.c.px(int(r.X(ex-ir*0.35))+1,int(r.Y(ey-ir*0.4)),hx('#ffffff'))
    r.c.put(r.L([(318,138),(350,126),(388,132)],2),PKD); r.c.put(r.L([(396,110),(430,98),(470,106)],2),PKD)
    # cacho de antena
    r.c.put(r.L([(382,62),(386,42),(402,28)],1),CRM2)
    # gravata-borboleta
    r.part(r.G([(438,302),(470,300),(472,326),(442,322)]),RED,k=2)
    r.part(r.G([(472,300),(504,292),(502,328),(472,326)]),RED,k=2)
    r.part(r.E(472,312,9,10),hx('#a82020'),flat=True)
    return c

def ballora():
    r=RC(1308,368); c=r.c
    NV=hx('#3f4f9c'); MGT=hx('#b82fc4'); GLD=hx('#f0a63a'); SKN=hx('#f1e6ea'); SK2=hx('#cfc0cf'); LIP=hx('#c8307a')
    # ---- pernas
    for (x0,x1,sx) in((278,360,-1),(405,490,1)):
        r.part(r.G([(x0,748),(x1,748),(x1-6,945),(x0+6,945)]),SKN)
        r.part(r.G([(x0+8,775),(x1-10,775),(x1-12,905),(x0+10,905)]),SK2,k=2,outline=False)
        r.c.put(r.L([(x0+8,745),(x0+8,945)],1),SK2)
        kn=((x0+x1)//2,958)
        r.part(r.E(kn[0],kn[1],30,20),SK2,k=2)
        # caneleira de losangos azul
        a0,a1=(x0+16,x1-8) if sx<0 else (x0+8,x1-16)
        r.part(r.G([(a0,985),(a1,985),(a1-6,1165),(a0+6,1165)]),SKN)
        r.part(r.G([(a0-2,985),(a1+2,985),(a1-4,1170),(a0+4,1170)]),NV,k=3,outline=True)
        # janelas do losango (mostram a pele)
        for yy in range(1000,1150,34):
            for xx in range(int(a0)+12,int(a1)-6,26):
                r.c.put(r.G([(xx,yy),(xx+10,yy+16),(xx,yy+32),(xx-10,yy+16)]),SKN)
        r.part(r.G([(a0-4,1165),(a1+4,1165),(a1,1182),(a0,1182)]),NV,k=2)
        # sapatilha de ponta azul
        fx=(a0+a1)//2
        r.part(r.G([(fx-38,1185),(fx+38,1185),(fx+30,1290),(fx-20,1295),(fx-34,1270)]),NV,k=3)
        r.part(r.G([(fx-34,1262),(fx-20,1295),(fx,1296),(fx-8,1262)]),SKN,k=1,outline=False)
        r.part(r.E(fx+(-25 if sx<0 else 28),1195,9,9),GLD,k=2)
    # ---- short azul
    r.part(r.G([(290,690),(482,690),(486,745),(470,768),(300,768),(286,745)]),NV,k=3)
    # ---- cintura e tronco
    r.part(r.G([(335,545),(440,545),(436,610),(342,610)]),SKN)
    r.c.put(r.L([(388,550),(388,605)],1),SK2)
    r.part(r.G([(298,455),(482,455),(488,520),(470,560),(388,575),(305,560),(292,520)]),SKN)
    r.part(r.E(325,492,30,48),NV,k=3); r.part(r.E(452,492,30,48),NV,k=3)
    r.part(r.E(325,478,10,18),hx('#8b9be0'),flat=True,outline=False); r.part(r.E(452,478,10,18),hx('#8b9be0'),flat=True,outline=False)
    r.c.put(r.L([(388,455),(388,570)],1),SK2)
    # ---- saia magenta de pétalas com bolinhas douradas
    tips=[(205,690),(262,700),(362,706),(460,704),(545,700),(592,690)]
    petal=r.G([(200,632),(560,628),(600,676)]+[(x,y) for x,y in tips[::-1]][:0]+[(545,690),(500,640),(460,700),(412,640),(362,706),(312,640),(262,696),(230,650),(200,690),(180,672)])
    r.part(r.G([(205,640),(575,634),(590,684),(545,700),(520,650),(460,704),(410,648),(362,708),(315,650),(262,700),(232,656),(205,692),(178,680)]),MGT,k=4)
    for x in(262,362,460,545,205):
        r.c.put(r.L([(x,640),(x,690)],1),ramp(MGT)['deep'])
    for (bx,by,tx,ty) in((172,688,205,692),(200,698,232,660),(266,702,262,700),(362,706,362,708),(461,704,460,704),(545,700,545,700),(598,690,575,680),(582,676,560,672)):
        r.c.put(r.L([(tx,ty),(bx,by)],1),hx('#d8d0d8'))
        r.part(r.E(bx,by,11,11),GLD,k=3)
    # ---- braços erguidos
    for sx,(S,E_,Wr) in((-1,((305,478),(255,235),(372,70))),(1,((470,478),(520,238),(415,70)))):
        r.part(r.ch([S,(S[0]-sx*30*-1*-1+0,360),E_],34,36),SKN)
        r.part(r.ch([E_,Wr],24,14),SKN)
        # painéis e juntas
        r.part(r.G([(E_[0]-18,300),(E_[0]+18,300),(E_[0]+16,380),(E_[0]-16,380)]),SK2,k=2,outline=False) if sx<0 else r.part(r.G([(E_[0]-18,300),(E_[0]+18,300),(E_[0]+16,380),(E_[0]-16,380)]),SK2,k=2,outline=False)
        r.part(r.E(E_[0]+sx*3,E_[1]+4,30,30),SK2,k=2)
        r.part(r.E(S[0]-sx*4,S[1]-10,36,26),hx('#3a3340'),k=2)
    # mãos juntas e gema azul
    r.part(r.G([(370,70),(395,38),(420,70),(410,95),(380,95)]),SKN,k=2)
    r.part(r.E(395,38,10,10),hx('#4a7ae0'),k=2)
    # ---- pescoço
    r.part(r.G([(362,398),(414,398),(410,440),(366,440)]),hx('#3a3340'),k=2)
    # ---- cabeça: cabelo azul e coque
    r.part(r.E(388,205,34,26),NV,k=3)
    r.part(r.E(388,250,72,52),NV,k=3)
    r.part(r.E(388,328,68,86),SKN)
    # orelhas e brincos
    for sx in(-1,1):
        ex=388+sx*76
        r.part(r.E(ex,318,14,22),SKN,k=2)
        r.part(r.E(ex+sx*(-4),345,9,9),GLD,k=2)
    # franja/cabelo cobrindo testa
    r.part(r.G([(318,300),(322,236),(388,206),(452,236),(458,300),(430,268),(388,262),(346,268)]),NV,k=3)
    r.c.put(r.L([(388,210),(388,262)],1),hx('#25295a'))
    # olhos fechados: pálpebra azul + cílios
    for ex,sx in((360,-1),(420,1)):
        r.c.put(r.L([(ex-32,300),(ex,310),(ex+32,298)],2),BK)
        r.c.put(r.L([(ex-30,285),(ex,274),(ex+30,284)],3),NV)
        for k in range(-3,4): r.c.put(r.L([(ex+k*9,306+abs(k)),(ex+k*10+sx*2,322+abs(k)*2)],1),BK)
    # bochechas, nariz e boca costurada
    r.part(r.E(338,348,17,17),hx('#d0409a'),flat=True,outline=False); r.part(r.E(440,348,17,17),hx('#d0409a'),flat=True,outline=False)
    r.part(r.G([(342,372),(388,362),(434,372),(420,392),(388,398),(358,392)]),LIP,k=3)
    r.part(r.G([(356,376),(388,372),(420,376),(412,388),(388,391),(364,388)]),hx('#2a1626'),flat=True,outline=False)
    for xx in range(362,420,8): r.c.put(r.L([(xx,376),(xx,388)],1),hx('#e8e0e8'))
    r.c.px(int(r.X(388)),int(r.Y(345)),hx('#c9a0b0'))
    return c

def sheet(chars,scale,out,refs=None):
    pad=24
    imgs=[ch.img() for ch in chars]
    rimgs=[]
    if refs:
        for p,h in refs:
            im=Image.open(p).convert('RGB'); sc=h/im.height; rimgs.append(im.resize((int(im.width*sc),h),Image.LANCZOS))
    hh=max(i.height for i in imgs)*scale+pad*2
    w=sum(i.width*scale for i in imgs)+sum(r_.width for r_ in rimgs)+pad*(len(imgs)+len(rimgs)+1)
    bg=Image.new('RGB',(w,hh),(21,21,31)); x=pad
    for i in range(len(imgs)):
        if rimgs: bg.paste(rimgs[i],(x,pad)); x+=rimgs[i].width+pad
        big=imgs[i].resize((imgs[i].width*scale,imgs[i].height*scale),Image.NEAREST); bg.paste(big,(x,pad),big); x+=big.width+pad
    bg.save(out)
if __name__=='__main__':
    R='/home/user/site-ingles-/ballet/referencias/'
    sheet([foxy()],4,'r5_foxy.png',[(R+'funtime_foxy_ref.jpg',1090)])
    sheet([ballora()],4,'r5_ballora.png',[(R+'ballora_ref.jpg',1250)])
