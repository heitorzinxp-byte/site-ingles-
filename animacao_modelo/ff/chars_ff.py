"""Funtime Freddy + Bon-Bon — Etapa 1 v2 (Freddy 160x220, pés em 80,207 = 188/200 da altura)."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tvw"))
from chars5 import cap, joint, polish, finish, SE, SR
from PIL import Image, ImageDraw
WH = ("#8c8296", "#eee6f0", "#ffffff"); MG = ("#6a0c58", "#c844a8", "#ee98dc"); BK = ("#060408", "#1e1a24", "#46404e"); BL = ("#14248a", "#3a62e6", "#8cb0ff"); LV = ("#5a5a9a", "#a8a8e8", "#e0e0ff"); INK = "#0e070e"
FY = 207
ARML = {"bonbon": ((-54, 118), (-50, 84)), "empty": ((-54, 118), (-50, 84)), "down": ((-44, 124), (-46, 150)), "look": ((-52, 114), (-24, 104)), "up": ((-52, 80), (-56, 46)), "out": ((-58, 100), (-74, 98))}
ARMR = {"mic": ((52, 122), (48, 98)), "point": ((58, 98), (76, 86)), "down": ((44, 124), (46, 150)), "up": ((52, 80), (56, 46)), "head": ((52, 84), (28, 40)), "out": ((58, 100), (74, 98))}
def bonbon(pose="idle", eyes="on", legs=True, step=0, look=0):
    """Bon-Bon 48x56, pés em (24,54). pose: idle, shh, wave, run, jump, tap, puppet"""
    L = Image.new("RGBA", (48, 56)); d = ImageDraw.Draw(L); B = BL; cx = 24
    if legs:
        for s in (-1, 1): k = step * s; fx = cx + s * 6 + k * 3; fy = 53 - (2 if k > 0 else 0); cap(d, (cx + s * 5, 42), (fx, fy - 4), 6, B); SE(d, [fx - 5, fy - 4, fx + 5, fy + 1], LV, 1)
    SR(d, [cx - 10, 27, cx + 10, 46], B, 6); SE(d, [cx - 6, 31, cx + 6, 44], LV, 2)
    A = {"idle": ((-15, 38), (15, 38)), "shh": ((-15, 38), (2, 22)), "wave": ((-15, 38), (17, 12)), "run": ((-15, 30), (15, 42)), "jump": ((-17, 16), (17, 16)), "tap": ((-15, 38), (20, 30)), "puppet": ((-18, 16), (18, 16))}[pose]
    for s, h in zip((-1, 1), A): cap(d, (cx + s * 9, 31), (cx + h[0], h[1]), 5, B); SE(d, [cx + h[0] - 4, h[1] - 4, cx + h[0] + 4, h[1] + 4], LV, 1)
    hx = cx + look
    for s in (-1, 1):  # orelhas segmentadas
        ex = hx + s * 6; cap(d, (ex, 12), (ex + s * 2, 4), 7, B); cap(d, (ex + s * 2, 3), (ex + s * 3, -2), 6, LV)
    SE(d, [hx - 13, 6, hx + 13, 30], B, 3); d.arc([hx - 11, 8, hx + 4, 22], 190, 260, fill=B[2], width=2)
    SE(d, [hx - 8, 17, hx + 8, 29], LV, 2)
    for s in (-1, 1):
        ex = hx + s * 6
        if eyes == "closed": d.arc([ex - 3, 11, ex + 3, 16], 200, 340, fill=INK, width=2)
        else: d.ellipse([ex - 4, 10, ex + 4, 18], fill="#fff", outline=INK); px = ex + look // 2; d.ellipse([px - 2, 12, px + 2, 17], fill="#b018c0"); d.point((px - 1, 13), fill="#fff")
        d.ellipse([hx + s * 11 - 3, 18, hx + s * 11 + 2, 23], fill="#ff3a5a")
    d.ellipse([hx - 3, 16, hx + 3, 20], fill=INK)
    d.chord([hx - 7, 18, hx + 7, 30], 0, 180, fill="#2a0618"); [d.line([x, 24, x, 26], fill="#fff") for x in range(hx - 5, hx + 6, 2)]; [d.line([x, 28, x, 29], fill="#fff") for x in range(hx - 3, hx + 4, 2)]
    d.polygon([(cx - 7, 26), (cx, 29), (cx + 7, 26), (cx + 7, 33), (cx, 29), (cx - 7, 33)], fill="#e01818", outline="#6a0000"); d.point((cx, 29), fill="#ff8080")
    if pose == "shh": d.line([hx + 1, 18, hx + 1, 26], fill=LV[1], width=3)
    return L
def head(d, hx, hy, eyes, look, jaw, brow):
    for s in (-1, 1): ex = hx + s * 30; SE(d, [ex - 11, hy - 42, ex + 11, hy - 20], WH, 3); SE(d, [ex - 6, hy - 37, ex + 6, hy - 25], MG, 2)
    jy = hy + 20 + jaw
    SR(d, [hx - 26, jy - 4, hx + 26, jy + 14], WH, 7); d.line([hx - 22, jy + 11, hx + 22, jy + 11], fill=WH[0]); d.rectangle([hx - 20, hy + 14, hx + 20, jy], fill="#200616")
    for x in range(hx - 19, hx + 19, 5): d.rectangle([x, jy - 4, x + 3, jy - 1], fill="#fff6f0", outline="#8a7e80")
    SE(d, [hx - 32, hy - 40, hx + 32, hy + 14], WH, 4); SE(d, [hx - 35, hy - 14, hx + 35, hy + 18], WH, 4); d.rectangle([hx - 30, hy - 14, hx + 30, hy + 2], fill=WH[1])
    d.arc([hx - 28, hy - 38, hx + 4, hy - 6], 190, 270, fill=WH[2], width=2); d.line([hx, hy - 40, hx, hy - 20], fill=WH[0]); d.arc([hx - 30, hy - 26, hx + 30, hy + 10], 200, 340, fill=WH[0])
    for s in (-1, 1): SE(d, [hx + s * 31 - 6, hy - 2, hx + s * 31 + 6, hy + 10], MG, 1)
    M = [(hx - 20, hy + 8), (hx - 16, hy), (hx - 8, hy - 3), (hx - 4, hy - 9), (hx + 4, hy - 9), (hx + 8, hy - 3), (hx + 16, hy), (hx + 20, hy + 8), (hx + 17, hy + 14), (hx - 17, hy + 14)]
    d.polygon(M, fill=MG[1], outline=MG[0]); d.line([(hx - 14, hy + 2), (hx - 6, hy - 1)], fill=MG[2], width=2); d.line([hx, hy - 2, hx, hy + 10], fill=MG[0])
    d.polygon([(hx - 6, hy - 8), (hx + 6, hy - 8), (hx + 3, hy - 2), (hx - 3, hy - 2)], fill=INK); d.point((hx - 3, hy - 7), fill="#6a6a6a")
    for x in range(hx - 16, hx + 16, 4): d.rectangle([x, hy + 14, x + 3, hy + 17], fill="#fff6f0", outline="#8a7e80")
    for s in (-1, 1):
        ex = hx + s * 13; ey = hy - 16
        if eyes == "closed": d.arc([ex - 7, ey - 4, ex + 7, ey + 4], 200, 340, fill=INK, width=2)
        else:
            r = 9 if eyes == "wide" else 7; d.ellipse([ex - r, ey - r, ex + r, ey + r], fill="#ffffff", outline=INK)
            if eyes == "spin": [d.arc([ex - q, ey - q, ex + q, ey + q], s * 60 + q * 50, s * 60 + q * 50 + 250, fill=BL[1], width=2) for q in (2, 5)]
            else:
                px = ex + (-s * 3 if eyes == "cross" else look); py = ey + (2 if eyes == "cross" else 1); pr = 3 if eyes == "wide" else 4
                d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=BL[1], outline=BL[0]); d.ellipse([px - 1, py - 1, px + 1, py + 1], fill=INK); d.point((px - 2, py - 2), fill="#fff")
            if eyes not in ("wide", "spin"): d.chord([ex - r - 1, ey - r - 1, ex + r + 1, ey + r + 1], 190, 350, fill=WH[1], outline=WH[0])
        lift = 4 if eyes == "wide" else 0; b = brow * s
        d.polygon([(ex - 9, ey - 11 - lift + b), (ex + 9, ey - 11 - lift - b), (ex + 9, ey - 8 - lift - b), (ex - 9, ey - 8 - lift + b)], fill=INK)
    ht = hx + 10; d.ellipse([ht - 13, hy - 43, ht + 13, hy - 37], fill=BK[1], outline=INK); SR(d, [ht - 8, hy - 54, ht + 8, hy - 39], BK, 3); d.rectangle([ht - 8, hy - 45, ht + 8, hy - 42], fill=MG[1]); d.line([ht - 5, hy - 52, ht - 5, hy - 46], fill=BK[2])
def freddy(arml="bonbon", armr="mic", eyes="on", look=0, jaw=4, tilt=0, lean=0, step=0, bow=0, box=False, brow=0):
    L = Image.new("RGBA", (160, 220)); d = ImageDraw.Draw(L); cx = 80 + lean; hx, hy = cx + tilt, 54
    for s in (-1, 1):  # pernas
        k = step * s; fx = cx + s * 17 + k * 5; fy = FY - (6 if k > 0 else 0)
        cap(d, (cx + s * 17, 156), (fx, 174), 20, WH); cap(d, (fx, 180), (fx, fy - 9), 18, WH); d.line([fx - 1, 182, fx - 1, fy - 12], fill=WH[0])
        SR(d, [fx - 13, 168, fx + 13, 182], MG, 5); d.line([fx - 10, 170, fx + 8, 170], fill=MG[2])
        SR(d, [fx - 16, fy - 13, fx + 16, fy + 1], WH, 5); SR(d, [fx - 9, fy - 12, fx + 9, fy - 6], MG, 2); [d.line([fx + x, fy - 4, fx + x, fy + 1], fill=WH[0]) for x in (-8, -3, 2, 7)]
    SR(d, [cx - 31, 140, cx + 31, 162], WH, 9); SR(d, [cx - 31, 154, cx + 31, 163], MG, 4); d.line([cx, 146, cx, 154], fill=WH[0])
    d.rectangle([cx - 27, 128, cx + 27, 144], fill=BK[1]); [d.line([cx - 27, y, cx + 27, y], fill=BK[2]) for y in (131, 135, 139)]; [d.line([x, 128, x, 144], fill=BK[0]) for x in range(cx - 24, cx + 25, 8)]
    d.polygon([(cx - 38, 86), (cx + 38, 86), (cx + 33, 132), (cx - 33, 132)], fill=WH[1], outline=WH[0]); d.line([cx - 35, 90, cx - 31, 128], fill=WH[2], width=2); d.line([cx + 34, 92, cx + 30, 128], fill=WH[0], width=2)
    SR(d, [cx - 22, 98, cx + 22, 132], MG, 8); d.line([cx - 18, 102, cx - 16, 128], fill=MG[2])
    SE(d, [cx - 9, 101, cx + 9, 117], ("#3a3a44", "#7a7a86", "#b0b0bc"), 2); [d.point((x, y), fill="#40404a") for x in range(cx - 7, cx + 8, 2) for y in range(104, 115, 2)]
    for y in (122, 129): SE(d, [cx - 4, y - 4, cx + 4, y + 4], BK, 1); d.point((cx - 2, y - 2), fill="#7a7a7a")
    for x in (cx - 6, cx + 6): d.line([x, 80, x, 92], fill=BK[2], width=3)
    for nm, D, s in ((arml, ARML, -1), (armr, ARMR, 1)):  # braços
        e, h = D[nm]; sh = (cx + s * 36, 94); el = (cx + e[0], e[1]); ha = (cx + h[0], h[1])
        cap(d, sh, el, 17, WH); SE(d, [el[0] - 8, el[1] - 8, el[0] + 8, el[1] + 8], WH, 2); joint(d, el, 2); cap(d, el, ha, 15, WH)
        SE(d, [sh[0] - 14, sh[1] - 11, sh[0] + 14, sh[1] + 12], MG, 3)
        if s > 0 and nm == "mic":
            SE(d, [ha[0] - 9, ha[1] - 6, ha[0] + 9, ha[1] + 9], WH, 2); [d.ellipse([ha[0] - 8 + i * 4, ha[1] - 4, ha[0] - 5 + i * 4, ha[1] - 1], fill=BK[1]) for i in range(4)]
            d.line([ha[0] + 1, ha[1] - 4, ha[0] + 4, ha[1] - 16], fill=BK[1], width=5); SE(d, [ha[0] - 3, ha[1] - 28, ha[0] + 11, ha[1] - 14], ("#4a4a54", "#a8a8b8", "#ffffff"), 1); [d.point((ha[0] + x, ha[1] - y), fill="#5a5a64") for x in (1, 4, 7) for y in (18, 21, 24)]
        elif s < 0 and nm in ("bonbon", "empty"): SE(d, [ha[0] - 9, ha[1] - 5, ha[0] + 9, ha[1] + 11], WH, 2); d.ellipse([ha[0] - 4, ha[1] - 2, ha[0] + 4, ha[1] + 6], fill=BK[1])
        else: SE(d, [ha[0] - 9, ha[1] - 7, ha[0] + 9, ha[1] + 9], WH, 2); [d.line([ha[0] + t, ha[1] + 4, ha[0] + t, ha[1] + 11], fill=WH[0], width=2) for t in (-5, 0, 5)]
    if arml == "bonbon": b = bonbon("puppet", legs=False).resize((62, 72), Image.NEAREST); L.alpha_composite(b, (cx - 50 - 31, 84 - 66))
    head(d, hx, hy, eyes, look, jaw, brow)
    bt = bow * 3; by = 101
    d.polygon([(cx, by + bt // 3), (cx - 17, by - 9 + bt), (cx - 17, by + 9 + bt)], fill=BK[1], outline=INK); d.polygon([(cx, by - bt // 3), (cx + 17, by - 9 - bt), (cx + 17, by + 9 - bt)], fill=BK[1], outline=INK)
    d.line([cx - 15, by - 6 + bt, cx - 6, by - 1], fill=BK[2]); SE(d, [cx - 5, by - 5, cx + 5, by + 5], BK, 1)
    if box: SR(d, [hx - 22, hy - 76, hx + 22, hy - 36], ("#5a3410", "#b07a3a", "#e0b070"), 2); d.line([hx - 22, hy - 66, hx + 22, hy - 66], fill="#5a3410"); d.rectangle([hx - 7, hy - 60, hx + 7, hy - 48], outline="#5a3410")
    return finish(polish(L, 2, 7), 31, 6)
if __name__ == "__main__":
    F = [freddy(), freddy("empty", "mic", "on", -3, 6, brow=2), freddy("look", "head", "wide", 0, 10), freddy("out", "point", "on", 3, 8, step=1), freddy("down", "down", "spin", 0, 12, 4), freddy("empty", "down", "on", 0, 6, bow=3, box=True, brow=3), freddy("bonbon", "mic", "wide", 0, 20, -4), freddy("bonbon", "mic", "cross", 0, 4)]
    W = Image.new("RGB", (160 * len(F), 340), "#1a1428")
    for i, s in enumerate(F): W.paste(s, (160 * i, 5), s)
    for i, (p, kw) in enumerate((("idle", {}), ("shh", {}), ("run", {"step": 1}), ("wave", {}), ("jump", {}), ("tap", {"look": 2}))):
        b = bonbon(p, **kw).resize((96, 112), Image.NEAREST); W.paste(b, (20 + i * 120, 226), b)
    W.resize((W.width * 2, W.height * 2), Image.NEAREST).save("sheet.png"); print("ok")
