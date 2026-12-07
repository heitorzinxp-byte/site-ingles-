"""FvF áudio original sintetizado: trilha por cena + efeitos (estéreo, reverb)."""
import os, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR, DUR = 48000, 69.6; OFF = 0.; N = int(SR * DUR); g = np.random.default_rng(3); H = os.path.dirname(os.path.abspath(__file__))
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
# gancho + título
add(sfx, 0, static(.3), .5); add(sfx, .5, zap(.1), .4); add(sfx, .7, S(hit(1.0, 40) * 1.3, guitar(65)), 1.); add(sfx, 1.8, static(.3), .8)
for x, v in ((2.2, .9), (2.5, .9), (2.8, 1.)): add(sfx, x, S(hit(.5, 50), metal(.3, 500) * .5), v)
bassline(2.2, 4.6, 150, [40, 40, 43, 46], .6)
# c1 suspense
drone(4.6, 22, 41.2, .8); heart(4.6, 12, 70, .35)
for x in (5.6, 7.4, 8.6): add(sfx, x, static(.3), .5)
add(sfx, 6.2, guitar(73), .5); steps(5.8, 7.4, 2, "h", .4); add(sfx, 7.6, pans(), .9); add(sfx, 9.3, S(jaw(), servo(.3, 400, 200)), .7); steps(8.8, 10.4, 2, "h", .4)
add(sfx, 10.4, slide(.25, 600, 900), .4); add(sfx, 10.6, steps(10.6, 11.4, 3, "h", .6) or np.zeros(1), 0); add(sfx, 11.3, servo(.4, 200, 400), .7)
# c2 portas
bassline(12.4, 21.5, 132, [40, 40, 41, 40, 43, 41], .5); add(sfx, 12.4, zap(.1), .3); add(sfx, 13.6, doorslam(), 1.); add(sfx, 14.3, bangd(), 1.2); add(sfx, 14.4, crackle(.3), .4)
add(sfx, 15.6, whoosh(.5), .6); add(sfx, 16.4, zap(.1), .3); add(sfx, 17.2, doorslam(), 1.); add(sfx, 17.9, bangd(), 1.2)
for x in np.arange(18.5, 20.5, .5): add(sfx, x, alarm(.25), .6)
add(sfx, 20.6, servo(.6, 300, 200), .7)
# c3 invasão + compartimento
heart(22, 24.6, 90, .4); add(sfx, 22.2, static(.3), .5); add(sfx, 23.6, static(.3), .5); add(sfx, 24.8, doorslam()[::-1], .6)
add(sfx, 25.3, guitar(98), .6); add(sfx, 25.6, S(bangd(), clank()), 1.3); add(sfx, 25.6, crackle(.8), .8)
add(sfx, 26.5, S(servo(.7, 200, 600), F(nz(.7), "bandpass", [500, 2500]) * .3), .9); add(sfx, 27.6, whoosh(.4), .7); add(sfx, 27.7, slide(.3, 900, 400), .5); add(sfx, 28.1, S(servo(.4, 600, 200), hit(.3, 90), metal(.2, 600)), .7)
for x in np.arange(28.6, 33.6, .6): add(sfx, x, alarm(.15), .4)
heart(28.6, 33.6, 110, .5); steps(28.6, 33.6, 1.6, "h", .5); drone(28.6, 34, 36.7, .9)
# c4 faz-cam
steps(34, 36.4, 2, "h", .5); add(sfx, 36.6, servo(.6, 600, 200), .7); add(sfx, 37.4, slide(.2, 800, 1200), .3)
add(sfx, 38.0, charge(2.9), .9); add(sfx, 39.6, S(jaw(), guitar(110)), .6); heart(38.0, 40.9, 140, .55); add(mus, 38.0, riser(2.9), .5)
add(sfx, 40.9, flash(), 1.3); add(sfx, 41.6, crackle(1.5), .6); add(sfx, 42.0, zap(.2), .6); add(sfx, 43.0, servo(.8, 300, 120), .6)
for x in np.arange(41.8, 45.5, .35): add(sfx, x, tweet(2600), .2)
# c5 clímax: empurra, acordam, portas juntas
bassline(46, 52.2, 168, [33, 33, 36, 38, 33, 40], .6); steps(46.0, 46.8, 3, "h", .6)
add(sfx, 46.8, scrape(1.1), .8); add(sfx, 47.0, servo(.4, 200, 500), .6); add(sfx, 47.9, thud(), .6); steps(48.4, 49.2, 3, "h", .6)
add(sfx, 49.2, scrape(1.1), .8); add(sfx, 49.4, servo(.4, 200, 500), .6); add(sfx, 50.3, thud(), .6)
add(sfx, 51.2, S(servo(.5, 120, 400), zap(.15)), .9); add(sfx, 51.25, guitar(98), .5); add(sfx, 51.3, jaw(), .6); add(mus, 50.8, riser(1.7), .6)
add(sfx, 52.1, S(pop(800), pop(900)), .7); add(sfx, 52.3, S(doorslam(), doorslam()), 1.); add(sfx, 52.6, S(bangd() * 1.3, bangd()), 1.4); add(sfx, 52.65, crackle(.8), .8)
add(sfx, 53.8, S(servo(.4, 400, 200), whoosh(.3)), .6)
for x in np.arange(53.6, 58, .5): add(sfx, x, alarm(.15), .45)
heart(53.6, 58, 120, .55); drone(53.6, 58, 41.2, .9); add(mus, 55.5, riser(2.4), .6)
# c6 6AM: sinos de vitória (original)
for i, m in enumerate((72, 76, 79, 84, 79, 84, 88)): add(sfx, 58.8 + i * .22, chime(NT(m), 1.0), .7)
for x in np.arange(59.6, 63.6, .25): add(sfx, x, F(nz(.05), "highpass", 3000) * env(.05, .001, .02), .15)  # crianças comemorando (palmas)
for i, x in enumerate(np.arange(59.6, 64, .2)): add(mus, x, sq(NT([72, 76, 79, 81, 79, 76, 74, 77][i % 8]), .16, .06), .12)
bassline(59.6, 64, 150, [48, 53, 55, 48], .45); add(sfx, 61.6, servo(.3, 400, 700), .5); add(sfx, 61.7, pop(1400), .4)
# c7 palco + like/inscrever
add(sfx, 64.0, static(.3), .4); add(sfx, 65.2, chime(NT(84), .6), .4)
for i, x in enumerate(np.arange(66.2, 69.4, .18)): add(mus, x, sq(NT([72, 76, 79, 84, 79, 76][i % 6]), .14, .06), .11)
add(sfx, 66.9, servo(.3, 300, 600), .6); add(sfx, 67.2, S(pop(1500), hit(.2, 120)), 1.); add(sfx, 67.8, boing(.3, 300), .5); add(sfx, 68.2, S(pop(1700), hit(.2, 120)), 1.)
for x in np.arange(68.3, 69.4, .09): add(sfx, x, chime(NT(96), .1), .22)
add(sfx, 69.4, static(.2), .5)
t = T(DUR); hum = (np.sin(2 * np.pi * 60 * t) * .2 + F(nz(DUR), "lowpass", 200) * .4) * .2
def verb(x, sec, seed):
    r = np.random.default_rng(seed); n = int(sec * SR); ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR / (sec / 5)); ir /= np.sqrt((ir ** 2).sum()); return fftconvolve(x, ir)[:N]
d12 = int(.012 * SR); mR = np.concatenate([np.zeros(d12), mus[:-d12]])
L = mus + sfx + hum + verb(mus, 1.4, 1) * .25 + verb(sfx, 1.8, 2) * .3
R = mR + sfx + hum + verb(mus, 1.4, 3) * .25 + verb(sfx, 1.8, 4) * .3
mix = np.stack([L, R], 1); mix /= np.abs(mix).max() / .89
wavfile.write(os.path.join(H, "mix.wav"), SR, (mix * 32767).astype(np.int16)); print("ok")
