"""OPERAÇÃO CUPIDO v9 — v8 (intacta) + braços com física: as mãos não teleportam entre poses, seguem com inércia
(mola criticamente amortecida, com leve atraso e acomodação), os cotovelos são recalculados por IK com ossos de tamanho fixo
e ficam sempre para fora/para baixo (sem dobrar ao contrário). Cortes de câmera / saltos de tempo reiniciam a mola."""
import math, sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cup_v8 as V8
from cup_v8 import K, pose, ik
import chars5 as C5
VT = K.VT
BBA = {"hold": ((-40, 96), (40, 112)), "point": ((-36, 128), (50, 92)), "up": ((-38, 72), (38, 72)), "none": ((-34, 132), (34, 132)), "grab": ((-30, 118), (46, 104)), "cover": ((-2, 84), (38, 128))}
FXA = {0: ((-38, 102), (-44, 120), (38, 100), (44, 118)), 1: ((-34, 94), (-24, 84), (34, 94), (52, 84)), 2: ((-42, 66), (-44, 44), (42, 66), (44, 44)), 3: ((-46, 92), (-62, 96), (38, 100), (44, 118)), 4: ((-42, 112), (-50, 146), (38, 100), (44, 118))}
KIND = {"TC": "chica"}
SM = {}  # estado da mola por personagem: (t, pos[], vel[])
OMEGA = 26.  # rigidez (rad/s): rápido o bastante para martelar, mas com peso
def _hands(w, kw):
    """-> (lista de pontos no espaço do sprite, tipo) ou None se o braço não é livre (guitarra, pose própria)"""
    if w == "BB":
        a = kw.get("arms", "hold"); a = BBA.get(a, a) if isinstance(a, str) else a
        if kw.get("balloon", True) and kw.get("arms", "hold") in ("hold", "point", "none"): return None  # balão preso à mão: deixa como está
        return [list(a[0]), list(a[1])], "bb"
    if w == "WX":
        a = kw.get("arm", 0); a = FXA.get(a, a); return [list(p) for p in a], "fox"
    if w == "TB" and (kw.get("pose") or kw.get("guitar")): return None
    a = kw.get("arm", 5 if w == "WC" else 0); a = C5.ARMP.get(a, a); k_ = 4 if w == "TC" else 0
    return [[a[1][0] + k_, a[1][1]], [a[3][0] - k_, a[3][1]]], KIND.get(w, "toy")  # mãos desenhadas (sem a correção da Chica)
MATCH = {}  # mão-alvo -> mão suavizada (para os objetos nas mãos acompanharem: martelo, cupcake, caneta, corda)
def spring(key, pts, t, advance=True):
    st = SM.get(key)
    if not advance: return st[2 - 1] if st and len(st[1]) == len(pts) else pts
    if not st or not (0 < t - st[0] < .1) or len(st[1]) != len(pts): SM[key] = (t, [list(p) for p in pts], [[0., 0.] for _ in pts]); return pts
    dt = t - st[0]; out, vel = [], []
    for p, (x, y), (vx, vy) in zip(pts, st[1], st[2]):
        for _ in range(2):  # 2 subpassos por quadro (estável)
            h = dt / 2; ax = OMEGA ** 2 * (p[0] - x) - 2 * OMEGA * vx; ay = OMEGA ** 2 * (p[1] - y) - 2 * OMEGA * vy
            vx += ax * h; vy += ay * h; x += vx * h; y += vy * h
        out.append([x, y]); vel.append([vx, vy])
    SM[key] = (t, out, vel); return out
def physics(act, t, advance=True):
    for a in act:
        w, kw = a["w"], a["kw"]; r = _hands(w, kw)
        if r is None: SM.pop(w, None); continue
        pts, kind = r; sm = spring(w, pts, t, advance)
        if advance:
            hs = (1, 3) if kind == "fox" else range(len(pts))
            for i in hs: MATCH[(round(pts[i][0]), round(pts[i][1]))] = tuple(sm[i])
        if kind == "bb": kw["arms"] = tuple((int(round(x)), int(round(y))) for x, y in sm)
        elif kind == "fox": kw["arm"] = tuple((int(round(x)), int(round(y))) for x, y in sm)
        else: kw["arm"] = pose(tuple(sm[0]), tuple(sm[1]), kind)
def hw9(x, f, y, h, crouch=0):
    h = MATCH.get((round(h[0]), round(h[1])), h); return x + h[0] * f, K.FL + y - 188 + h[1] + crouch
V8.hw = hw9
def world9(s):
    MATCH.clear(); physics(K.state(s)["act"], VT[0], True)  # 1ª passada: avança a mola
    st = K.state(s); physics(st["act"], VT[0], False); im = K.bg(*st["bg"]).copy()
    if "spots" in st and st["spots"][0] > 0: K.spots(im, st["spots"][0], s, st["spots"][1])
    if "spots3" in st: V8.spots3(im, st["spots3"], s)
    V8.layer8(im, st["back"])
    for a in sorted(st["act"], key=lambda a: a["z"]): K.put(im, a)
    V8.layer8(im, st["front"]); return im, st["cam"]
K.world = world9
T0, END, DUR, HOOK, vt, smap, state, CUTS = K.T0, K.END, K.DUR, K.HOOK, K.vt, K.smap, K.state, K.CUTS
if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "sheet":  # simula a mola a partir de 0.5 s antes de cada quadro, como no render
        ts = [float(v) for v in a[1:]]; cols = 8; rows = (len(ts) + cols - 1) // cols; sh = Image.new("RGB", (cols * 272, rows * 486), "#000")
        for i, t in enumerate(ts):
            for k in range(12, 0, -1): K.frame(t - k / 24, (270, 480))
            sh.paste(K.frame(t, (270, 480)), ((i % cols) * 272, (i // cols) * 486))
        sh.save("sheet_cup.png"); print("ok")
    else: K.render(a[0] if a else "cupido9.mp4")
