# FNAF — NIGHTMARE: BOSS FIGHT (50 s, 30 fps, 1080x1920). Timeline determinística.
import math, random, functools, sys, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, ".."); sys.path[:0] = [os.path.join(R, p) for p in ("fvf", "gfg")]
from chars import freddy as _fr, foxy as _fx
from chars4 import classic as _cl
FPS, DUR, W, HH = 30, 50.0, 520, 1000
FONT = os.path.join(R, "voz", "Silk-Bold.ttf"); F = lambda s: ImageFont.truetype(FONT, s)
def sm(a): a = min(1, max(0, a)); return a * a * (3 - 2 * a)
def tr(K, t):  # trilha contínua com smoothstep
    if t <= K[0][0]: return K[0][1]
    for (t0, v0), (t1, v1) in zip(K, K[1:]):
        if t < t1: return v0 + (v1 - v0) * sm((t - t0) / max(1e-6, t1 - t0))
    return K[-1][1]
def st(K, t):  # trilha discreta
    v = K[0][1]
    for t0, v0 in K:
        if t >= t0: v = v0
    return v
# ---------- sprites ----------
@functools.lru_cache(maxsize=4000)
def spr(who, step, lean, crouch, jaw, tilt, arm, eyes, extra):
    if who == "freddy": return _fr(lean=lean, crouch=crouch, jaw=jaw, step=step, arm=arm, eyes=eyes, mic=extra, tilt=tilt)
    if who == "foxy": return _fx(lean=lean, crouch=crouch, jaw=jaw + 4, step=step, hook=arm, eye=eyes, tilt=tilt, run=extra)
    if who in ("bonnie", "chica"): return _cl(who, step=step, lean=lean, crouch=crouch, arm=arm, eyes=eyes, jaw=jaw, tilt=tilt, prop=extra)
    return nightmare(step, lean, crouch, jaw, tilt, arm, eyes)
PAL = np.array([[6, 6, 14], [18, 17, 38], [34, 32, 66], [58, 54, 100]], float)
def nightmare(step, lean, crouch, jaw, tilt, arm, look):
    im = _fr(lean=lean, crouch=crouch, jaw=jaw, step=step, arm=arm, eyes="off", mic=False, tilt=tilt)
    a = np.array(im).astype(float); L = a[..., :3].mean(2) / 255
    idx = np.clip((L * 4.2).astype(int), 0, 3); out = PAL[idx]; a[..., :3] = out
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    cx = 70 + lean; hx, hy = cx + tilt, 50 + crouch
    d.rectangle([hx - 16, hy + 5, hx + 16, hy + 14 + jaw], fill="#120006")
    for i in range(-15, 15, 4):
        d.polygon([(hx + i, hy + 5), (hx + i + 4, hy + 5), (hx + i + 2, hy + 10)], fill="#e8d890")
        d.polygon([(hx + i, hy + 14 + jaw), (hx + i + 4, hy + 14 + jaw), (hx + i + 2, hy + 9 + jaw)], fill="#d8c070")
    for s in (-1, 1):  # olhos: órbitas escuras + pupilas âmbar que seguem alvos (look = deslocamento)
        ex = hx + s * 10; d.ellipse([ex - 6, hy - 14, ex + 6, hy - 4], fill="#000000")
        px = ex + look + (1 if s > 0 else 0); d.rectangle([px - 2, hy - 11, px + 1, hy - 8], fill="#ffd23a"); d.point((px - 1, hy - 10), fill="#ffffff")
        d.line([ex - 7, hy - 17 - s * 0, ex + 7, hy - 15 + (s * -2 if s else 0)], fill="#05050c", width=2)
    # garras
    for (x, y) in ((cx - 52, 74 + crouch) if arm == 1 else (cx - 18, 112 + crouch), (cx + 52, 74 + crouch) if arm == 1 else (cx + 56, 100 + crouch) if arm == 2 else (cx + 36, 130 + crouch)):
        for k in (-5, 0, 5): d.polygon([(x + k - 1, y), (x + k + 2, y), (x + k, y + 7)], fill="#cfc6a0")
    return im.resize((168, 240), Image.NEAREST)
# ---------- personagens: trilhas ----------
C = {}
def ch(name, **kw): C[name] = kw
TEAMY = 780
ch("bonnie", x=[(0, 160), (1, 170), (5.85, 170), (6.05, 210), (6.45, 210), (6.65, 150), (9.35, 150), (9.6, 128), (10.2, 128), (10.6, 165), (13.55, 165), (13.8, 110), (24.2, 110), (24.8, 125), (28.3, 125), (28.9, 140), (31.4, 140), (31.6, 100), (36.8, 100), (37.6, 160), (39.4, 160), (39.6, 130), (40.8, 130), (41.6, 150), (42.55, 150), (42.8, 95), (43.8, 95), (44.4, 115), (45.7, 115), (46.5, 168), (46.75, 150), (48.1, 150), (48.6, 205)],
   y=[(0, 950), (0.999, 950), (1.0, TEAMY)], rot=[(0, 0), (13.6, 0), (13.8, 28), (14.2, 18), (24.2, 18), (24.8, 0), (31.5, 0), (31.65, 35), (32.4, 30), (33.6, 30), (34.2, 0), (42.55, 0), (42.8, 32), (43.8, 30), (44.4, 0)],
   crouch=[(0, 0), (5.8, 0), (5.95, 14), (6.5, 14), (6.7, 4), (7.0, 0), (9.3, 2), (9.6, 0), (13.6, 0), (13.8, 12), (24.2, 12), (24.8, 0), (31.5, 0), (31.7, 14), (33.6, 14), (34.2, 0)],
   lean=[(0, 0), (9.3, 0), (9.55, 10), (9.9, 0), (37.6, 8), (37.9, 0), (46.3, 0), (46.55, 10), (46.9, 0)],
   tilt=[(0, 0), (1.6, 2), (2.0, -1), (2.4, 2), (3.2, 0), (3.4, -5), (10.4, -5), (10.6, 4), (12.9, 4), (13.05, -6), (14.4, -6), (24.8, 3), (27.4, 3), (27.6, 0), (27.8, 4), (28.0, 2), (48.5, 4)],
   jaw=[(0, 0), (5.9, 6), (6.6, 0), (9.5, 7), (10.0, 0), (13.7, 8), (14.4, 2), (31.6, 8), (32.4, 2), (42.7, 8), (43.4, 2), (46.6, 8), (47.0, 0), (48.6, 4), (49.0, 1)],
   arm=[(0, 0), (9.35, 1), (10.0, 0), (13.8, 2), (14.6, 0), (24.1, 1), (24.8, 0), (37.5, 1), (39.5, 0), (46.3, 1), (46.9, 0), (48.4, 1)],
   mood=[(0, None), (3.3, "wow"), (4.5, "det"), (10.6, "joy"), (11.0, "det"), (12.9, "worry"), (13.7, "pain"), (24.8, "det"), (31.5, "pain"), (34.2, "det"), (42.6, "pain"), (44.4, "det"), (47.5, "joy")],
   extra=[(0, False)])
ch("chica", x=[(0, 345), (7.25, 345), (7.85, 265), (8.1, 262), (8.3, 228), (8.6, 240), (10.6, 245), (13.55, 245), (13.9, 320), (14.4, 335), (28.3, 335), (28.9, 360), (31.75, 360), (32.3, 205), (32.75, 205), (33.1, 270), (33.4, 285), (36.8, 300), (37.8, 225), (39.4, 225), (39.6, 260), (40.8, 260), (41.6, 270), (44.0, 270), (44.5, 300), (45.7, 300), (46.55, 218), (46.8, 240), (48.1, 240), (48.6, 255)],
   y=[(0, 950), (0.999, 950), (1.0, TEAMY)], rot=[(0, 0), (13.6, 0), (13.9, -24), (14.5, -14), (24.4, -14), (25.4, 0), (32.7, 0), (33.0, -40), (33.4, -70), (34.4, -70), (35.0, 0)],
   crouch=[(0, 0), (7.8, 0), (8.0, 10), (8.15, 6), (8.5, 0), (13.6, 0), (13.9, 12), (24.4, 12), (25.4, 0), (33.0, 0), (33.4, 10), (34.4, 10), (35.0, 0), (36.6, 0), (36.8, 6), (37.0, 0)],
   lean=[(0, 0), (8.1, 0), (8.3, -14), (8.7, 0), (32.0, -12), (32.4, 0), (37.6, -10), (37.9, 0), (46.3, 0), (46.55, -10), (46.9, 0)],
   tilt=[(0, 0), (1.5, -3), (2.0, 3), (2.6, -3), (3.0, 0), (3.6, -5), (10.6, -5), (10.75, -1), (10.9, -5), (11.05, -1), (13.1, 5), (14.4, 0), (27.8, 0), (27.95, -3), (28.1, 0), (28.25, -3), (28.4, 0)],
   jaw=[(0, 0), (8.2, 10), (8.8, 0), (13.8, 10), (14.5, 2), (32.3, 10), (33.4, 4), (37.8, 9), (38.3, 0), (46.5, 10), (47.0, 0), (48.0, 0), (48.2, 6), (48.4, 1), (48.6, 6), (48.8, 1), (49.0, 6), (49.2, 1)],
   arm=[(0, 0), (8.05, 1), (8.8, 0), (32.1, 1), (32.8, 2), (33.3, 0), (37.6, 1), (38.4, 0), (46.3, 1), (46.9, 0), (48.4, 2)],
   mood=[(0, None), (3.5, "wow"), (4.5, "det"), (12.9, "worry"), (13.7, "pain"), (25.4, "det"), (32.8, "pain"), (35.0, "det"), (47.5, "joy")],
   extra=[(0, True), (7.2, False)])
ch("freddy", x=[(0, 255), (11.5, 255), (12.0, 300), (14.6, 300), (15.2, 280), (23.0, 280), (23.8, 150), (24.9, 150), (25.3, 190), (28.3, 190), (28.9, 245), (36.0, 245), (40.8, 245), (41.6, 215), (45.6, 215), (46.3, 268), (46.9, 268), (47.35, 218), (47.7, 225), (48.6, 228)],
   y=[(0, 950), (0.999, 950), (1.0, TEAMY)], rot=[(0, 0)],
   crouch=[(0, 0), (12.9, 0), (13.6, 4), (14.6, 2), (15.2, 0), (34.6, 0), (35.2, 4), (36.0, 0), (47.1, 6), (47.4, 0)],
   lean=[(0, 0), (14.6, 0), (15.2, -6), (16.0, -3), (23.7, -8), (24.6, 0), (27.3, -8), (27.8, 0), (47.2, 0), (47.4, -14), (47.8, 0)],
   tilt=[(0, 0), (1.4, 0), (2.8, 0), (3.6, -7), (12.0, -7), (14.4, -6), (16.5, -3), (25.6, -4), (26.4, 0), (27.0, 6), (27.3, -7), (28.0, 0), (28.3, 5), (28.6, -5), (28.9, 0), (33.3, -7), (33.8, 7), (34.2, 3), (34.6, -6), (36.0, -6), (41.6, 0), (43.0, 6), (43.5, -5), (48.4, -3), (48.8, -6), (49.0, 3)],
   jaw=[(0, 0), (13.6, 5), (14.4, 0), (47.3, 8), (47.8, 0), (48.6, 4), (49.0, 0)],
   arm=[(0, 0), (14.7, 2), (16.3, 0), (23.7, 2), (24.8, 0), (27.0, 1), (27.3, 2), (28.0, 0), (28.3, 2), (28.9, 0), (36.0, 1), (36.8, 0), (39.3, 1), (39.9, 0), (43.0, 2), (43.6, 0), (45.0, 1), (45.6, 0), (47.15, 2), (47.7, 0)],
   mood=[(0, None), (2.8, "wow"), (4.0, "det"), (12.9, "worry"), (16.5, "det"), (25.6, "think"), (27.0, "det"), (33.0, "worry"), (34.6, "mad"), (47.8, "joy")],
   extra=[(0, True)])
ch("foxy", x=[(0, 470), (17.9, 470), (18.4, 445), (19.5, 445), (20.0, 245), (20.25, 225), (21.1, 225), (21.6, 335), (22.1, 360), (28.4, 360), (28.9, 430), (30.25, 430), (30.6, 470), (36.0, 470), (38.0, -20), (38.4, -20), (39.85, 165), (40.3, 175), (40.8, 175), (41.6, 330), (43.6, 330), (45.6, 330), (46.95, 215), (47.3, 200), (48.1, 200), (48.6, 300)],
   y=[(0, 950), (0.999, 950), (1.0, 600), (17.9, 600), (18.4, TEAMY - 10), (21.1, TEAMY - 10), (21.35, TEAMY - 40), (21.6, TEAMY - 10), (37.0, TEAMY - 10), (38.0, TEAMY - 30), (38.4, TEAMY - 30), (39.85, TEAMY - 15), (41.6, TEAMY - 10)],
   rot=[(0, 0), (21.15, 0), (21.6, 60), (22.1, 18), (28.4, 18), (28.6, 0), (30.35, 0), (30.6, 55), (31.0, 70), (35.4, 70), (36.0, 0)],
   crouch=[(0, 0), (18.4, 0), (18.8, 10), (19.5, 10), (20.0, 6), (20.4, 0), (21.6, 16), (28.4, 16), (28.6, 0), (43.6, 0), (44.0, 12), (45.6, 12), (46.0, 6), (47.4, 0)],
   lean=[(0, 0), (18.4, -6), (19.4, -12), (20.0, -16), (20.25, -18), (20.6, 0), (38.4, 10), (39.8, 16), (40.2, 0), (43.6, -8), (45.6, -10), (46.9, -18), (47.3, 0)],
   tilt=[(0, 5), (1.0, 5), (3.9, -6), (17.0, -6), (17.4, -3), (18.0, -6), (18.4, -8), (21.6, -8), (27.6, -4), (28.0, 3), (36.0, 0), (48.5, 0)],
   jaw=[(0, 0), (19.5, 0), (19.9, 10), (20.4, 2), (21.2, 12), (22.0, 3), (30.4, 12), (31.0, 3), (39.8, 12), (40.4, 2), (47.0, 12), (47.5, 4)],
   arm=[(0, 1), (17.3, 1), (18.0, 0), (18.5, 2), (20.6, 2), (20.8, 1), (21.7, 0), (28.0, 1), (28.4, 0), (30.25, 1), (30.6, 0), (38.4, 2), (40.3, 0), (43.6, 2), (47.4, 0), (48.5, 1), (48.65, 2), (48.8, 1), (48.95, 2), (49.1, 0)],
   mood=[(0, None), (3.9, "wow"), (4.5, None), (18.4, "det"), (21.6, "pain"), (28.0, "det"), (30.6, "pain"), (36.0, "det"), (48.0, "joy")],
   extra=[(0, False)])
ch("nm", x=[(0, 275), (0.999, 275), (1.0, 70), (5.6, 70), (6.0, 182), (6.55, 182), (8.3, 182), (8.65, 110), (9.6, 110), (9.9, 92), (10.4, 100), (12.9, 100), (13.3, 212), (20.0, 212), (20.3, 130), (21.2, 150), (23.0, 150), (24.0, 85), (25.8, 85), (30.1, 395), (30.8, 395), (31.2, 75), (31.8, 75), (32.75, 95), (34.6, 105), (36.0, 175), (39.8, 175), (40.3, 260), (42.2, 260), (42.5, 175), (43.2, 175), (45.0, 190), (47.4, 190), (47.8, 70)],
   y=[(0, 780), (0.999, 780), (1.0, 690), (5.6, 690), (6.0, 762), (39.8, 762), (40.3, 690), (42.2, 690), (42.5, 762), (47.4, 762), (47.8, 730)],
   rot=[(0, 0), (8.3, 0), (8.55, 16), (9.0, 6), (9.6, 0), (9.75, 18), (10.4, 0), (20.0, 0), (20.3, 22), (20.8, 0), (39.8, 0), (40.3, 70), (40.9, 70), (41.6, 25), (42.0, 0), (47.4, 0), (47.8, 85)],
   crouch=[(0, 8), (1.0, 0), (5.0, 0), (5.5, 8), (6.0, 6), (6.6, 0), (11.0, 6), (11.8, 0), (40.9, 14), (41.2, 8), (41.4, 14), (41.8, 6), (42.0, 0)],
   lean=[(0, 12), (1.0, 0), (5.0, 0), (5.5, 12), (6.0, 14), (6.6, 4), (11.0, 8), (11.8, 0), (13.4, -6), (13.7, 6), (14.2, 0)],
   tilt=[(0, 6), (1.0, 0), (2.6, 0), (3.4, 6), (11.8, 6), (12.2, -8), (12.9, 0), (15.4, 0), (16.4, 8), (19.6, 8), (20.0, 0), (33.3, 0), (34.6, 7), (45.3, 7), (45.5, -9), (45.7, 4)],
   jaw=[(0, 16), (1.0, 4), (2.6, 4), (3.2, 10), (3.6, 4), (5.5, 4), (5.9, 12), (6.3, 4), (12.0, 4), (12.2, 14), (12.35, 8), (12.5, 14), (12.65, 8), (12.8, 14), (12.95, 4), (13.5, 14), (14.0, 4), (29.5, 12), (30.0, 4), (31.3, 14), (31.8, 4), (36.4, 4), (36.6, 12), (37.0, 6), (42.0, 16), (42.6, 8), (43.0, 4), (45.3, 14), (47.4, 16), (47.6, 18)],
   arm=[(0, 1), (1.0, 0), (5.5, 2), (6.3, 0), (6.4, 2), (6.7, 0), (9.6, 1), (10.4, 0), (13.4, 1), (14.0, 0), (20.75, 2), (21.3, 0), (30.2, 2), (30.6, 0), (31.3, 2), (31.7, 0), (32.3, 1), (32.8, 0), (42.0, 1), (42.3, 2), (42.7, 0), (45.3, 1), (45.7, 0), (47.4, 1)],
   look=[(0, 0), (2.6, -3), (3.0, 3), (3.4, -1), (12.0, 0), (13.3, -2), (15.4, 2), (16.2, 3), (30.0, 0), (33.3, 3), (34.6, 2), (37.4, -3), (37.6, 3), (38.0, 0), (43.0, 3)],
   vis=[(0, 1), (1.0, 1), (2.2, 0), (2.9, 1), (12.9, 1), (13.05, 0), (13.25, 0), (13.35, 1), (24.6, 1), (25.4, 0), (25.8, 1), (29.0, 1), (30.0, 1), (30.8, 1), (30.9, 0), (31.15, 0), (31.25, 1), (47.9, 1), (48.8, 0)])
NMPOS = lambda t: (tr(C["nm"]["x"], t), tr(C["nm"]["y"], t))
def q(v, s=1): return int(round(v / s) * s)
def state(n, t):
    c = C[n]; x = tr(c["x"], t); x2 = tr(c["x"], t + 1 / 30)
    sp = abs(x2 - x) * 30; run = sp > 160
    stride = 46 if run else 30; step = math.sin(x / stride * math.pi) if sp > 8 else 0
    bob = abs(step) * (3 if run else 1.5)
    br = math.sin(t * 2.6 + hash(n) % 7) * 1.2  # respiração (nunca congelado)
    S = dict(x=x, y=tr(c["y"], t) - bob, rot=tr(c.get("rot", [(0, 0)]), t), crouch=q(tr(c.get("crouch", [(0, 0)]), t) + br), lean=q(tr(c.get("lean", [(0, 0)]), t)),
             tilt=q(tr(c.get("tilt", [(0, 0)]), t) + br * .6), jaw=max(0, q(tr(c.get("jaw", [(0, 0)]), t))), arm=st(c.get("arm", [(0, 0)]), t), step=round(step * 2) / 2,
             mood=st(c.get("mood", [(0, None)]), t), extra=st(c.get("extra", [(0, False)]), t), vis=tr(c.get("vis", [(0, 1)]), t), look=q(tr(c.get("look", [(0, 0)]), t)), run=run)
    if n == "foxy": S["extra"] = run
    return S
# ---------- eventos (impactos -> HUD/som/fx) ----------
# (t, tipo, x, y, dano_time, dano_nm)
EV = [(0.0, "hook", 260, 600, 0, 0), (5.95, "whoosh", 200, 640, 0, 0), (6.45, "whoosh", 190, 640, 0, 0), (8.3, "slam", 205, 650, 0, 9), (8.6, "table", 80, 760, 0, 0),
      (9.6, "hit", 115, 640, 0, 9), (12.2, "laugh", 100, 560, 0, 0), (12.6, "flicker", 0, 0, 0, 0), (13.05, "vanish", 100, 640, 0, 0), (13.35, "appear", 212, 620, 0, 0),
      (13.6, "hit2", 212, 640, 12, 0), (13.85, "table", 80, 760, 0, 0), (19.5, "dash", 445, 700, 0, 0), (20.0, "slam", 220, 650, 0, 18), (20.3, "table", 80, 760, 0, 0),
      (20.8, "grab", 210, 630, 0, 0), (21.6, "thud", 335, 760, 6, 0), (25.2, "flicker", 0, 0, 0, 0), (29.0, "blackout", 0, 0, 0, 0), (29.6, "eyes", 0, 0, 0, 0),
      (30.4, "hit", 425, 650, 8, 0), (30.9, "vanish", 395, 640, 0, 0), (31.25, "appear", 75, 620, 0, 0), (31.55, "hit", 115, 650, 8, 0), (31.65, "table", 80, 760, 0, 0),
      (32.3, "grab", 200, 640, 0, 0), (33.0, "thud", 270, 760, 8, 0), (34.8, "stomp", 0, 0, 0, 0), (35.4, "stomp", 0, 0, 0, 0), (36.4, "lights", 0, 0, 0, 0),
      (37.4, "glitch", 175, 640, 0, 0), (37.7, "grab", 160, 650, 0, 0), (37.9, "hit", 215, 650, 0, 10), (39.3, "signal", 0, 0, 0, 0), (39.8, "slam", 180, 650, 0, 16),
      (40.3, "thud", 260, 690, 0, 0), (42.0, "roar", 260, 560, 0, 0), (42.6, "hit", 150, 650, 12, 0), (42.75, "table", 80, 760, 0, 0), (43.6, "stomp", 0, 0, 0, 0), (44.4, "stomp", 0, 0, 0, 0),
      (45.2, "lights", 0, 0, 0, 0), (46.6, "hit2", 190, 650, 0, 12), (47.0, "slam", 205, 640, 0, 16), (47.4, "final", 200, 620, 0, 10), (47.8, "thud", 70, 730, 0, 0),
      (48.9, "chime", 0, 0, 0, 0), (49.3, "static", 0, 0, 0, 0), (49.55, "gold", 0, 0, 0, 0), (49.9, "cut", 0, 0, 0, 0)]
def hp(t):
    a, b = 100., 100.
    for e in EV:
        k = sm((t - e[0]) / .22) if t >= e[0] else 0; a -= e[4] * k; b -= e[5] * k
    return a, max(0, b)
def hp_ghost(t): return hp(max(0, t - .45))
def shake(t):
    A = {"hook": 9, "slam": 7, "hit": 5, "hit2": 6, "table": 3, "thud": 4, "final": 14, "stomp": 2, "roar": 4, "grab": 2}
    s = 0
    for i, e in enumerate(EV):
        if e[1] in A and 0 <= t - e[0] < .5: s += A[e[1]] * math.exp(-(t - e[0]) * 9)
    r = random.Random(int(t * 30)); return (r.uniform(-s, s), r.uniform(-s, s))
# ---------- luz ----------
def light(t):
    l = 1.0
    for t0, d in ((12.6, .35), (25.2, .3)):
        if t0 <= t < t0 + d: l = (.15 if int((t - t0) * 30) % 3 == 0 else .9)
    if 29.0 <= t < 29.9: l = .05
    elif 29.9 <= t < 36.4: l = .42
    elif 42.0 <= t < 45.2: l = .75
    return l
def stage_on(t): return 1 if (36.4 <= t < 42.0 or 45.2 <= t < 48.0) else 0
# ---------- cenário ----------
def build_room():
    im = Image.new("RGB", (W, HH), "#120e1a"); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 300], fill="#0d0a12")
    for y in range(300, 600, 6): d.line([0, y, W, y], fill="#2a2032" if (y // 6) % 2 else "#251c2c")
    d.rectangle([0, 540, W, 556], fill="#141018")
    for x in range(0, W, 12): d.rectangle([x, 540, x + 5, 547], fill="#c8c8c8"); d.rectangle([x + 6, 548, x + 11, 555], fill="#c8c8c8")
    d.rectangle([0, 556, W, 600], fill="#3a2a3a")
    for i in range(0, 13):  # piso xadrez
        y0 = 600 + i * 32
        for j in range(-1, 14):
            if (i + j) % 2 == 0: d.rectangle([j * 40 + (i % 2) * 0, y0, j * 40 + 39, y0 + 31], fill="#d8d4cc")
            else: d.rectangle([j * 40, y0, j * 40 + 39, y0 + 31], fill="#1a1820")
    d.rectangle([0, 600, W, 604], fill="#0a0810")
    # corredor (esq)
    d.rectangle([22, 400, 112, 600], fill="#050308"); d.rectangle([18, 396, 116, 402], fill="#3a2a3a")
    # palco
    d.rectangle([160, 330, 360, 560], fill="#3a0c18")
    for x in range(164, 360, 10): d.line([x, 330, x, 560], fill="#52121f")
    d.rectangle([150, 560, 370, 600], fill="#2a1c14"); d.rectangle([150, 560, 370, 564], fill="#5a3a24")
    for x in range(150, 370, 22): d.rectangle([x, 300, x + 8, 312], fill="#202024")  # spots
    d.rectangle([150, 296, 370, 300], fill="#303034")
    # pôsteres sem texto
    for x, c in ((390, "#3a6ab0"), (120, "#b05a2a")): d.rectangle([x, 380, x + 30, 424], fill=c); d.ellipse([x + 6, 388, x + 24, 406], fill="#e0c060"); d.rectangle([x, 380, x + 30, 424], outline="#0a0a0a")
    # pirate cove: moldura
    d.rectangle([416, 470, 516, 600], fill="#08060c"); d.rectangle([412, 464, 520, 472], fill="#5a3a24")
    return im
ROOM = build_room()
def curtain(d, t, open_):
    sw = math.sin(t * 3) * (2 + 6 * math.exp(-max(0, t - 17) * 1.5) * (t > 17))
    for side in (-1, 1):
        w = 50 * (1 - open_ * .6)
        x0 = 466 + side * 50 if side < 0 else 516 - w
        x0 = 416 if side < 0 else 516 - w
        for i in range(int(w)):
            xx = x0 + i; c = "#4a2a7a" if (i // 5) % 2 else "#3a1e62"
            off = sw * (i / w if side < 0 else 1 - i / w)
            d.line([xx + off, 472, xx + off * 1.4, 600], fill=c)
        for k in range(3): sx = x0 + 8 + k * 14; d.point([(sx + sw * .5, 500 + k * 25), (sx + 1 + sw * .5, 500 + k * 25)], fill="#f0e060")
TABLES = [(80, 800), (450, 812)]
def table_off(i, t):
    tx, _ = TABLES[i]; dx = 0; wob = 0
    for e in EV:
        if e[1] == "table" and abs(e[2] - tx) < 60 and t >= e[0]: dx -= 5; wob += 5 * math.exp(-(t - e[0]) * 6) * math.sin((t - e[0]) * 40)
    return dx, wob
def draw_table(d, i, t, front):
    x, y = TABLES[i]; dx, wob = table_off(i, t); x += dx + wob
    if not front:
        for cxo in (-40, 40):  # cadeiras (balançam e tombam)
            tip = 0
            for e in EV:
                if e[1] == "table" and abs(e[2] - TABLES[i][0]) < 60 and t >= e[0]: tip = min(1, tip + .5) * (1 - math.exp(-(t - e[0]) * 8))
            a = tip * (25 if cxo < 0 else -25) + wob * 2; ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            bx = x + cxo; P = lambda u, v: (bx + u * ca - v * sa, y - 4 + u * sa + v * ca)
            d.polygon([P(-10, -44), P(10, -44), P(10, -20), P(-10, -20)], fill="#8a2a2a"); d.line([P(-9, -20), P(-9, 0)], fill="#2a2a2a", width=2); d.line([P(9, -20), P(9, 0)], fill="#2a2a2a", width=2)
        return
    d.rectangle([x - 36, y - 30, x + 36, y - 22], fill="#e8e4dc"); d.rectangle([x - 34, y - 22, x + 34, y - 10], fill="#c8c4bc")
    d.line([x - 26, y - 10, x - 26, y], fill="#2a2a2a", width=3); d.line([x + 26, y - 10, x + 26, y], fill="#2a2a2a", width=3)
    for k, c in ((-14, "#e04080"), (12, "#40a0e0")): d.polygon([(x + k - 6, y - 30), (x + k + 6, y - 30), (x + k, y - 46 - wob)], fill=c)
def lamps(d, t, l):
    for x in (110, 260, 410):
        sw = math.sin(t * 1.3 + x) * 2; d.line([x, 0, x + sw, 220], fill="#202020"); d.polygon([(x + sw - 16, 236), (x + sw + 16, 236), (x + sw + 8, 220), (x + sw - 8, 220)], fill="#3a3a30")
        d.rectangle([x + sw - 6, 236, x + sw + 6, 240], fill="#fff2b0" if l > .6 else "#3a3420")
# ---------- partículas ----------
PK = {"slam": ("#ffd060", 14), "hit": ("#ffe080", 10), "hit2": ("#ffe080", 16), "final": ("#ffe080", 40), "thud": ("#9a9090", 12), "table": ("#b0a898", 8), "vanish": ("#2a1a4a", 22), "appear": ("#2a1a4a", 22), "glitch": ("#4a2a7a", 12)}
def particles(d, t):
    for i, e in enumerate(EV):
        if e[1] not in PK or not (0 <= t - e[0] < 1.0): continue
        col, n = PK[e[1]]; r = random.Random(i * 77); dt = t - e[0]
        for k in range(n):
            a = r.uniform(0, 6.283); v = r.uniform(60, 220) * (1.6 if e[1] == "final" else 1); life = r.uniform(.3, .9)
            if dt > life: continue
            px = e[2] + math.cos(a) * v * dt; py = e[3] + math.sin(a) * v * dt + 260 * dt * dt * (e[1] not in ("vanish", "appear", "glitch"))
            c = col if not (e[1] == "final" and k % 2) else "#3a1a5a"; s = 3 if k % 3 == 0 else 2
            d.rectangle([px, py, px + s, py + s], fill=c)
        if e[1] == "final":  # névoa escura
            for k in range(30):
                a = r.uniform(0, 6.283); v = r.uniform(20, 90); px = e[2] + math.cos(a) * v * dt * 2; py = e[3] + math.sin(a) * v * dt
                d.ellipse([px - 5, py - 5, px + 5, py + 5], fill="#1a0e2a")
# ---------- sobreposições de expressão ----------
HEAD = {"freddy": (0, 50, 17, 10), "bonnie": (0, 42, 13, 10), "chica": (0, 42, 13, 10), "foxy": (0, 58, 14, 10)}
def mood_overlay(im, n, S):
    m = S["mood"]
    if not m or n not in HEAD: return
    d = ImageDraw.Draw(im); _, hy0, by, dx = HEAD[n]; hx = 70 + S["lean"] + S["tilt"]; hy = hy0 + S["crouch"]
    for s in (-1, 1):
        if n == "foxy" and s < 0: continue
        ex = hx + s * dx; y = hy - by
        if m in ("det", "mad"): d.line([ex - s * 6, y - 2 + (0 if m == "det" else -1), ex + s * 2, y + 2], fill="#0a0a0a", width=2)
        elif m in ("worry", "pain"): d.line([ex - s * 6, y + 2, ex + s * 2, y - 2], fill="#0a0a0a", width=2)
        elif m == "wow": d.line([ex - 5, y - 4, ex + 3, y - 4], fill="#0a0a0a", width=2)
        elif m == "think" and s > 0: d.line([ex - 5, y - 5, ex + 3, y - 2], fill="#0a0a0a", width=2)
        elif m == "joy": d.arc([ex - 5, y - 4, ex + 3, y + 4], 200, 340, fill="#0a0a0a", width=2)
    if m == "pain":
        d.line([hx + 18, hy - 20, hx + 24, hy - 26], fill="#ffe080"); d.line([hx + 22, hy - 18, hx + 28, hy - 20], fill="#ffe080")
    if m == "worry": d.ellipse([hx + 20, hy - 18, hx + 24, hy - 12], fill="#8ad0ff")
# ---------- composição de mundo ----------
ORDER = ["bonnie", "chica", "freddy", "foxy", "nm"]
def char_img(n, S, t):
    if n == "nm":
        im = spr("nm", S["step"], S["lean"], S["crouch"], S["jaw"], S["tilt"], S["arm"], S["look"], None); fx, fy = 84, 226
    else:
        eyes = "on"
        if n == "foxy": eyes = "on"
        im = spr(n, S["step"], S["lean"], S["crouch"], S["jaw"], S["tilt"], S["arm"], eyes, S["extra"]).copy(); fx, fy = 70, 188; mood_overlay(im, n, S)
    if abs(S["rot"]) > .5:
        P = 260; cv = Image.new("RGBA", (P, P)); cv.alpha_composite(im, (P // 2 - fx, P // 2 - fy)); im = cv.rotate(-S["rot"], resample=Image.NEAREST, center=(P // 2, P // 2)); fx, fy = P // 2, P // 2
    return im, fx, fy
def world(t, hook=False):
    l = light(t); im = ROOM.copy(); d = ImageDraw.Draw(im)
    lamps(d, t, l)
    fox = state("foxy", t); open_ = tr([(0, .25), (17.3, .25), (18.0, 1), (48, 1)], t)
    draw_table(d, 0, t, False); draw_table(d, 1, t, False)
    st_ = {n: state(n, t) for n in ORDER}
    items = []
    for n in ORDER:
        S = st_[n]
        if S["vis"] <= .02: continue
        items.append((S["y"], n, S))
    items.sort(key=lambda z: z[0])
    # foxy dentro da cove fica atrás da cortina
    behind = [z for z in items if z[1] == "foxy" and fox["y"] < 640]
    for z in behind: items.remove(z)
    for _, n, S in behind:
        ci, fx, fy = char_img(n, S, t); im.paste(ci, (int(S["x"] - fx), int(S["y"] - fy)), ci)
    curtain(d, t, open_)
    tabs = sorted([(TABLES[0][1], 0), (TABLES[1][1], 1)])
    for yy, n, S in items:
        for ty, i in list(tabs):
            if ty < yy: draw_table(d, i, t, True); tabs.remove((ty, i))
        ci, fx, fy = char_img(n, S, t)
        if n == "nm" and S["vis"] < .98:
            a = np.array(ci); a[..., 3] = (a[..., 3] * S["vis"]).astype(np.uint8); ci = Image.fromarray(a)
            if .05 < S["vis"] < .95:  # glitch: fatias deslocadas (sem blur)
                a = np.array(ci); r = random.Random(int(t * 60))
                for k in range(0, a.shape[0], 6): a[k:k + 3] = np.roll(a[k:k + 3], r.randint(-6, 6), axis=1)
                ci = Image.fromarray(a)
        # sombra
        sh = Image.new("RGBA", (90, 14)); ImageDraw.Draw(sh).ellipse([0, 0, 89, 13], fill=(0, 0, 0, 110)); im.paste(sh, (int(S["x"] - 45), int(tr(C[n]["y"], t) - 8)), sh)
        im.paste(ci, (int(S["x"] - fx), int(S["y"] - fy)), ci)
    for ty, i in tabs: draw_table(d, i, t, True)
    particles(d, t)
    a = np.array(im).astype(np.float32)
    if l < .99:
        tint = np.array([1, .75, .8]) if 29.9 <= t < 36.4 else np.array([1, 1, 1]); a *= l * tint
    if stage_on(t):
        k = sm((t - (36.4 if t < 42 else 45.2)) / .15)
        yy, xx = np.mgrid[0:HH, 0:W]; nx, ny = NMPOS(t)
        cone = np.clip(1 - np.abs(xx - nx) / (40 + (yy - 300) * .12), 0, 1) * (yy > 300)
        a = a * (1 - .45 * k) + a * cone[..., None] * .9 * k + cone[..., None] * np.array([60, 50, 20]) * k
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    # olhos do Nightmare brilham no escuro
    S = st_["nm"]
    if (l < .6 or 29.0 <= t < 36.4) and S["vis"] > .3:
        d = ImageDraw.Draw(im); hx = S["x"] - 84 + (70 + S["lean"] + S["tilt"]) * 1.2; hy = S["y"] - 226 + (50 + S["crouch"] - 9.5) * 1.2
        if S["rot"] < 10:
            for s in (-1, 1): ex = hx + s * 12 + S["look"] * 1.2; d.rectangle([ex - 2, hy - 2, ex + 2, hy + 1], fill="#ffd23a"); d.rectangle([ex - 4, hy - 1, ex + 4, hy], fill="#8a6a10")
    return im
# ---------- câmera ----------
def foxx(t): return tr(C["foxy"]["x"], t)
SHOTS = [  # (t0, t1, (cx,cy,w) ini, fim)  — cortes secos entre planos
    (0, 1, (270, 700, 330), (275, 690, 250)),
    (1, 5, (260, 560, 520), (260, 590, 470)),
    (5, 7.1, (150, 620, 330), (180, 620, 300)),
    (7.1, 8.9, (200, 630, 340), (170, 630, 300)),
    (8.9, 11, (150, 630, 320), (150, 630, 360)),
    (11, 12.9, (110, 560, 210), (105, 555, 180)),
    (12.9, 14.6, (190, 640, 380), (180, 640, 400)),
    (14.6, 17, (230, 620, 340), (230, 610, 320)),
    (17, 19.5, (450, 600, 230), (445, 640, 260)),
    (19.5, 20.2, "fox", "fox"),
    (20.2, 23, (230, 640, 400), (240, 640, 420)),
    (23, 25.5, (200, 640, 380), (190, 640, 360)),
    (25.5, 26.4, (230, 400, 300), (240, 380, 300)),
    (26.4, 27.0, (260, 460, 300), (260, 470, 320)),
    (27.0, 29, (260, 580, 520), (260, 590, 500)),
    (29, 29.9, (240, 600, 420), (240, 600, 400)),
    (29.9, 33.3, (250, 620, 500), (250, 620, 470)),
    (33.3, 36, (230, 630, 420), (225, 620, 240)),
    (36, 38.3, (210, 580, 420), (200, 600, 400)),
    (38.3, 39.7, "fox", "fox"),
    (39.7, 42, (220, 620, 420), (220, 600, 460)),
    (42, 45, (200, 620, 400), (210, 620, 360)),
    (45, 47.3, (230, 600, 440), (215, 620, 340)),
    (47.3, 48, (180, 610, 300), (160, 620, 420)),
    (48, 49.3, (230, 640, 420), (230, 630, 380)),
]
def cam(t):
    for t0, t1, a, b in SHOTS:
        if t0 <= t < t1:
            if a == "fox": x = foxx(t) - 30; return x, 640, 300
            k = sm((t - t0) / (t1 - t0)); return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))
    return 230, 630, 380
# ---------- HUD ----------
@functools.lru_cache(None)
def icon(n):
    if n == "nm": im = nightmare(0, 0, 0, 0, 0, 0, 0).resize((140, 200), Image.NEAREST)
    else: im = spr(n, 0, 0, 0, 0, 0, 0, "on", n in ("freddy", "chica") if n != "foxy" else False)
    hy = {"freddy": 50, "bonnie": 42, "chica": 42, "foxy": 58, "nm": 50}[n]
    c = im.crop((36, max(0, hy - 46), 104, hy + 26)); return c.resize((68 * 1, 72 * 1), Image.NEAREST)
def hud(o, t):
    if t < 1.0: return
    a = sm((t - 3.8) / .3) if t < 4.2 else 1
    if a <= 0: return
    d = ImageDraw.Draw(o); off = int((1 - a) * -200)
    th, nh = hp(t); gth, gnh = hp_ghost(t)
    # time
    X0, Y0, BW = 36, 70 + off, 440
    d.rectangle([X0 - 6, Y0 - 6, X0 + BW + 6, Y0 + 150], fill="#0a0a14"); d.rectangle([X0 - 6, Y0 - 6, X0 + BW + 6, Y0 + 150], outline="#e8e8f0", width=4)
    for i, n in enumerate(("freddy", "bonnie", "chica", "foxy")): ic = icon(n).resize((92, 98), Image.NEAREST); o.paste(ic, (X0 + 6 + i * 100, Y0 + 2), ic)
    by = Y0 + 104; d.rectangle([X0 + 4, by, X0 + BW - 4, by + 34], fill="#2a0a0a")
    d.rectangle([X0 + 4, by, X0 + 4 + (BW - 8) * gth / 100, by + 34], fill="#ffffff")
    col = "#40d860" if th > 60 else "#f0c030" if th > 35 else "#e84030"
    d.rectangle([X0 + 4, by, X0 + 4 + (BW - 8) * th / 100, by + 34], fill=col); d.rectangle([X0 + 4, by, X0 + 4 + (BW - 8) * th / 100, by + 8], fill="#b0ffb8" if th > 60 else "#fff0a0")
    txt = f"{int(round(th))}%"; d.text((X0 + BW - 8, Y0 + 52), txt, font=F(44), fill="#ffffff", anchor="rm", stroke_width=4, stroke_fill="#000000")
    # nightmare
    X1 = 1080 - 36 - BW
    d.rectangle([X1 - 6, Y0 - 6, X1 + BW + 6, Y0 + 150], fill="#05040a"); d.rectangle([X1 - 6, Y0 - 6, X1 + BW + 6, Y0 + 150], outline="#d8a830", width=4)
    for k in range(0, BW + 1, 40): d.rectangle([X1 - 8 + k, Y0 - 8, X1 - 2 + k, Y0 - 2], fill="#f8d060")
    ic = icon("nm").resize((92, 98), Image.NEAREST); o.paste(ic, (X1 + BW - 100, Y0 + 2), ic)
    d.rectangle([X1 + 4, by, X1 + BW - 4, by + 34], fill="#14080a")
    d.rectangle([X1 + BW - 4 - (BW - 8) * gnh / 100, by, X1 + BW - 4, by + 34], fill="#ffffff")
    d.rectangle([X1 + BW - 4 - (BW - 8) * nh / 100, by, X1 + BW - 4, by + 34], fill="#7a2ac0"); d.rectangle([X1 + BW - 4 - (BW - 8) * nh / 100, by, X1 + BW - 4, by + 8], fill="#c890ff")
    d.text((X1 + 8, Y0 + 52), f"{int(round(nh))}%", font=F(44), fill="#f8d060", anchor="lm", stroke_width=4, stroke_fill="#000000")
    # pulso de dano
    for e in EV:
        if (e[4] or e[5]) and 0 <= t - e[0] < .25:
            xx = X0 if e[4] else X1; d.rectangle([xx - 10, Y0 - 10, xx + BW + 10, Y0 + 154], outline="#ff4040", width=6)
def clock(o, t, txt, k):
    d = ImageDraw.Draw(o); s = 64 if k < 1 else 64
    d.text((540, 300), txt, font=F(s), fill="#f0f0f0", anchor="mm", stroke_width=6, stroke_fill="#000000")
def monitor(t):
    o = Image.new("RGB", (1080, 1920), "#000"); d = ImageDraw.Draw(o)
    d.rectangle([90, 560, 990, 1260], fill="#2a2a2e"); d.rectangle([130, 600, 950, 1220], fill="#0c0e0c")
    r = random.Random(int(t * 30))
    for y in range(600, 1220, 8): d.line([130, y, 950, y], fill="#141814")
    if t < 49.55:
        for _ in range(400): x, y = r.randint(130, 946), r.randint(600, 1216); d.rectangle([x, y, x + 4, y + 4], fill=(r.randint(60, 140),) * 3)
    if 49.55 <= t < 49.82:
        a = sm((t - 49.55) / .08)
        for s in (-1, 1): d.rectangle([540 + s * 90 - 12, 880, 540 + s * 90 + 12, 900], fill=(int(250 * a), int(200 * a), int(40 * a)))
    d.ellipse([900, 1236, 916, 1252], fill="#300808")
    return o
WM = None
def frame(i):
    global WM
    t = i / FPS
    if t >= 49.9: return Image.new("RGB", (1080, 1920), "#000")
    if t >= 49.3: o = monitor(t)
    else:
        cx, cy, w = cam(t); sx, sy = shake(t); cy += 0 if (t < 1 or 25.5 <= t < 27) else 55; h = w * 16 / 9
        cx = min(max(cx, w / 2), W - w / 2); cy = min(max(cy, h / 2), HH - h / 2)
        wim = world(t)
        box = (int(cx - w / 2 + sx), int(cy - h / 2 + sy), int(cx - w / 2 + sx) + int(w), int(cy - h / 2 + sy) + int(h))
        o = wim.crop(box).resize((1080, 1920), Image.NEAREST)
        if t < 1.0:  # hook: flash + vinheta vermelha
            a = np.array(o).astype(np.float32); f = max(0, 1 - t * 5); a = a * (1 - f) + np.array([255, 60, 40]) * f * .6; o = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        if 1.0 <= t < 3.6: clock(o, t, "3:00 AM", 1)
        if 48.9 <= t < 49.3: clock(o, t, "6:00 AM" if t >= 49.0 else "5:59 AM", 1)
        if 47.4 <= t < 47.5: o = Image.blend(o, Image.new("RGB", o.size, "#fff6d0"), .55)  # flash do golpe final
        hud(o, t)
    d = ImageDraw.Draw(o); d.text((1050, 1880), "heitorzinxp", font=F(34), fill=(255, 255, 255), anchor="rs", stroke_width=3, stroke_fill="#000")
    return o
if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "sheet":
        ts = [float(x) for x in a[2:]]; th = [frame(int(t * FPS)).resize((216, 384), Image.NEAREST) for t in ts]
        cols = 8; S = Image.new("RGB", (216 * cols, 384 * ((len(th) + cols - 1) // cols)))
        for k, im in enumerate(th): S.paste(im, ((k % cols) * 216, (k // cols) * 384))
        S.save(a[1]); sys.exit()
    out = a[0]; i0, i1 = int(a[1]), int(a[2])
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(i0, i1): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
