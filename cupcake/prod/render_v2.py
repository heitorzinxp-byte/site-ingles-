#!/usr/bin/env python3
"""Cupcake v2 — prévia das cenas 1 e 2 (0-13 s) com a narração ágil (1,18x, pausas encurtadas).
Novidades: camadas (ladrão atrás da mesa), braços por IK com comprimento real, gancho com teaser, legendas novas, trilha sonora."""
import sys, os, math, json, subprocess, wave
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/lib')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from cupgfx import *
import props, arms, dining_room, bgs
from pxfont import pxtext

FPS = 30; DUR = float(os.environ.get('DUR', 13.0)); NF = int(round(DUR * FPS))
RUN = os.environ.get('RUN', 'run2_v2'); OUT = f'{HERE}/runs/{RUN}'
SCR = '/tmp/claude-0/s/725701429072/scratchpad/cup2'; os.makedirs(SCR, exist_ok=True)
NARR = HERE + '/../audio/narracao_heitor_v2_agil.wav'
NE = Image.NEAREST
WORDS = json.load(open(HERE + '/palavras_v2.json'))
PLATE = (125, 259); CUT = 9.15

def lin(t, K): return kf(t, K, e=lambda u: cl(u))
def pl(im, sp, x, fy, s, flip=False, alpha=255):
    if flip: sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
    w, h = max(1, int(140 * s)), max(1, int(200 * s)); sp = sp.resize((w, h), NE)
    if alpha < 255: sp = sp.copy(); sp.putalpha(sp.getchannel('A').point(lambda v: v * alpha // 255))
    im.alpha_composite(sp, (int(x - w / 2), int(fy - 188 * s)))

# ------------------------------------------------ camadas do refeitório
FULL = dining_room.dining().convert('RGBA'); NOMAIN = dining_room.dining(skip=('main',)).convert('RGBA')
_diff = (np.abs(np.array(FULL).astype(int) - np.array(NOMAIN).astype(int)).sum(2) > 0); _diff[:264] = False
OCC = FULL.copy(); OCC.putalpha(Image.fromarray((_diff * 255).astype(np.uint8)))   # frente da mesa principal: oculta o ladrão que passa atrás

# ------------------------------------------------ ladrão (cena 1)
WALK_IN = [(1.90, (205, 186, .30)), (2.90, (176, 234, .42)), (4.30, (154, 284, .55))]
WALK_OUT = [(6.70, (154, 284, .55)), (8.30, (205, 186, .30))]
GRAB_T, LIFT_T = 5.95, 6.50
def thief_state(t):
    if t < 1.9 or t > 8.35: return None
    walking = (1.9 <= t < 4.3) or (6.7 <= t < 8.35)
    if t < 4.3: x, fy, s = lin(t, WALK_IN)
    elif t < 6.7: x, fy, s = 154, 284, .55
    else: x, fy, s = lin(t, WALK_OUT)
    ph = math.sin(t * 2 * math.pi / .56); step = (1 if ph > 0 else -1) if walking else 0; sw = ph * 6 if walking else 0
    back = t >= 6.65
    tilt = int(round(lin(t, [(4.40, 0), (4.60, -5), (4.85, -5), (4.95, 5), (5.15, 5), (5.25, 0)]))) if 4.4 <= t < 5.25 else (3 if 6.0 <= t < 6.6 else 0)
    if walking: hl = arms.clamp(-1, (34, 128 + sw)); hr = arms.clamp(1, (106, 128 - sw))
    else:
        base_r = arms.idle(t, 1, amp=1.2)
        if t < 5.2: hl = arms.idle(t, -1, amp=1.2)
        elif t < GRAB_T: hl = arms.track(t, [(5.2, (34, 128)), (5.50, (32, 110)), (GRAB_T, (22, 138))])
        elif t < 6.75: hl = arms.track(t, [(GRAB_T, (22, 138)), (6.50, (52, 104))])
        else: hl = (36, 118)
        hl = arms.clamp(-1, hl); hr = arms.clamp(1, base_r if t < 5.2 or t > 6.6 else (100, 124))
    alpha = 255 if t < 2.3 else 255
    if t < 2.3: alpha = int(255 * (t - 1.9) / .4)
    if t > 7.8: alpha = int(255 * max(0, (8.35 - t) / .55))
    kw = dict(step=step, tilt=tilt, hands=(hl, hr), back=back)
    return kw, x, fy, s, alpha, (x + (hl[0] - 70) * s, fy + (hl[1] - 188) * s)

def scene1(t):
    bg = FULL.copy(); ts = thief_state(t)
    if ts:
        kw, x, fy, s, al, hand = ts
        base = FULL.copy()            # fundo completo, ladrão por cima, e só então a frente da mesa (camadas)
        pl(base, spr('thief', **kw), x, fy, s, alpha=al); base.alpha_composite(OCC); bg = base
    d = ImageDraw.Draw(bg)
    if t < GRAB_T: props.cupcake_k(d, PLATE[0], PLATE[1], .85)
    elif ts and t < 8.3: props.cupcake_k(d, hand[0], hand[1] + 3 * ts[3] / .55, .85 * ts[3] / .55)
    return bg

# ------------------------------------------------ efeitos de câmera
_yy, _xx = np.mgrid[0:480, 0:270]
VIG = (1 - 0.55 * np.clip(((_xx - 135) / 150.) ** 2 + ((_yy - 240) / 270.) ** 2, 0, 1) ** 1.2)[..., None]
def glitch_amount(t):
    for lo, hi, g in ((0.0, 1.0, .55), (1.0, 1.3, .9), (5.94, 6.04, .5), (7.35, 7.47, .5), (8.95, 9.35, .9)):
        if lo <= t < hi: return g
    return 0.
def camfx(im, t, n):
    a = np.array(im.convert('RGB')).astype(float); rng = np.random.RandomState(n * 7 + 3)
    g = (a[..., 0] * .3 + a[..., 1] * .55 + a[..., 2] * .15)[..., None]
    a = (a * .38 + g * np.array([.78, 1.0, .86]) * .62) * 1.18; a[::2] *= .9; a *= VIG
    a += rng.normal(0, 7, a.shape[:2])[..., None]; yb = int((t * 46) % 520) - 20; a[max(0, yb):max(0, yb + 12)] *= .92
    gl = glitch_amount(t)
    if gl:
        for _ in range(int(4 + 9 * gl)):
            y0 = rng.randint(0, 470); h = rng.randint(4, 22); sh = rng.randint(-int(8 + 40 * gl), int(8 + 40 * gl))
            a[y0:y0 + h] = np.roll(a[y0:y0 + h], sh, axis=1); a[y0:y0 + h] += rng.randint(-20, 40)
        a[..., 0] = np.roll(a[..., 0], 3, axis=1); a[..., 2] = np.roll(a[..., 2], -3, axis=1)     # separação RGB
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def cam_hud(im, t):
    d = ImageDraw.Draw(im); col = (210, 235, 215); sec = int(max(0, t - 1.3)) if t >= 1.3 else 0
    pxtext(im, "CAM 03 REFEITORIO", 76, 103, 1, col, (0, 20, 10)); pxtext(im, "17:00:%02d" % sec, 232, 103, 1, col, (0, 20, 10))
    if int(t * 2) % 2 == 0: d.ellipse([209, 111, 215, 117], fill=(235, 40, 40))
    pxtext(im, "REC", 232, 114, 1, (235, 60, 60), (30, 0, 0))
def cam_view(im, t):
    u = ease(cl((t - 7.3) / 1.7)); z = lerp(1.4, 1.95, u); cx = lerp(150, 125, u); cy = lerp(238, 262, u)
    w, h = 270 / z, 480 / z; x0 = min(max(0, cx - w / 2), 270 - w); y0 = min(max(0, cy - h / 2), 480 - h)
    return im.crop((int(round(x0)), int(round(y0)), int(round(x0 + w)), int(round(y0 + h)))).resize((270, 480), NE), z, int(round(x0)), int(round(y0))

# ------------------------------------------------ cena 2: Freddy
def polaroid(who, name):
    P = Image.new("RGBA", (38, 48), (0, 0, 0, 0)); d = ImageDraw.Draw(P)
    d.rectangle([0, 0, 37, 47], fill=(236, 232, 220), outline=(120, 110, 90)); d.rectangle([2, 2, 35, 37], fill=(22, 20, 34))
    P.alpha_composite(spr(who).crop((36, 0, 104, 66)).resize((34, 33), NE), (2, 4)); pxtext(P, name, 19, 43, 1, (60, 40, 40)); d.ellipse([16, -1, 22, 4], fill=(210, 40, 50), outline=(110, 10, 20))
    return P
PH = [("foxy", "FOXY", 24, 118, 10.90), ("bonnie", "BONNIE", 66, 116, 11.25), ("chica", "CHICA", 108, 118, 11.62)]
_POL = {}
FX, FFY, FS = 150, 352, .85
def scene2(t):
    bg = bgs.office().copy(); d = ImageDraw.Draw(bg)
    pts = [(px + 19, py + 1) for _, _, px, py, t0 in PH if t >= t0 + .12]
    if len(pts) > 1: d.line(pts, fill=(200, 40, 50), width=1)
    for who, name, px, py, t0 in PH:
        if t < t0: continue
        if who not in _POL: _POL[who] = polaroid(who, name)
        u = t - t0; sc = 1 + .35 * math.exp(-u * 11) * math.cos(u * 26) if u < .5 else 1.0; sc = .2 + 9 * u if u < .02 else max(.2, min(sc, 1.5))
        w, h = max(2, int(38 * sc)), max(2, int(48 * sc)); bg.alpha_composite(_POL[who].resize((w, h), NE), (px + 19 - w // 2, py))
    # braços: balanço ocioso -> mão no queixo (cotovelo para fora) -> aponta, varrendo as três fotos com o braço esquerdo
    mic = True; lean = 0
    hl = arms.idle(t, -1); hr = arms.idle(t, 1)
    if 9.55 <= t < 10.85: hr = arms.track(t, [(9.55, hr), (9.85, (86, 68)), (10.85, (86, 68 + (1 if (t % .7) < .35 else 0)))])
    if t >= 10.85: hr = arms.track(t, [(10.85, (86, 68)), (11.15, (104, 124))]) if t < 11.15 else arms.idle(t, 1)
    if t >= 10.75:
        mic = False; lean = -2
        keys = [(10.75, (34, 128)), (11.05, arms.point(-1, 56)), (11.30, arms.point(-1, 56)), (11.50, arms.point(-1, 72)), (11.70, arms.point(-1, 72)), (11.90, arms.point(-1, 90)),
                (12.45, arms.point(-1, 90)), (12.85, (34, 128))]
        hl = arms.track(t, keys)
    tilt = int(round(lin(t, [(9.2, 0), (9.6, -3), (10.7, 3), (11.0, -4), (12.4, -4), (12.9, 0)])))
    fk = dict(hands=(arms.clamp(-1, hl), arms.clamp(1, hr)), tilt=tilt, eyes="on", mic=mic, jaw=0, lean=lean)
    pl(bg, spr('freddy', **fk), FX, FFY, FS)
    return bg

# ------------------------------------------------ legendas (TTF, karaokê)
SUBF = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", 78)
KW = {'cinco': (255, 214, 64), 'encapuzado': (255, 214, 64), 'cupcake': (255, 120, 190), 'roubou': (255, 84, 84), 'chica': (255, 214, 64),
      'capuz': (255, 214, 64), 'freddy': (255, 214, 64), 'suspeitos': (255, 84, 84), 'investigar': (255, 214, 64), 'misterioso': (255, 214, 64)}
def key_of(w): return ''.join(ch for ch in w.lower() if ch.isalpha())
def build_chunks():
    ws = [w for w in WORDS if w['s'] < DUR + .3]; ch = []; cur = []
    for w in ws:
        if cur and len(' '.join(x['w'] for x in cur + [w])) > 17: ch.append(cur); cur = []
        cur.append(w)
        if w['w'][-1] in ',.!?…' or w['w'].endswith('...') or len(cur) >= 3: ch.append(cur); cur = []
    if cur: ch.append(cur)
    out = []
    for i, c in enumerate(ch):
        nxt = ch[i + 1][0]['s'] - .02 if i + 1 < len(ch) else 99; out.append((c[0]['s'] - .04, min(c[-1]['e'] + .25, nxt), c))
    return out
CHUNKS = build_chunks()
def subs(big, t):
    cur = next((c for s0, e0, c in CHUNKS if s0 <= t < e0), None)
    if not cur: return big
    s0 = next(s0 for s0, e0, c in CHUNKS if c is cur); pop = 1 + .14 * math.exp(-(t - s0) * 14)
    d0 = ImageDraw.Draw(Image.new('L', (1, 1))); sp = d0.textlength(' ', font=SUBF); ws = [d0.textlength(w['w'].upper(), font=SUBF) for w in cur]
    tw = sum(ws) + sp * (len(cur) - 1); L = Image.new('RGBA', (1080, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(L); x = 540 - tw / 2
    for w, wd in zip(cur, ws):
        k = key_of(w['w']); col = KW.get(k, (255, 255, 255))
        if w['s'] <= t < w['e'] + .05 and k not in KW: col = (255, 236, 150)           # palavra falada agora
        d.text((x, 108 + 7), w['w'].upper(), font=SUBF, fill=(0, 0, 0, 150), anchor='lm', stroke_width=10, stroke_fill=(0, 0, 0, 150))
        d.text((x, 108), w['w'].upper(), font=SUBF, fill=col + (255,), anchor='lm', stroke_width=9, stroke_fill=(12, 8, 22, 255)); x += wd + sp
    if pop > 1.005: L = L.resize((int(1080 * pop), int(200 * pop)), Image.BICUBIC); L = L.crop(((L.width - 1080) // 2, (L.height - 200) // 2, (L.width - 1080) // 2 + 1080, (L.height - 200) // 2 + 200))
    big.alpha_composite(L, (0, 1385 - 100)); return big
HF = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", 128)
def hook_text(big, t):
    if t >= 1.15: return big
    rng = np.random.RandomState(int(t * 30)); jx, jy = rng.randint(-6, 7), rng.randint(-5, 6); u = t; pulse = .5 + .5 * math.sin(t * 22)
    L = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i, (txt, col) in enumerate((("QUEM ROUBOU", (255, 232, 70)), ("O CUPCAKE?", (255, 110, 190)))):
        y = 720 + i * 150
        d.text((540 + jx + 8, y + jy + 8), txt, font=HF, fill=(0, 0, 0, 200), anchor='mm', stroke_width=16, stroke_fill=(0, 0, 0, 200))
        d.text((540 + jx, y + jy), txt, font=HF, fill=col + (255,), anchor='mm', stroke_width=14, stroke_fill=(150, 10, 20, 255))
    if t > .9: L.putalpha(L.getchannel('A').point(lambda v: int(v * max(0, (1.15 - t) / .25))))
    big.alpha_composite(L); a = np.array(big).astype(float); a[..., 0] += pulse * 38; a[..., 1] -= pulse * 12; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

WMF = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 44)
def wmark(big, t):
    ph = (t % 30) / 15; f = ph if ph < 1 else 2 - ph; cy = int((120 + f * 170) * 4)
    L = Image.new("RGBA", big.size, (0, 0, 0, 0)); ImageDraw.Draw(L).text((540, cy), "heitorzinxp", font=WMF, fill=(214, 212, 222, 104), anchor="mm")
    return Image.alpha_composite(big, L).convert("RGB")

# ------------------------------------------------ quadro
def frame(n):
    t = n / FPS
    if t < CUT:
        ts = 6.3 if t < 1.0 else t                # gancho: teaser do final do roubo (ladrão com o cupcake) antes do "rewind"
        im = scene1(ts); im, z, x0, y0 = cam_view(im, ts if t >= 1.0 else 0)
        im = camfx(im, t, n); cam_hud(im, t)
        if 8.2 <= t < CUT and t >= 1.0:
            u = t - 8.2; k = 5; px = (PLATE[0] - x0) * z; py = (PLATE[1] - 44 - y0) * z + math.sin(t * 5) * 2
            pxtext(im, "?", px, py, k, (255, 214, 64), (60, 30, 0), (0, 0, 0))
    elif t < CUT + .10:
        rng = np.random.RandomState(n); im = Image.fromarray(rng.randint(40, 200, (480, 270, 1)).repeat(3, 2).astype(np.uint8))
    else:
        im = scene2(t).convert('RGB'); u = t - CUT - .10
        if u < .25: im = Image.blend(Image.new('RGB', im.size, (255, 255, 255)), im, ease(u / .25))
        vg = (1 - .35 * np.clip(((_xx - 135) / 150.) ** 2 + ((_yy - 240) / 270.) ** 2, 0, 1))[..., None]
        im = Image.fromarray(np.clip(np.array(im).astype(float) * vg, 0, 255).astype(np.uint8))
    big = im.resize((1080, 1920), NE).convert('RGBA'); big = hook_text(big, t); big = subs(big, t)
    if t > DUR - .25: big = Image.blend(big.convert('RGB'), Image.new('RGB', big.size, (0, 0, 0)), cl((t - (DUR - .25)) / .25)).convert('RGBA')
    return wmark(big, t)

# ------------------------------------------------ áudio: voz + SFX + trilha
SR = 44100; NS = int(DUR * SR); TT = np.arange(NS) / SR; RNG = np.random.RandomState(5)
def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def at(t0, dur, fn):
    i0 = int(t0 * SR); n = int(dur * SR); out = np.zeros(NS)
    if i0 >= NS: return out
    seg = fn(np.arange(n) / SR); i1 = min(NS, i0 + n); out[i0:i1] = seg[:i1 - i0]; return out
def tri(f, x): return 2 * np.abs(2 * ((f * x) % 1) - 1) - 1
def build_sfx():
    M = np.zeros(NS)
    # gancho: alarme em dois tons + subida + "rewind"
    for k in range(5): M += at(.02 + k * .2, .12, lambda x, k=k: .22 * np.sin(2 * np.pi * (880 if k % 2 == 0 else 660) * x) * (1 - x / .12))
    M += at(0, 1.0, lambda x: .12 * bp(RNG.normal(0, 1, len(x)), 600, 6000) * x)
    M += at(1.0, .3, lambda x: .20 * np.sin(2 * np.pi * np.cumsum(1800 - 1500 * x / .3) / SR * 1.0)[:len(x)] * (1 - x / .3))
    # zumbido da câmera
    gate = np.clip((CUT - TT) / .05, 0, 1) * np.clip((TT - 1.0) / .3, 0, 1)
    M += gate * (0.030 * np.sin(2 * np.pi * 60 * TT) + .015 * np.sin(2 * np.pi * 120 * TT) + .012 * bp(RNG.normal(0, 1, NS), 3000, 9000))
    def thud(t0, v): return at(t0, .16, lambda x: v * (.55 * np.sin(2 * np.pi * 78 * x) * np.exp(-x * 26) + .3 * np.exp(-x * 55) * bp(RNG.normal(0, 1, len(x)), 80, 500)))
    for t0 in np.arange(2.0, 4.3, .28): M += thud(t0, .16 + .5 * (lin(t0, WALK_IN)[2] - .30) / .25)
    for t0 in np.arange(6.8, 8.2, .28): M += thud(t0, .16 + .5 * (lin(t0, WALK_OUT)[2] - .30) / .25)
    M += at(GRAB_T - .02, .22, lambda x: .2 * np.exp(-x * 14) * bp(RNG.normal(0, 1, len(x)), 1200, 6000))
    M += at(GRAB_T + .02, .35, lambda x: .12 * np.sin(2 * np.pi * 1318 * x) * np.exp(-x * 12) + .05 * np.sin(2 * np.pi * 1976 * x) * np.exp(-x * 14))
    M += at(8.95, 1.0, lambda x: .35 * np.sin(2 * np.pi * 48 * x) * np.exp(-x * 5) + .1 * np.sin(2 * np.pi * 96 * x) * np.exp(-x * 8))
    M += at(CUT - .02, .16, lambda x: .22 * RNG.normal(0, 1, len(x)) * np.exp(-x * 14))
    for _, _, _, _, t0 in PH: M += at(t0, .25, lambda x: .3 * np.sin(2 * np.pi * 140 * x) * np.exp(-x * 20) + .12 * np.sin(2 * np.pi * 1400 * x) * np.exp(-x * 40))
    return M
def build_music():
    """trilha de mistério: pad em Lá menor com tremolo lento, batimento cardíaco que acelera, caixa de música esparsa e pizzicato na investigação"""
    M = np.zeros(NS); lfo = .75 + .25 * np.sin(2 * np.pi * .18 * TT); swell = np.clip((TT - .8) / 2.5, 0, 1)
    pad = lambda fs, A: sum(A * np.sin(2 * np.pi * f * TT + i) for i, f in enumerate(fs))
    root = np.where(TT < CUT, 1.0, 0.0)
    M += swell * lfo * (root * pad([55, 55.8, 82.4, 110.3], .05) + (1 - root) * pad([73.4, 74.0, 110, 146.8], .045))   # Am -> Dm
    # batimento cardíaco (acelera de 62 para 88 bpm até a revelação)
    t = 1.3;
    while t < CUT:
        bpm = lerp(62, 88, cl((t - 1.3) / 7.5)); beat = 60 / bpm
        M += at(t, .2, lambda x: .55 * np.sin(2 * np.pi * 52 * x) * np.exp(-x * 20)); M += at(t + beat * .28, .2, lambda x: .36 * np.sin(2 * np.pi * 46 * x) * np.exp(-x * 24)); t += beat
    # caixa de música (melodia de 2 frases) com eco
    mel = [(440, 0), (523.3, 1), (659.3, 2), (587.3, 3), (523.3, 4), (493.9, 5), (440, 6), (0, 7)]; bpm = 66; q = 60 / bpm
    def note(t0, f, v):
        x = at(t0, 1.6, lambda x: v * (np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * 2 * f * x) + .12 * np.sin(2 * np.pi * 3.01 * f * x)) * np.exp(-x * 3.2)); return x
    t0 = 2.2; i = 0
    while t0 < DUR - .3:
        f = mel[i % len(mel)][0]
        if f and t0 < CUT - .2: n_ = note(t0, f, .09); M += n_ + .45 * np.roll(n_, int(.34 * SR)) + .22 * np.roll(n_, int(.68 * SR))
        t0 += q; i += 1
    # investigação (CUT em diante): pizzicato + clique
    for i, f in enumerate([110, 0, 164.8, 0, 130.8, 0, 164.8, 196] * 4):
        t1 = CUT + .35 + i * .3125
        if f and t1 < DUR: M += at(t1, .35, lambda x, f=f: .13 * tri(f, x) * np.exp(-x * 7))
        if i % 2 == 1 and t1 < DUR: M += at(t1, .04, lambda x: .03 * RNG.normal(0, 1, len(x)) * np.exp(-x * 60))
    t1 = CUT + .35
    while t1 < DUR - .3:
        for k, f in enumerate((659.3, 587.3, 523.3, 493.9)): n_ = note(t1 + k * .625, f, .05); M += n_ + .4 * np.roll(n_, int(.3 * SR)) if t1 + k * .625 < DUR - .3 else 0
        t1 += 2.5 + 0.0
    return M
def build_audio():
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-t', str(DUR), '-i', NARR, '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout
    v = np.frombuffer(raw, np.float32).copy(); v = np.pad(v, (0, max(0, NS - len(v))))[:NS]
    pk = lambda x: max(np.percentile(np.abs(x), 99.5), 1e-6)
    sfx, mus = build_sfx(), build_music()
    mix = v / pk(v) * .60 + sfx / pk(sfx) * .20 + mus / pk(mus) * .17
    mix[-int(.2 * SR):] *= np.linspace(1, 0, int(.2 * SR))
    w = wave.open(SCR + '/mix_raw.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes()); w.close()

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'frames':
        for tt in sys.argv[2:]: frame(int(float(tt) * FPS)).save(f'{SCR}/f_{tt}.png')
        sys.exit()
    os.makedirs(OUT, exist_ok=False); build_audio()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', SCR + '/mix_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89', '-ar', '44100', '-ac', '2', SCR + '/mix_norm.wav'], check=True)
    p = subprocess.Popen(['ffmpeg', '-n', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(FPS), '-i', '-', '-i', SCR + '/mix_norm.wav',
                          '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{OUT}/cupcake_v2_preview.mp4'], stdin=subprocess.PIPE)
    for n in range(NF): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait(); print('ok', OUT)
