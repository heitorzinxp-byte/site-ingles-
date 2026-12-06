import os, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); SPR = os.path.join(B, "etapa2", "sprites"); SAL = os.path.join(B, "etapa3", "cenarios", "salao")
PF = lambda s: ImageFont.truetype(os.path.join(B, "..", "voz", "Silk-Bold.ttf"), s)
def sp(c, a, i, flip=False):
    im = Image.open(os.path.join(SPR, c, a, f"f{i:02d}.png")).convert("RGBA"); return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
# fundo: salão 270x480 -> 4x
bg = Image.new("RGBA", (270, 480), "#0b0910")
for n, f in (("fundo", .5), ("meio", 1), ("mesas", 1)): bg.alpha_composite(Image.open(os.path.join(SAL, n + ".png")).convert("RGBA").crop((int(135 * f), 0, int(135 * f) + 270, 480)))
bg = bg.resize((1080, 1920), Image.NEAREST)
ov = Image.new("RGBA", (1080, 1920)); d = ImageDraw.Draw(ov)
d.rectangle([0, 0, 1080, 1920], fill=(0, 0, 0, 150))
d.polygon([(0, 0), (600, 0), (480, 1920), (0, 1920)], fill=(110, 60, 170, 70))   # lado da Puppet: roxo
d.polygon([(600, 0), (1080, 0), (1080, 1920), (480, 1920)], fill=(224, 182, 72, 55))  # lado do GF: dourado
bg.alpha_composite(ov); d = ImageDraw.Draw(bg)
r = random.Random(4)
for _ in range(9):  # "IT'S ME" escondido no fundo (curiosidade)
    pass
def hero(s, k, glow):
    s = s.resize((s.width * k, s.height * k), Image.NEAREST); a = s.getchannel("A")
    g = Image.new("RGBA", s.size, glow); g.putalpha(a.filter(ImageFilter.MaxFilter(25)).point(lambda v: 170 if v else 0))
    out = Image.new("RGBA", s.size); out.alpha_composite(g); out.alpha_composite(s); return out
P = hero(sp("puppet", "golpe", 2), 6, (150, 90, 230, 255)); G = hero(sp("golden_freddy", "golpe_pesado", 3, True), 6, (240, 190, 70, 255))
bg.alpha_composite(P, (255 - 420, 1660 - 1128)); bg.alpha_composite(G, (850 - 420, 1660 - 1128))
# fatias de glitch no Golden Freddy (teleporte)
for y in (860, 1060, 1260):
    sl = bg.crop((620, y, 1080, y + 24)); bg.paste(sl, (620 + r.choice((-30, 30)), y)); ImageDraw.Draw(bg).line([620, y + 26, 1080, y + 26], fill=(54, 224, 255, 255), width=6)
d = ImageDraw.Draw(bg); d.fontmode = "1"
def txt(s, y, size, col, sh=10, x=None):
    f = PF(size); w = d.textlength(s, font=f); x = (1080 - w) / 2 if x is None else x
    for dx in range(-8, 9, 4):
        for dy in range(-8, 9, 4): d.text((x + dx, y + dy), s, font=f, fill="#000000")
    d.text((x + sh, y + sh), s, font=f, fill="#000000"); d.text((x, y), s, font=f, fill=col); return w
# raio do VS
d.polygon([(590, 1180), (480, 1400), (560, 1400), (510, 1600), (650, 1350), (570, 1350), (640, 1180)], fill="#ffffff", outline="#000000")
txt("VS", 1310, 150, "#ff3b3b")
txt("?", 120, 420, "#e0b648")
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf", 44); w = d.textlength("heitorzinxp", font=f); d.text(((1080 - w) / 2, 1790), "heitorzinxp", font=f, fill="#cfc6b6")
bg.convert("RGB").save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "thumb_universal.png"))
bg.convert("RGB").resize((360, 640), Image.LANCZOS).save("/tmp/claude-0/s/503472244315/scratchpad/thu.png"); print("ok")
