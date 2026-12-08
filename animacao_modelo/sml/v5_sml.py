"""SML etapa 5: motor de movimento fluido sobre os sprites reais (chars_sml).
- trilhas pré-calculadas a 48 Hz: gravidade nas quedas, colisão entre corpos (ninguém ocupa o mesmo espaço; Mimic usa a faixa de trás para contornar),
  suavização, passo ligado à distância percorrida (pé não desliza), inclinação pela velocidade, olhar para o oponente;
- fios do Ennard crescem/recolhem um a um, ficam tensos no alvo e puxam quem prendem; erros de mira deixam faíscas;
- impactos: agachamento de amortecimento, poeira, tremida de câmera, flash. Mundo 960x640, saída 1080x1920 24 fps.
Não altera tl_sml.py nem v_sml.py."""
import math, functools, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
import tl_sml as T
from cen_sml import hall, gate, WW, WH, FLOOR, DUCTS
from chars_sml import lefty, ennard, mimic_suit
from spring_dark import spring_dark as spring  # Springtrap sombrio (pedido do criador)
from chars import flip
from PIL import ImageFont
class V3:  # mesma marca d'água de sbj/video3.py (aquele módulo exige PNGs de sbj/cen/ não versionados)
    WM = Image.new("RGBA", (700, 120)); _d = ImageDraw.Draw(WM); _f = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf", 60); _w = _d.textlength("heitorzinxp", font=_f)
    _d.text(((700 - _w) / 2 + 3, 33), "heitorzinxp", font=_f, fill=(0, 0, 0, 35)); _d.text(((700 - _w) / 2, 30), "heitorzinxp", font=_f, fill=(255, 255, 255, 55))
S = 2; FPS = 24; DUR = 88.0; HZ = 48
def cl(v, a, b): return max(a, min(b, v))
def ease(u): u = cl(u, 0, 1); return .5 - .5 * math.cos(math.pi * u)
def eo(u): u = cl(u, 0, 1); return 1 - (1 - u) ** 3

# ---------- keyframes (tl_sml revisado: 0-24 s refeito para leitura e espaço entre corpos) ----------
KF = {k: list(v) for k, v in T.KF.items()}
KF["A"] = [(0, 318, -150, "climb"), (3.9, 318, -150, "climb"), (4.0, 88, -150, "duct"), (4.55, 96, 0, "fall"), (5.4, 96, 0, "idle"), (9, 100, 0, "idle"), (11, 112, 0, "walk"),
           (12.4, 122, 0, "idle"), (13.6, 150, 0, "run"), (14.1, 150, 0, "duct"), (14.3, 150, 0, "hide"), (18.6, 320, -166, "duct"), (19.2, 330, 0, "fall"), (19.9, 330, 0, "idle"),
           (20.6, 330, 0, "idle"), (21.1, 352, 0, "run"), (21.6, 352, 0, "idle"), (23.4, 336, 0, "walk"), (24, 334, 0, "idle"),
           (28.4, 334, 0, "idle"), (28.6, 334, 0, "freeze"), (31.6, 331, 0, "freeze"), (33.0, 331, 0, "idle"), (33.45, 304, 0, "fall"), (36.5, 302, 0, "fall"), (37.2, 300, 0, "idle"),
           (47, 302, 0, "idle"), (49, 322, 0, "walk"), (50.4, 322, 0, "climb"), (53, 322, -150, "climb"), (53.8, 322, -140, "climb"), (55.4, 330, -140, "duct"), (56.0, 334, 0, "fall"),
           (56.8, 334, 0, "idle"), (63.6, 334, 0, "idle"), (64.4, 330, 0, "walk"), (65.4, 336, 0, "idle"), (66, 336, 0, "push"), (72, 404, 0, "push"), (72.5, 404, 0, "climb"),
           (73.4, 404, -40, "climb"), (73.5, 404, -40, "duct"), (74.0, 410, 0, "fall"), (78.5, 410, 0, "fall"), (79.2, 410, 0, "idle"), (81, 404, 0, "walk"), (82, 404, 0, "idle"), (88, 404, 0, "idle")]
KF["B"] = [(0, 240, 0, "pinned"), (3.9, 240, 0, "pinned"), (4.0, -40, 0, "skate"), (6.5, 30, 0, "skate"), (8.2, 52, 0, "skate"), (8.8, 54, 0, "idle"), (12.2, 56, 0, "idle"),
           (14, 200, 0, "skate"), (16, 330, 0, "skate"), (18.5, 440, 0, "skate"), (20, 470, 0, "skate"), (21, 462, 0, "idle"), (35, 462, 0, "idle"),
           (36.2, 430, 0, "skate"), (37.2, 468, 0, "skate"), (38.4, 444, 0, "skate"), (39.0, 470, 0, "skate"), (40.4, 380, 0, "skate"), (42.0, 346, 0, "skate"), (43.0, 350, 0, "fall"),
           (46.5, 374, 0, "idle"), (49, 374, 0, "idle"), (49.6, 330, 0, "skate"), (52, 150, 0, "skate"), (53.5, 120, 0, "skate"), (55.5, 240, 0, "skate"), (57.5, 130, 0, "skate"),
           (59.5, 210, 0, "skate"), (61.5, 150, 0, "skate"), (63, 180, 0, "skate"), (63.6, 182, 0, "idle"), (64, 180, 0, "pinned"), (88, 180, 0, "pinned")]
KF["C"] = [(0, 352, 0, "idle"), (3.9, 352, 0, "idle"), (4.0, 432, 0, "idle"), (12.3, 432, 0, "idle"), (15, 410, 0, "walk"), (24, 410, 0, "idle"), (25, 410, 0, "freeze"), (31, 410, 0, "freeze"),
           (31.5, 416, 0, "freeze"), (33, 378, 0, "charge"), (34, 368, 0, "idle"), (35, 368, 0, "idle"), (36.4, 405, 0, "walk"), (39.2, 412, 0, "idle"), (46, 418, 0, "idle"), (49, 418, 0, "idle"),
           (50, 400, 0, "walk"), (55, 288, 0, "walk"), (56, 288, 0, "idle"), (64.5, 290, 0, "idle"), (66, 290, 0, "push"), (72, 357, 0, "push"), (72.5, 357, 0, "idle"), (74.4, 357, 0, "pull"),
           (75.6, 357, 0, "pull"), (76, 357, 0, "idle"), (88, 357, 0, "idle")]
KF["D"] = [(0, 272, 0, "pinned"), (3.9, 272, 0, "pinned"), (4.0, 150, 0, "hide"), (7.6, 150, 0, "hide"), (8.0, 150, 0, "rise"), (9.6, 160, 0, "idle"), (10.4, 160, 0, "idle"),
           (12.3, 200, 0, "walk"), (15, 262, 0, "walk"), (24, 270, 0, "idle"), (32, 270, 0, "idle"), (33, 240, 0, "walk"), (41.5, 240, 0, "idle"), (43, 255, 0, "walk"), (52, 215, 0, "walk"),
           (55.5, 250, 0, "walk"), (58, 205, 0, "walk"), (61, 235, 0, "walk"), (63.2, 215, 0, "idle"), (64, 215, 0, "pinned"), (66, 215, 0, "pinned"), (72, 250, 0, "walk"), (72.5, 250, 0, "idle"),
           (84, 232, 0, "walk"), (86, 226, 0, "idle"), (88, 226, 0, "idle")]
WIRES = [(0, "B"), (4, None), (6.2, .15), (8.6, .55), (10.6, .3), (12.3, None), (16, .4), (20.3, ("miss", 334, FLOOR - 30)), (21.6, .25), (31.2, None), (33.2, "A"), (35.2, None),
         (40, .8), (42.5, "B"), (43.4, .5), (47, None), (51.2, "A"), (53.8, None), (55, .9), (59, .6), (61.5, 1.), (63.2, "B"), (73, "A"), (74.2, "B"), (88, "B")]
FALLS = {"duct", "climb"}  # segmento que começa nestes estados e desce até o chão = queda com gravidade

def track_raw(r, t):
    ks = KF[r]
    if t <= ks[0][0]: return ks[0][1], ks[0][2], ks[0][3]
    for (t0, x0, y0, s0), (t1, x1, y1, s1) in zip(ks, ks[1:]):
        if t0 <= t < t1:
            u = (t - t0) / max(1e-6, t1 - t0)
            if y0 < -20 and y1 >= y0 + 20: return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u * u, "drop"  # gravidade
            if s0 in ("skate", "run", "charge") or s1 in ("run", "charge"): uu = u if s0 == s1 else ease(u)
            else: uu = ease(u)
            return x0 + (x1 - x0) * uu, y0 + (y1 - y0) * ease(u), s0
    return ks[-1][1], ks[-1][2], ks[-1][3]

# ---------- trilhas pré-calculadas ----------
WID = {"A": 40, "B": 34, "C": 54, "D": 44}; MASS = {"A": 2., "B": 1., "C": 4., "D": 1.5}; TEAM = {"A": 0, "B": 0, "C": 1, "D": 1}
STRIDE = {"A": 15, "B": 26, "C": 19, "D": 14}
N = int(DUR * HZ) + 2; TS = np.arange(N) / HZ
def solid(st, y): return st not in ("hide", "duct", "drop", "pinned", "fall", "rise") and y > -20
X = {r: np.zeros(N) for r in KF}; Y = {r: np.zeros(N) for r in KF}; ST = {r: [None] * N for r in KF}; Z = np.zeros(N)
for i, t in enumerate(TS):
    p = {r: list(track_raw(r, t)) for r in KF}
    back = p["B"][2] == "skate" and any(solid(p[o][2], p[o][1]) and abs(p[o][0] - p["B"][0]) < 50 for o in "ACD")
    Z[i] = 1. if back else 0.
    for _ in range(6):  # relaxamento de colisão
        for a in "ABCD":
            for b in "ABCD":
                if a >= b or not (solid(p[a][2], p[a][1]) and solid(p[b][2], p[b][1])) or ("B" in (a, b) and back): continue
                need = (WID[a] + WID[b]) / 2; d = p[b][0] - p[a][0]
                if abs(d) < need:
                    s = 1 if d >= 0 else -1; push = need - abs(d); wa = MASS[b] / (MASS[a] + MASS[b])
                    p[a][0] -= s * push * wa; p[b][0] += s * push * (1 - wa)
    for r in KF: X[r][i], Y[r][i], ST[r][i] = p[r]
def smooth(a, k):
    w = np.exp(-np.linspace(-2, 2, 2 * k + 1) ** 2); w /= w.sum(); return np.convolve(np.pad(a, k, mode="edge"), w, mode="valid")
for r in KF:  # suaviza só onde não há corte (t=4)
    cut = int(4.0 * HZ); X[r][cut:] = smooth(X[r][cut:], 4)
Z = smooth(Z, 10)
VX = {r: np.gradient(X[r]) * HZ for r in KF}
PH = {r: np.cumsum(np.abs(np.diff(X[r], prepend=X[r][0]))) / STRIDE[r] for r in KF}
FACE = {r: np.ones(N) for r in KF}
for r in KF:
    f = 1.
    for i in range(N):
        st = ST[r][i]; opp = [o for o in KF if TEAM[o] != TEAM[r] and solid(ST[o][i], Y[o][i])]
        tgt = min(opp, key=lambda o: abs(X[o][i] - X[r][i]), default=None)
        if st in ("push", "pull", "freeze", "charge") and tgt: f = 1. if X[tgt][i] > X[r][i] else -1.
        elif abs(VX[r][i]) > 10: f = 1. if VX[r][i] > 0 else -1.
        elif tgt and abs(X[tgt][i] - X[r][i]) < 220 and st == "idle": f = 1. if X[tgt][i] > X[r][i] else -1.
        FACE[r][i] = f
    if r == "C": FACE[r][int(74.4 * HZ):int(75.8 * HZ)] = -1.  # Lefty vira para a alavanca
def at(arr, t): return arr[int(cl(t * HZ, 0, N - 1))]
def pos(r, t): i = int(cl(round(t * HZ), 0, N - 1)); return X[r][i], Y[r][i], ST[r][i]

# ---------- eventos (efeitos e, depois, áudio) ----------
EV = []
for r in KF:
    for i in range(1, N):
        if ST[r][i - 1] == "drop" and ST[r][i] != "drop": EV.append((TS[i], "land", r))
EV += [(33.0, "hit", "A"), (43.0, "trip", "B"), (66.0, "shove", "A"), (75.5, "lever", "C"), (76.4, "clang", "A"), (20.6, "spark", "A"), (64.0, "pin", "B"), (3.6, "door", "C"), (53.8, "kick", "A"), (84.6, "crown", "C")]
for (t0, w), (t1, _) in zip(WIRES, WIRES[1:]):
    if isinstance(w, str): EV.append((t0 + .4, "grab", w))
EV.sort()
def since(kind, t, who=None, win=1.):
    best = None
    for te, k, r in EV:
        if k == kind and (who is None or r == who) and 0 <= t - te < win: best = t - te
    return best

# ---------- sprites ----------
@functools.lru_cache(maxsize=1400)
def _spr(who, fl, kw):
    im = {"A": spring, "B": mimic_suit, "C": lefty, "D": ennard}[who](**dict(kw)); return flip(im) if fl else im
def get(who, fl, **kw): return _spr(who, fl < 0, tuple(sorted(kw.items())))
def q(v, n=4): return round(v * n) / n

def pose(r, t):
    """devolve (sprite, dx, dy, ângulo) no espaço do mundo 2x."""
    x, y, st = pos(r, t); i = int(cl(round(t * HZ), 0, N - 1)); f = FACE[r][i]; v = VX[r][i]
    ph = PH[r][i] * 2 * math.pi; moving = abs(v) > 6 and st not in ("pinned", "fall", "hide", "duct")
    step = q(math.sin(ph)) if moving else 0.; bob = -int(abs(math.sin(ph)) * (1 if r == "C" else 2)) if moving else 0
    lean = int(cl(v * f * (.06 if r == "C" else .1), -6, 8))
    breath = int(1 + math.sin(t * (1.6 if r == "C" else 2.3) + ord(r))) // 2 if not moving else 0
    land = since("land", t, r, .45); crouch = breath + (int(10 * (1 - land / .45)) if land is not None else 0)
    hit = since("hit", t, "A", .5) if r == "A" else None
    gr = any(isinstance(w, str) and w == r for _t, w in [max(((tt, ww) for tt, ww in WIRES if tt <= t), default=(0, None))]) and st not in ("pinned",)
    jit = int(round(math.sin(t * 70))) if gr else 0
    eyes = "on"; ang = 0; dx = jit; dy = bob
    if r == "A":
        eyes = "glow" if t > 80 or st in ("freeze",) else "on"
        if hit is not None: lean = -6; dx -= int(4 * (1 - hit / .5)) * (1 if f > 0 else -1)
        if st == "drop": return get("A", f, arm=1, crouch=-2, eyes=eyes), dx, dy, 8 * f
        if st == "climb": return get("A", f, arm=1, step=q(math.sin(t * 5)), eyes=eyes, crouch=-3), dx, dy + int(2 * math.sin(t * 5)), 0
        if st == "fall": crouch = max(crouch, 8)
        if st == "push": lean = -5; dx += int(math.sin(t * 9))  # resiste empurrado
        return get("A", f, step=step, lean=lean, arm=1 if st in ("push", "run") or gr else 0, eyes=eyes, crouch=min(crouch, 12), tilt=-2 if st == "freeze" else 0), dx, dy, 0
    if r == "B":
        if st == "pinned":
            wig = math.sin(t * 11); return get("B", 1, arm=3 if wig > 0 else 0, step=q(wig * .6)), dx + int(wig), dy, 82 + 4 * wig
        if st == "fall":
            k = since("trip", t, "B", 3.5) or 0.
            if k < 2.0: return get("B", f, arm=3, crouch=4), dx, dy - int(10 * math.sin(math.pi * cl(k / .5, 0, 1))), -f * (60 + 330 * eo(k / 2.0))  # tropeça e rola
            return get("B", f, arm=0, crouch=int(12 * (1 - (k - 2) / 1.5))), dx, dy, -f * 30 * (1 - ease((k - 2) / 1.5))  # levanta
        if st == "skate": lean = int(cl(abs(v) * .12, 2, 8)); step = q(math.sin(ph * .5) * .8)
        return get("B", f, step=step, lean=lean, arm=3 if st == "skate" else 0, crouch=crouch), dx, dy, 0
    if r == "C":
        hatch = 0.; tilt = 0; arm = "mic"; eyes = "glow" if t > 31 or t < 4 else "on"
        if st == "freeze":
            k = t - 25; hatch = q(ease(k / 2.5)); tilt = -4 if k > 3 else 0; eyes = "glow" if k > 4.2 else "on"
            if 31 < t < 31.5: crouch = 6  # antecipação antes da investida
        if t < 4: hatch = .5
        if st == "charge": arm = "reach"; hatch = 1.; lean = 7
        if st == "push": arm = "push"; lean = 6
        if st == "pull": arm = "pull"
        if t > 77: tilt = 4; eyes = "glow"
        return get("C", f, step=q(step * .7), lean=lean, arm=arm, eyes=eyes, tilt=tilt, hatch=hatch, crouch=min(crouch, 8)), dx, dy, 0
    if r == "D":
        tg = cur_wire(t)[0]; sp = q(tg) if isinstance(tg, float) else (.5 if tg else 0.)
        if st == "pinned": sp = .5; crouch = 4 + int(math.sin(t * 3))
        if st == "rise": k = cl((t - 8) / 1.6, 0, 1); crouch = int(40 * (1 - eo(k)))
        return get("D", f, step=step, lean=lean, arm=1 if tg else 0, spread=sp, t=q(t % 2, 2), crouch=crouch), dx, dy, 0

# ---------- fios ----------
def cur_wire(t):
    i = max(j for j, (tt, _) in enumerate(WIRES) if tt <= t); return WIRES[i][1], (WIRES[i - 1][1] if i and WIRES[i][0] != 4 else None), t - WIRES[i][0]  # no corte (4 s) os fios somem
def root(t):
    x, y, st = pos("D", t)
    if st == "hide": return (150 * S, (FLOOR - 10) * S)
    return (x * S + FACE["D"][int(t * HZ)] * 6, (FLOOR + y - 50) * S)
def ends(tg, t, rx, ry):
    if tg is None: return [(rx, ry)] * 7
    if isinstance(tg, tuple): return [((tg[1] + (i - 3) * 5) * S, (tg[2] + (i % 3) * 8) * S) for i in range(7)]
    if isinstance(tg, float): return [(rx + math.cos(math.pi * (.95 + i * .18)) * 200 * tg, ry + math.sin(math.pi * (.95 + i * .18)) * 90 * tg + 110 * tg) for i in range(7)]
    x, y, st = pos(tg, t)
    if st in ("pinned", "fall"): return [((x - 34 + i * 11) * S, (FLOOR - 3) * S) for i in range(7)]
    return [((x + (i - 3) * 4) * S, (FLOOR + y - (8, 18, 30, 42, 54, 64, 74)[i]) * S) for i in range(7)]
COLS = [("#b03030", "#f07060"), ("#2a7ab0", "#70c0f0"), ("#a09020", "#f0e070"), ("#7a7094", "#d8d0f0")]
def wires(im, t):
    tg, pv, dt = cur_wire(t); rx, ry = root(t); d = ImageDraw.Draw(im)
    E1, E0 = ends(tg, t, rx, ry), ends(pv, t - dt, rx, ry)
    taut = isinstance(tg, str)
    for i in range(7):
        k = eo((dt - i * .045) / .38)
        ex, ey = E0[i][0] + (E1[i][0] - E0[i][0]) * k, E0[i][1] + (E1[i][1] - E0[i][1]) * k
        if (ex - rx) ** 2 + (ey - ry) ** 2 < 30: continue
        sag = (6 if taut and k > .95 else 26) * (1 + .3 * math.sin(t * 3 + i)); wob = (1.5 if taut else 7)
        pts = []
        for j in range(17):
            u = j / 16; px = rx + (ex - rx) * u; py = ry + (ey - ry) * u - math.sin(u * math.pi) * sag
            px += math.sin(u * math.pi) * math.sin(t * 7 + i * 1.9 + u * 5) * wob; pts.append((int(px), int(py)))
        c0, c1 = COLS[i % 4]; d.line(pts, fill="#06070a", width=5); d.line(pts, fill=c0, width=3); d.line(pts[::2], fill=c1, width=1)
        d.rectangle([pts[-1][0] - 2, pts[-1][1] - 2, pts[-1][0] + 2, pts[-1][1] + 2], fill="#d8d0f0", outline="#06070a")

# ---------- efeitos ----------
def dust(d, x, y, k, n=9, r=40, seed=0):
    rr = random.Random(seed)
    for _ in range(n):
        a = rr.uniform(math.pi, 2 * math.pi); dd = r * eo(k) * rr.uniform(.4, 1.2); s = max(1, int((1 - k) * rr.uniform(4, 9)))
        cx, cy = x + dd * math.cos(a), y + dd * math.sin(a) * .35
        d.rectangle([cx - s, cy - s, cx + s, cy + s], fill=(170, 165, 160, int(200 * (1 - k))))
def sparks(d, x, y, k, seed=0):
    rr = random.Random(seed)
    for _ in range(10):
        a = rr.uniform(0, 2 * math.pi); v = rr.uniform(20, 60); px, py = x + math.cos(a) * v * k, y + math.sin(a) * v * k + 60 * k * k
        d.rectangle([px - 1, py - 1, px + 1, py + 1], fill=(255, 220, 120, int(255 * (1 - k))))
def effects(im, t):
    d = ImageDraw.Draw(im, "RGBA"); sh = 0.
    for te, kind, r in EV:
        k = t - te
        if not 0 <= k < 1.2: continue
        x, y, _ = pos(r, te); fx, fy = x * S, (FLOOR + y) * S
        if kind == "land": dust(d, fx, fy, k / .8, seed=int(te * 10)); sh = max(sh, 5 * (1 - k / .35))
        if kind in ("hit", "shove"): dust(d, fx, fy, k / .7, n=6, seed=7); sh = max(sh, 7 * (1 - k / .3)); sparks(d, fx - 20 * S, fy - 50 * S, k / .5, 3) if kind == "hit" and k < .5 else None
        if kind == "trip": dust(d, fx, fy, k / .9, n=12, seed=9); sh = max(sh, 3 * (1 - k / .3))
        if kind == "clang": dust(d, 430 * S, FLOOR * S, k / 1., n=14, r=70, seed=2); sh = max(sh, 12 * (1 - k / .5)); sparks(d, 400 * S, FLOOR * S - 4, k / .6, 5) if k < .6 else None
        if kind == "spark" and k < .5: sparks(d, 334 * S, (FLOOR - 26) * S, k / .5, 11)
        if kind == "grab" and k < .4: sparks(d, fx, fy - 40 * S, k / .4, 13); sh = max(sh, 2 * (1 - k / .3))
        if kind == "kick" and k < .5: sparks(d, fx, (FLOOR - 140) * S, k / .5, 17); sh = max(sh, 3 * (1 - k / .3))
        if kind == "pin": sh = max(sh, 4 * (1 - k / .3))
        if kind == "lever": sh = max(sh, 3 * (1 - k / .2))
    if pos("B", t)[2] == "skate" and abs(at(VX["B"], t)) > 60:  # rastro dos patins
        x, y, _ = pos("B", t); vx = at(VX["B"], t)
        for j in range(4): d.line([(x - vx * .02 * (j + 1)) * S, (FLOOR - 6 - j * 6) * S, (x - vx * .02 * (j + 2.5)) * S, (FLOOR - 6 - j * 6) * S], fill=(255, 160, 210, 110), width=2)
    return max(0., sh)

def eyes_in_duct(d, t):  # olhos no escuro: Springtrap no duto, Ennard antes de sair
    if 16.8 < t < 18.5: x, y = DUCTS["alto_dir"]; bl = (t * 3) % 1 < .9; [d.rectangle([(x + o) * S - 2, (y + 2) * S - 1, (x + o) * S + 2, (y + 2) * S + 1], fill="#ffe8a0") for o in (-5, 5)] if bl else None
    if 5.6 < t < 8.0: x, y = DUCTS["baixo"]; [d.rectangle([(x + o) * S - 2, (y + 4) * S - 2, (x + o) * S + 2, (y + 4) * S + 2], fill="#c8b8ff") for o in (-6, 6)]

def crown(d, r, k):  # coroa dourada pixelada sobre o vencedor
    if k < 0: return
    x, y, _ = pos(r, 84.6); cx = x * S; cy = (FLOOR - {"C": 93, "D": 88}[r]) * S - int(14 * (1 - eo(k / .4))) + int(2 * math.sin(k * 4)); w = int(16 * eo(k / .3))
    if w < 2: return
    d.polygon([(cx - w, cy), (cx - w, cy - 12), (cx - w // 2, cy - 6), (cx, cy - 16), (cx + w // 2, cy - 6), (cx + w, cy - 12), (cx + w, cy)], fill="#e8b418", outline="#5a3a00")
    d.rectangle([cx - w, cy - 3, cx + w, cy], fill="#8a5a00"); d.point((cx, cy - 13), fill="#fff6c8")
    for o in (-w // 2, w // 2): d.rectangle([cx + o - 1, cy - 4, cx + o + 1, cy - 2], fill="#d82a3a")
# ---------- câmera: (t, cx, cy, zoom) no mundo 480x320 ----------
def cy_floor(z): ch = 320 / z; return FLOOR + 22 - ch * .5 + ch * .05
CAM = [(0, 250, 214, 1.7), (1.2, 262, 206, 1.75), (1.5, 322, 40, 3.2), (2.3, 322, 34, 3.4), (2.5, 352, 200, 2.6), (3.2, 356, 196, 2.8), (3.3, 420, 170, 1.4), (3.95, 420, 170, 1.5),
       (4.0, 96, None, 1.25), (5.6, 96, None, 1.2), (6.0, 60, None, 1.15), (8.0, 70, None, 1.15), (8.2, 156, None, 1.6), (9.8, 158, None, 1.5), (10.0, 432, None, 1.5),
       (11.0, 432, None, 1.35), (11.2, 96, None, 1.0), (11.5, 96, None, 1.0), (12.4, 300, None, 1.0), (12.6, 300, None, 1.0), (12.7, "B", None, 1.1), (16, "B", None, 1.0), (18.6, 320, None, 1.15), (20.6, 334, None, 1.2),
       (22, 330, None, 1.05), (24, 372, None, 1.0), (25, 410, None, 1.25), (28.4, 410, 168, 2.4), (28.6, 336, 176, 2.4), (30, 340, 178, 2.6),
       (30.2, 372, None, 1.05), (31.5, 372, None, 1.05), (33, 340, None, 1.15), (35, 330, None, 1.0), (36, 430, None, 1.1), (42, 380, None, 1.2), (43, 365, None, 1.45), (45.5, 365, None, 1.2),
       (47, 340, None, 1.0), (49, 310, None, 1.0), (50.5, 322, 130, 1.35), (53.6, 318, 120, 1.4), (55.2, 310, None, 1.1), (57.8, 300, None, 1.05), (58, 175, None, 1.0), (59.8, 180, None, 1.0),
       (60, 312, None, 1.2), (61.4, 312, None, 1.2), (61.5, 190, None, 1.1), (63, 190, None, 1.3), (64.2, 290, None, 1.0), (66, 320, None, 1.05), (72, 380, None, 1.1), (73, 400, 205, 1.3),
       (74.4, 368, None, 1.4), (75.5, 390, None, 1.2), (76.4, 395, None, 1.15), (78, 330, None, 1.0), (79.8, 330, None, 1.0), (80, 404, 176, 2.2), (82.4, 404, 176, 2.4), (82.5, 292, None, .8), (88, 292, None, .72)]
HARD = {1.5, 2.5, 3.3, 4.0, 8.2, 10.0, 11.2, 12.7, 28.6, 30.2, 58, 60, 61.5, 64.2, 80, 82.5}
DARK = T.DARK[:4] + [(11.0, 0), (11.06, .85), (11.16, 0), (11.28, .6), (11.36, 0)] + T.DARK[4:7] + [(84.4, 0), (86.6, .45), (87.0, .97), (88, 1)]  # a última lâmpada apaga depois das coroas  # lâmpada pisca antes de todos avançarem  # cortes secos
def cam(t):
    def val(e, t):
        cx = e[1] if not isinstance(e[1], str) else at(X[e[1]], t); return cx, e[2], e[3]
    for e0, e1 in zip(CAM, CAM[1:]):
        if e0[0] <= t < e1[0]:
            a, b = val(e0, t), val(e1, t); u = 0. if e1[0] in HARD and False else ease((t - e0[0]) / (e1[0] - e0[0]))
            if e1[0] in HARD: u = 0.  # segura até o corte
            z = a[2] + (b[2] - a[2]) * u; cx = a[0] + (b[0] - a[0]) * u
            cy = (a[1] if a[1] is not None else cy_floor(a[2])) * (1 - u) + (b[1] if b[1] is not None else cy_floor(b[2])) * u
            return cx, cy, z
    return CAM[-1][1], cy_floor(CAM[-1][3]), CAM[-1][3]

# ---------- composição ----------
_VG = None
def vignette(w, h):
    global _VG
    if _VG is None:
        yy, xx = np.mgrid[0:h, 0:w]; dd = ((xx - w / 2) / (w * .62)) ** 2 + ((yy - h / 2) / (h * .6)) ** 2
        a = np.clip((dd - .45) * 200, 0, 170).astype(np.uint8); _VG = Image.fromarray(np.dstack([np.zeros_like(a)] * 3 + [a]), "RGBA")
    return _VG
def world(t):
    lk, gk, dk = (T.lerp_kf(T.MECH[m], t, 1)[0] for m in ("lever", "gate", "door"))
    im = hall(t, lever_k=lk, gate_k=0, door_k=dk).resize((WW * S, WH * S), Image.NEAREST)
    order = sorted("ABCD", key=lambda r: (-(Z[int(t * HZ)] if r == "B" else 0), {"B": 1, "D": 0, "A": 2, "C": 3}[r]))
    reveal = cl((t - 10.1) / 1.0, 0, 1) if 4 <= t < 12 else 1.  # Lefty surge do escuro quando a câmera chega
    for r in order:
        x, y, st = pos(r, t)
        if st in ("hide", "duct"): continue
        sp, dx, dy, ang = pose(r, t)
        zb = Z[int(t * HZ)] if r == "B" else 0.; dy -= int(zb * 10)
        if ang:
            big = Image.new("RGBA", (200, 260)); big.alpha_composite(sp, (30, 30)); sp = big.rotate(ang, center=(100, 140), resample=Image.NEAREST, expand=False)
            bb = sp.getbbox() or (0, 0, 1, 1); ox, oy = 100, bb[3] - 2
        else: ox, oy = 70, 188
        if r == "C" and reveal < 1:  # Lefty surge do escuro, silencioso
            k = .22 + .78 * reveal; a = np.array(sp, dtype=np.float32); a[..., :3] *= k; sp = Image.fromarray(a.astype(np.uint8), "RGBA")
        if zb > .05:  # faixa de trás: um pouco mais escuro
            a = np.array(sp, dtype=np.float32); a[..., :3] *= 1 - .28 * zb; sp = Image.fromarray(a.astype(np.uint8), "RGBA")
        im.alpha_composite(sp, (int(x * S - ox + dx), int((FLOOR + y) * S - oy + dy)))
    d = ImageDraw.Draw(im); eyes_in_duct(d, t)
    if 84.6 <= t < 88: [crown(d, r, t - 84.6 - .25 * j) for j, r in enumerate("CD")]
    if t >= 4 or True: wires(im, t)
    sh = effects(im, t)
    if gk > 0: g = Image.new("RGBA", (WW, WH)); gate(ImageDraw.Draw(g), gk); im.alpha_composite(g.resize(im.size, Image.NEAREST))
    dark = T.lerp_kf(DARK, t, 1)[0]
    if dark > 0: im.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, int(255 * min(1, dark)))))
    return im, sh
def rewind(a, t):  # 3.55-4.0: fita voltando (linhas, deslocamento, dessaturação)
    k = cl((t - 3.55) / .45, 0, 1); rr = np.random.default_rng(int(t * 100)); g = a.mean(axis=2, keepdims=True); a = (a * (1 - .7 * k) + g * .7 * k)
    for _ in range(8):
        y = rr.integers(0, a.shape[0] - 40); h = rr.integers(6, 40); a[y:y + h] = np.roll(a[y:y + h], int(rr.integers(-60, 60) * k), axis=1)
    a[::6] *= .55; return a
def frame(t, out=(1080, 1920)):
    im, sh = world(t); cx, cy, z = cam(t); W2, H2 = im.size; cw, ch = 180 * S / z, 320 * S / z; cx *= S; cy *= S
    cx += math.sin(t * 61) * sh * S * .6; cy += math.cos(t * 53) * sh * S * .4
    if cw > W2 or ch > H2:
        ox = -cl(cx - cw / 2, 0, W2 - cw) if cw <= W2 else (cw - W2) / 2; oy = (ch - H2) / 2 if ch > H2 else -cl(cy - ch / 2, 0, H2 - ch)
        bg = Image.new("RGBA", (int(cw) + 1, int(ch) + 1), "#000"); bg.alpha_composite(im, (int(ox), int(oy))); crop = bg
    else:
        x0 = cl(cx - cw / 2, 0, W2 - cw); y0 = cl(cy - ch / 2, 0, H2 - ch); crop = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    sm = crop.resize((360, 640), Image.NEAREST); sm.alpha_composite(vignette(360, 640))
    big = sm.convert("RGB").resize(out, Image.NEAREST)
    if 3.55 <= t < 4.0: big = Image.fromarray(rewind(np.asarray(big, dtype=np.float32), t).clip(0, 255).astype(np.uint8))
    if out == (1080, 1920): big.paste(V3.WM, (190, int(120 + 1580 * (.5 - .5 * math.cos(2 * math.pi * t / 15)))), V3.WM)
    return big

def render(path, t0=0., t1=DUR):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for n in range(int(t0 * FPS), int(t1 * FPS)): p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait(); print("ok", path)

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "sheet":
        ts = [float(v) for v in a[1:]]; sh = Image.new("RGB", (len(ts) * 272, 486), "#000")
        for i, t in enumerate(ts): sh.paste(frame(t, (270, 480)), (i * 272, 0))
        sh.save("sheet_v5.png"); print("ok")
    else: render(a[0] if a else "sml_v5.mp4", float(a[1]) if len(a) > 1 else 0., float(a[2]) if len(a) > 2 else DUR)
