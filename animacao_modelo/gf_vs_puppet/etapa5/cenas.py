"""Etapa 5: as 6 cenas (42 s). Pixel art em 270x480 (12 fps), ampliada 4x; textos na resolução final."""
import os, sys, math, random, subprocess
from PIL import Image, ImageDraw, ImageFont
H_ = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H_, ".."); sys.path.insert(0, os.path.join(B, "etapa2"))
from base import gf_head, pp_head
SAL, SPR = os.path.join(B, "etapa3", "cenarios", "salao"), os.path.join(B, "etapa2", "sprites")
CW, CH, FY, WW, SC = 270, 480, 392, 540, 4
L = {n: Image.open(os.path.join(SAL, n + ".png")).convert("RGBA") for n in ("fundo", "meio", "mesas", "frente", "luz_acesa", "luz_apagada")}
PC = Image.open(os.path.join(B, "etapa3", "cenarios", "prize_corner", "prize_corner.png")).convert("RGBA")
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
F = lambda s: ImageFont.truetype(FONT, s)
_c = {}
def sp(c, a, i=0, flip=False):
    k = (c, a, i, flip)
    if k not in _c:
        im = Image.open(os.path.join(SPR, c, a, f"f{i:02d}.png")).convert("RGBA")
        _c[k] = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
    return _c[k]
def fade(im, a):
    im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: v * a // 255)); return im
def put(im, s, x, y=FY, shadow=True):
    if shadow: ImageDraw.Draw(im).ellipse([x - 30, FY - 4, x + 30, FY + 4], fill=(7, 6, 11, 200))
    im.alpha_composite(s, (int(x) - 70, int(y) - 188))
def salao(cam):
    cam = int(max(0, min(WW - CW, cam))); im = Image.new("RGBA", (CW, CH), "#0b0910")
    for n, f in (("fundo", .5), ("meio", 1), ("mesas", 1)): im.alpha_composite(L[n].crop((int(cam * f), 0, int(cam * f) + CW, CH)))
    return im, cam
def fin(im, cam, on=True, dark=0):
    im.alpha_composite(L["luz_acesa" if on else "luz_apagada"])
    d = ImageDraw.Draw(im)
    if on:
        for x in (60, 200, 340, 480): d.rectangle([x - cam // 2, 38, x - cam // 2 + 50, 42], fill="#cfe8ff")
    else: dark += 110
    if dark: im.alpha_composite(Image.new("RGBA", (CW, CH), (0, 0, 0, min(dark, 255))))
    im.alpha_composite(L["frente"].crop((int(cam * 1.4), 0, int(cam * 1.4) + CW, CH)))
    return im
def glitch(im, seed, k):
    if k <= 0: return im
    r = random.Random(seed); out = im.copy()
    for y in range(0, im.height, 4):
        if r.random() < k: out.paste(im.crop((0, y, im.width, y + 4)), (r.randint(-int(24 * k), int(24 * k)), y))
    d = ImageDraw.Draw(out)
    for _ in range(int(24 * k)): y = r.randrange(im.height); d.line([0, y, im.width, y], fill=(54, 224, 255, 150))
    return out
def static(im, seed, k):
    r = random.Random(seed); d = ImageDraw.Draw(im)
    for _ in range(int(2500 * k)):
        x, y = r.randrange(CW), r.randrange(CH); v = r.randrange(255); d.point((x, y), fill=(v, v, v, 255))
    return im
def box(d, x, y, s=14, col="#2b4a78", lid=0):
    d.rectangle([x - s, y - s, x + s, y + s], fill=col, outline="#0a0810"); d.rectangle([x - 2, y - s, x + 2, y + s], fill="#d8d0c8")
    d.rectangle([x - s, y - 2, x + s, y + 2], fill="#d8d0c8")
    d.rectangle([x - s - 2, y - s - 5 - lid, x + s + 2, y - s - lid], fill=col, outline="#0a0810")
def musicbox(d, x, y, k):
    d.rectangle([x - 10, y - 8, x + 10, y + 8], fill="#5a3a22", outline="#0a0810"); d.line([x + 10, y, x + 16, y - 6], fill="#c9a24a", width=2)
    d.arc([x - 18, y - 36, x + 18, y - 14], 0, 360, fill="#3a3346", width=3)
    if k > 0: d.arc([x - 18, y - 36, x + 18, y - 14], -90, -90 + int(360 * k), fill="#e0b648", width=3)
MASKS = ["#c49a32", "#5f6a8a", "#8a5a3a", "#b8b0a8"]
def mask(d, x, y, i):
    d.ellipse([x - 9, y - 11, x + 9, y + 11], fill=MASKS[i], outline="#0a0810")
    d.rectangle([x - 5, y - 3, x - 2, y], fill="#000"); d.rectangle([x + 2, y - 3, x + 5, y], fill="#000"); d.rectangle([x - 3, y + 5, x + 3, y + 6], fill="#000")
def ee(k): k = max(0., min(1., k)); return k * k * (3 - 2 * k)
def seg(t, a, b): return max(0., min(1., (t - a) / (b - a)))
def flick(t, times): return not any(a <= t < a + 0.09 for a in times)

TXT = []  # textos por quadro (na resolução final): (texto, y, tamanho, cor)
def pix_main(t, n):
    # ---------- CENA 1 ----------
    if t < 2:
        im = PC.copy(); d = ImageDraw.Draw(im); box(d, 135, 300, 20); k = .3 - .25 * t / 2
        musicbox(d, 70, 330, k)
        if k < .15 and n % 4 < 2: d.arc([52, 294, 88, 316], -90, -90 + int(360 * k), fill="#ff3b3b", width=3)
        if t > 1.2:
            g = int(6 * ee(seg(t, 1.2, 1.7)))
            for fx in (124, 130, 136, 142): d.line([(fx, 280), (fx + 1, 280 - g), (fx + 3, 280 - g)], fill="#16131f", width=2)
        return im if flick(t, (0.7,)) else fin_dark(im)
    if t < 4:
        im, cam = salao(150); put(im, sp("golden_freddy", "inclina_cabeca", 2, True), 170); im = fin(im, cam, flick(t, (2.4, 3.6)), 70)
        if 2.6 <= t < 2.85 or 3.3 <= t < 3.45: TXT.append(("IT'S ME", 900, 110, "#efe6d6"))
        return glitch(im, n, .25) if 2.6 <= t < 2.7 else im
    if t < 6:
        im = Image.new("RGBA", (CW, CH), "#07060b"); gf_head(ImageDraw.Draw(im), 135, 250, s=3, tilt=4 if t > 5.4 else 0, eyes="pin" if t > 5 else "none")
        return im
    # ---------- CENA 2 ----------
    if t < 8:
        im = PC.copy(); d = ImageDraw.Draw(im); musicbox(d, 70, 330, 0)
        sh = int(3 * seg(t, 6, 6.4)) * ((n % 2) * 2 - 1) if t < 6.4 else 0
        if t >= 6.4:
            k = seg(t, 6.4, 6.9); up = 1 - (1 - k) ** 3 + (0.08 * math.sin(k * math.pi) if k < 1 else 0)
            y = 268 + int(180 * (1 - up)) - int(3 * math.sin(t * 6) if t > 6.9 else 0)
            lay = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
            if k < 1:
                for g, al in ((24, 60), (12, 120)): lay.alpha_composite(fade(sp("puppet", "salto", 1), al), (65, y + g - 188))
            put(lay, sp("puppet", "salto" if k < 1 else "idle", 1 if k < 1 else (n // 2) % 4), 135, y, False)
            ImageDraw.Draw(lay).rectangle([0, 300, CW, CH], fill=(0, 0, 0, 0)); im.alpha_composite(lay)
            d = ImageDraw.Draw(im); r = random.Random(9); kk = seg(t, 6.4, 7.4)
            for _ in range(26):
                ang, v = r.uniform(3.4, 6.0), r.uniform(40, 140)
                x, yy = 135 + math.cos(ang) * v * kk, 290 + math.sin(ang) * v * kk + 120 * kk * kk
                if kk < 1: d.rectangle([x, yy, x + 2, yy + 1], fill=r.choice(["#d8d0c8", "#2b4a78", "#e0b648", "#7a2430"]))
            lid_y = 280 - int(260 * seg(t, 6.4, 6.8)); d.rectangle([110, lid_y - 6, 160, lid_y], fill="#2b4a78", outline="#0a0810")
        box(ImageDraw.Draw(im), 135 + sh, 300, 20, lid=0 if t < 6.4 else 999)
        if 6.4 <= t < 6.55: im.alpha_composite(Image.new("RGBA", (CW, CH), (180, 220, 255, 170)))
        return im
    if t < 10:
        k = ee(seg(t, 8, 10)); im, cam = salao(60 * k); px = 40 + 80 * k; hy = FY - 14 + int(2 * math.sin(t * 6))
        for g, a in ((24, 50), (12, 100)): im.alpha_composite(fade(sp("puppet", "idle", 0), a), (int(px - g - cam) - 70, hy - 188))
        put(im, sp("puppet", "idle", (n // 2) % 4), px - cam, hy); put(im, sp("golden_freddy", "idle", 0, True), 310 - cam)
        return fin(im, cam)
    if t < 12:
        im = Image.new("RGBA", (CW, CH), "#07060b"); pp_head(ImageDraw.Draw(im), 135, 240, 4, tilt=1, eyes="wide" if t > 11 else "pin"); return im
    # ---------- CENA 3 ----------
    if t < 17:
        im, cam = salao(135); d = ImageDraw.Draw(im); hy = FY - 14 + int(2 * math.sin(t * 6))
        throws = (12.4, 13.4, 14.4); gpos = [235, 195, 250, 215]; gi = sum(t >= a + .45 for a in throws)
        atk = any(a - .15 <= t < a + .2 for a in throws)
        put(im, sp("puppet", "golpe" if atk else "idle", 1 if atk else (n // 2) % 4), 100 - cam + 135, hy)
        if t >= 15:  # cópias falsas
            for x in (175, 255): put(im, fade(sp("golden_freddy", "idle", 0, True), 110), x - cam + 135)
        gx = gpos[min(gi, 3)]; tp = any(a + .35 <= t < a + .55 for a in throws)
        gs = sp("golden_freddy", "idle", 0, True); put(im, glitch(gs, n, .6) if tp else gs, gx - cam + 135)
        for i, a in enumerate(throws):
            k = seg(t, a, a + .45)
            if 0 < k < 1: x = 120 + (gpos[i] - 120) * k; y = 290 - 60 * math.sin(k * math.pi); box(d, int(x - cam + 135), int(y), 8, ("#7a2430", "#2b4a78", "#7a6a24")[i])
            elif k >= 1: box(d, gpos[i] - cam + 135 + 12, FY - 8, 8, ("#7a2430", "#2b4a78", "#7a6a24")[i])
        im = fin(im, cam, flick(t, (13.85, 14.85)))
        return glitch(im, n, .3) if tp else im
    if t < 20:
        im, cam = salao(135); hy = FY - 14 + int(2 * math.sin(t * 6)); fl = int(t) % 2 == 1
        put(im, sp("puppet", "idle", 2, fl), 120, hy)
        if t < 20.0: put(im, glitch(fade(sp("golden_freddy", "idle", 0, True), 110), n, .7), 175); put(im, glitch(fade(sp("golden_freddy", "idle", 0, True), 110), n + 1, .7), 255)
        return fin(im, cam, True, 50)
    # ---------- CENA 4 ----------
    if t < 23:
        im, cam = salao(135); put(im, sp("puppet", "defesa"), 135, FY - 14); im = fin(im, cam, flick(t, (21.0, 22.2)), 50)
        spots = [(330, 520), (720, 640), (420, 860), (760, 1080), (300, 1240)]
        for i, (x, y) in enumerate(spots):
            if t > 20.3 + i * .45 and (n + i) % 5: TXT.append(("IT'S ME", y, 64, "#efe6d6", x))
        return glitch(im, n, .15) if n % 7 == 0 else im
    if t < 26:
        im, cam = salao(135); d = ImageDraw.Draw(im); k = ee(seg(t, 23, 26)); put(im, sp("puppet", "defesa"), 90, FY - 14)
        if t > 24.5: box(d, 128, 300, 16, "#7a2430")
        gf_head(d, int(260 - 90 * k), 250, s=1.5 + 1.5 * k, jaw=int(4 * k), eyes="glow")
        return fin(im, cam)
    if t < 28:
        im, cam = salao(135); d = ImageDraw.Draw(im); k = seg(t, 26, 27)
        if t < 26.17:
            im = Image.new("RGBA", (CW, CH), (6, 4, 10, 255)); w = Image.new("RGBA", (140, 200), "#fff"); im.paste(w, (20, FY - 202), sp("puppet", "reacao")); return im
        put(im, sp("puppet", "reacao", 0 if t < 27 else 1), 90 - 30 * ee(k), FY - 14); r = random.Random(4)
        for _ in range(22):
            a, sp_ = r.uniform(0, 6.28), r.uniform(30, 90); x, y = 135 + math.cos(a) * sp_ * k, 300 + math.sin(a) * sp_ * k + 60 * k * k
            if k < 1: d.line([x, y, x + r.randint(-8, 8), y + r.randint(-8, 8)], fill=r.choice(["#d8d0c8", "#7a2430", "#e0b648"]), width=2)
        im = fin(im, cam); sh = int(3 * (1 - k)) * ((n % 2) * 2 - 1)
        return im.transform(im.size, Image.AFFINE, (1, 0, sh, 0, 1, 0)) if sh else im
    # ---------- CENA 5 ----------
    if t < 33:
        im, cam = salao(135); d = ImageDraw.Draw(im); hy = FY - 20 + int(2 * math.sin(t * 6))
        put(im, sp("puppet", "salto" if t < 31 else "golpe", 1), 100, hy)
        gx = 215 if t < 31.6 else (175 if t < 32.3 else 235); tp = 31.45 < t < 31.65 or 32.15 < t < 32.35
        gs = sp("golden_freddy", "idle", 0, True); put(im, glitch(gs, n, .6) if tp else gs, gx)
        im = fin(im, cam); d = ImageDraw.Draw(im)
        for i in range(4):
            if t < 31:
                a = t * 2 + i * math.pi / 2; rise = seg(t, 28, 29); mask(d, int(100 + 50 * math.cos(a)), int(FY - 60 - 120 * rise + 25 * math.sin(a)), i)
            else:
                k = seg(t, 31 + i * .3, 31.5 + i * .3); x = 100 + (gx - 100) * k + (40 * k if tp else 0); mask(d, int(x), int(260 - 20 * i + 30 * k), i)
        return glitch(im, n, .3) if tp else im
    if t < 35:
        k = seg(t, 33, 35); strobe = (n // 2) % 2 == 0
        im = Image.new("RGBA", (CW, CH), "#ffffff" if strobe and t > 33.4 else "#07060b"); d = ImageDraw.Draw(im)
        for r in (k * 80, k * 150, k * 230):
            if r > 4: d.ellipse([135 - r, 250 - r, 135 + r, 250 + r], outline="#36e0ff" if not strobe else "#000", width=3)
        gf_head(d, 135, 250, s=3, tilt=0, jaw=int(10 * seg(t, 33, 33.4)), eyes="glow")
        for i in range(4):
            a = i * 1.7 + 1; mask(d, int(135 + math.cos(a) * (60 + 160 * k)), int(250 + math.sin(a) * (60 + 160 * k)), i)
        return glitch(im, n, .2 * k)
    # ---------- CENA 6 (vitória do Golden Freddy + chamada) ----------
    if t < 37:
        k = seg(t, 35, 37); im, cam = salao(135)
        ps = glitch(sp("puppet", "reacao"), n, .3 + .7 * k)
        if k < .9: put(im, fade(ps, int(255 * (1 - k))), 95, FY - 14)
        put(im, sp("golden_freddy", "inclina_cabeca", 3, True), 210)
        im = fin(im, cam); im = glitch(im, 3, .2 + .6 * k)  # semente fixa = imagem "congelada"
        return static(im, n, .4 * k)
    im = Image.new("RGBA", (CW, CH), "#000")
    if t < 39:
        gf_head(ImageDraw.Draw(im), 135, 230, s=2.5, tilt=5, jaw=3, eyes="glow")
        TXT.extend([("VENCEDOR", 300, 80, "#e0b648"), ("GOLDEN FREDDY", 400, 96, "#ffffff")])
        return glitch(im, n, .15) if t < 37.3 else im
    if t < 40.5:
        TXT.extend([("VOCÊ CONCORDA", 760, 92, "#ffffff"), ("COM O RESULTADO?", 870, 92, "#ffffff"), ("Comenta aí!", 1040, 64, "#e0b648")])
        return im
    TXT.extend([("QUAL É A", 700, 92, "#ffffff"), ("PRÓXIMA LUTA?", 810, 92, "#e0b648"), ("Diz nos comentários", 960, 58, "#cfc6b6"),
            ("quem você quer ver!", 1030, 58, "#cfc6b6"), ("INSCREVA-SE", 1230, 84, "#ff3b3b")])
    return im

HOOK, END = 2.5, 48.5
def hook(t, n):
    im, cam = salao(135); hy = FY - 14 + int(2 * math.sin(t * 6))
    put(im, sp("puppet", "idle", (n // 2) % 4), 95, hy)
    put(im, sp("golden_freddy", "inclina_cabeca", 3 if 1.1 < t < 1.6 else 0, True), 190)
    im = fin(im, cam, flick(t, (0.35, 1.7, 1.85)), 20)
    if t > .5: TXT.append(("QUEM VENCE?", 420, 112, "#ffffff"))
    if t > .5: TXT.append(("GOLDEN FREDDY  vs  PUPPET", 560, 54, "#e0b648"))
    return glitch(im, n, .3) if .35 < t < .5 else im
DANCE = [("golden_freddy", "bloqueio", 0), ("golden_freddy", "idle", 0), ("golden_freddy", "inclina_cabeca", 2), ("golden_freddy", "idle", 0),
         ("golden_freddy", "golpe_pesado", 4), ("golden_freddy", "idle", 0)]
def ending(t, n):
    im, cam = salao(135); d = ImageDraw.Draw(im); beat = int((t - 37) * 4)  # 4 passos por segundo
    c, a, i = DANCE[beat % len(DANCE)]; s = sp(c, a, i, beat % 4 >= 2)
    y = 292 - (3 if beat % 2 else 0); x = 135 + (4 if beat % 4 in (1, 2) else -4)
    col = ((120, 20, 30, 60), (40, 70, 160, 60))[beat % 2]
    d.polygon([(110, 40), (160, 40), (200, 294), (70, 294)], fill=col); d.ellipse([62, 286, 208, 300], fill=col)
    put(im, s, x, y, False); im = fin(im, cam, True, 30)
    if t < 39.5: TXT.extend([("VENCEDOR", 300, 80, "#e0b648"), ("GOLDEN FREDDY", 400, 96, "#ffffff")])
    return im
def pix(t, n):
    TXT.clear()
    if t < HOOK: return hook(t, n)
    t -= HOOK
    return ending(t, n) if t >= 37 else pix_main(t, n)

def fin_dark(im):
    im = im.copy(); im.alpha_composite(Image.new("RGBA", (CW, CH), (0, 0, 0, 150))); return im

def text_layer(big):
    d = ImageDraw.Draw(big)
    for it in TXT:
        s, y, size, col = it[:4]; f = F(size); w = d.textlength(s, font=f); x = it[4] if len(it) > 4 else (1080 - w) / 2
        d.text((x + 6, y + 6), s, font=f, fill="#000000"); d.text((x, y), s, font=f, fill=col)


import json as _j
_CJ = _j.load(open(os.path.join(H_, "..", "..", "voz", "legendas.json")))["legendas"]
_PF = ImageFont.truetype(os.path.join(H_, "..", "..", "voz", "Silk-Bold.ttf"), 56)
def _chunks():
    out = []
    for g in _CJ:
        cur = []
        for w in g:
            tw = " ".join(x[2] for x in cur + [w]).upper()
            if cur and (_PF.getlength(tw) > 900 or len(cur) >= 4 or w[0] - cur[-1][1] > .35): out.append(cur); cur = []
            cur.append(w)
            if w[2][-1] in ".?!": out.append(cur); cur = []
        if cur: out.append(cur)
    for i, c in enumerate(out):
        end = min(c[-1][1] + .35, out[i + 1][0][0] if i + 1 < len(out) else 99); c.insert(0, (c[0][0] - .05, end))
    return out
CH_ = _chunks()
def legenda(big, t):
    d = ImageDraw.Draw(big); d.fontmode = "1"
    for c in CH_:
        (a, b), ws = c[0], c[1:]
        if not a <= t < b: continue
        txt = [w[2].upper() for w in ws]; full = " ".join(txt); x = (1080 - _PF.getlength(full)) / 2; y = 1400
        pop = 8 if t - a < 1 / 12 else 0  # entra subindo 1 quadro
        bw = _PF.getlength(full) + 48; d.rectangle([540 - bw / 2, y - 20 + pop, 540 + bw / 2, y + 76 + pop], fill="#0b0912", outline="#e0b648", width=4)
        for w, s_ in zip(ws, txt):
            on = w[0] <= t < w[1] + .05; col = "#e0b648" if on else "#f2e6c8"; yy = y + pop - (4 if on else 0)
            d.text((x + 4, yy + 4), s_, font=_PF, fill="#000000"); d.text((x, yy), s_, font=_PF, fill=col); x += _PF.getlength(s_ + " ")
DUR, FPS = HOOK + END, 12
out = os.path.join(H_, "gf_vs_puppet_sem_audio.mp4")
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "24", "-i", "-",
    "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-map", "0:v", "-map", "1:a",
    "-shortest", "-c:v", "libx264", "-crf", "17", "-tune", "animation", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709",
    "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
keys = []
for n in range(int(DUR * FPS)):
    t = n / FPS; im = pix(t, n).convert("RGB").resize((1080, 1920), Image.NEAREST); text_layer(im); legenda(im, t)
    b = im.tobytes(); ff.stdin.write(b); ff.stdin.write(b)
    if n % 24 == 12: keys.append(im.resize((180, 320), Image.NEAREST))
ff.stdin.close(); ff.wait()
sheet = Image.new("RGB", (180 * 8, 320 * 3))
for i, k in enumerate(keys[:24]): sheet.paste(k, ((i % 8) * 180, (i // 8) * 320))
sheet.save(os.path.join(H_, "quadros_por_segundo.png")); print("ok")
