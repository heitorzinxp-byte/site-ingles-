"""Timeline do roteiro SML (88 s): keyframes de posição/estado por papel, câmera, mecanismos e luz.
Desenha placeholders neutros (silhuetas cinza com cor de identificação); o render final troca PROVIDER por sprites próprios."""
import math
from PIL import Image, ImageDraw
from cen_sml import hall, WW, WH, FLOOR, DUCTS
DUR = 88.0
# papel -> [(t, x, y_off, estado)]  y_off<0 = no alto/duto; estados: idle, walk, run, skate, hide, duct, climb, fall, pinned, push, pull, freeze, charge
KF = {
 "A": [(0, 318, -150, "climb"), (3.9, 318, -150, "climb"), (4.0, 88, -150, "duct"), (4.6, 100, 0, "fall"), (5.2, 104, 0, "idle"), (11, 130, 0, "walk"), (13, 140, 0, "run"), (14, 150, 0, "duct"), (14.3, 150, 0, "hide"),
       (18, 320, -166, "duct"), (19.5, 312, 0, "fall"), (20.5, 300, 0, "idle"), (22, 262, 0, "run"), (24, 256, 0, "idle"), (31, 256, 0, "freeze"), (35, 250, 0, "idle"),
       (49, 270, 0, "walk"), (51, 318, 0, "run"), (54, 318, -150, "climb"), (55.5, 318, -120, "fall"), (57, 318, 0, "idle"), (64, 320, 0, "idle"), (66, 330, 0, "push"),
       (72, 395, 0, "push"), (73, 400, -40, "climb"), (74, 405, 0, "fall"), (75, 420, 0, "idle"), (88, 420, 0, "idle")],
 "B": [(0, 240, 0, "pinned"), (3.9, 240, 0, "pinned"), (4.0, 20, 0, "skate"), (8, 140, 0, "skate"), (12, 150, 0, "skate"), (16, 330, 0, "skate"), (20, 450, 0, "skate"), (24, 430, 0, "idle"),
       (35, 430, 0, "skate"), (37, 400, 0, "skate"), (39, 440, 0, "skate"), (42, 360, 0, "skate"), (43, 350, 0, "fall"), (45, 330, 0, "fall"), (46.5, 325, 0, "idle"), (49, 320, 0, "skate"),
       (54, 180, 0, "skate"), (58, 290, 0, "skate"), (61, 200, 0, "skate"), (63, 240, 0, "idle"), (64, 240, 0, "pinned"), (88, 240, 0, "pinned")],
 "C": [(0, 350, 0, "idle"), (3.9, 350, 0, "idle"), (4.0, 430, 0, "hide"), (6, 430, 0, "idle"), (12, 400, 0, "walk"), (24, 380, 0, "idle"), (25, 380, 0, "freeze"), (31, 380, 0, "freeze"),
       (33, 300, 0, "charge"), (35, 330, 0, "idle"), (37, 410, 0, "walk"), (49, 400, 0, "idle"), (56, 360, 0, "walk"), (64, 345, 0, "idle"), (66, 320, 0, "push"), (72, 385, 0, "push"),
       (74.5, 365, 0, "pull"), (77, 365, 0, "idle"), (80, 380, 0, "idle"), (88, 380, 0, "idle")],
 "D": [(0, 270, 0, "pinned"), (3.9, 270, 0, "pinned"), (4.0, 150, 0, "hide"), (8, 150, 0, "climb"), (10, 170, 0, "walk"), (12, 290, 0, "walk"), (20, 300, 0, "idle"), (22, 290, 0, "idle"),
       (33, 290, 0, "idle"), (35, 300, 0, "walk"), (41, 330, 0, "idle"), (47, 320, 0, "walk"), (54, 290, 0, "idle"), (62, 260, 0, "idle"), (64, 268, 0, "pinned"), (88, 268, 0, "pinned")],
}
# fios do papel D: (t, alvo) — "B"/"A" = papel, None = recolhidos, número = espalhar (0..1)
WIRES = [(0, "B"), (4, None), (12, None), (16, .4), (22, .2), (33, "A"), (35, None), (40, .8), (43, "B"), (46, .5), (54, "A"), (56, 1.), (63, "B"), (73, "A"), (74, "B"), (80, "B"), (88, "B")]
# câmera: (t, centro_x, zoom)  zoom 1 = recorte 180x320
CAM = [(0, 270, 1.4), (1.5, 320, 1.9), (2.6, 330, 2.6), (3.2, 380, 1.3), (4, 100, 1.0), (8, 140, 1.0), (10, 240, 1.0), (12, 260, 1.0), (16, 320, 1.0), (20, 320, 1.1),
       (24, 320, 1.0), (31, 320, 1.8), (33, 290, 1.0), (35, 380, 1.1), (43, 350, 1.5), (47, 330, 1.0), (52, 318, 1.2), (56, 250, 1.0), (63, 250, 1.2), (64, 280, 1.0),
       (70, 360, 1.1), (75, 370, 1.4), (77, 390, 1.0), (82, 360, 1.0), (88, 300, .85)]
MECH = {"lever": [(0, 0), (74.5, 0), (75.5, 1), (88, 1)], "gate": [(0, 0), (75.5, 0), (76.4, 1), (88, 1)], "door": [(0, 0), (2, 0), (3.9, .25), (4, 0), (88, 0)]}
DARK = [(0, 0), (3.85, 0), (3.95, 1), (4.05, 0), (27, 0), (29, .25), (31, 0), (82, 0), (86, .6), (86.3, .97), (88, 1)]
SILENCE = [(24, 31), (63.2, 64), (74.6, 75.5)]  # silêncios para a etapa de áudio
CUT = 4.0  # corte brusco/rebobinar após o gancho
def ease(u): return .5 - .5 * math.cos(math.pi * max(0, min(1, u)))
def lerp_kf(keys, t, n):
    for (t0, *a), (t1, *b) in zip(keys, keys[1:]):
        if t0 <= t <= t1: u = ease((t - t0) / max(1e-6, t1 - t0)); return [a[i] + (b[i] - a[i]) * u for i in range(n)]
    return list(keys[-1][1:1 + n])
def actor(r, t):
    ks = KF[r]; st = ks[-1][3]
    for (t0, *_), (t1, *_b) in zip(ks, ks[1:]):
        if t0 <= t < t1: st = [k for k in ks if k[0] <= t][-1][3]; break
    x, y = lerp_kf([(k[0], k[1], k[2]) for k in ks], t, 2); return x, y, st
def wires(t):
    cur = [w for w in WIRES if w[0] <= t][-1][1]; return cur
# ---------- placeholders neutros ----------
PH = {"A": "#8a8a6a", "B": "#9a8a8a", "C": "#6a6a7a", "D": "#8a8a9a"}
def placeholder(d, r, x, y, st, t):
    c = PH[r]; h = {"C": 60, "D": 56}.get(r, 50); w = 22 if r == "C" else 14
    if st == "hide": return
    yb = FLOOR + y; bob = math.sin(t * 9) * 1.5 if st in ("walk", "run", "skate", "charge") else 0
    if st in ("fall", "pinned"):  # deitado
        d.rounded_rectangle([x - h // 2, yb - w, x + h // 2, yb], 4, fill=c, outline="#06070a"); d.ellipse([x + h // 2 - 4, yb - w - 2, x + h // 2 + 10, yb + 2], fill=c, outline="#06070a"); return
    lean = {"run": 6, "charge": 8, "push": 7, "pull": -6, "skate": 5}.get(st, 0)
    d.polygon([(x - w // 2, yb), (x + w // 2, yb), (x + w // 2 + lean, yb - h + bob), (x - w // 2 + lean, yb - h + bob)], fill=c, outline="#06070a")
    hx, hy = x + lean, yb - h - 8 + bob; d.ellipse([hx - 8, hy - 8, hx + 8, hy + 8], fill=c, outline="#06070a")
    d.point((hx - 3, hy), fill="#ffe070"); d.point((hx + 3, hy), fill="#ffe070")
    if st == "skate": d.line([x - 8, yb + 1, x + 8, yb + 1], fill="#c8c8c8", width=2)
    if st == "freeze" and r == "C": d.rectangle([x - 4, yb - 40, x + 4, yb - 30], fill="#030304")  # abertura do peito
PROVIDER = placeholder  # trocar pelo provedor de sprites do usuário no render final
def frame(t, scale=3):
    rt = t
    lk, gk, dk = (lerp_kf(MECH[m], rt, 1)[0] for m in ("lever", "gate", "door")); dark = lerp_kf(DARK, t, 1)[0]
    im = hall(t, lever_k=lk, gate_k=gk, door_k=dk); d = ImageDraw.Draw(im)
    pos = {r: actor(r, t) for r in KF}
    for r in ("A", "B", "C", "D"): PROVIDER(d, r, *pos[r], t)
    wx, wy, wst = pos["D"]; tg = wires(t)  # fios genéricos (efeito)
    if wst != "hide":
        sx, sy = wx, FLOOR + wy - 44
        for i in range(7):
            if isinstance(tg, str): ax, ay, _ = pos[tg]; ex, ey = ax - 18 + i * 6, FLOOR + ay - (8 if pos[tg][2] in ("pinned", "fall") else 30 + i * 3)
            elif tg: a = math.pi + i * math.pi / 6; ex, ey = sx + math.cos(a) * 90 * tg, sy + math.sin(a) * 60 * tg + 40 * tg
            else: continue
            pts = [(sx + (ex - sx) * u + math.sin(u * math.pi) * math.sin(t * 6 + i) * 6, sy + (ey - sy) * u - math.sin(u * math.pi) * 14) for u in [k / 10 for k in range(11)]]
            d.line(pts, fill="#06070a", width=3); d.line(pts, fill=("#b03030", "#2a7ab0", "#a09020", "#7a7a88")[i % 4], width=1)
    if dark: im.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, int(255 * min(1, dark)))))
    cx, z = lerp_kf(CAM, t, 2); cw, ch = 180 / z, 320 / z; cy = FLOOR + 30 - ch * .62
    x0 = max(0, min(WW - cw, cx - cw / 2)) if cw <= WW else (WW - cw) / 2; y0 = max(0, min(WH - ch, cy))
    if cw > WW or ch > WH:  # afastamento final: completa com preto
        bg = Image.new("RGBA", (int(cw), int(ch)), "#000"); bg.alpha_composite(im, (int(-x0), int((ch - WH) / 2))); crop = bg
    else: crop = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    return crop.resize((180 * scale, 320 * scale), Image.NEAREST)
if __name__ == "__main__":  # storyboard de teste com placeholders
    TS = [1, 2.8, 4.8, 9, 14, 19, 24.5, 30, 33.5, 43.5, 52, 58, 66, 75.8, 82, 86.5]
    sh = Image.new("RGB", (8 * 272, 2 * 486), "#000")
    for i, t in enumerate(TS): sh.paste(frame(t, 1).resize((270, 480), Image.NEAREST).convert("RGB"), ((i % 8) * 272, (i // 8) * 486))
    sh.save("story_ph.png"); print("ok")
