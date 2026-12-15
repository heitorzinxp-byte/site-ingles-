import numpy as np, math, random
from PIL import Image, ImageDraw, ImageFont
import expr_lib as EX
W,H=270,480
B4=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16.0
BAY=np.tile(B4,(H//4+1,W//4+1))[:H,:W]
def stip(mask,rgb,a):
    """máscara 0..1 -> camada RGBA pontilhada (dither de Bayer), sem gradiente liso"""
    m=(mask>BAY); L=np.zeros((H,W,4),np.uint8); L[m]=(*rgb,a); return Image.fromarray(L,'RGBA')
def radial(cx,cy,r,rx=1.0):
    yy,xx=np.mgrid[0:H,0:W]; d=np.sqrt(((xx-cx)/rx)**2+(yy-cy)**2)/r; return np.clip(1-d,0,1)
# ---------- sprites: luz de recorte (esq/topo) e sombra (dir/base) ----------
def light_sprite(s,key=(205,220,255),warm=(255,214,150)):
    a=np.array(s).astype(np.int32); al=a[...,3]>0
    L=np.zeros_like(al); R=np.zeros_like(al)
    L[:,1:]=al[:,1:]&~al[:,:-1]; T=np.zeros_like(al); T[1:]=al[1:]&~al[:-1]
    Rr=np.zeros_like(al); Rr[:,:-1]=al[:,:-1]&~al[:,1:]; Bt=np.zeros_like(al); Bt[:-1]=al[:-1]&~al[1:]
    # luz de recorte: um pixel interno junto à borda esquerda/topo (clareia sem mudar a silhueta)
    inner=np.zeros_like(al); inner[:,:-1]|=L[:,1:]; inner[:-1]|=T[1:]
    rim=(L|T|inner)&al
    for c in range(3): a[...,c]=np.where(rim,np.minimum(255,a[...,c]*.82+np.array(key)[c]*.30+25),a[...,c])
    sh=(Rr|Bt)&al
    for c in range(3): a[...,c]=np.where(sh,a[...,c]*.78,a[...,c])
    return Image.fromarray(a.astype(np.uint8),'RGBA')
# ---------- expressões mais fortes (freddy/foxy) ----------
BK=(18,8,10)
def tb(d,x,y,ang,w=18,th=4,col=BK,hl=(255,255,255)):
    for t in range(th): d.line([x-w/2,y-ang+t,x+w/2,y+ang+t],fill=col)
    d.line([x-w/2,y-ang-1,x+w/2,y+ang-1],fill=(70,40,30))
def widen(d,x,y,r):
    d.ellipse([x-r-3,y-r-3,x+r+3,y+r+3],fill=(250,250,255),outline=BK)
    d.ellipse([x-2,y-2,x+2,y+2],fill=BK)
def squint(d,x,y,r,fur,up,dn):
    d.rectangle([x-r-1,y-r-4,x+r+1,y-r-4+up],fill=fur); d.line([x-r-1,y-r-4+up,x+r+1,y-r-4+up],fill=BK)
    if dn: d.rectangle([x-r-1,y+r-dn+1,x+r+1,y+r+2],fill=fur); d.line([x-r-1,y+r-dn+1,x+r+1,y+r-dn+1],fill=BK)
def polish(s,who,name):
    if who=='bb': return s
    wk='freddy' if who=='freddyn' else who
    L=EX.LM[wk]; fur=L['fur']; (ex0,ey0),(ex1,ey1)=L['eyes']; r=L['r']
    s=s.copy(); d=ImageDraw.Draw(s)
    if name=='raiva':     squint(d,ex0,ey0,r,fur,7,2); squint(d,ex1,ey1,r,fur,7,2); tb(d,ex0,ey0-10,5); tb(d,ex1,ey1-10,-5)
    elif name=='medo':    widen(d,ex0,ey0,r); widen(d,ex1,ey1,r); tb(d,ex0,ey0-14,-5,16); tb(d,ex1,ey1-14,5,16)
    elif name=='moeda':
        for (cx,cy) in ((ex0,ey0),(ex1,ey1)):   # olhos de moeda de ouro: disco dourado, aro escuro, "$" e brilho
            rr=r+2; d.ellipse([cx-rr,cy-rr,cx+rr,cy+rr],fill=(255,204,40),outline=(120,70,0),width=1)
            d.ellipse([cx-rr+2,cy-rr+2,cx+rr-2,cy+rr-2],outline=(255,236,140))
            d.line([cx,cy-rr+3,cx,cy+rr-3],fill=(150,90,0),width=1)
            d.arc([cx-3,cy-5,cx+3,cy],20,270,fill=(150,90,0)); d.arc([cx-3,cy,cx+3,cy+5],200,90,fill=(150,90,0))
            d.point([(cx-rr+3,cy-rr+3),(cx-rr+4,cy-rr+3),(cx-rr+3,cy-rr+4)],fill=(255,255,255))
        tb(d,ex0,ey0-14,-4,16); tb(d,ex1,ey1-14,4,16)
    elif name=='gritando':squint(d,ex0,ey0,r,fur,6,0); squint(d,ex1,ey1,r,fur,6,0); tb(d,ex0,ey0-10,6); tb(d,ex1,ey1-10,-6)
    elif name=='alterado':tb(d,ex0,ey0-14,-4); tb(d,ex1,ey1-8,5); squint(d,ex1,ey1,r,fur,5,0)
    elif name=='revoltado':squint(d,ex0,ey0,r,fur,8,3); squint(d,ex1,ey1,r,fur,5,0); tb(d,ex0,ey0-9,6); tb(d,ex1,ey1-11,-3)
    elif name=='se_contendo':squint(d,ex0,ey0,r,fur,5,3); squint(d,ex1,ey1,r,fur,5,3); tb(d,ex0,ey0-8,3); tb(d,ex1,ey1-8,-3)
    elif name=='vergonha':tb(d,ex0,ey0-13,-4,16); tb(d,ex1,ey1-13,4,16); squint(d,ex0,ey0,r,fur,4,0); squint(d,ex1,ey1,r,fur,4,0)
    elif name=='defensivo':widen(d,ex0,ey0,r); widen(d,ex1,ey1,r); tb(d,ex0,ey0-14,-6,17); tb(d,ex1,ey1-14,6,17); EX.sweat(d,L['ch'][1][0]+7,L['top']+6,1); EX.sweat(d,L['ch'][0][0]-8,L['top']+16,1)
    elif name=='serio':   squint(d,ex0,ey0,r,fur,3,1); squint(d,ex1,ey1,r,fur,3,1); tb(d,ex0,ey0-10,2); tb(d,ex1,ey1-10,-2)
    elif name=='disposicao':tb(d,ex0,ey0-11,3); tb(d,ex1,ey1-11,-3)
    elif name=='malevolente':
        for x,y in ((ex0,ey0),(ex1,ey1)): d.ellipse([x-r+1,y-r+1,x+r-1,y+r-1],fill=(220,20,30)); d.ellipse([x-1,y-2,x+1,y+2],fill=(20,0,0))
        squint(d,ex0,ey0,r,fur,6,0); squint(d,ex1,ey1,r,fur,6,0); tb(d,ex0,ey0-9,6); tb(d,ex1,ey1-9,-6)
    return s
def blink(s,who,k=1):
    if who=='bb': return s
    wk='freddy' if who=='freddyn' else who; L=EX.LM[wk]; fur=L['fur']; r=L['r']
    s=s.copy(); d=ImageDraw.Draw(s)
    for x,y in L['eyes']: d.rectangle([x-r,y-r,x+r,y+r],fill=fur); d.line([x-r,y+1,x+r,y+1],fill=BK,width=2)
    return s
# ---------- vinheta pontilhada + poeira + feixes ----------
def vign(strength=.55,cy=H*.46):
    yy,xx=np.mgrid[0:H,0:W]; d=np.sqrt(((xx-W/2)/(W*.62))**2+((yy-cy)/(H*.62))**2)
    return stip(np.clip((d-.55)*strength*2.4,0,1),(4,2,10),150)
def motes(t,n=34,seed=3,col=(255,236,190),inbeam=None):
    rr=random.Random(seed); L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
    for i in range(n):
        x0,y0,vx,vy,ph=rr.uniform(0,W),rr.uniform(0,H),rr.uniform(-3,3),rr.uniform(1,5),rr.uniform(0,6)
        x=(x0+vx*t+4*math.sin(t*.8+ph))%W; y=(y0+vy*t)%H
        a=120+100*math.sin(t*2.2+ph); 
        if inbeam is not None and inbeam(x,y): a=min(255,a+70)
        d.point((int(x),int(y)),fill=(*col,int(max(40,min(255,a)))))
    return L
def beams(t,wins,dx=70,y0=70,y1=330,col=(255,226,160),a=46):
    fl=.9+.1*math.sin(t*1.7)
    yy,xx=np.mgrid[0:H,0:W]; m=np.zeros((H,W))
    for (xa,xb) in wins:
        u=np.clip((yy-y0)/(y1-y0),0,1); sh=u*dx
        inside=(xx>=xa+sh)&(xx<=xb+sh)&(yy>=y0)&(yy<=y1)
        m=np.maximum(m,inside*(1-u)**.8*.9)
    return stip(m*fl,col,a)

def gaze(s,who,gz):
    """direção do olhar: refaz as íris deslocadas (freddy/foxy); bb é tratado em expr_lib"""
    if who=='bb' or gz==(0,0): return s
    wk='freddy' if who=='freddyn' else who; L=EX.LM[wk]; s=s.copy(); d=ImageDraw.Draw(s); gx,gy=max(-2,min(2,gz[0])),max(-2,min(2,gz[1]))
    for i,(x,y) in enumerate(L['eyes']):
        if wk=='freddy':
            d.ellipse([x-5,y-5,x+5,y+5],fill=(250,250,255)); d.ellipse([x-2+gx*1,y-2+gy,x+3+gx*1,y+3+gy],fill=(70,130,230)); d.rectangle([x+gx,y+gy,x+gx+1,y+gy+1],fill=(8,8,20)); d.point([x-1+gx,y-1+gy],fill=(255,255,255))
        elif i==1:
            d.ellipse([x-5,y-5,x+5,y+5],fill=(246,246,250),outline=(20,8,8)); d.ellipse([x+gx-2,y+gy-2,x+gx+2,y+gy+2],fill=(240,200,40)); d.rectangle([x+gx,y+gy-1,x+gx,y+gy+1],fill=(14,6,4)); d.point([x+gx-1,y+gy-1],fill=(255,255,235))
    return s
