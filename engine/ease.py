"""Easing & rate functions inspired by Manim and map-shorts."""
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


def in_cubic(t: float) -> float:
    t = clamp(t)
    return t * t * t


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
