"""FvF Etapa 1 v2: Freddy e Foxy (FNaF1) redesenhados a partir das referências. 140x200, pés em (70,188), contorno automático e sombreamento em 3 tons."""
import os, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
H = os.path.dirname(os.path.abspath(__file__)); OL = (18, 10, 8, 255)
def SE(d, b, c, k=3):  # elipse sombreada: escuro, base, brilho
    x0, y0, x1, y1 = b; d.ellipse(b, fill=c[0]); d.ellipse([x0, y0, x1 - k, y1 - k], fill=c[1])
    w, h = x1 - x0, y1 - y0; d.ellipse([x0 + w * .18, y0 + h * .12, x0 + w * .45, y0 + h * .35], fill=c[2])
def SR(d, b, c, k=2):
    x0, y0, x1, y1 = b; d.rounded_rectangle(b, 3, fill=c[0]); d.rounded_rectangle([x0, y0, x1 - k, y1 - k], 3, fill=c[1]); d.line([x0 + 2, y0 + 2, x0 + 2, y1 - 4], fill=c[2], width=2)
def finish(lay, seed, dirt):
    a = lay.getchannel("A"); r = random.Random(seed); px = lay.load()
    for _ in range(dirt):  # sujeira / desgaste
        x, y = r.randrange(140), r.randrange(200)
        if a.getpixel((x, y)) > 0: c = px[x, y]; px[x, y] = (int(c[0] * .78), int(c[1] * .78), int(c[2] * .78), 255)
    out = Image.new("RGBA", lay.size); ol = Image.new("RGBA", lay.size, OL); ol.putalpha(a.filter(ImageFilter.MaxFilter(3))); out.alpha_composite(ol); out.alpha_composite(lay); return out
# ---------------- FREDDY ----------------
FB = ("#5a3216", "#8a5226", "#b0763e"); FT = ("#b07a4c", "#d8a676", "#f0c898"); MET = ("#4a4a52", "#8c8c98", "#d0d0dc"); BLK = ("#0c0a0c", "#1e1c22", "#3a3840")

import math as _m
LA=31   # comprimento de cada segmento do braço (braço total 62 px: a mão pendurada chega ao meio da coxa)
def _clamp(S,T,R=2*LA-1):
    dx,dy=T[0]-S[0],T[1]-S[1]; r=_m.hypot(dx,dy)
    return T if r<=R else (S[0]+dx*R/r,S[1]+dy*R/r)
def _ik(S,T,side,L1=LA,L2=LA):
    dx,dy=T[0]-S[0],T[1]-S[1]; r=_m.hypot(dx,dy)
    if r<1e-6: return (S[0]+side*L1,S[1]+L1)
    dd=min(r,L1+L2-.5); ux,uy=dx/r,dy/r; a=(L1*L1-L2*L2+dd*dd)/(2*dd); h=_m.sqrt(max(0,L1*L1-a*a)); px,py=-uy,ux
    c1=(S[0]+ux*a+px*h,S[1]+uy*a+py*h); c2=(S[0]+ux*a-px*h,S[1]+uy*a-py*h)
    sc=lambda c: side*(c[0]-S[0])+.3*c[1]
    return c1 if sc(c1)>sc(c2) else c2   # cotovelo para fora/baixo (nunca cruza o peito)
HANDSF=None
HANDS=None   # ((xL,yL),(xR,yR)) mãos em coordenadas do sprite 140x200 (antes de crouch); None = pose padrão
def freddy(lean=0, crouch=0, jaw=0, step=0, arm=0, eyes="on", mic=True, hurt=False, tilt=0, hat=0):
    """arm: 0 normal, 1 braços abertos (ameaça), 2 empurrão para frente. eyes: on/off/glow"""
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = crouch
    for s, sx in ((-1, 58), (1, 82)):  # pernas segmentadas + juntas metálicas + pés com dedos
        fx = sx + s * step * 6; ty = 186 - (4 if (step and s == (1 if step > 0 else -1)) else 0)
        SR(d, [sx - 8 + lean // 3, 140 + y0, sx + 8 + lean // 3, 158 + y0], FB); d.rectangle([sx - 5 + lean // 4, 158 + y0, sx + 5 + lean // 4, 161 + y0], fill=MET[1])
        SR(d, [fx - 8, 161 + y0 // 2, fx + 8, ty - 6], FB); SE(d, [fx - 13, ty - 9, fx + 13, ty + 2], FB, 2)
        d.line([fx - 13, ty, fx + 13, ty], fill=FT[1], width=2)
        for t in (-5, 1, 7): d.line([fx + t - 2, ty - 7, fx + t - 2, ty - 2], fill=FB[0])
    SR(d, [cx - 22, 126 + y0, cx + 22, 144 + y0], FB)  # pélvis
    d.rectangle([cx - 16, 124 + y0, cx + 16, 127 + y0], fill=MET[1])
    SE(d, [cx - 30, 74 + y0, cx + 30, 132 + y0], FB, 4); SE(d, [cx - 19, 84 + y0, cx + 17, 130 + y0], FT, 3)  # tronco + barriga
    def armseg(sh, el, ha, side):
        d.line([sh, el], fill=FB[1], width=14); d.line([el, ha], fill=FB[1], width=12); d.line([(sh[0] - side * 4, sh[1]), (el[0] - side * 4, el[1])], fill=FB[0], width=4)
        d.ellipse([el[0] - 3, el[1] - 3, el[0] + 3, el[1] + 3], fill=MET[1]); SE(d, [ha[0] - 8, ha[1] - 7, ha[0] + 8, ha[1] + 9], FB, 2)
    shL, shR = (cx - 27, 86 + y0), (cx + 27, 86 + y0)
    if arm == 1: armseg(shL, (cx - 44, 84 + y0), (cx - 52, 70 + y0), -1); armseg(shR, (cx + 44, 84 + y0), (cx + 52, 70 + y0), 1)
    elif arm == 2: armseg(shL, (cx - 20, 98 + y0), (cx + 2, 96 + y0), -1); armseg(shR, (cx + 40, 96 + y0), (cx + 56, 94 + y0), 1)
    else:
        if HANDS:
            hL=_clamp(shL,(HANDS[0][0]+lean,HANDS[0][1]+y0)); hR=_clamp(shR,(HANDS[1][0]+lean,HANDS[1][1]+y0))
            armseg(shL, _ik(shL,hL,-1), hL, -1); armseg(shR, _ik(shR,hR,1), hR, 1)
            if mic: d.rectangle([hL[0]-2, hL[1]-14, hL[0]+3, hL[1]+4], fill=BLK[1]); SE(d, [hL[0]-6, hL[1]-22, hL[0]+7, hL[1]-10], MET, 2)
        else:
            armseg(shL, (cx - 36, 108 + y0), (cx - 18 if mic else cx - 36, 104 + y0 if mic else 126 + y0), -1); armseg(shR, (cx + 36, 108 + y0), (cx + 36, 126 + y0), 1)
        if mic and not HANDS: d.rectangle([cx - 21, 88 + y0, cx - 16, 104 + y0], fill=BLK[1]); SE(d, [cx - 25, 80 + y0, cx - 12, 92 + y0], MET, 2); d.point([(cx - 20, 84 + y0), (cx - 17, 86 + y0)], fill=MET[0])
    if hurt:  # ombro danificado: fios e metal expostos
        d.ellipse([cx + 18, 78 + y0, cx + 32, 92 + y0], fill=BLK[1]); d.line([cx + 22, 82 + y0, cx + 28, 90 + y0], fill="#c84020"); d.line([cx + 26, 80 + y0, cx + 24, 90 + y0], fill="#3a8ad0"); d.point((cx + 25, 85 + y0), fill=MET[2])
    # gravata
    d.polygon([(cx - 13, 74 + y0), (cx - 2, 79 + y0), (cx - 13, 85 + y0)], fill=BLK[1]); d.polygon([(cx + 13, 74 + y0), (cx + 2, 79 + y0), (cx + 13, 85 + y0)], fill=BLK[1]); d.rectangle([cx - 3, 76 + y0, cx + 3, 82 + y0], fill=BLK[2])
    hx, hy = cx + tilt, 50 + y0  # cabeça
    for s in (-1, 1): SE(d, [hx + s * 22 - 10, hy - 24, hx + s * 22 + 10, hy - 4], FB, 2); d.ellipse([hx + s * 22 - 5, hy - 19, hx + s * 22 + 5, hy - 9], fill=FT[0]); d.rectangle([hx + s * 14 - 2, hy - 16, hx + s * 14 + 2, hy - 12], fill=MET[2])
    SE(d, [hx - 25, hy - 22, hx + 25, hy + 22], FB, 4)
    jy = jaw; SE(d, [hx - 18, hy + 6 + jy, hx + 18, hy + 26 + jy], FT, 2); d.rectangle([hx - 14, hy + 8 + jy, hx + 14, hy + 12 + jy], fill="#2a0c08")
    for t in range(-12, 13, 5): d.rectangle([t + hx - 1, hy + 9 + jy, t + hx + 2, hy + 12 + jy], fill="#f4efe6")  # dentes de baixo
    SE(d, [hx - 15, hy - 1, hx + 15, hy + 12], FT, 2)  # focinho
    for t in range(-12, 13, 5): d.rectangle([t + hx - 1, hy + 10, t + hx + 2, hy + 13], fill="#f4efe6")
    for q in ((-12, 5), (-9, 8), (10, 5), (13, 8), (-14, 9), (11, 9)): d.point((hx + q[0], hy + q[1]), fill=FB[0])  # pintinhas
    SE(d, [hx - 7, hy - 6, hx + 7, hy + 1], BLK, 1)  # nariz
    for s in (-1, 1):
        ex = hx + s * 10
        if eyes == "off": d.ellipse([ex - 6, hy - 14, ex + 6, hy - 4], fill="#050304")
        else:
            d.ellipse([ex - 6, hy - 14, ex + 6, hy - 4], fill="#050304"); d.ellipse([ex - 5, hy - 13, ex + 5, hy - 5], fill="#f4f2ee" if eyes == "on" else "#050304")
            ic = "#3a8ae0" if eyes == "on" else "#ffffff"; d.rectangle([ex - 2, hy - 11, ex + 2, hy - 7], fill=ic); d.point((ex, hy - 9), fill="#000" if eyes == "on" else "#ffffff"); d.point((ex - 1, hy - 10), fill="#ffffff")
        d.line([ex - 7, hy - 17 + (1 if s > 0 else 0), ex + 6, hy - 18 - (1 if s > 0 else 0)], fill=BLK[0], width=3)  # sobrancelhas
    ht = hat  # cartola (hat = inclinação em px)
    d.polygon([(hx - 17, hy - 20 + ht), (hx + 17, hy - 20 - ht), (hx + 17, hy - 17 - ht), (hx - 17, hy - 17 + ht)], fill=BLK[1])
    d.polygon([(hx - 10, hy - 20 + ht // 2), (hx - 10 + ht, hy - 42 + ht // 2), (hx + 10 + ht, hy - 42 - ht // 2), (hx + 10, hy - 20 - ht // 2)], fill=BLK[1]); d.line([hx - 8, hy - 38, hx - 8, hy - 23], fill=BLK[2], width=2)
    d.line([(hx - 10, hy - 24), (hx + 10, hy - 24 - ht)], fill="#2c2a30", width=2)
    return finish(L, 1, 180)
# ---------------- FOXY ----------------
XR = ("#6a1810", "#a83222", "#d05a40"); XP = ("#8a3a34", "#c06058", "#e08a80"); XS = ("#3a1c10", "#6a3a20", "#8e5630"); MT = ("#55565e", "#a8aab4", "#e6e8f0")
def foxy(lean=0, crouch=0, jaw=6, step=0, hook=1, eye="on", tilt=0, run=False):
    """hook: 0 abaixado, 1 erguido, 2 investida (estendido)."""
    L = Image.new("RGBA", (140, 200)); d = ImageDraw.Draw(L); cx = 70 + lean; y0 = crouch
    for s, sx in ((-1, 60), (1, 80)):  # canelas de endoesqueleto + pés metálicos
        fx = sx + s * step * 9 + lean // 4; ty = 187 - (5 if (step and s == (1 if step > 0 else -1)) else 0)
        d.rectangle([sx - 3 + lean // 3, 144 + y0, sx + 3 + lean // 3, 152 + y0], fill=MT[1])
        d.line([(sx + lean // 3, 150 + y0), (fx, ty - 4)], fill=MT[0], width=7); d.line([(sx + lean // 3, 150 + y0), (fx, ty - 4)], fill=MT[1], width=5)
        mx, my = (sx + lean // 3 + fx) // 2, (150 + y0 + ty) // 2; d.ellipse([mx - 4, my - 4, mx + 4, my + 4], fill=MT[2], outline=MT[0])
        d.polygon([(fx - 9, ty), (fx - 6, ty - 6), (fx + 7, ty - 6), (fx + 11, ty)], fill=MT[1]); d.line([fx - 8, ty - 1, fx + 10, ty - 1], fill=MT[2])
    SR(d, [cx - 20, 122 + y0, cx + 20, 146 + y0], XS)  # calção marrom rasgado
    for t in range(-18, 19, 7): d.polygon([(cx + t, 146 + y0), (cx + t + 3, 152 + y0), (cx + t + 6, 146 + y0)], fill=XS[1])
    d.rectangle([cx + 6, 134 + y0, cx + 11, 140 + y0], fill=MT[0])  # buraco no calção
    SR(d, [cx - 21, 86 + y0, cx + 21, 126 + y0], XP)  # tronco rosado gasto
    d.rectangle([cx - 4 + tilt // 2, 74 + y0, cx + 4 + tilt // 2, 90 + y0], fill=MT[1]); d.line([cx - 2 + tilt // 2, 76 + y0, cx - 2 + tilt // 2, 88 + y0], fill=MT[2])  # pescoço de metal
    for (a, b, w, h) in ((-12, 92, 14, 10), (4, 108, 10, 12), (-6, 116, 8, 5)):
        d.polygon([(cx + a, b + y0), (cx + a + w, b + y0 + 2), (cx + a + w - 2, b + y0 + h), (cx + a + 2, b + y0 + h - 2)], fill="#1a1214"); d.line([cx + a + 3, b + y0 + 4, cx + a + w - 4, b + y0 + 5], fill=MT[1])
    # braço do endoesqueleto (mão metálica)
    sL = (cx + 24, 90 + y0); d.ellipse([sL[0] - 5, sL[1] - 5, sL[0] + 5, sL[1] + 5], fill=MT[1])
    if HANDSF:                                                                   # braço livre com cotovelo (IK): ombro -> cotovelo -> mão metálica com dedos
        hf = _clamp(sL, (HANDSF[0] + lean, HANDSF[1] + y0)); ef = _ik(sL, hf, 1)
        d.line([sL, ef], fill=XR[1], width=10); d.line([ef, hf], fill=MT[1], width=4); d.ellipse([ef[0] - 3, ef[1] - 3, ef[0] + 3, ef[1] + 3], fill=MT[1])
        fx_, fy_ = int(hf[0]), int(hf[1]); [d.line([fx_ - 3 + k * 3, fy_, fx_ - 3 + k * 3, fy_ + 6], fill=MT[2]) for k in range(3)]
    else:
        d.line([sL, (cx + 30, 112 + y0)], fill=XR[1], width=10)
        d.line([(cx + 30, 112 + y0), (cx + 32, 126 + y0)], fill=MT[1], width=4); [d.line([cx + 29 + k * 2, 126 + y0, cx + 29 + k * 2, 132 + y0], fill=MT[2]) for k in range(3)]
    # braço do gancho
    sR = (cx - 24, 90 + y0); hk = [(cx - 32, 122 + y0), (cx - 40, 70 + y0), (cx - 62, 92 + y0)][hook] if not run else (cx - 40, 98 + y0)
    if HANDS: hk = (HANDS[0][0] + lean, HANDS[0][1] + y0)
    if HANDS: hk = _clamp(sR, hk); el = _ik(sR, hk, -1)
    else: el = ((sR[0] + hk[0]) // 2 - 6, (sR[1] + hk[1]) // 2 + 4)
    d.ellipse([sR[0] - 5, sR[1] - 5, sR[0] + 5, sR[1] + 5], fill=MT[1])
    d.line([sR, el], fill=XR[1], width=10); d.line([el, hk], fill=XR[1], width=9); d.ellipse([el[0] - 3, el[1] - 3, el[0] + 3, el[1] + 3], fill=MT[1])
    d.rectangle([hk[0] - 5, hk[1] - 3, hk[0] + 5, hk[1] + 3], fill=MT[1]); hy_ = hk[1] - 3
    d.line([(hk[0], hy_), (hk[0], hy_ - 12)], fill=MT[1], width=4); d.arc([hk[0] - 16, hy_ - 26, hk[0] + 2, hy_ - 8], 180, 360, fill=MT[2], width=4); d.line([(hk[0] - 15, hy_ - 17), (hk[0] - 13, hy_ - 12)], fill=MT[2], width=3); d.point((hk[0] - 6, hy_ - 25), fill="#ffffff")
    hx, hy = cx + tilt, 58 + y0  # cabeça
    for s in (-1, 1):
        d.polygon([(hx + s * 9, hy - 16), (hx + s * 25, hy - 46), (hx + s * 27, hy - 12)], fill=XR[1]); d.polygon([(hx + s * 13, hy - 17), (hx + s * 24, hy - 39), (hx + s * 24, hy - 16)], fill=XP[1])
        d.rectangle([hx + s * 12 - 2, hy - 18, hx + s * 12 + 2, hy - 14], fill=MT[2])
        d.polygon([(hx + s * 20, hy + 2), (hx + s * 38, hy - 2), (hx + s * 30, hy + 4), (hx + s * 40, hy + 8), (hx + s * 22, hy + 10)], fill=XR[1])  # tufos da bochecha
    SE(d, [hx - 22, hy - 20, hx + 22, hy + 14], XR, 4)
    for t in (-3, 0, 3): d.line([hx + t, hy - 20, hx + t * 2, hy - 27], fill=XR[0], width=2)  # topete
    o = max(2, jaw)  # boca aberta: interior escuro, dentes (2 dourados)
    d.rounded_rectangle([hx - 15, hy + 2, hx + 15, hy + 14 + o], 5, fill=XR[1]); d.rectangle([hx - 12, hy + 6, hx + 12, hy + 10 + o], fill="#5a0c10")
    for t in range(-10, 11, 5): d.polygon([(hx + t - 2, hy + 6), (hx + t + 2, hy + 6), (hx + t, hy + 10)], fill="#e8b04a" if t == 5 else "#f4efe6")
    for t in range(-8, 9, 5): d.polygon([(hx + t - 2, hy + 10 + o), (hx + t + 2, hy + 10 + o), (hx + t, hy + 6 + o)], fill="#e8b04a" if t == -3 else "#f4efe6")
    SE(d, [hx - 13, hy - 4, hx + 13, hy + 7], XR, 2); SE(d, [hx - 6, hy - 6, hx + 6, hy + 1], ("#050304", "#141012", "#3a3036"), 1)  # focinho + nariz
    d.line([hx - 20, hy - 15, hx + 18, hy - 12], fill="#0a0808", width=2)  # alça do tapa-olho
    SE(d, [hx - 17, hy - 15, hx - 3, hy - 3], ("#050304", "#141012", "#4a4048"), 2)  # tapa-olho (lado dele direito)
    ex = hx + 10; d.ellipse([ex - 6, hy - 15, ex + 6, hy - 3], fill="#050304"); d.ellipse([ex - 5, hy - 14, ex + 5, hy - 4], fill="#f2eedf" if eye == "on" else "#050304")
    if eye != "off": d.rectangle([ex - 2, hy - 11, ex + 2, hy - 7], fill="#e8c020"); d.point((ex, hy - 9), fill="#000" if eye == "on" else "#ffe060")
    d.line([ex - 7, hy - 19, ex + 6, hy - 16], fill=XR[0], width=3)  # sobrancelha
    return finish(L, 2, 200)
def flip(im): return im.transpose(Image.FLIP_LEFT_RIGHT)
if __name__ == "__main__":
    P = [freddy(), freddy(jaw=7, tilt=-3, arm=1), freddy(step=1, lean=4), freddy(arm=2, lean=8, mic=False, hurt=True, hat=3, eyes="glow"),
         foxy(), foxy(lean=14, step=1, run=True, crouch=6), foxy(lean=14, step=-1, run=True, crouch=4), foxy(lean=10, hook=2, jaw=12), foxy(hook=1, jaw=14, eye="glow")]
    sh = Image.new("RGBA", (140 * len(P), 200 + 160), "#120e14")
    for i, s in enumerate(P): sh.alpha_composite(s, (i * 140, 0))
    for i, s in enumerate((P[0], P[4], P[8])): sh.alpha_composite(s.crop((30, 0, 110, 75)).resize((160, 150), Image.NEAREST) if False else s.crop((25, 0, 115, 80)).resize((180, 160), Image.NEAREST), (30 + i * 230, 190))
    sh.resize((sh.width * 3, sh.height * 3), Image.NEAREST).convert("RGB").save(os.path.join(H, "folha_modelo_v2.png")); print("ok")
