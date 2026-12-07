"""Etapa 4: vídeo universal ~69 s."""
import os, sys, math, random, subprocess
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "sbj"))
import chars4 as C
from anim4 import frame as AF
import video3 as V  # utilitários (ícones, estrelas, transições, marca d'água)
from video3 import cl, seg, ee, eo, lerp, icon, pop_icon, star, static, opening, wipe, shake, sweat
CW, CH, FY, FPS, DUR = 270, 480, 400, 24, 69.5
CEN = os.path.join(H, "cen"); IMG = {n: Image.open(os.path.join(CEN, n + ".png")).convert("RGBA") for n in ("escritorio", "porta", "corredor_oeste", "corredor_leste", "palco")}
SILK = V.SILK; ZOOM = None; TXT = []
def put(im, s, x, y=FY, sh=True, dark=0, rot=0):
    if sh: ImageDraw.Draw(im).ellipse([x - 26, y - 4, x + 26, y + 4], fill=(0, 0, 0, 150))
    if dark:
        a = s.getchannel("A"); s = Image.blend(s, Image.new("RGBA", s.size, (0, 0, 0, 255)), dark); s.putalpha(a)
    if rot: s = s.rotate(rot, Image.NEAREST, center=(70, 188))
    im.alpha_composite(s, (int(x) - 70, int(y) - 188))
def eyes_glow(im, x, y, col=(255, 240, 200)):
    g = Image.new("RGBA", (CW, CH)); d = ImageDraw.Draw(g)
    for ex in (x - 10, x + 10): d.ellipse([ex - 4, y - 4, ex + 4, y + 4], fill=col + (255,))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(2))); ImageDraw.Draw(im).point([(x - 10, y), (x + 10, y)], fill="#ffffff")
DOOR = {"L": 0., "R": 0.}; LIGHT = {"L": False, "R": False}
def office(cam, dl=0., dr=0., chars=(), front=(), lightL=False, lightR=False, sh=0):
    """chars: (sprite, mundo_x, lado) personagens no vão da porta; front: (sprite, mundo_x) dentro do escritório"""
    im = Image.new("RGBA", (CW, CH), "#000"); bg = IMG["escritorio"].copy(); d = ImageDraw.Draw(bg)
    for side, xd, lit in (("L", 40, lightL), ("R", 410, lightR)):
        if lit: l = Image.new("RGBA", bg.size); ImageDraw.Draw(l).polygon([(xd + 45, 150), (xd + 90, FY), (xd, FY)], fill=(255, 240, 200, 70)); bg.alpha_composite(l)
        for s, x, sd in chars:
            if sd == side:
                put(bg, s, x, FY, dark=0 if lit else .88)
                if not lit: eyes_glow(bg, x, FY - 188 + 38, (255, 60, 60) if side == "L" else (220, 120, 255))
        h = int(250 * (dl if side == "L" else dr))
        if h > 0: bg.alpha_composite(IMG["porta"].crop((0, 250 - h, 90, 250)), (xd, 150))
    for s, x in front: put(bg, s, x, FY + 8)
    im.alpha_composite(bg.crop((int(cam) + sh, 0, int(cam) + sh + CW, CH))); return im
def cctv(s, t, label=""):
    g = s.convert("L").convert("RGBA"); g = g.point(lambda v: min(255, int(v * 1.5))); g.alpha_composite(Image.new("RGBA", (CW, CH), (50, 130, 70, 80))); d = ImageDraw.Draw(g); r = random.Random(int(t * 24))
    for y in range(0, CH, 3): d.line([0, y, CW, y], fill=(0, 0, 0, 60))
    for _ in range(400): d.point((r.randrange(CW), r.randrange(CH)), fill=(220, 220, 220, r.randint(30, 120)))
    if int(t * 2) % 2: d.ellipse([16, 18, 26, 28], fill="#ff2020")
    for (x, y, sx, sy) in ((8, 8, 1, 1), (262, 8, -1, 1), (8, 472, 1, -1), (262, 472, -1, -1)): d.line([x, y, x + 18 * sx, y], fill="#e0e0e0", width=2); d.line([x, y, x, y + 18 * sy], fill="#e0e0e0", width=2)
    if label: icon(g, label, 210, 440, "#e0e0e0", 16)
    return g
def cam_feed(nome, ch, t, x=135, scale=.75, label=""):
    s = IMG[nome].copy()
    if ch is not None: c = ch.resize((int(140 * scale), int(200 * scale)), Image.NEAREST); s.alpha_composite(c, (int(x - 70 * scale), int(410 - 188 * scale)))
    return cctv(s, t, label)
def battery(im, x, y, lvl, blink=False, t=0):
    d = ImageDraw.Draw(im); col = "#40e060" if lvl > .5 else "#f0c020" if lvl > .25 else "#ff2020"
    if blink and int(t * 6) % 2: col = "#5a0a0a"
    d.rectangle([x, y, x + 26, y + 12], outline="#ffffff", width=2); d.rectangle([x + 27, y + 4, x + 29, y + 8], fill="#ffffff")
    d.rectangle([x + 3, y + 3, x + 3 + int(20 * lvl), y + 9], fill=col)
def hud(t, clock="5:59", power=None):
    TXT.append((clock + " AM", 70, 56, "#ffffff", 820))
    if power is not None: TXT.append((f"{int(power)}%", 1760, 52, "#ffffff" if power > 20 else "#ff4040", 60))
def bang(im, t, t0, x, y):
    k = t - t0
    if 0 <= k < .35:
        d = ImageDraw.Draw(im)
        for n in range(10): a = n * .63; r1, r2 = 10 + 30 * k, 26 + 70 * k; d.line([x + r1 * math.cos(a), y + r1 * math.sin(a), x + r2 * math.cos(a), y + r2 * math.sin(a)], fill="#fff6c0", width=2)
def sparks(im, x, y, t, t0, n=24, seed=1):
    k = t - t0
    if k < 0 or k > 1: return
    d = ImageDraw.Draw(im); r = random.Random(seed)
    for _ in range(n):
        a = r.uniform(-3.1, 0); v = r.uniform(30, 90); px, py = x + math.cos(a) * v * k, y + math.sin(a) * v * k + 90 * k * k
        if r.random() > k: d.rectangle([int(px), int(py), int(px) + 1, int(py) + 1], fill=r.choice(["#fff6c0", "#ffd84a", "#ff9a2a"]))
import types; V4 = types.SimpleNamespace(CAMX=0)
def putw(im, s, x, *a, **k): put(im, s, x - V4.CAMX, *a, **k)
GF = lambda nome, t, f=False, sp=6: AF(nome, int(t * sp), f)
# ====================== CENAS ======================
def c0(t):  # GANCHO: Bonnie surge na porta
    global ZOOM
    lit = t > .5 and int(t * 10) % 3 != 0
    im = office(0, chars=[(AF("bo_ataque", 2 if t > .7 else 0), 85, "L")], lightL=lit)
    ZOOM = (5 if t < .7 else 8, 85, 250 if t < .7 else 225, shake(t, 2) if t > .7 else 0)
    return im if t < 1.8 else static(t)
def c_title(t):  # cena de título estilo "versus"
    global ZOOM
    k = t - 2.0; ZOOM = None; im = Image.new("RGBA", (CW, CH), "#06050a"); d = ImageDraw.Draw(im); r = random.Random(3)
    for _ in range(160): d.point((r.randrange(CW), r.randrange(CH)), fill=(r.randint(80, 200),) * 3)
    def head(s, crop, sc, x, y): h = s.crop(crop); h = h.resize((int(h.width * sc), int(h.height * sc)), Image.NEAREST); im.alpha_composite(h, (int(x), int(y)))
    sl = eo(seg(k, .2, .6)); sr = eo(seg(k, .5, .9))
    head(C.flip(C.classic("bonnie", jaw=6, eyes="glow")), (30, 0, 110, 70), 2.2, lerp(300, 110, sr), 226); head(C.gfreddy(jaw=2), (34, 0, 106, 74), 2.2, lerp(-170, -8, sl), 270)
    head(C.flip(C.classic("chica", jaw=7, eyes="glow")), (34, 10, 106, 70), 2.2, lerp(300, 118, sr), 340); head(C.gregory(eyes="wide"), (54, 58, 86, 98), 2.6, lerp(-170, 34, sl), 370)
    if k > .2: TXT.append(("FREDDY", 300, 110, "#e08a2c")); TXT.append(("& GREGORY", 430, 64, "#5a8ae0"))
    if k > .5: TXT.append(("VS", 560, 120, "#ffffff"))
    if k > .8: TXT.append(("BONNIE", 720, 110, "#7a5ad0")); TXT.append(("& CHICA", 850, 64, "#e8c840"))
    if k < .25 or .48 < k < .56 or .78 < k < .86: im.alpha_composite(Image.new("RGBA", (CW, CH), (255, 255, 255, 90)))
    return wipe(im, k, 2.3)
def minimap(im, side, q):
    """mapa simples: escritório (Gregory azul) + dois corredores; ponto do personagem vindo em direção ao escritório"""
    d = ImageDraw.Draw(im); x0, y0 = 176, 300
    d.rectangle([x0 - 4, y0 - 4, x0 + 84, y0 + 120], fill=(0, 0, 0, 170), outline="#e0e0e0")
    for hx in (x0 + 12, x0 + 68): d.rectangle([hx - 6, y0 + 6, hx + 6, y0 + 90], outline="#a0a0a0")
    d.rectangle([x0 + 18, y0 + 90, x0 + 62, y0 + 112], outline="#ffffff", width=2); d.ellipse([x0 + 37, y0 + 98, x0 + 43, y0 + 104], fill="#3a8ae0")
    if side:
        hx = x0 + 12 if side == "L" else x0 + 68; yy = int(y0 + 14 + 66 * q); col = "#9a6ae0" if side == "L" else "#f0d040"
        d.ellipse([hx - 5, yy - 5, hx + 5, yy + 5], fill=col, outline="#000"); d.polygon([(hx - 4, yy + 9), (hx + 4, yy + 9), (hx, yy + 15)], fill="#ff4040")
        d.rectangle([hx - 7, y0 + 6, hx + 7, y0 + 90], outline="#ff4040")
def c1(t):  # 5:59 — câmeras com mapa: Bonnie à esquerda, cozinha, Chica à direita
    global ZOOM
    k = t - 4.6; ZOOM = None; hud(t, "5:59", 23)
    if k < 1.0:  # Gregory pega o tablet: rosto iluminado de verde
        im = office(135, front=[(GF("gr_watch", k), 250), (GF("gf_idle", k), 330)]); ZOOM = (6, 115, 300, 0)
        g = Image.new("RGBA", (CW, CH)); ImageDraw.Draw(g).ellipse([90, 240, 150, 320], fill=(80, 255, 140, 50)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(6)))
        return opening(im, k, 0, .25)
    if k < 2.8: q = seg(k, 1.0, 2.8); im = cam_feed("corredor_oeste", AF("bo_andar", int(k * 4)), t, 135, lerp(.6, .9, q), "2A"); minimap(im, "L", q); pop_icon(im, "!", 135, 100, k, 1.6, "#ff4040", 32); return im
    if k < 4.0:
        im = cctv(Image.new("RGBA", (CW, CH), "#050505"), t, "6"); d = ImageDraw.Draw(im)
        for n in range(3): rr = 14 + n * 14 + int((k * 40) % 14); d.arc([135 - rr, 230 - rr, 135 + rr, 230 + rr], -50, 50, fill="#e0e0e0", width=2)
        d.rectangle([108, 220, 122, 240], fill="#e0e0e0"); d.polygon([(122, 220), (134, 208), (134, 252), (122, 240)], fill="#e0e0e0")
        for n in range(3): x = 80 + n * 50 + int(6 * math.sin(k * 20 + n)); y = 320 + int(30 * ((k * 2 + n * .3) % 1)); d.ellipse([x - 10, y - 4, x + 10, y + 4], outline="#e0e0e0", width=2); d.line([x + 10, y, x + 20, y - 4], fill="#e0e0e0", width=2)  # panelas
        minimap(im, "R", 0); return im
    if k < 5.8: q = seg(k, 4.0, 5.8); im = cam_feed("corredor_leste", AF("ch_andar", int(k * 4)), t, 135, lerp(.6, .9, q), "4A"); minimap(im, "R", .2 + .6 * q); pop_icon(im, "!", 135, 100, k, 4.5, "#ff4040", 32); return im
    q = seg(k, 6.2, 6.9); im = office(135, front=[(K_("gr_idle_wide"), 250), (GF("gf_andar", k) if q < 1 else GF("gf_protege", k), lerp(330, 262, q))])
    pop_icon(im, "!", 115, 230, k, 5.8, "#ff4040", 24)
    ZOOM = (6, 115, 300, 0) if k < 6.2 else (5, 127, 300, 0)
    return wipe(im, k, 7.1)
@lru_cache(None)
def K_(n):
    return {"gr_idle_wide": C.gregory(eyes="wide"), "gr_back": C.gregory(eyes="wide", arms="cover"), "gr_look": C.gregory(eyes="side", mouth="open")}[n]
def c2(t):  # portas fechadas, impactos, energia caindo
    global ZOOM
    k = t - 12.0; ZOOM = None; pw = 23 - 10 * seg(k, 2, 9)
    hud(t, "5:59", pw)
    dl = ee(seg(k, 1.6, 1.85)); dr = ee(seg(k, 5.2, 5.45))
    if k < 3.6: cam = 0; sh = shake(k, 3) if 2.3 < k < 2.6 else 0
    elif k < 4.2: cam = lerp(0, 270, ee(seg(k, 3.6, 4.2))); sh = 0
    else: cam = 270; sh = shake(k, 3) if 5.9 < k < 6.2 else 0
    bo = AF("bo_bate", 0 if k < 2.3 else 1 + int((k - 2.3) * 8) % 3) if k < 3.4 else None
    ch = AF("ch_bate", 0 if k < 5.9 else 1 + int((k - 5.9) * 8) % 3) if 4.4 < k < 7 else None
    chars = ([(bo, 90 + (10 if k > 1.2 else 30 - 20 * seg(k, .4, 1.2)), "L")] if bo else []) + ([(ch, 455, "R")] if ch else [])
    gx = 150 if k < 3.8 else 390; grn = "gr_aperta" if (1.4 < k < 2.0 or 5.0 < k < 5.6) else "gr_idle"
    front = [(GF(grn, k * 2), gx), (GF("gf_protege", k), 230 if k < 3.8 else 310)]
    im = office(cam, dl, dr, chars, front, lightL=.4 < k < 2.0, lightR=4.4 < k < 5.6, sh=sh)
    if k < 1.6: ZOOM = (6, 90 - cam, 240, 0)
    bang(im, k, 2.3, 90 - cam, 260); bang(im, k, 5.9, 455 - cam, 260)
    if 2.3 < k < 2.7: ZOOM = (5, 110, 280, shake(k, 4))
    if 5.9 < k < 6.3: ZOOM = (5, 160, 280, shake(k, 4))
    if 6.5 < k < 8.5:  # energia caindo: close na barra
        ZOOM = None; battery(im, 110, 60, pw / 100, True, k); icon(im, "!", 150, 84, "#ff4040", 24)
    if k > 8.4:  # Freddy olha pro Gregory e faz que não com a cabeça
        im = office(270, 1, 1, [], [(C.gfreddy(tilt=int(5 * math.sin(k * 10)), arm=0), 340), (GF("gr_watch", k), 420)]); ZOOM = (5, 110, 270, 0)
    return wipe(im, k, 9.7)
def c3(t):  # Bonnie invade; Freddy protege; barriga abre; Gregory entra
    global ZOOM
    k = t - 22.0; ZOOM = None; hud(t, "5:59", 12)
    if k < 1.6: im = cam_feed("corredor_oeste", None, t, label="2A"); pop_icon(im, "?", 135, 200, k, .5, "#ffe040", 32); return opening(im, k, 0, .2)
    if k < 2.6: im = cam_feed("corredor_leste", AF("ch_andar", int(k * 4)), t, 135, 1.0, "4A"); return im
    dl = 1 - ee(seg(k, 2.8, 3.1))
    if k < 4.4:
        bx = lerp(90, 150, ee(seg(k, 3.2, 3.8))); im = office(0, dl, 1, [(AF("bo_ataque", int(k * 6)), bx, "L")] if k < 3.4 else [], [(GF("gr_look" if False else "gr_idle", k), 210), (GF("gf_impacto", int((k - 3.6) * 6)) if k > 3.6 else GF("gf_protege", k), 165)], lightL=True)
        if k > 3.4: put(im, AF("bo_ataque", 2), bx, FY + 4)
        bang(im, k, 3.6, 135, 260); sparks(im, 140, 240, k, 3.6)
        ZOOM = (5, 150, 280, shake(k, 4)) if 3.6 < k < 4.0 else None
        return im
    if k < 6.6:  # barriga abre, Gregory entra
        h = seg(k, 4.5, 5.2); im = office(0, 0, 1, [], [], lightL=True); put(im, AF("bo_bate", 3), 60, FY)
        hh = h if k < 6.1 else 1 - .85 * seg(k, 6.1, 6.5)
        put(im, C.gfreddy(hatch=hh, greg=k > 6.0, crouch=3, low=k > 6.0 and int(k * 6) % 2 == 0), 150, FY + 8)
        if k < 6.0:
            q = seg(k, 5.3, 6.0); g = GF("gr_corre", k, True, 10); sc = lerp(1, .45, ee(seg(q, .5, 1)))
            if sc < 1: g = g.resize((int(140 * sc), int(200 * sc)), Image.NEAREST)
            gx, gy = lerp(220, 150, q), lerp(FY + 8, FY - 90, q) - 40 * math.sin(math.pi * q)
            im.alpha_composite(g, (int(gx - 70 * sc), int(gy - 188 * sc)))
        ZOOM = (5, 150, 300, 0); pop_icon(im, "!", 150, 180, k, 4.5, "#ffe040")
        return im
    # visão de dentro do compartimento
    im = office(135, 0, 0, [], [], lightL=True); q = seg(k, 6.6, 11.6)
    put(im, AF("bo_andar", int(k * 4)), lerp(60, 110, q), FY + int(10 * q)); put(im, AF("ch_andar", int(k * 4), True), lerp(220, 170, q), FY + int(10 * q))
    M = Image.new("L", (CW, CH), 255); ImageDraw.Draw(M).ellipse([40, 150, 230, 380], fill=0); im.paste((8, 4, 2, 255), mask=M)
    d = ImageDraw.Draw(im); d.ellipse([40, 150, 230, 380], outline="#3ae0d8", width=3); battery(im, 120, 410, .18, True, k)
    ZOOM = (int(lerp(4, 5, q)) if q > .5 else None) and (5, 135, 270, 0)
    return wipe(im, k, 11.7)
def c4(t):  # Gregory sai, Faz-Cam, FLASH
    global ZOOM
    k = t - 34.0; ZOOM = None; V4.CAMX = 135; hud(t, "5:59", 8)
    bo = AF("bo_ataque" if k < 7 else "bo_atordoado", int(k * 6)); chs = AF("ch_ataque" if k < 7 else "ch_atordoada", int(k * 6), True)
    if k < 2.4:  # espia: os dois chegando no mesmo lugar
        im = office(135, 0, 0, [], []); putw(im, AF("bo_andar", int(k * 4)), 200, FY); putw(im, AF("ch_andar", int(k * 4), True), 250, FY)
        putw(im, C.gfreddy(hatch=1, greg=True, crouch=3), 330, FY + 8); ZOOM = (5, 145, 290, 0); pop_icon(im, "!", 195, 200, k, 1.2, "#ffe040"); return opening(im, k, 0, .2)
    im = office(135, 0, 0, [], [])
    putw(im, bo, 175, FY); putw(im, chs, 235, FY)
    putw(im, C.gfreddy(arm=1, hatch=0 if k > 3.4 else 1 - seg(k, 2.6, 3.4), crouch=2, low=int(k * 6) % 2 == 0), 300, FY + 8)
    if k < 3.4: putw(im, GF("gr_corre", k, False, 10), lerp(330, 380, seg(k, 2.6, 3.4)), FY + 8)
    elif k < 6.9: putw(im, AF("gr_cam", 0 if k < 5 else 1 + int(k * 4) % 2, True), 370, FY + 8)
    else: putw(im, AF("gr_cam", 3, True), 370, FY + 8)
    if 4.0 < k < 6.9:  # carregando
        d = ImageDraw.Draw(im); q = seg(k, 4.0, 6.9); d.rectangle([195, 260, 195 + int(40 * q), 264], fill="#7ad8ff"); pop_icon(im, "!", 235, 230, k, 6.2, "#ff4040", 32)
        ZOOM = (8, 218, 315, 0) if k > 6.2 else (6, 225, 290, 0)
    if 3.4 < k < 6.9:  # foco no Gregory: resto escurece, holofote nele
        M = Image.new("L", (CW, CH), 170); ImageDraw.Draw(M).ellipse([180, 240, 290, 430], fill=0); M = M.filter(ImageFilter.GaussianBlur(10)); im.paste((0, 0, 0, 255), mask=M)
        if k > 4.0: g = Image.new("RGBA", (CW, CH)); r_ = int(6 + 10 * seg(k, 4.0, 6.9)); ImageDraw.Draw(g).ellipse([209 - r_, 320 - r_, 209 + r_, 320 + r_], fill=(150, 230, 255, 120)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(3)))
    if 6.9 <= k < 7.6: return Image.new("RGBA", (CW, CH), "#ffffff")
    if 7.6 <= k < 8.4: im.alpha_composite(Image.new("RGBA", (CW, CH), (255, 255, 255, int(255 * (1 - seg(k, 7.6, 8.4))))))
    if k > 7.6:
        for x in (40, 100): [star(ImageDraw.Draw(im), x + 18 * math.cos(k * 6 + n * 2.1), 196 + 6 * math.sin(k * 6 + n * 2.1), 3) for n in range(3)]
        if k > 8.8: ZOOM = (5, 70, 260, 0)
    return wipe(im, k, 11.7)
def split(k, Lc, Rc, dq, front_L=(), front_R=()):
    L_ = office(0, dq, dq, Lc, front_L, True, False); R_ = office(270, dq, dq, Rc, front_R, False, True)
    im = Image.new("RGBA", (CW, CH)); im.alpha_composite(L_.crop((0, 0, 135, CH)), (0, 0)); im.alpha_composite(R_.crop((135, 0, 270, CH)), (135, 0))
    ImageDraw.Draw(im).line([135, 0, 135, CH], fill="#000", width=3); return im
def c5(t):  # Freddy empurra os dois pra fora; recuperam; portas fecham juntas
    global ZOOM
    k = t - 46.0; ZOOM = None; hud(t, "5:59", 4)
    if k < 2.4:  # empurra Bonnie pela porta esquerda
        V4.CAMX = 0; im = office(0, 0, 0, [], []); q = seg(k, .8, 1.9); bx = lerp(175, 85, ee(q))
        putw(im, AF("bo_atordoado", int(k * 6)), bx, FY, rot=int(8 * q)); fx = lerp(280, 245, seg(k, 0, .8)) if k < .8 else bx + 75
        putw(im, C.gfreddy(arm=1, lean=-8 if k > .8 else 0, step=(1, 0, -1, 0)[int(k * 8) % 4]), fx, FY + 8)
        if .8 < k < 2: icon(im, "<", bx - 40, 230, "#ffe040", 32)
        ZOOM = (5, 140, 290, 0)
        return opening(im, k, 0, .2)
    if k < 4.8:  # empurra Chica pela porta direita
        V4.CAMX = 270; im = office(270, 0, 0, [], []); q = seg(k, 3.2, 4.3); cxp = lerp(365, 455, ee(q))
        putw(im, AF("ch_atordoada", int(k * 6), True), cxp, FY, rot=-int(8 * q)); fx = lerp(290, 300, seg(k, 2.4, 3.2)) if k < 3.2 else cxp - 70
        putw(im, C.gfreddy(arm=1, lean=8 if k > 3.2 else 0, step=(1, 0, -1, 0)[int(k * 8) % 4]), fx, FY + 8)
        putw(im, C.gregory(eyes="wide", arms="hold"), 330 if k < 3.2 else 320, FY + 8)
        if 3.2 < k < 4.5: icon(im, ">", cxp - 270 + 40, 230, "#ffe040", 32)
        ZOOM = (5, 130, 290, 0)
        return im
    rec = k > 5.2
    bo = AF("bo_atordoado" if not rec else ("bo_bate" if k < 6.0 else "bo_ataque"), int(k * 6)); ch = AF("ch_atordoada" if not rec else ("ch_bate" if k < 6.0 else "ch_ataque"), int(k * 6))
    if k < 7.6:  # tela dividida: os dois acordam; Gregory aperta a esquerda, Freddy a direita
        dq = ee(seg(k, 6.3, 6.6)); press = k > 6.1
        im = split(k, [(bo, 85 + (14 if k > 6.0 else 0), "L")], [(ch, 455 - (14 if k > 6.0 else 0), "R")], dq,
                   [(AF("gr_aperta", 1 if press else 0, True), 24)], [(C.gfreddy(arm=1 if press else 0, lean=10 if press else 0), 528)])
        if 5.2 < k < 6.0: pop_icon(im, "!", 67, 160, k, 5.2, "#ff4040", 32); pop_icon(im, "!", 202, 160, k, 5.25, "#ff4040", 32)
        bang(im, k, 6.6, 67, 260); bang(im, k, 6.6, 202, 260)
        if 6.6 < k < 7.0: ZOOM = (4, 135, 240, shake(k, 4)) if False else None
        return im
    # Freddy abraça e protege o Gregory; bateria acabando; 5:59 piscando
    V4.CAMX = 135; im = office(135, 1, 1, [], [])
    q = seg(k, 7.6, 8.4); putw(im, C.gfreddy(arm=1 if q < 1 else 3, carry=q >= 1, crouch=int(6 * math.sin(math.pi * q)), low=int(k * 6) % 2 == 0), 300, FY + 8)
    if q < 1: putw(im, GF("gr_corre", k, False, 10), lerp(350, 304, q), FY + 8 - int(30 * math.sin(math.pi * q)))
    battery(im, 150, 60, .04, True, k); ZOOM = (5, 165, 300, 0) if k < 9.6 else None
    if k > 9.6: TXT.append(("5:59", 760, 260, "#ff4040" if int(k * 4) % 2 else "#ffffff"))
    return im
def c6(t):  # 6:00 AM, vitória
    global ZOOM
    k = t - 58.0; ZOOM = None
    if k < 1.6:
        im = Image.new("RGBA", (CW, CH), "#000"); TXT.append(("5:59" if k < .8 else "6:00", 760, 260 if k < .8 else 300, "#ffffff"))
        if k > .8: TXT.append(("AM", 1060, 120, "#ffe040")); [star(ImageDraw.Draw(im), 135 + 80 * math.cos(n + k * 3), 240 + 80 * math.sin(n + k * 3), 3, "#fff6a0") for n in range(6)]
        return im
    im = office(135, 1 - seg(k, 2, 2.6), 1 - seg(k, 2, 2.6), [], [(GF("gf_joinha", k) if k > 3.6 else C.gfreddy(), 300), (GF("gr_alivio", k), 240)])
    im.alpha_composite(Image.new("RGBA", (CW, CH), (255, 210, 140, 40)))
    if k > 2.0: [star(ImageDraw.Draw(im), 135 + 100 * math.cos(n * 1.3 + k * 2), 150 + 30 * math.sin(n * 1.7 + k * 3), 2, "#fff6a0") for n in range(8)]
    ZOOM = (5, 270, 300, 0) if k > 3.6 else None
    TXT.append(("6:00 AM", 70, 56, "#ffe040", 820))
    return opening(im, k, 1.6, .3)
def c7(t):  # monitor: Bonnie e Chica de volta ao palco; joinha; like/inscrever
    global ZOOM
    k = t - 64.0; ZOOM = None
    if k < 2.2:
        s = IMG["palco"].copy(); im = cctv(s, t, "1A") if k < 1.2 else office(135, 0, 0, [], [(GF("gf_joinha", 2), 300), (C.gregory(eyes="side", mouth="smile"), 240)])
        if k >= 1.2: ZOOM = (5, 280, 290, 0)
        return im
    k2 = k - 2.2; im = V.dark(office(135, 0, 0, [], []), 110); d = ImageDraw.Draw(im); lk, sb = k2 > 1.0, k2 > 2.0
    bx, by, sx, sy = 205, 262, 70, 236
    d.rectangle([bx - 28, by - 22, bx + 28, by + 22], fill="#2f6bff" if lk else "#1d1a26", outline="#fff", width=3)
    d.rectangle([bx - 13, by - 2, bx - 6, by + 13], fill="#fff"); d.polygon([(bx - 4, by - 2), (bx + 2, by - 14), (bx + 6, by - 12), (bx + 4, by - 4), (bx + 13, by - 4), (bx + 13, by + 13), (bx - 4, by + 13)], fill="#fff")
    d.rectangle([sx - 34, sy - 22, sx + 34, sy + 22], fill="#5a5a66" if sb else "#ff2a2a", outline="#fff", width=3)
    if sb: sw = int(4 * math.sin(k2 * 30)); d.ellipse([sx - 9 + sw, sy - 13, sx + 9 + sw, sy + 8], fill="#ffd84a"); d.rectangle([sx - 12 + sw, sy + 4, sx + 12 + sw, sy + 9], fill="#ffd84a")
    else: d.polygon([(sx - 10, sy - 11), (sx - 10, sy + 11), (sx + 11, sy)], fill="#fff")
    put(im, C.gfreddy(arm=2 if k2 > .7 else 0, jaw=2), 165, FY)
    j = int(46 * math.sin(math.pi * cl((k2 - 1.6) / .6))); put(im, C.gregory(arms="up" if j > 10 else "idle", mouth="smile", eyes="normal", jump=j), 70, FY)
    if lk: [star(d, bx + 36 * math.cos(n * 1.6 + k2 * 4), by + 30 * math.sin(n * 1.6 + k2 * 4), 3) for n in range(4)]
    if sb: [star(d, sx + 42 * math.cos(n * 1.6 + k2 * 4), sy + 30 * math.sin(n * 1.6 + k2 * 4), 3, "#ffffff") for n in range(4)]
    return opening(im, k2, 0, .2) if k2 < 3.2 else static(t)
SC = [(0, 2.0, c0), (2.0, 4.6, c_title), (4.6, 12.0, c1), (12.0, 22.0, c2), (22.0, 34.0, c3), (34.0, 46.0, c4), (46.0, 58.0, c5), (58.0, 64.0, c6), (64.0, 69.5, c7)]
def pix(t):
    for a, b, f in SC:
        if a <= t < b: return f(t)
    return static(t)
def render(t):
    global ZOOM
    ZOOM = None; TXT.clear(); im = pix(t).convert("RGBA"); im.alpha_composite(V.VIG); im = im.convert("RGB")
    if ZOOM:
        z, cx, cy, sh = ZOOM; w, h = 1080 // z, 1920 // z; x0 = int(cl(cx - w // 2 + sh, 0, CW - w)); y0 = int(cl(cy - h // 2, 0, CH - h))
        bg = im.crop((x0, y0, x0 + w, y0 + h)).resize((1080, 1920), Image.NEAREST)
    else: bg = im.resize((1080, 1920), Image.NEAREST)
    d = ImageDraw.Draw(bg); d.fontmode = "1"
    for it in TXT:
        s, y, size, col = it[:4]; f = ImageFont.truetype(SILK, size); w = d.textlength(s, font=f); x = it[4] if len(it) > 4 else (1080 - w) / 2
        if len(it) > 4 and x > 540: x = 1080 - 70 - w
        for ox in (-6, 0, 6):
            for oy in (-6, 0, 6): d.text((x + ox, y + oy), s, font=f, fill="#000")
        d.text((x, y), s, font=f, fill=col)
    bg.paste(V.WM, (190, int(120 + 1580 * (.5 - .5 * math.cos(2 * math.pi * t / 15)))), V.WM); return bg
if __name__ == "__main__":
    if len(sys.argv) > 1:
        ts = [float(x) for x in sys.argv[1].split(",")]; sh = Image.new("RGB", (270 * len(ts), 480))
        for i, tt in enumerate(ts): sh.paste(render(tt).resize((270, 480)), (i * 270, 0))
        sh.save(os.path.join(H, "q.png")); print("ok"); sys.exit()
    out = os.path.join(H, "gfg_sem_audio.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-tune", "animation", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for n in range(int(DUR * FPS)): ff.stdin.write(render(n / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print("ok")
