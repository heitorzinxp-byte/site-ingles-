import sys; sys.path.insert(0,'.')
from pxlib import *
W,H=150,220; CX=75

def foxy():
    c=Canvas(W,H)
    WH=hx('#f2eef5'); PK=hx('#e8458f'); PKD=hx('#b0245f'); MT=hx('#8f98a8'); BK=hx('#1b1626'); LIL=hx('#a9a0ff')
    # cauda
    c.part(c.poly([(100,150),(118,120),(130,128),(124,160),(108,190),(98,176)]),WH)
    c.part(c.poly([(120,142),(130,128),(124,160),(116,164)]),PK,k=2)
    # pernas
    for sx in(-1,1):
        hip=(CX+sx*8,128); kn=(CX+sx*9,156); an=(CX+sx*9,186)
        c.part(c.cap(hip,kn,7,5),WH)
        c.part(c.cap(kn,an,4.5,3.5),WH)
        c.part(c.ell(kn[0],kn[1],4,4),MT,k=2)
        c.part(c.poly([(an[0]-8,an[1]-2),(an[0]+8,an[1]-2),(an[0]+11,an[1]+8),(an[0]-11,an[1]+8)]),PK)
    # tronco
    c.part(c.poly([(CX-20,84),(CX+20,84),(CX+16,106),(CX+11,128),(CX-11,128),(CX-16,106)]),WH)
    c.part(c.poly([(CX-9,90),(CX+9,90),(CX+6,112),(CX-6,112)]),PK,k=2)
    c.part(c.ell(CX,128,13,6),MT,k=2)
    # pescoço
    c.part(c.rect(CX-5,72,CX+5,86),MT,k=2)
    for y in(75,79,83): c.put(c.rect(CX-5,y,CX+5,y),ramp(MT)['deep'])
    # braços
    sh=(CX-22,90); el=(CX-29,111); wr=(CX-30,133)
    c.part(c.cap(sh,el,5.5,4.5),WH); c.part(c.cap(el,wr,4.5,3.5),WH); c.part(c.ell(*el,4,4),MT,k=2)
    c.part(c.ell(wr[0],wr[1]+4,5,5),WH)
    for dx in(-3,0,3): c.part(c.rect(wr[0]+dx-1,wr[1]+7,wr[0]+dx,wr[1]+13),MT,flat=True)
    sh=(CX+22,90); el=(CX+29,111); wr=(CX+30,133)
    c.part(c.cap(sh,el,5.5,4.5),WH); c.part(c.cap(el,wr,4.5,3.5),WH); c.part(c.ell(*el,4,4),MT,k=2)
    c.part(c.ell(wr[0],wr[1]+2,4,4),MT,k=2)
    hook=c.line([(wr[0],wr[1]+5),(wr[0],wr[1]+16),(wr[0]-5,wr[1]+22),(wr[0]-8,wr[1]+16)],2)
    c.part(hook,hx('#c9d0dc'),k=1)
    # orelhas
    for sx in(-1,1):
        pts=[(CX+sx*20,40),(CX+sx*32,2),(CX+sx*8,26)]
        c.part(c.poly(pts),WH)
        pi=[(CX+sx*20,34),(CX+sx*29,10),(CX+sx*12,26)]
        c.part(c.poly(pi),PK,outline=False,k=2)
    # cabeça
    c.part(c.ell(CX,50,28,22),WH)
    for sx in(-1,1):  # tufos de bochecha rosa
        c.part(c.poly([(CX+sx*24,50),(CX+sx*38,62),(CX+sx*22,66)]),WH)
        c.part(c.poly([(CX+sx*25,56),(CX+sx*34,62),(CX+sx*24,64)]),PK,outline=False,k=1)
    c.part(c.ell(CX,62,13,10),hx('#fbf8ff'),k=2)
    c.part(c.ell(CX,56,4,3),PKD,k=1); c.px(CX-1,55,hx('#ffd0e4'))
    c.put(c.line([(CX,59),(CX,64)],1),BK)
    c.put(c.line([(CX-8,66),(CX,68),(CX+8,66)],1),BK)
    for x in(-6,6): c.pxs([(CX+x,67),(CX+x,68)],hx('#ffffff'))
    for sx in(-1,1):
        ex=CX+sx*12; ey=47
        c.part(c.ell(ex,ey,8,8),BK,k=2)
        c.part(c.ell(ex,ey,6,6),LIL,outline=False,k=2)
        c.part(c.ell(ex,ey+1,3,3),BK,outline=False,flat=True)
        c.pxs([(ex-3,ey-3),(ex-2,ey-3),(ex-3,ey-2)],hx('#ffffff'))
        c.put(c.line([(ex-8,ey-10),(ex,ey-12),(ex+8,ey-9)] if sx<0 else [(ex-8,ey-9),(ex,ey-12),(ex+8,ey-10)],1),PKD)
        c.put(c.line([(CX+sx*17,54),(CX+sx*21,64)],1),PK)
    # chapéu pirata
    c.part(c.poly([(CX-14,30),(CX-4,16),(CX+4,16),(CX+14,30),(CX+6,26),(CX-6,26)]),PKD)
    c.part(c.poly([(CX-18,31),(CX+18,31),(CX+10,26),(CX-10,26)]),hx('#2b2140'),k=2)
    c.pxs([(CX-1,20),(CX,20),(CX+1,20),(CX,21),(CX-1,22),(CX+1,22)],hx('#ffffff'))
    return c

def ballora():
    c=Canvas(W,H)
    SK=hx('#eadff0'); GRY=hx('#9aa2b4'); MG=hx('#8a2a8f'); PU=hx('#4b2a7a'); PKT=hx('#e65aa5'); HR=hx('#7a2c8c'); BK=hx('#1b1626'); GRN=hx('#5ee08a')
    # coque / cabelo atrás
    c.part(c.ell(CX,16,12,10),HR)
    c.part(c.ell(CX,12,6,5),hx('#a23fb0'),k=2)
    c.part(c.poly([(CX-24,36),(CX-16,22),(CX+16,22),(CX+24,36),(CX+22,60),(CX-22,60)]),HR)
    # pernas (pontas)
    for sx in(-1,1):
        hip=(CX+sx*6,134); kn=(CX+sx*6,162); an=(CX+sx*6,190)
        c.part(c.cap(hip,kn,5,3.5),GRY)
        c.part(c.cap(kn,an,3.5,2.5),GRY)
        c.part(c.ell(*kn,3,3),hx('#c4cad8'),k=2)
        c.part(c.poly([(an[0]-4,an[1]-2),(an[0]+4,an[1]-2),(an[0]+2,an[1]+12),(an[0]-2,an[1]+12)]),PKT)
        c.part(c.ell(an[0],an[1]+12,3,2),PKT,k=1)
    # tutu (camada de trás e frente)
    c.part(c.poly([(CX-46,138),(CX-30,126),(CX+30,126),(CX+46,138),(CX+40,146),(CX-40,146)]),PU)
    for i in range(-5,6):
        c.put(c.line([(CX+i*8,132),(CX+i*8+(i//2),145)],1),ramp(PU)['deep'])
    c.part(c.poly([(CX-40,134),(CX+40,134),(CX+36,142),(CX-36,142)]),PKT,k=2)
    # tronco
    c.part(c.poly([(CX-14,84),(CX+14,84),(CX+10,108),(CX+12,128),(CX-12,128),(CX-10,108)]),MG)
    c.part(c.poly([(CX,92),(CX+5,100),(CX,108),(CX-5,100)]),PKT,k=1)
    c.part(c.poly([(CX-14,84),(CX-10,76),(CX+10,76),(CX+14,84)]),MG,k=2)
    # pescoço longo
    c.part(c.rect(CX-3,60,CX+3,78),GRY,k=1)
    for y in(63,67,71,75): c.put(c.rect(CX-3,y,CX+3,y),ramp(GRY)['deep'])
    # braços (port de bras relaxado, longos)
    for sx in(-1,1):
        sh=(CX+sx*15,84); el=(CX+sx*24,106); wr=(CX+sx*22,130)
        c.part(c.cap(sh,el,3.5,3),SK); c.part(c.cap(el,wr,3,2.5),SK)
        c.part(c.ell(*el,3,3),GRY,k=1)
        c.part(c.ell(wr[0],wr[1]+3,3.5,4),SK)
        for dx in(-1,1): c.put(c.line([(wr[0]+dx,wr[1]+5),(wr[0]+dx*2,wr[1]+11)],1),ramp(SK)['shade'])
    # rosto
    c.part(c.ell(CX,44,19,18),SK)
    for sx in(-1,1):
        c.part(c.ell(CX+sx*11,53,4,3),hx('#ff8fb8'),outline=False,k=1)
        ex=CX+sx*8; ey=42
        c.put(c.line([(ex-5,ey),(ex,ey+2),(ex+5,ey)],1),BK)   # olho fechado
        c.put(c.line([(ex-6,ey-1),(ex-8,ey+1)] if sx<0 else [(ex+6,ey-1),(ex+8,ey+1)],1),BK)
        c.put(c.line([(ex-4,ey-4),(ex+4,ey-4)],1),hx('#a23fb0'))
    c.pxs([(CX-1,50),(CX,50),(CX+1,50)],hx('#c78fa8'))
    c.put(c.line([(CX-4,58),(CX,60),(CX+4,58)],1),hx('#d02e78'))
    # franja
    c.part(c.poly([(CX-22,38),(CX-12,24),(CX,22),(CX+12,24),(CX+22,38),(CX+14,32),(CX,34),(CX-14,32)]),HR,k=2)
    return c

def sheet(chars,scale,out):
    pad=24
    imgs=[ch.img() for ch in chars]
    w=sum(i.width*scale for i in imgs)+pad*(len(imgs)+1); h=max(i.height for i in imgs)*scale+pad*2
    bg=Image.new('RGB',(w,h),(21,21,31)); x=pad
    for i in imgs:
        big=i.resize((i.width*scale,i.height*scale),Image.NEAREST); bg.paste(big,(x,pad),big); x+=big.width+pad
    bg.save(out)
if __name__=='__main__':
    sheet([foxy(),ballora()],5,'r1.png')
