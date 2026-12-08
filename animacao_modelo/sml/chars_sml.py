"""Springtrap & Mimic vs Lefty (Puppet) & Ennard — Etapa 1: sprites 140x200, pés em (70,188)."""
import os, sys, math, random
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..", p) for p in ("fvf", "tvw", "sbj")]
from chars import SE, SR, finish
from chars5 import cap, eye, teeth, BK, joint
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
# rampas por material (escuro/contorno, base, claro, brilho) — regras de pixel art do skill
LV = ("#2a2236", "#7a7094", "#b8b0d0", "#f2eeff"); WT = LV
def coil(d, a, b, w, ph=0.):  # tubo em espiral: anéis com contorno, base/claro alternados e brilho no lado da luz
    L_ = math.dist(a, b); n = max(3, int(L_ / 2.6)); ang = math.atan2(b[1] - a[1], b[0] - a[0]); px, py = -math.sin(ang), math.cos(ang)
    d.line([a, b], fill=LV[0], width=w + 2)
    for i in range(n + 1):
        k = i / n; x, y = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
        d.line([x - px * w / 2, y - py * w / 2, x + px * w / 2, y + py * w / 2], fill=LV[2] if i % 2 else LV[1], width=2)
        if i % 2: d.point((round(x - px * w / 4), round(y - py * w / 4)), fill=LV[3])
def curl(d, x, y, a, ln, t, seed, w=2):  # fio solto que termina enrolado
    for i in range(7):
        a += (.35 + .25 * math.sin(t * 3 + seed)) * (1 if seed % 2 else -1) * (i > 3); nx, ny = x + ln / 7 * math.cos(a), y + ln / 7 * math.sin(a)
        d.line([x, y, nx, ny], fill=LV[0], width=w + 2); d.line([x, y, nx, ny], fill=LV[2] if i % 2 else LV[1], width=w); x, y = nx, ny
def xeye(d, x, y, iris):  # olho extra no corpo
    d.ellipse([x - 4, y - 4, x + 4, y + 4], fill="#f4f0f0", outline=LV[0]); d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=iris); d.point((x, y), fill="#000")
def chook(d, c, r, a0, t):  # mão em "C" feita de espiral, com fios nas pontas
    pts = [(c[0] + r * math.cos(a0 + k * .35), c[1] + r * math.sin(a0 + k * .35)) for k in range(9)]
    for p, q in zip(pts, pts[1:]): coil(d, p, q, 6)
    for e in (pts[0], pts[-1]):
        for o in (-.5, 0, .5): d.line([e, (e[0] + 5 * math.cos(a0 + 1.6 + o), e[1] + 5 * math.sin(a0 + 1.6 + o))], fill=LV[2])
def ennard(step=0, lean=0, tilt=0, eyes="on", arm=0, crouch=0, t=0., spread=0.):
    """Ennard (ref.): emaranhado de tubos espirais lilás, leque de costelas, olhos extras, mãos em C. arm 1 estende; spread abre os fios."""
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = crouch; r = random.Random(5)
    for i in range(8 + int(10 * spread)):  # fios soltos dos ombros/costas
        a = r.uniform(-3.0, -.1); rx, ry = cx + r.uniform(-22, 22), r.uniform(64, 80) + y0; curl(d, rx, ry, a, 10 + 24 * spread + r.randint(0, 8), t, i, 1)
    for s in (-1, 1):  # pernas
        hx_ = 70 + s * 11; kx = 70 + s * 13 + s * step * 3; fx = 70 + s * 13 + s * step * 7
        for o in (-4, 0, 4): coil(d, (hx_ + o, 124 + y0), (kx + o * .6, 152 + y0), 3, o)
        if s < 0:  # canela = mola solta
            for k in range(8): y_ = 154 + k * 3 + y0 // 2; d.ellipse([fx - 6, y_ - 2, fx + 6, y_ + 2], outline=LV[0]); d.arc([fx - 6, y_ - 2, fx + 6, y_ + 2], 0, 180, fill=LV[2], width=2)
        else:
            for o in (-3, 1, 4): coil(d, (kx + o, 154 + y0), (fx + o, 178), 4, o)
            xeye(d, fx + 1, 164, "#40c060")
        for o in (-9, -4, 1, 6): coil(d, (fx, 180), (fx + o * 1.3, 189), 4)  # pés de tubos
    for k in range(5): coil(d, (cx - 18 + k * 2, 108 + y0 + k * 3), (cx + 18 - k * 2, 108 + y0 + k * 3), 3, k)  # cintura de voltas
    SE(d, [cx - 15, 88 + y0, cx + 15, 114 + y0], LV, 3)  # barriga preenchida: feixe trançado
    for k in range(6): coil(d, (cx - 14 + k * 6, 88 + y0), (cx + 13 - k * 5, 112 + y0), 4, k)
    xeye(d, cx + 6, 100 + y0, "#d04a9a")  # olho na barriga
    for s in (-1, 1):  # leque de costelas
        for k in range(6): a = -1.1 + k * .36; coil(d, (cx + s * 2, 74 + y0), (cx + s * (6 + 18 * math.cos(a)), 76 + y0 + 18 * math.sin(a)), 4, k)
    SE(d, [cx - 7, 72 + y0, cx + 7, 86 + y0], RD, 2); [d.point((cx + p, 78 + y0 + q), fill=RD[0]) for p in (-2, 2) for q in (0, 3)]  # botão vermelho com furos
    for s in (-1, 1):
        sh = (cx + s * 22, 68 + y0); el = (cx + s * (32 + 10 * arm), 92 + y0 - 14 * arm); ha = (cx + s * (38 + 24 * arm), 116 + y0 - 32 * arm)
        SE(d, [sh[0] - 6, sh[1] - 6, sh[0] + 6, sh[1] + 6], LV[1:], 2)
        for o in (-2, 2): coil(d, (sh[0] + o, sh[1]), (el[0] + o, el[1]), 5); coil(d, (el[0] + o, el[1]), (ha[0] + o, ha[1]), 5)
        if s < 0: xeye(d, int(sh[0] - 4), int(sh[1] + 10), "#e08a2a")
        chook(d, (ha[0] + s * 4, ha[1] + 8), 8, (-2.6 if s < 0 else -.4) + (1.2 if arm else 0) * s, t)
    hx, hy = cx + tilt, 38 + y0
    coil(d, (hx, hy + 18), (cx, 68 + y0), 6)
    for s_ in (-1, 1): SE(d, [hx + s_ * 21 - 4, hy - 4, hx + s_ * 21 + 4, hy + 5], ("#8a8a90", "#e8e8ec", "#ffffff"), 1)  # "orelhas"
    SE(d, [hx - 20, hy - 20, hx + 20, hy + 22], ("#8a8890", "#ecebf2", "#ffffff"), 3); d.line([hx, hy - 20, hx, hy + 21], fill="#a8a6b0")  # máscara com emenda
    for s_ in (-1, 1): d.arc([hx + s_ * 9 - 8, hy - 16, hx + s_ * 9 + 8, hy - 6], 200, 340, fill="#d02020", width=2)  # sobrancelhas vermelhas
    d.ellipse([hx - 16, hy - 9, hx - 2, hy + 3], fill="#2a2830"); d.chord([hx - 16, hy - 9, hx - 2, hy + 3], 180, 360, fill="#d8d6e0"); d.ellipse([hx - 11, hy - 3, hx - 7, hy + 1], fill="#5a6aa0" if eyes != "off" else "#2a2830")  # olho piscando
    d.ellipse([hx + 2, hy - 9, hx + 16, hy + 3], fill="#2a2830"); d.ellipse([hx + 4, hy - 7, hx + 14, hy + 1], fill="#8a96b8" if eyes != "off" else "#2a2830"); d.ellipse([hx + 7, hy - 4, hx + 11, hy - 1], fill="#101018"); d.point((hx + 6, hy - 6), fill="#fff")
    SE(d, [hx - 4, hy + 2, hx + 4, hy + 10], RD, 2)  # nariz
    d.chord([hx - 14, hy + 6, hx + 14, hy + 21], 0, 180, fill="#141018"); [d.line([hx - 11 + k * 3, hy + 13, hx - 11 + k * 3, hy + 17], fill="#c8c6d0") for k in range(8)]  # sorriso
    d.polygon([(hx - 10, hy - 16), (hx + 1, hy - 38), (hx + 10, hy - 17)], fill="#e8d040", outline="#6a5a00"); d.line([hx - 8, hy - 18, hx + 9, hy - 19], fill="#e05a20", width=2); [d.line([hx - 6 + k * 2, hy - 23 - k * 5, hx + 7 - k * 2, hy - 23 - k * 5], fill="#40b060", width=2) for k in range(2)]
    SE(d, [hx - 4, hy - 46, hx + 6, hy - 36], ("#a04000", "#f07020", "#ffb060"), 1)
    return finish(L, 47, 10)
PK = ("#7a1a50", "#e0509a", "#ffa8d0")
MB = ("#06060a", "#1c1c24", "#3a3a46", "#9a9aac"); CR = ("#5a5040", "#c8b898", "#ece0c4")
def gear(d, x, y, r):  # junta de ombro com dentes
    for k in range(8): a = k * .785; d.line([x, y, x + (r + 2) * math.cos(a), y + (r + 2) * math.sin(a)], fill=MB[3], width=2)
    d.ellipse([x - r, y - r, x + r, y + r], fill=MB[1], outline=MB[0]); d.point((x - 1, y - 1), fill=MB[3])
def ribbed(d, a, b, w):  # segmento sanfonado (preto com anéis)
    cap(d, a, b, w, MB[:3]); n = int(math.dist(a, b) / 3); ang = math.atan2(b[1] - a[1], b[0] - a[0]); px, py = -math.sin(ang) * w / 2, math.cos(ang) * w / 2
    for i in range(1, n): x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n; d.line([x - px, y - py, x + px, y + py], fill=MB[0])
def mimic(step=0, lean=0, tilt=0, eyes="on", arm=0, crouch=0, fall=False):
    """Mimic (ref. Security Breach): endo fino preto/cromado, olhos amarelos enormes, sorriso de dentes, barra dos ombros com engrenagens,
    caixa azul-petróleo no peito, fios coloridos, partes sanfonadas, mão laranja. arm 0 solto, 1 garras à frente, 2 agarrando."""
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = crouch
    for s_ in (-1, 1):  # pernas
        hp = (cx + s_ * 14, 112 + y0); kx = 70 + s_ * 18 + s_ * step * 3; fx = 70 + s_ * 18 + s_ * step * 8; kn = (kx, 146 + y0)
        if s_ < 0: cap(d, hp, kn, 9, MB[:3]); d.line([hp[0] + 2, hp[1] + 4, kn[0] + 3, kn[1] - 4], fill="#e0b020"); d.arc([hp[0] - 12, hp[1] + 4, hp[0] + 2, kn[1] - 6], 90, 270, fill="#a03030")
        else: ribbed(d, hp, kn, 9)
        d.ellipse([kx - 5, 142 + y0, kx + 5, 152 + y0], fill=MB[2], outline=MB[0])
        if s_ < 0: ribbed(d, (kx, 150 + y0), (fx, 178), 7)
        else: d.rectangle([fx - 5, 152 + y0, fx + 4, 176], fill=CR[1], outline=CR[0]); d.line([fx - 1, 154 + y0, fx, 174], fill="#3060c0"); d.line([fx + 2, 154 + y0, fx + 1, 174], fill="#e0b020")
        d.rectangle([fx - 6, 176, fx + 6, 182], fill=MB[1], outline=MB[0])
        for o in (-6, -2, 2, 6): d.line([fx + o, 182, fx + o * 1.3, 189], fill=MB[2], width=2); d.point((round(fx + o * 1.3), 189), fill=MB[3])
    d.line([cx - 16, 112 + y0, cx + 16, 112 + y0], fill=MB[2], width=3); [d.ellipse([cx + s_ * 16 - 3, 109 + y0, cx + s_ * 16 + 3, 115 + y0], fill=MB[1], outline=MB[3]) for s_ in (-1, 1)]  # barra do quadril
    d.polygon([(cx - 8, 98 + y0), (cx + 8, 98 + y0), (cx, 110 + y0)], outline=MB[3]); d.line([cx - 8, 98 + y0, cx + 8, 98 + y0], fill=MB[2], width=2)  # quadril triangular
    for k in range(4): d.ellipse([cx - 3, 76 + k * 6 + y0, cx + 3, 81 + k * 6 + y0], fill=MB[1], outline=MB[0]); d.point((cx - 1, 77 + k * 6 + y0), fill=MB[3])  # coluna em vértebras
    for col, o in (("#e0b020", 0), ("#3060c0", 3), ("#a03030", 6)): d.arc([cx - 22 + o, 56 + y0 + o, cx + 18 - o, 82 + y0 - o], 20, 200, fill=col)  # fios coloridos
    d.rectangle([cx - 9, 62 + y0, cx + 9, 76 + y0], fill="#1e4a52", outline="#0a1a1e"); d.line([cx - 7, 64 + y0, cx + 7, 64 + y0], fill="#3a7a84")  # caixa do peito
    d.line([cx - 26, 54 + y0, cx + 24, 58 + y0], fill=MB[2], width=4); d.line([cx - 26, 53 + y0, cx + 24, 57 + y0], fill=MB[3])  # barra dos ombros
    d.line([cx, 46 + y0, cx, 62 + y0], fill=MB[2], width=3)
    poses = {0: (((-34, 80), (-40, 108)), ((32, 82), (36, 112))), 1: (((-38, 76), (-56, 86)), ((38, 78), (56, 88))), 2: (((-34, 86), (-44, 104)), ((34, 86), (44, 104)))}[arm]
    for s_, (el, ha) in zip((-1, 1), poses):
        sh = (cx + s_ * 26, 55 + y0 + (s_ > 0) * 3); el = (cx + el[0], el[1] + y0); ha = (cx + ha[0], ha[1] + y0)
        gear(d, *sh, 5); ribbed(d, sh, el, 8) if s_ < 0 else ribbed(d, sh, el, 8); d.ellipse([el[0] - 4, el[1] - 4, el[0] + 4, el[1] + 4], fill=MB[1], outline=MB[3])
        cap(d, el, ha, 6, ("#2a2a34", "#6e6e7c", "#b4b4c4"))
        if s_ < 0: d.line([sh[0] + 3, sh[1] + 2, el[0] + 3, el[1]], fill="#e0b020")
        ang = math.atan2(ha[1] - el[1], ha[0] - el[0]); col = ("#5a5a68", "#c8c8d8")
        for o in (-.6, -.2, .2, .6): m = (ha[0] + 7 * math.cos(ang + o), ha[1] + 7 * math.sin(ang + o)); e = (m[0] + 6 * math.cos(ang + o * .3 + .6 * s_), m[1] + 6 * math.sin(ang + o * .3 + .6 * s_)); d.line([ha, m, e], fill=col[0], width=2); d.point((round(e[0]), round(e[1])), fill=col[1])
    hx, hy = cx + 6 + tilt, 30 + y0  # cabeça: crânio em grade + olhos amarelos enormes + sorriso
    d.rounded_rectangle([hx - 14, hy - 20, hx + 14, hy + 14], 6, fill=MB[1], outline=MB[0]); [d.line([hx + o, hy - 20, hx + o, hy - 8], fill=MB[3]) for o in (-6, 0, 6)]; d.line([hx - 12, hy - 14, hx + 12, hy - 14], fill=MB[2])
    for s_ in (-1, 1):
        ex = hx + s_ * 9; d.ellipse([ex - 9, hy - 9, ex + 9, hy + 7], fill="#f0ece0", outline=MB[0])
        if eyes != "off": d.ellipse([ex - 7, hy - 8, ex + 7, hy + 6], fill="#e8b418", outline="#8a5a00"); d.ellipse([ex - 4, hy - 5, ex + 4, hy + 3], outline="#8a5a00"); d.ellipse([ex - 1, hy - 2, ex + 1, hy], fill="#2a1a00"); d.point((ex - 4, hy - 5), fill="#fff8c0")
    d.rectangle([hx - 12, hy + 7, hx + 12, hy + 16], fill="#0a0a0e"); teeth(d, hx - 11, hx + 11, hy + 8, 3, 3, "#f0ece0"); teeth(d, hx - 11, hx + 11, hy + 13, 3, 3, "#f0ece0")
    im = finish(L, 59, 25)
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
         ennard(), ennard(arm=1, spread=1., t=1.), mimic(), mimic(arm=1, step=1), mimic(arm=2, crouch=6), mimic_suit("chica"), mimic_suit("chica", arm=3, step=1), mimic_suit("freddy"), mimic_suit("bonnie")]
    sh = Image.new("RGBA", (140 * len(S), 210), "#1a1620")
    for i, s in enumerate(S): sh.alpha_composite(s, (i * 140, 6))
    sh.resize((sh.width * 2, sh.height * 2), Image.NEAREST).save("folha.png"); print("ok")
