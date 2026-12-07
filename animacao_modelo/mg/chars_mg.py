"""Mangle: reaproveita sprites do projeto (Toys/Mangle/BB = tvw/chars5, Puppet = gf_vs_puppet, cupcake = r3b)."""
import os, sys, math
S = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(S, "..", "tvw"))
from PIL import Image, ImageDraw
from chars5 import toy, mangle, bb
_PP = "/home/user/site-ingles-/animacao_modelo/gf_vs_puppet/etapa2"; sys.path.insert(0, _PP)
_src = open(os.path.join(_PP, "sprites.py")).read().split("prev_dir =")[0]; _g = {"__file__": os.path.join(_PP, "sprites.py")}; exec(_src, _g)
def puppet(**o): return _g["frame"]("puppet", o)
def cupcake(im, x, y, sc=1., squash=1., eyes="on", t=0, red=0.):
    d = ImageDraw.Draw(im); w, h = 16 * sc / squash ** .5, 22 * sc * squash
    fr = tuple(int(a + (b - a) * red) for a, b in zip((232, 64, 138), (230, 30, 30))); hl = tuple(int(a + (b - a) * red) for a, b in zip((255, 154, 192), (255, 120, 100)))
    d.polygon([(x - w * .8, y - h * .45), (x + w * .8, y - h * .45), (x + w * .6, y), (x - w * .6, y)], fill="#a8642a", outline="#3a1a08")
    for i in (-2, -1, 0, 1, 2): d.line([x + i * w * .25, y - h * .4, x + i * w * .22, y - 1], fill="#7a4418")
    d.ellipse([x - w, y - h, x + w, y - h * .35], fill=fr, outline="#5a0a2a"); d.ellipse([x - w * .6, y - h * .95, x + w * .1, y - h * .7], fill=hl)
    for sx in (-1, 1):
        ex, ey = x + sx * w * .38, y - h * .66
        if eyes == "on": d.ellipse([ex - 3 * sc, ey - 3 * sc, ex + 3 * sc, ey + 3 * sc], fill="#ffffff", outline="#000"); d.point((ex, ey), fill="#2a6ad0")
        elif eyes == "worry": d.ellipse([ex - 3 * sc, ey - 3 * sc, ex + 3 * sc, ey + 3 * sc], fill="#ffffff", outline="#000"); d.point((ex, ey + 1), fill="#000"); d.line([ex - 3 * sc, ey - 4 * sc - sx * 2, ex + 3 * sc, ey - 4 * sc + sx * 2], fill="#000")
        else: d.line([ex - 2, ey, ex + 2, ey], fill="#000")
    if eyes == "worry": d.ellipse([x - 2 * sc, y - h * .5, x + 2 * sc, y - h * .42], fill="#000")  # boca de assobio
    else: d.arc([x - 4 * sc, y - h * .56, x + 4 * sc, y - h * .4], 20, 160, fill="#000")
    d.line([x, y - h, x, y - h - 8 * sc], fill="#c8b8f0", width=2); fl = int(2 * math.sin(t * 30)); d.ellipse([x - 2 + fl, y - h - 13 * sc, x + 2 + fl, y - h - 7 * sc], fill="#ffa020")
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
