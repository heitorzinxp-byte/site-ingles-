"""Springtrap sombrio (pedido do criador para SML): mesmo modelo de sbj/chars3.spring, sem alterá-lo.
Pós-processo: pelúcia apodrecida mais escura e dessaturada, sombra de baixo para cima, contorno frio de luz de recorte,
órbitas fundas com pupilas de alfinete brilhando, maxilar entreaberto, rasgo na bochecha com fios. API igual a spring()."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..", p) for p in ("fvf", "sbj")]
from chars3 import spring

def spring_dark(step=0, lean=0, tilt=0, eyes="on", arm=0, crouch=0, jaw=0):
    im = spring(step=step, lean=lean, tilt=tilt, eyes="off", arm=arm, crouch=crouch, jaw=jaw + 3)
    a = np.asarray(im, dtype=np.float32).copy(); rgb = a[..., :3]; al = a[..., 3] > 0
    g = rgb.mean(axis=2, keepdims=True)
    rgb[:] = g + (rgb - g) * .55  # dessatura
    rgb[..., 0] *= 1.04; rgb[..., 2] *= .82  # puxa para oliva podre
    yy = np.arange(200, dtype=np.float32)[:, None, None]
    rgb *= .66 - .30 * np.clip((yy - 70) / 120, 0, 1)  # escurece e afunda as pernas na sombra
    rgb[:] = np.clip((rgb - 18) * 1.12 + 14, 0, 255)  # contraste nas sombras
    # luz de recorte fria: borda do lado esquerdo da silhueta
    edge = al & ~np.roll(al, 1, axis=1); edge[:, 0] = False
    rgb[edge] = rgb[edge] * .4 + np.array([96, 126, 140]) * .6
    a[..., :3] = rgb; out = Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA"); d = ImageDraw.Draw(out)
    hx, hy = 70 + lean + tilt, 48 + crouch
    d.rectangle([hx - 19, hy + 1, hx - 14, hy + 9], fill="#0a0604")  # rasgo na bochecha
    d.line([hx - 18, hy + 2, hx - 17, hy + 9], fill="#7a2418"); d.line([hx - 15, hy + 3, hx - 16, hy + 8], fill="#5a6a30")
    for s in (-1, 1):  # órbitas fundas + pupila de alfinete
        ex = hx + s * 10
        d.ellipse([ex - 7, hy - 11, ex + 7, hy + 1], fill="#050302")
        d.polygon([(ex - s * 9, hy - 15), (ex + s * 8, hy - 9), (ex + s * 8, hy - 5), (ex - s * 9, hy - 10)], fill="#10140a")  # sobrancelha em V, olhar de raiva
        if eyes != "off":
            hot = eyes == "glow"; px, py = ex - s, hy - 5
            if hot:
                for (ox, oy) in ((-2, 0), (2, 0), (0, -2), (0, 2)): d.point((px + ox, py + oy), fill="#6a5418")
            d.rectangle([px - 1, py - 1, px + 1, py + 1], fill="#c8a24a" if hot else "#6a6250"); d.point((px, py), fill="#fff6d8")
    for k, t in enumerate(range(-11, 12, 4)):  # dentes amarelados e manchados, com falhas
        if k in (1, 4): d.rectangle([hx + t, hy + 8, hx + t + 2, hy + 11], fill="#0a0604")
        else: d.point((hx + t + 1, hy + 11), fill="#6a5a30"); d.point((hx + t + 2, hy + 15 + jaw + 3), fill="#5a4a28")
    for (cx, cy) in ((70 + lean - 30, 116 + crouch), ((70 + lean + 62, 72 + crouch) if arm else (70 + lean + 30, 116 + crouch))):  # garras
        for k in range(3): d.line([cx - 6 + k * 5, cy + 7, cx - 7 + k * 5, cy + 14], fill="#b8b4a0"); d.point((cx - 7 + k * 5, cy + 14), fill="#ffffff")
    return out

if __name__ == "__main__":  # comparação antes/depois
    from chars3 import spring as sp0
    S = [sp0(), sp0(arm=1, step=1, eyes="glow"), spring_dark(), spring_dark(arm=1, step=1, eyes="glow"), spring_dark(eyes="glow", crouch=4, lean=4)]
    sh = Image.new("RGBA", (140 * len(S), 206), "#14121a")
    for i, s in enumerate(S): sh.alpha_composite(s, (i * 140, 3))
    sh.resize((sh.width * 3, sh.height * 3), Image.NEAREST).save("spring_dark_cmp.png"); print("ok")
