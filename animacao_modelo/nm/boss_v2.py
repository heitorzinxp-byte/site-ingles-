# Boss Fight v2: mesma timeline de boss.py, com o Nightmare novo (nightmare_rig.py, fiel à referência).
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
src = open(os.path.join(H, "boss.py")).read()
REP = [("def nightmare(step", "def nightmare_v1(step"),
       ('im = spr("nm", S["step"], S["lean"], S["crouch"], S["jaw"], S["tilt"], S["arm"], S["look"], None); fx, fy = 84, 226',
        'im = spr("nm", S["step"], S["lean"], S["crouch"], S["jaw"], S["tilt"], S["arm"], (S["look"], nmmood(t, S)), None); fx, fy = 100, 250'),
       ('hx = S["x"] - 84 + (70 + S["lean"] + S["tilt"]) * 1.2; hy = S["y"] - 226 + (50 + S["crouch"] - 9.5) * 1.2',
        'E = eyes_at(S["lean"], S["crouch"], S["tilt"]); hx = S["x"] - 100 + (E[0][0] + E[1][0]) / 2; hy = S["y"] - 250 + E[0][1]'),
       ('ex = hx + s * 12 + S["look"] * 1.2', 'ex = hx + s * 12 + S["look"]'),
       ('if n == "nm": im = nightmare(0, 0, 0, 0, 0, 0, 0).resize((140, 200), Image.NEAREST)', 'if n == "nm": im = rig().crop((30, 4, 170, 204))'),
       ('"foxy": 58, "nm": 50}[n]', '"foxy": 58, "nm": 54}[n]')]
for a, b in REP:
    assert a in src, a[:50]; src = src.replace(a, b)
src = src.replace("# ---------- personagens: trilhas ----------", '''from nightmare_rig import rig, eyes_at
def nightmare(step, lean, crouch, jaw, tilt, arm, lm):
    look, mood = lm
    return rig(lean=lean, crouch=crouch, jaw=jaw, roll=tilt, arms=arm, steps=step, mood=mood, look=look)
def nmmood(t, S):
    if t < 1: return "blood"
    if S["rot"] > 30 or 40.3 <= t < 42.0 or 47.4 <= t: return "hurt"
    if 42.0 <= t < 45.2 or S["jaw"] >= 12: return "mad"
    if 12.0 <= t < 13.0: return "normal"
    return "normal"
# ---------- personagens: trilhas ----------''', 1)
exec(compile(src, os.path.join(H, "boss.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(H, "boss.py")})
