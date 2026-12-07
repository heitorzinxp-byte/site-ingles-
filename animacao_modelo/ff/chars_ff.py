"""Funtime Freddy + Bon-Bon — Etapa 1 v3 (Freddy 200x240, pés em 100,225 = 188/200 da altura)."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tvw"))
from chars5 import cap, joint, polish, finish, SE, SR
from PIL import Image, ImageDraw
WH = ("#8c8296", "#eee6f0", "#ffffff"); MG = ("#6a0c58", "#c844a8", "#ee98dc"); BK = ("#060408", "#1e1a24", "#46404e"); BL = ("#14248a", "#3a62e6", "#8cb0ff"); LV = ("#5a5a9a", "#a8a8e8", "#e0e0ff"); INK = "#0e070e"
FY = 207
ARML = {"bonbon": ((-54, 118), (-50, 84)), "empty": ((-54, 118), (-50, 84)), "down": ((-44, 124), (-46, 150)), "look": ((-52, 114), (-24, 104)), "up": ((-52, 80), (-56, 46)), "out": ((-58, 100), (-74, 98))}
ARMR = {"hip": ((112, 236), (76, 266)), "mic": ((52, 122), (48, 98)), "point": ((58, 98), (76, 86)), "down": ((44, 124), (46, 150)), "up": ((52, 80), (56, 46)), "head": ((52, 84), (28, 40)), "out": ((58, 100), (74, 98))}
class _OD:  # desloca todo o desenho do Bon-Bon 8 px para baixo (orelhas completas)
    def __init__(s, d, oy): s.d, s.oy = d, oy
    def _sh(s, xy):
        if isinstance(xy[0], (tuple, list)): return [(p[0], p[1] + s.oy) for p in xy]
        return [v + (s.oy if i % 2 else 0) for i, v in enumerate(xy)]
    def __getattr__(s, n):
        f = getattr(s.d, n)
        return lambda xy, *a, **k: f(s._sh(xy), *a, **k)
def bonbon(pose="idle", eyes="on", legs=True, step=0, look=0):
    """Bon-Bon 48x64, pés em (24,62). pose: idle, shh, wave, run, jump, tap, puppet"""
    L = Image.new("RGBA", (48, 64)); d = _OD(ImageDraw.Draw(L), 8); B = BL; cx = 24
    if legs:
        for s in (-1, 1): k = step * s; fx = cx + s * 6 + k * 3; fy = 53 - (2 if k > 0 else 0); cap(d, (cx + s * 5, 42), (fx, fy - 4), 6, B); SE(d, [fx - 5, fy - 4, fx + 5, fy + 1], LV, 1)
    SR(d, [cx - 10, 27, cx + 10, 46], B, 6); SE(d, [cx - 6, 31, cx + 6, 44], LV, 2)
    A = {"wave2": ((-15, 38), (22, 18)), "laugh": ((-11, 42), (11, 42)), "idle": ((-15, 38), (15, 38)), "shh": ((-15, 38), (2, 22)), "wave": ((-15, 38), (17, 12)), "run": ((-15, 30), (15, 42)), "jump": ((-17, 16), (17, 16)), "tap": ((-15, 38), (20, 30)), "puppet": ((-18, 16), (18, 16))}[pose]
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
def part(d, box, pal, r=None, ell=False, o=4):  # forma com sombra, base e brilho (desenhada em 2x)
    x0, y0, x1, y1 = box; f = (lambda bb, c: d.ellipse(bb, fill=c)) if ell else (lambda bb, c: d.rounded_rectangle(bb, r or 8, fill=c))
    f([x0, y0, x1, y1], pal[0]); f([x0, y0, x1 - o, y1 - o], pal[1]); w, h = x1 - x0, y1 - y0
    f([x0 + w * .12, y0 + h * .1, x0 + w * .42, y0 + h * .38], pal[2]) if w > 16 and h > 16 else None
def limb(d, a, b, w, pal):
    d.line([a, b], fill=pal[0], width=w + 4); d.line([(a[0] - 2, a[1] - 2), (b[0] - 2, b[1] - 2)], fill=pal[1], width=w)
    for p in (a, b): d.ellipse([p[0] - w // 2, p[1] - w // 2, p[0] + w // 2, p[1] + w // 2], fill=pal[1])
    d.line([(a[0] - w // 4, a[1] - w // 4), (b[0] - w // 4, b[1] - w // 4)], fill=pal[2], width=max(2, w // 5))
ARML = {"bonbon": ((-110, 220), (-112, 150)), "empty": ((-110, 220), (-112, 150)), "down": ((-88, 236), (-90, 290)), "look": ((-100, 222), (-46, 204)), "up": ((-104, 150), (-108, 86)), "out": ((-116, 198), (-150, 192))}
ARMR = {"hip": ((112, 236), (76, 266)), "mic": ((98, 236), (92, 190)), "point": ((114, 192), (150, 170)), "down": ((88, 236), (90, 290)), "up": ((104, 150), (108, 86)), "head": ((102, 160), (52, 70)), "out": ((116, 198), (150, 192))}
def freddy(arml="bonbon", armr="mic", eyes="on", look=0, jaw=7, tilt=0, lean=0, step=0, bow=0, box=False, brow=0, hat=True, sz=1., sq=1.):
    Lb = Image.new("RGBA", (400, 440)); d = ImageDraw.Draw(Lb); cx = 200 + lean * 2; hx, hy = cx + tilt * 2, 96; G = ("#7a7088", "#d8cee2", "#f6f0fa"); M2 = ("#7a1468", "#c94aac", "#ef9ee0"); DP = ("#2a0c30", "#5a2260", "#8a4a90")
    for s in (-1, 1):  # pernas
        k = step * s; fx = cx + s * 36 + k * 10; fy = 414 - (12 if k > 0 else 0)
        part(d, [cx + s * 36 - 24, 268, cx + s * 36 + 24, 332], G, 12); part(d, [fx - 21, 326, fx + 21, fy - 20], G, 10); d.line([fx - 2, 346, fx - 2, fy - 26], fill=G[0], width=2); part(d, [cx + s * 36 - 26, 266, cx + s * 36 + 26, 292], M2, 10, o=3)
        part(d, [fx - 26, 318, fx + 26, 342], DP, 10); part(d, [cx + s * 36 - 25, 300, cx + s * 36 + 25, 312], DP, 5, o=2); part(d, [fx - 34, fy - 30, fx + 34, fy], G, 14); part(d, [fx - 20, fy - 28, fx + 20, fy - 16], DP, 6, o=2)
        for x in (-18, -6, 6, 18): d.line([fx + x, fy - 10, fx + x, fy], fill=G[0], width=2)
    part(d, [cx - 70, 248, cx + 70, 298], G, ell=True, o=5); d.arc([cx - 60, 254, cx + 50, 292], 150, 220, fill=G[2], width=3); d.line([cx, 258, cx, 294], fill=G[0], width=2)
    d.ellipse([cx - 58, 232, cx + 58, 262], fill=BK[1]); [d.arc([cx - 56, y - 14, cx + 56, y + 10], 10, 170, fill=BK[2], width=2) for y in (240, 246, 252)]
    d.polygon([(cx - 78, 166), (cx - 66, 152), (cx + 66, 152), (cx + 78, 166), (cx + 66, 246), (cx - 66, 246)], fill=G[0]); d.polygon([(cx - 76, 166), (cx - 64, 154), (cx + 62, 154), (cx + 72, 166), (cx + 62, 242), (cx - 64, 242)], fill=G[1]); d.line([cx - 70, 170, cx - 60, 226], fill=G[2], width=4)
    d.polygon([(cx - 32, 166), (cx + 32, 166), (cx + 44, 228), (cx + 38, 246), (cx - 38, 246), (cx - 44, 228)], fill=M2[0]); d.polygon([(cx - 31, 167), (cx + 29, 167), (cx + 40, 227), (cx + 35, 242), (cx - 37, 242), (cx - 43, 227)], fill=M2[1]); d.line([cx - 30, 176, cx - 36, 222], fill=M2[2], width=3)
    sx_ = cx - 4; d.ellipse([sx_ - 16, 196, sx_ + 16, 226], fill="#1a181e"); d.ellipse([sx_ - 13, 199, sx_ + 13, 223], fill="#3a3842"); [d.point((x, y), fill="#1a181e") for x in range(sx_ - 12, sx_ + 13, 3) for y in range(201, 222, 3) if (x - sx_) ** 2 + (y - 211) ** 2 < 150]
    for y, c in ((231, "#1e3a2a"), (241, "#3a3a40")): d.ellipse([cx - 8, y - 6, cx + 8, y + 6], fill=c, outline=INK); d.ellipse([cx - 5, y - 4, cx - 1, y - 1], fill="#b0b0b0")
    for x in (cx - 12, cx + 12): d.line([x, 140, x, 160], fill=BK[2], width=5)
    for nm, D, s in ((arml, ARML, -1), (armr, ARMR, 1)):  # braços
        if isinstance(nm, tuple): e, h = nm[0], nm[1]; nm = nm[2] if len(nm) > 2 else "x"
        else: e, h = D[nm]
        sh = (cx + s * 70, 176); el = (cx + e[0], e[1]); ha = (cx + h[0], h[1])
        limb(d, sh, el, 32, G); d.ellipse([el[0] - 12, el[1] - 12, el[0] + 12, el[1] + 12], fill=G[0]); d.ellipse([el[0] - 10, el[1] - 11, el[0] + 9, el[1] + 8], fill=G[1]); limb(d, el, ha, 28, G)
        part(d, [sh[0] - 30, 152, sh[0] + 30, 192], M2, ell=True)
        if s > 0 and nm == "mic":
            d.line([ha[0] + 2, ha[1] - 8, ha[0] + 8, ha[1] - 36], fill=BK[1], width=9); part(d, [ha[0] - 6, ha[1] - 62, ha[0] + 22, ha[1] - 34], ("#4a4a56", "#a8a8b8", "#ffffff"), ell=True)
            [d.point((ha[0] + x, ha[1] - y), fill="#5a5a66") for x in range(0, 18, 4) for y in range(40, 58, 4)]
            part(d, [ha[0] - 18, ha[1] - 14, ha[0] + 18, ha[1] + 18], G, ell=True); [d.ellipse([ha[0] - 16 + i * 8, ha[1] - 10, ha[0] - 10 + i * 8, ha[1] - 4], fill=BK[1]) for i in range(4)]
        elif s < 0 and nm in ("bonbon", "empty"): part(d, [ha[0] - 18, ha[1] - 10, ha[0] + 18, ha[1] + 22], G, ell=True); d.ellipse([ha[0] - 8, ha[1] - 4, ha[0] + 8, ha[1] + 10], fill=BK[1])
        else: part(d, [ha[0] - 18, ha[1] - 14, ha[0] + 18, ha[1] + 18], G, ell=True); [d.line([ha[0] + t, ha[1] + 8, ha[0] + t, ha[1] + 22], fill=G[0], width=4) for t in (-10, 0, 10)]
    bt = bow * 6; by = 176
    for s in (-1, 1): d.polygon([(cx, by - s * bt // 3), (cx + s * 36, by - 18 - s * bt), (cx + s * 40, by - s * bt), (cx + s * 36, by + 18 - s * bt)], fill=BK[1], outline=INK)
    d.line([cx - 32, by - 12 + bt, cx - 12, by - 2], fill=BK[2], width=3); d.ellipse([cx - 10, by - 10, cx + 10, by + 10], fill=BK[1], outline=INK)
    Lh = Image.new("RGBA", (400, 440)); d = ImageDraw.Draw(Lh)
    # cabeça (mandíbula -> boca -> crânio -> focinho -> olhos)
    jy = 146 + jaw * 2
    d.rectangle([hx - 48, jy - 8, hx + 48, jy + 6], fill=G[0]); d.chord([hx - 48, jy - 26, hx + 48, jy + 32], 0, 180, fill=G[0]); d.rectangle([hx - 46, jy - 8, hx + 44, jy + 4], fill=G[1]); d.chord([hx - 46, jy - 26, hx + 44, jy + 27], 0, 180, fill=G[1]); d.arc([hx - 40, jy - 20, hx + 36, jy + 24], 30, 150, fill="#a89ab8", width=3); d.arc([hx - 40, jy - 22, hx + 10, jy + 16], 110, 160, fill=G[2], width=3)
    d.rectangle([hx - 40, 128, hx + 40, jy - 4], fill="#1c0616")
    for x in range(hx - 36, hx + 34, 9): d.polygon([(x, jy - 6), (x + 7, jy - 6), (x + 6, jy - 14), (x + 1, jy - 14)], fill="#fff4f0", outline="#8a7c80")
    for s in (-1, 1): ex = hx + s * 54; part(d, [ex - 22, 18, ex + 22, 62], G, ell=True); part(d, [ex - 12, 28, ex + 12, 52], M2, ell=True, o=3)
    d.ellipse([hx - 62, 26, hx + 62, 140], fill=G[0]); d.ellipse([hx - 60, 26, hx + 58, 136], fill=G[1]); d.ellipse([hx - 68, 82, hx + 68, 144], fill=G[0]); d.ellipse([hx - 66, 82, hx + 64, 140], fill=G[1])
    d.ellipse([hx - 48, 32, hx - 10, 64], fill=G[2]); d.line([hx, 26, hx, 66], fill=G[0], width=2); d.arc([hx - 56, 40, hx + 56, 120], 200, 340, fill=G[0], width=2)
    for s in (-1, 1): part(d, [hx + s * 56 - 13, 100, hx + s * 56 + 13, 126], DP, ell=True, o=3); d.ellipse([hx + s * 44 - 5, 108, hx + s * 44 + 5, 118], fill=DP[1])
    MZ = [(hx - 48, 132), (hx - 42, 112), (hx - 26, 102), (hx - 13, 96), (hx - 11, 84), (hx + 11, 84), (hx + 13, 96), (hx + 26, 102), (hx + 42, 112), (hx + 48, 132), (hx + 40, 140), (hx - 40, 140)]
    d.polygon(MZ, fill=M2[0]); d.polygon([(x - (2 if x < hx else 1), y - 2) for x, y in MZ], fill=M2[1]); d.line([(hx - 38, 116), (hx - 18, 104)], fill=M2[2], width=4); d.line([hx, 96, hx, 132], fill=M2[0], width=2)
    d.rounded_rectangle([hx - 14, 80, hx + 14, 96], 7, fill=INK); d.ellipse([hx - 9, 83, hx - 3, 87], fill="#7a7a7a")
    for x in range(hx - 36, hx + 34, 9): d.polygon([(x, 136), (x + 7, 136), (x + 6, 144), (x + 1, 144)], fill="#fff4f0", outline="#8a7c80")
    for s in (-1, 1):
        ex, ey = hx + s * 26, 72
        d.ellipse([ex - 18, ey - 16, ex + 18, ey + 16], fill="#d4cada")
        if eyes == "closed": d.arc([ex - 14, ey - 8, ex + 14, ey + 8], 200, 340, fill=INK, width=4)
        else:
            r = 15 if eyes == "wide" else 13; d.ellipse([ex - r, ey - r, ex + r, ey + r], fill="#ffffff", outline=INK, width=2)
            if eyes == "spin": [d.arc([ex - q, ey - q, ex + q, ey + q], s * 60 + q * 30, s * 60 + q * 30 + 260, fill=BL[1], width=3) for q in (4, 9)]
            else:
                px = ex + (-s * 6 if eyes == "cross" else look * 2); py = ey + (3 if eyes == "cross" else 2); pr = 6 if eyes == "wide" else 8
                d.ellipse([px - pr, py - pr, px + pr, py + pr], fill="#3a7af0", outline=BL[0], width=2); d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=INK); d.ellipse([px - 5, py - 6, px - 2, py - 3], fill="#fff")
            if eyes in ("on", "cross"): d.chord([ex - r - 2, ey - r - 2, ex + r + 2, ey + r + 2], 195, 345, fill=G[1]); d.arc([ex - r - 2, ey - r - 2, ex + r + 2, ey + r + 2], 195, 345, fill=G[0], width=2); d.line([ex - r + 2, ey - 6, ex + r - 2, ey - 6], fill=INK, width=2)
        lift = 8 if eyes == "wide" else 0; b = brow * s * 2
        d.polygon([(ex - 20, ey - 22 - lift + b), (ex + 18, ey - 24 - lift - b), (ex + 18, ey - 16 - lift - b), (ex - 20, ey - 15 - lift + b)], fill=DP[0])
    ht = hx
    if hat: d.ellipse([ht - 26, 24, ht + 26, 36], fill=BK[0]); d.ellipse([ht - 24, 24, ht + 24, 33], fill=BK[1]); d.rounded_rectangle([ht - 16, 0, ht + 16, 30], 4, fill=BK[1]); d.line([ht - 10, 3, ht - 10, 16], fill=BK[2], width=3)
    if box: part(d, [hx - 44, 0, hx + 44, 46], ("#5a3410", "#b07a3a", "#e0b070"), 4); d.line([hx - 44, 14, hx + 44, 14], fill="#5a3410", width=3)
    L = Image.new("RGBA", (400, 480)); L.alpha_composite(Lb, (0, 37)); L.alpha_composite(Lh, (0, 3))
    if arml == "bonbon": bb = bonbon("puppet", legs=False).resize((124, 166), Image.NEAREST); hb = ARML['bonbon'][1]; L.alpha_composite(bb, (cx + hb[0] - 62, hb[1] + 37 - 142))
    L = L.resize((max(1, round(200 * sz / sq ** .5)), max(1, round(240 * sz * sq))), Image.LANCZOS); a_ = L.getchannel("A").point(lambda v: 255 if v > 110 else 0); L.putalpha(a_)
    return finish(L, 31, 0)
if __name__ == "__main__":
    F = [freddy("bonbon", "hip", tilt=4), freddy("bonbon", "mic"), freddy("empty", "mic", "on", -3, 6, brow=2), freddy("look", "head", "wide", 0, 10), freddy("out", "point", "on", 3, 8, step=1), freddy("down", "down", "spin", 0, 12, 4), freddy("empty", "down", "on", 0, 6, bow=3, box=True, brow=3), freddy("bonbon", "mic", "wide", 0, 20, -4), freddy("bonbon", "mic", "cross", 0, 4)]
    W = Image.new("RGB", (200 * len(F), 360), "#1a1428")
    for i, s in enumerate(F): W.paste(s, (200 * i, 0), s)
    for i, (p, kw) in enumerate((("idle", {}), ("shh", {}), ("run", {"step": 1}), ("wave", {}), ("jump", {}), ("tap", {"look": 2}))):
        b = bonbon(p, **kw).resize((96, 128), Image.NEAREST); W.paste(b, (20 + i * 120, 230), b)
    W.resize((W.width * 2, W.height * 2), Image.NEAREST).save("sheet.png"); print("ok")
