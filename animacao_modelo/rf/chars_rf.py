"""Rockstar Foxy — Etapa 1: personagens (140x200, pés em 70,188)."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tvw"))
from chars5 import cap, joint, polish, finish, SE, SR, bb
from PIL import Image, ImageDraw
RD = ("#6a0a0a", "#c8241e", "#f05040"); BG = ("#a8604a", "#f0a080", "#ffc8a8"); WD = ("#4a2a10", "#9a6a34", "#c89a5a"); MT = ("#4a4a54", "#b0b0bc", "#ffffff"); INK = "#120808"
FP = {"idle": ((-36, 104), (-38, 126), (36, 104), (38, 126)), "hero": ((-44, 70), (-62, 56), (44, 70), (62, 56)), "hook": ((-36, 104), (-38, 126), (40, 64), (34, 36)),
      "bow": ((-30, 100), (-14, 112), (40, 96), (58, 110)), "give": ((-36, 104), (-38, 126), (40, 90), (60, 84))}
def foxy(arm="idle", jaw=6, eye="on", tilt=0, lean=0, step=0):
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; hx, hy = cx + tilt, 40
    for k in range(3): d.polygon([(cx - 14, 130), (cx - 50 - k * 4, 150 - k * 8), (cx - 40, 160 - k * 4)], fill=RD[1] if k < 2 else BG[1], outline=RD[0])  # cauda
    lx, rx = cx - 13 + step * 4, cx + 13 - step * 4
    cap(d, (cx - 13, 132), (lx, 160), 14, RD); cap(d, (lx, 160), (lx, 180), 12, RD); SE(d, [lx - 13, 178, lx + 13, 190], RD, 3); [d.line([lx + t, 183, lx + t, 189], fill=RD[0]) for t in (-5, 0, 5)]
    cap(d, (cx + 13, 132), (rx, 158), 14, RD); d.polygon([(rx - 6, 158), (rx + 6, 158), (rx + 2, 188), (rx - 2, 188)], fill=WD[1], outline=WD[0]); d.line([rx - 3, 162, rx - 1, 186], fill=WD[2])  # perna de pau
    SE(d, [cx - 30, 66, cx + 30, 136], RD, 4); SE(d, [cx - 20, 76, cx + 18, 120], BG, 3)
    st = [(cx + 1.5 * 8 * math.sin(i * math.pi / 5) * (1 if i % 2 == 0 else .45), 96 - 8 * math.cos(i * math.pi / 5) * (1 if i % 2 == 0 else .45) * 1.5) for i in range(10)]; d.polygon(st, fill="#ffd020", outline="#8a6a00")
    P = FP[arm]
    for i, s in ((0, -1), (2, 1)):
        sh = (cx + s * 28, 78); el = (cx + P[i][0], P[i][1]); ha = (cx + P[i + 1][0], P[i + 1][1]); cap(d, sh, el, 13, RD); joint(d, el, 3); cap(d, el, ha, 11, RD)
        if s < 0: SE(d, [ha[0] - 8, ha[1] - 6, ha[0] + 8, ha[1] + 8], RD, 2); [d.line([ha[0] + t, ha[1] + 4, ha[0] + t, ha[1] + 11], fill=RD[0], width=3) for t in (-4, 0, 4)]
        else: d.rectangle([ha[0] - 5, ha[1] - 3, ha[0] + 5, ha[1] + 3], fill=MT[1], outline=INK); d.arc([ha[0] - 4, ha[1] - 20, ha[0] + 14, ha[1] - 2], 90, 360, fill=MT[1], width=3); d.arc([ha[0] - 4, ha[1] - 20, ha[0] + 14, ha[1] - 2], 200, 300, fill=MT[2])  # gancho
    for s in (-1, 1): d.polygon([(hx + s * 8, hy - 16), (hx + s * 20, hy - 40), (hx + s * 24, hy - 10)], fill=RD[1], outline=RD[0]); d.polygon([(hx + s * 11, hy - 16), (hx + s * 19, hy - 32), (hx + s * 21, hy - 13)], fill="#f0a0a0")
    d.polygon([(hx - 2, hy - 22), (hx + 2, hy - 30), (hx + 6, hy - 22)], fill=RD[1])
    SE(d, [hx - 22, hy - 22, hx + 22, hy + 16], RD, 4)
    d.polygon([(hx - 14, hy + 2), (hx + 26, hy - 2), (hx + 28, hy + 8), (hx - 10, hy + 14)], fill=BG[1], outline=BG[0]); SE(d, [hx + 22, hy - 4, hx + 30, hy + 3], ("#000", "#1a1010", "#3a3030"), 1)  # focinho
    d.polygon([(hx - 12, hy + 14 + jaw), (hx + 24, hy + 10 + jaw), (hx + 22, hy + 18 + jaw), (hx - 8, hy + 22 + jaw)], fill=BG[1], outline=BG[0]); d.rectangle([hx - 10, hy + 12, hx + 22, hy + 12 + jaw], fill="#1a0606")
    for x in range(hx - 10, hx + 24, 4): d.polygon([(x, hy + 10), (x + 3, hy + 10), (x + 1, hy + 15)], fill="#ffe040" if x % 3 == 0 else "#f4f0e8"); d.polygon([(x, hy + 14 + jaw), (x + 3, hy + 14 + jaw), (x + 1, hy + 9 + jaw)], fill="#f4f0e8")
    d.line([hx - 22, hy - 16, hx + 20, hy - 6], fill=INK, width=2); SE(d, [hx - 14, hy - 14, hx - 2, hy - 2], ("#000", "#101010", "#303030"), 1)  # tapa-olho
    if eye == "on": d.ellipse([hx + 3, hy - 13, hx + 15, hy - 2], fill="#ffffff", outline=INK); d.ellipse([hx + 7, hy - 10, hx + 13, hy - 4], fill="#f0a020"); d.point((hx + 10, hy - 7), fill="#000")
    elif eye == "evil": d.ellipse([hx + 3, hy - 13, hx + 15, hy - 2], fill="#000", outline=INK); d.point((hx + 9, hy - 7), fill="#ffffff"); d.line([hx + 2, hy - 16, hx + 16, hy - 12], fill=INK, width=3)
    else: d.line([hx + 3, hy - 7, hx + 15, hy - 7], fill=INK, width=2)
    d.line([hx + 2, hy - 16, hx + 16, hy - 17 - (eye == "on") * 2], fill=RD[0], width=3)  # sobrancelha
    return finish(polish(L, 5, 3), 54, 20)
def parrot(flap=0, tilt=0):  # papagaio pequeno 40x40, pés em (20,38)
    L = Image.new("RGBA", (40, 40)); d = ImageDraw.Draw(L); G = ("#1a5a10", "#40b020", "#80e050")
    for s in (-1, 1): d.polygon([(20 + s * 6, 20), (20 + s * (16 + flap * 2), 14 - flap * 8), (20 + s * 12, 28)], fill=G[1] if not flap else G[2], outline=G[0])
    SE(d, [12, 14, 28, 36], G, 2); SE(d, [15, 22, 25, 34], ("#a89a10", "#f0e040", "#fff8a0"), 1)
    SE(d, [13 + tilt, 4, 27 + tilt, 18], G, 2); d.polygon([(20 + tilt, 2), (23 + tilt, -4 + 4), (24 + tilt, 6)], fill=G[1])
    d.polygon([(25 + tilt, 10), (32 + tilt, 12), (25 + tilt, 15)], fill="#f09020", outline="#7a3a00")
    d.ellipse([20 + tilt, 8, 25 + tilt, 13], fill="#ffffff", outline=INK); d.point((23 + tilt, 10), fill="#2060e0"); d.line([13 + tilt, 7, 22 + tilt, 12], fill=INK); d.ellipse([15 + tilt, 9, 19 + tilt, 13], fill=INK)
    d.line([18, 36, 18, 39], fill="#f09020"); d.line([22, 36, 22, 39], fill="#f09020")
    return finish(L.resize((40, 40)), 3, 0) if False else L
WP = ("#2a1040", "#5a2a88", "#8a5ac0"); WS = ("#3a1a58", "#7a4ab0", "#a87ad8")
def william(pose="sit", eyes="on", mouth="flat", sweat=False, lean=0):
    """pose: sit (cadeira), reach (estende o dedo), thumb, scared"""
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = 20 if pose != "stand" else 0
    for s in (-1, 1):
        if y0: cap(d, (cx + s * 9, 128), (cx + s * 12 + 20, 132), 11, ("#0a0a14", "#1e1e30", "#34344a")); cap(d, (cx + s * 12 + 20, 132), (cx + s * 12 + 22, 178), 10, ("#0a0a14", "#1e1e30", "#34344a"))
        else: cap(d, (cx + s * 9, 128), (cx + s * 10, 180), 11, ("#0a0a14", "#1e1e30", "#34344a"))
        d.ellipse([cx + s * 10 + (22 if y0 else 0) - 9, 178, cx + s * 10 + (22 if y0 else 0) + 9, 188], fill="#101018")
    SR(d, [cx - 18, 72, cx + 18, 130], WP, 6); d.line([cx, 76, cx, 128], fill=WP[0]); [d.point((cx + 2, y), fill="#d0c040") for y in (86, 98, 110)]
    arms = {"sit": ((-24, 104), (-20, 124), (24, 104), (20, 124)), "reach": ((-24, 104), (-20, 124), (32, 84), (54, 76)), "thumb": ((-24, 104), (-20, 124), (30, 96), (34, 74)),
            "scared": ((-30, 70), (-30, 46), (30, 70), (30, 46))}[pose if pose in ("sit", "reach", "thumb", "scared") else "sit"]
    for i, s in ((0, -1), (2, 1)):
        sh = (cx + s * 18, 78); el = (cx + arms[i][0], arms[i][1]); ha = (cx + arms[i + 1][0], arms[i + 1][1]); cap(d, sh, el, 9, WP); cap(d, el, ha, 8, WP); SE(d, [ha[0] - 5, ha[1] - 5, ha[0] + 5, ha[1] + 5], WS, 1)
        if pose == "reach" and s > 0: d.line([ha[0] + 4, ha[1], ha[0] + 11, ha[1] - 2], fill=WS[1], width=3)
        if pose == "thumb" and s > 0: d.line([ha[0], ha[1] - 4, ha[0], ha[1] - 11], fill=WS[1], width=3)
    cap(d, (cx, 62), (cx, 72), 8, WS); hx, hy = cx, 44
    SE(d, [hx - 17, hy - 20, hx + 17, hy + 18], WS, 4); d.polygon([(hx - 17, hy - 8), (hx - 14, hy - 24), (hx + 14, hy - 24), (hx + 17, hy - 8), (hx + 8, hy - 16), (hx - 6, hy - 14)], fill=WP[0])  # cabelo
    big = eyes == "wide"
    for s in (-1, 1): ex = hx + s * 7; r = 5 if big else 3; d.ellipse([ex - r, hy - 4 - r, ex + r, hy - 4 + r], fill="#ffffff", outline=INK); d.point((ex, hy - 4), fill=INK) if big else None
    if mouth == "flat": d.line([hx - 5, hy + 9, hx + 5, hy + 9], fill=INK, width=2)
    elif mouth == "smile": d.arc([hx - 7, hy + 2, hx + 7, hy + 12], 20, 160, fill=INK, width=2)
    elif mouth == "forced": d.rectangle([hx - 7, hy + 7, hx + 7, hy + 11], fill="#ffffff", outline=INK); [d.line([x, hy + 7, x, hy + 11], fill=INK) for x in (hx - 3, hx + 1, hx + 5)]
    else: d.ellipse([hx - 5, hy + 5, hx + 5, hy + 15], fill="#1a0a20")
    if sweat: [d.polygon([(hx + s * 15, hy - 12), (hx + s * 13, hy - 6), (hx + s * 17, hy - 6)], fill="#8ad0ff") for s in (-1, 1)]
    return finish(polish(L, 6, 5), 9, 30)
def musicman(crash=0, confused=False):  # cabeça + braços com pratos (200x160)
    L = Image.new("RGBA", (200, 160)); d = ImageDraw.Draw(L); B = ("#141018", "#2a2430", "#4a4250")
    for s in (-1, 1):
        for k in range(3): d.line([100 + s * 30, 100, 100 + s * (60 + k * 14), 150], fill=B[1], width=5)
        px = 100 + s * (70 - crash * 22); cap(d, (100 + s * 30, 80), (px, 60), 8, B); d.ellipse([px - 24, 50, px + 24, 64], fill="#e0b030", outline="#6a4a00", width=2); d.ellipse([px - 4, 54, px + 4, 60], fill="#a07010")
    SE(d, [56, 40, 144, 120], B, 4); d.chord([64, 70, 136, 116], 0, 180, fill="#f4f0e8", outline=INK); [d.line([x, 92, x, 112], fill=INK) for x in range(70, 132, 6)]
    for s in (-1, 1): d.ellipse([100 + s * 20 - 9, 56, 100 + s * 20 + 9, 74], fill="#ffffff", outline=INK); d.point((100 + s * 20 + (s if confused else 0), 66 - (4 if confused else 0)), fill=INK)
    for s in (-1, 1): d.ellipse([100 + s * 34 - 6, 76, 100 + s * 34 + 6, 86], fill="#ff7ab0")
    if confused: d.text((96, 20), "?", fill="#ffe040")
    return L
if __name__ == "__main__":
    S = [foxy(), foxy("hero", 10), foxy("hook", 14, "evil", tilt=6), foxy("bow", 2, "closed"), william("sit", "on", "flat", True), william("reach", "on", "smile"), william("thumb", "on", "forced"), william("scared", "wide", "open", True)]
    W = Image.new("RGB", (140 * len(S), 380), "#1a1428")
    for i, s in enumerate(S): W.paste(s, (140 * i, 5), s)
    p = parrot(); W.paste(p.resize((80, 80), Image.NEAREST), (20, 220), p.resize((80, 80), Image.NEAREST)); p = parrot(1); W.paste(p.resize((80, 80), Image.NEAREST), (120, 220), p.resize((80, 80), Image.NEAREST))
    m = musicman(); W.paste(m, (260, 210), m); m = musicman(1, True); W.paste(m, (480, 210), m)
    W.resize((W.width * 2, W.height * 2), Image.NEAREST).save("sheet.png"); print("ok")
