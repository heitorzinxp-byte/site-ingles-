"""Rockstar Foxy — Etapa 2: escritório 270x480 + props."""
import math, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from chars_rf import foxy, parrot, william, musicman
W, H = 270, 480; FY = 340
SILK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "voz", "Silk-Bold.ttf")
def F(s):
    try: return ImageFont.truetype(SILK, s)
    except Exception: return ImageFont.load_default()
def star(d, x, y, r, c):
    d.polygon([(x + r * (1 if i % 2 == 0 else .45) * math.sin(i * math.pi / 5), y - r * (1 if i % 2 == 0 else .45) * math.cos(i * math.pi / 5)) for i in range(10)], fill=c)
def office(t=0, lamp=1.0):
    im = Image.new("RGBA", (W, H), "#120c14"); d = ImageDraw.Draw(im); r = random.Random(3)
    for x in range(0, W, 18): d.rectangle([x, 40, x + 17, FY], fill="#1e1620" if (x // 18) % 2 else "#221a24"); d.line([x, 40, x, FY], fill="#140e16")
    for _ in range(260): x, y = r.randint(0, W), r.randint(40, FY); d.point((x, y), fill=r.choice(["#2c2230", "#0e0a10", "#3a2a2a"]))
    d.rectangle([0, 0, W, 40], fill="#0a080c"); [d.line([0, y, W, y], fill="#1a141c") for y in (12, 26)]
    for s, cx in ((-1, 40), (1, 230)):  # dutos
        for k in range(6): d.ellipse([cx - 26, 6 + k * 6, cx + 26, 18 + k * 6], fill="#3a1818" if k % 2 else "#5a2222", outline="#1a0808")
    d.line([(0, 30)] + [(x, 30 + 10 * math.sin(x / 43 * math.pi) ** 2) for x in range(0, W, 9)], fill="#2a2a30")  # varal de estrelas
    for x in range(6, W, 18): star(d, x, 33 + 10 * math.sin(x / 43 * math.pi) ** 2, 3, "#d8d8e0" if (x + int(t * 8)) % 3 else "#ffffff")
    d.line([135, 0, 135, 20], fill="#303030"); d.chord([123, 14, 147, 30], 180, 360, fill="#2a2a2a")
    gl = Image.new("RGBA", (W, H)); g = ImageDraw.Draw(gl); g.polygon([(126, 22), (144, 22), (200, FY), (70, FY)], fill=(255, 220, 150, int(34 * lamp))); g.ellipse([127, 18, 143, 28], fill=(255, 240, 200, int(255 * lamp)))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(3)))
    d.rectangle([6, 120, 66, FY], fill="#2a2e36", outline="#0a0a0e")  # porta
    for y in range(120, FY, 14): d.polygon([(6, y), (16, y), (6, y + 10)], fill="#e8b818"); d.polygon([(56, y), (66, y), (66, y + 10)], fill="#e8b818")
    [d.point((x, y), fill="#4a4e58") for x in (20, 52) for y in range(134, FY, 20)]; d.polygon([(36, 200), (44, 214), (28, 214)], outline="#c8c8c8")
    d.rectangle([14, 98, 58, 112], fill="#2a0606", outline="#0a0000"); d.text((18, 100), "EXIT", font=F(8), fill="#ff3030")
    d.rectangle([84, 60, 186, 130], fill="#2c2420", outline="#0e0806")  # pôster
    d.rectangle([88, 64, 182, 126], fill="#3a4a2a"); [star(d, 100 + i * 20, 78 + (i % 2) * 30, 5, "#e8e0a0") for i in range(5)]; d.ellipse([118, 84, 152, 118], fill="#4a6a30"); d.ellipse([126, 92, 144, 108], fill="#6a8a40")
    for i, c in enumerate(("#a02040", "#5a2a9a", "#2a5ab0")): x = 218 + i * 14; d.line([x, 120 + i * 6, x + 2, 170], fill="#606060"); d.ellipse([x - 9, 96 + i * 6, x + 9, 122 + i * 6], fill=c); d.ellipse([x - 5, 100 + i * 6, x - 1, 106 + i * 6], fill="#ffffff")
    d.polygon([(206, 50), (226, 50), (216, 34)], fill="#d8a820", outline="#2a1a00"); d.text((214, 41), "!", font=F(8), fill="#000")
    for y in range(FY, H, 12):  # chão xadrez em perspectiva
        for x in range(-12, W, 12): d.rectangle([x + (6 if (y // 12) % 2 else 0), y, x + 11 + (6 if (y // 12) % 2 else 0), y + 11], fill="#d8d4cc" if ((x + y) // 12) % 2 else "#1a1618")
    d.line([0, FY, W, FY], fill="#000", width=2)
    return im
def chair(im, x, y):  # cadeira giratória (assento em y)
    d = ImageDraw.Draw(im); d.rounded_rectangle([x - 26, y - 62, x + 26, y - 4], 8, fill="#2a2a34", outline="#0a0a0e"); d.line([x - 20, y - 56, x - 20, y - 10], fill="#40404c")
    d.rounded_rectangle([x - 30, y - 6, x + 30, y + 6], 4, fill="#33333e", outline="#0a0a0e"); d.rectangle([x - 3, y + 6, x + 3, y + 24], fill="#5a5a64")
    for s in (-1, 0, 1): d.line([x, y + 24, x + s * 22, y + 32], fill="#3a3a44", width=3); d.ellipse([x + s * 22 - 3, y + 30, x + s * 22 + 3, y + 36], fill="#101010")
def fan(im, x, y, t, on=True):
    d = ImageDraw.Draw(im); d.rectangle([x - 4, y + 18, x + 4, y + 34], fill="#2a2a30"); d.ellipse([x - 16, y + 32, x + 16, y + 40], fill="#1a1a20")
    d.ellipse([x - 22, y - 22, x + 22, y + 22], fill="#0e0e12", outline="#3a3a44", width=2); a0 = t * 40 if on else .3
    for k in range(3): a = a0 + k * 2.09; d.polygon([(x, y), (x + 18 * math.cos(a - .35), y + 18 * math.sin(a - .35)), (x + 18 * math.cos(a + .35), y + 18 * math.sin(a + .35))], fill="#4a4a54")
    for r in (8, 14, 20): d.ellipse([x - r, y - r, x + r, y + r], outline="#2a2a30")
    d.ellipse([x - 4, y - 4, x + 4, y + 4], fill="#6a6a74")
def desk(im, t=0, fan_on=True):
    d = ImageDraw.Draw(im); y = 360
    d.polygon([(-10, y), (W + 10, y), (W + 10, y + 12), (-10, y + 12)], fill="#3a2a22"); d.rectangle([-10, y + 12, W + 10, H], fill="#241812"); d.line([-10, y, W + 10, y], fill="#6a4a38", width=2)
    for x in (30, 240): d.rectangle([x - 14, y + 30, x + 14, H], fill="#1a100c")
    d.polygon([(60, y - 2), (112, y - 8), (118, y + 6), (64, y + 10)], fill="#e8e4dc", outline="#9a968e"); [d.line([70, y + k * 3 - 2, 108, y + k * 3 - 6], fill="#9a9aa8") for k in range(4)]
    d.rectangle([224, y - 34, 240, y + 2], fill="#e8e8f0"); [d.line([224, y - 30 + k * 8, 240, y - 34 + k * 8], fill="#2a5ab0", width=3) for k in range(5)]; d.line([234, y - 34, 240, y - 52], fill="#e0e0e0", width=2)
    d.ellipse([132, y - 8, 152, y + 2], fill="#c8c8d0"); d.ellipse([136, y - 18, 150, y - 4], fill="#d8d8e0"); d.ellipse([150, y - 14, 166, y - 2], fill="#c0c0c8")  # pompons
    d.rectangle([178, y - 4, 216, y + 2], fill="#2a2a30"); d.ellipse([170, y - 8, 182, y + 4], fill="#3a3a44")  # microfone
    fan(im, 40, y - 70, t, fan_on)
def hud(im, power, temp, noise=0.2):
    d = ImageDraw.Draw(im); col = "#ff4040" if power < 5 else "#ffffff"
    d.text((10, 410), f"{int(power)}", font=F(16), fill=col); px = 14 + 13 * len(str(int(power))); d.ellipse([px, 413, px + 3, 416], outline=col); d.ellipse([px + 6, 422, px + 9, 425], outline=col); d.line([px + 9, 412, px, 426], fill=col, width=2); d.rectangle([10, 432, 80, 440], fill="#101010", outline="#5a5a5a"); d.rectangle([11, 433, 11 + 68 * power / 100, 439], fill="#f0e8b0")
    d.text((10, 444), "usage", font=F(8), fill="#d0d0d0"); d.rectangle([10, 456, 80, 462], fill="#101010", outline="#5a5a5a"); d.rectangle([11, 457, 11 + 68 * noise, 461], fill="#d04040")
    d.text((10, 465), "noise", font=F(8), fill="#d0d0d0"); tc = "#ff3a3a" if temp > 90 else "#60c0ff"; d.text((206, 450), f"{int(temp)}", font=F(16), fill=tc); d.ellipse([254, 450, 259, 455], outline=tc, width=2)
def cold_wave(im, p):  # onda azul atravessando (p 0..1)
    L = Image.new("RGBA", (W, H)); g = ImageDraw.Draw(L); x = -60 + p * (W + 120)
    for k in range(4): g.arc([x - 80 - k * 16, 120, x + 40 - k * 16, 420], -60, 60, fill=(120, 200, 255, 200 - k * 45), width=6 - k)
    for i in range(14): yy = 140 + i * 20; g.text((x - 30 - (i % 3) * 12, yy), "*", fill=(220, 240, 255, 220))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(1)))
def silence(im, x, y, a=1.0):  # ícone de alto-falante cortado
    d = ImageDraw.Draw(im); d.rectangle([x - 10, y - 5, x - 4, y + 5], fill="#ffffff"); d.polygon([(x - 4, y - 5), (x + 4, y - 12), (x + 4, y + 12), (x - 4, y + 5)], fill="#ffffff")
    d.ellipse([x - 16, y - 18, x + 16, y + 18], outline="#ff3a3a", width=3); d.line([x - 11, y + 13, x + 11, y - 13], fill="#ff3a3a", width=3)
def tag(im, x, y, txt):
    deg = txt.endswith("°"); txt = txt.rstrip("°")  # balão de “ajuda” estilo UCN
    d = ImageDraw.Draw(im); w = 10 + 7 * len(txt); d.rectangle([x, y, x + w, y + 16], fill="#2a3436", outline="#d0dce0"); d.text((x + 5, y + 3), txt, font=F(8), fill="#ffffff")
    if deg: q = x + 6 + 7 * len(txt); d.ellipse([q, y + 3, q + 3, y + 6], outline="#ffffff")
if __name__ == "__main__":
    im = office(0)
    mm = musicman(); im.alpha_composite(mm.resize((100, 110), Image.NEAREST), (166, 214))
    fx = foxy("hero", 14); im.alpha_composite(fx, (-6, 162))
    chair(im, 150, 330); w = william("sit", "on", "flat", True); im.alpha_composite(w.resize((112, 160), Image.NEAREST), (94, 196))
    p = parrot(); im.alpha_composite(p, (100, 214))
    desk(im, 0.1); cold_wave(im, .55); silence(im, 216, 200); [tag(im, 150, 70 + i * 20, s) for i, s in enumerate(("+1 Power", "60°", "Soundproof"))]
    hud(im, 1, 120, .7)
    im.convert("RGB").resize((W * 4, H * 4), Image.NEAREST).save("cen.png"); print("ok")
