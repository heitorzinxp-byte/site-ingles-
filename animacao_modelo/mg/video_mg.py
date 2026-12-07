"""Quem consegue consertar a Mangle? — 180x320 x6, 24 fps, 36 s."""
import os, sys, math, random
from chars_mg import *
from video3 import sweat
from PIL import ImageFilter, ImageFont
W, H = 180, 320; SILK = "/tmp/claude-0/s/503472244315/scratchpad/voz/Silk-Bold.ttf"
class _F(dict):
    def __missing__(s, k): s[k] = ImageFont.truetype(SILK, k); return s[k]
FT = _F()
def rs(L, w, h):
    B = L.resize((L.width * 4, L.height * 4), Image.NEAREST).resize((max(1, w), max(1, h)), Image.LANCZOS); B.putalpha(B.getchannel("A").point(lambda v: 255 if v > 110 else 0)); return B
_C = {}
def spr(fn, sc, fl=False, **kw):
    k = (fn.__name__, sc, fl, tuple(sorted((a, str(b)) for a, b in kw.items())))
    if k not in _C: s = fn(**kw); s = s.transpose(Image.FLIP_LEFT_RIGHT) if fl else s; _C[k] = rs(s, round(140 * sc), round(200 * sc))
    return _C[k]
def put(im, s, x, y):  # âncora pés (70,188)/140x200
    ImageDraw.Draw(im).ellipse([x - s.width * .2, y - 2, x + s.width * .2, y + 2], fill=(0, 0, 0, 110)); im.alpha_composite(s, (int(x - s.width / 2), int(y - s.height * 188 / 200)))
BX, BY, SP_, SY_ = 84, 196, 72, 226; YS = SP_ + 24  # bancada (centro, topo), tomada roxa x, base das tomadas
def workshop(t=0, lamp=0.):
    im = Image.new("RGBA", (W, H), "#2c3646"); d = ImageDraw.Draw(im)
    for x in range(0, W, 30):  # placas metálicas
        for y in range(0, 200, 40): d.rectangle([x + 1, y + 1, x + 29, y + 39], fill="#3a4a5e", outline="#26303e"); [d.point((x + a, y + b), fill="#7a8a9e") for a in (4, 26) for b in (4, 36)]
    d.rectangle([0, 196, W, 200], fill="#1c2430")
    for i, y in enumerate((70, 112, 154)):  # prateleiras com peças e cabeças
        d.rectangle([34, y, 146, y + 3], fill="#6a7a8e"); d.line([34, y + 4, 146, y + 4], fill="#1c2430")
        r = random.Random(i)
        for x in range(40, 142, 16):
            k = r.randint(0, 3)
            if k == 0: d.ellipse([x, y - 11, x + 11, y], fill="#f4f0f4", outline="#1a1a22"); d.point((x + 3, y - 7), fill="#000"); d.point((x + 7, y - 7), fill="#000"); d.ellipse([x + 1, y - 5, x + 3, y - 3], fill="#f05a90")
            elif k == 1: d.ellipse([x, y - 10, x + 11, y], fill="#a8642a", outline="#3a1a08"); d.ellipse([x + 1, y - 12, x + 4, y - 8], fill="#a8642a")
            elif k == 2: d.rectangle([x + 2, y - 6, x + 10, y], fill="#9aa8b8", outline="#2a3240")
            else: d.line([x + 2, y - 1, x + 10, y - 8], fill="#c0c8d0", width=2)
        d.line([36, y + 4, 36, 196], fill="#4a5a6e", width=2); d.line([144, y + 4, 144, 196], fill="#4a5a6e", width=2)
    d.rectangle([0, 96, 26, 200], fill="#1a2a38", outline="#0e141c"); d.rectangle([3, 100, 23, 196], fill=(120, 180, 220, 70)); d.line([5, 104, 12, 120], fill=(255, 255, 255, 120)); [d.rectangle([5, y, 21, y + 1], fill="#4a5a6e") for y in (130, 160)]
    d.rectangle([154, 176, 178, 186], fill="#5a6a7e", outline="#1a2230"); [d.ellipse([x - 3, 194, x + 3, 200], fill="#111") for x in (158, 174)]; d.line([156, 186, 156, 196], fill="#5a6a7e"); d.line([176, 186, 176, 196], fill="#5a6a7e")
    a = t * 20; fx, fy = 166, 160; d.line([fx, fy + 8, fx, 176], fill="#5a6a7e", width=2); d.ellipse([fx - 9, fy - 9, fx + 9, fy + 9], fill="#2a3240", outline="#9aa8b8")
    for k in range(3): ang = a + k * 2.09; d.line([fx, fy, fx + 7 * math.cos(ang), fy + 7 * math.sin(ang)], fill="#c0c8d0", width=2)
    for y in range(200, H, 12):  # piso quadriculado cinza com faixas amarelas
        for x in range(0, W, 12): d.rectangle([x, y, x + 11, y + 11], fill="#6a7280" if (x // 12 + y // 12) % 2 else "#8a929e")
    for y in (204, 262): [d.polygon([(x, y), (x + 8, y), (x + 4, y + 6), (x - 4, y + 6)], fill="#f0c020" if (x // 8) % 2 == 0 else "#1a1a1a") for x in range(0, W + 8, 8)]
    return im
def bench(im):
    d = ImageDraw.Draw(im); d.rectangle([BX - 46, BY, BX + 46, BY + 6], fill="#9aa8b8", outline="#1a2230"); d.line([BX - 44, BY + 1, BX + 44, BY + 1], fill="#d8e0e8")
    d.rectangle([BX - 42, BY + 6, BX + 42, BY + 42], fill="#4a5a6e", outline="#1a2230"); [d.point((x, y), fill="#9aa8b8") for x in (BX - 39, BX + 39) for y in (BY + 9, BY + 39)]
    d.rectangle([BX - 42, BY + 42, BX - 36, BY + 54], fill="#2a3240"); d.rectangle([BX + 36, BY + 42, BX + 42, BY + 54], fill="#2a3240")
    for x, c in ((BX - 34, "#c03030"), (BX + 26, "#3060c0")): d.rectangle([x, BY - 5, x + 8, BY], fill=c, outline="#000")  # ferramentas
    d.line([BX + 10, BY - 2, BX + 22, BY - 2], fill="#c0c8d0", width=2)
    socket(im, SP_, SY_, "circle"); socket(im, YS, SY_, "tri")
def lamp(im, ang=0., on=True, target=None):
    d = ImageDraw.Draw(im); px, py = 40, 0; ex, ey = 62, 34; hx, hy = 92 + 30 * math.sin(ang), 56 - 6 * abs(math.sin(ang))
    d.line([px, py, ex, ey], fill="#5a6a7e", width=3); d.line([ex, ey, hx, hy], fill="#5a6a7e", width=3); d.ellipse([ex - 3, ey - 3, ex + 3, ey + 3], fill="#2a3240")
    tx, ty = target or (hx + 60 * math.sin(ang), BY)
    if on:
        L = Image.new("RGBA", im.size); ImageDraw.Draw(L).polygon([(hx - 5, hy + 4), (hx + 5, hy + 4), (tx + 34, ty), (tx - 34, ty)], fill=(255, 240, 190, 60)); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(3)))
    d.polygon([(hx - 9, hy + 5), (hx + 9, hy + 5), (hx + 5, hy - 5), (hx - 5, hy - 5)], fill="#2a3240", outline="#0e141c"); d.line([hx - 7, hy + 5, hx + 7, hy + 5], fill="#fff6c0" if on else "#555", width=2)
def plugged(im, sock_x, mx=BX + 4, my=BY - 30):  # plugue + cabo até a Mangle
    cable(im, [(mx, my), (mx - 4, BY + 4), (sock_x + 10, SY_ - 30), (sock_x + 2, SY_ - 20)], 3); plug(im, sock_x, SY_ - 13)
def vign(im):
    L = Image.new("L", (W, H), 0); ImageDraw.Draw(L).ellipse([-50, -20, W + 50, H + 30], fill=255); L = L.filter(ImageFilter.GaussianBlur(28))
    im.alpha_composite(Image.composite(Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (6, 4, 12, 200)), L))
def wm(im, t):
    p = [(30, 46), (100, 120), (24, 180), (96, 60)][int(t / 6) % 4]; L = Image.new("RGBA", im.size); ImageDraw.Draw(L).text(p, "heitorzinxp", font=FT[8], fill=(255, 255, 255, 40)); im.alpha_composite(L)
def label(im, s, sz=16, y=28, col="#ffe040"):  # a fonte não tem "ª": desenha o "a" sobrescrito à mão
    d = ImageDraw.Draw(im); n, rest = s.split("ª") if "ª" in s else (s, None)
    if rest is None: d.text((80, y), s, font=FT[sz], fill=col, anchor="mm", stroke_width=2, stroke_fill="#120818"); return
    sa = sz // 2 + 2; w0 = d.textlength(n, font=FT[sz]); w1 = d.textlength("a", font=FT[sa]) + 2; w2 = d.textlength(rest, font=FT[sz]); x = 80 - (w0 + w1 + w2) / 2
    k = dict(stroke_width=2, stroke_fill="#120818"); d.text((x, y), n, font=FT[sz], fill=col, anchor="lm", **k); d.text((x + w0 + 1, y - sz * .3), "a", font=FT[sa], fill=col, anchor="lm", **k)
    d.line([x + w0 + 1, y + 1 - sz * .05, x + w0 + w1 - 1, y + 1 - sz * .05], fill=col, width=1); d.text((x + w0 + w1, y), rest, font=FT[sz], fill=col, anchor="lm", **k)
def bubble(im, x, y, kind):
    d = ImageDraw.Draw(im); d.ellipse([x - 9, y - 9, x + 9, y + 7], fill="#ffffff", outline="#120818"); d.polygon([(x - 3, y + 5), (x + 2, y + 5), (x - 4, y + 11)], fill="#ffffff", outline="#120818"); d.line([x - 3, y + 5, x + 2, y + 5], fill="#ffffff")
    if kind == "heart": d.polygon([(x, y + 4), (x - 6, y - 2), (x - 3, y - 5), (x, y - 2), (x + 3, y - 5), (x + 6, y - 2)], fill="#e8306a")
    elif kind == "fire": d.polygon([(x, y - 7), (x + 5, y + 3), (x, y + 5), (x - 5, y + 3)], fill="#ff7a1a"); d.polygon([(x, y - 2), (x + 2, y + 3), (x - 2, y + 3)], fill="#ffe040")
    elif kind == "bulb": d.ellipse([x - 4, y - 7, x + 4, y + 1], fill="#ffe040", outline="#8a6a00"); d.rectangle([x - 2, y + 1, x + 2, y + 4], fill="#8a8a9a"); [d.point(p, fill="#ffffff") for p in ((x - 7, y - 6), (x + 7, y - 6), (x, y - 10))]
    else: d.text((x, y - 1), kind, font=FT[12], fill="#e02020" if kind == "!" else "#2060e0", anchor="mm")
def up6(im): return im.convert("RGB").resize((W * 6, H * 6), Image.NEAREST)
# ---------------- posições fixas com perspectiva (fundo menor/mais alto, frente maior/mais baixo) ----------------
POS = {"bonnie": (36, 200, .36), "puppet": (136, 200, .46), "freddy": (22, 254, .44), "chica": (146, 254, .42), "bb": (124, BY, .28)}
def who(im, n, **kw):
    x, y, sc = POS[n]; x += kw.pop("dx", 0); y += kw.pop("dy", 0); sc *= kw.pop("k", 1)
    f = puppet if n == "puppet" else (bb if n == "bb" else toy); kw = kw if n in ("puppet", "bb") else dict(who=n, **kw)
    put(im, spr(f, sc, kw.pop("fl", False), **kw), x, y)
def base(lampang=0., tgt=None, back=None):  # fundo -> fileira de trás (atrás da bancada) -> bancada
    im = workshop(); lamp(im, lampang, True, tgt)
    for n, kw in (back or {}).items(): who(im, n, **kw)
    bench(im); return im
def still_hook():
    im = base(back={"bonnie": dict(arm=4, mood="shock"), "puppet": dict(eyes="pin", tilt=-6)}); put(im, spr(mangle, .46), BX + 4, BY); plugged(im, SP_)
    who(im, "freddy", arm=4, mood="shock"); who(im, "chica", arm=4, mood="shock")
    [bubble(im, x, y, "!") for x, y in ((22, 160), (36, 110), (146, 162))]
    cupcake(im, 84, 262, 1.3, eyes="worry", red=1., mouth="o"); d = ImageDraw.Draw(im); [d.line([84 + s * 27, 230 + i * 8, 84 + s * 33, 224 + i * 8], fill="#ffffff") for s in (-1, 1) for i in range(3)]
    label(im, "4ª TENTATIVA...", 12); vign(im); wm(im, 0); return im
def still_try():
    im = base(.9, (40, 250), {"bonnie": {}, "puppet": dict(eyes="pin", ra=((10, 20), (24, 4)))}); put(im, spr(mangle, .46), BX + 4, BY); plugged(im, SP_)
    who(im, "chica", arm=4); who(im, "freddy", arm=2, jaw=4, dx=14, dy=-2)
    d = ImageDraw.Draw(im); [d.line([80, 154, 80 + 14 * math.cos(a), 154 + 14 * math.sin(a)], fill="#ffffff", width=2) for a in (0, 1.2, 2.4, 3.6, 4.8)]
    cupcake(im, 124, BY, .9, eyes="worry", red=.5, mouth="o"); bubble(im, 124, 160, "?"); label(im, "1ª", 20); vign(im); wm(im, 7); return im
def still_bb():  # BB raciocina (lâmpada) e arranca o plugue na força, inclinado para trás
    im = base(); put(im, spr(mangle, .46), BX + 4, BY); d = ImageDraw.Draw(im)
    px, py = SP_ + 12, SY_ - 15; cable(im, [(BX + 4, BY - 30), (BX, BY + 4), (px + 14, py - 14), (px + 2, py)], 3); plug(im, px, py)
    put(im, spr(bb, .5, True, arms="grab", lean=-8), px + 30, 250)
    for i in range(3): d.line([px - 6 - i * 3, py - 10 + i * 8, px - 12 - i * 3, py - 12 + i * 8], fill="#ffffff")
    d.line([SP_ - 2, SY_ - 8, SP_ + 4, SY_ - 14], fill="#ffe040"); d.line([SP_ + 2, SY_ - 4, SP_ + 8, SY_ - 6], fill="#ffe040")
    bubble(im, px + 18, py - 66, "bulb"); sweat(d, px + 36, py - 40)
    vign(im); im = im.crop((48, 140, 138, 300)).resize((180, 320), Image.NEAREST); wm(im, 25); return im
def still_build():  # montagem manual: cada um vai até a bancada pelo seu lado
    im = base(back={"bonnie": dict(arm=3, dx=8), "puppet": dict(eyes="pin", dx=-6, ra=((-10, 20), (-24, 8)))}); put(im, spr(mangle_fixed, .44, arm=1, eyes="stun", tilt=4), BX + 4, BY); plugged(im, YS)
    who(im, "freddy", arm=2, jaw=4, dx=10); who(im, "chica", arm=3, fl=True, dx=-6)
    d = ImageDraw.Draw(im); [d.line([BX + 4, 128, BX + 4 + 12 * math.cos(a), 128 + 12 * math.sin(a)], fill="#ffffff", width=2) for a in (0, 1.2, 2.4, 3.6, 4.8)]
    for x, y in ((56, 176), (114, 168), (88, 146)): d.ellipse([x - 6, y - 4, x + 6, y + 4], fill=(230, 230, 240, 170))
    vign(im); wm(im, 27); return im
def still_end():
    im = base(back={"bonnie": dict(arm=2), "puppet": dict(eyes="pin")}); put(im, spr(mangle_fixed, .46, arm=2, jaw=4), BX + 4, BY); plugged(im, YS)
    who(im, "freddy", arm=2, jaw=4); who(im, "chica", arm=2); who(im, "bb", arms="up", mouth="open")
    cupcake(im, 52, BY, 1.); [bubble(im, x, y, "heart") for x, y in ((88, 104), (36, 112), (146, 150))]; d = ImageDraw.Draw(im); r = random.Random(3); [d.point((r.randint(10, 170), r.randint(40, 240)), fill="#fff6a0") for _ in range(30)]
    vign(im); wm(im, 33); return im
# ---------------- animação ----------------
def blink(t, s): return (t * 1.0 + s * .37) % 3.1 < .12
def bob(t, s): return int(round(math.sin(t * 5 + s * 1.7)))
def scene_hook(t, red, parts=0.):  # palco do gancho em t (todos com medo, cupcake tremendo)
    sh = blink
    im = workshop(t); lamp(im, .06 * math.sin(t * 2), True)
    who(im, "bonnie", arm=4, mood="shock", dy=bob(t, 1), eyes="closed" if sh(t, 1) else "on"); who(im, "puppet", eyes="pin", tilt=-6 + int(3 * math.sin(t * 3)))
    bench(im); m = spr(mangle, .46, sway=int(2 * math.sin(t * 9)))
    put(im, m, BX + 4, BY); plugged(im, SP_)
    if parts:  # peças da Mangle voando (k=0 no lugar, k=1 longe)
        d = ImageDraw.Draw(im); r = random.Random(5)
        for i in range(9):
            a = r.uniform(3.6, 5.8); sp = r.uniform(50, 110); x = BX + 4 + math.cos(a) * sp * parts; y = 150 + math.sin(a) * sp * parts + 120 * parts * parts; c = r.choice(["#f4f0f4", "#f05a90", "#9aa8b8"])
            d.rectangle([x - 3, y - 2, x + 3, y + 2], fill=c, outline="#120818")
    who(im, "freddy", arm=4, mood="shock", dy=bob(t, 2), eyes="closed" if sh(t, 2) else "on"); who(im, "chica", arm=4, mood="shock", dy=bob(t, 3), eyes="closed" if sh(t, 3) else "on")
    if red < 1.01:
        j = int(round(math.sin(t * 70))) ; sq = 1 + .05 * math.sin(t * 40) + .1 * max(0, t - 1.1)
        cupcake(im, 84 + j, 262, 1.3 * (1 + .06 * max(0, t - 1.0)), sq, eyes="worry", red=red, mouth="o", t=t); d = ImageDraw.Draw(im)
        for s in (-1, 1):
            for i in range(3): L_ = 6 + int(3 * math.sin(t * 20 + i)); d.line([84 + s * 28, 232 + i * 8, 84 + s * (28 + L_), 230 + i * 8], fill="#ffffff")
        k = (t * 3) % 1; d.text((104 + 6 * k, 222 - 12 * k), "~", font=FT[10], fill=(255, 255, 255, int(255 * (1 - k))))  # assobio
    for (x, y), s in (((22, 160), 0), ((36, 110), .4), ((146, 162), .8)):
        if t > s * .5: bubble(im, x, y - int(3 * abs(math.sin(t * 6 + s))), "!")
    return im
def frosting(im, k, seed=9):  # glacê cobrindo a tela (k 0..1)
    if k <= 0: return
    L = Image.new("RGBA", im.size); d = ImageDraw.Draw(L); r = random.Random(seed)
    for i in range(26):
        x, y, R0 = r.uniform(-10, 190), r.uniform(-10, 330), r.uniform(28, 60); R1 = R0 * min(1, k * 1.3 - i * .012)
        if R1 > 0: d.ellipse([x - R1, y - R1, x + R1, y + R1 * .9], fill="#e0306e"); d.ellipse([x - R1 * .6, y - R1 * .7, x - R1 * .1, y - R1 * .3], fill="#ff8ab8")
        if R1 > 8: d.rectangle([x - 3, y, x + 3, y + R1 + 14 * k], fill="#e0306e"); d.ellipse([x - 4, y + R1 + 10 * k, x + 4, y + R1 + 18 * k], fill="#e0306e")
    for i in range(70):
        x, y = r.uniform(0, 180), r.uniform(0, 320)
        if k > .3: d.rectangle([x, y, x + 2, y + 1], fill=r.choice(["#ffe040", "#5ad0ff", "#ffffff", "#7a3ad8"]))
    im.alpha_composite(L)
def boom(im, k):  # PUF de brinquedo: anel, fumaça colorida, confeitos
    d = ImageDraw.Draw(im); cx, cy = 84, 236
    for i, c in enumerate(("#ff8ad0", "#ffe040", "#8ad0ff", "#b08aff")):
        a = i * 1.57 + .7; R = 10 + 40 * k; x, y = cx + 26 * k * math.cos(a), cy - 20 * k + 18 * k * math.sin(a); d.ellipse([x - R, y - R, x + R, y + R], fill=c)
    d.ellipse([cx - 30 * k - 8, cy - 30 * k - 8, cx + 30 * k + 8, cy + 30 * k + 8], outline="#ffffff", width=3)
def tapefx(im, t):  # rebobinar: tom roxo, linhas de varredura, "<<"
    im.alpha_composite(Image.new("RGBA", im.size, (60, 20, 110, 90))); d = ImageDraw.Draw(im); r = random.Random(int(t * 48))
    for _ in range(6): y = r.randint(0, H - 3); d.rectangle([0, y, W, y + 1], fill=(255, 255, 255, 70))
    d.text((20, 54), "<<", font=FT[20], fill="#ffffff", stroke_width=2, stroke_fill="#120818")
def scene_try1(t, tilt=0):  # início da 1ª tentativa (todos calmos, cupcake normal, BB ao fundo olhando o plugue)
    im = workshop(t); lamp(im, 0, True)
    who(im, "bonnie", dy=bob(t, 1), eyes="closed" if blink(t, 1) else "on"); who(im, "puppet", eyes="pin", ra=((10, 20), (24, 4)))
    put(im, spr(bb, .26, arms="none", lean=tilt), 118, 198)
    bench(im); put(im, spr(mangle, .46), BX + 4, BY); plugged(im, SP_)
    who(im, "freddy", dy=bob(t, 2), eyes="closed" if blink(t, 2) else "on"); who(im, "chica", dy=bob(t, 3), eyes="closed" if blink(t, 3) else "on")
    cupcake(im, 52, BY, .9, t=t); return im
def render(t):
    if t < 1.5: im = scene_hook(t, min(1., .75 + t * .2)); label(im, "4ª TENTATIVA...", 12)
    elif t < 2.0:
        k = (t - 1.5) / .5; im = scene_hook(t, 2., parts=min(1, k * 2)); boom(im, min(1, k * 3)); frosting(im, min(1, k * 2.2))
    elif t < 2.65:  # rebobina: glacê e peças voltam
        k = 1 - (t - 2.0) / .65; im = scene_hook(1.5 - (t - 2.0) * 2, 2. if k > .3 else .8, parts=k); frosting(im, k); tapefx(im, t)
    else:
        q = (t - 2.65) / .35; im = scene_try1(t, int(-6 * min(1, q * 2))); s = 20 + int(6 * max(0, 1 - q * 3)); label(im, "1ª", s); bubble(im, 124, 150, "?") if q > .5 else None
    vign(im)
    if 1.5 <= t < 1.8:  # tremor da explosão
        o = random.Random(int(t * 99)).randint(-3, 3); im2 = Image.new("RGBA", im.size, "#000"); im2.alpha_composite(im, (o, -o)); im = im2
    wm(im, t); return im
if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "anim":
    import subprocess; T = float(sys.argv[2]) if len(sys.argv) > 2 else 3.0
    if len(sys.argv) > 3:
        ts = [float(x) for x in sys.argv[3].split(",")]; sh = Image.new("RGB", (W * 2 * len(ts), H * 2))
        for i, tt in enumerate(ts): sh.paste(render(tt).convert("RGB").resize((W * 2, H * 2), Image.NEAREST), (i * W * 2, 0))
        sh.save("q.png"); print("ok"); sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "24", "-i", "-", "-c:v", "libx264", "-crf", "18", "-tune", "animation", "-pix_fmt", "yuv420p", "mg_sem_audio.mp4"], stdin=subprocess.PIPE)
    for n in range(int(T * 24)): ff.stdin.write(up6(render(n / 24)).tobytes())
    ff.stdin.close(); ff.wait(); print("ok"); sys.exit()
if __name__ == "__main__":
    fs = (still_hook, still_try, still_bb, still_build, still_end); sh = Image.new("RGB", (W * 2 * len(fs), H * 2))
    for i, f in enumerate(fs): sh.paste(up6(f()).resize((W * 2, H * 2), Image.NEAREST), (i * W * 2, 0))
    sh.save("quadros_mg.png"); print("ok")
