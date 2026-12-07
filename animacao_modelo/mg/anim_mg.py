"""Etapa 5: vídeo completo (36 s). Gancho de 2 s com explosão rápida e forte."""
import sys, subprocess
import video_mg as V
from video_mg import *
from video3 import cl, seg, ee, eo, lerp
CT = [0.]
def who2(im, n, **kw):  # posição fixa + respiração e piscar automáticos
    t = CT[0]; s = {"freddy": 1, "bonnie": 2, "chica": 3, "puppet": 4, "bb": 5}[n]
    kw.setdefault("dy", 0); kw["dy"] += bob(t, s) if not kw.pop("still", False) else 0
    if n in ("freddy", "bonnie", "chica") and "eyes" not in kw and blink(t, s): kw["eyes"] = "closed"
    lie = kw.pop("lie", False)
    if lie:
        x, y, sc = POS[n]; x += kw.pop("dx", 0); y += kw.pop("dy", 0); kw.pop("k", 0); s_ = spr(toy, sc, **dict(who=n, **kw)).transpose(Image.ROTATE_90 if n != "chica" else Image.ROTATE_270)
        im.alpha_composite(s_, (int(x - s_.width / 2), int(y - s_.height + 4))); return
    who(im, n, **kw)
def boomx(im, k, cx, cy, sc=1.):
    if k <= 0 or k >= 1: return
    d = ImageDraw.Draw(im)
    for i, c in enumerate(("#ff8ad0", "#ffe040", "#8ad0ff", "#b08aff", "#ffffff")):
        a = i * 1.26 + .7; R = (8 + 46 * eo(k)) * sc * (1 - .5 * k); x, y = cx + 34 * sc * eo(k) * math.cos(a), cy - 14 * sc * k + 26 * sc * eo(k) * math.sin(a); d.ellipse([x - R, y - R, x + R, y + R], fill=c)
    R = (10 + 70 * eo(k)) * sc; d.ellipse([cx - R, cy - R, cx + R, cy + R], outline="#ffffff", width=3)
    r = random.Random(7)
    for i in range(24): a = r.uniform(0, 6.28); sp = r.uniform(30, 90) * sc; x, y = cx + math.cos(a) * sp * eo(k), cy + math.sin(a) * sp * eo(k) + 40 * k * k; d.rectangle([x, y, x + 2, y + 1], fill=r.choice(["#ffe040", "#5ad0ff", "#ffffff", "#e0306e"]))
def splats(im, pts, k=1.):
    d = ImageDraw.Draw(im)
    for x, y, r in pts: r *= k; d.ellipse([x - r, y - r, x + r, y + r * .8], fill="#e0306e"); d.ellipse([x - r * .5, y - r * .6, x, y - r * .2], fill="#ff8ab8"); d.rectangle([x - 1, y, x + 1, y + r + 3], fill="#e0306e")
def flash(im, a): im.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, int(255 * cl(a)))))
def shake(im, amt, t):
    if amt <= 0: return im
    r = random.Random(int(t * 97)); o = (r.randint(-amt, amt), r.randint(-amt, amt)); im2 = Image.new("RGBA", im.size, "#000"); im2.alpha_composite(im, o); return im2
def mg_draw(im, kind="broken", dx=0, dy=0, **kw):
    x, y = BX + 4 + dx, BY + dy
    if kind == "fixed": put(im, spr(mangle_fixed, .46, **kw), x, y)
    else:
        put(im, spr(mangle, .46, **kw), x, y)
        if kind == "back":  # cabeça ao contrário: só a nuca branca aparece
            d = ImageDraw.Draw(im); hx, hy = x - 4, y - 70; d.ellipse([hx - 11, hy - 9, hx + 11, hy + 10], fill="#f4f0f4", outline="#1a1a22"); d.line([hx - 6, hy - 4, hx + 4, hy + 6], fill="#d8d0d8")
def plug_at(im, mode="p", pos=None, mx=BX + 4, my=BY - 30):
    if mode == "p": plugged(im, SP_, mx, my)
    elif mode == "y": plugged(im, YS, mx, my)
    else: px, py = pos; cable(im, [(mx, my), (mx - 4, BY + 4), (px + 10, py - 14), (px, py)], 3); plug(im, int(px), int(py))
def stage0(t, back=None, lampang=0., tgt=None):
    CT[0] = t; im = workshop(t); lamp(im, lampang, True, tgt)
    for n, kw in (back or {}).items(): who2(im, n, **dict(kw))
    bench(im); return im
def tlabel(im, t, t0, s, sz=20):
    k = t - t0
    if 0 <= k < 1.4: label(im, s, sz + int(8 * max(0, 1 - k * 5)))
def wrench(d, x, y, a=0.):
    x2, y2 = x + 10 * math.cos(a), y + 10 * math.sin(a); d.line([x, y, x2, y2], fill="#c0c8d0", width=3); d.ellipse([x2 - 3, y2 - 3, x2 + 3, y2 + 3], outline="#c0c8d0", width=2)
def prop(d, x, y, t): a = t * 40; [d.line([x, y, x + 12 * math.cos(a + k * 3.14), y + 3 * math.sin(a + k * 3.14)], fill="#e8e0e8", width=2) for k in (0, 1)]
def lolli(d, x, y): d.line([x, y, x, y - 8], fill="#ffffff"); d.ellipse([x - 4, y - 14, x + 4, y - 6], fill="#ff5ab0", outline="#6a0030"); d.arc([x - 2, y - 12, x + 2, y - 8], 0, 270, fill="#ffffff")
def thumb_b(im, x, y):
    d = ImageDraw.Draw(im); d.ellipse([x - 9, y - 9, x + 9, y + 7], fill="#ffffff", outline="#120818"); d.rectangle([x - 4, y - 2, x + 3, y + 4], fill="#e6dabe", outline="#5a4a2a"); d.rectangle([x - 3, y - 8, x, y - 2], fill="#e6dabe", outline="#5a4a2a")
# ---------------- segmentos ----------------
def hook(t):  # 0–3: gancho de 2 s (explosão rápida e forte em 1,2 s) + rebobinar + "1ª"
    if t < 1.2: im = scene_hook(t, min(1., .75 + t * .25)); label(im, "4ª TENTATIVA...", 12); return im, 0
    if t < 2.0:
        k = (t - 1.2) / .8; im = scene_hook(t, 2., parts=min(1, k * 4)); boomx(im, (t - 1.2) / .35, 84, 236, 1.5); frosting(im, min(1, k * 4)); flash(im, 1 - (t - 1.2) / .12)
        return im, int(6 * max(0, 1 - k * 1.6))
    if t < 2.6: k = 1 - (t - 2.0) / .6; im = scene_hook(1.2 - (t - 2.0) * 2, 2. if k > .3 else .8, parts=k); frosting(im, k); tapefx(im, t); return im, 0
    q = (t - 2.6) / .4; im = scene_try1(t, int(-6 * min(1, q * 2))); label(im, "1ª", 20 + int(6 * max(0, 1 - q * 3))); bubble(im, 124, 150, "?") if q > .4 else None; return im, 0
def cup_state(im, t, tw, x=52, y=BY, sc=.9):  # cupcake: normal -> vermelho tremendo nos 1,2 s antes da explosão tw
    if t >= tw: return
    k = seg(t, tw - 1.2, tw); j = int(round(math.sin(t * 70))) if k > 0 else 0
    cupcake(im, x + j, y, sc * (1 + .12 * k), 1 + .06 * math.sin(t * 40) * k, eyes="worry" if k else "on", red=k, mouth="o" if k else "smile", t=t)
    if k: ImageDraw.Draw(im).text((x + 10, y - 26 - 6 * ((t * 3) % 1)), "~", font=FT[10], fill="#ffffff")
def a1(t):  # 3–8 Freddy
    im = stage0(t, {"bonnie": {}, "puppet": dict(eyes="pin", **(dict(ra=((10, 20), (int(24 * math.sin(t * 4)), 4))) if t < 4 else {}))} if True else None, *((math.sin((t - 5.3) * 14) * (1 - seg(t, 5.3, 6.0)) + .9 * seg(t, 5.6, 6.0), (40, 250)) if t > 5.3 else (0, None)))
    if t >= 4: pass
    leg = t > 5.0
    mg_draw(im, "broken", sway=int(3 * math.sin(t * 30)) if 3.9 < t < 5 else 0); plug_at(im, "p")
    d = ImageDraw.Draw(im)
    if 5.0 < t < 5.4: k = seg(t, 5.0, 5.35); x, y = lerp(BX, 92, k), lerp(BY - 30, 56, k) - 30 * math.sin(math.pi * k); d.rectangle([x - 2, y - 6, x + 2, y + 6], fill="#9aa8b8", outline="#120818"); d.ellipse([x - 4, y + 4, x + 4, y + 8], fill="#f4f0f4", outline="#120818")
    if 5.35 < t < 5.6: [d.line([92, 56, 92 + 10 * math.cos(a), 56 + 10 * math.sin(a)], fill="#ffe040", width=2) for a in (0, 1.6, 3.2, 4.7)]
    cup_state(im, t, 7.0)
    dx = lerp(0, 20, ee(seg(t, 3.0, 3.8))); pose = dict(arm=0, step=(1 if int(t * 6) % 2 else -1) if t < 3.8 else 0)
    if 3.8 < t < 5.0: pose = dict(arm=2 if (t - 3.8) % .4 < .2 else 3, jaw=4)
    if 6.0 < t < 7.0: pose = dict(arm=2, jaw=6, mood="smile")
    if t >= 7.0: pose = dict(arm=4, mood="shock", hat=t > 7.9, jaw=6)
    who2(im, "freddy", dx=dx, **pose); who2(im, "chica", arm=4 if t > 6 else 0, mood="shock" if t > 6 else "smile")
    if 3.8 < t < 5.0 and (t - 3.8) % .4 < .12: [d.line([BX - 10, 150, BX - 10 + 12 * math.cos(a), 150 + 12 * math.sin(a)], fill="#ffffff", width=2) for a in (0, 1.2, 2.4, 3.6, 4.8)]
    if 6.0 < t < 7.0: [d.point((42 + 20 * math.cos(t * 5 + i), 170 + 20 * math.sin(t * 5 + i)), fill="#fff6a0") for i in range(6)]
    if t > 7.0:
        boomx(im, (t - 7.0) / .35, 52, BY - 10); splats(im, [(30, 200, 6), (40, 170, 5), (52, BY - 6, 7)], min(1, (t - 7.0) * 6))
        hy = 120 - 90 * math.sin(math.pi * seg(t, 7.0, 7.9)); hx = 42; d.rectangle([hx - 6, hy - 10, hx + 6, hy], fill="#1e1a24", outline="#000"); d.rectangle([hx - 9, hy, hx + 9, hy + 2], fill="#1e1a24")
        if t > 7.6: splats(im, [(hx, hy - 10, 5)])
    if 3.0 < t < 3.9: bubble(im, 136, 120, "heart")
    tlabel(im, t, 3.0, "1ª"); return im, (5 if 7.0 < t < 7.3 else 0)
def a2(t):  # 8–13 Bonnie
    fly = seg(t, 10.8, 11.4); up = 60 * ee(fly) + 10 * math.sin(t * 6) * (fly > 0) if t < 12.4 else lerp(60, 0, eo(seg(t, 12.4, 12.8)))
    sx = 18 * math.sin((t - 10.8) * 3) if 10.8 < t < 12.4 else 0
    im = stage0(t, {"puppet": dict(eyes="pin")}); d = ImageDraw.Draw(im)
    mg_draw(im, "broken", dx=sx, dy=-up, sway=int(2 * math.sin(t * 8))); plug_at(im, "p", mx=BX + 4 + sx, my=BY - 30 - up)
    if 10.8 < t < 12.4: prop(d, BX + 4 + sx, BY - up + 2, t)
    cup_state(im, t, 12.4, x=BX + 4 + sx if 10.8 < t else 52, y=BY - 76 - up if 10.8 < t else BY, sc=.7 if 10.8 < t else .9)
    if t < 10.8:
        dx = lerp(0, 30, ee(seg(t, 8.0, 8.8))); dy = lerp(0, 50, ee(seg(t, 8.0, 8.8))); k = lerp(1, 1.2, ee(seg(t, 8.0, 8.8)))
        arm = 3 if t < 9.8 else 1; who2(im, "bonnie", dx=dx, dy=dy - (abs(int(4 * math.sin(t * 12))) if t > 9.8 else 0), k=k, arm=arm, jaw=4 if t > 9.8 else 0)
        hx, hy = 36 + dx + 16, 200 + dy - 40; wrench(d, hx, hy, (t * 6 if t < 9.8 else math.sin(t * 20)))
        if t > 9.8: [d.text((hx + 8 + 6 * i, hy - 16 - 10 * ((t * 2 + i * .3) % 1)), "♪" if False else "*", font=FT[8], fill="#ffe040") for i in range(2)]; bubble(im, hx - 4, hy - 56, "fire")
    elif t < 12.4: who2(im, "bonnie", dx=sx + 52, dy=76 - max(up, 30), k=1.1, arm=2, mood="shock", still=True)
    else: who2(im, "bonnie", lie=True, dx=40, dy=48, eyes="stun", still=True); [d.point((70 + 10 * math.cos(t * 6 + i * 2), 230 + 4 * math.sin(t * 6 + i * 2)), fill="#ffe040") for i in range(3)]
    who2(im, "freddy", arm=4 if t > 10.8 else 0, mood="shock" if t > 10.8 else "smile"); who2(im, "chica", arm=4 if t > 10.8 else 0, mood="shock" if t > 10.8 else "smile")
    if t > 12.4: boomx(im, (t - 12.4) / .35, BX + 4 + sx, BY - 76 - up, 1.2); splats(im, [(BX - 6, BY - 40, 7), (20, 180, 5), (150, 182, 5)], min(1, (t - 12.4) * 6))
    tlabel(im, t, 8.0, "2ª"); return im, (5 if 12.4 < t < 12.7 else (1 if 10.8 < t < 12.4 else 0))
def a3(t):  # 13–18 Chica
    im = stage0(t, {"bonnie": {}, "puppet": dict(eyes="pin")}); d = ImageDraw.Draw(im)
    back = t > 14.0; wb = lerp(0, 34, seg(t, 15.2, 16.2)) if t < 17.6 else 34
    mg_draw(im, "back" if back else "broken", dx=wb, sway=int(3 * math.sin(t * 12)) if 15.2 < t < 16.2 else 0); plug_at(im, "p", mx=BX + 4 + wb)
    for i, (x0, c) in enumerate(((BX + 26, "#3060c0"), (BX + 12, "#c0c8d0"))):  # ferramentas caindo
        k = seg(t, 15.6 + i * .2, 16.0 + i * .2)
        if k > 0: y = BY - 4 + 60 * k * k; d.rectangle([x0 + 20 * k, y, x0 + 8 + 20 * k, y + 4], fill=c, outline="#000")
    if t < 16.4: cup_state(im, t, 99 if t < 16.2 else 16.6)
    elif t < 16.8: k = seg(t, 16.4, 16.8); cupcake(im, lerp(140, -30, k), BY - 80 * math.sin(math.pi * k), .8, eyes="worry", red=1.)
    elif t < 17.6:
        k = seg(t, 16.8, 17.6); x = lerp(-20, 52, k); y = BY - abs(40 * math.sin(k * math.pi * 3)) * (1 - k * .5); cupcake(im, x, y, .9, 1 + .15 * math.cos(k * 30), eyes="worry", red=1., mouth="o", t=t)
        d.text((x + 10, y - 26), "~", font=FT[10], fill="#ffffff")
    dx = lerp(0, -24, ee(seg(t, 13.0, 13.6))); pose = dict(arm=0, fl=True)
    if 13.6 < t < 14.6: pose = dict(arm=3, fl=True)
    elif 14.6 < t < 15.2: pose = dict(arm=2, jaw=6); dx -= 0
    elif 16.2 < t < 16.8: pose = dict(arm=1 if t < 16.4 else 3, fl=True)
    elif t > 17.6: pose = dict(arm=4, mood="shock")
    who2(im, "chica", dx=dx, dy=-abs(int(8 * math.sin(t * 14))) if 14.6 < t < 15.2 else 0, **pose)
    who2(im, "freddy", arm=4 if t > 15.2 else 0, mood="shock" if t > 15.2 else "smile")
    if 14.6 < t < 15.2: bubble(im, 126, 120, "heart")
    if 13.9 < t < 14.2: [d.arc([BX - 8, BY - 86, BX + 16, BY - 62], a, a + 90, fill="#ffffff", width=2) for a in (0, 180)]
    if t > 17.6: boomx(im, (t - 17.6) / .35, 52, BY - 10); splats(im, [(122, 190, 7), (112, 214, 6), (52, BY - 6, 6)], min(1, (t - 17.6) * 6))
    tlabel(im, t, 13.0, "3ª"); return im, (5 if 17.6 < t < 17.9 else 0)
def toolbox(d, x, y, lid=0., sh=0):
    d.rectangle([x - 12 + sh, y - 14, x + 12 + sh, y], fill="#c03030", outline="#3a0808"); d.rectangle([x - 4 + sh, y - 9, x + 4 + sh, y - 5], fill="#ffe040", outline="#000")
    ly = y - 14 - 60 * lid; d.rectangle([x - 13 + sh, ly - 4, x + 13 + sh, ly], fill="#d84040", outline="#3a0808"); d.rectangle([x - 4 + sh, ly - 7, x + 4 + sh, ly - 4], outline="#3a0808")
def a4(t):  # 18–23 quarta tentativa: sincronia, olhos acendem, cupcake trancado, caixa explode
    sync = t < 21.6; im = stage0(t, {"bonnie": dict(dx=14, arm=3 if 18.4 < t < 19.6 else 0), "puppet": dict(eyes="pin", dx=-10)}); d = ImageDraw.Draw(im)
    kind = "fixed" if 19.4 < t < 21.6 else "broken"
    mg_draw(im, kind, **(dict(eyes="on", jaw=2) if kind == "fixed" else {})); plug_at(im, "p")
    if 19.4 < t < 21.6 and int(t * 8) % 2: [d.ellipse([BX + 4 + s * 5 - 2, BY - 82, BX + 4 + s * 5 + 2, BY - 78], fill="#fff6a0") for s in (-1, 1)]
    if t > 21.6:
        r = random.Random(4)
        for i in range(10): a = r.uniform(3.4, 6.0); sp = r.uniform(40, 90); k = seg(t, 21.6, 22.4); x = BX + math.cos(a) * sp * k; y = 150 + math.sin(a) * sp * k + 140 * k * k; d.rectangle([x - 3, y - 2, x + 3, y + 2], fill=r.choice(["#e6dabe", "#ec7880", "#9aa8b8"]), outline="#120818")
    sh = int(round(math.sin(t * 60))) if 20.4 < t < 21.6 else 0
    if t < 20.0: cup_state(im, t, 99)
    if 19.6 < t < 20.0: k = seg(t, 19.6, 20.0); cupcake(im, 52, BY - 20 * k, .9 * (1 - k * .3))
    if t > 19.8: toolbox(d, 52, BY, seg(t, 21.6, 22.2), sh)
    if 20.4 < t < 21.6: d.text((60 + sh, BY - 30), "~", font=FT[8], fill=(255, 255, 255, 160))
    clk = [18.6, 19.0, 19.4]; on = any(c <= t < c + .15 for c in clk)
    who2(im, "freddy", dx=16, arm=3 if on or 20.4 < t < 21.6 else (2 if t < 19.6 else 0), mood="shock" if t > 21.6 else "smile"); who2(im, "chica", dx=-16, arm=3 if on else 0, mood="shock" if t > 21.6 else "smile")
    if on: [d.line([BX + 4, 140, BX + 4 + 10 * math.cos(a), 140 + 10 * math.sin(a)], fill="#ffffff", width=2) for a in (0, 1.6, 3.2, 4.7)]
    if 19.4 < t < 20.0: [bubble(im, x, 120, "heart") for x in (30, 140)]
    if t > 21.6: boomx(im, (t - 21.6) / .35, 52, BY - 10, 1.3); splats(im, [(40, 190, 7), (146, 196, 7), (BX, 150, 8), (60, 230, 6)], min(1, (t - 21.6) * 6))
    if t < 19.4: label(im, "4ª TENTATIVA...", 12) if t < 19.2 else None
    return im, (6 if 21.6 < t < 21.95 else 0)
def bbs(t):  # 23–31 BB raciocina, arranca o plugue na força, os quatro montam na marra
    im = stage0(t, None); d = ImageDraw.Draw(im)
    fixed = t > 29.6; mg_draw(im, "fixed" if fixed else "broken", **(dict(eyes="on", jaw=6 if t > 30 else 2, arm=2 if t > 30.4 else 0) if fixed else dict(sway=int(2 * math.sin(t * 30)) if 28 < t < 29.6 else 0)))
    if t < 26.9: plug_at(im, "p")
    elif t < 27.6: k = seg(t, 26.9, 27.6); plug_at(im, "air", (lerp(SP_ + 4, YS + 2, k), SY_ - 13 - 22 * math.sin(math.pi * k)))
    else: plug_at(im, "y")
    up = t > 28.0
    if not up:
        for n in ("freddy", "chica"): who2(im, n, crouch=26, eyes="closed", mood="shock", arm=0, still=True, dy=2)
        who(im, "bonnie", crouch=26, eyes="closed", mood="shock"); who(im, "puppet", eyes="pin", crouch=14)
        for x, y in ((22, 190), (146, 192), (36, 150)): [ImageDraw.Draw(im).point((x + 8 * math.cos(t * 6 + i * 2), y + 3 * math.sin(t * 6 + i * 2)), fill="#ffe040") for i in range(3)]
        splats(im, [(22, 214, 5), (146, 216, 5), (36, 170, 4)])
    else:
        hit = (t * 5) % 1 < .3 and t < 29.6
        who2(im, "freddy", dx=18, arm=(3 if hit else 2) if t < 29.6 else 4, mood="shock" if t > 29.6 else "angry", jaw=8 if t > 30 else 2)
        who2(im, "chica", dx=-18, fl=t < 29.6, arm=3 if t < 29.6 else 4, mood="shock" if t > 29.6 else "angry", jaw=8 if t > 30 else 0)
        who(im, "bonnie", dx=10, arm=3 if t < 29.6 else 4, mood="shock" if t > 29.6 else "angry", jaw=8 if t > 30 else 0); who(im, "puppet", dx=-8, eyes="pin")
        if t < 29.6:
            for i in range(3): x, y = BX + 4 + 24 * math.cos(t * 7 + i * 2), 160 + 14 * math.sin(t * 9 + i); d.ellipse([x - 6, y - 4, x + 6, y + 4], fill=(230, 230, 240))
            if hit: [d.line([BX + 4, 130, BX + 4 + 12 * math.cos(a), 130 + 12 * math.sin(a)], fill="#ffffff", width=2) for a in (0, 1.2, 2.4, 3.6, 4.8)]
        if 29.6 < t < 29.8: flash(im, 1 - (t - 29.6) / .2)
    bx = lerp(-20, 140, ee(seg(t, 24.0, 25.2))) if t < 26.0 else 140; grab = 26.4 < t < 27.6
    put(im, spr(bb, .3, grab, arms="grab" if grab else ("point" if 25.6 < t < 26.4 else "hold"), lean=-6 if grab else 0, step=(1 if int(t * 6) % 2 else -1) if 24 < t < 25.2 else 0), bx if not grab else YS + 30, 252)
    if t < 26.4 or t > 27.6: lolli(d, (bx if not grab else YS + 30) - 14, 222)
    if 25.2 < t < 25.7: bubble(im, bx, 170, "?")
    if 25.7 < t < 26.6: bubble(im, bx, 170, "bulb")
    if 25.9 < t < 26.4 and int(t * 8) % 2: d.rectangle([SP_ - 13, SY_ - 28, SP_ + 13, SY_ + 2], outline="#ff4040", width=2); d.rectangle([YS - 13, SY_ - 28, YS + 13, SY_ + 2], outline="#40ff40", width=2)
    if grab: [d.line([YS + 14 + i * 3, SY_ - 30 + i * 8, YS + 20 + i * 3, SY_ - 32 + i * 8], fill="#ffffff") for i in range(3)]
    if 27.55 < t < 27.8: [d.line([YS, SY_ - 13, YS + 10 * math.cos(a), SY_ - 13 + 10 * math.sin(a)], fill="#ffe040", width=2) for a in (0, 1.6, 3.2, 4.7)]
    if t > 30: [d.text((x, 120), "!", font=FT[16], fill="#ff4040", anchor="mm", stroke_width=1, stroke_fill="#000") for x in (20, 46, 150)]
    if 26.2 < t < 28.0:  # close de força no plugue (2x)
        im = im.crop((48, 160, 138, 320)).resize((180, 320), Image.NEAREST)
    return im, (2 if 27.55 < t < 27.7 else 0)
def endg(t):  # 31–36: joinha, cupcake sorri, abraço forte demais -> plugue volta para a roxa -> loop
    if t >= 34.2: im = scene_hook(t - 36.0, min(1., .75 + (t - 36) * .2 + .2)); label(im, "4ª TENTATIVA...", 12) if t > 35.6 else None; return im, 0
    im = stage0(t, {"bonnie": dict(arm=2 if t < 32 else 3, dx=lerp(0, 22, seg(t, 32, 32.6))), "puppet": dict(eyes="pin", dx=lerp(0, -18, seg(t, 32, 32.6)))}); d = ImageDraw.Draw(im)
    fixed = t < 33.6 or int(t * 12) % 2 and t < 34.0
    mg_draw(im, "fixed" if fixed else "broken", **(dict(eyes="on", jaw=6 if t < 33 else 0, arm=2) if fixed else {}))
    if t < 33.0: plug_at(im, "y")
    elif t < 33.6: k = seg(t, 33.0, 33.6); plug_at(im, "air", (lerp(YS, SP_, k), SY_ - 13 - 30 * math.sin(math.pi * k)))
    else: plug_at(im, "p")
    cupcake(im, 52, BY, .9, eyes="on", t=t)
    hug = seg(t, 32.0, 32.6)
    who2(im, "freddy", dx=34 * hug, arm=2 if t < 32 else 3, jaw=6 if t < 33 else 0, mood="smile" if t < 33.6 else "shock"); who2(im, "chica", dx=-34 * hug, fl=t > 32, arm=2 if t < 32 else 3, mood="smile" if t < 33.6 else "shock")
    put(im, spr(bb, .3, arms="up" if t < 32 else "hold"), 128, BY - 1)
    if t < 32: [thumb_b(im, x, y - int(3 * abs(math.sin(t * 6 + x)))) for x, y in ((70, 100), (100, 92), (120, 112))]
    if 32.4 < t < 33.4: [bubble(im, x, 110, "heart") for x in (40, 92, 140)]
    if 32.6 < t < 33.0: [d.line([BX + 4 + s * 30, 170, BX + 4 + s * 38, 166], fill="#ffffff") for s in (-1, 1)]
    if 33.6 < t < 34.2: bubble(im, 92, 100, "!")
    return im, (3 if 32.95 < t < 33.1 else 0)
SEG = [(0, 3, hook), (3, 8, a1), (8, 13, a2), (13, 18, a3), (18, 23, a4), (23, 31, bbs), (31, 36.01, endg)]
def render(t):
    for a, b, f in SEG:
        if a <= t < b: im, sk = f(t); break
    im = shake(im, sk, t); vign(im); wm(im, t); return im
if __name__ == "__main__":
    if len(sys.argv) > 1:
        ts = [float(x) for x in sys.argv[1].split(",")]; sh = Image.new("RGB", (W * 2 * len(ts), H * 2))
        for i, tt in enumerate(ts): sh.paste(render(tt).convert("RGB").resize((W * 2, H * 2), Image.NEAREST), (i * W * 2, 0))
        sh.save("q.png"); print("ok"); sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "24", "-i", "-", "-c:v", "libx264", "-crf", "18", "-tune", "animation", "-pix_fmt", "yuv420p", "mg_sem_audio.mp4"], stdin=subprocess.PIPE)
    for n in range(864): ff.stdin.write(up6(render(n / 24)).tobytes())
    ff.stdin.close(); ff.wait(); print("ok")
