"""Nightmare v2 (arte nova) articulado: pernas, braços girando no ombro, cabeça que inclina, mandíbula separada,
olhos que seguem o alvo. nm_pose(step, lean, crouch, jaw, tilt, arm, look, t) -> RGBA, pés em FEET."""
import functools, math, numpy as np
from PIL import Image
import nm_art as A
CW, CH, KK = 190, 270, A.K * 1.3
def cv(): return A.Canvas(w=CW, h=CH, k=KK, top=8)
_c = cv(); FEET = _c.R(295, 885); SH_L = _c.R(176, 420); NECK = _c.R(295, 372); JAWY = _c.R(0, 326)[1]
EYES = [_c.R(266, 240), _c.R(324, 240)]
def _img(c): return c.img()
@functools.lru_cache(None)
def layers():
    L = {}
    c = cv(); A.legs_front(c); c.outline(); L['leg'] = c.img()
    c = cv(); A.arm_front(c); c.outline(); L['arm'] = c.img()
    c = cv(); A.torso_front(c); c.outline(); L['torso'] = c.img()
    c = cv(); A.head_front(c); A.hat(c); c.outline(); a = c.a.copy()
    # olhos vazios (pupila é desenhada depois, com o "look")
    for ex, ey in EYES: a[ey - 2:ey + 2, ex - 2:ex + 3] = A.EYE[0]
    up = a.copy(); up[JAWY:] = 0; jw = a.copy(); jw[:JAWY] = 0
    L['head'] = Image.fromarray(up, 'RGBA'); L['jaw'] = Image.fromarray(jw, 'RGBA')
    return L
def _rot(im, ang, piv):
    if abs(ang) < .5: return im
    return im.rotate(ang, resample=Image.NEAREST, center=piv)
def _flip(im): return im.transpose(Image.FLIP_LEFT_RIGHT)
P = 70; OW = CW + 2 * P; FEET = (FEET[0] + P, FEET[1])
def _pad(im): o = Image.new('RGBA', (OW, CH)); o.alpha_composite(im, (P, 0)); return o
@functools.lru_cache(maxsize=6000)
def nm_pose(step=0, lean=0, crouch=0, jaw=0, tilt=0, arm=0, look=0, sway=0, eye="normal"):
    L = layers(); out = Image.new('RGBA', (OW, CH))
    # pernas: a do passo sobe e vai para a frente
    lift = int(abs(step) * 4)
    ll = L['leg'].crop((0, 0, CW // 2, CH)); lr = _flip(ll)
    out.alpha_composite(ll, (P, -lift if step > 0 else 0)); out.alpha_composite(lr, (P + CW // 2 + CW % 2, -lift if step < 0 else 0))
    up = Image.new('RGBA', (OW, CH))
    # braços: 0 caídos (balanço), 1 garra para a frente (esq.), 2 abertos/erguidos, 3 os dois para a frente
    aL, aR = {0: (sway, -sway), 1: (-70, 10), 2: (-115, 115), 3: (-60, 60)}.get(arm, (0, 0))
    al = L['arm'].crop((0, 0, CW // 2, CH)); full = Image.new('RGBA', (CW, CH)); full.alpha_composite(al, (0, 0))
    up.alpha_composite(_rot(_pad(full), aL, (SH_L[0] + P, SH_L[1])))
    fr = _flip(full); up.alpha_composite(_rot(_pad(fr), aR, (CW - 1 - SH_L[0] + P, SH_L[1])))
    up.alpha_composite(_pad(L['torso']))
    hd = Image.new('RGBA', (CW, CH)); j = int(jaw * .5)
    if j: a = np.array(hd); x0, y0 = A.Canvas.R(_c, 222, 320); x1, _ = A.Canvas.R(_c, 368, 0); a[y0:y0 + j + 2, x0:x1] = A.EYE[0]; hd = Image.fromarray(a)
    hd.alpha_composite(L['jaw'], (0, j)); hd.alpha_composite(L['head'])
    hd = hd.copy(); a = np.array(hd)
    if eye != "off":
        lk = max(-2, min(2, int(look)))
        for ex, ey in EYES:
            x = ex + lk; a[ey - 1:ey + 1, x - 1:x + 2] = A.EYE[1]; a[ey - 1, x - 1] = A.EYE[3]; a[ey - 1, x] = A.EYE[2]
            if eye == "narrow": a[ey - 2, x - 2:x + 3] = A.BODY[1]
    hd = _rot(_pad(Image.fromarray(a)), -tilt * 2.2, (NECK[0] + P, NECK[1]))
    up.alpha_composite(hd)
    out.alpha_composite(up, (int(lean), int(crouch)))
    return out
if __name__ == '__main__':
    poses = [dict(), dict(step=1), dict(arm=1, lean=6), dict(arm=2, jaw=16), dict(arm=3, crouch=8, tilt=6), dict(jaw=18, tilt=-8, look=2, eye="narrow")]
    sh = Image.new('RGBA', (OW * len(poses), CH), (30, 28, 40, 255))
    for i, p in enumerate(poses): sh.alpha_composite(nm_pose(**p), (i * OW, 0))
    sh.resize((sh.width * 3, sh.height * 3), Image.NEAREST).save('/tmp/claude-0/s/284223536938/scratchpad/frames/nm4_poses.png')
