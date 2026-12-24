"""Orthographic 3D satellite globe renderer with seamless transition into flat map views."""
from __future__ import annotations

import math
import os

import cairo
import numpy as np
from PIL import Image

from .camera import View
from .geo import CACHE_DIR, merc
from .tiles import TS, TileSource, provider_name

_TEX: dict[tuple[str, int], np.ndarray] = {}


def globe_texture(provider: str | None = None, level: int = 3) -> np.ndarray:
    """Build or load a cached equirectangular satellite texture for the 3D globe."""
    prov = provider_name(provider)
    key = (prov, level)
    if key in _TEX:
        return _TEX[key]
    os.makedirs(CACHE_DIR, exist_ok=True)
    path = os.path.join(CACHE_DIR, f"globe_{prov}_{level}.jpg")
    if not os.path.exists(path):
        ts = TileSource(prov)
        n = 2**level
        ts.prefetch([(level, x, y) for x in range(n) for y in range(n)])
        mos = np.zeros((n * TS, n * TS, 3), dtype=np.uint8)
        for x in range(n):
            for y in range(n):
                tp = ts.path(level, x, y)
                if os.path.exists(tp):
                    im = Image.open(tp).convert("RGB").resize((TS, TS), Image.Resampling.BILINEAR)
                    mos[y * TS : (y + 1) * TS, x * TS : (x + 1) * TS] = np.asarray(im)
        TW, TH = n * TS, n * TS // 2
        lat = 90.0 - (np.arange(TH) + 0.5) * 180.0 / TH
        _, my = merc(np.zeros_like(lat), lat)
        fy = np.clip(my * n * TS - 0.5, 0, n * TS - 1.001)
        i0 = fy.astype(int)
        w = (fy - i0)[:, None, None]
        eq = mos[i0] * (1 - w) + mos[np.minimum(i0 + 1, n * TS - 1)] * w
        Image.fromarray(eq.astype(np.uint8)).save(path, quality=92)
    tex = np.asarray(Image.open(path).convert("RGB"))
    _TEX[key] = tex
    return tex


class Globe:
    def __init__(self, W: int, H: int, provider: str | None = None, level: int = 3):
        self.W, self.H = W, H
        self.tex = globe_texture(provider, level)
        self.TH, self.TW = self.tex.shape[:2]
        L = np.array([-0.42, 0.52, 0.74], dtype=np.float32)
        self.light = L / np.linalg.norm(L)

    def draw(self, ctx: cairo.Context, lon0: float, lat0: float, R: float, cx: float, cy: float,
             alpha: float = 1.0) -> None:
        if alpha <= 0:
            return
        W, H = self.W, self.H
        x0, x1 = max(0, int(cx - R) - 1), min(W, int(cx + R) + 2)
        y0, y1 = max(0, int(cy - R) - 1), min(H, int(cy + R) + 2)
        if x1 <= x0 or y1 <= y0:
            return

        # Subtle atmosphere halo
        g = cairo.RadialGradient(cx, cy, R * 0.92, cx, cy, R * 1.12)
        g.add_color_stop_rgba(0, 0.36, 0.64, 0.90, 0.35 * alpha)
        g.add_color_stop_rgba(1, 0.05, 0.14, 0.25, 0.0)
        ctx.set_source(g)
        ctx.arc(cx, cy, R * 1.12, 0, 2 * math.pi)
        ctx.fill()

        X = ((np.arange(x0, x1, dtype=np.float32) + 0.5 - cx) / R)[None, :]
        Y = ((cy - (np.arange(y0, y1, dtype=np.float32) + 0.5)) / R)[:, None]
        rho2 = X * X + Y * Y
        inside = rho2 < 1.0
        Z = np.sqrt(np.clip(1.0 - rho2, 0.0, 1.0))
        p0 = math.radians(lat0)
        sp, cp = math.sin(p0), math.cos(p0)
        Xb = np.broadcast_to(X, Z.shape)
        lat = np.arcsin(np.clip(Z * sp + Y * cp, -1.0, 1.0))
        lon = np.arctan2(Xb, Z * cp - Y * sp) + math.radians(lon0)

        u = ((lon / (2 * math.pi) + 0.5) % 1.0) * self.TW - 0.5
        v = np.clip((0.5 - lat / math.pi) * self.TH - 0.5, 0.0, self.TH - 1.001)
        i0 = np.floor(u).astype(np.int32) % self.TW
        j0 = v.astype(np.int32)
        col = self.tex[j0, i0].astype(np.float32)

        # Gentle sphere lighting + limb shading
        Lx, Ly, Lz = self.light
        ndotl = np.clip(Xb * Lx + Y * Ly + Z * Lz, 0.0, 1.0)
        shade = 0.55 + 0.55 * ndotl
        col = np.clip(col * shade[..., None], 0, 255).astype(np.uint8)

        h_box, w_box = col.shape[:2]
        bgra = np.zeros((h_box, w_box, 4), dtype=np.uint8)
        a_mask = (np.clip((1.0 - np.sqrt(np.clip(rho2, 0, 2))) * R * 0.9, 0.0, 1.0) * 255 * alpha).astype(np.uint8)
        bgra[:, :, 0] = (col[:, :, 2].astype(np.uint16) * a_mask // 255).astype(np.uint8)
        bgra[:, :, 1] = (col[:, :, 1].astype(np.uint16) * a_mask // 255).astype(np.uint8)
        bgra[:, :, 2] = (col[:, :, 0].astype(np.uint16) * a_mask // 255).astype(np.uint8)
        bgra[:, :, 3] = np.where(inside, a_mask, 0)

        surf = cairo.ImageSurface.create_for_data(memoryview(bgra), cairo.FORMAT_ARGB32, w_box, h_box)
        ctx.set_source_surface(surf, x0, y0)
        ctx.paint()


def matched_view(W: int, lon0: float, lat0: float, R: float) -> View:
    """Flat Mercator View matching the scale of an orthographic globe of radius R at (lon0, lat0)."""
    width_rad = W / max(1.0, R) / max(0.25, math.cos(math.radians(lat0)))
    width_deg = math.degrees(width_rad)
    return View.at(lon0, lat0, min(170.0, width_deg))
