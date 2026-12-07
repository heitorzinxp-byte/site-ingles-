"""FvF áudio original sintetizado: trilha por cena + efeitos (estéreo, reverb)."""
import os, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR, DUR = 48000, 111.6; OFF = 0.; N = int(SR * DUR); g = np.random.default_rng(3); H = os.path.dirname(os.path.abspath(__file__))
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
# c0 título
add(sfx, 0.05, S(hit(.8, 50), brass(NT(45), .8)), 1.); add(sfx, .6, whoosh(.3), .6); add(sfx, .9, S(zap(.3), crackle(.6), hit(.6, 40)), 1.); add(sfx, 1.2, brass(NT(52), 1.2), .8); add(sfx, 3.2, whoosh(.3), .5)
# c1 palco
show(3.5, 6.1, .55); add(mus, 6.1, tape(.7), .5); add(sfx, 6.3, creak(1.4), .7); add(sfx, 6.4, S(boing(.3, 200), boing(.3, 260)), .3)
add(sfx, 7.5, S(servo(.5, 200, 500), creak(.8)), .7); heart(7.0, 11.5, 100, .45); drone(7.0, 14, 36.7, .8)
for i in range(4): add(sfx, 7.5 + i * .2, jaw(), .3)
steps(8.7, 11.5, 2.4, "h", .6); add(sfx, 11.6, S(zap(.25), crackle(.6)), .7); add(sfx, 11.6, brass(NT(40), 1.5), .7); add(sfx, 12.8, jaw(), .6); add(sfx, 13.0, S(zap(.2), crackle(1.0)), .6); add(sfx, 13.7, whoosh(.3), .5)
# c2 duelos
for i in range(3): add(sfx, 14.05 + i * .55, chime(NT(76), .4), .6)
add(sfx, 15.8, whistle(), .8); bassline(15.8, 38, 168, [40, 40, 43, 45, 40, 47], .45, mel=[64, 0, 67, 0, 69, 67, 0, 64])
for x in np.arange(15.8, 18.6, .14): add(sfx, x, step_f(), .5)
add(sfx, 16.9, S(bangd(), crackle(.8), metal(.5, 300)), 1.3); add(sfx, 17.2, S(clank(), clank()), .6)
for x in np.arange(17.4, 19.5, .3): add(sfx, x, tweet(2600), .25)
for i, m in enumerate((72, 76, 79, 84)): add(sfx, 18.3 + i * .12, chime(NT(m), .5), .5)
add(sfx, 21.7, whoosh(.3), .5)
for x in np.arange(22.3, 26.4, .55): add(sfx, x, S(scrape(.5), servo(.3, 200, 380)), .5)
add(sfx, 23.5, mmph(), .5); add(sfx, 24.5, S(crackle(1.8), creak(1.6)), .7); add(sfx, 26.5, S(hit(.8, 45), crackle(.6)), 1.2); add(sfx, 26.6, S(whoosh(.6), slide(.6, 900, 300)), .8); add(sfx, 27.2, thud(), .5)
add(sfx, 29.7, whoosh(.3), .5)
for x in np.arange(30.0, 32.4, .12): add(sfx, x, S(clank() * .3, step_f()), .35)
add(sfx, 31.6, S(scrape(.8), servo(.6, 300, 900)), .6)
for x in (32.6, 33.4, 34.2, 35.0): add(sfx, x, boing(.4, 200), .5); add(sfx, x + .1, jaw(), .4)
add(sfx, 35.3, S(thud(), metal(.4, 500)), .9)
for x in np.arange(35.5, 37.6, .3): add(sfx, x, tweet(2800), .25)
add(sfx, 37.7, whoosh(.3), .5)
# c3 contra-ataque
steps(38.0, 39.2, 2.5, "h", .6)
for i, x in enumerate(np.arange(39.2, 41.8, .32 - .0)): add(sfx, x, whoosh(.25), .4 + i * .05)
add(sfx, 41.8, S(whoosh(.6), slide(.5, 600, 1600)), .8); add(sfx, 42.9, S(bangd(), crackle(.6)), 1.2)
for i in range(3): add(sfx, 43.0 + i * .15, thud(), .6)
add(sfx, 43.1, pop(1600), .5)
for x in np.arange(43.4, 44.7, .3): add(sfx, x, tweet(2600), .2)
add(sfx, 44.7, whoosh(.3), .5); bassline(45, 53, 150, [43, 43, 47, 50], .45, mel=[67, 71, 74, 0, 71, 0, 67, 0])
steps(45.0, 46.6, 6, "s", .4); add(sfx, 46.4, S(pop(1500), giggle(4, 520)), .7); steps(46.8, 48.6, 2.5, "h", .6); steps(46.8, 49, 6, "s", .3)
add(sfx, 48.6, whoosh(.4), .6); add(sfx, 48.9, S(bangd(), metal(.4, 400)), 1.1); add(sfx, 49.0, S(whoosh(.6), slide(1.0, 500, 1500)), .5)
for x in np.arange(49.2, 51, .3): add(sfx, x, tweet(2600), .2)
add(sfx, 50.0, pop(900), .7)
for i, m in enumerate((72, 76, 79, 84, 88)): add(sfx, 50.1 + i * .1, chime(NT(m), .5), .45)
add(sfx, 52.7, whoosh(.3), .5); add(sfx, 53.1, S(boing(.5, 150), whoosh(.6)), .8); add(sfx, 54.2, S(bangd() * 1.2, crackle(.9), clank()), 1.4)
for x in np.arange(54.6, 57.7, .3): add(sfx, x, tweet(2600), .2)
add(sfx, 57.7, whoosh(.3), .5)
add(sfx, 58.5, S(rope(.5), servo(.4, 400, 200)), .7); add(sfx, 59.4, S(hit(.6, 50), metal(.4, 600)), 1.); add(sfx, 60.2, whoosh(.2), .4)
add(sfx, 61.1, S(creak(1.0), mmph()), .9); add(sfx, 61.4, squeak(), .6); add(sfx, 62.5, whoosh(.2), .4); add(sfx, 63.4, S(hit(.4, 80), spin(1.2)), .9)
drone(58, 65, 41.2, .6); heart(58, 65, 130, .4)
# c4 plano dos Toys
for i, x in enumerate(np.arange(65.3, 69, .25)): add(mus, x, tri(NT([60, 64, 67, 64, 62, 65, 69, 65][i % 8]), .2, .08), .35)
add(sfx, 66.5, S(chime(NT(84), 1.0), chime(NT(91), 1.0)), .8)
for i, x in enumerate(np.arange(69, 76, .21)): add(mus, x, tri(NT([67, 0, 71, 0, 74, 72, 71, 0][i % 8] or 1), .18, .06), .3 if [67, 0, 71, 0, 74, 72, 71, 0][i % 8] else 0)
steps(69, 72.2, 5, "s", .35); add(sfx, 70.2, giggle(4, 520), .5); add(sfx, 71.0, servo(1.0, 600, 300), .5); add(sfx, 72.2, S(clank(), pop(700)), 1.)
add(sfx, 72.3, spin(2.2), .9); add(sfx, 74.4, S(thud(), metal(.4, 500)), .8); add(sfx, 74.6, giggle(5, 560), .6)
for x in np.arange(74.6, 76, .3): add(sfx, x, tweet(2700), .2)
add(sfx, 76.0, whoosh(.3), .4); bassline(76, 83, 160, [45, 45, 48, 50], .45, mel=[69, 0, 72, 74, 0, 72, 69, 0]); steps(76, 78, 3, "h", .5)
add(sfx, 77.0, S(slide(.8, 1500, 500), scrape(.8)), .6); add(sfx, 77.95, whoosh(.5), .6); add(sfx, 78.7, S(bangd(), crackle(.6)), 1.1)
for i in range(3): add(sfx, 78.8 + i * .14, thud(), .5)
add(sfx, 79.6, opening_ := servo(.8, 200, 500), .5); add(sfx, 80.4, whoosh(.5), .7); add(sfx, 81.6, S(thud(), F(nz(.6), "lowpass", 900) * env(.6, .01, .2)), 1.)
add(sfx, 82.7, whoosh(.3), .5)
heart(83, 86, 120, .55); drone(83, 89, 36.7, 1.); add(sfx, 83.3, S(zap(.2), crackle(.5)), .5); add(sfx, 84.8, jaw(), .6)
add(mus, 86, riser(3.0), .7)
for i, x in enumerate(np.arange(86, 89, .32 - .0)): add(sfx, x - i * .006 * i, step_h(), .6 + i * .03)
add(sfx, 89.0, S(bangd() * 1.4, bangd(), hit(1.5, 35) * 1.3, crackle(1.5)), 1.6); add(sfx, 89.3, S(F(nz(2.5), "lowpass", 1200) * np.exp(-T(2.5) / .8)), .6)
add(sfx, 89.6, S(whoosh(.6), whoosh(.6)), .6); add(sfx, 90.1, S(thud(), thud()), .8)
for x in np.arange(90.4, 94.6, .3): add(sfx, x, tweet(2600), .22)
add(sfx, 94.7, whoosh(.3), .5)
# c5 final
for x in np.arange(95.2, 98.8, .35): add(sfx, x, tweet(2600), .15)
add(sfx, 96.0, S(servo(1.2, 150, 400), creak(1.2)), .7); add(sfx, 97.6, S(thud(), metal(.3, 400)), .9); add(sfx, 97.75, S(thud(), metal(.3, 300)), .8)
for x in np.arange(99, 100.3, .4): add(sfx, x, squeak(), .5)
add(sfx, 100.3, S(pop(600), clank() * .4), .9); add(sfx, 100.35, zap(.08), .3); show(100.4, 106.2, .6)
for x in np.arange(102, 106, .5): add(sfx, x, F(nz(.05), "highpass", 3000) * env(.05, .001, .02), .2)
steps(103.4, 104.4, 6, "s", .4); add(sfx, 104.2, S(pop(1200), giggle(3, 520)), .5); add(sfx, 104.6, S(boing(.5, 220), whoosh(.4)), .7); add(sfx, 105.2, thud(), .5)
add(sfx, 106.2, S(hit(.6, 50), brass(NT(48), .8)), .8)
# c6 like + inscrever
add(sfx, 108.0, whoosh(.3), .4)
for i, x in enumerate(np.arange(108.3, 111.5, .18)): add(mus, x, sq(NT([72, 76, 79, 84, 79, 76][i % 6]), .14, .06), .11)
add(sfx, 108.95, S(pop(1500), hit(.2, 120)), 1.); add(sfx, 109.65, S(pop(1700), hit(.2, 120)), 1.)
for x in np.arange(109.75, 110.9, .09): add(sfx, x, chime(NT(96), .1), .22)
t = T(DUR); hum = F(nz(DUR), "lowpass", 200) * .05
def verb(x, sec, seed):
    r = np.random.default_rng(seed); n = int(sec * SR); ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR / (sec / 5)); ir /= np.sqrt((ir ** 2).sum()); return fftconvolve(x, ir)[:N]
d12 = int(.012 * SR); mR = np.concatenate([np.zeros(d12), mus[:-d12]])
L = mus + sfx + hum + verb(mus, 1.4, 1) * .25 + verb(sfx, 1.6, 2) * .28
R = mR + sfx + hum + verb(mus, 1.4, 3) * .25 + verb(sfx, 1.6, 4) * .28
mix = np.stack([L, R], 1); mix /= np.abs(mix).max() / .89
wavfile.write(os.path.join(H, "mix.wav"), SR, (mix * 32767).astype(np.int16)); print("ok")
