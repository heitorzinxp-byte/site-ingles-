# Áudio do Boss Fight: SFX sincronizados aos eventos de boss.py + trilha chiptune de batalha.
import sys, os, numpy as np
from scipy.signal import lfilter, butter
from scipy.io import wavfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from boss import EV
SR, DUR = 48000, 50.0; N = int(SR * DUR); rng = np.random.default_rng(7)
MUS = np.zeros(N); SFX = np.zeros(N)
def T(d): return np.arange(int(d * SR)) / SR
def lp(x, f): b, a = butter(2, f / (SR / 2)); return lfilter(b, a, x)
def hp(x, f): b, a = butter(2, f / (SR / 2), "high"); return lfilter(b, a, x)
def put(buf, t, x, g=1.):
    i = int(t * SR); x = x[:max(0, N - i)]; buf[i:i + len(x)] += x * g
def P(x, L=2.0): n = int(L * SR); return np.pad(x, (0, max(0, n - len(x))))[:n]
def env(n, a=.002, r=.2): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / r)
def _thump(f0=70, d=.5): t = T(d); return np.sin(2 * np.pi * (f0 * t + 120 * (1 - np.exp(-t * 30)) / 30)) * env(len(t), .001, d / 3)
def _noise(d, f=3000, r=.1): x = rng.standard_normal(int(d * SR)); return lp(x, f) * env(len(x), .001, r)
def _whoosh(d=.35):
    x = rng.standard_normal(int(d * SR)); t = np.arange(len(x)) / len(x); y = np.zeros_like(x)
    for k in range(8): s = slice(k * len(x) // 8, (k + 1) * len(x) // 8); y[s] = lp(x[s], 400 + 3000 * np.sin(np.pi * t[s].mean()))
    return y * np.sin(np.pi * t) * .6
def hit(big=1.): return thump(60, .45) * 1.1 * big + noise(.25, 4000, .05) * .7 + hp(noise(.1, 9000, .02), 2000) * .4
def crash(): return noise(.6, 2500, .18) * .8 + thump(110, .3) * .5 + sum(P(np.pad(np.sin(2 * np.pi * f * T(.4)) * env(int(.4 * SR), .001, .08), (int(k * .03 * SR), 0))) for k, f in enumerate((1800, 2400, 3100))) * .15
def _laugh():
    t = T(1.0); f = 90 + 10 * np.sin(2 * np.pi * 3 * t); ph = np.cumsum(f) / SR
    x = np.tanh(3 * (np.sin(2 * np.pi * ph) + .5 * np.sin(4 * np.pi * ph))) * (.5 + .5 * np.abs(np.sin(2 * np.pi * 3.2 * t))); return lp(x, 1200) * np.exp(-t * 1.2) * .8
def _roar(d=.9):
    t = T(d); x = rng.standard_normal(len(t)) * (1 + np.sin(2 * np.pi * 55 * t)); return lp(np.tanh(x * 2), 900) * np.sin(np.pi * t / d) ** .5 * .8
def _buzz(d=.35): t = T(d); return np.sign(np.sin(2 * np.pi * 120 * t)) * (rng.random(len(t)) > .3) * .18
def _zap(up=True, d=.3): t = T(d); f = (300 + 1500 * t / d) if up else (1800 - 1500 * t / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6) * .4 + _noise(d, 6000, .05) * .2
def clunk(): return thump(140, .25) * .8 + noise(.15, 6000, .03) * .5 + P(np.sin(2 * np.pi * 60 * T(.8)) * np.exp(-T(.8) * 2) * .2)
def _chime():
    out = np.zeros(int(2 * SR))
    for k, f in enumerate((1047, 1319, 1568, 2093)):
        s = int(k * .12 * SR); tt = T(1.5); out[s:s + len(tt)] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 2.5) * .3
    return out
def _static(d=.6): return hp(rng.standard_normal(int(d * SR)), 1500) * .25
def stomp(): return thump(45, .5) * 1.0 + noise(.1, 800, .04) * .4
def grab(): return noise(.12, 2500, .03) * .6 + P(np.sin(2 * np.pi * 900 * T(.06)) * .2)
thump = lambda *a, _f=_thump, **k: P(_f(*a, **k))
noise = lambda *a, _f=_noise, **k: P(_f(*a, **k))
whoosh = lambda *a, _f=_whoosh, **k: P(_f(*a, **k))
laugh = lambda *a, _f=_laugh, **k: P(_f(*a, **k))
roar = lambda *a, _f=_roar, **k: P(_f(*a, **k))
buzz = lambda *a, _f=_buzz, **k: P(_f(*a, **k))
zap = lambda *a, _f=_zap, **k: P(_f(*a, **k))
chime = lambda *a, _f=_chime, **k: P(_f(*a, **k))
static = lambda *a, _f=_static, **k: P(_f(*a, **k))
S = {"hook": lambda: hit(1.5) + roar(.9) * .9 + zap(False, .5) * .5, "whoosh": whoosh, "slam": lambda: hit(1.3), "hit": hit, "hit2": lambda: hit(1.2) + P(np.pad(hit(.8), (int(.04 * SR), 0))),
     "table": crash, "laugh": laugh, "flicker": buzz, "vanish": lambda: zap(False), "appear": lambda: zap(True), "dash": lambda: whoosh(.5) * 1.2, "grab": grab, "thud": lambda: thump(50, .5) + noise(.3, 1500, .08) * .5,
     "blackout": lambda: clunk() * 1.2, "eyes": lambda: zap(True, .6) * .5, "stomp": stomp, "lights": clunk, "glitch": lambda: buzz(.3) * 2, "signal": lambda: whoosh(.2) * .6, "roar": roar,
     "final": lambda: hit(2.0) + crash() * .8 + zap(False, .8) * .7, "chime": chime, "static": static, "gold": lambda: zap(True, .3) * .4}
for e in EV:
    if e[1] in S: put(SFX, e[0], S[e[1]]())
for t0 in np.arange(19.5, 20.0, .1): put(SFX, t0, noise(.05, 1500, .015) * .5)  # passos de corrida do Foxy
for t0 in np.arange(38.4, 39.8, .12): put(SFX, t0, noise(.05, 1500, .015) * .5)
for t0 in np.arange(45.6, 46.95, .11): put(SFX, t0, noise(.05, 1500, .015) * .5)
for t0 in (7.3, 7.6, 7.85): put(SFX, t0, thump(80, .2) * .5)  # passos pesados da Chica
for t0 in np.arange(43.2, 45.0, .6): put(SFX, t0, stomp() * .6)
# ---------- música: Ré menor, 150 bpm, chiptune de batalha ----------
BPM = 150; B = 60 / BPM
def sq(f, d, duty=.5, v=.2): t = T(d); return np.where((t * f) % 1 < duty, v, -v) * np.minimum(1, (d - t) / .01) * np.minimum(1, t / .003)
def tri(f, d, v=.35): t = T(d); return (2 * np.abs(2 * ((t * f) % 1) - 1) - 1) * v * np.minimum(1, (d - t) / .01)
mf = lambda m: 440 * 2 ** ((m - 69) / 12)
ROOT = [38, 38, 34, 36]  # Dm Dm Bb C
LEAD = [74, 72, 69, 72, 74, 77, 76, 72, 70, 69, 70, 72, 74, 72, 69, 67]
def bar(t0, chord, inten):
    for k in range(8):  # baixo em colcheias
        n = chord + (12 if k % 2 else 0); put(MUS, t0 + k * B / 2, tri(mf(n), B / 2 * .9, .32))
    for k in range(4):
        put(MUS, t0 + k * B, thump(55, .25) * .55 * (k % 2 == 0) * inten)
        put(MUS, t0 + k * B + B / 2, noise(.05, 9000, .015) * .25 * inten)
        if k % 2: put(MUS, t0 + k * B, noise(.15, 5000, .05) * .45 * inten)
def lead(t0, i, inten):
    for k in range(4): put(MUS, t0 + k * B, sq(mf(LEAD[(i * 4 + k) % 16]), B * .85, .25, .09 * inten))
t = 1.0; i = 0
while t < 48.9:
    inten = .35 if t < 5 else (.25 if 23 <= t < 29 else (0 if 29 <= t < 29.9 else 1.0))
    if inten: bar(t, ROOT[i % 4], inten)
    if t >= 5 and inten >= 1: lead(t, i, inten)
    if 45 <= t: put(MUS, t, sq(mf(ROOT[i % 4] + 36), B * 4, .5, .05))
    t += 4 * B; i += 1
put(MUS, 48.0, sum(sq(mf(m), 1.2, .5, .06) for m in (62, 66, 69, 74)))  # acorde de vitória (Ré maior)
# sidechain simples na música durante impactos
envs = np.abs(lp(np.abs(SFX), 20)); MUS *= 1 / (1 + 2.5 * envs)
MUS[int(29.0 * SR):int(29.9 * SR)] *= 0; mix = np.tanh(MUS * .8 + SFX * 1.0)
mix[int(49.9 * SR):] *= np.linspace(1, 0, N - int(49.9 * SR))
wavfile.write(sys.argv[1], SR, (np.stack([mix, mix], 1) * 32000).astype(np.int16))
