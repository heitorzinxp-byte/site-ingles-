"""Etapa 6 (refeita): montam -> fica ruim -> desmontam (x3); 4ª perfeita mas tomada errada -> PUF; BB raciocina e conserta na força."""
import sys, math, random, subprocess
import video_mg as V
from video_mg import W, H, BX, BY, FT, workshop, lamp, bubble, label, vign, wm, up6, rs, put, spr, frosting, tapefx
from chars_mg import cupcake, socket, plug, cable, puppet, bb
import rig_mg as R
from rig_mg import rig_body, rig_arms, mangle_img, assembled, ORDER, tool_rot
R.SEG = 25
SXP, SXY, SY_ = 80, 100, V.SY_
MX, MY = 84, BY
def cl(x, a=0., b=1.): return max(a, min(b, x))
def seg(t, a, b): return cl((t - a) / (b - a))
def ee(k): return .5 - .5 * math.cos(math.pi * cl(k))
def eo(k): k = cl(k); return 1 - (1 - k) ** 2
def eb(k): k = cl(k) - 1; return 1 + 2.7 * k ** 3 + 1.7 * k ** 2
EZ = {"e": ee, "o": eo, "l": cl, "i": lambda k: cl(k) ** 2, "b": eb, "s": lambda k: 0.}
def tr(keys, t):
    ev = lambda v: v(t) if callable(v) else v
    if t <= keys[0][0]: return ev(keys[0][1])
    for (t0, v0, *_), (t1, v1, *e) in zip(keys, keys[1:]):
        if t < t1:
            e = e[0] if e else "e"
            if e == "c": return ev(v1)
            k = EZ[e]((t - t0) / (t1 - t0)); a, b = ev(v0), ev(v1); return tuple(x + (y - x) * k for x, y in zip(a, b))
    return ev(keys[-1][1])
# ---------------- Mangle: peças com operações no tempo ----------------
CAN = assembled(MX, MY)
SC = {"head": (60, 189, 100), "armL": (70, 193, 80), "legL": (56, 192, -95), "armR": (100, 193, -80), "legR": (112, 192, 95), "torso": CAN["torso"]}
OPS = {p: [] for p in ORDER}; ALL = []; VAR = [(0, "on")]
def put_(p, tg, tp, bad=(0, 0, 0), slot=None):
    x, y, r = CAN[slot or p]; OPS[p].append(("put", tg, tp, (x + bad[0], y + bad[1], bad[2])))
def yank(p, ty, tl, h=16, dst=None): OPS[p].append(("yank", ty, tl, dst or SC[p], h))
def tw(ps, a, b, dx=0, dy=0, dr=0): [OPS[p].append(("tw", a, b, (dx, dy, dr))) for p in ps]
def fx(ps, a, b, fn): [OPS[p].append(("fx", a, b, fn)) for p in ps]
PARTS = ("legL", "legR", "armL", "armR", "head"); EVERY = PARTS + ("torso",)
def P(p, t):
    x, y, r = SC[p]; fxs = []
    for op in OPS[p]:
        k_, a, b = op[0], op[1], op[2]
        if t < a: break
        if k_ == "put":
            tx, ty, trr = op[3]
            if t < b: k = ee((t - a) / (b - a)); return (x + (tx - x) * k, y + (ty - y) * k - 16 * math.sin(math.pi * k), r + (trr - r) * k)
            x, y, r = tx, ty, trr
            if t < b + .12: y += 1.5 * math.sin(math.pi * (t - b) / .12)
        elif k_ == "yank":
            dx_, dy_, dr_ = op[3]; h = op[4]
            if t < a + .07: return (x, y - 4 * (t - a) / .07, r)
            if t < b: k = (t - a - .07) / (b - a - .07); return (x + (dx_ - x) * k, y - 4 + (dy_ - y + 4) * k - h * 4 * k * (1 - k), r + (dr_ - r) * k + 360 * eo(k))
            x, y, r = dx_, dy_, dr_
        elif k_ == "tw":
            k = seg(t, a, b); x, y, r = x + op[3][0] * k, y + op[3][1] * k, r + op[3][2] * k
        elif k_ == "fx" and t < b: fxs.append(op[3])
    for f in fxs: x, y, r = f(p, t, x, y, r)
    return (x, y, r)
def headvar(t):
    v = "on"
    for a, s in VAR:
        if t >= a: v = s
    return v
def mstate(t): return {p: P(p, t) for p in ORDER}
# --- 1ª Freddy (martelo-microfone): cabeça torta, braço de cabeça para baixo, cabeça gira
for p, a, b, bad in (("legL", 3.6, 3.85, (0, 0, 0)), ("legR", 3.95, 4.2, (0, 0, 0)), ("armL", 4.3, 4.55, (0, 0, 0)), ("armR", 4.65, 4.9, (0, 0, 180)), ("head", 5.0, 5.3, (2, 0, 26))): put_(p, a, b, bad)
for s in (5.58, 5.83, 6.08): tw(["head"], s, s + .04, 1, 1, 9)
fx(["head"], 6.8, 7.4, lambda p, t, x, y, r: (x, y, r + 720 * ee(seg(t, 6.8, 7.4))))
fx(["armR"], 6.8, 7.4, lambda p, t, x, y, r: (x, y, r + 40 * math.sin(t * 30)))
for p, a in (("head", 7.42), ("armR", 7.54), ("armL", 7.66), ("legR", 7.78), ("legL", 7.9)): yank(p, a, a + .3)
# --- 2ª Bonnie (chave inglesa): aperta demais o quadril -> perna vira hélice
for p, a, b, bad in (("head", 9.0, 9.25, (0, 0, 0)), ("armL", 9.35, 9.6, (0, 0, 0)), ("armR", 9.7, 9.95, (0, 0, 0)), ("legR", 10.05, 10.3, (0, 0, 0)), ("legL", 10.4, 10.65, (0, 0, 25))): put_(p, a, b, bad)
tw(["legL"], 10.8, 11.6, 0, 0, 135)
def lift(p, t, x, y, r):
    k = seg(t, 12.0, 12.45); up = 22 * ee(k) if t < 12.45 else 22 * (1 - seg(t, 12.45, 12.6) ** 2)
    return (x + 2 * math.sin(t * 40) * (t < 12.45), y - up, r + (2400 * seg(t, 11.95, 12.6) ** 2 if p == "legL" else 0))
fx(EVERY, 11.95, 12.6, lift)
for p, a in (("legL", 12.64), ("legR", 12.72), ("armR", 12.8), ("armL", 12.88), ("head", 12.96)): yank(p, a, a + .28)
# --- 3ª Chica (fita): cabeça ao contrário, braços trocados, anda de ré e derruba a caixa
for p, a, b, bad, sl in (("legL", 13.7, 13.95, (0, 0, 0), None), ("legR", 14.05, 14.3, (0, 0, 0), None), ("head", 14.4, 14.7, (0, 0, 0), None), ("armL", 14.8, 15.05, (0, 0, 0), "armR"), ("armR", 15.15, 15.4, (0, 0, 0), "armL")): put_(p, a, b, bad, sl)
VAR += [(14.4, "back"), (17.45, "on")]
tw(EVERY, 16.7, 17.25, -12); tw(EVERY, 17.3, 17.5, 12)
fx(["legL", "legR"], 16.7, 17.25, lambda p, t, x, y, r: (x, y - abs(2 * math.sin(t * 25)), r + 22 * math.sin(t * 25) * (1 if p == "legL" else -1)))
for p, a in (("head", 17.5), ("armL", 17.58), ("armR", 17.66), ("legR", 17.74), ("legL", 17.82)): yank(p, a, a + .28)
# --- 4ª em sincronia: fica perfeita -> tomada roxa sobrecarrega -> PUF (21,6)
A4 = {"bonnie": [("head", 18.45, 18.7), ("armL", 18.8, 19.05)], "chica": [("armR", 18.45, 18.7), ("legR", 18.8, 19.05)], "freddy": [("legL", 18.45, 18.7)]}
for v in A4.values(): [put_(p, a, b) for p, a, b in v]
tw(EVERY, 19.38, 19.42, 0, 1); tw(EVERY, 19.42, 19.5, 0, -1)
VAR += [(19.75, "glow"), (21.6, "off")]
def glitch(p, t, x, y, r):
    rr = random.Random(int(t * 30) * 7 + len(p)); return (x + rr.choice((-1, 0, 1)) * cl((t - 20) * 2), y, r + (rr.uniform(-8, 8) if p == "head" else 0) * cl((t - 20) * 2))
fx(EVERY, 20.0, 21.6, glitch)
for i, p in enumerate(PARTS): yank(p, 21.6, 22.15 + i * .05, 40)
# --- final: os quatro montam na força (com ferramentas certas) -> verde
FIN = {"bonnie": [("head", 28.6, 28.85), ("armL", 28.95, 29.2)], "chica": [("armR", 28.6, 28.85), ("legR", 28.95, 29.2)], "freddy": [("legL", 28.6, 28.85)]}
for v in FIN.values(): [put_(p, a, b) for p, a, b in v]
tw(EVERY, 29.9, 29.95, 0, 2); tw(EVERY, 29.95, 30.1, 0, -2)
VAR += [(28.6, "off"), (30.25, "happy"), (34.3, "on")]
tw(["armR"], 30.9, 31.15, 0, 0, -120); fx(["armR"], 31.15, 32.8, lambda p, t, x, y, r: (x, y, r + 25 * math.sin((t - 31.15) * 12))); tw(["armR"], 32.8, 33.05, 0, 0, 120)
fx(EVERY, 33.45, 33.75, lambda p, t, x, y, r: (x, y + (1 if int(t * 30) % 2 else 0), r))
# ---------------- personagens: trajetos (x, y, escala) ----------------
FS, BS, CS, PS, PS2 = (26, 258, .44), (16, 202, .38), (156, 258, .44), (150, 200, .44), (168, 200, .44)
WL, WR, FL = (50, 206, .42), (118, 206, .42), (36, 246, .46)
PATH = {"freddy": [(0, FS), (3.0, FS), (3.3, (16, 226, .43), "l"), (3.6, WL), (7.95, WL), (8.2, (16, 226, .43), "l"), (8.5, FS), (18.0, FS), (18.4, FL)],
        "bonnie": [(0, BS), (8.25, BS), (8.8, WL), (12.98, WL), (13.5, BS), (18.0, BS), (18.4, WL)],
        "chica": [(0, CS), (13.0, CS), (13.3, (150, 224, .43), "l"), (13.6, WR)],
        "puppet": [(0, PS), (13.15, PS), (13.6, PS2)]}
def where(n, t): return tr(PATH[n], t)
def moving(n, t): a, b = where(n, t - .02), where(n, t + .02); return math.hypot(a[0] - b[0], a[1] - b[1]) > .15
def fromS(X, Y, sc, sx, sy): return (X + (sx - 70) * sc, Y + (sy - 188) * sc)
def toS(X, Y, sc, p): return (70 + (p[0] - X) / sc, 188 + (p[1] - Y) / sc)
def rest(n, s, dy=0):
    def f(t): X, Y, sc = where(n, t); return fromS(X, Y, sc, 70 + s * 38, 148 + dy)
    return f
def up(n, s):
    def f(t): X, Y, sc = where(n, t); return fromS(X, Y, sc, 70 + s * 40, 52)
    return f
def Pc(p, dx=0, dy=0): return lambda t: (P(p, t)[0] + dx, P(p, t)[1] + dy)
def prog(n, s, evs, t0=None):
    """evs: ('put'|'yank', parte, a, b) ou ('key', tempo, pos, ease). Devolve lista de keys para tr()."""
    keys = [(t0 if t0 is not None else -1, rest(n, s))]
    for e in sorted(evs, key=lambda e: e[2] if e[0] != "key" else e[1]):
        if e[0] == "put": _, p, a, b = e; keys += [(a - .02, Pc(p)), (a, Pc(p), "e"), (b, Pc(p), "c"), (b + .08, Pc(p, 0, 2), "o")]
        elif e[0] == "yank": _, p, a, b = e; keys += [(a - .02, Pc(p)), (a, Pc(p), "e"), (a + .1, Pc(p), "c"), (a + .2, Pc(p, 10 * s, -6), "o")]
        else: keys.append(e[1:])
    return keys
def K(t, pos, e="e"): return ("key", t, pos, e)
def rel(n, dx, dy): return lambda t: (where(n, t)[0] + dx, where(n, t)[1] + dy)
def at(p, dx=0, dy=0): return Pc(p, dx, dy)
# ---------- programas de mãos (R = direita, L = esquerda) e ferramentas ----------
HP = {}
def build():
    f, b, c = "freddy", "bonnie", "chica"
    # 1ª Freddy: mão direita monta; mic na esquerda -> passa para a direita e martela 3x; aperta o nariz; desmonta
    ev = [("put", p, a, b_) for p, a, b_, _ in (("legL", 3.6, 3.85, 0), ("legR", 3.95, 4.2, 0), ("armL", 4.3, 4.55, 0), ("armR", 4.65, 4.9, 0), ("head", 5.0, 5.3, 0))]
    ev += [K(5.38, rel(f, -2, -40)), K(5.46, at("head", -4, -12))]
    for s in (5.58, 5.83, 6.08): ev += [K(s - .1, at("head", -8, -30), "e"), K(s, at("head", -1, -10), "i"), K(s + .1, at("head", -6, -20), "o")]
    ev += [K(6.2, up(f, 1)), K(6.4, up(f, 1)), K(6.5, at("torso", 0, -4), "o"), K(6.6, at("torso", 0, -4)), K(6.75, rel(f, 22, -46), "o"), K(7.3, rel(f, 22, -46))]
    ev += [("yank", p, a, a + .3) for p, a in (("head", 7.42), ("armR", 7.54), ("armL", 7.66), ("legR", 7.78), ("legL", 7.9))] + [K(8.1, rest(f, 1))]
    evL = [K(3.6, rest(f, -1)), K(5.3, rest(f, -1)), K(5.38, rel(f, -2, -40)), K(5.5, rest(f, -1, -10)), K(6.2, up(f, -1)), K(6.4, up(f, -1)), K(6.75, rel(f, -22, -46), "o"), K(7.3, rel(f, -22, -46)), K(7.5, rest(f, -1))]
    HP[f, 1] = (3.4, ev); HP[f, -1] = (3.4, evL)
    # 2ª Bonnie: pega a chave na caixa (esq.), passa p/ direita, gira o quadril 3 voltas, aperta o peito, segura quando voa, desmonta
    hip = lambda t: P("legL", t)[:2]
    ev = [("put", p, a, b_) for p, a, b_ in (("head", 9.0, 9.25), ("armL", 9.35, 9.6), ("armR", 9.7, 9.95), ("legR", 10.05, 10.3), ("legL", 10.4, 10.65))]
    ev += [K(10.72, rel(b, -4, -36))]
    crank = lambda t: (hip(t)[0] + 9 * math.cos(-1.57 + 6.283 * 3 * seg(t, 10.8, 11.6)), hip(t)[1] + 9 * math.sin(-1.57 + 6.283 * 3 * seg(t, 10.8, 11.6)))
    ev += [K(10.8, crank), K(11.6, crank, "c"), K(11.75, up(b, 1)), K(11.85, at("torso", 0, -4), "o"), K(11.95, at("torso", 2, 0)), K(12.6, at("torso", 2, 0), "c"), K(12.62, at("torso", 2, 0))]
    ev += [("yank", p, a, a + .28) for p, a in (("legL", 12.64), ("legR", 12.72), ("armR", 12.8), ("armL", 12.88), ("head", 12.96))]
    evL = [K(8.7, rest(b, -1)), K(8.85, (48, 186), "e"), K(8.95, (48, 182), "o"), K(9.15, rest(b, -1, -14)), K(10.6, rest(b, -1, -14)), K(10.72, rel(b, -4, -36)), K(10.85, rest(b, -1)),
           K(11.75, up(b, -1)), K(11.85, up(b, -1)), K(12.0, rel(b, -20, -50), "o"), K(12.6, rel(b, -20, -50)), K(12.8, rest(b, -1))]
    HP[b, 1] = (8.6, ev); HP[b, -1] = (8.6, evL)
    # 3ª Chica: monta com a esquerda; passa a fita p/ esquerda e enrola o tronco 2 voltas; comemora; aperta; desmonta rasgando a fita
    tor = lambda t: P("torso", t)[:2]
    wrap = lambda t: (tor(t)[0] + 15 * math.cos(6.283 * 2 * seg(t, 15.55, 16.3)), tor(t)[1] - 6 + 5 * math.sin(6.283 * 2 * seg(t, 15.55, 16.3)))
    ev = [("put", p, a, b_) for p, a, b_ in (("legL", 13.7, 13.95), ("legR", 14.05, 14.3), ("head", 14.4, 14.7), ("armL", 14.8, 15.05), ("armR", 15.15, 15.4))]
    ev += [K(15.48, rel(c, 4, -36)), K(15.55, wrap), K(16.3, wrap, "c"), K(16.45, up(c, -1), "o"), K(16.55, up(c, -1)), K(16.65, at("torso", 0, -4), "o"), K(16.75, at("torso", -4, -2)), K(17.25, at("torso", -4, -2), "c"), K(17.35, rel(c, -26, -44), "o"), K(17.45, at("torso", 0, -6))]
    ev += [("yank", p, a, a + .28) for p, a in (("head", 17.5), ("armL", 17.58), ("armR", 17.66), ("legR", 17.74), ("legL", 17.82))]
    evR = [K(13.6, rest(c, 1, -10)), K(15.4, rest(c, 1, -10)), K(15.48, rel(c, 4, -36)), K(15.6, rest(c, 1)), K(16.45, up(c, 1), "o"), K(16.55, up(c, 1)), K(16.75, rel(c, 22, -48), "o"), K(17.3, rel(c, 22, -48)), K(17.45, rest(c, 1))]
    HP[c, -1] = (13.5, ev); HP[c, 1] = (13.5, evR)
    # 4ª: sincronia (clique 18,7 / 19,05 / 19,4 todos empurram juntos) -> pose -> medo -> PUF
    for n, s, items in ((b, 1, A4[b]), (c, -1, A4[c]), (f, 1, A4[f])):
        e = [("put", p, a, b_) for p, a, b_ in items] + [K(19.3, at("torso", -6 * s, -2)), K(19.4, at("torso", -3 * s, 0), "o"), K(19.55, up(n, s), "b"), K(20.0, up(n, s)), K(20.15, rel(n, 18 * s, -50), "o"), K(21.6, rel(n, 18 * s, -50))]
        e += [K(21.75, rest(n, s, 20), "o")]
        e2 = [K(18.3, rest(n, -s)), K(19.45, rest(n, -s)), K(19.55, up(n, -s), "b"), K(20.0, up(n, -s)), K(20.15, rel(n, -18 * s, -50), "o"), K(21.6, rel(n, -18 * s, -50)), K(21.75, rest(n, -s, 20), "o")]
        HP[(n, s, "a4")] = (18.25, e); HP[(n, -s, "a4")] = (18.25, e2)
    # final: ferramentas saem da caixa, montam, usam (chave de fenda / óleo / alicate), empurram juntos
    TOOLS = {b: "screw", c: "oil", f: "pliers"}
    for n, s, items, use in ((b, 1, FIN[b], "head"), (c, -1, FIN[c], "legR"), (f, 1, FIN[f], "legL")):
        tgt = at(use, -2 * s, -6) if use == "head" else at(use, 0, 10)
        jig = lambda t, tgt=tgt: (tgt(t)[0] + 2 * math.sin(t * 30), tgt(t)[1] + 1.5 * math.cos(t * 30))
        e = [K(27.9, rest(n, s, 16)), K(28.2, rest(n, s))] + [("put", p, a, b_) for p, a, b_ in items] + [K(29.27, rel(n, 0, -38)), K(29.35, tgt), K(29.8, jig, "c"), K(29.85, at("torso", -6 * s, -2)), K(29.92, at("torso", -3 * s, 0), "o"), K(30.2, at("torso", -3 * s, 0))]
        e += [K(30.45, up(n, s), "b"), K(31.0, rel(n, 26 * s, -30)), K(33.2, rel(n, 26 * s, -30)), K(33.45, at("torso", 4 * s, 0), "o"), K(33.8, at("torso", 4 * s, 0)), K(34.3, rel(n, 18 * s, -50), "o"), K(35.21, up(n, s))]
        e2 = [K(27.9, rest(n, -s, 16)), K(28.2, rest(n, -s)), K(28.45, (46, 184) if n == b else rest(n, -s, -6)), K(28.5, rest(n, -s, -10)), K(29.2, rest(n, -s, -10)), K(29.27, rel(n, 0, -38)), K(29.4, rest(n, -s)), K(30.2, rest(n, -s)),
              K(30.45, up(n, -s), "b"), K(31.0, rel(n, -26 * s, -30)), K(33.2, rel(n, -26 * s, -30)), K(33.45, at("torso", -16 * s, 2), "o"), K(33.8, at("torso", -16 * s, 2)), K(34.3, rel(n, -18 * s, -50), "o"), K(35.21, up(n, -s))]
        HP[(n, s, "fin")] = (27.8, e); HP[(n, -s, "fin")] = (27.8, e2)
    return TOOLS
TOOLS = build()
def hand(n, s, t):
    tag = "fin" if t >= 27.8 else ("a4" if t >= 18.2 else None)
    if tag: t0, ev = HP[(n, s, tag)]
    else:
        t0, ev = HP.get((n, s), (None, None))
        if ev is None or t < t0 - .5 or t > {"freddy": 8.2, "bonnie": 13.3, "chica": 18.2}[n]: return rest(n, s)(t)
    return tr(prog(n, s, ev, t0), t)
def tools_of(n, t):
    """(ferramenta esq., ferramenta dir.) com ângulos."""
    if n == "freddy":
        if 3.0 <= t < 5.38: return ("mic", -20), None
        if 5.38 <= t < 8.3:
            ang = 0
            for s in (5.58, 5.83, 6.08):
                if s - .12 < t < s + .12: ang = -70 + 95 * eo(seg(t, s - .02, s)) if t < s else 25 - 40 * seg(t, s, s + .12)
            return None, ("mic", ang if t < 6.2 else -10)
        if 28.25 <= t < 29.3: return ("pliers", 10), None
        if 29.3 <= t < 30.3: return None, ("pliers", 90 + 15 * math.sin(t * 30))
    if n == "bonnie":
        if 8.95 <= t < 10.72: return ("wrench", 20), None
        if 10.72 <= t < 12.0: return None, ("wrench", (math.degrees(-1.57 + 6.283 * 3 * seg(t, 10.8, 11.6)) + 90) if t > 10.8 else 30)
        if 12.0 <= t < 13.3: return None, None
        if 28.25 <= t < 29.27: return ("screw", 10), None
        if 29.27 <= t < 30.3: return None, ("screw", 150 + 30 * math.sin(t * 25))
    if n == "chica":
        if 13.0 <= t < 15.48: return None, ("tape", 0)
        if 15.48 <= t < 16.4: return ("tape", (t - 15.5) * 900), None
        if 28.25 <= t < 29.27: return None, ("oil", -10)
        if 29.27 <= t < 30.3: return ("oil", 120 + 10 * math.sin(t * 20)), None
    return None, None
# ---------------- desenho em Full HD: fundo em pixel 6x, personagens a partir do sprite nativo ----------------
HI, LO = [None], [None]; HS = 6
def hflush():
    lo = LO[0]; HI[0].alpha_composite(lo.resize((W * HS, H * HS), Image.NEAREST)); lo.paste((0, 0, 0, 0), (0, 0, W, H))
def hires(img, f):
    w, h = img.size; B = img.resize((w * 4, h * 4), Image.NEAREST).resize((max(1, round(w * f)), max(1, round(h * f))), Image.LANCZOS)
    B.putalpha(B.getchannel("A").point(lambda v: 255 if v > 110 else 0)); return B
def hpaste(B, X, Y, sc, ax=70, ay=188, shadow=True):
    if shadow: ImageDraw.Draw(LO[0]).ellipse([X - 140 * sc * .2, Y - 2, X + 140 * sc * .2, Y + 2], fill=(0, 0, 0, 110))
    hflush(); HI[0].alpha_composite(B, (int(round((X - ax * sc) * HS)), int(round((Y - ay * sc) * HS))))
_HSP = {}
def hspr(fn, sc, **kw):
    k = (fn.__name__, round(sc, 3), tuple(sorted((a, str(b)) for a, b in kw.items())))
    if k not in _HSP: _HSP[k] = hires(fn(**kw), sc * HS)
    return _HSP[k]
def hcup(x, y, sc, *a, **kw):  # cupcake desenhado em 3x e ampliado 2x (mais definido)
    hflush(); L = Image.new("RGBA", (W * 3, H * 3)); cupcake(L, x * 3, y * 3, sc * 3, *a, **kw); HI[0].alpha_composite(L.resize((W * HS, H * HS), Image.NEAREST))
_BS = {}
def body_img(n, sc, **kw):
    k = (n, round(sc, 3), tuple(sorted(kw.items())))
    if k not in _BS: im, info = rig_body(n, **kw); _BS[k] = (hires(im, sc * HS), info)
    return _BS[k]
def paste(im, L, X, Y, sc): hpaste(L, X, Y, sc, shadow=False)
def mood_of(n, t):
    m = dict(mood="smile", eyes="on", jaw=0, crouch=0)
    sh = [(6.75, 7.4), (12.0, 12.6), (16.75, 17.35), (20.0, 21.6), (34.3, 36)]
    if any(a <= t < b for a, b in sh): m.update(mood="shock", jaw=4)
    if 21.6 <= t < 27.8: m.update(eyes="stun", crouch=int(14 * eo(seg(t, 21.6, 21.9)) - 14 * ee(seg(t, 27.4, 27.8))), mood="shock")
    if 30.3 <= t < 31.2: m.update(jaw=6, mood="shock")
    s_ = {"freddy": 1, "bonnie": 2, "chica": 3}[n]
    if m["eyes"] == "on" and (t * 1.0 + s_ * .37) % 3.1 < .12: m["eyes"] = "closed"
    return m
def toy_at(im, n, t, arms_out):
    X, Y, sc = where(n, t); hR, hL = hand(n, 1, t), hand(n, -1, t)
    work = abs(X - WL[0]) < 1 or abs(X - WR[0]) < 1 or (n == "freddy" and abs(X - FL[0]) < 1 and t >= 18.4)
    kw = mood_of(n, t)
    if work:  # alcance: agacha e dá passos laterais para a mão alcançar a peça (sem a peça "flutuar")
        s = 1 if X < 84 else -1; h = hR if s == 1 else hL; Rr = 2 * R.SEG * sc * .92
        shy0 = Y + (80 - 188) * sc
        if kw["crouch"] == 0: kw["crouch"] = int(cl((h[1] - shy0 - Rr * .85) / sc, 0, 26))
        if h[1] - shy0 < -Rr * .85: Y += max(-18, h[1] - shy0 + Rr * .85); shy0 = Y + (80 - 188) * sc  # fica na ponta dos pés
        shy = shy0 + kw["crouch"] * sc; dy = h[1] - shy; dxm = math.sqrt(max(0, Rr * Rr - dy * dy)); sx = X + s * 29 * sc
        if h[0] - sx > dxm: X += h[0] - sx - dxm
        elif h[0] - sx < -dxm: X += h[0] - sx + dxm
    if moving(n, t): kw["step"] = 1 if int(t * 10) % 2 else -1
    bdy, info = body_img(n, sc, **kw); bob = int(round(math.sin(t * 5 + len(n)))) if not moving(n, t) else -abs(int(round(math.sin(t * 31))))
    hpaste(bdy, X, Y + bob, sc); tl, tr_ = tools_of(n, t)
    A, _ = rig_arms(info, toS(X, Y + bob, sc, hL), toS(X, Y + bob, sc, hR), tl, tr_)
    arms_out.append((hires(A, sc * HS), X, Y + bob, sc))
FAILS = ((6.8, 7.9), (12.0, 13.1), (16.75, 17.9))
def laughing(t): return any(a + .15 <= t < b for a, b in FAILS)
def pup(im, t):
    X, Y, sc = where("puppet", t); k = {}
    if 18.25 <= t < 19.45:  # rege a contagem 1-2-3
        b = math.sin((t - 18.25) * math.pi / .35 * 1); k = dict(ra=((14, 18), (26, int(-4 - 10 * abs(b)))), la=((-14, 18), (-26, int(-4 - 10 * abs(b)))))
    elif 19.55 <= t < 20.0 or 30.3 <= t < 33.2: k = dict(ra=((14, 16), (20, -20)), la=((-14, 16), (-20, -20)))
    elif laughing(t): k = dict(ra=((-12, 18), (-30, 8 + int(4 * math.sin(t * 18)))), la=((-8, 24), (6, 40)))
    elif (20.0 <= t < 21.6) or t >= 34.3: k = dict(ra=((10, 20), (24, 4)), la=((-10, 20), (-24, 4)))
    tilt = -10 if 21.6 <= t < 27.8 else int(3 * math.sin(t * 2))
    hpaste(hspr(puppet, sc, eyes="pin", tilt=tilt, **k), X, Y + (10 if 21.6 <= t < 27.8 else 0), sc)
def poly_at(pts, k):
    L = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; d = k * sum(L)
    for (a, b), l in zip(zip(pts, pts[1:]), L):
        if d <= l: u = d / l if l else 0; return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
        d -= l
    return pts[-1]
def cable_pts(sx, ms):
    tx, ty, _ = ms["torso"]; return [(tx + 2, ty + 10), (tx - 2, BY + 4), (sx + 10, SY_ - 30), (sx + 2, SY_ - 20)]
def red_of(t):
    r = 0.
    for a, pk, b in ((6.55, .35, 7.6), (11.9, .55, 12.9), (16.7, .75, 17.6), (20.0, 1.0, 21.6)):
        if a <= t < b: r = pk * eo(seg(t, a, a + .4)) * (1 - seg(t, b - .4, b)) if b != 21.6 else pk * seg(t, a, b)
    return r
def toolbox(im, t):
    d = ImageDraw.Draw(im); x, y = 46, BY; tip = 0
    if 17.2 <= t < 17.6: tip = int(4 * math.sin(math.pi * seg(t, 17.2, 17.6)))
    lid = max(eo(seg(t, 8.8, 8.9)) * (1 - seg(t, 9.0, 9.1)), eo(seg(t, 28.2, 28.28)) * (1 - seg(t, 28.6, 28.7)), (1 - seg(t, 17.25, 17.6)) * (t >= 17.25), seg(t, 21.6, 21.7) * (1 - seg(t, 22.5, 23)))
    d.rectangle([x - 10 - tip, y - 12, x + 10 - tip, y], fill="#c03030", outline="#3a0808"); d.rectangle([x - 3 - tip, y - 8, x + 3 - tip, y - 5], fill="#ffe040", outline="#000")
    ly = y - 12 - 14 * lid; d.polygon([(x - 11 - tip, ly), (x + 11 - tip, ly - 6 * lid), (x + 11 - tip, ly - 3 - 6 * lid), (x - 11 - tip, ly - 3)], fill="#d84040", outline="#3a0808")
    if 17.25 <= t < 18.2:  # ferramentas espalhadas quando a Mangle derruba a caixa
        for i, nm in enumerate(("screw", "pliers")): T = tool_rot(nm, 80 + i * 30).resize((30, 30), Image.NEAREST); im.alpha_composite(T, (int(x - 30 - 10 * i * seg(t, 17.25, 17.5)), int(y - 22 + 6 * i)))
    if 28.2 <= t < 28.5:  # três ferramentas voam da caixa para as mãos
        for nm, n, s in (("screw", "bonnie", -1), ("oil", "chica", 1), ("pliers", "freddy", -1)):
            k = seg(t, 28.2, 28.45); hx, hy = hand(n, s, 28.45); px, py = x + (hx - x) * k, y - 12 + (hy - y + 12) * k - 30 * math.sin(math.pi * k)
            if k < 1: T = tool_rot(nm, k * 540).resize((30, 30), Image.NEAREST); im.alpha_composite(T, (int(px - 15), int(py - 15)))
def bench2(im):
    d = ImageDraw.Draw(im); d.rectangle([BX - 46, BY, BX + 46, BY + 6], fill="#9aa8b8", outline="#1a2230"); d.line([BX - 44, BY + 1, BX + 44, BY + 1], fill="#d8e0e8")
    d.rectangle([BX - 42, BY + 6, BX + 42, BY + 42], fill="#4a5a6e", outline="#1a2230"); [d.point((x, y), fill="#9aa8b8") for x in (BX - 39, BX + 39) for y in (BY + 9, BY + 39)]
    d.rectangle([BX - 42, BY + 42, BX - 36, BY + 54], fill="#2a3240"); d.rectangle([BX + 36, BY + 42, BX + 42, BY + 54], fill="#2a3240")
    socket(im, SXP, SY_, "circle"); socket(im, SXY, SY_, "tri")
def stand(im, ms):
    d = ImageDraw.Draw(im); tx, ty, _ = ms["torso"]; d.rectangle([MX - 2, ty + 4, MX + 1, BY], fill="#5a6a7e", outline="#1a2230"); d.rectangle([MX - 7, BY - 3, MX + 6, BY], fill="#3a4a5e", outline="#1a2230")
def tape_bands(im, t, ms):
    if not (15.55 <= t < 17.6): return
    d = ImageDraw.Draw(im); tx, ty, _ = ms["torso"]; n = int(cl(seg(t, 15.55, 16.3) * 4 + .99, 0, 4)); torn = seg(t, 17.35, 17.6)
    for i in range(n):
        y = ty - 10 + i * 5 + 40 * torn * torn; xo = 30 * torn * (1 if i % 2 else -1); d.rectangle([tx - 12 + xo, y, tx + 12 + xo, y + 2], fill="#b8bcc4", outline="#5a5e66")
def sparks(im, t, pts, a, b, col="#fff6a0"):
    if not (a <= t < b): return
    d = ImageDraw.Draw(im)
    for j in range(3):
        k = ((t - a) * 2.2 + j * .33) % 1; x, y = poly_at(pts, 1 - k); r = random.Random(int(t * 40) + j)
        for _ in range(4): d.line([x, y, x + r.randint(-4, 4), y + r.randint(-4, 4)], fill=col)
        d.rectangle([x - 1, y - 1, x + 1, y + 1], fill="#ffffff")
def boomx(im, k, cx, cy, sc=1.):
    if k <= 0 or k >= 1: return
    d = ImageDraw.Draw(im)
    for i, c in enumerate(("#ff8ad0", "#ffe040", "#8ad0ff", "#b08aff", "#ffffff")):
        a = i * 1.26 + .7; R_ = (8 + 46 * eo(k)) * sc * (1 - .5 * k); x, y = cx + 34 * sc * eo(k) * math.cos(a), cy - 14 * sc * k + 26 * sc * eo(k) * math.sin(a); d.ellipse([x - R_, y - R_, x + R_, y + R_], fill=c)
    R_ = (10 + 70 * eo(k)) * sc; d.ellipse([cx - R_, cy - R_, cx + R_, cy + R_], outline="#ffffff", width=3); r = random.Random(7)
    for i in range(24): a = r.uniform(0, 6.28); sp = r.uniform(30, 90) * sc; x, y = cx + math.cos(a) * sp * eo(k), cy + math.sin(a) * sp * eo(k) + 40 * k * k; d.rectangle([x, y, x + 2, y + 1], fill=r.choice(["#ffe040", "#5ad0ff", "#ffffff", "#e0306e"]))
def impact(im, x, y, k):  # estrelinha de impacto (martelada, clique)
    if not 0 < k < 1: return
    d = ImageDraw.Draw(im); R_ = 3 + 6 * k
    for a in range(0, 360, 45): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); d.line([x + c * R_ * .4, y + s * R_ * .4, x + c * R_, y + s * R_], fill="#ffffff")
from PIL import Image, ImageDraw
# ---------------- BB ----------------
BBK = [(0, (108, 112, .24)), (23.5, (108, 112, .24)), (24.1, (124, 262, .3), "l"), (24.9, (112, 262, .3)), (26.2, (112, 262, .3)), (26.4, (94, 262, .3)), (26.95, (94, 262, .3)), (27.15, (106, 262, .3), "o"), (27.5, (106, 262, .3)), (27.75, (108, 262, .3)), (32.4, (108, 262, .3)), (33.0, (108, 112, .24), "l")]
def bb_draw(im, t, front):
    x, y, sc = tr(BBK, t); jmp = 0
    if 23.5 <= t < 24.1: y -= 40 * math.sin(math.pi * seg(t, 23.5, 24.1))
    if 32.4 <= t < 33.0: y -= 50 * math.sin(math.pi * seg(t, 32.4, 33.0))
    isfront = 23.8 <= t < 32.7
    if isfront != front: return None
    kw = dict(arms="hold", sit=False); lean = 0
    if t < 23.5 or t >= 33.0: kw.update(sit=True, arms="none")
    if laughing(t): kw.update(mouth="open", arms="hold"); jmp = abs(int(4 * math.sin(t * 20)))
    if 26.4 <= t < 26.95: kw.update(arms="up"); lean = -6 - int(2 * math.sin(t * 50)); x += int(math.sin(t * 60))
    elif 26.95 <= t < 27.2: kw.update(arms="up"); lean = -10
    elif 27.2 <= t < 27.8: kw.update(arms="up")
    elif 30.3 <= t < 32.4: kw.update(arms="up"); jmp = int(6 * abs(math.sin(t * 7)))
    tr_ = tr(BBK, t + .03); kw["step"] = (1 if int(t * 10) % 2 else -1) if abs(tr_[0] - tr(BBK, t)[0]) > .1 and 24.1 <= t < 32.4 else 0
    hpaste(hspr(bb, sc, lean=lean, jump=jmp, **kw), x, y, sc); return (x, y, sc)
def plug_state(t, ms):
    """devolve ('in', socket_x) ou ('free', (x,y))."""
    if t < 26.95: return "in", SXP
    if t < 27.75:
        x, y, sc = tr(BBK, t); return "free", (x + 1, y - 64 * sc / .3 + 10)
    if t < 33.8: return "in", SXY
    if t < 34.3: k = seg(t, 33.8, 34.3); x = SXY + (SXP - SXY) * k; y = SY_ - 13 - 40 * math.sin(math.pi * k); return "free", (x, y)
    return "in", SXP
# ---------------- cena ----------------
def scene(t, hook_mode=False):
    ms = mstate(t); im = workshop(t); LO[0] = im; HI[0] = Image.new("RGBA", (W * HS, H * HS), "#000"); lamp(im, .08 * math.sin(t * .9), True, (MX, BY))
    bb_draw(im, t, False); arms_b, arms_f = [], []
    for n in sorted(("freddy", "bonnie", "chica"), key=lambda n: where(n, t)[1]):
        if where(n, t)[1] < 232: toy_at(im, n, t, arms_b)
    pup(im, t); bench2(im); toolbox(im, t); red = red_of(t); cxp, cyp = 120, BY
    if t < 21.6 or t >= 22.6:
        sq = 1 + .05 * math.sin(t * 40) * (red > .3) + .15 * red; j = int(round(math.sin(t * 70))) if red > .5 else 0
        hcup(cxp + j, cyp, .72 * (1 + .1 * red), sq, eyes="worry" if red > .2 else "on", t=t, red=red, mouth="o" if red > .2 else "smile")
        if red > .3:
            d = ImageDraw.Draw(im); k = (t * 3) % 1; d.text((cxp + 10 + 6 * k, cyp - 34 - 12 * k), "~", font=FT[10], fill=(255, 255, 255, int(255 * (1 - k))))
    stand(im, ms)
    hv = headvar(t)
    if hv == "glow" and 20.0 <= t < 21.6 and int(t * 14) % 3 == 0: hv = "off"
    st, v = plug_state(t, ms)
    if st == "in": cable(im, cable_pts(v, ms), 3)
    for A, X, Y, sc in arms_b: paste(im, A, X, Y, sc)  # quem está atrás da bancada: braços atrás da Mangle
    M, (x0, y0) = mangle_img(ms, MX, MY, hv, raw=True); hflush(); HI[0].alpha_composite(hires(M, R.MS * HS), (int(round(x0 * HS)), int(round(y0 * HS)))); tape_bands(im, t, ms)
    # cabo da Mangle + plugue + cupcake ligado na mesma tomada (medidor de sobrecarga)
    st, v = plug_state(t, ms); red = red_of(t); cxp, cyp = 120, BY
    if st == "in":
        pts = cable_pts(v, ms); cable(im, pts[2:], 3); plug(im, v, SY_ - 13)
        cable(im, [(cxp - 4, cyp + 1), (cxp - 8, BY + 12), (v + 8, SY_ - 16)], 1)
        if 21.6 > t >= 6.5 and red > .05: sparks(im, t, pts, 6.5, 21.6)
        if v == SXY and 27.75 <= t < 30.6: sparks(im, t, pts, 27.75, 30.6, "#7aff7a") if t > 30.0 else None
    else:
        px, py = v; tx, ty, _ = ms["torso"]; cable(im, [(tx + 2, ty + 10), (tx - 2, BY + 4), ((tx + px) / 2, max(BY + 20, py + 18)), (px, py + 8)], 3); plug(im, int(px), int(py))
    for n in sorted(("freddy", "bonnie", "chica"), key=lambda n: where(n, t)[1]):
        if where(n, t)[1] >= 232: toy_at(im, n, t, arms_f)
    for A, X, Y, sc in arms_f: paste(im, A, X, Y, sc)
    bb_draw(im, t, True)
    return im, ms
def fxs(im, t, ms):
    sk = 0; d = ImageDraw.Draw(im)
    hx, hy, _ = ms["head"]
    for s in (5.58, 5.83, 6.08): impact(im, hx - 2, hy - 14, seg(t, s, s + .15)); sk = 1 if s <= t < s + .06 else sk
    for s in (18.7, 19.05, 19.4, 28.85, 29.2, 29.92): impact(im, MX + (8 if s in (18.7, 28.85) else -8 if s in (19.05, 29.2) else 0), MY - 40, seg(t, s, s + .18)); sk = 1 if s <= t < s + .05 else sk
    if 12.6 <= t < 12.7: sk = 2
    if 17.25 <= t < 17.35: sk = 2
    if 21.6 <= t < 22.6: k = seg(t, 21.6, 21.95); boomx(im, k, 120, BY - 12, 1.3); im.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, int(230 * (1 - seg(t, 21.6, 21.7)))))); sk = int(5 * (1 - seg(t, 21.6, 22.2)))
    if 21.65 <= t < 27.8:  # glacê nos atingidos + estrelinhas de tontura
        for n in ("freddy", "bonnie", "chica"):
            X, Y, sc = where(n, t); hy_ = Y - 150 * sc
            for i in range(3): a = t * 4 + i * 2.09; d.rectangle([X + 12 * math.cos(a) - 1, hy_ - 6 + 3 * math.sin(a) - 1, X + 12 * math.cos(a) + 1, hy_ - 6 + 3 * math.sin(a) + 1], fill="#ffe040")
            d.ellipse([X - 8, hy_ - 2, X + 6, hy_ + 6], fill="#e0306e"); d.rectangle([X - 2, hy_ + 4, X, hy_ + 10], fill="#e0306e")
    for tb, x, y in LAND:
        k = seg(t, tb, tb + .3)
        if 0 < k < 1:
            for i in range(5): a = 3.14 + i * .78; r_ = 3 + 10 * eo(k); R_ = 3 * (1 - k) + 1; px, py = x + r_ * math.cos(a), y + 2 + r_ * .4 * math.sin(a); d.ellipse([px - R_, py - R_, px + R_, py + R_], fill=(220, 220, 230, int(220 * (1 - k))))
    if laughing(t):
        for x, y in ((where("puppet", t)[0], 118), (108, 70)):
            for sgn in (-1, 1): q = (t * 3 + (sgn > 0) * .5) % 1; d.ellipse([x + sgn * (10 + 6 * q) - 1, y + 10 * q - 2, x + sgn * (10 + 6 * q) + 1, y + 10 * q + 1], fill="#8ad0ff")
            for i in range(3): d.line([x + 12 + i * 3, y - 6 - i * 3, x + 15 + i * 3, y - 8 - i * 3], fill="#ffffff")
    # balões de ícone
    B = [(6.8, 7.4, [(26, 196), (16, 140), (150, 150)], "!"), (12.05, 12.6, [(26, 196), (152, 152), (150, 200)], "!"), (16.8, 17.35, [(26, 196), (16, 140), (168, 150)], "!"),
         (20.1, 21.6, [(30, 166), (50, 112), (118, 112)], "!"), (24.6, 25.2, [(112, 214)], "?"), (25.6, 26.2, [(112, 214)], "bulb"), (30.4, 31.2, [(30, 160), (50, 110), (118, 110)], "!"),
         (31.3, 33.2, [(30, 160), (50, 110), (118, 110), (160, 112)], "heart"), (34.35, 35.2, [(30, 166), (50, 112), (118, 112)], "!"), (7.4, 7.9, [(54, 112)], "?"), (12.65, 13.0, [(54, 112)], "?")]
    for a, b, pts, kind in B:
        if a <= t < b: [bubble(im, x, y - int(2 * abs(math.sin(t * 7 + x))), kind) for x, y in pts]
    if 25.0 <= t < 25.6:  # ícone: plugue triângulo ≠ tomada círculo
        x, y = 112, 210; d.ellipse([x - 16, y - 10, x + 16, y + 8], fill="#ffffff", outline="#120818"); d.polygon([(x - 10, y + 2), (x - 6, y - 6), (x - 2, y + 2)], fill="#e0b020"); d.ellipse([x + 2, y - 6, x + 10, y + 2], outline="#9040e0", width=2)
        d.line([x - 12, y - 7, x + 12, y + 5], fill="#e02020", width=2)
    if 25.8 <= t < 26.4:  # seta da roxa para a amarela
        k = seg(t, 25.8, 26.1); y = SY_ - 32
        for i in range(int(4 * k) + 1): xx = SXP + 4 + i * 4; d.rectangle([xx, y, xx + 1, y + 1], fill="#ffffff")
        if k >= 1: d.polygon([(SXY - 2, y - 3), (SXY + 2, y), (SXY - 2, y + 3)], fill="#ffffff")
    if 26.4 <= t < 26.95:  # força: linhas de esforço
        x, y, sc = tr(BBK, t); [d.line([x + 14 + i * 3, y - 40 + i * 6, x + 18 + i * 3, y - 42 + i * 6], fill="#ffffff") for i in range(3)]
    if 26.95 <= t < 27.15: impact(im, SXP, SY_ - 14, seg(t, 26.95, 27.15)); sk = 2 if t < 27.02 else sk
    if 27.75 <= t < 27.95: impact(im, SXY, SY_ - 14, seg(t, 27.75, 27.95)); d.ellipse([SXY - 14, SY_ - 28, SXY + 14, SY_], outline="#7aff7a")
    if 30.25 <= t < 30.6: im.alpha_composite(Image.new("RGBA", im.size, (120, 255, 120, int(90 * (1 - seg(t, 30.25, 30.6))))))
    if 31.2 <= t < 33.2:  # joinhas
        for x, y in ((40, 100), (66, 92), (110, 96), (140, 104)):
            yy = y - int(3 * abs(math.sin(t * 6 + x))); d.ellipse([x - 9, yy - 9, x + 9, yy + 7], fill="#ffffff", outline="#120818"); d.rectangle([x - 4, yy - 2, x + 3, yy + 4], fill="#e6dabe", outline="#5a4a2a"); d.rectangle([x - 3, yy - 8, x, yy - 2], fill="#e6dabe", outline="#5a4a2a")
    if 33.75 <= t < 33.85: impact(im, SXY, SY_ - 14, seg(t, 33.75, 33.85)); sk = 2
    if 34.25 <= t < 34.45: impact(im, SXP, SY_ - 14, seg(t, 34.25, 34.45)); sk = 1
    if 33.45 <= t < 33.8: [d.line([MX + s * 26, 160, MX + s * 32, 156], fill="#ffffff") for s in (-1, 1)]
    return sk
LBL = []
def frame(t):
    im, ms = scene(t); sk = fxs(im, t, ms)
    for a, s in LBL:
        k = t - a
        if 0 <= k < 1.4: label(im, s, (12 if len(s) > 3 else 20) + int(8 * max(0, 1 - k * 5)))
    return im, sk
def shake(im, amt, t):
    if amt <= 0: return im
    r = random.Random(int(t * 97)); o = (r.randint(-amt, amt), r.randint(-amt, amt)); im2 = Image.new("RGBA", im.size, "#000"); im2.alpha_composite(im, o); return im2
CAM = [(6.8, MX, 150, .9), (12.0, MX, 140, .7), (16.75, MX - 6, 150, .7), (20.0, MX + 10, 175, 1.6), (25.0, 104, 232, 1.2), (26.4, 88, 228, .8), (30.25, MX, 150, .9), (33.45, MX, 165, .5)]
def cam(t):
    z, cx, cy = 1., W / 2, H / 2
    for a, x, y, d in CAM:
        if a <= t < a + d: k = eo(seg(t, a, a + .12)) * (1 - ee(seg(t, a + d - .25, a + d))); z = 1 + .32 * k; cx += (x - cx) * k; cy += (y - cy) * k
    return z, cx, cy
LAND = sorted([(op[2], op[3][0], op[3][1]) for p in PARTS for op in OPS[p] if op[0] in ("put", "yank")])
DUR = 50.; LIKE = 4.5; KT = (36 - 3) / (DUR - 3)
def tin(t): return t if t < 3 else 3 + (t - 3) * KT
from PIL import ImageFont
WMI = Image.new("RGBA", (700, 120)); _d = ImageDraw.Draw(WMI); _f = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf", 60); _w = _d.textlength("heitorzinxp", font=_f)
_d.text(((700 - _w) / 2 + 3, 33), "heitorzinxp", font=_f, fill=(0, 0, 0, 35)); _d.text(((700 - _w) / 2, 30), "heitorzinxp", font=_f, fill=(255, 255, 255, 55))
FG = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf", 44)
def like_mg(k, t_out):  # final padrão: Mangle consertada CLICA no like e no inscrever; botão de OURO "heitorzinxp" no meio, em cima
    im = workshop(t_out); LO[0] = im; HI[0] = Image.new("RGBA", (W * HS, H * HS), "#000"); im.alpha_composite(Image.new("RGBA", im.size, (6, 4, 12, 150)))
    d = ImageDraw.Draw(im); lk, sb = k > 1.25, k > 2.45; bx, sx, by = 32, 148, 200; pl = int(2 * math.sin(k * 10))
    for cx_ in (68, 112): [d.ellipse([cx_ - 1, yy, cx_ + 2, yy + 3], outline="#c8b060") for yy in range(0, 112, 4)]
    gx, gy, o = 90, 120, 0; d.rounded_rectangle([gx - 36, gy - 9 + 2, gx + 36, gy + 9 + 2], 4, fill="#5a3a00"); d.rounded_rectangle([gx - 36, gy - 9, gx + 36, gy + 9], 4, fill="#e8b818", outline="#6a4400", width=1)
    d.line([gx - 32, gy - 7, gx + 32, gy - 7], fill="#fff4a0"); q = gx - 32 + int((k * 50) % 64); d.line([q, gy - 7, q - 4, gy + 7], fill="#fffbe0", width=2)
    if not lk: d.rectangle([bx - 22 - pl, by - 18 - pl, bx + 22 + pl, by + 18 + pl], outline="#ffe040")
    elif not sb: d.rectangle([sx - 26 - pl, by - 18 - pl, sx + 26 + pl, by + 18 + pl], outline="#ffe040")
    pr = 3 if 1.15 < k < 1.45 else 0; d.rectangle([bx - 19, by - 16 + pr, bx + 19, by + 16], fill="#2f6bff" if lk else "#1d1a26", outline="#fff", width=2)
    d.rectangle([bx - 10, by - 1 + pr, bx - 5, by + 10], fill="#fff"); d.polygon([(bx - 3, by - 1 + pr), (bx + 1, by - 11 + pr), (bx + 5, by - 9 + pr), (bx + 3, by - 3 + pr), (bx + 10, by - 3 + pr), (bx + 10, by + 10), (bx - 3, by + 10)], fill="#fff")
    pr = 3 if 2.35 < k < 2.65 else 0; d.rectangle([sx - 24, by - 16 + pr, sx + 24, by + 16], fill="#5a5a66" if sb else "#ff2a2a", outline="#fff", width=2)
    if sb: w_ = int(3 * math.sin(k * 30)); d.ellipse([sx - 7 + w_, by - 9, sx + 7 + w_, by + 6], fill="#ffd84a"); d.rectangle([sx - 9 + w_, by + 3, sx + 9 + w_, by + 7], fill="#ffd84a"); d.ellipse([sx - 2 + w_, by + 7, sx + 2 + w_, by + 10], fill="#ffd84a")
    else: d.polygon([(sx - 8, by - 9), (sx - 8, by + 9), (sx + 9, by)], fill="#fff")
    for c_, on, k0 in ((bx, lk, 1.25), (sx, sb, 2.45)):
        if on and k - k0 < .4: impact(im, c_, by, (k - k0) / .4)
    # Mangle consertada anda até cada botão e aperta com a mão
    mx = tr([(0, (90,)), (.5, (90,)), (1.0, (64,)), (1.6, (64,)), (2.1, (116,)), (36, (104,))], k)[0]; walk = (.5 < k < 1.0) or (1.6 < k < 2.1)
    hop = -abs(int(8 * math.sin((k - 2.9) * 7))) if k > 2.9 else 0
    aL = 38 * math.sin(math.pi * seg(k, 1.0, 1.5)); aR = -38 * math.sin(math.pi * seg(k, 2.2, 2.7)) + (-110 + 25 * math.sin(k * 12) if k > 2.9 else 0) * seg(k, 2.8, 3.0)
    R.MS = .6; MYl = 252 + hop; st = assembled(mx, MYl)
    for p, rr in (("armL", aL), ("armR", aR), ("legL", 14 * math.sin(k * 20) * walk), ("legR", -14 * math.sin(k * 20) * walk)): x_, y_, _ = st[p]; st[p] = (x_, y_, rr)
    M, (x0, y0) = mangle_img(st, mx, MYl, "happy", wires=False, raw=True); hflush(); HI[0].alpha_composite(hires(M, R.MS * HS), (int(round(x0 * HS)), int(round(y0 * HS)))); R.MS = .46
    d2 = ImageDraw.Draw(HI[0]); d2.text((gx * HS, gy * HS + 2), "heitorzinxp", font=FG, fill="#4a2a00", anchor="mm")
    return HI[0]
def render(t_out):
    if t_out >= DUR:
        hi = like_mg(t_out - DUR, t_out)
        hi.paste(WMI, (190, int(120 + 1580 * (.5 - .5 * math.cos(2 * math.pi * t_out / 15)))), WMI); return hi
    t = tin(t_out)
    if t < 1.2: im, sk = frame(20.4 + t)
    elif t < 2.0:  # gancho: explosão mais forte e rápida
        im, sk = frame(21.6 + (t - 1.2)); k = (t - 1.2) / .8; boomx(im, (t - 1.2) / .3, 120, 200, 1.6); frosting(im, min(1, k * 3)); sk = int(6 * max(0, 1 - k * 1.5))
    elif t < 2.6: im, sk = frame(22.0 - (t - 2.0) / .6 * 19.0); tapefx(im, t); sk = 0
    elif t < 3.0: im, sk = frame(3.0)
    elif t >= 35.2: im, sk = frame(19.6 + (t - 35.2))
    else: im, sk = frame(t)
    hflush(); HI[0] = shake(HI[0], sk * HS, t); z, cx, cy = cam(t)
    if z > 1.001:
        w, h = W * HS / z, H * HS / z; x0 = cl(cx * HS - w / 2, 0, W * HS - w); y0 = cl(cy * HS - h / 2, 0, H * HS - h); HI[0] = HI[0].crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W * HS, H * HS), Image.LANCZOS)
    vign(LO[0]); hflush(); HI[0].paste(WMI, (190, int(120 + 1580 * (.5 - .5 * math.cos(2 * math.pi * t_out / 15)))), WMI); return HI[0]
EVENTS = dict(clicks=[3.85, 4.2, 4.55, 4.9, 5.3, 9.25, 9.6, 9.95, 10.3, 10.65, 13.95, 14.3, 14.7, 15.05, 15.4, 18.7, 19.05, 19.4, 28.85, 29.2, 29.92],
              hammer=[5.58, 5.83, 6.08], yank=[7.42, 7.54, 7.66, 7.78, 7.9, 12.64, 12.72, 12.8, 12.88, 12.96, 17.5, 17.58, 17.66, 17.74, 17.82],
              boot=[6.5, 11.85, 16.65, 19.75, 30.25], whistle=[(6.7, .7), (12.0, .6), (16.8, .7), (20.0, 1.6)], puf=[21.6], crank=(10.8, 11.6), prop=(11.95, 12.6), thud=[12.6], tape=(15.55, 16.3),
              bump=[17.25], pop=[26.95, 33.8], plugin=[27.75, 34.3], tools=[28.2], hug=[33.45])
if __name__ == "__main__":
    if len(sys.argv) > 1:
        ts = [float(x) for x in sys.argv[1].split(",")]; sh = Image.new("RGB", (360 * len(ts), 640))
        for i, tt in enumerate(ts): sh.paste(render(tt).convert("RGB").resize((360, 640), Image.LANCZOS), (i * 360, 0))
        sh.save(sys.argv[2] if len(sys.argv) > 2 else "q.png"); print("ok"); sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "18", "-tune", "animation", "-pix_fmt", "yuv420p", "mg_sem_audio.mp4"], stdin=subprocess.PIPE)
    for n in range(int((DUR + LIKE) * 30)): ff.stdin.write(render(n / 30).convert("RGB").tobytes())
    ff.stdin.close(); ff.wait(); print("ok")
