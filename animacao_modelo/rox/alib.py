"""FvF áudio original sintetizado: trilha por cena + efeitos (estéreo, reverb)."""
import os, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR, DUR = 48000, 60.6; OFF = 0.; N = int(SR * DUR); g = np.random.default_rng(3); H = os.path.dirname(os.path.abspath(__file__))
mus, sfx = np.zeros(N), np.zeros(N)
def T(d): return np.arange(int(SR * d)) / SR
def F(x, k, f): return sosfilt(butter(2, f, k, fs=SR, output="sos"), x)
def nz(d): return g.uniform(-1, 1, int(SR * d))
def env(d, a=.005, r=.3): t = T(d); return np.minimum(1, t / a) * np.exp(-t / r)
def add(tr, t, s, v=1.):
    i = int((t + OFF) * SR); j = min(N, i + len(s))
    if j > i: tr[i:j] += s[:j - i] * v
def S(*xs):
    n = max(len(x) for x in xs); o = np.zeros(n)
    for x in xs: o[:len(x)] += x
    return o
def hit(d=.8, f0=55): t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * np.exp(-t * 2)) / SR) * env(d, .002, d / 3) + F(nz(d), "lowpass", 400) * env(d, .001, .06)
def metal(d=.6, f=420): t = T(d); return sum(np.sin(2 * np.pi * f * m * t) for m in (1, 2.76, 5.4, 8.93)) * env(d, .001, d / 4) * .3 + F(nz(d), "highpass", 3000) * env(d, .001, .02)
def clank(): return S(metal(.35, 600), hit(.3, 90) * .6)
def step_h(): return S(hit(.35, 45) * .9, metal(.2, 220) * .3)
def step_f(): return S(metal(.12, 900) * .6, F(nz(.05), "highpass", 4000) * env(.05, .001, .01))
def static(d): return F(nz(d), "bandpass", [700, 7000]) * (0.6 + 0.4 * (np.sin(2 * np.pi * 31 * T(d)) > 0))
def whoosh(d=.4): k = T(d) / d; return F(nz(d), "bandpass", [600, 4000]) * np.sin(np.pi * k) ** 2
def zap(d=.15): t = T(d); return (np.sign(np.sin(2 * np.pi * 60 * t)) * .4 + F(nz(d), "highpass", 2500)) * env(d, .001, d / 3)
def crackle(d): x = F(nz(d), "highpass", 2000) * (g.uniform(size=int(SR * d)) < .01); return F(x, "lowpass", 9000) * 25 * np.exp(-T(d) / (d / 2))
def servo(d=.3, f0=300, f1=700): t = T(d); f = f0 + (f1 - f0) * t / d; return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .12 * np.sin(np.pi * t / d)
def creak(d=1.2): t = T(d); f = 80 + 50 * np.sin(2 * np.pi * .9 * t); return F(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), "bandpass", [200, 1600]) * np.sin(np.pi * t / d) * .35
def engine(d, f0=60, f1=260): t = T(d); f = f0 + (f1 - f0) * (t / d) ** 1.5; return (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .3 + F(nz(d), "bandpass", [300, 1500]) * .4) * np.minimum(1, t / .2)
def scrape(d=.6): t = T(d); return F(nz(d), "bandpass", [2500, 6000]) * (1 + np.sin(2 * np.pi * 40 * t)) * np.sin(np.pi * t / d) * .5 + np.sin(2 * np.pi * (3100 + 200 * np.sin(9 * t)) * t) * .08 * np.sin(np.pi * t / d)
def jaw(): return S(metal(.2, 700) * .7, hit(.15, 140) * .4)
def laugh(n=4, f0=120):  # risada mecânica: sílabas "ha" de serra filtrada + distorção + bitcrush
    out = []
    for i in range(n):
        d = .16; t = T(d); f = f0 * (1 - .04 * i) * (1 - .25 * t / d); s = (np.cumsum(f) / SR) % 1 * 2 - 1
        s = F(s, "bandpass", [500, 1400]) * 3 + F(s, "lowpass", 300); s *= np.sin(np.pi * t / d) ** .6; out += [s, np.zeros(int(.05 * SR))]
    x = np.concatenate(out); x = np.tanh(x * 3); return np.round(x * 12) / 12 * .6
def chime(f, d=1.2): t = T(d); return (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 3 * t)) * env(d, .002, .35) * .4
def pop(f=1200): d = .15; t = T(d); return np.sin(2 * np.pi * (f + 800 * np.exp(-t * 30)) * t) * env(d, .002, .04)
def riser(d): t = T(d); f = 150 + 1500 * (t / d) ** 2; return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .25 + F(nz(d), "highpass", 1500) * .4) * (t / d) ** 2
NT = lambda n: 440 * 2 ** ((n - 69) / 12)
def sq(f, d, r=.1): t = T(d); return np.where((t * f) % 1 < .5, 1., -1.) * env(d, .003, r)
def tri(f, d, r=.25): t = T(d); return (2 * np.abs(2 * ((t * f) % 1) - 1) - 1) * env(d, .003, r)
def brass(f, d): t = T(d); s = (t * f) % 1 * 2 - 1; return F(s, "lowpass", 900) * np.minimum(1, t / .15) * np.minimum(1, (d - t) / .2) * .5
# ================= SBJ: sons novos =================
def boing(d=.5, f0=180): t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (1 + .5 * np.sin(2 * np.pi * 18 * t) * np.exp(-t * 5)) * (1 + t)) / SR) * env(d, .002, d / 2.5)
def slide(d, f0, f1): t = T(d); f = f0 * (f1 / f0) ** (t / d); return np.sin(2 * np.pi * np.cumsum(f * (1 + .02 * np.sin(2 * np.pi * 6 * t))) / SR) * np.sin(np.pi * t / d) ** .3 * .6
def squeak(): return slide(.08, 1400, 2200) * .5
def formant(f0, d, fa, fb, a=.01):  # voz de brinquedo (vogal sintetizada)
    t = T(d); f = f0(t) if callable(f0) else np.full_like(t, f0); s = ((np.cumsum(f) / SR) % 1) * 2 - 1; out = np.zeros_like(t)
    seg_ = 6; n = len(t) // seg_
    for i in range(seg_):
        k = i / (seg_ - 1); x = s[i * n:(i + 1) * n + 400]
        y = F(x, "bandpass", [lerp_(fa[0], fb[0], k) * .8, lerp_(fa[0], fb[0], k) * 1.2]) + .6 * F(x, "bandpass", [lerp_(fa[1], fb[1], k) * .85, lerp_(fa[1], fb[1], k) * 1.15])
        out[i * n:i * n + len(y)] += y[:len(out) - i * n] * (np.hanning(len(y))[:len(out) - i * n] if True else 1)
    return out * np.minimum(1, t / a) * np.minimum(1, (d - t) / .05) * 3
def lerp_(a, b, k): return a + (b - a) * k
def hi(): return formant(lambda t: 330 + 160 * (t / .5), .5, (800, 1250), (320, 2500))
def giggle(n=4, f0=420):
    out = []
    for i in range(n): out += [formant(f0 * (1 + .06 * (i % 2)), .11, (500, 1900), (450, 2200)), np.zeros(int(.04 * SR))]
    return np.concatenate(out) * .9
def mmph(): return F(formant(lambda t: 300 - 60 * t, .45, (300, 900), (280, 800)), "lowpass", 700) * 1.5
def thud(): return S(hit(.4, 60) * 1.2, F(nz(.1), "lowpass", 300) * env(.1, .001, .03))
def chalk(d): return F(nz(d), "bandpass", [2500, 8000]) * (np.sin(2 * np.pi * 7 * T(d)) > -.2) * .35
def tweet(f=2600): return slide(.1, f, f * 1.3) * .5
def rope(d=.4): return F(nz(d), "bandpass", [800, 3000]) * (np.sin(2 * np.pi * 50 * T(d)) > .3) * .5
def scratch(): return S(slide(.25, 900, 200) * .6, F(nz(.25), "bandpass", [1000, 5000]) * env(.25, .001, .1) * .6)
def snore(d=1.6): t = T(d); return F(nz(d), "lowpass", 400) * np.sin(np.pi * t / d) ** 2 * (1 + .5 * np.sin(2 * np.pi * 30 * t)) * .5
def tape(d=.7): t = T(d); return F(slide(d, 900, 120) + nz(d) * .2, "lowpass", 2500)
NT = lambda m: 440 * 2 ** ((m - 69) / 12)
def bassline(a, b, bpm, notes, v=.5, hat=True, kick=True, mel=None):
    st = 60 / bpm / 2; i = 0; x = a
    while x < b - .01:
        add(mus, x, tri(NT(notes[i % len(notes)]), st * .9, .12), v)
        if kick and i % 2 == 0: add(mus, x, hit(.2, 60), .45 * v)
        if hat and i % 2 == 1: add(mus, x, F(nz(.03), "highpass", 7000) * env(.03, .0005, .01), .5 * v)
        if mel and mel[i % len(mel)]: add(mus, x, sq(NT(mel[i % len(mel)]), st * .9, .08), .12 * v)
        x += st; i += 1
def steps(a, b, rate, kind="h", v=.6):
    for x in np.arange(a, b, 1 / rate): add(sfx, x, step_h() if kind == "h" else squeak(), v)
# ================= GF+G vs B+C =================
def bangd(): return S(hit(1.0, 42) * 1.4, metal(.6, 260), F(nz(.3), "lowpass", 800) * env(.3, .001, .08))
def doorslam(): return S(F(nz(.25), "bandpass", [300, 2000]) * env(.25, .002, .08), hit(.5, 70), metal(.4, 380) * .6)
def alarm(d=.5): t = T(d); return np.sign(np.sin(2 * np.pi * 880 * t)) * (np.sin(2 * np.pi * 4 * t) > 0) * .25
def pans(): return S(*[np.concatenate([np.zeros(int(SR * o)), metal(.5, f)]) for o, f in ((0, 900), (.12, 1300), (.3, 700), (.45, 1600))])
def guitar(f=82): t = T(1.2); return F(np.tanh(np.sin(2 * np.pi * f * t) * 4) * env(1.2, .005, .4), "lowpass", 1500) * .4
def charge(d): t = T(d); return np.sin(2 * np.pi * np.cumsum(400 + 3600 * (t / d) ** 2) / SR) * .25 * (t / d)
def flash(): return S(F(nz(.6), "highpass", 2000) * env(.6, .001, .15) * 1.2, slide(.3, 3000, 200) * .6)
def heart(t0, t1, bpm, v=.5):
    for x in np.arange(t0, t1, 60 / bpm): add(mus, x, hit(.3, 45), v); add(mus, x + .16, hit(.25, 42), v * .6)
drone = lambda a, b, f, v: add(mus, a, (np.sin(2 * np.pi * f * T(b - a)) + .5 * np.sin(2 * np.pi * f * 1.5 * T(b - a))) * np.minimum(1, T(b - a) / 1) * .25, v)
def whistle(): return slide(.35, 1200, 2600) * .6
def spin(d): t = T(d); return np.sin(2 * np.pi * np.cumsum(200 + 900 * t / d) / SR) * (np.sin(2 * np.pi * (4 + 14 * t / d) * t) > 0) * .3
def show(a, b, v=.5):  # tema de palco alegre (original)
    mel = [72, 76, 79, 76, 77, 81, 79, 0, 74, 77, 81, 77, 76, 79, 72, 0]; bassline(a, b, 140, [48, 48, 53, 55], v, mel=mel)
# ===== sons novos (v7) =====
def woodblock(f=900, d=.12): t = T(d); return np.sin(2 * np.pi * f * t) * np.exp(-t * 45) + F(nz(d), "bandpass", [f, f * 3]) * np.exp(-t * 90) * .4
def bonk(): return S(woodblock(700, .2) * 1.2, slide(.5, 900, 180) * .5, hit(.3, 110) * .6)
def subdrop(d=1.0): t = T(d); return np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 2.2) + 30) / SR) * np.exp(-t * 1.6) * .9
def scribble(d): t = T(d); return F(nz(d), "bandpass", [1800, 5000]) * (0.4 + 0.6 * (np.sin(2 * np.pi * 9 * t + 3 * np.sin(2 * np.pi * 2.3 * t)) > 0)) * .35
def brush(d=.25): t = T(d); return F(nz(d), "bandpass", [500, 2500]) * np.sin(np.pi * t / d) ** 2 * .5
def sparkle(d=.8): return S(*[np.concatenate([np.zeros(int(SR * i * .06)), chime(NT(96 + (i * 5) % 12), .25)]) for i in range(int(d / .06))]) * .4
def cheer(d=2.0):  # plateia vibrando (formantes + palmas)
    t = T(d); v = sum(F(nz(d), "bandpass", [f, f * 1.25]) * (1 + .5 * np.sin(2 * np.pi * r * t)) for f, r in ((500, 3), (900, 4.3), (1600, 5.1))) * .25
    cl_ = np.zeros(len(t)); 
    for x in np.arange(0, d - .05, .07): i = int((x + g.uniform(0, .05)) * SR); cl_[i:i + 600] += F(nz(600 / SR), "highpass", 1500) * np.exp(-np.arange(600) / 120)
    return (v + cl_ * .5) * np.minimum(1, t / .2) * np.minimum(1, (d - t) / .4)
def fanfare(root=60, d=1.6):
    o = np.zeros(int(SR * d))
    for i, (m, st) in enumerate(((0, 0), (4, .14), (7, .28), (12, .42))): x = brass(NT(root + m), d - st); o[int(st * SR):int(st * SR) + len(x)] += x
    return o
def pad(a, b, notes, v=.3):  # pad de cordas desafinadas (tensão)
    d = b - a; t = T(d); x = sum(((t * NT(n) * dt) % 1 * 2 - 1) for n in notes for dt in (.995, 1.005)); add(mus, a, F(x, "lowpass", 1400) * np.minimum(1, t / 1.0) * np.minimum(1, (d - t) / .5) * .12, v)
def cardboard(): return S(F(nz(.3), "bandpass", [150, 900]) * env(.3, .002, .08) * 1.2, hit(.25, 90) * .5)
def tiny_voice(f=900): return formant(lambda t: f + 300 * np.sin(2 * np.pi * 6 * t), .25, (900, 1500), (500, 2600)) * .8
def card_(t0, n): add(sfx, t0, S(whoosh(.3), hit(.5, 60), brass(NT(45 + n * 2), .9), subdrop(.9)), .9); add(sfx, t0 + .1, sparkle(.4), .5); add(sfx, t0 + .35, S(zap(.15), crackle(.3)), .5)
def point_(t0, toys): [add(sfx, t0 + i * .1, chime(NT(m), .5), .5) for i, m in enumerate((72, 76, 79, 84) if toys else (60, 63, 66, 72))]; add(sfx, t0, pop(1500), .6); add(sfx, t0 + .05, F(nz(.6), "highpass", 3000) * env(.6, .01, .2), .3)
def whis(t0): add(sfx, t0, S(whistle(), F(nz(.4), "bandpass", [2000, 4000]) * .2), .8)
# c0 gancho: prêmio + título
