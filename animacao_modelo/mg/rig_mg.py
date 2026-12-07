"""Rig da Mangle (peças separadas), braços posáveis dos Toys com ferramentas, ferramentas desenhadas."""
import math
from functools import lru_cache
from PIL import Image, ImageDraw
import chars_mg
import chars5 as C5
from chars5 import cap, SE, SR, joint, eye, teeth, finish, polish, BK, hand
from chars_mg import CRM, SAL, BOW, toy, puppet, bb

# ---------------- ferramentas (60x60, empunhadura no centro, cabeça para cima) ----------------
OL = "#120818"
@lru_cache(None)
def tool_img(name):
    L = Image.new("RGBA", (60, 60)); d = ImageDraw.Draw(L)
    if name == "mic":  # microfone do Freddy usado como martelo
        d.rectangle([27, 26, 33, 50], fill="#2a2a30", outline=OL); d.line([29, 28, 29, 48], fill="#5a5a64")
        d.ellipse([20, 6, 40, 28], fill="#4a4a54", outline=OL); [d.line([22, y, 38, y], fill="#7a7a84") for y in (12, 17, 22)]; d.ellipse([24, 9, 29, 13], fill="#c8c8d0"); d.rectangle([25, 26, 35, 30], fill="#8a8a94", outline=OL)
    elif name == "wrench":  # chave inglesa
        d.rounded_rectangle([26, 14, 34, 52], 3, fill="#9aa8b8", outline=OL); d.line([28, 16, 28, 50], fill="#d8e0e8")
        d.ellipse([17, 0, 43, 22], fill="#9aa8b8", outline=OL); d.rectangle([25, 0, 35, 10], fill=(0, 0, 0, 0)); d.line([25, 0, 25, 10], fill=OL); d.line([35, 0, 35, 10], fill=OL); d.line([25, 10, 35, 10], fill=OL)
        d.ellipse([20, 3, 25, 8], fill="#d8e0e8")
    elif name == "screw":  # chave de fenda
        d.rounded_rectangle([24, 28, 36, 54], 4, fill="#d02a2a", outline=OL); [d.line([x, 31, x, 51], fill="#ff7a6a") for x in (27, 31)]
        d.rectangle([28, 4, 32, 28], fill="#c8d0d8", outline=OL); d.line([29, 5, 29, 27], fill="#ffffff"); d.polygon([(28, 4), (32, 4), (31, 0), (29, 0)], fill="#c8d0d8", outline=OL)
    elif name == "tape":  # fita adesiva prateada
        d.ellipse([12, 12, 48, 48], fill="#b8c0c8", outline=OL); d.ellipse([16, 16, 44, 44], fill="#d8e0e8"); d.ellipse([22, 22, 38, 38], fill="#8a6a40", outline=OL); d.ellipse([25, 25, 35, 35], fill=(0, 0, 0, 0), outline=OL)
        d.polygon([(44, 36), (58, 44), (56, 50), (42, 42)], fill="#c8d0d8", outline=OL)
    elif name == "oil":  # almotolia
        d.rounded_rectangle([16, 30, 42, 54], 5, fill="#c03030", outline=OL); d.line([19, 33, 19, 50], fill="#ff7060"); d.polygon([(20, 30), (38, 30), (32, 22), (26, 22)], fill="#e0b040", outline=OL)
        d.line([29, 22, 44, 2], fill=OL, width=4); d.line([29, 22, 44, 2], fill="#e0b040", width=2)
    elif name == "pliers":  # alicate (decorativo na parede)
        d.line([24, 54, 29, 24], fill=OL, width=6); d.line([36, 54, 31, 24], fill=OL, width=6); d.line([24, 54, 29, 24], fill="#d02a2a", width=4); d.line([36, 54, 31, 24], fill="#d02a2a", width=4)
        d.polygon([(27, 24), (33, 24), (31, 4), (29, 4)], fill="#9aa8b8", outline=OL); d.ellipse([27, 21, 33, 27], fill="#5a6a7e", outline=OL)
    return L
def tool_rot(name, ang):  # gira em torno da empunhadura (centro)
    return tool_img(name).rotate(-ang, resample=Image.NEAREST, center=(30, 30))

# ---------------- Toys com braços posáveis (IK de 2 ossos) ----------------
_ARMS0 = C5.arms; _CAP = []
def _arms(d, cx, y0, arm, B, H_, hands=(True, True), metal=(False, False), skip=(False, False), sw=29):
    if _CAP: _CAP[0] = (cx, y0, B, H_, sw); return
    return _ARMS0(d, cx, y0, arm, B, H_, hands, metal, skip, sw)
C5.arms = _arms
SEG = 42
def ik(sh, ha, side):
    dx, dy = ha[0] - sh[0], ha[1] - sh[1]; D = math.hypot(dx, dy) or 1
    if D > 2 * SEG - 1: k = (2 * SEG - 1) / D; ha = (sh[0] + dx * k, sh[1] + dy * k); dx, dy, D = dx * k, dy * k, 2 * SEG - 1
    h = math.sqrt(max(0, SEG * SEG - D * D / 4)); mx, my = sh[0] + dx / 2, sh[1] + dy / 2; px, py = -dy / D, dx / D
    c1, c2 = (mx + px * h, my + py * h), (mx - px * h, my - py * h)
    el = c1 if (c1[0] - mx) * side + (c1[1] - my) * .6 > (c2[0] - mx) * side + (c2[1] - my) * .6 else c2
    return el, ha
@lru_cache(512)
def toy_body(who, **kw): pass
_BC = {}
def rig_body(who, **kw):
    k = (who, tuple(sorted(kw.items())))
    if k not in _BC:
        _CAP[:] = [None]; im = toy(who, arm=1, mic=False, **kw); info = _CAP[0]; _CAP.clear(); _BC[k] = (im, info)
    return _BC[k]
def rig_arms(info, hl, hr, tl=None, tr=None, hide=(False, False)):
    """hl/hr: mãos em coords do sprite 140x200; tl/tr: (ferramenta, ângulo°). Devolve camada só com os braços."""
    cx, y0, B, H_, sw = info; L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); out = []
    for s, ha, tool, hd in ((-1, hl, tl, hide[0]), (1, hr, tr, hide[1])):
        if hd: out.append(None); continue
        sh = (cx + s * sw, 80 + y0); el, ha = ik(sh, ha, s); out.append(ha)
        cap(d, sh, el, 11, B); joint(d, el, 3); cap(d, el, ha, 9, B)
        if tool: t_ = tool_rot(*tool); L.alpha_composite(t_, (int(ha[0] - 30), int(ha[1] - 30))); d = ImageDraw.Draw(L)
        hand(d, ha, H_, tool is None)
    return finish(polish(L, 2, 11), 51, 4), out

# ---------------- Mangle em peças ----------------
PIV = {"head": (70, 52), "armL": (46, 68), "armR": (94, 68), "legL": (55, 118), "legR": (85, 118), "torso": (70, 90)}
ORDER = ("legL", "legR", "armR", "torso", "armL", "head")
@lru_cache(None)
def mf_layer(part, var="on"):
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70
    if part in ("legL", "legR"):
        s = -1 if part == "legL" else 1; fx = cx + s * 15; fy = 188
        SR(d, [cx + s * 15 - 13, 116, cx + s * 15 + 12, 150], CRM, 9); joint(d, (cx + s * 15, 152), 4); SR(d, [fx - 9, 152, fx + 9, fy - 10], CRM, 6)
        SR(d, [fx - 13, fy - 12, fx + 13, fy], CRM, 5); [d.ellipse([fx + o - 2, fy - 4, fx + o + 2, fy], fill=SAL[1], outline=SAL[0]) for o in (-8, -3, 2, 7)]
        if s > 0: d.line([cx + 18, 128, cx + 22, 132], fill="#7a2a40", width=3); d.line([cx + 22, 132, cx + 18, 142], fill="#7a2a40", width=3)
    elif part == "torso":
        SR(d, [cx - 25, 108, cx + 25, 124], SAL, 6)
        T = [(cx - 25, 64), (cx + 25, 64), (cx + 21, 84), (cx + 16, 108), (cx - 16, 108), (cx - 21, 84)]
        d.polygon([(x + (1 if x > cx else -1), y + 1) for x, y in T], fill=BK[0]); d.polygon(T, fill=CRM[1]); d.polygon([(cx + 16, 64), (cx + 25, 64), (cx + 21, 84), (cx + 16, 108), (cx + 10, 108)], fill=CRM[0])
        d.line([cx - 22, 66, cx - 18, 86], fill=CRM[2], width=2)
        C = [(cx - 15, 66), (cx + 13, 66), (cx + 15, 78), (cx + 8, 94), (cx - 1, 100), (cx - 10, 94), (cx - 17, 78)]; d.polygon(C, fill=SAL[1], outline=SAL[0]); d.polygon([(cx - 13, 68), (cx - 4, 68), (cx - 12, 80)], fill=SAL[2])
        d.polygon([(cx - 14, 56), (cx - 2, 61), (cx - 14, 66)], fill=BOW[1], outline=BOW[0]); d.polygon([(cx + 14, 56), (cx + 2, 61), (cx + 14, 66)], fill=BOW[1], outline=BOW[0]); d.ellipse([cx - 3, 58, cx + 3, 64], fill=BOW[2], outline=BOW[0])
        d.rectangle([cx - 4, 52, cx + 4, 58], fill="#5a5a64", outline=BK[0])  # pescoço (encaixe)
    elif part == "armL":  # gancho
        sh = (cx - 24, 68); e, h = (-34, 76), (-36, 98); cap(d, sh, (cx + e[0], e[1]), 9, CRM); joint(d, (cx + e[0], e[1]), 3); cap(d, (cx + e[0], e[1]), (cx + h[0], h[1]), 8, CRM)
        hx, hy = cx + h[0], h[1] + 4; d.rectangle([hx - 3, hy - 4, hx + 3, hy + 2], fill="#3a3a44"); d.arc([hx - 9, hy, hx + 5, hy + 18], 0, 210, fill="#2a2a30", width=3)
    elif part == "armR":
        sh = (cx + 24, 68); e, h = (34, 82), (38, 106); cap(d, sh, (cx + e[0], e[1]), 9, CRM); joint(d, (cx + e[0], e[1]), 3); cap(d, (cx + e[0], e[1]), (cx + h[0], h[1]), 8, CRM)
        hx, hy = cx + h[0], h[1]; SE(d, [hx - 6, hy - 5, hx + 6, hy + 6], CRM, 1); [d.line([hx + o, hy + 4, hx + o, hy + 9], fill=CRM[0], width=2) for o in (-3, 0, 3)]
    elif part == "head":
        hx = cx
        for s in (-1, 1): d.polygon([(hx + s * 12, 18), (hx + s * 22, 6), (hx + s * 26, 22)], fill=CRM[0]); d.polygon([(hx + s * 13, 18), (hx + s * 21, 9), (hx + s * 24, 21)], fill=SAL[1])
        SE(d, [hx - 24, 14, hx + 24, 50], CRM, 4); [d.polygon([(hx + s * 22, 30), (hx + s * 32, 36), (hx + s * 22, 42)], fill=CRM[1], outline=CRM[0]) for s in (-1, 1)]
        if var == "back":  # nuca (cabeça ao contrário)
            d.line([hx, 18, hx, 48], fill=CRM[0], width=2); d.ellipse([hx - 6, 26, hx + 6, 36], fill="#8a8a94", outline=BK[0]); [d.point((hx + o, 31), fill="#2a2a30") for o in (-3, 0, 3)]
        else:
            jaw = 6 if var in ("glow", "happy") else 2
            SE(d, [hx - 10, 34, hx + 10, 56 + jaw], SAL, 2); d.rectangle([hx - 8, 46, hx + 8, 48 + jaw], fill="#2a0810"); teeth(d, hx - 7, hx + 7, 46, 3, 3); teeth(d, hx - 7, hx + 7, 46 + jaw, 2, 3)
            d.ellipse([hx - 4, 34, hx + 4, 39], fill="#1a0a10")
            for s in (-1, 1):
                ex = hx + s * 10; d.ellipse([ex - 8, 21, ex + 8, 35], fill=SAL[1])
                mode = {"on": "on", "glow": "glow", "off": "off", "stun": "stun", "happy": "on"}.get(var, "on"); eye(d, ex, 28, "#e8c020", mode, lid=CRM[1] if mode == "on" else None, lash=s, w=5, h=5)
                d.ellipse([hx + s * 17 - 5, 36, hx + s * 17 + 5, 46], fill=BOW[1], outline=BOW[0])
    return finish(L, 41, 0)
MS = .46  # escala da Mangle no mundo
def canon_world(part, MX, MY): px, py = PIV[part]; return MX + (px - 70) * MS, MY + (py - 188) * MS
def mangle_img(state, MX, MY, headvar="on", wires=True, raw=False):
    """state: {parte: (wx, wy, rot)} posição do pivô no mundo. Devolve (imagem do mundo recortada, (x0,y0))."""
    O = (90, 70); big = Image.new("RGBA", (320, 340)); d = ImageDraw.Draw(big)
    def to_s(wx, wy): return (wx - MX) / MS + 70 + O[0], (wy - MY) / MS + 188 + O[1]
    if wires:
        for p in ORDER:
            if p == "torso" or p not in state: continue
            cx_, cy_ = to_s(*canon_world(p, MX, MY)); wx, wy, _ = state[p]; px, py = to_s(wx, wy)
            if math.hypot(px - cx_, py - cy_) > 6:
                sag = 10; mid = ((cx_ + px) / 2, max(cy_, py) + sag)
                for off, c in ((0, "#c03030"), (3, "#3a3a48"), (-3, "#e0c040")): d.line([(cx_ + off, cy_), (mid[0] + off, mid[1]), (px + off, py)], fill=c, width=2)
    for p in ORDER:
        if p not in state: continue
        wx, wy, rot = state[p]; px0, py0 = PIV[p]; sx, sy = to_s(wx, wy)
        lay = mf_layer(p, headvar if p == "head" else "on"); P = Image.new("RGBA", big.size); P.paste(lay, (int(sx - px0), int(sy - py0)))
        if rot: P = P.rotate(-rot, resample=Image.NEAREST, center=(sx, sy))
        big.alpha_composite(P)
    if raw: return big, (MX - (70 + O[0]) * MS, MY - (188 + O[1]) * MS)
    W_, H_ = round(big.width * MS), round(big.height * MS)
    B4 = big.resize((big.width * 2, big.height * 2), Image.NEAREST).resize((W_, H_), Image.LANCZOS); B4.putalpha(B4.getchannel("A").point(lambda v: 255 if v > 110 else 0))
    return B4, (MX - (70 + O[0]) * MS, MY - (188 + O[1]) * MS)
def assembled(MX, MY, **rot):
    return {p: (*canon_world(p, MX, MY), rot.get(p, 0)) for p in ORDER}
