"""Funtime Freddy perdeu Bon-Bon — Etapa 4: trilha original + efeitos cômicos (sem fala)."""
from alib import *
import alib, math
def A(t, s, v=1.): add(sfx, t, s, v)
def M(t, s, v=1.): add(mus, t, s, v)
def whip(): return S(whoosh(.18) * 1.2, slide(.15, 600, 1800) * .4)
def hatpop(): return S(pop(900) * 1.2, slide(.5, 500, 1500) * .3, np.concatenate([np.zeros(int(.5 * SR)), woodblock(1100) * .8]))
def sting(up=True): return S(*[np.concatenate([np.zeros(int(SR * .04 * i)), brass(NT(m), .5)]) for i, m in enumerate((67, 71, 74, 79) if up else (79, 74, 71, 67))])
def sneeze(): return S(F(nz(.35), "bandpass", [1500, 6000]) * env(.35, .002, .1) * 1.4, slide(.25, 900, 300) * .4)
def sigh(): t = T(1.); return F(nz(1.), "bandpass", [300, 1400]) * np.sin(np.pi * t) ** 2 * .45 + slide(1., 300, 180) * .15
def honk(f=520): return F(sq(f, .18, .1) + sq(f * 1.26, .18, .1), "lowpass", 2500) * .5
def sad(t0): [M(t0 + i * .45, F(slide(.45 if i < 3 else 1.3, NT(m) * 1.0, NT(m) * (.94 if i == 3 else 1.)), "lowpass", 1400), .6) for i, m in enumerate((55, 54, 53, 52))]
def sneak(a, b, v=.4):  # pizzicato furtivo (original)
    bp = 60 / 132 / 2; ns = [45, 0, 52, 0, 48, 0, 52, 51, 45, 0, 52, 0, 53, 52, 50, 48]; i = 0; x = a
    while x < b - .05:
        n = ns[i % 16]
        if n: M(x, F(tri(NT(n), bp * .7, .05), "lowpass", 1800), v)
        if i % 4 == 2: M(x, woodblock(1300, .08), .25 * v)
        x += bp; i += 1
def sadmus(a, b, v=.4):
    ch = [(57, 60, 64), (53, 57, 60), (55, 59, 62), (52, 55, 59)]; x = a; i = 0
    while x < b - .1:
        d = min(1.6, b - x); [M(x, F(tri(NT(m), d, .9), "lowpass", 900), v * .35) for m in ch[i % 4]]; M(x, chime(NT(ch[i % 4][0] + 24), 1.4), v * .5); x += 1.6; i += 1
# ---- 0–3 gancho (spoiler acelerado) ----
bassline(0, 1.9, 190, [45, 45, 48, 50], .35, mel=[57, 0, 60, 0, 64, 63, 0, 60]); A(.68, creak(.4), .6); A(1.08, boing(.6, 220), 1.); A(1.49, S(bonk(), flash()), 1.2); A(1.49, hit(.6, 50), .8)
A(1.9, S(scratch(), tape(.4)), 1.); A(2.3, tape(.7), 1.); A(2.3, static(.7), .3); [A(2.35 + i * .11, pop(2000 - i * 150), .2) for i in range(6)]
# ---- 3–8 fim do show... mão vazia ----
alib.show(3, 4.2, .45); A(3.0, S(metal(.9, 950), F(nz(.9), "highpass", 5000) * env(.9, .001, .3)), .35); [A(3.3 + i * .12, chime(NT(84 + i * 2), .6), .25) for i in range(6)]
A(4.2, S(metal(1.2, 1100) * .5), .3); A(4.6, woodblock(800), .3); A(5.0, whip(), .9); A(5.4, whip(), 1.); A(5.4, hatpop(), .8); A(5.45, sting(), .7)
for x in np.arange(6, 8, .1): A(x, S(woodblock(1500, .06) * .5, F(nz(.05), "bandpass", [2000, 6000]) * env(.05, .001, .015)), .5)
bassline(6, 8, 170, [50, 51, 50, 51], .3, kick=False)
# ---- 8–16 procura no palco ----
sneak(8, 16, .45); [A(8.05 + i * .17, step_h(), .35) for i in range(5)]
A(9.0, servo(.35, 400, 200), .4); A(9.3, S(servo(.5, 200, 700), creak(.6) * .5), .5); A(9.9, tweet(3200), .5); A(10.1, S(tweet(3600), squeak()), .4)
A(10.95, thud(), .8); A(11.6, S(metal(.25, 1400), squeak()), .5); A(11.8, slide(.4, 800, 1600), .3); A(11.75, alib.giggle(4, 520), .25); A(12.3, woodblock(600), .4)
A(13.8, S(brush(.4), whoosh(.4)), .7); A(14.3, slide(.3, 1200, 600), .3); A(14.65, F(nz(.4), "bandpass", [3000, 7000]) * env(.4, .01, .15), .35); A(15.2, brush(.4), .6)
# ---- 16–26 corredor: espanador ----
for x in np.arange(16.17, 19.2, 1 / 3): A(x, S(woodblock(1000 + 300 * ((x * 3) % 2), .1), squeak() * .3), .5)
sneak(16, 19.2, .3); A(19.2, whoosh(.2), .5); A(19.7, S(pop(700), slide(.3, 300, 900)), .9)
for x in np.arange(20.6, 21.3, .35): A(x, tweet(4200) * .4, .25)  # grilo no silêncio
A(20.4, S(whoosh(.5), slide(.6, 1800, 400)), .9); A(20.45, alib.giggle(3, 560), .25)
A(21.0, riser(.45) * .5, .5); A(21.45, sneeze(), 1.2); A(21.5, hatpop(), .7); A(22.6, sting(), .8)
bassline(23, 25.8, 180, [45, 48, 50, 51], .45, mel=[69, 0, 72, 74, 0, 75, 74, 72]); [A(x, step_h(), .4) for x in np.arange(23, 25.6, .143)]
# ---- 26–40 depósito: caixote surpresa ----
A(26, engine(2.0, 120, 220) * .5, .6); A(27.6, honk(), .6); A(28.0, honk(640), .6); A(28.2, servo(.3, 700, 300), .4)
sneak(28.2, 33.3, .4); [A(x, step_h(), .35) for x in np.arange(28.25, 29.4, .143)]
A(29.4, whip(), .7); A(29.45, sting(), .6)
for x in np.arange(30, 31.2, .2): A(x, brush(.18), .5)
M(30, F(sq(NT(41), 1.2, .6), "lowpass", 600), .35); M(30.6, F(sq(NT(40), .6, .3), "lowpass", 600), .35)
for x in np.arange(31.3, 32.6, .33): A(x, woodblock(1200, .1), .4)
A(33.4, creak(.4), .7); A(33.45, alib.chime(NT(88), .5), .3); A(33.7, boing(.7, 200), 1.2); A(34.0, S(bonk(), flash(), hit(.5, 70)), 1.3)
A(34.3, slide(.4, 900, 200), .5); A(34.6, thud(), 1.1); A(34.6, S(F(nz(.5), "lowpass", 1500) * env(.5, .01, .2)), .5)
for i in range(10): A(34.7 + i * .19, chime(NT((84, 88, 91)[i % 3]), .4), .2)
for x in (35.1, 35.8, 36.5): A(x, alib.giggle(4, 600), .35)
A(36.6, S(*[np.concatenate([np.zeros(int(SR * .4 * i)), F(slide(.4 if i < 3 else 1.2, NT(m), NT(m) * (.9 if i == 3 else 1)), "lowpass", 900)]) for i, m in enumerate((58, 57, 56, 55))]), .7)
[A(x, step_h(), .25) for x in np.arange(38, 39.6, .4)]
# ---- 40–52 tristeza e reencontro ----
sadmus(40, 47.3, .55); [A(x, step_h(), .25) for x in np.arange(40.1, 41.6, .33)]; A(41.6, F(nz(4), "lowpass", 3000) * .08, .5)
A(42.2, sigh(), .7); A(45.0, sigh(), .7); A(43.0, boing(.3, 400), .4); A(43.9, boing(.3, 460), .4); A(44.8, pop(1400), .3)
A(45.6, woodblock(1400), .5); A(46.2, woodblock(1400), .5); A(46.35, woodblock(1400), .5); A(47.0, whip(), .7)
A(47.3, whip(), 1.); A(47.4, S(sting(), metal(.8, 1200) * .4), 1.1); A(47.4, hatpop(), .8)
for i, m in enumerate((60, 64, 67, 72)): M(48.6, F(tri(NT(m), 2.4, 1.5), "lowpass", 2000), .22)
A(48.6, S(squeak(), slide(.4, 600, 1200) * .3), .7); [A(48.7 + i * .3, chime(NT(76 + 3 * (i % 3)), .6), .25) for i in range(7)]
A(51.0, S(flash(), metal(.9, 950) * .5), .9)
# ---- 52–56 o show volta + boop ----
alib.show(52, 54.6, .5); [A(52 + i * .4, pop(1600 + 200 * (i % 3)), .2) for i in range(6)]
A(54.0, slide(.3, 400, 700), .3); A(54.7, honk(880), .9); A(54.75, slide(.2, 1500, 3000), .4)
A(54.9, S(metal(.9, 1300) * .5, chime(NT(84), 1.2)), .6); [M(54.9, F(tri(NT(m), 1.1, .6), "lowpass", 2500), .25) for m in (60, 64, 67, 72)]
# ---- like 56–60.5 ----
bassline(55.8, 60.4, 140, [48, 53, 55, 53], .3, mel=[72, 0, 76, 0, 79, 0, 76, 0]); A(56.0, boing(.3, 450), .4); A(56.9, S(pop(1200), woodblock(1200)), .9); A(57.4, boing(.3, 500), .4); A(58.0, S(pop(1500), woodblock(1500)), .9)
[A(58.1 + i * .06, chime(NT(m), .7), .3) for i, m in enumerate((79, 84, 88, 91))]
def ding(): return S(chime(NT(88), .5) * 1.4, np.concatenate([np.zeros(int(.12 * SR)), chime(NT(84), .7) * 1.4]))
for x in (1.62, 15.3, 20.9, 34.1, 55.0): A(x, ding(), .55)
A(47.45, S(*[np.concatenate([np.zeros(int(SR * .09 * i)), chime(NT(m), .8)]) for i, m in enumerate((72, 76, 79, 84, 88))]), .6)
A(26.3, alib.giggle(5, 640), .3); A(27.9, S(F(nz(.4), "bandpass", [1500, 5000]) * env(.4, .01, .15), slide(.35, 1400, 900) * .3), .6); A(28.05, boing(.4, 380), .5); A(28.6, pop(1300), .3)
d12 = int(.012 * SR); mR = np.concatenate([np.zeros(d12), mus[:-d12]])
def verb(x, sec, seed): r = np.random.default_rng(seed); n = int(sec * SR); ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR / (sec / 5)); ir /= np.sqrt((ir ** 2).sum()); return fftconvolve(x, ir)[:N]
L = mus + sfx + verb(mus + sfx, 1., 1) * .2; R = mR + sfx + verb(mus + sfx, 1., 3) * .2
mix = np.stack([L, R], 1); mix /= np.abs(mix).max() / .89; wavfile.write(os.path.join(H, "mix_ff.wav"), SR, (mix * 32767).astype(np.int16)); print("ok")
