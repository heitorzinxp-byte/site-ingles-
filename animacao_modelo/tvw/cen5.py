"""Etapa 2 TVW: palco Toy (270x480), salão de festas panorama (810x480), props."""
import os, random, math
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "cen"); r = random.Random(7); FL = 400
def grime(d, box, n, cols):
    for _ in range(n): d.point((r.randint(box[0], box[2]), r.randint(box[1], box[3])), fill=r.choice(cols))
def floor(d, x0, x1, y0=FL, y1=480, s=16):
    for j, y in enumerate(range(y0, y1, 10)):
        for i, x in enumerate(range(x0, x1, s)): d.rectangle([x, y, x + s - 1, y + 9], fill="#e8e2d4" if (i + j) % 2 else "#16161c"); d.line([x, y, x + s - 1, y], fill="#ffffff" if (i + j) % 2 else "#24242c")
    d.line([x0, y0, x1, y0], fill="#0a0a0e", width=2)
def wall(d, x0, x1):
    d.rectangle([x0, 118, x1, FL], fill="#2a3a6a")
    for x in range(x0, x1, 22): d.line([x, 120, x, FL], fill="#24335e")
    d.rectangle([x0, 250, x1, FL], fill="#1a2448"); [d.line([x0, y, x1, y], fill="#141c38") for y in range(262, FL, 12)]
    for x in range(x0, x1, 12): d.polygon([(x, 244), (x + 6, 250), (x + 12, 244)], fill="#f2eee4" if (x // 12) % 2 else "#d82a3a")  # faixa xadrez
    grime(d, (x0, 130, x1, FL), (x1 - x0) * 3, ["#1e2a52", "#34467a", "#202c58"])
def ceiling(d, x0, x1):
    d.rectangle([x0, 0, x1, 118], fill="#101018")
    for x in range(x0, x1, 18): d.line([x, 0, x, 100], fill="#16161f")
    d.rectangle([x0, 18, x1, 28], fill="#4a3a2a"); d.line([x0, 18, x1, 18], fill="#7a6248"); d.line([x0, 28, x1, 28], fill="#2a2018")  # viga principal
    for x in range(x0 + 30, x1, 90): d.rectangle([x, 0, x + 10, 118], fill="#3e3022"); d.line([x, 0, x, 118], fill="#6a5440")  # vigas verticais
    d.rectangle([x0, 112, x1, 120], fill="#3a4a7a"); d.line([x0, 112, x1, 112], fill="#5a6a9a")
def streamers(d, x0, x1, y=40):
    cols = ["#e83a4a", "#f0c020", "#3ac0e8", "#e04ab8", "#5ad04a"]
    for i, x in enumerate(range(x0, x1, 46)):
        for k in range(46): d.point((x + k, y + int(16 * math.sin(k / 46 * math.pi))), fill=cols[i % 5]); d.point((x + k, y + 1 + int(16 * math.sin(k / 46 * math.pi))), fill=cols[i % 5])
        for k in range(0, 46, 9): px = x + k; py = y + 3 + int(16 * math.sin(k / 46 * math.pi)); d.polygon([(px, py), (px + 6, py), (px + 3, py + 7)], fill=cols[(i + k // 9) % 5])
def balloon(d, x, y, c):
    d.line([x, y + 9, x + r.randint(-3, 3), y + 40], fill="#c8c0b0"); d.ellipse([x - 7, y - 9, x + 7, y + 9], fill=c); d.point((x - 3, y - 5), fill="#ffffff"); d.point((x - 2, y - 5), fill="#ffffff")
def poster(d, x, y, w, h, kind):
    d.rectangle([x, y, x + w, y + h], fill="#f4ecd4", outline="#1a1420"); d.rectangle([x + 3, y + 3, x + w - 3, y + 11], fill="#e83a4a")
    cols = {"f": "#a8642a", "b": "#5ab0e0", "c": "#f0d030", "m": "#f4f0f4"}
    for i, k in enumerate(kind): cx = x + w * (i + 1) // (len(kind) + 1); d.ellipse([cx - 6, y + 16, cx + 6, y + 28], fill=cols[k]); d.rectangle([cx - 5, y + 28, cx + 5, y + h - 6], fill=cols[k]); d.point((cx - 2, y + 21), fill="#000"); d.point((cx + 2, y + 21), fill="#000")
def table(d, x, w=70, cloth="#f4f0f4"):
    y = 336; d.rectangle([x + 6, y + 10, x + 10, FL + 6], fill="#2a2a30"); d.rectangle([x + w - 10, y + 10, x + w - 6, FL + 6], fill="#2a2a30")
    d.rectangle([x, y, x + w, y + 14], fill=cloth); [d.rectangle([x + k, y + 14, x + k + 5, y + 20], fill=cloth if (k // 6) % 2 else "#d8d0d8") for k in range(0, w, 6)]
    d.line([x, y, x + w, y], fill="#ffffff"); d.line([x, y + 14, x + w, y + 14], fill="#a8a0a8")
    for k, c in ((10, "#e83a4a"), (32, "#3ac0e8"), (54, "#f0c020")):
        if k < w - 8: d.polygon([(x + k, y), (x + k + 10, y), (x + k + 5, y - 14)], fill=c); d.point((x + k + 5, y - 15), fill="#ffffff"); d.line([x + k + 2, y - 4, x + k + 8, y - 4], fill="#ffffff")
    d.rectangle([x + w - 20, y - 6, x + w - 10, y], fill="#c8c0b0"); d.rectangle([x + w - 19, y - 9, x + w - 11, y - 6], fill="#e04ab8")  # copo
def chair(d, x, flip=False):
    s = -1 if flip else 1; d.rectangle([x, 356, x + 20, 362], fill="#d82a3a"); d.line([x + 2, 362, x + 2, FL + 4], fill="#2a2a30", width=2); d.line([x + 18, 362, x + 18, FL + 4], fill="#2a2a30", width=2)
    bx = x + (0 if s > 0 else 18); d.rectangle([bx, 330, bx + 3, 360], fill="#2a2a30"); d.rectangle([bx - (0 if s > 0 else 4), 330, bx + 6 - (0 if s > 0 else 4), 344], fill="#d82a3a")
def boxes(d, x, n=3):
    y = FL
    for i in range(n):
        w = 34 - i * 4; xx = x + i * 3 + r.randint(-2, 2); d.rectangle([xx, y - 26, xx + w, y], fill="#a87a40", outline="#3a2410"); d.line([xx + w // 2, y - 26, xx + w // 2, y - 18], fill="#d8c08a", width=3)
        d.line([xx + 2, y - 24, xx + w - 2, y - 24], fill="#c89a5a"); d.text((xx + 6, y - 14), "▲", fill="#3a2410") if False else d.rectangle([xx + 5, y - 12, xx + 12, y - 6], fill="#f4ecd4"); y -= 26
def switch(d, x, y, on=False):
    d.rectangle([x, y, x + 10, y + 16], fill="#e8e4d8", outline="#1a1a20"); d.rectangle([x + 3, y + (3 if on else 8), x + 7, y + (8 if on else 13)], fill="#3a3a40")
    d.ellipse([x + 3, y - 7, x + 7, y - 3], fill="#5aff5a" if on else "#5a1a1a")
def dim(im, a=70):
    """deixa levemente mais sombrio: escurece + vinheta azulada"""
    import numpy as np
    A = np.asarray(im).astype(float); h, w = A.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
    v = 1 - 0.35 * np.clip(((yy - h * .55) / (h * .7)) ** 2 + 0 * xx, 0, 1); f = (1 - a / 255) * v
    A[..., :3] = A[..., :3] * f[..., None] + np.array([10, 12, 30]) * (1 - f[..., None]) * .6
    return Image.fromarray(A.clip(0, 255).astype("uint8"), "RGBA")
def save(im, n): im.save(os.path.join(O, n))
# ---------- PALCO TOY (270x480) ----------
def palco(curtain=0.0, spot=True):
    """curtain 0=fechada (fundo) .. 1=aberta; fundo vermelho do palco"""
    im = Image.new("RGBA", (270, 480)); d = ImageDraw.Draw(im); ceiling(d, 0, 270); wall(d, 0, 270)
    d.rectangle([0, 108, 270, 300], fill="#14080e")  # boca de cena
    for x in range(0, 270, 10): d.rectangle([x, 120, x + 9, 300], fill="#6a0c1a" if (x // 10) % 2 else "#8a1424"); d.line([x, 120, x, 300], fill="#4a0612")  # cortina de fundo
    gap = int(curtain * 40)
    if gap: d.rectangle([135 - gap, 130, 135 + gap, 300], fill="#08060a")
    d.rectangle([0, 104, 270, 124], fill="#a8142a"); [d.chord([x, 110, x + 30, 134], 0, 180, fill="#c81e36") for x in range(0, 270, 30)]; d.line([0, 104, 270, 104], fill="#f0c020", width=2)
    for x in (4, 238): d.rectangle([x, 104, x + 28, 330], fill="#a8142a"); [d.line([x + k, 124, x + k, 330], fill="#7a0a1e") for k in (7, 14, 21)]; d.rectangle([x + 4, 230, x + 24, 236], fill="#f0c020")
    for i, x in enumerate(range(40, 236, 28)): d.polygon([(x, 136), (x + 4, 145), (x + 13, 145), (x + 6, 151), (x + 9, 160), (x, 155), (x - 9, 160), (x - 6, 151), (x - 13, 145), (x - 4, 145)], fill=["#f0c020", "#3ac0e8", "#e04ab8"][i % 3])
    d.rectangle([0, 300, 270, 330], fill="#3a2a5a"); [d.rectangle([x, 300, x + 20, 304], fill="#f0c020" if (x // 22) % 2 else "#e83a4a") for x in range(0, 270, 22)]
    d.rectangle([0, 330, 270, FL], fill="#1a1230"); d.rectangle([0, 326, 270, 332], fill="#5a3a2a"); d.line([0, 326, 270, 326], fill="#8a6a4a")  # tablado
    for x in range(0, 270, 30): d.line([x, 332, x - 6, FL], fill="#120c22")
    for x, c in ((20, "#e83a4a"), (34, "#3ac0e8"), (246, "#f0c020"), (232, "#e04ab8")): balloon(d, x, 70, c)
    streamers(d, 0, 270, 92); floor(d, 0, 270)
    for x in (30, 240): d.rectangle([x - 8, 342, x + 8, 356], fill="#2a2a34"); d.ellipse([x - 6, 334, x + 6, 346], fill="#fff6a0")  # ribaltas
    if spot:
        L = Image.new("RGBA", im.size); ImageDraw.Draw(L).polygon([(120, 28), (150, 28), (220, FL + 20), (50, FL + 20)], fill=(255, 244, 190, 34)); im.alpha_composite(L)
        d.rectangle([126, 14, 144, 30], fill="#2a2a30"); d.ellipse([128, 26, 142, 34], fill="#fffbe0")
    return dim(im)
# ---------- SALÃO (panorama 810x480) ----------
def salao(light=True, divider_broken=False):
    W = 810; im = Image.new("RGBA", (W, 480)); d = ImageDraw.Draw(im); ceiling(d, 0, W); wall(d, 0, W); streamers(d, 0, W, 124)
    for x, k in ((60, "fbc"), (210, "m"), (470, "fc"), (690, "bcf")): poster(d, x, 150, 52, 62, k)
    for x, k in ((160, "c"), (580, "b")): poster(d, x, 170, 30, 40, k)
    # divisória (x 330-370)
    d.rectangle([330, 150, 370, FL], fill="#4a5a7a", outline="#1a2030"); [d.line([332, y, 368, y], fill="#3a4a6a") for y in range(160, FL, 14)]; d.rectangle([328, 146, 372, 152], fill="#7a8aaa")
    if divider_broken: d.polygon([(338, 300), (360, 290), (366, 340), (350, 380), (334, 360)], fill="#08080c"); [d.line([350, 330, 350 + dx, 330 + dy], fill="#9aa8c0") for dx, dy in ((-16, -30), (18, -40), (14, 30), (-14, 40))]
    else: d.line([340, 300, 352, 330], fill="#1a2030"); d.line([352, 330, 346, 356], fill="#1a2030"); d.line([352, 330, 362, 342], fill="#1a2030")  # rachada
    floor(d, 0, W)
    for x in (40, 450, 630): table(d, x)
    for x, f in ((24, 0), (116, 1), (434, 0), (526, 1), (614, 0), (706, 1)): chair(d, x, f)
    boxes(d, 260, 3); boxes(d, 760, 4)
    switch(d, 400, 210, False); d.rectangle([396, 228, 414, 232], fill="#e8e4d8") if False else None
    for x, c in ((160, "#e83a4a"), (176, "#3ac0e8"), (560, "#f0c020"), (574, "#e04ab8"), (590, "#5ad04a")): balloon(d, x, 238, c)
    for lx in (135, 405, 675):
        d.line([lx, 28, lx, 50], fill="#1a1a1e", width=2); d.polygon([(lx - 12, 60), (lx + 12, 60), (lx + 6, 50), (lx - 6, 50)], fill="#2a2a34"); d.ellipse([lx - 4, 57, lx + 4, 63], fill="#fff6c0" if light else "#3a3a2a")
        if light: L = Image.new("RGBA", im.size); ImageDraw.Draw(L).polygon([(lx - 10, 62), (lx + 10, 62), (lx + 110, FL + 30), (lx - 110, FL + 30)], fill=(255, 236, 170, 20)); im.alpha_composite(L)
    return dim(im)
# ---------- props ----------
def prop(fn, w, h, *a):
    im = Image.new("RGBA", (w, 480)); fn(ImageDraw.Draw(im), *a); return im.crop((0, 480 - h - 74, w, 480 - 74 + 6))
if __name__ == "__main__":
    os.makedirs(O, exist_ok=True)
    save(palco(0), "palco.png"); save(palco(1), "palco_aberto.png"); save(salao(), "salao.png"); save(salao(divider_broken=True), "salao_quebrado.png")
    save(prop(boxes, 50, 90, 6, 3), "caixas.png"); save(prop(chair, 30, 80, 4), "cadeira.png"); save(prop(table, 80, 80, 4), "mesa.png")
    # prévia: palco | salão (reduzido 1/3 em altura? -> mostra 2 recortes)
    S = salao(); pv = Image.new("RGB", (270 * 5, 480)); pv.paste(palco(0), (0, 0)); pv.paste(palco(1), (270, 0)); pv.paste(S.crop((0, 0, 270, 480)), (540, 0)); pv.paste(salao(divider_broken=True).crop((270, 0, 540, 480)), (810, 0)); pv.paste(S.crop((540, 0, 810, 480)), (1080, 0))
    pv.resize((270 * 5 * 2, 960), Image.NEAREST).save(os.path.join(H, "previa_cenarios.png")); print("ok")
