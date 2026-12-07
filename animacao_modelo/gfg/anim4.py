"""Etapa 3: ciclos de animação + prévia GIF."""
from functools import lru_cache
from PIL import Image
import chars4 as C
G, K, B = C.gfreddy, C.gregory, C.classic
b = lambda **k: (B, dict(who="bonnie", **k)); c = lambda **k: (B, dict(who="chica", **k))
A = {
 "gf_idle":    [(G, dict(crouch=k)) for k in (0, 0, 1, 1)],
 "gf_andar":   [(G, dict(step=s, crouch=k, lean=l)) for s, k, l in ((1, 0, 2), (0, 2, 0), (-1, 0, -2), (0, 2, 0))],
 "gf_protege": [(G, dict(arm=1, crouch=k, lean=l)) for k, l in ((2, 0), (3, -1), (2, 0), (3, 1))],
 "gf_impacto": [(G, dict(arm=1, lean=l, crouch=k, eyes=e)) for l, k, e in ((-8, 4, "on"), (-14, 8, "off"), (-10, 6, "on"), (-4, 3, "on"))],
 "gf_abre":    [(G, dict(hatch=h)) for h in (0, .3, .7, 1)],
 "gf_dentro":  [(G, dict(hatch=1, greg=True, low=bool(i % 2), crouch=i % 2)) for i in range(4)],
 "gf_carrega": [(G, dict(arm=3, step=s, lean=6, crouch=k)) for s, k in ((1, 0), (0, 2), (-1, 0), (0, 2))],
 "gf_bateria": [(G, dict(arm=1, low=bool(i % 2), crouch=2)) for i in range(4)],
 "gf_joinha":  [(G, dict(arm=2, jaw=j)) for j in (0, 2, 3, 2)],
 "gr_idle":    [(K, dict(eyes=e)) for e in ("normal", "normal", "side", "normal")],
 "gr_watch":   [(K, dict(arms="watch", eyes=e)) for e in ("side", "side", "wide", "side")],
 "gr_corre":   [(K, dict(step=s, run=True, lean=4, arms="hold", eyes="wide", jump=j)) for s, j in ((1, 0), (0, 4), (-1, 0), (0, 4))],
 "gr_cam":     [(K, dict(arms="cam", eyes=e, mouth=m, step=1)) for e, m in (("side", "flat"), ("wide", "flat"), ("wide", "open"), ("wide", "open"))],
 "gr_aperta":  [(K, dict(arms="point", eyes="wide", mouth=m, lean=l)) for m, l in (("flat", 0), ("open", 3), ("open", 3), ("flat", 0))],
 "gr_alivio":  [(K, dict(arms=a, mouth="smile", eyes=e, jump=j)) for a, e, j in (("idle", "closed", 0), ("up", "normal", 4), ("up", "normal", 6), ("idle", "normal", 0))],
 "bo_andar":   [b(step=s, crouch=k, eyes="glow", arm=1, jaw=3) for s, k in ((1, 0), (0, 3), (-1, 0), (0, 3))],
 "bo_ataque":  [b(arm=2, jaw=j, eyes="glow", lean=l) for j, l in ((4, 0), (10, 4), (14, 8), (10, 4))],
 "bo_bate":    [b(arm=1, lean=l, crouch=k, eyes=e, jaw=6) for l, k, e in ((10, 0, "glow"), (-6, 6, "on"), (-2, 3, "glow"), (0, 0, "glow"))],
 "bo_atordoado": [b(arm=2, eyes="stun", tilt=t, jaw=4, crouch=3) for t in (-4, 4, -3, 3)],
 "ch_andar":   [c(step=s, crouch=k, eyes="glow", arm=1, jaw=4) for s, k in ((1, 0), (0, 3), (-1, 0), (0, 3))],
 "ch_ataque":  [c(arm=2, jaw=j, eyes="glow", lean=l) for j, l in ((4, 0), (10, -4), (14, -8), (10, -4))],
 "ch_bate":    [c(arm=1, lean=l, crouch=k, eyes=e, jaw=7) for l, k, e in ((-10, 0, "glow"), (6, 6, "on"), (2, 3, "glow"), (0, 0, "glow"))],
 "ch_atordoada": [c(arm=2, eyes="stun", tilt=t, jaw=4, crouch=3) for t in (4, -4, 3, -3)],
}
@lru_cache(None)
def frame(nome, i, flip=False):
    fn, kw = A[nome][i % len(A[nome])]; s = fn(**kw); return C.flip(s) if flip else s
if __name__ == "__main__":
    names = list(A); cols = 8; rows = 3; frames = []
    for k in range(8):
        sh = Image.new("RGBA", (cols * 140, rows * 200), "#120e14")
        for n, nm in enumerate(names): sh.alpha_composite(frame(nm, k), ((n % cols) * 140, (n // cols) * 200))
        frames.append(sh.resize((sh.width * 2, sh.height * 2), Image.NEAREST).convert("P", palette=Image.ADAPTIVE))
    frames[0].save("previa_anim.gif", save_all=True, append_images=frames[1:], duration=160, loop=0); print("ok")
