# Boss Fight v4: timeline de boss.py (intacto) com o Nightmare NOVO (nm2/: arte da folha de referência, articulado).
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "nm2")]
src = open(os.path.join(H, "boss.py")).read()
REP = [('im = spr("nm", S["step"], S["lean"], S["crouch"], S["jaw"], S["tilt"], S["arm"], S["look"], None); fx, fy = 84, 226',
        'im = nm_pose(S["step"], S["lean"], S["crouch"], S["jaw"], S["tilt"], S["arm"], S["look"], q(math.sin(t * 2.1) * 4), "narrow" if (S["jaw"] >= 12 or 42 <= t < 45.2) else ("off" if t > 47.6 else "normal")); fx, fy = NMFEET'),
       ('hx = S["x"] - 84 + (70 + S["lean"] + S["tilt"]) * 1.2; hy = S["y"] - 226 + (50 + S["crouch"] - 9.5) * 1.2',
        'hx = S["x"] - NMFEET[0] + NMP + (NME[0][0] + NME[1][0]) / 2 + S["lean"]; hy = S["y"] - NMFEET[1] + NME[0][1] + S["crouch"]'),
       ('ex = hx + s * 12 + S["look"] * 1.2', 'ex = hx + s * 13 + max(-2, min(2, S["look"]))'),
       ('if n == "nm": im = nightmare(0, 0, 0, 0, 0, 0, 0).resize((140, 200), Image.NEAREST)', 'if n == "nm": im = nm_pose().crop((NMFEET[0] - 70, 0, NMFEET[0] + 70, 200))'),
       ('"foxy": 58, "nm": 50}[n]', '"foxy": 58, "nm": 60}[n]')]
for a, b in REP:
    assert a in src, a[:50]; src = src.replace(a, b)
src = src.replace("# ---------- personagens: trilhas ----------", "from nm4 import nm_pose, FEET as NMFEET, EYES as NME, P as NMP\n# ---------- personagens: trilhas ----------", 1)
exec(compile(src, os.path.join(H, "boss.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(H, "boss.py")})
