"""Áudio da Mangle: assobio do cupcake (sempre igual), PUF de brinquedo, fita rebobinando."""
import sys; import alib; from alib import *
D = float(sys.argv[1]) if len(sys.argv) > 1 else 3.0; alib.N = N2 = int(SR * D); mus, sfx = np.zeros(N2), np.zeros(N2)
def A(t, s, v=1.): add(sfx, t, s, v)
def whistle_c(d=1.5):  # assobio do cupcake: sobe de 900 a 2400 Hz com vibrato crescente (idêntico em todas as tentativas)
    t = T(d); f = 900 + 1500 * (t / d) ** 1.6; vib = 1 + .02 * (t / d) * np.sin(2 * np.pi * 9 * t)
    return (np.sin(2 * np.pi * np.cumsum(f * vib) / SR) * .5 + F(nz(d), "bandpass", [1800, 4000]) * .06) * np.minimum(1, t / .05) * (.5 + .5 * t / d)
def puf(): return S(pop(500) * 1.5, F(nz(.7), "lowpass", 1800) * env(.7, .002, .18) * .9, boing(.5, 160) * .5, hit(.4, 70) * .7, np.concatenate([np.zeros(int(.05 * SR)), F(nz(.5), "highpass", 3000) * env(.5, .001, .12) * .5]))
def splat(): return F(nz(.25), "bandpass", [200, 1200]) * env(.25, .002, .05)
A(0, whistle_c(1.5), .7); A(1.5, puf(), 1.2)
for i in range(6): A(1.55 + i * .06, splat(), .4)
A(2.0, tape(.65), 1.); A(2.0, static(.65), .2); A(2.0, F(whistle_c(1.5)[::-1][::3][:int(.6 * SR)], "lowpass", 3000), .3)
A(2.65, pop(1500), .3); A(2.7, chime(NT(84), .5), .3); A(2.8, woodblock(900), .25)
d12 = int(.012 * SR); L = sfx + mus; R = np.concatenate([np.zeros(d12), L[:-d12]]) * .9 + sfx * .1
mix = np.stack([L, R], 1); mix /= np.abs(mix).max() / .89; wavfile.write("mix_mg.wav", SR, (mix * 32767).astype(np.int16)); print("ok")
