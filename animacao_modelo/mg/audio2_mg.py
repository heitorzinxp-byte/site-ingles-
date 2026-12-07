"""Áudio da Mangle: assobio do cupcake (sempre igual), PUF de brinquedo, fita rebobinando."""
import sys; import alib; from alib import *
_add = add
def add(buf, t, s, v=1.): _add(buf, t if t < 3 else 3 + (t - 3) * 47 / 33, s, v)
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
from anim2_mg import EVENTS as E
WH = whistle_c(1.6)  # o mesmo assobio sempre
def wh(t, d, a=0.): s = WH[int(a * SR):int((a + d) * SR)].copy(); n = min(len(s), int(.08 * SR)); s[-n:] *= np.linspace(1, 0, n); A(t, s, .7)
# gancho (0–3) = trecho 20,4–21,6 da 4ª tentativa + PUF forte + rebobinar
wh(0, 1.2, .4); A(1.2, puf(), 1.5); A(1.2, flash(), .7); [A(1.25 + i * .05, splat(), .45) for i in range(8)]
A(2.0, tape(.6), 1.); A(2.0, static(.6), .2); A(2.6, pop(1500), .3); A(2.7, chime(NT(84), .5), .3)
M = [72, 0, 76, 79, 77, 0, 74, 72]
for x in E["clicks"]: A(x, S(woodblock(1500, .08), metal(.12, 1100)), .6)
for x in E["hammer"]: A(x - .1, whoosh(.1), .4); A(x, S(clank(), hit(.15, 90)), 1.)
for x in E["yank"]: A(x, creak(.12), .4); A(x + .07, whoosh(.2), .35)
for x in E["boot"]: A(x, charge(.4), .4)
for a, d in E["whistle"]: wh(a, d)
for x in E["puf"]: A(x, puf(), 1.3); [A(x + .05 + i * .05, splat(), .4) for i in range(6)]
a, b = E["crank"]; [A(x, servo(.12, 400 + 80 * i, 600), .35) for i, x in enumerate(np.arange(a, b, .133))]
a, b = E["prop"]; A(a, engine(b - a, 120, 600), .6)
for x in E["thud"]: A(x, thud(), .9)
a, b = E["tape"]; [A(x, F(nz(.18), "bandpass", [2000, 5000]) * env(.18, .01, .05), .4) for x in np.arange(a, b, .19)]
A(17.35, F(nz(.3), "bandpass", [1500, 6000]) * env(.3, .002, .1), .6)
for x in E["bump"]: A(x, S(thud(), metal(.4, 500)), .8)
for x in np.arange(16.7, 17.25, .14): A(x, servo(.1, 300, 250), .3)
for x in E["pop"]: A(x, pop(600), .9)
for x in E["plugin"]: A(x, S(woodblock(1800, .1), metal(.2, 1200)), 1.)
for x in E["tools"]: A(x, whoosh(.3), .6); [A(x + .25 + i * .03, clank(), .3) for i in range(3)]
for x in E["hug"]: A(x, boing(.4, 200), .7)
A(23.5, boing(.3, 400), .4); A(24.1, thud(), .3); A(25.0, pop(900), .3); A(25.6, chime(NT(91), .6), .4); A(26.4, creak(.55), .5)
calm = [76, 79, 81, 79, 76, 74, 72, 74]
for i, m in enumerate(calm * 2): add(mus, 24.0 + i * .4, chime(NT(m), .9), .3)
for i in range(16): add(mus, 24.0 + i * .4, tri(NT((48, 55, 53, 55)[i // 4 % 4]), .38, .2), .25)
A(30.25, S(*[np.concatenate([np.zeros(int(SR * .07 * i)), chime(NT(m), .7)]) for i, m in enumerate((60, 64, 67, 72, 76, 79))]), .5)
A(35.35, charge(.4), .4); wh(35.6, .4)  # loop: o assobio continua no gancho
A(32.6, S(squeak(), boing(.4, 250)), .6); A(33.0, boing(.6, 180), .9); A(33.6, S(woodblock(1500, .1), metal(.3, 600)), .8); A(33.65, slide(.6, 600, 150), .4)
A(34.2, whistle_c(1.2)[:int(1.2 * SR)], .7); A(35.4, whistle_c(1.2)[:int(.6 * SR)], .0)
# música de "tarefa em grupo": pluck alegre + baixo + palmas, acelera a cada tentativa (tempo de saída, sem remapear)
def pluck(f, d): t = T(d); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t) + .15 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 7)
PROG = [(48, [60, 64, 67, 72]), (43, [59, 62, 67, 71]), (45, [60, 64, 69, 72]), (41, [60, 65, 69, 72])]
MEL = [76, 79, 81, 79, 76, 74, 72, 74, 76, 0, 79, 81, 84, 81, 79, 0]
def group(a, b, bpm, v=.22):
    st = 60 / bpm / 2; x = a; i = 0
    while x < b - .01:
        bass, ch = PROG[(i // 8) % 4]; _add(mus, x, pluck(NT(ch[i % 4]), st * 1.6), v * .35)
        if i % 4 == 0: _add(mus, x, tri(NT(bass), st * 1.8, .15), v * .9)
        if i % 4 == 2: _add(mus, x, F(nz(.08), "bandpass", [900, 3000]) * env(.08, .001, .03), v * .5)
        if i % 2 == 0 and MEL[(i // 2) % 16]: _add(mus, x, pluck(NT(MEL[(i // 2) % 16]), st * 1.8) * .6, v * .5)
        x += st; i += 1
for a_, b_, bpm in ((3, 10, 108), (10, 17, 116), (17, 24, 124), (24, 29.5, 134), (42.2, 47.6, 128)): group(a_, b_, bpm)
for x in (51.25, 52.45): _add(sfx, x, S(woodblock(1500, .1), pop(1200)), .9)
_add(sfx, 52.5, chime(NT(88), .8), .5); [_add(mus, 50.3 + i * .25, pluck(NT(m), .5), .25) for i, m in enumerate((72, 76, 79, 84, 79, 76, 79, 84, 88, 84, 79, 84, 88, 91, 88, 84, 88))]
# --- reforço de SFX para retenção ---
from anim2_mg import FAILS, CAM, LAND, OPS, PARTS
for p in PARTS:
    for op in OPS[p]:
        if op[0] in ("put", "yank"): A(op[1], whoosh(.22), .45)
for tb, x, y in LAND: A(tb, S(thud(), woodblock(700 + (x % 5) * 60, .06)), .55)
for a_, b_ in FAILS:
    for i, (m, d_) in enumerate(((62, .22), (61, .22), (60, .22), (59, .8))): A(a_ + .15 + i * .24, brass(NT(m), d_), .55)
    A(a_ + .35, laugh(6, 130), .55); A(a_ + .45, giggle(7, 560), .5); A(a_, scratch(), .45)
for a_, x, y, d_ in CAM: A(a_, S(hit(.3, 48), whoosh(.18)), .6)
for x in np.arange(20.0, 21.6, .23): A(x, zap(.08), .35)
A(19.0, riser(.7), .35); A(21.6, subdrop(1.2), 1.1); _add(sfx, 1.2, subdrop(1.0), 1.1); _add(sfx, .4, riser(.8), .4)
A(25.6, sparkle(.8), .5); A(26.4, rope(.5), .5); A(30.25, fanfare(60, 1.4), .5); A(30.4, cheer(1.6), .45); A(26.95, bonk(), .7)
d12 = int(.012 * SR); L = sfx + mus; R = np.concatenate([np.zeros(d12), L[:-d12]]) * .9 + sfx * .1
mix = np.stack([L, R], 1); mix /= np.abs(mix).max() / .89; wavfile.write("mix_mg.wav", SR, (mix * 32767).astype(np.int16)); print("ok")

