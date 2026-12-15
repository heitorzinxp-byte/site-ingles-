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
FPS=30; TEND=53.0; W,H=270,480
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
def spr_(who,name,speak,f=0,arm=0,blink=False):
    key=(who,name,speak,f,arm,blink)
    if key not in _C:
        b=EX.make(who,name,f,speak,arm); b=FX.polish(b,who,name)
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
    if t<15.1: return 'disposicao'
    if t<17.9: return 'revoltado'
    if t<23.4: return 'raiva'
    if t<28.4: return 'se_contendo'
    if t<41.2: return 'boca_fechada'
    if t<42.0: return 'tremendo'
    if t<46.8: return 'se_contendo' if int(t*2.5)%2 else 'tremendo'
    return 'revoltado'
def expr_bb(t):
    if t<5: return 'se_contendo'
    if t<8.7: return 'vergonha'
    if t<13.3: return 'medo'
    if t<15.1: return 'vergonha'
    if t<17.9: return 'alterado'
    if t<19.8: return 'disposicao'
    if t<21.4: return 'gritando'
    if t<23.4: return 'revoltado'
    if t<28.4: return 'se_contendo'
    if t<41.2: return 'boca_fechada'
    if t<42.0: return 'tremendo'
    if t<46.8: return 'tremendo' if int(t*2.5)%2 else 'se_contendo'
    return 'revoltado'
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
    fr=spr_('freddy',nm,sp,0,arm,blk('freddy',t))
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
        fx_=spr_('foxy',nx,sp_foxy(t),tw(t),0,blk('foxy',t)); bb=spr_('bb',nb,sp_bb(t),tw(t),0,blk('bb',t))
        bob=lambda ph,a: int(round(a*math.sin(t*ph)))
        sx=(1 if int(t*30)%2 else -1) if nx in SHOUT else 0; sb=(1 if int(t*30)%2 else -1) if nb in SHOUT else 0
        tb_=lambda sp_: -1 if sp_ and int(t*13)%2==0 else 0
        put(im,fx_,35+sx,352+bob(2.2,1)+tb_(sp_foxy(t)),True,KR*1.07*popf(CHX,t)); put(im,bb,230+sb,352+bob(2.7,1)+tb_(sp_bb(t)),False,KR*1.03*popf(CHB,t))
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
    im.alpha_composite(FX.vign(.6))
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
def rec(t):
    im=PIZ.copy(); d=ImageDraw.Draw(im)
    # mesa e chão
    foxx=lerp(52,52,0); 
    # estados do bolo
    cx,cy=135,330; ang=0; up=0
    ribbon=None
    tf=t-28.4
    # Foxy estica o gancho (29.7–30.9), prende a fita (30.9), puxa (30.9–31.9)
    reach=cl((t-29.6)/1.2) if t<30.9 else 1.0
    pull=cl((t-30.9)/1.0)
    if t>=30.9: cx=lerp(135,152,ease_(pull)); ang=-14*ease_(pull)
    if t>=31.9: cx,ang=152,-14
    # BB solta os balões em 33.2; subida 33.3–36.0
    rise=cl((t-33.3)/2.7); er=rise*rise*(3-2*rise)
    if t>=33.3:
        cy=lerp(330,46,er); cx=lerp(152,135,er)+6*math.sin(rise*9)*(1-rise*.5); ang=lerp(-14,0,er)+7*math.sin(rise*9)
    # balões presos ao bolo antes da soltura (ancorados ao BB)
    bbx_,bby_=205,352
    hold=(t<33.3)
    if hold:
        bx,by=lerp(176,176,0)+3*math.sin(t*2),270+3*math.sin(t*2.4)
    else:
        bx,by=cx+2,min(cy,46)-110
    # desenhar
    def draw_cake():
        c=BOLO7 if True else BOLO
        c2=c.rotate(ang,expand=True,resample=Image.NEAREST)
        im.alpha_composite(c2,(int(cx-c2.width/2),int(cy-c2.height+(0 if t<33.3 else 0))))
        return c2
    fall=t>=40.5
    c2=None if fall else draw_cake()
    if c2 is None: c2=BOLO7
    # fita
    if t>=29.6: 
        hx,hy=150-int(60*(1-reach)),300   # ponta do gancho
    # balões + cordão
    im.alpha_composite(BAL7,(int(bx-BAL7.width/2),int(by-BAL7.height+70)))
    knot=(int(bx),int(by-BAL7.height+70+BAL7.height-4))
    if hold:
        ImageDraw.Draw(im).line([knot,(205,345)],fill=(230,230,240)); ImageDraw.Draw(im).line([knot,(cx+8,cy-8)],fill=(230,230,240))
    else:
        ImageDraw.Draw(im).line([knot,(int(cx),int(cy-c2.height+6))],fill=(230,230,240))
    # personagens
    fexp='disposicao' if t<31 else 'alterado' if t<32.4 else 'medo' if t>=40.5 else 'se_contendo'
    bexp='medo' if t>=40.5 else 'se_contendo' if t<32.3 else 'medo' if t<33.3 else 'alterado' if t<34.6 else 'vergonha' if t<36 else 'se_contendo'
    fx=spr_('foxy',fexp,0,0,0,blk('foxy',t)); bbs=spr_('bb',bexp,0,0,0,blk('bb',t)); shd(im,52,404,32,6); shd(im,205,404,32,6)
    if 29.6<=t<31.0: fx=spr_('foxy',fexp,0,0)
    fxp=52+int(lerp(0,0,0)); bbp=205-int(cl((t-32.3)/.6)*0)
    put(im,fx,fxp,404+int(abs(math.sin(t*3))*1.5) if 28.4<t<29.6 else 404,False,KR*1.07)
    # gancho: ribbon line do gancho até a fita do bolo
    if 29.8<=t<31.9:
        hxx=int(lerp(fxp+20,128,reach)); hyy=int(lerp(318,326,reach))
        d=ImageDraw.Draw(im); d.line([(hxx,hyy),(int(cx-24),326)],fill=(60,120,220),width=2)
        d.ellipse([hxx-4,hyy-4,hxx+4,hyy+4],outline=(240,240,250),width=2)
    put(im,bbs,bbp,404,True,KR*1.03)
    # Freddy (normal, na pizzaria) chega andando de fundo para a frente e leva o bolo na cabeça
    if t>=37.8:
        u=cl((t-37.8)/.9); fy=lerp(352,404,ease_(u)); fk=lerp(.62,.9,ease_(u)); wb=int(abs(math.sin(t*9))*2) if u<1 else 0
        fnm='disposicao' if t<40.5 else 'medo' if t<41.05 else 'gritando' if t<41.5 else 'alterado'
        fsp=0
        ff=spr_('freddyn',fnm,fsp,0,0,blk('freddyn',t)); shd(im,135,int(fy),30*fk/.9+4,5)
        dxs=(1 if int(t*30)%2 else -1) if t>=41.05 else 0
        put(im,ff,135+dxs,fy-wb,False,fk)
        hy=fy-wb-200*fk+8     # topo da cabeça/chapéu
        if 40.5<=t<41.05:
            u2=(t-40.5)/.55; yb=lerp(46,hy+34,u2*u2); cb=BOLO7.rotate(-9*(1-u2),expand=True,resample=Image.NEAREST); im.alpha_composite(cb,(int(135-cb.width/2),int(yb-cb.height)))
        elif t>=41.05:
            sq=1.0 if t>41.35 else 1.0-.35*(1-(t-41.05)/.3); cb=sc_(BOLO,.62).resize((int(sc_(BOLO,.62).width*(1+(1-sq)*.9)),int(sc_(BOLO,.62).height*sq)),Image.NEAREST)
            im.alpha_composite(cb,(135-cb.width//2,int(hy+34-cb.height)))
            im.alpha_composite(sc_(CRM,.4),(100,int(hy+4))); im.alpha_composite(sc_(CRM,.36).transpose(Image.FLIP_LEFT_RIGHT),(140,int(hy+8)))
            if t<41.6:
                dd=ImageDraw.Draw(im)
                for i in range(7):
                    a_=i*.9; rr_=(t-41.05)*62; px=135+math.cos(a_)*rr_*1.5; py=hy+20+math.sin(a_)*rr_-8*(t-41.05); dd.rectangle([px,py,px+3,py+3],fill=(252,200,224))
    im.alpha_composite(FAIXA_G if True else FAIXA)
    # shh
    if 36.3<=t<37.6: pxtext(im,'SHHH',135,300,2,(255,255,255),out=(20,6,6))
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
def frame(t):
    in_rec=28.4<=t<37.75; in_piz=28.4<=t<41.9
    base=rec(t) if in_piz else court(t)
    if not in_piz: banner_layer(base,t); cords(base,t); base=fx_court(base,t)
    # câmera
    z,cx,cy=1.0,135,240
    if t<9.0: z=seg(t,[(0,1.0),(1.0,1.0),(4.2,1.12),(8.7,1.12)]); cx=seg(t,[(0,135),(4.2,135),(5.6,55),(7.2,55),(7.8,215),(8.7,215)]); cy=seg(t,[(0,200),(4.2,215),(5.6,265),(8.7,265)])
    elif t<13.3: z=seg(t,[(9.0,1.2),(9.4,1.45),(13.3,1.4)]); cx=135; cy=190
    elif t<18.0: z=seg(t,[(13.3,1.6),(13.6,1.9),(18.0,1.9)]); cx=55; cy=250
    elif t<23.4: z=seg(t,[(18.0,1.6),(18.3,1.9),(23.4,1.9)]); cx=215; cy=250
    elif t<28.4: z=seg(t,[(23.4,1.0),(24.2,1.7),(27.0,1.7),(27.6,1.0)]); cx=135; cy=seg(t,[(23.4,240),(24.2,60),(27.0,60),(27.6,240)])
    elif t<37.75: z=seg(t,[(28.4,1.0),(33.0,1.0),(34.0,1.15),(35.4,1.15),(36.3,1.0)]); cx=135; cy=seg(t,[(28.4,240),(34,240),(35.3,150),(36.3,240)])
    elif t<41.9: z=seg(t,[(37.75,1.0),(38.5,1.9),(40.4,2.4),(40.55,1.0),(41.3,1.35),(41.9,1.3)]); cx=135; cy=seg(t,[(37.75,240),(38.5,70),(40.4,85),(40.55,260),(41.3,262),(41.9,262)])
    elif t<46.8: z=seg(t,[(41.9,1.5),(42.2,1.7),(46.8,1.6)]); cx=135; cy=190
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
