"""Rockstar Foxy — Etapa 1: personagens (140x200, pés em 70,188)."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tvw"))
from chars5 import cap, joint, polish, finish, SE, SR, bb
from PIL import Image, ImageDraw
RD = ("#6a0a0a", "#c8241e", "#f05040"); BG = ("#a8604a", "#f0a080", "#ffc8a8"); WD = ("#4a2a10", "#9a6a34", "#c89a5a"); MT = ("#4a4a54", "#b0b0bc", "#ffffff"); INK = "#120808"
FP = {"idle": ((-34, 106), (-34, 128), (34, 106), (36, 128)), "hero": ((-46, 72), (-62, 56), (46, 72), (62, 56)), "hook": ((-34, 106), (-34, 128), (42, 70), (36, 40)),
      "bow": ((-30, 100), (-12, 112), (40, 96), (58, 110)), "give": ((-34, 106), (-34, 128), (42, 92), (62, 86))}
PK = ("#a04050", "#f08a9a", "#ffc0c8"); SM = ("#b0503a", "#f08a6a", "#ffb898")
def hook(d, x, y, up=False):
    d.rectangle([x - 6, y - 4, x + 6, y + 4], fill=MT[1], outline=INK); d.line([x - 5, y - 3, x + 5, y - 3], fill=MT[2])
    k = -1 if up else 1; d.line([x, y - 4 * k, x, y - 10 * k], fill=MT[1], width=3)
    box = [x - 1, y - 26 * k if not up else y + 10, x + 17, y - 8 * k if not up else y + 28]
    if not up: d.arc([x - 1, y - 28, x + 17, y - 10], 80, 380, fill=INK, width=5); d.arc([x - 1, y - 28, x + 17, y - 10], 80, 380, fill=MT[1], width=3); d.arc([x, y - 27, x + 16, y - 11], 190, 290, fill=MT[2]); d.polygon([(x + 15, y - 20), (x + 19, y - 16), (x + 13, y - 15)], fill=MT[2], outline=INK)
def foxy(arm="idle", jaw=10, eye="on", tilt=0, lean=0, step=0):
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; hx, hy = cx + tilt - 2, 38
    # cauda grande e curva
    T = [(cx - 14, 128), (cx - 34, 134), (cx - 52, 128), (cx - 62, 112), (cx - 58, 100), (cx - 50, 108), (cx - 44, 120), (cx - 30, 124), (cx - 14, 120)]
    d.polygon(T, fill=RD[1], outline=RD[0]); d.line(T[1:5], fill=RD[2]); d.polygon([(cx - 62, 112), (cx - 66, 96), (cx - 56, 92), (cx - 50, 108), (cx - 58, 104)], fill=SM[1], outline=SM[0])
    lx, rx = cx - 13 + step * 4, cx + 13 - step * 4
    SE(d, [cx - 22, 118, cx + 22, 140], RD, 3)  # quadril
    cap(d, (cx - 12, 134), (lx, 156), 14, RD); SE(d, [lx - 7, 151, lx + 7, 163], RD, 2); cap(d, (lx, 160), (lx, 178), 12, RD)
    SR(d, [lx - 14, 176, lx + 10, 189], RD, 4); [d.line([lx + t, 183, lx + t, 189], fill=RD[0]) for t in (-9, -4, 1, 6)]; d.line([lx - 12, 178, lx + 6, 178], fill=RD[2])
    cap(d, (cx + 12, 134), (rx, 154), 14, RD); SE(d, [rx - 7, 150, rx + 7, 161], RD, 2); SR(d, [rx - 7, 158, rx + 7, 164], WD, 2)
    d.polygon([(rx - 6, 163), (rx + 6, 163), (rx + 2, 189), (rx - 2, 189)], fill=WD[1], outline=WD[0]); [d.line([rx - 5 + i, y, rx + 5 - i, y + 1], fill=WD[0]) for i, y in ((1, 170), (2, 177), (3, 183))]; d.line([rx - 3, 165, rx - 1, 186], fill=WD[2])
    # tronco
    d.polygon([(cx - 32, 70), (cx + 32, 70), (cx + 26, 112), (cx + 18, 124), (cx - 18, 124), (cx - 26, 112)], fill=RD[1], outline=RD[0])
    d.line([(cx - 30, 72), (cx - 24, 112)], fill=RD[2], width=2); d.line([(cx + 24, 76), (cx + 20, 116)], fill=RD[0], width=2)
    SE(d, [cx - 22, 74, cx + 22, 112], SM, 3); d.ellipse([cx - 16, 78, cx - 4, 88], fill=SM[2])
    st = [(cx + 1 + 11 * math.sin(i * math.pi / 5) * (1 if i % 2 == 0 else .42), 94 - 11 * math.cos(i * math.pi / 5) * (1 if i % 2 == 0 else .42)) for i in range(10)]
    d.polygon(st, fill="#ffc818", outline="#8a5a00"); d.polygon([st[0], st[1], (cx + 1, 94), st[9]], fill="#ffe870")
    d.line([cx - 14, 118, cx + 14, 118], fill=RD[0])
    P = FP[arm] if isinstance(arm, str) else arm
    for i, s in ((0, -1), (2, 1)):
        sh = (cx + s * 30, 76); el = (cx + P[i][0], P[i][1]); ha = (cx + P[i + 1][0], P[i + 1][1])
        cap(d, sh, el, 14, RD); SE(d, [el[0] - 6, el[1] - 6, el[0] + 6, el[1] + 6], RD, 2); cap(d, el, ha, 12, RD)
        if s < 0:
            SE(d, [ha[0] - 8, ha[1] - 6, ha[0] + 8, ha[1] + 8], RD, 2)
            for t in (-6, -2, 2, 6): cap(d, (ha[0] + t, ha[1] + 5), (ha[0] + t, ha[1] + 12), 3, RD)
        else: hook(d, ha[0], ha[1])
        SE(d, [sh[0] - 11, sh[1] - 10, sh[0] + 11, sh[1] + 10], RD, 3)  # ombreira
    cap(d, (cx, 62), (cx, 72), 12, ("#3a3a40", "#6a6a74", "#9a9aa4"))
    # orelhas
    for ex, tip in ((hx - 14, (hx - 26, hy - 50)), (hx + 10, (hx + 16, hy - 52))):
        E = [(ex - 10, hy - 14), tip, (ex + 10, hy - 18)]; d.polygon(E, fill=RD[1], outline=RD[0])
        d.polygon([(ex - 5, hy - 17), (tip[0] * .8 + ex * .2, tip[1] * .8 + (hy - 16) * .2), (ex + 5, hy - 19)], fill=PK[1]); d.line([E[0], tip], fill=RD[2])
    for k, (dx, dy) in enumerate(((-6, -34), (-1, -38), (4, -33))): d.polygon([(hx - 4 + k * 3, hy - 20), (hx + dx, hy + dy), (hx + 1 + k * 3, hy - 20)], fill=RD[0 if k == 1 else 1])
    SE(d, [hx - 24, hy - 24, hx + 20, hy + 16], RD, 4); d.arc([hx - 20, hy - 22, hx + 12, hy + 4], 200, 300, fill=RD[2], width=2)
    # mandíbula + boca
    jy = hy + 10 + jaw
    d.polygon([(hx - 14, hy + 8), (hx + 40, hy + 6), (hx + 36, jy + 4), (hx - 10, jy + 2)], fill="#2a0606")
    d.polygon([(hx - 14, jy), (hx + 34, jy + 2), (hx + 30, jy + 9), (hx - 6, jy + 12), (hx - 16, jy + 6)], fill=SM[1], outline=SM[0]); d.line([hx - 10, jy + 10, hx + 28, jy + 8], fill=RD[1], width=2)
    for i, x in enumerate(range(hx - 10, hx + 32, 4)):
        g = "#ffcc20" if i in (2, 7) else "#f4f0e8"; d.polygon([(x, jy + 1), (x + 3, jy + 1), (x + 1, jy - 5)], fill=g, outline="#8a8070")
    # focinho comprido
    d.polygon([(hx - 8, hy - 8), (hx + 20, hy - 6), (hx + 44, hy - 2), (hx + 46, hy + 6), (hx + 40, hy + 9), (hx - 14, hy + 10)], fill=SM[1], outline=SM[0])
    d.line([hx + 2, hy - 6, hx + 42, hy - 1], fill=SM[2], width=2)
    for i, x in enumerate(range(hx - 10, hx + 40, 4)):
        g = "#ffcc20" if i in (3, 8) else "#f4f0e8"; d.polygon([(x, hy + 9), (x + 3, hy + 9), (x + 1, hy + 9 + 6 + (i % 2) * 2)], fill=g, outline="#8a8070")
    SE(d, [hx + 38, hy - 5, hx + 49, hy + 4], ("#000", "#141010", "#4a4040"), 1)
    for p in ((hx + 28, hy + 2), (hx + 31, hy), (hx + 32, hy + 4)): d.point(p, fill=SM[0])
    # olho + tapa-olho
    d.line([hx - 24, hy - 20, hx + 18, hy - 2], fill=INK, width=3)
    SE(d, [hx - 16, hy - 16, hx - 2, hy - 2], ("#000", "#0e0e0e", "#3a3a3a"), 1)
    if eye == "closed": d.arc([hx + 2, hy - 14, hx + 16, hy - 2], 20, 160, fill=INK, width=2)
    else:
        d.ellipse([hx + 2, hy - 16, hx + 17, hy - 1], fill="#fff6e8", outline=INK)
        if eye == "evil": d.ellipse([hx + 7, hy - 11, hx + 14, hy - 4], fill="#ff3010"); d.ellipse([hx + 9, hy - 9, hx + 12, hy - 6], fill="#000")
        else: d.ellipse([hx + 7, hy - 12, hx + 16, hy - 3], fill="#f09018", outline="#7a3a00"); d.ellipse([hx + 10, hy - 9, hx + 14, hy - 5], fill="#000"); d.point((hx + 11, hy - 9), fill="#fff")
    br = 4 if eye == "evil" else 0
    d.polygon([(hx, hy - 18 + br), (hx + 18, hy - 22 - br), (hx + 18, hy - 18 - br), (hx + 1, hy - 14 + br)], fill=RD[0])
    SE(d, [hx + 4, hy + 0, hx + 14, hy + 6], SM, 1)
    return finish(polish(L, 2, 3), 54, 8)
def parrot(flap=0, tilt=0):  # papagaio pino 40x40, pés em (20,38)
    L = Image.new("RGBA", (40, 40)); d = ImageDraw.Draw(L); G = ("#185a10", "#3cb020", "#86e858"); Y = ("#a08a10", "#f0e040", "#fffab0"); t = tilt
    for s in (-1, 1):
        if flap: d.polygon([(20 + s * 7, 20), (20 + s * 19, 6), (20 + s * 17, 14), (20 + s * 11, 26)], fill=G[2], outline=G[0])
        else: d.polygon([(20 + s * 7, 18), (20 + s * 15, 24), (20 + s * 13, 30), (20 + s * 8, 28)], fill=G[1], outline=G[0])
    SE(d, [11, 16, 29, 38], G, 2); SE(d, [14, 21, 26, 36], Y, 1)
    SE(d, [12 + t, 3, 28 + t, 19], G, 2); d.ellipse([15 + t, 5, 20 + t, 9], fill=G[2])
    d.polygon([(19 + t, 4), (21 + t, -1 + 1), (24 + t, 0), (22 + t, 5)], fill=G[1], outline=G[0])
    d.polygon([(25 + t, 10), (32 + t, 12), (30 + t, 15), (25 + t, 15)], fill="#f08a18", outline="#6a3000"); d.line([26 + t, 13, 30 + t, 13], fill="#a04a00")
    d.ellipse([20 + t, 8, 26 + t, 14], fill="#ffffff", outline=INK); d.point((23 + t, 11), fill="#2a6ae8"); d.point((24 + t, 11), fill="#2a6ae8"); d.point((23 + t, 10), fill="#000")
    d.line([20 + t, 6, 26 + t, 7], fill=G[0], width=2)
    d.line([12 + t, 7, 22 + t, 11], fill=INK); d.ellipse([14 + t, 8, 19 + t, 13], fill=INK)
    for x in (17, 23): d.line([x, 36, x, 39], fill="#f08a18"); d.line([x - 1, 39, x + 1, 39], fill="#f08a18")
    return L
WP = ("#2a1040", "#5a2a88", "#8a5ac0"); WS = ("#3a1a58", "#7a4ab0", "#b08ae0"); PN = ("#0a0a14", "#1e1e30", "#34344a")
def william(pose="sit", eyes="on", mouth="flat", sweat=False, lean=0, rarm=None):
    """pose: sit, reach, thumb, scared (sempre sentado, visto de frente)"""
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean
    for s in (-1, 1):
        kx = cx + s * 14; SE(d, [kx - 10, 128, kx + 10, 150], PN, 2)  # coxa em escorço
        cap(d, (kx, 146), (kx + s * 2, 178), 11, PN); SR(d, [kx + s * 2 - 9, 176, kx + s * 2 + 10, 188], ("#000", "#141418", "#3a3a44"), 3)
    SR(d, [cx - 20, 72, cx + 20, 132], WP, 7); d.polygon([(cx - 8, 72), (cx, 82), (cx + 8, 72)], fill=WS[1])
    d.polygon([(cx - 12, 72), (cx - 2, 84), (cx - 6, 72)], fill=WP[2]); d.polygon([(cx + 12, 72), (cx + 2, 84), (cx + 6, 72)], fill=WP[2])
    d.line([cx, 84, cx, 128], fill=WP[0]); [d.point((cx + 2, y), fill="#d0c040") for y in (92, 104, 116)]
    SR(d, [cx - 16, 88, cx - 6, 96], ("#8a6a00", "#e0b020", "#fff080"), 1); d.rectangle([cx - 20, 124, cx + 20, 128], fill=WP[0])
    SR(d, [cx - 3, 123, cx + 3, 129], ("#6a6a6a", "#c0c0c0", "#fff"), 1)
    arms = {"sit": ((-26, 104), (-20, 126), (26, 104), (20, 126)), "reach": ((-26, 104), (-20, 126), (34, 84), (56, 76)), "thumb": ((-26, 104), (-20, 126), (32, 98), (36, 76)),
            "scared": ((-32, 70), (-32, 46), (32, 70), (32, 46))}[pose if pose in ("sit", "reach", "thumb", "scared") else "sit"]
    if rarm: arms = arms[:2] + rarm
    for i, s in ((0, -1), (2, 1)):
        sh = (cx + s * 19, 80); el = (cx + arms[i][0], arms[i][1]); ha = (cx + arms[i + 1][0], arms[i + 1][1]); cap(d, sh, el, 10, WP); cap(d, el, ha, 9, WP); SE(d, [ha[0] - 5, ha[1] - 5, ha[0] + 5, ha[1] + 5], WS, 1)
        if (pose == "reach" or rarm) and s > 0: d.line([ha[0] + 4, ha[1], ha[0] + 11, ha[1] - 2], fill=WS[1], width=3)
        if pose == "thumb" and s > 0: d.line([ha[0], ha[1] - 4, ha[0], ha[1] - 12], fill=WS[1], width=3); d.point((ha[0] - 1, ha[1] - 12), fill=WS[2])
        if pose == "scared": [d.line([ha[0] + t, ha[1] - 4, ha[0] + t * 1.6, ha[1] - 11], fill=WS[1], width=2) for t in (-4, 0, 4)]
    cap(d, (cx, 62), (cx, 74), 9, WS); hx, hy = cx, 44
    for s in (-1, 1): SE(d, [hx + s * 17 - 3, hy - 6, hx + s * 17 + 3, hy + 4], WS, 1)
    SE(d, [hx - 17, hy - 20, hx + 17, hy + 18], WS, 4); d.ellipse([hx - 12, hy - 16, hx - 4, hy - 8], fill=WS[2])
    d.polygon([(hx - 18, hy - 4), (hx - 18, hy - 18), (hx - 10, hy - 26), (hx + 4, hy - 27), (hx + 16, hy - 22), (hx + 18, hy - 6), (hx + 12, hy - 15), (hx + 6, hy - 12), (hx - 2, hy - 16), (hx - 10, hy - 12)], fill=WP[0])
    d.line([hx - 8, hy - 22, hx + 6, hy - 24], fill=WP[1])
    big = eyes == "wide"
    for s in (-1, 1):
        ex = hx + s * 7; r = 5 if big else 3; d.ellipse([ex - r, hy - 4 - r, ex + r, hy - 4 + r], fill="#ffffff", outline=INK); d.point((ex, hy - 4), fill=INK) if big else None
        d.line([ex - 4, hy - 10 - big * 3 + (s * 1 if sweat and not big else 0), ex + 4, hy - 10 - big * 3 - (s * 1 if sweat and not big else 0)], fill=WP[0], width=2)
    d.line([hx, hy, hx + 1, hy + 4], fill=WS[0])
    if mouth == "flat": d.line([hx - 5, hy + 10, hx + 5, hy + 10], fill=INK, width=2)
    elif mouth == "smile": d.arc([hx - 7, hy + 3, hx + 7, hy + 13], 20, 160, fill=INK, width=2)
    elif mouth == "forced": d.rectangle([hx - 7, hy + 8, hx + 7, hy + 12], fill="#ffffff", outline=INK); [d.line([x, hy + 8, x, hy + 12], fill=INK) for x in (hx - 3, hx + 1, hx + 5)]
    else: d.ellipse([hx - 5, hy + 5, hx + 5, hy + 16], fill="#1a0a20"); d.ellipse([hx - 3, hy + 12, hx + 3, hy + 16], fill="#c04060")
    if sweat: [d.polygon([(hx + s * 15, hy - 12), (hx + s * 13, hy - 5), (hx + s * 17, hy - 5)], fill="#8ad0ff", outline="#3a7ab0") for s in (-1, 1)]
    return finish(polish(L, 2, 5), 9, 10)
def musicman(crash=0, confused=False):  # Music Man UCN corpo inteiro 200x220, pés em y~214
    L = Image.new("RGBA", (200, 220)); d = ImageDraw.Draw(L)
    LI = ("#7a5a8a", "#e0c4ec", "#fff0ff"); PU = ("#4a2068", "#9a5ac8", "#d0a0f0"); PI = ("#a01850", "#f04a90", "#ff9ac8"); RD_ = ("#b0b0c0", "#e8d8f0", "#ffffff")
    # pernas de aranha: varetas lilás, juntas roxas, bases roxas
    for s in (-1, 1):
        for k in (0, 1):
            hip = (100 + s * (14 + k * 10), 160 - k * 4); kn = (100 + s * (46 + k * 30), 150 - k * 6); ft = (100 + s * (38 + k * 34), 206)
            cap(d, hip, kn, 4, RD_); SE(d, [kn[0] - 5, kn[1] - 5, kn[0] + 5, kn[1] + 5], PU, 1)
            d.polygon([(kn[0] - 3, kn[1] + 4), (kn[0] + 3, kn[1] + 4), (ft[0] + 4, ft[1] - 4), (ft[0] - 4, ft[1] - 4)], fill=RD_[1], outline=RD_[0]); d.line([kn[0] - 1, kn[1] + 6, ft[0] - 2, ft[1] - 6], fill=RD_[2])
            SE(d, [ft[0] - 10, ft[1] - 5, ft[0] + 10, ft[1] + 5], PU, 1)
    # corpo esférico com listras rosa e alto-falante
    SE(d, [72, 108, 128, 166], LI, 3)
    for s in (-1, 1): d.chord([72 + (s > 0) * 30, 110, 98 + (s > 0) * 30, 164], 90 + (s > 0) * 180, 270 + (s > 0) * 180, fill=PI[1]) if False else d.arc([76 + s * 6, 110, 124 + s * 6, 164], 250 if s < 0 else -70, 290 if s < 0 else -110, fill=PI[1], width=6)
    d.ellipse([86, 126, 114, 150], fill=PU[1], outline=PU[0]); d.ellipse([90, 130, 110, 146], fill="#6a6070")
    for x in range(92, 110, 3): d.line([x, 131, x, 145], fill="#9a90a0")
    for y in range(132, 146, 3): d.line([91, y, 109, y], fill="#9a90a0")
    for y in (116, 154): d.rectangle([94, y, 106, y + 5], fill="#2a2030", outline=PU[0])
    cap(d, (100, 96), (100, 110), 6, ("#2a2a30", "#5a5a64", "#9a9aa4"))
    # cabeça de palhaço
    SR(d, [56, 28, 144, 100], LI, 24); d.arc([60, 30, 120, 70], 190, 260, fill=LI[2], width=3)
    for s in (-1, 1): d.polygon([(100 + s * 8, 34), (100 + s * 34, 34), (100 + s * 34, 44), (100 + s * 8, 44)], fill=PI[1])
    for s in (-1, 1): SE(d, [100 + s * 38 - 6, 60, 100 + s * 38 + 6, 72], PU, 1)
    for s in (-1, 1):
        ex = 100 + s * 18; d.ellipse([ex - 14, 40, ex + 14, 64], fill=LI[0]); d.ellipse([ex - 12, 42, ex + 12, 62], fill="#0a0612")
        ox, oy = (s * 3, -4) if confused else (0, 0)
        d.ellipse([ex - 7 + ox, 46 + oy, ex - 1 + ox, 52 + oy], fill="#f0a020"); d.ellipse([ex + 1 + ox, 45 + oy, ex + 7 + ox, 51 + oy], fill="#3a6aff"); d.ellipse([ex - 2 + ox, 53 + oy, ex + 4 + ox, 58 + oy], fill="#ffffff"); d.point((ex + 7 + ox, 55 + oy), fill="#ff40e0")
        if confused: d.line([ex - 12, 34 + (s > 0) * 4, ex + 12, 34 - (s > 0) * 3], fill=PU[0], width=3)
    d.polygon([(96, 46), (104, 46), (110, 66), (90, 66)], fill=PI[1], outline=PI[0]); d.line([98, 50, 96, 62], fill=PI[2])
    d.rounded_rectangle([66, 68, 134, 96], 8, fill=PI[1], outline=PI[0]); d.rectangle([70, 72, 130, 92], fill="#1a0810")
    for x in range(71, 129, 6): d.rectangle([x, 72, x + 4, 80], fill="#fff6ff", outline="#9a8aa0"); d.rectangle([x, 84, x + 4, 92], fill="#fff6ff", outline="#9a8aa0")
    for x in (88, 104): d.rounded_rectangle([x, 98, x + 10, 103], 2, fill=PU[1], outline=PU[0])
    # cartola
    SE(d, [72, 22, 128, 32], ("#0a0a0a", "#2a2a2e", "#5a5a60"), 1); SR(d, [82, 0, 118, 26], ("#0a0a0a", "#2a2a2e", "#6a6a72"), 3)
    d.rectangle([82, 16, 118, 21], fill=PI[2]); d.line([86, 2, 86, 24], fill="#7a7a84")
    # braços + mãos + pratos
    for s in (-1, 1):
        hx = 100 + s * (66 - crash * 30); sh = (100 + s * 26, 124)
        cap(d, sh, (100 + s * 52, 128), 6, RD_); SR(d, [100 + s * 50 - 12, 108, 100 + s * 50 + 12, 146], PU, 6)
        cx_ = hx - s * 14; d.polygon([(cx_, 64), (cx_ + s * 8, 92), (cx_, 120), (cx_ - s * 6, 92)], fill="#e08a20", outline="#7a3a00"); d.line([cx_, 70, cx_ + s * 3, 92], fill="#ffc060")
        d.ellipse([hx - 12, 82, hx + 12, 104], outline=RD_[0], width=2)
        SE(d, [hx - 12, 82, hx + 12, 106], LI, 3); [d.line([hx - 8, y, hx + 8, y], fill=LI[0]) for y in (90, 96)]
        if crash > .7: [d.line([100 + s * 6, 70 + t, 100 + s * 18, 64 + t * 2], fill="#fff4a0", width=2) for t in (-6, 4, 14)]
    if confused: d.text((140, 4), "?", fill="#ffe040"); d.text((141, 4), "?", fill="#ffe040")
    return L
if __name__ == "__main__":
    S = [foxy(), foxy("hero", 14), foxy("hook", 18, "evil", tilt=6), foxy("bow", 2, "closed"), william("sit", "on", "flat", True), william("reach", "on", "smile"), william("thumb", "on", "forced"), william("scared", "wide", "open", True)]
    W = Image.new("RGB", (140 * len(S), 440), "#1a1428")
    for i, s in enumerate(S): W.paste(s, (140 * i, 5), s)
    p = parrot(); W.paste(p.resize((80, 80), Image.NEAREST), (20, 220), p.resize((80, 80), Image.NEAREST)); p = parrot(1); W.paste(p.resize((80, 80), Image.NEAREST), (120, 220), p.resize((80, 80), Image.NEAREST))
    m = musicman(); W.paste(m, (260, 210), m); m = musicman(1, True); W.paste(m, (480, 210), m)
    W.resize((W.width * 2, W.height * 2), Image.NEAREST).save("sheet.png"); print("ok")
