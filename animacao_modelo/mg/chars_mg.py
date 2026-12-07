"""Mangle: reaproveita sprites do projeto (Toys/Mangle/BB = tvw/chars5, Puppet = gf_vs_puppet, cupcake = r3b)."""
import os, sys, math
S = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(S, "..", "tvw"))
from PIL import Image, ImageDraw
from chars5 import toy, mangle, bb
_PP = "/home/user/site-ingles-/animacao_modelo/gf_vs_puppet/etapa2"; sys.path.insert(0, _PP)
_src = open(os.path.join(_PP, "sprites.py")).read().split("prev_dir =")[0]; _g = {"__file__": os.path.join(_PP, "sprites.py")}; exec(_src, _g)
def puppet(**o): return _g["frame"]("puppet", o)
import numpy as np
for _p in ("sbj", "rox"): sys.path.insert(0, os.path.join(S, "..", _p))
import video6 as V6  # cupcake refinado do TVW (v10)
def cupcake(im, x, y, sc=1., squash=1., eyes="on", t=0, red=0., mouth="smile"):
    L = Image.new("RGBA", im.size); V6.cupcake(L, x, y, sc, squash, "on" if eyes in ("on", "worry") else eyes, t)
    if red:
        a = np.array(L).astype(np.float32); m = (a[..., 0] > 150) & (a[..., 1] < 140) & (a[..., 2] > 60) & (a[..., 3] > 0)
        a[m, :3] = a[m, :3] * (1 - red) + np.array([235, 28, 28]) * red; L = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(L); w, h = 16 * sc / squash ** .5, 24 * sc * squash; ty = y - h * .42
    if eyes == "worry":
        for sx in (-1, 1): ex, ey = x + sx * w * .44, y - h * .62; d.line([ex - 4 * sc, ey - 5 * sc + sx * 2 * sc, ex + 4 * sc, ey - 5 * sc - sx * 2 * sc], fill="#000", width=max(1, int(sc)))
    if mouth == "o": d.rectangle([x - w * .3, ty - 2, x + w * .3, ty + h * .18], fill="#e0306e" if not red else (235, 28, 28)); d.ellipse([x - 2.2 * sc, ty - 1, x + 2.2 * sc, ty + 3.5 * sc], fill="#2a0010", outline="#000")
    im.alpha_composite(L)
PU, YE = ("#3a1060", "#8a3ad8", "#c890ff"), ("#6a4a00", "#f0c020", "#fff08a")
def socket(im, x, y, kind="circle", plugged=False):  # tomada grande 22x26 (centro x, base y)
    d = ImageDraw.Draw(im); c = PU if kind == "circle" else YE
    d.rounded_rectangle([x - 11, y - 26, x + 11, y], 4, fill="#0e0a14"); d.rounded_rectangle([x - 10, y - 25, x + 9, y - 1], 3, fill=c[1]); d.rounded_rectangle([x - 8, y - 23, x - 2, y - 17], 2, fill=c[2])
    if kind == "circle": d.ellipse([x - 5, y - 18, x + 5, y - 8], outline="#ffffff", width=2)
    else: d.polygon([(x, y - 19), (x + 6, y - 8), (x - 6, y - 8)], outline="#ffffff"); d.polygon([(x, y - 17), (x + 4, y - 9), (x - 4, y - 9)], outline="#ffffff")
def plug(im, x, y):  # plugue amarelo com triângulo (centro x,y)
    d = ImageDraw.Draw(im); d.rounded_rectangle([x - 8, y - 9, x + 8, y + 9], 3, fill="#0e0a14"); d.rounded_rectangle([x - 7, y - 8, x + 6, y + 7], 2, fill=YE[1]); d.line([x - 5, y - 6, x - 5, y + 4], fill=YE[2])
    d.polygon([(x, y - 5), (x + 5, y + 4), (x - 5, y + 4)], fill="#1a1000")
def cable(im, pts, w=4):
    d = ImageDraw.Draw(im); d.line(pts, fill="#0e0a14", width=w + 2, joint="curve"); d.line(pts, fill="#3a3a48", width=w, joint="curve"); d.line([(p[0] - 1, p[1] - 1) for p in pts], fill="#6a6a7a", width=1)
from chars5 import cap, SE, SR, joint, eye, teeth, finish, BK
CRM, SAL, BOW = ("#9a8a6a", "#e6dabe", "#fff6e2"), ("#a83848", "#ec7880", "#ffb0b4"), ("#6a0812", "#c8202e", "#ff5a66")
def mangle_fixed(arm=0, eyes="on", jaw=2, tilt=0, step=0, thumbs=False):
    """Mangle consertada (referência enviada): creme, peito/short salmão, gancho, laço vermelho. 140x200, pés (70,188)."""
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70
    for s in (-1, 1):  # pernas grossas segmentadas + pés com dedos rosa
        k = step * s; fx = cx + s * 15 + k * 3; fy = 188 - (3 if k > 0 else 0)
        SR(d, [cx + s * 15 - 13, 116, cx + s * 15 + 12, 150], CRM, 9); joint(d, (cx + s * 15, 152), 4); SR(d, [fx - 9, 152, fx + 9, fy - 10], CRM, 6)
        SR(d, [fx - 13, fy - 12, fx + 13, fy], CRM, 5); [d.ellipse([fx + o - 2, fy - 4, fx + o + 2, fy], fill=SAL[1], outline=SAL[0]) for o in (-8, -3, 2, 7)]
    d.line([cx + 18, 128, cx + 22, 132], fill="#7a2a40", width=3); d.line([cx + 22, 132, cx + 18, 142], fill="#7a2a40", width=3)  # marca na coxa
    SR(d, [cx - 25, 108, cx + 25, 124], SAL, 6)  # short
    T = [(cx - 25, 64), (cx + 25, 64), (cx + 21, 84), (cx + 16, 108), (cx - 16, 108), (cx - 21, 84)]
    d.polygon([(x + (1 if x > cx else -1), y + 1) for x, y in T], fill=BK[0]); d.polygon(T, fill=CRM[1]); d.polygon([(cx + 16, 64), (cx + 25, 64), (cx + 21, 84), (cx + 16, 108), (cx + 10, 108)], fill=CRM[0])
    d.line([cx - 22, 66, cx - 18, 86], fill=CRM[2], width=2)
    C = [(cx - 15, 66), (cx + 13, 66), (cx + 15, 78), (cx + 8, 94), (cx - 1, 100), (cx - 10, 94), (cx - 17, 78)]
    d.polygon(C, fill=SAL[1], outline=SAL[0]); d.polygon([(cx - 13, 68), (cx - 4, 68), (cx - 12, 80)], fill=SAL[2])  # peito em escudo
    A = {0: ((-34, 76), (-36, 52)), 1: ((-34, 80), (-30, 100)), 2: ((-34, 66), (-40, 36)), 3: ((-36, 76), (-48, 74))}  # gancho (esq.)
    B = {0: ((34, 82), (38, 106)), 1: ((34, 82), (38, 106)), 2: ((34, 66), (40, 36)), 3: ((36, 76), (50, 74))}
    e, h = A[arm]; cap(d, (cx - 24, 68), (cx + e[0], e[1]), 9, CRM); joint(d, (cx + e[0], e[1]), 3); cap(d, (cx + e[0], e[1]), (cx + h[0], h[1]), 8, CRM)
    hx, hy = cx + h[0], h[1]; d.rectangle([hx - 3, hy - 6, hx + 3, hy], fill="#3a3a44"); d.arc([hx - 9, hy - 22, hx + 5, hy - 4], 150, 360, fill="#2a2a30", width=3); d.line([hx + 5, hy - 13, hx + 2, hy - 6], fill="#2a2a30", width=3)
    e, h = B[arm]; cap(d, (cx + 24, 68), (cx + e[0], e[1]), 9, CRM); joint(d, (cx + e[0], e[1]), 3); cap(d, (cx + e[0], e[1]), (cx + h[0], h[1]), 8, CRM)
    hx, hy = cx + h[0], h[1]; SE(d, [hx - 6, hy - 5, hx + 6, hy + 6], CRM, 1)
    if True: [d.line([hx + o, hy + 4, hx + o, hy + 9], fill=CRM[0], width=2) for o in (-3, 0, 3)]
    d.polygon([(cx - 14, 56), (cx - 2, 61), (cx - 14, 66)], fill=BOW[1], outline=BOW[0]); d.polygon([(cx + 14, 56), (cx + 2, 61), (cx + 14, 66)], fill=BOW[1], outline=BOW[0]); d.ellipse([cx - 3, 58, cx + 3, 64], fill=BOW[2], outline=BOW[0])
    hx = cx + tilt
    for s in (-1, 1):  # orelhas
        d.polygon([(hx + s * 12, 18), (hx + s * 22, -2 + 8), (hx + s * 26, 22)], fill=CRM[0]); d.polygon([(hx + s * 13, 18), (hx + s * 21, 9), (hx + s * 24, 21)], fill=SAL[1])
    SE(d, [hx - 24, 14, hx + 24, 50], CRM, 4); [d.polygon([(hx + s * 22, 30), (hx + s * 32, 36), (hx + s * 22, 42)], fill=CRM[1], outline=CRM[0]) for s in (-1, 1)]  # bochechas laterais
    SE(d, [hx - 10, 34, hx + 10, 56 + jaw], SAL, 2); d.rectangle([hx - 8, 46, hx + 8, 48 + jaw], fill="#2a0810"); teeth(d, hx - 7, hx + 7, 46, 3, 3); teeth(d, hx - 7, hx + 7, 46 + jaw, 2, 3)
    d.ellipse([hx - 4, 34, hx + 4, 39], fill="#1a0a10")
    for s in (-1, 1):
        ex = hx + s * 10; d.ellipse([ex - 8, 21, ex + 8, 35], fill=SAL[1]); eye(d, ex, 28, "#e8c020", eyes, lid=CRM[1] if eyes == "on" else None, lash=s, w=5, h=5)
        d.ellipse([hx + s * 17 - 5, 36, hx + s * 17 + 5, 46], fill=BOW[1], outline=BOW[0])
    return finish(L, 41, 0)
