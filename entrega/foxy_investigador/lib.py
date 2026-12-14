import sys,os,math,random,json,subprocess
R='/tmp/claude-0/s/519464560504/scratchpad/foxy/repo/animacao_modelo'; WK='/tmp/claude-0/s/519464560504/scratchpad/foxy/work'
for p in ('fvf','gfg','sbj','tvw'): sys.path.insert(0,R+'/'+p)
sys.path.insert(0,WK)
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
import numpy as np
import chars_local as CL, chars5 as C5
NE=Image.NEAREST; W,H=270,480; FPS=24
CEN=R+'/fvf/cen/'
def cl(x,a=0,b=1): return max(a,min(b,x))
def ease(x): x=cl(x); return x*x*(3-2*x)
def lerp(a,b,t): return a+(b-a)*t
def seg(t,pts):  # interpolação por keyframes [(t,v),...]
    ts=[p[0] for p in pts]; vs=[p[1] for p in pts]; return float(np.interp(t,ts,vs))
_C={}
_KIND={}
CAM=0.76
NORM={'foxy':1.07,'tchica':.97,'wchica':.965,'tfreddy':.97,'tbonnie':.955,'mangle':.97,'bb':1.03,'freddy':1.0}
def spr(kind,**kw):
    stain=kw.pop('stain',False); key=(kind,stain,tuple(sorted(kw.items())))
    if key not in _C:
        f={'foxy':CL.foxy,'freddy':CL.freddy,'wchica':C5.w_chica,'tchica':lambda **k:C5.toy('chica',**k),'tbonnie':lambda **k:C5.toy('bonnie',**k),'tfreddy':lambda **k:C5.toy('freddy',**k),'mangle':C5.mangle,'bb':C5.bb}[kind]
        im=f(**kw).copy()
        if stain:
            arr=np.array(im); sub=arr[44:62,56:88]
            cream=(sub[...,0]>205)&(sub[...,1]>195)&(sub[...,2]>150)&(sub[...,3]>0)
            ys,xs=np.nonzero(cream)
            if len(ys):
                y0=ys.min(); row=np.nonzero(cream[y0:y0+3].any(0))[0]
                xs_=sorted(set(row)); groups=[]; 
                for xx in xs_:
                    if groups and xx-groups[-1][-1]<=1: groups[-1].append(xx)
                    else: groups.append([xx])
                tgt=min(groups,key=lambda g:abs(np.mean(g)+56-67)); px=im.load()
                for xx in tgt:
                    for yy in range(y0,y0+3):
                        if cream[yy,xx]: px[xx+56,yy+44]=(255,120,170,255)
                px[tgt[0]+56,y0+44]=(255,205,228,255); px[tgt[-1]+56,y0+46]=(214,70,120,255)
                for xx in tgt[:2]: px[xx+56,y0+47]=(255,120,170,255)    # pinga um pouco no escuro
        _C[key]=im; _KIND[id(im)]=kind
    return _C[key]
def put(im,s,x,fy,k=1.5,rot=0,flip=False,sx=1,sy=1,alpha=255,dark=None,sh=True):
    k=k*NORM.get(_KIND.get(id(s)),1.0)*CAM
    if sh and alpha>200: shadow(im,x,fy,int(56*k),105)
    key=(id(s),k,flip)
    if key not in _C:
        t=s.resize((int(s.width*k),int(s.height*k)),NE); _C[key]=t.transpose(Image.FLIP_LEFT_RIGHT) if flip else t; _C[('keep',id(s))]=s
    t=_C[key]; px_,py_=(70*k if not flip else (140-70)*k),188*k
    if sx!=1 or sy!=1: t=t.resize((max(1,int(t.width*sx)),max(1,int(t.height*sy))),NE); px_*=sx; py_*=sy
    if dark: t=_tint(t,dark)
    if alpha<255: t=t.copy(); t.putalpha(t.getchannel('A').point(lambda v:v*alpha//255))
    if rot:
        P=Image.new('RGBA',(t.width*2+4,t.height*2+4),(0,0,0,0)); c=(P.width//2,P.height//2); P.alpha_composite(t,(int(c[0]-px_),int(c[1]-py_))); P=P.rotate(rot,resample=NE,center=c); im.alpha_composite(P,(int(x-c[0]),int(fy-c[1])))
    else: im.alpha_composite(t,(int(x-px_),int(fy-py_)))
def _tint(t,c):
    a=np.array(t).astype(float); a[...,:3]*=np.array(c); return Image.fromarray(a.clip(0,255).astype('uint8'))
def tint(im,c):
    a=np.array(im).astype(float); a[...,:3]*=np.array(c); return Image.fromarray(a.clip(0,255).astype('uint8'))
def img(p):
    if p not in _C: _C[p]=Image.open(CEN+p).convert('RGBA')
    return _C[p]
def vig(im,s=.5):
    if 'vg' not in _C:
        y,x=np.mgrid[0:H,0:W]; d=np.sqrt(((x-W/2)/(W/2))**2+((y-H/2)/(H/2))**2); _C['vg']=np.clip(1-(d-.45)*.55,.35,1)[...,None]
    a=np.array(im).astype(float); a[...,:3]*=1-(1-_C['vg'])*(s/.5); return Image.fromarray(a.clip(0,255).astype('uint8'))
def zoom(im,z,cx,cy):
    if z<=1: return im
    w,h=int(W/z),int(H/z); x0=int(cl(cx-w/2,0,W-w)); y0=int(cl(cy-h/2,0,H-h)); return im.crop((x0,y0,x0+w,y0+h)).resize((W,H),NE)
def flash(im,a):
    if a<=0.01: return im
    return Image.blend(im,Image.new('RGBA',im.size,(210,225,255,255)),cl(a)*.55)
def lightning(t,times):
    a=0
    for t0 in times:
        d=t-t0
        if 0<=d<.45: a=max(a,(1 if d<.06 else 0)*1.0+(.7 if .1<d<.16 else 0)+max(0,.35-d)*.5)
    return cl(a)
def rain(im,t,box,dens=40,seed=1,col=(150,175,215,170)):
    d=ImageDraw.Draw(im); x0,y0,x1,y1=box; rr=random.Random(seed)
    for i in range(dens):
        x=x0+rr.random()*(x1-x0); sp=rr.uniform(90,150); y=y0+((rr.random()*(y1-y0)+t*sp)%(y1-y0))
        if y+5<y1: d.line([(x,y),(x-1,y+5)],fill=col)
def walk(t,sp=2.4): ph=(t*sp)%1; return [-1,0,1,0][int(ph*4)],abs(math.sin(ph*math.pi*2))*1.6
FT=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',120)
POST=[]
def title(txt,y,size,col=(255,255,255),st=10,a=1.):
    POST.append(('t',txt,y,size,col,st,a))
def shadow(im,x,fy,w=60,a=90):
    L=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(L).ellipse([x-w/2,fy-5,x+w/2,fy+5],fill=(0,0,0,a)); im.alpha_composite(L)

# ================= v3: braços DO PRÓPRIO SPRITE, rotacionados/encurtados em torno do ombro =================
SHO={'tchica':((50,77),(92,77)),'wchica':((49,79),(93,79)),'tbonnie':((44,86),(97,86)),'tfreddy':((43,88),(97,88)),'freddy':((43,86),(97,86)),'foxy':((47,88),(95,88)),'bb':((46,106),(94,106))}
POSES={'tchica':('arm',(0,2,5)),'wchica':('arm',(0,2,5)),'tbonnie':('arm',(0,2,5)),'tfreddy':('arm',(0,2,5)),'freddy':('arm',(0,1,2)),'foxy':('hook',(0,1,2)),'bb':('arms',('none','hold','up','point'))}
_ARM={}
def _pose(kind,p,**kw):
    key,vals=POSES[kind]; kw={a:b for a,b in kw.items() if a!=key}; return spr(kind,**{key:p},**kw)
def armless_raw(kind,**kw):
    k_=(kind,tuple(sorted(kw.items())))
    if k_ not in _ARM:
        key,vals=POSES[kind]; kw2=dict(kw); kw2.setdefault('balloon',False) if kind=='bb' else None; ims=[np.array(_pose(kind,p,**kw2)) for p in vals]
        base=ims[0].copy(); same=np.ones(base.shape[:2],bool)
        for im in ims[1:]: same&=(np.abs(im.astype(int)-base.astype(int)).sum(2)<12)
        body=base.copy(); body[~same]=0; bi=Image.fromarray(body); _KIND[id(bi)]=kind
        layers={}
        for p,im in zip(vals,ims):
            dif=(np.abs(im.astype(int)-body.astype(int)).sum(2)>=12)&(im[...,3]>0); L=im.copy(); L[~dif]=0
            for side in (0,1):
                M=L.copy(); M[:,(70 if side==0 else 0):(140 if side==0 else 70)]=0   # esquerdo x<70, direito x>=70
                if M[...,3].any():
                    sh=SHO[kind][side]; yy,xx=np.nonzero(M[...,3]); d=np.hypot(xx-sh[0],yy-sh[1]); j=d.argmax(); layers[(p,side)]=(Image.fromarray(M),(float(xx[j]),float(yy[j])),float(d[j]))
        _ARM[k_]=(bi,layers)
    return _ARM[k_]
def shoulder(kind,x,fy,k,flip,i):
    sx,sy=SHO[kind][i]; k=k*NORM.get(kind,1.0)*CAM
    return (x+((70-sx) if flip else (sx-70))*k, fy+(sy-188)*k)
def draw_arm(im,kind,x,fy,k,flip,side,target,pose=None,lo=.55,hi=1.1,**kw):
    """Desenha o braço (lado do sprite 0=esq,1=dir) do próprio sprite, girado/encurtado para a mão alcançar 'target' (coordenadas do canvas)."""
    bi,layers=armless(kind,**kw); k=k*NORM.get(kind,1.0)
    cand=[(p,sd) for (p,sd) in layers if sd==side]
    # pose-base: a que exige menor rotação
    S0=SHO[kind][side]
    Sc=shoulder(kind,x,fy,k,flip,side); want=math.atan2(target[1]-Sc[1],target[0]-Sc[0]); best=None
    for c in cand:
        L,tip,ln=layers[c]; tx=140-tip[0] if flip else tip[0]; sx_=140-S0[0] if flip else S0[0]
        a0=math.atan2(tip[1]-S0[1],(tx-sx_)); da=abs((want-a0+math.pi)%(2*math.pi)-math.pi)
        if best is None or da<best[0]: best=(da,c,a0)
    _,c,a0=best; L,tip,ln=layers[c]
    if flip: L=L.transpose(Image.FLIP_LEFT_RIGHT); sx_=140-S0[0]
    else: sx_=S0[0]
    Ls=L.resize((int(L.width*k),int(L.height*k)),NE); S=(sx_*k,S0[1]*k); length=ln*k
    dist=math.hypot(target[0]-Sc[0],target[1]-Sc[1]); sc=cl(dist/length,lo,hi); da=want-a0
    # mapeamento inverso: saída -> entrada  (rotação -a0, escala em x do eixo do braço, rotação +want)
    ca,sa=math.cos(want),math.sin(want); c0,s0=math.cos(a0),math.sin(a0)
    # M = R(want)·D(sc)·R(-a0) ; inverso = R(a0)·D(1/sc)·R(-want)
    Mi=np.array([[c0,-s0],[s0,c0]])@np.diag([1/sc,1])@np.array([[ca,sa],[-sa,ca]])
    W_,H_=im.size; a,b,d_,e=Mi[0,0],Mi[0,1],Mi[1,0],Mi[1,1]
    # saída em coords do canvas: p_out = Sc + M (p_in - S)   => p_in = S + Mi (p_out - Sc)
    cx_=S[0]-(a*Sc[0]+b*Sc[1]); cy_=S[1]-(d_*Sc[0]+e*Sc[1])
    out=Ls.transform((W_,H_),Image.AFFINE,(a,b,cx_,d_,e,cy_),resample=NE)
    # ancora no pivô do pé: Ls está no espaço do sprite*k com origem no canto; precisa deslocar para a posição de (x,fy)
    tipa=(Sc[0]+math.cos(want)*length*sc,Sc[1]+math.sin(want)*length*sc)
    return out,tipa

def ch(im,kind,x,fy,k=1.4,flip=False,tg=None,lo=.55,hi=1.1,rest=True,gy=None,between=None,**kw):
    """personagem sem braços + braços do sprite apontando para tg={0:(x,y),1:(x,y)}; devolve pontas das mãos"""
    if kind in ('tchica','tfreddy','tbonnie','freddy'): kw.setdefault('mic',False)
    bi,_=armless(kind,**kw)
    if gy is not None: shadow(im,x,gy,int(56*k*NORM.get(kind,1)),105)
    put(im,bi,x,fy,k,flip=flip,sh=gy is None); tg=tg or {}; tips={}
    if between: between(im)
    for side in (0,1):
        t=tg.get(side)
        if t is None and rest:
            S=shoulder(kind,x,fy,k,flip,side); t=(S[0]+(-6 if side==0 else 6)*(-1 if flip else 1)*k/1.4,S[1]+64*k/1.4)
        if t is None: continue
        tips[side]=(draw_arm3 if kind in ('tchica','tbonnie','bb') else draw_arm2)(im,kind,x,fy,k,flip,side,t,**kw)
    return tips
def step_of(x,stride=11): return [-1,0,1,0][int(abs(x)//stride)%4]

# ---------- braço com COTOVELO: o braço do sprite é partido ao meio (braço/antebraço) e cada metade gira ----------
_A2={}
OVL=4; BALL=False
def _split(kind,side,**kw):
    key=(kind,side,tuple(sorted(kw.items())))
    if key in _A2: return _A2[key]
    bi,layers=armless(kind,**kw); c=[(p,sd) for (p,sd) in layers if sd==side]
    p=[q for q in c if q[0] in (0,'none')][0] if any(q[0] in (0,'none') for q in c) else c[0]   # braço pendurado = eixo reto
    L,tip,ln=layers[p]; S0=SHO[kind][side]; a0=math.atan2(tip[1]-S0[1],tip[0]-S0[0]); ux,uy=math.cos(a0),math.sin(a0)
    arr=np.array(L); yy,xx=np.nonzero(arr[...,3]); pr=(xx-S0[0])*ux+(yy-S0[1])*uy
    up=arr.copy(); lo_=arr.copy();  ov=OVL; m=np.zeros(arr.shape[:2],bool); m[yy[pr<ln/2+ov],xx[pr<ln/2+ov]]=True; m2=np.zeros(arr.shape[:2],bool); m2[yy[pr>=ln/2-ov],xx[pr>=ln/2-ov]]=True; up[~m]=0; lo_[~m2]=0
    E0=(S0[0]+ux*ln/2,S0[1]+uy*ln/2); j=np.argmin(np.abs(pr-ln/2)); ecol=tuple(int(v) for v in arr[yy[j],xx[j]][:3])
    _A2[key]=(Image.fromarray(up),Image.fromarray(lo_),S0,E0,a0,ln,ecol); return _A2[key]
def _rot(layer,k,P0,Pc,dphi,flip,size):
    Ls=layer.transpose(Image.FLIP_LEFT_RIGHT) if flip else layer
    Ls=Ls.resize((int(Ls.width*k),int(Ls.height*k)),NE); c,sn=math.cos(-dphi),math.sin(-dphi)
    a,b,d_,e=c,-sn,sn,c; cx_=P0[0]-(a*Pc[0]+b*Pc[1]); cy_=P0[1]-(d_*Pc[0]+e*Pc[1])
    return Ls.transform(size,Image.AFFINE,(a,b,cx_,d_,e,cy_),resample=NE)
def draw_arm2(im,kind,x,fy,k,flip,side,target,S_over=None,**kw):
    kw={a_:b_ for a_,b_ in kw.items() if a_ not in ('arm','arms')}
    up,lo_,S0,E0,a0,ln,ecol=_split(kind,side,**kw); ke=k*NORM.get(kind,1.0)*CAM
    # espelha coordenadas do sprite se flip
    if flip: S0f=(140-S0[0],S0[1]); E0f=(140-E0[0],E0[1]); a0f=math.pi-a0
    else: S0f,E0f,a0f=S0,E0,a0
    S=S_over or shoulder(kind,x,fy,k,flip,side); L1=ln/2*ke; L2=ln/2*ke
    d=math.hypot(target[0]-S[0],target[1]-S[1]); T=target
    cands=[ik(S,T,L1,L2,1),ik(S,T,L1,L2,-1)]
    E,H=max(cands,key=lambda eh:abs(eh[0][0]-x)+.6*eh[0][1])
    W_,H_=im.size
    # pivôs no espaço do layer*k ; origem do canvas do ombro = S
    P_s=(S0f[0]*ke,S0f[1]*ke); P_e=(E0f[0]*ke,E0f[1]*ke)
    low=_rot(lo_,ke,P_e,E,math.atan2(H[1]-E[1],H[0]-E[0])-a0f,flip,(W_,H_))
    upl=_rot(up,ke,P_s,S,math.atan2(E[1]-S[1],E[0]-S[0])-a0f,flip,(W_,H_))
    im.alpha_composite(low); im.alpha_composite(upl)
    if BALL:
        d_=ImageDraw.Draw(im); r=3.2*ke/1.0+1.5; dk=tuple(int(c_*.5) for c_ in ecol)
        d_.ellipse([E[0]-r-1,E[1]-r-1,E[0]+r+1,E[1]+r+1],fill=dk); d_.ellipse([E[0]-r,E[1]-r,E[0]+r,E[1]+r],fill=ecol)
    return H
def ik(S,T,L1,L2,bend=1):
    dx,dy=T[0]-S[0],T[1]-S[1]; d=max(1e-3,math.hypot(dx,dy)); d=min(d,L1+L2-.5); a=math.atan2(dy,dx)
    c=(L1*L1+d*d-L2*L2)/(2*L1*d); ang=math.acos(max(-1,min(1,c)))*bend
    E=(S[0]+L1*math.cos(a+ang),S[1]+L1*math.sin(a+ang)); H=(S[0]+d*math.cos(a),S[1]+d*math.sin(a)); return E,H

# ================= gancho do Foxy: UMA arte só (extraída do sprite do próprio Foxy) =================
HKS=1.4*1.07*CAM          # mesma escala do Foxy
def hook_asset():
    if 'hka' not in _C:
        A=np.array(CL.foxy(hook=1,hook_visible=True)); B=np.array(CL.foxy(hook=1,hook_visible=False)); d=(np.abs(A.astype(int)-B.astype(int)).sum(2)>20)
        ys,xs=np.nonzero(d); x0,y0,x1,y1=xs.min(),ys.min(),xs.max()+1,ys.max()+1
        H=A.copy(); H[~d]=0; H=Image.fromarray(H).crop((x0,y0,x1,y1)); w,h=H.size; ext=18
        G=Image.new('RGBA',(w,h+ext),(0,0,0,0)); G.alpha_composite(H,(0,0)); d_=ImageDraw.Draw(G)
        # punho de metal cinza (igual à peça cinza do braço do Foxy), preso à cauda do gancho
        gx0,gx1=w-10,w-1; gy0,gy1=9,h+ext-1
        d_.rectangle([gx0,gy0,gx1,gy1],fill=(14,10,12,255)); d_.rectangle([gx0+1,gy0+1,gx1-1,gy1-1],fill=(166,170,182,255))
        d_.rectangle([gx0+1,gy0+1,gx0+2,gy1-1],fill=(206,210,222,255)); d_.rectangle([gx1-2,gy0+1,gx1-1,gy1-1],fill=(130,134,148,255))
        d_.rectangle([gx0+3,gy1-5,gx0+4,gy1-4],fill=(120,124,138,255))
        _C['hka']=G; _C['hkp']=(4,16); _C['hkoff']=(gx0+gx1)/2.0-4
    return _C['hka'],_C['hkp']
def hook_prop(im,P,ang=0.,scale=None):
    """desenha o gancho com a PONTA em P, girado 'ang' graus (anti-horário visual)."""
    G,pp=hook_asset(); sc=scale or HKS; Gs=G.resize((int(G.width*sc),int(G.height*sc)),NE); q=(pp[0]*sc,pp[1]*sc)
    S=Image.new('RGBA',(Gs.width*2+8,Gs.height*2+8),(0,0,0,0)); c=(S.width//2,S.height//2); S.alpha_composite(Gs,(int(c[0]-q[0]),int(c[1]-q[1])))
    if ang: S=S.rotate(ang,resample=NE,center=c)
    im.alpha_composite(S,(int(P[0]-c[0]),int(P[1]-c[1])))
def hook_rod(P,ang,s,scale=None):
    """ponto do cabo a 's' px (de canvas) abaixo da ponta, no eixo do cabo"""
    hook_asset(); sc=scale or HKS; a=math.radians(ang); dx,dy=_C['hkoff']*sc,s
    return (P[0]+dx*math.cos(a)+dy*math.sin(a),P[1]-dx*math.sin(a)+dy*math.cos(a))
# posições da cabeça da Withered Chica (bico/dente) em função de crouch/lean
_WP={}
def wc_pts(crouch=0,lean=0):
    k=(int(crouch),int(lean))
    if k not in _WP:
        im=np.array(C5.w_chica(crouch=int(crouch),lean=int(lean))); r,g,b=im[...,0].astype(int),im[...,1].astype(int),im[...,2].astype(int)
        m=(r>200)&(g>90)&(g<160)&(b<70); m[110:]=False; ys,xs=np.nonzero(m)
        bx,by=(xs.mean(),ys.mean()) if len(xs) else (70,50); 
        if 'w0' not in _WP:
            im0=np.array(C5.w_chica()); r0,g0,b0=im0[...,0].astype(int),im0[...,1].astype(int),im0[...,2].astype(int); m0=(r0>200)&(g0>90)&(g0<160)&(b0<70); m0[110:]=False; y0,x0=np.nonzero(m0); _WP['w0']=(x0.mean(),y0.mean())
        _WP[k]=(bx,by,(71+bx-_WP['w0'][0]),(50+by-_WP['w0'][1]))
    return _WP[k]

# ================= v7: correções de sprite =================
_AL={}

_TRIM={'tchica':(48,92),'tbonnie':(43,98),'wchica':(47,95),'bb':(48,92)}
def _trim_arms(a,kind):
    """remove do corpo os restos do braço antigo (ombro/'asa') fora do tronco e tapa buracos na faixa dos ombros"""
    a=a.copy(); l,r=_TRIM[kind]; sy=SHO[kind][0][1]; y0,y1=max(0,sy-10),min(a.shape[0],sy+46)
    a[y0:y1,:l]=0; a[y0:y1,r+1:]=0
    for y in range(y0,y1):
        row=a[y,l:r+1]; op=np.nonzero(row[:,3]>0)[0]
        if len(op)<4: continue
        for x in range(l,r+1):
            if a[y,x,3]==0 and op[0]<=x-l<=op[-1]:
                j=op[np.abs(op-(x-l)).argmin()]; a[y,x]=row[j]
    return a
def armless(kind,**kw):
    k_=(kind,tuple(sorted(kw.items())))
    if k_ in _AL: return _AL[k_]
    bi,layers=armless_raw(kind,**kw)
    if kind=='tchica':       # braço direito pendurado = espelho do esquerdo (o original segurava o cupcake)
        L0,tip0,ln0=layers[(0,0)]; a=np.array(L0); m=np.zeros_like(a)
        m[:,3:140]=a[:,2::-1][:,:137] if False else a[:,::-1][:,2:139][:, :137]
        m2=np.zeros_like(a); xs=np.arange(140); src=142-xs; ok=(src>=0)&(src<140); m2[:,xs[ok]]=a[:,src[ok]]
        layers[(0,1)]=(Image.fromarray(m2),(142-tip0[0],tip0[1]),ln0)
    if kind in ('tchica','wchica','tbonnie'):   # corpo = voto da maioria entre as 6 poses: ombros completos, sem buracos
        kw3={a_:b_ for a_,b_ in kw.items() if a_ not in ('arm','arms')}
        ims=np.stack([np.array(spr(kind,arm=p,**kw3)) for p in (0,1,2,3,4,5)]).astype(int); H_,W_=ims.shape[1:3]
        out=np.zeros((H_,W_,4),np.uint8); best=np.zeros((H_,W_),int)
        for i in range(6):
            agree=(np.abs(ims-ims[i][None]).sum(3)<12).sum(0); better=agree>best; out[better]=ims[i][better]; best[better]=agree[better]
        out=_trim_arms(out,kind)
        bi=Image.fromarray(out); _KIND[id(bi)]=kind
    if kind=='bb':
        bi=Image.fromarray(_trim_arms(np.array(bi),kind)); _KIND[id(bi)]=kind
    _AL[k_]=(bi,layers); return _AL[k_]
def tipH(kind,x,fy,k,flip,side,target,S=None,fmin=.5):
    ke=k*NORM.get(kind,1.0)*CAM; bi,layers=armless(kind); pk=[q for q in layers if q[0] in (0,'none') and q[1]==side][0]; ln=layers[pk][2]
    S=S or shoulder(kind,x,fy,k,flip,side); L=ln*ke; dx,dy=target[0]-S[0],target[1]-S[1]; d=max(1e-3,math.hypot(dx,dy)); f=max(fmin,min(1.0,d/L))
    return (S[0]+dx/d*f*L,S[1]+dy/d*f*L)

def rotpt(P,piv,deg):
    a=math.radians(deg); dx,dy=P[0]-piv[0],P[1]-piv[1]
    return (piv[0]+dx*math.cos(a)+dy*math.sin(a),piv[1]-dx*math.sin(a)+dy*math.cos(a))
def ch2(im,kind,x,fy,k=1.4,flip=False,tg=None,rot=0,between=None,hi=1.0,**kw):
    """como ch(), mas o corpo inteiro pode se inclinar ('rot', graus, anti-horário) em torno dos pés; ombros acompanham"""
    kw.setdefault('mic',False) if kind in ('tchica','tfreddy','tbonnie','freddy') else None
    bi,_=armless(kind,**kw); put(im,bi,x,fy,k,rot=rot,flip=flip)
    if between: between(im)
    tips={}; tg=tg or {}
    for side in (0,1):
        S=rotpt(shoulder(kind,x,fy,k,flip,side),(x,fy),rot); t=tg.get(side)
        if t is None:
            t=(S[0]+(-6 if side==0 else 6)*(-1 if flip else 1)*k/1.4,S[1]+64*k/1.4)
        tips[side]=(draw_arm3 if kind in ('wchica','tchica','tbonnie','bb') else draw_arm2)(im,kind,x,fy,k,flip,side,t,S_over=S,**kw)
    return tips
def wc_head(x,fy,rot=0,crouch=0,lean=0,k=1.4):
    """bico e dente da Withered Chica no canvas, com o corpo inclinado 'rot'"""
    bx,by,tx,ty=wc_pts(crouch,lean); ke=k*NORM['wchica']*CAM
    f=lambda px,py:rotpt((x+(px-70)*ke,fy+(py-188)*ke),(x,fy),rot)
    return f(bx,by),f(tx,ty)
def hook_hold(P,ang,sa,sb,scale=None):
    """pontos do cabo (sa e sb px abaixo da ponta) para o gancho com ponta em P"""
    return hook_rod(P,ang,sa,scale),hook_rod(P,ang,sb,scale)
def hook_from_hand(H,ang,s,scale=None):
    """ponta do gancho tal que o ponto s do cabo caia em H"""
    hook_asset(); sc=scale or HKS; a=math.radians(ang); dx,dy=_C['hkoff']*sc,s
    return (H[0]-(dx*math.cos(a)+dy*math.sin(a)),H[1]-(-dx*math.sin(a)+dy*math.cos(a)))

# ================= braço RÍGIDO (uma peça só do sprite): gira até a mão e encurta (foreshortening) =================
def draw_arm3(im,kind,x,fy,k,flip,side,target,S_over=None,fmin=.5,**kw):
    kw={a_:b_ for a_,b_ in kw.items() if a_ not in ('arm','arms')}
    bi,layers=armless(kind,**kw); pk=[q for q in layers if q[0] in (0,'none') and q[1]==side][0]; L,tip,ln=layers[pk]
    ke=k*NORM.get(kind,1.0)*CAM; S0=SHO[kind][side]; a0=math.atan2(tip[1]-S0[1],tip[0]-S0[0])
    Ls=L.transpose(Image.FLIP_LEFT_RIGHT) if flip else L
    Ls=Ls.resize((int(Ls.width*ke),int(Ls.height*ke)),NE)
    S0f=(140-S0[0],S0[1]) if flip else S0; a0f=math.pi-a0 if flip else a0
    S=S_over or shoulder(kind,x,fy,k,flip,side); dx,dy=target[0]-S[0],target[1]-S[1]; d=max(1e-3,math.hypot(dx,dy)); Lt=ln*ke
    f=max(fmin,min(1.0,d/Lt)); dr=(dx/d,dy/d); pr=(-dr[1],dr[0]); ax=(math.cos(a0f),math.sin(a0f)); pa=(-ax[1],ax[0])
    A=np.array([[ax[0]/f*dr[0]+pa[0]*pr[0],ax[0]/f*dr[1]+pa[0]*pr[1]],[ax[1]/f*dr[0]+pa[1]*pr[0],ax[1]/f*dr[1]+pa[1]*pr[1]]])
    sx0,sy0=S0f[0]*ke,S0f[1]*ke
    c=sx0-(A[0,0]*S[0]+A[0,1]*S[1]); f_=sy0-(A[1,0]*S[0]+A[1,1]*S[1])
    out=Ls.transform(im.size,Image.AFFINE,(A[0,0],A[0,1],c,A[1,0],A[1,1],f_),resample=Image.NEAREST)
    im.alpha_composite(out)
    return (S[0]+dr[0]*f*Lt,S[1]+dr[1]*f*Lt)

def wc_mouth(x,fy,rot=0,jaw=2,crouch=0,lean=0,k=1.4):
    ke=k*NORM['wchica']*CAM; return rotpt((x+(71-70)*ke,fy+(56-188)*ke),(x,fy),rot)
_OV={}
def wc_overlay(x,fy,rot,k=1.4,**kw):
    """bico de cima + dentes + bico de baixo por cima do gancho: ele fica preso ENTRE os bicos"""
    bi,_=armless('wchica',**kw); key=id(bi)
    if key not in _OV:
        a=np.array(bi); H_,W_=a.shape[:2]; o=np.zeros_like(a); yy,xx=np.mgrid[0:H_,0:W_]
        reg=(yy>=44)&(yy<=70)&(xx>=52)&(xx<=90)&(a[...,3]>0)
        orange=(a[...,0]>170)&(a[...,1]>70)&(a[...,1]<175)&(a[...,2]<95)
        cream=(a[...,0]>200)&(a[...,1]>190)&(a[...,2]>140)
        gray=(abs(a[...,0].astype(int)-a[...,2].astype(int))<30)&(a[...,0]>90)&(a[...,0]<190)
        m=reg&(orange|cream|gray)
        o[m]=a[m]; ov=Image.fromarray(o); _KIND[id(ov)]='wchica'; _OV[key]=ov
    put(im_,_OV[key],x,fy,k,rot=rot,sh=False) if False else None
    return _OV[key]
