"""Mapa de tempo (novo -> antigo) para encaixar as falas; vozes do usuário; envelope p/ boca."""
import numpy as np,subprocess,os
KN=[(0,0),(5.4,5.4),(8.2,5.5),(8.3,5.6),(9.3,6.5),(9.5,6.55),(10.8,7.15),(11.7,7.2),(12.6,7.9),(12.8,8.3),(15.1,8.5),
 (17.3,9.3),(19.3,9.8),(20.4,10.0),(21.0,10.6),(22.1,11.5),(22.5,12.0),(26.7,13.4),(26.8,13.5),(27.1,13.7),(29.0,14.5),
 (61.5,47.0),(66.3,50.4),(68.4,52.5)]
_n=[k[0] for k in KN]; _o=[k[1] for k in KN]
TEND=68.4
def old_of_new(t): return float(np.interp(t,_n,_o))
def new_of_old(t):
    if t<=14.5: return float(np.interp(t,_o,_n))
    if t<=47.0: return t+(29.0-14.5)
    return float(np.interp(t,_o,_n))
V='/tmp/claude-0/s/519464560504/scratchpad/fn7/voz/'
# (arquivo, corte ini, corte fim, início no vídeo novo, quem)
VOZ=[('gold.mp3',0,3.5,2.0,'G'),('gold.mp3',3.75,6.2,5.65,'G'),('gold.mp3',6.6,7.5,8.35,'G'),
 ('freddy.mp3',0,5.4,9.5,'F'),('foxy.mp3',0,3.97,15.1,'X'),('bonnie.mp3',0,2.6,19.35,'B'),('chica.mp3',0,4.36,22.2,'C'),
 ('gold.mp3',7.98,9.7,26.95,'G'),('gold.mp3',10.1,14.75,61.6,'G'),
 ('freddy2.mp3',0,3.55,29.2,'F'),('bonnie2.mp3',0,1.65,33.2,'B'),('crianca2.mp3',0,1.8,35.5,'M'),
 ('foxy2.mp3',0,1.31,38.4,'X'),('crianca2.mp3',1.85,3.1,59.5,'M')]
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
        _cache['c']=out
    return _cache['c']
def envs():
    if 'e' not in _cache:
        E={}
        for x,t0,w in clips():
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
        for w,a,b in c['words']:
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
def VISF(who,t):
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
def EXPR_AT(who,t):
    for w,a,b,n in EXPR:
        if w==who and a-.05<=t<=b+.25: return n
    return None
