import math, sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video_rx as VR
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from roxy_d import roxy
CN, C = VR.CN, VR.C
# fundo: arena nítida, escurecida, luz rosa (lado normal) e vermelha (lado quebrado)
im = VR.AR.crop((135, 0, 405, 480)).copy(); im.alpha_composite(Image.new("RGBA", im.size, (8, 0, 18, 150)))
G = Image.new("RGBA", im.size); g = ImageDraw.Draw(G); g.ellipse([-60, 140, 170, 470], fill=(255, 60, 210, 90)); g.ellipse([120, 160, 330, 480], fill=(255, 40, 30, 80)); im.alpha_composite(G.filter(ImageFilter.GaussianBlur(28)))
def rim(s, col, r=3):  # contorno de luz em volta do personagem
    a = s.getchannel("A").filter(ImageFilter.MaxFilter(2 * r + 1)); o = Image.new("RGBA", s.size, col); o.putalpha(a); b = o.filter(ImageFilter.GaussianBlur(r)); out = Image.new("RGBA", s.size); out.alpha_composite(b); out.alpha_composite(b); out.alpha_composite(s); return out
def pad(s, p=16): o = Image.new("RGBA", (s.width + 2 * p, s.height + 2 * p)); o.alpha_composite(s, (p, p)); return o
# Bonnie investindo (atrás), linhas de velocidade
sb = 1.0; wb = C.w_bonnie(arm=1, jaw=14, lean=-10, tilt=-6).transpose(Image.FLIP_LEFT_RIGHT).resize((int(140 * sb), int(200 * sb)), Image.NEAREST); wb = rim(pad(wb), (255, 60, 40, 255), 2)
d = ImageDraw.Draw(im)
for k in range(6): y = 300 + k * 24; d.line([236 + (k % 2) * 8, y, 270, y + 2], fill=(255, 255, 255, 110), width=2)
im.alpha_composite(wb, (186 - wb.width // 2, 474 - int(188 * sb) - 16))
# Roxanne: metade normal / metade quebrada, rachadura em zigue-zague no meio do rosto
sc = 1.5; kw = dict(arm="rock", jaw=6, tilt=0, eyes="on")
n = roxy(**kw); b = roxy(broken=True, **kw)
W, Hh = n.size; cx = 70; rnd = random.Random(7); zz = [(cx + (2 if i % 2 else -2) + rnd.randint(-1, 1), y) for i, y in enumerate(range(0, Hh + 8, 8))]
mask = Image.new("L", (W, Hh)); ImageDraw.Draw(mask).polygon([(0, 0)] + zz + [(0, Hh)], fill=255)
r_ = b.copy(); r_.paste(n, (0, 0), mask)
r_ = r_.resize((int(W * sc), int(Hh * sc)), Image.NEAREST); r_ = rim(pad(r_), (255, 120, 230, 255), 3)
ox, oy = 104 - r_.width // 2, 474 - int(188 * sc) - 16; im.alpha_composite(r_, (ox, oy))
CR = Image.new("RGBA", im.size); cg = ImageDraw.Draw(CR); pts = [(ox + 16 + x * sc, oy + 16 + y * sc) for x, y in zz if y < 150]
cg.line(pts, fill=(140, 240, 255, 255), width=3); im.alpha_composite(CR.filter(ImageFilter.GaussianBlur(3))); im.alpha_composite(CR); ImageDraw.Draw(im).line(pts, fill="#ffffff", width=1)
d = ImageDraw.Draw(im)
for i in range(14): x, y = pts[rnd.randrange(len(pts))]; a = rnd.uniform(-.6, .6); L_ = rnd.randint(4, 10); d.line([x, y, x + L_ * math.cos(a), y + L_ * math.sin(a)], fill=rnd.choice(["#ffffff", "#ffe040", "#8ae8ff"]))
# impacto no ponto de contato
VR.burst(im, 140, 350, .42, "#ffffff", 38); VR.burst(im, 140, 350, .3, "#ffe040", 24)
# 5 estrelas em arco acima da cabeça
for k in range(5): a = math.pi * (1.18 + k * .16); CN.star(d, 135 + 112 * math.cos(a), 205 + 70 * math.sin(a), 9, "#ffe040", "#7a5a00", 1)
# vinheta
V = Image.new("RGBA", im.size); vg = ImageDraw.Draw(V)
for i in range(30): vg.rectangle([i, i, 269 - i, 479 - i], outline=(0, 0, 0, int(140 * (1 - i / 30))))
im.alpha_composite(V)
out = im.convert("RGB").resize((1080, 1920), Image.NEAREST); d = ImageDraw.Draw(out); d.fontmode = "1"
def T(s, y, size, col, x=None, sh="#2a0030"):
    f = ImageFont.truetype(VR.SILK, size); w = d.textlength(s, font=f); x = (1080 - w) / 2 if x is None else x
    for o in range(1, 12): d.text((x + o, y + o), s, font=f, fill=sh)  # extrusão 3D
    for ox in range(-8, 9, 4):
        for oy in range(-8, 9, 4): d.text((x + ox, y + oy), s, font=f, fill="#000")
    d.text((x, y), s, font=f, fill=col)
T("ROXANNE", 50, 140, "#ff7ae6"); T("VS", 215, 96, "#ffe040", sh="#5a3a00"); T("BONNIE", 330, 140, "#a88aff")
T("POW!", 1610, 76, "#ffe040", 560, "#7a2a00")
out.save("/home/user/site-ingles-/entregas/thumb_roxanne.png"); print("ok")
