"""Atlas Shorts Editorial Brand Identity & Shorts Safe-Zone UI/UX System.

Provides consistent visual identity across all episodes without turning the map
into a cluttered HUD/dashboard:
- Signature editorial palette tokens (Archival Cream, Deep Ink, Gold, Crimson)
- Centered editorial chapter/series header pill & subtle beat progress bar
- High-CTR 3-way-aligned opening hook banner (Gmarket Sans Bold, 2 lines, centered)
- Debate/opinion CTA card for high comment engagement (no begging CTAs)
- Shorts safe-zone constants (top >= 120px, bottom <= 1460px, right margin >= 135px)
"""
from __future__ import annotations

import math
import cairo

from .canvas import hex2rgb
from .typography import fit_font_size, measure_text_width, paint_text

# -------------------------------------------------------------- Brand Color Tokens
INK = "#141821"
INK_RGBA = (20, 24, 33, 255)
CREAM = "#F7F3E9"
CREAM_BORDER = "#D4CBB8"
GOLD = "#F5BE38"
GOLD_RGBA = (255, 212, 76, 255)
CRIMSON = "#D63830"
CRIMSON_RGBA = (255, 92, 88, 255)
OCEAN_DIM = "#0B1626"
EMERALD = "#3E885B"
SLATE_MUTED = (88, 94, 106, 255)
WHITE_RGBA = (255, 255, 255, 255)

# -------------------------------------------------------------- Shorts 9:16 Safe Zones (1080x1920, SSOT)
SAFE_TOP = 275     # Below mobile YouTube Shorts top bar (<, search, ..., sound)
SAFE_BOTTOM = 1460 # Leaves bottom ~24% strictly clear for YouTube Shorts caption/title/channel UI
SAFE_LEFT = 62
SAFE_RIGHT = 920   # Leaves right ~15% strictly clear for Like/Comment/Share/Remix column
SAFE_CENTER_X = 540


def _rounded_rect(ctx: cairo.Context, x: float, y: float, w: float, h: float, r: float) -> None:
    r = min(r, w * 0.5, h * 0.5)
    ctx.new_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def progress_bar(
    ctx: cairo.Context,
    progress: float,
    W: int = 1080,
    y: float = 114.0,
    beat_marks: list[float] | None = None,
    accent: str = GOLD,
    alpha: float = 0.92,
) -> None:
    """Refined editorial story progress line in the top safe area with optional beat ticks."""
    if alpha <= 0.01:
        return
    p = max(0.0, min(1.0, progress))
    bar_w = W - 160.0
    x0 = (W - bar_w) * 0.5
    h = 7.0

    ctx.save()
    # Translucent dark track
    _rounded_rect(ctx, x0, y, bar_w, h, h * 0.5)
    ctx.set_source_rgba(0.05, 0.08, 0.14, 0.52 * alpha)
    ctx.fill()
    # Subtle cream rim
    _rounded_rect(ctx, x0, y, bar_w, h, h * 0.5)
    ctx.set_source_rgba(0.97, 0.95, 0.91, 0.22 * alpha)
    ctx.set_line_width(1.2)
    ctx.stroke()

    # Filled gold progress
    fill_w = max(h, bar_w * p)
    if p > 0.002:
        _rounded_rect(ctx, x0, y, fill_w, h, h * 0.5)
        ctx.set_source_rgba(*hex2rgb(accent), 0.96 * alpha)
        ctx.fill()

    # Optional story beat ticks
    if beat_marks:
        for bm in beat_marks:
            if 0.02 < bm < 0.98:
                tx = x0 + bar_w * bm
                ctx.set_source_rgba(0.07, 0.10, 0.16, 0.85 * alpha)
                ctx.rectangle(tx - 1.5, y - 1, 3.0, h + 2)
                ctx.fill()
    ctx.restore()


def chapter_pill(
    ctx: cairo.Context,
    label: str,
    series: str = "ATLAS GEO",
    W: int = 1080,
    y: float = 166.0,
    accent: str = GOLD,
    scale: float = 1.0,
    alpha: float = 1.0,
) -> None:
    """Centered top editorial brand pill showing channel/series tag + current story beat."""
    if alpha <= 0.01 or scale <= 0.01 or not label:
        return
    full_text = f"{series}  ·  {label}" if series else label
    # Estimate width generously for Korean Gmarket Sans Bold 26px
    est_w = max(280.0, min(W - 180.0, len(full_text) * 20.5 + 88.0))
    h = 52.0

    ctx.save()
    ctx.translate(W * 0.5, y)
    ctx.scale(scale, scale)
    ctx.push_group()

    # Soft shadow
    _rounded_rect(ctx, -est_w * 0.5, -h * 0.5 + 4, est_w, h, h * 0.5)
    ctx.set_source_rgba(0.03, 0.05, 0.09, 0.42)
    ctx.fill()

    # Deep ink translucent capsule
    _rounded_rect(ctx, -est_w * 0.5, -h * 0.5, est_w, h, h * 0.5)
    ctx.set_source_rgba(0.08, 0.10, 0.15, 0.86)
    ctx.fill_preserve()
    ctx.set_source_rgba(*hex2rgb(CREAM), 0.34)
    ctx.set_line_width(2.0)
    ctx.stroke()

    # Left accent dot
    dot_x = -est_w * 0.5 + 26.0
    ctx.set_source_rgb(*hex2rgb(accent))
    ctx.arc(dot_x, 0, 6.5, 0, 2 * math.pi)
    ctx.fill()

    paint_text(
        ctx,
        full_text,
        8.0,
        1.0,
        anchor="center",
        family="gmarket_bold",
        size=25,
        fill=(248, 245, 237, 255),
        shadow_alpha=0,
    )

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def hook_banner(
    ctx: cairo.Context,
    line1: str,
    line2: str = "",
    kicker: str = "",
    W: int = 1080,
    y: float = 415.0,
    scale: float = 1.0,
    alpha: float = 1.0,
    accent: str = GOLD,
    kicker_bg: str = CRIMSON,
    t: float = 0.0,
) -> None:
    """High-CTR centered 0~2.5s opening hook banner (Gmarket Sans Bold, <=2 lines, 8-12 chars/line).

    Implements the 3-way aligned hook (Visual + Spoken + Centered Big Text) from docs/HOOKS_RETENTION.md.
    """
    if alpha <= 0.01 or scale <= 0.01 or not line1:
        return

    # Subtle rhythmic micro-pulse to stop the scroll
    pulse = 1.0 + 0.018 * math.sin(t * 7.5) if t > 0 else 1.0

    ctx.save()
    ctx.translate(W * 0.5, y)
    ctx.scale(scale * pulse, scale * pulse)
    ctx.push_group()

    # Optional punchy kicker badge above hook headline (auto-measured width!)
    if kicker:
        k_size = fit_font_size(kicker, "gmarket_bold", max_width=W - 240.0, start_size=30, min_size=18)
        kw = min(W - 160.0, max(180.0, measure_text_width(kicker, "gmarket_bold", k_size) + 60.0))
        kh = 52.0
        ky = -112.0 if line2 else -80.0
        _rounded_rect(ctx, -kw * 0.5, ky - kh * 0.5 + 5, kw, kh, 10)
        ctx.set_source_rgba(0.04, 0.05, 0.09, 0.48)
        ctx.fill()
        _rounded_rect(ctx, -kw * 0.5, ky - kh * 0.5, kw, kh, 10)
        ctx.set_source_rgb(*hex2rgb(kicker_bg))
        ctx.fill_preserve()
        ctx.set_source_rgb(*hex2rgb(CREAM))
        ctx.set_line_width(2.6)
        ctx.stroke()
        paint_text(
            ctx,
            kicker,
            0,
            ky + 1,
            anchor="center",
            family="gmarket_bold",
            size=k_size,
            fill=WHITE_RGBA,
            shadow_alpha=0,
        )

    # Line 1: Huge centered Gmarket Sans Bold white with guaranteed horizontal safe margin
    l1_size = fit_font_size(line1, "gmarket_bold", max_width=W - 150.0, start_size=82, min_size=42)
    l1_y = -28.0 if line2 else 0.0
    paint_text(
        ctx,
        line1,
        0,
        l1_y,
        anchor="center",
        family="gmarket_bold",
        size=l1_size,
        fill=WHITE_RGBA,
        stroke_width=9,
        stroke_fill=(14, 18, 26, 245),
        shadow_offset=(0, 8),
        shadow_blur=14,
        shadow_alpha=215,
    )

    # Line 2: Signature Gold punchline with auto-fit width + measured underline bar
    if line2:
        r, g, b = hex2rgb(accent)
        accent_rgba = (int(r * 255), int(g * 255), int(b * 255), 255)
        l2_size = fit_font_size(line2, "gmarket_bold", max_width=W - 140.0, start_size=88, min_size=44)
        paint_text(
            ctx,
            line2,
            0,
            66.0,
            anchor="center",
            family="gmarket_bold",
            size=l2_size,
            fill=accent_rgba,
            stroke_width=10,
            stroke_fill=(14, 18, 26, 248),
            shadow_offset=(0, 9),
            shadow_blur=16,
            shadow_alpha=220,
        )
        # Editorial underline accent matched to measured text width
        l2_tw = measure_text_width(line2, "gmarket_bold", l2_size)
        ul_w = min(W - 180.0, max(220.0, l2_tw * 0.92))
        _rounded_rect(ctx, -ul_w * 0.5, 118.0, ul_w, 8.0, 4.0)
        ctx.set_source_rgb(r, g, b)
        ctx.fill()

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def cta_question_card(
    ctx: cairo.Context,
    question: str,
    option_a: str = "찬성",
    option_b: str = "반대",
    kicker: str = "여러분의 선택은?",
    W: int = 1080,
    y: float = 1090.0,
    scale: float = 1.0,
    alpha: float = 1.0,
    t: float = 0.0,
) -> None:
    """High-engagement centered opinion/debate CTA card with guaranteed text auto-fit padding."""
    if alpha <= 0.01 or scale <= 0.01 or not question:
        return
    card_w, card_h = 740.0, 248.0

    ctx.save()
    ctx.translate(W * 0.5, y)
    ctx.scale(scale, scale)
    ctx.push_group()

    x0, y0 = -card_w * 0.5, -card_h * 0.5
    # Layered paper shadow
    for off, a in ((16, 0.16), (8, 0.24)):
        _rounded_rect(ctx, x0, y0 + off, card_w, card_h, 16)
        ctx.set_source_rgba(0.03, 0.05, 0.10, a)
        ctx.fill()

    # Cream card base
    _rounded_rect(ctx, x0, y0, card_w, card_h, 16)
    ctx.set_source_rgb(*hex2rgb(CREAM))
    ctx.fill_preserve()
    ctx.set_source_rgb(*hex2rgb(INK))
    ctx.set_line_width(3.6)
    ctx.stroke()

    # Top centered pill badge (auto-measured width!)
    k_size = fit_font_size(kicker, "gmarket_bold", max_width=card_w - 140.0, start_size=26, min_size=16)
    pw = min(card_w - 80.0, max(200.0, measure_text_width(kicker, "gmarket_bold", k_size) + 64.0))
    ph = 46.0
    _rounded_rect(ctx, -pw * 0.5, y0 - ph * 0.5, pw, ph, ph * 0.5)
    ctx.set_source_rgb(*hex2rgb(CRIMSON))
    ctx.fill_preserve()
    ctx.set_source_rgb(*hex2rgb(INK))
    ctx.set_line_width(2.6)
    ctx.stroke()
    paint_text(
        ctx,
        kicker,
        0,
        y0 + 1,
        anchor="center",
        family="gmarket_bold",
        size=k_size,
        fill=WHITE_RGBA,
        shadow_alpha=0,
    )

    # Main debate question (auto-fitted cleanly inside card width with generous margin!)
    q_size = fit_font_size(question, "gmarket_bold", max_width=card_w - 68.0, start_size=42, min_size=22)
    paint_text(
        ctx,
        question,
        0,
        -24,
        anchor="center",
        family="gmarket_bold",
        size=q_size,
        fill=INK_RGBA,
        shadow_alpha=0,
        line_spacing=10,
    )

    # Two animated choice chips (A vs B) — widen slightly to 292px & auto-fit font so text NEVER touches edges!
    pulse_a = 1.0 + 0.035 * max(0.0, math.sin(t * 5.0))
    pulse_b = 1.0 + 0.035 * max(0.0, -math.sin(t * 5.0))
    cw, ch = 292.0, 64.0
    # Use a balanced uniform size across both pills so A and B feel visually harmonious!
    opt_max_w = cw - 40.0
    opt_size = min(
        fit_font_size(option_a, "gmarket_bold", max_width=opt_max_w, start_size=30, min_size=17),
        fit_font_size(option_b, "gmarket_bold", max_width=opt_max_w, start_size=30, min_size=17),
    )
    for cx_opt, lbl, bg_hex, sc in (
        (-182.0, option_a, EMERALD, pulse_a),
        (182.0, option_b, CRIMSON, pulse_b),
    ):
        ctx.save()
        ctx.translate(cx_opt, 64.0)
        ctx.scale(sc, sc)
        _rounded_rect(ctx, -cw * 0.5, -ch * 0.5 + 4, cw, ch, 12)
        ctx.set_source_rgba(0.04, 0.06, 0.10, 0.25)
        ctx.fill()
        _rounded_rect(ctx, -cw * 0.5, -ch * 0.5, cw, ch, 12)
        ctx.set_source_rgb(*hex2rgb(bg_hex))
        ctx.fill_preserve()
        ctx.set_source_rgb(*hex2rgb(INK))
        ctx.set_line_width(2.8)
        ctx.stroke()
        paint_text(
            ctx,
            lbl,
            0,
            1,
            anchor="center",
            family="gmarket_bold",
            size=opt_size,
            fill=WHITE_RGBA,
            shadow_alpha=0,
        )
        ctx.restore()

    # VS center circle
    ctx.set_source_rgb(*hex2rgb(INK))
    ctx.arc(0, 64.0, 26.0, 0, 2 * math.pi)
    ctx.fill()
    paint_text(
        ctx,
        "VS",
        0,
        65.0,
        anchor="center",
        family="gmarket_bold",
        size=22,
        fill=GOLD_RGBA,
        shadow_alpha=0,
    )

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()
