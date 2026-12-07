"""FvF áudio original sintetizado: trilha por cena + efeitos (estéreo, reverb)."""
import os, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR, DUR = 48000, 107.6; OFF = 0.; N = int(SR * DUR); g = np.random.default_rng(3); H = os.path.dirname(os.path.abspath(__file__))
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
add(sfx, 0.0, S(chime(NT(84), 1.5), chime(NT(91), 1.5)), .6); add(sfx, .4, S(hit(.8, 50), brass(NT(45), .8)), 1.); add(sfx, .7, whoosh(.3), .6); add(sfx, 1.0, S(zap(.3), crackle(.6), hit(.6, 40)), 1.); add(sfx, 1.3, brass(NT(52), 1.6), .8); add(sfx, 3.6, whoosh(.3), .5)
# c1 palco
show(4.0, 7.0, .55); add(mus, 7.0, tape(.7), .5); add(sfx, 7.2, creak(1.4), .7); add(sfx, 8.2, S(servo(.5, 200, 500), creak(.8)), .7); heart(7.4, 11.6, 100, .45); drone(7.4, 11.6, 36.7, .8)
for i in range(4): add(sfx, 8.2 + i * .2, jaw(), .3)
steps(9.4, 10.8, 2.6, "h", .6); add(sfx, 10.9, S(servo(.3, 300, 600), jaw()), .6); steps(11.6, 12.3, 6, "s", .4); whis(12.6); add(sfx, 12.6, pop(1200), .5); point_(12.65, True) if False else None
add(sfx, 12.7, S(hit(.4, 80), chime(NT(79), .4)), .5); add(sfx, 13.7, whoosh(.3), .5)
# rodadas
bassline(14, 33, 160, [40, 40, 43, 45, 40, 47], .4, mel=[64, 0, 67, 0, 69, 67, 0, 64])
card_(15.2, 1)
for i in range(3): add(sfx, 16.4 + i * .3, chime(NT(76), .3), .6)
whis(17.3)
for x in np.arange(17.4, 20.0, .14): add(sfx, x, step_f(), .45)
add(sfx, 18.17, S(bangd(), crackle(.8), metal(.5, 300)), 1.3)
for x in np.arange(18.9, 20.5, .3): add(sfx, x, tweet(2600), .22)
point_(20.0, True); add(sfx, 20.2, giggle(4, 520), .3); add(sfx, 23.3, whoosh(.3), .5)
card_(24.0, 2); whis(25.6)
for x in np.arange(26.0, 29.0, .55): add(sfx, x, S(scrape(.5), servo(.3, 200, 380)), .5)
add(sfx, 27.0, mmph(), .5); add(sfx, 29.5, S(jaw(), servo(.4, 150, 90), guitar(70)), 1.); add(sfx, 29.6, S(boing(.3, 500), squeak()), .6)
add(sfx, 30.0, S(whoosh(.6), slide(.6, 900, 300)), .8); add(sfx, 30.8, thud(), .6); point_(31.0, False); add(sfx, 32.3, whoosh(.3), .5)
card_(33.0, 3); add(sfx, 34.45, S(F(nz(.15), "highpass", 3000) * env(.15, .001, .04), woodblock(1500)), .8); add(sfx, 34.5, sparkle(.6), .5)
for i, x in enumerate(np.arange(35.1, 38.1, .32)): add(mus, x, tri(NT([50, 57, 53, 60][i % 4]), .3, .2), .35); add(mus, x + .16, woodblock(2200, .05), .12)
for i, x in enumerate(np.arange(35.1, 38.1, .64)): add(mus, x, S(chime(NT([74, 77, 81, 79][i % 4]), .5)), .25)
for x in np.arange(35.1, 38.0, .45): add(sfx, x + g.uniform(0, .1), scribble(.35), .6)
for x in np.arange(35.4, 38.1, .4): add(sfx, x, brush(.25), .5)
add(sfx, 36.2, mmph(), .35); add(sfx, 37.4, giggle(3, 300), .3); add(sfx, 38.2, S(slide(.4, 500, 900)), .3)
add(sfx, 38.5, S(woodblock(800), woodblock(600)), .5); add(sfx, 39.25, S(tiny_voice(500), slide(.3, 700, 400)), .5)
add(sfx, 40.2, S(fanfare(67, 1.2), sparkle(1.0)), .7); point_(40.2, False); add(sfx, 40.4, S(slide(.8, 600, 250)), .35); add(sfx, 40.5, laugh(3, 140), .35); add(sfx, 41.3, whoosh(.3), .5)
card_(42.0, 4); whis(43.3)
for i, x in enumerate(np.arange(43.8, 46.6, .175)): add(mus, x, sq(NT([72, 74, 76, 79, 76, 74, 72, 67][i % 8]), .15, .06), .16)
steps(43.8, 46.6, 3.2, "h", .35); add(sfx, 46.6, S(scratch(), tape(.4)), .9)
add(sfx, 46.95, S(slide(.25, 400, 1200)), .5); steps(46.9, 47.3, 8, "h", .5); add(sfx, 47.3, S(boing(.6, 140), hit(.4, 70)), 1.2); add(sfx, 47.35, whoosh(.6), .6)
add(sfx, 48.0, S(thud(), metal(.3, 400)), .9); add(sfx, 47.8, S(squeak(), servo(.3, 300, 120)), .5)
for x in np.arange(48.1, 50.4, .3): add(sfx, x, tweet(2600), .2)
point_(48.5, False); add(sfx, 48.7, laugh(4, 110), .4); add(sfx, 50.6, whoosh(.3), .4)
# tristeza 1x3
for i, m in enumerate((64, 62, 60, 59, 55)): add(mus, 51.1 + i * .7, tri(NT(m), .7, .5), .5)
add(sfx, 51.0, F(nz(4.0), "bandpass", [800, 6000]) * .12 * np.minimum(1, T(4.0) / .3), .6); add(sfx, 51.6, laugh(4, 110), .35); add(sfx, 53.0, S(hit(.5, 60), brass(NT(48), 1.0), chime(NT(79), .6)), .9); add(mus, 53.2, riser(1.6), .5)
# plano
for i, x in enumerate(np.arange(55.2, 62, .25)): add(mus, x, tri(NT([60, 64, 67, 64, 62, 65, 69, 65][i % 8]), .2, .08), .35)
add(sfx, 56.0, S(chime(NT(84), 1.0), chime(NT(91), 1.0)), .8); add(sfx, 57.0, S(pop(900), pop(1300)), .5); add(sfx, 59.5, S(pop(1000), pop(1400)), .5); add(sfx, 61.6, whoosh(.3), .4)
# plano 1 e 2
bassline(62, 80, 150, [43, 43, 47, 50], .45, mel=[67, 71, 74, 0, 71, 0, 67, 0])
steps(62, 65.4, 5, "s", .35); add(sfx, 63.0, giggle(4, 520), .5); add(sfx, 64.0, servo(1.0, 600, 300), .5); add(sfx, 65.4, S(clank(), pop(700)), 1.)
add(sfx, 66.0, spin(2.2), .9); add(sfx, 68.2, S(bangd() * 1.4, metal(1.4, 180) * 1.6, metal(1.0, 330), clank(), hit(.8, 40)), 1.6); add(sfx, 68.22, S(metal(1.8, 95) * 1.2, crackle(.5)), 1.0); add(sfx, 68.5, S(creak(.9), metal(.6, 520) * .5), .6)
for i in range(3): add(sfx, 68.3 + i * .14, thud(), .5)
point_(69.4, True); add(sfx, 69.6, giggle(5, 560), .5); add(sfx, 71.6, whoosh(.3), .4)
steps(72, 74, 4, "h", .5); add(sfx, 73.0, S(slide(1.2, 1500, 500), scrape(1.2)), .6); add(sfx, 74.0, S(whoosh(.5), boing(.3, 160)), .7); add(sfx, 74.5, thud(), .6); add(sfx, 74.9, S(bangd(), crackle(.7)), 1.2)
for i in range(3): add(sfx, 75.0 + i * .14, thud(), .5)
for x in np.arange(75.2, 77.4, .3): add(sfx, x, tweet(2600), .2)
point_(77.6, True); add(sfx, 79.6, whoosh(.3), .4)
# final
card_(80.0, 6); add(sfx, 80.6, S(F(nz(1.2), "highpass", 3000) * env(1.2, .01, .5)), .4); heart(81.0, 84.4, 120, .55); pad(81.0, 87.4, [40, 43, 47, 50], .8); drone(81, 87.4, 36.7, 1.); add(sfx, 82.2, S(zap(.2), crackle(.5)), .5); add(sfx, 83.4, jaw(), .6)
add(mus, 84.4, riser(3.0), .7)
for i, x in enumerate(np.arange(84.4, 87.4, .3)): add(sfx, x, step_h(), .6 + i * .03)
add(sfx, 87.4, S(bangd() * 1.4, bangd(), hit(1.5, 35) * 1.3, crackle(1.5)), 1.6); add(sfx, 87.7, F(nz(2.5), "lowpass", 1200) * np.exp(-T(2.5) / .8), .6)
add(sfx, 88.0, S(whoosh(.6), whoosh(.6)), .6); add(sfx, 88.5, S(thud(), thud(), metal(.5, 300)), .8)
for x in np.arange(88.8, 91.6, .3): add(sfx, x, tweet(2600), .22)
add(sfx, 91.6, whoosh(.3), .5)
# resolução: empate -> cupcake -> Toys vencem
add(sfx, 92.2, S(chime(NT(72), .6), chime(NT(72), .6)), .5); add(sfx, 92.3, F(nz(1.5), "lowpass", 600) * .2, .4)
add(sfx, 92.9, S(servo(.8, 120, 380), creak(.8)), .7); add(sfx, 93.3, S(jaw(), guitar(65)), .6); pad(92.8, 94.4, [38, 41, 44], .7)
for i, x in enumerate(np.arange(93.0, 93.9, .15)): add(sfx, x, S(boing(.18, 500 + 60 * i), tiny_voice(900 + 40 * i) * .3), .35)
add(sfx, 93.9, S(whoosh(.4), slide(.4, 600, 1400)), .6); add(sfx, 94.3, bonk(), 1.4); add(sfx, 94.32, S(hit(.6, 45), crackle(.5)), 1.0); add(sfx, 94.6, S(slide(.6, 700, 120), metal(.4, 300)), .6)
for x in np.arange(94.6, 95.8, .3): add(sfx, x, tweet(2700), .22)
add(sfx, 94.8, S(boing(.3, 400), tiny_voice(1100)), .45); add(sfx, 94.9, S(servo(.5, 200, 700), riser(.5)), .6)
add(sfx, 95.6, S(fanfare(60, 2.0), subdrop(1.0)), 1.0); add(sfx, 95.6, cheer(2.4), .8); point_(95.6, True); add(sfx, 95.7, sparkle(1.6), .6)
for x in np.arange(96.2, 96.6, .4): add(sfx, x, squeak(), .5)
add(sfx, 96.6, S(whoosh(.4), slide(.4, 1500, 500)), .7)
add(sfx, 97.0, S(pop(600), clank() * .6, hit(.3, 90)), 1.); add(sfx, 97.05, zap(.08), .3); show(97.2, 103.6, .6); add(sfx, 97.3, cheer(5.5), .45)
for x in np.arange(97.5, 103.5, .5): add(sfx, x, F(nz(.05), "highpass", 3000) * env(.05, .001, .02), .2)
steps(100.2, 101.0, 6, "s", .4); add(sfx, 100.4, S(pop(1200), slide(.3, 800, 1400)), .5); add(sfx, 100.95, S(boing(.5, 220), whoosh(.4)), .7); add(sfx, 101.6, thud(), .5); add(sfx, 102.2, S(giggle(5, 480), laugh(4, 130) * .5), .6)
add(sfx, 103.3, S(hit(.6, 50), brass(NT(48), .8)), .8)
# like + inscrever
add(sfx, 104.0, whoosh(.3), .4)
for i, x in enumerate(np.arange(104.3, 107.5, .18)): add(mus, x, sq(NT([72, 76, 79, 84, 79, 76][i % 6]), .14, .06), .11)
add(sfx, 104.95, S(pop(1500), hit(.2, 120)), 1.); add(sfx, 106.05, S(pop(1700), hit(.2, 120)), 1.)
for x in np.arange(106.15, 106.9, .09): add(sfx, x, chime(NT(96), .1), .22)
t = T(DUR); hum = F(nz(DUR), "lowpass", 200) * .05
def verb(x, sec, seed):
    r = np.random.default_rng(seed); n = int(sec * SR); ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR / (sec / 5)); ir /= np.sqrt((ir ** 2).sum()); return fftconvolve(x, ir)[:N]
d12 = int(.012 * SR); mR = np.concatenate([np.zeros(d12), mus[:-d12]])
L = mus + sfx + hum + verb(mus, 1.4, 1) * .25 + verb(sfx, 1.6, 2) * .28
R = mR + sfx + hum + verb(mus, 1.4, 3) * .25 + verb(sfx, 1.6, 4) * .28
mix = np.stack([L, R], 1); mix /= np.abs(mix).max() / .89
wavfile.write(os.path.join(H, "mix.wav"), SR, (mix * 32767).astype(np.int16)); print("ok")
