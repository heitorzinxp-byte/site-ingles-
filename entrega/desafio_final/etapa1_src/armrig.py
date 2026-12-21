"""Poe em movimento os bracos que JA EXISTEM nos sprites: recorta, gira no ombro/cotovelo e recoloca (nenhum braco novo e desenhado)."""
import math
from PIL import Image, ImageDraw, ImageChops
def cut(sp,poly):
    m=Image.new('L',sp.size,0); ImageDraw.Draw(m).polygon(poly,fill=255)
    part=Image.new('RGBA',sp.size,(0,0,0,0)); part.paste(sp,(0,0),m)
    rest=sp.copy(); rest.paste((0,0,0,0),(0,0),m); return part,rest
def move(part,joint,to,deg):
    """gira (graus, sentido horario na tela) em torno da junta e leva a junta ate 'to'"""
    r=part.rotate(-deg,resample=Image.NEAREST,center=joint)
    out=Image.new('RGBA',part.size,(0,0,0,0)); dx,dy=int(round(to[0]-joint[0])),int(round(to[1]-joint[1]))
    out.paste(r,(dx,dy),r); return out
def ang(a,b): return math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
# ---------------- Foxy: braco da mao (sem gancho) segura a bandeja
def foxy(sp,theta,lean=0):
    """theta = quanto o braco abre para fora a partir da posicao pendurada. retorna (sprite, mao em coords do sprite)"""
    L=lean; poly=[(89+L,84),(98+L,84),(110+L,106),(110+L,136),(97+L,136),(96+L,113),(92+L,101),(89+L,97)]
    arm,body=cut(sp,poly); P=(93+L,88); H=(103+L,126)
    body.alpha_composite(move(arm,P,P,-theta))
    d=math.dist(P,H); a=math.radians(ang(P,H)-theta)
    return body,(P[0]+d*math.cos(a),P[1]+d*math.sin(a))
# ---------------- Bonnie: dois bracos com cotovelo (cinematica inversa) ate o braco e as cordas do violao
PARTS={ -1:dict(poly=[(21,74),(46,74),(47,81),(42,94),(40,104),(40,117),(46,122),(46,139),(21,139)],P=(39,85),E=(31,103),H=(34,127)),
         1:dict(poly=[(119,74),(94,74),(93,81),(98,94),(100,104),(100,117),(94,122),(94,139),(119,139)],P=(101,85),E=(109,103),H=(106,127))}
def bonnie_split(sp):
    body=sp; armsrc={}
    for s,d in PARTS.items():
        a,body=cut(body,d['poly']); armsrc[s]=a
    return body,armsrc
def reach(arm,s,T):
    """braco do lado s com a mao em T (coords do sprite): cotovelo para fora"""
    d=PARTS[s]; P,E,H=d['P'],d['E'],d['H']; l1=math.dist(P,E); l2=math.dist(E,H)
    dist=max(abs(l1-l2)+.5,min(l1+l2-.5,math.dist(P,T))); base=math.atan2(T[1]-P[1],T[0]-P[0])
    off=math.acos(max(-1,min(1,(l1*l1+dist*dist-l2*l2)/(2*l1*dist))))
    cands=[(P[0]+l1*math.cos(base+k*off),P[1]+l1*math.sin(base+k*off)) for k in (-1,1)]
    E2=max(cands,key=lambda e:.5*s*e[0]+1.5*e[1])
    up,_=cut(arm,[(0,0),(140,0),(140,106),(0,106)]); fore,_=cut(arm,[(0,100),(140,100),(140,200),(0,200)])
    out=move(up,P,P,ang(P,E2)-ang(P,E))
    out.alpha_composite(move(fore,E,E2,ang(E2,T)-ang(E,H)))
    return out
