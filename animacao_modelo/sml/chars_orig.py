"""Personagens originais da SML (sprites 140x200, pé em (70,188)).
Furão (perseguidor de dutos) · Espelho (imitador de patins) · Cofre (guardião pesado com marionete no peito) · Novelo (criatura de fios)."""
import math
from PIL import Image, ImageDraw
OL = "#07070b"
def new(): im = Image.new("RGBA", (140, 200)); return im, ImageDraw.Draw(im)
def limb(d, a, b, w, c):  # segmento com contorno, base e brilho (c = escuro, base, claro)
    d.line([a, b], fill=OL, width=w + 2); d.line([a, b], fill=c[1], width=w); d.line([(a[0] - 1, a[1]), (b[0] - 1, b[1])], fill=c[2], width=max(1, w // 3))
    for p in (a, b): r = w / 2 + 1; d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=c[0], outline=OL)
def blob(d, box, c, r=0): d.rounded_rectangle(box, r, fill=c[1], outline=OL); x0, y0, x1, y1 = box; d.line([x0 + 2, y0 + 2, x0 + 2, y1 - 3], fill=c[2]); d.line([x1 - 2, y0 + 3, x1 - 2, y1 - 2], fill=c[0])
def legs(d, hx, hy, step, crouch, c, foot, w=6):
    for s in (-1, 1):
        k = math.sin(step * math.pi) * s * 7; kx, ky = hx + s * 6 + k * .5, hy + (188 - hy) * .5 + crouch * .3
        fx = hx + s * 8 + k; limb(d, (hx + s * 5, hy), (kx, ky), w, c); limb(d, (kx, ky), (fx, 184), w - 1, c); foot(d, fx, s)
# ---------- Furão: furão mecânico de cobre com remendos, olho-lanterna, rabo segmentado ----------
CU = ("#4a2414", "#a4582c", "#e0904c"); PA = ("#1c4a44", "#3e8a7a", "#7cc8b4")
def furao(step=0, lean=0, eyes="on", arm=0, crouch=0, t=0.):
    im, d = new(); hy = 120 + crouch; hx = 70
    for i in range(7):  # rabo
        a = 2.6 - i * .22 + math.sin(t * 3 + i * .6) * .12; x, y = hx - 10 + math.cos(a) * i * 7, hy - 4 + math.sin(a) * -i * 4 + i * 5
        d.ellipse([x - 5 + i * .4, y - 5 + i * .4, x + 5 - i * .4, y + 5 - i * .4], fill=CU[1] if i % 2 else CU[0], outline=OL)
    legs(d, hx, hy, step, crouch, CU, lambda d, x, s: d.polygon([(x - 6, 188), (x + 8 * s + (2 if s < 0 else 0), 188), (x + 3, 182), (x - 4, 182)], fill=CU[0], outline=OL), 6)
    bx = hx + lean * 6; d.polygon([(bx - 14, hy + 2), (bx + 14, hy + 2), (bx + 20, hy - 40), (bx - 6, hy - 46)], fill=CU[1], outline=OL)  # tronco curvado
    d.line([bx - 10, hy - 2, bx - 3, hy - 42], fill=CU[2]); [d.point((bx + 4 + j * 4, hy - 30 + j * 7), fill=CU[0]) for j in range(4)]
    d.rectangle([bx - 2, hy - 28, bx + 10, hy - 16], fill=PA[1], outline=OL); d.point((bx, hy - 26), fill=PA[2])  # remendo de pátina
    for s, ph in ((-1, 0), (1, 1)):  # braços longos com garras
        sx, sy = bx + 6 + s * 10, hy - 38; e = (sx + 8 + arm * 10, sy + 16 - arm * 8); h = (e[0] + 6 + arm * 10, e[1] + 14 - arm * 10)
        limb(d, (sx, sy), e, 5, CU); limb(d, e, h, 4, CU); [d.line([h, (h[0] + 4 + j * 2, h[1] + 5 - j)], fill="#d8d0c0", width=1) for j in range(3)]
    nx, ny = bx + 18 + lean * 4, hy - 52; limb(d, (bx + 10, hy - 40), (nx, ny), 8, CU)  # pescoço
    d.polygon([(nx - 12, ny - 6), (nx + 4, ny - 12), (nx + 28, ny - 2), (nx + 26, ny + 4), (nx - 10, ny + 8)], fill=CU[1], outline=OL)  # cabeça de focinho longo
    d.line([nx - 8, ny - 5, nx + 22, ny - 3], fill=CU[2]); d.ellipse([nx + 25, ny - 3, nx + 30, ny + 2], fill="#1a0a0a", outline=OL)
    for ex in (nx - 8, nx - 1): d.ellipse([ex - 4, ny - 16, ex + 4, ny - 6], fill=CU[0], outline=OL)  # orelhas redondas
    d.line([nx - 2, ny + 4, nx + 22, ny + 2], fill=OL); [d.line([nx + k, ny + 2, nx + k + 1, ny + 5], fill="#e8e0c8") for k in range(4, 22, 4)]
    d.ellipse([nx + 2, ny - 6, nx + 10, ny + 1], fill="#ffe070" if eyes != "off" else "#3a3010", outline=OL); d.point((nx + 6, ny - 3), fill="#ffffff")  # olho-lanterna
    d.line([nx - 6, ny - 4, nx - 2, ny], fill=OL); d.line([nx - 2, ny - 4, nx - 6, ny], fill=OL)  # olho rachado
    return im
# ---------- Espelho: androide de porcelana com rosto espelhado; fantasia de pato azul; patins ----------
PO = ("#6e6a7a", "#dcd8e4", "#ffffff"); JN = ("#101014", "#2a2a34", "#4a4a58")
def skate(d, x, s):
    d.rounded_rectangle([x - 8, 180, x + 9, 186], 2, fill="#e05a2a", outline=OL); [d.ellipse([x + k - 2, 185, x + k + 2, 189], fill="#f0d040", outline=OL) for k in (-5, 6)]
def espelho(step=0, lean=0, eyes="on", arm=0, crouch=0, t=0., skates=False, fall=False):
    im, d = new(); hy = 112 + crouch; hx = 70
    legs(d, hx, hy, step, crouch, JN, skate if skates else (lambda d, x, s: d.polygon([(x - 5, 188), (x + 7, 188), (x + 3, 183), (x - 4, 183)], fill=PO[1], outline=OL)), 5)
    for s in (-1, 1):  # canelas de porcelana
        d.rectangle([hx + s * 8 - 3, hy + 40, hx + s * 8 + 3, hy + 62], fill=PO[1], outline=OL)
    bx = hx + lean * 5; d.polygon([(bx - 12, hy - 44), (bx + 12, hy - 44), (bx + 8, hy - 10), (bx - 8, hy - 10)], fill=PO[1], outline=OL)
    d.line([bx - 9, hy - 41, bx - 6, hy - 14], fill=PO[2]); d.line([bx, hy - 42, bx, hy - 12], fill=PO[0])  # costura
    for y in range(hy - 8, hy + 2, 3): d.rectangle([bx - 5, y, bx + 5, y + 1], fill=JN[1], outline=OL)  # cintura de anéis
    d.polygon([(bx - 10, hy + 2), (bx + 10, hy + 2), (bx + 6, hy + 10), (bx - 6, hy + 10)], fill=PO[1], outline=OL)
    for s in (-1, 1):
        sx, sy = bx + s * 14, hy - 40; e = (sx + s * 5 + arm * 8, sy + 18 - arm * 10); h = (e[0] + s * 2 + arm * 10, e[1] + 16 - arm * 10)
        limb(d, (sx, sy), e, 4, JN); limb(d, e, h, 4, PO); d.ellipse([h[0] - 4, h[1] - 3, h[0] + 4, h[1] + 4], fill=PO[1], outline=OL)
    nx, ny = bx + lean * 3, hy - 66; d.rectangle([nx - 2, ny + 14, nx + 2, ny + 22], fill=JN[1], outline=OL)
    d.ellipse([nx - 13, ny - 16, nx + 13, ny + 16], fill=PO[1], outline=OL); d.ellipse([nx - 9, ny - 11, nx + 9, ny + 11], fill="#26303e", outline=OL)  # rosto espelhado
    for k in (-6, 0): d.line([nx + k - 2, ny + 8, nx + k + 6, ny - 8], fill="#9ab8d8")
    if eyes != "off": d.point((nx - 4, ny - 1), fill="#ffe070"); d.point((nx + 4, ny - 1), fill="#ffe070")
    return im.rotate(-80, center=(70, 188)) if fall else im
def espelho_pato(step=0, lean=0, eyes="on", arm=0, crouch=0, t=0., skates=True):  # Espelho dentro de uma fantasia de pato azul
    im, d = new(); hy = 112 + crouch; hx = 70; BU = ("#1c2c6a", "#3a62c8", "#7aa2f0")
    legs(d, hx, hy, step, crouch, BU, skate if skates else (lambda d, x, s: d.ellipse([x - 7, 182, x + 9, 189], fill="#f0a020", outline=OL)), 8)
    bx = hx + lean * 5; d.ellipse([bx - 20, hy - 46, bx + 20, hy + 8], fill=BU[1], outline=OL); d.ellipse([bx - 12, hy - 34, bx + 12, hy + 2], fill="#e8e4d8", outline=OL)
    d.arc([bx - 17, hy - 44, bx - 3, hy + 4], 120, 240, fill=BU[2])
    for s in (-1, 1):
        sx, sy = bx + s * 18, hy - 36; e = (sx + s * 6 + arm * 8, sy + 14 - arm * 8); h = (e[0] + s * 2 + arm * 8, e[1] + 14 - arm * 8)
        limb(d, (sx, sy), e, 7, BU); limb(d, e, h, 6, BU); d.ellipse([h[0] - 5, h[1] - 4, h[0] + 5, h[1] + 5], fill="#e8e4d8", outline=OL)
    nx, ny = bx + lean * 3, hy - 66; d.ellipse([nx - 19, ny - 20, nx + 19, ny + 16], fill=BU[1], outline=OL); d.arc([nx - 15, ny - 16, nx, ny + 10], 140, 230, fill=BU[2])
    d.polygon([(nx - 2, ny + 2), (nx + 26, ny + 4), (nx + 24, ny + 12), (nx - 2, ny + 10)], fill="#f0a020", outline=OL); d.line([nx, ny + 7, nx + 24, ny + 8], fill="#9a5a10")  # bico
    d.polygon([(nx - 4, ny - 20), (nx, ny - 30), (nx + 4, ny - 20)], fill=BU[1], outline=OL)  # topete
    for ex in (nx - 9, nx + 5): d.ellipse([ex - 5, ny - 10, ex + 5, ny], fill="#050506", outline=OL); eyes != "off" and d.point((ex, ny - 5), fill="#ff8a20")  # olhos vazados, brilho de dentro
    return im
# ---------- Cofre: guardião de ferro em forma de cofre, viseira vermelha; portinhola do peito libera braço listrado ----------
IR = ("#14221c", "#2e4a3c", "#5a8670"); BR = ("#5a3a10", "#b08030", "#f0c060")
def stripe_arm(d, a, b, w=5):  # braço fino listrado roxo/amarelo com mão de três dedos
    n = 8
    for i in range(n):
        p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n); q = (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n)
        d.line([p, q], fill=OL, width=w + 2); d.line([p, q], fill="#7a3aa8" if i % 2 else "#f0d040", width=w)
    for k in (-1, 0, 1): d.line([b, (b[0] + 6 + k * 2, b[1] + k * 4)], fill="#f4f0e8", width=2)
def cofre(step=0, lean=0, eyes="on", arm="idle", crouch=0, t=0., hatch=0., reach=None):
    im, d = new(); hy = 128 + crouch; hx = 70
    legs(d, hx, hy, step * .6, crouch, IR, lambda d, x, s: d.rectangle([x - 10, 180, x + 11, 188], fill=IR[0], outline=OL), 12)
    bx = hx + lean * 3; blob(d, [bx - 30, hy - 66, bx + 30, hy + 4], IR, 6)  # corpo-cofre
    for x, y in ((-26, -62), (26, -62), (-26, 0), (26, 0)): d.point((bx + x, hy + y), fill=IR[2])  # rebites
    cx, cy = bx, hy - 32; d.rectangle([cx - 16, cy - 16, cx + 16, cy + 16], fill=IR[0], outline=OL)  # portinhola
    if hatch < .5:
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=BR[1], outline=OL); a = t * 2; d.line([cx, cy, cx + 7 * math.cos(a), cy + 7 * math.sin(a)], fill=BR[0], width=2); d.point((cx - 4, cy - 5), fill=BR[2])  # disco do cofre
    else:
        d.rectangle([cx - 14, cy - 14, cx + 14, cy + 14], fill="#030304"); d.rectangle([cx + 16, cy - 16, cx + 16 + 10 * hatch, cy + 16], fill=IR[1], outline=OL)
        d.point((cx - 4, cy - 2), fill="#f4f0e8"); d.point((cx + 3, cy - 2), fill="#f4f0e8")  # olhinhos lá dentro
        if reach: stripe_arm(d, (cx, cy + 6), reach)
    for s in (-1, 1):  # braços enormes
        sx, sy = bx + s * 32, hy - 58; pull = arm in ("pull", "push")
        e = (sx + s * 6 + (14 if pull else 0), sy + 26 - (12 if arm == "push" else 0)); h = (e[0] + (16 if pull else s * 2), e[1] + (2 if pull else 24))
        limb(d, (sx, sy), e, 11, IR); limb(d, e, h, 10, IR); d.rounded_rectangle([h[0] - 9, h[1] - 6, h[0] + 9, h[1] + 9], 3, fill=IR[1], outline=OL)
    nx, ny = bx + lean * 2, hy - 80; blob(d, [nx - 16, ny - 12, nx + 16, ny + 14], IR, 4); d.rectangle([nx - 12, ny - 2, nx + 12, ny + 4], fill="#08080a", outline=OL)  # viseira
    if eyes != "off": d.rectangle([nx - 9 + (3 if eyes == "side" else 0), ny, nx + 9, ny + 2], fill="#ff2a2a" if eyes != "glow" else "#ff8a6a")
    d.rectangle([nx - 4, ny - 18, nx + 4, ny - 12], fill=BR[1], outline=OL)  # luz de alerta
    return im
# ---------- Novelo: corpo humanoide de cabos trançados, cabeça de monitor CRT; fios se espalham um a um ----------
CB = [("#3a1010", "#b03030", "#f07060"), ("#0e2a3a", "#2a7ab0", "#70c0f0"), ("#2e2a08", "#a09020", "#f0e070"), ("#141418", "#3a3a44", "#7a7a88")]
def novelo(step=0, lean=0, eyes="on", arm=0, crouch=0, t=0., spread=0., targets=None):
    im, d = new(); hy = 116 + crouch; hx = 70
    for s in (-1, 1):
        k = math.sin(step * math.pi) * s * 6
        for j in range(3): c = CB[j]; limb(d, (hx + s * 5 + j - 1, hy), (hx + s * 8 + k + j - 1, 186), 2, c)
    bx = hx + lean * 5
    for j in range(9):  # tronco trançado
        c = CB[j % 4]; ph = t * 2 + j; pts = [(bx - 14 + j * 3.5 + math.sin(ph + y * .15) * 3, hy - 48 + y) for y in range(0, 52, 4)]
        d.line(pts, fill=OL, width=4); d.line(pts, fill=c[1], width=2)
    tg = targets or [(70 + 60 * math.cos(i * .9 + 2.4), 110 + 50 * math.sin(i * .9 + 2.4)) for i in range(6)]
    for i, (tx, ty) in enumerate(tg):  # fios que se esticam, cada um com fase própria
        k = max(0., min(1., spread * 1.6 - i * .12)); c = CB[i % 4]; sx, sy = bx + (i % 3 - 1) * 8, hy - 40
        if k <= 0: tx, ty = sx + (i - 3) * 4, sy + 30; k = .6
        pts = []
        for m in range(9):
            u = m / 8; w = math.sin(u * math.pi) * math.sin(t * 5 + i * 1.7) * 8 * (1 - k * .6)
            pts.append((sx + (tx - sx) * u * k + w, sy + (ty - sy) * u * k - math.sin(u * math.pi) * 6))
        d.line(pts, fill=OL, width=4); d.line(pts, fill=c[1], width=2); x, y = pts[-1]; d.ellipse([x - 3, y - 3, x + 3, y + 3], fill="#d8d8e0", outline=OL)  # plugue
    for s in (-1, 1):
        sx, sy = bx + s * 14, hy - 44; h = (sx + s * 10 + arm * 12, sy + 30 - arm * 22)
        for j in range(3): c = CB[(j + 1) % 4]; limb(d, (sx + j - 1, sy), (h[0] + j * 2 - 2, h[1] + j), 2, c)
    nx, ny = bx + lean * 3, hy - 66; blob(d, [nx - 18, ny - 14, nx + 18, ny + 14], ("#2a2a30", "#5a5a64", "#9a9aa8"), 3)  # monitor CRT
    d.rectangle([nx - 13, ny - 9, nx + 11, ny + 9], fill="#0c1a14", outline=OL)
    for y in range(ny - 8, ny + 9, 2): d.line([nx - 12, y, nx + 10, y], fill="#14302a")  # linhas de varredura
    if eyes != "off": ex = nx - 2 + int(math.sin(t * 1.3) * 4); d.rectangle([ex - 3, ny - 3, ex + 3, ny + 3], fill="#40ff90"); d.point((ex, ny), fill="#e0fff0")  # olho de pixel
    d.line([nx - 6, ny - 14, nx - 12, ny - 24], fill=CB[3][2]); d.line([nx + 6, ny - 14, nx + 12, ny - 24], fill=CB[3][2])  # antena
    return im
if __name__ == "__main__":
    S = [furao(), espelho(), espelho_pato(skates=True), cofre(), cofre(hatch=1, reach=(110, 70)), novelo(), novelo(spread=1, t=.7)]
    sh = Image.new("RGBA", (140 * len(S), 200), "#101218"); [sh.alpha_composite(s, (i * 140, 0)) for i, s in enumerate(S)]
    sh.resize((sh.width * 3, 600), Image.NEAREST).save("folha_orig.png"); print("ok")
