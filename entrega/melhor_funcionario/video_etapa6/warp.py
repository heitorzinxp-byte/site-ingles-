"""Mapa de tempo (novo -> antigo) para encaixar as falas; vozes do usuário; envelope p/ boca."""
import numpy as np,subprocess,os
KN=[(0,0),(2.0,2.0),(5.4,5.4),(8.2,5.5),(8.3,5.6),(9.3,6.5),(9.5,6.55),(10.8,7.15),(11.7,7.2),(12.6,7.9),(12.8,8.3),(15.1,8.5),
 (17.3,9.3),(19.3,9.8),(20.4,10.0),(21.0,10.6),(22.1,11.5),(22.5,12.0),(26.7,13.4),(26.8,13.5),(27.1,13.7),(29.0,14.5),
 (61.5,47.0),(66.3,50.4),(68.4,52.5)]
KN13=list(KN)
import json as _jj
_V2=_jj.load(open('/tmp/claude-0/s/519464560504/scratchpad/fn7/voz2.json'))
CL2=_V2['clips']; DEL=_V2['DEL']; D=_V2['D']; XF=_V2['X']; PF=_V2['P']      # XF: tempo congelado (cenas paradas, cortes de reação) inserido em old=PF
_anch=[(0.0,0.0)]+sorted([(c['s13'],c['s']) for c in CL2 if c['idx'] in (0,1,2,3,4,5,6,7)]+[(29.0,D),(61.5,61.5+DEL)])
_an=[p[0] for p in _anch]; _am=[p[1] for p in _anch]
def _scene_map(n13):
    if n13>=61.5: return n13+DEL
    return float(np.interp(n13,_an,_am))
KN=[(round(_scene_map(n),4),o) for n,o in KN13]
FR=[(26.1,0.1),(PF,XF-0.1)]            # congelamentos do tempo antigo: contato Chica-Foxy (3 quadros) e closes de reacao do 10
_acc=0.0; _ex=[]
for _p,_f in FR:
    _ex+=[(round(_p+D-14.5+_acc,4),_p),(round(_p+D-14.5+_acc+_f,4),_p)]; _acc+=_f
KN=sorted(KN+_ex,key=lambda k:(k[0],k[1]))
_n=[k[0] for k in KN]; _o=[k[1] for k in KN]
TEND=66.6
def old_of_new(t): return float(np.interp(t,_n,_o))
_n13=[k[0] for k in KN13]; _o13=[k[1] for k in KN13]
def old_of_new13(t): return float(np.interp(t,_n13,_o13))
def O13(t): return new_of_old(old_of_new13(t))          # tempo v13 -> tempo novo, passando pelo tempo da cena
def M13(t,who=None):
    """v13 -> novo, alinhado às palavras quando t cai dentro de uma fala (legendas, expressões)"""
    for c in CL2:
        if who and c['who']!=who: continue
        brk=c['brk']; a=c['s13']; b=a+brk[-1][0]+.35
        if a-.05<=t<=b:
            r=t-a; xs=[p[0] for p in brk]; ys=[p[1] for p in brk]
            return c['s']+float(np.interp(r,xs,ys)) if r<=xs[-1] else c['s']+ys[-1]+(r-xs[-1])/c['factor']
    return O13(t)
def new_of_old(t):
    if t<=14.5: return float(np.interp(t,_o,_n))
    if t<=47.0: return t+(D-14.5)+sum(f for p,f in FR if t>p)
    return float(np.interp(t,_o,_n))
V=''
VOZ=[(cc['wav'],0,cc['dur'],cc['s'],cc['who']) for cc in CL2]
EXTRA=_jj.load(open('/tmp/claude-0/s/519464560504/scratchpad/e6/e6.json'))      # Etapa 6: 9 falas novas (41-64 s)
_NOMOUTH={round(e_['s'],3) for e_ in EXTRA if not e_['mouth']}
SR=44100
def _load(f,a,b):
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',V+f,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32).copy()
_cache={}
def clips():
    if 'c' not in _cache:
        out=[]
        for f,a,b,t0,w in VOZ:
            x=_load(f,a,b); n=int(.02*SR); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); out.append((x,t0,w))
        for e_ in EXTRA:
            x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',e_['wav'],'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).copy()
            out.append((x,e_['s'],e_['who']))
        _cache['c']=out
    return _cache['c']
def envs():
    if 'e' not in _cache:
        E={}
        for x,t0,w in clips():
            if round(t0,3) in _NOMOUTH: continue
            hop=SR//60; n=len(x)//hop; e=np.array([np.sqrt(np.mean(x[i*hop:(i+1)*hop]**2)) for i in range(n)])
            e=np.convolve(np.pad(e,(2,2),mode='edge'),np.ones(5)/5,mode='valid'); e=e/(np.percentile(e,96)+1e-9); e=np.clip(e,0,1.3)
            E.setdefault(w,[]).append((t0,e))
        _cache['e']=E
    return _cache['e']
CUR={'t':0.0}
def amp(who,t=None):
    t=CUR['t'] if t is None else t
    for t0,e in envs().get(who,[]):
        i=int((t-t0)*60)
        if 0<=i<len(e): return float(e[i])
    return None
def JAWF(who,t=None):
    t=CUR['t'] if t is None else t
    a=amp(who,t+.02)
    if a is None: return None
    return 0 if a<.07 else (1 if a<.18 else (2 if a<.34 else (3 if a<.56 else 4)))

POS={}
LET={'freddy':'F','bonnie':'B','chica':'C','foxy':'X','golden':'G','kid':'M'}
def reg(who,x,head_y):
    POS[LET.get(who,who)]=(x,head_y)

# ================= visemas por palavra (V8) =================
import json as _json,unicodedata as _ud
_VW=[]
def _vis_load():
    if _VW: return
    for c in _json.load(open('/tmp/claude-0/s/519464560504/scratchpad/fn7/words_v8.json')):
        c={'who':c['who'],'words':[]}
    for c in CL2:
        for w,a,b in [(w_,c['s']+a_,c['s']+b_) for w_,a_,b_ in c['words']]:
            s=''.join(ch for ch in _ud.normalize('NFD',w.lower()) if ch.isalpha() and _ud.category(ch)!='Mn')
            if not s: continue
            seq=[]; last='e'
            for ch in s:
                if ch in 'a': last='a'; seq.append('a')
                elif ch in 'e': last='e'; seq.append('e')
                elif ch in 'i': last='i'; seq.append('i')
                elif ch in 'o': last='o'; seq.append('o')
                elif ch in 'u': last='u'; seq.append('u')
                elif ch in 'mbp': seq.append('m')
                elif ch in 'fv': seq.append('f')
                else: seq.append('c'+last)      # consoante: segura o formato da vogal anterior, mais fechada
            _VW.append((c['who'],float(a),float(b),seq))
    for e_ in EXTRA:
        if not e_['mouth']: continue
        for w,a,b in e_['words']:
            sq_=''.join(ch for ch in _ud.normalize('NFD',w.lower()) if ch.isalpha() and _ud.category(ch)!='Mn')
            if not sq_: continue
            seq=[]; last='e'
            for ch in sq_:
                if ch in 'aeiou': last=ch; seq.append(ch)
                elif ch in 'mbp': seq.append('m')
                elif ch in 'fv': seq.append('f')
                else: seq.append('c'+last)
            _VW.append((e_['who'],float(e_['s']+a),float(e_['s']+b),seq))
def VISF(who,t):
    if who=='F' and 45.55<=t<=46.19: return ('m',0)      # f3 (Shhh!): boca fechada atras do dedo, sem animar
    for e_ in EXTRA:
        if e_['name']=='f4' and who=='G' and e_['s']-.03<=t<=e_['s']+e_['dur']+.03:
            lv=JAWF(who,t)
            return None if lv is None else ('e',min(lv,1))
    """(forma, nível 0-4) da boca no instante t (tempo novo) para quem fala"""
    lv=JAWF(who,t)
    if lv is None: return None
    _vis_load()
    for w,a,b,seq in _VW:
        if w==who and a-.03<=t<=b+.03:
            k=min(len(seq)-1,max(0,int((t-a)/max(.05,b-a)*len(seq)))); sh=seq[k]
            if sh=='m': return ('m',0)
            if sh=='f': return ('e',min(lv,1) if lv else 0)
            if sh[0]=='c': return (sh[1],max(0,min(lv,2)-(0 if lv>1 else 0)))
            return (sh,lv)
    return ('a',lv)

# ================= expressão por fala (V8): (quem, ini, fim, nome) no tempo NOVO =================
EXPR=[('G',2.0,5.4,'malicioso'),('G',5.65,8.2,'raiva'),('G',8.35,9.3,'malicioso'),
 ('F',9.5,14.9,'feliz'),('X',15.1,17.1,'malicioso'),('X',17.26,19.0,'raiva'),('B',19.35,21.0,'feliz'),
 ('C',22.2,24.9,'medo'),('C',24.9,26.6,'triste'),('G',26.95,28.7,'desconfiado'),
 ('F',29.2,30.5,'feliz'),('F',30.7,33.0,'malicioso'),('B',33.2,34.5,'gritando'),('M',35.5,37.2,'medo'),
 ('X',38.4,39.4,'feliz'),('M',59.5,60.7,'gritando'),('G',61.6,64.0,'malicioso'),('G',64.0,66.4,'raiva')]
EXPR=[(w,M13(a,w),M13(b,w),n) for w,a,b,n in EXPR]
def EXPR_AT(who,t):
    for w,a,b,n in EXPR:
        if w==who and a-.05<=t<=b+.25: return n
    return None
