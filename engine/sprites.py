"""Dynamic 2D editorial cartoon vector sprites (PyCairo) with articulated limbs, squash-and-stretch,
expressive faces, animated props, marching crowds, gavel slams, and editorial comic reaction cutaways.
"""
from __future__ import annotations

import math
import cairo

from . import ease as E
from .canvas import hex2rgb
from .typography import paint_text

INK = hex2rgb("#141821")


def _ground_shadow(ctx: cairo.Context, rx: float, ry: float, y: float = 0.0, alpha: float = 0.34) -> None:
    ctx.save()
    ctx.translate(0, y)
    ctx.scale(max(0.5, rx), max(0.5, ry))
    ctx.set_source_rgba(0.04, 0.06, 0.10, alpha)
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


# -------------------------------------------------------------- 0. Pulsing Radar Beacon
def radar_pulse(
    ctx: cairo.Context,
    x: float,
    y: float,
    t: float = 0.0,
    color: str = "#F5BE38",
    max_r: float = 64.0,
    rings: int = 2,
    alpha: float = 1.0,
) -> None:
    """Expanding animated concentric beacon rings for city/hotspot emphasis."""
    if alpha <= 0.01:
        return
    r, g, b = hex2rgb(color)
    ctx.save()
    for i in range(rings):
        ph = (t * 1.15 + i / max(1, rings)) % 1.0
        rad = 10.0 + ph * max_r
        ctx.set_source_rgba(r, g, b, (1.0 - ph) * 0.75 * alpha)
        ctx.set_line_width(4.0 * (1.0 - ph * 0.55))
        ctx.arc(x, y, rad, 0, 2 * math.pi)
        ctx.stroke()
    ctx.restore()


# -------------------------------------------------------------- 1. Studio v3 Articulated Editorial Character
CHARACTER_ROLES: tuple[str, ...] = (
    "citizen", "voter", "miner", "official", "graduate", "cosplay", "professor",
    "explorer", "scientist", "artist", "detective", "tycoon", "santa", "chef", "soldier",
)

CHARACTER_ACTIONS: tuple[str, ...] = (
    "idle", "walk", "wave", "protest", "cheer", "shock", "angry", "talk",
    "point", "think", "shrug", "mindblown", "sweat", "facepalm", "spy", "rich", "cry", "salute",
)

CHARACTER_MOODS: tuple[str, ...] = (
    "neutral", "happy", "shocked", "angry", "determined",
    "confused", "smug", "sad", "sweating", "starry",
)

CHARACTER_PROPS: tuple[str, ...] = (
    "none", "ballot", "pickaxe", "sign", "gold", "scroll",
    "magnifying_glass", "flask", "palette", "cash", "book", "coffee", "surfboard", "trophy",
)


def _shade_hex(hex_color: str, factor: float) -> tuple[float, float, float]:
    r, g, b = hex2rgb(hex_color)
    return (
        max(0.0, min(1.0, r * factor)),
        max(0.0, min(1.0, g * factor)),
        max(0.0, min(1.0, b * factor)),
    )


def _draw_2seg_arm(
    ctx: cairo.Context,
    sx: float,
    sy: float,
    elbow_xy: tuple[float, float],
    hand_xy: tuple[float, float],
    coat_hex: str,
    skin_hex: str,
    cuff_hex: str | None = None,
) -> tuple[float, float]:
    """Draws a crisp cel-shaded 2-segment articulated arm (upper arm -> elbow -> forearm -> cuff -> hand)."""
    ex, ey = elbow_xy
    hx, hy = hand_xy
    # Thick outer dark ink silhouette
    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(13.6)
    ctx.move_to(sx, sy); ctx.line_to(ex, ey); ctx.line_to(hx, hy); ctx.stroke()
    # Sleeve fill
    ctx.set_source_rgb(*hex2rgb(coat_hex))
    ctx.set_line_width(8.6)
    ctx.move_to(sx, sy); ctx.line_to(ex, ey); ctx.line_to(hx, hy); ctx.stroke()
    # Subtle top-left sleeve highlight
    ctx.set_source_rgb(*_shade_hex(coat_hex, 1.18))
    ctx.set_line_width(3.0)
    ctx.move_to(sx - 1.2, sy - 1.5); ctx.line_to(ex - 1.2, ey - 1.5); ctx.line_to(hx - 1.0, hy - 1.2); ctx.stroke()
    # Sleeve cuff band near wrist
    if cuff_hex:
        cx_w = ex + (hx - ex) * 0.78
        cy_w = ey + (hy - ey) * 0.78
        ctx.set_source_rgb(*hex2rgb(cuff_hex))
        ctx.set_line_width(9.2)
        ctx.move_to(cx_w, cy_w); ctx.line_to(hx, hy); ctx.stroke()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(2.0)
        ctx.arc(cx_w, cy_w, 4.5, 0, 2 * math.pi)
    # Soft rounded hand
    ctx.new_path()
    ctx.arc(hx, hy, 5.4, 0, 2 * math.pi)
    _fill_ink(ctx, skin_hex, 2.2)
    ctx.restore()
    return hx, hy


def person(
    ctx: cairo.Context,
    x: float,
    y: float,
    scale: float = 1.0,
    role: str = "explorer",
    facing: int = 1,
    alpha: float = 1.0,
    bob: float = 0.0,
    t: float = 0.0,
    phase: float = 0.0,
    action: str = "idle",
    mood: str = "neutral",
    pop_p: float = 1.0,
    prop: str | None = None,
    sign_text: str = "YES!",
) -> None:
    """Studio v3 Kurzgesagt/Vox-style 2.3-head-tall editorial character with cel-shading, layered hair,
    2-segment articulated arms, chunky sneakers, 15 distinct roles, 18 actions, 10 moods & 14 props.

    Tip: For maximum hero impact in foreground reactions, you can also use `engine.asset_pack.mascot(...)`
    (16 pre-illustrated Vox/Kurzgesagt die-cut sticker poses of the Atlas Shorts channel mascot!).
    """
    if scale <= 0.01 or alpha <= 0.01 or pop_p <= 0.01:
        return

    palettes = {
        "explorer": dict(coat="#4C7A9E", shirt="#F5EFE2", pants="#242C3D", hair="#222B3C", hat="#3B6280", skin="#F7C79E", accent="#F5BE38", shoe="#F5EFE2"),
        "citizen": dict(coat="#4A74A8", shirt="#F7F3E9", pants="#283142", hair="#272F40", hat="#3A4557", skin="#F6C8A0", accent="#F2C94C", shoe="#F4EFE6"),
        "voter": dict(coat="#C9463E", shirt="#FAF6EC", pants="#262D3B", hair="#2A2422", hat="#272E3A", skin="#F5C59D", accent="#F7F3E9", shoe="#EAE4D8"),
        "miner": dict(coat="#A96E3C", shirt="#E9DEC8", pants="#3B322A", hair="#3D2B1F", hat="#E0AA3E", skin="#EFBE95", accent="#F5BE38", shoe="#5C3D24"),
        "official": dict(coat="#2B3E5A", shirt="#FFFFFF", pants="#1E2738", hair="#3A404C", hat="#1B2230", skin="#F5C9A4", accent="#D63830", shoe="#1B202A"),
        "graduate": dict(coat="#222B42", shirt="#FFFFFF", pants="#1A2030", hair="#1F2636", hat="#19202E", skin="#F6C8A0", accent="#F5BE38", shoe="#EFEADF"),
        "cosplay": dict(coat="#7C3AED", shirt="#FEF3C7", pants="#311B5C", hair="#262238", hat="#5B21B6", skin="#F6C8A0", accent="#FFD44C", shoe="#F7F3E9"),
        "professor": dict(coat="#74513A", shirt="#F7F3E9", pants="#3B2F28", hair="#7D8594", hat="#272E3A", skin="#F3C49E", accent="#B91C1C", shoe="#4B3626"),
        "scientist": dict(coat="#F4F6FA", shirt="#E0F2FE", pants="#243044", hair="#222B3C", hat="#38BDF8", skin="#F6C8A0", accent="#F5BE38", shoe="#E2E8F0"),
        "artist": dict(coat="#2B3A55", shirt="#FFFFFF", pants="#1E2534", hair="#23293A", hat="#D63830", skin="#F6C8A0", accent="#F5BE38", shoe="#F5EFE2"),
        "detective": dict(coat="#B99464", shirt="#F5EFE2", pants="#3D3228", hair="#2B2520", hat="#8F6E45", skin="#F5C69E", accent="#9A3412", shoe="#4D3724"),
        "tycoon": dict(coat="#1E293B", shirt="#FFFFFF", pants="#0F172A", hair="#232B3B", hat="#0F172A", skin="#F6C8A0", accent="#F5BE38", shoe="#141821"),
        "santa": dict(coat="#14B8A6", shirt="#FFF7ED", pants="#334155", hair="#222B3C", hat="#DC2626", skin="#F6C8A0", accent="#FACC15", shoe="#F5EFE2"),
        "chef": dict(coat="#FAF9F5", shirt="#FAF9F5", pants="#262E3D", hair="#2B2420", hat="#FFFFFF", skin="#F6C8A0", accent="#DC2626", shoe="#22262E"),
        "soldier": dict(coat="#4D6644", shirt="#D6D3B8", pants="#3B4E34", hair="#222922", hat="#3F5638", skin="#F2C096", accent="#EAB308", shoe="#2C261F"),
    }
    pal = palettes.get(role, palettes["explorer"])

    # Resolve implicit prop from action or role
    eff_prop = prop
    if eff_prop is None:
        if action == "spy":
            eff_prop = "magnifying_glass"
        elif action == "rich":
            eff_prop = "cash"
        elif role == "voter":
            eff_prop = "ballot"
        elif role == "miner":
            eff_prop = "pickaxe"
        elif role in ("graduate", "professor"):
            eff_prop = "scroll"
        elif role == "scientist":
            eff_prop = "flask"
        elif role == "artist":
            eff_prop = "palette"
        elif role == "detective":
            eff_prop = "magnifying_glass"
        elif role == "tycoon":
            eff_prop = "cash"
        elif role == "santa":
            eff_prop = "surfboard"

    tt = t + phase
    pop_sx, pop_sy = E.squash_stretch(pop_p, strength=0.28) if pop_p < 0.999 else (1.0, 1.0)

    # Action-driven expressive 2-segment kinematics (NO MORE jumping everywhere!)
    jump_y = abs(bob) * 6.0
    jitter_x = 0.0
    lean_rad = 0.0
    breath_sx, breath_sy = 1.0, 1.0
    leg_l, leg_r = 0.0, 0.0
    head_nod = 0.0
    head_tilt = 0.0

    # Default shoulder anchors at (-16, -48) and (16, -48)
    l_elb, l_hand = (-24.0, -34.0), (-21.0, -21.0)
    r_elb, r_hand = (24.0, -34.0), (21.0, -21.0)

    if action == "idle":
        br = math.sin(tt * 3.0)
        breath_sx = 1.0 - br * 0.024
        breath_sy = 1.0 + br * 0.028
        head_nod = br * 1.2
        r_hand = (21.0 + math.sin(tt * 2.2) * 1.5, -21.0)
    elif action == "walk":
        cy = tt * 10.0
        st = math.sin(cy)
        hop = abs(math.cos(cy))
        jump_y += hop * 5.5
        lean_rad = 0.07
        leg_l, leg_r = st * 12.0, -st * 12.0
        l_elb, l_hand = (-20.0 - st * 8.0, -34.0), (-16.0 - st * 14.0, -21.0 - max(0, -st) * 5.0)
        r_elb, r_hand = (20.0 + st * 8.0, -34.0), (16.0 + st * 14.0, -21.0 - max(0, st) * 5.0)
        breath_sy = 1.0 + hop * 0.045
        breath_sx = 1.0 - hop * 0.032
    elif action == "point":
        # Confident explainer leaning forward & pointing cleanly right!
        br = math.sin(tt * 4.0)
        lean_rad = 0.06
        head_nod = br * 1.4
        l_elb, l_hand = (-25.0, -34.0), (-18.0, -24.0)  # hand on hip
        r_elb = (31.0, -48.0 + br * 1.5)
        r_hand = (48.0 + br * 2.5, -52.0 + br * 2.0)
    elif action == "think":
        # Ponderous hand on chin, other hand on hip, head tilted thoughtfully!
        sw = math.sin(tt * 2.4)
        head_tilt = -0.09 + sw * 0.04
        l_elb, l_hand = (-26.0, -35.0), (-16.0, -24.0)
        r_elb = (25.0, -40.0 + sw * 1.5)
        r_hand = (7.0, -52.0 + sw * 1.2)
        if mood == "neutral":
            mood = "confused"
    elif action == "shrug":
        # Classic baffled shrug: shoulders up, both elbows bent outward, palms up!
        sw = math.sin(tt * 3.8)
        head_tilt = sw * 0.08
        l_elb, l_hand = (-29.0, -36.0 + sw * 2.0), (-41.0, -47.0 + sw * 2.5)
        r_elb, r_hand = (29.0, -36.0 - sw * 2.0), (41.0, -47.0 - sw * 2.5)
        if mood == "neutral":
            mood = "confused"
    elif action == "mindblown":
        # Both hands clutching sides of head + cosmic starburst!
        sh = math.sin(tt * 22.0)
        jitter_x = sh * 2.2
        breath_sy = 1.05 + abs(math.sin(tt * 8.0)) * 0.04
        l_elb, l_hand = (-33.0, -54.0), (-21.0, -69.0 + sh * 1.5)
        r_elb, r_hand = (33.0, -54.0), (21.0, -69.0 - sh * 1.5)
        if mood == "neutral":
            mood = "starry"
    elif action == "sweat":
        # Drooping posture wiping forehead with animated falling sweat drops!
        sigh = math.sin(tt * 2.6)
        breath_sy = 0.96 + sigh * 0.03
        breath_sx = 1.03 - sigh * 0.02
        head_nod = 2.0 + sigh * 1.5
        l_elb, l_hand = (-23.0, -32.0), (-21.0, -18.0)
        r_elb, r_hand = (28.0, -56.0), (10.0 + math.sin(tt * 5.0) * 3.0, -76.0)
        if mood == "neutral":
            mood = "sweating"
    elif action == "facepalm":
        # Exasperated hand slapping over forehead, shaking head!
        head_tilt = math.sin(tt * 7.0) * 0.10
        l_elb, l_hand = (-25.0, -35.0), (-16.0, -24.0)
        r_elb, r_hand = (24.0, -50.0), (6.0, -68.0)
        if mood == "neutral":
            mood = "sad"
    elif action == "spy":
        # Detective crouch squinting forward with magnifying glass!
        lean_rad = 0.12
        head_tilt = 0.05 + math.sin(tt * 2.5) * 0.04
        l_elb, l_hand = (-24.0, -36.0), (-18.0, -25.0)
        r_elb, r_hand = (28.0, -45.0), (22.0, -61.0 + math.sin(tt * 2.5) * 2.0)
        if mood == "neutral":
            mood = "determined"
    elif action == "rich":
        # Cool leaned-back swagger fanning banknotes!
        sw = math.sin(tt * 3.5)
        lean_rad = -0.06
        l_elb, l_hand = (-24.0, -35.0), (-15.0, -23.0)
        r_elb, r_hand = (27.0, -40.0), (34.0, -55.0 + sw * 3.0)
        if mood == "neutral":
            mood = "smug"
    elif action == "cry":
        # Head tilted back with streaming waterfall tears!
        sob = math.sin(tt * 9.0)
        jitter_x = sob * 1.2
        head_nod = abs(sob) * 2.5
        l_elb, l_hand = (-25.0, -42.0), (-14.0, -56.0 + sob * 2.0)
        r_elb, r_hand = (25.0, -42.0), (14.0, -56.0 - sob * 2.0)
        if mood == "neutral":
            mood = "sad"
    elif action == "salute":
        # Crisp military/official salute!
        l_elb, l_hand = (-22.0, -34.0), (-19.0, -20.0)
        r_elb, r_hand = (30.0, -52.0), (15.0, -76.0)
        if mood == "neutral":
            mood = "determined"
    elif action in ("wave", "protest"):
        w = math.sin(tt * 10.0)
        lean_rad = w * 0.04
        l_elb, l_hand = (-24.0, -35.0), (-20.0, -22.0)
        r_elb, r_hand = (29.0, -54.0), (34.0 + w * 7.0, -76.0 + abs(w) * 3.0)
    elif action == "cheer":
        hop = abs(math.sin(tt * 7.8))
        jump_y += (hop ** 0.75) * 14.0
        l_elb, l_hand = (-30.0, -55.0), (-36.0, -76.0 - hop * 4.0)
        r_elb, r_hand = (30.0, -55.0), (36.0, -76.0 - hop * 4.0)
        breath_sy = 1.0 + (hop - 0.35) * 0.12
        breath_sx = 1.0 - (hop - 0.35) * 0.09
    elif action == "shock":
        jitter_x = math.sin(tt * 42.0) * 3.4
        jump_y += abs(math.sin(tt * 16.0)) * 4.0
        l_elb, l_hand = (-28.0, -48.0), (-18.0, -61.0)
        r_elb, r_hand = (28.0, -48.0), (18.0, -61.0)
        breath_sy, breath_sx = 1.06, 0.95
        if mood == "neutral":
            mood = "shocked"
    elif action == "angry":
        stomp = abs(math.sin(tt * 9.0))
        jump_y += stomp * 5.0
        jitter_x = math.sin(tt * 32.0) * 1.8
        lean_rad = 0.08
        l_elb, l_hand = (-28.0, -38.0), (-20.0, -50.0 + stomp * 3.0)
        r_elb, r_hand = (28.0, -38.0), (22.0, -52.0 - stomp * 3.0)
        breath_sx, breath_sy = 1.05, 0.96
        if mood == "neutral":
            mood = "angry"
    elif action == "talk":
        w = math.sin(tt * 10.5)
        head_nod = abs(w) * 2.0
        head_tilt = math.sin(tt * 4.8) * 0.06
        l_elb, l_hand = (-24.0, -36.0), (-20.0, -25.0 + w * 3.0)
        r_elb, r_hand = (27.0, -42.0), (35.0, -50.0 + w * 6.0)
        breath_sy = 1.0 + abs(w) * 0.035

    ctx.save()
    ctx.translate(x + jitter_x * scale, y)
    ctx.push_group()

    # Dynamic ground shadow
    sh_k = max(0.55, 1.0 - jump_y * 0.015)
    _ground_shadow(ctx, 27 * scale * sh_k * pop_sx, 8.0 * scale * sh_k, y=2 * scale, alpha=0.38)

    if action == "walk":
        for di in range(2):
            dp = (tt * 2.2 + di * 0.5) % 1.0
            dx = (-16 - dp * 22) * facing * scale
            dy = (-3 - dp * 9) * scale
            dr = (3.0 + dp * 4.5) * scale
            ctx.set_source_rgba(0.95, 0.92, 0.84, (1.0 - dp) * 0.34)
            ctx.arc(dx, dy, dr, 0, 2 * math.pi)
            ctx.arc(dx - 3.5 * facing * scale, dy - 2.0 * scale, dr * 0.72, 0, 2 * math.pi)
            ctx.fill()

    ctx.translate(0, -jump_y * scale)
    ctx.scale(scale * facing * pop_sx * breath_sx, scale * pop_sy * breath_sy)
    if lean_rad:
        ctx.rotate(lean_rad)

    # ── Back Arm (drawn behind torso) ──
    _draw_2seg_arm(ctx, -16, -47, l_elb, l_hand, pal["coat"], pal["skin"], cuff_hex=pal["coat"])

    # ── Proper Tapered Trousers + Chunky Editorial Sneakers ──
    for lx_top, lx_foot, ly_lift in (
        (-8.0, -9.0 + leg_l, max(0.0, -leg_l * 0.25)),
        (8.0, 9.0 + leg_r, max(0.0, -leg_r * 0.25)),
    ):
        # Leg trousers
        ctx.new_path()
        ctx.move_to(lx_top - 6.0, -21)
        ctx.line_to(lx_top + 6.0, -21)
        ctx.line_to(lx_foot + 4.8, -5 - ly_lift)
        ctx.line_to(lx_foot - 4.8, -5 - ly_lift)
        ctx.close_path()
        _fill_ink(ctx, pal["pants"], 2.6)
        # Chunky rounded sneaker + sole
        _rounded_rect(ctx, lx_foot - 6.2, -7.5 - ly_lift, 16.5, 8.2, 4.0)
        _fill_ink(ctx, pal["shoe"], 2.4)
        ctx.set_source_rgb(*hex2rgb("#D6CEBF"))
        ctx.rectangle(lx_foot - 4.5, -1.6 - ly_lift, 13.0, 2.0)
        ctx.fill()

    # ── Cel-Shaded Rounded Jacket / Torso ──
    _rounded_rect(ctx, -19.5, -52.5, 39.0, 35.0, 10.5)
    _fill_ink(ctx, pal["coat"], 2.8)
    # Right-side cel-shade shadow strip on jacket
    ctx.save()
    _rounded_rect(ctx, -18.0, -51.0, 36.0, 32.0, 9.5)
    ctx.clip()
    ctx.set_source_rgba(*_shade_hex(pal["coat"], 0.78), 0.55)
    ctx.rectangle(8.0, -52.0, 14.0, 36.0)
    ctx.fill()
    # Center inner sweater/shirt placket
    _rounded_rect(ctx, -6.5, -52.0, 13.0, 33.5, 3.0)
    _fill_ink(ctx, pal["shirt"], 2.0)
    # Artist Breton stripes or Santa floral dots!
    if role == "artist":
        ctx.set_source_rgb(*hex2rgb("#1E293B"))
        for sy_st in (-44, -37, -30, -23):
            ctx.rectangle(-18, sy_st, 36, 3.0)
            ctx.fill()
    elif role == "santa":
        ctx.set_source_rgb(*hex2rgb("#FB7185"))
        for fx, fy in ((-12, -40), (11, -33), (-10, -26), (12, -44)):
            ctx.arc(fx, fy, 3.2, 0, 2 * math.pi); ctx.fill()
    # Jacket chest pockets
    if role in ("explorer", "citizen", "detective"):
        for px_pk in (-14.5, 8.0):
            _rounded_rect(ctx, px_pk, -39.0, 6.5, 6.5, 1.5)
            _fill_ink(ctx, pal["coat"], 1.6)
    ctx.restore()

    # Signature Neck Scarf / Tie / Lapel Accent
    if role in ("explorer", "scientist", "artist"):
        # Flowing golden scarf + fluttering tail!
        tail_w = math.sin(tt * 5.0) * 2.5
        ctx.new_path()
        ctx.move_to(-13, -49); ctx.line_to(-25, -54 + tail_w); ctx.line_to(-22, -45 + tail_w); ctx.close_path()
        _fill_ink(ctx, pal["accent"], 2.2)
        ctx.new_path()
        ctx.move_to(-15, -53); ctx.curve_to(-8, -42, 8, -42, 15, -53)
        ctx.line_to(13, -46); ctx.curve_to(4, -37, -4, -37, -13, -46); ctx.close_path()
        _fill_ink(ctx, pal["accent"], 2.3)
    else:
        ctx.new_path()
        ctx.move_to(-4.5, -51); ctx.line_to(4.5, -51); ctx.line_to(2.8, -36); ctx.line_to(0, -32); ctx.line_to(-2.8, -36); ctx.close_path()
        _fill_ink(ctx, pal["accent"], 1.9)

    # ── Expressive Editorial Head Group ──
    ctx.save()
    ctx.translate(0, -69.0 + head_nod)
    if head_tilt:
        ctx.rotate(head_tilt)

    # Back ear + front ear
    for ex_ear in (-18.5, 18.0):
        ctx.new_path()
        ctx.arc(ex_ear, 2.0, 4.6, 0, 2 * math.pi)
        _fill_ink(ctx, pal["skin"], 2.3)

    # Rounded head silhouette with subtle warm shading
    ctx.new_path()
    ctx.arc(0, 0, 19.2, 0, 2 * math.pi)
    _fill_ink(ctx, pal["skin"], 2.8)
    # Soft rosy cheek blushes
    ctx.set_source_rgba(0.95, 0.48, 0.44, 0.30)
    ctx.arc(-4.5, 6.2, 3.8, 0, 2 * math.pi); ctx.fill()
    ctx.arc(13.5, 6.2, 3.8, 0, 2 * math.pi); ctx.fill()

    # Sculpted layered editorial hair (bangs + crown tufts — eliminates "bald circle head" look!)
    ctx.new_path()
    ctx.arc(0, -3.0, 20.2, math.pi * 0.92, math.pi * 2.08)
    ctx.curve_to(17, -10, 11, -13, 6, -8)
    ctx.curve_to(2, -13, -5, -13, -10, -8)
    ctx.curve_to(-15, -10, -18, -6, -19.5, -2)
    ctx.close_path()
    _fill_ink(ctx, pal["hair"], 2.6)
    # Top hair tuft swoop
    ctx.new_path()
    ctx.move_to(-8, -21); ctx.curve_to(-2, -28, 8, -27, 13, -21); ctx.curve_to(7, -20, 0, -19, -8, -21); ctx.close_path()
    _fill_ink(ctx, pal["hair"], 2.2)

    # Periodic natural blink
    blinking = ((tt + 1.3) % 3.6) < 0.11 and mood == "neutral"

    # Expressive Eyes, Eyebrows & Mouth (10 distinct moods!)
    ctx.set_source_rgb(*INK)
    if mood == "shocked":
        for ex in (1.5, 11.5):
            ctx.new_path(); ctx.arc(ex, 0.0, 4.6, 0, 2 * math.pi); _fill_ink(ctx, "#FFFFFF", 2.0)
            ctx.set_source_rgb(*INK); ctx.arc(ex + 0.5, 0.0, 1.7, 0, 2 * math.pi); ctx.fill()
        ctx.new_path(); ctx.arc(6.5, 10.0, 4.6, 0, 2 * math.pi); _fill_ink(ctx, "#991B1B", 2.0)
    elif mood == "starry":
        for ex in (0.2, 12.6):
            ctx.new_path(); ctx.arc(ex, 0.2, 3.8, 0, 2 * math.pi); _fill_ink(ctx, "#141821", 1.5)
            # Crisp 4-point golden star highlight inside each eye
            ctx.set_source_rgb(*hex2rgb("#FFD44C"))
            ctx.new_path()
            for si in range(8):
                sr = 3.0 if si % 2 == 0 else 1.1
                sang = -math.pi / 2 + si * math.pi / 4.0
                px_s, py_s = ex + math.cos(sang) * sr, 0.2 + math.sin(sang) * sr
                ctx.move_to(px_s, py_s) if si == 0 else ctx.line_to(px_s, py_s)
            ctx.close_path(); ctx.fill()
        ctx.new_path(); ctx.arc(6.5, 8.6, 5.0, 0.08 * math.pi, 0.92 * math.pi); ctx.close_path(); _fill_ink(ctx, "#B91C1C", 1.9)
    elif mood == "angry":
        ctx.arc(2.0, 0.5, 2.5, 0, 2 * math.pi); ctx.fill()
        ctx.arc(11.2, 0.5, 2.5, 0, 2 * math.pi); ctx.fill()
        ctx.set_line_width(2.6)
        ctx.move_to(-2.0, -5.8); ctx.line_to(5.0, -2.8); ctx.stroke()
        ctx.move_to(14.8, -5.8); ctx.line_to(8.0, -2.8); ctx.stroke()
        _rounded_rect(ctx, 2.0, 7.2, 9.0, 4.8, 2.0); _fill_ink(ctx, "#991B1B", 1.8)
    elif mood == "happy":
        ctx.set_line_width(2.5)
        ctx.arc(2.0, 0.5, 3.0, math.pi * 1.12, math.pi * 1.88); ctx.stroke()
        ctx.arc(11.2, 0.5, 3.0, math.pi * 1.12, math.pi * 1.88); ctx.stroke()
        ctx.new_path(); ctx.arc(6.5, 6.2, 5.4, 0.08 * math.pi, 0.92 * math.pi); ctx.close_path(); _fill_ink(ctx, "#B91C1C", 1.9)
    elif mood == "confused":
        ctx.arc(2.0, 0.5, 2.5, 0, 2 * math.pi); ctx.fill()
        ctx.arc(11.2, 0.5, 2.5, 0, 2 * math.pi); ctx.fill()
        ctx.set_line_width(2.3)
        ctx.move_to(-1.0, -5.5); ctx.line_to(4.5, -4.0); ctx.stroke()
        ctx.move_to(8.5, -6.5); ctx.line_to(14.2, -5.2); ctx.stroke()
        ctx.move_to(2.5, 9.2); ctx.curve_to(5.0, 7.2, 8.0, 10.8, 10.5, 8.6); ctx.stroke()
    elif mood == "sad":
        # Squeezed/worried brows + dramatic streaming blue comic tears if crying!
        ctx.set_line_width(2.5)
        ctx.move_to(-1.0, -4.0); ctx.line_to(4.5, -6.0); ctx.stroke()
        ctx.move_to(14.0, -4.0); ctx.line_to(8.5, -6.0); ctx.stroke()
        ctx.arc(2.0, 1.0, 2.6, 0.15 * math.pi, 0.85 * math.pi); ctx.stroke()
        ctx.arc(11.2, 1.0, 2.6, 0.15 * math.pi, 0.85 * math.pi); ctx.stroke()
        if action == "cry":
            for tx in (1.5, 11.2):
                ctx.set_source_rgba(0.32, 0.72, 0.98, 0.88)
                ctx.set_line_width(4.2)
                ctx.move_to(tx, 3.5); ctx.line_to(tx, 16.5 + math.sin(tt * 14.0) * 2.0); ctx.stroke()
        ctx.set_source_rgb(*INK); ctx.set_line_width(2.2)
        ctx.arc(6.5, 11.5, 3.8, math.pi * 1.15, math.pi * 1.85); ctx.stroke()
    elif mood == "sweating":
        ctx.set_line_width(2.3)
        ctx.move_to(-1.0, -4.0); ctx.line_to(4.5, -5.8); ctx.stroke()
        ctx.move_to(14.0, -4.0); ctx.line_to(8.5, -5.8); ctx.stroke()
        ctx.move_to(-0.5, 0.8); ctx.line_to(4.5, 0.8); ctx.stroke()
        ctx.move_to(8.5, 0.8); ctx.line_to(13.5, 0.8); ctx.stroke()
        ctx.arc(6.5, 10.8, 3.6, math.pi * 1.15, math.pi * 1.85); ctx.stroke()
        # Animated sliding blue sweatdrop on LEFT temple (always visible, never blocked by right hand!)
        sd_y = -6.0 + ((tt * 1.4) % 1.0) * 10.0
        ctx.new_path()
        ctx.move_to(-16.5, sd_y - 7.5)
        ctx.curve_to(-11.8, sd_y, -11.8, sd_y + 5.8, -16.5, sd_y + 5.8)
        ctx.curve_to(-21.2, sd_y + 5.8, -21.2, sd_y, -16.5, sd_y - 7.5)
        ctx.close_path()
        _fill_ink(ctx, "#38BDF8", 2.0)
    elif mood == "smug":
        # Sleek dark sunglasses + cool side smirk!
        _rounded_rect(ctx, -3.5, -4.2, 10.0, 7.2, 2.2); _fill_ink(ctx, "#141821", 1.8)
        _rounded_rect(ctx, 7.5, -4.2, 10.0, 7.2, 2.2); _fill_ink(ctx, "#141821", 1.8)
        ctx.set_source_rgb(*INK); ctx.set_line_width(2.2); ctx.move_to(6.0, -1.5); ctx.line_to(8.0, -1.5); ctx.stroke()
        ctx.set_source_rgba(1, 1, 1, 0.55); ctx.set_line_width(1.6)
        ctx.move_to(-1.0, -2.5); ctx.line_to(2.0, 1.0); ctx.stroke()
        ctx.move_to(10.0, -2.5); ctx.line_to(13.0, 1.0); ctx.stroke()
        ctx.set_source_rgb(*INK); ctx.set_line_width(2.3)
        ctx.move_to(2.5, 8.8); ctx.curve_to(6.5, 10.5, 10.0, 8.5, 11.5, 6.2); ctx.stroke()
    else:
        if blinking:
            ctx.set_line_width(2.4)
            ctx.move_to(-0.5, 0.5); ctx.line_to(4.5, 0.5); ctx.stroke()
            ctx.move_to(8.5, 0.5); ctx.line_to(13.5, 0.5); ctx.stroke()
        else:
            ctx.arc(2.0, 0.2, 2.5, 0, 2 * math.pi); ctx.fill()
            ctx.arc(11.2, 0.2, 2.5, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgb(1, 1, 1)
            ctx.arc(1.2, -0.6, 0.9, 0, 2 * math.pi); ctx.fill()
            ctx.arc(10.4, -0.6, 0.9, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgb(*INK)
        if action == "talk":
            mh = 1.6 + abs(math.sin(tt * 15.0)) * 3.4
            ctx.save(); ctx.translate(6.5, 8.4); ctx.scale(4.0, mh); ctx.arc(0, 0, 1.0, 0, 2 * math.pi); ctx.restore()
            _fill_ink(ctx, "#991B1B", 1.7)
        elif mood == "determined":
            ctx.set_line_width(2.4)
            ctx.move_to(1.5, 8.6); ctx.line_to(11.0, 7.6); ctx.stroke()
        else:
            ctx.set_line_width(2.2)
            ctx.arc(6.5, 6.5, 4.0, 0.18 * math.pi, 0.82 * math.pi); ctx.stroke()

    # ── Role-Specific Headgear (sculpted with cel-shading!) ──
    if role == "miner":
        ctx.new_path(); ctx.arc(0, -14, 16.5, math.pi, 2 * math.pi); ctx.close_path(); _fill_ink(ctx, pal["hat"], 2.4)
        _rounded_rect(ctx, -23, -16, 46, 5.5, 2.5); _fill_ink(ctx, pal["hat"], 2.4)
        ctx.new_path(); ctx.arc(8, -21, 4.2, 0, 2 * math.pi); _fill_ink(ctx, "#FFF3B0", 1.8)
    elif role == "graduate":
        ctx.new_path(); ctx.move_to(-29, -18); ctx.line_to(0, -29); ctx.line_to(29, -18); ctx.line_to(0, -9); ctx.close_path()
        _fill_ink(ctx, "#1E2538", 2.5)
        sway = math.sin(tt * 8.0) * 4.5
        ctx.set_source_rgb(*hex2rgb("#F5BE38")); ctx.set_line_width(3.0)
        ctx.move_to(0, -19); ctx.line_to(23 + sway * 0.4, -17); ctx.line_to(25 + sway, -2); ctx.stroke()
        ctx.arc(25 + sway, -1, 3.4, 0, 2 * math.pi); ctx.fill()
    elif role == "cosplay":
        ctx.new_path(); ctx.move_to(-29, -13); ctx.line_to(29, -13); ctx.line_to(23, -18); ctx.line_to(-23, -18); ctx.close_path()
        _fill_ink(ctx, "#5B21B6", 2.4)
        ctx.new_path(); ctx.move_to(-16, -17); ctx.line_to(16, -17); ctx.line_to(-4 + math.sin(tt * 6.0) * 3.0, -47); ctx.close_path()
        _fill_ink(ctx, "#7C3AED", 2.4)
        ctx.set_source_rgb(*hex2rgb("#FFD44C")); ctx.arc(0, -26, 5.0, 0, 2 * math.pi); ctx.fill()
    elif role == "professor":
        ctx.set_source_rgb(*hex2rgb("#F5BE38")); ctx.set_line_width(2.2)
        ctx.arc(2.0, 0.2, 4.8, 0, 2 * math.pi); ctx.stroke()
        ctx.arc(11.4, 0.2, 4.8, 0, 2 * math.pi); ctx.stroke()
        ctx.move_to(6.8, 0.2); ctx.line_to(6.6, 0.2); ctx.stroke()
    elif role == "scientist":
        # Push-up safety goggles on forehead!
        _rounded_rect(ctx, -15, -20, 30, 9.5, 4.5); _fill_ink(ctx, "#475569", 2.2)
        _rounded_rect(ctx, -12, -18.5, 10.5, 6.5, 3.0); _fill_ink(ctx, "#BAE6FD", 1.8)
        _rounded_rect(ctx, 1.5, -18.5, 10.5, 6.5, 3.0); _fill_ink(ctx, "#BAE6FD", 1.8)
    elif role == "artist":
        # French red beret tilted stylishly!
        ctx.save(); ctx.rotate(-0.16)
        ctx.new_path(); ctx.move_to(-22, -14); ctx.curve_to(-24, -32, 22, -32, 22, -14); ctx.close_path()
        _fill_ink(ctx, "#DC2626", 2.5)
        ctx.set_source_rgb(*INK); ctx.set_line_width(3.0); ctx.move_to(0, -28); ctx.line_to(3, -33); ctx.stroke()
        ctx.restore()
    elif role == "santa":
        # Bright red Santa hat with fluffy white trim + dangling pom-pom!
        ctx.new_path(); ctx.move_to(-18, -14); ctx.curve_to(-12, -36, 12, -38, 25, -20); ctx.line_to(17, -13); ctx.close_path()
        _fill_ink(ctx, "#DC2626", 2.4)
        _rounded_rect(ctx, -21, -18, 41, 7.5, 3.8); _fill_ink(ctx, "#FFFFFF", 2.2)
        ctx.new_path(); ctx.arc(26, -18, 5.2, 0, 2 * math.pi); _fill_ink(ctx, "#FFFFFF", 2.0)
    elif role == "chef":
        _rounded_rect(ctx, -16, -24, 32, 11, 3); _fill_ink(ctx, "#FFFFFF", 2.2)
        for bx in (-11, 0, 11):
            ctx.new_path(); ctx.arc(bx, -27, 9.0, 0, 2 * math.pi); _fill_ink(ctx, "#FFFFFF", 2.2)
    elif role == "soldier":
        ctx.new_path(); ctx.arc(0, -12, 21.0, math.pi * 0.96, math.pi * 2.04); ctx.close_path()
        _fill_ink(ctx, "#3F5638", 2.5)
    elif role in ("voter", "official", "detective"):
        _rounded_rect(ctx, -23, -18, 46, 5.8, 2.5); _fill_ink(ctx, pal["hat"], 2.4)
        _rounded_rect(ctx, -14, -29, 28, 12.5, 4.5); _fill_ink(ctx, pal["hat"], 2.4)
        ctx.set_source_rgb(*hex2rgb(pal["accent"])); ctx.rectangle(-13, -20.5, 26, 3.2); ctx.fill()

    ctx.restore()  # end head group

    # ── Front Arm + Held Prop ──
    hx, hy = _draw_2seg_arm(ctx, 16, -47, r_elb, r_hand, pal["coat"], pal["skin"], cuff_hex=pal["coat"])

    if eff_prop == "pickaxe":
        ctx.save(); ctx.translate(hx, hy); ctx.rotate(-0.3 + math.sin(tt * 6.0) * 0.08)
        ctx.set_source_rgb(*hex2rgb("#6E4B2F")); ctx.set_line_width(4.0); ctx.move_to(-5, 12); ctx.line_to(12, -26); ctx.stroke()
        ctx.set_source_rgb(*hex2rgb("#9AA6B4")); ctx.set_line_width(4.8); ctx.move_to(2, -31); ctx.curve_to(12, -28, 19, -22, 22, -14); ctx.stroke()
        ctx.restore()
    elif eff_prop == "ballot":
        ctx.save(); ctx.translate(hx + 3, hy - 2); ctx.rotate(-0.18 + math.sin(tt * 8.0) * 0.10)
        _rounded_rect(ctx, -8, -10, 16, 20, 2.5); _fill_ink(ctx, "#F7F3E9", 2.0)
        ctx.set_source_rgb(*hex2rgb("#D63830")); ctx.set_line_width(2.4)
        ctx.move_to(-3.5, -3.5); ctx.line_to(3.5, 3.5); ctx.move_to(3.5, -3.5); ctx.line_to(-3.5, 3.5); ctx.stroke()
        ctx.restore()
    elif eff_prop == "scroll":
        ctx.save(); ctx.translate(hx + 2, hy - 3); ctx.rotate(-0.35)
        _rounded_rect(ctx, -4.5, -14, 9.0, 26.0, 3.0); _fill_ink(ctx, "#FEF3C7", 2.0)
        ctx.set_source_rgb(*hex2rgb("#DC2626")); ctx.rectangle(-4.5, -3, 9.0, 4.0); ctx.fill()
        ctx.restore()
    elif eff_prop == "magnifying_glass":
        ctx.save(); ctx.translate(hx, hy)
        ctx.set_source_rgb(*hex2rgb("#854D0E")); ctx.set_line_width(4.2); ctx.move_to(0, 8); ctx.line_to(0, -6); ctx.stroke()
        ctx.new_path(); ctx.arc(0, -16, 11.5, 0, 2 * math.pi); _fill_ink(ctx, "#BAE6FD", 2.8)
        ctx.set_source_rgb(*hex2rgb("#D97706")); ctx.set_line_width(3.0); ctx.arc(0, -16, 11.5, 0, 2 * math.pi); ctx.stroke()
        ctx.restore()
    elif eff_prop == "flask":
        ctx.save(); ctx.translate(hx + 2, hy - 2)
        ctx.new_path(); ctx.move_to(-4, -15); ctx.line_to(4, -15); ctx.line_to(11, 2); ctx.line_to(-11, 2); ctx.close_path()
        _fill_ink(ctx, "#38BDF8", 2.2)
        ctx.set_source_rgb(1, 1, 1); ctx.arc(-2, -4, 2.0, 0, 2 * math.pi); ctx.fill()
        ctx.restore()
    elif eff_prop == "palette":
        ctx.save(); ctx.translate(hx + 5, hy - 2)
        ctx.new_path(); ctx.arc(0, 0, 12.0, 0, 2 * math.pi); _fill_ink(ctx, "#D4A373", 2.2)
        for px_c, py_c, col_c in ((-5, -4, "#EF4444"), (4, -5, "#FACC15"), (5, 3, "#3B82F6"), (-3, 5, "#22C55E")):
            ctx.set_source_rgb(*hex2rgb(col_c)); ctx.arc(px_c, py_c, 2.8, 0, 2 * math.pi); ctx.fill()
        ctx.restore()
    elif eff_prop == "cash":
        ctx.save(); ctx.translate(hx + 2, hy - 3)
        for ang_c in (-0.35, -0.10, 0.15):
            ctx.save(); ctx.rotate(ang_c); _rounded_rect(ctx, -6, -15, 12, 20, 2.0); _fill_ink(ctx, "#4ADE80", 1.8); ctx.restore()
        ctx.restore()
    elif eff_prop == "trophy":
        ctx.save(); ctx.translate(hx, hy - 6)
        ctx.new_path(); ctx.move_to(-9, -12); ctx.line_to(9, -12); ctx.line_to(5, 0); ctx.line_to(-5, 0); ctx.close_path()
        _fill_ink(ctx, "#F5BE38", 2.0)
        _rounded_rect(ctx, -6, 0, 12, 5, 1.5); _fill_ink(ctx, "#B45309", 1.8)
        ctx.restore()
    elif eff_prop == "sign":
        ctx.save(); ctx.translate(hx + 4, hy); ctx.rotate(math.sin(tt * 9.0) * 0.08)
        ctx.set_source_rgb(*hex2rgb("#6B4E32")); ctx.set_line_width(4.0); ctx.move_to(0, 6); ctx.line_to(0, -38); ctx.stroke()
        _rounded_rect(ctx, -28, -68, 56, 30, 5); _fill_ink(ctx, "#F7F3E9", 2.4)
        ctx.save()
        if facing < 0:
            ctx.scale(-1, 1)
        paint_text(ctx, sign_text, 0, -53, anchor="center", family="gmarket_bold", size=14, fill=(214, 56, 48, 255), shadow_alpha=0)
        ctx.restore(); ctx.restore()
    elif eff_prop == "gold":
        ctx.save(); ctx.translate(hx + 2, hy - 3); ctx.new_path(); ctx.arc(0, 0, 8.5, 0, 2 * math.pi); _fill_ink(ctx, "#F5BE38", 2.0); ctx.restore()
    elif eff_prop == "surfboard":
        ctx.save(); ctx.translate(hx + 6, hy + 4); ctx.rotate(0.14)
        ctx.new_path(); ctx.move_to(0, -34); ctx.curve_to(11, -18, 11, 12, 0, 24); ctx.curve_to(-11, 12, -11, -18, 0, -34); ctx.close_path()
        _fill_ink(ctx, "#2DD4BF", 2.2)
        ctx.set_source_rgb(*hex2rgb("#FACC15")); ctx.set_line_width(3.0); ctx.move_to(0, -28); ctx.line_to(0, 18); ctx.stroke()
        ctx.restore()
    elif eff_prop == "book":
        ctx.save(); ctx.translate(hx + 2, hy - 2); _rounded_rect(ctx, -8, -11, 16, 20, 2.5); _fill_ink(ctx, "#2563EB", 2.0); ctx.restore()
    elif eff_prop == "coffee":
        ctx.save(); ctx.translate(hx + 2, hy - 2); _rounded_rect(ctx, -5, -9, 10, 13, 2.0); _fill_ink(ctx, "#F7F3E9", 1.8); ctx.restore()

    # ── Dynamic Comic Action Accents Above Head! ──
    if action in ("cheer", "mindblown"):
        ctx.set_source_rgb(*hex2rgb("#FFD44C")); ctx.set_line_width(3.0)
        for ang_d in (-140, -90, -40):
            rad = math.radians(ang_d)
            r0 = 32 + math.sin(tt * 14.0) * 4
            r1 = r0 + 13
            ctx.move_to(math.cos(rad) * r0, -94 + math.sin(rad) * r0 * 0.55)
            ctx.line_to(math.cos(rad) * r1, -94 + math.sin(rad) * r1 * 0.55); ctx.stroke()
    elif action == "think":
        # Floating animated thought dots
        for bi, (bx, by, br) in enumerate(((22, -96, 3.2), (29, -104, 4.6), (37, -114, 6.2))):
            bob_b = math.sin(tt * 4.5 - bi * 0.8) * 2.0
            ctx.new_path(); ctx.arc(bx, by + bob_b, br, 0, 2 * math.pi); _fill_ink(ctx, "#F7F3E9", 1.8)
    elif action in ("shock", "shrug"):
        ctx.save()
        if facing < 0:
            ctx.scale(-1, 1)
        sym = "?!" if action == "shock" else "?"
        paint_text(
            ctx, sym, 24, -104 + math.sin(tt * 16.0) * 3, anchor="center",
            family="gmarket_bold", size=28, fill=(255, 212, 76, 255),
            stroke_width=4, stroke_fill=(20, 24, 33, 245), shadow_alpha=0,
        )
        ctx.restore()
    elif action == "facepalm":
        # Splayed palm over forehead + comic exasperated gloom lines on upper-left!
        _rounded_rect(ctx, hx - 5.5, hy - 8.0, 11.5, 13.5, 4.2)
        _fill_ink(ctx, pal["skin"], 2.1)
        ctx.set_source_rgb(*hex2rgb("#94A3B8")); ctx.set_line_width(2.4)
        for gi in range(3):
            gx = -26.0 + gi * 5.0
            ctx.move_to(gx, -96.0); ctx.line_to(gx, -84.0 + (gi % 2) * 3.0); ctx.stroke()
    elif action == "angry":
        # Crisp red comic anger vein symbol on upper-left temple (always clear of right-hand signs/props!)
        ctx.set_source_rgb(*hex2rgb("#EF4444")); ctx.set_line_width(2.8)
        cx_a, cy_a = -22.0, -90.0
        for s1, s2 in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            ctx.move_to(cx_a + s1 * 2, cy_a + s2 * 7); ctx.line_to(cx_a + s1 * 2, cy_a + s2 * 2); ctx.line_to(cx_a + s1 * 7, cy_a + s2 * 2); ctx.stroke()

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# Re-export the 16-pose Vox/Kurzgesagt editorial mascot sticker helper right on sprites!
def mascot(
    ctx: cairo.Context,
    pose: str,
    x: float,
    y: float,
    height_px: float = 240.0,
    facing: int = 1,
    t: float = 0.0,
    pop_p: float = 1.0,
    alpha: float = 1.0,
    sticker: bool = True,
    border_px: int = 10,
    anim: str = "auto",
    anchor: str = "bottom",
) -> None:
    from . import asset_pack
    asset_pack.mascot(
        ctx, pose, x, y, height_px=height_px, facing=facing, t=t,
        pop_p=pop_p, alpha=alpha, sticker=sticker, border_px=border_px, anim=anim, anchor=anchor,
    )


# -------------------------------------------------------------- 1b. Marching Geo Crowd
def marching_crowd(
    fr,
    a_ll: tuple[float, float],
    b_ll: tuple[float, float],
    progress: float,
    count: int = 4,
    role: str = "voter",
    scale: float = 0.92,
    alpha: float = 1.0,
    spread_px: float = 34.0,
    prop: str | None = None,
    sign_text: str = "독립!",
) -> None:
    """Renders a lively staggered squad of walking characters marching along geo coordinates A -> B."""
    if alpha <= 0.01 or progress <= 0.0:
        return
    ax, ay = fr.ll_to_screen(*a_ll)
    bx, by = fr.ll_to_screen(*b_ll)
    facing = 1 if bx >= ax else -1
    for i in range(count):
        local_p = E.clamp((progress - i * 0.08) / max(0.2, 1.0 - (count - 1) * 0.08))
        if local_p <= 0.005:
            continue
        px = ax + (bx - ax) * local_p + (i - (count - 1) * 0.5) * spread_px * 0.45
        py = ay + (by - ay) * local_p + ((i % 2) - 0.5) * 26.0
        act = "wave" if local_p >= 0.98 else "walk"
        pop = E.clamp(local_p * 5.0)
        person(
            fr.ctx, px, py, scale=scale, role=role, facing=facing,
            alpha=alpha, t=fr.t, phase=i * 0.43, action=act,
            mood="determined" if act == "walk" else "happy",
            pop_p=pop, prop=prop, sign_text=sign_text,
        )


# -------------------------------------------------------------- 2. Polling Place Building (with animated flag)
def polling_place(
    ctx: cairo.Context,
    x: float,
    y: float,
    scale: float = 1.0,
    label: str = "투표소",
    alpha: float = 1.0,
    t: float = 0.0,
    pop_p: float = 1.0,
) -> None:
    """Editorial 2D polling hall building with fluttering pennant & subtle lively pulse."""
    if scale <= 0.01 or alpha <= 0.01 or pop_p <= 0.01:
        return
    psx, psy = E.squash_stretch(pop_p, strength=0.25) if pop_p < 0.999 else (1.0, 1.0)
    pulse = 1.0 + 0.015 * math.sin(t * 6.0) if t > 0 else 1.0

    ctx.save()
    ctx.translate(x, y)
    ctx.push_group()
    _ground_shadow(ctx, 74 * scale * psx, 14 * scale, y=4 * scale, alpha=0.38)
    ctx.scale(scale * psx * pulse, scale * psy * (2.0 - pulse))

    # Fluttering rooftop pennant flag
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(3.0)
    ctx.move_to(0, -108); ctx.line_to(0, -142); ctx.stroke()
    wave = math.sin(t * 8.5) * 4.5
    ctx.new_path()
    ctx.move_to(0, -142)
    ctx.curve_to(14, -146 + wave, 24, -138 - wave, 36, -134 + wave * 0.7)
    ctx.line_to(0, -124)
    ctx.close_path()
    _fill_ink(ctx, "#F5BE38", 2.0)

    # Base steps
    _rounded_rect(ctx, -64, -10, 128, 12, 3)
    _fill_ink(ctx, "#D6CEC0", 2.6)

    # Main wall
    _rounded_rect(ctx, -56, -74, 112, 65, 3)
    _fill_ink(ctx, "#F3EDE0", 2.8)

    # Columns
    for cx_col in (-42, -22, 22, 42):
        ctx.rectangle(cx_col - 4, -68, 8, 56)
        _fill_ink(ctx, "#E0D6C4", 2.0)

    # Central double doorway with warm inviting interior glow
    _rounded_rect(ctx, -14, -46, 28, 37, 2)
    _fill_ink(ctx, "#F2C65E" if (t > 0 and int(t * 2) % 2 == 0) else "#D9A84E", 2.4)
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(2.2)
    ctx.move_to(0, -46); ctx.line_to(0, -9); ctx.stroke()

    # Triangular pediment roof
    ctx.new_path()
    ctx.move_to(-68, -74)
    ctx.line_to(0, -110)
    ctx.line_to(68, -74)
    ctx.close_path()
    _fill_ink(ctx, "#B83B35", 2.8)

    # Bold sign fascia board
    _rounded_rect(ctx, -62, -88, 124, 24, 4)
    _fill_ink(ctx, "#1B2230", 2.4)
    paint_text(
        ctx, label, 0, -76, anchor="center",
        family="gmarket_bold", size=16, fill=(252, 249, 240, 255), shadow_alpha=0,
    )

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# -------------------------------------------------------------- 3. Chugging Smoking Factory
def factory(
    ctx: cairo.Context,
    x: float,
    y: float,
    scale: float = 1.0,
    t: float = 0.0,
    alpha: float = 1.0,
    pop_p: float = 1.0,
) -> None:
    """2D industrial factory with rhythmic chugging vibration & billowing multi-layer smoke."""
    if scale <= 0.01 or alpha <= 0.01 or pop_p <= 0.01:
        return
    psx, psy = E.squash_stretch(pop_p, strength=0.25) if pop_p < 0.999 else (1.0, 1.0)
    chug = math.sin(t * 10.0) * 0.028

    ctx.save()
    ctx.translate(x, y)
    ctx.push_group()
    _ground_shadow(ctx, 70 * scale * psx, 13 * scale, y=3 * scale, alpha=0.38)
    ctx.scale(scale * psx * (1.0 + chug), scale * psy * (1.0 - chug))

    # Rich rising smoke puffs
    for i in range(6):
        phase = (t * 0.95 + i / 6.0) % 1.0
        sx = 34 + phase * 48 + math.sin(phase * 6.5 + i) * 7
        sy = -98 - phase * 62
        sr = 9 + phase * 18
        ctx.set_source_rgba(0.88, 0.89, 0.91, (1.0 - phase) * 0.82)
        ctx.arc(sx, sy, sr, 0, 2 * math.pi)
        ctx.fill()

    # Tall brick chimney
    ctx.new_path()
    ctx.move_to(24, -96); ctx.line_to(40, -96); ctx.line_to(44, -20); ctx.line_to(20, -20); ctx.close_path()
    _fill_ink(ctx, "#844038", 2.6)
    ctx.rectangle(21, -100, 22, 7)
    _fill_ink(ctx, "#3E434E", 2.2)

    # Sawtooth industrial hall
    ctx.new_path()
    ctx.move_to(-54, -4)
    ctx.line_to(-54, -56)
    ctx.line_to(-26, -74)
    ctx.line_to(-26, -56)
    ctx.line_to(2, -74)
    ctx.line_to(2, -56)
    ctx.line_to(30, -56)
    ctx.line_to(30, -4)
    ctx.close_path()
    _fill_ink(ctx, "#B65344", 2.8)

    # Warm flickering factory windows
    glow = 0.85 + 0.15 * math.sin(t * 14.0)
    win_col = "#FFE074" if glow > 0.9 else "#F3C854"
    for wx in (-42, -20, 2):
        _rounded_rect(ctx, wx, -36, 14, 18, 2)
        _fill_ink(ctx, win_col, 2.0)

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# -------------------------------------------------------------- 4. Gold Mine Tower (with sparkles!)
def mine_tower(
    ctx: cairo.Context,
    x: float,
    y: float,
    scale: float = 1.0,
    t: float = 0.0,
    alpha: float = 1.0,
    pop_p: float = 1.0,
) -> None:
    """Gold mine derrick tower with fast spinning hoist wheel, vibrating cart, and rising gold sparkles."""
    if scale <= 0.01 or alpha <= 0.01 or pop_p <= 0.01:
        return
    psx, psy = E.squash_stretch(pop_p, strength=0.26) if pop_p < 0.999 else (1.0, 1.0)

    ctx.save()
    ctx.translate(x, y)
    ctx.push_group()
    _ground_shadow(ctx, 58 * scale * psx, 12 * scale, y=3 * scale, alpha=0.38)
    ctx.scale(scale * psx, scale * psy)

    # Timber A-frame truss
    ctx.set_source_rgb(*hex2rgb("#5E4430"))
    ctx.set_line_width(6.2)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-32, -4); ctx.line_to(-10, -86); ctx.stroke()
    ctx.move_to(24, -4); ctx.line_to(6, -86); ctx.stroke()
    ctx.move_to(-22, -42); ctx.line_to(16, -42); ctx.stroke()
    ctx.move_to(-15, -66); ctx.line_to(10, -66); ctx.stroke()
    ctx.set_line_width(3.0)
    ctx.move_to(-28, -16); ctx.line_to(14, -42); ctx.stroke()
    ctx.move_to(20, -16); ctx.line_to(-20, -42); ctx.stroke()
    # Winch cable
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(2.4)
    ctx.move_to(8, -86); ctx.line_to(44, -22); ctx.stroke()

    # Fast spinning pulley wheel at top
    ctx.save()
    ctx.translate(-2, -88)
    ctx.rotate(t * 4.4)
    ctx.set_source_rgb(*hex2rgb("#F5BE38"))
    ctx.arc(0, 0, 16, 0, 2 * math.pi)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(2.8)
    ctx.stroke()
    for a in range(4):
        ang = a * math.pi / 4
        ctx.move_to(-14 * math.cos(ang), -14 * math.sin(ang))
        ctx.line_to(14 * math.cos(ang), 14 * math.sin(ang))
        ctx.stroke()
    ctx.restore()

    # Gold ore cart with subtle rattle
    rattle = math.sin(t * 16.0) * 1.2
    ctx.save()
    ctx.translate(rattle, 0)
    ctx.new_path()
    ctx.move_to(-26, -24); ctx.line_to(16, -24); ctx.line_to(11, -8); ctx.line_to(-21, -8); ctx.close_path()
    _fill_ink(ctx, "#525B66", 2.4)
    for gx, gy, gr in ((-14, -26, 7.5), (-4, -31, 9.0), (6, -26, 7.0)):
        ctx.new_path()
        ctx.arc(gx, gy, gr, 0, 2 * math.pi)
        _fill_ink(ctx, "#FFD24C", 2.0)
    for wx in (-15, 5):
        ctx.new_path()
        ctx.arc(wx, -5, 5.5, 0, 2 * math.pi)
        _fill_ink(ctx, "#2B303A", 2.0)
    ctx.restore()

    # Rising sparkling gold glints
    for gi in range(3):
        gp = (t * 1.3 + gi * 0.33) % 1.0
        sx = -18 + gi * 16 + math.sin(gp * 6.0) * 6
        sy = -36 - gp * 38
        sr = (1.0 - gp) * 5.5
        if sr > 0.6:
            ctx.set_source_rgba(1.0, 0.88, 0.35, (1.0 - gp) * 0.95)
            ctx.move_to(sx, sy - sr); ctx.line_to(sx, sy + sr)
            ctx.move_to(sx - sr, sy); ctx.line_to(sx + sr, sy)
            ctx.set_line_width(2.2)
            ctx.stroke()

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# -------------------------------------------------------------- 5. Pitching Coastal Steamship
def steamship(
    ctx: cairo.Context,
    x: float,
    y: float,
    scale: float = 1.0,
    t: float = 0.0,
    facing: int = 1,
    alpha: float = 1.0,
) -> None:
    """Period coastal steamship pitching dynamically on animated waves with trailing smoke."""
    if scale <= 0.01 or alpha <= 0.01:
        return
    bob_y = math.sin(t * 4.4) * 4.5 * scale
    pitch = math.cos(t * 4.4) * 0.065

    ctx.save()
    ctx.translate(x, y + bob_y)
    ctx.push_group()
    ctx.scale(scale * facing, scale)
    ctx.rotate(pitch)

    # Animated choppy water wake ripples
    ctx.set_source_rgba(0.90, 0.96, 1.0, 0.78)
    ctx.set_line_width(3.2)
    for wi in range(2):
        w_off = (t * 32.0 + wi * 24.0) % 48.0
        ctx.move_to(-56 - w_off * 0.4, 6 + wi * 5)
        ctx.curve_to(-22, 2 + wi * 5, 16, 10 + wi * 5, 48, 6 + wi * 5)
        ctx.stroke()

    # Chugging smoke puffs
    for i in range(4):
        ph = (t * 1.15 + i * 0.25) % 1.0
        ctx.set_source_rgba(0.94, 0.93, 0.90, (1.0 - ph) * 0.80)
        ctx.arc(-8 - ph * 44, -44 - ph * 28, 6.5 + ph * 10, 0, 2 * math.pi)
        ctx.fill()

    # Twin funnels
    for fx in (-12, 6):
        ctx.rectangle(fx, -44, 11, 22)
        _fill_ink(ctx, "#D45838", 2.2)
        ctx.rectangle(fx, -44, 11, 6)
        _fill_ink(ctx, "#202630", 1.8)

    # White cabin deck
    _rounded_rect(ctx, -26, -24, 52, 14, 3)
    _fill_ink(ctx, "#F7F3E9", 2.4)

    # Steel hull + crimson waterline
    ctx.new_path()
    ctx.move_to(-44, -12); ctx.line_to(48, -12); ctx.line_to(38, 4); ctx.line_to(-38, 4); ctx.close_path()
    _fill_ink(ctx, "#2C3848", 2.6)
    ctx.new_path()
    ctx.move_to(-40, -1); ctx.line_to(41, -1); ctx.line_to(38, 4); ctx.line_to(-38, 4); ctx.close_path()
    _fill_ink(ctx, "#C93B36", 1.8)

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# -------------------------------------------------------------- 6. Border Barrier (with warning lamp)
def border_barrier(
    ctx: cairo.Context,
    x: float,
    y: float,
    scale: float = 1.0,
    open_p: float = 0.0,
    alpha: float = 1.0,
    t: float = 0.0,
    alarm: bool = True,
) -> None:
    """Red-and-white striped border barrier gate with pulsing red warning beacon."""
    if scale <= 0.01 or alpha <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.push_group()
    _ground_shadow(ctx, 56 * scale, 9 * scale, y=4 * scale, alpha=0.38)
    ctx.scale(scale, scale)

    # Pivoting striped boom arm
    ctx.save()
    ctx.translate(-34, -36)
    ctx.rotate(-open_p * math.radians(65.0))
    _rounded_rect(ctx, -6, -6, 98, 12, 4)
    ctx.save()
    ctx.clip_preserve()
    ctx.set_source_rgb(*hex2rgb("#F7F3E9"))
    ctx.paint()
    ctx.set_source_rgb(*hex2rgb("#D63830"))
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
    _fill_ink(ctx, "#4A5462", 2.6)
    ctx.new_path()
    ctx.arc(-34, -36, 5.5, 0, 2 * math.pi)
    _fill_ink(ctx, "#F5BE38", 2.0)

    # Pulsing red warning lamp on top of post
    if alarm:
        pulse = 0.5 + 0.5 * math.sin(t * 10.0)
        ctx.set_source_rgba(0.95, 0.22, 0.18, 0.35 * pulse)
        ctx.arc(-34, -52, 13.0 + pulse * 6.0, 0, 2 * math.pi)
        ctx.fill()
        ctx.new_path()
        ctx.arc(-34, -52, 6.5, 0, 2 * math.pi)
        _fill_ink(ctx, "#FF4A42" if pulse > 0.45 else "#A82420", 2.0)

    # Right rest fork
    _rounded_rect(ctx, 46, -34, 10, 36, 3)
    _fill_ink(ctx, "#4A5462", 2.4)

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# -------------------------------------------------------------- 7. Bouncing Stacked Banknotes
def money_stack(
    ctx: cairo.Context,
    x: float,
    y: float,
    scale: float = 1.0,
    count: int = 5,
    progress: float = 1.0,
    alpha: float = 1.0,
    t: float = 0.0,
) -> None:
    """Stacked banknotes slapping down bill-by-bill with bounce & floating golden sparkles."""
    if scale <= 0.01 or alpha <= 0.01 or progress <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.push_group()
    _ground_shadow(ctx, 40 * scale, 10 * scale, y=4 * scale, alpha=0.38)
    ctx.scale(scale, scale)

    n_vis = max(1, int(math.ceil(count * min(1.0, progress))))
    for i in range(n_vis):
        local_p = E.clamp(progress * count - i)
        drop = (1.0 - E.out_bounce(local_p)) * 22.0
        yy = -i * 11.5 - drop
        tilt = math.sin(i * 1.7) * 0.04
        ctx.save()
        ctx.translate(0, yy)
        ctx.rotate(tilt)
        _rounded_rect(ctx, -34, -14, 68, 17, 3)
        _fill_ink(ctx, "#4F8E5B" if i % 2 == 0 else "#64A670", 2.4)
        ctx.rectangle(-8, -14, 16, 17)
        _fill_ink(ctx, "#F5BE38", 1.8)
        ctx.restore()

    # Floating gold coin glints when stack is up
    if progress > 0.6 and t > 0:
        for ci in range(2):
            cp = (t * 1.4 + ci * 0.5) % 1.0
            cx = (-26 if ci == 0 else 28) + math.sin(cp * 5.0) * 6
            cy = -count * 11.0 - 10 - cp * 26
            ctx.set_source_rgba(1.0, 0.84, 0.30, (1.0 - cp) * 0.92)
            ctx.arc(cx, cy, 4.5, 0, 2 * math.pi)
            ctx.fill()

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# -------------------------------------------------------------- 8. Flying Ballot Paper
def ballot_paper(
    ctx: cairo.Context,
    x: float,
    y: float,
    scale: float = 1.0,
    angle_deg: float = -12.0,
    checked: bool = True,
    alpha: float = 1.0,
) -> None:
    """Single tilted cream-white ballot paper with bold red X check mark & motion lines."""
    if scale <= 0.01 or alpha <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(angle_deg))
    ctx.scale(scale, scale)
    ctx.push_group()

    # Subtle trailing motion lines
    ctx.set_source_rgba(1.0, 0.98, 0.92, 0.55)
    ctx.set_line_width(2.4)
    ctx.move_to(-32, -8); ctx.line_to(-22, -8); ctx.stroke()
    ctx.move_to(-36, 4); ctx.line_to(-22, 4); ctx.stroke()

    _rounded_rect(ctx, -18, -24, 36, 48, 3)
    _fill_ink(ctx, "#F7F3E9", 2.4)
    ctx.set_source_rgb(*hex2rgb("#8D877A"))
    ctx.set_line_width(2.0)
    ctx.move_to(-11, -15); ctx.line_to(11, -15); ctx.stroke()
    ctx.move_to(-11, -9); ctx.line_to(6, -9); ctx.stroke()
    _rounded_rect(ctx, -9, -1, 18, 18, 2)
    _fill_ink(ctx, "#FFFFFF", 2.0)
    if checked:
        ctx.set_source_rgb(*hex2rgb("#D63830"))
        ctx.set_line_width(3.6)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(-5, 3); ctx.line_to(5, 13); ctx.stroke()
        ctx.move_to(5, 3); ctx.line_to(-5, 13); ctx.stroke()

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# -------------------------------------------------------------- 9. Dynamic Hook Symbol (? / ?!)
def hook_question(
    ctx: cairo.Context,
    x: float,
    y: float,
    scale: float = 1.0,
    symbol: str = "?",
    alpha: float = 1.0,
    t: float = 0.0,
) -> None:
    """Dynamic comic-accented '?' or '?!' symbol with subtle wobble and radial emphasis bursts."""
    if scale <= 0.01 or alpha <= 0.01:
        return
    wob = math.sin(t * 9.0) * 5.0 if t > 0 else 0.0
    pulse = 1.0 + 0.05 * math.sin(t * 11.0) if t > 0 else 1.0

    # Radiating editorial impact lines behind symbol
    ctx.save()
    ctx.translate(x, y)
    ctx.set_source_rgba(1.0, 0.84, 0.32, 0.82 * alpha)
    ctx.set_line_width(5.0)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(8):
        ang = k * math.pi / 4.0 + t * 0.6
        r0 = (98.0 + math.sin(t * 10.0 + k) * 6.0) * scale
        r1 = r0 + 28.0 * scale
        ctx.move_to(math.cos(ang) * r0, math.sin(ang) * r0)
        ctx.line_to(math.cos(ang) * r1, math.sin(ang) * r1)
        ctx.stroke()
    ctx.restore()

    paint_text(
        ctx,
        symbol,
        x,
        y,
        anchor="center",
        alpha=alpha,
        scale=scale * pulse,
        angle_deg=wob,
        family="gmarket_bold",
        size=210,
        fill=(255, 255, 255, 255),
        stroke_width=10,
        stroke_fill=(14, 18, 26, 235),
        shadow_offset=(0, 12),
        shadow_blur=18,
        shadow_alpha=210,
    )


# -------------------------------------------------------------- 10. Animated Parliament Gavel Slam
def gavel_slam(
    ctx: cairo.Context,
    x: float,
    y: float,
    progress: float = 1.0,
    scale: float = 1.0,
    alpha: float = 1.0,
) -> None:
    """Animated courtroom/parliament gavel swinging down onto sound block with shockwave ring."""
    if progress <= 0.01 or alpha <= 0.01 or scale <= 0.01:
        return
    p = E.clamp(progress)
    # Wind-up (0..0.3) -> Slam down (0.3..0.62) -> Recoil settle (0.62..1.0)
    if p < 0.30:
        ang_deg = -45.0 - 25.0 * E.smooth(p / 0.30)
    elif p < 0.62:
        u = (p - 0.30) / 0.32
        ang_deg = -70.0 + 78.0 * (u * u * u)
    else:
        u = (p - 0.62) / 0.38
        ang_deg = 8.0 - 8.0 * E.out_cubic(u)

    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    ctx.push_group()

    # Sound block
    _rounded_rect(ctx, -46, 12, 92, 22, 6)
    _fill_ink(ctx, "#7A482B", 3.0)
    _rounded_rect(ctx, -38, 6, 76, 10, 4)
    _fill_ink(ctx, "#9E623C", 2.4)

    # Impact shockwave bursts once gavel hits!
    if p >= 0.58:
        imp = E.clamp((p - 0.58) / 0.42)
        ctx.set_source_rgba(0.96, 0.75, 0.22, (1.0 - imp) * 0.92)
        ctx.set_line_width(4.5 * (1.0 - imp * 0.5))
        for ang_r in (-2.5, -2.0, -1.1, -0.6):
            r0 = 26 + imp * 26
            r1 = r0 + 26 * (1.0 - imp * 0.4)
            ctx.move_to(math.cos(ang_r) * r0, 8 + math.sin(ang_r) * r0)
            ctx.line_to(math.cos(ang_r) * r1, 8 + math.sin(ang_r) * r1)
            ctx.stroke()

    # Pivoting gavel handle & mallet head
    ctx.save()
    ctx.translate(64, 4)
    ctx.rotate(math.radians(ang_deg))
    # Wooden handle
    _rounded_rect(ctx, -78, -8, 92, 14, 5)
    _fill_ink(ctx, "#9E623C", 2.8)
    # Mallet head
    _rounded_rect(ctx, -96, -34, 34, 64, 7)
    _fill_ink(ctx, "#6E3F24", 3.0)
    # Brass bands
    ctx.rectangle(-96, -24, 34, 7); _fill_ink(ctx, "#F5BE38", 1.8)
    ctx.rectangle(-96, 14, 34, 7); _fill_ink(ctx, "#F5BE38", 1.8)
    ctx.restore()

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# -------------------------------------------------------------- 11. Built-In Editorial Comic Meme Cutaway
def comic_reaction_cutaway(
    fr,
    top_text: str,
    bottom_text: str = "",
    mood: str = "shocked",
    role: str = "citizen",
    progress: float = 0.5,
    mode: str = "pip",
    bg_hex: str = "#1C2434",
    accent_hex: str = "#F5BE38",
    y_center: float = 860.0,
    alpha: float = 1.0,
) -> None:
    """Zero-copyright editorial comic reaction cutaway (works out-of-the-box or alongside agent-memes video clips).

    mode='pip': bold framed pop-in reaction panel over the live map (editorial YouTube Shorts punchline)
    mode='cut': full-frame dramatic halftone comic reaction cutaway
    """
    if alpha <= 0.01 or progress <= 0.005 or progress >= 0.995:
        return
    c = fr.ctx
    t = fr.t
    env_in = E.clamp(progress / 0.14)
    env_out = E.clamp((1.0 - progress) / 0.14)
    a = min(env_in, env_out) * alpha
    sx, sy = E.squash_stretch(env_in, strength=0.22) if env_in < 0.99 else (1.0, 1.0)

    if mode == "cut":
        pw, ph = float(fr.W), float(fr.H)
        cx, cy = fr.W * 0.5, fr.H * 0.5
        rad_corner = 0.0
    else:
        pw, ph = 660.0, 440.0
        cx, cy = fr.W * 0.5, y_center
        rad_corner = 24.0

    c.save()
    c.translate(cx, cy)
    c.scale(sx, sy)
    c.push_group()

    # Drop shadow for PiP panel
    if mode != "cut":
        _rounded_rect(c, -pw * 0.5, -ph * 0.5 + 16, pw, ph, rad_corner)
        c.set_source_rgba(0.02, 0.04, 0.08, 0.56)
        c.fill()

    # Clip to panel
    c.save()
    if rad_corner > 0:
        _rounded_rect(c, -pw * 0.5, -ph * 0.5, pw, ph, rad_corner)
    else:
        c.rectangle(-pw * 0.5, -ph * 0.5, pw, ph)
    c.clip()

    # Rich comic backdrop
    c.set_source_rgb(*hex2rgb(bg_hex))
    c.paint()

    # Dynamic rotating comic speedlines
    ar, ag, ab = hex2rgb(accent_hex)
    n_rays = 24
    rot_base = t * 1.4
    max_r = math.hypot(pw, ph) * 0.65
    for i in range(n_rays):
        if i % 2 != 0:
            continue
        a0 = rot_base + (i / n_rays) * 2 * math.pi
        a1 = rot_base + ((i + 0.55) / n_rays) * 2 * math.pi
        c.new_path()
        c.move_to(0, 0)
        c.line_to(math.cos(a0) * max_r, math.sin(a0) * max_r)
        c.line_to(math.cos(a1) * max_r, math.sin(a1) * max_r)
        c.close_path()
        c.set_source_rgba(ar, ag, ab, 0.16)
        c.fill()

    # Giant expressive character reacting in center with clean margin from top/bottom captions
    act = "shock" if mood == "shocked" else "angry" if mood == "angry" else "cheer"
    char_sc = 2.8 if mode == "cut" else 1.85
    person(
        c, 0, ph * 0.23, scale=char_sc, role=role, facing=1,
        alpha=1.0, t=t, action=act, mood=mood, prop="none",
    )

    # Top & Bottom classic punchy Korean meme captions (Gmarket Sans Bold)
    if top_text:
        paint_text(
            c, top_text, 0, -ph * 0.37, anchor="center",
            family="gmarket_bold", size=64 if mode == "cut" else 46,
            fill=(255, 255, 255, 255), stroke_width=8, stroke_fill=(14, 18, 26, 250),
            shadow_offset=(0, 6), shadow_blur=10, shadow_alpha=220,
        )
    if bottom_text:
        paint_text(
            c, bottom_text, 0, ph * 0.36, anchor="center",
            family="gmarket_bold", size=70 if mode == "cut" else 50,
            fill=(255, 212, 76, 255), stroke_width=9, stroke_fill=(14, 18, 26, 250),
            shadow_offset=(0, 6), shadow_blur=10, shadow_alpha=220,
        )
    c.restore()

    # Crisp editorial cream + ink double border on PiP panel
    if mode != "cut":
        _rounded_rect(c, -pw * 0.5, -ph * 0.5, pw, ph, rad_corner)
        c.set_source_rgb(*hex2rgb("#F7F3E9"))
        c.set_line_width(8.0)
        c.stroke_preserve()
        c.set_source_rgb(*INK)
        c.set_line_width(3.0)
        c.stroke()

    c.pop_group_to_source()
    c.paint_with_alpha(a)
    c.restore()
