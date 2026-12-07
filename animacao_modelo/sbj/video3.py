"""SBJ Etapa 4: vídeo universal ~67 s, 270x480 -> 1080x1920, 24 fps."""
import os, math, random, subprocess
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import chars3 as C
from anim3 import frame as AF
H = os.path.dirname(os.path.abspath(__file__)); CEN = os.path.join(H, "cen")
CW, CH, FY, FPS, DUR = 270, 480, 400, 24, 75.0
ST = 1.12; E0 = 64.5 * ST
IMG = {n: Image.open(os.path.join(CEN, n + ".png")).convert("RGBA") for n in ("corredor", "frente", "sala", "quadro_plano", "quadro_bandeira", "quadro_dormindo", "caixa_som", "placa_x", "recorte")}
SILK = os.path.join(H, "..", "voz", "Silk-Bold.ttf"); INTER = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FNT = {s: ImageFont.truetype(SILK, s) for s in (12, 16, 24, 32)}
ZOOM = None
def cl(v, a=0., b=1.): return max(a, min(b, v))
def seg(t, a, b): return cl((t - a) / (b - a))
def ee(k): k = cl(k); return k * k * (3 - 2 * k)
def eo(k): k = cl(k); return 1 - (1 - k) ** 3
def lerp(a, b, k): return a + (b - a) * k
SB = 1.25  # Springtrap maior que as crianças
@lru_cache(None)
def big(s_id):
    s = s_id[0](*s_id[1:]); return s.resize((int(s.width * SB), int(s.height * SB)), Image.NEAREST)
def SP(nome, i, flip=False): return big((AF, nome, i, flip))
@lru_cache(None)
def SPk(flip=False, **kw):
    s = C.spring(**kw); s = C.flip(s) if flip else s; return s.resize((175, 250), Image.NEAREST)
@lru_cache(None)
def KD(flip=False, **kw): s = C.kid(**kw); return C.flip(s) if flip else s
def put(im, s, x, y=FY, sh=True, rot=0, cut=None):
    if sh: ImageDraw.Draw(im).ellipse([x - 28, y - 4, x + 28, y + 4], fill=(0, 0, 0, 150))
    fx, fy = (s.width * 70 // 140, s.height * 188 // 200)
    if cut is not None: s = s.crop((0, 0, s.width, max(1, fy - cut))); y += cut
    if rot: s = s.rotate(rot, Image.NEAREST, expand=False, center=(fx, fy))
    im.alpha_composite(s, (int(x) - fx, int(y) - fy))
def kidwalk(who, t, flip=False, **kw):
    i = int(t * 10) % 4
    if kw.get("arms", "none") == "none": kw["arms"] = ("swa", "swa", "swb", "swb")[i]
    kw.setdefault("lean", -3 if flip else 3)
    return KD(flip, who=who, step=(1, 0, -1, 0)[i], jump=(0, 3, 0, 3)[i], **kw)
_MC = {}
def mini(s, f=.32):
    key = (id(s), f)
    if key not in _MC: _MC[key] = (s, s.resize((int(s.width * f), int(s.height * f)), Image.NEAREST))
    return _MC[key][1]
def cloud(im, cx, cy, tx, ty, k, kind):
    """balão de pensamento com o plano imaginado (animado em loop)"""
    if k < 0 or k > 2.5: return
    g = eo(k / .25) if k < 2.25 else 1 - (k - 2.25) / .25; G = g * 1.3; w, h = int(150 * g), int(96 * g)
    if w < 8: return
    d = ImageDraw.Draw(im)
    for n, r in enumerate((3, 5, 7)): q = (n + 1) / 4; x, y = lerp(tx, cx, q), lerp(ty, cy + 62, q); d.ellipse([x - r, y - r, x + r, y + r], fill="#ffffff", outline="#202028")
    for ox, oy, r in ((-50, -8, 26), (-20, -28, 30), (20, -26, 30), (50, -6, 26), (0, 10, 40)):
        d.ellipse([cx + (ox - r) * G, cy + (oy - r * .8) * G, cx + (ox + r) * G, cy + (oy + r * .8) * G], fill="#202028")
    for ox, oy, r in ((-50, -8, 25), (-20, -28, 29), (20, -26, 29), (50, -6, 25), (0, 10, 39)):
        d.ellipse([cx + (ox - r) * G, cy + (oy - r * .8) * G, cx + (ox + r) * G, cy + (oy + r * .8) * G], fill="#f4f6ff")
    if g < .95: return
    P = Image.new("RGBA", (130, 76)); dp = ImageDraw.Draw(P); q = (k % 1.6) / 1.6; FLp = 70
    dp.line([0, FLp, 130, FLp], fill="#9098b0", width=2)
    st = lambda **kw: mini(SPk(flip=True, **kw))
    def pt(s, x, y=FLp): P.alpha_composite(s, (int(x - s.width / 2), int(y - s.height * 188 / 200)))
    if kind == "A":  # Springtrap segue a música e cai no X
        dp.rectangle([24, 50, 38, 68], fill="#1a1a1e"); dp.ellipse([27, 56, 35, 64], fill="#5a5a64"); note(dp, 40, 30 - int(10 * q), "#3a8ae0")
        dp.rectangle([60, 68, 84, 71], fill="#000" if q > .55 else "#a07a48"); dp.line([66, 68, 78, 71], fill="#e83a3a", width=2); dp.line([78, 68, 66, 71], fill="#e83a3a", width=2)
        if q < .55: pt(st(step=int(q * 8) % 2), lerp(120, 72, q / .55))
        else:
            dy = int(40 * (q - .55) / .45); s = st(eyes="glow"); fy = s.height * 188 // 200; P.alpha_composite(s.crop((0, 0, s.width, max(1, fy - dy))), (int(72 - s.width / 2), FLp + dy - fy))
            if q > .6: icon(P, "!", 100, 8, "#ff4040", 16)
    elif kind == "B":  # recorte distrai o Springtrap; eles passam escondidos
        pt(mini(IMG["recorte"].resize((175, 250), Image.NEAREST)), 40); pt(st(), 95); icon(P, "?", 95, 0, "#e0a000", 16) if q > .3 else None
        x = lerp(-10, 140, q); pt(mini(KD(who="bb", arms="none", mouth="smile", eyes="side", sign=False, balloon=False), .2), x, FLp + 2); pt(mini(KD(who="jj", arms="none", mouth="smile", eyes="side", sign=False, balloon=False), .2), x - 16, FLp + 2)
    elif kind == "C":  # Springtrap bate na parede de balões e volta
        for n in range(5): balloon(dp, 56 + n * 8, 30 + (n % 2) * 8, 6, BCOL[n], "#ffffff80", 56 + n * 8, FLp)
        x = lerp(125, 82, q / .5) if q < .5 else lerp(82, 120, (q - .5) / .5); pt(st(step=int(q * 8) % 2, tilt=-6 if q > .5 else 0), x)
        if .5 < q < .8: star(dp, 80, 20, 4); star(dp, 90, 12, 3)
    else:  # rede cai no Springtrap
        pt(st(), 65); ny = int(lerp(-10, 30, ee(q / .4))) if q < .4 else 30
        for x in range(25, 106, 6): dp.line([x, ny, x + 8, ny + 40], fill="#a89860"); dp.line([x, ny, x - 8, ny + 40], fill="#a89860")
        if q > .4: icon(P, "!", 100, 4, "#ff4040", 16); star(dp, 30, 20, 4)
    P = P.resize((169, 99), Image.NEAREST); Q = Image.new("RGBA", (CW, CH)); Q.alpha_composite(P, (int(cx - 84), int(cy - 49))); M = Image.new("L", (CW, CH)); dm = ImageDraw.Draw(M)
    for ox, oy, r in ((-50, -8, 23), (-20, -28, 27), (20, -26, 27), (50, -6, 23), (0, 10, 37)): dm.ellipse([cx + (ox - r) * G, cy + (oy - r * .8) * G, cx + (ox + r) * G, cy + (oy + r * .8) * G], fill=255)
    from PIL import ImageChops; Q.putalpha(ImageChops.multiply(Q.getchannel("A"), M)); im.alpha_composite(Q)
def corr(cam):
    im = Image.new("RGBA", (CW, CH), "#000"); im.alpha_composite(IMG["corredor"].crop((int(cam), 0, int(cam) + CW, CH))); return im
def frente(im, cam): im.alpha_composite(IMG["frente"].crop((int(cam), 0, int(cam) + CW, CH))); return im
def sala(q="quadro_plano", reveal=1.):
    im = IMG["sala"].copy(); qd = IMG[q]
    if reveal < 1: qd = qd.crop((0, 0, max(1, int(178 * reveal)), 128))
    im.alpha_composite(qd, (46, 126)); return im
def dark(im, a): im.alpha_composite(Image.new("RGBA", (CW, CH), (0, 0, 0, int(a)))); return im
def icon(im, s, x, y, col="#ffe040", sz=24):
    d = ImageDraw.Draw(im); d.fontmode = "1"; f = FNT[sz]; w = d.textlength(s, font=f); x -= w / 2
    for ox in (-2, 0, 2):
        for oy in (-2, 0, 2): d.text((x + ox, y + oy), s, font=f, fill="#000")
    d.text((x, y), s, font=f, fill=col)
def pop_icon(im, s, x, y, t, t0, col="#ffe040", sz=24, dur=1.2):
    k = t - t0
    if 0 <= k < dur: icon(im, s, x, y - int(6 * eo(k / .2)) + (int(2 * math.sin(k * 20)) if k > .2 else 0), col, sz)
def note(d, x, y, col="#7ae0ff"): d.ellipse([x, y + 6, x + 5, y + 10], fill=col); d.line([x + 4, y, x + 4, y + 8], fill=col, width=1); d.line([x + 4, y, x + 8, y + 3], fill=col, width=2)
def star(d, x, y, r=3, col="#ffe040"): d.polygon([(x, y - r), (x + 1, y - 1), (x + r, y), (x + 1, y + 1), (x, y + r), (x - 1, y + 1), (x - r, y), (x - 1, y - 1)], fill=col)
def dizzy(im, x, y, t):
    d = ImageDraw.Draw(im)
    for n in range(4): a = t * 7 + n * 1.57; star(d, x + 16 * math.cos(a), y + 5 * math.sin(a), 3)
def sweat(d, x, y): d.polygon([(x, y), (x - 3, y + 6), (x + 3, y + 6)], fill="#8ad0ff"); d.ellipse([x - 3, y + 3, x + 3, y + 9], fill="#8ad0ff"); d.point((x - 1, y + 5), fill="#fff")
def balloon(d, x, y, r, c1, c2="#ffffff", sx=None, sy=None):
    if sx is not None: d.line([x, y + r, sx, sy], fill="#e8e0d0")
    d.ellipse([x - r, y - r - 2, x + r, y + r], fill=c1); d.chord([x - r, y - r - 2, x + r, y + r], 200, 300, fill=c2); d.polygon([(x - 2, y + r + 2), (x + 2, y + r + 2), (x, y + r - 1)], fill=c1)
    d.ellipse([x - r // 2 - 1, y - r // 2 - 2, x - r // 2 + 2, y - r // 2], fill="#ffffff")
def net(im, x0, y0, x1, y1, drape=False, wob=0):
    T = Image.new("RGBA", (CW, CH)); d = ImageDraw.Draw(T)
    for x in range(x0 - 60, x1 + 60, 7): d.line([x, y0, x + (y1 - y0) // 2 + wob, y1], fill="#d8c890"); d.line([x, y0, x - (y1 - y0) // 2 + wob, y1], fill="#d8c890")
    M = Image.new("L", (CW, CH)); dm = ImageDraw.Draw(M)
    if drape: dm.chord([x0, y0, x1, y1 + (y1 - y0)], 180, 360, fill=255)
    else: dm.rectangle([x0, y0, x1, y1], fill=255)
    O = Image.new("RGBA", (CW, CH)); O.paste(T, mask=M); im.alpha_composite(O)
    d2 = ImageDraw.Draw(im)
    if drape: d2.arc([x0, y0, x1, y1 + (y1 - y0)], 180, 360, fill="#a89860", width=2)
    else: d2.line([x0, y1, x1, y1], fill="#a89860", width=2); [d2.ellipse([x - 2, y1 - 1, x + 2, y1 + 3], fill="#606068") for x in range(x0, x1 + 1, 16)]
def trapped(im, k, jx, bx, jm, je, bm, be, flag=False):
    """presos sob a rede: sentados, achatados, mãos agarrando a rede, se debatendo"""
    for who, x, m, e, ph in (("jj", jx + 12, jm, je, 0), ("bb", bx - 12, bm, be, 1.5)):
        s = KD(who=who, arms="up", mouth=m, eyes=e, sign=False, balloon=False, sit=True)
        s = s.resize((140, 176), Image.NEAREST); r = 0 if flag else int(5 * math.sin(k * 9 + ph))
        im.alpha_composite(s.rotate(r, Image.NEAREST, center=(70, 165)), (int(x) - 70, FY - 165))
    if flag:  # bandeira branca saindo pela rede
        d = ImageDraw.Draw(im); hx, hy = bx + 26, FY - 118; d.line([hx, hy + 30, hx, hy - 40], fill="#a0683a", width=2)
        for i in range(22): wv = int(3 * math.sin(k * 8 + i * .4)); d.line([hx + 1 + i, hy - 40 + wv, hx + 1 + i, hy - 22 + wv], fill="#ffffff" if i % 6 else "#d8d8e0")
        tightnet(im, jx - 20, bx + 40, k)
def tightnet(im, x0, x1, k):
    T = Image.new("RGBA", (CW, CH)); d = ImageDraw.Draw(T); top = FY - 150 + int(2 * math.sin(k * 9))
    for x in range(x0 - 160, x1 + 160, 8): d.line([x, top, x + 150, FY + 4], fill="#f0e0a8"); d.line([x, top, x - 150, FY + 4], fill="#f0e0a8")
    M = Image.new("L", (CW, CH)); ImageDraw.Draw(M).chord([x0, top, x1, FY + 4 + (FY + 4 - top)], 180, 360, fill=255)
    O = Image.new("RGBA", (CW, CH)); O.paste(T, mask=M); im.alpha_composite(O); d2 = ImageDraw.Draw(im)
    d2.arc([x0, top, x1, FY + 4 + (FY + 4 - top)], 180, 360, fill="#b0a060", width=2)
    for x in range(x0 + 6, x1, 18): d2.ellipse([x - 3, FY, x + 3, FY + 6], fill="#505058", outline="#202024")  # pesos no chão
def rewind(im, t):
    d = ImageDraw.Draw(im); r = random.Random(int(t * 24))
    for _ in range(6): y = r.randint(0, CH); d.rectangle([0, y, CW, y + r.randint(2, 6)], fill=(255, 255, 255, 60))
    x, y = 105, 60; [d.polygon([(x + o, y), (x + o + 22, y - 14), (x + o + 22, y + 14)], fill="#ffffff") for o in (0, 24)]
def static(t, a=255):
    r = random.Random(int(t * 48)); im = Image.new("RGBA", (CW, CH), "#000"); px = im.load()
    for _ in range(9000): v = r.randint(0, 255); px[r.randrange(CW), r.randrange(CH)] = (v, v, v, a)
    return im
def wipe(im, t, t0, dur=.3):  # transição cômica: círculo fechando
    k = seg(t, t0, t0 + dur)
    if k <= 0: return im
    M = Image.new("L", (CW, CH), 255); r = int(320 * (1 - k)); ImageDraw.Draw(M).ellipse([135 - r, 240 - r, 135 + r, 240 + r], fill=0); im.paste((0, 0, 0, 255), mask=M); return im
def opening(im, t, t0, dur=.3):
    k = seg(t, t0, t0 + dur)
    if k >= 1: return im
    M = Image.new("L", (CW, CH), 255); r = int(320 * k); ImageDraw.Draw(M).ellipse([135 - r, 240 - r, 135 + r, 240 + r], fill=0); im.paste((0, 0, 0, 255), mask=M); return im
def shake(t, a=3): return int(a * math.sin(t * 90))
BB_RED = ("#e02a2a", "#f0b020"); JJ_P = ("#e04ab8", "#f6eef6")
# ====================== CENAS ======================
def c0(t):  # GANCHO: a rede cai neles (flashforward) e rebobina
    global ZOOM
    tt = t if t < 1.3 else max(0, 1.3 - (t - 1.3) * 2.2)
    cam = 300; im = corr(cam); x0 = 120
    surp = tt > .55
    put(im, KD(who="jj", arms="up" if surp else "hold", mouth="o" if surp else "grin", eyes="wide" if surp else "shine", sign=False, balloon=False), x0 - 26)
    put(im, KD(who="bb", arms="up" if surp else "hold", mouth="o" if surp else "grin", eyes="wide" if surp else "shine", sign=False, jump=6 if .55 < tt < .7 else 0), x0 + 30)
    ny = lerp(-90, 330, ee(seg(tt, .15, .55)))
    if tt < .55: net(im, x0 - 70, int(ny), x0 + 90, int(ny) + 60)
    else: net(im, x0 - 70, 290, x0 + 90, FY + 4, drape=True, wob=int(3 * math.sin(tt * 30)))
    if surp: icon(im, "!", x0 - 26, 300, "#ff4040", 32); icon(im, "!", x0 + 30, 296, "#ff4040", 32)
    ZOOM = (5, x0, 320, shake(t, 2) if .55 < tt < .8 else 0) if t < 1.3 else None
    if t >= 1.3: rewind(im, t)
    return im
def c1(t):  # PLANO na lousa, Springtrap passa atrás
    global ZOOM
    k = t - 2.0; ZOOM = None
    im = sala("quadro_plano", ee(seg(k, .2, 1.8)))
    d = ImageDraw.Draw(im)
    if k < 1.9: ZOOM = (5, 135, 200, 0)
    if 4.2 < k < 7.2:  # Springtrap passa ao fundo (crianças nem percebem)
        x = lerp(-60, 330, (k - 4.2) / 3.0); put(im, SP("s_andar", int(k * 6), False), x, FY - 22)
    bbn = "b_aponta" if k < 6.3 else None
    if bbn: put(im, AF("b_aponta", int(k * 6)), 80)
    else: put(im, KD(who="bb", arms="none", mouth="flat", eyes="side", sign=False), 80); pop_icon(im, "?", 80, 30, k, 6.3, sz=32)
    if k < 3: put(im, AF("j_ideia", int(k * 5)), 190)
    elif k < 6.3: put(im, AF("j_joinha", int(k * 6)), 190)
    else: put(im, KD(who="jj", arms="none", mouth="flat", eyes="side", sign=False, balloon=False, flip=True), 190); pop_icon(im, "?", 190, 34, k, 6.5, sz=32)
    if k < 1.9: d.ellipse([46 + int(178 * ee(seg(k, .2, 1.8))) - 3, 200, 46 + int(178 * ee(seg(k, .2, 1.8))) + 3, 206], fill="#ffffff")  # giz
    if 2.0 < k < 2.6: pop_icon(im, "!", 190, 26, k, 2.0, "#ffe040", 32)
    if 6.6 < k < 7.6: ZOOM = (5, 135, 300, 0)
    return wipe(opening(im, k, 0), k, 7.7)
def c2(t):  # PLANO A: caixa de som + placa X
    global ZOOM
    k = t - 10.0; ZOOM = None; cam = lerp(80, 140, ee(seg(k, 0, 3))); im = corr(cam); d = ImageDraw.Draw(im)
    W = lambda x: x - cam
    spk_y = lerp(-60, 352, eo(seg(k, .3, .8))) if k < 1 else 352; im.alpha_composite(IMG["caixa_som"], (int(W(170)), int(spk_y)))
    sgn_y = lerp(-40, 392, eo(seg(k, .9, 1.3))); trig = k > 8.6
    if not trig: im.alpha_composite(IMG["placa_x"], (int(W(300)), int(sgn_y)))
    else: d.ellipse([W(296), 394, W(364), 408], fill="#050505")
    cloud(im, 150, 150, W(390), 300, k - .2, "A")
    playing = 1.5 < k < 6.4
    if playing:
        for n in range(4): ph = (k * 1.3 + n * .25) % 1; note(d, int(W(185) + 20 * math.sin(ph * 6 + n)), int(350 - 80 * ph), ("#7ae0ff", "#ffe040", "#ff7ae0", "#7aff9a")[n])
    # crianças escondidas atrás de caixa (primeiro plano) espiando
    if k < 7.6:
        pk = int(4 * math.sin(k * 3)); put(im, KD(who="bb", arms="none", mouth="grin", eyes="side", sign=False, balloon=False, flip=True), W(365), FY - 30 + pk, sh=False)
        put(im, KD(who="jj", arms="cover", mouth="flat", eyes="side", sign=False, balloon=False, flip=True), W(395), FY - 34 - pk, sh=False)
        d.rectangle([W(340), 330, W(420), FY + 10], fill="#6a4a22", outline="#2a1a08", width=2); d.line([W(340), 350, W(420), 350], fill="#4a3014", width=2); d.line([W(340), 375, W(420), 375], fill="#4a3014", width=2)
    # Springtrap
    if k < 2.2: pass
    elif k < 4.4: x = lerp(470, 330, (k - 2.2) / 2.2); put(im, SP("s_andar", int(k * 6), True), W(x))
    elif k < 5.6:
        x = 330; put(im, SP("s_olhar", min(3, int((k - 4.4) * 4))), W(x)); pop_icon(im, "?", W(x), 140, k, 4.7, sz=32)
        if 4.6 < k < 5.5: ZOOM = (6, W(310), 330, 0)
    elif k < 6.4:
        q = (k - 5.6) / .8; x = lerp(330, 230, q); put(im, SP("s_desvio", int(q * 4), True), W(x), FY - int(30 * math.sin(math.pi * q)))
    elif k < 7.8: x = lerp(230, 40, (k - 6.4) / 1.4); put(im, SP("s_andar", int(k * 6), True), W(x))
    # BB vai conferir a placa e cai no alçapão
    if k >= 7.6:
        if k < 8.2: x = lerp(430, 330, cl((k - 7.6) / .6)); put(im, kidwalk("bb", k, True, mouth="flat", eyes="normal", sign=False, balloon=False), W(x))
        elif k < 8.6: put(im, KD(who="bb", arms="up", mouth="flat", eyes="normal", sign=False, balloon=False, jump=int(24 * math.sin(math.pi * (k - 8.2) / .4))), W(330)); ZOOM = (5, W(330), 320, 0)
        else:
            q = seg(k, 8.6, 9.0); put(im, KD(who="bb", arms="up", mouth="o", eyes="wide", sign=False, balloon=False), W(330), FY + int(170 * q * q), sh=False, cut=int(170 * q * q))
            if k > 9.0:  # só a hélice girando
                hx = W(330); sp = int(8 * math.cos(k * 40)); d.line([hx, 396, hx, 392], fill="#e0c040", width=2); d.line([hx - sp, 391, hx + sp, 391], fill="#e85a2a", width=2)
            pop_icon(im, "!", W(330), 300, k, 8.6, "#ff4040", 32)
        if k > 9.0: put(im, KD(who="jj", arms="cover", mouth="o", eyes="wide", sign=False, balloon=False), W(420)); pop_icon(im, "!", W(420), 180, k, 9.0)
        if 8.6 < k < 9.6: ZOOM = (5, W(345), 340, shake(k, 2))
    return wipe(opening(frente(im, cam), k, 0), k, 9.7)
def c3(t):  # PLANO B: recorte de papelão
    global ZOOM
    k = t - 20.0; ZOOM = None; cam = 200; im = corr(cam); d = ImageDraw.Draw(im); W = lambda x: x - cam
    cx = lerp(150, 300, ee(seg(k, 0, 1.6))); cut = big((C.spring,))  # recorte
    ct = IMG["recorte"].resize((175, 250), Image.NEAREST); put(im, ct, W(cx), FY, rot=(4 * math.sin(k * 12) if k < 1.6 else 0))
    if k < 1.6: put(im, kidwalk("jj", k, False, arms="push", mouth="grin", eyes="shine", sign=False, balloon=False), W(cx - 50))
    elif k < 4.4: put(im, AF("j_joinha", int(k * 6)), W(250)); [star(d, W(300) + 30 * math.cos(n * 2.1 + k * 3), 200 + 40 * math.sin(n * 2.1 + k * 3), 3, "#fff6a0") for n in range(3)] if k < 3 else None
    cloud(im, 120, 140, W(250), 230, k - .3, "B")
    # BB chega, vê o recorte e se assusta
    if k < 4.0:
        if k > 2.2: x = lerp(470, 360, seg(k, 2.2, 3.6)); put(im, kidwalk("bb", k, True, mouth="smile", sign=False, balloon=True) if k < 3.6 else KD(who="bb", arms="none", mouth="flat", eyes="side", sign=False, balloon=False, flip=True), W(x))
        if 3.6 < k < 4.0: ZOOM = (8, W(360), 300, 0); pop_icon(im, "!", W(360), 260, k, 3.75, "#ff4040", 32)
    elif k < 5.0:  # pulo do susto em arco até cair em cima da JJ
        q = (k - 4.0) / 1.0; x = lerp(360, 250, q); y = FY - int(140 * math.sin(math.pi * q)); put(im, AF("j_joinha", 0) if q < .8 else KD(who="jj", arms="up", mouth="o", eyes="wide", sign=False, balloon=False), W(250))
        put(im, AF("b_susto", 2 + int(q * 2)), W(x), y, sh=False, rot=int(-120 * q))
    else:  # pilha no chão
        im.alpha_composite(KD(who="jj", arms="none", mouth="o", eyes="closed", sign=False, balloon=False).rotate(90, Image.NEAREST), (int(W(250)) - 120, FY - 110))
        im.alpha_composite(KD(who="bb", arms="none", mouth="o", eyes="closed", sign=False, balloon=False).rotate(-90, Image.NEAREST), (int(W(250)) - 40, FY - 138))
        dizzy(im, W(250), FY - 74, k)
        if 5.0 < k < 5.4: ZOOM = (5, W(250), 340, shake(k, 3))
    # Springtrap passa, compara com o recorte, dá de ombros
    if 5.6 < k < 7.2: x = lerp(480, 360, (k - 5.6) / 1.6); put(im, SP("s_andar", int(k * 6), True), W(x))
    elif 7.2 <= k < 8.6:
        put(im, SPk(tilt=[0, -4, -6, 4, 6][min(4, int((k - 7.2) * 4))], eyes="glow" if k > 7.9 else "on"), W(360)); pop_icon(im, "?", W(360), 130, k, 7.5, sz=32)
        ZOOM = (5, W(330), 260, 0)
    elif k < 10: x = lerp(360, 60, (k - 8.6) / 1.4); put(im, SP("s_andar", int(k * 6), True), W(x))
    return wipe(opening(frente(im, cam), k, 0), k, 9.7)
BCOL = ["#e02a2a", "#2a6ae0", "#f0c020", "#e04ab8", "#40c060", "#9a4ae0", "#ff8a2a"]
def c4(t):  # PLANO C: barreira de balões
    global ZOOM
    k = t - 30.0; ZOOM = None; cam = 230; im = corr(cam); d = ImageDraw.Draw(im); W = lambda x: x - cam
    sx = None
    if 1.6 < k < 4.6: sx = lerp(520, 330, (k - 1.6) / 3.0)
    cloud(im, 135, 120, W(275), 260, k + .1, "C")
    popped = k > 3.0
    if k < 5.6:
        for n, bx in enumerate(range(380, 471, 15)):
            if n == 3 and popped: continue
            push = 0
            if sx is not None and abs(sx - bx) < 40: push = int((40 - abs(sx - bx)) * (1 if bx >= sx else -1) * .8)
            by = 250 + (n % 2) * 26 + int(5 * math.sin(k * 4 + n)); balloon(d, W(bx) + push, by, 11, BCOL[n], "#ffffff80", W(bx), FY)
        if 3.0 < k < 3.3: [d.rectangle([W(425) + int(30 * math.cos(a)), 262 + int(30 * math.sin(a)), W(425) + int(30 * math.cos(a)) + 2, 264 + int(30 * math.sin(a))], fill=BCOL[3]) for a in [n * .7 for n in range(9)]]; ZOOM = (5, W(425), 300, shake(k, 2))
    # crianças orgulhosas à esquerda
    if k < 4.8:
        sur = k > 2.4
        put(im, AF("b_comemora", int(k * 6)) if not sur else KD(who="bb", arms="none", mouth="o", eyes="wide", sign=False, balloon=False), W(250), FY + 8)
        put(im, AF("j_joinha", int(k * 6)) if not sur else KD(who="jj", arms="none", mouth="o", eyes="wide", sign=False, balloon=False), W(300), FY + 8)
        if sur: pop_icon(im, "!", W(250), 280, k, 2.5, "#ff4040"); pop_icon(im, "!", W(300), 280, k, 2.5, "#ff4040")
    if 1.6 < k < 5.6: put(im, SP("s_andar", int(k * 6), True), W(lerp(520, 150, (k - 1.6) / 4.0)), FY + 2)
    if k >= 4.8:  # tentam consertar e se enroscam, rodopiando, sobem e caem
        q = k - 4.8; up = int(50 * math.sin(math.pi * cl(q / 3.6))) if q < 3.6 else 0
        cx, cy = W(330), FY - up
        put(im, AF("b_enrolado", int(q * 8)), cx - 18, cy, rot=int(15 * math.sin(q * 9)))
        put(im, KD(who="jj", arms="up", mouth="o", eyes="wide" if int(q * 4) % 2 else "side", sign=False, balloon=False), cx + 22, cy, rot=int(-15 * math.sin(q * 9)))
        for n in range(5):  # barbantes enrolando
            a = q * 6 + n; d.arc([cx - 42, cy - 150 + n * 22, cx + 42, cy - 130 + n * 22], int(a * 57) % 360, int(a * 57 + 220) % 360, fill="#f0ece0", width=1)
        for n in range(6): balloon(d, cx - 40 + n * 16, cy - 200 + int(6 * math.sin(q * 5 + n)), 10, BCOL[n], "#ffffff80", cx, cy - 120)
        if q > 3.6: dizzy(im, cx, FY - 150, k); ZOOM = (5, cx, 300, shake(k, 3)) if q < 4.0 else None
    return wipe(opening(frente(im, cam), k, 0), k, 9.7)
def c5(t):  # PLANO FINAL: a rede (corda amarrada no balão do BB)
    global ZOOM
    k = t - 40.0; ZOOM = None; cam = 120; im = corr(cam); d = ImageDraw.Draw(im); W = lambda x: x - cam
    NX0, NX1 = 150, 320  # rede está bem em cima deles!
    d.ellipse([W(325) - 6, 70, W(325) + 6, 82], fill="#808088", outline="#202024")  # roldana
    fallen = k > 6.6; bal_up = 0 if k < 6.0 else int(500 * (k - 6.0) ** 2)
    bbx, bby = W(260), FY
    hand = (bbx - 44, bby - 92)  # mão do balão (pose hold)
    bx_, by_ = hand[0] - 4, hand[1] - 64 - bal_up
    # corda: roldana -> balão do BB
    d.line([W(325), 76, W(320), 76], fill="#d0c0a0"); d.line([W(320), 76, bx_ + 2, by_ + 18], fill="#d0c0a0")
    if not fallen: net(im, W(NX0), 60, W(NX1), 110)
    if k < 6.0:
        arms = "hold" if k < 5.2 else "up"; put(im, KD(who="bb", arms=arms, mouth="grin" if k < 5.2 else "open", eyes="shine", sign=False, balloon=arms == "hold", jump=int(10 * abs(math.sin(k * 8))) if k > 5.2 else 0), bbx)
    if k >= 5.2: balloon(d, bx_ + 4, min(by_, hand[1] - 64), 18, *BB_RED)
    if k >= 6.0 and not fallen: put(im, KD(who="bb", arms="up", mouth="o", eyes="wide", sign=False, balloon=False), bbx)
    if fallen: trapped(im, k, W(180), bbx, "o", "wide", "o", "wide"); q = eo(seg(k, 6.6, 6.9)); ny = int(lerp(60, FY - 150, q)); net(im, W(160), ny, W(300), FY + 4, drape=q >= 1, wob=int(3 * math.sin(k * 20))) if q < 1 else tightnet(im, W(160), W(300), k)
    # JJ amarra a corda no balão
    if k < 2.8: put(im, KD(who="jj", arms="reach", mouth="grin", eyes="shine", sign=False, balloon=False, jump=int(3 * abs(math.sin(k * 10)))), bbx - 90); ZOOM = (5, bbx - 60, 230, 0) if k < 1.0 else None
    if 1.2 < k < 2.6: [star(d, hand[0] + 6 * math.cos(k * 9 + n), hand[1] - 46 + 6 * math.sin(k * 9 + n), 2, "#fff6a0") for n in range(3)]
    if 2.8 <= k and not fallen: put(im, KD(who="jj", arms="point" if k < 6.6 else "up", mouth="grin" if k < 5.2 else "o", eyes="shine" if k < 5.2 else "wide", sign=False, balloon=False), W(180), FY + (6 if fallen else 0))
    cloud(im, 150, 110, W(180), 230, k - 1.0, "D")
    # Springtrap chega (lento, épico)
    if 2.8 < k < 5.2: put(im, SP("s_andar", int(k * 5), True), W(lerp(560, 430, (k - 2.8) / 2.4))); ZOOM = (6, W(470), 250, 0) if k < 3.6 else None
    elif k >= 5.2: put(im, SPk(flip=True, tilt=4 if k > 7.2 else 0, eyes="glow" if 7.4 < k < 8 else "on"), W(430))
    if 6.0 < k < 6.6: ZOOM = (5, bbx, 200, 0)
    if 6.6 < k < 7.2: ZOOM = (5, W(240), 330, shake(k, 3))
    if fallen: pop_icon(im, "!", W(180), 290, k, 6.8, "#ff4040", 32); pop_icon(im, "!", bbx, 290, k, 6.8, "#ff4040", 32); pop_icon(im, "?", W(430), 120, k, 7.6, "#ffe040", 32)
    if k > 7.8: sweat(d, bbx + 20, 315); sweat(d, W(180) - 22, 320)
    return opening(frente(im, cam), k, 0)
def c6(t):  # RENDIÇÃO: bandeira branca, Springtrap passa direto
    global ZOOM
    k = t - 51.0; ZOOM = None; cam = 120; im = corr(cam); d = ImageDraw.Draw(im); W = lambda x: x - cam
    bbx = W(260)
    trapped(im, k, W(180), bbx, "flat", "closed" if k > 4.6 else "side", "flat" if k < 3 or k > 4.6 else "grin", "closed" if k > 4.6 else "side", flag=True); d = ImageDraw.Draw(im)
    balloon(d, W(230) + int(20 * math.sin(k)), int(40 - 30 * k), 14, *BB_RED)  # balão sumindo pra cima
    if k < 2.4: put(im, SPk(flip=True), W(430)); ZOOM = (5, bbx, 280, 0) if k < 1.4 else None
    elif k < 3.0: put(im, SPk(flip=True, tilt=-5), W(lerp(430, 330, (k - 2.4) / .6)))
    elif k < 4.4: put(im, SPk(flip=True, tilt=-7, eyes="glow" if k > 3.6 else "on"), W(330), FY + 2); ZOOM = (5, W(300), 280, 0); sweat(d, bbx + 20, 318)
    else: put(im, SP("s_andar", int(k * 5), True), W(lerp(330, 0, (k - 4.4) / 1.6)), FY + 2)
    if k > 4.6:  # suspiro de alívio
        for n in range(3): d.ellipse([bbx - 10 + n * 6, 300 - int((k - 4.6) * 30) - n * 4, bbx - 6 + n * 6, 304 - int((k - 4.6) * 30) - n * 4], fill=(255, 255, 255, 120))
    return wipe(opening(im, k, 0), k, 5.7)
def c7(t):  # PIADA FINAL: "não acorde ele" -> "OI!"
    global ZOOM
    k = t - 57.0; ZOOM = None; im = sala("quadro_dormindo"); d = ImageDraw.Draw(im)
    awake = k > 3.4
    put(im, SPk(crouch=8, eyes="glow" if awake else "off", tilt=min(9, int((k - 3.4) * 20)) if awake else -3, flip=True), 222, FY + 8)
    if not awake:
        for n in range(3): ph = (k * .7 + n / 3) % 1; icon(im, "z", 240 + int(ph * 20) + int(4 * math.sin(ph * 9)), int(150 - ph * 60), "#8ab0ff", 12 + 4 * (n % 2))
    # BB e JJ entram na ponta dos pés
    if k < 1.8:
        q = k / 1.8; put(im, kidwalk("jj", k * .6, False, arms="cover", mouth="flat", eyes="side", sign=False, balloon=False), lerp(-40, 70, q), FY - int(4 * abs(math.sin(k * 6))))
        put(im, kidwalk("bb", k * .6, False, arms="none", mouth="smile", eyes="side", sign=False, balloon=False), lerp(-10, 116, q), FY - int(4 * abs(math.sin(k * 6 + 1))))
    elif k < 2.6:
        put(im, AF("j_esconde", int(k * 4)), 70); put(im, KD(who="bb", arms="none", mouth="smile", eyes="side", sign=False, balloon=False), 116); ZOOM = (5, 120, 230, 0)
    elif k < 3.6:
        put(im, AF("j_esconde", 0), 70); put(im, AF("b_oi", int(k * 8)), 116, FY - int(6 * abs(math.sin(k * 12))))
        if k < 3.4: ZOOM = (6, 116, 300, 0); pop_icon(im, "!", 116, 222, k, 2.7, "#ffe040", 32)
    elif k < 6.0:
        put(im, KD(who="bb", arms="none", mouth="o", eyes="wide", sign=False, balloon=False), 116); put(im, AF("j_tapa", 1 if k < 4.4 else 3), 70)
        if k > 4.4: sweat(d, 134, 32); sweat(d, 92, 40)
    if 3.4 < k < 4.4: ZOOM = (8, 225, 205, shake(k, 1) if k < 3.6 else 0)
    if 4.4 < k < 6.0: ZOOM = (5, 140, 300, 0)
    if k > 6.0:
        im = Image.new("RGBA", (CW, CH), "#000"); d = ImageDraw.Draw(im)
        if 6.4 < k < 7.0 or k > 7.2:
            for ex in (120, 150): d.rectangle([ex, 236, ex + 4, 240], fill="#fff6c0")
        ZOOM = None
    return opening(im, k, 0)
def c8(t):  # Springtrap dá like e se inscreve
    global ZOOM
    k = t - 64.5; ZOOM = None; im = dark(sala("quadro_dormindo"), 90); d = ImageDraw.Draw(im); lk, sb = k > .95, k > 1.65
    bx, sx, by = 44, 226, 262; pl = int(3 * math.sin(k * 10))
    if not lk: d.rectangle([bx - 32 - pl, by - 28 - pl, bx + 32 + pl, by + 28 + pl], outline="#ffe040", width=2)
    elif not sb: d.rectangle([sx - 40 - pl, by - 28 - pl, sx + 40 + pl, by + 28 + pl], outline="#ffe040", width=2)
    pr = 3 if .85 < k < 1.05 else 0
    d.rectangle([bx - 28, by - 24 + pr, bx + 28, by + 24], fill="#2f6bff" if lk else "#1d1a26", outline="#fff", width=3)
    d.rectangle([bx - 15, by - 2 + pr, bx - 7, by + 15], fill="#fff"); d.polygon([(bx - 5, by - 2 + pr), (bx + 2, by - 16 + pr), (bx + 7, by - 14 + pr), (bx + 5, by - 5 + pr), (bx + 15, by - 5 + pr), (bx + 15, by + 15), (bx - 5, by + 15)], fill="#fff")
    pr = 3 if 1.55 < k < 1.75 else 0
    d.rectangle([sx - 36, by - 24 + pr, sx + 36, by + 24], fill="#5a5a66" if sb else "#ff2a2a", outline="#fff", width=3)
    if sb: sw = int(4 * math.sin(k * 30)); d.ellipse([sx - 10 + sw, by - 14, sx + 10 + sw, by + 9], fill="#ffd84a"); d.rectangle([sx - 13 + sw, by + 5, sx + 13 + sw, by + 10], fill="#ffd84a"); d.ellipse([sx - 3 + sw, by + 10, sx + 3 + sw, by + 15], fill="#ffd84a")
    else: d.polygon([(sx - 12, by - 13), (sx - 12, by + 13), (sx + 13, by)], fill="#fff")
    if k < .6: put(im, SP("s_andar", int(k * 6), True), lerp(330, 135, k / .6))
    elif k < 1.3: put(im, SPk(flip=True, arm=1, lean=-12 if k > .8 else -4, tilt=-4), 120)
    elif k < 2.0: put(im, SPk(arm=1, lean=12 if k > 1.5 else 4, tilt=4), 150)
    else: put(im, SPk(eyes="glow", tilt=int(4 * math.sin(k * 3))), 135)
    if lk: [star(d, bx + 40 * math.cos(n * 1.6 + k * 4), by + 34 * math.sin(n * 1.6 + k * 4), 3) for n in range(4)]
    if sb: [star(d, sx + 50 * math.cos(n * 1.6 + k * 4), by + 34 * math.sin(n * 1.6 + k * 4), 3, "#ffffff") for n in range(4)]
    return opening(im, k, 0, .2)
SC = [(0, 2.0, c0), (2.0, 10.0, c1), (10.0, 20.0, c2), (20.0, 30.0, c3), (30.0, 40.0, c4), (40.0, 51.0, c5), (51.0, 57.0, c6), (57.0, 64.5, c7), (64.5, 67.5, c8)]
def pix(t):
    if t >= E0: return c8(t - E0 + 64.5)
    t = t / ST
    for a, b, f in SC:
        if a <= t < b: return f(t)
    return static(t)
WM = Image.new("RGBA", (700, 120)); _d = ImageDraw.Draw(WM); _f = ImageFont.truetype(INTER, 60); _w = _d.textlength("heitorzinxp", font=_f)
_d.text(((700 - _w) / 2 + 3, 33), "heitorzinxp", font=_f, fill=(0, 0, 0, 35)); _d.text(((700 - _w) / 2, 30), "heitorzinxp", font=_f, fill=(255, 255, 255, 55))
VIG = Image.new("RGBA", (CW, CH)); _v = VIG.load()
for yy in range(CH):
    for xx in range(CW): dd = ((xx - 135) / 150) ** 2 + ((yy - 250) / 270) ** 2; _v[xx, yy] = (0, 0, 0, int(min(150, max(0, (dd - .45) * 180))))
def render(t):
    global ZOOM
    ZOOM = None; im = pix(t).convert("RGBA"); im.alpha_composite(VIG); im = im.convert("RGB")
    if ZOOM:
        z, cx, cy, sh = ZOOM; w, h = 1080 // z, 1920 // z; x0 = int(cl(cx - w // 2 + sh, 0, CW - w)); y0 = int(cl(cy - h // 2, 0, CH - h))
        bg = im.crop((x0, y0, x0 + w, y0 + h)).resize((1080, 1920), Image.NEAREST)
    else: bg = im.resize((1080, 1920), Image.NEAREST)
    bg.paste(WM, (190, int(120 + 1580 * (.5 - .5 * math.cos(2 * math.pi * t / 15)))), WM); return bg
if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:  # prévia de quadros
        ts = [float(x) for x in sys.argv[1].split(",")]; sh = Image.new("RGB", (270 * len(ts), 480))
        for i, tt in enumerate(ts): sh.paste(render(tt).resize((270, 480)), (i * 270, 0))
        sh.save(os.path.join(H, "q.png")); print("ok"); sys.exit()
    out = os.path.join(H, "sbj_sem_audio.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-tune", "animation",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for n in range(int(DUR * FPS)): ff.stdin.write(render(n / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print("ok")
