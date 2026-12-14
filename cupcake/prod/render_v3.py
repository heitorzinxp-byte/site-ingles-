#!/usr/bin/env python3
"""Cupcake v3 — cena 1 refeita (gancho limpo, ladrão ATRÁS da mesa com máscara de camadas, HUD mais alto, entrada pela direita)
+ trilha/SFX do ElevenLabs. A cena 2 (Freddy, aprovada) é reaproveitada do render v2 já pronto: 9,15–13,0 s.
Uso: python3 render_v3.py frames 0.2 3.0 ...   |   RUN=run3_v3 python3 render_v3.py"""
import sys, os, math, subprocess, wave
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/lib')
os.environ.setdefault('DUR', '13.0')
import numpy as np
from PIL import Image, ImageDraw
import render_v2 as R
from cupgfx import spr, cl, ease, lerp
import props, arms
from pxfont import pxtext

FPS = 30; DURV = 13.0; CUT = R.CUT; NE = Image.NEAREST
RUN = os.environ.get('RUN', 'run3_v3'); OUT = f'{HERE}/runs/{RUN}'; SCR = R.SCR
ELV = HERE + '/../audio/eleven/'
V2MP4 = HERE + '/runs/run2_v2/cupcake_v2_preview.mp4'
PLATE = R.PLATE; GRAB_T, LIFT_T = 5.95, 6.50

# ------------------------------------------------ camadas: máscara da mesa principal inteira
_d = (np.abs(np.array(R.FULL).astype(int) - np.array(R.NOMAIN).astype(int)).sum(2) > 0)
TABLE = _d.astype(float)                         # 1 = pixel pertence à mesa (e itens) -> fica NA FRENTE do ladrão

# ------------------------------------------------ ladrão: entra pela direita, anda ATRÁS da mesa, pega o cupcake, sai pela direita
FY, S = 284, .55
XIN = [(0.90, 262), (2.90, 205), (4.30, 152)]
XOUT = [(6.70, 152), (8.40, 290)]
def thief_state(t):
    if t < .9 or t > 8.45: return None
    walking = (.9 <= t < 4.3) or (6.7 <= t < 8.45)
    x = R.lin(t, XIN) if t < 4.3 else (152 if t < 6.7 else R.lin(t, XOUT))
    ph = math.sin(t * 2 * math.pi / .56); step = (1 if ph > 0 else -1) if walking else 0; sw = ph * 6 if walking else 0
    back = t >= 6.65
    tilt = int(round(R.lin(t, [(4.40, 0), (4.60, -5), (4.85, -5), (4.95, 5), (5.15, 5), (5.25, 0)]))) if 4.4 <= t < 5.25 else (3 if 6.0 <= t < 6.6 else 0)
    if walking: hl = arms.clamp(-1, (34, 128 + sw)); hr = arms.clamp(1, (106, 128 - sw))
    else:
        if t < 5.2: hl = arms.idle(t, -1, amp=1.2)
        elif t < GRAB_T: hl = arms.track(t, [(5.2, (34, 128)), (5.50, (32, 110)), (GRAB_T, (24, 139))])
        elif t < 6.75: hl = arms.track(t, [(GRAB_T, (24, 139)), (6.50, (52, 104))])
        else: hl = (36, 118)
        hl = arms.clamp(-1, hl); hr = arms.clamp(1, arms.idle(t, 1, amp=1.2) if t < 5.2 or t > 6.6 else (100, 124))
    kw = dict(step=step, tilt=tilt, hands=(hl, hr), back=back)
    sh = (x + (43 - 70) * S, FY + (86 - 188) * S); hand = (x + (hl[0] - 70) * S, FY + (hl[1] - 188) * S)
    return kw, x, sh, hand

def rim(sp, col=(112, 124, 170)):
    a = np.array(sp); al = a[..., 3] > 0; er = al.copy()
    er[1:] &= al[:-1]; er[:-1] &= al[1:]; er[:, 1:] &= al[:, :-1]; er[:, :-1] &= al[:, 1:]
    edge = al & ~er; a[edge, :3] = col; return Image.fromarray(a)

def scene1(t):
    out = np.array(R.FULL.convert('RGB')).astype(float); ts = thief_state(t)
    if ts:
        kw, x, sh, hand = ts
        sp = spr('thief', **kw); w, h = int(140 * S), int(200 * S); sp = rim(sp.resize((w, h), NE))
        lay = Image.new('RGBA', (270, 480), (0, 0, 0, 0)); lay.alpha_composite(sp, (int(x - w / 2), int(FY - 188 * S)))
        la = np.array(lay).astype(float); a = la[..., 3] / 255.
        armm = Image.new('L', (270, 480), 0); da = ImageDraw.Draw(armm)
        if hand[1] > 247 and 5.1 <= t < 6.6:
            da.line([sh, hand], fill=255, width=9); da.ellipse([hand[0] - 6, hand[1] - 6, hand[0] + 6, hand[1] + 6], fill=255)
        am = np.array(armm) / 255.
        keep = a * ((1 - TABLE) + TABLE * am)                       # mesa na frente; só o braço que alcança o prato passa por cima
        out = out * (1 - keep[..., None]) + la[..., :3] * keep[..., None]
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)
    if t < GRAB_T: props.cupcake_k(d, PLATE[0], PLATE[1], .85)
    elif ts and t < 8.3:
        hand = ts[3]; props.cupcake_k(d, hand[0], hand[1] + 3, .85)
    return im

# ------------------------------------------------ câmera / gancho limpo
def glitch_amount(t):
    for lo, hi, g in ((0.30, .55, .55), (5.94, 6.04, .5), (7.35, 7.47, .5), (8.95, 9.35, .9)):
        if lo <= t < hi: return g
    return 0.
R.glitch_amount = glitch_amount
def cam_view(im, t):
    u = ease(cl((t - 7.3) / 1.7)); drift = .07 * cl(t / 7.3); z = lerp(1.4 + drift, 1.95, u); cx = lerp(150 - 10 * cl(t / 7.3), 125, u); cy = lerp(238, 262, u)
    w, h = 270 / z, 480 / z; x0 = min(max(0, cx - w / 2), 270 - w); y0 = min(max(0, cy - h / 2), 480 - h)
    return im.crop((int(round(x0)), int(round(y0)), int(round(x0 + w)), int(round(y0 + h)))).resize((270, 480), NE), z, int(round(x0)), int(round(y0))
def cam_hud(im, t):
    d = ImageDraw.Draw(im); col = (210, 235, 215); sec = int(max(0, t - .3)); Y = 88
    pxtext(im, "CAM 03 REFEITORIO", 76, Y, 1, col, (0, 20, 10)); pxtext(im, "17:00:%02d" % sec, 232, Y, 1, col, (0, 20, 10))
    if int(t * 2) % 2 == 0: d.ellipse([209, Y + 8, 215, Y + 14], fill=(235, 40, 40))
    pxtext(im, "REC", 232, Y + 11, 1, (235, 60, 60), (30, 0, 0))
def crt_on(im, t):
    """abertura: tela desliga -> linha branca -> abre na vertical (0,05-0,40 s)"""
    if t >= .40: return im
    a = np.array(im).astype(float)
    if t < .05: return Image.new('RGB', im.size, (0, 0, 0))
    u = (t - .05) / .35; hh = max(1.5, 240 * ease(u) ** 1.6); yy = np.abs(np.arange(480) - 240)
    m = (yy <= hh)[:, None, None]; a = np.where(m, a * (.5 + .5 * u), 0)
    edge = (np.abs(yy - hh) < 1.5)[:, None, None]; a = np.where(edge, 240, a)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def frame1(n):
    t = n / FPS; im = scene1(t); im, z, x0, y0 = cam_view(im, t)
    im = R.camfx(im, t, n); cam_hud(im, t); im = crt_on(im, t)
    if 8.2 <= t < CUT:
        px = (PLATE[0] - x0) * z; py = (PLATE[1] - 44 - y0) * z + math.sin(t * 5) * 2
        pxtext(im, "?", px, py, 5, (255, 214, 64), (60, 30, 0), (0, 0, 0))
    big = im.resize((1080, 1920), NE).convert('RGBA'); big = R.subs(big, t); return R.wmark(big, t)

# ------------------------------------------------ áudio: voz + música ElevenLabs + SFX ElevenLabs
SR = 44100; NS = int(DURV * SR); TT = np.arange(NS) / SR
def load(f, ln=None):
    c = ['ffmpeg', '-loglevel', 'error', '-i', f, '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(c, capture_output=True).stdout, np.float32).copy()
def put(mix, x, t0, g=1.0):
    i0 = int(t0 * SR)
    if i0 >= NS or i0 < 0: return
    n = min(len(x), NS - i0); mix[i0:i0 + n] += x[:n] * g
def fit(x, n): return np.pad(x, (0, max(0, n - len(x))))[:n]
def build_audio():
    v = fit(load(R.NARR), NS); pk = lambda x: max(np.percentile(np.abs(x), 99.5), 1e-6); v = v / pk(v)
    env = np.convolve(np.abs(v), np.ones(int(.12 * SR)) / int(.12 * SR), 'same'); duck = 1 - .55 * np.clip(env / .18, 0, 1)
    mus = fit(load(ELV + 'musica_misterio.mp3'), NS); mus = mus / pk(mus); fi = np.clip(TT / .8, 0, 1)
    mix = v * .60 + mus * duck * fi * .30
    sf = {k: load(ELV + f'sfx_{k}.mp3') for k in ('passos', 'sting', 'glitch_cam', 'pegar_cupcake', 'whoosh')}
    sn = lambda x: x / pk(x)
    put(mix, sn(sf['sting']), .02, .30)                                           # abertura
    ons = [0.16, 1.18, 2.17, 3.08, 4.06, 4.97, 5.98, 6.98, 8.05, 9.02]; p = sf['passos']
    steps = [sn(p[int(o * SR):int((o + .55) * SR)]) for o in ons]
    for k, t0 in enumerate([1.15 + .55 * i for i in range(6)] + [6.85 + .55 * i for i in range(3)]): put(mix, steps[k % len(steps)], t0, .55 if t0 < 4.3 or t0 > 6.8 else 0)
    put(mix, sn(sf['pegar_cupcake']), GRAB_T - .08, .55)                          # pegar o cupcake
    put(mix, sn(sf['glitch_cam']), 8.92, .45); put(mix, sn(sf['whoosh']), 9.05, .55)  # "?" + corte para o escritório
    put(mix, sn(sf['glitch_cam'][:int(.25 * SR)]), 5.93, .18); put(mix, sn(sf['glitch_cam'][:int(.25 * SR)]), 7.34, .18)
    t = np.arange(int(1.0 * SR)) / SR; put(mix, (.35 * np.sin(2 * np.pi * 48 * t) * np.exp(-t * 5) + .1 * np.sin(2 * np.pi * 96 * t) * np.exp(-t * 8)), 8.95, .9)   # impacto no "?"
    for _, _, _, _, t0 in R.PH:                                                    # cliques das fotos (cena 2)
        t = np.arange(int(.25 * SR)) / SR; put(mix, .3 * np.sin(2 * np.pi * 140 * t) * np.exp(-t * 20) + .12 * np.sin(2 * np.pi * 1400 * t) * np.exp(-t * 40), t0, .5)
    gate = np.clip((CUT - TT) / .05, 0, 1) * np.clip((TT - .4) / .3, 0, 1)         # zumbido da câmera só na cena 1
    mix += gate * (.020 * np.sin(2 * np.pi * 60 * TT) + .010 * np.sin(2 * np.pi * 120 * TT))
    mix[-int(.2 * SR):] *= np.linspace(1, 0, int(.2 * SR))
    w = wave.open(SCR + '/mix3_raw.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes()); w.close()

def v2_frames(n0, n1):
    """lê do v2 já renderizado (cena do Freddy aprovada) os quadros n0..n1-1"""
    c = ['ffmpeg', '-loglevel', 'error', '-i', V2MP4, '-vf', f'select=between(n\\,{n0}\\,{n1 - 1})', '-vsync', '0', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(c, capture_output=True).stdout; sz = 1080 * 1920 * 3
    return [raw[i * sz:(i + 1) * sz] for i in range(len(raw) // sz)]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'frames':
        for tt in sys.argv[2:]: frame1(int(float(tt) * FPS)).save(f'{SCR}/g_{tt}.png')
        sys.exit()
    os.makedirs(OUT, exist_ok=False); build_audio()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', SCR + '/mix3_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89', '-ar', '44100', '-ac', '2', SCR + '/mix3_norm.wav'], check=True)
    n_cut = int(math.ceil(CUT * FPS)); NFV = int(round(DURV * FPS))
    p = subprocess.Popen(['ffmpeg', '-n', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(FPS), '-i', '-', '-i', SCR + '/mix3_norm.wav',
                          '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{OUT}/cupcake_v3_parte1.mp4'], stdin=subprocess.PIPE)
    for n in range(n_cut): p.stdin.write(frame1(n).convert('RGB').tobytes())
    for fr in v2_frames(n_cut, NFV): p.stdin.write(fr)
    p.stdin.close(); p.wait(); print('ok', OUT)
