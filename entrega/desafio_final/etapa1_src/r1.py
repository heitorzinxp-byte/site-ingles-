"""Parte 1 — O Melhor Funcionário da Pizzaria (V7.0), 52,5 s, sem falas (legendas no lugar)."""
import numpy as np
import sys,os,math,json,subprocess,random
from assets import *
from pxfont import _mask
from mouth import open_mouth
import expr as _expr
import warp
from warp import JAWF,new_of_old,VISF
FPS=30; TEND=52.5
cl=lambda v,a=0,b=1:max(a,min(b,v))
def K(t,k): return kf(t,k)
def HOLD(t,k): return hold(t,k)
FY=412; S0=.72
# ------------------------------------------------ props
def trophy(im,x,y,k=1.0,glow=0):
    d=ImageDraw.Draw(im)
    if glow: 
        g=Image.new('RGBA',(80,80),(0,0,0,0)); gd=ImageDraw.Draw(g)
        for r in range(36,0,-6): gd.ellipse([40-r,40-r,40+r,40+r],fill=(255,220,90,int(glow*22)))
        im.alpha_composite(g,(int(x-40),int(y-40)))
    d.polygon([(x-9*k,y-8*k),(x+9*k,y-8*k),(x,y+10*k)],fill=(255,205,60),outline=(150,100,10))     # fatia de pizza de ouro
    d.arc([x-9*k,y-12*k,x+9*k,y-4*k],180,360,fill=(255,240,150)); d.ellipse([x-2*k,y-4*k,x+k,y-k],fill=(200,60,40)); d.ellipse([x+2*k,y-k,x+5*k,y+2*k],fill=(200,60,40))
    d.line([x-6*k,y-7*k,x,y+7*k],fill=(255,248,190))
def meter(im,x,y,n,blink=0,t=0):
    d=ImageDraw.Draw(im); cols=[(60,200,90),(140,210,60),(240,220,50),(250,150,40),(230,40,40)]
    d.rounded_rectangle([x-30,y-9,x+30,y+9],3,fill=(14,10,20),outline=(200,200,210))
    for i in range(5):
        on=i<n
        if on and blink and int(t*8)%2: on=False
        d.rectangle([x-27+i*11,y-6,x-18+i*11,y+6],fill=cols[i] if on else (40,36,50))
def board(im,num,sx=0,flash=0):
    d=ImageDraw.Draw(im); x0,y0,x1,y1=14,92,126,158
    d.rectangle([x0-2,y0-2,x1+2,y1+2],fill=(60,36,18)); d.rectangle([x0,y0,x1,y1],fill=(20,60,40),outline=(120,160,130))
    pxtext(im,"DIAS SEM CLIENTE",(x0+x1)//2,y0+8,1,(235,235,215)); pxtext(im,"CHORAR",(x0+x1)//2,y0+18,1,(235,235,215))
    col=(255,80,70) if flash else (255,235,120)
    pxtext(im,str(num),(x0+x1)//2+sx,y0+42,6,col,out=(40,10,10))
def chair_high(im,x,fy,s=.72):
    d=ImageDraw.Draw(im); w=int(30*s*1.4)
    d.rounded_rectangle([x-w,fy-int(170*s),x+w,fy-int(60*s)],5,fill=(90,28,34),outline=(40,10,14),width=2)
    for k in (-1,0,1): d.line([x+k*w//2,fy-int(160*s),x+k*w//2,fy-int(70*s)],fill=(60,18,22))
def chair_front(im,x,fy,s=.72):
    d=ImageDraw.Draw(im); w=int(30*s*1.4)
    d.rounded_rectangle([x-w-4,fy-int(52*s)-2,x+w+4,fy-int(40*s)],4,fill=(120,38,44),outline=(40,10,14),width=2)
    for sx in (-1,1): d.rectangle([x+sx*(w-2)-2,fy-int(40*s),x+sx*(w-2)+2,fy-4],fill=(50,30,16))
_SB=[None]
_G3={'J':["..#","..#","..#","#.#",".#."],'E':["###","#..","##.","#..","###"],'R':["##.","#.#","##.","#.#","#.#"],
     'N':["#..#","##.#","#.##","#..#","#..#"],'T':["###",".#.",".#.",".#.",".#."]}
def _small_badge():
    """crachá único 32x9 px desenhado pixel a pixel (correção 02): borda, faixa vermelha, JERENTE em fonte 3x5 (27 px). Mesma peça em todas as cenas."""
    if _SB[0] is None:
        b=Image.new('RGBA',(33,9),(0,0,0,0))
        for y in range(9):
            for x in range(33):
                edge=(x in (0,32) or y in (0,8))
                b.putpixel((x,y),(110,90,70,255) if edge else (246,242,226,255))
        for x in range(1,32): b.putpixel((x,1),(200,30,30,255))                   # faixa vermelha
        x0=2
        for ch in "JERENTE":
            for yy,row in enumerate(_G3[ch]):
                for xx,c in enumerate(row):
                    if c=='#': b.putpixel((x0+xx,2+yy+0),(176,20,20,255))
            x0+=len(_G3[ch][0])+1
        _SB[0]=b
    return _SB[0]

_FHAND=[(46,115)]
def _freddy_point(sp,hp=None):
    """correcao 01 (etapa 5): mao ABERTA (luva arredondada, sem dedo separado) encostada na lateral do cracha; braco = pelo marrom + contorno preto"""
    sp=sp.copy(); d=ImageDraw.Draw(sp)
    d.rectangle([23,96,38,140],fill=(0,0,0,0))
    K=(8,5,3,255); F=(150,90,42,255); H=(190,134,84,255)
    ha=hp or _FHAND[0]; sh=(35,101); el=(29,126) if ha[1]>105 else (28,112)
    for w,c in ((11,K),(7,F)):
        d.line([sh,el],fill=c,width=w); d.line([el,ha],fill=c,width=w)
    d.line([(34,103),(31,122)],fill=H,width=1)
    x,y=ha; d.rounded_rectangle([x-7,y-8,x+6,y+7],radius=4,fill=K); d.rounded_rectangle([x-6,y-7,x+5,y+6],radius=3,fill=F)
    d.line([(x-4,y-5),(x+3,y-5)],fill=H,width=1)
    d.ellipse([29,95,40,106],fill=(120,125,140,255))
    return sp
def draw(im,who,x,fy,s=S0,flip=False,alpha=255,rot=0,sq=1.0,**kw):
    _sp=kw.pop('_sp',None); _nohat=(kw.get('hat',True) is False)
    _j=VISF({'freddy':'F','bonnie':'B','chica':'C','foxy':'X'}.get(who,'?'),warp.CUR.get('t',0))
    _lv=_j or 0
    if _j is not None: kw['jaw']=0
    if who=='foxy':
        a=kw.pop('arm',0); kw['hook']=kw.get('hook',1)
        kw={k_:v for k_,v in kw.items() if k_ in ('lean','crouch','jaw','step','hook','eye','tilt','run','handsf')}
        sp=spr('foxy',**kw)
    elif who=='golden': sp=gold(**kw)
    elif who=='freddy':
        badge_on=kw.pop('badge',True); kw.setdefault('mic',False)
        _a2=(kw.get('arm')==2)
        if _a2: kw['arm']=0
        sp=spr('freddy',**kw)
        if _a2: sp=_freddy_point(sp)
    else: sp=spr(who,**kw)
    if _sp is not None: sp=_sp
    _tn=warp.CUR.get('t',0)                                      # vida: respiração leve sempre; quem fala balança e salta nas sílabas fortes
    if sq==1.0 and who in ('freddy','bonnie','chica','foxy','golden'): sq=1+.010*math.sin(_tn*5.0+len(who)*1.7)
    if _j is not None and _j[1]:
        fy=fy-min(_j[1],3)*.2*s
        if rot==0: rot=1.3*math.sin(_tn*16.0+len(who))
    _ex=kw_expr if False else warp.EXPR_AT({'freddy':'F','bonnie':'B','chica':'C','foxy':'X'}.get(who,'?'),warp.CUR.get('t',0))
    if _ex and who in ('freddy','bonnie','chica','foxy'): sp=_expr.apply(sp,who,_ex)
    if _j is not None and who in ('freddy','bonnie','chica','foxy'): sp=open_mouth(sp,who,_j)
    if _nohat and who=='freddy':                                   # o parâmetro hat do sprite é ignorado: apaga o chapéu do desenho (guia 22)
        sp=sp.copy(); _d=ImageDraw.Draw(sp)
        _d.rectangle([59,5,82,28],fill=(0,0,0,0)); _d.rectangle([52,29,89,38],fill=(0,0,0,0))     # tira só a copa e a aba (orelhas ficam inteiras)
        _dm=Image.new('RGBA',sp.size,(0,0,0,0)); _e=ImageDraw.Draw(_dm)
        _e.rectangle([51,29,90,40],fill=(138,82,38,255)); _e.ellipse([54,22,88,64],fill=(8,5,3,255)); _e.ellipse([55,23,87,64],fill=(138,82,38,255))     # testa redonda de verdade (guia 21)
        _e.arc([58,25,84,52],200,260,fill=(176,122,76,255)); _e.arc([59,26,83,52],205,250,fill=(176,122,76,255))
        _dm.alpha_composite(sp); sp=_dm
    if flip: sp=sp.transpose(Image.FLIP_LEFT_RIGHT)
    sp=sc(sp,s)
    if who=='freddy' and badge_on:
        bl=Image.new('RGBA',sp.size,(0,0,0,0)); _b=_small_badge(); _kk=max(1,int(round(s))); _b=_b.resize((33*_kk,9*_kk),Image.NEAREST); bl.alpha_composite(_b,(int(70*s-_b.width/2),int(106*s-_b.height/2))); sp=sp.copy(); sp.alpha_composite(bl)      # crachá colado no corpo (guia 07)
    if sq!=1.0: sp=sp.resize((int(sp.width/sq**.5),max(1,int(sp.height*sq))),Image.NEAREST)
    if rot: sp=sp.rotate(rot,expand=True,resample=Image.NEAREST,center=(sp.width//2,sp.height-2))
    if alpha<255: sp=sp.copy(); sp.putalpha(sp.getchannel('A').point(lambda v:v*alpha//255))
    _bb=sp.getbbox(); _bot=(_bb[3] if _bb and who in ('freddy','bonnie','chica','foxy','golden') else sp.height*(188/200))     # sola dos pes SEMPRE em fy (mesma linha do chao para todos)
    warp.reg(who,x,fy-_bot+sp.height*.2)
    im.alpha_composite(sp,(int(x-sp.width/2),int(fy-_bot)))
def bake_badge(sp):
    """crachá JERENTE colado no desenho do corpo (guia 07): mesmo tamanho (metade da barriga) em todas as cenas, gira e inclina junto"""
    sp=sp.copy(); tw=_mask("JERENTE",1).shape[1]; w=tw+4; h=9; cx,cy=70,106; d=ImageDraw.Draw(sp)
    d.rectangle([cx-w/2,cy-h/2,cx+w/2,cy+h/2],fill=(244,240,226),outline=(120,100,80)); d.rectangle([cx-w/2,cy-h/2,cx+w/2,cy-h/2+1],fill=(200,30,30))
    pxtext(sp,"JERENTE",int(cx),int(cy+1),1,(190,25,25)); return sp
def chest_badge(im,cx,cy,s):
    """crachá JERENTE pequeno e fixo no peito do Freddy (peça única, copiada para todas as poses)"""
    k=max(1,int(round(s*1.0))); tw=_mask("JERENTE",k).shape[1]; w=tw+4*k; h=9*k
    d=ImageDraw.Draw(im); d.rectangle([cx-w/2,cy-h/2,cx+w/2,cy+h/2],fill=(244,240,226),outline=(120,100,80),width=max(1,k//2+1)); d.rectangle([cx-w/2,cy-h/2,cx+w/2,cy-h/2+max(1,k)],fill=(200,30,30))
    pxtext(im,"JERENTE",int(cx),int(cy+k),k,(190,25,25))
def drawkid(im,x,fy,s=1.0,flip=False,**kw):
    sp=kid(**kw)
    if flip: sp=sp.transpose(Image.FLIP_LEFT_RIGHT)
    sp=sc(sp,s); im.alpha_composite(sp,(int(x-sp.width/2),int(fy-sp.height)))
# ------------------------------------------------ roteiro: legendas
_OLD=[(18.7,20.8,"","PARABÉNS PRA VOCÊ!",'B'),
(21.0,22.7,"","Não é meu aniversário.",'M'),(23.9,25.2,"","Está entregue.",'X'),(45.0,46.4,"","É AQUI, GENTE!",'M')]
CAP=[(2.0,3.3,"","Quatro funcionários,",'G'),(3.55,4.3,"","um troféu,",'G'),(4.6,5.5,"","uma regra.",'G'),
(5.65,8.1,"","Não assustem o cliente até a morte.",'G'),(8.35,9.3,"","Quem merece?",'G'),
(9.5,12.0,"","Eu tenho postura de gerente,",'F'),(12.4,14.9,"","na Fazbear você é família.",'F'),
(15.1,17.1,"","Postura não entrega pedido.",'X'),(17.4,19.0,"","Velocidade entrega.",'X'),
(19.35,21.95,"","Eu cuido da trilha sonora!",'B'),(22.3,24.5,"","Eu só quero que a criança saia viva…",'C'),(25.0,26.6,"","…e de barriga cheia.",'C'),
(26.95,28.8,"","Atendam um por um.",'G'),(61.6,63.5,"","Teste final, todos juntos.",'G'),(63.9,66.3,"","Se um sair chorando, todos perdem.",'G')]
CAP+= [(29.2,30.6,"","Bem-vindo à família.",'F'),(30.6,33.0,"","Daqui ninguém vai embora.",'F')]
CAP=[(warp.M13(a_,e_),warp.M13(b_,e_),c_,d_,e_) for a_,b_,c_,d_,e_ in CAP]      # v13 -> tempo novo (alinhado às palavras)
CAP+= [(warp.M13(a_+14.5,e_),warp.M13(b_+14.5,e_),c_,d_,e_) for a_,b_,c_,d_,e_ in _OLD]
TAGC={'G':('GOLDEN FREDDY',(255,205,70)),'F':('FREDDY',(200,130,70)),'B':('BONNIE',(150,120,230)),'C':('CHICA',(250,225,80)),'X':('FOXY',(230,90,70)),'M':('MENINO',(110,220,130))}
_SEG=None
def _segs():
    """falas agrupadas: mesmo falante com pausa curta vira um bloco só (a câmera não abre entre uma legenda e outra)"""
    global _SEG
    if _SEG is None:
        S=[]
        for t0,t1,_,txt,who in sorted(CAP,key=lambda c:c[0]):
            if S and S[-1][2]==who and t0-S[-1][1]<1.5: S[-1][1]=max(S[-1][1],t1)
            else: S.append([t0,t1,who])
        _SEG=S
    return _SEG
def speaker(tn):
    """(falante_a, falante_b, mistura, peso): a câmera vai de A para B num movimento só; peso 0 = enquadramento normal"""
    S=_segs(); sm=lambda u:(lambda v:v*v*(3-2*v))(max(0,min(1,u)))
    for i,(t0,t1,w) in enumerate(S):
        nxt=S[i+1] if i+1<len(S) else None; prv=S[i-1] if i>0 else None
        link_n=nxt is not None and nxt[0]-t1<1.5
        link_p=prv is not None and t0-prv[1]<1.5
        end=(nxt[0]-.45) if link_n else t1+.3                       # com próximo falante colado: segura até começar a ir pra ele
        if tn<t0-.5: break
        if tn<end or (link_n and tn<nxt[0]-.1 and False):
            wt=1.0 if link_p else sm((tn-(t0-.5))/.3)
            if link_n and tn>=end-.0: pass
            if not link_n and tn>t1: wt=sm(1-(tn-t1)/.3)
            return w,w,0.0,wt
        if link_n and tn<nxt[0]-.1:
            return w,nxt[2],sm((tn-end)/.35),1.0
    return None,None,0.0,0.0
_CWT={}
def _fix_caps(cp):
    cp=sorted(cp,key=lambda c:c[0]); out=[]
    for i,(a,b,x,y,w) in enumerate(cp):
        ends=[c_['s']+c_['dur'] for c_ in warp.CL2 if c_['who']==w and c_['s']-.05<=a<=c_['s']+c_['dur']]
        if ends: b=min(b,max(ends)+.3)
        if i+1<len(cp): b=min(b,cp[i+1][0]-.02) if cp[i+1][0]>a else b
        out.append((a,b,x,y,w))
    return out
CAP=_fix_caps(CAP)
def _cap_words(c):
    """tempos (início) de cada palavra da legenda, alinhados às palavras transcritas da fala"""
    k=(c[0],c[3])
    if k in _CWT: return _CWT[k]
    toks=c[3].split(); who=c[4]
    warp._vis_load()
    ws=[(a,b) for w,a,b,seq in warp._VW if w==who and c[0]-.15<=a<=c[1]+.15]
    n=len(toks); m=len(ws)
    if m==0: st=[c[0]+(c[1]-c[0])*i/max(1,n) for i in range(n)]
    else: st=[ws[min(m-1,int(i*m/n))][0] for i in range(n)]
    _CWT[k]=st; return st
CHAP=[(warp.O13(a),warp.O13(b),t_,c_) for a,b,t_,c_ in [(28.9,33.0,'TESTE 1 · FREDDY',(255,170,60)),(33.2,37.3,'TESTE 2 · BONNIE',(170,130,255)),(37.6,40.4,'TESTE 3 · FOXY',(255,90,70)),(40.6,47.0,'TESTE 4 · CHICA',(255,225,70))]]
def chapter(out,t):
    """faixa de capítulo (para a história ficar fácil de entender): quem está sendo testado agora"""
    c=next((c for c in CHAP if c[0]<=t<c[1]),None)
    if not c: return
    t0,t1,txt,col=c; txt=txt.replace('·','-'); m=_mask(txt,1); ps=4; tw=m.shape[1]*ps; th=m.shape[0]*ps
    k=min(1,(t-t0)/.2,(t1-t)/.2); k=max(0,k)
    L=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(L); cx=540; yt=312; pad=18
    d.rectangle([cx-tw//2-pad,yt,cx+tw//2+pad,yt+th+2*pad],fill=(14,9,22,215)); d.rectangle([cx-tw//2-pad,yt,cx+tw//2+pad,yt+4],fill=(*col,255)); d.rectangle([cx-tw//2-pad,yt+th+2*pad-4,cx+tw//2+pad,yt+th+2*pad],fill=(*col,255))
    tm=Image.fromarray((m*255).astype('uint8'),'L').resize((tw,th),Image.NEAREST); L.paste((0,0,0,255),(cx-tw//2+3,yt+pad+3),tm); L.paste((*col,255),(cx-tw//2,yt+pad),tm)
    L.putalpha(L.getchannel('A').point(lambda v:int(v*k))); out.alpha_composite(L)

def _capmask(txt,tx):
    """celula de 12 linhas para as legendas (correcao 16): til = 2 linhas + 1 linha vazia ate a letra; cedilha = 2 linhas abaixo da base"""
    base=_mask(tx,1); w=base.shape[1]; m=np.zeros((12,w),dtype=base.dtype)
    m[0:2]=base[0:2]; m[3:10]=base[2:9]
    TIL=("#.##.","  ".strip()) if False else None
    for i,ch in enumerate(txt):
        xs=(_mask(tx[:i],1).shape[1]+(1 if i else 0)) if i else 0
        if ch in 'ÃãÕõ':
            for x_,v in enumerate(".##.#"): m[0,xs+x_]=1 if v=='#' else 0
            for x_,v in enumerate("#.##."): m[1,xs+x_]=1 if v=='#' else 0
        if ch in 'Çç':
            m[10,xs+2]=1; m[11,xs+1]=1; m[11,xs+2]=1
    return m
# ===== Etapa 6: legendas das 9 falas novas (mesmo estilo; ficam fora de CAP para nao mexer na camera/cortes) =====
NEWCAP=[(e_['s'],e_['s']+e_['dur']+.2,'',e_['text'],e_['who']) for e_ in warp.EXTRA]
NEWCAP=[(a,(min(b,51.10) if a<51 and b>51.10 else b),x,y,w) for a,b,x,y,w in NEWCAP]       # f5 sai quando a legenda do menino entra (51,10)
def caption(out,t):
    cs=[c for c in CAP if c[0]<=t<c[1]][:1]+[c for c in NEWCAP if c[0]<=t<c[1]]
    for i,c in enumerate(cs): _caption_one(out,t,c,1822 if i==0 else 1480)           # duas ao mesmo tempo (f2/f3): a segunda empilha em cima
def _caption_one(out,t,c,yb=1822):
    """legenda em pixel art com caixa escura (85%), letra grande (escala 5) e etiqueta colorida do falante"""
    t0,t1,_,txt,who=c; lab,tc=TAGC[who]; txt=txt.replace('…','...'); tx=txt.replace('Ç','C').replace('ç','c').replace('Ã','A').replace('ã','a').replace('Õ','O').replace('õ','o')
    m=_capmask(txt,tx); h0,w0=m.shape; ps=5 if w0*5<=980 else 4
    L=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(L)
    tw=w0*ps; th=h0*ps; padx=34; pady=22; cx=540; yt=yb-th-2*pady; xl=cx-tw//2-padx; xr=cx+tw//2+padx
    q=ps                                                                 # cantos "mordidos" em pixel
    for (a,b,c_,e_) in ((xl+q,yt,xr-q,yb),(xl,yt+q,xr,yb-q)): d.rectangle([a,b,c_,e_],fill=(14,9,22,217))
    d.rectangle([xl+q,yt,xr-q,yt+3],fill=(*tc,255)); d.rectangle([xl+q,yb-3,xr-q,yb],fill=(*tc,255)); d.rectangle([xl,yt+q,xl+3,yb-q],fill=(*tc,255)); d.rectangle([xr-3,yt+q,xr,yb-q],fill=(*tc,255))
    tm=Image.fromarray((m*255).astype('uint8'),'L').resize((tw,th),Image.NEAREST); tx0=cx-tw//2; ty0=yt+pady
    L.paste((0,0,0,255),(tx0+ps//2+1,ty0+ps//2+1),tm); L.paste((150,140,128,255),(tx0,ty0),tm)       # letras que ainda não foram ditas, apagadas
    st=_cap_words(c); toks=tx.split(); cur=max([i for i,a in enumerate(st) if a<=t+.02] or [0]); pos=0
    for i,wd in enumerate(toks):
        xs=_mask(tx[:pos],1).shape[1]+(1 if pos else 0) if pos else 0; xe=xs+_mask(wd,1).shape[1]
        if i<=cur:
            sub=Image.fromarray((m[:,xs:xe]*255).astype('uint8'),'L').resize(((xe-xs)*ps,th),Image.NEAREST)
            L.paste((255,214,64,255) if i==cur else (255,244,214,255),(tx0+xs*ps,ty0),sub)
        pos+=len(wd)+1
    wl=_mask(lab,1).shape[1]*3+34; lm=Image.fromarray((_mask(lab,1)*255).astype('uint8'),'L'); lm=lm.resize((lm.width*3,lm.height*3),Image.NEAREST)
    ty_=yt-lm.height-18
    d.rectangle([cx-wl//2,ty_,cx+wl//2,ty_+lm.height+12],fill=(14,9,22,235)); d.rectangle([cx-wl//2+3,ty_+3,cx+wl//2-3,ty_+lm.height+9],fill=(*tc,255))
    L.paste((14,9,22,255),(cx-lm.width//2,ty_+6),lm)
    k=cl((t-t0)/.10); L.putalpha(L.getchannel('A').point(lambda v:int(v*k))); out.alpha_composite(L)
