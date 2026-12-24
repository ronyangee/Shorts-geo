"""Minimal cream-white editorial infographic cards, ballot diagrams, people pictograms, and stamps.

Implements Section 3 of docs/STYLE_GUIDE.md:
- Cream-white (#F6F3EB) rectangular card with bold charcoal-black numbers & animated [X] checkbox
- 3-ballot ratio animation (2 of 3 checked)
- Human silhouette pictogram grid filling proportionally
- True-size comparison multiplier badge (e.g. '× 3.6')
- Crisp editorial stamp (e.g. '기각')
"""
from __future__ import annotations

import math
import cairo

from .canvas import hex2rgb
from .typography import paint_text

CREAM_BG = "#F6F3EB"
CREAM_BORDER = "#D6CEBD"
CHARCOAL = (24, 26, 31, 255)
MUTED_INK = (74, 78, 86, 255)
EDITORIAL_RED = "#B8292F"


def _rounded_rect(ctx: cairo.Context, x: float, y: float, w: float, h: float, r: float) -> None:
    r = min(r, w * 0.5, h * 0.5)
    ctx.new_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def cream_card(
    ctx: cairo.Context,
    cx: float,
    cy: float,
    headline: str,
    subline: str = "",
    width: float = 540.0,
    height: float = 152.0,
    show_checkbox: bool = True,
    check_progress: float = 1.0,
    accent: str = EDITORIAL_RED,
    scale: float = 1.0,
    alpha: float = 1.0,
) -> None:
    """Minimal cream-white editorial data card with bold black typography and animated [X] box."""
    if alpha <= 0.01 or scale <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)
    ctx.push_group()

    x0, y0 = -width * 0.5, -height * 0.5

    # Soft realistic paper drop shadow
    for off, a in ((14, 0.14), (8, 0.20), (3, 0.22)):
        _rounded_rect(ctx, x0, y0 + off, width, height, 10)
        ctx.set_source_rgba(0.04, 0.06, 0.10, a)
        ctx.fill()

    # Cream paper card body
    _rounded_rect(ctx, x0, y0, width, height, 10)
    ctx.set_source_rgb(*hex2rgb(CREAM_BG))
    ctx.fill_preserve()
    ctx.set_source_rgb(*hex2rgb(CREAM_BORDER))
    ctx.set_line_width(2.5)
    ctx.stroke()

    # Subtle top accent rule (2.5px editorial hairline)
    ctx.set_source_rgb(*hex2rgb(accent))
    ctx.rectangle(x0 + 18, y0, width - 36, 5)
    ctx.fill()

    text_cx = 28.0 if show_checkbox else 0.0

    # Animated [X] Checkbox on the left
    if show_checkbox:
        bx, by, bs = x0 + 42, -26, 52
        _rounded_rect(ctx, bx, by, bs, bs, 6)
        ctx.set_source_rgb(1.0, 1.0, 1.0)
        ctx.fill_preserve()
        ctx.set_source_rgb(*hex2rgb("#1E222A"))
        ctx.set_line_width(3.6)
        ctx.stroke()

        # Progressive hand-drawn X mark
        if check_progress > 0:
            ctx.set_source_rgb(*hex2rgb(accent))
            ctx.set_line_width(6.2)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            p1 = min(1.0, check_progress * 2.0)
            p2 = max(0.0, min(1.0, (check_progress - 0.5) * 2.0))
            if p1 > 0:
                ctx.move_to(bx + 11, by + 11)
                ctx.line_to(bx + 11 + 30 * p1, by + 11 + 30 * p1)
                ctx.stroke()
            if p2 > 0:
                ctx.move_to(bx + 41, by + 11)
                ctx.line_to(bx + 41 - 30 * p2, by + 11 + 30 * p2)
                ctx.stroke()

    # Bold black headline + optional subline
    hy = -18 if subline else 0
    paint_text(
        ctx,
        headline,
        text_cx,
        hy,
        anchor="center",
        family="sans_bold",
        size=52,
        fill=CHARCOAL,
        shadow_alpha=0,
    )
    if subline:
        paint_text(
            ctx,
            subline,
            text_cx,
            34,
            anchor="center",
            family="sans",
            size=29,
            fill=MUTED_INK,
            shadow_alpha=0,
        )

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def ballot_ratio_diagram(
    ctx: cairo.Context,
    cx: float,
    cy: float,
    total: int = 3,
    checked: int = 2,
    progress: float = 1.0,
    accent: str = EDITORIAL_RED,
    alpha: float = 1.0,
) -> None:
    """Section 3: 3 ballot papers side by side where `checked` ballots progressively receive crisp X marks."""
    if alpha <= 0.01 or progress <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy)
    ctx.push_group()

    bw, bh, gap = 82.0, 102.0, 26.0
    total_w = total * bw + (total - 1) * gap
    x_start = -total_w * 0.5

    for i in range(total):
        appear = min(1.0, max(0.0, progress * 3.0 - i * 0.25))
        if appear <= 0.01:
            continue
        bx = x_start + i * (bw + gap)
        dy = (1.0 - appear) * 18.0

        # Shadow
        _rounded_rect(ctx, bx, -bh * 0.5 + 8 + dy, bw, bh, 6)
        ctx.set_source_rgba(0.04, 0.06, 0.10, 0.34 * appear)
        ctx.fill()

        # Ballot sheet
        _rounded_rect(ctx, bx, -bh * 0.5 + dy, bw, bh, 6)
        ctx.set_source_rgb(*hex2rgb(CREAM_BG))
        ctx.fill_preserve()
        ctx.set_source_rgb(*hex2rgb("#1E222A"))
        ctx.set_line_width(2.6)
        ctx.stroke()

        # Fake printed header lines
        ctx.set_source_rgb(*hex2rgb("#9C9586"))
        ctx.set_line_width(3.0)
        ctx.move_to(bx + 14, -bh * 0.5 + 18 + dy); ctx.line_to(bx + bw - 14, -bh * 0.5 + 18 + dy); ctx.stroke()
        ctx.move_to(bx + 14, -bh * 0.5 + 29 + dy); ctx.line_to(bx + bw - 28, -bh * 0.5 + 29 + dy); ctx.stroke()

        # Square checkbox
        cb_x, cb_y, cb_s = bx + (bw - 38) * 0.5, -bh * 0.5 + 46 + dy, 38.0
        _rounded_rect(ctx, cb_x, cb_y, cb_s, cb_s, 4)
        ctx.set_source_rgb(1, 1, 1)
        ctx.fill_preserve()
        ctx.set_source_rgb(*hex2rgb("#1E222A"))
        ctx.set_line_width(2.4)
        ctx.stroke()

        if i < checked:
            mark_p = min(1.0, max(0.0, (progress - 0.35 - i * 0.18) / 0.25))
            if mark_p > 0:
                ctx.set_source_rgb(*hex2rgb(accent))
                ctx.set_line_width(5.0)
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                s1 = min(1.0, mark_p * 2.0)
                s2 = max(0.0, min(1.0, (mark_p - 0.5) * 2.0))
                if s1 > 0:
                    ctx.move_to(cb_x + 7, cb_y + 7)
                    ctx.line_to(cb_x + 7 + 24 * s1, cb_y + 7 + 24 * s1)
                    ctx.stroke()
                if s2 > 0:
                    ctx.move_to(cb_x + 31, cb_y + 7)
                    ctx.line_to(cb_x + 31 - 24 * s2, cb_y + 7 + 24 * s2)
                    ctx.stroke()

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def _draw_human_silhouette(ctx: cairo.Context, x: float, y: float, r_g_b: tuple[float, float, float],
                           alpha: float = 1.0, scale: float = 1.0) -> None:
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    ctx.set_source_rgba(*r_g_b, alpha)
    # Head
    ctx.arc(0, -14, 5.2, 0, 2 * math.pi)
    ctx.fill()
    # Shoulders & body
    ctx.new_path()
    ctx.arc(0, -1, 8.5, math.pi, 2 * math.pi)
    ctx.line_to(8.5, 13)
    ctx.line_to(-8.5, 13)
    ctx.close_path()
    ctx.fill()
    ctx.restore()


def people_pictogram_grid(
    ctx: cairo.Context,
    cx: float,
    cy: float,
    cols: int = 10,
    rows: int = 2,
    ratio: float = 0.66,
    progress: float = 1.0,
    active_color: str = "#FFFFFF",
    inactive_color: str = "#7A8798",
    alpha: float = 1.0,
) -> None:
    """Section 3: Grid of white human-silhouette pictograms illuminating proportionally."""
    if alpha <= 0.01 or progress <= 0.01:
        return
    total = cols * rows
    active_count = int(round(total * ratio * min(1.0, progress)))
    sp_x, sp_y = 38.0, 46.0
    x0 = cx - (cols - 1) * sp_x * 0.5
    y0 = cy - (rows - 1) * sp_y * 0.5
    ac = hex2rgb(active_color)
    ic = hex2rgb(inactive_color)

    for idx in range(total):
        r = idx // cols
        c = idx % cols
        px = x0 + c * sp_x
        py = y0 + r * sp_y
        is_on = idx < active_count
        # Subtle shadow behind active white icons
        if is_on:
            _draw_human_silhouette(ctx, px, py + 3, (0.04, 0.06, 0.10), alpha=0.45 * alpha, scale=1.08)
            _draw_human_silhouette(ctx, px, py, ac, alpha=0.98 * alpha, scale=1.08)
        else:
            _draw_human_silhouette(ctx, px, py, ic, alpha=0.42 * alpha, scale=0.95)


def multiplier_badge(ctx: cairo.Context, x: float, y: float, text: str = "× 3.6",
                     scale: float = 1.0, alpha: float = 1.0) -> None:
    """Crisp editorial cream-white scale badge (e.g. '× 3.6') for true-size map comparisons."""
    if alpha <= 0.01 or scale <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    ctx.push_group()
    w, h = 190.0, 76.0
    _rounded_rect(ctx, -w * 0.5, -h * 0.5 + 6, w, h, 10)
    ctx.set_source_rgba(0.04, 0.06, 0.10, 0.42)
    ctx.fill()
    _rounded_rect(ctx, -w * 0.5, -h * 0.5, w, h, 10)
    ctx.set_source_rgb(*hex2rgb(CREAM_BG))
    ctx.fill_preserve()
    ctx.set_source_rgb(*hex2rgb("#1E222A"))
    ctx.set_line_width(3.0)
    ctx.stroke()
    paint_text(
        ctx,
        text,
        0,
        0,
        anchor="center",
        family="sans_bold",
        size=46,
        fill=CHARCOAL,
        shadow_alpha=0,
    )
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def editorial_stamp(ctx: cairo.Context, cx: float, cy: float, text: str = "기각",
                    progress: float = 1.0, color: str = EDITORIAL_RED,
                    angle_deg: float = -10.0, alpha: float = 1.0) -> None:
    """Impactful documentary ink stamp that slams onto a card/map."""
    if progress <= 0.01 or alpha <= 0.01:
        return
    # Slam scale from 1.75 -> 1.0
    s = 1.0 + (1.0 - min(1.0, progress)) * 0.75
    a = min(1.0, progress * 2.2) * alpha
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(math.radians(angle_deg))
    ctx.scale(s, s)
    ctx.push_group()

    w, h = max(180.0, len(text) * 62.0 + 64.0), 92.0
    _rounded_rect(ctx, -w * 0.5, -h * 0.5, w, h, 8)
    ctx.set_source_rgba(*hex2rgb(CREAM_BG), 0.90)
    ctx.fill_preserve()
    ctx.set_source_rgb(*hex2rgb(color))
    ctx.set_line_width(6.5)
    ctx.stroke()

    _rounded_rect(ctx, -w * 0.5 + 8, -h * 0.5 + 8, w - 16, h - 16, 4)
    ctx.set_source_rgb(*hex2rgb(color))
    ctx.set_line_width(2.0)
    ctx.stroke()

    r, g, b = hex2rgb(color)
    paint_text(
        ctx,
        text,
        0,
        0,
        anchor="center",
        family="sans_bold",
        size=52,
        fill=(int(r * 255), int(g * 255), int(b * 255), 255),
        shadow_alpha=0,
    )
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)
    ctx.restore()
