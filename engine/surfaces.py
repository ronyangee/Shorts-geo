"""Fast single-allocation NumPy / Pillow -> owned PyCairo surface converters.

Eliminates the previous 4x-duplicated double-allocation pattern
(`create_for_data` temp surface + `owned` surface + full-frame `Context.paint()`)
by writing premultiplied BGRA / BGRX bytes directly into the owned Cairo surface
buffer (respecting `surf.get_stride()`).
"""
from __future__ import annotations

import cairo
import numpy as np
from PIL import Image


def rgba_to_cairo_surface(rgba: np.ndarray) -> cairo.ImageSurface:
    """Converts a uint8 `(H, W, 4)` straight-RGBA array into an owned premultiplied `FORMAT_ARGB32` surface."""
    h, w = int(rgba.shape[0]), int(rgba.shape[1])
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    dst = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape((h, surf.get_stride() // 4, 4))[:, :w, :]
    alpha = rgba[:, :, 3]
    if bool((alpha == 255).all()):
        dst[:, :, 0] = rgba[:, :, 2]
        dst[:, :, 1] = rgba[:, :, 1]
        dst[:, :, 2] = rgba[:, :, 0]
        dst[:, :, 3] = 255
    else:
        a16 = alpha.astype(np.uint16)
        dst[:, :, 0] = ((rgba[:, :, 2].astype(np.uint16) * a16 + 127) // 255).astype(np.uint8)
        dst[:, :, 1] = ((rgba[:, :, 1].astype(np.uint16) * a16 + 127) // 255).astype(np.uint8)
        dst[:, :, 2] = ((rgba[:, :, 0].astype(np.uint16) * a16 + 127) // 255).astype(np.uint8)
        dst[:, :, 3] = alpha
    surf.mark_dirty()
    return surf


def rgb_to_cairo_surface(rgb: np.ndarray) -> cairo.ImageSurface:
    """Converts a uint8 `(H, W, 3)` RGB array into an owned `FORMAT_RGB24` surface in a single pass."""
    h, w = int(rgb.shape[0]), int(rgb.shape[1])
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
    dst = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape((h, surf.get_stride() // 4, 4))[:, :w, :]
    dst[:, :, 0] = rgb[:, :, 2]
    dst[:, :, 1] = rgb[:, :, 1]
    dst[:, :, 2] = rgb[:, :, 0]
    dst[:, :, 3] = 255
    surf.mark_dirty()
    return surf


def bgra_bytes_to_cairo_surface(
    raw_bgra: np.ndarray,
    w: int,
    h: int,
    premultiply: bool = True,
) -> cairo.ImageSurface:
    """Converts a flat or `(H, W, 4)` straight-BGRA uint8 buffer (e.g. from FFmpeg `-pix_fmt bgra`)
    into an owned premultiplied `FORMAT_ARGB32` surface."""
    src = raw_bgra.reshape((h, w, 4))
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    dst = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape((h, surf.get_stride() // 4, 4))[:, :w, :]
    alpha = src[:, :, 3]
    if not premultiply or bool((alpha == 255).all()):
        dst[:, :, :] = src
    else:
        a16 = alpha.astype(np.uint16)
        dst[:, :, 0] = ((src[:, :, 0].astype(np.uint16) * a16 + 127) // 255).astype(np.uint8)
        dst[:, :, 1] = ((src[:, :, 1].astype(np.uint16) * a16 + 127) // 255).astype(np.uint8)
        dst[:, :, 2] = ((src[:, :, 2].astype(np.uint16) * a16 + 127) // 255).astype(np.uint8)
        dst[:, :, 3] = alpha
    surf.mark_dirty()
    return surf


def pil_to_cairo_surface(im: Image.Image) -> cairo.ImageSurface:
    """Converts a Pillow Image (`RGB` or `RGBA`) into an owned PyCairo surface in one pass."""
    if im.mode == "RGB":
        return rgb_to_cairo_surface(np.asarray(im, dtype=np.uint8))
    return rgba_to_cairo_surface(np.asarray(im.convert("RGBA"), dtype=np.uint8))
