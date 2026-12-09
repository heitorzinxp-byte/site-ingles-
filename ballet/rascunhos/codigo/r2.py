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
    # ---- braços: esquerda (do espectador) na cintura, direita erguida com gancho
    sh=(CX-23,92); el=(CX-34,112); wr=(CX-22,128)
    c.part(chain(c,[sh,el],5.5,4),WH); c.part(chain(c,[el,wr],4,3.2),WH)
    c.put(c.line([(el[0]-1,el[1]+8),(el[0]+3,el[1]+8)],1),PK)
    c.part(c.ell(*el,4,4),MT,k=2)
    c.part(c.ell(wr[0]+2,wr[1]+3,5,4),WH)
    for dx in(-1,2,5): c.put(c.line([(wr[0]+dx,wr[1]+6),(wr[0]+dx+1,wr[1]+10)],1),MT)
    sh=(CX+23,92); el=(CX+38,100); wr=(CX+40,76)
    c.part(chain(c,[sh,el],5.5,4),WH); c.part(chain(c,[el,wr],4,3.2),WH)
    c.put(c.line([(el[0]+1,el[1]-8),(el[0]+5,el[1]-8)],1),PK); c.put(c.line([(el[0]+1,el[1]-12),(el[0]+5,el[1]-12)],1),PK)
    c.part(c.ell(*el,4,4),MT,k=2)
    c.part(c.ell(wr[0],wr[1],4,4),MT,k=2)
    hook=c.line([(wr[0],wr[1]-3),(wr[0],wr[1]-12),(wr[0]+4,wr[1]-18),(wr[0]+10,wr[1]-16),(wr[0]+11,wr[1]-10)],2)
    c.part(hook,MTL,k=1)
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
        c.part(chain(c,[(CX+sx*21,36),(CX+sx*26,54),(CX+sx*22,72),(CX+sx*27,84)],4,2),HR)
        c.part(c.ell(CX+sx*27,86,4,4),HRL,k=2)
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
    # braços em primeira posição (port de bras): arredondados, mãos se aproximando
    for sx in(-1,1):
        sh=(CX+sx*15,88); el=(CX+sx*29,106); wr=(CX+sx*12,124)
        c.part(chain(c,[sh,el],3.8,3),SK); c.part(chain(c,[el,wr],3,2.5),SK)
        c.part(c.ell(*el,3,3),GRY,k=1)
        c.part(c.ell(wr[0]-sx*1,wr[1]+3,3.4,4),SK)
        for dx in(0,1,2): c.put(c.line([(wr[0]-sx*(dx-1),wr[1]+5),(wr[0]-sx*(dx+1),wr[1]+9)],1),ramp(SK)['shade'])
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

def foxy_side(): return Canvas(W,H)

def sheet(chars,scale,out,labels=None):
    pad=24
    imgs=[ch.img() for ch in chars]
    w=sum(i.width*scale for i in imgs)+pad*(len(imgs)+1); h=max(i.height for i in imgs)*scale+pad*2
    bg=Image.new('RGB',(w,h),(21,21,31)); x=pad
    for i in imgs:
        big=i.resize((i.width*scale,i.height*scale),Image.NEAREST); bg.paste(big,(x,pad),big); x+=big.width+pad
    bg.save(out)
if __name__=='__main__':
    sheet([foxy(),ballora()],5,'r2.png')
