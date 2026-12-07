"""Etapa 4 TVW: vídeo universal ~111 s (sem falas)."""
import os, sys, math, random, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "sbj"))
import chars5 as C, anim5 as A5, cen5 as CN
from chars import flip
import video3 as V
from video3 import cl, seg, ee, eo, lerp, icon, pop_icon, star, dizzy, sweat, static, wipe, opening, shake
CW, CH, FY, FPS, DUR = 270, 480, 400, 24, 111.5
IMG = {n: Image.open(os.path.join(H, "cen", n + ".png")).convert("RGBA") for n in ("palco", "palco_aberto", "salao", "salao_quebrado")}
SILK = V.SILK; ZOOM = None; TXT = []
T, M, WF, WB, WC, FX, BB = C.toy, C.mangle, C.w_freddy, C.w_bonnie, C.w_chica, C.w_foxy, C.bb
_S = {}
def SPR(fn, sc=1., fl=False, **kw):
    key = (fn.__name__, sc, fl, tuple(sorted(kw.items())))
    if key not in _S:
        s = fn(**kw); s = flip(s) if fl else s
        if sc != 1: s = s.resize((int(140 * sc), int(200 * sc)), Image.NEAREST)
        _S[key] = s
    return _S[key]
def AN(nm, t, sc=1., fl=False, rate=8):
    f, kw = A5.A[nm][int(t * rate) % 4]; return SPR(f, sc, fl, **kw)
def put(im, s, x, y=FY, sh=True, rot=0, sq=1.):
    fx, fy = s.width // 2, s.height * 188 // 200
    if sq != 1: s = s.resize((int(s.width / sq ** .5), max(1, int(s.height * sq))), Image.NEAREST); fx, fy = s.width // 2, s.height * 188 // 200
    if sh: w = s.width * 26 // 140; ImageDraw.Draw(im).ellipse([x - w, y - 3, x + w, y + 3], fill=(0, 0, 0, 140))
    if rot: s = s.rotate(rot, Image.NEAREST, center=(fx, fy * .6))
    im.alpha_composite(s, (int(x) - fx, int(y) - fy))
def dark(im, a): im.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, int(a)))); return im
def hall(cam, items, broken=False, extra=None):
    bg = IMG["salao_quebrado" if broken else "salao"].copy()
    if extra: extra(bg)
    for it in sorted(items, key=lambda i: i[2]): put(bg, it[0], it[1], it[2], **(it[3] if len(it) > 3 else {}))
    return bg.crop((int(cam), 0, int(cam) + CW, CH))
def stage(open_=False, items=(), sh=0):
    bg = IMG["palco_aberto" if open_ else "palco"].copy()
    for it in sorted(items, key=lambda i: i[2]): put(bg, it[0], it[1], it[2], **(it[3] if len(it) > 3 else {}))
    if sh: bg = bg.transform(bg.size, Image.AFFINE, (1, 0, sh, 0, 1, 0))
    return bg
def dust(im, x, y, k, n=10, r=26):
    d = ImageDraw.Draw(im); rr = random.Random(int(x * 7 + y))
    for i in range(n):
        a = rr.uniform(0, 6.28); dd = r * eo(k) * rr.uniform(.5, 1.2); s = int((1 - k) * rr.uniform(5, 11)) + 1
        if k < 1: d.ellipse([x + dd * math.cos(a) - s, y + dd * math.sin(a) * .5 - s, x + dd * math.cos(a) + s, y + dd * math.sin(a) * .5 + s], fill=(200, 190, 170, int(220 * (1 - k))))
def burst(im, x, y, k, col="#ffe040", r=40):
    if not 0 <= k < 1: return
    d = ImageDraw.Draw(im); rr = r * eo(k * 2)
    pts = [(x + (rr if i % 2 == 0 else rr * .45) * math.cos(i * math.pi / 8), y + (rr if i % 2 == 0 else rr * .45) * math.sin(i * math.pi / 8)) for i in range(16)]
    d.polygon(pts, fill=col if k < .6 else None, outline="#ffffff")
def speed(im, x, y, dirx, n=5, ln=30):
    d = ImageDraw.Draw(im)
    for i in range(n): yy = y - 60 + i * 24; d.line([x - dirx * 20, yy, x - dirx * (20 + ln), yy], fill=(255, 255, 255, 170), width=2)
def notes(im, t, xs, y):
    d = ImageDraw.Draw(im)
    for i, x in enumerate(xs): k = (t * .7 + i * .37) % 1; V.note(d, x + 8 * math.sin(k * 6 + i), y - 60 * k, ["#7ae0ff", "#ffe040", "#ff7ad0"][i % 3])
def hat(d, x, y, col=("#1a1a20", "#d82a3a")):
    d.rectangle([x - 12, y, x + 12, y + 3], fill=col[0]); d.rectangle([x - 8, y - 16, x + 8, y], fill=col[0]); d.rectangle([x - 8, y - 4, x + 8, y - 1], fill=col[1])
def bulb(im, x, y, k):
    if k <= 0: return
    d = ImageDraw.Draw(im); s = eo(min(1, k * 3)); r = int(14 * s)
    d.ellipse([x - r, y - r, x + r, y + r], fill="#fff27a", outline="#000"); d.rectangle([x - 6 * s, y + r - 2, x + 6 * s, y + r + 8 * s], fill="#a0a0a8", outline="#000")
    if int(k * 8) % 2: [d.line([x + 20 * math.cos(a), y + 20 * math.sin(a), x + 28 * math.cos(a), y + 28 * math.sin(a)], fill="#fff27a", width=2) for a in [i * .785 - 1.57 for i in range(-2, 3)]]
def eyes_glow(im, x, y, col):
    g = Image.new("RGBA", im.size); d = ImageDraw.Draw(g)
    for ex in (x - 6, x + 6): d.ellipse([ex - 3, y - 2, ex + 3, y + 2], fill=col + (255,))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(1.5))); ImageDraw.Draw(im).point([(x - 6, y), (x + 6, y)], fill="#ffffff")
# ---------------- CENAS ----------------
def c0(t):  # título
    k = t; im = dark(stage(), 150); d = ImageDraw.Draw(im)
    put(im, SPR(T, .95, who="freddy", arm=1, mood="angry"), lerp(-80, 72, eo(k / .6)), 430)
    put(im, SPR(WF, .95, True, arm=4), lerp(350, 198, eo((k - .3) / .6)), 430)
    if k > .9:  # raio do VS
        j = int(3 * math.sin(k * 40)); d.polygon([(140 + j, 150), (122, 228), (138, 226), (126, 300), (154, 210), (138, 212), (150, 150)], fill="#ffe040", outline="#ffffff")
    if k > .6: TXT.append(("TOYS", 140, 150, "#6ad8ff", 70 if k > .6 else -999))
    if k > .9: TXT.append(("VS", 300, 120, "#ffe040", 470))
    if k > 1.2: TXT.append(("WITHERED", 470, 120, "#ff5050"))
    if .9 < k < 1.0: im.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, 160)))
    return wipe(im, t, 3.2)
def c1(t):  # palco: Toys posam, Withered saem da cortina, encaram-se
    global ZOOM
    k = t - 3.5; d_ = 0
    toys = lambda nm_b, nm_f, nm_c: [(nm_b, 40, 326), (nm_f, 88, 326), (nm_c, 228, 326)]
    if k < 2.6:
        it = [(AN("tf_pose", k, .62), 88, 326), (SPR(T, .62, who="bonnie", arm=2, jaw=int(k * 6) % 2 * 3), 40, 326), (SPR(T, .62, who="chica", arm=2, jaw=int(k * 6 + 1) % 2 * 3), 228, 326),
              (SPR(M, .5, up=True, sway=int(4 * math.sin(k * 4))), 160, 120, {"sh": False})]
        im = stage(False, it); notes(im, k, (60, 130, 210), 190); return opening(im, k, 0, .3)
    if k < 5.2:  # cortina treme, olhos no escuro
        sh = shake(k, 2) if k > 3 else 0; op = k > 4.0
        it = [(SPR(T, .62, who="bonnie", mood="shock"), 40, 326), (SPR(T, .62, who="freddy", mood="shock"), 88, 326), (SPR(T, .62, who="chica", mood="shock", arm=5), 228, 326), (SPR(M, .5, up=True, jaw=4), 160, 120, {"sh": False})]
        im = stage(op, it, sh)
        if op:
            for i, (x, y, c) in enumerate(((120, 190, (255, 220, 120)), (150, 175, (255, 80, 80)), (130, 230, (255, 255, 255)), (160, 215, (255, 200, 60)))):
                if k > 4.0 + i * .2: eyes_glow(im, x, y, c)
        for i, x in enumerate((40, 88, 228)): pop_icon(im, "?" if k < 4.0 else "!", x, 186, k, 2.7 + (1.4 if k > 4.0 else 0) + i * .1, "#ffe040" if k < 4 else "#ff5050", 24, 1.3)
        return im
    if k < 8.0:  # Withered avançam
        q = eo((k - 5.2) / 1.8); it = [(SPR(T, .62, who="bonnie", mood="shock"), 40, 326), (SPR(T, .62, who="freddy", mood="shock"), 88, 326), (SPR(T, .62, who="chica", mood="shock", arm=5), 228, 326)]
        for i, (f, kw, x1) in enumerate(((WB, {}, 46), (WF, {"arm": 4}, 110), (WC, {}, 170), (FX, {"jaw": 8}, 232))):
            sc = round(lerp(.4, .82, q), 2); st = (1, 0, -1, 0)[int(k * 8 + i) % 4] if q < 1 else 0
            it.append((SPR(f, sc, step=st, **kw), lerp(135 + (i - 1.5) * 14, x1, q), lerp(300, 470, q)))
        im = stage(True, it); return im
    # 8.0 .. 10.5: encarada
    im = dark(stage(True), 60); kk = k - 8.0; d = ImageDraw.Draw(im)
    lean = int(4 * ee(seg(kk, 1.5, 2.2)))
    put(im, SPR(T, 1., who="freddy", arm=1, mood="angry", jaw=2 if int(kk * 6) % 2 else 0, lean=lean), 72, 440)
    put(im, SPR(WF, 1., True, arm=4, jaw=3 if kk > 1 else 0, tilt=-2), 200, 440)
    pop_icon(im, "!", 72, 180, kk, .2, "#ff5050", 32, 2); pop_icon(im, "!", 200, 180, kk, .9, "#ff5050", 32, 1.6)
    if kk > 1.5:
        for i in range(3): x0 = 112 + i * 16 + random.Random(int(t * 24) + i).randint(-3, 3); d.line([x0, 250, x0 + 8, 262, x0 - 2, 270, x0 + 10, 284], fill="#ffe040", width=2)
    ZOOM = (2 if kk < .6 else 1, 135, 300, 0) if kk < 1.2 else None
    return wipe(im, k, 10.2)
def c2a(t):  # corrida dos Bonnies
    k = t - 14.0
    if k < 1.8:
        im = hall(0, [(SPR(T, .9, who="bonnie", crouch=4, lean=4), 60, 450), (SPR(WB, .9, crouch=4, lean=4), 100, 405)])
        for i, s in enumerate(("3", "2", "1")): pop_icon(im, s, 135, 120, k, i * .55, "#ffffff", 32, .5)
        return opening(im, k, 0, .3)
    r = k - 1.8; wb_x = 100 + 210 * r; crash = wb_x >= 330; tb_x = 60 + 150 * r
    it = [(AN("tb_corre", r, .9), tb_x, 450)]
    if not crash: it.append((AN("wb_corre", r, .9), wb_x, 405))
    else:
        c = r - (230 / 210); it.append((SPR(WB, .9, eyes="off", lean=-6), 340 - 40 * eo(c / .5), 405, {"rot": int(-80 * eo(c / .5))}))
    cam = cl(min(tb_x, wb_x if not crash else 999) - 110, 0, 340)
    im = hall(cam, it, broken=crash)
    if crash:
        c = r - (230 / 210); dust(im, 350 - cam, 320, cl(c / .8), 14, 40); burst(im, 350 - cam, 320, c / .5)
        if c > .5: dizzy(im, 300 - cam - 40 * eo(c), 380, t)
    if tb_x > 430: pop_icon(im, "1", tb_x - cam, 230, k, 1.8 + 370 / 150, "#ffe040", 32, 3)
    return wipe(im, k, 7.7)
def c2b(t):  # empurra-empurra das Chicas -> chão cede
    k = t - 22.0; cam = 540; o = int(8 * math.sin(k * 3)) if k < 4.5 else 0
    if k < 4.5:
        it = [(AN("tc_empurra", k, .9), 640 + o, 440), (SPR(WC, .9, True, arm=3, jaw=4 + int(k * 6) % 2 * 3, lean=-8), 712 + o, 440)]
        im = hall(cam, it); d = ImageDraw.Draw(im)
        if k > 1: sweat(d, 640 + o - cam + 18, 300); sweat(d, 712 + o - cam - 20, 296)
        if k > 2.5:  # rachadura no chão
            L = cl((k - 2.5) / 2); x0 = 676 + o - cam; d.line([x0, 452, x0 - 18 * L, 462, x0 - 6 * L, 472, x0 - 26 * L, 480], fill="#000", width=2); d.line([x0, 452, x0 + 20 * L, 466, x0 + 10 * L, 480], fill="#000", width=2)
        return opening(im, k, 0, .3)
    s = k - 4.5; q = eo(s / 1.2)
    it = [(SPR(T, .9, who="chica", mood="shock", arm=2), 636 - 260 * q, 440, {"rot": int(30 * q)}), (SPR(WC, .9, True, arm=2, jaw=8), 716 + 220 * q, 440, {"rot": int(-30 * q)})]
    def hole(bg): ImageDraw.Draw(bg).polygon([(650, 446), (700, 440), (712, 462), (690, 480), (646, 476)], fill="#050508")
    im = hall(cam, it, extra=hole); dust(im, 676 - cam, 455, cl(s / .9), 16, 50)
    speed(im, 636 - 260 * q - cam + 40, 420, -1); speed(im, 716 + 220 * q - cam - 40, 420, 1)
    return wipe(im, k, 7.7)
def c2c(t):  # Foxy persegue Mangle: parede, teto -> tonto
    k = t - 30.0; cam = 40
    if k < 1.6: mx, my, mup = 120 + 70 * k, FY + 30, False
    elif k < 2.4: mx, my, mup = 232, lerp(FY + 30, 200, ee((k - 1.6) / .8)), False
    else: mx, my, mup = 232 - 60 * (k - 2.4), 250, True
    it = [((SPR(M, .7, up=True, sway=int(5 * math.sin(k * 8)), jaw=3) if mup else SPR(M, .7, sway=(-6, 6)[int(k * 8) % 2], jaw=3)) if True else None, mx + cam, my, {"sh": not mup})]
    if k < 5.2:
        fx = 60 + min(k, 2.4) * 60 + (0 if k < 2.4 else 40 * math.sin((k - 2.4) * 2.5)); jy = abs(math.sin((k - 2.4) * 4)) * 70 if k > 2.4 else 0
        it.append((SPR(FX, .85, run=k < 2.4, step=(1, 0, -1, 0)[int(k * 8) % 4], hook=2 if k > 2.4 else 1, arm=1 if k > 2.4 else 0, lean=6, jaw=8), fx + cam, 450 - jy))
    else:
        it.append((SPR(FX, .85, eye_="off" if int(k * 5) % 2 else "on", jaw=10, tilt=int(6 * math.sin(k * 6))), 170 + cam, 450, {"rot": int(15 * math.sin(k * 6))}))
    im = hall(cam, it)
    if k > 5.2: dizzy(im, 170, 300, t); pop_icon(im, "?", 230, 160, k, 5.6, "#ffe040", 24, 2)
    if 2.4 < k < 5.2 and int(k * 4) % 2: pop_icon(im, "!", 120, 200, k, 2.4, "#ff5050", 24, 2.8)
    return wipe(im, k, 7.7)
def c3a(t):  # Withered Freddy gira o Toy Freddy -> caixas
    k = t - 38.0
    if k < 1.2:
        cam = 380; it = [(SPR(T, .9, who="freddy", arm=1, mood="angry"), 500, 440), (AN("wf_andar", k, .9, True), 660 - 70 * k, 440)]
        return opening(hall(cam, it), k, 0, .3)
    if k < 3.8:
        cam = 380; s = k - 1.2; a = s * (3 + s * 4); cx = 560
        tx, ty = cx + 70 * math.cos(a), 440 - 30 - 20 * math.sin(a)
        it = [(SPR(WF, .9, arm=5, lean=int(6 * math.cos(a))), cx, 440), (SPR(T, .8, who="freddy", mood="shock", arm=2), tx, ty, {"rot": int(math.degrees(a)) % 360, "sh": False})]
        im = hall(cam, it); [speed(im, cx - cam, 400, (-1, 1)[i], 3, 20) for i in range(2) if s > .8]; return im
    s = k - 3.8; q = eo(cl(s / 1.1)); tx = lerp(630, 285, q); ty = 440 - 120 * math.sin(math.pi * q) if s < 1.1 else 400
    cam = cl(tx - 135, 160, 380)
    it = [(SPR(WF, .9, arm=4, jaw=3), 560, 440)]
    hit = s > 1.1
    it.append((SPR(T, .8, who="freddy", eyes="stun", hat=False, mood="shock", tilt=int(5 * math.sin(k * 6))) if hit else SPR(T, .8, who="freddy", mood="shock", arm=2), tx, ty if not hit else 405, {"rot": 0 if hit else int(s * 900) % 360}))
    im = hall(cam, it)
    if hit:
        h_ = s - 1.1; burst(im, 285 - cam, 360, h_ / .4); dust(im, 285 - cam, 380, cl(h_ / .8), 12, 40); d = ImageDraw.Draw(im)
        for i in range(3): bx = 285 - cam + (i - 1) * 30 * eo(h_ * 2); by = 380 - 80 * math.sin(math.pi * cl(h_ * 1.5)) + i * 6; d.rectangle([bx - 9, by - 8, bx + 9, by + 8], fill="#a87a40", outline="#3a2410")
        hat(d, 285 - cam + 40 * eo(h_), 300 - 60 * math.sin(math.pi * cl(h_)) + 60 * cl(h_ - 1) * 0)
        if h_ > .6: dizzy(im, 285 - cam, 300, t)
    return wipe(im, k, 6.7)
def c3b(t):  # BB rouba o chapéu, WF tropeça, chapéu cai no Toy Freddy
    k = t - 45.0; cam = 250; d_ = None
    tf = SPR(T, .85, who="freddy", hat=False, mood="smile") if k < 6.0 else AN("tf_pose", k, .85)
    hatWF = k < 1.6
    bbx = 640 - 170 * cl(k / 1.6) if k < 1.6 else 470 - 140 * (k - 1.6)
    it = [(tf, 330, 445)]
    if k < 3.6: it.append((SPR(WF, .9, True, step=(1, 0, -1, 0)[int(k * 8) % 4] if k > 1.8 else 0, hat=hatWF, mood="x" if False else None) if False else SPR(WF, .9, True, hat=hatWF, step=(1, 0, -1, 0)[int(k * 8) % 4] if k > 1.8 else 0), 470 - (0 if k < 1.8 else 60 * (k - 1.8)), 440))
    else: q = eo((k - 3.6) / .4); it.append((SPR(WF, .9, True, hat=False, eyes="off" if k > 4 else "on", jaw=6), 362 + 30 * q, 440, {"rot": int(85 * q)}))
    if k < 4.2: it.append((SPR(BB, .7, arms="up" if 1.4 < k < 2.0 else "point", mouth="open", jump=8 if 1.4 < k < 1.8 else 0, balloon=False, step=(1, 0, -1, 0)[int(k * 8) % 4]), bbx, 455))
    im = hall(cam, it); d = ImageDraw.Draw(im)
    if hatWF: pass
    elif k < 4.0: hat(d, bbx - cam, 455 - 150 - (8 if 1.4 < k < 1.8 else 0))  # BB segura o chapéu
    elif k < 5.0:  # chapéu voa
        q = (k - 4.0) / 1.0; hat(d, lerp(bbx - cam if False else 470 - 140 * 2.4 - cam, 330 - cam, q), lerp(305, 300, q) - 120 * math.sin(math.pi * q))
    if 3.9 < k < 4.6: burst(im, 400 - cam, 420, (k - 3.9) / .5); dust(im, 400 - cam, 440, cl((k - 3.9) / .7))
    if k > 4.2: dizzy(im, 420 - cam, 400, t)
    if k > 5.0 and k < 6.0: pop_icon(im, "!", 330 - cam, 170, k, 5.0, "#ffe040", 32, 1)
    if k > 6.0: [star(d, 330 - cam + 46 * math.cos(n * 1.57 + k * 4), 250 + 30 * math.sin(n * 1.57 + k * 4), 3) for n in range(4)]
    return wipe(im, k, 7.7)
def c3c(t):  # body slam -> cadeira
    k = t - 53.0; cam = 250
    tfx = 400; q = cl(k / 1.2); wfx = lerp(600, 410, q); wfy = 440 - 140 * math.sin(math.pi * q)
    hit = k > 1.2
    def chair(bg):
        d = ImageDraw.Draw(bg)
        if hit and k > 1.6: [d.rectangle([330 + i * 14 - 10 * (i - 1), 446 + (i % 2) * 6, 340 + i * 14, 450 + (i % 2) * 6], fill="#d82a3a") for i in range(3)]
        else: CN.chair(d, 326) if False else None
    it = [(SPR(T, .85, who="freddy", mood="shock" if k > .6 else "smile", arm=2 if k < .6 else 5, hat=True), tfx if not hit else 345, 445 if not hit else 452, {"sq": .5 if hit else 1., "rot": 0})]
    it.append((SPR(WF, .9, True, arm=2 if not hit else 4, crouch=4, hat=False, jaw=6), wfx if not hit else 410, wfy if not hit else 440))
    im = hall(cam, it, extra=chair)
    if hit: burst(im, 360 - cam, 400, (k - 1.2) / .4, "#ffffff", 50); dust(im, 360 - cam, 450, cl((k - 1.2) / .8), 16, 50)
    if hit and k > 2: dizzy(im, 345 - cam, 380, t)
    return wipe(im, k, 4.7)
def c3d(t):  # montagem: gancho puxa Mangle / abraço esmagador / empurrão giratório
    k = t - 58.0; p = int(k / 2.33); s = k - p * 2.33
    if p == 0:
        cam = 300; pulled = s > 1.0; my = 250 if not pulled else lerp(250, 470, eo((s - 1.0) / .4))
        it = [(SPR(FX, .85, arm=1, hook=2, jaw=8, lean=4), 380, 450), (SPR(M, .7, up=not pulled or s < 1.3, jaw=4), 430, my if s < 1.4 else 470, {"sh": False, "rot": 0 if s < 1.4 else 90})]
        im = hall(cam, it); d = ImageDraw.Draw(im)
        if s < 1.3: d.line([380 - cam + 46, 330, 430 - cam, my - 120 if not pulled else my - 40], fill="#c8c8d0", width=2)
        if s > 1.4: burst(im, 430 - cam, 440, (s - 1.4) / .4); dizzy(im, 430 - cam, 420, t)
    elif p == 1:
        cam = 540; sq = 1 if s < .8 else .92 - .05 * math.sin(s * 20)
        it = [(AN("wc_abraco", s, .95), 690, 436), (SPR(T, .9, who="chica", mood="shock", arm=5), 650, 450, {"sq": 1 / sq if s > .8 else 1})]
        im = hall(cam, it); d = ImageDraw.Draw(im)
        if s > .8: [d.line([660 - cam + sx * 52, 320 + i * 20, 660 - cam + sx * 64, 318 + i * 20], fill="#ffffff", width=2) for sx in (-1, 1) for i in range(3)]; pop_icon(im, "!", 660 - cam, 180, s, .8, "#ff5050", 32, 1.5)
    else:
        cam = 0; pushed = s > .7
        it = [(AN("wb_corre", s, .9) if not pushed else SPR(WB, .9, arm=3, lean=6), 70 + 60 * min(s, .7), 440)]
        it.append((SPR(T, .9, who="bonnie", mood="shock", arm=5), 160 + (0 if not pushed else 90 * eo((s - .7) / 1.2)), 440, {"rot": 0 if not pushed else int((s - .7) * 1000) % 360}))
        im = hall(cam, it)
        if pushed: burst(im, 140, 380, (s - .7) / .3)
    im = opening(im, s, 0, .15); return wipe(im, s, 2.18, .15)
def c4a(t):  # plano: reunião + lâmpada; BB distrai Foxy com balão, peça da Mangle prende o gancho -> pião
    k = t - 65.0
    if k < 4.0:
        cam = 540; bob = lambda i: int(2 * math.sin(k * 6 + i))
        it = [(SPR(T, .8, who="bonnie", lean=6, crouch=4), 610, 440 + bob(0)), (SPR(T, .8, who="freddy", crouch=4, hat=True), 660, 450 + bob(1)), (SPR(T, .8, who="chica", lean=-6, crouch=4, arm=0), 710, 440 + bob(2)),
              (SPR(BB, .6, mouth="smile", balloon=False), 640, 470), (SPR(M, .55, up=True, sway=int(4 * math.sin(k * 3))), 690, 150, {"sh": False})]
        im = dark(hall(cam, it), 30); bulb(im, 120, 140, k - 1.5)
        return opening(im, k, 0, .3)
    s = k - 4.0; cam = 60
    if s < 3.2:  # BB passa com balão, Foxy segue
        bbx = lerp(20, 260, s / 3.2); fx = lerp(-60, 170, s / 3.2) if s > .6 else -60
        it = [(SPR(BB, .7, mouth="smile", jump=abs(int(6 * math.sin(s * 9)))), bbx + cam, 455), (SPR(FX, .85, run=True, step=(1, 0, -1, 0)[int(s * 8) % 4], jaw=4 + int(s * 6) % 2 * 4, lean=6), fx + cam, 450)]
        im = hall(cam, it); d = ImageDraw.Draw(im)
        if s > 1.2: [V.note(d, fx + 20 * i - 20, 250 - 10 * i, "#ff7ad0") for i in range(2)] if False else pop_icon(im, "?", fx, 190, s, 1.2, "#ff7ad0", 24, 1.5)
        if s > 2.0:  # peça da Mangle desce do teto
            yy = lerp(30, 330, eo((s - 2.0) / 1.0)); d.line([200, 28, 200, yy], fill="#c8c8d0", width=2); d.ellipse([194, yy - 6, 206, yy + 6], fill="#f4f0f4", outline="#000")
        return im
    r = s - 3.2  # gancho preso: pião
    it = [(SPR(FX, .85, hook=2, arm=1, jaw=10, eye_="off" if r > 2 else "on"), 170 + cam, 450 - (20 if r < 2 else 0), {"rot": int(r * 1300) % 360 if r < 2.2 else int(10 * math.sin(r * 8))}), (SPR(BB, .7, arms="up", mouth="open", jump=abs(int(10 * math.sin(r * 8)))), 260 + cam, 455)]
    im = hall(cam, it); d = ImageDraw.Draw(im)
    if r < 2.2:
        for i in range(4): a = r * 20 + i * 1.57; d.arc([100, 300, 240, 340], math.degrees(a), math.degrees(a) + 50, fill="#ffffff", width=2)
    else: dizzy(im, 170, 300, t)
    return wipe(im, k, 10.7)
def c4b(t):  # TB desliza sob WB -> caixas; TC empurra WC na cortina
    k = t - 76.0
    if k < 3.6:
        cam = 540; wbx = 820 - 110 * k; tbx = 560 + 120 * k; pas = tbx > wbx - 10
        if not pas: it = [(AN("wb_corre", k, .9, True), wbx, 430), (SPR(T, .9, who="bonnie", crouch=10, arm=2, lean=8), tbx, 440, {"rot": -70 if k > 1 else 0})]
        else:
            q = cl((k - 1.95) / .8); it = [(SPR(WB, .9, True, eyes="off", lean=-6), lerp(wbx, 760, q), 430 - 60 * math.sin(math.pi * q), {"rot": int(-120 * q)}), (SPR(T, .9, who="bonnie", arm=2, mood="smile"), min(tbx, 700), 440, {"rot": 0 if tbx > 690 else -70})]
        im = hall(cam, it)
        if pas and k > 2.7: burst(im, 760 - cam, 360, (k - 2.7) / .4); dust(im, 760 - cam, 380, cl((k - 2.7) / .8), 14, 40)
        return opening(im, k, 0, .3)
    s = k - 3.6; q = eo(cl((s - .8) / .8)); closed = s > 2.0
    it = [] if closed else [(SPR(WC, .85, arm=5, jaw=6, eyes="on"), lerp(150, 135, q), lerp(440, 330, q), {"sq": lerp(1, .7, q)})]
    it.append((AN("tc_empurra", s, .85) if s < 1.8 else SPR(T, .85, who="chica", arm=2, mood="smile", jaw=3), lerp(40, 95, min(1, s / .9)), 445))
    im = stage(not closed, it, shake(s, 3) if 2.0 < s < 2.4 else 0)
    if closed: pop_icon(im, "!", 135, 200, s, 2.0, "#ff5050", 32, 1.2); dust(im, 135, 300, cl((s - 2.0) / .8), 14, 50)
    return wipe(im, k, 6.7)
def c4c(t):  # as duas Freddys investem: IMPACTO
    global ZOOM
    k = t - 83.0
    if k < 3.0:  # tela dividida: olhares
        im = Image.new("RGBA", (CW, CH), "#000"); a = dark(hall(250, [(SPR(T, 1.4, who="freddy", mood="angry", hat=True, crouch=int(2 * math.sin(k * 8))), 385, 520)]), 40)
        b = dark(hall(450, [(SPR(WF, 1.4, True, arm=4, jaw=4, hat=False), 585, 520)]), 40)
        sl = int(lerp(-270, 0, eo(k / .4))); im.alpha_composite(a.crop((0, 140, 270, 380)), (sl, 0)); im.alpha_composite(b.crop((0, 140, 270, 380)), (-sl, 240))
        d = ImageDraw.Draw(im); d.line([0, 240, 270, 236], fill="#ffe040", width=4)
        return opening(im, k, 0, .2)
    s = k - 3.0
    if s < 3.0:
        q = ee(s / 3.0) ** 1.5; tfx = lerp(250, 400, q); wfx = lerp(560, 410, q)
        it = [(AN("tf_carga", s, .9, rate=12), tfx, 445), (SPR(WF, .9, True, step=(1, 0, -1, 0)[int(s * 12) % 4], lean=-8, arm=3, hat=False, jaw=6), wfx, 445)]
        im = hall(270, it); speed(im, tfx - 270, 400, 1); speed(im, wfx - 270, 400, -1)
        ZOOM = (2, 135, 330, 0) if s > 2.2 else None; return im
    r = s - 3.0
    if r < .25: return Image.new("RGBA", (CW, CH), "#ffffff")
    q = eo(cl((r - .25) / .7))
    it = [(SPR(T, .9, who="freddy", eyes="stun", hat=True, mood="shock"), 395 - 110 * q, 445, {"rot": int(90 * q)}), (SPR(WF, .9, True, eyes="off", hat=False, jaw=8), 415 + 110 * q, 445, {"rot": int(-90 * q)})]
    im = hall(270 + shake(r, 6 * max(0, 1 - r)), it); burst(im, 135, 360, (r - .25) / .6, "#ffe040", 80); dust(im, 135, 420, cl((r - .25) / 2.0), 24, 110)
    ZOOM = (1, 135, 240, shake(r, 8)) if r < 1 else None
    if r > 1.2: dizzy(im, 25, 380, t); dizzy(im, 245, 380, t)
    return wipe(im, k, 11.7)
def c5(t):  # final: caídos, Mangle liga a música, todos no palco, Foxy tenta fugir
    k = t - 95.0
    if k < 4.0:
        cam = 270; up = (k < 2.6) and k > 1.0; r = 90 - 80 * ee((k - 1.0) / 1.4) if up else (90 if k <= 1.0 else int(90 * eo((k - 2.6) / .3)))
        it = [(SPR(T, .85, who="freddy", eyes="stun", hat=True, mood="shock"), 300, 452, {"rot": int(r)}), (SPR(WF, .85, True, eyes="stun", hat=False, jaw=6), 510, 452, {"rot": -int(r)}),
              (SPR(T, .7, who="bonnie", eyes="stun"), 350, 410, {"rot": 80}), (SPR(WB, .7, eyes="off"), 470, 410, {"rot": -80}), (SPR(FX, .7, eye_="off", jaw=10), 405, 420, {"rot": 15})]
        im = dark(hall(cam, it), 30); [dizzy(im, x, y, t) for x, y in ((30, 390), (240, 390))]
        if 2.6 < k < 3.1: dust(im, 30, 440, (k - 2.6) / .5); dust(im, 240, 440, (k - 2.6) / .5)
        return opening(im, k, 0, .3)
    if k < 7.0:  # Mangle de cabeça p/ baixo bate no interruptor
        s = k - 4.0; cam = 270; on = s > 1.3; sw = 400 + 16 * math.sin(s * 3)
        def sw_(bg): CN.switch(ImageDraw.Draw(bg), 400, 210, on)
        im = hall(cam, [(SPR(M, .7, up=True, jaw=4, sway=int(6 * math.sin(s * 3))), sw - 10, 205, {"sh": False})], extra=sw_)
        if not on: im = dark(im, 120)
        else: notes(im, s, (60, 130, 200), 330); burst(im, 135, 215, (s - 1.3) / .4, "#5aff5a", 30)
        ZOOM = (2, 135, 200, 0); return im
    if k < 11.2:  # todos no palco
        s = k - 7.0; fox_x = 232 if s < 1.4 else (232 + 70 * cl((s - 1.4) / .6) if s < 2.4 else lerp(302, 232, eo((s - 2.4) / .6)))
        bbx = 72 if s < 2.0 else (lerp(72, 290, cl((s - 2.0) / .4)) if s < 2.4 else lerp(290, 220, eo((s - 2.4) / .6)) if s < 3.0 else lerp(220, 72, cl((s - 3.0) / .6)))
        jj = lambda f: SPR(BB, .45, who="jj", arms="up", mouth="open", balloon=False, jump=abs(int(6 * math.sin(s * 8 + f))))
        it = [(SPR(WB, .55, arm=2), 46, 326), (SPR(WF, .55, arm=2, hat=False, jaw=int(s * 6) % 2 * 3), 110, 326), (SPR(WC, .55, arm=5, jaw=6), 170, 326),
              (SPR(FX, .55, jaw=6, run=1.4 < s < 2.4, step=(1, 0, -1, 0)[int(s * 8) % 4] if 1.4 < s < 2.4 else 0, lean=6 if 1.4 < s < 2.4 else 0, eye_="on"), fox_x, 326),
              (SPR(T, .6, who="bonnie", arm=2), 40, 455), (AN("tf_pose", s, .6), 105, 455), (SPR(T, .6, who="chica", arm=2, jaw=3), 170, 455), (SPR(M, .5, jaw=3), 232, 455),
              (SPR(BB, .45, arms="grab" if 2.0 < s < 3.0 else "up", mouth="open", balloon=False), bbx, 475 if s < 2.0 or s > 3.0 else 330), (jj(1), 200, 475)]
        im = stage(True, it); notes(im, s, (30, 135, 240), 200)
        if 1.5 < s < 2.4: pop_icon(im, "!", 250, 210, s, 2.0, "#ff5050", 24, .6)
        rr = random.Random(int(s * 12)); d = ImageDraw.Draw(im)
        for _ in range(25): d.rectangle([rr.randrange(CW), (rr.randrange(CH) + int(s * 60)) % CH, 0, 0][:2] + [0, 0], fill=None) if False else d.point((rr.randrange(CW), rr.randrange(300)), fill=rr.choice(["#ff5a8a", "#ffe040", "#5ad0ff", "#7aff7a"]))
        return opening(im, s, 0, .2)
    im = Image.new("RGBA", (CW, CH), "#000"); return im
def c6(t):  # like + inscrever pelo Toy Freddy
    k = t - 108.0; im = dark(stage(True), 110); d = ImageDraw.Draw(im); lk, sb = k > .95, k > 1.65
    bx, sx, by = 52, 218, 220; pl = int(3 * math.sin(k * 10))
    if not lk: d.rectangle([bx - 32 - pl, by - 28 - pl, bx + 32 + pl, by + 28 + pl], outline="#ffe040", width=2)
    elif not sb: d.rectangle([sx - 40 - pl, by - 28 - pl, sx + 40 + pl, by + 28 + pl], outline="#ffe040", width=2)
    pr = 3 if .85 < k < 1.05 else 0
    d.rectangle([bx - 28, by - 24 + pr, bx + 28, by + 24], fill="#2f6bff" if lk else "#1d1a26", outline="#fff", width=3)
    d.rectangle([bx - 15, by - 2 + pr, bx - 7, by + 15], fill="#fff"); d.polygon([(bx - 5, by - 2 + pr), (bx + 2, by - 16 + pr), (bx + 7, by - 14 + pr), (bx + 5, by - 5 + pr), (bx + 15, by - 5 + pr), (bx + 15, by + 15), (bx - 5, by + 15)], fill="#fff")
    pr = 3 if 1.55 < k < 1.75 else 0
    d.rectangle([sx - 36, by - 24 + pr, sx + 36, by + 24], fill="#5a5a66" if sb else "#ff2a2a", outline="#fff", width=3)
    if sb: sw = int(4 * math.sin(k * 30)); d.ellipse([sx - 10 + sw, by - 14, sx + 10 + sw, by + 9], fill="#ffd84a"); d.rectangle([sx - 13 + sw, by + 5, sx + 13 + sw, by + 10], fill="#ffd84a"); d.ellipse([sx - 3 + sw, by + 10, sx + 3 + sw, by + 15], fill="#ffd84a")
    else: d.polygon([(sx - 12, by - 13), (sx - 12, by + 13), (sx + 13, by)], fill="#fff")
    if k < 1.3: put(im, SPR(T, 1., True, who="freddy", arm=1, lean=-4, hat=True), 125, 450)
    elif k < 2.0: put(im, SPR(T, 1., who="freddy", arm=1, lean=6, hat=True), 145, 450)
    else: put(im, AN("tf_pose", k, 1.), 135, 450); put(im, SPR(BB, .6, arms="up", mouth="open", jump=abs(int(8 * math.sin(k * 8)))), 40, 470); put(im, SPR(BB, .6, who="jj", arms="up", mouth="open", balloon=False, jump=abs(int(8 * math.cos(k * 8)))), 232, 470)
    if lk: [star(d, bx + 40 * math.cos(n * 1.6 + k * 4), by + 34 * math.sin(n * 1.6 + k * 4), 3) for n in range(4)]
    if sb: [star(d, sx + 50 * math.cos(n * 1.6 + k * 4), by + 34 * math.sin(n * 1.6 + k * 4), 3, "#ffffff") for n in range(4)]
    return opening(im, k, 0, .2)
SC = [(0, 3.5, c0), (3.5, 14, c1), (14, 22, c2a), (22, 30, c2b), (30, 38, c2c), (38, 45, c3a), (45, 53, c3b), (53, 58, c3c), (58, 65, c3d), (65, 76, c4a), (76, 83, c4b), (83, 95, c4c), (95, 108, c5), (108, 111.5, c6)]
def pix(t):
    for a, b, f in SC:
        if a <= t < b: return f(t)
    return c6(t)
def render(t):
    global ZOOM
    ZOOM = None; TXT.clear(); im = pix(t).convert("RGBA"); im.alpha_composite(V.VIG); im = im.convert("RGB")
    if ZOOM and ZOOM[0] > 1 or ZOOM and ZOOM[3]:
        z, cx, cy, sh = ZOOM; w, h = CW // z, CH // z; x0 = int(cl(cx - w // 2 + sh, 0, CW - w)); y0 = int(cl(cy - h // 2, 0, CH - h))
        bg = im.crop((x0, y0, x0 + w, y0 + h)).resize((1080, 1920), Image.NEAREST)
    else: bg = im.resize((1080, 1920), Image.NEAREST)
    d = ImageDraw.Draw(bg); d.fontmode = "1"
    for it in TXT:
        s, y, size, col = it[:4]; f = ImageFont.truetype(SILK, size); w = d.textlength(s, font=f); x = (1080 - w) / 2
        for ox in (-6, 0, 6):
            for oy in (-6, 0, 6): d.text((x + ox, y + oy), s, font=f, fill="#000")
        d.text((x, y), s, font=f, fill=col)
    bg.paste(V.WM, (190, int(120 + 1580 * (.5 - .5 * math.cos(2 * math.pi * t / 15)))), V.WM); return bg
if __name__ == "__main__":
    if len(sys.argv) > 1:
        ts = [float(x) for x in sys.argv[1].split(",")]; sh = Image.new("RGB", (270 * len(ts), 480))
        for i, tt in enumerate(ts): sh.paste(render(tt).resize((270, 480)), (i * 270, 0))
        sh.save(os.path.join(H, "q.png")); print("ok"); sys.exit()
    out = os.path.join(H, "tvw_sem_audio.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-tune", "animation", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for n in range(int(DUR * FPS)): ff.stdin.write(render(n / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print("ok")
