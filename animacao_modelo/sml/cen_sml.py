"""Etapa 2: complexo de manutenção abandonado (mundo 480x320, câmera vertical 180x320 que percorre o salão)."""
import math, random
from PIL import Image, ImageDraw, ImageFilter
WW, WH, FLOOR = 480, 320, 252
COL = (206, 274)  # coluna central (x0, x1)
DUCTS = {"alto_esq": (88, 104), "baixo": (150, 232), "alto_dir": (320, 86), "porta": (400, 0)}
LEVER = (358, 184); DOOR = (388, 470)  # alavanca / compartimento (x0,x1)
def lamps(t):  # lâmpadas de emergência com piscar irregular (determinístico)
    out = []
    for i, (x, y) in enumerate(((60, 40), (240, 30), (420, 44))):
        k = (math.sin(t * (3.1 + i)) + math.sin(t * (7.3 + i * 2.1))) * .5; out.append((x, y, 0. if k < -.75 else (.55 if k < -.4 else 1.)))
    return out
_BASE = {}
def base():
    if "b" in _BASE: return _BASE["b"]
    im = Image.new("RGBA", (WW, WH), "#0b0d12"); d = ImageDraw.Draw(im); r = random.Random(3)
    for x in range(0, WW, 24):  # parede de placas
        for y in range(48, FLOOR, 32): d.rectangle([x, y, x + 23, y + 31], fill="#161a22", outline="#0c0e14"); [d.point((x + a, y + b), fill="#2a303c") for a in (3, 20) for b in (3, 28)]
    for x in range(0, WW, 6): d.point((x, 47), fill="#20242e")
    for x in range(0, WW, 60): d.rectangle([x, 0, x + 6, 48], fill="#1c1a1a", outline="#0a0808"); d.line([x + 1, 0, x + 1, 48], fill="#3a3430")  # vigas
    d.rectangle([0, 14, WW, 20], fill="#24201e", outline="#0a0808"); d.line([0, 15, WW, 15], fill="#4a3e34")
    for y, c in ((26, "#5a2a1a"), (34, "#3a3a44")):  # canos enferrujados
        d.rectangle([0, y, WW, y + 5], fill=c, outline="#0a0808"); d.line([0, y + 1, WW, y + 1], fill="#8a5a3a" if c == "#5a2a1a" else "#5a5a68")
        for x in range(30, WW, 70): d.rectangle([x, y - 1, x + 4, y + 6], fill="#2a2a30")
    for (x, y) in ((DUCTS["alto_esq"]), (DUCTS["alto_dir"])):  # dutos retangulares com grade solta
        d.rectangle([x - 18, y - 12, x + 18, y + 12], fill="#2a2e38", outline="#06070a"); d.rectangle([x - 14, y - 9, x + 14, y + 9], fill="#050608")
        for k in range(-12, 14, 4): d.line([x + k, y - 9, x + k + (3 if x > 200 else 0), y + 9], fill="#4a505c")
    d.line([DUCTS["alto_esq"][0] - 18, 116, 20, 116], fill="#2a2e38", width=8); d.line([DUCTS["alto_dir"][0] + 18, 92, WW, 92], fill="#2a2e38", width=8)
    x, y = DUCTS["baixo"]; d.rectangle([x - 16, y - 18, x + 16, FLOOR], fill="#2a2e38", outline="#06070a"); d.rectangle([x - 12, y - 14, x + 12, FLOOR], fill="#040506")
    d.polygon([(x + 12, y - 14), (x + 26, y - 6), (x + 26, y + 12), (x + 12, y + 4)], fill="#3a404c", outline="#06070a")  # grade solta pendurada
    for sx in (10, 62):  # prateleiras: peças e fantasias velhas
        d.rectangle([sx, 120, sx + 48, FLOOR], outline="#3a3028"); 
        for y in (140, 176, 212, 248): d.rectangle([sx, y, sx + 48, y + 3], fill="#4a3c30", outline="#1a1410")
        for y in (140, 176, 212):
            for k in range(3):
                c = r.choice(("#6a2a8a", "#c8a020", "#7a4a20", "#2a2a30", "#8a8a96")); px = sx + 4 + k * 15
                if r.random() < .5: d.ellipse([px, y - 12, px + 11, y], fill=c, outline="#0a0808"); d.point((px + 3, y - 7), fill="#0a0a0a"); d.point((px + 7, y - 7), fill="#0a0a0a")  # cabeças de mascote
                else: d.rectangle([px, y - 7, px + 10, y], fill=c, outline="#0a0808")
    for mx, c in ((128, "#7a5a9a"), (176, "#3a6a8a")):  # manequins de mascote com fantasias
        d.ellipse([mx - 9, 168, mx + 9, 186], fill=c, outline="#0a0808"); d.ellipse([mx - 4, 174, mx - 1, 177], fill="#0a0a0a"); d.ellipse([mx + 1, 174, mx + 4, 177], fill="#0a0a0a")
        d.rounded_rectangle([mx - 12, 186, mx + 12, 224], 4, fill=c, outline="#0a0808"); d.line([mx, 224, mx, FLOOR], fill="#3a3a40", width=3); d.line([mx - 8, FLOOR, mx + 8, FLOOR], fill="#3a3a40", width=2)
    x0, x1 = COL  # coluna central quadrada + passarelas estreitas
    d.rectangle([x0, 0, x1, FLOOR], fill="#262a34", outline="#06070a"); d.rectangle([x0 + 4, 0, x0 + 14, FLOOR], fill="#323844"); d.rectangle([x1 - 10, 0, x1 - 2, FLOOR], fill="#1a1d24")
    for y in range(20, FLOOR, 26): d.line([x0, y, x1, y], fill="#14161c"); [d.point((x0 + a, y + 3), fill="#4a505c") for a in (6, 34, 62)]
    d.rectangle([x0 + 22, 190, x1 - 22, 226], fill="#3a1010", outline="#06070a"); [d.line([x0 + 24, yy, x1 - 24, yy], fill="#6a2020") for yy in range(194, 224, 6)]  # painel/aviso
    for py in (150,):
        d.rectangle([x0 - 46, py, x1 + 46, py + 4], fill="#3a404c", outline="#06070a"); d.line([x0 - 46, py - 14, x1 + 46, py - 14], fill="#4a505c")
        for xx in range(x0 - 46, x1 + 47, 10): d.line([xx, py - 14, xx, py], fill="#3a404c")
        for xx in (x0 - 44, x1 + 44): d.line([xx, py + 4, xx, FLOOR], fill="#2a2e38", width=2)
    x0, x1 = DOOR  # compartimento de manutenção: porta industrial pesada + trilho da grade
    d.rectangle([x0 - 8, 96, x1 + 8, FLOOR], fill="#1a1d24", outline="#06070a"); d.rectangle([x0, 104, x1, FLOOR], fill="#08090c")
    for k in range(0, x1 - x0, 8): d.polygon([(x0 + k, 98), (x0 + k + 4, 98), (x0 + k + 8, 102), (x0 + k + 4, 102)], fill="#c8a020")  # faixa de perigo
    d.line([x0 - 6, 104, x0 - 6, FLOOR], fill="#4a505c", width=2); d.line([x1 + 6, 104, x1 + 6, FLOOR], fill="#4a505c", width=2)
    lx, ly = LEVER; d.rectangle([lx - 6, ly - 4, lx + 6, ly + 18], fill="#2a2e38", outline="#06070a"); d.rectangle([lx - 2, ly + 2, lx + 2, ly + 14], fill="#08090c")
    for y in range(FLOOR, WH, 12):  # piso de placas metálicas molhadas
        for x in range(-(y % 24), WW, 24): d.rectangle([x, y, x + 23, y + 11], fill="#1e222a" if (x // 24 + y // 12) % 2 else "#23272f", outline="#111318")
    d.line([0, FLOOR, WW, FLOOR], fill="#3a404c", width=2)
    for y in range(48, FLOOR):  # refinamento: sombra pontilhada (Bayer) no topo e na base da parede
        k = max(0, 1 - (y - 48) / 40) + max(0, (y - FLOOR + 30) / 30)
        for x in range(WW):
            if im.getpixel((x, y))[:3] in ((22, 26, 34), (12, 14, 20)) and ((x * 3 + y * 5) % 16) / 16 < k * .6: im.putpixel((x, y), (9, 11, 16, 255))
    for x in range(0, WW, 24):  # escorridos de ferrugem sob os canos
        if r.random() < .55:
            h = r.randint(20, 70); [d.point((x + 10, 40 + j), fill="#3a1e14") for j in range(h) if j % 3 != 2]
    for cx in (34, 300, 452):  # feixes de cabos pendurados do teto
        for j in range(3): d.arc([cx - 14 + j * 4, 10, cx + 14 + j * 4, 70 + j * 10], 0, 180, fill=("#1a1a20", "#2a2228", "#202630")[j], width=2)
    for px, pw in ((70, 60), (250, 80), (420, 50)):  # poças d'água com brilho
        d.ellipse([px - pw // 2, FLOOR + 22, px + pw // 2, FLOOR + 34], fill="#14202c"); d.line([px - pw // 4, FLOOR + 25, px, FLOOR + 25], fill="#3a5a7a")
    d.line([0, FLOOR + 2, WW, FLOOR + 2], fill="#0a0c10", width=3)  # oclusão no rodapé
    x0, x1 = COL; d.line([x0 + 1, 0, x0 + 1, FLOOR], fill="#4a5262")  # aresta iluminada da coluna
    for i, ch in enumerate((0, 1, 0, 1, 0)): d.rectangle([x0 + 26 + i * 9, 230, x0 + 32 + i * 9, 236], fill="#c8a020" if ch else "#1a1a1a")  # faixa de aviso
    _BASE["b"] = im; return im
def lever(d, k):  # alavanca vermelha: k 0 em cima, 1 puxada
    lx, ly = LEVER; a = -1.2 + 2.0 * k; ex, ey = lx + 14 * math.cos(a) * .4, ly + 8 - 14 * math.cos(a + 1.57) * -1
    ex, ey = lx + 12 * math.sin(a), ly + 8 - 12 * math.cos(a); d.line([lx, ly + 8, ex, ey], fill="#6a6a78", width=3); d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill="#d02020", outline="#4a0000")
def gate(d, k):  # grade de contenção descendo (k 0 recolhida, 1 no chão)
    x0, x1 = DOOR; yb = 104 + (FLOOR - 104) * k
    for x in range(x0 - 4, x1 + 6, 7): d.line([x, 100, x, yb], fill="#5a606c", width=2); d.line([x - 1, 100, x - 1, yb], fill="#8a909c")
    d.rectangle([x0 - 8, yb - 4, x1 + 8, yb], fill="#3a404c", outline="#06070a")
def door(d, k):  # porta pesada fechando de cima (k 0 aberta, 1 fechada)
    x0, x1 = DOOR; yb = 104 + (FLOOR - 104) * k
    if k > 0: d.rectangle([x0, 104, x1, yb], fill="#2a2e38", outline="#06070a"); [d.line([x0, yy, x1, yy], fill="#1a1d24") for yy in range(110, int(yb), 10)]
def hall(t, lever_k=0., gate_k=0., door_k=0., dark=0.):
    im = base().copy(); d = ImageDraw.Draw(im); lever(d, lever_k); door(d, door_k); gate(d, gate_k)
    L = Image.new("RGBA", im.size); dl = ImageDraw.Draw(L); r = random.Random(int(t * 12))
    for i, (x, y, on) in enumerate(lamps(t)):  # fachos com poeira + reflexos no piso molhado
        col = (255, 40, 30) if i != 1 else (60, 120, 255)
        if on: dl.polygon([(x - 4, y + 4), (x + 4, y + 4), (x + 60, FLOOR), (x - 60, FLOOR)], fill=col + (int(34 * on),)); dl.ellipse([x - 70, FLOOR + 4, x + 70, FLOOR + 40], fill=col + (int(40 * on),))
        for _ in range(int(14 * on)): px, py = x + r.uniform(-40, 40), r.uniform(y + 10, FLOOR); dl.point((px, py), fill=(255, 230, 200, 150))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(2)))
    for i, x in enumerate((96, 330, 444)):  # gotas caindo dos canos (animadas)
        y = 40 + ((t * 90 + i * 77) % (FLOOR - 40)); d.line([x, y, x, y + 3], fill="#6a8aaa")
    for j in range(4):  # vapor saindo de um cano
        k = (t * .6 + j / 4) % 1; d.ellipse([20 + k * 30 - 4 - k * 6, 30 - k * 24 - 3 - k * 4, 20 + k * 30 + 4 + k * 6, 30 - k * 24 + 3 + k * 4], fill=(150, 160, 170, int(60 * (1 - k))))
    for i, (x, y, on) in enumerate(lamps(t)): d.rectangle([x - 5, y - 3, x + 5, y + 3], fill=("#ff3a2a" if i != 1 else "#4a8aff") if on else "#3a1010", outline="#06070a")
    if dark: im.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, int(255 * dark))))
    return im
if __name__ == "__main__":
    import sys; sys.path.insert(0, "."); from chars_sml import spring, lefty, ennard, mimic, mimic_suit
    def rs(L, f): B = L.resize((L.width * 4, L.height * 4), Image.NEAREST).resize((round(L.width * f), round(L.height * f)), Image.LANCZOS); B.putalpha(B.getchannel("A").point(lambda v: 255 if v > 110 else 0)); return B
    im = hall(1.3, gate_k=.0); hi = im.resize((WW * 4, WH * 4), Image.NEAREST); S = .5 * 4
    for spr_, x in ((mimic_suit("chica", arm=3), 120), (spring(), 160), (lefty(eyes="glow"), 330), (ennard(spread=.6), 300)):
        B = rs(spr_, S); px, py = int(x * 4 - 70 * S), int(FLOOR * 4 - 188 * S); hi.alpha_composite(B, (px, py))
        R = B.transpose(Image.FLIP_TOP_BOTTOM); a = R.getchannel("A").point(lambda v: v * .28); R.putalpha(a); hi.alpha_composite(R, (px, py + 2 * (B.height - int(12 * S)) - B.height + 4))  # reflexo no piso molhado
    pan = hi.resize((1080, 720), Image.LANCZOS)
    cams = [hi.crop((x * 4, 0, (x + 180) * 4, WH * 4)).resize((356, 633), Image.LANCZOS) for x in (40, 150, 300)]
    sh = Image.new("RGB", (1080, 720 + 643), "#000"); sh.paste(pan, (0, 0)); [sh.paste(c, (i * 362, 730)) for i, c in enumerate(cams)]
    sh.save("cen.png"); print("ok")
