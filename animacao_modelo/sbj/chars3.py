"""SvBB Etapa 1: Springtrap (FNaF3), Balloon Boy e JJ (FNaF2). Sprites 140x200, pés em (70,188)."""
import os, sys, random
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "fvf"))
from chars import SE, SR, finish, flip
OG = ("#3e4a16", "#6e7a28", "#9ea444"); OD = ("#22280c", "#3a4416", "#56601e"); MT = ("#3a3a40", "#6e6e78", "#a8a8b4"); WR = ("#a03428", "#c87a3a", "#4a6ab0")
def spring(step=0, lean=0, tilt=0, eyes="on", arm=0, crouch=0, jaw=0):
    """arm: 0 solto, 1 braço estendido/apontando. eyes: on/glow/off"""
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = crouch; r = random.Random(4)
    for s, sx in ((-1, 60), (1, 80)):  # pernas com buracos e fios + pés de endoesqueleto com garras
        fx = sx + s * step * 7 + lean // 4; ty = 186 - (4 if step and s == (1 if step > 0 else -1) else 0)
        SR(d, [sx - 8 + lean // 3, 128 + y0, sx + 8 + lean // 3, 152 + y0], OG); SR(d, [fx - 7, 154 + y0 // 2, fx + 7, ty - 12], OG)
        for k in range(3): d.line([fx - 4 + k * 4, ty - 14, fx - 5 + k * 4, ty - 6], fill=WR[k % 3])  # fios soltos
        d.rectangle([fx - 3, ty - 12, fx + 3, ty - 5], fill=MT[1]); d.polygon([(fx - 10, ty), (fx - 7, ty - 6), (fx + 8, ty - 6), (fx + 11, ty)], fill=MT[0])
        for k in (-8, -3, 2, 7): d.line([fx + k, ty - 1, fx + k + 2, ty + 1], fill=MT[2])
        d.ellipse([sx - 5 + lean // 3, 136 + y0, sx + 1 + lean // 3, 142 + y0], fill="#140c08"); d.line([sx - 3 + lean // 3, 140 + y0, sx - 4 + lean // 3, 147 + y0], fill=WR[0])
        d.rectangle([sx - 6 + lean // 3, 151 + y0, sx + 6 + lean // 3, 155 + y0], fill=MT[1]); d.point((sx + lean // 3, 153 + y0), fill=MT[2])  # joelho de metal
        d.rectangle([fx - 2, 162 + y0 // 2, fx + 3, 168 + y0 // 2], fill="#140c08"); d.line([fx, 163 + y0 // 2, fx + 1, 170 + y0 // 2], fill=WR[1])
    SR(d, [cx - 19, 112 + y0, cx + 19, 132 + y0], OG)  # pélvis
    SR(d, [cx - 23, 64 + y0, cx + 23, 114 + y0], OG)  # tronco
    for (a, b, w, h) in ((-14, 74, 12, 14), (4, 86, 10, 12), (-8, 100, 8, 8), (12, 70, 6, 6)):  # buracos com fios e metal
        d.rectangle([cx + a, b + y0, cx + a + w, b + y0 + h], fill="#140c08")
        for k in range(3): d.line([cx + a + 2 + k * 3, b + y0 + 1, cx + a + 1 + k * 3, b + y0 + h - 1], fill=WR[(k + a) % 3])
    d.rectangle([cx - 3, 104 + y0, cx + 3, 114 + y0], fill=MT[1])  # coluna exposta
    d.line([cx - 21, 66 + y0, cx - 21, 110 + y0], fill=OG[2], width=2); d.line([cx + 20, 68 + y0, cx + 20, 110 + y0], fill=OG[0], width=3)  # luz/sombra lateral
    d.arc([cx - 18, 60 + y0, cx + 18, 84 + y0], 20, 160, fill=OD[1], width=2); d.line([cx - 22, 96 + y0, cx + 22, 96 + y0], fill=OD[1])  # placas do peito
    for q in ((-17, 68), (16, 68), (-17, 108), (16, 108), (-12, 118), (12, 118)): d.rectangle([cx + q[0], q[1] + y0, cx + q[0] + 1, q[1] + 1 + y0], fill=MT[2])  # parafusos
    for _ in range(40):  # textura de pelúcia gasta
        x, y = cx + r.randint(-20, 20), r.randint(66, 128) + y0; d.point((x, y), fill=r.choice([OG[0], OG[2], OD[1]]))
    for (a, b) in ((-14, 88), (4, 98), (12, 82)):  # fios pendurados saindo dos buracos
        d.line([cx + a + 3, b + y0, cx + a + 1, b + 10 + y0], fill=WR[0]); d.line([cx + a + 6, b + y0, cx + a + 8, b + 8 + y0], fill=WR[1])
    for s_ in (-1, 1): SE(d, [cx + s_ * 24 - 8, 62 + y0, cx + s_ * 24 + 8, 76 + y0], OG, 2); d.rectangle([cx + s_ * 24 - 2, 66 + y0, cx + s_ * 24 + 2, 70 + y0], fill="#140c08")  # ombreiras rasgadas
    def armseg(sh, el, ha):
        d.line([sh, el], fill=OG[1], width=12); d.line([el, ha], fill=OG[1], width=10); d.ellipse([el[0] - 3, el[1] - 3, el[0] + 3, el[1] + 3], fill=MT[1])
        d.rectangle([el[0] - 3, el[1] - 9, el[0] + 1, el[1] - 5], fill="#140c08"); d.line([el[0] - 1, el[1] - 8, el[0] - 2, el[1] - 2], fill=WR[0]); d.line([sh[0], sh[1] + 2, el[0], el[1]], fill=OG[2]); SE(d, [ha[0] - 8, ha[1] - 6, ha[0] + 8, ha[1] + 10], OG, 2)
        for k in range(3): d.line([ha[0] - 6 + k * 5, ha[1] + 8, ha[0] - 6 + k * 5, ha[1] + 12], fill=OG[0], width=2)
    armseg((cx - 25, 70 + y0), (cx - 32, 94 + y0), (cx - 30, 116 + y0))
    armseg((cx + 25, 70 + y0), (cx + 44, 74 + y0) if arm else (cx + 32, 94 + y0), (cx + 62, 72 + y0) if arm else (cx + 30, 116 + y0))
    d.rectangle([cx - 4, 60 + y0, cx + 4, 68 + y0], fill=MT[1])  # pescoço
    hx, hy = cx + tilt, 48 + y0
    d.polygon([(hx - 12, hy - 14), (hx - 20, hy - 42), (hx - 10, hy - 45), (hx - 4, hy - 16)], fill=OG[1]); d.line([hx - 14, hy - 38, hx - 8, hy - 20], fill=OG[0], width=2)  # orelha esquerda
    d.polygon([(hx + 4, hy - 16), (hx + 10, hy - 36), (hx + 24, hy - 44), (hx + 26, hy - 38), (hx + 14, hy - 30), (hx + 12, hy - 14)], fill=OG[1])  # orelha direita quebrada/dobrada
    d.line([hx + 9, hy - 33, hx + 8, hy - 40], fill=WR[0]); d.line([hx + 12, hy - 34, hx + 15, hy - 41], fill=WR[1])
    SE(d, [hx - 22, hy - 20, hx + 22, hy + 20], OG, 4)
    d.rectangle([hx + 8, hy - 16, hx + 12, hy - 10], fill="#140c08")  # rasgo na testa
    SE(d, [hx - 14, hy + 2, hx + 14, hy + 18 + jaw], OG, 2)  # focinho/maxilar
    d.rectangle([hx - 12, hy + 8, hx + 12, hy + 15 + jaw], fill="#140c08")
    for t in range(-11, 12, 4): d.rectangle([hx + t, hy + 8, hx + t + 2, hy + 11], fill="#d8d0b0"); d.rectangle([hx + t + 1, hy + 12 + jaw, hx + t + 3, hy + 15 + jaw], fill="#d8d0b0")  # dentes
    SE(d, [hx - 5, hy, hx + 5, hy + 6], ("#2a1408", "#4a2a14", "#6a4a2a"), 1)  # nariz
    for s in (-1, 1):
        ex = hx + s * 10; d.ellipse([ex - 7, hy - 11, ex + 7, hy + 1], fill="#0c0806")
        if eyes != "off":
            d.ellipse([ex - 5, hy - 9, ex + 5, hy - 1], fill="#d8d8c4" if eyes == "on" else "#0c0806"); d.rectangle([ex - 1, hy - 6, ex + 1, hy - 4], fill="#1a1a1a" if eyes == "on" else "#f0f0e0")
        d.line([ex - 8, hy - 12 + (s > 0), ex + 7, hy - 13 - (s > 0)], fill=OD[0], width=3)  # pálpebra pesada
    for _ in range(4): x = r.randint(-18, 18); d.line([hx + x, hy - 18, hx + x + r.randint(-3, 3), hy - 24], fill=WR[r.randint(0, 1)])  # fios na cabeça
    return finish(L, 7, 320)
# ---------------- BB / JJ (v3: fiel às referências) ----------------
import numpy as np
PAL = {"bb": dict(st=("#d8283a", "#2c3cb8"), pant=("#0e1650", "#1e2c8a", "#3448b8"), iris=("#1a5ab0", "#3a9aec", "#9ad4ff"), nose=("#b8481a", "#e8762a"), prop=("#b82a1a", "#e85a2a"), hair=True, btn=("#7a7a80", "#c8c8d0")),
       "jj": dict(st=("#7a3ac8", "#2c3cb8"), pant=("#0e1650", "#1e2c8a", "#3448b8"), iris=("#a01a8a", "#e04ac8", "#ffa0ec"), nose=("#b82a7a", "#f05aa8"), prop=("#a01a6a", "#e83a9a"), hair=False, btn=("#2a2a50", "#5a5a90"))}
SK = ("#c8805a", "#f2b48a", "#ffdcbc")
def _part(L, box, shape, draw, r=10, light=1.0):
    """desenha 'draw' numa camada, recorta pela forma e aplica sombreado 3D (luz de cima-esquerda)"""
    T = Image.new("RGBA", L.size); draw(ImageDraw.Draw(T)); M = Image.new("L", L.size); dm = ImageDraw.Draw(M)
    (dm.ellipse if shape == "e" else lambda b, fill: dm.rounded_rectangle(b, r, fill=fill))(box, fill=255)
    a = np.array(T).astype(float); x0, y0, x1, y1 = box; H_, W_ = a.shape[:2]; yy, xx = np.mgrid[0:H_, 0:W_]
    u = (xx - (x0 + x1) / 2) / max(1, (x1 - x0) / 2); v = (yy - (y0 + y1) / 2) / max(1, (y1 - y0) / 2)
    f = np.clip(1.05 - 0.38 * np.clip(u * u + v * v, 0, 1) ** 1.5 - 0.16 * (u + v) * light, 0.55, 1.25)
    a[..., :3] = np.clip(a[..., :3] * f[..., None], 0, 255); a[..., 3] = np.minimum(a[..., 3], np.array(M))
    L.alpha_composite(Image.fromarray(a.astype(np.uint8)))
def _stripes(cols, w, box):
    def f(d):
        for k, x in enumerate(range(box[0] - w, box[2] + w, w)): d.rectangle([x, box[1], x + w - 1, box[3]], fill=cols[k % 2])
    return f
def kid(who="bb", arms="hold", mouth="smile", eyes="normal", jump=0, step=0, lean=0, balloon=True, sign=True, sit=False, deflate=0):
    """arms: hold/point/up/cover/none/push. mouth: smile/open/o/flat/grin. eyes: normal/wide/closed/shine/side"""
    p = PAL[who]; L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = -jump + (14 if sit else 0)
    SHOE = ("#4a2410", "#8a4a22", "#c07a40")
    fill = lambda c: (lambda dd: dd.rectangle([0, 0, 140, 200], fill=c))
    if not sit:  # pernas curtas com juntas + sapatos
        for s in (-1, 1):
            fx = cx + s * 12 + s * step * 5; ty = 186 - (4 if step and s == (1 if step > 0 else -1) else 0) - jump
            _part(L, [fx - 7, 156 + y0, fx + 7, ty - 4], "r", fill(p["pant"][1]), 5); SE(d, [fx - 6, ty - 13, fx + 6, ty - 8], p["pant"], 1)
            _part(L, [fx - 13 + s * 2, ty - 8, fx + 13 + s * 2, ty + 2], "e", fill(SHOE[1]))
    else:
        for s in (-1, 1): _part(L, [cx + s * 17 - 11, 168 + y0, cx + s * 17 + 11, 180 + y0], "e", fill(SHOE[1]))
    _part(L, [cx - 29, 126 + y0, cx + 29, 168 + y0], "e", fill(p["pant"][1]))  # calça bufante
    d.line([cx, 152 + y0, cx, 166 + y0], fill=p["pant"][0])
    sb = [cx - 25, 98 + y0, cx + 25, 142 + y0]; _part(L, sb, "r", _stripes(p["st"], 5, sb), 14)  # camisa listrada vertical
    for by in (112, 126): _part(L, [cx - 5, by + y0, cx + 5, by + 10 + y0], "e", fill(p["btn"][1])); d.point([(cx - 2, by + 4 + y0), (cx + 1, by + 4 + y0), (cx - 2, by + 6 + y0), (cx + 1, by + 6 + y0)], fill=p["btn"][0])
    def arm(sh, ha, s):
        sl = (sh[0] + s * 2, sh[1] + 2); _part(L, [sl[0] - 9, sl[1] - 8, sl[0] + 9, sl[1] + 8], "e", _stripes(p["st"], 4, [sl[0] - 9, 0, sl[0] + 9, 200]))  # manga bufante
        el = ((sl[0] + ha[0]) // 2, (sl[1] + ha[1]) // 2)
        d.line([sl, el], fill=SK[0], width=8); d.line([sl, el], fill=SK[1], width=5); d.line([el, ha], fill=SK[0], width=8); d.line([el, ha], fill=SK[1], width=5)
        _part(L, [el[0] - 4, el[1] - 4, el[0] + 4, el[1] + 4], "e", fill(SK[1])); _part(L, [ha[0] - 7, ha[1] - 7, ha[0] + 7, ha[1] + 7], "e", fill(SK[2]))
    shL, shR = (cx - 24, 108 + y0), (cx + 24, 108 + y0)
    A = {"hold": ((cx - 42, 96), (cx + 42, 112)), "point": ((cx - 38, 128), (cx + 50, 90)), "up": ((cx - 38, 74), (cx + 38, 74)), "cover": ((cx - 2, 84), (cx + 38, 130)), "reach": ((cx - 34, 134), (cx + 46, 82)),
         "none": ((cx - 34, 134), (cx + 34, 134)), "push": ((cx - 30, 126), (cx + 48, 108))}[arms]
    hL, hR = (A[0][0], A[0][1] + y0), (A[1][0], A[1][1] + y0)
    if balloon and arms in ("hold", "point", "none"):  # balão listrado com vareta
        bx, by = hL[0] - 4, hL[1] - 64; rr = max(4, 18 - deflate); d.line([hL, (bx, by + rr)], fill="#f0ece0", width=2)
        cA, cB = (("#e02a2a", "#f0b020") if who == "bb" else ("#e04ab8", "#f6eef6"))
        _part(L, [bx - rr, by - rr - 3, bx + rr, by + rr], "e", lambda dd: [dd.rectangle([0, 0, 140, 200], fill=cA), dd.polygon([(bx - rr, by - 2), (bx + rr, by - rr), (bx + rr, by - rr + 9), (bx - rr, by + 7)], fill=cB)])
        d.ellipse([bx - rr // 2 - 2, by - rr // 2 - 3, bx - rr // 2 + 2, by - rr // 2], fill="#ffffff")
    arm(shL, hL, -1)
    hx, hy = cx, 66 + y0  # cabeça grande e redonda
    _part(L, [hx - 30, hy - 28, hx + 30, hy + 30], "e", fill(SK[1]))
    if p["hair"]:
        for s in (-1, 1): d.polygon([(hx + s * 29, hy - 14), (hx + s * 31, hy - 2), (hx + s * 27, hy + 6), (hx + s * 24, hy - 12)], fill="#7a3a1a"); d.line([hx + s * 28, hy - 10, hx + s * 27, hy + 2], fill="#a8562a")
    cb = [hx - 30, hy - 38, hx + 30, hy + 2]  # gorro listrado
    T = Image.new("RGBA", L.size); _stripes(p["st"], 6, cb)(ImageDraw.Draw(T)); M = Image.new("L", L.size); ImageDraw.Draw(M).chord(cb, 180, 360, fill=255)
    C = Image.new("RGBA", L.size); C.paste(T, mask=M); L.alpha_composite(C); _part(L, cb[:3] + [hy - 18], "e", lambda dd: None)
    d.arc([hx - 30, hy - 40, hx + 30, hy - 14], 200, 340, fill="#ffffff40")
    d.rounded_rectangle([hx - 30, hy - 22, hx + 30, hy - 17], 2, fill=p["st"][1]); d.line([hx - 29, hy - 21, hx + 29, hy - 21], fill="#6a7ae0")
    d.rectangle([hx - 1, hy - 46, hx + 1, hy - 38], fill="#e0c040"); SE(d, [hx - 3, hy - 41, hx + 3, hy - 36], ("#806020", "#c0a030", "#f0d860"), 1)
    d.polygon([(hx, hy - 46), (hx - 16, hy - 50), (hx - 17, hy - 45)], fill=p["prop"][1]); d.polygon([(hx, hy - 46), (hx + 16, hy - 43), (hx + 15, hy - 48)], fill=p["prop"][0])
    for s in (-1, 1): _part(L, [hx + s * 21 - 6, hy + 4, hx + s * 21 + 6, hy + 15], "e", fill("#f0707a"))  # bochechas rosadas
    for s in (-1, 1):  # olhos grandes
        ex, ey = hx + s * 11, hy - 4
        if eyes == "closed": d.arc([ex - 8, ey - 6, ex + 8, ey + 4], 200, 340, fill="#1a1010", width=2); continue
        w = 10 if eyes == "wide" else 9; d.ellipse([ex - w, ey - 10, ex + w, ey + 9], fill="#1a1010"); d.ellipse([ex - w + 1, ey - 9, ex + w - 1, ey + 8], fill="#ffffff")
        d.arc([ex - w + 1, ey - 9, ex + w - 1, ey + 8], 180, 360, fill="#d8d8e0")
        ox = 3 if eyes == "side" else 0; ir = 4 if eyes == "wide" else 6
        d.ellipse([ex - ir + ox, ey - ir, ex + ir + ox, ey + ir], fill=p["iris"][0]); d.ellipse([ex - ir + 1 + ox, ey - ir + 1, ex + ir - 1 + ox, ey + ir - 1], fill=p["iris"][1])
        d.chord([ex - ir + 1 + ox, ey - ir + 1, ex + ir - 1 + ox, ey + ir - 1], 20, 160, fill=p["iris"][2]); d.ellipse([ex - 2 + ox, ey - 2, ex + 2 + ox, ey + 2], fill="#08060a")
        d.rectangle([ex - 3 + ox, ey - 4, ex - 2 + ox, ey - 3], fill="#fff")
        if eyes == "shine": d.rectangle([ex + 2 + ox, ey - 6, ex + 4 + ox, ey - 4], fill="#fff")
    d.polygon([(hx - 4, hy + 4), (hx + 4, hy + 4), (hx, hy + 11)], fill=p["nose"][1]); d.line([hx + 1, hy + 9, hx + 3, hy + 5], fill=p["nose"][0])
    if mouth in ("smile", "grin", "open"):  # boca larga, dentes uniformes em cima e embaixo
        o = 5 if mouth == "open" else (2 if mouth == "grin" else 0); mb = [hx - 17, hy + 2 - o, hx + 17, hy + 27 + o]
        M = Image.new("L", L.size); ImageDraw.Draw(M).chord(mb, 0, 180, fill=255); T = Image.new("RGBA", L.size); dt = ImageDraw.Draw(T)
        dt.rectangle([0, 0, 140, 200], fill="#4a0c14"); dt.ellipse([hx - 8, hy + 20 + o, hx + 8, hy + 30 + o], fill="#c83a4a")
        dt.rectangle([0, hy + 14 - o // 2, 140, hy + 18 - o // 2], fill="#fffaf0"); dt.rectangle([0, hy + 23 + o, 140, hy + 27 + o], fill="#fffaf0")
        for t in range(-15, 16, 5): dt.line([hx + t, hy + 14 - o // 2, hx + t, hy + 18 - o // 2], fill="#b8b0a8"); dt.line([hx + t + 2, hy + 23 + o, hx + t + 2, hy + 27 + o], fill="#b8b0a8")
        C = Image.new("RGBA", L.size); C.paste(T, mask=M); L.alpha_composite(C); d.arc(mb, 0, 180, fill="#2a0808", width=1); d.line([mb[0], hy + 14 - o // 2, mb[2], hy + 14 - o // 2], fill="#2a0808")
    elif mouth == "o": d.ellipse([hx - 6, hy + 13, hx + 6, hy + 25], fill="#4a0c14"); d.ellipse([hx - 3, hy + 19, hx + 3, hy + 24], fill="#c83a4a")
    else: d.line([hx - 9, hy + 17, hx + 9, hy + 17], fill="#4a0c14", width=2)
    if sign and arms in ("hold", "none"):  # placa (rabiscos)
        sx, sy = hR[0] + 4, hR[1] - 30; d.rectangle([sx - 2, sy, sx + 2, hR[1] + 12], fill="#a0683a"); d.line([sx - 2, sy, sx - 2, hR[1] + 12], fill="#6a3a1a")
        d.rectangle([sx - 20, sy - 12, sx + 20, sy + 6], fill="#f4ead0", outline="#3a2a1a"); d.line([sx - 19, sy + 5, sx + 19, sy + 5], fill="#c8b890")
        for k in range(3): d.line([sx - 15 + k * 11, sy - 4, sx - 9 + k * 11, sy - 2], fill="#2a1a10", width=2)
    if arms == "cover": arm(shL, hL, -1)
    arm(shR, hR, 1)
    return finish(L, 9 if who == "bb" else 10, 60)
if __name__ == "__main__":
    P = [spring(), spring(step=1, tilt=-4), spring(arm=1, tilt=4, eyes="glow"),
         kid("bb"), kid("bb", "point", "grin", "shine"), kid("bb", "up", "open", "wide", jump=14), kid("bb", "cover", "o", "wide", balloon=False), kid("bb", "none", "flat", "closed", sit=True, sign=False, deflate=8),
         kid("jj"), kid("jj", "point", "smile", "shine", sign=False), kid("jj", "up", "open", "wide", jump=10), kid("jj", "cover", "flat", "side", balloon=False)]
    sh = Image.new("RGBA", (140 * 12, 200), "#120e14")
    for i, s in enumerate(P): sh.alpha_composite(s, (i * 140, 0))
    sh.resize((sh.width * 2, sh.height * 2), Image.NEAREST).convert("RGB").save(os.path.join(H, "folha_modelo.png")); print("ok")
