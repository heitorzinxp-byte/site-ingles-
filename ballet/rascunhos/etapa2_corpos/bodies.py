import sys; sys.path.insert(0,'.')
from heads import *

GRAY=hx('#8c8795')

def finger(r,base,tip,r0=10,r1=6,nail=PKD,joints=2):
    r.part(r.ch([base,tip],r0,r1),CRM,k=2)
    for j in range(1,joints+1):
        t=j/(joints+1); p=(base[0]+(tip[0]-base[0])*t,base[1]+(tip[1]-base[1])*t)
        r.c.put(r.E(p[0],p[1],r0*0.45,r0*0.45),CRM2)
    r.part(r.E(tip[0],tip[1],r1,r1*1.1),nail,flat=True,outline=False)

def foxy_body(r):
    c=r.c
    # ---------- cauda fofa: bulbo rosa, base creme, listras brancas, ponta curva escura
    r.part(r.ch([(345,525),(295,455),(245,375)],55,78),CRM)
    r.part(S(r,[(100,300),(190,236),(268,258),(306,330),(262,408),(176,392),(112,350)],n=6),PK)
    r.part(S(r,[(48,318),(104,268),(150,260),(120,300),(96,338),(66,352)],n=5),PKD)
    for poly in([(205,240),(268,300),(246,338),(214,292)],[(146,292),(196,276),(184,336)],[(252,330),(302,392),(272,424)]):
        r.part(r.G(poly),hx('#f6e9f0'),outline=False,flat=True)
    # ---------- pernas (placas, joelheira rosa, rebites, pé com 4 dedos)
    for (x0,x1,sx) in((318,418,-1),(428,530,1)):
        r.part(S(r,[(x0,630),(x1,630),(x1-2,752),(x0+2,752)],n=4),CRM)
        r.part(S(r,[(x0+12,646),(x1-12,646),(x1-14,736),(x0+14,736)],n=4),CRM2,flat=True,outline=False)
        r.c.put(r.L([(x0+(x1-x0)//2,640),(x0+(x1-x0)//2,744)],1),CRM2)
        r.part(r.G([(x0+8,750),(x1-8,750),(x1-10,786),(x0+10,786)]),CRM2)             # anel cinza do joelho
        kn=(x0+(x1-x0)//2,806)
        r.part(S(r,[(x0+2,794),(x1-2,794),(x1+2,818),(x1-6,832),(x0+6,832),(x0-2,818)],n=6),PK)  # joelheira rosa
        r.part(S(r,[(x0+14,836),(x1-14,836),(x1-14,1028),(x0+14,1028)],n=3),CRM) if False else None
        sh0,sh1=(x0-2,x1-10) if sx<0 else (x0+10,x1+2)
        r.part(S(r,[(sh0,836),(sh1,836),(sh1-4,1030),(sh0+4,1030)],n=3),CRM)
        mid=(sh0+sh1)//2
        r.c.put(r.L([(mid,846),(mid,1020)],1),CRM2)
        ox=(sh0+8) if sx<0 else (sh1-8)
        for yy in(892,925,958): r.part(r.E(ox,yy,8,8),BK,flat=True,outline=False)
        fx0,fx1=(sh0-24,sh0+96) if sx<0 else (sh0-6,sh0+114)
        r.part(S(r,[(fx0+14,1030),(fx1-14,1030),(fx1,1076),(fx1-6,1098),(fx0+6,1098),(fx0,1076)],n=5),CRM)
        n=4; w=(fx1-fx0-8)/n
        for i in range(n):
            tx=fx0+4+i*w
            r.c.put(r.L([(tx+w,1060),(tx+w,1094)],1),CRM2)
            r.part(S(r,[(tx+5,1084),(tx+w-5,1084),(tx+w-6,1099),(tx+6,1099)],n=3),PKD,flat=True,outline=False)
    # ---------- pelve com painel rosa
    r.part(S(r,[(320,524),(516,524),(524,606),(500,630),(336,630),(318,606)],n=5),CRM)
    r.part(S(r,[(360,534),(480,534),(496,566),(470,606),(380,606),(350,570)],n=6),PK)
    r.c.put(r.L([(318,560),(352,566)],1),CRM2); r.c.put(r.L([(488,566),(522,560)],1),CRM2)
    # ---------- tronco: placas laterais creme, faixa central rosa, alto-falante
    r.part(S(r,[(346,302),(516,302),(524,430),(514,528),(350,528),(342,430)],n=5),CRM)
    r.part(S(r,[(384,322),(498,322),(494,420),(484,526),(396,526),(388,420)],n=6),PK)
    r.c.put(r.L([(441,330),(441,524)],1),PKD)
    r.part(r.E(450,364,40,40),hx('#f6f0f4')); r.part(r.E(450,364,30,30),hx('#8a8494'),flat=True)
    r.part(r.E(450,364,19,19),hx('#d9d3dd'),flat=True,outline=False); r.dot(442,356,hx('#ffffff'))
    # ---------- braço direito do espectador (mão na cintura)
    r.part(r.E(552,320,40,28),CRM2)
    r.part(S(r,[(540,330),(600,340),(630,430),(610,458),(560,420)],n=6) ,CRM)
    r.part(r.E(616,444,18,18),GRAY)
    r.part(r.ch([(616,444),(522,526)],29,24),CRM)
    r.c.put(r.L([(596,430),(556,478)],1),CRM2)
    r.part(S(r,[(440,538),(528,526),(530,590),(450,604)],n=5),PK)
    for i,(tx,ty) in enumerate([(376,654),(398,668),(424,672),(452,662)]):
        finger(r,(478-i*12,596),(tx,ty),11,7,joints=1)
    # ---------- braço erguido acenando
    r.part(r.E(300,322,38,28),CRM2)
    r.part(r.ch([(298,376),(208,448)],41,33),CRM)
    r.part(r.E(212,464,18,17),GRAY)
    r.part(r.ch([(205,440),(142,292)],31,25),CRM)
    r.c.put(r.L([(172,352),(168,416)],1),CRM2)
    r.part(S(r,[(104,272),(168,256),(176,318),(116,338)],n=5),PK)
    for tip,w in(((20,286),0),((38,236),0),((80,190),0),((130,184),0),((166,234),0)):
        finger(r,(136,278),tip,11,6,joints=2)
    # ---------- cabeça e gravata
    foxy_head(r)
    r.part(S(r,[(436,302),(470,298),(474,328),(440,326)],n=3),RED)
    r.part(S(r,[(474,298),(508,290),(506,332),(474,328)],n=3),RED)
    r.part(r.E(473,313,9,10),hx('#a82020'),flat=True)
    return c

def foxy():
    r=RC(1117,440); foxy_body(r); return r.c

NVL=hx('#5d6fc4'); MG=hx('#b82fc4')
def ballora_body(r):
    c=r.c
    # ---------- pernas: coxas largas com painel lilás, joelho, caneleira de treliça, sapatilha de ponta
    for (x0,x1,sx) in((280,364,-1),(404,488,1)):
        r.part(S(r,[(x0,750),(x1,750),(x1-14,946),(x0+14,946)],n=4),SKN)
        r.part(S(r,[(x0+(10 if sx<0 else 34),784),(x1-(34 if sx<0 else 10),784),(x1-(30 if sx<0 else 12),900),(x0+(14 if sx<0 else 30),900)],n=3),SK2,flat=True,outline=False)
        r.c.put(r.L([((x0+x1)//2,758),((x0+x1)//2,940)],1),SK2)
        kn=((x0+x1)//2,960)
        r.part(r.E(kn[0],kn[1],24,17),SK2)
        a0,a1=(x0+22,x1-10) if sx<0 else (x0+10,x1-22)
        # caneleira: pele por baixo + faixas diagonais azuis cruzadas
        boot=S(r,[(a0,988),(a1,988),(a1-4,1166),(a0+4,1166)],n=3)
        r.part(boot,SKN)
        diag=None
        for off in range(-200,200,44):
            for sgn in(1,-1):
                if sgn>0: pts=[(a0+off,988),(a0+off+120,1166)]
                else: pts=[(a1-off,988),(a1-off-120,1166)]
                m=r.L(pts,3); diag=m if diag is None else (diag|m)
        r.c.put(diag&boot,NV)
        r.c.put(r.dil(r.dil(diag&boot)) if False else (diag&boot),NV)
        r.part(r.G([(a0-3,984),(a1+3,984),(a1+3,1004),(a0-3,1004)]),NV)      # borda de cima
        r.part(r.G([(a0,1150),(a1,1150),(a1+3,1176),(a0-3,1176)]),NV)         # borda de baixo
        fx=(a0+a1)//2
        r.part(S(r,[(fx-40,1190),(fx+40,1190),(fx+36,1250),(fx+22,1292),(fx-16,1300),(fx-34,1262)],n=5),NV)
        r.part(S(r,[(fx-30,1268),(fx-16,1300),(fx+4,1299),(fx-2,1268)],n=3),hx('#ece4f0'),flat=True,outline=False)
        r.part(r.E(fx+(-22 if sx<0 else 24),1200,9,9),GLD)
    # ---------- short azul
    r.part(S(r,[(292,694),(480,694),(488,748),(470,774),(302,774),(284,748)],n=5),NV)
    # ---------- cintura (costura preta) e tronco
    r.part(S(r,[(338,552),(438,552),(434,614),(344,614)],n=3),SKN)
    r.c.put(r.L([(340,568),(388,578),(436,568)],2),BK)
    r.part(S(r,[(306,458),(472,458),(480,520),(462,560),(388,578),(316,560),(298,520)],n=5),SKN)
    for cx,sx in((338,-1),(438,1)):   # placas azuis em gota do peitoral
        r.part(S(r,[(cx-sx*34,470),(cx+sx*8,462),(cx+sx*30,500),(cx+sx*16,545),(cx-sx*10,552),(cx-sx*32,515)],n=6),NV)
        r.part(S(r,[(cx-sx*12,478),(cx+sx*4,474),(cx+sx*12,496),(cx-sx*4,500)],n=4),NVL,flat=True,outline=False)
    r.c.put(r.L([(388,462),(388,560)],1),SK2)
    for x in range(372,408,9): r.dot(x,470,hx('#d8d0e0'))
    # ---------- saia: pétalas pontudas, bainha branca, dobras e bolinhas douradas
    tips=[(228,714),(308,724),(388,730),(468,724),(548,714)]
    hem=[(178,676)]
    for i,(tx,ty) in enumerate(tips):
        hem.append((tx-34,672)) if i>0 else None
        hem+= [(tx-30,690),(tx,ty),(tx+30,690)]
    hem+=[(598,676),(578,630),(198,630)]
    skirt=r.G(spline(hem,n=2,closed=True)) if False else r.G(hem)
    r.part(skirt,MG)
    for (tx,ty) in tips:
        r.c.put(r.L([(tx-34,676),(tx-30,692),(tx,ty),(tx+30,692),(tx+34,676)],1),hx('#f0e4f2'))
        r.c.put(r.L([(tx,640),(tx,ty-6)],1),ramp(MG)['deep'])
        r.c.put(r.L([(tx-18,654),(tx-8,ty-14)],1),ramp(MG)['deep'])
        r.c.put(r.L([(tx+18,654),(tx+8,ty-14)],1),ramp(MG)['light'])
    for (bx,by,tx,ty) in((228,748,228,714),(308,758,308,724),(388,764,388,730),(468,758,468,724),(548,748,548,714),(178,716,190,678),(598,716,586,678)):
        r.c.put(r.L([(tx,ty),(bx,by)],1),hx('#d8d0d8'))
        r.part(r.E(bx,by,10,10),GLD)
    # ---------- braços erguidos: placas lilás, faixa preta no cotovelo, mãos com unha azul
    for sx,(S_,E_,W_) in((-1,((318,476),(262,238),(374,78))),(1,((458,476),(514,240),(414,78)))):
        r.part(r.ch([S_,E_],30,32),SKN)
        r.part(r.ch([E_,W_],23,14),SKN)
        r.part(S(r,[(E_[0]-15,300),(E_[0]+15,300),(E_[0]+14,372),(E_[0]-14,372)],n=3),SK2,flat=True,outline=False)
        r.part(r.G([(E_[0]-26,E_[1]-4),(E_[0]+26,E_[1]-4),(E_[0]+24,E_[1]+14),(E_[0]-24,E_[1]+14)]),DK)   # faixa de junta
        r.c.put(r.L([(E_[0]-24,E_[1]+4),(E_[0]+24,E_[1]+4)],1),hx('#cfc8d8'))
        r.part(r.E(S_[0]+sx*8,S_[1]+6,22,17),DK)
    # mãos juntas: palma + dedos pálidos convergindo, unhas azuis, gema azul
    for sx,W_ in((-1,(374,78)),(1,(414,78))):
        r.part(r.E(W_[0],W_[1]-4,17,22),SKN)
        for k,tip in enumerate([(W_[0]+sx*(-4)+sx*(-8)*0,24),(W_[0]+sx*(-10),30),(W_[0]+sx*(-16),42)]):
            pass
    for sx,x0 in((-1,372),(1,418)):
        for j,(dx,top) in enumerate(((0,26),(sx*-8,32),(sx*-16,44))):
            finger(r,(x0,70),(395+dx*0.5+sx*(2-j*3),top),9,5,nail=hx('#4a7ae0'),joints=1)
    r.part(r.E(395,22,8,8),hx('#4a7ae0'))
    ballora_head(r)
    return c

def ballora():
    r=RC(1308,368); ballora_body(r); return r.c

if __name__=='__main__':
    R='/home/user/site-ingles-/ballet/referencias/'
    sheet([foxy()],3,'b2_foxy.png',[(R+'funtime_foxy_ref.jpg',1090)])
    sheet([ballora()],3,'b2_ballora.png',[(R+'ballora_ref.jpg',1250)])
