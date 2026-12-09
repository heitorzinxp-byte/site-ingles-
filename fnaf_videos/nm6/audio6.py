"""Áudio v6: trilha de batalha com tensão (Ré menor, 140 bpm) + SFX nos eventos de video6.EV. Uso: python3 audio6.py out.wav"""
import os, sys, math
import numpy as np
from scipy.signal import butter, lfilter
from scipy.io import wavfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from video6 import EV, DUR
SR = 48000; N = int(DUR * SR); MUS = np.zeros(N); SFX = np.zeros(N); rng = np.random.default_rng(6)
def mixa(*xs):
    n = max(len(x) for x in xs); o = np.zeros(n)
    for x in xs: o[:len(x)] += x
    return o
def T(d): return np.arange(int(d * SR)) / SR
def lp(x, f): b, a = butter(2, f / (SR / 2)); return lfilter(b, a, x)
def hp(x, f): b, a = butter(2, f / (SR / 2), 'high'); return lfilter(b, a, x)
def put(buf, t, x, g=1.):
    i = int(t * SR)
    if i >= N or i + len(x) <= 0: return
    x = x[max(0, -i):]; i = max(0, i); n = min(len(x), N - i); buf[i:i + n] += x[:n] * g
def env(n, a=.002, r=.2): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / r)
def thump(f0=70, d=.5): t = T(d); return np.sin(2 * np.pi * (f0 * t + 120 * (1 - np.exp(-t * 30)) / 30)) * env(len(t), .001, d / 3)
def noise(d, f=3000, r=.1): x = rng.standard_normal(int(d * SR)); return lp(x, f) * env(len(x), .001, r)
def tone(f, d, r=.3, g=.3): return np.sin(2 * np.pi * f * T(d)) * env(int(d * SR), .002, r) * g
def sweep(f0, f1, d, g=.3): f = np.linspace(f0, f1, int(d * SR)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.linspace(1, 0, len(f)) * g
def saw(f, d, v=.2, det=0.):
    t = T(d); x = sum(2 * ((t * f * (1 + c)) % 1) - 1 for c in (-det, 0, det)) / 3
    return x * v * np.minimum(1, (d - t) / .01) * np.minimum(1, t / .004)
def roar(d=1.0, f=70):
    t = T(d); x = lp(rng.standard_normal(len(t)), 900) * (1 + .8 * np.sin(2 * np.pi * 31 * t)) + saw(f, d, .6, .02)
    return lp(x, 1400) * np.sin(np.pi * np.minimum(1, t / d)) ** .5 * .5
def laugh(d=1.6):
    out = np.zeros(int(d * SR))
    for k in range(int(d / .17)):
        s = lp(saw(95 - k * 3, .12, .5, .02), 1200) * np.hanning(int(.12 * SR)); i = int(k * .17 * SR); out[i:i + len(s)] += s[:len(out) - i]
    return out
def hit(b=1.): return mixa(thump(60, .45) * 1.1 * b, noise(.25, 4000, .05) * .7, hp(noise(.1, 9000, .02), 2000) * .4)
def metal(): return mixa(*[tone(f, .6, .12, .08) for f in (1830, 2470, 3310)], noise(.1, 8000, .02) * .5)
# ---------------------------------------------------------------- SFX
for e in EV:
    t, k = e[0], e[1]
    if k in ('hit', 'bite'): put(SFX, t, hit(1.)); put(SFX, t, metal() * .5)
    elif k in ('hit2', 'hook', 'clash'): put(SFX, t, hit(1.5)); put(SFX, t, metal())
    elif k == 'brawl': put(SFX, t, hit(1.2)); put(SFX, t, metal() * .8); put(SFX, t, roar(.3, 60) * .4)
    elif k == 'spark': put(SFX, t, hp(noise(.3, 12000, .06), 3000) * .8); put(SFX, t, metal() * .4)
    elif k == 'thud': put(SFX, t, thump(45, .5) * 1.1); put(SFX, t, noise(.12, 900, .05) * .5)
    elif k == 'burst': put(SFX, t, hp(noise(.5, 12000, .12), 2500) * .9); put(SFX, t, tone(2600, .3, .05, .1))
    elif k in ('smoke', 'ghost'): put(SFX, t, lp(noise(1.0, 2000, .4), 900) * .5); put(SFX, t, sweep(300, 80, .8, .15))
    elif k == 'roarlow': put(SFX, t, roar(1.2, 50) * .8)
    elif k == 'roar': put(SFX, t, roar(1.4, 60) * 1.2)
    elif k == 'laugh': put(SFX, t, laugh(1.8) * .9)
    elif k == 'shock': put(SFX, t, thump(35, 1.2) * 1.5); put(SFX, t, lp(noise(1.0, 1500, .4), 800))
    elif k == 'curtain': put(SFX, t, lp(noise(.7, 1500, .25), 1200) * .6)
    elif k == 'table': put(SFX, t, thump(120, .3)); put(SFX, t, noise(.3, 3000, .1) * .6)
    elif k == 'rip': put(SFX, t, hp(noise(.35, 7000, .1), 1500) * .8); put(SFX, t, metal() * .5)
    elif k == 'crack': put(SFX, t, hp(noise(.2, 9000, .04), 2500)); put(SFX, t, tone(3000, .2, .03, .2))
    elif k == 'hatfly': put(SFX, t, sweep(900, 300, .4, .1))
    elif k == 'eyes': put(SFX, t, sweep(200, 1800, .25, .15)); put(SFX, t, tone(1800, .5, .2, .06))
    elif k == 'powerout': put(SFX, t, thump(140, .3)); put(SFX, t, sweep(220, 30, 1.6, .5))
    elif k == 'redlight': put(SFX, t, sum(tone(660 if j % 2 == 0 else 520, .25, .15, .12) for j in range(1)) )
    elif k == 'grab': put(SFX, t, noise(.12, 2500, .03) * .7); put(SFX, t, metal() * .5)
    elif k == 'dash': put(SFX, t, hp(noise(.5, 8000, .2), 1200) * .7)
    elif k == 'static': put(SFX, t, hp(rng.standard_normal(int(1.2 * SR)), 1500) * .22)
    elif k == 'click': put(SFX, t, tone(1500, .06, .02, .4)); put(SFX, t, thump(200, .1) * .3)
    elif k == 'sting': put(SFX, t, sum(saw(f, 1.4, .07, .01) for f in (370, 392, 415)) * np.linspace(1, 0, int(1.4 * SR))[:len(saw(370,1.4))])
    elif k == 'whisper': put(SFX, t, hp(lp(rng.standard_normal(int(1.5 * SR)), 3000), 800) * np.sin(np.pi * T(1.5) / 1.5) * .25)
    elif k == 'twitch':
        for j in range(4): put(SFX, t + j * .22, metal() * .3)
for j in range(10): put(SFX, 58.0 + j * .5, tone(660 if j % 2 == 0 else 520, .4, .3, .07))   # alarme da luz de emergência
for t0 in np.arange(71.1, 72.6, .12): put(SFX, t0, noise(.08, 1200, .03) * .5)            # arrasto no chão
for j in range(6): put(SFX, 74.0 + j * 1.0, tone(1046, 2.5, .8, .18)); put(SFX, 74.0 + j * 1.0, tone(2093, 2.5, .5, .06))   # sino das 6 AM
put(SFX, 74.0, sum(tone(f, 2.5, .8, .05) for f in (523, 659, 784)))
# ---------------------------------------------------------------- MÚSICA
BPM = 140; B = 60 / BPM; mf = lambda m: 440 * 2 ** ((m - 69) / 12)
def taiko(): return mixa(thump(50, .6) * 1.1, lp(noise(.3, 600, .08), 400) * .6)
def heart(t0, g=1.): put(MUS, t0, thump(45, .3) * .7 * g); put(MUS, t0 + .22, thump(40, .3) * .5 * g)
def drone(t0, t1, m, v):
    d = t1 - t0; x = lp(saw(mf(m), d, v, .006) + saw(mf(m + 7), d, v * .6, .004), 500); n = len(x); f = np.minimum(1, np.arange(n) / (SR * .8)); put(MUS, t0, x * f * f[::-1])
PROG = [38, 38, 41, 37]
def pulse(t0, root, inten):
    for k in range(16):
        v = (.22 if k % 4 in (0, 3) else .12) * inten; put(MUS, t0 + k * B / 4, lp(saw(mf(root + (12 if k % 8 == 6 else 0)), B / 4 * .8, v), 900))
    for k in (0, 1.5, 2, 3, 3.5): put(MUS, t0 + k * B, taiko() * .6 * inten)
    for k in (1, 3): put(MUS, t0 + k * B, noise(.12, 6000, .04) * .35 * inten)
    for k in range(8): put(MUS, t0 + k * B / 2, hp(noise(.03, 12000, .01), 5000) * .2 * inten)
def stabs(t0, root, inten):
    for k in (0, .75, 2, 2.75):
        ch = sum(saw(mf(root + 24 + n), B * .25, .07 * inten, .01) for n in (0, 3, 7)); put(MUS, t0 + k * B, hp(ch, 300))
def riser(t1, d=1.0):
    t = T(d); x = rng.standard_normal(len(t)); y = np.zeros_like(x)
    for k in range(10): s = slice(k * len(x) // 10, (k + 1) * len(x) // 10); y[s] = hp(x[s], 300 + 5000 * (k / 10) ** 2)
    put(MUS, t1 - d, y * (t / d) ** 2 * .35)
def section(a, b, inten, shift=0, st=True):
    t = a; i = 0
    while t < b - .05:
        pulse(t, PROG[i % 4] + shift, inten)
        if st and i % 2: stabs(t, PROG[i % 4] + shift, inten)
        t += 4 * B; i += 1
drone(0, 2.0, 38, .3); drone(2.0, 10.3, 38, .2); drone(42.0, 58.0, 37, .18); drone(58.0, 70.4, 38, .22)
for t0 in np.arange(2.2, 10.3, .8): heart(t0, .8)
tt = T(4.5); put(MUS, 5.6, np.sin(2 * np.pi * mf(86) * tt) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 12 * tt))) * .035 * np.minimum(1, tt / 1.5))
section(10.3, 31.2, 1.0)                    # caos
section(31.2, 42.0, 1.15, 1)                # o diabo responde (meio tom acima)
for t1 in (10.3, 15.0, 17.8, 20.6, 31.4, 42.0, 51.0, 58.0, 70.4): riser(t1, .9)
# escuro: batimento + Toreador em caixinha de música (para no meio da nota em 54.0)
for t0 in np.arange(42.3, 58.0, .75): heart(t0, 1.)
TOR = [(72, 1), (74, .5), (72, .5), (69, 1), (69, 1), (69, .5), (67, .5), (69, .5), (70, .5), (69, 2), (70, 1), (67, .5), (72, .5), (69, 2),
       (65, .5), (62, .5), (67, 1), (64, 1), (60, 2), (72, 1), (74, .5), (72, .5), (69, 1), (69, 1)]
tq = 43.0; bt = .38; TB = np.zeros(N)
for m, d in TOR:
    if tq > 54: break
    for h, g in ((1, .22), (2, .07), (3, .04)): put(TB, tq, np.sin(2 * np.pi * mf(m) * h * T(1.2)) * np.exp(-T(1.2) * 4) * g)
    tq += d * bt
TB[int(54.0 * SR):] = 0; MUS += TB
for k, t0 in enumerate(np.arange(46.0, 54.0, B * 2)): put(MUS, t0, taiko() * (.15 + .5 * k / 14))
put(MUS, 54.0, sweep(600, 40, 1.2, .25))   # a música "morre"
section(58.0, 68.0, 1.1, 0)                 # luz vermelha: última resistência
for t0 in np.arange(68.0, 70.4, .45): heart(t0, 1.2)  # silêncio + coração (Foxy olha o relógio)
section(70.4, 74.0, 1.35, 2)                # arrancada / sacrifício
put(MUS, 74.0, sum(saw(mf(m), 5.0, .04, .01) for m in (50, 53, 57, 62)) * np.linspace(1, 0, int(5 * SR)) ** 1.5)   # Ré menor: luto
drone(79.0, 83.2, 37, .14)
# ---------------------------------------------------------------- mix
MUS[int(1.95 * SR):int(2.1 * SR)] *= 0
out = np.tanh((MUS * .8 + SFX * 1.0) * 1.2) * .7
wavfile.write(sys.argv[1] if len(sys.argv) > 1 else 'audio6.wav', SR, np.stack([out, out], 1).astype(np.float32))
