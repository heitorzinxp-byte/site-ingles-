import sys,os,json,math,random,subprocess,wave
FN='/tmp/claude-0/s/519464560504/scratchpad/fn7'; P2='/tmp/claude-0/s/519464560504/scratchpad/p2n'
sys.path.insert(0,FN); os.chdir(FN)
from s1 import *
import warp, r1, a2, unicodedata
import bibfix as _bf
_spr0=r1.spr; _bfc={}
def _spr_bib(who,*a,**kw):
    sp=_spr0(who,*a,**kw)
    if who!='chica': return sp
    k=(tuple(sorted((x,str(y)) for x,y in kw.items())),sp.tobytes()[:0],sp.size,hash(sp.tobytes()))
    if k not in _bfc:
        kr={x:y for x,y in kw.items() if x!='arm'}; _bfc[k]=_bf.fix(sp,_spr0(who,*a,**kr))
    return _bfc[k].copy()
r1.spr=_spr_bib
from r1b import stat,flash
FPS=30
LINES=json.load(open(P2+'/lines2.json'))
TEXT={1:"Último teste. Vocês vão atender juntos um único pedido.",2:"Se uma criança chorar… todos perdem.",3:"Tranquilo. Comigo no comando, ninguém chora.",4:"Eu entrego tão rápido que a criança nem dá tempo de chorar.",5:"Eu toco tão bem que ela vai chorar de emoção!",6:"…Isso não é o objetivo.",7:"Pedido da mesa cinco: pizza de aniversário, extra queijo, sem cebola, dois refrigerantes e uma música curta.",8:"Bonnie, música baixa e curta!",9:"Relaxa, é só o solo de abertura!",10:"SAI DAQUI! Ela nem assou!",11:"Entrega expressa não espera!",12:"Um verdadeiro líder não precisa de ajuda.",13:"Tá sim, gerente.",14:"Foxy, leva andando. Andando!",15:"É aqui!!",16:"Eu estava só testando a velocidade da pista.",17:"Você quase matou o aniversariante de susto!",18:"",19:"É artístico!",20:"CHEGA! Vocês querem ganhar ou querem zerar o placar de novo?!",21:"Bonnie… música baixa e só o refrão. Foxy… anda. Se correr, eu te transformo em nugget. Freddy… segura os refrigerantes com as duas mãos e fica quieto. Eu levo a pizza.",22:"Desde quando você—",23:"Desde agora.",24:"Resultado final…",25:"A vencedora é… Chica.",26:"Espera… a galinha?",27:"Ela nem correu uma vez sequer!",28:"Eu toquei! Eu senti a música na alma!",29:"Chica foi a única que impediu o choro, organizou os desastres e ainda salvou a pizza no ar. Isso se chama competência.",30:"Mas eu sou o gerente!",31:"Exato. E o gerente ficou só segurando refrigerante.",32:"Então é oficial… a Chica ganhou porque a gente é um desastre andando.",33:"Desastre com trilha sonora!",34:"Podem continuar brigando. Eu vou comer pizza.",35:"E aí… Chica mereceu ou a gente foi roubado?"}
GAP=.07; XGAP={2:.2,7:.15,17:.15,19:.15,20:.25,21:.2,23:.2,24:.4,25:.55,29:.1,31:.15,34:.15}
OFF=.4
t=.12+OFF
for L in LINES:
    L['t0']=round(t,3); L['t1']=round(t+L['dur'],3); t=L['t1']+GAP+XGAP.get(L['n'],0)
TEND=round(LINES[-1]['t1']+1.2,2)
# ---------- vozes/visemas/legendas no sistema da Parte 1
def _seq(w):
    s=''.join(ch for ch in unicodedata.normalize('NFD',w.lower()) if ch.isalpha() and unicodedata.category(ch)!='Mn'); seq=[]; last='e'
    for ch in s:
        if ch in 'aeiou': last=ch; seq.append(ch)
        elif ch in 'mbp': seq.append('m')
        elif ch in 'fv': seq.append('f')
        else: seq.append('c'+last)
    return seq
VW=[]; CAPL=[]; CLIPS=[]
import numpy as np
SR=44100
for L in LINES:
    x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',L['wav'],'-f','f32le','-ac','1','-ar',str(SR),'-']),dtype='<f4').copy(); L['x']=x
    if L['n']!=18: CLIPS.append((x,L['t0'],L['who']))
    txt=TEXT[L['n']]
    if not txt: continue
    ws=L['words']; toks=txt.replace('—',' ').replace('…',' ').split(); M=len(ws); N=len(toks); a0=ws[0][1]; b0=ws[-1][2]
    for i,tk in enumerate(toks):
        a=a0+(b0-a0)*i/N; b=a0+(b0-a0)*(i+1)/N; VW.append((L['who'],L['t0']+a,L['t0']+b,_seq(tk)))
    # legendas em blocos curtos
    chunks=[]; cur=[]
    for tk in txt.split():
        if L['n']==25 and tk.startswith('Chica') and cur: chunks.append(cur); cur=[]
        cur.append(tk)
        if (len(' '.join(cur))>=16 and tk[-1] in '.!?…—,') or len(' '.join(cur))>=30: chunks.append(cur); cur=[]
    if cur: chunks.append(cur)
    k=0; allt=txt.split()
    for ci,ch in enumerate(chunks):
        ia=int(k*M/len(allt)); k+=len(ch); ib=min(M,max(ia+1,int(math.ceil(k*M/len(allt)))))
        s=L['t0']+(0 if ci==0 else ws[ia][1]); e=L['t0']+(L['dur'] if ci==len(chunks)-1 else ws[ib-1][2])+.12
        CAPL.append((s,e,'',' '.join(ch),L['who']))
for i in range(len(CAPL)-1):
    if CAPL[i][1]>CAPL[i+1][0]-.02: CAPL[i]=(CAPL[i][0],CAPL[i+1][0]-.02)+CAPL[i][2:]
warp._cache.clear(); warp.clips=lambda:CLIPS; warp.EXTRA=[]; warp._VW[:]=VW; warp.EXPR=[
 # Golden: desconfiado, raiva, feliz, surpresa, malicioso
 ('G',0.5,4.1,'desconfiado'),('G',4.3,7.7,'raiva'),('G',19.2,25.8,'feliz'),('G',76.1,78.0,'surpresa'),('G',78.7,81.8,'malicioso'),('G',89.8,97.5,'feliz'),('G',99.5,103.0,'malicioso'),
 # Freddy: feliz, malicioso, surpresa, raiva, vergonha
 ('F',8.0,11.1,'feliz'),('F',34.7,37.4,'malicioso'),('F',68.2,71.4,'vergonha'),('F',73.4,74.7,'surpresa'),('F',82.6,84.4,'raiva'),('F',97.9,99.3,'raiva'),('F',99.6,103.0,'vergonha'),
 # Bonnie: feliz, malicioso, surpresa, desconfiado, triste
 ('B',14.4,16.8,'feliz'),('B',26.2,28.4,'surpresa'),('B',28.7,30.6,'malicioso'),('B',30.9,32.7,'surpresa'),('B',48.6,56.1,'feliz'),('B',60.6,65.0,'desconfiado'),('B',86.7,89.5,'triste'),('B',108.7,110.6,'malicioso'),
 # Chica: desconfiado, raiva, surpresa, malicioso, feliz
 ('C',17.0,18.9,'desconfiado'),('C',26.2,28.4,'raiva'),('C',30.9,32.7,'raiva'),('C',39.0,41.3,'raiva'),('C',45.6,48.2,'surpresa'),('C',56.5,60.0,'raiva'),('C',60.6,73.0,'desconfiado'),('C',74.9,75.8,'malicioso'),('C',89.2,97.5,'feliz'),('C',110.9,114.0,'feliz'),
 # Foxy: malicioso, feliz, vergonha, desconfiado, triste
 ('X',11.3,14.1,'malicioso'),('X',37.7,38.7,'feliz'),('X',42.4,45.3,'vergonha'),('X',84.6,86.4,'desconfiado'),('X',103.4,108.4,'triste'),('X',114.3,119.3,'malicioso'),
 # menino
 ('M',41.4,42.3,'surpresa'),('M',45.0,48.4,'medo')]
def VISF2(who,t):
    lv=warp.JAWF(who,t)
    if lv is None: return None
    for w,a,b,seq in warp._VW:
        if w==who and a-.03<=t<=b+.03:
            k=min(len(seq)-1,max(0,int((t-a)/max(.05,b-a)*len(seq)))); sh=seq[k]
            if sh=='m': return ('m',0)
            if sh=='f': return ('e',min(lv,1) if lv else 0)
            if sh[0]=='c': return (sh[1],max(0,min(lv,2)))
            return (sh,lv)
    return ('a',lv)
_V0=VISF2
def _rms(L,t):
    x=L['x']; i=int((t-L['t0'])*SR); a=max(0,i-int(.02*SR)); b=min(len(x),i+int(.02*SR))
    return float(np.sqrt(np.mean(x[a:b]**2))) if b>a else 0.0
def VISF2(who,t):
    r=_V0(who,t)
    for L in LINES:
        if L['who']==who and L['t0']<=t<=L['t1'] and L['n']!=18:
            e=_rms(L,t)
            if e<.012: return None                                  # silencio: boca fechada
            if r is None or (isinstance(r,tuple) and r[1]==0 and r[0]!='m'): return ('a',1)   # som: boca abre
            return r
    return r
_V1=VISF2
def VISF2(who,t):
    r=_V1(who,t)
    if r is None and who in ('F','B','G'): return ('m',0)      # boca fechada de verdade (labios), sem os dentes do sprite
    if isinstance(r,tuple) and who in ('F','B','G') and r[1]<=0: return ('m',0)
    return r
r1.VISF=VISF2; a2.VISF=VISF2; r1.CAP=CAPL; r1._SEG=None; r1._CWT.clear(); r1.NEWCAP=[]
# ---------- cena (estagio 1: fila no salao, camera no falante)
POSX={'F':38,'B':84,'G':132,'C':190,'X':242}
KEY={'F':'freddy','B':'bonnie','C':'chica','X':'foxy'}
rs=random.Random(7); CONF=[(rs.uniform(0,270),rs.uniform(0,480),rs.uniform(14,34),rs.choice([(240,90,120),(250,210,60),(80,190,250),(90,220,120)])) for _ in range(46)]
def confetti(im,t):
    d=ImageDraw.Draw(im)
    for x,y0,v,c in CONF: d.rectangle([int(x+math.sin(t*2+y0)*4),int((y0+t*v)%480),int(x+math.sin(t*2+y0)*4)+1,int((y0+t*v)%480)+1],fill=c)
SIPS=(34.5,37.3); BELLY=(68.0,71.5); FLASH=(102.5,103.5)

# ---------------- etapa 5: entrega, susto, final ----------------
CUTS=[(49.5,50.0),(50.9,51.4),(52.6,53.1),(54.2,54.7),(55.8,56.3)]; PLC=(113.25,114.25); TROF=(104.0,107.0); BITE=(110.9,113.2); DING=113.7
def in_cut(t): return any(a<=t<b for a,b in CUTS)
def fox_state(t):
    """(x, flip, step, lean, dash, tray_on) do Foxy na entrega"""
    if t<41.43: return 44,False,0,0,False,True
    if t<41.95: u=(t-41.43)/.52; return int(44+300*u*u*(3-2*u)),False,int(t*16)%2,3,True,True
    if t<42.50: u=(t-41.95)/.55; return int(344-190*(1-(1-u)**2)),True,int(t*16)%2,3,True,True
    if t<42.75: return 154,True,0,-3,False,True
    return 154,False,0,0,False,False
def pizza_top(im,x,y,k,spin=0.0):
    d=ImageDraw.Draw(im); ry=max(1.5,5*abs(math.cos(spin)))*k; rx=14*k
    d.ellipse([x-rx,y-ry,x+rx,y+ry],fill=(236,170,84),outline=(150,90,30),width=max(1,KK)); d.ellipse([x-rx*.78,y-ry*.78,x+rx*.78,y+ry*.78],fill=(250,206,70))
    for ox in (-.45,0,.45): d.ellipse([x+ox*rx-2*k,y-ry*.3-1.5*k,x+ox*rx+2*k,y-ry*.3+1.5*k],fill=(196,48,40))
def tray(im,x,y,k):
    d=ImageDraw.Draw(im); d.ellipse([x-17*k,y-3*k,x+17*k,y+3*k],fill=(200,204,214),outline=(100,104,120),width=max(1,KK)); d.ellipse([x-12*k,y-2*k,x+12*k,y+1.5*k],fill=(228,232,240))
def trophy_hold(im,x,y,k):
    d=ImageDraw.Draw(im); d.rectangle([x-34*k,y-2*k,x+34*k,y+2*k],fill=(214,170,40),outline=(120,86,10),width=max(1,KK))
    d.polygon([(x-11*k,y-24*k),(x+11*k,y-24*k),(x+8*k,y-10*k),(x-8*k,y-10*k)],fill=(250,206,70),outline=(150,106,10)); d.rectangle([x-3*k,y-10*k,x+3*k,y-2*k],fill=(214,170,40)); d.rectangle([x-9*k,y-4*k,x+9*k,y-1*k],fill=(214,170,40))
    d.arc([x-18*k,y-24*k,x-8*k,y-12*k],90,270,fill=(214,170,40),width=KK); d.arc([x+8*k,y-24*k,x+18*k,y-12*k],270,90,fill=(214,170,40),width=KK)
def medidor(out,t):
    if not (48.5<=t<56.5): return
    lv=2 if t<50.2 else (3 if t<53.0 else 4); col=[(80,200,100)]*2+[(240,210,60)]+[(240,140,40)]*2
    d=ImageDraw.Draw(out,'RGBA'); d.rectangle([40,70,520,170],fill=(10,6,16,230),outline=(244,220,120,255),width=4); d.text((280,92),'MEDIDOR DE SUSTO',font=TAGF,fill=(255,255,255,255),anchor='mm')
    for i in range(5):
        on=i<lv; c=(80,200,100) if i<2 else ((240,210,60) if i==2 else (240,140,40))
        if i==lv-1 and int(t*6)%2: c=tuple(min(255,v+40) for v in c)
        d.rectangle([56+i*90,114,56+i*90+80,150],fill=c+(255,) if on else (50,44,60,255),outline=(0,0,0,255),width=3)
def placar_cut(out,t):
    im=base('sal'); val=1 if t>=DING else 0; placar(im,val,flash=1 if DING<=t<DING+.2 else 0)
    u=min(1,(t-PLC[0])/.15); z=2.4-.4*u; return vw(im,z,70,127).convert('RGBA')

EXC={5,9,10,19,20,28,30,33}
PH={'F':0.3,'B':1.7,'C':2.9,'X':4.1,'G':5.3}
def who_speaking(t):
    for L in LINES:
        if L['t0']-.05<=t<=L['t1']+.1: return L
    return None
def pose(w,t,cur):
    """animacao de corpo: parados respiram e balancam de leve; quem fala se inclina, balanca a cabeca e gesticula no ritmo"""
    ph=PH[w]; a=dict(tilt=int(round(1.4*math.sin(t*1.1+ph))))
    if w=='X': a['hook']=0
    if cur is not None and cur['who']==w:
        e=min(1.0,warp.amp(w,t) or 0); lt=t-cur['t0']; a['tilt']=int(round(3*math.sin(t*4.3+ph)*(.4+e)))
        if w=='X': a.update(lean=int(round(3*e)),hook=(0 if (int(lt*1.6)%3==1 and cur['dur']>1.6) else 1))
        else:
            a['lean']=int(round(3*e)); g=lt/.85
            if cur['dur']>1.3 and g>.6 and (g%1.0)<.55: a['arm']=2 if cur['n'] in EXC else 1
    return a
def shadow(im,x,fy,rx=26,K=1):
    x*=K; fy*=K; rx*=K
    L=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(L)
    d.ellipse([x-rx-6*K,fy-5*K,x+rx+6*K,fy+6*K],fill=(0,0,0,90)); d.ellipse([x-rx,fy-4*K,x+rx,fy+4*K],fill=(0,0,0,150)); d.ellipse([x-rx+8*K,fy-3*K,x+rx-8*K,fy+2*K],fill=(0,0,0,130))
    im.alpha_composite(L)
SC=[(1,2,'sal','FBCXG'),(3,6,'cam3','FBCX'),(7,7,'sal','FBCXG'),(8,11,'cam2','CX'),(12,13,'cam3','F'),(14,17,'sal','CX'),(18,19,'cam2','B'),(20,23,'cam2','FBCX'),(24,99,'sal','FBCXG')]
_BASE={}
def fix_sal(im):
    im=im.copy(); a=np.array(im.convert('RGB')).astype(int)
    for (dx,sx,w) in ((0,52,50),(224,172,46)):                      # tira as cadeiras da frente (parecia que Foxy/Freddy pisavam nelas)
        im.paste(im.crop((sx,372,sx+w,476)),(dx,372))
    for x0,x1 in ((13,23),(254,264)):                              # barbante do balao: so ate o encosto da cadeira (y<=262)
        for y in range(262,318):
            for x in range(x0,x1):
                if a[y,x].sum()>330: im.putpixel((x,y),im.getpixel((x1+3 if x0<100 else x0-3,y)))
    return im
import dining_df, kids
def sal2():
    im=dining_df.dining(cam=True).copy(); d=ImageDraw.Draw(im)
    d.rectangle([128,90,246,110],fill=(30,24,42)); d.rectangle([128,90,246,110],outline=(90,70,110))
    for i,c in enumerate(((240,90,120),(250,210,60),(80,190,250),(90,220,120),(240,90,120),(250,210,60))): d.rectangle([132+i*18,93,144+i*18,97],fill=c)
    pxtext(im,"FESTA!",187,103,1,(250,240,200))
    ex=im.getpixel((170,135)); d.rectangle([178,112,216,128],fill=ex); pxtext(im,"SAÍDA",197,120,1,(90,255,120))
    return im
def cam4_pt():
    im=cam4_base().copy(); d=ImageDraw.Draw(im); d.rectangle([100,218,170,231],fill=(6,4,10,255)); pxtext(im,"SAÍDA",135,226,1,(80,255,120)); return im
def base(k):
    if k not in _BASE:
        _BASE[k]={'sal':sal2,'cam2':cam2_base,'cam3':cam3_base,'cam4':cam4_pt}[k]()

    return _BASE[k].copy()
def scene_at(t):
    cur=None
    for L in LINES:
        if L['t0']-.2<=t: cur=L
        else: break
    n=cur['n'] if cur else 1
    for a,b,k,c in SC:
        if a<=n<=b: return k,c,cur
KK=3
HATS=[(200,50,50),(60,110,200),(230,200,70),(70,160,90),(150,80,180),(235,140,60),(230,230,230),(40,40,60)]
SKIN=[(236,190,150),(200,150,110),(150,100,70),(240,205,170)]
def crowd(im,t,y0=400,rows=3,seed=3):
    r=random.Random(seed); d=ImageDraw.Draw(im)
    for rw in range(rows):
        y=y0+rw*26; n=11
        for i in range(n):
            x=int((i+.5)*W/n+(rw%2)*9+r.randint(-3,3)); h=HATS[r.randrange(len(HATS))]; sk=SKIN[r.randrange(4)]
            by=y+int(2*math.sin(t*5+i*1.7+rw)); rx=13
            d.ellipse([x-rx-3,by+10,x-rx+3,by+20],fill=sk); d.ellipse([x+rx-3,by+10,x+rx+3,by+20],fill=sk); d.ellipse([x-rx+1,by+14,x+rx-1,by+36],fill=sk)
            d.ellipse([x-rx,by,x+rx,by+30],fill=tuple(int(c*.55) for c in h)); d.ellipse([x-rx+1,by+1,x+rx-1,by+22],fill=h)
            d.rectangle([x-4,by-1,x+4,by+3],fill=tuple(min(255,c+40) for c in h)) if i%3==0 else None
            d.ellipse([x-9,by+16,x+9,by+34],fill=sk) if rw==0 and False else None
def placar(im,val,flash=0):
    board2(im,5.0)
    if val:
        x0,y0,x1,y1=14,88,126,166; d=ImageDraw.Draw(im); d.rectangle([x0+2,y0+26,x1-2,y1-2],fill=(20,60,40))
        pxtext(im,str(val),(x0+x1)//2,y0+26+((y1-y0-30)//2)+2,5,(255,235,120) if not flash else (255,255,255),out=(40,10,10))
KX=232
def scene_at(t):
    if t<OFF: return 'stage','FBCXG',None
    if FLASH[0]<=t<FLASH[1]: return 'cam3','F',None
    if in_cut(t): return 'sal','',None
    cur=None
    for L in LINES:
        if L['t0']-.2<=t: cur=L
        else: break
    n=cur['n'] if cur else 1
    for a,b,k,c in SC:
        if a<=n<=b: return k,c,cur
PREV=[Image.open(f'{P2}/pt1_{x}.png').convert('RGB') for x in (36,44,'p3')] if False else None
KIDS=[(100,'M',0,1),(135,'M',1,4),(170,'M',2,5),(32,'L',3,0),(60,'L',4,2),(208,'R',5,3),(240,'R',2,1)]
RIM={'M':(135,262,66,15),'L':(46,236,36,8),'R':(224,236,36,8)}
def kid_mood(i,t):
    if i==1 and 41.43<=t<42.28: return 'shout','up1'
    if in_cut(t): return 'scare','ears'
    if 48.5<=t<57.2: return 'scare','ears' if (int(t*2)+i)%3==0 else 'down'
    if 41.4<=t<45.2: return 'scare','down'
    if t<8 or t>=76: 
        ar='cheer' if (78.4<=t<82.5 or 111<=t<114.5 or t>=117.5) and (i+int(t*3))%4!=0 else 'down'
        return 'happy',ar
    return 'smile','down'
import kids2
KID2=[((0,0,False)),((1,1,False)),((2,2,False)),((3,3,True)),((1,4,True)),((0,3,True)),((2,1,False))]
def kids_draw(im,t,only=None):
    for i,(kx,tb,var,off) in enumerate(KIDS):
        if only is not None and i not in only: continue
        cx,cy,w,h=RIM[tb]; rim=cy-h*math.sqrt(max(0,1-((kx-cx)/w)**2))+1
        mood,arms=kid_mood(i,t); bl=((t*1.0+off*.7)%(2.3+.5*off))<.13
        sp=kids2.sprite(KID2[i%len(KID2)],mood,bl,arms); u=(.8 if tb=='M' else .55)*KK
        vis=sp.crop((0,0,56,65)); vis=vis.resize((int(56*u),int(65*u)),Image.NEAREST)
        ox=int(kx*KK-vis.width/2); oy=int(rim*KK+3*u-vis.height)
        # nada passa por cima do tampo da mesa: esconde o que cai dentro da elipse do tampo e abaixo dela
        yy,xx=np.mgrid[0:vis.height,0:vis.width]; wx=(xx+ox)/KK; wy=(yy+oy)/KK
        hid=((((wx-cx)/w)**2+((wy-cy)/h)**2)<1)|((abs(wx-cx)<=w)&(wy>=cy))
        A=np.array(vis); A[hid,3]=0; vis=Image.fromarray(A)
        im.alpha_composite(vis,(ox,oy))

# ---------------- etapa 4: cozinha, copos, guitarra ----------------
def cup_img():
    c=Image.new('RGBA',(12,22),(0,0,0,0)); d=ImageDraw.Draw(c)
    d.line([6,0,9,4],fill=(255,255,255,255)); d.line([6,0,6,6],fill=(255,255,255,255))                   # canudo
    d.polygon([(1,6),(10,6),(9,19),(2,19)],fill=(222,56,56,255),outline=(110,20,20,255)); d.rectangle([1,5,10,6],fill=(250,240,240,255))
    d.rectangle([3,10,8,14],fill=(250,250,250,255)); d.line([2,17,9,17],fill=(150,30,30,255))
    return c
_CUP=None
def put_cup(sp,cx,cy,ang):
    global _CUP
    if _CUP is None: _CUP=cup_img()
    c=_CUP.rotate(ang,expand=True,resample=Image.NEAREST,center=(6,19)); 
    sp.alpha_composite(c,(int(cx-c.width/2+ (c.width-12)*0),int(cy-17-(c.height-22)/2)))
def freddy_cups_up(t,amp=10,f=7.0):
    sp=spr('freddy',arm=1).copy(); a=amp*math.sin(t*f); put_cup(sp,18,72,a); put_cup(sp,122,72,-a); return sp
def freddy_belly(t):
    """bracos do proprio sprite (sem microfone) girados no ombro: as maos levam os copos para a frente da barriga"""
    import armrig
    body=spr('freddy',arm=0,mic=False).copy()
    L=[(37,81),(47,84),(47,91),(42,102),(40,108),(41,120),(46,123),(46,139),(23,139),(23,104),(27,102)]
    arms=[]
    for side,poly,P,H in ((-1,L,(39,88),(34,127)),(1,[(140-x,y) for x,y in L],(101,88),(106,127))):
        a,body=armrig.cut(body,poly); th=(38+2*math.sin(t*6))*side   # gira a mao para o centro
        arms.append((armrig.move(a,P,P,th),P,H,th))
    for a,P,H,th in arms:
        body.alpha_composite(a)
        d=math.dist(P,H); r=math.radians(armrig.ang(P,H)+th)
        put_cup(body,P[0]+d*math.cos(r),P[1]+d*math.sin(r)+1,th*.1)
    return body
def kitchen_back(im,t):
    d=ImageDraw.Draw(im); d.rectangle([196,262,268,352],fill=(60,62,72),outline=(26,26,34)); d.rectangle([200,266,264,280],fill=(86,88,100))
    for i in range(4): d.ellipse([206+i*14,269,214+i*14,277],fill=(40,40,48),outline=(20,20,26))
    on=int(t*15)%2==0; d.rectangle([204,288,260,340],fill=(24,22,26),outline=(18,16,20)); d.rectangle([208,292,256,336],fill=(255,150,40) if on else (255,200,70))
    for fx in (214,228,242): d.polygon([(fx,336),(fx+6,318),(fx+12,336)],fill=(255,90,20) if on else (255,130,30))
    d.ellipse([220,318,246,328],fill=(236,170,84),outline=(150,90,30)); d.ellipse([224,320,242,326],fill=(250,210,70))   # pizza no forno
    d.rectangle([204,288,260,290],fill=(14,12,16)); d.rectangle([206,342,258,346],fill=(110,112,124))
def kitchen_front(im,t,cx):
    K=KK
    def R(x0,y0,x1,y1,col,ol=None): ImageDraw.Draw(im).rectangle([int(x0*K),int(y0*K),int(x1*K),int(y1*K)],fill=col,outline=ol)
    R(0,358,W,H,(112,70,38),(60,34,16))
    for x in range(0,W,45): R(x+2,364,x+42,428,(130,84,46),(70,40,20)); R(x+19,372,x+25,376,(214,180,90))
    R(0,346,W,358,(188,132,80),(96,58,28)); R(0,346,W,349,(226,176,112))
    d=ImageDraw.Draw(im)
    px,py=int(cx*K),int(349*K)                                                            # pizza na bancada
    d.ellipse([px-16*K,py-6*K,px+16*K,py+4*K],fill=(236,170,84),outline=(150,90,30),width=K); d.ellipse([px-12*K,py-5*K,px+12*K,py+2*K],fill=(250,206,70))
    for ox,oy in ((-6,-2),(2,-3),(7,0),(-1,0),(-9,0)): d.ellipse([px+(ox-2)*K,py+(oy-1)*K,px+(ox+2)*K,py+(oy+1)*K],fill=(196,48,40))

def world(t):
    k,cast,cur=scene_at(t); im=base('cam2' if k=='stage' else k); n=cur['n'] if cur else 0
    if k=='sal':
        placar(im,1 if t>=DING else 0,.3>t-DING>=0); confetti(im,t)
        for kx,kv in ((24,0),(246,1)):                         # criancas na mesa cinco
            pass
    if k=='cam3': placar(im,1 if t>=DING else 0)
    kit=(k=='cam2' and 8<=n<=11)
    if kit: kitchen_back(im,t)
    im=im.resize((W*KK,H*KK),Image.NEAREST)
    cast=list(cast)
    if cur and cur['who'] in 'FBCXG' and cur['who'] not in cast: cast.append(cur['who'])
    if k=='sal':
        pos=POSX
        if cur and cur['who']=='X' and cur['t0']-.2<=t: pos={'F':20,'B':66,'G':112,'C':158,'X':204}      # Foxy fala: sai da borda e fica no centro do enquadramento
    elif k=='stage': pos={'G':40,'X':110,'F':150,'B':190,'C':232}
    else:
        m=len(cast); xs=[135] if m==1 else [135+int((i-(m-1)/2)*(190/(m-1))) for i in range(m)]
        pos={w:xs[i] for i,w in enumerate(cast)}
    if k=='sal': kids_draw(im,t)
    kid_on=(k=='cam4' and n>=15)
    if k=='cam4' and n==14: pos['X']=48; pos['C']=135
    fxs=None
    if k=='sal' and 14<=n<=17: fxs=anim39.fox(t); pos={'C':205,'X':fxs['x'],'M':135}
    if kit: pos.update({'B':26,'C':86,'X':158})
    if k=='cam2' and n in (18,19): pos['B']=135
    
    if kid_on:
        pos['X']=48; pos['M']=KX; pos['C']=135
    global _CP; _CP=pos
    if t>=OFF:                                                 # regra 3: nada pela metade - quem so aparece como pedaco na borda do quadro some
        sw,sz,_=shot(t); scx=pos.get(sw,135); half=W/(2*sz)
        if sz>=1.6: cast=[c for c in cast if c==sw or min(pos[c]+50,scx+half)-max(pos[c]-50,scx-half)>=55 or min(pos[c]+50,scx+half)-max(pos[c]-50,scx-half)<=0]
    solo_on=(48.5<=t<55.0 and 'B' in cast)
    if solo_on: anim39.stage(im,KK,t)
    for w in cast: shadow(im,pos[w],FY-1,26 if w!='G' else 28,KK)
    for w in sorted(cast,key=lambda c:(c!='X',c)):
        if w=='G': continue
        a=pose(w,t,cur); xo=(round(math.sin(t*5+PH[w])) if (cur and cur['who']==w) else 0); ex={}
        if w=='C' and n==17: a['arm']=1
        if w=='B' and n in (8,9,18,19): a['arm']=1; a['tilt']=int(round(2.5*math.sin(t*9)))
        if kit and w=='C': a['arm']=2 if 33.1<=t<33.9 else 1
        if kit and w=='X' and t>=32.4: ex['flip']=True; a['hook']=2; xo+=-int(10*max(0,min(1,(t-33.2)/.25))) if t>=33.2 else 0
        if w=='F' and (n in (12,13) or SIPS[0]<=t<SIPS[1] or FLASH[0]<=t<FLASH[1]): a['arm']=0; ex['_sp']=freddy_cups_up(t,14 if t>=FLASH[0] else 9)
        if w=='F' and BELLY[0]<=t<BELLY[1]: a['arm']=0; ex['_sp']=freddy_belly(t)
        foot=FY
        if fxs and w=='X':
            ex.update(flip=fxs['flip'],sq=fxs['sq']); a['step']=fxs['step']; a['lean']=fxs['lean']; a['hook']=1 if fxs['run'] else 0; foot=FY-fxs['hop']
            sg=-1 if fxs['flip'] else 1
            anim39.dust(im,44-6,FY-2,KK,t-41.43,1); anim39.dust(im,150+sg*-18,FY-2,KK,t-42.50,2)
            if fxs['run']:
                anim39.speed(im,pos['X'],FY,KK,sg,t)
                for j,al in ((2,55),(1,110)):
                    g=anim39.fox(t-j*.045); draw(im,'foxy',g['x']*KK,(FY-g['hop'])*KK,S0*KK,alpha=al,flip=g['flip'],sq=g['sq'],_sp=foxy_hold(t-j*.045,g)[0])
                for j in range(3): anim39.dust(im,pos['X']-sg*(26+22*j),FY-2,KK,.06+.11*j,int(t*12)+j)
        if w=='C' and TROF[0]<=t<TROF[1]: a['arm']=1
        if w=='C' and BITE[0]<=t<BITE[1]: a['arm']=1
        if w=='C' and fxs and 43.3<=t<44.5: a['lean']=2
        if w=='C' and fxs and 43.45<=t<44.2: ex['sq']=1-.10*math.sin((t-43.45)/.75*math.pi*2)*max(0,1-(t-43.45)/.75); foot=FY
        if solo_on and w=='B':
            sq,rot,hop,_,_=anim39.solo(t); a['tilt']=0; blay=Image.new('RGBA',im.size,(0,0,0,0))
            bonnie_solo(im,t,pos['B']); continue
        if fxs and w=='X' and t<43.9: ex['_sp']=foxy_hold(t,fxs)[0]
        draw(im,KEY[w],(pos[w]+xo)*KK,(foot if (fxs and w=='X') else FY)*KK,S0*KK,**a,**ex)
        if fxs and w=='X':
            sg=-1 if fxs['flip'] else 1; _,HD=foxy_hold(t,fxs)
            hx=pos['X']+sg*(HD[0]-70)*S0; hy=foot-(190-HD[1])*S0*fxs['sq']; tx=(hx+sg*3)*KK; ty=(hy-5)*KK; wob=math.sin(t*26)*(2.2 if fxs['run'] else .6)
            if fxs['tray']:
                tray(im,tx,ty,KK*.9)
                if t<42.55:
                    pizza_top(im,tx+wob*KK,ty-4*KK-abs(wob)*KK,KK*.8)
                    if not fxs['run']:
                        dd=ImageDraw.Draw(im,'RGBA')
                        for j in range(3):
                            ph=(t*1.3+j*.33)%1; sx=tx/KK-7+j*7+2*math.sin(t*6+j); sy=ty/KK-9-18*ph; dd.line([sx*KK,sy*KK,(sx+2*math.sin(t*5+j))*KK,(sy-6)*KK],fill=(255,255,255,int(150*(1-ph))),width=KK)
            if 42.55<=t<43.45:
                rx=pos['X']+sg*(foxy_hold(42.55,anim39.fox(42.55))[1][0]-70)*S0; ry=FY-(190-foxy_hold(42.55,anim39.fox(42.55))[1][1])*S0-9; bx0=rx
                for j,al in ((3,60),(2,110),(1,170),(0,255)):
                    u=max(0,(t-j*.04-42.55)/.9); px=bx0+(pos['C']-bx0)*u; py=ry+((FY-99)-ry)*u-150*4*u*(1-u)
                    L=Image.new('RGBA',(44*KK,44*KK),(0,0,0,0)); pizza_top(L,22*KK,22*KK,KK*(.8+.35*math.sin(u*math.pi)),spin=(t-j*.04)*22)
                    if al<255: L.putalpha(L.getchannel('A').point(lambda v:v*al//255))
                    im.alpha_composite(L,(int(px*KK-22*KK),int(py*KK-22*KK)))
        if w=='C' and fxs and 43.45<=t<44.4:
            pizza_top(im,pos['C']*KK,(FY-96+1.5*math.sin(t*24))*KK,KK*.7); anim39.burst(im,pos['C'],FY-96,KK,t-43.45,'NHAC!',order.FONT)
        if w=='C' and TROF[0]<=t<TROF[1]: trophy_hold(im,pos["C"]*KK,(FY-80)*KK,KK*.7)
        if w=='C' and BITE[0]<=t<BITE[1]:
            L=Image.new('RGBA',(60,60),(0,0,0,0)); (pizza_bitten if t>=111.9 else a2.__dict__.get('pizza_slice',None) or pizza_bitten)(L,30,28,1.0); L=L.resize((60*KK//2*2//2*1,60*KK//2*2//2*1),Image.NEAREST) if False else L.resize((int(60*KK*.9),int(60*KK*.9)),Image.NEAREST)
            im.alpha_composite(L,(int(pos['C']*KK-L.width/2),int((FY-96)*KK-L.height/2)))
    if 'G' in cast:
        ga=pose('G',t,cur); gk=dict(tilt=ga['tilt'],lean=ga.get('lean',0))
        if 'arm' in ga: gk['arm']=1 if (cur and cur['n'] in EXC) else 3
        gdraw(im,pos['G']*KK,FY*KK-int(round(2*S0*KK)),S0*KK,sit=False,**gk)
    if kid_on:
        shadow(im,KX,FY-1,20,KK); kidd(im,KX*KK,FY*KK,S0*KK*.9,0,flip=True)
    if n in (8,9,18,19) and 'B' in cast:                         # guitarra horizontal na frente do corpo: mao esquerda no braco, direita nas cordas, alca no ombro
        if solo_on:
            sq,rot,hop,ang,strum=anim39.solo(t); bx=pos['B']
            anim39.strumfx(im,bx+11,FY-64-hop,KK,t); anim39.notes(im,bx,FY-92-hop,KK,t)
        else:
            bx=pos['B']+ (round(math.sin(t*5+PH['B'])) if (cur and cur['who']=='B') else 0); jig=1.6*math.sin(t*(30*math.pi/4)*1.0)
            guitar(im,int((bx-5)*KK),int((FY-78+jig)*KK),-5,KK*1.0)
            d2=ImageDraw.Draw(im); d2.line([int((bx+25)*KK),int((FY-98)*KK),int((bx-17)*KK),int((FY-81)*KK)],fill=(96,56,26),width=max(2,KK)); d2.line([int((bx+25)*KK),int((FY-98)*KK),int((bx+17)*KK),int((FY-90)*KK)],fill=(96,56,26),width=max(2,KK))
    if kit: kitchen_front(im,t,pos['C'])
    if k=='sal' and 44.4<=t<56 and 14<=n<=20: pizza_top(im,135*KK,268*KK,KK*.8)
    if k=='stage':
        lay=Image.new('RGBA',(W,H),(0,0,0,0)); crowd(lay,t,y0=392,rows=3); im.alpha_composite(lay.resize((W*KK,H*KK),Image.NEAREST))
    if t<OFF: pass
    return im
PATZ=[2.35,1.75,2.9,1.95]
def shot(t):
    """(personagem em foco, z, tempo desde o corte) - cortes secos a cada ~1,7 s; imagem do proximo falante entra 0,2 s antes da voz"""
    cur=None
    for L in LINES:
        if L['t0']-.2<=t: cur=L
        else: break
    if FLASH[0]<=t<FLASH[1]: return 'F',2.0,t-FLASH[0]
    if in_cut(t): return 'K',2.4,t-[a for a,b in CUTS if a<=t<b][0]
    if TROF[0]<=t<TROF[1]: return 'C',1.9,t-TROF[0]
    if BITE[0]<=t<BITE[1]: return 'C',2.0,t-BITE[0]
    if 39.9<=t<45.0:
        if t<41.43: return 'W',1.35,t-39.9
        if t<42.0: return 'M',2.1,t-41.43
        if t<43.0: return 'W',1.35,t-42.0
        if t<43.9: return 'C',2.0,t-43.0
        return 'W',1.35,t-43.9
    if cur is None or t<OFF: return 'G',1.0,t
    n=cur['n']; w=cur['who']; lt=t-cur['t0']
    if n==1: return 'G',(1.0 if lt<2.2 else 2.3),(0 if lt<2.2 else lt-2.2)
    if n==15: return 'M',1.2,lt+.2
    if w=='M': w='C'
    cuts=[-.2]
    for wd,a,b in cur['words']:
        if a-cuts[-1]>=1.55 and cur['dur']-a>.7: cuts.append(a-.05)
    k=max(i for i,c in enumerate(cuts) if lt>=c); st=lt-cuts[k]
    if n==21:
        w2='C'
        for wd,a,b in cur['words']:
            if lt>=a-.08:
                tk=wd.lower()
                if tk.startswith('bonnie'): w2='B'
                elif tk.startswith('foxy'): w2='X'
                elif tk.startswith('freddy'): w2='F'
                elif tk.startswith('eu'): w2='C'
        return w2,PATZ[k%4],st
    return w,PATZ[(k+n)%4],st
def vwK(im,z,cx,cy):
    cw,ch=W/z,H/z; x0=min(max(cx-cw/2,0),W-cw); y0=min(max(cy-ch/2,0),H-ch)
    return im.crop((int(x0*KK),int(y0*KK),int((x0+cw)*KK),int((y0+ch)*KK))).resize((1080,1920),Image.LANCZOS if False else Image.NEAREST)
_lut=[min(255,int(255*((v/255)**.74)*1.07)) for v in range(256)]
from r1 import _mask
def _pt(L,txt,cy,col,ps):
    m=_mask(txt,1); tm=Image.fromarray((m*255).astype('uint8'),'L').resize((m.shape[1]*ps,m.shape[0]*ps),Image.NEAREST)
    x=540-tm.width//2; y=cy-tm.height//2; L.paste((0,0,0,255),(x+ps//2,y+ps//2),tm); L.paste(col,(x,y),tm)
def titlecard(out,t):
    if t>=OFF: return
    a=1.0; L=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(L); GL=(255,215,80,255); q=20
    bx0,by0,bx1,by1=60,330,1020,880
    for (a_,b_,c_,e_) in ((bx0+q,by0,bx1-q,by1),(bx0,by0+q,bx1,by1-q)): d.rectangle([a_,b_,c_,e_],fill=(10,6,16,236))
    d.rectangle([bx0+q,by0,bx1-q,by0+8],fill=GL); d.rectangle([bx0+q,by1-8,bx1-q,by1],fill=GL)
    _pt(L,"MELHOR FUNCIONÁRIO",430,(255,255,255,255),8); _pt(L,"PARTE 2",545,GL,9); _pt(L,"O DESAFIO FINAL",690,(255,255,255,255),9); _pt(L,"AGORA, SÓ UM VAI SOBRAR",800,(255,150,120,255),5)
    L.putalpha(L.getchannel('A').point(lambda v:int(v*a))); out.alpha_composite(L)
_PV={}
def prev(x):
    if x not in _PV: _PV[x]=Image.open(f'{P2}/pt1_{x}.png').convert('RGB').resize((378,672),Image.NEAREST)
    return _PV[x]
L29=[L for L in LINES if L['n']==29][0]; IN=[(L29['t0']+.35,L29['t0']+1.35,36),(L29['t0']+4.3,L29['t0']+5.3,'p3')]
def inset(out,t):
    for a,b,k in IN:
        if a<=t<b:
            u=min(1,(t-a)/.12); P=Image.open(f'{P2}/pt1_{k}.png').convert('RGB').resize((1080,1920),Image.NEAREST)
            fr=Image.new('RGBA',(1080,1920),(10,6,16,255)); fr.paste(P.resize((int(1000*(.94+.06*u)),int(1778*(.94+.06*u))),Image.NEAREST),(540-int(500*(.94+.06*u)),960-int(889*(.94+.06*u))))
            d=ImageDraw.Draw(fr); d.rectangle([40,70,360,150],fill=(244,240,226,255)); d.text((200,110),'PARTE 1',font=TAGF,fill=(60,40,30),anchor='mm')
            out.alpha_composite(fr)
def flashtint(out):
    a=np.array(out.convert('RGB')).astype(float); g=a.mean(axis=2,keepdims=True); a=(g*np.array([1.12,.98,.78])*.95+a*.1).clip(0,255)
    im=Image.fromarray(a.astype('uint8')).convert('RGBA'); d=ImageDraw.Draw(im); d.rectangle([40,70,420,150],fill=(244,240,226,255)); d.text((230,110),'FLASHBACK',font=TAGF,fill=(60,40,30),anchor='mm'); return im
def fadecut(out,t):
    k=1.0
    if t<OFF: k=min(1,max(0,(OFF-t)/.12))*min(1,t/.06+.35)
    elif t<OFF+.12: k=(t-OFF)/.12
    if k>=1: return out
    return Image.blend(Image.new('RGBA',out.size,(0,0,0,255)),out,max(0,k))
TAGF=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30)
import math, order, anim39, armrig as arms
def foxy_hold_theta(t):
    k=[(0,48),(41.15,48),(41.4,36),(41.6,58),(42.3,58),(42.45,30),(42.6,112),(42.8,95),(43.1,70),(43.45,62),(43.9,0),(99,0)]
    for (a,va),(b,vb) in zip(k,k[1:]):
        if a<=t<b: return va+(vb-va)*anim39.ease((t-a)/(b-a))
    return 0
def foxy_hold(t,fx):
    lean=fx['lean']; sp=r1.spr('foxy',hook=1 if fx['run'] else 0,step=fx['step'],lean=lean,jaw=0)
    return arms.foxy(sp,foxy_hold_theta(t),lean)
_ORD=[('pizza','PIZZA','pizza'),('bolo','ANIVERSÁRIO','aniver'),('queijo','+ QUEIJO','extraqueijo'),('cebola','SEM CEBOLA','cebola'),('refri','2 REFRIS','refrigerantes'),('musica','MÚSICA CURTA','música')]
_OT=None
def _ordt():
    global _OT
    if _OT is None:
        L=[l for l in LINES if l['n']==7][0]; _OT={}
        for wd,a,b in L['words']:
            w=wd.lower()
            for k,lab,key in _ORD:
                if w.startswith(key) or w.replace('-','').startswith(key): _OT.setdefault(k,L['t0']+a-.08)
        _OT['_in']=L['t0']-.05; _OT['_out']=L['t1']+.2
    return _OT
def pedido(out,t):
    T=_ordt()
    if T['_in']<=t<T['_out']:                                    # comanda do pedido: um item por palavra falada
        order.panel(out,(60,60,1020,560),'PEDIDO DA MESA 5')
        for i,(k,lab,key) in enumerate(_ORD):
            cx=60+160+(i%3)*320; cy=200+(i//3)*220; sc=order.pop(t-T.get(k,1e9))
            d=ImageDraw.Draw(out,'RGBA'); d.rounded_rectangle([cx-140,cy-80,cx+140,cy+125],14,outline=(120,100,150,160),width=3)
            order.put(out,k,cx,cy,sc*.78,t)
            if sc>0: d.text((cx,cy+100),lab,font=order.FONT,fill=(255,255,255,255),anchor='mm')
        return
    for L in LINES:                                              # animatronicos cumprindo o pedido: selo com o item
        n=L['n']; a=L['t0']-.2; b=L['t1']
        item={8:('pizza','PIZZA'),10:('pizza','PIZZA'),11:('pizza','ENTREGA'),12:('refri','REFRIS'),9:('musica','MÚSICA')}.get(n)
        if item and a<=t<b and not (48.5<=t<56.5):
            order.panel(out,(770,60,1030,350),item[1]); order.put(out,item[0],900,230,order.pop(t-a)*.92,t); return
def pulse_w(t,j): return math.sin(t*55+j*2)*1.1*anim39.pulse(t)
_BS={}
def bonnie_solo(im,t,bx):
    sq,rot,hop,ang,strum=anim39.solo(t); s=S0*KK
    base=r1.spr('bonnie',arm=0,jaw=0)
    body,src=arms.bonnie_split(base)
    lay=Image.new('RGBA',im.size,(0,0,0,0))
    draw(lay,'bonnie',bx*KK,FY*KK,s,_sp=body)
    gl=Image.new('RGBA',im.size,(0,0,0,0)); C=(bx*KK,(FY-66)*KK); A=ang+5
    guitar(gl,int((bx-5)*KK),int((FY-68)*KK),-5,KK*1.22)
    gd=ImageDraw.Draw(gl); gd.line([int((bx+25)*KK),int((FY-94)*KK),int((bx-17)*KK),int((FY-71)*KK)],fill=(96,56,26),width=max(2,KK))
    for j in (-2,1,4):
        yy=FY-67+j+pulse_w(t,j); gd.line([(bx-18)*KK,yy*KK,(bx+9)*KK,(yy+.6)*KK],fill=(250,246,230),width=1)
    lay.alpha_composite(gl.rotate(A,resample=Image.NEAREST,center=C))
    def on_guitar(wx,wy):                                  # ponto do violao (ja girado) em coordenadas do sprite
        dx,dy=wx*KK-C[0],wy*KK-C[1]; c,sn=math.cos(math.radians(A)),math.sin(math.radians(A))
        x=C[0]+dx*c+dy*sn; y=C[1]-dx*sn+dy*c
        return (70+(x-bx*KK)/s, 190-(FY*KK-y)/s)
    neck=on_guitar(bx-15+(2.0 if int(anim39.beat(t))%4 in (2,3) else 0),FY-69)      # mao esquerda troca de casa
    pick=on_guitar(bx+9,FY-67+strum*1.5)                                            # mao direita palheta
    hands=arms.reach(src[-1],-1,neck); hands.alpha_composite(arms.reach(src[1],1,pick))
    big=hands.resize((int(140*s),int(200*s)),Image.NEAREST)
    lay.alpha_composite(big,(int(bx*KK-70*s),int(FY*KK-190*s)))
    fy=FY*KK; W0,H0=lay.size                                  # achata e inclina o conjunto a partir dos pes
    L2=lay.crop((0,0,W0,fy+8*KK)).resize((W0,int((fy+8*KK)*sq)),Image.NEAREST)
    lay=Image.new('RGBA',(W0,H0),(0,0,0,0)); lay.paste(L2,(0,fy+8*KK-L2.height))
    lay=lay.rotate(rot,resample=Image.NEAREST,center=(bx*KK,fy))
    out=Image.new('RGBA',(W0,H0),(0,0,0,0)); out.paste(lay,(0,-int(hop*KK))); im.alpha_composite(out)
def frame(t):
    warp.CUR['t']=t; warp.POS.clear(); im=world(t)
    w,z,lt=shot(t); cx=_CP.get(w,135); cy=FY-98 if z>1.6 else FY-110
    if z<1.6: cx=135; cy=FY-130
    pz=z*(1+.07*max(0,1-lt/.12))*(1+.03*min(lt,3.0) if z>1.5 else 1); cx=min(max(cx,W/(2*pz)),W-W/(2*pz)); cy=min(max(cy,H/(2*pz)),H-H/(2*pz))
    if 48.5<=t<55.0:
        if in_cut(t): cx+=2.2*math.sin(t*75); cy+=1.6*math.cos(t*63)                      # o volume sacode a mesa das criancas
        else:
            pz*=1+.035*anim39.pulse(t)
            if 53.1<=t<54.2: cx+=2.5*math.sin(t*70); cy+=2*math.cos(t*58)
        cx=min(max(cx,W/(2*pz)),W-W/(2*pz)); cy=min(max(cy,H/(2*pz)),H-H/(2*pz))
    out=vwK(im,pz,cx,cy).convert('RGBA'); out=Image.merge('RGBA',[c.point(_lut) for c in out.split()[:3]]+[out.split()[3]])
    if PLC[0]<=t<PLC[1]: out=placar_cut(out,t)
    if FLASH[0]<=t<FLASH[1]: out=flashtint(out)
    medidor(out,t); pedido(out,t)
    inset(out,t); titlecard(out,t); out=fadecut(out,t); caption(out,t); d=ImageDraw.Draw(out); d.text((1060,1900),"heitorzinxp",font=TAGF,fill=(255,255,255,120),anchor='rd'); return out
def render(a,b,fn):
    p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',fn],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(frame(i/FPS).convert('RGB').tobytes())
    p.stdin.close(); p.wait()
if __name__=='__main__':
    if sys.argv[1]=='frames':
        for a in sys.argv[2:]: frame(float(a)).convert('RGB').save(f'{P2}/g_{a}.png')
    elif sys.argv[1]=='video':
        from multiprocessing import Pool
        n=round(TEND*FPS); S=8; ch=[(i*n//S,(i+1)*n//S,f'{P2}/seg{i}.mp4') for i in range(S)]
        with Pool(4) as pool: pool.starmap(render,ch)
        open(P2+'/segs.txt','w').write(''.join(f"file '{c[2]}'\n" for c in ch))
        subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',P2+'/segs.txt','-c','copy',P2+'/video.mp4']); print('ok',TEND)
    elif sys.argv[1]=='tl': json.dump({'TEND':TEND,'lines':[{k:L[k] for k in ('n','who','wav','t0','t1','dur')} for L in LINES]},open(P2+'/timeline.json','w'))
    elif sys.argv[1]=='info': print(TEND,[(L['n'],L['who'],L['t0'],L['t1']) for L in LINES][:6]); print(len(CAPL),'legendas')

