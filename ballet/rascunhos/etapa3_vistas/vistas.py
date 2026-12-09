"""Perfis (olhando para a direita) de Funtime Foxy e Ballora, no mesmo método do canal."""
import math
from PIL import Image, ImageDraw
import estilo as E
from estilo import *
FAR=("#6c6878","#aaa6b4","#d6d2de"); FARP=("#7a2a50","#b8587a","#d890a8")
def _tail(d,cx):
    C=[(cx-34-120*math.sin(t*1.2),410-160*t**1.2-6*t) for t in [i/40 for i in range(41)]]
    Wd=[4+29*math.sin(math.pi*min(1,i/40*0.9+0.12))**0.8 for i in range(41)]
    def edge(sg,off=0,rng=range(41)):
        out=[]
        for i in rng:
            j=min(40,i+1); k=max(0,i-1); dx=C[j][0]-C[k][0]; dy=C[j][1]-C[k][1]; n=math.hypot(dx,dy) or 1
            out.append((C[i][0]+sg*(-dy/n)*(Wd[i]-off),C[i][1]+sg*(dx/n)*(Wd[i]-off)))
        return out
    def sick(col,off=0,rng=range(41)): d.polygon(edge(1,off,rng)+edge(-1,off,rng)[::-1],fill=col)
    sick(PD[0]); sick(PD[1],3); sick(PD[2],12,range(4,18))
    r_=range(22,38); d.polygon(edge(-1,2,r_)+[C[i] for i in r_][::-1],fill=WH[1])
def foxy_lado(eyes="on",mouth=6):
    W,H=480,600; L=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(L); cx=232; hx,hy=cx+14,150
    _tail(d,cx)
    # braço de trás e perna de trás (paleta escura)
    limb(d,(cx-6,248),(cx-18,318),28,FAR); limb(d,(cx-18,318),(cx-6,386),26,FAR); part(d,[cx-26,372,cx+6,408],FAR,10)
    part(d,[cx-18,396,cx+30,456],FAR,12); part(d,[cx-18,450,cx+30,472],MT,8,o=3); part(d,[cx-22,468,cx+34,500],FARP,14,o=4)
    part(d,[cx-14,494,cx+30,556],FAR,10); part(d,[cx-18,540,cx+62,580],FAR,12)
    # perna da frente
    part(d,[cx-30,396,cx+22,456],WH,12); d.rounded_rectangle([cx-20,404,cx+8,444],6,fill=WH[2],outline=WH[0],width=2); part(d,[cx-30,450,cx+22,472],MT,8,o=3)
    part(d,[cx-34,468,cx+26,500],PK,14,o=4); part(d,[cx-26,494,cx+20,556],WH,10)
    for i in range(3): d.ellipse([cx+10,508+i*16,cx+18,516+i*16],fill=BKP[0])
    part(d,[cx-30,540,cx+60,580],WH,14)
    for t in(34,44,54): d.polygon([(cx+t,560),(cx+t+8,560),(cx+t+10,574),(cx+t+2,586)],fill=PD[1]); d.line([cx+t,560,cx+t,578],fill=WH[0],width=2)
    # pelve e tronco estreitos
    part(d,[cx-46,350,cx+44,424],WH,ell=True,o=6); part(d,[cx+4,362,cx+42,414],PK,12,o=4)
    d.rounded_rectangle([cx-40,340,cx+40,358],6,fill=MT[0]); d.rounded_rectangle([cx-40,340,cx+36,354],6,fill=MT[1])
    poly(d,[(cx-40,226),(cx+36,226),(cx+32,320),(cx+26,356),(cx-32,356),(cx-38,320)],WH,4)
    poly(d,[(cx+8,236),(cx+34,236),(cx+30,320),(cx+24,354),(cx+8,354)],PK,3)
    part(d,[cx+10,256,cx+40,304],WH,ell=True,o=3); d.ellipse([cx+16,264,cx+38,296],fill="#706a78")
    d.line([cx-30,240,cx-28,350],fill=WH[0],width=3)
    # braço da frente
    part(d,[cx-26,222,cx+26,274],WH,ell=True,o=4); d.ellipse([cx-8,244,cx+10,262],fill=MT[1],outline=MT[0])
    limb(d,(cx,248),(cx+22,324),32,WH); d.ellipse([cx+4,306,cx+40,342],fill=MT[1],outline=MT[0],width=2); limb(d,(cx+22,324),(cx+50,392),28,WH)
    hand_fn(d,(cx+50,392),"fist")
    # pescoço e gravata lateral
    d.rectangle([hx-24,hy+50,hx+2,hy+88],fill=MT[1]); d.line([hx-24,hy+60,hx+2,hy+60],fill=MT[0],width=2)
    # orelha de trás, crânio, orelha da frente
    poly(d,[(hx-62,hy-36),(hx-50,hy-120),(hx-22,hy-70),(hx-14,hy-50)],WH,3); d.polygon([(hx-52,hy-52),(hx-46,hy-100),(hx-30,hy-68)],fill=FARP[1])
    part(d,[hx-60,hy-62,hx+44,hy+54],WH,ell=True,o=5)
    poly(d,[(hx-30,hy-44),(hx-6,hy-124),(hx+22,hy-96),(hx+24,hy-44)],WH,3)
    d.polygon([(hx-18,hy-52),(hx-2,hy-108),(hx+14,hy-90),(hx+14,hy-52)],fill=PK[1]); d.line([(hx-12,hy-56),(hx-2,hy-96)],fill=PK[2],width=3)
    # bochecha, focinho alongado, nariz, dentes, olho
    part(d,[hx-26,hy+6,hx+14,hy+46],("#5a0c38","#c02870","#f060a8"),ell=True,o=4)
    MZ=[(hx+14,hy-4),(hx+62,hy+6),(hx+92,hy+16),(hx+98,hy+34),(hx+84,hy+60),(hx+30,hy+66),(hx+8,hy+44)]
    d.polygon(MZ,fill=PK[0]); d.polygon([(x-2,y-2) for x,y in MZ],fill=PK[1]); d.line([(hx+22,hy+4),(hx+60,hy+10)],fill=PK[2],width=4)
    d.ellipse([hx+78,hy+8,hx+104,hy+30],fill=INK); d.ellipse([hx+84,hy+11,hx+92,hy+16],fill="#8a8a96")
    d.rounded_rectangle([hx+26,hy+34,hx+92,hy+54],5,fill="#240812")
    for x in range(hx+30,hx+90,9): d.polygon([(x,hy+34),(x+8,hy+34),(x+4,hy+46)],fill=TEETH,outline="#8a7c80")
    for x in range(hx+34,hx+86,9): d.polygon([(x,hy+54),(x+8,hy+54),(x+4,hy+44)],fill=TEETH,outline="#8a7c80")
    ex,ey=hx+34,hy-14
    d.ellipse([ex-21,ey-19,ex+21,ey+19],fill=PK[0]); d.ellipse([ex-19,ey-17,ex+19,ey+17],fill=PK[1])
    d.ellipse([ex-16,ey-16,ex+16,ey+16],fill="#f6eaf0",outline=INK,width=2); d.ellipse([ex-4,ey-11,ex+18,ey+11],fill="#e8a020",outline="#7a3a08",width=2); d.ellipse([ex+6,ey-4,ex+14,ey+6],fill=INK); d.ellipse([ex+2,ey-9,ex+8,ey-3],fill="#fff")
    d.chord([ex-17,ey-17,ex+17,ey+17],195,345,fill=WH[1]); d.arc([ex-17,ey-17,ex+17,ey+17],195,345,fill=PD[1],width=3)
    d.polygon([(ex-24,ey-24),(ex+22,ey-30),(ex+22,ey-22),(ex-24,ey-17)],fill=PD[1])
    d.line([(hx-8,hy-62),(hx-6,hy-84),(hx+8,hy-96),(hx+20,hy-90)],fill=WH[0],width=7); d.line([(hx-8,hy-62),(hx-6,hy-84),(hx+8,hy-96),(hx+20,hy-90)],fill=WH[1],width=4)
    by=hy+84; d.polygon([(hx-18,by),(hx+16,by-14),(hx+18,by+18)],fill=RD[1],outline=RD[0]); d.ellipse([hx-8,by-8,hx+8,by+10],fill=RD[0])
    return finish(L)
def ballora_lado():
    W,H=480,780; L=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(L); cx=236; hx,hy=cx+6,232
    FS_=("#8a7a90","#cbb6bc","#e8d8d8")
    def braco(off,col,hand=True):
        p0=(cx-4+off,352); p1=(cx+34+off,230); p2=(cx+6+off,66)
        pts=[((1-t)**2*p0[0]+2*(1-t)*t*(cx+70+off)+t*t*p2[0],(1-t)**2*p0[1]+2*(1-t)*t*(190)+t*t*p2[1]) for t in [i/40 for i in range(41)]]
        for p in pts: d.ellipse([p[0]-18,p[1]-18,p[0]+18,p[1]+18],fill=col[0])
        for p in pts: d.ellipse([p[0]-17,p[1]-17,p[0]+13,p[1]+13],fill=col[1])
        for i in (10,11,12,13,14): pp=pts[i]; d.rounded_rectangle([pp[0]-8,pp[1]-8,pp[0]+8,pp[1]+8],5,fill=LV[1])
        em=pts[20]; d.rounded_rectangle([em[0]-21,em[1]-9,em[0]+21,em[1]+9],4,fill=BKP[1],outline=INK)
        wr=pts[-1]; d.ellipse([wr[0]-16,wr[1]-14,wr[0]+16,wr[1]+14],fill=col[1],outline=col[0],width=2)
        for k in range(3): limb(d,(wr[0]-6+k*6,wr[1]-8),(wr[0]-4+k*5,wr[1]-34-k*2),8,col)
    braco(-44,("#a89aa4","#d8c4c8","#f0e4e4"))
    # pernas (trás e frente), sapatilhas de ponta, treliça lateral
    for off,col in((-16,FS_),(10,SK)):
        lx=cx+off
        part(d,[lx-24,540,lx+24,618],col,12); part(d,[lx-20,610,lx+20,636],LV,10,o=3)
        d.rounded_rectangle([lx-22,630,lx+22,696],6,fill=NV[0]); d.rounded_rectangle([lx-20,632,lx+20,694],6,fill=col[1])
        lat=Image.new("RGBA",L.size); ld=ImageDraw.Draw(lat)
        for k in range(-4,6): ld.line([(lx-22+k*18,632),(lx-22+k*18+40,694)],fill=NV[1],width=4); ld.line([(lx+22-k*18,632),(lx+22-k*18-40,694)],fill=NV[1],width=4)
        mk=Image.new("L",L.size,0); ImageDraw.Draw(mk).rounded_rectangle([lx-20,632,lx+20,694],6,fill=255); L.paste(lat,(0,0),Image.composite(lat.getchannel("A"),Image.new("L",L.size,0),mk)); d=ImageDraw.Draw(L)
        d.rectangle([lx-24,628,lx+24,640],fill=NV[1],outline=NV[0]); d.rectangle([lx-24,686,lx+24,698],fill=NV[1],outline=NV[0])
        poly(d,[(lx-22,696),(lx+22,696),(lx+20,740),(lx+8,762),(lx-12,762),(lx-20,740)],NV,3); d.ellipse([lx+6,704,lx+16,714],fill=GD[1],outline=GD[0])
    # short, tronco estreito com busto à frente
    part(d,[cx-46,500,cx+46,572],NV,ell=True,o=6); part(d,[cx-26,430,cx+26,500],SK,12)
    part(d,[cx-46,338,cx+40,442],SK,ell=True,o=6); part(d,[cx-4,344,cx+56,420],NV,ell=True,o=5); d.arc([cx+2,352,cx+50,410],200,300,fill=NV[2],width=4)
    d.line([cx-8,452,cx+30,456],fill=BKP[0],width=3)
    # saia vista de lado (sino com pétalas) e bolinhas
    hem=[]
    for i in range(33):
        t=i/32; x=cx-104+208*t; w=abs(((t*5)%1)-.5)*2; hem.append((x,490+30*(1-w)**.7+4*math.sin(t*6.28)))
    d.polygon([(cx-30,446),(cx+30,446)]+hem[::-1],fill=MG[0]); d.polygon([(x-3,y-3) for x,y in [(cx-30,446),(cx+30,446)]+hem[::-1]],fill=MG[1])
    for k in range(-4,5): d.line([(cx+k*4,448),(cx+k*22,490)],fill=MG[0],width=3)
    d.line(hem,fill="#f4e8f6",width=4)
    for i in range(3,33,7): x,y=hem[i]; d.line([(x,y),(x,y+16)],fill="#d8d0d8",width=2); d.ellipse([x-8,y+14,x+8,y+30],fill=GD[1],outline=GD[0],width=2)
    # braço da frente
    braco(-14,("#c9b8c0",SK[1],SK[2]))
    # pescoço, cabeça de perfil
    d.rectangle([hx-14,hy+62,hx+12,hy+104],fill="#3a3340"); [d.line([hx-14,y,hx+12,y],fill="#6a6272",width=2) for y in(hy+72,hy+82,hy+92)]
    part(d,[hx-52,hy-82,hx+44,hy+70],SK,ell=True,o=6)
    d.polygon([(hx+36,hy+2),(hx+54,hy+22),(hx+36,hy+26)],fill=SK[1],outline=SK[0])     # nariz
    d.pieslice([hx-60,hy-112,hx+40,hy+30],170,360,fill=NV[0]); d.pieslice([hx-58,hy-112,hx+38,hy+26],170,360,fill=NV[1])
    d.pieslice([hx-64,hy-60,hx-10,hy+50],90,270,fill=NV[1])                              # cabelo atrás da orelha
    part(d,[hx-34,hy-146,hx+14,hy-98],NV,ell=True,o=5)
    for i in range(8): t=i/7; x=hx-44+t*80; y=hy-66-26*(1-(2*t-1)**2); d.ellipse([x-4,y-4,x+4,y+4],fill="#f0e4f4")
    part(d,[hx-16,hy-8,hx+6,hy+30],SK,ell=True,o=3); d.ellipse([hx-12,hy+32,hx+2,hy+46],fill=GD[1],outline=GD[0],width=2)
    ex=hx+20; d.line([(hx+6,hy-14),(ex,hy-22),(hx+40,hy-12)],fill=NV[1],width=7)
    d.ellipse([ex-18,hy-8,ex+18,hy+14],fill=NV[1],outline=NV[0],width=2); d.arc([ex-18,hy-2,ex+18,hy+22],10,170,fill=INK,width=3)
    for k in(0,1,2): d.line([(ex+16+k*3,hy+8+k*2),(ex+24+k*4,hy+6+k*7)],fill=INK,width=2)
    d.ellipse([hx+8,hy+26,hx+34,hy+52],fill="#d0409a")
    d.ellipse([hx+14,hy+46,hx+42,hy+66],fill="#c8307a",outline="#6a0c40",width=2); d.rounded_rectangle([hx+20,hy+52,hx+38,hy+60],3,fill="#2a1626")
    return finish(L)
if __name__=="__main__":
    E.FS=0.5
    E.sheet([foxy_lado(),ballora_lado()],3,"t_lados.png")
