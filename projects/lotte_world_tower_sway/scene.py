"""Slot 1 (2027-01-02): 555m 롯데월드타워, 태풍에 일부러 흔들린다? 안 무너지는 비밀.

Style (docs/STYLE_GUIDE.md — Clean 2.8D Architectural Engineering Documentary Standard):
- Real verified Wikimedia Commons Lotte World Tower cutout (`seoul_lotte.png`, zero neon glow).
- Elastic wind-sway physics animation, rigid-vs-flexible structural diagram, aerodynamic brush-tip
  vortex dissipation, real top-120m diagrid X-bracing highlight, 40F/80F/107F outrigger bamboo-node
  clamping blueprint, and 38m granite bedrock + 108 piles + 6.5m concrete mat cutaway.
- Strict horizontal centering on `BR.SAFE_CENTER_X = 540px` and Safe Zone (`x: 62-920, y: 275-1460`).
- Zero graph top-pills / zero bar sub-labels / auto-rendered boxless Gmarket Sans Bold subtitles.
"""
from __future__ import annotations

import math
import os

import cairo

from engine import assets as A
from engine import brand as BR
from engine import canvas as CV
from engine import ease as E
from engine import timing, typography
from engine.camera import CameraPath, View

W, H, FPS = 1080, 1920, 30
TILE_PROVIDER = "s2"
ATTRIBUTION = True
MAX_LEVEL = 12

HERE = os.path.dirname(os.path.abspath(__file__))
PDIR = HERE
CX = float(BR.SAFE_CENTER_X)  # 540.0 strict optical center

VO_OFFSET = 0.0
WDS = timing.Words(os.path.join(HERE, "vo", "words.json"), offset=VO_OFFSET)
VO = [("vo/voice.wav", VO_OFFSET)]
MUSIC = ("signature", -12.5)
DURATION = 44.50  # Last word ends 42.70s + 1.80s clean tail (30-45s Slot 1 target)


def _at(word: str, fallback: float, n: int = 1) -> float:
    try:
        return float(WDS.at(word, n=n))
    except Exception:
        return fallback


def _lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def _clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def _fade_window(t: float, t0: float, t1: float, fin: float = 0.28, fout: float = 0.28) -> float:
    if t < t0 or t > t1:
        return 0.0
    a_in = E.out_cubic((t - t0) / max(0.01, fin)) if (t - t0) < fin else 1.0
    a_out = E.out_cubic((t1 - t) / max(0.01, fout)) if (t1 - t) < fout else 1.0
    return _clamp01(min(a_in, a_out))


# Exact faster-whisper word anchors
T_TYPHOON_HOOK = _at("태풍이", 2.10)
T_BEND = _at("휘어집니다.", 4.14)
T_RIGID = _at("딱딱하게", 5.36)
T_80MS = _at("80m", 8.18)
T_SWAY_DESIGN = _at("흔들리게", 11.14)
T_SECRET = _at("안 무너지는", 12.90)
T_BRUSH = _at("먼저", 15.00)
T_VORTEX = _at("소용돌이를", 17.62)
T_DIAGRID = _at("120m는", 19.72) - 0.38  # 19.34s (avoid matching '꼭대기가' at 2.80s!)
T_40F = _at("여기에", 24.42)
T_ARMS = _at("철골 팔이", 26.74)
T_FOUNDATION = _at("게다가", 29.90)
T_PILES = _at("108개를", 32.50)
T_MAT = _at("6.5m", 34.34)
T_750K = _at("75만", 36.60)
T_CTA = _at("여러분은", 38.96)

# 3-in-1 Hook metadata (QA Gate #2)
HOOK_KICKER = "초고층 건축의 비밀"
HOOK_LINES = ("555m 롯데월드타워,", "태풍에 일부러 휘어진다?!")

# Boxless Gmarket Sans Bold kinetic subtitles (auto-rendered by engine/render.py)
SUBTITLES = WDS.build_subtitles(max_words=4, max_chars=13)
HIGHLIGHTS = {
    "555m": BR.GOLD_RGBA,
    "휘어집니다.": BR.CRIMSON_RGBA,
    "부러지기": BR.CRIMSON_RGBA,
    "80m": BR.CRIMSON_RGBA,
    "흔들리게": BR.GOLD_RGBA,
    "이겁니다.": BR.GOLD_RGBA,
    "붓 모양이": BR.GOLD_RGBA,
    "소용돌이를": BR.CRIMSON_RGBA,
    "120m는": BR.GOLD_RGBA,
    "분산시키죠.": BR.GOLD_RGBA,
    "40층마다": BR.GOLD_RGBA,
    "철골 팔이": BR.CRIMSON_RGBA,
    "38m": BR.GOLD_RGBA,
    "108개를": BR.GOLD_RGBA,
    "6.5m": BR.GOLD_RGBA,
    "75만": BR.CRIMSON_RGBA,
    "123층": BR.GOLD_RGBA,
}

# 1 verified text-free GIPHY wind reaction meme (Bart blown away: 1.65s = 3.7% <= 20%)
MEME_AT = round(T_80MS + 0.85, 2)  # 9.03s ("슈퍼 태풍에도 일부러...")
MEME_DUR = 1.65
MEMES = [
    {
        "src": os.path.join(HERE, "assets", "memes", "bart_wind.mp4"),
        "at": MEME_AT,
        "duration": MEME_DUR,
        "mode": "pip",
        "y": 420.0,
        "width": 440,
        "height": 300,
        "top_text": "초속 80m 슈퍼태풍 실화?!",
        "sfx": [("what", 0.0), ("vine_boom", 0.14)],
    }
]

# Beat-synced 108 BPM SFX cues
SFX = [
    (0.02, "boom", {"gain": 0.46}),
    (timing.snap_to_beat(T_TYPHOON_HOOK, 108.0), "whoosh", {"dur": 0.85, "gain": 0.48}),
    (timing.snap_to_beat(T_BEND, 108.0), "vine_boom", {"gain": 0.40}),
    (timing.snap_to_beat(T_RIGID, 108.0), "paper_flip", {"gain": 0.42}),
    (timing.snap_to_beat(T_SECRET, 108.0), "riser", {"dur": 0.72, "gain": 0.40}),
    (timing.snap_to_beat(T_BRUSH, 108.0), "whoosh", {"dur": 0.70, "gain": 0.45}),
    (timing.snap_to_beat(T_DIAGRID, 108.0), "ding", {"gain": 0.46}),
    (timing.snap_to_beat(T_40F, 108.0), "pop", {"gain": 0.42}),
    (timing.snap_to_beat(T_ARMS, 108.0), "boom", {"gain": 0.42}),
    (timing.snap_to_beat(T_FOUNDATION, 108.0), "whoosh", {"dur": 0.72, "gain": 0.44}),
    (timing.snap_to_beat(T_PILES, 108.0), "pop", {"gain": 0.42}),
    (timing.snap_to_beat(T_MAT, 108.0), "boom", {"gain": 0.46}),
    (timing.snap_to_beat(T_750K, 108.0), "ding", {"gain": 0.50}),
    (timing.snap_to_beat(T_CTA, 108.0), "paper_flip", {"gain": 0.40}),
    (timing.snap_to_beat(T_CTA + 0.18, 108.0), "ding", {"gain": 0.42}),
]

# Geographic coordinates: Lotte World Tower, Jamsil, Seoul
JAMSIL_LL = (127.1025, 37.5125)
HAN_RIVER_LL = (127.0880, 37.5235)

# Smooth orbital camera around Jamsil / Seoul Han River
V_SEOUL_WIDE = View.at(127.085, 37.515, 0.24, pitch=20.0, bearing=-6.0)
V_JAMSIL_MID = View.at(127.1025, 37.5125, 0.11, pitch=22.0, bearing=5.0)
V_JAMSIL_CLOSE = View.at(127.1025, 37.5125, 0.065, pitch=18.0, bearing=-4.0)
V_CTA = View.at(127.095, 37.515, 0.18, pitch=16.0, bearing=0.0)

CAM = (
    CameraPath(V_SEOUL_WIDE)
    .drift(0.00, T_RIGID, zoom=0.90)
    .fly(T_RIGID, T_RIGID + 1.2, V_JAMSIL_MID, rho=1.15)
    .drift(T_RIGID + 1.2, T_BRUSH, zoom=0.95)
    .fly(T_BRUSH, T_BRUSH + 1.2, V_JAMSIL_CLOSE, rho=1.15)
    .drift(T_BRUSH + 1.2, T_40F, zoom=1.02)
    .fly(T_40F, T_40F + 1.2, V_JAMSIL_MID.tilted(20.0, -5.0), rho=1.15)
    .drift(T_40F + 1.2, T_CTA - 0.5, zoom=0.97)
    .fly(T_CTA - 0.5, T_CTA + 0.8, V_CTA, rho=1.16)
    .drift(T_CTA + 0.8, DURATION, zoom=1.05)
    .punch(0.05, 0.24, 0.95)
    .punch(T_BEND, 0.22, 0.96)
    .punch(T_750K, 0.26, 0.94)
)


def camera(t: float) -> View:
    return CAM(t)


# Gate #8 framing checks (strictly inside Shorts Safe Zone across every beat)
FRAME_CHECKS = [
    (1.2, [("잠실 롯데월드타워", *JAMSIL_LL)]),
    (7.5, [("잠실 롯데월드타워", *JAMSIL_LL)]),
    (16.5, [("잠실 롯데월드타워", *JAMSIL_LL)]),
    (21.5, [("잠실 롯데월드타워", *JAMSIL_LL)]),
    (26.5, [("잠실 롯데월드타워", *JAMSIL_LL)]),
    (34.5, [("잠실 롯데월드타워", *JAMSIL_LL)]),
    (41.0, [("잠실 롯데월드타워", *JAMSIL_LL)]),
]

_SURF_CACHE: dict[str, cairo.ImageSurface] = {}


def setup() -> dict:
    p = os.path.join(HERE, "assets", "cutouts", "seoul_lotte.png")
    return {
        "lotte": A.load_asset_surface(p, max_size=1200, sticker=False),
    }


def _rounded_rect(ctx: cairo.Context, x: float, y: float, w: float, h: float, r: float) -> None:
    r = min(r, w * 0.5, h * 0.5)
    ctx.new_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def _draw_top_header(
    ctx: cairo.Context,
    title: str,
    y: float = 335.0,
    accent: str = BR.GOLD,
    alpha: float = 1.0,
) -> None:
    if alpha <= 0.01 or not title:
        return
    ctx.save()
    ctx.translate(CX, y)
    ctx.push_group()

    fsize = typography.fit_font_size(title, "gmarket_bold", max_width=760.0, start_size=54, min_size=32)
    tw = typography.measure_text_width(title, "gmarket_bold", fsize)
    typography.paint_text(
        ctx,
        title,
        0.0,
        0.0,
        anchor="center",
        family="gmarket_bold",
        size=fsize,
        fill=BR.WHITE_RGBA,
        stroke_width=8,
        stroke_fill=(14, 18, 26, 245),
        shadow_offset=(0, 6),
        shadow_blur=12,
        shadow_alpha=200,
    )
    rule_w = min(680.0, max(180.0, tw * 0.82))
    _rounded_rect(ctx, -rule_w * 0.5, fsize * 0.58 + 8.0, rule_w, 6.0, 3.0)
    ctx.set_source_rgb(*CV.hex2rgb(accent))
    ctx.fill()

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def _draw_archival_card(
    ctx: cairo.Context,
    cx: float,
    cy: float,
    w: float,
    h: float,
    alpha: float,
    scale: float = 1.0,
    dark_bg: bool = False,
) -> tuple[float, float, float, float]:
    """Draws a crisp archival-framed documentary panel centered on `cx, cy`."""
    x0, y0 = cx - w * 0.5, cy - h * 0.5
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)
    ctx.push_group()

    # Layered paper shadow (zero neon glow)
    for off, sh_a in ((18.0, 0.16), (9.0, 0.28)):
        _rounded_rect(ctx, -w * 0.5, -h * 0.5 + off, w, h, 18.0)
        ctx.set_source_rgba(0.03, 0.05, 0.09, sh_a)
        ctx.fill()

    # Outer archival cream border
    _rounded_rect(ctx, -w * 0.5, -h * 0.5, w, h, 18.0)
    ctx.set_source_rgb(*CV.hex2rgb(BR.CREAM))
    ctx.fill_preserve()
    ctx.set_source_rgb(*CV.hex2rgb(BR.INK))
    ctx.set_line_width(3.6)
    ctx.stroke()

    # Inner blueprint/editorial canvas
    pad = 14.0
    ix, iy, iw, ih = -w * 0.5 + pad, -h * 0.5 + pad, w - pad * 2, h - pad * 2
    _rounded_rect(ctx, ix, iy, iw, ih, 10.0)
    if dark_bg:
        grad = cairo.LinearGradient(0, iy, 0, iy + ih)
        grad.add_color_stop_rgb(0.0, 0.07, 0.13, 0.22)
        grad.add_color_stop_rgb(1.0, 0.11, 0.18, 0.28)
        ctx.set_source(grad)
    else:
        ctx.set_source_rgb(0.96, 0.94, 0.89)
    ctx.fill()

    # Subtle engineering grid inside inner window
    ctx.save()
    _rounded_rect(ctx, ix, iy, iw, ih, 10.0)
    ctx.clip()
    grid_col = (1.0, 1.0, 1.0, 0.06) if dark_bg else (0.08, 0.12, 0.18, 0.07)
    ctx.set_source_rgba(*grid_col)
    ctx.set_line_width(1.0)
    step = 32
    for gx in range(int(ix), int(ix + iw), step):
        ctx.move_to(gx, iy)
        ctx.line_to(gx, iy + ih)
    for gy in range(int(iy), int(iy + ih), step):
        ctx.move_to(ix, gy)
        ctx.line_to(ix + iw, gy)
    ctx.stroke()
    ctx.restore()

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()
    return (x0 + pad, y0 + pad, w - pad * 2, h - pad * 2)


SPIRE_AXIS_FRAC = 0.355  # True spire vertical axis inside seoul_lotte.png (excludes lower-right mall podium)


def _draw_swaying_tower(
    ctx: cairo.Context,
    surf: cairo.ImageSurface,
    base_x: float,
    base_y: float,
    target_h: float,
    sway_tip_px: float,
    alpha: float = 1.0,
    slices: int = 28,
) -> float:
    """Draws the real Lotte World Tower cutout with physically plausible cantilever bending!

    The base stays firmly rooted at `(base_x, base_y)` while horizontal displacement follows
    cantilever beam deflection `(1 - cos(pi/2 * u))` up to `sway_tip_px` at the spire tip!
    Returns the scaled drawing width.
    """
    if alpha <= 0.01:
        return 0.0
    sw, sh = float(surf.get_width()), float(surf.get_height())
    sc = target_h / max(1.0, sh)
    draw_w = sw * sc
    axis_x = draw_w * SPIRE_AXIS_FRAC

    # Subtle realistic ground contact shadow (matte dark ellipse, zero neon glow)
    ctx.save()
    ctx.translate(base_x, base_y + 4.0)
    ctx.scale(1.0, 0.24)
    ctx.set_source_rgba(0.03, 0.05, 0.09, 0.42 * alpha)
    ctx.arc(0, 0, draw_w * 0.48, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()

    # Slice tower horizontally to render smooth elastic bending without distortion artifacts
    ctx.save()
    ctx.push_group()
    slice_h_dst = target_h / slices
    for k in range(slices):
        # k = 0 at bottom (u=0), k = slices-1 at top (u=1)
        u_mid = (k + 0.5) / slices
        # Cantilever deflection curve: zero slope & displacement at base, smooth flex toward top
        dx = sway_tip_px * (1.0 - math.cos(0.5 * math.pi * u_mid))
        dst_y_top = base_y - (k + 1) * slice_h_dst
        # Slight 1.2px overlap prevents hairline seams between strips
        clip_h = slice_h_dst + 1.4
        ctx.save()
        ctx.rectangle(base_x - axis_x - 20.0 + dx, dst_y_top - 0.5, draw_w + 40.0, clip_h)
        ctx.clip()
        ctx.translate(base_x - axis_x + dx, base_y - target_h)
        ctx.scale(sc, sc)
        ctx.set_source_surface(surf, 0, 0)
        ctx.get_source().set_filter(cairo.FILTER_BILINEAR)
        ctx.paint()
        ctx.restore()

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()
    return draw_w


def _draw_wind_streamlines(
    ctx: cairo.Context,
    x0: float,
    y0: float,
    w: float,
    h: float,
    t: float,
    alpha: float,
    split_around_center: bool = False,
) -> None:
    """Clean animated typhoon airflow lines flowing left-to-right."""
    if alpha <= 0.01:
        return
    ctx.save()
    ctx.rectangle(x0, y0, w, h)
    ctx.clip()
    cx_mid = x0 + w * 0.5
    for idx in range(7):
        fy = y0 + h * (0.14 + idx * 0.12)
        speed = 260.0 + (idx % 3) * 65.0
        phase = (t * speed + idx * 145.0) % (w + 260.0)
        sx = x0 - 180.0 + phase
        seg_len = 155.0 + (idx % 2) * 45.0

        ctx.new_path()
        steps = 22
        for s in range(steps + 1):
            frac = s / steps
            px = sx + frac * seg_len
            # Aerodynamic deflection around tapered brush tower when split_around_center=True
            dy = 0.0
            if split_around_center:
                dist = (px - cx_mid) / 90.0
                bump = math.exp(-dist * dist)
                side = -1.0 if idx % 2 == 0 else 1.0
                dy = side * 34.0 * bump + 6.0 * math.sin((px - cx_mid) * 0.04 - t * 9.0) * (1.0 - bump * 0.6)
            else:
                dy = 7.0 * math.sin(px * 0.035 - t * 8.0 + idx)
            if s == 0:
                ctx.move_to(px, fy + dy)
            else:
                ctx.line_to(px, fy + dy)
        ctx.set_source_rgba(0.62, 0.90, 1.0, 0.68 * alpha)
        ctx.set_line_width(3.4)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()

        # Subtle arrowhead at leading tip
        tip_x = sx + seg_len
        tip_y = fy
        ctx.move_to(tip_x - 10.0, tip_y - 6.0)
        ctx.line_to(tip_x, tip_y)
        ctx.line_to(tip_x - 10.0, tip_y + 6.0)
        ctx.stroke()
    ctx.restore()


def _draw_beat2_rigid_vs_flex(ctx: cairo.Context, t: float, alpha: float, scale: float) -> None:
    """Beat 2 engineering comparison card (CX=540, y=905, w=680, h=420) — zero overlap with Meme PiP above!"""
    if alpha <= 0.01:
        return
    rect = _draw_archival_card(ctx, CX, 905.0, 680.0, 420.0, alpha=alpha, scale=scale, dark_bg=False)
    ix, iy, iw, ih = rect
    mid_x = ix + iw * 0.5
    base_y = iy + ih - 78.0

    ctx.save()
    ctx.push_group()

    # Center vertical divider
    ctx.set_source_rgba(0.08, 0.11, 0.16, 0.22)
    ctx.set_line_width(2.0)
    ctx.set_dash([6.0, 6.0])
    ctx.move_to(mid_x, iy + 18.0)
    ctx.line_to(mid_x, iy + ih - 18.0)
    ctx.stroke()
    ctx.set_dash([])

    # Left: Rigid tower snapping under 80m/s wind
    lx = ix + iw * 0.25
    snap_u = E.out_cubic(_clamp01((t - (T_RIGID + 1.0)) / 0.65))
    # Ground line
    ctx.set_source_rgb(*CV.hex2rgb(BR.INK))
    ctx.set_line_width(3.5)
    ctx.move_to(lx - 90.0, base_y)
    ctx.line_to(lx + 90.0, base_y)
    ctx.stroke()

    # Bottom rigid stump
    ctx.set_source_rgb(0.45, 0.49, 0.56)
    ctx.rectangle(lx - 26.0, base_y - 105.0, 52.0, 105.0)
    ctx.fill_preserve()
    ctx.set_source_rgb(*CV.hex2rgb(BR.INK))
    ctx.set_line_width(2.6)
    ctx.stroke()

    # Top half tilting & snapping off
    ctx.save()
    ctx.translate(lx + 26.0, base_y - 105.0)
    ctx.rotate(snap_u * 0.42)
    ctx.set_source_rgb(0.54, 0.58, 0.64)
    ctx.rectangle(-52.0, -125.0, 52.0, 125.0)
    ctx.fill_preserve()
    ctx.set_source_rgb(*CV.hex2rgb(BR.INK))
    ctx.set_line_width(2.6)
    ctx.stroke()
    ctx.restore()

    # Crimson snap jagged crack
    if snap_u > 0.15:
        ctx.set_source_rgb(*CV.hex2rgb(BR.CRIMSON))
        ctx.set_line_width(4.5)
        ctx.move_to(lx - 30.0, base_y - 105.0)
        ctx.line_to(lx - 8.0, base_y - 115.0)
        ctx.line_to(lx + 10.0, base_y - 96.0)
        ctx.line_to(lx + 34.0, base_y - 108.0)
        ctx.stroke()

    # Wind arrow hitting left tower
    ctx.set_source_rgb(*CV.hex2rgb(BR.CRIMSON))
    ctx.set_line_width(4.0)
    for wy in (base_y - 185.0, base_y - 140.0):
        ctx.move_to(lx - 115.0, wy)
        ctx.line_to(lx - 42.0, wy)
        ctx.stroke()
        ctx.move_to(lx - 52.0, wy - 7.0)
        ctx.line_to(lx - 40.0, wy)
        ctx.line_to(lx - 52.0, wy + 7.0)
        ctx.stroke()

    # Left verdict badge
    _rounded_rect(ctx, lx - 116.0, base_y + 18.0, 232.0, 46.0, 10.0)
    ctx.set_source_rgb(*CV.hex2rgb(BR.CRIMSON))
    ctx.fill()
    typography.paint_text(
        ctx, "딱딱하면 부러짐", lx, base_y + 42.0, anchor="center",
        family="gmarket_bold", size=24, fill=BR.WHITE_RGBA, shadow_alpha=0,
    )

    # Right: Lotte tapered tower gracefully flexing under 80m/s wind
    rx = ix + iw * 0.75
    sway = math.sin(t * 4.2) * 20.0
    ctx.set_source_rgb(*CV.hex2rgb(BR.INK))
    ctx.set_line_width(3.5)
    ctx.move_to(rx - 90.0, base_y)
    ctx.line_to(rx + 90.0, base_y)
    ctx.stroke()

    # Tapered smooth curved tower silhouette
    ctx.new_path()
    ctx.move_to(rx - 28.0, base_y)
    ctx.curve_to(rx - 24.0 + sway * 0.25, base_y - 90.0, rx - 15.0 + sway * 0.65, base_y - 175.0, rx - 8.0 + sway, base_y - 236.0)
    ctx.line_to(rx + 8.0 + sway, base_y - 236.0)
    ctx.curve_to(rx + 15.0 + sway * 0.65, base_y - 175.0, rx + 24.0 + sway * 0.25, base_y - 90.0, rx + 28.0, base_y)
    ctx.close_path()
    ctx.set_source_rgb(0.24, 0.50, 0.78)
    ctx.fill_preserve()
    ctx.set_source_rgb(*CV.hex2rgb(BR.INK))
    ctx.set_line_width(2.8)
    ctx.stroke()

    # Double-headed sway arc at top of flexible tower
    ctx.set_source_rgb(*CV.hex2rgb(BR.EMERALD))
    ctx.set_line_width(3.5)
    ctx.move_to(rx - 32.0, base_y - 252.0)
    ctx.line_to(rx + 32.0, base_y - 252.0)
    ctx.stroke()
    ctx.move_to(rx - 24.0, base_y - 259.0); ctx.line_to(rx - 34.0, base_y - 252.0); ctx.line_to(rx - 24.0, base_y - 245.0); ctx.stroke()
    ctx.move_to(rx + 24.0, base_y - 259.0); ctx.line_to(rx + 34.0, base_y - 252.0); ctx.line_to(rx + 24.0, base_y - 245.0); ctx.stroke()

    # Right verdict badge
    _rounded_rect(ctx, rx - 122.0, base_y + 18.0, 244.0, 46.0, 10.0)
    ctx.set_source_rgb(*CV.hex2rgb(BR.EMERALD))
    ctx.fill()
    typography.paint_text(
        ctx, "유연하게 흔들려 안전!", rx, base_y + 42.0, anchor="center",
        family="gmarket_bold", size=23, fill=BR.WHITE_RGBA, shadow_alpha=0,
    )

    # Top card caption inside panel
    typography.paint_text(
        ctx, "초속 80m 슈퍼태풍 내풍 설계 원리", CX, iy + 32.0, anchor="center",
        family="gmarket_bold", size=26, fill=BR.INK_RGBA, shadow_alpha=0,
    )

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def _draw_beat5_bamboo_arms(ctx: cairo.Context, lotte: cairo.ImageSurface, t: float, alpha: float, scale: float) -> None:
    """Beat 5 X-ray structural blueprint showing 40F / 80F / 107F bamboo-node steel outrigger arms."""
    rect = _draw_archival_card(ctx, CX, 835.0, 650.0, 640.0, alpha=alpha, scale=scale, dark_bg=True)
    ix, iy, iw, ih = rect
    base_y = iy + ih - 28.0
    tower_h = ih - 98.0

    ctx.save()
    _rounded_rect(ctx, ix, iy, iw, ih, 10.0)
    ctx.clip()
    ctx.push_group()

    # Real tower rendered slightly left-of-center (`CX - 95`) so clear engineering callouts sit on right
    tx = CX - 95.0
    _draw_swaying_tower(ctx, lotte, tx, base_y, tower_h, sway_tip_px=math.sin(t * 2.5) * 4.0, alpha=0.92, slices=16)

    # Central corewall column overlay
    core_w = 24.0
    ctx.set_source_rgba(0.96, 0.78, 0.24, 0.70)
    ctx.rectangle(tx - core_w * 0.5, base_y - tower_h * 0.90, core_w, tower_h * 0.90)
    ctx.fill()

    # 3 Outrigger & Belt-Truss nodes (40F, 76F, 107F) clamping in animated sequence!
    nodes = [
        (0.32, "40층 마디", 104.0, 0.00),
        (0.60, "76층 마디", 84.0, 0.45),
        (0.84, "107층 마디", 56.0, 0.90),
    ]
    for frac, lbl, arm_w, delay in nodes:
        u = E.out_back(_clamp01((t - (T_40F + 0.35 + delay)) / 0.55))
        if u <= 0.02:
            continue
        ny = base_y - tower_h * frac
        cur_w = arm_w * min(1.0, u)
        # Steel outrigger truss band clamping corewall to outer mega-columns
        ctx.set_source_rgb(*CV.hex2rgb(BR.CRIMSON))
        ctx.rectangle(tx - cur_w * 0.5, ny - 9.0, cur_w, 18.0)
        ctx.fill_preserve()
        ctx.set_source_rgb(*CV.hex2rgb(BR.GOLD))
        ctx.set_line_width(2.6)
        ctx.stroke()

        # Leader line + crisp Korean label on right side (strictly inside panel)
        lx0 = tx + arm_w * 0.5 + 10.0
        lx1 = ix + iw - 235.0
        ctx.set_source_rgba(*CV.hex2rgb(BR.GOLD), 0.95)
        ctx.set_line_width(2.5)
        ctx.move_to(lx0, ny)
        ctx.line_to(lx1, ny)
        ctx.stroke()

        _rounded_rect(ctx, lx1 + 4.0, ny - 22.0, 198.0, 44.0, 10.0)
        ctx.set_source_rgba(0.10, 0.14, 0.22, 0.92)
        ctx.fill_preserve()
        ctx.set_source_rgb(*CV.hex2rgb(BR.GOLD))
        ctx.set_line_width(2.2)
        ctx.stroke()
        typography.paint_text(
            ctx, lbl, lx1 + 103.0, ny + 1.0, anchor="center",
            family="gmarket_bold", size=24, fill=BR.WHITE_RGBA, shadow_alpha=0,
        )

    # Bottom corewall explanation tag
    typography.paint_text(
        ctx, "중심 기둥 + 바깥 기둥 8개를 철골 팔로 결속", CX, iy + 32.0, anchor="center",
        family="gmarket_bold", size=24, fill=BR.GOLD_RGBA, shadow_alpha=0,
    )

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def _draw_beat6_foundation_cutaway(ctx: cairo.Context, lotte: cairo.ImageSurface, t: float, alpha: float, scale: float) -> None:
    """Beat 6 underground cutaway: 750,000-ton tower -> 6.5m concrete mat -> 108 piles -> 38m granite bedrock!"""
    rect = _draw_archival_card(ctx, CX, 835.0, 660.0, 640.0, alpha=alpha, scale=scale, dark_bg=True)
    ix, iy, iw, ih = rect
    ground_y = iy + 205.0

    ctx.save()
    _rounded_rect(ctx, ix, iy, iw, ih, 10.0)
    ctx.clip()
    ctx.push_group()

    # Sky above ground
    ctx.set_source_rgb(0.11, 0.18, 0.29)
    ctx.rectangle(ix, iy, iw, ground_y - iy)
    ctx.fill()

    # Soil layer (0m to 38m)
    ctx.set_source_rgb(0.36, 0.25, 0.17)
    ctx.rectangle(ix, ground_y, iw, 165.0)
    ctx.fill()

    # Deep granite bedrock layer (-38m and below)
    bedrock_y = ground_y + 165.0
    ctx.set_source_rgb(0.24, 0.26, 0.30)
    ctx.rectangle(ix, bedrock_y, iw, (iy + ih) - bedrock_y)
    ctx.fill()
    # Granite diagonal texture ticks
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.08)
    ctx.set_line_width(2.0)
    for gx in range(int(ix), int(ix + iw), 34):
        ctx.move_to(gx, bedrock_y + 10)
        ctx.line_to(gx + 14, bedrock_y + 24)
    ctx.stroke()

    # Real Lotte World Tower base standing firmly on ground level
    _draw_swaying_tower(ctx, lotte, CX, ground_y + 4.0, 190.0, sway_tip_px=0.0, alpha=1.0, slices=6)

    # Ground surface line
    ctx.set_source_rgb(*CV.hex2rgb(BR.EMERALD))
    ctx.set_line_width(5.0)
    ctx.move_to(ix, ground_y)
    ctx.line_to(ix + iw, ground_y)
    ctx.stroke()

    # 108 Steel/Concrete Piles driving into 38m bedrock (animated down at T_PILES)
    piles_u = E.out_cubic(_clamp01((t - (T_FOUNDATION + 0.55)) / 1.15))
    pile_len = 250.0 * piles_u
    if pile_len > 2.0:
        for k in range(11):
            px = CX - 190.0 + k * 38.0
            ctx.set_source_rgb(0.76, 0.80, 0.86)
            ctx.rectangle(px - 5.5, ground_y + 44.0, 11.0, pile_len)
            ctx.fill_preserve()
            ctx.set_source_rgb(*CV.hex2rgb(BR.INK))
            ctx.set_line_width(1.4)
            ctx.stroke()

    # 6.5m Mega Concrete Mat sliding cleanly under base at T_MAT
    mat_u = E.out_back(_clamp01((t - (T_MAT - 0.50)) / 0.65))
    if mat_u > 0.02:
        mat_w = 430.0 * min(1.0, mat_u)
        mat_h = 46.0
        _rounded_rect(ctx, CX - mat_w * 0.5, ground_y + 4.0, mat_w, mat_h, 6.0)
        ctx.set_source_rgb(*CV.hex2rgb(BR.GOLD))
        ctx.fill_preserve()
        ctx.set_source_rgb(*CV.hex2rgb(BR.INK))
        ctx.set_line_width(3.0)
        ctx.stroke()
        if mat_u > 0.55:
            typography.paint_text(
                ctx, "두께 6.5m 초대형 콘크리트 판", CX, ground_y + 28.0, anchor="center",
                family="gmarket_bold", size=23, fill=BR.INK_RGBA, shadow_alpha=0,
            )

    # Bedrock & Piles callout badges cleanly placed at bottom
    _rounded_rect(ctx, ix + 24.0, bedrock_y + 18.0, 278.0, 48.0, 10.0)
    ctx.set_source_rgba(0.08, 0.11, 0.16, 0.90)
    ctx.fill_preserve()
    ctx.set_source_rgb(*CV.hex2rgb(BR.CREAM))
    ctx.set_line_width(2.0)
    ctx.stroke()
    typography.paint_text(
        ctx, "지하 38m 화강암 암반", ix + 163.0, bedrock_y + 43.0, anchor="center",
        family="gmarket_bold", size=22, fill=BR.WHITE_RGBA, shadow_alpha=0,
    )

    _rounded_rect(ctx, ix + iw - 302.0, bedrock_y + 18.0, 278.0, 48.0, 10.0)
    ctx.set_source_rgba(0.08, 0.11, 0.16, 0.90)
    ctx.fill_preserve()
    ctx.set_source_rgb(*CV.hex2rgb(BR.GOLD))
    ctx.set_line_width(2.0)
    ctx.stroke()
    typography.paint_text(
        ctx, "길이 30m 말뚝 108개", ix + iw - 163.0, bedrock_y + 43.0, anchor="center",
        family="gmarket_bold", size=22, fill=BR.GOLD_RGBA, shadow_alpha=0,
    )

    # 750,000-ton weight counter popping in upper right of sky section
    w_u = E.out_cubic(_clamp01((t - (T_750K - 0.55)) / 0.70))
    if w_u > 0.02:
        tons = int(round(75 * w_u))
        _rounded_rect(ctx, ix + iw - 238.0, iy + 26.0, 214.0, 82.0, 12.0)
        ctx.set_source_rgba(*CV.hex2rgb(BR.CRIMSON), 0.94 * w_u)
        ctx.fill_preserve()
        ctx.set_source_rgba(*CV.hex2rgb(BR.CREAM), 0.95 * w_u)
        ctx.set_line_width(2.6)
        ctx.stroke()
        typography.paint_text(
            ctx, f"무게 {tons}만 톤", ix + iw - 131.0, iy + 54.0, anchor="center",
            family="gmarket_bold", size=28, fill=BR.WHITE_RGBA, shadow_alpha=0,
        )
        typography.paint_text(
            ctx, "지탱 완료!", ix + iw - 131.0, iy + 86.0, anchor="center",
            family="gmarket_med", size=20, fill=BR.GOLD_RGBA, shadow_alpha=0,
        )

    # Left depth scale indicator
    typography.paint_text(
        ctx, "지표면 0m", ix + 82.0, ground_y - 16.0, anchor="center",
        family="gmarket_bold", size=20, fill=BR.WHITE_RGBA, shadow_alpha=0,
    )

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def draw(fr: CV.Frame, state: dict | None = None) -> None:
    if state is None:
        state = setup()
    t = fr.t
    ctx = fr.ctx
    lotte = state["lotte"]

    # 1. Editorial satellite map grading + 2.5D tilted perspective over Jamsil / Seoul
    fr.grade_era(vintage=0.04, darken=0.28, desat=0.14)
    H_mat = fr.apply_perspective_25d(sky_hex="#07101C")

    sx, sy = fr.ll_to_screen(*JAMSIL_LL)
    jx, jy = CV.project_25d(sx, sy, H_mat)

    # Subtle live radar pulse on Jamsil Lotte World Tower site
    if 0 <= jx <= W and 0 <= jy <= H:
        pulse = (t * 1.1) % 1.0
        ctx.save()
        ctx.set_source_rgba(*CV.hex2rgb(BR.GOLD), (1.0 - pulse) * 0.72)
        ctx.set_line_width(3.4)
        ctx.arc(jx, jy, 12.0 + pulse * 44.0, 0, 2 * math.pi)
        ctx.stroke()
        ctx.set_source_rgb(*CV.hex2rgb(BR.CRIMSON))
        ctx.arc(jx, jy, 9.5, 0, 2 * math.pi)
        ctx.fill_preserve()
        ctx.set_source_rgb(*CV.hex2rgb(BR.CREAM))
        ctx.set_line_width(2.4)
        ctx.stroke()
        ctx.restore()

    # ============================================================
    # BEAT 1 (0.00–5.30s): 3-in-1 Hook + Real Swaying Lotte World Tower
    # ============================================================
    a_hook = _fade_window(t, 0.0, T_RIGID, fin=0.01, fout=0.28)
    if a_hook > 0.01:
        sc_hook = _lerp(0.94, 1.0, E.out_back(_clamp01(t / 0.35)))
        BR.hook_banner(
            ctx,
            HOOK_LINES[0],
            HOOK_LINES[1],
            kicker=HOOK_KICKER,
            W=W,
            y=418.0,
            scale=sc_hook,
            alpha=a_hook,
            accent=BR.GOLD,
            kicker_bg=BR.CRIMSON,
            t=t,
        )
        # Typhoon wind lines rushing past the swaying 555m real cutout!
        wind_a = _clamp01((t - 1.40) / 0.65) * a_hook
        _draw_wind_streamlines(ctx, 130.0, 610.0, 820.0, 560.0, t, alpha=wind_a, split_around_center=True)

        # Elastic sway increases smoothly as typhoon hits
        sway_amp = _lerp(8.0, 32.0, _clamp01((t - 1.60) / 1.20))
        sway_px = math.sin(t * 4.5) * sway_amp
        rise_u = E.out_cubic(_clamp01(t / 0.45))
        _draw_swaying_tower(
            ctx, lotte, CX, 1215.0 + (1.0 - rise_u) * 60.0, 590.0, sway_tip_px=sway_px, alpha=a_hook, slices=30,
        )
        # Clean height & flex indicator beside top tip
        if t >= 1.80:
            tip_a = _clamp01((t - 1.80) / 0.35) * a_hook
            ctx.save()
            ctx.set_source_rgba(*CV.hex2rgb(BR.GOLD), 0.92 * tip_a)
            ctx.set_line_width(3.4)
            ctx.move_to(CX - 48.0, 608.0)
            ctx.line_to(CX + 48.0, 608.0)
            ctx.stroke()
            typography.paint_text(
                ctx, "555m · 유연 흔들림", CX, 582.0, anchor="center",
                family="gmarket_bold", size=26, fill=(255, 212, 76, int(255 * tip_a)),
                stroke_width=6, stroke_fill=(14, 18, 26, int(235 * tip_a)), shadow_alpha=0,
            )
            ctx.restore()

    # ============================================================
    # BEAT 2 (5.30–14.95s): Rigid Snap vs Flexible Sway + Bart Wind Meme
    # ============================================================
    a_b2 = _fade_window(t, T_RIGID - 0.08, T_BRUSH + 0.05, fin=0.26, fout=0.26)
    if a_b2 > 0.01:
        # Fade header cleanly BEFORE meme PiP arrives at MEME_AT (9.03s), then return for T_SECRET (12.90s)!
        a_hdr2a = _fade_window(t, T_RIGID - 0.08, MEME_AT - 0.12, fin=0.22, fout=0.20)
        if a_hdr2a > 0.01:
            _draw_top_header(ctx, "일부러 흔들리게 지은 이유", y=335.0, accent=BR.GOLD, alpha=a_hdr2a)
        a_hdr2b = _fade_window(t, MEME_AT + MEME_DUR + 0.15, T_BRUSH, fin=0.22, fout=0.22)
        if a_hdr2b > 0.01:
            _draw_top_header(ctx, "안 무너지는 4가지 비밀!", y=335.0, accent=BR.CRIMSON, alpha=a_hdr2b)

        _draw_beat2_rigid_vs_flex(
            ctx, t, alpha=a_b2, scale=_lerp(0.94, 1.0, E.out_cubic(_clamp01((t - T_RIGID) / 0.35))),
        )

    # ============================================================
    # BEAT 3 (14.95–19.30s): Secret 1 — Tapered Brush Shape Breaks Wind Vortex
    # ============================================================
    a_b3 = _fade_window(t, T_BRUSH - 0.08, T_DIAGRID + 0.05, fin=0.26, fout=0.25)
    if a_b3 > 0.01:
        _draw_top_header(ctx, "비결 ① 붓 모양이 바람 분산", y=335.0, accent=BR.GOLD, alpha=a_b3)
        rect3 = _draw_archival_card(ctx, CX, 835.0, 640.0, 640.0, alpha=a_b3, dark_bg=True)
        ix, iy, iw, ih = rect3
        _draw_wind_streamlines(ctx, ix, iy + 30.0, iw, ih - 80.0, t, alpha=a_b3, split_around_center=True)
        _draw_swaying_tower(ctx, lotte, CX, iy + ih - 24.0, ih - 72.0, sway_tip_px=math.sin(t * 3.2) * 8.0, alpha=a_b3, slices=24)

        # Clean left/right tapered brush contour guides
        ctx.save()
        ctx.set_source_rgba(*CV.hex2rgb(BR.GOLD), 0.85 * a_b3)
        ctx.set_line_width(3.2)
        ctx.set_dash([10.0, 8.0])
        ctx.move_to(CX - 95.0, iy + ih - 32.0); ctx.line_to(CX - 34.0, iy + 55.0)
        ctx.move_to(CX + 95.0, iy + ih - 32.0); ctx.line_to(CX + 34.0, iy + 55.0)
        ctx.stroke()
        ctx.restore()

        typography.paint_text(
            ctx, "위로 좁아져 바람 소용돌이 차단", CX, iy + 34.0, anchor="center",
            family="gmarket_bold", size=26, fill=(255, 212, 76, int(255 * a_b3)), shadow_alpha=0,
        )

    # ============================================================
    # BEAT 4 (19.30–24.40s): Secret 2 — Top 120m Diagrid X-Braced Lattice
    # ============================================================
    a_b4 = _fade_window(t, T_DIAGRID - 0.08, T_40F + 0.05, fin=0.26, fout=0.25)
    if a_b4 > 0.01:
        _draw_top_header(ctx, "비결 ② 꼭대기 120m 격자 뼈대", y=335.0, accent=BR.GOLD, alpha=a_b4)
        rect4 = _draw_archival_card(ctx, CX, 835.0, 640.0, 640.0, alpha=a_b4, dark_bg=True)
        ix, iy, iw, ih = rect4

        ctx.save()
        _rounded_rect(ctx, ix, iy, iw, ih, 10.0)
        ctx.clip()
        # Zoom directly onto the real tower's upper 120m diagrid crown centered on SPIRE_AXIS_FRAC!
        sw, sh = float(lotte.get_width()), float(lotte.get_height())
        zoom_h = ih * 2.15
        sc = zoom_h / sh
        dw = sw * sc
        ctx.save()
        ctx.translate(CX - dw * SPIRE_AXIS_FRAC, iy + 32.0)
        ctx.scale(sc, sc)
        ctx.set_source_surface(lotte, 0, 0)
        ctx.get_source().set_filter(cairo.FILTER_BILINEAR)
        ctx.paint_with_alpha(a_b4)
        ctx.restore()

        # Animated golden diamond-grid (diagrid) trace hugging the real upper spire!
        grid_u = E.out_cubic(_clamp01((t - (T_DIAGRID + 0.35)) / 0.85))
        if grid_u > 0.02:
            ctx.set_source_rgba(*CV.hex2rgb(BR.GOLD), 0.90 * grid_u * a_b4)
            ctx.set_line_width(4.2)
            y_top = iy + 86.0
            y_bot = iy + ih - 72.0
            levels = 5
            for k in range(levels):
                ya = _lerp(y_top, y_bot, k / levels)
                yb = _lerp(y_top, y_bot, (k + 1) / levels)
                wa = _lerp(24.0, 82.0, k / levels)
                wb = _lerp(24.0, 82.0, (k + 1) / levels)
                # Crisp X-cross diagonals hugging the tapered facade
                ctx.move_to(CX - wa, ya); ctx.line_to(CX + wb, yb)
                ctx.move_to(CX + wa, ya); ctx.line_to(CX - wb, yb)
            ctx.stroke()

        # Bottom label badge strictly inside panel
        _rounded_rect(ctx, CX - 220.0, iy + ih - 66.0, 440.0, 48.0, 10.0)
        ctx.set_source_rgba(0.08, 0.11, 0.16, 0.90 * a_b4)
        ctx.fill_preserve()
        ctx.set_source_rgba(*CV.hex2rgb(BR.GOLD), 0.95 * a_b4)
        ctx.set_line_width(2.4)
        ctx.stroke()
        typography.paint_text(
            ctx, "102~123층 (120m) 바구니 격자 분산", CX, iy + ih - 41.0, anchor="center",
            family="gmarket_bold", size=24, fill=(255, 255, 255, int(255 * a_b4)), shadow_alpha=0,
        )
        ctx.restore()

    # ============================================================
    # BEAT 5 (24.40–29.90s): Secret 3 — 40F/76F/107F Bamboo-Node Steel Arms
    # ============================================================
    a_b5 = _fade_window(t, T_40F - 0.08, T_FOUNDATION + 0.05, fin=0.26, fout=0.25)
    if a_b5 > 0.01:
        _draw_top_header(ctx, "비결 ③ 40층마다 대나무 마디", y=335.0, accent=BR.CRIMSON, alpha=a_b5)
        _draw_beat5_bamboo_arms(ctx, lotte, t, alpha=a_b5, scale=1.0)

    # ============================================================
    # BEAT 6 (29.90–38.95s): Secret 4 — 38m Bedrock + 108 Piles + 6.5m Mat
    # ============================================================
    a_b6 = _fade_window(t, T_FOUNDATION - 0.08, T_CTA + 0.05, fin=0.26, fout=0.28)
    if a_b6 > 0.01:
        _draw_top_header(ctx, "비결 ④ 지하 38m 암반·초대형 판", y=335.0, accent=BR.GOLD, alpha=a_b6)
        _draw_beat6_foundation_cutaway(ctx, lotte, t, alpha=a_b6, scale=1.0)

    # ============================================================
    # BEAT 7 (38.95–44.50s): Debate CTA over Jamsil / Han River Map + Real Tower
    # ============================================================
    a_cta = _fade_window(t, T_CTA - 0.10, DURATION + 1.0, fin=0.35, fout=0.01)
    if a_cta > 0.01:
        # Real tower standing tall on Jamsil right above the CTA card!
        _draw_swaying_tower(ctx, lotte, CX, 785.0, 440.0, sway_tip_px=math.sin(t * 3.0) * 10.0, alpha=a_cta, slices=22)
        sc_cta = _lerp(0.90, 1.0, E.out_back(_clamp01((t - T_CTA) / 0.42)))
        BR.cta_question_card(
            ctx,
            "태풍 날 123층 전망대, 갈 수 있다?",
            option_a="짜릿해서 올라간다!",
            option_b="절대 못 올라간다",
            kicker="댓글로 알려주세요",
            W=W,
            y=975.0,
            scale=sc_cta,
            alpha=a_cta,
            t=t,
        )

    # Subtle top story progress bar
    BR.progress_bar(
        ctx,
        progress=t / DURATION,
        W=W,
        y=114.0,
        beat_marks=[
            T_RIGID / DURATION,
            T_BRUSH / DURATION,
            T_DIAGRID / DURATION,
            T_40F / DURATION,
            T_FOUNDATION / DURATION,
            T_CTA / DURATION,
        ],
        accent=BR.GOLD,
        alpha=0.88,
    )
