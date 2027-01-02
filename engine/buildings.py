"""Shared 2.8D real-building cutout renderer with depth-map mesh parallax & construction-morph animations.

Design rules (Atlas Shorts Visual Language):
- ZERO neon rim-glow, ZERO glowing gradient launch pads, ZERO sparkle beacons around buildings.
- Real photographic cutouts rise directly from map terrain with matte contact shadow, subtle oblique
  cast shadow, and gentle atmospheric ground haze along the lower 12% base.
- Buildings are anchored to real geographic coordinates `(lon, lat)` + optional `(dx, dy)` pixel offset
  and projected through the active 2.5D homography (`project_25d`), so they move naturally with camera drift.
- Includes 5 distinct single-building rise styles (`ground_rise`, `popup_unfold`, `blueprint_reveal`,
  `spring_drop`, `construction_morph`) and live camera-bearing-driven 2.5D depth-map mesh parallax.
"""
from __future__ import annotations

import math
import os
from dataclasses import dataclass
from functools import lru_cache

import cairo
import cv2
import numpy as np
from PIL import Image

from . import brand as BR
from . import ease as E
from .canvas import Frame, hex2rgb, project_25d
from .typography import fit_font_size, paint_text

RISE_STYLES = (
    "ground_rise",
    "popup_unfold",
    "blueprint_reveal",
    "spring_drop",
    "construction_morph",
)


@dataclass
class BuildingSpec:
    """Declarative specification for a real photo-cutout building anchored on the map."""

    src: str
    lon: float
    lat: float
    t_start: float = 0.0
    rise_dur: float = 0.70
    height_px: float = 260.0
    dx: float = 0.0
    dy: float = 0.0
    style: str = "construction_morph"
    title: str = ""
    subtitle: str = ""
    accent: str = "#E2C275"
    plaque_side: str = "auto"  # "auto" | "left" | "right" | "top" | "bottom" | "none"
    t_end: float | None = None
    parallax_strength: float = 1.0


def _rgba_to_cairo(rgba: np.ndarray) -> cairo.ImageSurface:
    """Converts uint8 RGBA array (H, W, 4) into an owned premultiplied PyCairo ARGB32 surface."""
    from .surfaces import rgba_to_cairo_surface

    return rgba_to_cairo_surface(rgba)


@lru_cache(maxsize=64)
def load_building_rgba(path: str, max_height: int = 560) -> np.ndarray:
    """Loads a transparent PNG building cutout, trims empty alpha margins, and caps resolution."""
    im = Image.open(path).convert("RGBA")
    arr = np.asarray(im, dtype=np.uint8)
    ys, xs = np.where(arr[:, :, 3] > 16)
    if len(xs) > 0 and len(ys) > 0:
        arr = arr[int(ys.min()) : int(ys.max()) + 1, int(xs.min()) : int(xs.max()) + 1]
    h, w = arr.shape[:2]
    if h > max_height and h > 0:
        scale = max_height / float(h)
        nw = max(2, int(round(w * scale)))
        arr = cv2.resize(arr, (nw, max_height), interpolation=cv2.INTER_AREA)
    return arr


@lru_cache(maxsize=64)
def compute_depth_map(path: str, max_height: int = 560) -> np.ndarray:
    """Computes a smooth normalized `[0..1]` architectural depth map for 2.5D parallax.

    Checks for an optional sidecar `<stem>.depth.png` (e.g. from Depth-Anything / MiDaS ONNX);
    otherwise synthesizes a clean architectural facade depth field combining:
    - vertical elevation perspective (0.0 at ground base -> 1.0 at spire/roofline)
    - horizontal silhouette convexity (center ridge slightly closer than outer edges)
    - low-pass facade luminance & Sobel structural relief.
    """
    rgba = load_building_rgba(path, max_height=max_height)
    h, w = rgba.shape[:2]

    stem = os.path.splitext(path)[0]
    sidecar_depth = stem + ".depth.png"
    if os.path.exists(sidecar_depth):
        d_im = Image.open(sidecar_depth).convert("L").resize((w, h), Image.Resampling.BILINEAR)
        depth = np.asarray(d_im, dtype=np.float32) / 255.0
        return np.clip(depth, 0.0, 1.0)

    alpha = (rgba[:, :, 3].astype(np.float32) / 255.0)
    mask = (alpha > 0.1).astype(np.uint8)

    # 1) Vertical height gradient (base grounded at 0.0 so bottom edge never detaches from map!)
    y_grad = np.linspace(1.0, 0.0, h, dtype=np.float32)[:, None]
    y_grad = np.broadcast_to(y_grad, (h, w)).copy()

    # 2) Distance-transform silhouette convexity (gives towers & domes natural cylindrical volume)
    dist = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
    dmax = float(dist.max())
    ridge = (dist / dmax) if dmax > 1e-5 else np.zeros((h, w), dtype=np.float32)

    # 3) Facade shading + structural Sobel relief
    gray = cv2.cvtColor(rgba[:, :, :3], cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.0
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    edge_relief = np.clip(np.hypot(gx, gy) * 0.8, 0.0, 1.0)
    smooth_luma = cv2.GaussianBlur(gray, (0, 0), sigmaX=max(2.0, w * 0.03))

    depth = (0.58 * y_grad + 0.24 * ridge + 0.12 * smooth_luma + 0.06 * edge_relief) * alpha
    # Pin lowest 5% rows smoothly to 0.0 so ground base remains strictly anchored
    pin_rows = max(2, int(h * 0.08))
    pin_ramp = np.linspace(1.0, 0.0, pin_rows, dtype=np.float32)[:, None]
    depth[h - pin_rows :, :] *= pin_ramp
    depth = cv2.GaussianBlur(depth, (0, 0), sigmaX=max(1.5, w * 0.015))
    return np.clip(depth, 0.0, 1.0)


@lru_cache(maxsize=64)
def build_blueprint_rgba(path: str, max_height: int = 560) -> np.ndarray:
    """Generates a clean architectural wireframe/blueprint RGBA overlay (zero neon bloom)."""
    rgba = load_building_rgba(path, max_height=max_height)
    h, w = rgba.shape[:2]
    alpha = rgba[:, :, 3]
    gray = cv2.cvtColor(rgba[:, :, :3], cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(gray, 55, 145)
    # Dilate slightly so architectural lines read crisply at 9:16 mobile resolution
    edges = cv2.dilate(edges, np.ones((2, 2), np.uint8), iterations=1)

    # Silhouette outline from alpha mask
    mask_u8 = (alpha > 32).astype(np.uint8) * 255
    outline = cv2.morphologyEx(mask_u8, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))

    # Subtle architectural floor-plan horizontal tick grid inside silhouette
    grid = np.zeros((h, w), dtype=np.uint8)
    step_y = max(12, h // 14)
    step_x = max(14, w // 10)
    grid[::step_y, :] = 95
    grid[:, ::step_x] = np.maximum(grid[:, ::step_x], 65)
    grid = np.where(alpha > 32, grid, 0)

    out = np.zeros((h, w, 4), dtype=np.uint8)
    # Translucent drafting slate base inside silhouette
    inside = alpha > 32
    out[inside, 0] = 28
    out[inside, 1] = 52
    out[inside, 2] = 84
    out[inside, 3] = np.minimum(alpha[inside], 155)

    # Drafting grid lines (muted cyan-slate)
    gmask = grid > 0
    out[gmask, 0] = 110
    out[gmask, 1] = 175
    out[gmask, 2] = 220
    out[gmask, 3] = np.maximum(out[gmask, 3], 150)

    # Crisp ivory-cyan architectural edges & outline
    line_mask = (edges > 0) | (outline > 0)
    out[line_mask, 0] = 226
    out[line_mask, 1] = 242
    out[line_mask, 2] = 255
    out[line_mask, 3] = 245
    return out


def warp_depth_parallax(
    rgba: np.ndarray,
    depth: np.ndarray,
    shift_x: float,
    shift_y: float = 0.0,
) -> np.ndarray:
    """Applies smooth 2.5D depth-map mesh parallax via `cv2.remap` (base pinned, top shifts)."""
    if abs(shift_x) < 0.25 and abs(shift_y) < 0.25:
        return rgba
    h, w = rgba.shape[:2]
    # Add small horizontal padding if needed so tall spires never clip at left/right frame edge
    pad_x = int(math.ceil(abs(shift_x))) + 2
    pad_y = int(math.ceil(abs(shift_y))) + 2
    src_pad = cv2.copyMakeBorder(rgba, pad_y, pad_y, pad_x, pad_x, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    dep_pad = cv2.copyMakeBorder(depth, pad_y, pad_y, pad_x, pad_x, cv2.BORDER_CONSTANT, value=0.0)
    ph, pw = src_pad.shape[:2]
    gx, gy = np.meshgrid(np.arange(pw, dtype=np.float32), np.arange(ph, dtype=np.float32))
    map_x = gx - dep_pad * float(shift_x)
    map_y = gy - dep_pad * float(shift_y)
    warped = cv2.remap(
        src_pad,
        map_x,
        map_y,
        interpolation=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(0, 0, 0, 0),
    )
    return warped[pad_y : pad_y + h, pad_x : pad_x + w]


def apply_ground_haze(
    rgba: np.ndarray,
    haze_rgb: tuple[int, int, int] = (206, 214, 224),
    fraction: float = 0.12,
    strength: float = 0.24,
) -> np.ndarray:
    """Blends subtle atmospheric ground mist across the bottom 12% of a cutout so it sits naturally on terrain."""
    if strength <= 0.005 or fraction <= 0.005:
        return rgba
    out = rgba.copy()
    h = out.shape[0]
    band = max(4, int(round(h * fraction)))
    ramp = (np.linspace(0.0, 1.0, band, dtype=np.float32) ** 1.6)[:, None, None] * float(strength)
    base = out[h - band :, :, :3].astype(np.float32)
    haze = np.array(haze_rgb, dtype=np.float32)[None, None, :]
    out[h - band :, :, :3] = np.clip(base * (1.0 - ramp) + haze * ramp, 0, 255).astype(np.uint8)
    return out


@lru_cache(maxsize=192)
def _cached_building_surface(
    abs_path: str,
    q_sx: float,
    q_sy: float,
    ground_haze: bool,
) -> cairo.ImageSurface:
    """Caches warped + ground-hazed PyCairo building surfaces by 0.25px quantized parallax shift."""
    rgba = load_building_rgba(abs_path)
    depth = compute_depth_map(abs_path)
    warped = warp_depth_parallax(rgba, depth, q_sx, q_sy)
    if ground_haze:
        warped = apply_ground_haze(warped)
    return _rgba_to_cairo(warped)


@lru_cache(maxsize=128)
def _cached_blueprint_surface(
    abs_path: str,
    q_sx: float,
    q_sy: float,
) -> cairo.ImageSurface:
    """Caches warped wireframe blueprint PyCairo surfaces during rise animations."""
    bp = build_blueprint_rgba(abs_path)
    depth = compute_depth_map(abs_path)
    return _rgba_to_cairo(warp_depth_parallax(bp, depth, q_sx, q_sy))


def resolve_anchor(
    fr: Frame,
    spec: BuildingSpec,
    H_mat: np.ndarray | None = None,
) -> tuple[float, float]:
    """Resolves a building's ground baseline `(bx, by)` from geographic `(lon, lat)` + `project_25d` + `(dx, dy)`."""
    sx, sy = fr.ll_to_screen(spec.lon, spec.lat)
    if H_mat is not None:
        sx, sy = project_25d(sx, sy, H_mat)
    return sx + float(spec.dx), sy + float(spec.dy)


def _draw_ground_shadows(
    ctx: cairo.Context,
    bx: float,
    by: float,
    draw_w: float,
    draw_h: float,
    alpha: float,
    bearing_deg: float = 0.0,
) -> None:
    """Draws matte architectural contact shadow + soft oblique ground cast shadow (zero glow/neon)."""
    if alpha <= 0.01:
        return
    ctx.save()
    # 1) Oblique cast ground shadow angled gently to the right-back
    skew = 0.42 + math.sin(math.radians(bearing_deg)) * 0.14
    ctx.save()
    ctx.translate(bx + draw_w * 0.14, by + 2.0)
    ctx.scale(1.05, 0.24)
    ctx.transform(cairo.Matrix(1.0, 0.0, skew, 1.0, 0.0, 0.0))
    rad = max(14.0, draw_w * 0.52)
    pat = cairo.RadialGradient(0, 0, rad * 0.12, 0, 0, rad)
    pat.add_color_stop_rgba(0.0, 0.02, 0.04, 0.08, 0.42 * alpha)
    pat.add_color_stop_rgba(0.65, 0.02, 0.04, 0.08, 0.16 * alpha)
    pat.add_color_stop_rgba(1.0, 0.02, 0.04, 0.08, 0.0)
    ctx.set_source(pat)
    ctx.arc(0, 0, rad, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()

    # 2) Tight matte contact ambient-occlusion shadow directly beneath foundation
    ctx.save()
    ctx.translate(bx, by + 2.0)
    ctx.scale(1.0, 0.18)
    cw = max(12.0, draw_w * 0.46)
    cpat = cairo.RadialGradient(0, 0, cw * 0.1, 0, 0, cw)
    cpat.add_color_stop_rgba(0.0, 0.01, 0.02, 0.04, 0.62 * alpha)
    cpat.add_color_stop_rgba(0.70, 0.01, 0.02, 0.04, 0.22 * alpha)
    cpat.add_color_stop_rgba(1.0, 0.01, 0.02, 0.04, 0.0)
    ctx.set_source(cpat)
    ctx.arc(0, 0, cw, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()
    ctx.restore()


def draw_plaque(
    ctx: cairo.Context,
    x: float,
    y: float,
    title: str,
    subtitle: str = "",
    accent: str = "#E2C275",
    alpha: float = 1.0,
    max_w: float = 340.0,
    W: int = 1080,
) -> tuple[float, float, float, float]:
    """Draws a crisp, matte architectural museum plaque clamped strictly inside the 9:16 Safe Zone."""
    if alpha <= 0.01 or not title:
        return (x, y, 0.0, 0.0)

    inner_w = max_w - 34.0
    t_sz = fit_font_size(title, "gmarket_bold", inner_w, start_size=26, min_size=17)
    s_sz = fit_font_size(subtitle, "gmarket_med", inner_w, start_size=19, min_size=14) if subtitle else 0

    from .typography import measure_text_width

    tw = measure_text_width(title, "gmarket_bold", t_sz)
    sw = measure_text_width(subtitle, "gmarket_med", s_sz) if subtitle else 0.0
    box_w = min(max_w, max(tw, sw) + 38.0)
    box_h = 68.0 if subtitle else 42.0

    # Clamp plaque horizontally inside Safe Zone [SAFE_LEFT .. SAFE_RIGHT]
    x0 = max(float(BR.SAFE_LEFT), min(float(BR.SAFE_RIGHT) - box_w, x - box_w * 0.5))
    y0 = max(float(BR.SAFE_TOP), min(float(BR.SAFE_BOTTOM) - box_h, y - box_h * 0.5))
    r = 10.0

    ctx.save()
    # Soft matte drop shadow
    ctx.new_sub_path()
    ctx.arc(x0 + box_w - r, y0 + 5 + r, r, -math.pi / 2, 0)
    ctx.arc(x0 + box_w - r, y0 + 5 + box_h - r, r, 0, math.pi / 2)
    ctx.arc(x0 + r, y0 + 5 + box_h - r, r, math.pi / 2, math.pi)
    ctx.arc(x0 + r, y0 + 5 + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()
    ctx.set_source_rgba(0.02, 0.04, 0.08, 0.42 * alpha)
    ctx.fill()

    # Matte museum dark-slate body
    ctx.new_sub_path()
    ctx.arc(x0 + box_w - r, y0 + r, r, -math.pi / 2, 0)
    ctx.arc(x0 + box_w - r, y0 + box_h - r, r, 0, math.pi / 2)
    ctx.arc(x0 + r, y0 + box_h - r, r, math.pi / 2, math.pi)
    ctx.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()
    ctx.set_source_rgba(0.06, 0.09, 0.14, 0.90 * alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.14 * alpha)
    ctx.set_line_width(1.6)
    ctx.stroke()

    # Left vertical architectural brass/gold accent bar
    ar, ag, ab = hex2rgb(accent)
    ctx.set_source_rgba(ar, ag, ab, 0.95 * alpha)
    ctx.rectangle(x0 + 8.0, y0 + 9.0, 5.0, box_h - 18.0)
    ctx.fill()

    tx = x0 + 22.0
    if subtitle:
        paint_text(
            ctx, title, tx, y0 + 23.0, anchor="left", alpha=alpha,
            family="gmarket_bold", size=t_sz, fill=(248, 246, 240, 255),
            stroke_width=0, shadow_alpha=0,
        )
        paint_text(
            ctx, subtitle, tx, y0 + 49.0, anchor="left", alpha=0.88 * alpha,
            family="gmarket_med", size=s_sz, fill=(214, 224, 236, 255),
            stroke_width=0, shadow_alpha=0,
        )
    else:
        paint_text(
            ctx, title, tx, y0 + box_h * 0.5, anchor="left", alpha=alpha,
            family="gmarket_bold", size=t_sz, fill=(248, 246, 240, 255),
            stroke_width=0, shadow_alpha=0,
        )
    ctx.restore()
    return (x0, y0, box_w, box_h)


def draw_building(
    fr: Frame,
    spec: BuildingSpec,
    H_mat: np.ndarray | None = None,
    alpha: float = 1.0,
    plaque_alpha: float | None = None,
    ground_haze: bool = True,
) -> tuple[float, float, float, float]:
    """Renders a single real cutout building with 2.5D depth parallax & chosen rise style (zero neon glow).

    Returns `(bx, by, draw_w, draw_h)` in logical screen pixels.
    """
    t = fr.t
    if t < spec.t_start or alpha <= 0.01:
        return (0.0, 0.0, 0.0, 0.0)
    if spec.t_end is not None and t > spec.t_end:
        return (0.0, 0.0, 0.0, 0.0)
    if not os.path.exists(spec.src):
        return (0.0, 0.0, 0.0, 0.0)

    p = E.clamp((t - spec.t_start) / max(0.05, spec.rise_dur))
    fade_out = 1.0
    if spec.t_end is not None and (spec.t_end - t) < 0.28:
        fade_out = E.clamp((spec.t_end - t) / 0.28)
    eff_a = float(alpha) * fade_out

    bx, by = resolve_anchor(fr, spec, H_mat=H_mat)
    rgba = load_building_rgba(spec.src)
    ih, iw = rgba.shape[:2]
    scale = float(spec.height_px) / max(1.0, float(ih))
    draw_w = iw * scale
    draw_h = ih * scale

    # Live 2.5D depth-map parallax driven by camera bearing + horizontal perspective offset from center
    bearing = float(getattr(fr.view, "bearing", 0.0))
    pitch = float(getattr(fr.view, "pitch", 0.0))
    norm_x = (bx - fr.W * 0.5) / max(1.0, fr.W * 0.5)
    shift_x = (math.sin(math.radians(bearing)) * 12.0 + norm_x * 6.5) * float(spec.parallax_strength)
    shift_y = -math.sin(math.radians(max(0.0, pitch))) * 4.5 * float(spec.parallax_strength)
    # Quantize source displacement to 0.25px steps so stationary/slow-drift frames hit the surface cache!
    q_sx = round(float(np.clip(shift_x / max(0.15, scale), -18.0, 18.0)) * 4.0) / 4.0
    q_sy = round(float(np.clip(shift_y / max(0.15, scale), -10.0, 10.0)) * 4.0) / 4.0
    abs_src = os.path.abspath(spec.src)

    style = spec.style if spec.style in RISE_STYLES else "construction_morph"
    ctx = fr.ctx

    _draw_ground_shadows(ctx, bx, by, draw_w, draw_h, eff_a * min(1.0, p * 1.4), bearing_deg=bearing)

    ctx.save()
    if style == "ground_rise":
        u = E.out_cubic(p)
        # Clip strictly above ground baseline so building rises out of terrain
        ctx.rectangle(bx - draw_w * 0.8, by - draw_h * 1.35, draw_w * 1.6, draw_h * 1.35 + 2.0)
        ctx.clip()
        surf = _cached_building_surface(abs_src, q_sx, q_sy, bool(ground_haze))
        ctx.translate(bx - draw_w * 0.5, by - draw_h * u)
        ctx.scale(scale, scale)
        ctx.set_source_surface(surf, 0, 0)
        ctx.paint_with_alpha(eff_a * min(1.0, p * 2.5))

    elif style == "popup_unfold":
        u = E.out_back(p, s=1.15)
        sy_sc = max(0.02, min(1.06, u))
        sx_sc = 1.0 + (1.0 - min(1.0, p)) * 0.08
        surf = _cached_building_surface(abs_src, q_sx, q_sy, bool(ground_haze))
        ctx.translate(bx, by)
        ctx.scale(sx_sc, sy_sc)
        ctx.translate(-draw_w * 0.5, -draw_h)
        ctx.scale(scale, scale)
        ctx.set_source_surface(surf, 0, 0)
        ctx.paint_with_alpha(eff_a * min(1.0, p * 3.0))

    elif style == "spring_drop":
        u = E.out_cubic(p)
        drop_y = (1.0 - u) * -140.0
        # Subtle ground impact squash on landing
        bounce = math.sin(max(0.0, (p - 0.72) / 0.28) * math.pi) * 0.06 if p > 0.72 else 0.0
        sx_sc = 1.0 + bounce
        sy_sc = 1.0 - bounce
        surf = _cached_building_surface(abs_src, q_sx, q_sy, bool(ground_haze))
        ctx.translate(bx, by + drop_y)
        ctx.scale(sx_sc, sy_sc)
        ctx.translate(-draw_w * 0.5, -draw_h)
        ctx.scale(scale, scale)
        ctx.set_source_surface(surf, 0, 0)
        ctx.paint_with_alpha(eff_a * min(1.0, p * 2.8))

    elif style == "blueprint_reveal":
        bp_u = E.out_cubic(E.clamp(p / 0.55))
        photo_u = E.out_cubic(E.clamp((p - 0.32) / 0.68))

        # 1) Architectural blueprint sweeps upward from ground
        bp_alpha = eff_a * (1.0 - photo_u * 0.92)
        if bp_alpha > 0.01:
            ctx.save()
            ctx.rectangle(bx - draw_w * 0.8, by - draw_h * bp_u, draw_w * 1.6, draw_h * bp_u + 2.0)
            ctx.clip()
            bp_surf = _cached_blueprint_surface(abs_src, q_sx, q_sy)
            ctx.translate(bx - draw_w * 0.5, by - draw_h)
            ctx.scale(scale, scale)
            ctx.set_source_surface(bp_surf, 0, 0)
            ctx.paint_with_alpha(bp_alpha)
            ctx.restore()

        # 2) Real texture wipes up cleanly behind blueprint scanline
        if photo_u > 0.01:
            ctx.save()
            ctx.rectangle(bx - draw_w * 0.8, by - draw_h * photo_u, draw_w * 1.6, draw_h * photo_u + 2.0)
            ctx.clip()
            surf = _cached_building_surface(abs_src, q_sx, q_sy, bool(ground_haze))
            ctx.translate(bx - draw_w * 0.5, by - draw_h)
            ctx.scale(scale, scale)
            ctx.set_source_surface(surf, 0, 0)
            ctx.paint_with_alpha(eff_a)
            ctx.restore()

    else:
        # "construction_morph": wireframe blueprint erects vertically, then seamlessly cross-morphs to real photo
        erect_u = E.out_cubic(E.clamp(p / 0.52))
        morph_u = E.in_out_cubic(E.clamp((p - 0.38) / 0.62))

        if morph_u < 0.99:
            ctx.save()
            ctx.rectangle(bx - draw_w * 0.8, by - draw_h * erect_u, draw_w * 1.6, draw_h * erect_u + 2.0)
            ctx.clip()
            bp_surf = _cached_blueprint_surface(abs_src, q_sx, q_sy)
            ctx.translate(bx - draw_w * 0.5, by - draw_h)
            ctx.scale(scale, scale)
            ctx.set_source_surface(bp_surf, 0, 0)
            ctx.paint_with_alpha(eff_a * (1.0 - morph_u))
            ctx.restore()

        if morph_u > 0.01:
            ctx.save()
            ctx.rectangle(bx - draw_w * 0.8, by - draw_h * max(erect_u, morph_u), draw_w * 1.6, draw_h + 4.0)
            ctx.clip()
            surf = _cached_building_surface(abs_src, q_sx, q_sy, bool(ground_haze))
            ctx.translate(bx - draw_w * 0.5, by - draw_h)
            ctx.scale(scale, scale)
            ctx.set_source_surface(surf, 0, 0)
            ctx.paint_with_alpha(eff_a * morph_u)
            ctx.restore()

    ctx.restore()

    # Optional matte architectural plaque
    pa = eff_a * E.prog(t, spec.t_start + 0.12, spec.t_start + 0.42) if plaque_alpha is None else float(plaque_alpha)
    if spec.title and spec.plaque_side != "none" and pa > 0.02:
        side = spec.plaque_side
        if side == "auto":
            side = "bottom" if by < fr.H * 0.62 else "top"
        if side == "top":
            px, py = bx, by - draw_h - 46.0
        elif side == "left":
            px, py = bx - draw_w * 0.5 - 110.0, by - draw_h * 0.5
        elif side == "right":
            px, py = bx + draw_w * 0.5 + 110.0, by - draw_h * 0.5
        else:
            px, py = bx, by + 44.0
        draw_plaque(ctx, px, py, spec.title, spec.subtitle, accent=spec.accent, alpha=pa, W=fr.W)

    return (bx, by, draw_w, draw_h)


def draw_building_group(
    fr: Frame,
    specs: list[BuildingSpec],
    H_mat: np.ndarray | None = None,
    alpha: float = 1.0,
    auto_dim_prev_plaque: bool = True,
) -> list[tuple[float, float, float, float]]:
    """Draws multiple geographically anchored buildings sorted back-to-front by screen Y.

    When `auto_dim_prev_plaque=True`, only the most recently introduced building keeps its plaque
    at full opacity while earlier plaques fade out cleanly (guaranteeing <=1–2 simultaneous text cards).
    """
    active = [
        (i, s, resolve_anchor(fr, s, H_mat=H_mat))
        for i, s in enumerate(specs)
        if fr.t >= s.t_start and (s.t_end is None or fr.t <= s.t_end)
    ]
    if not active:
        return []

    latest_idx = max(active, key=lambda item: (item[1].t_start, item[0]))[0]
    # Painter's algorithm: smaller screen Y (farther north/background) draws first
    active.sort(key=lambda item: item[2][1])

    boxes: list[tuple[float, float, float, float]] = []
    for idx, spec, _anchor in active:
        if auto_dim_prev_plaque and idx != latest_idx:
            pa = 0.0
        else:
            pa = alpha * E.prog(fr.t, spec.t_start + 0.12, spec.t_start + 0.42)
        boxes.append(draw_building(fr, spec, H_mat=H_mat, alpha=alpha, plaque_alpha=pa))
    return boxes
