"""Native Python+OpenCV 3D Orthographic Spherical Globe renderer for space-to-country Shorts intros.

Provides a true curved 3D Earth sphere directly inside PyCairo frames without requiring a headless
browser, complete with:
- EOX Sentinel-2 cloudless (2024) equirectangular mosaic (or instant offline procedural fallback)
- Directional sunlight Lambertian shading + subtle ocean specular sheen
- Soft atmospheric Fresnel limb glow on the sphere horizon
- Optional pulsing target beacon at `(target_lon, target_lat)`
"""
from __future__ import annotations

import math
from functools import lru_cache

import cairo
import cv2
import numpy as np

from .canvas import Frame, hex2rgb
from .tiles import TileSource


def _build_offline_world_texture(w: int = 1024, h: int = 512) -> np.ndarray:
    """Fast procedural deep-ocean + Natural Earth land raster when offline or in unit tests."""
    from .geo import all_borders

    img = np.zeros((h, w, 3), dtype=np.uint8)
    # Deep editorial oceanic navy gradient (darker near poles, richer teal near equator)
    lat_f = np.abs(np.linspace(-1.0, 1.0, h, dtype=np.float32))[:, None]
    r = np.clip(11.0 + (1.0 - lat_f) * 14.0, 0, 255)
    g = np.clip(28.0 + (1.0 - lat_f) * 28.0, 0, 255)
    b = np.clip(54.0 + (1.0 - lat_f) * 34.0, 0, 255)
    img[:, :, 0] = r.astype(np.uint8)
    img[:, :, 1] = g.astype(np.uint8)
    img[:, :, 2] = b.astype(np.uint8)

    try:
        from .geo import load_countries_geoms

        for geom in load_countries_geoms().values():
            for ring in geom:
                if len(ring) < 3:
                    continue
                px = np.round((ring[:, 0] + 180.0) / 360.0 * (w - 1)).astype(np.int32)
                py = np.round((90.0 - ring[:, 1]) / 180.0 * (h - 1)).astype(np.int32)
                pts = np.stack([px, py], axis=1).reshape(-1, 1, 2)
                cv2.fillPoly(img, [pts], (78, 108, 76))
    except Exception:
        # Minimal fallback continent silhouettes if helper not present
        try:
            borders = all_borders()
            for r_m in borders:
                lon = r_m[:, 0] * 360.0 - 180.0
                lat = np.degrees(np.arctan(np.sinh(math.pi * (1.0 - 2.0 * r_m[:, 1]))))
                px = np.round((lon + 180.0) / 360.0 * (w - 1)).astype(np.int32)
                py = np.round((90.0 - lat) / 180.0 * (h - 1)).astype(np.int32)
                pts = np.stack([px, py], axis=1).reshape(-1, 1, 2)
                cv2.fillPoly(img, [pts], (82, 110, 78))
        except Exception:
            pass
    return img


@lru_cache(maxsize=4)
def load_world_equirect_texture(provider: str = "s2", zoom: int = 2, allow_network: bool = True) -> np.ndarray:
    """Builds a cached RGB equirectangular world texture `(H, W, 3)` from zoom-2 WebMercator tiles."""
    w, h = 1024, 512
    if not allow_network:
        return _build_offline_world_texture(w, h)

    try:
        import os
        from PIL import Image

        src = TileSource(provider, max_level=zoom)
        n = 1 << zoom
        tiles = [(zoom, x, y) for x in range(n) for y in range(n)]
        src.prefetch(tiles)
        mosaic = np.zeros((n * 256, n * 256, 3), dtype=np.uint8)
        loaded = 0
        for z, x, y in tiles:
            p = src.path(z, x, y)
            if not (os.path.exists(p) and os.path.getsize(p) > 200):
                continue
            im = Image.open(p).convert("RGB")
            arr = np.asarray(im, dtype=np.uint8)
            if arr.shape[:2] != (256, 256):
                arr = cv2.resize(arr, (256, 256), interpolation=cv2.INTER_AREA)
            mosaic[y * 256 : (y + 1) * 256, x * 256 : (x + 1) * 256] = arr
            loaded += 1
        if loaded < (n * n) // 2:
            return _build_offline_world_texture(w, h)

        # Reproject WebMercator mosaic -> equirectangular (lon in [-180..180], lat in [90..-90])
        mh, mw = mosaic.shape[:2]
        lon = np.linspace(-180.0, 180.0, w, dtype=np.float32)
        lat = np.linspace(85.0, -85.0, h, dtype=np.float32)
        mx = ((lon + 180.0) / 360.0) * (mw - 1)
        lat_rad = np.radians(lat)
        my = ((1.0 - np.log(np.tan(lat_rad) + 1.0 / np.cos(lat_rad)) / math.pi) * 0.5) * (mh - 1)
        map_x, map_y = np.meshgrid(mx, my)
        equi = cv2.remap(
            mosaic,
            map_x.astype(np.float32),
            map_y.astype(np.float32),
            interpolation=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_WRAP,
        )
        return equi
    except Exception:
        return _build_offline_world_texture(w, h)


def project_ortho(
    lon: float,
    lat: float,
    center_lon: float,
    center_lat: float,
    cx: float,
    cy: float,
    radius_px: float,
) -> tuple[float, float, bool]:
    """Orthographic 3D projection of `(lon, lat)` onto sphere screen coords + hemisphere visibility flag."""
    lam = math.radians(lon - center_lon)
    phi = math.radians(lat)
    phi0 = math.radians(center_lat)
    cos_c = math.sin(phi0) * math.sin(phi) + math.cos(phi0) * math.cos(phi) * math.cos(lam)
    x = math.cos(phi) * math.sin(lam)
    y = math.cos(phi0) * math.sin(phi) - math.sin(phi0) * math.cos(phi) * math.cos(lam)
    return cx + x * radius_px, cy - y * radius_px, cos_c >= 0.0


def render_globe_rgba(
    center_lon: float,
    center_lat: float,
    radius_px: int = 360,
    provider: str = "s2",
    allow_network: bool = True,
    sun_dir: tuple[float, float, float] = (-0.45, -0.35, 0.82),
    rim_hex: str = "#5AB8FF",
) -> np.ndarray:
    """Renders a shaded 3D orthographic Earth sphere into an RGBA uint8 image `(2R+40, 2R+40, 4)`."""
    R = max(24, int(radius_px))
    pad = 24
    size = 2 * R + 2 * pad
    tex = load_world_equirect_texture(provider=provider, allow_network=allow_network)
    th, tw = tex.shape[:2]

    coords = np.linspace(-1.0 - pad / R, 1.0 + pad / R, size, dtype=np.float32)
    gx, gy = np.meshgrid(coords, coords)
    rho2 = gx * gx + gy * gy
    inside = rho2 <= 1.0

    nz = np.zeros_like(gx)
    nz[inside] = np.sqrt(np.maximum(0.0, 1.0 - rho2[inside]))
    nx = gx
    ny = -gy  # North up

    phi0 = math.radians(center_lat)
    lam0 = math.radians(center_lon)
    sin_p0, cos_p0 = math.sin(phi0), math.cos(phi0)

    # Inverse orthographic projection on visible disk
    sin_phi = np.clip(ny * cos_p0 + nz * sin_p0, -1.0, 1.0)
    phi = np.arcsin(sin_phi)
    lam = lam0 + np.arctan2(nx, nz * cos_p0 - ny * sin_p0)

    lon_deg = ((np.degrees(lam) + 180.0) % 360.0) - 180.0
    lat_deg = np.degrees(phi)

    map_x = ((lon_deg + 180.0) / 360.0 * (tw - 1)).astype(np.float32)
    map_y = ((90.0 - lat_deg) / 180.0 * (th - 1)).astype(np.float32)

    sampled = cv2.remap(
        tex,
        map_x,
        map_y,
        interpolation=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_WRAP,
    ).astype(np.float32)

    # Directional Lambertian sunlight + gentle ambient fill + atmospheric Fresnel rim
    sx, sy, sz = sun_dir
    slen = math.sqrt(sx * sx + sy * sy + sz * sz) or 1.0
    sx, sy, sz = sx / slen, sy / slen, sz / slen
    ndotl = np.clip(nx * sx + (-ny) * sy + nz * sz, 0.0, 1.0)
    shade = 0.28 + 0.78 * ndotl

    # Fresnel limb glow near sphere edge
    fresnel = np.power(np.clip(1.0 - nz, 0.0, 1.0), 3.2) * inside
    rr, rg, rb = hex2rgb(rim_hex)
    rim_rgb = np.array([rr * 255.0, rg * 255.0, rb * 255.0], dtype=np.float32)

    lit = sampled * shade[:, :, None] + rim_rgb[None, None, :] * (fresnel[:, :, None] * 0.52)

    out = np.zeros((size, size, 4), dtype=np.uint8)
    # Anti-aliased outer limb edge
    rho = np.sqrt(rho2)
    aa_alpha = np.clip((1.0 - rho) * (R * 0.45), 0.0, 1.0)
    # Subtle outer atmosphere halo outside radius
    halo = np.exp(-np.maximum(0.0, rho - 0.985) * 26.0) * (rho > 0.98) * 0.48

    rgb_final = np.where(inside[:, :, None], lit, rim_rgb[None, None, :])
    alpha_final = np.clip(np.maximum(aa_alpha, halo), 0.0, 1.0)

    out[:, :, :3] = np.clip(rgb_final, 0, 255).astype(np.uint8)
    out[:, :, 3] = np.clip(alpha_final * 255.0, 0, 255).astype(np.uint8)
    return out


def draw_globe_3d(
    fr: Frame,
    center_lon: float,
    center_lat: float,
    radius_px: float = 410.0,
    cx: float | None = None,
    cy: float | None = None,
    alpha: float = 1.0,
    bg_hex: str | None = "#060D1A",
    provider: str = "s2",
    allow_network: bool = True,
    target_ll: tuple[float, float] | None = None,
    target_hex: str = "#FFE052",
) -> None:
    """Composites a true 3D orthographic Earth globe onto `Frame` with optional target pulse pin."""
    if alpha <= 0.01:
        return
    c = fr.ctx
    gx = fr.W * 0.5 if cx is None else float(cx)
    gy = fr.H * 0.47 if cy is None else float(cy)

    c.save()
    if bg_hex:
        br, bg, bb = hex2rgb(bg_hex)
        c.set_source_rgba(br, bg, bb, alpha)
        c.rectangle(0, 0, fr.W, fr.H)
        c.fill()

    # Render at practical internal radius then scale smoothly for fast crisp frames
    render_r = min(340, max(96, int(round(radius_px * min(1.0, fr.res)))))
    rgba = render_globe_rgba(
        center_lon=center_lon,
        center_lat=center_lat,
        radius_px=render_r,
        provider=provider,
        allow_network=allow_network,
    )
    h, w = rgba.shape[:2]
    bgra = np.empty((h, w, 4), dtype=np.uint8)
    a = rgba[:, :, 3].astype(np.uint16)
    bgra[:, :, 0] = (rgba[:, :, 2].astype(np.uint16) * a // 255).astype(np.uint8)
    bgra[:, :, 1] = (rgba[:, :, 1].astype(np.uint16) * a // 255).astype(np.uint8)
    bgra[:, :, 2] = (rgba[:, :, 0].astype(np.uint16) * a // 255).astype(np.uint8)
    bgra[:, :, 3] = rgba[:, :, 3]
    surf = cairo.ImageSurface.create_for_data(memoryview(bgra), cairo.FORMAT_ARGB32, w, h)

    scale = float(radius_px) / float(render_r)
    c.save()
    c.translate(gx - (w * scale) * 0.5, gy - (h * scale) * 0.5)
    c.scale(scale, scale)
    c.set_source_surface(surf, 0, 0)
    c.paint_with_alpha(alpha)
    c.restore()

    if target_ll is not None:
        px, py, visible = project_ortho(
            target_ll[0], target_ll[1], center_lon, center_lat, gx, gy, float(radius_px)
        )
        if visible:
            tr, tg, tb = hex2rgb(target_hex)
            pulse = (fr.t * 2.2) % 1.0
            c.arc(px, py, 10.0 + pulse * 30.0, 0, 2 * math.pi)
            c.set_source_rgba(tr, tg, tb, (1.0 - pulse) * 0.72 * alpha)
            c.set_line_width(3.5)
            c.stroke()
            c.arc(px, py, 9.0, 0, 2 * math.pi)
            c.set_source_rgba(tr, tg, tb, 0.95 * alpha)
            c.fill()
    c.restore()
