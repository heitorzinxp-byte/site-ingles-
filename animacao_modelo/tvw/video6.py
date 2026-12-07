"""Etapa 4 TVW: vídeo universal ~111 s (sem falas)."""
import os, sys, math, random, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "sbj"))
import chars5 as C, anim5 as A5, cen5 as CN
from chars import flip
import video3 as V
from video3 import cl, seg, ee, eo, lerp, icon, pop_icon, star, dizzy, sweat, static, wipe, opening, shake
CW, CH, FY, FPS, DUR = 270, 480, 400, 24, 107.5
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
TN = [0.]; ZOOM_ = [None]
def put(im, s, x, y=FY, sh=True, rot=0, sq=1., br=True):
    fx, fy = s.width // 2, s.height * 188 // 200
    if br and not rot and sq == 1: sq = 1 + .02 * math.sin(TN[0] * 5 + x * .07)  # respiração
    if sq != 1: s = s.resize((int(s.width / sq ** .5), max(1, int(s.height * sq))), Image.NEAREST); fx, fy = s.width // 2, s.height * 188 // 200
    if sh: w = s.width * 26 // 140; ImageDraw.Draw(im).ellipse([x - w, y - 3, x + w, y + 3], fill=(0, 0, 0, 140))
    if rot:  # gira num quadro maior (nada é cortado) e apoia no chão quando deitado
        px, py = fx, int(fy * .6); R_ = int(max(s.size) * 1.1); B_ = Image.new("RGBA", (2 * R_, 2 * R_)); B_.paste(s, (R_ - px, R_ - py)); B_ = B_.rotate(rot, Image.NEAREST)
        dy = int(.3 * fy * min(1, abs(math.sin(math.radians(rot)))))
        im.alpha_composite(B_, (int(x) - R_, int(y) - fy + py - R_ + dy)); return
    im.alpha_composite(s, (int(x) - fx, int(y) - fy))
def dark(im, a): im.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, int(a)))); return im
FGL = Image.new("RGBA", (1700, CH)); _d = ImageDraw.Draw(FGL)
for x in (60, 620, 1180):  # silhuetas de mesa/cadeira em primeiro plano (parallax)
    c = (6, 6, 12, 240); _d.rectangle([x, 446, x + 120, 458], fill=c); _d.rectangle([x + 10, 458, x + 18, 480], fill=c); _d.rectangle([x + 100, 458, x + 108, 480], fill=c)
    for k in (20, 50, 80): _d.polygon([(x + k, 446), (x + k + 14, 446), (x + k + 7, 426)], fill=c)
    _d.rectangle([x + 140, 430, x + 146, 480], fill=c); _d.rectangle([x + 140, 456, x + 172, 462], fill=c); _d.rectangle([x + 168, 462, x + 172, 480], fill=c)
for x in range(0, 1700, 140): _d.ellipse([x + 30, 0, x + 52, 26], fill=(6, 6, 12, 220)); _d.line([x + 41, 26, x + 44, 70], fill=(6, 6, 12, 220))
def D(y): return round(max(.5, min(1.1, .6 + (y - 390) * .0055)) / .04) * .04
def SD(fn, y, fl=False, **kw): return SPR(fn, D(y), fl, **kw)
def AD(nm, t, y, fl=False, rate=8): return AN(nm, t, D(y), fl, rate)
def hall(cam, items, broken=False, extra=None, fg=True, top=None):
    bg = IMG["salao_quebrado" if broken else "salao"].copy()
    if extra: extra(bg)
    for it in sorted(items, key=lambda i: i[2]): put(bg, it[0], it[1], it[2], **(it[3] if len(it) > 3 else {}))
    if top: top(bg)
    im = bg.crop((int(cam), 0, int(cam) + CW, CH))
    if fg: im.alpha_composite(FGL.crop((int(cam * 1.6) % 300, 0, int(cam * 1.6) % 300 + CW, CH)))
    return im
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
def mic(im, x, y, sc=1., t=0):
    d = ImageDraw.Draw(im); h = int(46 * sc); d.line([x, y, x, y - h], fill="#8a8a94", width=max(1, int(2 * sc))); d.rectangle([x - 8 * sc, y - 2, x + 8 * sc, y + 1], fill="#4a4a54")
    r = 6 * sc; d.ellipse([x - r, y - h - 2 * r, x + r, y - h], fill="#ffd040", outline="#a07010"); d.point((x - 2, y - h - int(1.4 * r)), fill="#ffffff")
    for n in range(3): a = t * 3 + n * 2.1; star(d, x + 14 * sc * math.cos(a), y - h - r + 10 * sc * math.sin(a), 2, "#fff6a0")
def flagp(im, x, y, col, t=0, sc=1.):
    d = ImageDraw.Draw(im); d.line([x, y, x, y - 30 * sc], fill="#d8d0c0", width=2)
    for i in range(int(18 * sc)):
        w = int(2 * math.sin(t * 10 + i * .5)); d.line([x + i, y - 30 * sc + w, x + i, y - 18 * sc + w], fill=col if col != "chk" else ("#ffffff" if (i // 3 + (0)) % 2 else "#101010"))
def handp(x, y, sc, dx, dy): return x + dx * sc, y - (188 - dy) * sc
def ref(im, x, y, t, flag=None, arms="none", sc=None):  # BB juiz com apito e bandeira
    sc = sc or D(y); s = SPR(BB, sc, arms="up" if flag else arms, mouth="o" if flag else "smile", balloon=False, jump=abs(int(5 * math.sin(t * 8))) if flag else 0)
    put(im, s, x, y)
    if flag: hx, hy = handp(x, y, sc, 38, 72); flagp(im, int(hx), int(hy), flag, t, sc * 1.4)
def card(t, k, n, A_, B_, ico):
    im = Image.new("RGBA", (CW, CH)); d = ImageDraw.Draw(im); sl = int(20 * math.sin(k * 2))
    d.polygon([(0, 0), (170 + sl, 0), (100 + sl, CH), (0, CH)], fill="#123a5a"); d.polygon([(170 + sl, 0), (CW, 0), (CW, CH), (100 + sl, CH)], fill="#5a1220")
    for i in range(0, CH, 12): d.line([0, i + int(k * 80) % 12, CW, i + int(k * 80) % 12], fill=(255, 255, 255, 14))
    put(im, A_, lerp(-90, 72, eo(k / .35)), 440, sh=False); put(im, B_, lerp(360, 198, eo(k / .35)), 440, sh=False)
    if k > .3: icon(im, "VS", 135, 230, "#ffe040", 32); ico(im, 135, 330)
    TXT.append((str(n), 260, 150, "#ffffff"))
    if k < .08: im.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, 180)))
    return im
def ico_flag(im, x, y): flagp(im, x - 9, y + 16, "chk", TN[0], 1.3)
def ico_ring(im, x, y): ImageDraw.Draw(im).ellipse([x - 22, y - 6, x + 22, y + 10], outline="#ffffff", width=3)
def ico_star(im, x, y): star(ImageDraw.Draw(im), x, y, 12, "#ffe040")
def ico_arm(im, x, y): d = ImageDraw.Draw(im); d.rectangle([x - 22, y + 6, x + 22, y + 12], fill="#a8642a"); d.line([x - 16, y + 6, x, y - 14], fill="#f0d0a0", width=5); d.line([x + 16, y + 6, x, y - 14], fill="#c8c8d0", width=5); d.ellipse([x - 5, y - 19, x + 5, y - 9], fill="#ffffff")
def cloud(im, x0, y0, w, h, tail):
    d = ImageDraw.Draw(im)
    for i in range(9): a = i / 9 * 6.28; r = h * .35; d.ellipse([x0 + w / 2 + w * .42 * math.cos(a) - r, y0 + h / 2 + h * .36 * math.sin(a) - r, x0 + w / 2 + w * .42 * math.cos(a) + r, y0 + h / 2 + h * .36 * math.sin(a) + r], fill="#ffffff", outline="#000")
    d.ellipse([x0 + 10, y0 + 10, x0 + w - 10, y0 + h - 10], fill="#ffffff")
    for i, (tx, ty) in enumerate(tail): r = 7 - i * 2; d.ellipse([tx - r, ty - r, tx + r, ty + r], fill="#ffffff", outline="#000")
def mini(s, f=.36): return s.resize((int(s.width * f), int(s.height * f)), Image.NEAREST)
def plus1(im, x, y, k, col): pop_icon(im, "+1", x, y, k, 0, col, 32, 1.6)
CY, RD = "#6ad8ff", "#ff5050"
SCORE = [(95.6, 4, 3), (12.6, 0, 0), (20.0, 1, 0), (31.0, 1, 1), (40.2, 1, 2), (48.5, 1, 3), (69.4, 2, 3), (77.6, 3, 3)]
# ---------------- CENAS ----------------
def c0(t):  # gancho: o PRÊMIO (microfone dourado) + título
    global ZOOM
    k = t; im = dark(stage(), 70 + 40 * math.sin(k * 3) ** 2); mic(im, 135, 326, 1.4, t)
    L = Image.new("RGBA", im.size); ImageDraw.Draw(L).polygon([(125, 20), (145, 20), (190, 330), (80, 330)], fill=(255, 230, 140, 40)); im.alpha_composite(L)
    put(im, SPR(T, 1.1, who="freddy", mood="angry", arm=1), lerp(-90, 50, eo((k - .4) / .5)), 520, sh=False); put(im, SPR(WF, 1.1, True, arm=1, jaw=3), lerp(360, 220, eo((k - .7) / .5)), 520, sh=False)
    if k > .4: TXT.append(("TOYS", 120, 120, CY))
    if k > .7: TXT.append(("VS", 260, 100, "#ffe040"))
    if k > 1.0: TXT.append(("WITHERED", 380, 110, RD))
    ZOOM = (2, 135, 300, 0) if k < .4 else None
    return wipe(im, t, 3.7)
def c1(t):  # palco: Toys cantam com o microfone; Withered saem da cortina querendo o palco; BB vira juiz
    global ZOOM
    k = t - 4.0; aud = [(SPR(BB, .74, arms="up", mouth="open", balloon=False, jump=abs(int(6 * math.sin(k * 7)))), 34, 476), (SPR(BB, .74, who="jj", arms="up", mouth="open", balloon=False, jump=abs(int(6 * math.cos(k * 7)))), 238, 476)]
    if k < 3.0:
        it = [(AN("tf_pose", k, .62), 100, 326), (SPR(T, .62, who="bonnie", arm=2, jaw=int(k * 6) % 2 * 3), 45, 326), (SPR(T, .62, who="chica", arm=2, jaw=int(k * 6 + 1) % 2 * 3), 222, 326), (SPR(M, .5, up=True, sway=int(4 * math.sin(k * 4))), 175, 120, {"sh": False})] + aud
        im = stage(False, it); mic(im, 135, 326, .9, t); notes(im, k, (60, 130, 210), 190); ZOOM = (2, 135, 250, 0) if k < 1.0 else None; return opening(im, k, 0, .3)
    if k < 5.4:  # cortina treme, olhos no escuro
        op = k > 4.2; it = [(SPR(T, .62, who="bonnie", mood="shock"), 45, 326), (SPR(T, .62, who="freddy", mood="shock"), 100, 326), (SPR(T, .62, who="chica", mood="shock", arm=5), 222, 326), (SPR(M, .5, up=True, jaw=4), 175, 120, {"sh": False}),
                                (SPR(BB, .74, mouth="o", balloon=False), 34, 476), (SPR(BB, .74, who="jj", mouth="o", balloon=False), 238, 476)]
        im = stage(op, it, shake(k, 2) if k > 3.4 else 0); mic(im, 135, 326, .9, t)
        if op:
            for i, (x, y, c) in enumerate(((120, 190, (255, 220, 120)), (150, 175, (255, 80, 80)), (130, 230, (255, 255, 255)), (160, 215, (255, 200, 60)))):
                if k > 4.2 + i * .2: eyes_glow(im, x, y, c)
        for i, x in enumerate((45, 100, 222)): pop_icon(im, "?" if k < 4.2 else "!", x, 186, k, 3.2 + (1.0 if k > 4.2 else 0) + i * .1, "#ffe040" if k < 4.2 else RD, 24, 1.3)
        return im
    if k < 7.6:  # Withered avançam para o meio do salão e apontam o microfone
        q = eo((k - 5.4) / 1.4); it = [(SPR(T, .62, who="bonnie", mood="shock"), 45, 326), (SPR(T, .62, who="freddy", arm=4, mood="angry"), 100, 326), (SPR(T, .62, who="chica", mood="shock", arm=5), 222, 326)]
        for i, (f, kw, x1) in enumerate(((WB, {}, 40), (WF, {"arm": 1 if k > 6.9 else 0}, 100), (WC, {}, 168), (FX, {"jaw": 8, "arm": 1 if k > 7 else 0}, 232))):
            y = lerp(330, 432, q); it.append((SPR(f, D(y), step=(1, 0, -1, 0)[int(k * 8 + i) % 4] if q < 1 else 0, **kw), lerp(135 + (i - 1.5) * 14, x1, q), y))
        im = stage(True, it); mic(im, 135, 326, .9, t); return im
    # 7.6..10: BB entra como juiz, apita; placar aparece
    kk = k - 7.6; it = [(SPR(T, .62, who="freddy", arm=4, mood="angry"), 100, 326), (SPR(T, .62, who="bonnie", mood="angry"), 45, 326), (SPR(T, .62, who="chica", mood="angry", arm=4), 222, 326),
                         (SPR(WB, .8), 40, 432), (SPR(WF, .8, arm=4), 100, 432), (SPR(WC, .8), 168, 432), (SPR(FX, .8, jaw=8), 232, 432)]
    im = stage(True, it); mic(im, 135, 326, .9, t); bx = lerp(-40, 135, eo(kk / .7))
    ref(im, bx, 478, t, flag="chk" if kk > 1.0 else None, sc=1.0)
    if kk > 1.0: pop_icon(im, "!", 135, 250, kk, 1.0, "#ffffff", 32, 1.2)
    return wipe(im, k, 9.7)
def r1(t):  # RODADA 1: corrida dos Bonnies até a bandeira
    k = t - 15.2
    if k < 1.2: return card(t, k, 1, SPR(T, 1., who="bonnie", arm=3, mood="angry"), SPR(WB, 1., True, arm=0), ico_flag)
    k -= 1.2
    if k < 1.0:
        im = hall(0, [(SD(T, 462, who="bonnie", crouch=6, lean=6), 60, 462), (SD(WB, 412, crouch=6, lean=6), 90, 412)], extra=lambda bg: ref(bg, 165, 398, t, "chk" if k > .6 else None))
        for i, s in enumerate(("3", "2", "1")): pop_icon(im, s, 135, 120, k, i * .3, "#ffffff", 32, .3)
        return opening(im, k, 0, .2)
    r = k - 1.0; wbx = 90 + 300 * r; crash = wbx >= 320; tbx = min(60 + 150 * r, 640 + 0 * r)
    def back(bg):
        ref(bg, 650, 398, t, "chk" if tbx >= 600 else None); d = ImageDraw.Draw(bg)
        for y in range(398, 480, 6): d.line([610, y, 610, y + 3], fill="#ffffff", width=2)  # linha de chegada
    it = [(AD("tb_corre", r, 462) if tbx < 600 else SD(T, 462, who="bonnie", arm=2, mood="smile", crouch=0 if int(r * 4) % 2 else 6), tbx, 462 - (0 if tbx < 600 else abs(int(14 * math.sin(r * 8)))))]
    if not crash: it.append((AD("wb_corre", r, 412), wbx, 412))
    else: c = r - 230 / 300; it.append((SD(WB, 412, eyes="off", lean=-6), 330 - 50 * eo(c / .5), 412, {"rot": int(-80 * eo(c / .5))}))
    cam = cl(tbx - 120, 0, 540)
    if crash: c = r - 230 / 300; cam = lerp(200, cam, ee((c - 1.0) / .6)) if c < 1.6 else cam
    if crash and c < .8: ZOOM_[0] = (2, 300 - cam, 330, 0)
    im = hall(cam, it, broken=crash, extra=back)
    if crash:
        c = r - 230 / 300; burst(im, 345 - cam, 330, c / .4); dust(im, 345 - cam, 340, cl(c / .8), 14, 40)
        if c > .5: dizzy(im, 290 - cam, 370, t)
    if tbx >= 600: plus1(im, tbx - cam, 220, t - 20.0, CY)
    if 1.1 < r < 2.4 and not crash: pop_icon(im, "!", tbx - cam, 260, r, 1.1, "#ffe040", 24, 1)
    return wipe(im, k, 7.4)
def r2(t):  # RODADA 2: sumô das Chicas no círculo
    global ZOOM
    k = t - 24.0
    if k < 1.2: return card(t, k, 2, SPR(T, 1., who="chica", arm=3, mood="angry"), SPR(WC, 1., True, arm=3, jaw=4), ico_ring)
    k -= 1.2; cam = 540; cx = 675
    def ring(bg): ImageDraw.Draw(bg).ellipse([cx - 78, 436, cx + 78, 460], outline="#ffffff", width=3); ref(bg, 770, 398, t, RD if k > 5.8 else None)
    if k < 4.0:
        o = int(10 * math.sin(k * 2.6)) if k > .6 else 0
        it = [(AD("tc_empurra", k, 448), 642 + o, 448), (SD(WC, 448, True, arm=3, jaw=4 + int(k * 6) % 2 * 3, lean=-8), 708 + o, 448)]
        im = hall(cam, it, extra=ring, fg=False); d = ImageDraw.Draw(im)
        if k > 1.2: sweat(d, 642 + o - cam + 18, 300); sweat(d, 708 + o - cam - 20, 296)
        if k < .6: pop_icon(im, "!", 135, 200, k, 0, "#ffffff", 32, .6)
        return opening(im, k, 0, .2)
    if k < 4.8:  # WC abre a boca: susto!
        im = hall(cam, [(SD(T, 448, who="chica", mood="shock", arm=5, crouch=0), 642, 448 - int(16 * math.sin(math.pi * cl((k - 4.3) / .4)))), (SD(WC, 448, True, arm=5, jaw=14, eyes="glow"), 708, 448)], extra=ring, fg=False)
        pop_icon(im, "!!", 102, 210, k, 4.3, RD, 32, .5); ZOOM = (2, 160, 330, shake(k, 3)); return im
    s = k - 4.8; q = eo(cl(s / .8)); cam = lerp(540, 490, q)
    it = [(SD(T, 448, who="chica", mood="shock" if s < 1.2 else "smile", eyes="on", arm=5), lerp(642, 560, q), 448, {"rot": int(70 * q)}), (SD(WC, 448, True, arm=2 if s > 1 else 3, jaw=6), lerp(708, 676, q), 448)]
    im = hall(cam, it, extra=ring, fg=False)
    if s < .9: speed(im, lerp(642, 560, q) - cam + 30, 410, -1); dust(im, 560 - cam, 450, cl(s / .9))
    if s > 1: plus1(im, 676 - cam, 200, t - 31.0, RD); pop_icon(im, "…", 560 - cam, 380, s, 1.2, "#8ad0ff", 24, 2)
    return wipe(im, k, 6.6)
def spot(im, cx, cy, rx, ry, a=150):
    M_ = Image.new("L", im.size, a); ImageDraw.Draw(M_).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=0); M_ = M_.filter(ImageFilter.GaussianBlur(12))
    im.paste((0, 0, 0, 255), mask=M_) if False else im.alpha_composite(Image.merge("RGBA", (Image.new("L", im.size, 0),) * 3 + (M_,)))
def ico_rope(im, x, y):
    d = ImageDraw.Draw(im); d.line([x - 30, y, x + 30, y], fill="#c89a5a", width=4); d.polygon([(x - 4, y), (x + 4, y), (x, y + 12)], fill=RD); d.line([x, y - 14, x, y + 20], fill="#ffffff", width=2)
def ico_chair(im, x, y):
    d = ImageDraw.Draw(im); d.rectangle([x - 12, y, x + 12, y + 5], fill="#d82a3a"); d.rectangle([x + 8, y - 22, x + 12, y], fill="#d82a3a"); d.line([x - 10, y + 5, x - 10, y + 20], fill="#c8c8d0", width=2); d.line([x + 10, y + 5, x + 10, y + 20], fill="#c8c8d0", width=2)
_CH = {}
def CHAIR(sc):  # cadeira como sprite (entra na ordem de profundidade)
    if sc not in _CH:
        c = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(c)
        for x in (44, 92): d.rectangle([x, 140, x + 4, 188], fill="#9a9aa4"); d.line([x, 140, x, 188], fill="#d8d8e0")
        d.rectangle([40, 132, 100, 144], fill="#d82a3a", outline="#2a0a10"); d.line([42, 133, 98, 133], fill="#ff7a8a")
        d.rectangle([88, 84, 100, 134], fill="#d82a3a", outline="#2a0a10"); d.rectangle([84, 80, 104, 100], fill="#d82a3a", outline="#2a0a10"); d.line([86, 82, 102, 82], fill="#ff7a8a")
        _CH[sc] = c.resize((int(140 * sc), int(200 * sc)), Image.NEAREST)
    return _CH[sc]
def boombox(d, x, y, on, t):
    d.rectangle([x - 18, y - 22, x + 18, y], fill="#2a2a34", outline="#000"); d.line([x - 12, y - 22, x - 6, y - 30, x + 6, y - 30, x + 12, y - 22], fill="#8a8a94", width=2)
    for sx in (-9, 9): r_ = 6 + (1 if on and int(t * 8) % 2 else 0); d.ellipse([x + sx - r_, y - 11 - r_, x + sx + r_, y - 11 + r_], fill="#101014", outline="#6a6a74")
    d.rectangle([x - 3, y - 20, x + 3, y - 16], fill="#5aff5a" if on else "#ff3a3a")
_SIT = {}
def WSIT(sc, jaw=4):
    key = (sc, jaw)
    if key not in _SIT:
        b = WF(arm=4, jaw=jaw); c = Image.new("RGBA", (140, 200)); c.alpha_composite(b.crop((0, 0, 140, 142)), (0, 14)); d = ImageDraw.Draw(c)
        L = ("#3a2410", "#6a4424", "#8a5e34")
        for sx in (-1, 1):
            x = 70 + sx * 15; d.ellipse([x - 14, 146, x + 14, 166], fill=L[1], outline="#140a04"); d.ellipse([x - 8, 149, x + 2, 157], fill=L[2])  # joelhos vindo para a frente
            d.rectangle([x - 8, 164, x + 8, 180], fill=L[1], outline="#140a04"); d.line([x - 4, 166, x - 4, 178], fill=L[0])  # canelas
            d.ellipse([x - 13, 174, x + 13, 190], fill=L[0], outline="#140a04")  # pés
        _SIT[key] = finish(c, 9, 0).resize((int(140 * sc), int(200 * sc)), Image.NEAREST) if False else c.resize((int(140 * sc), int(200 * sc)), Image.NEAREST)
    return _SIT[key]
def ico_paint(im, x, y):
    d = ImageDraw.Draw(im); d.ellipse([x - 22, y - 12, x + 22, y + 14], fill="#e8d0a0", outline="#000"); d.ellipse([x + 6, y + 2, x + 14, y + 10], fill="#000")
    for i, c in enumerate(("#e83a3a", "#3a7ae8", "#f0c020", "#3ad04a")): d.ellipse([x - 16 + i * 8, y - 8 + (i % 2) * 3, x - 10 + i * 8, y - 2 + (i % 2) * 3], fill=c)
def easel(d, cx, top, w=56, h=72):
    d.line([cx - w // 2 + 6, top + h, cx - w // 2 - 4, 452], fill="#6a4424", width=3); d.line([cx + w // 2 - 6, top + h, cx + w // 2 + 4, 452], fill="#6a4424", width=3); d.line([cx, top - 8, cx, 452], fill="#5a3a1a", width=3)
    d.rectangle([cx - w // 2 - 2, top + h, cx + w // 2 + 2, top + h + 4], fill="#8a5a2a")
    d.rectangle([cx - w // 2, top, cx + w // 2, top + h], fill="#fbf6ea", outline="#3a2a1a")
_MS = None
def mangle_art(d, cx, top, p):  # desenho torto da Mangle (vai aparecendo traço a traço)
    global _MS
    if _MS is None:
        rr = random.Random(4); _MS = []
        face = [(cx + 16 * math.cos(a) + rr.randint(-3, 3), top + 40 + 18 * math.sin(a) + rr.randint(-3, 3)) for a in [i * .5 for i in range(14)]]
        _MS.append(("l", face, "#e8a070", 2))
        for i in range(4): _MS.append(("l", [(cx - 18 + i * 9, top + 24 + rr.randint(-2, 2)), (cx - 12 + i * 9, top + 12 + rr.randint(-3, 3))], ("#d82a3a", "#3a4ab8")[i % 2], 3))
        _MS += [("e", (cx - 8, top + 36, 5), "#3a8ae0", 0), ("e", (cx + 9, top + 34, 3), "#3a8ae0", 0), ("l", [(cx - 8, top + 50), (cx + 1, top + 55), (cx + 10, top + 48)], "#a01a2a", 2),
                ("l", [(cx - 4, top + 60), (cx - 10, top + 70), (cx + 8, top + 68)], "#d82a3a", 3), ("e", (cx + 22, top + 14, 6), "#e02a2a", 0), ("l", [(cx + 20, top + 20), (cx + 12, top + 40)], "#555", 1)]
    for kind, a, c, w in _MS[:int(p * len(_MS))]:
        if kind == "l": d.line(a, fill=c, width=w)
        else: d.ellipse([a[0] - a[2], a[1] - a[2], a[0] + a[2], a[1] + a[2]], fill=c)
def foxy_art(im, cx, top, p):  # retrato caprichado do Foxy (pintado de cima para baixo)
    d = ImageDraw.Draw(im); h = int(64 * p)
    if h < 1: return
    d.rectangle([cx - 24, top + 4, cx + 24, top + 4 + h], fill="#bfe4ff")
    por = mini(SPR(BB, .9, mouth="smile"), .4); por = por.crop((0, 0, por.width, min(por.height, h + 4)))
    im.alpha_composite(por, (int(cx - por.width / 2), top + 4))
    if p >= 1: d.rectangle([cx - 27, top + 1, cx + 27, top + 71], outline="#e0b020", width=3); [star(d, cx + dx, top + dy, 2, "#ffffff") for dx, dy in ((-18, 10), (18, 14), (-14, 60))]
def r3(t):  # RODADA 3: CONCURSO DE DESENHO do BB. Mangle se esforça (desenho torto); Foxy pinta com o gancho e vence
    global ZOOM
    k = t - 33.0
    if k < 1.2: return card(t, k, 3, SPR(M, 1., jaw=3), SPR(FX, 1., True, jaw=8, hook=2), ico_paint)
    k -= 1.2; cam = 270
    if k < .9:  # BB faz pose de modelo (flash)
        im = hall(cam, [(SD(BB, 460, arms="up", mouth="smile", balloon=False), 405, 460)], fg=False); spot(im, 135, 400, 110, 110)
        if .3 < k < .45: im.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, 150)))
        star(ImageDraw.Draw(im), 175, 260, 6, "#ffffff"); ZOOM = (2, 135, 330, 0); return opening(im, k, 0, .2)
    k -= .9; pM = cl(k / 2.9); pF = cl((k - .3) / 2.7); draw = k < 3.0; judge = k > 3.4
    bbx = lerp(-30, 100, cl((k - 3.4) / .6)) if k < 4.4 else lerp(100, 170, eo(cl((k - 4.5) / .5)))
    mj = int(8 * math.sin(k * 14)) if draw else 0
    it = [(SD(M, 436, sway=mj, jaw=6 if draw else (3 if k < 5.1 else 0), eyes="on" if k < 5.1 else "closed"), 40 + cam, 436),
          (SD(FX, 436, hook=1, arm=(2 if int(k * 5) % 2 else 1) if draw else (2 if k > 5.1 else 0), jaw=4 if draw else 6 + 6 * (int(k * 6) % 2) * (k > 5.1), eye_="on"), 232 + cam, 436)]
    if judge: it.append((SD(BB, 470, arms="point" if k > 4.9 else "none", mouth="o" if k < 4.9 else "open", balloon=False, step=(1, 0, -1, 0)[int(k * 8) % 4] if 3.4 < k < 4.0 or 4.5 < k < 5.0 else 0), bbx + cam, 458))
    def mid(bg):
        d = ImageDraw.Draw(bg); easel(d, 100 + cam, 250); easel(d, 170 + cam, 250)
    im = hall(cam, it, extra=mid, fg=False); spot(im, 135, 380, 150, 140); d = ImageDraw.Draw(im)
    mangle_art(d, 100, 250, pM); foxy_art(im, 170, 250, pF)
    if draw:  # pincel / gancho tocando a tela
        rr = random.Random(int(k * 12)); px, py = 100 + rr.randint(-18, 18), 262 + rr.randint(0, 50); d.line([66, 330, px, py], fill="#d82a3a", width=2); d.ellipse([px - 2, py - 2, px + 2, py + 2], fill="#3a4ab8")
        hx, hy = 232 - 40, 436 - int((188 - (44 if int(k * 5) % 2 else 84)) * D(436)); fx_, fy_ = 170 + rr.randint(-16, 16), 262 + int(60 * pF); d.line([hx, hy, fx_, fy_], fill="#c8c8d0", width=2)
        c_ = ("#e83a3a", "#3a7ae8", "#f0c020", "#3ad04a")[int(k * 6) % 4]; d.ellipse([fx_ - 3, fy_ - 3, fx_ + 3, fy_ + 3], fill=c_)
        for i in range(4): sp = random.Random(i + int(k * 3)); d.point((214 + sp.randint(-10, 10), 330 + sp.randint(-30, 20)), fill=c_)
        sweat(d, 52, 250); 
    if 4.0 < k < 4.6: pop_icon(im, "?", 100, 214, k, 4.0, "#ffe040", 24, .6)
    if k > 5.0:
        pop_icon(im, "!", 170, 214, k, 5.0, "#ffe040", 32, 1); [star(d, 170 + 34 * math.cos(n * 1.6 + k * 4), 286 + 40 * math.sin(n * 1.6 + k * 4), 3) for n in range(4)]
        hx, hy = handp(bbx, 458, D(458), 50, 92); flagp(im, int(hx), int(hy), RD, t, .9); plus1(im, 232, 180, t - 40.2, RD); pop_icon(im, "…", 40, 250, k, 5.2, "#8ad0ff", 24, 2)
    ZOOM = (2, 135, 290, 0) if 3.0 < k < 3.5 else None
    return opening(wipe(im, k, 6.5), k, 0, .2)
def cupcake(im, x, y, sc=1., squash=1., eyes="on", t=0):
    d = ImageDraw.Draw(im); w, h = 16 * sc / squash ** .5, 24 * sc * squash; ty = y - h * .42
    d.polygon([(x - w * .78, ty), (x + w * .78, ty), (x + w * .6, y), (x - w * .6, y)], fill="#d0621e", outline="#3a1606")
    for i in range(-3, 4): d.line([x + i * w * .2, ty + 2, x + i * w * .16, y - 1], fill="#a84410" if i % 2 else "#e8803a")
    d.chord([x - w, y - h, x + w, y - h * .2], 180, 360, fill="#e0306e", outline="#4a0620"); d.rectangle([x - w + 1, y - h * .6, x + w - 1, ty + 2], fill="#e0306e")
    for i in range(-2, 3): d.ellipse([x + i * w * .42 - w * .2, ty - 2, x + i * w * .42 + w * .2, ty + h * .08], fill="#e0306e", outline="#4a0620")
    d.line([x - w, y - h * .6, x - w, ty], fill="#4a0620"); d.line([x + w, y - h * .6, x + w, ty], fill="#4a0620")
    for i in range(10): rx, ry = x + w * .8 * math.sin(i * 2.3), y - h * (.5 + .35 * abs(math.cos(i * 1.7))); d.point((rx, ry), fill="#f05a90" if i % 2 else "#b8205a")
    d.ellipse([x - w * .5, y - h * .97, x - w * .05, y - h * .82], fill="#ff8ab8")
    d.rectangle([x - w * .22, ty, x - w * .03, ty + h * .14], fill="#ffffff", outline="#000"); d.rectangle([x + w * .03, ty, x + w * .22, ty + h * .14], fill="#ffffff", outline="#000")
    for sx in (-1, 1):
        ex, ey, er = x + sx * w * .44, y - h * .62, 4.2 * sc
        if eyes == "on":
            d.ellipse([ex - er - 1, ey - er * .85 - 2, ex + er + 1, ey + er * .85 + 1], fill="#000"); d.ellipse([ex - er, ey - er * .8, ex + er, ey + er * .8], fill="#ffffff")
            d.ellipse([ex + sx * er * .2 - er * .5, ey - er * .5, ex + sx * er * .2 + er * .5, ey + er * .5], fill="#f0b818", outline="#8a5a00"); d.ellipse([ex + sx * er * .2 - er * .22, ey - er * .22, ex + sx * er * .2 + er * .22, ey + er * .22], fill="#000"); d.point((ex + sx * er * .2 + 1, ey - 1), fill="#ffffff")
        else: d.line([ex - er, ey, ex + er, ey], fill="#000", width=2)
    ch = 12 * sc
    for j in range(int(ch)): d.line([x - 1.5 * sc, y - h - j, x + 1.5 * sc, y - h - j], fill="#f8e070" if (j // 3) % 2 else "#fff6d0")
    fl = 1.5 * math.sin(t * 30); fy = y - h - ch
    d.polygon([(x + fl, fy - 7 * sc), (x - 2.2 * sc, fy - 1), (x + 2.2 * sc, fy - 1)], fill="#ffa020"); d.ellipse([x - 1.3 * sc, fy - 3.5 * sc, x + 1.3 * sc, fy], fill="#ffe060")
def mpiece(d, X, Y, S=2):  # cabeça da Mangle presa na corda (desenhada 1x, ampliada S)
    tmp = Image.new("RGBA", (32, 32)); x = y = 14; dd = d; d = ImageDraw.Draw(tmp)
    d.polygon([(x - 7, y - 4), (x - 4, y - 13), (x - 1, y - 5)], fill="#ffffff", outline="#000"); d.polygon([(x + 1, y - 5), (x + 4, y - 13), (x + 7, y - 4)], fill="#ffffff", outline="#000")
    d.polygon([(x - 5, y - 6), (x - 4, y - 10), (x - 3, y - 6)], fill="#ff7ac0"); d.polygon([(x + 3, y - 6), (x + 4, y - 10), (x + 5, y - 6)], fill="#ff7ac0")
    d.ellipse([x - 8, y - 7, x + 8, y + 6], fill="#f4f0f4", outline="#000"); d.polygon([(x - 2, y + 1), (x + 10, y + 3), (x + 9, y + 8), (x - 2, y + 6)], fill="#f4f0f4", outline="#000")
    d.ellipse([x - 6, y - 4, x - 1, y + 1], fill="#ffd030", outline="#000"); d.point((x - 4, y - 2), fill="#000"); d.ellipse([x + 1, y - 2, x + 5, y + 2], fill="#ff8ac0")
    d.ellipse([x + 8, y + 2, x + 11, y + 5], fill="#e02040", outline="#000"); d.line([x, y + 6, x + 8, y + 7], fill="#ff3a8a", width=2)
    tmp = tmp.resize((32 * S, 32 * S), Image.NEAREST); dd._image.alpha_composite(tmp, (int(X - 14 * S), int(Y - 14 * S))) if dd._image.mode == "RGBA" else dd._image.paste(tmp, (int(X - 14 * S), int(Y - 14 * S)), tmp)
def locker(im, x, yb, kh, t=0):  # armário de metal; amassa no impacto
    d = ImageDraw.Draw(im); dn = kh >= 0; sh = int(3 * math.sin(kh * 60) * max(0, 1 - kh * 2)) if dn else 0; x += sh
    d.rectangle([x - 26, yb - 96, x + 26, yb], fill="#7a8494", outline="#1a1e26", width=2); d.line([x, yb - 94, x, yb - 2], fill="#2a303a", width=2)
    for sx in (-13, 13):
        for y in range(yb - 88, yb - 70, 4): d.line([x + sx - 7, y, x + sx + 7, y], fill="#2a303a")
        d.rectangle([x + sx + (4 if sx < 0 else -6), yb - 54, x + sx + (6 if sx < 0 else -4), yb - 46], fill="#c8ccd4")
    d.line([x - 24, yb - 94, x - 24, yb - 4], fill="#aab4c4"); d.line([x - 26, yb - 96, x + 26, yb - 96], fill="#aab4c4")
    if dn:  # amassado: buraco côncavo + vincos + parafuso solto
        d.polygon([(x - 26, yb - 62), (x - 6, yb - 56), (x + 2, yb - 44), (x - 6, yb - 30), (x - 26, yb - 26)], fill="#4a5260", outline="#1a1e26")
        d.polygon([(x - 26, yb - 56), (x - 12, yb - 50), (x - 8, yb - 42), (x - 14, yb - 34), (x - 26, yb - 32)], fill="#353b46")
        for a, b_ in (((x - 6, yb - 56), (x + 12, yb - 68)), ((x + 2, yb - 44), (x + 20, yb - 40)), ((x - 6, yb - 30), (x + 8, yb - 16)), ((x - 12, yb - 50), (x - 20, yb - 70))): d.line([a, b_], fill="#1a1e26", width=1)
        d.line([x - 26, yb - 62, x - 22, yb - 58], fill="#c8d0dc")
        if kh < .5:
            rr = random.Random(int(kh * 40))
            for _ in range(12): a = rr.uniform(-3.0, .3); r_ = rr.uniform(8, 40) * kh * 2.5; d.line([x - 26, yb - 44, x - 26 + r_ * math.cos(a), yb - 44 + r_ * math.sin(a)], fill=rr.choice(["#fff6a0", "#ffd040", "#ffffff"]), width=2)
def crates(im, x, yb, kh, cols=("#a87a40", "#c89a5a")):  # pilha de caixas: inteira (kh<0) ou voando com confete (kh>=0)
    pos = [(-14, 0), (14, 0), (0, -24), (-2, -48)]; rr = random.Random(11)
    for i, (dx, dy) in enumerate(pos):
        c = Image.new("RGBA", (30, 26)); dd = ImageDraw.Draw(c); dd.rectangle([1, 1, 28, 24], fill=cols[i % 2], outline="#3a2410", width=2); dd.line([14, 1, 14, 9], fill="#e8d8a8", width=4); dd.rectangle([5, 13, 12, 20], fill="#f4ecd4"); star(dd, 21, 16, 3, "#d82a3a")
        if kh < 0: im.alpha_composite(c, (int(x + dx - 15), int(yb + dy - 25)))
        else:
            vx = (dx * 6 + rr.randint(20, 70)) * (1 if i % 2 else -.6); vy = -rr.randint(90, 160); q = min(kh, 1.4)
            px, py = x + dx + vx * q, yb + dy - 12 + vy * q + 220 * q * q
            if py > yb: py = yb - 6
            c = c.rotate(int(q * rr.randint(200, 500)), Image.NEAREST, expand=True); im.alpha_composite(c, (int(px - c.width / 2), int(py - c.height / 2)))
    if 0 <= kh < 1.2:
        d = ImageDraw.Draw(im); rr = random.Random(5)
        for _ in range(40): a = rr.uniform(-3.1, 0); v = rr.uniform(40, 120); d.rectangle([x + v * kh * math.cos(a), yb - 30 + v * kh * math.sin(a) + 120 * kh * kh, x + v * kh * math.cos(a) + 2, yb - 28 + v * kh * math.sin(a) + 120 * kh * kh], fill=rr.choice(["#ff5a8a", "#ffe040", "#5ad0ff", "#7aff7a"]))
def r4(t):  # RODADA 4: DANÇA DA CADEIRA. BB (DJ) para a música; Withered Freddy empurra com a barriga e senta; Toy Freddy cai sentado no chão
    global ZOOM
    k = t - 42.0
    if k < 1.2: return card(t, k, 4, SPR(T, 1., who="freddy", arm=5, mood="smile"), SPR(WF, 1., True, arm=4, jaw=4), ico_chair)
    k -= 1.2; cam = 270; cx, cy = 135, 448; on = .6 < k < 3.4
    def back(bg):
        d = ImageDraw.Draw(bg); boombox(d, 335, 400, on, t); ref(bg, 300, 398, t, RD if k > 5.2 else None, arms="point" if 3.2 < k < 3.6 else "none", sc=.6)
    a = (k - .6) * 2.4 if k > .6 else 0; a = min(a, 2.8 * 2.4)
    pT = (cx + 92 * math.cos(a + math.pi), cy + 14 * math.sin(a + math.pi)); pW = (cx + 92 * math.cos(a), cy + 14 * math.sin(a))
    walk = on; dirT = math.sin(a + math.pi) > 0
    it = [(CHAIR(D(cy)), cx + cam + (16 if k > 4.7 else 0), cy - 1, {"sh": True, "br": False})]
    if k < 3.7:
        frz = 3.4 <= k < 3.7
        it.append((AD("tf_andar", k, pT[1], dirT) if walk else SD(T, pT[1], who="freddy", mood="shock" if frz else "smile", arm=5 if frz else 0), pT[0] + cam, pT[1]))
        it.append((AD("wf_andar", k, pW[1], not dirT) if walk else SD(WF, pW[1], True, arm=5 if frz else 0, jaw=6 if frz else 0), pW[0] + cam, pW[1]))
    else:
        q = ee(cl((k - 3.7) / .4)); tx, wx = lerp(pT[0], 112, q), lerp(pW[0], 156, q)
        if k < 4.1: it += [(AD("tf_carga", k, cy, rate=14), tx + cam, cy), (SD(WF, cy, True, arm=3, lean=-8, jaw=6), wx + cam, cy)]
        else:
            b = cl((k - 4.1) / .7); it.append((SPR(T, lerp(D(cy), .66, b), who="freddy", eyes="stun" if b >= 1 else "on", mood="shock"), lerp(112, 92, b) + cam, cy - 110 * math.sin(math.pi * b), {"rot": int(lerp(0, 450, b))}))
            s_ = cl((k - 4.3) / .4)
            if s_ < 1: it.append((SD(WF, cy, True, arm=3, crouch=int(14 * s_), jaw=4), lerp(156, 135, s_) + cam, cy + 1))
            else: it.append((WSIT(D(cy), 4 + 4 * (int(k * 6) % 2)), 135 + cam, cy + 1, {"br": False}))
    im = hall(cam, it, extra=back, fg=False); spot(im, 135, 410, 150, 110); d = ImageDraw.Draw(im)
    if on: notes(im, k, (55, 80), 360)
    if 3.4 <= k < 3.7: pop_icon(im, "!", pT[0], 220, k, 3.4, "#ffe040", 32, .4); pop_icon(im, "!", pW[0], 220, k, 3.4, "#ffe040", 32, .4)
    if 4.0 < k < 4.4: burst(im, 134, 380, (k - 4.0) / .35, "#ffffff", 34); pop_icon(im, "BOING", 134, 300, k, 4.0, "#ffe040", 16, .6)
    if k > 4.8: dizzy(im, 92, 410, t); dust(im, 92, 456, cl((k - 4.8) / .6))
    if k > 5.3: plus1(im, 135, 180, t - 48.5, RD)
    ZOOM = None
    return opening(wipe(im, k, 7.4), k, 0, .2)
def sad(t):  # 1x3: Toys tristes... mas o Toy Freddy levanta decidido (gancho)
    global ZOOM
    k = t - 51.0; cam = 540; j = lambda i: abs(int(10 * math.sin(k * 7 + i))); up = k > 2.0
    it = [(SD(WB, 400, arm=2), 600, 400 - j(0)), (SD(WF, 400, arm=2, jaw=4), 660, 400 - j(1)), (SD(WC, 400, arm=2, jaw=8), 720, 400 - j(2)), (SD(FX, 400, jaw=10, arm=1), 780, 400 - j(3)),
          (SD(T, 470, who="bonnie", eyes="closed" if not up else "on", crouch=14 if not up else 6, mood="shock" if up else "smile"), 600, 476), (SD(T, 470, who="chica", eyes="closed" if not up else "on", crouch=14 if not up else 6, arm=0), 744, 476)]
    it.append((SD(T, 470, who="freddy", eyes="closed", crouch=14) if not up else SD(T, 470, who="freddy", arm=1, mood="angry", jaw=3), 672, 478 - (int(30 * math.sin(math.pi * cl((k - 2.0) / .4))) if up else 0)))
    im = dark(hall(cam, it, fg=False), 50 if not up else 20); d = ImageDraw.Draw(im)
    for x0 in (60, 132, 204):
        if up and x0 == 132: continue
        d.ellipse([x0 - 30, 196, x0 + 6, 222], fill="#5a6070"); d.ellipse([x0 - 12, 186, x0 + 30, 222], fill="#6a7080")
        for i in range(4): yy = 226 + (int(k * 120) + i * 23) % 80; d.line([x0 - 18 + i * 12, yy, x0 - 20 + i * 12, yy + 6], fill="#8ad0ff", width=2)
    if up: pop_icon(im, "!", 132, 230, k, 2.0, "#ffe040", 32, 2); burst(im, 132, 300, (k - 2.0) / .4, "#ffe040", 30)
    ZOOM = (2, 132, 330, 0) if 2.3 < k < 3.6 else None
    return opening(wipe(im, k, 3.7), k, 0, .3)
def badge(im, n, ok=False):  # selo do passo do plano (igual ao da nuvem)
    d = ImageDraw.Draw(im); d.ellipse([12, 44, 44, 76], fill="#ffffff", outline="#000", width=2); icon(im, str(n), 28, 50, "#2a2a30", 16)
    if ok: d.line([38, 70, 46, 80], fill="#3ad04a", width=4); d.line([46, 80, 62, 56], fill="#3ad04a", width=4)
def plan(t):  # o plano: lâmpada + nuvem grande com os 2 passos animados
    k = t - 55.0; cam = 300
    it = [(SD(T, 470, who="bonnie", lean=6, crouch=4, jaw=int(k * 5) % 2 * 3), 320, 474), (SD(T, 470, who="freddy", crouch=4, arm=2 if k > 1.2 else 0, jaw=3 if k > 1.2 else 0), 405, 478),
          (SD(T, 470, who="chica", lean=-6, crouch=4, arm=2 if k > 1.2 else 4), 490, 474), (SD(BB, 470, mouth="open" if k > 1.2 else "smile", arms="up" if k > 1.2 else "none", balloon=False), 356, 486, {"sq": .85})]
    im = dark(hall(cam, it, fg=False), 40); bulb(im, 105, 300, k - .6)
    if k > 1.4:
        cloud(im, 4, 14, 262, 240, [(110, 268), (104, 286)]); d = ImageDraw.Draw(im); ImageDraw.Draw(im).line([30, 208, 240, 208], fill="#c8c0b0", width=2)
        if k < 4.2:  # PASSO 1: BB leva o balão, Foxy segue, peça da Mangle prende o gancho, Foxy gira
            p = cl((k - 1.4) / 2.6); badge(im, 1, p > .95); bx = lerp(50, 200, min(1, p / .6)); fx = bx - 70
            s1 = mini(SPR(BB, .9, mouth="smile"), .75); im.alpha_composite(s1, (int(bx) - 48, 60))
            d.line([200, 30, 200, lerp(30, 120, cl((p - .45) / .2))], fill="#808088", width=2); d.ellipse([194, lerp(30, 120, cl((p - .45) / .2)) - 6, 206, lerp(30, 120, cl((p - .45) / .2)) + 6], fill="#ffffff", outline="#000")
            s2 = mini(SPR(FX, .9, jaw=6, hook=2, arm=1), .75); s2 = s2.rotate(int((p - .7) * 2400) if p > .7 else 0, Image.NEAREST, expand=True); im.alpha_composite(s2, (int(fx if p < .7 else 150) - 48, 62))
            if p < .6: [star(d, fx + 10 * i - 10, 104, 3, "#ff7ad0") for i in range(3)]
        else:  # PASSO 2: Toy Bonnie desliza por baixo, Withered Bonnie tropeça
            p = cl((k - 4.2) / 2.4); badge(im, 2, p > .95); s1 = mini(SPR(T, .9, who="bonnie", arm=2), .75).rotate(-70, Image.NEAREST, expand=True); im.alpha_composite(s1, (int(lerp(0, 150, p)), 130))
            s2 = mini(SPR(WB, .9), .75); im.alpha_composite(s2.rotate(int(-90 * cl((p - .45) * 3)), Image.NEAREST, expand=True), (int(110 - 20 * cl((p - .45) * 3)), 56))
            if p > .5: pop_icon(im, "!", 150, 70, p, .5, RD, 16, 1)
    return opening(wipe(im, k, 6.7), k, 0, .3)
def pA(t):  # Plano 1: BB atrai Foxy com balão; peça da Mangle prende o gancho -> pião -> caixas
    k = t - 62.0
    if k < 3.4:
        cam = lerp(0, 120, k / 3.4); bbx = lerp(120, 420, k / 3.4); fx = lerp(-40, 340, cl((k - .5) / 2.6))
        it = [(SD(BB, 456, mouth="smile", jump=abs(int(6 * math.sin(k * 9)))), bbx, 456), (SD(FX, 436, run=False, step=(1, 0, -1, 0)[int(k * 6) % 4] if k < 3.1 else 0, jaw=3, tilt=int(4 * math.sin(k * 5)), eye_="on", arm=1 if k > 2.7 else 0, hook=2), fx, 436)]
        im = hall(cam, it); d = ImageDraw.Draw(im)
        if k > 1.0: [star(d, fx - cam - 10 + 8 * i, 236 - 4 * abs(math.sin(k * 4 + i)), 2, "#ff7ad0") for i in range(3)]
        if k > 2.0: px = 314 - cam; yy = lerp(30, 352, eo((k - 2.0) / 1.3)); d.line([px, 28, px, yy], fill="#c8c8d0", width=2); mpiece(d, px, yy)
        badge(im, 1); return opening(im, k, 0, .3)
    r = k - 3.4
    if r < .6: ZOOM_[0] = (2, 200, 330, 0); cam = 120; it = [(SD(FX, 436, hook=2, arm=1, jaw=10), 340, 436), (SD(BB, 456, arms="up", mouth="o", balloon=True), 430, 456)]; im = hall(cam, it); d = ImageDraw.Draw(im); d.line([194, 28, 194, 352], fill="#c8c8d0", width=2); burst(im, 194, 352, r / .3, "#ffffff", 22); d = ImageDraw.Draw(im); mpiece(d, 194, 352, 2); pop_icon(im, "!", 220, 190, r, 0, RD, 32, .6); badge(im, 1); return im
    r -= .6; fx = 340 + 170 * eo(cl(r / 2.2)); cam = cl(fx - 135, 120, 540); crashed = r > 2.2
    it = [(SD(FX, 436, hook=2, arm=1, jaw=10, eye_="off" if crashed else "on"), fx if not crashed else 492, 436, {"rot": int(r * 1400) % 360 if not crashed else 70}), (SD(BB, 456, arms="up", mouth="open", balloon=True, jump=abs(int(10 * math.sin(r * 8)))), 330, 456)]
    im = hall(cam, it); d = ImageDraw.Draw(im); locker(im, 572 - cam, 452, (r - 2.2) if r > 2.2 else -1, t)
    if not crashed and r < 1.0: d.line([314 - cam, 28, fx - cam - 20, 350], fill="#c8c8d0", width=2); mpiece(d, fx - cam - 20, 350)
    if not crashed:
        for i in range(4): a = r * 20 + i * 1.57; d.arc([fx - cam - 70, 300, fx - cam + 70, 340], math.degrees(a), math.degrees(a) + 50, fill="#ffffff", width=2)
    else:
        burst(im, 540 - cam, 380, (r - 2.2) / .3, "#ffffff", 30); dust(im, 540 - cam, 430, cl((r - 2.2) / .8), 14, 40); dizzy(im, 492 - cam, 370, t)
        if r > 2.8: plus1(im, 330 - cam, 200, t - 69.4, CY)
    badge(im, 1, k > 7.4); return wipe(im, k, 9.7)
def pB(t):  # Plano 2: TB desliza sob WB -> WB derruba WC -> caixas
    k = t - 72.0; cam = 160 if k > 2.4 else lerp(300, 160, k / 2.4)
    wbx = 560 - 120 * k; wcx = 610 - 120 * k; tbx = 200 + 200 * max(0, k - .6); trip = k > 2.0
    it = []
    if not trip: it += [(AD("wb_corre", k, 430, True), wbx, 430), (SD(WC, 430, True, arm=5, jaw=8, step=(1, 0, -1, 0)[int(k * 8) % 4]), wcx, 430)]
    else:
        q = cl((k - 2.0) / 1.0); it += [(SD(WB, 430, True, eyes="off", lean=-6), lerp(320, 285, q), 430 - 50 * math.sin(math.pi * q), {"rot": int(100 * q)}), (SD(WC, 430, True, arm=5, jaw=10, eyes="off"), lerp(370, 300, q), 430, {"rot": int(70 * cl((k - 2.3) / .6))})]
    it.append((SD(T, 434, who="bonnie", crouch=10, arm=2, lean=8, mood="smile"), min(tbx, 380), 434, {"rot": -70 if 1.0 < k < 2.6 else 0}))
    im = hall(cam, it, broken=True)
    if k > 2.9: burst(im, 290 - cam, 350, (k - 2.9) / .4); dust(im, 290 - cam, 390, cl((k - 2.9) / .8), 16, 50); dizzy(im, 290 - cam, 330, t)
    if 1.0 < k < 2.6: speed(im, min(tbx, 380) - cam - 30, 430, 1, 3, 20)
    if k > 5.6: plus1(im, 380 - cam, 210, t - 77.6, CY)
    badge(im, 2, k > 5.6)
    return opening(wipe(im, k, 7.7), k, 0, .3)
def fin(t):  # FINAL 3x3: Freddys investem -> IMPACTO -> placar quebra
    global ZOOM
    k = t - 80.0
    if k < 2.0: return card(t, k, "!", SPR(T, 1., who="freddy", arm=3, mood="angry"), SPR(WF, 1., True, arm=3, jaw=6), ico_star)
    if k < 4.4:
        s = k - 2.0; im = Image.new("RGBA", (CW, CH), "#000"); a = dark(hall(250, [(SPR(T, 1.15, who="freddy", mood="angry", crouch=int(2 * math.sin(s * 8))), 385, 520)], fg=False), 40)
        b = dark(hall(450, [(SPR(WF, 1.15, True, arm=4, jaw=4 + int(s * 4) % 2 * 4), 585, 520)], fg=False), 40)
        sl = int(lerp(-270, 0, eo(s / .4))); im.alpha_composite(a.crop((0, 140, 270, 380)), (sl, 0)); im.alpha_composite(b.crop((0, 140, 270, 380)), (-sl, 240))
        ImageDraw.Draw(im).line([0, 240, 270, 236], fill="#ffe040", width=4); return im
    s = k - 4.4
    if s < 3.0:
        q = ee(s / 3.0) ** 1.5; tfx = lerp(250, 400, q); wfx = lerp(560, 410, q)
        it = [(AD("tf_carga", s, 445, rate=12), tfx, 445), (SD(WF, 445, True, step=(1, 0, -1, 0)[int(s * 12) % 4], lean=-8, arm=3, jaw=6), wfx, 445)]
        im = hall(270, it, extra=lambda bg: ref(bg, 405, 398, t, None)); speed(im, tfx - 270, 400, 1); speed(im, wfx - 270, 400, -1)
        ZOOM = (2, 135, 330, 0) if s > 2.2 else None; return im
    r = s - 3.0
    if r < .25: return Image.new("RGBA", (CW, CH), "#ffffff")
    q = eo(cl((r - .25) / .7))
    it = [(SPR(T, lerp(.9, .74, q), who="freddy", eyes="stun", mood="shock"), 395 - 30 * q, 445, {"rot": int(90 * q)}), (SPR(WF, lerp(.9, .74, q), True, eyes="off", jaw=8), 415 + 30 * q, 445, {"rot": int(-90 * q)})]
    im = hall(270 + shake(r, 6 * max(0, 1 - r)), it, extra=lambda bg: ref(bg, 405, 398, t, None, arms="up")); burst(im, 135, 360, (r - .25) / .6, "#ffe040", 80); dust(im, 135, 420, cl((r - .25) / 2.0), 24, 110)
    ZOOM = (1, 135, 240, shake(r, 8)) if r < 1 else None
    if r > 1.2: dizzy(im, 95, 400, t); dizzy(im, 175, 400, t); pop_icon(im, "?", 135, 200, r, 1.6, "#ffe040", 32, 3)
    return wipe(im, k, 11.7)
def res(t):  # EMPATE -> Mangle cai no interruptor -> música -> todos dividem o palco (placar vira coração) -> Foxy tenta levar o microfone
    global ZOOM
    k = t - 92.0
    if k < 4.2:  # EMPATE -> cupcake da Toy Chica nocauteia o Withered Freddy e levanta o Toy Freddy
        cam = 270; rW = 90 if k < .8 else (lerp(90, 25, ee((k - .8) / .8)) if k < 2.3 else lerp(25, 90, eo(cl((k - 2.3) / .25))))
        rT = 90 if k < 2.8 else lerp(90, 0, ee(cl((k - 2.8) / .5)))
        win = k > 3.3
        it = [(SPR(T, .74, who="freddy", eyes="stun" if k < 3.0 else "on", mood="smile" if win else "shock", arm=2 if win else 0), 362, 452 - (abs(int(8 * math.sin(k * 9))) if win else 0), {"rot": int(rT)}),
              (SPR(WF, .74, True, eyes="off" if k > 2.3 else "on", jaw=8 if k > 2.3 else 4, arm=0), 448, 452, {"rot": -int(rW)})]
        def bb_(bg):
            ref(bg, 405, 420, t, None, arms="up", sc=.8); hl, hr = handp(405, 420, .8, -38, 72), handp(405, 420, .8, 38, 72)
            if k < 3.4: flagp(bg, int(hl[0]), int(hl[1]), CY, t, 1.1); flagp(bg, int(hr[0]), int(hr[1]), RD, t, 1.1)
            else: flagp(bg, int(hl[0]), int(hl[1]) - int(12 * abs(math.sin(k * 8))), CY, t, 1.4)
        im = hall(cam, it, extra=bb_, fg=False); d = ImageDraw.Draw(im)
        if k < 2.8: dizzy(im, 92, 400, t)
        if k < 1.8: pop_icon(im, "=", 135, 170, k, .2, "#ffffff", 32, 1.6)
        if 1.3 < k < 2.0: pop_icon(im, "!", 178, 230, k, 1.3, RD, 32, .7)
        # cupcake: entra pulando, salta na cabeça do WF (BONK), vai até o TF e o levanta
        if 1.0 <= k < 1.9: q = (k - 1.0) / .9; cx_, cy_ = lerp(-12, 140, q), 458 - abs(math.sin(q * 9)) * 26; cupcake(im, cx_, cy_, 1.6, 1 - .25 * (abs(math.sin(q * 9)) < .15), "on", t)
        elif k < 2.3: q = (k - 1.9) / .4; cupcake(im, lerp(140, 190, q), lerp(458, 352, q) - 70 * math.sin(math.pi * q), 1.6, 1, "on", t)
        elif k < 2.8: q = (k - 2.3) / .5; cupcake(im, lerp(190, 120, q), lerp(352, 458, q) - 50 * math.sin(math.pi * q), 1.6, 1, "on", t)
        elif k < 3.3: cupcake(im, 112 + 4 * math.sin(k * 20), 458, 1.6, .75, "on", t)
        else: cupcake(im, 128, 458 - abs(math.sin(k * 9)) * 18, 1.6, 1, "on", t)
        if 2.25 < k < 2.7: burst(im, 190, 350, (k - 2.25) / .35, "#ffe040", 40); pop_icon(im, "BONK", 190, 290, k, 2.25, "#ffffff", 16, .5)
        if k > 2.5: dizzy(im, 178, 400, t)
        if 2.8 < k < 3.3: [d.line([100 + i * 8, 470, 100 + i * 8, 462], fill="#ffffff", width=2) for i in range(3)]
        if k > 3.3: plus1(im, 92, 200, t - 95.6, CY); [star(d, 92 + 50 * math.cos(n * 1.26 + k * 5), 300 + 40 * math.sin(n * 1.26 + k * 5), 3) for n in range(5)]
        return wipe(opening(im, k, 0, .3), k, 3.9)
    if k < 6.6:
        s = k - 4.2 + .4; fall = s > .9; my = 120 if s < .9 else (lerp(120, 205, eo((s - .9) / .3)) if s < 1.4 else 205); on = s > 1.2
        def sw_(bg): CN.switch(ImageDraw.Draw(bg), 400, 210, on)
        im = hall(270, [(SPR(M, .7, up=True, jaw=6 if fall else 3, eyes="stun" if on else "on", sway=int(6 * math.sin(s * 4)) if not fall else 0), 390, my, {"sh": False})], extra=sw_, fg=False)
        if not on: im = dark(im, 110)
        else: notes(im, s, (60, 130, 200), 330); burst(im, 130, 215, (s - 1.2) / .4, "#5aff5a", 30); dizzy(im, 120, 190, t)
        if .5 < s < .9: pop_icon(im, "!", 120, 150, s, .5, RD, 24, .4)
        ZOOM = (2, 125, 190, shake(s, 3) if 1.2 < s < 1.5 else 0); return im
    s = k - 6.6 + 1.0; fox = 2.6 < s < 4.8; fox_x = 232 if s < 2.6 else (232 + 32 * cl((s - 2.6) / .7) if s < 3.8 else lerp(264, 232, eo((s - 3.8) / .6)))
    bbx = 135 if s < 3.3 else (lerp(135, 236, cl((s - 3.3) / .4)) if s < 3.8 else lerp(236, 210, eo((s - 3.8) / .6)) if s < 4.4 else lerp(210, 135, cl((s - 4.4) / .4)))
    grab = 3.3 < s < 4.4; dn = lambda i: int(6 * math.sin(s * 8 + i))
    it = [(SPR(WB, .55, arm=2, lean=dn(0)), 40, 326), (SPR(WF, .55, arm=2, jaw=int(s * 6) % 2 * 3, lean=dn(1)), 100, 326), (SPR(WC, .55, arm=2, jaw=6, lean=dn(2)), 166, 326),
          (SPR(FX, .55, jaw=6 + int(s * 6) % 2 * 4, run=fox and s < 3.8, step=(1, 0, -1, 0)[int(s * 8) % 4] if fox else 0, lean=6 if fox else dn(3), eye_="on"), fox_x, 326),
          (SPR(T, .66, who="bonnie", arm=2, lean=dn(4)), 38, 446), (SPR(T, .66, who="freddy", arm=2, jaw=3, lean=dn(5)), 102, 446), (SPR(T, .66, who="chica", arm=2, jaw=3, lean=dn(6)), 168, 446), (SPR(M, .55, jaw=3, sway=dn(7)), 232, 446),
          (SPR(BB, .74, arms="grab" if grab else "up", mouth="open", balloon=False, jump=0 if grab else abs(dn(8))), bbx, 330 if grab else 478), (SPR(BB, .66, who="jj", arms="up", mouth="open", balloon=False, jump=abs(dn(9))), 60, 478)]
    im = stage(True, it); d = ImageDraw.Draw(im); notes(im, s, (30, 135, 240), 200)
    mic(im, fox_x + 18, 290, .6, t) if fox else mic(im, 135, 326, .9, t)
    if 2.7 < s < 3.3: pop_icon(im, "!", bbx, 300, s, 2.7, RD, 32, .6)
    if s > 4.6: [pop_icon(im, "HA", x, 210 + 10 * (i % 2), s, 4.6 + i * .1, "#ffe040", 16, 2) for i, x in enumerate((40, 100, 166, 232))]
    rr = random.Random(int(s * 12))
    for _ in range(30): d.point((rr.randrange(CW), rr.randrange(300)), fill=rr.choice(["#ff5a8a", "#ffe040", "#5ad0ff", "#7aff7a"]))
    ZOOM = (2, 220, 300, 0) if 2.8 < s < 4.4 else None
    if s > 6.0: im = wipe(im, s, 6.0, .4)
    return opening(im, s, 0, .2)
def c6(t):  # like + inscrever: o Toy Freddy CLICA com a mão em cada botão
    k = t - 104.0; im = dark(stage(True), 110); d = ImageDraw.Draw(im); lk, sb = k > 1.0, k > 2.1
    bx, sx, by = 52, 218, 318; pl = int(3 * math.sin(k * 10))
    if not lk: d.rectangle([bx - 32 - pl, by - 28 - pl, bx + 32 + pl, by + 28 + pl], outline="#ffe040", width=2)
    elif not sb: d.rectangle([sx - 40 - pl, by - 28 - pl, sx + 40 + pl, by + 28 + pl], outline="#ffe040", width=2)
    pr = 4 if .9 < k < 1.15 else 0
    d.rectangle([bx - 28, by - 24 + pr, bx + 28, by + 24], fill="#2f6bff" if lk else "#1d1a26", outline="#fff", width=3)
    d.rectangle([bx - 15, by - 2 + pr, bx - 7, by + 15], fill="#fff"); d.polygon([(bx - 5, by - 2 + pr), (bx + 2, by - 16 + pr), (bx + 7, by - 14 + pr), (bx + 5, by - 5 + pr), (bx + 15, by - 5 + pr), (bx + 15, by + 15), (bx - 5, by + 15)], fill="#fff")
    pr = 4 if 2.0 < k < 2.25 else 0
    d.rectangle([sx - 36, by - 24 + pr, sx + 36, by + 24], fill="#5a5a66" if sb else "#ff2a2a", outline="#fff", width=3)
    if sb: sw = int(4 * math.sin(k * 30)); d.ellipse([sx - 10 + sw, by - 14, sx + 10 + sw, by + 9], fill="#ffd84a"); d.rectangle([sx - 13 + sw, by + 5, sx + 13 + sw, by + 10], fill="#ffd84a"); d.ellipse([sx - 3 + sw, by + 10, sx + 3 + sw, by + 15], fill="#ffd84a")
    else: d.polygon([(sx - 12, by - 13), (sx - 12, by + 13), (sx + 13, by)], fill="#fff")
    if k < 1.6: x = lerp(170, 114, ee(k / .9)); put(im, SPR(T, 1., True, who="freddy", arm=1), x, 434 + (4 if .9 < k < 1.15 else 0))
    elif k < 2.6: x = lerp(114, 156, ee((k - 1.6) / .4)); put(im, SPR(T, 1., who="freddy", arm=1), x, 434 + (4 if 2.0 < k < 2.25 else 0))
    else: put(im, AN("tf_pose", k, 1.), 135, 450); put(im, SPR(BB, .6, arms="up", mouth="open", jump=abs(int(8 * math.sin(k * 8)))), 40, 470); put(im, SPR(BB, .6, who="jj", arms="up", mouth="open", balloon=False, jump=abs(int(8 * math.cos(k * 8)))), 232, 470)
    if .9 < k < 1.3: burst(im, bx, by, (k - .9) / .4, "#ffffff", 30)
    if 2.0 < k < 2.4: burst(im, sx, by, (k - 2.0) / .4, "#ffffff", 34)
    if lk: [star(d, bx + 40 * math.cos(n * 1.6 + k * 4), by + 34 * math.sin(n * 1.6 + k * 4), 3) for n in range(4)]
    if sb: [star(d, sx + 50 * math.cos(n * 1.6 + k * 4), by + 34 * math.sin(n * 1.6 + k * 4), 3, "#ffffff") for n in range(4)]
    return opening(im, k, 0, .2)
SC = [(0, 4, c0), (4, 15.2, c1), (15.2, 24, r1), (24, 33, r2), (33, 42, r3), (42, 51, r4), (51, 55, sad), (55, 62, plan), (62, 72, pA), (72, 80, pB), (80, 92, fin), (92, 104, res), (104, 107.5, c6)]
def pix(t):
    for a, b, f in SC:
        if a <= t < b: return f(t)
    return c6(t)
def render(t):
    global ZOOM
    ZOOM = None; ZOOM_[0] = None; TXT.clear(); TN[0] = t; im = pix(t)
    im = im.convert("RGBA"); im.alpha_composite(V.VIG); im = im.convert("RGB")
    if ZOOM_[0]: ZOOM = ZOOM_[0]
    if ZOOM and ZOOM[0] > 1 or ZOOM and ZOOM[3]:
        z, cx, cy, sh = ZOOM; w, h = CW // z, CH // z; x0 = int(cl(cx - w // 2 + sh, 0, CW - w)); y0 = int(cl(cy - h // 2, 0, CH - h))
        bg = im.crop((x0, y0, x0 + w, y0 + h)).resize((1080, 1920), Image.NEAREST)
    else: bg = im.resize((1080, 1920), Image.NEAREST)
    d = ImageDraw.Draw(bg); d.fontmode = "1"
    if 12.6 <= t < 104:  # PLACAR fixo (prende a atenção do começo ao fim)
        a, b, t0 = 0, 0, 12.6
        for tt, a_, b_ in sorted(SCORE):
            if t >= tt: a, b, t0 = a_, b_, tt
        p = t - t0; big_ = p < .6; sc_ = "? : ?" if 88.5 <= t < 95.6 else f"{a} : {b}"
        d.rectangle([40, 40, 1040, 150], fill=(0, 0, 0)); d.rectangle([40, 40, 1040, 150], outline="#ffe040", width=6)
        if False:
            hs = 1 + .15 * math.sin(t * 8); hx, hy = 540, 92; d.polygon([(hx, hy + 34 * hs), (hx - 44 * hs, hy - 4 * hs), (hx - 26 * hs, hy - 32 * hs), (hx, hy - 12 * hs), (hx + 26 * hs, hy - 32 * hs), (hx + 44 * hs, hy - 4 * hs)], fill="#ff3a6a", outline="#ffffff")
        TXT.insert(0, ("TOYS", 64 - (8 if t >= 95.6 and int(t * 4) % 2 else 0), 52 + (16 if t >= 95.6 and int(t * 4) % 2 else 0), "#ffe040" if t >= 95.6 and int(t * 4) % 2 else CY, 70)); TXT.insert(0, ("WITHERED", 64, 52, RD, -70)); TXT.insert(0, (sc_, 54 - (10 if big_ else 0), 76 if big_ else 60, "#ffe040" if big_ else "#ffffff"))
    for it in TXT:
        s, y, size, col = it[:4]; f = ImageFont.truetype(SILK, size); w = d.textlength(s, font=f); x = (1080 - w) / 2
        if len(it) > 4: x = it[4] if it[4] > 0 else 1080 + it[4] - w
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
