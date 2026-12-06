"""Thumb Full HD (1080x1920) em pixel art mostrando os poderes dos dois. Efeitos em 270x480 (4x), personagens 6x."""
import os, sys, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H, ".."); sys.path.insert(0, os.path.join(B, "etapa2"))
from base import gf_head
src = open(os.path.join(B, "etapa5", "cenas.py")).read(); exec(src[src.index("def box("):src.index("def ee(")])
SPR, SAL = os.path.join(B, "etapa2", "sprites"), os.path.join(B, "etapa3", "cenarios", "salao")
def sp(c, a, i, fl=False):
    im = Image.open(os.path.join(SPR, c, a, f"f{i:02d}.png")).convert("RGBA"); return im.transpose(Image.FLIP_LEFT_RIGHT) if fl else im
r = random.Random(11)
# ---- fundo 270x480 ----
bg = Image.new("RGBA", (270, 480), "#0b0910")
for n, f in (("fundo", .5), ("meio", 1), ("mesas", 1)): bg.alpha_composite(Image.open(os.path.join(SAL, n + ".png")).convert("RGBA").crop((int(135 * f), 0, int(135 * f) + 270, 480)))
ov = Image.new("RGBA", (270, 480)); d = ImageDraw.Draw(ov)
d.rectangle([0, 0, 270, 480], fill=(0, 0, 0, 170))
d.polygon([(0, 0), (150, 0), (120, 480), (0, 480)], fill=(120, 60, 200, 60)); d.polygon([(150, 0), (270, 0), (270, 480), (120, 480)], fill=(230, 180, 60, 45))
for i in range(9):  # raios de luz
    a = -1.2 + i * .3; d.line([(135, 240), (135 + int(400 * math.cos(a - 1.57)), 240 + int(400 * math.sin(a - 1.57)))], fill=(255, 255, 255, 14), width=6)
bg.alpha_composite(ov); d = ImageDraw.Draw(bg)
# PODER GF: cabeça gigante flutuante atrás dele
hd = Image.new("RGBA", (270, 480)); gf_head(ImageDraw.Draw(hd), 205, 128, s=2.6, tilt=-6, jaw=4, eyes="none")
a_ = hd.getchannel("A"); hd = Image.new("RGBA", hd.size, (40, 26, 60, 255)); hd.putalpha(a_.point(lambda v: v * 210 // 255)); bg.alpha_composite(hd)
dh = ImageDraw.Draw(bg)
for ex in (190, 220):  # olhos brilhando da cabeça gigante
    dh.ellipse([ex - 5, 112, ex + 5, 122], fill=(255, 255, 255, 60)); dh.rectangle([ex - 2, 115, ex + 1, 118], fill="#ffffff")
# PODER PUPPET: caixa de música + fio dourado subindo
d = ImageDraw.Draw(bg); musicbox(d, 36, 430, .9)
for y in range(80, 420, 4): d.point((36 + int(5 * math.sin(y / 14)), y), fill="#e0b648")
big = bg.resize((1080, 1920), Image.NEAREST)
# ---- personagens 6x com contorno de energia ----
def hero(s, glow):
    s = s.resize((s.width * 6, s.height * 6), Image.NEAREST); g = Image.new("RGBA", s.size, glow)
    g.putalpha(s.getchannel("A").filter(ImageFilter.MaxFilter(31)).point(lambda v: 160 if v else 0)); o = Image.new("RGBA", s.size); o.alpha_composite(g); o.alpha_composite(s); return o
G = sp("golden_freddy", "golpe_pesado", 3, True)
for dx, al in ((210, 70), (120, 110)):  # PODER GF: cópias de teleporte
    c = G.resize((840, 1200), Image.NEAREST); c.putalpha(c.getchannel("A").point(lambda v, al=al: v * al // 255)); tint = Image.new("RGBA", c.size, (80, 220, 255, 0)); big.alpha_composite(c, (840 - 420 + dx, 1690 - 1128))
big.alpha_composite(hero(sp("puppet", "golpe", 2), (160, 90, 240, 255)), (260 - 420, 1600 - 1128))
big.alpha_composite(hero(G, (245, 195, 70, 255)), (830 - 420, 1690 - 1128))
for y in (900, 1100, 1330):  # glitch no GF
    sl = big.crop((560, y, 1080, y + 28)); big.paste(sl, (560 + r.choice((-36, 36)), y)); ImageDraw.Draw(big).rectangle([560, y + 30, 1080, y + 33], fill="#36e0ff")
# ---- camada de efeitos da frente (270x480, 4x) ----
fx = Image.new("RGBA", (270, 480)); d = ImageDraw.Draw(fx)
for i in range(4):  # PODER PUPPET: máscaras Give Life orbitando
    a = i * 1.57 + .5; mask(d, 70 + int(58 * math.cos(a)), 170 + int(30 * math.sin(a)), i)
for (x, y, s_, c) in ((120, 280, 10, "#7a2430"), (150, 250, 8, "#2b4a78"), (175, 300, 7, "#7a6a24")):  # presentes voando
    for t in range(1, 4): d.line([x - s_ - t * 9, y + t * 3, x - s_ - t * 9 - 6, y + t * 3], fill=(255, 255, 255, 120 - t * 30))
    box(d, x, y, s_, c)
for _ in range(40):  # faíscas do choque
    a = r.uniform(0, 6.28); rr = r.uniform(4, 40); px_, py_ = 140 + int(rr * math.cos(a)), 270 + int(rr * math.sin(a)); d.rectangle([px_, py_, px_ + 1, py_ + 1], fill=r.choice(["#ffffff", "#e0b648", "#b07cff", "#36e0ff"]))
d.polygon([(142, 236), (128, 268), (139, 268), (130, 304), (154, 262), (143, 262), (152, 236)], fill="#ffffff", outline="#000000")  # raio
big.alpha_composite(fx.resize((1080, 1920), Image.NEAREST))
# "?" no topo + marca discreta
dd = ImageDraw.Draw(big); dd.fontmode = "1"; pf = ImageFont.truetype(os.path.join(B, "..", "voz", "Silk-Bold.ttf"), 360); w = dd.textlength("?", font=pf)
for ox in range(-12, 13, 6):
    for oy in range(-12, 13, 6): dd.text(((1080 - w) / 2 + ox, 60 + oy), "?", font=pf, fill="#000")
dd.text(((1080 - w) / 2, 60), "?", font=pf, fill="#e0b648")
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf", 40); w = dd.textlength("heitorzinxp", font=f); dd.text(((1080 - w) / 2, 1830), "heitorzinxp", font=f, fill=(210, 200, 185))
big.convert("RGB").save(os.path.join(H, "thumb_poderes.png")); big.convert("RGB").resize((360, 640), Image.LANCZOS).save("/tmp/claude-0/s/503472244315/scratchpad/tp.png"); print("ok")
