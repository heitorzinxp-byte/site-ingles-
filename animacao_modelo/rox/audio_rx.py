"""Withered Bonnie vs Roxanne — Etapa 4: trilha e efeitos originais (procedurais)."""
from alib import *
O = 2.5  # deslocamento do gancho
def A(t, s, v=1.): add(sfx, t, s, v)
def M(t, s, v=1.): add(mus, t, s, v)
def point_(t0): [A(t0 + i * .07, chime(NT(m), .5), .45) for i, m in enumerate((84, 88, 91, 96))]; A(t0 + .3, S(pop(1800), chime(NT(100), .8)), .4)
def ding_ok(t0): A(t0, S(chime(NT(88), .9), chime(NT(95), .9)), .8); A(t0 + .12, chime(NT(100), .9), .6)
def buzz_no(t0): A(t0, F(sq(110, .45, .4) + sq(116, .45, .4), "lowpass", 1800), .5)
def bell(t0): A(t0, S(chime(NT(91), .6), chime(NT(87), .6)), .7); A(t0 + .15, chime(NT(84), .6), .5)
def beep(t0, hi=False): A(t0, sq(1320 if hi else 660, .18 if hi else .12, .1), .25)
def shriek(t0): A(t0, S(slide(.6, 500, 1600) * .6, chime(NT(73), 1), chime(NT(74), 1), chime(NT(80), 1)), .7)
def hiss(d): t = T(d); return F(nz(d), "highpass", 3000) * (t / d) * .5
def ratchet(d=.3): return S(*[np.concatenate([np.zeros(int(SR * i * .03)), woodblock(2400, .02) * .5]) for i in range(int(d / .03))])
def tada(t0, v=.6): [M(t0 + i * .1, brass(NT(m), .5 if i < 2 else .9), v) for i, m in enumerate((60, 64, 67))]
def theme(a, b, v=.4, fast=False):  # tema original: bouncy e travesso
    mel = [76, 0, 79, 76, 74, 0, 72, 74, 76, 79, 81, 79, 76, 0, 74, 0]; bassline(a, b, 150 if fast else 128, [45, 45, 52, 50, 48, 48, 50, 52], v, mel=mel)
# ---------- GANCHO ----------
A(0, S(step_h(), whoosh(.4)), .6); A(.3, step_h(), .6); A(.6, whoosh(.3), .5)
A(.67, S(bangd() * 1.3, flash(), metal(.8, 300), hit(1, 40)), 1.1); A(.7, static(.35), .4)
shriek(1.15); A(1.15, subdrop(1.), .7)
A(1.8, S(tape(.7)[::-1], static(.7) * .5, slide(.7, 200, 1600) * .4), .7)
# ---------- MÚSICA ----------
theme(O, O + 4, .38); theme(O + 4, O + 11, .4, True); theme(O + 11, O + 18, .34); theme(O + 18, O + 26, .34); theme(O + 26, O + 34, .3); theme(O + 34, O + 42, .36)
M(O + 44.4, tri(36.7, 3.2, 3.0) + tri(55, 3.2, 3.0) * .5, .6)
heart(O + 43.6, O + 44.4, 140, .5); heart(O + 46, O + 48.6, 90, .45)
for i, m in enumerate((57, 55, 53, 52)): M(O + 46.2 + i * .6, brass(NT(m - 12), .6), .4)  # tuba triste
theme(O + 49.2, O + 51.0, .4, True); M(O + 51.0, guitar(82), .8); M(O + 51.0, guitar(123), .6)
bassline(O + 51.6, O + 54, 128, [45, 52, 50, 52], .35, mel=[81, 0, 79, 0, 76, 0, 0, 0])
# ---------- ABERTURA ----------
A(O, S(chime(NT(84), 1.2), guitar(110) * .6), .6); A(O + .2, whoosh(.3), .4)
steps(O + .9, O + 1.4, 8, "h", .45); A(O + 1.6, creak(1.), .5); A(O + 1.8, S(servo(.4, 300, 200), jaw()), .5); A(O + 2.2, pop(900), .3)
A(O + 2.6, S(giggle(4), pop(1300)), .7); [A(O + 2.7 + i * .08, chime(NT(84 + i * 3), .4), .35) for i in range(5)]
# ---------- CORRIDA ----------
r = O + 4; beep(r); beep(r + .33); beep(r + .66); beep(r + 1.0, True); A(r + 1.0, whistle(), .5)
A(r + 1.02, S(whoosh(.25), riser(.25), zap(.1)), .9); A(r + 1.25, S(chime(NT(91), 1), pop(1500)), .6)
for x in np.arange(r + 2.3, r + 3.4, .07): A(x, S(squeak(), step_f() * .5), .35)
A(r + 2.6, S(servo(.6, 500, 900), creak(.6)), .4)
steps(r + 3.4, r + 5.2, 9, "h", .55); A(r + 3.4, engine(1.8, 80, 300), .35); A(r + 4.3, whoosh(.6), .7)
A(r + 5.3, S(bangd(), pans(), metal(1., 400)), 1.); A(r + 5.5, crackle(.6), .4); point_(r + 5.5)
# ---------- ADIVINHE O DESENHO ----------
q = O + 11; A(q, chalk(1.4), .7); A(q + 4.4, chalk(.5), .7)
A(q + .1, boing(.3, 400), .3); A(q + 1.0, boing(.3, 450), .3)
bell(q + 1.4); A(q + 1.42, hit(.2, 120), .5); A(q + 1.7, S(pop(1200), tiny_voice(1100)), .5)
A(q + 1.6, boing(.35, 380), .3); A(q + 2.0, pop(1000), .6)
A(q + 2.4, riser(2.0) * .8 + engine(2.0, 120, 500) * .5, .5)
for x in np.arange(q + 2.4, q + 4.4, .52): A(x, S(whoosh(.3), F(nz(.25), "lowpass", 900) * env(.25, .01, .1)), .6)
A(q + 4.9, S(chime(NT(84), 1), chime(NT(91), 1)), .4); ding_ok(q + 4.95); buzz_no(q + 5.15)
A(q + 5.3, sweat_ := pop(700), .3); A(q + 5.6, laugh(4, 150), .6); point_(q + 6.1)
# ---------- MAQUIAGEM ----------
m = O + 18
for x in np.arange(m + .1, m + 3.0, .33): A(x, F(nz(.18), "bandpass", [1500, 5000]) * env(.18, .02, .06), .45)
[A(m + 1.6 + i * .12, chime(NT(96 + i * 2), .4), .25) for i in range(4)]; A(m + 2.2, S(F(nz(.05), "highpass", 3000) * env(.05, .001, .01), woodblock(1800, .05)), .6)
A(m + 3.0, whoosh(.3), .5)
for x in np.arange(m + 3.0, m + 4.6, .05): A(x, metal(.05, 700 + 300 * np.sin(x * 40)) * .5, .3)
for x in np.arange(m + 3.4, m + 4.6, .25): A(x, scratch(), .55)
[M(m + 4.8 + i * .14, brass(NT(n), .4), .5) for i, n in enumerate((60, 63, 66))]
A(m + 5.8, S(hit(.6, 50), subdrop(.6)), .7); A(m + 6.4, S(creak(.5), slide(.5, 300, 150) * .4), .5); A(m + 7.0, S(creak(.4), slide(.4, 150, 300) * .4), .5)
[A(m + 6.5 + i * .3, tweet(4200), .2) for i in range(3)]; point_(m + 7.5)
# ---------- XADREZ ----------
c = O + 26
for i, x in enumerate(np.arange(c, c + 2.6, .5)): A(x, woodblock(1400 if i % 2 else 1000, .08), .4)
for x in np.arange(c + .1, c + 1.4, .52): A(x, woodblock(2200, .05), .3)
A(c + 1.6, S(F(nz(.4), "bandpass", [800, 2500]) * env(.4, .05, .15), woodblock(1600, .08)), .5); A(c + 2.25, chime(NT(100), .5), .5)
A(c + 2.6, S(pop(1400), boing(.4, 300)), .7)
for x in np.arange(c + 3.0, c + 4.2, .2): A(x, slide(.18, 400, 900), .3)
A(c + 3.0, servo(1.2, 300, 700), .3)
A(c + 4.2, S(bangd() * .8, doorslam()), 1.); [A(c + 4.3 + i * .09, woodblock(1800 + 300 * (i % 4), .1), .5) for i in range(10)]
A(c + 5.0, slide(.3, 1600, 300) * .6, .6); A(c + 5.3, bonk(), .9); [A(c + 5.4 + i * .35, tweet(3000 + 300 * i), .3) for i in range(4)]; point_(c + 6.5)
# ---------- PULO ----------
j = O + 34; A(j + .3, S(boing(.4, 250), whoosh(.6)), .6); A(j + 1.6, S(thud() * .5, chime(NT(91), .8)), .6)
A(j + 2.4, servo(1.0, 600, 250), .4); A(j + 2.4, pop(1500), .4)
A(j + 3.6, charge(1.7), .5); heart(j + 3.6, j + 5.3, 150, .4)
for x in np.arange(j + 3.6, j + 5.3, .06): A(x, metal(.04, 900), .12)
A(j + 5.3, S(boing(.9, 160) * 1.2, whoosh(.3)), .9); A(j + 5.9, boing(.5, 220), .5); A(j + 6.3, boing(.3, 280), .3)
[A(j + 6.6 + i * .4, tweet(4500), .25) for i in range(2)]; point_(j + 7.2)
# ---------- 5 ESTRELAS, IMPACTO, ESPELHO, CONSERTO ----------
tr = O + 42; tada(tr, .7); A(tr, crackle(1.4), .4); A(tr + .1, S(*[np.concatenate([np.zeros(int(SR * i * .06)), chime(NT(84 + i * 2), .5)]) for i in range(8)]), .3)
A(tr + .2, hiss(1.2), .7); [A(tr + .2 + i * .15, jaw(), .3) for i in range(7)]
steps(tr + 1.4, tr + 2.4, 10, "h", .7); A(tr + 1.4, riser(1.0), .5)
A(tr + 2.4, S(bangd() * 1.4, flash(), metal(1., 300), hit(1.2, 38)), 1.2); A(tr + 2.45, static(.5), .45); A(tr + 2.6, F(nz(1.2), "lowpass", 600) * env(1.2, .05, .5), .5)
for x in (tr + 3.9, tr + 4.4, tr + 5.0, tr + 6.0): A(x, S(zap(.12), crackle(.3)), .45)
A(tr + 3.9, boing(.3, 380), .3); steps(tr + 4.6, tr + 5.0, 7, "h", .4)
shriek(tr + 5.4); A(tr + 5.4, S(chime(NT(103), 1.2), chime(NT(104), 1.2)), .3)
for i, x in enumerate((tr + 5.9, tr + 6.15, tr + 6.4)): A(x, F(formant(lambda t: 520 + 200 * np.sin(np.pi * t / .22), .22, (850, 1300), (400, 2600)), "highpass", 200) * 1.3, .7)
A(tr + 6.6, S(giggle(3, 520), whistle()), .6); steps(tr + 6.6, tr + 7.1, 10, "s", .5)
for x in np.arange(tr + 7.2, tr + 8.7, .4): A(x, S(clank(), ratchet(.2)), .6); A(x + .2, zap(.08), .3)
A(tr + 7.2, riser(1.5) * .7, .5); A(tr + 7.3, F(sq(55, 1.4, 1.4), "lowpass", 400) * .3, .5)
[A(tr + 8.7 + i * .07, chime(NT(96 + (i % 4) * 2), .4), .3) for i in range(8)]; A(tr + 8.7, S(chime(NT(84), 1.5), chime(NT(88), 1.5), chime(NT(91), 1.5)), .5)
A(tr + 9.8, S(F(sq(160, .3, .2), "lowpass", 900), hit(.2, 80)), .6); A(tr + 9.85, S(pop(1400), boing(.3, 260)), .5)
A(tr + 10.6, S(chime(NT(96), .8), pop(1800)), .6); A(tr + 10.7, laugh(3, 140), .5); A(tr + 11.0, S(chime(NT(100), 1), whoosh(.2)), .4)
# ---------- LIKE / INSCREVER / BOTÃO DE OURO ----------
lk = O + 54; A(lk, whoosh(.3), .4)
for i, x in enumerate(np.arange(lk + .3, lk + 4.0, .18)): M(x, sq(NT([72, 76, 79, 84, 79, 76][i % 6]), .14, .06), .11)
steps(lk + .1, lk + .9, 7, "s", .3)
A(lk + .95, S(pop(1500), hit(.2, 120)), 1.); A(lk + 2.05, S(pop(1700), hit(.2, 120)), 1.)
for x in np.arange(lk + 2.15, lk + 2.9, .09): A(x, chime(NT(96), .1), .22)
for x in np.arange(lk + .2, lk + 4, .9): A(x, chime(NT(103), .3), .12)  # brilho do botão de ouro
A(lk + 2.7, S(guitar(110), chime(NT(88), 1.)), .5)
hum = F(nz(DUR), "lowpass", 200) * .04
def verb(x, sec, seed):
    r = np.random.default_rng(seed); n = int(sec * SR); ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR / (sec / 5)); ir /= np.sqrt((ir ** 2).sum()); return fftconvolve(x, ir)[:N]
d12 = int(.012 * SR); mR = np.concatenate([np.zeros(d12), mus[:-d12]])
L = mus + sfx + hum + verb(mus, 1.4, 1) * .25 + verb(sfx, 1.4, 2) * .22
R = mR + sfx + hum + verb(mus, 1.4, 3) * .25 + verb(sfx, 1.4, 4) * .22
mix = np.stack([L, R], 1); mix /= np.abs(mix).max() / .89
wavfile.write(os.path.join(H, "mix_rox.wav"), SR, (mix * 32767).astype(np.int16)); print("ok")
