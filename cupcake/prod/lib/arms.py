"""Biblioteca de braços para todos os animatrônicos (coordenadas do sprite 140x200; ombros em (cx±27, 86), braço = 2 x 31 px).
Movimento dinâmico: interpolação com 'overshoot' (antecipação/retorno), balanço ocioso em oposição, apontar por ângulo."""
import math
SHL, SHR = (43, 86), (97, 86)
REACH = 60
def clamp01(u): return max(0., min(1., u))
def out_back(u, s=1.4):
    u = clamp01(u) - 1; return 1 + (s + 1) * u ** 3 + s * u ** 2
def smooth(u): u = clamp01(u); return u * u * (3 - 2 * u)
def track(t, keys, ease=out_back):
    """keys [(t,(x,y)),...]: ease com overshoot entre as chaves"""
    if t <= keys[0][0]: return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            u = ease((t - t0) / (t1 - t0)); return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
    return keys[-1][1]
def sway(t, side, amp=2.0, f=.7, ph=0.):
    """balanço ocioso das mãos em oposição (respiração): devolve (dx,dy)"""
    p = 2 * math.pi * f * t + (0 if side < 0 else math.pi) + ph
    return (amp * .35 * math.sin(p * .5), amp * math.sin(p))
def idle(t, side, base=None, amp=2.0):
    b = base or ((34, 128) if side < 0 else (106, 128)); d = sway(t, side, amp); return (b[0] + d[0], b[1] + d[1])
def point(side, deg, length=58):
    """mão estendida a partir do ombro; deg medido a partir da horizontal, para fora do corpo (side=-1 esquerda da tela)"""
    S = SHL if side < 0 else SHR; a = math.radians(deg)
    return (S[0] + side * math.cos(a) * length, S[1] - math.sin(a) * length)
def clamp(side, T, R=REACH):
    S = SHL if side < 0 else SHR; dx, dy = T[0] - S[0], T[1] - S[1]; r = math.hypot(dx, dy)
    return T if r <= R else (S[0] + dx * R / r, S[1] + dy * R / r)
