"""FvF Etapa 3: ciclos de animação (listas de poses) + prévia GIF. Usar: frame(nome, i) -> sprite RGBA 140x200."""
from PIL import Image, ImageDraw
import chars
from functools import lru_cache
FR, FO = chars.freddy, chars.foxy
A = {
 "f_idle":   [(FR, dict(crouch=c)) for c in (0, 0, 1, 1)],
 "f_andar":  [(FR, dict(step=s, crouch=c, lean=l)) for s, c, l in ((1, 0, 2), (0, 2, 0), (-1, 0, -2), (0, 2, 0))],
 "f_risada": [(FR, dict(jaw=j, tilt=t, arm=1 if j > 3 else 0, crouch=c)) for j, t, c in ((0, 0, 0), (7, -3, 2), (3, 2, 0), (8, -4, 2), (2, 3, 0), (7, -2, 2))],
 "f_olhar":  [(FR, dict(tilt=t, eyes=e)) for t, e in ((0, "on"), (-2, "on"), (-4, "on"), (-4, "glow"))],
 "f_atingido": [(FR, dict(lean=l, crouch=c, hurt=True, hat=h, mic=False, jaw=3)) for l, c, h in ((-10, 4, 2), (-14, 8, 3), (-8, 6, 3), (-4, 2, 2))],
 "f_empurrao": [(FR, dict(arm=a, lean=l, crouch=c, hurt=True, mic=False, hat=2)) for a, l, c in ((0, -4, 4), (2, 6, 2), (2, 12, 0), (2, 8, 2))],
 "f_escuro": [(FR, dict(eyes="glow", step=s, crouch=c)) for s, c in ((1, 0), (0, 2), (-1, 0), (0, 2))],
 "x_idle":   [(FO, dict(jaw=j)) for j in (6, 6, 9, 6)],
 "x_corrida": [(FO, dict(lean=16, step=s, run=True, crouch=c, jaw=8)) for s, c in ((1, 6), (0, 2), (-1, 6), (0, 2))],
 "x_investida": [(FO, dict(lean=l, hook=h, jaw=j, crouch=c)) for l, h, j, c in ((4, 1, 6, 6), (8, 1, 10, 10), (18, 2, 14, 2), (22, 2, 14, 0), (14, 2, 10, 2))],
 "x_mordida": [(FO, dict(jaw=j, hook=1)) for j in (2, 14, 4, 16)],
 "x_procura": [(FO, dict(tilt=t, jaw=4, hook=0)) for t in (0, -4, -6, -4, 0, 4, 6, 4)],
 "x_colisao": [(FO, dict(lean=l, crouch=c, jaw=14, hook=0, eye=e)) for l, c, e in ((-12, 6, "on"), (-16, 12, "glow"), (-10, 8, "on"))],
}
@lru_cache(None)
def frame(nome, i, flip=False):
    fn, kw = A[nome][i % len(A[nome])]; s = fn(**kw); return chars.flip(s) if flip else s
def caido(i=0):  # Foxy caído: giro exato de 90° (sem distorcer pixels)
    s = chars.foxy(jaw=10, hook=0, eye="glow" if i % 2 else "on").transpose(Image.ROTATE_90); return s
if __name__ == "__main__":
    names = list(A); cols = 7; frames = []
    for k in range(8):
        sh = Image.new("RGBA", (cols * 140, 2 * 200), "#120e14")
        for j, nm in enumerate(names + ["caido"]):
            s = caido(k) if nm == "caido" else frame(nm, k)
            sh.alpha_composite(s, ((j % cols) * 140 + (0 if nm != "caido" else -30), (j // cols) * 200 + (0 if nm != "caido" else 40)))
        frames.append(sh.resize((sh.width * 2, sh.height * 2), Image.NEAREST).convert("P", palette=Image.ADAPTIVE))
    frames[0].save("previa_anim.gif", save_all=True, append_images=frames[1:], duration=125, loop=0); print("ok")
