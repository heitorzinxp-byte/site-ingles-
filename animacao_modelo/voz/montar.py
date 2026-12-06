import re, json, subprocess, numpy as np
from scipy.io import wavfile
SR, DUR = 48000, 51.0
segs = json.load(open("rot.json")); W = [w for s in segs for w in s["w"]]
# (inicio_take, fim_take, posição no vídeo, eco)  — tomadas escolhidas
C = [(22.7, 25.1, .05, 0), (30.8, 34.1, 2.6, 0), (34.9, 37.0, 6.2, 1), (39.4, 40.9, 9.2, 2), (41.8, 43.85, 10.9, 0),
     (51.5, 55.6, 14.6, 0), (69.0, 73.7, 18.8, 0), (93.1, 94.8, 23.0, 1), (101.7, 105.2, 26.8, 0),
     (134.1, 136.3, 30.5, 0), (125.9, 126.62, 32.6, 3), (None, 180.4, 37.6, 0), (189.7, 194.2, 39.7, 0), (194.9, 199.3, 44.6, 0)]
FIX = {"fred": "Freddy", "freds": "Freddys", "threads": "Freddys", "escreve": "inscreve", "hum,": None, "puts,": None}
FX = "highpass=f=90,afftdn=nf=-28,asetrate=46080,aresample=48000,atempo=1.0416667,equalizer=f=180:t=q:w=1:g=3,equalizer=f=3500:t=q:w=1.5:g=2,acompressor=threshold=-20dB:ratio=3:attack=5:release=80"
out = np.zeros(int(SR * DUR)); caps = []; wins = []; last = -9
for a, b, pos, echo in C:
    ws = [w for w in W if w[0] >= (a if a else 177.3) - .05 and w[1] <= b + .1]
    if a is None: ws = ws[[x[2].lower() for x in ws].index("ele"):]; a = ws[0][0]
    a0 = max(a, ws[0][0] - .12) if ws else a
    pos = max(pos, last + .15 - (ws[0][0] - a0)); last = ws[-1][1] - a0 + pos
    f = FX + (",aecho=0.8:0.6:70|140:0.22|0.12" if echo else "")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a0 - .3), "-t", str(b - a0 + .6), "-i", "rot.wav", "-af", f, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)[int(.3 * SR):].copy()
    if echo == 3:  # golpe especial: trêmula + oitava abaixo + eco gigante
        def fx_(extra): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a0 - .3), "-t", str(b - a0 + 1.6), "-i", "rot.wav", "-af", FX + extra, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout, np.float32)[int(.3 * SR):]
        h = fx_(",vibrato=f=7:d=0.4,tremolo=f=11:d=0.55,aecho=0.8:0.8:120|260|420:0.45|0.3|0.2")
        lo = fx_(",asetrate=24000,aresample=48000,atempo=2.0,tremolo=f=11:d=0.55,aecho=0.8:0.8:120|260:0.4|0.25")
        m_ = min(len(h), len(lo)); x = h[:m_] / np.abs(h).max() + lo[:m_] / np.abs(lo).max() * .8; x = np.tanh(x * 2.5)
    if echo == 2:  # voz "monstro": camada 5 semitons abaixo + saturação + eco grande
        f2 = FX + ",asetrate=35960,aresample=48000,atempo=1.3348,aecho=0.8:0.7:90|180:0.35|0.2"
        lo = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a0 - .3), "-t", str(b - a0 + .6), "-i", "rot.wav", "-af", f2, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout, np.float32)[int(.3 * SR):]
        m_ = min(len(x), len(lo)); x = x[:m_] * .55 + lo[:m_] / (np.abs(lo).max() + 1e-9) * np.abs(x).max() * .9; x = np.tanh(x / (np.abs(x).max() + 1e-9) * 2.2)
    sp_ = x[np.abs(x) > .02 * np.abs(x).max()]; x = x / (np.sqrt((sp_ ** 2).mean()) + 1e-9) * .12  # mesmo volume em todas as falas
    x = np.tanh(x * 1.6) / 1.6
    if echo == 3: x *= 1.5
    n = len(x); fade = np.ones(n); k = int(.04 * SR); fade[:k] = np.linspace(0, 1, k); fade[-k:] = np.linspace(1, 0, k)
    i = int(pos * SR); j = min(len(out), i + n); out[i:j] += (x * fade)[: j - i]; wins.append((pos, round(pos + n / SR, 2)))
    gw = []
    for s_, e_, t in ws:
        k_ = re.sub(r"[^\w]", "", t.lower()); t2 = FIX.get(t.lower(), FIX.get(k_, t)); t2 = t2 + t[len(k_):] if t2 not in (t, None) and t2 != FIX.get(t.lower()) else t2
        if t2 is None: continue
        gw.append([round(s_ - a0 + pos, 2), round(e_ - a0 + pos, 2), t2])
    caps.append(gw)
# "Give, give it." -> "Give gifts,"
for g in caps:
    for q, w in enumerate(g):
        if w[2].lower().startswith("it") and q and g[q-1][2].lower() == "give": g[q-1][2] = "Gifts!"; w[2] = ""; g[q-2][2] = "Give"
        if w[2] == "ele" and q == 0: w[2] = "Ele"
    g[:] = [w for w in g if w[2]]
ir = np.random.default_rng(0).standard_normal(int(.45 * SR)) * np.exp(-np.arange(int(.45 * SR)) / SR / .09); ir /= np.abs(ir).sum() / 6
from scipy.signal import fftconvolve
out = out + fftconvolve(out, ir)[: len(out)] * .12  # sala leve: cola a voz no cenário
out /= np.abs(out).max() / .95
wavfile.write("narracao_final.wav", SR, (np.clip(out, -1, 1) * 32767).astype(np.int16))
json.dump({"janelas": wins, "legendas": caps}, open("legendas.json", "w"), ensure_ascii=False)
print(wins); print(" | ".join(" ".join(w[2] for w in g) for g in caps))
