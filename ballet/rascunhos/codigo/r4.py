import sys, math; sys.path.insert(0,'.')
from pxlib import *
W,H=160,230; CX=80

def chain(c,pts,r0,r1):
    """massa curva: sequência de cápsulas com raio interpolado"""
    m=None
    n=len(pts)-1
    for i in range(n):
        r_a=r0+(r1-r0)*i/n; r_b=r0+(r1-r0)*(i+1)/n
        mm=c.cap(pts[i],pts[i+1],r_a,r_b); m=mm if m is None else (m|mm)
    return m

def foxy():
    c=Canvas(W,H)
    WH=hx('#f3eff7'); CRM=hx('#fbf8ff'); PK=hx('#ec4a93'); PKD=hx('#b0245f'); MT=hx('#8f98a8'); MTL=hx('#cfd6e2'); BK=hx('#1b1626'); LIL=hx('#a9a0ff')
    # ---- cauda fofa (S), atrás
    tail=[(102,150),(118,142),(130,124),(132,102),(124,86)]
    c.part(chain(c,tail,7,11),WH,k=3)
    tip=chain(c,[(128,110),(132,102),(124,86)],10,11)&c.ell(128,92,16,14)
    c.part(chain(c,[(131,106),(126,92),(122,84)],9,9)&c.poly([(110,98),(145,98),(145,70),(110,70)]),PK,outline=False,k=2)
    for p in((137,122),(139,110),(113,138),(133,132)): c.part(c.poly([(p[0],p[1]-4),(p[0]+5,p[1]),(p[0],p[1]+4)]),WH,k=1)
    # ---- pernas (leve contrapposto: perna direita relaxada)
    legs=[(-1,(CX-9,130),(CX-12,160),(CX-12,190)),(1,(CX+9,130),(CX+11,159),(CX+16,190))]
    for sx,hip,kn,an in legs:
        c.part(chain(c,[hip,kn],7.5,4.5),WH)
        c.part(chain(c,[kn,an],4.2,3),WH)
        # listra rosa na canela
        c.put(c.line([(kn[0]-3,kn[1]+9),(kn[0]+3,kn[1]+9)],1),PK); c.put(c.line([(kn[0]-3,kn[1]+13),(kn[0]+3,kn[1]+13)],1),PK)
        c.part(c.ell(kn[0],kn[1],4.5,4.5),MT,k=2); c.px(kn[0]-1,kn[1]-2,MTL)
        fx=an[0]
        c.part(c.poly([(fx-6,an[1]-4),(fx+6,an[1]-4),(fx+12,an[1]+6),(fx-9,an[1]+6)]),PK)
        for dx in(-6,-1,4): c.put(c.line([(fx+dx,an[1]+4),(fx+dx,an[1]+6)],1),WH)
    # ---- tronco ampulheta
    c.part(c.poly([(CX-22,86),(CX+22,86),(CX+14,108),(CX+13,124),(CX+8,134),(CX-8,134),(CX-13,124),(CX-14,108)]),WH)
    c.part(c.poly([(CX-10,92),(CX+10,92),(CX+5,116),(CX-5,116)]),PK,k=2)
    for y in(97,102,107): c.put(c.line([(CX-8+(y-92)//3,y),(CX+8-(y-92)//3,y)],1),ramp(PK)['deep'])
    c.part(c.ell(CX,128,11,5),MT,k=2)
    # ---- pescoço
    c.part(c.rect(CX-5,70,CX+5,88),MT,k=2)
    for y in(73,77,81,85): c.put(c.line([(CX-5,y),(CX+5,y)],1),ramp(MT)['deep'])
    # ---- braços: gancho erguido (esq. do espectador), mão na cintura (dir.), cauda livre atrás
    sh=(CX-23,92); el=(CX-38,100); wr=(CX-42,74)
    c.part(chain(c,[sh,el],5.5,4),WH); c.part(chain(c,[el,wr],4,3.2),WH)
    c.put(c.line([(el[0]-5,el[1]-8),(el[0]-1,el[1]-8)],1),PK); c.put(c.line([(el[0]-5,el[1]-12),(el[0]-1,el[1]-12)],1),PK)
    c.part(c.ell(*el,4,4),MT,k=2)
    c.part(c.ell(wr[0],wr[1],4.5,4.5),MT,k=2)
    hook=c.line([(wr[0],wr[1]-3),(wr[0],wr[1]-14),(wr[0]-3,wr[1]-22),(wr[0]-10,wr[1]-24),(wr[0]-15,wr[1]-19),(wr[0]-13,wr[1]-13)],3)
    c.part(hook,MTL,k=1)
    c.px(wr[0]-13,wr[1]-12,hx('#ffffff'))
    sh=(CX+23,92); el=(CX+34,112); wr=(CX+22,128)
    c.part(chain(c,[sh,el],5.5,4),WH); c.part(chain(c,[el,wr],4,3.2),WH)
    c.put(c.line([(el[0]-3,el[1]+8),(el[0]+1,el[1]+8)],1),PK)
    c.part(c.ell(*el,4,4),MT,k=2)
    c.part(c.ell(wr[0]-2,wr[1]+3,5.5,4.5),WH)
    for dx in(-5,-2,1): c.part(c.rect(wr[0]+dx,wr[1]+6,wr[0]+dx+1,wr[1]+10),MT,flat=True,outline=False)
    # ---- orelhas (curvas, inclinadas para fora)
    for sx in(-1,1):
        o=[(CX+sx*17,44),(CX+sx*22,22),(CX+sx*33,6),(CX+sx*38,4),(CX+sx*36,22),(CX+sx*30,40)]
        c.part(c.poly(o),WH)
        i=[(CX+sx*20,40),(CX+sx*25,24),(CX+sx*34,10),(CX+sx*33,26),(CX+sx*28,38)]
        c.part(c.poly(i),PK,outline=False,k=3)
        c.put(c.line([(CX+sx*26,34),(CX+sx*31,18)],1),ramp(PK)['light'])
    # ---- cabeça: crânio + bochechas tufadas
    c.part(c.ell(CX,52,27,22),WH)
    for sx in(-1,1):
        t=[(CX+sx*24,48),(CX+sx*40,56),(CX+sx*35,60),(CX+sx*42,68),(CX+sx*30,67),(CX+sx*26,72),(CX+sx*18,66)]
        c.part(c.poly(t),WH)
        c.part(c.poly([(CX+sx*28,56),(CX+sx*37,59),(CX+sx*31,64),(CX+sx*25,64)]),PK,outline=False,k=1)
    # focinho protuberante (visto de frente: forma de gota para baixo)
    c.part(c.poly([(CX-12,56),(CX+12,56),(CX+13,66),(CX+8,76),(CX-8,76),(CX-13,66)]),CRM,k=2)
    c.part(c.ell(CX,58,5,3.5),PKD,k=1); c.pxs([(CX-2,57),(CX-1,57)],hx('#ffd0e4'))
    c.put(c.line([(CX,61),(CX,66)],1),BK)
    c.put(c.line([(CX-9,69),(CX-4,72),(CX,70),(CX+4,72),(CX+9,69)],1),BK)
    for x in(-7,-3,3,7): c.pxs([(CX+x,70+ (1 if abs(x)<5 else 0)),(CX+x,71+(1 if abs(x)<5 else 0))],hx('#ffffff'))
    # olhos grandes de animatrônico + sobrancelha/maquiagem
    for sx in(-1,1):
        ex=CX+sx*13; ey=47
        c.part(c.ell(ex,ey,8.5,8.5),BK,k=2)
        c.part(c.ell(ex,ey,6.5,6.5),LIL,outline=False,k=2)
        c.part(c.ell(ex,ey+1,3,3),BK,outline=False,flat=True)
        c.pxs([(ex-4,ey-3),(ex-3,ey-3),(ex-4,ey-2)],hx('#ffffff')); c.px(ex+2,ey+3,hx('#ffffff'))
        c.put(c.line([(ex-9,ey-11),(ex,ey-13),(ex+9,ey-10)] if sx<0 else [(ex-9,ey-10),(ex,ey-13),(ex+9,ey-11)],1),PKD)
        c.put(c.line([(CX+sx*18,56),(CX+sx*20,62)],1),PK)
    # chapéu pirata inclinado
    c.part(c.poly([(CX-12,30),(CX-5,14),(CX+8,13),(CX+14,30),(CX+5,26),(CX-5,26)]),PKD)
    c.part(c.poly([(CX-20,31),(CX+20,31),(CX+11,25),(CX-11,25)]),hx('#2b2140'),k=2)
    c.pxs([(CX,18),(CX+1,18),(CX+2,18),(CX+1,19),(CX,20),(CX+2,20)],hx('#ffffff'))
    return c

def ballora():
    c=Canvas(W,H)
    SK=hx('#efe4f3'); GRY=hx('#9aa2b4'); GL=hx('#cdd3e0'); MG=hx('#8a2a8f'); PU=hx('#52307f'); PKT=hx('#ef62ab'); HR=hx('#7b2d8f'); HRL=hx('#a847b8'); BK=hx('#1b1626')
    # cabelo atrás: coque alto + mechas longas pendendo dos lados
    c.part(c.ell(CX,13,11,9),HR)
    c.part(c.ell(CX-3,10,4,3),HRL,outline=False,flat=True)
    c.part(c.poly([(CX-20,34),(CX-14,20),(CX+14,20),(CX+20,34),(CX+19,52),(CX-19,52)]),HR)
    for sx in(-1,1):
        c.part(chain(c,[(CX+sx*21,36),(CX+sx*26,54),(CX+sx*22,70),(CX+sx*26,82),(CX+sx*22,90)],4.5,0.8),HR)
        c.put(c.line([(CX+sx*22,40),(CX+sx*25,54)],1),HRL)
    # pernas longas em pontas
    for sx,off in((-1,-2),(1,2)):
        hip=(CX+sx*6,126); kn=(CX+sx*6+off,162); an=(CX+sx*6+off,196)
        c.part(chain(c,[hip,kn],4.8,3.2),GRY)
        c.part(chain(c,[kn,an],3.2,2.2),GRY)
        c.put(c.line([(kn[0]-3,kn[1]-14),(kn[0]-3,kn[1]-4)],1),GL)
        c.part(c.ell(kn[0],kn[1],3.2,3.2),GL,k=2)
        # sapatilha de ponta: bloco rosa estreito + fitas cruzadas
        fx=an[0]
        c.part(c.poly([(fx-3,an[1]-4),(fx+3,an[1]-4),(fx+3,an[1]+10),(fx+1,an[1]+14),(fx-1,an[1]+14),(fx-3,an[1]+10)]),PKT,k=2)
        c.put(c.line([(fx-3,an[1]-9),(fx+3,an[1]-2)],1),PKT); c.put(c.line([(fx+3,an[1]-9),(fx-3,an[1]-2)],1),PKT)
    # tutu em camadas com borda de babado
    def tier(cy,rx,ry,col,scal=7):
        m=c.ell(CX,cy,rx,ry)
        for i in range(-rx+3,rx-2,scal):
            m|=c.ell(CX+i,cy+ry-1,scal//2+2,3)
        return m
    c.part(tier(142,50,6,PU),PU)
    c.part(tier(136,44,6,MG),MG)
    c.part(tier(130,36,5,PKT),PKT,k=2)
    # tronco/corpete
    c.part(c.poly([(CX-14,86),(CX+14,86),(CX+10,108),(CX+12,128),(CX-12,128),(CX-10,108)]),MG)
    c.part(c.poly([(CX,92),(CX+5,100),(CX,108),(CX-5,100)]),PKT,k=1)
    c.part(c.rect(CX-12,121,CX+12,126),PKT,k=1)           # faixa na cintura
    c.part(c.poly([(CX-14,86),(CX-10,78),(CX+10,78),(CX+14,86)]),MG,k=2)
    # pescoço longo anelado
    c.part(c.rect(CX-3,56,CX+3,80),GRY,k=1)
    for y in range(59,79,4): c.put(c.line([(CX-3,y),(CX+3,y)],1),ramp(GRY)['deep'])
    # braços em primeira posição (port de bras): curva suave, cotovelo aberto, mãos quase se tocando
    for sx in(-1,1):
        P=[(CX+sx*15,88),(CX+sx*22,95),(CX+sx*26,106),(CX+sx*22,116),(CX+sx*14,124)]
        c.part(chain(c,P[:3],3.8,3.2),SK); c.part(chain(c,P[2:],3.2,2.6),SK)
        c.part(c.ell(*P[2],2.6,2.6),GRY,k=1)
        wr=P[-1]
        c.part(c.ell(wr[0]-sx*1,wr[1]+2,3.2,3.6),SK)
        for dx in(0,1,2): c.put(c.line([(wr[0]-sx*(dx-1),wr[1]+4),(wr[0]-sx*(dx+1),wr[1]+8)],1),ramp(SK)['shade'])
    # cabeça / rosto
    c.part(c.poly([(CX-18,38),(CX-17,52),(CX-10,62),(CX,64),(CX+10,62),(CX+17,52),(CX+18,38),(CX+12,28),(CX-12,28)]),SK)
    c.part(c.ell(CX,44,18,16),SK,outline=False,flat=True)
    for sx in(-1,1):
        c.part(c.ell(CX+sx*11,53,4,3),hx('#ff8fb8'),outline=False,k=1)
        ex=CX+sx*8; ey=43
        # olho fechado com cílios longos e sombra azul-esverdeada na pálpebra
        c.put(c.line([(ex-5,ey-3),(ex+5,ey-3)],1),hx('#5ac2c8'))
        c.put(c.line([(ex-5,ey),(ex,ey+3),(ex+5,ey)],1),BK)
        c.pxs([(ex+sx*6,ey-1),(ex+sx*7,ey),(ex+sx*8,ey+2)],BK)
        c.pxs([(ex-sx*5,ey+1),(ex-sx*5,ey+2)],BK)
    c.pxs([(CX,50),(CX-1,51),(CX,51)],hx('#c78fa8'))
    c.put(c.line([(CX-4,57),(CX,59),(CX+4,57)],1),hx('#d02e78')); c.px(CX,58,hx('#ff6fae'))
    # franja repartida + volume
    c.part(c.poly([(CX-20,40),(CX-14,26),(CX,22),(CX+14,26),(CX+20,40),(CX+13,32),(CX+4,34),(CX-4,30),(CX-13,34)]),HR,k=2)
    c.part(c.poly([(CX+18,18),(CX+26,14),(CX+22,24),(CX+16,24)]),PKT,k=1)   # laço
    return c


def foxy_side():
    c=Canvas(W,H)
    WH=hx('#f3eff7'); CRM=hx('#fbf8ff'); PK=hx('#ec4a93'); PKD=hx('#b0245f'); MT=hx('#8f98a8'); MTL=hx('#cfd6e2'); BK=hx('#1b1626'); LIL=hx('#a9a0ff')
    # cauda fofa atrás
    tail=[(70,142),(52,140),(36,124),(30,102),(36,84)]
    c.part(chain(c,tail,7,11),WH)
    c.part(chain(c,[(31,106),(34,92),(40,82)],9,9)&c.poly([(18,96),(56,96),(56,66),(18,66)]),PK,outline=False,k=2)
    for p in((27,112),(46,138),(24,96)): c.part(c.poly([(p[0]-5,p[1]),(p[0],p[1]-4),(p[0],p[1]+4)]),WH,k=1)
    # braço de trás (mais escuro, em perspectiva)
    far=ramp(WH)
    c.part(chain(c,[(78,92),(70,108),(74,126)],4.5,3.2),far['shade'],flat=True)
    # perna de trás
    c.part(chain(c,[(78,130),(72,160)],7,4.5),WH); c.part(chain(c,[(72,160),(66,190)],4.2,3),WH)
    c.part(c.ell(72,160,4.5,4.5),MT,k=2)
    c.part(c.poly([(60,186),(70,186),(78,196),(58,196)]),PK)
    # tronco
    c.part(c.poly([(68,86),(92,86),(90,108),(88,126),(84,134),(70,134),(68,122),(70,106)]),WH)
    c.part(c.poly([(82,92),(92,92),(90,114),(84,114)]),PK,k=2)
    c.part(c.ell(78,130,9,5),MT,k=2)
    # perna da frente (passo)
    c.part(chain(c,[(80,130),(86,158)],7.5,4.5),WH); c.part(chain(c,[(86,158),(88,190)],4.2,3),WH)
    c.part(c.ell(86,158,4.5,4.5),MT,k=2)
    c.part(c.poly([(82,186),(92,186),(106,196),(82,196)]),PK)
    # pescoço
    c.part(c.rect(75,70,83,88),MT,k=2)
    for y in(73,77,81,85): c.put(c.line([(75,y),(83,y)],1),ramp(MT)['deep'])
    # orelha de trás e da frente
    c.part(c.poly([(62,40),(56,18),(64,2),(72,2),(76,22),(76,38)]),WH)
    c.part(c.poly([(66,36),(62,20),(68,8),(72,22)]),PK,outline=False,k=2)
    # cabeça: crânio + focinho comprido
    c.part(c.ell(78,52,20,21),WH)
    c.part(c.poly([(86,46),(106,52),(116,60),(116,66),(108,70),(88,72)]),CRM,k=2)
    c.part(c.ell(116,59,4,3.5),PKD,k=1); c.px(115,58,hx('#ffd0e4'))
    c.put(c.line([(90,70),(104,68),(114,66)],1),BK)
    c.put(c.line([(88,50),(90,60),(88,70)],1),ramp(WH)['shade'])
    c.put(c.line([(100,56),(112,60)],1),ramp(CRM)['shade'])
    for x in(96,102,108): c.pxs([(x,69),(x,70)],hx('#ffffff'))
    # tufo de bochecha para trás e marca rosa
    c.part(c.poly([(62,54),(48,62),(56,64),(50,74),(64,70),(70,72)]),WH)
    c.part(c.poly([(60,60),(53,64),(58,66),(64,66)]),PK,outline=False,k=1)
    # olho lateral
    c.part(c.ell(90,46,7,8),BK,k=2); c.part(c.ell(91,46,5,6),LIL,outline=False,k=2); c.part(c.ell(92,47,2.5,3),BK,outline=False,flat=True)
    c.pxs([(89,43),(90,43),(89,44)],hx('#ffffff'))
    c.put(c.line([(82,36),(92,34),(99,38)],1),PKD)
    # orelha da frente
    c.part(c.poly([(70,38),(68,18),(78,0),(86,2),(88,22),(86,36)]),WH)
    c.part(c.poly([(74,34),(74,18),(80,6),(83,20)]),PK,outline=False,k=2)
    # chapéu
    c.part(c.poly([(66,30),(76,16),(88,16),(96,30),(86,26),(74,26)]),PKD)
    c.part(c.poly([(60,31),(100,31),(92,25),(68,25)]),hx('#2b2140'),k=2)
    c.pxs([(81,20),(82,20),(83,20),(82,21),(81,22),(83,22)],hx('#ffffff'))
    # braço da frente erguido com gancho
    c.part(chain(c,[(82,92),(94,106),(104,96)],5,4),WH)
    c.put(c.line([(94,98),(97,100)],1),PK)
    c.part(c.ell(94,106,4,4),MT,k=2); c.part(c.ell(104,96,4.2,4.2),MT,k=2)
    c.part(c.line([(106,95),(114,95),(119,90),(118,83),(113,82)],4),MTL,k=1)
    c.px(117,85,hx('#ffffff'))
    return c

def sheet(chars,scale,out,labels=None):
    pad=24
    imgs=[ch.img() for ch in chars]
    w=sum(i.width*scale for i in imgs)+pad*(len(imgs)+1); h=max(i.height for i in imgs)*scale+pad*2
    bg=Image.new('RGB',(w,h),(21,21,31)); x=pad
    for i in imgs:
        big=i.resize((i.width*scale,i.height*scale),Image.NEAREST); bg.paste(big,(x,pad),big); x+=big.width+pad
    bg.save(out)

def ballora_side():
    c=Canvas(W,H)
    SK=hx('#efe4f3'); GRY=hx('#9aa2b4'); GL=hx('#cdd3e0'); MG=hx('#8a2a8f'); PU=hx('#52307f'); PKT=hx('#ef62ab'); HR=hx('#7b2d8f'); HRL=hx('#a847b8'); BK=hx('#1b1626')
    # coque no alto e atrás da cabeça, mecha longa caindo
    c.part(c.ell(70,14,11,9),HR); c.part(c.ell(67,11,4,3),HRL,outline=False,flat=True)
    c.part(chain(c,[(66,30),(56,46),(58,66),(52,84),(56,96)],6,0.8),HR)
    c.put(c.line([(60,34),(55,50)],1),HRL)
    # perna de trás (levemente aberta) e da frente, em ponta
    for hx0,kx,ax,front in((76,72,68,False),(82,88,92,True)):
        c.part(chain(c,[(hx0,126),(kx,162)],4.8,3.2),GRY); c.part(chain(c,[(kx,162),(ax,196)],3.2,2.2),GRY)
        c.part(c.ell(kx,162,3.2,3.2),GL,k=2)
        c.part(c.poly([(ax-3,192),(ax+3,192),(ax+3,206),(ax+1,210),(ax-1,210),(ax-3,206)]),PKT,k=2)
    def tier(cy,rx,ry,scal=7):
        m=c.ell(80,cy,rx,ry)
        for i in range(-rx+3,rx-2,scal): m|=c.ell(80+i,cy+ry-1,scal//2+2,3)
        return m
    c.part(tier(142,46,6),PU); c.part(tier(136,40,6),MG); c.part(tier(130,32,5),PKT,k=2)
    # braço de trás
    c.part(chain(c,[(80,88),(88,98),(92,110),(88,120)],3.2,2.4),ramp(SK)['shade'],flat=True)
    # tronco
    c.part(c.poly([(72,86),(90,86),(88,108),(90,128),(72,128),(74,108)]),MG)
    c.part(c.poly([(81,92),(85,98),(81,106)]),PKT,k=1)
    c.part(c.rect(72,121,90,126),PKT,k=1)
    c.part(c.poly([(72,86),(74,78),(88,78),(90,86)]),MG,k=2)
    # pescoço
    c.part(c.rect(78,56,84,80),GRY,k=1)
    for y in range(59,79,4): c.put(c.line([(78,y),(84,y)],1),ramp(GRY)['deep'])
    # cabeça de perfil: testa, nariz pequeno, lábios, queixo
    head=[(66,34),(76,28),(88,32),(92,42),(93,48),(97,52),(93,54),(94,58),(92,62),(86,66),(76,66),(68,58),(64,46)]
    c.part(c.poly(head),SK)
    c.part(c.ell(84,56,4,3),hx('#ff8fb8'),outline=False,k=1)
    c.put(c.line([(84,46),(90,46)],1),hx('#5ac2c8')); c.put(c.line([(84,49),(88,51),(92,49)],1),BK); c.pxs([(93,48),(94,50)],BK)
    c.put(c.line([(91,60),(95,59)],1),hx('#d02e78')); c.pxs([(92,59),(93,59)],hx('#ff6fae'))
    c.pxs([(94,46),(95,47),(95,49)],BK); c.put(c.line([(82,42),(90,42)],1),HR)
    c.px(93,52,hx('#c78fa8')); c.px(94,53,hx('#c78fa8'))
    c.part(c.ell(70,50,2,2),GL,k=1)
    # cabelo: franja e topo + laço
    c.part(c.poly([(62,44),(64,30),(76,22),(90,26),(94,34),(88,32),(78,34),(70,40)]),HR,k=2)
    c.part(c.poly([(60,20),(52,16),(56,26),(63,26)]),PKT,k=1)
    # braço da frente em port de bras
    c.part(chain(c,[(80,90),(94,98),(100,110)],4.2,3.4),hx('#f8eefb')); c.part(chain(c,[(98,110),(96,118),(88,124)],3.2,2.6),SK)
    c.part(c.ell(98,110,2.6,2.6),GRY,k=1)
    c.part(c.ell(86,125,3.4,3.2),SK)
    return c

if __name__=='__main__':
    sheet([foxy(),foxy_side(),ballora(),ballora_side()],4,'r4.png')
