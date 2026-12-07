"""Funtime Freddy perdeu Bon-Bon — Etapa 2: cenários (palco 270x480, corredor e depósito 540x480) + props."""
import math, random, os, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
H = 480
def glow(im, fn, r=6, a=1.):
    L = Image.new("RGBA", im.size); fn(ImageDraw.Draw(L)); g = L.filter(ImageFilter.GaussianBlur(r))
    if a != 1: g.putalpha(g.getchannel("A").point(lambda v: int(v * a)))
    im.alpha_composite(g); im.alpha_composite(L)
def beam(im, x, col, t, w=70, y1=430, a=60):
    L = Image.new("RGBA", im.size); d = ImageDraw.Draw(L); sw = 10 * math.sin(t * .7 + x)
    d.polygon([(x - 6, 0), (x + 6, 0), (x + sw + w, y1), (x + sw - w, y1)], fill=col + (a,)); d.ellipse([x + sw - w, y1 - 14, x + sw + w, y1 + 14], fill=col + (a + 30,))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(5)))
    d = ImageDraw.Draw(im); r = random.Random(int(x))
    for i in range(10): k = (r.random() + t * .05 * (1 + i % 3)) % 1; yy = 40 + k * (y1 - 60); xx = x + (yy / y1) * (sw + r.uniform(-w, w) * .8); d.point((xx, yy), fill=col + (200,))
def bulbs(d, x0, x1, y, t, n, cols=("#ffd84a", "#ff5ab0", "#5ad0ff"), sp=1):
    for i in range(n):
        x = x0 + (x1 - x0) * i / max(1, n - 1); on = (int(t * 4 * sp) + i) % 3 != 0; c = cols[i % len(cols)]
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=c if on else "#3a2a3a", outline="#1a1018")
        if on: d.point((x - 1, y - 1), fill="#ffffff")
# ---------- PALCO (Funtime Auditorium) ----------
STAGE_Y = 380
def stage(t=0, lights=1.):
    im = Image.new("RGBA", (270, H), "#140a1c"); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 270, STAGE_Y], fill="#1e1030")
    for i in range(6):  # painéis geométricos
        for j in range(5):
            x, y = 30 + i * 42, 70 + j * 52; c = ("#5a2a7a", "#2a4a8a", "#7a2a5a")[(i + j) % 3]
            d.polygon([(x, y - 20), (x + 18, y), (x, y + 20), (x - 18, y)], fill=c, outline="#0e0616")
            if (i * 3 + j + int(t * 2)) % 7 == 0: d.polygon([(x, y - 12), (x + 10, y), (x, y + 12), (x - 10, y)], fill="#ff8ad8")
    for k, (x, y, w) in enumerate(((60, 40, 50), (160, 40, 50), (112, 300, 46))):  # letreiros sem palavras
        on = (int(t * 3) + k) % 4 != 0; d.rounded_rectangle([x - w // 2, y - 10, x + w // 2, y + 10], 4, fill="#2a0a2a", outline="#ff5ab0" if on else "#5a2a4a", width=2)
        for i in range(5): d.ellipse([x - w // 2 + 6 + i * (w - 12) // 4 - 2, y - 2, x - w // 2 + 6 + i * (w - 12) // 4 + 2, y + 2], fill=("#ffd84a" if on else "#4a3a2a"))
    for y in (18, 100, 340): bulbs(d, 26, 244, y, t + y, 16, sp=1 + (y % 3) * .3)
    for s in (-1, 1):  # cortinas vermelhas abertas
        x0 = 0 if s < 0 else 228
        for i in range(6): xx = x0 + i * 7; d.rectangle([xx, 0, xx + 7, STAGE_Y + 10], fill="#9a1020" if i % 2 else "#c82030"); d.line([xx + 2, 0, xx + 2, STAGE_Y + 10], fill="#e85060")
        d.polygon([(x0 + (42 if s < 0 else 0), STAGE_Y + 10), (x0 + (42 if s < 0 else 0), 180), (x0 + (60 if s < 0 else -18), STAGE_Y + 10)], fill="#b01828")
        d.ellipse([x0 + (30 if s < 0 else 0), 230, x0 + (48 if s < 0 else 12), 242], fill="#e8c020")
    d.rectangle([0, 0, 270, 12], fill="#8a0a18"); [d.chord([x, 4, x + 30, 24], 0, 180, fill="#b01020") for x in range(-10, 270, 30)]
    d.rectangle([0, STAGE_Y, 270, STAGE_Y + 22], fill="#c87ab8"); d.rectangle([0, STAGE_Y + 22, 270, STAGE_Y + 30], fill="#5a2a5a"); d.line([0, STAGE_Y, 270, STAGE_Y], fill="#ffd0f0", width=2)
    for x in range(-20, 290, 24): d.line([x, STAGE_Y + 2, x + 14, STAGE_Y + 21], fill="#b068a8")
    bulbs(d, 6, 264, STAGE_Y + 26, t, 22, ("#ffd84a", "#ffffff"))
    for y in range(STAGE_Y + 30, H, 14):
        for x in range(0, 270, 14): d.rectangle([x, y, x + 13, y + 13], fill="#2a1a2e" if ((x + y) // 14) % 2 else "#120a16")
    if lights:
        for x, c in ((60, (255, 90, 200)), (135, (255, 220, 90)), (210, (90, 180, 255))): beam(im, x, c, t, a=int(55 * lights))
        L = Image.new("RGBA", im.size); g = ImageDraw.Draw(L)  # reflexos no piso
        for x, c in ((60, (255, 90, 200)), (135, (255, 220, 90)), (210, (90, 180, 255))): g.ellipse([x - 50, STAGE_Y + 2, x + 50, STAGE_Y + 20], fill=c + (int(70 * lights),))
        im.alpha_composite(L.filter(ImageFilter.GaussianBlur(4)))
    return im
def speaker(im, x, y, s=1.):  # alto-falante de chão (base em y)
    d = ImageDraw.Draw(im); w, h = int(26 * s), int(40 * s)
    d.rectangle([x - w, y - h, x + w, y], fill="#1a161e", outline="#000"); d.line([x - w + 2, y - h + 2, x - w + 2, y - 2], fill="#3a3640")
    for cy, r in ((y - h * .7, 9 * s), (y - h * .28, 14 * s)): d.ellipse([x - r, cy - r, x + r, cy + r], fill="#0a080c", outline="#4a4650", width=2); d.ellipse([x - r / 3, cy - r / 3, x + r / 3, cy + r / 3], fill="#5a5660")
def crate(im, x, y, w=30, h=26, icon="star", col=("#5a3410", "#b07a3a", "#e0b070"), rot=0):  # caixa (base no centro x, y)
    L = Image.new("RGBA", (w + 4, h + 4)); d = ImageDraw.Draw(L)
    d.rectangle([1, 1, w + 1, h + 1], fill=col[0]); d.rectangle([2, 2, w, h - 1], fill=col[1]); d.line([2, 2, w, 2], fill=col[2]); d.line([2, h // 2, w, h // 2], fill=col[0]); d.line([2, 2, w, h], fill=col[0]); d.line([2, h, w, 2], fill=col[0])
    cx, cy = w // 2 + 1, h // 2 + 1; d.rectangle([cx - 7, cy - 6, cx + 7, cy + 6], fill="#f4ead0", outline=col[0])
    if icon == "star": d.polygon([(cx + 5 * math.sin(i * math.pi / 5) * (1 if i % 2 == 0 else .45), cy - 5 * math.cos(i * math.pi / 5) * (1 if i % 2 == 0 else .45)) for i in range(10)], fill="#e0a020")
    elif icon == "heart": d.ellipse([cx - 5, cy - 4, cx, cy + 1], fill="#e02a5a"); d.ellipse([cx, cy - 4, cx + 5, cy + 1], fill="#e02a5a"); d.polygon([(cx - 5, cy - 1), (cx + 5, cy - 1), (cx, cy + 5)], fill="#e02a5a")
    elif icon == "note": d.ellipse([cx - 4, cy + 1, cx, cy + 4], fill="#2a2a6a"); d.line([cx, cy - 5, cx, cy + 3], fill="#2a2a6a"); d.line([cx, cy - 5, cx + 4, cy - 3], fill="#2a2a6a")
    else: d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], outline="#2a6a2a", width=2)
    if rot: L = L.rotate(rot, resample=Image.NEAREST, expand=True)
    im.alpha_composite(L, (int(x - L.width / 2), int(y - L.height)))
def toycar(im, x, y, t=0, lever=0, moving=False):  # carrinho vermelho (base y, centro x), 60x34
    d = ImageDraw.Draw(im); b = int(math.sin(t * 30)) if moving else 0
    d.rounded_rectangle([x - 30, y - 24 + b, x + 30, y - 8 + b], 6, fill="#8a0a10"); d.rounded_rectangle([x - 29, y - 24 + b, x + 27, y - 11 + b], 6, fill="#e02028"); d.line([x - 24, y - 21 + b, x + 10, y - 21 + b], fill="#ff8a8a", width=2)
    d.polygon([(x + 18, y - 24 + b), (x + 30, y - 16 + b), (x + 18, y - 16 + b)], fill="#ffd84a")
    d.line([x - 6, y - 24 + b, x - 6 + 8 * lever, y - 36 + b], fill="#5a5a64", width=3); d.ellipse([x - 9 + 8 * lever, y - 40 + b, x - 3 + 8 * lever, y - 34 + b], fill="#ffd84a", outline="#7a5a00")
    for wx in (x - 18, x + 18):
        d.ellipse([wx - 8, y - 16, wx + 8, y], fill="#141018"); d.ellipse([wx - 3, y - 11, wx + 3, y - 5], fill="#c0c0c8"); a = t * 20 if moving else 0
        d.line([wx, y - 8, wx + 6 * math.cos(a), y - 8 + 6 * math.sin(a)], fill="#5a5a64", width=2)
# ---------- CORREDOR DOS BASTIDORES ----------
COR_Y = 400
def corridor(t=0):
    W = 540; im = Image.new("RGBA", (W, H), "#1a1a22"); d = ImageDraw.Draw(im)
    for x in range(0, W, 36):  # placas metálicas
        for y in range(40, COR_Y, 60): d.rectangle([x, y, x + 35, y + 59], fill="#3a3c48" if (x // 36 + y // 60) % 2 else "#34363f", outline="#1a1a22"); [d.point(p, fill="#7a7c88") for p in ((x + 3, y + 3), (x + 32, y + 3), (x + 3, y + 56), (x + 32, y + 56))]
    d.rectangle([0, 0, W, 40], fill="#101014")
    for i, (y, c) in enumerate(((10, "#c83030"), (20, "#3070d0"), (30, "#e0b020"))):  # tubos no teto
        d.rectangle([0, y - 4, W, y + 4], fill=c); d.line([0, y - 3, W, y - 3], fill="#ffffff"); [d.rectangle([x, y - 6, x + 4, y + 6], fill="#2a2a30") for x in range(20 + i * 30, W, 90)]
    d.rectangle([140, 184, 310, 196], fill="#40a060"); d.line([140, 186, 310, 186], fill="#a0ffc0"); [d.rectangle([x - 3, 40, x + 3, 186], fill="#4a4a54") for x in (160, 290)]; [d.rectangle([x - 6, 182, x + 6, 198], fill="#2a2a30") for x in (160, 290)]  # tubo baixo
    for x in range(40, W - 60, 100):  # suportes de fios
        d.rectangle([x, 150, x + 30, 156], fill="#5a5a64"); [d.arc([x - 4 + k * 4, 140 + k * 3, x + 34 - k * 4, 176 + k * 3], 0, 180, fill=c, width=2) for k, c in enumerate(("#d04040", "#40a0d0", "#e0c040"))]
    for i, x in enumerate(range(70, W, 110)):  # lâmpadas
        c = ("#ffd84a", "#ff4a3a")[i % 2]; on = (int(t * 5) + i * 3) % 11 != 0
        d.rectangle([x - 2, 40, x + 2, 50], fill="#2a2a30"); glow(im, lambda g, x=x, c=c, on=on: g.ellipse([x - 5, 50, x + 5, 60], fill=c if on else "#3a3030"), 8 if on else 1)
        if on: L = Image.new("RGBA", im.size); ImageDraw.Draw(L).polygon([(x - 4, 58), (x + 4, 58), (x + 40, COR_Y), (x - 40, COR_Y)], fill=(255, 220, 140, 26)); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(im)
    d.rectangle([470, 150, 540, COR_Y], fill="#0a1a2a"); L = Image.new("RGBA", im.size); ImageDraw.Draw(L).polygon([(486, 150), (540, 150), (540, COR_Y), (420, COR_Y + 20)], fill=(90, 170, 255, 60)); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(8)))
    d.polygon([(470, 150), (500, 160), (500, COR_Y + 4), (470, COR_Y)], fill="#5a5e6a", outline="#1a1a22"); d.ellipse([491, 270, 497, 276], fill="#c0c0c8")  # porta entreaberta
    for x0 in (230,):  # cortina roxa
        for i in range(5): d.rectangle([x0 + i * 6, 96, x0 + i * 6 + 6, COR_Y], fill="#5a2a8a" if i % 2 else "#7a3aaa")
    for y in range(COR_Y, H, 16):
        for x in range(0, W, 16): d.rectangle([x, y, x + 15, y + 15], fill="#e8e4dc" if ((x + y) // 16) % 2 else "#141216")
    d.line([0, COR_Y, W, COR_Y], fill="#000", width=2)
    for x, y, ic in ((90, COR_Y, "note"), (90, COR_Y - 26, "star"), (360, COR_Y, "heart"), (388, COR_Y, "gear"), (374, COR_Y - 26, "star")): crate(im, x, y, icon=ic, col=("#2a3a5a", "#4a6a9a", "#8aaad0") if ic == "gear" else ("#5a3410", "#b07a3a", "#e0b070"))
    d.rectangle([300, COR_Y - 30, 340, COR_Y - 26], fill="#6a6a74"); d.rectangle([302, COR_Y - 26, 338, COR_Y - 8], outline="#6a6a74", width=2); [d.ellipse([x - 4, COR_Y - 8, x + 4, COR_Y], fill="#141418") for x in (306, 334)]  # carrinho de transporte
    return im
# ---------- DEPÓSITO DE ADEREÇOS ----------
DEP_Y = 410
def storage(t=0):
    W = 540; im = Image.new("RGBA", (W, H), "#1a1236"); d = ImageDraw.Draw(im)
    for x in range(0, W, 30): d.rectangle([x, 0, x + 29, DEP_Y], fill="#2a1a4a" if (x // 30) % 2 else "#1e1a44")
    d.rectangle([0, 0, W, 28], fill="#0e0a1e")
    for i, x in enumerate(range(30, W, 60)): on = (int(t * 2) + i) % 9 != 0; glow(im, lambda g, x=x, on=on: g.ellipse([x - 9, 18, x + 9, 30], fill="#fff0c0" if on else "#4a4040"), 7 if on else 1)
    d = ImageDraw.Draw(im); r = random.Random(5)
    for sx in (20, 150, 290, 420):  # prateleiras altas
        for sy in (110, 200, 290, 380): d.rectangle([sx, sy, sx + 110, sy + 6], fill="#6a6a78", outline="#2a2a34")
        d.rectangle([sx, 60, sx + 4, DEP_Y], fill="#4a4a58"); d.rectangle([sx + 106, 60, sx + 110, DEP_Y], fill="#4a4a58")
        for sy in (110, 200, 290, 380):
            x = sx + 8
            while x < sx + 96:
                k = r.randint(0, 5); 
                if k == 0: crate(im, x + 12, sy, 24, 20, r.choice(["star", "heart", "note", "gear"])); x += 28
                elif k == 1: d.ellipse([x, sy - 22, x + 18, sy - 2], fill="#f0e8d8", outline="#5a4a3a"); d.ellipse([x + 4, sy - 16, x + 7, sy - 12], fill="#000"); d.ellipse([x + 11, sy - 16, x + 14, sy - 12], fill="#000"); d.arc([x + 4, sy - 12, x + 14, sy - 5], 20, 160, fill="#c02040"); x += 22
                elif k == 2: d.rectangle([x, sy - 16, x + 22, sy], fill="#c03030", outline="#5a1010"); d.ellipse([x, sy - 20, x + 22, sy - 12], fill="#f0e0c0", outline="#5a1010"); x += 26
                elif k == 3: d.polygon([(x, sy), (x + 4, sy - 20), (x + 8, sy)], fill="#e0b020"); d.ellipse([x - 2, sy - 26, x + 10, sy - 18], fill="#e0b020"); x += 14
                elif k == 4: c = r.choice(["#e04a8a", "#4a8ae0", "#e0c040"]); d.polygon([(x, sy), (x + 6, sy - 10), (x + 14, sy - 6), (x + 16, sy)], fill=c); x += 20
                else: gx, gy = x + 9, sy - 10; a = t * 3; [d.line([gx, gy, gx + 9 * math.cos(a + q), gy + 9 * math.sin(a + q)], fill="#a0a0b0", width=3) for q in (0, 1.57, 3.14, 4.71)]; d.ellipse([gx - 6, gy - 6, gx + 6, gy + 6], fill="#8a8a9a", outline="#2a2a34"); d.ellipse([gx - 2, gy - 2, gx + 2, gy + 2], fill="#2a2a34"); x += 22
    d.polygon([(250, DEP_Y), (262, DEP_Y - 40), (274, DEP_Y)], fill="#e8c040", outline="#5a4a00"); d.chord([470, DEP_Y - 50, 520, DEP_Y], 90, 270, fill="#e8e0a0")  # peças de cenário
    for y in range(DEP_Y, H, 14):
        for x in range(0, W, 14):
            d.rectangle([x, y, x + 13, y + 13], fill="#3a3a48", outline="#22222c")
            if random.Random(x * 131 + y * 17 + int(t * 3)).random() < .08: glow(im, lambda g, x=x, y=y: g.rectangle([x + 4, y + 4, x + 9, y + 9], fill="#5ad0ff"), 3); d = ImageDraw.Draw(im)
    d.line([0, DEP_Y, W, DEP_Y], fill="#000", width=2)
    return im
if __name__ == "__main__":
    from chars_ff import freddy, bonbon
    A = stage(1.3); speaker(A, 30, STAGE_Y + 4); speaker(A, 240, STAGE_Y + 4); crate(A, 200, STAGE_Y, 22, 18)
    f = freddy("empty", "mic", "on", -3, 6, brow=2); A.alpha_composite(f, (135 - 100, STAGE_Y - 225))
    B = corridor(1.0); b = bonbon("run", step=1); B.alpha_composite(b, (120, COR_Y - 62))
    C = storage(1.0); toycar(C, 270, DEP_Y, 1.0, 1, True); C.alpha_composite(bonbon("idle"), (258, DEP_Y - 80))
    S = Image.new("RGBA", (270 + 540 + 540 + 20, H), "#000"); S.alpha_composite(A, (0, 0)); S.alpha_composite(B, (280, 0)); S.alpha_composite(C, (830, 0))
    S.convert("RGB").resize((S.width * 2, H * 2), Image.NEAREST).save("cen.png"); print("ok")
