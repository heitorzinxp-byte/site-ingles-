"""Rockstar Foxy — A ajuda mais perigosa. Etapa 3: vídeo universal ~58 s."""
import os, sys, math, random, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__))
for p in ("tvw", "sbj", "rox"): sys.path.insert(0, os.path.join(H, "..", p))
sys.path.insert(0, H)
import video6 as V6, video3 as V3
from video6 import put, dark, burst, SPR, TXT, TN
from video3 import cl, ee, eo, lerp, pop_icon, star, sweat, opening, WM, VIG, SILK
for _s in (18, 20, 28, 36, 40, 48): V3.FNT[_s] = ImageFont.truetype(SILK, _s)
import chars_rf as CR, cen_rf as CN, cen_rx as CX
from chars_rf import foxy, william, parrot, musicman
CW, CH, FPS, DUR = 270, 480, 24, 58.0
def seg(t, a, b): return cl((t - a) / (b - a), 0, 1)
import numpy as np
FENV = np.load(os.path.join(H, "fenv.npy")) if os.path.exists(os.path.join(H, "fenv.npy")) else None
def FX(fl=False, sc=1., **kw):
    if FENV is not None and sc == 1.: kw["jaw"] = min(24, kw.get("jaw", 10) // 2 + int(14 * FENV[min(len(FENV) - 1, int(TN[0] * 24))] ** .6))
    if kw.get("eye", "on") == "on" and TN[0] % 3.3 < .1: kw["eye"] = "closed"
    return SPR(foxy, sc, fl, **kw)
def WL(**kw):
    if kw.get("eyes", "on") == "on" and (TN[0] + 1) % 2.9 < .1: kw["mouth"] = kw.get("mouth", "flat")
    return SPR(william, .8, False, **kw)
def PR(flap=0, tilt=0, fl=False): return SPR(parrot, 1., fl, flap=flap, tilt=tilt)
def MM(crash=0, confused=False): return SPR(musicman, .5, False, crash=crash, confused=confused)
def P(im, s, x, y, **kw): put(im, s, int(x), int(y), **kw)
def bighook(im, k, x=135, y=250):  # gancho vindo na câmera (k 0..1)
    L = Image.new("RGBA", (40, 40)); CR.hook(ImageDraw.Draw(L), 14, 34); z = int(40 + 560 * k ** 2)
    L = L.resize((z, z), Image.NEAREST); im.alpha_composite(L, (int(x - z * .4), int(y - z * .6)))
def office(t, lamp=1.):
    im = CN.office(t, lamp); return im
def room(t, wx=150, wkw=None, fkw=None, fx=64, fy=350, mm=(0, False), par=None, fan=True, chair_x=150, arm_to=None, lamp=1.):
    im = office(t, lamp); P(im, MM(*mm), 216 + int(2 * math.sin(t * 3)), 318 - abs(int(3 * math.sin(t * (9 if mm[0] else 3)))), br=False)
    if fkw is not None: fx += 2 * math.sin(t * 2.2); FXP[:] = [fx, fy]; P(im, FX(**fkw), fx, fy + abs(2 * math.sin(t * 4.4)))
    CN.chair(im, chair_x, 330)
    if wkw is not None: P(im, WL(**wkw), wx + (0 if wkw.get('pose') == 'reach' or wkw.get('rarm') else int(2 * math.sin(t * 17)) if wkw.get('sweat') else int(math.sin(t * 1.7))), 346)
    if arm_to: d = ImageDraw.Draw(im); d.line([wx + 14, 262, *arm_to], fill="#2a1040", width=7); d.line([wx + 14, 262, *arm_to], fill="#7a4ab0", width=5); d.ellipse([arm_to[0] - 4, arm_to[1] - 4, arm_to[0] + 4, arm_to[1] + 4], fill="#b08ae0")
    if par: P(im, PR(*par[2:]), par[0], par[1], br=False)
    CN.desk(im, t, fan); return im
# ---- estado do HUD ----
def power(t): return 3 if t < 23.5 else (3 + seg(t, 23.5, 24.5) if t < 28 else 4 - 3 * seg(t, 28, 30))
def temp(t): return 120 - 60 * seg(t, 12, 13.2)
def noise(t): return .85 if 10 <= t < 17.6 else .25
def flying(t, t0):  # papagaio voando em 8 pelo escritório
    a = (t - t0) * 2.2; return 135 + 90 * math.sin(a), 170 + 50 * math.sin(2 * a)
# ---- cenas ----
def crack(im, x, y, seed=4):
    d = ImageDraw.Draw(im); r = random.Random(seed)
    for n in range(9):
        a = n * .7 + r.uniform(0, .5); px, py = x, y
        for _ in range(6): nx, ny = px + 26 * math.cos(a) + r.randint(-8, 8), py + 26 * math.sin(a) + r.randint(-8, 8); d.line([px, py, nx, ny], fill="#ffffff", width=2); px, py = nx, ny
def clock(im, x, y, a):
    d = ImageDraw.Draw(im); d.ellipse([x - 26, y - 26, x + 26, y + 26], fill="#f4f0e8", outline="#000", width=3)
    for k in range(12): q = k * math.pi / 6; d.point((x + 21 * math.cos(q), y + 21 * math.sin(q)), fill="#000")
    d.line([x, y, x + 18 * math.cos(a), y + 18 * math.sin(a)], fill="#000", width=2); d.line([x, y, x + 12 * math.cos(a / 12), y + 12 * math.sin(a / 12)], fill="#c02020", width=3)
WIND, SWIPE = ((-34, 106), (-34, 128), (50, 50), (44, 24)), ((-34, 106), (-34, 128), (20, 100), (-30, 112))
def armlerp(k): return tuple((round(lerp(p[0], q[0], k) / 4) * 4, round(lerp(p[1], q[1], k) / 4) * 4) for p, q in zip(WIND, SWIPE))
def lunge_head(im, k, t):  # cabeça avançando na câmera: boca escancarando, olho brilhando, rastro
    s = foxy(arm="idle", jaw=int(14 + 12 * k), eye="evil", tilt=4); hd = s.crop((24, 0, 124, 80)); sh = int(5 * math.sin(t * 90))
    for i, kk in enumerate((max(0, k - .18), max(0, k - .09), k)):
        z = 2.6 + 7 * kk ** 1.6; w, h = int(100 * z), int(80 * z); L = hd.resize((w, h), Image.NEAREST).rotate(-8 * kk * math.sin(t * 30), resample=Image.NEAREST, expand=False)
        if i < 2: L.putalpha(L.getchannel("A").point(lambda v, i=i: int(v * (.25 + .2 * i))))
        im.alpha_composite(L, (int(135 - w * .5 + sh), int(250 - h * .55 + sh)))
    gl = Image.new("RGBA", im.size); ImageDraw.Draw(gl).ellipse([150, 200, 210, 260], fill=(255, 40, 20, int(160 * k))); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(12)))
def c1(t):  # gancho 0–3: rosto apavorado -> Foxy prepara, avança, golpeia com o gancho, cabeça na câmera -> racha -> rebobina
    sh = int(4 * math.sin(t * 80))
    if t < 1.82:
        im = room(t, wkw=dict(pose="scared", eyes="wide", mouth="open", sweat=True), fkw=None, lamp=.3 + .5 * (int(t * 14) % 2)); dark(im, 60)
        if t < .5: V6.ZOOM_[0] = (2.6, 150 + sh, 232, 0); return im
        d = ImageDraw.Draw(im)
        if t < .85:  # preparo: recua, agacha, gancho alto atrás da cabeça
            k = ee(seg(t, .5, .85)); P(im, FX(sc=2.0, arm=WIND, jaw=int(6 + 8 * k), eye="evil", tilt=-4, lean=-int(6 * k)), lerp(-80, 90, eo(seg(t, .5, .65))) + sh, 590 + 14 * k, br=False, sq=1 - .08 * k)
            V6.ZOOM_[0] = (1.3, 135, 250, 0)
        elif t < 1.12:  # golpe: braço varre em arco, corpo avança
            k = seg(t, .85, 1.12); P(im, FX(sc=2.0 + .5 * k, arm=armlerp(ee(k)), jaw=20, eye="evil", tilt=6, lean=int(8 * k)), 90 + 20 * k + sh, 590 + 30 * k, br=False, sq=1 + .06 * k)
            for j in range(10): q = -1.1 + 2.6 * min(1, k * 1.1) * j / 9; d.arc([20, 120, 300, 400], math.degrees(q) - 4, math.degrees(q) + 4, fill=(255, 255, 255, 60 + 18 * j), width=3 + j // 2)
            V6.ZOOM_[0] = (1.3 + .25 * k, 140 + 6 * math.sin(t * 70), 250, 0)
        else:  # cabeça na câmera
            k = seg(t, 1.12, 1.78); lunge_head(im, ee(k), t); V6.ZOOM_[0] = (1.0 + .2 * k, 135 + 8 * math.sin(t * 80), 250, 0)
        im.alpha_composite(Image.new("RGBA", im.size, (220, 0, 0, int(40 + 50 * (int(t * 16) % 2)))))
        [d.line([135, 250, 135 + 300 * math.cos(q), 250 + 300 * math.sin(q)], fill=(255, 255, 255, 30), width=1) for q in np.arange(0, 6.28, .5)] if t > 1.12 else None
        return im
    if t < 2.15:
        im = Image.new("RGBA", (CW, CH), "#ffffff" if t < 1.88 else "#2a0606")
        if t >= 1.88: lunge_head(im, 1, 0); dark(im, 120); crack(im, 135, 250)
        return im
    q = seg(t, 2.15, 3); im = c1(1.7 - 1.6 * ee(q)).convert("RGBA"); r = random.Random(int(t * 48)); out = im.copy()
    for _ in range(7): y = r.randint(0, CH - 8); out.paste(im.crop((0, y, CW, y + 6)), (r.randint(-16, 16), y))
    V6.ZOOM_[0] = None; out.alpha_composite(Image.new("RGBA", out.size, (60, 0, 90, 110))); clock(out, 135, 240, -t * 14); pop_icon(out, "<<", 135, 300, q, 0, "#ffffff", 40, 1); return out
def c2(t):  # papagaio + entrada do Foxy 3–10
    crash = .5 + .5 * math.sin(t * 6)
    if t < 6.8:
        x, y = flying(t, 3); look = int(cl((x - 150) / 12, -3, 3)); reach = t > 5.8
        im = room(t, wx=150 + look, wkw=dict(pose="reach" if reach else "sit", eyes="on", mouth="flat", sweat=True), mm=(crash, False), par=(x, y, int(t * 10) % 2, 0, math.cos((t - 3) * 2.2) < 0))
        if reach: x2, y2 = lerp(x, 204, ee(seg(t, 5.8, 6.8))), lerp(y, 257, ee(seg(t, 5.8, 6.8)))
        return im
    land = seg(t, 6.8, 7.0); px_, py_ = 204, 257
    k = seg(t, 7.6, 8.6); fkw = dict(arm="hero", jaw=14, eye="on", tilt=2) if t > 7.9 else None
    mood = "smile" if t > 8.6 else "open" if t > 7.6 else "smile"
    im = room(t, wkw=dict(pose="reach" if t < 7.7 else "sit", eyes="wide" if 7.6 < t < 8.8 else "on", mouth=mood, sweat=True), fkw=fkw, fx=64, fy=350, mm=(crash, False), par=(px_, py_, 0, 3 if t > 7.1 else 0) if t < 7.7 else (64 - 30, 350 - 106, 0, 0, False))
    d = ImageDraw.Draw(im)
    if 7.5 < t < 8.4: burst(im, 64, 260, (t - 7.5) / .9, "#ffe040", 90)
    if 7.6 < t < 9.6: [star(d, 64 + 60 * math.cos(n * 1.1 + t * 5) * eo(seg(t, 7.6, 8.2)), 250 + 70 * math.sin(n * 1.1 + t * 5), 3, "#fff8a0") for n in range(7)]
    if t > 8.6: pop_icon(im, "!", 150, 200, t, 8.6, "#ffe040", 28, 1)
    return im
def foxpar(fx=64, fy=350): return (fx - 30, fy - 106, 0, 0, False)
def c3(t):  # três ajudas 10–27
    fkw = dict(arm="idle", jaw=10); wkw = dict(pose="sit", sweat=temp(t) > 90, mouth="flat"); mm = (.5 + .5 * math.sin(t * 9), False)
    if t < 15.5:
        if 11 < t < 12.4: fkw = dict(arm="give", jaw=14)
        if t > 13.2: wkw.update(mouth="smile", eyes="closed" if 13.2 < t < 14.4 else "on")
    elif t < 21:
        if 16.6 < t < 17.8: fkw = dict(arm="give", jaw=14)
        if t > 17.6: mm = (0, True); wkw.update(pose="scared", mouth="smile", eyes="on")
    else:
        if 22.5 < t < 23.8: fkw = dict(arm="give", jaw=14)
        if 24.6 < t < 25.6: wkw.update(mouth="flat")
        if t > 25.4: fkw = dict(arm="hero", jaw=16, tilt=3)
        if t > 25.8: wkw.update(pose="thumb", mouth="forced")
    look = -4 if 24.4 < t < 25.0 else 0
    im = room(t, wx=150 + look, wkw=wkw, fkw=fkw, mm=mm, par=foxpar()); d = ImageDraw.Draw(im)
    if 11.4 < t < 13.2: CN.cold_wave(im, seg(t, 11.4, 13.2))
    if 11 < t < 15: CN.tag(im, 110, 150, "60°")
    if 16.6 < t < 20.5: CN.tag(im, 110, 150, "Soundproof")
    if 22.5 < t < 26.5: CN.tag(im, 110, 150, "+1 Power")
    if t < 17.6 and t > 10: [pop_icon(im, "♪", 200 + 30 * math.sin(n), 230, (t + n * .4) % 1.2, 0, "#ffe040", 18, 1.2) for n in range(2)] if False else d.text((196 + 8 * math.sin(t * 9), 222), "!!", fill="#ffe040")
    if 17.2 < t < 18.6: CN.silence(im, 216, 210)
    if 17.8 < t < 21 and int(t * 3) % 2: star(d, 150 + 16 * math.sin(t * 6), 222, 4, "#ffe040")
    if 24.6 < t < 25: d.line([150, 230, 40, 410], fill=(255, 255, 255, 120))
    if 23.6 < t < 24.6: burst(im, 45, 425, (t - 23.6), "#f0e8b0", 24)
    if t > 25.4: [star(d, 64 + 54 * math.cos(n * 1.3 + t * 4), 230 + 60 * math.sin(n * 1.3 + t * 4), 3, "#ffe040") for n in range(5)]
    if t > 26: pop_icon(im, "...", 150, 205, t, 26, "#ffffff", 20, 1)
    return im
def c4(t):  # perigo 27–39
    lamp = 1 if t < 32 else (.4 + .4 * (int(t * 7) % 3 == 0))
    par = foxpar()
    if 27.5 < t < 29: k = ee(seg(t, 27.5, 29)); par = (lerp(34, 160, k), lerp(244, 344, k) - 40 * math.sin(k * math.pi), int(t * 10) % 2, 0)
    elif t >= 29: par = (160, 344, 0, 4 if 29.6 < t < 31 else (2 if 31.4 < t < 32.4 else 0))
    q = seg(t, 30.8, 31.4) if t < 32.2 else 1 - seg(t, 32.2, 32.7); arm = None
    rarm = (((int(lerp(24, 34, q) // 2 * 2), int(lerp(104, 112, q) // 2 * 2)), (int(lerp(20, 12, q) // 2 * 2), int(lerp(126, 148, q) // 2 * 2)))) if 30.8 < t < 32.7 else None
    rise = ee(seg(t, 34, 36)); evil = t > 34
    fkw = dict(arm="hook" if t > 35.4 else "idle", jaw=int(6 + 10 * rise), eye="evil" if evil else "on", tilt=int(7 * rise))
    back = ee(seg(t, 36.6, 38.4)) * 16; scared = t > 36.2
    im = room(t, wx=150 + back, chair_x=150 + back, wkw=dict(pose="scared" if scared else "sit", eyes="wide" if scared else "on", mouth="open" if scared else ("smile" if rarm else "flat"), sweat=not rarm, **({"rarm": rarm} if rarm and not scared else {})), fkw=fkw, fx=64 + 20 * rise, fy=350 - 12 * rise, mm=(0, False), par=par, arm_to=arm, lamp=lamp)
    if t > 32: dark(im, 60 + 40 * seg(t, 32, 34))
    if 32 < t < 34: V6.ZOOM_[0] = (1.5 if t < 33 else 2, 120, 260, 0)
    if 31.6 < t < 32.4: CN_heart = None; [star(ImageDraw.Draw(im), 160 + 10 * math.sin(n * 2 + t * 6), 296 - 14 * seg(t, 31.6, 32.4) - n * 6, 3, "#ff8ab0") for n in range(2)]
    if t > 36.2: pop_icon(im, "!!", 180, 210, t, 36.2, "#ff3a3a", 36, 3)
    return im
def c5(t):  # jumpscare + reverência 39–51
    if t < 40.6:
        k = seg(t, 39, 39.4); im = office(t, .3); dark(im, 140); sh = int(8 * math.sin(t * 90))
        P(im, FX(sc=2.6, arm="hook", jaw=24, eye="evil", tilt=4), 140 + sh, 900 - 300 * eo(k), br=False)
        if t < 39.25: im.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, int(200 * (1 - k)))))
        im.alpha_composite(Image.new("RGBA", im.size, (200, 0, 0, int(60 + 40 * math.sin(t * 40)))))
        return im
    if t < 43:
        k = seg(t, 40.6, 43); im = office(t, .3); P(im, MM(0, True), 216, 318, br=False); P(im, FX(arm="idle", jaw=8, eye="evil"), 84, 338)
        sp = abs(math.cos(t * 9 * (1 - k))); d = ImageDraw.Draw(im); CN.chair(im, 184, 330); CN.desk(im, t, False); dark(im, 40 + 140 * k)
        V6.ZOOM_[0] = (1.2, 135 + 6 * math.sin(t * 70) * (1 - k), 240, 0); return im
    pk = ee(seg(t, 43, 45)); par = (lerp(184, 54, pk), lerp(300, 232, pk) - 40 * math.sin(pk * math.pi), int(t * 10) % 2, 0) if t < 45 else (54, 232, 0, 0, False)
    bow = 45.4 < t < 47.6; fkw = dict(arm="bow" if bow else "idle", jaw=2 if bow else 6, eye="closed" if bow else "on", tilt=0)
    im = office(t, .45); P(im, MM(0, True), 216, 318, br=False); FXP[:] = [84, 338]; P(im, FX(**fkw), 84, 338 + (8 if bow else 0)); P(im, PR(*par[2:]), par[0], par[1] + (8 if bow else 0), br=False); CN.chair(im, 184, 330); CN.desk(im, t, False); dark(im, 90)
    if t > 47.8: V6.ZOOM_[0] = (2 + seg(t, 47.8, 50) * 1.2, 112, 196, 0)
    if t > 50: im = Image.new("RGBA", (CW, CH), "#000")
    return im
def like(t):  # final (regra): Foxy aperta like e inscrever; botão de ouro com correntes; pedestais
    k = t - 51; im = office(t, .7); dark(im, 110); d = ImageDraw.Draw(im); lk, sb = k > 1.0, k > 2.1
    bx, sx, by = 52, 218, 318; pl = int(3 * math.sin(k * 10))
    for cx_ in (100, 170): [d.ellipse([cx_ - 2, yy, cx_ + 2, yy + 4], outline="#c8b060") for yy in range(40, 176, 5)]
    gx, gy = CX.gold_btn(im, 135, 186, t); TXT.append(("heitorzinxp", gy * 4 - 26, 40, "#4a2a00"))
    for x_ in (52, 218): d.rectangle([x_ - 4, 342, x_ + 4, 446], fill="#6a6a78", outline="#1a1a22"); d.line([x_ - 2, 344, x_ - 2, 444], fill="#b0b0bc"); d.ellipse([x_ - 20, 440, x_ + 20, 452], fill="#3a3a48", outline="#1a1a22")
    if not lk: d.rectangle([bx - 32 - pl, by - 28 - pl, bx + 32 + pl, by + 28 + pl], outline="#ffe040", width=2)
    elif not sb: d.rectangle([sx - 40 - pl, by - 28 - pl, sx + 40 + pl, by + 28 + pl], outline="#ffe040", width=2)
    pr = 4 if .9 < k < 1.15 else 0
    d.rectangle([bx - 28, by - 24 + pr, bx + 28, by + 24], fill="#2f6bff" if lk else "#1d1a26", outline="#fff", width=3)
    d.rectangle([bx - 15, by - 2 + pr, bx - 7, by + 15], fill="#fff"); d.polygon([(bx - 5, by - 2 + pr), (bx + 2, by - 16 + pr), (bx + 7, by - 14 + pr), (bx + 5, by - 5 + pr), (bx + 15, by - 5 + pr), (bx + 15, by + 15), (bx - 5, by + 15)], fill="#fff")
    pr = 4 if 2.0 < k < 2.25 else 0
    d.rectangle([sx - 36, by - 24 + pr, sx + 36, by + 24], fill="#5a5a66" if sb else "#ff2a2a", outline="#fff", width=3)
    if sb: sw = int(4 * math.sin(k * 30)); d.ellipse([sx - 10 + sw, by - 14, sx + 10 + sw, by + 9], fill="#ffd84a"); d.rectangle([sx - 13 + sw, by + 5, sx + 13 + sw, by + 10], fill="#ffd84a"); d.ellipse([sx - 3 + sw, by + 10, sx + 3 + sw, by + 15], fill="#ffd84a")
    else: d.polygon([(sx - 12, by - 13), (sx - 12, by + 13), (sx + 13, by)], fill="#fff")
    fy = by + 102  # gancho do 'give' ~102 px acima dos pés, 62 px à frente
    if k < 1.6: x = lerp(200, bx + 62, ee(k / .9)); fl = True; y = fy + (4 if .9 < k < 1.15 else 0); P(im, FX(fl=True, arm="give", jaw=12), x, y); par = (x + 30, y - 106, 0, 0, True)
    elif k < 2.6: x = lerp(bx + 62, sx - 62, ee((k - 1.6) / .4)); y = fy + (4 if 2.0 < k < 2.25 else 0); P(im, FX(arm="give", jaw=12), x, y); par = (x - 30, y - 106, 0, 0, False)
    else: x, y = 135, 470; P(im, FX(arm="hero", jaw=16), x, y); par = (x - 30, y - 106, int(k * 6) % 2, 0, False)
    P(im, PR(*par[2:]), par[0], par[1], br=False)
    if .9 < k < 1.3: burst(im, bx, by, (k - .9) / .4, "#ffffff", 30)
    if 2.0 < k < 2.4: burst(im, sx, by, (k - 2.0) / .4, "#ffffff", 34)
    if lk: [star(d, bx + 40 * math.cos(n * 1.6 + k * 4), by + 34 * math.sin(n * 1.6 + k * 4), 3) for n in range(4)]
    if sb: [star(d, sx + 50 * math.cos(n * 1.6 + k * 4), by + 34 * math.sin(n * 1.6 + k * 4), 3, "#ffffff") for n in range(4)]
    return opening(im, k, 0, .2)
def loop(t):  # brilho no escuro -> gancho vindo na câmera (liga com o início)
    im = Image.new("RGBA", (CW, CH), "#000"); d = ImageDraw.Draw(im); k = seg(t, 55.5, 56.4)
    if t < 56.6: r = int(2 + 10 * math.sin(k * math.pi)); star(d, 150, 236, r, "#ffffff"); star(d, 150, 236, max(1, r // 3), "#bfe8ff")
    else: bighook(im, .3 + .7 * seg(t, 56.6, 58), 150, 250)
    return im
def picto(d, im, x, y, k):
    if k == "heart": d.ellipse([x - 8, y - 6, x, y + 2], fill="#ff3a6a"); d.ellipse([x, y - 6, x + 8, y + 2], fill="#ff3a6a"); d.polygon([(x - 8, y - 1), (x + 8, y - 1), (x, y + 9)], fill="#ff3a6a")
    elif k == "fire": d.polygon([(x - 8, y + 8), (x - 9, y - 2), (x - 3, y + 1), (x, y - 11), (x + 4, y), (x + 9, y - 4), (x + 8, y + 8)], fill="#ff6a10"); d.polygon([(x - 4, y + 8), (x - 3, y + 2), (x, y - 3), (x + 4, y + 2), (x + 4, y + 8)], fill="#ffd030")
    elif k == "skull": d.ellipse([x - 8, y - 9, x + 8, y + 5], fill="#d8d8d8", outline="#000"); d.rectangle([x - 5, y + 3, x + 5, y + 9], fill="#d8d8d8", outline="#000"); d.ellipse([x - 6, y - 4, x - 1, y + 1], fill="#000"); d.ellipse([x + 1, y - 4, x + 6, y + 1], fill="#000")
    elif k == "batt": d.rectangle([x - 10, y - 5, x + 8, y + 5], outline="#000", width=2); d.rectangle([x + 8, y - 2, x + 11, y + 2], fill="#000"); d.rectangle([x - 8, y - 3, x - 6, y + 3], fill="#e02020")
    elif k == "parrot": p = PR(); im.alpha_composite(p.resize((24, 24), Image.NEAREST), (x - 12, y - 13))
    elif k == "hook": L = Image.new("RGBA", (40, 40)); CR.hook(ImageDraw.Draw(L), 14, 34); im.alpha_composite(L.resize((26, 26), Image.NEAREST), (x - 13, y - 14))
    elif k == "mute": CN.silence(im, x, y + 1)
    elif k == "cym": [d.ellipse([x + s_ * 6 - 7, y - 3, x + s_ * 6 + 7, y + 3], fill="#e0a020", outline="#5a3a00") for s_ in (-1, 1)]
    else: d.text((x - 4 * len(k), y - 8), k, font=CN.F(16), fill="#e02020" if "!" in k else "#202020")
BUB = [(3.2, 7.0, "mm", ("cym", "!")), (8.4, 10.9, "fx", ("hook", "?")), (11.0, 15.0, "fx", ("parrot", "heart")), (15.3, 17.9, "fx", ("hook", "?")), (18.0, 21.4, "mm", ("?", "!")),
       (25.7, 28.0, "fx", ("batt", "heart")), (32.4, 34.6, "fx", ("parrot", "?!")), (34.8, 38.8, "fx", ("fire", "!")), (41.2, 46.4, "mm", ("mute", "skull"))]
def bubbles(im, t, fxp):
    d = ImageDraw.Draw(im)
    for a, b, who, ic in BUB:
        if not a <= t < b: continue
        k = eo(seg(t, a, a + .2)); x, y = map(int, (fxp[0] + 52, fxp[1] - 190) if who == "fx" else (196, 196)); x = int(cl(x, 40, 230)); w, h = int(54 * k), int(28 * k)
        if w < 6: continue
        y += int(2 * math.sin(t * 8)); d.rounded_rectangle([x - w // 2, y - h // 2, x + w // 2, y + h // 2], 8, fill="#ffffff", outline="#000", width=2)
        tx = x - 10 if who == "fx" else x + 6; d.polygon([(tx - 4, y + h // 2 - 1), (tx + 4, y + h // 2 - 1), (tx - 8 if who == "fx" else tx + 6, y + h // 2 + 10)], fill="#ffffff", outline="#000")
        if k > .9: picto(d, im, x - 12, y, ic[0]); picto(d, im, x + 12, y, ic[1])
CAM = [(3, 1.15, 135, 230), (5.6, 1.15, 135, 230), (6.5, 1.6, 190, 255), (7.4, 1.6, 190, 255), (7.9, 1.2, 90, 240), (10, 1.05, 135, 240), (11.2, 1.35, 150, 255), (13.6, 1.35, 150, 255), (14.6, 1.05, 135, 240),
       (16.8, 1.6, 210, 255), (19.2, 1.6, 210, 255), (20, 1.3, 160, 255), (21.5, 1.05, 135, 240), (23.3, 1.9, 60, 420), (24.6, 1.9, 60, 420), (25.2, 1.3, 100, 250), (26.2, 1.5, 150, 250),
       (27.4, 1.05, 135, 240), (29, 1.6, 175, 320), (32, 1.6, 170, 320), (32.01, 1, 135, 240), (34, 1.2, 100, 240), (36.5, 1.6, 140, 250), (38.9, 1.6, 140, 250)]
def cam(t):
    if not 3 <= t < 39: return None
    for (a, z0, x0, y0), (b, z1, x1, y1) in zip(CAM, CAM[1:]):
        if a <= t < b: k = ee((t - a) / (b - a)); return (lerp(z0, z1, k) + .02 * math.sin(t * 1.3), lerp(x0, x1, k) + 2 * math.sin(t * .9), lerp(y0, y1, k), 0)
    return None
FXP = [0, 0]
SC = [(0, 3, c1), (3, 10, c2), (10, 27, c3), (27, 39, c4), (39, 51, c5), (51, 55.5, like), (55.5, 58.1, loop)]
def render(t):
    V6.ZOOM_[0] = None; TXT.clear(); TN[0] = t
    for a, b, f in SC:
        if a <= t < b: im = f(t); break
    im = im.convert("RGBA")
    if 3 <= t < 39: CN.hud(im, power(t), temp(t), noise(t))
    if 3 <= t < 47: bubbles(im, t, FXP)
    if V6.ZOOM_[0] is None: V6.ZOOM_[0] = cam(t)
    im.alpha_composite(VIG); im = im.convert("RGB"); Z = V6.ZOOM_[0]
    if Z: z, cx, cy, sh = Z; w, h = int(CW / z), int(CH / z); x0 = int(cl(cx - w // 2, 0, CW - w)); y0 = int(cl(cy - h // 2, 0, CH - h)); bg = im.crop((x0, y0, x0 + w, y0 + h)).resize((1080, 1920), Image.NEAREST)
    else: bg = im.resize((1080, 1920), Image.NEAREST)
    d = ImageDraw.Draw(bg); d.fontmode = "1"
    for it in TXT: s_, y, size, col = it[:4]; f = ImageFont.truetype(SILK, size); w = d.textlength(s_, font=f); d.text(((1080 - w) / 2, y), s_, font=f, fill=col)
    bg.paste(WM, (190, int(120 + 1580 * (.5 - .5 * math.cos(2 * math.pi * t / 15)))), WM); return bg
if __name__ == "__main__":
    if len(sys.argv) > 1:
        ts = [float(x) for x in sys.argv[1].split(",")]; sh = Image.new("RGB", (270 * len(ts), 480))
        for i, tt in enumerate(ts): sh.paste(render(tt).resize((270, 480)), (i * 270, 0))
        sh.save(os.path.join(H, "q.png")); print("ok"); sys.exit()
    out = os.path.join(H, "rf_sem_audio.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-tune", "animation", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for n in range(int(DUR * FPS)): ff.stdin.write(render(n / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print("ok")
