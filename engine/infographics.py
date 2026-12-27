"""Editorial cream-white infographic cards, animated number counters, ballot diagrams, pictograms, and slam stamps.

All text uses bold Gmarket Sans for unmistakable mobile YouTube Shorts legibility.
"""
from __future__ import annotations

import math
import cairo

from . import ease as E
from .canvas import hex2rgb
from .typography import fit_font_size, measure_text_width, paint_text

CREAM_BG = "#F7F3E9"
CREAM_BORDER = "#D4CBB8"
CHARCOAL = (20, 24, 33, 255)
MUTED_INK = (72, 78, 90, 255)
EDITORIAL_RED = "#D63830"
EDITORIAL_GOLD = "#F5BE38"
INK = "#141821"


def _rounded_rect(ctx: cairo.Context, x: float, y: float, w: float, h: float, r: float) -> None:
    r = min(r, w * 0.5, h * 0.5)
    ctx.new_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def animated_counter(
    target: float,
    progress: float,
    prefix: str = "",
    suffix: str = "",
    decimals: int = 0,
    comma: bool = True,
) -> str:
    """Formats a smoothly counting-up numeric string (e.g. '0%' -> '66.2%', '0명' -> '438,000명')."""
    val = target * E.out_cubic(E.clamp(progress))
    if decimals > 0:
        num = f"{val:,.{decimals}f}" if comma else f"{val:.{decimals}f}"
    else:
        num = f"{int(round(val)):,}" if comma else str(int(round(val)))
    return f"{prefix}{num}{suffix}"


def cream_card(
    ctx: cairo.Context,
    cx: float,
    cy: float,
    headline: str,
    subline: str = "",
    kicker: str = "",
    width: float = 680.0,
    height: float = 174.0,
    show_checkbox: bool = True,
    check_progress: float = 1.0,
    accent: str = EDITORIAL_RED,
    scale: float = 1.0,
    alpha: float = 1.0,
    headline_size: int = 62,
) -> None:
    """Bold centered archival cream paper data card with guaranteed auto-fit text padding & non-overlapping [X] box."""
    if alpha <= 0.01 or scale <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)
    ctx.push_group()

    x0, y0 = -width * 0.5, -height * 0.5

    # Soft layered paper drop shadow
    for off, a in ((16, 0.16), (9, 0.24), (3, 0.24)):
        _rounded_rect(ctx, x0, y0 + off, width, height, 14)
        ctx.set_source_rgba(0.03, 0.05, 0.10, a)
        ctx.fill()

    # Cream paper card body with bold ink border
    _rounded_rect(ctx, x0, y0, width, height, 14)
    ctx.set_source_rgb(*hex2rgb(CREAM_BG))
    ctx.fill_preserve()
    ctx.set_source_rgb(*hex2rgb(INK))
    ctx.set_line_width(3.4)
    ctx.stroke()

    # Top accent bar
    ctx.set_source_rgb(*hex2rgb(accent))
    ctx.rectangle(x0 + 22, y0 + 2, width - 44, 7)
    ctx.fill()

    # Optional centered top kicker ribbon (auto-measured width + auto-fit font!)
    if kicker:
        k_size = fit_font_size(kicker, "gmarket_bold", max_width=width - 108.0, start_size=22, min_size=15)
        k_tw = measure_text_width(kicker, "gmarket_bold", k_size)
        kw = min(width - 48.0, max(170.0, k_tw + 52.0))
        kh = 38.0
        _rounded_rect(ctx, -kw * 0.5, y0 - kh * 0.5, kw, kh, kh * 0.5)
        ctx.set_source_rgb(*hex2rgb(accent))
        ctx.fill_preserve()
        ctx.set_source_rgb(*hex2rgb(INK))
        ctx.set_line_width(2.4)
        ctx.stroke()
        paint_text(
            ctx, kicker, 0, y0 + 1, anchor="center",
            family="gmarket_bold", size=k_size, fill=(255, 255, 255, 255), shadow_alpha=0,
        )

    # Compute exact inner text content box so text NEVER collides with the [X] checkbox or card borders!
    pad_r = 28.0
    if show_checkbox:
        bx, bs = x0 + 34.0, 56.0
        by = -bs * 0.5 + 4.0
        _rounded_rect(ctx, bx, by, bs, bs, 8)
        ctx.set_source_rgb(1.0, 1.0, 1.0)
        ctx.fill_preserve()
        ctx.set_source_rgb(*hex2rgb(INK))
        ctx.set_line_width(3.8)
        ctx.stroke()

        if check_progress > 0:
            ctx.set_source_rgb(*hex2rgb(accent))
            ctx.set_line_width(7.0)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            p1 = min(1.0, check_progress * 2.0)
            p2 = max(0.0, min(1.0, (check_progress - 0.5) * 2.0))
            if p1 > 0:
                ctx.move_to(bx + 11, by + 11)
                ctx.line_to(bx + 11 + 34 * p1, by + 11 + 34 * p1)
                ctx.stroke()
            if p2 > 0:
                ctx.move_to(bx + 45, by + 11)
                ctx.line_to(bx + 45 - 34 * p2, by + 11 + 34 * p2)
                ctx.stroke()

        content_left = bx + bs + 24.0
    else:
        content_left = x0 + 28.0

    content_right = x0 + width - pad_r
    avail_w = max(120.0, content_right - content_left)
    text_cx = 0.5 * (content_left + content_right)

    # Auto-fitted Gmarket Sans Bold headline + subline strictly inside [content_left, content_right]
    h_size = fit_font_size(headline, "gmarket_bold", max_width=avail_w, start_size=headline_size, min_size=22)
    hy = -16 if subline else 4
    paint_text(
        ctx,
        headline,
        text_cx,
        hy,
        anchor="center",
        family="gmarket_bold",
        size=h_size,
        fill=CHARCOAL,
        shadow_alpha=0,
    )
    if subline:
        s_size = fit_font_size(subline, "gmarket_medium", max_width=avail_w, start_size=28, min_size=17)
        paint_text(
            ctx,
            subline,
            text_cx,
            38,
            anchor="center",
            family="gmarket_medium",
            size=s_size,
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
    """3 ballot papers popping in with energetic squash-bounce and progressive red X marks."""
    if alpha <= 0.01 or progress <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy)
    ctx.push_group()

    bw, bh, gap = 94.0, 114.0, 30.0
    total_w = total * bw + (total - 1) * gap
    x_start = -total_w * 0.5

    for i in range(total):
        appear = E.clamp(progress * 3.0 - i * 0.22)
        if appear <= 0.01:
            continue
        bx = x_start + i * (bw + gap) + bw * 0.5
        sc = E.out_back(appear, s=1.8)
        dy = (1.0 - appear) * 24.0

        ctx.save()
        ctx.translate(bx, dy)
        ctx.scale(sc, sc)

        _rounded_rect(ctx, -bw * 0.5, -bh * 0.5 + 8, bw, bh, 8)
        ctx.set_source_rgba(0.03, 0.05, 0.09, 0.38 * appear)
        ctx.fill()

        _rounded_rect(ctx, -bw * 0.5, -bh * 0.5, bw, bh, 8)
        ctx.set_source_rgb(*hex2rgb(CREAM_BG))
        ctx.fill_preserve()
        ctx.set_source_rgb(*hex2rgb(INK))
        ctx.set_line_width(3.0)
        ctx.stroke()

        ctx.set_source_rgb(*hex2rgb("#9C9586"))
        ctx.set_line_width(3.4)
        ctx.move_to(-bw * 0.5 + 16, -bh * 0.5 + 20); ctx.line_to(bw * 0.5 - 16, -bh * 0.5 + 20); ctx.stroke()
        ctx.move_to(-bw * 0.5 + 16, -bh * 0.5 + 32); ctx.line_to(bw * 0.5 - 32, -bh * 0.5 + 32); ctx.stroke()

        cb_s = 44.0
        cb_x, cb_y = -cb_s * 0.5, -bh * 0.5 + 50
        _rounded_rect(ctx, cb_x, cb_y, cb_s, cb_s, 5)
        ctx.set_source_rgb(1, 1, 1)
        ctx.fill_preserve()
        ctx.set_source_rgb(*hex2rgb(INK))
        ctx.set_line_width(2.6)
        ctx.stroke()

        if i < checked:
            mark_p = E.clamp((progress - 0.32 - i * 0.16) / 0.24)
            if mark_p > 0:
                ctx.set_source_rgb(*hex2rgb(accent))
                ctx.set_line_width(6.2)
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                s1 = min(1.0, mark_p * 2.0)
                s2 = max(0.0, min(1.0, (mark_p - 0.5) * 2.0))
                if s1 > 0:
                    ctx.move_to(cb_x + 8, cb_y + 8)
                    ctx.line_to(cb_x + 8 + 28 * s1, cb_y + 8 + 28 * s1)
                    ctx.stroke()
                if s2 > 0:
                    ctx.move_to(cb_x + 36, cb_y + 8)
                    ctx.line_to(cb_x + 36 - 28 * s2, cb_y + 8 + 28 * s2)
                    ctx.stroke()
        ctx.restore()

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def _draw_human_silhouette(ctx: cairo.Context, x: float, y: float, r_g_b: tuple[float, float, float],
                           alpha: float = 1.0, scale: float = 1.0) -> None:
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    ctx.set_source_rgba(*r_g_b, alpha)
    ctx.arc(0, -14, 5.4, 0, 2 * math.pi)
    ctx.fill()
    ctx.new_path()
    ctx.arc(0, -1, 8.8, math.pi, 2 * math.pi)
    ctx.line_to(8.8, 13.5)
    ctx.line_to(-8.8, 13.5)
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
    active_color: str = "#FFD44C",
    inactive_color: str = "#8C98A8",
    alpha: float = 1.0,
) -> None:
    """Grid of human-silhouette pictograms popping on proportionally in signature Gold."""
    if alpha <= 0.01 or progress <= 0.01:
        return
    total = cols * rows
    exact_active = total * ratio * min(1.0, progress)
    sp_x, sp_y = 44.0, 50.0
    x0 = cx - (cols - 1) * sp_x * 0.5
    y0 = cy - (rows - 1) * sp_y * 0.5
    ac = hex2rgb(active_color)
    ic = hex2rgb(inactive_color)

    for idx in range(total):
        r = idx // cols
        c = idx % cols
        px = x0 + c * sp_x
        py = y0 + r * sp_y
        if idx < exact_active:
            pop = E.out_back(E.clamp(exact_active - idx), s=1.6)
            _draw_human_silhouette(ctx, px, py + 4, (0.04, 0.06, 0.10), alpha=0.50 * alpha, scale=1.18 * pop)
            _draw_human_silhouette(ctx, px, py, ac, alpha=0.98 * alpha, scale=1.18 * pop)
        else:
            _draw_human_silhouette(ctx, px, py, ic, alpha=0.45 * alpha, scale=0.98)


def multiplier_badge(
    ctx: cairo.Context,
    x: float,
    y: float,
    text: str = "× 3.6",
    scale: float = 1.0,
    alpha: float = 1.0,
    angle_deg: float = -4.0,
) -> None:
    """High-impact cream & gold editorial scale badge (Gmarket Sans Bold) for true-size comparisons."""
    if alpha <= 0.01 or scale <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(angle_deg))
    ctx.scale(scale, scale)
    ctx.push_group()

    w, h = max(220.0, len(text) * 40.0 + 64.0), 92.0
    _rounded_rect(ctx, -w * 0.5, -h * 0.5 + 8, w, h, 14)
    ctx.set_source_rgba(0.03, 0.05, 0.10, 0.48)
    ctx.fill()

    _rounded_rect(ctx, -w * 0.5, -h * 0.5, w, h, 14)
    ctx.set_source_rgb(*hex2rgb(EDITORIAL_GOLD))
    ctx.fill_preserve()
    ctx.set_source_rgb(*hex2rgb(INK))
    ctx.set_line_width(4.0)
    ctx.stroke()

    paint_text(
        ctx,
        text,
        0,
        2,
        anchor="center",
        family="gmarket_bold",
        size=54,
        fill=CHARCOAL,
        shadow_alpha=0,
    )
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def editorial_stamp(
    ctx: cairo.Context,
    cx: float,
    cy: float,
    text: str = "기각",
    progress: float = 1.0,
    color: str = EDITORIAL_RED,
    angle_deg: float = -10.0,
    alpha: float = 1.0,
) -> None:
    """High-energy slamming documentary ink stamp with overshoot & radial impact bursts."""
    if progress <= 0.01 or alpha <= 0.01:
        return
    p = E.clamp(progress)
    # Hard slam 2.1 -> 0.94 -> 1.0
    if p < 0.72:
        u = p / 0.72
        s = 2.10 - 1.16 * (u * u * u)
    else:
        u = (p - 0.72) / 0.28
        s = 0.94 + 0.06 * E.out_cubic(u)
    a = min(1.0, p * 2.5) * alpha

    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(math.radians(angle_deg))
    ctx.scale(s, s)
    ctx.push_group()

    w, h = max(230.0, len(text) * 74.0 + 78.0), 112.0

    # Impact burst lines on landing!
    if p >= 0.65:
        imp = E.clamp((p - 0.65) / 0.35)
        ctx.set_source_rgba(*hex2rgb(color), (1.0 - imp) * 0.85)
        ctx.set_line_width(4.5)
        for sx_d in (-1, 1):
            for sy_d in (-1, 1):
                bx, by = sx_d * (w * 0.5 + 8 + imp * 16), sy_d * (h * 0.5 + 8 + imp * 14)
                ctx.move_to(bx, by)
                ctx.line_to(bx + sx_d * 20, by + sy_d * 16)
                ctx.stroke()

    _rounded_rect(ctx, -w * 0.5, -h * 0.5, w, h, 10)
    ctx.set_source_rgba(*hex2rgb(CREAM_BG), 0.94)
    ctx.fill_preserve()
    ctx.set_source_rgb(*hex2rgb(color))
    ctx.set_line_width(8.0)
    ctx.stroke()

    _rounded_rect(ctx, -w * 0.5 + 10, -h * 0.5 + 10, w - 20, h - 20, 5)
    ctx.set_source_rgb(*hex2rgb(color))
    ctx.set_line_width(2.5)
    ctx.stroke()

    r, g, b = hex2rgb(color)
    paint_text(
        ctx,
        text,
        0,
        2,
        anchor="center",
        family="gmarket_bold",
        size=64,
        fill=(int(r * 255), int(g * 255), int(b * 255), 255),
        shadow_alpha=0,
    )
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)
    ctx.restore()


def trend_chart_card(
    ctx: cairo.Context,
    cx: float,
    cy: float,
    points: list[tuple[str, float]],
    title: str = "수도권 인구 비중",
    threshold: float | None = 50.0,
    threshold_label: str = "50% 돌파",
    progress: float = 1.0,
    width: float = 470.0,
    height: float = 250.0,
    accent: str = EDITORIAL_RED,
    scale: float = 1.0,
    alpha: float = 1.0,
) -> None:
    """Crisp editorial cream-paper line chart with animated progressive stroke and milestone dot callouts."""
    if alpha <= 0.01 or scale <= 0.01 or not points:
        return
    p = E.clamp(progress)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)
    ctx.push_group()

    x0, y0 = -width * 0.5, -height * 0.5
    # Paper shadow
    for off, sa in ((12, 0.16), (6, 0.24)):
        _rounded_rect(ctx, x0, y0 + off, width, height, 14)
        ctx.set_source_rgba(0.03, 0.05, 0.10, sa)
        ctx.fill()

    # Cream card body
    _rounded_rect(ctx, x0, y0, width, height, 14)
    ctx.set_source_rgb(*hex2rgb(CREAM_BG))
    ctx.fill_preserve()
    ctx.set_source_rgb(*hex2rgb(INK))
    ctx.set_line_width(3.2)
    ctx.stroke()

    # Top accent bar & title
    ctx.set_source_rgb(*hex2rgb(accent))
    ctx.rectangle(x0 + 18, y0 + 2, width - 36, 6)
    ctx.fill()
    paint_text(
        ctx, title, 0, y0 + 34, anchor="center",
        family="gmarket_bold", size=27, fill=CHARCOAL, shadow_alpha=0,
    )

    # Plot area bounds
    pl = x0 + 52
    pr = x0 + width - 52
    pt = y0 + 76
    pb = y0 + height - 48
    vals = [v for _, v in points]
    vmin = min(vals + ([threshold] if threshold is not None else [])) - 0.5
    vmax = max(vals + ([threshold] if threshold is not None else [])) + 0.4
    vspan = max(0.5, vmax - vmin)

    def _xy(idx: int, val: float) -> tuple[float, float]:
        fx = idx / max(1, len(points) - 1)
        fy = (val - vmin) / vspan
        return pl + fx * (pr - pl), pb - fy * (pb - pt)

    # Subtle baseline + dashed threshold line (e.g. 50.0% line)
    if threshold is not None:
        _, ty = _xy(0, threshold)
        ctx.save()
        ctx.set_source_rgba(*hex2rgb("#8B7E6A"), 0.72)
        ctx.set_line_width(2.0)
        ctx.set_dash([7, 5])
        ctx.move_to(pl - 12, ty)
        ctx.line_to(pr + 12, ty)
        ctx.stroke()
        ctx.restore()
        paint_text(
            ctx, threshold_label, pr + 6, ty - 14, anchor="right",
            family="gmarket_medium", size=18, fill=MUTED_INK, shadow_alpha=0,
        )

    coords = [_xy(i, v) for i, (_, v) in enumerate(points)]
    # Draw progressive filled area + bold crimson curve
    n_seg = max(1, len(coords) - 1)
    prog_f = p * n_seg
    drawn: list[tuple[float, float]] = [coords[0]]
    for i in range(n_seg):
        if prog_f >= i + 1:
            drawn.append(coords[i + 1])
        elif prog_f > i:
            u = prog_f - i
            x_m = coords[i][0] + (coords[i + 1][0] - coords[i][0]) * u
            y_m = coords[i][1] + (coords[i + 1][1] - coords[i][1]) * u
            drawn.append((x_m, y_m))

    if len(drawn) >= 2:
        r, g, b = hex2rgb(accent)
        # Soft shaded fill under curve
        ctx.new_path()
        ctx.move_to(drawn[0][0], pb)
        for dx, dy in drawn:
            ctx.line_to(dx, dy)
        ctx.line_to(drawn[-1][0], pb)
        ctx.close_path()
        ctx.set_source_rgba(r, g, b, 0.16)
        ctx.fill()

        # Bold curve stroke
        ctx.new_path()
        ctx.move_to(drawn[0][0], drawn[0][1])
        for dx, dy in drawn[1:]:
            ctx.line_to(dx, dy)
        ctx.set_source_rgb(r, g, b)
        ctx.set_line_width(6.0)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()

    # Dots, year labels, and bold value callouts for first & last milestones
    for i, (lbl, val) in enumerate(points):
        if i / n_seg > p + 0.02:
            continue
        dx, dy = coords[i]
        is_end = (i == 0 or i == len(points) - 1)
        rad = 9.0 if is_end else 5.5
        ctx.new_path()
        ctx.arc(dx, dy, rad, 0, 2 * math.pi)
        ctx.set_source_rgb(*hex2rgb(accent if is_end else "#5A6270"))
        ctx.fill_preserve()
        ctx.set_source_rgb(1, 1, 1)
        ctx.set_line_width(2.5)
        ctx.stroke()

        if is_end:
            paint_text(
                ctx, lbl, dx, pb + 22, anchor="center",
                family="gmarket_bold", size=22, fill=CHARCOAL, shadow_alpha=0,
            )
            paint_text(
                ctx, f"{val:.1f}%", dx, dy - 26, anchor="center",
                family="gmarket_bold", size=28 if i == len(points) - 1 else 23,
                fill=(214, 56, 48, 255) if i == len(points) - 1 else CHARCOAL,
                shadow_alpha=0,
            )

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def pillar_3d(
    ctx: cairo.Context,
    x: float,
    y: float,
    height_px: float,
    width_px: float = 54.0,
    depth_px: float = 20.0,
    color: str = EDITORIAL_RED,
    progress: float = 1.0,
    label: str = "",
    value_text: str = "",
    rank_text: str = "",
    alpha: float = 1.0,
    glow: bool = True,
    value_y_min: float = 210.0,
) -> None:
    """Extruded 3D vertical map column with shaded front/side/top faces, base pulse ring, and floating Gmarket callout."""
    if alpha <= 0.01 or progress <= 0.01:
        return
    p = E.clamp(progress)
    h = max(4.0, height_px * p)
    w = width_px
    dx = depth_px
    dy = -depth_px * 0.55

    r, g, b = hex2rgb(color)
    r_top, g_top, b_top = min(1.0, r * 1.28 + 0.16), min(1.0, g * 1.28 + 0.16), min(1.0, b * 1.28 + 0.16)
    r_side, g_side, b_side = r * 0.56, g * 0.56, b * 0.56

    ctx.save()
    ctx.push_group()

    # Glowing tactical base ring on the map
    if glow:
        rad_g = cairo.RadialGradient(x, y, 2.0, x, y, w * 1.35)
        rad_g.add_color_stop_rgba(0.0, r_top, g_top, b_top, 0.85)
        rad_g.add_color_stop_rgba(0.55, r, g, b, 0.35)
        rad_g.add_color_stop_rgba(1.0, r, g, b, 0.0)
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(1.0, 0.45)
        ctx.set_source(rad_g)
        ctx.arc(0, 0, w * 1.35, 0, 2 * math.pi)
        ctx.fill()
        ctx.restore()

    x0 = x - w * 0.5
    x1 = x + w * 0.5
    y_top = y - h

    # Front face (vertical gradient for metallic 3D depth)
    fg = cairo.LinearGradient(x0, y_top, x0, y)
    fg.add_color_stop_rgb(0.0, r_top, g_top, b_top)
    fg.add_color_stop_rgb(0.28, r, g, b)
    fg.add_color_stop_rgb(1.0, r * 0.65, g * 0.65, b * 0.65)
    ctx.new_path()
    ctx.rectangle(x0, y_top, w, h)
    ctx.set_source(fg)
    ctx.fill_preserve()
    ctx.set_source_rgb(*hex2rgb(INK))
    ctx.set_line_width(2.6)
    ctx.stroke()

    # Right 3D extruded face
    ctx.new_path()
    ctx.move_to(x1, y_top)
    ctx.line_to(x1 + dx, y_top + dy)
    ctx.line_to(x1 + dx, y + dy)
    ctx.line_to(x1, y)
    ctx.close_path()
    ctx.set_source_rgb(r_side, g_side, b_side)
    ctx.fill_preserve()
    ctx.set_source_rgb(*hex2rgb(INK))
    ctx.set_line_width(2.4)
    ctx.stroke()

    # Top isometric diamond cap (bright specular highlight)
    ctx.new_path()
    ctx.move_to(x0, y_top)
    ctx.line_to(x0 + dx, y_top + dy)
    ctx.line_to(x1 + dx, y_top + dy)
    ctx.line_to(x1, y_top)
    ctx.close_path()
    ctx.set_source_rgb(r_top, g_top, b_top)
    ctx.fill_preserve()
    ctx.set_source_rgb(*hex2rgb(INK))
    ctx.set_line_width(2.4)
    ctx.stroke()

    # Floating value + rank badge (clamped inside top safe zone even if pillar breaks through ceiling!)
    cap_y = max(value_y_min, y_top - 36.0)
    if value_text:
        paint_text(
            ctx, value_text, x + dx * 0.4, cap_y, anchor="center",
            family="gmarket_bold", size=44, fill=(255, 224, 96, 255),
            stroke_width=7, stroke_fill=(14, 18, 26, 250),
        )
    if rank_text:
        paint_text(
            ctx, rank_text, x + dx * 0.4, cap_y - 46.0, anchor="center",
            family="gmarket_bold", size=30, fill=(255, 255, 255, 255),
            stroke_width=6, stroke_fill=(14, 18, 26, 245),
        )
    if label:
        paint_text(
            ctx, label, x, y + 32.0, anchor="center",
            family="gmarket_bold", size=34, fill=(255, 255, 255, 255),
            stroke_width=6, stroke_fill=(14, 18, 26, 245),
        )

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def ratio_clash_bars(
    ctx: cairo.Context,
    cx: float,
    cy: float,
    left_label: str,
    left_value: str,
    left_ratio: float,
    right_label: str,
    right_value: str,
    right_ratio: float,
    title: str = "압도적 격차 비교",
    badge_text: str = "6배 차이!",
    progress: float = 1.0,
    width: float = 760.0,
    height: float = 470.0,
    left_color: str = EDITORIAL_RED,
    right_color: str = "#6B788A",
    scale: float = 1.0,
    alpha: float = 1.0,
) -> None:
    """Dramatic editorial side-by-side 3D bar showdown card (e.g., USA+RUS 10,462 vs Other 7 Nations 1,725)."""
    if alpha <= 0.01 or scale <= 0.01:
        return
    p = E.clamp(progress)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)
    ctx.push_group()

    # Dark tactical glass-free matte slate panel with archival cream border
    _rounded_rect(ctx, -width * 0.5, -height * 0.5 + 14, width, height, 22)
    ctx.set_source_rgba(0.02, 0.03, 0.06, 0.62)
    ctx.fill()

    _rounded_rect(ctx, -width * 0.5, -height * 0.5, width, height, 22)
    ctx.set_source_rgba(0.08, 0.11, 0.17, 0.94)
    ctx.fill_preserve()
    ctx.set_source_rgb(*hex2rgb(CREAM_BG))
    ctx.set_line_width(5.5)
    ctx.stroke()

    paint_text(
        ctx, title, 0, -height * 0.5 + 38, anchor="center",
        family="gmarket_bold", size=34, fill=(255, 255, 255, 255), shadow_alpha=0,
    )

    base_y = height * 0.5 - 78.0
    max_bar_h = height - 255.0

    # Baseline rule
    ctx.set_source_rgba(0.85, 0.90, 0.96, 0.30)
    ctx.set_line_width(2.5)
    ctx.move_to(-width * 0.42, base_y)
    ctx.line_to(width * 0.42, base_y)
    ctx.stroke()

    # Left towering 3D bar
    lx = -width * 0.22
    lh = max_bar_h * E.clamp(left_ratio)
    pillar_3d(
        ctx, lx, base_y, lh, width_px=120.0, depth_px=24.0,
        color=left_color, progress=E.out_cubic(p),
        label=left_label, value_text=left_value, alpha=1.0, glow=True, value_y_min=-height * 0.5 + 115.0,
    )

    # Right tiny 3D bar
    rx = width * 0.22
    rh = max(18.0, max_bar_h * E.clamp(right_ratio))
    pillar_3d(
        ctx, rx, base_y, rh, width_px=120.0, depth_px=24.0,
        color=right_color, progress=E.out_cubic(E.clamp((p - 0.15) / 0.85)),
        label=right_label, value_text=right_value, alpha=1.0, glow=False, value_y_min=-height * 0.5 + 90.0,
    )

    # Multiplier clash badge in the empty space above the smaller bar!
    bp = E.out_back(E.clamp((p - 0.45) / 0.55), s=1.6)
    if bp > 0.01 and badge_text:
        multiplier_badge(ctx, rx, base_y - rh - 125.0, text=badge_text, scale=bp * 0.92, alpha=1.0, angle_deg=-6.0)

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()

