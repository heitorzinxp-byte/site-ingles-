"""SvBB Etapa 2: Fazbear's Fright em pixel art: corredor (810), sala do plano (270), quadro (3 versões) e objetos."""
import os, random
from PIL import Image, ImageDraw
import chars3
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "cen"); os.makedirs(O, exist_ok=True); r = random.Random(8); FL = 352
C = dict(ceil="#080a06", w1="#1e2414", w2="#262e18", w3="#151a0e", fl1="#14160e", fl2="#2a2c1e", dark="#050604", pipe="#3a3e30")
def RGBA(w): return Image.new("RGBA", (w, 480), (0, 0, 0, 0))
def base(d, w):
    d.rectangle([0, 0, w, 66], fill=C["ceil"]); d.rectangle([0, 66, w, FL], fill=C["w1"])
    for x in range(0, w, 24): d.rectangle([x, 66, x + 11, FL], fill=C["w2"])  # painéis
    for _ in range(w // 3): d.point((r.randrange(w), r.randrange(70, FL)), fill=C["w3"])  # mofo
    d.rectangle([0, 300, w, FL], fill="#121608"); d.line([0, 300, w, 300], fill="#3a4020", width=2)
    for y in range(FL, 480, 10):
        for x in range(0, w, 20): d.rectangle([x + (10 if (y // 10) % 2 else 0), y, x + 18 + (10 if (y // 10) % 2 else 0), y + 8], fill=C["fl2"])
    d.rectangle([0, FL, w, FL + 2], fill=C["dark"])
    d.line([0, 74, w, 74], fill=C["pipe"], width=4); d.line([0, 82, w, 82], fill="#24281c", width=2)
    for x in range(0, w, 3): d.point((x, 86 + int(3 * ((x * 13) % 7) / 7)), fill="#1a1d12")  # cabos pendurados
def desenho(d, x, y, kind):  # desenhos infantis colados na parede
    d.rectangle([x, y, x + 30, y + 38], fill="#cfc8b0", outline="#000"); d.polygon([(x + 30, y + 38), (x + 22, y + 38), (x + 30, y + 30)], fill=C["w1"])
    c = ["#8a5226", "#6a6ad0", "#e0c040", "#c84030"][kind]; d.ellipse([x + 8, y + 8, x + 22, y + 22], fill=c, outline="#222"); d.point([(x + 12, y + 13), (x + 18, y + 13)], fill="#000"); d.line([x + 15, y + 22, x + 15, y + 32], fill="#222"); d.line([x + 9, y + 26, x + 21, y + 26], fill="#222")
def lamp(d, x): d.line([x, 0, x, 40], fill="#2a2a22"); d.polygon([(x - 10, 40), (x + 10, 40), (x + 14, 48), (x - 14, 48)], fill="#3a3a30"); d.rectangle([x - 8, 48, x + 8, 50], fill="#e8d890")
def vent(d, x, y): d.rectangle([x, y, x + 46, y + 30], fill="#0a0c08", outline="#4a4e40", width=2); [d.line([x + 4, y + 6 + k * 6, x + 42, y + 6 + k * 6], fill="#4a4e40") for k in range(4)]
def caixa(d, x, y, s=26): d.rectangle([x, y - s, x + s, y], fill="#5a4020", outline="#1a1008"); d.line([x, y - s, x + s, y], fill="#3a2a14"); d.line([x + s, y - s, x, y], fill="#3a2a14")
# ---- corredor ----
im = RGBA(810); d = ImageDraw.Draw(im); base(d, 810)
for i, x in enumerate((40, 150, 380, 520, 700)): desenho(d, x, 150 + (i % 2) * 14, i % 4)
for x in (260, 620): vent(d, x, 250)
for x in range(60, 810, 150): lamp(d, x)
for x in (200, 560): d.rectangle([x, 150, x + 50, 300], fill="#060604"); d.rectangle([x + 4, 154, x + 46, 300], fill="#0e100a")  # portas escuras
im.save(os.path.join(O, "corredor.png"))
fr = RGBA(810); d = ImageDraw.Draw(fr)
for x in (90, 470): caixa(d, x, 430, 34); caixa(d, x + 30, 430, 26)
fr.save(os.path.join(O, "frente.png"))
# ---- sala do plano (quadro) ----
im = RGBA(270); d = ImageDraw.Draw(im); base(d, 270); lamp(d, 135); vent(d, 20, 250); caixa(d, 210, FL + 30, 30)
d.rectangle([40, 120, 230, 260], fill="#3a2a18"); d.rectangle([46, 126, 224, 254], fill="#1e3a28"); d.rectangle([60, 260, 66, 330], fill="#3a2a18"); d.rectangle([204, 260, 210, 330], fill="#3a2a18")
im.save(os.path.join(O, "sala.png"))
def quadro(kind):  # desenho sobre o quadro (178x128 a partir de 46,126)
    q = Image.new("RGBA", (178, 128)); d = ImageDraw.Draw(q); g = "#e8e8d8"
    if kind == "plano":
        sp = chars3.spring().crop((40, 0, 100, 70)); sp = sp.resize((60, 70)); w = Image.new("RGBA", sp.size, g); w.putalpha(sp.getchannel("A").point(lambda v: 255 if v else 0))
        q.alpha_composite(w, (59, 20)); d.rectangle([62, 23, 116, 87], fill=(0, 0, 0, 0)); q.alpha_composite(w, (59, 20))
        d.line([60, 22, 120, 92], fill="#e83a3a", width=5); d.line([120, 22, 60, 92], fill="#e83a3a", width=5)  # X vermelho
        for (x, y) in ((22, 100), (150, 100)): d.ellipse([x - 7, y - 14, x + 7, y], outline=g, width=2); d.line([x, y, x, y + 14], fill=g, width=2)  # bonequinhos BB/JJ
        d.line([30, 98, 56, 70], fill="#f0d040", width=2); d.polygon([(56, 70), (48, 72), (54, 78)], fill="#f0d040"); d.line([146, 98, 124, 70], fill="#f0d040", width=2); d.polygon([(124, 70), (132, 72), (126, 78)], fill="#f0d040")
        for k in range(6): d.text((8 + k * 3, 8), "", fill=g)
        d.arc([10, 8, 40, 30], 0, 300, fill=g); d.arc([140, 6, 170, 32], 90, 400, fill=g)  # rabiscos de estratégia
    elif kind == "bandeira":
        d.line([70, 20, 70, 110], fill="#c8a060", width=3); d.polygon([(72, 22), (130, 30), (120, 46), (134, 60), (72, 56)], fill="#ffffff", outline="#888")
    else:  # Springtrap dormindo + Zzz + dedo na boca (silêncio)
        d.arc([50, 40, 110, 100], 200, 340, fill=g, width=3); d.ellipse([56, 40, 104, 92], outline=g, width=2); d.line([62, 24, 66, 44], fill=g, width=3); d.line([92, 22, 86, 44], fill=g, width=3)
        for s in (-1, 1): d.arc([80 + s * 10 - 6, 58, 80 + s * 10 + 6, 66], 0, 180, fill=g, width=2)  # olhos fechados
        for k, (x, y, z) in enumerate(((118, 46, 10), (132, 30, 14), (148, 12, 18))): d.line([x, y, x + z, y], fill="#6ab0ff", width=2); d.line([x + z, y, x, y + z], fill="#6ab0ff", width=2); d.line([x, y + z, x + z, y + z], fill="#6ab0ff", width=2)
        d.ellipse([10, 70, 34, 94], outline=g, width=2); d.line([22, 60, 22, 92], fill="#e83a3a", width=3)  # "shh"
    q.save(os.path.join(O, f"quadro_{kind}.png"))
for k in ("plano", "bandeira", "dormindo"): quadro(k)
# ---- objetos ----
def obj(name, w, h, fn): o = Image.new("RGBA", (w, h)); fn(ImageDraw.Draw(o)); o.save(os.path.join(O, name + ".png"))
obj("caixa_som", 40, 50, lambda d: (d.rectangle([2, 4, 38, 48], fill="#1a1a1e", outline="#000"), d.ellipse([8, 20, 32, 44], fill="#2a2a30", outline="#5a5a64", width=2), d.ellipse([16, 28, 24, 36], fill="#0a0a0c"), d.ellipse([14, 8, 26, 16], fill="#3a3a42"), d.rectangle([30, 6, 34, 9], fill="#40e040")))
obj("placa_x", 60, 20, lambda d: (d.rectangle([0, 6, 59, 19], fill="#a07a48", outline="#3a2a14"), d.line([20, 8, 40, 18], fill="#e83a3a", width=3), d.line([40, 8, 20, 18], fill="#e83a3a", width=3)))
cut = chars3.spring(); px = cut.load()
for y in range(200):
    for x in range(140):
        c = px[x, y]
        if c[3]: l = (c[0] + c[1] + c[2]) // 3; px[x, y] = (min(255, 80 + l), min(255, 60 + l * 4 // 5), 30 + l // 2, 255)
ImageDraw.Draw(cut).rectangle([66, 188, 74, 196], fill="#6a4a20"); cut.save(os.path.join(O, "recorte.png"))
obj("rede", 120, 60, lambda d: ([d.line([x, 0, x + 10, 60], fill="#c8b890") for x in range(0, 120, 10)], [d.line([0, y, 120, y], fill="#c8b890") for y in range(0, 60, 10)]))
# ---- prévia ----
pv = Image.new("RGB", (270 * 3, 480)); s = Image.open(os.path.join(O, "sala.png")); s.alpha_composite(Image.open(os.path.join(O, "quadro_plano.png")), (46, 126))
s.alpha_composite(chars3.kid("bb", "point", "grin", "shine"), (40, 400 - 188)); s.alpha_composite(chars3.kid("jj", "hold", "smile", "wide", sign=False), (140, 400 - 188)); pv.paste(s.convert("RGB"), (0, 0))
s = Image.open(os.path.join(O, "corredor.png")).crop((200, 0, 470, 480)); s.alpha_composite(chars3.spring(step=1), (100, 400 - 188)); s.alpha_composite(Image.open(os.path.join(O, "caixa_som.png")), (30, 360)); s.alpha_composite(Image.open(os.path.join(O, "placa_x.png")), (190, 400)); s.alpha_composite(Image.open(os.path.join(O, "frente.png")).crop((200, 0, 470, 480)))
pv.paste(s.convert("RGB"), (270, 0))
s = Image.open(os.path.join(O, "sala.png")); s.alpha_composite(Image.open(os.path.join(O, "quadro_dormindo.png")), (46, 126)); s.alpha_composite(Image.open(os.path.join(O, "recorte.png")), (130, 400 - 188)); pv.paste(s.convert("RGB"), (540, 0))
pv.resize((pv.width * 2, 960), Image.NEAREST).save(os.path.join(H, "previa_cen.png")); print("ok")
