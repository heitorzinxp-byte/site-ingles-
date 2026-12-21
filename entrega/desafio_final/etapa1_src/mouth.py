"""Boca V10 — desenhada DENTRO do rosto, medida pixel a pixel em cada sprite.
Freddy/Bonnie/Golden: cavidade dentro do focinho (dentes de cima ficam). Chica/Foxy: a mandíbula real desce.
Visemas: a e i o u m (+ nível 0-4 pela voz)."""
from PIL import Image,ImageDraw
DARK=(30,9,14,255); TONG=(190,72,88,255); WHITE=(244,240,226,255); LINE=(70,40,24,255)
# ---- cavidade no focinho: (x_esq,x_dir,y_topo,y_max, cor_do_focinho, cor_contorno)
CAV={'freddy':(56,82,60,72,(216,166,118,255),(88,52,28,255)),
     'bonnie':(57,83,51,62,(156,146,204,255),(60,44,104,255)),
     'gold':(56,82,60,72,(198,166,48,255),(60,46,6,255))}
H_A=[0,3,5,8,10]; H_E=[0,2,3,4,4]; H_I=[0,1,2,3,3]; H_O=[0,3,5,7,8]; H_U=[0,2,4,5,6]
def _cav(sp,who,sh,lv):
    xa,xb,yt,ym,fill,ol=CAV[who]; cx=(xa+xb)//2; maxh=ym-yt
    d=ImageDraw.Draw(sp)
    if sh=='m':                                  # lábios fechados: apaga os dentes e marca a boca
        d.rectangle([xa-1,yt-1,xb,yt+3],fill=fill); d.line([cx-9,yt+1,cx+9,yt+1],fill=ol,width=1)
        d.point((cx-10,yt),fill=ol); d.point((cx+10,yt),fill=ol); return
    hw,H={'a':(11,H_A),'e':(13,H_E),'i':(12,H_I),'o':(5,H_O),'u':(4,H_U)}[sh]
    h=min(maxh,H[min(4,lv)])
    if h<=0: return
    d.rectangle([xa-1,yt-1,xb,yt+maxh],fill=fill)               # apaga os dentes originais
    box=[cx-hw,yt,cx+hw,yt+h]
    if sh in 'ou':
        d.ellipse([box[0]-1,box[1]-1,box[2]+1,box[3]+1],fill=ol); d.ellipse(box,fill=DARK)
    else:
        d.rounded_rectangle([box[0]-1,box[1]-1,box[2]+1,box[3]+1],3,fill=ol); d.rounded_rectangle(box,2,fill=DARK)
        if h>=2:                                                # dentes de cima, com os vãos de sempre
            d.rectangle([box[0]+1,box[1],box[2]-1,box[1]+min(2,h-1)],fill=WHITE)
            for gx in range(box[0]+5,box[2]-2,5): d.line([gx,box[1],gx,box[1]+min(2,h-1)],fill=(150,140,120,255))
    if h>=6 and sh in 'aoe': d.ellipse([cx-hw+3,yt+h-3,cx+hw-3,yt+h+1],fill=TONG)
# ---- mandíbula real: (x_esq,x_dir,y_inicio_da_tira,y_fim_da_tira,dmax)
JAW={'chica':(59,82,59,65,5),'foxy':(57,83,67,74,6)}
BEAK_D=(150,70,16,255); BEAK_L=(236,150,50,255)
def _jaw(sp,who,sh,lv):
    xa,xb,ys,ye,dm=JAW[who]; cx=(xa+xb)//2
    d=ImageDraw.Draw(sp)
    if sh=='m':
        d.line([xa+3,ys,xb-3,ys],fill=DARK,width=1); return
    k={'a':1.0,'e':.55,'i':.4,'o':.8,'u':.6}[sh]; d_=max(0,min(dm,int(round([0,2,3.5,5,6][min(4,lv)]*k))))
    if d_<=0: return
    if who=='chica':                                   # bico: abre no lugar (sem peca solta) - interior escuro, dentes finos em cima, lingua embaixo
        yt=58; h=min(5,d_); x0=xa+3; x1=xb-3
        d.rectangle([x0,yt,x1,yt+h],fill=DARK)
        d.line([x0+1,yt-1,x1-1,yt-1],fill=BEAK_D)                       # labio de cima
        d.line([x0+1,yt+h+1,x1-1,yt+h+1],fill=BEAK_D)                   # labio de baixo
        d.line([x0,yt+h+2,x1,yt+h+2],fill=BEAK_L) if h>=3 else None
        d.point((x0-1,yt),fill=BEAK_D); d.point((x1+1,yt),fill=BEAK_D); d.point((x0-1,yt+h),fill=BEAK_D); d.point((x1+1,yt+h),fill=BEAK_D)
        for gx in range(x0+2,x1-1,4): d.rectangle([gx,yt,gx+1,yt],fill=WHITE)    # dentinhos de cima
        if h>=3: d.ellipse([cx-5,yt+h-2,cx+5,yt+h],fill=TONG)
        return
    strip=sp.crop((xa,ys,xb+1,ye+1)); d.rectangle([xa+2,ys,xb-2,ys+d_-1],fill=DARK)
    sp.alpha_composite(strip,(xa,ys+d_))
    d.line([xa+2,ys+d_+(ye-ys)+1,xb-2,ys+d_+(ye-ys)+1],fill=(60,12,10,255))                                  # contorno do queixo fecha embaixo
    if d_>=3: d.ellipse([cx-6,ys+d_-2,cx+5,ys+d_+1],fill=TONG)

def _gold3(sp,sh,lv):
    """B1: Golden com UM ponto fixo (centro 69, topo 60) e so 3 formatos de mesma largura: fechada (linha), meio aberta (dentes) e aberta (O)"""
    xa,xb,yt,ym,fill,ol=CAV['gold']; cx=69; d=ImageDraw.Draw(sp)
    A=_np.array(sp); fr=(fill[0],fill[1],fill[2],255)
    for yy in range(yt-1,ym+2):
        for xx in range(xa-1,xb+1):
            if A[yy,xx,3]>0 and A[yy,xx,0]>215 and A[yy,xx,1]>205 and A[yy,xx,2]>170: A[yy,xx]=fr
    sp.paste(Image.fromarray(A),(0,0))
    shape=0 if (sh=='m' or lv<=0) else (1 if lv<=2 else 2)
    if shape==0:
        d.line([cx-9,yt+1,cx+9,yt+1],fill=ol,width=1); d.point((cx-10,yt),fill=ol); d.point((cx+10,yt),fill=ol); return sp
    h=3 if shape==1 else 8; box=[cx-9,yt,cx+9,yt+h]
    d.rounded_rectangle([box[0]-1,box[1]-1,box[2]+1,box[3]+1],3,fill=ol); d.rounded_rectangle(box,2,fill=DARK)
    d.rectangle([box[0]+1,box[1],box[2]-1,box[1]+1],fill=WHITE)
    for gx in range(box[0]+4,box[2]-1,4): d.line([gx,box[1],gx,box[1]+1],fill=(150,140,120,255))
    if shape==2: d.ellipse([cx-6,yt+h-3,cx+6,yt+h+1],fill=TONG)
    return sp
import numpy as _np
def _teeth(sp,who):
    xa,xb,yt,ym,_,_=CAV[who]; a=_np.array(sp.convert('RGBA')).astype(int)
    y0,y1,x0,x1=yt-4,yt+14,xa-16,xb+16
    reg=a[y0:y1,x0:x1]; m=(reg[...,3]>0)&(reg[...,0]>225)&(reg[...,1]>215)&(reg[...,2]>185)
    rows=[y for y in range(m.shape[0]) if m[y].sum()>=8]
    if not rows: return None
    g=[rows[-1]]
    for y in reversed(rows[:-1]):
        if g[-1]-y==1: g.append(y)
        else: break
    ya,yb=min(g),max(g); xs=_np.where(m[ya:yb+1].any(0))[0]
    return xs.min()+x0, ya+y0
_CANON={}
def _canon(who):
    if who not in _CANON:
        import r1 as _r1
        sp=_r1.gold() if who=='gold' else _r1.spr(who)
        _CANON[who]=_teeth(sp,who)
    return _CANON[who]
def open_mouth(sp,who,lv):
    if who=='chica' and (isinstance(lv,tuple) or (lv or 0)>0) and not getattr(sp,'_nochica',False):
        try: return _chica(sp,lv)
        except Exception: pass
    # a boca acompanha a cabeca: mede onde estao os dentes FECHADOS deste sprite (tilt/lean/crouch deslocam ate 8 px) e desloca o desenho
    if who in CAV and (isinstance(lv,tuple) or (lv or 0)>0):
        try:
            t=_teeth(sp,who); c=_canon(who)
        except Exception: t=c=None
        if t and c and (t[0]-c[0] or t[1]-c[1]):
            dx,dy=t[0]-c[0],t[1]-c[1]
            tmp=Image.new('RGBA',sp.size,(0,0,0,0)); tmp.alpha_composite(sp,(-dx,-dy))
            r=_open0(tmp,who,lv); out=Image.new('RGBA',sp.size,(0,0,0,0)); out.alpha_composite(r,(dx,dy)); return out
    return _open0(sp,who,lv)
def _beak(sp):
    a=_np.array(sp.convert('RGBA')).astype(int)
    m=(a[...,3]>0)&(a[...,0]>190)&(a[...,1]>90)&(a[...,1]<190)&(a[...,2]<110)
    m[:44]=False; m[78:]=False; m[:,:46]=False; m[:,96:]=False
    rows=[y for y in range(m.shape[0]) if m[y].sum()>=14]
    if not rows: return None,m
    yb=max(rows); xs=_np.where(m[yb-3:yb+1].any(0))[0]
    return ((xs.min()+xs.max())//2, yb), m
_BC=[None]
def _chica(sp,lv):
    t,m=_beak(sp)
    if _BC[0] is None:
        import r1 as _r1; _BC[0]=_beak(_r1.spr('chica'))[0]
    c=_BC[0]
    dx,dy=(t[0]-c[0],t[1]-c[1]) if (t and c) else (0,0)
    tmp=Image.new('RGBA',sp.size,(0,0,0,0)); tmp.alpha_composite(sp,(-dx,-dy))
    r=_open0(tmp,'chica',lv)
    # recorta: so muda pixels que estao dentro do bico (nada atravessa)
    _a=_np.array(tmp).astype(int); mb=(_a[...,3]>0)&(_a[...,0]>110)&(_a[...,1]>50)&(_a[...,1]<200)&(_a[...,2]<100)&(_a[...,0]>_a[...,1]+35)
    mb[:44]=False; mb[80:]=False; mb[:,:46]=False; mb[:,96:]=False; k=_np.zeros_like(mb)
    for yy in range(-1,2):
        for xx in range(-1,2): k|=_np.roll(_np.roll(mb,yy,0),xx,1)
    # interior do bico: preenche buracos entre linhas do bico
    ra=_np.array(r); ta=_np.array(tmp); ch=(_np.abs(ra.astype(int)-ta.astype(int)).max(2)>0)
    ra[ch&~k]=ta[ch&~k]
    r=Image.fromarray(ra)
    out=Image.new('RGBA',sp.size,(0,0,0,0)); out.alpha_composite(r,(dx,dy)); return out
def _open0(sp,who,lv):
    sh='a'
    if isinstance(lv,tuple): sh,lv=lv
    if who=='gold': return _gold3(sp.copy(),sh,lv or 0)
    if who in CAV: need=(sh=='m') or lv>0
    elif who in JAW: need=(sh=='m') or lv>0
    else: return sp
    if not need: return sp
    sp=sp.copy()
    if who in CAV: _cav(sp,who,sh,lv)
    else: _jaw(sp,who,sh,lv)
    return sp
