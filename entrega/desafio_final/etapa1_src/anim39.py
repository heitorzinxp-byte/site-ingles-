"""Coreografia 00:39-00:55: transformacoes dos sprites que ja existem no projeto + efeitos e aderecos proprios."""
import math, random
from PIL import Image, ImageDraw
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def eout(u): u=max(0,min(1,u)); return 1-(1-u)**3
def fox(t):
    """x, virado, passo, inclinacao, achatamento, altura do pulo, correndo, com bandeja"""
    d=dict(x=44,flip=False,step=0,lean=0,sq=1.0,hop=0,run=False,tray=True)
    if t<41.15: d.update(sq=1+.025*math.sin(t*7), hop=1.5*abs(math.sin(t*3.5)))
    elif t<41.43: u=ease((t-41.15)/.28); d.update(x=int(44-8*u),lean=int(-5*u),sq=1-.12*u)                     # pega impulso
    elif t<41.95: u=(t-41.43)/.52; d.update(x=int(36+320*u*u*(1.6-.6*u)),lean=6,sq=1.05,hop=7*abs(math.sin(u*math.pi*3)),step=int(t*18)%2,run=True)
    elif t<42.50: u=(t-41.95)/.55; d.update(x=int(356-206*eout(u)),flip=True,lean=6,sq=1.05,hop=7*abs(math.sin(u*math.pi*3))*(1-u*.6),step=int(t*18)%2,run=True)
    elif t<42.80: u=(t-42.50)/.30; d.update(x=int(150+4*eout(u)),flip=True,lean=int(-7*(1-u)),sq=1-.10*math.sin(u*math.pi))   # derrapa
    else:
        d.update(x=154,tray=t<43.45)
        if 44.4<=t<45.4: d.update(hop=6*abs(math.sin((t-44.4)*math.pi*2)), sq=1+.04*math.sin((t-44.4)*math.pi*4))
    return d
def dust(im,x,y,k,age,seed=0):
    if not 0<=age<.45: return
    d=ImageDraw.Draw(im,'RGBA'); r=random.Random(seed)
    for i in range(7):
        a=age/.45; dx=(r.random()-.5)*44*(.3+a); dy=-r.random()*14*a; rr=(2+r.random()*4)*(1-a*.5)
        d.rectangle([(x+dx-rr)*k,(y+dy-rr)*k,(x+dx+rr)*k,(y+dy+rr)*k],fill=(208,196,210,int(190*(1-a))))
def speed(im,x,fy,k,sgn,t):
    d=ImageDraw.Draw(im,'RGBA'); r=random.Random(int(t*30))
    for i in range(9):
        yy=fy-14-r.random()*110; l=26+r.random()*46; x1=x-sgn*(26+r.random()*16)
        d.line([x1*k,yy*k,(x1-sgn*l)*k,yy*k],fill=(255,255,255,int(90+r.random()*130)),width=k)
def burst(im,x,y,k,age,text=None,font=None):
    if not 0<=age<.5: return
    d=ImageDraw.Draw(im,'RGBA'); a=age/.5
    for i in range(10):
        an=i*math.pi/5; r0=10+26*eout(a); r1=r0+9*(1-a)
        d.line([(x+math.cos(an)*r0)*k,(y+math.sin(an)*r0)*k,(x+math.cos(an)*r1)*k,(y+math.sin(an)*r1)*k],fill=(255,224,80,int(255*(1-a*a))),width=2*k)
    if text and font: d.text((x*k,(y-38-10*a)*k),text,font=font,fill=(255,238,120,255),anchor='mm',stroke_width=k,stroke_fill=(70,30,10,255))
# ------------------------------------------------------------ solo do Bonnie
B0,BPM=48.5,132
def beat(t): return (t-B0)*BPM/60.0
def pulse(t): return max(0.0,1-(beat(t)%1)*3.2)
def solo(t):
    """achatamento, rotacao, pulo, angulo da guitarra, deslocamento da palheta"""
    b=beat(t); big=t>=52.6
    sq=1-(.07 if big else .045)*abs(math.sin(math.pi*b))
    rot=(6 if big else 3.5)*math.sin(math.pi*b/2)
    hop=0
    if 53.1<=t<54.0: u=(t-53.1)/.9; hop=34*4*u*(1-u)                      # salto do solo
    ang=-8+(12 if big else 7)*math.sin(math.pi*b/2)
    strum=(5 if big else 4)*math.sin(math.pi*b*2)
    return sq,rot,hop,ang,strum
def stage(im,k,t):
    """holofotes e caixas de som (aderecos proprios) atras do Bonnie"""
    lay=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    cols=[(255,80,150),(80,190,255),(255,210,80),(150,110,255)]; i=int(beat(t))
    for j,(sx,tx) in enumerate(((20,100),(250,170))):
        c=cols[(i+j*2)%4]; sw=18*math.sin(t*2.2+j*3)
        d.polygon([(sx*k,150*k),((tx-48+sw)*k,414*k),((tx+48+sw)*k,414*k)],fill=c+(46+int(30*pulse(t)),))
        d.ellipse([(tx-52+sw)*k,402*k,(tx+52+sw)*k,424*k],fill=c+(70,))
    im.alpha_composite(lay); d=ImageDraw.Draw(im)
    for x in (62,208):
        g=1+.07*pulse(t); w,h=21*g,58*g
        d.rectangle([(x-w)*k,(412-h)*k,(x+w)*k,412*k],fill=(34,28,40,255),outline=(12,8,16,255),width=k*2)
        for cy,rr in ((412-h*.70,9),(412-h*.27,14)):
            r=rr*(1+.22*pulse(t)); d.ellipse([(x-r)*k,(cy-r)*k,(x+r)*k,(cy+r)*k],fill=(70,62,80,255),outline=(14,10,18,255),width=k); d.ellipse([(x-r*.4)*k,(cy-r*.4)*k,(x+r*.4)*k,(cy+r*.4)*k],fill=(150,140,165,255))
def notes(im,x,y,k,t):
    d=ImageDraw.Draw(im,'RGBA'); cols=[(120,220,255),(255,120,190),(255,220,90),(150,255,160)]
    first=int(beat(t))
    for i in range(first-4,first+1):
        if i<0: continue
        age=(beat(t)-i)*60/BPM
        if not 0<=age<1.6: continue
        side=1 if i%2 else -1; nx=x+side*(16+44*age)+5*math.sin(age*9+i); ny=y-62*age-6; c=cols[i%4]+(int(255*(1-age/1.6)),); s=1+.5*(i%3==0); o=(20,20,50,int(230*(1-age/1.6)))
        d.ellipse([(nx-4*s)*k,(ny-3*s)*k,(nx+3*s)*k,(ny+3*s)*k],fill=c,outline=o); d.line([(nx+3*s)*k,ny*k,(nx+3*s)*k,(ny-15*s)*k],fill=c,width=int(2*k*s)); d.line([(nx+3*s)*k,(ny-15*s)*k,(nx+10*s)*k,(ny-11*s)*k],fill=c,width=int(2*k*s))
def strumfx(im,x,y,k,t):
    a=pulse(t)
    if a<=0: return
    d=ImageDraw.Draw(im,'RGBA')
    for i in range(3):
        r=14+7*i+8*(1-a); d.arc([(x-r)*k,(y-r)*k,(x+r)*k,(y+r)*k],-42,42,fill=(255,255,255,int(210*a)),width=k)
