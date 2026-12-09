"""Mini biblioteca de pixel art: máscaras por peça, rampas com desvio de matiz, contorno de 1 px."""
import colorsys, numpy as np
from PIL import Image, ImageDraw

def hx(s):
    s=s.lstrip('#'); return tuple(int(s[i:i+2],16) for i in (0,2,4))

def ramp(base):
    """5 tons: deep, shade, base, light, spec. Sombra esfria (azul/roxo), luz esquenta."""
    r,g,b=[c/255 for c in base]; h,s,v=colorsys.rgb_to_hsv(r,g,b)
    def mk(dh,ds,vm):
        hh=(h+dh)%1.0; ss=min(1,max(0,s*ds)); vv=min(1,max(0,v*vm))
        return tuple(int(round(c*255)) for c in colorsys.hsv_to_rgb(hh,ss,vv))
    # desloca matiz em direção ao azul(0.66) nas sombras e amarelo(0.12) nas luzes
    def toward(t,amt):
        d=((t-h+0.5)%1.0)-0.5; return d*amt
    return dict(
        out=mk(toward(0.72,0.30),1.0,0.22),
        deep=mk(toward(0.72,0.22),1.10,0.46),
        shade=mk(toward(0.70,0.12),1.05,0.72),
        base=base,
        light=mk(toward(0.12,0.10),0.85,1.12 if v<0.85 else 1.0),
        spec=mk(toward(0.12,0.2),0.35,1.25 if v<0.7 else 1.0))

class Canvas:
    def __init__(s,w,h,bg=(0,0,0,0)):
        s.w,s.h=w,h; s.a=np.zeros((h,w,4),np.uint8); s.a[:]=bg
    # ---- máscaras
    def M(s): return Image.new('L',(s.w,s.h),0)
    def ell(s,cx,cy,rx,ry):
        m=s.M(); ImageDraw.Draw(m).ellipse([cx-rx,cy-ry,cx+rx,cy+ry],fill=255); return np.array(m)>0
    def poly(s,pts):
        m=s.M(); ImageDraw.Draw(m).polygon([tuple(p) for p in pts],fill=255); return np.array(m)>0
    def rect(s,x0,y0,x1,y1):
        m=s.M(); ImageDraw.Draw(m).rectangle([x0,y0,x1,y1],fill=255); return np.array(m)>0
    def cap(s,p0,p1,r0,r1):
        """cápsula entre duas juntas (para membros)"""
        (x0,y0),(x1,y1)=p0,p1; dx,dy=x1-x0,y1-y0; L=max((dx*dx+dy*dy)**.5,1e-6)
        nx,ny=-dy/L,dx/L
        q=[(x0+nx*r0,y0+ny*r0),(x1+nx*r1,y1+ny*r1),(x1-nx*r1,y1-ny*r1),(x0-nx*r0,y0-ny*r0)]
        return s.poly(q)|s.ell(x0,y0,r0,r0)|s.ell(x1,y1,r1,r1)
    def line(s,pts,w=1):
        m=s.M(); ImageDraw.Draw(m).line([tuple(p) for p in pts],fill=255,width=w); return np.array(m)>0
    # ---- pintura
    def put(s,mask,col,a=255):
        s.a[mask]=(*col,a)
    @staticmethod
    def shift(m,dx,dy):
        o=np.zeros_like(m)
        H,W=m.shape
        ys=slice(max(0,dy),min(H,H+dy)); yd=slice(max(0,-dy),min(H,H-dy))
        xs=slice(max(0,dx),min(W,W+dx)); xd=slice(max(0,-dx),min(W,W-dx))
        o[ys,xs]=m[yd,xd]; return o
    @staticmethod
    def dil(m):
        o=m.copy()
        for dx,dy in((1,0),(-1,0),(0,1),(0,-1)): o|=Canvas.shift(m,dx,dy)
        return o
    def part(s,mask,base,outline=True,k=3,clip=None,flat=False,rp=None):
        """Peça com contorno 1 px + volume: faixas de sombra/luz proporcionais ao tamanho, com dither de transição.
        k='auto' calcula a largura da faixa a partir do menor lado da peça."""
        rp=rp or ramp(base)
        if clip is not None: mask=mask&clip
        if not mask.any(): return mask
        if outline:
            o=s.dil(mask)&~mask
            s.put(o,rp['out'])
        s.put(mask,rp['base'])
        if flat: return mask
        ys,xs=np.nonzero(mask); bw=xs.max()-xs.min()+1; bh=ys.max()-ys.min()+1
        if k=='auto': k=int(min(max(bw,bh)*0.5,min(bw,bh))*0.20); k=max(2,min(k,10))
        yy,xx=np.mgrid[0:s.h,0:s.w]; chk=((xx+yy)%2==0)
        sh=mask&~s.shift(mask,-k,-k)                       # sombra inferior-direita
        k2=max(1,int(k*0.45)); deep=mask&~s.shift(mask,-k2,-k2)
        k3=int(k*1.7); trans=mask&~s.shift(mask,-k3,-k3)&~sh  # faixa de transição pontilhada
        s.put(trans&chk,rp['shade'])
        s.put(sh,rp['shade']); s.put(deep,rp['deep'])
        hl=mask&~s.shift(mask,k,k)&~sh                      # luz superior-esquerda
        s.put(hl,rp['light'])
        k4=max(1,int(k*0.45)); sp=mask&~s.shift(mask,k4*2,k4*2)&hl&~s.shift(~mask,0,0)&s.shift(hl,1,1)
        s.put(mask&~s.shift(mask,k4,k4)&hl&chk,rp['spec'])
        return mask
    def px(s,x,y,col,a=255):
        if 0<=x<s.w and 0<=y<s.h: s.a[y,x]=(*col,a)
    def pxs(s,pts,col):
        for x,y in pts: s.px(x,y,col)
    def img(s): return Image.fromarray(s.a,'RGBA')

def mirror_x(pts,cx): return [(2*cx-x,y) for x,y in pts]
