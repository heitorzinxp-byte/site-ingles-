"""OPERAÇÃO CUPIDO v8 — mesma história e mesmo tempo da v7 (cup.py continua intacto), foco total em animação:
- braços com poses próprias (IK de 2 ossos) em cada interação: martelo, saco de confeitar, cereja, alavanca de luz, corda da cortina,
  Foxy resgatando o Balloon Boy, contagem com os dedos do Toy Freddy, Chica pegando e comendo o cupcake, mãos dadas;
- expressões faciais novas (alegria ^^, triste, determinado, surpreso, rubor, suor) e Toy Chica sem "braços abertos" o tempo todo;
- orelha do Withered Bonnie inteira (tela mais alta), super cupcake refinado (forminha pregueada, faixa de luzes, 3 camadas de cobertura, cereja)."""
import math, inspect, functools, sys, os
import numpy as np
from PIL import Image, ImageDraw
H8 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H8)
import cup as K
from cup import (FL, A, walk, bt, ease, eo, ei, lerp, cl, q, heart, rose, small_cup, cupmini, board, hballoon, confetti, burst_hearts, gloom, icon, bulb,
                 lever_box, notes_, think, sparks, dust, ckeys, rr, SRECT, FNT, KX, KY, KM, SEAT)
import chars5 as C5
VT = K.VT
def bob(t, s=1.): return K.bob(t, s)
# ---------- braços com pose livre: arm pode ser uma tupla (cotovelo, mão, cotovelo, mão) ----------
_NS = dict(C5.__dict__)
def _patch(fn, reps):
    src = inspect.getsource(fn)
    for a, b in reps: assert a in src, (fn.__name__, a); src = src.replace(a, b)
    exec(src, _NS); return _NS[fn.__name__]
K._arms0 = _patch(K._arms0, [("P = ARMP[arm]", "P = ARMP.get(arm, arm)")])
_wc = _patch(C5.w_chica, [("P = ARMP[arm]", "P = ARMP.get(arm, arm)")])
_wx = _patch(C5.w_foxy, [("}[arm]", "}.get(arm, arm)")])
_bb = _patch(C5.bb, [("}[arms]", "}.get(arms, arms)")])
K.FN.update(WC=_wc, WX=_wx, BB=_bb)
def ik(S, Hd, s, a=26, b=24):
    dx, dy = Hd[0] - S[0], Hd[1] - S[1]; L = math.hypot(dx, dy) or 1e-3
    if L > a + b - 1: f_ = (a + b - 1) / L; Hd = (S[0] + dx * f_, S[1] + dy * f_); dx, dy, L = dx * f_, dy * f_, a + b - 1
    base = math.atan2(dy, dx); al = math.acos(cl((a * a + L * L - b * b) / (2 * a * L), -1, 1))
    c = [(S[0] + a * math.cos(base + g), S[1] + a * math.sin(base + g)) for g in (al, -al)]
    el = max(c, key=lambda p: (p[0] - S[0]) * s + .6 * (p[1] - S[1])); return el, Hd
def pose(lh, rh, w="toy"):  # mãos em coordenadas do sprite (dx a partir do centro, y) -> tupla de braços
    sw, k_ = {"chica": (24, 4), "foxy": (26, 0)}.get(w, (29, 0)); y0 = 76 if w == "foxy" else 80; out = []
    for s, h in ((-1, lh), (1, rh)):
        el, ha = ik((s * sw, y0), (h[0], h[1]), s); out += [(int(round(el[0] + s * k_)), int(round(el[1]))), (int(round(ha[0] + s * k_)), int(round(ha[1])))]
    return tuple(out)
def hw(x, f, y, h, crouch=0): return x + h[0] * f, FL + y - 188 + h[1] + crouch  # mão do sprite -> mundo
REST = ((-40, 126), (40, 126))
def swing(t, a=6, w="toy"): s_ = math.sin(t * 6); return pose((-40 + a * s_, 126), (40 + a * s_, 126), w)  # balanço ao andar
# ---------- expressões faciais (por cima do sprite, sem mexer no catálogo) ----------
_spr0 = K._spr.__wrapped__
DK = (26, 16, 32, 255)
@functools.lru_cache(maxsize=6000)
def _spr8(w, kw):
    k = dict(kw); ex = k.pop("ex", None); bl = k.pop("blush", 0); sw_ = k.pop("sweat", 0); fing = k.pop("fing", None)
    im = _spr0(w, tuple(sorted(k.items())))
    pad = im.height - 200; lean, tilt, cr = k.get("lean", 0), k.get("tilt", 0), k.get("crouch", 0)
    if w == "WB":  # orelhas inteiras: a ponta saía do quadro 140x200
        pad = 24; big = Image.new("RGBA", (140, 224)); big.alpha_composite(im, (0, pad)); im = big; d = ImageDraw.Draw(im)
        hx, hy = 70 + lean + tilt, 42 + cr + pad; B, T_ = C5.WB["b"], C5.WB["t"]
        for s in (-1, 1):
            for j, sg in enumerate(((hy - 34, hy - 16), (hy - 56, hy - 36))):
                xo = hx + s * 14 + (s * 3 if j else 0); SRECT(d, [xo - 9, sg[0] - 1, xo + 9, sg[1] + 1], (DK, DK, DK), 4); SRECT(d, [xo - 8, sg[0], xo + 8, sg[1]], B, 4); SRECT(d, [xo - 4, sg[0] + 3, xo + 4, sg[1] - 3], T_, 3)
            d.rectangle([hx + 14 + 2, hy - 50, hx + 14 + 5, hy - 46], fill="#060406")  # rasgo na orelha
        if ex == "mad":
            for s in (-1, 1): d.line([(hx + s * 11, hy - 10), (hx + s * 4, hy - 6)], fill="#ff2020", width=2); d.point((hx + s * 6, hy - 7), fill="#ffb0b0")
        return im
    d = ImageDraw.Draw(im)
    if w in ("TB", "TC", "TF") and not k.get("turn"):
        hx, hy = 70 + lean + tilt, 44 + cr + pad; fc = im.getpixel((hx, hy - 13)); fc = fc if fc[3] else (200, 200, 200, 255)
        def brows(kind):
            d.rectangle([hx - 18, hy - 24, hx + 18, hy - 17], fill=fc)
            for s in (-1, 1):
                a, b = {"sad": ((4, -23), (16, -19)), "mad": ((4, -18), (16, -23)), "up": ((4, -23), (16, -23))}[kind]
                d.line([(hx + s * a[0], hy + a[1]), (hx + s * b[0], hy + b[1])], fill=DK, width=3)
        eyes = [(hx - 10, hy - 7), (hx + 10, hy - 7)]
        if ex == "joy":  # olhos ^^ de alegria
            for ex_, ey in eyes: d.ellipse([ex_ - 9, ey - 9, ex_ + 9, ey + 8], fill=fc); d.arc([ex_ - 7, ey - 2, ex_ + 7, ey + 10], 200, 340, fill=DK, width=3)
            brows("up")
        elif ex in ("sad", "worry"):
            for ex_, ey in eyes: d.chord([ex_ - 8, ey - 8, ex_ + 8, ey + 7], 200, 340, fill=fc); d.line([(ex_ - 7, ey - 4), (ex_ + 7, ey - 4)], fill=DK)
            brows("sad")
            if w != "TC": mz = im.getpixel((hx - 13, hy + 6)); d.rectangle([hx - 12, hy + 11, hx + 12, hy + 21], fill=mz); d.arc([hx - 8, hy + 13, hx + 8, hy + 25], 200, 340, fill=DK, width=2)
        elif ex == "det":  # determinado / focado
            for ex_, ey in eyes: d.chord([ex_ - 8, ey - 8, ex_ + 8, ey + 7], 180, 360, fill=fc); d.line([(ex_ - 8, ey), (ex_ + 8, ey)], fill=DK, width=2)
            brows("mad")
        elif ex == "wow": brows("up")
        if bl or ex == "joy" and bl is None:
            for s in (-1, 1):
                for i in range(3): d.line([(hx + s * 21 - 5 + i * 4, hy + 10), (hx + s * 21 - 3 + i * 4, hy + 6)], fill=(255, 90, 140, 255), width=2)
        if sw_:
            x_, y_ = hx + 24, hy - 16 + int(sw_ * 3) % 6; d.polygon([(x_, y_ - 6), (x_ - 4, y_ + 2), (x_ + 4, y_ + 2)], fill="#9ad8ff"); d.ellipse([x_ - 4, y_ - 1, x_ + 4, y_ + 6], fill="#9ad8ff"); d.point((x_ - 1, y_ + 1), fill="#ffffff")
    if fing is not None and w == "TF":  # dedos da contagem (mão direita erguida)
        n, hxp, hyp = fing; B = C5.TP["freddy"]["b"]; hyp += pad
        for i in range(3):
            fx = hxp - 7 + i * 5; up = i < n
            d.rounded_rectangle([fx - 1, hyp - (17 if up else 9), fx + 4, hyp - 2], 2, fill=B[1], outline=DK)
            if up: d.line([(fx + 1, hyp - 15), (fx + 1, hyp - 12)], fill=B[2])
    return im
K._spr = _spr8
# ---------- SUPER CUPCAKE refinado ----------
def big_cup8(d, x, s=1., opn=0., part="all", tiers=3, cherry=1, lights=None):
    def P(px, py): return (x + px * s, FL - py * s)
    if part in ("all", "wrap"):
        d.ellipse([x - 74 * s, FL - 5 * s, x + 74 * s, FL + 5 * s], fill=(0, 0, 0, 80))
        n = 16
        for i in range(n):
            a0, a1 = i / n, (i + 1) / n; m = math.sin(math.pi * (a0 + a1) / 2); sh_ = .62 + .38 * m
            base = (64, 200, 208) if i % 2 == 0 else (255, 150, 200); c = tuple(int(v * sh_) for v in base)
            d.polygon([P(lerp(-55, 55, a0), 0), P(lerp(-55, 55, a1), 0), P(lerp(-64, 64, a1), 70), P(lerp(-64, 64, a0), 70)], fill=c)
            d.line([P(lerp(-55, 55, a0), 0), P(lerp(-64, 64, a0), 70)], fill=(20, 70, 80))
            if 5 <= i <= 7: d.line([P(lerp(-55, 55, a0) + 3, 4), P(lerp(-64, 64, a0) + 3, 66)], fill=(255, 255, 255, 120))
        d.polygon([P(-55, 0), P(55, 0), P(64, 70), P(-64, 70)], outline="#0a3a40")
        d.rectangle([x - 67 * s, FL - 79 * s, x + 67 * s, FL - 69 * s], fill="#e8b828", outline="#6a4a08"); d.line([(x - 66 * s, FL - 77 * s), (x + 66 * s, FL - 77 * s)], fill="#fff0a0")
        for j in range(11):
            bx = x + lerp(-60, 60, j / 10) * s; on = lights is None or (j + int(lights * 8)) % 2 == 0
            d.ellipse([bx - 2.5 * s, FL - 76.5 * s, bx + 2.5 * s, FL - 71.5 * s], fill="#fff6b0" if on else "#9a7a20")
        for e_ in (-1, 1):  # rostinho fofo na forminha
            ex_, ey = x + e_ * 20 * s, FL - 44 * s; d.ellipse([ex_ - 8 * s, ey - 9 * s, ex_ + 8 * s, ey + 9 * s], fill="#ffffff", outline="#1a1020", width=2)
            d.ellipse([ex_ - 4 * s, ey - 3 * s, ex_ + 4 * s, ey + 6 * s], fill="#1a1020"); d.ellipse([ex_ - 3 * s, ey - 2 * s, ex_ - 1 * s, ey], fill="#ffffff")
            d.ellipse([x + e_ * 34 * s - 6 * s, FL - 33 * s, x + e_ * 34 * s + 6 * s, FL - 28 * s], fill="#ff6aa0")
        d.arc([x - 9 * s, FL - 36 * s, x + 9 * s, FL - 24 * s], 20, 160, fill="#1a1020", width=2)
    if part in ("all", "lid"):
        W, Hh = int(150 * s) + 2, int(116 * s) + 2; lid = Image.new("RGBA", (W, Hh)); ld = ImageDraw.Draw(lid); c = W / 2; yr = Hh - 16 * s
        PK, PL, PD = "#ff8ac0", "#ffc4e0", "#c84a88"
        if tiers >= 1:
            for j in range(8):  # pingos sobre a borda
                r_ = rr(40 + j); dx_ = lerp(-60, 60, j / 7) * s; ln = (5 + 9 * r_.random()) * s
                ld.rounded_rectangle([c + dx_ - 4 * s, yr - 4 * s, c + dx_ + 4 * s, yr + ln], int(3 * s), fill=PK); ld.ellipse([c + dx_ - 2 * s, yr + ln - 4 * s, c + dx_, yr + ln - 1 * s], fill=PL)
        geo = [(70, 0, 22), (54, 20, 20), (36, 38, 18)]
        for t_, (rw, up, hh) in enumerate(geo[:tiers]):
            box = [c - rw * s, yr - (up + hh) * s, c + rw * s, yr - up * s + 6 * s]
            ld.ellipse([box[0], box[1] + 3 * s, box[2], box[3] + 2 * s], fill=PD); ld.ellipse(box, fill=PK, outline="#7a1a50", width=2)
            ld.arc([box[0] + 6 * s, box[1] + 3 * s, box[2] - 6 * s, box[3] - 4 * s], 200, 300, fill=PL, width=max(2, int(3 * s)))
            for j in range(int(rw / 5)):  # granulado
                r_ = rr(t_ * 50 + j); px_, py_ = c + r_.uniform(-.8, .8) * rw * s, yr - (up + r_.uniform(.25, .85) * hh) * s; a_ = r_.uniform(0, 3.14)
                ld.line([(px_, py_), (px_ + 4 * s * math.cos(a_), py_ + 4 * s * math.sin(a_))], fill=r_.choice(["#ffd040", "#40c0ff", "#ffffff", "#80e060", "#b070ff"]), width=max(1, int(2 * s)))
        if tiers >= 3: ld.polygon([(c - 10 * s, yr - 52 * s), (c + 10 * s, yr - 52 * s), (c + 2 * s, yr - 66 * s)], fill=PK, outline="#7a1a50")
        if cherry:
            cy_ = yr - (70 if tiers >= 3 else 20 + 20 * tiers) * s; ld.arc([c, cy_ - 16 * s, c + 14 * s, cy_ + 2 * s], 180, 270, fill="#2a8a30", width=max(2, int(2 * s)))
            ld.ellipse([c - 8 * s, cy_ - 7 * s, c + 8 * s, cy_ + 8 * s], fill="#e0183a", outline="#6a0010", width=2); ld.ellipse([c - 5 * s, cy_ - 4 * s, c - 1 * s, cy_], fill="#ffffff")
        ox, oy = 70 * opn * s, -110 * ei(opn) * s; a = int(255 * cl(1 - (opn - .6) / .4, 0, 1)) if opn > .6 else 255
        if opn: lid = lid.rotate(-35 * opn, resample=Image.NEAREST, expand=True)
        if a < 255: g = np.array(lid); g[..., 3] = (g[..., 3] * a / 255).astype(np.uint8); lid = Image.fromarray(g, "RGBA")
        return lid, (int(x - lid.width / 2 + ox), int(FL - 72 * s - (Hh - 16 * s) - (lid.height - Hh) / 2 + oy))
K.big_cup = big_cup8
def comp(im, sp, pos):
    x, y = pos; cx0, cy0 = max(0, -x), max(0, -y)
    if cx0 >= sp.width or cy0 >= sp.height: return
    im.alpha_composite(sp.crop((cx0, cy0, sp.width, sp.height)), (x + cx0, y + cy0))
def layer8(im, items):
    d = ImageDraw.Draw(im, "RGBA")
    for it in items:
        if isinstance(it, tuple):
            if it[1] >= 1: continue
            lid, pos = big_cup8(d, it[2], it[3], it[1], "lid", *it[4:]); comp(im, lid, pos); d = ImageDraw.Draw(im, "RGBA")
        else: it(d)
K.layer = layer8
# ---------- props ----------
def mallet(d, hx, hy, ang):  # martelo de madeira; ang em graus (0 = cabeça para a frente)
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); ex, ey = hx + ux * 20, hy + uy * 20
    d.line([(hx - ux * 4, hy - uy * 4), (ex, ey)], fill="#6a3a12", width=4); px, py = -uy, ux
    d.polygon([(ex + px * 8 - ux * 5, ey + py * 8 - uy * 5), (ex + px * 8 + ux * 5, ey + py * 8 + uy * 5), (ex - px * 8 + ux * 5, ey - py * 8 + uy * 5), (ex - px * 8 - ux * 5, ey - py * 8 - uy * 5)], fill="#b07a3a", outline="#3a1a08")
def piping(d, hx, hy, sq_, tip):  # saco de confeitar
    d.polygon([(hx - 9 - sq_, hy - 6), (hx + 9 + sq_, hy - 6), tip], fill="#f4f0ff", outline="#4a3a6a"); d.rectangle([hx - 9 - sq_, hy - 9, hx + 9 + sq_, hy - 5], fill="#ff8ac0")
    d.polygon([(tip[0] - 3, tip[1] - 4), (tip[0] + 3, tip[1] - 4), tip], fill="#c0c0c8")
def marker(d, hx, hy): d.line([(hx - 2, hy - 2), (hx - 9, hy - 10)], fill="#1a1a20", width=4); d.point((hx - 10, hy - 11), fill="#e02a2a")
def switchbox(d, x, y, st):
    d.rectangle([x - 16, y - 14, x + 16, y + 14], fill="#5a5a66", outline="#1a1a20", width=2)
    for i, on in enumerate(st): lx = x - 10 + i * 10; d.rectangle([lx - 2, y - 8, lx + 2, y + 8], fill="#1a1a20"); d.rectangle([lx - 3, (y - 9) if on else (y + 3), lx + 3, (y - 3) if on else (y + 9)], fill=("#ff6ab0", "#6ac8ff", "#ffe070")[i] if on else "#c0c0c8")
def spots3(im, st, t, cols=((255, 120, 170), (120, 200, 255), (255, 240, 160))):
    L = Image.new("RGBA", im.size); d = ImageDraw.Draw(L)
    for i, x in enumerate((300, 405, 510)):
        if st[i] <= 0: continue
        sw = 40 * math.sin(t * 1.3 + i * 2); d.polygon([(x - 6, 20), (x + 6, 20), (x + sw + 60, FL + 10), (x + sw - 60, FL + 10)], fill=cols[i] + (int(52 * st[i]),))
        d.ellipse([x - 9, 12, x + 9, 28], fill=cols[i] + (int(220 * st[i]),))
    im.alpha_composite(L)
def star(d, x, y, r, col="#fff6a0"):
    pts = [(x + (r if i % 2 == 0 else r * .4) * math.cos(-math.pi / 2 + i * math.pi / 5), y + (r if i % 2 == 0 else r * .4) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]; d.polygon(pts, fill=col)
def crumbs(d, x, y, t):
    for i in range(4): ph = (t * 2 + i / 4) % 1; d.rectangle([x + (i - 2) * 4, y + ph * 30, x + (i - 2) * 4 + 2, y + ph * 30 + 2], fill="#ff8ac0" if i % 2 else "#3ac0c8")
def veins(d, x, y, k=1.):
    for s in (-1, 1): d.line([(x + s * 3, y), (x + s * 8, y - 5)], fill="#ff3040", width=2); d.line([(x + s * 3, y - 5), (x + s * 8, y)], fill="#ff3040", width=2)
def steam(d, x, y, t):
    for j in range(2): ph = (t * 2 + j * .5) % 1; d.ellipse([x - 8 + 16 * j - ph * 6, y - ph * 40, x + 4 + 16 * j, y + 10 - ph * 40], fill=(220, 220, 230, int(200 * (1 - ph))))
def wire_shake(t, a=2): return int(a * math.sin(t * 40))
# ---------------- CENAS ----------------
def S2(s):  # A REJEIÇÃO
    act, back, front = [], [], []; u = s; t = VT[0]
    bx, bst, bb_, _ = walk(u, [(0, 330), (.7, 252)]); bkw = dict(step=bst, mood="smile", crouch=bob(u), pose="gtr", ph=0, fr=0, mr=1)
    if bt(u, .7, 1.1): bkw.update(lean=-2, tilt=5, crouch=-2, ex="wow")
    if bt(u, 1.1, 3.75): bkw.update(ph=int(t * 8) % 4, fr=int(t * 2.5) % 4, tilt=int(3 * math.sin(t * 8)), crouch=bob(u) + (1 if int(t * 4) % 2 else 0), ex="joy")  # toca de olhos fechados, apaixonado
    if u >= 2.3: bkw.update(mr=0, ext=q(ease((u - 2.3) / .35), 8), lean=3 if u > 2.6 else 0)  # sem parar de tocar, tira a rosa da boca e entrega
    if bt(u, 2.3, 2.95): bkw.update(ex=None, blush=1)  # abre os olhos, cheio de esperança
    if bt(u, 3.75, 4.2): bkw.update(ph=0, ex="wow", mood="shock", tilt=0)  # abre os olhos... ela sumiu
    if u >= 3.9: bkw.update(ph=0, tilt=-4, ears=1, crouch=5, lean=1, ext=q(1 - .4 * ease((u - 4.1) / .5), 8))
    if u >= 4.2: bkw.update(ex="sad", mood="smile")
    if u >= 4.4: ty = FL - 141 + 5 + ((u - 4.4) * 1.6 % 1) * 45; front.append(lambda d: d.ellipse([bx - 15, ty, bx - 10, ty + 7], fill="#8ad0ff"))
    act.append(A("TB", bx, -1, bb_, **bkw))
    if u >= 4.3: hx, hy = bx - 4 - 24, FL - 120; front.append(lambda d: d.ellipse([hx + 4 * math.sin(u * 9), hy + 60 * ((u - 4.3) / .7), hx + 4 + 4 * math.sin(u * 9), hy + 4 + 60 * ((u - 4.3) / .7)], fill="#d02040"))
    if u >= 4.2: front.append(lambda d: gloom(d, bx, FL - 225, u))
    # TOY CHICA: tímida, encantada, distraída pelo cupcake, pega e sai comendo
    cx_, cst, cb, cvx = walk(u, [(0, 150), (3.2, 150), (3.55, 126), (3.75, 126), (5.0, -90)]); tf = 1 if u < 2.9 else -1
    sway = 3 * math.sin(t * 2.2); ckw = dict(step=cst, mood="smile", crouch=bob(u, 2), tilt=int(sway) if bt(u, 1.1, 2.5) else 0)
    ckw["arm"] = pose((-6, 114), (8, 112), "chica")  # mãos juntas, tímida
    if bt(u, 1.1, 2.5): ckw.update(blush=1)
    if bt(u, 2.5, 2.85): ckw.update(love=1, blush=1, arm=pose((-7, 74), (7, 74), "chica"), tilt=4)
    if bt(u, 2.85, 3.05): ckw.update(mood="shock", ex="wow", arm=pose((-14, 84), (14, 84), "chica"))
    if bt(u, 3.05, 3.55): ckw.update(love=1, arm=pose((-7, 74), (7, 74), "chica"), tilt=int(3 * math.sin(t * 6)))
    grab = u >= 3.66
    if bt(u, 3.45, 3.66): k_ = ease((u - 3.45) / .21); ckw.update(arm=pose((-10, 112), (lerp(30, 54, k_), lerp(100, 126, k_)), "chica"), crouch=int(6 * k_), lean=3)
    if grab:
        eat = (t * 1.2) % 1 < .35 and u > 3.8; rh = (22, 74) if eat else (34, 108)
        ckw.update(arm=pose((-38, 124), rh, "chica"), ex="joy", jaw=3 if eat and (t * 8) % 1 < .5 else 0, blush=None)
        hxw, hyw = hw(cx_, tf, cb, rh, ckw["crouch"]); front.append(lambda d: small_cup(d, hxw, hyw + 4))
        if eat: front.append(lambda d: crumbs(d, hxw, hyw - 6, t))
    act.append(A("TC", cx_, tf, cb, **ckw))
    if not grab: back.append(lambda d: small_cup(d, 75, FL - 52))
    if bt(u, 2.85, 3.3): front.append(lambda d: [sparks(d, 75, FL - 66, ((u - 2.85) * 2) % 1, i, 6, (255, 240, 140)) for i in range(2)]); front.append(lambda d: icon(d, "!", cx_, FL - 218, "#ff4060", u - 2.9) if u < 3.05 else None)
    if bt(u, 3.05, 3.7): front.append(lambda d: think(d, cx_ - 4, FL - 222, lambda d: (cupmini(d, cx_ - 8, FL - 214, .55), heart(d, cx_ + 10, FL - 236, 5)), u - 3.05)); front.append(lambda d: d.ellipse([cx_ - 7, FL - 150 + ((u * 3) % 1) * 12, cx_ - 4, FL - 145 + ((u * 3) % 1) * 12], fill="#c8f0ff"))
    if bt(u, 1.1, 3.9): front.append(lambda d: notes_(d, bx - 30, FL - 120, u))
    cam = ckeys(u, [(0, 205, 1.5, None), (2.9, 205, 1.5, None), (2.91, 115, 2.3, FL - 120), (3.3, 115, 2.3, FL - 120), (3.31, 160, 1.4, None), (3.95, 160, 1.4, None), (3.96, 245, 2.4, FL - 150), (5, 245, 2.6, FL - 150)])
    return dict(bg=(0., True, 0.), act=act, back=back, front=front, cam=cam)
def S3g(u):  # o Toy Bonnie acena, chama os amigos e puxa o pano do quadro
    act, back, front = [], [], []; t = VT[0]
    back.append(lambda d: board(d, 735, [], -9, cover=1 - ease((u - 1.05) / .25) if u > 1.05 else 1.))
    if u < 1.0: tb = dict(arm=pose((-40, 126), (46 + 6 * math.sin(t * 12), 40)), ex="joy")  # acena: "vem!"
    else: k_ = ease((u - 1.0) / .2); tb = dict(arm=pose((-36, 110), (lerp(40, 64, k_), lerp(60, 96, k_))), lean=int(4 * k_), mood="shock" if u > 1.1 else "smile")
    act.append(A("TB", 640, -1 if u < 1.0 else 1, 0, crouch=bob(u), **tb))
    for i, (w, x) in enumerate(SEAT):
        xx, st_, bb2, vx = walk(u, [(0, x - 230 - i * 20), (.15 + i * .08, x - 230 - i * 20), (1.0 + i * .05, x)]); kw = dict(step=st_)
        if w == "WX": kw.update(arm=_fox_swing(t, st_))
        elif w == "TF": kw.update(arm=swing(t), ex="joy" if u < .6 else "wow")
        else: kw.update(arm=swing(t, 5) if w == "WF" else pose((-38, 120), (38, 120)))
        act.append(A(w, xx, 1, bb2, z=1, **kw))
    xx, st_, bb2, vx = walk(u, [(0, 300), (.2, 300), (1.05, 345)]); act.append(A("BB", xx, 1, bb2, z=2, step=st_, arms="up", balloon=False, mouth="open"))
    if bt(u, .05, .7): front.append(lambda d: icon(d, "!", 640, FL - 222, "#ff4060", u - .05))
    return dict(bg=(0., True, 0.), act=act, back=back, front=front, cam=ckeys(u, [(0, 560, 1.15, None), (1.3, 600, 1.2, None)]))
def _fox_swing(t, st_): s_ = math.sin(t * 6) * (1 if st_ else 0); return ((-38 + 4 * s_, 102), (-44 + 6 * s_, 120), (38 - 4 * s_, 100), (44 - 6 * s_, 118))
def S3(s):  # REUNIÃO SECRETA: o Bonnie desenha, o Toy Freddy tem a IDEIA, todos comemoram, o Withered Bonnie se enche de ciúme
    u = s - 5; t = VT[0]
    if u < 1.3: return S3g(u)
    u = (u - 1.3) * 5 / 3.7; act, back, front = [], [], []
    items = [("chica", .2), ("cup", .8), ("gui", 1.3), ("heart", 1.8), ("bonnie", 4.0)]
    back.append(lambda d: board(d, 735, items, u))
    draw = bt(u, 0, 1.4) or bt(u, 2.0, 3.2)
    if draw: rh = (60 + 3 * math.sin(t * 19), 66 + 9 * math.sin(t * 7)); tb = dict(arm=pose((-38, 118), rh), lean=3, ex="det")
    elif bt(u, 1.4, 2.0): tb = dict(arm=pose((-38, 118), (40, 104)), ex="wow", tilt=-4)  # olha para o Freddy
    else: tb = dict(arm=pose((-44, 46 + 4 * math.sin(t * 14)), (44, 46 - 4 * math.sin(t * 14))), ex="joy")
    act.append(A("TB", 640, 1, 0, mood="smile", crouch=bob(u), tilt=tb.pop("tilt", 2), **tb))
    if draw: hxw, hyw = hw(640, 1, 0, rh); front.append(lambda d: marker(d, hxw + 6, hyw))
    cheer = bt(u, 3.2, 3.9); jy = -int(14 * abs(math.sin((u - 3.2) * 9))) if cheer else 0; wave = math.sin(t * 14)
    for i, (w, x) in enumerate(SEAT):
        kw = dict(crouch=bob(u, i))
        if w == "TF":
            if bt(u, 1.35, 1.5): kw.update(mood="shock", ex="wow", arm=pose((-40, 126), (40, 120)))
            elif bt(u, 1.5, 2.0): kw.update(ex="joy", arm=pose((-40, 126), (36, 30)), blush=0)  # dedo pra cima: "tive uma ideia!"
            elif bt(u, 2.0, 3.2): p_ = (t * 1.5) % 1 < .5; kw.update(ex="det", arm=pose((-40, 120), (60, 72) if p_ else (52, 60)))  # explica apontando o quadro
            elif cheer: kw.update(ex="joy", arm=pose((-44, 44 + 4 * wave), (44, 44 - 4 * wave)))
            else: kw.update(arm=pose((-40, 126), (40, 126)))
            if bt(u, 1.5, 2.0): hxw, hyw = hw(x, 1, 0, (36, 30), kw["crouch"]); front.append(lambda d, hx_=hxw, hy_=hyw: d.rounded_rectangle([hx_ - 2, hy_ - 16, hx_ + 3, hy_ - 4], 2, fill=C5.TP["freddy"]["b"][1], outline=DK))
        elif w == "WX": kw.update(arm=((-38, 70), (-44, 46 + 4 * wave), (38, 70), (44, 46 - 4 * wave)) if cheer else ((-38, 102), (-44, 120), (38, 100), (44, 118)), lean=4 if cheer else 0, jaw=10 if cheer else 6)
        elif w == "WF":
            if bt(u, 1.1, 1.6): kw.update(arm=pose((-40, 126), (24 + 3 * math.sin(t * 20), 30)), tilt=-4)  # coça a cabeça: "hã?"
            elif cheer: kw.update(arm=pose((-44, 44 + 4 * wave), (44, 44 - 4 * wave)), eyes="closed", jaw=4)
            else: kw.update(arm=pose((-40, 126), (40, 126)))
        else:  # WC
            if bt(u, 1.1, 1.6): kw.update(arm=pose((-36, 118), (36, 118)), tilt=5)
            elif cheer: kw.update(arm=pose((-44, 48 + 4 * wave), (44, 48 - 4 * wave)), eyes="closed", jaw=4)
            else: kw.update(arm=pose((-36, 116), (36, 118)))
        act.append(A(w, x, 1, jy, z=1, **kw))
    act.append(A("BB", 345, 1, 0, z=2, arms="up" if cheer else "hold", jump=-jy if cheer else 0, balloon=False, mouth="open" if cheer else "smile", eyes="closed" if cheer else "normal"))
    if bt(u, 1.1, 1.5): front.append(lambda d: [icon(d, "?", x, FL - 212, "#ffe040", u - 1.1) for x in (452, 504)])
    if bt(u, 1.35, 2.0): front.append(lambda d: bulb(d, 545, FL - 226, u - 1.35))
    if bt(u, 1.5, 2.0): front.append(lambda d: think(d, 596, FL - 262, lambda d: (cupmini(d, 590, FL - 244, .9), heart(d, 612, FL - 278, 6), heart(d, 570, FL - 276, 4)), u - 1.5))
    if cheer: front.append(lambda d: burst_hearts(d, 500, FL - 200, (u - 3.2) / .7, 10, 4, 80))
    # Withered Bonnie: admira a rosa... vê a comemoração e fecha a cara
    mad = u > 4.4
    wkw = dict(arm=pose((-40, 126), (30, 84)) if not mad else pose((-40, 126), (14, 104)), tilt=3 if not mad else -5, crouch=bob(u, 5), ex="mad" if mad else None)
    act.append(A("WB", 300, 1, 0, **wkw)); hxw, hyw = hw(300, 1, 0, (30, 84) if not mad else (14, 104), wkw["crouch"])
    front.append(lambda d: rose(d, hxw, hyw - 18, -10 if not mad else 70))
    if not mad and bt(u, 3.9, 4.4): front.append(lambda d: heart(d, 318, FL - 196, 5))
    if u > 4.5: front.append(lambda d: steam(d, 292, FL - 205, u))
    if u > 4.6: front.append(lambda d: veins(d, 318, FL - 210))
    cam = ckeys(u, [(0, 712, 1.75, FL - 150), (1.05, 712, 1.75, FL - 150), (1.06, 520, 1.2, None), (1.3, 530, 1.2, None), (1.31, 572, 2.0, FL - 175), (2.0, 572, 2.15, FL - 175), (2.01, 722, 1.75, FL - 150), (3.15, 722, 1.75, FL - 150), (3.16, 500, 1.2, None), (3.9, 500, 1.2, None), (3.91, 735, 1.9, FL - 155), (4.35, 735, 1.9, FL - 155), (4.36, 300, 2.0, FL - 140), (5, 300, 2.3, FL - 145)])
    return dict(bg=(0., True, 0.), act=act, back=back, front=front, cam=cam)
def S4(s):  # PREPARANDO O PLANO — cada amigo com a sua tarefa
    u = s - 10; t = VT[0]; act, back, front = [], [], []; i = min(4, int(u / 2)); v = u - i * 2; cur, light, dk = 0., True, 0.; extra = {}
    if i == 0:  # Withered Freddy martela, Withered Chica confeita, a cereja no topo
        hits = (.25, .6); n = min(3, max(0, int((v - .85) / .22) + 1)) if v > .85 else 0; ch = v > 1.62
        back.append(lambda d: big_cup8(d, 405, 1., part="wrap", lights=t if v > 1.7 else None)); back.append(("lid", 0., 405, 1., n, 1 if ch else 0))
        hk = min([v - h for h in hits if v >= h] + [9]); ph = (v % .35) / .35
        if v < .85:  # martelada: levanta e desce
            sw_ = 1 - ei(cl(hk / .12, 0, 1)) if hk < .12 else ease(cl((hk - .12) / .2, 0, 1)); rh = (lerp(64, 40, sw_), lerp(104, 46, sw_)); ang = lerp(80, -60, sw_)
            act.append(A("WF", 305, 1, 0, arm=pose((-40, 120), rh), lean=3 if hk < .12 else 0, crouch=2 if hk < .1 else 0, eyes="on"))
            hxw, hyw = hw(305, 1, 0, rh); front.append(lambda d: mallet(d, hxw, hyw, ang))
            if hk < .4: front.append(lambda d: (sparks(d, 343, FL - 76, hk / .4, int(hk * 10) + 3, 10), dust(d, 343, FL - 70, hk / .4, 6, 30, 3)))
        elif v < 1.62: act.append(A("WF", 305, 1, 0, arm=pose((-40, 126), (40, 126)), eyes="on", tilt=4))
        else:  # coloca a cereja na ponta dos pés e comemora
            k_ = ease((v - 1.5) / .15); rh = (lerp(40, 62, k_), lerp(80, 16, k_)) if v < 1.7 else (44, 44 + 4 * math.sin(t * 14)); jy = -int(8 * math.sin(math.pi * cl((v - 1.5) / .25, 0, 1)))
            act.append(A("WF", 305, 1, jy, arm=pose((-44, 44 - 4 * math.sin(t * 14)) if v > 1.7 else (-40, 126), rh), eyes="closed" if v > 1.7 else "on", jaw=4 if v > 1.7 else 0))
            if v < 1.62: hxw, hyw = hw(305, 1, jy, rh); front.append(lambda d: (d.ellipse([hxw - 5, hyw - 14, hxw + 5, hyw - 4], fill="#e0183a")))
        if v < .85: act.append(A("WC", 505, -1, 0, arm=pose((-30, 104), (52, 110)), tilt=-3, jaw=wire_shake(t)))  # segura a forminha firme
        elif v < 1.62:  # saco de confeitar: aperta e solta
            sq_ = int(3 * abs(math.sin(t * 12))); rh = (48, 58 + 3 * math.sin(t * 12)); act.append(A("WC", 485, -1, -4, arm=pose((40, 66), rh), lean=4, tilt=-6))
            hxw, hyw = hw(485, -1, -4, rh); tip = (hxw - 22, hyw + 18); front.append(lambda d: piping(d, hxw - 4, hyw, sq_, tip))
            front.append(lambda d: [d.line([(tip[0], tip[1]), (tip[0] - 2, tip[1] + 6)], fill="#ff8ac0", width=3)])
        else: act.append(A("WC", 505, -1, 0, arm=pose((-44, 44 + 4 * math.sin(t * 14)), (44, 44 - 4 * math.sin(t * 14))), eyes="closed", jaw=4))
        for kk in range(n):
            tk = .85 + kk * .22
            if 0 <= v - tk < .3: front.append(lambda d, kk=kk, tk=tk: sparks(d, 405, FL - 90 - kk * 20, (v - tk) / .3, 20 + kk, 8, (255, 160, 210)))
        if ch and v < 2: front.append(lambda d: sparks(d, 405, FL - 150, cl((v - 1.62) / .38, 0, 1), 40, 12, (255, 240, 140)))
        cam = (405, None, 1.25)
    elif i == 1:  # Toy Freddy na caixa de luz: liga, falha, dá um tapa, tudo acende
        st = [1. if v > .35 else 0., 1. if v > .65 else 0., 1. if v > .95 else 0.]
        if bt(v, 1.0, 1.3): st = [((t * 9 + j) % 1 < .4) * 1. for j in range(3)] if v < 1.15 else [0, 0, 0]
        if v > 1.42: st = [1, 1, 1]
        flips = (.3, .6, .9); fk = min([v - f_ for f_ in flips if v >= f_] + [9])
        if v < .25: lh = (-20 + 4 * math.sin(t * 30), 100); tf = dict(arm=pose(lh, (20 - 4 * math.sin(t * 30), 100)), ex="det")  # esfrega as mãos
        elif v < 1.0: j = min(2, int((v - .25) / .3)); lh = (-58 + j * 7 + 0, 84 + (8 if fk < .12 else 0)); tf = dict(arm=pose(lh, (40, 126)), ex="det", tilt=-3)
        elif v < 1.3: tf = dict(arm=pose((-40, 118), (40, 118)), ex="wow", mood="shock", sweat=t)
        elif v < 1.45: k_ = ease((v - 1.3) / .1); tf = dict(arm=pose((lerp(-50, -66, k_), lerp(60, 88, k_)), (40, 126)), ex="det", lean=-3)  # tapa na caixa
        else: tf = dict(arm=pose((-40, 126), (48, 66 + 2 * math.sin(t * 10))), ex="joy", tilt=3)  # joinha
        act.append(A("TF", 340, 1, 0, mood=tf.pop("mood", "smile"), crouch=bob(u), mic=False, **tf))
        back.append(lambda d: switchbox(d, 280, FL - 104, [x_ > 0 for x_ in st])); back.append(lambda d: big_cup8(d, 470, 1., part="wrap", lights=t if v > 1.42 else None)); back.append(("lid", 0., 470, 1.))
        if bt(v, 1.3, 1.5): front.append(lambda d: star(d, 282, FL - 104, 12 * (1 - (v - 1.3) / .2)))
        if v > 1.45: hxw, hyw = hw(340, 1, 0, (48, 66)); front.append(lambda d: d.rounded_rectangle([hxw - 2, hyw - 14, hxw + 3, hyw - 4], 2, fill=C5.TP["freddy"]["b"][1], outline=DK)); front.append(lambda d: sparks(d, 340, FL - 200, ((v - 1.45) * 2) % 1, 7, 8, (255, 240, 140)))
        extra["spots3"] = st; cam = (390, None, 1.3)
    elif i == 2:  # Foxy puxa a corda da cortina: puxa, puxa, enrosca, dá um tranco e cai sentado
        pulls = min(3, int(v / .4)); pk = (v % .4) / .4 if v < 1.2 else 0
        if v < 1.2: cur = .18 * pulls + .18 * ease(pk)
        elif v < 1.5: cur = .54
        else: cur = min(1., .54 + .46 * eo((v - 1.5) / .15))
        ry = 50 + 60 * pk if v < 1.2 else 112
        if v < 1.2:  # mão sobre mão: gancho e mão alternam
            a_, b_ = (lerp(40, 108, pk), lerp(108, 40, pk))
            arm = ((-30, 66), (-30, a_), (30, 66), (30, b_)) if pulls % 2 == 0 else ((-30, 66), (-30, b_), (30, 66), (30, a_)); fx = dict(lean=-2, jaw=2)
        elif v < 1.5: arm = ((-28, 80), (-30, 104), (28, 80), (30, 100)); fx = dict(lean=-10 + wire_shake(t, 2), jaw=0, crouch=4)  # enroscou: força!
        else: arm = ((-38, 70), (-44, 46), (38, 100), (44, 118)) if v > 1.75 else ((-34, 94), (-24, 84), (34, 94), (52, 84)); fx = dict(lean=0, jaw=10)
        fall = bt(v, 1.5, 1.75); ang = 22 * math.sin(math.pi * (v - 1.5) / .25) if fall else 0
        act.append(A("WX", 512, -1, 10 if fall else 0, ang=-ang, arm=arm, **fx))
        hy_rope = FL - 188 + (arm[1][1] if v < 1.2 else 100) + fx.get("crouch", 0)
        front.append(lambda d: d.line([(482, 104), (482 + (0 if v < 1.5 else 10 * math.sin(v * 20)), hy_rope if v < 1.5 else FL - 140)], fill="#c8a050", width=2))
        if bt(v, 1.2, 1.5): front.append(lambda d: d.polygon([(520, FL - 214), (516, FL - 205), (524, FL - 205)], fill="#9ad8ff"))
        if fall: front.append(lambda d: dust(d, 512, FL, (v - 1.5) / .25, 10, 50, 9))
        if v > 1.75: front.append(lambda d: [star(d, 470 + j * 40, FL - 230 + 10 * math.sin(t * 6 + j), 6, "#ffe040") for j in range(3)])
        cam = (450, None, 1.3)
    elif i == 3:  # BB enche balões, sai voando; Foxy corre, pula, engancha o barbante e traz o BB de volta
        nb = min(5, 1 + int(v * 4)) if v > .1 else 0
        if v < .6: up = 0
        elif v < 1.15: up = -int(150 * ease((v - .6) / .5))
        elif v < 1.6: up = -int(150 * (1 - ease((v - 1.15) / .45)))
        else: up = 0
        scared = bt(v, .7, 1.55)
        act.append(A("BB", 560, 1, up, arms=("up" if v > .5 else "hold"), balloon=False, mouth="o" if scared or v < .5 else "open", eyes="normal" if v < 1.6 else "closed", step=q(math.sin(t * 16)) if scared else 0))
        top = FL + up - 175
        for k in range(nb):
            bxx, byy = 560 + (k - nb / 2) * 16, top - 40 - (k % 2) * 14 - 8 * math.sin(v * 3 + k)
            front.append(lambda d, bxx=bxx, byy=byy, k=k: hballoon(d, bxx, byy, 11 if (k < nb - 1 or v > .5) else int(11 * ((v * 4) % 1) + 3), ["#ff3a7a", "#ff6ab0", "#ff2a4a"][k % 3], 560, top + 18))
        if v > .85:
            if v < 1.0: fx_, fst, fb, _ = walk(v, [(.85, 720), (1.0, 612)]); fy = 0; arm = _fox_swing(t, 1); jaw = 8
            elif v < 1.15: fx_ = 612; fst = 0; fy = -int(50 * math.sin(math.pi * (v - 1.0) / .15)); arm = ((-38, 70), (-44, 36), (38, 100), (44, 118)); jaw = 8  # pula com o gancho no barbante
            elif v < 1.6: fx_ = 612; fst = 0; fy = 0; k2 = ((v - 1.15) / .15) % 1; arm = ((-34, 70), (-40, lerp(40, 100, k2)), (34, 70), (40, lerp(100, 40, k2))); jaw = 2  # puxa de volta
            else: fx_ = 600; fst = 0; fy = 0; arm = ((-38, 70), (-44, 46), (38, 70), (40, 40)); jaw = 10  # bate aqui!
            act.append(A("WX", fx_, -1, fy, step=fst if v < 1.0 else 0, lean=8 if v < 1.0 else (-6 if bt(v, 1.15, 1.6) else 0), run=v < 1.0, arm=arm, jaw=jaw))
            if v > 1.0 and v < 1.6: hxw, hyw = hw(fx_, -1, fy, arm[1]); front.append(lambda d: d.line([(hxw, hyw), (560, top + 18)], fill="#e0e0e0", width=1))
            if v > 1.6 and v < 1.8: front.append(lambda d: star(d, 584, FL - 150, 14 * eo((v - 1.6) / .2), "#fff6a0"))
        if bt(v, .7, 1.4): front.append(lambda d: [d.line([(560 + j * 8 - 8, top + 150 + 6 * math.sin(t * 30 + j)), (560 + j * 8 - 8, top + 156 + 6 * math.sin(t * 30 + j))], fill="#ffffff") for j in range(3)])
        cam = (590, (FL + up - 90) if v > .6 else None, 1.35)
    else:  # Toy Bonnie ensaia; o Withered Bonnie esconde a rosa atrás das costas
        g = 1 + int(t * 8) % 4; slip = bt(v, 1.0, 1.4)
        act.append(A("TB", 405, -1, 0, guitar=g, fr=int(t * 3) % 4, up=1 if bt(v, .5, 1.0) or v > 1.6 else 0, lean=8 if bt(v, .5, 1.0) else 0, tilt=5 if v > 1.4 else 0, mood="shock" if slip else "smile",
                     ex="wow" if slip else ("joy" if v > 1.4 else "det"), sweat=t if slip else 0, ang=-18 * math.sin(math.pi * (v - 1.0) / .4) if slip else 0))
        if bt(v, 0, .5) or v > 1.4: front.append(lambda d: notes_(d, 380, FL - 120, u))
        hide = ease((v - 1.1) / .4); rh = (lerp(30, -4, hide), lerp(84, 120, hide)); mad = v > .6
        act.append(A("WB", 240, 1, 0, arm=pose((-40, 126), rh), tilt=-4, crouch=bob(u), ex="mad" if mad else None, step=q(math.sin(t * 10)) * .3 if v > 1.5 else 0))
        hxw, hyw = hw(240, 1, 0, rh)
        (back if hide > .6 else front).append(lambda d: rose(d, hxw, hyw - 18, -10 + 60 * hide))
        if mad: front.append(lambda d: steam(d, 232, FL - 205, v))
        if v > 1.5: front.append(lambda d: veins(d, 258, FL - 212))
        cam = (325, None, 1.15)
    out = dict(bg=(cur, light, dk), act=act, back=back, front=front, cam=cam)
    if "spots3" in extra: out["spots3"] = extra["spots3"]
    return out
def S5(s):  # A GRANDE SURPRESA
    u = s - 20; t = VT[0]; act, back, front = [], [], []; opn = ease((u - 5.2) / .5) if u > 5.2 else 0.; lit = u > 5.4
    cx_, cst, cb, _ = walk(u, [(0, 110), (1.6, 300), (2.4, 320)])
    ckw = dict(step=cst, mood="smile", crouch=bob(u), arm=pose((-6, 114), (8, 112), "chica"))
    if bt(u, 1.6, 2.2): ckw.update(ex="worry", arm=pose((-34, 118), (26, 70), "chica"), tilt=4)  # "o que é isso?"
    if bt(u, 2.2, 5.2): ckw.update(love=1, arm=pose((-7, 74), (7, 74), "chica"), blush=1, tilt=int(3 * math.sin(t * 3)))  # encantada com o cupcake gigante
    if u > 5.2: ckw.update(mood="shock", ex="wow", arm=pose((-14, 84), (14, 84), "chica"))
    if u > 6.4: ckw.update(mood="smile", ex=None, love=1, blush=1, arm=pose((-7, 74), (7, 74), "chica"))
    jy = -int(26 * math.sin(math.pi * (u - 5.4) / .4)) if bt(u, 5.4, 5.8) else 0
    act.append(A("TC", cx_, 1, cb + jy, **ckw))
    # TOY FREDDY: a contagem com os dedos (3, 2, 1) e aponta para o BB
    n = 3 - int(cl((u - 3.0) / .6, 0, 2.99)); ck = ((u - 3.0) % .6) / .6
    if bt(u, 3.0, 4.6):
        rh = (36, 34 - int(4 * (1 - eo(cl(ck * 4, 0, 1))))); tfk = dict(arm=pose((-40, 120), rh), ex="det", crouch=8 + (2 if ck < .15 else 0), tilt=-3 if ck < .5 else 2)
        tfk["fing"] = (n, 70 + rh[0], rh[1] + 8 + tfk["crouch"])
    elif bt(u, 4.6, 5.2): tfk = dict(arm=pose((-40, 120), (62, 72)), ex="det", crouch=8)  # "AGORA!"
    elif u > 5.2: tfk = dict(arm=pose((-44, 48 + 4 * math.sin(t * 14)), (44, 48 - 4 * math.sin(t * 14))), ex="joy", crouch=0)
    else: tfk = dict(arm=pose((-14, 100), (14, 100)), ex="det", crouch=8)  # escondido, ansioso
    act.append(A("TF", 240, 1, 0, mood="smile", mic=False, z=2, **tfk))
    bbk = dict(arms="grab" if bt(u, 3.0, 5.4) else "hold", mouth="o" if bt(u, 3.0, 4.85) else "smile", eyes="normal")
    if bt(u, 4.85, 5.4): bbk.update(arms=((-14, 104), (40, 96)), mouth="open", jump=int(8 * math.sin(math.pi * (u - 4.85) / .55)))
    if u > 5.4: bbk.update(arms="up", mouth="open", eyes="closed")
    act.append(A("BB", 528, -1 if u < 4.8 else 1, 0, balloon=False, **bbk))
    back.append(lambda d: lever_box(d, 552, ease((u - 4.85) / .3) if u > 4.85 else 0.))
    back.append(lambda d: big_cup8(d, 405, 1., opn, part="wrap", lights=t if lit else None))
    if u > 5.25:
        ty = int(lerp(200, 40, eo((u - 5.25) / .45))); act.append(A("TB", 405, -1, ty, z=1.5, guitar=(1 + int(t * 8) % 4) if u > 5.7 else 1, up=1 if u > 5.6 else 0, mood="smile", ex="joy" if u > 5.8 else None, clip=FL - 66))
        front.append(lambda d: big_cup8(d, 405, 1., opn, part="wrap", lights=t if lit else None))
    front.append(("lid", opn, 405, 1.))
    if bt(u, 1.6, 2.2): front.append(lambda d: icon(d, "?", cx_, FL - 214, "#ffe040", u - 1.6))
    if bt(u, 3.0, 4.6): front.append(lambda d: [sparks(d, 276, FL - 200, ck * 1.5, int(u * 3), 6, (255, 240, 140))] if ck < .5 else None)
    if u > 5.2: front.append(lambda d: confetti(d, 405, FL - 150, (u - 5.2) / 1.6, 60, 2))
    if u > 5.4:
        for k in range(6): front.append(lambda d, k=k: hballoon(d, 290 + k * 46, FL - 40 - (u - 5.4) * (90 + k * 14) % 400, 10, ["#ff3a7a", "#ff6ab0", "#ff2a4a"][k % 3]))
    if bt(u, 5.5, 6.4): front.append(lambda d: icon(d, "!", cx_, FL - 220, "#ff4060", u - 5.5))
    cam = ckeys(u, [(0, 170, 1.4, None), (1.6, 330, 1.35, None), (2.6, 360, 1.35, None), (2.61, 528, 2.3, FL - 140), (3.0, 528, 2.3, FL - 140), (3.01, 262, 2.5, FL - 165), (4.8, 262, 2.7, FL - 165),
                    (4.81, 540, 2.2, FL - 110), (5.2, 540, 2.2, FL - 110), (5.21, 380, 1.15, None), (8, 380, 1.3, None)])
    return dict(bg=(0., lit, 0. if lit else .35), act=act, back=back, front=front, cam=cam, spots=(1. if lit else 0., ((255, 120, 170), (255, 240, 160), (120, 200, 255))))
def S6(s):  # A CONQUISTA
    u = s - 28; t = VT[0]; act, back, front = [], [], []; cur = ease((u - .3) / 1.0)
    back.append(lambda d: big_cup8(d, 470, 1., part="wrap", lights=t))
    if u < .4: tx, ty = lerp(470, 430, ease(u / .4)), int(40 - 120 * math.sin(math.pi * u / .4) * .5)
    else: tx, ty = 430, 0
    fin = bt(u, 6.8, 7.4); hold = u > 7.4
    if not hold:
        tkw = dict(guitar=1 + int(t * 8) % 4, fr=int(t * 2) % 4, up=1 if fin else 0, lean=8 if fin else 0, mood="smile", crouch=bob(u) + (1 if int(t * 4) % 2 else 0), ex="joy" if (u % 2) < 1.3 else None)
    else: tkw = dict(arm=pose((-40, 126), (36, 112)), mood="smile", ex=None, blush=1, crouch=0)
    wob = 12 * math.sin((u - 6.8) * 14) * (1 - ease((u - 6.8) / .9)) if fin else 0
    act.append(A("TB", tx, -1, ty, z=1.5, ang=wob, **tkw))
    cx_, cst, cb, _ = walk(u, [(0, 330), (7.0, 330), (7.5, 362)])
    laugh = bt(u, 1.4, 6.8); clap = bt(u, 3.0, 4.4); cp = abs(math.sin(t * math.pi * 2))
    ckw = dict(step=cst, crouch=bob(u), mood="smile", tilt=int(4 * math.sin(t * 10)) if laugh else 0, arm=pose((-6, 114), (8, 112), "chica"))
    if laugh: ckw.update(ex="joy", jaw=3 if (t * 6) % 1 < .5 else 0, arm=pose((-10, 110), (24, 72), "chica"))  # risadinha com a mão no bico
    if clap: ckw.update(arm=pose((-4 - 12 * cp, 92), (4 + 12 * cp, 92), "chica"))
    if bt(u, 6.8, 7.4): ckw.update(ex=None, love=1, blush=1, arm=pose((-7, 74), (7, 74), "chica"))
    if hold: ckw.update(ex=None, love=1, blush=1, arm=pose((-40, 124), (36, 112), "chica"))
    act.append(A("TC", cx_, 1, cb - (int(3 * abs(math.sin(t * 12))) if laugh else 0), **ckw))
    wv = math.sin(t * 7)
    act.append(A("TF", 250, 1, -int(10 * abs(math.sin(t * 7))), arm=pose((-44 - 6 * wv, 50 + 10 * wv), (44 - 6 * wv, 50 - 10 * wv)), mood="smile", ex="joy", mic=False, z=.9))
    act.append(A("WF", 185, 1, 0, z=.8, step=q(math.sin(t * 6)), arm=pose((-44, 60 + 16 * wv), (44, 60 - 16 * wv)), eyes="closed", jaw=4))
    act.append(A("WC", 600, -1, 0, z=.8, step=q(math.sin(t * 6 + 1)), arm=pose((-40 + 8 * wv, 96), (40 + 8 * wv, 70)), eyes="closed", jaw=2 + int(2 * abs(wv))))
    if u < 1.4: act.append(A("WX", 528, -1, 0, lean=-6, arm=((-30, 66), (-30, 40 + 60 * ((u * 2.5) % 1)), (30, 66), (30, 100 - 60 * ((u * 2.5) % 1))), jaw=3)); front.append(lambda d: d.line([(500, 104), (500, FL - 140)], fill="#c8a050", width=2))
    else: act.append(A("WX", 528, -1, int(-6 * abs(math.sin(t * 7))), arm=((-38, 70), (-44, 46 + 6 * wv), (38, 70), (44, 46 - 6 * wv)), jaw=10, crouch=bob(u)))
    act.append(A("BB", 660, -1, int(-6 * abs(math.sin(t * 7))) if u > 4.4 else 0, arms="up" if u > 4.4 else "hold", balloon=False, mouth="open", eyes="closed" if u > 4.4 else "normal"))
    rk = ease((u - 6.0) / .5); wb_rh = (lerp(30, 40, rk), lerp(84, 126, rk))
    act.append(A("WB", 760, -1, 0, arm=pose((-40, 126), wb_rh), tilt=-6, crouch=4 + bob(u), ex="mad" if u > 6.4 else None))
    rxw, ryw = hw(760, -1, 0, wb_rh, 4); front.append(lambda d: rose(d, rxw, ryw - 18 + 60 * rk, 90 * rk))
    if u > 6.5: front.append(lambda d: steam(d, 752, FL - 205, u))
    hk = ease((u - 4.4) / 1.2)
    for k in range(16):
        a = k / 16 * 2 * math.pi; hx_ = 16 * math.sin(a) ** 3; hy_ = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        front.append(lambda d, hx_=hx_, hy_=hy_, k=k: hballoon(d, lerp(660, 470 + hx_ * 7, hk), lerp(FL - 190, 150 + hy_ * 7, hk), 9, ["#ff3a7a", "#ff6ab0", "#ff2a4a"][k % 3]))
    if bt(u, .9, 7.0): front.append(lambda d: notes_(d, 400, FL - 130, u, 5))
    if hold: front.append(lambda d: heart(d, 396, FL - 100 - 3 * math.sin(t * 5), 7 + int(math.sin(t * 8) > 0)))
    cam = ckeys(u, [(0, 405, 1.0, None), (1.4, 405, 1.0, None), (1.41, 380, 1.5, None), (3.0, 380, 1.6, None), (3.01, 220, 1.4, None), (4.4, 230, 1.4, None), (4.41, 480, 1.05, 240), (5.8, 480, 1.05, 220),
                    (5.81, 745, 1.9, FL - 120), (6.8, 745, 2.0, FL - 110), (6.81, 395, 1.6, None), (8, 395, 1.7, None)])
    return dict(bg=(cur, True, 0.), act=act, back=back, front=front, cam=cam, spots=(1., ((255, 120, 170), (255, 240, 160), (120, 200, 255))))
def S78(s):  # FINAL + BEIJO
    u = s - 36; t = VT[0]; act, back, front = [], [], []
    back.append(lambda d: big_cup8(d, 470, 1., part="wrap", lights=t)); back.append(("lid", 0., 470, 1.))
    tcx = lerp(362, 374, ease(u / .6)) if u < 1.0 else lerp(374, KX, ease((u - 1.0) / .25)); kiss = u > 1.2; tn = int(2 * round(12 * ease((u - .95) / .3))) if u > .95 else 0
    act.append(A("TB", 430, -1, 0, z=1.5, turn=tn, mood="shock" if u < .9 else "smile", closed=1 if u > .9 else 0, crouch=0, arm=pose((-40, 126), (lerp(36, 40, ease(u)), lerp(112, 100, ease(u))))))
    act.append(A("TC", tcx, 1, -KY if u > 1.0 else 0, z=1.6, turn=tn, arm=pose((-40, 124), (lerp(36, 46, ease(u / .8)), lerp(112, 88, ease(u / .8))), "chica"), closed=1 if u > .6 else 0, mood="smile"))
    if kiss: front.append(lambda d: burst_hearts(d, KM[0], KM[1] - 70, ((u - 1.2) / 1.0) % 1, 10, 5 + int((u - 1.2) / 1.0), 70)); front.append(lambda d: burst_hearts(d, KM[0], KM[1] - 70, ((u - 1.7) / 1.0) % 1, 8, 9, 50) if u > 1.7 else None)
    if kiss:
        front.append(lambda d: [d.ellipse([x_ - 8, FL - 140, x_ + 8, FL - 130], fill=(255, 70, 110, int(110 * ease((u - 1.2) / .4)))) for x_ in (352, 420)])
        front.append(lambda d: [d.rectangle([KM[0] - 1 + o * 9, KM[1] - 22 - 3 * math.sin(u * 8 + o), KM[0] + 1 + o * 9, KM[1] - 18 - 3 * math.sin(u * 8 + o)], fill="#fff6c0") for o in (-1, 1)])
    if bt(u, 1.2, 1.55): front.append(lambda d: heart(d, KM[0], KM[1] - 14 - 30 * (u - 1.2), int(4 + 8 * eo((u - 1.2) / .2))))
    if u > 1.9:  # Withered Bonnie espia ao fundo, com ciúme
        act.append(A("WB", lerp(520, 478, ease((u - 1.9) / .4)), -1, 0, z=.5, tilt=-6, arm=pose((-40, 126), (14, 104)), crouch=2, ex="mad"))
        if u > 2.3: front.append(lambda d: veins(d, 470, FL - 210)); front.append(lambda d: steam(d, 470, FL - 200, u))
    cam = ckeys(u, [(0, 400, 2.4, FL - 150), (1.2, 402, 2.8, FL - 155), (1.9, 420, 2.5, FL - 155), (3, 425, 2.4, FL - 150)])
    return dict(bg=(1., True, 0.), act=act, back=back, front=front, cam=cam, spots=(1., ((255, 120, 170), (255, 240, 160), (255, 120, 170))))
K.S2, K.S3, K.S3g, K.S4, K.S5, K.S6, K.S78 = S2, S3, S3g, S4, S5, S6, S78
K.SC = [(0, 5, S2), (5, 10, S3), (10, 20, S4), (20, 28, S5), (28, 36, S6), (36, 39.5, S78)]
def world8(s):
    st = K.state(s); im = K.bg(*st["bg"]).copy()
    if "spots" in st and st["spots"][0] > 0: K.spots(im, st["spots"][0], s, st["spots"][1])
    if "spots3" in st: spots3(im, st["spots3"], s)
    layer8(im, st["back"])
    for a in sorted(st["act"], key=lambda a: a["z"]): K.put(im, a)
    layer8(im, st["front"]); return im, st["cam"]
K.world = world8
T0, END, DUR, HOOK, vt, smap, state, CUTS = K.T0, K.END, K.DUR, K.HOOK, K.vt, K.smap, K.state, K.CUTS
if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "sheet":
        ts = [float(v) for v in a[1:]]; cols = 8; rows = (len(ts) + cols - 1) // cols; sh = Image.new("RGB", (cols * 272, rows * 486), "#000")
        for i, t in enumerate(ts): sh.paste(K.frame(t, (270, 480)), ((i % cols) * 272, (i // cols) * 486))
        sh.save("sheet_cup.png"); print("ok")
    else: K.render(a[0] if a else "cupido8.mp4")
