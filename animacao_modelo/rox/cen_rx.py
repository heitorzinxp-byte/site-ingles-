"""Bonnie vs Roxanne — Etapa 2 v2: arena de talentos (540x480, rola) + objetos detalhados."""
import math, random
from PIL import Image, ImageDraw, ImageFilter
CW, CH = 270, 480; INK = "#120818"
def star(d, x, y, r, fill, ol="#3a2a00", w=1):
    P = [(x + (r if i % 2 == 0 else r * .45) * math.sin(i * math.pi / 5), y - (r if i % 2 == 0 else r * .45) * math.cos(i * math.pi / 5)) for i in range(10)]; d.polygon(P, fill=fill, outline=ol, width=w)
def glow(im, draw_fn, blur=4, strength=2):
    G = Image.new("RGBA", im.size); draw_fn(ImageDraw.Draw(G)); B = G.filter(ImageFilter.GaussianBlur(blur))
    for _ in range(strength): im.alpha_composite(B)
    im.alpha_composite(G)
def shade_rect(d, b, base, lo, hi, ol=INK):  # retângulo com luz em cima/esquerda e sombra embaixo/direita
    d.rectangle(b, fill=base, outline=ol); d.line([b[0] + 1, b[1] + 1, b[2] - 1, b[1] + 1], fill=hi); d.line([b[0] + 1, b[1] + 1, b[0] + 1, b[3] - 1], fill=hi)
    d.line([b[0] + 1, b[3] - 1, b[2] - 1, b[3] - 1], fill=lo); d.line([b[2] - 1, b[1] + 1, b[2] - 1, b[3] - 1], fill=lo)
FLOOR = 300; VP = (270, 120)
def arena(W=540, seed=5):
    im = Image.new("RGBA", (W, CH)); d = ImageDraw.Draw(im); r = random.Random(seed)
    for y in range(FLOOR):  # parede gradiente
        k = y / FLOOR; d.line([0, y, W, y], fill=(int(18 + 30 * k), int(8 + 10 * k), int(40 + 46 * k)))
    for x in range(0, W, 30): d.line([x, 54, x, 228], fill=(40, 20, 72)); d.line([x + 1, 54, x + 1, 228], fill=(70, 40, 110))  # painéis acústicos
    for y in range(70, 228, 26): d.line([0, y, W, y], fill=(34, 16, 62))
    # backdrop central: estrela neon gigante + raios
    cx = W // 2
    for k in range(12): a = k * math.pi / 6; d.line([cx, 140, cx + 200 * math.cos(a), 140 + 200 * math.sin(a)], fill=(60, 30, 100), width=3)
    glow(im, lambda g: (star(g, cx, 140, 46, None, "#ff3ad0", 3), star(g, cx, 140, 30, None, "#ffe040", 2)), 5, 3)
    glow(im, lambda g: [star(g, cx - 80 + k * 40, 210, 7, "#ffe040", "#fff6c0") for k in range(5)], 3, 2)
    for x0, c in ((60, "#3ae0ff"), (W - 60, "#3ae0ff")): glow(im, lambda g, x0=x0, c=c: g.line([(x0 - 30, 80), (x0 - 10, 110), (x0 - 30, 140), (x0 - 10, 170), (x0 - 30, 200)], fill=c, width=3), 4, 2)
    # cortinas laterais com dobras + bambinela com franja dourada
    for side in (0, 1):
        x0 = 0 if side == 0 else W - 46
        for i in range(46):
            f = .55 + .45 * math.cos((i / 46) * 6.28 * 2.5); col = (int(120 * f + 30), int(14 * f + 6), int(60 * f + 20))
            d.line([x0 + i, 0, x0 + i + (3 if side else -3) * math.sin(i / 7), FLOOR], fill=col)
    for x in range(0, W, 2):
        f = .6 + .4 * abs(math.sin(x / 18 * math.pi)); h = 34 + 8 * abs(math.sin(x / 36 * math.pi)); d.line([x, 0, x, h], fill=(int(140 * f), int(16 * f), int(70 * f)))
    for x in range(0, W, 36): d.arc([x, 26, x + 36, 50], 0, 180, fill="#f0c040", width=2)
    for x in range(0, W, 4): d.line([x, 38 + 6 * abs(math.sin((x % 36) / 36 * math.pi)), x, 44 + 6 * abs(math.sin((x % 36) / 36 * math.pi))], fill="#d8a020")
    # treliça com refletores
    d.rectangle([0, 50, W, 56], fill="#3a3a48"); [d.line([x, 50, x + 8, 56], fill="#6a6a78") for x in range(0, W, 8)]
    for x in range(70, W, 100):
        d.polygon([(x - 7, 56), (x + 7, 56), (x + 9, 70), (x - 9, 70)], fill="#2a2a34", outline=INK); d.ellipse([x - 7, 66, x + 7, 74], fill="#fff4c0")
    L = Image.new("RGBA", im.size); g = ImageDraw.Draw(L)
    for i, x in enumerate(range(70, W, 100)): g.polygon([(x - 6, 70), (x + 6, 70), (x + 40 - (i % 2) * 80 + 40, CH), (x - 40 - (i % 2) * 80 + 40, CH)], fill=(255, 235, 255, 22))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(3)))
    # arquibancada com plateia
    d.rectangle([46, 228, W - 46, FLOOR], fill="#1a0e2e"); d.line([46, 228, W - 46, 228], fill="#5a3a90", width=2)
    for row, y in enumerate((246, 266, 286)):
        for x in range(50 + row * 5, W - 50, 13):
            c = r.choice([(40, 26, 70), (52, 32, 86), (34, 22, 60)]); d.ellipse([x - 5, y - 10, x + 5, y], fill=c); d.rounded_rectangle([x - 7, y - 1, x + 7, y + 10], 4, fill=c)
            if r.random() < .12: glow(im, lambda g, x=x, y=y: g.line([x + 5, y - 2, x + 8, y - 12], fill=r.choice(["#3ae0ff", "#ff3ad0", "#ffe040"]), width=2), 2, 1)
    d.rectangle([46, 292, W - 46, FLOOR], fill="#2a1848"); [d.line([x, 292, x, FLOOR], fill="#4a2a78") for x in range(50, W - 46, 10)]  # grade
    # piso do palco em perspectiva, brilhante
    for y in range(FLOOR, CH): k = (y - FLOOR) / (CH - FLOOR); d.line([0, y, W, y], fill=(int(30 + 24 * k), int(20 + 12 * k), int(52 + 26 * k)))
    yy, sp = FLOOR + 4, 5
    while yy < CH: d.line([0, yy, W, yy], fill=(70, 46, 110)); yy += sp; sp *= 1.25
    for x in range(-W, 2 * W, 34): d.line([VP[0] + (x - VP[0]) * .25, FLOOR, x, CH], fill=(64, 42, 102))
    R = Image.new("RGBA", im.size); g = ImageDraw.Draw(R)
    g.ellipse([cx - 60, FLOOR + 30, cx + 60, FLOOR + 60], fill=(255, 58, 208, 40)); [g.ellipse([x - 30, FLOOR + 10, x + 30, FLOOR + 26], fill=(58, 224, 255, 30)) for x in (60, W - 60)]
    im.alpha_composite(R.filter(ImageFilter.GaussianBlur(8)))
    d.rectangle([0, FLOOR - 2, W, FLOOR + 2], fill="#5a3a90")  # borda do palco com luzinhas
    glow(im, lambda g: [g.point((x, FLOOR), fill="#ffe8a0") for x in range(4, W, 10)], 2, 2)
    return im
# ================= OBJETOS =================
def finish_arch(im, x, y=440, t=0):
    d = ImageDraw.Draw(im)
    for s in (-1, 1):
        shade_rect(d, [x + s * 42 - 4, y - 124, x + s * 42 + 4, y], "#c8c8d4", "#7a7a88", "#ffffff"); shade_rect(d, [x + s * 42 - 8, y - 4, x + s * 42 + 8, y + 2], "#6a6a78", "#3a3a48", "#a8a8b4")
    d.rectangle([x - 48, y - 134, x + 48, y - 112], fill="#101010", outline=INK)
    for i in range(12):
        for j in range(3): d.rectangle([x - 48 + i * 8, y - 134 + j * 7 + 1, x - 41 + i * 8, y - 128 + j * 7], fill="#ffffff" if (i + j) % 2 else "#18181c")
    glow(im, lambda g: [g.ellipse([x - 46 + k * 12, y - 140, x - 42 + k * 12, y - 136], fill=("#ff3ad0", "#ffe040", "#3ae0ff")[(k + int(t * 8)) % 3]) for k in range(8)], 2, 1)
def finish_line(d, x, y0=FLOOR + 4, y1=CH):
    for y in range(y0, y1, 5):
        w = 3 + (y - y0) // 40
        for k in range(2): d.rectangle([x + k * w, y, x + k * w + w - 1, y + 4], fill="#f4f4f4" if ((y - y0) // 5 + k) % 2 else "#101010")
def start_line(d, x, y0=FLOOR + 4, y1=CH):
    for y in range(y0, y1, 3): d.line([x + (y - y0) // 30, y, x + (y - y0) // 30 + 2, y], fill="#f4f4f4")
def easel_board(im, cx, top, w=72, h=58):
    d = ImageDraw.Draw(im)
    for s in (-1, 1): d.line([cx + s * 20, top + h - 4, cx + s * 32, top + h + 74], fill="#4a2a10", width=5); d.line([cx + s * 20, top + h - 4, cx + s * 32, top + h + 74], fill="#9a6a34", width=3)
    d.line([cx, top + h, cx, top + h + 70], fill="#4a2a10", width=4); d.line([cx, top + h, cx + 8, top + h + 70], fill="#7a4a20", width=2)
    shade_rect(d, [cx - w // 2 - 4, top - 4, cx + w // 2 + 4, top + h + 4], "#a8743a", "#6a4418", "#d8a464")
    d.rectangle([cx - w // 2, top, cx + w // 2, top + h], fill="#f6f6f0"); d.line([cx - w // 2 + 2, top + 2, cx - w // 2 + 20, top + 2], fill="#ffffff")
    for k in range(3): d.line([cx + 20 + k * 3, top + 10 + k * 5, cx + 30, top + 6 + k * 5], fill=(220, 220, 214))  # reflexo
    shade_rect(d, [cx - w // 2 - 6, top + h + 4, cx + w // 2 + 6, top + h + 9], "#8a5a2a", "#5a3412", "#c8945a")  # aparador
    for k, c in enumerate(("#e02040", "#2a8af0", "#30b040")): d.rectangle([cx - 20 + k * 9, top + h + 1, cx - 14 + k * 9, top + h + 4], fill=c, outline=INK)  # pincéis atômicos
def icecream(d, cx, cy, p=1.):  # desenho do BB: sorvete, traço a traço (p 0..1)
    if p > 0: d.polygon([(cx - 11, cy), (cx + 11, cy), (cx, cy + 28)], fill="#f0c070" if p > .2 else None, outline="#a8641e", width=2)
    if p > .25: [d.line([cx - 9 + k * 6, cy + 2, cx - 1 + k * 3, cy + 18], fill="#c8843a") for k in range(3)]; [d.line([cx + 9 - k * 6, cy + 2, cx + 1 - k * 3, cy + 18], fill="#c8843a") for k in range(3)]
    if p > .5: d.chord([cx - 14, cy - 20, cx + 14, cy + 6], 180, 360, fill="#ff8ab8", outline="#c8306a", width=2); [d.ellipse([cx - 14 + k * 7, cy - 3, cx - 7 + k * 7, cy + 3], fill="#ff8ab8", outline="#c8306a") for k in range(4)]
    if p > .7: [d.point((cx - 8 + k * 5, cy - 10 + (k % 2) * 4), fill=("#3ae0ff", "#ffe040", "#30c040")[k % 3]) for k in range(4)]
    if p > .85: d.ellipse([cx - 4, cy - 27, cx + 4, cy - 19], fill="#e02040", outline="#7a0a1a"); d.point((cx - 2, cy - 25), fill="#ffffff"); d.line([cx, cy - 27, cx + 3, cy - 32], fill="#2a6a10")
def buzzer(im, x, y, pressed=False, col=("#7a0818", "#e02040", "#ff8a9a"), lit=False):
    d = ImageDraw.Draw(im)
    d.polygon([(x - 16, y + 4), (x + 16, y + 4), (x + 13, y + 46), (x - 13, y + 46)], fill="#3a2460", outline=INK); d.line([x - 14, y + 6, x - 11, y + 44], fill="#6a4aa0")
    star(d, x, y + 24, 7, "#ffe040", "#8a6a00"); shade_rect(d, [x - 18, y, x + 18, y + 5], "#c8c8d4", "#7a7a88", "#ffffff")
    o = 3 if pressed else 0; d.rectangle([x - 8, y - 4 + o, x + 8, y], fill="#3a3a48")
    d.ellipse([x - 11, y - 10 + o, x + 11, y + 1], fill=col[1], outline=INK); d.arc([x - 9, y - 9 + o, x + 9, y - 1], 190, 260, fill=col[2], width=2)
    if lit: glow(im, lambda g: g.ellipse([x - 13, y - 13 + o, x + 13, y + 3], outline=col[2], width=2), 4, 2)
def vanity(im, x, y, lit=True):
    d = ImageDraw.Draw(im)
    shade_rect(d, [x - 44, y, x + 44, y + 8], "#8a5a30", "#5a3414", "#c8945a")  # tampo
    shade_rect(d, [x - 40, y + 8, x - 14, y + 52], "#7a4a24", "#4a2a10", "#a8743e"); [d.rectangle([x - 36, y + 12 + k * 13, x - 18, y + 22 + k * 13], outline="#4a2a10") for k in range(3)]; [d.point((x - 27, y + 17 + k * 13), fill="#f0d070") for k in range(3)]  # gaveteiro
    d.line([x + 36, y + 8, x + 38, y + 52], fill="#5a3414", width=4)
    d.rounded_rectangle([x - 34, y - 74, x + 34, y], 6, fill="#d8b040", outline="#6a4a00", width=2)  # moldura dourada
    d.rounded_rectangle([x - 28, y - 68, x + 28, y - 6], 4, fill="#8ab0d0"); 
    for k in range(4): d.line([x - 22 + k * 3, y - 62, x - 8 + k * 3, y - 48], fill="#c8e0f4" if k % 2 else "#a8c8e4")
    d.line([x + 6, y - 30, x + 18, y - 18], fill="#d8ecf8", width=2)
    if lit: glow(im, lambda g: [g.ellipse([x + sx - 3, sy - 3, x + sx + 3, sy + 3], fill="#fff4b0") for sx, sy in [(-36, y - 70 + k * 16) for k in range(5)] + [(36, y - 70 + k * 16) for k in range(5)] + [(-20 + k * 13, y - 78) for k in range(4)]], 3, 2)
    for k, c in enumerate(("#e0186a", "#9a40e0", "#2a8af0", "#ff7ab0", "#f0c040")): d.ellipse([x - 4 + k * 6, y - 3, x + 1 + k * 6, y + 1], fill=c, outline=INK)  # paleta de sombras
    d.rectangle([x - 30, y - 8, x - 26, y], fill="#e0186a", outline=INK); d.rectangle([x - 30, y - 10, x - 26, y - 8], fill="#c8c8d4")  # batom
    d.ellipse([x - 22, y - 5, x - 12, y + 1], fill="#f8d8c8", outline=INK); d.rounded_rectangle([x + 30, y - 12, x + 36, y], 2, fill="#a0e0ff", outline=INK)  # pó e frasco
def brush(d, x, y, ang=0, tip="#e0186a", L_=14):
    dx, dy = L_ * math.cos(ang), L_ * math.sin(ang); d.line([x, y, x + dx, y + dy], fill="#3a2010", width=3); d.line([x, y, x + dx, y + dy], fill="#9a6a34", width=1)
    d.line([x - dx * .1, y - dy * .1, x, y], fill="#c8c8d4", width=3); d.ellipse([x - dx * .2 - 2, y - dy * .2 - 2, x - dx * .2 + 2, y - dy * .2 + 2], fill=tip, outline=INK)
def stool(d, x, y):
    for s in (-1, 1): d.line([x + s * 10, y + 2, x + s * 14, y + 36], fill="#7a7a88", width=3); d.line([x + s * 10, y + 2, x + s * 14, y + 36], fill="#d0d0dc", width=1)
    d.line([x - 12, y + 22, x + 12, y + 22], fill="#9a9aa8", width=2); d.ellipse([x - 16, y - 2, x + 16, y + 6], fill="#7a0818"); d.ellipse([x - 16, y - 6, x + 16, y + 3], fill="#d02040", outline=INK); d.arc([x - 12, y - 5, x + 8, y + 1], 190, 300, fill="#ff6a7a", width=2)
def chess_table(im, x, y, fallen=False, tilt=0):
    d = ImageDraw.Draw(im)
    d.rectangle([x - 4, y + 8, x + 4, y + 48], fill="#4a2a10"); d.line([x - 2, y + 8, x - 2, y + 48], fill="#8a5a2a"); d.polygon([(x - 18, y + 50), (x + 18, y + 50), (x + 10, y + 46), (x - 10, y + 46)], fill="#4a2a10")
    d.polygon([(x - 40, y + 2), (x + 40, y + 2), (x + 36, y - 6), (x - 36, y - 6)], fill="#8a5a30", outline=INK); d.rectangle([x - 40, y + 2, x + 40, y + 8], fill="#5a3414", outline=INK)
    if not fallen:  # tabuleiro 8x8 em perspectiva
        for j in range(4):
            for i in range(8):
                w0 = 52 - j * 2; xl = x - w0 / 2 + i * w0 / 8; yb = y - 1 - j * 1.5
                d.polygon([(xl, yb), (xl + w0 / 8, yb), (xl + w0 / 8 - .4, yb - 1.5), (xl - .4, yb - 1.5)], fill="#f0e4cc" if (i + j) % 2 else "#3a2414")
def piece(im, x, y, kind="pawn", white=True, up=True, sc=1):
    col = ("#c8b898", "#f4ead4", "#ffffff") if white else ("#140a08", "#3a2418", "#6a4a34")
    P = Image.new("RGBA", (14, 22)); q = ImageDraw.Draw(P); X, Y = 7, 21
    q.ellipse([X - 5, Y - 4, X + 5, Y], fill=col[1], outline=INK); q.polygon([(X - 3, Y - 3), (X + 3, Y - 3), (X + 2, Y - 11), (X - 2, Y - 11)], fill=col[1], outline=INK); q.line([X - 2, Y - 4, X - 1, Y - 10], fill=col[2])
    if kind == "king": q.ellipse([X - 4, Y - 15, X + 4, Y - 10], fill=col[1], outline=INK); q.line([X, Y - 15, X, Y - 20], fill=col[0], width=2); q.line([X - 2, Y - 18, X + 2, Y - 18], fill=col[0], width=2)
    elif kind == "queen": q.ellipse([X - 4, Y - 15, X + 4, Y - 10], fill=col[1], outline=INK); [q.point((X + k, Y - 16), fill=col[2]) for k in (-3, 0, 3)]
    else: q.ellipse([X - 3, Y - 16, X + 3, Y - 10], fill=col[1], outline=INK); q.point((X - 1, Y - 14), fill=col[2])
    if sc != 1: P = P.resize((14 * sc, 22 * sc), Image.NEAREST)
    if not up: P = P.transpose(Image.FLIP_TOP_BOTTOM)
    im.alpha_composite(P, (int(x - 7 * sc), int(y - 21 * sc if up else y)))
def jump_bar(im, x, yg, h, t=0):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x - 50, yg - 2, x + 50, yg + 14], 4, fill="#2a6ad0", outline="#0a2a6a"); d.line([x - 46, yg + 1, x + 46, yg + 1], fill="#6aa8ff"); [d.line([x + k, yg, x + k, yg + 12], fill="#1a4aa0") for k in range(-40, 41, 16)]
    for s in (-1, 1):
        px = x + s * 40; shade_rect(d, [px - 3, yg - 112, px + 3, yg], "#d8d8e4", "#8a8a98", "#ffffff"); d.polygon([(px - 10, yg + 2), (px + 10, yg + 2), (px + 4, yg - 4), (px - 4, yg - 4)], fill="#5a5a68", outline=INK)
        for k in range(10, 112, 10): d.line([px - 3, yg - k, px + (4 if k % 20 == 0 else 1), yg - k], fill="#3a3a48")
        d.rectangle([px - 5, yg - h - 2, px + 5, yg - h + 2], fill="#f0c020", outline=INK)  # suporte da barra
    for k in range(10): d.line([x - 40 + k * 8, yg - h, x - 32 + k * 8, yg - h], fill="#e02020" if k % 2 else "#ffffff", width=3)
    d.line([x - 40, yg - h + 2, x + 40, yg - h + 2], fill=(0, 0, 0, 90))
def toolkit(d, x, y, open_=False):
    shade_rect(d, [x - 14, y - 12, x + 14, y], "#d02a2a", "#7a0a0a", "#ff6a5a"); d.rectangle([x - 6, y - 16, x + 6, y - 12], outline="#3a3a48", width=2)
    for s in (-1, 1): d.rectangle([x + s * 9 - 2, y - 10, x + s * 9 + 2, y - 7], fill="#c8c8d4", outline=INK)
    if open_:
        d.polygon([(x - 14, y - 12), (x + 14, y - 12), (x + 18, y - 20), (x - 10, y - 20)], fill="#a01818", outline=INK)
        d.line([x - 8, y - 14, x - 2, y - 26], fill="#d8d8e4", width=3); d.ellipse([x - 6, y - 30, x + 2, y - 23], outline="#d8d8e4", width=2); d.line([x + 4, y - 14, x + 9, y - 25], fill="#f0c020", width=2); d.line([x + 9, y - 25, x + 9, y - 28], fill="#c8c8d4", width=2)
def stars_hud(im, n, pop=0):
    d = ImageDraw.Draw(im); d.rounded_rectangle([58, 8, 212, 36], 8, fill=(16, 6, 30, 220), outline="#ffe040", width=2); d.line([66, 11, 204, 11], fill=(255, 255, 255, 60))
    for k in range(5):
        x = 80 + k * 28
        if k < n: glow(im, lambda g, x=x, k=k: star(g, x, 22, 10 + (3 * pop if k == n - 1 else 0), "#ffe040", "#a07000"), 3, 1); star(d, x - 1, 20, 3, "#fff8c0", None)
        else: star(d, x, 22, 10, "#2a1a48", "#5a4a80")
# ---------- botões do final (REGRA fixa) ----------
def gold_btn(im, x, y, t=0, pressed=False):
    d = ImageDraw.Draw(im); w, h = 100, 24; o = 2 if pressed else 0
    d.rounded_rectangle([x - w // 2, y - h // 2 + 3, x + w // 2, y + h // 2 + 3], 6, fill="#5a3a00")
    d.rounded_rectangle([x - w // 2, y - h // 2 + o, x + w // 2, y + h // 2 + o], 6, fill="#e8b818", outline="#6a4400", width=2)
    d.line([x - w // 2 + 5, y - h // 2 + 3 + o, x + w // 2 - 5, y - h // 2 + 3 + o], fill="#fff4a0"); d.line([x - w // 2 + 5, y + h // 2 - 3 + o, x + w // 2 - 5, y + h // 2 - 3 + o], fill="#b07800")
    sx = x - w // 2 + 8 + int((t * 70) % (w - 16)); d.line([sx, y - h // 2 + 3 + o, sx - 6, y + h // 2 - 3 + o], fill="#fffbe0", width=3)
    return (x, y + o)
if __name__ == "__main__":
    A = arena(); finish_arch(A, 470); d = ImageDraw.Draw(A); finish_line(d, 466); start_line(d, 20)
    easel_board(A, 112, 300); icecream(d, 112, 326, 1); buzzer(A, 56, 404); buzzer(A, 168, 404, True, ("#0a3a7a", "#2a8af0", "#9ad0ff"), True)
    vanity(A, 300, 388); brush(d, 330, 383, -.7); stool(d, 300, 438)
    chess_table(A, 392, 410); piece(A, 382, 407, "king"); piece(A, 394, 407, "queen", False); piece(A, 404, 407, "pawn", False); piece(A, 420, 470, "king", False, up=False)
    jump_bar(A, 226, 468, 58); toolkit(d, 28, 470, True); stars_hud(A, 3, 1)
    A.convert("RGB").resize((1080, 960), Image.NEAREST).save("cen_prev.png"); print("ok")
