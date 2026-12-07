"""Withered Bonnie vs Roxanne — Etapa 1: sprites novos (140x200, pés em 70,188)."""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tvw"))
from chars5 import *  # body, arms, cap, joint, hand, SE, SR, finish, polish, holes, w_bonnie, bb, MT, BK
RB = ("#5a5070", "#9a92c0", "#c8c2e8"); RW = ("#8a84a8", "#d8d4f0", "#ffffff")  # pele lavanda / juba
RR = ("#6a0a10", "#d8202a", "#ff5a50"); RP = ("#3a1060", "#8a3ad0", "#b878f0"); GR = ("#2a6a10", "#6ac020", "#a8f040")
def stripes(d, x0, y0, x1, y1, n=4):
    for k in range(n): y = y0 + (k + .5) * (y1 - y0) / n; d.line([x0 + 2, y, x1 - 2, y + 2], fill="#100818", width=2)
def roxy(step=0, lean=0, crouch=0, arm=0, eyes="on", jaw=4, tilt=0, broken=False, mood="smug"):
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = crouch
    hx, hy = cx + tilt, 40 + y0
    # juba atrás + cauda
    for k in range(16):
        s_ = -1 if k % 2 else 1; i = k // 2; a = .5 + i * .18; r = 40 + (i % 3) * 8; bx, by = hx + s_ * 14, hy - 14 + i * 4
        tx, ty = hx + s_ * (18 + r * math.sin(a)), hy - 10 + r * math.cos(a) * .2 + i * 9 + 20
        d.polygon([(bx - 5, by), (bx + 5, by + 4), (tx, ty)], fill=RW[(k // 2) % 3 if (k // 2) % 3 else 1], outline=RW[0]); d.line([bx, by + 2, (bx + tx) / 2, (by + ty) / 2], fill=RW[2])
    for k in range(5): d.polygon([(cx + 12, 128 + y0), (cx + 48 + k * 3, 112 + y0 + k * 9), (cx + 64, 120 + y0 + k * 6), (cx + 20, 140 + y0)], fill=RW[k % 3], outline=RW[0])  # cauda
    body(d, cx, y0, step, RB, RB, RB, belly=False, tw=24, lx=13, claws="#b060f0")
    for s in (-1, 1): fx = cx + s * 13 + s * step * 6; SR(d, [fx - 9, 150 + y0 // 2, fx + 9, 180], RP, 3); stripes(d, fx - 9, 150 + y0 // 2, fx + 9, 180, 6)  # botas listradas
    if broken: SR(d, [cx + 7, 150, cx + 19, 166], ("#1a1a20", "#4a4a52", "#7a7a84"), 2); d.line([cx + 13, 152, cx + 13, 166], fill="#c8c8d0")  # canela endo
    SR(d, [cx - 19, 118 + y0, cx + 19, 134 + y0], RR, 3); d.polygon([(cx - 4, 122 + y0), (cx + 2, 128 + y0), (cx + 8, 122 + y0), (cx + 2, 132 + y0)], fill="#100818")  # short
    d.line([cx - 18, 119 + y0, cx + 18, 119 + y0], fill="#100818", width=2)
    SR(d, [cx - 22, 74 + y0, cx + 22, 96 + y0], RR, 4); d.polygon([(cx - 8, 92 + y0), (cx + 2, 76 + y0), (cx + 4, 86 + y0), (cx + 14, 80 + y0), (cx + 6, 94 + y0)], fill="#100818")  # top estrela
    for s in (-1, 1): SE(d, [cx + s * 26 - 9, 70 + y0, cx + s * 26 + 9, 84 + y0], RR, 3)  # ombreiras
    arms(d, cx, y0, arm, RB, RB, metal=(broken, False), sw=26)
    if broken:
        SE(d, [cx - 10, 98 + y0, cx + 6, 116 + y0], ("#0a0a0e", "#2a2a30", "#4a4a52"), 2)  # barriga aberta
        for k in range(5): d.line([cx - 16 + k * 7, 76 + y0, cx - 18 + k * 8, 110 + y0], fill="#1a1020")  # rachaduras
        for k in range(3): d.line([cx + 8 + k, 96 + y0, cx + 4 + k * 5, 112 + y0], fill=("#40e0ff", "#ff3a8a", "#e0e0e0")[k])  # fios
    # cabeça
    for s in (-1, 1): d.polygon([(hx + s * 10, hy - 14), (hx + s * 22, hy - 34), (hx + s * 24, hy - 8)], fill=RB[1], outline=RB[0]); d.polygon([(hx + s * 14, hy - 14), (hx + s * 21, hy - 28), (hx + s * 21, hy - 12)], fill="#e8b8f0")
    SE(d, [hx - 21, hy - 22, hx + 21, hy + 20], RB, 4); SE(d, [hx - 13, hy + 2, hx + 13, hy + 22 + jaw], RB, 3)
    for s in (-1, 1): d.line([hx + s * 14, hy - 2, hx + s * 20, hy + 2], fill="#100818", width=2); d.line([hx + s * 12, hy + 6, hx + s * 19, hy + 10], fill="#100818", width=2)  # listras de tigre
    if broken:
        d.ellipse([hx - 17, hy - 16, hx + 17, hy + 8], fill="#06040a")
        for k in range(6): d.line([hx - 12 + k * 5, hy - 14, hx - 13 + k * 5, hy + 16], fill="#000000")  # escorrido preto
        for ex in (hx - 7, hx + 7): d.ellipse([ex - 4, hy - 9, ex + 4, hy - 1], fill="#3a3a42", outline="#8a8a94"); d.point((ex, hy - 5), fill="#ffffff")
    else:
        for s in (-1, 1):
            ex = hx + s * 8; d.polygon([(ex - 7, hy - 12), (ex + 7, hy - 12), (ex + 6, hy - 6), (ex - 6, hy - 6)], fill="#9a40e0")  # sombra roxa
            d.ellipse([ex - 6, hy - 10, ex + 6, hy + 1], fill="#ffffff", outline="#100818")
            if eyes == "on": d.ellipse([ex - 3, hy - 7, ex + 3, hy - 1], fill="#f0a020"); d.point((ex, hy - 4), fill="#000"); d.point((ex + 1, hy - 6), fill="#fff")
            else: d.line([ex - 5, hy - 4, ex + 5, hy - 4], fill="#100818", width=2)
            d.line([ex - s * 2, hy - 15 - (2 if mood == "angry" else 0) * s, ex + s * 7, hy - 13 + (3 if mood == "angry" else 0)], fill="#100818", width=2)  # sobrancelha
            for e in range(3): d.line([ex + s * (4 + e), hy - 10, ex + s * (6 + e * 2), hy - 13], fill="#100818")  # cílios
    d.ellipse([hx - 4, hy + 2, hx + 4, hy + 7], fill="#100818")
    d.rectangle([hx - 9, hy + 10, hx + 9, hy + 14 + jaw], fill="#2a0a1a"); d.rectangle([hx - 6, hy + 12 + jaw // 2, hx + 6, hy + 14 + jaw], fill="#e870a0")  # boca/língua
    for x in range(hx - 9, hx + 8, 3): d.polygon([(x, hy + 10), (x + 3, hy + 10), (x + 1, hy + 13)], fill="#ffffff"); d.polygon([(x, hy + 14 + jaw), (x + 3, hy + 14 + jaw), (x + 1, hy + 11 + jaw)], fill="#ffffff")
    d.line([hx - 9, hy + 9, hx + 9, hy + 9], fill="#b070e0", width=2)  # batom lilás
    # franja + mecha verde
    for k in range(5): d.polygon([(hx - 22 + k * 10, hy - 20), (hx - 14 + k * 10, hy - 32 - (k % 2) * 6), (hx - 8 + k * 10, hy - 18)], fill=RW[1] if k % 2 else RW[2], outline=RW[0])
    d.polygon([(hx + 2, hy - 20), (hx + 10, hy - 40), (hx + 26, hy - 34), (hx + 18, hy - 18)], fill=GR[1], outline=GR[0]); d.line([hx + 8, hy - 24, hx + 18, hy - 36], fill=GR[2])
    d.rectangle([hx - 10, hy + 26 + jaw, hx + 10, hy + 29 + jaw], fill="#100818")  # coleira
    out = polish(L, 9, 22)
    if broken: out = holes(out, 77, [(cx - 18, 140, 7, 9), (cx + 4, 104, 6, 6), (hx - 18, hy - 18, 6, 7)])
    return finish(out, 54, 80)
ST = ("#3a3a10", "#7a7a2a", "#a8a850")
def springtrap(step=0, lean=0, crouch=0, arm=0, eyes="on", jaw=2, tilt=0, makeup=0, sit=False):
    """makeup: 0 nada, 1 impecável (Roxanne), 2 absurda (Bonnie)"""
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = crouch + (22 if sit else 0)
    if not sit: body(d, cx, y0, step, ST, ST, ST, belly=True, tw=30)
    else:
        SE(d, [cx - 30, 66 + y0, cx + 30, 126 + y0], ST, 4); SE(d, [cx - 20, 78 + y0, cx + 18, 120 + y0], ST, 3)
        for s in (-1, 1): cap(d, (cx + s * 14, 128 + y0), (cx + s * 26, 132 + y0), 15, ST); cap(d, (cx + s * 26, 132 + y0), (cx + s * 28, 172), 13, ST); SR(d, [cx + s * 28 - 13, 168, cx + s * 28 + 13, 180], ST, 3)
    d.line([cx - 10, 96 + y0, cx - 16, 118 + y0], fill="#1a1a0a", width=3); d.line([cx + 6, 86 + y0, cx + 14, 110 + y0], fill="#c84030")  # fios/endo
    arms(d, cx, y0, arm, ST, ST)
    hx, hy = cx + tilt, 44 + y0; cap(d, (cx, 62 + y0), (hx, hy + 18), 14, ("#1a1a0a", "#4a4a30", "#6a6a48"))
    SR(d, [hx - 20, hy - 58, hx - 8, hy - 16], ST, 4); SR(d, [hx + 6, hy - 46, hx + 18, hy - 16], ST, 4); d.line([hx + 8, hy - 46, hx + 18, hy - 44], fill=ST[0], width=3)  # orelha rasgada
    SE(d, [hx - 24, hy - 22, hx + 24, hy + 24], ST, 4); SE(d, [hx - 14, hy + 4, hx + 14, hy + 22], ST, 3)
    for x in range(hx - 12, hx + 13, 4): d.rectangle([x, hy + 8, x + 2, hy + 14 + jaw], fill="#e8e0c0", outline="#3a3010")  # dentes endo
    d.ellipse([hx - 18, hy - 14, hx - 3, hy], fill="#0a0806"); d.ellipse([hx + 3, hy - 14, hx + 18, hy], fill="#0a0806")
    for ex in (hx - 10, hx + 10):
        if eyes == "on": d.ellipse([ex - 3, hy - 9, ex + 3, hy - 3], fill="#e8e8e0"); d.point((ex, hy - 6), fill="#000")
        elif eyes == "blink": d.line([ex - 5, hy - 6, ex + 5, hy - 6], fill=ST[2], width=3)
    d.line([hx + 14, hy - 18, hx + 22, hy + 4], fill="#2a2a08", width=2)  # rachadura
    if makeup == 1:
        for ex in (hx - 10, hx + 10): d.arc([ex - 8, hy - 16, ex + 8, hy - 2], 200, 340, fill="#8a3ad0", width=3); [d.line([ex + k, hy - 14, ex + k * 2, hy - 18], fill="#000") for k in (-4, 0, 4)]
        for s in (-1, 1): d.ellipse([hx + s * 16 - 4, hy + 2, hx + s * 16 + 4, hy + 8], fill="#ff7ab0")
        d.line([hx - 12, hy + 7, hx + 12, hy + 7], fill="#d81a6a", width=3)
    elif makeup == 2:
        d.line([hx - 22, hy + 6, hx + 18, hy - 18], fill="#d81a6a", width=4); d.ellipse([hx - 20, hy - 20, hx - 2, hy + 4], outline="#3a8ae0", width=3)
        d.ellipse([hx + 4, hy + 2, hx + 22, hy + 14], fill="#ff7ab0"); d.line([hx - 6, hy - 22, hx + 4, hy - 30], fill="#40c040", width=4); d.point([(hx - 16, hy + 14), (hx + 12, hy - 20), (hx, hy + 18)], fill="#ffe040")
        d.line([hx - 14, hy + 16, hx + 2, hy + 22], fill="#d81a6a", width=3)
    return finish(holes(polish(L, 9, 22), 91, [(cx - 20, 90 + y0, 8, 10), (cx + 10, 112 + y0, 7, 8)]), 54, 80)
if __name__ == "__main__":
    S = [roxy(arm=2), roxy(broken=True, arm=0, jaw=8, eyes="on"), springtrap(), springtrap(makeup=1, sit=True), springtrap(makeup=2, sit=True, eyes="blink"), w_bonnie(), bb()]
    W = Image.new("RGB", (140 * len(S), 210), "#1a1428")
    for i, s in enumerate(S): W.paste(s, (140 * i, 5), s)
    W.resize((W.width * 2, W.height * 2), Image.NEAREST).save("sheet.png"); print("ok")
