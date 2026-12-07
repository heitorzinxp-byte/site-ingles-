from PIL import Image, ImageDraw, ImageFilter, ImageFont
import chars4 as C, video4 as V
im = V.office(135, 0, 0, [], []); V.V.dark(im, 120)
def big(s, sc, x, y, glow=None):
    s = s.resize((int(140 * sc), int(200 * sc)), Image.NEAREST)
    if glow:
        g = Image.new("RGBA", (270, 480)); g.alpha_composite(s, (int(x - 70 * sc), int(y - 188 * sc))); a = g.getchannel("A").filter(ImageFilter.GaussianBlur(5))
        gl = Image.new("RGBA", (270, 480), glow); gl.putalpha(a.point(lambda v: v // 2)); im.alpha_composite(gl)
    im.alpha_composite(s, (int(x - 70 * sc), int(y - 188 * sc)))
big(C.classic("bonnie", arm=2, jaw=10, eyes="glow"), 1.25, 52, 420, (140, 90, 255, 0)); big(C.flip(C.classic("chica", arm=2, jaw=10, eyes="glow")), 1.25, 222, 420, (255, 220, 60, 0))
big(C.gfreddy(arm=1, crouch=2, low=True), 1.45, 136, 470, (60, 230, 220, 0)); big(C.flip(C.gregory(arms="cam", eyes="wide", mouth="open")), 1.6, 88, 478)
fl = Image.new("RGBA", (270, 480)); ImageDraw.Draw(fl).ellipse([20, 330, 80, 390], fill=(200, 240, 255, 200)); im.alpha_composite(fl.filter(ImageFilter.GaussianBlur(8)))
d = ImageDraw.Draw(im)

B = im.convert("RGB").resize((1080, 1920), Image.NEAREST); d = ImageDraw.Draw(B); d.fontmode = "1"
def txt(s, y, sz, col, x=None):
    f = ImageFont.truetype(V.SILK, sz); w = d.textlength(s, font=f); x = (1080 - w) / 2 if x is None else x
    for ox in range(-12, 13, 6):
        for oy in range(-12, 13, 6): d.text((x + ox, y + oy), s, font=f, fill="#000")
    d.text((x, y), s, font=f, fill=col)
txt("FREDDY", 50, 150, "#f09a34"); txt("& GREGORY", 210, 84, "#6a9aff"); txt("VS", 320, 120, "#ffffff"); txt("BONNIE", 450, 130, "#8a6ae0"); txt("& CHICA", 590, 84, "#f0d040")
txt("5:59 AM", 1780, 96, "#ff4040")
B.save("thumb_gfg.png"); print("ok")
