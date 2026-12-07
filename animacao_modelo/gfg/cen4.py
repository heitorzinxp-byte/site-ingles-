"""Etapa 2: escritório FNaF1 (panorama 540), portas, corredores (câmeras), palco."""
import os, random
from PIL import Image, ImageDraw
import chars4 as C
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "cen"); r = random.Random(5); FL = 400
def grime(d, box, n, cols):
    for _ in range(n): d.point((r.randint(box[0], box[2]), r.randint(box[1], box[3])), fill=r.choice(cols))
def tiles(d, x0, x1, y0, y1, s=14):
    for y in range(y0, y1, s):
        for x in range(x0, x1, s): d.rectangle([x, y, x + s - 1, y + s - 1], fill="#141418" if ((x - x0) // s + (y - y0) // s) % 2 else "#d8d4c8")
def poster(d, x, y, w, h, kind):
    d.rectangle([x, y, x + w, y + h], fill="#e8e0c8", outline="#3a3020"); d.rectangle([x + 3, y + 3, x + w - 3, y + 10], fill="#c83a2a")
    cols = {"f": "#7a4a20", "b": "#4a3a8a", "c": "#d8c030"}
    for i, k in enumerate(kind): cx = x + 8 + i * (w - 16) // max(1, len(kind) - 1) if len(kind) > 1 else x + w // 2; d.ellipse([cx - 5, y + 16, cx + 5, y + 26], fill=cols[k]); d.rectangle([cx - 4, y + 26, cx + 4, y + h - 6], fill=cols[k])
# ---------- escritório (panorama 540x480) ----------
W = 540; im = Image.new("RGBA", (W, 480)); d = ImageDraw.Draw(im)
d.rectangle([0, 0, W, 90], fill="#0e0e12"); d.rectangle([0, 90, W, FL], fill="#2a2e34")
for x in range(0, W, 18): d.line([x, 90, x, FL], fill="#24282e")
for y, c in ((14, "#3a3a42"), (30, "#2e3a2e")): d.rectangle([0, y, W, y + 7], fill=c); d.line([0, y + 1, W, y + 1], fill="#5a5a66"); [d.rectangle([x, y - 1, x + 3, y + 8], fill="#1e1e24") for x in range(20, W, 70)]  # canos
for x0 in range(10, W, 90):  # fios pendurados
    for k in range(40): x = x0 + k * 2; d.point((x, 44 + int(18 * (1 - ((k - 20) / 20) ** 2))), fill=r.choice(["#1a1a20", "#5a2018", "#1a2a5a"]))
for vx in (110, 420): d.rectangle([vx, 54, vx + 40, 72], fill="#1a1a1e", outline="#4a4a50"); [d.line([vx + 3, y, vx + 37, y], fill="#3a3a40") for y in range(57, 71, 3)]  # dutos
d.rectangle([0, 84, W, 90], fill="#3a3e46"); d.line([0, 84, W, 84], fill="#5a5e66")
lx = 270; d.line([lx, 37, lx, 66], fill="#1a1a1e", width=2); d.polygon([(lx - 14, 76), (lx + 14, 76), (lx + 7, 66), (lx - 7, 66)], fill="#2a2a30"); d.ellipse([lx - 5, 72, lx + 5, 80], fill="#fff6c0")
L_ = Image.new("RGBA", (W, 480)); ImageDraw.Draw(L_).polygon([(lx - 12, 78), (lx + 12, 78), (lx + 120, FL), (lx - 120, FL)], fill=(255, 236, 170, 22)); im.alpha_composite(L_)
d.rectangle([0, 230, W, 300], fill="#1e2a40"); tiles(d, 0, W, 300, 330, 10); d.rectangle([0, 330, W, FL], fill="#3a2e28")  # faixa xadrez
grime(d, (0, 90, W, FL), 1400, ["#1a1c20", "#3a3e44", "#2e2216"])
d.rectangle([0, FL, W, 480], fill="#3a3a40"); tiles(d, 0, W, FL, 480, 16); grime(d, (0, FL, W, 480), 500, ["#0a0a0c", "#6a6a60"])
for xd in (40, 410):  # vãos das portas (corredor escuro)
    d.rectangle([xd, 150, xd + 90, FL], fill="#030304"); d.rectangle([xd - 6, 144, xd + 96, 150], fill="#4a4e56"); d.rectangle([xd - 6, 150, xd, FL], fill="#4a4e56"); d.rectangle([xd + 90, 150, xd + 96, FL], fill="#4a4e56")
    for y in range(152, FL, 8): d.line([xd - 5, y, xd - 1, y], fill="#2a2e34"); d.line([xd + 91, y, xd + 95, y], fill="#2a2e34")
for bx in (16, 514):  # botões porta (vermelho) e luz (branco)
    d.rectangle([bx - 8, 220, bx + 8, 270], fill="#5a5a60", outline="#1a1a1e"); d.ellipse([bx - 5, 226, bx + 5, 236], fill="#c81818"); d.ellipse([bx - 5, 252, bx + 5, 262], fill="#d8d8d0")
poster(d, 200, 120, 70, 60, "fbc"); poster(d, 300, 112, 40, 70, "f")
for i in range(9): x, y = 150 + r.randint(0, 220), 190 + r.randint(0, 30); d.rectangle([x, y, x + 10, y + 13], fill=r.choice(["#e8e0c8", "#c8d8e8", "#f0d0d0"])); d.line([x + 2, y + 4, x + 8, y + 4], fill="#8a8a80")  # desenhos de criança
# mesa, monitores, ventilador
d.rectangle([150, 330, 390, 346], fill="#5a5048"); d.rectangle([150, 346, 390, 352], fill="#2a2420"); d.rectangle([160, 352, 170, FL + 20], fill="#2a2420"); d.rectangle([370, 352, 380, FL + 20], fill="#2a2420")
for mx, mw in ((176, 54), (240, 46), (300, 50)): d.rectangle([mx, 290, mx + mw, 330], fill="#3a3a3e", outline="#101012"); d.rectangle([mx + 4, 294, mx + mw - 4, 324], fill="#0c1a14"); d.line([mx + 6, 300, mx + mw - 10, 300], fill="#2a6a3a")
fx = 350; d.line([fx, 300, fx, 330], fill="#1a1a1e", width=3); d.ellipse([fx - 18, 272, fx + 18, 308], outline="#4a4a50", width=2); d.ellipse([fx - 4, 286, fx + 4, 294], fill="#1a1a1e")
d.ellipse([fx - 16, 274, fx + 16, 306], outline="#2a2a30"); d.rectangle([fx - 10, 326, fx + 10, 332], fill="#2a2a30")
d.rectangle([196, 320, 214, 330], fill="#c8c0a8"); d.ellipse([228, 318, 238, 330], fill="#e8e8e0")  # papel, copo
im.save(os.path.join(O, "escritorio.png"))
# porta de aço (desce)
p = Image.new("RGBA", (90, 250)); dp = ImageDraw.Draw(p); dp.rectangle([0, 0, 89, 249], fill="#4a4e54")
for y in range(0, 250, 14): dp.line([0, y, 89, y], fill="#2a2e32", width=2); dp.line([0, y + 2, 89, y + 2], fill="#6a6e74")
for x in (8, 81): [dp.ellipse([x - 2, y + 5, x + 2, y + 9], fill="#8a8e94") for y in range(0, 250, 14)]
dp.rectangle([0, 238, 89, 249], fill="#e8c020"); [dp.polygon([(x, 238), (x + 8, 238), (x + 2, 249), (x - 6, 249)], fill="#141414") for x in range(0, 96, 16)]
p.save(os.path.join(O, "porta.png"))
# ---------- corredores (câmeras 2A oeste e 4A leste) ----------
def corredor(lado):
    c = Image.new("RGBA", (270, 480), "#000"); d = ImageDraw.Draw(c)
    vp = (135, 200); d.polygon([(0, 0), (270, 0), (170, 150), (100, 150)], fill="#101014"); d.polygon([(0, 480), (270, 480), (170, 250), (100, 250)], fill="#22222a")
    for k in range(12): y = 250 + int(230 * (k / 12) ** 1.6); d.line([0, y, 270, y], fill="#14141a")
    d.polygon([(0, 0), (100, 150), (100, 250), (0, 480)], fill="#2a2e3a" if lado == "o" else "#2e2a26"); d.polygon([(270, 0), (170, 150), (170, 250), (270, 480)], fill="#262a34" if lado == "o" else "#2a2622")
    d.rectangle([100, 150, 170, 250], fill="#050507")
    for i in range(6): x, y = 10 + i * 12, 200 + i * 6; d.rectangle([x, y, x + 9, y + 14], fill=r.choice(["#e8e0c8", "#c8d8e8"]))
    if lado == "o": poster(d, 180, 170, 30, 46, "b")
    else: poster(d, 190, 180, 30, 40, "c"); d.polygon([(178, 240), (200, 230), (200, 300), (178, 330)], fill="#3a3632")  # porta da cozinha
    grime(d, (0, 0, 270, 480), 900, ["#0a0a0c", "#3a3a44"]); return c
corredor("o").save(os.path.join(O, "corredor_oeste.png")); corredor("l").save(os.path.join(O, "corredor_leste.png"))
# ---------- palco (show stage) ----------
c = Image.new("RGBA", (270, 480), "#08060a"); d = ImageDraw.Draw(c)
d.rectangle([0, 0, 270, 300], fill="#1a0e1e"); [d.point((r.randrange(270), r.randrange(300)), fill="#e8e0a0") for _ in range(60)]  # estrelas
for x in range(0, 270, 30): d.rectangle([x, 0, x + 14, 290], fill="#5a1020")  # cortina
d.rectangle([0, 300, 270, 340], fill="#3a2a20"); d.rectangle([0, 300, 270, 306], fill="#6a4a30"); tiles(d, 0, 270, 340, 480, 18)
for x in (30, 70, 200, 240): d.line([x, 80, x - 6, 100], fill="#e8e8e8")
c.alpha_composite(C.classic("bonnie"), (10, 300 - 188 + 10)); c.alpha_composite(C.classic("chica"), (120, 300 - 188 + 10))
c.save(os.path.join(O, "palco.png"))
# ---------- prévia ----------
pv = Image.new("RGBA", (540 + 270 * 3, 480), "#000"); e = im.copy()
e.alpha_composite(p.crop((0, 0, 90, 250)), (410, 150)); e.alpha_composite(C.gfreddy(), (230, FL - 188 + 10)); e.alpha_composite(C.gregory(arms="watch"), (190, FL - 188 + 14))
lw = Image.new("RGBA", (90, 250)); ImageDraw.Draw(lw).polygon([(45, 0), (90, 250), (0, 250)], fill=(255, 240, 200, 70)); e.alpha_composite(lw, (40, 150)); e.alpha_composite(C.classic("bonnie", eyes="glow").crop((0, 0, 140, 200)), (15, 150 + 50))
pv.alpha_composite(e, (0, 0))
for i, (n, ch) in enumerate((("corredor_oeste", C.classic("bonnie", step=1, arm=1)), ("corredor_leste", C.classic("chica", step=1, arm=1)), ("palco", None))):
    s = Image.open(os.path.join(O, n + ".png")).convert("RGBA")
    if ch: s.alpha_composite(ch.resize((98, 140), Image.NEAREST), (86, 260))
    if n != "palco":
        g = s.convert("L").convert("RGBA"); g.alpha_composite(Image.new("RGBA", s.size, (40, 120, 60, 70))); s = g
    pv.alpha_composite(s, (540 + i * 270, 0))
pv.convert("RGB").resize((pv.width * 2 // 2 * 2, 960), Image.NEAREST).save(os.path.join(H, "previa_cen.png")); print("ok")
