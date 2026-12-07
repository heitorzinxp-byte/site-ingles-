"""Rockstar Foxy — Etapa 4: trilha original + efeitos + falas (UCN) com lip-sync."""
from alib import *
import math
def load(f): r, x = wavfile.read(os.path.join(H, f)); return x.astype(np.float32) / 32768
FX_, MM_ = load("fox48.wav"), load("mm48.wav")
def clip(x, a, b): y = x[int(a * SR):int(b * SR)].copy(); y = F(F(y, "highpass", 140), "lowpass", 6500); y = np.tanh(y / (np.sqrt((y ** 2).mean()) + 1e-6) * .35) * .55; f = int(.02 * SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); return y
FL = {"what": (0, 2.55), "serv": (3.93, 6.58), "bird": (7.91, 10.07), "favor": (11.6, 15.77), "win": (17.5, 20.14), "fire": (21.23, 25.2), "yah": (30.23, 34.96)}
ML = {"music": (0, 6.35), "silence": (8.35, 13.7), "down": (15.6, 19.56), "rules": (20.7, 24.66), "song": (26.3, 31.39), "scream": (37.13, 41.4)}
voice = np.zeros(N); fenv = np.zeros(int(DUR * 24) + 1)
def FV(t, k, v=1.):
    y = clip(FX_, *FL[k]); add(voice, t, y, v); e = np.abs(y)
    for i in range(len(y) // 2000): fenv[min(len(fenv) - 1, int((t + i * 2000 / SR) * 24))] = max(fenv[min(len(fenv) - 1, int((t + i * 2000 / SR) * 24))], e[i * 2000:(i + 1) * 2000].max())
def MV(t, k, v=.9): add(voice, t, clip(MM_, *ML[k]), v)
sfx = np.zeros(N); mus = np.zeros(N)
def A(t, s, v=1.): add(sfx, t, s, v)
def M(t, s, v=1.): add(mus, t, s, v)
def cym(t, v=.35): A(t, S(metal(.7, 950), F(nz(.8), "highpass", 5000) * env(.8, .001, .25)), v)
def flap(t): A(t, F(nz(.08), "bandpass", [300, 1500]) * env(.08, .005, .03), .35)
def shanty(a, b, v=.35):  # tema pirata original (valsa 3/4)
    mel = [69, 72, 76, 74, 72, 69, 71, 72, 74, 76, 74, 71]; bp = 60 / 150; i = 0; t = a
    while t < b - bp:
        M(t, tri(NT(45 if (i // 6) % 2 == 0 else 43), bp * .9, .2), v * .8)
        if i % 3: M(t, S(sq(NT(57), bp * .6, .08), sq(NT(60), bp * .6, .08)) * .3, v * .5)
        M(t, F(sq(NT(mel[i % 12]), bp * .95, .3), "lowpass", 2200), v * .45); i += 1; t += bp
def drone(a, b, f=55, v=.3): d = b - a; t = T(d); M(a, (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.5 * t)) * np.minimum(1, np.minimum(t, d - t) / .5) * .5, v)
# ---- 0–3 gancho ----
drone(0, 1.75, 49, .4); A(0, riser(1.7), .5); A(.4, servo(.4, 200, 600), .4); A(1.2, whoosh(.5), .8)
A(1.72, S(bangd() * 1.3, flash(), metal(.8, 300)), 1.1); A(1.8, subdrop(1.2), .7); A(2.2, tape(.8), .8); A(2.2, static(.8), .25)
# ---- 3–10 papagaio + entrada ----
shanty(3, 7.4, .25); MV(3.2, "rules")
for k in range(int((10 - 3) * 6 / 6.283) + 1): cym(3 + (math.pi / 2 + 2 * math.pi * k) / 6 - 0, .22)
for x in np.arange(3, 6.8, .16): flap(x)
for x in (3.6, 4.9, 6.1): A(x, tweet(2600 + 300 * (x % 1)), .5)
A(6.9, S(tweet(3000), squeak()), .6)
for i, m in enumerate((72, 76, 79, 84, 88, 91, 96)): A(7.55 + i * .06, chime(NT(m), .8), .4)
A(7.6, riser(.4), .4); A(7.95, flash(), .4); [M(7.95 + i * .12, brass(NT(m), .45 if i < 2 else 1.0), .55) for i, m in enumerate((62, 66, 69))]
FV(8.4, "what")
# ---- 10–27 ajudas ----
shanty(10.6, 27, .2)
for k in range(30):
    tt = (math.pi / 2 + 2 * math.pi * k) / 9 + 0
    while tt < 10: tt += 2 * math.pi / 9
    if 10 <= tt < 17.5: cym(tt, .2)
FV(11.0, "favor"); A(11.4, S(whoosh(1.6) * 1.2, slide(1.6, 2400, 600) * .4), .6); [A(11.5 + i * .18, chime(NT(m), .8), .3) for i, m in enumerate((96, 91, 88, 84, 79, 76))]
FV(15.3, "serv"); A(16.8, servo(.3, 400, 900), .4); A(17.2, S(pop(900), metal(.2, 1400) * .4), .7); A(17.25, F(nz(.4), "lowpass", 600) * env(.4, .001, .1), .6)
MV(18.0, "down", .8)
A(22.6, servo(.3, 400, 900), .4); A(23.6, S(sq(880, .12, .06), sq(1320, .12, .06)), .25); A(24.0, S(pop(500)), .3)
A(25.4, flash(), .3); [M(25.45 + i * .1, brass(NT(m), .4 if i < 2 else .8), .5) for i, m in enumerate((60, 64, 67))]
FV(25.7, "win"); A(26.3, slide(.6, 300, 260) * .4, .3)
# ---- 27–39 perigo ----
A(28, slide(2.2, 700, 60), .35); [A(28.6 + i * .5, sq(440, .1, .05), .15) for i in range(4)]
for x in np.arange(27.5, 29, .14): flap(x)
A(29.0, S(tweet(2400), woodblock(1500, .05)), .5); A(29.7, tweet(3200), .4); A(31.6, chime(NT(88), .9), .4)
drone(27, 32, 55, .22); FV(32.4, "bird"); heart(32, 39, 70, .5)
for x in (32.1, 32.8, 33.5): A(x, zap(.1), .3)
FV(34.8, "fire"); A(34.0, S(creak(2.0), servo(1.8, 120, 400)), .5); A(35.4, clank(), .5); drone(34, 39, 41, .4)
A(36.3, S(pop(600), slide(.4, 500, 1400)), .4); A(36.6, F(nz(1.8), "bandpass", [80, 400]) * (1 + np.sin(2 * np.pi * 14 * T(1.8))) * .4, .5)
# ---- 39–51 jumpscare + reverência ----
FV(39.0, "yah", 1.1); A(39.0, S(bangd() * 1.4, flash(), static(1.4), metal(1, 250)), 1.0); A(39.1, subdrop(1.5), .8)
A(40.6, creak(2.2), .4); A(40.7, spin(2.0), .25); A(40.6, static(1.6) * np.linspace(1, 0, int(1.6 * SR)), .3)
MV(41.2, "silence", .8); drone(41, 50, 41, .28)
for x in np.arange(43, 45, .15): flap(x)
A(45.4, servo(.5, 500, 200), .4); [M(45.6 + i * .35, tri(NT(m), .5, .3), .35) for i, m in enumerate((69, 67, 64, 57))]
A(47.8, riser(2.2), .3); A(50, hit(.6, 50), .6)
# ---- like ----
shanty(51, 55.5, .3); A(51.9, S(pop(1400), woodblock(1200, .1)), .8); A(52.0, chime(NT(91), .8), .4); A(53.1, S(pop(1000), woodblock(900, .1)), .8); A(53.2, chime(NT(96), .8), .4)
[A(53.6 + i * .12, chime(NT(m), .6), .35) for i, m in enumerate((84, 88, 91, 96))]
# ---- loop ----
A(55.6, S(chime(NT(100), 1.2), chime(NT(107), 1.2)), .5); A(56.6, S(riser(1.4), whoosh(1.4)), .7)
# ---- mix (duck da música sob as falas) ----
ve = F(np.abs(voice), "lowpass", 8); duck = 1 - np.clip(ve * 5, 0, .5)
mus *= duck; sfx *= 1 - np.clip(ve * 2, 0, .3); d12 = int(.012 * SR); mR = np.concatenate([np.zeros(d12), mus[:-d12]])
def verb(x, sec, seed):
    r = np.random.default_rng(seed); n = int(sec * SR); ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR / (sec / 5)); ir /= np.sqrt((ir ** 2).sum()); return fftconvolve(x, ir)[:N]
hum = F(nz(DUR), "lowpass", 200) * .03
L = mus + sfx + voice * .8 + hum + verb(mus + sfx + voice * .8, 1.2, 1) * .24
R = mR + sfx + voice * .8 + hum + verb(mus + sfx + voice * .8, 1.2, 3) * .24
mix = np.stack([L, R], 1); mix /= np.abs(mix).max() / .89
wavfile.write(os.path.join(H, "mix_rf.wav"), SR, (mix * 32767).astype(np.int16)); np.save(os.path.join(H, "fenv.npy"), fenv / max(fenv.max(), 1e-6)); print("ok")
