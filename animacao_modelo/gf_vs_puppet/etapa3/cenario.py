"""Etapa 3: salão principal em camadas + Prize Corner + prévia de parallax com luz piscando."""
import os, sys, math, random
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "etapa2"))
SPR = os.path.join(HERE, "..", "etapa2", "sprites")
OUT = os.path.join(HERE, "cenarios", "salao"); os.makedirs(OUT, exist_ok=True)
CW, CH, WW, FLOOR = 270, 480, 540, 330
C = dict(ceil="#0b0910", wall="#1d1826", wall2="#241e30", wain="#15111c", trim1="#2c2838", trim2="#77716a",
         cur="#5a1a24", cur2="#3b1018", cur3="#7a2a32", stage="#2a1c14", stage2="#3d2a1c", tile1="#1b1922", tile2="#6e6a62",
         hole="#08070b", crack="#0e0c12", cloth="#8d8a84", cloth2="#5f5c57", tbl="#2e2219", pst="#3a3346", pst2="#c49a32",
         spk="#17141c", spk2="#2b2733", wire="#0f0d14", tube="#cfe8ff", tube0="#3a4250", bal1="#7a2430", bal2="#2f4a78",
         bal3="#7a6a24", fg="#050408", hat="#3c6a9a", hat2="#9a3c6a", cup="#9b968c", sh="#07060b")
rnd = random.Random(3)
def RGBA(w, h): return Image.new("RGBA", (w, h), (0, 0, 0, 0))

# ---- FUNDO (parallax 0,5) ----
def fundo():
    im = RGBA(WW, CH); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, WW, 70], fill=C["ceil"]); d.rectangle([0, 70, WW, FLOOR], fill=C["wall"])
    for x in range(0, WW, 10): d.line([x, 70, x, 240], fill=C["wall2"])
    for x in range(0, WW, 8):  # faixa xadrez
        d.rectangle([x, 240, x+3, 243], fill=C["trim1"]); d.rectangle([x+4, 240, x+7, 243], fill=C["trim2"])
        d.rectangle([x+4, 244, x+7, 247], fill=C["trim1"]); d.rectangle([x, 244, x+3, 247], fill=C["trim2"])
    d.rectangle([0, 248, WW, FLOOR], fill=C["wain"])
    sx0, sx1 = 170, 370  # palco
    d.rectangle([sx0-6, 96, sx1+6, 104], fill=C["cur2"])
    for x in range(sx0, sx1, 10):
        d.rectangle([x, 104, x+9, 276], fill=C["cur"]); d.rectangle([x+6, 104, x+9, 276], fill=C["cur2"]); d.line([x+2, 104, x+2, 276], fill=C["cur3"])
    for x in range(sx0-6, sx1+6, 12): d.polygon([(x, 104), (x+12, 104), (x+6, 114)], fill=C["cur2"])
    d.rectangle([sx0-10, 276, sx1+10, 300], fill=C["stage2"]); d.rectangle([sx0-10, 290, sx1+10, 300], fill=C["stage"])
    for x in range(sx0-6, sx1+8, 16): d.rectangle([x, 278, x+1, 279], fill="#f3d27a")  # lâmpadas
    for px, pyy, w in ((52, 128, 44), (440, 140, 40), (110, 160, 30)):  # cartazes rasgados
        d.rectangle([px, pyy, px+w, pyy+w*4//3], fill=C["pst"]); d.ellipse([px+w//4, pyy+8, px+3*w//4, pyy+8+w//2], fill=C["pst2"])
        d.rectangle([px+w//3, pyy+4, px+2*w//3, pyy+9], fill="#3b2052")
        d.polygon([(px+w, pyy+w*4//3), (px+w-9, pyy+w*4//3), (px+w, pyy+w*4//3-11)], fill=C["wall"])
    for sxp in (sx0-34, sx1+12):  # caixas de som
        d.rectangle([sxp, 236, sxp+22, 276], fill=C["spk"])
        for cy in (246, 264): d.ellipse([sxp+5, cy-6, sxp+17, cy+6], fill=C["spk2"]); d.ellipse([sxp+9, cy-2, sxp+13, cy+2], fill=C["spk"])
    for x in (60, 200, 340, 480): d.rectangle([x, 38, x+50, 42], fill=C["tube0"])  # fluorescentes (apagadas)
    for x0 in (20, 150, 300, 430):  # fios caídos
        pts = [(x0 + i*6, 70 + int(18 * math.sin(i / 5 * math.pi))) for i in range(11)]
        d.line(pts, fill=C["wire"], width=2); d.line([pts[-1], (pts[-1][0]+3, pts[-1][1]+40)], fill=C["wire"])
    return im

# ---- MEIO (1,0): piso danificado, mesas, balões, objetos ----
def meio():
    im = RGBA(WW, CH); d = ImageDraw.Draw(im)
    for y in range(FLOOR, CH, 12):
        for x in range(0, WW, 12):
            c = C["tile2"] if ((x//12) + (y//12)) % 2 else C["tile1"]
            if rnd.random() < 0.05: c = C["hole"]
            d.rectangle([x, y, x+11, y+11], fill=c)
    for _ in range(14):
        x, y = rnd.randrange(WW), rnd.randrange(FLOOR+6, CH)
        d.line([x, y, x + rnd.randint(-14, 14), y + rnd.randint(2, 8)], fill=C["crack"])
    for x in range(0, WW, 1):  # sujeira (pontos de poeira)
        if rnd.random() < 0.4: d.point((x, rnd.randrange(FLOOR, CH)), fill="#3a3540")
    return im

def mesa(d, x, y, balloon=None):
    d.rectangle([x-26, y-4, x+26, y+12], fill=C["cloth"]); d.rectangle([x-26, y+8, x+26, y+12], fill=C["cloth2"])
    for k in range(-24, 26, 6): d.rectangle([x+k, y+12, x+k+2, y+15], fill=C["cloth2"])
    d.rectangle([x-22, y+16, x-20, y+34], fill=C["tbl"]); d.rectangle([x+20, y+16, x+22, y+34], fill=C["tbl"])
    d.polygon([(x-14, y-4), (x-10, y-16), (x-6, y-4)], fill=C["hat"]); d.ellipse([x+4, y-6, x+14, y-2], fill=C["cup"])
    if balloon:
        bx, by = x + 18, y - 70
        d.line([(x+16, y-2), (bx, by+14)], fill="#6b6560"); d.ellipse([bx-8, by-10, bx+8, by+12], fill=C[balloon])
        d.point((bx-4, by-5), fill="#d8d0c8")

def mesas():
    im = RGBA(WW, CH); d = ImageDraw.Draw(im)
    for x, y, b in ((60, 352, "bal1"), (470, 360, "bal2"), (250, 420, "bal3")): mesa(d, x, y, b)
    for x, y in ((120, 450), (380, 440), (300, 360)):  # cadeiras caídas/objetos
        d.rectangle([x, y, x+16, y+3], fill=C["tbl"]); d.rectangle([x+2, y-14, x+4, y], fill=C["tbl"])
    return im

# ---- FRENTE (1,4): silhuetas próximas ----
def frente():
    w = 680; im = RGBA(w, CH); d = ImageDraw.Draw(im)
    d.rectangle([20, 380, 110, 394], fill=C["fg"]); d.rectangle([20, 300, 32, CH], fill=C["fg"]); d.rectangle([98, 394, 110, CH], fill=C["fg"])
    d.rectangle([380, 420, 520, 436], fill=C["fg"]); d.rectangle([400, 436, 412, CH], fill=C["fg"]); d.rectangle([488, 436, 500, CH], fill=C["fg"])
    d.line([(560, 0), (580, 60), (572, 120)], fill=C["fg"], width=3)
    d.ellipse([600, 120, 640, 168], fill=C["fg"]); d.line([(620, 168), (630, 260)], fill=C["fg"])
    return im

# ---- LUZ: escuridão em degraus + brilhos coloridos ----
def luz(fluor_on=True, k=0):
    im = RGBA(CW, CH); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, CW, CH], fill=(4, 3, 8, 120))
    def glow(cx, cy, r, col, steps=3, a=40):
        for i in range(steps, 0, -1):
            rr = r * i // steps; d.ellipse([cx-rr, cy-rr//2, cx+rr, cy+rr//2], fill=col + (a,))
    glow(135, 200, 150, (120, 20, 30), 3, 22)          # vermelho do palco
    glow(70, 440, 90, (40, 70, 140), 3, 26)            # reflexo azul no piso
    if fluor_on:
        d.polygon([(110, 40), (160, 40), (250, 404), (20, 404)], fill=(200, 230, 255, 22))
        for rx, ry, a in ((118, 16, 18), (90, 11, 16), (56, 7, 18)): d.ellipse([135-rx, 402-ry, 135+rx, 402+ry], fill=(210, 235, 255, a))  # poça de luz no chão
    return im

def prize_corner():
    im = Image.new("RGBA", (CW, CH), C["ceil"]); d = ImageDraw.Draw(im)
    d.rectangle([40, 90, 230, FLOOR], fill="#121a2c"); d.rectangle([40, 90, 230, 96], fill="#1d2a44")
    for y in (150, 200, 250):
        d.rectangle([60, y, 210, y+4], fill="#2a3550")
        for x in range(66, 206, 22):
            col = rnd.choice(["#7a2430", "#2f4a78", "#7a6a24", "#3b2052"])
            d.rectangle([x, y-14, x+14, y], fill=col); d.rectangle([x+6, y-14, x+8, y], fill="#d8d0c8")
    d.rectangle([110, 270, 160, 330], fill="#1a1622"); d.rectangle([112, 272, 158, 300], fill="#2b4a78")  # caixa de presente grande
    d.rectangle([132, 272, 138, 330], fill="#d8d0c8")
    for y in range(FLOOR, CH, 12):
        for x in range(0, CW, 12): d.rectangle([x, y, x+11, y+11], fill="#1b1922" if ((x+y)//12) % 2 else "#4c5060")
    ov = RGBA(CW, CH); ImageDraw.Draw(ov).polygon([(135, 90), (40, FLOOR + 40), (230, FLOOR + 40)], fill=(60, 110, 200, 34)); im.alpha_composite(ov)
    return im

layers = dict(fundo=fundo(), meio=meio(), mesas=mesas(), frente=frente())
for n, im in layers.items(): im.save(os.path.join(OUT, f"{n}.png"))
for i, on in enumerate((True, False)): luz(on).save(os.path.join(OUT, f"luz_{'acesa' if on else 'apagada'}.png"))
pc = os.path.join(HERE, "cenarios", "prize_corner"); os.makedirs(pc, exist_ok=True); prize_corner().save(os.path.join(pc, "prize_corner.png"))

# ---- prévia: pan da câmera com parallax, personagens e luz falhando ----
def spr(path, flip=False):
    im = Image.open(path).convert("RGBA")
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
gf = spr(os.path.join(SPR, "golden_freddy", "idle", "f00.png"), True)
gf_eyes = spr(os.path.join(SPR, "golden_freddy", "inclina_cabeca", "f03.png"), True)
pp = [spr(os.path.join(SPR, "puppet", "idle", f"f{i:02d}.png")) for i in range(4)]
frames, N = [], 48
for f in range(N):
    k = f / (N - 1); e = k * k * (3 - 2 * k); cam = int(round(e * (WW - CW)))
    im = Image.new("RGBA", (CW, CH), C["ceil"])
    im.alpha_composite(layers["fundo"].crop((cam // 2, 0, cam // 2 + CW, CH)))
    im.alpha_composite(layers["meio"].crop((cam, 0, cam + CW, CH)))
    im.alpha_composite(layers["mesas"].crop((cam, 0, cam + CW, CH)))
    for spr_im, wx, wy in ((pp[(f // 2) % 4], 150, 392), (gf_eyes if f > 36 else gf, 400, 388)):
        x = wx - cam - 70
        ImageDraw.Draw(im).ellipse([x+30, wy-4, x+110, wy+4], fill=C["sh"])
        im.alpha_composite(spr_im, (x, wy - 188)) if -140 < x < CW else None
    on = not (f in (14, 15, 30, 31, 33))
    im.alpha_composite(luz(on))
    if on: [ImageDraw.Draw(im).rectangle([x - cam // 2, 38, x - cam // 2 + 50, 42], fill=C["tube"]) for x in (60, 200, 340, 480)]
    else: im.alpha_composite(Image.new("RGBA", (CW, CH), (0, 0, 0, 110)))
    fr = layers["frente"].crop((int(cam * 1.4), 0, int(cam * 1.4) + CW, CH)); im.alpha_composite(fr)
    frames.append(im.convert("RGB").resize((CW * 2, CH * 2), Image.NEAREST))
prev = os.path.join(HERE, "cenarios", "previa_parallax.gif")
frames[0].save(prev, save_all=True, append_images=frames[1:], duration=83, loop=0)
frames[40].save(os.path.join(HERE, "cenarios", "quadro_exemplo.png"))
# camadas lado a lado (referência)
ref = Image.new("RGB", (WW, CH * 2 + 10), "#000"); ref.paste(layers["fundo"], (0, 0), layers["fundo"])
mm = Image.new("RGBA", (WW, CH), (0, 0, 0, 0)); mm.alpha_composite(layers["meio"]); mm.alpha_composite(layers["mesas"])
ref.paste(mm, (0, CH + 10), mm); ref.save(os.path.join(HERE, "cenarios", "camadas.png"))
print("ok")
