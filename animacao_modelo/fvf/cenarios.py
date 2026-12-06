"""FvF Etapa 2: cenários em camadas (270x480 por tela, ampliados 4x). salao (540), corredor (810), pirate_cove (270, cortinas separadas)."""
import os, random
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "cen"); os.makedirs(O, exist_ok=True)
FL = 352; r = random.Random(5)
C = dict(ceil="#0a0808", wall="#2a221c", wall2="#332a22", band1="#e8e2d6", band2="#151214", tile1="#1a1716", tile2="#3e3a36", trim="#4a3a2c",
         pur="#3a1e52", pur2="#24123a", pur3="#55307a", star="#e8c84a", tab="#7a7470", tab2="#4e4a46", hat="#7a2a3a", dark="#060505")
def RGBA(w): return Image.new("RGBA", (w, 480), (0, 0, 0, 0))
def piso(d, w):
    for y in range(FL, 480, 12):
        for x in range(0, w, 12): d.rectangle([x, y, x + 11, y + 11], fill=C["tile2"] if ((x + y) // 12) % 2 else C["tile1"])
    for _ in range(w // 20): x, y = r.randrange(w), r.randrange(FL + 4, 480); d.line([x, y, x + r.randint(-9, 9), y + r.randint(2, 6)], fill="#0c0a0a")
def parede(d, w):
    d.rectangle([0, 0, w, 60], fill=C["ceil"]); d.rectangle([0, 60, w, FL], fill=C["wall"])
    for x in range(0, w, 9): d.line([x, 60, x, 270], fill=C["wall2"])
    for x in range(0, w, 8):  # faixa xadrez preta e branca (FNaF1)
        for k in range(3): d.rectangle([x + (4 if k % 2 else 0), 270 + k * 4, x + (4 if k % 2 else 0) + 3, 273 + k * 4], fill=C["band1"]); d.rectangle([x + (0 if k % 2 else 4), 270 + k * 4, x + (0 if k % 2 else 4) + 3, 273 + k * 4], fill=C["band2"])
    d.rectangle([0, 282, w, FL], fill="#1e1814")
def cartaz(d, x, y, cor):  # cartaz "Celebrate" só com desenhos (3 rostos)
    d.rectangle([x, y, x + 44, y + 58], fill="#d8cfbf", outline="#0a0808"); d.rectangle([x + 3, y + 3, x + 41, y + 12], fill=cor)
    for i, c in enumerate(("#8a5226", "#6a6ad0", "#e0c040")): cx = x + 8 + i * 14; d.ellipse([cx - 6, y + 20, cx + 6, y + 34], fill=c, outline="#0a0808"); d.point([(cx - 2, y + 26), (cx + 2, y + 26)], fill="#000")
    for _ in range(6): d.point((x + r.randint(2, 42), y + r.randint(38, 56)), fill="#8a8070")
def luminaria(d, x, cor="#cfe0ff"): d.line([x, 0, x, 30], fill="#2a2a30"); d.rectangle([x - 14, 30, x + 14, 35], fill="#3a3a42"); d.rectangle([x - 12, 35, x + 12, 37], fill=cor)
def mesa(d, x, y):
    d.rectangle([x - 34, y - 4, x + 34, y + 10], fill=C["tab"], outline=C["dark"]); d.rectangle([x - 34, y + 6, x + 34, y + 10], fill=C["tab2"])
    for k in range(-30, 31, 6): d.rectangle([x + k, y + 10, x + k + 2, y + 13], fill=C["tab2"])
    d.rectangle([x - 28, y + 14, x - 26, y + 34], fill=C["dark"]); d.rectangle([x + 26, y + 14, x + 28, y + 34], fill=C["dark"])
    for k in (-18, 4, 20): d.polygon([(x + k - 4, y - 4), (x + k, y - 16), (x + k + 4, y - 4)], fill=r.choice([C["hat"], "#2a4a7a", "#7a6a24"]))
# ---- SALÃO (540): fundo, mesas, frente ----
f = RGBA(540); d = ImageDraw.Draw(f); parede(d, 540); piso(d, 540)
d.rectangle([380, 120, 540, 282], fill="#14100e"); d.rectangle([386, 210, 540, 282], fill="#3a2a1c")  # palco ao fundo (vazio)
for x in range(390, 540, 12): d.rectangle([x, 120, x + 10, 210], fill="#3a1418"); d.line([x + 3, 120, x + 3, 210], fill="#5a2028")
for x, y, c in ((30, 130, "#b02a2a"), (150, 140, "#2a5ab0"), (260, 128, "#b09a2a")): cartaz(d, x, y, c)
for x in (60, 200, 340, 480): luminaria(d, x)
f.save(os.path.join(O, "salao_fundo.png"))
m = RGBA(540); d = ImageDraw.Draw(m)
for x in (70, 210, 350, 490): mesa(d, x, 330)
m.save(os.path.join(O, "salao_mesas.png"))
fr = RGBA(540 * 2); d = ImageDraw.Draw(fr)
for x in range(0, 1080, 260): d.rectangle([x, 0, x + 22, 480], fill=C["dark"]); d.rectangle([x + 18, 0, x + 22, 480], fill="#1a1414")  # pilares em 1º plano
fr.save(os.path.join(O, "salao_frente.png"))
# ---- CORREDOR OESTE (810) ----
c = RGBA(810); d = ImageDraw.Draw(c); parede(d, 810); piso(d, 810)
for x in (90, 330, 600): cartaz(d, x, 150, r.choice(["#b02a2a", "#2a5ab0"]))
for x in (220, 470, 720): d.rectangle([x, 160, x + 40, 282], fill="#0a0808"); d.rectangle([x + 3, 163, x + 37, 282], fill="#141010"); d.rectangle([x + 30, 222, x + 33, 226], fill="#5a5048")  # portas
for x in range(40, 810, 120): luminaria(d, x, "#ffd84a")
for x in (160, 540): d.rectangle([x, 80, x + 16, 88], fill="#5a0c0c"); d.rectangle([x + 2, 82, x + 14, 86], fill="#ff2a2a")  # luz de emergência
for x in range(0, 810, 2): d.point((x, 60 + (x * 7) % 3), fill="#1c1a1e")  # canos no teto
d.line([0, 70, 810, 70], fill="#3a3a40", width=4); d.line([0, 76, 810, 76], fill="#2a2a30", width=2)
c.save(os.path.join(O, "corredor.png"))
# ---- PIRATE COVE (270): palco + cortinas separadas (esq/dir) ----
p = Image.new("RGBA", (270, 480), C["ceil"]); d = ImageDraw.Draw(p); parede(d, 270); piso(d, 270)
d.rectangle([20, 100, 250, 300], fill="#0a0608"); d.rectangle([10, 296, 260, 316], fill="#3a2414"); d.rectangle([10, 312, 260, 316], fill="#24160c")
d.rectangle([92, 250, 178, 290], fill="#d8cfbf", outline="#000"); d.line([100, 258, 170, 282], fill="#b02a2a", width=4); d.line([170, 258, 100, 282], fill="#b02a2a", width=4)  # placa "fora de serviço" (X)
p.save(os.path.join(O, "cove_palco.png"))
for lado in ("esq", "dir"):
    cu = Image.new("RGBA", (130, 480)); d = ImageDraw.Draw(cu)
    for x in range(0, 130, 10):
        d.rectangle([x, 96, x + 9, 300], fill=C["pur"]); d.rectangle([x + 6, 96, x + 9, 300], fill=C["pur2"]); d.line([x + 2, 96, x + 2, 300], fill=C["pur3"])
    for _ in range(12): sx, sy = r.randint(6, 120), r.randint(110, 290); d.polygon([(sx, sy - 4), (sx + 1, sy - 1), (sx + 4, sy), (sx + 1, sy + 1), (sx, sy + 4), (sx - 1, sy + 1), (sx - 4, sy), (sx - 1, sy - 1)], fill=C["star"])
    d.rectangle([0, 92, 130, 100], fill=C["pur2"])
    (cu if lado == "esq" else cu.transpose(Image.FLIP_LEFT_RIGHT)).save(os.path.join(O, f"cove_cortina_{lado}.png"))
# ---- prévia ----
pv = Image.new("RGB", (270 * 4, 480), "#000"); s = Image.new("RGBA", (270, 480), "#000")
s.alpha_composite(Image.open(os.path.join(O, "cove_palco.png"))); s.alpha_composite(Image.open(os.path.join(O, "cove_cortina_esq.png")), (5, 0)); s.alpha_composite(Image.open(os.path.join(O, "cove_cortina_dir.png")), (135, 0)); pv.paste(s.convert("RGB"), (0, 0))
s = Image.new("RGBA", (270, 480)); s.alpha_composite(Image.open(os.path.join(O, "cove_palco.png"))); s.alpha_composite(Image.open(os.path.join(O, "cove_cortina_esq.png")), (-60, 0)); s.alpha_composite(Image.open(os.path.join(O, "cove_cortina_dir.png")), (200, 0)); pv.paste(s.convert("RGB"), (270, 0))
pv.paste(Image.open(os.path.join(O, "corredor.png")).crop((180, 0, 450, 480)).convert("RGB"), (540, 0))
s = Image.open(os.path.join(O, "salao_fundo.png")).crop((260, 0, 530, 480)); s.alpha_composite(Image.open(os.path.join(O, "salao_mesas.png")).crop((260, 0, 530, 480))); pv.paste(s.convert("RGB"), (810, 0))
pv.resize((pv.width * 2, pv.height * 2), Image.NEAREST).save(os.path.join(H, "previa_cenarios.png")); print("ok")
