#!/usr/bin/env python3
"""Cupcake v4 — cenas 3-8 (13,0-79,13 s): suspeitos, pergunta, contagem, reconstrução, revelação e encerramento.
Parte 1 (0-13 s) vem pronta de runs/run3_v3. Aqui: parte 2 em vídeo + áudio completo (0-79 s) + junção final.
Uso: python3 render_v4.py frames 15 22 ...   |   RUN=run4_final python3 render_v4.py"""
import sys, os, math, subprocess, wave, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/lib')
os.environ['DUR'] = '79.2'
import numpy as np
from PIL import Image, ImageDraw
import render_v2 as R
import render_v3 as V3
from cupgfx import spr, cl, ease, lerp, kf
import props, arms, bgs
from scenery import hood, cupcake as _cc
from pxfont import pxtext

FPS = 30; T0 = 13.0; NE = Image.NEAREST
ANCH = json.load(open(HERE + '/anchors_v4.json')); NEWP = [a for a, b in ANCH]; OLDP = [b for a, b in ANCH]; TEND = NEWP[-1]  # (definições de palavras abaixo)
R.WORDS = json.load(open(HERE + '/palavras_v4.json')); R.CHUNKS = R.build_chunks(); R.NARR = HERE + '/../audio/narracao_v4.wav'
def WO(w, line=None, nth=0):
    """tempo de roteiro (antigo) em que a palavra w começa na narração nova"""
    c = [k for k in R.WORDS if k['w'] == w and (line is None or k['line'] == line)]; return O(c[nth]['s'])
def O(tn):
    """tempo novo (narração v4) -> tempo do roteiro de cenas (antigo)"""
    return tn if tn < 33.85 else float(np.interp(tn, NEWP[2:], OLDP[2:]))
def WN(w, line=None, nth=0):
    return [k for k in R.WORDS if k['w'] == w and (line is None or k['line'] == line)][nth]['s']
def O_inv(to): return N(to)
def N(to):
    """tempo do roteiro -> tempo novo (para posicionar efeitos)"""
    return to if to < 33.85 else float(np.interp(to, OLDP[2:], NEWP[2:]))
LK, IN, CM, QR, V3S = (WO(w, 6) for w in ('like,', 'inscreva-se', 'comente', 'Quem', 'Você'))
C3, C2, C1 = (WO(w) for w in ('3...', '2...', '1...'))
RUN = os.environ.get('RUN', 'run4_final'); OUT = f'{HERE}/runs/{RUN}'; SCR = R.SCR
ELV = HERE + '/../audio/eleven/'
R.KW.update({'revelar': (255, 214, 64), 'foxy': (255, 150, 70), 'bonnie': (190, 140, 255), 'chica': (255, 214, 64), 'arcade': (90, 220, 255), 'babador': (255, 120, 190),
             'like': (255, 90, 120), 'inscreva': (255, 90, 90), 'inscrevase': (255, 90, 90), 'canal': (255, 214, 64), 'comente': (90, 220, 255), 'ladrão': (255, 84, 84), 'ladrao': (255, 84, 84),
             'quatro': (255, 214, 64), 'vinte': (255, 214, 64), 'cinquenta': (255, 214, 64), 'nove': (255, 214, 64), 'refeitório': (255, 214, 64), 'refeitorio': (255, 214, 64), 'resolvido': (90, 255, 140),
             'gancho': (255, 150, 70), 'cove': (255, 150, 70), 'pirate': (255, 150, 70), 'cozinha': (255, 214, 64), 'capuz': (255, 214, 64), 'palpite': (255, 214, 64)})
GOLD = (255, 214, 64); WHITE = (255, 255, 255); DARK = (14, 8, 24)

# ================================================================ utilidades
def pl(im, sp, x, fy, s, flip=False): R.pl(im, sp, x, fy, s, flip=flip)
def shadow(im, x, fy, w=44, a=110):
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(L).ellipse([x - w / 2, fy - 5, x + w / 2, fy + 5], fill=(3, 2, 6, a)); im.alpha_composite(L)
def fade_in(im, t, t0, d=.25, col=(0, 0, 0)):
    if t >= t0 + d: return im
    return Image.blend(Image.new('RGB', im.size, col), im.convert('RGB'), ease((t - t0) / d))
def vig(im, k=.30):
    a = np.array(im.convert('RGB')).astype(float) * (1 - k * np.clip(((R._xx - 135) / 150.) ** 2 + ((R._yy - 240) / 270.) ** 2, 0, 1))[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def pat(d, rows, x, y, col, k=1):
    for j, r in enumerate(rows.split()):
        for i, c in enumerate(r):
            if c == '#': d.rectangle([x + i * k, y + j * k, x + i * k + k - 1, y + j * k + k - 1], fill=col)
HEART = '.##.##. ####### ####### .#####. ..###.. ...#...'
BELL = '...#... ..###.. .#####. .#####. ####### ...#...'
BUBBLE = '######### #.......# #.......# ######### ..##..... .#.......'
def note(d, x, y, col):
    d.ellipse([x, y + 5, x + 4, y + 8], fill=col); d.line([x + 4, y + 6, x + 4, y - 3], fill=col); d.line([x + 4, y - 3, x + 7, y], fill=col)
def bounce(u): return -int(7 * math.exp(-u * 11) * abs(math.cos(u * 26))) if u >= 0 else 0
def tag(im, t, t0, t1, l1, l2, col=GOLD):
    """plaquinha que desliza do topo: 'SUSPEITO 1' + local"""
    if not (t0 <= t < t1): return
    u = min(1, (t - t0) / .3); o = min(1, (t1 - t) / .3); k = ease(min(u, o)); y = int(-40 + 76 * k)
    d = ImageDraw.Draw(im); d.rounded_rectangle([20, y - 18, 250, y + 20], 5, fill=(10, 6, 18, 235), outline=col)
    pxtext(im, l1, 135, y - 7, 1, col, None); pxtext(im, l2, 135, y + 8, 2, WHITE, (20, 10, 40))
def hud(im, label, ts, t, Y=88):
    d = ImageDraw.Draw(im); col = (210, 235, 215)
    pxtext(im, label, 25 + len(label) * 3, Y, 1, col, (0, 20, 10)); pxtext(im, ts, 232, Y, 1, col, (0, 20, 10))
    if int(t * 2) % 2 == 0: d.ellipse([209, Y + 8, 215, Y + 14], fill=(235, 40, 40))
    pxtext(im, "REC", 232, Y + 11, 1, (235, 60, 60), (30, 0, 0))
def cam_crop(im, z, cx, cy):
    w, h = 270 / z, 480 / z; x0 = min(max(0, cx - w / 2), 270 - w); y0 = min(max(0, cy - h / 2), 480 - h)
    return im.crop((int(round(x0)), int(round(y0)), int(round(x0 + w)), int(round(y0 + h)))).resize((270, 480), NE)

# ================================================================ cena 3: Foxy (13,0 - 20,9)
def sc_foxy(t):
    bg = bgs.cove().copy(); d = ImageDraw.Draw(bg)
    for k in range(4):                                      # notas musicais saindo do rádio
        p = ((t * .55 + k * .25) % 1.0); note(d, 44 + int(14 * math.sin(p * 9 + k)), int(232 - 70 * p), (110, 235, 140, 255))
    X, FY, S = 168, 336, .9; sharp = 15.3 <= t < 19.2; PER = .62
    # pedra de amolar girando (só quando ele afia)
    cx, cy = 226, 245
    if sharp or t < 20.9:
        rot = (t - 15.3) * (9 if sharp else 1.5)
        for k in range(3):
            a = rot + k * 2.094; d.line([cx + 3 * math.cos(a), cy + 3 * math.sin(a), cx + 15 * math.cos(a), cy + 15 * math.sin(a)], fill=(90, 90, 104, 255), width=2)
    lean = 0; tilt = 0; jaw = 6; hr = arms.idle(t, 1)
    hx_, hy_ = 34, 128; contact = False
    if sharp:
        ph = ((t - 15.3) % PER) / PER                        # golpe lento contra a pedra, retorno rápido e levantada
        if ph < .62: u = ph / .62; hx_, hy_ = lerp(27, 23, u), lerp(80, 104, u); contact = True; lean = -2; tilt = -2; jaw = 3
        else: u = (ph - .62) / .38; u = ease(u); hx_, hy_ = lerp(23, 27, u), lerp(104, 80, u) - 6 * math.sin(u * math.pi); lean = 0; tilt = 0
        hr = (88 + 3 * math.sin(t * 9), 118 + 2 * math.cos(t * 9))        # a outra mão acompanha, segurando o gancho
    elif 19.2 <= t < 20.8:                                  # confere o fio: ergue o gancho e olha
        u = ease(cl((t - 19.2) / .35)); hx_, hy_ = lerp(27, 30, u), lerp(80, 56, u); tilt = 3 if t < 20.4 else 0; jaw = 8
    else: hx_, hy_ = arms.idle(t, -1)
    pl(bg, spr('foxy', hands=((hx_, hy_), arms.clamp(1, hr)), lean=lean, tilt=tilt, jaw=jaw), X, FY, S, flip=True); shadow(bg, X, FY, 56)
    d = ImageDraw.Draw(bg)
    if sharp and contact:                                   # faíscas: saem do ponto de contato e caem
        hxw = X - (hx_ - 70) * S - 3; hyw = FY + (hy_ - 188) * S
        rng = np.random.RandomState(int(t * 30) + 5)
        for i in range(5):
            vx = rng.uniform(-14, -3); vy = rng.uniform(-10, -2); u = (ph / .62) * .35 + rng.uniform(0, .25)
            px_, py_ = hxw + vx * u * 2, hyw + vy * u * 2 + 20 * u * u * 2
            d.line([px_, py_, px_ - vx * .12, py_ - vy * .12 - 1], fill=(255, 220 - rng.randint(0, 90), 70, 255))
        d.point((hxw + 1, hyw), fill=(255, 255, 220, 255))
    if 19.5 <= t < 20.7:                                    # brilho no gancho
        tipx = X - (30 - 70) * S - 6; tipy = FY + (50 - 188) * S; s2 = int(2 + 2 * abs(math.sin(t * 14)))
        d.line([tipx - s2, tipy, tipx + s2, tipy], fill=(255, 255, 255, 255)); d.line([tipx, tipy - s2, tipx, tipy + s2], fill=(255, 255, 255, 255))
    tag(bg, t, 13.6, 20.6, "SUSPEITO 1", "FOXY", (255, 150, 70))
    if 18.9 <= t < 20.8: pxtext(bg, "ALIBI: PIRATE COVE", 135, 60, 1, (255, 170, 90), (30, 10, 0))
    return vig(bg, .28)

# ================================================================ sala de jogos (suspeito 2 e reconstrução)
ARCS = 1.25; AX, AY = 75, 85                     # arcade ampliado 1,25x, centralizado (x 75-195), topo em y 85, base em y 330
HOODP = (240, 266); BS = .72; BFY = 345; BX0 = 135
def apt(px, py): return (AX + px * ARCS, AY + py * ARCS)
def w2s(x, wx, wy): return (70 + (wx - x) / BS, 188 + (wy - BFY) / BS)
def joy(t): return max(-1, min(1, .75 * math.sin(t * 1.9) + .25 * math.sin(t * 4.3 + 1)))
SEQ = (0, 1, 2, 1)
def bonnie_state(t):
    """Bonnie de costas, centralizado no arcade, usando as duas mãos: esquerda no manche, direita nos botões. Perde 3x (soca o painel com as duas), desiste, levanta, pega o capuz e sai"""
    x = BX0; step = 0; crouch = 0; lean = 0; tilt = 0; eyes = "on"; jaw = 0; back = True; lose = False; press = 0
    j = joy(t); hood_in_hand = False; hood_on_table = True
    sx, sy = apt(24 + 5 * j, 139); hl = w2s(x, sx, sy)                              # esquerda agarra a bola do manche
    ph = t * 6.5; bi = SEQ[int(ph) % 4]; down = (ph % 1) < .5; bx_, by_ = apt(48 + 14 * bi, 148)
    hr = w2s(x, bx_, by_ - (1 if down else 8)); press = (1 << (2 - bi)) if down else 0   # direita alterna entre os 3 botões
    lean = int(round(2 * j)); tilt = int(round(3 * j)); crouch = int(round(1.2 * abs(math.sin(t * 5))))
    if 58.3 <= t < 63.4:
        L = [(58.4, 59.4), (60.1, 61.0), (61.7, 63.0)]
        for i, (a, b) in enumerate(L):
            if a <= t < b:
                lose = True; q = (t - a) * (8 + 6 * i); u = t - a
                if i == 0 and u < .45:                                                  # 1ª derrota: leva as mãos à cabeça
                    hl = w2s(x, *apt(8, 60)); hr = w2s(x, *apt(88, 60))
                else:                                                                   # 2ª e 3ª: soca o painel com as duas mãos, alternando
                    s1 = abs(math.sin(q)); s2 = abs(math.sin(q + 1.57)); hl = w2s(x, *apt(30, 118 + 22 * (1 - s1))); hr = w2s(x, *apt(66, 118 + 22 * (1 - s2))); press = 7 if max(s1, s2) > .85 else 0
                lean = int(round((i + 1) * 2 * math.sin(t * (18 + 4 * i)))); tilt = int(round((i + 1) * 2.5 * math.sin(t * 24))); crouch = 0
        if t >= 62.9:                                       # desiste: ombros caídos, mãos soltas
            k = ease((t - 62.9) / .5); crouch = int(round(5 * k)); lean = int(round(-3 * k)); tilt = int(round(-3 * k)); hl = w2s(x, *apt(14, 150)); hr = w2s(x, *apt(82, 150)); press = 0
    elif t >= 63.4:
        k = 1 if t < 65.2 else 1 - ease((t - 65.2) / .5); crouch = int(round(5 * k)); lean = int(round(-3 * k)); tilt = int(round(-3 * k)); hl = w2s(x, *apt(14, 150)); hr = w2s(x, *apt(82, 150)); press = 0
        if t >= 65.35: back = False; hl = (34, 128); hr = arms.idle(t, 1, amp=1.2); lean = 0; tilt = 0
        if 65.7 <= t < 68.9:
            if t < 66.9: x = lerp(BX0, 214, ease((t - 65.7) / 1.2)); mv = 1
            elif t < 67.5: x = 214; mv = 0
            else: x = lerp(214, 340, ease((t - 67.5) / 1.4) ** 1.3); mv = 1
            if mv: step = 1 if math.sin(t * 2 * math.pi / .5) > 0 else -1
            if 66.5 <= t < 67.5: hr = arms.track(t, [(66.5, (106, 128)), (66.9, (104, 80)), (67.5, (96, 108))])
            hood_in_hand = t >= 66.95; hood_on_table = t < 66.95
            if t >= 67.5: hr = (96, 108)
    return dict(x=x, step=step, crouch=crouch, lean=lean, tilt=tilt, eyes=eyes, jaw=jaw, hl=hl, hr=hr, lose=lose, hood_in_hand=hood_in_hand, hood_on_table=hood_on_table, back=back, j=j, press=press)
def game_room(t, clock="16:20"):
    bg = bgs.game().copy(); b = bonnie_state(t); d = ImageDraw.Draw(bg)
    d.ellipse([AX - 8, 322, AX + 128, 337], fill=(3, 2, 6, 130))
    tn = int(t * 30)
    ar = props.arcade_main(clock=clock, t=tn, state="lose" if b['lose'] else "play", jx=(b['j'] if not b['lose'] else 0), press=b['press'])
    ar = ar.resize((int(96 * ARCS), int(196 * ARCS)), NE); bg.alpha_composite(ar, (AX, AY)); d = ImageDraw.Draw(bg)
    if b['hood_on_table']: hood(d, *HOODP)
    kw = dict(step=b['step'], crouch=b['crouch'], lean=b['lean'], tilt=b['tilt'], eyes=b['eyes'], jaw=b['jaw'], back=b['back'], hands=(arms.clamp(-1, b['hl']), arms.clamp(1, b['hr'])))
    shadow(bg, b['x'], BFY, 50); pl(bg, spr('bonnie', **kw), b['x'], BFY, BS)
    if b['hood_in_hand']:
        hxw = b['x'] + (arms.clamp(1, b['hr'])[0] - 70) * BS; hyw = BFY + (arms.clamp(1, b['hr'])[1] - 188) * BS; hood(ImageDraw.Draw(bg), hxw + 2, hyw + 8)
    if 60.1 <= t < 61.0 or 61.7 <= t < 63.0:                  # símbolos de raiva
        d = ImageDraw.Draw(bg); bx = b['x'] + 26; by = 206; p = 2 + int(2 * math.sin(t * 30)); col = (235, 40, 40, 255)
        d.line([bx - p, by, bx + p, by], fill=col, width=2); d.line([bx, by - p, bx, by + p], fill=col, width=2)
        d.line([bx - 12 - p, by - 8, bx - 12 + p, by - 8], fill=col, width=2); d.line([bx - 12, by - 8 - p, bx - 12, by - 8 + p], fill=col, width=2)
    return bg

def sc_bonnie_susp(t):
    bg = game_room(21.0 + (t - 20.9))
    tag(bg, t, 21.3, 27.8, "SUSPEITO 2", "BONNIE", (190, 140, 255))
    if 25.3 <= t < 27.8: pxtext(bg, "ALIBI: SALA DE JOGOS", 135, 60, 1, (200, 160, 255), (20, 0, 40))
    return vig(bg, .28)


# ================================================================ cena 5: Chica (27,9 - 33,85) — só o alibi da cozinha, sem o cupcake
def sc_chica(t):
    bg = bgs.kitchen().copy(); d = ImageDraw.Draw(bg)
    scrub = 30.0 <= t < 33.0; done = t >= 33.0
    stain = 1.0 - .7 * cl((t - 30.2) / 2.7) if t >= 30.2 else 1.0
    X, FY, S = 118, 338, .95; ph = t * 8
    hl = (44 + (6 * math.sin(ph) if scrub else 0), 106 + (4 * math.cos(ph) if scrub else 0)); hr = (96 - (6 * math.sin(ph) if scrub else 0), 106 - (4 * math.cos(ph) if scrub else 0))
    if done: u = ease(cl((t - 33.0) / .35)); hl = (lerp(44, 38, u), lerp(106, 66, u)); hr = (lerp(96, 102, u), lerp(106, 66, u))
    sp = props.chica_hold_bib(hl=tuple(int(v) for v in hl), hr=tuple(int(v) for v in hr), stain=stain, wet=1.0 if scrub else 0.15, jaw=0 if not done else 2)
    pl(bg, sp, X, FY, S); shadow(bg, X, FY, 56); d = ImageDraw.Draw(bg)
    if scrub:                                              # bolhas de sabão
        for i in range(7):
            p = (t * .7 + i * .147) % 1.0; bx = 118 + 38 * math.sin(i * 2.1 + t); by = 300 - 110 * p; r = 2 + (i % 3)
            d.ellipse([bx - r, by - r, bx + r, by + r], outline=(240, 250, 255, 220), fill=(200, 230, 255, 70)); d.point((bx - 1, by - 1), fill=(255, 255, 255, 255))
    if done:                                               # babador limpinho: brilhos
        for i, (ox, oy) in enumerate(((-34, -20), (30, -30), (-10, -48), (40, 0))):
            s_ = int(1 + 2 * abs(math.sin(t * 9 + i * 1.7))); x0 = 118 + ox; y0 = 235 + oy
            d.line([x0 - s_, y0, x0 + s_, y0], fill=(255, 255, 255, 255)); d.line([x0, y0 - s_, x0, y0 + s_], fill=(255, 255, 255, 255))
    tag(bg, t, 28.3, 33.6, "SUSPEITO 3", "CHICA", (255, 214, 64))
    if 31.0 <= t < 33.6: pxtext(bg, "ALIBI: COZINHA", 135, 60, 1, (255, 230, 120), (40, 30, 0))
    return vig(bg, .25)

# ================================================================ cena 6: a pergunta (37,7 - 46,1) e 7: contagem (46,1 - 48,2)
OFF_BG = None
def office_bg():
    global OFF_BG
    if OFF_BG is None: OFF_BG = bgs.office().copy()
    return OFF_BG.copy()
def polas(bg, t, alive=(1, 1, 1), t0=0.0, dim=None):
    d = ImageDraw.Draw(bg)
    pts = [(px + 19, py + 1) for _, _, px, py, _ in R.PH]; d.line(pts, fill=(200, 40, 50), width=1)
    for who, name, px, py, _ in R.PH:
        if who not in R._POL: R._POL[who] = R.polaroid(who, name)
        P = R._POL[who]; bg.alpha_composite(P, (px, py))
def pill(im, x, y, w, label, col, icon, ico_col, u):
    if u < 0: return
    y += bounce(u); sc = 1.0
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle([x, y, x + w, y + 20], 8, fill=col + (255,), outline=(255, 255, 255, 255)); pat(d, icon, x + 6, y + 6, ico_col, 1)
    im.alpha_composite(L); pxtext(im, label, x + 12 + (w - 12) // 2 + 4, y + 10, 1, WHITE, (0, 0, 0))
def sc_ask(t):
    bg = office_bg(); polas(bg, t); d = ImageDraw.Draw(bg)
    mic = True; hl = arms.idle(t, -1); hr = arms.idle(t, 1)
    if LK - .4 <= t < V3S + 1.0: hr = arms.track(t, [(LK - .4, hr), (LK - .1, (104, 70)), (V3S + .9, (104, 70 + (3 if (t % .5) < .25 else 0)))])
    fk = dict(hands=(arms.clamp(-1, hl), arms.clamp(1, hr)), tilt=int(round(3 * math.sin(t * 1.8))), eyes="on", mic=mic, jaw=3 if int(t * 5) % 2 else 0, lean=0)
    pl(bg, spr('freddy', **fk), 150, 352, .85)
    # ponto de interrogação gigante entre as fotos e o título
    if t >= QR:
        u = t - QR; pxtext(bg, "QUEM ROUBOU?", 135, 98 + bounce(u), 3, GOLD, (140, 10, 20), (0, 0, 0))
    if t < 39.0: pass
    pill(bg, 12, 36, 62, "LIKE", (200, 30, 70), HEART, WHITE, t - LK)
    pill(bg, 80, 36, 96, "INSCREVA-SE", (210, 30, 30), BELL, (255, 230, 80), t - IN)
    pill(bg, 182, 36, 76, "COMENTE", (30, 110, 200), BUBBLE, WHITE, t - CM)
    if V3S <= t < 46.1:                                      # barra de três segundos
        d = ImageDraw.Draw(bg); f = 1 - (t - V3S) / (46.1 - V3S); d.rectangle([20, 24, 250, 30], fill=(20, 10, 30, 255), outline=(255, 255, 255, 255)); d.rectangle([21, 25, 21 + int(228 * f), 29], fill=(255, 70, 70, 255))
    return vig(bg, .3)
def sc_count(t):
    bg = office_bg(); polas(bg, t); a = np.array(bg.convert('RGB')).astype(float) * .45; a[..., 0] += 40; bg = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
    n = 3 if t < C2 else (2 if t < C1 else 1); t0 = {3: C3, 2: C2, 1: C1}[n]; u = t - t0
    k = max(14, int(34 * math.exp(-u * 9) + 14)); jx = int(2 * math.sin(u * 60)) if u < .2 else 0
    pxtext(bg, str(n), 135 + jx, 190, k, (255, 214, 64), (150, 10, 20), (0, 0, 0))
    d = ImageDraw.Draw(bg); R_ = 70 + int(40 * u)
    a_ = max(0, 200 - int(400 * u)); d.ellipse([135 - R_, 190 - R_, 135 + R_, 190 + R_], outline=(255, 214, 64, a_), width=3)
    return vig(bg, .5)

# ================================================================ cenas 8-12: rebobinar, câmera da sala de jogos, refeitório
def hudtime(t):
    """relógio da câmera na sala de jogos: 16:20 em tempo real e depois acelerado até 16:59"""
    if t < 57.0: m, s = 20, int((t - 51.3) * 1.0)
    elif t < 63.46: m = 20 + 39 * ease((t - 57.0) / 6.46); s = (m % 1) * 60; m = int(m)
    else: m, s = 59, int((t - 63.46) * 3.5)
    return (m, int(s)) if m < 60 else (59, 59)
def rewind_time(t):
    u = cl((t - 48.35) / 2.6); sec = int(3600 * (1 - ease(u)) + 0); return 17 if sec > 2400 else 16, (60 - sec // 60 - 0) % 60
def cam_game(t):
    m, s = hudtime(t); clock = "16:%02d" % m
    im = game_room(t, clock)
    z = 1.0; cx, cy = 135, 240
    if t < 53.6: z = 1.12; cx, cy = 135, 245
    elif t < 56.95:
        u = ease((t - 53.6) / 1.4) if t < 55.0 else 1 - ease((t - 56.2) / .75)
        z = lerp(1.12, 2.45, cl(u)); cx = lerp(135, 108, cl(u)); cy = lerp(245, 158, cl(u))
    elif t < 63.4: z = 1.35; cx, cy = 150, 262
    elif t < 65.5: z = lerp(1.35, 1.15, ease((t - 63.4) / 2)); cx, cy = 150, 262
    else: z = 1.15; cx, cy = 165, 260
    im = cam_crop(im, z, cx, cy); im = R.camfx(im, t, int(t * 30)); hud(im, "CAM 02 SALA DE JOGOS", "16:%02d:%02d" % (m, s), t, Y=62)
    return im
def sc_rewind(t):
    u = t - 48.29; tr = 48.35 + u * 0.0
    p = cl((t - 48.35) / 2.55); tt = lerp(63.0, 51.3, ease(p))                          # a cena anda para trás
    mm = int(lerp(59, 20, ease(p)));
    im = cam_crop(game_room(tt, "16:%02d" % max(20, mm)), 1.12, 135, 245); im = R.camfx(im, t, int(t * 30))
    a = np.array(im).astype(float); rng = np.random.RandomState(int(t * 30))
    for _ in range(5): y0 = rng.randint(0, 460); h = rng.randint(6, 30); a[y0:y0 + h] = np.roll(a[y0:y0 + h], rng.randint(-30, 30), axis=1) * 1.2 + 20
    a += rng.normal(0, 14, a.shape[:2])[..., None]; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(im); d.polygon([(30, 62), (30, 78), (18, 70)], fill=(240, 240, 240, 255)); d.polygon([(46, 62), (46, 78), (34, 70)], fill=(240, 240, 240, 255))
    pxtext(im, "REW", 76, 70, 2, (240, 240, 240), (0, 0, 0))
    hud(im, "CAM 02 SALA DE JOGOS", "%02d:%02d:%02d" % (17 if p < .35 else 16, int(lerp(0, 59, 1 - ease(p))) % 60 if p < .35 else int(lerp(59, 20, ease(p))), int(t * 97) % 60), t, Y=62)
    return im
def sc_thief(t):
    tl = .9 + (t - 68.72)
    im = V3.scene1(tl); im, z, x0, y0 = V3.cam_view(im, tl); im = R.camfx(im, t, int(t * 30)); hud(im, "CAM 03 REFEITORIO", "17:00:%02d" % int(max(0, t - 68.72)), t)
    return im

# ================================================================ cena 13: revelação e 14: encerramento
def rays(t, cx=135, cy=250):
    L = Image.new('RGBA', (270, 480), (0, 0, 0, 0)); d = ImageDraw.Draw(L); n = 16
    for i in range(n):
        a0 = (i / n) * 2 * math.pi + t * .35; a1 = a0 + math.pi / n
        d.polygon([(cx, cy), (cx + 500 * math.cos(a0), cy + 500 * math.sin(a0)), (cx + 500 * math.cos(a1), cy + 500 * math.sin(a1))], fill=(120, 60, 200, 80))
    return L
def sc_reveal(t):
    u = t - 74.1
    bg = Image.new('RGBA', (270, 480), (40, 14, 70, 255)); bg.alpha_composite(rays(t)); d = ImageDraw.Draw(bg)
    for r, c in ((200, (70, 30, 120, 60)), (140, (110, 60, 170, 60)), (90, (170, 120, 230, 60))): d.ellipse([135 - r, 270 - r, 135 + r, 270 + r], fill=c)
    d.ellipse([60, 322, 210, 346], fill=(5, 2, 12, 150))
    hl = (30, 112); hr = arms.track(t, [(74.1, (100, 122)), (74.5, (96, 100))]); Xb, Yb, S = 135, 336, .95
    kw = dict(hands=(arms.clamp(-1, hl), arms.clamp(1, hr)), eyes="glow" if u < .4 else "on", jaw=2, tilt=int(round(2 * math.sin(t * 3))), lean=0)
    hood(d, 205, 335)
    pl(bg, spr('bonnie', **kw), Xb, Yb, S)
    hnd = (Xb + (arms.clamp(1, hr)[0] - 70) * S, Yb + (arms.clamp(1, hr)[1] - 188) * S); props.cupcake_k(ImageDraw.Draw(bg), hnd[0] + 1, hnd[1] - 2, 1.15)
    for i in range(14):                                                     # confete
        p = (t * .6 + i * .0713) % 1.0; cxx = (i * 53) % 260 + 5 + 6 * math.sin(t * 4 + i); cyy = -10 + 500 * p; col = [(255, 214, 64, 255), (255, 90, 160, 255), (90, 220, 255, 255), (140, 255, 140, 255)][i % 4]
        d.rectangle([cxx, cyy, cxx + 3, cyy + 3], fill=col)
    k = 6 if u > .12 else 9
    pxtext(bg, "BONNIE", 135 + (int(3 * math.sin(u * 50)) if u < .3 else 0), 62 + bounce(u), k, (255, 232, 70), (150, 10, 20), (0, 0, 0))
    if u > .35: pxtext(bg, "ROUBOU O CUPCAKE!", 135, 100 + bounce(u - .35), 2, WHITE, (20, 0, 40), (0, 0, 0))
    return vig(bg, .35)
def sc_end(t):
    u = t - 75.5; bg = office_bg(); polas(bg, t); d = ImageDraw.Draw(bg)
    for who, name, px, py, _ in R.PH:                      # X nos inocentes e carimbo no culpado
        if who != 'bonnie':
            d.line([px + 4, py + 6, px + 34, py + 34], fill=(200, 30, 40, 255), width=3); d.line([px + 34, py + 6, px + 4, py + 34], fill=(200, 30, 40, 255), width=3)
    if u > .15:
        s = Image.new('RGBA', (54, 15), (255, 255, 255, 235)); ImageDraw.Draw(s).rectangle([0, 0, 53, 14], outline=(230, 30, 40, 255), width=2); pxtext(s, "CULPADO", 27, 8, 1, (230, 30, 40), None); s = s.rotate(12, expand=True, resample=Image.NEAREST)
        sc = 1 + .6 * math.exp(-(u - .15) * 12); s = s.resize((int(s.width * sc), int(s.height * sc)), NE); bg.alpha_composite(s, (66 + 19 - s.width // 2, 150 - s.height // 2))
    hr = arms.idle(t, 1); hl = arms.idle(t, -1)
    if u > .9: hr = arms.track(t, [(76.4, hr), (76.7, (108, 74)), (79.1, (108, 74 + (3 if (t % .5) < .25 else 0)))])
    pl(bg, spr('freddy', hands=(arms.clamp(-1, hl), arms.clamp(1, hr)), eyes="on", mic=True, jaw=3 if int(t * 5) % 2 else 0, tilt=int(round(2 * math.sin(t * 2)))), 150, 352, .85)
    if t >= 77.6:                                          # comente: balão e coração pulsando
        v = t - 77.6; pill(bg, 60, 38, 150, "COMENTE AQUI!", (30, 110, 200), BUBBLE, WHITE, v)
    pill(bg, 14, 36, 0, "", (0, 0, 0), HEART, WHITE, -1)
    for i in range(5):
        if t >= 76.0:
            p = ((t - 76.0) * .5 + i * .2) % 1.0; hx_ = 40 + i * 48 + 8 * math.sin(p * 6 + i); hy_ = 250 - 150 * p; pat(d, HEART, int(hx_), int(hy_), (255, 80, 120, int(255 * (1 - p))), 1)
    return vig(bg, .3)

# ================================================================ roteiro de cenas
def scene(t):
    if t < 20.93: return sc_foxy(t), 'x'
    if t < 27.9: return sc_bonnie_susp(t), 'x'
    if t < 37.73: return sc_chica(t), 'x'
    if t < 46.11: return sc_ask(t), 'x'
    if t < 48.29: return sc_count(t), 'x'
    if t < 51.3: return sc_rewind(t), 'x'
    if t < 68.72: return cam_game(t), 'cam'
    if t < 74.05: return sc_thief(t), 'cam'
    if t < 75.5: return sc_reveal(t), 'x'
    return sc_end(t), 'x'
CUTS = [13.0, 20.93, 27.92, 37.73, 46.11, 48.29, 51.3, 68.72, 74.1, 75.5]
def glitch_amount(t):
    for lo, hi, g in ((48.29, 50.9, .8), (51.3, 51.5, .7), (56.95, 57.15, .6), (63.40, 63.5, .6), (65.2, 65.3, .4), (66.9, 67.0, .4), (68.72, 68.9, .9), (73.64, 73.74, .5), (73.9, 74.05, 1.0)):
        if lo <= t < hi: return g
    return 0.
R.glitch_amount = glitch_amount
def frame(n):
    tn = T0 + n / FPS; t = O(tn); im, kind = scene(t); im = im.convert('RGB')
    for c in CUTS:                                                # clarão curto em cada corte (menos o primeiro, que sai do preto)
        if c > 13.0 and c <= t < c + .16 and c not in (51.3, 68.72): im = Image.blend(Image.new('RGB', im.size, (255, 255, 255)), im, ease((t - c) / .16))
    im = fade_in(im, tn, 13.0, .3)
    if tn > TEND - .25: im = Image.blend(im, Image.new('RGB', im.size, (0, 0, 0)), cl((tn - (TEND - .25)) / .25))
    if 74.05 <= t < 74.2: im = Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), 1 - (t - 74.05) / .15)       # flash da revelação
    big = im.resize((1080, 1920), NE).convert('RGBA'); big = R.subs(big, tn); return R.wmark(big, tn)

# ================================================================ áudio completo (0 - TEND)
SR = 44100; NS = int(TEND * SR); TT = np.arange(NS) / SR
def load(f): return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).copy()
def put(mix, x, t0, g=1.0):
    i0 = int(t0 * SR)
    if i0 >= NS or i0 < 0: return
    n = min(len(x), NS - i0); mix[i0:i0 + n] += x[:n] * g
def pk(x): return max(np.percentile(np.abs(x), 99.5), 1e-6)
def build_audio():
    v = load(R.NARR); v = np.pad(v, (0, max(0, NS - len(v))))[:NS]; v = v / pk(v[:int(13 * SR)])
    env = np.convolve(np.abs(v), np.ones(int(.12 * SR)) / int(.12 * SR), 'same'); vd = np.clip(env / .18, 0, 1)
    duck_m = 1 - .55 * vd; duck_s = 1 - .35 * vd                                    # trilha e efeitos abaixam um pouco sob a voz
    m = load(ELV + 'musica_misterio.mp3'); m = m / pk(m[:int(13 * SR)]); xf = int(1.5 * SR); mus = m.copy()
    while len(mus) < NS + SR: a = mus[-xf:] * np.linspace(1, 0, xf) + m[:xf] * np.linspace(0, 1, xf); mus = np.concatenate([mus[:-xf], a, m[xf:]])
    mus = mus[:NS]; mus_g = np.where(TT < 13, .30, .26) * np.clip(TT / .8, 0, 1)
    mix = v * .60 + mus * duck_m * mus_g
    S = lambda k, d=ELV, p='sfx_': load(d + f'{p}{k}.mp3'); sn = lambda x: x / pk(x); V4 = HERE + '/../audio/v4/'
    sf = {k: sn(S(k)) for k in ('passos', 'sting', 'glitch_cam', 'pegar_cupcake', 'whoosh', 'boom', 'cadeira_tremolo', 'contagem', 'flash', 'gameover', 'pop', 'relogio', 'rewind', 'riser')}
    nw = {k: sn(S(k, V4, '')) for k in ('foxy_afiar_suave', 'arcade_jogando', 'arcade_botao', 'bonnie_raiva', 'chica_lavando', 'revelacao', 'tensao_investigacao', 'final_pop')}
    # --- parte 1 (idêntica à v3)
    put(mix, sf['sting'], .02, .30)
    ons = [0.16, 1.18, 2.17, 3.08, 4.06, 4.97, 5.98, 6.98, 8.05, 9.02]; p = sf['passos']; steps = [sn(p[int(o * SR):int((o + .55) * SR)]) for o in ons]
    for k, t0 in enumerate([1.15 + .55 * i for i in range(6)] + [6.85 + .55 * i for i in range(3)]): put(mix, steps[k % len(steps)], t0, .55 if t0 < 4.3 or t0 > 6.8 else 0)
    put(mix, sf['pegar_cupcake'], V3.GRAB_T - .08, .55); put(mix, sf['glitch_cam'], 8.92, .45); put(mix, sf['whoosh'], 9.05, .55)
    put(mix, sf['glitch_cam'][:int(.25 * SR)], 5.93, .18); put(mix, sf['glitch_cam'][:int(.25 * SR)], 7.34, .18)
    t = np.arange(int(1.0 * SR)) / SR; put(mix, (.35 * np.sin(2 * np.pi * 48 * t) * np.exp(-t * 5) + .1 * np.sin(2 * np.pi * 96 * t) * np.exp(-t * 8)), 8.95, .9)
    for _, _, _, _, t0 in R.PH:
        t = np.arange(int(.25 * SR)) / SR; put(mix, .3 * np.sin(2 * np.pi * 140 * t) * np.exp(-t * 20) + .12 * np.sin(2 * np.pi * 1400 * t) * np.exp(-t * 40), t0, .5)
    gate = np.clip((R.CUT - TT) / .05, 0, 1) * np.clip((TT - .4) / .3, 0, 1); mix += gate * (.020 * np.sin(2 * np.pi * 60 * TT) + .010 * np.sin(2 * np.pi * 120 * TT))
    # --- cenas 3 em diante. Tempos no "relógio antigo" passam por N(); os da fala usam o tempo real das palavras
    fx = np.zeros(NS); P = lambda x, t0, g=1.0: put(fx, x, N(t0), g); PT = lambda x, tn, g=1.0: put(fx, x, tn, g)
    P(sf['whoosh'], 13.0, .45)
    P(nw['foxy_afiar_suave'], 15.3, .30); P(nw['foxy_afiar_suave'], 18.0, .26)                         # gancho: som suave (antes era agudo e alto)
    P(sf['whoosh'], 20.9, .45); P(nw['arcade_jogando'], 21.1, .30); P(nw['arcade_jogando'], 24.9, .24)
    for t0 in (21.4, 23.0, 24.6, 26.2): P(nw['arcade_botao'][:int(1.2 * SR)], t0, .30)                  # botões no ritmo das mãos
    P(sf['whoosh'], 27.9, .45); P(nw['chica_lavando'], 30.0, .40); P(sf['pop'], 33.05, .30)
    P(sf['whoosh'], 37.73, .35)
    for w_ in (LK, IN, CM): PT(sf['pop'], O_inv(w_), .22)                                              # like / inscreva-se / comente
    for w_ in (C3, C2, C1): PT(sf['contagem'], O_inv(w_), .26)
    P(sf['rewind'], 48.4, .22)
    P(sf['whoosh'], 51.2, .45); P(nw['arcade_jogando'], 51.5, .22); P(nw['arcade_jogando'], 54.8, .18)
    for t0 in (51.7, 53.2): P(nw['arcade_botao'][:int(1.2 * SR)], t0, .24)
    P(sf['relogio'], 54.0, .45)
    tn_ = nw['tensao_investigacao']
    for k in range(3): P(tn_, 52.0 + k * 9.6, .30 if k < 2 else .22)                                       # trilha de investigação
    for (a, b), i in zip(((58.4, 59.4), (60.1, 61.0), (61.7, 63.0)), range(3)):
        P(sf['gameover'], a, .60); P(nw['bonnie_raiva'], a + .2, .50 + .08 * i)
        if i: P(nw['arcade_botao'][:int(.8 * SR)], a + .1, .45)
    P(sf['cadeira_tremolo'], 65.2, .60)
    for k in range(7): P(steps[(k + 3) % len(steps)], 65.8 + k * .5, .50)
    P(sf['pegar_cupcake'][:int(.5 * SR)], 66.9, .50); P(sf['whoosh'], 68.6, .50)
    for k in range(6): P(steps[k % len(steps)], 69.7 + k * .55, .45 if k < 4 else .35)
    P(sf['glitch_cam'], 68.72, .40)
    P(sf['riser'], 72.9, .45); P(sf['pegar_cupcake'], 73.84, .45); P(sf['flash'], 74.03, .7)
    P(sf['boom'], 74.05, .80); P(nw['revelacao'], 74.05, .70)
    t = np.arange(int(1.0 * SR)) / SR; P((.35 * np.sin(2 * np.pi * 48 * t) * np.exp(-t * 5)), 74.05, .8)
    P(sf['whoosh'], 75.5, .45); P(nw['final_pop'], 75.55, .60); P(sf['pop'], 77.6, .45)
    reg = np.clip(np.minimum((TT - 33.85) / .3, (49.6 - TT) / .3), 0, 1); fx *= (1 - .45 * reg)               # trecho 34-49 s (pergunta, contagem, sussurro): efeitos bem mais discretos
    mix += fx * np.where(TT < 13.0, 1.0, duck_s)
    mix[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR))
    w = wave.open(SCR + '/mix4_raw.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes()); w.close()

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'frames':
        for tt in sys.argv[2:]: frame(int(round((float(tt) - T0) * FPS))).save(f'{SCR}/h_{tt}.png')
        sys.exit()
    os.makedirs(OUT, exist_ok=False); build_audio()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', SCR + '/mix4_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89', '-ar', '44100', '-ac', '2', SCR + '/mix4_norm.wav'], check=True)
    NF = int(round((TEND - T0) * FPS)); vid = f'{OUT}/parte2_video.mp4'
    p = subprocess.Popen(['ffmpeg', '-n', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(FPS), '-i', '-', '-an',
                          '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
    for n in range(NF): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait()
    open(f'{OUT}/list.txt', 'w').write(f"file '{os.path.abspath(HERE + '/runs/run3_v3/cupcake_v3_parte1.mp4')}'\nfile '{os.path.abspath(vid)}'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/list.txt', '-i', SCR + '/mix4_norm.wav', '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{OUT}/cupcake_final.mp4'], check=True)
    print('ok', OUT)
