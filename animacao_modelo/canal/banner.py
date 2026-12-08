"""Identidade do canal heitorzinxp: banner (2560x1440, área segura 1546x423) e foto de perfil (800x800, recorte redondo).
Pixel art com os mesmos sprites dos vídeos (cup_v8: Toys, Withereds, Foxy, BB) + Ennard escondido no bastidor (easter egg)."""
import os, sys, math, random
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, ".."); sys.path[:0] = [os.path.join(R, "cup"), os.path.join(R, "sml")]
import cup_v8 as V8, cup as K
from chars_sml import ennard
from chars import flip
FONT = os.path.join(R, "voz", "Silk-Bold.ttf")
OUT = os.path.join(R, "..", "entregas")
def spr(w, f=1, **kw): sp = K.spr(w, **kw); return flip(sp) if f < 0 else sp
def put(im, sp, x, feet):  # pés do sprite (70, 188 + pad) em (x, feet)
    pad = sp.height - 200; im.alpha_composite(sp, (int(x - 70), int(feet - 188 - pad)))
def glow(im, x, y, r, col, a=110):
    L = Image.new("RGBA", im.size); d = ImageDraw.Draw(L)
    for k in range(r, 0, -3): d.ellipse([x - k, y - k, x + k, y + k], fill=col + (int(a * (1 - k / r) ** 1.5),))
    im.alpha_composite(L)
def cone(im, x, top, bottom, w, col, a=40):
    L = Image.new("RGBA", im.size); ImageDraw.Draw(L).polygon([(x - 8, top), (x + 8, top), (x + w, bottom), (x - w, bottom)], fill=col + (a,)); im.alpha_composite(L)
def stage(W, Hh, floor):
    im = Image.new("RGBA", (W, Hh), "#0d0a16"); d = ImageDraw.Draw(im)
    for x in range(0, W, 16): c = (110 + 30 * math.sin(x / 16 * 1.3), 14, 34); d.rectangle([x, 0, x + 15, floor], fill=tuple(int(v) for v in c) + (255,)); d.line([x, 0, x, floor], fill="#3a0612")  # cortina de fundo
    for x in range(0, W, 16): d.line([x + 8, 0, x + 8, floor], fill=(170, 40, 60, 90))
    d.rectangle([0, 0, W, 34], fill="#a8142a"); [d.chord([x, 18, x + 48, 58], 0, 180, fill="#c81e36") for x in range(0, W, 48)]; d.line([0, 34, W, 34], fill="#f0c020", width=3)
    for i, x in enumerate(range(24, W, 44)): V8.star(d, x, 72, 9, ["#f0c020", "#3ac0e8", "#e04ab8"][i % 3])
    d.rectangle([0, floor, W, Hh], fill="#2a1a40"); d.rectangle([0, floor, W, floor + 6], fill="#8a6a4a")
    for i, x in enumerate(range(0, W, 24)): d.rectangle([x, floor + 6, x + 23, floor + 14], fill="#f0c020" if i % 2 else "#e83a4a")
    for y in range(floor + 14, Hh, 16):
        for x in range(0, W, 16): d.rectangle([x, y, x + 15, y + 15], fill="#1a1428" if ((x + y) // 16) % 2 else "#3a3054")
    return im
def sign(im, cx, y, text, size, chain_top=0):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, size); tw = d.textlength(text, font=f); w2 = tw / 2 + size * .7; h_ = size * 1.6
    for sx in (cx - w2 * .6, cx + w2 * .6):
        for yy in range(chain_top, int(y), 8): d.rectangle([sx - 2, yy, sx + 2, yy + 5], outline="#c8a030", width=1)
    d.rounded_rectangle([cx - w2 - 4, y - 4, cx + w2 + 4, y + h_ + 4], 10, fill="#5a3a08"); d.rounded_rectangle([cx - w2, y, cx + w2, y + h_], 8, fill="#e8b828", outline="#fff0a0", width=2)
    d.rounded_rectangle([cx - w2 + 6, y + 6, cx + w2 - 6, y + h_ - 6], 6, fill="#1a1020")
    for j in range(int(w2 * 2 / 14)): bx = cx - w2 + 7 + j * 14; d.ellipse([bx - 2, y - 2, bx + 2, y + 2], fill="#fff6b0"); d.ellipse([bx - 2, y + h_ - 2, bx + 2, y + h_ + 2], fill="#fff6b0")
    ty = y + h_ / 2 - size * .62
    for ox, oy in ((0, 3), (2, 2)): d.text((cx - tw / 2 + ox, ty + oy), text, font=f, fill="#6a3a00")
    d.text((cx - tw / 2, ty), text, font=f, fill="#ffd84a"); d.text((cx - tw / 2, ty - 1), text, font=f, fill="#ffe680")
def confetti(im, W, Hh, n, seed, ymax):
    d = ImageDraw.Draw(im); r = random.Random(seed)
    for _ in range(n): x, y = r.uniform(0, W), r.uniform(40, ymax); c = r.choice(["#ff3a7a", "#3ac0e8", "#f0c020", "#80e060", "#b070ff"]); d.rectangle([x, y, x + r.choice((2, 3)), y + r.choice((2, 4))], fill=c)
def banner():
    W, Hh = 1280, 720; FLR = 462; im = stage(W, Hh, FLR - 8)  # área segura (base 1280): x 253..1027, y 254..465
    for x, c in ((420, (255, 120, 170)), (640, (255, 240, 160)), (860, (120, 200, 255))): cone(im, x, 34, FLR + 40, 150, c, 34)
    d = ImageDraw.Draw(im)
    for i, x in enumerate((40, 70, 1210, 1240)): K.hballoon(d, x, 150 + 30 * (i % 2), 18, ["#ff3a7a", "#3ac0e8", "#f0c020", "#ff6ab0"][i], x + 6, 330)
    # Ennard espiando no bastidor (canto direito, meio na sombra)
    en = ennard(eyes="on", lean=-4, tilt=-6); g = Image.new("RGBA", en.size); g.paste(en); sh = Image.new("RGBA", en.size, (30, 10, 50, 70)); g = Image.composite(Image.alpha_composite(g, sh), Image.new("RGBA", en.size), g); put(im, g, 1072, FLR)
    glow(im, 1070, FLR - 150, 18, (200, 160, 255), 90)
    d = ImageDraw.Draw(im); d.rectangle([1100, 40, 1280, FLR], fill=(13, 10, 22, 255)); d.rectangle([1096, 40, 1104, FLR], fill="#6a0c1a")  # coxia
    cast = [("WB", 282, 1, dict(ex="mad", tilt=-3)), ("WF", 328, 1, dict(eyes="closed", jaw=4, arm=V8.pose((-44, 50), (44, 50)))), ("WX", 1000, -1, dict(jaw=10, arm=((-38, 70), (-44, 44), (38, 70), (44, 44)))),
            ("WC", 950, -1, dict(eyes="closed", jaw=4, arm=V8.pose((-44, 48), (44, 48)))), ("BB", 900, -1, dict(arms="up", mouth="open", balloon=False)),
            ("TF", 850, -1, dict(ex="joy", mic=False, arm=V8.pose((-40, 126), (48, 66)))), ("TC", 380, 1, dict(love=1, blush=1, arm=V8.pose((-7, 74), (7, 74), "chica"))),
            ("TB", 438, 1, dict(guitar=2, up=1, ex="joy", lean=4))]
    for w, x, f, kw in cast: put(im, spr(w, f, **kw), x, FLR)
    d = ImageDraw.Draw(im); V8.heart(d, 412, FLR - 196, 9); V8.notes_(d, 470, FLR - 120, .3, 4)
    V8.big_cup8(d, 640, .62, part="wrap", lights=.3); lid, pos = V8.big_cup8(d, 640, .62, 0., "lid", 3, 1); im.alpha_composite(lid, pos)
    glow(im, 640, 300, 170, (255, 220, 120), 60); sign(im, 640, 278, "heitorzinxp", 30, 34)
    confetti(im, W, Hh, 260, 7, FLR - 30); V8.K  # noqa
    big = im.convert("RGB").resize((2560, 1440), Image.NEAREST); big.save(os.path.join(OUT, "banner_heitorzinxp.png"))
    prev = big.copy(); pd = ImageDraw.Draw(prev); pd.rectangle([507, 508, 2053, 931], outline="#00ff66", width=6); pd.rectangle([0, 508, 2559, 931], outline="#ffffff", width=3)
    prev.resize((1280, 720)).save(os.path.join(OUT, "banner_heitorzinxp_previa_areas.png"))
def perfil():
    S = 200; im = Image.new("RGBA", (S, S), "#120a22"); glow(im, 100, 80, 140, (120, 60, 200), 200); glow(im, 100, 70, 90, (255, 210, 120), 120)
    d = ImageDraw.Draw(im)
    for i in range(10): a = i / 10 * 6.283; V8.star(d, 100 + 84 * math.cos(a), 100 + 84 * math.sin(a), 4, ["#f0c020", "#3ac0e8", "#ff6ab0"][i % 3])
    sp = spr("TB", 1, ex="joy", blush=1, guitar=2, up=1); sp = sp.crop((0, 0, 140, 150)).resize((210, 225), Image.NEAREST); im.alpha_composite(sp, (100 - 105 + 4, 20))
    d = ImageDraw.Draw(im); V8.heart(d, 44, 64, 8)
    d.ellipse([4, 4, S - 5, S - 5], outline="#5a3a08", width=7); d.ellipse([6, 6, S - 7, S - 7], outline="#e8b828", width=4); d.ellipse([7, 7, S - 8, S - 8], outline="#fff0a0", width=1)
    out = im.convert("RGB").resize((800, 800), Image.NEAREST); out.save(os.path.join(OUT, "perfil_heitorzinxp.png"))
    m = Image.new("L", (800, 800)); ImageDraw.Draw(m).ellipse([0, 0, 799, 799], fill=255); c = Image.new("RGBA", (800, 800), (0, 0, 0, 0)); c.paste(out, mask=m); c.save(os.path.join(OUT, "perfil_heitorzinxp_previa_redonda.png"))
if __name__ == "__main__": banner(); perfil(); print("ok")
