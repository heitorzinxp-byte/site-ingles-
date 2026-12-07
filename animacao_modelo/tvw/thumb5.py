"""Thumb TVW 1080x1920."""
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import video6 as V
from video6 import SPR, T, WF, BB, M, FX, WB, WC, put, star, CY, RD
im = Image.new("RGBA", (270, 480)); d = ImageDraw.Draw(im)
d.polygon([(0, 0), (160, 0), (110, 480), (0, 480)], fill="#0c3a66"); d.polygon([(160, 0), (270, 0), (270, 480), (110, 480)], fill="#660c1e")
L = Image.new("RGBA", im.size); ImageDraw.Draw(L).polygon([(125, 0), (145, 0), (210, 480), (60, 480)], fill=(255, 230, 140, 45)); im.alpha_composite(L)
# fundo: elencos menores
for f, kw, x, sc in ((T, dict(who="bonnie", arm=2), 34, .62), (T, dict(who="chica", arm=2, jaw=3), 86, .58), (WB, dict(arm=2), 186, .58), (FX, dict(jaw=10, arm=1), 240, .62)):
    s = SPR(f, sc, **kw); a = s.getchannel("A"); s = Image.blend(s, Image.new("RGBA", s.size, (0, 0, 0, 255)), .45); s.putalpha(a); put(im, s, x, 300, sh=False, br=False)
put(im, SPR(M, .55, up=True, jaw=6), 40, 130, sh=False, br=False)
# raio central
G = Image.new("RGBA", im.size); ImageDraw.Draw(G).ellipse([95, 180, 175, 290], fill=(255, 220, 80, 150)); im.alpha_composite(G.filter(ImageFilter.GaussianBlur(14)))
# frente: os dois Freddys
put(im, SPR(T, 1.25, who="freddy", arm=4, mood="angry", jaw=3), 64, 500, sh=False, br=False)
put(im, SPR(WF, 1.25, True, arm=4, jaw=10, eyes="glow"), 206, 500, sh=False, br=False)
V.mic(im, 135, 300, 1.8, 1.0); V.cupcake(im, 240, 470, 2.0, 1, "on", 0)
put(im, SPR(BB, .55, arms="up", mouth="open", balloon=False), 135, 478, sh=False, br=False)
for n in range(14): r = random.Random(n); star(d, r.randrange(270), r.randrange(60, 300), r.choice((2, 3)), r.choice(("#ffffff", "#ffe040")))
im = im.resize((1080, 1920), Image.NEAREST).convert("RGB"); d = ImageDraw.Draw(im); d.fontmode = "1"
def txt(s, y, size, col, x=None, ol=8):
    f = ImageFont.truetype(V.SILK, size); w = d.textlength(s, font=f); x = (1080 - w) / 2 if x is None else x
    for ox in range(-ol, ol + 1, 4):
        for oy in range(-ol, ol + 1, 4): d.text((x + ox, y + oy), s, font=f, fill="#000")
    d.text((x, y), s, font=f, fill=col)
txt("TOYS", 70, 150, CY); txt("VS", 230, 110, "#ffe040"); txt("WITHERED", 350, 120, RD)
d.rectangle([150, 540, 930, 650], fill="#000", outline="#ffe040", width=8); txt("? : ?", 548, 90, "#ffffff", ol=4)
im.save("/home/user/site-ingles-/entregas/thumb_tvw.png"); print("ok")
