"""Ep.7 v2: 여름에 크리스마스를 맞는 국가가 있다?! 남반구 5개국 한여름 크리스마스 문화 지도 투어
(캐롤 BGM + 전 구간 눈송이 & 크리스마스 요정 조명 프레임 + 설명 100% 일치 현지 이미지 5종).

Style Overrides (docs/STYLE_GUIDE.md v2.2):
- Full-bleed 0px-margin 2.5D tilted perspective (`apply_perspective_25d`) + vibrant animated border-trace & wavefront flag painting.
- Festive Public Domain Christmas Carol BGM ("Jingle Bells & We Wish You a Merry Christmas") + sleigh_bells SFX.
- Multi-layer crystalline falling snowflakes overlay + warm twinkling Christmas fairy-light border on all 5 scene cards.
- 5 exact-match visuals (Surfing Santas & Shrimp BBQ editorial illustration, bright red Pohutukawa close-up, glowing Rio Lagoa floating tree,
  night sky filled with wish lanterns, sizzling charcoal Braai BBQ grill) + 2 verified GIPHY memes + boxless 70px kinetic subtitles.
"""
from __future__ import annotations

import math
import os

from engine import assets, brand, ease as E, geo, infographics, sprites, timing, transitions, typography
from engine.camera import CameraPath, View
from engine.canvas import Frame, project_25d

W, H, FPS = 1080, 1920, 30
TILE_PROVIDER = "s2"
ATTRIBUTION = True
MAX_LEVEL = 10

PDIR = os.path.dirname(os.path.abspath(__file__))
CUTOUTS_DIR = os.path.join(PDIR, "assets", "cutouts")

VO_OFFSET = 0.0
WDS = timing.Words(os.path.join(PDIR, "vo", "words.json"), offset=VO_OFFSET)
VO = [("vo/voice.wav", VO_OFFSET)]
MUSIC = ("christmas", -14.5)
DURATION = 54.60

# Exact word-locked beat timestamps
T_35C = WDS.at("35도")
T_AU = WDS.at("먼저 호주")
T_BONDI = WDS.at("본다이")
T_SURF = WDS.at("서핑하는")
T_SHRIMP = WDS.at("새우")

T_NZ = WDS.at("뉴질랜드엔")
T_REDFLOWER = WDS.at("붉은")
T_POHUTUKAWA = WDS.at("포후투카와")

T_BR = WDS.at("브라질은")
T_RIO = WDS.at("리우데자네이루")
T_BR_40C = WDS.at("40도")
T_FLOATING_TREE = WDS.at("호수")

T_AR = WDS.at("아르헨티나에선")
T_LANTERN = WDS.at("소원")
T_COLDMEAT = WDS.at("차가운")

T_ZA = WDS.at("남아프리카공화국에선")
T_WORM = WDS.at("튀긴")
T_BRAAI = WDS.at("숯불")

T_CTA = WDS.at("눈 오는")

# 3-in-1 Hook metadata (QA gate item #2)
HOOK_KICKER = "지구 반대편 크리스마스 지도"
HOOK_LINES = ("35도 한여름 크리스마스?!", "남반구 5개국의 반전 문화")

# Auto-built 2-4 word boxless kinetic subtitles synchronized to Gemini TTS
SUBTITLES = WDS.build_subtitles(max_words=4, max_chars=13)
HIGHLIGHTS = {
    "크리스마스": brand.GOLD_RGBA,
    "35도": brand.CRIMSON_RGBA,
    "한여름": brand.CRIMSON_RGBA,
    "호주": brand.GOLD_RGBA,
    "본다이": brand.GOLD_RGBA,
    "서핑": brand.GOLD_RGBA,
    "새우": brand.GOLD_RGBA,
    "뉴질랜드": brand.GOLD_RGBA,
    "붉은": brand.CRIMSON_RGBA,
    "포후투카와": brand.CRIMSON_RGBA,
    "브라질": brand.GOLD_RGBA,
    "40도": brand.CRIMSON_RGBA,
    "비단옷": brand.GOLD_RGBA,
    "수상": brand.GOLD_RGBA,
    "아르헨티나": brand.GOLD_RGBA,
    "풍등": brand.GOLD_RGBA,
    "남아프리카공화국": brand.GOLD_RGBA,
    "애벌레": brand.CRIMSON_RGBA,
    "브라이": brand.GOLD_RGBA,
    "화이트": brand.GOLD_RGBA,
}

# Real visually verified text-free GIPHY reaction memes (9.0% total <= 20%, <= 3.5s/clip)
MEMES = [
    dict(
        at=25.05,
        duration=2.55,
        src="giphy_5xtDarIN81U0KvlnzKo_sweating_james_mcavoy_gif.mp4",
        mode="pip",
        position="top_right",
        top_text="40도 폭염에",
        bottom_text="산타가 비단옷 입고 등장?!",
        sfx=[("bwek", 0.0), ("vine_boom", 0.14)],
    ),
    dict(
        at=41.25,
        duration=2.35,
        src="giphy_XCct4Twj5bx48HXtZU_discuss_mark_duplass_gif_by_abc_network.mp4",
        mode="pip",
        position="top_right",
        top_text="크리스마스 별미가",
        bottom_text="튀긴 애벌레라고?!",
        sfx=[("what", 0.0), ("vine_boom", 0.16)],
    ),
]

# Tactile SFX timeline with festive sleigh_bells accents!
SFX = [
    (0.05, "sleigh_bells", {"dur": 0.90, "gain": 0.65}),
    (0.12, "boom", {"gain": 0.56}),
    (T_35C, "thump", {"gain": 0.54}),
    (4.65, "riser", {"dur": 0.75, "gain": 0.40}),
    (4.90, "whoosh", {"dur": 0.95, "gain": 0.52}),
    (5.75, "sleigh_bells", {"dur": 0.65, "gain": 0.48}),
    (T_BONDI, "pop", {"f0": 520.0, "gain": 0.48}),
    (T_SHRIMP, "ding", {"gain": 0.48}),
    (15.30, "whoosh", {"dur": 0.85, "gain": 0.46}),
    (T_POHUTUKAWA, "sleigh_bells", {"dur": 0.65, "gain": 0.48}),
    (22.00, "riser", {"dur": 0.72, "gain": 0.40}),
    (22.18, "whoosh", {"dur": 0.95, "gain": 0.54}),
    (T_FLOATING_TREE, "sleigh_bells", {"dur": 0.75, "gain": 0.52}),
    (31.20, "whoosh", {"dur": 0.85, "gain": 0.46}),
    (T_LANTERN, "sleigh_bells", {"dur": 0.65, "gain": 0.46}),
    (38.75, "riser", {"dur": 0.72, "gain": 0.40}),
    (38.92, "whoosh", {"dur": 0.95, "gain": 0.54}),
    (T_BRAAI, "pop", {"f0": 580.0, "gain": 0.50}),
    (T_CTA, "sleigh_bells", {"dur": 0.95, "gain": 0.62}),
]

# Key Southern Hemisphere city coordinates
SYDNEY_LL = (151.27, -33.89)       # Bondi Beach, Sydney
AUCKLAND_LL = (174.76, -36.85)     # Auckland, New Zealand
RIO_LL = (-43.21, -22.97)          # Lagoa Rodrigo de Freitas, Rio
BUENOS_LL = (-58.38, -34.60)       # Buenos Aires, Argentina
CAPETOWN_LL = (18.42, -33.92)      # Cape Town, South Africa

# Auto-framed Views via View.fit_points + Full-Bleed 2.5D Pitch (ZERO black borders!)
V_HOOK = View.at(134.0, 12.0, 56.0, pitch=14.0)
V_AU = View.fit_points(
    [(113.5, -39.5), (154.0, -11.0), SYDNEY_LL],
    W=W, H=H, pad_left=0.14, pad_right=0.19, pad_top=0.22, pad_bottom=0.35, min_width_deg=44.0,
).tilted(19.0, 0.0)

V_NZ = View.fit_points(
    [(166.5, -46.8), (178.5, -34.4), AUCKLAND_LL],
    W=W, H=H, pad_left=0.15, pad_right=0.20, pad_top=0.22, pad_bottom=0.34, min_width_deg=15.0,
).tilted(21.0, -1.5)

V_BR = View.fit_points(
    [(-72.0, -33.5), (-35.0, 4.5), RIO_LL],
    W=W, H=H, pad_left=0.14, pad_right=0.19, pad_top=0.22, pad_bottom=0.35, min_width_deg=42.0,
).tilted(19.0, 1.2)

V_AR = View.fit_points(
    [(-73.0, -54.5), (-53.5, -22.0), BUENOS_LL],
    W=W, H=H, pad_left=0.15, pad_right=0.20, pad_top=0.22, pad_bottom=0.35, min_width_deg=26.0,
).tilted(20.0, -1.2)

V_ZA = View.fit_points(
    [(16.4, -35.0), (33.0, -22.0), CAPETOWN_LL],
    W=W, H=H, pad_left=0.15, pad_right=0.20, pad_top=0.22, pad_bottom=0.35, min_width_deg=20.0,
).tilted(20.0, 1.2)

V_CTA = View.at(56.0, 16.0, 116.0, pitch=10.0, bearing=0.0)

CAM = (
    CameraPath(V_HOOK, breathe_amp=0.0022)
    .fly(0.0, 5.65, V_AU, rho=1.18)
    .drift(5.65, 15.30, zoom=1.025)
    .fly(15.30, 16.25, V_NZ, rho=1.18)
    .drift(16.25, 22.10, zoom=1.025)
    .fly(22.10, 23.20, V_BR, rho=1.35)
    .drift(23.20, 31.20, zoom=1.025)
    .fly(31.20, 32.10, V_AR, rho=1.16)
    .drift(32.10, 38.85, zoom=1.025)
    .fly(38.85, 39.95, V_ZA, rho=1.32)
    .drift(39.95, 47.00, zoom=1.025)
    .fly(47.00, 48.20, V_CTA, rho=1.22)
    .punch(T_35C, 0.30, 0.95)
    .punch(T_POHUTUKAWA, 0.28, 0.96)
    .punch(T_FLOATING_TREE, 0.30, 0.95)
    .punch(T_BRAAI, 0.30, 0.95)
)


def camera(t: float) -> View:
    return CAM(t)


# Item #8 Safe-Zone Framing Verification (all 5 Southern Hemisphere cities verified!)
FRAME_CHECKS = [
    (9.5, [("시드니", *SYDNEY_LL)]),
    (19.5, [("오클랜드", *AUCKLAND_LL)]),
    (28.5, [("리우", *RIO_LL)]),
    (35.0, [("부에노스아이레스", *BUENOS_LL)]),
    (44.5, [("케이프타운", *CAPETOWN_LL)]),
]

# Pre-seeded deterministic snowflake particle table (multi-depth parallax + crystal/bokeh mix)
_SNOWFLAKES = [
    (
        (i * 197.3 + 41.0) % W,          # x0
        (i * 313.7 + 19.0) % H,          # y0
        3.2 + (i % 7) * 1.45,            # radius
        92.0 + (i % 5) * 34.0,           # fall speed px/s
        16.0 + (i % 4) * 10.0,           # sway amp px
        0.9 + (i % 6) * 0.28,            # sway freq
        (i * 1.13) % math.tau,           # phase
        i % 5 == 0,                      # is_crystal (6-spoke snowflake star)
    )
    for i in range(96)
]


def setup() -> dict:
    def _load(name: str):
        p = os.path.join(CUTOUTS_DIR, name)
        return assets.load_asset_surface(p, max_size=640, sticker=False) if os.path.exists(p) else None

    return {
        "au": geo.country("Australia"),
        "nz": geo.country("New Zealand"),
        "br": geo.country("Brazil"),
        "ar": geo.country("Argentina"),
        "za": geo.country("South Africa"),
        "bondi_photo": _load("bondi_santa_real.png"),
        "pohutukawa_photo": _load("pohutukawa_nz_real.png"),
        "rio_photo": _load("rio_tree_real.png"),
        "lanterns_photo": _load("argentina_lanterns_real.png"),
        "braai_photo": _load("braai_sa_real.png"),
    }


def _draw_snowfall(ctx, t: float, intensity: float = 1.0) -> None:
    """Magical multi-depth Christmas snowfall with glowing bokeh orbs and 6-point crystal stars."""
    if intensity <= 0.01:
        return
    n_flakes = max(24, int(len(_SNOWFLAKES) * min(1.0, 0.55 + 0.45 * intensity)))
    ctx.save()
    for idx in range(n_flakes):
        x0, y0, rad, vy, amp, freq, ph, is_star = _SNOWFLAKES[idx]
        y = (y0 + t * vy) % (H + 60.0) - 30.0
        x = (x0 + math.sin(t * freq + ph) * amp + t * 18.0) % (W + 60.0) - 30.0
        twinkle = 0.72 + 0.28 * math.sin(t * 2.8 + ph)
        a = min(0.92, (0.34 + 0.52 * (rad / 12.0)) * intensity * twinkle)

        # Soft icy-white halo glow
        ctx.arc(x, y, rad * 1.9, 0, math.tau)
        ctx.set_source_rgba(0.92, 0.96, 1.0, a * 0.22)
        ctx.fill()

        if is_star and rad >= 6.5:
            # Crisp 6-point crystalline snowflake star
            ctx.save()
            ctx.translate(x, y)
            ctx.rotate(t * 0.45 + ph)
            ctx.set_source_rgba(1.0, 1.0, 1.0, a * 0.92)
            ctx.set_line_width(1.8)
            r_arm = rad * 1.35
            for k in range(3):
                ang = k * math.pi / 3.0
                dx, dy = math.cos(ang) * r_arm, math.sin(ang) * r_arm
                ctx.move_to(-dx, -dy)
                ctx.line_to(dx, dy)
            ctx.stroke()
            ctx.restore()
        else:
            ctx.arc(x, y, rad, 0, math.tau)
            ctx.set_source_rgba(1.0, 1.0, 1.0, a * 0.86)
            ctx.fill()
    ctx.restore()


def _draw_festive_garland_lights(ctx, t: float, alpha: float = 0.92) -> None:
    """Subtle top Christmas fairy-light garland arc with warm twinkling red/gold/green bulbs."""
    if alpha <= 0.01:
        return
    ctx.save()
    # Thin dark evergreen garland cord draping gently across very top (y=30..78, well above header y=212)
    ctx.set_line_width(3.2)
    ctx.set_source_rgba(0.08, 0.32, 0.18, 0.72 * alpha)
    ctx.move_to(0, 42)
    ctx.curve_to(270, 96, 810, 96, W, 42)
    ctx.stroke()

    bulb_colors = [
        (0.95, 0.24, 0.24),  # Christmas Crimson
        (1.00, 0.84, 0.28),  # Warm Gold
        (0.22, 0.82, 0.44),  # Pine Green
        (1.00, 0.95, 0.78),  # Warm Fairy White
    ]
    for i in range(13):
        u = (i + 0.5) / 13.0
        bx = u * W
        # Cubic bezier sag
        by = 42.0 + 4.0 * u * (1.0 - u) * 44.0
        r, g, b = bulb_colors[i % len(bulb_colors)]
        tw = 0.65 + 0.35 * math.sin(t * 4.2 + i * 1.1)
        # Soft festive bokeh halo
        ctx.arc(bx, by + 6, 18.0 * tw, 0, math.tau)
        ctx.set_source_rgba(r, g, b, 0.24 * alpha * tw)
        ctx.fill()
        # Crisp bulb core
        ctx.arc(bx, by + 6, 5.5, 0, math.tau)
        ctx.set_source_rgba(r, g, b, 0.95 * alpha * tw)
        ctx.fill()
    ctx.restore()


def _draw_photo_card(
    ctx,
    surf,
    cx: float,
    cy: float,
    box_w: float = 478.0,
    box_h: float = 284.0,
    caption: str = "",
    scale: float = 1.0,
    alpha: float = 1.0,
    crop_y_bias: float = 0.5,
    t: float = 0.0,
) -> None:
    """Crisp festive Christmas photo inset card with cream/crimson border, shadow, fairy dots & gold caption pill."""
    if surf is None or alpha <= 0.01 or scale <= 0.01:
        return
    import cairo as _cairo
    rad = 22.0
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)

    def _rrect(x, y, w, h, r):
        ctx.new_path()
        ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
        ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
        ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
        ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
        ctx.close_path()

    # Drop shadow
    _rrect(-box_w / 2 - 4, -box_h / 2 + 12, box_w + 8, box_h + 8, rad + 4)
    ctx.set_source_rgba(0.03, 0.05, 0.09, 0.54 * alpha)
    ctx.fill()

    # Festive warm cream frame with Christmas crimson outer accent ring
    _rrect(-box_w / 2 - 9, -box_h / 2 - 9, box_w + 18, box_h + 18, rad + 5)
    ctx.set_source_rgba(0.98, 0.96, 0.92, 0.98 * alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.76, 0.16, 0.18, 0.96 * alpha)
    ctx.set_line_width(5.0)
    ctx.stroke()

    # Clipped cover-fit image
    ctx.save()
    _rrect(-box_w / 2, -box_h / 2, box_w, box_h, rad - 3)
    ctx.clip()
    sw, sh = surf.get_width(), surf.get_height()
    sc = max(box_w / max(1, sw), box_h / max(1, sh))
    draw_w, draw_h = sw * sc, sh * sc
    ox = -draw_w / 2.0
    extra_h = max(0.0, draw_h - box_h)
    oy = -box_h / 2.0 - extra_h * crop_y_bias
    ctx.translate(ox, oy)
    ctx.scale(sc, sc)
    pat = _cairo.SurfacePattern(surf)
    pat.set_filter(_cairo.FILTER_BILINEAR)
    ctx.set_source(pat)
    ctx.paint_with_alpha(alpha)
    ctx.restore()

    # Subtle twinkling gold corner sparkle dots on card frame
    for idx, (dx, dy) in enumerate((
        (-box_w / 2 + 8, -box_h / 2 - 8),
        (box_w / 2 - 8, -box_h / 2 - 8),
        (-box_w / 2 + 8, box_h / 2 + 8),
        (box_w / 2 - 8, box_h / 2 + 8),
    )):
        tw = 0.65 + 0.35 * math.sin(t * 5.0 + idx * 1.4)
        ctx.arc(dx, dy, 5.0, 0, math.tau)
        ctx.set_source_rgba(1.0, 0.85, 0.30, 0.92 * alpha * tw)
        ctx.fill()

    if caption:
        pw = min(box_w - 24.0, max(230.0, len(caption) * 18.0 + 40.0))
        ph = 42.0
        _rrect(-box_w / 2 + 12, -box_h / 2 + 12, pw, ph, 14.0)
        ctx.set_source_rgba(0.08, 0.10, 0.15, 0.88 * alpha)
        ctx.fill()
        typography.paint_text(
            ctx, caption, -box_w / 2 + 12 + pw / 2, -box_h / 2 + 12 + ph / 2 + 1,
            anchor="center", alpha=alpha, family="gmarket_bold", size=21,
            fill=brand.GOLD_RGBA, stroke_width=0, shadow_alpha=0,
        )
    ctx.restore()


def _country_header(ctx, text: str, sub: str, alpha: float) -> None:
    """Clean editorial country identifier inside top safe zone (no box, no progress bar)."""
    if alpha <= 0.01:
        return
    typography.paint_text(
        ctx, text, 540, 212, anchor="center", alpha=alpha,
        family="gmarket_bold", size=54, fill=(255, 255, 255, 255),
        stroke_width=7, stroke_fill=(14, 18, 28, 245), shadow_offset=(0, 5), shadow_blur=10,
    )
    if sub:
        typography.paint_text(
            ctx, sub, 540, 268, anchor="center", alpha=alpha * 0.96,
            family="gmarket_bold", size=30, fill=brand.GOLD_RGBA,
            stroke_width=4, stroke_fill=(14, 18, 28, 235), shadow_offset=(0, 3), shadow_blur=6,
        )


def _city_pin(ctx, x: float, y: float, label: str, alpha: float, color=(255, 212, 76)) -> None:
    """Crisp upright city beacon + bold outlined Korean label projected onto 2.5D map."""
    if alpha <= 0.01:
        return
    ctx.save()
    ctx.arc(x, y, 13.0, 0, math.tau)
    ctx.set_source_rgba(color[0] / 255.0, color[1] / 255.0, color[2] / 255.0, 0.35 * alpha)
    ctx.fill()
    ctx.arc(x, y, 8.0, 0, math.tau)
    ctx.set_source_rgba(color[0] / 255.0, color[1] / 255.0, color[2] / 255.0, 0.98 * alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.06, 0.08, 0.12, 0.95 * alpha)
    ctx.set_line_width(3.0)
    ctx.stroke()
    ctx.restore()
    typography.paint_text(
        ctx, label, x, y - 28, anchor="center", alpha=alpha,
        family="gmarket_bold", size=30, fill=(255, 255, 255, 255),
        stroke_width=6, stroke_fill=(12, 16, 24, 245), shadow_offset=(0, 3), shadow_blur=6,
    )


def _paint_country_vivid(
    fr: Frame,
    shape,
    flag_code: str,
    t: float,
    t_start: float,
    a: float,
    glow_color: str = "#FFD44C",
    flag_alpha: float = 0.86,
) -> list:
    """Vibrant animated country painting: real-time border trace + glowing wavefront flag wipe."""
    paint_p = E.out_cubic(E.clamp((t - t_start) / 0.95))
    sr = fr.spotlight(
        shape, dim_alpha=0.44 * a, glow_color=glow_color,
        border_w=3.4, border_progress=paint_p, alpha=a,
    )
    fr.fill_flag(sr, flag_code, alpha=flag_alpha * a, wipe=paint_p, preserve_relief=0.14, fit_main_ring=True)
    fr.glow_stroke(sr, width=3.4, color="#FFFFFF", glow_color=glow_color, alpha=a, progress=paint_p, glow=12.0, glow_alpha=0.45)
    return sr


def _draw_equator(fr: Frame, alpha: float) -> None:
    """Glowing dashed crimson-gold Equator line (lat=0°) during Northern→Southern crossing."""
    if alpha <= 0.01:
        return
    ctx = fr.ctx
    x0, y0 = fr.pt(60.0, 0.0)
    x1, y1 = fr.pt(180.0, 0.0)
    ctx.save()
    ctx.set_line_width(6.0)
    ctx.set_dash([20, 12])
    ctx.set_source_rgba(1.0, 0.42, 0.35, 0.88 * alpha)
    ctx.move_to(x0, y0)
    ctx.line_to(x1, y1)
    ctx.stroke()
    ctx.set_dash([])
    ctx.restore()


def draw(fr: Frame, s: dict) -> None:
    t = fr.t
    ctx = fr.ctx

    fr.grade_era(vintage=0.0, darken=0.10, desat=0.02)

    # ── 1. EQUATOR LINE + VIVID ANIMATED COUNTRY PAINTING + FLIGHT ARCS (Flat Mercator Pass) ──
    a_eq = E.envelope(t, 0.80, 5.45, fade_in=0.35, fade_out=0.40)
    if a_eq > 0.01:
        _draw_equator(fr, a_eq)

    # Golden dashed flight arcs between Southern Hemisphere countries
    if 15.20 <= t <= 16.65:
        fr.arc(SYDNEY_LL, AUCKLAND_LL, progress=E.out_cubic(E.clamp((t - 15.20) / 0.85)), color="#FFD44C", width=5.5, bend=-0.25, dash=[12, 8], alpha=E.envelope(t, 15.20, 16.65, 0.15, 0.35))
    if 31.10 <= t <= 32.45:
        fr.arc(RIO_LL, BUENOS_LL, progress=E.out_cubic(E.clamp((t - 31.10) / 0.85)), color="#FFD44C", width=5.5, bend=0.22, dash=[12, 8], alpha=E.envelope(t, 31.10, 32.45, 0.15, 0.35))

    # 1. Australia (5.15 - 15.65s)
    a_au = E.envelope(t, 5.15, 15.65, fade_in=0.40, fade_out=0.35)
    if a_au > 0.01:
        _paint_country_vivid(fr, s["au"], "au", t, 5.45, a_au, glow_color="#FFD44C", flag_alpha=0.86)
        if t >= T_BONDI - 0.3:
            fr.ripple_waves(*SYDNEY_LL, t, color="#FF6B6B", max_r=140.0, alpha=0.92 * a_au)

    # 2. New Zealand (15.45 - 22.55s)
    a_nz = E.envelope(t, 15.45, 22.55, fade_in=0.35, fade_out=0.35)
    if a_nz > 0.01:
        _paint_country_vivid(fr, s["nz"], "nz", t, 15.70, a_nz, glow_color="#EF4444", flag_alpha=0.88)
        if t >= T_REDFLOWER - 0.2:
            fr.ripple_waves(*AUCKLAND_LL, t, color="#EF4444", max_r=135.0, alpha=0.92 * a_nz)

    # 3. Brazil (22.35 - 31.55s)
    a_br = E.envelope(t, 22.35, 31.55, fade_in=0.40, fade_out=0.35)
    if a_br > 0.01:
        _paint_country_vivid(fr, s["br"], "br", t, 22.65, a_br, glow_color="#34D399", flag_alpha=0.86)
        if t >= T_FLOATING_TREE - 0.3:
            fr.ripple_waves(*RIO_LL, t, color="#FFD44C", max_r=145.0, alpha=0.92 * a_br)

    # 4. Argentina (31.35 - 39.20s)
    a_ar = E.envelope(t, 31.35, 39.20, fade_in=0.35, fade_out=0.35)
    if a_ar > 0.01:
        _paint_country_vivid(fr, s["ar"], "ar", t, 31.60, a_ar, glow_color="#60A5FA", flag_alpha=0.88)
        if t >= T_LANTERN - 0.2:
            fr.ripple_waves(*BUENOS_LL, t, color="#FFD44C", max_r=135.0, alpha=0.92 * a_ar)

    # 5. South Africa (39.05 - 47.30s)
    a_za = E.envelope(t, 39.05, 47.30, fade_in=0.40, fade_out=0.35)
    if a_za > 0.01:
        _paint_country_vivid(fr, s["za"], "za", t, 39.35, a_za, glow_color="#F59E0B", flag_alpha=0.88)
        if t >= T_BRAAI - 0.3:
            fr.ripple_waves(*CAPETOWN_LL, t, color="#F97316", max_r=140.0, alpha=0.92 * a_za)

    # Ending CTA: All 5 Southern Hemisphere countries illuminated in vivid flags
    a_cta = E.envelope(t, T_CTA - 0.25, DURATION + 1.0, fade_in=0.5, fade_out=0.1)
    if a_cta > 0.01:
        for key, code in (("au", "au"), ("nz", "nz"), ("br", "br"), ("ar", "ar"), ("za", "za")):
            sr_c = fr.screen_rings(fr.wrap_rings(s[key].merc_rings))
            fr.fill_flag(sr_c, code, alpha=0.90 * a_cta, fit_main_ring=True)
            fr.glow_stroke(sr_c, width=3.0, color="#FFD44C", glow_color="#FFD44C", alpha=a_cta)

    # ── 2. FULL-BLEED 2.5D PERSPECTIVE WARP (0px BLACK MARGINS!) ──
    H_mat = fr.apply_perspective_25d()

    # ── 2.5 MAGICAL CHRISTMAS SNOWFALL & TOP FAIRY-LIGHT GARLAND ──
    # Heavy magical snowfall on winter intro (0-5.4s) & white-vs-summer finale (47-54.6s), gentle snowfall throughout!
    snow_int = 0.56
    if t < 5.6:
        snow_int = 1.0 - 0.44 * E.clamp((t - 4.4) / 1.2)
    elif t >= T_CTA - 0.4:
        snow_int = 0.56 + 0.44 * E.clamp((t - (T_CTA - 0.4)) / 0.8)
    _draw_snowfall(ctx, t, intensity=snow_int)
    _draw_festive_garland_lights(ctx, t, alpha=0.94)

    # ── 3. PROJECTED CITY PINS & UPRIGHT VISUAL STORYTELLING ──
    a_eq_lbl = E.envelope(t, 2.55, 5.20, fade_in=0.28, fade_out=0.35)
    if a_eq_lbl > 0.01:
        _, ey = project_25d(*fr.pt(134.0, 0.0), H_mat)
        typography.paint_text(
            ctx, "적도 (EQUATOR 0°) ↓ 남반구 한여름", 540.0, max(580.0, min(1080.0, ey - 32)),
            anchor="center", alpha=a_eq_lbl, family="gmarket_bold", size=30, fill=(255, 224, 130, 255),
            stroke_width=6, stroke_fill=(14, 18, 28, 245), shadow_offset=(0, 3), shadow_blur=6,
        )

    # Hook Banner (0.0 - 3.60s) & Big Question (3.20 - 4.75s)
    a_hb = E.envelope(t, 0.0, 3.60, fade_in=0.18, fade_out=0.35)
    if a_hb > 0.01:
        brand.hook_banner(
            ctx, HOOK_LINES[0], HOOK_LINES[1], kicker=HOOK_KICKER,
            W=W, y=410.0, scale=E.out_back(E.clamp(t / 0.32)), alpha=a_hb, t=t,
        )
    a_hq = E.envelope(t, 3.20, 4.75, fade_in=0.2, fade_out=0.25)
    if a_hq > 0.01:
        sprites.hook_question(ctx, 540, 820, scale=1.20, symbol="?!", alpha=a_hq, t=t)

    # Clean Editorial Country Headers (inside top safe zone)
    if a_au > 0.01:
        _country_header(ctx, "호주 · 본다이 비치", "35°C 산타 서핑 & 새우 BBQ", E.envelope(t, 5.75, 15.35, 0.25, 0.3))
    if a_nz > 0.01:
        _country_header(ctx, "뉴질랜드 · 오클랜드", "붉은 꽃나무 '포후투카와'", E.envelope(t, 15.90, 22.25, 0.25, 0.3))
    if a_br > 0.01:
        _country_header(ctx, "브라질 · 리우데자네이루", "40°C 비단옷 산타 & 수상 트리", E.envelope(t, 23.00, 31.25, 0.25, 0.3))
    if a_ar > 0.01:
        _country_header(ctx, "아르헨티나 · 부에노스아이레스", "자정 소원 풍등 & 냉고기 만찬", E.envelope(t, 31.80, 38.90, 0.25, 0.3))
    if a_za > 0.01:
        _country_header(ctx, "남아프리카공화국", "튀긴 애벌레 & 야외 숯불 '브라이'", E.envelope(t, 39.65, 47.00, 0.25, 0.3))

    # 1. Australia: Sydney pin + Surfing Santas & Shrimp BBQ editorial scene + stat card
    if a_au > 0.01 and t >= 6.2:
        sx, sy = project_25d(*fr.pt(*SYDNEY_LL), H_mat)
        _city_pin(ctx, sx, sy, "시드니 · 본다이 비치", E.envelope(t, 6.2, 15.35, 0.25, 0.25))
    a_bondi = E.envelope(t, T_BONDI - 0.15, 15.35, fade_in=0.22, fade_out=0.28)
    if a_bondi > 0.01:
        pop_b = E.out_back(E.clamp((t - (T_BONDI - 0.15)) / 0.34))
        _draw_photo_card(
            ctx, s.get("bondi_photo"), cx=540.0, cy=1085.0, box_w=476.0, box_h=282.0,
            caption="산타 모자 서핑 + 새우 BBQ", scale=pop_b, alpha=a_bondi, crop_y_bias=0.58, t=t,
        )
        sprites.person(ctx, 180, 1175, scale=1.46, role="cosplay", action="cheer", mood="happy", t=t, pop_p=E.clamp((t - T_BONDI + 0.15) / 0.35), alpha=a_bondi)
    a_shrimp = E.envelope(t, T_SHRIMP - 0.35, 15.35, fade_in=0.20, fade_out=0.25)
    if a_shrimp > 0.01:
        infographics.cream_card(
            ctx, 515, 455, "해변 서핑 + 새우 BBQ", "칠면조 대신 한여름 해변 파티", kicker="호주 12월 25일 풍경",
            width=640, height=148, headline_size=40, accent="#D63830", alpha=a_shrimp,
            scale=E.out_back(E.clamp((t - (T_SHRIMP - 0.35)) / 0.30)),
        )

    # 2. New Zealand: Auckland pin + REAL bright red blooming Pohutukawa flowers close-up + callout
    if a_nz > 0.01 and t >= 16.2:
        ax, ay = project_25d(*fr.pt(*AUCKLAND_LL), H_mat)
        _city_pin(ctx, ax, ay, "오클랜드", E.envelope(t, 16.2, 22.15, 0.25, 0.25))
    a_poh = E.envelope(t, T_REDFLOWER - 0.20, 22.15, fade_in=0.22, fade_out=0.28)
    if a_poh > 0.01:
        pop_p = E.out_back(E.clamp((t - (T_REDFLOWER - 0.20)) / 0.34))
        _draw_photo_card(
            ctx, s.get("pohutukawa_photo"), cx=540.0, cy=1085.0, box_w=476.0, box_h=282.0,
            caption="12월 만개 · 붉은 포후투카와", scale=pop_p, alpha=a_poh, crop_y_bias=0.50, t=t,
        )
        typography.speech_callout(
            ctx, "전나무 대신 붉은 꽃 트리!", 480, 495, pointer="down", bg="#FFEBEB", size=34,
            scale=E.out_back(E.clamp((t - T_POHUTUKAWA + 0.35) / 0.30)), alpha=a_poh, t=t,
        )

    # 3. Brazil: Rio pin + REAL huge sparkling Lagoa floating tree at twilight (appears AFTER sweating meme clears at 27.60s!)
    if a_br > 0.01 and t >= 23.4:
        rx, ry = project_25d(*fr.pt(*RIO_LL), H_mat)
        _city_pin(ctx, rx, ry, "리우데자네이루", E.envelope(t, 23.4, 31.25, 0.25, 0.25))
    a_rio = E.envelope(t, T_FLOATING_TREE - 0.20, 31.25, fade_in=0.22, fade_out=0.28)
    if a_rio > 0.01:
        pop_r = E.out_back(E.clamp((t - (T_FLOATING_TREE - 0.20)) / 0.34))
        _draw_photo_card(
            ctx, s.get("rio_photo"), cx=540.0, cy=1085.0, box_w=476.0, box_h=282.0,
            caption="리우 호수 · 세계 최대 수상 트리", scale=pop_r, alpha=a_rio, crop_y_bias=0.45, t=t,
        )
        sprites.person(ctx, 180, 1175, scale=1.46, role="graduate", action="cheer", mood="happy", t=t, pop_p=E.clamp((t - T_FLOATING_TREE + 0.20) / 0.35), alpha=a_rio)

    # 4. Argentina: Buenos Aires pin + REAL night sky full of glowing wish lanterns + cold feast card
    if a_ar > 0.01 and t >= 32.0:
        bx, by = project_25d(*fr.pt(*BUENOS_LL), H_mat)
        _city_pin(ctx, bx, by, "부에노스아이레스", E.envelope(t, 32.0, 38.85, 0.25, 0.25))
    a_lan = E.envelope(t, T_LANTERN - 0.25, 38.85, fade_in=0.22, fade_out=0.28)
    if a_lan > 0.01:
        pop_l = E.out_back(E.clamp((t - (T_LANTERN - 0.25)) / 0.34))
        _draw_photo_card(
            ctx, s.get("lanterns_photo"), cx=540.0, cy=1085.0, box_w=476.0, box_h=282.0,
            caption="이브 자정 · 하늘 가득 소원 풍등", scale=pop_l, alpha=a_lan, crop_y_bias=0.45, t=t,
        )
    a_cold = E.envelope(t, T_COLDMEAT - 0.45, 38.85, fade_in=0.20, fade_out=0.25)
    if a_cold > 0.01:
        infographics.cream_card(
            ctx, 515, 455, "아이스 와인 + 냉고기", "무더위 피하는 이브 자정 만찬", kicker="아르헨티나 여름 성탄",
            width=640, height=148, headline_size=42, accent="#1D4ED8", alpha=a_cold,
            scale=E.out_back(E.clamp((t - (T_COLDMEAT - 0.45)) / 0.30)),
        )

    # 5. South Africa: Cape Town pin + REAL sizzling charcoal Braai BBQ grill (appears AFTER caterpillar meme clears at 43.60s!)
    if a_za > 0.01 and t >= 40.0:
        cx_za, cy_za = project_25d(*fr.pt(*CAPETOWN_LL), H_mat)
        _city_pin(ctx, cx_za, cy_za, "케이프타운", E.envelope(t, 40.0, 46.95, 0.25, 0.25))
    a_braai = E.envelope(t, T_BRAAI - 0.85, 46.95, fade_in=0.22, fade_out=0.28)
    if a_braai > 0.01:
        pop_z = E.out_back(E.clamp((t - (T_BRAAI - 0.85)) / 0.34))
        _draw_photo_card(
            ctx, s.get("braai_photo"), cx=540.0, cy=1085.0, box_w=476.0, box_h=282.0,
            caption="남아공 야외 숯불 BBQ '브라이'", scale=pop_z, alpha=a_braai, crop_y_bias=0.58, t=t,
        )
        sprites.person(ctx, 180, 1175, scale=1.46, role="graduate", action="cheer", mood="happy", t=t, pop_p=E.clamp((t - (T_BRAAI - 0.85)) / 0.35), alpha=a_braai)

    # ── INTERCONTINENTAL BILLOWING CLOUD FLY-THROUGH TRANSITIONS ──
    if 4.70 <= t <= 5.88:
        transitions.cloud_wipe(fr, progress=(t - 4.70) / 1.18, seed=31, direction="left_to_right")
    if 22.05 <= t <= 23.23:
        transitions.cloud_wipe(fr, progress=(t - 22.05) / 1.18, seed=37, direction="right_to_left")
    if 38.80 <= t <= 39.98:
        transitions.cloud_wipe(fr, progress=(t - 38.80) / 1.18, seed=43, direction="right_to_left")

    # Ending Debate CTA Card (47.05 - 54.60s)
    if a_cta > 0.01:
        brand.cta_question_card(
            ctx, "나의 로망 크리스마스는?", option_a="눈 오는 화이트", option_b="서핑하는 한여름",
            kicker="댓글로 취향 픽!", W=W, y=1040.0,
            scale=E.out_back(E.clamp((t - (T_CTA - 0.2)) / 0.35)), alpha=a_cta, t=t,
        )

    # ── 5. BOXLESS KINETIC SUBTITLES (Gmarket Sans Bold 70px, NO BOX, SSOT v2.2!) ──
    sub_txt, sub_a, sub_age = timing.active_subtitle_ex(SUBTITLES, t)
    if sub_txt and sub_a > 0.01:
        typography.voiceover_subtitle(
            ctx, sub_txt, alpha=sub_a, W=W, y=1365.0, size=70, age=sub_age,
            highlights=HIGHLIGHTS, max_chars_per_line=12, style="kinetic",
        )
