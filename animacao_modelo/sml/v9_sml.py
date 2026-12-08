"""SML v8 — luta por PODERES da lore (fantasmas/dutos/imortal; fios/dispersão; imitação de forma, voz e gesto; caixinha/teletransporte/presentes/máscaras). Abre direto no VS.
Base v6 — roteiro reescrito para leitura clara: LEFTY + ENNARD vs SPRINGTRAP + MIMIC.
Recursos de leitura: cartão VS com nomes, anel colorido de time no chão, barras de vida (HUD) que caem a cada golpe,
duelos 1x1 enquadrados, ícones (! ?), impacto com flash/tremida/faíscas. Mimic começa disfarçado de Chica e só o público vê;
no meio da luta a Puppet sai do Lefty para brigar. Mundo 960x640 (cen_sml 2x), saída 1080x1920 24 fps."""
import math, functools, random, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__))
from cen_sml import hall, gate, WW, WH, FLOOR
from chars_sml import lefty, ennard, mimic_suit, mimic, stripe_hand
from spring_dark import spring_dark
from chars import flip, SR as SRECT, foxy as _foxy, freddy as _freddy
from chars5 import toy
import v5_sml as V5
_PP = os.path.join(H, "..", "gf_vs_puppet", "etapa2"); sys.path.insert(0, _PP)
_g = {"__file__": os.path.join(_PP, "sprites.py")}; exec(open(os.path.join(_PP, "sprites.py")).read().split("prev_dir =")[0], _g)
from base import pp_head
S = 2; FY = FLOOR * S; FPS = 24; OFF = 4.2; DUR = 90.5 - OFF  # vídeo t -> história ts = t + OFF (VS 0..3.4)
SILK = os.path.join(H, "..", "voz", "Silk-Bold.ttf"); FNT = {n: ImageFont.truetype(SILK, n) for n in (8, 10, 12, 16, 20, 28, 40)}
TEAM = {"C": "#ff4466", "P": "#ff4466", "D": "#ff4466", "A": "#9ade3c", "B": "#9ade3c", "M": "#9ade3c", "F": "#9ade3c", "X": "#9ade3c", "Y": "#9ade3c"}
MIMIC = {"F", "X", "Y", "M"}  # formas do Mimic: Chica, Foxy, Lefty (olhos vermelhos) e endoesqueleto
def cl(v, a, b): return max(a, min(b, v))
def ease(u): u = cl(u, 0, 1); return .5 - .5 * math.cos(math.pi * u)
def eo(u): u = cl(u, 0, 1); return 1 - (1 - u) ** 3
def ei(u): u = cl(u, 0, 1); return u * u * u
def lerp(a, b, u): return a + (b - a) * u
def tw(t, keys, f=ease):  # keys [(t, v)]
    if t <= keys[0][0]: return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t < t1: return lerp(a, b, f((t - t0) / max(1e-6, t1 - t0)))
    return keys[-1][1]
def path(t, keys, stride=30.):
    """posição eased + velocidade + fase de passo integrada pela distância (pé não desliza)."""
    x = tw(t, keys); vx = (tw(t + .04, keys) - tw(t - .04, keys)) / .08; t0 = keys[0][0]; dist = 0.; px = tw(t0, keys)
    for k in range(1, int((t - t0) * 48) + 1):
        nx = tw(t0 + k / 48, keys); dist += abs(nx - px); px = nx
    return x, vx, dist / stride
def bt(t, a, b): return a <= t < b

# ---------------- sprites ----------------
def red_eyes(on, off):  # imitação: a ÚNICA diferença é o olho vermelho (pixels que mudam entre olho aceso/apagado)
    a = np.array(on, dtype=np.float32); b = np.array(off, dtype=np.float32); m = np.abs(a - b).sum(axis=2) > 0
    l = a[..., :3].mean(axis=2); r = np.stack([np.clip(70 + l * 1.05, 0, 255), np.clip(l * .32 - 10, 0, 255), np.clip(l * .28 - 10, 0, 255)], 2)
    a[..., :3][m] = r[m]; return Image.fromarray(a.astype(np.uint8), "RGBA")
def rim(im, col):  # contorno de luz na cor do time
    a = np.array(im, dtype=np.float32); al = a[..., 3] > 0; e = al & (~np.roll(al, 1, axis=1) | ~np.roll(al, -1, axis=1) | ~np.roll(al, 1, axis=0))
    c = np.array([int(col[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32); a[..., :3][e] = a[..., :3][e] * .45 + c * .55; return Image.fromarray(a.astype(np.uint8), "RGBA")
@functools.lru_cache(maxsize=1500)
def _spr(w, kw):
    im = _spr0(w, kw); return rim(im, TEAM[w]) if w in TEAM else im
def _spr0(w, kw):
    k = dict(kw)
    if w == "F": return red_eyes(chica_fake(**k), chica_fake(**k, eyes="off"))
    if w == "X": k.setdefault("jaw", 6); return red_eyes(_foxy(**k), _foxy(**k, eye="off"))
    if w == "Y": return red_eyes(lefty(**k), lefty(**{**k, "eyes": "off"}))
    if w == "A": return spring_dark(**k)
    if w == "C":
        if k.get("hatch") == -1: return lefty_empty(**k)
        return lefty(**k)
    if w in ("PF", "PX"): return phantom(_freddy(**k) if w == "PF" else _foxy(**k))
    if w == "D": return ennard(**k)
    if w == "M": return mimic(**k)
    if w == "B": return mimic_suit("chica", **k)
    if w == "F": return chica_fake(**k)
    if w == "P": return _g["frame"]("puppet", k)
def spr(w, **kw): return _spr(w, tuple(sorted((a, tuple(map(tuple, b)) if isinstance(b, tuple) and b and isinstance(b[0], tuple) else b) for a, b in kw.items())))
def chica_fake(step=0, lean=0, arm=0, crouch=0, tilt=0, eyes="on"):  # disfarce: Party Time Chica com patins, olhos "normais"
    L = toy("chica", step=step, lean=lean, arm=arm, crouch=crouch, tilt=tilt, mic=False, eyes=eyes); d = ImageDraw.Draw(L)
    for s in (-1, 1):
        fx = 70 + s * 15 + s * step * 6; SRECT(d, [fx - 11, 176, fx + 11, 186], ("#7a1a50", "#e0509a", "#ffa8d0")); d.rectangle([fx - 11, 185, fx + 12, 187], fill="#2a2a30")
        for o in (-7, 0, 7): d.ellipse([fx + o - 3, 186, fx + o + 3, 192], fill="#ff7ac0", outline="#5a0a30")
    return L
def lefty_empty(**k):  # Lefty depois que a Puppet saiu: peito aberto e VAZIO (sem braço), fios soltos, desligado
    k = dict(k); k["hatch"] = 0; L = lefty(**k); d = ImageDraw.Draw(L); cx = 70 + k.get("lean", 0); y0 = k.get("crouch", 0)
    d.rectangle([cx - 11, 97 + y0, cx + 11, 119 + y0], fill="#050507", outline="#2a2a30"); d.rectangle([cx - 9, 99 + y0, cx + 9, 117 + y0], fill="#120408")
    d.polygon([(cx - 11, 97 + y0), (cx - 21, 93 + y0), (cx - 21, 121 + y0), (cx - 11, 119 + y0)], fill="#24242c", outline="#0e0e12")  # porta aberta
    for i, (a, b) in enumerate(((-6, 6), (1, 9), (6, 4))): d.line([cx + a, 99 + y0, cx + a + (b - 5) // 2, 105 + y0 + b], fill=("#b03030", "#2a7ab0", "#a09020")[i], width=1)
    return L
def phantom(im):  # fantasma queimado (alucinação do Springtrap)
    a = np.array(im, dtype=np.float32); l = a[..., :3].mean(axis=2); a[..., 0] = l * .62 + 20; a[..., 1] = l * .68 + 24; a[..., 2] = l * .40 + 6
    return rim(Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA"), "#c8d070")
def q(v, n=4): return round(v * n) / n
def white(im, k):  # flash de impacto
    a = np.array(im, dtype=np.float32); a[..., :3] = a[..., :3] * (1 - k) + 255 * k; return Image.fromarray(a.astype(np.uint8), "RGBA")
def shade(im, k):
    a = np.array(im, dtype=np.float32); a[..., :3] *= k; return Image.fromarray(a.astype(np.uint8), "RGBA")

# ---------------- HP ----------------
HPEV = [(14.0, "D", 15), (14.1, "C", 10), (20.8, "D", 15), (22.6, "B", 10), (26.5, "D", 15), (32.4, "A", 10), (37.8, "C", 25),
        (54.8, "A", 15), (56.15, "A", 15), (57.4, "A", 20), (63.5, "B", 20), (66.5, "D", 10), (67.6, "B", 15), (68.0, "B", 15), (68.6, "B", 40),
        (74.6, "A", 10), (77.2, "A", 70)]
def hp(w, t):
    v = 100. - sum(d for te, ww, d in HPEV if ww == w and te <= t)
    if w == "C" and t >= 52.6: v = lerp(65, 100, eo((t - 52.6) / .8))  # a Puppet assume a barra, renovada
    if w == "A" and t >= 71.6: v += 40 * eo((t - 71.6) / 1.0)  # "eu sempre volto": o Springtrap se regenera
    return max(0., v)
def hurt(w, t, win=.18):
    for te, ww, _ in HPEV:
        if ww == w and 0 <= t - te < win: return 1 - (t - te) / win
    return 0.

# ---------------- efeitos (posições absolutas no mundo 960x640) ----------------
FX = [(14.0, "slash", 400, FY - 110), (14.1, "puff", 575, FY - 110), (13.7, "puff", 610, FY - 100), (13.45, "land", 660, FY), (19.1, "miss", 300, FY - 40), (19.85, "miss", 240, FY - 20), (20.2, "land", 240, FY),
      (20.8, "slash", 400, FY - 100), (21.3, "zapfx", 360, FY - 100), (22.6, "land", 180, FY), (26.5, "slash", 455, FY - 100), (36.6, "puff", 495, FY - 100), (31.6, "block", 645, FY - 120), (32.4, "hit", 665, FY - 110),
      (37.4, "land", 640, FY), (37.8, "slash", 545, FY - 120), (38.0, "land", 500, FY), (38.8, "puff", 430, FY - 100), (45.7, "puff", 430, FY - 100),
      (53.9, "tele", 560, FY - 110), (54.06, "tele", 700, FY - 110), (54.0, "whiff", 575, FY - 120), (54.8, "lash", 625, FY - 130), (54.92, "tele", 700, FY - 110), (55.06, "tele", 540, FY - 110),
      (56.15, "slam", 598, FY), (56.35, "tele", 598, FY - 250), (57.4, "hit", 610, FY - 120), (57.75, "slam", 750, FY), (52.9, "land", 560, FY), (63.5, "trip", 140, FY - 10), (63.6, "glitchfx", 295, FY - 100),
      (66.3, "snap", 255, FY - 110), (66.5, "hit", 240, FY - 110), (66.85, "land", 205, FY), (67.6, "erupt", 290, FY), (68.0, "zapfx", 290, FY - 90), (68.6, "slam", 290, FY),
      (71.7, "spring", 735, FY - 40), (71.95, "spring", 770, FY - 100), (72.2, "spring", 745, FY - 150), (72.45, "spring", 760, FY - 70), (74.6, "zapfx", 800, FY - 220), (75.3, "slam", 840, FY),
      (76.4, "lever", 716, FY - 140), (77.2, "clang", 860, FY), (79.2, "bars", 790, FY - 120)]
def dust(d, x, y, k, n=10, r=60, seed=0):
    rr = random.Random(seed)
    for _ in range(n):
        a = rr.uniform(math.pi, 2 * math.pi); dd = r * eo(k) * rr.uniform(.4, 1.2); s = max(1, int((1 - k) * rr.uniform(4, 10)))
        cx, cy = x + dd * math.cos(a), y + dd * math.sin(a) * .35; d.rectangle([cx - s, cy - s, cx + s, cy + s], fill=(170, 165, 160, int(200 * (1 - k))))
def sparks(d, x, y, k, seed=0, n=12, col=(255, 220, 120)):
    rr = random.Random(seed)
    for _ in range(n):
        a = rr.uniform(0, 2 * math.pi); v = rr.uniform(20, 70); px, py = x + math.cos(a) * v * k, y + math.sin(a) * v * k + 60 * k * k
        d.rectangle([px - 2, py - 2, px + 1, py + 1], fill=col + (int(255 * (1 - k)),))
def burst(d, x, y, k, r=46, col=(255, 255, 255)):
    if k >= 1: return
    rr = r * eo(k * 1.6); pts = [(x + (rr if i % 2 == 0 else rr * .42) * math.cos(i * math.pi / 7), y + (rr if i % 2 == 0 else rr * .42) * math.sin(i * math.pi / 7)) for i in range(14)]
    d.polygon(pts, fill=col + (int(230 * (1 - k)),), outline=(255, 230, 120, int(255 * (1 - k))))
def pieces(d, x, y, k):  # disfarce de Chica rasgando
    rr = random.Random(5)
    for i in range(14):
        vx, vy = rr.uniform(-160, 160), rr.uniform(-260, -80); px, py = x + vx * k, y + vy * k + 420 * k * k
        if py > FY: py = FY - 2
        c = rr.choice(["#f0c818", "#c89a10", "#ff7ac0", "#ffffff", "#ff8a1a"]); s = rr.randint(3, 7); d.rectangle([px - s, py - s // 2, px + s, py + s // 2], fill=c, outline="#2a1a00")
def bolt(d, x0, y0, x1, y1, seed, a=255):  # raio elétrico (fios do Ennard)
    rr = random.Random(seed); pts = [(x0, y0)]
    for i in range(1, 7): u = i / 7; pts.append((lerp(x0, x1, u) + rr.uniform(-12, 12), lerp(y0, y1, u) + rr.uniform(-12, 12)))
    pts.append((x1, y1)); d.line(pts, fill=(80, 200, 255, a), width=4); d.line(pts, fill=(235, 250, 255, a), width=1)
def slash(d, x, y, k, col=(255, 240, 240)):  # três riscos de garra
    if k >= 1: return
    g = eo(k * 3); a = int(255 * (1 - k))
    for j in (-1, 0, 1):
        x0, y0 = x - 46 + j * 14, y - 40 + j * 4; x1, y1 = x0 + 92 * g, y0 + 80 * g
        d.line([(x0, y0), (x1, y1)], fill=(140, 0, 20, a), width=7); d.line([(x0, y0), (x1, y1)], fill=col + (a,), width=3)
def puff(d, x, y, k, seed=0, col=(150, 160, 110)):  # fumaça de fantasma que some
    if k >= 1: return
    rr = random.Random(seed)
    for _ in range(14):
        a = rr.uniform(0, 2 * math.pi); v = rr.uniform(10, 60) * eo(k); r = int(rr.uniform(6, 16) * (1 - k * .5))
        px, py = x + math.cos(a) * v, y + math.sin(a) * v * .7 - 40 * k; d.ellipse([px - r, py - r, px + r, py + r], fill=col + (int(170 * (1 - k)),))
def note(d, x, y, col, a=255, s=1):  # nota musical em pixel (sem texto)
    c = col + (a,); o = (10, 8, 16, a)
    d.ellipse([x - 5 * s, y - 3 * s, x + 2 * s, y + 3 * s], fill=c, outline=o); d.line([x + 2 * s, y, x + 2 * s, y - 14 * s], fill=o, width=3); d.line([x + 2 * s, y, x + 2 * s, y - 14 * s], fill=c, width=1)
    d.line([x + 2 * s, y - 14 * s, x + 8 * s, y - 9 * s], fill=c, width=2)
def notes(d, x, y, t, n=5, h=130, col=(230, 210, 255)):
    for i in range(n):
        ph = (t * .6 + i / n) % 1; px = x + math.sin(ph * 6 + i * 2) * 22; py = y - ph * h; note(d, int(px), int(py), col, int(255 * math.sin(math.pi * ph)))
def lure(d, x, y, k, side=0):  # imitação de voz: ondas sonoras saindo de onde NÃO há ninguém
    for j in range(3):
        u = (k * 1.4 + j / 3) % 1; r = 10 + 50 * u; a = int(220 * (1 - u))
        for s_ in ((-1, 1) if side == 0 else (side,)): d.arc([x - r, y - r, x + r, y + r], 300 if s_ > 0 else 120, 60 if s_ > 0 else 240, fill=(255, 120, 140, a), width=3)
    note(d, x, int(y - 6 + 4 * math.sin(k * 9)), (255, 150, 170), 255)
def kidmask(d, x, y, r, blush, a=255):  # máscara "dar vida" da Puppet
    d.ellipse([x - r - 4, y - r - 4, x + r + 4, y + r + 4], fill=(255, 240, 200, a // 4)); d.ellipse([x - r, y - r * 1.15, x + r, y + r], fill=(246, 244, 240, a), outline=(20, 20, 30, a))
    for s_ in (-1, 1):
        d.ellipse([x + s_ * r * .42 - 3, y - r * .3 - 3, x + s_ * r * .42 + 3, y - r * .3 + 3], fill=(10, 10, 16, a)); d.ellipse([x + s_ * r * .55 - 3, y + r * .2 - 2, x + s_ * r * .55 + 3, y + r * .2 + 2], fill=blush + (a,))
    d.arc([x - r * .4, y, x + r * .4, y + r * .6], 20, 160, fill=(10, 10, 16, a), width=2)
def gift(d, x, y, k, tx, ty):  # presente da Puppet: cai, abre, solta máscaras que voam no alvo
    by = y - int(60 * (1 - eo(k / .25))); lid = eo((k - .3) / .15)
    if k < .9:
        a = int(255 * cl((.9 - k) / .2, 0, 1)) if k > .7 else 255
        d.rectangle([x - 16, by - 22, x + 16, by], fill=(70, 30, 110, a), outline=(20, 8, 30, a))
        for o in (-10, 2): d.rectangle([x + o, by - 22, x + o + 5, by], fill=(150, 90, 210, a))
        d.rectangle([x - 2, by - 22, x + 2, by], fill=(220, 40, 70, a)); ly = by - 22 - int(26 * lid); d.rectangle([x - 19, ly - 6, x + 19, ly], fill=(90, 40, 140, a), outline=(20, 8, 30, a))
        d.polygon([(x, ly - 6), (x - 9, ly - 14), (x - 3, ly - 6)], fill=(220, 40, 70, a)); d.polygon([(x, ly - 6), (x + 9, ly - 14), (x + 3, ly - 6)], fill=(220, 40, 70, a))
    if k > .38:
        u = cl((k - .38) / .62, 0, 1)
        for i, bl in enumerate(((230, 60, 80), (70, 140, 240), (240, 200, 40), (90, 200, 110))):
            a0 = i * math.pi / 2 + u * 7; r = 70 * math.sin(math.pi * min(1, u * 1.3)); cx_, cy_ = lerp(x, tx, ei(u)), lerp(by - 30, ty, ei(u))
            kidmask(d, int(cx_ + r * math.cos(a0)), int(cy_ + r * .6 * math.sin(a0)), 9, bl)
def effects(im, t):
    d = ImageDraw.Draw(im, "RGBA"); sh = 0.
    for te, k_, x, y in FX:
        k = t - te
        if not 0 <= k < 1.3: continue
        sd = int(te * 10)
        if k_ == "hit": burst(d, x, y, k / .25); sparks(d, x, y, k / .5, sd); sh = max(sh, 9 * (1 - k / .3))
        if k_ == "block": sparks(d, x, y, k / .4, sd, 16, (200, 230, 255)); burst(d, x, y, k / .15, 24, (200, 230, 255)); sh = max(sh, 4 * (1 - k / .2))
        if k_ in ("land", "slam"): dust(d, x, y, k / (.8 if k_ == "land" else 1.1), seed=sd, r=60 if k_ == "land" else 110, n=10 if k_ == "land" else 16); sh = max(sh, (5 if k_ == "land" else 11) * (1 - k / .35))
        if k_ == "miss": sparks(d, x, y, k / .5, sd, 14); dust(d, x, FY, k / .6, 5, 30, sd)
        if k_ == "whiff" and k < .25: [d.arc([x - 60 + j * 6, y - 40, x + 40 + j * 6, y + 40], 200, 330, fill=(255, 255, 255, int(180 * (1 - k / .25))), width=3) for j in range(2)]
        if k_ == "grab": sparks(d, x, y, k / .35, sd, 8, (220, 200, 255)); sh = max(sh, 3 * (1 - k / .2))
        if k_ == "trip": sparks(d, x, y, k / .4, sd); dust(d, x, FY, k / .8, 12, 70, sd); sh = max(sh, 4 * (1 - k / .3))
        if k_ == "glitchfx" and k < .5: sparks(d, x, y, k / .5, sd, 20, (255, 60, 60)); sh = max(sh, 4 * (1 - k / .3))
        if k_ == "snap": sparks(d, x, y, k / .5, sd, 18, (255, 120, 220)); sh = max(sh, 3 * (1 - k / .2))
        if k_ == "lever": sh = max(sh, 4 * (1 - k / .2))
        if k_ == "clang": dust(d, x, y, k / 1.2, 18, 150, 2); sparks(d, 790, FY - 6, k / .6, 4, 20); sh = max(sh, 16 * (1 - k / .6))
        if k_ == "bars": sh = max(sh, 6 * (1 - k / .25)); sparks(d, x, y, k / .3, 9, 6)
        if k_ == "slash": slash(d, x, y, k / .35); sparks(d, x, y, k / .45, sd, 10, (255, 120, 120)); sh = max(sh, 8 * (1 - k / .3))
        if k_ == "puff": puff(d, x, y, k / .6, sd); sh = max(sh, 3 * (1 - k / .2))
        if k_ == "zapfx" and k < .4: [bolt(d, x + rr_ * 10, y - 40, x - rr_ * 20, y + 40, sd + rr_ + int(t * 24), int(255 * (1 - k / .4))) for rr_ in (-2, 0, 2)]; sparks(d, x, y, k / .4, sd, 12, (120, 210, 255)); sh = max(sh, 5 * (1 - k / .3))
        if k_ == "tele" and k < .5: [d.rectangle([x - 2 + random.Random(sd + j).randint(-30, 30), y + 80 - 200 * eo(k / .5) * random.Random(sd + j + 9).random(), x + 2 + random.Random(sd + j).randint(-30, 30), y + 84 - 200 * eo(k / .5) * random.Random(sd + j + 9).random()], fill=(210, 160, 255, int(255 * (1 - k / .5)))) for j in range(18)]
        if k_ == "lash": d.arc([x - 70, y - 30, x + 40, y + 50], 190, 340, fill=(255, 255, 255, int(255 * max(0, 1 - k / .25))), width=4); sparks(d, x, y, k / .4, sd, 12, (230, 200, 255)); sh = max(sh, 9 * (1 - k / .3))
        if k_ == "erupt": dust(d, x, y, k / .8, 14, 90, sd); [bolt(d, x + o, FY + 4, x + o * 1.4, FY - 120 * eo(k / .2), sd + o, int(255 * max(0, 1 - k / .5))) for o in (-30, 0, 30)]; sh = max(sh, 7 * (1 - k / .3))
        if k_ == "spring": sparks(d, x, y, k / .5, sd, 16, (255, 210, 90)); burst(d, x, y, k / .15, 18, (255, 230, 150)); sh = max(sh, 4 * (1 - k / .2))
    return max(0., sh)
def icon(d, s, x, y, col="#ffe040", sz=28, k=1.):
    if k <= 0: return
    f = FNT[sz]; w = d.textlength(s, font=f); yy = y - int(10 * (1 - eo(k * 4)))
    for ox, oy in ((-3, 0), (3, 0), (0, -3), (0, 3)): d.text((x - w / 2 + ox, yy + oy), s, font=f, fill="#06070a")
    d.text((x - w / 2, yy), s, font=f, fill=col)
def sweat(d, x, y):
    d.polygon([(x, y), (x - 6, y + 12), (x + 6, y + 12)], fill="#8ad0ff"); d.ellipse([x - 6, y + 6, x + 6, y + 18], fill="#8ad0ff"); d.rectangle([x - 2, y + 9, x, y + 11], fill="#fff")
def stars(d, x, y, t):
    for n in range(4):
        a = t * 7 + n * 1.57; px, py = x + 30 * math.cos(a), y + 9 * math.sin(a); r = 6
        d.polygon([(px, py - r), (px + 2, py - 2), (px + r, py), (px + 2, py + 2), (px, py + r), (px - 2, py + 2), (px - r, py), (px - 2, py - 2)], fill="#ffe040")

# ---------------- fios do Ennard ----------------
WCOL = [("#b03030", "#f07060"), ("#2a7ab0", "#70c0f0"), ("#a09020", "#f0e070"), ("#7a7094", "#d8d0f0")]
def wire_bundle(d, root, ends, t, prog, taut):
    rx, ry = root
    for i, (ex, ey) in enumerate(ends):
        k = eo((prog - i * .06) / .7)
        if k <= .02: continue
        sag = 8 if taut else 40; wob = 2 if taut else 10; pts = []
        for j in range(19):
            u = j / 18 * k; px = rx + (ex - rx) * u; py = ry + (ey - ry) * u - math.sin(u * math.pi) * sag * (1 + .3 * math.sin(t * 3 + i))
            px += math.sin(u * math.pi) * math.sin(t * 8 + i * 1.9 + u * 6) * wob; pts.append((int(px), int(py)))
        c0, c1 = WCOL[i % 4]; d.line(pts, fill="#06070a", width=6); d.line(pts, fill=c0, width=4); d.line(pts[::2], fill=c1, width=1)
        tx, ty = pts[-1]; d.rectangle([tx - 3, ty - 3, tx + 3, ty + 3], fill="#d8d0f0", outline="#06070a")
def fan(root, n, r, a0=200, a1=340, drop=0.):  # leque de fios abertos (ameaça)
    return [(root[0] + r * math.cos(math.radians(lerp(a0, a1, i / max(1, n - 1)))), root[1] + r * math.sin(math.radians(lerp(a0, a1, i / max(1, n - 1)))) + drop) for i in range(n)]
def on_body(x, footy, n=5, lying=False):
    if lying: return [(x - 60 + i * 120 / max(1, n - 1), footy - 6) for i in range(n)]
    return [(x + (i - n // 2) * 7, footy - (30 + i * 22)) for i in range(n)]

# ---------------- direção: cada cena devolve atores, fios, ícones, mecanismos e câmera ----------------
def A_(w, x, f=1, y=0, kw=None, ang=0, z=0, dim=1., clip=None, ring=True, flash=None, glitch=0., alpha=1., tele=0., squash=0.):
    return dict(w=w, x=x, f=f, y=y, kw=kw or {}, ang=ang, z=z, dim=dim, clip=clip, ring=ring, flash=flash, glitch=glitch, alpha=alpha, tele=tele, squash=squash)
def walker(w, t, keys, stride=30, **kw):
    x, vx, ph = path(t, keys, stride); mv = abs(vx) > 8
    st = q(math.sin(ph * 2 * math.pi)) if mv else 0.; lean = int(cl(abs(vx) * .05, 0, 6)) if mv else 0
    bob = -int(abs(math.sin(ph * 2 * math.pi)) * 2) if mv else 0
    return x, vx, st, lean, bob
def breath(t, w): return int(1 + math.sin(t * 2.3 + ord(w))) // 2
LCHEST = 92  # altura do peito do Lefty acima dos pés (px de sprite)

def scene(t):
    """estado do mundo na história em t (7.6 .. 85.5)."""
    act, wires, icons, mech, extra = [], [], [], dict(lever=0., gate=0., door=0.), []
    # ---------- ENNARD (D) ----------
    dk = [(7.6, 470), (11.8, 470), (13.0, 420), (14.0, 420), (14.15, 452), (15.4, 452), (17.4, 430), (20.8, 430), (21.0, 455), (26.5, 455), (26.9, 420), (28.5, 420),
          (30, 200), (62, 200), (65.0, 225), (66.5, 225), (66.75, 205), (69.5, 205), (72.5, 400), (84, 400)]
    dx, dvx, dst, dln, dbob = walker("D", t, dk, 26)
    dface = -1 if t < 13.9 else (1 if t < 14.2 else -1)
    if bt(t, 24.2, 25.0): dface = -1 if (t * 2.4) % 1 < .5 else 1  # procura o Mimic que sumiu
    if bt(t, 25.0, 26.6): dface = -1  # cai na voz imitada vinda da esquerda
    if bt(t, 26.6, 30): dface = 1
    if t >= 62: dface = 1
    if bt(t, 61.5, 63.8): dface = -1
    dcr = breath(t, "D") + (12 if bt(t, 26.8, 45) else 0) - (0 if t < 26.8 else int(12 * ease((t - 43) / 2)) if t < 45 else 0)
    dspread = .3 if bt(t, 14.2, 17.4) else (.8 if bt(t, 17.4, 21.4) else 0.)
    act.append(A_("D", dx, dface, dbob, dict(step=dst, lean=dln, arm=1 if dspread or bt(t, 21.2, 22.6) or (t > 62.8 and not bt(t, 64.2, 65.3)) else 0, spread=dspread, t=q(t % 2, 2), crouch=dcr)))
    if bt(t, 65.7, 66.1): act[-1]["kw"].update(tilt=-6, crouch=dcr + 6)  # gesto que o Mimic vai copiar
    sq_ = ease((t - 66.8) / .4) if bt(t, 66.8, 67.9) else (1 - ease((t - 67.9) / .6) if bt(t, 67.9, 68.5) else 0.)
    act[-1]["squash"] = sq_  # Ennard se desmonta em fios e some pelo chão
    droot = (dx + dface * 14, FY - 104 + dcr) if sq_ < .5 else (dx, FY - 8)
    # ---------- LEFTY / PUPPET (C, P) ----------
    lk = [(7.6, 560), (14.1, 560), (14.25, 530), (15.5, 530), (17.4, 600), (30, 600), (32.0, 600), (32.4, 625), (32.6, 625), (33.4, 560), (36, 560), (37.0, 520), (37.8, 520), (38.1, 490), (90, 490)]
    lx, lvx, lst, lln, lbob = walker("C", t, lk, 34)
    lface = -1 if t < 13.6 else 1
    if bt(t, 36, 42.6): lface = -1
    lkw = dict(step=q(lst * .7), lean=lln, arm="mic", eyes="on", tilt=0, hatch=0., crouch=breath(t, "C"))
    if bt(t, 9.4, 11.6): lkw["tilt"] = 4  # "?" diante da Chica
    if bt(t, 31.3, 31.9): lkw["arm"] = "reach"  # bloqueio
    if bt(t, 32.0, 32.6): lkw.update(arm="push", lean=6)
    if bt(t, 36.85, 37.4): lkw["tilt"] = 4 * (1 if (t * 1.2) % 1 < .5 else -1)
    if bt(t, 36.35, 36.75): lkw.update(arm="push", lean=6)  # empurra o fantasma... que se desfaz
    if t >= 37.8:  # de joelhos
        lkw["crouch"] = 14 + (int(math.sin(t * 13) > .7) if t < 47 else 0); lkw["lean"] = -3 if t < 42.6 else 2
    if t >= 42.8: lkw["hatch"] = q(ease((t - 43) / 2.5)); lkw["eyes"] = "glow" if t < 47.6 else "off"
    if t >= 50: lkw.update(hatch=-1, eyes="off", crouch=18, tilt=-3)  # peito vazio: a Puppet saiu
    if t >= 83.0: k = ease((t - 83.6) / .8); lkw.update(hatch=-1 if t < 83.8 else 0., eyes="glow" if t > 83.7 else "off", crouch=int(lerp(18, 0, k)), tilt=0)
    if t >= 85.0: lkw["arm"] = "pull" if t < 85.2 else "mic"
    act.append(A_("C", lx, lface, lbob, lkw, z=1))
    chest = (lx + 2 * lface, FY - LCHEST + lkw["crouch"])
    # Puppet
    if bt(t, 47.7, 52.4): extra.append(("notes", chest[0], chest[1] - 10, t))  # a caixinha de música toca dentro do Lefty
    if bt(t, 45.6, 52.2):  # máscara dentro da escotilha, depois saindo
        k = ease((t - 50) / 2.2) if t >= 50 else 0.
        extra.append(("mask", chest[0], chest[1] - 6, t)) if t < 50 else None
        if t >= 50:
            arms = ((10, -24), (30, -60)) if k > .3 else ((4, -20), (10, -40))
            act.append(A_("P", chest[0], 1, -int(lerp(-120, 60, k)), dict(ra=arms, la=((-10, -24), (-30, -60)), tilt=-2, eyes="pin"), z=2, clip=chest[1] + 4, ring=False))
    pk = [(52.2, 492), (52.9, 560), (53.6, 560), (54.0, 560), (54.06, 700), (54.98, 700), (55.04, 540), (72.4, 540), (73.6, 600), (75.3, 690), (75.8, 712),
          (77.0, 712), (78.0, 700), (82, 700), (83.0, 494)]
    if bt(t, 52.2, 83.0):
        px, pvx, _, _, _ = walker("P", t, pk); jump = -int(140 * math.sin(math.pi * cl((t - 52.2) / .7, 0, 1))) if t < 52.9 else 0
        hov = -10 - int(5 * math.sin(t * 3)) if t > 53.6 else 0; px += 8 * math.sin(t * 1.7) if bt(t, 58, 75) else 0; cr = int(20 * (1 - eo((t - 52.9) / .7))) if bt(t, 52.9, 53.6) else 0
        pf = 1 if (pvx >= -20 or t > 75.8) else -1
        if bt(t, 75.3, 76.6): pf = 1
        if bt(t, 54.03, 55.03): pf = -1  # reaparece ATRÁS do Springtrap
        if bt(t, 55.03, 57.6): pf = 1
        tl = 0.
        for a0, a1, b1 in ((53.8, 54.0, 54.3), (54.84, 55.0, 55.3)):  # teletransporte
            if bt(t, a0, a1): tl = ease((t - a0) / (a1 - a0))
            elif bt(t, a1, a1 + .06): tl = 1.
            elif bt(t, a1 + .06, b1): tl = 1 - ease((t - a1 - .06) / (b1 - a1 - .06))
        ra, la, ln = ((4, 34), (2, 80)), ((-4, 34), (-2, 80)), 0
        if bt(t, 54.45, 54.95): k = math.sin(math.pi * cl((t - 54.45) / .5, 0, 1)); ra = ((30, -4), (30 + 60 * k, -4)); ln = 6  # braço-corda chicoteia
        if bt(t, 55.3, 56.2): ra = ((22, -40), (30, -84)); la = ((-22, -40), (-30, -84)); ln = -2  # fios de marionete erguem o Springtrap
        if bt(t, 56.25, 57.45): ra = ((26, -30), (44, -70)); la = ((-18, -20), (-34, -50))  # invoca o presente
        if bt(t, 58.0, 72.0): extra.append(("notes", px, FY - 170 + hov, t, 3))
        if bt(t, 75.6, 76.5): ra = ((20, -30), (26, -60 + 50 * ease((t - 75.8) / .5)))  # puxa a alavanca
        if bt(t, 68.6, 71): pf = -1  # olha para o Mimic preso
        act.append(A_("P", px, pf, jump + hov, dict(ra=ra, la=la, lean=ln, crouch=cr, tilt=4 if bt(t, 77.6, 82) else 2, eyes="pin"), z=3, tele=tl, ring=tl < .3))
    if bt(t, 83.0, 83.8):  # volta para dentro do Lefty
        k = ease((t - 83.0) / .8); act.append(A_("P", chest[0], 1, -int(lerp(60, -120, k)), dict(tilt=0, eyes="pin"), z=2, clip=chest[1] + 4, ring=False))
    # ---------- SPRINGTRAP (A) ----------
    if bt(t, 12.4, 13.0): extra.append(("eyes", 640, 180, "#ffe8a0"))
    if t >= 13.0 and not bt(t, 35.0, 37.0):
        if t < 13.45:  # cai do duto
            u = (t - 13.0) / .45; act.append(A_("A", 650 + 10 * u, -1, -int(300 * (1 - u * u)), dict(arm=1, crouch=-2, eyes="glow"), ang=0, z=2))
        elif t < 34.0 or t >= 37.0:
            ak = [(13.45, 660), (13.7, 660), (14.1, 650), (14.4, 650), (17.4, 690), (30, 690), (30.4, 730), (30.8, 700), (31.0, 710), (31.2, 710), (31.6, 680), (32.0, 680), (32.4, 680), (32.8, 740), (33.4, 740), (34.0, 665),
                  (37.0, 640), (37.4, 640), (37.8, 575), (38.6, 600), (46.6, 600), (47.6, 640), (53.6, 640), (54.0, 612), (54.85, 612), (55.1, 598), (57.4, 598), (57.6, 742), (57.75, 750), (72.6, 750), (73.5, 800)]
            ax, avx, ast, aln, abob = walker("A", t, ak, 26); af = 1 if avx > 8 else -1
            if bt(t, 13.45, 17.4) or bt(t, 30, 33.4): af = -1
            if bt(t, 53.6, 54.9): af = -1
            if bt(t, 54.9, 56.25): af = 1
            if bt(t, 56.25, 72.6): af = -1
            if t >= 72.6: af = 1
            akw = dict(step=ast, lean=aln, arm=0, eyes="on", crouch=breath(t, "A"))
            land = next((t - te for te in (13.45, 37.4, 56.15) if 0 <= t - te < .4), None)
            if land is not None: akw["crouch"] = int(12 * (1 - land / .4))
            if bt(t, 13.8, 14.2) or bt(t, 31.2, 31.7) or bt(t, 37.5, 37.9) or bt(t, 53.7, 54.2): akw.update(arm=1, lean=6)  # golpes
            if bt(t, 32.4, 33.4): akw.update(lean=-6, crouch=8)  # empurrado
            if bt(t, 38.6, 46.6): akw.update(arm=1, lean=-4, eyes="glow")  # ergue o braço para o golpe final
            if bt(t, 46.6, 53.6): akw.update(eyes="on", lean=-5, tilt=-3)  # medo
            if bt(t, 13.55, 14.2): akw.update(arm=1, lean=-2, eyes="glow")  # invoca a alucinação
            if bt(t, 54.8, 55.1): akw.update(lean=-7, crouch=6)
            if bt(t, 55.3, 56.15): akw.update(arm=1 if (t * 6) % 1 < .5 else 0, crouch=-3, lean=0)  # erguido pelos fios, se debate
            if bt(t, 56.25, 57.4): akw.update(eyes="on", lean=-5, tilt=-3)
            if bt(t, 71.6, 72.6): akw.update(eyes="glow", crouch=int(3 * math.sin(t * 40)))  # as travas de mola estalam: ele SEMPRE volta
            ay = abob
            if bt(t, 55.45, 56.15): u_ = (t - 55.45) / .7; ay -= int(80 * ease(u_ / .75) if u_ < .75 else 80 * (1 - ((u_ - .75) / .25) ** 2))
            ang = 0
            if bt(t, 57.75, 72.6):  # caído, tonto
                ang = 80 * af; extra.append(("stars", ax, FY - 60, t)) if t < 62 else None
                if t > 71.6: ang = 80 * af * (1 - ease((t - 71.6) / 1.0))
            if bt(t, 57.4, 57.75): u_ = (t - 57.4) / .35; ang = 80 * ease(u_) * af; ay -= int(60 * math.sin(math.pi * u_))  # as máscaras o arremessam
            if bt(t, 55.3, 56.2): extra.append(("strings", 540, FY - 196 - 12, ax, FY - 150 + ay, t))
            if bt(t, 56.35, 57.45): extra.append(("gift", 598, FY - 250, (t - 56.35) / 1.05, ax, FY - 120))
            if t >= 73.5:  # escala a porta, puxado pelo fio, cai dentro do compartimento, preso atrás da grade
                if t < 74.6: ay = -int(220 * ease((t - 73.5) / 1.0)); akw.update(arm=1, crouch=-3); ax = 800
                elif t < 75.3: u = (t - 74.6) / .7; ay = -int(220 * (1 - u * u)); ax = lerp(800, 840, u); ang = 30 * u
                elif t < 78.0: ax = 840; ang = 80
                else:
                    k = ease((t - 78.0) / 1.2); ax = lerp(840, 812, ease((t - 78.8) / .4)); ang = 80 * (1 - k)
                    if t > 79.2: akw.update(arm=1, lean=3, eyes="glow" if t > 79.8 else "on", crouch=2 + int(math.sin(t * 9) > .6))
            if bt(t, 46.8, 50): extra.append(("sweat", ax - 18 * af, FY - 190, t))
            act.append(A_("A", ax, af, ay, akw, ang=ang, z=2))
    if bt(t, 34.0, 35.0):  # escala até o duto alto
        u = ease(t - 34.0); act.append(A_("A", 650, -1, -int(300 * u), dict(arm=1, crouch=-3, step=q(math.sin(t * 9))), z=2))
    if bt(t, 35.5, 36.0): extra.append(("eyes", 176, 212, "#ffe8a0"))  # olhos no outro duto: despiste
    fl = .75 + .25 * (int(t * 12) % 2)  # fantasmas piscam
    if bt(t, 13.6, 14.15): u = (t - 13.6) / .55; act.append(A_("PF", lerp(612, 585, ei(u)), -1, 0, dict(lean=int(8 * u), jaw=10 if u > .6 else 2, mic=False), z=1.6, ring=False, alpha=.8 * min(1, u * 4) * fl))
    if bt(t, 35.8, 36.85):  # Fantasma Foxy: isca que sai do outro duto
        u = (t - 35.8) / .75; act.append(A_("PX", lerp(300, 495, ease(u)), 1, 0, dict(run=True, step=q(math.sin(t * 18)), lean=8, jaw=10), z=1.6, ring=False, alpha=.75 * fl, tele=ease((t - 36.6) / .25) if t > 36.6 else 0.))
    if bt(t, 38.8, 45.95):  # alucinação cercando o Lefty caído
        a_ = .55 * min(1, (t - 38.8) / .6) * fl; act.append(A_("PF", lerp(400, 432, ease((t - 38.8) / 4)), 1, -int(4 + 3 * math.sin(t * 2)), dict(jaw=4, mic=False, lean=3), z=.5, ring=False, alpha=a_, tele=ease((t - 45.6) / .35) if t > 45.6 else 0.))
    if bt(t, 37.0, 37.4): u = (t - 37.0) / .4; act[-1:] = act[-1:]  # (queda tratada acima)
    # ---------- MIMIC (F chica falsa, B revelado, M endo) ----------
    mk = [(7.6, -60), (9.6, 330), (13.6, 330), (14.0, 370), (14.3, 370), (15.5, 300), (18.5, 300), (19.1, 240), (20.2, 240), (20.8, 360), (21.6, 360), (22.6, 180), (23.0, 160),
          (24.2, 160), (25.0, 330), (25.6, 600), (26.2, 540), (26.5, 490), (27.0, 495), (28.5, 500), (30.0, 90), (61.9, 90), (62.9, 120), (63.4, 120), (63.7, 290), (64.4, 300), (66.1, 300), (66.45, 282), (66.8, 290), (68.6, 290)]
    mx, mvx, mst, mln, mbob = walker("B", t, mk, 46)
    mf = 1 if mvx > 8 else (-1 if mvx < -8 else 1)
    if bt(t, 14.3, 21.6): mf = 1
    if bt(t, 21.6, 24.2): mf = 1
    if bt(t, 26.2, 28.5): mf = -1
    if bt(t, 28.5, 30): mf = -1
    if bt(t, 30, 62): mf = 1
    if bt(t, 65.2, 69): mf = -1
    if bt(t, 66.9, 67.55): mf = -1 if (t * 3) % 1 < .5 else 1  # cadê o Ennard?
    my, mang = mbob, 0
    skating = abs(mvx) > 30
    mkw = dict(step=q(math.sin(mst * math.pi) * .8) if skating else 0., lean=int(cl(abs(mvx) * .04, 0, 7)) if skating else 0, arm=0, crouch=breath(t, "B"))
    who = "F" if t < 22.95 else ("X" if t < 61.6 else ("Y" if t < 63.7 else "M")); glitch = 0.
    for g0, g1, fa, fb in ((11.15, 11.4, "F", "M"), (22.7, 23.3, "F", "X"), (61.3, 61.9, "X", "Y"), (63.45, 64.05, "Y", "M")):
        if bt(t, g0, g1):  # transformação: alterna as duas formas com falha de imagem
            u = (t - g0) / (g1 - g0); glitch = math.sin(math.pi * u); who = fb if random.Random(int(t * 24)).random() < u else fa
            if fa == "F" and fb == "M": who = "M" if int(t * 24) % 3 == 0 else "F"
    if who == "F":
        if bt(t, 9.6, 10.2): mf = 1 if (t * 6) % 2 < 1 else -1  # pirueta
        if bt(t, 10.2, 11.0) or bt(t, 11.8, 13.0): mkw["arm"] = 2  # acena / comemora
        if bt(t, 13.6, 14.3) or bt(t, 20.4, 20.9): mkw.update(arm=3, lean=7)  # ataque
    if bt(t, 19.35, 20.2): my -= int(70 * math.sin(math.pi * (t - 19.35) / .85)); mkw["crouch"] = 0
    if bt(t, 21.6, 22.6): u = (t - 21.6); my -= int(110 * math.sin(math.pi * u)); mang = -360 * u * mf  # arremessada
    if bt(t, 22.6, 23.0): mang = 90 * mf; mkw["crouch"] = 6
    if bt(t, 23.0, 23.6): mang = 90 * mf * (1 - ease((t - 23.0) / .6))
    if bt(t, 27.0, 28.5): mf = 1 if (t * 4) % 2 < 1 else -1; mkw["arm"] = 2  # comemora
    if bt(t, 63.4, 64.4): u = t - 63.4; my -= int(50 * math.sin(math.pi * u)); mang = 360 * u  # tropeça e rola
    if who == "X":  # Foxy: corre, gancho
        run = abs(mvx) > 30; mkw = dict(step=q(math.sin(mst * 2 * math.pi)) if run else 0., lean=int(cl(abs(mvx) * .04, 0, 8)) if run else 0, crouch=breath(t, "X"), run=run, jaw=10 if bt(t, 23.3, 24.4) else 6)
        if bt(t, 26.2, 26.6): mkw.update(lean=9, run=True)
        mang = 0 if t > 23.0 else mang
    if who == "Y":  # Mimic imitando o Lefty para passar pelo Ennard
        mkw = dict(step=q(math.sin(mst * 2 * math.pi) * .7) if abs(mvx) > 8 else 0., lean=2, arm="mic", crouch=breath(t, "C"))
    if who == "M":
        mkw = dict(step=q(math.sin(mst * math.pi) * .8) if abs(mvx) > 10 else 0., lean=0, arm=0, crouch=breath(t, "M"))
        if bt(t, 64.4, 65.2): mkw["crouch"] = int(16 * (1 - ease((t - 64.4) / .8)))
        if bt(t, 65.5, 65.9): mkw.update(arm=1, lean=4)  # IMITA o gesto do Ennard
        if bt(t, 65.9, 66.1): mkw.update(tilt=-6, crouch=6)
        if bt(t, 66.1, 66.6): mkw.update(arm=1, lean=7)  # rasga os fios com força bruta e ataca
        if bt(t, 67.6, 68.6): mkw.update(arm=2, step=q(math.sin(t * 20) * .6))  # luta contra os fios
        if t >= 68.6: mang = -80; mkw = dict(arm=2 if (t * 3) % 1 < .5 else 0)
        if bt(t, 68.6, 72.5): extra.append(("stars", mx, FY - 40, t))
    if bt(t, 30, 62) and not bt(t, 60.5, 62): mx = 90
    if bt(t, 24.9, 26.3): extra.append(("lure", 300, FY - 150, t - 24.9))  # imita uma voz longe dali
    if bt(t, 62.0, 63.0): extra.append(("lure", mx + 24 * mf, FY - 178, t - 62.0))  # imita a voz do Lefty
    act.append(A_(who, mx, mf, my, mkw, ang=mang, glitch=glitch, z=0 if bt(t, 24.6, 25.8) else 1.5, dim=.62 if bt(t, 24.6, 25.8) else 1.))
    # ---------- fios ----------
    if bt(t, 18.5, 19.2): wires.append((droot, [(300 + o, FY - 40 + o // 2) for o in (-20, 0, 20)], (t - 18.5) / .5, False))
    if bt(t, 19.5, 20.0): wires.append((droot, [(240 + o, FY - 20) for o in (-30, 0, 30)], (t - 19.5) / .4, False))
    if bt(t, 21.0, 21.6): wires.append((droot, on_body(mx, FY + my, 2), (t - 21.0) / .3, True))
    if bt(t, 21.6, 21.9): wires.append((droot, on_body(mx, FY + my, 2), 1., True))
    if bt(t, 63.0, 63.45): wires.append((droot, [(mx + 10, FY - 6), (mx + 20, FY - 4), (mx, FY - 30)], (t - 63.0) / .4, False))
    if bt(t, 63.45, 63.8): wires.append((droot, [(mx - 10, FY - 6), (mx, FY - 4)], 1., True))
    if bt(t, 66.0, 66.32): wires.append((droot, fan(droot, 4, 110 * eo((t - 66.0) / .25), 330, 370), 1., False))
    if bt(t, 67.2, 67.6): wires.append(((dx, FY - 6), [(dx + (mx - dx) * eo((t - 67.2) / .4) + o, FY - 3) for o in (-14, 0, 14)], 1., True))  # fios correm pelo chão
    if bt(t, 67.6, 68.6): wires.append((droot, on_body(mx, FY + my, int(2 + 5 * ease((t - 67.6) / .9))), (t - 67.6) / .3, True))
    if t >= 68.6 and t < 85.5: wires.append((droot, on_body(mx, FY, 7, True), 1., True))
    if bt(t, 74.0, 75.3): wires.append(((droot[0], droot[1]), [(800, FY - 220 + int(220 * cl((t - 74.6) / .7, 0, 1)) + 20)], (t - 74.0) / .5, True))
    if bt(t, 14.2, 17.4) or bt(t, 17.4, 18.5): wires.append((droot, fan(droot, 6, 110, 190, 350), 1., False))
    # ---------- mecanismos ----------
    mech["lever"] = ease((t - 75.8) / .6) if t >= 75.8 else 0.; mech["gate"] = ei((t - 76.4) / .8) if t >= 76.4 else 0.
    if 82 <= t < 85.5: icons.append(("crown", "C" if t > 84 else None))
    # ---------- ícones ----------
    if bt(t, 9.5, 11.0): icons.append(("?", lx, FY - 220, "#ffe040", t - 9.5))
    if bt(t, 11.9, 12.9): icons.append(("?", dx, FY - 210, "#ffe040", t - 11.9))
    if bt(t, 13.45, 14.2): icons.append(("!", lx + 10, FY - 230, "#ff4060", t - 13.45)); icons.append(("!", dx, FY - 220, "#ff4060", t - 13.45))
    if bt(t, 24.8, 26.2): icons.append(("?", dx, FY - 220, "#ffe040", t - 24.8))
    if bt(t, 36.85, 37.6): icons.append(("?", lx, FY - 220, "#ffe040", t - 36.85))
    if bt(t, 66.95, 67.6): icons.append(("?", mx, FY - 200, "#ffe040", t - 66.95))
    if bt(t, 71.7, 72.6): icons.append(("!", 640, FY - 230, "#ff4060", t - 71.7))
    if bt(t, 46.6, 48.0): icons.append(("!", 640, FY - 250, "#ff4060", t - 46.6))
    if bt(t, 60.6, 62.0): icons.append(("!", 90, FY - 200, "#ff4060", t - 60.6))
    if bt(t, 62.2, 62.9): icons.append(("?", dx, FY - 210, "#ffe040", t - 62.2))
    if bt(t, 62.9, 63.5): icons.append(("!", dx, FY - 210, "#ff4060", t - 62.9))
    if bt(t, 72.8, 73.8): icons.append(("!", 750, FY - 200, "#ff4060", t - 72.8))
    return act, wires, icons, mech, extra

# ---------------- câmera (cx, cy|None, z) no mundo 960x640 ----------------
CAM = [(7.6, 380, None, 1.0), (9.4, 420, None, 1.0), (10.8, 330, 300, 2.8), (11.8, 470, None, 1.0), (12.8, 560, None, 1.0), (13.45, 520, None, .95), (14.4, 500, None, .9), (17.3, 500, None, .9),
       (17.4, 360, None, 1.35), (21.5, 330, None, 1.25), (23.2, 270, None, 1.25), (25.6, 420, None, 1.2), (27.5, 440, None, 1.3), (28.6, 440, None, 1.3), (30.0, 640, None, 1.4),
       (33.4, 650, None, 1.3), (34.4, 650, 260, 1.4), (35.4, 520, None, 1.15), (37.0, 580, None, 1.2), (38.6, 540, None, 1.3), (42.0, 530, None, 1.45), (43.0, 500, 410, 2.4), (45.5, 498, 410, 2.7),
       (45.6, 494, 412, 3.6), (46.5, 494, 410, 3.9), (46.6, 600, 330, 2.6), (47.6, 600, 330, 2.8), (47.7, 545, None, 1.45), (50.0, 520, None, 1.5), (52.2, 540, None, 1.35), (53.6, 600, None, 1.2),
       (56.0, 600, None, 1.2), (57.5, 690, None, 1.25), (60.4, 690, None, 1.3), (60.5, 95, 360, 2.2), (62.0, 190, None, 1.05), (63.4, 300, None, 1.05), (65.2, 280, None, 1.25), (68.6, 290, None, 1.25),
       (71.0, 600, None, 1.0), (72.6, 720, None, 1.2), (73.5, 790, 300, 1.3), (75.3, 770, None, 1.2), (76.4, 770, None, 1.15), (77.4, 700, None, 1.05), (79.0, 780, None, 1.3), (79.8, 805, 330, 2.6),
       (81.2, 805, 330, 2.9), (81.3, 560, None, .92), (82.0, 560, None, .92), (84.0, 380, None, .95), (85.5, 380, None, .95)]
HARD = {10.8, 11.8, 17.4, 30.0, 43.0, 45.6, 46.6, 47.7, 60.5, 62.0, 79.8, 81.3}
def cy_floor(z): ch = 640 / z; return FY + 50 - ch * .45
def cam(t):
    for e0, e1 in zip(CAM, CAM[1:]):
        if e0[0] <= t < e1[0]:
            u = 0. if e1[0] in HARD else ease((t - e0[0]) / (e1[0] - e0[0]))
            z = lerp(e0[3], e1[3], u); cx = lerp(e0[1], e1[1], u); z = z * 1.15 if z < 2 else z
            cy = lerp(e0[2] if e0[2] is not None else cy_floor(e0[3]), e1[2] if e1[2] is not None else cy_floor(e1[3]), u); return cx, cy, z
    e = CAM[-1]; return e[1], cy_floor(e[3]), e[3]

# ---------------- composição do mundo ----------------
def place(im, a, t):
    w = a["w"]; kw = dict(a["kw"]); sp = spr(w, **kw)
    if a["f"] < 0: sp = flip(sp)
    hk = hurt("B" if w in MIMIC else {"P": "C"}.get(w, w), t)
    if hk: sp = white(sp, .8 * hk)
    if a["dim"] < 1: sp = shade(sp, a["dim"])
    if a["clip"] is not None:  # só aparece acima da linha (Puppet saindo do peito)
        top = a["clip"] - (FY + a["y"] - 188); sp = sp.copy(); ImageDraw.Draw(sp).rectangle([0, max(0, int(top)), 140, 200], fill=(0, 0, 0, 0))
    if a["glitch"] > 0:  # falha de imagem: fatias deslocadas + separação de cor
        g = np.array(sp); rr = random.Random(int(t * 48)); out = g.copy()
        for _ in range(6): y0 = rr.randint(0, 190); h = rr.randint(3, 14); out[y0:y0 + h] = np.roll(g[y0:y0 + h], int(rr.randint(-14, 14) * a["glitch"]), axis=1)
        al = out[..., 3:4] > 0; out[..., 0] = np.where(al[..., 0], np.clip(out[..., 0] + 70 * a["glitch"], 0, 255), 0); out[..., 2] = np.roll(out[..., 2], 3, axis=1); sp = Image.fromarray(out, "RGBA")
    ox, oy = 70, 188
    if a["alpha"] < 1 or a["tele"] > 0:
        g = np.array(sp); g[..., 3] = (g[..., 3] * a["alpha"]).astype(np.uint8)
        if a["tele"] > 0:  # teletransporte: o corpo se desfaz em pixels lilás
            nzm = np.random.default_rng(7).random(g.shape[:2]) + np.linspace(.25, -.25, g.shape[0])[:, None]; tk = a["tele"] * 1.3 - .15
            edge = (nzm < tk + .12) & (g[..., 3] > 0); g[edge, :3] = (215, 160, 255); g[nzm < tk, 3] = 0
        sp = Image.fromarray(g, "RGBA")
    if a["squash"] > 0:  # Ennard se desmonta num monte de fios
        s_ = a["squash"]; nh = max(6, int(200 * (1 - .9 * s_))); nw = int(140 * (1 + .5 * s_)); sp = sp.resize((nw, nh), Image.NEAREST); ox, oy = nw // 2, int(188 * nh / 200)
    if a["ang"]:
        big = Image.new("RGBA", (220, 260)); big.alpha_composite(sp, (40, 30)); sp = big.rotate(a["ang"], center=(110, 140), resample=Image.NEAREST)
        bb = sp.getbbox() or (0, 0, 1, 1); ox, oy = 110, bb[3] - 2
    d = ImageDraw.Draw(im, "RGBA")
    if a["ring"] and w in TEAM and a["y"] > -40 and a["tele"] < .5 and a["squash"] < .5:  # anel do time no chão
        c = TEAM[w]; r = 38 if w in "CD" else 32; d.ellipse([a["x"] - r, FY - 7, a["x"] + r, FY + 7], outline=c + "b0", width=3); d.ellipse([a["x"] - r + 6, FY - 4, a["x"] + r - 6, FY + 4], fill=c + "30")
    im.alpha_composite(sp, (int(a["x"] - ox), int(FY + a["y"] - oy)))
def crown(d, x, y, k):
    if k <= 0: return
    w = int(18 * eo(k / .3)); cy = y - int(16 * (1 - eo(k / .4)))
    if w < 2: return
    d.polygon([(x - w, cy), (x - w, cy - 14), (x - w // 2, cy - 6), (x, cy - 18), (x + w // 2, cy - 6), (x + w, cy - 14), (x + w, cy)], fill="#e8b418", outline="#5a3a00")
    d.rectangle([x - w, cy - 3, x + w, cy], fill="#8a5a00"); [d.rectangle([x + o - 2, cy - 5, x + o + 2, cy - 2], fill="#d82a3a") for o in (-w // 2, w // 2)]
EYE_END = (818, FY - 150)
def world(t):
    act, wires, icons, mech, extra = scene(t)
    im = hall(t, lever_k=mech["lever"], gate_k=0, door_k=mech["door"]).resize((WW * S, WH * S), Image.NEAREST)
    d = ImageDraw.Draw(im, "RGBA")
    for e in extra:
        if e[0] == "eyes": [d.rectangle([e[1] + o - 3, e[2] - 2, e[1] + o + 3, e[2] + 2], fill=e[3]) for o in (-10, 10)] if (t * 3) % 1 < .9 else None
    for a in sorted(act, key=lambda a: a["z"]): place(im, a, t)
    d = ImageDraw.Draw(im, "RGBA")
    for e in extra:
        if e[0] == "mask":  # Puppet espiando de dentro do Lefty
            k = ease((t - 45.6) / .8); m = Image.new("RGBA", (60, 60)); pp_head(ImageDraw.Draw(m), 30, 30, .8, 0); m = shade(m, .35 + .65 * k); im.alpha_composite(m, (int(e[1] - 30), int(e[2] - 30)))
        if e[0] == "stars": stars(d, e[1], e[2], e[3])
        if e[0] == "notes": notes(d, e[1], e[2], e[3], *e[4:])
        if e[0] == "lure": lure(d, e[1], e[2], e[3])
        if e[0] == "strings":  # fios de marionete da Puppet até o Springtrap
            for o in (-30, -10, 10, 30): d.line([(e[1] + o, e[2]), (e[3] + o * .6, e[4] - 20 + abs(o) // 2)], fill=(235, 225, 255, 150 + int(80 * math.sin(e[5] * 30 + o))), width=1)
        if e[0] == "gift": gift(d, e[1], e[2], e[3], e[4], e[5])
        if e[0] == "sweat": sweat(d, e[1], e[2] + int(4 * math.sin(e[3] * 8)))
        if e[0] == "head":  # cabeça do disfarce girando para longe
            k = e[3]; hx, hy = e[1] + 120 * k, e[2] - 180 * k + 300 * k * k; hd = spr("F").crop((40, 4, 100, 72)).rotate(400 * k, resample=Image.NEAREST, expand=True)
            im.alpha_composite(hd, (int(hx - hd.width / 2), int(min(FY - 40, hy) - hd.height / 2)))
    for root, ends, prog, taut in wires: wire_bundle(d, root, ends, t, prog, taut)
    sh = effects(im, t)
    if mech["gate"] > 0: g = Image.new("RGBA", (WW, WH)); gate(ImageDraw.Draw(g), mech["gate"]); im.alpha_composite(g.resize(im.size, Image.NEAREST))
    d = ImageDraw.Draw(im, "RGBA")
    for ic in icons:
        if ic[0] == "crown":
            k = t - 84.0
            for a in act:
                if a["w"] in ("C", "D"): crown(d, a["x"], FY - (196 if a["w"] == "C" else 186) + a["kw"].get("crouch", 0), k - (.25 if a["w"] == "D" else 0))
        else: icon(d, ic[0], ic[1], ic[2], ic[3], 28, ic[4] + .01)
    dark = 0.
    if bt(t, 16.0, 16.4): dark = .7 * math.sin(math.pi * (t - 16.0) / .4)  # lâmpada falha
    if bt(t, 47.6, 48.0): dark = .8 * math.sin(math.pi * (t - 47.6) / .4)
    if t > 84.8: dark = ease((t - 84.8) / .7)
    if dark > 0: im.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, int(255 * cl(dark, 0, 1)))))
    if False:  # no escuro, só os olhos dele atrás da grade: ele sempre volta
        d = ImageDraw.Draw(im, "RGBA"); a = int(255 * ease((t - 84.9) / .3)); [d.rectangle([EYE_END[0] + o - 3, EYE_END[1] - 2, EYE_END[0] + o + 3, EYE_END[1] + 2], fill=(255, 232, 160, a)) for o in (-8, 8)]
    return im, sh

# ---------------- HUD (canvas pequeno 360x640; área segura y 120..473) ----------------
@functools.lru_cache(maxsize=16)
def portrait(w):
    sp = spr(w, tilt=0) if w == "P" else spr(w)
    box = {"C": (38, 0, 102, 64), "P": (46, 6, 94, 54), "D": (36, 0, 104, 68), "A": (36, 4, 104, 72), "F": (38, 0, 102, 64), "M": (36, 0, 104, 68), "X": (34, 0, 106, 72), "Y": (38, 0, 102, 64)}[w]
    return sp.crop(box).resize((18, 18), Image.NEAREST)
def hud(sm, t):
    if t < 7.6 or t >= 85.5: return
    k = eo((t - 7.6) / .6); d = ImageDraw.Draw(sm, "RGBA"); y0 = 118 - int(40 * (1 - k))
    d.rectangle([4, y0, 356, y0 + 44], fill=(6, 6, 10, 200), outline="#2a2a34")
    d.text((180 - d.textlength("VS", font=FNT[16]) / 2, y0 + 12), "VS", font=FNT[16], fill="#ffe040")
    mform = "F" if t < 22.95 else ("X" if t < 61.6 else ("Y" if t < 63.7 else "M"))
    rows = [("C", "P" if t >= 52.6 else "C", 0), ("D", "D", 1)], [("A", "A", 0), ("B", mform, 1)]
    for side, team in enumerate(rows):
        col = "#ff4466" if side == 0 else "#9ade3c"
        for key, face, i in team:
            y = y0 + 4 + i * 20; v = hp(key, t); ghost = hp(key, t - .6); ko = v <= 0
            bx = 30 if side == 0 else 196; ix = 8 if side == 0 else 334; sk = int(2 * math.sin(t * 60)) if hurt(key, t, .3) else 0
            pr = portrait(face)
            if ko: pr = shade(pr, .35)
            sm.alpha_composite(pr, (ix + sk, y)); d.rectangle([ix - 1 + sk, y - 1, ix + 18 + sk, y + 18], outline=col)
            d.rectangle([bx, y + 5, bx + 130, y + 13], fill="#1a1a22", outline="#000")
            gw, vw = int(130 * ghost / 100), int(130 * v / 100)
            for ww_, cc in ((gw, "#ffffff"), (vw, col)):
                if ww_ > 1: d.rectangle([bx + 130 - ww_, y + 6, bx + 129, y + 12] if side == 0 else [bx + 1, y + 6, bx + ww_, y + 12], fill=cc)
            if ko: d.text((bx + 52, y + 4), "KO", font=FNT[8], fill="#ff3040")
            if key == "C" and bt(t, 52.6, 54.0) and (t * 8) % 1 < .5: d.rectangle([bx, y + 5, bx + 130, y + 13], outline="#ffffff")

# ---------------- cartão VS: abre o vídeo no PRIMEIRO quadro (vídeo 0..3.4) ----------------
@functools.lru_cache(maxsize=1)
def vs_text():
    f = FNT[40]; im = Image.new("RGBA", (120, 60)); d = ImageDraw.Draw(im); w = d.textlength("VS", font=f)
    for ox, oy in ((-3, 0), (3, 0), (0, -3), (0, 3), (3, 3), (4, 4)): d.text((60 - w / 2 + ox, 8 + oy), "VS", font=f, fill="#000")
    d.text((60 - w / 2, 8), "VS", font=f, fill="#ffe040"); d.text((60 - w / 2, 8), "VS", font=f, fill="#ffe040"); return im
def vs_card(k):
    sm = Image.new("RGBA", (360, 640), "#000"); d = ImageDraw.Draw(sm, "RGBA"); off = int(k * 80) % 16
    d.polygon([(0, 0), (210, 0), (150, 640), (0, 640)], fill="#3a0a18"); d.polygon([(210, 0), (360, 0), (360, 640), (150, 640)], fill="#16300a")
    for i in range(-2, 50): y = i * 16 - off; d.line([(0, y), (175, y)], fill="#4a1022"); d.line([(185, y + 8), (360, y + 8)], fill="#1e3e10")
    for i in range(28):  # linhas de velocidade saindo do VS
        a = i * math.pi / 14 + .13; r0 = 40 + (k * 520 + i * 53) % 300; d.line([(180 + math.cos(a) * r0, 200 + math.sin(a) * r0), (180 + math.cos(a) * (r0 + 26), 200 + math.sin(a) * (r0 + 26))], fill=(255, 224, 64, 70), width=2)
    rr = random.Random(int(k * 24)); pts = [(210 - 60 * u + rr.uniform(-5, 5), 640 * u) for u in np.linspace(0, 1, 18)]  # divisória elétrica
    d.line(pts, fill="#fff6a0", width=3); d.line([(210, 0), (150, 640)], fill="#ffe040", width=2)
    sh = 12 * (1 - k / .35) if k < .35 else 0.
    def put(sp, x, yb, k0, side):
        nonlocal sh
        u = eo((k - k0) / .18)
        if u <= 0: return
        x = int(x + (1 - u) * (-260 if side == 0 else 260)); sm.alpha_composite(sp, (x - 70, yb - 188))
        if 0 <= k - k0 - .18 < .15: sh = max(sh, 6 * (1 - (k - k0 - .18) / .15))
    gl = "glow" if (k * 4) % 1 < .75 else "on"
    put(spr("D", arm=1, spread=.6, t=q(k % 2, 2)), 120, 446, .06, 0); put(spr("C", arm="reach", eyes=gl), 62, 452, .14, 0)
    put(flip(spr("M", arm=1)), 226, 446, .22, 1); put(flip(spr("A", arm=1, eyes=gl)), 306, 452, .30, 1)
    d = ImageDraw.Draw(sm)
    for nm, x, k0, col in (("LEFTY", 62, .3, "#ff6680"), ("ENNARD", 124, .22, "#ff6680"), ("SPRINGTRAP", 306, .46, "#b6f060"), ("MIMIC", 226, .38, "#b6f060")):
        if k > k0 + .2: f = FNT[10]; w = d.textlength(nm, font=f); d.text((x - w / 2 + 1, 467), nm, font=f, fill="#000"); d.text((x - w / 2, 466), nm, font=f, fill=col)
    for nm, x, col in (("+", 93, "#ff6680"), ("+", 262, "#b6f060")):
        if k > .55: d.text((x - 4, 448), nm, font=FNT[12], fill=col)
    sc = 1 + 1.6 * (1 - eo(k / .16)) + .05 * math.sin(k * 9) * (k > .4); v = vs_text(); v = v.resize((int(120 * sc), int(60 * sc)), Image.NEAREST)  # VS já na tela no quadro 0
    if k < .2: sm.alpha_composite(Image.new("RGBA", sm.size, (255, 255, 255, int(200 * (1 - k / .2)))))  # flash por baixo: o VS aparece já no quadro 0
    sm.alpha_composite(v, (180 - v.width // 2, 200 - v.height // 2))
    if k > 3.0: sm.alpha_composite(Image.new("RGBA", sm.size, (0, 0, 0, int(255 * ease((k - 3.0) / .4)))))
    return sm, sh

# ---------------- final: like + inscrever (regra do canal) ----------------
def gold_btn(d, x, y, t):
    w, h = 104, 22; d.rounded_rectangle([x - w // 2, y - h // 2 + 3, x + w // 2, y + h // 2 + 3], 6, fill="#5a3a00")
    d.rounded_rectangle([x - w // 2, y - h // 2, x + w // 2, y + h // 2], 6, fill="#e8b818", outline="#6a4400", width=2)
    sx = x - w // 2 + 8 + int((t * 70) % (w - 16)); d.line([sx, y - h // 2 + 3, sx - 6, y + h // 2 - 3], fill="#fffbe0", width=3)
    f = FNT[10]; s = "heitorzinxp"; tw_ = d.textlength(s, font=f); d.text((x - tw_ / 2, y - 6), s, font=f, fill="#4a2a00")
@functools.lru_cache(maxsize=4)
def cta_bg(n):
    im = hall(85.5 + n * .5).resize((WW * S, WH * S), Image.NEAREST).crop((300, 0, 660, 640)); return shade(im, .55)
def cta(t):  # final no estilo da referência: cenário escurecido, placa dourada pendurada, Lefty anda até o like e o inscrever
    k = t - 85.5; sm = cta_bg(int(k * 2) % 4).copy(); d = ImageDraw.Draw(sm, "RGBA")
    for cx_ in (146, 214):  # correntes
        for y in range(0, 236, 8): d.rectangle([cx_ - 2, y, cx_ + 2, y + 5], outline="#c8a030")
    gold_btn(d, 180, 248, t)
    L = Image.new("RGBA", (180, 320)); dl = ImageDraw.Draw(L); bx, sx, by = 28, 150, 205; lk, sb = k > 1.2, k > 2.4
    pr = 3 if 1.15 < k < 1.4 else 0
    dl.rectangle([bx - 22, by - 19 + pr, bx + 22, by + 19], fill="#2f6bff" if lk else "#1d1a26", outline="#fff", width=2)
    dl.rectangle([bx - 15, by - 2 + pr, bx - 7, by + 15], fill="#fff"); dl.polygon([(bx - 5, by - 2 + pr), (bx + 2, by - 16 + pr), (bx + 7, by - 14 + pr), (bx + 5, by - 5 + pr), (bx + 15, by - 5 + pr), (bx + 15, by + 15), (bx - 5, by + 15)], fill="#fff")
    pr = 3 if 2.35 < k < 2.6 else 0
    dl.rectangle([sx - 28, by - 19 + pr, sx + 28, by + 19], fill="#5a5a66" if sb else "#ff2a2a", outline="#fff", width=2)
    if sb: sw = int(4 * math.sin(k * 30)) if k < 3.2 else 0; dl.ellipse([sx - 10 + sw, by - 14, sx + 10 + sw, by + 9], fill="#ffd84a"); dl.rectangle([sx - 13 + sw, by + 5, sx + 13 + sw, by + 10], fill="#ffd84a")
    else: dl.polygon([(sx - 10, by - 12), (sx - 10, by + 12), (sx + 12, by)], fill="#fff")
    if not lk and (k * 3) % 1 < .6: dl.rectangle([bx - 25, by - 22, bx + 25, by + 22], outline="#ffe040")
    elif lk and not sb and (k * 3) % 1 < .6: dl.rectangle([sx - 31, by - 22, sx + 31, by + 22], outline="#ffe040")
    sm.alpha_composite(L.resize((360, 640), Image.NEAREST))
    keys = [(0, 180), (.95, 118), (1.6, 118), (2.2, 240), (2.8, 240), (3.4, 180)]; x, vx, ph = path(k, keys, 30); mv = abs(vx) > 8
    f = -1 if (bt(k, 0, 1.6)) else (1 if k < 2.8 else -1 if vx < -8 else 1)
    arm = "reach" if bt(k, .95, 1.5) or bt(k, 2.2, 2.7) else ("pull" if k > 3.5 and (k * 2.5) % 1 < .5 else "mic")
    sp = spr("C", step=q(math.sin(ph * 2 * math.pi)) if mv else 0., lean=2 if mv else 0, arm=arm, eyes="glow", crouch=3 if (bt(k, 1.15, 1.4) or bt(k, 2.35, 2.6)) else 0)
    sm.alpha_composite(flip(sp) if f < 0 else sp, (int(x - 70), 504 - 188 - (int(abs(math.sin(ph * 2 * math.pi)) * 2) if mv else 0)))
    d = ImageDraw.Draw(sm, "RGBA"); bx, sx, by = bx * 2, sx * 2, by * 2
    if lk: [d.polygon([(bx + 40 * math.cos(n * 1.6 + k * 4) + a, by + 34 * math.sin(n * 1.6 + k * 4) + b) for a, b in ((0, -4), (1, -1), (4, 0), (1, 1), (0, 4), (-1, 1), (-4, 0), (-1, -1))], fill="#ffe040") for n in range(4)]
    if sb: [d.polygon([(sx + 50 * math.cos(n * 1.6 + k * 4) + a, by + 34 * math.sin(n * 1.6 + k * 4) + b) for a, b in ((0, -4), (1, -1), (4, 0), (1, 1), (0, 4), (-1, 1), (-4, 0), (-1, -1))], fill="#ffffff") for n in range(4)]
    if k < .3: sm.alpha_composite(Image.new("RGBA", sm.size, (0, 0, 0, int(255 * (1 - k / .3)))))
    return sm, 0.

# ---------------- montagem por tempo de vídeo ----------------
def story_view(ts, camo=None):
    im, sh = world(ts); cx, cy, z = camo or cam(ts); W2, H2 = im.size; cw, ch = 360 / z, 640 / z
    cx += math.sin(ts * 61) * sh * .8; cy += math.cos(ts * 53) * sh * .6
    if cw > W2 or ch > H2:
        ox = -cl(cx - cw / 2, 0, W2 - cw) if cw <= W2 else (cw - W2) / 2; oy = (ch - H2) / 2 if ch > H2 else -cl(cy - ch / 2, 0, H2 - ch)
        bg = Image.new("RGBA", (int(cw) + 1, int(ch) + 1), "#000"); bg.alpha_composite(im, (int(ox), int(oy))); crop = bg
    else:
        x0 = cl(cx - cw / 2, 0, W2 - cw); y0 = cl(cy - ch / 2, 0, H2 - ch); crop = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    return crop.resize((360, 640), Image.NEAREST)
def small(t):
    """quadro 360x640 do vídeo em t (antes de ampliar). VS no quadro 0; história em ts = t + OFF."""
    ts = t + OFF
    if ts < 7.6: return vs_card(t)
    if ts < 85.5: return story_view(ts), "story"
    return cta(ts)
IMPACT = (14.1, 37.8, 54.8, 57.4, 68.6, 77.2)
STATIC = ((13.62, .25), (14.08, .25), (35.8, .2), (36.6, .2), (38.8, .3), (71.6, .35))  # chiado das alucinações (FNAF 3)
def frame(t, out=(1080, 1920)):
    ts = t + OFF; r = small(t); sm, mode = r if isinstance(r[1], str) else (r[0], "card")
    sh = r[1] if not isinstance(r[1], str) else 0
    sm = sm.convert("RGBA")
    if mode == "story":
        sm.alpha_composite(V5.vignette(360, 640))
        if any(0 <= ts - te < .084 for te in IMPACT):  # quadro de impacto: silhuetas brancas no preto
            g = np.asarray(sm.convert("L"), dtype=np.float32); v = np.where(g > 70, 255, 0).astype(np.uint8); v = 255 - v if int(ts * 24) % 2 else v
            sm = Image.merge("RGBA", (Image.fromarray(v),) * 3 + (Image.new("L", sm.size, 255),))
        st = max([1 - (ts - a) / dd for a, dd in STATIC if 0 <= ts - a < dd] + [0])
        if st:
            n = np.random.default_rng(int(ts * 240)).integers(0, 255, (160, 90), dtype=np.uint8); nz_ = Image.fromarray(n).resize((360, 640), Image.NEAREST).convert("RGBA")
            nz_.putalpha(int(120 * st)); sm.alpha_composite(nz_)
        hud(sm, ts)
    if sh: sm = sm.transform(sm.size, Image.AFFINE, (1, 0, int(math.sin(t * 70) * sh), 0, 1, 0), resample=Image.NEAREST)
    big = sm.convert("RGB").resize(out, Image.NEAREST)
    if out == (1080, 1920): big.paste(V5.V3.WM, (190, int(120 + 1580 * (.5 - .5 * math.cos(2 * math.pi * t / 15)))), V5.V3.WM)
    return big
def render(path, t0=0., t1=DUR):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for n in range(int(t0 * FPS), int(t1 * FPS)): p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait(); print("ok", path)
if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "sheet":
        ts = [float(v) for v in a[1:]]; cols = 8; rows = (len(ts) + cols - 1) // cols; sh = Image.new("RGB", (cols * 272, rows * 486), "#000")
        for i, t in enumerate(ts): sh.paste(frame(t, (270, 480)), ((i % cols) * 272, (i // cols) * 486))
        sh.save("sheet_v9.png"); print("ok")
    else: render(a[0] if a else "sml_v9.mp4", float(a[1]) if len(a) > 1 else 0., float(a[2]) if len(a) > 2 else DUR)
