"""motor2d — motor genérico de animação 2D por camadas (PNG com transparência).

Tudo é descrito num arquivo de cena JSON (ver README.md): ativos, nós (camadas com pivô e hierarquia),
keyframes com interpolação, clipes reutilizáveis, osciladores, câmera e sons. O motor não contém arte
nem movimentos fixos: trocar parâmetros = editar o JSON.

API mínima:
    sc = Scene.load('cena.json')
    sc.frame(t)                    -> PIL.Image RGB do instante t
    sc.render('saida.mp4')         -> vídeo (FFmpeg) com áudio sincronizado
    sc.sheet('prev.png', n=16)     -> folha de prévia
"""
from __future__ import annotations
import json, math, os, subprocess, sys, tempfile, functools
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ============================================================== interpolação
def _back(k, s=1.70158): return k * k * ((s + 1) * k - s)
EASE = {
    'linear': lambda k: k,
    'step': lambda k: 0.0,                                   # segura o valor até o próximo keyframe
    'in': lambda k: k * k, 'out': lambda k: 1 - (1 - k) ** 2,
    'inout': lambda k: 3 * k * k - 2 * k ** 3,
    'in3': lambda k: k ** 3, 'out3': lambda k: 1 - (1 - k) ** 3,
    'inout3': lambda k: 4 * k ** 3 if k < .5 else 1 - (-2 * k + 2) ** 3 / 2,
    'backin': _back, 'backout': lambda k: 1 - _back(1 - k),
    'elastic': lambda k: 0 if k == 0 else 1 if k == 1 else 2 ** (-10 * k) * math.sin((k * 10 - .75) * 2 * math.pi / 3) + 1,
    'bounce': lambda k: _bounce(k),
}
def _bounce(k):
    n, d = 7.5625, 2.75
    if k < 1 / d: return n * k * k
    if k < 2 / d: k -= 1.5 / d; return n * k * k + .75
    if k < 2.5 / d: k -= 2.25 / d; return n * k * k + .9375
    k -= 2.625 / d; return n * k * k + .984375

def _lerp(a, b, k):
    if isinstance(a, (list, tuple)): return [x + (y - x) * k for x, y in zip(a, b)]
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool): return a + (b - a) * k
    return a if k < 1 else b                                   # strings / bool: troca seca

class Track:
    """Keyframes [[t, valor, ease?], ...]. O ease de um keyframe vale para o trecho que SAI dele."""
    def __init__(self, keys):
        self.k = sorted(([float(k[0]), k[1], k[2] if len(k) > 2 else 'inout'] for k in keys), key=lambda k: k[0])
        for _, _, e in self.k:
            if e not in EASE and not str(e).startswith('bezier'): raise ValueError(f'ease desconhecido: {e}')
    def __call__(self, t):
        k = self.k
        if t <= k[0][0]: return k[0][1]
        if t >= k[-1][0]: return k[-1][1]
        lo, hi = 0, len(k) - 1
        while hi - lo > 1:
            m = (lo + hi) // 2
            if k[m][0] <= t: lo = m
            else: hi = m
        a, b = k[lo], k[hi]; u = (t - a[0]) / (b[0] - a[0])
        return _lerp(a[1], b[1], _ease(a[2], u))
    @property
    def span(self): return self.k[0][0], self.k[-1][0]

@functools.lru_cache(None)
def _bez(spec):   # 'bezier:x1,y1,x2,y2' (CSS cubic-bezier)
    x1, y1, x2, y2 = map(float, spec.split(':')[1].split(','))
    def f(u):
        lo, hi = 0., 1.
        for _ in range(30):
            s = (lo + hi) / 2; x = 3 * (1 - s) ** 2 * s * x1 + 3 * (1 - s) * s * s * x2 + s ** 3
            lo, hi = (s, hi) if x < u else (lo, s)
        s = (lo + hi) / 2; return 3 * (1 - s) ** 2 * s * y1 + 3 * (1 - s) * s * s * y2 + s ** 3
    return f
def _ease(name, u): return _bez(name)(u) if str(name).startswith('bezier') else EASE[name](u)

# ============================================================== matrizes 2D (3x3 afim)
def M_T(x, y): return np.array([[1, 0, x], [0, 1, y], [0, 0, 1.]])
def M_R(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
def M_S(sx, sy): return np.array([[sx, 0, 0], [0, sy, 0], [0, 0, 1.]])

# ============================================================== nós
PROPS = dict(x=0., y=0., rot=0., sx=1., sy=1., scale=1., alpha=1., z=0., visible=True, image=None,
             tint=None, brightness=1., skx=0.)
class Node:
    def __init__(self, name, d):
        self.name = name; self.parent = d.get('parent'); self.pivot = tuple(d.get('pivot', (0, 0)))
        self.inherit_alpha = d.get('inherit_alpha', True)
        self.base = dict(PROPS); self.base.update({k: v for k, v in d.items() if k in PROPS})
        self.blend = d.get('blend', 'normal')                 # normal | add
        self.smooth = d.get('smooth', None)                   # None = usa o padrão da cena

# ============================================================== cena
class Scene:
    def __init__(self, data, root='.'):
        self.d = data; self.root = root
        o = data.get('output', {})
        self.W, self.H = o.get('size', (1080, 1920)); self.fps = o.get('fps', 24); self.dur = float(o.get('duration', 5))
        self.px = int(o.get('pixel_scale', 1))               # >1: renderiza em baixa resolução e amplia sem blur
        self.smooth = o.get('smooth', self.px == 1)           # rotação com bilinear (False = vizinho mais próximo)
        self.bg = tuple(o.get('background', (0, 0, 0)))
        self.markers = {k: float(v) for k, v in data.get('markers', {}).items()}
        self.assets = {}; self._load_assets(data.get('assets', {}))
        self.nodes = {n: Node(n, v) for n, v in data.get('nodes', {}).items()}
        self._check_tree()
        self.tracks = {}                                      # 'no.prop' -> Track (linha do tempo principal)
        for key, keys in data.get('tracks', {}).items(): self.tracks[key] = Track(self._tkeys(keys))
        self.clips = {n: dict(c, tracks={k: Track(self._tkeys(v)) for k, v in c['tracks'].items()}) for n, c in data.get('clips', {}).items()}
        self.uses = data.get('timeline', [])                  # instâncias de clipes
        self.osc = data.get('oscillators', [])
        self.cam = {k: Track(self._tkeys(v)) for k, v in data.get('camera', {}).items()}
        self.shakes = data.get('shake', [])
        self.overlays = data.get('overlays', [])
        self.sounds = self._collect_sounds()

    # ---------------- carregamento
    @classmethod
    def load(cls, path):
        with open(path, encoding='utf-8') as f: data = json.load(f)
        return cls(data, os.path.dirname(os.path.abspath(path)))
    def _p(self, rel): return rel if os.path.isabs(rel) else os.path.join(self.root, rel)
    def _load_assets(self, A):
        for name, spec in A.items():
            if isinstance(spec, str): spec = {'file': spec}
            if 'sheet' in spec:                               # spritesheet em grade: gera name#0, name#1...
                im = Image.open(self._p(spec['file'])).convert('RGBA'); fw, fh = spec['sheet']
                k = 0
                for y in range(0, im.height - fh + 1, fh):
                    for x in range(0, im.width - fw + 1, fw): self.assets[f'{name}#{k}'] = im.crop((x, y, x + fw, y + fh)); k += 1
                self.assets[name] = self.assets[f'{name}#0']
            else:
                self.assets[name] = Image.open(self._p(spec['file'])).convert('RGBA')
    def _check_tree(self):
        for n, nd in self.nodes.items():
            if nd.parent and nd.parent not in self.nodes: raise ValueError(f'nó "{n}": pai "{nd.parent}" não existe')
            seen, p = {n}, nd.parent
            while p:
                if p in seen: raise ValueError(f'ciclo na hierarquia em "{n}"')
                seen.add(p); p = self.nodes[p].parent
            img = nd.base.get('image')
            if img and img not in self.assets: raise ValueError(f'nó "{n}": imagem "{img}" não está em assets')
    def _t(self, v):                                          # tempo numérico ou "marcador" ou "marcador+0.2"
        if isinstance(v, (int, float)): return float(v)
        s = str(v); off = 0.
        for sep in ('+', '-'):
            if sep in s[1:]:
                i = s.rindex(sep); off = float(s[i:]); s = s[:i]; break
        if s not in self.markers: raise ValueError(f'marcador desconhecido: {s}')
        return self.markers[s] + off
    def _tkeys(self, keys): return [[self._t(k[0])] + [v for v in k[1:] if not isinstance(v, dict)] for k in keys]

    # ---------------- som
    def _collect_sounds(self):
        out = []
        for s in self.d.get('sounds', []):
            out.append(dict(file=self._p(s['file']), t=self._t(s['t']), gain=s.get('gain', 1.), fade_in=s.get('fade_in', 0), fade_out=s.get('fade_out', 0),
                            loop_until=self._t(s['loop_until']) if 'loop_until' in s else None))
        for key, keys in self.d.get('tracks', {}).items():   # keyframe com "sfx": dispara som no instante do keyframe
            for k in keys:
                if isinstance(k[-1], dict) and 'sfx' in k[-1]: out.append(dict(file=self._p(k[-1]['sfx']), t=self._t(k[0]), gain=k[-1].get('gain', 1.), fade_in=0, fade_out=0, loop_until=None))
        for u in self.uses:                                   # sons declarados dentro de clipes, repetidos a cada ciclo
            c = self.clips[u['clip']]; t0 = self._t(u['start']); t1 = self._t(u.get('end', t0 + c.get('duration', 1)))
            sp = u.get('speed', 1.); dur = c.get('duration', 1.)
            for s in c.get('sounds', []):
                n = 0
                while True:
                    ts = t0 + (n * dur + s['t']) / sp
                    if ts >= t1 or (n and not c.get('loop')): break
                    out.append(dict(file=self._p(s['file']), t=ts, gain=s.get('gain', 1.) * u.get('weight', 1.), fade_in=0, fade_out=0, loop_until=None)); n += 1
        return sorted(out, key=lambda s: s['t'])

    # ---------------- avaliação de propriedades
    def props(self, t):
        P = {n: dict(nd.base) for n, nd in self.nodes.items()}
        def setv(key, v, mode='set', w=1.):
            n, prop = key.split('.', 1)
            if n not in P: raise ValueError(f'trilha "{key}": nó desconhecido')
            if mode == 'add': P[n][prop] = _lerp(P[n][prop], _add(P[n][prop], v), w) if w != 1 else _add(P[n][prop], v)
            else: P[n][prop] = _lerp(P[n][prop], v, w) if w != 1 else v
        for key, tr in self.tracks.items(): setv(key, tr(t))
        for u in self.uses:
            t0 = self._t(u['start']); c = self.clips[u['clip']]; dur = c.get('duration', 1.)
            t1 = self._t(u['end']) if 'end' in u else t0 + dur / u.get('speed', 1.)
            if not (t0 <= t < t1): continue
            lt = (t - t0) * u.get('speed', 1.)
            lt = lt % dur if c.get('loop') else min(lt, dur)
            fi, fo = u.get('fade_in', 0), u.get('fade_out', 0)       # mistura suave entre clipes
            w = u.get('weight', 1.) * (min(1, (t - t0) / fi) if fi else 1) * (min(1, (t1 - t) / fo) if fo else 1)
            pre = u.get('target', '')
            for key, tr in c['tracks'].items(): setv(pre + key, tr(lt), u.get('mode', c.get('mode', 'set')), w)
        for o in self.osc:                                    # oscilação procedural (respiração, tremor, flutuar)
            a, b = self._t(o.get('start', 0)), self._t(o.get('end', 1e9))
            if a <= t < b:
                v = o['amp'] * math.sin(2 * math.pi * (o.get('freq', 1) * t + o.get('phase', 0)))
                if o.get('noise'): v += o['noise'] * _vnoise(t * o.get('freq', 1) * 3 + o.get('phase', 0) * 17)
                setv(o['target'], v, 'add')
        return P

    def world(self, P):
        cache = {}
        def M(n):
            if n in cache: return cache[n]
            p, nd = P[n], self.nodes[n]
            sc = p['scale']; m = M_T(p['x'], p['y']) @ M_R(p['rot']) @ M_S(p['sx'] * sc, p['sy'] * sc)
            if p['skx']: m = m @ np.array([[1, math.tan(math.radians(p['skx'])), 0], [0, 1, 0], [0, 0, 1.]])
            m = m @ M_T(-nd.pivot[0], -nd.pivot[1])
            if nd.parent: m = M(nd.parent) @ m   # filho: x,y = onde o pivô dele fica na imagem do pai
            cache[n] = m; return m
        return {n: M(n) for n in self.nodes}

    def point(self, t, node, local=(0, 0)):
        """Posição no mundo de um ponto local de um nó (ex.: mão, olho) — útil para encaixar efeitos e contatos."""
        P = self.props(t); m = self.world(P)[node]; v = m @ np.array([local[0], local[1], 1.]); return float(v[0]), float(v[1])

    # ---------------- câmera
    def camera(self, t):
        c = {k: tr(t) for k, tr in self.cam.items()}
        x, y = c.get('x', self.W / 2), c.get('y', self.H / 2); z = c.get('zoom', 1.); r = c.get('rot', 0.)
        for s in self.shakes:
            dt = t - self._t(s['t'])
            if 0 <= dt < s.get('dur', .4):
                a = s.get('amp', 8) * (1 - dt / s.get('dur', .4)) ** 2; x += a * _vnoise(t * 40); y += a * _vnoise(t * 40 + 9.1)
        return x, y, z, r

    # ---------------- render de um quadro
    def frame(self, t, debug=False):
        W, H = self.W // self.px, self.H // self.px
        cx, cy, z, r = self.camera(t)
        V = M_T(W / 2, H / 2) @ M_R(-r) @ M_S(z / self.px, z / self.px) @ M_T(-cx, -cy)
        P = self.props(t); Wm = self.world(P)
        canvas = Image.new('RGBA', (W, H), self.bg + (255,))
        alpha = {}
        def A(n):
            if n in alpha: return alpha[n]
            nd = self.nodes[n]; a = P[n]['alpha'] * (A(nd.parent) if nd.parent and nd.inherit_alpha else 1); alpha[n] = a; return a
        order = sorted(self.nodes, key=lambda n: (P[n]['z'], list(self.nodes).index(n)))
        for n in order:
            p = P[n]; img = p['image']
            if not p['visible'] or not img or A(n) <= 0.003: continue
            src = self.assets[img]
            if p['tint'] or p['brightness'] != 1: src = _color(src, p['tint'], p['brightness'])
            sm = self.nodes[n].smooth if self.nodes[n].smooth is not None else self.smooth
            _blit(canvas, src, V @ Wm[n], A(n), sm, self.nodes[n].blend)
        for o in self.overlays: _overlay(canvas, o, t, self)
        if debug:
            d = ImageDraw.Draw(canvas)
            for n in order:
                m = V @ Wm[n] @ M_T(*self.nodes[n].pivot); x, y = m[0, 2], m[1, 2]
                d.line([x - 4, y, x + 4, y], fill=(255, 0, 255)); d.line([x, y - 4, x, y + 4], fill=(255, 0, 255))
                d.text((x + 3, y + 2), n, fill=(255, 255, 0))
        out = canvas.convert('RGB')
        if self.px > 1: out = out.resize((W * self.px, H * self.px), Image.NEAREST)
        return out

    # ---------------- saídas
    def mix_audio(self, path, sr=48000):
        from scipy.io import wavfile
        N = int(self.dur * sr); buf = np.zeros((N, 2), np.float32)
        for s in self.sounds:
            x = _read_wav(s['file'], sr)
            if s['loop_until'] is not None:
                need = int((s['loop_until'] - s['t']) * sr); x = np.tile(x, (need // len(x) + 1, 1))[:need]
            x = x * s['gain']; n = len(x)
            if s['fade_in']: k = min(n, int(s['fade_in'] * sr)); x[:k] *= np.linspace(0, 1, k)[:, None]
            if s['fade_out']: k = min(n, int(s['fade_out'] * sr)); x[n - k:] *= np.linspace(1, 0, k)[:, None]
            i = int(s['t'] * sr)
            if i >= N: continue
            x = x[max(0, -i):]; i = max(0, i); m = min(len(x), N - i); buf[i:i + m] += x[:m]
        peak = float(np.abs(buf).max() or 1); buf = buf / max(1., peak / .95)
        wavfile.write(path, sr, buf)
        return path

    def _encode(self, out, i0, i1, crf=18):
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{self.W}x{self.H}', '-r', str(self.fps),
                              '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(i0, i1): p.stdin.write(self.frame(i / self.fps).tobytes())
        p.stdin.close()
        if p.wait(): raise RuntimeError('ffmpeg falhou')

    def render(self, out, jobs=None, crf=18, scene_path=None):
        nf = int(round(self.dur * self.fps)); jobs = jobs or min(8, os.cpu_count() or 1)
        tmp = tempfile.mkdtemp(prefix='motor2d_'); parts = []
        if jobs > 1 and scene_path:
            step = (nf + jobs - 1) // jobs; spans = [(k * step, min(nf, (k + 1) * step)) for k in range(jobs) if k * step < nf]
            parts = [os.path.join(tmp, f'p{k}.mp4') for k in range(len(spans))]
            with ProcessPoolExecutor(len(spans)) as ex:
                list(ex.map(_render_part, [scene_path] * len(spans), parts, [a for a, _ in spans], [b for _, b in spans], [crf] * len(spans)))
        else:
            parts = [os.path.join(tmp, 'p0.mp4')]; self._encode(parts[0], 0, nf, crf)
        lst = os.path.join(tmp, 'l.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst]
        if self.sounds:
            wav = self.mix_audio(os.path.join(tmp, 'a.wav'))
            cmd += ['-i', wav, '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5,alimiter=limit=0.84', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', out]
        else: cmd += ['-c', 'copy', out]
        subprocess.run(cmd, check=True)
        return out

    def sheet(self, out, times=None, n=12, cols=6, width=270, debug=False):
        times = times if times else [self.dur * (k + .5) / n for k in range(n)]
        h = int(width * self.H / self.W); rows = (len(times) + cols - 1) // cols
        S = Image.new('RGB', (cols * width, rows * (h + 18)), (20, 20, 24)); d = ImageDraw.Draw(S)
        for k, t in enumerate(times):
            im = self.frame(t, debug).resize((width, h), Image.NEAREST); x, y = (k % cols) * width, (k // cols) * (h + 18)
            S.paste(im, (x, y + 18)); d.text((x + 4, y + 3), f't={t:.2f}s', fill=(255, 220, 120))
        S.save(out); return out

    def gif(self, out, t0=0, t1=None, fps=12, width=360):
        t1 = self.dur if t1 is None else t1; fr = []
        for k in range(int((t1 - t0) * fps)):
            im = self.frame(t0 + k / fps); fr.append(im.resize((width, int(width * im.height / im.width)), Image.NEAREST))
        fr[0].save(out, save_all=True, append_images=fr[1:], duration=int(1000 / fps), loop=0); return out

def _render_part(scene_path, out, a, b, crf):
    Scene.load(scene_path)._encode(out, a, b, crf)

# ============================================================== utilidades de imagem
def _add(a, b):
    if isinstance(a, (list, tuple)): return [x + y for x, y in zip(a, b)]
    if isinstance(a, bool) or a is None: return b
    return a + b

def _vnoise(x):   # ruído suave 1D determinístico em [-1, 1]
    i = math.floor(x); f = x - i; u = f * f * (3 - 2 * f)
    h = lambda n: (math.sin(n * 127.1) * 43758.5453) % 1 * 2 - 1
    return h(i) * (1 - u) + h(i + 1) * u

@functools.lru_cache(maxsize=4096)
def _color_cached(key, tint, br):
    src = _COLOR_SRC[key]; a = np.asarray(src).astype(np.float32)
    if tint: a[..., :3] *= np.array(tint[:3], np.float32) / 255.
    a[..., :3] *= br
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
_COLOR_SRC = {}
def _color(src, tint, br):
    _COLOR_SRC[id(src)] = src; return _color_cached(id(src), tuple(tint) if tint else None, round(float(br), 3))

def _blit(canvas, src, M, alpha, smooth, blend):
    """Desenha src com a matriz afim M (origem da imagem -> tela), recortando ao retângulo envolvente."""
    w, h = src.size
    pts = M @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1.]])
    x0, y0 = math.floor(pts[0].min()), math.floor(pts[1].min()); x1, y1 = math.ceil(pts[0].max()), math.ceil(pts[1].max())
    X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(canvas.width, x1), min(canvas.height, y1)
    if X1 <= X0 or Y1 <= Y0: return
    if abs(np.linalg.det(M[:2, :2])) < 1e-9: return
    inv = np.linalg.inv(M @ np.eye(3)) @ M_T(X0, Y0)          # tela (relativa ao recorte) -> imagem
    exact = np.allclose(M[:2, :2], np.round(M[:2, :2])) and abs(M[0, 1]) < 1e-9 and abs(M[1, 0]) < 1e-9
    rs = Image.NEAREST if (exact or not smooth) else Image.BILINEAR
    piece = src.transform((X1 - X0, Y1 - Y0), Image.AFFINE, tuple(inv[:2].flatten()), resample=rs)
    if alpha < 0.999:
        a = np.asarray(piece).copy(); a[..., 3] = (a[..., 3] * alpha).astype(np.uint8); piece = Image.fromarray(a)
    if blend == 'add':
        base = np.asarray(canvas.crop((X0, Y0, X1, Y1))).astype(np.int32); p = np.asarray(piece).astype(np.int32)
        base[..., :3] = np.minimum(255, base[..., :3] + p[..., :3] * p[..., 3:4] // 255)
        canvas.paste(Image.fromarray(base.astype(np.uint8)), (X0, Y0))
    else:
        canvas.alpha_composite(piece, (X0, Y0))

@functools.lru_cache(None)
def _font(path, size):
    try: return ImageFont.truetype(path, size)
    except Exception: return ImageFont.load_default()

def _overlay(canvas, o, t, sc):
    """Camadas fixas na tela (HUD, marca d'água, textos), desenhadas depois da câmera."""
    a, b = sc._t(o.get('start', 0)), sc._t(o.get('end', 1e9))
    if not (a <= t < b): return
    px = sc.px
    if o['type'] == 'text':
        txt = o['text']
        if 'values' in o:                                     # texto animado: {"values": Track de números} -> formata
            txt = txt.format(v=Track(sc._tkeys(o['values']))(t))
        f = _font(sc._p(o['font']) if o.get('font') else '', max(1, o.get('size', 32) // px))
        lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        col = tuple(o.get('color', (255, 255, 255))) + (int(255 * o.get('opacity', 1)),)
        d.text((o['x'] // px, o['y'] // px), txt, font=f, fill=col, anchor=o.get('anchor', 'la'),
               stroke_width=o.get('stroke', 0) // px, stroke_fill=tuple(o.get('stroke_color', (0, 0, 0))) + (col[3],))
        canvas.alpha_composite(lay)
    elif o['type'] == 'image':
        im = sc.assets[o['image']]
        if px > 1: im = im.resize((max(1, im.width // px), max(1, im.height // px)), Image.NEAREST)
        if o.get('opacity', 1) < 1:
            q = np.asarray(im).copy(); q[..., 3] = (q[..., 3] * o['opacity']).astype(np.uint8); im = Image.fromarray(q)
        canvas.alpha_composite(im, (o['x'] // px, o['y'] // px))
    elif o['type'] == 'bar':                                  # barra de valor (vida, energia) com Track 0..1
        v = max(0., min(1., Track(sc._tkeys(o['values']))(t))); x, y, w, h = [q // px for q in o['rect']]
        d = ImageDraw.Draw(canvas); d.rectangle([x, y, x + w, y + h], fill=tuple(o.get('back', (30, 30, 30))))
        if o.get('reverse'): d.rectangle([x + w - int(w * v), y, x + w, y + h], fill=tuple(o.get('color', (60, 220, 90))))
        else: d.rectangle([x, y, x + int(w * v), y + h], fill=tuple(o.get('color', (60, 220, 90))))
    elif o['type'] == 'fade':                                 # tela preta/branca com Track de opacidade
        v = Track(sc._tkeys(o['values']))(t)
        if v > 0: canvas.alpha_composite(Image.new('RGBA', canvas.size, tuple(o.get('color', (0, 0, 0))) + (int(255 * min(1, v)),)))

def _read_wav(path, sr):
    from scipy.io import wavfile
    r, x = wavfile.read(path)
    if x.dtype.kind == 'i': x = x.astype(np.float32) / np.iinfo(x.dtype).max
    elif x.dtype.kind == 'u': x = (x.astype(np.float32) - 128) / 128
    x = x.astype(np.float32)
    if x.ndim == 1: x = np.stack([x, x], 1)
    x = x[:, :2]
    if r != sr:
        n = int(len(x) * sr / r); i = np.linspace(0, len(x) - 1, n)
        x = np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in range(2)], 1).astype(np.float32)
    return x
