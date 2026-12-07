import os, sys, math
H = os.path.dirname(os.path.abspath(__file__)); sys.argv = sys.argv[:1]
from video_rf import *
im = CN.office(0, .6); dark(im, 70)
im.alpha_composite(Image.new("RGBA", im.size, (160, 0, 0, 60)))
gl = Image.new("RGBA", im.size); ImageDraw.Draw(gl).ellipse([20, 120, 250, 420], fill=(255, 60, 20, 110)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
P(im, SPR(foxy, 1.9, False, arm=WIND, jaw=22, eye="evil", tilt=5), 112, 560, br=False)
pp = parrot(1, 3).resize((64, 64), Image.NEAREST); im.alpha_composite(pp, (22, 222))
w = william(pose="scared", eyes="wide", mouth="open", sweat=True); P(im, w.resize((154, 220), Image.NEAREST), 218, 470, br=False)
d = ImageDraw.Draw(im)
for i, s_ in enumerate(("+1 Power", "60°", "Soundproof")): CN.tag(im, 14, 112 + i * 20, s_)
d.rounded_rectangle([170, 108, 258, 150], 6, fill="#100808", outline="#ff3a3a", width=2); d.rectangle([180, 120, 236, 138], outline="#ffffff", width=2); d.rectangle([236, 125, 240, 133], fill="#fff"); d.rectangle([183, 123, 188, 135], fill="#ff2a2a")
im.alpha_composite(VIG); bg = im.convert("RGB").resize((1080, 1920), Image.NEAREST); d = ImageDraw.Draw(bg); d.fontmode = "1"
f = ImageFont.truetype(SILK, 150); s_ = "HELP?"; w_ = d.textlength(s_, font=f); x = (1080 - w_) / 2
for ox in range(-12, 13, 6):
    for oy in range(-12, 13, 6): d.text((x + ox, 70 + oy), s_, font=f, fill="#000")
d.text((x, 70), s_, font=f, fill="#ffd820"); d.text((x, 70), "HELP", font=f, fill="#ffffff")
f2 = ImageFont.truetype(SILK, 44); d.text((860, 1855), "heitorzinxp", font=f2, fill="#ffffff", anchor="mm")
bg.save(os.path.join(H, "thumb.png")); print("ok")
