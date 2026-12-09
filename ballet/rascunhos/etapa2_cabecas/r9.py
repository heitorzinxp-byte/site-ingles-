import sys; sys.path.insert(0,'.')
from rc import *
from heads import foxy_head, ballora_head
CRM=hx('#e6d9e0'); CRM2=hx('#bba9b8'); PKL=hx('#f08ab4')

def finger(r,base,tip,r0=11,r1=7,nail=True):
    r.part(r.ch([base,tip],r0,r1),CRM,k=2)
    mx=((base[0]+tip[0])/2,(base[1]+tip[1])/2)
    r.part(r.E(mx[0],mx[1],r0*0.62,r0*0.62),CRM2,flat=True,outline=False)   # junta
    if nail: r.part(r.E(tip[0],tip[1],r1+1,r1+1),PK,flat=True,outline=False)

def foxy():
    r=RC(1117,440); c=r.c
    # cauda
    r.part(r.ch([(345,520),(295,450),(245,370)],55,78),CRM,k=3)
    r.part(r.E(185,290,100,75)|r.G([(120,300),(240,250),(300,330),(250,400),(170,380)]),PK,k=3)
    r.part(r.G([(55,305),(125,285),(120,350),(70,365)]),PKD,k=2)
    for poly in([(205,235),(265,300),(245,335),(215,290)],[(145,290),(195,275),(185,335)],[(250,330),(300,390),(270,420)]):
        r.part(r.G(poly),hx('#f6e9f0'),outline=False,flat=True)
    # pernas com painéis
    for (x0,x1,sx) in((318,415,-1),(430,530,1)):
        r.part(r.G([(x0,625),(x1,625),(x1-3,750),(x0+4,750)]),CRM,k=4)
        r.part(r.G([(x0+12,645),(x1-12,645),(x1-14,730),(x0+14,730)]),CRM2,k=2,outline=False)
        r.part(r.G([(x0+6,748),(x1-6,748),(x1-8,782),(x0+8,782)]),CRM2,k=2)
        kn=(x0+(x1-x0)//2,806)
        r.part(r.E(kn[0],kn[1],(x1-x0)*0.42,26),PK,k=3)
        r.dot(kn[0]-18,796,PKL); r.dot(kn[0]-17,796,PKL)
        r.part(r.G([(x0-4,830),(x1-8,830),(x1-12,1030),(x0+2,1030)]) if sx<0 else r.G([(x0+8,830),(x1,830),(x1-4,1030),(x0+12,1030)]),CRM,k=4)
        mid=(x0+x1)//2
        r.c.put(r.L([(mid,840),(mid,1020)],1),CRM2)
        ox=(x0+6) if sx<0 else (x1-6)
        for yy in(885,918,952): r.part(r.E(ox,yy,9,9),BK,flat=True,outline=False)
        fx0,fx1=(x0-20,x0+98) if sx<0 else (x0-6,x0+108)
        r.part(r.G([(fx0+10,1030),(fx1-10,1030),(fx1,1095),(fx0,1095)]),CRM,k=4)
        n=5; w=(fx1-fx0)/n
        for i in range(n):
            r.c.put(r.L([(fx0+i*w+w/2,1066),(fx0+i*w+w/2,1090)],1),CRM2)
            r.part(r.G([(fx0+i*w+4,1084),(fx0+i*w+w-4,1084),(fx0+i*w+w-5,1096),(fx0+i*w+5,1096)]),PK,flat=True,outline=False)
    # pelve
    r.part(r.G([(318,520),(515,520),(522,608),(498,628),(335,628),(320,608)]),CRM,k=4)
    r.c.put(r.L([(330,560),(505,560)],1),CRM2)
    # tronco mais estreito
    r.part(r.G([(348,300),(515,300),(520,420),(512,525),(350,525),(345,420)]),CRM,k=4)
    r.part(r.G([(388,322),(496,322),(492,520),(392,520)]),PK,k=3)
    r.c.put(r.L([(441,322),(441,520)],1),PKD)
    r.part(r.E(450,362,40,40),hx('#f6f0f4'),k=2)
    r.part(r.E(450,362,30,30),hx('#6c6670'),flat=True)
    for i in range(-3,4):
        for j in range(-3,4):
            if (i+j)%2==0 and i*i+j*j<=9: r.dot(450+i*8,362+j*8,hx('#c9c2cc'))
    # braço direito do espectador (mão na cintura)
    r.part(r.E(552,320,38,26),CRM2,k=3)
    r.part(r.ch([(572,350),(618,438)],36,30),CRM,k=3)
    r.part(r.E(618,442,17,17),GR,k=2)
    r.part(r.ch([(618,442),(522,522)],28,24),CRM,k=3)
    r.c.put(r.L([(590,420),(560,470)],1),CRM2)
    r.part(r.G([(440,535),(528,525),(522,592),(448,602)]),PK,k=3)
    for i,(tx,ty) in enumerate([(372,650),(396,664),(422,668),(450,658)]):
        finger(r,(478-i*12,590),(tx,ty),12,8)
    # braço erguido acenando
    r.part(r.E(300,322,36,26),CRM2,k=3)
    r.part(r.ch([(298,372),(208,446)],40,32),CRM,k=3)
    r.part(r.E(212,462,17,16),GR,k=2)
    r.part(r.ch([(205,440),(140,292)],30,24),CRM,k=3)
    r.c.put(r.L([(172,350),(168,414)],1),CRM2)
    r.part(r.G([(102,270),(166,256),(172,314),(116,336)]),PK,k=3)
    for tip in((22,282),(40,236),(80,192),(128,186),(160,236)):
        finger(r,(135,276),tip,12,7)
    foxy_head(r)
    r.part(r.G([(438,302),(470,300),(472,326),(442,322)]),RED,k=2)
    r.part(r.G([(472,300),(504,292),(502,328),(472,326)]),RED,k=2)
    r.part(r.E(472,312,9,10),hx('#a82020'),flat=True)
    return c

def ballora():
    r=RC(1308,368); c=r.c
    NV=hx('#3f4f9c'); MGT=hx('#b82fc4'); GLD=hx('#f0a63a'); SKN=hx('#ecdfe5'); SK2=hx('#c3b2c4'); LIP=hx('#c8307a'); DK=hx('#3a3340')
    # pernas afunilando
    for (x0,x1,sx) in((278,362,-1),(405,490,1)):
        r.part(r.G([(x0,748),(x1,748),(x1-14,945),(x0+14,945)]),SKN,k=4)
        r.part(r.G([(x0+12,780),(x1-14,780),(x1-22,905),(x0+20,905)]),SK2,k=2,outline=False)
        kn=((x0+x1)//2,958)
        r.part(r.E(kn[0],kn[1],24,18),SK2,k=2)
        a0,a1=(x0+22,x1-10) if sx<0 else (x0+10,x1-22)
        r.part(r.G([(a0,985),(a1,985),(a1-6,1165),(a0+6,1165)]),SKN,k=3)
        r.part(r.G([(a0-4,985),(a1+4,985),(a1-2,1172),(a0+2,1172)]),NV,k=3)
        # losangos grandes escalonados mostram a pele
        row=0
        for yy in range(1002,1150,40):
            off=0 if row%2==0 else 18
            for xx in range(int(a0)+10+off,int(a1)-4,36):
                r.c.put(r.G([(xx,yy),(xx+13,yy+20),(xx,yy+40),(xx-13,yy+20)]),SKN)
            row+=1
        r.part(r.G([(a0-6,1165),(a1+6,1165),(a1+2,1184),(a0-2,1184)]),NV,k=2)
        fx=(a0+a1)//2
        r.part(r.G([(fx-38,1186),(fx+38,1186),(fx+30,1288),(fx-18,1296),(fx-34,1268)]),NV,k=3)
        r.part(r.G([(fx-32,1264),(fx-18,1296),(fx+2,1297),(fx-6,1262)]),SKN,k=1,outline=False)
        r.part(r.E(fx+(-24 if sx<0 else 26),1196,9,9),GLD,k=2)
    # short
    r.part(r.G([(292,690),(480,690),(484,745),(468,768),(302,768),(288,745)]),NV,k=3)
    # cintura e tronco estreitos
    r.part(r.G([(338,548),(438,548),(434,612),(344,612)]),SKN,k=3)
    r.c.put(r.L([(388,552),(388,608)],1),SK2)
    r.part(r.G([(308,458),(470,458),(478,520),(462,558),(388,574),(316,558),(300,520)]),SKN,k=4)
    for cx in(336,440):
        r.part(r.G([(cx-30,470),(cx+10 if cx<388 else cx+30,462),(cx+28 if cx>388 else cx+14,520),(cx+6,560),(cx-22,540),(cx-34,500)]) if cx<388 else r.G([(cx+30,470),(cx-10,462),(cx-28,520),(cx-6,560),(cx+22,540),(cx+34,500)]),NV,k=4)
        r.part(r.E(cx+(-8 if cx<388 else 8),488,9,16),hx('#8b9be0'),flat=True,outline=False)
    r.c.put(r.L([(388,458),(388,572)],1),SK2)
    # saia de pétalas arredondadas
    band=r.G([(208,634),(572,630),(578,664),(202,668)])
    petals=band
    for cx in(240,315,388,462,538):
        petals=petals|r.G([(cx-40,640),(cx-44,668),(cx-28,692),(cx,714),(cx+28,692),(cx+44,668),(cx+40,640)])
    skirt=petals
    r.part(skirt,MGT,k=4)
    for cx in(278,352,426,500):
        r.c.put(r.L([(cx,640),(cx,694)],1),ramp(MGT)['deep'])
    for bx,by in((176,690),(204,700),(268,704),(362,708),(461,706),(540,702),(592,692),(612,684)):
        tx=min(max(bx,215),565); ty=min(by-8,688)
        r.c.put(r.L([(tx,ty),(bx,by)],1),hx('#d8d0d8'))
        r.part(r.E(bx,by,10,10),GLD,k=3)
    # braços erguidos em V/arco
    for sx,(S,Ee,Wr) in((-1,((318,476),(258,236),(372,74))),(1,((458,476),(518,238),(418,74)))):
        r.part(r.ch([S,(Ee[0]+(S[0]-Ee[0])*0.1,330),Ee],30,32),SKN,k=3)
        r.part(r.ch([Ee,Wr],23,13),SKN,k=3)
        r.part(r.G([(Ee[0]-14,300),(Ee[0]+14,300),(Ee[0]+12,370),(Ee[0]-12,370)]),SK2,k=2,outline=False)
        r.part(r.E(Ee[0],Ee[1]+2,22,16),DK,k=2)           # junta do cotovelo
        r.part(r.E(S[0]+sx*6,S[1]+8,20,16),DK,k=2)        # junta do ombro
    r.part(r.G([(372,74),(395,40),(418,74),(410,98),(380,98)]),SKN,k=3)
    r.part(r.E(395,36,9,9),hx('#4a7ae0'),k=2)
    ballora_head(r)
    return c

if __name__=='__main__':
    R='/home/user/site-ingles-/ballet/referencias/'
    sheet([foxy()],3,'r9_foxy.png',[(R+'funtime_foxy_ref.jpg',1090)])
    sheet([ballora()],3,'r9_ballora.png',[(R+'ballora_ref.jpg',1250)])
