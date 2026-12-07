"""Springtrap & Mimic vs Lefty (Puppet) & Ennard — Etapa 1: sprites 140x200, pés em (70,188)."""
import os, sys, math, random
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..", p) for p in ("fvf", "tvw", "sbj")]
from chars import SE, SR, finish
from chars5 import cap, eye, teeth, BK
from chars3 import spring
BL = ("#0e0e12", "#24242c", "#44444e"); GR = ("#34343c", "#5a5a66", "#8a8a96"); RD = ("#4a0810", "#a81c2a", "#e04a5a"); GO = ("#8a5a00", "#e8b418", "#fff08a")
def stripe_hand(d, a, b, w=6):  # mão/braço listrado da Puppet saindo pela abertura
    n = 6
    for i in range(n):
        p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n); q = (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n)
        d.line([p, q], fill="#f4f4f4" if i % 2 else "#101014", width=w)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for k in (-.6, -.2, .2, .6): d.line([b, (b[0] + 9 * math.cos(ang + k), b[1] + 9 * math.sin(ang + k))], fill="#f4f4f4", width=2)
def lefty(step=0, lean=0, tilt=0, eyes="on", arm="mic", crouch=0, jaw=0, hatch=0.):
    """arm: mic / reach (braço estendido) / pull (puxando alavanca, braço alto) / push (dois braços à frente). hatch 0..1: mão da Puppet saindo do peito."""
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = crouch
    for s in (-1, 1):  # pernas pesadas, joelhos vermelhos, pés com garras cinza
        lx = 70 + s * 15 + s * step * 6
        SR(d, [70 + s * 15 - 11, 118 + y0, 70 + s * 15 + 11, 148 + y0], BL); SE(d, [70 + s * 15 - 9, 142 + y0, 70 + s * 15 + 9, 156 + y0], RD, 2)
        SR(d, [lx - 11, 152 + y0 // 2, lx + 11, 176], BL); SR(d, [lx - 14, 174, lx + 14, 188], BL)
        for o in (-10, -4, 2, 8): d.ellipse([lx + o - 2, 184, lx + o + 3, 189], fill=GR[2], outline=GR[0])
    SE(d, [cx - 30, 62 + y0, cx + 30, 128 + y0], BL, 4)  # tronco largo
    SE(d, [cx - 19, 72 + y0, cx + 19, 120 + y0], GR, 3)  # barriga cinza
    st = [(cx + 9 * math.cos(-1.5708 + i * 3.1416 / 5) * (1 if i % 2 == 0 else .45), 92 + y0 + 9 * math.sin(-1.5708 + i * 3.1416 / 5) * (1 if i % 2 == 0 else .45)) for i in range(10)]
    d.polygon(st, fill=GO[1], outline=GO[0])
    if hatch > 0:  # abertura do peito + braço listrado da Puppet
        d.rectangle([cx - 2, 100 + y0, cx + 3, 118 + y0], fill="#050507")
        stripe_hand(d, (cx, 112 + y0), (cx + 4 + 22 * hatch, 112 + y0 + 10 * hatch), 5)
    for s in (-1, 1): d.polygon([(cx, 66 + y0), (cx + s * 12, 60 + y0), (cx + s * 12, 72 + y0)], fill=RD[1], outline=RD[0])
    d.ellipse([cx - 3, 63 + y0, cx + 3, 69 + y0], fill=RD[2], outline=RD[0])
    # braços
    A = {"mic": ((-38, 92, -40, 118), (36, 88, 46, 74)), "reach": ((-38, 92, -40, 118), (44, 84, 64, 80)), "pull": ((-38, 92, -40, 118), (40, 70, 46, 40)), "push": ((-36, 86, -50, 92), (36, 86, 50, 92))}[arm]
    for s, (ex, ey, hx, hy) in zip((-1, 1), A):
        sh = (cx + s * 28, 74 + y0); cap(d, sh, (cx + ex, ey + y0), 14, BL); cap(d, (cx + ex, ey + y0), (cx + hx, hy + y0), 13, BL)
        SE(d, [cx + hx - 9, hy + y0 - 8, cx + hx + 9, hy + y0 + 8], BL, 2)
        if arm == "mic" and s == 1: d.rectangle([cx + hx - 2, hy + y0 - 18, cx + hx + 2, hy + y0 - 6], fill=GO[1], outline=GO[0]); SE(d, [cx + hx - 6, hy + y0 - 28, cx + hx + 6, hy + y0 - 16], GR, 2)
    # cabeça
    hx, hy = cx + tilt, 38 + y0
    for s in (-1, 1): SE(d, [hx + s * 22 - 8, hy - 26, hx + s * 22 + 8, hy - 10], BL, 2)
    SE(d, [hx - 27, hy - 24, hx + 27, hy + 22], BL, 4)
    SE(d, [hx - 15, hy, hx + 15, hy + 18 + jaw], GR, 2); d.rectangle([hx - 11, hy + 10, hx + 11, hy + 12 + jaw], fill="#0a0406"); teeth(d, hx - 10, hx + 10, hy + 10, 3, 4); teeth(d, hx - 10, hx + 10, hy + 10 + jaw, 2, 4)
    d.ellipse([hx - 5, hy, hx + 5, hy + 6], fill="#050507")
    for s in (-1, 1): d.ellipse([hx + s * 18 - 5, hy + 2, hx + s * 18 + 5, hy + 10], fill=RD[1])
    eye(d, hx - 10, hy - 8, "#e8a020", eyes, w=6, h=6)
    d.ellipse([hx + 4, hy - 14, hx + 16, hy - 2], fill="#ffffff"); d.chord([hx + 3, hy - 15, hx + 17, hy - 1], 180, 360, fill=BL[2]); d.line([hx + 3, hy - 8, hx + 17, hy - 8], fill=RD[1], width=2)  # pálpebra caída
    if eyes == "glow": d.ellipse([hx + 8, hy - 7, hx + 12, hy - 3], fill="#fff6c0")
    d.line([hx - 16, hy - 17, hx - 5, hy - 15], fill=BL[0], width=2)
    SR(d, [hx - 9, hy - 34, hx + 9, hy - 22], RD); d.rectangle([hx - 13, hy - 23, hx + 13, hy - 20], fill=RD[1], outline=RD[0]); d.line([hx - 9, hy - 26, hx + 9, hy - 26], fill="#2a0408", width=2)
    return finish(L, 31, 30)
WT = ("#5e5868", "#c4bccc", "#f6f0fa")
def coil(d, a, b, w):  # tubo de fios em espiral (anéis)
    cap(d, a, b, w, WT); n = max(2, int(math.dist(a, b) / 7)); ang = math.atan2(b[1] - a[1], b[0] - a[0]) + 1.5708; c, s_ = math.cos(ang) * w / 2, math.sin(ang) * w / 2
    for i in range(1, n): p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n); d.line([p[0] - c, p[1] - s_, p[0] + c, p[1] + s_ + 1], fill=WT[0])
def tendril(d, root, ang, ln, t, seed):
    x, y = root; r = random.Random(seed)
    for i in range(5):
        a = ang + .5 * math.sin(t * 3 + seed + i * .9); nx, ny = x + ln / 5 * math.cos(a), y + ln / 5 * math.sin(a)
        d.line([x, y, nx, ny], fill=WT[1] if i % 2 else WT[0], width=max(1, 3 - i // 2)); x, y = nx, ny
def ennard(step=0, lean=0, tilt=0, eyes="on", arm=0, crouch=0, t=0., spread=0.):
    """arm 0 solto, 1 estendendo os dois braços. spread 0..1: fios das costas/ombros abertos."""
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = crouch; r = random.Random(5)
    for i in range(14):  # fios soltos saindo do corpo (cada um se move sozinho)
        a = -3.1416 + i * 3.1416 / 13 + .15 * math.sin(i); root = (cx + 18 * math.cos(a), 92 + y0 + 22 * math.sin(a))
        tendril(d, root, a, 12 + 26 * spread + r.randint(0, 8), t, i)
    for s in (-1, 1):
        fx = 70 + s * 13 + s * step * 6; coil(d, (70 + s * 11, 122 + y0), (70 + s * 13, 152 + y0), 10); coil(d, (70 + s * 13, 152 + y0), (fx, 180), 9)
        for o in (-8, -3, 2, 7): d.line([fx, 180, fx + o * 1.3, 189], fill=WT[0], width=2)
    for k, (a0, b0) in enumerate(((-16, -10), (-6, -4), (5, 4), (15, 10))): coil(d, (cx + a0, 68 + y0), (cx + b0 + (2 if k % 2 else -2), 96 + y0), 8); coil(d, (cx + b0 + (2 if k % 2 else -2), 96 + y0), (cx + b0 * .7, 124 + y0), 8)  # feixes do tronco
    for y in (76, 88, 100): d.arc([cx - 20, y + y0 - 6, cx + 20, y + y0 + 6], 0, 180, fill=WT[2])
    SE(d, [cx - 7, 82 + y0, cx + 7, 96 + y0], RD, 2); d.line([cx - 3, 89 + y0, cx + 3, 89 + y0], fill=RD[0]); d.line([cx, 86 + y0, cx, 92 + y0], fill=RD[0])  # botão vermelho
    for s in (-1, 1):
        sh = (cx + s * 18, 72 + y0); el = (cx + s * (34 + 10 * arm), 96 + y0 - 14 * arm); ha = (cx + s * (40 + 26 * arm), 122 + y0 - 34 * arm)
        coil(d, sh, el, 8); coil(d, el, ha, 7)
        for o in (-.6, -.2, .2, .6): ang = math.atan2(ha[1] - el[1], ha[0] - el[0]) + o; d.line([ha, (ha[0] + 11 * math.cos(ang), ha[1] + 11 * math.sin(ang))], fill=WT[0], width=2)
    hx, hy = cx + tilt, 40 + y0
    SE(d, [hx - 20, hy - 20, hx + 20, hy + 22], WT, 3)  # máscara branca
    d.pieslice([hx - 20, hy - 20, hx + 20, hy + 22], -70, 40, fill="#7a7480"); d.arc([hx - 20, hy - 20, hx + 20, hy + 22], -70, 40, fill="#3a3640", width=2)  # placa aberta (lado direito)
    eye(d, hx - 8, hy - 2, "#7a5ae0", eyes, w=5, h=5); eye(d, hx + 9, hy - 2, "#7a5ae0", eyes, w=5, h=5); d.line([hx - 13, hy - 9, hx - 4, hy - 7], fill="#202028", width=2)
    d.ellipse([hx - 4, hy + 4, hx + 4, hy + 11], fill=RD[1], outline=RD[0]); d.rectangle([hx - 8, hy + 13, hx + 8, hy + 16], fill="#1a1018"); teeth(d, hx - 7, hx + 7, hy + 13, 2, 3)
    d.polygon([(hx - 12, hy - 16), (hx + 4, hy - 46), (hx + 10, hy - 14)], fill="#e8d040", outline="#6a5a00"); [d.line([hx - 8 + k * 4, hy - 20 - k * 7, hx + 8, hy - 18 - k * 7], fill="#40b060", width=2) for k in range(3)]
    SE(d, [hx, hy - 54, hx + 10, hy - 44], ("#a04000", "#f08020", "#ffc070"), 1)
    return finish(L, 47, 20)
YC = ("#6a4c08", "#c8a020", "#e8d46a"); PK = ("#7a1a50", "#e0509a", "#ffa8d0")
def mimic(step=0, lean=0, tilt=0, eyes="on", arm=0, crouch=0, skate=0., fall=False):
    """Mimic na fantasia de Party Time Chica com patins. skate 0..1 inclinação de patinação; arm 0 solto, 1 braços abertos, 2 agarrando."""
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean + int(8 * skate); y0 = crouch + int(6 * skate)
    for s in (-1, 1):  # pernas (fantasia rasgada mostrando endo) + patins
        fx = 70 + s * 12 + s * step * 8; SR(d, [70 + s * 12 - 9, 120 + y0, 70 + s * 12 + 9, 150 + y0], YC); d.rectangle([fx - 3, 150 + y0, fx + 3, 170], fill=GR[1]); d.line([fx - 2, 152 + y0, fx - 2, 168], fill=GR[2])
        SR(d, [fx - 10, 168, fx + 10, 182], PK); d.rectangle([fx - 10, 181, fx + 12, 183], fill="#2a2a30")
        for o in (-7, 0, 7): d.ellipse([fx + o - 3, 182, fx + o + 3, 189], fill="#ff7ac0", outline="#5a0a30")
    SE(d, [cx - 24, 62 + y0, cx + 24, 126 + y0], YC, 4)
    d.polygon([(cx - 22, 92 + y0), (cx + 22, 92 + y0), (cx + 18, 112 + y0), (cx - 18, 112 + y0)], fill=PK[1], outline=PK[0])  # babador de festa
    for i in range(5): d.rectangle([cx - 15 + i * 7, 98 + y0, cx - 12 + i * 7, 101 + y0], fill=("#40c0f0", "#ffe040", "#ffffff", "#40c0f0", "#ffe040")[i])
    d.polygon([(cx + 6, 72 + y0), (cx + 18, 76 + y0), (cx + 12, 90 + y0)], fill="#16161a"); d.line([cx + 8, 76 + y0, cx + 14, 86 + y0], fill=GR[2])  # rasgo com endo
    for s in (-1, 1):
        sh = (cx + s * 22, 72 + y0); el = (cx + s * (32 + 8 * arm), 94 + y0 - 6 * arm); ha = (cx + s * (36 + 22 * (arm == 1) + 12 * (arm == 2)), 118 + y0 - 30 * (arm == 1) - 16 * (arm == 2))
        cap(d, sh, el, 12, YC); cap(d, el, ha, 5, GR)  # antebraço sem fantasia (endo)
        for o in (-.5, 0, .5): ang = math.atan2(ha[1] - el[1], ha[0] - el[0]) + o; d.line([ha, (ha[0] + 8 * math.cos(ang), ha[1] + 8 * math.sin(ang))], fill=GR[2], width=2)
    for (a, b, w, h) in ((-20, 118, 8, 12), (8, 124, 10, 10), (-14, 66, 7, 8)): d.rectangle([cx + a, b + y0, cx + a + w, b + y0 + h], fill="#16161a"); d.line([cx + a + 2, b + y0 + 2, cx + a + w - 2, b + y0 + h - 2], fill=GR[1])  # rasgos com endo
    hx, hy = cx + tilt, 38 + y0
    SE(d, [hx - 22, hy - 20, hx + 22, hy + 20], YC, 4); d.chord([hx + 6, hy - 18, hx + 24, hy + 4], 270, 90, fill="#16161a"); d.ellipse([hx + 12, hy - 10, hx + 18, hy - 4], outline=GR[2])  # rasgo na cabeça
    d.polygon([(hx - 12, hy + 4), (hx + 12, hy + 4), (hx + 8, hy + 16), (hx - 8, hy + 16)], fill="#f08a20", outline="#7a3a00"); d.line([hx - 10, hy + 10, hx + 10, hy + 10], fill="#7a3a00")  # bico
    for s in (-1, 1):  # olhos: buracos escuros com pupilas brancas do Mimic
        d.ellipse([hx + s * 10 - 7, hy - 12, hx + s * 10 + 7, hy + 2], fill="#08080a")
        if eyes != "off": d.ellipse([hx + s * 10 - 2, hy - 7, hx + s * 10 + 2, hy - 3], fill="#ffffff")
    for k in range(3): d.line([hx - 4 + k * 4, hy - 20, hx - 6 + k * 6, hy - 30], fill=YC[1], width=2)
    d.polygon([(hx + 4, hy - 18), (hx + 16, hy - 44), (hx + 22, hy - 14)], fill=PK[1], outline=PK[0]); d.ellipse([hx + 13, hy - 50, hx + 20, hy - 43], fill="#ffe040")
    im = finish(L, 53, 140)
    return im.rotate(-80, center=(70, 150)) if fall else im
if __name__ == "__main__":
    S = [spring(), spring(arm=1, step=1, eyes="glow"), lefty(), lefty(arm="reach", hatch=1., eyes="glow", tilt=4), lefty(arm="pull"),
         ennard(), ennard(arm=1, spread=1., t=1.), mimic(), mimic(skate=1., arm=1, step=1), mimic(arm=2, fall=True)]
    sh = Image.new("RGBA", (140 * len(S), 210), "#1a1620")
    for i, s in enumerate(S): sh.alpha_composite(s, (i * 140, 6))
    sh.resize((sh.width * 2, sh.height * 2), Image.NEAREST).save("folha.png"); print("ok")
