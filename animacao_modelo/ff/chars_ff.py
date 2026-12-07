"""Funtime Freddy + Bon-Bon — Etapa 1: personagens (Freddy 140x200, pés em 70,188)."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tvw"))
from chars5 import cap, joint, polish, finish, SE, SR
from PIL import Image, ImageDraw
WH = ("#8a8094", "#ece4ee", "#ffffff"); MG = ("#7a1060", "#d050b0", "#f0a0e0"); BK = ("#08060a", "#24202a", "#4a4452"); BL = ("#1a2a8a", "#3a64e8", "#8ab0ff"); INK = "#100810"
ARML = {"bonbon": ((-46, 100), (-40, 64)), "empty": ((-48, 100), (-50, 64)), "down": ((-40, 108), (-42, 132)), "look": ((-46, 96), (-22, 84)), "up": ((-46, 66), (-50, 34)), "out": ((-52, 84), (-66, 84))}
ARMR = {"mic": ((44, 104), (40, 80)), "point": ((50, 80), (66, 70)), "down": ((40, 108), (42, 132)), "up": ((46, 66), (50, 34)), "head": ((44, 70), (24, 30)), "out": ((52, 84), (66, 84))}
def bonbon(pose="idle", eyes="on", legs=True, step=0, look=0):
    """Bon-Bon 44x52, pés em (22,50). pose: idle, shh, wave, run, jump, tap, puppet"""
    L = Image.new("RGBA", (44, 52)); d = ImageDraw.Draw(L); B = BL; W = ("#7a86b0", "#dfe6ff", "#ffffff"); cx = 22
    if legs:
        for s in (-1, 1): k = step * s; cap(d, (cx + s * 5, 38), (cx + s * 6 + k * 3, 47 - abs(k)), 6, B); SE(d, [cx + s * 6 + k * 3 - 4, 45 - abs(k), cx + s * 6 + k * 3 + 4, 50 - abs(k)], W, 1)
    SR(d, [cx - 9, 24, cx + 9, 42], B, 5); SE(d, [cx - 6, 28, cx + 6, 41], W, 2); d.polygon([(cx - 6, 24), (cx, 27), (cx + 6, 24), (cx + 6, 30), (cx, 27), (cx - 6, 30)], fill="#e02020", outline="#6a0000")
    A = {"idle": ((-14, 32), (14, 32)), "shh": ((-14, 32), (3, 20)), "wave": ((-14, 32), (16, 10)), "run": ((-14, 26), (14, 38)), "jump": ((-15, 14), (15, 14)), "tap": ((-14, 32), (18, 26)), "puppet": ((-15, 14), (15, 14))}[pose]
    for s, h in zip((-1, 1), A): cap(d, (cx + s * 8, 27), (cx + h[0], h[1]), 5, B); SE(d, [cx + h[0] - 3, h[1] - 3, cx + h[0] + 3, h[1] + 3], W, 1)
    hx = cx + look
    for s in (-1, 1): ex = hx + s * 5; cap(d, (ex, 12), (ex + s * 2, 1), 6, B); d.line([ex, 10, ex + s * 2, 3], fill=W[1], width=2)
    SE(d, [hx - 11, 6, hx + 11, 26], B, 3); SE(d, [hx - 7, 15, hx + 7, 25], W, 2)
    for s in (-1, 1):
        ex = hx + s * 5
        if eyes == "closed": d.arc([ex - 3, 9, ex + 3, 14], 200, 340, fill=INK)
        else: d.ellipse([ex - 3, 8, ex + 3, 15], fill="#fff", outline=INK); d.ellipse([ex - 1 + look // 2, 10, ex + 2 + look // 2, 14], fill="#c020c0"); d.point((ex + look // 2, 11), fill="#fff")
        d.ellipse([hx + s * 9 - 2, 16, hx + s * 9 + 2, 20], fill="#ff3a5a")
    d.ellipse([hx - 2, 14, hx + 2, 17], fill=INK); d.rectangle([hx - 5, 19, hx + 5, 23], fill="#2a0a1a"); [d.line([x, 19, x, 21], fill="#fff") for x in range(hx - 4, hx + 5, 2)]
    if pose == "shh": d.line([hx, 16, hx, 23], fill=B[1], width=3)
    return L
def freddy(arml="bonbon", armr="mic", eyes="on", look=0, jaw=4, tilt=0, lean=0, step=0, bow=0, box=False, brow=0):
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; hx, hy = cx + tilt, 38
    for s in (-1, 1):  # pernas
        k = step * s; fx = cx + s * 15 + k * 4; fy = 188 - (5 if k > 0 else 0)
        cap(d, (cx + s * 15, 134), (fx, 156), 17, WH); SR(d, [fx - 11, 150, fx + 11, 162], MG, 4); cap(d, (fx, 162), (fx, fy - 8), 15, WH); d.line([fx, 160, fx, fy - 10], fill=WH[0])
        SR(d, [fx - 13, fy - 10, fx + 13, fy + 1], WH, 4); SR(d, [fx - 7, fy - 9, fx + 7, fy - 4], MG, 2); [d.line([fx + x, fy - 3, fx + x, fy + 1], fill=WH[0]) for x in (-7, -2, 3, 8)]
    SR(d, [cx - 26, 118, cx + 26, 140], WH, 8); SR(d, [cx - 26, 130, cx + 26, 140], MG, 4)
    d.rectangle([cx - 22, 108, cx + 22, 120], fill=BK[1]); [d.line([cx - 22, y, cx + 22, y], fill=BK[2]) for y in (111, 114, 117)]
    SR(d, [cx - 32, 66, cx + 32, 112], WH, 14); d.line([cx - 30, 72, cx - 26, 108], fill=WH[2], width=2)
    SR(d, [cx - 18, 72, cx + 18, 108], MG, 6); d.ellipse([cx - 9, 76, cx + 9, 92], fill=BK[1], outline=MG[0]); [d.point((x, y), fill=BK[2]) for x in range(cx - 7, cx + 8, 2) for y in range(78, 91, 2)]
    for y in (96, 103): SE(d, [cx - 4, y - 3, cx + 4, y + 3], BK, 1)
    for nm, D, s in ((arml, ARML, -1), (armr, ARMR, 1)):  # braços
        e, h = D[nm]; sh = (cx + s * 30, 74); el = (cx + e[0], e[1]); ha = (cx + h[0], h[1])
        cap(d, sh, el, 15, WH); SE(d, [el[0] - 7, el[1] - 7, el[0] + 7, el[1] + 7], MG, 2); cap(d, el, ha, 13, WH); SE(d, [sh[0] - 12, sh[1] - 9, sh[0] + 12, sh[1] + 10], WH, 3); d.arc([sh[0] - 12, sh[1] - 9, sh[0] + 12, sh[1] + 10], 200, 330, fill=MG[1], width=3)
        if s > 0 and nm == "mic": SE(d, [ha[0] - 8, ha[1] - 6, ha[0] + 8, ha[1] + 8], WH, 2); d.line([ha[0] + 2, ha[1] - 2, ha[0] + 6, ha[1] - 14], fill=BK[1], width=4); SE(d, [ha[0] + 1, ha[1] - 24, ha[0] + 13, ha[1] - 12], ("#4a4a54", "#a0a0b0", "#ffffff"), 1); [d.point((ha[0] + x, ha[1] - y), fill="#5a5a64") for x in (4, 7, 10) for y in (15, 18, 21)]
        elif s < 0 and nm in ("bonbon", "empty"): SE(d, [ha[0] - 8, ha[1] - 4, ha[0] + 8, ha[1] + 10], WH, 2); d.ellipse([ha[0] - 3, ha[1] - 1, ha[0] + 3, ha[1] + 5], fill=BK[1])
        else: SE(d, [ha[0] - 8, ha[1] - 6, ha[0] + 8, ha[1] + 8], WH, 2); [d.line([ha[0] + t, ha[1] + 3, ha[0] + t, ha[1] + 9], fill=WH[0], width=2) for t in (-4, 0, 4)]
    if arml == "bonbon": b = bonbon("puppet", legs=False); b = b.resize((57, 68), Image.NEAREST); L.alpha_composite(b, (cx - 40 - 28, 64 - 62))
    # cabeça
    for s in (-1, 1): ex = hx + s * 26; SE(d, [ex - 9, hy - 30, ex + 9, hy - 12], WH, 3); d.ellipse([ex - 5, hy - 26, ex + 5, hy - 16], fill=MG[1])
    SR(d, [hx - 28, hy - 26, hx + 28, hy + 22], WH, 18); d.line([hx, hy - 25, hx, hy - 6], fill=WH[0]); d.arc([hx - 24, hy - 24, hx, hy + 4], 190, 260, fill=WH[2], width=2)
    for s in (-1, 1): SE(d, [hx + s * 22 - 5, hy + 2, hx + s * 22 + 5, hy + 12], MG, 1)
    d.polygon([(hx - 16, hy - 2), (hx + 16, hy - 2), (hx + 20, hy + 10), (hx - 20, hy + 10)], fill=MG[1], outline=MG[0]); d.line([hx - 12, hy, hx + 12, hy], fill=MG[2])
    SE(d, [hx - 5, hy - 4, hx + 5, hy + 2], BK, 1)
    jy = hy + 12 + jaw; d.rectangle([hx - 16, hy + 10, hx + 16, jy + 2], fill="#1a0614"); SR(d, [hx - 20, jy, hx + 20, jy + 10], WH, 4); d.line([hx - 18, jy + 8, hx + 18, jy + 8], fill=WH[0])
    for x in range(hx - 15, hx + 15, 4): d.rectangle([x, hy + 10, x + 3, hy + 13], fill="#fff6f0", outline="#8a8080"); d.rectangle([x, jy - 3, x + 3, jy], fill="#fff6f0", outline="#8a8080")
    for s in (-1, 1):  # olhos
        ex = hx + s * 11; ey = hy - 12
        if eyes == "closed": d.arc([ex - 6, ey - 4, ex + 6, ey + 4], 200, 340, fill=INK, width=2); continue
        r = 8 if eyes == "wide" else 6; d.ellipse([ex - r, ey - r, ex + r, ey + r], fill="#ffffff", outline=INK)
        if eyes == "spin": a = s * 1.3; [d.arc([ex - q, ey - q, ex + q, ey + q], a * 60 + q * 40, a * 60 + q * 40 + 250, fill=BL[1]) for q in (2, 4)]; continue
        px = ex + (-s * 2 if eyes == "cross" else look); py = ey + (2 if eyes == "cross" else 0); pr = 3 if eyes == "wide" else 4
        d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=BL[1]); d.ellipse([px - 1, py - 1, px + 1, py + 1], fill=INK); d.point((px - 1, py - 2), fill="#fff")
        d.line([ex - 7, ey - 10 - brow * (s if brow else 0) - (3 if eyes == "wide" else 0), ex + 7, ey - 10 + brow * (s if brow else 0) - (3 if eyes == "wide" else 0)], fill=BK[1], width=3)
    ht = hx + 12; d.ellipse([ht - 14, hy - 31, ht + 14, hy - 25], fill=BK[1], outline=INK); SR(d, [ht - 9, hy - 46, ht + 9, hy - 27], ("#1a0a20", "#3a2048", "#6a4a80"), 3); d.rectangle([ht - 9, hy - 33, ht + 9, hy - 30], fill=MG[1])
    BY = jy + 16
    # gravata
    bt = bow * 3; d.polygon([(cx, BY + bt // 3), (cx - 14, BY - 8 + bt), (cx - 14, BY + 8 + bt)], fill=BK[1], outline=INK); d.polygon([(cx, BY - bt // 3), (cx + 14, BY - 8 - bt), (cx + 14, BY + 8 - bt)], fill=BK[1], outline=INK); SE(d, [cx - 4, BY - 4, cx + 4, BY + 4], BK, 1)
    if box: SR(d, [hx - 20, hy - 58, hx + 20, hy - 24], ("#5a3410", "#b07a3a", "#e0b070"), 2); d.line([hx - 20, hy - 50, hx + 20, hy - 50], fill="#5a3410"); d.rectangle([hx - 6, hy - 45, hx + 6, hy - 35], outline="#5a3410")
    return finish(polish(L, 2, 7), 31, 6)
if __name__ == "__main__":
    F = [freddy(), freddy("empty", "mic", "on", -3, 6, brow=2), freddy("look", "head", "wide", 0, 10), freddy("out", "point", "on", 3, 8, step=1), freddy("down", "down", "spin", 0, 12, 4), freddy("empty", "down", "on", 0, 6, bow=3, box=True, brow=3), freddy("bonbon", "mic", "wide", 0, 20, -4), freddy("bonbon", "mic", "cross", 0, 4)]
    W = Image.new("RGB", (140 * len(F), 290), "#1a1428")
    for i, s in enumerate(F): W.paste(s, (140 * i, 5), s)
    for i, (p, kw) in enumerate((("idle", {}), ("shh", {}), ("run", {"step": 1}), ("wave", {}), ("jump", {}), ("tap", {"look": 2}))):
        b = bonbon(p, **kw).resize((88, 104), Image.NEAREST); W.paste(b, (20 + i * 110, 190), b)
    W.resize((W.width * 2, W.height * 2), Image.NEAREST).save("sheet.png"); print("ok")
