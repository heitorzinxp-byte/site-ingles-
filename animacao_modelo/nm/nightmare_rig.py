# Rig do Nightmare (pixel art) baseado na folha de referência do usuário.
# Componentes animáveis: cabeça (rolagem/deslocamento), olhos+expressão, mandíbula inferior, tronco (inclinação),
# braços (ombro/cotovelo), mãos com garras, pernas (quadril/joelho por IK), pés. Canvas 200x260, pés em (100,250).
import math
from PIL import Image, ImageDraw
OUT, BK, B1, B2, B3 = "#040208", "#120a18", "#1e1226", "#2e1e3a", "#4a3260"
RIM, RED, GUM, TEETH, TSH = "#7a1838", "#ff2a2a", "#6a0c1c", "#ece6f0", "#9a90a8"
MET, MET2, HAT, HAT2, HAT3, CLAW, CLAWT = "#3e3450", "#6a6080", "#9ac010", "#5a7408", "#e0ff40", "#2a2438", "#3a6aff"
def V(a): r = math.radians(a); return math.sin(r), math.cos(r)
def seg(d, p, q, w, fill=B1, hi=B3, rim=None):
    d.line([p, q], fill=OUT, width=w + 3); d.line([p, q], fill=fill, width=w)
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
    o = w * .28; d.line([(p[0] + nx * o, p[1] + ny * o), (q[0] + nx * o, q[1] + ny * o)], fill=hi, width=max(1, w // 5))
    if rim: d.line([(p[0] - nx * o, p[1] - ny * o), (q[0] - nx * o, q[1] - ny * o)], fill=rim, width=max(1, w // 6))
    for t in (.3, .6):  # placas segmentadas
        c = (p[0] + dx * t, p[1] + dy * t); d.line([(c[0] - nx * w / 2.2, c[1] - ny * w / 2.2), (c[0] + nx * w / 2.2, c[1] + ny * w / 2.2)], fill=OUT)
def joint(d, p, r=4):
    d.ellipse([p[0] - r - 1, p[1] - r - 1, p[0] + r + 1, p[1] + r + 1], fill=OUT); d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=MET)
    d.point((p[0] - 1, p[1] - 1), fill=MET2)
def claws(d, h, ang, spread=1.0, s=1):
    for k in (-1.5, -.5, .5, 1.5):
        a = ang + k * 15 * spread; ux, uy = V(a); bx, by = h[0] + ux * 4, h[1] + uy * 4
        c = math.radians(a + s * 25 * (1 if k > 0 else .6)); tip = (bx + ux * 21 + math.sin(c) * 6, by + uy * 21 + math.cos(c) * 6)
        nx, ny = -uy, ux
        d.polygon([(bx - nx * 3.5, by - ny * 3.5), (bx + nx * 3.5, by + ny * 3.5), tip], fill=CLAW, outline=OUT)
        d.line([((bx + 2 * tip[0]) / 3, (by + 2 * tip[1]) / 3), tip], fill=CLAWT, width=2)
    d.ellipse([h[0] - 10, h[1] - 10, h[0] + 10, h[1] + 10], fill=OUT); d.ellipse([h[0] - 9, h[1] - 9, h[0] + 9, h[1] + 9], fill=B1); d.point((h[0] - 2, h[1] - 3), fill=B3)
def leg(d, hip, foot, out):
    L1 = L2 = 42; dx, dy = foot[0] - hip[0], foot[1] - hip[1]; D = min(math.hypot(dx, dy), L1 + L2 - .1)
    a = math.atan2(dy, dx); b = math.acos(max(-1, min(1, (L1 * L1 + D * D - L2 * L2) / (2 * L1 * D))))
    k = (hip[0] + L1 * math.cos(a - out * b), hip[1] + L1 * math.sin(a - out * b))
    seg(d, hip, k, 21, rim=RIM); seg(d, k, foot, 18); joint(d, k, 6)
    fx, fy = foot; d.ellipse([fx - 19, fy - 8, fx + 19, fy + 8], fill=OUT); d.ellipse([fx - 18, fy - 7, fx + 18, fy + 7], fill=B1); d.arc([fx - 14, fy - 6, fx + 10, fy + 2], 190, 330, fill=B3)
    for t in (-12, -4, 4, 12): d.ellipse([fx + t - 4, fy + 1, fx + t + 4, fy + 8], fill=B2, outline=OUT)
    joint(d, (fx, fy - 4), 3)
def ear(d, base, tip):
    d.line([base, tip], fill=OUT, width=4); d.line([base, tip], fill=MET, width=2)
    x, y = tip; d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=OUT); d.ellipse([x - 8, y - 8, x + 8, y + 8], outline=MET2, width=2)
    for k in range(-6, 7, 3): d.line([x + k, y - 7, x + k, y + 7], fill=MET)
def head(d, hx, hy, roll, jaw, mood, look):
    ear(d, (hx - 20 + roll, hy - 24), (hx - 33 + roll, hy - 38)); ear(d, (hx + 20 + roll, hy - 24), (hx + 33 + roll, hy - 38))
    # crânio
    d.ellipse([hx - 34 + roll * .5, hy - 34, hx + 34 + roll * .5, hy + 14], fill=OUT); d.ellipse([hx - 33 + roll * .5, hy - 33, hx + 33 + roll * .5, hy + 13], fill=B1); d.ellipse([hx - 26, hy - 30, hx + 8, hy - 10], fill=B2)
    d.arc([hx - 24, hy - 28, hx + 18, hy + 2], 200, 300, fill=B3, width=2); d.line([hx + 10, hy - 30, hx + 14, hy - 20, hx + 20, hy - 18], fill=RIM)
    d.line([hx - 18, hy - 22, hx - 12, hy - 16], fill=OUT)  # rachaduras
    # chapéu (verde-amarelado, pequeno, inclinado)
    cx = hx + 6 + roll; d.rectangle([cx - 11, hy - 35, cx + 11, hy - 31], fill=OUT); d.rectangle([cx - 10, hy - 34, cx + 10, hy - 32], fill=HAT2)
    d.rectangle([cx - 7, hy - 50, cx + 7, hy - 33], fill=OUT); d.rectangle([cx - 6, hy - 49, cx + 6, hy - 34], fill=HAT)
    d.line([cx - 4, hy - 48, cx - 4, hy - 36], fill=HAT3); d.rectangle([cx - 6, hy - 38, cx + 6, hy - 36], fill=HAT2)
    # olhos
    ey = hy - 12
    for s in (-1, 1):
        ex = hx + s * 12 + roll * .6; d.ellipse([ex - 7, ey - 5, ex + 7, ey + 5], fill="#000000")
        if mood == "closed": d.line([ex - 5, ey, ex + 5, ey], fill=RIM); continue
        px = ex + look; big = 2 if mood in ("wow",) else 1
        if mood == "blood": d.ellipse([px - 4, ey - 4, px + 4, ey + 4], fill="#5a0010")
        d.rectangle([px - big, ey - big, px + big + 1, ey + big + 1], fill=RED); d.point((px, ey - 1), fill="#ffb0b0")
        if mood in ("mad", "blood"): d.line([ex - s * 8, ey - 9, ex + s * 4, ey - 4], fill=OUT, width=3)
        elif mood == "sad": d.line([ex - s * 8, ey - 3, ex + s * 4, ey - 8], fill=OUT, width=3)
        elif mood == "hurt": d.line([ex - 6, ey - 6, ex + 6, ey + 6], fill=OUT, width=2) if s > 0 else None
    if mood == "hurt": d.line([hx + 4, hy - 30, hx + 8, hy - 18, hx + 4, hy - 8], fill=RED)
    # focinho + mandíbula superior com fileira de dentes
    d.ellipse([hx - 36, hy - 4, hx + 36, hy + 16], fill=OUT); d.ellipse([hx - 35, hy - 3, hx + 35, hy + 14], fill=B2); d.arc([hx - 30, hy - 2, hx + 20, hy + 8], 190, 300, fill=B3)
    d.rectangle([hx - 31, hy + 9, hx + 31, hy + 13], fill=GUM)
    for i in range(-31, 31, 4): ln = 12 - abs(i + 2) // 6; d.polygon([(hx + i, hy + 12), (hx + i + 4, hy + 12), (hx + i + 2, hy + 12 + ln)], fill=TEETH, outline=TSH); d.line([hx + i + 1, hy + 13, hx + i + 1, hy + 10 + ln], fill="#ffffff")
    # mandíbula inferior (abre/rotaciona)
    j = hy + 24 + jaw
    d.rectangle([hx - 29, hy + 13, hx + 29, j + 2], fill="#0a0004")
    d.chord([hx - 31, j - 12, hx + 31, j + 16], 0, 180, fill=OUT); d.chord([hx - 30, j - 11, hx + 30, j + 14], 0, 180, fill=B1)
    d.rectangle([hx - 29, j, hx + 29, j + 3], fill=GUM)
    for i in range(-29, 29, 4): ln = 11 - abs(i + 2) // 6; d.polygon([(hx + i, j + 2), (hx + i + 4, j + 2), (hx + i + 2, j + 2 - ln)], fill=TEETH, outline=TSH)
    d.arc([hx - 22, j, hx + 18, j + 12], 20, 160, fill=B3)
ARMS = {0: ((28, 18), (28, 18)), 1: ((105, 35), (105, 35)), 2: ((40, 70), (88, 4)), 3: ((60, 50), (60, 50))}
def rig(lean=0, crouch=0, jaw=0, roll=0, arms=0, steps=0, mood="normal", look=0, spread=1.0):
    """arms: 0 parado | 1 braços abertos (ameaça) | 2 golpe à direita | 3 preparando pulo | ou ((a1,a2),(a1,a2)) livres."""
    im = Image.new("RGBA", (200, 260)); d = ImageDraw.Draw(im); cx = 100 + lean; y0 = crouch
    A = ARMS.get(arms, arms) if not isinstance(arms, tuple) else arms
    for s in (-1, 1):
        sw = steps * s * 10; leg(d, (100 + s * 17 + lean * .5, 172 + y0), (100 + s * 24 + sw, 240 - (5 if steps * s > .3 else 0)), s)
    # pélvis + tronco com laço
    d.ellipse([cx - 28, 150 + y0, cx + 28, 180 + y0], fill=OUT); d.ellipse([cx - 27, 151 + y0, cx + 27, 179 + y0], fill=B1); joint(d, (cx, 164 + y0), 4)
    d.ellipse([cx - 42, 78 + y0, cx + 42, 162 + y0], fill=OUT); d.ellipse([cx - 41, 79 + y0, cx + 41, 161 + y0], fill=B1); d.arc([cx - 36, 84 + y0, cx + 10, 150 + y0], 120, 240, fill=B3, width=2)
    d.ellipse([cx - 19, 114 + y0, cx + 19, 152 + y0], fill=BK)  # abertura do peito
    for k in range(3): d.line([cx - 12 + k, 122 + k * 9 + y0, cx + 12 - k, 122 + k * 9 + y0], fill=MET)  # costelas
    d.line([cx, 116 + y0, cx, 148 + y0], fill=MET2)
    d.arc([cx - 12, 84 + y0, cx + 40, 156 + y0], 300, 60, fill=RIM, width=2)
    d.polygon([(cx - 15, 100 + y0), (cx - 2, 106 + y0), (cx - 15, 113 + y0)], fill=HAT, outline=OUT); d.polygon([(cx + 15, 100 + y0), (cx + 2, 106 + y0), (cx + 15, 113 + y0)], fill=HAT, outline=OUT)
    d.rectangle([cx - 3, 103 + y0, cx + 3, 109 + y0], fill=HAT2, outline=OUT)
    # braços
    for s, (a1, a2) in zip((-1, 1), A):
        sh = (cx + s * 40, 92 + y0); ux, uy = V(a1); el = (sh[0] + s * ux * 34, sh[1] + uy * 34)
        vx, vy = V(a1 + a2); hd = (el[0] + s * vx * 32, el[1] + vy * 32)
        seg(d, sh, el, 19, rim=RIM if s > 0 else None); seg(d, el, hd, 16); joint(d, sh, 8); joint(d, el, 6)
        claws(d, hd, (a1 + a2) * s if s > 0 else -(a1 + a2), spread, s)
    head(d, cx + roll + lean * .4, 58 + y0, roll * .3, jaw, mood, look)
    return im
FEET = (100, 250)
def eyes_at(lean=0, crouch=0, roll=0):  # posição dos olhos no canvas (para o brilho no escuro)
    hx = 100 + lean + roll + roll * .3 * .6; return [(hx + lean * .4 + s * 12, 58 + crouch - 12) for s in (-1, 1)]
if __name__ == "__main__":
    import sys
    P = [("parado", dict()), ("caminhando", dict(steps=1, lean=2, look=1)), ("atacando", dict(arms=2, lean=8, jaw=14, mood="mad", look=2)), ("pulo", dict(arms=3, crouch=14, jaw=6, mood="mad")),
         ("ameaça", dict(arms=1, jaw=18, roll=4, mood="blood")), ("dano", dict(arms=((40, 30), (10, 20)), roll=-6, mood="hurt", jaw=6)), ("triste", dict(mood="sad", crouch=4, roll=-3)), ("olhos fechados", dict(mood="closed", jaw=2))]
    S = Image.new("RGB", (200 * 4, 260 * 2), "#1a0f24")
    for k, (_, kw) in enumerate(P): S.paste(rig(**kw), ((k % 4) * 200, (k // 4) * 260), rig(**kw))
    S.resize((1600, 1040), Image.NEAREST).save(sys.argv[1])
