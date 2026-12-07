import math
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import video3 as V, chars3 as C
im = V.corr(140); V.dark(im, 70); d = ImageDraw.Draw(im)
L = Image.new("RGBA", (270, 480)); dl = ImageDraw.Draw(L); dl.polygon([(150, 0), (230, 0), (300, 420), (60, 420)], fill=(255, 220, 140, 45)); im.alpha_composite(L)
sp = C.spring(eyes="glow", tilt=6, arm=1); sp = sp.resize((224, 320), Image.NEAREST); sp = C.flip(sp)
g = Image.new("RGBA", (270, 480)); g.alpha_composite(sp, (128, 110)); gl = g.filter(ImageFilter.GaussianBlur(6)); a = gl.getchannel("A").point(lambda v: min(255, v * 2))
glow = Image.new("RGBA", (270, 480), (120, 255, 120, 0)); glow.putalpha(a.point(lambda v: v // 3)); im.alpha_composite(glow); im.alpha_composite(g)
for ex, ey in (): e = Image.new("RGBA", (270, 480)); ImageDraw.Draw(e).ellipse([ex - 10, ey - 10, ex + 10, ey + 10], fill=(255, 240, 160, 140)); im.alpha_composite(e.filter(ImageFilter.GaussianBlur(5)))
K = Image.new("RGBA", (270, 480)); V.FY = 470; V.trapped(K, 1.0, 58, 124, "o", "wide", "o", "wide", flag=True)
K = K.crop((0, 300, 190, 480)); K = K.resize((285, 270), Image.NEAREST); im.alpha_composite(K, (-40, 218))
for x, y in ((40, 236), (130, 226)): V.icon(im, "!", x, y, "#ff3030", 32)
V.cloud(im, 92, 170, 70, 260, 1.0, "D")
big = im.convert("RGB").resize((1080, 1920), Image.NEAREST); d = ImageDraw.Draw(big); d.fontmode = "1"; f = ImageFont.truetype(V.SILK, 112)
for i, (s, y, c) in enumerate((("WORST PLAN", 60, "#ffe040"), ("EVER!", 200, "#ff3a3a"))):
    w = d.textlength(s, font=f); x = (1080 - w) / 2
    for ox in range(-14, 15, 7):
        for oy in range(-14, 15, 7): d.text((x + ox, y + oy), s, font=f, fill="#000")
    d.text((x, y), s, font=f, fill=c)
big.save("thumb_sbj.png"); print("ok")
