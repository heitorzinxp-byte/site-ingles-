"""Rig 2D hierárquico em pixel art (pai -> filho), rotação NEAREST em ângulos inteiros, sem escala fracionada.
Cada peça: imagem RGBA, pivô (no próprio PNG), pai, ponto de encaixe (no PNG do pai), z.
pose = {peça: ângulo em graus (positivo = horário na tela)}; root = (x, y) do pivô da peça raiz no canvas."""
import math, functools
from PIL import Image


class Rig:
    def __init__(self, parts, root, size=(200, 230)):
        self.parts = parts      # nome -> dict(img, pivot, parent, at, z)
        self.root = root
        self.size = size

    def transforms(self, pose, root_xy):
        T = {}
        def get(n):
            if n in T: return T[n]
            p = self.parts[n]; a = pose.get(n, 0.)
            if p['parent'] is None:
                T[n] = (root_xy[0], root_xy[1], a); return T[n]
            px, py, pa = get(p['parent'])
            pp = self.parts[p['parent']]
            dx, dy = p['at'][0] - pp['pivot'][0], p['at'][1] - pp['pivot'][1]
            r = math.radians(pa); c, s = math.cos(r), math.sin(r)
            T[n] = (px + dx * c - dy * s, py + dx * s + dy * c, pa + a); return T[n]
        for n in self.parts: get(n)
        return T

    def render(self, pose, root_xy=None, swap=None):
        root_xy = root_xy or (self.size[0] // 2, self.size[1] - 40)
        T = self.transforms(pose, root_xy)
        out = Image.new('RGBA', self.size)
        order = sorted(self.parts, key=lambda n: self.parts[n]['z'])
        for n in order:
            p = self.parts[n]; img = (swap or {}).get(n, p['img'])
            if img is None: continue
            x, y, a = T[n]
            im, ox, oy = _rot(img, p['pivot'], int(round(a)))
            out.alpha_composite(im, (int(round(x - ox)), int(round(y - oy))))
        return out

    def point(self, pose, part, local, root_xy=None):
        """posição no canvas de um ponto local de uma peça (para mãos segurarem objetos, contatos, olhos)"""
        root_xy = root_xy or (self.size[0] // 2, self.size[1] - 40)
        x, y, a = self.transforms(pose, root_xy)[part]; p = self.parts[part]
        dx, dy = local[0] - p['pivot'][0], local[1] - p['pivot'][1]
        r = math.radians(a); return (x + dx * math.cos(r) - dy * math.sin(r), y + dx * math.sin(r) + dy * math.cos(r))


_cache = {}
def _rot(img, pivot, ang):
    key = (id(img), ang)
    if key in _cache: return _cache[key]
    if ang == 0:
        r = (img, pivot[0], pivot[1])
    else:
        P = int(math.hypot(img.width, img.height)) * 2 + 4
        cv = Image.new('RGBA', (P, P)); cv.paste(img, (P // 2 - pivot[0], P // 2 - pivot[1]))
        r = (cv.rotate(-ang, resample=Image.NEAREST, center=(P // 2, P // 2)), P // 2, P // 2)
    _cache[key] = r
    return r


def sm(a): a = min(1., max(0., a)); return a * a * (3 - 2 * a)
def lerp_pose(a, b, k): return {n: a.get(n, 0) + (b.get(n, 0) - a.get(n, 0)) * k for n in set(a) | set(b)}
