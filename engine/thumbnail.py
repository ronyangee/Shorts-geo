"""High-CTR 9:16 YouTube Shorts custom thumbnail generator (`1080x1920` JPEG).

Generates a crisp, subtitle-free poster frame directly from any episode's `scene.py`:
- Uses `scene.THUMBNAIL_T` if defined, else defaults to `1.20s` (where the opening 3-in-1 hook
  banner and hero map/visual are at full scale and zero fade-in).
- Suppresses mid-sentence kinetic `SUBTITLES` so the thumbnail stays ultra-clean and readable
  even at 180px mobile shelf width.
- Supports an optional `scene.draw_thumbnail(fr, state)` hook for bespoke poster layouts.
- Applies subtle editorial print-grade contrast/saturation/sharpness boost and exports a
  YouTube Data API v3 (`thumbnails.set`) compliant `1080x1920` JPEG (`<= 50MB`, typically ~300KB).
"""
from __future__ import annotations

import os
from typing import Any

import numpy as np
from PIL import Image, ImageEnhance

from . import brand as BR
from . import render as R
from . import tiles as T


def render_thumbnail(
    scene_path: str,
    out_path: str | None = None,
    t: float | None = None,
    overlay_hook: bool = False,
    quality: int = 93,
) -> str:
    """Renders a 9:16 (`1080x1920`) high-CTR JPEG thumbnail from `scene.py` and returns its path."""
    scene_path = os.path.abspath(scene_path)
    proj_dir = os.path.dirname(scene_path)
    dest = os.path.abspath(out_path) if out_path else os.path.join(proj_dir, "thumbnail.jpg")
    os.makedirs(os.path.dirname(dest), exist_ok=True)

    scene = R.load_scene(scene_path)
    state = scene.setup() if hasattr(scene, "setup") else None
    max_lvl = getattr(scene, "MAX_LEVEL", None)
    tile_src = T.TileSource(getattr(scene, "TILE_PROVIDER", "s2"), int(max_lvl) if max_lvl is not None else 11)

    dur = float(getattr(scene, "DURATION", 35.0))
    tm = float(t) if t is not None else float(getattr(scene, "THUMBNAIL_T", min(1.20, dur * 0.15)))
    tm = max(0.0, min(dur - 0.05, tm))

    # Prefetch required tiles for the thumbnail camera view
    view = scene.camera(tm)
    need = set(tile_src.tiles_for(view, scene.W, scene.H))
    tile_src.prefetch(need)

    # Temporarily disable automatic bottom subtitles & optional custom thumbnail draw hook
    prev_manual = getattr(scene, "MANUAL_SUBTITLES", False)
    prev_draw = getattr(scene, "draw", None)
    setattr(scene, "MANUAL_SUBTITLES", True)
    if hasattr(scene, "draw_thumbnail") and callable(scene.draw_thumbnail):
        setattr(scene, "draw", scene.draw_thumbnail)
    try:
        surf = R.render_frame(scene, state, tile_src, tm, res=1.0, meme_renderer=None)
        if overlay_hook and hasattr(scene, "HOOK_LINES"):
            import cairo

            ctx = cairo.Context(surf)
            hl = getattr(scene, "HOOK_LINES", ())
            l1 = hl[0] if len(hl) > 0 else ""
            l2 = hl[1] if len(hl) > 1 else ""
            kicker = str(getattr(scene, "HOOK_KICKER", ""))
            BR.hook_banner(ctx, l1, l2, kicker=kicker, W=scene.W, y=418.0, scale=1.0, alpha=1.0, t=0.0)
    finally:
        setattr(scene, "MANUAL_SUBTITLES", prev_manual)
        if prev_draw is not None:
            setattr(scene, "draw", prev_draw)

    surf.flush()
    w, h = surf.get_width(), surf.get_height()
    buf = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape((h, surf.get_stride() // 4, 4))[:, :w, :]
    rgb = buf[:, :, [2, 1, 0]].copy()
    im = Image.fromarray(rgb, mode="RGB")

    # Subtle editorial punch so the 9:16 card pops on mobile Shorts shelves & channel grid
    im = ImageEnhance.Contrast(im).enhance(1.08)
    im = ImageEnhance.Color(im).enhance(1.10)
    im = ImageEnhance.Sharpness(im).enhance(1.18)

    im.save(dest, format="JPEG", quality=quality, subsampling=0, optimize=True)
    return dest
