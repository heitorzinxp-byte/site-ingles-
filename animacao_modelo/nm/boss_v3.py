# Boss Fight v3: timeline de boss.py com o Nightmare em peças (nightmare/: parts + rig + anims).
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "nightmare")]
src = open(os.path.join(H, "boss.py")).read()
REP = [("def nightmare(step", "def nightmare_v1(step"),
       ('im = spr("nm", S["step"], S["lean"], S["crouch"], S["jaw"], S["tilt"], S["arm"], S["look"], None); fx, fy = 84, 226',
        'im = nm_render(t, S); fx, fy = NMFEET'),
       ('hx = S["x"] - 84 + (70 + S["lean"] + S["tilt"]) * 1.2; hy = S["y"] - 226 + (50 + S["crouch"] - 9.5) * 1.2',
        'E = nm_eyes(t, S); hx = S["x"] - NMFEET[0] + (E[0][0] + E[1][0]) / 2; hy = S["y"] - NMFEET[1] + E[0][1]'),
       ('ex = hx + s * 12 + S["look"] * 1.2', 'ex = hx + s * 10 + S["look"]'),
       ('if n == "nm": im = nightmare(0, 0, 0, 0, 0, 0, 0).resize((140, 200), Image.NEAREST)', 'if n == "nm": im = nm_render(0, dict(step=0, lean=0, crouch=0, jaw=0, tilt=0, arm=0, look=0, rot=0)).crop((60, 0, 200, 200))'),
       ('"foxy": 58, "nm": 50}[n]', '"foxy": 58, "nm": 58}[n]')]
for a, b in REP:
    assert a in src, a[:50]; src = src.replace(a, b)
src = src.replace("# ---------- personagens: trilhas ----------", '''from rig import NightmareRig, FEET as NMFEET
_NR = NightmareRig()
def _nm_pose(t, S):
    _NR.play("from_boss", t, step=S["step"], lean=S["lean"], crouch=S["crouch"], jaw=S["jaw"], tilt=S["tilt"], arm=S["arm"])
    _NR.look = max(-2, min(2, S["look"])); _NR.eye = "narrow" if (S["jaw"] >= 12 or 42 <= t < 45.2) else ("off" if S.get("rot", 0) > 60 and t > 47.6 else "normal")
def nm_render(t, S): _nm_pose(round(t * 15) / 15, S); return _NR.render()
def nm_eyes(t, S): _nm_pose(round(t * 15) / 15, S); return _NR.eye_points()
# ---------- personagens: trilhas ----------''', 1)
exec(compile(src, os.path.join(H, "boss.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(H, "boss.py")})
