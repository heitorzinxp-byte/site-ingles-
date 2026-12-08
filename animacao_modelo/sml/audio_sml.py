"""SML áudio original (procedural): tensão industrial sem música heroica. Sincronizado pelas trilhas/eventos de v5_sml.py.
Usa a biblioteca rox/alib.py (sem alterá-la): só reajusta a duração dos buffers para 88 s."""
import os, sys, math
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "rox")); sys.path.insert(0, H)
import alib as AL
from alib import T, F, nz, env, S, hit, metal, clank, step_h, whoosh, zap, crackle, servo, creak, engine, scrape, chime, riser, tri, brass, slide, tape, bangd, doorslam, subdrop, pad, heart, rope, thud, static, NT
import v5_sml as V
DUR = V.DUR; SR = AL.SR; AL.DUR = DUR; AL.N = N = int(SR * DUR); AL.mus = mus = np.zeros(N); AL.sfx = sfx = np.zeros(N)
def A(t, s, v=1.): AL.add(sfx, t, s, v)
def M(t, s, v=1.): AL.add(mus, t, s, v)
SIL = [(24.6, 31.0), (63.2, 64.0), (74.6, 75.5)]

# ---------- ambiente: ronco grave, ventilação, gotas ----------
t = np.arange(N) / SR
amb = F(nz(DUR), "lowpass", 140) * .5 + np.sin(2 * np.pi * 41 * t) * .12 + F(nz(DUR), "bandpass", [300, 1200]) * .05 * (1 + .5 * np.sin(2 * np.pi * .13 * t))
rng = np.random.default_rng(8)
for x in np.arange(1.0, DUR, 1.7): A(x + rng.uniform(0, 1.2), chime(rng.uniform(1700, 2600), .12) * env(.12, .001, .02), .08)  # gotas
for x in np.arange(5.5, DUR, 6.5): A(x + rng.uniform(0, 2), metal(.9, rng.uniform(140, 260)), .10)  # estalos metálicos distantes

# ---------- trilha: pulsos graves e pads dissonantes ----------
def pulse(a, b, bpm, v=.5, note=33):
    for x in np.arange(a, b, 60 / bpm): M(x, S(hit(.5, 38), tri(NT(note), .35, .2) * .5), v)
def toms(a, b, bpm, v=.4):
    for i, x in enumerate(np.arange(a, b, 60 / bpm / 2)):
        if i % 8 in (0, 3, 6): M(x, hit(.3, 70 if i % 8 else 55), v)
        if i % 4 == 2: M(x, metal(.15, 1400) * .4, v * .5)
# gancho
pad(0, 3.9, [38, 39, 45], .5); A(0, riser(3.5), .35); heart(0.2, 3.5, 120, .5)
# encontro e primeira vantagem
pad(4.6, 12.2, [33, 40, 41], .45); pulse(8.2, 12.2, 64, .35)
A(11.9, S(hit(1.2, 36), metal(1.4, 110), subdrop(1.2)), .9)  # todos avançam
toms(12.4, 24.4, 112, .38); pulse(12.4, 24.4, 112 / 2, .3); pad(12.4, 24.4, [33, 36, 40], .3)
# reconhecimento: quase silêncio + caixinha de música distante (Puppet)
for i, m in enumerate((81, 84, 80, 77, 79)): A(25.6 + i * .55, chime(NT(m), 1.4), .16)
pad(26.0, 31.2, [44, 45], .35); heart(28.6, 31.2, 70, .45)
A(31.0, S(riser(.6), whoosh(.6)), .5)
# Mimic contra a dupla / coordenação
toms(33.0, 49, 124, .4); pulse(33, 49, 62, .32); pad(35, 49, [33, 39, 40], .3)
toms(49, 63.1, 132, .42); pulse(49, 63.1, 66, .34); pad(49, 63.1, [34, 40, 41], .32); A(61.0, riser(2.1), .3)
# captura
pulse(64.2, 74.5, 72, .4, 31); pad(64.2, 74.5, [31, 37, 38], .35); heart(70, 74.5, 110, .4)
# desfecho
pad(76.6, 86.4, [31, 34, 38], .4); heart(77.5, 80, 60, .35)
for i, m in enumerate((38, 41, 45)): M(84.6 + i * .18, brass(NT(m), 1.6), .45)  # vitória sombria (menor), sem heroísmo
A(84.6, S(chime(NT(69), 1.4), chime(NT(72), 1.4)), .25)

# ---------- passos pelas trilhas (pé no chão = som) ----------
def foot(r, x):
    if r == "A": return S(step_h(), creak(.25) * .15)  # pesado, mancando
    if r == "C": return F(hit(.25, 50), "lowpass", 300) * .5  # Lefty: pesado mas silencioso
    if r == "D": return S(metal(.08, 1100) * .5, servo(.12, 500, 800) * .6)
    return np.zeros(1)
for r in "ACD":
    ph = V.PH[r] * 2; last = math.floor(ph[0])
    for i in range(1, V.N):
        k = math.floor(ph[i]); st = V.ST[r][i]
        if k != last and st in ("walk", "run", "charge", "push", "idle") and abs(V.VX[r][i]) > 6: A(V.TS[i], foot(r, V.X[r][i]), .55 if r != "C" else .4)
        last = k
# patins do Mimic: rolamento contínuo proporcional à velocidade
sk = np.zeros(N); roll = F(nz(DUR), "bandpass", [180, 900]) * .35
for i in range(V.N):
    if V.ST["B"][i] == "skate": j = int(V.TS[i] * SR); sk[j:j + SR // V.HZ] = min(1, abs(V.VX["B"][i]) / 160)
sk = np.convolve(sk, np.ones(2400) / 2400, mode="same"); sfx += roll * sk
for i in range(1, V.N):  # empurrões dos patins
    if V.ST["B"][i] == "skate" and math.floor(V.PH["B"][i]) != math.floor(V.PH["B"][i - 1]): A(V.TS[i], F(nz(.12), "bandpass", [600, 2400]) * env(.12, .005, .05), .25)

# ---------- eventos ----------
for te, kind, r in V.EV:
    if kind == "land": A(te, S(thud(), metal(.5, 300) * .5, F(nz(.3), "lowpass", 900) * env(.3, .001, .1)), .9)
    if kind == "hit": A(te, S(bangd(), hit(.8, 48)), 1.); A(te - .3, whoosh(.3), .5)
    if kind == "trip": A(te - .1, rope(.3), .7); A(te, S(scrape(.8), thud()), .8)
    if kind == "shove": A(te, S(hit(.5, 52), scrape(1.2)), .8)
    if kind == "lever": A(te - 1.0, creak(1.0), .5); A(te, clank(), .9)
    if kind == "clang": A(te, S(doorslam() * 1.4, metal(1.8, 170), hit(1.5, 34), subdrop(1.4)), 1.2)
    if kind == "spark": A(te, S(zap(.2), crackle(.6)), .6)
    if kind == "grab": A(te - .35, S(whoosh(.35), servo(.35, 600, 1300)), .5); A(te, S(rope(.3), zap(.12)), .7)
    if kind == "kick": A(te, S(clank(), crackle(.4)), .7)
    if kind == "pin": A(te, S(thud(), rope(.5), metal(.4, 500) * .5), .8)
    if kind == "door": A(2.0, engine(1.9, 50, 120), .35); A(3.85, doorslam(), .7)
for (t0, w) in V.WIRES[1:]:  # fios: chicote ao lançar, servo ao recolher
    A(t0, S(whoosh(.3), servo(.3, 400, 1100)) if w is not None else servo(.4, 900, 300), .35)
A(3.55, S(tape(.5)[::-1], static(.45) * .6), .7)  # fita voltando
A(6.0, S(creak(1.6), servo(1.2, 200, 500)), .4); A(8.0, S(servo(1.6, 300, 900), metal(.6, 700)), .45)  # Ennard saindo do duto
A(25.2, S(servo(2.2, 120, 260), creak(2.0)), .35)  # escotilha de Lefty abrindo
for td in (11.06, 11.28, 3.95, 86.6): A(td, S(zap(.15), static(.1)), .5)  # lâmpadas
A(80.0, S(subdrop(1.6), creak(1.4) * .5), .7)  # olhos de Springtrap acendem
A(87.0, S(hit(1.0, 32), subdrop(1.0)), .8)

# ---------- silêncios, mix ----------
gate_ = np.ones(N)
for a, b in SIL:
    i, j = int(a * SR), int(b * SR); f = int(.25 * SR); gate_[i:j] = .12; gate_[i:i + f] = np.linspace(1, .12, f); gate_[j - f:j] = np.linspace(.12, 1, f)
mus *= gate_; amb *= .6 + .4 * gate_
def verb(x, sec, seed):
    r = np.random.default_rng(seed); n = int(sec * SR); ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR / (sec / 5)); ir /= np.sqrt((ir ** 2).sum())
    return __import__("scipy.signal", fromlist=["fftconvolve"]).fftconvolve(x, ir)[:N]
d12 = int(.012 * SR); mR = np.concatenate([np.zeros(d12), mus[:-d12]])
L = mus + sfx + amb + verb(mus, 2.2, 1) * .3 + verb(sfx, 2.2, 2) * .3
R = mR + sfx + amb + verb(mus, 2.2, 3) * .3 + verb(sfx, 2.2, 4) * .3
fade = np.ones(N); fade[-int(1.2 * SR):] = np.linspace(1, 0, int(1.2 * SR)); mix = np.stack([L * fade, R * fade], 1); mix /= np.abs(mix).max() / .89
from scipy.io import wavfile
out = sys.argv[1] if len(sys.argv) > 1 else "mix_sml.wav"; wavfile.write(out, SR, (mix * 32767).astype(np.int16)); print("ok", out)
