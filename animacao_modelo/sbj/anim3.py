"""SBJ Etapa 3: ciclos de animação + prévia GIF. frame(nome, i, flip) -> sprite RGBA 140x200."""
from PIL import Image
from functools import lru_cache
import chars3 as C
S, K = C.spring, C.kid
b = lambda **k: (K, dict(who="bb", **k)); j = lambda **k: (K, dict(who="jj", sign=False, **k))
A = {
 "s_idle":   [(S, dict(crouch=c)) for c in (0, 0, 1, 1)],
 "s_andar":  [(S, dict(step=s, crouch=c, lean=l)) for s, c, l in ((1, 0, 2), (0, 2, 0), (-1, 0, -2), (0, 2, 0))],
 "s_olhar":  [(S, dict(tilt=t, eyes=e)) for t, e in ((0, "on"), (-3, "on"), (-6, "on"), (-6, "glow"))],
 "s_desvio": [(S, dict(lean=l, step=s, crouch=c)) for l, s, c in ((0, 0, 0), (-8, 1, 3), (-14, 1, 4), (-10, 0, 2))],
 "s_cabeca": [(S, dict(tilt=t, eyes="glow", jaw=jw)) for t, jw in ((0, 0), (5, 0), (9, 2), (9, 4))],
 "b_idle":   [b(jump=k) for k in (0, 1, 2, 1)],
 "b_aponta": [b(arms="point", mouth="grin", eyes="shine", jump=k, sign=False) for k in (0, 2, 0, 2)],
 "b_comemora": [b(arms="up", mouth="open", eyes="shine", jump=k, balloon=False, sign=False) for k in (0, 8, 14, 8)],
 "b_susto":  [b(arms="up", mouth="o", eyes="wide", jump=k, lean=l, balloon=False, sign=False) for k, l in ((0, 0), (18, -4), (24, -8), (10, -10))],
 "b_enrolado": [b(arms=a, mouth="o", eyes=e, lean=l, sign=False, balloon=False) for a, e, l in (("up", "wide", -6), ("none", "side", 0), ("up", "wide", 6), ("none", "closed", 0))],
 "b_sentado": [b(arms="none", mouth="flat", eyes=e, sit=True, sign=False, deflate=d) for e, d in (("closed", 6), ("closed", 8), ("side", 10), ("closed", 12))],
 "b_oi":     [b(arms=a, mouth=m, eyes="shine", jump=k, sign=False, balloon=False) for a, m, k in (("up", "open", 2), ("point", "open", 0), ("up", "open", 2), ("point", "smile", 0))],
 "j_idle":   [j(jump=k) for k in (0, 1, 2, 1)],
 "j_ideia":  [j(arms=a, mouth=m, eyes="shine", jump=k, balloon=False) for a, m, k in (("none", "flat", 0), ("up", "open", 6), ("up", "grin", 10), ("point", "grin", 2))],
 "j_esconde": [j(arms="cover", mouth="flat", eyes="side", lean=l, balloon=False) for l in (0, -2, -4, -2)],
 "j_joinha": [j(arms="point", mouth="smile", eyes="shine", jump=k, balloon=False) for k in (0, 3, 0, 3)],
 "j_tapa":   [j(arms="reach", mouth="flat", eyes=e, lean=l, balloon=False) for e, l in (("wide", 0), ("wide", 3), ("side", 4), ("side", 4))],
 "j_andar":  [j(step=s, jump=k, balloon=False) for s, k in ((1, 0), (0, 2), (-1, 0), (0, 2))],
}
@lru_cache(None)
def frame(nome, i, flip=False):
    fn, kw = A[nome][i % len(A[nome])]; s = fn(**kw); return C.flip(s) if flip else s
def caido(nome="b_susto", i=0):  # caído: giro exato 90°
    return frame(nome, i).transpose(Image.ROTATE_90)
if __name__ == "__main__":
    names = list(A); cols = 9; rows = 2; frames = []
    for k in range(8):
        sh = Image.new("RGBA", (cols * 140, rows * 200), "#120e14")
        for n, nm in enumerate(names): sh.alpha_composite(frame(nm, k), ((n % cols) * 140, (n // cols) * 200))
        frames.append(sh.resize((sh.width * 2, sh.height * 2), Image.NEAREST).convert("P", palette=Image.ADAPTIVE))
    frames[0].save("previa_anim.gif", save_all=True, append_images=frames[1:], duration=150, loop=0); print("ok")
