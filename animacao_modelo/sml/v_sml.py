"""SML etapa 4: troca os placeholders de tl_sml.py pelos sprites reais (chars_sml). Mundo 2x (960x640), visor 360x640 -> 1080x1920.
Não altera tl_sml.py: reaproveita KF, WIRES, CAM, MECH, DARK."""
import math, functools
from PIL import Image, ImageDraw
import tl_sml as T
from cen_sml import hall, gate, WW, WH, FLOOR
from chars_sml import lefty, ennard, mimic, mimic_suit, spring
from chars import flip
S = 2; VW, VH = 180 * S, 320 * S

@functools.lru_cache(maxsize=4096)
def spr(who, flipped, **kw): im = {"A": spring, "B": mimic_suit, "B2": mimic, "C": lefty, "D": ennard}[who](**kw); return flip(im) if flipped else im
def get(who, flipped=False, **kw): return spr(who, flipped, **dict(sorted(kw.items())))

def vel(r, t): return T.actor(r, t + .08)[0] - T.actor(r, t - .08)[0]
def stepf(t, hz): return round(math.sin(t * hz))  # -1 / 0 / 1 (pixel inteiro)
def lay(im, k):  # deitado (caído/preso): gira 90 em torno dos pés
    return im.rotate(80 * k, center=(70, 150), resample=Image.NEAREST)

def sprite(r, x, y, st, t):
    v = vel(r, t); fl = v < -.3
    mv = st in ("walk", "run", "skate", "charge", "push")
    stp = stepf(t, {"run": 16, "skate": 10, "charge": 14}.get(st, 9)) if mv else 0
    ln = {"run": 5, "charge": 7, "push": 6, "pull": -4, "skate": 4}.get(st, 0)
    if r == "A":  # Springtrap
        eyes = "glow" if t > 80 or st == "freeze" else "on"
        if st == "climb": return get("A", fl, arm=1, eyes=eyes, crouch=-4)
        if st == "fall": return lay(get("A", fl, crouch=6), .35)
        if st == "freeze": return get("A", fl, tilt=-3, eyes=eyes)
        return get("A", fl, step=stp, lean=ln, arm=1 if st == "push" else 0, eyes=eyes, crouch=4 if t > 76 and t < 81 else 0)
    if r == "B":  # Mimic na fantasia Party Time Chica com patins
        if st == "pinned": return lay(get("B", False, arm=3, eyes="on"), 1.)
        if st == "fall": return lay(get("B", fl, arm=3), .6 + .4 * math.sin(t * 6))
        return get("B", fl, step=stp, lean=ln, arm=3 if st == "skate" else 0)
    if r == "C":  # Lefty / Puppet
        if st == "freeze": h = min(1., (t - 25) / 3); return get("C", False, hatch=round(h * 4) / 4, eyes="glow", tilt=-4 if t > 28 else 0)
        if st == "charge": return get("C", fl, arm="reach", lean=ln, step=stp, eyes="glow", hatch=1.)
        if st == "push": return get("C", fl, arm="push", lean=ln, step=stp, eyes="glow")
        if st == "pull": return get("C", fl, arm="pull", eyes="glow")
        hook = t < 4; late = t > 77
        return get("C", fl, step=stp, eyes="glow" if late or hook or t > 33 else "on", tilt=4 if late else 0, hatch=.5 if hook else 0.)
    if r == "D":  # Ennard
        tg = T.wires(t); sp = .5 if st == "pinned" else (tg if isinstance(tg, float) else (.8 if tg else 0.))
        return get("D", fl, step=stp, lean=ln, arm=1 if tg else 0, spread=round(sp * 4) / 4, t=round(t * 4 % 8) / 4)

def wires(d, pos, t):
    wx, wy, wst = pos["D"]; tg = T.wires(t)
    if wst == "hide" or not tg: return
    sx, sy = wx * S, (FLOOR + wy - 44) * S
    for i in range(7):
        if isinstance(tg, str):
            ax, ay, ast = pos[tg]; ex, ey = (ax - 18 + i * 6) * S, (FLOOR + ay - (8 if ast in ("pinned", "fall") else 30 + i * 3)) * S
        else: a = math.pi + i * math.pi / 6; ex, ey = sx + math.cos(a) * 180 * tg, sy + math.sin(a) * 120 * tg + 80 * tg
        pts = [(int(sx + (ex - sx) * u + math.sin(u * math.pi) * math.sin(t * 6 + i * 1.7) * 12), int(sy + (ey - sy) * u - math.sin(u * math.pi) * 28)) for u in [k / 14 for k in range(15)]]
        d.line(pts, fill="#06070a", width=5); d.line(pts, fill=("#b03030", "#2a7ab0", "#a09020", "#9a90b8")[i % 4], width=3)
        d.line(pts, fill=("#f07060", "#70c0f0", "#f0e070", "#d8d0f0")[i % 4], width=1)

def world(t):
    lk, gk, dk = (T.lerp_kf(T.MECH[m], t, 1)[0] for m in ("lever", "gate", "door"))
    im = hall(t, lever_k=lk, gate_k=0, door_k=dk).resize((WW * S, WH * S), Image.NEAREST)
    pos = {r: T.actor(r, t) for r in T.KF}
    for r in ("B", "D", "A", "C"):  # ordem de profundidade
        x, y, st = pos[r]
        if st in ("hide", "duct"): continue
        sp = sprite(r, x, y, st, t); im.alpha_composite(sp, (int(x * S - 70), int((FLOOR + y) * S - 188)))
    wires(ImageDraw.Draw(im), pos, t)
    if gk > 0:  # grade na frente de quem está no compartimento
        g = Image.new("RGBA", (WW, WH)); gate(ImageDraw.Draw(g), gk); im.alpha_composite(g.resize(im.size, Image.NEAREST))
    dark = T.lerp_kf(T.DARK, t, 1)[0]
    if dark > 0: im.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, int(255 * min(1, dark)))))
    return im

def frame(t, out=(1080, 1920)):
    im = world(t); cx, z = T.lerp_kf(T.CAM, t, 2); cw, ch = VW / z, VH / z; cx *= S
    cy = (FLOOR + 30) * S - ch * .62; W2, H2 = im.size
    if cw > W2 or ch > H2:
        bg = Image.new("RGBA", (int(cw), int(ch)), "#000"); bg.alpha_composite(im, (int((cw - W2) / 2), int((ch - H2) / 2))); crop = bg
    else:
        x0 = max(0, min(W2 - cw, cx - cw / 2)); y0 = max(0, min(H2 - ch, cy)); crop = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    return crop.resize(out, Image.NEAREST)

if __name__ == "__main__":  # storyboard com sprites reais
    TS = [1, 2.8, 4.8, 9, 14, 19, 24.5, 30, 33.5, 43.5, 52, 58, 66, 75.8, 82, 86.5]
    sh = Image.new("RGB", (8 * 272, 2 * 486), "#000")
    for i, t in enumerate(TS): sh.paste(frame(t, (270, 480)).convert("RGB"), ((i % 8) * 272, (i // 8) * 486))
    sh.save("story_v4.png"); print("ok")
