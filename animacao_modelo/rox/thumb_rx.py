import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video_rx as VR
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from roxy_d import roxy
CN, C, CR = VR.CN, VR.C, VR.CR
im = VR.AR.crop((135, 0, 405, 480)).copy(); im.alpha_composite(Image.new("RGBA", im.size, (8, 0, 18, 140))); d = ImageDraw.Draw(im)
def glowc(col, box, blur=14):
    G = Image.new("RGBA", im.size); ImageDraw.Draw(G).ellipse(box, fill=col); im.alpha_composite(G.filter(ImageFilter.GaussianBlur(blur)))
glowc((255, 80, 210, 110), [0, 140, 150, 330]); glowc((255, 40, 30, 100), [120, 140, 270, 330])
def mirror(cx, top, mk, ok):
    w, h = 118, 132; x0 = cx - w // 2
    d.rounded_rectangle([x0 - 6, top - 6, x0 + w + 6, top + h + 6], 8, fill="#d8b040", outline="#6a4a00", width=2)
    d.rounded_rectangle([x0, top, x0 + w, top + h], 5, fill="#2a3a5a")
    s = CR.springtrap(makeup=mk, eyes="on", jaw=4 if ok else 10, tilt=0).crop((30, 0, 110, 80)).resize((w - 6, int((w - 6) * 1.0)), Image.NEAREST)
    im.alpha_composite(s, (x0 + 3, top + 14))
    for k in range(4): d.line([x0 + 8 + k * 3, top + 6, x0 + 30 + k * 3, top + 28], fill=(200, 230, 255, 60))
    G = Image.new("RGBA", im.size); g = ImageDraw.Draw(G)
    for i in range(7): g.ellipse([x0 - 9 + i * (w + 12) / 6, top - 12, x0 - 3 + i * (w + 12) / 6, top - 6], fill="#fff4b0")
    for j in range(1, 5): [g.ellipse([xx - 3, top - 9 + j * (h + 12) / 4, xx + 3, top - 3 + j * (h + 12) / 4], fill="#fff4b0") for xx in (x0 - 6, x0 + w + 6)]
    im.alpha_composite(G.filter(ImageFilter.GaussianBlur(3))); im.alpha_composite(G)
    mx, my = cx + 36, top + h - 6; G = Image.new("RGBA", im.size); g = ImageDraw.Draw(G)
    g.ellipse([mx - 22, my - 22, mx + 22, my + 22], fill="#20c040" if ok else "#e02020", outline="#ffffff", width=3)
    if ok: g.line([(mx - 11, my), (mx - 3, my + 9), (mx + 12, my - 10)], fill="#ffffff", width=6)
    else: g.line([mx - 10, my - 10, mx + 10, my + 10], fill="#ffffff", width=6); g.line([mx + 10, my - 10, mx - 10, my + 10], fill="#ffffff", width=6)
    im.alpha_composite(G)
mirror(68, 150, 1, True); mirror(202, 150, 2, False)
# os dois artistas embaixo, cada um com seu pincel
sc = 1.25
r = roxy(arm="brush", jaw=6, tilt=0).resize((int(140 * sc), int(200 * sc)), Image.NEAREST); im.alpha_composite(r, (66 - r.width // 2, 520 - int(188 * sc)))
hx, hy = 66 - r.width // 2 + 122 * sc, 520 - int(188 * sc) + 50 * sc; d = ImageDraw.Draw(im); d.line([hx, hy, hx + 10, hy - 14], fill="#3a2010", width=4); d.ellipse([hx + 7, hy - 18, hx + 13, hy - 12], fill="#e0186a", outline="#140a1e")
b = C.w_bonnie(arm=2, jaw=14, tilt=-6).transpose(Image.FLIP_LEFT_RIGHT).resize((int(140 * sc), int(200 * sc)), Image.NEAREST); bx0 = 206 - b.width // 2; im.alpha_composite(b, (bx0, 520 - int(188 * sc)))
hx, hy = bx0 + (140 - 114) * sc, 520 - int(188 * sc) + 44 * sc; d.line([hx, hy, hx - 10, hy - 16], fill="#3a2010", width=4); d.ellipse([hx - 13, hy - 20, hx - 7, hy - 14], fill="#30d040", outline="#140a1e")
for k in range(3): VR.sweat(d, 236 + k * 6, 300 + k * 10) if k == 0 else None
V = Image.new("RGBA", im.size); vg = ImageDraw.Draw(V)
for i in range(26): vg.rectangle([i, i, 269 - i, 479 - i], outline=(0, 0, 0, int(150 * (1 - i / 26))))
im.alpha_composite(V)
out = im.convert("RGB").resize((1080, 1920), Image.NEAREST); d = ImageDraw.Draw(out); d.fontmode = "1"
def T(s, y, size, col, x=None, sh="#2a0030"):
    f = ImageFont.truetype(VR.SILK, size); w = d.textlength(s, font=f); x = (1080 - w) / 2 if x is None else x - w / 2
    for o in range(1, 10): d.text((x + o, y + o), s, font=f, fill=sh)
    for ox in range(-8, 9, 4):
        for oy in range(-8, 9, 4): d.text((x + ox, y + oy), s, font=f, fill="#000")
    d.text((x, y), s, font=f, fill=col)
T("ROXANNE", 50, 130, "#ff7ae6"); f2 = ImageFont.truetype(VR.SILK, 120); wv, wb_ = d.textlength("VS ", font=f2), d.textlength("BONNIE", font=f2); x0 = (1080 - wv - wb_) / 2; T("VS", 230, 120, "#ffe040", x0 + d.textlength("VS", font=f2) / 2, "#5a3a00"); T("BONNIE", 230, 120, "#a88aff", x0 + wv + wb_ / 2)
out.save("/home/user/site-ingles-/entregas/thumb_roxanne.png"); print("ok")
