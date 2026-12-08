"""v9: trilha 4 (Chiptune Crush) escolhida pelo canal, adaptada às cenas. Áudio original procedural da Operação Cupido (comédia romântica), sincronizado com cup.py. Golpe sonoro no 1º milésimo."""
import os, sys, math
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..", "rox"), H]
import alib as AL
from alib import T, F, nz, env, S, hit, metal, chime, pop, whoosh, slide, riser, tri, sq, pad, heart, static, tape, brass, NT, thud, clank, servo, creak
import cup_v9 as V
from scipy.signal import fftconvolve
from scipy.io import wavfile
SR = AL.SR; DUR = V.DUR; AL.DUR = DUR; AL.N = N = int(SR * DUR); AL.mus = mus = np.zeros(N); AL.sfx = sfx = np.zeros(N)
def A(t, s, v=1.): AL.add(sfx, t, s, v)
def M(t, s, v=1.): AL.add(mus, t, s, v)
O = V.T0; rv = np.random.default_rng(5)
def pluck(f, d=.8):  # violão/guitarra (Karplus-Strong)
    n = int(SR * d); p = max(2, int(SR / f)); buf = rv.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n): out[i] = buf[i % p]; buf[i % p] = .5 * (buf[i % p] + buf[(i + 1) % p]) * .997
    body = F(out, "bandpass", [90, 4500]); return (body + .35 * F(out, "bandpass", [180, 260])) * .6 * np.minimum(1, T(d) / .002)
def gmel(a, b, prog, mel, bpm=96, v=.32, seed=0):  # violão dedilhado: arpejo nos graves + melodia aguda cantada
    st = 60 / bpm / 2; pat = (0, 2, 1, 3, 2, 1, 3, 2)
    for i, x in enumerate(np.arange(a, b, st)):
        ch = prog[(i // 8) % len(prog)]; M(x, pluck(NT(ch[pat[i % 8] % len(ch)] - 12), 1.2), v * .55)
        m = mel[i % len(mel)]
        if m: M(x + .004, pluck(NT(m), 1.4), v)
def strum(t, notes, v=.25, d=.9):
    for i, n in enumerate(notes): M(t + i * .012, pluck(NT(n), d), v)
_ks = wavfile.read(os.path.join(H, "sons", "beijo.mp3.wav"))[1].astype(float) / 32768 if os.path.exists(os.path.join(H, "sons", "beijo.mp3.wav")) else None
def ksamp(a, b):  # trechos do som de beijo enviado pelo canal (sons/beijo.mp3)
    x = _ks[int(a * SR):int(b * SR)].mean(axis=1); i0 = int(np.argmax(np.abs(x) > .05)); x = x[i0:]; x[-int(.01 * SR):] *= np.linspace(1, 0, int(.01 * SR)); return x / np.abs(x).max()
def smooch0(): t = T(.35); return S(F(nz(.35), "bandpass", [400, 2500]) * env(.35, .002, .06), np.sin(2 * np.pi * np.cumsum(900 - 700 * t / .35) / SR) * env(.35, .001, .05) * .6, pop(1400))
def wah(t0, v=.4):  # trombone triste
    for i, n in enumerate((55, 54, 53)): M(t0 + i * .4, F(brass(NT(n), .45), "lowpass", 1200), v)
    t = T(1.0); M(t0 + 1.2, F(brass(NT(52), 1.0), "lowpass", 1200) * (1 + .3 * np.sin(2 * np.pi * 6 * t)), v)
def boing(): return slide(.5, 180, 700) * (1 + np.sin(2 * np.pi * 18 * T(.5))) * .5
def drums(a, b, bpm, v=.35, pat="x...x...x...x...", sn="....x.......x..."):
    st = 60 / bpm / 4
    for i, x in enumerate(np.arange(a, b, st)):
        if pat[i % 16] == "x": M(x, hit(.25, 60), v)
        if sn[i % 16] == "x": M(x, F(nz(.15), "bandpass", [1000, 5000]) * env(.15, .001, .05), v * .7)
        if i % 2: M(x, F(nz(.03), "highpass", 7000) * env(.03, .0005, .01), v * .3)
def chords(a, b, bpm, prog, v=.22):
    bar = 60 / bpm * 4
    for i, x in enumerate(np.arange(a, b, bar / 2)): strum(x, prog[(i // 2) % len(prog)], v)
def bassl(a, b, bpm, notes, v=.3):
    st = 60 / bpm
    for i, x in enumerate(np.arange(a, b, st)): M(x, F(tri(NT(notes[i % len(notes)]), st * .9, .2), "lowpass", 800), v)
def mel(a, notes, st, v=.2):
    for i, n in enumerate(notes):
        if n: M(a + i * st, chime(NT(n), .5), v)
CMAJ = [[60, 64, 67, 72], [57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67]]
KISS1, KISS2, KISSL = ksamp(.55, .9), ksamp(2.0, 2.4), ksamp(3.2, 4.1)
smooch = lambda: KISS1
# GANCHO: beijo no 1º milésimo (som de beijo do canal)
KB = np.zeros(N)  # trilha só do beijo enviado (sem limitador, por cima de tudo)
def KS(t, x, v=1.): AL.add(KB, t, x, v)
FULLK = ksamp(.55, 4.1)  # o efeito completo: estalo, estalo, beijo longo
KSN = ksamp(2.0, 3.0); KSN = np.tanh(KSN * 2.5) / np.tanh(2.5)  # o beijo do segundo 2-3 do efeito enviado, com mais corpo
KS(0, KSN, 1.0)
M(1.0, S(F(brass(NT(37), .5), "lowpass", 900), F(brass(NT(38), .5), "lowpass", 900), static(.2) * .4), .7)  # ciúme
A(V.HOOK, S(tape(.5)[::-1], static(.5) * .4), .8)  # fita rebobinando
# CENA 2 — rejeição
s = lambda x: O + V.vt(x)  # tempo da história -> vídeo
s3 = lambda x: s(5 + 1.3 + (x - 5) * 3.7 / 5)  # batidas da reunião depois da transição
PROG = [[60, 64, 67, 72], [55, 59, 62, 67], [57, 60, 64, 69], [53, 57, 60, 65]]
MEL = [76, 0, 79, 0, 81, 79, 76, 0, 74, 0, 76, 79, 74, 0, 71, 0, 72, 0, 76, 0, 79, 81, 84, 0, 81, 0, 79, 77, 76, 0, 0, 0]
gmel(s(1.1), s(3.9), PROG, MEL, 96, .34)  # serenata (com a rosa na boca)
A(s(.75), S(chime(NT(96), .3), chime(NT(100), .3)), .2)  # brilho do sorriso
A(s(2.9), S(chime(NT(88), .6), chime(NT(93), .6), chime(NT(96), .6)), .4)  # o cupcake brilha
A(s(3.7), pop(900), .5)
wah(s(3.9), .45); A(s(4.2), F(nz(.8), "bandpass", [2000, 6000]) * .2, .5)
# CENA 3 — reunião secreta (pizzicato de espião)

for x in (5.2, 5.8, 6.3, 6.8, 9.0): A(s3(x), F(nz(.35), "bandpass", [2500, 5000]) * env(.35, .01, .1) * (1 + np.sin(2 * np.pi * 30 * T(.35))), .25)  # caneta
A(s3(7.55), S(chime(NT(96), .8), chime(NT(91), .8)), .45)  # ideia!
A(s3(8.2), S(F(nz(.7), "bandpass", [500, 3000]) * env(.7, .02, .3), chime(NT(84), .6), chime(NT(88), .6)), .5); [A(s3(8.2) + i * .07, chime(NT(72 + i * 4), .3), .2) for i in range(5)]
M(s3(9.6), S(F(brass(NT(36), .9), "lowpass", 600), F(brass(NT(37), .9), "lowpass", 600)), .5)  # resmungo do Withered Bonnie
# CENA 4 — montagem

for x in (10.3, 10.8, 11.3, 11.7): A(s(x), S(hit(.3, 120), metal(.3, 700)), .55)
for x in np.arange(12.0, 13.2, 1 / 7): A(s(x), S(pop(2500), hit(.05, 300)) * .4, .3)  # interruptor das luzes
for x in np.arange(14.0, 16.0, .63): A(s(x), whoosh(.5), .35)  # cortina
for x in (16.0, 16.25, 16.5): A(s(x), F(slide(.22, 300, 900), "lowpass", 2000), .3)  # enchendo balões
A(s(16.6), slide(.8, 500, 1800), .4); A(s(17.4), slide(.5, 1600, 400), .4); A(s(17.9), thud(), .5)
gmel(s(18.0), s(18.5), PROG, MEL[8:], 110, .3); gmel(s(19.4), s(20.0), PROG, MEL[16:], 110, .3)
A(s(19.0), boing(), .6); A(s(19.5), whoosh(.3), .3)
# CENA 5 — surpresa
[A(s(20) + i * .45, F(nz(.05), "lowpass", 1200) * env(.05, .001, .02), .3) for i in range(5)]  # passinhos
for x in (23.0, 23.6, 24.2): A(s(x), S(clank() * .5, hit(.2, 90)), .5)  # 3..2..1
A(s(24.85), S(clank(), creak(.3) * .5), .55); A(s(25.2), S(pop(1200), pop(1600), hit(.6, 50), F(nz(.6), "highpass", 3000) * env(.6, .001, .2)), 1.)

A(s(25.4), S(chime(NT(84), 1), chime(NT(88), 1)), .3)
# CENA 6 — conquista (canção romântica animada)


A(s(28.3), S(whoosh(1.0), creak(1.0) * .3), .4)  # cortina abre
A(s(34.0), F(slide(.8, 700, 300), "lowpass", 1500), .3); A(s(34.85), boing(), .5)
# CENAS 7-8 — beijo
[A(s(36.2) + i * .5, S(hit(.2, 50), hit(.2, 45)), .4) for i in range(2)]  # coração batendo
KS(s(37.2), KSN, 1.0); [A(s(37.25) + i * .09, chime(NT(84 + i * 3), .5), .25) for i in range(6)]
M(s(37.9), S(F(brass(NT(37), .6), "lowpass", 900), F(brass(NT(38), .6), "lowpass", 900)), .55)
# CTA
E = V.END

A(E + 1.2, S(pop(1500), hit(.2, 120)), .9); A(E + 2.4, S(pop(1700), hit(.2, 120)), .9); [A(x, chime(NT(96), .1), .2) for x in np.arange(E + 2.5, E + 3.3, .09)]
# ===== CAMADA RICA DE EFEITOS (sem silêncio) =====
amb = F(nz(DUR), "lowpass", 300) * .06 + F(nz(DUR), "bandpass", [800, 2500]) * .012; sfx += amb  # ambiente da pizzaria

def tap(f=1200, v=1.): return F(nz(.05), "bandpass", [f * .6, f * 1.6]) * env(.05, .001, .015) * v
def hmm(): t = T(.6); return F(sq(140 + 30 * np.sin(np.pi * t / .6), .6, .3), "lowpass", 900) * np.sin(np.pi * t / .6)  # pensamento "hmm?"
def ding(): return S(chime(NT(96), .7), chime(NT(91), .7), pop(2600) * .5)
for x in V.CUTS[1:]: A(s(x), F(whoosh(.22), "highpass", 1500), .22)  # cada corte com um "swish"
for x in (s3(6.1), s(21.6)): A(x, hmm(), .5); A(x + .05, chime(NT(79), .3), .15)  # "?"
for x in (2.9, 25.5): A(s(x), S(slide(.25, 600, 1400), chime(NT(88), .3)), .4)  # "!"
A(s3(6.35), ding(), .5); A(s3(6.4), S(*(chime(NT(n), .9) for n in (84, 88, 91))), .25)  # ideia
for x in np.arange(5.0, 8.4, .23): A(s3(x) + rv.uniform(0, .05), F(nz(.18), "bandpass", [2500, 5500]) * env(.18, .01, .06) * (1 + np.sin(2 * np.pi * 35 * T(.18))), .16)  # caneta rabiscando o plano
for x in (5.3, 6.6, 7.6): A(s3(x), S(pop(1200), chime(NT(84), .3)), .25)  # cada quadrinho "pronto"
for x in np.arange(25.2, 27.0, .07): A(s(x), F(nz(.03), "highpass", 4000) * env(.03, .001, .01), .2 * rv.uniform(.3, 1))  # confete caindo
for x in np.arange(36.3, 39.0, .35): A(s(x), chime(NT(int(rv.choice([84, 88, 91, 96]))), .4), .12)  # brilhos do beijo

for x in (36.0, 36.45, 36.9): A(s(x), S(hit(.18, 52), hit(.15, 46)), .35)  # coração acelerado
# mais efeitos: vozes de multidão (sem palavras), risadinhas, palmas, assobio, pano
def vox(f0, d, f1, f2, n=4):
    out = 0
    for j in range(n):
        t = T(d); f = f0 * (1 + .04 * j) * (1 + .02 * np.sin(2 * np.pi * (5 + j) * t)); ph = np.cumsum(f) / SR; x = 2 * (ph % 1) - 1
        out = out + F(x, "bandpass", [f1 * .8, f1 * 1.2]) + .6 * F(x, "bandpass", [f2 * .85, f2 * 1.15])
    return out * np.sin(np.pi * T(d) / d) ** .5 * .5
def giggle(t0, v=.4):
    for i in range(5): A(t0 + i * .09, F(sq(700 + 90 * (i % 2) + 40 * i, .07, .03), "bandpass", [600, 2600]), v)
def clap(): return F(nz(.08), "bandpass", [900, 3500]) * env(.08, .0008, .02)
A(s(5.0), S(slide(.22, 1600, 2300), slide(.25, 2300, 1500)), .35)  # assobio chamando os amigos
A(s(6.05), S(whoosh(.5), F(nz(.4), "bandpass", [300, 1500]) * env(.4, .005, .15)), .55); A(s(6.15), S(chime(NT(84), .6), chime(NT(91), .6)), .3)  # puxa o pano: tcharam
A(s(6.2), vox(220, .7, 300, 870), .25)  # "óóó"
A(s(25.35), vox(240, 1.0, 300, 870), .35); A(s(35.6), vox(200, 1.1, 700, 1100), .3); A(s(39.0), vox(210, 1.0, 700, 1100), .25)  # "óóó" / "ówww"
for x in (29.6, 30.8, 32.0, 33.2, 34.0): giggle(s(x) + rv.uniform(0, .2), .3)  # risadinhas da Chica
for x in np.arange(s(31.0), s(33.8), 60 / 120): A(x + rv.uniform(-.01, .01), S(clap(), clap() * .6), .35)  # palmas da dança
for x in np.arange(32.4, 34.0, .2): A(s(x), F(slide(.15, 900, 1300), "lowpass", 2500), .12)  # balões subindo
A(s(34.05), S(chime(NT(64), .9), metal(.2, 2400) * .3), .3)  # a rosa cai: "tink" triste
A(s(2.5), S(slide(.3, 500, 1500), chime(NT(91), .4)), .35)  # olhos de coração (interesse)
A(s(3.9), slide(.8, 900, 250), .35)  # orelhas murchando
# passos amostrados da cena
last, lph = {}, None
for i in range(int(O * 24), int(E * 24)):
    t = i / 24
    try: st = V.state(V.smap(t - O))
    except Exception: continue
    for a in st["act"]:
        w = a["w"]; kw = a["kw"]; stp = kw.get("step", 0); sg = (stp > .3) - (stp < -.3)
        if sg and last.get(w) not in (None, sg) and a["y"] > -20:
            A(t, tap({"TB": 900, "TC": 1400, "TF": 700, "BB": 1800, "WF": 500, "WC": 600, "WX": 1100, "WB": 450}[w], 1.), .35 if w[0] == "W" else .28)
            if w[0] == "W": A(t, metal(.08, 900 + rv.uniform(0, 400)) * .3, .25)
        if sg: last[w] = sg
        if w == "TB":
            ph = kw.get("ph", kw.get("guitar", 0) - 1) if (kw.get("pose") == "gtr" or kw.get("guitar")) else None
            pass
            lph = ph
M0 = M; M = lambda t, x, v=1.: M0(t, x, v * .55)  # trilha 55%: mais baixa por baixo dos efeitos
# ===== TRILHA 4 — CHIPTUNE CRUSH (escolhida pelo canal), adaptada a cada cena =====
sys.path.insert(0, os.path.join(H, "..", "musica")); import trilhas as TR
from scipy.signal import lfilter
vt = V.vt; G8 = ["G", "Em", "C", "D", "G", "Em", "D", "G"]
CA = TR.MEL("B5 . D6 . B5 . G5 . | A5 - - . . . G5 A5 | B5 . D6 . E6 . D6 B5 | A5 - - - . . . . | B5 . D6 . B5 . G5 . | A5 - - . G5 . E5 . | G5 . A5 . B5 . A5 . | G5 - - - . . . .")
CB = TR.MEL("D6 - E6 D6 - B5 - G5 | E6 - D6 B5 - G5 - E5 | E6 - G6 E6 - D6 - C6 | D6 - - - B5 - A5 - | D6 - E6 D6 - B5 - G5 | E6 - D6 B5 - G5 - E5 | C6 . B5 . A5 . F#5 . | G5 - - - . . . .")
CSAD = TR.MEL("B5 - - - A5 - G5 - | E5 - - - . . . . | G5 - - - F#5 - E5 - | D5 - - - . . . . | E5 - - - D5 - C5 - | B4 - - - . . . . | C5 - - - D5 - - - | E5 - - - - - - .")
def ckick(): t = TR.T(.25); return np.sin(2 * np.pi * np.cumsum(60 + 300 * np.exp(-t * 40)) / SR) * np.exp(-t * 12)
def csnare(): return TR.lp(np.sign(TR.nz(.15)), 6000) * np.exp(-TR.T(.15) * 22) * .7
def chat(): return TR.hp(TR.nz(.04), 7000) * np.exp(-TR.T(.04) * 90) * .6
def chip_sec(a, b, bpm=140, prog=G8, mel=None, kp="x.......x.x.....", sp="....x.......x...", hp_="x.x.x.x.x.x.x.x.", arps=True, bass=True, v=1., lead=.2, duty=.25, m0=0):
    if b <= a: return
    st = 60 / bpm / 4; md = {} if mel is None else {p: (n, d) for p, n, d in mel}; i = 0
    for x in np.arange(a, b - st / 2, st):
        bi, j = i // 16, i % 16; ch = TR.CH(prog[bi % len(prog)])
        if arps:
            vv = [n + 12 for n in ch] + [ch[0] + 24]
            for h in (0, 1): M(x + h * st / 2, TR.chip(TR.NT(vv[(2 * i + h) % len(vv)]), st / 2, .5), .07 * v)
        if bass and j % 2 == 0: tt = TR.T(st * 1.8); M(x, TR.tri(TR.NT(ch[0] - 12 + (12 if j % 4 == 2 else 0)), tt) * np.exp(-tt * 2), .2 * v)
        if kp and kp[j] == "x": M(x, ckick(), .42 * v)
        if sp and sp[j] == "x": M(x, csnare(), .25 * v)
        if hp_ and hp_[j] == "x": M(x, chat(), .1 * v)
        if j % 2 == 0 and mel is not None:
            p = ((bi + m0) % 8) * 8 + j // 2
            if p in md: n, d = md[p]; M(x, TR.chip(TR.NT(n - 12), d * st * 2 + .03, duty), lead * v)
        i += 1
FULL = dict(kp="x...x...x...x...", sp="....x.......x..x", hp_="xxxxxxxxxxxxxxxx")
chip_sec(.12, V.HOOK, mel=CB, v=.85, **FULL)  # gancho: refrão já de cara
chip_sec(s(0), s(1.1), mel=CA, kp=None, sp=None, hp_="x...x...x...x...", v=.7)  # entrada
M(s(1.1), TR.pad([55, 59, 62], vt(3.9) - vt(1.1) + .4, 1200), .06)  # serenata: o violão dele manda
chip_sec(s(3.9), s(5.0) + .4, 76, ["Em", "C", "G", "D", "C", "G", "Am", "Em"], CSAD, kp=None, sp=None, hp_=None, v=.75, lead=.22, duty=.5)  # tristeza (lenta)
chip_sec(s(5.0) + .4, s(7.3), mel=CA, sp=None, v=.75)  # plano secreto (só bumbo e chimbal)
chip_sec(s(7.3), s(9.5), mel=CB, v=.95, **FULL)  # a ideia!
chip_sec(s(9.5), s(10.0), prog=["Em"], arps=False, kp="x.......x.......", sp=None, hp_=None, v=.9)  # ciúme
chip_sec(s(10), s(14), mel=CA, v=1., **FULL); chip_sec(s(14), s(18), mel=CB, v=1., **FULL)  # montagem
chip_sec(s(18), s(20), bass=False, arps=False, v=.6)  # ensaio: só a batida (violão por cima)
chip_sec(s(20), s(23), kp=None, sp=None, hp_="x.......x.......", v=.55)  # ponta dos pés
for k, x in enumerate((23.0, 23.6, 24.2)): M(s(x), ckick(), .6); M(s(x), TR.chip(TR.NT((67, 71, 74)[k]), .35, .5), .25)  # 3, 2, 1
M(s(24.8), riser(vt(25.2) - vt(24.8)), .22)
chip_sec(s(25.2), s(28), mel=CB, v=1.05, **FULL)  # surpresa!
chip_sec(s(28), s(32), mel=CA, v=1., **FULL); chip_sec(s(32), s(36), mel=CB, v=1.05, **FULL)  # conquista
chip_sec(s(36), s(37.2), 70, ["G", "Em"], kp=None, sp=None, hp_=None, bass=False, v=.6)  # o beijo: tudo para
chip_sec(s(37.2) + .5, E, 70, ["C", "G", "Em", "D"], CSAD, kp=None, sp=None, hp_=None, v=.6, lead=.18, duty=.5)
chip_sec(E, E + 4.4, mel=CB, v=1., **FULL); M(E + 4.4, TR.chip(TR.NT(67), .5, .5), .2)  # CTA

M = M0
# MIX
def verb(x, sec, seed):
    r = np.random.default_rng(seed); n = int(sec * SR); ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR / (sec / 5)); ir /= np.sqrt((ir ** 2).sum()); return fftconvolve(x, ir)[:N]
ki = np.abs(KB) > 1e-3; duck = np.ones(N); idx = np.where(ki)[0]
for j in idx[::240]: duck[max(0, j - 7200):j + 14400] = .12
from scipy.ndimage import uniform_filter1d; duck = uniform_filter1d(duck, 2400); mus *= duck; sfx *= duck
sfx = np.tanh(sfx * 1.2) / 1.2 + KB * .9; d12 = int(.012 * SR); mR = np.concatenate([np.zeros(d12), mus[:-d12]])
L = mus + sfx + verb(mus, 1.4, 1) * .22 + verb(sfx, 1.2, 2) * .15; R = mR + sfx + verb(mus, 1.4, 3) * .22 + verb(sfx, 1.2, 4) * .15
fade = np.ones(N); fade[-int(.8 * SR):] = np.linspace(1, 0, int(.8 * SR)); mix = np.stack([L * fade, R * fade], 1); mix /= np.abs(mix).max() / .89
out = sys.argv[1] if len(sys.argv) > 1 else "mix_cup.wav"; wavfile.write(out, SR, (mix * 32767).astype(np.int16)); print("ok", out)
