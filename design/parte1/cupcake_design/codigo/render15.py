#!/usr/bin/env python3
"""Cupcake — primeiros 15 s: cena 1 (roubo na câmera de segurança) + início da cena 2 (Freddy investiga).
Grade nativa 270x480 x4 NEAREST = 1080x1920, 30 fps. Áudio: narração existente + SFX/bed procedurais (sem ElevenLabs)."""
import sys, os, math, json, subprocess, wave, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/lib')
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from cupgfx import *
import bgs, props
from pxfont import pxtext

FPS = 30; DUR = 15.0; NF = int(DUR * FPS)
RUN = os.environ.get('RUN', 'run1_15s'); OUT = f'{HERE}/runs/{RUN}'
SCR = '/tmp/claude-0/s/725701429072/scratchpad/cup15'; os.makedirs(SCR, exist_ok=True)
NARR = '/home/user/site-ingles-/cupcake/audio/narracao_heitor_v1.mp3'
NE = Image.NEAREST
WORDS = json.load(open(HERE + '/palavras.json'))
IDLE = ((34, 126), (106, 126))
PLATE = (125, 259)           # base do cupcake no prato vazio da mesa
CUT = 11.30                  # corte cena 1 -> cena 2

def lin(t, K): return kf(t, K, e=lambda u: cl(u))
def pl(im, sp, x, fy, s, flip=False, alpha=255):
    if flip: sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
    w, h = max(1, int(140 * s)), max(1, int(200 * s)); sp = sp.resize((w, h), NE)
    if alpha < 255: sp = sp.copy(); sp.putalpha(sp.getchannel('A').point(lambda v: v * alpha // 255))
    im.alpha_composite(sp, (int(x - w / 2), int(fy - 188 * s)))

# ---------------------------------------------------------------- cena 1: ladrão
WALK_IN = [(3.00, (205, 186, .30)), (4.10, (196, 232, .40)), (5.30, (160, 288, .55)), (5.60, (150, 292, .55))]
WALK_OUT = [(8.40, (150, 292, .55)), (9.90, (205, 186, .30))]
GRAB_T, LIFT_T = 7.05, 7.65
def thief_state(t):
    """devolve (sprite_kw, x, fy, s, alpha, mão_esq_mundo|None) ou None"""
    if t < 3.0 or t > 9.95: return None
    walking = (3.0 <= t < 5.6) or (8.4 <= t < 9.95)
    if t < 5.6: x, fy, s = lin(t, WALK_IN)
    elif t < 8.4: x, fy, s = 150, 292, .55
    else: x, fy, s = lin(t, WALK_OUT)
    step = (1 if math.sin(t * 2 * math.pi / .56) > 0 else -1) if walking else 0
    sw = math.sin(t * 2 * math.pi / .56) * 5 if walking else 0
    back = t >= 8.4
    tilt = 0
    if 5.65 <= t < 6.45: tilt = int(round(lin(t, [(5.65, 0), (5.85, -5), (6.05, -5), (6.15, 5), (6.35, 5), (6.45, 0)])))
    if 7.7 <= t < 8.3: tilt = 3
    # mão esquerda (esquerda da tela)
    if t < 6.45: hl = (34, 126 + sw)
    elif t < GRAB_T: hl = lin(t, [(6.45, (34, 126)), (6.9, (26, 124)), (GRAB_T, (24, 126))])
    elif t < LIFT_T: hl = lin(t, [(GRAB_T, (24, 126)), (LIFT_T, (48, 100))])
    elif t < 8.4: hl = (48, 100)
    else: hl = (36, 118)
    hr = (106, 126 - sw)
    alpha = 255
    if t < 3.4: alpha = int(255 * (t - 3.0) / .4)
    if t > 9.45: alpha = int(255 * max(0, (9.95 - t) / .5))
    kw = dict(step=step, tilt=tilt, hands=(hl, hr), back=back)
    wx = x + (hl[0] - 70) * s; wy = fy + (hl[1] - 188) * s     # mão esquerda no mundo (cupcake preso a ela)
    return kw, x, fy, s, alpha, (wx, wy)

def scene1(t, n):
    bg = bgs.dining().copy(); d = ImageDraw.Draw(bg)
    ts = thief_state(t)
    if ts:
        kw, x, fy, s, al, hand = ts
        pl(bg, spr('thief', **kw), x, fy, s, alpha=al)
    d = ImageDraw.Draw(bg)
    if t < GRAB_T: props.cupcake_k(d, PLATE[0], PLATE[1], .85)
    elif ts and t < 9.9: props.cupcake_k(d, hand[0], hand[1] + 3 * ts[3] / .55, .85 * ts[3] / .55)
    return bg

# ---------------------------------------------------------------- efeitos de câmera
_yy, _xx = np.mgrid[0:480, 0:270]
VIG = (1 - 0.55 * np.clip(((_xx - 135) / 150.) ** 2 + ((_yy - 240) / 270.) ** 2, 0, 1) ** 1.2)[..., None]
def camfx(im, t, n):
    a = np.array(im.convert('RGB')).astype(float); rng = np.random.RandomState(n * 7 + 3)
    g = (a[..., 0] * .3 + a[..., 1] * .55 + a[..., 2] * .15)[..., None]
    a = (a * .38 + g * np.array([.78, 1.0, .86]) * .62) * 1.18
    a[::2] *= .9
    a *= VIG
    a += rng.normal(0, 7, a.shape[:2])[..., None]
    yb = int((t * 46) % 520) - 20; a[max(0, yb):max(0, yb + 12)] *= .92
    glitch = any(lo <= t < hi for lo, hi in ((7.04, 7.14), (9.15, 9.27), (10.92, 11.3)))
    if glitch:
        for _ in range(7):
            y0 = rng.randint(0, 470); h = rng.randint(4, 22); sh = rng.randint(-16, 16)
            a[y0:y0 + h] = np.roll(a[y0:y0 + h], sh, axis=1); a[y0:y0 + h] += rng.randint(-20, 40)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def cam_hud(im, t):
    d = ImageDraw.Draw(im); sec = int(t); col = (210, 235, 215)
    pxtext(im, "CAM 03 REFEITORIO", 76, 103, 1, col, (0, 20, 10))
    pxtext(im, "17:00:%02d" % sec, 232, 103, 1, col, (0, 20, 10))
    if int(t * 2) % 2 == 0: d.ellipse([209, 111, 215, 117], fill=(235, 40, 40))
    pxtext(im, "REC", 232, 114, 1, (235, 60, 60), (30, 0, 0))

def cam_view(im, t):
    """enquadramento da câmera de segurança: zoom base 1,4 sobre a mesa/corredor e aproximação lenta no prato vazio (9,2 -> 11,0)"""
    u = ease(cl((t - 9.2) / 1.8)); z = lerp(1.4, 1.95, u); cx = lerp(150, 125, u); cy = lerp(238, 262, u)
    w, h = 270 / z, 480 / z; x0 = min(max(0, cx - w / 2), 270 - w); y0 = min(max(0, cy - h / 2), 480 - h)
    return im.crop((int(round(x0)), int(round(y0)), int(round(x0 + w)), int(round(y0 + h)))).resize((270, 480), NE), z, int(round(x0)), int(round(y0))

# ---------------------------------------------------------------- cena 2: Freddy
def head(who):
    sp = spr(who).crop((36, 0, 104, 66)).resize((34, 33), NE); return sp
def polaroid(who, name):
    P = Image.new("RGBA", (38, 48), (0, 0, 0, 0)); d = ImageDraw.Draw(P)
    d.rectangle([0, 0, 37, 47], fill=(236, 232, 220), outline=(120, 110, 90)); d.rectangle([2, 2, 35, 37], fill=(22, 20, 34))
    P.alpha_composite(head(who), (2, 4)); pxtext(P, name, 19, 43, 1, (60, 40, 40)); d.ellipse([16, -1, 22, 4], fill=(210, 40, 50), outline=(110, 10, 20))
    return P
PH = [("foxy", "FOXY", 24, 118, 13.95), ("bonnie", "BONNIE", 66, 116, 14.35), ("chica", "CHICA", 108, 118, 14.75)]
_POL = {}
def scene2(t, n):
    bg = bgs.office().copy(); d = ImageDraw.Draw(bg)
    # fios vermelhos entre as fotos pregadas
    pts = []
    for who, name, px, py, t0 in PH:
        if t >= t0 + .12: pts.append((px + 19, py + 1))
    if len(pts) > 1: d.line(pts, fill=(200, 40, 50), width=1)
    for who, name, px, py, t0 in PH:
        if t < t0: continue
        if who not in _POL: _POL[who] = polaroid(who, name)
        u = t - t0; sc = 1 + .35 * math.exp(-u * 11) * math.cos(u * 26) if u < .5 else 1.0; sc = max(.2, min(sc, 1.5)) if u > .02 else .2 + 9 * u
        P = _POL[who]; w, h = max(2, int(38 * sc)), max(2, int(48 * sc)); Q = P.resize((w, h), NE)
        bg.alpha_composite(Q, (px + 19 - w // 2, py + 1 - 1))
    # Freddy: respira, inclina a cabeça, mão no queixo (pensando) e depois aponta para as fotos
    u = t - CUT; bob = int(round(math.sin(u * 4.2)))
    if t < 11.95: tilt = int(round(lin(t, [(11.4, 0), (11.8, -3), (11.95, -3)]))); hr = (106, 126 + bob); hl = (34, 126)
    elif t < 13.65:
        tilt = 3 if (t % .9) < .45 else 4; hl = (34, 126)
        hr = lin(t, [(11.95, (106, 126)), (12.35, (90, 68)), (13.65, (90, 68))])
    else:
        tilt = 0; hl = (34, 126)
        hr = lin(t, [(13.65, (90, 68)), (13.95, (48, 34)), (14.35, (68, 22)), (14.75, (90, 24)), (15.5, (96, 22))])
    fk = dict(hands=(hl, hr), tilt=int(tilt), eyes="on", mic=True, jaw=0)
    pl(bg, spr('freddy', **fk), 98, 352, .85)
    return bg

# ---------------------------------------------------------------- legendas
KW = {'cinco': (255, 214, 64), 'encapuzado': (255, 214, 64), 'cupcake': (255, 120, 190), 'roubou': (255, 80, 80), 'chica': (255, 214, 64),
      'capuz': (255, 214, 64), 'freddy': (255, 214, 64), 'suspeitos': (255, 80, 80), 'investigar': (255, 214, 64), 'misterioso': (255, 214, 64)}
def build_chunks():
    ws = [w for w in WORDS if w['s'] < 15.55]; ch = []; cur = []
    for w in ws:
        if cur and len(' '.join(x['w'] for x in cur + [w])) > 19: ch.append(cur); cur = []
        cur.append(w); end = w['w'][-1] in ',.!?…' or w['w'].endswith('...')
        if end or len(cur) >= 3: ch.append(cur); cur = []
    if cur: ch.append(cur)
    out = []
    for i, c in enumerate(ch):
        s0 = c[0]['s'] - .05; nxt = ch[i + 1][0]['s'] - .02 if i + 1 < len(ch) else 99; e0 = min(c[-1]['e'] + .22, nxt); out.append((s0, e0, c))
    return out
CHUNKS = build_chunks()
def subs(im, t):
    cur = next((c for s0, e0, c in CHUNKS if s0 <= t < e0), None)
    if not cur: return
    k = 2; txt = ' '.join(w['w'].upper() for w in cur); tot = (6 * len(txt) - 1) * k; left = 135 - tot / 2; o = 0
    for w in cur:
        word = w['w'].upper(); L = len(word); wd = (6 * L - 1) * k; cx = left + o * 6 * k + wd / 2
        key = ''.join(ch for ch in w['w'].lower() if ch.isalpha() or ch in 'áéíóúâêôãõç')
        col = KW.get(key, (255, 255, 255))
        pxtext(im, word, cx, 336, k, col, (10, 8, 20), (0, 0, 0)); o += L + 1

# ---------------------------------------------------------------- marca d'água
WMF = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 44)
def wmark(big, t):
    ph = (t % 30) / 15; f = ph if ph < 1 else 2 - ph; cy = int((120 + f * 170) * 4)
    L = Image.new("RGBA", big.size, (0, 0, 0, 0)); ImageDraw.Draw(L).text((540, cy), "heitorzinxp", font=WMF, fill=(214, 212, 222, 104), anchor="mm")
    return Image.alpha_composite(big, L).convert("RGB")

# ---------------------------------------------------------------- quadro
def frame(n):
    t = n / FPS
    if t < CUT:
        im = scene1(t, n)
        im, z, x0, y0 = cam_view(im, t)
        im = camfx(im, t, n); cam_hud(im, t)
        if 10.15 <= t < CUT:      # "?" sobre o prato vazio
            u = t - 10.15; sc = 1 + .6 * math.exp(-u * 10) * math.cos(u * 22); k = 5
            px = (PLATE[0] - x0) * z; py = (PLATE[1] - 44 - y0) * z + math.sin(t * 5) * 2
            pxtext(im, "?", px, py, k, (255, 214, 64), (60, 30, 0), (0, 0, 0))
    elif t < CUT + .10:       # corte seco com interferência
        rng = np.random.RandomState(n); a = rng.randint(40, 200, (480, 270, 1)).repeat(3, 2).astype(np.uint8); im = Image.fromarray(a)
    else:
        im = scene2(t, n).convert('RGB')
        u = t - CUT - .10
        if u < .25: im = Image.blend(Image.new('RGB', im.size, (255, 255, 255)), im, ease(u / .25))
        vg = (1 - .35 * np.clip(((_xx - 135) / 150.) ** 2 + ((_yy - 240) / 270.) ** 2, 0, 1))[..., None]
        im = Image.fromarray(np.clip(np.array(im).astype(float) * vg, 0, 255).astype(np.uint8))
    subs(im, t)
    return wmark(im.resize((1080, 1920), NE).convert('RGBA'), t)

# ---------------------------------------------------------------- áudio
SR = 44100; NS = int(DUR * SR); TT = np.arange(NS) / SR
def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def env_at(t0, dur, fn):
    i0 = int(t0 * SR); n = int(dur * SR); tt = np.arange(n) / SR; out = np.zeros(NS); seg = fn(tt); i1 = min(NS, i0 + n); out[i0:i1] = seg[:i1 - i0]; return out
def build_sfx():
    rng = np.random.RandomState(11); M = np.zeros(NS)
    # camera: zumbido + chiado (cena 1), cortado no corte
    gate = np.clip((CUT - TT) / .05, 0, 1) * np.clip(TT / .3, 0, 1)
    M += gate * (0.030 * np.sin(2 * np.pi * 60 * TT) + 0.015 * np.sin(2 * np.pi * 120 * TT) + 0.012 * bp(rng.normal(0, 1, NS), 3000, 9000))
    # tensão grave subindo
    ramp = np.clip(TT / 11.0, 0, 1) ** 1.3 * .8 + .2; trem = .75 + .25 * np.sin(2 * np.pi * .22 * TT)
    M += ramp * trem * (0.050 * np.sin(2 * np.pi * 55 * TT) + 0.040 * np.sin(2 * np.pi * 55.9 * TT) + 0.018 * np.sin(2 * np.pi * 82.4 * TT))
    # brilho ascendente sobre "capuz?" (9,2–11,0)
    u = np.clip((TT - 9.2) / 1.8, 0, 1); sh = np.sin(2 * np.pi * np.cumsum(660 + 900 * u) / SR) * u ** 2 * .020 * (TT < 11.0); M += sh
    # passos: macios e distantes, mais fortes quanto mais perto
    def thud(t0, v):
        return env_at(t0, .16, lambda x: v * (.55 * np.sin(2 * np.pi * 78 * x) * np.exp(-x * 26) + .30 * np.exp(-x * 55) * bp(rng.normal(0, 1, len(x)), 80, 500)))
    for t0 in np.arange(3.2, 5.6, .28): M += thud(t0, .16 + .50 * (lin(t0, WALK_IN)[2] - .30) / .25)
    for t0 in np.arange(8.5, 9.9, .28): M += thud(t0, .16 + .50 * (lin(t0, WALK_OUT)[2] - .30) / .25)
    # pegar o cupcake: papel/forminha + plink
    M += env_at(GRAB_T - .02, .22, lambda x: .20 * np.exp(-x * 14) * bp(rng.normal(0, 1, len(x)), 1200, 6000))
    M += env_at(GRAB_T + .02, .35, lambda x: .12 * np.sin(2 * np.pi * 1318 * x) * np.exp(-x * 12) + .05 * np.sin(2 * np.pi * 1976 * x) * np.exp(-x * 14))
    M += env_at(LIFT_T, .18, lambda x: .08 * np.exp(-x * 20) * bp(rng.normal(0, 1, len(x)), 500, 2500))
    # estática nas falhas
    for lo, hi in ((7.04, 7.14), (9.15, 9.27)): M += env_at(lo, hi - lo, lambda x: .10 * rng.normal(0, 1, len(x)) * np.exp(-x * 6))
    # impacto grave no "?" (10,95) + estática no corte
    M += env_at(10.95, 1.0, lambda x: .35 * np.sin(2 * np.pi * 48 * x) * np.exp(-x * 5) + .10 * np.sin(2 * np.pi * 96 * x) * np.exp(-x * 8))
    M += env_at(CUT - .02, .16, lambda x: .22 * rng.normal(0, 1, len(x)) * np.exp(-x * 14))
    # cena 2: baixo pizzicato de investigação + clicks
    for i, f in enumerate([110, 0, 164.8, 0, 130.8, 0, 164.8, 196] * 3):
        t0 = 11.50 + i * .3125
        if f and t0 < 15: M += env_at(t0, .35, lambda x, f=f: .12 * (2 * np.abs(2 * ((f * x) % 1) - 1) - 1) * np.exp(-x * 7))
        if i % 2 == 1 and t0 < 15: M += env_at(t0, .04, lambda x: .03 * rng.normal(0, 1, len(x)) * np.exp(-x * 60))
    for _, _, _, _, t0 in PH:     # carimbo de cada foto
        M += env_at(t0, .25, lambda x: .30 * np.sin(2 * np.pi * 140 * x) * np.exp(-x * 20) + .12 * np.sin(2 * np.pi * 1400 * x) * np.exp(-x * 40))
    return M
def build_audio():
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', NARR, '-t', str(DUR), '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout
    v = np.frombuffer(raw, np.float32).copy(); v = np.pad(v, (0, max(0, NS - len(v))))[:NS]
    vpk = np.percentile(np.abs(v), 99.5); sfx = build_sfx(); spk = np.percentile(np.abs(sfx), 99.5)
    mix = v / max(vpk, 1e-6) * .60 + sfx / max(spk, 1e-6) * .20
    mix[-int(.10 * SR):] *= np.linspace(1, 0, int(.10 * SR))      # fecha a fala no limite de 15 s
    w = wave.open(SCR + '/mix_raw.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes()); w.close()

# ---------------------------------------------------------------- render
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'frames':
        for t in sys.argv[2:]:
            frame(int(float(t) * FPS)).save(f'{SCR}/f_{t}.png')
        sys.exit()
    os.makedirs(OUT, exist_ok=False)
    build_audio()
    subprocess.run(['ffmpeg', '-n', '-loglevel', 'error', '-i', SCR + '/mix_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89', '-ar', '44100', '-ac', '2', SCR + '/mix_norm.wav'], check=False) if not os.path.exists(SCR + '/mix_norm.wav') else None
    p = subprocess.Popen(['ffmpeg', '-n', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(FPS), '-i', '-', '-i', SCR + '/mix_norm.wav',
                          '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{OUT}/cupcake_15s.mp4'], stdin=subprocess.PIPE)
    for n in range(NF): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait(); print('ok', OUT)
