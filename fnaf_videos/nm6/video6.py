"""NIGHTMARE vs FREDDY, BONNIE, CHICA e FOXY — v6 (roteiro ROTEIRO.md). 1080x1920, 24 fps, ~85 s.
Mundo em vista lateral (960x540, chão em y=430), personagens em peças (chars6), câmera com escala inteira.
Uso: python3 video6.py out.mp4 i0 i1   |   python3 video6.py sheet out.png t1 t2 ..."""
import math, os, random, sys, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from chars6 import CAST, BLK, MET
import moves6 as M
from rig6 import sm

FPS, DUR = 24, 85.0
WW, WH_, WF = 960, 640, 430
FONT = os.path.join(H, 'Silk-Bold.ttf')
@functools.lru_cache(None)
def F(s): return ImageFont.truetype(FONT, s)
def K(t, a, b): return sm((t - a) / (b - a)) if b > a else float(t >= a)
def lin(t, a, b): return min(1., max(0., (t - a) / (b - a)))

# ====================================================================== EVENTOS (som / faíscas / tremor / vida)
# (t, tipo, x, y, dano_time, dano_nm)
EV = [(0.0, 'hook', 545, 230, 0, 0), (0.6, 'spark', 545, 230, 0, 0), (1.2, 'spark', 545, 225, 0, 0), (2.0, 'cut', 0, 0, 0, 0),
      (2.2, 'clock', 0, 0, 0, 0), (5.6, 'whisper', 0, 0, 0, 0), (6.6, 'sting', 0, 0, 0, 0),
      (7.4, 'burst', 900, 60, 0, 0), (7.95, 'burst', 740, 60, 0, 0), (8.5, 'burst', 560, 60, 0, 0), (9.05, 'burst', 380, 60, 0, 0), (9.6, 'burst', 200, 60, 0, 0),
      (9.9, 'curtain', 880, 330, 0, 0), (10.5, 'smoke', 610, 330, 0, 0), (10.7, 'roarlow', 610, 250, 0, 0),
      (11.3, 'hit', 625, 300, 0, 3), (11.6, 'smoke', 585, 330, 0, 0), (12.0, 'smoke', 690, 330, 0, 0), (12.45, 'hit', 640, 300, 4, 0), (12.8, 'thud', 545, 420, 0, 0),
      (13.0, 'laugh', 690, 250, 0, 0), (15.3, 'hit', 700, 290, 0, 2), (17.0, 'hit', 725, 300, 4, 0), (17.5, 'thud', 765, 420, 0, 0), (17.8, 'table', 600, 400, 0, 0),
      (18.2, 'bite', 650, 330, 0, 1), (19.0, 'bite', 650, 330, 0, 0), (19.6, 'hit', 640, 320, 3, 0), (20.1, 'thud', 540, 420, 0, 0), (20.6, 'eyes', 625, 250, 0, 0),
      (20.95, 'hit', 660, 300, 0, 1), (22.1, 'hit', 665, 310, 0, 0), (22.0, 'hit', 715, 300, 0, 0), (23.0, 'hit', 668, 290, 0, 1), (23.2, 'bite', 672, 330, 0, 0),
      (23.4, 'hit', 712, 300, 0, 0), (24.2, 'hit', 668, 300, 0, 1), (24.8, 'hit', 714, 290, 0, 0), (25.4, 'hit', 666, 310, 0, 1), (26.2, 'laugh', 690, 250, 0, 0),
      (31.5, 'roar', 690, 250, 0, 0), (32.0, 'shock', 690, 330, 6, 0), (33.0, 'ghost', 0, 0, 0, 0), (34.0, 'hit', 790, 300, 14, 0), (34.1, 'rip', 790, 230, 0, 0),
      (35.5, 'hit', 610, 300, 14, 0), (35.6, 'crack', 610, 250, 0, 0), (37.0, 'hit', 560, 320, 12, 0), (38.5, 'hit', 590, 280, 12, 0), (38.6, 'hatfly', 590, 230, 0, 0),
      (42.0, 'powerout', 0, 0, 0, 0), (43.0, 'toreador', 0, 0, 0, 0), (46.0, 'clash', 640, 290, 0, 0), (48.5, 'clash', 630, 300, 0, 0), (50.0, 'clash', 650, 280, 0, 0),
      (51.0, 'dash', 420, 400, 0, 0), (52.0, 'hit', 660, 300, 0, 9), (52.2, 'hit2', 650, 280, 0, 8), (54.0, 'tstop', 0, 0, 0, 0), (54.5, 'spark', 630, 240, 10, 0), (55.2, 'thud', 520, 420, 0, 0),
      (58.0, 'redlight', 0, 0, 0, 0), (59.3, 'grab', 690, 300, 0, 0), (61.0, 'hit2', 690, 300, 8, 0), (61.5, 'thud', 600, 420, 0, 0), (61.6, 'thud', 510, 420, 0, 0),
      (62.6, 'spark', 770, 215, 3, 0), (63.6, 'spark', 770, 215, 3, 0), (64.6, 'spark', 770, 215, 2, 0), (65.6, 'spark', 770, 215, 2, 0), (66.6, 'spark', 770, 215, 2, 0),
      (67.0, 'clock', 0, 0, 0, 0), (68.7, 'heart', 0, 0, 0, 0), (70.4, 'dash', 520, 400, 0, 0), (70.9, 'hook', 690, 300, 0, 0), (71.1, 'thud', 770, 420, 0, 0),
      (72.6, 'curtain', 880, 330, 0, 0), (72.9, 'brawl', 880, 300, 0, 1), (73.3, 'brawl', 880, 300, 0, 1), (73.6, 'brawl', 880, 300, 0, 1), (73.85, 'brawl', 880, 300, 12, 1),
      (74.0, 'chime', 0, 0, 0, 0), (80.0, 'curtain', 880, 330, 0, 0), (80.8, 'twitch', 880, 425, 0, 0), (82.0, 'static', 0, 0, 0, 0), (82.8, 'eyes', 0, 0, 0, 0),
      (83.6, 'click', 0, 0, 0, 0), (84.2, 'click', 0, 0, 0, 0)]

def hp(t):
    a, b = 100., 100.
    for e in EV:
        k = K(t, e[0], e[0] + .25); a -= e[4] * k; b -= e[5] * k
    return max(0, a), max(0, b)

# ====================================================================== PERSONAGENS: segmentos
# (t0, t1, tipo, x0, x1, face, expr)   face: 1 = olhando p/ direita, -1 = esquerda
def S(t0, t1, kind, x0, x1=None, face=1, **e): return (t0, t1, kind, x0, x0 if x1 is None else x1, face, e)
TL = {
 'freddy': [S(0, 2, 'held', 545, face=-1, eye='glow'), S(2, 5.6, 'idle', 410), S(5.6, 6.6, 'idle', 410, look=-2), S(6.6, 10.3, 'idle', 410, eye='wide', brow=-1),
            S(10.3, 18.5, 'idle', 410, eye='off'), S(18.5, 20.5, 'walk', 410, 625, eye='off'), S(20.5, 20.75, 'idle', 625, eye='glow', brow=1),
            S(20.75, 21.4, 'punch', 625, eye='glow', brow=1), S(21.4, 22.8, 'idle', 625, eye='glow', brow=1), S(22.8, 23.5, 'punch', 625, eye='glow', brow=1),
            S(23.5, 24.0, 'idle', 625, eye='glow', brow=1), S(24.0, 24.7, 'punch', 625, eye='glow', brow=1), S(24.7, 26.4, 'idle', 625, eye='glow', brow=1),
            S(26.4, 31.8, 'idle', 625, eye='open', brow=-1), S(31.8, 32.6, 'fall', 625, 575, eye='wide', brow=-1), S(32.6, 37.6, 'getup', 575, eye='open', brow=1),
            S(37.6, 38.4, 'idle', 575, brow=1), S(38.4, 39.2, 'fall', 590, 560, nohat=1, eye='wide', brow=-1), S(39.2, 42, 'down', 560, nohat=1),
            S(42, 45.6, 'getup', 560, nohat=1, eye='glow', brow=1), S(45.6, 46.3, 'punch', 610, nohat=1, eye='glow', brow=1), S(46.3, 48.2, 'idle', 600, nohat=1, eye='glow', brow=1),
            S(48.2, 48.9, 'punch', 615, nohat=1, eye='glow', brow=1), S(48.9, 49.7, 'idle', 605, nohat=1, eye='glow', brow=1), S(49.7, 50.4, 'punch', 620, nohat=1, eye='glow', brow=1),
            S(50.4, 51.9, 'idle', 615, nohat=1, eye='glow', brow=1), S(51.9, 52.6, 'punch', 625, nohat=1, eye='glow', brow=1), S(52.6, 54.5, 'idle', 625, nohat=1, eye='glow', brow=1),
            S(54.5, 72.0, 'held', 770, face=-1, nohat=1, eye='narrow', brow=-1, dmg=1), S(72.0, 72.4, 'fall', 770, 760, face=-1, nohat=1, eye='off', dmg=1),
            S(72.4, 76.5, 'down', 760, face=-1, nohat=1, eye='off', dmg=1), S(76.5, 77.8, 'getup', 760, nohat=1, eye='narrow', dmg=1),
            S(77.8, 79.6, 'limp', 760, 800, nohat=1, dmg=1), S(79.6, 80.6, 'grab', 800, nohat=1, dmg=1, noprop=1), S(80.6, 85, 'idle', 800, nohat=1, dmg=1, eye='open', brow=-1)],
 'bonnie': [S(0, 2, 'hidden', 0), S(2, 6.4, 'idle', 330), S(6.4, 10.3, 'idle', 330, eye='wide', brow=-1), S(10.3, 15.0, 'hidden', 330),
            S(15.0, 15.3, 'leap', 760, 730, face=-1, brow=1), S(15.3, 15.9, 'punch', 730, face=-1, brow=1, eye='narrow'), S(15.9, 16.95, 'idle', 730, face=-1, brow=1),
            S(16.95, 17.6, 'fall', 730, 770, face=-1, eye='wide'), S(17.6, 19.0, 'down', 770, face=-1), S(19.0, 20.4, 'getup', 770, face=-1, brow=1),
            S(20.4, 21.6, 'idle', 740, face=-1, brow=1), S(21.6, 22.3, 'punch', 735, face=-1, brow=1, eye='narrow'), S(22.3, 23.0, 'idle', 735, face=-1, brow=1),
            S(23.0, 23.7, 'punch', 732, face=-1, brow=1, eye='narrow'), S(23.7, 24.4, 'idle', 735, face=-1, brow=1), S(24.4, 25.1, 'punch', 732, face=-1, brow=1, eye='narrow'),
            S(25.1, 26.4, 'idle', 735, face=-1, brow=1), S(26.4, 31.8, 'idle', 735, face=-1, eye='open', brow=-1), S(31.8, 32.6, 'fall', 735, 800, face=-1, eye='wide'),
            S(32.6, 33.6, 'down', 800, face=-1), S(33.6, 34.0, 'getup', 800, face=-1), S(34.0, 34.8, 'fall', 800, 830, face=-1, earless=1, dmg=1, eye='wide'),
            S(34.8, 58.0, 'down', 830, face=-1, earless=1, dmg=1), S(58.0, 58.6, 'getup', 830, face=-1, earless=1, dmg=1, brow=1), S(58.6, 59.3, 'run', 830, 735, face=-1, earless=1, dmg=1, brow=1),
            S(59.3, 61.0, 'grab', 735, face=-1, earless=1, dmg=1, brow=1, eye='narrow'), S(61.0, 61.6, 'fall', 735, 600, face=-1, earless=1, dmg=1, eye='wide'),
            S(61.6, 77.0, 'down', 600, face=-1, earless=1, dmg=1), S(77.0, 78.0, 'getup', 600, earless=1, dmg=1), S(78.0, 80.4, 'limp', 600, 735, earless=1, dmg=1),
            S(80.4, 85, 'idle', 735, earless=1, dmg=1, eye='open', brow=-1)],
 'chica': [S(0, 2, 'hidden', 0), S(2, 6.4, 'idle', 490), S(6.4, 10.3, 'idle', 490, eye='wide', brow=-1), S(10.3, 17.8, 'hidden', 490),
           S(17.8, 18.2, 'rise', 625, brow=1, noprop=1), S(18.2, 19.6, 'bite', 625, brow=1, eye='narrow', noprop=1), S(19.6, 20.2, 'fall', 625, 540, eye='wide', noprop=1),
           S(20.2, 21.0, 'down', 540, noprop=1), S(21.0, 22.0, 'getup', 540, noprop=1, brow=1), S(22.0, 22.6, 'run', 540, 650, noprop=1, brow=1),
           S(22.6, 24.8, 'bite', 650, noprop=1, brow=1, eye='narrow'), S(24.8, 26.4, 'idle', 645, noprop=1, brow=1), S(26.4, 31.8, 'idle', 645, noprop=1, eye='open', brow=-1),
           S(31.8, 32.6, 'fall', 645, 600, noprop=1, eye='wide'), S(32.6, 34.6, 'getup', 600, noprop=1, brow=1), S(34.6, 35.5, 'idle', 600, noprop=1, brow=-1, eye='wide'),
           S(35.5, 36.3, 'fall', 600, 520, noprop=1, jawbroken=1, dmg=1, eye='wide'), S(36.3, 58.0, 'down', 520, noprop=1, jawbroken=1, dmg=1),
           S(58.0, 58.6, 'getup', 520, noprop=1, jawbroken=1, dmg=1, brow=1), S(58.6, 59.3, 'run', 520, 650, noprop=1, jawbroken=1, dmg=1, brow=1),
           S(59.3, 61.0, 'grab', 650, noprop=1, jawbroken=1, dmg=1, brow=1, eye='narrow'), S(61.0, 61.6, 'fall', 650, 510, noprop=1, jawbroken=1, dmg=1, eye='wide'),
           S(61.6, 77.0, 'down', 510, noprop=1, jawbroken=1, dmg=1), S(77.0, 78.0, 'getup', 510, noprop=1, jawbroken=1, dmg=1), S(78.0, 80.4, 'limp', 510, 680, noprop=1, jawbroken=1, dmg=1),
           S(80.4, 85, 'idle', 680, noprop=1, jawbroken=1, dmg=1, eye='open', brow=-1)],
 'foxy': [S(0, 9.9, 'hidden', 0), S(9.9, 10.3, 'ready', 880, face=-1, brow=1), S(10.3, 11.3, 'run', 880, 640, face=-1, brow=1), S(11.3, 11.8, 'punch', 640, face=-1, brow=1, eye='narrow'),
          S(11.8, 12.45, 'idle', 630, face=-1, eye='wide'), S(12.45, 13.0, 'fall', 630, 545, face=-1, eye='wide'), S(13.0, 13.6, 'down', 545, face=-1), S(13.6, 14.6, 'getup', 545, face=-1, brow=1),
          S(14.6, 15.0, 'idle', 545, face=1, brow=1), S(15.0, 21.4, 'ready', 545, brow=1), S(21.4, 21.9, 'run', 545, 640, brow=1), S(21.9, 22.5, 'punch', 640, brow=1, eye='narrow'),
          S(22.5, 23.9, 'idle', 640, brow=1), S(23.9, 24.5, 'punch', 642, brow=1, eye='narrow'), S(24.5, 25.2, 'idle', 640, brow=1), S(25.2, 25.8, 'punch', 642, brow=1, eye='narrow'),
          S(25.8, 31.8, 'idle', 640, eye='open', brow=-1), S(31.8, 32.6, 'fall', 640, 590, eye='wide'), S(32.6, 35.0, 'getup', 590, brow=1), S(35.0, 37.0, 'idle', 560, brow=-1),
          S(37.0, 37.8, 'fall', 560, 470, eye='wide'), S(37.8, 42.0, 'down', 470), S(42.0, 50.4, 'down', 470), S(50.4, 51.0, 'getup', 470, brow=1),
          S(51.0, 52.0, 'run', 470, 645, brow=1), S(52.0, 52.6, 'punch', 645, brow=1, eye='narrow'), S(52.6, 55.2, 'idle', 640, brow=1), S(55.2, 55.8, 'fall', 640, 520, eye='wide'),
          S(55.8, 68.0, 'down', 520, dmg=1), S(68.0, 68.6, 'lookup', 520, dmg=1, eye='open'), S(68.6, 69.4, 'lookup', 520, dmg=1, eye='open', look=1),
          S(69.4, 70.0, 'getup', 520, dmg=1, brow=1), S(70.0, 70.4, 'ready', 520, dmg=1, brow=1, eye='narrow'), S(70.4, 70.9, 'run', 520, 640, dmg=1, brow=1),
          S(70.9, 71.2, 'grab', 640, dmg=1, brow=1, eye='narrow'), S(71.2, 72.7, 'drag', 640, 830, dmg=1, brow=1, eye='narrow'), S(72.7, 85, 'gone', 880)],
 'nightmare': [S(0, 2, 'lift', 470, eye='narrow'), S(2, 10.5, 'hidden', 610, face=-1), S(10.5, 11.3, 'smoke_in', 610, face=-1), S(11.3, 11.6, 'hurt', 610, 590, face=-1),
               S(11.6, 12.0, 'smoke_out', 590, face=-1), S(12.0, 12.2, 'smoke_in', 690, face=-1), S(12.2, 12.8, 'punch', 690, face=-1, eye='narrow'),
               S(12.8, 15.3, 'laugh', 690, face=-1), S(15.3, 15.9, 'hurt', 690, 672, face=-1), S(15.9, 16.6, 'idle', 672, face=-1), S(16.6, 16.8, 'turn', 672, face=1),
               S(16.8, 17.4, 'punch', 672, face=1, eye='narrow'), S(17.4, 18.2, 'idle', 672, face=1), S(18.2, 19.6, 'shake', 672, face=1), S(19.6, 20.1, 'punch', 672, face=1, arm='f'),
               S(20.1, 20.6, 'idle', 672, face=-1), S(20.6, 21.3, 'hurt', 672, 690, face=-1), S(21.3, 26.2, 'flurry', 690, face=-1),
               S(26.2, 31.2, 'laugh', 690, face=-1), S(31.2, 32.4, 'roar', 690, face=-1), S(32.4, 41.6, 'idle', 690, face=-1, eye='narrow'),
               S(41.6, 45.0, 'idle', 690, face=-1, eye='narrow'), S(45.0, 52.0, 'circle', 690, face=-1, eye='narrow'), S(52.0, 53.0, 'hurt', 690, 730, face=-1, eye='narrow'),
               S(53.0, 54.4, 'idle', 730, face=-1, eye='narrow'), S(54.4, 54.6, 'turn', 700, face=1), S(54.6, 70.9, 'lift', 700, eye='narrow'),
               S(70.9, 71.2, 'hurt', 700, 712, face=1, eye='wide'), S(71.2, 72.7, 'dragged', 712, 880, face=1, eye='wide'), S(72.7, 85, 'gone', 880)],
}
GHOSTS = [(33.0, 34.6, 760, 1), (33.0, 36.1, 650, -1), (33.0, 37.6, 515, 1), (33.0, 39.1, 545, 1)]   # (aparece, some, x, face) — alucinações

def seg_at(name, t):
    L = TL[name]
    for s in L:
        if s[0] <= t < s[1]: return s
    return L[-1] if t >= L[-1][1] else L[0]

DOWN = dict(M.BASE, pelvis=-88, torso=-4, head=-8, th_n=-6, sh_n=4, th_f=4, sh_f=2, ua_n=-150, fa_n=-10, ua_f=-160, fa_f=-6); DOWN['_drop'] = -66
def state(name, t):
    t0, t1, kind, x0, x1, face, e = seg_at(name, t)
    k = (t - t0) / max(1e-6, t1 - t0); k = min(1, max(0, k)); ks = sm(k); seed = hash(name) % 7
    x = x0 + (x1 - x0) * ks; lift = 0; vis = 1.; mode = 'normal'; e = dict(e)
    if kind in ('hidden', 'gone'): vis = 0; p = M.idle(t, seed)
    elif kind == 'idle': p = M.idle(t, seed)
    elif kind == 'walk': x = x0 + (x1 - x0) * k; p = M.walk(t - t0)
    elif kind == 'limp': x = x0 + (x1 - x0) * k; p = M.walk((t - t0) * .7); p['torso'] = p.get('torso', 0) + 10; p['head'] = p.get('head', 0) + 8; p['_drop'] -= 4
    elif kind == 'run': x = x0 + (x1 - x0) * k; p = M.run(t - t0, 1.2 if name == 'foxy' else 1.)
    elif kind == 'drag': x = x0 + (x1 - x0) * k; p = M.mix(M.run(t - t0, .8), M.grab(), .5)
    elif kind == 'ready': p = M.crouch_ready(sm(min(1, (t - t0) / .3))); p['ear_n'] = p.get('ear_n', 0) + math.sin(t * 20) * 2
    elif kind == 'punch': p = M.punch(k, e.pop('arm', 'n'))
    elif kind == 'hurt': p = M.hurt(k)
    elif kind == 'fall':
        if k < .35: p = M.hurt(k / .35 * .25 / .25 * .25)
        else: p = M.mix(M.hurt(.25), DOWN, sm((k - .35) / .65))
    elif kind == 'down': p = dict(DOWN); p['torso'] += math.sin(t * 2) * 1.5
    elif kind == 'getup': p = M.mix(DOWN, M.idle(t, seed), sm(k)) if k > .15 else dict(DOWN)
    elif kind == 'lookup': p = dict(DOWN); p['head'] = -30 if 'look' not in e else -45; p['torso'] = -10
    elif kind == 'grab': p = M.grab(sm(min(1, (t - t0) / .2)))
    elif kind == 'bite': p = M.grab(1); p['jaw'] = 14 * abs(math.sin(t * 9)); p['head'] = 10 + 4 * math.sin(t * 9); p['torso'] = 14
    elif kind == 'rise': p = M.mix(M.crouch_ready(1), M.grab(1), ks); p['jaw'] = 14 * ks
    elif kind == 'leap': lift = math.sin(math.pi * k) * 40; p = M.mix(M.crouch_ready(1), M.punch(.36), ks)
    elif kind == 'held':
        p = dict(M.BASE, ua_n=-160, fa_n=-10, ua_f=-150, fa_f=-14, th_n=8 + 10 * math.sin(t * 7), sh_n=10, th_f=-6 - 10 * math.sin(t * 7 + 1), sh_f=14, head=-14, torso=-4)
        lift = 64 + 2 * math.sin(t * 9)
    elif kind == 'lift':
        p = M.grab(1); p.update(ua_n=-128, fa_n=-24, torso=-6, head=-6, jaw=8 + 6 * abs(math.sin(t * 3)))
    elif kind == 'laugh': p = M.idle(t, seed); p.update(jaw=10 + 8 * abs(math.sin(t * 11)), head=-10 + 6 * math.sin(t * 11), torso=-4 + 2 * math.sin(t * 11)); e.setdefault('eye', 'narrow')
    elif kind == 'roar': a = sm(min(1, (t - t0) / .3)); p = M.idle(t, seed); p.update(ua_n=-150 * a, fa_n=-20 * a, ua_f=-160 * a, fa_f=-10 * a, jaw=22 * a, head=-14 * a, torso=-10 * a); e['eye'] = 'narrow'
    elif kind == 'shake': p = M.hurt(.2); p['torso'] += 6 * math.sin(t * 30); p['head'] = 10 * math.sin(t * 25); p['ua_n'] = -60 + 20 * math.sin(t * 30)
    elif kind == 'flurry':   # leva golpes dos dois lados, quase não se mexe
        hits = [e_[0] for e_ in EV if e_[1] in ('hit', 'bite') and 21.3 <= e_[0] < 26.2]
        dt = min([t - h for h in hits if t >= h] or [9]); p = M.mix(M.idle(t, seed), M.hurt(.25), max(0, 1 - dt / .35) * .7)
    elif kind == 'circle': x = x0 + 18 * math.sin(t * 1.4); p = M.idle(t, seed); p['torso'] = 10; p['head'] = -6
    elif kind == 'dragged': x = x0 + (x1 - x0) * k; p = M.hurt(.25); p['th_n'] = -30 * math.sin(t * 14); p['th_f'] = 30 * math.sin(t * 14)
    elif kind == 'turn': p = M.idle(t, seed); p['torso'] = 8
    elif kind == 'smoke_in': p = M.idle(t, seed); vis = ks; mode = 'smoke'; p['jaw'] = 14 * ks; e.setdefault('eye', 'narrow')
    elif kind == 'smoke_out': p = M.hurt(.25); vis = 1 - ks; mode = 'smoke'
    else: p = M.idle(t, seed)
    return dict(x=x, face=face, pose=p, expr=e, lift=lift, vis=vis, mode=mode, kind=kind)

def char_image(name, st):
    C = CAST[name]; im = C.render(st['pose'], st['expr'])
    if st['face'] < 0: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    ax = C.K(105) if st['face'] > 0 else im.width - C.K(105)
    return im, (int(st['x'] - ax), int(WF - C.FLOOR - st['lift']))

EYE_LOCAL = {'freddy': (46, 28), 'bonnie': (46, 28), 'chica': (45, 24), 'foxy': (46, 25), 'nightmare': (46, 28)}
def eye_world(name, st):
    C = CAST[name]; ex, ey = EYE_LOCAL[name]
    drop = st['pose'].get('_drop', 0) * C.k
    px, py = C.rig.point({n: v for n, v in st['pose'].items() if not n.startswith('_')}, 'head', (C.K(ex), C.K(ey)), (C.K(105), C.FLOOR - C.K(82) - int(drop)))
    im_w = C.rig.size[0]
    if st['face'] < 0: px = im_w - 1 - px
    ax = C.K(105) if st['face'] > 0 else im_w - C.K(105)
    return st['x'] - ax + px, WF - C.FLOOR - st['lift'] + py

# ====================================================================== CENÁRIO
def build_room():
    im = Image.new('RGB', (WW, WH_), (10, 9, 14)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, WW, 70], fill=(12, 11, 16))                                         # teto
    for x in range(0, WW, 40): d.line([x, 0, x, 70], fill=(18, 16, 22))
    d.rectangle([0, 70, WW, WF], fill=(26, 24, 44))                                         # parede
    for y in range(78, WF, 14):
        off = 0 if (y // 14) % 2 else 20
        for x in range(-20 + off, WW, 40): d.rectangle([x, y, x + 38, y + 12], outline=(22, 20, 38))
    for x in range(0, WW, 16):                                                             # faixa xadrez
        for r in range(2): d.rectangle([x + (8 if r else 0), 300 + r * 8, x + (8 if r else 0) + 7, 307 + r * 8], fill=(200, 196, 190))
    d.rectangle([0, 300, WW, 315], outline=(20, 18, 24))
    for i, x in enumerate(range(20, WW, 46)):                                               # bandeirinhas
        col = [(200, 40, 60), (240, 200, 40), (60, 120, 220), (60, 180, 90)][i % 4]
        d.polygon([(x, 84), (x + 18, 84), (x + 9, 98)], fill=col); d.line([x - 28, 84, x + 18, 84], fill=(60, 56, 70))
    for x, col in ((90, (130, 70, 40)), (300, (110, 90, 200)), (470, (230, 190, 40))):      # pôsteres
        d.rectangle([x, 130, x + 60, 210], fill=(220, 214, 196), outline=(14, 12, 18)); d.ellipse([x + 15, 140, x + 45, 175], fill=col)
        d.rectangle([x + 10, 185, x + 50, 192], fill=(200, 40, 40)); d.rectangle([x + 10, 196, x + 40, 200], fill=(40, 40, 60))
    d.rectangle([0, 360, 240, WF], fill=(40, 22, 20)); d.rectangle([0, 360, 240, 368], fill=(70, 40, 30))   # palco
    for x in range(0, 240, 12): d.rectangle([x, 150, x + 10, 360], fill=(110 + (x % 24) * 2, 20, 30))
    d.rectangle([592, 210, 652, WF], fill=(60, 58, 66), outline=(14, 12, 18)); d.rectangle([600, 240, 644, 270], fill=(150, 170, 160))   # porta da cozinha
    d.line([622, 210, 622, WF], fill=(30, 28, 36)); d.text((598, 196), "KITCHEN", font=F(8), fill=(200, 60, 40))
    d.rectangle([690, 190, 760, WF], fill=(2, 2, 4)); d.rectangle([686, 186, 764, 190], fill=(50, 46, 56))  # corredor (ponto cego)
    d.rectangle([800, 160, WW, WF], fill=(30, 18, 40)); d.rectangle([800, 360, WW, WF], fill=(46, 30, 26))   # Pirate Cove
    d.rectangle([810, 130, 950, 158], fill=(60, 40, 20), outline=(14, 12, 18)); d.text((818, 138), "PIRATE COVE", font=F(10), fill=(230, 200, 120))
    d.rectangle([250, 120, 290, 160], fill=(30, 28, 36), outline=(70, 66, 80))             # relógio de parede (ponteiros por quadro)
    for y in range(WF, WH_, 10 if True else 10):                                                           # chão xadrez
        for x in range(0, WW, 20):
            if ((x // 20) + (y // 10)) % 2 == 0: d.rectangle([x, y, x + 19, y + 9], fill=(196, 192, 186))
            else: d.rectangle([x, y, x + 19, y + 9], fill=(22, 20, 26))
    d.line([0, WF, WW, WF], fill=(8, 8, 10), width=2)
    return im
ROOM = build_room()
LAMPS = [(200, 9.6), (380, 9.05), (560, 8.5), (740, 7.95), (900, 7.4)]   # (x, hora que estoura)

def draw_table(d, x, flip=0.):
    if flip > 0:
        a = flip * 1.4; cx, cy = x, WF - 30 - 40 * math.sin(math.pi * min(1, flip)); w = 34
        dx, dy = math.cos(a) * w, math.sin(a) * w; d.line([cx - dx, cy - dy, cx + dx, cy + dy], fill=(220, 214, 200), width=6); return
    d.rectangle([x - 34, WF - 40, x + 34, WF - 34], fill=(220, 214, 200), outline=(20, 18, 24)); d.rectangle([x - 3, WF - 34, x + 3, WF], fill=(40, 38, 46))
    for i in range(3): d.polygon([(x - 24 + i * 22, WF - 40), (x - 16 + i * 22, WF - 40), (x - 20 + i * 22, WF - 54)], fill=[(220, 60, 90), (60, 160, 220), (240, 200, 40)][i])

def curtain_open(t):
    for a, b, c in ((9.8, 10.1, 10.9), (72.4, 72.6, 72.9), (80.0, 80.6, 99)):
        if a <= t < c: return K(t, a, b) * (1 - K(t, c - .3, c) if c < 99 else 1)
    return 0.
def draw_curtain(d, t):
    o = curtain_open(t); wob = 0
    if 72.9 <= t < 74.2: wob = 6 * math.sin(t * 40) * (1 - lin(t, 73.9, 74.2))
    for side in (0, 1):
        x0 = 800 + side * 80; w = 80 * (1 - o * .85)
        xa = x0 if side == 0 else WW - w
        for i in range(8):
            xs = xa + i * w / 8; sh = 120 + (i % 2) * 30
            d.rectangle([xs + wob * (i % 3 - 1), 160, xs + w / 8, WF], fill=(sh // 2 + 40, 20, sh // 2 + 60))
    for i in range(10): d.text((812 + i * 14, 175 + (i % 3) * 20), "*", font=F(10), fill=(230, 200, 90))

# ====================================================================== PARTÍCULAS / EFEITOS
def particles(d, t):
    for i, e in enumerate(EV):
        dt = t - e[0]
        if not (0 <= dt < 1.2): continue
        r = random.Random(i * 97); ty = e[1]
        if ty in ('hit', 'hit2', 'clash', 'spark', 'hook', 'brawl', 'bite'):
            n = {'hit2': 26, 'clash': 30, 'brawl': 22}.get(ty, 16)
            for _ in range(n):
                a = r.uniform(0, 6.28); v = r.uniform(80, 260); life = r.uniform(.2, .6)
                if dt > life: continue
                x = e[2] + math.cos(a) * v * dt; y = e[3] + math.sin(a) * v * dt + 300 * dt * dt
                c = (255, 240, 160) if r.random() < .6 else (255, 150, 40); d.rectangle([x, y, x + 1, y + 1], fill=c)
            if dt < .09:
                for k in range(8):
                    a = k * .785 + r.uniform(-.2, .2); L_ = 26 if k % 2 == 0 else 14
                    d.line([e[2], e[3], e[2] + math.cos(a) * L_, e[3] + math.sin(a) * L_], fill=(255, 250, 220), width=2)
                d.ellipse([e[2] - 4, e[3] - 4, e[2] + 4, e[3] + 4], fill=(255, 255, 255))
        if ty == 'burst':
            for _ in range(22):
                a = r.uniform(.2, 2.9); v = r.uniform(40, 160); x = e[2] + math.cos(a) * v * dt; y = e[3] + math.sin(a) * v * dt + 260 * dt * dt
                if y < WF: d.rectangle([x, y, x + 1, y + 2], fill=(180, 220, 240))
        if ty in ('smoke', 'shock') or (ty == 'ghost' and dt < .6):
            for _ in range(30 if ty != 'shock' else 50):
                a = r.uniform(0, 6.28); v = r.uniform(10, 70 if ty != 'shock' else 300); rad = 6 + dt * 30
                x = e[2] + math.cos(a) * v * dt; y = e[3] + math.sin(a) * v * dt * (.6 if ty != 'shock' else .2) - dt * 20
                g = int(60 * (1 - dt / 1.2)); d.ellipse([x - rad / 2, y - rad / 2, x + rad / 2, y + rad / 2], fill=(20 + g // 2, 10, 30 + g))
        if ty == 'rip' and dt < 1.0:   # orelha do Bonnie voando
            x = e[2] + 120 * dt; y = e[3] - 160 * dt + 400 * dt * dt; d.rectangle([x, y, x + 6, y + 18], fill=(80, 74, 150), outline=(10, 8, 20))
        if ty == 'hatfly' and dt < 1.2:
            x = e[2] - 90 * dt; y = e[3] - 200 * dt + 420 * dt * dt
            if y < WF - 10: d.rectangle([x - 8, y - 14, x + 8, y], fill=(30, 26, 34), outline=(6, 6, 8)); d.rectangle([x - 12, y, x + 12, y + 3], fill=(24, 20, 28))
        if ty == 'crack' and dt < .8:
            for _ in range(10):
                a = r.uniform(3.4, 6.0); v = r.uniform(60, 140); x = e[2] + math.cos(a) * v * dt; y = e[3] + math.sin(a) * v * dt + 300 * dt * dt
                d.polygon([(x, y), (x + 4, y + 1), (x + 1, y + 3)], fill=(240, 130, 30))
    if 74.4 <= t < 77.5:   # fumaça escorrendo por baixo da cortina
        r = random.Random(5)
        for i in range(60):
            t0 = 74.4 + r.uniform(0, 2.4); dt = t - t0
            if not (0 <= dt < 1.5): continue
            x = r.uniform(810, 950) - 30 * dt; y = WF - 4 - r.uniform(0, 8) - dt * 6; rad = 4 + dt * 10
            d.ellipse([x - rad, y - rad / 2, x + rad, y + rad / 2], fill=(28, 16, 40))

def shake(t):
    A = {'hook': 7, 'hit': 4, 'hit2': 7, 'clash': 5, 'shock': 10, 'roar': 3, 'thud': 3, 'brawl': 4, 'burst': 2, 'table': 3, 'powerout': 2}
    s = 0
    for e in EV:
        if e[1] in A and 0 <= t - e[0] < .45: s += A[e[1]] * math.exp(-(t - e[0]) * 9)
    r = random.Random(int(t * FPS)); return int(round(r.uniform(-s, s))), int(round(r.uniform(-s, s)))

def flash(t):
    for e in EV:
        if e[1] in ('hit', 'hit2', 'clash', 'brawl', 'hook', 'spark', 'shock', 'bite') and 0 <= t - e[0] < .09: return 1
    return 0

# ====================================================================== LUZ
def lamp_on(i, t):
    x, tb = LAMPS[i]
    if t < 2: return 0
    if t >= 74.0: return 1
    if t >= tb: return 0
    if tb - .5 <= t < tb: return .2 if int(t * 30) % 3 == 0 else 1
    return 1
YY, XX = np.mgrid[0:WH_, 0:WW]
@functools.lru_cache(None)
def cone(x):
    w = 26 + (YY - 60) * .32; c = np.clip(1 - np.abs(XX - x) / np.maximum(w, 1), 0, 1) * (YY > 60)
    return c.astype(np.float32)
def lightmap(t, dark_flash):
    if t < 2: base = .3
    elif t < 7.4: base = .2
    elif t < 74.0: base = .36
    else: base = .6
    L = np.full((WH_, WW), base, np.float32)
    for i in range(len(LAMPS)):
        a = lamp_on(i, t)
        if a: L += cone(LAMPS[i][0]) * .85 * a
    tint = np.array([1, 1, 1], np.float32)
    if 10.0 <= t < 42.0: tint = np.array([.75, .8, 1.2], np.float32)   # lua azul, sem lâmpadas
    if t < 2: tint = np.array([1.2, .7, .9], np.float32)
    if 42.0 <= t < 58.0: L[:] = .02
    if 58.0 <= t < 74.0: L[:] = .26; tint = np.array([1.25, .45, .45], np.float32)   # luz de emergência
    if 74.0 <= t: tint = np.array([1.1, 1.0, .85], np.float32)
    if dark_flash: L = np.maximum(L, .75)
    return L, tint

# ====================================================================== MUNDO
ORDER = ['bonnie', 'chica', 'freddy', 'foxy', 'nightmare']
def world(t):
    im = ROOM.copy(); d = ImageDraw.Draw(im)
    # relógio de parede
    hh = 3 + (lin(t, 2, 74) * 3); ang = (hh % 12) / 12 * 6.28; mi = (lin(t, 2, 74) * 180) % 60 / 60 * 6.28
    d.line([270, 140, 270 + 9 * math.sin(ang), 140 - 9 * math.cos(ang)], fill=(220, 210, 180), width=2); d.line([270, 140, 270 + 15 * math.sin(mi), 140 - 15 * math.cos(mi)], fill=(220, 210, 180))
    for i, (x, tb) in enumerate(LAMPS):
        on = lamp_on(i, t); d.rectangle([x - 8, 56, x + 8, 64], fill=(40, 38, 46)); d.ellipse([x - 6, 60, x + 6, 70], fill=(255, 240, 180) if on else (40, 40, 44))
    st = {n: state(n, t) for n in ORDER}
    # sombras na parede (2–10.5 s): quatro, depois cinco
    if 2.0 <= t < 10.5:
        for n in ('bonnie', 'freddy', 'chica'):
            s2 = st[n]
            if s2['vis'] < .5: continue
            ci, (px, py) = char_image(n, s2); a = np.array(ci); a[..., :3] = 4; a[..., 3] = (a[..., 3] * .55).astype(np.uint8)
            sh = Image.fromarray(a); im.paste(sh, (px + 30, py - 70), sh)
        if t >= 5.6:
            nm = dict(x=440, face=-1, pose=M.idle(t), expr={'eye': 'narrow'}, lift=0, vis=1, mode='normal', kind='idle')
            ci, (px, py) = char_image('nightmare', nm); a = np.array(ci); al = lin(t, 5.6, 6.4)
            a[..., :3] = 2; a[..., 3] = (a[..., 3] * .7 * al).astype(np.uint8); sh = Image.fromarray(a); im.paste(sh, (px + 30, py - 76), sh)
            if t >= 6.6:   # a quinta sombra sorri
                dd = ImageDraw.Draw(im); ex, ey = 440 - 30 + 30, py - 76 + 56
                for s in (0, 12): dd.rectangle([ex - 34 + s, ey, ex - 31 + s, ey + 2], fill=(255, 40, 30))
                for i in range(7): dd.polygon([(ex - 52 + i * 5, ey + 24), (ex - 49 + i * 5, ey + 24), (ex - 50.5 + i * 5, ey + 31)], fill=(240, 230, 210))
    d = ImageDraw.Draw(im)
    tflip = lin(t, 17.8, 18.4) if t >= 17.8 else 0
    draw_table(d, 330); draw_table(d, 600, tflip if tflip < 1 else 0) if t < 18.4 else None
    # personagens
    eyes = []
    for n in ORDER:
        s2 = st[n]
        if s2['vis'] <= .02: continue
        ci, pos = char_image(n, s2)
        if s2['vis'] < .99 or s2['mode'] == 'smoke':
            a = np.array(ci).astype(np.float32); a[..., 3] *= s2['vis']; r = random.Random(int(t * 48))
            if s2['mode'] == 'smoke':
                a[..., :3] = a[..., :3] * .6 + np.array([30, 10, 50]) * .4
                for y in range(0, a.shape[0], 4): a[y:y + 2] = np.roll(a[y:y + 2], r.randint(-5, 5), axis=1)
            ci = Image.fromarray(a.astype(np.uint8))
        im.paste(ci, pos, ci)
        e = s2['expr'].get('eye', 'open')
        if e in ('glow', 'narrow', 'open', 'wide') and s2['kind'] not in ('down', 'fall'):
            eyes.append((n, eye_world(n, s2), e))
    for g0, g1, gx, gf in GHOSTS:   # alucinações: cópias de sombra
        if g0 <= t < g1 + .3:
            al = lin(t, g0, g0 + .4) * (1 - lin(t, g1, g1 + .3)) * .55
            strike = g1 - .55 <= t < g1
            p = M.punch(lin(t, g1 - .55, g1)) if strike else M.idle(t, gx)
            gs = dict(x=gx, face=gf, pose=p, expr={'eye': 'narrow'}, lift=0, vis=al, mode='smoke', kind='ghost')
            ci, pos = char_image('nightmare', gs); a = np.array(ci).astype(np.float32); a[..., :3] = a[..., :3] * .5 + np.array([60, 20, 100]) * .5; a[..., 3] *= al
            r = random.Random(int(t * 40) + gx)
            for y in range(0, a.shape[0], 5): a[y:y + 2] = np.roll(a[y:y + 2], r.randint(-4, 4), axis=1)
            ci = Image.fromarray(a.astype(np.uint8)); im.paste(ci, pos, ci)
    if 80.6 <= t:   # o gancho do Foxy no chão
        wob = math.sin(t * 30) * 2 * (1 - lin(t, 80.8, 81.8)); x, y = 880, WF - 6
        d.line([x - 10, y, x + 6, y + wob], fill=(150, 154, 166), width=3); d.arc([x + 2, y - 10 + wob, x + 16, y + 4 + wob], 270, 160, fill=(200, 204, 214), width=3)
    if t < 72.4 or t >= 80.0 or 72.4 <= t < 72.9: pass
    draw_curtain(d, t)
    particles(d, t)
    # luz
    fl = flash(t); L, tint = lightmap(t, fl)
    a = np.asarray(im).astype(np.float32) * L[..., None] * tint
    if 72.9 <= t < 74.0:   # faíscas atrás da cortina iluminam a Cove
        if int(t * 24) % 3 == 0: a[150:WF, 800:WW] = np.minimum(255, a[150:WF, 800:WW] * 3 + 40)
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(out)
    # olhos acesos no escuro (por cima da luz)
    dark = L.mean() < .2
    for n, (ex, ey), e in eyes:
        if n == 'nightmare' and dark:
            for s in (-3, 3): d.rectangle([ex + s - 1, ey - 1, ex + s + 1, ey], fill=(255, 40, 30))
        elif n == 'freddy' and e == 'glow' and dark:
            d.rectangle([ex - 2, ey - 1, ex + 2, ey + 1], fill=(255, 255, 240)); d.point([(ex - 3, ey), (ex + 3, ey)], fill=(180, 180, 160))
        elif n == 'foxy' and 50.4 <= t < 52.2:
            d.rectangle([ex - 1, ey - 1, ex + 1, ey], fill=(255, 220, 60))
            for k in range(1, 6): d.point([(ex - k * 6, ey)], fill=(120, 100, 30))
    if 42.0 <= t < 54.0 and dark:   # Toreador: notas no escuro perto do Freddy
        sF = st['freddy']; fx = sF['x']
        for k in range(5):
            ph = (t * .8 + k / 5) % 1; nx = fx + 10 + math.sin((ph + k) * 6) * 16; ny = 260 - ph * 120
            c = (int(200 * (1 - ph)), int(170 * (1 - ph)), 60); d.ellipse([nx - 2, ny - 1, nx + 1, ny + 2], fill=c); d.line([nx + 1, ny, nx + 1, ny - 7], fill=c)
    return out

# ====================================================================== CÂMERA
SHOTS = [(0, 2, (510, 300, 5)), (2, 5.6, (430, 300, 3)), (5.6, 7.3, (470, 250, 4)), (7.3, 9.8, (560, 300, 3)), (9.8, 10.6, (850, 330, 4)), (10.6, 12.9, (650, 300, 3)),
         (12.9, 15.0, (660, 320, 4)), (15.0, 17.7, (710, 320, 4)), (17.7, 20.4, (650, 320, 4)), (20.4, 21.5, (650, 290, 5)), (21.5, 26.2, (680, 300, 3)),
         (26.2, 28.4, (690, 300, 4)), (28.4, 31.2, (690, 250, 6)), (31.2, 33.8, (680, 300, 3)), (33.8, 35.2, (790, 320, 4)), (35.2, 36.7, (610, 320, 4)),
         (36.7, 38.1, (540, 330, 4)), (38.1, 39.6, (585, 300, 4)), (39.6, 42, (660, 300, 3)), (42, 51, (650, 290, 4)), (51, 53, (600, 300, 3)), (53, 58, (680, 300, 4)),
         (58, 62, (680, 300, 3)), (62, 68, (740, 290, 4)), (68, 68.6, (520, 360, 5)), (68.6, 69.2, (520, 360, 6)), (69.2, 70.4, (540, 340, 5)), (70.4, 71.1, 'foxy'),
         (71.1, 74, (800, 310, 3)), (74, 77, (860, 360, 4)), (77, 80, (770, 310, 3)), (80, 82, (860, 380, 4))]
def cam(t):
    for a, b, s in SHOTS:
        if a <= t < b:
            if s == 'foxy': return state('foxy', t)['x'] + 20, 320, 4
            cx, cy, k = s; return cx + (t - a) * 3, cy, k   # leve deriva (sempre viva)
    return 760, 310, 3

# ====================================================================== HUD
@functools.lru_cache(None)
def icon(n, gray=False):
    C = CAST[n]; h = C.head(); im = h.crop(h.getbbox()); s = 44 / max(im.size); im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.NEAREST)
    if gray: a = np.array(im); g = a[..., :3].mean(2, keepdims=True) * .4; a[..., :3] = g.astype(np.uint8); im = Image.fromarray(a)
    return im
def hud(o, t):
    if t < 2.4 or t >= 82.0: return
    d = ImageDraw.Draw(o); th, nh = hp(t); a = K(t, 2.4, 2.8); y0 = int(380 - (1 - a) * 200)
    d.rectangle([40, y0, 520, y0 + 92], fill=(10, 10, 14), outline=(200, 200, 210), width=3)
    foxgone = t >= 74.0
    for i, n in enumerate(('freddy', 'bonnie', 'chica', 'foxy')):
        ic = icon(n, foxgone and n == 'foxy'); o.paste(ic, (52 + i * 50, y0 + 8), ic)
    d.rectangle([52, y0 + 60, 508, y0 + 80], fill=(40, 10, 10)); w = int(456 * th / 100)
    col = (70, 220, 90) if th > 50 else ((240, 200, 40) if th > 25 else (240, 60, 40)); d.rectangle([52, y0 + 60, 52 + w, y0 + 80], fill=col)
    d.text((508, y0 + 14), f"{int(round(th))}%", font=F(34), fill=(255, 255, 255), anchor='ra')
    d.rectangle([560, y0, 1040, y0 + 92], fill=(8, 6, 10), outline=(200, 160, 50), width=3)
    ic = icon('nightmare'); o.paste(ic, (984, y0 + 8), ic)
    d.rectangle([572, y0 + 60, 1028, y0 + 80], fill=(30, 20, 30)); w = int(456 * nh / 100); d.rectangle([1028 - w, y0 + 60, 1028, y0 + 80], fill=(120, 40, 170))
    d.text((572, y0 + 14), f"{int(round(nh))}%", font=F(34), fill=(255, 220, 120))
    # relógio e energia
    clk = '3:33 AM' if t < 30 else ('4:44 AM' if t < 58 else ('5:58 AM' if t < 67 else ('5:59 AM' if t < 74 else '6:00 AM')))
    d.text((540, 1330), clk, font=F(56), fill=(255, 255, 255), anchor='ma', stroke_width=4, stroke_fill=(0, 0, 0))
    if t < 74:
        pw = 41 if t < 33 else max(0, int(round(41 * (1 - lin(t, 33, 42)))))
        blink = pw <= 10 and int(t * 4) % 2
        if not blink: d.text((60, 1410), f"POWER {pw}%", font=F(40), fill=(255, 255, 255) if pw > 10 else (255, 70, 60), stroke_width=3, stroke_fill=(0, 0, 0))
        for k in range(4): d.rectangle([60 + k * 40, 1466, 92 + k * 40, 1494], fill=(60, 220, 90) if k < (pw + 9) // 11 else (30, 30, 34), outline=(0, 0, 0), width=2)

def monitor(t):
    o = Image.new('RGB', (1080, 1920), (0, 0, 0)); r = np.random.default_rng(int(t * FPS))
    sc = np.full((900, 760, 3), 10, np.float32); sc += r.normal(0, 22, sc.shape[:2])[..., None]; sc[::4] *= .6
    if t >= 82.8:
        a = lin(t, 82.8, 83.2)
        for s in (-40, 40): sc[430:446, 380 + s - 14:380 + s + 14] = np.array([255, 40 + 180 * (1 - a), 30]) * a + sc[430:446, 380 + s - 14:380 + s + 14] * (1 - a)
    o.paste(Image.fromarray(np.clip(sc, 0, 255).astype(np.uint8)), (160, 500))
    d = ImageDraw.Draw(o); d.rectangle([150, 490, 930, 1410], outline=(70, 70, 76), width=10); d.text((190, 520), 'CAM 1C', font=F(40), fill=(230, 255, 230))
    return o

def endcard(t):
    o = Image.new('RGB', (1080, 1920), (8, 7, 12)); d = ImageDraw.Draw(o)
    d.rectangle([340, 760, 740, 840], fill=(120, 90, 20), outline=(255, 220, 90), width=6); d.text((540, 778), 'heitorzinxp', font=F(40), fill=(255, 240, 160), anchor='ma')
    pl = t >= 83.6; ps = t >= 84.2
    d.rectangle([140, 900, 500, 1020], fill=(60, 120, 255) if pl else (40, 40, 50), outline=(255, 255, 255), width=5); d.text((320, 935), 'LIKE', font=F(48), fill=(255, 255, 255), anchor='ma')
    d.rectangle([580, 900, 940, 1020], fill=(230, 40, 40) if ps else (40, 40, 50), outline=(255, 255, 255), width=5); d.text((760, 935), 'INSCREVA', font=F(40), fill=(255, 255, 255), anchor='ma')
    # a mão do Freddy aperta os botões
    hx_ = 320 if t < 83.9 else 760; press = (83.45 <= t < 83.7) or (84.05 <= t < 84.3)
    hd = CAST['freddy'].rig.parts['hd_n']['img']; hd = hd.resize((hd.width * 6, hd.height * 6), Image.NEAREST); o.paste(hd, (hx_ - 60, 1000 - (0 if press else 40)), hd)
    return o

# ====================================================================== QUADRO
def frame(i):
    t = i / FPS
    if t >= 83.2: o = endcard(t)
    elif t >= 82.0: o = monitor(t)
    else:
        cx, cy, s = cam(t); sx, sy = shake(t)
        vw, vh = 1080 // s, 1920 // s
        wim = world(t)
        x0 = int(min(max(cx - vw / 2, 0), WW - vw)) + sx; y0 = int(min(max(cy - vh / 2, 0), WH_ - vh)) + sy
        canvas = Image.new('RGB', (vw, vh), (0, 0, 0)); canvas.paste(wim, (-x0, -y0))
        o = canvas.resize((vw * s, vh * s), Image.NEAREST)
        if o.size != (1080, 1920): o2 = Image.new('RGB', (1080, 1920)); o2.paste(o, ((1080 - o.width) // 2, (1920 - o.height) // 2)); o = o2
        if t < 2.0 and t >= 1.92: o = Image.new('RGB', (1080, 1920))
        hud(o, t)
        if 68.6 <= t < 69.2:   # relógio gigante: 5:59
            dd = ImageDraw.Draw(o); dd.rectangle([190, 820, 890, 1060], fill=(0, 0, 0), outline=(255, 60, 50), width=8)
            dd.text((540, 860), '5:59 AM', font=F(120), fill=(255, 70, 60) if int(t * 8) % 2 else (255, 255, 255), anchor='ma')
    d = ImageDraw.Draw(o); d.text((1050, 1880), 'heitorzinxp', font=F(30), fill=(255, 255, 255), anchor='rs', stroke_width=3, stroke_fill=(0, 0, 0))
    return o

if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'sheet':
        ts = [float(x) for x in a[2:]]; th = [frame(int(t * FPS)).resize((216, 384), Image.NEAREST) for t in ts]
        cols = 8; Sh = Image.new('RGB', (216 * cols, 384 * ((len(th) + cols - 1) // cols)))
        for k, im in enumerate(th): Sh.paste(im, ((k % cols) * 216, (k // cols) * 384))
        Sh.save(a[1]); sys.exit()
    if a:
        out = a[0]; i0, i1 = int(a[1]), int(a[2])
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(i0, i1): p.stdin.write(frame(i).tobytes())
        p.stdin.close(); p.wait()
