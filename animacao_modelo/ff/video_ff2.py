"""Funtime Freddy perdeu Bon-Bon! — roteiro v2 (gancho = spoiler do caixote-surpresa, rebobina)."""
import os, sys, math, random, subprocess
import video_ff as VF
from video_ff import *
CN = VF.CN; DUR = 60.5
# ---- poses próprias (cotovelo, mão em coords 2x do corpo; 3º item = tipo de mão) ----
LIFT_LO = (((-84, 250), (-44, 350), "x"), ((84, 250), (44, 350), "x"))
LIFT_HI = (((-100, 170), (-46, 120), "x"), ((100, 170), (46, 120), "x"))
MICEYE = ((96, 150), (18, 86), "mic"); CURT = ((112, 160), (150, 118), "x")
GRAB = ((104, 210), (136, 270), "x"); YANK = ((110, 120), (120, 40), "x")
HUGL, HUGR = ((-64, 236), (-8, 212), "x"), ((64, 236), (8, 216), "x")
RUBL, RUBR = ((-60, 240), (-6, 226), "x"), ((60, 240), (6, 226), "x")
NOSE = ((-104, 200), (-64, 128), "empty"); LID = ((104, 190), (128, 230), "x")
def hpos(X, Y, arm, side, sc=.9, lean=0, sq=1.):  # posição de tela da mão
    h = arm[1] if isinstance(arm, tuple) else (VF.freddy.__globals__["ARML"] if side < 0 else VF.freddy.__globals__["ARMR"])[arm][1]
    return X + ((200 + lean * 2 + h[0]) / 2 - 100) * sc / sq ** .5, Y - (225.6 - (h[1] + 37) / 2) * sc * sq
def hat(im, X, Y, sc=.9, lean=0, tilt=0, dy=0, rot=0):
    L = Image.new("RGBA", (30, 22)); d = ImageDraw.Draw(L); d.ellipse([1, 15, 29, 21], fill="#060408"); d.ellipse([2, 15, 28, 19], fill="#1e1a24"); d.rounded_rectangle([7, 1, 23, 17], 2, fill="#1e1a24"); d.line([10, 3, 10, 10], fill="#46404e")
    L = L.resize((round(30 * sc), round(22 * sc)), Image.NEAREST).rotate(rot, expand=True, resample=Image.NEAREST); im.alpha_composite(L, (int(X + (lean + tilt) * sc - L.width / 2), int(Y - (225.6 - 17) * sc - L.height + 3 - dy)))
def hatpop(t, t0): k = t - t0; return 0 if not 0 <= k < .55 else int(46 * math.sin(math.pi * k / .55))
def F(im, X, Y, sc=.9, sq=1., rot=0, hdy=0, hrot=0, **kw):
    kw.setdefault("hat", False); P(im, FR(sc=sc, **kw), X, Y, sq=sq, br=False, rot=rot)
    if not rot: hat(im, X, Y + (225.6 * sc * (1 - sq)), sc, kw.get("lean", 0), kw.get("tilt", 0), hdy, hrot)
RY = [0, 1.]
def run_kw(t, f=3.5):  # ciclo de corrida: braços bombeando, passos alternados, quique e compressão no contato
    p = t * f * 2 * math.pi; s, c = math.sin(p), abs(math.cos(p)); RY[:] = [-int(8 * (1 - c)), 1 - .05 * c]
    return dict(step=1 if s > 0 else -1, arml=((-102, 200), (-96, int(212 - 62 * s)), "x"), armr=((102, 200), (96, int(212 + 62 * s)), "x"), jaw=14, brow=3, eyes="on", look=3, tilt=int(4 * s))
def runfx(im, X, Y, t, dirn=1, f=3.5):
    d = ImageDraw.Draw(im); p = t * f * 2 * math.pi
    for i in range(4): y = Y - 60 - i * 34 + 6 * math.sin(i * 2.1); L = 26 + 14 * ((i * 7 + int(t * 24)) % 3); d.line([X - dirn * (70 + L), y, X - dirn * 70, y], fill=(255, 255, 255, 150), width=1)
    k = (t * f * 2) % 1; puff(im, X - dirn * (30 + 20 * k), Y - 2, k, (200, 190, 210))
def eob(k): k = cl(k, 0, 1); c = 1.7; return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2  # ease-out com overshoot
def PB(im, x, y, sq=1., sc=1., **kw):  # Bon-Bon com squash & stretch (âncora nos pés)
    s = BB(sc=sc, **kw)
    if abs(sq - 1) > .01: s = rs(s, round(s.width / sq ** .5), round(s.height * sq))
    P(im, s, x, y, br=False)
def hopq(k): return 1 + .14 * math.sin(math.pi * k) if 0 < k < 1 else 1.  # estica no ar
def landq(t, t0, d=.18): k = (t - t0) / d; return 1 - .22 * math.sin(math.pi * k) if 0 <= k < 1 else 1.  # amassa ao pousar
def wv(t): return "wave" if int(t * 7) % 2 else "wave2"
def puff(im, x, y, k, col=(230, 230, 240)):
    d = ImageDraw.Draw(im)
    for i in range(5): a = i * 1.26; r = 4 + 8 * eo(k); d.ellipse([x + 12 * k * math.cos(a) - r, y - 10 * k + 8 * k * math.sin(a) - r, x + 12 * k * math.cos(a) + r, y - 10 * k + 8 * k * math.sin(a) + r], fill=col + (int(220 * (1 - k)),))
def cloud(im, x, y, t):
    d = ImageDraw.Draw(im); [d.ellipse([x + dx - 10, y + dy - 7, x + dx + 10, y + dy + 7], fill="#6a6a7a") for dx, dy in ((-12, 2), (0, -4), (12, 2))]
    for i in range(4): yy = y + 10 + ((t * 60 + i * 9) % 30); d.line([x - 12 + i * 8, yy, x - 13 + i * 8, yy + 4], fill="#7ab0ff")
def decoy(im, x, y, sc=1.):  # Bon-Bon falso de pano (cabeça na mola)
    L = Image.new("RGBA", (40, 46)); d = ImageDraw.Draw(L)
    for s in (-1, 1): d.polygon([(20 + s * 5, 14), (20 + s * 14, 0), (20 + s * 10, 16)], fill="#4a7ae8", outline="#1a2a6a")
    d.ellipse([4, 10, 36, 40], fill="#4a7ae8", outline="#1a2a6a"); [d.line([14 + s * 0 + o, 18 + o, 18 + o - 0, 22 + o], fill="#000", width=2) for o in (0,) for s in (0,)]
    for ex in (13, 27): d.line([ex - 3, 18, ex + 3, 24], fill="#000", width=2); d.line([ex + 3, 18, ex - 3, 24], fill="#000", width=2)
    d.arc([12, 24, 28, 34], 20, 160, fill="#000", width=2); d.polygon([(12, 38), (20, 41), (28, 38), (28, 45), (20, 41), (12, 45)], fill="#e01818")
    L = L.resize((round(40 * sc), round(46 * sc)), Image.NEAREST); im.alpha_composite(L, (int(x - L.width / 2), int(y - L.height / 2)))
def spring(d, x0, y0, x1, y1, n=8):
    pts = [(lerp(x0, x1, i / n) + (5 if i % 2 else -5) * (0 < i < n), lerp(y0, y1, i / n)) for i in range(n + 1)]; d.line(pts, fill="#c0c0c8", width=2)
# ---------- PALCO ----------
def stg(t, lt=1.):
    im = CN.stage(t, lt) if lt != 1 else bg(CN.stage, t); return im
def s1(t):  # 3–8: o show acaba... e a mão está vazia
    im = stg(t); X, Y = 125, SY + 4; CN.speaker(im, 52, SY + 4); CN.speaker(im, 240, SY + 4); kw = dict(arml="empty", armr="out", jaw=14, eyes="closed"); hd = 0
    if t < 4.2: [star(ImageDraw.Draw(im), 125 + 80 * math.cos(n * 1.3 + t * 3), 160 + 50 * math.sin(n * 1.3 + t * 3), 3, "#ffe040") for n in range(6)]
    elif t < 5.0: kw.update(eyes="on", look=-3, tilt=-8, jaw=10)
    elif t < 5.4: kw.update(eyes="on", look=3, tilt=6, jaw=10)
    elif t < 6.0: kw.update(eyes="wide", look=-3, tilt=-8, jaw=22); hd = hatpop(t, 5.4)
    else: f = (t - 6) * 20; kw.update(eyes="wide", look=3 if int(t * 7) % 2 else -3, jaw=16, arml=((-104, 200 + int(10 * math.sin(f))), (-100, 110 + int(30 * math.sin(f))), "empty"), brow=2)
    F(im, X, Y, hdy=hd, **kw); hx, hy = hpos(X, Y, kw["arml"], -1)
    if 5.4 < t < 6.6: pop_icon(im, "!", X, 90, t, 5.4, "#ff5040", 48, 1.2)
    if t > 6: [sweat(ImageDraw.Draw(im), X + 24 * s, 190 + ((t * 40 + s * 7) % 20)) for s in (-1, 1)]; [ImageDraw.Draw(im).line([hx - 14, hy - 8 + i * 8, hx - 22, hy - 8 + i * 8], fill="#ffffff", width=2) for i in range(3)]
    return im
def s2(t):  # 8–16: debaixo do alto-falante, dentro do microfone, atrás da cortina
    im = stg(t); d = ImageDraw.Draw(im); Y = SY + 4; CN.speaker(im, 240, SY + 4)
    if t < 8.8: X = lerp(125, 52, ee(seg(t, 8, 8.8))); F(im, X, Y, arml="out", armr="out", step=1 if int(t * 6) % 2 else -1, jaw=8); CN.speaker(im, 52, SY + 4); return im
    if t < 11.0:
        X = 52; up = ee(seg(t, 9.3, 9.9)) - ee(seg(t, 10.5, 10.95)); sq = 1 - .18 * (1 - up) if t > 8.9 else 1
        arms = LIFT_HI if up > .5 else LIFT_LO; F(im, X, Y, sq=sq, arml=arms[0], armr=arms[1], jaw=12 if up > .5 else 6, eyes="wide" if 9.9 < t < 10.4 else "on", tilt=-6 if 9.9 < t < 10.4 else 0)
        (lx, ly), (rx, ry) = hpos(X, Y, arms[0], -1, sq=sq), hpos(X, Y, arms[1], 1, sq=sq); my = (ly + ry) / 2; base = min(Y, my + 18)
        CN.speaker(im, X, int(base), .8 if up > .5 else .8)
        if 9.9 < t < 10.5: d.ellipse([X - 4, Y - 8, X + 4, Y], fill="#202020"); [d.line([X - 4 + i * 3, Y - 4, X - 8 + i * 5, Y], fill="#202020") for i in range(3)]; pop_icon(im, "?", X + 30, 150, t, 9.9, "#ffe040", 28, .6)
        if 10.95 < t: dust(im, X, Y, seg(t, 10.95, 11.3), 6, 14)
        return im
    CN.speaker(im, 52, SY + 4)
    if t < 13.0:
        X = lerp(52, 120, ee(seg(t, 11.0, 11.5))); F(im, X, Y, armr=MICEYE if t > 11.6 else "mic", arml="down", eyes="cross" if t > 11.8 else "on", jaw=4, tilt=4)
        if 11.6 < t < 12.9: r_ = eob(seg(t, 11.6, 11.9)) - ee(seg(t, 12.6, 12.9)); PB(im, 240, SY - 30 + 46 * (1 - r_), 1 + .1 * (1 - r_) * (r_ > 0), .7, pose=wv(t) if 11.9 < t < 12.6 else "jump", look=-2); CN.speaker(im, 240, SY + 4)
        if t > 12.3: pop_icon(im, "?", X, 120, t, 12.3, "#ffe040", 28, .7)
        return im
    X = lerp(120, 170, ee(seg(t, 13, 13.5))); pull = ee(seg(t, 13.8, 14.3)) - ee(seg(t, 15.2, 15.6))
    F(im, X, Y, armr=CURT if t > 13.6 else "down", arml="down", look=3, tilt=6, eyes="wide" if 14.2 < t < 15 else "on", jaw=8)
    hx, hy = hpos(X, Y, CURT, 1); L = Image.new("RGBA", im.size); g = ImageDraw.Draw(L)
    g.polygon([(228, 0), (228 + 30 * pull, hy), (228, SY)], fill="#b01828"); [g.line([228, y, 228 + 30 * pull * (y / hy if y < hy else (SY - y) / (SY - hy)), y], fill="#d83040") for y in range(10, SY, 24)]; im.alpha_composite(L)
    if 14.3 < t < 15.2: pop_icon(im, "?", X + 30, 110, t, 14.3, "#ffe040", 36, .9)
    if 14.6 < t < 15.7:
        r_ = eob(seg(t, 14.6, 14.85)); k_ = seg(t, 15.25, 15.7)
        if k_ == 0: PB(im, 52, SY - 30 + 46 * (1 - r_), 1, .7, pose="shh", look=2)
        else: PB(im, lerp(52, -30, k_), SY - 30 - 40 * math.sin(math.pi * k_), hopq(k_), .7, pose="jump", look=-2)
        CN.speaker(im, 52, SY + 4)
    return im
# ---------- CORREDOR (16–26): orelhas atrás da caixa = espanador! ----------
def duster(d, x, y, up=0):
    d.line([x, y, x, y + 26], fill="#8a5a2a", width=3)
    for s in (-1, 1): d.polygon([(x, y), (x + s * 8, y - 14 - up), (x + s * 3, y - 18 - up), (x + s * 1, y)], fill="#3a62e6", outline="#14248a")
def s3(t):
    big = bg(CN.corridor, t); d = ImageDraw.Draw(big); Y = CN.COR_Y + 4; cx_ = 258
    tip = seg(t, 16, 19.2); X = lerp(40, 190, tip) if t < 19.2 else 190; ph = t * 3; kw = dict(arml="up", armr="up", jaw=4, brow=2)
    if t < 19.2: kw.update(step=1 if math.sin(ph * 3.14) > 0 else -1, look=3, eyes="on")
    up = 0
    if 19.2 < t < 20.6: kw.update(armr=GRAB if t < 19.7 else YANK, arml="down", look=3, jaw=4 if t < 19.7 else 16, eyes="on" if t < 19.7 else "wide"); up = 1 if t > 19.7 else 0
    if 20.6 < t < 21.4: kw.update(armr=YANK, arml="down", eyes="on", jaw=2, brow=0)
    if 21.4 < t < 22.6: kw.update(armr=YANK, arml="out", eyes="closed", jaw=20, tilt=-10)
    if t > 22.6: kw.update(run_kw(t)); X = lerp(190, 620, ee(seg(t, 23, 25.6)))
    CN.crate(big, cx_, Y, 34, 30, "star")
    if up == 0 and t < 19.7: duster(d, cx_ - 2, Y - 34)
    yb = -abs(int(10 * math.sin(ph * 3.14))) if t < 19.2 else 0
    F(big, X, Y + yb + (RY[0] if t > 22.6 else 0), sc=1.0, sq=RY[1] if t > 22.6 else 1., hdy=hatpop(t, 21.5), **kw)
    if t > 23: runfx(big, X, Y, t)
    if 19.7 <= t < 22.6: hx, hy = hpos(X, Y, YANK, 1, sc=1.0); duster(d, hx, hy - 4, 4)
    if 20.6 < t < 21.4: pop_icon(big, "...", X, 120, t, 20.6, "#ffffff", 28, .8)
    if 21.4 < t < 22.2: puff(big, X + 40, 160, seg(t, 21.45, 22.2)); burst(big, X + 40, 160, seg(t, 21.45, 21.9), "#ffffff", 40); V6.ZOOM_[0] = (1.1, 135 + 5 * math.sin(t * 80), 240, 0)
    if 20.4 < t < 21.6: k = seg(t, 20.4, 21.6); big.alpha_composite(BB(pose="run", step=1 if int(t * 12) % 2 else -1).copy(), (int(lerp(X - 120, 520, k) - 24), Y - 60 - abs(int(6 * math.sin(t * 36))))); puff(big, lerp(X - 120, 520, k) - 20, Y - 2, (t * 6) % 1)
    if 22.6 < t < 23.4: pop_icon(big, "!", X, 110, t, 22.6, "#ff5040", 40, .8)
    if t < 19.2: [d.text((X - 30 - i * 14, Y - 6), ".", fill="#ffffff") for i in range(2)]
    im, c = crop(big, max(0, min((X + cx_) / 2, X + 60) - 135) if t < 22.6 else X - 135)
    if t > 25.6: im.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, int(255 * seg(t, 25.6, 26)))))
    return im
# ---------- DEPÓSITO (26–40): o caixote com a gravata ----------
CX4 = 380
def bowbox(im, d, t, lid=0., boing=0.):
    CN.crate(im, CX4, DY, 44, 34, "heart"); d.polygon([(CX4 + 22, DY - 22), (CX4 + 32, DY - 28), (CX4 + 32, DY - 16)], fill="#e01818", outline="#6a0000") if boing == 0 else None
    a = lid * 2.2; hx0, hy0 = CX4 + 22, DY - 34; d.line([hx0, hy0, hx0 - 44 * math.cos(a), hy0 - 44 * math.sin(a)], fill="#5a3410", width=5); d.line([hx0, hy0 - 1, hx0 - 44 * math.cos(a), hy0 - 1 - 44 * math.sin(a)], fill="#e0b070", width=2)
DY = CN.DEP_Y + 2
def s4(t):
    big = bg(CN.storage, t); d = ImageDraw.Draw(big); Y = DY
    carx = lerp(-40, 470, ee(seg(t, 26, 28))); CN.toycar(big, carx, Y, t, 1, t < 28)
    if t >= 28: carx = 470 + 8 * math.sin((t - 28) * 18) * math.exp(-(t - 28) * 5)
    if t < 28.0:
        P(big, BB(pose="puppet", legs=False, look=3), carx - 4, Y - 12 - abs(int(3 * math.sin(t * 25))), br=False)
        if t > 26.2: runfx(big, carx + 40, Y + 6, t, 1, 5); [d.line([carx - 40 - 30 * i, Y - 14 - 6 * i, carx - 52 - 50 * i, Y - 14 - 6 * i], fill=(255, 255, 255, 140)) for i in range(3)]
    elif t < 28.6: k = seg(t, 28.0, 28.6); PB(big, lerp(carx - 4, 440, k), lerp(Y - 12, 112, k) - 80 * math.sin(math.pi * k), hopq(k), pose="jump")
    if 27.9 < t < 28.3: puff(big, carx + 30, Y - 4, seg(t, 27.9, 28.3)); puff(big, carx - 26, Y - 4, seg(t, 27.95, 28.3))
    if t >= 28.6:
        if t > 35: PB(big, 440, 112 - abs(int(8 * math.sin(t * 13))), 1 - .12 * abs(math.cos(t * 13)), pose="laugh", eyes="closed")
        else: PB(big, 440, 112, landq(t, 28.6), pose="shh" if t < 33.4 else "idle", look=-2)
    lid = ee(seg(t, 33.4, 33.7)); boing = seg(t, 33.7, 34.0)
    X = lerp(-60, 200, ee(seg(t, 28.2, 29.4))) if t < 30 else (lerp(200, 330, seg(t, 30, 32.6)) if t < 34.3 else 330); kw = dict(arml="down", armr="down", jaw=6); rot = 0; sq = 1.
    if 29.4 < t < 30: kw.update(eyes="wide", jaw=16, look=3); pop_icon(big, "!", X, 110, t, 29.4, "#ff5040", 40, .6)
    elif 30 < t < 31.2: kw.update(arml=RUBL, armr=RUBR, look=3, brow=3, jaw=12, eyes="on")
    elif 31.2 < t < 32.6: kw.update(arml="up", armr="up", step=1 if int(t * 3) % 2 else -1, look=3, jaw=8, brow=2)
    elif 32.6 < t < 34.0: kw.update(armr=LID, arml="out", look=3, jaw=18 if t > 33.4 else 8, eyes="on" if t < 33.4 else "closed", brow=2); sq = .92
    elif 34.0 <= t < 36.6:
        k = seg(t, 34.0, 34.6); rot = int(78 * ee(k)); kw.update(eyes="spin", jaw=18, arml="up", armr="up"); X = 322 - 30 * ee(k)
    elif t >= 36.6: kw.update(eyes="on", jaw=2, brow=-2, arml="down", armr="down", tilt=-6); X = 292; sq = .94
    if t > 33.7:  # mola + boneco falso
        hx_, hy_ = (X + 20, Y - 190) if t < 34.0 else (CX4 + 4 + 6 * math.sin(t * 20) * (1 - seg(t, 34, 36)), Y - 120 + 10 * math.sin(t * 18) * (1 - seg(t, 34, 36)))
        ex, ey = lerp(CX4, hx_, eo(boing)), lerp(Y - 34, hy_, eo(boing)); spring(d, CX4, Y - 34, ex, ey + 14); decoy(big, ex, ey, 1.2)
    RY[:] = [0, 1.]
    if 28.2 < t < 29.4: kw.update(run_kw(t)); runfx(big, X, Y, t)
    F(big, X, Y + RY[0], sq=sq * RY[1], rot=rot, **kw); d = ImageDraw.Draw(big); bowbox(big, d, t, lid, boing)
    if t > 33.7: spring(d, CX4, Y - 34, ex, ey + 14); decoy(big, ex, ey, 1.2)
    if 34.0 < t < 34.35: burst(big, X + 20, Y - 190, (t - 34) / .35, "#ffffff", 46)
    if 34.6 < t < 36.6: dizzy(big, X - 70, Y - 40, t)
    if 34.55 < t < 34.9: dust(big, X - 60, Y, seg(t, 34.55, 34.9), 10, 30)
    if t > 36.6: pop_icon(big, "...", X, 120, t, 36.8, "#ffffff", 28, 1.2)
    cam = carx - 135 if t < 28.6 else lerp(470 - 135, X + 40 - 135, ee(seg(t, 28.6, 29.4))); im, c = crop(big, cam)
    if 34.0 < t < 34.4: V6.ZOOM_[0] = (1.35, 135 + 7 * math.sin(t * 90), 210, 0)
    if t > 39.6: im.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, int(255 * seg(t, 39.6, 40)))))
    return im
# ---------- PALCO (40–52): tristeza... e o reencontro ----------
def s5(t):
    lt = .35 if t < 47.6 else 1.; im = stg(t, lt); d = ImageDraw.Draw(im); Y = SY + 4; X = lerp(-70, 120, ee(seg(t, 40, 41.6))); CN.speaker(im, 230, SY + 4)
    if t < 47.6: L = Image.new("RGBA", im.size); ImageDraw.Draw(L).polygon([(X - 6, 0), (X + 6, 0), (X + 60, Y), (X - 60, Y)], fill=(255, 250, 220, 50)); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(4)))
    kw = dict(arml="down", armr="down", jaw=2, brow=-2, eyes="on", tilt=-6); sq = .95; hd = 0
    if t < 41.6: kw.update(step=1 if int(t * 3) % 2 else -1)
    elif t < 46.6: kw.update(arml="empty", look=-3 if t < 43 else 3)
    elif t < 47.0: kw.update(arml="empty", look=-3, tilt=-8)
    elif t < 47.3: kw.update(arml="empty", look=3, tilt=6)
    elif t < 48.6: kw.update(arml="empty", look=-3, tilt=-10, eyes="wide", jaw=22, brow=0); sq = 1.; hd = hatpop(t, 47.4)
    elif t < 51.0: kw.update(arml=HUGL, armr=HUGR, eyes="closed", jaw=14, brow=0, tilt=4); sq = 1.
    else: kw.update(arml="empty", armr="out", eyes="on", jaw=14, brow=0); sq = 1.
    F(im, X, Y, sq=sq, hdy=hd, **kw); hx, hy = hpos(X, Y, "empty", -1, sq=sq)
    if 41.6 < t < 47.4: cloud(im, X, 120, t); [puff(im, X + 20, 190, seg(t, q, q + .8)) for q in (42.2, 45.0) if q < t < q + .8]
    if 42.3 < t <= 43.0: PB(im, lerp(290, 250, seg(t, 42.3, 42.85)), Y - (0 if t > 42.85 else abs(int(3 * math.sin(t * 20)))), .8 if t > 42.85 else 1, pose="jump" if t > 42.85 else "run", step=1 if int(t * 8) % 2 else -1, look=-3)
    if 43.0 < t < 44.8:  # Bon-Bon volta: alto-falante -> mão
        pts = [(250, Y), (230, SY - 36), (hx, hy + 7)]; i = 0 if t < 43.9 else 1; k = seg(t, 43.0, 43.9) if i == 0 else seg(t, 43.9, 44.8); (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        PB(im, lerp(x0, x1, k), lerp(y0, y1, k) - 40 * math.sin(math.pi * k), hopq(k) * (landq(t, 43.9, .12) if i else 1), pose="jump")
    elif 44.8 <= t < 48.6 or t >= 51.0:
        bk = dict(look=3)
        if 45.6 < t < 46.0 or 46.2 < t < 46.5: bk = dict(pose="tap", look=3)
        if 47.6 < t < 48.6: bk = dict(pose=wv(t), look=3)
        PB(im, hx, hy + 7, landq(t, 44.8) * (1 + .08 * math.sin(t * 20) * (47.6 < t < 48.6)), 1.17, legs=False, **bk)
    if 48.6 <= t < 51.0:  # abraço apertado: Bon-Bon espremido no peito
        cxh, cyh = hpos(X, Y, HUGL, -1); bb_ = BB(sc=1.17, legs=False, eyes="closed" if t > 49.6 else "on"); s_ = rs(bb_, int(bb_.width * 1.25), int(bb_.height * .78)); im.alpha_composite(s_, (int(X - s_.width / 2), int(cyh - s_.height + 18)))
        for n in range(4): k = ((t - 48.6) * 1.2 + n * .25) % 1; d.text((X - 30 + n * 18, 150 - 50 * k), "<3", fill=(255, 90, 160, int(255 * (1 - k))))
        if t < 49.0: burst(im, X, 220, seg(t, 48.6, 49.0), "#ff8ad0", 40)
    if 45.9 < t < 46.6: pop_icon(im, "...", X + 10, 120, t, 45.9, "#ffffff", 28, .7)
    if 47.4 < t < 48.6: pop_icon(im, "!!!", X, 80, t, 47.4, "#ff5040", 48, 1.2); V6.ZOOM_[0] = (lerp(1, 1.9, eo(seg(t, 47.3, 47.5))), (hx + X) / 2, 200, 0); lines(im, (hx + X) / 2, 200, 14, (255, 255, 255, 90))
    if 51.0 < t < 51.4: burst(im, 135, 240, seg(t, 51, 51.4), "#ffe040", 90)
    return im
def s6(t):  # 52–56: o show volta, boop no nariz, congela vesgo
    im = stg(t); d = ImageDraw.Draw(im); Y = SY + 4; X = 135; CN.speaker(im, 30, SY + 4); CN.speaker(im, 240, SY + 4)
    fr = t > 54.9; ch = 0 if fr or t > 54.0 else math.sin((t - 52) * 6); lean = int(8 * ch)
    arml = NOSE if t > 54.0 else "empty"; kw = dict(arml=arml, armr="mic", jaw=12 if not fr else 4, lean=lean, tilt=int(6 * ch), step=0 if t > 54 else (1 if ch > .3 else -1 if ch < -.3 else 0))
    if fr: kw.update(eyes="cross", tilt=-4)
    F(im, X, Y, **kw); hx, hy = hpos(X, Y, arml, -1, lean=lean)
    bk = dict(look=int(3 * math.sin((t - 52) * 16))) if t < 54 else dict(look=3)
    if 54.3 < t < 54.9: bk = dict(pose="tap", look=3)
    P(im, BB(sc=1.17, legs=False, **bk), hx, hy + 7, br=False)
    for i in range(16):
        r = random.Random(i); x = r.uniform(0, 270); y = ((t - 52) * r.uniform(60, 120) + r.uniform(-200, 0)); d.rectangle([x, y, x + 3, y + 2], fill=r.choice(["#ff5ab0", "#ffd84a", "#5ad0ff", "#ffffff"]))
    if 54.7 < t < 55.1: burst(im, X + 2, hy + 10, (t - 54.7) / .4, "#ffffff", 18)
    if fr:
        if int(t * 6) % 2: im.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, 40)))
        d.rectangle([0, 0, 269, 479], outline="#ffffff", width=6); V6.ZOOM_[0] = (1.7, X - 8, 190, 0)
    return im
# ---------- GANCHO (0–3): spoiler do caixote, congela, rebobina ----------
def hook(t):
    if t < 1.9: return s4(32.9 + t * .74)
    if t < 2.3:
        im = s4(34.3).convert("RGBA"); im.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, int(200 * (1 - seg(t, 1.9, 2.0)))))); V6.ZOOM_[0] = (1.6, 150, 220, 0); return im
    q = seg(t, 2.3, 3); im = s4(34.3 - 4 * ee(q)).convert("RGBA"); r = random.Random(int(t * 48)); out = im.copy()
    for _ in range(7): y = r.randint(0, CH - 8); out.paste(im.crop((0, y, CW, y + 6)), (r.randint(-16, 16), y))
    V6.ZOOM_[0] = None; out.alpha_composite(Image.new("RGBA", out.size, (60, 0, 90, 110))); pop_icon(out, "<<", 135, 240, q, 0, "#ffffff", 48, 1); return out
# ======== v3: pixels limpos (escala sem pixels duplicados) + poses interpoladas ========
def rs(L, w, h, rot=0):  # redimensiona arte de pixel sem linhas duplicadas: 4x nearest -> (gira) -> lanczos -> alfa binário
    B = L.resize((L.width * 4, L.height * 4), Image.NEAREST)
    if rot: B = B.rotate(rot, Image.BICUBIC, expand=True); w, h = round(B.width * w / L.width / 4), round(B.height * h / L.height / 4)
    B = B.resize((max(1, w), max(1, h)), Image.LANCZOS); B.putalpha(B.getchannel("A").point(lambda v: 255 if v > 110 else 0)); return B
def _sp(fn, sc=1., fl=False, **kw):
    k = (fn.__name__, sc, fl, tuple(sorted(kw.items())))
    if k not in VF._S2:
        s_ = fn(**kw); s_ = s_.transpose(Image.FLIP_LEFT_RIGHT) if fl else s_
        if sc != 1: s_ = rs(s_, round(s_.width * sc), round(s_.height * sc))
        VF._S2[k] = s_
    return VF._S2[k]
VF.SP = _sp
_FC, _SM = {}, {"n": -9}
def _arm(a, D): return a if isinstance(a, tuple) else (D[a][0], D[a][1], a)
def _mix(p, q, a): return (round(p[0] + (q[0] - p[0]) * a), round(p[1] + (q[1] - p[1]) * a))
def hpos(X, Y, arm, side, sc=.9, lean=0, sq=1.):
    k = "arml" if side < 0 else "armr"; G = VF.freddy.__globals__
    a = _SM[k] if _SM.get("t" + k) == arm and _SM["n"] == round(TN[0] * 24) else _arm(arm, G["ARML"] if side < 0 else G["ARMR"])
    return X + ((200 + lean * 2 + a[1][0]) / 2 - 100) * sc / sq ** .5, Y - (225.6 - (a[1][1] + 37) / 2) * sc * sq
def hat(im, X, Y, sc=.9, lean=0, tilt=0, dy=0, rot=0):
    L = Image.new("RGBA", (30, 22)); d = ImageDraw.Draw(L); d.ellipse([1, 15, 29, 21], fill="#060408"); d.ellipse([2, 15, 28, 19], fill="#1e1a24"); d.rounded_rectangle([7, 1, 23, 17], 2, fill="#1e1a24"); d.line([10, 3, 10, 10], fill="#46404e")
    L = rs(L, round(30 * sc), round(22 * sc), rot); im.alpha_composite(L, (int(X + (lean + tilt) * sc - L.width / 2), int(Y - (225.6 - 17) * sc - L.height + 3 - dy)))
def F(im, X, Y, sc=.9, sq=1., rot=0, hdy=0, hrot=0, **kw):
    kw["hat"] = True; G = VF.freddy.__globals__; n = round(TN[0] * 24)
    tg = {"arml": kw.get("arml", "bonbon"), "armr": kw.get("armr", "mic")}; tl = {k: _arm(tg[k], G["ARML" if k == "arml" else "ARMR"]) for k in tg}
    nums = {k: kw.get(k, d0) for k, d0 in (("jaw", 7), ("tilt", 0), ("lean", 0))}
    if _SM["n"] == n - 1 and not rot:  # interpolação suave entre poses (in-betweens automáticos)
        for k in tl: p = _SM[k]; tl[k] = (_mix(p[0], tl[k][0], .55), _mix(p[1], tl[k][1], .55), tl[k][2])
        for k in nums: nums[k] = round(_SM[k] + (nums[k] - _SM[k]) * .6)
    _SM.update(n=n, tarml=tg["arml"], tarmr=tg["armr"], **tl, **nums)
    if tg["arml"] == "bonbon": tl["arml"] = "bonbon"
    kw.update(nums, **tl)
    if kw.get("eyes", "on") == "on" and TN[0] % 3.1 < .1: kw["eyes"] = "closed"
    sq = sq * (1 + .05 * hdy / 46) * (1 + .012 * math.sin(TN[0] * 4.2))  # estica no susto + respiração
    if rot:  # gira a partir da versão 2x (bordas limpas)
        s2 = VF.freddy(sz=sc * 2, **kw); fx, fy = s2.width // 2, s2.height * 188 // 200; px, py = fx, int(fy * .6); R_ = int(max(s2.size) * 1.1)
        B_ = Image.new("RGBA", (2 * R_, 2 * R_)); B_.paste(s2, (R_ - px, R_ - py)); B_ = B_.rotate(rot, Image.BICUBIC).resize((R_, R_), Image.LANCZOS); B_.putalpha(B_.getchannel("A").point(lambda v: 255 if v > 110 else 0))
        dy = int(.3 * fy * min(1, abs(math.sin(math.radians(rot))))); im.alpha_composite(B_, (int(X) - R_ // 2, int(Y) + (-fy + py - R_ + dy) // 2)); return
    key = (sc, round(sq, 3), tuple(sorted((k, str(v)) for k, v in kw.items())))
    if key not in _FC:
        if len(_FC) > 300: _FC.clear()
        _FC[key] = VF.freddy(sz=sc, sq=sq, **kw)
    s_ = _FC[key]; put(im, s_, int(X), int(Y), br=False)
def decoy(im, x, y, sc=1.):
    L = Image.new("RGBA", (40, 46)); d = ImageDraw.Draw(L)
    for s in (-1, 1): d.polygon([(20 + s * 5, 14), (20 + s * 14, 0), (20 + s * 10, 16)], fill="#4a7ae8", outline="#1a2a6a")
    d.ellipse([4, 10, 36, 40], fill="#4a7ae8", outline="#1a2a6a"); d.ellipse([9, 14, 18, 20], fill="#7aa0ff")
    for ex in (13, 27): d.line([ex - 3, 18, ex + 3, 24], fill="#000", width=2); d.line([ex + 3, 18, ex - 3, 24], fill="#000", width=2)
    d.arc([12, 24, 28, 34], 20, 160, fill="#000", width=2); d.polygon([(12, 38), (20, 41), (28, 38), (28, 45), (20, 41), (12, 45)], fill="#e01818")
    L = rs(L, round(40 * sc), round(46 * sc)); im.alpha_composite(L, (int(x - L.width / 2), int(y - L.height / 2)))
EVB, EVF = [15.3, 20.9, 34.1, 55.0], [47.4]; _IC = {}
def story(t): return (32.9 + t * .74 if t < 1.9 else (34.3 if t < 2.3 else 34.3 - 4 * ee(seg(t, 2.3, 3)))) if t < 3 else t
def board(t):  # placar Bon-Bon x Freddy (camada 270x48, ampliada 4x por cima do quadro)
    if not _IC: b = bonbon(); _IC["b"] = rs(b.crop((6, 0, 42, 40)), 18, 20); f = VF.freddy(sz=.17, arml="down", armr="down"); _IC["f"] = f.crop((0, 0, f.width, int(f.height * .43)))
    st = story(t); nb, nf = sum(st >= e for e in EVB), sum(st >= e for e in EVF)
    pb = max([1 - (st - e) / .6 for e in EVB if 0 <= st - e < .6] + [0]); pf = max([1 - (st - e) / .8 for e in EVF if 0 <= st - e < .8] + [0])
    L = Image.new("RGBA", (270, 48)); d = ImageDraw.Draw(L); sh = int(3 * math.sin(t * 60) * max(pb, pf))
    d.rounded_rectangle([70 + sh, 6, 200 + sh, 38], 8, fill=(24, 8, 34, 215), outline="#ffd84a", width=2)
    if pb: d.rounded_rectangle([72 + sh, 8, 134 + sh, 36], 6, fill=(60, 110, 255, int(170 * pb)))
    if pf: d.rounded_rectangle([136 + sh, 8, 198 + sh, 36], 6, fill=(255, 80, 200, int(170 * pf)))
    L.alpha_composite(_IC["b"], (78 + sh, 12 - int(6 * eo(pb) * pb))); L.alpha_composite(_IC["f"], (170 + sh, 7 - int(6 * pf)))
    d.text((115 + sh, 22), str(nb), font=V3.FNT[28 if pb > .5 else 20], fill="#ffffff" if not pb else "#ffe040", anchor="mm"); d.text((135 + sh, 22), "x", font=V3.FNT[18], fill="#a090b0", anchor="mm")
    d.text((156 + sh, 22), str(nf), font=V3.FNT[28 if pf > .5 else 20], fill="#ffffff" if not pf else "#ffe040", anchor="mm")
    for p, x, c in ((pb, 100, "#8cb0ff"), (pf, 170, "#ff9ee0")):
        if p: d.text((x + sh, 40 - int(30 * (1 - p))), "+1", font=V3.FNT[18], fill=c, anchor="mm")
    return L.resize((1080, 192), Image.NEAREST)
_R0 = VF.render
def render2(t):
    im = _R0(t)
    if t < 56: im = im.convert("RGBA"); im.alpha_composite(board(t), (0, 40)); im = im.convert("RGB")
    return im
VF.render = render2
VF.SC = [(0, 3, hook), (3, 8, s1), (8, 16, s2), (16, 26, s3), (26, 40, s4), (40, 52, s5), (52, 56, s6), (56, 60.6, lambda t: VF.like(t + 2))]
if __name__ == "__main__":
    if len(sys.argv) > 1:
        ts = [float(x) for x in sys.argv[1].split(",")]; sh = Image.new("RGB", (270 * len(ts), 480))
        for i, tt in enumerate(ts): sh.paste(VF.render(tt).resize((270, 480)), (i * 270, 0))
        sh.save(os.path.join(VF.H_, "q.png")); print("ok"); sys.exit()
    out = os.path.join(VF.H_, "ff_sem_audio.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "24", "-i", "-", "-c:v", "libx264", "-crf", "18", "-tune", "animation", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for n in range(int(DUR * 24)): ff.stdin.write(VF.render(n / 24).tobytes())
    ff.stdin.close(); ff.wait(); print("ok")
