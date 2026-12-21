import sys,os,json,math,random,subprocess,wave
FN='/tmp/claude-0/s/519464560504/scratchpad/fn7'; P2='/tmp/claude-0/s/519464560504/scratchpad/p2n'
sys.path.insert(0,FN); os.chdir(FN)
from s1 import *
import warp, r1, a2, unicodedata
from r1b import stat,flash
FPS=30
LINES=json.load(open(P2+'/lines.json'))
TEXT={1:"Último teste. Vocês vão atender juntos um único pedido.",2:"Se uma criança chorar… todos perdem.",3:"Tranquilo. Comigo no comando, ninguém chora.",4:"Eu entrego tão rápido que a criança nem dá tempo de chorar.",5:"Eu toco tão bem que ela vai chorar de emoção!",6:"…Isso não é o objetivo.",7:"Pedido da mesa cinco: pizza de aniversário, extra queijo, sem cebola, dois refrigerantes e uma música curta.",8:"Bonnie, música baixa e curta!",9:"Relaxa, é só o solo de abertura!",10:"SAI DAQUI! Ela nem assou!",11:"Entrega expressa não espera!",12:"Um verdadeiro líder não precisa de ajuda.",13:"Tá sim, gerente.",14:"Foxy, leva andando. Andando!",15:"É aqui!!",16:"Eu estava só testando a velocidade da pista.",17:"Você quase matou o aniversariante de susto!",18:"",19:"É artístico!",20:"CHEGA! Vocês querem ganhar ou querem zerar o placar de novo?!",21:"Bonnie… música baixa e só o refrão. Foxy… anda. Se correr, eu te transformo em nugget. Freddy… segura os refrigerantes com as duas mãos e fica quieto. Eu levo a pizza.",22:"Desde quando você—",23:"Desde agora.",24:"Resultado final…",25:"A vencedora é… Chica.",26:"Espera… a galinha?",27:"Ela nem correu uma vez sequer!",28:"Eu toquei! Eu senti a música na alma!",29:"Chica foi a única que impediu o choro, organizou os desastres e ainda salvou a pizza no ar. Isso se chama competência.",30:"Mas eu sou o gerente!",31:"Exato. E o gerente ficou só segurando refrigerante.",32:"Então é oficial… a Chica ganhou porque a gente é um desastre andando.",33:"Desastre com trilha sonora!",34:"Podem continuar brigando. Eu vou comer pizza.",35:"E aí… Chica mereceu ou a gente foi roubado?"}
GAP=.28; XGAP={2:.55,7:.5,17:.45,19:.5,20:.7,21:.5,23:.55,24:.8,25:1.0,29:.4,31:.45,34:.5}
t=.25
for L in LINES:
    L['t0']=round(t,3); L['t1']=round(t+L['dur'],3); t=L['t1']+GAP+XGAP.get(L['n'],0)
TEND=round(LINES[-1]['t1']+1.4,2)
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
def world(t):
    im=sal().copy(); board2(im,5.0)
    for w in 'FBCX':
        draw(im,KEY[w],POSX[w],FY,S0)
    gdraw(im,POSX['G'],FY-4,S0,sit=False)
    confetti(im,t); return im
def shot(t):
    """(personagem em foco, z) com cortes secos; falas longas alternam enquadramentos"""
    cur=None
    for L in LINES:
        if L['t0']-.0<=t<=L['t1']+.45: cur=L
        if L['t0']>t: break
    if cur is None: return 'G',1.5,0
    w=cur['who']; lt=t-cur['t0']
    if cur['n']==1 and lt<cur['dur']: return 'G',1.0,lt
    if cur['n']==15: return 'M',1.2,lt
    if cur['n']==21:
        ws=cur['words']; w2='C'
        for wd,a,b in ws:
            if lt>=a-.05:
                tk=wd.lower()
                if tk.startswith('bonnie'): w2='B'
                elif tk.startswith('foxy'): w2='X'
                elif tk.startswith('freddy'): w2='F'
                elif tk.startswith('eu'): w2='C'
        return w2,2.2,lt
    if w=='M': w='C'
    z=[2.2,1.75,2.4][int(lt//3.0)%3] if cur['dur']>4.5 else 2.2
    return w,z,lt
_lut=[min(255,int(255*((v/255)**.74)*1.07)) for v in range(256)]
TAGF=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30)
def frame(t):
    warp.CUR['t']=t; warp.POS.clear(); im=world(t)
    w,z,lt=shot(t); cx=POSX.get(w,135); cy=FY-72 if z>1.6 else FY-110
    if z<1.6: cx=135; cy=FY-130
    pz=z*(1+.07*max(0,1-lt/.12)); cx=min(max(cx,W/(2*pz)),W-W/(2*pz)); cy=min(max(cy,H/(2*pz)),H-H/(2*pz))
    out=vw(im,pz,cx,cy).convert('RGBA'); out=Image.merge('RGBA',[c.point(_lut) for c in out.split()[:3]]+[out.split()[3]])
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
