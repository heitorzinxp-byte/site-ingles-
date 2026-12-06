"""FvF áudio original sintetizado: trilha por cena + efeitos (estéreo, reverb)."""
import os, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR, DUR = 48000, 61.3; OFF = 0.; N = int(SR * DUR); g = np.random.default_rng(3); H = os.path.dirname(os.path.abspath(__file__))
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
# ================= TRILHA =================
OFF = 1.3; t = T(60); drone = (np.sin(2 * np.pi * 41.2 * t) + .5 * np.sin(2 * np.pi * 61.7 * t)) * .25
lvl = np.interp(t, [0, 5, 16, 21, 26, 36.4, 36.5, 42, 51, 51.2, 55, 60], [.5, .6, .3, .2, .5, .7, 0, .3, .8, 0, .4, .2]); add(mus, 0, drone * lvl)
def beat(a, b, bpm, bass, kit=1., v=1.):
    st = 60 / bpm / 4; i = 0; x = a
    while x < b:
        bar, s = (i // 16) % len(bass), i % 16
        if s % 2 == 0: add(mus, x, tri(NT(bass[bar]), st * 1.8), .5 * v)
        if s % 4 == 0: add(mus, x, hit(.3, 55), .7 * v)
        if s in (4, 12) and kit: add(mus, x, S(F(nz(.12), "bandpass", [1500, 6000]) * env(.12, .001, .04), tri(190, .12, .03) * .4), .5 * v)
        if s % 2 == 1 and kit: add(mus, x, F(nz(.03), "highpass", 7000) * env(.03, .0005, .01), .3 * v)
        if s % 3 == 0: add(mus, x, sq(NT(bass[bar] + 24 + [0, 3, 7][s % 3]), st * .8, .04), .08 * v)
        x += st; i += 1
beat(7, 16, 140, [40, 40, 43, 38], 1, .9); beat(16, 21, 120, [40, 41], 0, .6); beat(30, 36.4, 165, [40, 43, 45, 46], 1, 1.)
for k in np.arange(26, 30, .8): add(mus, k, hit(.4, 45), .5); add(mus, k + .2, hit(.3, 42), .3)  # coração
MEL = [57, 60, 64, 62, 60, 57, 55, 57, 52, 55, 57, 60, 59, 57, 55, 52]  # melodia original de caixa de música
for i, x in enumerate(np.arange(42, 49, .35)): add(mus, x, chime(NT(MEL[i % 16] + 12), .6), .5)
for i, x in enumerate(np.arange(42, 49, 1.4)): add(mus, x, brass(NT([33, 36, 31, 33, 28][i % 5]), 1.35), .6)
for x in np.arange(46, 49, .375): add(mus, x, hit(.5, 40), .6)
beat(49, 51, 180, [33, 33], 1, 1.1); add(mus, 49.0, riser(2.0), .7)
for i, f in enumerate((45, 43, 41, 40)): add(mus, 52 + i * .7, brass(NT(f), .9), .5)
for i, x in enumerate(np.arange(57.4, 59.5, .25)): add(mus, x, sq(NT([60, 64, 67, 72][i % 4]), .2, .08), .12)
# ================= EFEITOS =================
add(sfx, 0, static(.4), .7); add(sfx, .4, static(2.2), .12); add(sfx, .5, creak(2.0), .8); add(sfx, 1.75, pop(500), .4); add(sfx, 1.75, hit(1.2, 38), .7)
add(sfx, 2.6, static(.1), .5)
for x in (2.9, 3.3, 3.6): add(sfx, x, servo(.25), .8)
add(sfx, 3.4, laugh(3, 110), 1.0); add(sfx, 4.0, static(.15), .6); add(sfx, 4.05, S(hit(1.5, 45), metal(1.0, 300)), .9); add(sfx, 4.1, riser(.8)[::-1], .3)
add(sfx, 5.0, creak(.9), .8); add(sfx, 5.2, pop(1300), .6)
for x in np.arange(5.9, 7, .25): add(sfx, x, step_f(), .7)
add(sfx, 7, engine(4, 60, 320), .35)
sp = 7.0
while sp < 11: add(sfx, sp, step_f(), .7); sp += .22 - .12 * (sp - 7) / 4
for x in (8, 9.2, 10.3): add(sfx, x, whoosh(.5), .5)
for x in (11.1, 11.4): add(sfx, x, servo(.25, 250, 500), .9)
add(sfx, 12.2, whoosh(.5), .9); add(sfx, 12.5, jaw(), .7); add(sfx, 13.0, S(hit(1.2, 40) * 1.3, clank()), 1.0); add(sfx, 13.05, crackle(.8), .8)
add(sfx, 13.4, hit(.8, 60), .8); add(sfx, 13.6, metal(.3, 1200), .4)
for x in np.arange(13.7, 14.5, .12): add(sfx, x, F(nz(.06), "bandpass", [2000, 6000]) * env(.06, .001, .02), .4)  # microfone deslizando
add(sfx, 16.1, scrape(1.0), .8)
for x in (16.6, 17.2, 17.7): add(sfx, x, jaw(), .8)
for x in (18.2, 18.7, 19.1): add(sfx, x, servo(.3, 200, 450), .9)
add(sfx, 19.6, whoosh(.4), .8); add(sfx, 19.95, clank(), .9); add(sfx, 19.95, crackle(.4), .5)
add(sfx, 21.0, laugh(5, 105), 1.1); add(sfx, 21.0, F(laugh(5, 105), "lowpass", 800), .3)
for x in (21.3, 21.9, 22.4, 22.8, 24.1, 25.0): add(sfx, x, zap(.12), .5)
for x in np.arange(23.5, 26, .6): add(sfx, x, step_h(), .7)
for x in (26.4, 27.3, 28.1): add(sfx, x, servo(.3, 400, 250), .7)
add(sfx, 28.6, laugh(3, 95)[:, ] * .6, .9); add(sfx, 29.2, pop(700), .5)
add(sfx, 30, engine(6, 50, 420), .4)
sp = 30.0
while sp < 36: add(sfx, sp, step_f(), .7); sp += .24 - .15 * (sp - 30) / 6
for x in (31.5, 33, 34.3, 35.4): add(sfx, x, whoosh(.45), .6)
add(sfx, 35.75, whoosh(.3), .8); add(sfx, 36.4, S(hit(1.5, 35) * 1.4, clank(), metal(1.2, 250)), 1.0)
for s0 in (36.4, 37.1, 37.6, 38.3): add(sfx, s0, S(crackle(.9), zap(.2)), .8)
add(sfx, 38.65, zap(.35) * 1.5, 1.0)
for x in (40.2, 41.2): add(sfx, x, S(crackle(.25), zap(.1)), .6)
for x in (42.5, 43.4, 44.3): add(sfx, x, servo(.35, 500, 300), .6)
for x in np.arange(44, 49, .7): add(sfx, x, step_h(), .7)
for x in np.arange(46, 49, .75): add(sfx, x, whoosh(.25), .35); add(sfx, x, static(.05), .3)
add(sfx, 46.0, scrape(.7), .6); add(sfx, 49, engine(1.6, 80, 400), .5)
sp = 49.0
while sp < 50.6: add(sfx, sp, step_f(), .8); sp += .12
add(sfx, 50.6, whoosh(.3), 1.0); add(sfx, 50.65, servo(.2, 300, 900), 1.0)
add(sfx, 51.0, S(hit(2.5, 30) * 1.6, clank(), metal(1.8, 180)), 1.2); add(sfx, 51.05, crackle(1.4), 1.0)
for x in (51.5, 51.8, 52.3): add(sfx, x, metal(.3, 800), .4)
add(sfx, 53, crackle(.3), .3); add(sfx, 54, zap(.1), .3); add(sfx, 55.0, servo(.4, 300, 200), .8)
add(sfx, 55.8, laugh(6, 100), 1.2); add(sfx, 56.6, hit(1.0, 40), .7)
for x in np.arange(57.4, 58.1, .18): add(sfx, x, step_h(), .4)
add(sfx, 58.1, pop(1500), .9); add(sfx, 58.9, pop(1700), .9)
for k in range(3): add(sfx, 58.95 + k * .12, chime(2637, .6), .5)
add(sfx, 59.5, static(.5), .8)
OFF = 0.
for x in np.arange(0, 1.15, .1): add(sfx, x, step_f(), .9)
add(sfx, 0, engine(1.15, 120, 500), .5); add(sfx, .3, whoosh(.5), .7); add(sfx, .6, whoosh(.5), .8)
t_ = T(.55); scr = np.tanh((((np.cumsum(400 + 900 * t_ / .55) / SR) % 1 * 2 - 1) + F(nz(.55), "bandpass", [1500, 7000])) * 4) * np.minimum(1, (.55 - t_) / .05) * .6
add(sfx, .6, scr, 1.0); add(sfx, 1.15, S(hit(1.2, 35) * 1.3, metal(.6, 300)), 1.0); add(sfx, 1.15, static(.3), 1.0)
# ambiente: zumbido elétrico (some no apagão 38.7-42)
t = T(61.3); hum = (np.sin(2 * np.pi * 60 * t) * .2 + F(nz(61.3), "lowpass", 200) * .4); hum[int(40 * SR):int(43.3 * SR)] *= .05; hum *= .25
def verb(x, sec, seed):
    r = np.random.default_rng(seed); n = int(sec * SR); ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR / (sec / 5)); ir /= np.sqrt((ir ** 2).sum()); return fftconvolve(x, ir)[:N]
d12 = int(.012 * SR); mR = np.concatenate([np.zeros(d12), mus[:-d12]])
L = mus + sfx + hum + verb(mus, 1.3, 1) * .25 + verb(sfx, 1.8, 2) * .35
R = mR + sfx + hum + verb(mus, 1.3, 3) * .25 + verb(sfx, 1.8, 4) * .35
mix = np.stack([L, R], 1); mix /= np.abs(mix).max() / .89
wavfile.write(os.path.join(H, "mix.wav"), SR, (mix * 32767).astype(np.int16)); print("ok")
