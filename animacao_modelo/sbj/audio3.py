"""FvF áudio original sintetizado: trilha por cena + efeitos (estéreo, reverb)."""
import os, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR, DUR = 48000, 75.2; OFF = 0.; N = int(SR * DUR); g = np.random.default_rng(3); H = os.path.dirname(os.path.abspath(__file__))
mus, sfx = np.zeros(N), np.zeros(N)
def T(d): return np.arange(int(SR * d)) / SR
def F(x, k, f): return sosfilt(butter(2, f, k, fs=SR, output="sos"), x)
def nz(d): return g.uniform(-1, 1, int(SR * d))
def env(d, a=.005, r=.3): t = T(d); return np.minimum(1, t / a) * np.exp(-t / r)
ST, E0 = 1.12, 64.5 * 1.12
def add(tr, t, s, v=1.):
    t = t * ST if t < 64.5 else t - 64.5 + E0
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
# ---------------- trilha por cena ----------------
add(sfx, 0, riser(.5), .5); add(sfx, .3, whoosh(.4), .8); add(sfx, .55, S(thud(), rope(.3)), 1.); add(sfx, .6, giggle(1, 600) * 0, 0)
add(sfx, .62, slide(.25, 900, 1600), .5); add(sfx, 1.3, tape(.7), .9); add(sfx, 1.3, static(.6), .15)
# c1 espião (2-10)
bassline(2.0, 6.2, 118, [40, 47, 43, 45, 40, 47, 46, 45], .55, mel=[0, 64, 0, 67, 0, 66, 0, 64]); add(sfx, 2.2, chalk(1.6), .7)
add(sfx, 4.0, chime(NT(84), .6), .5); add(sfx, 4.1, giggle(3, 520), .7); add(sfx, 4.6, giggle(3, 440), .6)
bassline(6.2, 8.3, 118, [28, 28, 29, 28], .5, hat=False); steps(6.3, 9.1, 3, "h", .5); add(sfx, 8.3, scratch(), .6)
add(sfx, 8.35, pop(900), .6); add(sfx, 8.55, pop(1100), .6); add(sfx, 9.7, whoosh(.3), .6)
# c2 plano A (10-20)
add(sfx, 10.5, thud(), .8); add(sfx, 11.0, S(thud(), boing(.3, 300)), .7)
MEL = [72, 76, 79, 76, 74, 77, 81, 77, 72, 76, 79, 84, 83, 79, 76, 72]
for i, x in enumerate(np.arange(11.5, 16.4, .25)): add(mus, x, sq(NT(MEL[i % 16]), .2, .06), .09); add(mus, x, tri(NT(MEL[i % 16] - 24), .2, .1), .25) if i % 2 == 0 else None
steps(12.3, 14.4, 3, "h", .55); add(sfx, 14.5, servo(.3, 300, 200), .8); add(sfx, 14.7, slide(.25, 600, 900), .4)
add(sfx, 15.6, S(whoosh(.5), boing(.5, 140)), .8); add(sfx, 16.1, step_h(), .7); add(sfx, 16.4, scratch(), .8); steps(16.5, 17.8, 3, "h", .45)
bassline(16.6, 18.6, 130, [38, 38, 41, 43], .45); steps(17.6, 18.6, 6, "s", .4)
add(sfx, 18.6, slide(.7, 1600, 200), .9); add(sfx, 19.3, thud(), .5); add(sfx, 19.0, giggle(2, 700) * .0, 0)
for x in np.arange(19.0, 19.7, .1): add(sfx, x, F(nz(.04), "highpass", 5000) * env(.04, .001, .01), .3)  # hélice
# c3 plano B (20-30)
bassline(20, 23.6, 140, [43, 50, 43, 50, 41, 48, 41, 48], .5, mel=[0, 67, 0, 71, 0, 69, 0, 67]); add(sfx, 20.1, scrape(1.4), .4)
add(sfx, 21.7, chime(NT(88), .7), .5); add(sfx, 21.8, giggle(3, 560), .6); steps(22.2, 23.6, 6, "s", .35)
add(sfx, 23.75, S(hit(.6, 50), metal(.5, 900) * .4), .9); add(sfx, 23.75, slide(.25, 800, 2400), .7)
add(sfx, 24.0, boing(.5, 220), .8); add(sfx, 24.0, slide(.9, 400, 1600), .5); add(sfx, 25.0, S(thud(), hit(.8, 45), clank()), 1.)
for x in np.arange(25.1, 27.0, .3): add(sfx, x, tweet(2400 + 400 * ((x * 10) % 3)), .4)
steps(25.7, 27.2, 3, "h", .5); add(sfx, 27.3, servo(.25, 300, 500), .7); add(sfx, 27.7, servo(.25, 500, 300), .7); add(sfx, 28.0, zap(.1), .3)
add(sfx, 28.3, slide(.3, 500, 350), .4); steps(28.7, 30, 3, "h", .45); add(sfx, 29.7, whoosh(.3), .6)
# c4 plano C (30-40) circo
bassline(30, 32.4, 170, [48, 55, 52, 55, 50, 57, 53, 57], .55, mel=[72, 76, 79, 76, 74, 77, 81, 77])
for x in np.arange(30.2, 32.4, .5): add(sfx, x, giggle(1, 500 + 80 * (x % 1)), .4)
steps(31.7, 35.6, 3, "h", .5); add(sfx, 32.4, slide(.3, 1500, 500), .6)
for x in (31.9, 32.3, 32.6, 33.4): add(sfx, x, squeak() * 1.5, .5)
add(sfx, 33.0, S(pop(500), F(nz(.15), "highpass", 1000) * env(.15, .001, .03)), 1.0)
bassline(34.8, 38.4, 190, [48, 53, 55, 53], .5, mel=[79, 78, 79, 78, 76, 74, 72, 74])
for x in np.arange(34.8, 38.4, .35): add(sfx, x, whoosh(.3), .35)
add(sfx, 35.5, slide(1.6, 400, 1800), .4); add(sfx, 37.1, slide(1.3, 1800, 300), .4); add(sfx, 38.4, S(thud(), hit(.6, 55), clank()), 1.)
for x in np.arange(38.5, 39.6, .3): add(sfx, x, tweet(), .35)
# c5 rede (40-51) épico
for i, x in enumerate(np.arange(40, 46.0, 1.2)): add(mus, x, brass(NT([40, 43, 45, 47, 48][i % 5]), 1.15), .55)
for x in np.arange(42.8, 46.0, .3): add(mus, x, hit(.3, 48), .45)
add(sfx, 41.2, rope(1.4), .7); add(sfx, 42.6, pop(1500), .4); add(sfx, 42.7, giggle(3, 520), .6); steps(42.9, 45.2, 2.5, "h", .7)
add(mus, 43.6, riser(1.6), .5); add(sfx, 45.2, giggle(5, 600), .9); add(sfx, 46.0, slide(.6, 500, 1800), .7); add(sfx, 46.1, rope(.5), .9)
add(sfx, 46.6, whoosh(.3), .9); add(sfx, 46.9, S(thud(), rope(.3), hit(.5, 70)), 1.); add(sfx, 47.6, slide(.3, 700, 1000), .5)
for x in np.arange(47.9, 51, .55): add(sfx, x, tri(NT(96), .05, .02), .15)  # grilos
add(sfx, 48.2, servo(.3, 300, 450), .6)
# c6 rendição (51-57) triste
for i, f in enumerate((47, 46, 45, 44)): add(mus, 51.2 + i * .55, brass(NT(f), .5 if i < 3 else 1.3), .65)
for i, x in enumerate(np.arange(53, 57, .5)): add(mus, x, chime(NT([64, 62, 60, 59, 57, 55, 57, 59][i % 8]), .6), .3)
for x in np.arange(51.1, 56.5, .25): add(sfx, x, F(nz(.08), "bandpass", [1000, 4000]) * env(.08, .005, .03), .15)  # bandeira
steps(53.4, 54.0, 3, "h", .5); add(sfx, 54.0, servo(.35, 300, 200), .7); add(sfx, 54.6, zap(.1), .3); add(sfx, 54.8, squeak(), .5); steps(55.4, 57, 3, "h", .45)
add(sfx, 55.7, F(nz(.8), "lowpass", 1200) * np.sin(np.pi * T(.8) / .8) * .5, .8)  # suspiro
# c7 final (57-64.5)
for x in np.arange(57, 60.4, 1.7): add(sfx, x, snore(1.6), .5)
for i, x in enumerate(np.arange(57, 59.6, .3)): add(mus, x, tri(NT([45, 0, 48, 0, 47, 0, 45, 0, 43][i % 9] or 1), .12, .05), .4 if i % 2 == 0 else 0)
steps(57.1, 58.8, 4, "s", .2); add(sfx, 59.0, F(nz(.5), "highpass", 2500) * np.sin(np.pi * T(.5) / .5), .5)  # shhh
add(sfx, 59.75, hi(), 1.3); add(sfx, 59.75, pop(1400), .3)
add(sfx, 60.4, S(zap(.15), hit(1.2, 40) * 1.2), 1.); add(sfx, 60.5, servo(.5, 250, 150), 1.); add(mus, 60.4, brass(NT(28), 1.0), .7)
add(sfx, 61.4, S(pop(600), hit(.2, 120)), .8); add(sfx, 61.5, mmph(), .9)
for x in np.arange(61.8, 63.0, .4): add(mus, x, hit(.3, 45), .5)
add(sfx, 63.0, S(hit(1.0, 38) * 1.3, F(nz(.2), "lowpass", 600) * env(.2, .001, .05)), 1.); add(sfx, 63.45, zap(.08), .4); add(sfx, 64.25, zap(.08), .4)
# c8 Springtrap like/inscrever (64.5-67.26)
for i, x in enumerate(np.arange(64.5, 67.2, .18)): add(mus, x, sq(NT([72, 76, 79, 84, 79, 76][i % 6]), .14, .06), .12)
bassline(64.5, 67.2, 150, [48, 55, 53, 55], .4); steps(64.5, 65.1, 3, "h", .5)
add(sfx, 65.0, servo(.3, 300, 600), .7); add(sfx, 65.45, S(pop(1500), hit(.2, 120)), 1.); add(sfx, 65.5, chime(NT(84), .6), .5)
add(sfx, 65.8, servo(.3, 600, 300), .7); add(sfx, 66.15, S(pop(1700), hit(.2, 120)), 1.)
for x in np.arange(66.2, 67.2, .09): add(sfx, x, chime(NT(96), .1), .25)  # sininho
add(sfx, 66.6, zap(.08), .3)
for x in (10.2, 20.3, 30.0, 41.0):  # balão de pensamento: brilho mágico
    for i, m in enumerate((72, 76, 79, 84, 88)): add(sfx, x + i * .05, chime(NT(m), .5), .35)
    add(sfx, x + 2.45, pop(1000), .5)
t = T(DUR); hum = (np.sin(2 * np.pi * 60 * t) * .2 + F(nz(DUR), "lowpass", 200) * .4) * .18
def verb(x, sec, seed):
    r = np.random.default_rng(seed); n = int(sec * SR); ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR / (sec / 5)); ir /= np.sqrt((ir ** 2).sum()); return fftconvolve(x, ir)[:N]
d12 = int(.012 * SR); mR = np.concatenate([np.zeros(d12), mus[:-d12]])
L = mus + sfx + hum + verb(mus, 1.2, 1) * .2 + verb(sfx, 1.4, 2) * .25
R = mR + sfx + hum + verb(mus, 1.2, 3) * .2 + verb(sfx, 1.4, 4) * .25
mix = np.stack([L, R], 1); mix /= np.abs(mix).max() / .89
wavfile.write(os.path.join(H, "mix.wav"), SR, (mix * 32767).astype(np.int16)); print("ok")
