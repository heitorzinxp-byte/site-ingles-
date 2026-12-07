"""Bonnie vs Roxanne — Etapa 2: cenário (arena 540x480, rola) + objetos dos desafios."""
import math, random
from PIL import Image, ImageDraw
CW, CH = 270, 480
def star(d, x, y, r, fill, ol="#3a2a00"):
    P = [(x + (r if i % 2 == 0 else r * .45) * math.sin(i * math.pi / 5), y - (r if i % 2 == 0 else r * .45) * math.cos(i * math.pi / 5)) for i in range(10)]; d.polygon(P, fill=fill, outline=ol)
def arena(W=540):
    im = Image.new("RGBA", (W, CH), "#120a22"); d = ImageDraw.Draw(im); r = random.Random(5)
    for y in range(0, 300):  # parede: gradiente roxo escuro
        c = (int(26 + y * .08), int(12 + y * .04), int(48 + y * .12)); d.line([0, y, W, y], fill=c)
    for x in range(0, W, 90):  # painéis de neon
        d.rectangle([x + 10, 60, x + 80, 250], outline="#3a2068", width=2)
        d.line([x + 14, 64, x + 76, 64], fill=("#ff3ad0", "#3ae0ff", "#b06aff")[x // 90 % 3], width=2)
    for x in range(20, W, 60): d.ellipse([x - 3, 22, x + 3, 28], fill="#ffe8a0"); d.line([x, 0, x, 22], fill="#2a1a44")  # lâmpadas
    for i, x in enumerate(range(0, W, 24)): d.polygon([(x, 36), (x + 24, 36), (x + 12, 48)], fill=("#ff3ad0", "#3ae0ff", "#ffe040", "#b06aff")[i % 4])  # bandeirolas
    d.rectangle([W // 2 - 70, 90, W // 2 + 70, 140], fill="#1a0c30", outline="#ff3ad0", width=3)  # letreiro TALENT com estrelas
    for k in range(5): star(d, W // 2 - 48 + k * 24, 115, 9, "#ffe040")
    d.rectangle([0, 250, W, 300], fill="#2a1648"); d.line([0, 250, W, 250], fill="#6a3ab0", width=2)  # rodapé/arquibancada
    for x in range(6, W, 14): d.ellipse([x, 262 + r.randint(0, 6), x + 10, 274 + r.randint(0, 6)], fill=r.choice(["#3a2468", "#4a2a78", "#2e1a58"]))  # plateia
    for y in range(300, CH, 12):  # piso xadrez em perspectiva simples
        for x in range(0, W, 18): d.rectangle([x + (y // 12 % 2) * 9, y, x + 9 + (y // 12 % 2) * 9, y + 12], fill="#2a1e3e")
    for y in range(300, CH): 
        if y % 12 == 0: d.line([0, y, W, y], fill="#3a2a56")
    G = Image.new("RGBA", im.size); g = ImageDraw.Draw(G)
    for x in range(0, W, 120): g.polygon([(x + 50, 0), (x + 64, 0), (x + 100, CH), (x + 14, CH)], fill=(255, 230, 255, 16))  # fachos de luz
    im.alpha_composite(G)
    return im
# ---------- objetos ----------
def finish_line(d, x, y0=300, y1=470):
    for y in range(y0, y1, 6):
        for k in range(2): d.rectangle([x + k * 5, y + (k * 3), x + k * 5 + 4, y + k * 3 + 3], fill="#ffffff" if (y // 6 + k) % 2 else "#101010")
def finish_arch(d, x, y=440):
    for s in (-1, 1): d.rectangle([x + s * 40 - 3, y - 120, x + s * 40 + 3, y], fill="#c8c8d4", outline="#3a3a48")
    d.rectangle([x - 44, y - 130, x + 44, y - 112], fill="#ffffff", outline="#101010")
    for i in range(11): 
        for j in range(2): d.rectangle([x - 44 + i * 8, y - 130 + j * 9, x - 37 + i * 8, y - 122 + j * 9], fill="#101010" if (i + j) % 2 else "#ffffff")
def easel_board(d, cx, top, w=70, h=60):
    for s in (-1, 1): d.line([cx + s * 22, top + h, cx + s * 30, top + h + 70], fill="#6a3a18", width=4)
    d.rectangle([cx - w // 2 - 3, top - 3, cx + w // 2 + 3, top + h + 3], fill="#8a5a2a"); d.rectangle([cx - w // 2, top, cx + w // 2, top + h], fill="#f4f4ec")
def icecream(d, cx, cy, p=1.):  # desenho do BB: sorvete (traço a traço via p)
    if p > 0: d.polygon([(cx - 10, cy), (cx + 10, cy), (cx, cy + 26)], outline="#c87a2a", width=2)
    if p > .3: [d.line([cx - 8 + k * 5, cy + 2, cx - 2 + k * 3, cy + 14], fill="#c87a2a") for k in range(3)]
    if p > .5: d.ellipse([cx - 12, cy - 18, cx + 12, cy + 2], outline="#ff6aa8", width=2)
    if p > .8: d.ellipse([cx - 3, cy - 24, cx + 3, cy - 18], fill="#e02040")
def buzzer(d, x, y, pressed=False, col="#e02040"):
    d.rectangle([x - 12, y, x + 12, y + 40], fill="#3a2a58", outline="#140a22"); d.rectangle([x - 12, y, x + 12, y + 4], fill="#6a4a98")
    d.ellipse([x - 9, y - (2 if pressed else 7), x + 9, y + 3], fill=col, outline="#140a22"); d.point((x - 3, y - (1 if pressed else 5)), fill="#ffffff")
def vanity(d, x, y):  # espelho de camarim com lâmpadas + mesinha
    d.rectangle([x - 30, y - 70, x + 30, y], fill="#5a3a20", outline="#2a1608"); d.rectangle([x - 24, y - 64, x + 24, y - 6], fill="#a8c8e0")
    d.line([x - 18, y - 58, x - 8, y - 48], fill="#e0f0ff", width=2); d.line([x + 6, y - 40, x + 14, y - 32], fill="#e0f0ff")
    for k in range(5): d.ellipse([x - 32 + k * 15, y - 76, x - 26 + k * 15, y - 70], fill="#fff0a0", outline="#a08020")
    d.rectangle([x - 40, y, x + 40, y + 6], fill="#6a4426"); [d.line([x + s * 34, y + 6, x + s * 34, y + 50], fill="#4a2a14", width=3) for s in (-1, 1)]
    for k, c in enumerate(("#e0186a", "#9a40e0", "#2a8af0", "#ff7ab0")): d.rectangle([x - 30 + k * 7, y - 4, x - 26 + k * 7, y], fill=c)  # paleta
def brush(d, x, y, ang=0, tip="#e0186a"):
    dx, dy = 12 * math.cos(ang), 12 * math.sin(ang); d.line([x, y, x + dx, y + dy], fill="#8a5a2a", width=2); d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=tip)
def stool(d, x, y):
    d.ellipse([x - 14, y - 4, x + 14, y + 4], fill="#d02040", outline="#4a0810"); [d.line([x + s * 10, y + 2, x + s * 13, y + 34], fill="#c8c8d4", width=2) for s in (-1, 1)]
def chess_table(d, x, y, fallen=False):
    d.rectangle([x - 34, y, x + 34, y + 5], fill="#6a4426"); d.rectangle([x - 4, y + 5, x + 4, y + 46], fill="#4a2a14"); d.rectangle([x - 16, y + 44, x + 16, y + 48], fill="#4a2a14")
    if not fallen:
        for i in range(8): d.rectangle([x - 24 + i * 6, y - 4, x - 18 + i * 6, y], fill="#f0e8d8" if i % 2 else "#2a1a10")
def piece(d, x, y, kind="pawn", col="#f0e8d8", up=True):
    P = Image.new("RGBA", (12, 20)); q = ImageDraw.Draw(P); ol = "#140a0a"; X, Y = 6, 19
    q.rectangle([X - 4, Y - 3, X + 4, Y], fill=col, outline=ol); q.rectangle([X - 2, Y - 10, X + 2, Y - 3], fill=col, outline=ol)
    if kind == "king": q.line([X, Y - 10, X, Y - 17], fill=col, width=2); q.line([X - 3, Y - 14, X + 3, Y - 14], fill=col, width=2); q.point((X, Y - 18), fill=ol)
    else: q.ellipse([X - 3, Y - 15, X + 3, Y - 9], fill=col, outline=ol)
    if not up: P = P.transpose(Image.FLIP_TOP_BOTTOM)
    d._image.alpha_composite(P, (int(x - 6), int(y - 19 if up else y)))
def jump_bar(d, x, y_ground, h):  # barra de salto; h = altura da barra
    for s in (-1, 1): d.rectangle([x + s * 34 - 2, y_ground - 110, x + s * 34 + 2, y_ground], fill="#c8c8d4", outline="#3a3a48"); [d.line([x + s * 34 - 3, y_ground - k, x + s * 34 + 3, y_ground - k], fill="#3a3a48") for k in range(10, 110, 10)]
    for k in range(10): d.line([x - 34 + k * 7, y_ground - h, x - 27 + k * 7, y_ground - h], fill="#ff3a3a" if k % 2 else "#ffffff", width=3)
    d.rectangle([x - 46, y_ground + 2, x + 46, y_ground + 12], fill="#2a6ad0", outline="#0a2a6a")  # colchão
def toolkit(d, x, y, open_=False):
    d.rectangle([x - 12, y - 10, x + 12, y], fill="#d02a2a", outline="#4a0808"); d.rectangle([x - 5, y - 14, x + 5, y - 10], outline="#4a0808")
    if open_: d.line([x - 8, y - 12, x - 2, y - 22], fill="#c8c8d4", width=3); d.ellipse([x - 5, y - 26, x + 1, y - 20], outline="#c8c8d4", width=2); d.line([x + 4, y - 12, x + 8, y - 22], fill="#e8c020", width=2)
def stars_hud(im, n, glow=0):  # 5 estrelas de prêmio no topo (n ganhas pela Roxanne)
    d = ImageDraw.Draw(im); d.rounded_rectangle([60, 8, 210, 34], 6, fill=(16, 8, 30, 210), outline="#ffe040")
    for k in range(5): star(d, 80 + k * 28, 21, 9 + (2 if k == n - 1 and glow else 0), "#ffe040" if k < n else "#3a2a58", "#a08020" if k < n else "#5a4a78")
# ---------- botões do final (REGRA fixa) ----------
def btn(d, x, y, w, h, base, txt_icon, pressed=False):
    o = 2 if pressed else 0; d.rounded_rectangle([x - w // 2, y - h // 2 + 3, x + w // 2, y + h // 2 + 3], 4, fill="#000000")
    d.rounded_rectangle([x - w // 2, y - h // 2 + o, x + w // 2, y + h // 2 + o], 4, fill=base, outline="#000000"); txt_icon(d, x, y + o)
def gold_btn(d, x, y, t=0):  # botãozinho de OURO pixelado com o nome do canal
    w, h = 96, 22; d.rounded_rectangle([x - w // 2, y - h // 2 + 3, x + w // 2, y + h // 2 + 3], 5, fill="#5a3a00")
    d.rounded_rectangle([x - w // 2, y - h // 2, x + w // 2, y + h // 2], 5, fill="#e8b818", outline="#6a4400", width=2); d.line([x - w // 2 + 4, y - h // 2 + 3, x + w // 2 - 4, y - h // 2 + 3], fill="#fff4a0")
    sx = x - w // 2 + 6 + int((t * 60) % (w - 12)); d.line([sx, y - h // 2 + 2, sx - 6, y + h // 2 - 2], fill="#fffbe0", width=2)  # brilho correndo
    return (x, y)
if __name__ == "__main__":
    A = arena(); d = ImageDraw.Draw(A)
    finish_arch(d, 470); finish_line(d, 470, 330, 470); easel_board(d, 120, 300); icecream(d, 120, 320, 1); buzzer(d, 60, 400); buzzer(d, 180, 400, True, "#2a8af0")
    vanity(d, 300, 380); brush(d, 330, 376, -.6); stool(d, 300, 430); chess_table(d, 390, 400); piece(d, 380, 396, "king"); piece(d, 396, 396, "pawn", "#2a1a10"); piece(d, 410, 470, "king", "#2a1a10", up=False)
    jump_bar(d, 230, 470, 60); toolkit(d, 30, 470, True); stars_hud(A, 3, 1)
    A.convert("RGB").resize((1080, 960), Image.NEAREST).save("cen_prev.png"); print("ok")
