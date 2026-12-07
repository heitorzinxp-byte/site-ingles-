from chars_mg import *
from PIL import ImageFont
F = ImageFont.truetype("/tmp/claude-0/s/503472244315/scratchpad/voz/Silk-Bold.ttf", 8)
sp = [("TOY FREDDY", toy("freddy")), ("TOY BONNIE", toy("bonnie", arm=2)), ("TOY CHICA", toy("chica", arm=5)), ("MANGLE", mangle()), ("BB", bb()), ("PUPPET", puppet())]
im = Image.new("RGBA", (6 * 140, 200 + 120), "#1a1e2c"); d = ImageDraw.Draw(im)
for i, (n, s) in enumerate(sp): im.alpha_composite(s, (i * 140, 0)); d.text((i * 140 + 70, 205), n, font=F, fill="#fff", anchor="mm")
cupcake(im, 40, 280, 1.4); cupcake(im, 100, 280, 1.4, eyes="worry", red=.5); cupcake(im, 160, 280, 1.4, 1.1, eyes="worry", red=1.)
d.text((100, 300), "CUPCAKE (normal > vermelho)", font=F, fill="#fff", anchor="mm")
socket(im, 240, 290, "circle"); socket(im, 280, 290, "tri"); plug(im, 330, 274); cable(im, [(330, 283), (350, 300), (380, 290)]); d.text((300, 300), "TOMADAS / PLUGUE", font=F, fill="#fff", anchor="mm")
pal = ["#1a1e2c", "#3a4a5e", "#6a7a8e", "#9aa8b8", "#f0c020", "#8a3ad8", "#e8408a", "#a8642a", "#f4f0f4", "#f05a90", "#0e0a14", "#ffffff"]
for i, c in enumerate(pal): d.rectangle([430 + i * 32, 262, 458 + i * 32, 290], fill=c, outline="#000")
d.text((620, 300), "PALETA (oficina + personagens)", font=F, fill="#fff", anchor="mm")
im.resize((im.width * 2, im.height * 2), Image.NEAREST).save("folha_mg.png"); print("ok")
