"""Toys vs Withered — Etapa 1: sprites 140x200, pés em (70,188)."""
import os, sys, random
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); S_ = os.path.join(H, "..")
for p in ("fvf", "gfg", "sbj"): sys.path.insert(0, os.path.join(S_, p))
from chars import SE, SR, finish, flip, freddy as _fr, foxy as _fx
import chars4 as C4, chars3 as C3
polish = C4.polish; MT = C4.MT; BK = C4.BK
def _arm(d, sh, el, ha, col, hand):
    d.line([sh, el], fill=col[0], width=15); d.line([sh, el], fill=col[1], width=11); d.line([el, ha], fill=col[0], width=13); d.line([el, ha], fill=col[1], width=9)
    SE(d, [ha[0] - 9, ha[1] - 7, ha[0] + 9, ha[1] + 10], hand, 2)
def _gloss(d, x, y, w=6, h=3): d.ellipse([x, y, x + w, y + h], fill=(255, 255, 255, 170))
# ================= BASE: corpo segmentado =================
def cap(d, a, b, w, c):  # segmento cilíndrico com volume
    d.line([a, b], fill=c[0], width=w + 2); d.line([a, b], fill=c[1], width=w)
    for p in (a, b): d.ellipse([p[0] - w // 2, p[1] - w // 2, p[0] + w // 2, p[1] + w // 2], fill=c[1])
    o = max(1, w // 4); d.line([(a[0] - o, a[1] - o), (b[0] - o, b[1] - o)], fill=c[2], width=max(1, w // 4))
def joint(d, p, r=3): d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=BK[1])
def hand(d, p, c, open_=True, metal=False):
    cc = MT if metal else c
    SE(d, [p[0] - 7, p[1] - 6, p[0] + 7, p[1] + 6], cc, 2)
    for t in (-5, -1, 3):
        if open_: d.line([p[0] + t, p[1] + 4, p[0] + t + 1, p[1] + (11 if not metal else 13)], fill=cc[0], width=3); d.line([p[0] + t, p[1] + 4, p[0] + t + 1, p[1] + 10], fill=cc[1], width=1)
    if metal:
        for t in (-5, -1, 3): d.polygon([(p[0] + t - 1, p[1] + 13), (p[0] + t + 2, p[1] + 13), (p[0] + t + 1, p[1] + 17)], fill=MT[2])
def body(d, cx, y0, step, B, T, feet, belly=True, buttons=False, toes=True, hips=None, legs=None, claws=None, tw=31, lx=14):
    LG = legs or B
    for s in (-1, 1):
        fx = cx + s * lx + s * step * 6; ty = 186 - (4 if step and s == (1 if step > 0 else -1) else 0); kx = cx + s * lx
        cap(d, (kx, 140 + y0), (kx, 156 + y0), (15 if tw < 30 else 17) if hips else 15, LG); joint(d, (kx, 160 + y0 // 2 + y0 // 2), 3)
        cap(d, (kx + (fx - kx) // 2, 164 + y0 // 2), (fx, ty - 12), 12 if tw < 30 else 14, LG)
        SR(d, [fx - 15, ty - 10, fx + 15, ty + 2], feet, 3)
        if toes:
            for t in (-5, 5): d.line([fx + t, ty - 5, fx + t, ty + 1], fill=feet[0])
        if claws:
            for t in (-10, 0, 10): d.polygon([(fx + t - 2, ty), (fx + t + 2, ty), (fx + t, ty + 5)], fill=claws)
    if hips: hw = 28 if tw > 29 else 26; SE(d, [cx - hw, 118 + y0, cx + hw, 146 + y0], hips, 3); d.line([cx - hw + 4, 121 + y0, cx + hw - 4, 121 + y0], fill=hips[0])
    else: SR(d, [cx - 24, 124 + y0, cx + 24, 140 + y0], B, 6)
    d.line([cx - 22, 123 + y0, cx + 22, 123 + y0], fill=BK[0], width=2) if tw > 29 else None
    if tw > 29: SE(d, [cx - tw, 66 + y0, cx + tw, 126 + y0], B, 4)
    else: SE(d, [cx - tw, 66 + y0, cx + tw, 104 + y0], B, 4); SR(d, [cx - 17, 96 + y0, cx + 17, 124 + y0], B, 6)  # cintura fina
    if belly: SE(d, [cx - 21, 78 + y0, cx + 19, 122 + y0], T, 3)
    if buttons:
        for by in (84, 96): SE(d, [cx - 3, by + y0, cx + 3, by + 6 + y0], BK, 1)
ARMP = {0: ((-40, 104), (-40, 126), (40, 104), (40, 126)), 1: ((-40, 104), (-40, 126), (46, 82), (62, 72)), 2: ((-44, 66), (-44, 44), (44, 66), (44, 44)),
        3: ((-36, 98), (-20, 90), (44, 94), (62, 90)), 4: ((-34, 106), (14, 102), (34, 106), (-14, 98)), 5: ((-48, 84), (-62, 84), (48, 84), (62, 84))}
def arms(d, cx, y0, arm, B, H_, hands=(True, True), metal=(False, False), skip=(False, False), sw=29):
    P = ARMP[arm]; k_ = 0 if sw > 28 else 4
    for i, s in ((0, -1), (2, 1)):
        if skip[i // 2]: continue
        sh = (cx + s * sw, 80 + y0); el = (cx + P[i][0] - s * k_, P[i][1] + y0); ha = (cx + P[i + 1][0] - s * k_, P[i + 1][1] + y0)
        cap(d, sh, el, 13 - k_ // 2, B); joint(d, el, 3); cap(d, el, ha, 11 - k_ // 2, B)
        if hands[i // 2]: hand(d, ha, H_, True, metal[i // 2])
def bowtie(d, hx, y, c): d.polygon([(hx - 13, y - 5), (hx - 2, y), (hx - 13, y + 5)], fill=c[1]); d.polygon([(hx + 13, y - 5), (hx + 2, y), (hx + 13, y + 5)], fill=c[1]); SE(d, [hx - 3, y - 3, hx + 3, y + 3], c, 1)
def eye(d, ex, ey, iris, mode, lid=None, lash=0, w=8, h=8):
    d.ellipse([ex - w - 1, ey - h - 1, ex + w + 1, ey + h], fill=BK[0])
    if mode == "off": return
    if mode == "closed": d.arc([ex - w, ey - 4, ex + w, ey + 4], 200, 340, fill="#fff", width=2); return
    d.ellipse([ex - w, ey - h, ex + w, ey + h - 1], fill="#ffffff")
    if mode == "stun": d.line([ex - 4, ey - 4, ex + 4, ey + 4], fill="#202020", width=2); d.line([ex + 4, ey - 4, ex - 4, ey + 4], fill="#202020", width=2); return
    ic = "#ffffff" if mode == "glow" else iris; d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=BK[0] if mode == "glow" else ic)
    if mode != "glow": d.ellipse([ex - 2, ey - 2, ex + 2, ey + 2], fill="#000"); d.rectangle([ex - 3, ey - 4, ex - 2, ey - 3], fill="#fff")
    else: d.ellipse([ex - 1, ey - 1, ex + 1, ey + 1], fill="#fff")
    if lid: d.chord([ex - w, ey - h, ex + w, ey + h - 1], 190, 350, fill=lid); d.arc([ex - w, ey - h + 2, ex + w, ey + h], 200, 340, fill=BK[0])
    if lash: [d.line([ex + lash * (w - 2), ey - h + 2 + o, ex + lash * (w + 2), ey - h - 1 + o], fill=BK[0]) for o in (0, 3)]
def teeth(d, x0, x1, y, h=3, step=4, col="#f4efe6"):
    for x in range(x0, x1, step): d.rectangle([x, y, x + step - 2, y + h], fill=col)
def feather(d, x, y, dx, h, c):
    pts_l = [(x + dx * k * k * .6 - 2 + k * 0, y - h * k) for k in [i / 6 for i in range(7)]]; pts_r = [(px + 4 - 3.5 * (i / 6), py) for i, (px, py) in enumerate(pts_l)]
    d.polygon(pts_l + pts_r[::-1], fill=c[1]); d.line(pts_l, fill=c[0]); d.line(pts_r, fill=c[2])
# ================= TOYS =================
TP = {"freddy": dict(b=("#6a2e18", "#a85428", "#d88850"), lg=("#5a2018", "#8a3a28", "#b86a50"), t=("#a86020", "#e09a50", "#f8c890"), mz=("#c87a30", "#f0a860", "#ffd0a0"), eye="#3a6ae0", lid="#e8a060", tie=("#08080a", "#1a1a1e", "#3a3a40")),
      "bonnie": dict(b=("#1a6a8a", "#3aa0c8", "#7ad0f0"), lg=("#1a6a8a", "#3aa0c8", "#7ad0f0"), t=("#d8d0d8", "#f8f0f4", "#ffffff"), mz=("#d8d0d8", "#f8f0f4", "#ffffff"), eye="#40e040", lid="#e070b0", tie=("#a01818", "#e83a2a", "#ff7a60")),
      "chica":  dict(b=("#c89a10", "#f4d030", "#fff080"), lg=("#c89a10", "#f4d030", "#fff080"), t=("#c8c8d0", "#ececf2", "#ffffff"), mz=None, eye="#3a9ae8", lid="#e8a0d0", tie=None)}
def toy(who="freddy", step=0, lean=0, crouch=0, arm=0, eyes="on", jaw=0, tilt=0, hat=True, mood="smile", mic=True):
    """arm: 0 normal, 1 aponta, 2 erguidos, 3 empurra, 4 cruzados, 5 abertos. mood smile/angry/shock"""
    p = TP[who]; B, T = p["b"], p["t"]; L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = crouch
    PK = ("#c8306a", "#f05a90", "#ff9ac0")
    body(d, cx, y0, step, B, T, ("#c05a10", "#f0801c", "#ffb050") if who == "chica" else B, belly=who != "chica", buttons=who == "freddy",
         hips=PK if who == "chica" else None, legs=p["lg"], tw=26 if who == "chica" else 31, lx=12 if who == "chica" else 14)
    if who == "chica":  # cintura fina + babador cinza-claro com confete e rabisco
        d.polygon([(cx - 20, 72 + y0), (cx + 20, 72 + y0), (cx + 16, 102 + y0), (cx - 16, 102 + y0)], fill=T[1]); d.line([cx - 20, 72 + y0, cx + 20, 72 + y0], fill=T[0], width=2)
        for i, (x, y) in enumerate(((-13, 76), (10, 78), (-10, 96), (10, 94), (-14, 88), (12, 88), (0, 98))): d.polygon([(cx + x, y + y0), (cx + x + 3, y + y0 + 1), (cx + x, y + y0 + 3)], fill=("#e83a8a", "#3a8ae0", "#40c060", "#f0a020")[i % 4])
        for r_ in (82, 92): d.line([cx - 10, r_ + y0, cx + 10, r_ + y0 - 2], fill="#e83a6a", width=4); d.line([cx - 9, r_ + y0 - 1, cx + 9, r_ + y0 - 3], fill="#ffd040", width=1)
    arms(d, cx, y0, arm, B if who != "freddy" else p["b"], T if who == "bonnie" else B, sw=24 if who == "chica" else 29)
    if who == "freddy" and mic and arm == 0: hx_, hy_ = cx - 40, 126 + y0; d.line([hx_, hy_ - 2, hx_ + 4, hy_ - 14], fill=BK[1], width=3); SE(d, [hx_ + 1, hy_ - 22, hx_ + 9, hy_ - 13], ("#2a2a30", "#4a4a54", "#8a8a94"), 1)
    if who == "chica" and arm == 0:  # cupcake no prato
        x, y = cx + 42, 120 + y0; d.ellipse([x - 12, y + 2, x + 12, y + 6], fill="#c8c8d0"); d.rectangle([x - 7, y - 6, x + 7, y + 3], fill="#a8642a"); [d.line([x + t, y - 5, x + t, y + 2], fill="#7a4418") for t in (-4, 0, 4)]
        SE(d, [x - 9, y - 16, x + 9, y - 3], ("#a01a5a", "#e8408a", "#ff8ac0"), 1); [d.ellipse([x + o - 3, y - 13, x + o + 3, y - 7], fill="#fff") for o in (-4, 4)]; [d.point((x + o, y - 10), fill="#2a6ad0") for o in (-4, 4)]
        d.line([x, y - 24, x, y - 16], fill="#c8b8f0", width=2); d.point((x, y - 26), fill="#ffa020")
    hx, hy = cx + tilt, 44 + y0
    if who == "bonnie":
        for s in (-1, 1):
            for seg_ in ((hy - 36, hy - 18), (hy - 60, hy - 38)): SR(d, [hx + s * 15 - 9, seg_[0], hx + s * 15 + 9, seg_[1]], B, 4); SR(d, [hx + s * 15 - 5, seg_[0] + 3, hx + s * 15 + 5, seg_[1] - 3], ("#c8b8c8", "#e8dce8", "#ffffff"), 3)
    elif who == "freddy":
        for s in (-1, 1): SE(d, [hx + s * 24 - 9, hy - 26, hx + s * 24 + 9, hy - 8], B, 2); d.ellipse([hx + s * 24 - 5, hy - 22, hx + s * 24 + 5, hy - 12], fill=B[0])
    else:
        feather(d, hx - 4, hy - 20, -16, 20, B); feather(d, hx + 1, hy - 20, 16, 20, B); feather(d, hx - 2, hy - 20, 2, 14, B)
    SE(d, [hx - 26, hy - 24, hx + 26, hy + 22], B, 4); _gloss(d, hx - 18, hy - 18, 10, 4)
    for s in (-1, 1): SE(d, [hx + s * 21 - 7, hy + 1, hx + s * 21 + 7, hy + 13], ("#c81818", "#f04040", "#ff8080"), 2)  # bochechas
    if who != "chica":
        SE(d, [hx - 17, hy + 1, hx + 17, hy + 21], p["mz"], 2)
        for q in ((-9, 7), (-12, 10), (9, 7), (12, 10)): d.point((hx + q[0], hy + q[1]), fill=BK[1])
    for s in (-1, 1): eye(d, hx + s * 10, hy - 7, p["eye"], eyes, p["lid"], s if who != "freddy" else 0, 8, 8)
    for s in (-1, 1): d.line([hx + s * 4, hy - 18 - (2 if mood == "angry" and False else 0), hx + s * 16, hy - 19 + (4 if mood == "angry" else 0) * -1 * 0 + (3 if mood == "angry" else 0)], fill=BK[0], width=3)
    if who == "chica":  # bico de pato: maxila larga, separada dos olhos; mandíbula curta; sem dentões
        by = hy + 5; o = 2 + jaw + (4 if mood == "shock" else 0)
        d.polygon([(hx - 10, by + 7), (hx + 10, by + 7), (hx + 8, by + 9 + o), (hx - 8, by + 9 + o)], fill="#3a0a0a")
        teeth(d, hx - 6, hx + 7, by + 7, 1, 3)
        d.polygon([(hx - 9, by + 9 + o), (hx + 9, by + 9 + o), (hx + 6, by + 14 + o), (hx - 6, by + 14 + o)], fill="#c85a10")
        d.polygon([(hx - 13, by), (hx + 13, by), (hx + 15, by + 4), (hx + 10, by + 8), (hx - 10, by + 8), (hx - 15, by + 4)], fill="#f07a20"); d.line([hx - 12, by + 1, hx + 12, by + 1], fill="#ffaa50"); d.line([hx - 10, by + 8, hx + 10, by + 8], fill="#a84a08")
    else:
        SE(d, [hx - 6, hy + 2, hx + 6, hy + 8], BK, 1); _gloss(d, hx - 4, hy + 3, 3, 2)
        if mood == "angry": d.line([hx - 10, hy + 16, hx + 10, hy + 16], fill="#3a0a0a", width=2)
        else:
            mo = 4 + jaw + (4 if mood == "shock" else 0); d.rectangle([hx - 11, hy + 12, hx + 11, hy + 12 + mo], fill="#2a0808")
            if who == "bonnie": d.rectangle([hx - 4, hy + 12, hx - 1, hy + 16], fill="#fff"); d.rectangle([hx + 1, hy + 12, hx + 4, hy + 16], fill="#fff")
            else: teeth(d, hx - 9, hx + 10, hy + 12, 2, 4); teeth(d, hx - 9, hx + 10, hy + 10 + mo, 2, 4)
            SE(d, [hx - 12, hy + 12 + mo, hx + 12, hy + 20 + mo], p["mz"], 1)
    if who != "chica": bowtie(d, hx, 68 + y0, p["tie"])
    if who == "freddy" and hat: d.rectangle([hx - 14, hy - 24, hx + 14, hy - 21], fill=BK[1]); SR(d, [hx - 9, hy - 40, hx + 9, hy - 22], BK, 1); d.rectangle([hx - 9, hy - 28, hx + 9, hy - 25], fill="#d02a2a")
    return finish(polish(L, 2, 11), 51, 4)
# ================= MANGLE =================
def mangle(up=False, jaw=0, eyes="on", sway=0, part=True):
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); W_ = ("#c8c0c8", "#f4f0f4", "#ffffff"); PK = ("#c8306a", "#f05a90", "#ff9ac0"); cx = 70 + sway
    def coil(a, b, n=6):
        for i in range(n + 1): x = a[0] + (b[0] - a[0]) * i / n; y = a[1] + (b[1] - a[1]) * i / n; d.ellipse([x - 4, y - 2, x + 4, y + 2], outline=MT[2])
        d.line([a, b], fill=MT[0], width=2)
    d.line([cx, 76, cx, 132], fill=MT[0], width=5); d.line([cx, 76, cx, 132], fill=MT[1], width=3)  # coluna
    for y in range(84, 130, 8): d.line([cx - 9, y, cx + 9, y], fill=MT[1], width=2)
    for k, (a, b) in enumerate((((cx - 2, 132), (cx - 22, 160)), ((cx + 2, 132), (cx + 22, 160)))): coil(a, b); coil(b, (b[0] + (-4 if k == 0 else 4), 184))
    SR(d, [cx - 36, 176, cx - 14, 188], W_, 3); [d.rectangle([cx - 34 + t, 185, cx - 31 + t, 188], fill=PK[1]) for t in (0, 6, 12)]  # pé branco unhas rosa
    d.rectangle([cx + 14, 180, cx + 30, 188], fill=MT[1]); [d.rectangle([cx + 15 + t, 186, cx + 17 + t, 188], fill=PK[1]) for t in (0, 6, 12)]
    coil((cx - 4, 92), (cx - 36, 108)); hand(d, (cx - 42, 110), W_); coil((cx + 4, 90), (cx + 34, 70)); hand(d, (cx + 38, 64), W_)
    coil((cx + 6, 110), (cx + 40, 118), 5); d.line([cx - 6, 118, cx - 30, 138], fill="#c83a2a"); d.line([cx + 3, 124, cx + 10, 146], fill="#c83a2a")
    if part:  # segunda cabeça (endoesqueleto) com olho amarelo
        coil((cx - 6, 96), (cx - 22, 80), 4); SE(d, [cx - 36, 64, cx - 14, 84], MT, 2); d.ellipse([cx - 30, 68, cx - 22, 76], fill="#fff"); d.ellipse([cx - 28, 70, cx - 24, 74], fill="#e8c020"); teeth(d, cx - 34, cx - 16, 80, 2, 3)
    hx, hy = cx + 2, 44
    for s in (-1, 1): d.polygon([(hx + s * 10, hy - 14), (hx + s * 24, hy - 40), (hx + s * 28, hy - 12)], fill=W_[1]); d.polygon([(hx + s * 14, hy - 15), (hx + s * 23, hy - 34), (hx + s * 25, hy - 15)], fill=PK[1])
    SE(d, [hx - 24, hy - 20, hx + 24, hy + 16], W_, 3); SE(d, [hx - 14, hy + 2, hx + 14, hy + 22], W_, 2)
    d.chord([hx - 16, hy + 2, hx + 16, hy + 12], 180, 360, fill=PK[1])  # lábio superior rosa
    d.rectangle([hx - 12, hy + 9, hx + 12, hy + 15 + jaw], fill="#2a0810"); [d.polygon([(x, hy + 9), (x + 3, hy + 9), (x + 1, hy + 13)], fill="#fff") for x in range(hx - 11, hx + 11, 4)]
    [d.polygon([(x, hy + 15 + jaw), (x + 3, hy + 15 + jaw), (x + 1, hy + 11 + jaw)], fill="#fff") for x in range(hx - 9, hx + 9, 4)]; d.chord([hx - 13, hy + 13 + jaw, hx + 13, hy + 21 + jaw], 0, 180, fill=PK[0])
    SE(d, [hx - 4, hy + 1, hx + 4, hy + 6], ("#600010", "#a01a3a", "#e0507a"), 1)
    eye(d, hx + 10, hy - 6, "#e8c020", eyes, PK[1], 1, 7, 7); d.ellipse([hx - 17, hy - 13, hx - 3, hy + 1], fill=BK[0])  # olho vazio + olho amarelo
    SE(d, [hx + 14, hy + 2, hx + 24, hy + 10], ("#c81818", "#f04040", "#ff8080"), 1)
    d.line([hx + 18, hy - 22, hx + 22, hy - 30], fill="#c83a2a"); d.line([hx + 20, hy - 22, hx + 26, hy - 28], fill="#3a6ad0")  # fios na cabeça
    d.line([hx, hy + 22, cx, 76], fill=MT[1], width=3)
    im = finish(polish(L, 2, 12), 52, 6)
    return im.transpose(Image.FLIP_TOP_BOTTOM) if up else im
# ================= WITHERED =================
def holes(L, seed, spots):
    d = ImageDraw.Draw(L); r = random.Random(seed)
    for (x, y, w, h) in spots:
        pts = [(x + w / 2 + (w / 2 + r.randint(-2, 2)) * math.cos(a), y + h / 2 + (h / 2 + r.randint(-2, 2)) * math.sin(a)) for a in [i * .8 for i in range(8)]]
        d.polygon(pts, fill="#0a0806"); d.line([x + 2, y + h // 2, x + w - 2, y + h // 2], fill=MT[1], width=2)
        for _ in range(2): xx = r.randint(x, x + w); d.line([xx, y + h // 2, xx + r.randint(-3, 3), y + h + r.randint(1, 5)], fill=r.choice(["#c83a2a", "#3a6ad0", "#e8c020"]))
    a = L.load()
    for _ in range(340):
        x, y = r.randrange(140), r.randrange(200)
        if a[x, y][3] and a[x, y][0] > 40: c = a[x, y]; a[x, y] = (int(c[0] * .72), int(c[1] * .7), int(c[2] * .66), 255)
    return L
import math
WF = dict(b=("#4a2a14", "#7a4a26", "#a8703e"), t=("#8a5a30", "#b07a48", "#d0a070"))
def w_freddy(step=0, lean=0, crouch=0, arm=0, eyes="on", jaw=0, tilt=0, hat=True, mic=True):
    B, T = WF["b"], WF["t"]; L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = crouch
    body(d, cx, y0, step, B, T, B, buttons=True); arms(d, cx, y0, arm, B, B)
    if mic and arm == 0: hx_, hy_ = cx - 40, 126 + y0; d.line([hx_, hy_ - 2, hx_ + 4, hy_ - 14], fill=BK[1], width=3); SE(d, [hx_ + 1, hy_ - 22, hx_ + 9, hy_ - 13], MT, 1)
    d.rectangle([cx + 33, 98 + y0, cx + 41, 106 + y0], fill="#0a0806"); d.line([cx + 34, 102 + y0, cx + 40, 102 + y0], fill="#c83a2a")  # braço rasgado
    hx, hy = cx + tilt, 44 + y0
    for s in (-1, 1): SE(d, [hx + s * 22 - 9, hy - 26, hx + s * 22 + 9, hy - 8], B, 2); d.ellipse([hx + s * 22 - 5, hy - 22, hx + s * 22 + 5, hy - 12], fill=B[0])
    SE(d, [hx - 24, hy - 24, hx + 24, hy + 16], B, 4)
    for s in (-1, 1): eye(d, hx + s * 9, hy - 8, "#7ab0e0", eyes, B[2], 0, 7, 7); d.line([hx + s * 3, hy - 18, hx + s * 15, hy - 17], fill=BK[0], width=3)
    SE(d, [hx - 16, hy - 1, hx + 16, hy + 12], T, 2); SE(d, [hx - 5, hy - 2, hx + 5, hy + 3], BK, 1)
    jy = 3 + jaw; d.rectangle([hx - 14, hy + 10, hx + 14, hy + 12 + jy], fill="#1a0806"); teeth(d, hx - 13, hx + 14, hy + 9, 3, 4); teeth(d, hx - 12, hx + 13, hy + 10 + jy, 3, 4)
    SE(d, [hx - 16, hy + 12 + jy, hx + 16, hy + 24 + jy], T, 2)
    bowtie(d, hx, 66 + y0, BK)
    if hat: d.rectangle([hx - 13, hy - 24, hx + 13, hy - 21], fill="#2a2018"); SR(d, [hx - 8, hy - 38, hx + 8, hy - 22], ("#1a1410", "#3a2e20", "#5a4a34"), 1)
    return finish(holes(polish(L, 8, 21), 61, [(cx - 22, 142 + y0, 8, 10), (cx + 6, 146 + y0, 9, 12), (cx - 20, 174, 7, 5), (cx + 26, 100 + y0, 5, 4)]), 53, 80)
WB = dict(b=("#2a1a4a", "#4a3478", "#6e58a0"), t=("#5a4a80", "#7a6aa0", "#9a8ac0"))
def w_bonnie(step=0, lean=0, crouch=0, arm=0, eyes="on", jaw=0, tilt=0):
    """sem rosto (cavidade escura com fios e olhos vermelhos), sem braço esquerdo, mão direita de metal"""
    B, T = WB["b"], WB["t"]; L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = crouch
    body(d, cx, y0, step, B, T, B, buttons=True); arms(d, cx, y0, arm, B, B, metal=(False, True), skip=(True, False))
    sh = (cx - 29, 80 + y0)
    for k, c in enumerate(("#c83a2a", "#3a6ad0", "#e8c020", "#7a7a80", "#c83a2a")): d.line([sh[0] - 2 + k, sh[1], sh[0] - 6 + k * 2 + (k % 2) * 3, sh[1] + 28 + k * 3], fill=c)  # fios do braço ausente
    hx, hy = cx + tilt, 42 + y0
    for s in (-1, 1):
        for sg in ((hy - 34, hy - 16), (hy - 56, hy - 36)): SR(d, [hx + s * 14 - 8, sg[0], hx + s * 14 + 8, sg[1]], B, 4); SR(d, [hx + s * 14 - 4, sg[0] + 3, hx + s * 14 + 4, sg[1] - 3], T, 3)
    SE(d, [hx - 25, hy - 22, hx + 25, hy + 24], B, 4)
    d.ellipse([hx - 19, hy - 16, hx + 19, hy + 18], fill="#060406")  # rosto ausente
    for k in range(7): x = hx - 14 + k * 5; d.line([x, hy - 14, x + (k % 3) - 1, hy + 6], fill=("#3a3a42", "#5a2a20", "#2a2a3a")[k % 3])  # fios internos
    if eyes != "off":
        for ex in (hx - 7, hx + 7): d.point([(ex, hy - 6), (ex + 1, hy - 6)], fill="#ff2020" if eyes != "stun" else "#ffe040"); d.point((ex, hy - 7), fill="#ff8080")
    for x in range(hx - 16, hx + 17, 4): d.polygon([(x, hy + 10 + jaw), (x + 3, hy + 10 + jaw), (x + 1, hy + 6 + jaw)], fill="#f0e8d8")  # dentes inferiores
    for x in range(hx - 14, hx + 15, 5): d.polygon([(x, hy - 16), (x + 3, hy - 16), (x + 1, hy - 12)], fill="#e8e0d0")  # dentes superiores
    d.arc([hx - 21, hy - 18 + jaw, hx + 21, hy + 24 + jaw], 0, 180, fill=B[2], width=3)
    bowtie(d, hx, 66 + y0, ("#5a1a10", "#8a3020", "#a84a30"))
    return finish(holes(polish(L, 9, 22), 62, [(cx - 22, 142 + y0, 9, 12), (cx + 6, 144 + y0, 8, 10), (cx - 20, 170, 7, 8), (cx + 8, 172, 6, 6)]), 54, 80)
WC = dict(b=("#8a7010", "#c8a828", "#e8cc58"), t=("#a8a8b0", "#d8d8e0", "#f0f0f4"))
def w_chica(step=0, lean=0, crouch=0, arm=5, eyes="on", jaw=0, tilt=0):
    """mandíbula escancarada, braços com fios no lugar das mãos"""
    B, T = WC["b"], WC["t"]; L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = crouch
    body(d, cx, y0, step, B, T, ("#a85a10", "#e08a2a", "#f8b050"), belly=False, claws="#f0e8d8", toes=False)
    d.polygon([(cx - 20, 70 + y0), (cx + 20, 70 + y0), (cx + 18, 106 + y0), (cx, 112 + y0), (cx - 18, 106 + y0)], fill=T[1])
    for r_ in (84, 94): d.line([cx - 12, r_ + y0, cx + 12, r_ + y0 - 2], fill="#e8b020", width=4); d.line([cx - 12, r_ + y0, cx + 12, r_ + y0 - 2], fill="#8a3ac0", width=1)
    arms(d, cx, y0, arm, B, B, hands=(False, False))
    P = ARMP[arm]
    for i in (1, 3):
        ha = (cx + P[i][0], P[i][1] + y0)
        for k, c in enumerate(("#c8c8c8", "#a8a8a8", "#e0e0e0", "#c83a2a", "#9a9aa0")): d.line([ha, (ha[0] + (k - 2) * 3 + (6 if P[i][0] > 0 else -6) * (arm == 5), ha[1] + 14 + k * 3)], fill=c)
    hx, hy = cx + tilt, 38 + y0
    feather(d, hx - 4, hy - 18, -9, 14, B); feather(d, hx, hy - 18, 8, 15, B); feather(d, hx - 2, hy - 18, 0, 11, B)
    SE(d, [hx - 23, hy - 22, hx + 23, hy + 16], B, 4)
    for s in (-1, 1): eye(d, hx + s * 10, hy - 8, "#e040a0", eyes if eyes != "on" else "on", None, 0, 8, 9)
    by = hy + 4; jo = 16 + jaw  # mandíbula solta: boca escura grande com dentes de endoesqueleto
    d.rectangle([hx - 15, by + 6, hx + 15, by + 6 + jo], fill="#100606"); d.line([hx - 12, by + 6, hx - 12, by + 6 + jo], fill=MT[1], width=2); d.line([hx + 12, by + 6, hx + 12, by + 6 + jo], fill=MT[1], width=2)
    teeth(d, hx - 11, hx + 12, by + 7, 2, 3, "#e8e0d0"); teeth(d, hx - 11, hx + 12, by + 3 + jo, 2, 3, "#e8e0d0")
    d.polygon([(hx - 14, by + 6 + jo), (hx + 14, by + 6 + jo), (hx + 10, by + 11 + jo), (hx - 10, by + 11 + jo)], fill="#c85a10")  # bico inferior
    d.polygon([(hx - 15, by - 3), (hx + 15, by - 3), (hx + 16, by + 2), (hx + 10, by + 7), (hx - 10, by + 7), (hx - 16, by + 2)], fill="#e8761c"); d.line([hx - 14, by - 2, hx + 14, by - 2], fill="#ffa040")  # bico superior separado dos olhos
    return finish(holes(polish(L, 8, 23), 63, [(cx - 30, 92 + y0, 6, 5), (cx + 24, 90 + y0, 6, 5), (cx - 22, 146 + y0, 8, 10), (cx + 8, 150 + y0, 7, 8), (cx - 12, 116 + y0, 6, 5)]), 55, 70)
WX = dict(b=("#6a1a10", "#a83a24", "#d0603e"), p=("#8a4a10", "#c87a2a", "#e8a050"), c=("#c87a7a", "#e8a8a0", "#f8c8c0"))
def w_foxy(lean=0, crouch=0, jaw=6, step=0, hook=1, eye_="on", tilt=0, run=False, arm=0, **kw):
    """pernas de mola expostas, peito rasgado, orelha direita de metal, tapa-olho, gancho"""
    B, P_, CH_ = WX["b"], WX["p"], WX["c"]; L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = crouch
    for s in (-1, 1):  # pernas de endoesqueleto com molas
        fx = cx + s * 14 + s * step * 7; ty = 186 - (4 if step and s == (1 if step > 0 else -1) else 0); kx = cx + s * 14
        d.line([kx, 140 + y0, fx, ty - 8], fill=MT[0], width=4)
        for i in range(7): y = 144 + y0 + i * ((ty - 12 - 144 - y0) / 6); x = kx + (fx - kx) * i / 6; d.ellipse([x - 6, y - 2, x + 6, y + 2], fill=MT[1], outline=MT[0])
        SR(d, [fx - 13, ty - 7, fx + 13, ty + 2], MT, 2); [d.rectangle([fx + t, ty - 1, fx + t + 3, ty + 2], fill=MT[2]) for t in (-11, -3, 5)]; [d.point((fx + t, ty - 4), fill="#c83a2a") for t in (-8, 0, 8)]
    for s in (-1, 1): d.polygon([(cx + s * 2, 118 + y0), (cx + s * 26, 118 + y0), (cx + s * 24, 146 + y0), (cx + s * 18, 140 + y0), (cx + s * 12, 148 + y0), (cx + s * 4, 136 + y0)], fill=P_[1])  # calça rasgada
    d.line([cx - 24, 118 + y0, cx + 24, 118 + y0], fill=P_[0], width=2)
    d.rectangle([cx - 4, 106 + y0, cx + 4, 120 + y0], fill=MT[1]); [d.line([cx - 7, y + y0, cx + 7, y + y0], fill=MT[2]) for y in (109, 114)]  # cintura de metal
    d.polygon([(cx - 26, 68 + y0), (cx + 26, 68 + y0), (cx + 22, 104 + y0), (cx + 12, 110 + y0), (cx + 4, 102 + y0), (cx - 6, 112 + y0), (cx - 16, 104 + y0), (cx - 24, 108 + y0)], fill=B[1])
    d.polygon([(cx - 14, 74 + y0), (cx + 12, 74 + y0), (cx + 10, 100 + y0), (cx + 2, 94 + y0), (cx - 6, 102 + y0), (cx - 14, 96 + y0)], fill=CH_[1])  # peito rosa rasgado
    for k in range(4): d.line([cx - 4 + k * 3, 100 + y0, cx - 6 + k * 3, 108 + y0], fill=["#c83a2a", "#3a6ad0", MT[1], "#e8c020"][k])
    sh = ((cx - 26, 76 + y0), (cx + 26, 76 + y0)); A_ = {0: ((-38, 102), (-44, 120), (38, 100), (44, 118)), 1: ((-34, 94), (-24, 84), (34, 94), (52, 84)), 2: ((-42, 66), (-44, 44), (42, 66), (44, 44)), 3: ((-46, 92), (-62, 96), (38, 100), (44, 118)), 4: ((-42, 112), (-50, 146), (38, 100), (44, 118))}[arm]
    for i, s in ((0, -1), (2, 1)):
        el = (cx + A_[i][0], A_[i][1] + y0); ha = (cx + A_[i + 1][0], A_[i + 1][1] + y0); cap(d, sh[i // 2], el, 12, B); joint(d, el, 3)
        d.line([el, ha], fill=MT[0], width=5); d.line([el, ha], fill=MT[1], width=3)  # antebraço de endo
        if i == 0:
            d.rectangle([ha[0] - 3, ha[1] - 2, ha[0] + 3, ha[1] + 3], fill=MT[2]); hk = 14 + 4 * hook
            d.arc([ha[0] - hk, ha[1], ha[0], ha[1] + hk], 180, 360 + 30, fill="#d8d8e0", width=3)
        else: hand(d, ha, MT, True, True)
    hx, hy = cx + tilt, 40 + y0
    d.polygon([(hx - 10, hy - 14), (hx - 22, hy - 44), (hx - 2, hy - 20)], fill=B[1]); d.polygon([(hx - 9, hy - 18), (hx - 18, hy - 38), (hx - 5, hy - 21)], fill=B[0])
    d.polygon([(hx + 10, hy - 14), (hx + 24, hy - 40), (hx + 4, hy - 20)], fill=MT[1]); [d.line([hx + 8 + i * 3, hy - 18 - i * 4, hx + 14 + i * 3, hy - 20 - i * 4], fill=MT[2]) for i in range(4)]  # orelha de metal
    SE(d, [hx - 22, hy - 22, hx + 22, hy + 14], B, 4); d.line([hx + 8, hy - 22, hx + 12, hy - 30], fill="#c83a2a"); d.line([hx + 4, hy - 22, hx + 4, hy - 30], fill="#3a6ad0")
    jy = jaw; SE(d, [hx - 4, hy - 2, hx + 26, hy + 10], B, 2)  # focinho
    d.polygon([(hx - 2, hy + 8), (hx + 26, hy + 8), (hx + 24, hy + 12 + jy), (hx, hy + 12 + jy)], fill="#140606")
    for x in range(hx, hx + 25, 4): d.polygon([(x, hy + 8), (x + 3, hy + 8), (x + 1, hy + 13)], fill="#f0ece0"); d.polygon([(x + 1, hy + 12 + jy), (x + 4, hy + 12 + jy), (x + 2, hy + 7 + jy)], fill="#f0ece0")
    SR(d, [hx - 2, hy + 12 + jy, hx + 24, hy + 18 + jy], B, 2); SE(d, [hx + 20, hy - 2, hx + 28, hy + 4], BK, 1)
    d.ellipse([hx - 16, hy - 12, hx - 2, hy + 0], fill="#141010"); d.line([hx - 22, hy - 10, hx + 6, hy - 14], fill="#141010", width=2)  # tapa-olho
    eye(d, hx + 10, hy - 7, "#e8d020", eye_ if eye_ != "on" else "on", None, 0, 6, 6)
    return finish(holes(polish(L, 8, 24), 64, [(cx - 22, 84 + y0, 6, 6), (cx + 14, 90 + y0, 5, 5), (cx - 16, 126 + y0, 6, 6)]), 56, 60)
KP = {"bb": dict(st=("#d8283a", "#2c3cb8"), iris="#3a8ae0", nose="#e8762a", prop=("#b82a1a", "#e85a2a"), hair=True),
      "jj": dict(st=("#7a3ac8", "#2c3cb8"), iris="#e04ac8", nose="#f05aa8", prop=("#a01a6a", "#e83a9a"), hair=False)}
SKN = ("#c8805a", "#f2b48a", "#ffdcbc"); PNT = ("#0e1650", "#1e2c8a", "#3448b8")
def bb(who="bb", arms="hold", mouth="smile", eyes="normal", jump=0, step=0, lean=0, balloon=True, sign=False, sit=False, **kw):
    """Balloon Boy / JJ no estilo toy: corpo segmentado e brilhante. arms hold/up/point/none/grab"""
    p = KP[who]; L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = -jump + (16 if sit else 0)
    for s_ in (-1, 1):
        fx = cx + s_ * 11 + s_ * step * 5; ty = 186 - (4 if step and s_ == (1 if step > 0 else -1) else 0) - jump
        if not sit: cap(d, (cx + s_ * 11, 154 + y0), (fx, ty - 10), 12, PNT); joint(d, (cx + s_ * 11, 162 + y0), 2)
        SR(d, [fx - 12, ty - 8, fx + 13, ty + 2], ("#4a2410", "#8a4a22", "#c07a40"), 3); _gloss(d, fx - 6, ty - 7, 5, 2)
    SE(d, [cx - 27, 126 + y0, cx + 27, 162 + y0], PNT, 3); d.line([cx, 146 + y0, cx, 160 + y0], fill=PNT[0])  # calça bufante
    T = Image.new("RGBA", L.size); dt = ImageDraw.Draw(T)
    for k, x in enumerate(range(cx - 30, cx + 30, 6)): dt.rectangle([x, 96 + y0, x + 5, 140 + y0], fill=p["st"][k % 2])
    M = Image.new("L", L.size); ImageDraw.Draw(M).rounded_rectangle([cx - 24, 98 + y0, cx + 24, 140 + y0], 14, fill=255); C_ = Image.new("RGBA", L.size); C_.paste(T, mask=M); L.alpha_composite(C_)
    d.arc([cx - 24, 98 + y0, cx + 24, 140 + y0], 100, 260, fill=BK[1], width=2); _gloss(d, cx - 16, 102 + y0, 8, 4)
    for by in (110, 124): SE(d, [cx - 4, by + y0, cx + 4, by + 8 + y0], ("#7a7a80", "#c8c8d0", "#ffffff"), 1)
    A = {"hold": ((-40, 96), (40, 112)), "point": ((-36, 128), (50, 92)), "up": ((-38, 72), (38, 72)), "none": ((-34, 132), (34, 132)), "grab": ((-30, 118), (46, 104)), "cover": ((-2, 84), (38, 128))}[arms]
    hands = []
    for i, s_ in ((0, -1), (1, 1)):
        sh = (cx + s_ * 24, 106 + y0); ha = (cx + A[i][0], A[i][1] + y0); el = ((sh[0] + ha[0]) // 2, (sh[1] + ha[1]) // 2 + 2)
        SE(d, [sh[0] - 8, sh[1] - 7, sh[0] + 8, sh[1] + 7], (p["st"][0], p["st"][0], p["st"][1]), 1); cap(d, sh, el, 7, SKN); joint(d, el, 2); cap(d, el, ha, 6, SKN); hands.append(ha)
    if balloon and arms in ("hold", "point", "none"):
        hL = hands[0]; bx, by = hL[0] - 4, hL[1] - 62; d.line([hL, (bx, by + 16)], fill="#f0ece0", width=2)
        cA, cB = ("#e02a2a", "#f0b020") if who == "bb" else ("#e04ab8", "#f6eef6")
        d.ellipse([bx - 16, by - 18, bx + 16, by + 16], fill=cA); d.polygon([(bx - 16, by - 2), (bx + 16, by - 14), (bx + 16, by - 6), (bx - 16, by + 6)], fill=cB); _gloss(d, bx - 10, by - 12, 7, 4)
    for ha in hands: SE(d, [ha[0] - 6, ha[1] - 6, ha[0] + 6, ha[1] + 6], ("#d0c0b0", "#fff2e4", "#ffffff"), 1)
    hx, hy = cx, 64 + y0
    SE(d, [hx - 29, hy - 27, hx + 29, hy + 29], SKN, 4); _gloss(d, hx - 18, hy - 10, 8, 4)
    if p["hair"]:
        for s_ in (-1, 1): d.polygon([(hx + s_ * 28, hy - 14), (hx + s_ * 31, hy - 2), (hx + s_ * 26, hy + 6), (hx + s_ * 23, hy - 12)], fill="#7a3a1a")
    T = Image.new("RGBA", L.size); dt = ImageDraw.Draw(T)
    for k, x in enumerate(range(hx - 30, hx + 30, 6)): dt.rectangle([x, hy - 40, x + 5, hy - 12], fill=p["st"][k % 2])
    M = Image.new("L", L.size); ImageDraw.Draw(M).chord([hx - 29, hy - 38, hx + 29, hy + 2], 180, 360, fill=255); C_ = Image.new("RGBA", L.size); C_.paste(T, mask=M); L.alpha_composite(C_)
    d.rounded_rectangle([hx - 29, hy - 22, hx + 29, hy - 17], 2, fill=p["st"][1]); _gloss(d, hx - 18, hy - 34, 10, 3)
    d.rectangle([hx - 1, hy - 46, hx + 1, hy - 38], fill="#e0c040"); d.polygon([(hx, hy - 46), (hx - 16, hy - 50), (hx - 17, hy - 45)], fill=p["prop"][1]); d.polygon([(hx, hy - 46), (hx + 16, hy - 43), (hx + 15, hy - 48)], fill=p["prop"][0])
    for s_ in (-1, 1): SE(d, [hx + s_ * 20 - 7, hy + 3, hx + s_ * 20 + 7, hy + 15], ("#c81818", "#f04050", "#ff8a90"), 2)
    for s_ in (-1, 1): eye(d, hx + s_ * 11, hy - 4, p["iris"], {"normal": "on", "wide": "on", "shine": "on", "side": "on", "closed": "closed"}[eyes], None, 0, 9, 10)
    d.polygon([(hx - 4, hy + 4), (hx + 4, hy + 4), (hx, hy + 11)], fill=p["nose"])
    if mouth in ("smile", "grin", "open"): o = 5 if mouth == "open" else 0; d.chord([hx - 15, hy + 4 - o, hx + 15, hy + 24 + o], 0, 180, fill="#4a0c14"); d.ellipse([hx - 7, hy + 16 + o, hx + 7, hy + 24 + o], fill="#c83a4a")
    elif mouth == "o": d.ellipse([hx - 6, hy + 13, hx + 6, hy + 25], fill="#4a0c14")
    else: d.line([hx - 9, hy + 17, hx + 9, hy + 17], fill="#4a0c14", width=2)
    return finish(polish(L, 2, 13), 57 if who == "bb" else 58, 4)
if __name__ == "__main__":
    P = [toy("freddy"), toy("freddy", arm=1, mood="angry", mic=False), toy("bonnie"), toy("bonnie", step=1, arm=3, mood="angry"), toy("chica"), toy("chica", arm=3, mood="shock", jaw=3),
         mangle(), mangle(up=True, jaw=4), bb(), bb(arms="up", mouth="open", jump=8), bb("jj"),
         w_freddy(), w_freddy(arm=5, jaw=4, eyes="glow"), w_bonnie(), w_bonnie(step=1, arm=1, eyes="glow"), w_chica(arm=0), w_chica(arm=5, jaw=4), w_foxy(), w_foxy(lean=8, hook=2, jaw=12, arm=1)]
    cols = 10; sh = Image.new("RGBA", (140 * cols, 400), "#120e14")
    for i, s in enumerate(P): sh.alpha_composite(s, ((i % cols) * 140, (i // cols) * 200))
    sh.resize((sh.width * 2, 800), Image.NEAREST).convert("RGB").save(os.path.join(H, "folha_modelo.png")); print("ok")
