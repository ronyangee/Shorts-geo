"""Dynamic 2.5D camera path with van Wijk-Nuij flights, whip-pans, punch-zooms, impact shakes, and subtle breathing."""
from __future__ import annotations

import math
from dataclasses import dataclass

from . import ease as E
from .geo import inv_merc, merc


@dataclass
class View:
    """Camera center (cx, cy), horizontal span w in normalized Mercator [0, 1], and optional 2.5D pitch/bearing."""

    cx: float
    cy: float
    w: float
    pitch: float = 0.0     # 0..45 deg 2.5D perspective tilt
    bearing: float = 0.0   # -180..180 deg map rotation

    @classmethod
    def at(cls, lon: float, lat: float, width_deg: float, pitch: float = 0.0, bearing: float = 0.0) -> "View":
        x, y = merc(lon, lat)
        return cls(float(x), float(y), max(1e-4, float(width_deg) / 360.0), float(pitch), float(bearing))

    @classmethod
    def fit(cls, bbox: tuple[float, float, float, float], W: int, H: int, pad: float = 0.22,
            y_shift: float = 0.0, pitch: float = 0.0, bearing: float = 0.0) -> "View":
        """Fit a Mercator bbox cleanly inside portrait WxH with vertical safe-zone offset."""
        x0, y0, x1, y1 = bbox
        bw = max(1e-4, x1 - x0)
        bh = max(1e-4, y1 - y0)
        w = max(bw / (1.0 - 2 * pad), bh / ((H / W) * (1.0 - 2 * pad)))
        cx = (x0 + x1) * 0.5
        cy = (y0 + y1) * 0.5 + y_shift * w * (H / W)
        return cls(cx, cy, w, float(pitch), float(bearing))

    @classmethod
    def fit_points(
        cls,
        lonlats: list[tuple[float, float]],
        W: int = 1080,
        H: int = 1920,
        pad_left: float = 0.12,
        pad_right: float = 0.17,
        pad_top: float = 0.22,
        pad_bottom: float = 0.28,
        min_width_deg: float = 6.0,
        pitch: float = 0.0,
        bearing: float = 0.0,
    ) -> "View":
        """Fits every (lon, lat) point cleanly inside YouTube Shorts portrait safe margins.

        Respects left/right margins (right >= 12.2% for Shorts Like/Comment icons + label clearance)
        and top/bottom margins (bottom >= 24% for Shorts title + centered subtitles).
        """
        if not lonlats:
            return cls.at(0.0, 20.0, 120.0, pitch=pitch, bearing=bearing)
        xs = [float(merc(lo, la)[0]) for lo, la in lonlats]
        ys = [float(merc(lo, la)[1]) for lo, la in lonlats]

        # Handle wrap-around cleanly: test unwrapped vs shifted-by-1 and pick narrower span
        span_raw = max(xs) - min(xs)
        xs_shift = [x + 1.0 if x < 0.5 else x for x in xs]
        span_shift = max(xs_shift) - min(xs_shift)
        if span_shift < span_raw:
            xs = xs_shift

        x0, x1 = min(xs), max(xs)
        y0, y1 = min(ys), max(ys)
        bw = max(min_width_deg / 360.0, x1 - x0)
        bh = max(1e-4, y1 - y0)

        usable_w = max(0.20, 1.0 - pad_left - pad_right)
        usable_h = max(0.20, 1.0 - pad_top - pad_bottom)
        aspect = H / float(W)
        w = max(bw / usable_w, bh / (aspect * usable_h), min_width_deg / 360.0)
        target_cx_frac = 0.5 * (pad_left + (1.0 - pad_right))
        target_cy_frac = 0.5 * (pad_top + (1.0 - pad_bottom))
        cx = 0.5 * (x0 + x1) - (target_cx_frac - 0.5) * w
        cy = 0.5 * (y0 + y1) - (target_cy_frac - 0.5) * w * aspect
        cx = cx % 1.0
        return cls(cx, cy, w, float(pitch), float(bearing))

    def screen_pt(self, lon: float, lat: float, W: int = 1080, H: int = 1920) -> tuple[float, float]:
        """Projects (lon, lat) to screen pixels using nearest periodic world copy."""
        mx, my = merc(lon, lat)
        k = int(round(self.cx - mx))
        scale = W / self.w
        sx = (mx + k - self.cx) * scale + W * 0.5
        sy = (my - self.cy) * scale + H * 0.5
        return float(sx), float(sy)

    def zoomed(self, factor: float) -> "View":
        return View(self.cx, self.cy, self.w / factor, self.pitch, self.bearing)

    def tilted(self, pitch: float, bearing: float | None = None) -> "View":
        return View(self.cx, self.cy, self.w, float(pitch), self.bearing if bearing is None else float(bearing))

    def shifted(self, dx_frac: float = 0.0, dy_frac: float = 0.0) -> "View":
        return View(self.cx + dx_frac * self.w, self.cy + dy_frac * self.w, self.w, self.pitch, self.bearing)

    def lonlat(self) -> tuple[float, float]:
        lo, la = inv_merc(self.cx % 1.0, self.cy)
        lo_wrapped = ((float(lo) + 180.0) % 360.0) - 180.0
        return lo_wrapped, float(la)


def _shortest_merc_dx(a_cx: float, b_cx: float) -> float:
    """Returns shortest horizontal Mercator delta in `(-0.5, 0.5]` so Pacific flights cross ±180° directly."""
    d = (b_cx - a_cx) % 1.0
    if d > 0.5:
        d -= 1.0
    return d


def _shortest_angle_delta(a_deg: float, b_deg: float) -> float:
    """Returns shortest signed angular delta in `(-180, 180]` degrees."""
    d = (b_deg - a_deg) % 360.0
    if d > 180.0:
        d -= 360.0
    return d


def _lerp_view(a: View, b: View, p: float) -> View:
    w = a.w * ((b.w / a.w) ** p)
    dx = _shortest_merc_dx(a.cx, b.cx)
    db = _shortest_angle_delta(a.bearing, b.bearing)
    return View(
        a.cx + dx * p,
        a.cy + (b.cy - a.cy) * p,
        w,
        a.pitch + (b.pitch - a.pitch) * p,
        a.bearing + db * p,
    )


def vanwijk(a: View, b: View, rho: float = 1.35):
    """van Wijk & Nuij (2003) smooth zoom-and-pan curve with antimeridian wrap & 2.5D pitch/bearing blend."""
    w0, w1 = a.w, b.w
    dx = _shortest_merc_dx(a.cx, b.cx)
    dy = b.cy - a.cy
    db = _shortest_angle_delta(a.bearing, b.bearing)
    u1 = math.hypot(dx, dy)
    if u1 < 1e-7:
        S = abs(math.log(w1 / w0)) / rho if abs(w1 - w0) > 1e-9 else 1.0
        return S, lambda s: _lerp_view(a, b, s / S if S > 0 else 1.0)

    rho2 = rho * rho
    b0 = (w1 * w1 - w0 * w0 + rho2 * rho2 * u1 * u1) / (2 * w0 * rho2 * u1)
    b1 = (w1 * w1 - w0 * w0 - rho2 * rho2 * u1 * u1) / (2 * w1 * rho2 * u1)
    r0 = math.log(-b0 + math.sqrt(b0 * b0 + 1))
    r1 = math.log(-b1 + math.sqrt(b1 * b1 + 1))
    S = (r1 - r0) / rho
    ux, uy = dx / u1, dy / u1
    cosh_r0 = math.cosh(r0)
    sinh_r0 = math.sinh(r0)

    def f(s: float) -> View:
        p = s / S if S > 1e-9 else 1.0
        rs = rho * s + r0
        w = w0 * cosh_r0 / math.cosh(rs)
        u = (w0 / rho2) * (cosh_r0 * math.tanh(rs) - sinh_r0)
        return View(
            a.cx + ux * u,
            a.cy + uy * u,
            w,
            a.pitch + (b.pitch - a.pitch) * p,
            a.bearing + db * p,
        )

    return S, f


class CameraPath:
    """Declarative 2.5D camera timeline with energetic flights, pitch/bearing tilts, whip-pans, punches, shakes, and breathing."""

    def __init__(self, start: View, breathe_amp: float = 0.0):
        self.start = start
        self.segs: list[tuple[float, float, callable]] = []
        self.last = start
        self.t_last = 0.0
        self._punches: list[tuple[float, float, float]] = []
        self._shakes: list[tuple[float, float, float, float]] = []
        self._breathe_amp = breathe_amp

    def _add(self, t0: float, t1: float, fn, end: View) -> "CameraPath":
        t0 = max(t0, self.t_last)
        if t1 < t0:
            t1 = t0
        self.segs.append((t0, t1, fn))
        self.last, self.t_last = end, t1
        return self

    def fly(self, t0: float, t1: float, target: View, ease=E.in_out_cubic, rho: float = 1.32,
            max_w: float | None = 0.52) -> "CameraPath":
        S, f = vanwijk(self.last, target, rho)
        if max_w is None:
            return self._add(t0, t1, lambda p: f(S * ease(p)), target)

        def g(p: float) -> View:
            v = f(S * ease(p))
            a = 0.65 * max_w
            if v.w > a:
                v.w = a + (max_w - a) * math.tanh((v.w - a) / (max_w - a))
            return v

        return self._add(t0, t1, g, target)

    def whip(self, t0: float, t1: float, target: View, arc_zoom: float = 1.18) -> "CameraPath":
        """Snappy high-energy whip-pan transition for Shorts pattern interrupts."""
        a = self.last

        def g(p: float) -> View:
            e = E.in_out_quint(p)
            v = _lerp_view(a, target, e)
            bump = math.sin(math.pi * p) ** 1.3
            return View(v.cx, v.cy, v.w * (1.0 + (arc_zoom - 1.0) * bump), v.pitch, v.bearing)

        return self._add(t0, t1, g, target)

    def move(self, t0: float, t1: float, target: View, ease=E.in_out_cubic) -> "CameraPath":
        a = self.last
        return self._add(t0, t1, lambda p: _lerp_view(a, target, ease(p)), target)

    def drift(self, t0: float, t1: float, zoom: float = 1.06, dx: float = 0.0, dy: float = 0.0,
              dpitch: float = 0.0, dbearing: float = 0.0, ease=E.in_out_sine) -> "CameraPath":
        a = self.last
        b = View(a.cx + dx * a.w, a.cy + dy * a.w, a.w / zoom, a.pitch + dpitch, a.bearing + dbearing)
        return self._add(t0, t1, lambda p: _lerp_view(a, b, ease(p)), b)

    def custom(self, t0: float, t1: float, fn, end: View | None = None) -> "CameraPath":
        e = end if end is not None else fn(t1)
        return self._add(t0, t1, lambda p: fn(t0 + (t1 - t0) * p), e)

    def punch(self, t0: float, dur: float = 0.42, zoom: float = 1.09) -> "CameraPath":
        self._punches.append((float(t0), max(0.05, float(dur)), float(zoom)))
        return self

    def shake(self, t0: float, dur: float = 0.34, px: float = 16.0, freq: float = 34.0, W: int = 1080) -> "CameraPath":
        self._shakes.append((float(t0), max(0.05, float(dur)), float(px) / float(W), float(freq)))
        return self

    def breathe(self, amp: float = 0.012) -> "CameraPath":
        self._breathe_amp = float(amp)
        return self

    def _base_view(self, t: float) -> View:
        v = self.start
        for t0, t1, fn in self.segs:
            if t < t0:
                return View(v.cx, v.cy, v.w, v.pitch, v.bearing)
            if t <= t1:
                p = (t - t0) / (t1 - t0) if t1 > t0 else 1.0
                r = fn(p)
                return View(r.cx, r.cy, r.w, r.pitch, r.bearing)
            v = fn(1.0)
        return View(v.cx, v.cy, v.w, v.pitch, v.bearing)

    def __call__(self, t: float) -> View:
        v = self._base_view(t)

        for t0, dur, z in self._punches:
            if t0 <= t <= t0 + dur:
                u = (t - t0) / dur
                env = math.sin(min(1.0, u / 0.22) * math.pi * 0.5) if u < 0.22 else (1.0 - (u - 0.22) / 0.78) ** 2.0
                v.w /= 1.0 + (z - 1.0) * env

        for t0, dur, amp_frac, freq in self._shakes:
            if t0 <= t <= t0 + dur:
                dx_n, dy_n = E.shake_offset(t, t0, dur, amp=amp_frac, freq=freq)
                v.cx += dx_n * v.w
                v.cy += dy_n * v.w

        if self._breathe_amp > 0:
            v.cx += math.sin(t * 0.85) * self._breathe_amp * 0.35 * v.w
            v.cy += math.cos(t * 0.63) * self._breathe_amp * 0.28 * v.w
            v.w *= 1.0 + math.sin(t * 1.1) * self._breathe_amp * 0.45

        return v
