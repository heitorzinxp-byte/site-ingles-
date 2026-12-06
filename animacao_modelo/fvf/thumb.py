import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import chars
H = os.path.dirname(os.path.abspath(__file__)); r = random.Random(7)
bg = Image.open(os.path.join(H, "cen", "corredor.png")).convert("RGBA").crop((300, 0, 570, 480))
ov = Image.new("RGBA", (270, 480)); d = ImageDraw.Draw(ov); d.rectangle([0, 0, 270, 480], fill=(0, 0, 0, 165))
d.polygon([(0, 0), (150, 0), (110, 480), (0, 480)], fill=(200, 40, 30, 55)); d.polygon([(150, 0), (270, 0), (270, 480), (110, 480)], fill=(200, 140, 70, 40))
for x in (60, 200): d.polygon([(x - 10, 37), (x + 10, 37), (x + 70, 420), (x - 70, 420)], fill=(255, 214, 120, 22))
bg.alpha_composite(ov); big = bg.resize((1080, 1920), Image.NEAREST)
def hero(s, glow):
    s = s.resize((s.width * 6, s.height * 6), Image.NEAREST); g = Image.new("RGBA", s.size, glow)
    g.putalpha(s.getchannel("A").filter(ImageFilter.MaxFilter(31)).point(lambda v: 150 if v else 0)); o = Image.new("RGBA", s.size); o.alpha_composite(g); o.alpha_composite(s); return o
big.alpha_composite(hero(chars.flip(chars.freddy(jaw=8, arm=1, eyes="glow", hurt=True, hat=3, mic=False)), (230, 160, 90, 255)), (820 - 420, 1700 - 1128))
big.alpha_composite(hero(chars.flip(chars.foxy(lean=-14, hook=2, jaw=16, crouch=4, eye="glow")), (255, 60, 40, 255)), (250 - 420, 1700 - 1128))
fx = Image.new("RGBA", (270, 480)); d = ImageDraw.Draw(fx)
for _ in range(90):  # faíscas no choque
    a = r.uniform(0, 6.28); rr = r.uniform(3, 60); x, y = 140 + int(rr * math.cos(a)), 300 + int(rr * math.sin(a) * .8)
    d.rectangle([x, y, x + 1, y + 1], fill=r.choice(["#fff6c0", "#ffd84a", "#ff9a2a", "#ffffff"]))
for k in range(5): a = k * 1.25; d.line([(140, 300), (140 + int(28 * math.cos(a)), 300 + int(28 * math.sin(a)))], fill="#fff6c0", width=1)
big.alpha_composite(fx.resize((1080, 1920), Image.NEAREST))
dd = ImageDraw.Draw(big); dd.fontmode = "1"
def txt(s, y, size, col):
    f = ImageFont.truetype(os.path.join(H, "..", "voz", "Silk-Bold.ttf"), size); w = dd.textlength(s, font=f); x = (1080 - w) / 2
    for ox in range(-12, 13, 6):
        for oy in range(-12, 13, 6): dd.text((x + ox, y + oy), s, font=f, fill="#000")
    dd.text((x + 10, y + 10), s, font=f, fill="#000"); dd.text((x, y), s, font=f, fill=col)
txt("FREDDY", 110, 170, "#d09a5a"); txt("VS", 300, 120, "#ffffff"); txt("FOXY", 440, 190, "#e0402e")
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf", 40); w = dd.textlength("heitorzinxp", font=f); dd.text(((1080 - w) / 2, 1830), "heitorzinxp", font=f, fill=(210, 200, 185))
big.convert("RGB").save(os.path.join(H, "thumb_fvf.png")); big.convert("RGB").resize((360, 640), Image.LANCZOS).save("/tmp/claude-0/s/503472244315/scratchpad/tf.png"); print("ok")
