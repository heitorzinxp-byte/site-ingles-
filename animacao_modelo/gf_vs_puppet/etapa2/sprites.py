"""Etapa 2: sprites posáveis de Golden Freddy e Puppet (olhando para a direita; esquerda = espelho).
Saída: sprites/<personagem>/<animacao>/fNN.png (RGBA 140x200, âncora pés em (70,188)),
       <animacao>_sheet.png e previas/<personagem>_<animacao>.gif (x3, 12 fps)."""
import os, random
from PIL import Image, ImageDraw
from base import K, E, R, L, gf_head, pp_head

W, H, CX, G = 140, 200, 70, 188
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sprites")

def thick(d, pts, col, w):
    d.line(pts, fill=K["ol"], width=w + 2, joint="curve")
    for p in pts: d.ellipse([p[0]-(w+2)//2, p[1]-(w+2)//2, p[0]+(w+2)//2, p[1]+(w+2)//2], fill=K["ol"])
    d.line(pts, fill=K[col], width=w, joint="curve")
    for p in pts: d.ellipse([p[0]-w//2, p[1]-w//2, p[0]+w//2, p[1]+w//2], fill=K[col])

# ---------------- GOLDEN FREDDY ----------------
GF0 = dict(lean=0, crouch=0, rh=(4, 30), lh=(-4, 30), feet=(-14, 14), tilt=0, jaw=0, eyes="pin", face=3)
def golden(d, **o):
    P = {**GF0, **o}; top = G - 96 + P["crouch"]; bx = CX + P["lean"]
    shR, shL = (bx + 27, top + 12), (bx - 27, top + 12)
    def arm(sh, hand, col):
        hx, hy = sh[0] + hand[0], sh[1] + hand[1]
        el = ((sh[0] + hx) // 2 - 2, (sh[1] + hy) // 2 + 2)
        thick(d, [sh, el, (hx, hy)], col, 11)
        E(d, [hx-8, hy-7, hx+8, hy+7], col)
        for f in (-4, 0, 4): d.rectangle([hx+f, hy+5, hx+f+1, hy+7], fill=K["g4"])
    arm(shL, P["lh"], "g3")
    for sx, fx in zip((-1, 1), P["feet"]):
        hip, foot = (CX + sx*12, top + 58), (CX + fx, G - 6)
        thick(d, [hip, foot], "g2" if sx < 0 else "g3", 14)
        E(d, [foot[0]-11, G-12, foot[0]+12, G], "g2")
    E(d, [bx-29, top, bx+29, top+63], "g2"); E(d, [bx+2, top+4, bx+28, top+60], "g3", o=False)
    E(d, [bx-26, top+2, bx+12, top+50], "g1", o=False); L(d, [bx+28, top+16, bx+28, top+48], "rim")
    E(d, [bx-16, top+20, bx+14, top+55], "mz"); E(d, [bx-4, top+28, bx+14, top+55], "mz2", o=False)
    d.rectangle([bx+15, top+6, bx+22, top+13], fill=K["eye"])
    L(d, [bx+17, top+9, bx+24, top+20], "wire"); L(d, [bx+20, top+9, bx+27, top+17], "wire2")
    for q in ((bx-20, top+30), (bx+6, top+44), (bx-8, top+16)): d.point([q], fill=K["g4"])
    d.polygon([(bx-13, top+1), (bx-2, top+7), (bx-13, top+13)], fill=K["h1"], outline=K["ol"])
    d.polygon([(bx+11, top+1), (bx, top+7), (bx+11, top+13)], fill=K["h1"], outline=K["ol"])
    R(d, [bx-3, top+3, bx+1, top+11], "h3")
    gf_head(d, bx + P["face"], top - 20, tilt=P["tilt"], jaw=P["jaw"], eyes=P["eyes"])
    arm(shR, P["rh"], "g2")

# ---------------- PUPPET (mais magra) ----------------
ARM = (0.08, 0.22, 0.36, 0.5, 0.64, 0.78)
LEG = (0.05, 0.2, 0.35, 0.5, 0.65, 0.8, 0.92)
PP0 = dict(lean=0, crouch=0, ra=((4, 34), (2, 80)), la=((-4, 34), (-2, 80)),
           rl=((2, 34), (4, 68)), ll=((-2, 34), (-4, 68)), tilt=3, eyes="pin")
def puppet(d, **o):
    P = {**PP0, **o}; hy = G - 70 + P["crouch"]; sy = hy - 52; bx = CX + P["lean"]
    def limb(root, seg, col, w, stripes):
        a = root; b = (root[0] + seg[0][0], root[1] + seg[0][1]); c = (root[0] + seg[1][0], root[1] + seg[1][1])
        thick(d, [a, b, c], col, w)
        for k in stripes:
            x, y = int(b[0] + (c[0]-b[0]) * k), int(b[1] + (c[1]-b[1]) * k)
            d.rectangle([x-2, y, x+2, y+2], fill=K["st"])
        return b, c
    _, hl = limb((bx - 8, sy + 3), P["la"], "p0", 3, ARM)
    for fo in (-2, 0, 2): d.line([hl, (hl[0] + fo, hl[1] + 8)], fill=K["p2"])
    for root, seg in (((CX - 3, hy), P["ll"]), ((CX + 3, hy), P["rl"])):
        _, f = limb(root, seg, "p1", 3, LEG)
        d.polygon([(f[0]-2, f[1]-1), (f[0]+6, f[1]+1), (f[0]-2, f[1]+2)], fill=K["p1"], outline=K["ol"])
    wx = bx + (CX - bx) // 2
    T = [(bx-10, sy), (bx+10, sy), (wx+3, hy-16), (CX+6+P["lean"]//3, hy+2), (CX-6+P["lean"]//3, hy+2), (wx-3, hy-16)]
    d.polygon([(x-1 if x < CX + P["lean"]//2 else x+1, y) for (x, y) in T], fill=K["ol"]); d.polygon(T, fill=K["p1"])
    d.polygon([(bx+4, sy+1), (bx+9, sy+1), (CX+3+P["lean"]//3, hy), (CX+1+P["lean"]//3, hy)], fill=K["p0"])
    L(d, [(bx+10, sy+1), (CX+4+P["lean"]//3, hy)], "prim"); L(d, [(bx-7, sy+3), (CX-2+P["lean"]//3, hy-4)], "p2")
    for by in (6, 12, 18): R(d, [bx-1, sy+by, bx+1, sy+by+1], "btn")
    thick(d, [(bx, sy-8), (bx, sy)], "p2", 2)
    pp_head(d, bx, sy - 22, 1, tilt=P["tilt"], eyes=P["eyes"])
    _, hr = limb((bx + 8, sy + 3), P["ra"], "p1", 3, ARM)
    for fo in (-2, 0, 2): d.line([hr, (hr[0] + 8, hr[1] + fo)], fill=K["prim"])

# ---------------- efeito de teleporte (glitch em fatias) ----------------
def glitch(im, k, seed):
    r = random.Random(seed); out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    for y in range(0, H, 4):
        if r.random() < k: continue
        sl = im.crop((0, y, W, y + 4)); out.paste(sl, (r.randint(-int(12*k), int(12*k)), y), sl)
    if k > 0:
        tint = Image.new("RGBA", im.size, (54, 224, 255, int(120 * k))); a = out.split()[3]
        out = Image.composite(Image.alpha_composite(out, tint), out, a)
    return out

# ---------------- animações: (pose, quadros a 12 fps) ----------------
ANIM = {
 "golden_freddy": {
  "idle": [({}, 6), ({"crouch": 1}, 4), ({"crouch": 1, "eyes": "none"}, 2)],
  "inclina_cabeca": [({}, 4), ({"tilt": 2}, 2), ({"tilt": 6, "face": 4}, 8), ({"tilt": 6, "jaw": 4, "eyes": "glow"}, 6)],
  "andar": [({"feet": (-20, 10), "crouch": 0}, 3), ({"feet": (-14, 14), "crouch": 2}, 3),
            ({"feet": (-10, 20), "crouch": 0}, 3), ({"feet": (-14, 14), "crouch": 2}, 3)],
  "golpe_pesado": [({}, 2), ({"lean": -5, "crouch": 3, "rh": (-16, 8), "tilt": -2}, 6), ({"lean": 2, "rh": (16, -4)}, 1),
                   ({"lean": 7, "rh": (34, 2), "feet": (-18, 18), "jaw": 3}, 4), ({"lean": 5, "rh": (28, 16)}, 3), ({"lean": 2, "rh": (12, 26)}, 3)],
  "bloqueio": [({"crouch": 3, "rh": (14, -8), "lh": (20, -4)}, 6)],
  "esquiva": [({"lean": -4, "crouch": 2}, 1), ({"lean": -10, "crouch": 5, "tilt": -4}, 4), ({"lean": -3, "crouch": 2}, 2)],
  "reacao": [({"lean": -7, "tilt": 5, "jaw": 4, "eyes": "glow", "rh": (14, 18)}, 3), ({"lean": -3, "tilt": 2}, 3)],
 },
 "puppet": {
  "idle": [({"lean": 0}, 2), ({"lean": 1, "tilt": 4}, 2), ({"lean": 0}, 2), ({"lean": -1, "tilt": 2}, 2)],
  "andar": [({"rl": ((8, 30), (16, 68)), "ll": ((-8, 32), (-14, 68)), "ra": ((-6, 32), (-10, 76)), "la": ((6, 32), (10, 76))}, 2),
            ({"rl": ((4, 32), (6, 68)), "ll": ((-2, 30), (-10, 62)), "crouch": -1}, 2),
            ({"rl": ((-8, 32), (-14, 68)), "ll": ((8, 30), (16, 68)), "ra": ((6, 32), (10, 76)), "la": ((-6, 32), (-10, 76))}, 2),
            ({"ll": ((4, 32), (6, 68)), "rl": ((-2, 30), (-10, 62)), "crouch": -1}, 2)],
  "golpe": [({"lean": -3, "crouch": 3, "ra": ((-10, 12), (-26, -2)), "tilt": -2}, 2),
            ({"lean": 6, "ra": ((18, 4), (44, 4)), "rl": ((10, 30), (20, 66)), "ll": ((-10, 32), (-18, 68)), "eyes": "wide"}, 1),
            ({"lean": 7, "ra": ((18, 6), (42, 20)), "rl": ((10, 30), (20, 66)), "ll": ((-10, 32), (-18, 68))}, 2),
            ({"lean": 2, "ra": ((8, 20), (10, 56))}, 2)],
  "defesa": [({"crouch": 4, "ra": ((10, 14), (-4, 4)), "la": ((14, 8), (2, 0)), "tilt": -3, "eyes": "wide",
               "rl": ((6, 30), (12, 64)), "ll": ((-6, 32), (-12, 64))}, 6)],
  "reacao": [({"lean": -8, "tilt": -5, "eyes": "wide", "ra": ((-10, 4), (-20, -14)), "la": ((-14, 8), (-28, -6)),
               "rl": ((4, 32), (12, 66)), "ll": ((-8, 32), (-16, 68))}, 3), ({"lean": -3, "tilt": 0}, 3)],
  "salto": [({"crouch": 8, "rl": ((10, 24), (4, 60)), "ll": ((-6, 26), (-4, 60))}, 2),
            ({"crouch": -26, "rl": ((12, 18), (2, 34)), "ll": ((8, 22), (-6, 40)), "ra": ((12, -4), (26, -18)), "la": ((-12, -4), (-26, -18))}, 4),
            ({"crouch": 6, "rl": ((10, 24), (4, 60)), "ll": ((-6, 26), (-4, 60))}, 2)],
 },
}
DRAW = {"golden_freddy": golden, "puppet": puppet}

def frame(char, pose):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); DRAW[char](ImageDraw.Draw(im), **pose); return im

prev_dir = os.path.join(OUT, "previas"); os.makedirs(prev_dir, exist_ok=True)
bg = Image.new("RGBA", (W, H), K["bg"])
ImageDraw.Draw(bg).ellipse([25, G-5, 115, G+4], fill=K["sh"])
for char, anims in ANIM.items():
    if char == "golden_freddy":  # teleporte: idle -> glitch -> some
        base = frame(char, {})
        anims["teleporte"] = [("G", k, 2) for k in (0.0, 0.3, 0.6, 0.85, 1.0)]
    for name, seq in anims.items():
        d = os.path.join(OUT, char, name); os.makedirs(d, exist_ok=True)
        frames, durs = [], []
        for i, it in enumerate(seq):
            im = glitch(base, it[1], i) if it[0] == "G" else frame(char, it[0])
            hold = it[-1]; im.save(os.path.join(d, f"f{i:02d}.png")); frames.append(im); durs.append(hold * 1000 // 12)
        sheet = Image.new("RGBA", (W * len(frames), H), (0, 0, 0, 0))
        for i, im in enumerate(frames): sheet.paste(im, (i * W, 0))
        sheet.save(os.path.join(OUT, char, f"{name}_sheet.png"))
        gif = [Image.alpha_composite(bg, im).convert("RGB").resize((W*2, H*2), Image.NEAREST) for im in frames]
        gif[0].save(os.path.join(prev_dir, f"{char}_{name}.gif"), save_all=True, append_images=gif[1:], duration=durs, loop=0, disposal=1)
# folha de modelo: 1 quadro-chave por animação
keys = [(c, n, len(s) // 2) for c in ANIM for n, s in ANIM[c].items()]
ms = Image.new("RGB", (W * 8, H * 2), K["bg"])
for c_i, c in enumerate(ANIM):
    for j, n in enumerate(ANIM[c]):
        k = {"golpe_pesado": 3, "golpe": 1, "teleporte": 2, "inclina_cabeca": 3, "salto": 1}.get(n, 0)
        im = Image.open(os.path.join(OUT, c, n, f"f{k:02d}.png")); ms.paste(im, (j * W, c_i * H), im)
ms.resize((ms.width * 2, ms.height * 2), Image.NEAREST).save(os.path.join(OUT, "folha_modelo.png"))
print("ok")
