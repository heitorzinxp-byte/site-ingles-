"""5 trilhas originais ANIMADAS + ROMÂNTICAS para shorts (sem voz). Síntese própria (numpy/scipy), 48 kHz.
Uso: python3 trilhas.py <pasta_saida>  -> trilha1..5 .wav (normalizar/converter com ffmpeg)."""
import sys, os
import numpy as np, scipy.signal as ss
SR = 48000; RNG = np.random.default_rng(7)
def T(d): return np.arange(int(d * SR)) / SR
def NT(m): return 440. * 2 ** ((m - 69) / 12)
def _f(kind, f, o=2): return ss.butter(o, f, kind, fs=SR, output="sos")
def lp(x, f, o=2): return ss.sosfilt(_f("low", min(f, SR / 2 - 100), o), x)
def hp(x, f, o=2): return ss.sosfilt(_f("high", f, o), x)
def bp(x, a, b, o=2): return ss.sosfilt(_f("band", [a, b], o), x)
def nz(d): return RNG.uniform(-1, 1, int(d * SR))
def env(d, a=.005, r=.3): t = T(d); return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)
def saw(f, t): return 2 * ((f * t) % 1) - 1
def sq(f, t, w=.5): return np.where((f * t) % 1 < w, 1., -1.)
def tri(f, t): return 2 * np.abs(saw(f, t)) - 1
def NOTE(s):
    n = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[s[0]]; i = 1
    while i < len(s) and s[i] in "#b": n += 1 if s[i] == "#" else -1; i += 1
    return n + 12 * (int(s[i:]) + 1)
def CH(name):  # "Fmaj7" -> notas (graves para o meio)
    root = name[0] + (name[1] if len(name) > 1 and name[1] in "#b" else ""); q = name[len(root):]; r = NOTE(root + "3")
    iv = {"": (0, 4, 7), "m": (0, 3, 7), "maj7": (0, 4, 7, 11), "m7": (0, 3, 7, 10), "7": (0, 4, 7, 10), "sus4": (0, 5, 7), "add9": (0, 4, 7, 14)}[q]
    return [r + i for i in iv]
def MEL(s):  # colcheias: nota, "-" segura, "." pausa -> [(passo8, midi, dur8)]
    out = []; toks = [x for x in s.split() if x != "|"]
    for i, tk in enumerate(toks):
        if tk == "-":
            if out: out[-1][2] += 1
        elif tk != ".": out.append([i, NOTE(tk), 1])
    return out
# ---------- instrumentos ----------
def ks(f, d, bright=.6, damp=.996):  # corda dedilhada (Karplus-Strong vetorizado)
    P = max(2, int(SR / f)); n = int(d * SR); x = np.zeros(n); b = lp(RNG.uniform(-1, 1, P), 1500 + 7000 * bright); x[:P] = b
    a = np.zeros(P + 2); a[0] = 1; a[P] = -damp * .5; a[P + 1] = -damp * .5; return ss.lfilter([1.], a, x) * np.minimum(1, T(d) / .002)
def uke(f, d=.7): return ks(f, d, .7, .993) * .8
def kick(): t = T(.42); return np.sin(2 * np.pi * np.cumsum(48 + 110 * np.exp(-t * 28)) / SR) * np.exp(-t * 7) + lp(nz(.42), 3000) * np.exp(-t * 120) * .3
def clap():
    x = np.zeros(int(.3 * SR))
    for k, o in enumerate((0, .011, .022)): seg = nz(.3)[:len(x) - int(o * SR)] * np.exp(-T(.3)[:len(x) - int(o * SR)] * (60 if k < 2 else 14)); x[int(o * SR):] += seg
    return bp(x, 900, 4000) * 1.6
def snare(): t = T(.25); return bp(nz(.25), 1500, 8000) * np.exp(-t * 18) + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) * .6
def snap(): t = T(.12); return bp(nz(.12), 2000, 6000) * np.exp(-t * 60) * 1.4
def hat(o=False): d = .25 if o else .05; return hp(nz(d), 7000) * np.exp(-T(d) * (10 if o else 90)) * .7
def shaker(): d = .09; t = T(d); return bp(nz(d), 5000, 12000) * np.sin(np.pi * t / d) ** 2 * .6
def crash(): d = 1.8; return hp(nz(d), 5000) * np.exp(-T(d) * 2.2) * .6
def sub_bass(f, d): t = T(d); return np.tanh(1.6 * np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t / .005) * np.exp(-t * 2.2)
def saw_bass(f, d): t = T(d); x = saw(f, t) + saw(f * 1.003, t); return (lp(x, 500) + lp(x, 2200) * np.exp(-t * 14)) * .5 * np.minimum(1, t / .003) * np.exp(-t * 3)
def slap(f, d): t = T(d); x = saw(f, t) * .6 + np.sin(2 * np.pi * f * t); return (lp(x, 900) + bp(x, 1500, 4000) * np.exp(-t * 40) * 1.5) * np.minimum(1, t / .002) * np.exp(-t * 5)
def supersaw(notes, d, cut=3200, dec=5.):
    t = T(d); x = 0
    for n in notes:
        for k, dt in enumerate((-.14, -.06, 0, .06, .14)): x = x + saw(NT(n) * 2 ** (dt / 12), t + k * .0007)
    return lp(x / (5 * len(notes)), cut) * np.minimum(1, t / .004) * np.exp(-t * dec)
def pad(notes, d, cut=1400):
    t = T(d); x = 0
    for n in notes:
        for dt in (-.1, 0, .1): x = x + saw(NT(n) * 2 ** (dt / 12), t)
    return lp(x / (3 * len(notes)), cut) * np.minimum(1, t / .4) * np.clip((d - t) / .4, 0, 1)
def epiano(f, d=1.):
    t = T(d); return (np.sin(2 * np.pi * f * t + .9 * np.exp(-t * 7) * np.sin(2 * np.pi * 2 * f * t)) + .2 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 5) + .12 * np.sin(2 * np.pi * 7 * f * t) * np.exp(-t * 35)) * np.exp(-t * 2.6) * np.minimum(1, t / .003) * (1 + .06 * np.sin(2 * np.pi * 5 * t))
def bell(f, d=1.2): t = T(d); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 7) + .2 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t * 14)) * np.exp(-t * 3.5) * np.minimum(1, t / .001)
def whistle(f, d):
    t = T(d); vib = 1 + .012 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / .25); ph = 2 * np.pi * np.cumsum(f * vib) / SR
    x = np.sin(ph) + .08 * np.sin(2 * ph) + lp(nz(d), 3000) * .03; return x * np.minimum(1, t / .025) * np.clip((d - t) / .05, 0, 1)
def synlead(f, d):
    t = T(d); vib = 1 + .01 * np.sin(2 * np.pi * 5 * t) * np.minimum(1, t / .3); ph = np.cumsum(f * vib) / SR; x = (2 * (ph % 1) - 1) + .5 * (2 * ((ph * 1.005) % 1) - 1)
    return lp(x, 2600) * .7 * np.minimum(1, t / .01) * np.clip((d - t) / .06, 0, 1)
def chip(f, d, w=.25):
    t = T(d); vib = 1 + .015 * np.sin(2 * np.pi * 6 * t) * (t > .18); ph = np.cumsum(f * vib) / SR; return np.where(ph % 1 < w, 1., -1.) * .45 * np.clip((d - t) / .02, 0, 1) * (1 - .3 * np.minimum(1, t / .4))
def marimba(f, d=.6): t = T(d); return (np.sin(2 * np.pi * f * t) + .25 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 30)) * np.exp(-t * 7) * np.minimum(1, t / .001)
def steel(f, d=.8): t = T(d); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 4) + .3 * np.sin(2 * np.pi * 3.02 * f * t) * np.exp(-t * 7)) * np.exp(-t * 3) * np.minimum(1, t / .002)
# ---------- montagem ----------
class Song:
    def __init__(s, bpm, bars, tail=2.5):
        s.st = 60 / bpm / 4; s.bar = s.st * 16; s.N = int((bars * s.bar + tail) * SR); s.bus = {k: np.zeros(s.N) for k in ("dr", "ba", "ch", "ld", "pd")}; s.kicks = []; s.bars = bars
    def add(s, bus, t, x, v=1.):
        i = int(t * SR)
        if i >= s.N: return
        x = x[:s.N - i]; s.bus[bus][i:i + len(x)] += x * v
    def drums(s, b0, b1, k, sn=None, hh=None, sh=None, v=1., snd=None):
        snd = snd or {}
        for b in range(b0, b1):
            for j in range(16):
                t = (b * 16 + j) * s.st
                if k[j] == "x": s.add("dr", t, snd.get("k", kick)(), .9 * v); s.kicks.append(t)
                if sn and sn[j] == "x": s.add("dr", t, snd.get("s", clap)(), .55 * v)
                if hh and hh[j] in "xo": s.add("dr", t, hat(hh[j] == "o"), (.22 if hh[j] == "x" else .3) * v * (1.15 if j % 4 == 2 else .85))
                if sh and sh[j] == "x": s.add("dr", t, shaker(), .25 * v * (1.2 if j % 2 else .8))
    def melody(s, b0, mel, inst, v=.5, oct_=0, bus="ld"):
        for st8, m, d8 in MEL(mel): t = b0 * s.bar + st8 * s.st * 2; s.add(bus, t, inst(NT(m + 12 * oct_), d8 * s.st * 2 + .05), v)
    def render(s, duck=.55, mixv=None):
        mixv = mixv or dict(dr=1., ba=.9, ch=.75, ld=.85, pd=.45)
        sc = np.ones(s.N); t = T(s.N / SR)
        for k in s.kicks:
            i = int(k * SR); n = min(s.N - i, int(.3 * SR)); sc[i:i + n] = np.minimum(sc[i:i + n], 1 - duck * np.exp(-np.arange(n) / SR / .09))
        L = R = 0
        for b, x in s.bus.items():
            if b in ("ba", "ch", "pd"): x = x * sc
            x = x * mixv[b]; d = int({"ch": .011, "pd": .017, "ld": .0, "dr": .0, "ba": 0}[b] * SR)
            L = L + x; R = R + (np.concatenate([np.zeros(d), x[:-d]]) if d else x)
        ir = RNG.standard_normal(int(1.6 * SR)) * np.exp(-np.arange(int(1.6 * SR)) / SR / .35); ir = hp(lp(ir, 3800, 4), 250); ir /= np.sqrt((ir ** 2).sum())
        wet = ss.fftconvolve(s.bus["ld"] * mixv["ld"] + s.bus["ch"] * mixv["ch"] * .6, ir)[:s.N] * .18
        m = np.stack([L + wet, R + wet], 1); m = np.tanh(m / np.abs(m).max() * 1.6) ; fade = np.clip((s.N / SR - t) / 1.2, 0, 1)[:, None]; return m * fade / np.abs(m).max() * .95
def chords_loop(s, b0, prog, fn):
    for i, c in enumerate(prog): fn(b0 + i, CH(c))
# ===== 1) UKULELE LOVE — 116 bpm, Dó: ukulele + assobio + palmas (fofa e alegre)
def t1():
    s = Song(116, 17); A = ["C", "G", "Am", "F"] * 2; B = ["C", "G", "Am", "F", "C", "G", "F", "C"]
    def strum(b, ch):
        notes = sorted({60 + (n % 12) for n in ch}) + [ch[0] % 12 + 72]
        for j, dn in ((0, 1), (4, 1), (6, 0), (10, 0), (12, 1), (14, 0)):
            for k, n in enumerate(notes if dn else notes[::-1]): s.add("ch", (b * 16 + j) * s.st + k * .012, uke(NT(n)), .8 if j % 4 == 0 else .6)
        for j, n in ((0, ch[0] - 12), (8, ch[0] - 12), (14, ch[0] - 5)): s.add("ba", (b * 16 + j) * s.st, sub_bass(NT(n), s.st * 6), .55)
    chords_loop(s, 0, A + B + ["C"], strum)
    s.drums(0, 8, "x.......x.x.....", "....x.......x...", None, "x.x.x.x.x.x.x.x.", .85, dict(s=snap)); s.drums(8, 16, "x.......x.x.....", "....x.......x...", "..x...x...x...x.", "x.x.x.x.x.x.x.x.")
    s.add("dr", 0, crash(), .5); s.add("dr", 8 * s.bar, crash(), .5); s.drums(16, 17, "x...............")
    s.melody(0, "E5 . E5 G5 . E5 D5 C5 | D5 - - . . . . . | E5 . E5 G5 . A5 G5 E5 | C5 - - . . . . . | E5 . E5 G5 . E5 D5 C5 | D5 - D5 E5 - D5 C5 A4 | C5 - - . G4 A4 C5 D5 | C5 - - - . . . .", whistle, .5)
    BM = "G5 - A5 G5 - E5 - C5 | D5 - E5 D5 - C5 - . | A4 - C5 E5 - G5 - E5 | F5 - E5 D5 - - . . | G5 - A5 G5 - E5 - C5 | D5 - E5 D5 - C5 - A4 | C5 . C5 D5 . E5 . D5 | C5 - - - . . . ."
    s.melody(8, BM, whistle, .5); s.melody(8, BM, bell, .16, 1)
    for i, c in enumerate(B): s.add("pd", (8 + i) * s.bar, pad(CH(c)[1:] + [CH(c)[0] + 12], s.bar + .3), .5)
    return s.render(.35)
# ===== 2) KAWAII POP — 128 bpm, Fá: pop dançante com sino e serras (energia de short)
def t2():
    s = Song(128, 17); A = ["F", "C", "Dm", "Bb", "F", "C", "Bb", "F"]; B = ["F", "C", "Dm", "Bb", "Bb", "F", "C", "F"]
    def ch_(b, ch):
        v = [n + 12 for n in ch]
        for j in (2, 6, 10, 14): s.add("ch", (b * 16 + j) * s.st, supersaw(v, s.st * 2.2), 1.6)
        for j in range(0, 16, 2): s.add("ba", (b * 16 + j) * s.st, saw_bass(NT(ch[0] - 12 + (12 if j % 4 == 2 else 0)), s.st * 1.8), .5)
    chords_loop(s, 0, A + B + ["F"], ch_)
    s.drums(0, 8, "x...x...x...x...", "....x.......x...", "..o...o...o...o."); s.drums(8, 16, "x...x...x...x...", "....x.......x...", "x.o.x.o.x.o.x.o.", "xxxxxxxxxxxxxxxx", 1.05)
    s.add("dr", 0, crash(), .6); s.add("dr", 8 * s.bar, crash(), .6); s.drums(16, 17, "x...............")
    AM = "F5 . A5 . C6 . A5 G5 | F5 - - . C5 . F5 G5 | A5 . G5 . F5 . D5 . | D5 - - . . . C5 D5 | F5 . A5 . C6 . A5 G5 | F5 - - . C5 . F5 G5 | A5 . Bb5 . A5 . G5 . | F5 - - - . . . ."
    BM = "C6 - A5 C6 - A5 G5 F5 | G5 - - . C5 . E5 G5 | A5 - F5 A5 - F5 D5 C5 | D5 - - . F5 . G5 A5 | Bb5 - A5 G5 - F5 - G5 | A5 - - . C6 . A5 . | G5 . F5 . E5 . C5 . | F5 - - - . . . ."
    s.melody(0, AM, bell, .55); s.melody(0, AM, lambda f, d: chip(f, d, .5), .1)
    s.melody(8, BM, bell, .55); s.melody(8, BM, synlead, .22)
    for i, c in enumerate(B): s.add("pd", (8 + i) * s.bar, pad([n + 12 for n in CH(c)], s.bar + .3, 2000), .45)
    return s.render(.6)
# ===== 3) FUNKY LOVE — 112 bpm: groove disco/funk com piano elétrico, baixo slap e cordas (romântica com swing)
def t3():
    s = Song(112, 17); P = ["Fmaj7", "Em7", "Dm7", "Cmaj7"] * 4
    def ch_(b, ch):
        v = [n + 12 for n in ch]
        for j in (2, 5, 7, 11, 13): [s.add("ch", (b * 16 + j) * s.st + k * .006, epiano(NT(n), s.st * 2.5), .2) for k, n in enumerate(v)]
        for j, o in ((0, 0), (3, 12), (6, 0), (8, 0), (10, 12), (11, 0), (14, 12)): s.add("ba", (b * 16 + j) * s.st, slap(NT(ch[0] - 12 + o), s.st * 1.6), .55)
    chords_loop(s, 0, P + ["Fmaj7"], ch_)
    s.drums(0, 8, "x..x..x...x..x..", "....x.......x...", "x.x.x.x.x.x.x.x."); s.drums(8, 16, "x..x..x...x..x..", "....x.......x...", "xxoxxxoxxxoxxxox", None, 1.05)
    s.add("dr", 0, crash(), .55); s.add("dr", 8 * s.bar, crash(), .55); s.drums(16, 17, "x...............")
    s.melody(0, ". . A5 G5 . E5 . C5 | . . . . . . . . | . . G5 F5 . D5 . C5 | . . . . . . . . | . . A5 G5 . E5 . C5 | . . C6 . A5 . G5 . | F5 . E5 . D5 . C5 . | C5 - - - . . . .", synlead, .45)
    BM = "E5 - G5 - A5 - C6 - | B5 - A5 - G5 - E5 - | D5 - F5 - A5 - C6 - | B5 - - - G5 - - - | E5 - G5 - A5 - C6 - | D6 - C6 - B5 - A5 - | G5 - A5 - F5 - E5 - | C5 - - - . . . ."
    s.melody(8, BM, whistle, .5); s.melody(8, BM, synlead, .2, -1)
    for i, c in enumerate(P[8:]):
        for j in (0, 6): s.add("pd", ((8 + i) * 16 + j) * s.st, pad([n + 12 for n in CH(c)], s.st * 3, 3000), .7)
    return s.render(.4)
# ===== 4) CHIPTUNE CRUSH — 140 bpm, Sol: 8-bit (combina com pixel art), arpejos rápidos e melodia grudenta
def t4():
    s = Song(140, 17); A = ["G", "Em", "C", "D", "G", "Em", "D", "G"]; B = ["G", "Em", "C", "D", "G", "Em", "D", "G"]
    def ch_(b, ch):
        v = [n + 12 for n in ch] + [ch[0] + 24]
        for j in range(32): s.add("ch", (b * 16) * s.st + j * s.st / 2, chip(NT(v[j % len(v)]), s.st / 2, .5) * .5, .6)
        for j in range(0, 16, 2): s.add("ba", (b * 16 + j) * s.st, tri(NT(ch[0] - 12 + (12 if j % 4 == 2 else 0)), T(s.st * 1.8)) * np.exp(-T(s.st * 1.8) * 2), .6)
    chords_loop(s, 0, A + B + ["G"], ch_)
    ck = lambda: (lambda t: np.sin(2 * np.pi * np.cumsum(60 + 300 * np.exp(-t * 40)) / SR) * np.exp(-t * 12))(T(.25))
    cs = lambda: lp(np.sign(nz(.15)), 6000) * np.exp(-T(.15) * 22) * .7
    s.drums(0, 8, "x.......x.x.....", "....x.......x...", "x.x.x.x.x.x.x.x.", None, .9, dict(k=ck, s=cs)); s.drums(8, 16, "x...x...x...x...", "....x.......x..x", "xxxxxxxxxxxxxxxx", None, 1., dict(k=ck, s=cs))
    s.drums(16, 17, "x...............", None, None, None, 1., dict(k=ck))
    s.melody(0, "B5 . D6 . B5 . G5 . | A5 - - . . . G5 A5 | B5 . D6 . E6 . D6 B5 | A5 - - - . . . . | B5 . D6 . B5 . G5 . | A5 - - . G5 . E5 . | G5 . A5 . B5 . A5 . | G5 - - - . . . .", chip, .5, -1)
    BM = "D6 - E6 D6 - B5 - G5 | E6 - D6 B5 - G5 - E5 | E6 - G6 E6 - D6 - C6 | D6 - - - B5 - A5 - | D6 - E6 D6 - B5 - G5 | E6 - D6 B5 - G5 - E5 | C6 . B5 . A5 . F#5 . | G5 - - - . . . ."
    s.melody(8, BM, chip, .5, -1); s.melody(8, BM, lambda f, d: chip(f, d, .125), .18)
    return s.render(.3, dict(dr=1., ba=.8, ch=.45, ld=.85, pd=.4))
# ===== 5) TROPICAL LOVE — 104 bpm: tropical house com marimba, steel drum e shaker (romântica e solar)
def t5():
    s = Song(104, 17); P = ["F", "G", "Em", "Am"] * 4
    def ch_(b, ch):
        v = [n + 12 for n in ch]
        for j in (2, 6, 10, 13): [s.add("ch", (b * 16 + j) * s.st + k * .008, marimba(NT(n)), .3) for k, n in enumerate(v)]
        for j, o in ((0, 0), (6, 0), (8, 0), (11, 7), (14, 12)): s.add("ba", (b * 16 + j) * s.st, sub_bass(NT(ch[0] - 12 + o), s.st * 2.5), .6)
    chords_loop(s, 0, P + ["Am"], ch_)
    s.drums(0, 8, "x...x...x...x...", "....x.......x...", None, "xxxxxxxxxxxxxxxx", .85, dict(s=snap)); s.drums(8, 16, "x...x...x...x...", "....x.......x...", "..x...x...x...x.", "xxxxxxxxxxxxxxxx", 1., dict(s=clap))
    s.add("dr", 0, crash(), .45); s.add("dr", 8 * s.bar, crash(), .5); s.drums(16, 17, "x...............")
    s.melody(0, "A5 . G5 . E5 . G5 A5 | . . G5 . E5 . D5 . | E5 . D5 . B4 . D5 E5 | . . D5 . C5 . A4 . | A5 . G5 . E5 . G5 A5 | . . C6 . B5 . G5 . | E5 . G5 . A5 . B5 . | A5 - - - . . . .", steel, .5)
    BM = "C6 - B5 A5 - G5 - E5 | D5 - E5 G5 - - . . | B5 - A5 G5 - E5 - D5 | E5 - - - . . . . | C6 - B5 A5 - G5 - E5 | D5 - E5 G5 - A5 - B5 | C6 - B5 - G5 - E5 - | A5 - - - . . . ."
    s.melody(8, BM, steel, .5); s.melody(8, BM, whistle, .22)
    for i, c in enumerate(P[8:]): s.add("pd", (8 + i) * s.bar, pad([n + 12 for n in CH(c)], s.bar + .3), .5)
    return s.render(.55)
SONGS = [("1_ukulele_love", t1), ("2_kawaii_pop", t2), ("3_funky_love", t3), ("4_chiptune_crush", t4), ("5_tropical_love", t5)]
if __name__ == "__main__":
    from scipy.io import wavfile
    od = sys.argv[1] if len(sys.argv) > 1 else "."; os.makedirs(od, exist_ok=True)
    for name, fn in SONGS: x = fn(); wavfile.write(os.path.join(od, f"trilha{name}.wav"), SR, (x * 32767).astype(np.int16)); print("ok", name, round(len(x) / SR, 1), "s")
