"""Etapa 6: áudio 100% sintetizado (original): musica.wav, sfx.wav, ambiente.wav, mix.wav + marcadores.csv."""
import os, numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR, DUR = 48000, 50.0
OUT = os.path.dirname(os.path.abspath(__file__)); N = int(SR * DUR); rng = np.random.default_rng(1)
mus, sfx, amb = np.zeros(N), np.zeros(N), np.zeros(N); MARK = []
def T(d): return np.arange(int(SR * d)) / SR
def filt(x, kind, f): return sosfilt(butter(2, f, kind, fs=SR, output="sos"), x)
def add(tr, t, sig, g=1.0, label=None):
    i = int(t * SR); j = min(N, i + len(sig)); tr[i:j] += sig[: j - i] * g
    if label: MARK.append((round(t, 2), label))
def env(d, a=.005, r=.3): t = T(d); return np.minimum(1, t / a) * np.exp(-t / r)
def noise(d): return rng.uniform(-1, 1, int(SR * d))
# ---- sons ----
def hit(d=1.0, f0=60): t = T(d); f = f0 * np.exp(-t * 1.5); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, .002, .35) + filt(noise(d), "lowpass", 300) * env(d, .002, .08) * .6
def zap(): d = .09; t = T(d); return (np.sign(np.sin(2 * np.pi * 120 * t)) * .4 + filt(noise(d), "highpass", 2000)) * env(d, .001, .04)
def static(d=.2): x = filt(noise(d), "bandpass", [900, 6000]); gate = (np.sin(2 * np.pi * 23 * T(d)) > -.3); return x * gate * np.minimum(1, T(d) / .005) * .8
def whoosh(d=.45, up=False):
    x = noise(d); k = T(d) / d; e = np.sin(np.pi * k) ** 2
    lo, hi = filt(x, "bandpass", [300, 1200]), filt(x, "bandpass", [1500, 5000])
    m = k if up else 1 - abs(2 * k - 1); return (lo * (1 - m) + hi * m) * e * .9
def thud(): d = .3; t = T(d); return np.sin(2 * np.pi * 85 * t * np.exp(-t * 3)) * env(d, .002, .07) + filt(noise(d), "lowpass", 900) * env(d, .001, .02) * .5
def boom(): return hit(1.6, 55) * 1.2 + filt(noise(1.6), "lowpass", 500) * env(1.6, .002, .45) * .8
def chime(f): d = 1.6; t = T(d); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.01 * t)) * env(d, .002, .5) * .5
def ping(): return chime(1760) * .7
def rustle(d=.8): x = filt(noise(d), "bandpass", [2500, 8000]); g = (rng.uniform(size=len(x)) < .02).astype(float); return filt(g, "lowpass", 600) * 30 * x * np.exp(-T(d) / .4) * .4
def rumble(d): return filt(noise(d), "lowpass", 140) * (T(d) / d) ** 2 * 2.2
def screech(d):
    t = T(d); f = 500 + 1400 * (t / d) ** .7; ph = 2 * np.pi * np.cumsum(f) / SR
    x = (ph / np.pi % 2 - 1) * (.6 + .4 * np.sin(2 * np.pi * 31 * t)) + filt(noise(d), "bandpass", [1000, 7000]) * .6
    return np.tanh(x * 3) * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .15) * .5
def crash(d):
    t = T(d); x = np.sign(np.sin(2 * np.pi * 60 * t)) * .3 + filt(noise(d), "bandpass", [400, 4000]) * .7
    return x * (np.sin(2 * np.pi * 14 * t) > 0) * np.minimum(1, (d - t) / .05)
def mbox(f, d=.5): t = T(d); return (np.sin(2 * np.pi * f * t) + .25 * np.sin(2 * np.pi * f * 3 * t)) * env(d, .001, .18) * .35
MEL = [659, 784, 1047, 988, 784, 659, 587, 784, 523, 659, 784, 698, 659, 587, 523, 494]  # melodia original
# ---- MÚSICA ----
t = T(39.5); dr = (np.sin(2 * np.pi * 55 * t) + .6 * np.sin(2 * np.pi * 82.4 * t) + .3 * filt(((t * 55.4) % 1 * 2 - 1), "lowpass", 400))
add(mus, 0, dr * np.minimum(1, t / 1.5) * (.18 + .3 * (t / 39.5) ** 1.5) * np.minimum(1, (39.5 - t) / .05))
tt, i = 2.5, 0
while tt < 8.5:  # caixa de música desacelerando até parar
    k = (tt - 2.5) / 6; add(mus, tt, mbox(MEL[i % 16] * (1 - .06 * k ** 3)), .9 - .4 * k); tt += .22 + .35 * k ** 2; i += 1
MARK.append((8.5, "caixa de música para"))
bt = 14.5
while bt < 37.3:  # batida de coração que acelera
    add(mus, bt, hit(.4, 48), .55); add(mus, bt + .18, hit(.3, 44), .35); bt += .75 if bt < 30 else .5
add(mus, 39.5, sum(np.sin(2 * np.pi * f * T(1.4)) for f in (261.6, 329.6, 392, 523.3)) * env(1.4, .01, .6) * .3, label="vitória")
for j, b in enumerate(np.arange(40.0, 49.8, .25)):  # música da dança (mais baixa: sob a narração)
    add(mus, b, mbox(MEL[j % 16] * 1.0, .3), .7)
    if j % 2 == 0: add(mus, b, hit(.25, 70), .45)
    else: add(mus, b, filt(noise(.05), "highpass", 6000) * env(.05, .001, .015), .25)
# ---- TRILHA CHIPTUNE ORIGINAL (alterna por cena) ----
def sq(f, d, duty=.5, a=.004, r=.12):
    t = T(d); return np.where((t * f) % 1 < duty, 1., -1.) * env(d, a, r)
def tri(f, d, r=.25): t = T(d); return (2 * np.abs(2 * ((t * f) % 1) - 1) - 1) * env(d, .003, r)
def hat(o=.03): return filt(noise(o), "highpass", 7000) * env(o, .0005, .01)
def snare(): return filt(noise(.15), "bandpass", [1500, 6000]) * env(.15, .001, .05) + tri(180, .15, .04) * .5
NT = lambda n: 440 * 2 ** ((n - 69) / 12)
# seções: (início, fim, bpm, baixo (notas MIDI por compasso), acordes arpejo, padrão bateria, volume)
SEC = [(2.5, 14.5, 90, [45, 45, 41, 43], [(57, 60, 64), (57, 60, 64), (53, 57, 60), (55, 59, 62)], "leve", .5),   # mistério (Lá menor)
       (14.5, 28.5, 128, [40, 40, 43, 38], [(52, 55, 59), (52, 55, 59), (55, 59, 62), (50, 54, 57)], "pulso", .6),   # tensão (Mi menor)
       (28.5, 37.5, 150, [41, 42, 43, 44], [(53, 56, 60), (54, 57, 61), (55, 58, 62), (56, 59, 63)], "forte", .7),   # clímax subindo
       (39.6, 44.0, 120, [48, 45, 41, 43], [(60, 64, 67), (57, 60, 64), (53, 57, 60), (55, 59, 62)], "festa", .5)]   # vitória (Dó maior)
chip = np.zeros(N)
for a, b, bpm, bass, chords, kit, vol in SEC:
    st = 60 / bpm / 4; i = 0; tt = a
    while tt < b - .05:
        bar = (i // 16) % 4; step = i % 16
        if step % 4 == 0 or (kit != "leve" and step % 2 == 0): add(chip, tt, tri(NT(bass[bar]), st * 2), .55 * vol)
        ch = chords[bar]; arp = ch[step % 3] + (12 if kit in ("forte", "festa") and step % 6 >= 3 else 0)
        if kit != "leve" or step % 2 == 0: add(chip, tt, sq(NT(arp + 12), st * .9, .25, r=.05), .12 * vol)
        if kit == "leve":
            if step == 0: add(chip, tt, hit(.3, 55), .25)
        else:
            if step % 4 == 0: add(chip, tt, hit(.25, 60), .5 * vol)
            if step in (4, 12) and kit != "pulso": add(chip, tt, snare(), .35 * vol)
            if step % 2 == 1 or kit == "forte": add(chip, tt, hat(), .3 * vol)
        if kit == "festa" and step in (0, 3, 6, 10, 12) and bar % 2 == 0: add(chip, tt, sq(NT(ch[0] + 24 - (step % 5)), st * 1.8, .5, r=.15), .1)  # melodia
        tt += st; i += 1
fade = np.ones(N)
for a, b, *_ in SEC:  # transições suaves entre seções
    k = int(.3 * SR); ia, ib = int(a * SR), min(N, int(b * SR)); fade[ia:ia + k] *= np.linspace(0, 1, k); fade[ib - k:ib] *= np.linspace(1, 0, k)
mus += chip * fade * .8
# ---- EFEITOS ----
for z in (.35, 1.7, 1.85, 3.2, 4.9, 6.1, 16.35, 17.35, 23.5, 24.7): add(sfx, z, zap(), .5)
add(sfx, .35, static(.15), .5); add(sfx, .5, hit(1.2, 50), .9, "gancho: QUEM VENCE?")
for s_ in (5.1, 5.8): add(sfx, s_, static(.25), .8, "IT'S ME"); add(sfx, s_, hit(.6, 70), .4)
add(sfx, 7.5, ping(), .6, "olhos do GF acendem")
for k in np.arange(8.5, 8.9, .08): add(sfx, k, thud(), .5)
add(sfx, 8.9, boom(), .9, "caixa explode: Puppet sai"); add(sfx, 8.9, whoosh(.5, True), .8); add(sfx, 8.95, rustle(), .8)
add(sfx, 10.6, whoosh(1.6), .25); add(sfx, 13.5, ping(), .5, "olhos da Puppet")
for a in (14.9, 15.9, 16.9):
    add(sfx, a, whoosh(), .7, "Puppet lança presente"); add(sfx, a + .35, static(.2), .7, "GF teleporta"); add(sfx, a + .45, thud(), .6)
add(sfx, 17.5, static(.3), .6, "cópias falsas"); add(sfx, 20.1, static(.3), .5, "cópias somem")
for k in range(5): add(sfx, 22.8 + k * .45, static(.1), .7, "IT'S ME" if k == 0 else None)
add(sfx, 25.5, rumble(3.0), .9, "cabeça gigante avança"); add(sfx, 27.0, thud(), .8, "escudo de caixa")
add(sfx, 28.5, boom(), 1.0, "impacto: caixa explode"); add(sfx, 28.55, rustle(1.0), .9)
for k, f in enumerate((880, 1047, 1319, 1568)): add(sfx, 30.5 + k * .2, chime(f), .7, "máscaras (Give Life)" if k == 0 else None)
for k in range(4): add(sfx, 33.5 + k * .3, whoosh(.35), .6)
for a in (33.95, 34.65): add(sfx, a, static(.2), .7)
add(sfx, 35.5, screech(1.8), .9, "SUSTO do GF"); add(sfx, 35.5, boom(), .7)
for k in np.arange(35.9, 37.4, .17): add(sfx, k, zap(), .35)
add(sfx, 37.5, crash(1.8), .7, "o jogo trava (crash)")
# ---- CAMADAS EXTRAS (preenchem os vazios) ----
def riser(d): t = T(d); f = 200 + 1800 * (t / d) ** 2; return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .3 + filt(noise(d), "highpass", 1500) * .5) * (t / d) ** 2.5
def revnoise(d): return filt(noise(d), "bandpass", [800, 8000]) * (T(d) / d) ** 3
def click(): return filt(noise(.02), "highpass", 3000) * env(.02, .0005, .004)
def servo(d=.25): t = T(d); f = 300 + 500 * np.sin(np.pi * t / d); return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .15 * np.sin(np.pi * t / d)
def creak(d=.7): t = T(d); f = 90 + 40 * np.sin(2 * np.pi * 1.3 * t); return filt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), "bandpass", [200, 1500]) * np.sin(np.pi * t / d) * .3
def shimmer(d): t = T(d); return sum(np.sin(2 * np.pi * f * t + f) for f in (1318, 1976, 2637)) * (.5 + .5 * np.sin(2 * np.pi * .7 * t)) * np.minimum(1, t / .8) * np.minimum(1, (d - t) / .8) * .04
for k in np.arange(2.5, 8.4, .11): add(sfx, k, click(), .35)  # catraca da corda
for c_ in (3.6, 12.2, 18.6, 21.4): add(sfx, c_, creak(), .5)
add(sfx, 7.9, revnoise(1.0), .6, "sucção antes da caixa explodir"); add(sfx, 26.5, riser(2.0), .5, "subida até o impacto")
add(sfx, 33.6, riser(1.9), .5, "subida até o susto"); add(sfx, 39.3, revnoise(.2), .5)
add(sfx, 9.4, shimmer(28.0), 1.0, "brilho da Puppet flutuando")
for k in np.arange(10.6, 13.0, .9): add(sfx, k, whoosh(.6), .2)
for k in (12.0, 12.15, 17.9, 18.4, 19.0, 19.6, 25.0, 29.2, 32.6, 34.2): add(sfx, k, servo(), .6)
for k in np.arange(15.1, 17.6, .37): add(sfx, k, static(.06), .35)  # cópias falsas chiando
for k in np.arange(17.8, 20.0, .6): add(sfx, k, ping() * .3, .3)
for k in np.arange(28.6, 30.4, .45): add(sfx, k, chime(2093) * .3, .35)
for k in np.arange(40.0, 49.8, 1.0): add(sfx, k, servo(.2), .3)  # passos de dança
for k in np.arange(42.0, 49.8, 2.0): add(sfx, k, zap(), .2)  # luzes do palco piscando
# ---- extras da versão universal ----
def pop(f=880): d = .18; t = T(d); return np.sin(2 * np.pi * (f + 600 * np.exp(-t * 30)) * t) * env(d, .002, .05)
add(sfx, .8, pop(660), .7); add(sfx, .8, hit(1.0, 45), .6)                   # "?" do gancho
for c in (2.5, 14.5, 22.5, 39.5): add(sfx, c - .14, whoosh(.3, True), .5)   # íris
for z in (8.9, 28.5, 35.5): add(sfx, z, hit(.8, 40), .8)                     # zoom de impacto
add(sfx, 9.0, pop(1200), .6)                                                  # "!" da Puppet
for k in np.arange(19.7, 22.5, 1.0): add(sfx, k, pop(520), .35)              # "?" procurando
add(sfx, 25.7, pop(1400), .5); add(sfx, 25.85, pop(1400), .5)                # "!!"
for k, f in enumerate((1047, 1319, 1568, 2093)): add(sfx, 39.6 + k * .09, chime(f), .5)  # coroa
add(sfx, 39.9, rustle(1.5), .5)                                               # confete
add(sfx, 44.0, boom(), .7); add(sfx, 44.0, revnoise(.01), 0); add(mus, 44.0, sq(NT(45), 3.0, .5, .01, 1.2) * .25, 1.0)  # mistério final
for k in (44.4, 44.9): add(sfx, k, pop(500), .5)
for k in np.arange(44.2, 46.9, .33): add(sfx, k, zap(), .15)
for k in np.arange(47.05, 47.6, .15): add(sfx, k, thud(), .3)   # passos
add(sfx, 47.9, click(), 1.0); add(sfx, 47.9, pop(1500), .8)       # like
add(sfx, 48.0, static(.2), .5)                                     # teleporte
add(sfx, 48.9, click(), 1.0); add(sfx, 48.9, pop(1700), .8)       # inscrever
for k in range(3): add(sfx, 48.95 + k * .12, chime(2637), .5)      # sino
# ---- AMBIENTE ----
t = T(DUR); hum = (np.sin(2 * np.pi * 120 * t) + .3 * np.sin(2 * np.pi * 240 * t)) * .15 + filt(noise(DUR), "lowpass", 250) * .5
hum[int(37.5 * SR):int(39.6 * SR)] = 0; add(amb, 0, hum * np.minimum(1, t / .5))
for k in np.arange(1.0, 46.0, 3.7): add(amb, k, filt(noise(.4), "bandpass", [3000, 6000]) * env(.4, .05, .15), .25)  # fluorescente estalando
add(amb, 0, filt(noise(DUR), "bandpass", [80, 200]) * .6 * (1 + .5 * np.sin(2 * np.pi * .1 * t)))  # ar-condicionado
# ---- janelas de narração ----
NARR = []; voz = np.zeros(N)
duck = np.ones(N)
for a, b, _ in NARR: duck[int((a - .15) * SR):int((b + .25) * SR)] = 0
from scipy.signal import fftconvolve
duck = filt(duck, "lowpass", 6)  # abaixa e volta suave, sem "pulo"
dm, ds = .55 + .45 * duck, .75 + .25 * duck
def verb(x, sec, seed):  # reverb de salão sintética (L/R diferentes = estéreo)
    g = np.random.default_rng(seed); n = int(sec * SR); ir = g.standard_normal(n) * np.exp(-np.arange(n) / SR / (sec / 5)); ir /= np.sqrt((ir ** 2).sum()); return fftconvolve(x, ir)[:N]
d12 = int(.012 * SR)
musL, musR = mus * 1.0, np.concatenate([np.zeros(d12), mus[:-d12]]) * 1.0  # trilha mais larga (efeito Haas)
L = musL * dm + sfx * .9 * ds + (verb(mus, 1.2, 1) * .25 + verb(sfx, 1.6, 2) * .35) * dm + amb * .25 + voz * 1.1
R = musR * dm + sfx * .9 * ds + (verb(mus, 1.2, 3) * .25 + verb(sfx, 1.6, 4) * .35) * dm + amb * .25 + voz * 1.1
mix = np.stack([L, R], 1)
def save(name, x, peak=None):
    p = peak or (np.abs(x).max() + 1e-9); y = np.clip(x / p * .89, -1, 1); y = y if y.ndim == 2 else np.stack([y, y], 1)
    wavfile.write(os.path.join(OUT, name), SR, (y * 32767).astype(np.int16)); return p
pk = np.abs(mix).max()
for nm, x in (("musica.wav", mus), ("sfx.wav", sfx * .9), ("ambiente.wav", amb * .25), ("mix.wav", mix)): save(nm, x, pk)
with open(os.path.join(OUT, "marcadores.csv"), "w") as f:
    f.write("inicio_s,fim_s,tipo,descricao\n")
    for a, b, d in NARR: f.write(f"{a},{b},NARRACAO,{d}\n")
    for a, d in sorted(MARK): f.write(f"{a},,evento,{d}\n")
print("ok", len(MARK))
