import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video_rx as VR
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from roxy_d import roxy
CN, C = VR.CN, VR.C
im = VR.AR.crop((135, 0, 405, 480)).copy(); im.alpha_composite(Image.new("RGBA", im.size, (10, 0, 20, 110)))
G = Image.new("RGBA", im.size); g = ImageDraw.Draw(G); g.polygon([(0, 480), (0, 120), (190, 480)], fill=(255, 58, 208, 60)); g.polygon([(270, 120), (270, 480), (140, 480)], fill=(255, 30, 30, 50)); im.alpha_composite(G.filter(ImageFilter.GaussianBlur(6)))
L = Image.new("RGBA", im.size); ImageDraw.Draw(L).ellipse([20, 170, 220, 470], fill=(255, 240, 255, 60)); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(20)))
sc = 1.55
def big(**kw): s = roxy(**kw); return s.resize((int(140 * sc), int(200 * sc)), Image.NEAREST)
n, b = big(arm="rock", jaw=6), big(broken=True, arm="rock", jaw=10)
hw = n.width // 2 + 8; n.paste(b.crop((hw, 0, b.width, b.height)), (hw, 0))
d = ImageDraw.Draw(n); d.line([hw, 0, hw, n.height], fill=(90, 230, 255, 200))
wb = C.w_bonnie(arm=1, jaw=14, lean=-8); wb = VR.flip(wb) if hasattr(VR, "flip") else wb.transpose(Image.FLIP_LEFT_RIGHT); wb = wb.resize((int(140 * 1.2), int(200 * 1.2)), Image.NEAREST)
im.alpha_composite(wb, (150, 470 - int(188 * 1.2)))
VR.burst(im, 196, 250, .45, "#ffffff", 70); VR.burst(im, 196, 250, .35, "#ffe040", 46)
im.alpha_composite(n, (100 - n.width // 2, 474 - int(188 * sc)))
bb = VR.SPR(C.bb, .7, arms="up", mouth="open", balloon=False); im.alpha_composite(bb, (6, 480 - int(188 * .7) + 4)); CN.toolkit(ImageDraw.Draw(im), 70, 474, True)
d = ImageDraw.Draw(im)
for k in range(5): a = math.pi * (1.1 + k * .2); CN.star(d, 100 + 70 * math.cos(a) + 35, 150 + 26 * math.sin(a) + 10, 11, "#ffe040", "#8a6a00", 1)
out = im.convert("RGB").resize((1080, 1920), Image.NEAREST); d = ImageDraw.Draw(out); d.fontmode = "1"
def T(s, y, size, col, x=None):
    f = ImageFont.truetype(VR.SILK, size); w = d.textlength(s, font=f); x = (1080 - w) / 2 if x is None else x
    for ox in range(-10, 11, 5):
        for oy in range(-10, 11, 5): d.text((x + ox, y + oy), s, font=f, fill="#000")
    d.text((x, y), s, font=f, fill=col)
T("ROXANNE", 70, 150, "#ff6ae0"); T("VS", 240, 120, "#ffe040"); T("BONNIE", 380, 150, "#9a7ae8")
T("POW!", 860, 96, "#ffe040", 640)
out.save("/home/user/site-ingles-/entregas/thumb_roxanne.png"); print("ok")
