import sys,os,json,math,random,subprocess,wave
FN='/tmp/claude-0/s/519464560504/scratchpad/fn7'; P2='/tmp/claude-0/s/519464560504/scratchpad/p2n'
sys.path.insert(0,FN); os.chdir(FN)
from s1 import *
import warp, r1, a2, unicodedata
from r1b import stat,flash
FPS=30
LINES=json.load(open(P2+'/lines2.json'))
TEXT={1:"Último teste. Vocês vão atender juntos um único pedido.",2:"Se uma criança chorar… todos perdem.",3:"Tranquilo. Comigo no comando, ninguém chora.",4:"Eu entrego tão rápido que a criança nem dá tempo de chorar.",5:"Eu toco tão bem que ela vai chorar de emoção!",6:"…Isso não é o objetivo.",7:"Pedido da mesa cinco: pizza de aniversário, extra queijo, sem cebola, dois refrigerantes e uma música curta.",8:"Bonnie, música baixa e curta!",9:"Relaxa, é só o solo de abertura!",10:"SAI DAQUI! Ela nem assou!",11:"Entrega expressa não espera!",12:"Um verdadeiro líder não precisa de ajuda.",13:"Tá sim, gerente.",14:"Foxy, leva andando. Andando!",15:"É aqui!!",16:"Eu estava só testando a velocidade da pista.",17:"Você quase matou o aniversariante de susto!",18:"",19:"É artístico!",20:"CHEGA! Vocês querem ganhar ou querem zerar o placar de novo?!",21:"Bonnie… música baixa e só o refrão. Foxy… anda. Se correr, eu te transformo em nugget. Freddy… segura os refrigerantes com as duas mãos e fica quieto. Eu levo a pizza.",22:"Desde quando você—",23:"Desde agora.",24:"Resultado final…",25:"A vencedora é… Chica.",26:"Espera… a galinha?",27:"Ela nem correu uma vez sequer!",28:"Eu toquei! Eu senti a música na alma!",29:"Chica foi a única que impediu o choro, organizou os desastres e ainda salvou a pizza no ar. Isso se chama competência.",30:"Mas eu sou o gerente!",31:"Exato. E o gerente ficou só segurando refrigerante.",32:"Então é oficial… a Chica ganhou porque a gente é um desastre andando.",33:"Desastre com trilha sonora!",34:"Podem continuar brigando. Eu vou comer pizza.",35:"E aí… Chica mereceu ou a gente foi roubado?"}
GAP=.07; XGAP={2:.2,7:.15,17:.15,19:.15,20:.25,21:.2,23:.2,24:.4,25:.55,29:.1,31:.15,34:.15}
t=.12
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
warp._cache.clear(); warp.clips=lambda:CLIPS; warp.EXTRA=[]; warp._VW[:]=VW; warp.EXPR=[]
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
r1.VISF=VISF2; a2.VISF=VISF2; r1.CAP=CAPL; r1._SEG=None; r1._CWT.clear(); r1.NEWCAP=[]
# ---------- cena (estagio 1: fila no salao, camera no falante)
POSX={'F':40,'B':88,'G':135,'C':182,'X':230}
KEY={'F':'freddy','B':'bonnie','C':'chica','X':'foxy'}
rs=random.Random(7); CONF=[(rs.uniform(0,270),rs.uniform(0,480),rs.uniform(14,34),rs.choice([(240,90,120),(250,210,60),(80,190,250),(90,220,120)])) for _ in range(46)]
def confetti(im,t):
    d=ImageDraw.Draw(im)
    for x,y0,v,c in CONF: d.rectangle([int(x+math.sin(t*2+y0)*4),int((y0+t*v)%480),int(x+math.sin(t*2+y0)*4)+1,int((y0+t*v)%480)+1],fill=c)
EXC={5,9,10,19,20,28,30,33}
PH={'F':0.3,'B':1.7,'C':2.9,'X':4.1,'G':5.3}
def who_speaking(t):
    for L in LINES:
        if L['t0']-.05<=t<=L['t1']+.1: return L
    return None
def pose(w,t,cur):
    """animacao de corpo: parados respiram e balancam de leve; quem fala se inclina, balanca a cabeca e gesticula no ritmo"""
    ph=PH[w]; a=dict(tilt=int(round(1.4*math.sin(t*1.1+ph))))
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
SC=[(1,2,'sal','FBCXG'),(3,6,'cam3','FBCX'),(7,7,'sal','FBCXG'),(8,11,'cam2','CX'),(12,13,'cam3','F'),(14,17,'cam4','X'),(18,19,'cam2','B'),(20,23,'cam2','FBCX'),(24,99,'sal','FBCXG')]
_BASE={}
def base(k):
    if k not in _BASE:
        _BASE[k]={'sal':sal,'cam2':cam2_base,'cam3':cam3_base,'cam4':cam4_base}[k]()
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
def world(t):
    k,cast,cur=scene_at(t); im=base(k)
    if k=='sal': board2(im,5.0); confetti(im,t)
    im=im.resize((W*KK,H*KK),Image.NEAREST)
    cast=list(cast)
    if cur and cur['who'] in 'FBCXG' and cur['who'] not in cast: cast.append(cur['who'])
    if k=='sal': pos=POSX
    else:
        n=len(cast); xs=[135] if n==1 else [135+int((i-(n-1)/2)*(190/(n-1)) if n>1 else 0) for i in range(n)]
        pos={w:xs[i] for i,w in enumerate(cast)}
    global _CP; _CP=pos
    for w in cast: shadow(im,pos[w],FY-1+(-4 if w=='G' else 0),26 if w!='G' else 28,KK)
    for w in cast:
        if w=='G': continue
        a=pose(w,t,cur); draw(im,KEY[w],(pos[w]+(round(math.sin(t*5+PH[w])) if (cur and cur['who']==w) else 0))*KK,FY*KK,S0*KK,**a)
    if 'G' in cast:
        ga=pose('G',t,cur); gk=dict(tilt=ga['tilt'],lean=ga.get('lean',0))
        if 'arm' in ga: gk['arm']=1 if (cur and cur['n'] in EXC) else 3
        gdraw(im,pos['G']*KK,(FY-4)*KK,S0*KK,sit=False,**gk)
    return im
PATZ=[2.35,1.75,2.9,1.95]
def shot(t):
    """(personagem em foco, z, tempo desde o corte) - cortes secos a cada ~1,7 s; imagem do proximo falante entra 0,2 s antes da voz"""
    cur=None
    for L in LINES:
        if L['t0']-.2<=t: cur=L
        else: break
    if cur is None: return 'G',1.0,t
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
TAGF=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30)
def frame(t):
    warp.CUR['t']=t; warp.POS.clear(); im=world(t)
    w,z,lt=shot(t); cx=_CP.get(w,135); cy=FY-72 if z>1.6 else FY-110
    if z<1.6: cx=135; cy=FY-130
    pz=z*(1+.07*max(0,1-lt/.12))*(1+.03*min(lt,3.0) if z>1.5 else 1); cx=min(max(cx,W/(2*pz)),W-W/(2*pz)); cy=min(max(cy,H/(2*pz)),H-H/(2*pz))
    out=vwK(im,pz,cx,cy).convert('RGBA'); out=Image.merge('RGBA',[c.point(_lut) for c in out.split()[:3]]+[out.split()[3]])
    caption(out,t); d=ImageDraw.Draw(out); d.text((1060,1900),"heitorzinxp",font=TAGF,fill=(255,255,255,120),anchor='rd'); return out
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
