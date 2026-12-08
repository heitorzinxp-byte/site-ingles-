# NightmareRig: monta as peças (nightmare.rig.json) com hierarquia pai/filho e pivôs reais.
# Controles: play(nome, t), set_jaw_open(0..1), set_position(x,y), set_scale(k), set_facing(+1/-1), render().
import json, math, os, functools
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))
MAN = json.load(open(os.path.join(H, "nightmare.rig.json")))
@functools.lru_cache(None)
def _img(n): return Image.open(os.path.join(H, MAN["parts"][n]["file"])).convert("RGBA")
@functools.lru_cache(maxsize=20000)
def _rot(n, ang, sy):
    im = _img(n); px, py = MAN["parts"][n]["pivot_local"]
    if sy != 1: im = im.resize((im.width, max(1, round(im.height * sy))), Image.NEAREST); py = py * sy
    if abs(ang) < .5: return im, px, py
    P = int(math.hypot(im.width, im.height)) * 2 + 4; cv = Image.new("RGBA", (P, P)); cv.paste(im, (P // 2 - round(px), P // 2 - round(py)))
    return cv.rotate(-ang, resample=Image.NEAREST, center=(P // 2, P // 2)), P // 2, P // 2
OFF = (32, 12); CW, CH = 256, 280; FEET = (MAN["feet"][0] + OFF[0], MAN["feet"][1] + OFF[1])
class NightmareRig:
    def __init__(self): self.pose = {}; self.jaw = 0.; self.pos = (0, 0); self.scale = 1; self.facing = 1; self.eye = "normal"; self.look = 0
    def set_jaw_open(self, v): self.jaw = max(0., min(1., v))
    def set_position(self, x, y): self.pos = (x, y)
    def set_scale(self, k): self.scale = int(max(1, round(k)))  # só múltiplos inteiros (pixel perfect)
    def set_facing(self, f): self.facing = 1 if f >= 0 else -1
    def play(self, name, t, **kw):
        from anims import ANIMS
        self.pose, jaw = ANIMS[name](t, **kw); self.set_jaw_open(jaw)
    def world(self):
        """Transformação de cada peça: (x, y, ângulo) do pivô em coords do canvas."""
        T = {"root": (0., 0., 0.)}; out = {}
        def get(n):
            if n in out: return out[n]
            p = MAN["parts"][n]; par = p["parent"]; ang, dx, dy = self.pose.get(n, (0, 0, 0))
            if n in ("jaw_lower",): dy += self.jaw * 15
            if n in ("eye_L", "eye_R"): dx += self.look
            if par == "root": px, py, pa = 0., 0., 0.; ox, oy = p["pivot_global"]; rx, ry = MAN["feet"]; ox, oy = ox - rx, oy - ry
            else:
                px, py, pa = get(par); pp = MAN["parts"][par]["pivot_global"]; ox, oy = p["pivot_global"][0] - pp[0], p["pivot_global"][1] - pp[1]
            ox += dx; oy += dy; c, s = math.cos(math.radians(pa)), math.sin(math.radians(pa))
            out[n] = (px + ox * c - oy * s, py + ox * s + oy * c, pa + ang); return out[n]
        for n in MAN["order"]: get(n)
        return out
    def render(self):
        cv = Image.new("RGBA", (CW, CH)); W = self.world()
        for n in MAN["order"]:
            if n.startswith("eye") and self.eye == "off": continue
            x, y, a = W[n]; sy = 1 - .25 * self.jaw if n == "mouth_interior" else 1
            if n == "mouth_interior": sy = 1
            im, px, py = _rot(n, round(a), sy)
            if n.startswith("eye") and self.eye == "narrow": im = im.crop((0, 1, im.width, im.height - 1)); py -= 1
            cv.alpha_composite(im, (round(FEET[0] + x - px), round(FEET[1] + y - py)))
        if self.facing < 0: cv = cv.transpose(Image.FLIP_LEFT_RIGHT)
        if self.scale > 1: cv = cv.resize((CW * self.scale, CH * self.scale), Image.NEAREST)
        return cv
    def eye_points(self):
        W = self.world(); return [(FEET[0] + W[n][0], FEET[1] + W[n][1]) for n in ("eye_L", "eye_R")]
