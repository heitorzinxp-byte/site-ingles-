"""Freddy Fazbear v6 — de perfil (olhando para a direita), em peças, no estilo do Nightmare novo.
Peças com sombreamento por volume, contorno escuro por peça (separa os segmentos), braço/perna do fundo mais escuros.
Expressões: olho aberto/estreito/arregalado/apagado/aceso (no escuro), sobrancelha (raiva/preocupação), olhar."""
import functools, math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import art as A
from rig6 import Rig, sm

def hx(c): return A.hx(c)
BR = [hx(c) for c in ('#1c0e0a', '#3a1f13', '#5a321c', '#7b4a27', '#9c6535', '#c0844e')]
TAN = [hx(c) for c in ('#3e2818', '#7e5a38', '#b08654', '#d6ad74', '#efd09c')]
BLK = [hx(c) for c in ('#07060a', '#141119', '#25202b', '#3a3341')]
MET = A.METAL
WH = hx('#f2f0ea'); BLUE = [hx('#0b1a40'), hx('#2b62d6'), hx('#7cb6ff')]
def dark(r): return [r[0]] + r[:-1]

def cv(w, h): return A.Canvas(w=w, h=h, ox=w / 2, oy=0, k=1, top=0)
def done(c): c.outline(); return c.img()

def rr(c, box, ramp, base, r=None, **k): c.part(c.mask('rr', box, r), ramp=ramp, base=base, **k)
def el(c, box, ramp, base, **k): c.part(c.mask('ell', box), ramp=ramp, base=base, **k)

def pelvis(): c = cv(48, 28); rr(c, (2, 2, 45, 25), BR, 3); return done(c)
def torso():
    c = cv(62, 70); el(c, (2, 2, 59, 67), BR, 4)
    el(c, (28, 12, 58, 62), TAN, 3, wear=0.02)                              # barriga
    c.part(c.mask('poly', ((46, 6), (60, 0), (60, 13))), ramp=BLK, base=2, wear=0)   # gravata borboleta
    c.part(c.mask('poly', ((46, 6), (34, 0), (34, 12))), ramp=BLK, base=1, wear=0)
    c.paint(c.mask('ell', (43, 3, 49, 9)), BLK[0])
    return done(c)
@functools.lru_cache(None)
def head(eye='open', brow=0, look=0, dmg=0):
    c = cv(74, 64)
    el(c, (2, 4, 18, 22), dark(BR), 3)                                      # orelha do fundo
    el(c, (8, 14, 52, 58), BR, 4)                                           # crânio
    el(c, (14, 2, 32, 22), BR, 3); el(c, (19, 7, 27, 17), TAN, 2, edge=False)   # orelha da frente
    el(c, (30, 30, 52, 52), TAN, 3, wear=0)                                 # bochecha
    el(c, (38, 31, 70, 50), TAN, 3, wear=0)                                 # focinho arredondado
    el(c, (60, 30, 71, 39), BLK, 3)                                         # nariz
    a = c.a
    for x in range(44, 66, 4): a[47:50, x:x + 2] = WH; a[49, x:x + 2] = TAN[1]   # dentes de cima
    # olho
    if eye == 'off':
        a[26:33, 41:51] = BLK[0]
    else:
        h = {'open': (23, 34), 'narrow': (27, 33), 'wide': (21, 35), 'glow': (25, 33)}[eye]
        a[h[0]:h[1], 40:52] = BLK[1]
        if eye == 'glow':
            a[27:31, 44:49] = WH; a[28:30, 45:48] = hx('#ffffff')
        else:
            a[h[0] + 1:h[1] - 1, 41:51] = WH; a[h[0] + 1, 41:51] = BLK[2]
            ix = 45 + look; a[h[0] + 2:h[1] - 1, ix:ix + 4] = BLUE[1]; a[h[0] + 4:h[1] - 3, ix + 1:ix + 3] = BLK[0]; a[h[0] + 2, ix] = BLUE[2]
            if eye == 'narrow': a[h[0]:h[0] + 2, 41:51] = BR[1]
    # sobrancelha: 1 = raiva (desce para o focinho), -1 = preocupação (sobe para o focinho)
    y0, y1 = (21, 25) if brow > 0 else ((25, 21) if brow < 0 else (22, 22))
    c.paint(c.line_mask(((39, y0), (51, y1)), 2), BR[0])
    if dmg:
        c.paint(c.line_mask(((24, 22), (30, 34), (27, 44)), 1), BLK[0]); a[30:34, 26:29] = MET[1]
    return done(c)
@functools.lru_cache(None)
def jaw(): c = cv(36, 16); rr(c, (0, 0, 33, 12), TAN, 2, r=4); a = c.a; [a.__setitem__((slice(1, 3), slice(x, x + 2)), WH) for x in range(6, 30, 4)]; return done(c)
def hat():
    c = cv(30, 32); rr(c, (6, 0, 23, 26), BLK, 2, r=2); c.paint(c.mask('rect', (7, 20, 22, 22)), BLK[0])
    rr(c, (0, 25, 29, 30), BLK, 1, r=1); return done(c)
def pin(im, xy):
    a = np.array(im); x, y = xy; a[y:y + 3, x:x + 3] = MET[1]; a[y, x] = MET[3]; return Image.fromarray(a)
def uarm(f): c = cv(22, 40); rr(c, (2, 2, 19, 37), dark(BR) if f else BR, 3); return done(c)
def farm(f): c = cv(20, 38); rr(c, (2, 2, 17, 35), dark(BR) if f else BR, 3); return pin(done(c), (8, 3))
def hand(f):
    c = cv(22, 20); R = dark(BR) if f else BR; el(c, (1, 1, 20, 18), R, 4)
    for x in (5, 10, 15): c.paint(c.mask('rect', (x, 13, x, 16)), R[1])
    return done(c)
def mic():
    c = cv(16, 34); rr(c, (5, 13, 10, 33), BLK, 3, r=1); el(c, (0, 0, 15, 15), MET, 2)
    for y in (4, 7, 10): c.paint(c.mask('rect', (3, y, 12, y)), MET[0])
    c.paint(c.mask('rect', (4, 13, 11, 15)), BLK[0]); return done(c)
def thigh(f): c = cv(26, 42); rr(c, (2, 2, 23, 39), dark(BR) if f else BR, 3); return done(c)
def shin(f): c = cv(24, 40); rr(c, (2, 2, 21, 37), dark(BR) if f else BR, 3); return pin(done(c), (10, 3))
def foot(f):
    c = cv(42, 20); R = dark(BR) if f else BR; rr(c, (2, 2, 39, 17), R, 4, r=6)
    for x in (24, 31): c.paint(c.mask('rect', (x, 6, x, 16)), R[1])
    return done(c)

def build():
    P = {}
    def add(n, img, pivot, parent, at, z): P[n] = dict(img=img, pivot=pivot, parent=parent, at=at, z=z)
    add('pelvis', pelvis(), (24, 13), None, None, 6)
    add('torso', torso(), (30, 64), 'pelvis', (24, 8), 10)
    add('head', head(), (30, 58), 'torso', (36, 7), 12)
    add('jaw', jaw(), (3, 4), 'head', (40, 46), 11)
    add('hat', hat(), (15, 28), 'head', (31, 12), 13)
    for s, f, z in (('n', 0, 13), ('f', 1, 0)):
        add('ua_' + s, uarm(f), (11, 7), 'torso', (30 if s == 'n' else 26, 18), z)
        add('fa_' + s, farm(f), (10, 5), 'ua_' + s, (11, 34), z + 1)
        add('hd_' + s, hand(f), (10, 5), 'fa_' + s, (10, 32), z + 2)
        zl = 7 if s == 'n' else 3
        add('th_' + s, thigh(f), (13, 7), 'pelvis', (24 if s == 'n' else 20, 16), zl)
        add('sh_' + s, shin(f), (12, 5), 'th_' + s, (13, 36), zl + 1)
        add('ft_' + s, foot(f), (12, 5), 'sh_' + s, (12, 34), zl + 2)
    add('mic', mic(), (8, 22), 'hd_n', (14, 8), 16)
    return Rig(P, 'pelvis', size=(220, 250))

RIG = build()
FLOOR = 232
def render(pose, expr=None, xy=None):
    e = expr or {}
    sw = {'head': head(e.get('eye', 'open'), e.get('brow', 0), e.get('look', 0), e.get('dmg', 0))}
    if e.get('nomic'): sw['mic'] = None
    return RIG.render(pose, xy or (100, FLOOR - 82 - int(pose.get('_drop', 0))), swap=sw)

# ---------------- poses e ciclos ----------------
BASE = {'ua_n': -6, 'fa_n': -28, 'hd_n': -10, 'ua_f': 8, 'fa_f': -16, 'th_n': -4, 'sh_n': 6, 'ft_n': -2, 'th_f': 6, 'sh_f': 4, 'ft_f': -6}
def idle(t):
    b = math.sin(t * 2.4); p = dict(BASE)
    p.update(torso=b * 1.5, head=-b * 1.2 + math.sin(t * .9) * 4, ua_n=-6 + b * 2, ua_f=8 - b * 2, jaw=max(0, math.sin(t * 1.3)) * 3); p['_drop'] = b
    return p
def walk(t, speed=1.):
    ph = t * 2 * math.pi * 1.6 * speed; s = math.sin(ph); c = math.cos(ph); p = dict(BASE)
    p.update(th_n=-26 * s, sh_n=max(0, 34 * math.sin(ph + 1.9)), ft_n=8 * s, th_f=26 * s, sh_f=max(0, 34 * math.sin(ph + 1.9 + math.pi)), ft_f=-8 * s,
             ua_n=-6 + 18 * s, fa_n=-30, ua_f=8 - 18 * s, torso=4 + 2 * abs(c), head=-3 + 2 * c, pelvis=0)
    p['_drop'] = -3 * abs(c) + 1.5
    return p
def punch(k):
    """k 0..1: antecipação (0-.35), golpe (.35-.5), segura (.5-.7), volta (.7-1)"""
    p = dict(BASE)
    if k < .35: a = sm(k / .35); p.update(torso=-10 * a, ua_n=-6 + 60 * a, fa_n=-28 - 50 * a, head=-6 * a, th_n=-4 + 10 * a, th_f=6 - 14 * a, ua_f=8 - 20 * a)
    elif k < .5: a = sm((k - .35) / .15); p.update(torso=-10 + 26 * a, ua_n=54 - 150 * a, fa_n=-78 + 74 * a, hd_n=-10 + 10 * a, head=-6 + 12 * a, jaw=12 * a, th_n=6 - 26 * a, sh_n=6 + 10 * a, th_f=-8 + 30 * a, ua_f=-12 + 40 * a)
    elif k < .7: p.update(torso=16, ua_n=-96, fa_n=-4, hd_n=0, head=6, jaw=12, th_n=-20, sh_n=16, th_f=22, ua_f=28)
    else:
        a = sm((k - .7) / .3); q = {'torso': 16, 'ua_n': -96, 'fa_n': -4, 'hd_n': 0, 'head': 6, 'jaw': 12, 'th_n': -20, 'sh_n': 16, 'th_f': 22, 'ua_f': 28}
        for n, v in q.items(): p[n] = v + (BASE.get(n, 0) - v) * a
    return p

if __name__ == '__main__':
    import subprocess
    OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'teste')
    os.makedirs(OUT, exist_ok=True)
    S = 4; fps = 24
    def frame(i):
        t = i / fps
        if t < 1: pose, e = idle(t), dict(eye='open', look=int(round(math.sin(t * 3) * 1.4)))
        elif t < 2: pose, e = walk(t - 1), dict(eye='open', brow=1 if t > 1.5 else 0)
        else:
            k = (t - 2) / 1.0; pose, e = punch(k), dict(eye='narrow' if .3 < k < .75 else 'open', brow=1)
        im = Image.new('RGBA', (220, 250), (26, 24, 34, 255))
        im.paste((40, 36, 48, 255), (0, FLOOR, 220, 250))
        im.alpha_composite(render(pose, e))
        return im.convert('RGB').resize((220 * S, 250 * S), Image.NEAREST)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{220 * S}x{250 * S}', '-r', str(fps), '-i', '-',
                          '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', os.path.join(OUT, 'freddy_teste_3s.mp4')], stdin=subprocess.PIPE)
    for i in range(3 * fps): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
    # folha: quadros-chave + expressões
    ks = [0, 12, 26, 30, 34, 38, 50, 56, 60, 66]
    sh = Image.new('RGB', (len(ks) * 220 * 2, 250 * 2))
    for j, i in enumerate(ks): sh.paste(frame(i).resize((440, 500), Image.NEAREST), (j * 440, 0))
    sh.save(os.path.join(OUT, 'freddy_quadros.png'))
    ex = [dict(eye='open'), dict(eye='wide', brow=-1), dict(eye='narrow', brow=1), dict(eye='open', brow=-1, look=-2), dict(eye='glow'), dict(eye='off', dmg=1)]
    sh = Image.new('RGB', (len(ex) * 74 * 6, 64 * 6), (26, 24, 34))
    for j, e in enumerate(ex):
        h = head(e.get('eye', 'open'), e.get('brow', 0), e.get('look', 0), e.get('dmg', 0))
        bg = Image.new('RGBA', h.size, (26, 24, 34, 255)); bg.alpha_composite(h); sh.paste(bg.convert('RGB').resize((74 * 6, 64 * 6), Image.NEAREST), (j * 74 * 6, 0))
    sh.save(os.path.join(OUT, 'freddy_expressoes.png'))
    print('ok')
