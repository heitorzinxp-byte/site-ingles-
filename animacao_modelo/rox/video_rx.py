"""Withered Bonnie vs Roxanne — Etapa 3: vídeo universal ~58 s (sem falas)."""
import os, sys, math, random, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "tvw")); sys.path.insert(0, os.path.join(H, "..", "sbj"))
import chars_rx as CR
from roxy_d import roxy
import video6 as V6
from video6 import put, dark, burst, dust, speed, flagp, SPR, TXT, TN
from video3 import cl, ee, eo, lerp, pop_icon, star, dizzy, sweat, opening, shake, WM, VIG, SILK
import cen_rx as CN, video3 as V3
for _s in (18, 20, 22, 26, 28, 30, 34, 36, 40): V3.FNT[_s] = ImageFont.truetype(SILK, _s)
CW, CH, FPS, DUR = 270, 480, 24, 58.0
C = V6.C; WB, BB, SP = C.w_bonnie, C.bb, CR.springtrap
AR = CN.arena(); S = .95; FLOOR_Y = 440
def R(fl=False, **kw): return SPR(roxy, S, fl, **kw)
def B(fl=False, sc=S, **kw): return SPR(WB, sc, fl, **kw)
def base(cam, props=None):
    im = AR.copy()
    if props: props(im, ImageDraw.Draw(im))
    return im.crop((int(cam), 0, int(cam) + CW, CH))
def P(im, s, x, y=FLOOR_Y, **kw): put(im, s, x, y, **kw)
def bonnie_ears(im, x, y, lift, fl=False, **kw):  # Bonnie com as orelhas "saltando" sozinhas
    s = B(fl, **kw).copy(); c = int((18 + kw.get("crouch", 0)) * S); ears = s.crop((0, 0, s.width, c)); ImageDraw.Draw(s).rectangle([0, 0, s.width, c - 1], fill=(0, 0, 0, 0))
    P(im, s, x, y, br=False); fy = s.height * 188 // 200; im.alpha_composite(ears, (int(x - s.width // 2), int(y - fy - lift)))
def flash(im, a): im.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, int(255 * cl(a, 0, 1))))); return im
def distort(im, k, seed=0):
    r = random.Random(int(seed)); out = im.copy()
    for _ in range(14): y = r.randrange(0, CH - 12); h = r.randint(4, 16); dx = int(r.randint(-18, 18) * k); out.paste(im.crop((0, y, CW, y + h)), (dx, y))
    return out
def confetti(im, t, n=30):
    d = ImageDraw.Draw(im); r = random.Random(3)
    for i in range(n): x = (r.uniform(0, CW) + 20 * math.sin(t * 2 + i)) % CW; y = (r.uniform(0, CH) + t * 120 * r.uniform(.6, 1.2)) % CH; d.rectangle([x, y, x + 2, y + 3], fill=r.choice(["#ff3ad0", "#3ae0ff", "#ffe040", "#b06aff"]))
STARS = [(9.6, 1), (17.0, 2), (25.4, 3), (32.8, 4), (41.0, 5)]
def nstars(t):
    n, t0 = 0, 0
    for tt, k in STARS:
        if t >= tt: n, t0 = k, tt
    return n, t0
def award(im, k, x=135, y=160):  # estrela voando até o placar
    if 0 <= k < .8: q = ee(k / .8); d = ImageDraw.Draw(im); star(d, lerp(x, 80 + 28 * 4, q), lerp(y, 22, q), int(10 + 6 * math.sin(q * 3.14)), "#ffe040")
# ---------------- CENAS ----------------
def c0(t):  # abertura: Roxanne posa; Bonnie imita e se atrapalha; BB apresenta as 5 estrelas
    k = t; im = base(135); d = ImageDraw.Draw(im)
    P(im, R(arm="rock" if k < 2.6 else "hip", jaw=4), 92, 446)
    if k < 1.4: [star(d, 92 + 40 * math.cos(n * 1.3 + k * 5), 300 + 30 * math.sin(n * 1.3 + k * 5), 3, "#ffffff") for n in range(5)]
    if k > .9:
        q = cl((k - .9) / .5, 0, 1); bx = lerp(300, 190, ee(q)); w = math.sin(k * 9)
        P(im, B(arm=1 if k > 1.6 else 0, tilt=int(10 * w) if k > 1.6 else 0, lean=int(5 * w) if k > 1.6 else 0, step=(1, -1)[int(k * 8) % 2] if q < 1 else 0, jaw=6), bx, 446)
        if 1.8 < k < 2.6: sweat(d, bx + 22, 300)
    if k > 2.6:
        q = cl((k - 2.6) / .4, 0, 1); P(im, SPR(BB, .62, arms="up", mouth="open", balloon=False, jump=abs(int(6 * math.sin(k * 9)))), 135, 476)
        for n in range(5): a = math.pi * (1.15 + n * .175); star(d, 135 + 46 * q * math.cos(a), 380 + 46 * q * math.sin(a), 6, "#ffe040")
    return opening(im, k, 0, .3)
def race(t):  # corrida: Roxanne instantânea; Bonnie descontrolado passa direto
    k = t - 4.0
    def pr(im, d): CN.start_line(d, 50); CN.finish_line(d, 470); CN.finish_arch(im, 470, 440, t)
    cam = 270 if 1.25 <= k < 2.3 else 0 if k < 3.4 else lerp(0, 270, ee(cl((k - 3.4) / 1.2, 0, 1))); im = base(cam, pr); d = ImageDraw.Draw(im)
    V6.ref(im, 150 - cam, 470, t, "chk" if k < 1.0 else None, "none" if k >= 1.0 else "none", .62)
    if k < 1.0: P(im, R(arm="hip", step=0), 40 - cam, 430); pop_icon(im, "3" if k < .33 else "2" if k < .66 else "1", 135, 200, k % .33, 0, "#ffe040", 34, .33)
    elif k < 1.25: speed(im, 120, 380, 1, 6, 80); pop_icon(im, "!", 135, 200, k - 1.0, 0, "#ff3ad0", 40, .4)
    else: rx = 500 - cam; P(im, R(arm="champ", eyes="closed", jaw=6), rx, 430) if -60 < rx < 330 else None
    if k < 3.4 and not 1.25 <= k < 2.3: bx = lerp(20, 60, cl((k - 1) / 2.4, 0, 1)) - cam; P(im, B(step=(1, -1)[int(k * 14) % 2], lean=int(6 * math.sin(k * 20)), tilt=int(8 * math.sin(k * 13)), arm=1 if int(k * 7) % 2 else 0, jaw=8), bx, 446); sweat(d, bx + 20, 300) if k > 2 else None
    elif k < 5.2: bx = lerp(60, 640, (k - 3.4) / 1.8) - cam; P(im, B(step=(1, -1)[int(k * 18) % 2], lean=12, arm=1, jaw=10), bx, 446); speed(im, bx, 400, 1, 5, 50)
    if 5.3 < k < 6.2: burst(im, 262, 380, (k - 5.3) / .6, "#ffffff", 34); dust(im, 255, 420, (k - 5.3) / .9, 12, 30); pop_icon(im, "BOOM", 210, 330, k - 5.3, 0, "#ffe040", 16, .9)
    if k > 5.4: award(im, k - 5.4, 500 - cam, 300)
    return opening(im, k, 0, .25)
def quiz(t):  # adivinhe o desenho: sorvete x foguete
    k = t - 11.0
    def pr(im, d): CN.easel_board(im, 135, 296); CN.icecream(d, 135, 322, cl(k / 2.0, 0, 1)) if k < 4.8 or int(k * 6) % 2 or k > 5.4 else None
    im = base(0, pr); d = ImageDraw.Draw(im)
    if k < 2.2: P(im, SPR(BB, .62, arms="up" if int(k * 6) % 2 else "point", mouth="smile", balloon=False), 135, 476)
    else: P(im, SPR(BB, .62, arms="point" if k > 4.8 else "none", mouth="open" if k > 4.8 else "smile", balloon=False), 135, 476)
    rx, bx = 42, 228
    P(im, R(arm="champ" if 2.3 < k < 3.6 else "hip", eyes="closed" if 2.3 < k < 3.6 else "on", jaw=6 if 2.3 < k < 3.6 else 3), rx, 446)
    CN.buzzer(im, rx + 18, 392, 2.1 < k < 2.5, lit=2.1 < k < 3.0)
    if 2.1 < k < 2.6: pop_icon(im, "!", rx + 10, 250, k - 2.1, 0, "#ff3ad0", 40, .5)
    if k < 2.6: P(im, B(fl=True, tilt=int(6 * math.sin(k * 3)), jaw=4), bx, 446)
    elif k < 4.6:  # imita foguete: braços pra cima, pula soltando fumaça
        hop = abs(math.sin((k - 2.6) * 6)) * 18 if k > 3.4 else 0; P(im, B(fl=True, arm=2, crouch=0 if hop else 6, jaw=10), bx, 446 - hop)
        if k < 3.3: pop_icon(im, "?", bx, 250, k - 2.6, 0, "#ffe040", 36, .7)
        if k > 3.4: dust(im, bx, 446, (k * 3) % 1, 6, 18); d.polygon([(bx - 4, 446 - hop), (bx + 4, 446 - hop), (bx, 470 - hop + 6 * math.sin(k * 40))], fill="#ff9a20")
    else:
        P(im, B(fl=True, arm=1 if k > 5.4 else 0, tilt=10 if k > 5.4 else 0, jaw=12 if k > 5.4 else 2, eyes="stun" if k < 5.4 else "on"), bx, 446); sweat(d, bx - 20, 300); sweat(d, bx + 18, 296)
    CN.buzzer(im, bx - 18, 392, False, ("#0a3a7a", "#2a8af0", "#9ad0ff"))
    if 4.8 < k < 5.4: burst(im, 135, 326, (k - 4.8) / .6, "#ffffff", 40)
    if k > 5.9: award(im, k - 5.9, rx, 300)
    return opening(im, k, 0, .25)
def makeup(t):  # maquiando o Springtrap
    k = t - 18.0; mk = 1 if 1.6 < k < 3.0 else 2 if k > 4.4 else 0
    def pr(im, d): CN.vanity(im, 205, 370)
    zoom = k > 5.8
    im = base(0, pr); d = ImageDraw.Draw(im)
    P(im, SPR(SP, S, eyes="blink" if 6.4 < k < 7.4 else "on", arm=1 if (2.2 < k < 3.0 or 4.6 < k < 5.6) else 0, makeup=mk), 150, 448)
    CN.stool(d, 150, 430)
    if k < 3.0:
        P(im, R(fl=False, arm="point", jaw=3), 56, 446); CN.brush(d, 56 + 53, 336 + 4 * math.sin(k * 12), -.4)
        if k > 1.6: [star(d, 150 + 30 * math.cos(n * 2 + k * 6), 300 + 20 * math.sin(n * 2 + k * 6), 3, "#ffffff") for n in range(4)]
    else:
        tr = shake(k, 6) if k < 4.6 else 0
        P(im, B(arm=1, jaw=8 if k > 4.6 else 4, lean=tr // 2, tilt=-6 if k > 4.6 else 0), 52, 446); CN.brush(d, 52 + 58 + tr, 336 + tr, -.4)
        if 3.4 < k < 4.6: [d.line([150 + random.Random(int(k * 20) + n).randint(-16, 16), 290 + random.Random(n).randint(-10, 14), 150 + random.Random(int(k * 20) + n + 9).randint(-16, 16), 300 + n * 3], fill=("#e0186a", "#2a8af0", "#30d040")[n % 3], width=2) for n in range(4)]
        if 4.8 < k < 5.8: pop_icon(im, "*", 70, 250, k - 4.8, 0, "#ffe040", 30, 1)
    if 3.0 <= k < 3.3: im = opening(im, k - 3.0, 0, .3)
    if k > 7.4: award(im, k - 7.4, 56, 300)
    if zoom: V6.ZOOM_[0] = (2, 150, 300, 0)
    return opening(im, k, 0, .25)
def chess(t):  # xadrez: gravata presa -> tabuleiro voa -> rei de cabeça pra baixo
    k = t - 26.0; fallen = k > 4.2
    def pr(im, d): CN.chess_table(im, 135, 402, fallen) if not fallen else None
    im = base(0, pr); d = ImageDraw.Draw(im)
    if fallen:  # mesa virada
        T_ = Image.new("RGBA", (100, 70)); CN.chess_table(T_, 50, 14, True); im.alpha_composite(T_.rotate(-70, Image.NEAREST, expand=True), (150, 380))
    else:
        mv = cl((k - 1.6) / .6, 0, 1); CN.piece(im, lerp(126, 142, mv), lerp(400, 398, mv), "queen", False); CN.piece(im, 128, 399, "pawn"); CN.piece(im, 150, 399, "king"); CN.piece(im, 118, 400, "pawn", False)
    CN.stool(d, 62, 440); CN.stool(d, 210, 440)
    P(im, R(arm="look" if 1.4 < k < 2.4 else "hip", eyes="closed" if 2.2 < k < 2.8 else ("confused" if k > 4.2 else "on"), jaw=2), 58, 446)
    if 2.2 < k < 2.8: pop_icon(im, ";)", 58, 250, k - 2.2, 0, "#ffe040", 20, .6)
    if k < 2.6: P(im, B(fl=True, tilt=int(8 * math.sin(k * 2)), jaw=2), 214, 446); pop_icon(im, "?", 214, 250, k % 1.3, 0, "#ffe040", 30, 1.3); sweat(d, 196, 298)
    elif k < 3.0: P(im, B(fl=True, jaw=12, arm=1), 214, 446); pop_icon(im, "!", 214, 250, k - 2.6, 0, "#ff3ad0", 40, .4)
    elif k < 4.2:  # dedo preso na gravata: puxa, puxa...
        tug = int(8 * math.sin((k - 3) * 14)); P(im, B(fl=True, arm=4, lean=tug, jaw=6, tilt=-tug), 214, 446); sweat(d, 198, 296)
    else: P(im, B(fl=True, arm=0, eyes="stun", jaw=10, lean=6), 220, 446); dizzy(im, 220, 266, t) if k > 5 else None
    if 4.2 < k < 5.4:  # peças voando
        q = (k - 4.2) / 1.2
        for n in range(8): r = random.Random(n); x0 = 135 + r.randint(-24, 24); CN.piece(im, x0 + r.uniform(-80, 80) * q, 398 - 160 * q + 200 * q * q, ("pawn", "queen", "pawn", "king")[n % 4], n % 2 == 0)
        burst(im, 135, 398, q * 1.5, "#ffffff", 30)
    if k > 5.0: q = cl((k - 5.0) / .3, 0, 1); CN.piece(im, 135, lerp(280, 424, q), "king", False, up=False, sc=2); burst(im, 135, 470, (k - 5.3) / .4, "#ffe040", 20) if k > 5.3 else None
    if k > 6.4: award(im, k - 6.4, 58, 300)
    return opening(im, k, 0, .25)
def jump(t):  # pulo mais alto: Roxanne voa; barra baixa; só as orelhas do Bonnie pulam
    k = t - 34.0; h = 70 if k < 2.4 else int(lerp(70, 8, ee(cl((k - 2.4) / 1.0, 0, 1))))
    def pr(im, d): CN.jump_bar(im, 135, 452, h, t)
    im = base(0, pr); d = ImageDraw.Draw(im)
    if k < 2.0:
        q = cl((k - .3) / 1.3, 0, 1); x = lerp(40, 230, q); y = 446 - math.sin(q * math.pi) * 130
        P(im, R(arm="up" if 0 < q < 1 else "champ", eyes="closed" if q >= 1 else "on", jaw=6), x, y, sh=q in (0, 1))
        if q >= 1: [star(d, 230 + 26 * math.cos(n * 2 + k * 6), 300 + 20 * math.sin(n * 2 + k * 6), 3, "#ffffff") for n in range(4)]
        P(im, B(jaw=4), 50, 446)
    else:
        P(im, R(arm="look" if 2.4 < k < 3.4 else "hip", eyes="confused" if k > 5.4 else "on", tilt=(4 if k < 6.2 else -4) if k > 5.4 else 0, jaw=3), 232, 446)
        if 2.4 < k < 3.4: pop_icon(im, "<3", 232, 250, k - 2.4, 0, "#ff3ad0", 18, 1)
        if k < 3.6: P(im, B(tilt=-10, eyes="on", jaw=0), 60, 446)
        elif k < 5.3: c = int(lerp(2, 16, (k - 3.6) / 1.7)); P(im, B(crouch=c, lean=shake(k, 3), jaw=10), 60, 446); sweat(d, 80, 300 + c)
        else:
            q = k - 5.3; lift = max(0, math.sin(min(q, 1.2) / 1.2 * math.pi) * 34) + (abs(math.sin(q * 12)) * 5 if q < 1.4 else 0)
            bonnie_ears(im, 60, 446, int(lift), jaw=12, crouch=2)
            if q < .5: dust(im, 60, 446, q / .5, 8, 22)
    if k > 7.1: award(im, k - 7.1, 232, 300)
    return opening(im, k, 0, .25)
def trans(t):  # 5 estrelas -> Bonnie investe -> IMPACTO -> Roxanne quebrada -> BB conserta -> polegar
    k = t - 42.0
    def pr(im, d): CN.vanity(im, 236, 370) if 4.6 < k < 6.6 else None
    im = base(0, pr); d = ImageDraw.Draw(im)
    if k < 2.4:
        P(im, R(arm="champ", eyes="closed", jaw=6), 100, 446); confetti(im, t) if k < 1.6 else None
        bx = 210 if k < 1.4 else lerp(210, 132, ee((k - 1.4) / 1.0))
        P(im, B(fl=True, jaw=int(4 + 4 * math.sin(k * 20)), lean=-10 if k > 1.4 else 0, step=(1, -1)[int(k * 10) % 2] if k > 1.4 else 0, eyes="on"), bx, 446)
        if k < 1.4: [d.ellipse([bx - 8 + n * 8, 262 - (k * 30 + n * 7) % 24, bx - 2 + n * 8, 268 - (k * 30 + n * 7) % 24], fill=(220, 220, 230, 180)) for n in range(3)]
    elif k < 3.8:
        P(im, B(fl=True, eyes="stun", jaw=10, tilt=10), 150, 446)
        if k < 3.0: burst(im, 112, 300, (k - 2.4) / .5, "#ffffff", 60); im = flash(im, 1 - (k - 2.4) / .4); im = distort(im, 1 - (k - 2.4) / .6, t * 24)
        dust(im, 105, 360, cl((k - 2.6) / 1.2, 0, .99), 16, 60); pop_icon(im, "POW", 105, 250, k - 2.4, 0, "#ffe040", 22, .8)
    elif k < 6.6:
        P(im, R(broken=True, arm="look", eyes="on", jaw=8, tilt=int(3 * math.sin(k * 3))), 100, 446)
        if k > 4.6:  # reflexo quebrado no espelho
            m = SPR(roxy, .5, broken=True, arm="look", jaw=8).crop((40, 10, 100, 70)); im.alpha_composite(m, (206, 304)); pop_icon(im, "!?", 100, 250, k - 4.6, 0, "#ff3ad0", 28, 1)
        P(im, B(fl=True, jaw=2, tilt=-8), 190 if k < 4.6 else 172, 446)
    elif k < 9.0:  # BB conserta com o kit
        q = k - 6.6; bbx = lerp(-30, 70, cl(q / .5, 0, 1)) + (0 if q < .5 else 40 * math.sin(q * 7))
        P(im, R(broken=q < 2.2, arm="look" if q < 2.2 else "rock", jaw=4), 100, 446)
        P(im, SPR(BB, .62, arms="up", mouth="open", balloon=False, jump=abs(int(8 * math.sin(q * 12)))), bbx, 470); CN.toolkit(d, int(bbx) + 18, 470, True)
        if .5 < q < 2.2: [burst(im, 100 + random.Random(int(q * 8) + n).randint(-30, 30), 330 + random.Random(int(q * 8) + n + 5).randint(-50, 40), (q * 4) % 1, "#ffe040", 12) for n in range(2)]; pop_icon(im, "+", 100, 260, (q * 3) % 1, 0, "#3ae0ff", 26, 1)
        if q > 2.2: [star(d, 100 + 40 * math.cos(n * 1.3 + q * 5), 330 + 40 * math.sin(n * 1.3 + q * 5), 4, "#ffffff") for n in range(6)]
        P(im, B(fl=True, jaw=2), 210, 446)
    else:
        q = k - 9.0; P(im, R(arm="point" if q > .8 else "rock", mood="angry" if q > .8 else "smug", jaw=1 if q > .8 else 4), 100, 446)
        bx = lerp(220, 168, ee(cl(q / .7, 0, 1))) if q < 1.4 else 168
        if q < 1.6: P(im, B(fl=True, arm=2 if q < .9 else 0, jaw=10, step=(1, -1)[int(q * 10) % 2] if q < .7 else 0, eyes="stun" if q > .9 else "on"), bx, 446)
        else: P(im, B(arm=1, jaw=12, tilt=6), bx, 446); V6.ZOOM_[0] = (2, 168, 330, 0) if q > 2.0 else None
        if .8 < q < 1.6: pop_icon(im, "!", 168, 250, q - .8, 0, "#ff3a3a", 36, .8)
    return opening(im, k, 0, .25)
def like(t):  # final: Roxanne CLICA no like e no inscrever; botão de OURO "heitorzinxp" no meio, em cima dos dois (regra)
    k = t - 54.0; im = dark(base(135), 120); d = ImageDraw.Draw(im); lk, sb = k > 1.0, k > 2.1
    bx, sx, by = 52, 218, 318; pl = int(3 * math.sin(k * 10))
    gx, gy = CN.gold_btn(im, 135, 262, t, pressed=False); TXT.append(("heitorzinxp", gy * 4 - 26, 40, "#4a2a00"))
    if not lk: d.rectangle([bx - 32 - pl, by - 28 - pl, bx + 32 + pl, by + 28 + pl], outline="#ffe040", width=2)
    elif not sb: d.rectangle([sx - 40 - pl, by - 28 - pl, sx + 40 + pl, by + 28 + pl], outline="#ffe040", width=2)
    pr = 4 if .9 < k < 1.15 else 0
    d.rectangle([bx - 28, by - 24 + pr, bx + 28, by + 24], fill="#2f6bff" if lk else "#1d1a26", outline="#fff", width=3)
    d.rectangle([bx - 15, by - 2 + pr, bx - 7, by + 15], fill="#fff"); d.polygon([(bx - 5, by - 2 + pr), (bx + 2, by - 16 + pr), (bx + 7, by - 14 + pr), (bx + 5, by - 5 + pr), (bx + 15, by - 5 + pr), (bx + 15, by + 15), (bx - 5, by + 15)], fill="#fff")
    pr = 4 if 2.0 < k < 2.25 else 0
    d.rectangle([sx - 36, by - 24 + pr, sx + 36, by + 24], fill="#5a5a66" if sb else "#ff2a2a", outline="#fff", width=3)
    if sb: sw = int(4 * math.sin(k * 30)); d.ellipse([sx - 10 + sw, by - 14, sx + 10 + sw, by + 9], fill="#ffd84a"); d.rectangle([sx - 13 + sw, by + 5, sx + 13 + sw, by + 10], fill="#ffd84a"); d.ellipse([sx - 3 + sw, by + 10, sx + 3 + sw, by + 15], fill="#ffd84a")
    else: d.polygon([(sx - 12, by - 13), (sx - 12, by + 13), (sx + 13, by)], fill="#fff")
    hy = 318 + 110  # mão do 'point' fica ~110 px acima dos pés
    if k < 1.6: x = lerp(200, 105, ee(k / .9)); P(im, R(fl=True, arm="point", jaw=3), x, hy + (4 if .9 < k < 1.15 else 0))
    elif k < 2.6: x = lerp(105, 165, ee((k - 1.6) / .4)); P(im, R(arm="point", jaw=3), x, hy + (4 if 2.0 < k < 2.25 else 0))
    else: P(im, R(arm="rock", jaw=6, eyes="closed" if int(k * 2) % 3 == 0 else "on"), 135, 462); P(im, SPR(BB, .55, arms="up", mouth="open", balloon=True, jump=abs(int(8 * math.sin(k * 8)))), 40, 474); P(im, B(.0 and False, sc=.6, arm=1, jaw=12), 232, 474)
    if .9 < k < 1.3: burst(im, bx, by, (k - .9) / .4, "#ffffff", 30)
    if 2.0 < k < 2.4: burst(im, sx, by, (k - 2.0) / .4, "#ffffff", 34)
    if lk: [star(d, bx + 40 * math.cos(n * 1.6 + k * 4), by + 34 * math.sin(n * 1.6 + k * 4), 3) for n in range(4)]
    if sb: [star(d, sx + 50 * math.cos(n * 1.6 + k * 4), by + 34 * math.sin(n * 1.6 + k * 4), 3, "#ffffff") for n in range(4)]
    return opening(im, k, 0, .2)
SC = [(0, 4, c0), (4, 11, race), (11, 18, quiz), (18, 26, makeup), (26, 34, chess), (34, 42, jump), (42, 54, trans), (54, 58.1, like)]
def render(t):
    V6.ZOOM_[0] = None; TXT.clear(); TN[0] = t
    for a, b, f in SC:
        if a <= t < b: im = f(t); break
    im = im.convert("RGBA")
    if 2.6 <= t < 54: n, t0 = nstars(t); CN.stars_hud(im, n, 1 if t - t0 < .5 and n else 0)
    im.alpha_composite(VIG); im = im.convert("RGB"); Z = V6.ZOOM_[0]
    if Z: z, cx, cy, sh = Z; w, h = CW // z, CH // z; x0 = int(cl(cx - w // 2, 0, CW - w)); y0 = int(cl(cy - h // 2, 0, CH - h)); bg = im.crop((x0, y0, x0 + w, y0 + h)).resize((1080, 1920), Image.NEAREST)
    else: bg = im.resize((1080, 1920), Image.NEAREST)
    d = ImageDraw.Draw(bg); d.fontmode = "1"
    for s, y, size, col in TXT:
        f = ImageFont.truetype(SILK, size); w = d.textlength(s, font=f); d.text(((1080 - w) / 2, y), s, font=f, fill=col)
    bg.paste(WM, (190, int(120 + 1580 * (.5 - .5 * math.cos(2 * math.pi * t / 15)))), WM); return bg
if __name__ == "__main__":
    if len(sys.argv) > 1:
        ts = [float(x) for x in sys.argv[1].split(",")]; sh = Image.new("RGB", (270 * len(ts), 480))
        for i, tt in enumerate(ts): sh.paste(render(tt).resize((270, 480)), (i * 270, 0))
        sh.save(os.path.join(H, "q.png")); print("ok"); sys.exit()
    out = os.path.join(H, "rox_sem_audio.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-tune", "animation", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for n in range(int(DUR * FPS)): ff.stdin.write(render(n / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print("ok")
