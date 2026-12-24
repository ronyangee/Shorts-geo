"""2D editorial cartoon vector sprites (PyCairo) with crisp dark ink outlines & soft flat colors.

Implements Section 3 of docs/STYLE_GUIDE.md:
- Characters (2.5-head-tall stylized citizens, voters, miners, officials)
- Buildings & props: Polling Place, Smoking Factory, Gold Mine Tower, Coastal Steamship,
  Red/White Striped Border Barrier, Stacked Banknotes, Flying Ballot Paper, Hook Question Mark.
"""
from __future__ import annotations

import math
import cairo

from .canvas import hex2rgb
from .typography import paint_text

INK = hex2rgb("#1E222A")


def _ground_shadow(ctx: cairo.Context, rx: float, ry: float, y: float = 0.0, alpha: float = 0.32) -> None:
    ctx.save()
    ctx.translate(0, y)
    ctx.scale(rx, ry)
    ctx.set_source_rgba(0.05, 0.07, 0.11, alpha)
    ctx.arc(0, 0, 1.0, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()


def _fill_ink(ctx: cairo.Context, hex_color: str, line_w: float = 2.8) -> None:
    ctx.set_source_rgb(*hex2rgb(hex_color))
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(line_w)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()


def _rounded_rect(ctx: cairo.Context, x: float, y: float, w: float, h: float, r: float) -> None:
    r = min(r, w * 0.5, h * 0.5)
    ctx.new_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


# -------------------------------------------------------------- 1. Character sprite (2.5-head-tall)
def person(
    ctx: cairo.Context,
    x: float,
    y: float,
    scale: float = 1.0,
    role: str = "citizen",
    facing: int = 1,
    alpha: float = 1.0,
    bob: float = 0.0,
) -> None:
    """2.5-head-tall stylized period character anchored at feet (x, y).
    role: 'citizen' | 'voter' | 'miner' | 'official'
    """
    if scale <= 0.01 or alpha <= 0.01:
        return
    palettes = {
        "citizen": dict(coat="#4A6FA5", hat="#3C4654", skin="#F2CBA8", accent="#E8D8B8"),
        "voter": dict(coat="#B84B43", hat="#2E3540", skin="#F0C7A4", accent="#F6F3EB"),
        "miner": dict(coat="#9B6B43", hat="#C89B54", skin="#EBBF98", accent="#D8B25C"),
        "official": dict(coat="#35465E", hat="#1F242E", skin="#F3CCA9", accent="#D9A84E"),
    }
    pal = palettes.get(role, palettes["citizen"])

    ctx.save()
    ctx.translate(x, y)
    ctx.push_group()
    _ground_shadow(ctx, 22 * scale, 7 * scale, y=2 * scale, alpha=0.35)
    ctx.translate(0, -abs(bob) * 6.0 * scale)
    ctx.scale(scale * facing, scale)

    # Legs
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(6.5)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-7, -20); ctx.line_to(-8, -2); ctx.stroke()
    ctx.move_to(7, -20); ctx.line_to(8, -2); ctx.stroke()

    # Torso coat (rounded trapezoid)
    ctx.new_path()
    ctx.move_to(-16, -46)
    ctx.line_to(16, -46)
    ctx.line_to(19, -16)
    ctx.line_to(-19, -16)
    ctx.close_path()
    _fill_ink(ctx, pal["coat"], 2.8)

    # Collar / tie detail
    ctx.new_path()
    ctx.move_to(-5, -46); ctx.line_to(5, -46); ctx.line_to(0, -35); ctx.close_path()
    _fill_ink(ctx, pal["accent"], 1.8)

    # Head
    ctx.new_path()
    ctx.arc(0, -61, 15.5, 0, 2 * math.pi)
    _fill_ink(ctx, pal["skin"], 2.8)

    # Simple expressive eyes
    ctx.set_source_rgb(*INK)
    ctx.arc(4, -62, 2.1, 0, 2 * math.pi); ctx.fill()
    ctx.arc(10.5, -62, 2.1, 0, 2 * math.pi); ctx.fill()

    # Period hat
    if role == "miner":
        # Wide slouch/bush hat
        ctx.new_path()
        ctx.move_to(-24, -72); ctx.line_to(24, -72); ctx.line_to(18, -76); ctx.line_to(-18, -76); ctx.close_path()
        _fill_ink(ctx, pal["hat"], 2.4)
        ctx.new_path()
        ctx.arc(0, -74, 13, math.pi, 2 * math.pi)
        ctx.close_path()
        _fill_ink(ctx, pal["hat"], 2.4)
        # Small pickaxe over shoulder
        ctx.set_source_rgb(*hex2rgb("#6E4B2F"))
        ctx.set_line_width(3.4)
        ctx.move_to(14, -30); ctx.line_to(30, -56); ctx.stroke()
        ctx.set_source_rgb(*hex2rgb("#8D99A6"))
        ctx.set_line_width(4.0)
        ctx.move_to(21, -61); ctx.curve_to(30, -58, 35, -52, 37, -45); ctx.stroke()
    else:
        # 1930s fedora / flat brim hat
        _rounded_rect(ctx, -20, -76, 40, 5.5, 2.5)
        _fill_ink(ctx, pal["hat"], 2.4)
        _rounded_rect(ctx, -13, -87, 26, 12, 4)
        _fill_ink(ctx, pal["hat"], 2.4)
        # Hat ribbon
        ctx.set_source_rgb(*hex2rgb(pal["accent"]))
        ctx.rectangle(-12, -79, 24, 3.2)
        ctx.fill()

    # Voter holding a cream ballot card
    if role == "voter":
        ctx.save()
        ctx.translate(22, -39)
        ctx.rotate(-0.22)
        _rounded_rect(ctx, -7, -9, 14, 18, 2)
        _fill_ink(ctx, "#F6F3EB", 2.0)
        ctx.set_source_rgb(*hex2rgb("#B8292F"))
        ctx.set_line_width(2.0)
        ctx.move_to(-3, -3); ctx.line_to(3, 3); ctx.stroke()
        ctx.move_to(3, -3); ctx.line_to(-3, 3); ctx.stroke()
        ctx.restore()

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# -------------------------------------------------------------- 2. Polling Place Building
def polling_place(ctx: cairo.Context, x: float, y: float, scale: float = 1.0,
                  label: str = "POLLING PLACE", alpha: float = 1.0) -> None:
    """Editorial 2D flat-illustrated polling hall building anchored at base center (x, y)."""
    if scale <= 0.01 or alpha <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.push_group()
    _ground_shadow(ctx, 72 * scale, 14 * scale, y=4 * scale, alpha=0.35)
    ctx.scale(scale, scale)

    # Base steps
    _rounded_rect(ctx, -64, -10, 128, 12, 3)
    _fill_ink(ctx, "#D6CEC0", 2.6)

    # Main wall
    _rounded_rect(ctx, -56, -74, 112, 65, 3)
    _fill_ink(ctx, "#EFE9DC", 2.8)

    # Four subtle columns
    for cx_col in (-42, -22, 22, 42):
        ctx.rectangle(cx_col - 4, -68, 8, 56)
        _fill_ink(ctx, "#DFD6C5", 2.0)

    # Central double doorway
    _rounded_rect(ctx, -14, -46, 28, 37, 2)
    _fill_ink(ctx, "#4A5A6E", 2.4)
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(2.0)
    ctx.move_to(0, -46); ctx.line_to(0, -9); ctx.stroke()

    # Triangular classical pediment roof
    ctx.new_path()
    ctx.move_to(-68, -74)
    ctx.line_to(0, -108)
    ctx.line_to(68, -74)
    ctx.close_path()
    _fill_ink(ctx, "#9E423C", 2.8)

    # Crisp sign fascia board
    _rounded_rect(ctx, -60, -86, 120, 22, 3)
    _fill_ink(ctx, "#232B38", 2.4)
    paint_text(
        ctx,
        label,
        0,
        -75,
        anchor="center",
        family="sans_bold",
        size=13,
        fill=(248, 245, 236, 255),
        shadow_alpha=0,
    )

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# -------------------------------------------------------------- 3. Smoking Factory
def factory(ctx: cairo.Context, x: float, y: float, scale: float = 1.0, t: float = 0.0, alpha: float = 1.0) -> None:
    """2D flat-illustrated industrial factory with animated drifting smoke puffs."""
    if scale <= 0.01 or alpha <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.push_group()
    _ground_shadow(ctx, 68 * scale, 13 * scale, y=3 * scale, alpha=0.35)
    ctx.scale(scale, scale)

    # Animated smoke puffs behind chimney
    for i in range(4):
        phase = (t * 0.75 + i * 0.25) % 1.0
        sx = 34 + phase * 36 + math.sin(phase * 5.0) * 5
        sy = -98 - phase * 46
        sr = 8 + phase * 14
        ctx.set_source_rgba(0.86, 0.87, 0.89, (1.0 - phase) * 0.75)
        ctx.arc(sx, sy, sr, 0, 2 * math.pi)
        ctx.fill()

    # Tall brick chimney
    ctx.new_path()
    ctx.move_to(24, -96); ctx.line_to(40, -96); ctx.line_to(44, -20); ctx.line_to(20, -20); ctx.close_path()
    _fill_ink(ctx, "#7A4038", 2.6)
    ctx.rectangle(22, -98, 20, 6)
    _fill_ink(ctx, "#4A4E57", 2.2)

    # Sawtooth industrial hall
    ctx.new_path()
    ctx.move_to(-54, -4)
    ctx.line_to(-54, -56)
    ctx.line_to(-26, -72)
    ctx.line_to(-26, -56)
    ctx.line_to(2, -72)
    ctx.line_to(2, -56)
    ctx.line_to(30, -56)
    ctx.line_to(30, -4)
    ctx.close_path()
    _fill_ink(ctx, "#A85648", 2.8)

    # Warm glowing factory windows
    for wx in (-42, -20, 2):
        _rounded_rect(ctx, wx, -36, 14, 18, 2)
        _fill_ink(ctx, "#F3D37A", 2.0)

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# -------------------------------------------------------------- 4. Gold Mine Headframe Tower
def mine_tower(ctx: cairo.Context, x: float, y: float, scale: float = 1.0, t: float = 0.0, alpha: float = 1.0) -> None:
    """Editorial gold mine derrick/headframe tower with spinning wheel & golden nuggets."""
    if scale <= 0.01 or alpha <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.push_group()
    _ground_shadow(ctx, 56 * scale, 12 * scale, y=3 * scale, alpha=0.35)
    ctx.scale(scale, scale)

    # Timber A-frame truss
    ctx.set_source_rgb(*hex2rgb("#5E4430"))
    ctx.set_line_width(6.0)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-32, -4); ctx.line_to(-10, -86); ctx.stroke()
    ctx.move_to(24, -4); ctx.line_to(6, -86); ctx.stroke()
    ctx.move_to(-22, -42); ctx.line_to(16, -42); ctx.stroke()
    ctx.move_to(-15, -66); ctx.line_to(10, -66); ctx.stroke()
    ctx.set_line_width(3.0)
    ctx.move_to(-28, -16); ctx.line_to(14, -42); ctx.stroke()
    ctx.move_to(20, -16); ctx.line_to(-20, -42); ctx.stroke()
    # Cable to winch shed
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(2.4)
    ctx.move_to(8, -86); ctx.line_to(44, -22); ctx.stroke()

    # Rotating pulley wheel at top
    ctx.save()
    ctx.translate(-2, -88)
    ctx.rotate(t * 2.2)
    ctx.set_source_rgb(*hex2rgb("#E8B944"))
    ctx.arc(0, 0, 15, 0, 2 * math.pi)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(2.8)
    ctx.stroke()
    for a in range(4):
        ang = a * math.pi / 4
        ctx.move_to(-13 * math.cos(ang), -13 * math.sin(ang))
        ctx.line_to(13 * math.cos(ang), 13 * math.sin(ang))
        ctx.stroke()
    ctx.restore()

    # Gold ore cart at base
    ctx.new_path()
    ctx.move_to(-26, -24); ctx.line_to(16, -24); ctx.line_to(11, -8); ctx.line_to(-21, -8); ctx.close_path()
    _fill_ink(ctx, "#525B66", 2.4)
    # Gold nuggets mound
    for gx, gy, gr in ((-14, -26, 7), (-4, -30, 8.5), (6, -26, 6.5)):
        ctx.new_path()
        ctx.arc(gx, gy, gr, 0, 2 * math.pi)
        _fill_ink(ctx, "#F2C547", 2.0)
    # Cart wheels
    for wx in (-15, 5):
        ctx.new_path()
        ctx.arc(wx, -5, 5.5, 0, 2 * math.pi)
        _fill_ink(ctx, "#2B303A", 2.0)

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# -------------------------------------------------------------- 5. Coastal Steamship
def steamship(ctx: cairo.Context, x: float, y: float, scale: float = 1.0, t: float = 0.0,
              facing: int = 1, alpha: float = 1.0) -> None:
    """2D period coastal steamship with twin funnels, smoke, and subtle bobbing wake."""
    if scale <= 0.01 or alpha <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y + math.sin(t * 3.5) * 3.0 * scale)
    ctx.push_group()
    ctx.scale(scale * facing, scale)

    # Water wake line
    ctx.set_source_rgba(0.85, 0.92, 0.97, 0.65)
    ctx.set_line_width(3.0)
    ctx.move_to(-52, 6); ctx.line_to(48, 6); ctx.stroke()

    # Smoke puffs
    for i in range(3):
        ph = (t * 0.9 + i * 0.33) % 1.0
        ctx.set_source_rgba(0.92, 0.92, 0.90, (1.0 - ph) * 0.72)
        ctx.arc(-8 - ph * 34, -44 - ph * 22, 6 + ph * 8, 0, 2 * math.pi)
        ctx.fill()

    # Twin funnels
    for fx in (-12, 6):
        ctx.rectangle(fx, -44, 11, 22)
        _fill_ink(ctx, "#C85A3A", 2.2)
        ctx.rectangle(fx, -44, 11, 6)
        _fill_ink(ctx, "#232830", 1.8)

    # White cabin deck
    _rounded_rect(ctx, -26, -24, 52, 14, 3)
    _fill_ink(ctx, "#F4EFE4", 2.4)

    # Dark steel hull + red waterline
    ctx.new_path()
    ctx.move_to(-44, -12)
    ctx.line_to(48, -12)
    ctx.line_to(38, 4)
    ctx.line_to(-38, 4)
    ctx.close_path()
    _fill_ink(ctx, "#2C3848", 2.6)
    ctx.new_path()
    ctx.move_to(-40, -1); ctx.line_to(41, -1); ctx.line_to(38, 4); ctx.line_to(-38, 4); ctx.close_path()
    _fill_ink(ctx, "#B83A3A", 1.8)

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# -------------------------------------------------------------- 6. Red/White Border Barrier Gate
def border_barrier(ctx: cairo.Context, x: float, y: float, scale: float = 1.0,
                   open_p: float = 0.0, alpha: float = 1.0) -> None:
    """Red-and-white striped customs/border boom barrier gate."""
    if scale <= 0.01 or alpha <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.push_group()
    _ground_shadow(ctx, 56 * scale, 9 * scale, y=4 * scale, alpha=0.35)
    ctx.scale(scale, scale)

    # Pivoting striped boom arm
    ctx.save()
    ctx.translate(-34, -36)
    ctx.rotate(-open_p * math.radians(65.0))
    _rounded_rect(ctx, -6, -6, 98, 12, 4)
    ctx.save()
    ctx.clip_preserve()
    ctx.set_source_rgb(*hex2rgb("#F6F3EB"))
    ctx.paint()
    ctx.set_source_rgb(*hex2rgb("#C83232"))
    for sx in range(-4, 96, 22):
        ctx.new_path()
        ctx.move_to(sx, -8); ctx.line_to(sx + 11, -8); ctx.line_to(sx + 5, 10); ctx.line_to(sx - 6, 10); ctx.close_path()
        ctx.fill()
    ctx.restore()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(2.6)
    ctx.stroke()
    ctx.restore()

    # Left checkpoint post
    _rounded_rect(ctx, -44, -46, 20, 48, 4)
    _fill_ink(ctx, "#525C68", 2.6)
    ctx.new_path()
    ctx.arc(-34, -36, 5.5, 0, 2 * math.pi)
    _fill_ink(ctx, "#E5C158", 2.0)

    # Right rest fork
    _rounded_rect(ctx, 46, -34, 10, 36, 3)
    _fill_ink(ctx, "#525C68", 2.4)

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# -------------------------------------------------------------- 7. Stacked Banknotes
def money_stack(ctx: cairo.Context, x: float, y: float, scale: float = 1.0,
                count: int = 4, progress: float = 1.0, alpha: float = 1.0) -> None:
    """Stacked flat-illustrated banknote bills rising smoothly."""
    if scale <= 0.01 or alpha <= 0.01 or progress <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.push_group()
    _ground_shadow(ctx, 38 * scale, 10 * scale, y=4 * scale, alpha=0.35)
    ctx.scale(scale, scale)

    n_vis = max(1, int(math.ceil(count * min(1.0, progress))))
    for i in range(n_vis):
        local_p = min(1.0, max(0.0, progress * count - i))
        yy = -i * 11.0 - (1.0 - local_p) * 14.0
        _rounded_rect(ctx, -32, yy - 14, 64, 16, 3)
        _fill_ink(ctx, "#5A8F63" if i % 2 == 0 else "#6CA374", 2.4)
        # Gold currency band
        ctx.rectangle(-7, yy - 14, 14, 16)
        _fill_ink(ctx, "#E6C15A", 1.8)

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# -------------------------------------------------------------- 8. Flying Ballot Paper
def ballot_paper(ctx: cairo.Context, x: float, y: float, scale: float = 1.0,
                 angle_deg: float = -12.0, checked: bool = True, alpha: float = 1.0) -> None:
    """Single tilted cream-white ballot paper with optional bold X check mark."""
    if scale <= 0.01 or alpha <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(angle_deg))
    ctx.scale(scale, scale)
    ctx.push_group()

    _rounded_rect(ctx, -18, -24, 36, 48, 3)
    _fill_ink(ctx, "#F6F3EB", 2.4)
    # Header rule lines
    ctx.set_source_rgb(*hex2rgb("#8D877A"))
    ctx.set_line_width(2.0)
    ctx.move_to(-11, -15); ctx.line_to(11, -15); ctx.stroke()
    ctx.move_to(-11, -9); ctx.line_to(6, -9); ctx.stroke()
    # Checkbox
    _rounded_rect(ctx, -9, -1, 18, 18, 2)
    _fill_ink(ctx, "#FFFFFF", 2.0)
    if checked:
        ctx.set_source_rgb(*hex2rgb("#B8292F"))
        ctx.set_line_width(3.4)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(-5, 3); ctx.line_to(5, 13); ctx.stroke()
        ctx.move_to(5, 3); ctx.line_to(-5, 13); ctx.stroke()

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# -------------------------------------------------------------- 9. Bold Clean White Hook Symbol (?)
def hook_question(ctx: cairo.Context, x: float, y: float, scale: float = 1.0,
                  symbol: str = "?", alpha: float = 1.0) -> None:
    """Section 3: Single large, crisp white '?' symbol centered over the map for opening hooks."""
    if scale <= 0.01 or alpha <= 0.01:
        return
    paint_text(
        ctx,
        symbol,
        x,
        y,
        anchor="center",
        alpha=alpha,
        scale=scale,
        family="sans_bold",
        size=210,
        fill=(255, 255, 255, 255),
        stroke_width=5,
        stroke_fill=(14, 18, 26, 175),
        shadow_offset=(0, 10),
        shadow_blur=18,
        shadow_alpha=185,
    )
