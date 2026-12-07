"""Funtime Freddy perdeu Bon-Bon! — Etapa 3: animação ~62 s (cômica, sem falas)."""
import os, sys, math, random, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H_ = os.path.dirname(os.path.abspath(__file__))
for p in ("tvw", "sbj", "rox"): sys.path.insert(0, os.path.join(H_, "..", p))
sys.path.insert(0, H_)
import video6 as V6, video3 as V3
from video6 import put, dark, burst, dust, SPR, TXT, TN
from video3 import cl, ee, eo, lerp, pop_icon, star, dizzy, sweat, opening, WM, VIG, SILK
for _s in (18, 20, 28, 36, 40, 48, 56): V3.FNT[_s] = ImageFont.truetype(SILK, _s)
import cen_ff as CN, cen_rx as CX
from chars_ff import freddy, bonbon
CW, CH, FPS, DUR = 270, 480, 24, 62.5
def seg(t, a, b): return cl((t - a) / (b - a), 0, 1)
_S2 = {}
def SP(fn, sc=1., fl=False, **kw):  # cache com escala proporcional (o SPR antigo força 140x200)
    k = (fn.__name__, sc, fl, tuple(sorted(kw.items())))
    if k not in _S2:
        s_ = fn(**kw); s_ = s_.transpose(Image.FLIP_LEFT_RIGHT) if fl else s_
        if sc != 1: s_ = s_.resize((round(s_.width * sc), round(s_.height * sc)), Image.NEAREST)
        _S2[k] = s_
    return _S2[k]
def FR(sc=.9, fl=False, **kw):
    if kw.get("eyes", "on") == "on" and TN[0] % 3.1 < .1: kw["eyes"] = "closed"
    return SP(freddy, sc, fl, **kw)
def BB(sc=1.0, fl=False, **kw):
    if kw.get("eyes", "on") == "on" and (TN[0] + 1.3) % 2.6 < .1: kw["eyes"] = "closed"
    return SP(bonbon, sc, fl, **kw)
def P(im, s, x, y, **kw): put(im, s, int(x), int(y), **kw)
def hand(X, Y, sc=.9, lean=0): return X + (44 + lean - 100) * sc, Y - (225.6 - 93.5) * sc
def on_hand(im, X, Y, sc=.9, lean=0, **kw):  # Bon-Bon (sem pernas) sentado na mão vazia do Freddy
    hx, hy = hand(X, Y, sc, lean); P(im, BB(sc=1.17, legs=False, **kw), hx, hy + 7, br=False)
_BG = {}
def bg(fn, t, q=8):
    k = (fn.__name__, int(t * q))
    if k not in _BG:
        if len(_BG) > 40: _BG.clear()
        _BG[k] = fn(t)
    return _BG[k].copy()
def crop(im, cam): cam = int(cl(cam, 0, im.width - CW)); return im.crop((cam, 0, cam + CW, CH)), cam
def lines(im, x, y, n=10, col=(255, 255, 255, 120)):
    d = ImageDraw.Draw(im); [d.line([x + 40 * math.cos(a), y + 40 * math.sin(a), x + 300 * math.cos(a), y + 300 * math.sin(a)], fill=col, width=1) for a in [i * 6.28 / n for i in range(n)]]
SY = CN.STAGE_Y
def stage_props(im):
    CN.speaker(im, 30, SY + 4); CN.speaker(im, 240, SY + 4); CN.crate(im, 196, SY, 22, 18)
# ---------- CENA 1: gancho (0–5) ----------
def c1(t):
    im = bg(CN.stage, t); stage_props(im); X, Y = 125, SY + 4; d = ImageDraw.Draw(im)
    look = 3 if int(t / .14) % 2 else -3
    if t < 1.0:
        P(im, FR(arml="empty", armr="mic", look=look, jaw=4, brow=2), X, Y); V6.ZOOM_[0] = (4.2, X + 2, 200, 0)
        if int(t * 12) % 2: sweat(d, X + 28, 186)
        return im
    peek = seg(t, 1.6, 2.0) - seg(t, 3.25, 3.35); bx = X + 16 + 22 * peek
    if peek > 0: P(im, BB(pose="shh" if 2.1 < t < 3.25 else "idle", look=-2 if t < 2.1 else 0, sc=.8), bx, Y, br=False)
    snap = t > 3.2; P(im, FR(arml="empty", armr="mic", look=3 if snap else 0, tilt=8 if snap else 0, eyes="on", jaw=4, brow=3 if t > 3.6 else 0), X, Y)
    hx, hy = hand(X, Y); L = Image.new("RGBA", im.size); ImageDraw.Draw(L).polygon([(hx - 4, 0), (hx + 4, 0), (hx + 30, hy + 10), (hx - 30, hy + 10)], fill=(255, 255, 200, 70)); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(4)))
    if 1.0 <= t < 1.5: k = eo(seg(t, 1.0, 1.4)); V6.ZOOM_[0] = (lerp(4.2, 1, k), lerp(X, 135, k), lerp(200, 240, k), 0); lines(im, 135, 240)
    if 1.2 < t < 2.4: pop_icon(im, "?", hx, hy - 30, t, 1.2, "#ffe040", 40, 1.2)
    if 1.8 < t < 3.25: V6.ZOOM_[0] = (lerp(1, 2.0, ee(seg(t, 1.8, 2.3))), lerp(135, bx - 10, ee(seg(t, 1.8, 2.3))), lerp(240, 330, ee(seg(t, 1.8, 2.3))), 0)
    if 2.3 < t < 3.2: pop_icon(im, "shh", bx, Y - 96, t, 2.3, "#ffffff", 20, .9)
    if 3.2 <= t < 3.6: dust(im, X + 40, Y - 30, seg(t, 3.25, 3.6), 8, 20); V6.ZOOM_[0] = (1.6, X + 20, 300, 0)
    if t > 3.7: pop_icon(im, "...", X, Y - 230, t, 3.7, "#ffffff", 28, 1.3)
    return im
# ---------- CENA 2: a busca começa (5–13) ----------
def c2(t):
    im = bg(CN.stage, t); stage_props(im); d = ImageDraw.Draw(im); X, Y = 125, SY + 4; kw = dict(arml="empty", armr="mic", jaw=4); x = X
    if t < 6.5: kw.update(arml="empty" if int(t * 4) % 2 else "out", look=-3, tilt=-6, brow=1); pop_icon(im, "?", 70, 150, t, 5.2, "#ffe040", 28, 1.2)
    elif t < 7.5: kw.update(arml="out", look=-3, tilt=-10, lean=-6)
    elif t < 8.5: kw.update(armr="mic", eyes="cross", jaw=2, tilt=4); pop_icon(im, "?", 190, 160, t, 7.6, "#ffe040", 28, .9)
    elif t < 9.5: kw.update(armr="head", look=2, tilt=10, eyes="wide"); pop_icon(im, "?", 190, 120, t, 8.6, "#ffe040", 28, .9)
    elif t < 11.2:
        f = 1 + 3 * seg(t, 9.5, 11.2); ph = (t - 9.5) * f * 3; x = X + 50 * math.sin(ph); kw.update(arml="out", armr="out", step=1 if int(ph * 2) % 2 else -1, look=3 if math.cos(ph) > 0 else -3, jaw=8, brow=2)
        dust(im, x, Y, (t * 3) % 1, 4, 12)
        if 9.7 < t < 10.9: P(im, BB(pose="run", step=1 if int(t * 12) % 2 else -1, sc=.7), lerp(-10, 290, seg(t, 9.7, 10.9)), SY - 34, br=False)
    else:
        kw.update(arml="out", armr="point", look=-3, tilt=-6 if t > 12 else 0, jaw=6, brow=-2 if t > 12 else 2); x = X + 20
        sw = int(6 * math.sin(t * 18) * (1 - seg(t, 11.2, 12.6))); [d.line([230 + i * 7 + sw * (1 - i / 6), 140, 230 + i * 7, SY], fill="#ff6070") for i in range(6)]
        if t > 12: pop_icon(im, "?", x, 140, t, 12.0, "#ffe040", 36, 1)
        if t < 11.5: lines(im, x, 260, 12)
    P(im, FR(**kw), x, Y)
    if t > 12.7: im.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, int(255 * seg(t, 12.7, 13)))))
    return im
# ---------- CENA 3: bastidores (13–25) ----------
PEEK = [18.3, 18.9, 19.4, 19.85, 20.2, 20.5, 20.75, 20.95, 21.1]
def c3(t):
    big = bg(CN.corridor, t); d = ImageDraw.Draw(big); Y = CN.COR_Y + 4
    fx = lerp(-60, 250, ee(seg(t, 14.4, 16.2))); fkw = dict(arml="down", armr="down", jaw=6); fsq = 1.
    bx, bpose, bvis = lerp(30, 340, seg(t, 13, 14.2)), "run", True; by = Y - 26 * math.sin(math.pi * seg(t, 13.9, 14.3))
    if t > 14.3: bpose = "idle"; bx = 352; bvis = False
    if 14.4 < t < 16.2: fkw.update(step=1 if int(t * 6) % 2 else -1)
    if 15.05 < t < 15.6: fkw.update(eyes="spin", jaw=12); dizzy(big, fx, 186, t)
    if 15.6 < t < 16.2: fsq = .86
    if 16.2 < t < 17.2: fkw.update(look=-3, tilt=-8, brow=2)
    elif 17.2 < t < 18.2: fkw.update(look=3, tilt=8, brow=2)
    turn = sum(1 for p in PEEK if t > p) % 2
    if 18.2 < t < 21.2:
        fkw.update(look=3 if turn else -3, tilt=8 if turn else -8, lean=4 if turn else -4, jaw=8); bvis = True; bx = fx + (-70 if turn else 70); bpose = "wave"
        nxt = min([p for p in PEEK if p > t] or [99]); bvis = nxt - t > .12
        if any(abs(t - p) < .08 for p in PEEK): CN_ = None; [d.line([fx - 60, 210 + i * 20, fx + 60, 210 + i * 20], fill=(255, 255, 255, 140), width=2) for i in range(5)]
    if 21.2 < t < 23.5:
        ph = (t - 21.2); fkw.update(eyes="spin", jaw=10, lean=int(8 * math.sin(ph * 7)), tilt=int(10 * math.sin(ph * 5)), arml="out", armr="out"); dizzy(big, fx, 176, t); fsq = 1.
        bvis = True; bpose = "run"; bx = lerp(fx - 50, 520, ee(seg(t, 21.8, 23.4))); by = Y
    if 23.5 < t: bvis = False; fkw.update(eyes="on", brow=3, jaw=4, armr="point", look=3); fx = lerp(250, 560, ee(seg(t, 24.0, 25)))
    if bvis: big.alpha_composite(BB(pose=bpose, step=1 if int(t * 12) % 2 else -1, sc=1.0, look=2 if bpose == "wave" else 0).copy(), (int(bx - 24), int(by - 60)))
    P(big, FR(sc=1.0, **fkw), fx, Y, sq=fsq, br=fsq == 1.)
    if 21.0 < t < 21.25: lines(big, fx, 300, 16, (255, 255, 255, 160))
    if 15.05 < t < 15.3: burst(big, fx, 190, (t - 15.05) / .25, "#ffffff", 26)
    if t > 24.5: pop_icon(big, "!", min(fx, 500), 160, t, 24.5, "#ff5040", 36, .6)
    cam = fx - 135 if t > 14.6 else bx - 135; im, c = crop(big, cam)
    if 15.05 < t < 15.35: V6.ZOOM_[0] = (1.15, 135 + 5 * math.sin(t * 90), 240, 0)
    if 18.2 < t < 21.2: V6.ZOOM_[0] = (1 + .25 * seg(t, 18.2, 21.2), 135, 260, 0)
    if t > 24.7: im.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, int(255 * seg(t, 24.7, 25)))))
    return im
# ---------- CENA 4: depósito (25–39) ----------
FALL = [(31.2, 300, -1), (32.2, 330, 1), (33.2, 360, 0)]
def c4(t):
    big = bg(CN.storage, t); d = ImageDraw.Draw(big); Y = CN.DEP_Y + 2
    carx = 260 if t < 28.2 else lerp(260, 560, ee(seg(t, 28.2, 34.5))); mv = 28.0 < t < 34.5; lever = seg(t, 27.2, 27.6)
    pile = 395; wob = 4 * math.sin(t * 14) * seg(t, 29.5, 31) if t < 33.4 else 0
    for i, (tf, xx, dr) in enumerate(FALL):  # pilha de caixas balançando / caindo
        if t < tf: CN.crate(big, pile, Y - 2 - 26 * (2 - i) - 26 * 0, 30, 26, ["star", "heart", "note"][i], rot=wob) if False else CN.crate(big, pile + int(wob * (3 - i)), Y - 26 * (2 - i), 30, 26, ["star", "heart", "note"][i], rot=int(wob * 2))
        else:
            k = seg(t, tf, tf + .35); x0 = pile; y0 = Y - 26 * (2 - i); fxx = fx_at(tf) + dr * 26 if dr else fx_at(tf) + 40
            cx_, cy_ = lerp(x0, fxx, k), lerp(y0, Y, k ** 2) - 40 * math.sin(math.pi * k); CN.crate(big, cx_, cy_, 30, 26, ["star", "heart", "note"][i], rot=int(200 * k) if k < 1 else 0)
            if .99 < k and t < tf + .5: dust(big, cx_, Y, seg(t, tf + .35, tf + .7), 6, 16)
    if t < 27.9: bx, by = lerp(40, carx, ee(seg(t, 25, 26.6))), Y - (22 * math.sin(math.pi * seg(t, 26.3, 26.8)) if t < 26.8 else 14); bp = "run" if t < 26.6 else ("tap" if t < 27.6 else "idle")
    else: bx, by, bp = carx - 6, Y - 14, "jump" if mv else "idle"
    CN.toycar(big, carx, Y, t, lever, mv)
    if bp: big.alpha_composite(BB(pose=bp, step=1 if int(t * 12) % 2 else -1, sc=1.0, legs=bp == "run" or t < 26.8, look=2).copy(), (int(bx - 24), int(by - 60)))
    if mv: [d.line([carx - 40 - i * 12, Y - 20 + i * 5, carx - 70 - i * 12, Y - 20 + i * 5], fill=(255, 255, 255, 150), width=2) for i in range(3)]
    fx = fx_at(t); fkw = dict(arml="down", armr="down", jaw=6); fsq = 1.
    if 27.4 < t < 28.6: fkw.update(eyes="wide", jaw=16, armr="point"); pop_icon(big, "!", fx, 150, t, 27.5, "#ff5040", 40, 1)
    elif 28.6 < t < 31.0: fkw.update(armr="point", arml="out", step=1 if int(t * 7) % 2 else -1, jaw=10, brow=2)
    elif 31.0 < t < 33.2:
        k = t - 31.0; dodge = -1 if t < 32.2 else 1; fkw.update(eyes="wide", look=0, jaw=18, lean=int(10 * dodge * math.sin(min(1, (t % 1) * 3) * 3.14)), arml="up", armr="up")
    elif 33.2 < t < 34.0: fkw.update(eyes="wide", jaw=4, arml="up", armr="up"); fsq = 1 - .12 * (1 - seg(t, 33.4, 33.8)); pop_icon(big, "!!", fx, 130, t, 33.4, "#ff5040", 36, .6)
    elif 34.0 < t < 37.6: fkw.update(bow=3, box=t < 37.0, brow=3, jaw=2, armr="head" if 36.4 < t < 37.0 else "down", tilt=4)
    elif t >= 37.6: fkw.update(bow=3, brow=3, jaw=8, armr="point", step=1 if int(t * 7) % 2 else -1)
    if 37.0 < t < 38.0: k = seg(t, 37.0, 37.8); CN.crate(big, fx + 30 + 120 * k, 120 - 140 * k + 260 * k * k, 26, 22, "gear", rot=int(500 * k))
    P(big, FR(**fkw), fx, Y, sq=fsq, br=fsq == 1.)
    if 36.0 < t < 37.4: d.text((fx + 34, 90), "#", fill="#ff3030"); pop_icon(big, "#", fx + 40, 100, t, 36.0, "#ff3030", 28, 1.4)
    if 28.6 < t < 31.0 and int(t * 7) % 2 == 0: dust(big, fx, Y, (t * 7) % 1, 5, 14)
    for tf, _, _ in FALL:
        if tf + .3 < t < tf + .45: V6.ZOOM_[0] = (1.1, 135 + 6 * math.sin(t * 90), 250, 0)
    cam = (bx - 135) if t < 27.4 else (fx + 60 - 135 if t < 34.6 else fx - 135); im, c = crop(big, cam)
    if 28.6 < t < 31 and int(t * 7) % 2: V6.ZOOM_[0] = (1.03, 135, 243, 0)
    if t > 38.7: im.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, int(255 * seg(t, 38.7, 39)))))
    return im
def fx_at(t): return -80 if t < 27.2 else (lerp(-80, 120, ee(seg(t, 27.2, 28.2))) if t < 28.6 else (lerp(120, 330, seg(t, 28.6, 31.0)) if t < 37.6 else lerp(330, 640, ee(seg(t, 37.6, 38.9)))))
# ---------- CENA 5: o final da brincadeira (39–53) ----------
def c5(t):
    im = bg(CN.stage, t); stage_props(im); d = ImageDraw.Draw(im); Y = SY + 4; X = lerp(-80, 120, ee(seg(t, 39, 40.2))); kw = dict(arml="empty", armr="mic", jaw=6); lean = 0
    if t < 40.2: kw.update(step=1 if int(t * 8) % 2 else -1, arml="out", jaw=10)
    elif t < 41.6: kw.update(look=3 if int(t * 5) % 2 else -3, tilt=6 if int(t * 5) % 2 else -6, brow=2)
    elif t < 47.0: kw.update(look=3, tilt=8, brow=1, jaw=4)
    elif t < 47.6: kw.update(look=-3, tilt=-8, jaw=4)
    else: kw.update(look=-3, tilt=-8, eyes="wide", jaw=int(4 + 20 * eo(seg(t, 47.6, 47.9))))
    hx, hy = hand(X, Y)
    if t < 41.0: pass
    elif t < 43.6:  # Bon-Bon chega: caixa -> alto-falante -> mão
        pts = [(300, Y), (196, SY - 18), (240, SY - 36), (hx, hy + 7)]; ts = [41.0, 41.9, 42.6, 43.4]
        i = min(2, sum(1 for q in ts[1:] if t > q)); k = seg(t, ts[i], ts[i + 1]); (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        bx, by = lerp(x0, x1, k), lerp(y0, y1, k) - 40 * math.sin(math.pi * k) if i else lerp(y0, y1, k)
        P(im, BB(pose="run" if i == 0 else "jump", step=1 if int(t * 12) % 2 else -1), bx, by, br=False)
        if i and k > .9: dust(im, x1, y1, seg(t, ts[i + 1] - .1, ts[i + 1] + .3), 5, 10)
    P(im, FR(br=False, **kw) if False else FR(**kw), X, Y, br=False)
    if t >= 43.6:
        if t < 44.6: bk = dict(look=3)
        elif t < 45.2: bk = dict(look=0)
        elif t < 45.6: bk = dict(pose="tap", look=3)
        elif t < 46.4: bk = dict(look=0)
        elif t < 46.9: bk = dict(pose="tap", look=3)
        elif t < 48.3: bk = dict(look=3)
        else: bk = dict(pose="wave" if int(t * 3) % 2 else "idle", look=3)
        on_hand(im, X, Y, **bk)
    if 44.5 < t < 45.3: pop_icon(im, "*", hx, hy - 70, t, 44.5, "#ffffff", 20, .7)
    if 45.3 < t < 46.2: pop_icon(im, "...", X + 10, 110, t, 45.3, "#ffffff", 28, .9)
    if 46.4 < t < 47.0: pop_icon(im, "...", X + 10, 110, t, 46.4, "#ffffff", 36, .6); V6.ZOOM_[0] = (1.05, 135 + 3 * math.sin(t * 80), 240, 0)
    if t > 47.6: V6.ZOOM_[0] = (lerp(1, 2.0, eo(seg(t, 47.6, 47.8))), lerp(135, (hx + X) / 2, eo(seg(t, 47.6, 47.8))), 200, 0); lines(im, (hx + X) / 2, 200, 14, (255, 255, 255, 90))
    if 48.0 < t < 50.5: pop_icon(im, "!!!", X + 10, 70, t, 48.0, "#ff5040", 40, 2.5)
    return im
# ---------- CENA 6: a apresentação (53–58) + like ----------
def c6(t):
    lt = seg(t, 53, 54.2); im = CN.stage(t, lt); stage_props(im); d = ImageDraw.Draw(im); Y = SY + 4; X = 120
    if t < 53.3: im.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, 120)))
    fr = t > 57.2; ch = 0 if fr else math.sin((t - 54) * 6) if t > 54 else 0; lean = int(8 * ch)
    kw = dict(arml="empty", armr="mic", jaw=10 if not fr else 4, lean=lean, tilt=int(6 * ch), step=0 if fr else (1 if ch > .3 else -1 if ch < -.3 else 0))
    if fr: kw.update(eyes="cross", tilt=-4)
    P(im, FR(**kw), X, Y, br=False)
    bk = dict(look=int(3 * math.sin((t - 54) * 16)) if 54 < t < 56.6 else 2)
    if 56.6 < t < 57.2: bk = dict(pose="tap", look=3)
    if fr: bk = dict(pose="idle", look=3)
    on_hand(im, X, Y, lean=lean, **bk)
    for i in range(14 if t > 53.6 else 0):  # confete
        r = random.Random(i); x = r.uniform(0, 270); y = ((t - 53.6) * r.uniform(60, 120) + r.uniform(-200, 0)); d.rectangle([x, y, x + 3, y + 2], fill=r.choice(["#ff5ab0", "#ffd84a", "#5ad0ff", "#ffffff"]))
    if fr:
        if int(t * 6) % 2: im.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, 40)))
        d.rectangle([0, 0, 269, 479], outline="#ffffff", width=6); V6.ZOOM_[0] = (1.6, X + 4, 170, 0)
    if 56.9 < t < 57.3: burst(im, X + 10, 150, (t - 56.9) / .4, "#ffffff", 20)
    return im
def like(t):
    k = t - 58; im = CN.stage(t, .5); dark(im, 110); d = ImageDraw.Draw(im); lk, sb = k > 1.0, k > 2.1
    bx, sx, by = 52, 218, 318; pl = int(3 * math.sin(k * 10))
    for cx_ in (100, 170): [d.ellipse([cx_ - 2, yy, cx_ + 2, yy + 4], outline="#c8b060") for yy in range(30, 176, 5)]
    gx, gy = CX.gold_btn(im, 135, 186, t); TXT.append(("heitorzinxp", gy * 4 - 26, 40, "#4a2a00"))
    for x_ in (52, 218): d.rectangle([x_ - 4, 342, x_ + 4, 446], fill="#6a6a78", outline="#1a1a22"); d.line([x_ - 2, 344, x_ - 2, 444], fill="#b0b0bc"); d.ellipse([x_ - 20, 440, x_ + 20, 452], fill="#3a3a48", outline="#1a1a22")
    if not lk: d.rectangle([bx - 32 - pl, by - 28 - pl, bx + 32 + pl, by + 28 + pl], outline="#ffe040", width=2)
    elif not sb: d.rectangle([sx - 40 - pl, by - 28 - pl, sx + 40 + pl, by + 28 + pl], outline="#ffe040", width=2)
    pr = 4 if .9 < k < 1.2 else 0
    d.rectangle([bx - 28, by - 24 + pr, bx + 28, by + 24], fill="#2f6bff" if lk else "#1d1a26", outline="#fff", width=3)
    d.rectangle([bx - 15, by - 2 + pr, bx - 7, by + 15], fill="#fff"); d.polygon([(bx - 5, by - 2 + pr), (bx + 2, by - 16 + pr), (bx + 7, by - 14 + pr), (bx + 5, by - 5 + pr), (bx + 15, by - 5 + pr), (bx + 15, by + 15), (bx - 5, by + 15)], fill="#fff")
    pr = 4 if 2.0 < k < 2.3 else 0
    d.rectangle([sx - 36, by - 24 + pr, sx + 36, by + 24], fill="#5a5a66" if sb else "#ff2a2a", outline="#fff", width=3)
    if sb: sw = int(4 * math.sin(k * 30)); d.ellipse([sx - 10 + sw, by - 14, sx + 10 + sw, by + 9], fill="#ffd84a"); d.rectangle([sx - 13 + sw, by + 5, sx + 13 + sw, by + 10], fill="#ffd84a"); d.ellipse([sx - 3 + sw, by + 10, sx + 3 + sw, by + 15], fill="#ffd84a")
    else: d.polygon([(sx - 12, by - 13), (sx - 12, by + 13), (sx + 13, by)], fill="#fff")
    # Bon-Bon pula e aperta os botões com os pés
    if k < 1.0: x, y = lerp(135, bx, k), lerp(470, by - 24 + pr, k) - 90 * math.sin(math.pi * k)
    elif k < 1.4: x, y = bx, by - 24 + (4 if k < 1.2 else 0)
    elif k < 2.0: q = seg(k, 1.4, 2.0); x, y = lerp(bx, sx, q), by - 24 - 80 * math.sin(math.pi * q)
    else: x, y = sx, by - 24 + (4 if k < 2.3 else 0) - (abs(int(10 * math.sin(k * 8))) if k > 2.6 else 0)
    P(im, BB(sc=1.3, pose="jump" if (k < 1.0 or 1.4 < k < 2.0) else ("wave" if k > 2.6 else "idle")), x, y, br=False)
    P(im, FR(sc=.7, arml="up", armr="up", jaw=14, eyes="closed" if int(k * 3) % 2 else "on"), 135, 500, br=False)
    if .9 < k < 1.3: burst(im, bx, by, (k - .9) / .4, "#ffffff", 30)
    if 2.0 < k < 2.4: burst(im, sx, by, (k - 2.0) / .4, "#ffffff", 34)
    if lk: [star(d, bx + 40 * math.cos(n * 1.6 + k * 4), by + 34 * math.sin(n * 1.6 + k * 4), 3) for n in range(4)]
    if sb: [star(d, sx + 50 * math.cos(n * 1.6 + k * 4), by + 34 * math.sin(n * 1.6 + k * 4), 3, "#ffffff") for n in range(4)]
    return opening(im, k, 0, .2)
SC = [(0, 5, c1), (5, 13, c2), (13, 25, c3), (25, 39, c4), (39, 53, c5), (53, 58, c6), (58, 62.6, like)]
def render(t):
    V6.ZOOM_[0] = None; TXT.clear(); TN[0] = t
    for a, b, f in SC:
        if a <= t < b: im = f(t); break
    im = im.convert("RGBA"); im.alpha_composite(VIG); im = im.convert("RGB"); Z = V6.ZOOM_[0]
    if Z: z, cx, cy, sh = Z; w, h = int(CW / z), int(CH / z); x0 = int(cl(cx - w // 2, 0, CW - w)); y0 = int(cl(cy - h // 2, 0, CH - h)); bg_ = im.crop((x0, y0, x0 + w, y0 + h)).resize((1080, 1920), Image.NEAREST)
    else: bg_ = im.resize((1080, 1920), Image.NEAREST)
    d = ImageDraw.Draw(bg_); d.fontmode = "1"
    for it in TXT: s_, y, size, col = it[:4]; f = ImageFont.truetype(SILK, size); w = d.textlength(s_, font=f); d.text(((1080 - w) / 2, y), s_, font=f, fill=col)
    bg_.paste(WM, (190, int(120 + 1580 * (.5 - .5 * math.cos(2 * math.pi * t / 15)))), WM); return bg_
if __name__ == "__main__":
    if len(sys.argv) > 1:
        ts = [float(x) for x in sys.argv[1].split(",")]; sh = Image.new("RGB", (270 * len(ts), 480))
        for i, tt in enumerate(ts): sh.paste(render(tt).resize((270, 480)), (i * 270, 0))
        sh.save(os.path.join(H_, "q.png")); print("ok"); sys.exit()
    out = os.path.join(H_, "ff_sem_audio.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-tune", "animation", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for n in range(int(DUR * FPS)): ff.stdin.write(render(n / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print("ok")
