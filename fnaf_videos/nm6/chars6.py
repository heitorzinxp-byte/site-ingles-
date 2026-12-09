"""Elenco v6 de perfil (olhando para a direita), em peças, mesmo padrão de pixel art do Nightmare:
Freddy, Bonnie, Chica, Foxy e Nightmare. Corpo genérico parametrizado + cabeça própria de cada um.
Uso: C = CAST['foxy']; img = C.render(pose, expr, xy).  Poses/ciclos em moves6.py."""
import functools, math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import art as A
from rig6 import Rig

hx = A.hx
def R6(*cs): return [hx(c) for c in cs]
BLK = R6('#07060a', '#141119', '#25202b', '#3a3341')
MET = A.METAL
WH = hx('#f2f0ea')
def dark(r): return [r[0]] + r[:-1]

PAL = {
    'freddy': dict(body=R6('#1c0e0a', '#3a1f13', '#5a321c', '#7b4a27', '#9c6535', '#c0844e'), belly=R6('#3e2818', '#7e5a38', '#b08654', '#d6ad74', '#efd09c'),
                   eye=R6('#0b1a40', '#2b62d6', '#7cb6ff'), bow=BLK, nose=BLK),
    'bonnie': dict(body=R6('#120e26', '#26204a', '#3a3270', '#514a96', '#6c66b6', '#8a86d0'), belly=R6('#2a2448', '#5e5890', '#8e88c0', '#b4b0dc', '#d4d0f0'),
                   eye=R6('#3a0614', '#c81a4a', '#ff7aa0'), bow=R6('#2a0608', '#6a0c12', '#a81820', '#e03038'), nose=R6('#2a0612', '#5a0c20', '#8a1a34', '#b02a48')),
    'chica': dict(body=R6('#2a1a04', '#5a3c08', '#9a6e10', '#d0a018', '#f0c838', '#fff08a'), belly=R6('#5a5040', '#a89c84', '#d8d0bc', '#f2ece0', '#ffffff'),
                  eye=R6('#2a0a2a', '#9a2aa0', '#e07ae8'), bow=None, nose=R6('#4a1a04', '#a04008', '#e06a10', '#ff9a30')),
    'foxy': dict(body=R6('#1e0604', '#3e0e08', '#6a1a10', '#922a18', '#b8402a', '#d86a48'), belly=R6('#3a2a20', '#7a6050', '#a88a70', '#ccb090', '#e8d4b8'),
                 eye=R6('#3a2a00', '#e0b000', '#fff07a'), bow=None, nose=BLK, pants=R6('#120a06', '#2a1a10', '#4a3020', '#6a4a30', '#8a6644')),
    'nightmare': dict(body=A.BODY, belly=None, eye=R6('#05030a', '#d01420', '#ffc04a'), bow=A.GOLD, nose=BLK),
}


class Char:
    def __init__(self, name, k=1.0):
        self.n = name; self.k = k; self.p = PAL[name]
        self.rig = self.build()
        self.FLOOR = int(232 * k)

    # ---------- utilidades com escala ----------
    def K(self, v): return int(round(v * self.k))
    def B(self, box): return tuple(self.K(v) for v in box)
    def cv(self, w, h): return A.Canvas(w=self.K(w), h=self.K(h), ox=self.K(w) / 2, oy=0, k=1, top=0)
    def rr(self, c, box, ramp, base, r=None, **kw): c.part(c.mask('rr', self.B(box), None if r is None else self.K(r)), ramp=ramp, base=base, **kw)
    def el(self, c, box, ramp, base, **kw): c.part(c.mask('ell', self.B(box)), ramp=ramp, base=base, **kw)
    def poly(self, c, pts, ramp, base, **kw): c.part(c.mask('poly', [self.B(p) for p in pts]), ramp=ramp, base=base, **kw)
    def done(self, c): c.outline(); return c.img()
    def pin(self, im, xy):
        a = np.array(im); x, y = self.K(xy[0]), self.K(xy[1]); a[y:y + 3, x:x + 3] = MET[1]; a[y, x] = MET[3]; return Image.fromarray(a)

    # ---------- corpo genérico ----------
    def pelvis(self):
        c = self.cv(48, 28); R = self.p.get('pants', self.p['body']); self.rr(c, (2, 2, 45, 25), R, 3)
        if self.n == 'foxy':   # bermuda rasgada
            for x in (8, 20, 32): self.poly(c, ((x, 22), (x + 8, 22), (x + 4, 30)), R, 2, wear=0)
        return self.done(c)

    def torso(self):
        c = self.cv(62, 70); b = self.p['body']; n = self.n
        if n == 'nightmare':
            self.el(c, (2, 2, 59, 67), b, 3)
            self.el(c, (34, 16, 58, 58), b, 2, hl=False)                     # placa do peito
            for y in (26, 40): c.paint(c.mask('ell', self.B((50, y, 56, y + 6))), BLK[0])
        elif n == 'foxy':
            self.el(c, (6, 4, 56, 66), b, 4)
            c.paint(c.mask('poly', [self.B(p) for p in ((40, 20), (56, 30), (52, 52), (38, 44))]), BLK[1])  # rasgo no peito
            self.rr(c, (42, 30, 50, 34), MET, 1, edge=False, sh=False)
        else:
            self.el(c, (2, 2, 59, 67), b, 4)
            self.el(c, (28, 12, 58, 62), self.p['belly'], 3, wear=0.02)
            if n == 'chica':   # babador
                self.el(c, (30, 10, 57, 56), self.p['belly'], 3, wear=0)
                for i, col in enumerate(('#e03a6a', '#3aa0e0', '#40c060', '#e0a020')):
                    c.paint(c.mask('rect', self.B((36 + i * 5, 24 + (i % 2) * 8, 37 + i * 5, 28 + (i % 2) * 8))), hx(col))
        bw = self.p['bow']
        if bw:
            self.poly(c, ((46, 6), (60, 0), (60, 13)), bw, 2, wear=0); self.poly(c, ((46, 6), (34, 0), (34, 12)), bw, 1, wear=0)
            c.paint(c.mask('ell', self.B((43, 3, 49, 9))), bw[0])
        return self.done(c)

    def limb(self, w, h, f, kind):
        c = self.cv(w, h); R = dark(self.p['body']) if f else self.p['body']; n = self.n
        metal = n == 'foxy' and kind in ('shin', 'farm')
        if metal:   # endoesqueleto exposto do Foxy
            self.rr(c, (w / 2 - 3, 0, w / 2 + 3, h - 1), MET, 1 if f else 2); c.paint(c.mask('rect', self.B((w / 2 - 1, 2, w / 2, h - 3))), MET[0])
            return self.done(c)
        self.rr(c, (2, 2, w - 3, h - 3), R, 3)
        if n == 'nightmare' and kind in ('farm', 'shin'):
            for y in (10, 22): c.paint(c.line_mask([self.B((4, y)), self.B((w - 6, y + 3))], 1), R[0])
        im = self.done(c)
        return self.pin(im, (w / 2 - 2, 3)) if kind in ('farm', 'shin') else im

    def hand(self, f):
        c = self.cv(22, 20); R = dark(self.p['body']) if f else self.p['body']
        if self.n == 'foxy' and not f:     # gancho
            c = self.cv(24, 26); self.rr(c, (6, 0, 14, 8), MET, 1)
            c.paint(c.line_mask([self.B(p) for p in ((10, 6), (10, 16), (14, 22), (20, 20), (21, 14))], max(2, self.K(3))), MET[2])
            c.paint(c.line_mask([self.B((10, 7)), self.B((10, 15))], 1), MET[3]); return self.done(c)
        self.el(c, (1, 1, 20, 18), R, 4)
        for x in (5, 10, 15):
            if self.n == 'nightmare':   # garras
                c.paint(c.line_mask([self.B((x, 14)), self.B((x + 1, 21))], 2), MET[2]); c.paint(c.mask('rect', self.B((x, 18, x, 19))), A.RED[1])
            else: c.paint(c.mask('rect', self.B((x, 13, x, 16))), R[1])
        if self.n == 'nightmare': c = c  # já desenhado
        return self.done(c)

    def foot(self, f):
        c = self.cv(42, 20); R = dark(self.p['body']) if f else self.p['body']
        if self.n == 'chica': R = dark(self.p['nose']) if f else self.p['nose']
        self.rr(c, (2, 2, 39, 17), R, 3 if self.n == 'chica' else 4, r=6)
        for x in (24, 31): c.paint(c.mask('rect', self.B((x, 6, x, 16))), R[1])
        if self.n == 'nightmare':
            for x in (30, 36): c.paint(c.line_mask([self.B((x, 14)), self.B((x + 4, 19))], 2), MET[2])
        return self.done(c)

    def hat(self):
        c = self.cv(30, 32); g = self.p['bow'] if self.n == 'nightmare' else BLK
        if self.n == 'nightmare': self.rr(c, (9, 8, 21, 26), g, 3, r=1); self.rr(c, (4, 25, 26, 30), g, 2, r=1)
        else: self.rr(c, (6, 0, 23, 26), BLK, 2, r=2); c.paint(c.mask('rect', self.B((7, 20, 22, 22))), BLK[0]); self.rr(c, (0, 25, 29, 30), BLK, 1, r=1)
        return self.done(c)

    def prop(self):
        c = self.cv(16, 34)
        if self.n == 'freddy':
            self.rr(c, (5, 13, 10, 33), BLK, 3, r=1); self.el(c, (0, 0, 15, 15), MET, 2)
            for y in (4, 7, 10): c.paint(c.mask('rect', self.B((3, y, 12, y))), MET[0])
        elif self.n == 'chica':   # Mr. Cupcake
            c = self.cv(20, 26); self.rr(c, (3, 12, 16, 24), R6('#1a3a40', '#2a8a9a', '#5ad0e0', '#a0f0f8'), 2, r=1)
            self.el(c, (1, 3, 18, 15), R6('#4a1028', '#c02a6a', '#ff7ab0', '#ffc0d8'), 2)
            c.paint(c.mask('rect', self.B((9, 0, 10, 4))), hx('#fff0b0'))
            for x in (6, 12): c.paint(c.mask('rect', self.B((x, 7, x + 1, 8))), BLK[0])
        else: return None
        return self.done(c)

    # ---------- cabeças ----------
    def eye(self, a, eye, look, box, iris):
        x0, y0, x1, y1 = self.B(box); e = self.p['eye']
        if eye == 'off': a[y0 + 2:y1 - 1, x0:x1] = BLK[0]; return
        dy = {'open': (0, 0), 'narrow': (3, -1), 'wide': (-2, 1), 'glow': (1, -1)}[eye]; y0 += dy[0]; y1 += dy[1]
        a[y0:y1, x0:x1] = BLK[1]
        if eye == 'glow':
            a[y0 + 2:y1 - 2, x0 + 2:x1 - 2] = WH; return
        if iris == 'only':   # olho sem branco (Foxy, Nightmare): pupila acesa
            cx = (x0 + x1) // 2 + look; cy = (y0 + y1) // 2
            a[cy - 1:cy + 2, cx - 2:cx + 2] = e[1]; a[cy - 1, cx - 2] = e[2]; return
        a[y0 + 1:y1 - 1, x0 + 1:x1 - 1] = WH; a[y0 + 1, x0 + 1:x1 - 1] = BLK[2]
        ix = (x0 + x1) // 2 - 1 + look; a[y0 + 2:y1 - 1, ix:ix + 4] = e[1]; a[y0 + 3:y1 - 2, ix + 1:ix + 3] = BLK[0]; a[y0 + 2, ix] = e[2]

    def brow(self, c, brow, x0, x1, y):
        if self.n == 'chica' or self.n == 'foxy' and False: pass
        y0, y1 = (y - 1, y + 3) if brow > 0 else ((y + 3, y - 1) if brow < 0 else (y, y))
        c.paint(c.line_mask([self.B((x0, y0)), self.B((x1, y1))], 2), self.p['body'][0])

    @functools.lru_cache(None)
    def head(self, eye='open', brow=0, look=0, dmg=0):
        n = self.n; b = self.p['body']; bl = self.p['belly']; c = self.cv(78, 66)
        if n in ('freddy', 'nightmare'):
            ring = n == 'nightmare'
            self.el(c, (2, 4, 18, 22), dark(b), 3); self.el(c, (8, 14, 52, 58), b, 4 if not ring else 3)
            self.el(c, (14, 2, 32, 22), b, 3)
            if ring:
                c.paint(c.mask('ell', self.B((19, 7, 27, 17))), BLK[0]); c.paint(c.line_mask([self.B((30, 6)), self.B((38, 0))], 1), MET[1])
                self.rr(c, (36, 30, 72, 44), b, 3, r=4)                      # focinho do Nightmare: mais comprido
                c.paint(c.mask('rr', self.B((38, 44, 70, 52)), 2), BLK[0])
                for x in range(40, 70, 5):                                   # dentes longos
                    self.poly(c, ((x, 43), (x + 3, 43), (x + 1.5, 53)), A.TEETH, 2, edge=False, sh=False, wear=0)
                self.el(c, (64, 29, 74, 37), BLK, 2)
            else:
                self.el(c, (19, 7, 27, 17), bl, 2, edge=False); self.el(c, (30, 30, 52, 52), bl, 3, wear=0); self.el(c, (38, 31, 70, 50), bl, 3, wear=0)
                self.el(c, (60, 30, 71, 39), BLK, 3)
                for x in range(44, 66, 4): c.a[self.K(47):self.K(50), self.K(x):self.K(x) + 2] = WH
            self.eye(c.a, eye, look, (40, 22, 52, 34), 'only' if ring else 'white'); self.brow(c, brow, 38, 52, 21)
        elif n == 'bonnie':
            for f, bx in ((1, (2, -0, 14, 26)), (0, (12, -2, 26, 28))):     # orelhas compridas (pai: cabeça; balanço feito pela peça 'ears')
                pass
            self.el(c, (8, 14, 52, 58), b, 4); self.el(c, (30, 30, 52, 54), bl, 3, wear=0); self.el(c, (38, 32, 72, 50), bl, 3, wear=0)
            self.el(c, (62, 31, 72, 39), self.p['nose'], 2)
            for x in range(44, 68, 4): c.a[self.K(47):self.K(50), self.K(x):self.K(x) + 2] = WH
            self.eye(c.a, eye, look, (40, 22, 52, 34), 'white'); self.brow(c, brow, 38, 52, 21)
        elif n == 'chica':
            self.el(c, (6, 10, 54, 60), b, 4)
            for i, (x, h) in enumerate(((18, 10), (24, 14), (30, 10))):     # penas no topo
                self.poly(c, ((x - 3, 14), (x + 3, 14), (x + 1, 14 - h)), b, 4, wear=0)
            self.poly(c, ((40, 30), (76, 38), (40, 44)), self.p['nose'], 3, wear=0)    # bico de cima
            self.eye(c.a, eye, look, (38, 18, 52, 31), 'white'); self.brow(c, brow, 36, 52, 17)
            c.paint(c.mask('ell', self.B((24, 36, 34, 44))), hx('#ff8aa0'))     # bochecha
        elif n == 'foxy':
            self.poly(c, ((10, 20), (16, -2), (28, 16)), dark(b), 3, wear=0)     # orelha do fundo
            self.el(c, (8, 12, 50, 54), b, 4)
            self.poly(c, ((18, 16), (26, -6), (36, 14)), b, 4, wear=0)           # orelha pontuda
            self.rr(c, (34, 28, 76, 42), b, 4, r=5)                               # focinho comprido
            self.el(c, (68, 26, 77, 34), BLK, 2)
            c.paint(c.mask('rr', self.B((36, 42, 72, 46)), 1), BLK[0])
            for x in range(40, 72, 5): self.poly(c, ((x, 41), (x + 3, 41), (x + 1.5, 46)), A.TEETH, 2, edge=False, sh=False, wear=0)
            self.eye(c.a, eye, look, (40, 20, 52, 31), 'only' if eye != 'glow' else 'white'); self.brow(c, brow, 38, 52, 19)
            c.paint(c.line_mask([self.B((36, 17)), self.B((54, 16))], 2), BLK[0])   # tapa-olho levantado
            self.rr(c, (36, 10, 46, 17), BLK, 2, r=2)
        if dmg:
            c.paint(c.line_mask([self.B(p) for p in ((24, 22), (30, 34), (27, 44))], 1), BLK[0]); x, y = self.K(26), self.K(30); c.a[y:y + 4, x:x + 3] = MET[1]
        return self.done(c)

    @functools.lru_cache(None)
    def jaw(self, broken=0):
        n = self.n; c = self.cv(40, 18)
        if n == 'chica':
            self.poly(c, ((0, 0), (32, 4), (0, 12)), self.p['nose'], 2, wear=0)
            if broken: c.a[:, self.K(18):] = 0
        elif n in ('nightmare', 'foxy'):
            R = self.p['body']; self.rr(c, (0, 0, 34, 10), R, 2, r=3)
            for x in range(4, 32, 5): self.poly(c, ((x, 1), (x + 3, 1), (x + 1.5, -7 if n == 'nightmare' else -4)), A.TEETH, 2, edge=False, sh=False, wear=0)
        else:
            self.rr(c, (0, 0, 33, 12), self.p['belly'], 2, r=4)
            for x in range(6, 30, 4): c.a[self.K(1):self.K(3), self.K(x):self.K(x) + 2] = WH
        return self.done(c)

    @functools.lru_cache(None)
    def ear(self, f, torn=0):
        c = self.cv(16, 40); b = dark(self.p['body']) if f else self.p['body']
        if torn: return None
        self.rr(c, (2, 2, 13, 38), b, 3, r=6)
        if not f: self.rr(c, (5, 8, 10, 32), self.p['belly'], 2, r=3, edge=False)
        return self.done(c)

    # ---------- montagem ----------
    def build(self):
        P = {}; K = self.K
        def add(n, img, pivot, parent, at, z):
            if img is not None: P[n] = dict(img=img, pivot=(K(pivot[0]), K(pivot[1])), parent=parent, at=None if at is None else (K(at[0]), K(at[1])), z=z)
        add('pelvis', self.pelvis(), (24, 13), None, None, 6)
        add('torso', self.torso(), (30, 64), 'pelvis', (24, 8), 10)
        add('head', self.head(), (30, 58), 'torso', (36, 7), 12)
        jy = {'chica': (40, 42), 'foxy': (36, 44), 'nightmare': (38, 50)}.get(self.n, (40, 46))
        add('jaw', self.jaw(), (2, 3), 'head', jy, 11)
        if self.n in ('freddy', 'nightmare'): add('hat', self.hat(), (15, 28), 'head', (30, 16), 13)
        if self.n == 'bonnie':
            add('ear_f', self.ear(1), (7, 36), 'head', (20, 14), 9); add('ear_n', self.ear(0), (7, 36), 'head', (28, 14), 14)
        for s, f, z in (('n', 0, 15), ('f', 1, 0)):
            add('ua_' + s, self.limb(22, 40, f, 'uarm'), (11, 7), 'torso', (30 if s == 'n' else 26, 18), z)
            add('fa_' + s, self.limb(20, 38, f, 'farm'), (10, 5), 'ua_' + s, (11, 34), z + 1)
            if self.n == 'foxy' and s == 'n': add('hd_n', self.hand(0), (10, 3), 'fa_n', (10, 32), z + 2)
            else: add('hd_' + s, self.hand(f), (10, 5), 'fa_' + s, (10, 32), z + 2)
            zl = 7 if s == 'n' else 3
            add('th_' + s, self.limb(26, 42, f, 'thigh'), (13, 7), 'pelvis', (24 if s == 'n' else 20, 16), zl)
            add('sh_' + s, self.limb(24, 40, f, 'shin'), (12, 5), 'th_' + s, (13, 36), zl + 1)
            add('ft_' + s, self.foot(f), (12, 5), 'sh_' + s, (12, 34), zl + 2)
        pr = self.prop()
        if pr is not None:
            if self.n == 'freddy': add('prop', pr, (8, 22), 'hd_n', (14, 8), 18)
            else: add('prop', pr, (10, 22), 'hd_n', (12, 4), 18)
        return Rig(P, 'pelvis', size=(K(230), K(260)))

    def render(self, pose, expr=None, xy=None):
        e = expr or {}; sw = {'head': self.head(e.get('eye', 'open'), e.get('brow', 0), e.get('look', 0), e.get('dmg', 0))}
        if 'prop' in self.rig.parts and e.get('noprop'): sw['prop'] = None
        if 'hat' in self.rig.parts and e.get('nohat'): sw['hat'] = None
        if e.get('jawbroken'): sw['jaw'] = self.jaw(1)
        if self.n == 'bonnie' and e.get('earless'): sw['ear_n'] = None
        k = self.k
        p2 = {n: v for n, v in pose.items() if not n.startswith('_')}
        return self.rig.render(p2, xy or (self.K(105), self.FLOOR - self.K(82) - int(pose.get('_drop', 0) * k)), swap=sw)


CAST = {n: Char(n, 1.25 if n == 'nightmare' else 1.0) for n in ('freddy', 'bonnie', 'chica', 'foxy', 'nightmare')}
