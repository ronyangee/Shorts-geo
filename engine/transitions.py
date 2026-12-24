"""Analog editorial transitions: VHS horizontal scanline noise + bold white >> / << icon.

Implements Section 4 of docs/STYLE_GUIDE.md.
"""
from __future__ import annotations

import math
import cairo
import numpy as np


def vhs_fast_forward(fr, progress: float, direction: str = "forward", intensity: float = 1.0) -> None:
    """Applies soft horizontal analog VHS scanlines, tracking noise bars, and a crisp bold white
    '>>' (or '<<' rewind) symbol in the center of the frame."""
    if progress <= 0.01 or progress >= 0.99:
        return
    # Bell envelope peaking in the middle of the transition
    env = math.sin(math.pi * progress) ** 0.7 * intensity
    if env <= 0.01:
        return

    # 1. Subtle pixel-level horizontal analog scanline noise & tracking bands on the Cairo surface
    fr.surface.flush()
    buf = np.frombuffer(fr.surface.get_data(), dtype=np.uint8)
    pw, ph = fr.surface.get_width(), fr.surface.get_height()
    img = buf.reshape((ph, pw, 4))

    rng = np.random.default_rng(int(fr.t * 1000) + 17)
    # Faint horizontal scanline darkening every 4 rows
    scan = np.ones((ph, 1, 1), dtype=np.float32)
    scan[::4] = 1.0 - 0.18 * env
    # A couple of translucent analog tracking static bands drifting vertically
    band_y = int(((fr.t * 2.7) % 1.0) * ph)
    band_h = max(8, ph // 26)
    y0, y1 = max(0, band_y), min(ph, band_y + band_h)

    rgb = img[:, :, :3].astype(np.float32) * scan
    # Subtle snow noise across the static band
    if y1 > y0:
        noise = rng.normal(0.0, 32.0 * env, size=(y1 - y0, pw, 1)).astype(np.float32)
        rgb[y0:y1] = np.clip(rgb[y0:y1] + noise + 18.0 * env, 0, 255)
        # Tiny horizontal tracking jitter on that band
        shift = int(rng.integers(-10, 11) * env)
        if shift != 0:
            rgb[y0:y1] = np.roll(rgb[y0:y1], shift, axis=1)

    # Slight overall desat/cool wash during FF/REW
    lum = (rgb[:, :, 2] * 0.3 + rgb[:, :, 1] * 0.59 + rgb[:, :, 0] * 0.11)[..., None]
    rgb = rgb * (1.0 - 0.32 * env) + lum * (0.32 * env)
    img[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    fr.surface.mark_dirty()

    # 2. Bold clean white >> (or <<) fast-forward/rewind icon centered on screen
    c = fr.ctx
    cx, cy = fr.W * 0.5, fr.H * 0.48
    sign = 1.0 if direction == "forward" else -1.0

    c.save()
    c.translate(cx, cy)
    c.scale(sign, 1.0)

    def _draw_chevrons(dx: float, dy: float, rgba: tuple[float, float, float, float]) -> None:
        c.set_source_rgba(*rgba)
        for ox in (-46.0, 18.0):
            c.new_path()
            c.move_to(ox + dx, -52 + dy)
            c.line_to(ox + 56 + dx, 0 + dy)
            c.line_to(ox + dx, 52 + dy)
            c.close_path()
            c.fill()

    # Soft shadow + crisp white triangles
    _draw_chevrons(0, 6, (0.04, 0.06, 0.10, 0.45 * env))
    _draw_chevrons(0, 0, (1.0, 1.0, 1.0, 0.94 * env))
    c.restore()
