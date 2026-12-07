import sys; sys.argv = ["x"]
import video_ff2 as V; from video_ff2 import *
from PIL import ImageEnhance
V.burst = lambda *a, **k: None
im = V.VF.render(34.1).convert("RGBA")
im = ImageEnhance.Color(im.convert("RGB")).enhance(1.3).convert("RGBA"); im = ImageEnhance.Contrast(im.convert("RGB")).enhance(1.1).convert("RGBA")
vg = Image.new("L", im.size, 0); ImageDraw.Draw(vg).ellipse([-300, 200, 1380, 2000], fill=255); vg = vg.filter(ImageFilter.GaussianBlur(160))
im = Image.composite(im, Image.new("RGBA", im.size, (10, 0, 20, 255)), vg)
d = ImageDraw.Draw(im); f = ImageFont.truetype(V3.SILK, 150); f2 = ImageFont.truetype(V3.SILK, 130)
def T(xy, s, fn, col, rot=0):
    L = Image.new("RGBA", (1080, 320)); g = ImageDraw.Draw(L)
    g.text((540, 160), s, font=fn, fill="#000", anchor="mm", stroke_width=22, stroke_fill="#000"); g.text((540, 150), s, font=fn, fill=col, anchor="mm", stroke_width=12, stroke_fill="#1a0028")
    L = L.rotate(rot, Image.BICUBIC); im.alpha_composite(L, (xy[0] - 540, xy[1] - 160))
T((540, 420), "BON-BON", f, "#5a8cff", 3); T((560, 590), "?!", f2, "#ffe040", -4)
im.convert("RGB").save("thumb_ff.png"); print("ok")
