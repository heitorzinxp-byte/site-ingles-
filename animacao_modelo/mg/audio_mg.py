"""Áudio da Mangle: assobio do cupcake (sempre igual), PUF de brinquedo, fita rebobinando."""
import sys; import alib; from alib import *
D = float(sys.argv[1]) if len(sys.argv) > 1 else 3.0; alib.N = N2 = int(SR * D); mus, sfx = np.zeros(N2), np.zeros(N2)
def A(t, s, v=1.): add(sfx, t, s, v)
def whistle_c(d=1.5):  # assobio do cupcake: sobe de 900 a 2400 Hz com vibrato crescente (idêntico em todas as tentativas)
    t = T(d); f = 900 + 1500 * (t / d) ** 1.6; vib = 1 + .02 * (t / d) * np.sin(2 * np.pi * 9 * t)
    return (np.sin(2 * np.pi * np.cumsum(f * vib) / SR) * .5 + F(nz(d), "bandpass", [1800, 4000]) * .06) * np.minimum(1, t / .05) * (.5 + .5 * t / d)
def puf(): return S(pop(500) * 1.5, F(nz(.7), "lowpass", 1800) * env(.7, .002, .18) * .9, boing(.5, 160) * .5, hit(.4, 70) * .7, np.concatenate([np.zeros(int(.05 * SR)), F(nz(.5), "highpass", 3000) * env(.5, .001, .12) * .5]))
def splat(): return F(nz(.25), "bandpass", [200, 1200]) * env(.25, .002, .05)
def music(a, b, bpm, notes, mel, v=.35):
    st = 60 / bpm / 2; i = 0; x = a
    while x < b - .01:
        add(mus, x, tri(NT(notes[i % len(notes)]), st * .9, .12), v); add(mus, x, sq(NT(mel[i % len(mel)]), st * .8, .06), v * .3) if mel[i % len(mel)] else None
        if i % 2 == 0: add(mus, x, hit(.15, 70), v * .5)
        else: add(mus, x, F(nz(.03), "highpass", 7000) * env(.03, .0005, .01), v * .4)
        x += st; i += 1
BOOMS = [1.2, 7.0, 12.4, 17.6, 21.6]
for b in BOOMS:
    w = whistle_c(1.2)
    if b == 21.6: w = F(w, "lowpass", 700) * 1.6  # abafado na caixa
    A(b - 1.2, w, .7); A(b, puf(), 1.3); [A(b + .05 + i * .05, splat(), .4) for i in range(6)]
A(1.2, flash(), .6); A(2.0, tape(.6), 1.); A(2.0, static(.6), .2); A(2.6, pop(1500), .3); A(2.7, chime(NT(84), .5), .3)
M = [72, 0, 76, 79, 77, 0, 74, 72]
music(3, 6, 120, [48, 48, 55, 53], M); music(8, 11.2, 135, [50, 50, 57, 55], M); music(13, 16.4, 150, [52, 52, 59, 57], M); music(18, 20.4, 170, [53, 53, 60, 58], M)
for x in (4.0, 4.4, 4.8): A(x, clank(), .8)
A(5.0, whoosh(.3), .6); A(5.3, metal(.4, 900), .6); A(5.3, spin(.7), .5); A(6.0, S(*[np.concatenate([np.zeros(int(SR * .08 * i)), chime(NT(m), .6)]) for i, m in enumerate((72, 76, 79))]), .4); A(7.6, woodblock(700), .5)
A(8.8, servo(.9, 300, 500), .3); [A(9.8 + i * .25, guitar(NT(52 + (i % 3) * 5)), .6) for i in range(4)]; A(10.8, engine(1.6, 80, 400), .6); A(12.8, thud(), .9)
A(14.0, creak(.4), .6); [A(14.6 + i * .15, tweet(2400 + 200 * i), .3) for i in range(3)]; A(15.2, servo(1.0, 600, 300), .3); [A(15.7 + i * .2, metal(.25, 700 + 200 * i), .5) for i in range(2)]
A(16.4, whoosh(.4), .7); [A(16.9 + i * .27, boing(.25, 300 + 60 * i), .6) for i in range(3)]
for x in (18.6, 19.0, 19.4): A(x, woodblock(1500, .1), .9)
A(19.4, chime(NT(88), .8), .4); A(19.9, doorslam(), .5); A(20.3, metal(.3, 500), .5)
for x in np.arange(20.4, 21.6, .1): A(x, woodblock(400, .06), .25)
A(22.0, thud(), .7)
calm = [76, 79, 81, 79, 76, 74, 72, 74]  # melodia calma do BB (após 0,5 s de silêncio)
for i, m in enumerate(calm * 2): add(mus, 24.0 + i * .4, chime(NT(m), .9), .3)
for i in range(16): add(mus, 24.0 + i * .4, tri(NT((48, 55, 53, 55)[i // 4 % 4]), .38, .2), .25)
for x in np.arange(24.0, 25.2, .2): A(x, squeak(), .15)
A(25.2, pop(900), .3); A(25.7, chime(NT(91), .6), .4); A(26.4, creak(.6), .5); A(26.9, pop(600), .9); A(27.6, S(woodblock(1800, .1), metal(.2, 1200)), 1.)
for x in np.arange(28.0, 29.6, .2): A(x, clank(), .4)
A(29.0, charge(.6), .4); A(29.6, S(*[np.concatenate([np.zeros(int(SR * .07 * i)), chime(NT(m), .7)]) for i, m in enumerate((60, 64, 67, 72, 76, 79))]), .5); A(29.6, flash(), .3)
music(31, 33.6, 140, [48, 53, 55, 53], [72, 76, 79, 76, 77, 81, 79, 0], .3)
A(32.6, S(squeak(), boing(.4, 250)), .6); A(33.0, boing(.6, 180), .9); A(33.6, S(woodblock(1500, .1), metal(.3, 600)), .8); A(33.65, slide(.6, 600, 150), .4)
A(34.2, whistle_c(1.2)[:int(1.2 * SR)], .7); A(35.4, whistle_c(1.2)[:int(.6 * SR)], .0)
d12 = int(.012 * SR); L = sfx + mus; R = np.concatenate([np.zeros(d12), L[:-d12]]) * .9 + sfx * .1
mix = np.stack([L, R], 1); mix /= np.abs(mix).max() / .89; wavfile.write("mix_mg.wav", SR, (mix * 32767).astype(np.int16)); print("ok")
