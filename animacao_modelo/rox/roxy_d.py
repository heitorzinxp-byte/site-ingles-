"""Roxanne v3 — feita com calma a partir da referência (140x200, pés em 70,188)."""
import math
from PIL import Image, ImageDraw
from chars5 import cap, joint, polish, holes, finish
SK = ("#6e6898", "#b4aee0", "#d8d4f4")       # pele lavanda (sombra, base, luz)
HR = ("#55509a", "#a8a4dc", "#d8d4f2", "#ffffff")  # cabelo: contorno, sombra, base, brilho
RD = ("#7a0c14", "#dc2430", "#ff6a5a"); PU = ("#3a1468", "#8a42d8", "#b67cf4"); GN = ("#2a6a10", "#6cc424", "#b4f06a")
INK = "#140a1e"; END = ("#1a1a20", "#4a4a54", "#8a8a96")
def bez(p0, p1, p2, n=14): return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]
def lock(d, p0, p1, p2, w0, w1, fill, ol, hi=None):
    P = bez(p0, p1, p2); n = len(P) - 1; Lf, Rt = [], []
    for i, p in enumerate(P):
        q, o = P[min(i + 1, n)], P[max(i - 1, 0)]; dx, dy = q[0] - o[0], q[1] - o[1]; m = math.hypot(dx, dy) or 1; w = (w0 + (w1 - w0) * (i / n) ** .8) / 2
        Lf.append((p[0] - dy / m * w, p[1] + dx / m * w)); Rt.append((p[0] + dy / m * w, p[1] - dx / m * w))
    d.polygon(Lf + Rt[::-1], fill=fill, outline=ol)
    if hi: d.line(P[2:n - 3], fill=hi)
# mechas da juba (relativas à cabeça): raiz, controle, ponta, largura — varridas para trás (esquerda da tela) como na referência
BACK = [((-4, -16), (-22, -32), (-40, -32), 22), ((-8, -6), (-32, -10), (-46, 2), 24), ((-8, 4), (-30, 18), (-40, 38), 24),
        ((-6, 12), (-24, 36), (-30, 58), 20), ((6, -16), (18, -30), (22, -36), 16), ((10, -2), (24, 8), (28, 24), 18)]
def mane(d, hx, hy):
    for (r, c, t, w) in BACK: lock(d, (hx + r[0], hy + r[1]), (hx + c[0], hy + c[1]), (hx + t[0], hy + t[1]), w, 1, HR[1], HR[0])
    for k, (r, c, t, w) in enumerate(BACK):
        s = .8; lock(d, (hx + r[0], hy + r[1]), (hx + c[0] * s, hy + c[1] * s), (hx + t[0] * s, hy + t[1] * s), w - 8, 1, HR[2], None, HR[3] if k % 2 == 0 else None)
def bangs(d, hx, hy):
    lock(d, (hx - 2, hy - 19), (hx - 14, hy - 22), (hx - 19, hy - 9), 7, 1, HR[2], HR[0], HR[3])  # franja branca à esquerda
    lock(d, (hx - 8, hy - 18), (hx + 8, hy - 36), (hx + 21, hy - 15), 11, 4, GN[1], GN[0], GN[2])  # mecha verde em arco
    lock(d, (hx + 20, hy - 17), (hx + 23, hy - 10), (hx + 17, hy - 5), 5, 1, GN[1], GN[0])
def stripe_band(d, a, b, w, n, col=INK):  # listras de tigre (cunhas alternadas) ao longo de um segmento
    dx, dy = b[0] - a[0], b[1] - a[1]; m = math.hypot(dx, dy) or 1; nx, ny = -dy / m, dx / m
    for j in range(n):
        t = (j + .6) / (n + .4); px, py = a[0] + dx * t, a[1] + dy * t; s = 1 if j % 2 else -1; L_ = w * (.55 + .2 * (j % 3 == 1))
        e = (px + nx * s * w / 2, py + ny * s * w / 2); i_ = (e[0] - nx * s * L_ + dx / m * 2, e[1] - ny * s * L_ + dy / m * 2); d.line([e, i_], fill=col, width=2); d.point(((e[0] + i_[0]) / 2 - dx / m, (e[1] + i_[1]) / 2 - dy / m), fill=col)
def hand(d, p, kind, metal=False, side=-1):
    C = END if metal else SK; d.ellipse([p[0] - 5, p[1] - 4, p[0] + 5, p[1] + 5], fill=C[1], outline=C[0])
    nail = "#7adc30" if not metal else "#7adc30"
    if kind == "rock":
        for t in (-3, 3): d.line([p[0] + t, p[1] - 2, p[0] + t * 1.5, p[1] - 14], fill=C[0], width=4); d.line([p[0] + t, p[1] - 2, p[0] + t * 1.5, p[1] - 13], fill=C[2], width=2); d.rectangle([p[0] + t * 1.5 - 1, p[1] - 16, p[0] + t * 1.5 + 1, p[1] - 14], fill=nail)
        d.line([p[0] - 2, p[1] - 3, p[0] + 2, p[1] - 3], fill=C[0])
    elif kind == "point": d.line([p[0], p[1], p[0] - side * 12, p[1] - 2], fill=C[0], width=4); d.line([p[0], p[1], p[0] - side * 11, p[1] - 2], fill=C[2], width=2); d.point((p[0] - side * 13, p[1] - 2), fill=nail)
    elif kind == "hip":
        for t in (-2, 2): d.line([p[0], p[1] + t, p[0] - side * 8, p[1] + t + 2], fill=C[0], width=3)
        d.point((p[0] - side * 9, p[1] + 4), fill=nail)
    elif kind == "fist": d.line([p[0] - 3, p[1] - 1, p[0] + 3, p[1] - 1], fill=C[0])
    else:
        for t in (-3, 0, 3): d.line([p[0] + t, p[1] + 3, p[0] + t, p[1] + 9], fill=C[0], width=3); d.line([p[0] + t, p[1] + 3, p[0] + t, p[1] + 8], fill=C[1]); d.point((p[0] + t, p[1] + 10), fill=nail)
POSE = {"rock": (((-30, 100), (-34, 70), "rock"), ((32, 98), (16, 113), "hip")), "up": (((-30, 62), (-36, 40), "fist"), ((30, 62), (36, 40), "fist")),
        "hip": (((-32, 98), (-16, 113), "hip"), ((32, 98), (16, 113), "hip")), "down": (((-24, 100), (-26, 122), "open"), ((24, 100), (26, 122), "open")),
        "point": (((-32, 98), (-16, 113), "hip"), ((36, 78), (56, 72), "point")), "look": (((-24, 104), (-10, 86), "open"), ((24, 104), (10, 86), "open")),
        "brush": (((-32, 98), (-16, 113), "hip"), ((34, 72), (52, 50), "fist")), "move": (((-32, 98), (-16, 113), "hip"), ((28, 100), (46, 126), "fist")),
        "champ": (((-30, 62), (-36, 40), "fist"), ((32, 98), (16, 113), "hip"))}
def roxy(step=0, lean=0, crouch=0, arm="rock", eyes="on", jaw=4, tilt=0, broken=False, mood="smug"):
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = crouch; hx, hy = cx + tilt, 45 + y0
    mane(d, hx, hy)
    for k, (c, t, w, col) in enumerate((((-40, 132), (-64, 150), 24, HR[1]), ((-36, 128), (-60, 140), 18, HR[2]), ((-34, 138), (-54, 160), 14, HR[1]), ((-32, 132), (-52, 146), 6, HR[3]))):  # cauda fofa
        lock(d, (cx - 6, 122 + y0), (cx + c[0], c[1] + y0), (cx + t[0], t[1] + y0), w, 1, col, HR[0] if k < 3 else None)
    for s in (-1, 1):  # pernas
        kx = cx + s * 11; fx = kx + s * step * 6; ty = 186 - (4 if step and s == (1 if step > 0 else -1) else 0); ky = 148 + y0 // 2
        d.polygon([(kx - 8 + (s > 0) * 2, 122 + y0), (kx + 8 - (s < 0) * 2, 122 + y0), (kx + s * 3 + 7, 134 + y0), (fx + 5, ky), (fx - 5, ky), (kx + s * 3 - 7, 134 + y0)], fill=SK[1], outline=SK[0]); d.line([kx - 5 * s if s < 0 else kx - 5, 126 + y0, fx - 4, ky - 2], fill=SK[2])
        if broken and s > 0:
            cap(d, (fx, ky), (fx, ty - 8), 5, END); d.polygon([(fx - 10, ky - 1), (fx + 10, ky - 1), (fx + 9, ky + 12), (fx + 2, ky + 8), (fx - 9, ky + 13)], fill=PU[1], outline=PU[0])
        else:
            d.polygon([(fx - 8, ky - 2), (fx + 8, ky - 2), (fx + 10, ty - 6), (fx - 10, ty - 6)], fill=PU[1], outline=PU[0]); d.line([fx - 7, ky, fx - 9, ty - 8], fill=PU[2], width=2)
            stripe_band(d, (fx, ky), (fx, ty - 6), 18, 7)
        d.ellipse([fx - 12, ty - 9, fx + 12, ty + 2], fill=SK[1], outline=SK[0]); d.line([fx - 8, ty - 7, fx + 4, ty - 8], fill=SK[2])
        for t in (-7, 0, 7): d.line([fx + t // 2 * 1 + (t // 7) * 1, ty - 4, fx + t, ty + 1], fill=SK[0]); d.polygon([(fx + t - 2, ty), (fx + t + 2, ty), (fx + t, ty + 4)], fill=PU[1])
    d.polygon([(cx - 17, 114 + y0), (cx + 17, 114 + y0), (cx + 19, 122 + y0), (cx + 6, 132 + y0), (cx - 6, 132 + y0), (cx - 19, 122 + y0)], fill=RD[1], outline=RD[0]); d.line([cx - 13, 118 + y0, cx - 12, 125 + y0], fill=RD[2])  # short
    d.polygon([(cx + 4, 120 + y0), (cx + 10, 124 + y0), (cx + 15, 119 + y0), (cx + 12, 126 + y0), (cx + 7, 130 + y0)], fill=INK)
    d.polygon([(cx - 11, 90 + y0), (cx + 11, 90 + y0), (cx + 7, 102 + y0), (cx + 17, 114 + y0), (cx - 17, 114 + y0), (cx - 7, 102 + y0)], fill=SK[1], outline=SK[0])  # barriga/cintura
    d.line([cx - 7, 96 + y0, cx - 6, 102 + y0, cx - 14, 112 + y0], fill=SK[2], width=2); d.line([cx + 6, 97 + y0, cx + 6, 102 + y0, cx + 14, 112 + y0], fill=SK[0]); d.point((cx, 105 + y0), fill=SK[0])
    d.polygon([(cx - 17, 112 + y0), (cx + 17, 112 + y0), (cx + 18, 116 + y0), (cx - 18, 116 + y0)], fill=INK); [d.point((x, 114 + y0), fill="#d0d0dc") for x in range(cx - 14, cx + 15, 4)]  # cinto de tachas
    d.polygon([(cx - 14, 72 + y0), (cx + 14, 72 + y0), (cx + 16, 80 + y0), (cx - 16, 80 + y0)], fill=RD[1], outline=RD[0])
    for s_ in (-1, 1): d.ellipse([cx + s_ * 9 - 9, 76 + y0, cx + s_ * 9 + 9, 93 + y0], fill=RD[1], outline=RD[0])
    d.line([cx, 82 + y0, cx, 92 + y0], fill=RD[0]); d.arc([cx - 16, 77 + y0, cx - 4, 90 + y0], 180, 260, fill=RD[2], width=2); d.arc([cx + 2, 77 + y0, cx + 14, 90 + y0], 190, 250, fill=RD[2])
    st = [(cx + 2, 75), (cx + 5, 82), (cx + 13, 78), (cx + 8, 86), (cx + 11, 92), (cx + 3, 88), (cx - 5, 92), (cx - 2, 85), (cx - 9, 80), (cx - 1, 82)]; d.polygon([(x, y + y0) for x, y in st], fill=INK)
    if broken:
        d.ellipse([cx - 8, 96 + y0, cx + 7, 111 + y0], fill="#0a0a0e", outline=END[1]); d.line([cx - 3, 97 + y0, cx - 3, 110 + y0], fill=END[2], width=2)
        for k, col in enumerate(("#40e0ff", "#ff3a8a", "#e0e0e0")): d.line([cx + 1 + k * 2, 98 + y0, cx - 1 + k * 4, 116 + y0], fill=col)
        for x in (cx - 12, cx - 3, cx + 9): d.line([x, 73 + y0, x + 2, 80 + y0, x - 1, 88 + y0], fill="#3a0408")
    for i, s in ((0, -1), (1, 1)):  # braços
        (el, ha, kind) = POSE[arm][i]; sh = (cx + s * 16, 77 + y0); el = (cx + el[0], el[1] + y0); ha = (cx + ha[0], ha[1] + y0); mt = broken and s < 0
        cap(d, sh, el, 8, END if mt else SK); joint(d, el, 2)
        if mt: cap(d, el, ha, 6, END); d.line([el, ha], fill=END[2])
        else:
            cap(d, el, ha, 9, PU); stripe_band(d, el, ha, 10, 4)
            q = .82; wx, wy = el[0] + (ha[0] - el[0]) * q, el[1] + (ha[1] - el[1]) * q; d.ellipse([wx - 5, wy - 3, wx + 5, wy + 3], fill=INK); d.point((wx, wy - 2), fill="#c8c8d4")  # pulseira
        hand(d, ha, kind, mt, s)
    for s in (-1, 1): d.polygon([(cx + s * 11, 72 + y0), (cx + s * 23, 67 + y0), (cx + s * 26, 76 + y0), (cx + s * 18, 81 + y0)], fill=RD[1], outline=RD[0]); d.line([cx + s * 13, 72 + y0, cx + s * 22, 69 + y0], fill=RD[2])  # ombreiras
    cap(d, (cx, 65 + y0), (cx, 71 + y0), 7, SK); d.rectangle([cx - 7, 62 + y0, cx + 7, 66 + y0], fill=INK); [d.point((x, 64 + y0), fill="#d0d0dc") for x in (cx - 4, cx, cx + 4)]
    # ---- cabeça de loba (camada própria, ampliada 10%) ----
    L0 = L; L = Image.new("RGBA", L0.size); d = ImageDraw.Draw(L)
    for s in (-1, 1):
        d.polygon([(hx + s * 7, hy - 14), (hx + s * 17, hy - 38), (hx + s * 19, hy - 8)], fill=SK[1], outline=SK[0]); d.polygon([(hx + s * 10, hy - 14), (hx + s * 16, hy - 30), (hx + s * 17, hy - 11)], fill="#f0a8e8", outline="#b060c0")
        for py in (-24, -18): d.point((hx + s * 18, hy + py), fill="#e8e8f0")  # piercings
        d.polygon([(hx + s * 14, hy - 2), (hx + s * 23, hy + 4), (hx + s * 16, hy + 6), (hx + s * 22, hy + 11), (hx + s * 12, hy + 12)], fill=SK[1], outline=SK[0])  # bochecha peluda
    d.ellipse([hx - 16, hy - 21, hx + 16, hy + 10], fill=SK[1], outline=SK[0]); d.ellipse([hx - 12, hy - 19, hx, hy - 10], fill=SK[2])
    d.polygon([(hx - 10, hy), (hx + 10, hy), (hx + 9, hy + 14 + jaw), (hx + 4, hy + 19 + jaw), (hx - 4, hy + 19 + jaw), (hx - 9, hy + 14 + jaw)], fill="#c8c2ea", outline=SK[0])  # focinho
    for s in (-1, 1):  # listras de tigre no rosto
        d.polygon([(hx + s * 16, hy - 6), (hx + s * 9, hy - 3), (hx + s * 16, hy - 3)], fill=INK); d.polygon([(hx + s * 15, hy + 1), (hx + s * 10, hy + 4), (hx + s * 15, hy + 4)], fill=INK)
        d.polygon([(hx + s * 3, hy - 21), (hx + s * 5, hy - 15), (hx + s * 7, hy - 20)], fill=INK)
    if broken:
        d.ellipse([hx - 14, hy - 16, hx + 14, hy + 3], fill="#06040a")
        for k in range(7): x = hx - 12 + k * 4; d.line([x, hy - 4, x + (k % 2), hy + 3 + (k % 3) * 3], fill="#000000", width=2)
        for ex in (hx - 6, hx + 6): d.ellipse([ex - 4, hy - 11, ex + 4, hy - 3], fill="#34343c", outline="#9a9aa6"); d.point((ex, hy - 7), fill="#ffffff")
    else:
        for s in (-1, 1):
            ex = hx + s * 7
            d.polygon([(ex - 7, hy - 9), (ex - 5, hy - 15), (ex + 5, hy - 15), (ex + 7, hy - 9)], fill="#a456ec")  # sombra roxa
            if eyes in ("on", "confused"):
                d.ellipse([ex - 6, hy - 12, ex + 6, hy - 1], fill="#ffffff", outline=INK)
                ir = 3 if eyes == "on" else 2; ix = ex + (s if eyes == "confused" else 0)
                d.ellipse([ix - ir, hy - 9, ix + ir, hy - 9 + ir * 2], fill="#f2a41c", outline="#7a4200"); d.rectangle([ix - 1, hy - 8, ix, hy - 6 + ir - 2], fill="#000"); d.point((ix + 1, hy - 8), fill="#fff")
            else: d.arc([ex - 6, hy - 10, ex + 6, hy - 2], 200, 340, fill=INK, width=2)
            d.line([ex - 6, hy - 11, ex + 6, hy - 12], fill=INK, width=2)  # pálpebra
            for e in range(4): d.line([ex + s * (2 + e * 2), hy - 12 + e // 2, ex + s * (4 + e * 3), hy - 16 - (e == 3)], fill=INK)  # cílios longos
            if mood == "angry": d.line([ex - s * 6, hy - 18, ex + s * 5, hy - 14], fill=INK, width=3)
            else: d.line([ex - s * 5, hy - 18, ex, hy - 20, ex + s * 6, hy - 18], fill=INK)
    d.polygon([(hx - 4, hy + 1), (hx + 4, hy + 1), (hx, hy + 5)], fill=INK); d.point((hx - 1, hy + 2), fill="#6a5a8a")  # nariz
    d.rectangle([hx - 8, hy + 8, hx + 8, hy + 12 + jaw], fill="#2a0a1a"); d.ellipse([hx - 5, hy + 9 + jaw // 2, hx + 5, hy + 13 + jaw], fill="#ec74a6")
    for x in range(hx - 8, hx + 7, 3): d.polygon([(x, hy + 8), (x + 3, hy + 8), (x + 1, hy + 11)], fill="#ffffff"); d.polygon([(x, hy + 12 + jaw), (x + 3, hy + 12 + jaw), (x + 1, hy + 9 + jaw)], fill="#ffffff")
    for x in (hx - 8, hx + 6): d.polygon([(x, hy + 8), (x + 2, hy + 8), (x + 1, hy + 13)], fill="#ffffff")  # caninos
    d.line([hx - 8, hy + 7, hx - 2, hy + 6, hx, hy + 7, hx + 2, hy + 6, hx + 8, hy + 7], fill="#a05ee0", width=2); d.ellipse([hx - 7, hy + 12 + jaw, hx + 7, hy + 16 + jaw], fill="#a05ee0"); d.point((hx - 3, hy + 13 + jaw), fill="#e0b8ff")  # lábios lilás
    bangs(d, hx, hy)
    if broken:
        for k in range(3): lock(d, (hx - 12 + k * 9, hy - 18), (hx - 14 + k * 9, hy - 6), (hx - 16 + k * 10, hy + 6 + k % 2 * 5), 5, 1, HR[2], HR[0])
    Hs = L.resize((round(140 * 1.1), round(200 * 1.1)), Image.NEAREST); L0.paste(Hs, (round(hx - hx * 1.1), round(hy - hy * 1.1)), Hs); L = L0; d = ImageDraw.Draw(L)
    out = polish(L, 3, 22)
    if broken: out = holes(out, 77, [(cx - 15, 136, 6, 8), (cx + 8, 80 + y0, 5, 5)])
    return finish(out, 54, 20)
