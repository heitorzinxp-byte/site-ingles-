# Áudio v5: SFX de audio_boss.py nos eventos da v5 + TRILHA NOVA de batalha com tensão (Ré menor, 140 bpm):
# drone grave, ostinato pulsante em semicolcheias, tambores (taiko), cordas em stacatto, risers antes dos golpes,
# batimento cardíaco no escuro e a Marcha do Toreador (Bizet, domínio público) em caixinha de música.
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); os.environ["BOSS_IMPORT"] = "1"
import importlib.util
sp = importlib.util.spec_from_file_location("bv5", os.path.join(H, "boss_v5.py")); bv5 = importlib.util.module_from_spec(sp); sp.loader.exec_module(bv5)
src = open(os.path.join(H, "audio_boss.py")).read()
src = src.replace("from boss import EV", "EV = _EV")
i = src.index("for t0 in np.arange(19.5"); j = src.index("# ---------- música"); src_tail = src[j:]
src = src[:i] + '''for t0 in np.arange(25.5, 26.0, .08): put(SFX, t0, noise(.05, 1500, .015) * .5)
for t0 in np.arange(40.8, 41.3, .08): put(SFX, t0, noise(.05, 1500, .015) * .5)
for t0 in np.arange(45.85, 46.1, .07): put(SFX, t0, noise(.05, 1500, .015) * .5)
for t0, n in ((17.6, 4), (18.05, 3), (18.35, 3)):
    for k in range(n): put(SFX, t0 + k * .06, P(np.sin(2 * np.pi * (1400 + 500 * k) * T(.5)) * np.exp(-T(.5) * 7) * .25) + noise(.08, 7000, .02) * .4)
put(SFX, 17.15, P(_roar(.7)) * .5 + P(np.sin(2 * np.pi * np.cumsum(700 + 500 * np.sin(np.arange(int(.7 * SR)) / SR * 30)) / SR) * np.exp(-T(.7) * 3) * .25))  # grito da Chica
for e in EV:
    if e[1] == "camcut": put(SFX, e[0], static(.25) * 1.5 + zap(True, .15) * .3)
    if e[1] == "curtain": put(SFX, e[0], noise(1.0, 900, .3) * .5)
    if e[1] == "breath": put(SFX, e[0], P(lp(rng.standard_normal(int(1.6 * SR)), 500) * np.sin(np.pi * T(1.6) / 1.6) ** 2 * .5))
    if e[1] == "powerout": put(SFX, e[0], clunk() * 1.5 + P(np.sin(2 * np.pi * np.cumsum(np.linspace(120, 30, int(1.2 * SR))) / SR) * np.linspace(.5, 0, int(1.2 * SR))))
    if e[1] == "flash": put(SFX, e[0], zap(True, .5) * .8 + clunk())
'''
src += src_tail
j2 = src.index("# ---------- música"); k2 = src.index("# sidechain simples")
src = src[:j2] + '''# ---------- música de tensão ----------
BPM = 140; B = 60 / BPM; mf = lambda m: 440 * 2 ** ((m - 69) / 12)
def saw(f, d, v=.2, det=0.):
    t = T(d); x = sum(2 * ((t * f * (1 + c)) % 1) - 1 for c in (-det, 0, det)) / 3
    return x * v * np.minimum(1, (d - t) / .01) * np.minimum(1, t / .004)
def taiko(): return thump(50, .6) * 1.1 + lp(noise(.3, 600, .08), 400) * .6
def heart(t0): put(MUS, t0, thump(45, .3) * .7); put(MUS, t0 + .22, thump(40, .3) * .5)
def drone(t0, t1, m, v):
    d = t1 - t0; x = lp(saw(mf(m), d, v, .006) + saw(mf(m + 7), d, v * .6, .004), 500); n = len(x); f = np.minimum(1, np.arange(n) / (SR * .8)); put(MUS, t0, x * f * f[::-1])
PROG = [38, 38, 41, 37]  # Dm Dm F C#dim (cromático, tenso)
def pulse(t0, root, inten):
    for k in range(16):  # ostinato em semicolcheias, acento na 1 e na 4
        v = (.22 if k % 4 in (0, 3) else .12) * inten; put(MUS, t0 + k * B / 4, lp(saw(mf(root + (12 if k % 8 == 6 else 0)), B / 4 * .8, v), 900))
    for k in (0, 1.5, 2, 3, 3.5):
        put(MUS, t0 + k * B, taiko() * .6 * inten)
    for k in (1, 3): put(MUS, t0 + k * B, noise(.12, 6000, .04) * .35 * inten)
    for k in range(8): put(MUS, t0 + k * B / 2, hp(noise(.03, 12000, .01), 5000) * .2 * inten)
def stabs(t0, root, inten):
    for k in (0, .75, 2, 2.75):
        ch = sum(saw(mf(root + 24 + n), B * .25, .07 * inten, .01) for n in (0, 3, 7)); put(MUS, t0 + k * B, hp(ch, 300))
def riser(t1, d=1.0):
    t = T(d); x = rng.standard_normal(len(t)); y = np.zeros_like(x)
    for k in range(10): s = slice(k * len(x) // 10, (k + 1) * len(x) // 10); y[s] = hp(x[s], 300 + 5000 * (k / 10) ** 2)
    put(MUS, t1 - d, y * (t / d) ** 2 * .35)
SECT = [(1.5, 5, "dark"), (5, 30, "fight"), (30, 36.5, "dark"), (37, 44, "toreador"), (44, 46.6, "climax")]
drone(0, 1.5, 38, .25); drone(1.5, 5.0, 38, .22); drone(30, 36.5, 37, .25); drone(37, 46.6, 38, .16)
for t0 in np.arange(1.6, 5.0, .85): heart(t0)
for t0 in np.arange(30.2, 36.5, .7): heart(t0)
t = 5.0; i = 0
while t < 30.0:
    inten = .55 if 23 <= t < 25.4 else 1.0
    pulse(t, PROG[i % 4], inten); stabs(t, PROG[i % 4], inten) if i % 2 else None
    t += 4 * B; i += 1
t = 44.0; i = 0
while t < 46.6: pulse(t, PROG[i % 4] + 2, 1.2); stabs(t, PROG[i % 4] + 2, 1.2); t += 4 * B; i += 1
for t1 in (7.5, 13.8, 20.1, 26.0, 41.3, 46.4): riser(t1, .9)
# tremolo agudo de violino no escuro (30–36.5)
tt = T(6.5); put(MUS, 30.0, np.sin(2 * np.pi * mf(86) * tt) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 12 * tt))) * .035 * np.minimum(1, tt / 2))
# Marcha do Toreador (Bizet, domínio público) em caixinha de música, 37–44, com pulso que cresce
TOR = [(72, 1), (74, .5), (72, .5), (69, 1), (69, 1), (69, .5), (67, .5), (69, .5), (70, .5), (69, 2), (70, 1), (67, .5), (72, .5), (69, 2),
       (65, .5), (62, .5), (67, 1), (64, 1), (60, 2)]
tq = 37.1; bt = .36
for m, d in TOR:
    if tq > 44: break
    for h, g in ((1, .22), (2, .07), (3, .04)): put(MUS, tq, P(np.sin(2 * np.pi * mf(m) * h * T(1.2)) * np.exp(-T(1.2) * 4) * g))
    tq += d * bt
for k, t0 in enumerate(np.arange(39.2, 44.0, B)): put(MUS, t0, taiko() * (.2 + .6 * k / 20))
put(MUS, 46.6, sum(saw(mf(m), 2.0, .05, .01) for m in (50, 54, 57, 62)) * np.linspace(1, 0, int(2 * SR)))  # Ré maior: vitória
'''+ src[k2:]
src = src.replace("MUS[int(29.0 * SR):int(29.9 * SR)] *= 0;", "MUS[int(36.5 * SR):int(37.0 * SR)] *= 0;")
exec(compile(src, "audio_v5", "exec"), {"_EV": bv5.EV, "__name__": "__main__", "__file__": os.path.join(H, "audio_boss.py")})
