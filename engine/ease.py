"""Easing, spring, squash-and-stretch, and camera-shake helpers inspired by Manim and map-shorts."""
import math


def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if x < lo else hi if x > hi else x


def linear(t: float) -> float:
    return clamp(t)


def smooth(t: float) -> float:
    """Manim-style smooth sigmoid-like S-curve."""
    t = clamp(t)
    return t * t * (3.0 - 2.0 * t)


def in_out_sine(t: float) -> float:
    t = clamp(t)
    return -(math.cos(math.pi * t) - 1.0) / 2.0


def in_out_cubic(t: float) -> float:
    t = clamp(t)
    return 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def in_out_quint(t: float) -> float:
    t = clamp(t)
    return 16 * t**5 if t < 0.5 else 1 - (-2 * t + 2) ** 5 / 2


def out_cubic(t: float) -> float:
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def out_quart(t: float) -> float:
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 4


def out_back(t: float, s: float = 1.70158) -> float:
    """Crisp editorial spring pop-in overshoot."""
    t = clamp(t)
    c3 = s + 1.0
    return 1.0 + c3 * (t - 1.0) ** 3 + s * (t - 1.0) ** 2


def out_elastic(t: float, amp: float = 1.0, period: float = 0.42) -> float:
    """Energetic cartoon elastic bounce for juicy sprite pop-ins."""
    t = clamp(t)
    if t <= 0.0 or t >= 1.0:
        return t
    c4 = (2.0 * math.pi) / period
    return amp * (2.0 ** (-9.0 * t)) * math.sin((t * 10.0 - 0.75) * c4) + 1.0


def out_bounce(t: float) -> float:
    """Crisp landing bounce for falling stamps, bills, and props."""
    t = clamp(t)
    n1, d1 = 7.5625, 2.75
    if t < 1.0 / d1:
        return n1 * t * t
    if t < 2.0 / d1:
        t -= 1.5 / d1
        return n1 * t * t + 0.75
    if t < 2.5 / d1:
        t -= 2.25 / d1
        return n1 * t * t + 0.9375
    t -= 2.625 / d1
    return n1 * t * t + 0.984375


def in_cubic(t: float) -> float:
    t = clamp(t)
    return t * t * t


def squash_stretch(p: float, strength: float = 0.28) -> tuple[float, float]:
    """Returns (sx, sy) volume-preserving squash-and-stretch multipliers across p in [0, 1]."""
    p = clamp(p)
    if p <= 0.001:
        return (0.01, 0.01)
    if p >= 0.999:
        return (1.0, 1.0)
    base = out_back(p, s=1.9)
    wobble = math.sin(p * math.pi * 2.5) * math.exp(-p * 3.8) * strength
    sx = max(0.05, base * (1.0 - wobble))
    sy = max(0.05, base * (1.0 + wobble))
    return sx, sy


def shake_offset(t: float, t0: float, dur: float = 0.32, amp: float = 14.0, freq: float = 34.0) -> tuple[float, float]:
    """Damped 2D impact shake offset in pixels."""
    if t < t0 or t > t0 + dur or dur <= 0:
        return (0.0, 0.0)
    u = clamp((t - t0) / dur)
    decay = max(0.0, 1.0 - u) ** 2.2
    dx = math.sin(u * freq * math.pi) * amp * decay
    dy = math.cos(u * freq * 0.83 * math.pi + 0.7) * amp * 0.78 * decay
    return (dx, dy)


def prog(t: float, t0: float, t1: float, fn=smooth) -> float:
    """Normalized progress in [0, 1] for time t across [t0, t1] with easing fn."""
    if t1 <= t0:
        return 1.0 if t >= t0 else 0.0
    if t <= t0:
        return 0.0
    if t >= t1:
        return 1.0
    return fn((t - t0) / (t1 - t0))


def envelope(t: float, t_in: float, t_out: float, fade_in: float = 0.25, fade_out: float = 0.25) -> float:
    """Smooth fade-in and fade-out alpha envelope for [t_in, t_out]."""
    if t < t_in or t > t_out:
        return 0.0
    a_in = prog(t, t_in, t_in + fade_in, out_cubic) if fade_in > 0 else 1.0
    a_out = 1.0 - prog(t, t_out - fade_out, t_out, in_cubic) if fade_out > 0 else 1.0
    return clamp(min(a_in, a_out))
