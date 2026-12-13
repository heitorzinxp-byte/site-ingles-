"""Final do vídeo: animações amarradas, quadro a quadro, às palavras da fala do Heitor (que começa no quadro 576) e à batida de 120 bpm (15 quadros por tempo)."""
import math
from pxfont import pxtext
PINK=(255,61,139); CY=(56,224,255); GOLD=(255,210,70); INK=(12,6,28); WHITE=(255,255,255)
VF=None
def vf(n): return float(VF[min(n,len(VF)-1)]) if VF is not None else 0.0
def popscale(k,d=8):
    if k<0: return 0.0
    s=min(k/d,1.0); return s+0.22*math.sin(s*math.pi)*(1-s*.3)
def ch(a,b,c,e,r=4): return [(a+r,b),(c-r,b),(c,b+r),(c,e-r),(c-r,e),(a+r,e),(a,e-r),(a,b+r)]
def plate(d,x0,y0,x1,y1,col,hi,lo,r=4):
    d.polygon([(px+2,py+3) for px,py in ch(x0,y0,x1,y1,r)],fill=(5,3,14)); d.polygon(ch(x0,y0,x1,y1,r),fill=WHITE); d.polygon(ch(x0+1,y0+1,x1-1,y1-1,r-1),fill=lo)
    d.polygon(ch(x0+2,y0+2,x1-2,y1-3,r-1),fill=col); d.polygon(ch(x0+3,y0+3,x1-3,y0+(y1-y0)//2,max(1,r-2)),fill=hi)
def thumb(d,ix,iy,c): d.rectangle([ix,iy+5,ix+3,iy+12],fill=c); d.polygon([(ix+5,iy+5),(ix+8,iy),(ix+10,iy+1),(ix+9,iy+5),(ix+13,iy+5),(ix+13,iy+12),(ix+5,iy+12)],fill=c)
def bell(d,ix,iy,c,sw=0): d.polygon([(ix+6+sw,iy),(ix+9+sw,iy+3),(ix+10+sw,iy+8),(ix+12+sw,iy+10),(ix+sw,iy+10),(ix+2+sw,iy+8),(ix+3+sw,iy+3)],fill=c); d.rectangle([ix+5+sw,iy+11,ix+7+sw,iy+12],fill=c)
def heart(d,x,y,c): d.rectangle([x,y,x+1,y+1],fill=c); d.rectangle([x+3,y,x+4,y+1],fill=c); d.rectangle([x,y+1,x+4,y+2],fill=c); d.rectangle([x+1,y+3,x+3,y+3],fill=c); d.point((x+2,y+4),fill=c)
def spark(d,x,y,c): d.point((x,y),fill=c); d.line([x-2,y,x+2,y],fill=c); d.line([x,y-2,x,y+2],fill=c)
def cursor(d,x,y,sq=1.0):
    pts=[(0,0),(0,11),(3,8),(5,13),(7,12),(5,7),(9,7)]; P=[(x+int(px*sq),y+int(py*sq)) for px,py in pts]
    d.polygon([(a+1,b+1) for a,b in P],fill=(5,3,14)); d.polygon(P,fill=WHITE,outline=INK)
CTA0=576
def draw(im,d,nn):
    k=nn-CTA0; t=k/30.0; v=vf(nn); beat=math.exp(-(k%15)/4.0)
    # equalizador pixelado que dança com a voz real
    cols=[PINK,CY,GOLD]
    for i in range(11):
        h=2+int(14*v*(0.3+0.7*abs(math.sin(nn*.55+i*1.7)))); x=88+i*9; c=cols[i%3]
        d.rectangle([x,383-h,x+5,383],fill=c); d.rectangle([x,383-h,x+5,383-h],fill=WHITE)
    cx,cy=135,312
    if 3<=k<69:    # A: "deixe aí nos comentários se você achou" — balão digitando, ✓ em "achou"
        sc=popscale(k-3)*(1+.05*v)*(1 if k<64 else max(0,1-(k-64)/5)); bw,bh=int(48*sc),int(25*sc)
        if bw>2:
            plate(d,cx-bw,cy-bh,cx+bw,cy+bh,(255,236,120),(255,248,190),(190,150,40),5)
            d.polygon([(cx-22,cy+bh-2),(cx-10,cy+bh-2),(cx-24,cy+bh+11)],fill=WHITE); d.polygon([(cx-21,cy+bh-3),(cx-12,cy+bh-3),(cx-22,cy+bh+7)],fill=(255,236,120))
            if sc>.7:
                for i in range(3):
                    off=-3 if (k//4)%3==i else 0; d.ellipse([cx-17+i*14,cy-3+off,cx-11+i*14,cy+3+off],fill=INK)
        if k>=53:
            s=popscale(k-53,6)*(1 if k<64 else max(0,1-(k-64)/5)); r=int(10*s)
            if r>1: d.ellipse([cx+36-r,cy-27-r,cx+36+r,cy-27+r],fill=(70,220,120),outline=WHITE); d.line([cx+32,cy-27,cx+35,cy-24],fill=WHITE); d.line([cx+35,cy-24,cx+41,cy-31],fill=WHITE)
    if 71<=k<153:    # B: "diga quantos segundos demorou" — cronômetro contando, tique-taque, para em "demorou"
        sc=popscale(k-71,7)*(1 if k<148 else max(0,1-(k-148)/5)); R=int(21*sc); shake=(((k//2)%2)*2-1) if 108<=k<120 else 0; sx,sy=cx+shake,cy-6
        if R>3:
            d.rectangle([sx-3,sy-R-5,sx+3,sy-R-1],fill=INK); d.ellipse([sx-R-1,sy-R-1,sx+R+1,sy+R+1],fill=WHITE); d.ellipse([sx-R+1,sy-R+1,sx+R-1,sy+R-1],fill=(245,245,252),outline=INK)
            for q in range(12): a=q*math.pi/6; d.point((sx+int((R-4)*math.sin(a)),sy-int((R-4)*math.cos(a))),fill=INK)
            ang=(k-71)*.21 if k<143 else (143-71)*.21; d.line([sx,sy,sx+int((R-6)*math.sin(ang)),sy-int((R-6)*math.cos(ang))],fill=(225,30,70)); d.point((sx,sy),fill=INK)
            sec=min(7,(k-72)//10) if k>=72 else 0; blink=(k>=143 and (k//3)%2==0)
            d.rectangle([cx-26,cy+19,cx+26,cy+37],fill=(8,16,20),outline=WHITE); d.rectangle([cx-24,cy+21,cx+24,cy+35],outline=(30,70,60))
            if not blink: pxtext(im,f"0:0{sec}",cx,cy+28,2,(90,255,170),None,None)
            if 143<=k<150: d.ellipse([sx-R-5,sy-R-5,sx+R+5,sy+R+5],outline=(255,240,120))
    if 156<=k<189:    # C: "achou difícil?" — careta com gota de suor e interrogação
        sc=popscale(k-156,7)*(1 if k<184 else max(0,1-(k-184)/5)); R=int(20*sc); jx=((k//2)%2) if k>=168 else 0
        if R>3:
            fx,fy=cx+jx,cy
            d.ellipse([fx-R-1,fy-R-1,fx+R+1,fy+R+1],fill=INK); d.ellipse([fx-R+1,fy-R+1,fx+R-1,fy+R-1],fill=(255,214,70)); d.ellipse([fx-R+3,fy-R+2,fx-R+11,fy-R+8],fill=(255,236,150))
            for ex in(-7,7): d.ellipse([fx+ex-3,fy-5,fx+ex+3,fy+3],fill=WHITE,outline=INK); d.point((fx+ex,fy-1),fill=INK)
            d.line([fx-11,fy-9,fx-4,fy-12],fill=INK); d.line([fx+11,fy-9,fx+4,fy-12],fill=INK)
            for q in range(-6,7,2): d.point((fx+q,fy+10+int(1.5*math.sin(q*.8+k*.5))),fill=INK)
            dy=(k%18)//2; d.polygon([(fx+R-2,fy-12+dy),(fx+R-5,fy-6+dy),(fx+R+1,fy-6+dy)],fill=CY,outline=INK)
            if k>=168:
                s=popscale(k-168,6); pxtext(im,"?",fx+R+16,fy-R-2-int(3*math.sin(k*.4)),max(1,int(3*s)),(255,255,255),(150,20,80),(5,3,14))
    if k>=189:    # D: "deixe o like (7,0 s) e se inscreva (7,78 s) para mais vídeos assim" — cursor clica nos botões
        ky=k-189; 
        def clicked(ev,kk): return kk>=ev
        for cxb,lab,col,hi,lo,ev in((75,"LIKE",CY,(170,245,255),(20,120,160),210),(195,"INSCREVA-SE",(255,60,70),(255,150,150),(130,10,30),233)):
            on=k>=ev; kk=k-ev; sc=popscale(kk,8) if on else min(1.0,popscale(k-196,6))*0.92
            if sc<=.05: continue
            w,h=int(52*sc),int(23*sc)+(2 if on and (k%15)<3 else 0); x0,y0,x1,y1=cxb-w,337-h,cxb+w,337+h
            if on: plate(d,x0,y0,x1,y1,col,hi,lo,4)
            else: plate(d,x0,y0,x1,y1,(88,84,108),(130,126,150),(52,48,70),4)
            ic=INK if on else (30,26,44)
            if lab=="LIKE": thumb(d,x0+9,337-7-(3 if on and kk<6 else 0),ic); pxtext(im,"LIKE",cxb+9,337,2,ic,hi if on else None,None)
            else: bell(d,x0+7,337-7,ic,sw=int(2*math.sin(kk*.9)*math.exp(-kk/18)) if on else 0); pxtext(im,"INSCREVA-SE",cxb+9,337,1,ic,hi if on else None,None)
            if on and kk<10: 
                for q in range(8): a=q*math.pi/4; r_=8+kk*3; d.point((cxb+int(r_*1.6*math.cos(a)),337+int(r_*math.sin(a))),fill=WHITE)
            if on and k>=245:
                gl=WHITE if (k//6)%2 else hi; d.line([x0+4,y0-2,x1-4,y0-2],fill=gl); d.line([x0+4,y1+2,x1-4,y1+2],fill=gl)
                if (k//5+cxb)%3==0: spark(d,x0+6,y0+4,WHITE); 
        if k>=212:    # corações do like sobem
            for q in range(5):
                a=(k-212-q*7)
                if 0<=a<34: heart(d,50+q*12+int(3*math.sin(a*.3+q)),330-a,(255,80+q*20,120))
        # cursor: sai do centro, clica no LIKE e depois no INSCREVA-SE
        def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
        if k<210: u=ease((k-189)/21); px,py=135+(80-135)*u,372+(344-372)*u
        elif k<233: u=ease((k-212)/21); px,py=80+(200-80)*u,344+(2)*u
        else: px,py=200+int(2*math.sin(k*.2)),346+int(2*math.cos(k*.2))
        sq=.8 if (k in(209,210,211,232,233,234)) else 1.0
        cursor(d,int(px),int(py),sq)
