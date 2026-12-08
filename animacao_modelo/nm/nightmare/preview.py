# QA: (a) parado (b) mandíbula aberta (c) ataque (d) folha de peças + comparação com as referências. "video" gera prévia 8 s.
import sys, os, subprocess
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from rig import NightmareRig, MAN, _img
R = NightmareRig()
def shot(name, t): R.play(name, t); return R.render()
def qa(out):
    ims = [shot("idle", 0), shot("jaw_open_close", .7), shot("attack_lunge", .52), shot("pose_hold", 0), shot("recoil", .3), shot("head_tilt", .8)]
    S = Image.new("RGBA", (256 * 6, 280), "#2a2a30")
    for k, im in enumerate(ims): S.alpha_composite(im, (k * 256, 0))
    S = S.resize((S.width * 2, S.height * 2), Image.NEAREST)
    ref = [Image.open(os.path.join(H, "references", f)).convert("RGB") for f in ("nightmare_ref_structure.jpg", "nightmare_ref_dark_render.jpg")]
    ref = [r.resize((round(r.width * 560 / r.height), 560)) for r in ref]
    T = Image.new("RGB", (S.width, 560 + 560 + 300), "#2a2a30"); T.paste(S.convert("RGB"), (0, 0)); x = 0
    for r in ref: T.paste(r, (x, 560)); x += r.width + 10
    T.paste(ims[0].resize((512, 560), Image.NEAREST).convert("RGB"), (x, 560), ims[0].resize((512, 560), Image.NEAREST))
    x = 0
    for n in MAN["order"]:
        im = _img(n); im2 = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
        if x + im2.width > T.width: break
        T.paste(im2, (x, 1120), im2); x += im2.width + 6
    T.save(out)
def video(out):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    seq = [("idle", 2.0), ("walk", 2.0), ("attack_lunge", 1.4), ("recoil", 1.0), ("idle", 1.6)]
    for name, d in seq:
        for i in range(int(d * 30)):
            R.play(name, i / 30); im = R.render(); bg = Image.new("RGB", (270, 480), "#16121c")
            bg.paste(Image.new("RGB", (270, 120), "#2a2632"), (0, 360)); x = 7 + (i / 30 * 30 if name == "walk" else 0) - 30
            bg.paste(im, (round(x), 360 - 260 + 20), im); p.stdin.write(bg.resize((1080, 1920), Image.NEAREST).tobytes())
    p.stdin.close(); p.wait()
if __name__ == "__main__":
    (video if sys.argv[1] == "video" else qa)(sys.argv[2])
