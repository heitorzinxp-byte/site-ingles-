"""Identidade do canal heitorzinxp v2 (geral, não só de um vídeo): banner 2560x1440 (área segura 1546x423) e perfil 800x800 do Ennard.
Palco noturno com letreiro neon, raios de luz, elenco dos vídeos do canal (Springtrap, Mangle, Glamrock Freddy, Toy Bonnie,
Withered Foxy, Lefty, Mimic, Ennard) com contraluz colorida e reflexo no piso. A v1 (banner.py) continua guardada."""
import os, sys, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, ".."); sys.path[:0] = [os.path.join(R, p) for p in ("rox", "sml", "gfg", "tvw", "fvf", "sbj", "")]
from chars_rx import springtrap
from chars_sml import ennard, lefty, mimic
from chars4 import gfreddy
from chars5 import mangle, toy, w_foxy
from chars import flip
FONT = os.path.join(R, "voz", "Silk-Bold.ttf"); OUT = os.path.join(R, "..", "entregas")
def glowlayer(size, draw_fn, blur, strength=1.):
    L = Image.new("RGBA", size); draw_fn(ImageDraw.Draw(L)); g = L.filter(ImageFilter.GaussianBlur(blur))
    if strength != 1: a = g.getchannel("A").point(lambda v: min(255, int(v * strength))); g.putalpha(a)
    return g
def rays(im, cx, cy, n, cols, a=60):
    L = Image.new("RGBA", im.size); d = ImageDraw.Draw(L); Rr = 1600
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + .5) / n
        d.polygon([(cx, cy), (cx + Rr * math.cos(a0), cy + Rr * math.sin(a0)), (cx + Rr * math.cos(a1), cy + Rr * math.sin(a1))], fill=cols[i % len(cols)] + (a,))
    m = Image.new("L", im.size); ImageDraw.Draw(m).ellipse([cx - 700, cy - 520, cx + 700, cy + 520], fill=255); m = m.filter(ImageFilter.GaussianBlur(160))
    L.putalpha(ImageChops.multiply(L.getchannel("A"), m)); im.alpha_composite(L)
def neon_text(im, cx, cy, text, size, core="#fff2fb", c1=(255, 60, 170), c2=(60, 220, 255)):
    f = ImageFont.truetype(FONT, size); d0 = ImageDraw.Draw(im); tw = d0.textlength(text, font=f); x0, y0 = cx - tw / 2, cy - size * .62
    for blur, col, st in ((26, c2, 1.6), (12, c1, 2.2), (4, c1, 2.5)): im.alpha_composite(glowlayer(im.size, lambda d: d.text((x0, y0), text, font=f, fill=col + (255,)), blur, st))
    d0.text((x0 + 3, y0 + 4), text, font=f, fill=(60, 0, 40)); d0.text((x0, y0), text, font=f, fill=core)
    return tw
def sign_frame(im, cx, cy, w, h):
    d = ImageDraw.Draw(im); box = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]
    im.alpha_composite(glowlayer(im.size, lambda dd: dd.rounded_rectangle(box, 16, outline=(60, 220, 255, 255), width=5), 10, 2.))
    d.rounded_rectangle([box[0] - 6, box[1] - 6, box[2] + 6, box[3] + 6], 20, fill=(14, 8, 28, 235)); d.rounded_rectangle(box, 16, outline="#7af0ff", width=3)
    for i in range(int(w / 18)): bx = box[0] + 9 + i * 18; [d.ellipse([bx - 3, y - 3, bx + 3, y + 3], fill="#ffe680" if (i % 2 == 0) else "#ff6ab0") for y in (box[1] - 1, box[3] + 1)]
def put(im, sp, x, feet, rim=None):
    if rim: im.alpha_composite(glowlayer(im.size, lambda d: d.bitmap((int(x - 70), int(feet - 188)), sp.getchannel("A"), fill=rim + (255,)), 9, 1.4))
    im.alpha_composite(sp, (int(x - 70), int(feet - 188)))
    rf = flip(sp).rotate(180).transpose(Image.FLIP_LEFT_RIGHT); a = rf.getchannel("A").point(lambda v: v * .13); grad = Image.linear_gradient("L").resize(rf.size); rf.putalpha(ImageChops.multiply(a, ImageChops.invert(grad).point(lambda v: v)))
    im.alpha_composite(rf, (int(x - 70), int(feet + 12 - 12)))  # reflexo no piso
def backdrop(W, Hh, floor):
    im = Image.new("RGBA", (W, Hh)); top, bot = (16, 8, 40), (44, 12, 60); d = ImageDraw.Draw(im)
    for y in range(Hh): k = y / Hh; d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * k) for a, b in zip(top, bot)) + (255,))
    rays(im, W // 2, 300, 28, [(120, 60, 220), (40, 20, 90)], 70)
    d = ImageDraw.Draw(im)
    for x in (0, W - 150):  # cortinas laterais
        for k in range(0, 150, 14): c = (120 + int(40 * math.sin(k / 14 * 1.7)), 12, 36); d.rectangle([x + k, 0, x + k + 13, floor], fill=c + (255,)); d.line([x + k, 0, x + k, floor], fill=(50, 4, 16, 255))
    d.rectangle([0, 0, W, 26], fill="#7a0c22"); [d.chord([x, 10, x + 44, 50], 0, 180, fill="#a8142a") for x in range(0, W, 44)]; d.line([0, 26, W, 26], fill="#f0c020", width=3)
    for i, x in enumerate(range(10, W, 34)):  # varal de lâmpadas
        y = 62 + 22 * math.sin(math.pi * ((x % 340) / 340)); d.ellipse([x - 4, y - 4, x + 4, y + 5], fill=["#ffe680", "#ff6ab0", "#7af0ff", "#b98aff"][i % 4])
    xs = list(range(10, W, 34)); d.line([(x, 62 + 22 * math.sin(math.pi * ((x % 340) / 340)) - 4) for x in xs], fill="#2a2030", width=2)
    d.rectangle([0, floor, W, Hh], fill="#120a1e")
    for y in range(floor + 4, Hh, 18):
        for x in range(-(y - floor), W, 18): d.rectangle([x, y, x + 17, y + 17], fill="#1e1630" if ((x + y) // 18) % 2 else "#2e2446")
    d.rectangle([0, floor, W, floor + 4], fill="#f0c020")
    return im
def sparkle(im, n, seed, area):
    d = ImageDraw.Draw(im); r = random.Random(seed)
    for _ in range(n):
        x, y = r.uniform(area[0], area[2]), r.uniform(area[1], area[3]); s = r.choice((1, 1, 2, 3)); c = r.choice(["#ffffff", "#ffe680", "#7af0ff", "#ff9ad0"])
        d.line([(x - s * 2, y), (x + s * 2, y)], fill=c); d.line([(x, y - s * 2), (x, y + s * 2)], fill=c)
def vignette(im, k=.55):
    W, Hh = im.size; m = Image.new("L", (W, Hh), 0); ImageDraw.Draw(m).ellipse([-W * .15, -Hh * .25, W * 1.15, Hh * 1.25], fill=255); m = m.filter(ImageFilter.GaussianBlur(120))
    dark = Image.new("RGBA", im.size, (6, 2, 14, int(255 * k))); dark.putalpha(ImageChops.multiply(ImageChops.invert(m), Image.new("L", im.size, int(255 * k)))); im.alpha_composite(dark)
def banner():
    W, Hh, FLR = 1280, 720, 462; im = backdrop(W, Hh, FLR)  # área segura: x 253..1027, y 254..465
    for x, c in ((360, (255, 80, 170)), (640, (255, 230, 150)), (920, (80, 210, 255))):
        im.alpha_composite(glowlayer(im.size, lambda d, x=x, c=c: d.polygon([(x - 6, 28), (x + 6, 28), (x + 170, FLR + 20), (x - 170, FLR + 20)], fill=c + (60,)), 18))
    cast = [(springtrap(eyes="on", arm=0), 286, 1, (120, 255, 120)), (mangle(), 344, 1, (255, 120, 200)), (gfreddy(), 402, 1, (255, 200, 90)), (toy("bonnie", arm=2, mood="smile"), 460, 1, (90, 200, 255)),
            (w_foxy(jaw=10, arm=2), 820, -1, (255, 120, 60)), (lefty(), 878, -1, (255, 70, 70)), (mimic(), 936, -1, (190, 190, 255)), (ennard(eyes="on"), 994, -1, (190, 120, 255))]
    for sp, x, f, rim in cast: put(im, flip(sp) if f < 0 else sp, x, FLR, rim)
    sparkle(im, 140, 3, (0, 40, W, 250)); sparkle(im, 40, 4, (0, 250, 250, FLR - 20)); sparkle(im, 40, 6, (1030, 250, W, FLR - 20))
    sign_frame(im, 640, 318, 334, 84); tw = neon_text(im, 640, 314, "heitorzinxp", 32)
    d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, 12)
    for i, s_ in enumerate(("FNAF", "PIXEL", "SHORTS")): pass
    for k in range(3): x = 640 + (k - 1) * 46; d.polygon([(x - 7, 378), (x - 7, 394), (x + 8, 386)], fill=["#ff6ab0", "#ffe680", "#7af0ff"][k])  # três "play" coloridos
    vignette(im, .5)
    big = im.convert("RGB").resize((2560, 1440), Image.NEAREST); big.save(os.path.join(OUT, "banner_heitorzinxp_v2.png"))
    prev = big.copy(); pd = ImageDraw.Draw(prev); pd.rectangle([507, 508, 2053, 931], outline="#00ff66", width=6); pd.rectangle([0, 508, 2559, 931], outline="#ffffff", width=3)
    prev.resize((1280, 720)).save(os.path.join(OUT, "banner_heitorzinxp_v2_previa_areas.png"))
def perfil():
    S = 200; im = Image.new("RGBA", (S, S)); d = ImageDraw.Draw(im)
    for y in range(S): k = y / S; d.line([(0, y), (S, y)], fill=(int(30 + 30 * k), int(10 + 6 * k), int(60 + 20 * k), 255))
    rays(im, 100, 90, 18, [(150, 80, 255), (60, 30, 120)], 90)
    im.alpha_composite(glowlayer(im.size, lambda dd: dd.ellipse([40, 20, 160, 150], fill=(190, 120, 255, 200)), 30))
    sp = ennard(eyes="on", tilt=0); sp = sp.crop((8, 0, 132, 124)).resize((236, 236), Image.NEAREST)
    im.alpha_composite(glowlayer(im.size, lambda dd: dd.bitmap((-18, 14), sp.getchannel("A"), fill=(200, 140, 255, 255)), 6, 1.5)); im.alpha_composite(sp, (-18, 14))
    sparkle(im, 8, 5, (14, 30, 50, 120)); sparkle(im, 8, 9, (150, 30, 186, 120))
    ring = Image.new("RGBA", im.size); rd = ImageDraw.Draw(ring); rd.ellipse([6, 6, S - 7, S - 7], outline=(255, 60, 170, 255), width=4); im.alpha_composite(ring.filter(ImageFilter.GaussianBlur(4))); im.alpha_composite(ring)
    d = ImageDraw.Draw(im); d.ellipse([3, 3, S - 4, S - 4], outline=(60, 220, 255, 255), width=2)
    out = im.convert("RGB").resize((800, 800), Image.NEAREST); out.save(os.path.join(OUT, "perfil_heitorzinxp_ennard.png"))
    m = Image.new("L", (800, 800)); ImageDraw.Draw(m).ellipse([0, 0, 799, 799], fill=255); c = Image.new("RGBA", (800, 800), (0, 0, 0, 0)); c.paste(out, mask=m); c.save(os.path.join(OUT, "perfil_heitorzinxp_ennard_previa_redonda.png"))
if __name__ == "__main__": banner(); perfil(); print("ok")
