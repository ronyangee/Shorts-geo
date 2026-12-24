"""Korean & Latin editorial typography rendered via Pillow FreeType -> cached PyCairo surfaces.

Uses verified Noto Serif CJK KR (index=1) for classic serif year headers
and Noto Sans CJK KR (index=1) for crisp map labels and clean boxless Korean subtitles.
"""
from __future__ import annotations

import math
import os
from functools import lru_cache

import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_SANS_BOLD = ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 1)
FONT_SANS_REG = ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 1)
FONT_SERIF_BOLD = ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 1)
FONT_SERIF_REG = ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc", 1)


@lru_cache(maxsize=64)
def get_font(family: str = "sans_bold", size: int = 48) -> ImageFont.FreeTypeFont:
    mapping = {
        "sans_bold": FONT_SANS_BOLD,
        "sans": FONT_SANS_REG,
        "serif_bold": FONT_SERIF_BOLD,
        "serif": FONT_SERIF_REG,
    }
    path, idx = mapping.get(family, FONT_SANS_BOLD)
    if os.path.exists(path):
        return ImageFont.truetype(path, size=size, index=idx)
    return ImageFont.load_default()


def _pil_rgba_to_cairo(im: Image.Image) -> cairo.ImageSurface:
    arr = np.asarray(im.convert("RGBA"), dtype=np.uint8)
    h, w = arr.shape[:2]
    bgra = np.empty((h, w, 4), dtype=np.uint8)
    a = arr[:, :, 3].astype(np.uint16)
    bgra[:, :, 0] = (arr[:, :, 2].astype(np.uint16) * a // 255).astype(np.uint8)
    bgra[:, :, 1] = (arr[:, :, 1].astype(np.uint16) * a // 255).astype(np.uint8)
    bgra[:, :, 2] = (arr[:, :, 0].astype(np.uint16) * a // 255).astype(np.uint8)
    bgra[:, :, 3] = arr[:, :, 3]
    tmp = cairo.ImageSurface.create_for_data(memoryview(bgra), cairo.FORMAT_ARGB32, w, h)
    owned = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(owned)
    c.set_source_surface(tmp, 0, 0)
    c.paint()
    return owned


@lru_cache(maxsize=256)
def render_text_surface(
    text: str,
    family: str = "sans_bold",
    size: int = 48,
    fill: tuple[int, int, int, int] = (255, 255, 255, 255),
    stroke_width: int = 0,
    stroke_fill: tuple[int, int, int, int] = (14, 18, 26, 235),
    shadow_offset: tuple[int, int] = (0, 4),
    shadow_blur: int = 6,
    shadow_alpha: int = 160,
    tracking: int = 0,
    italic_slant: float = 0.0,
    align: str = "center",
    line_spacing: int = 10,
) -> tuple[cairo.ImageSurface, int, int]:
    """Renders crisp Unicode/Korean text with outline, optional tracking/italic slant, and soft drop shadow."""
    font = get_font(family, size)
    lines = text.split("\n")

    # Measure line boxes
    dummy = Image.new("RGBA", (4, 4))
    dd = ImageDraw.Draw(dummy)
    line_dims = []
    for ln in lines:
        if tracking > 0 and len(ln) > 1:
            tw = sum(dd.textlength(ch, font=font) for ch in ln) + tracking * (len(ln) - 1)
            bb = dd.textbbox((0, 0), ln, font=font, stroke_width=stroke_width)
            th = bb[3] - bb[1]
        else:
            bb = dd.textbbox((0, 0), ln, font=font, stroke_width=stroke_width)
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
        line_dims.append((int(math.ceil(tw)), int(math.ceil(th))))

    max_w = max((w for w, _ in line_dims), default=10)
    total_h = sum(h for _, h in line_dims) + max(0, len(lines) - 1) * line_spacing
    pad = max(16, shadow_blur * 3 + stroke_width * 2 + int(abs(italic_slant) * size))
    W = max_w + pad * 2
    H = total_h + pad * 2

    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(fg)

    y_cur = pad
    for idx, ln in enumerate(lines):
        lw, lh = line_dims[idx]
        if align == "center":
            x_start = (W - lw) // 2
        elif align == "right":
            x_start = W - pad - lw
        else:
            x_start = pad

        if tracking > 0 and len(ln) > 1:
            xc = float(x_start)
            for ch in ln:
                draw.text(
                    (xc, y_cur),
                    ch,
                    font=font,
                    fill=fill,
                    stroke_width=stroke_width,
                    stroke_fill=stroke_fill if stroke_width > 0 else None,
                )
                xc += dd.textlength(ch, font=font) + tracking
        else:
            draw.text(
                (x_start, y_cur),
                ln,
                font=font,
                fill=fill,
                stroke_width=stroke_width,
                stroke_fill=stroke_fill if stroke_width > 0 else None,
            )
        y_cur += lh + line_spacing

    if abs(italic_slant) > 1e-3:
        # Subtle editorial italic shear around vertical center
        fg = fg.transform(
            (W, H),
            Image.Transform.AFFINE,
            (1.0, italic_slant, -italic_slant * H * 0.5, 0.0, 1.0, 0.0),
            resample=Image.Resampling.BICUBIC,
        )

    if shadow_alpha > 0 and (shadow_blur > 0 or shadow_offset != (0, 0)):
        alpha_ch = fg.split()[3]
        sh_mask = alpha_ch.point(lambda p: int(p * (shadow_alpha / 255.0)))
        sh_img = Image.new("RGBA", (W, H), (8, 12, 20, 0))
        sh_img.putalpha(sh_mask)
        if shadow_blur > 0:
            sh_img = sh_img.filter(ImageFilter.GaussianBlur(radius=shadow_blur))
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        canvas.alpha_composite(sh_img, dest=shadow_offset)
        canvas.alpha_composite(fg)
        fg = canvas

    return _pil_rgba_to_cairo(fg), W, H


def paint_text(
    ctx: cairo.Context,
    text: str,
    x: float,
    y: float,
    anchor: str = "center",
    alpha: float = 1.0,
    scale: float = 1.0,
    angle_deg: float = 0.0,
    **style_kwargs,
) -> tuple[int, int]:
    if alpha <= 0.005 or not text:
        return (0, 0)
    surf, w, h = render_text_surface(text, **style_kwargs)
    ctx.save()
    ctx.translate(x, y)
    if angle_deg:
        ctx.rotate(math.radians(angle_deg))
    if scale != 1.0:
        ctx.scale(scale, scale)
    if anchor == "center":
        ox, oy = -w * 0.5, -h * 0.5
    elif anchor == "left":
        ox, oy = 0.0, -h * 0.5
    elif anchor == "right":
        ox, oy = -w, -h * 0.5
    elif anchor == "top":
        ox, oy = -w * 0.5, 0.0
    else:
        ox, oy = -w * 0.5, -h * 0.5
    ctx.set_source_surface(surf, ox, oy)
    ctx.paint_with_alpha(min(1.0, max(0.0, alpha)))
    ctx.restore()
    return w, h


# -------------------------------------------------------------- Style Guide Presets
def year_header(ctx: cairo.Context, year_text: str, alpha: float = 1.0, W: int = 1080,
                y: float = 210.0, scale: float = 1.0) -> None:
    """Section 5: Classic Serif large white year header in top safe zone with soft shadow."""
    paint_text(
        ctx,
        year_text,
        W * 0.5,
        y,
        anchor="center",
        alpha=alpha,
        scale=scale,
        family="serif_bold",
        size=108,
        fill=(252, 250, 245, 255),
        stroke_width=2,
        stroke_fill=(14, 18, 26, 140),
        shadow_offset=(0, 6),
        shadow_blur=10,
        shadow_alpha=175,
        tracking=6,
    )


def map_label(
    fr,
    text: str,
    lon: float,
    lat: float,
    alpha: float = 1.0,
    size: int = 34,
    italic: bool = False,
    uppercase: bool = False,
    dx: float = 0.0,
    dy: float = 0.0,
    dot: bool = False,
    color: tuple[int, int, int, int] = (255, 255, 255, 255),
    angle_deg: float = 0.0,
) -> None:
    """Section 5: Clean white editorial place name directly over terrain (no heavy box!)."""
    if alpha <= 0.01:
        return
    sx, sy = fr.ll_to_screen(lon, lat)
    if sx < -120 or sx > fr.W + 120 or sy < -80 or sy > fr.H + 80:
        return
    if dot:
        c = fr.ctx
        c.save()
        c.set_source_rgba(0.08, 0.10, 0.15, 0.85 * alpha)
        c.arc(sx, sy, 8.5, 0, 2 * math.pi)
        c.fill()
        c.set_source_rgba(1.0, 0.99, 0.96, alpha)
        c.arc(sx, sy, 5.5, 0, 2 * math.pi)
        c.fill()
        c.restore()

    disp = text.upper() if uppercase else text
    paint_text(
        fr.ctx,
        disp,
        sx + dx,
        sy + dy,
        anchor="center",
        alpha=alpha,
        angle_deg=angle_deg,
        family="sans_bold",
        size=size,
        fill=color,
        stroke_width=3,
        stroke_fill=(14, 18, 26, 215),
        shadow_offset=(0, 3),
        shadow_blur=5,
        shadow_alpha=165,
        tracking=3 if uppercase else 0,
        italic_slant=0.14 if italic else 0.0,
    )


def curved_region_label(
    fr,
    text: str,
    lon: float,
    lat: float,
    radius_px: float = 240.0,
    arc_span_deg: float = 34.0,
    alpha: float = 1.0,
    size: int = 34,
    color: tuple[int, int, int, int] = (252, 249, 240, 255),
) -> None:
    """Renders a region/coastline name gently curved along a circular arc (Section 5)."""
    if alpha <= 0.01 or not text:
        return
    cx, cy = fr.ll_to_screen(lon, lat)
    n = len(text)
    if n <= 1:
        map_label(fr, text, lon, lat, alpha=alpha, size=size, color=color)
        return
    start_deg = -arc_span_deg * 0.5
    step = arc_span_deg / max(1, n - 1)
    for i, ch in enumerate(text):
        if ch == " ":
            continue
        ang_deg = start_deg + i * step
        rad = math.radians(ang_deg - 90.0)
        px = cx + radius_px * math.cos(rad)
        py = cy + radius_px + radius_px * math.sin(rad)
        paint_text(
            fr.ctx,
            ch,
            px,
            py,
            anchor="center",
            alpha=alpha,
            angle_deg=ang_deg,
            family="sans_bold",
            size=size,
            fill=color,
            stroke_width=3,
            stroke_fill=(14, 18, 26, 220),
            shadow_offset=(0, 3),
            shadow_blur=4,
            shadow_alpha=160,
        )


def voiceover_subtitle(ctx: cairo.Context, text: str, alpha: float = 1.0, W: int = 1080,
                       y: float = 1430.0, size: int = 54) -> None:
    """Section 5: Clean white Korean voiceover subtitle with thin dark outline & soft shadow.
    NO heavy box, NO neon glow. Strictly positioned above the bottom 22-25% Shorts UI safe zone."""
    if alpha <= 0.01 or not text.strip():
        return
    paint_text(
        ctx,
        text.strip(),
        W * 0.5,
        y,
        anchor="center",
        alpha=alpha,
        family="sans_bold",
        size=size,
        fill=(255, 255, 255, 255),
        stroke_width=4,
        stroke_fill=(12, 16, 22, 240),
        shadow_offset=(0, 4),
        shadow_blur=8,
        shadow_alpha=190,
        line_spacing=12,
    )
