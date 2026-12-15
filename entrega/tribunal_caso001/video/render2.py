import sys,os,math,json,random,subprocess
sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/foxy/work'); sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/juiz'); sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/caso')
from lib import *
import juiz
from juiz import scene,draw_bench,gavel,glow
import expr_lib as EX
from caso001 import faixa,gota,bolo,fita,baloes,cordao,creme,txt
from pxfont import pxtext
import fx as FX
from PIL import ImageFont
PIZ=Image.open('/tmp/claude-0/s/519464560504/scratchpad/p2/e1/cenarios/sala_festas_baloes.png').convert('RGBA')
FNT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',60)
FNS=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34)
import numpy as np
FPS=30; TEND=56.0; W,H=270,480
ENV=json.load(open('env.json'))
def speaking(name,t):
    t0,s=ENV[name]; i=int((t-t0)*FPS)
    return 1 if 0<=i<len(s) and s[i] else 0
def seg(t,k):
    if t<=k[0][0]: return k[0][1]
    for (a,va),(b,vb) in zip(k,k[1:]):
        if t<=b: u=(t-a)/(b-a); u=u*u*(3-2*u); return va+(vb-va)*u
    return k[-1][1]
def lerp(a,b,u): return a+(b-a)*u
cl=lambda v,a=0,b=1: max(a,min(b,v))
# ---------- camadas fixas do tribunal ----------
_bg=scene(bench=False); BG=_bg.copy(); d=ImageDraw.Draw(BG); d.rectangle([92,116,178,250],fill=(70,22,28),outline=(30,10,12),width=2); d.rectangle([98,122,172,244],outline=(120,40,48))
for y in range(128,240,12): d.line([100,y,170,y],fill=(90,30,36))
BENCH=Image.new('RGBA',(W,H),(0,0,0,0)); draw_bench(ImageDraw.Draw(BENCH))
STL=_bg.crop((4,288,70,380)); STR=_bg.crop((204,288,270,380))
FAIXA=faixa(); FAIXA_G=faixa(True); GOTA=gota(); BOLO=bolo(); BAL=baloes(); CRM=creme()
def sc_(im,k): return im.resize((max(1,int(im.width*k)),max(1,int(im.height*k))),Image.NEAREST)
BOLO7=sc_(BOLO,.7); BAL7=sc_(BAL,.8)
_C={}
def spr_(who,name,speak,f=0,arm=0,blink=False,gz=(0,0)):
    key=(who,name,speak,f,arm,blink,gz)
    if key not in _C:
        b=EX.make(who,name,f,speak,arm,gz); b=FX.gaze(b,who,gz); b=FX.polish(b,who,name)
        if blink: b=FX.blink(b,who)
        _C[key]=FX.light_sprite(b)
    return _C[key]
def blk(who,t):
    ph={'freddy':0.0,'foxy':1.3,'bb':2.1,'freddyn':.6}[who]; return ((t+ph)%3.4)<.12
def chg(fn):
    out=[];prev=None
    for i in range(int(TEND*30)):
        v=fn(i/30)
        if v!=prev: out.append(i/30); prev=v
    return out
JS=.9; KR=.83
def put(im,s,x,y,flip=False,k=1.0):
    if flip: s=s.transpose(Image.FLIP_LEFT_RIGHT)
    if k!=1: s=sc_(s,k)
    im.alpha_composite(s,(int(x-s.width/2),int(y-s.height)))
# ---------- expressões por tempo ----------
def expr_freddy(t):
    if t<9.0: return 'boca_fechada'
    if t<10.2: return 'gritando'
    if t<11.6: return 'raiva'
    if t<13.2: return 'alterado'
    if t<28.4: return 'se_contendo' if t<27 else 'boca_fechada'
    if t<41.2: return 'boca_fechada'
    if t<42.0: return 'se_contendo'          # atordoado
    if t<42.7: return 'gritando'
    if t<46.7: return 'raiva'
    return 'revoltado'
def expr_foxy(t):
    if t<4.5: return 'boca_fechada'
    if t<8.7: return 'disposicao'
    if t<13.3: return 'medo'
    if t<14.9: return 'disposicao'
    if t<17.6: return 'defensivo'
    if t<17.9: return 'medo'
    if t<23.4: return 'raiva'
    if t<28.4: return 'se_contendo'
    if t<41.2: return 'boca_fechada'
    if t<42.7: return 'medo'
    if t<44.4: return 'revoltado'
    if t<46.0: return 'vergonha'
    if t<46.8: return 'se_contendo'
    return 'revoltado'
def expr_bb(t):
    if t<5: return 'se_contendo'
    if t<8.7: return 'vergonha'
    if t<13.3: return 'medo'
    if t<15.1: return 'vergonha'
    if t<17.9: return 'alterado'
    if t<19.8: return 'coitado'
    if t<21.4: return 'gritando'
    if t<23.4: return 'revoltado'
    if t<28.4: return 'se_contendo'
    if t<41.2: return 'boca_fechada'
    if t<42.7: return 'medo'
    if t<44.4: return 'revoltado'
    if t<46.0: return 'coitado'
    if t<46.8: return 'se_contendo'
    return 'revoltado'
def arm_foxy(t): return 2 if 16.0<=t<17.5 or 42.7<=t<44.4 else 1 if 14.9<=t<16.0 or 41.9<=t<42.7 else 0
def arm_bb(t): return 1 if 18.1<=t<19.7 else 2 if 20.1<=t<21.1 or 41.9<=t<42.7 else 3 if 21.5<=t<23.0 or 42.8<=t<44.4 else 0
def arm_judge(t): return 1 if 41.9<=t<42.75 or 44.4<=t<46.2 else 2 if 42.75<=t<44.4 else 0
def gz_court(who,t):
    if who=='foxy':
        if 9<=t<13.2 or 13.35<=t<15.0: return (-2,-1)
        if 16.0<=t<18.0 or 18.1<=t<23.4: return (-2,0)
        if 42.7<=t<46.0: return (-2,0)
        if 46.0<=t<47.5: return (0,-1)
        return (0,0)
    if who=='bb':
        if 13.35<=t<17.9: return (-2,0)
        if 9<=t<13.2 or 18.1<=t<21.5: return (-2,-1)
        if 21.5<=t<23.4 or 42.8<=t<44.4: return (2,0) if True else (0,0)
        if 44.4<=t<46.0: return (-2,0)
        if 46.0<=t<47.5: return (0,-1)
        return (0,0)
    if who=='freddy':
        if 13.35<=t<15.9 or 42.7<=t<43.5: return (-2,0)
        if 15.9<=t<23.4 or 43.5<=t<44.4: return (2,0)
        return (0,0)
    return (0,0)
def sp_freddy(t): return speaking('F1',t) if 9<=t<13.2 else speaking('F2',t) if 41.9<=t<46.8 else 0
def sp_foxy(t): return speaking('X',t)
def sp_bb(t): return speaking('B',t)
def narr_on(t): return any(speaking(n,t) for n in ('N1','N2','N3','N4','N5'))
def tw(t,n=3,rate=22): return int(t*rate)%n
# ---------- martelo ----------
HITS=[(.65,.35),(9.30,.35),(42.0,.4)]      # (instante do golpe, duração do movimento)
def gavel_state(t):
    for hs,dur in HITS:
        a=hs-.30
        if a<=t<=hs+.35:
            if t<hs-.08: u=(t-a)/(.22); return ('up',lerp(0,1,cl(u)),t)           # sobe (antecipação)
            if t<hs: return ('up',1.0,t)
            if t<hs+.12: return ('hit',1,t)
            return ('back',cl((t-hs-.12)/.23),t)
    return None
def draw_gavel(im,t,hand=(186,214)):
    st=gavel_state(t)
    g=gavel(); 
    if st is None: 
        if 41.15<t<41.9: pass
        return False
    kind,u,_=st
    ang={'up':lerp(-8,-62,u) if kind=='up' else -62,'hit':8,'back':lerp(8,-20,u)}[kind]
    gr=g.rotate(ang,expand=True,resample=Image.NEAREST,center=(14,25)); im.alpha_composite(gr,(int(hand[0]-14-(gr.width-g.width)//2),int(hand[1]-25-(gr.height-g.height)//2)-3))
    return True
# ---------- cena do tribunal ----------
CHF=chg(expr_freddy); CHX=chg(expr_foxy); CHB=chg(expr_bb)
def popf(ch,t):
    tc=max([c for c in ch if c<=t],default=-9); d=t-tc
    return 1+.075*math.exp(-d*9)*math.cos(d*22) if d<.6 else 1.0
SHOUT=('gritando','tremendo','alterado')
def shd(im,x,y,w=34,h=6,a=120):
    yy,xx=np.mgrid[0:H,0:W]; m=np.clip(1-(((xx-x)/w)**2+((yy-y)/h)**2),0,1)
    im.alpha_composite(FX.stip(m*1.4,(8,4,14),a))
def court(t,reus=True,banner='g'):
    im=BG.copy()
    hit=gavel_state(t) is not None and any(abs(t-hs)<.3 for hs,_ in HITS)
    arm=2 if hit else 0
    nm=expr_freddy(t); sp=sp_freddy(t)
    if not hit: arm=arm_judge(t)
    fr=spr_('freddy',nm,sp,0,arm,blk('freddy',t),gz_court('freddy',t))
    ox=oy=0
    if nm in SHOUT: ox=1 if int(t*30)%2 else -1
    if hit and abs(t-[hs for hs,_ in HITS if abs(t-hs)<.3][0])<.12: oy+=1
    oy+=-1 if sp and int(t*13)%2==0 else 0
    s0=sc_(fr,JS); s=sc_(fr,JS*popf(CHF,t)); base=128+s0.height
    im.alpha_composite(s,(135-s.width//2+ox,base-s.height+oy))
    if t>=41.9: cake_on_head(im,t,ox,oy)
    im.alpha_composite(BENCH)
    draw_gavel(im,t) if hit else None
    if reus:
        nx,nb=expr_foxy(t),expr_bb(t)
        fx_=spr_('foxy',nx,sp_foxy(t),tw(t),arm_foxy(t),blk('foxy',t),gz_court('foxy',t)); bb=spr_('bb',nb,sp_bb(t),tw(t),arm_bb(t),blk('bb',t),gz_court('bb',t))
        bob=lambda ph,a: int(round(a*math.sin(t*ph)))
        sx=(1 if int(t*30)%2 else -1) if nx in SHOUT else 0; sb=(1 if int(t*30)%2 else -1) if nb in SHOUT else 0
        tb_=lambda sp_: -1 if sp_ and int(t*13)%2==0 else 0
        put(im,fx_,35+sx+int(damp(t,41.95,-3.5,7,22)),352+bob(2.2,1)+tb_(sp_foxy(t)),True,KR*1.07*popf(CHX,t)); put(im,bb,230+sb+int(damp(t,41.95,3.5,7,22)),352+bob(2.7,1)+tb_(sp_bb(t)),arm_bb(t)==3,KR*1.03*popf(CHB,t))
        im.alpha_composite(STL,(4,288)); im.alpha_composite(STR,(204,288))
    return im
def fx_court(im,t):
    im.alpha_composite(FX.beams(t,[(17,50),(70,98),(172,200),(227,255)],dx=64,y0=98,y1=310,a=44))
    m=np.zeros((H,W))
    m[345:355,70:200]=np.linspace(.95,0,10)[:,None]; m[378:388,4:70]=np.linspace(.9,0,10)[:,None]; m[378:388,204:268]=np.linspace(.9,0,10)[:,None]
    im.alpha_composite(FX.stip(m,(6,2,10),170))
    pulse=.85+.15*math.sin(t*3.1)
    for cx_ in (62,208): im.alpha_composite(FX.stip(FX.radial(cx_,36,40)*pulse*.8,(255,214,120),55))
    im.alpha_composite(FX.motes(t,40,3,inbeam=lambda x,y: 98<y<310))
    sp=ramp(t,3.9,4.3,6.55,6.85)
    if sp>0:
        yy,xx=np.mgrid[0:H,0:W]; m=np.zeros((H,W))
        for cx_ in (38,232):
            hw=7+(yy/395.0)*38; m=np.maximum(m,np.clip(1-np.abs(xx-cx_)/hw,0,1)*(yy<395)*np.clip(1.15-yy/520,0,1))
        im.alpha_composite(FX.stip((1-m)*.62*sp,(4,2,12),150)); im.alpha_composite(FX.stip(m*sp*.9,(255,236,180),70))
        for cx_ in (38,232): im.alpha_composite(FX.stip(FX.radial(cx_,14,26)*sp,(255,244,200),150))
    sf=ramp(t,23.9,24.2,27.1,27.5)
    if sf>0:
        r=FX.radial(135,165,200,.85); im.alpha_composite(FX.stip((1-np.clip(r*1.6,0,1))*.72*sf,(4,2,12),160)); im.alpha_composite(FX.stip(np.clip(r*1.2,0,1)*sf,(255,236,180),64))
        yy,xx=np.mgrid[0:H,0:W]; hw=10+(yy/330.0)*70; cone=np.clip(1-np.abs(xx-135)/hw,0,1)*(yy<330); im.alpha_composite(FX.stip(cone*sf*.9,(255,240,200),60))
    im.alpha_composite(FX.vign(.6))
    return im
def ramp(t,a,b,c,d): return float(np.clip((t-a)/(b-a),0,1)*np.clip((d-t)/(d-c),0,1))
import cakehero as CK
CKS=CK.build()
def cake_scene(t):
    u=ramp(t,6.85,7.05,8.5,8.75)
    im=Image.new('RGBA',(W,H),(14,8,26,255)); d=ImageDraw.Draw(im)
    yy,xx=np.mgrid[0:H,0:W]
    im.alpha_composite(FX.stip(FX.radial(135,250,330,.8)*.9,(120,60,130),90))
    hw=14+(yy/400.0)*120; cone=np.clip(1-np.abs(xx-135)/hw,0,1)*(yy<400); im.alpha_composite(FX.stip(cone*.9,(255,236,180),70))
    d.ellipse([20,340,250,400],fill=(46,26,50)); d.ellipse([30,346,240,392],fill=(70,40,76),outline=(30,16,36))
    bob=int(round(2*math.sin(t*2.2))); cake=sc_(CKS,2.3)
    k=.9+.1*ease_(cl((t-6.85)/.25)); cake=cake.resize((int(cake.width*k),int(cake.height*k)),Image.NEAREST)
    cxp,cyp=135,375+bob; sh=FX.stip(FX.radial(135,380,120,1.6)*.8,(4,2,10),150); im.alpha_composite(sh)
    im.alpha_composite(cake,(cxp-cake.width//2,cyp-cake.height))
    sc=2.3*k
    for i,(px_,ph) in enumerate(((37,0),(63,1.7))):
        fl=CK.flame(t,ph+i); fl=fl.resize((int(fl.width*sc),int(fl.height*sc)),Image.NEAREST)
        fxp=cxp-52*sc+(px_+1.5)*sc; fyp=cyp-cake.height+3*sc
        im.alpha_composite(FX.stip(FX.radial(fxp,fyp-12,40)*.8,(255,200,100),70)); im.alpha_composite(fl,(int(fxp-fl.width/2),int(fyp-fl.height+4)))
    rr=random.Random(5)
    for i in range(22):
        ang=rr.uniform(0,6.28); rad=rr.uniform(70,125); ph=rr.uniform(0,6.28); a=(math.sin(t*3+ph)+1)/2
        if a>.55: x=cxp+math.cos(ang)*rad*1.2; y=cyp-cake.height/2+math.sin(ang)*rad*.9; sz=2 if a<.85 else 3; d.rectangle([x,y-sz,x+1,y+sz],fill=(255,244,200)); d.rectangle([x-sz,y,x+sz+1,y+1],fill=(255,244,200))
    im.alpha_composite(FX.vign(.7))
    return im
def cake_on_head(im,t,ox,oy):
    if t<41.9: return
    c=sc_(BOLO,.7); c=c.resize((int(c.width*1.3),int(c.height*.65)),Image.NEAREST)
    im.alpha_composite(c,(135-c.width//2+ox,163-c.height+oy+8))
    im.alpha_composite(sc_(CRM,.45),(96+ox,132+oy)); im.alpha_composite(sc_(CRM,.4).transpose(Image.FLIP_LEFT_RIGHT),(142+ox,134+oy))
def banner_layer(im,t):
    # gota de glacê (pista) + faixa
    im.alpha_composite(FAIXA_G if t>=1.1 and t<4.2 or t>=24.0 and t<27.5 else FAIXA)
    if 0<=t<14:
        gx=199
        if 1.0<=t<1.5: fr=0; yy=34+int((t-1.0)*8)
        elif 1.5<=t<1.8: fr=1; yy=40
        elif 1.8<=t<2.15: fr=2; yy=int(lerp(48,228,((t-1.8)/.35)**2))
        elif 2.15<=t<3.6: fr=3; yy=228
        else: fr=None
        if fr is not None:
            g=GOTA.crop((16*fr,0,16*fr+16,24)); im.alpha_composite(g,(gx-8,yy if fr!=3 else 224))
    if 24.0<=t<27.5:       # volume sutil atrás da faixa (na pergunta ao júri)
        pass
def cords(im,t):
    if 38.5<=t<40.5:
        n=2 if t<40.5 else 3; jit=int(1.5*math.sin(t*60)) if t>39.5 else 0
        c=cordao(1); im.alpha_composite(c,(135-20+jit,40))
    if 40.5<=t<41.0:
        im.alpha_composite(cordao(2),(135-20,40))
# ---------- gravação de segurança ----------
def damp(t,t0,amp=2.0,dec=7.0,fr=20.0):
    return amp*math.exp(-dec*(t-t0))*math.sin(fr*(t-t0)) if t>=t0 else 0.0
def put2(im,s,x,y,flip=False,kx=1.0,ky=1.0):
    if flip: s=s.transpose(Image.FLIP_LEFT_RIGHT)
    s=s.resize((max(1,int(s.width*kx)),max(1,int(s.height*ky))),Image.NEAREST); im.alpha_composite(s,(int(x-s.width/2),int(y-s.height)))
def look(x,y,tx,ty):
    dx,dy=tx-x,ty-y; return (int(np.sign(dx))*(2 if abs(dx)>60 else 1 if abs(dx)>10 else 0), int(np.sign(dy))*(1 if abs(dy)>14 else 0))
import numpy as _np
# --- peças próprias: balão do Balloon Boy (extraído do sprite 'hold') e o gancho do Foxy (arco branco separado do braço)
def _bb_balloon():
    a=_np.array(spr('bb',arms='hold',mouth='smile')); box=(2,6,52,56); sub=a[box[1]:box[3],box[0]:box[2]].copy()
    r_,g_,b_,al=sub[...,0].astype(int),sub[...,1].astype(int),sub[...,2].astype(int),sub[...,3]
    col=(al>0)&(((r_>150)&(g_<110)&(b_<110))|((r_>200)&(g_>150)&(b_<120)))
    ys,xs=_np.nonzero(col); x0=xs.min(); col&=(_np.arange(sub.shape[1])[None,:]<=x0+34); ys,xs=_np.nonzero(col)
    cx_,cy_=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2; rx=(xs.max()-xs.min())/2+1.8; ry=(ys.max()-ys.min())/2+1.8
    yy,xx=_np.mgrid[0:sub.shape[0],0:sub.shape[1]]; keep=(((xx-cx_)/rx)**2+((yy-cy_)/ry)**2<=1)&(al>0)&~(b_>r_+25)
    keep&=~((xx>=40)&(yy>=28))&(xx<=41)&~((xx>=38)&(yy>=37)&(yy<=44))
    # fio do balão: coluna fina abaixo da elipse
    keep|=(al>0)&(_np.abs(xx-cx_)<=1.5)&(yy>cy_+ry-1)
    out=_np.zeros_like(sub); out[keep]=sub[keep]
    ys,xs=_np.nonzero(out[...,3]>0)
    return Image.fromarray(out,'RGBA'),(box[0]+cx_,box[1]+cy_),(box[0]+cx_,box[1]+ys.max())
BBAL,BBAL_C,BBAL_B=_bb_balloon()
HOOKBOX={1:(13,36,38,55),2:(0,60,14,76)}; HOOKPIV={1:(27,56),2:(8,77)}; HOOKBELLY={1:(25,47),2:(7,69)}
def hook_rig(spr_img,pose,ang,dx,dy):
    """apaga o arco do gancho do sprite e o desenha de novo (girado/deslocado) no mesmo ponto de pivô; devolve (sprite, ponto da barriga do gancho em coords do sprite)"""
    bx0,by0,bx1,by1=HOOKBOX[pose]; a=_np.array(spr_img).copy(); sub=a[by0:by1,bx0:bx1].copy()
    mk=(sub[...,3]>0)&((sub[...,:3].min(2)>185)|(sub[...,:3].max(2)<90)); piece=_np.zeros_like(sub); piece[mk]=sub[mk]
    a[by0:by1,bx0:bx1][mk]=(0,0,0,0)
    base=Image.fromarray(a,'RGBA'); pc=Image.fromarray(piece,'RGBA'); px,py=HOOKPIV[pose]
    cv=Image.new('RGBA',spr_img.size,(0,0,0,0)); cv.paste(pc,(bx0,by0)); cv=cv.rotate(-ang,center=(px,py),resample=Image.NEAREST,translate=(dx,dy))
    base.alpha_composite(cv)
    bxp,byp=HOOKBELLY[pose]; r=math.radians(ang); ox,oy=bxp-px,byp-py
    return base,(px+ox*math.cos(r)-oy*math.sin(r)+dx, py+ox*math.sin(r)+oy*math.cos(r)+dy)
CAKE=sc_(CKS,.62) if 'CKS' in globals() else None
def rec(t):
    global CAKE
    if CAKE is None: CAKE=sc_(CK.build(),.62)
    im=PIZ.copy(); d=ImageDraw.Draw(im); H_=CAKE.height
    FXK=KR*1.07; BK_=KR*1.03
    # ---------- Balloon Boy: caminha até o bolo, o balão dele fica EXATAMENTE em cima do bolo
    cx0=122.0
    bx_=205.0; bdy=0; bky=1.0
    if 32.0<=t<32.9: u=ease_((t-32.0)/.9); bx_=lerp(205,cx0+35,u); bdy=-int(abs(math.sin((t-32.0)*11))*2)
    elif 32.9<=t<36.8: bx_=cx0+35
    elif 36.8<=t<37.6: u=ease_((t-36.8)/.8); bx_=lerp(cx0+35,205,u); bdy=-int(abs(math.sin((t-36.8)*11))*2)
    elif t>=37.6: bx_=205.0
    if 32.9<=t<33.25: u=ease_((t-32.9)/.35); bky=1-.06*u; bdy=int(2*u)
    if 33.25<=t<33.6: bky=lerp(.94,1.05,ease_((t-33.25)/.35))
    if t>=33.6: bky=1-damp(t,33.6,.05,6,20)
    if t>=40.5: bdy+=int(damp(t,40.5,-2.4,5,26)); bx_+=int(damp(t,40.5,3,7,18))
    bscale=BK_; bball=(bx_+(BBAL_C[0]-70)*bscale, (404+bdy)-200*bscale*bky+BBAL_C[1]*bscale*bky); bbot=(bx_+(BBAL_B[0]-70)*bscale,(404+bdy)-200*bscale*bky+BBAL_B[1]*bscale*bky)
    # ---------- estado do bolo
    cx,cy,ang=135.0,330.0,0.0
    u=ease_(cl((t-30.9)/1.1))
    if t>=30.9: cx=lerp(135,cx0,u); ang=lerp(0,9,u)
    if t>=32.9: cx,ang=cx0,9+1.2*math.sin(t*24)*(1 if t<33.3 else 0)
    ktop0=cy-H_
    Lstr=14.0
    rise=cl((t-33.3)/2.7); er=rise*rise*(3-2*rise)
    bally0=bbot[1] if t<33.3 else None
    if t>=33.3:
        cy=lerp(330.0,46.0,er); cx=lerp(cx0,135.0,er)+5*math.sin(rise*8)*(1-rise*.5); ang=lerp(9,0,er)+6*math.sin(rise*8)*(1-rise)
    fall=t>=40.5
    # ---------- Foxy: antecipa, gira o gancho, prende na fita (anel), puxa; é erguido; fita escapa e o gancho balança
    fxx=52.0; fdy=0; fky=1.0
    if 29.15<=t<29.6: u_=ease_((t-29.15)/.45); fky=1-.045*u_; fdy=int(2*u_)
    if 29.6<=t<30.0: fky=lerp(.955,1.03,ease_((t-29.6)/.4)); fdy=int(lerp(2,-1,ease_((t-29.6)/.4)))
    if 30.9<=t<33.3: fxx-=3.5*ease_(cl((t-30.9)/1.0)); fky=1.0
    lift=0
    if 33.4<=t<34.35: lift=10*math.sin(math.pi*cl((t-33.4)/.95))*(1 if t<34.25 else 0)
    if t>=34.25: fdy+=int(damp(t,34.25,3.2,6,24)); fky=1-max(0,damp(t,34.25,.07,7,22))
    if t<29.15: fgz=look(fxx,300,cx,330); fha=0
    elif t<30.0: fgz=(2,0); fha=1
    elif t<33.3: fgz=(2,1); fha=2
    elif t<34.3: fgz=(1,-2); fha=2
    elif t<36.3: fgz=(2,-2); fha=0
    elif t<40.2: fgz=(0,-2); fha=0
    else: fgz=(0,-2); fha=1
    fexp='disposicao' if t<29.6 else 'raiva' if t<31.9 else 'alterado' if t<33.3 else 'medo' if t<34.3 else 'vergonha' if t<34.9 else 'se_contendo' if t<40.2 else 'medo'
    if t<29.6: hang,hdx,hdy=0,0,0
    elif t<30.0: u_=ease_((t-29.6)/.4); hang,hdx,hdy=lerp(0,-25,u_),0,lerp(0,-2,u_)               # arma o golpe (sobe e recua o gancho)
    elif t<30.4: u_=(t-30.0)/.4; e_=ease_(u_); hang,hdx,hdy=lerp(-50,12,e_)+8*math.sin(u_*3.1)*(1-u_),lerp(8,0,e_),lerp(-9,0,e_)   # chicote com overshoot
    elif t<30.9: u_=ease_((t-30.4)/.5); hang,hdx,hdy=lerp(12,26,u_),0,lerp(0,2,u_)                # mergulha no anel
    elif t<33.4: tr=1.5+1.5*cl((t-31.0)/1.5); hang,hdx,hdy=24+tr*math.sin(t*37),-1,0            # tenso: treme
    elif t<34.25: hang,hdx,hdy=24+4*math.sin(t*45),-1,-1                                          # esforço máximo
    else: hang,hdx,hdy=40*math.exp(-5*(t-34.25))*math.sin(17*(t-34.25)),0,0                       # solto: pêndulo amortecido
    # ---------- sombras e peças
    shd(im,52+int(fxx-52),404,32,6); shd(im,int(bx_),404,32,6)
    fx=spr_('foxy',fexp,0,0,fha,blk('foxy',t),fgz)
    belly=None
    if fha in (1,2): fx,belly=hook_rig(fx,fha,hang,hdx,hdy)
    fyy=404+fdy-int(lift); ky_=FXK*fky
    def f2s(p): return (fxx+((139-p[0])-70)*FXK, fyy-200*ky_+p[1]*ky_)        # sprite do Foxy está espelhado
    tipx,tipy=f2s(belly) if belly else (fxx+66*FXK,fyy-132*ky_)
    # ---------- fita do bolo: âncora no topo do bolo; anel solto, depois preso no gancho
    ang_r=math.radians(ang); ktop=(cx-12*math.cos(ang_r)+0, cy-H_+8)
    ring_free=(cx-26,cy-H_+40+2*math.sin(t*3))
    dd=ImageDraw.Draw(im)
    def ribbon(p0,p1,slack=4):
        mx,my=(p0[0]+p1[0])/2,(p0[1]+p1[1])/2+slack; dd.line([p0,(mx,my),p1],fill=(70,130,235),width=2)
    if t<34.25 and fha==2:
        if t<30.55: ring=ring_free
        elif t<30.9: u_=ease_((t-30.55)/.35); ring=(lerp(ring_free[0],tipx,u_),lerp(ring_free[1],tipy,u_))
        else: ring=(tipx,tipy)
        ribbon(ktop,ring,3 if t<30.9 else 0)
        dd.ellipse([ring[0]-3,ring[1]-3,ring[0]+3,ring[1]+3],outline=(235,240,255),width=1)
        if 30.88<=t<31.15:                                                           # faísca do encaixe
            for i in range(5): a_=i*1.3; dd.line([tipx,tipy,tipx+math.cos(a_)*9*(t-30.88)*5,tipy+math.sin(a_)*9*(t-30.88)*5],fill=(255,250,200))
    else:
        ring_dang=(ktop[0]-8-5*math.sin(t*5)*(1 if t>=34.25 else 0),ktop[1]+34)
        ribbon(ktop,ring_dang,2); dd.ellipse([ring_dang[0]-3,ring_dang[1]-3,ring_dang[0]+3,ring_dang[1]+3],outline=(235,240,255),width=1)
    # ---------- bolo + balão do BB
    bbsx=bball[0]
    if t<33.3:
        c2=CAKE.rotate(ang,expand=True,resample=Image.NEAREST); im.alpha_composite(c2,(int(cx-c2.width/2),int(cy-c2.height)))
        if 32.95<=t<33.3:                                                         # BB amarra: fio do balão até o topo do bolo + nó
            tp=(cx+4,cy-H_+4); dd.line([(bbot[0],bbot[1]),tp],fill=(240,240,250),width=1); u_=cl((t-32.95)/.3)
            for i in range(int(3+5*u_)): dd.point([tp[0]-2+i%3,tp[1]-1+(i//3)],fill=(255,255,255))
    elif not fall:
        c2=CAKE.rotate(ang,expand=True,resample=Image.NEAREST); im.alpha_composite(c2,(int(cx-c2.width/2),int(cy-c2.height)))
        by_=cy-H_-Lstr; bxb=cx+4+2*math.sin(rise*7)
        dd.line([(bxb,by_+BBAL.height/2*bscale*.9),(cx+4,cy-H_+4)],fill=(240,240,250),width=1)
        bs=sc_(BBAL,bscale*1.2); im.alpha_composite(bs,(int(bxb-bs.width/2),int(by_-bs.height/2)))
    if t<33.3:
        pass
    bba=1 if t<33.3 else 2
    bgz=look(bx_,340,52,340) if t<31.5 else (-2,0) if t<33.3 else (0,-3)
    bexp='medo' if t<29.6 else 'se_contendo' if t<32.3 else 'vergonha' if t<33.3 else 'medo' if t<34.6 else 'vergonha' if t<36 else 'se_contendo' if t<40.5 else 'gritando'
    bbs=spr_('bb',bexp,0,0,bba,blk('bb',t),bgz)
    put2(im,fx,fxx,fyy,True,FXK,FXK*fky)
    put2(im,bbs,bx_,404+bdy,False,BK_,BK_*bky)
    if 36.3<=t<37.6: pxtext(im,'SHHH',135,300,2,(255,255,255),out=(20,6,6))
    cx_=cx
    # ---------------- Freddy (normal) chega pesado, procura o bolo, reage depois dos outros, leva o bolo na cabeça
    FY=404
    if t>=37.8:
        u=cl((t-37.8)/.9); fy=lerp(352,404,ease_(u)); fk=lerp(.62,.9,ease_(u)); wb=int(abs(math.sin(t*9))*2) if u<1 else 0
        sqf=1.0; ddx=0
        if t>=38.7: sqf=1-max(0,-damp(t,38.7,.05,7,22))*-1 if False else 1+damp(t,38.7,-.05,7,22)
        if 38.9<=t<40.4: fgz2=(2,0) if int((t-38.9)*1.6)%2==0 else (-2,0)
        elif 40.4<=t<40.75: fgz2=(0,0)
        else: fgz2=(0,-2)
        fnm='disposicao' if t<40.4 else 'se_contendo' if t<40.75 else 'medo' if t<41.5 else 'alterado'
        arm_f=1 if 40.75<=t<41.7 else 0
        ff=spr_('freddyn',fnm,0,0,arm_f,blk('freddyn',t),fgz2); shd(im,135,int(fy),30*fk/.9+4,5)
        if t>=41.05: ddx=int(damp(t,41.05,3,5,30)); sqf=1+damp(t,41.05,-.12,6,24)
        put2(im,ff,135+ddx,fy-wb,False,fk,fk*sqf)
        hy=fy-wb-200*fk*sqf+8
        if 40.5<=t<41.05:
            u2=(t-40.5)/.55; yb=lerp(46,hy+34,u2*u2); cb=CAKE.rotate(-9*(1-u2),expand=True,resample=Image.NEAREST); im.alpha_composite(cb,(int(135-cb.width/2),int(yb-cb.height)))
        elif t>=41.05:
            sq=1.0 if t>41.35 else 1.0-.35*(1-(t-41.05)/.3); cb=CAKE.resize((int(CAKE.width*(1+(1-sq)*.9)),int(CAKE.height*sq)),Image.NEAREST)
            im.alpha_composite(cb,(135+ddx-cb.width//2,int(hy+34-cb.height)))
            im.alpha_composite(sc_(CRM,.4),(100+ddx,int(hy+4))); im.alpha_composite(sc_(CRM,.36).transpose(Image.FLIP_LEFT_RIGHT),(140+ddx,int(hy+8)))
            if t<41.6:
                for i in range(7):
                    a_=i*.9; rr_=(t-41.05)*62; px=135+math.cos(a_)*rr_*1.5; py=hy+20+math.sin(a_)*rr_-8*(t-41.05); dd.rectangle([px,py,px+3,py+3],fill=(252,200,224))
    im.alpha_composite(FAIXA_G)
    cords(im,t)
    fx_piz(im,t)
    if t>=37.75: return im
    a=np.array(im.convert('RGB')).astype(np.float32); g=a.mean(2,keepdims=True); a=a*.45+g*.55*np.array([.9,1.05,.95])
    a[::3]*=.82; rr=np.random.RandomState(int(t*30)); a+=rr.randn(*a.shape[:2],1)*7
    im2=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('RGBA')
    d=ImageDraw.Draw(im2)
    if int(t*2)%2==0: d.ellipse([12,64,20,72],fill=(230,30,30))
    pxtext(im2,'REC',36,68,1,(255,255,255),out=(0,0,0)); pxtext(im2,'CAM 02  16:20',212,68,1,(255,255,255),out=(0,0,0))
    return im2
def fx_piz(im,t):
    # luz de festa: lâmpada quente + varredura de cor (pontilhada) + confete + vinheta
    im.alpha_composite(FX.stip(FX.radial(135,10,230,1.2)*(.8+.1*math.sin(t*2.3)),(255,200,120),52))
    for k,(col,ph) in enumerate((((255,60,70),0),((70,220,110),2.1),((80,120,255),4.2))):
        x=135+105*math.sin(t*.7+ph); y=170+40*math.cos(t*.9+ph)
        im.alpha_composite(FX.stip(FX.radial(x,y,95,1.1)*.75,col,38))
    rr=random.Random(11); L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
    for i in range(26):
        x0,v,ph=rr.uniform(0,W),rr.uniform(6,16),rr.uniform(0,6); col=rr.choice(((255,90,110),(120,230,150),(110,160,255),(255,220,110)))
        y=(rr.uniform(0,H)+v*t)%H; x=(x0+6*math.sin(t*1.3+ph))%W; d.rectangle([int(x),int(y),int(x)+1,int(y)+1],fill=(*col,200))
    im.alpha_composite(L); im.alpha_composite(FX.motes(t,22,5,col=(255,240,200)))
    im.alpha_composite(FX.vign(.55))
def ease_(u): return u*u*(3-2*u)
# ---------- composição final com câmera e textos ----------
def cam(img,z,cx,cy):
    big=img.resize((W*4,H*4),Image.NEAREST)
    if z<=1.001: return big
    cw,ch=1080/z,1920/z; x0=cl(cx*4-cw/2,0,1080-cw); y0=cl(cy*4-ch/2,0,1920-ch)
    return big.crop((int(x0),int(y0),int(x0+cw),int(y0+ch))).resize((1080,1920),Image.NEAREST)
def vig_(im):
    return im

# ---------- legendas ----------
CLP=[('N1','narr',0.00,8.72,0.00),('F1','freddy2',0.00,4.15,9.00),('X','freddy',0.00,4.40,13.35),('B','bb',0.00,5.15,18.10),('N2','narr',8.90,13.66,23.50),('N3','narr',13.66,22.80,28.40),('N4','narr',22.80,26.20,37.75),('F2','freddy2',5.30,10.03,41.90),('N5','narr',26.20,31.79,47.00)]
TAG={'F1':('FREDDY',(214,160,50)),'F2':('FREDDY',(214,160,50)),'X':('FOXY',(240,120,40)),'B':('BALLOON BOY',(80,140,255))}
def _fixw(w,prev):
    m={'sereja':'cereja','Balonboy':'Balloon Boy','Balonboy?':'Balloon Boy?','Balonboy,':'Balloon Boy,','Juri,':'Júri,','Juri':'Júri'}
    if w in('Freddy','Freddy,') and prev=='Hoje,': return 'Foxy'
    return m.get(w,w)
def build_caps():
    Wd=json.load(open('/tmp/claude-0/s/519464560504/scratchpad/caso/aud/words.json')); out=[]
    for nm,key,ini,fim,st in CLP:
        ws=[(w,a,b) for w,a,b in Wd[key]['words'] if a>=ini-.05 and a<fim-.02]; prev=''; items=[]
        for w,a,b in ws: items.append((_fixw(w,prev),st+a-ini,st+min(b,fim)-ini)); prev=w
        ch=[];cur=[]
        for it in items:
            cur.append(it)
            if len(cur)>=4 or it[0][-1] in '.?!,' and len(cur)>=2 or sum(len(x[0])+1 for x in cur)>22: ch.append(cur);cur=[]
        if cur: ch.append(cur)
        for c in ch: out.append(dict(tag=TAG.get(nm),words=c,t0=c[0][1]-.04,t1=c[-1][2]+.22))
    return out
CAPS=build_caps()
def draw_caps(out,t):
    c=next((c for c in CAPS if c['t0']<=t<c['t1']),None)
    if not c: return
    L=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(L)
    tw_=sum(FNT.getlength(w+' ') for w,_,_ in c['words'])-FNT.getlength(' '); x=540-tw_/2; y=1700
    k=cl((t-c['t0'])/.08); y+= int(14*(1-k))
    for w,a,b in c['words']:
        act=a-.02<=t<b+.06; col=(255,214,64) if act else (255,255,255)
        d.text((x,y),w,font=FNT,fill=col,stroke_width=8,stroke_fill=(14,8,20),anchor='ls'); x+=FNT.getlength(w+' ')
    if c['tag']:
        lab,tc=c['tag']; wl=FNS.getlength(lab)+44; d.rounded_rectangle([540-wl/2,y-132,540+wl/2,y-84],14,fill=(*tc,255),outline=(14,8,20),width=5); d.text((540,y-108),lab,font=FNS,fill=(255,255,255),stroke_width=3,stroke_fill=(14,8,20),anchor='mm')
    L.putalpha(L.getchannel('A').point(lambda v:int(v*k))); out.alpha_composite(L)

def thumb_icon():
    p=Image.new('RGBA',(64,64),(0,0,0,0)); d=ImageDraw.Draw(p); O=(40,16,30)
    d.rectangle([4,28,16,58],fill=(70,130,255),outline=O); d.rectangle([6,30,8,56],fill=(130,180,255))
    d.polygon([(18,28),(28,26),(34,8),(41,6),(45,12),(42,26),(60,26),(63,32),(60,38),(62,42),(58,48),(59,53),(54,58),(18,58)],fill=(255,214,64),outline=O)
    d.polygon([(20,30),(28,28),(34,10),(40,9)],fill=(255,240,150)); 
    for y in (34,40,46,52): d.line([20,y,56,y],fill=(214,160,40))
    return p
THUMB=thumb_icon()
def outro(out,t):
    a=ramp(t,53.0,53.25,60,61); ov=Image.new('RGBA',(1080,1920),(12,6,22,int(255*a))); out.alpha_composite(ov)
    L=Image.new('RGBA',(1080,1920),(0,0,0,0)); u=t-53.0
    pulse=1+.07*math.sin(u*9); sc=int(6*pulse*(.6+.4*ease_(cl(u/.35))))
    th=THUMB.resize((64*sc,64*sc),Image.NEAREST); yb=int(math.sin(u*6)*18)
    glow=FX.stip(FX.radial(135,120,120)*(.7+.3*math.sin(u*8)),(255,214,64),70).resize((1080,1920),Image.NEAREST); L.alpha_composite(glow)
    L.alpha_composite(th,(540-th.width//2+int(14*math.sin(u*4)),740-th.height//2+yb))
    pxtext(L,'LIKE PARA A',540,1080,11,(255,255,255),out=(20,6,6),shadow=(110,10,20))
    pxtext(L,'PARTE 2 DO',540,1240,11,(255,214,64),out=(20,6,6),shadow=(110,10,20))
    pxtext(L,'JULGAMENTO',540,1400,11,(255,214,64),out=(20,6,6),shadow=(110,10,20))
    rr=random.Random(9)
    for i in range(34):
        x0,v,ph=rr.uniform(0,1080),rr.uniform(120,320),rr.uniform(0,6); col=rr.choice(((255,90,110),(120,230,150),(110,160,255),(255,220,110)))
        y=(rr.uniform(0,1920)+v*u)%1920; x=x0+30*math.sin(u*2+ph); ImageDraw.Draw(L).rectangle([x,y,x+10,y+10],fill=(*col,230))
    L.putalpha(L.getchannel('A').point(lambda v:int(v*cl(u/.25)))) if u<.25 else None
    out.alpha_composite(L)
def frame(t):
    in_rec=28.4<=t<37.75; in_piz=28.4<=t<41.9
    base=rec(t) if in_piz else court(t)
    if 6.85<=t<8.75: base=cake_scene(t)
    elif not in_piz: banner_layer(base,t); cords(base,t); base=fx_court(base,t)
    # câmera
    z,cx,cy=1.0,135,240
    if t<9.0: z=seg(t,[(0,1.0),(1.0,1.0),(3.5,1.12),(6.8,1.12),(6.85,1.0),(8.75,1.0),(9.0,1.2)]); cx=seg(t,[(0,135),(3.4,135),(4.1,55),(4.9,55),(5.35,215),(6.8,215),(6.85,135),(9.0,135)]); cy=seg(t,[(0,200),(3.5,215),(4.1,265),(6.8,265),(6.85,240),(9.0,190)])
    elif t<13.3: z=seg(t,[(9.0,1.2),(9.4,1.45),(13.3,1.4)]); cx=135; cy=190
    elif t<18.0: z=seg(t,[(13.3,1.6),(13.6,1.9),(18.0,1.9)]); cx=seg(t,[(13.3,55),(15.6,55),(16.35,215),(18.0,215)]); cy=250
    elif t<23.4: z=seg(t,[(18.0,1.6),(18.3,1.9),(23.4,1.9)]); cx=215; cy=250
    elif t<28.4: z=seg(t,[(23.4,1.0),(24.1,1.75),(27.0,1.75),(27.6,1.0)]); cx=135; cy=seg(t,[(23.4,240),(24.1,150),(27.0,150),(27.6,240)])
    elif t<37.75: z=seg(t,[(28.4,1.0),(33.0,1.0),(34.0,1.15),(35.4,1.15),(36.3,1.0)]); cx=135; cy=seg(t,[(28.4,240),(34,240),(35.3,150),(36.3,240)])
    elif t<41.9: z=seg(t,[(37.75,1.0),(38.5,1.9),(40.4,2.4),(40.55,1.0),(41.3,1.35),(41.9,1.3)]); cx=135; cy=seg(t,[(37.75,240),(38.5,70),(40.4,85),(40.55,260),(41.3,262),(41.9,262)])
    elif t<46.8: z=seg(t,[(41.9,1.5),(42.2,1.7),(42.7,1.7),(43.1,1.12),(46.3,1.12),(46.8,1.0)]); cx=135; cy=seg(t,[(41.9,190),(42.7,190),(43.1,235),(46.8,240)])
    elif t<49.6: z=1.0; cx=135; cy=240
    out=cam(base,z,cx,cy)
    d=ImageDraw.Draw(out)
    # textos
    def T(s,k,col,y,t0,t1,**kw):
        if t0<=t<t1:
            a=cl((t-t0)/.15)*cl((t1-t)/.15)
            L=Image.new('RGBA',(1080,1920),(0,0,0,0)); pxtext(L,s,540,y,k,col,out=(20,6,6),shadow=(110,10,20)); 
            if a<1: L.putalpha(L.getchannel('A').point(lambda v:int(v*a)))
            out.alpha_composite(L)
    T('CASO 001',14,(255,255,255),330,0.4,3.6); T('O BOLO SUMIU',9,(255,214,64),470,0.7,3.6)
    T('ALGUM SUSPEITO?',9,(255,255,255),1440,23.6,27.2)
    T('GRAVACAO',8,(255,70,70),1700,28.5,37.6) if False else None
    if in_rec: T('GRAVACAO',7,(255,70,70),1540,28.6,37.6)
    T('CULPADOS!',17,(255,64,64),1480,42.0,43.7)
    # final: Foxy x BB
    if t>=49.4:
        ov=Image.new('RGBA',(1080,1920),(10,6,14,int(215*cl((t-49.4)/.3)))); out.alpha_composite(ov)
        L=Image.new('RGBA',(1080,1920),(0,0,0,0))
        pxtext(L,'QUEM COMECOU',540,330,12,(255,255,255),out=(20,6,6),shadow=(110,10,20)); pxtext(L,'ESSA CONFUSAO?',540,470,12,(255,214,64),out=(20,6,6),shadow=(110,10,20))
        a1=cl((t-49.9)/.2); a2=cl((t-50.3)/.2)
        for i,(who,nm,col,x) in enumerate((('foxy','FOXY',(255,140,40),300),('bb','BALLOON',(90,160,255),780))):
            a=(a1,a2)[i]
            if a<=0: continue
            p=Image.new('RGBA',(420,660),(0,0,0,0)); dd=ImageDraw.Draw(p); dd.rounded_rectangle([0,0,419,659],20,fill=(30,22,40,255),outline=col,width=8)
            sprx=spr_(who,'revoltado' if who=='foxy' else 'alterado',0,0).crop((20,0,120,100)).resize((360,360),Image.NEAREST); p.alpha_composite(sprx,(30,60))
            pxtext(p,nm,210,480,8 if who=='foxy' else 6,col,out=(20,6,6)); 
            if who=='bb': pxtext(p,'BOY',210,560,6,col,out=(20,6,6))
            sc=1.0+.12*(1-a); p=p.resize((int(420*sc),int(660*sc)),Image.NEAREST); p.putalpha(p.getchannel('A').point(lambda v:int(v*a)))
            L.alpha_composite(p,(x-p.width//2,1000-p.height//2))
        if t>=50.9: pxtext(L,'VOTE NOS COMENTARIOS',540,1560,6,(255,214,64),out=(20,6,6))
        out.alpha_composite(L)
    # transição de glitch para a gravação / de volta
    if 27.65<=t<28.5 or 37.5<=t<37.95:
        rr=random.Random(int(t*60)); a=np.array(out.convert('RGB'))
        for _ in range(10):
            y0=rr.randint(0,1860); hh=rr.randint(8,70); sh=rr.randint(-60,60); a[y0:y0+hh]=np.roll(a[y0:y0+hh],sh,axis=1)
        out=Image.fromarray(a).convert('RGBA')
    if t>=53.0: outro(out,t)
    draw_caps(out,t)
    if 41.9<=t<42.05: out.alpha_composite(Image.new('RGBA',(1080,1920),(255,255,255,int(210*(1-(t-41.9)/.15)))))
    # marca d'água + pequena vinheta
    pxtext(out,'heitorzinxp',540,1850,3,(255,255,255),out=(0,0,0),alpha=170)
    return out.convert('RGB')
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='frames':
        for t in map(float,sys.argv[2:]): frame(t).resize((270,480)).save(f'fr_{t}.png')
    else:
        N=int(TEND*FPS)
        p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),'-i','-','-c:v','libx264','-crf','20','-preset','medium','-pix_fmt','yuv420p','v2.mp4'],stdin=subprocess.PIPE)
        for i in range(N):
            p.stdin.write(frame(i/FPS).tobytes())
            if i%150==0: print(i,N,flush=True)
        p.stdin.close(); p.wait(); print('done')
