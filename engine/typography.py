"""Korean & Latin editorial typography rendered via Pillow FreeType -> cached PyCairo surfaces.

Primary Korean display & subtitle typeface:
- Gmarket Sans Bold / Medium / Light (`assets/fonts/GmarketSansTTF*.ttf`) — crisp, bold, geometric,
  commercial-free Korean typography optimized for mobile YouTube Shorts readability.
- Noto Serif CJK KR (index=1) for classic archival documentary year headers,
  with Noto Sans CJK KR fallback when needed.
"""
from __future__ import annotations

import math
import os
import re
from functools import lru_cache

import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .geo import ROOT

FONTS_DIR = os.path.join(ROOT, "assets", "fonts")
FONT_GMARKET_BOLD = (os.path.join(FONTS_DIR, "GmarketSansTTFBold.ttf"), 0)
FONT_GMARKET_MED = (os.path.join(FONTS_DIR, "GmarketSansTTFMedium.ttf"), 0)
FONT_GMARKET_LIGHT = (os.path.join(FONTS_DIR, "GmarketSansTTFLight.ttf"), 0)

FONT_NOTO_SANS_BOLD = ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 1)
FONT_NOTO_SANS_REG = ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 1)
FONT_SERIF_BOLD = ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 1)
FONT_SERIF_REG = ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc", 1)


_DRAWN_SUBTITLE_CTXS: set[int] = set()


def clear_subtitle_drawn(ctx: cairo.Context) -> None:
    _DRAWN_SUBTITLE_CTXS.discard(id(ctx))


def was_subtitle_drawn(ctx: cairo.Context) -> bool:
    return id(ctx) in _DRAWN_SUBTITLE_CTXS


@lru_cache(maxsize=96)
def get_font(family: str = "gmarket_bold", size: int = 48) -> ImageFont.FreeTypeFont:
    mapping = {
        "gmarket_bold": (FONT_GMARKET_BOLD, FONT_NOTO_SANS_BOLD),
        "gmarket_medium": (FONT_GMARKET_MED, FONT_NOTO_SANS_REG),
        "gmarket_med": (FONT_GMARKET_MED, FONT_NOTO_SANS_REG),
        "gmarket_light": (FONT_GMARKET_LIGHT, FONT_NOTO_SANS_REG),
        # Default sans_bold / sans now upgrade cleanly to Gmarket Sans Bold/Medium!
        "sans_bold": (FONT_GMARKET_BOLD, FONT_NOTO_SANS_BOLD),
        "sans": (FONT_GMARKET_MED, FONT_NOTO_SANS_REG),
        "noto_bold": (FONT_NOTO_SANS_BOLD, FONT_GMARKET_BOLD),
        "noto": (FONT_NOTO_SANS_REG, FONT_GMARKET_MED),
        "serif_bold": (FONT_SERIF_BOLD, FONT_GMARKET_BOLD),
        "serif": (FONT_SERIF_REG, FONT_GMARKET_MED),
    }
    if family not in mapping:
        raise ValueError(f"Unknown font family {family!r}; choose from {sorted(mapping)}")
    candidates = mapping[family]
    for path, idx in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size=size, index=idx)
    return ImageFont.load_default()


def measure_text_width(text: str, family: str = "gmarket_bold", size: int = 48, tracking: int = 0) -> float:
    """Measures exact single-line pixel width of `text` rendered with Pillow FreeType."""
    if not text:
        return 0.0
    font = get_font(family, int(max(6, round(size))))
    dummy = Image.new("RGBA", (4, 4))
    dd = ImageDraw.Draw(dummy)
    lines = text.split("\n")
    max_w = 0.0
    for ln in lines:
        if tracking > 0 and len(ln) > 1:
            tw = sum(dd.textlength(ch, font=font) for ch in ln) + tracking * (len(ln) - 1)
        else:
            tw = dd.textlength(ln, font=font)
        if tw > max_w:
            max_w = float(tw)
    return max_w


def fit_font_size(
    text: str,
    family: str,
    max_width: float,
    start_size: int,
    min_size: int = 16,
    tracking: int = 0,
) -> int:
    """Returns the largest integer font size <= start_size whose measured width fits within max_width."""
    if not text or max_width <= 8.0:
        return start_size
    size = int(start_size)
    while size > min_size:
        if measure_text_width(text, family=family, size=size, tracking=tracking) <= max_width:
            return size
        size -= 1
    return int(min_size)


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


def _wrap_korean_lines(text: str, max_chars: int = 12) -> list[str]:
    """Wraps Korean subtitle text cleanly into <=2 balanced centered lines so big fonts stay inside safe zone."""
    text = text.strip()
    if "\n" in text:
        return [ln.strip() for ln in text.split("\n") if ln.strip()]
    if len(text) <= max_chars:
        return [text]
    words = text.split()
    if len(words) <= 1:
        return [text]
    # Pick split point that balances visual line widths best
    best_split = 1
    best_score = 10**9
    for i in range(1, len(words)):
        l1 = " ".join(words[:i])
        l2 = " ".join(words[i:])
        score = abs(len(l1) - len(l2)) + max(0, len(l1) - max_chars) * 4 + max(0, len(l2) - max_chars) * 4
        if score < best_score:
            best_score = score
            best_split = i
    return [" ".join(words[:best_split]), " ".join(words[best_split:])]


@lru_cache(maxsize=384)
def render_text_surface(
    text: str,
    family: str = "gmarket_bold",
    size: int = 48,
    fill: tuple[int, int, int, int] = (255, 255, 255, 255),
    stroke_width: int = 0,
    stroke_fill: tuple[int, int, int, int] = (14, 18, 26, 240),
    shadow_offset: tuple[int, int] = (0, 5),
    shadow_blur: int = 7,
    shadow_alpha: int = 175,
    tracking: int = 0,
    italic_slant: float = 0.0,
    align: str = "center",
    line_spacing: int = 12,
    highlights: tuple[tuple[str, tuple[int, int, int, int]], ...] = (),
) -> tuple[cairo.ImageSurface, int, int]:
    """Renders crisp Unicode/Korean text with thick outline, optional keyword highlights, and soft shadow."""
    font = get_font(family, size)
    lines = text.split("\n")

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
        line_dims.append((int(math.ceil(tw)), int(math.ceil(max(th, size * 0.92)))))

    max_w = max((w for w, _ in line_dims), default=10)
    total_h = sum(h for _, h in line_dims) + max(0, len(lines) - 1) * line_spacing
    pad = max(20, shadow_blur * 3 + stroke_width * 2 + int(abs(italic_slant) * size) + 8)
    W = max_w + pad * 2
    H = total_h + pad * 2

    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(fg)

    hl_list = list(highlights)

    def _token_color(tok: str) -> tuple[int, int, int, int]:
        clean = re.sub(r"[^\w가-힣.%×x]", "", tok)
        for kw, col in hl_list:
            if kw and (kw in tok or (clean and kw in clean)):
                return col
        return fill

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
        elif hl_list:
            # Render token-by-token so highlight keywords pop in Gold / Crimson while staying strictly centered
            parts = re.split(r"(\s+)", ln)
            xc = float(x_start)
            for part in parts:
                if not part:
                    continue
                col = fill if part.isspace() else _token_color(part)
                draw.text(
                    (xc, y_cur),
                    part,
                    font=font,
                    fill=col,
                    stroke_width=stroke_width,
                    stroke_fill=stroke_fill if stroke_width > 0 else None,
                )
                xc += dd.textlength(part, font=font)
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
    # Normalize highlights dict -> hashable tuple for lru_cache
    if "highlights" in style_kwargs and isinstance(style_kwargs["highlights"], dict):
        style_kwargs["highlights"] = tuple(style_kwargs["highlights"].items())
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
def year_header(
    ctx: cairo.Context,
    year_text: str,
    alpha: float = 1.0,
    W: int = 1080,
    y: float = 295.0,
    scale: float = 1.0,
    family: str = "gmarket_bold",
    accent_bar: bool = True,
) -> None:
    """Centered bold editorial year/era header in the top safe zone."""
    if alpha <= 0.01 or not year_text:
        return
    paint_text(
        ctx,
        year_text,
        W * 0.5,
        y,
        anchor="center",
        alpha=alpha,
        scale=scale,
        family=family,
        size=106,
        fill=(252, 250, 245, 255),
        stroke_width=6,
        stroke_fill=(14, 18, 26, 225),
        shadow_offset=(0, 7),
        shadow_blur=12,
        shadow_alpha=195,
        tracking=6,
    )
    if accent_bar:
        ctx.save()
        ctx.set_source_rgba(0.96, 0.75, 0.22, 0.92 * alpha)
        bw = 110.0 * scale
        ctx.rectangle(W * 0.5 - bw * 0.5, y + 54.0 * scale, bw, 6.0 * scale)
        ctx.fill()
        ctx.restore()


def map_label(
    fr,
    text: str,
    lon: float,
    lat: float,
    alpha: float = 1.0,
    size: int = 42,
    italic: bool = False,
    uppercase: bool = False,
    dx: float = 0.0,
    dy: float = 0.0,
    dot: bool = False,
    pulse: bool = False,
    color: tuple[int, int, int, int] = (255, 255, 255, 255),
    angle_deg: float = 0.0,
) -> None:
    """Bold centered Gmarket Sans place label directly over terrain with optional pulsing city beacon."""
    if alpha <= 0.01:
        return
    sx, sy = fr.ll_to_screen(lon, lat)
    if sx < -140 or sx > fr.W + 140 or sy < -100 or sy > fr.H + 100:
        return
    if dot:
        c = fr.ctx
        c.save()
        if pulse:
            ph = (fr.t * 1.35) % 1.0
            c.set_source_rgba(0.96, 0.75, 0.22, (1.0 - ph) * 0.72 * alpha)
            c.set_line_width(3.2)
            c.arc(sx, sy, 10.0 + ph * 28.0, 0, 2 * math.pi)
            c.stroke()
        c.set_source_rgba(0.08, 0.10, 0.15, 0.92 * alpha)
        c.arc(sx, sy, 10.5, 0, 2 * math.pi)
        c.fill()
        c.set_source_rgba(1.0, 0.98, 0.92, alpha)
        c.arc(sx, sy, 6.5, 0, 2 * math.pi)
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
        family="gmarket_bold",
        size=size,
        fill=color,
        stroke_width=5,
        stroke_fill=(14, 18, 26, 235),
        shadow_offset=(0, 4),
        shadow_blur=6,
        shadow_alpha=185,
        tracking=3 if uppercase else 0,
        italic_slant=0.12 if italic else 0.0,
    )


def curved_region_label(
    fr,
    text: str,
    lon: float,
    lat: float,
    radius_px: float = 240.0,
    arc_span_deg: float = 34.0,
    alpha: float = 1.0,
    size: int = 40,
    color: tuple[int, int, int, int] = (252, 249, 240, 255),
) -> None:
    """Renders a region/coastline name gently curved along a circular arc."""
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
            family="gmarket_bold",
            size=size,
            fill=color,
            stroke_width=5,
            stroke_fill=(14, 18, 26, 235),
            shadow_offset=(0, 4),
            shadow_blur=5,
            shadow_alpha=175,
        )


def _rounded_rect_path(ctx: cairo.Context, x: float, y: float, w: float, h: float, r: float) -> None:
    r = min(r, w * 0.5, h * 0.5)
    ctx.new_path()
    ctx.arc(x + w - r, y + r, r, -math.pi * 0.5, 0.0)
    ctx.arc(x + w - r, y + h - r, r, 0.0, math.pi * 0.5)
    ctx.arc(x + r, y + h - r, r, math.pi * 0.5, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, math.pi * 1.5)
    ctx.close_path()


def voiceover_subtitle(
    ctx: cairo.Context,
    text: str,
    alpha: float = 1.0,
    W: int = 1080,
    y: float = 1365.0,
    size: int = 72,
    scale: float = 1.0,
    age: float | None = None,
    highlights: dict[str, tuple[int, int, int, int]] | tuple | None = None,
    max_chars_per_line: int = 11,
    style: str = "kinetic",
    bar_mode: str = "body",
) -> None:
    """Centered Gmarket Sans Bold Korean voiceover subtitle in Shorts safe zone.

    Styles:
    - `style="kinetic"` (default): bold outlined text with elastic pop-in & Gold/Crimson keyword highlights.
    - `style="bottom_bar"` (Mapledge collage preset): crisp translucent rounded bar right above SAFE_BOTTOM
      (`bar_mode="hook"` -> coral-crimson bar; `bar_mode="body"` -> dark charcoal bar) so logo/cutout collages
      in the center map stay completely unobstructed.
    """
    if alpha <= 0.01 or not text.strip():
        return
    _DRAWN_SUBTITLE_CTXS.add(id(ctx))

    hl_tuple: tuple = ()
    if isinstance(highlights, dict):
        hl_tuple = tuple(highlights.items())
    elif isinstance(highlights, (list, tuple)):
        hl_tuple = tuple(highlights)

    pop_sc = scale
    if age is not None and 0.0 <= age < 0.16:
        u = age / 0.16
        pop_sc *= 0.86 + 0.14 * (1.0 + 2.2 * (u - 1.0) ** 3 + 1.2 * (u - 1.0) ** 2)

    if style == "bottom_bar":
        eff_size = min(size, 52)
        lines = _wrap_korean_lines(text.strip(), max_chars=max(max_chars_per_line, 15))
        wrapped = "\n".join(lines)
        surf, tw, th = render_text_surface(
            wrapped,
            family="gmarket_bold",
            size=eff_size,
            fill=(255, 255, 255, 255),
            stroke_width=3,
            stroke_fill=(12, 16, 24, 180),
            shadow_alpha=0,
            line_spacing=10,
            highlights=hl_tuple,
        )
        bar_w = min(W - 180.0, max(360.0, tw + 44.0))
        bar_h = max(72.0, th + 18.0)
        bar_y = max(y, 1385.0)
        ctx.save()
        ctx.translate(W * 0.5, bar_y)
        ctx.scale(pop_sc, pop_sc)
        _rounded_rect_path(ctx, -bar_w * 0.5, -bar_h * 0.5, bar_w, bar_h, 18.0)
        if bar_mode == "hook":
            ctx.set_source_rgba(0.86, 0.25, 0.22, 0.92 * alpha)
        else:
            ctx.set_source_rgba(0.06, 0.08, 0.12, 0.82 * alpha)
        ctx.fill_preserve()
        ctx.set_source_rgba(1.0, 1.0, 1.0, 0.18 * alpha)
        ctx.set_line_width(2.0)
        ctx.stroke()
        ctx.set_source_surface(surf, -tw * 0.5, -th * 0.5)
        ctx.paint_with_alpha(min(1.0, max(0.0, alpha)))
        ctx.restore()
        return

    lines = _wrap_korean_lines(text.strip(), max_chars=max_chars_per_line)
    wrapped = "\n".join(lines)
    paint_text(
        ctx,
        wrapped,
        W * 0.5,
        y,
        anchor="center",
        alpha=alpha,
        scale=pop_sc,
        family="gmarket_bold",
        size=size,
        fill=(255, 255, 255, 255),
        stroke_width=8,
        stroke_fill=(14, 18, 26, 248),
        shadow_offset=(0, 6),
        shadow_blur=12,
        shadow_alpha=215,
        line_spacing=16,
        highlights=hl_tuple,
    )


def speech_callout(
    ctx: cairo.Context,
    text: str,
    x: float,
    y: float,
    pointer: str = "down",
    bg: str = "#FFFFFF",
    border: str = "#141821",
    text_color: tuple[int, int, int, int] = (20, 24, 33, 255),
    size: int = 34,
    scale: float = 1.0,
    alpha: float = 1.0,
    t: float = 0.0,
) -> None:
    """Mapledge-style crisp comic speech bubble anchored to a map coordinate (`'바꾸고 와라'`, `'주파수가 달라..'`)."""
    if alpha <= 0.01 or scale <= 0.01 or not text:
        return
    surf, tw, th = render_text_surface(
        text,
        family="gmarket_bold",
        size=size,
        fill=text_color,
        stroke_width=0,
        shadow_alpha=0,
    )
    bw = max(140.0, tw + 26.0)
    bh = max(56.0, th + 12.0)
    bob = math.sin(t * 4.2) * 3.0 if t > 0 else 0.0

    def _rgb(h: str) -> tuple[float, float, float]:
        s = h.lstrip("#")
        return int(s[0:2], 16) / 255.0, int(s[2:4], 16) / 255.0, int(s[4:6], 16) / 255.0

    ctx.save()
    ctx.translate(x, y + bob)
    ctx.scale(scale, scale)
    ctx.push_group()

    # Soft shadow
    _rounded_rect_path(ctx, -bw * 0.5, -bh * 0.5 + 8, bw, bh, 20.0)
    ctx.set_source_rgba(0.03, 0.05, 0.10, 0.42)
    ctx.fill()

    # Bubble body + pointer tail
    _rounded_rect_path(ctx, -bw * 0.5, -bh * 0.5, bw, bh, 20.0)
    ctx.set_source_rgb(*_rgb(bg))
    ctx.fill_preserve()
    ctx.set_source_rgb(*_rgb(border))
    ctx.set_line_width(4.0)
    ctx.stroke()

    if pointer in ("down", "down_left", "down_right"):
        tx = 0.0 if pointer == "down" else (-bw * 0.24 if pointer == "down_left" else bw * 0.24)
        ctx.new_path()
        ctx.move_to(tx - 13, bh * 0.5 - 3)
        ctx.line_to(tx + 13, bh * 0.5 - 3)
        ctx.line_to(tx, bh * 0.5 + 18)
        ctx.close_path()
        ctx.set_source_rgb(*_rgb(bg))
        ctx.fill()
        ctx.new_path()
        ctx.move_to(tx - 13, bh * 0.5 - 1)
        ctx.line_to(tx, bh * 0.5 + 18)
        ctx.line_to(tx + 13, bh * 0.5 - 1)
        ctx.set_source_rgb(*_rgb(border))
        ctx.set_line_width(3.8)
        ctx.stroke()

    ctx.set_source_surface(surf, -tw * 0.5, -th * 0.5)
    ctx.paint()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(min(1.0, max(0.0, alpha)))
    ctx.restore()


def kinetic_callout(
    ctx: cairo.Context,
    text: str,
    x: float,
    y: float,
    scale: float = 1.0,
    alpha: float = 1.0,
    size: int = 62,
    fill: tuple[int, int, int, int] = (255, 212, 76, 255),
    angle_deg: float = -4.0,
) -> None:
    """Punchy floating Gmarket Sans Bold callout text for dramatic map moments (e.g. '세금 폭탄!', '3.6배!')."""
    if alpha <= 0.01 or scale <= 0.01 or not text:
        return
    paint_text(
        ctx,
        text,
        x,
        y,
        anchor="center",
        alpha=alpha,
        scale=scale,
        angle_deg=angle_deg,
        family="gmarket_bold",
        size=size,
        fill=fill,
        stroke_width=8,
        stroke_fill=(16, 20, 28, 248),
        shadow_offset=(0, 6),
        shadow_blur=10,
        shadow_alpha=210,
    )
