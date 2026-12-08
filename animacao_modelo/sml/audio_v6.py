"""SML v6 áudio original (procedural), sincronizado com v6_sml.py (HPEV, FX, transformações, passos)."""
import os, sys, math
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "rox")); sys.path.insert(0, H)
import alib as AL
from alib import T, F, nz, env, S, hit, metal, clank, step_h, whoosh, zap, crackle, servo, creak, engine, scrape, chime, riser, tri, sq, brass, slide, tape, bangd, doorslam, subdrop, pad, heart, rope, thud, static, pop, NT
import v6_sml as V
from scipy.signal import fftconvolve
from scipy.io import wavfile
DUR = V.DUR; SR = AL.SR; AL.DUR = DUR; AL.N = N = int(SR * DUR); AL.mus = mus = np.zeros(N); AL.sfx = sfx = np.zeros(N)
def A(t, s, v=1.): AL.add(sfx, t, s, v)
def M(t, s, v=1.): AL.add(mus, t, s, v)
rng = np.random.default_rng(8); t_ = np.arange(N) / SR
amb = F(nz(DUR), "lowpass", 140) * .45 + np.sin(2 * np.pi * 41 * t_) * .1 + F(nz(DUR), "bandpass", [300, 1200]) * .04
amb[:int(7.6 * SR)] *= .3; amb[int(85.5 * SR):] *= .2

def drums(a, b, bpm, v=.45, pat="x..x..x.x...x...", snare="....x.......x..."):
    st = 60 / bpm / 4
    for i, x in enumerate(np.arange(a, b, st)):
        if pat[i % 16] == "x": M(x, S(hit(.35, 55), tri(NT(28), .2, .12) * .4), v)
        if snare[i % 16] == "x": M(x, S(F(nz(.2), "bandpass", [900, 5000]) * env(.2, .001, .06), hit(.15, 180) * .4), v * .8)
        if i % 2 == 1: M(x, F(nz(.03), "highpass", 7000) * env(.03, .0005, .01), v * .35)
def bass(a, b, bpm, notes, v=.35):
    st = 60 / bpm / 2
    for i, x in enumerate(np.arange(a, b, st)): M(x, F(sq(NT(notes[(i // 2) % len(notes)]), st * .9, .1), "lowpass", 700), v)
def stab(t0, notes, v=.25): M(t0, F(sum(sq(NT(n), .35, .15) for n in notes), "lowpass", 2200) * .4, v)
def musicbox(a, notes, step=.42, v=.18):
    for i, n in enumerate(notes): A(a + i * step, chime(NT(n), 1.3), v)

rv = np.random.default_rng(21)
def claw(): return S(F(nz(.25), "bandpass", [2500, 7000]) * env(.25, .001, .06) * 1.2, slide(.18, 2600, 900) * .35)  # garra (Mimic)
def whip(): return S(F(nz(.12), "highpass", 2500) * env(.12, .0005, .02) * 1.6, slide(.4, 1800, 300) * .3, chime(NT(73), .6) * .5, chime(NT(74), .6) * .5)  # braço-chicote + dissonância (Puppet)
def wirezap(): return S(zap(.25), F(nz(.3), "bandpass", [1200, 4000]) * env(.3, .002, .08), servo(.2, 1500, 600))  # fio elétrico (Ennard)
def heavy(): return S(bangd() * 1.2, metal(.9, 140), hit(.8, 38))  # metal pesado (Springtrap / Lefty)
ATK = {14.0: claw, 14.1: heavy, 20.8: claw, 22.6: wirezap, 26.5: claw, 32.4: heavy, 37.8: heavy, 54.8: whip, 55.7: whip, 57.5: whip, 63.5: wirezap, 66.3: claw, 67.0: wirezap, 67.6: wirezap, 68.6: wirezap, 74.6: wirezap, 77.2: heavy}
def arp(a, b, bpm, notes, v=.12):  # arpejo de sintetizador
    st = 60 / bpm / 4
    for i, x in enumerate(np.arange(a, b, st)): M(x, F(sq(NT(notes[i % len(notes)]), st * .8, .05), "lowpass", 3000), v)
def puppet_theme(a, b, v=.22):  # tema original da Puppet: caixinha em menor sobre o ritmo
    mel = [69, 72, 76, 75, 72, 69, 68, 71, 74, 72, 68, 64]
    for i, x in enumerate(np.arange(a, b, .3)): A(x, chime(NT(mel[i % len(mel)] + 12), .7), v)
# GANCHO e volta no tempo
# gancho: 4 golpes, cada um com timbre próprio, sobre um riser
A(0, riser(2.0), .45)
for i, snd in enumerate((lambda: claw(), lambda: whip(), lambda: wirezap(), lambda: S(doorslam() * 1.5, metal(1.5, 170), hit(1.2, 34)))):
    A(i * .5, S(snd(), hit(.4, 50 + i * 12)), 1.); A(i * .5, F(nz(.08), "highpass", 3000) * env(.08, .001, .02), .5)
M(0, sub := subdrop(2.0), .6)
A(2.0, S(tape(1.0)[::-1], static(1.0) * .5, slide(1.0, 1800, 120) * .4), .8)
# CARTÃO VS
for i, x in enumerate((3.1, 3.25, 3.4, 3.55)): A(x, whoosh(.35), .5); A(x + .3, hit(.3, 70 + i * 10), .5)
A(4.1, S(bangd() * 1.4, metal(1.2, 220), subdrop(1.2), F(nz(.4), "highpass", 1500) * env(.4, .001, .1)), 1.1)
drums(4.1, 7.3, 128, .45); bass(4.1, 7.3, 128, [33, 33, 36, 31]); [stab(4.1 + i * 60 / 128 * 2, [57, 60, 63]) for i in range(6)]
# DISFARCE: valsa de caixinha "fofa" e torta
for i, n in enumerate([76, 79, 83, 81, 79, 76, 78, 74, 76, 79, 83, 86, 84, 83]): A(7.7 + i * .38, chime(NT(n), .9), .2)
pad(7.6, 13.0, [52, 55, 58], .22); A(11.15, S(static(.25), zap(.2)), .55)  # o disfarce falha diante do público
A(12.4, servo(.6, 300, 500), .2); A(13.0, S(whoosh(.4), riser(.45)), .5)
# LUTA (rodada 1)
M(13.45, S(bangd(), subdrop(.8)), .8)
drums(13.6, 29.6, 134, .42); bass(13.6, 29.6, 134, [33, 33, 34, 31]); pad(14, 29.6, [45, 46, 52], .25)
for x in np.arange(13.6, 29.6, 60 / 134 * 8): stab(x, [57, 58, 64], .18)
arp(17.4, 22.6, 134, [57, 60, 64, 67, 64, 60]); arp(23.0, 29.4, 134, [57, 61, 64, 68, 64, 61], .14)  # Chica -> Foxy: o arpejo muda junto
# RODADA 2 (pesada)
drums(29.8, 41.6, 104, .48, "x.....x...x.....", "........x......."); [A(x, metal(.4, 180 + 40 * (i % 3)), .25) for i, x in enumerate(np.arange(29.8, 41.6, 60 / 104 * 2))]; bass(29.8, 41.6, 104, [31, 31, 30, 34]); pad(30, 41.6, [43, 46, 49], .25)
# RECONHECIMENTO: quase silêncio + caixinha de música da Puppet
musicbox(43.0, [81, 84, 80, 77, 79, 76, 77, 72], .55, .2); heart(43.5, 49.8, 64, .45); pad(43, 50, [44, 45, 51], .28)
A(45.6, subdrop(1.6), .6); A(46.6, S(slide(.5, 1600, 400) * .3, static(.3) * .4), .5); A(47.6, S(zap(.2), static(.4) * .6), .6)
# A PUPPET SAI
A(50.0, S(creak(2.2), servo(2.2, 120, 400), riser(2.2)), .6); A(52.2, S(whoosh(.6), slide(.6, 300, 1400) * .4), .6)
M(52.9, S(bangd() * 1.3, subdrop(1.2), brass(NT(38), 1.2), brass(NT(45), 1.2)), .9)
drums(53.0, 61.0, 146, .46, "x.x...x.x.x...x.", "....x.......x..x"); bass(53.0, 61.0, 146, [38, 38, 37, 41]); pad(53, 61, [50, 53, 56, 57], .26)
for x in np.arange(53.0, 61.0, 60 / 146 * 4): stab(x, [62, 65, 68], .16)
puppet_theme(53.0, 61.0); puppet_theme(72.0, 76.3, .16)
A(60.5, S(hit(.4, 120), slide(.3, 900, 1800) * .3), .5)
# RESGATE DO MIMIC
drums(61.8, 71.6, 140, .42); arp(61.8, 63.6, 140, [57, 57, 64, 57], .12); arp(64.0, 71.6, 140, [45, 52, 57, 58], .13); bass(61.8, 71.6, 140, [33, 36, 34, 31]); pad(62, 71.6, [45, 48, 51], .25)
A(61.3, S(static(.6), zap(.3)), .5); A(63.45, S(static(.6), zap(.3)), .5); A(22.7, S(static(.6), zap(.3)), .5)  # transformações
# JAULA
pad(72, 77, [31, 37, 38], .32); heart(72.5, 76.4, 120, .45); A(73.5, creak(1.0), .4)
A(77.3, subdrop(2.0), .6); pad(77.4, 84, [31, 34, 38], .3); A(79.8, S(subdrop(1.6), creak(1.4) * .5), .6)
# VITÓRIA sombria
for i, m in enumerate((38, 41, 45, 50)): M(84.0 + i * .2, brass(NT(m), 1.4), .45)
A(84.0, S(chime(NT(69), 1.4), chime(NT(72), 1.4)), .3); A(85.3, S(zap(.15), static(.1)), .5)
# FINAL (like / inscrever)
for i, n in enumerate([72, 76, 79, 84, 79, 76, 72, 74, 77, 81, 86, 81]): A(85.6 + i * .36, chime(NT(n), .6), .2)
A(86.7, S(pop(1500), hit(.2, 120)), .9); A(87.9, S(pop(1700), hit(.2, 120)), .9); [A(x, chime(NT(96), .1), .2) for x in np.arange(88.0, 88.8, .09)]

# GOLPES (HPEV) e FX
for te, w, dmg in V.HPEV:
    A(te, S(ATK.get(te, heavy)(), hit(.5, 40 + dmg)), .75 + dmg / 80); A(te - .22, F(whoosh(.25 + rv.uniform(0, .15)), "bandpass", [400 + rv.uniform(0, 600), 4000]), .45)
for te, k, x, y in V.FX:
    if k == "land": A(te, S(thud(), metal(.5, 200 + rv.uniform(0, 250)) * .5), .7 + rv.uniform(0, .2))
    if k == "slam": A(te, S(thud() * 1.3, hit(1.0, 40), metal(.8, 200)), 1.)
    if k == "block": A(te, S(clank(), metal(.6, 900)), .9)
    if k == "miss": A(te, S(zap(.2), crackle(.6)), .55)
    if k == "whiff": A(te - .1, whoosh(.35), .7)
    if k == "grab": A(te - .3, S(whoosh(.3), servo(.3, 600, 1300)), .45); A(te, S(rope(.3), zap(.12)), .6)
    if k == "trip": A(te, S(scrape(.8), thud(), rope(.3)), .8)
    if k == "glitchfx": A(te, S(static(.5), zap(.25)), .6)
    if k == "snap": A(te, S(zap(.2), crackle(.5), metal(.3, 1400)), .6)
    if k == "lever": A(te - .6, creak(.6), .5); A(te, clank(), .9)
    if k == "clang": A(te, S(doorslam() * 1.5, metal(1.8, 170), hit(1.5, 34), subdrop(1.4)), 1.25)
    if k == "bars": A(te, S(metal(.6, 260), clank()), .7)
for x in (14.2, 17.4, 18.5, 19.5, 21.0, 63.0, 65.0, 66.6, 74.0): A(x, S(whoosh(.3), servo(.3, 400, 1100)), .35)  # fios
A(34.0, S(creak(.9), metal(.4, 500)), .4); A(36.0, S(metal(.3, 700), metal(.3, 900)), .3)  # Springtrap no duto
A(35.6, S(metal(.25, 600), metal(.25, 800)), .25); A(37.0, S(metal(.4, 400), whoosh(.3)), .5)
A(19.35, whoosh(.4), .5); A(21.6, S(whoosh(.6), slide(.5, 600, 200) * .3), .6)  # pulo e arremesso
for x in (8.0, 9.6, 24.2, 25.0, 25.6): A(x, F(nz(.4), "bandpass", [600, 2400]) * env(.4, .01, .2), .25)  # patins/corrida

# PASSOS: amostra a cena e soa quando o passo troca de lado
last = {}
for i in range(int(7.6 * 24), int(85.5 * 24)):
    t = i / 24
    try: act = V.scene(t)[0]
    except Exception: continue
    for a in act:
        w = a["w"]; st = a["kw"].get("step", 0) if isinstance(a["kw"].get("step", 0), (int, float)) else 0; sg = (st > .3) - (st < -.3)
        if sg and last.get(w) not in (None, sg) and a["y"] > -20:
            if w == "A": A(t, S(step_h(), creak(.25) * .15), .45)
            elif w in ("C", "Y"): A(t, F(hit(.25, 50), "lowpass", 300), .3)
            elif w == "D": A(t, S(metal(.08, 1100) * .5, servo(.12, 500, 800) * .6), .35)
            elif w in ("X", "M"): A(t, S(metal(.06, 1600) * .5, F(nz(.04), "highpass", 3000) * env(.04, .001, .01)), .35)
        if sg: last[w] = sg

# MIX
gate_ = np.ones(N)
for a, b in ((43.0, 47.6), (77.4, 79.6)):
    i, j = int(a * SR), int(b * SR); f = int(.3 * SR); gate_[i:j] = .25; gate_[i:i + f] = np.linspace(1, .25, f); gate_[j - f:j] = np.linspace(.25, 1, f)
mus *= gate_
def verb(x, sec, seed):
    r = np.random.default_rng(seed); n = int(sec * SR); ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR / (sec / 5)); ir /= np.sqrt((ir ** 2).sum()); return fftconvolve(x, ir)[:N]
sfx = np.tanh(sfx * 1.2) / 1.2  # segura os picos dos impactos para o resto não sumir
d12 = int(.012 * SR); mR = np.concatenate([np.zeros(d12), mus[:-d12]])
L = mus + sfx + amb + verb(mus, 1.8, 1) * .25 + verb(sfx, 1.8, 2) * .25
R = mR + sfx + amb + verb(mus, 1.8, 3) * .25 + verb(sfx, 1.8, 4) * .25
fade = np.ones(N); fade[-int(1.0 * SR):] = np.linspace(1, 0, int(1.0 * SR)); mix = np.stack([L * fade, R * fade], 1); mix /= np.abs(mix).max() / .89
out = sys.argv[1] if len(sys.argv) > 1 else "mix_v6.wav"; wavfile.write(out, SR, (mix * 32767).astype(np.int16)); print("ok", out)
