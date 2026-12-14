"""GF+Gregory vs Bonnie+Chica — Etapa 1: sprites 140x200, pés em (70,188)."""
import os, sys
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "fvf"))
from chars_fnaf1 import SE, SR, finish, flip, _ik, _clamp
import numpy as np
def polish(L, grain=10, seed=0):
    a = np.array(L).astype(float); al = a[..., 3] > 0; r = np.random.default_rng(seed)
    up = np.zeros_like(al); up[2:, 2:] = al[:-2, :-2]; dn = np.zeros_like(al); dn[:-2, :-2] = al[2:, 2:]
    rim = al & ~up; sh = al & ~dn
    a[..., :3][rim] = np.minimum(255, a[..., :3][rim] * 1.22 + 12); a[..., :3][sh & ~rim] *= .72
    if grain: n = r.normal(0, grain, al.shape); n = (n + np.roll(n, 1, 0) + np.roll(n, 1, 1)) / 2; a[..., :3] += n[..., None] * al[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).copy()
MT = ("#3a3a42", "#70707c", "#b0b0bc"); BK = ("#08080a", "#1c1a20", "#3a3840")
def _legs(d, cx, y0, step, col, foot, knee=MT, claws=None, toe=None):
    for s in (-1, 1):
        fx = cx + s * 13 + s * step * 6; ty = 186 - (4 if step and s == (1 if step > 0 else -1) else 0)
        SR(d, [cx + s * 13 - 9, 136 + y0, cx + s * 13 + 9, 156 + y0], col); SE(d, [cx + s * 13 - 6, 154 + y0, cx + s * 13 + 6, 162 + y0], knee, 1)
        SR(d, [fx - 8, 160 + y0 // 2, fx + 8, ty - 6], col); SE(d, [fx - 14, ty - 10, fx + 14, ty + 2], foot, 2)
        for t in (-7, 0, 7): d.line([fx + t, ty - 8, fx + t, ty - 2], fill=foot[0])
        if claws:
            for t in (-9, 0, 9): d.polygon([(fx + t - 2, ty), (fx + t + 2, ty), (fx + t, ty + 4)], fill=claws)
def _arm(d, sh, el, ha, col, hand, cuff=None):
    d.line([sh, el], fill=col[0], width=15); d.line([sh, el], fill=col[1], width=11); d.line([el, ha], fill=col[0], width=13); d.line([el, ha], fill=col[1], width=9)
    SE(d, [el[0] - 4, el[1] - 4, el[0] + 4, el[1] + 4], MT, 1)
    if cuff: d.line([(lambda a, b: (a[0] + (b[0] - a[0]) * .7, a[1] + (b[1] - a[1]) * .7))(el, ha), ha], fill=BK[1], width=12); [d.point((ha[0] + o, ha[1] - 4), fill=MT[2]) for o in (-3, 0, 3)]
    SE(d, [ha[0] - 9, ha[1] - 7, ha[0] + 9, ha[1] + 10], hand, 2)
    for t in (-5, 0, 5): d.line([ha[0] + t, ha[1] + 3, ha[0] + t, ha[1] + 9], fill=hand[0])
def _eyes(d, hx, hy, iris, mode, rim=BK[0], dx=10, w=7):
    for s in (-1, 1):
        ex = hx + s * dx
        d.ellipse([ex - w - 1, hy - 8, ex + w + 1, hy + 7], fill=rim)
        if mode == "off": continue
        d.ellipse([ex - w + 1, hy - 6, ex + w - 1, hy + 5], fill="#000" if mode == "glow" else "#f4f2ee")
        if mode == "stun": d.line([ex - 4, hy - 4, ex + 4, hy + 3], fill="#ffe040", width=2); d.line([ex + 4, hy - 4, ex - 4, hy + 3], fill="#ffe040", width=2); continue
        c = "#ffffff" if mode == "glow" else iris; d.ellipse([ex - 3, hy - 3, ex + 3, hy + 3], fill=c); d.point((ex, hy), fill="#000" if mode != "glow" else "#fff"); d.point((ex - 1, hy - 2), fill="#fff")
# ---------------- GLAMROCK FREDDY ----------------
GO = ("#a8501a", "#e08a2c", "#f6b45a"); GC = ("#c09a6a", "#ecd2a0", "#fff0cc"); GR = ("#8a1a18", "#c8302a", "#f06a50"); CY = "#3ae0d8"
def gfreddy(step=0, lean=0, crouch=0, arm=0, hatch=0, eyes="on", jaw=0, tilt=0, low=False, greg=False, carry=False):
    """arm: 0 normal, 1 bloqueio (braços à frente), 2 joinha, 3 carregando. hatch 0..1 barriga aberta. low: bateria baixa (luz vermelha)"""
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = crouch
    for s in (-1, 1):  # pernas: coxa laranja, canela vermelha com remendo creme, pé creme com garras ciano
        fx = cx + s * 14 + s * step * 6; ty = 186 - (4 if step and s == (1 if step > 0 else -1) else 0)
        SR(d, [cx + s * 14 - 9, 132 + y0, cx + s * 14 + 9, 152 + y0], GO); SE(d, [cx + s * 14 - 6, 150 + y0, cx + s * 14 + 6, 158 + y0], MT, 1)
        SR(d, [fx - 10, 156 + y0 // 2, fx + 10, ty - 8], GR); d.rectangle([fx - 4, ty - 14, fx + 4, ty - 9], fill=GC[1])
        SE(d, [fx - 15, ty - 11, fx + 15, ty + 2], GC, 2)
        for t in (-8, 0, 8): d.line([fx + t, ty - 9, fx + t, ty - 2], fill=GC[0]); d.polygon([(fx + t - 2, ty), (fx + t + 2, ty), (fx + t, ty + 4)], fill=CY)
    SR(d, [cx - 21, 120 + y0, cx + 21, 140 + y0], GO); d.line([cx - 16, 123 + y0, cx + 16, 123 + y0], fill=BK[1])  # pélvis
    d.rectangle([cx - 13, 112 + y0, cx + 13, 124 + y0], fill=MT[0]); [d.line([cx - 12, y + y0, cx + 12, y + y0], fill=MT[1]) for y in (115, 119)]  # cintura mecânica
    d.polygon([(cx - 34, 70 + y0), (cx + 34, 70 + y0), (cx + 26, 104 + y0), (cx + 16, 116 + y0), (cx - 16, 116 + y0), (cx - 26, 104 + y0)], fill=GO[1])  # tronco em V
    d.polygon([(cx + 34, 70 + y0), (cx + 26, 104 + y0), (cx + 16, 116 + y0), (cx + 10, 116 + y0), (cx + 22, 100 + y0), (cx + 28, 72 + y0)], fill=GO[0])
    d.line([cx - 32, 72 + y0, cx - 24, 102 + y0], fill=GO[2], width=2)
    bel = [cx - 18, 74 + y0, cx + 18, 112 + y0]
    if hatch < .05: SE(d, bel, GC, 3); d.polygon([(cx + 3, 84 + y0), (cx - 9, 100 + y0), (cx - 1, 100 + y0), (cx - 6, 114 + y0), (cx + 9, 94 + y0), (cx + 1, 94 + y0), (cx + 7, 84 + y0)], fill=CY); d.line([cx - 12, 112 + y0, cx + 12, 112 + y0], fill=GC[0])
    else:
        SE(d, bel, (BK[0], "#140a06", "#2a1a10"), 2); d.ellipse([cx - 13, 84 + y0, cx + 13, 114 + y0], fill="#0a0604")  # cavidade
        if greg: g = gregory(arms="hold", eyes="wide", mouth="flat").crop((44, 80, 96, 140)).resize((26, 30), Image.NEAREST); L.alpha_composite(g, (cx - 13, 86 + y0))
        hw = int(18 * (1 - hatch)); d.polygon([(cx - 18, 118 + y0), (cx + 18, 118 + y0), (cx + 18 + hw // 2, 118 + y0 + 22 * hatch), (cx - 18 - hw // 2, 118 + y0 + 22 * hatch)], fill=GC[0])  # porta abaixada
        d.line([cx - 18, 118 + y0, cx + 18, 118 + y0], fill=MT[2])
        for s in (-1, 1): d.line([cx + s * 18, 80 + y0, cx + s * 18, 116 + y0], fill=CY)
    if low: d.ellipse([cx - 3, 70 + y0, cx + 3, 76 + y0], fill="#ff2020")
    if carry:
        g = gregory(arms="hold", eyes="wide", mouth="open", step=step).crop((40, 62, 100, 190)); g = g.resize((48, 102), Image.NEAREST); L.alpha_composite(g, (cx - 24 + 4, 60 + y0))
    shL, shR = (cx - 28, 78 + y0), (cx + 28, 78 + y0)
    P = {0: ((cx - 38, 102), (cx - 40, 124), (cx + 38, 102), (cx + 40, 124)), 1: ((cx - 30, 98), (cx - 8, 92), (cx + 30, 98), (cx + 8, 92)),
         2: ((cx - 38, 102), (cx - 40, 124), (cx + 42, 86), (cx + 40, 66)), 3: ((cx - 32, 100), (cx - 12, 106), (cx + 32, 100), (cx + 12, 106))}[arm]
    _arm(d, shL, (P[0][0], P[0][1] + y0), (P[1][0], P[1][1] + y0), GO, GC, True); _arm(d, shR, (P[2][0], P[2][1] + y0), (P[3][0], P[3][1] + y0), GO, GC, True)
    if arm == 2: d.rectangle([cx + 38, 54 + y0, cx + 42, 62 + y0], fill=GC[1])  # polegar
    for s in (-1, 1): d.polygon([(cx + s * 16, 66 + y0), (cx + s * 40, 68 + y0), (cx + s * 36, 84 + y0), (cx + s * 22, 80 + y0)], fill=GR[1]); d.line([cx + s * 18, 67 + y0, cx + s * 38, 69 + y0], fill=GR[2], width=2)  # ombreiras
    d.polygon([(cx - 13, 62 + y0), (cx - 2, 67 + y0), (cx - 13, 72 + y0)], fill=BK[1]); d.polygon([(cx + 13, 62 + y0), (cx + 2, 67 + y0), (cx + 13, 72 + y0)], fill=BK[1]); d.rectangle([cx - 3, 64 + y0, cx + 3, 70 + y0], fill=BK[2])
    hx, hy = cx + tilt, 38 + y0
    for s in (-1, 1): SE(d, [hx + s * 22 - 9, hy - 24, hx + s * 22 + 9, hy - 6], GO, 2); d.ellipse([hx + s * 22 - 5, hy - 20, hx + s * 22 + 5, hy - 10], fill=GC[1])
    d.arc([hx + 26, hy - 10, hx + 32, hy - 2], 0, 360, fill=GR[1])  # brinco
    SE(d, [hx - 24, hy - 22, hx + 24, hy + 20], GO, 4)
    d.polygon([(hx - 22, hy - 8), (hx - 8, hy - 16), (hx, hy - 10), (hx + 8, hy - 16), (hx + 22, hy - 8), (hx + 20, hy + 4), (hx, hy + 2), (hx - 20, hy + 4)], fill=GR[1])  # pintura vermelha
    d.polygon([(hx - 19, hy - 7), (hx - 8, hy - 13), (hx, hy - 8), (hx + 8, hy - 13), (hx + 19, hy - 7), (hx + 17, hy + 2), (hx, hy), (hx - 17, hy + 2)], fill=CY)  # máscara ciano
    _eyes(d, hx, hy - 4, "#3a8ae0", eyes, BK[0], 9, 6)
    jy = jaw; SE(d, [hx - 15, hy + 8 + jy, hx + 15, hy + 24 + jy], GC, 2); d.rectangle([hx - 11, hy + 10 + jy, hx + 11, hy + 13 + jy], fill="#2a0c08")
    for t in (-8, 8): d.polygon([(hx + t - 2, hy + 10 + jy), (hx + t + 2, hy + 10 + jy), (hx + t, hy + 14 + jy)], fill="#f4efe6")
    SE(d, [hx - 16, hy, hx + 16, hy + 12], GC, 2); d.rectangle([hx - 1, hy + 15 + jy, hx + 1, hy + 23 + jy], fill=CY)  # faixa ciano do queixo
    for t in (-7, 7): d.polygon([(hx + t - 2, hy + 10), (hx + t + 2, hy + 10), (hx + t, hy + 14)], fill="#f4efe6")
    SE(d, [hx - 5, hy, hx + 5, hy + 5], BK, 1)
    d.rectangle([hx - 13, hy - 22, hx + 13, hy - 20], fill=BK[1]); SR(d, [hx - 8, hy - 38, hx + 8, hy - 21], BK, 1); d.rectangle([hx - 8, hy - 26, hx + 8, hy - 23], fill=CY)  # cartola
    return finish(polish(L, 4, 1), 41, 40)
# ---------------- GREGORY ----------------
SKN = ("#c88a66", "#f0c0a0", "#ffdcc4"); HR = ("#5a2a10", "#8a4a20", "#b87038"); PL = ("#14204a", "#22346e", "#34509a"); SH = ("#7a6248", "#a8896a", "#c8ab8a")
def gregory(step=0, lean=0, arms="idle", eyes="normal", mouth="flat", run=False, jump=0):
    """arms: idle/watch/cam/point/hold/cover/up. eyes normal/wide/side/closed. mouth flat/smile/open"""
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = 72 - jump  # criança menor (~115 px)
    for s in (-1, 1):
        fx = cx + s * 7 + s * step * (8 if run else 5); ty = 186 - (5 if step and s == (1 if step > 0 else -1) else 0) - jump
        d.rectangle([fx - 3, 70 + y0, fx + 3, ty - 10], fill=SKN[1]); d.line([fx - 3, 70 + y0, fx - 3, ty - 10], fill=SKN[0])
        d.rectangle([fx - 4, ty - 16, fx + 4, ty - 8], fill="#f4f4f0")
        if s < 0: d.rectangle([fx - 3, 80 + y0, fx + 2, 82 + y0], fill="#e8a860"); d.line([fx - 4, ty - 14, fx + 4, ty - 14], fill="#5ab0e0")
        SR(d, [fx - 7 + s, ty - 8, fx + 8 + s, ty + 1], ("#a0a0a8", "#f0f0f0", "#ffffff"), 1); d.line([fx - 6 + s, ty - 5, fx + 7 + s, ty - 5], fill="#d02828", width=2); d.line([fx - 6 + s, ty, fx + 8 + s, ty], fill="#3a3a40")
    SR(d, [cx - 14, 54 + y0, cx + 14, 74 + y0], SH, 2); d.line([cx, 62 + y0, cx, 74 + y0], fill=SH[0])  # bermuda
    SR(d, [cx - 15, 22 + y0, cx + 15, 58 + y0], PL, 4)  # camisa polo
    d.line([cx - 14, 40 + y0, cx + 14, 36 + y0], fill="#e8e8f0", width=2); d.line([cx - 14, 44 + y0, cx + 14, 40 + y0], fill="#e8e8f0", width=1)
    d.polygon([(cx - 7, 22 + y0), (cx, 30 + y0), (cx + 7, 22 + y0)], fill="#f0e8dc"); d.line([cx - 8, 22 + y0, cx - 2, 28 + y0], fill=PL[2], width=2); d.line([cx + 8, 22 + y0, cx + 2, 28 + y0], fill=PL[2], width=2)
    def arm(sh, ha, watch=False):
        el = ((sh[0] + ha[0]) // 2, (sh[1] + ha[1]) // 2 + 2); d.line([sh, el], fill=PL[1], width=7); d.line([el, ha], fill=SKN[1], width=5); SE(d, [ha[0] - 3, ha[1] - 3, ha[0] + 3, ha[1] + 3], SKN, 1)
        if watch: d.rectangle([ha[0] - 3, ha[1] - 6, ha[0] + 3, ha[1] - 3], fill="#e8a020")
    A = {"idle": ((cx - 18, 58), (cx + 18, 58)), "watch": ((cx - 18, 58), (cx + 4, 40)), "cam": ((cx + 14, 34), (cx + 22, 36)), "point": ((cx - 18, 58), (cx + 30, 30)),
         "hold": ((cx - 16, 40), (cx + 16, 40)), "cover": ((cx - 6, 18), (cx + 6, 18)), "up": ((cx - 22, 8), (cx + 22, 8))}[arms]
    shL, shR = (cx - 14, 26 + y0), (cx + 14, 26 + y0)
    arm(shL, (A[0][0], A[0][1] + y0)); arm(shR, (A[1][0], A[1][1] + y0), True)
    if arms == "cam":  # Faz-Cam
        x, y = cx + 20, 30 + y0; d.rectangle([x - 2, y - 6, x + 12, y + 4], fill="#2a2a30", outline="#000"); d.ellipse([x + 6, y - 4, x + 12, y + 2], fill="#7ad8ff"); d.rectangle([x, y - 8, x + 4, y - 6], fill="#e8a020")
    hx, hy = cx, 6 + y0
    SE(d, [hx - 13, hy - 13, hx + 13, hy + 14], SKN, 3); d.rectangle([hx - 4, hy + 12, hx + 4, hy + 18], fill=SKN[1])
    d.polygon([(hx - 15, hy - 2), (hx - 16, hy - 12), (hx - 6, hy - 20), (hx + 8, hy - 19), (hx + 16, hy - 10), (hx + 15, hy + 2), (hx + 10, hy - 8), (hx + 2, hy - 6), (hx - 4, hy - 10), (hx - 10, hy - 4)], fill=HR[1])  # cabelo
    d.line([hx - 8, hy - 16, hx + 10, hy - 14], fill=HR[2], width=2); d.line([hx - 14, hy - 6, hx - 12, hy + 2], fill=HR[0], width=2)
    for s in (-1, 1):
        ex = hx + s * 6
        if eyes == "closed": d.line([ex - 3, hy, ex + 3, hy], fill="#2a1408", width=1); continue
        w = 4 if eyes == "wide" else 3; d.ellipse([ex - w, hy - 3, ex + w, hy + 3], fill="#fff"); ox = 1 if eyes == "side" else 0; d.rectangle([ex - 1 + ox, hy - 2, ex + 1 + ox, hy + 1], fill="#c06a18"); d.point((ex + ox, hy - 1), fill="#000")
        d.line([ex - 4, hy - 5 - (1 if eyes == "wide" else 0), ex + 3, hy - 5 + (0 if eyes == "wide" else 1) * s], fill=HR[0], width=2)
    d.rectangle([hx - 10, hy + 3, hx - 5, hy + 6], fill="#e8a860"); d.point((hx - 8, hy + 4), fill="#c88040")  # band-aid
    d.point((hx, hy + 3), fill=SKN[0]); d.line([hx + 2, hy - 20, hx + 6, hy - 24], fill=HR[1], width=2)
    if mouth == "smile": d.arc([hx - 4, hy + 4, hx + 4, hy + 10], 20, 160, fill="#7a2a1a", width=1)
    elif mouth == "open": d.ellipse([hx - 3, hy + 6, hx + 3, hy + 11], fill="#5a1010")
    else: d.line([hx - 3, hy + 8, hx + 3, hy + 8], fill="#7a2a1a")
    return finish(polish(L, 2, 2), 42, 10)
# ---------------- BONNIE / CHICA (FNaF 1) ----------------
BP = ("#2a2050", "#4a3a8a", "#6e5cb4"); BL = ("#6a5e9a", "#9a90c8", "#c0b8e0"); CYW = ("#8a7a10", "#d8c030", "#f4e070"); CO = ("#a85a10", "#e08a2a", "#f8b050")
HANDS=None
def classic(who="bonnie", step=0, lean=0, crouch=0, arm=0, eyes="on", jaw=0, tilt=0, prop=True, back=False, nobib=False):
    """arm: 0 normal, 1 avanço (braços à frente), 2 erguidos (ataque). eyes on/off/glow/stun"""
    bon = who == "bonnie"; B, T = (BP, BL) if bon else (CYW, ("#c8c8c0", "#f0f0e8", "#ffffff"))
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = crouch
    _legs(d, cx, y0, step, B if bon else CO, BL if bon else CO, claws=None)
    SR(d, [cx - 22, 120 + y0, cx + 22, 140 + y0], B); SE(d, [cx - 30, 66 + y0, cx + 30, 128 + y0], B, 4)
    if bon and back:  # costas: placa central e costura da coluna
        SE(d, [cx - 17, 78 + y0, cx + 17, 122 + y0], BP, 3); d.line([cx, 80 + y0, cx, 122 + y0], fill=BP[0]); d.rectangle([cx - 9, 92 + y0, cx + 9, 104 + y0], fill=BP[0], outline=BP[2]); d.point([(cx - 6, 98 + y0), (cx + 6, 98 + y0)], fill="#8a8a96")
    elif bon: SE(d, [cx - 19, 76 + y0, cx + 17, 124 + y0], T, 3)
    elif nobib:  # peito liso, sem o babador (ela o está lavando)
        SE(d, [cx - 19, 76 + y0, cx + 17, 124 + y0], CYW, 3); d.line([cx - 18, 102 + y0, cx + 16, 102 + y0], fill=CYW[0]); d.rectangle([cx - 3, 98 + y0, cx + 3, 106 + y0], fill=CYW[0], outline=CYW[2])
    else:  # babador com confete e rabisco (texto ilegível)
        d.polygon([(cx - 22, 70 + y0), (cx + 22, 70 + y0), (cx + 20, 112 + y0), (cx, 118 + y0), (cx - 20, 112 + y0)], fill=T[1]); d.line([cx - 22, 70 + y0, cx - 20, 112 + y0], fill=T[0])
        for i, (x, y) in enumerate(((-14, 76), (10, 78), (-6, 106), (14, 104), (-16, 98), (2, 74))): d.point((cx + x, y + y0), fill=("#e83a8a", "#3a8ae0", "#40c060", "#f0a020")[i % 4])
        for r in (86, 96): d.line([cx - 13, r + y0, cx + 13, r + y0 - 2], fill="#c8b020", width=4); d.line([cx - 13, r + y0, cx + 13, r + y0 - 2], fill="#8a3ac0", width=1)
    shL, shR = (cx - 28, 78 + y0), (cx + 28, 78 + y0)
    P = {0: ((cx - 38, 104), (cx - 36, 126), (cx + 38, 104), (cx + 36, 126)), 1: ((cx - 34, 96), (cx - 20, 82), (cx + 34, 96), (cx + 20, 82)), 2: ((cx - 42, 64), (cx - 40, 42), (cx + 42, 64), (cx + 40, 42))}[arm]
    if bon and prop and arm == 0:  # guitarra vermelha
        d.line([cx - 24, 72 + y0, cx + 20, 122 + y0], fill="#1a1014", width=3)  # correia
        d.line([cx - 2, 112 + y0, cx + 40, 64 + y0], fill="#4a2a14", width=4); d.line([cx - 2, 112 + y0, cx + 40, 64 + y0], fill="#7a4a24", width=1)
        d.polygon([(cx + 36, 58 + y0), (cx + 46, 54 + y0), (cx + 48, 62 + y0), (cx + 40, 68 + y0)], fill="#c81818"); [d.point((cx + 40 + i * 2, 58 + y0 + i), fill=MT[2]) for i in range(3)]
        d.polygon([(cx - 22, 108 + y0), (cx - 8, 96 + y0), (cx + 2, 100 + y0), (cx + 12, 92 + y0), (cx + 18, 104 + y0), (cx + 8, 116 + y0), (cx + 10, 126 + y0), (cx - 6, 132 + y0), (cx - 20, 124 + y0)], fill="#c81818")
        d.polygon([(cx - 20, 124 + y0), (cx - 6, 132 + y0), (cx + 10, 126 + y0), (cx + 6, 122 + y0), (cx - 8, 126 + y0)], fill="#7a0c0c")
        d.rectangle([cx - 8, 108 + y0, cx + 2, 114 + y0], fill="#1a1a1e"); [d.line([cx - 10, 106 + y0 + i * 2, cx + 6, 106 + y0 + i * 2], fill=MT[2]) for i in range(3)]
    if HANDS:
        hL=_clamp(shL,(HANDS[0][0]+lean,HANDS[0][1]+y0)); hR=_clamp(shR,(HANDS[1][0]+lean,HANDS[1][1]+y0)); eL=_ik(shL,hL,-1); eR=_ik(shR,hR,1)
        _arm(d, shL, eL, hL, B, B); _arm(d, shR, eR, hR, B, B)
    else:
        _arm(d, shL, (P[0][0], P[0][1] + y0), (P[1][0], P[1][1] + y0), B, B); _arm(d, shR, (P[2][0], P[2][1] + y0), (P[3][0], P[3][1] + y0), B, B)
    if not bon and prop and arm == 0:  # cupcake no prato
        x, y = cx - 38, 118 + y0; d.ellipse([x - 12, y + 2, x + 12, y + 6], fill="#e8e8f0"); d.rectangle([x - 7, y - 6, x + 7, y + 3], fill="#a8642a"); SE(d, [x - 9, y - 16, x + 9, y - 3], ("#a01a5a", "#e8408a", "#ff8ac0"), 1)
        d.point([(x - 3, y - 11), (x + 3, y - 11)], fill="#fff"); d.line([x, y - 22, x, y - 16], fill="#f0e0a0"); d.point((x, y - 24), fill="#ffa020")
    hx, hy = cx + tilt, 42 + y0
    if bon:
        for s in (-1, 1): d.polygon([(hx + s * 8, hy - 14), (hx + s * 18, hy - 50), (hx + s * 26, hy - 46), (hx + s * 18, hy - 12)], fill=B[1]); d.polygon([(hx + s * 12, hy - 16), (hx + s * 19, hy - 44), (hx + s * 22, hy - 42), (hx + s * 17, hy - 16)], fill=BK[1])
        if not back: d.polygon([(hx - 13, 62 + y0), (hx - 2, 67 + y0), (hx - 13, 72 + y0)], fill="#c81818"); d.polygon([(hx + 13, 62 + y0), (hx + 2, 67 + y0), (hx + 13, 72 + y0)], fill="#c81818"); d.rectangle([hx - 3, 64 + y0, hx + 3, 70 + y0], fill="#e83030")
    else:
        SR(d, [hx - 9, hy + 12, hx + 9, 70 + y0], B, 2); d.line([hx - 8, 64 + y0, hx + 8, 64 + y0], fill=MT[1], width=2)  # pescoço
        for o in (-5, 0, 5): d.polygon([(hx + o - 3, hy - 18), (hx + o + o // 2, hy - 30), (hx + o + 3, hy - 18)], fill=CYW[1])
    if back: SR(d, [hx - 11, hy + 8, hx + 11, 76 + y0], B, 2); d.line([hx - 10, 70 + y0, hx + 10, 70 + y0], fill=MT[1], width=2)
    SE(d, [hx - 24, hy - 22, hx + 24, hy + 18], B, 4)
    if not back: _eyes(d, hx, hy - 4, "#e02a2a" if bon else "#c04ae0", eyes, BK[0], 10, 6)
    for s in ((-1, 1) if not back else ()): d.line([hx + s * 4, hy - 13, hx + s * 15, hy - 14 + (2 if bon and s > 0 else 0)], fill=BK[1] if not bon else B[0], width=3)
    jy = jaw
    if back:
        d.arc([hx - 20, hy - 18, hx + 20, hy + 14], 200, 340, fill=BP[2], width=2); d.line([hx, hy - 20, hx, hy + 4], fill=BP[0]); SE(d, [hx - 7, hy + 8, hx + 7, hy + 18], BP, 1)
    elif bon:
        SE(d, [hx - 16, hy + 6 + jy, hx + 16, hy + 22 + jy], BL, 2); d.rectangle([hx - 12, hy + 8 + jy, hx + 12, hy + 12 + jy], fill="#3a0808")
        for t in range(-10, 11, 5): d.rectangle([hx + t - 1, hy + 9 + jy, hx + t + 2, hy + 12 + jy], fill="#f4efe6")
        SE(d, [hx - 14, hy - 1, hx + 14, hy + 11], BL, 2)
        for t in range(-10, 11, 5): d.rectangle([hx + t - 1, hy + 9, hx + t + 2, hy + 12], fill="#f4efe6")
        SE(d, [hx - 4, hy, hx + 4, hy + 4], BK, 1)
    else:
        by = hy + 5  # espaço entre olhos e bico
        # bico: maxila curva com narinas + mandíbula com dentes
        d.polygon([(hx - 13, by + 9 + jy), (hx + 13, by + 9 + jy), (hx + 9, by + 18 + jy), (hx - 9, by + 18 + jy)], fill=CO[0]); d.line([hx - 9, by + 17 + jy, hx + 9, by + 17 + jy], fill="#6a3008")
        d.rectangle([hx - 11, by + 9 + jy, hx + 11, by + 11 + jy], fill="#3a0808")
        for t in (-6, -2, 2, 6): d.rectangle([hx + t - 1, by + 11 + jy, hx + t, by + 12 + jy], fill="#f4efe6")
        d.polygon([(hx - 17, by - 2), (hx + 17, by - 2), (hx + 16, by + 6), (hx + 6, by + 11), (hx - 6, by + 11), (hx - 16, by + 6)], fill=CO[1])
        d.polygon([(hx - 15, by - 1), (hx + 15, by - 1), (hx + 13, by + 2), (hx - 13, by + 2)], fill=CO[2]); d.line([hx - 16, by + 6, hx - 6, by + 11], fill=CO[0]); d.line([hx + 16, by + 6, hx + 6, by + 11], fill=CO[0])
        d.point([(hx - 4, by + 2), (hx + 4, by + 2)], fill="#6a3008")
        for t in (-5, -1, 3): d.rectangle([hx + t, by + 9, hx + t + 1, by + 10], fill="#f4efe6")
    return finish(polish(L, 9, 3), 43 if bon else 44, 120)
if __name__ == "__main__":
    P = [gfreddy(), gfreddy(step=1, arm=1), gfreddy(hatch=1, greg=True, low=True), gfreddy(arm=2, jaw=3),
         gregory(), gregory(arms="watch", eyes="side"), gregory(arms="cam", eyes="wide", mouth="open", step=1), gregory(arms="up", mouth="smile", jump=6),
         classic("bonnie"), classic("bonnie", step=1, arm=1, jaw=6, eyes="glow"), classic("bonnie", arm=2, eyes="stun", jaw=4, tilt=4),
         classic("chica"), classic("chica", step=1, arm=1, jaw=7, eyes="glow"), classic("chica", arm=2, eyes="stun", jaw=4, tilt=-4)]
    sh = Image.new("RGBA", (140 * 14, 200), "#120e14")
    for i, s in enumerate(P): sh.alpha_composite(s, (i * 140, 0))
    sh.resize((sh.width * 2, 400), Image.NEAREST).convert("RGB").save(os.path.join(H, "folha_modelo.png")); print("ok")
