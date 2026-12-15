#!/usr/bin/env python3
"""Tribunal Caso 001 — PARTE 2 (O Veredito). Renderer: reaproveita o tribunal da parte 1 (render2) e a cena inédita CAM 04 (blocks)."""
import os,sys,math,json,random,subprocess
CASO='/tmp/claude-0/s/519464560504/scratchpad/caso'; P2V='/tmp/claude-0/s/519464560504/scratchpad/p2v'
os.chdir(CASO); sys.path.insert(0,CASO); sys.path.insert(0,CASO+'/p2')
import numpy as np
from PIL import Image,ImageDraw
import render2 as R
from render2 import spr_,sc_,cl,seg,lerp,FX,pxtext,FNT,FNS
import blocks as BLK
import decor as DEC
import icons3 as IC
sys.path.insert(0,P2V); import art4 as A4
# --- v6: cenários reconstruídos (tribunal e cozinha) ---
R.BG=A4.build_court(); R.STL=R.BG.crop((4,288,70,380)); R.STR=R.BG.crop((204,288,270,380)); BLK.KIT=A4.build_kitchen()
FPS=30; W,H=270,480
TL=json.load(open(P2V+'/tl3.json')); TEND=TL['TEND']; WORDS=TL['words']
ENV=json.load(open(P2V+'/env3.json')); VIS=json.load(open(P2V+'/vis3.json'))
LW={i:(t0,t0+d) for i,w,t0,d in TL['TL']}; WHO={i:w for i,w,t0,d in TL['TL']}
def spoke(i,t):
    t0,s=ENV[i]; k=int((t-t0)*FPS); return 1 if 0<=k<len(s) and s[k] else 0
def cur(t,pref):
    for i,(a,b) in LW.items():
        if i[0]==pref and a-.02<=t<b+.10: return i
def vz(pref,t):
    """nível de abertura da boca (0-3) no instante t para o personagem (sincronia labial por áudio)"""
    i=cur(t,pref)
    if not i: return 0
    t0,L=VIS[i]; k=int(round((t-t0)*FPS))
    return L[k] if 0<=k<len(L) else 0
def spk(pref,t):
    i=cur(t,pref); return spoke(i,t) if i else 0
def during(t,i): a,b=LW[i]; return a-.04<=t<b+.12
def wt(line,word):
    return next(w['s'] for w in WORDS if w['line']==line and w['w'].lower().startswith(word.lower()))
T_HIT1=wt('F7','culpado')-.08; T_HIT2=wt('F8','cúmplice')-.08
R.HITS=[(T_HIT1,.35),(T_HIT2,.30)]
T_CHERRY=LW['F6b'][0]+.10
# ---------- expressões ----------
EXF={'F1':'gritando','F2':'alterado','F3':'raiva','F4':'serio','F5':'serio','F6a':'serio','F6b':'vergonha','F7':'serio','F8':'se_contendo'}
EXX={'X1':'raiva','X2':'defensivo','X3':'moeda','X4':'revoltado','X5':'disposicao','X6':'vergonha','X7':'gritando'}
EXB={'B1':'coitado','B2':'disposicao','B3':'malevolente','B4':'malevolente','B5':'arrogante','B6':'malevolente'}
RF={'X1':'se_contendo','B1':'se_contendo','X2':'se_contendo','B2':'raiva','X4':'raiva','B5':'alterado','X5':'se_contendo','X6':'se_contendo','X7':'raiva','B6':'se_contendo'}
RX={'F1':'medo','N1':'vergonha','B1':'raiva','B2':'raiva','F2':'medo','F3':'defensivo','F4':'medo','B5':'revoltado','F5':'medo','F6a':'medo','F7':'medo','F8':'vergonha','B6':'raiva'}
RB={'N1':'vergonha','X1':'vergonha','X2':'raiva','F2':'medo','F3':'medo','F4':'medo','X4':'arrogante','X5':'se_contendo','F5':'medo','F6a':'se_contendo','F7':'medo','X6':'disposicao','X7':'disposicao','F8':'medo'}
def ex(who,t):
    if t<LW['F1'][0]: return {'freddy':'gritando','foxy':'medo','bb':'medo'}[who]
    pref={'freddy':'F','foxy':'X','bb':'B'}[who]; i=cur(t,pref)
    if i and spoke(i,t): return {'F':EXF,'X':EXX,'B':EXB}[pref][i]
    if i and during(t,i): return {'F':EXF,'X':EXX,'B':EXB}[pref][i]
    R_={'freddy':RF,'foxy':RX,'bb':RB}[who]
    for k,v in R_.items():
        if during(t,k): return v
    return 'boca_fechada'
def chg3(fn):
    out=[];prev=None
    for i in range(int(TEND*FPS)):
        v=fn(i/FPS)
        if v!=prev: out.append(i/FPS); prev=v
    return out
CHF,CHX,CHB=chg3(lambda t:ex('freddy',t)),chg3(lambda t:ex('foxy',t)),chg3(lambda t:ex('bb',t))
def arm_foxy(t): return 2 if during(t,'X1') else 1 if during(t,'X5') or during(t,'X7') else 0
def arm_bb(t): return 3 if during(t,'B1') else 1 if during(t,'B2') else 2 if during(t,'B5') else 0
def arm_judge(t): return 1 if during(t,'F3') or during(t,'F5') else 2 if during(t,'F2') or during(t,'F1') else 0
def gz(who,t):
    if who=='foxy':
        if during(t,'X1') or during(t,'X4') or during(t,'B1') or during(t,'B5'): return (-2,0)
        if during(t,'F2') or during(t,'F3') or during(t,'F7') or during(t,'F8') or during(t,'F5'): return (0,-1)
        return (0,0)
    if who=='bb':
        if during(t,'B1') or during(t,'X1') or during(t,'X4') or during(t,'X5'): return (-2,0)
        if during(t,'F2') or during(t,'F3') or during(t,'F7') or during(t,'F5') or during(t,'B2'): return (2,-1)
        return (0,0)
    if during(t,'X1') or during(t,'X2') or during(t,'F4') or during(t,'F5'): return (-2,0)
    if during(t,'B1') or during(t,'B2') or during(t,'B5'): return (2,0)
    return (0,0)
def popf(ch,t):
    tc=max([c for c in ch if c<=t],default=-9); d=t-tc
    return 1+.075*math.exp(-d*9)*math.cos(d*22) if d<.6 else 1.0
def tw(t,n=3,rate=22): return int(t*rate)%n
CHERRY=Image.new('RGBA',(9,10),(0,0,0,0)); _d=ImageDraw.Draw(CHERRY); _d.line([4,0,5,3],fill=(60,130,40)); _d.ellipse([1,3,8,9],fill=(214,24,40),outline=(110,8,20)); _d.point([(3,5),(3,4)],fill=(255,170,170))
# ---------- tribunal ----------
def court3(t,zoomwig=False):
    im=R.BG.copy(); DEC.back(im,t,R,FX); A4.chandelier(im,70,26,t); A4.chandelier(im,200,26,t); hit=R.gavel_state(t) is not None and any(abs(t-hs)<.3 for hs,_ in R.HITS)
    nm=ex('freddy',t); sp=1 if vz('F',t)>0 else 0; arm=2 if hit else arm_judge(t)
    fr=spr_('freddy',nm,('v',vz('F',t)),0,arm,R.blk('freddy',t),gz('freddy',t)); ox=oy=0
    if nm in R.SHOUT: ox=1 if int(t*30)%2 else -1
    if hit and any(abs(t-hs)<.12 for hs,_ in R.HITS): oy+=1
    oy+=-1 if sp and int(t*13)%2==0 else 0
    s0=sc_(fr,R.JS); s=sc_(fr,R.JS*popf(CHF,t)); base=128+s0.height
    im.alpha_composite(s,(135-s.width//2+ox,base-s.height+oy))
    hy=base-s.height+oy
    for (cx_,cy_,k_,fl) in ((103,hy+9,.32,False),(148,hy+12,.28,True),(125,hy+3,.24,False)):   # creme na peruca
        c=sc_(R.CRM,k_); c=c.transpose(Image.FLIP_LEFT_RIGHT) if fl else c; im.alpha_composite(c,(cx_+ox,cy_))
    if t<T_CHERRY: im.alpha_composite(CHERRY,(133+ox,hy+1))
    im.alpha_composite(R.BENCH)
    if hit: R.draw_gavel(im,t)
    nx,nb=ex('foxy',t),ex('bb',t)
    fx_=spr_('foxy',nx,('v',vz('X',t)),tw(t),arm_foxy(t),R.blk('foxy',t),gz('foxy',t)); bb=spr_('bb',nb,('v',vz('B',t)),tw(t),arm_bb(t),R.blk('bb',t),gz('bb',t))
    bob=lambda ph,a: int(round(a*math.sin(t*ph)))
    sx=(1 if int(t*30)%2 else -1) if nx in R.SHOUT else 0; sb=(1 if int(t*30)%2 else -1) if nb in R.SHOUT else 0
    tb_=lambda sp_: -1 if sp_ and int(t*13)%2==0 else 0
    R.put(im,fx_,35+sx,352+bob(2.2,1)+tb_(vz('X',t)>0),True,R.KR*1.07*popf(CHX,t)); R.put(im,bb,230+sb,352+bob(2.7,1)+tb_(vz('B',t)>0),arm_bb(t)==3,R.KR*1.03*popf(CHB,t))
    im.alpha_composite(R.STL,(4,288)); im.alpha_composite(R.STR,(204,288))
    im.alpha_composite(R.FAIXA_G)
    return im
def ramp(t,a,b,c,d): return float(np.clip((t-a)/(b-a),0,1)*np.clip((d-t)/(d-c),0,1))
def fx_court3(im,t):
    im.alpha_composite(FX.beams(t,[(17,50),(70,98),(172,200),(227,255)],dx=64,y0=98,y1=310,a=58))
    m=np.zeros((H,W)); m[345:355,70:200]=np.linspace(.95,0,10)[:,None]; m[378:388,4:70]=np.linspace(.9,0,10)[:,None]; m[378:388,204:268]=np.linspace(.9,0,10)[:,None]
    im.alpha_composite(FX.stip(m,(6,2,10),170)); pulse=.85+.15*math.sin(t*3.1)
    for cx_ in (62,208): im.alpha_composite(FX.stip(FX.radial(cx_,36,40)*pulse*.8,(255,214,120),55))
    for cx_,col in ((46,(70,110,230)),(94,(230,180,64)),(176,(230,84,110)),(222,(70,200,170))):      # luz colorida dos vitrais projetada no piso
        pool=FX.stip(FX.radial(cx_+int(10*math.sin(t*.4+cx_)),372,30)*.55,col,46); im.alpha_composite(pool)
    im.alpha_composite(FX.motes(t,40,3,inbeam=lambda x,y: 98<y<310))
    # holofote no Freddy quando o veredito sai
    sf=ramp(t,LW['F7'][0]-.2,LW['F7'][0]+.3,LW['F8'][1]-.3,LW['F8'][1])
    if sf>0:
        r=FX.radial(135,165,200,.85); im.alpha_composite(FX.stip((1-np.clip(r*1.6,0,1))*.6*sf,(4,2,12),160)); im.alpha_composite(FX.stip(np.clip(r*1.2,0,1)*sf,(255,236,180),64))
    DEC.floor_shine(im,t,FX); im.alpha_composite(FX.vign(.55)); return im
# ---------- fita CAM 04 ----------
TB3=LW['B3'][0]; TX3=LW['X3'][0]; TB4e=LW['B4'][1]
TAPE0=LW['F4'][1]+.08; TAPE1=TB4e+.10
def fita(t):
    im=BLK.KIT.copy(); u=t-TAPE0; bob=int(2*math.sin(t*5)); fxx=84; bxx=190; foot=395
    coin=t>=TX3-.05 and t<LW['X4'][0]
    foname='moeda' if coin else ('medo' if t<TB3 else 'boca_fechada')
    fo=BLK.spr('foxy',foname,None); fo=fo.resize((int(fo.width*1.05),int(fo.height*1.05)),Image.NEAREST)
    lean=0; 
    if TB3-.5<=t<TB4e: lean=-int(10*cl((t-(TB3-.5))/.5))
    bbn='malevolente'; bb=BLK.spr('bb',bbn,('v',vz('B',t)),0,3 if (TB3-.2)<=t<TX3 else 0).transpose(Image.FLIP_LEFT_RIGHT)
    shake=int(3*math.sin(t*18)) if coin else 0
    im.alpha_composite(fo,(fxx-fo.width//2+shake,foot-fo.height+bob))
    im.alpha_composite(bb,(bxx-bb.width//2+lean,foot-bb.height))
    cake=sc_(R.CKS,.46); im.alpha_composite(cake,(232-cake.width//2,300-cake.height))      # o bolo na bancada
    d=ImageDraw.Draw(im)
    if coin:
        k=t-TX3
        for q in range(6): a_=t*7+q*1.05; px=fxx+math.cos(a_)*28; py=150+math.sin(a_)*9-int(k*12); d.rectangle([px,py,px+2,py+2],fill=(255,235,120))
        pxtext(im,'$',fxx-4,118-int(min(k,2)*10),2,(255,214,50),out=(90,50,0))
    return BLK.seccam(im,t,'CAM 04  15:58')
# ---------- câmeras ----------
def cam3(t):
    """retorna (z,cx,cy)"""
    a=lambda i:LW[i][0]; b=lambda i:LW[i][1]
    if t<a('N1')-.02: return (seg(t,[(0,2.3),(1.3,2.3),(a('N1')-.02,1.0)]),135,seg(t,[(0,168),(1.3,168),(a('N1')-.02,240)]))
    if t<a('X1')-.05: return (seg(t,[(a('N1'),1.0),(a('N1')+1.6,1.0),(b('N1'),1.14)]),135,240)
    if t<a('B1')-.05: return (seg(t,[(a('X1')-.05,1.55),(a('X1')+.4,1.9),(b('X1'),1.95)]),55,250)
    if t<a('X2')-.05: return (seg(t,[(a('B1')-.05,1.55),(a('B1')+.4,1.9),(b('B1'),1.95)]),215,250)
    if t<a('F2')-.05: return (seg(t,[(a('X2')-.05,1.55),(a('X2')+.3,1.95)]),55,250)
    if t<a('B2')-.05: return (seg(t,[(a('F2')-.05,1.35),(a('F2')+.4,1.65),(b('F2'),1.7)]),135,190)
    if t<a('F3')-.05: return (seg(t,[(a('B2')-.05,1.55),(a('B2')+.4,1.9)]),215,250)
    if t<a('F4')-.05: return (seg(t,[(a('F3')-.05,1.3),(a('F3')+.5,1.75),(b('F3'),1.85)]),135,160)
    if t<TAPE0: return (seg(t,[(a('F4')-.05,1.5),(b('F4'),2.15)]),135,150)
    if t<TAPE1:
        z=seg(t,[(TAPE0,1.0),(TB3,1.0),(TB3+1.2,1.18),(TX3-.2,1.18),(TX3+.1,1.55),(TX3+.9,1.5),(a('B4'),1.3),(TB4e,1.4)])
        cx=seg(t,[(TAPE0,135),(TB3,135),(TB3+1.2,160),(TX3-.2,160),(TX3+.1,84),(TX3+.9,84),(a('B4'),175),(TB4e,190)]); cy=seg(t,[(TAPE0,240),(TB3+1.2,250),(TX3-.2,250),(TX3+.1,200),(TX3+.9,200),(a('B4'),250)])
        return (z,cx,cy)
    if t<a('X5')-.05: return (1.0,135,240)        # tela dividida (tratada à parte)
    if t<a('F5')-.05: return (seg(t,[(a('X5')-.05,1.55),(a('X5')+.3,1.9)]),55,250)
    if t<a('F6a')-.05: return (seg(t,[(a('F5')-.05,1.3),(a('F5')+.4,1.5),(b('F5'),1.55)]),135,185)
    if t<a('F6b')-.05: return (seg(t,[(a('F6a')-.05,1.5),(a('F6a')+.6,2.5),(b('F6a'),2.6)]),135,118)
    if t<a('X6')-.05: return (seg(t,[(a('F6b')-.05,2.4),(a('F6b')+.4,1.7)]),135,165)
    if t<a('F7')-.05: return (seg(t,[(a('X6')-.05,1.5),(a('X6')+.3,1.95)]),55,250)
    if t<a('X7')-.05:
        z=seg(t,[(a('F7')-.05,1.15),(T_HIT1,1.12),(T_HIT1+.15,1.4),(b('F7'),1.2),(a('F8'),1.2),(T_HIT2,1.2),(T_HIT2+.15,1.45),(b('F8'),1.3)]); return (z,135,seg(t,[(a('F7'),200),(b('F8'),215)]))
    if t<a('B6')-.05: return (seg(t,[(a('X7')-.05,1.6),(a('X7')+.3,2.0)]),55,250)
    if t<a('N2')-.05: return (seg(t,[(a('B6')-.05,1.6),(a('B6')+.4,2.1),(b('B6'),2.2)]),215,250)
    return (1.0,135,240)
def cam(img,z,cx,cy,w=1080,h=1920):
    big=img.resize((W*4,H*4),Image.NEAREST); 
    if z<=1.001 and h==1920: return big
    cw,ch=w/z,h/z; x0=cl(cx*4-cw/2,0,1080-cw); y0=cl(cy*4-ch/2,0,1920-ch)
    return big.crop((int(x0),int(y0),int(x0+cw),int(y0+ch))).resize((w,h),Image.NEAREST)
# ---------- textos ----------
def stamp(out,txt,col,x,y,t0,t,k=9,rot=-10):
    if t<t0: return
    u=cl((t-t0)/.14); s=2.2-1.2*u; a=u
    L=Image.new('RGBA',(1080,420),(0,0,0,0)); pxtext(L,txt,540,210,k,col,out=(20,6,6),shadow=(110,10,20))
    L=L.rotate(rot,expand=True,resample=Image.BICUBIC); L=L.resize((int(L.width*s),int(L.height*s)),Image.NEAREST)
    L.putalpha(L.getchannel('A').point(lambda v:int(v*a))); out.alpha_composite(L,(int(x-L.width/2),int(y-L.height/2)))
def T(out,t,s,k,col,y,t0,t1):
    if t0<=t<t1:
        a=cl((t-t0)/.15)*cl((t1-t)/.15); L=Image.new('RGBA',(1080,1920),(0,0,0,0)); pxtext(L,s,540,y,k,col,out=(20,6,6),shadow=(110,10,20))
        if a<1: L.putalpha(L.getchannel('A').point(lambda v:int(v*a)))
        out.alpha_composite(L)
TAG={'F':('FREDDY',(214,160,50)),'X':('FOXY',(240,120,40)),'B':('BALLOON BOY',(80,140,255)),'N':None}
FIXC={'Bellen':'Balloon','Psyu':'Psiu','engancho':'gancho','sereja':'cereja','Cúmplice':'cúmplice','piata':'pirata'}
def build_caps():
    out=[]; byl={}
    for w in WORDS: byl.setdefault(w['line'],[]).append(w)
    for ln,ws in byl.items():
        items=[]; prev=''
        for w in ws:
            core=w['w'].rstrip('.,?!…'); tx=FIXC.get(core,core)+w['w'][len(core):]
            if ln=='X5' and tx=='o': continue
            if ln=='X2' and tx.startswith('cereja'): tx='a '+tx
            if tx=='Sou' and ln=='X5': tx='Sou'
            items.append((tx,w['s'],w['e'])); prev=w['w']
        ch=[];cur_=[]
        for it in items:
            cur_.append(it)
            if len(cur_)>=4 or it[0][-1] in '.?!,' and len(cur_)>=2 or sum(len(x[0])+1 for x in cur_)>24: ch.append(cur_);cur_=[]
        if cur_: ch.append(cur_)
        for c in ch: out.append(dict(tag=TAG[ln[0]],words=c,t0=c[0][1]-.04,t1=c[-1][2]+.22))
    return out
CAPS=build_caps(); R.CAPS=CAPS
def draw_caps(out,t):
    c=next((c for c in CAPS if c['t0']<=t<c['t1']),None)
    if not c: return
    f=IC.CAPF; L=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(L)
    words=c['words']; sp=f.getlength(' ')
    tw_=sum(f.getlength(w) for w,_,_ in words)+sp*(len(words)-1); pw=tw_+84; ph=84
    k=cl((t-c['t0'])/.10); yb=1792+int(16*(1-k)); xl=540-pw/2; xr=540+pw/2; yt=yb-ph
    d.rounded_rectangle([xl+3,yt+5,xr+3,yb+5],14,fill=(0,0,0,110))                       # sombra
    d.rounded_rectangle([xl,yt,xr,yb],14,fill=(18,11,26,226),outline=IC.GOLD,width=3)      # placa + borda dourada
    d.rounded_rectangle([xl+8,yt+8,xr-8,yb-8],9,outline=(150,118,52),width=1)              # filete interno
    for ox in (xl+22,xr-22): d.polygon([(ox,yt+ph/2-6),(ox+5,yt+ph/2),(ox,yt+ph/2+6),(ox-5,yt+ph/2)],fill=IC.GOLD)   # losangos
    x=540-tw_/2; cy=yt+ph/2+2
    for w,a,b in words:
        act=a-.02<=t<b+.06; d.text((x,cy),w,font=f,fill=IC.HI if act else IC.CREAM,anchor='lm'); x+=f.getlength(w)+sp
    if c['tag']:                                                                          # aba com o nome de quem fala
        lab,tc=c['tag']; lab=' '.join(lab); wl=IC.TAGF.getlength(lab)+40; tyt=yt-30
        d.rounded_rectangle([540-wl/2,tyt,540+wl/2,tyt+34],9,fill=(*tc,255),outline=(18,11,26),width=3)
        d.text((540,tyt+18),lab,font=IC.TAGF,fill=(20,12,24),anchor='mm')
    L.putalpha(L.getchannel('A').point(lambda v:int(v*k))); out.alpha_composite(L)
# ---------- cenas especiais ----------
def abertura_scene(t):
    im=BLK.abertura(t); return im
def split_screen(t):
    base=court3(t); base=fx_court3(base,t)
    top=cam(base,1.9,55,250,1080,960); bot=cam(base,1.9,215,250,1080,960)
    o=Image.new('RGBA',(1080,1920),(0,0,0,255)); o.alpha_composite(top,(0,0)); o.alpha_composite(bot,(0,960))
    d=ImageDraw.Draw(o); d.rectangle([0,950,1080,970],fill=(255,214,64))
    return o
def icon_cards(out,t):
    """F5: três cartões pop-up sincronizados com 'Balloon Boy plantou a ideia', 'Foxy puxou a fita', 'o bolo voou'."""
    ev=((wt('F5','plantou'),'bb','PLANTOU A IDEIA',(80,140,255),230),(wt('F5','puxou'),'foxy','PUXOU A FITA',(240,120,40),230),(wt('F5','bolo'),'cake','E O BOLO VOOU!',(255,90,120),230))
    for i,(t0,who,lab,col,y) in enumerate(ev):
        if t<t0-.05: continue
        u=cl((t-t0+.05)/.16); s=1.35-.35*u
        p=Image.new('RGBA',(300,330),(0,0,0,0)); dd=ImageDraw.Draw(p); dd.rounded_rectangle([0,0,299,329],16,fill=(26,18,36,245),outline=col,width=7)
        if who=='cake': ic=sc_(R.CKS,1.0).crop((0,0,104,124)).resize((208,248),Image.NEAREST); fl=int(14*math.sin(t*9))
        else: ic=spr_(who,'malevolente' if who=='bb' else 'defensivo',0,0).crop((20,0,120,100)).resize((250,250),Image.NEAREST); fl=0
        p.alpha_composite(ic,(150-ic.width//2,18+fl)); pxtext(p,lab,150,300,3,col,out=(20,6,6))
        p=p.resize((int(300*s),int(330*s)),Image.NEAREST); p.putalpha(p.getchannel('A').point(lambda v:int(v*u)))
        x=[200,880,540][i]; yy=[560,560,1140][i]-int(10*(1-u))
        out.alpha_composite(p,(x-p.width//2,yy-p.height//2))
SMALL=[('X1','balões','balloons'),('B1','gancho','hook'),('X2','cereja','cherry'),('F2','bolo','cake'),('B2','julgar','scales'),
       ('F4','fita','tape'),('F4','Câmera','camera'),('B3','cereja','cherry'),('B3','tesouro','coin'),('B4','bolo','cake'),('B5','cereja','cherry'),
       ('X5','brilha','gem'),('X7','prancha','plank'),('F7','bolo','cake'),('F3','justiça','scales')]
def _wt(line,word):
    try: return wt(line,word)
    except StopIteration: return None
ICT=[(t0,n) for ln,w,n in SMALL for t0 in [_wt(ln,w)] if t0 is not None]
ICT.sort()
_ic_cache={}
def icon_img(n):
    if n not in _ic_cache:
        _ic_cache[n]=R.CKS.crop((0,0,104,124)).resize((40,40),Image.NEAREST) if n=='cake' else IC.ICONS[n]()
    return _ic_cache[n]
def small_icons(out,t,tape):
    for i_,(t0,n) in enumerate(ICT):
        t1=t0+1.7
        if i_+1<len(ICT): t1=min(t1,ICT[i_+1][0]+.02)
        if not(t0-.05<=t<t1): continue
        u=cl((t-t0+.05)/.14)*cl((t1-t)/.2); sc=1.25-.25*cl((t-t0+.05)/.14)
        card=Image.new('RGBA',(210,210),(0,0,0,0)); dd=ImageDraw.Draw(card)
        dd.rounded_rectangle([0,0,209,209],18,fill=(18,11,26,225),outline=IC.GOLD,width=4); dd.rounded_rectangle([8,8,201,201],12,outline=(150,118,52),width=1)
        ic=icon_img(n).resize((160,160),Image.NEAREST); card.alpha_composite(ic,(25,25+int(5*math.sin(t*6))))
        card=card.resize((int(210*sc),int(210*sc)),Image.NEAREST); card.putalpha(card.getchannel('A').point(lambda v:int(v*u)))
        cx,cy=(905,1150) if tape else (905,330)
        out.alpha_composite(card,(cx-card.width//2,cy-card.height//2))
def end_card(out,t):
    t0=LW['N2'][0]; u=cl((t-t0)/.5)
    if u<=0: return
    ov=Image.new('RGBA',(1080,1920),(10,6,18,int(225*u))); out.alpha_composite(ov); L=Image.new('RGBA',(1080,1920),(0,0,0,0))
    pxtext(L,'CASO 001',540,360,12,(255,255,255),out=(20,6,6),shadow=(110,10,20)); pxtext(L,'ENCERRADO',540,500,12,(255,214,64),out=(20,6,6),shadow=(110,10,20))
    if t>=t0+1.6:
        a=cl((t-t0-1.6)/.3); pxtext(L,'QUEM SERA JULGADO',540,820,7,(255,255,255),out=(20,6,6),alpha=int(255*a)); pxtext(L,'NO PROXIMO?',540,920,7,(255,214,64),out=(20,6,6),alpha=int(255*a))
    if t>=t0+3.2:
        a=cl((t-t0-3.2)/.3); pulse=1+.05*math.sin(t*7); th=R.THUMB.resize((int(256*pulse),int(256*pulse)),Image.NEAREST); L.alpha_composite(th,(540-th.width//2,1060))
        pxtext(L,'COMENTE E VEJA A PARTE 1',540,1400,5,(255,255,255),out=(20,6,6),alpha=int(255*a)); pxtext(L,'NO CANAL',540,1470,5,(255,214,64),out=(20,6,6),alpha=int(255*a))
    out.alpha_composite(L)
def glitch(out,t,seed):
    rr=random.Random(int(t*60)+seed); a=np.array(out.convert('RGB'))
    for _ in range(10):
        y0=rr.randint(0,1860); hh=rr.randint(8,70); sh=rr.randint(-60,60); a[y0:y0+hh]=np.roll(a[y0:y0+hh],sh,axis=1)
    return Image.fromarray(a).convert('RGBA')
def chip(out):
    d=ImageDraw.Draw(out); d.rounded_rectangle([24,36,520,100],18,fill=(20,20,20,225),outline=(255,70,70),width=4); pxtext(out,'VEJA A PARTE 1 NO CANAL',272,52,3,(255,255,255))
# ---------- quadro ----------
def frame(t):
    a=lambda i:LW[i][0]; b=lambda i:LW[i][1]
    in_tape=TAPE0<=t<TAPE1; in_split=b('B4')+1.0<=t<a('X5')-.05 or False
    in_split=(TAPE1<=t<a('X5')-.05)
    if in_tape: out=cam(fita(t),*cam3(t))
    elif in_split: out=split_screen(t)
    else:
        base=fx_court3(court3(t),t); out=cam(base,*cam3(t))
    # textos
    if t<a('N1')+1.6:
        stamp(out,'PARTE 2',(255,214,64),540,430,0.0,t,k=15,rot=0)
        if t>.35: T(out,t,'O BOLO CAIU. QUEM FOI?',6,(255,255,255),640,.35,2.9)
    if in_tape: T(out,t,'FITA INEDITA',7,(255,70,70),1470,TAPE0+.3,TAPE1-.2)
    if t>=TX3-.05 and t<TX3+1.2: T(out,t,'TESOURO?!',10,(255,214,64),520,TX3-.05,TX3+1.2)
    if during(t,'F4') and t>b('F4')-1.4: T(out,t,'CAMERA 4  15:58',6,(255,255,255),1420,b('F4')-1.4,b('F4')+.2)
    if during(t,'F5'): icon_cards(out,t)
    else: small_icons(out,t,in_tape)
    if T_HIT1<=t<a('F8')-.1: stamp(out,'CULPADO!',(255,64,64),540,1180,T_HIT1,t,k=13,rot=-8)
    if T_HIT2<=t<a('X7')+.2: stamp(out,'CUMPLICE',(255,150,40),540,1180,T_HIT2,t,k=13,rot=7)
    if t>=wt('F8','Três')-.05 and t<a('X7')+.3: T(out,t,'3 DIAS SEM GANCHO',5,(255,255,255),1420,wt('F8','Três')-.05,a('X7')+.3)
    # transições em glitch (para a fita / de volta)
    if b('F4')-.15<=t<TAPE0+.6 or TAPE1-.5<=t<TAPE1+.45: out=glitch(out,t,3)
    if t>=a('N2')-.05: end_card(out,t)
    if not in_tape or True: chip(out)
    draw_caps(out,t)
    if t>=T_HIT1 and t<T_HIT1+.12: out.alpha_composite(Image.new('RGBA',(1080,1920),(255,255,255,int(150*(1-(t-T_HIT1)/.12)))))
    pxtext(out,'heitorzinxp',540,1850,3,(255,255,255),out=(0,0,0),alpha=170)
    return out.convert('RGB')
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='frames':
        for t in map(float,sys.argv[2:]): frame(t).resize((270,480)).save(f'{P2V}/fr_{t}.png')
    else:
        N=int(TEND*FPS); out=sys.argv[1] if len(sys.argv)>1 else P2V+'/v6.mp4'
        p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),'-i','-','-c:v','libx264','-crf','20','-preset','medium','-pix_fmt','yuv420p',P2V+'/v6.mp4'],stdin=subprocess.PIPE)
        for i in range(N):
            p.stdin.write(frame(i/FPS).tobytes())
            if i%150==0: print(i,N,flush=True)
        p.stdin.close(); p.wait(); print('done')
