"""Biblioteca de movimentos (perfil, olhando para a direita). Cada função devolve uma pose (graus por peça).
Ângulo positivo = horário na tela. Braço/perna para a frente = negativo."""
import math
from rig6 import sm
BASE = {'ua_n': -6, 'fa_n': -28, 'hd_n': -10, 'ua_f': 8, 'fa_f': -16, 'th_n': -4, 'sh_n': 6, 'ft_n': -2, 'th_f': 6, 'sh_f': 4, 'ft_f': -6}
def mix(a, b, k): return {n: a.get(n, 0) + (b.get(n, 0) - a.get(n, 0)) * k for n in set(a) | set(b)}
def idle(t, seed=0):
    b = math.sin(t * 2.4 + seed); p = dict(BASE)
    p.update(torso=b * 1.5, head=-b * 1.2 + math.sin(t * .9 + seed) * 4, ua_n=-6 + b * 2, ua_f=8 - b * 2, jaw=max(0, math.sin(t * 1.3 + seed)) * 3,
             ear_n=math.sin(t * 3.1 + seed) * 4, ear_f=math.sin(t * 3.1 + seed + .6) * 4); p['_drop'] = b
    return p
def walk(t, speed=1.):
    ph = t * 2 * math.pi * 1.6 * speed; s = math.sin(ph); c = math.cos(ph); p = dict(BASE)
    p.update(th_n=-26 * s, sh_n=max(0, 34 * math.sin(ph + 1.9)), ft_n=8 * s, th_f=26 * s, sh_f=max(0, 34 * math.sin(ph + 1.9 + math.pi)), ft_f=-8 * s,
             ua_n=-6 + 18 * s, fa_n=-30, ua_f=8 - 18 * s, torso=4 + 2 * abs(c), head=-3 + 2 * c, ear_n=-6 * c, ear_f=-6 * c)
    p['_drop'] = -3 * abs(c) + 1.5; return p
def run(t, speed=1.):
    """corrida: tronco inclinado, passada longa, braços em pistão, corpo sobe e desce, orelhas atrasadas"""
    ph = t * 2 * math.pi * 2.8 * speed; s = math.sin(ph); c = math.cos(ph); p = dict(BASE)
    p.update(pelvis=10, torso=14, head=-16 + 3 * c, th_n=-55 * s - 10, sh_n=max(0, 70 * math.sin(ph + 1.6)), ft_n=14 * s,
             th_f=55 * s - 10, sh_f=max(0, 70 * math.sin(ph + 1.6 + math.pi)), ft_f=-14 * s,
             ua_n=40 * s - 10, fa_n=-70, ua_f=-40 * s - 10, fa_f=-70, ear_n=24 + 8 * c, ear_f=28 + 8 * c, jaw=4)
    p['_drop'] = -6 * abs(c) + 2; return p
def crouch_ready(k=1.):   # antecipação da arrancada
    p = dict(BASE); p.update(pelvis=6 * k, torso=20 * k, head=-18 * k, th_n=-30 * k, sh_n=60 * k, ft_n=-10 * k, th_f=30 * k, sh_f=40 * k, ua_n=40 * k, fa_n=-60 * k, ua_f=-30 * k, fa_f=-50 * k, ear_n=20 * k, ear_f=24 * k)
    p['_drop'] = -14 * k; return p
def punch(k, arm='n'):
    p = dict(BASE); o = 'f' if arm == 'n' else 'n'
    if k < .35: a = sm(k / .35); p.update({'torso': -10 * a, 'ua_' + arm: -6 + 60 * a, 'fa_' + arm: -28 - 50 * a, 'head': -6 * a, 'th_n': -4 + 10 * a, 'th_f': 6 - 14 * a, 'ua_' + o: 8 - 20 * a})
    elif k < .5: a = sm((k - .35) / .15); p.update({'torso': -10 + 26 * a, 'ua_' + arm: 54 - 150 * a, 'fa_' + arm: -78 + 74 * a, 'hd_' + arm: -10 + 10 * a, 'head': -6 + 12 * a, 'jaw': 12 * a, 'th_n': 6 - 26 * a, 'sh_n': 6 + 10 * a, 'th_f': -8 + 30 * a, 'ua_' + o: -12 + 40 * a})
    elif k < .7: p.update({'torso': 16, 'ua_' + arm: -96, 'fa_' + arm: -4, 'hd_' + arm: 0, 'head': 6, 'jaw': 12, 'th_n': -20, 'sh_n': 16, 'th_f': 22, 'ua_' + o: 28})
    else:
        a = sm((k - .7) / .3); q = {'torso': 16, 'ua_' + arm: -96, 'fa_' + arm: -4, 'hd_' + arm: 0, 'head': 6, 'jaw': 12, 'th_n': -20, 'sh_n': 16, 'th_f': 22, 'ua_' + o: 28}
        for n, v in q.items(): p[n] = v + (BASE.get(n, 0) - v) * a
    return p
def hurt(k):
    """leva golpe pela frente: cabeça e tronco jogados para trás, braços abrem, joelho cede, tenta recuperar"""
    p = dict(BASE); a = sm(k / .25) if k < .25 else 1 - sm((k - .25) / .75) * .9
    p.update(torso=-22 * a, head=-20 * a, jaw=10 * a, ua_n=50 * a, fa_n=-40 * a, ua_f=60 * a, th_n=-4 - 20 * a, sh_n=6 + 20 * a, th_f=6 + 16 * a, ear_n=-30 * a, ear_f=-24 * a)
    p['_drop'] = -6 * a; return p
def grab(k=1.):   # os dois braços para a frente, segurando
    p = dict(BASE); p.update(torso=10 * k, ua_n=-80 * k, fa_n=-20 * k, ua_f=-70 * k, fa_f=-25 * k, th_n=-14 * k, th_f=14 * k, head=4 * k); return p
