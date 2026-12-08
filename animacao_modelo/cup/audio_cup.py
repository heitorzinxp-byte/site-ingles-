"""Áudio original procedural da Operação Cupido (comédia romântica), sincronizado com cup.py. Golpe sonoro no 1º milésimo."""
import os, sys, math
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..", "rox"), H]
import alib as AL
from alib import T, F, nz, env, S, hit, metal, chime, pop, whoosh, slide, riser, tri, sq, pad, heart, static, tape, brass, NT, thud, clank, servo, creak
import cup as V
from scipy.signal import fftconvolve
from scipy.io import wavfile
SR = AL.SR; DUR = V.DUR; AL.DUR = DUR; AL.N = N = int(SR * DUR); AL.mus = mus = np.zeros(N); AL.sfx = sfx = np.zeros(N)
def A(t, s, v=1.): AL.add(sfx, t, s, v)
def M(t, s, v=1.): AL.add(mus, t, s, v)
O = V.T0; rv = np.random.default_rng(5)
def pluck(f, d=.8):  # violão/guitarra (Karplus-Strong)
    n = int(SR * d); p = max(2, int(SR / f)); buf = rv.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n): out[i] = buf[i % p]; buf[i % p] = .5 * (buf[i % p] + buf[(i + 1) % p]) * .996
    return out * .6
def strum(t, notes, v=.25, d=.9):
    for i, n in enumerate(notes): M(t + i * .012, pluck(NT(n), d), v)
def smooch(): t = T(.35); return S(F(nz(.35), "bandpass", [400, 2500]) * env(.35, .002, .06), np.sin(2 * np.pi * np.cumsum(900 - 700 * t / .35) / SR) * env(.35, .001, .05) * .6, pop(1400))
def wah(t0, v=.4):  # trombone triste
    for i, n in enumerate((55, 54, 53)): M(t0 + i * .4, F(brass(NT(n), .45), "lowpass", 1200), v)
    t = T(1.0); M(t0 + 1.2, F(brass(NT(52), 1.0), "lowpass", 1200) * (1 + .3 * np.sin(2 * np.pi * 6 * t)), v)
def boing(): return slide(.5, 180, 700) * (1 + np.sin(2 * np.pi * 18 * T(.5))) * .5
def drums(a, b, bpm, v=.35, pat="x...x...x...x...", sn="....x.......x..."):
    st = 60 / bpm / 4
    for i, x in enumerate(np.arange(a, b, st)):
        if pat[i % 16] == "x": M(x, hit(.25, 60), v)
        if sn[i % 16] == "x": M(x, F(nz(.15), "bandpass", [1000, 5000]) * env(.15, .001, .05), v * .7)
        if i % 2: M(x, F(nz(.03), "highpass", 7000) * env(.03, .0005, .01), v * .3)
def chords(a, b, bpm, prog, v=.22):
    bar = 60 / bpm * 4
    for i, x in enumerate(np.arange(a, b, bar / 2)): strum(x, prog[(i // 2) % len(prog)], v)
def bassl(a, b, bpm, notes, v=.3):
    st = 60 / bpm
    for i, x in enumerate(np.arange(a, b, st)): M(x, F(tri(NT(notes[i % len(notes)]), st * .9, .2), "lowpass", 800), v)
def mel(a, notes, st, v=.2):
    for i, n in enumerate(notes):
        if n: M(a + i * st, chime(NT(n), .5), v)
CMAJ = [[60, 64, 67, 72], [57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67]]
# GANCHO: beijo no 1º milésimo
A(0, S(smooch() * 1.4, pop(1800)), 1.2); M(0, S(chime(NT(76), 1.0), chime(NT(79), 1.0), chime(NT(84), 1.0), hit(.6, 50)), .7); [A(.1 + i * .08, chime(NT(88 + i * 2), .3), .25) for i in range(5)]
M(1.0, S(F(brass(NT(37), .5), "lowpass", 900), F(brass(NT(38), .5), "lowpass", 900), static(.2) * .4), .7)  # ciúme
A(V.HOOK, S(tape(.5)[::-1], static(.5) * .4), .8)  # fita rebobinando
# CENA 2 — rejeição
s = lambda x: O + V.vt(x)  # tempo da história -> vídeo
chords(s(0), s(2.9), 96, CMAJ, .16); mel(s(1.1), [72, 74, 76, 79, 76, 74, 72, 76, 79, 84], .12, .22)
for x in (1.1, 1.4, 1.7, 2.0): strum(s(x), [64, 67, 72, 76], .28, .6)
A(s(.75), S(chime(NT(96), .3), chime(NT(100), .3)), .2)  # brilho do sorriso
A(s(2.9), S(chime(NT(88), .6), chime(NT(93), .6), chime(NT(96), .6)), .4)  # o cupcake brilha
A(s(3.7), pop(900), .5); wah(s(3.9), .45); A(s(4.2), F(nz(.8), "bandpass", [2000, 6000]) * .2, .5)
# CENA 3 — reunião secreta (pizzicato de espião)
bassl(s(5), s(10), 120, [45, 48, 50, 51, 52, 51, 50, 48], .3); [M(s(5) + i * .5, chime(NT(69 + (i % 4) * 3), .2), .12) for i in range(10)]
for x in (5.2, 5.8, 6.3, 6.8, 9.0): A(s(x), F(nz(.35), "bandpass", [2500, 5000]) * env(.35, .01, .1) * (1 + np.sin(2 * np.pi * 30 * T(.35))), .25)  # caneta
A(s(7.55), S(chime(NT(96), .8), chime(NT(91), .8)), .45)  # ideia!
A(s(8.2), S(F(nz(.7), "bandpass", [500, 3000]) * env(.7, .02, .3), chime(NT(84), .6), chime(NT(88), .6)), .5); [A(s(8.2) + i * .07, chime(NT(72 + i * 4), .3), .2) for i in range(5)]
M(s(9.6), S(F(brass(NT(36), .9), "lowpass", 600), F(brass(NT(37), .9), "lowpass", 600)), .5)  # resmungo do Withered Bonnie
# CENA 4 — montagem
drums(s(10), s(20), 140, .32); chords(s(10), s(20), 140, CMAJ, .14); bassl(s(10), s(20), 140 * 2, [48, 48, 55, 55, 45, 45, 52, 52, 41, 41, 48, 48, 43, 43, 50, 50], .22)
for x in (10.3, 10.8, 11.3, 11.7): A(s(x), S(hit(.3, 120), metal(.3, 700)), .55)
for x in np.arange(12.0, 13.2, 1 / 7): A(s(x), S(pop(2500), hit(.05, 300)) * .4, .3)  # interruptor das luzes
for x in np.arange(14.0, 16.0, .63): A(s(x), whoosh(.5), .35)  # cortina
for x in (16.0, 16.25, 16.5): A(s(x), F(slide(.22, 300, 900), "lowpass", 2000), .3)  # enchendo balões
A(s(16.6), slide(.8, 500, 1800), .4); A(s(17.4), slide(.5, 1600, 400), .4); A(s(17.9), thud(), .5)
for x in (18.0, 18.2, 18.4): strum(s(x), [52, 59, 64, 67], .3, .5)
A(s(19.0), boing(), .6); A(s(19.5), whoosh(.3), .3)
# CENA 5 — surpresa
pad(s(20), s(25.2), [57, 60, 64], .16); [A(s(20) + i * .45, F(nz(.05), "lowpass", 1200) * env(.05, .001, .02), .3) for i in range(5)]  # passinhos
for x in (23.0, 23.6, 24.2): A(s(x), S(clank() * .5, hit(.2, 90)), .5)  # 3..2..1
A(s(24.85), S(clank(), creak(.3) * .5), .55); A(s(25.2), S(pop(1200), pop(1600), hit(.6, 50), F(nz(.6), "highpass", 3000) * env(.6, .001, .2)), 1.)
for i, m in enumerate((60, 64, 67, 72)): M(s(25.25) + i * .1, brass(NT(m), .9), .35)
A(s(25.4), S(chime(NT(84), 1), chime(NT(88), 1)), .3)
# CENA 6 — conquista (canção romântica animada)
drums(s(28), s(36), 120, .3, "x.....x.x.......", "....x.......x..."); chords(s(28), s(36), 120, CMAJ, .2); bassl(s(28), s(36), 240, [48, 55, 45, 52, 41, 48, 43, 50], .2)
mel(s(28.5), [76, 79, 81, 79, 76, 0, 74, 76, 72, 0, 76, 79, 84, 83, 81, 79, 77, 76, 74, 0, 72, 74, 76, 79, 76, 74, 72, 0, 79, 81, 84, 86], .25, .2)
A(s(28.3), S(whoosh(1.0), creak(1.0) * .3), .4)  # cortina abre
A(s(34.0), F(slide(.8, 700, 300), "lowpass", 1500), .3); A(s(34.85), boing(), .5)
# CENAS 7-8 — beijo
M(s(36.0), S(chime(NT(72), 1.2), chime(NT(76), 1.2)), .2); [A(s(36.2) + i * .5, S(hit(.2, 50), hit(.2, 45)), .4) for i in range(2)]  # coração batendo
A(s(37.2), smooch() * 1.3, 1.); [A(s(37.25) + i * .09, chime(NT(84 + i * 3), .5), .25) for i in range(6)]; M(s(37.2), S(*(slide(1.5, NT(n), NT(n) * 1.01) for n in (60, 64, 67))) * .5, .4)
M(s(37.9), S(F(brass(NT(37), .6), "lowpass", 900), F(brass(NT(38), .6), "lowpass", 900)), .55)
# CTA
E = V.END
for i, n in enumerate([72, 76, 79, 84, 79, 76, 72, 74, 77, 81, 86, 81]): A(E + .1 + i * .36, chime(NT(n), .6), .2)
A(E + 1.2, S(pop(1500), hit(.2, 120)), .9); A(E + 2.4, S(pop(1700), hit(.2, 120)), .9); [A(x, chime(NT(96), .1), .2) for x in np.arange(E + 2.5, E + 3.3, .09)]
# MIX
def verb(x, sec, seed):
    r = np.random.default_rng(seed); n = int(sec * SR); ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR / (sec / 5)); ir /= np.sqrt((ir ** 2).sum()); return fftconvolve(x, ir)[:N]
sfx = np.tanh(sfx * 1.2) / 1.2; d12 = int(.012 * SR); mR = np.concatenate([np.zeros(d12), mus[:-d12]])
L = mus + sfx + verb(mus, 1.4, 1) * .22 + verb(sfx, 1.2, 2) * .15; R = mR + sfx + verb(mus, 1.4, 3) * .22 + verb(sfx, 1.2, 4) * .15
fade = np.ones(N); fade[-int(.8 * SR):] = np.linspace(1, 0, int(.8 * SR)); mix = np.stack([L * fade, R * fade], 1); mix /= np.abs(mix).max() / .89
out = sys.argv[1] if len(sys.argv) > 1 else "mix_cup.wav"; wavfile.write(out, SR, (mix * 32767).astype(np.int16)); print("ok", out)
