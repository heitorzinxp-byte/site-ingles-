"""Etapa 3 TVW: ciclos de animação + prévia GIF."""
from PIL import Image
import chars5 as C
from chars import flip
T, M, WF, WB, WC, FX, BB = C.toy, C.mangle, C.w_freddy, C.w_bonnie, C.w_chica, C.w_foxy, C.bb
tf = lambda **k: (T, dict(who="freddy", **k)); tb = lambda **k: (T, dict(who="bonnie", **k)); tc = lambda **k: (T, dict(who="chica", **k))
WALK = ((1, 0, 2), (0, 2, 0), (-1, 0, -2), (0, 2, 0))
A = {
 "tf_idle":    [tf(crouch=k) for k in (0, 0, 1, 1)],
 "tf_andar":   [tf(step=s, crouch=k, lean=l) for s, k, l in WALK],
 "tf_aponta":  [tf(arm=1, mood="angry", jaw=j, lean=l) for j, l in ((0, 0), (2, 2), (3, 3), (2, 2))],
 "tf_tonto":   [tf(eyes="stun", tilt=t, lean=t // 2, mood="shock") for t in (-6, 0, 6, 0)],
 "tf_pose":    [tf(arm=2, jaw=j, crouch=k) for j, k in ((0, 2), (3, 0), (3, 0), (2, 1))],
 "tf_carga":   [tf(arm=3, step=s, lean=8, mood="angry", crouch=k) for s, k, _ in WALK],
 "tb_corre":   [tb(step=s, lean=6, crouch=k, arm=3) for s, k, _ in WALK],
 "tb_desliza": [tb(crouch=c, lean=l, arm=2, mood="smile") for c, l in ((6, 6), (12, 10), (14, 12), (12, 10))],
 "tc_empurra": [tc(arm=3, lean=l, crouch=k, mood="angry") for l, k in ((4, 2), (8, 4), (10, 4), (8, 4))],
 "tc_choque":  [tc(arm=5, mood="shock", crouch=k) for k in (0, 3, 0, 3)],
 "mg_teto":    [(M, dict(up=True, sway=s, jaw=j)) for s, j in ((-4, 0), (0, 3), (4, 0), (0, 3))],
 "mg_corre":   [(M, dict(sway=s, jaw=j)) for s, j in ((-6, 2), (0, 4), (6, 2), (0, 4))],
 "wf_andar":   [(WF, dict(step=s, crouch=k, lean=l)) for s, k, l in WALK],
 "wf_cruza":   [(WF, dict(arm=4, jaw=j, tilt=t)) for j, t in ((0, 0), (0, 2), (2, 2), (0, 0))],
 "wf_gira":    [(WF, dict(arm=5, lean=l, crouch=2)) for l in (-6, 0, 6, 0)],
 "wf_cai":     [(WF, dict(eyes=e, lean=l, crouch=k, jaw=4)) for e, l, k in (("on", 6, 4), ("off", 12, 10), ("off", 14, 14), ("on", 12, 10))],
 "wb_corre":   [(WB, dict(step=s, lean=6, crouch=k)) for s, k, _ in WALK],
 "wc_abraco":  [(WC, dict(arm=a, jaw=j, crouch=k)) for a, j, k in ((5, 2, 0), (3, 6, 2), (3, 8, 3), (3, 6, 2))],
 "fx_corre":   [(FX, dict(run=True, step=s, lean=8, crouch=k, jaw=6)) for s, k, _ in WALK],
 "fx_gancho":  [(FX, dict(hook=h, arm=1, jaw=j)) for h, j in ((1, 4), (2, 8), (2, 10), (1, 6))],
 "fx_tonto":   [(FX, dict(eye_="off" if i % 2 else "on", tilt=t, jaw=10)) for i, t in enumerate((-6, 0, 6, 0))],
 "bb_balao":   [(BB, dict(jump=j, mouth=m)) for j, m in ((0, "smile"), (4, "open"), (6, "open"), (2, "smile"))],
 "bb_puxa":    [(BB, dict(arms="grab", lean=l, mouth="o", balloon=False)) for l in (0, -4, -6, -4)],
 "jj_pula":    [(BB, dict(who="jj", arms="up", jump=j, mouth="open", balloon=False)) for j in (0, 8, 12, 4)],
}
_c = {}
def frame(nm, k, mirror=False):
    key = (nm, k % len(A[nm]), mirror)
    if key not in _c:
        f, kw = A[nm][key[1]]; im = f(**kw); _c[key] = flip(im) if mirror else im
    return _c[key]
if __name__ == "__main__":
    names = list(A); cols = 8; rows = 3; frames = []
    for k in range(8):
        sh = Image.new("RGBA", (cols * 140, rows * 200), "#120e14")
        for n, nm in enumerate(names): sh.alpha_composite(frame(nm, k), ((n % cols) * 140, (n // cols) * 200))
        frames.append(sh.resize((sh.width * 2, sh.height * 2), Image.NEAREST).convert("P", palette=Image.ADAPTIVE))
    frames[0].save("previa_anim.gif", save_all=True, append_images=frames[1:], duration=160, loop=0); frames[2].save("q.png"); print("ok")
