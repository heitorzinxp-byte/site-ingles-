"""Nightmare (pixel art) — desenhado à mão a partir da folha de referência do usuário.
Formato do canal: sprite 140x200 RGBA, pés em (70,188). Luz de cima/esquerda, sombra fria, contorno escuro 1 px.
Vistas: frente, cabeça (close), perfil, costas. Coordenadas escritas no espaço da referência (1536x1024) e
convertidas por R() para o sprite, para comparar direto com a folha."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 140, 200
K = 180 / 780.0  # escala referência -> sprite (altura 105..885 vira 8..188)

def hx(c): c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
OL = hx('#0b0910')
# corpo: cinza-roxo frio, sombra mais azulada, luz levemente quente
BODY = [hx(c) for c in ('#0f0d13', '#1f1c24', '#2b2830', '#38343e', '#4a4551', '#625c68')]
METAL = [hx(c) for c in ('#3b3d47', '#6d717e', '#a3a8b4', '#d7dbe3')]
RED = [hx(c) for c in ('#5c0f1c', '#a3192b', '#e0303a')]
GOLD = [hx(c) for c in ('#4a3510', '#8a6720', '#c79a32', '#f0cc5c', '#fbe9a0')]
TEETH = [hx(c) for c in ('#5a4646', '#a8887a', '#dcc0ae', '#f4e4d6')]
EYE = [hx(c) for c in ('#05030a', '#c0141c', '#ff5a1e', '#ffc04a')]


class Canvas:
    def __init__(self, w=W, h=H, ox=295, oy=105, k=K, top=8):
        self.w, self.h = w, h
        self.a = np.zeros((h, w, 4), np.uint8)
        self.ox, self.oy, self.k, self.top = ox, oy, k, top

    def R(self, x, y):
        return (int(round(self.w / 2 + (x - self.ox) * self.k)), int(round(self.top + (y - self.oy) * self.k)))

    def mask(self, kind, box, r=None):
        m = Image.new('L', (self.w, self.h), 0); d = ImageDraw.Draw(m)
        if kind != 'poly': x0, y0 = self.R(box[0], box[1]); x1, y1 = self.R(box[2], box[3])
        if kind == 'ell': d.ellipse((x0, y0, x1, y1), fill=255)
        elif kind == 'rr': d.rounded_rectangle((x0, y0, x1, y1), r if r is not None else max(1, min(x1 - x0, y1 - y0) // 3), fill=255)
        elif kind == 'rect': d.rectangle((x0, y0, x1, y1), fill=255)
        elif kind == 'poly': d.polygon([self.R(*p) for p in box], fill=255)
        return np.array(m) > 0

    def line_mask(self, pts, w=1):
        m = Image.new('L', (self.w, self.h), 0); d = ImageDraw.Draw(m)
        d.line([self.R(*p) for p in pts], fill=255, width=w)
        return np.array(m) > 0

    def paint(self, m, c):
        self.a[m] = c

    def part(self, m, ramp=BODY, base=3, edge=True, hl=True, sh=True, wear=0.05):
        """forma sombreada: base; borda inferior-direita escura (forma deslocada), borda superior-esquerda clara;
        1 px de linha interna escura para separar dos vizinhos."""
        if not m.any(): return
        col = np.zeros((self.h, self.w), np.int8) + base
        ys = np.where(m.any(1))[0]; xs = np.where(m.any(0))[0]
        cy_, cx_ = (ys[0] + ys[-1]) / 2, (xs[0] + xs[-1]) / 2; hh_, ww_ = max(1, (ys[-1] - ys[0]) / 2), max(1, (xs[-1] - xs[0]) / 2)
        yy_, xx_ = np.mgrid[0:self.h, 0:self.w]; u = (xx_ - cx_) / ww_; v = (yy_ - cy_) / hh_
        top = min(base + 1, len(ramp) - 1)
        if hl:   # volume redondo: luz em cima/esquerda (forma deslocada), sombra em baixo/direita
            col[m & (np.hypot(u + .35, v + .45) < .62)] = top
        if sh:
            sv = u * .45 + v * .85
            col[m & (sv > .55)] = max(base - 1, 1)
            col[m & (sv > .42) & (sv <= .55) & ((xx_ + yy_) % 2 == 0)] = max(base - 1, 1)   # transição pontilhada
        if sh:
            s_ = np.zeros_like(m); s_[:-1, :-1] = m[1:, 1:]
            col[m & ~s_] = max(base - 1, 1)                                 # borda de baixo/direita
        if hl:
            l = np.zeros_like(m); l[1:, 1:] = m[:-1, :-1]
            col[m & ~l] = min(base + 2, len(ramp) - 1)                      # aro de luz em cima/esquerda
        if edge:
            er = m.copy()
            er[1:, :] &= m[:-1, :]; er[:-1, :] &= m[1:, :]; er[:, 1:] &= m[:, :-1]; er[:, :-1] &= m[:, 1:]
            col[m & ~er] = 0
        if wear and ramp is BODY:   # desgaste: manchas escuras esparsas no miolo (determinístico)
            rng = np.random.default_rng(int(m.sum()) * 7 + 3)
            er2 = m.copy(); er2[2:, :] &= m[:-2, :]; er2[:-2, :] &= m[2:, :]; er2[:, 2:] &= m[:, :-2]; er2[:, :-2] &= m[:, 2:]
            spots = er2 & (rng.random(m.shape) < wear) & (col == base)
            col[spots] = base - 1
        for i in range(len(ramp)):
            self.a[m & (col == i)] = ramp[i]

    def outline(self, c=OL):
        op = self.a[..., 3] > 0
        n = np.zeros_like(op)
        n[1:, :] |= op[:-1, :]; n[:-1, :] |= op[1:, :]; n[:, 1:] |= op[:, :-1]; n[:, :-1] |= op[:, 1:]
        self.a[n & ~op] = c

    def mirror_from_left(self, cx=None):
        """copia a metade esquerda espelhada para a direita (simetria da frente/costas)"""
        cx = self.w // 2 if cx is None else cx
        left = self.a[:, :cx].copy()
        self.a[:, self.w - cx:] = left[:, ::-1]

    def img(self):
        return Image.fromarray(self.a, 'RGBA')


# ---------------------------------------------------------------- FRENTE
def legs_front(c):
    c.part(c.mask('rr', (198, 576, 276, 686)), base=3)                    # coxa
    c.part(c.mask('ell', (198, 668, 272, 726)), base=3)                   # joelho
    c.part(c.mask('rr', (192, 712, 274, 818)), base=3)                    # canela
    c.part(c.mask('rr', (142, 800, 282, 884)), base=3)                    # pé
    for x in (150, 180, 210, 240, 268):                                   # dedos arredondados com unha clara
        c.part(c.mask('ell', (x - 14, 852, x + 14, 888)), base=3, wear=0)
        tx, ty = c.R(x - 4, 884); c.a[ty - 1:ty + 1, tx:tx + 2] = METAL[2]


def arm_front(c):
    c.part(c.mask('rr', (96, 436, 184, 530)), base=3)                     # braço
    c.part(c.mask('ell', (96, 506, 166, 548)), base=3)                    # cotovelo
    c.part(c.mask('rr', (76, 520, 162, 598)), base=3)                     # antebraço
    c.part(c.mask('ell', (60, 560, 170, 636)), base=3)                    # palma
    # dedos: 4 garras longas, com ponta metálica e vermelho de sangue/ferrugem
    fingers = [((76, 600), (60, 640), (58, 690)), ((100, 612), (92, 650), (92, 694)),
               ((124, 614), (124, 652), (128, 690)), ((150, 600), (162, 636), (170, 676))]
    for f in fingers:
        c.part(c.line_mask(f[:2], 5), base=3, hl=False, sh=False, wear=0)
        tip = c.line_mask(f[1:], 3)
        c.paint(tip, METAL[1]); c.paint(c.line_mask(f[1:], 1), METAL[2])
        x, y = c.R(*f[2]); c.a[y - 1:y + 1, x - 1:x + 1] = METAL[3]
        x, y = c.R(*f[1]); c.a[y:y + 3, x:x + 1] = RED[1]; c.a[y:y + 2, x:x + 1] = RED[2]


def ear(c, cx, cy, flip=False):
    """orelha rasgada: casca escura em pedaços + anel de endoesqueleto metálico aparecendo + fios soltos"""
    s = -1 if flip else 1
    shell = c.mask('ell', (cx - 40, cy - 42, cx + 40, cy + 36)) & ~c.mask('ell', (cx - 16, cy - 18, cx + 16, cy + 14))
    gap = c.mask('poly', ((cx, cy), (cx - 40 * s, cy - 40), (cx - 40 * s, cy + 6)))   # rasgo do lado de fora
    c.part(shell & ~gap, base=3, wear=0)
    ring = c.mask('ell', (cx - 30, cy - 32, cx + 30, cy + 28)) & ~c.mask('ell', (cx - 14, cy - 16, cx + 14, cy + 12))
    c.part(ring & gap, ramp=METAL, base=2, edge=False, sh=False)
    for p in (((cx - 22 * s, cy + 22), (cx - 40 * s, cy + 46), (cx - 30 * s, cy + 56)),
              ((cx - 34 * s, cy - 8), (cx - 54 * s, cy - 2)), ((cx + 4 * s, cy - 34), (cx + 14 * s, cy - 50))):
        c.paint(c.line_mask(p, 1), METAL[1])
        x, y = c.R(*p[-1]); c.a[y, x] = METAL[3]


def head_front(c, close=False):
    ear(c, 214, 156); ear(c, 376, 156, flip=True)
    c.part(c.mask('ell', (204, 160, 386, 306)), base=3)                   # cúpula da cabeça
    c.part(c.mask('rr', (196, 256, 394, 300), r=5), base=4, wear=0.03)    # barra larga das bochechas (mais clara)
    c.part(c.mask('rr', (216, 292, 374, 354), r=2), base=0, edge=False, hl=False, sh=False, wear=0)  # boca: vazio preto
    c.a[c.mask('rr', (216, 292, 374, 354), r=2)] = EYE[0]
    c.part(c.mask('rr', (214, 344, 376, 384)), base=3)                    # mandíbula
    c.part(c.mask('ell', (270, 254, 320, 288)), base=4, hl=False, wear=0) # focinho
    c.paint(c.mask('ell', (284, 252, 306, 266)), BODY[0])                 # nariz
    # testa em V escuro descendo para os olhos (expressão de raiva)
    c.paint(c.mask('poly', ((232, 206), (292, 232), (292, 246), (232, 224))), BODY[1])
    c.paint(c.mask('poly', ((358, 206), (298, 232), (298, 246), (358, 224))), BODY[1])
    # dentes: de cima (base cinza, ponta pêssego), de baixo (ponta pêssego para cima), intercalados
    x0, y0 = c.R(216, 292); x1, y1 = c.R(374, 354)
    f = c.k / K; sp = int(round(5 * f)); tw = 2 if f < 1.3 else 3; tl = int(round(6 * f))
    for x in range(x0 + 2, x1 - tw, sp):
        c.a[y0 + 1:y0 + 3, x:x + tw] = TEETH[0]                            # raiz escura
        c.a[y0 + 3:y0 + 3 + tl, x:x + tw] = TEETH[2]; c.a[y0 + 3:y0 + 2 + tl, x] = TEETH[3]
        c.a[y0 + 3 + tl, x + tw // 2] = TEETH[1]                           # ponta
        lx = x + sp // 2 + 1
        if lx + tw < x1 - 1:
            c.a[y1 - tl - 2, lx + tw // 2] = TEETH[1]
            c.a[y1 - tl - 1:y1 - 2, lx:lx + tw] = TEETH[2]; c.a[y1 - tl - 1:y1 - 3, lx] = TEETH[3]
            c.a[y1 - 2:y1, lx:lx + tw] = TEETH[0]
    # olhos: órbitas fundas, pupila vermelha 3x2 com brilho amarelo no canto
    for ex in (266, 324):
        c.paint(c.mask('ell', (ex - 20, 226, ex + 20, 256)), EYE[0])
        x, y = c.R(ex, 240)
        c.a[y - 1:y + 1, x - 1:x + 2] = EYE[1]; c.a[y - 1, x - 1] = EYE[3]; c.a[y - 1, x] = EYE[2]


def hat(c):
    c.part(c.mask('rr', (276, 104, 314, 150), r=1), ramp=GOLD, base=3)
    c.paint(c.mask('rect', (277, 138, 313, 146)), GOLD[1])                # faixa
    c.part(c.mask('rr', (260, 146, 330, 162), r=1), ramp=GOLD, base=2)    # aba


def torso_front(c):
    c.part(c.mask('rr', (220, 548, 370, 604)), base=2)                    # pélvis
    c.part(c.mask('ell', (214, 470, 376, 566)), base=3)                   # barriga
    c.part(c.mask('ell', (126, 364, 220, 450)), base=3)                   # ombro E
    c.part(c.mask('ell', (370, 364, 464, 450)), base=3)                   # ombro D
    c.part(c.mask('rr', (186, 370, 404, 500), r=10), base=3)              # peito
    c.part(c.mask('rr', (264, 356, 326, 392)), base=1, hl=False)          # pescoço
    # gravata borboleta
    c.part(c.mask('poly', ((248, 380), (292, 394), (292, 404), (248, 418))), ramp=GOLD, base=3)
    c.part(c.mask('poly', ((342, 380), (298, 394), (298, 404), (342, 418))), ramp=GOLD, base=3)
    c.part(c.mask('rr', (286, 388, 304, 410), r=1), ramp=GOLD, base=2)
    for by in (444, 478):                                                 # botões
        c.paint(c.mask('ell', (284, by - 10, 306, by + 10)), BODY[0])


def front():
    c = Canvas()
    legs_front(c)
    arm_front(c)
    c.mirror_from_left()
    torso_front(c)
    head_front(c)
    hat(c)
    c.outline()
    return c.img()


# ---------------------------------------------------------------- COSTAS
def back():
    c = Canvas(ox=1340, oy=105)
    # mesmas medidas da frente, deslocadas para a figura das costas (centro x=1340)
    def S(box): return tuple(v + (1340 - 295) if i % 2 == 0 else v for i, v in enumerate(box))
    for kind, box, base in (('rr', (204, 578, 270, 684), 2), ('ell', (198, 668, 272, 726), 3), ('rr', (198, 712, 268, 816), 2),
                            ('rr', (142, 800, 282, 884), 3)):
        c.part(c.mask(kind, S(box)), base=base)
    for kind, box, base in (('rr', (104, 438, 176, 528), 2), ('ell', (96, 506, 166, 548), 3), ('rr', (82, 520, 156, 596), 2),
                            ('ell', (66, 564, 164, 630), 3)):
        c.part(c.mask(kind, S(box)), base=base)
    for f in (((76, 600), (60, 640), (58, 690)), ((100, 612), (92, 650), (92, 694)), ((150, 600), (162, 636), (170, 676))):
        f = [(x + 1045, y) for x, y in f]
        c.part(c.line_mask(f[:2], 4), base=2, hl=False, sh=False); c.paint(c.line_mask(f[1:], 2), METAL[1])
    c.mirror_from_left()
    for kind, box, base in (('rr', (212, 552, 378, 604), 2), ('ell', (126, 364, 220, 450), 3), ('ell', (370, 364, 464, 450), 3),
                            ('rr', (188, 372, 402, 508), 3), ('rr', (204, 488, 386, 566), 2), ('rr', (264, 356, 326, 392), 1)):
        c.part(c.mask(kind, S(box)), base=base)
    c.part(c.mask('ell', S((232, 400, 358, 500))), base=2, hl=False)      # placa das costas
    ear(c, 1255, 150); ear(c, 1425, 150, flip=True)
    c.part(c.mask('ell', S((200, 158, 390, 300))), base=3)
    c.part(c.mask('rr', S((192, 250, 398, 294)), r=4), base=2)
    c.part(c.mask('rr', S((222, 290, 368, 360))), base=2)                 # nuca
    for kind, box, base in (('rr', (276, 104, 314, 150), 3), ('rr', (260, 146, 330, 162), 2)):
        c.part(c.mask(kind, S(box), r=1), ramp=GOLD, base=base)
    c.paint(c.mask('rect', S((277, 138, 313, 146))), GOLD[1])
    c.outline()
    return c.img()


# ---------------------------------------------------------------- PERFIL (olhando para a esquerda)
def side():
    c = Canvas(ox=990, oy=105)
    c.part(c.mask('rr', (944, 580, 1036, 690)), base=3)                   # coxa
    c.part(c.mask('ell', (946, 670, 1034, 730)), base=3)                  # joelho
    c.part(c.mask('rr', (948, 716, 1034, 820)), base=3)                   # canela
    c.part(c.mask('rr', (908, 806, 1076, 884)), base=3)                   # pé (dedos para a esquerda)
    for x in (918, 946, 974):
        c.part(c.mask('ell', (x - 14, 852, x + 14, 888)), base=3, wear=0)
        tx, ty = c.R(x - 10, 884); c.a[ty - 1:ty + 1, tx:tx + 2] = METAL[2]
    c.part(c.mask('rr', (942, 552, 1046, 610)), base=2)                   # pélvis
    c.part(c.mask('rr', (918, 376, 1072, 566), r=12), base=3)             # tronco
    c.part(c.mask('ell', (912, 400, 1010, 520)), base=3)                  # peito projetado para a frente
    c.part(c.mask('ell', (936, 372, 1040, 452)), base=3)                  # ombro
    c.part(c.mask('rr', (948, 440, 1022, 530)), base=2)                   # braço
    c.part(c.mask('ell', (940, 508, 1026, 552)), base=3)                  # cotovelo
    c.part(c.mask('rr', (930, 530, 1010, 606)), base=2)                   # antebraço
    c.part(c.mask('ell', (900, 584, 1000, 640)), base=3)                  # mão
    for f in (((914, 616), (902, 650), (904, 690)), ((940, 624), (934, 660), (940, 694)), ((966, 624), (970, 656), (982, 690))):
        c.part(c.line_mask(f[:2], 4), base=2, hl=False, sh=False); c.paint(c.line_mask(f[1:], 2), METAL[2])
        x, y = c.R(*f[1]); c.a[y:y + 3, x:x + 1] = RED[1]
    c.part(c.mask('rr', (950, 356, 1020, 394)), base=1, hl=False)         # pescoço
    c.part(c.mask('poly', ((934, 384), (964, 392), (964, 412), (934, 420))), ramp=GOLD, base=3)  # gravata (de lado)
    # cabeça de perfil: crânio + focinho longo para a esquerda + mandíbula aberta
    for p in (((1020, 168), (1054, 130)), ((1030, 200), (1064, 186)), ((1040, 168), (1062, 150))):
        c.paint(c.line_mask(p, 1), METAL[1])
    ring = c.mask('ell', (1000, 120, 1060, 180)) & ~c.mask('ell', (1016, 136, 1044, 164))
    c.part(ring, base=3)
    c.part(c.mask('ell', (930, 150, 1064, 300)), base=3)                  # crânio
    c.part(c.mask('rr', (888, 240, 990, 292), r=4), base=3)               # focinho superior
    c.part(c.mask('rr', (900, 286, 990, 330), r=2), ramp=BODY, base=0, edge=False, hl=False, sh=False)  # boca
    c.part(c.mask('rr', (904, 326, 1000, 368)), base=2)                   # mandíbula
    for x in range(906, 990, 15):
        c.part(c.mask('poly', ((x - 5, 290), (x + 7, 290), (x + 1, 320))), ramp=TEETH, base=2, edge=False, sh=False)
        c.part(c.mask('poly', ((x + 1, 330), (x + 12, 330), (x + 7, 306))), ramp=TEETH, base=1, edge=False, sh=False, hl=False)
    c.paint(c.mask('ell', (924, 222, 958, 254)), EYE[0])
    x, y = c.R(938, 238); c.a[y - 1:y + 2, x - 1:x + 1] = EYE[1]; c.a[y - 1, x - 1] = EYE[2]
    c.part(c.mask('rr', (968, 104, 1006, 150), r=1), ramp=GOLD, base=3)
    c.paint(c.mask('rect', (969, 138, 1005, 146)), GOLD[1])
    c.part(c.mask('rr', (956, 146, 1018, 162), r=1), ramp=GOLD, base=2)
    c.outline()
    return c.img()


# ---------------------------------------------------------------- CABEÇA (close, desenhada em 2x nativo)
def head_close():
    c = Canvas(w=120, h=100, ox=295, oy=100, k=2 * K * 0.5 * 2, top=4)
    c.k = 100 / 300.0  # cabeça (y 100..390) ocupa o quadro
    ear(c, 210, 150); ear(c, 380, 150, flip=True)
    head_front(c, close=True)
    hat(c)
    c.outline()
    return c.img()


def sheet(views, scale=4, path='folha.png', bg=(24, 22, 34)):
    pad = 12 * scale
    ws = [v.width * scale for v in views]; hh = max(v.height for v in views) * scale
    out = Image.new('RGB', (sum(ws) + pad * (len(views) + 1), hh + 2 * pad), bg)
    x = pad
    for v in views:
        big = v.resize((v.width * scale, v.height * scale), Image.NEAREST)
        out.paste(big, (x, pad + hh - big.height), big); x += big.width + pad
    out.save(os.path.join(HERE, path))
    return out


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    F, Hd, S, B = front(), head_close(), side(), back()
    for n, im in (('nightmare_frente', F), ('nightmare_cabeca', Hd), ('nightmare_perfil', S), ('nightmare_costas', B)):
        im.save(os.path.join(HERE, 'out', n + '.png'))
        im.resize((im.width * 6, im.height * 6), Image.NEAREST).save(os.path.join(HERE, 'out', n + '_x6.png'))
    sheet([F, Hd, S, B], scale=4, path='out/folha_nightmare.png')
    # comparação lado a lado com a referência
    ref = Image.open(os.path.join(HERE, 'ref', 'ref.png')).convert('RGB')
    sh = Image.open(os.path.join(HERE, 'out', 'folha_nightmare.png'))
    sh = sh.resize((ref.width, int(sh.height * ref.width / sh.width)), Image.NEAREST)
    cmp_ = Image.new('RGB', (ref.width, ref.height + sh.height), (0, 0, 0)); cmp_.paste(ref, (0, 0)); cmp_.paste(sh, (0, ref.height))
    cmp_.save(os.path.join(HERE, 'out', 'comparacao.png'))
    print('ok')
