"""Animatrônicos ORIGINAIS do canal (pixel art 140x200, mesmo rig/IK dos outros: ombros em (cx±27,86), braço = 2 x 31 px).
 otter  = Capitão Ferrugem (lontra pirata: bandana, tapa-olho, gancho de latão)
 hare   = Coelho Pixel (lebre gamer: fone com microfone, cachecol laranja, tela no peito)
 hen    = Dona Penas (galinha: crista, avental-babador azul e branco)
pose: step(-1,0,1) lean crouch tilt eyes(on|closed|happy|wide|angry|focus) jaw(0-6) hands((hl),(hr)) back apron(on|off) stain ear"""
import math, functools
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

def hx(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def T3(a, b, c): return (hx(a), hx(b), hx(c))
OUT = (14, 10, 24)
PAL = dict(
    otter=dict(body=T3('#17504c', '#2b8a80', '#62c8b8'), belly=T3('#a08c5c', '#e6d8a8', '#fff6d8'), acc=T3('#6a1018', '#c42838', '#f26a74'), boot=T3('#2e1c10', '#5e3c20', '#94603a'), brass=T3('#7a5a10', '#d0a030', '#fff0a0')),
    hare=dict(body=T3('#1e5a46', '#38a07c', '#7fe0b8'), belly=T3('#b4b8c8', '#eceef8', '#ffffff'), acc=T3('#a04a08', '#ec8a24', '#ffc468'), boot=T3('#22223a', '#3c3c64', '#6a6aa0'), cy=T3('#0a6a78', '#28d0e8', '#b8fcff')),
    hen=dict(body=T3('#9c2848', '#e0607c', '#ff9cb0'), belly=T3('#c8a888', '#f6e4cc', '#fffaf0'), acc=T3('#800c18', '#d82838', '#ff6a74'), boot=T3('#8a4a08', '#e08a1c', '#ffc458'), blue=T3('#1c4a98', '#3c84e0', '#a0d0ff'), beak=T3('#9a5008', '#f0a028', '#ffe070')))
HAND = dict(otter=T3('#5e3c20', '#e6d8a8', '#fff6d8'), hare=T3('#b4b8c8', '#eceef8', '#ffffff'), hen=T3('#9c2848', '#e0607c', '#ff9cb0'))

def ell(d, b, c, k=3):
    x0, y0, x1, y1 = b; d.ellipse(b, fill=c[0]); d.ellipse([x0 + 1, y0 + 1, x1 - k, y1 - k], fill=c[1])
    w, h = x1 - x0, y1 - y0
    if w > 9 and h > 9: d.ellipse([x0 + 2 + w * .12, y0 + 2 + h * .08, x0 + 2 + w * .12 + w * .36, y0 + 2 + h * .08 + h * .24], fill=c[2])
def rr(d, b, c, r=5, k=3):
    x0, y0, x1, y1 = b; d.rounded_rectangle(b, r, fill=c[0]); d.rounded_rectangle([x0 + 1, y0 + 1, x1 - k, y1 - k], r, fill=c[1]); d.line([x0 + 3, y0 + 2, x1 - k - 3, y0 + 2], fill=c[2])

def ik(S, Tg, side, L=31):
    dx, dy = Tg[0] - S[0], Tg[1] - S[1]; r = min(math.hypot(dx, dy), 2 * L - 1); ang = math.atan2(dy, dx); a = math.acos(max(-1, min(1, r / (2 * L))))
    c = [(S[0] + L * math.cos(ang + s * a), S[1] + L * math.sin(ang + s * a)) for s in (1, -1)]
    el = max(c, key=lambda p: side * (p[0] - S[0]) + .3 * p[1]); return el, (S[0] + r * math.cos(ang), S[1] + r * math.sin(ang))
def limb(d, S, E, H, c, w=9):
    for (a, b) in ((S, E), (E, H)):
        d.line([a, b], fill=c[0], width=w + 2);
    for (a, b) in ((S, E), (E, H)): d.line([a, b], fill=c[1], width=w)
    for (a, b) in ((S, E), (E, H)): d.line([(a[0] - 1, a[1] - 1), (b[0] - 1, b[1] - 1)], fill=c[2], width=2)
    d.ellipse([E[0] - 5, E[1] - 5, E[0] + 5, E[1] + 5], fill=c[1], outline=c[0])

def eyes(d, kind, hx_, hy, mode, dx=12, back=False):
    for s in (-1, 1):
        x = hx_ + s * dx
        if kind == 'otter' and s == 1:                                    # tapa-olho no olho direito da tela
            d.ellipse([x - 7, hy - 7, x + 7, hy + 7], fill=(10, 8, 14)); d.line([(hx_ - 26, hy - 14), (x - 3, hy - 4)], fill=(10, 8, 14), width=2); d.line([(x + 5, hy + 4), (hx_ + 26, hy + 12)], fill=(10, 8, 14), width=2); continue
        if mode == 'closed': d.arc([x - 6, hy - 4, x + 6, hy + 5], 200, 340, fill=OUT, width=2)
        elif mode == 'happy': d.arc([x - 6, hy - 3, x + 6, hy + 8], 200, 340, fill=OUT, width=2)
        elif mode == 'focus': d.line([x - 6, hy, x + 6, hy], fill=OUT, width=3); d.line([x - 5, hy - 4 + (s > 0) * 1, x + 5, hy - 2 - (s > 0) * 1], fill=OUT, width=1)
        else:
            r = 7 if mode == 'wide' else 6
            d.ellipse([x - r, hy - r, x + r, hy + r], fill=(250, 250, 255), outline=OUT)
            ic = PAL['hare']['cy'][1] if kind == 'hare' else ((40, 30, 60) if kind != 'hen' else (60, 30, 80)); pr = 4 if mode == 'wide' else 3
            d.ellipse([x - pr + 1, hy - pr, x + pr, hy + pr + 1], fill=ic); d.point([(x - 1, hy - 2)], fill=(255, 255, 255)); d.point([(x, hy - 3)], fill=(255, 255, 255))
            if mode == 'angry': d.line([x - 8 * (-s), hy - 9 + 5, x + 8 * (-s), hy - 9], fill=OUT, width=3) if False else d.line([x - s * 8, hy - 10, x + s * 6, hy - 5], fill=OUT, width=3)
            if mode == 'wide': d.arc([x - 8, hy - 15, x + 8, hy - 7], 200, 340, fill=OUT, width=2)

@functools.lru_cache(maxsize=3000)
def _char(kind, k):
    k = dict(k); P = PAL[kind]; B, BE, AC, BO = P['body'], P['belly'], P['acc'], P['boot']
    step, lean, y0, tilt, md, jaw, back = k['step'], k['lean'], k['crouch'], k['tilt'], k['eyes'], k['jaw'], k['back']
    hands = k['hands'] or ((34, 128), (106, 128)); cx = 70 + lean; L = Image.new('RGBA', (140, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if kind == 'otter':                                                         # cauda grossa atrás
        pts = [(cx + 16, 148 + y0), (cx + 44, 150 + y0), (cx + 52, 132 + y0), (cx + 44, 118 + y0), (cx + 36, 134 + y0), (cx + 20, 134 + y0)]
        d.polygon(pts, fill=B[0]); d.polygon([(a + (-1 if b < 140 else 0), b + 1) for a, b in pts][:3] + [(cx + 36, 138 + y0)], fill=B[1]); d.ellipse([cx + 40, 118 + y0, cx + 54, 130 + y0], fill=BE[1])
    for s in (-1, 1):                                                           # pernas + botas
        fx = cx + s * 15 + s * step * 6 + (lean // 3); lift = 4 if (step and s == step) else 0
        rr(d, [fx - 8, 130 + y0, fx + 8, 172], B, 4)
        rr(d, [fx - 11 + (3 if s > 0 else -1), 166 - lift, fx + 11 + (3 if s > 0 else -1), 188 - lift], BO, 5)
        d.rectangle([fx - 9, 168 - lift, fx + 9, 171 - lift], fill=BO[2])
    ell(d, [cx - 29, 68 + y0, cx + 29, 140 + y0], B, 5)                         # tronco
    if back:
        rr(d, [cx - 19, 80 + y0, cx + 19, 124 + y0], P['boot'], 6); d.rectangle([cx - 7, 90 + y0, cx + 7, 100 + y0], fill=(12, 12, 24)); d.point([(cx - 3, 95 + y0), (cx + 3, 95 + y0)], fill=P['cy'][1])
        d.line([cx - 29, 100 + y0, cx - 18, 100 + y0], fill=OUT, width=2); d.line([cx + 18, 100 + y0, cx + 29, 100 + y0], fill=OUT, width=2)
    else:
        ell(d, [cx - 19, 80 + y0, cx + 19, 132 + y0], BE, 4)
        if kind == 'otter':
            for yy in range(86, 128, 9): d.line([cx - 17, yy + y0, cx + 17, yy + y0], fill=B[1], width=3)
            rr(d, [cx - 22, 124 + y0, cx + 22, 134 + y0], P['boot'], 3); rr(d, [cx - 6, 124 + y0, cx + 6, 134 + y0], P['brass'], 2)
        if kind == 'hare':
            rr(d, [cx - 12, 92 + y0, cx + 12, 114 + y0], T3('#0a1018', '#142238', '#2c4a70'), 3); d.point([(cx - 6, 98 + y0), (cx - 3, 98 + y0), (cx + 3, 98 + y0), (cx + 6, 98 + y0)], fill=P['cy'][2])
            d.line([cx - 5, 106 + y0, cx - 3, 108 + y0], fill=P['cy'][1]); d.line([cx - 3, 108 + y0, cx + 5, 104 + y0], fill=P['cy'][1])
        if kind == 'hen' and k['apron'] == 'on':
            d.polygon([(cx - 21, 78 + y0), (cx + 21, 78 + y0), (cx + 24, 126 + y0), (cx, 132 + y0), (cx - 24, 126 + y0)], fill=(210, 205, 215)); d.polygon([(cx - 19, 80 + y0), (cx + 19, 80 + y0), (cx + 22, 124 + y0), (cx, 129 + y0), (cx - 22, 124 + y0)], fill=(250, 248, 252))
            d.line([(cx - 21, 78 + y0), (cx - 24, 126 + y0), (cx, 132 + y0), (cx + 24, 126 + y0), (cx + 21, 78 + y0)], fill=P['blue'][1], width=2)
            hx_, hy_ = cx, 100 + y0; d.polygon([(hx_ - 8, hy_ - 2), (hx_, hy_ + 8), (hx_ + 8, hy_ - 2), (hx_ + 4, hy_ - 6), (hx_, hy_ - 3), (hx_ - 4, hy_ - 6)], fill=AC[1]); d.point([(hx_ - 5, hy_ - 4)], fill=AC[2])
            rng = np.random.RandomState(7); st = k['stain']
            for _ in range(int(26 * st)): d.point((cx + rng.randint(-17, 17), 108 + y0 + rng.randint(0, 20)), fill=[(236, 110, 160), (150, 100, 60), (255, 190, 210)][rng.randint(0, 3)])
    # ---- braços (IK)
    for side, hnd in ((-1, hands[0]), (1, hands[1])):
        S = (cx + side * 27, 86 + y0); el, H = ik(S, (hnd[0] + lean, hnd[1] + y0 * 0), side); limb(d, S, el, H, B)
        if kind == 'otter' and side == 1:                                       # gancho de latão
            d.ellipse([H[0] - 5, H[1] - 5, H[0] + 5, H[1] + 5], fill=P['brass'][1], outline=P['brass'][0]); d.arc([H[0] - 5, H[1] - 1, H[0] + 8, H[1] + 13], 270, 120, fill=P['brass'][0], width=4); d.arc([H[0] - 5, H[1] - 1, H[0] + 8, H[1] + 13], 270, 120, fill=P['brass'][2], width=2); d.polygon([(H[0] - 5, H[1] + 8), (H[0] - 1, H[1] + 4), (H[0] - 1, H[1] + 10)], fill=P['brass'][2])
        else: ell(d, [H[0] - 7, H[1] - 7, H[0] + 7, H[1] + 7], HAND[kind], 3); d.point([(H[0] - 2, H[1] + 2), (H[0] + 1, H[1] + 3)], fill=HAND[kind][0])
    # ---- cabeça
    hxx, hy = cx + tilt, 42 + y0
    if kind == 'otter':
        for s in (-1, 1): ell(d, [hxx + s * 25 - 6, hy - 28, hxx + s * 25 + 6, hy - 16], B, 2); d.ellipse([hxx + s * 25 - 3, hy - 25, hxx + s * 25 + 3, hy - 19], fill=BE[1])
        ell(d, [hxx - 29, hy - 25, hxx + 29, hy + 25], B, 5)
        if not back:
            ell(d, [hxx - 17, hy + 2, hxx + 17, hy + 27], BE, 3); d.ellipse([hxx - 5, hy + 3, hxx + 5, hy + 10], fill=(24, 14, 24)); d.point([(hxx - 2, hy + 5)], fill=(255, 255, 255))
            if jaw: d.pieslice([hxx - 11, hy + 12, hxx + 11, hy + 12 + 6 + jaw * 2], 0, 180, fill=(70, 12, 30)); d.rectangle([hxx - 4, hy + 13, hxx + 4, hy + 15], fill=(250, 250, 250))
            else: d.arc([hxx - 9, hy + 8, hxx + 9, hy + 20], 20, 160, fill=OUT, width=1)
            for s in (-1, 1):
                for i in (0, 1): d.line([hxx + s * 13, hy + 10 + i * 4, hxx + s * 26, hy + 8 + i * 6], fill=BE[2], width=1)
            eyes(d, 'otter', hxx, hy - 7, md)
        d.polygon([(hxx - 30, hy - 12), (hxx + 30, hy - 12), (hxx + 24, hy - 26), (hxx + 6, hy - 31), (hxx - 18, hy - 29)], fill=AC[1]); d.line([hxx - 30, hy - 12, hxx + 30, hy - 12], fill=AC[0], width=2); d.line([hxx - 18, hy - 29, hxx + 6, hy - 31], fill=AC[2])
        for (px, py) in ((-14, -20), (-3, -24), (10, -19), (-22, -15), (20, -14)): d.point([(hxx + px, hy + py), (hxx + px + 1, hy + py)], fill=(250, 240, 230))
        d.polygon([(hxx + 28, hy - 16), (hxx + 40, hy - 6), (hxx + 34, hy - 14), (hxx + 42, hy - 20)], fill=AC[1])
    if kind == 'hare':
        e = k['ear']
        for s in (-1, 1):
            tip = hxx + s * (10 + e * (3 if s > 0 else 1)); ell(d, [tip - 8, hy - 66, tip + 8, hy - 10], B, 3); d.ellipse([tip - 4, hy - 58, tip + 4, hy - 16], fill=(244, 150, 190)); d.line([tip, hy - 56, tip, hy - 22], fill=(210, 100, 150), width=1)
        ell(d, [hxx - 28, hy - 24, hxx + 28, hy + 26], B, 5)
        if not back:
            ell(d, [hxx - 15, hy + 3, hxx + 15, hy + 24], BE, 3); d.polygon([(hxx - 4, hy + 4), (hxx + 4, hy + 4), (hxx, hy + 9)], fill=(240, 120, 170))
            if jaw: d.ellipse([hxx - 8, hy + 12, hxx + 8, hy + 12 + 4 + jaw * 2], fill=(80, 14, 40))
            else: d.line([hxx - 5, hy + 12, hxx + 5, hy + 12], fill=OUT); d.rectangle([hxx - 3, hy + 12, hxx + 3, hy + 16], fill=(250, 250, 250), outline=(180, 180, 200)); d.line([hxx, hy + 12, hxx, hy + 16], fill=(180, 180, 200))
            eyes(d, 'hare', hxx, hy - 5, md); d.ellipse([hxx - 22, hy + 3, hxx - 16, hy + 8], fill=(240, 130, 170)); d.ellipse([hxx + 16, hy + 3, hxx + 22, hy + 8], fill=(240, 130, 170))
        d.arc([hxx - 30, hy - 36, hxx + 30, hy + 8], 190, 350, fill=(26, 26, 44), width=4)                 # fone
        for s in (-1, 1): rr(d, [hxx + s * 28 - 6, hy - 8, hxx + s * 28 + 6, hy + 12], T3('#10101c', '#2a2a48', '#5a5a90'), 4, 2); d.ellipse([hxx + s * 28 - 2, hy - 1, hxx + s * 28 + 2, hy + 3], fill=P['cy'][1])
        if not back: d.line([(hxx - 28, hy + 10), (hxx - 24, hy + 20), (hxx - 10, hy + 22)], fill=(26, 26, 44), width=2); d.ellipse([hxx - 14, hy + 19, hxx - 8, hy + 25], fill=(26, 26, 44))
        d.polygon([(cx - 22, 70 + y0), (cx + 22, 70 + y0), (cx + 18, 80 + y0), (cx - 18, 80 + y0)], fill=AC[1]); d.line([cx - 22, 70 + y0, cx + 22, 70 + y0], fill=AC[2]); d.polygon([(cx + 4, 78 + y0), (cx + 16, 78 + y0), (cx + 14, 96 + y0), (cx + 6, 94 + y0)], fill=AC[1]); d.line([cx + 10, 80 + y0, cx + 10, 94 + y0], fill=AC[0])
    if kind == 'hen':
        for i, (px, ph) in enumerate(((-9, 14), (0, 20), (9, 14))): ell(d, [hxx + px - 6, hy - 25 - ph + 8, hxx + px + 6, hy - 18], AC, 2)
        ell(d, [hxx - 29, hy - 25, hxx + 29, hy + 25], B, 5)
        if not back:
            d.polygon([(hxx - 9, hy + 2), (hxx + 9, hy + 2), (hxx, hy + 12)], fill=P['beak'][1]); d.line([hxx - 9, hy + 2, hxx + 9, hy + 2], fill=P['beak'][2])
            if jaw: d.polygon([(hxx - 7, hy + 10), (hxx + 7, hy + 10), (hxx, hy + 14 + jaw * 2)], fill=P['beak'][0]); d.polygon([(hxx - 5, hy + 11), (hxx + 5, hy + 11), (hxx, hy + 12 + jaw * 2)], fill=(80, 14, 40))
            else: d.polygon([(hxx - 7, hy + 10), (hxx + 7, hy + 10), (hxx, hy + 16)], fill=P['beak'][1])
            d.ellipse([hxx - 3, hy + 17, hxx + 3, hy + 25], fill=AC[1])
            eyes(d, 'hen', hxx, hy - 6, md, dx=13)
            for s in (-1, 1): d.ellipse([hxx + s * 21 - 4, hy + 2, hxx + s * 21 + 4, hy + 8], fill=(255, 130, 150)); d.line([hxx + s * 13, hy - 14, hxx + s * 19, hy - 17], fill=OUT, width=1)
        d.rectangle([hxx - 28, hy - 14, hxx + 28, hy - 10], fill=P['blue'][1]); d.line([hxx - 28, hy - 14, hxx + 28, hy - 14], fill=P['blue'][2])
    # ---- contorno + acabamento
    a = np.array(L)[..., 3] > 0; big = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
    out = Image.new('RGBA', L.size, OUT + (0,)); out.putalpha(big); out.alpha_composite(L); arr = np.array(out).astype(float); rng = np.random.RandomState(3)
    arr[..., :3] += rng.randint(-5, 6, arr.shape[:2])[..., None] * (arr[..., 3:4] > 0); return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

def char(kind, step=0, lean=0, crouch=0, tilt=0, eyes='on', jaw=0, hands=None, back=False, apron='on', stain=0.0, ear=0):
    if hands: hands = tuple((int(round(a)), int(round(b))) for a, b in hands)
    return _char(kind, tuple(sorted(dict(step=step, lean=lean, crouch=crouch, tilt=tilt, eyes=eyes, jaw=jaw, hands=hands, back=back, apron=apron, stain=round(stain, 1), ear=ear).items())))

def bib_prop(stain=1.0, wet=0.0, w=44, h=46, tilt=0):
    """avental-babador solto (objeto à parte, sujeira e umidade ajustáveis) - para a cena da lavagem"""
    im = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im); pts = [(4, 4), (w + 4, 4), (w + 7, h - 4), (w // 2 + 4, h + 4), (1, h - 4)]
    d.polygon(pts, fill=(200, 196, 208)); d.polygon([(6, 6), (w + 2, 6), (w + 4, h - 6), (w // 2 + 4, h + 1), (4, h - 6)], fill=(250, 248, 252)); d.line(pts + [pts[0]], fill=PAL['hen']['blue'][1], width=2)
    hx_, hy_ = w // 2 + 4, h // 2 - 2; d.polygon([(hx_ - 8, hy_ - 2), (hx_, hy_ + 8), (hx_ + 8, hy_ - 2), (hx_ + 4, hy_ - 6), (hx_, hy_ - 3), (hx_ - 4, hy_ - 6)], fill=PAL['hen']['acc'][1])
    rng = np.random.RandomState(11)
    for _ in range(int(60 * stain)): x, y = rng.randint(6, w + 1), rng.randint(8, h - 2); d.rectangle([x, y, x + rng.randint(0, 2), y + rng.randint(0, 2)], fill=[(236, 110, 160), (150, 100, 60), (255, 190, 210), (120, 70, 40)][rng.randint(0, 4)])
    if wet: a = np.array(im).astype(float); a[..., :3] *= (1 - .25 * wet); a[..., 2] += 18 * wet; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return im
