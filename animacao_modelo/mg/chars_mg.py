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
