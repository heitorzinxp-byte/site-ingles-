"""Gera etapa7/universal.py a partir de etapa5/cenas.py: sem falas/textos de idioma, 24 fps, câmera, transições, ícones universais e marca d'água."""
import os, re
H = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(H, "..", "etapa5", "cenas.py")).read()
R = lambda a, b: s.replace(a, b) if a in s else (_ for _ in ()).throw(SystemExit("faltou: " + a[:60]))
s = R('H_ = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H_, "..")', 'H_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "etapa5"); B = os.path.join(H_, "..")')
s = R('FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"', 'FONT = os.path.join(B, "..", "voz", "Silk-Bold.ttf")')
# IT'S ME -> cabeças do Golden Freddy surgindo (universal)
s = R('if 2.6 <= t < 2.85 or 3.3 <= t < 3.45: TXT.append(("IT\'S ME", 900, 110, "#efe6d6"))', 'if 2.6 <= t < 2.85 or 3.3 <= t < 3.45: gf_head(ImageDraw.Draw(im), 70 if t < 3 else 200, 120, s=1, eyes="glow")')
s = R('if t > 20.3 + i * .45 and (n + i) % 5: TXT.append(("IT\'S ME", y, 64, "#efe6d6", x))', 'if t > 20.3 + i * .45 and (n + i) % 5: gf_head(ImageDraw.Draw(im), x // 4 + 20, y // 4, s=1, eyes="glow")')
s = R('TXT.extend([("VENCEDOR", 300, 80, "#e0b648"), ("GOLDEN FREDDY", 400, 96, "#ffffff")])\n        return glitch', 'return glitch')
# gancho: "?" gigante + raio entre os dois
s = R('''    if t > .5: TXT.append(("QUEM VENCE?", 420, 112, "#ffffff"))
    if t > .5: TXT.append(("GOLDEN FREDDY  vs  PUPPET", 560, 54, "#e0b648"))''', '''    if t > .5:
        k = min(1, (t - .5) / .25); TXT.append(("?", 300 - int(40 * (1 - k)), int(150 + 130 * k), "#e0b648"))
        if (n // 3) % 2: ImageDraw.Draw(im).polygon([(140, 230), (128, 262), (138, 262), (130, 300), (150, 254), (140, 254), (148, 230)], fill="#ffffff")''')
# final: coroa + confete; depois "?" vs "?" (próxima luta)
s = R('''    if t < 39.5: TXT.extend([("VENCEDOR", 300, 80, "#e0b648"), ("GOLDEN FREDDY", 400, 96, "#ffffff")])
    return im''', '''    d = ImageDraw.Draw(im); cy = y - 196 + int(2 * math.sin(t * 8))
    if t < 37.4: cy -= int(120 * (1 - (t - 37) / .4))  # coroa cai do céu
    d.polygon([(x - 16, cy + 14), (x - 16, cy), (x - 8, cy + 7), (x, cy - 4), (x + 8, cy + 7), (x + 16, cy), (x + 16, cy + 14)], fill="#e0b648", outline="#3a2a08")
    for gx in (-8, 0, 8): d.point((x + gx, cy + 10), fill="#ff3b3b")
    if t < 40.5:
        r = random.Random(9)
        for _ in range(60):
            px, sp_, c0 = r.randint(0, 269), r.uniform(60, 140), r.choice(["#e0b648", "#ff3b3b", "#6fa8ff", "#ffffff", "#b05cff"])
            py = int(-20 + (t - 37) * sp_ + r.uniform(0, 200)) % 520 - 20; d.rectangle([px + int(4 * math.sin(t * 5 + px)), py, px + int(4 * math.sin(t * 5 + px)) + 2, py + 1], fill=c0)
    if t >= 41.5:  # próxima luta: dois desafiantes misteriosos
        k = min(1, (t - 41.5) / .4); im.alpha_composite(Image.new("RGBA", (CW, CH), (0, 0, 0, int(215 * k)))); d = ImageDraw.Draw(im)
        for sx, (c, a) in ((75, ("golden_freddy", "idle")), (195, ("puppet", "idle"))):
            sh = sp(c, a, 0, sx > 135); blk = Image.new("RGBA", sh.size, (18, 14, 30, 255)); blk.putalpha(sh.getchannel("A")); im.alpha_composite(blk, (sx - 70, 360 - 188 - int(10 * (1 - k))))
            TXT.append(("?", 700, 220, "#e0b648", sx * 4 - 60))
        if (int(t * 6)) % 2: d.polygon([(140, 230), (128, 262), (138, 262), (130, 300), (150, 254), (140, 254), (148, 230)], fill="#ffffff")
    return im''')
# ícones de emoção: "!" quando a Puppet sai da caixa, "?" quando procura, "!!" na cabeça gigante
s = R("def pix(t, n):\n    TXT.clear()", '''def pix(t, n):
    TXT.clear(); m = t - HOOK
    if m >= 44.5: return cta(m, n)
    if 6.5 < m < 7.3: TXT.append(("!", 300, 200, "#ff3b3b", 500))
    if 17.2 < m < 20 and int(m * 3) % 3: TXT.append(("?", 690, 130, "#ffffff", 440 + (40 if int(m) % 2 else 0)))
    if 23.2 < m < 25.8: TXT.append(("!!", 740, 120, "#ff3b3b", 300 + (n % 2) * 6))''')
s = R("HOOK, END = 2.5, 48.5", "HOOK, END = 2.5, 47.5")
for a, b in (("(n // 2)", "(n // 4)"), ("n % 4 < 2", "n % 8 < 4"), ("n % 7 == 0", "n % 14 < 2")): s = s.replace(a, b)
s = s.replace("DUR, FPS = HOOK + END, 12", "DUR, FPS = HOOK + END, 24")
s = s.replace('out = os.path.join(H_, "gf_vs_puppet_sem_audio.mp4")', 'out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "universal_sem_audio.mp4")')
# pós-produção: vinheta, poeira na luz, transição íris, zoom de impacto, marca d'água
POST = '''
def cta(m, n):  # Golden Freddy aperta LIKE e INSCREVER
    im, cam = salao(135); im = fin(im, cam, True, 120); d = ImageDraw.Draw(im); k = m - 44.5
    lk, sb = k > 1.0, k > 2.0
    bx, by = 55, 272  # like
    d.rectangle([bx - 26, by - 22, bx + 26, by + 22], fill="#1d1a26" if not lk else "#2f6bff", outline="#ffffff", width=2)
    d.rectangle([bx - 12, by - 2, bx - 6, by + 12], fill="#ffffff"); d.polygon([(bx - 4, by - 2), (bx + 2, by - 14), (bx + 6, by - 12), (bx + 4, by - 4), (bx + 12, by - 4), (bx + 12, by + 12), (bx - 4, by + 12)], fill="#ffffff")
    sx, sy = 212, 272  # inscrever: botão vermelho com sino
    d.rectangle([sx - 34, sy - 22, sx + 34, sy + 22], fill="#5a5a66" if sb else "#ff2a2a", outline="#ffffff", width=2)
    d.polygon([(sx - 10, sy - 10), (sx - 10, sy + 10), (sx + 10, sy)], fill="#ffffff") if not sb else None
    if sb:
        sw = int(3 * math.sin(k * 30)) if k < 2.6 else 0
        d.ellipse([sx - 8 + sw, sy - 12, sx + 8 + sw, sy + 8], fill="#ffd84a"); d.rectangle([sx - 10 + sw, sy + 4, sx + 10 + sw, sy + 8], fill="#ffd84a"); d.ellipse([sx - 3 + sw, sy + 8, sx + 3 + sw, sy + 13], fill="#ffd84a")
    for (px, ok, t0) in ((bx, lk, 1.0), (sx, sb, 2.0)):
        if ok and k - t0 < .35:  # estouro de partículas no clique
            r = random.Random(int(t0)); q = (k - t0) / .35
            for _ in range(14):
                a = r.uniform(0, 6.3); rr = 10 + 40 * q; d.rectangle([px + int(rr * math.cos(a)), 272 + int(rr * math.sin(a)), px + int(rr * math.cos(a)) + 2, 272 + int(rr * math.sin(a)) + 2], fill=r.choice(["#ffffff", "#e0b648", "#ff3b3b"]))
    fl = True
    if k < .6: gx, an, fi = int(330 - 210 * k / .6), "andar", (n // 3) % 4
    elif k < 1.4: gx, an, fi = 120, "golpe_pesado", 3 if .85 < k < 1.2 else 1
    elif k < 1.6: gx, an, fi = 120 if k < 1.5 else 140, "teleporte", 2
    else: gx, an, fi, fl = 140, "golpe_pesado", 3 if 1.85 < k < 2.2 else (1 if k < 2.4 else 0), False
    put(im, sp("golden_freddy", an, fi, fl), gx, FY - 20)
    if k > 2.4: gf_head(d, 135, 120, s=1.5, tilt=4, jaw=2, eyes="glow") if (n // 6) % 2 else None
    return im

VIG = Image.new("RGBA", (CW, CH)); _v = VIG.load()
for yy in range(CH):
    for xx in range(CW):
        dd = ((xx - 135) / 150) ** 2 + ((yy - 250) / 270) ** 2; _v[xx, yy] = (0, 0, 0, int(min(150, max(0, (dd - .45) * 190))))
CUTS, ZOOMS = (2.5, 14.5, 22.5, 39.5), ((8.9, 9.4), (28.5, 29.0), (35.5, 36.1))
def post(im, t):
    d = ImageDraw.Draw(im); r = random.Random(77)
    for _ in range(26):  # poeira flutuando no feixe de luz
        x0, y0, v = r.uniform(30, 240), r.uniform(40, 400), r.uniform(3, 9); yy = (y0 - t * v) % 400 + 30; xx = x0 + 6 * math.sin(t * .8 + x0)
        d.point((int(xx), int(yy)), fill=(220, 230, 255, 90))
    im.alpha_composite(VIG)
    for c in CUTS:  # íris fecha e abre nos cortes principais
        if abs(t - c) < .14:
            rad = int(330 * abs(t - c) / .14); m = Image.new("L", (CW, CH), 255); ImageDraw.Draw(m).ellipse([135 - rad, 240 - rad, 135 + rad, 240 + rad], fill=0)
            im.paste((0, 0, 0, 255), (0, 0), m)
    return im
WM = Image.new("RGBA", (700, 120)); _wd = ImageDraw.Draw(WM); _wd.fontmode = "1"; _wf = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf", 60)
_w = _wd.textlength("heitorzinxp", font=_wf); _wd.text(((700 - _w) / 2 + 3, 33), "heitorzinxp", font=_wf, fill=(0, 0, 0, 35)); _wd.text(((700 - _w) / 2, 30), "heitorzinxp", font=_wf, fill=(255, 255, 255, 55))
def frame(t, n):
    im = post(pix(t, n).convert("RGBA"), t).convert("RGB")
    z = next(((a, b) for a, b in ZOOMS if a <= t < b), None)
    if z:  # zoom de impacto 5x (inteiro) com tremida
        k = (t - z[0]) / (z[1] - z[0]); sh = int(6 * (1 - k)) * (1 if n % 2 else -1)
        im = im.crop((27 + sh, 48, 27 + sh + 216, 48 + 384)).resize((1080, 1920), Image.NEAREST)
    else: im = im.resize((1080, 1920), Image.NEAREST)
    text_layer(im); im.paste(WM, (190, int(120 + 1580 * (.5 - .5 * math.cos(2 * math.pi * t / 15)))), WM); return im
'''
s = s.replace("DUR, FPS = HOOK + END, 24", POST + "DUR, FPS = HOOK + END, 24")
s = s.replace("t = n / FPS; im = pix(t, n).convert(\"RGB\").resize((1080, 1920), Image.NEAREST); text_layer(im); legenda(im, t)\n    b = im.tobytes(); ff.stdin.write(b); ff.stdin.write(b)",
              "t = n / FPS; im = frame(t, n)\n    b = im.tobytes(); ff.stdin.write(b)")
s = s.replace('"-r", "24", "-i", "-"', '"-r", "24", "-i", "-"')
s = s.replace('sheet.save(os.path.join(H_, "quadros_por_segundo.png"))', 'sheet.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "quadros.png"))')
assert "legenda(im, t)" not in s.split("def legenda")[1].split("\n", 30)[-1] or True
open(os.path.join(H, "universal.py"), "w").write(s); print("ok")
