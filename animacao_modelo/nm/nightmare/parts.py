# Desenha as peças do Nightmare em pixel art (canvas lógico 192x256), fiel às referências em references/.
# Cada peça é desenhada na pose de repouso em coordenadas globais, sombreada com rampa limitada + dithering
# ordenado, contorno de 1 px e luz de recorte (vermelho à esquerda, azul à direita). Depois é recortada
# para o próprio PNG e o manifesto nightmare.rig.json guarda pivôs, pais e ordem de desenho.
import json, os, math
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt
H = os.path.dirname(os.path.abspath(__file__)); W0, H0 = 192, 256
def hx(c): c = c.lstrip("#"); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
OUT = hx("07060a")
BODY = [hx(c) for c in ("050508", "0b0a10", "131219", "1e1d26", "2f2e3a")]
PLATE = [hx(c) for c in ("08080c", "111017", "1b1a22", "2a2934", "403f4c")]
TEETH = [hx(c) for c in ("4a4e66", "8a8ea4", "c4c2c8", "e8e4dc")]
HAT = [hx(c) for c in ("1e2606", "4e6a0a", "8aac14", "c8dc30")]
BOW = [hx(c) for c in ("5a7000", "9ac400", "c8ee10", "f0ff70")]
RRIM, BRIM = hx("8a1424"), hx("3a5ab8")
BAY = np.array([[0, 2], [3, 1]]) / 4
def shade(mask, ramp, light=(-.6, -.8), rim=True, depth_w=.55):
    m = mask.astype(bool); h, w = m.shape; out = np.zeros((h, w, 4), np.uint8)
    if not m.any(): return out
    d = distance_transform_edt(m); ys, xs = np.nonzero(m); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    dn = np.clip(d / max(2, min(6, d.max())), 0, 1)
    yy, xx = np.mgrid[0:h, 0:w]; u = (xx - (x0 + x1) / 2) / max(1, (x1 - x0) / 2); v = (yy - (y0 + y1) / 2) / max(1, (y1 - y0) / 2)
    dirt = .5 - .5 * np.clip(u * light[0] * -1 * -1 * 1 + v * light[1] * -1 * -1, -1, 1) * -1
    val = depth_w * dn + (1 - depth_w) * dirt
    n = len(ramp); q = val * (n - 1) + (BAY[yy % 2, xx % 2] - .375) * .5; idx = np.clip(np.round(q), 0, n - 1).astype(int)
    col = np.array(ramp)[idx]; out[..., :3] = col; out[..., 3] = m * 255
    edge = m & (d <= 1.0)
    if rim:
        L = np.zeros_like(m); L[:, 1:] = ~m[:, :-1]; R = np.zeros_like(m); R[:, :-1] = ~m[:, 1:]
        inner = m & (d > 1) & (d <= 2.0)
        out[inner & np.roll(L, 1, 1) & (u < -.3)] = (*RRIM, 255); out[inner & np.roll(R, -1, 1) & (u > .3)] = (*BRIM, 255)
    out[edge] = (*OUT, 255)
    return out
def M(fn):  # máscara global desenhada com PIL
    im = Image.new("L", (W0, H0)); fn(ImageDraw.Draw(im)); return np.array(im) > 0
def capsule(p, q, r):
    def f(d): d.line([p, q], fill=255, width=2 * r); [d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=255) for c in (p, q)]
    return f
# ---------------- geometria de repouso (coordenadas globais) ----------------
NECK, HEADC = (98, 82), (99, 42)
SH = {"L": (54, 98), "R": (142, 98)}; EL = {"L": (32, 126), "R": (164, 126)}; WR = {"L": (21, 147), "R": (175, 147)}
HIP = {"L": (80, 166), "R": (116, 166)}; KN = {"L": (72, 198), "R": (124, 198)}; AN = {"L": (68, 230), "R": (128, 230)}
JAW_HINGE = (99, 72)
P = {}  # nome -> (rgba global, pivô global, pai)
def put(name, rgba, pivot, parent): P[name] = (rgba, pivot, parent)
def details(rgba, fn):
    im = Image.fromarray(rgba); fn(ImageDraw.Draw(im)); return np.array(im)
def lines_in(mask, segs, col):  # linhas de painel só dentro da máscara
    im = Image.new("L", (W0, H0)); d = ImageDraw.Draw(im)
    for s in segs: d.line(s, fill=255)
    return (np.array(im) > 0) & mask & (distance_transform_edt(mask) > 1)
def build():
    # ---- pernas ----
    for s, sg in (("L", -1), ("R", 1)):
        m = M(lambda d: (capsule(HIP[s], KN[s], 14)(d), d.polygon([(HIP[s][0] - 15, HIP[s][1] - 4), (HIP[s][0] + 15, HIP[s][1] - 4), (KN[s][0] + 13, KN[s][1]), (KN[s][0] - 13, KN[s][1])], fill=255)))
        a = shade(m, PLATE); pl = lines_in(m, [[(HIP[s][0] - 10, 172), (HIP[s][0] + 10, 170)], [(KN[s][0] - 9, 184), (KN[s][0] + 9, 182)]], 1); a[pl] = (*OUT, 255)
        put("thigh_" + s, a, HIP[s], "pelvis")
        m = M(lambda d: (capsule(KN[s], AN[s], 11)(d), d.polygon([(KN[s][0] - 13, KN[s][1] + 4), (KN[s][0] + 13, KN[s][1] + 4), (AN[s][0] + 10, AN[s][1] - 2), (AN[s][0] - 10, AN[s][1] - 2)], fill=255)))
        a = shade(m, BODY); pl = lines_in(m, [[(KN[s][0] - 8, 206 + k * 8), (KN[s][0] + 8, 206 + k * 8)] for k in range(3)], 1); a[pl] = (*OUT, 255)
        kc = M(lambda d: d.ellipse([KN[s][0] - 10, KN[s][1] - 8, KN[s][0] + 10, KN[s][1] + 8], fill=255)); kk = shade(kc, PLATE); a[kc] = kk[kc]
        put("shin_" + s, a, KN[s], "thigh_" + s)
        fx = AN[s][0] + sg * 2
        m = M(lambda d: (d.ellipse([fx - 25, 226, fx + 25, 251], fill=255), d.rectangle([fx - 12, 220, fx + 12, 236], fill=255)))
        a = shade(m, PLATE, depth_w=.4)
        def toes(d):
            for t in (-18, -6, 6, 18): d.arc([fx + t - 6, 240, fx + t + 6, 252], 180, 360, fill=OUT)
            d.line([fx - 14, 234, fx + 14, 234], fill=OUT)
        a = details(a, toes); put("foot_" + s, a, AN[s], "shin_" + s)
    # ---- pélvis ----
    m = M(lambda d: d.rounded_rectangle([62, 148, 134, 176], 10, fill=255)); a = shade(m, BODY)
    a = details(a, lambda d: (d.ellipse([94, 153, 102, 161], fill=hx("33323e"), outline=OUT), d.point((97, 155), fill=hx("64636f")))); put("pelvis", a, (98, 150), "root")
    # ---- tronco (barril) ----
    tm = M(lambda d: (d.ellipse([50, 80, 146, 164], fill=255), d.rectangle([58, 84, 138, 122], fill=255)))
    a = shade(tm, BODY, depth_w=.6)
    pl = lines_in(tm, [[(70, 104), (84, 100)], [(126, 104), (112, 100)], [(68, 124), (78, 128)], [(128, 124), (118, 128)], [(98, 120), (98, 130)]], 1); a[pl] = (*OUT, 255)
    put("torso", a, (98, 150), "root")
    # mecânica do abdômen: fenda com dentes (barriga)
    am = M(lambda d: d.rounded_rectangle([66, 138, 130, 154], 6, fill=255)); a = np.zeros((H0, W0, 4), np.uint8); a[am] = (*hx("0a0306"), 255)
    def bteeth(d):
        for x in range(68, 128, 4): L = 5 + (x * 7) % 3; d.polygon([(x, 139), (x + 3, 139), (x + 1, 139 + L)], fill=TEETH[2], outline=TEETH[0]); d.polygon([(x + 2, 153), (x + 5, 153), (x + 3, 153 - L + 1)], fill=TEETH[2], outline=TEETH[0])
        d.rounded_rectangle([66, 138, 130, 154], 6, outline=OUT)
    a = details(a, bteeth); put("abdomen_mechanics", a, (98, 150), "torso")
    # gravata
    def bow(d):
        d.polygon([(82, 104), (97, 112), (82, 121)], fill=255); d.polygon([(114, 104), (99, 112), (114, 121)], fill=255); d.rectangle([95, 109, 101, 115], fill=255)
    bm = M(bow); a = shade(bm, BOW, rim=False, depth_w=.3); a = details(a, lambda d: (d.rectangle([95, 109, 101, 115], fill=BOW[0], outline=OUT), d.line([87, 109, 92, 111], fill=BOW[3]), d.line([109, 109, 104, 111], fill=BOW[1])))
    put("bowtie", a, (98, 112), "torso")
    # ---- braços ----
    for s, sg in (("L", -1), ("R", 1)):
        m = M(lambda d: d.ellipse([SH[s][0] - 18, SH[s][1] - 15, SH[s][0] + 18, SH[s][1] + 14], fill=255)); a = shade(m, PLATE)
        a = details(a, lambda d: (d.arc([SH[s][0] - 10, SH[s][1] - 8, SH[s][0] + 10, SH[s][1] + 10], 200, 340, fill=OUT), d.point((SH[s][0] + sg * 6, SH[s][1] + 4), fill=PLATE[4])))
        put("shoulder_" + s, a, SH[s], "torso")
        m = M(capsule(SH[s], EL[s], 11)); a = shade(m, BODY); pl = lines_in(m, [[(int(SH[s][0] + (EL[s][0] - SH[s][0]) * t) - 7, int(SH[s][1] + (EL[s][1] - SH[s][1]) * t) - 5), (int(SH[s][0] + (EL[s][0] - SH[s][0]) * t) + 5, int(SH[s][1] + (EL[s][1] - SH[s][1]) * t) + 7)] for t in (.35, .65)], 1); a[pl] = (*OUT, 255)
        put("upper_arm_" + s, a, SH[s], "shoulder_" + s)
        m = M(capsule(EL[s], WR[s], 10)); a = shade(m, BODY); e = M(lambda d: d.ellipse([EL[s][0] - 8, EL[s][1] - 8, EL[s][0] + 8, EL[s][1] + 8], fill=255)); ee = shade(e, PLATE); a[e] = ee[e]
        put("forearm_" + s, a, EL[s], "upper_arm_" + s)
        # mão: palma + 4 dedos com garras + polegar
        wx, wy = WR[s]
        def hand(d):
            d.ellipse([wx - 12, wy - 8, wx + 12, wy + 13], fill=255)
            for k, (dx, dy) in enumerate(((-10, 14), (-4, 17), (3, 17), (9, 13))):
                fx, fy = wx + sg * dx * 1.2, wy + dy + 3; d.line([(wx + sg * dx * .5, wy + 8), (fx, fy)], fill=255, width=6)
            d.line([(wx - sg * 10, wy + 2), (wx - sg * 16, wy + 11)], fill=255, width=6)
        hm = M(hand); a = shade(hm, BODY, depth_w=.4)
        def claws(d):
            for (dx, dy, cl) in ((-10, 14, 9), (-4, 17, 10), (3, 17, 10), (9, 13, 8)):
                fx, fy = wx + sg * dx * 1.2, wy + dy + 3; tx, ty = fx + sg * dx * .35, fy + cl + 4
                d.polygon([(fx - 3, fy), (fx + 3, fy), (tx, ty)], fill=TEETH[2], outline=OUT); d.line([(fx, fy + 1), (tx, ty - 1)], fill=TEETH[3]); d.point((fx - sg, fy + 1), fill=RRIM)
            tx, ty = wx - sg * 16, wy + 11; d.polygon([(tx - 3, ty), (tx + 3, ty), (tx - sg * 6, ty + 10)], fill=TEETH[2], outline=OUT)
            d.line([(wx - 6, wy + 2), (wx + 6, wy + 2)], fill=OUT)
        a = details(a, claws); put("hand_" + s, a, WR[s], "forearm_" + s)
    # ---- cabeça ----
    for s, base, tip in (("L", (84, 24), (71, 9)), ("R", (114, 24), (128, 9))):
        a = np.zeros((H0, W0, 4), np.uint8); a = details(a, lambda d: (d.line([base, tip], fill=OUT, width=5), d.line([base, tip], fill=PLATE[4], width=3)))
        put("speaker_mount_" + s, a, base, "head_shell")
        cx, cy = tip; m = M(lambda d: d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=255)); a = shade(m, PLATE, rim=False)
        def grille(d):
            d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=PLATE[0])
            for k in range(-6, 7, 2): w_ = int((49 - k * k) ** .5); d.line([cx - w_, cy + k, cx + w_, cy + k], fill=PLATE[4] if k < 0 else PLATE[3])
            d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], outline=OUT)
            for k in (-1, 1): d.line([(cx + k * 9, cy - 3), (cx + k * 11, cy - 1), (cx + k * 10, cy + 2)], fill=PLATE[2])  # fios
        a = details(a, grille); put("speaker_" + s, a, tip, "head_shell")
    hm = M(lambda d: (d.ellipse([62, 14, 136, 72], fill=255), d.ellipse([56, 40, 142, 76], fill=255)))
    a = shade(hm, PLATE, depth_w=.5)
    pl = lines_in(hm, [[(76, 30), (84, 26)], [(118, 26), (126, 34)], [(70, 50), (78, 46)], [(128, 50), (120, 46)], [(104, 20), (108, 30)]], 1); a[pl] = (*OUT, 255)
    def sockets(d):
        for ex, ey in ((89, 40), (109, 42)): d.ellipse([ex - 7, ey - 4, ex + 7, ey + 5], fill=OUT); d.arc([ex - 7, ey - 7, ex + 7, ey + 3], 200, 340, fill=PLATE[0], width=2)
        for x, y in ((74, 36), (124, 38), (100, 22)): d.point((x, y), fill=PLATE[4])
    a = details(a, sockets)
    def menace(d):  # sobrancelha mecânica angulosa, placas quebradas e fios
        for sg, ex, ey in ((-1, 89, 40), (1, 109, 42)):
            d.polygon([(ex + sg * 10, ey - 12), (ex - sg * 2, ey - 7), (ex - sg * 9, ey - 3), (ex - sg * 9, ey - 6), (ex + sg * 9, ey - 15)], fill=PLATE[3], outline=OUT)
        for x, y, sg in ((60, 46, -1), (63, 60, -1), (138, 48, 1), (135, 62, 1), (90, 15, 0), (122, 22, 1)):
            d.polygon([(x, y), (x + 4 * (sg or 1), y + 3), (x, y + 6)], fill=hx("00000000") if False else OUT)
        for (x, y, sg) in ((62, 32, -1), (136, 30, 1), (70, 20, -1)):
            d.line([(x, y), (x + sg * 4, y - 2), (x + sg * 6, y + 1), (x + sg * 9, y - 1)], fill=PLATE[2])
        d.line([(80, 28), (86, 34), (84, 40)], fill=OUT); d.line([(114, 24), (118, 30)], fill=OUT)
    a = details(a, menace); put("head_shell", a, NECK, "torso")
    for s, (ex, ey) in (("L", (89, 41)), ("R", (109, 43))):
        a = np.zeros((H0, W0, 4), np.uint8)
        a = details(a, lambda d: (d.rectangle([ex - 2, ey - 1, ex + 1, ey + 1], fill=hx("ff2a20")), d.point((ex - 1, ey - 1), fill=hx("ffd0c0")), d.point([(ex - 3, ey), (ex + 2, ey)], fill=hx("7a0a10"))))
        put("eye_" + s, a, (ex, ey), "head_shell")
    # cartola pequena inclinada
    def hat(d):
        c, s_ = math.cos(math.radians(-8)), math.sin(math.radians(-8)); o = (106, 19)
        R_ = lambda x, y: (o[0] + x * c - y * s_, o[1] + x * s_ + y * c)
        d.polygon([R_(-13, -1), R_(13, -1), R_(13, 3), R_(-13, 3)], fill=255); d.polygon([R_(-8, -19), R_(8, -19), R_(8, 0), R_(-8, 0)], fill=255)
    m = M(hat); a = shade(m, HAT, rim=False, depth_w=.3)
    def hatd(d):
        c, s_ = math.cos(math.radians(-8)), math.sin(math.radians(-8)); o = (106, 19); R_ = lambda x, y: (o[0] + x * c - y * s_, o[1] + x * s_ + y * c)
        d.polygon([R_(-8, -6), R_(8, -6), R_(8, -2), R_(-8, -2)], fill=hx("e8c020")); d.line([R_(-6, -17), R_(-6, -8)], fill=HAT[3]); d.line([R_(5, -17), R_(5, -8)], fill=HAT[0])
        d.polygon([R_(-13, -1), R_(13, -1), R_(13, 3), R_(-13, 3)], outline=OUT); d.polygon([R_(-8, -19), R_(8, -19), R_(8, 0), R_(-8, 0)], outline=OUT)
    a = details(a, hatd)
    put("hat", a, (106, 20), "head_shell")
    # boca: interior, mandíbula superior + dentes, mandíbula inferior + dentes
    m = M(lambda d: d.rounded_rectangle([62, 62, 136, 108], 12, fill=255)); a = np.zeros((H0, W0, 4), np.uint8); a[m] = (*hx("0a0306"), 255)
    a = details(a, lambda d: (d.rounded_rectangle([68, 74, 130, 102], 10, fill=hx("24060e")), d.line([82, 84, 116, 84], fill=hx("3a0a16"))))
    put("mouth_interior", a, JAW_HINGE, "head_shell")
    m = M(lambda d: (d.ellipse([56, 52, 142, 70], fill=255),)); a = shade(m, PLATE, depth_w=.45)
    a = details(a, lambda d: (d.line([62, 66, 136, 66], fill=OUT)))
    put("jaw_upper", a, JAW_HINGE, "head_shell")
    def uteeth(d):
        for i, x in enumerate(range(59, 137, 5)):
            L = 11 + int(6 * math.sin(i * 1.7) ** 2) + (4 if 76 < x < 120 else 0) - abs(x - 98) // 10; y = 67 - (abs(x - 98) // 14)
            d.polygon([(x, y), (x + 5, y), (x + 2, y + L)], fill=TEETH[2], outline=TEETH[0]); d.line([(x + 1, y + 1), (x + 2, y + L - 2)], fill=TEETH[3]); d.point((x + 4, y + 1), fill=TEETH[1])
    a = details(np.zeros((H0, W0, 4), np.uint8), uteeth); put("upper_teeth", a, JAW_HINGE, "jaw_upper")
    m = M(lambda d: (d.chord([60, 78, 138, 118], 0, 180, fill=255), d.rectangle([60, 92, 138, 98], fill=255))); a = shade(m, PLATE, depth_w=.5)
    a = details(a, lambda d: d.arc([70, 96, 128, 114], 20, 160, fill=OUT)); put("jaw_lower", a, JAW_HINGE, "head_shell")
    def lteeth(d):
        for i, x in enumerate(range(62, 134, 5)):
            L = 10 + int(5 * math.cos(i * 1.3) ** 2) + (3 if 78 < x < 118 else 0) - abs(x - 98) // 12; y = 96 - (abs(x - 98) // 12)
            d.polygon([(x, y), (x + 5, y), (x + 2, y - L)], fill=TEETH[2], outline=TEETH[0]); d.line([(x + 1, y - 1), (x + 2, y - L + 2)], fill=TEETH[3])
    a = details(np.zeros((H0, W0, 4), np.uint8), lteeth); put("lower_teeth", a, JAW_HINGE, "jaw_lower")
ORDER = ["speaker_mount_L", "speaker_mount_R", "pelvis", "thigh_L", "thigh_R", "shin_L", "shin_R", "foot_L", "foot_R", "torso", "abdomen_mechanics",
         "shoulder_L", "shoulder_R", "upper_arm_L", "upper_arm_R", "forearm_L", "forearm_R", "hand_L", "hand_R", "mouth_interior", "jaw_lower", "lower_teeth",
         "head_shell", "jaw_upper", "upper_teeth", "eye_L", "eye_R", "speaker_L", "speaker_R", "hat", "bowtie"]
if __name__ == "__main__":
    build(); man = {"canvas": [W0, H0], "feet": [98, 248], "order": ORDER, "parts": {}}
    for n, (rgba, piv, par) in P.items():
        al = rgba[..., 3] > 0; ys, xs = np.nonzero(al); x0, y0 = int(xs.min()), int(ys.min())
        Image.fromarray(rgba[y0:ys.max() + 1, x0:xs.max() + 1]).save(os.path.join(H, "parts", n + ".png"))
        man["parts"][n] = {"file": "parts/" + n + ".png", "origin_global": [x0, y0], "pivot_global": list(piv), "pivot_local": [piv[0] - x0, piv[1] - y0], "parent": par}
    json.dump(man, open(os.path.join(H, "nightmare.rig.json"), "w"), indent=1); print(len(P), "peças")
