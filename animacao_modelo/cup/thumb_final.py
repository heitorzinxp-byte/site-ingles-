"""Thumb final da Operação Cupido (1080x1920, sem texto): o quase-beijo em close, o Withered Bonnie espiando com ciúme
(olhos vermelhos, veias, fumaça), seta vermelha apontando para ele, raios rosa, corações e contorno branco nos personagens."""
import os, sys, math, random
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cup_v9  # noqa: aplica v8/v9 (braços, expressões, orelha do WB)
from cup_v8 import K, pose, heart, veins, steam, star, big_cup8
from chars import flip
FL = K.FL; W, H = 270, 480
def stroke(sp, w=2, col=(255, 255, 255, 255)):
    a = sp.getchannel("A").filter(ImageFilter.MaxFilter(2 * w + 1)); o = Image.new("RGBA", sp.size, col); o.putalpha(a); o.alpha_composite(sp); return o
def main():
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H): k = y / H; d.line([(0, y), (W, y)], fill=(int(255 - 60 * k), int(70 - 40 * k), int(140 - 40 * k), 255))
    L = Image.new("RGBA", (W, H)); dl = ImageDraw.Draw(L); cx, cy = 135, 215
    for i in range(24):
        a0, a1 = 2 * math.pi * i / 24, 2 * math.pi * (i + .5) / 24; dl.polygon([(cx, cy), (cx + 600 * math.cos(a0), cy + 600 * math.sin(a0)), (cx + 600 * math.cos(a1), cy + 600 * math.sin(a1))], fill=(255, 220, 240, 70))
    im.alpha_composite(L); im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 0)))
    g = Image.new("RGBA", (W, H)); ImageDraw.Draw(g).ellipse([cx - 90, cy - 80, cx + 90, cy + 80], fill=(255, 250, 200, 170)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(30)))
    # o super cupcake ao fundo (embaixo)
    cup = Image.new("RGBA", (810, 480)); dc = ImageDraw.Draw(cup); big_cup8(dc, 405, 1., part="wrap", lights=.2); lid, pos = big_cup8(dc, 405, 1., 0., "lid", 3, 1); cup.alpha_composite(lid, pos)
    
    # Withered Bonnie espiando no alto, com ciúme
    wb = K.spr("WB", ex="mad", tilt=-6, arm=pose((-40, 126), (14, 104))); wb = flip(wb).crop((0, 0, 140, 124)).resize((210, 186), Image.NEAREST).rotate(-10, resample=Image.NEAREST, expand=True)
    im.alpha_composite(stroke(wb, 2, (255, 40, 60, 255)), (W - 165, -14))
    d = ImageDraw.Draw(im)
    for k in range(2): steam(d, W - 90 + k * 40, 30, .3 + k * .4)
    for p_ in ((W - 130, 70), (W - 30, 60)): veins(d, *p_)
    # o casal quase se beijando (close 2x)
    pair = Image.new("RGBA", (810, 480))
    tb = flip(K.spr("TB", turn=24, closed=1, mood="smile", crouch=0, arm=pose((-40, 126), (40, 100)))); tc = K.spr("TC", turn=24, closed=1, mood="smile", arm=pose((-40, 124), (46, 88), "chica"))
    pair.alpha_composite(tb, (430 - 70, FL - 188 - (tb.height - 200))); pair.alpha_composite(tc, (380 - 70, FL - 188 - (tc.height - 200)))
    pair = pair.crop((336, FL - 244, 471, FL - 44)).resize((270, 400), Image.NEAREST); im.alpha_composite(stroke(pair, 2), (0, 150))
    d = ImageDraw.Draw(im); lx, ly = 131, 150 + (FL - 130 - (FL - 214)) * 2 - 30
    
    heart(d, 128, 132, 24); heart(d, 128, 132, 15, "#ff7ab0"); [d.line([(128 + 34 * math.cos(a_), 132 + 34 * math.sin(a_)), (128 + 44 * math.cos(a_), 132 + 44 * math.sin(a_))], fill="#ffffff", width=3) for a_ in [i * math.pi / 4 for i in range(8)]]
    r = random.Random(4)
    for _ in range(14): x, y = r.uniform(10, 260), r.choice((r.uniform(110, 190), r.uniform(420, 470))); heart(d, x, y, int(r.uniform(4, 9)), r.choice(["#ff3a7a", "#ff9ad0", "#ffffff"]))
    for _ in range(14): star(d, r.uniform(5, 265), r.uniform(5, 470), r.uniform(3, 6), r.choice(["#fff6a0", "#ffffff"]))
    # seta vermelha apontando para o ciumento
    ax0, ay0, ax1, ay1 = 24, 36, 190, 96
    for w_, c in ((16, "#ffffff"), (10, "#ff1a2a")): d.line([(ax0, ay0), (ax1 - 10, ay1 - 4)], fill=c, width=w_)
    ang = math.atan2(ay1 - ay0, ax1 - ax0); tip = (ax1 + 8, ay1 + 2)
    for sc, c in ((1.35, "#ffffff"), (1., "#ff1a2a")):
        d.polygon([tip, (tip[0] - 26 * sc * math.cos(ang - .5), tip[1] - 26 * sc * math.sin(ang - .5)), (tip[0] - 26 * sc * math.cos(ang + .5), tip[1] - 26 * sc * math.sin(ang + .5))], fill=c)
    vg = Image.new("L", (W, H), 0); ImageDraw.Draw(vg).ellipse([-60, -40, W + 60, H + 40], fill=255); vg = vg.filter(ImageFilter.GaussianBlur(40)); dark = Image.new("RGBA", (W, H), (30, 0, 20, 150)); dark.putalpha(Image.eval(vg, lambda v: int((255 - v) * .6))); im.alpha_composite(dark)
    out = im.convert("RGB").resize((1080, 1920), Image.NEAREST); out.save(os.path.join(K.H, "..", "..", "entregas", "thumb_cupido_final.png")); print("ok")
if __name__ == "__main__": main()
