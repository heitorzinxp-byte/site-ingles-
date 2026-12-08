"""OPERAÇÃO CUPIDO — Toy Bonnie ❤ Toy Chica. Universal (sem fala/texto). Sprites do catálogo tvw (chars5) e cenário cen5 (salão 810 + palco no centro).
Mundo 810x480 (chão FL=400), quadro pequeno 270x480 -> 1080x1920 (x4), 24 fps. Gancho 1.5 s (regras.HOOK_DUR)."""
import math, random, functools, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, ".."); sys.path[:0] = [os.path.join(R, p) for p in ("tvw", "fvf", "sbj", "sml", "")]
from chars5 import toy, w_freddy, w_bonnie, w_chica, w_foxy, bb
from cen5 import salao, palco, FL
from chars import flip, SR as SRECT
from chars5 import TP, cap, joint, hand as hnd
import chars5 as C5
_arms0 = C5.arms; NOARM = [False]
def _arms(*a, **k):  # permite desenhar o Toy Bonnie sem os braços de fábrica, para braços que seguram de verdade
    if NOARM[0]: k["skip"] = (True, True)
    return _arms0(*a, **k)
C5.arms = _arms
from regras import HOOK_DUR
import v5_sml as V5
from v9_sml import tw, ease, eo, ei, lerp, cl, bt, q, path, gold_btn, sparks, burst, dust, FNT, shade
FPS = 24; W, HH = 810, 480; HOOK = HOOK_DUR; RW = .5; T0 = HOOK + RW  # história começa em T0
KN = [(0, 0), (1.0, .7), (4.5, 2.3), (7.0, 2.9), (10.5, 3.75), (11.3, 3.96), (16.0, 5.0), (18.0, 6.3), (20.5, 7.3), (24.0, 7.8), (27.5, 9.5), (30.5, 10.0),
      (42.0, 18.0), (45.5, 20.0), (55.0, 28.0), (64.5, 36.0), (70.0, 39.0)]  # vídeo->história (70 s): tempo para entender a serenata, a distração, a tristeza, a ideia, o ciúme e a ajuda
VT = [0.]  # relógio do vídeo: balanço/dedilhado seguem o tempo real, não o tempo esticado da história
def smap(v): return float(np.interp(v, [a for a, b in KN], [b for a, b in KN]))
def vt(x): return float(np.interp(x, [b for a, b in KN], [a for a, b in KN]))
END = T0 + 70.0; DUR = END + 5.0  # 39 s de história + CTA
def rr(s): return random.Random(s)
# ---------------- sprites ----------------
FN = {"TB": lambda **k: toy("bonnie", **k), "TC": lambda **k: toy("chica", **k), "TF": lambda **k: toy("freddy", **k), "BB": bb, "WF": w_freddy, "WC": w_chica, "WX": w_foxy, "WB": w_bonnie}
EYES = {"TB": ((58, 42), (82, 42)), "TC": ((58, 44), (82, 44))}
def guitar(d, strum=0, dx=0, dy=0):  # guitarra vermelha do Toy Bonnie
    if dx or dy:
        L = Image.new("RGBA", (140, 200)); guitar(ImageDraw.Draw(L), strum); d._image.alpha_composite(L, (dx, dy)) if hasattr(d, "_image") else None; return
    d.line([(70, 120), (116, 80)], fill="#3a1a08", width=7); d.line([(70, 120), (116, 80)], fill="#8a5a2a", width=4); d.rectangle([112, 72, 122, 82], fill="#2a2a30")
    d.ellipse([40, 108, 82, 140], fill="#d0202a", outline="#4a0408", width=2); d.ellipse([50, 112, 70, 128], fill="#ff5a5a"); d.ellipse([58, 118, 66, 126], fill="#150406")
    for k in range(3): d.line([(60 + k, 122), (116 + k, 78)], fill="#f0f0f0")
    if strum: d.line([(46, 128 - strum), (54, 116 - strum)], fill="#fff6a0", width=2)
@functools.lru_cache(maxsize=3000)
def _spr(w, kw):
    k = dict(kw); g = k.pop("guitar", 0); ears = k.pop("ears", 0); cl_ = k.pop("closed", 0); love = k.pop("love", 0); trn = k.pop("turn", 0)
    if cl_ or love: k["eyes"] = "off"
    pose = k.pop("pose", None); ph = k.pop("ph", 0); fr = k.pop("fr", 0); ext = k.pop("ext", 0.); up = k.pop("up", 0); mr = k.pop("mr", 0); gb = k.pop("gb", 0)
    if g and w == "TB": pose, ph = "gtr", g - 1; g = 0
    NOARM[0] = pose is not None; im = FN[w](**k); NOARM[0] = False; d = ImageDraw.Draw(im)
    if pose:  # braços que seguram de verdade: guitarra (palheta + mão no braço) ou rosa
        cx, y0 = 70 + k.get("lean", 0), k.get("crouch", 0); B, Tt = TP["bonnie"]["b"], TP["bonnie"]["t"]; dx, dy = k.get("lean", 0), y0
        def arm_(sh, el, ha, opn=False): cap(d, sh, el, 13, B); joint(d, el, 3); cap(d, el, ha, 11, B); hnd(d, ha, Tt, opn)
        if pose == "gtr" or gb:
            G = Image.new("RGBA", (140, 200)); guitar(ImageDraw.Draw(G), 0); G = G.rotate(4 * math.sin(ph * 1.57), center=(61, 124), resample=Image.NEAREST); im.alpha_composite(G, (dx, dy)); d = ImageDraw.Draw(im)
        if pose == "gtr":
            sy = (-7, 0, 7, 0)[ph % 4]; hs = (cx - 34, 44 + y0) if up else (63 + dx, 118 + y0 + sy)
            arm_((cx - 29, 80 + y0), (cx - 40, 62 + y0) if up else (cx - 38, 104 + y0), hs)
            if ext:  # toca com uma mão e estende a rosa com a outra
                e = ext; ha = (lerp(cx + 40, cx + 54, e), lerp(110, 88, e) + y0); rose(d, ha[0] + 2, ha[1] - 20, 0, 255, 1.6); arm_((cx + 29, 80 + y0), (cx + 44, 100 + y0), ha)
            else: f = .42 + .1 * (fr % 4); arm_((cx + 29, 80 + y0), (cx + 42, 104 + y0), (70 + dx + 46 * f, 120 + y0 - 40 * f))
            if ph % 2 == 0 and not up: [d.line([(56 + dx + i * 3, 108 + y0), (52 + dx + i * 3, 100 + y0)], fill="#fff6a0", width=1) for i in range(3)]  # vibração das cordas
        else:  # rosa: braço esquerdo solto, o direito estende a rosa (ext 0..1)
            arm_((cx - 29, 80 + y0), (cx - 37, 104 + y0), (cx - 40, 126 + y0))
            e = ext; ha = (lerp(cx + 40, cx + 54, e), lerp(126, 88, e) + y0); el = (lerp(cx + 38, cx + 46, e), lerp(104, 102, e) + y0)  # rosa inteira dentro do quadro
            rose(d, ha[0] + 2, ha[1] - 20, 0, 255, 1.6)
            arm_((cx + 29, 80 + y0), el, ha)
    if mr: rose(d, 70 + k.get("lean", 0) + k.get("tilt", 0) - 20, 60 + k.get("crouch", 0), 90, 255, 1.4)  # rosa na boca enquanto toca
    if w in EYES and (cl_ or love):
        y0 = k.get("crouch", 0); lx = k.get("lean", 0) + k.get("tilt", 0); fc = im.getpixel((70 + lx, 30 + y0))
        for ex, ey in EYES[w]:
            ex += lx; ey += y0; d.ellipse([ex - 10, ey - 10, ex + 10, ey + 9], fill=fc)
            if love: d.polygon([(ex, ey + 7), (ex - 8, ey - 1), (ex - 5, ey - 6), (ex, ey - 3), (ex + 5, ey - 6), (ex + 8, ey - 1)], fill="#ff3a7a", outline="#6a0020")
            else: d.arc([ex - 7, ey - 6, ex + 7, ey + 4], 20, 160, fill="#1a1020", width=2)
    if g: guitar(d, g if g > 1 else 0)
    pad = 0
    if w == "TB":  # a ponta das orelhas sai do quadro 140x200: tela mais alta e orelha redesenhada inteira
        pad = 24; big = Image.new("RGBA", (140, 200 + pad)); big.alpha_composite(im, (0, pad)); im = big; d = ImageDraw.Draw(im)
        hx, hy = 70 + k.get("lean", 0) + k.get("tilt", 0), 44 + k.get("crouch", 0) + pad; B = TP["bonnie"]["b"]
        for s_ in (-1, 1): SRECT(d, [hx + s_ * 15 - 9, hy - 60, hx + s_ * 15 + 9, hy - 38], B, 4); SRECT(d, [hx + s_ * 15 - 5, hy - 57, hx + s_ * 15 + 5, hy - 41], ("#c8b8c8", "#e8dce8", "#ffffff"), 3)
        if ears:  # orelhas murchas
            band = im.crop((0, 0, 140, 50)); d.rectangle([0, 0, 140, 49], fill=(0, 0, 0, 0)); im.alpha_composite(band.resize((140, 24), Image.NEAREST), (0, 26))
    if trn:  # vira o rosto (3/4) na direção do par: o focinho vai para a borda
        a = np.array(im); c = 70 + k.get("lean", 0) + k.get("tilt", 0); nc = c + trn; L_, R_ = c - 29, c + 29; xs = np.arange(140, dtype=np.float32)  # rosto fica no lugar; os traços vão para a borda da frente
        src = np.where(xs < nc, L_ + (xs - L_) * (c - L_) / (nc - L_), c + (xs - nc) * (R_ - c) / max(1, R_ - nc)); src = np.where((xs < L_) | (xs > R_), xs, src).clip(0, 139).astype(int)
        hb = 70 + k.get("crouch", 0) + pad; a[:hb] = a[:hb][:, src]; im = Image.fromarray(a, "RGBA")
    return im
def spr(w, **kw): return _spr(w, tuple(sorted(kw.items())))
HAND = {1: (114, 84), 0: (116, 120), 4: (100, 110)}
def hand(x, f, y, arm=1, base=0): hx, hy = HAND.get(arm, (116, 120)); return x + (hx - 70) * f, FL + y - 188 + hy + base
# ---------------- objetos ----------------
def heart(d, x, y, s, col="#ff3a7a", a=255, ol="#6a0020"):
    c = tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)) + (a,); o = tuple(int(ol[i:i + 2], 16) for i in (1, 3, 5)) + (a,)
    d.polygon([(x, y + s), (x - s, y), (x - s * .9, y - s * .55), (x - s * .5, y - s * .75), (x, y - s * .35), (x + s * .5, y - s * .75), (x + s * .9, y - s * .55), (x + s, y)], fill=c, outline=o)
    d.rectangle([x - s * .55, y - s * .5, x - s * .35, y - s * .3], fill=(255, 255, 255, a))
def rose(d, x, y, ang=0, a=255, s=1.):
    ex, ey = x + 16 * s * math.sin(math.radians(ang)), y + 16 * s * math.cos(math.radians(ang)); d.line([(x, y), (ex, ey)], fill=(40, 140, 50, a), width=max(2, int(2 * s)))
    d.ellipse([x - 5 * s, y - 6 * s, x + 5 * s, y + 3 * s], fill=(210, 20, 50, a), outline=(90, 0, 20, a)); d.arc([x - 3 * s, y - 4 * s, x + 3 * s, y + 1 * s], 0, 270, fill=(255, 90, 110, a), width=max(1, int(s)))
    d.polygon([(lerp(x, ex, .5), lerp(y, ey, .5)), (lerp(x, ex, .5) + 6, lerp(y, ey, .5) - 3), (lerp(x, ex, .5) + 2, lerp(y, ey, .5) + 2)], fill=(60, 170, 60, a))
def small_cup(d, x, y):  # cupcake no balcão
    d.polygon([(x - 7, y), (x + 7, y), (x + 9, y - 9), (x - 9, y - 9)], fill="#3ac0c8", outline="#0a3a40"); d.ellipse([x - 10, y - 18, x + 10, y - 6], fill="#ff8ac0", outline="#7a1a50")
    d.rectangle([x - 1, y - 24, x + 1, y - 18], fill="#fff"); d.rectangle([x - 1, y - 27, x + 1, y - 25], fill="#ffd040")
def big_cup(d, x, s=1., opn=0., part="all", eyes=True):  # cupcake gigante cenográfico (TB cabe dentro)
    def P(px, py): return x + px * s, FL - py * s
    if part in ("all", "wrap"):
        d.polygon([P(-55, 0), P(55, 0), P(64, 72), P(-64, 72)], fill="#3ac0c8", outline="#0a3a40")
        for i in range(-50, 60, 16): d.polygon([P(i, 0), P(i + 7, 0), P(i * 1.16 + 8, 72), P(i * 1.16, 72)], fill="#ff8ac0")
        d.rectangle([*P(-66, 76), *P(66, 70)], fill="#1e6a70")
    if part in ("all", "lid"):
        ox, oy = 70 * opn * s, -110 * ei(opn) * s; a = int(255 * cl(1 - (opn - .6) / .4, 0, 1)) if opn > .6 else 255
        lid = Image.new("RGBA", (int(150 * s) + 2, int(100 * s) + 2)); ld = ImageDraw.Draw(lid); w_, h_ = lid.size
        ld.ellipse([0, h_ * .3, w_ - 1, h_ - 1], fill="#ff8ac0", outline="#7a1a50", width=2); ld.ellipse([w_ * .2, h_ * .12, w_ * .8, h_ * .7], fill="#ff9ad0", outline="#7a1a50", width=2)
        for j in range(14): rx_ = rr(j); ld.rectangle([rx_.uniform(.12, .85) * w_, rx_.uniform(.35, .8) * h_, rx_.uniform(.12, .85) * w_ + 3, 0], fill=rx_.choice(["#ffd040", "#40c0ff", "#ffffff", "#80e060"])) if False else ld.rectangle([(xx := rx_.uniform(.15, .85) * w_), (yy := rx_.uniform(.4, .85) * h_), xx + 4, yy + 2], fill=rx_.choice(["#ffd040", "#40c0ff", "#ffffff", "#80e060"]))
        if eyes:
            for e_ in (-1, 1): ld.ellipse([w_ / 2 + e_ * 18 * s - 7 * s, h_ * .55 - 7 * s, w_ / 2 + e_ * 18 * s + 7 * s, h_ * .55 + 7 * s], fill="#ffffff", outline="#1a1020"); ld.ellipse([w_ / 2 + e_ * 18 * s - 3 * s, h_ * .55 - 3 * s, w_ / 2 + e_ * 18 * s + 3 * s, h_ * .55 + 3 * s], fill="#1a1020")
        ld.rectangle([w_ / 2 - 3 * s, 0, w_ / 2 + 3 * s, h_ * .2], fill="#ffffff"); ld.ellipse([w_ / 2 - 4 * s, -4 * s, w_ / 2 + 4 * s, 6 * s], fill="#ffd040")
        lid = lid.rotate(-35 * opn, resample=Image.NEAREST, expand=True)
        if a < 255: g = np.array(lid); g[..., 3] = (g[..., 3] * a / 255).astype(np.uint8); lid = Image.fromarray(g, "RGBA")
        return lid, (int(x - lid.width / 2 + ox), int(FL - 70 * s - lid.height * .78 + oy))
@functools.lru_cache(maxsize=64)
def mini(w, sc, kw):
    sp = spr(w, **dict(kw)); bb_ = sp.getbbox(); sp = sp.crop(bb_); return sp.resize((max(1, int(sp.width * sc)), max(1, int(sp.height * sc))), Image.NEAREST)
def cupmini(d, x, yb, s):  # cupcake desenhado no quadro
    d.polygon([(x - 12 * s, yb), (x + 12 * s, yb), (x + 15 * s, yb - 16 * s), (x - 15 * s, yb - 16 * s)], fill="#3ac0c8", outline="#0a3a40")
    for i in (-8, 0, 8): d.line([(x + i * s, yb), (x + i * 1.2 * s, yb - 16 * s)], fill="#ff8ac0", width=max(1, int(2 * s)))
    d.ellipse([x - 17 * s, yb - 30 * s, x + 17 * s, yb - 12 * s], fill="#ff8ac0", outline="#7a1a50"); d.rectangle([x - 1, yb - 36 * s, x + 1, yb - 29 * s], fill="#fff"); d.ellipse([x - 2, yb - 39 * s, x + 2, yb - 35 * s], fill="#ffd040")
def arrow(d, x0, x1, y, k):
    if k <= 0: return
    xe = lerp(x0, x1, k); d.line([(x0, y), (xe, y)], fill="#2a2a30", width=3)
    if k >= 1: d.polygon([(x1, y - 6), (x1, y + 6), (x1 + 7, y)], fill="#2a2a30")
def board(d, x, items, u, cover=0.):  # o PLANO em 3 quadrinhos com os próprios personagens
    im = d._image; d.line([(x - 52, FL), (x - 42, FL - 104)], fill="#5a3a1a", width=5); d.line([(x + 52, FL), (x + 42, FL - 104)], fill="#5a3a1a", width=5)
    d.rectangle([x - 76, FL - 222, x + 76, FL - 104], fill="#f6f6f0", outline="#2a2a30", width=4); d.rectangle([x - 74, FL - 104, x + 74, FL - 99], fill="#8a8a90")
    k = lambda t0: cl((u - t0) / .5, 0, 1); yb = FL - 114
    for o in (-26, 26): d.line([(x + o, FL - 214), (x + o, FL - 112)], fill="#c0c0c8", width=2)
    def paste(m, cx_, yb_, a=1.):
        if a <= 0: return
        if a < 1: g = np.array(m); g[..., 3] = (g[..., 3] * a).astype(np.uint8); m = Image.fromarray(g, "RGBA")
        im.alpha_composite(m, (int(cx_ - m.width / 2), int(yb_ - m.height)))
    p = x - 51  # 1) a Chica AMA cupcake
    paste(mini("TC", .3, (("arm", 0), ("love", 1))), p, yb, k(.2))
    if k(.45): cupmini(d, p + 15, yb - 2, .5)
    if k(.7): heart(d, p, FL - 204, int(8 * eo(k(.7) * 2)))
    p = x  # 2) Bonnie escondido no cupcake gigante
    if k(1.2): paste(mini("TB", .27, ()).crop((0, 0, 38, 30)), p, yb - 34, k(1.2))
    if k(1.0): cupmini(d, p, yb, .95 * k(1.0) + .05)
    p = x + 51  # 3) ele surge tocando e ela se apaixona
    paste(mini("TB", .22, (("guitar", 1),)), p + 8, yb, k(2.0)); paste(mini("TC", .22, (("love", 1),)), p - 12, yb, k(2.3))
    if k(2.6): heart(d, p - 2, FL - 200, int(9 * eo(k(2.6) * 2))); [d.rectangle([p + o, FL - 210 + (o * 7) % 20, p + o + 2, FL - 208 + (o * 7) % 20], fill=c) for o, c in ((-16, "#ff4a8a"), (14, "#40c0ff"), (-8, "#ffd040"), (10, "#80e060"))]
    arrow(d, x - 32, x - 21, FL - 160, k(.9)); arrow(d, x + 20, x + 31, FL - 160, k(1.8))
    if cover > 0:  # pano cobrindo o quadro (revelado pelo Toy Bonnie)
        cy0 = FL - 226 - int(160 * ei(1 - cover)); d.rectangle([x - 80, cy0, x + 80, cy0 + 126], fill="#7a2a9a", outline="#3a0a4a", width=3); [d.line([(x - 70 + i * 20, cy0 + 4), (x - 74 + i * 20, cy0 + 122)], fill="#5a1a7a", width=2) for i in range(8)]
def hballoon(d, x, y, s=11, col="#ff3a7a", sx=None, sy=None):
    if sx is not None: d.line([(x, y + s), (sx, sy)], fill=(230, 230, 230), width=1)
    heart(d, x, y, s, col)
def confetti(d, x, y, k, n=40, seed=1):
    r = rr(seed)
    for _ in range(n):
        vx, vy = r.uniform(-90, 90), r.uniform(-200, -80); px, py = x + vx * k, y + vy * k + 260 * k * k
        if py > FL: continue
        c = r.choice([(255, 80, 120), (80, 200, 255), (255, 220, 60), (120, 230, 120), (255, 255, 255)]); a = r.uniform(0, 6.28) + k * 8
        d.rectangle([px - 2 * abs(math.cos(a)) - 1, py - 2, px + 2 * abs(math.cos(a)) + 1, py + 1], fill=c)
def burst_hearts(d, x, y, k, n=8, seed=3, r_=50):
    r = rr(seed)
    for i in range(n):
        a = i / n * 6.28 + r.uniform(-.3, .3); dd = r_ * eo(k) * r.uniform(.6, 1.1); s = int(r.uniform(4, 8) * (1.2 - k * .6))
        if s > 1: heart(d, x + dd * math.cos(a), y + dd * math.sin(a) - 20 * k, s, "#ff4a8a", int(255 * cl(1.4 - k * 1.2, 0, 1)))
def gloom(d, x, y, t):
    d.ellipse([x - 26, y - 12, x + 26, y + 10], fill="#3a4a6a"); d.ellipse([x - 14, y - 20, x + 14, y + 4], fill="#4a5a7a")
    for i in range(5): yy = y + 10 + (t * 160 + i * 23) % 40; d.line([(x - 20 + i * 10, yy), (x - 22 + i * 10, yy + 6)], fill="#8ad0ff", width=2)
def icon(d, s, x, y, col="#ffe040", k=1.):
    f = FNT[20]; w_ = d.textlength(s, font=f); yy = y - int(8 * (1 - eo(k * 4)))
    for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 2)): d.text((x - w_ / 2 + ox, yy + oy), s, font=f, fill="#06070a")
    d.text((x - w_ / 2, yy), s, font=f, fill=col)
def bulb(d, x, y, k):
    if k <= 0: return
    r = 9 * eo(k * 3); [d.line([(x, y), (x + 20 * math.cos(a), y + 20 * math.sin(a))], fill="#fff6a0", width=2) for a in np.linspace(3.4, 6.0, 5)]
    d.ellipse([x - r, y - r, x + r, y + r], fill="#ffe040", outline="#6a4a00"); d.rectangle([x - 4, y + r - 1, x + 4, y + r + 5], fill="#9a9aa0")
def fingers(d, x, y, n):  # contagem silenciosa: mão com n dedos
    d.rounded_rectangle([x - 20, y - 30, x + 20, y + 14], 6, fill="#ffffff", outline="#1a1020", width=2); d.polygon([(x - 4, y + 14), (x + 4, y + 14), (x, y + 22)], fill="#ffffff")
    d.rounded_rectangle([x - 11, y - 4, x + 11, y + 10], 3, fill="#a8642a", outline="#3a1a08")
    for i in range(n): fx = x - 9 + i * 7; d.rounded_rectangle([fx, y - 24, fx + 5, y - 2], 2, fill="#a8642a", outline="#3a1a08")
def lever_box(d, x, k):
    d.rectangle([x - 12, FL - 34, x + 12, FL], fill="#5a5a66", outline="#1a1a20"); d.rectangle([x - 8, FL - 28, x + 8, FL - 22], fill="#d02030")
    a = math.radians(-60 + 120 * k); d.line([(x, FL - 30), (x + 22 * math.sin(a), FL - 30 - 22 * math.cos(a))], fill="#c0c0c8", width=3); d.ellipse([x + 22 * math.sin(a) - 4, FL - 34 - 22 * math.cos(a), x + 22 * math.sin(a) + 4, FL - 26 - 22 * math.cos(a)], fill="#ff3040")
def spots(im, on, t, cols=((255, 240, 180),)):
    L = Image.new("RGBA", im.size); d = ImageDraw.Draw(L)
    for i, x in enumerate((300, 405, 510)):
        sw = 40 * math.sin(t * 1.3 + i * 2); c = cols[i % len(cols)]; d.polygon([(x - 6, 20), (x + 6, 20), (x + sw + 60, FL + 10), (x + sw - 60, FL + 10)], fill=c + (int(46 * on),))
    im.alpha_composite(L)
# ---------------- cenário ----------------
@functools.lru_cache(maxsize=24)
def bg(cur=0., light=True, dark=0.):
    im = salao(light).convert("RGBA"); im.alpha_composite(palco(cur, light).convert("RGBA"), (270, 0))
    return shade(im, 1 - dark) if dark else im
# ---------------- ator ----------------
def A(w, x, f=1, y=0, z=1., ang=0, clip=None, **kw): return dict(w=w, x=x, f=f, y=y, z=z, ang=ang, clip=clip, kw=kw)
def put(im, a):
    sp = spr(a["w"], **a["kw"]); sp = flip(sp) if a["f"] < 0 else sp
    if a["clip"] is not None: sp = sp.copy(); top = a["clip"] - (FL + a["y"] - 188 - (sp.height - 200)); ImageDraw.Draw(sp).rectangle([0, max(0, int(top)), 140, 200], fill=(0, 0, 0, 0))
    ox, oy = 70, 188 + sp.height - 200
    if a["ang"]: big = Image.new("RGBA", (220, 260)); big.alpha_composite(sp, (40, 30 - (sp.height - 200))); sp = big.rotate(a["ang"], center=(110, 218), resample=Image.NEAREST); ox, oy = 110, 218
    im.alpha_composite(sp, (int(a["x"] - ox), int(FL + a["y"] - oy)))
def walk(t, keys, stride=26):
    x, vx, ph = path(t, keys, stride); mv = abs(vx) > 8; return x, (q(math.sin(ph * 2 * math.pi)) if mv else 0.), (-int(abs(math.sin(ph * 2 * math.pi)) * 2) if mv else 0), vx
def bob(t, s=1.): return int(1 + math.sin(VT[0] * 2.4 + s)) // 2
# ---------------- roteiro (s = tempo da história, 0..39) ----------------
def C(cx, z, cy=None): return (cx, cy, z)
def ckeys(s, keys):  # [(s, cx, z, cy)] interpolado
    if s <= keys[0][0]: k = keys[0]; return k[1], k[3], k[2]
    for a, b in zip(keys, keys[1:]):
        if s < b[0]: u = ease((s - a[0]) / (b[0] - a[0])); return lerp(a[1], b[1], u), (None if a[3] is None or b[3] is None else lerp(a[3], b[3], u)), lerp(a[2], b[2], u)
    k = keys[-1]; return k[1], k[3], k[2]
def S2(s):  # A REJEIÇÃO
    act, back, front = [], [], []; u = s
    bx, bst, bb_, _ = walk(u, [(0, 330), (.7, 252)]); bkw = dict(step=bst, mood="smile", crouch=bob(u), pose="gtr", ph=0, fr=0, mr=1)  # entra com a guitarra e a rosa na boca
    if bt(u, .7, 1.1): bkw.update(lean=-2, tilt=5, crouch=-2)
    if bt(u, 1.1, 3.9): bkw.update(ph=int(VT[0] * 8) % 4, fr=int(VT[0] * 2.5) % 4, tilt=int(3 * math.sin(VT[0] * 8)), crouch=bob(u) + (1 if int(VT[0] * 4) % 2 else 0))
    if u >= 2.3: bkw.update(mr=0, ext=q(ease((u - 2.3) / .35), 8), lean=3 if u > 2.6 else 0)  # sem parar de tocar, tira a rosa da boca e entrega
    if u >= 3.9: bkw.update(ph=0, tilt=-4, ears=1, crouch=5, lean=1, ext=q(1 - .4 * ease((u - 4.1) / .5), 8), mood="shock" if u < 4.2 else "smile")
    if u >= 4.4: ty = FL - 141 + 5 + ((u - 4.4) * 1.6 % 1) * 45; front.append(lambda d: d.ellipse([bx - 15, ty, bx - 10, ty + 7], fill="#8ad0ff"))  # lágrima
    act.append(A("TB", bx, -1, bb_, **bkw))
    if u >= 4.3: hx, hy = bx - 4 - 24, FL - 120; front.append(lambda d: d.ellipse([hx + 4 * math.sin(u * 9), hy + 60 * ((u - 4.3) / .7), hx + 4 + 4 * math.sin(u * 9), hy + 4 + 60 * ((u - 4.3) / .7)], fill="#d02040"))  # pétala cai
    if u >= 4.2: front.append(lambda d: gloom(d, bx, FL - 225, u))
    cx_, cst, cb, cvx = walk(u, [(0, 150), (3.2, 150), (3.6, 122), (3.75, 122), (5.0, -90)]); tf = 1 if u < 2.9 else -1
    ckw = dict(step=cst, arm=4 if u < 3.3 else (5 if u < 3.7 else 0), mood="smile", crouch=bob(u, 2), tilt=4 if bt(u, 2.4, 2.9) else 0)
    if bt(u, 2.5, 2.85) or bt(u, 3.05, 3.6): ckw["love"] = 1  # coração pela rosa... e mais ainda pelo cupcake
    act.append(A("TC", cx_, tf, cb, **ckw))
    if u < 3.7: back.append(lambda d: small_cup(d, 75, FL - 52))
    if bt(u, 2.85, 3.3): front.append(lambda d: [sparks(d, 75, FL - 66, ((u - 2.85) * 2) % 1, i, 6, (255, 240, 140)) for i in range(2)]); front.append(lambda d: icon(d, "!", cx_, FL - 218, "#ff4060", u - 2.9) if u < 3.05 else None)
    if bt(u, 3.05, 3.7): front.append(lambda d: think(d, cx_ - 4, FL - 222, lambda d: (cupmini(d, cx_ - 8, FL - 214, .55), heart(d, cx_ + 10, FL - 236, 5)), u - 3.05)); front.append(lambda d: d.ellipse([cx_ + 4, FL - 150 + ((u * 3) % 1) * 12, cx_ + 7, FL - 145 + ((u * 3) % 1) * 12], fill="#c8f0ff"))  # baba
    if bt(u, 1.1, 2.3): front.append(lambda d: [notes_(d, bx - 30, FL - 120, u)])
    cam = ckeys(u, [(0, 205, 1.5, None), (2.9, 205, 1.5, None), (2.91, 115, 2.3, FL - 120), (3.3, 115, 2.3, FL - 120), (3.31, 160, 1.4, None), (3.95, 160, 1.4, None), (3.96, 245, 2.4, FL - 150), (5, 245, 2.6, FL - 150)])
    return dict(bg=(0., True, 0.), act=act, back=back, front=front, cam=cam)
def think(d, x, y, draw_in, k):  # balão de pensamento
    if k <= 0: return
    r = eo(min(1, k * 4)); d.ellipse([x - 4, y + 34, x + 2, y + 40], fill="#ffffff", outline="#1a1020"); d.ellipse([x + 2, y + 24, x + 12, y + 32], fill="#ffffff", outline="#1a1020")
    d.ellipse([x - 32 * r, y - 22 * r - 6, x + 32 * r, y + 22 * r - 6], fill="#ffffff", outline="#1a1020", width=2)
    if r > .9: draw_in(d)
def notes_(d, x, y, t, n=4):
    for i in range(n):
        ph = (t * .8 + i / n) % 1; px = x + math.sin(ph * 6 + i * 2) * 18; py = y - ph * 100; a = int(255 * math.sin(math.pi * ph))
        d.ellipse([px - 4, py - 3, px + 2, py + 3], fill=(255, 120, 170, a)); d.line([(px + 2, py), (px + 2, py - 12)], fill=(255, 120, 170, a), width=2); d.line([(px + 2, py - 12), (px + 7, py - 8)], fill=(255, 120, 170, a), width=2)
def S3(s):  # REUNIÃO SECRETA
    u = s - 5
    if u < 1.3: return S3g(u)
    u = (u - 1.3) * 5 / 3.7; act, back, front = [], [], []
    items = [("chica", .2), ("cup", .8), ("gui", 1.3), ("heart", 1.8), ("bonnie", 4.0)]
    back.append(lambda d: board(d, 735, items, u))
    draw = bt(u, 0, 1.4) or bt(u, 1.55, 3.4)
    act.append(A("TB", 640, 1, 0, arm=1 if draw and (u * 3) % 1 < .6 else 0, lean=3 if draw else 0, mood="smile", crouch=bob(u), tilt=2))
    cheer = bt(u, 3.2, 3.9); jy = -int(14 * abs(math.sin((u - 3.2) * 9))) if cheer else 0
    for i, (w, x) in enumerate(SEAT):
        kw = dict(crouch=bob(u, i))
        if w == "TF": kw.update(mood="shock" if bt(u, 1.4, 1.6) else "smile", arm=1 if bt(u, 1.5, 3.4) else (2 if cheer else 0))
        elif w == "WX": kw = dict(crouch=bob(u, i), lean=4 if cheer else 0)
        else: kw.update(arm=2 if cheer else (0 if w == "WF" else 5))
        act.append(A(w, x, 1, jy * (1 if cheer else 0), z=1, **kw))
    act.append(A("BB", 345, 1, 0, z=2, arms="up" if cheer else "hold", jump=-jy if cheer else 0, balloon=False))
    if bt(u, 1.1, 1.5): front.append(lambda d: [icon(d, "?", x, FL - 212, "#ffe040", u - 1.1) for x in (452, 504)])
    if bt(u, 1.35, 2.0): front.append(lambda d: bulb(d, 545, FL - 226, u - 1.35))
    if bt(u, 1.5, 2.0): front.append(lambda d: think(d, 596, FL - 262, lambda d: (cupmini(d, 590, FL - 244, .9), heart(d, 612, FL - 278, 6), heart(d, 570, FL - 276, 4)), u - 1.5))  # a IDEIA do Toy Freddy: um cupcake gigante
    if cheer: front.append(lambda d: burst_hearts(d, 500, FL - 200, (u - 3.2) / .7, 10, 4, 80))
    # Withered Bonnie afastado, com uma rosa
    wkw = dict(arm=4 if u > 4.55 else 0, eyes="on", tilt=-5 if u > 4.55 else 3, crouch=bob(u, 5)); act.append(A("WB", 300, 1, 0, **wkw))
    if u <= 4.55: hx, hy = hand(300, 1, 0, 0); front.append(lambda d: rose(d, hx - 4, hy - 6, -20 if u < 4.3 else 0))
    else: front.append(lambda d: rose(d, 322, FL - 82, 80))
    if u > 4.5: front.append(lambda d: [d.ellipse([292 + 16 * j - ((u * 2 + j * .5) % 1) * 6, FL - 215 - ((u * 2 + j * .5) % 1) * 40, 304 + 16 * j, FL - 205 - ((u * 2 + j * .5) % 1) * 40], fill=(220, 220, 230, int(200 * (1 - (u * 2 + j * .5) % 1)))) for j in range(2)])  # fumaça de ciúme
    if u > 4.6: front.append(lambda d: icon(d, "#", 300, FL - 218, "#ff4060", u - 4.6) if False else [d.line([(285 + i * 8, FL - 214), (289 + i * 8, FL - 206)], fill="#ff3040", width=3) for i in range(4)])  # veias de raiva
    cam = ckeys(u, [(0, 712, 1.75, FL - 150), (1.05, 712, 1.75, FL - 150), (1.06, 520, 1.2, None), (1.3, 530, 1.2, None), (1.31, 572, 2.0, FL - 175), (2.0, 572, 2.15, FL - 175), (2.01, 722, 1.75, FL - 150), (3.15, 722, 1.75, FL - 150), (3.16, 500, 1.2, None), (3.9, 500, 1.2, None), (3.91, 735, 1.9, FL - 155), (4.35, 735, 1.9, FL - 155), (4.36, 300, 2.0, FL - 140), (5, 300, 2.3, FL - 145)])
    return dict(bg=(0., True, 0.), act=act, back=back, front=front, cam=cam)
SEAT = (("WX", 400), ("WC", 452), ("WF", 504), ("TF", 568))
def S3g(u):  # transição: o Toy Bonnie chama os amigos até o quadro coberto e puxa o pano
    act, back, front = [], [], []
    back.append(lambda d: board(d, 735, [], -9, cover=1 - ease((u - 1.05) / .25) if u > 1.05 else 1.))
    act.append(A("TB", 640, -1 if u < 1.0 else 1, 0, arm=1 if (u * 3) % 1 < .5 and u < 1.0 else (2 if u > 1.05 else 0), mood="smile", crouch=bob(u)))
    for i, (w, x) in enumerate(SEAT):
        xx, st_, bb2, vx = walk(u, [(0, x - 230 - i * 20), (.15 + i * .08, x - 230 - i * 20), (1.0 + i * .05, x)]); kw = dict(step=st_) if w == "WX" else dict(step=st_, arm=0 if w != "WC" else 5)
        if w == "TF": kw["mood"] = "smile"
        act.append(A(w, xx, 1, bb2, z=1, **kw))
    xx, st_, bb2, vx = walk(u, [(0, 300), (.2, 300), (1.05, 345)]); act.append(A("BB", xx, 1, bb2, z=2, step=st_, arms="up", balloon=False))
    if bt(u, .05, .7): front.append(lambda d: icon(d, "!", 640, FL - 222, "#ff4060", u - .05))
    return dict(bg=(0., True, 0.), act=act, back=back, front=front, cam=ckeys(u, [(0, 560, 1.15, None), (1.3, 600, 1.2, None)]))
def S4(s):  # PREPARANDO O PLANO — montagem
    u = s - 10; act, back, front = [], [], []; i = min(4, int(u / 2)); v = u - i * 2; cur, light, dk = 0., True, 0.; extra = {}
    if i == 0:  # cupcake sendo montado
        hits = (.3, .8, 1.3, 1.7); n = sum(v >= h for h in hits); sc = .35 + .65 * n / 4
        back.append(lambda d: big_cup(d, 405, sc, part="wrap")); back.append(("lid", 0., 405, sc))
        bonk = any(0 <= v - h < .15 for h in hits)
        act += [A("WF", 305, 1, 0, arm=2 if bonk else 3, crouch=2 if bonk else 0), A("WC", 505, -1, 0, arm=2 if any(0 <= v - h + .25 < .15 for h in hits) else 3)]
        for h in hits:
            if 0 <= v - h < .5: front.append(lambda d, k=(v - h) / .5, h=h: (sparks(d, 405, FL - 70 * sc - 30, k, int(h * 10), 10), dust(d, 405, FL, k, 8, 70, int(h * 10))))
        cam = (405, None, 1.25)
    elif i == 1:  # Toy Freddy prepara as luzes
        on = 1. if v > 1.2 else (1. if (v * 7) % 1 < .5 else .2)
        act.append(A("TF", 340, 1, 0, arm=2 if (v * 2) % 1 < .5 else 1, mood="smile", crouch=bob(u))); back.append(lambda d: big_cup(d, 470, 1., part="wrap")); back.append(("lid", 0., 470, 1.))
        extra["spots"] = (on, ((255, 120, 170), (120, 200, 255), (255, 240, 160))); cam = (390, None, 1.3)
    elif i == 2:  # Foxy testa a cortina
        cur = .5 + .5 * math.sin(v * 5); act.append(A("WX", 512, -1, 0, lean=int(6 * math.sin(v * 5)), crouch=bob(u)))
        front.append(lambda d: d.line([(505, 120), (495 + 4 * math.sin(v * 5), FL - 110)], fill="#c8a050", width=2)); cam = (450, None, 1.3)
    elif i == 3:  # BB e os balões de coração
        up = -int(150 * ease((v - .6) / .8)) if v < 1.4 else -int(150 * (1 - ease((v - 1.4) / .5))); up = 0 if v < .6 else up
        act.append(A("BB", 560, 1, up, arms="up" if v > .5 else "hold", balloon=False, mouth="smile" if v < .6 else "o" if False else "smile", eyes="normal"))
        nb = min(5, 1 + int(v * 4)); top = FL + up - 175
        for k in range(nb):
            bx, by = 560 + (k - nb / 2) * 16, top - 40 - (k % 2) * 14 - (8 * math.sin(v * 3 + k)); front.append(lambda d, bx=bx, by=by, k=k: hballoon(d, bx, by, 11 if k < nb - 1 or v > .5 else int(11 * ((v * 4) % 1) + 3), ["#ff3a7a", "#ff6ab0", "#ff2a4a"][k % 3], 560, top + 18))
        if v > 1.0: fx, fst, fb, _ = walk(v, [(1.0, 700), (1.35, 615)]); act.append(A("WX", fx, -1, fb, step=fst, lean=8 if v < 1.4 else -6, run=v < 1.35)); front.append(lambda d: d.line([(fx - 30, FL - 120), (560, top + 18)], fill="#e0e0e0", width=1) if v > 1.35 else None)
        if bt(v, .6, 1.4): front.append(lambda d: icon(d, "!", 560, top - 70 + 60, "#ff4060", v - .6) if False else None)
        cam = (590, (FL + up - 90) if v > .6 else None, 1.35)
    else:  # Toy Bonnie ensaia; Withered Bonnie esconde a rosa
        g = 1 + int(VT[0] * 8) % 4; slip = bt(v, 1.0, 1.4)
        act.append(A("TB", 405, -1, 0, guitar=g, fr=int(v * 3) % 4, up=1 if bt(v, .5, 1.0) else 0, lean=8 if bt(v, .5, 1.0) else 0, tilt=5 if v > 1.4 else 0, mood="shock" if slip else "smile", ang=-18 * math.sin(math.pi * (v - 1.0) / .4) if slip else 0))
        if bt(v, 0, .5) or v > 1.4: front.append(lambda d: notes_(d, 380, FL - 120, u))
        act.append(A("WB", 240, 1, 0, arm=4 if v > 1.5 else 0, tilt=-4, crouch=bob(u)))
        if v <= 1.5: hx, hy = hand(240, 1, 0, 0); front.append(lambda d: rose(d, hx - 4, hy - 6, -20 + 40 * ease((v - 1.1) / .4)))
        cam = (325, None, 1.15)
    return dict(bg=(cur, light, dk), act=act, back=back, front=front, cam=cam, **({"spots": extra["spots"]} if "spots" in extra else {}))
def S5(s):  # A GRANDE SURPRESA
    u = s - 20; act, back, front = [], [], []; opn = ease((u - 5.2) / .5) if u > 5.2 else 0.; lit = u > 5.4
    cx_, cst, cb, _ = walk(u, [(0, 110), (1.6, 300), (2.4, 320)])
    ckw = dict(step=cst, arm=5, mood="shock" if u > 5.3 else "smile", crouch=bob(u), love=1 if bt(u, 1.9, 2.6) else 0)
    jy = -int(26 * math.sin(math.pi * (u - 5.4) / .4)) if bt(u, 5.4, 5.8) else 0
    act.append(A("TC", cx_, 1, cb + jy, **ckw))
    act.append(A("TF", 282, 1, 0, arm=1 if bt(u, 3.0, 4.8) else 0, mood="smile", crouch=8, z=0))
    act.append(A("BB", 528, -1 if u < 4.8 else 1, 0, arms="grab" if bt(u, 4.8, 5.4) else "hold", balloon=False))
    back.append(lambda d: lever_box(d, 552, ease((u - 4.85) / .3) if u > 4.85 else 0.))
    back.append(lambda d: big_cup(d, 405, 1., opn, part="wrap"))
    if u > 5.25:
        ty = int(lerp(200, 40, eo((u - 5.25) / .45))); act.append(A("TB", 405, -1, ty, z=1.5, guitar=1, up=1 if u > 5.6 else 0, mood="smile", clip=FL - 66))
        front.append(lambda d: big_cup(d, 405, 1., opn, part="wrap"))
    front.append(("lid", opn, 405, 1.))
    if bt(u, 1.6, 2.2): front.append(lambda d: icon(d, "?", cx_, FL - 214, "#ffe040", u - 1.6))
    if bt(u, 3.0, 4.8): front.append(lambda d: fingers(d, 282, FL - 236, 3 - int((u - 3.0) / .6)))
    if u > 5.2: front.append(lambda d: confetti(d, 405, FL - 150, (u - 5.2) / 1.6, 60, 2))
    if u > 5.4:
        for k in range(6): front.append(lambda d, k=k: hballoon(d, 290 + k * 46, FL - 40 - (u - 5.4) * (90 + k * 14) % 400, 10, ["#ff3a7a", "#ff6ab0", "#ff2a4a"][k % 3]))
    if bt(u, 5.5, 6.4): front.append(lambda d: icon(d, "!", cx_, FL - 220, "#ff4060", u - 5.5))
    cam = ckeys(u, [(0, 170, 1.4, None), (1.6, 330, 1.35, None), (2.6, 360, 1.35, None), (2.61, 528, 2.3, FL - 140), (3.0, 528, 2.3, FL - 140), (3.01, 282, 2.4, FL - 170), (4.8, 282, 2.6, FL - 170),
                    (4.81, 540, 2.2, FL - 110), (5.2, 540, 2.2, FL - 110), (5.21, 380, 1.15, None), (8, 380, 1.3, None)])
    return dict(bg=(0., lit, 0. if lit else .35), act=act, back=back, front=front, cam=cam, spots=(1. if lit else 0., ((255, 120, 170), (255, 240, 160), (120, 200, 255))))
def S6(s):  # A CONQUISTA
    u = s - 28; act, back, front = [], [], []; cur = ease((u - .3) / 1.0)
    back.append(lambda d: big_cup(d, 470, 1., 1., part="wrap"))
    if u < .4: tx, ty = lerp(470, 430, ease(u / .4)), int(40 - 120 * math.sin(math.pi * u / .4) * .5)
    else: tx, ty = 430, 0
    strum = 1 + int(VT[0] * 8) % 4; fin = bt(u, 6.8, 8.0)
    tkw = dict(guitar=0 if u > 7.4 else strum, fr=int(u * 2) % 4, up=1 if fin else 0, arm=0, lean=8 if fin else 0, mood="smile", crouch=bob(u) + (1 if int(u * 4) % 2 else 0))
    wob = 12 * math.sin((u - 6.8) * 14) * (1 - ease((u - 6.8) / .9)) if fin else 0
    act.append(A("TB", tx, -1, ty, z=1.5, ang=wob, **tkw))
    cx_, cst, cb, _ = walk(u, [(0, 330), (7.0, 330), (7.5, 362)])
    laugh = bt(u, 1.4, 6.8); act.append(A("TC", cx_, 1, cb - (int(3 * abs(math.sin(u * 12))) if laugh else 0), step=cst, arm=5 if u < 7.4 else 1, crouch=bob(u), love=1 if laugh and (u * 1.5) % 1 < .7 else 0, mood="smile", tilt=int(4 * math.sin(u * 10)) if laugh else 0))
    dance = lambda k: dict(step=q(math.sin(u * 6 + k)), arm=2 if (u * 2 + k) % 2 < 1 else 5)
    act.append(A("TF", 250, 1, -int(10 * abs(math.sin(u * 7))), arm=2 if (u * 3) % 1 < .5 else 1, mood="smile", z=.9))
    act.append(A("WF", 185, 1, 0, z=.8, **{k: v for k, v in dance(0).items() if k == "step"}, arm=2 if (u * 2) % 2 < 1 else 3))
    act.append(A("WC", 600, -1, 0, z=.8, **dance(1)))
    act.append(A("WX", 528, -1, 0, lean=8 if u < 1.4 else 0, crouch=bob(u)))
    front.append(lambda d: d.line([(520, 120), (512, FL - 110)], fill="#c8a050", width=2))
    act.append(A("BB", 660, -1, 0, arms="up" if u > 4.4 else "hold", balloon=False))
    act.append(A("WB", 760, -1, 0, arm=0, tilt=-6, crouch=4 + bob(u)))
    rk = ease((u - 6.0) / .5); front.append(lambda d: rose(d, 760 - 46 + 10 * rk, FL - 68 + 62 * rk, 90 * rk))
    hk = ease((u - 4.4) / 1.2)  # balões formam um grande coração
    for k in range(16):
        a = k / 16 * 2 * math.pi; hx_ = 16 * math.sin(a) ** 3; hy_ = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        front.append(lambda d, hx_=hx_, hy_=hy_, k=k: hballoon(d, lerp(660, 470 + hx_ * 7, hk), lerp(FL - 190, 150 + hy_ * 7, hk), 9, ["#ff3a7a", "#ff6ab0", "#ff2a4a"][k % 3]))
    if bt(u, .9, 7.0): front.append(lambda d: notes_(d, 400, FL - 130, u, 5))
    if u > 7.5: front.append(lambda d: heart(d, 396, FL - 96, 6))
    cam = ckeys(u, [(0, 405, 1.0, None), (1.4, 405, 1.0, None), (1.41, 380, 1.5, None), (3.0, 380, 1.6, None), (3.01, 220, 1.4, None), (4.4, 230, 1.4, None), (4.41, 480, 1.05, 240), (5.8, 480, 1.05, 220),
                    (5.81, 745, 1.9, FL - 120), (6.8, 745, 2.0, FL - 110), (6.81, 395, 1.6, None), (8, 395, 1.7, None)])
    return dict(bg=(cur, True, 0.), act=act, back=back, front=front, cam=cam, spots=(1., ((255, 120, 170), (255, 240, 160), (120, 200, 255))))
KX, KY, KM = 373, 0, (402, FL - 130)  # posição do selinho (ajustada no quadro)
def S78(s):  # FINAL + BEIJO
    u = s - 36; act, back, front = [], [], []
    back.append(lambda d: big_cup(d, 470, 1., 1., part="wrap"))
    tcx = lerp(362, 374, ease(u / .6)) if u < 1.0 else lerp(374, KX, ease((u - 1.0) / .25)); kiss = u > 1.2; tn = int(2 * round(12 * ease((u - .95) / .3))) if u > .95 else 0
    act.append(A("TB", 430, -1, 0, z=1.5, turn=tn, mood="shock" if u < .9 else "smile", closed=1 if u > .9 else 0, crouch=0))
    act.append(A("TC", tcx, 1, -KY if u > 1.0 else 0, z=1.6, turn=tn, arm=1, closed=1 if u > .6 else 0, mood="smile"))
    if kiss: front.append(lambda d: burst_hearts(d, KM[0], KM[1] - 70, ((u - 1.2) / 1.0) % 1, 10, 5 + int((u - 1.2) / 1.0), 70)); front.append(lambda d: burst_hearts(d, KM[0], KM[1] - 70, ((u - 1.7) / 1.0) % 1, 8, 9, 50) if u > 1.7 else None)
    if kiss:
        front.append(lambda d: [d.ellipse([x_ - 8, FL - 140, x_ + 8, FL - 130], fill=(255, 70, 110, int(110 * ease((u - 1.2) / .4)))) for x_ in (352, 420)])  # rubor
        front.append(lambda d: [d.rectangle([KM[0] - 1 + o * 9, KM[1] - 22 - 3 * math.sin(u * 8 + o), KM[0] + 1 + o * 9, KM[1] - 18 - 3 * math.sin(u * 8 + o)], fill="#fff6c0") for o in (-1, 1)])
    if bt(u, 1.2, 1.55): front.append(lambda d: heart(d, KM[0], KM[1] - 14 - 30 * (u - 1.2), int(4 + 8 * eo((u - 1.2) / .2))))
    if u > 1.9:  # Withered Bonnie espia ao fundo, com ciúme
        act.append(A("WB", lerp(520, 478, ease((u - 1.9) / .4)), -1, 0, z=.5, tilt=-6, arm=4, crouch=2)); front.append(lambda d: [d.line([(470 + i * 8, FL - 214), (474 + i * 8, FL - 206)], fill="#ff3040", width=3) for i in range(3)] if u > 2.3 else None)
    cam = ckeys(u, [(0, 400, 2.4, FL - 150), (1.2, 402, 2.8, FL - 155), (1.9, 420, 2.5, FL - 155), (3, 425, 2.4, FL - 150)])
    return dict(bg=(1., True, 0.), act=act, back=back, front=front, cam=cam, spots=(1., ((255, 120, 170), (255, 240, 160), (255, 120, 170))))
SC = [(0, 5, S2), (5, 10, S3), (10, 20, S4), (20, 28, S5), (28, 36, S6), (36, 39.5, S78)]
def state(s):
    for a, b, f in SC:
        if s < b: return f(s)
    return S78(s)

# ---------------- composição ----------------
def layer(im, items):
    d = ImageDraw.Draw(im, "RGBA")
    for it in items:
        if isinstance(it, tuple):
            if it[1] >= 1: continue
            lid, pos = big_cup(d, it[2], it[3], it[1], part="lid"); im.alpha_composite(lid, (max(0, pos[0]), max(0, pos[1]))); d = ImageDraw.Draw(im, "RGBA")
        else: it(d)
def world(s):
    st = state(s); im = bg(*st["bg"]).copy()
    if "spots" in st and st["spots"][0] > 0: spots(im, st["spots"][0], s, st["spots"][1])
    layer(im, st["back"])
    for a in sorted(st["act"], key=lambda a: a["z"]): put(im, a)
    layer(im, st["front"]); return im, st["cam"]
ZF = .85  # câmera um pouco mais afastada
def view(im, cam, zf=ZF):
    cx, cy, z = cam; z = max(1., z * zf); cw, ch = W / 3 / z, HH / z
    if cy is None: cy = FL + 50 - ch * .5
    x0 = cl(cx - cw / 2, 0, W - cw); y0 = cl(cy - ch / 2, 0, HH - ch); return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((270, 480), Image.NEAREST)
CUTS = [0, 2.91, 3.31, 3.96, 5, 6.3, 7.08, 7.79, 8.64, 9.19, 9.53, 10, 12, 14, 16, 18, 20, 22.61, 23.01, 24.81, 25.21, 28, 29.41, 31.01, 32.41, 33.81, 34.81, 36]
def story(s): im, cam = world(s); return view(im, cam)
def rewind_fx(sm, t):
    a = np.asarray(sm.convert("RGB"), dtype=np.float32); r = np.random.default_rng(int(t * 100)); g = a.mean(axis=2, keepdims=True); a = a * .35 + g * .65; a[..., 2] += 30
    for _ in range(10): y = r.integers(0, 460); h = r.integers(4, 24); a[y:y + h] = np.roll(a[y:y + h], int(r.integers(-30, 30)), axis=1)
    a[::4] *= .6; im = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(im)
    for i in range(2): x0 = 100 + i * 30; d.polygon([(x0 + 26, 210), (x0 + 26, 262), (x0, 236)], fill="#ffffff", outline="#000")
    return im
def cta(k):  # like/inscrever no enquadramento padrão: placa dourada pendurada, like à esquerda, inscrever à direita
    sm = view(shade(bg(1., True, 0.), .5), (405, None, 1.0)).convert("RGBA"); d = ImageDraw.Draw(sm, "RGBA")
    for cx_ in (108, 162):
        for y in range(0, 136, 8): d.rectangle([cx_ - 2, y, cx_ + 2, y + 5], outline="#c8a030")
    gold_btn(d, 135, 148, k + END)
    L = Image.new("RGBA", (135, 240)); dl = ImageDraw.Draw(L); bx, sx, by = 16, 119, 150; lk, sb = k > 1.2, k > 2.4
    pr = 3 if 1.15 < k < 1.4 else 0
    dl.rectangle([bx - 14, by - 14 + pr, bx + 14, by + 16], fill="#2f6bff" if lk else "#1d1a26", outline="#fff", width=2)
    dl.rectangle([bx - 12, by - 1 + pr, bx - 6, by + 12], fill="#fff"); dl.polygon([(bx - 4, by - 1 + pr), (bx + 2, by - 13 + pr), (bx + 6, by - 11 + pr), (bx + 4, by - 4 + pr), (bx + 12, by - 4 + pr), (bx + 12, by + 12), (bx - 4, by + 12)], fill="#fff")
    pr = 3 if 2.35 < k < 2.6 else 0
    dl.rectangle([sx - 16, by - 14 + pr, sx + 16, by + 16], fill="#5a5a66" if sb else "#ff2a2a", outline="#fff", width=2)
    if sb: sw = int(3 * math.sin(k * 30)) if k < 3.2 else 0; dl.ellipse([sx - 8 + sw, by - 11, sx + 8 + sw, by + 7], fill="#ffd84a"); dl.rectangle([sx - 10 + sw, by + 4, sx + 10 + sw, by + 8], fill="#ffd84a")
    else: dl.polygon([(sx - 8, by - 10), (sx - 8, by + 10), (sx + 10, by)], fill="#fff")
    if not lk and (k * 3) % 1 < .6: dl.rectangle([bx - 17, by - 17, bx + 17, by + 17], outline="#ffe040")
    elif lk and not sb and (k * 3) % 1 < .6: dl.rectangle([sx - 19, by - 17, sx + 19, by + 17], outline="#ffe040")
    sm.alpha_composite(L.resize((270, 480), Image.NEAREST))
    bx_, bst, bb_, bvx = walk(k, [(0, 105), (.95, 80), (1.6, 80), (3.4, 105)]); cx_, cst, cb, cvx = walk(k, [(0, 165), (2.0, 165), (2.25, 192), (2.8, 192), (3.4, 165)])
    wave = k > 3.5 and (k * 2.5) % 1 < .5
    tb = spr("TB", step=bst, arm=1 if bt(k, .95, 1.5) else (2 if wave else 0), mood="smile", crouch=3 if bt(k, 1.15, 1.4) else 0)
    tc = spr("TC", step=cst, arm=1 if bt(k, 2.2, 2.7) else (2 if wave else 5), mood="smile", crouch=3 if bt(k, 2.35, 2.6) else 0, love=1 if k > 3.4 else 0)
    sm.alpha_composite(flip(tb), (int(bx_ - 70), 400 - 188 + bb_)); sm.alpha_composite(tc, (int(cx_ - 70), 400 - 188 + cb))
    d = ImageDraw.Draw(sm, "RGBA")
    if lk: burst_hearts(d, bx * 2, by * 2, ((k - 1.2) / .9) % 1, 6, 1, 40)
    if sb: [d.polygon([(sx * 2 + 40 * math.cos(n * 1.6 + k * 4) + a, by * 2 + 30 * math.sin(n * 1.6 + k * 4) + b) for a, b in ((0, -4), (1, -1), (4, 0), (1, 1), (0, 4), (-1, 1), (-4, 0), (-1, -1))], fill="#ffffff") for n in range(4)]
    if k > 3.4: heart(d, 135, 196 - 6 * math.sin(k * 5), 9)
    if k < .3: sm.alpha_composite(Image.new("RGBA", sm.size, (0, 0, 0, int(255 * (1 - k / .3)))))
    return sm
def small(t):
    VT[0] = t
    if t < HOOK:  # GANCHO: o beijo em close e o ciúme do Withered Bonnie
        if t < 1.0: im, _ = world(37.7 + t * .5); return view(im, (402, FL - 160, 3.4 - .5 * eo(t)), 1.), "hook"
        im, _ = world(38.6 + (t - 1) * .4); return view(im, (480, FL - 165, 3.2), 1.), "hook"
    if t < T0: return story(lerp(38.5, 0., ease((t - HOOK) / RW))), "rewind"
    if t < END: return story(smap(t - T0)), "story"
    return cta(t - END), "cta"
def frame(t, out=(1080, 1920)):
    sm, mode = small(t); sm = sm.convert("RGBA"); sh = 0
    if mode == "rewind": sm = rewind_fx(sm, t)
    if mode in ("story", "hook"): sm.alpha_composite(V5.vignette(270, 480))
    if mode == "hook":
        k = t if t < 1 else t - 1
        if k < .12: sm.alpha_composite(Image.new("RGBA", sm.size, (255, 255, 255, int(230 * (1 - k / .12)))))
        sh = 5 * max(0, 1 - k / .3)
    if mode == "story":
        s = smap(t - T0); k = min([s - c for c in CUTS if s >= c] + [9])
        if k < .08: sm.alpha_composite(Image.new("RGBA", sm.size, (255, 255, 255, int(150 * (1 - k / .08)))))
        if 25.2 <= s < 25.5: sh = 6 * (1 - (s - 25.2) / .3)
        if 7.95 <= s < 8.3 or bt(s, 10.3, 10.4) or bt(s, 10.8, 10.9) or bt(s, 11.3, 11.4) or bt(s, 11.7, 11.8): sh = max(sh, 3)
    if sh: sm = sm.transform(sm.size, Image.AFFINE, (1, 0, int(math.sin(t * 70) * sh), 0, 1, 0), resample=Image.NEAREST)
    big = sm.convert("RGB").resize(out, Image.NEAREST)
    if out == (1080, 1920): big.paste(V5.V3.WM, (190, int(120 + 1580 * (.5 - .5 * math.cos(2 * math.pi * t / 15)))), V5.V3.WM)
    return big
def render(p, t0=0., t1=DUR):
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", p], stdin=subprocess.PIPE)
    for n in range(int(t0 * FPS), int(t1 * FPS)): pr.stdin.write(frame(n / FPS).tobytes())
    pr.stdin.close(); pr.wait(); print("ok", p)
if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "sheet":
        ts = [float(v) for v in a[1:]]; cols = 8; rows = (len(ts) + cols - 1) // cols; sh = Image.new("RGB", (cols * 272, rows * 486), "#000")
        for i, t in enumerate(ts): sh.paste(frame(t, (270, 480)), ((i % cols) * 272, (i // cols) * 486))
        sh.save("sheet_cup.png"); print("ok")
    else: render(a[0] if a else "cupido.mp4")
