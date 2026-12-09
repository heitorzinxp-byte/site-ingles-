import sys; sys.path.insert(0,'.')
import numpy as np
from rc import *

def spline(pts,n=14,closed=True):
    P=np.array(pts,float); out=[]
    m=len(P)
    for i in range(m if closed else m-1):
        p0,p1,p2,p3=P[(i-1)%m],P[i%m],P[(i+1)%m],P[(i+2)%m]
        for t in np.linspace(0,1,n,endpoint=False):
            out.append(tuple(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3)))
    return out
def S(r,pts,**kw): return r.G(spline(pts,**kw))

CRM=hx('#e6d9e0'); CRM2=hx('#bba9b8'); PK=hx('#e0508f'); PKD=hx('#9c2a62'); PKL=hx('#f08ab4'); BK=hx('#1a1520'); AMB=hx('#eaa22e'); RED=hx('#d8302c'); TEETH=hx('#f6f0f4')

def foxy_head(r):
    c=r.c
    # --- orelhas: amêndoas altas e pontudas, inclinadas para fora
    def almond(base,tip,w,sc=1.0):
        bx,by=base; tx,ty=tip; dx,dy=tx-bx,ty-by; L=(dx*dx+dy*dy)**.5; nx,ny=-dy/L,dx/L
        prof=[(0.0,0.55),(0.22,0.92),(0.5,1.0),(0.75,0.78),(0.93,0.36)]
        right=[(bx+dx*t+nx*w*p*sc,by+dy*t+ny*w*p*sc) for t,p in prof]
        left=[(bx+dx*t-nx*w*p*sc,by+dy*t-ny*w*p*sc) for t,p in prof[::-1]]
        return right+[(tx+dx*0.03,ty+dy*0.03)]+left
    r.part(S(r,almond((296,128),(222,40),46)),CRM)
    r.part(S(r,almond((292,120),(234,56),32)),PK,outline=False)
    r.part(S(r,almond((288,112),(244,70),17)),PKD,flat=True,outline=False)
    r.part(S(r,almond((494,92),(584,22),46)),CRM)
    r.part(S(r,almond((498,88),(570,34),32)),PK,outline=False)
    r.part(S(r,almond((502,84),(560,46),17)),PKD,flat=True,outline=False)
    # --- crânio: cúpula + bochechas, queixo estreito
    skull=[(312,178),(320,118),(368,72),(430,58),(492,74),(534,118),(548,178),(544,226),(508,278),(440,314),(372,300),(322,254)]
    r.part(S(r,skull),CRM)
    # bochechas rosa (esferas)
    r.part(r.E(480,196,26,26),PK); r.part(r.E(338,246,24,24),PK)
    # máscara rosa do focinho
    r.part(S(r,[(352,236),(388,222),(446,212),(494,216),(500,256),(474,298),(424,320),(378,304),(354,268)]),PK)
    # linhas de costura
    r.c.put(r.L([(412,70),(410,100),(404,128)],1),CRM2)
    r.c.put(r.L([(468,112),(510,128),(540,150)],1),CRM2)
    # olhos: anel rosa, esclera, íris âmbar com aro escuro e brilho
    for (ex,ey,rx,ry,ir) in((362,186,22,21,14),(430,160,25,23,16)):
        r.part(r.E(ex,ey,rx+9,ry+8),PK)
        r.part(r.E(ex,ey,rx+2,ry+2),hx('#3a1a30'),flat=True,outline=False)
        r.part(r.E(ex,ey,rx-1,ry-1),hx('#f3e2ea'),flat=True,outline=False)
        r.part(r.E(ex,ey,ir,ir),hx('#8a4a1c'),flat=True,outline=False)
        r.part(r.E(ex,ey,ir-2,ir-2),AMB,flat=True,outline=False)
        r.part(r.E(ex,ey+2,ir*0.45,ir*0.5),BK,flat=True,outline=False)
        r.dot(ex-ir*0.45,ey-ir*0.5,hx('#ffffff')); r.dot(ex+ir*0.3,ey+ir*0.45,hx('#ffe6a0'))
    # sobrancelhas
    r.c.put(r.L([(318,150),(346,130),(386,132)],4),PKD); r.c.put(r.L([(396,110),(432,96),(474,106)],4),PKD)
    # nariz preto com brilho
    r.part(S(r,[(350,214),(380,206),(406,214),(398,242),(374,254),(354,238)]),BK,flat=True)
    r.dot(366,218,hx('#9a90a8')); r.dot(374,216,hx('#6a6078'))
    for dx,dy in((350,268),(376,274),(404,266),(424,276),(362,290),(392,288)): r.dot(dx,dy,hx('#6b2f8a'))
    # boca aberta com dentes
    mouth=[(364,266),(410,252),(456,242),(476,272),(458,306),(420,318),(384,308)]
    r.part(S(r,mouth),hx('#2a1220'),flat=True)
    r.part(S(r,[(380,298),(420,306),(452,296),(430,312),(396,308)]),hx('#a8284a'),flat=True,outline=False)  # língua/gengiva
    for i in range(11):
        tx=368+i*9; ty=266-i*2.2
        r.c.put(r.G([(tx,ty),(tx+8,ty-2),(tx+3,ty+15)]),TEETH)
    for i in range(8):
        tx=388+i*9; ty=306-i*1.0
        r.c.put(r.G([(tx,ty),(tx+8,ty-1),(tx+4,ty-11)]),TEETH)
    # lábio inferior rosa-claro e queixo
    r.c.put(r.L([(380,316),(420,324),(458,308)],2),PKL)
    # antena (cacho)
    r.c.put(r.L([(384,62),(388,42),(404,30),(420,36)],2),CRM2)
    r.dot(420,36,PKD)
    return c

NV=hx('#3f4f9c'); NVD=hx('#252a5a'); SKN=hx('#ecdfe5'); SK2=hx('#c3b2c4'); GLD=hx('#f0a63a'); LIP=hx('#c8307a'); DK=hx('#3a3340')
def ballora_head(r):
    c=r.c
    # pescoço escuro com colarinho de contas
    r.part(r.G([(360,396),(416,396),(412,444),(364,444)]),DK)
    for x in range(366,412,10): r.dot(x,436,hx('#c9c2cc'))
    # orelhas + brincos
    for sx in(-1,1):
        ex=388+sx*58
        r.part(r.E(ex,318,13,22),SKN)
        r.part(r.E(ex+sx*2,354,7,7),GLD)
    # rosto: oval com queixo levemente pontudo
    r.part(S(r,[(332,318),(338,282),(362,262),(388,258),(414,262),(438,282),(444,318),(436,364),(416,402),(388,414),(360,402),(340,364)]),SKN)
    # cabelo azul: cúpula alta, borda quase reta, arco de contas e joia
    r.part(S(r,[(334,268),(328,226),(354,196),(388,184),(422,196),(448,226),(442,268),(420,258),(388,252),(356,258)]),NV)
    r.part(S(r,[(346,226),(366,208),(388,202),(410,208),(430,226),(410,218),(388,214),(366,218)]),hx('#5a6cc0'),flat=True,outline=False)
    for i in range(9):
        t=i/8; x=346+t*84; y=226-26*(1-(2*t-1)**2)
        r.dot(x,y,hx('#e8d8e8'))
    for dx,dy in((-8,244),(0,239),(8,244)): r.dot(388+dx,dy,hx('#f0e0f0'))
    r.c.put(r.L([(388,188),(388,250)],1),NVD)
    r.c.put(r.L([(388,262),(388,300),(388,330)],1),SK2)
    # sobrancelhas azuis
    r.c.put(r.L([(338,282),(362,272),(384,278)],4),NV); r.c.put(r.L([(392,278),(414,272),(438,282)],4),NV)
    # olhos fechados: pálpebra azul em lente + linha de cílios + 3 cílios externos
    for ex,sx in((360,-1),(418,1)):
        r.part(S(r,[(ex-27,306),(ex-12,297),(ex+12,297),(ex+27,306),(ex+12,315),(ex-12,315)]),hx('#4d5eae'),flat=True,outline=False)
        r.c.put(r.L([(ex-27,307),(ex,319),(ex+27,307)],1),BK)
        for k in(1,2,3): r.c.put(r.L([(ex+sx*(24+k*3),308+k*2),(ex+sx*(32+k*5),306+k*8)],1),BK)
        r.dot(ex-sx*8,296,hx('#8b9be0'))
    # bochechas
    r.part(r.E(350,352,15,15),hx('#d0409a'),flat=True,outline=False); r.part(r.E(430,352,15,15),hx('#d0409a'),flat=True,outline=False)
    r.dot(388,342,hx('#c9a0b0'))
    # boca: lábios magenta, interior escuro com dentes costurados
    r.part(S(r,[(350,372),(388,364),(428,372),(424,388),(388,398),(356,388)]),LIP)
    r.part(S(r,[(360,376),(388,372),(418,376),(410,388),(388,391),(368,388)]),hx('#2a1626'),flat=True,outline=False)
    for xx in range(366,412,6): r.c.put(r.L([(xx,376),(xx,387)],1),hx('#e8e0e8'))
    r.c.put(r.L([(362,382),(414,382)],1),hx('#6a5068'))
    return c

def crop_compare(refpath,box,my,xc,scale,out):
    x0,y0,x1,y1=box
    ref=Image.open(refpath).convert('RGB').crop(box)
    k=scale/K
    ref=ref.resize((int(ref.width*k),int(ref.height*k)),Image.LANCZOS)
    img=my.img()
    X=lambda x:W/2+(x-xc)/K; Y=lambda y:y/K+2
    cr=img.crop((int(X(x0)),int(Y(y0)),int(X(x1)),int(Y(y1))))
    cr=cr.resize((cr.width*scale,cr.height*scale),Image.NEAREST)
    bg=Image.new('RGB',(ref.width+cr.width+60,max(ref.height,cr.height)+40),(21,21,31))
    bg.paste(ref,(20,20)); bg.paste(cr,(ref.width+40,20),cr); bg.save(out)

if __name__=='__main__':
    R='/home/user/site-ingles-/ballet/referencias/'
    f=RC(1117,440); foxy_head(f)
    crop_compare(R+'funtime_foxy_ref.jpg',(190,0,610,350),f.c,440,6,'h3_foxy.png')
    b=RC(1308,368); ballora_head(b)
    crop_compare(R+'ballora_ref.jpg',(290,170,490,450),b.c,368,6,'h3_ballora.png')
