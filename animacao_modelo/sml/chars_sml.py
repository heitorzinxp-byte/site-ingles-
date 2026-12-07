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
WT = ("#5e5868", "#c8c0cc", "#f6f0fa")
def coil(d, a, b, w, ph=0.):  # tubo em espiral: voltas que alternam claro/escuro
    L_ = math.dist(a, b); n = max(3, int(L_ / 3)); ang = math.atan2(b[1] - a[1], b[0] - a[0]); px, py = -math.sin(ang), math.cos(ang)
    for i in range(n + 1):
        k = i / n; x, y = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k; o = .35 * math.sin(i * 2.1 + ph)
        d.line([x - px * w / 2 + o, y - py * w / 2, x + px * w / 2 + o, y + py * w / 2], fill=WT[0], width=3); d.line([x - px * (w / 2 - 1), y - py * (w / 2 - 1), x + px * (w / 2 - 1), y + py * (w / 2 - 1)], fill=WT[2] if i % 2 else WT[1], width=2)
def curl(d, x, y, a, ln, t, seed, w=2):  # fio que termina enrolado
    for i in range(7):
        a += (.35 + .25 * math.sin(t * 3 + seed)) * (1 if seed % 2 else -1) * (i > 3); nx, ny = x + ln / 7 * math.cos(a), y + ln / 7 * math.sin(a)
        d.line([x, y, nx, ny], fill=WT[0], width=w + 1); d.line([x, y, nx, ny], fill=WT[1] if i % 2 else WT[2], width=w); x, y = nx, ny
def ennard(step=0, lean=0, tilt=0, eyes="on", arm=0, crouch=0, t=0., spread=0.):
    """Emaranhado de fios dos Funtime. arm 0 solto, 1 estendendo os braços. spread 0..1: fios abertos."""
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = crouch; r = random.Random(5)
    for i in range(22):  # fios soltos por todo o corpo
        a = r.uniform(0, 6.283); rx, ry = cx + r.uniform(-18, 18), r.uniform(70, 150) + y0
        curl(d, rx, ry, a, 8 + 22 * spread + r.randint(0, 6), t, i, 1 + (i % 3 == 0))
    for s in (-1, 1):  # pernas: espirais grossas + pés com garras
        fx = 70 + s * 13 + s * step * 6; coil(d, (70 + s * 10, 124 + y0), (70 + s * 13, 154 + y0), 12, s); coil(d, (70 + s * 13, 154 + y0), (fx, 180), 10, s + 1)
        d.ellipse([70 + s * 13 - 4, 150 + y0, 70 + s * 13 + 4, 158 + y0], fill="#8a8494", outline="#2a2630")
        for o in (-9, -4, 1, 6): d.line([fx, 180, fx + o * 1.2, 189], fill="#3a3640", width=3); d.line([fx + o * 1.2, 189, fx + o * 1.2 + 2, 190], fill=WT[1])
    for k in range(5): coil(d, (cx - 12 + k * 6, 104 + y0), (cx - 10 + k * 5, 126 + y0), 6, k)  # cintura de feixes
    for side in (-1, 1):  # peito: leque de costelas em espiral saindo do botão
        for k in range(6): a = -1.2 + k * .42; coil(d, (cx + side * 3, 86 + y0), (cx + side * (8 + 16 * math.cos(a)), 86 + y0 + 22 * math.sin(a)), 6, k)
    SE(d, [cx - 7, 80 + y0, cx + 7, 94 + y0], RD, 2); d.line([cx - 3, 87 + y0, cx + 3, 87 + y0], fill=RD[0]); d.line([cx, 84 + y0, cx, 90 + y0], fill=RD[0])
    d.ellipse([cx + 4, 108 + y0, cx + 10, 114 + y0], fill="#8a8494", outline="#2a2630"); d.point((cx + 7, 111 + y0), fill="#7a5ae0")  # olho extra no corpo
    for s in (-1, 1):  # braços: ombro esférico + espirais + mãos de garras finas
        sh = (cx + s * 20, 70 + y0); el = (cx + s * (34 + 10 * arm), 96 + y0 - 14 * arm); ha = (cx + s * (40 + 26 * arm), 122 + y0 - 34 * arm)
        SE(d, [sh[0] - 6, sh[1] - 6, sh[0] + 6, sh[1] + 6], WT, 2); coil(d, sh, el, 8, s); coil(d, el, ha, 7, s + 2)
        for o in (-.7, -.25, .25, .7): ang = math.atan2(ha[1] - el[1], ha[0] - el[0]) + o; curl(d, ha[0], ha[1], ang, 12, t, int(o * 10) + 3, 1)
    hx, hy = cx + tilt, 40 + y0
    coil(d, (hx, hy + 18), (cx, 72 + y0), 6)
    SE(d, [hx - 20, hy - 20, hx + 20, hy + 22], WT, 3)  # máscara branca
    d.pieslice([hx - 20, hy - 22, hx + 24, hy + 22], -80, 50, fill="#6a6470"); d.arc([hx - 20, hy - 22, hx + 24, hy + 22], -80, 50, fill="#2a2630", width=2)  # placa aberta: endo
    d.ellipse([hx + 6, hy - 8, hx + 16, hy + 2], fill="#2a2630"); d.ellipse([hx + 9, hy - 5, hx + 13, hy - 1], fill="#9a7aff")
    eye(d, hx - 8, hy - 2, "#7a5ae0", eyes, w=5, h=5); d.line([hx - 13, hy - 9, hx - 4, hy - 7], fill="#202028", width=2)
    d.ellipse([hx - 5, hy + 3, hx + 3, hy + 11], fill=RD[1], outline=RD[0]); d.rectangle([hx - 9, hy + 13, hx + 5, hy + 16], fill="#1a1018"); teeth(d, hx - 8, hx + 4, hy + 13, 2, 3)
    d.polygon([(hx - 14, hy - 16), (hx - 2, hy - 34), (hx + 6, hy - 15)], fill="#e8d040", outline="#6a5a00"); [d.line([hx - 11 + k * 3, hy - 20 - k * 4, hx + 4 - k, hy - 18 - k * 4], fill="#40b060", width=2) for k in range(3)]
    SE(d, [hx - 7, hy - 40, hx + 3, hy - 31], ("#a04000", "#f08020", "#ffc070"), 1)
    return finish(L, 47, 20)
PK = ("#7a1a50", "#e0509a", "#ffa8d0")
MR = ("#1a120e", "#3a2a22", "#6a4a3a"); RU = "#8a3a20"
def mimic(step=0, lean=0, tilt=0, eyes="on", arm=0, crouch=0, fall=False):
    """Mimic sem fantasia: endoesqueleto alto, enferrujado, olhos-óculos laranja, pano na cabeça, garras. arm 0 solto, 1 garras à frente, 2 agarrando."""
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = crouch; r = random.Random(9)
    for s in (-1, 1):
        kx = 70 + s * 14 + s * step * 4; fx = 70 + s * 12 + s * step * 9
        cap(d, (70 + s * 9, 116 + y0), (kx, 146 + y0), 9, MR); SE(d, [kx - 7, 140 + y0, kx + 7, 154 + y0], MR, 2); cap(d, (kx, 150 + y0), (fx, 178), 7, MR)
        for k in range(4): y_ = 156 + k * 5 + y0 // 2; d.line([fx - 6, y_, fx + 6, y_ + 1], fill="#5a2a1a"); d.line([fx + 6, y_, fx + 10, y_ - 1], fill=MR[2], width=2)  # fios enrolados + parafusos
        d.polygon([(fx - 9, 189), (fx - 7, 177), (fx + 8, 177), (fx + 12, 189)], fill=MR[1], outline=MR[0])
    for x_ in (-6, 0, 6): d.line([cx + x_, 96 + y0, cx + x_ * .6, 116 + y0], fill=MR[1], width=3)  # coluna/hastes
    d.polygon([(cx - 14, 112 + y0), (cx + 14, 112 + y0), (cx + 10, 122 + y0), (cx - 10, 122 + y0)], fill=MR[1], outline=MR[0])
    d.polygon([(cx - 24, 62 + y0), (cx + 24, 62 + y0), (cx + 20, 90 + y0), (cx - 20, 90 + y0)], fill=MR[1], outline=MR[0])  # peito em caixa
    d.rectangle([cx - 14, 70 + y0, cx + 14, 86 + y0], fill="#3a1a12"); [d.line([cx - 10 + k * 5, 72 + y0, cx - 9 + k * 5, 84 + y0], fill=("#c86a4a", "#8a8a8a", "#d8c0a0")[k % 3]) for k in range(5)]
    for p in ((-20, 66), (18, 66), (-16, 86), (14, 86)): d.point((cx + p[0], p[1] + y0), fill=MR[2])
    for _ in range(30): d.point((cx + r.randint(-22, 22), r.randint(62, 90) + y0), fill=RU)
    for s in (-1, 1):
        sh = (cx + s * 24, 66 + y0); el = (cx + s * (34 + 8 * arm), 94 + y0 - 8 * arm); ha = (cx + s * (40 + 24 * (arm == 1) + 10 * (arm == 2)), 122 + y0 - 26 * (arm == 1) - 14 * (arm == 2))
        SE(d, [sh[0] - 7, sh[1] - 6, sh[0] + 7, sh[1] + 6], MR, 2); cap(d, sh, el, 8, MR); cap(d, el, ha, 7, MR)
        for o in (-.6, -.2, .2, .6): ang = math.atan2(ha[1] - el[1], ha[0] - el[0]) + o; e = (ha[0] + 12 * math.cos(ang), ha[1] + 12 * math.sin(ang)); d.line([ha, e], fill=MR[0], width=3); d.line([ha, e], fill=MR[2])
    hx, hy = cx + tilt, 36 + y0
    d.line([cx, 62 + y0, hx, hy + 14], fill=MR[1], width=4)
    SE(d, [hx - 13, hy - 18, hx + 13, hy + 16], MR, 3); d.rectangle([hx - 9, hy + 6, hx + 9, hy + 14], fill="#0a0604"); teeth(d, hx - 8, hx + 8, hy + 6, 2, 3, "#c8b090"); teeth(d, hx - 8, hx + 8, hy + 12, 2, 3, "#c8b090")
    d.rectangle([hx - 14, hy - 6, hx + 14, hy + 1], fill=MR[0])
    for s in (-1, 1):  # olhos-óculos que brilham
        d.ellipse([hx + s * 7 - 6, hy - 9, hx + s * 7 + 6, hy + 3], fill="#2a1a12", outline=MR[2])
        if eyes != "off": d.ellipse([hx + s * 7 - 4, hy - 7, hx + s * 7 + 4, hy + 1], fill="#ff5a20"); d.ellipse([hx + s * 7 - 2, hy - 5, hx + s * 7 + 1, hy - 2], fill="#ffd0a0")
    d.polygon([(hx - 12, hy - 18), (hx + 10, hy - 22), (hx + 18, hy - 6), (hx + 20, hy + 14), (hx + 14, hy + 10), (hx + 12, hy - 10)], fill="#2e2a24", outline="#0e0a08")  # pano rasgado na cabeça
    for k in range(3): d.arc([hx - 16 + k * 4, hy - 24, hx - 4 + k * 4, hy - 12], 180, 330, fill=MR[2])  # fios no topo
    im = finish(L, 59, 60)
    return im.rotate(-80, center=(70, 150)) if fall else im
from chars5 import toy
def mimic_suit(who="chica", skates=None, step=0, lean=0, arm=0, crouch=0, tilt=0, eyes="on"):
    """Mimic dentro de uma fantasia do catálogo: olhos viram buracos com o brilho laranja do Mimic, garras de endo nas mãos."""
    L = toy(who, step=step, lean=lean, arm=arm, crouch=crouch, tilt=tilt, mic=False); d = ImageDraw.Draw(L); hx, hy = 70 + lean + tilt, 44 + crouch
    for s in (-1, 1):
        d.ellipse([hx + s * 10 - 8, hy - 15, hx + s * 10 + 8, hy + 1], fill="#0a0608")
        if eyes != "off": d.ellipse([hx + s * 10 - 3, hy - 10, hx + s * 10 + 3, hy - 4], fill="#ff5a20"); d.point((hx + s * 10 - 1, hy - 8), fill="#ffd0a0")
    if skates if skates is not None else who == "chica":
        for s in (-1, 1):
            fx = 70 + s * 15 + s * step * 6; SR(d, [fx - 11, 176, fx + 11, 186], PK); d.rectangle([fx - 11, 185, fx + 12, 187], fill="#2a2a30")
            for o in (-7, 0, 7): d.ellipse([fx + o - 3, 186, fx + o + 3, 192], fill="#ff7ac0", outline="#5a0a30")
    return L
if __name__ == "__main__":
    S = [spring(), spring(arm=1, step=1, eyes="glow"), lefty(), lefty(arm="reach", hatch=1., eyes="glow", tilt=4), lefty(arm="pull"),
         ennard(), ennard(arm=1, spread=1., t=1.), mimic(), mimic(arm=1, step=1), mimic_suit("chica"), mimic_suit("chica", arm=3, step=1), mimic_suit("freddy"), mimic_suit("bonnie")]
    sh = Image.new("RGBA", (140 * len(S), 210), "#1a1620")
    for i, s in enumerate(S): sh.alpha_composite(s, (i * 140, 6))
    sh.resize((sh.width * 2, sh.height * 2), Image.NEAREST).save("folha.png"); print("ok")
