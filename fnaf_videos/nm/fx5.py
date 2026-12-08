# Efeitos dos poderes (v5). Usa nomes do motor (tr, q, sm, W, HH, C, F) injetados via builtins do exec.
import math, random, numpy as np
from PIL import Image, ImageDraw
import builtins
def _g(n): return builtins.__dict__["_B5"][n]
CLONES = [([(12.4, 330), (13.4, 330), (13.75, 300)], 18.05), ([(12.4, 430), (13.4, 430), (13.75, 390)], 18.35)]
POTS = [(17.6, (300, 620)), (17.75, (390, 620)), (17.9, (330, 600)), (18.05, (410, 640))]
def _tr(K, t):
    if t <= K[0][0]: return K[0][1]
    for (a, va), (b, vb) in zip(K, K[1:]):
        if t <= b: k = (t - a) / (b - a); k = k * k * (3 - 2 * k); return va + (vb - va) * k
    return K[-1][1]
def extra_fx(im, d, t):
    from nm4 import nm_pose, FEET
    for k, (xs, tend) in enumerate(CLONES):  # alucinações: cópias de sombra com glitch
        if 12.4 <= t < tend + .25:
            x = _tr(xs, t); arm = 2 if 13.5 <= t < 14.2 else 0
            ci = nm_pose(0, 4 if 13.4 < t < 14 else 0, 0, 14 if 13.4 <= t < 14 else 6, 0, arm, 0, int(math.sin(t * 3 + k) * 4), "normal")
            a = np.array(ci).astype(np.float32); al = .55 * min(1, (t - 12.4) / .3)
            if t > tend: al *= max(0, 1 - (t - tend) / .25)
            a[..., :3] = a[..., :3] * .55 + np.array([70, 20, 110]) * .45; a[..., 3] *= al
            r = random.Random(int(t * 40) + k)
            for yy in range(0, a.shape[0], 5): a[yy:yy + 2] = np.roll(a[yy:yy + 2], r.randint(-4, 4), axis=1)
            ci = Image.fromarray(a.astype(np.uint8)); im.paste(ci, (int(x - FEET[0]), int(770 - FEET[1])), ci)
    for t0, (tx, ty) in POTS:  # panelas da cozinha (Chica)
        if t0 <= t < t0 + .45:
            k = (t - t0) / .45; x = -10 + (tx + 10) * k; y = 600 + (ty - 600) * k - 70 * math.sin(math.pi * k); s = int(t * 20) % 2
            d.ellipse([x - 7, y - 4 - s, x + 7, y + 5 + s], fill="#8a8f9c", outline="#1a1a22"); d.line([x + 7, y, x + 14, y - 3 + 6 * s], fill="#3a3a44", width=2)
            d.line([x - 5, y - 2, x + 3, y - 2], fill="#d8dce4")
    if 19.55 <= t < 20.1:  # Mr. Cupcake arremessado
        k = (t - 19.55) / .55; x = 355 + (130 - 355) * k; y = 640 + (620 - 640) * k - 80 * math.sin(math.pi * k)
        d.rectangle([x - 6, y, x + 6, y + 7], fill="#6ad0e0", outline="#102030"); d.ellipse([x - 8, y - 8, x + 8, y + 3], fill="#ff7ab0", outline="#301020")
        d.rectangle([x - 1, y - 14, x + 1, y - 8], fill="#fff4c0"); d.point([(x, y - 16)], fill="#ffb000"); d.point([(x - 3, y - 3), (x + 3, y - 3)], fill="#101010")
def post_fx(im, t, st_):
    d = ImageDraw.Draw(im)
    if 36.8 <= t < 46.6:  # Freddy: olhos acesos na falta de energia
        S = st_["freddy"]; hx = S["x"] + S["lean"] + S["tilt"]; hy = S["y"] - 155 + S["crouch"]
        if abs(S["rot"]) < 8:
            for s in (-1, 1): ex = hx + s * 10; d.rectangle([ex - 3, hy - 2, ex + 3, hy + 1], fill="#fff6c8"); d.rectangle([ex - 1, hy - 1, ex + 1, hy], fill="#ffffff")
        if 37.0 <= t < 41.0:  # notas da caixinha de música (Toreador)
            for k in range(6):
                ph = (t * .9 + k / 6) % 1; nx = hx + 20 + math.sin((ph + k) * 6) * 18 + k * 6 - 15; ny = hy - 20 - ph * 110
                c = (255, 220, 120) if ph < .8 else (140, 110, 60)
                d.ellipse([nx - 3, ny - 2, nx + 2, ny + 2], fill=c); d.line([nx + 2, ny, nx + 2, ny - 9], fill=c); d.line([nx + 2, ny - 9, nx + 6, ny - 6], fill=c)
    if 30.0 <= t < 37.0:  # Nightmare drena a energia: lâmpadas morrendo
        pass
def relight(a, t, l, st_):
    W, HH = a.shape[1], a.shape[0]
    if 37.0 <= t < 46.6 and not (39.2 <= t < 39.5):
        S = st_["freddy"]; yy, xx = np.mgrid[0:HH, 0:W]; dd = np.hypot(xx - S["x"], (yy - (S["y"] - 110)) * .8)
        g = np.clip(1 - dd / 150, 0, 1) ** 1.4 * min(1, (t - 37.0) / .4); L = np.maximum(l, .95 * g)[..., None]
        return a * L * np.array([1, .9, .78]) + g[..., None] * np.array([45, 28, 6])
    if t >= 46.6:
        k = min(1, (t - 46.6) / .6); return a * (1 + .2 * k) + np.array([55, 42, 10]) * k
    if l < .99:
        tint = np.array([.75, .8, 1.2]) if 30 <= t < 37 else np.array([1, 1, 1]); return a * l * tint
    return a
def overlay(o, t):
    from PIL import ImageFont
    import os
    fnt = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "voz", "Silk-Bold.ttf"), 46)
    if 5.65 <= t < 7.2:  # Bonnie some de uma câmera e aparece em outra
        a = np.array(o).astype(np.float32); g = a.mean(2, keepdims=True); a = g * np.array([.75, 1.0, .8]) * .9
        r = np.random.default_rng(int(t * 30)); a += r.normal(0, 18, a.shape[:2])[..., None]; a[::4] *= .7
        k = (t - 5.65) % .75
        if k < .08: a = a * .3 + r.uniform(0, 255, a.shape[:2])[..., None] * .7
        o.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
        d = ImageDraw.Draw(o); d.text((70, 1500), "CAM 1A" if t < 6.4 else "CAM 2B", font=fnt, fill="#e8ffe8", stroke_width=3, stroke_fill="#000")
        if int(t * 2) % 2: d.ellipse([920, 1500, 960, 1540], fill="#ff2020")
        d.rectangle([40, 440, 1040, 1600], outline="#e8ffe8", width=4)
    if 30.0 <= t < 37.5:  # energia drenada pelo Nightmare
        p = max(0, int(round(27 * (1 - (t - 30.0) / 6.5))))
        if t >= 36.5 and int(t * 6) % 2: return
        d = ImageDraw.Draw(o); d.text((60, 1560), f"POWER {p}%", font=fnt, fill="#ffffff" if p > 9 else "#ff4040", stroke_width=3, stroke_fill="#000")
        for k in range(4): d.rectangle([60 + k * 44, 1630, 96 + k * 44, 1666], fill="#40e060" if k < (p + 6) // 8 else "#202020", outline="#000")
