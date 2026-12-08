# Animações reutilizáveis do Nightmare: cada uma devolve (pose, jaw). pose: peça -> (ângulo, dx, dy).
import math
def sm(a): a = min(1, max(0, a)); return a * a * (3 - 2 * a)
def legs(p, lift_l=0, lift_r=0, bend=0):
    for s, lift, sg in (("L", lift_l, -1), ("R", lift_r, 1)):
        p["thigh_" + s] = (sg * (3 + bend * 4) - sg * lift * 6, 0, 0); p["shin_" + s] = (-sg * (bend * 6) + sg * lift * 8, 0, -lift * 7); p["foot_" + s] = (-(p["thigh_" + s][0] + p["shin_" + s][0]), 0, 0)
def arms(p, l=(0, 0, 0), r=(0, 0, 0)):
    for s, (a1, a2, a3), sg in (("L", l, -1), ("R", r, 1)): p["upper_arm_" + s] = (a1 * -sg, 0, 0); p["forearm_" + s] = (a2 * -sg, 0, 0); p["hand_" + s] = (a3 * -sg, 0, 0)
def base(t, crouch=0, tilt=0, lean=0):
    b = math.sin(t * 2.2) * 1.2; p = {"torso": (lean, 0, b * .5 + crouch), "pelvis": (0, 0, crouch * .6), "head_shell": (tilt + math.sin(t * 1.3) * 1.5, 0, b * .5)}
    for s in "LR": p["shoulder_" + s] = (0, 0, b * .3)
    return p
def idle(t, **k):
    p = base(t); legs(p); arms(p, (math.sin(t * 2.2) * 2, 4, 0), (math.sin(t * 2.2 + .5) * 2, 4, 0)); return p, .05 + .04 * (math.sin(t * 1.7) > .8)
def head_tilt(t, **k):
    p = base(t, tilt=14 * math.sin(min(1, t / .6) * math.pi / 2) if t < 1.2 else 14 * (1 - sm((t - 1.2) / .5))); legs(p); arms(p); return p, .08
def jaw_open_close(t, **k):
    p = base(t, tilt=-3 * sm(t / .3)); legs(p); arms(p, (6, 10, 0), (6, 10, 0)); j = sm(t / .35) if t < .9 else 1 - sm((t - .9) / .35); return p, j
def walk(t, **k):
    ph = t * 2 * math.pi * 1.1; a, b = max(0, math.sin(ph)), max(0, -math.sin(ph))
    p = base(t, crouch=abs(math.sin(ph)) * 2, lean=math.sin(ph) * 2); legs(p, a, b, .3)
    arms(p, (math.sin(ph) * 10, 8, 0), (-math.sin(ph) * 10, 8, 0)); return p, .1
def attack_lunge(t, **k):
    if t < .35: k_ = sm(t / .35); p = base(t, crouch=6 * k_, tilt=-4 * k_); legs(p, bend=k_); arms(p, (-20 * k_, 30 * k_, 10 * k_), (-20 * k_, 30 * k_, 10 * k_)); return p, .2 * k_
    if t < .6: k_ = sm((t - .35) / .12); p = base(t, crouch=6 - 8 * k_, tilt=-4 + 10 * k_); legs(p, bend=1 - k_); arms(p, (-20 + 95 * k_, 30 - 40 * k_, 10 - 20 * k_), (-20 + 95 * k_, 30 - 40 * k_, 10 - 20 * k_)); return p, .2 + .8 * k_
    k_ = sm((t - .6) / .5); p = base(t, crouch=-2 + 2 * k_, tilt=6 - 6 * k_); legs(p); arms(p, (75 - 75 * k_, -10 + 10 * k_, -10 + 10 * k_), (75 - 75 * k_, -10 + 10 * k_, -10 + 10 * k_)); return p, 1 - .9 * k_
def recoil(t, **k):
    k_ = sm(t / .15) if t < .3 else 1 - sm((t - .3) / .6); p = base(t, crouch=-3 * k_, tilt=-10 * k_, lean=-6 * k_); legs(p, bend=.3 * k_)
    arms(p, (40 * k_, 30 * k_, 0), (55 * k_, 20 * k_, 0)); return p, .5 * k_
def pose_hold(t, **k):
    p = base(t * .3, crouch=4, tilt=6); legs(p, bend=.6); arms(p, (55, 40, 15), (55, 40, 15)); return p, .85
def from_boss(t, step=0, lean=0, crouch=0, jaw=0, tilt=0, arm=0):
    """Ponte com a timeline do boss.py (parâmetros antigos -> pose do rig)."""
    p = base(t, crouch=crouch * .6, tilt=tilt * 1.2, lean=lean * .4); a, b = max(0, step), max(0, -step); legs(p, a, b, crouch / 14)
    A = {0: ((math.sin(t * 2.2) * 2, 4, 0), (math.sin(t * 2.2 + .5) * 2, 4, 0)), 1: ((70, 30, 10), (70, 30, 10)), 2: ((10, 40, 0), (85, -5, -10)), 3: ((-20, 30, 10), (-20, 30, 10))}[arm]
    arms(p, *A); return p, min(1, jaw / 16)
ANIMS = dict(idle=idle, head_tilt=head_tilt, jaw_open_close=jaw_open_close, walk=walk, attack_lunge=attack_lunge, recoil=recoil, pose_hold=pose_hold, from_boss=from_boss)
