"""FvF Etapa 4: vídeo universal 60 s, 270x480 ampliado (4x, zoom 5x/6x/8x), 24 fps."""
import os, math, random, subprocess
from PIL import Image, ImageDraw, ImageFont
import chars
from anim import frame as AF, caido
H = os.path.dirname(os.path.abspath(__file__)); CEN = os.path.join(H, "cen")
CW, CH, FY, FPS, DUR = 270, 480, 408, 24, 61.3
IMG = {n: Image.open(os.path.join(CEN, n + ".png")).convert("RGBA") for n in ("salao_fundo", "salao_mesas", "salao_frente", "corredor", "cove_palco", "cove_cortina_esq", "cove_cortina_dir")}
SILK = os.path.join(H, "..", "voz", "Silk-Bold.ttf"); INTER = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
TXT = []
def cl(v, a=0., b=1.): return max(a, min(b, v))
def seg(t, a, b): return cl((t - a) / (b - a))
def ee(k): k = cl(k); return k * k * (3 - 2 * k)
def eo(k): k = cl(k); return 1 - (1 - k) ** 3
def put(im, s, x, y=FY, sh=True):
    if sh: ImageDraw.Draw(im).ellipse([x - 32, y - 4, x + 32, y + 4], fill=(0, 0, 0, 170))
    im.alpha_composite(s, (int(x) - 70, int(y) - 188))
def fl(s): return chars.flip(s)
def dark(im, a): im.alpha_composite(Image.new("RGBA", (CW, CH), (0, 0, 0, int(a)))); return im
def cone(im, x, col=(255, 214, 120), a=34, top=37):
    l = Image.new("RGBA", (CW, CH)); d = ImageDraw.Draw(l); d.polygon([(x - 12, top), (x + 12, top), (x + 80, 420), (x - 80, 420)], fill=col + (a,)); d.ellipse([x - 88, 404, x + 88, 430], fill=col + (a,)); im.alpha_composite(l)
def corr(cam):  # corredor com câmera (cam = x do mundo)
    im = Image.new("RGBA", (CW, CH), "#000"); im.alpha_composite(IMG["corredor"].crop((int(cam), 0, int(cam) + CW, CH))); return im
def salao(cam):
    im = Image.new("RGBA", (CW, CH), "#000"); im.alpha_composite(IMG["salao_fundo"].crop((int(cam), 0, int(cam) + CW, CH))); im.alpha_composite(IMG["salao_mesas"].crop((int(cam), 0, int(cam) + CW, CH))); return im
def frente(im, cam): im.alpha_composite(IMG["salao_frente"].crop((int(cam * 1.4), 0, int(cam * 1.4) + CW, CH))); return im
def sparks(im, x, y, t0, t, n=40, seed=1, spd=90):
    k = t - t0
    if k < 0 or k > 1.6: return
    d = ImageDraw.Draw(im); r = random.Random(seed)
    for _ in range(n):
        a = r.uniform(-3.1, 0.2); v = r.uniform(.3, 1) * spd; px = x + math.cos(a) * v * k; py = y + math.sin(a) * v * k + 120 * k * k
        if r.random() < 1 - k / 1.6: d.rectangle([int(px), int(py), int(px) + 1, int(py) + 1], fill=r.choice(["#fff6c0", "#ffd84a", "#ff9a2a", "#ffffff"]))
    if k < .12: g = Image.new("RGBA", (CW, CH)); ImageDraw.Draw(g).ellipse([x - 40, y - 40, x + 40, y + 40], fill=(255, 230, 150, 90)); im.alpha_composite(g)
def speed(im, t, k):
    d = ImageDraw.Draw(im); r = random.Random(int(t * 24))
    for _ in range(int(14 * k)): y = r.randint(60, 440); x = r.randint(-40, 260); d.line([x, y, x + int(40 + 60 * k), y], fill=(255, 255, 255, 70))
def white(s):  # silhueta branca do quadro de impacto
    w = Image.new("RGBA", s.size, (255, 255, 255, 255)); w.putalpha(s.getchannel("A")); return w
def eyes_only(s):  # no escuro: só os pontos de luz dos olhos
    px = s.load(); o = Image.new("RGBA", s.size)
    for y in range(80):
        for x in range(140):
            c = px[x, y]
            if c[3] and ((c[0] > 220 and c[1] > 180 and c[2] < 120) or (c[0] > 240 and c[1] > 240 and c[2] > 240)): o.putpixel((x, y), (255, 245, 200, 255))
    return o
def cctv(im, t):  # filtro de câmera de segurança
    g = im.convert("L").convert("RGBA"); g = g.point(lambda v: min(255, int(v * 1.6))); tint = Image.new("RGBA", (CW, CH), (60, 140, 80, 80)); g.alpha_composite(tint); d = ImageDraw.Draw(g); r = random.Random(int(t * 24))
    for y in range(0, CH, 3): d.line([0, y, CW, y], fill=(0, 0, 0, 60))
    for _ in range(300): d.point((r.randrange(CW), r.randrange(CH)), fill=(220, 220, 220, r.randint(30, 120)))
    if int(t * 2) % 2: d.ellipse([16, 18, 26, 28], fill="#ff2020")
    for (x, y, sx, sy) in ((8, 8, 1, 1), (262, 8, -1, 1), (8, 472, 1, -1), (262, 472, -1, -1)): d.line([x, y, x + 18 * sx, y], fill="#e0e0e0", width=2); d.line([x, y, x, y + 18 * sy], fill="#e0e0e0", width=2)
    return g
def static(t, a=255):
    r = random.Random(int(t * 48)); im = Image.new("RGBA", (CW, CH), "#000"); px = im.load()
    for _ in range(9000): v = r.randint(0, 255); px[r.randrange(CW), r.randrange(CH)] = (v, v, v, a)
    return im
ZOOM = None  # (z, cx, cy, shake)
def flick(t, f=9): return (math.sin(t * f * 6.28) + math.sin(t * 23.1)) > -1.3
def mic(d, x, y): d.rectangle([x - 6, y - 1, x + 4, y + 1], fill="#1e1c22"); d.ellipse([x + 3, y - 3, x + 8, y + 3], fill="#c8c8d4")
# ================= CENAS =================
def c1(t):  # 0-5 A AMEAÇA
    global ZOOM
    if t < .35: return static(t)
    if t < 2.6:
        im = Image.new("RGBA", (CW, CH), "#000"); im.alpha_composite(IMG["cove_palco"]); op = int(24 * ee(seg(t, .5, 2.4)))
        if t > 1.5: put(im, AF("x_idle", int(t * 6)), 135, 330, False)
        im.alpha_composite(IMG["cove_cortina_esq"], (5 - op, 0)); im.alpha_composite(IMG["cove_cortina_dir"], (135 + op, 0))
        if t > 1.7: ImageDraw.Draw(im).rectangle([131, 152, 134, 155], fill="#ffe040")  # o olho brilha na fresta
        ZOOM = (5, 135, 200, 0) if t > 1.9 else None
        return cctv(im, t)
    if t < 4.0:
        im = salao(40); put(im, AF("f_olhar", min(3, int((t - 2.6) / .3))), 200, 380)
        im = dark(im, 150); cone(im, 200, a=26); ZOOM = (6, 200, 260, 0) if t > 3.3 else None
        return im
    ZOOM = None; im = static(t, 90); im = dark(im, 170); d = ImageDraw.Draw(im)
    fr = chars.freddy(jaw=6, eyes="glow").crop((25, 0, 115, 80)).resize((90, 80)); fo = chars.foxy(jaw=14, eye="glow").crop((25, 0, 115, 90))
    im.alpha_composite(fr.resize((180, 160), Image.NEAREST), (0, 280)); im.alpha_composite(fo.resize((180, 180), Image.NEAREST), (90, 270))
    TXT.append(("FREDDY", 520, 150, "#c48a52")); TXT.append(("VS", 690, 120, "#ffffff")); TXT.append(("FOXY", 830, 150, "#d84030"))
    return im
def c2(t):  # 5-16 PRIMEIRO ATAQUE
    global ZOOM; ZOOM = None
    if t < 7:
        im = Image.new("RGBA", (CW, CH), "#000"); im.alpha_composite(IMG["cove_palco"]); k = ee(seg(t, 5, 5.8))
        im = dark(im, 80); im.alpha_composite(IMG["cove_cortina_esq"], (5 - 24 - int(80 * k), 0)); im.alpha_composite(IMG["cove_cortina_dir"], (135 + 24 + int(80 * k), 0))
        x = 135 + int(150 * ee(seg(t, 6.0, 7))); y = 330 + int(78 * seg(t, 5.6, 6.2))
        put(im, AF("x_corrida" if t > 5.9 else "x_idle", int(t * 10)), x, y); cone(im, 135, (200, 120, 255), 22, 90)
        if 5.2 < t < 5.8: TXT.append(("!", 360, 160, "#ff3b3b"))
        return im
    if t < 11:  # corrida pelo corredor: câmera acompanha e acelera
        k = seg(t, 7, 11); x = 60 + 600 * k ** 1.6; cam = cl(x - 90, 0, 540); im = corr(cam)
        put(im, AF("x_corrida", int(t * (8 + 14 * k))), x - cam, FY - (3 if int(t * 16) % 2 else 0)); speed(im, t, k)
        for lx in range(40, 810, 120): cone(im, lx - cam, a=20) if -80 < lx - cam < 350 else None
        return dark(im, 60)
    if t < 12:  # corte: Freddy só vira a cabeça
        im = corr(540); put(im, AF("f_olhar", min(3, int((t - 11) / .2)), True), 190); cone(im, 190, a=30); ZOOM = (6, 190, 260, 0) if t > 11.5 else None
        return dark(im, 50)
    cam = 520; im = corr(cam); d = ImageDraw.Draw(im)
    if t < 13: fx = 120 + int(60 * ee(seg(t, 12, 12.8))); put(im, AF("x_investida", min(4, int((t - 12) / .18))), fx, FY); put(im, fl(AF("f_idle", 0)), 200)
    elif t < 13.15:  # quadro de impacto
        im = Image.new("RGBA", (CW, CH), (6, 4, 8, 255)); put(im, white(AF("x_investida", 3)), 180, FY, False); put(im, white(fl(AF("f_atingido", 0))), 205, FY, False); ZOOM = (5, 195, 300, 4); return im
    else:
        k = eo(seg(t, 13.15, 13.8)); put(im, AF("x_investida", 4), 180, FY); put(im, fl(AF("f_atingido", min(3, int((t - 13.15) / .2)))), 205 + int(45 * k))
        mx = 205 + int(30 + 40 * eo(seg(t, 13.2, 14.4))); mic(d, mx - 20, FY - 2 - int(30 * math.sin(math.pi * seg(t, 13.2, 13.7))))
        ZOOM = (5, 210, 300, int(5 * (1 - seg(t, 13.15, 13.8)))) if t < 13.8 else None
    sparks(im, 215, 300, 13.15, t, 60, 3, 110); cone(im, 200, a=26)
    return dark(im, 40)
def c3(t):  # 16-26 FOXY DOMINA
    global ZOOM; ZOOM = None; cam = 520; im = corr(cam); d = ImageDraw.Draw(im); mic(d, 255, FY - 2)
    if t < 18:  # close no gancho e na mandíbula
        put(im, AF("x_mordida", int(t * 5)), 140 + int(20 * seg(t, 16, 17.5))); put(im, fl(AF("f_atingido", 1)), 250); ZOOM = (8 if t < 17 else 6, 125, 272 if t < 17 else 280, 0)
        return dark(im, 40)
    if t < 21:
        fx = 160 + (int(40 * ee(seg(t, 19.6, 20.1))) if t < 20.5 else 40)
        put(im, AF("x_investida" if 19.5 < t < 20.4 else "x_idle", int((t - 19.5) / .18) if 19.5 < t < 20.4 else int(t * 5)), fx)
        put(im, fl(AF("f_atingido", 3 - min(3, int((t - 18) / .4)) if t < 19.6 else 0)), 250 + int(12 * seg(t, 19.8, 20.3)))
        if 19.9 < t < 20.5: sparks(im, 230, 280, 19.95, t, 20, 5, 60); TXT.append(("!", 420, 130, "#ff3b3b", 820))
        return dark(im, 45)
    if t < 23:  # risada do Freddy, luzes piscam
        on = flick(t, 6); put(im, AF("x_idle", 0), 200); put(im, fl(AF("f_risada", int(t * 8))), 250)
        if t < 21.8: ZOOM = (6, 245, 280, 2 if int(t * 24) % 2 else -2)
        if on: cone(im, 200, a=30)
        return dark(im, 40 if on else 190)
    cam = 520 - int(120 * ee(seg(t, 23, 26))); im = corr(cam); on = t < 23.4 or (24.1 < t < 24.25) or (25 < t < 25.1)
    put(im, AF("x_procura", int(t * 6)), 700 - cam); put(im, fl(AF("f_escuro", int(t * 6))), 770 - cam - int(260 * seg(t, 23.5, 26)), FY - 4)
    im = dark(im, 70 if on else 225)
    if not on: put(im, eyes_only(AF("x_idle", 0)), 700 - cam, FY, False)
    return im
def c4(t):  # 26-42 A VIRADA
    global ZOOM; ZOOM = None
    if t < 30:
        im = corr(400); put(im, AF("x_procura", int(t * 5)), 200); im = dark(im, 120); cone(im, 200, a=24)
        if int(t * 3) % 3: TXT.append(("?", 620, 130, "#ffffff", 760 + (30 if int(t) % 2 else -30)))
        if 28.6 < t < 29.6: d = ImageDraw.Draw(im); [d.rectangle([x, 236, x + 2, 238], fill="#cfe4ff") for x in (30, 40)]  # olhos do Freddy do outro lado
        return im
    if t < 36:  # nova investida, câmera acelerando
        k = seg(t, 30, 36); x = 120 + 560 * k ** 1.8; cam = cl(x - 80, 0, 540); im = corr(cam)
        frx = 700 if t < 35.75 else 700 + int(60 * ee(seg(t, 35.75, 36)))
        put(im, fl(AF("f_idle", 0)), frx - cam); put(im, AF("x_corrida", int(t * (8 + 16 * k))), x - cam, FY - (3 if int(t * 18) % 2 else 0)); speed(im, t, .3 + .7 * k)
        for lx in range(40, 810, 120): cone(im, lx - cam, a=18) if -80 < lx - cam < 350 else None
        return dark(im, 70)
    cam = 540; im = corr(cam)
    if t < 39:  # colisão na luminária
        put(im, fl(AF("f_idle", 0)), 255); put(im, AF("x_colisao", min(2, int((t - 36) / .3))), 160 + int(30 * eo(seg(t, 36, 36.4))))
        for s0, sd in ((36.4, 7), (37.1, 8), (37.6, 9), (38.3, 10)): sparks(im, 200, 40, s0, t, 50, sd, 70)
        if t < 36.55: ZOOM = (5, 190, 220, 5)
        on = flick(t, 10) and t < 38.7
        return dark(im, 40 if on else 200)
    im = Image.new("RGBA", (CW, CH), "#000")
    if (40.2 < t < 40.3) or (41.2 < t < 41.27): im = corr(cam); put(im, AF("x_colisao", 2), 190); sparks(im, 200, 40, t - .05, t, 30, 11); im = dark(im, 170)
    return im
def c5(t):  # 42-55 CLÍMAX
    global ZOOM; ZOOM = None; cam = 300
    if t < 46:
        im = Image.new("RGBA", (CW, CH), "#000"); put(im, eyes_only(AF("x_procura", int(t * 4))), 80, FY, False)
        if t > 44: fx = 250 - int(50 * seg(t, 44, 46)); put(im, eyes_only(AF("f_olhar", 3)), fx, FY, False)
        return im
    if t < 49:  # cortes alternados sob luz de emergência
        q = int((t - 46) / .75) % 4; im = corr(cam); put(im, AF("x_idle", int(t * 6)), 90); put(im, fl(AF("f_escuro", int(t * 6))), 210 - int(20 * seg(t, 46, 49)))
        im.alpha_composite(Image.new("RGBA", (CW, CH), (120, 0, 0, 60))); im = dark(im, 120)
        ZOOM = [(8, 60, 300, 0), (8, 200, 255, 0), (6, 150, 390, 0), (6, 150, 260, 0)][q]
        return im
    im = corr(cam); d = ImageDraw.Draw(im)
    if t < 50.6:
        k = seg(t, 49, 50.6); put(im, fl(AF("f_idle", 0)), 190 + int(30 * ee(seg(t, 50.3, 50.6)))); put(im, AF("x_corrida", int(t * 18)), 40 + int(150 * k ** 1.5), FY - (3 if int(t * 18) % 2 else 0)); speed(im, t, k)
        return dark(im, 60)
    if t < 51:
        put(im, AF("f_empurrao", min(3, int((t - 50.6) / .1))), 210); put(im, AF("x_investida", 3), 175 + int(40 * seg(t, 50.6, 51)), FY - int(30 * seg(t, 50.7, 51)))
        ZOOM = (5, 190, 300, 3); return dark(im, 40)
    if t < 51.15: im = Image.new("RGBA", (CW, CH), (255, 255, 255, 255)); return im
    put(im, caido(int(t * 4)), 210, FY + 60, False); put(im, AF("f_empurrao", 3), 150)
    sparks(im, 220, 380, 51.15, t, 80, 13, 130); ZOOM = (5, 190, 320, int(6 * (1 - seg(t, 51.15, 52)))) if t < 52 else None
    return dark(im, 50)
def c6(t):  # 55-60 VENCEDOR + like/inscrever + estática
    global ZOOM; ZOOM = None; cam = 300; im = corr(cam); d = ImageDraw.Draw(im)
    if t < 57.4:
        put(im, caido(int(t * 3)), 220, FY + 60, False); mic(d, 70, FY - 2); put(im, AF("f_risada" if t > 55.8 else "f_atingido", int(t * 8)) if t > 55.8 else AF("f_olhar", 3), 130)
        im.alpha_composite(Image.new("RGBA", (CW, CH), (140, 0, 0, 50))); cone(im, 130, (255, 80, 60), 26)
        if t > 56.6: ZOOM = (8 if t > 57 else 6, 130, 255 if t > 57 else 280, 2 if int(t * 24) % 2 else -2)
        return dark(im, 60)
    if t < 59.5:  # Freddy aperta like e inscrever
        im = dark(salao(135), 120); d = ImageDraw.Draw(im); k = t - 57.4; lk, sb = k > .7, k > 1.5
        bx, sx, by = 55, 212, 272
        d.rectangle([bx - 26, by - 22, bx + 26, by + 22], fill="#2f6bff" if lk else "#1d1a26", outline="#fff", width=2)
        d.rectangle([bx - 12, by - 2, bx - 6, by + 12], fill="#fff"); d.polygon([(bx - 4, by - 2), (bx + 2, by - 14), (bx + 6, by - 12), (bx + 4, by - 4), (bx + 12, by - 4), (bx + 12, by + 12), (bx - 4, by + 12)], fill="#fff")
        d.rectangle([sx - 34, by - 22, sx + 34, by + 22], fill="#5a5a66" if sb else "#ff2a2a", outline="#fff", width=2)
        if sb: sw = int(3 * math.sin(k * 30)); d.ellipse([sx - 8 + sw, by - 12, sx + 8 + sw, by + 8], fill="#ffd84a"); d.rectangle([sx - 10 + sw, by + 4, sx + 10 + sw, by + 8], fill="#ffd84a")
        else: d.polygon([(sx - 10, by - 10), (sx - 10, by + 10), (sx + 10, by)], fill="#fff")
        if k < .7: put(im, fl(AF("f_andar", int(t * 8))), 300 - int(170 * k / .7), FY - 20)
        elif k < 1.1: put(im, fl(AF("f_empurrao", 2 if k < .95 else 3)), 130, FY - 20)
        else: put(im, AF("f_empurrao", 2 if 1.3 < k < 1.6 else 3), 140, FY - 20)
        for px_, ok, t0 in ((bx, lk, .7), (sx, sb, 1.5)): sparks(im, px_, by, t0 + 57.4, t, 16, 21, 50) if ok else None
        return im
    return static(t)
def c0(t):
    global ZOOM
    if t < 1.15:  # GANCHO: Foxy dispara direto na câmera
        im = corr(300); on = flick(t, 7); put(im, AF("x_corrida", int(t * 20)), 135, FY - (3 if int(t * 18) % 2 else 0)); speed(im, t, .8)
        im = dark(im, 50 if on else 170); cone(im, 135, a=30)
        z = 4 if t < .35 else 5 if t < .6 else 6 if t < .85 else 8; ZOOM = None if z == 4 else (z, 135, 290 if z < 8 else 268, 3 if int(t * 24) % 2 else -3)
        return im
    ZOOM = None; return static(t) if t > 1.22 else Image.new("RGBA", (CW, CH), "#ffffff")
SC = [(0, 5, c1), (5, 16, c2), (16, 26, c3), (26, 42, c4), (42, 55, c5), (55, 60, c6)]
HK = 1.3
def pix(t):
    TXT.clear()
    if t < HK: return c0(t)
    t -= HK
    for a, b, f in SC:
        if a <= t < b: return f(t)
WM = Image.new("RGBA", (700, 120)); _d = ImageDraw.Draw(WM); _f = ImageFont.truetype(INTER, 60); _w = _d.textlength("heitorzinxp", font=_f)
_d.text(((700 - _w) / 2 + 3, 33), "heitorzinxp", font=_f, fill=(0, 0, 0, 35)); _d.text(((700 - _w) / 2, 30), "heitorzinxp", font=_f, fill=(255, 255, 255, 55))
VIG = Image.new("RGBA", (CW, CH)); _v = VIG.load()
for yy in range(CH):
    for xx in range(CW): dd = ((xx - 135) / 150) ** 2 + ((yy - 250) / 270) ** 2; _v[xx, yy] = (0, 0, 0, int(min(170, max(0, (dd - .4) * 200))))
def render(t):
    t0 = t; im = pix(t).convert("RGBA"); im.alpha_composite(VIG); im = im.convert("RGB")
    if ZOOM:
        z, cx, cy, sh = ZOOM; w, h = 1080 // z, 1920 // z; x0 = int(cl(cx - w // 2 + sh, 0, CW - w)); y0 = int(cl(cy - h // 2, 0, CH - h))
        big = im.crop((x0, y0, x0 + w, y0 + h)).resize((1080, 1920), Image.NEAREST)
    else: big = im.resize((1080, 1920), Image.NEAREST)
    d = ImageDraw.Draw(big); d.fontmode = "1"
    for it in TXT:
        s, y, size, col = it[:4]; f = ImageFont.truetype(SILK, size); w = d.textlength(s, font=f); x = it[4] if len(it) > 4 else (1080 - w) / 2
        for ox in (-8, 0, 8):
            for oy in (-8, 0, 8): d.text((x + ox, y + oy), s, font=f, fill="#000")
        d.text((x, y), s, font=f, fill=col)
    big.paste(WM, (190, int(120 + 1580 * (.5 - .5 * math.cos(2 * math.pi * t0 / 15)))), WM); return big
if __name__ == "__main__":
    out = os.path.join(H, "fvf_sem_audio.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-tune", "animation",
        "-pix_fmt", "yuv420p", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    keys = []
    for n in range(int(DUR * FPS)):
        t = n / FPS; im = render(t); ff.stdin.write(im.tobytes())
        if n % 48 == 24: keys.append(im.resize((135, 240), Image.NEAREST))
    ff.stdin.close(); ff.wait()
    sh = Image.new("RGB", (135 * 10, 240 * 3))
    for i, k in enumerate(keys[:30]): sh.paste(k, ((i % 10) * 135, (i // 10) * 240))
    sh.save(os.path.join(H, "quadros.png")); print("ok")
