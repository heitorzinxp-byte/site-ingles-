"""Conceito v2: Golden Freddy e Puppet, 3 poses cada (closes desenhados nativamente em 2x)."""
from PIL import Image, ImageDraw
import os
K = dict(ol="#140d06", g1="#ecc65a", g2="#c49a32", g3="#8f6d1f", g4="#5c4413", mz="#efd893", mz2="#cdb36a",
         h1="#5f3680", h2="#3b2052", h3="#8a5cb0", eye="#040305", pin="#f4f0ff", tooth="#e3d8b2",
         wire="#c0262e", wire2="#2b6cb0", rim="#6fa8ff", bg="#120f1a", sh="#07060b",
         p0="#0b0912", p1="#221d33", p2="#3a3456", prim="#a49ce0", m1="#f1ede4", m2="#c9c1b4", m3="#9a9184",
         tear="#7a3a9a", chin="#b0508a", btn="#efd9c4", red="#d42a36", red2="#8e1822", st="#e9e4dc")

def E(d, b, f, o=True):
    b = [min(b[0], b[2]), min(b[1], b[3]), max(b[0], b[2]), max(b[1], b[3])]
    if o: d.ellipse([b[0]-1, b[1]-1, b[2]+1, b[3]+1], fill=K["ol"])
    d.ellipse(b, fill=K[f])
def R(d, b, f, o=True):
    b = [min(b[0], b[2]), min(b[1], b[3]), max(b[0], b[2]), max(b[1], b[3])]
    if o: d.rectangle([b[0]-1, b[1]-1, b[2]+1, b[3]+1], fill=K["ol"])
    d.rectangle(b, fill=K[f])
def L(d, pts, f, w=1): d.line(pts, fill=K[f], width=w)

# ---------------- GOLDEN FREDDY ----------------
def gf_head(d, cx, cy, s=1, tilt=0, jaw=0, eyes="pin"):
    p = lambda v: int(round(v * s)); X = lambda v: cx + p(v); Y = lambda v: cy + p(v)
    t = p(tilt)
    for sx in (-1, 1):  # orelhas
        dy = t // 2 if sx < 0 else -t // 2
        E(d, [X(sx*17-7)+(t if sx > 0 else 0), Y(-23)+dy, X(sx*17+7)+(t if sx > 0 else 0), Y(-8)+dy], "g2")
        E(d, [X(sx*17-4)+(t if sx > 0 else 0), Y(-20)+dy, X(sx*17+4)+(t if sx > 0 else 0), Y(-11)+dy], "g4", o=False)
    E(d, [X(-23), Y(-19), X(23), Y(17)], "g2")
    E(d, [X(-3), Y(-16), X(22), Y(16)], "g3", o=False)
    E(d, [X(-21), Y(-18), X(9), Y(6)], "g1", o=False)
    d.arc([X(-23), Y(-19), X(23), Y(17)], -40, 40, fill=K["rim"], width=max(1, p(1)))  # luz de recorte fria
    hx = cx + t  # cartola
    R(d, [hx+p(-11), Y(-40), hx+p(9), Y(-19)], "h2"); d.rectangle([hx+p(-10), Y(-39), hx+p(-6), Y(-20)], fill=K["h1"])
    d.rectangle([hx+p(-11), Y(-25), hx+p(9), Y(-21)], fill=K["h3"])
    R(d, [hx+p(-18), Y(-20), hx+p(16), Y(-17)], "h2")
    for ex in (-10, 7):  # sobrancelhas + órbitas
        R(d, [X(ex-6), Y(-13)-(p(1) if ex < 0 else 0), X(ex+5), Y(-11)-(p(1) if ex < 0 else 0)], "g4", o=False)
        E(d, [X(ex-5), Y(-8), X(ex+5), Y(2)], "eye")
        if eyes == "pin": d.rectangle([X(ex), Y(-5), X(ex)+max(1, p(1)), Y(-5)+max(1, p(1))], fill=K["pin"])
        if eyes == "glow": E(d, [X(ex-2), Y(-6), X(ex+2), Y(-2)], "pin", o=False)
    E(d, [X(-14), Y(0), X(12), Y(15)], "mz"); E(d, [X(-4), Y(6), X(12), Y(15)], "mz2", o=False)
    E(d, [X(-6), Y(0), X(3), Y(6)], "g4"); d.point([(X(-3), Y(1))], fill=K["mz"])
    jy = Y(12) + p(jaw)
    if jaw:
        d.rectangle([X(-12), Y(12), X(10), jy], fill=K["eye"])
    for x in range(-10, 9, 4): d.rectangle([X(x), Y(11), X(x)+p(2), Y(13)], fill=K["tooth"])
    R(d, [X(-12), jy, X(10), jy+p(6)], "g2"); d.rectangle([X(-12), jy+p(4), X(10), jy+p(6)], fill=K["g3"])
    for x in range(-10, 9, 4): d.rectangle([X(x), jy, X(x)+p(2), jy+p(2)], fill=K["tooth"])
    for bx in (-13, 11): d.rectangle([X(bx), Y(12), X(bx)+p(1), Y(13)], fill=K["g4"])  # parafusos
    for q in ((-18, -2), (14, -14), (-3, -16), (-16, 8)): d.point([(X(q[0]), Y(q[1]))], fill=K["g4"])

def gf_body(d, cx, top, seated=False):
    E(d, [cx-29, top, cx+29, top+63], "g2")
    E(d, [cx+2, top+4, cx+28, top+60], "g3", o=False)
    E(d, [cx-26, top+2, cx+12, top+50], "g1", o=False)
    L(d, [cx+28, top+16, cx+28, top+48], "rim")
    E(d, [cx-16, top+20, cx+14, top+55], "mz"); E(d, [cx-4, top+28, cx+14, top+55], "mz2", o=False)
    d.polygon([(cx-13, top+1), (cx-2, top+7), (cx-13, top+13)], fill=K["h1"], outline=K["ol"])
    d.polygon([(cx+11, top+1), (cx, top+7), (cx+11, top+13)], fill=K["h1"], outline=K["ol"])
    R(d, [cx-3, top+3, cx+1, top+11], "h3")
    d.rectangle([cx+15, top+6, cx+22, top+13], fill=K["eye"])
    L(d, [cx+17, top+9, cx+24, top+20], "wire"); L(d, [cx+20, top+9, cx+27, top+17], "wire2")
    for q in ((cx-20, top+30), (cx+6, top+44), (cx-8, top+16), (cx+18, top+34)): d.point([q], fill=K["g4"])
    for sx in (-1, 1):
        ax, ln = cx + sx*32, (40 if not seated else 48)
        R(d, [ax-6, top+6, ax+6, top+ln], "g2" if sx < 0 else "g3")
        L(d, [ax-6, top+22, ax+6, top+22], "g4")                       # junta do cotovelo
        E(d, [ax-8, top+ln-2, ax+8, top+ln+12], "g2")
        for f in (-4, 0, 4): d.rectangle([ax+f, top+ln+10, ax+f+1, top+ln+13], fill=K["g3"])  # dedos
    if seated:
        for sx in (-1, 1):
            E(d, [cx+sx*16-12, top+52, cx+sx*16+12, top+70], "g2")
            E(d, [cx+sx*23-9, top+62, cx+sx*23+9, top+77], "mz"); E(d, [cx+sx*23-5, top+66, cx+sx*23+5, top+74], "mz2", o=False)
    else:
        for sx in (-1, 1):
            R(d, [cx+sx*14-8, top+56, cx+sx*14+8, top+84], "g2" if sx < 0 else "g3")
            L(d, [cx+sx*14-8, top+70, cx+sx*14+8, top+70], "g4")
            E(d, [cx+sx*14-11, top+80, cx+sx*14+11, top+92], "g2")

# ---------------- PUPPET ----------------
def pp_head(d, cx, cy, s=1, tilt=0, eyes="pin"):
    p = lambda v: int(round(v * s)); X = lambda v: cx + p(v) + p(tilt); Y = lambda v: cy + p(v)
    E(d, [X(-14), Y(-17), X(14), Y(17)], "m1")
    E(d, [X(0), Y(-10), X(14), Y(17)], "m2", o=False)
    E(d, [X(-12), Y(-16), X(6), Y(4)], "m1", o=False)
    for ex in (-7, 6):
        E(d, [X(ex-4), Y(-8), X(ex+4), Y(2)], "p0")
        if eyes == "pin": d.rectangle([X(ex), Y(-4), X(ex)+max(1, p(1)), Y(-4)+max(1, p(1))], fill=K["pin"])
        if eyes == "wide": E(d, [X(ex-1), Y(-5), X(ex+1), Y(-2)], "pin", o=False)
        d.rectangle([X(ex), Y(2), X(ex)+max(1, p(1)) - (0 if s > 1 else 1), Y(14)], fill=K["tear"])  # lágrimas
        E(d, [X(ex-3) + (p(-2) if ex < 0 else p(2)), Y(5), X(ex+2) + (p(-2) if ex < 0 else p(2)), Y(9)], "red", o=False)
    d.pieslice([X(-7), Y(3), X(7), Y(17)], 0, 180, fill=K["ol"])          # boca aberta
    L(d, [X(-6), Y(10), X(6), Y(10)], "red", max(1, p(1)))                  # lábio
    d.arc([X(-5), Y(13), X(5), Y(19)], 20, 160, fill=K["chin"], width=max(1, p(1)))  # queixo

def pp_full(d, cx, g, pose="stand"):
    sh = 64  # ombro
    lean = 6 if pose == "attack" else 0
    # pernas
    legs = [(cx-6, cx-8), (cx+4, cx+6)] if pose == "stand" else [(cx-6, cx-24), (cx+4, cx+16)]
    for hip, foot in legs:
        L(d, [hip, 118, foot, g-2], "ol", 6); L(d, [hip, 118, foot, g-2], "p1", 4)
        for k in (0.78, 0.86, 0.94):
            yy = int(118 + (g-2-118) * k); xx = int(hip + (foot-hip) * k)
            d.rectangle([xx-2, yy, xx+2, yy+1], fill=K["st"])
        d.polygon([(foot-3, g-3), (foot+5 if foot >= hip else foot-7, g-1), (foot-3, g)], fill=K["p1"], outline=K["ol"])
    # tronco afunilado
    T = [(cx-15+lean, sh), (cx+15+lean, sh), (cx+5+lean//2, 120), (cx-5+lean//2, 120)]
    d.polygon([(x-1 if i in (0, 3) else x+1, y) for i, (x, y) in enumerate(T)], fill=K["ol"])
    d.polygon(T, fill=K["p1"])
    d.polygon([(cx+6+lean, sh+1), (cx+14+lean, sh+1), (cx+5+lean//2, 118), (cx+2+lean//2, 118)], fill=K["p0"])
    L(d, [(cx+15+lean, sh+1), (cx+6+lean//2, 118)], "prim")
    L(d, [(cx-11+lean, sh+3), (cx-4+lean//2, 112)], "p2")
    # braços longos (3px) + listras + dedos
    if pose == "stand":
        arms = [((cx-15, sh+2), (cx-20, 100), (cx-18, 146)), ((cx+15, sh+2), (cx+20, 100), (cx+18, 146))]
    else:
        arms = [((cx-15+lean, sh+2), (cx-30, 84), (cx-40, 70)), ((cx+15+lean, sh+2), (cx+40, 70), (cx+70, 68))]
    for a, b, c in arms:
        for seg in ((a, b), (b, c)):
            L(d, list(seg), "ol", 5); L(d, list(seg), "p1", 3)
        for k in (0.55, 0.7, 0.85):
            xx, yy = int(b[0] + (c[0]-b[0]) * k), int(b[1] + (c[1]-b[1]) * k)
            d.rectangle([xx-2, yy-1, xx+2, yy], fill=K["st"])
        dx, dy = (c[0]-b[0]), (c[1]-b[1]); n = max(abs(dx), abs(dy)) or 1
        ux, uy = dx / n, dy / n
        for o in (-2, 0, 2):  # dedos longos
            L(d, [c, (int(c[0]+ux*9 - uy*o), int(c[1]+uy*9 + ux*o))], "p2", 1)
    # pescoço + cabeça
    L(d, [(cx+lean, sh-6), (cx+lean, sh)], "ol", 5); L(d, [(cx+lean, sh-6), (cx+lean, sh)], "p2", 3)
    pp_head(d, cx+lean, sh-21, 1, tilt=3 if pose == "stand" else -2, eyes="pin" if pose == "stand" else "wide")

def _main():
    # ---------------- montagem ----------------
    W, H, G = 140, 200, 188
    def panel(fn):
        im = Image.new("RGB", (W, H), K["bg"]); d = ImageDraw.Draw(im)
        d.ellipse([20, G-6, 120, G+4], fill=K["sh"]); fn(d); return im
    gf = [panel(lambda d: (gf_body(d, 70, 92), gf_head(d, 70, 72))),
          panel(lambda d: (gf_body(d, 70, 108, True), gf_head(d, 76, 98, tilt=6, eyes="none"))),
          panel(lambda d: gf_head(d, 70, 110, s=2, tilt=4, jaw=5, eyes="glow"))]
    pp = [panel(lambda d: pp_full(d, 70, G, "stand")),
          panel(lambda d: pp_full(d, 60, G, "attack")),
          panel(lambda d: pp_head(d, 70, 100, s=2.5, tilt=2, eyes="wide"))]
    sheet = Image.new("RGB", (W*3 + 40, H*2 + 30), "#000")
    for r, row in enumerate((gf, pp)):
        for i, im in enumerate(row): sheet.paste(im, (10 + i*(W+10), 10 + r*(H+10)))
    out = os.path.dirname(os.path.abspath(__file__))
    sheet.resize((sheet.width*3, sheet.height*3), Image.NEAREST).save(os.path.join(out, "personagens_v2.png"), optimize=True)
    print("ok")
if __name__ == '__main__':
    _main()
