"""Withered Bonnie vs Roxanne — Etapa 1: sprites novos (140x200, pés em 70,188)."""
import os, sys, math, random
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tvw"))
from chars5 import *  # body, arms, cap, joint, hand, SE, SR, finish, polish, holes, w_bonnie, bb, MT, BK
RB = ("#5a5070", "#9a92c0", "#c8c2e8"); RW = ("#8a84a8", "#d8d4f0", "#ffffff")  # pele lavanda / juba
RR = ("#6a0a10", "#d8202a", "#ff5a50"); RP = ("#3a1060", "#8a3ad0", "#b878f0"); GR = ("#2a6a10", "#6ac020", "#a8f040")
HB = ["#6a70b8", "#8a94d8", "#a8b8ec"]; HM = ["#c8c4ec", "#dcd4f4", "#ece4fa"]; HL = ["#ffffff", "#f6e8fc", "#f0d0f0"]
def strand(d, p0, p1, p2, w0, w1, col, ol, hi=None, n=12):
    P = [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]
    Lf, Rt = [], []
    for i, p in enumerate(P):
        q = P[min(i + 1, n)]; o = P[max(i - 1, 0)]; dx, dy = q[0] - o[0], q[1] - o[1]; m = math.hypot(dx, dy) or 1; w = (w0 + (w1 - w0) * i / n) / 2
        Lf.append((p[0] - dy / m * w, p[1] + dx / m * w)); Rt.append((p[0] + dy / m * w, p[1] - dx / m * w))
    d.polygon(Lf + Rt[::-1], fill=col, outline=ol)
    if hi: d.line([(p[0] - .5, p[1] - .5) for p in P[1:n - 2]], fill=hi)
def mane_back(d, hx, hy, seed=3):
    rnd = random.Random(seed); tips = []
    for s_ in (-1, 1):
        y = hy - 22; i = 0
        while y < hy + 84:
            w = 20 + 22 * math.sin(math.pi * min(1, (y - hy + 26) / 118)) + rnd.randint(-2, 6)
            tips.append((s_, i, hx + s_ * w, y + rnd.randint(-3, 3))); y += rnd.randint(7, 12); i += 1
    L_ = sorted([t for t in tips if t[0] < 0], key=lambda t: t[3]); R_ = sorted([t for t in tips if t[0] > 0], key=lambda t: t[3])
    bot = [(hx + x + rnd.randint(-2, 2), hy + 82 + rnd.randint(0, 10) - abs(x) // 4) for x in range(30, -31, -10)]
    poly = [(hx, hy - 30)]
    for t in R_: poly += [(t[2] - 5, t[3] - 6), (t[2], t[3])]
    poly += bot
    for t in L_[::-1]: poly += [(t[2], t[3]), (t[2] + 5, t[3] - 6)]
    d.polygon(poly, fill=HB[0], outline="#34346e")
    for layer, cols in ((0, HB), (1, HM), (2, HL)):
        for (s_, i, tx, ty) in tips:
            if (i + layer) % 2 and layer < 2: continue
            k = 1 - layer * .13; tx2 = hx + (tx - hx) * k; ty2 = hy + (ty - hy) * k - layer * 4
            rx, ry = hx + s_ * min(16, 5 + i * 1.6), hy - 22 + min(i, 6) * 3
            strand(d, (rx, ry), (hx + s_ * (abs(tx2 - hx) + 6), ry + (ty2 - ry) * .35), (tx2, ty2), 12 - layer * 3, 1, cols[(i + s_) % 3], "#4a4a8c" if layer < 2 else None, HL[0] if layer == 1 else None)
    for (tx, ty) in bot[1:-1:2]: strand(d, (hx + (tx - hx) * .3, hy + 30), (tx, hy + 60), (tx, ty), 12, 1, HB[2], "#4a4a8c", HM[1])
def mane_front(d, hx, hy):
    for k, (ox, ex, ey) in enumerate(((-4, -24, -2), (-2, -16, -8), (2, -6, -10), (-6, -28, 10))):  # franja caindo pro lado
        strand(d, (hx + ox, hy - 22), (hx + (ox + ex) / 2 - 2, hy - 26), (hx + ex, hy + ey), 9, 1, HM[k % 3], "#8a84b8", HL[0])
    for k, (dx, h) in enumerate(((-14, 18), (-6, 24), (4, 20))):  # topete pontudo macio
        strand(d, (hx + dx, hy - 18), (hx + dx - 2, hy - 18 - h * .7), (hx + dx - 8, hy - 18 - h), 9, 1, HL[k % 3] if k != 1 else HM[1], "#8a84b8", "#ffffff")
    strand(d, (hx + 2, hy - 20), (hx + 12, hy - 50), (hx + 30, hy - 36), 10, 2, "#6ac020", "#2a6a10", "#b8f060")  # mecha verde
    strand(d, (hx + 6, hy - 20), (hx + 14, hy - 42), (hx + 28, hy - 30), 5, 1, "#4a9a18", None)
def stripes(d, x0, y0, x1, y1, n=4):
    for k in range(n): y = y0 + (k + .5) * (y1 - y0) / n; d.line([x0 + 2, y, x1 - 2, y + 2], fill="#100818", width=2)
ROXP = {"down": ((-26, 100), (-28, 122), (26, 100), (28, 122)), "rock": ((-34, 70), (-38, 44), (24, 96), (12, 116)), "hip": ((-28, 98), (-14, 116), (28, 98), (14, 116)),
        "up": ((-30, 62), (-36, 38), (30, 62), (36, 38)), "point": ((-24, 98), (-12, 116), (36, 76), (56, 70)), "look": ((-20, 92), (-8, 76), (20, 92), (8, 76))}
def rhand(d, p, broken, sign=False):
    if broken: d.ellipse([p[0] - 5, p[1] - 4, p[0] + 5, p[1] + 5], fill="#4a4a52", outline="#1a1a20"); [d.line([p[0] + t, p[1] + 3, p[0] + t, p[1] + 9], fill="#8a8a94", width=2) for t in (-3, 0, 3)]; [d.point((p[0] + t, p[1] + 10), fill="#7adc30") for t in (-3, 0, 3)]; return
    d.ellipse([p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5], fill=RB[1], outline=RB[0])
    if sign:
        for t in (-3, 3): d.line([p[0] + t, p[1] - 3, p[0] + t * 1.6, p[1] - 15], fill=RB[0], width=4); d.line([p[0] + t, p[1] - 3, p[0] + t * 1.6, p[1] - 14], fill=RB[2], width=2); d.rectangle([p[0] + t * 1.6 - 1, p[1] - 17, p[0] + t * 1.6 + 1, p[1] - 15], fill="#7adc30")
    else:
        for t in (-3, 0, 3): d.line([p[0] + t, p[1] + 3, p[0] + t, p[1] + 8], fill=RB[1], width=2); d.point((p[0] + t, p[1] + 9), fill="#7adc30")
def roxy(step=0, lean=0, crouch=0, arm="rock", eyes="on", jaw=4, tilt=0, broken=False, mood="smug"):
    """arm: down / rock (sinal de rock + mão na cintura) / hip / up / point / look (olha as mãos)"""
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = crouch; hx, hy = cx + tilt, 40 + y0
    mane_back(d, hx, hy)
    d.polygon([(cx + 6, 120 + y0), (cx + 30, 110 + y0), (cx + 50, 108 + y0), (cx + 64, 116 + y0), (cx + 58, 124 + y0), (cx + 66, 132 + y0), (cx + 52, 136 + y0), (cx + 56, 146 + y0), (cx + 36, 142 + y0), (cx + 10, 134 + y0)], fill=HB[0], outline="#34346e")  # cauda fofa
    for k in range(9): strand(d, (cx + 10, 124 + y0 + k % 3 * 3), (cx + 34, 114 + y0 + k * 3), (cx + 50 + (k % 3) * 5, 110 + y0 + k * 4), 11 - k // 2, 1, (HB + HM + HL)[k % 9], "#4a4a8c" if k < 6 else None, HL[0] if k % 2 else None)
    END = ("#1a1a20", "#4a4a52", "#7a7a84")
    for s_ in (-1, 1):  # pernas: coxa fina + bota-polaina listrada + pata
        kx = cx + s_ * 10; fx = kx + s_ * step * 6; ty = 186 - (4 if step and s_ == (1 if step > 0 else -1) else 0)
        cap(d, (kx, 128 + y0), (kx + (fx - kx) // 2, 150 + y0 // 2), 12, RB)
        sh = broken and s_ > 0
        if sh: cap(d, (fx, 150), (fx, ty - 8), 6, END); d.polygon([(fx - 10, 162), (fx + 10, 166), (fx + 9, 176), (fx - 9, 170)], fill=RP[1], outline=RP[0])
        else:
            d.polygon([(fx - 10, 148 + y0 // 2), (fx + 10, 148 + y0 // 2), (fx + 9, ty - 6), (fx - 9, ty - 6)], fill=RP[1], outline=RP[0]); d.line([fx - 7, 150 + y0 // 2, fx - 7, ty - 8], fill=RP[2])
            for j in range(5): yy = 152 + y0 // 2 + j * (ty - 160 - y0 // 2) / 5; d.line([fx - 9, yy, fx - 2, yy + 2, fx + 4, yy - 1, fx + 9, yy + 1], fill="#140820", width=2)
        d.ellipse([fx - 11, ty - 9, fx + 11, ty + 2], fill=RB[1], outline=RB[0]); [d.polygon([(fx + t - 2, ty), (fx + t + 2, ty), (fx + t, ty + 4)], fill="#a050e0") for t in (-7, 0, 7)]
    d.polygon([(cx - 18, 114 + y0), (cx + 18, 114 + y0), (cx + 15, 132 + y0), (cx + 3, 134 + y0), (cx, 128 + y0), (cx - 3, 134 + y0), (cx - 15, 132 + y0)], fill=RR[1], outline=RR[0])  # short
    d.polygon([(cx + 2, 118 + y0), (cx + 10, 124 + y0), (cx + 14, 118 + y0), (cx + 9, 130 + y0)], fill="#140820"); d.line([cx - 17, 115 + y0, cx + 17, 115 + y0], fill="#140820", width=3)
    for x in range(cx - 14, cx + 15, 5): d.point((x, 115 + y0), fill="#c8c8d0")  # cinto de tachas
    d.polygon([(cx - 12, 94 + y0), (cx + 12, 94 + y0), (cx + 15, 114 + y0), (cx - 15, 114 + y0)], fill=RB[1], outline=RB[0]); d.line([cx - 10, 96 + y0, cx - 13, 112 + y0], fill=RB[2]); d.point((cx, 106 + y0), fill=RB[0])  # cintura
    d.polygon([(cx - 19, 74 + y0), (cx + 19, 74 + y0), (cx + 17, 92 + y0), (cx + 8, 96 + y0), (cx - 8, 96 + y0), (cx - 17, 92 + y0)], fill=RR[1], outline=RR[0]); d.line([cx - 15, 76 + y0, cx - 15, 90 + y0], fill=RR[2])  # top
    st = [(cx + 3, 76), (cx + 6, 84), (cx + 14, 80), (cx + 9, 88), (cx + 12, 95), (cx + 3, 90), (cx - 6, 95), (cx - 2, 87), (cx - 9, 82), (cx, 84)]; d.polygon([(x, y + y0) for x, y in st], fill="#140820")  # estrela
    if broken:
        d.ellipse([cx - 9, 98 + y0, cx + 7, 113 + y0], fill="#0a0a0e", outline=END[1]); d.line([cx - 4, 100 + y0, cx - 4, 112 + y0], fill=END[2], width=2)
        for k in range(3): d.line([cx + 2 + k * 2, 100 + y0, cx + k * 5, 116 + y0], fill=("#40e0ff", "#ff3a8a", "#e0e0e0")[k])
        for k in range(6): x = cx - 18 + k * 7; d.line([x, 76 + y0, x + 2, 84 + y0, x - 1, 92 + y0], fill="#3a0606")  # rasgos no top
    P = ROXP[arm]
    for i, s_ in ((0, -1), (2, 1)):
        sh = (cx + s_ * 21, 78 + y0); el = (cx + P[i][0], P[i][1] + y0); ha = (cx + P[i + 1][0], P[i + 1][1] + y0); mt = broken and s_ < 0
        cap(d, sh, el, 8, END if mt else RB); joint(d, el, 2); cap(d, el, ha, 8, END if mt else RP)
        if not mt:
            for j in (1, 2, 3): q = j / 4; px, py = el[0] + (ha[0] - el[0]) * q, el[1] + (ha[1] - el[1]) * q; d.line([px - 4, py - 1, px + 4, py + 1], fill="#140820", width=2)
            d.line([ha[0] - (ha[0] - el[0]) * .15 - 4, ha[1] - (ha[1] - el[1]) * .15, ha[0] - (ha[0] - el[0]) * .15 + 4, ha[1] - (ha[1] - el[1]) * .15], fill="#140820", width=3)  # pulseira
        rhand(d, ha, mt, sign=(arm == "rock" and s_ < 0))
    for s_ in (-1, 1): d.polygon([(cx + s_ * 14, 72 + y0), (cx + s_ * 30, 70 + y0), (cx + s_ * 28, 82 + y0), (cx + s_ * 16, 80 + y0)], fill=RR[1], outline=RR[0])  # ombreiras
    cap(d, (cx, 62 + y0), (cx, 72 + y0), 9, RB); d.rectangle([cx - 7, 64 + y0, cx + 7, 67 + y0], fill="#140820")  # pescoço + coleira
    # cabeça de loba
    for s_ in (-1, 1):
        d.polygon([(hx + s_ * 8, hy - 14), (hx + s_ * 20, hy - 36), (hx + s_ * 22, hy - 6)], fill=RB[1], outline=RB[0]); d.polygon([(hx + s_ * 12, hy - 14), (hx + s_ * 19, hy - 29), (hx + s_ * 19, hy - 10)], fill="#e8b0f0")
        d.point((hx + s_ * 21, hy - 18), fill="#c8c8d0"); d.point((hx + s_ * 21, hy - 14), fill="#c8c8d0")  # piercings
        d.polygon([(hx + s_ * 16, hy + 2), (hx + s_ * 25, hy + 10), (hx + s_ * 15, hy + 12)], fill=RB[1], outline=RB[0])  # bochecha peluda
    d.ellipse([hx - 18, hy - 22, hx + 18, hy + 14], fill=RB[1], outline=RB[0]); d.ellipse([hx - 14, hy - 20, hx + 2, hy - 8], fill=RB[2])
    d.ellipse([hx - 11, hy + 1, hx + 11, hy + 20 + jaw], fill="#c8c2e8", outline=RB[0])
    for s_ in (-1, 1): d.line([hx + s_ * 13, hy - 1, hx + s_ * 18, hy + 3], fill="#140820", width=2); d.line([hx + s_ * 16, hy - 16, hx + s_ * 18, hy - 11], fill="#140820", width=2)  # listras
    if broken:
        d.ellipse([hx - 15, hy - 16, hx + 15, hy + 4], fill="#06040a")
        for k in range(7): x = hx - 13 + k * 4; d.line([x, hy - 6, x + (k % 2), hy + 4 + (k % 3) * 3], fill="#000000", width=2)
        for ex in (hx - 7, hx + 7): d.ellipse([ex - 4, hy - 10, ex + 4, hy - 2], fill="#3a3a42", outline="#9a9aa4"); d.point((ex, hy - 6), fill="#ffffff")
    else:
        for s_ in (-1, 1):
            ex = hx + s_ * 7
            d.ellipse([ex - 7, hy - 13, ex + 7, hy - 4], fill="#a050e8")  # sombra roxa
            d.ellipse([ex - 5, hy - 11, ex + 5, hy - 1], fill="#ffffff", outline="#140820")
            if eyes == "on": d.ellipse([ex - 3, hy - 9, ex + 3, hy - 2], fill="#f0a020", outline="#8a4a00"); d.rectangle([ex - 1, hy - 7, ex, hy - 4], fill="#000"); d.point((ex + 1, hy - 8), fill="#fff")
            elif eyes == "confused": d.ellipse([ex - 2 + s_, hy - 8, ex + 2 + s_, hy - 3], fill="#f0a020"); d.point((ex + s_, hy - 6), fill="#000")
            else: d.line([ex - 5, hy - 6, ex + 5, hy - 6], fill="#140820", width=2)
            if mood == "angry": d.line([ex - s_ * 6, hy - 15, ex + s_ * 6, hy - 11], fill="#140820", width=3)
            else: d.arc([ex - 7, hy - 19, ex + 7, hy - 9], 200 if s_ < 0 else 220, 320 if s_ < 0 else 340, fill="#140820", width=2)
            for e in range(3): d.line([ex + s_ * (4 + e), hy - 10 + e, ex + s_ * (7 + e * 2), hy - 13 + e], fill="#140820")  # cílios
    d.polygon([(hx - 4, hy + 2), (hx + 4, hy + 2), (hx, hy + 6)], fill="#140820")  # nariz
    d.rectangle([hx - 8, hy + 9, hx + 8, hy + 13 + jaw], fill="#2a0a1a"); d.ellipse([hx - 5, hy + 10 + jaw // 2, hx + 5, hy + 14 + jaw], fill="#e870a0")
    for x in range(hx - 8, hx + 7, 3): d.polygon([(x, hy + 9), (x + 3, hy + 9), (x + 1, hy + 12)], fill="#ffffff"); d.polygon([(x, hy + 13 + jaw), (x + 3, hy + 13 + jaw), (x + 1, hy + 10 + jaw)], fill="#ffffff")
    d.line([hx - 8, hy + 8, hx + 8, hy + 8], fill="#a060e0", width=2); d.line([hx - 7, hy + 14 + jaw, hx + 7, hy + 14 + jaw], fill="#a060e0", width=2)  # batom lilás
    mane_front(d, hx, hy)
    if broken:
        for k in range(4): strand(d, (hx - 16 + k * 10, hy - 18), (hx - 18 + k * 10, hy - 6), (hx - 20 + k * 11, hy + 8 + k % 2 * 6), 5, 1, HM[k % 3], "#6a6aa8")  # cabelo bagunçado na cara
    out = polish(L, 9, 22)
    if broken: out = holes(out, 77, [(cx - 16, 136, 6, 8), (cx + 8, 82 + y0, 5, 5)])
    return finish(out, 54, 80)
import chars3 as C3
def springtrap(step=0, lean=0, tilt=0, eyes="on", arm=0, crouch=0, jaw=0, makeup=0):
    """design do Springtrap já usado (SvBB). makeup: 0 nada, 1 impecável (Roxanne), 2 absurda (Bonnie). eyes='blink' = piscada longa"""
    im = C3.spring(step, lean, tilt, "off" if eyes == "blink" else eyes, arm, crouch, jaw); d = ImageDraw.Draw(im); hx, hy = 70 + lean + tilt, 48 + crouch
    if eyes == "blink":
        for s_ in (-1, 1): ex = hx + s_ * 10; d.ellipse([ex - 7, hy - 11, ex + 7, hy + 1], fill="#56601e"); d.line([ex - 6, hy - 4, ex + 6, hy - 4], fill="#22280c", width=2)
    if makeup == 1:
        for s_ in (-1, 1):
            ex = hx + s_ * 10; d.arc([ex - 8, hy - 15, ex + 8, hy - 1], 195, 345, fill="#9a40e0", width=3)
            for k in (-5, -1, 3): d.line([ex + k, hy - 13, ex + k + s_ * 2, hy - 17], fill="#000")
            d.ellipse([hx + s_ * 17 - 4, hy + 1, hx + s_ * 17 + 4, hy + 7], fill="#ff7ab0")
        d.line([hx - 12, hy + 8, hx + 12, hy + 8], fill="#d81a6a", width=2); d.line([hx - 12, hy + 15 + jaw, hx + 12, hy + 15 + jaw], fill="#d81a6a", width=2)
    elif makeup == 2:
        d.line([hx - 24, hy + 8, hx + 20, hy - 18], fill="#e0186a", width=4); d.ellipse([hx - 21, hy - 15, hx + 1, hy + 5], outline="#2a8af0", width=3)
        d.ellipse([hx + 6, hy + 2, hx + 24, hy + 14], fill="#ff7ab0"); d.line([hx - 8, hy - 20, hx + 4, hy - 28], fill="#30d040", width=4)
        d.line([hx - 14, hy + 17 + jaw, hx + 4, hy + 22 + jaw], fill="#e0186a", width=3); d.point([(hx - 16, hy + 14), (hx + 14, hy - 20), (hx, hy + 20), (hx + 18, hy + 18)], fill="#ffe040")
    return im
if __name__ == "__main__":
    S = [roxy(), roxy(arm="up", step=1), roxy(broken=True, arm="look", jaw=8), springtrap(), springtrap(makeup=1), springtrap(makeup=2, eyes="blink"), w_bonnie(), bb()]
    W = Image.new("RGB", (140 * len(S), 210), "#1a1428")
    for i, s in enumerate(S): W.paste(s, (140 * i, 5), s)
    W.resize((W.width * 2, W.height * 2), Image.NEAREST).save("sheet.png"); print("ok")
