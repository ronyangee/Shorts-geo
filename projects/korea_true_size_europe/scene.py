"""Ep.9: 한국 지도를 똑 떼서 유럽에 올려놓으면 생기는 소름 돋는 일 (2.8D True-Size Map Drag & Drop).

Style (docs/STYLE_GUIDE.md — Clean 2.8D Editorial Map Documentary Standard):
- True 2.8D floating extruded 3D South Korea map piece (`Shape.moved_to` spherical true-size re-projection +
  post-warp `H_mat` vertex projection + 14px 3D extruded bevel walls + floating cast ground shadow + impact rings).
- Constant 2-3s visual beat rhythm from 0.0s (Korea peels off -> swoops to Europe -> slams Belgium/Lux ->
  slides & slams Switzerland -> covers NL+BE combined -> 27 smaller European nations cascade -> ONLY 5 more populous ->
  snaps magnetically back into Korea -> epic zoom-out revealing China 95x & Russia 170x).
- Strict Mobile YouTube Shorts Safe Zone: top headers at y>=290px (clear of mobile `<`/Search/`...` bar),
  max 1-2 concise text elements per screen, >=2.5s card dwell, auto-fitted cards (`show_checkbox=False`),
  zero mascot stickers, zero floating emojis, 1 clean text-free Joey Tribbiani GIPHY meme (4.9%).
"""
from __future__ import annotations

import math
import os

import cairo
import numpy as np

from engine import brand, ease as E, geo, infographics, timing, transitions, typography
from engine.camera import CameraPath, View
from engine.canvas import Frame, hex2rgb, load_flag, project_25d, rings_bbox

W, H, FPS = 1080, 1920, 30
TILE_PROVIDER = "s2"
ATTRIBUTION = True
MAX_LEVEL = 10

PDIR = os.path.dirname(os.path.abspath(__file__))

VO_OFFSET = 0.0
WDS = timing.Words(os.path.join(PDIR, "vo", "words.json"), offset=VO_OFFSET)
VO = [("vo/voice.wav", VO_OFFSET)]
MUSIC = ("contemplative", -16.0)
DURATION = 38.60

# Exact word-locked beat timestamps from Whisper alignment
T_PLUCK = WDS.at("똑 떼서")
T_TO_EU = WDS.at("유럽에")
T_DISAPPEAR = WDS.at("사라집니다")
T_BELUX = WDS.at("벨기에와")
T_SWISS = WDS.at("스위스까지")
T_NL_BE = WDS.at("네덜란드랑")
T_HALF_EU = WDS.at("절반")
T_POP = WDS.at("인구는")
T_FIVE = WDS.at("딱 5곳뿐입니다")
T_WHY_SMALL = WDS.at("그럼 왜")
T_SNAP_BACK = WDS.at("딱 꽂아보면")
T_CHINA = WDS.at("95배")
T_RUSSIA = WDS.at("170배")
T_PUNCHLINE = WDS.at("한국이 작은")

# 3-in-1 Hook metadata (QA gate item #2)
HOOK_KICKER = "실제 크기 지도 실험"
HOOK_LINES = ("한국 지도를 똑 떼서", "유럽에 올리면?!")

# Boxless 70px Gmarket Sans Bold kinetic subtitles
SUBTITLES = WDS.build_subtitles(max_words=4, max_chars=13)
HIGHLIGHTS = {
    "한국": brand.GOLD_RGBA,
    "똑": brand.CRIMSON_RGBA,
    "유럽에": brand.GOLD_RGBA,
    "사라집니다": brand.CRIMSON_RGBA,
    "벨기에와": brand.GOLD_RGBA,
    "룩셈부르크": brand.GOLD_RGBA,
    "스위스까지": brand.GOLD_RGBA,
    "네덜란드랑": brand.GOLD_RGBA,
    "절반": brand.CRIMSON_RGBA,
    "인구는": brand.GOLD_RGBA,
    "5곳뿐입니다": brand.CRIMSON_RGBA,
    "꽂아보면": brand.GOLD_RGBA,
    "95배": brand.CRIMSON_RGBA,
    "중국": brand.CRIMSON_RGBA,
    "170배": brand.CRIMSON_RGBA,
    "러시아가": brand.CRIMSON_RGBA,
    "이웃": brand.GOLD_RGBA,
    "컸을": brand.GOLD_RGBA,
}

# 1 single verified text-free GIPHY meme (Joey Tribbiani slow realization, 1.9s = 4.9% <= 20%)
MEMES = [
    dict(
        at=21.55,
        duration=1.90,
        src="giphy_11ykUODgXjAXZu_matt_leblanc_friends_gif.mp4",
        mode="pip",
        position="top_right",
        top_text="유럽 전체에서 한국보다",
        bottom_text="인구 많은 나라가 딱 5곳?!",
        sfx=[("what", 0.0), ("vine_boom", 0.14)],
    ),
]

# Realistic tectonic Foley SFX synced to every bedrock rip, 2.8D drag, continental drop-slam & titan reveal
SFX = [
    (0.05, "boom", {"gain": 0.50}),
    (0.38, "earth_rip", {"dur": 1.65, "gain": 0.94}),     # Realistic cracking bedrock + earthquake rumble + rockfall!
    (2.15, "whoosh", {"dur": 0.92, "gain": 0.54}),
    (T_BELUX + 0.52, "earth_slam", {"dur": 0.82, "gain": 0.86}),   # Heavy stone-slab slam #1: Belgium + Lux
    (T_SWISS - 0.30, "whoosh", {"dur": 0.55, "gain": 0.44}),
    (T_SWISS + 0.35, "earth_slam", {"dur": 0.82, "gain": 0.86}),   # Heavy stone-slab slam #2: Switzerland
    (T_NL_BE - 0.15, "whoosh", {"dur": 0.55, "gain": 0.46}),
    (T_NL_BE + 0.55, "earth_slam", {"dur": 0.82, "gain": 0.86}),   # Heavy stone-slab slam #3: NL + Belgium
    (T_HALF_EU - 0.25, "riser", {"dur": 0.60, "gain": 0.38}),
    (T_HALF_EU, "ding", {"gain": 0.54}),
    (T_POP, "whoosh", {"dur": 0.65, "gain": 0.44}),
    (18.10, "tick", {"gain": 0.42}),
    (18.44, "tick", {"gain": 0.42}),
    (18.78, "tick", {"gain": 0.44}),
    (19.12, "tick", {"gain": 0.44}),
    (19.46, "tick", {"gain": 0.46}),
    (23.50, "whoosh", {"dur": 0.95, "gain": 0.54}),
    (T_SNAP_BACK - 0.05, "earth_slam", {"dur": 0.95, "gain": 0.94}),  # Tectonic magnetic snap-back into Korea!
    (T_CHINA, "boom", {"gain": 0.66}),
    (T_RUSSIA, "boom", {"gain": 0.70}),
    (T_PUNCHLINE, "ding", {"gain": 0.50}),
]

# Geographic reference coordinates
KR_HOME_LL = (127.82, 36.38)
BELUX_LL = (5.05, 50.35)
SWISS_LL = (8.22, 46.82)
NL_BE_LL = (5.15, 51.35)
EU_PARK_LL = (7.20, 49.60)
CHINA_LL = (103.5, 35.8)
RUSSIA_LL = (94.0, 62.5)

# 24 European sovereign nations smaller than South Korea (~100,432 km²)
SMALLER_EU_NAMES = [
    "Belgium", "Luxembourg", "Netherlands", "Switzerland",
    "Portugal", "Hungary", "Austria", "Czechia", "Serbia", "Ireland",
    "Denmark", "Slovakia", "Croatia", "Bosnia and Herz.", "Estonia",
    "Latvia", "Lithuania", "Slovenia", "Albania", "Moldova",
    "North Macedonia", "Montenegro", "Cyprus", "Kosovo",
]

# Exactly 5 European countries more populous than South Korea (~51.7M)
POP_TOP5 = [
    ("ru_eu", "ru", "1. 러시아", (34.5, 56.8)),
    ("de", "de", "2. 독일", (11.6, 52.0)),
    ("gb", "gb", "3. 영국", (-2.2, 55.6)),
    ("fr_eu", "fr", "4. 프랑스", (1.6, 45.8)),
    ("it", "it", "5. 이탈리아", (14.4, 41.6)),
]

# Dynamic 2.8D Tilted Camera Views (continuous motion, ZERO black margins, ZERO 10s static hold!)
V_KR_START = View.at(127.8, 37.35, 12.0, pitch=22.0, bearing=-3.0)
V_EU_WIDE_IN = View.fit_points(
    [(2.5, 45.8), (11.2, 53.6), BELUX_LL, SWISS_LL],
    W=W, H=H, pad_left=0.14, pad_right=0.18, pad_top=0.22, pad_bottom=0.34, min_width_deg=17.5,
).tilted(24.5, 2.0)

V_BELUX = View.fit_points(
    [(2.4, 49.2), (7.6, 52.2), BELUX_LL],
    W=W, H=H, pad_left=0.15, pad_right=0.18, pad_top=0.22, pad_bottom=0.35, min_width_deg=10.8,
).tilted(26.0, -2.0)

V_SWISS = View.fit_points(
    [(5.6, 45.4), (10.8, 48.2), SWISS_LL],
    W=W, H=H, pad_left=0.15, pad_right=0.18, pad_top=0.22, pad_bottom=0.35, min_width_deg=10.8,
).tilted(26.0, 2.5)

V_NL_BE = View.fit_points(
    [(2.4, 49.4), (7.8, 53.6), NL_BE_LL],
    W=W, H=H, pad_left=0.14, pad_right=0.18, pad_top=0.22, pad_bottom=0.35, min_width_deg=11.8,
).tilted(25.0, -1.5)

V_EU_ALL = View.fit_points(
    [(-8.5, 37.5), (34.0, 60.0), (12.0, 49.0)],
    W=W, H=H, pad_left=0.08, pad_right=0.15, pad_top=0.22, pad_bottom=0.33, min_width_deg=48.0,
).tilted(18.5, 0.0)

V_EU_POP = View.fit_points(
    [(-8.0, 40.0), (41.0, 59.5), (12.0, 49.0)],
    W=W, H=H, pad_left=0.10, pad_right=0.15, pad_top=0.22, pad_bottom=0.33, min_width_deg=56.0,
).tilted(17.5, 0.5)

V_KR_RETURN = View.at(127.8, 36.4, 14.5, pitch=24.5, bearing=2.0)

V_GIANTS = View.fit_points(
    [(74.0, 22.0), (144.0, 68.5), KR_HOME_LL, CHINA_LL],
    W=W, H=H, pad_left=0.08, pad_right=0.14, pad_top=0.22, pad_bottom=0.33, min_width_deg=106.0,
).tilted(14.5, 0.0)

CAM = (
    CameraPath(V_KR_START, breathe_amp=0.0022)
    .drift(0.0, 2.20, zoom=1.08, dpitch=6.5, dbearing=2.5)
    .fly(2.20, 3.15, V_EU_WIDE_IN, rho=1.22)
    .drift(3.15, 4.85, zoom=1.03)
    .fly(4.85, 5.65, V_BELUX, rho=1.14)
    .drift(5.65, 7.25, zoom=1.02)
    .fly(7.25, 8.20, V_SWISS, rho=1.16)
    .drift(8.20, 10.65, zoom=1.02)
    .fly(10.65, 11.45, V_NL_BE, rho=1.16)
    .drift(11.45, 13.85, zoom=1.02)
    .fly(13.85, 14.95, V_EU_ALL, rho=1.18)
    .drift(14.95, 17.75, zoom=1.02)
    .fly(17.75, 18.85, V_EU_POP, rho=1.12)
    .drift(18.85, 23.50, zoom=1.02)
    .fly(23.50, 24.55, V_KR_RETURN, rho=1.25)
    .drift(24.55, 28.05, zoom=1.03)
    .fly(28.05, 31.60, V_GIANTS, rho=1.22)
    .drift(31.60, DURATION, zoom=1.015)
    .punch(T_PLUCK, 0.30, 0.94)
    .shake(0.42, dur=1.25, px=18.0, freq=40.0)          # Earthquake camera rumble while Korea rips free!
    .punch(T_BELUX + 0.52, 0.28, 0.94)
    .shake(T_BELUX + 0.52, dur=0.34, px=13.0, freq=36.0)
    .punch(T_SWISS + 0.35, 0.28, 0.94)
    .shake(T_SWISS + 0.35, dur=0.34, px=13.0, freq=36.0)
    .punch(T_NL_BE + 0.55, 0.28, 0.94)
    .shake(T_NL_BE + 0.55, dur=0.34, px=13.0, freq=36.0)
    .punch(T_SNAP_BACK - 0.05, 0.32, 0.93)
    .shake(T_SNAP_BACK - 0.05, dur=0.44, px=16.0, freq=36.0)
    .punch(T_CHINA, 0.28, 0.96)
    .punch(T_RUSSIA, 0.30, 0.95)
)


def camera(t: float) -> View:
    return CAM(t)


FRAME_CHECKS = [
    (6.2, [("벨기에·룩셈부르크", *BELUX_LL)]),
    (9.2, [("스위스", *SWISS_LL)]),
    (12.4, [("네덜란드·벨기에", *NL_BE_LL)]),
    (20.5, [("독일", 10.4, 51.2), ("영국", -2.2, 54.4), ("프랑스", 2.4, 46.8), ("이탈리아", 12.6, 42.6)]),
    (33.5, [("한국", *KR_HOME_LL), ("중국", *CHINA_LL)]),
]


def setup() -> dict:
    fr_full = geo.country("France")
    fr_eu = geo.Shape([r for r in fr_full.rings if r[:, 0].mean() > -10.0 and r[:, 1].mean() > 35.0], name="France EU")

    ru_full = geo.country("Russia")
    ru_eurasia = geo.Shape([r for r in ru_full.rings if r[:, 0].min() > 0.0], name="Russia Eurasia")
    ru_eu = geo.Shape([r for r in ru_full.rings if r[:, 0].min() > 15.0 and r[:, 0].max() < 65.0] or ru_eurasia.rings, name="Russia EU")

    smaller_eu = [geo.country(n) for n in SMALLER_EU_NAMES]

    return {
        "kr": geo.country("South Korea"),
        "be": geo.country("Belgium"),
        "lu": geo.country("Luxembourg"),
        "ch": geo.country("Switzerland"),
        "nl": geo.country("Netherlands"),
        "de": geo.country("Germany"),
        "gb": geo.country("United Kingdom"),
        "fr_eu": fr_eu,
        "it": geo.country("Italy"),
        "ru_eu": ru_eurasia,
        "ru_eurasia": ru_eurasia,
        "cn": geo.country("China"),
        "smaller_eu": smaller_eu,
    }


def _header(ctx, title: str, sub: str, alpha: float) -> None:
    """Clean editorial header STRICTLY below mobile Shorts top bar (y=292 >= 275px!)."""
    if alpha <= 0.01:
        return
    typography.paint_text(
        ctx, title, 540.0, 292.0, anchor="center", alpha=alpha,
        family="gmarket_bold", size=48, fill=(255, 255, 255, 255),
        stroke_width=7, stroke_fill=(12, 16, 24, 245), shadow_offset=(0, 5), shadow_blur=10,
    )
    if sub:
        typography.paint_text(
            ctx, sub, 540.0, 346.0, anchor="center", alpha=alpha * 0.96,
            family="gmarket_bold", size=28, fill=brand.GOLD_RGBA,
            stroke_width=4, stroke_fill=(12, 16, 24, 235), shadow_offset=(0, 3), shadow_blur=6,
        )


def _trace_rings(ctx: cairo.Context, rings: list[np.ndarray]) -> None:
    ctx.new_path()
    for r in rings:
        if len(r) < 3:
            continue
        ctx.move_to(float(r[0, 0]), float(r[0, 1]))
        for x, y in r[1:]:
            ctx.line_to(float(x), float(y))
        ctx.close_path()


def _project_rings_25d(rings: list[np.ndarray], H_mat: np.ndarray | None) -> list[np.ndarray]:
    if H_mat is None:
        return rings
    out = []
    for r in rings:
        n = len(r)
        ones = np.ones((n, 1), dtype=np.float64)
        pts = np.hstack([r, ones])
        proj = pts @ H_mat.T
        w = np.where(np.abs(proj[:, 2:3]) > 1e-9, proj[:, 2:3], 1.0)
        out.append(proj[:, :2] / w)
    return out


def _transform_rings_local(
    rings: list[np.ndarray], cx: float, cy: float, dx: float = 0.0, dy: float = 0.0, sc: float = 1.0
) -> list[np.ndarray]:
    res = []
    for r in rings:
        nr = np.empty_like(r)
        nr[:, 0] = (r[:, 0] - cx) * sc + cx + dx
        nr[:, 1] = (r[:, 1] - cy) * sc + cy + dy
        res.append(nr)
    return res


def _draw_bedrock_pit(
    fr: Frame,
    kr_shape: geo.Shape,
    t: float,
    alpha: float,
    H_mat: np.ndarray | None,
    fresh_rip: bool = True,
) -> tuple[list[np.ndarray], float, float]:
    """Draws a realistic 3D recessed rocky tectonic chasm left behind when South Korea tears out of the map!
    - Stepped geological strata descending into dark bedrock (topsoil -> weathered granite -> basalt -> dark abyss).
    - Jagged fault-line cracks radiating into surrounding terrain with brief warm molten-amber fissure glow during rip.
    """
    ctx = fr.ctx
    raw_sr = fr.screen_rings(fr.wrap_rings(kr_shape.merc_rings))
    if not raw_sr:
        return ([], 540.0, 960.0)
    ground_rings = _project_rings_25d(raw_sr, H_mat)
    main_ring = max(ground_rings, key=lambda a: len(a))
    mx0, my0, mx1, my1 = rings_bbox([main_ring])
    m_cx, m_cy = 0.5 * (mx0 + mx1), 0.5 * (my0 + my1)
    if alpha <= 0.01:
        return (ground_rings, m_cx, m_cy)

    # Outer ground-lip fracture shadow (carves the hole visibly into the satellite terrain)
    ctx.save()
    _trace_rings(ctx, ground_rings)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(0.03, 0.04, 0.06, 0.62 * alpha)
    ctx.set_line_width(14.0)
    ctx.stroke()
    ctx.restore()

    # Stepped 3D geological strata walls inside the recessed cavity (clipped cleanly to footprint)
    ctx.save()
    _trace_rings(ctx, ground_rings)
    ctx.clip()

    # Fill base cavity with rich broken topsoil rim
    ctx.set_source_rgba(0.32, 0.25, 0.19, 0.96 * alpha)
    ctx.paint()

    # Descending rock ledges shifted downward-right to fake recessed 3D depth
    strata = [
        (0.965, 2.5, 4.5, (0.24, 0.19, 0.15, 0.96)),   # Upper sandstone/granite shelf
        (0.925, 5.0, 9.5, (0.16, 0.13, 0.11, 0.97)),   # Mid dark granite ledge
        (0.875, 7.5, 14.5, (0.09, 0.08, 0.08, 0.98)),  # Deep fractured basalt wall
        (0.815, 10.0, 20.0, (0.04, 0.05, 0.07, 0.99)), # Abyssal bedrock pit floor
    ]
    for sc, dx, dy, (r, g, b, a_s) in strata:
        layer_rings = _transform_rings_local(ground_rings, m_cx, m_cy, dx=dx, dy=dy, sc=sc)
        _trace_rings(ctx, layer_rings)
        ctx.set_source_rgba(r, g, b, a_s * alpha)
        ctx.fill()

    # Subtle deep-earth warm fissure glow inside the chasm while cracking free (0.30 - 1.65s)
    if fresh_rip and 0.28 <= t <= 1.75:
        glow_a = E.envelope(t, 0.28, 1.75, 0.16, 0.65) * alpha
        rg = cairo.RadialGradient(m_cx, m_cy + 12.0, 6.0, m_cx, m_cy + 12.0, max(mx1 - mx0, my1 - my0) * 0.72)
        rg.add_color_stop_rgba(0.0, 1.0, 0.56, 0.16, 0.42 * glow_a)
        rg.add_color_stop_rgba(0.55, 0.78, 0.28, 0.08, 0.22 * glow_a)
        rg.add_color_stop_rgba(1.0, 0.04, 0.05, 0.07, 0.0)
        ctx.set_source(rg)
        ctx.paint()

    # Inner recessed cliff rim shadow along the top-left lip
    _trace_rings(ctx, ground_rings)
    ctx.set_source_rgba(0.02, 0.02, 0.03, 0.75 * alpha)
    ctx.set_line_width(6.5)
    ctx.stroke()
    ctx.restore()

    # Crisp jagged coastline rim highlight (cracked earth lip; warm gold lock-in glow on return)
    ctx.save()
    _trace_rings(ctx, ground_rings)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if fresh_rip:
        crack_heat = E.envelope(t, 0.28, 1.45, 0.12, 0.50)
        if crack_heat > 0.01:
            ctx.set_source_rgba(1.0, 0.62, 0.18, 0.52 * crack_heat * alpha)
            ctx.set_line_width(11.0)
            ctx.stroke_preserve()
            ctx.set_source_rgba(1.0, 0.88, 0.52, 0.92 * crack_heat * alpha)
            ctx.set_line_width(3.4)
            ctx.stroke_preserve()
        ctx.set_source_rgba(0.62, 0.52, 0.40, 0.78 * alpha)
        ctx.set_line_width(2.4)
        ctx.stroke()
    else:
        # Returning snap-back: subtle golden alignment seam around the socket
        ctx.set_source_rgba(1.0, 0.82, 0.30, 0.44 * alpha)
        ctx.set_line_width(10.0)
        ctx.stroke_preserve()
        ctx.set_source_rgba(1.0, 0.92, 0.58, 0.92 * alpha)
        ctx.set_line_width(2.8)
        ctx.stroke()
    ctx.restore()

    # Radiating jagged tectonic fault-line cracks around the Korean Peninsula during the initial rip!
    if fresh_rip and 0.25 <= t <= 1.95 and len(main_ring) >= 16:
        crack_grow = E.out_cubic(E.clamp((t - 0.25) / 0.45))
        crack_fade = E.envelope(t, 0.25, 1.95, 0.08, 0.55) * alpha
        n_cracks = 20
        step = max(1, len(main_ring) // n_cracks)
        ctx.save()
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_MITER)
        for i in range(n_cracks):
            pt = main_ring[(i * step) % len(main_ring)]
            px, py = float(pt[0]), float(pt[1])
            dx, dy = px - m_cx, py - m_cy
            dist = math.hypot(dx, dy) + 1e-6
            ux, uy = dx / dist, dy / dist
            # Deterministic dramatic fault crack length & jagged kinks
            seed_a = math.sin(i * 12.9898 + 4.1414) * 43758.5453
            frac_a = seed_a - math.floor(seed_a)
            length = (34.0 + frac_a * 56.0) * crack_grow
            pts = [(px, py)]
            cur_x, cur_y = px, py
            tx, ty = -uy, ux
            for seg in range(1, 5):
                s_val = math.sin((i * 7 + seg) * 78.233) * 43758.5453
                kink = ((s_val - math.floor(s_val)) - 0.5) * 20.0
                cur_x = px + ux * (length * seg / 4.0) + tx * kink
                cur_y = py + uy * (length * seg / 4.0) + ty * kink
                pts.append((cur_x, cur_y))

            # Wide dark fractured earth fissure
            ctx.new_path()
            ctx.move_to(*pts[0])
            for qx, qy in pts[1:]:
                ctx.line_to(qx, qy)
            ctx.set_source_rgba(0.03, 0.02, 0.02, 0.92 * crack_fade)
            ctx.set_line_width(6.0)
            ctx.stroke_preserve()

            # Glowing molten-amber tectonic stress fracture core
            spark_a = E.envelope(t, 0.26, 1.35, 0.08, 0.45) * crack_fade
            if spark_a > 0.02:
                ctx.set_source_rgba(1.0, 0.58, 0.14, 0.55 * spark_a)
                ctx.set_line_width(8.5)
                ctx.stroke_preserve()
                ctx.set_source_rgba(1.0, 0.84, 0.36, 0.96 * spark_a)
                ctx.set_line_width(2.6)
                ctx.stroke()
            else:
                ctx.new_path()
        ctx.restore()

    return (ground_rings, m_cx, m_cy)


def _draw_tectonic_debris(
    ctx: cairo.Context,
    ground_rings: list[np.ndarray],
    m_cx: float,
    m_cy: float,
    t: float,
    t0: float = 0.40,
) -> None:
    """Dramatic billowing volumetric mineral dust plumes & erupting angular boulders as Korea rips free!"""
    dt = t - t0
    if dt < 0.0 or dt > 2.20 or not ground_rings:
        return
    main_ring = max(ground_rings, key=lambda a: len(a))
    if len(main_ring) < 12:
        return

    # 1) Dense billowing volumetric mineral dust clouds erupting from the torn coastline & beneath the rock cliff!
    n_puffs = 28
    step_p = max(1, len(main_ring) // n_puffs)
    ctx.save()
    for i in range(n_puffs):
        s1 = math.sin(i * 19.31 + 1.7) * 43758.5453
        f1 = s1 - math.floor(s1)
        s2 = math.sin(i * 41.73 + 5.3) * 43758.5453
        f2 = s2 - math.floor(s2)

        delay = f1 * 0.26
        lt = dt - delay
        if lt <= 0.0 or lt >= 1.75:
            continue
        u = lt / 1.75
        pt = main_ring[(i * step_p) % len(main_ring)]
        px, py = float(pt[0]), float(pt[1])
        ux, uy = px - m_cx, py - m_cy
        mag = math.hypot(ux, uy) + 1e-6
        ux, uy = ux / mag, uy / mag

        spread = E.out_cubic(u) * (54.0 + f2 * 96.0)
        cx_p = px + ux * spread
        cy_p = py + uy * spread - E.out_cubic(u) * (24.0 + f1 * 40.0)
        rad = (28.0 + f2 * 34.0) * (0.55 + 1.75 * E.out_cubic(u))
        pa = math.sin(min(1.0, u / 0.18) * math.pi * 0.5) * ((1.0 - u) ** 1.35) * 0.66

        rg = cairo.RadialGradient(cx_p, cy_p, rad * 0.10, cx_p, cy_p, rad)
        rg.add_color_stop_rgba(0.0, 0.90, 0.85, 0.77, pa)
        rg.add_color_stop_rgba(0.50, 0.70, 0.64, 0.56, pa * 0.62)
        rg.add_color_stop_rgba(1.0, 0.45, 0.40, 0.34, 0.0)
        ctx.set_source(rg)
        ctx.arc(cx_p, cy_p, rad, 0.0, math.tau)
        ctx.fill()
    ctx.restore()

    # 2) Erupting angular rock boulders & tumbling soil clods with ballistic parabolic arcs + spin
    n_rocks = 52
    step_r = max(1, len(main_ring) // n_rocks)
    rock_palette = [
        (0.50, 0.41, 0.32),  # Topsoil boulder
        (0.40, 0.35, 0.30),  # Weathered granite
        (0.28, 0.25, 0.22),  # Dark basalt chunk
        (0.62, 0.55, 0.46),  # Sunlit limestone shard
    ]
    ctx.save()
    for i in range(n_rocks):
        s1 = math.sin(i * 12.9898 + 3.1) * 43758.5453
        f1 = s1 - math.floor(s1)
        s2 = math.sin(i * 78.233 + 9.4) * 43758.5453
        f2 = s2 - math.floor(s2)
        s3 = math.sin(i * 37.719 + 2.2) * 43758.5453
        f3 = s3 - math.floor(s3)

        # 65% initial explosive fault blast + 35% tumbling rockfall cascading from rising cliff belly
        is_crumb = (i % 10) >= 6
        delay = (0.30 + f1 * 0.80) if is_crumb else (f1 * 0.22)
        lt = dt - delay
        life = 1.35 if is_crumb else 1.65
        if lt <= 0.0 or lt >= life:
            continue
        u = lt / life
        alpha_r = min(1.0, lt / 0.05) * max(0.0, 1.0 - max(0.0, (u - 0.68) / 0.32))

        pt = main_ring[(i * step_r) % len(main_ring)]
        px, py = float(pt[0]), float(pt[1])
        ux, uy = px - m_cx, py - m_cy
        mag = math.hypot(ux, uy) + 1e-6
        ux, uy = ux / mag, uy / mag

        if is_crumb:
            # Detaches from lifted rock cliff underside and tumbles down into the dark bedrock chasm
            start_y = py - 52.0 * E.clamp(delay / 0.85)
            vx = ux * (22.0 + f2 * 48.0)
            vy = -30.0 + f3 * 45.0
            g = 520.0
            rx = px + vx * lt
            ry = start_y + vy * lt + 0.5 * g * (lt ** 2)
            size = 5.0 + f2 * 7.5
        else:
            # Blasts outward & upward from the fault line, tumbling dramatically under gravity
            speed = 80.0 + f2 * 185.0
            vx = ux * speed + (f3 - 0.5) * 55.0
            vy = uy * speed * 0.55 - (155.0 + f3 * 205.0)
            g = 540.0
            rx = px + vx * lt
            ry = py + vy * lt + 0.5 * g * (lt ** 2)
            size = 6.5 + f2 * 11.5

        rot = f3 * math.tau + (4.5 + f1 * 8.5) * lt * (1.0 if i % 2 == 0 else -1.0)
        rc = rock_palette[i % len(rock_palette)]

        # Irregular 5-vertex angular rock boulder with crisp shadow & sunlit mineral facet
        ctx.save()
        ctx.translate(rx, ry)
        ctx.rotate(rot)
        ctx.new_path()
        for k in range(5):
            ang = k * (math.tau / 5.0) + (f1 * 0.4 if k % 2 else -f2 * 0.3)
            rr = size * (0.68 + 0.46 * ((k * 37 + i * 13) % 7) / 6.0)
            vx_p, vy_p = math.cos(ang) * rr, math.sin(ang) * rr
            if k == 0:
                ctx.move_to(vx_p, vy_p)
            else:
                ctx.line_to(vx_p, vy_p)
        ctx.close_path()
        ctx.set_source_rgba(rc[0], rc[1], rc[2], 0.97 * alpha_r)
        ctx.fill_preserve()
        ctx.set_source_rgba(0.05, 0.04, 0.04, 0.92 * alpha_r)
        ctx.set_line_width(1.8)
        ctx.stroke()

        # Sunlit mineral top facet highlight
        ctx.set_source_rgba(0.96, 0.91, 0.82, 0.55 * alpha_r)
        ctx.arc(-size * 0.22, -size * 0.24, max(1.4, size * 0.26), 0.0, math.tau)
        ctx.fill()
        ctx.restore()
    ctx.restore()


def _draw_impact_dust(
    ctx: cairo.Context,
    cx: float,
    cy: float,
    t: float,
    t_hit: float,
    radius: float = 235.0,
) -> None:
    """Dramatic perimeter-erupting seismic dust shockwave + billowing smoke clouds + flying rocks on continental slam!"""
    dt = t - t_hit
    if dt < 0.0 or dt > 1.45:
        return
    u = dt / 1.45
    ease_u = E.out_cubic(u)

    # Start right around Korea's outer coastline (~115px) so dust erupts visibly PAST the slab edges immediately!
    base_r = radius * 0.48
    ring_r = base_r + radius * 1.15 * ease_u
    ring_a = (1.0 - u) ** 1.45
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(1.0, 0.78)
    # Outer wide dusty shockwave halo
    ctx.set_source_rgba(0.92, 0.87, 0.78, 0.72 * ring_a)
    ctx.set_line_width(max(2.0, 18.0 * (1.0 - ease_u)))
    ctx.arc(0.0, 0.0, ring_r, 0.0, math.tau)
    ctx.stroke()
    # Secondary inner warm seismic gold-dust ring
    if u < 0.88:
        u2 = u / 0.88
        ctx.set_source_rgba(1.0, 0.88, 0.56, 0.55 * ((1.0 - u2) ** 1.35))
        ctx.set_line_width(max(1.5, 8.0 * (1.0 - u2)))
        ctx.arc(0.0, 0.0, base_r * 0.88 + radius * 0.85 * E.out_cubic(u2), 0.0, math.tau)
        ctx.stroke()
    ctx.restore()

    # 20 dense billowing impact dust puffs blasting outward from underneath Korea's perimeter
    ctx.save()
    for i in range(20):
        ang = i * (math.tau / 20.0) + math.sin(i * 9.7) * 0.14
        s1 = math.sin(i * 23.17 + t_hit) * 43758.5453
        f1 = s1 - math.floor(s1)
        dist = base_r * (0.85 + 0.25 * f1) + radius * (0.65 + 0.45 * f1) * ease_u
        px = cx + math.cos(ang) * dist
        py = cy + math.sin(ang) * dist * 0.78 - ease_u * (14.0 + f1 * 24.0)
        rad = (26.0 + f1 * 28.0) * (0.65 + 1.45 * ease_u)
        pa = min(1.0, dt / 0.07) * ((1.0 - u) ** 1.40) * 0.62

        rg = cairo.RadialGradient(px, py, rad * 0.1, px, py, rad)
        rg.add_color_stop_rgba(0.0, 0.91, 0.86, 0.78, pa)
        rg.add_color_stop_rgba(0.52, 0.72, 0.66, 0.58, pa * 0.58)
        rg.add_color_stop_rgba(1.0, 0.46, 0.41, 0.35, 0.0)
        ctx.set_source(rg)
        ctx.arc(px, py, rad, 0.0, math.tau)
        ctx.fill()
    ctx.restore()

    # 18 angular impact rock chips skittering outward past the slab perimeter
    if dt < 0.95:
        pu = dt / 0.95
        ctx.save()
        for i in range(18):
            ang = i * (math.tau / 18.0) + 0.20
            s2 = math.sin(i * 51.4 + t_hit * 3.1) * 43758.5453
            f2 = s2 - math.floor(s2)
            spd = 135.0 + f2 * 185.0
            rx = cx + math.cos(ang) * (base_r * 0.92 + spd * dt)
            ry = cy + math.sin(ang) * (base_r * 0.92 + spd * dt) * 0.76 - (115.0 + f2 * 65.0) * dt + 260.0 * (dt ** 2)
            pa = (1.0 - pu) ** 1.25
            sz = 4.2 + f2 * 5.0
            ctx.set_source_rgba(0.38, 0.32, 0.26, 0.95 * pa)
            ctx.arc(rx, ry, sz, 0.0, math.tau)
            ctx.fill()
            ctx.set_source_rgba(0.92, 0.87, 0.78, 0.55 * pa)
            ctx.arc(rx - sz * 0.25, ry - sz * 0.25, sz * 0.35, 0.0, math.tau)
            ctx.fill()
        ctx.restore()


def _draw_korea_28d(
    fr: Frame,
    kr_shape: geo.Shape,
    lon: float,
    lat: float,
    H_mat: np.ndarray | None,
    lift: float = 0.0,
    alpha: float = 1.0,
    t: float = 0.0,
    show_label: bool = True,
    jitter_amp: float = 0.0,
) -> tuple[float, float]:
    """Renders South Korea as a realistic, tactile 2.8D extruded continental rock-crust slab at true spherical size!
    - `lift = 0.0`: flush on the map (pixel-aligned with 2.5D warped terrain)
    - `lift = 1.0`: lifted dramatically high in 2.8D air with deep feathered ground shadow, up to 28px realistic
      stratified geological earth/rock crust side-wall, sunlit Taegeukgi top face, and crisp rim bevel!
    """
    if alpha <= 0.01:
        return (540.0, 960.0)
    ctx = fr.ctx
    # Spherical true-size re-projection to target (lon, lat)
    moved_merc = kr_shape.moved_to(lon, lat)
    raw_sr = fr.screen_rings(fr.wrap_rings(moved_merc))
    if not raw_sr:
        return (540.0, 960.0)

    # Project all vertices through the 2.5D homography so the slab sits razor-sharp above the tilted map
    ground_rings = _project_rings_25d(raw_sr, H_mat)

    # Keep only rings reasonably close to mainland Korea so distant islets don't stretch the flag
    main_ring = max(ground_rings, key=lambda a: len(a))
    mx0, my0, mx1, my1 = rings_bbox([main_ring])
    m_cx, m_cy = 0.5 * (mx0 + mx1), 0.5 * (my0 + my1)
    m_span = max(mx1 - mx0, my1 - my0, 30.0)

    # Micro seismic tremor jitter right as the landmass breaks free from bedrock
    jx = math.sin(t * 78.0) * jitter_amp if jitter_amp > 0.0 else 0.0
    jy = math.cos(t * 91.0) * jitter_amp * 0.7 if jitter_amp > 0.0 else 0.0

    # Dramatic lift kinematics: high 2.8D elevation + slight oblique leftward pull revealing dark bedrock chasm beneath!
    bob = math.sin(t * 4.5) * 4.8 * lift
    elev_y = -lift * 102.0 + bob + jy
    elev_x = -lift * 16.0 + jx
    elev_scale = 1.0 + lift * 0.13

    # 1) Deep multi-layer feathered cast shadow ON the tilted map ground plane!
    sh_dx = 16.0 + lift * 44.0
    sh_dy = 18.0 + lift * 68.0
    ctx.save()
    for ox, oy, sc_sh, a_sh in (
        (sh_dx * 1.24, sh_dy * 1.24, 1.0 + lift * 0.06, 0.10),
        (sh_dx * 1.12, sh_dy * 1.12, 1.0 + lift * 0.04, 0.16),
        (sh_dx * 1.00, sh_dy * 1.00, 1.0 + lift * 0.02, 0.25),
        (sh_dx * 0.88, sh_dy * 0.88, 1.0 + lift * 0.01, 0.21),
        (sh_dx * 0.72, sh_dy * 0.72, 1.0, 0.13),
    ):
        sh_rings = _transform_rings_local(ground_rings, m_cx, m_cy, dx=ox, dy=oy, sc=sc_sh)
        _trace_rings(ctx, sh_rings)
        ctx.set_source_rgba(0.01, 0.02, 0.05, a_sh * alpha)
        ctx.fill()
    ctx.restore()

    # 2) Realistic Stratified Geological Rock/Earth Crust Side-Wall (up to 28px physical continental thickness!)
    wall_depth = int(round(7 + lift * 21))
    ctx.save()
    for d in range(wall_depth, 0, -1):
        u = d / max(1, wall_depth)  # 0.0 near top soil rim -> 1.0 at deep bedrock bottom
        band = math.sin(d * 1.45) * 0.036  # sedimentary geological strata banding
        if u < 0.20:
            # Dark fertile topsoil / earth crust right below the map surface
            k = u / 0.20
            cr = 0.39 - 0.07 * k + band
            cg = 0.31 - 0.06 * k + band
            cb = 0.23 - 0.05 * k + band
        elif u < 0.58:
            # Layered warm granite & sandstone rock strata
            k = (u - 0.20) / 0.38
            cr = 0.33 - 0.11 * k + band
            cg = 0.29 - 0.10 * k + band
            cb = 0.24 - 0.08 * k + band
        else:
            # Deep dark fractured basalt continental bedrock
            k = (u - 0.58) / 0.42
            cr = 0.20 - 0.09 * k + band * 0.6
            cg = 0.18 - 0.08 * k + band * 0.6
            cb = 0.17 - 0.07 * k + band * 0.6

        # Slight oblique taper downward-right for solid 2.8D volume
        w_rings = _transform_rings_local(
            ground_rings, m_cx, m_cy,
            dx=elev_x + d * 0.20,
            dy=elev_y + d * 1.30,
            sc=elev_scale * (1.0 - 0.0008 * d),
        )
        _trace_rings(ctx, w_rings)
        ctx.set_source_rgba(max(0.0, min(1.0, cr)), max(0.0, min(1.0, cg)), max(0.0, min(1.0, cb)), 0.98 * alpha)
        ctx.fill()

    # Subtle vertical rock-cleavage facet grooves on the southern exposed cliff face!
    if lift > 0.08 and len(main_ring) >= 16:
        top_main = _transform_rings_local([main_ring], m_cx, m_cy, dx=elev_x, dy=elev_y, sc=elev_scale)[0]
        bot_main = _transform_rings_local(
            [main_ring], m_cx, m_cy,
            dx=elev_x + wall_depth * 0.20,
            dy=elev_y + wall_depth * 1.30,
            sc=elev_scale * (1.0 - 0.0008 * wall_depth),
        )[0]
        stride = max(2, len(top_main) // 28)
        ctx.set_line_width(1.8)
        for idx in range(0, len(top_main), stride):
            tx, ty = float(top_main[idx, 0]), float(top_main[idx, 1])
            bx, by = float(bot_main[idx, 0]), float(bot_main[idx, 1])
            if ty >= m_cy + elev_y - m_span * 0.05:
                is_lit = (idx // stride) % 2 == 0
                if is_lit:
                    ctx.set_source_rgba(0.72, 0.64, 0.54, 0.28 * lift * alpha)
                else:
                    ctx.set_source_rgba(0.04, 0.03, 0.03, 0.46 * lift * alpha)
                ctx.move_to(tx, ty + 2.0)
                ctx.line_to(bx, by)
                ctx.stroke()
    ctx.restore()

    # 3) Top Face: Crisp Masked Taegeukgi (`kr`) Flag + EXTEND_PAD (so Jeju-do is crisp white!) + Directional Sunlight!
    top_rings = _transform_rings_local(ground_rings, m_cx, m_cy, dx=elev_x, dy=elev_y, sc=elev_scale)
    flag_surf = load_flag("kr")
    fw, fh = flag_surf.get_width(), flag_surf.get_height()
    tx0 = (mx0 - m_cx) * elev_scale + m_cx + elev_x
    ty0 = (my0 - m_cy) * elev_scale + m_cy + elev_y
    tbw = max(8.0, (mx1 - mx0) * elev_scale)
    tbh = max(8.0, (my1 - my0) * elev_scale)

    ctx.save()
    _trace_rings(ctx, top_rings)
    ctx.clip()
    sc_f = max(tbw / fw, tbh / fh) * 1.08
    dw, dh = fw * sc_f, fh * sc_f
    ctx.translate(tx0 + (tbw - dw) * 0.5, ty0 + (tbh - dh) * 0.5)
    ctx.scale(sc_f, sc_f)
    pat = cairo.SurfacePattern(flag_surf)
    pat.set_filter(cairo.FILTER_BILINEAR)
    pat.set_extend(cairo.EXTEND_PAD)
    ctx.set_source(pat)
    ctx.paint_with_alpha(0.97 * alpha)
    ctx.restore()

    # Realistic directional sunlit shading + subtle inner-edge bevel on top face
    ctx.save()
    _trace_rings(ctx, top_rings)
    ctx.clip()
    lg = cairo.LinearGradient(tx0, ty0, tx0 + tbw, ty0 + tbh)
    lg.add_color_stop_rgba(0.0, 1.0, 0.97, 0.88, (0.12 + 0.16 * lift) * alpha)
    lg.add_color_stop_rgba(0.48, 1.0, 1.0, 1.0, 0.0)
    lg.add_color_stop_rgba(1.0, 0.05, 0.06, 0.10, (0.14 + 0.14 * lift) * alpha)
    ctx.set_source(lg)
    ctx.paint()
    ctx.restore()

    # Crisp physical edge bevel + subtle warm sunlight rim highlight
    ctx.save()
    _trace_rings(ctx, top_rings)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(1.0, 0.86, 0.36, 0.36 * alpha)
    ctx.set_line_width(8.0)
    ctx.stroke_preserve()
    ctx.set_source_rgba(0.98, 0.96, 0.90, 0.96 * alpha)
    ctx.set_line_width(2.8)
    ctx.stroke()
    ctx.restore()

    top_cx, top_cy = m_cx + elev_x, m_cy + elev_y
    if show_label and m_span >= 45.0:
        typography.paint_text(
            ctx, "대한민국", top_cx, top_cy - m_span * 0.58 - 20.0, anchor="center", alpha=alpha,
            family="gmarket_bold", size=32, fill=brand.GOLD_RGBA,
            stroke_width=6, stroke_fill=(12, 16, 24, 248), shadow_offset=(0, 3), shadow_blur=6,
        )
    return (top_cx, top_cy)


def _korea_piece_state(t: float) -> tuple[bool, float, float, float, float]:
    """Returns `(visible, lon, lat, lift, jitter_amp)` — frame-synced to exact earth_rip & earth_slam SFX!"""
    # 1) Plucked violently off Korean Peninsula (0.00 - 2.65s; earth_rip @ 0.38s!)
    if t < 2.65:
        if t < 0.42:
            # Pre-rip seismic rumble tremor while fault lines crack open
            jit = 4.5 * E.clamp((t - 0.25) / 0.17)
            return (True, KR_HOME_LL[0], KR_HOME_LL[1], 0.0, jit)
        u_rip = E.clamp((t - 0.42) / 1.05)
        # Dramatic heavy breakaway lift with diminishing tectonic tremor
        lift = E.out_cubic(u_rip)
        jit = 5.5 * max(0.0, 1.0 - (t - 0.42) / 0.65)
        return (True, KR_HOME_LL[0], KR_HOME_LL[1], lift, jit)

    # 2) Hovering over Western Europe -> SLAMS onto Belgium + Luxembourg at exact t=5.52s (`T_BELUX + 0.52`)!
    t_slam1 = T_BELUX + 0.52
    if t < 7.35:
        if t < t_slam1 - 0.50:
            u = E.in_out_cubic(E.clamp((t - 2.65) / (t_slam1 - 0.50 - 2.65)))
            lo = 7.8 + (BELUX_LL[0] - 7.8) * u
            la = 51.8 + (BELUX_LL[1] - 51.8) * u
            return (True, lo, la, 0.94 - 0.10 * u, 0.0)
        else:
            # Accelerated gravity drop hitting exact slam at t_slam1!
            drop = E.in_out_cubic(E.clamp((t - (t_slam1 - 0.50)) / 0.50))
            return (True, BELUX_LL[0], BELUX_LL[1], 0.84 * (1.0 - drop) + 0.12, 0.0)

    # 3) Lifts & slides SE onto Switzerland -> SLAMS at exact t=8.45s (`T_SWISS + 0.35`)!
    t_slam2 = T_SWISS + 0.35
    if t < 10.50:
        u = E.in_out_cubic(E.clamp((t - 7.35) / (t_slam2 - 7.35)))
        lo = BELUX_LL[0] + (SWISS_LL[0] - BELUX_LL[0]) * u
        la = BELUX_LL[1] + (SWISS_LL[1] - BELUX_LL[1]) * u
        hop = math.sin(u * math.pi)
        lift = 0.12 + hop * 0.82
        return (True, lo, la, lift, 0.0)

    # 4) Lifts & glides NW onto Netherlands + Belgium combined -> SLAMS at exact t=11.45s (`T_NL_BE + 0.55`)!
    t_slam3 = T_NL_BE + 0.55
    if t < 14.00:
        u = E.in_out_cubic(E.clamp((t - 10.50) / (t_slam3 - 10.50)))
        lo = SWISS_LL[0] + (NL_BE_LL[0] - SWISS_LL[0]) * u
        la = SWISS_LL[1] + (NL_BE_LL[1] - SWISS_LL[1]) * u
        hop = math.sin(u * math.pi)
        lift = 0.12 + hop * 0.84
        return (True, lo, la, lift, 0.0)

    # 5) Parks cleanly over Central Europe while 24 smaller European countries cascade (14.00 - 17.85s)
    if t < 17.85:
        u = E.in_out_cubic(E.clamp((t - 14.00) / 0.80))
        lo = NL_BE_LL[0] + (EU_PARK_LL[0] - NL_BE_LL[0]) * u
        la = NL_BE_LL[1] + (EU_PARK_LL[1] - NL_BE_LL[1]) * u
        return (True, lo, la, 0.25 + 0.15 * u, 0.0)

    # Hidden during 5-country Population reveal & Joey meme (17.85 - 24.00s)
    if t < 24.00:
        return (False, EU_PARK_LL[0], EU_PARK_LL[1], 0.0, 0.0)

    # 6) Swoops back over Korean Peninsula & SLAMS into its bedrock socket at exact t=26.73s (`T_SNAP_BACK - 0.05`)!
    t_slam4 = T_SNAP_BACK - 0.05
    if t < 28.60:
        if t < t_slam4 - 0.55:
            return (True, KR_HOME_LL[0], KR_HOME_LL[1], 0.96, 0.0)
        snap = E.in_out_cubic(E.clamp((t - (t_slam4 - 0.55)) / 0.55))
        return (True, KR_HOME_LL[0], KR_HOME_LL[1], 0.96 * (1.0 - snap), 0.0)

    # Flush on map during Titan Zoom-Out
    return (False, KR_HOME_LL[0], KR_HOME_LL[1], 0.0, 0.0)


def _paint_country_vivid(fr: Frame, shape, flag_code: str, t: float, t_start: float, a: float, glow_color: str = "#FFD44C", flag_alpha: float = 0.84, dim_alpha: float = 0.0) -> list:
    paint_p = E.out_cubic(E.clamp((t - t_start) / 0.75))
    sr = fr.spotlight(shape, dim_alpha=dim_alpha * a, glow_color=glow_color, border_w=3.0, border_progress=paint_p, alpha=a)
    fr.fill_flag(sr, flag_code, alpha=flag_alpha * a, wipe=paint_p, preserve_relief=0.14, fit_main_ring=True)
    fr.glow_stroke(sr, width=3.2, color="#FFFFFF", glow_color=glow_color, alpha=a, progress=paint_p, glow=10.0, glow_alpha=0.42)
    return sr


def draw(fr: Frame, s: dict) -> None:
    t = fr.t
    ctx = fr.ctx

    fr.grade_era(vintage=0.0, darken=0.14, desat=0.04)

    # ── 1. FLAT MERCATOR PASS: GROUND POLYGONS & TARGET COUNTRIES ──
    # A) Europe target countries glowing UNDERNEATH Korea's drop zones (2.65 - 14.10s)
    a_eu_sub = E.envelope(t, 2.65, 14.15, 0.30, 0.30)
    if a_eu_sub > 0.01:
        # Belgium + Luxembourg glow
        if t < 14.10:
            _paint_country_vivid(fr, s["be"], "be", t, 2.95, a_eu_sub, glow_color="#FFD44C", flag_alpha=0.78)
            _paint_country_vivid(fr, s["lu"], "lu", t, 3.15, a_eu_sub, glow_color="#38BDF8", flag_alpha=0.82)
        # Switzerland glows brightly from 3.3s through 10.9s
        a_ch = E.envelope(t, 3.25, 10.95, 0.30, 0.30)
        if a_ch > 0.01:
            _paint_country_vivid(fr, s["ch"], "ch", t, 3.35, a_ch, glow_color="#EF4444", flag_alpha=0.84)
        # Netherlands lights up cleanly for Benelux combo beat!
        a_nl = E.envelope(t, 10.45, 14.15, 0.28, 0.28)
        if a_nl > 0.01:
            _paint_country_vivid(fr, s["nl"], "nl", t, 10.55, a_nl, glow_color="#60A5FA", flag_alpha=0.84)

    # B) Act 5: 24 European countries smaller than Korea cascade-light up! (14.00 - 17.85s)
    a_half = E.envelope(t, 14.00, 17.85, 0.30, 0.30)
    if a_half > 0.01:
        for idx, shp in enumerate(s["smaller_eu"]):
            p_i = E.clamp((t - (14.15 + idx * 0.07)) / 0.35)
            if p_i <= 0.01:
                continue
            sr_s = fr.screen_rings(fr.wrap_rings(shp.merc_rings))
            _trace_rings(ctx, sr_s)
            ctx.set_source_rgba(0.95, 0.42, 0.28, 0.56 * p_i * a_half)
            ctx.fill()
            fr.glow_stroke(sr_s, width=2.2, color="#FFE4A0", glow_color="#F97316", alpha=0.85 * p_i * a_half, glow=6.0)

    # C) Act 6: ONLY 5 European countries more populous than Korea ignite in vivid flags! (17.85 - 23.75s)
    a_pop = E.envelope(t, 17.85, 23.75, 0.30, 0.30)
    if a_pop > 0.01:
        for idx, (k_shp, f_code, _, _) in enumerate(POP_TOP5):
            ts_i = 18.05 + idx * 0.34
            if t >= ts_i:
                _paint_country_vivid(fr, s[k_shp], f_code, t, ts_i, a_pop, glow_color="#FFD44C", flag_alpha=0.86, dim_alpha=0.38 if idx == 0 else 0.0)

    # D) Act 7 & 8: China (95x) + Russia (170x) Titan Eruption! (27.60 - 38.60s)
    a_giants = E.envelope(t, 27.60, DURATION + 1.0, 0.30, 0.05)
    if a_giants > 0.01:
        # South Korea glowing bright gold-white on its real spot
        _paint_country_vivid(fr, s["kr"], "kr", t, 27.60, a_giants, glow_color="#FFD44C", flag_alpha=0.95, dim_alpha=0.22)
        if t >= T_CHINA - 0.30:
            _paint_country_vivid(fr, s["cn"], "cn", t, T_CHINA - 0.30, a_giants, glow_color="#EF4444", flag_alpha=0.80)
        if t >= T_RUSSIA - 0.30:
            _paint_country_vivid(fr, s["ru_eurasia"], "ru", t, T_RUSSIA - 0.30, a_giants, glow_color="#60A5FA", flag_alpha=0.76)

    # ── 2. FULL-BLEED 2.5D PERSPECTIVE WARP (0px BLACK MARGINS!) ──
    H_mat = fr.apply_perspective_25d()

    # ── 3. POST-WARP REALISTIC 2.8D TECTONIC CHASM, IMPACT DUST, EXTRUDED SLAB & ERUPTING DEBRIS ──
    # A) 3D Stratified Bedrock Pit & Fault-Line Cracks directly underneath Korea's origin socket!
    a_pit_rip = E.envelope(t, 0.25, 2.70, 0.14, 0.22)
    a_pit_ret = E.envelope(t, 24.00, 27.55, 0.25, 0.35)
    pit_rings, pit_cx, pit_cy = [], 540.0, 960.0
    if a_pit_rip > 0.01:
        pit_rings, pit_cx, pit_cy = _draw_bedrock_pit(fr, s["kr"], t, a_pit_rip, H_mat, fresh_rip=True)
    elif a_pit_ret > 0.01:
        pit_rings, pit_cx, pit_cy = _draw_bedrock_pit(fr, s["kr"], t, a_pit_ret, H_mat, fresh_rip=False)

    # B) Radial seismic dust shockwaves & pebbles on all 4 continental slams (drawn beneath the slab!)
    for t_hit, ll_hit, rad_hit in (
        (T_BELUX + 0.52, BELUX_LL, 235.0),
        (T_SWISS + 0.35, SWISS_LL, 235.0),
        (T_NL_BE + 0.55, NL_BE_LL, 245.0),
        (T_SNAP_BACK - 0.05, KR_HOME_LL, 265.0),
    ):
        if t_hit <= t <= t_hit + 1.45:
            hx, hy = project_25d(*fr.ll_to_screen(*ll_hit), H_mat)
            _draw_impact_dust(ctx, hx, hy, t, t_hit, radius=rad_hit)

    # C) True 2.8D Floating Stratified-Rock Extruded South Korea Slab!
    kr_vis, kr_lon, kr_lat, kr_lift, kr_jit = _korea_piece_state(t)
    if kr_vis:
        show_lbl = 3.20 <= t < 17.60
        _draw_korea_28d(
            fr, s["kr"], kr_lon, kr_lat, H_mat,
            lift=kr_lift, alpha=1.0, t=t, show_label=show_lbl, jitter_amp=kr_jit,
        )

    # D) Erupting angular rock chunks & billowing volumetric dust plumes during Korea's initial rip-off!
    if 0.40 <= t <= 2.60 and pit_rings:
        _draw_tectonic_debris(ctx, pit_rings, pit_cx, pit_cy, t, t0=0.40)

    # ── 4. CLEAN MINIMAL EDITORIAL HEADERS & AUTO-FITTED CARDS (y >= 290px, MAX 1-2 PER SCREEN!) ──
    # Hook Banner (0.00 - 2.45s) — y=365 keeps generous breathing room above lifting Korea slab AND below mobile top bar!
    a_hb = E.envelope(t, 0.0, 2.45, 0.14, 0.25)
    if a_hb > 0.01:
        brand.hook_banner(
            ctx, HOOK_LINES[0], HOOK_LINES[1], kicker=HOOK_KICKER,
            W=W, y=365.0, scale=E.out_back(E.clamp(t / 0.28)), alpha=a_hb, t=t,
        )

    # Beat 2-4: Concise header ONLY (1 element on screen so viewer watches the 2.8D slab move!)
    if 3.15 <= t <= 7.35:
        _header(ctx, "벨기에 · 룩셈부르크", "한국 하나에 통째로 가려짐", E.envelope(t, 3.15, 7.35, 0.25, 0.22))
    elif 7.40 <= t <= 10.65:
        _header(ctx, "스위스까지 완전 덮임", "한국 면적 = 스위스의 2.4배", E.envelope(t, 7.40, 10.65, 0.22, 0.22))
    elif 10.70 <= t <= 14.00:
        _header(ctx, "네덜란드 + 벨기에 합쳐도", "한국이 훨씬 더 큽니다", E.envelope(t, 10.70, 14.00, 0.22, 0.22))
        infographics.cream_card(
            ctx, 540.0, 1110.0, "7.3만 km² vs 10만 km²", "네덜란드+벨기에보다 한국이 1.4배 큼",
            kicker="실제 면적 비교", width=650, height=144, show_checkbox=False, accent="#2563EB",
            alpha=E.envelope(t, 11.10, 13.95, 0.22, 0.22),
            scale=E.out_back(E.clamp((t - 11.10) / 0.30)),
        )
    elif 14.05 <= t <= 17.75:
        _header(ctx, "유럽 국가 절반 이상", "한국보다 면적이 작습니다", E.envelope(t, 14.05, 17.75, 0.22, 0.22))
        infographics.cream_card(
            ctx, 540.0, 1110.0, "유럽 44개국 중 27개국", "한국보다 작은 유럽 나라들 (61%)",
            kicker="면적 순위 반전", width=650, height=144, show_checkbox=False, accent="#EA580C",
            alpha=E.envelope(t, 14.40, 17.70, 0.22, 0.22),
            scale=E.out_back(E.clamp((t - 14.40) / 0.30)),
        )
    elif 17.80 <= t <= 23.50:
        _header(ctx, "한국보다 인구 많은 유럽 나라", "유럽 전체에서 딱 5곳뿐! (5,170만 기준)", E.envelope(t, 17.80, 23.45, 0.25, 0.22))
        meme_dip = 1.0 - E.envelope(t, 21.45, 23.50, 0.16, 0.16)
        if meme_dip > 0.02:
            for idx, (_, _, lbl, (lo, la)) in enumerate(POP_TOP5):
                ts_i = 18.10 + idx * 0.34
                if t >= ts_i:
                    px, py = project_25d(*fr.ll_to_screen(lo, la), H_mat)
                    px = max(125.0, min(865.0, px))
                    py = max(420.0, min(1220.0, py))
                    typography.paint_text(
                        ctx, lbl, px, py, anchor="center", alpha=E.clamp((t - ts_i) / 0.25) * meme_dip,
                        family="gmarket_bold", size=29, fill=(255, 255, 255, 255),
                        stroke_width=6, stroke_fill=(12, 16, 24, 248),
                    )
    elif 24.45 <= t <= 28.20:
        _header(ctx, "원래 자리에 꽂아보면...", "왜 한국이 작게 느껴졌을까?", E.envelope(t, 24.45, 28.15, 0.25, 0.22))

    # Act 8: China ×95, Russia ×170 & Tiny Korea (1×) Callouts + Final Mic-Drop Card! (28.60 - 38.60s)
    if t >= T_CHINA - 0.15:
        a_cn_l = E.envelope(t, T_CHINA - 0.15, DURATION + 1.0, 0.25, 0.05)
        cx_c, cy_c = project_25d(*fr.ll_to_screen(*CHINA_LL), H_mat)
        typography.paint_text(
            ctx, "중국 · 95배", max(190.0, min(460.0, cx_c)), max(740.0, min(940.0, cy_c)), anchor="center", alpha=a_cn_l,
            family="gmarket_bold", size=44, fill=(255, 216, 92, 255),
            stroke_width=7, stroke_fill=(14, 18, 28, 248),
        )
        kx_g, ky_g = project_25d(*fr.ll_to_screen(*KR_HOME_LL), H_mat)
        typography.paint_text(
            ctx, "한국 (1×)", max(520.0, min(850.0, kx_g + 76.0)), max(740.0, min(960.0, ky_g + 16.0)), anchor="center", alpha=a_cn_l,
            family="gmarket_bold", size=28, fill=(255, 255, 255, 255),
            stroke_width=6, stroke_fill=(14, 18, 28, 248),
        )
    if t >= T_RUSSIA - 0.15:
        a_ru_l = E.envelope(t, T_RUSSIA - 0.15, DURATION + 1.0, 0.25, 0.05)
        rx_r, ry_r = project_25d(*fr.ll_to_screen(*RUSSIA_LL), H_mat)
        typography.paint_text(
            ctx, "러시아 · 170배", max(260.0, min(680.0, rx_r)), max(430.0, min(620.0, ry_r)), anchor="center", alpha=a_ru_l,
            family="gmarket_bold", size=48, fill=(255, 255, 255, 255),
            stroke_width=8, stroke_fill=(14, 18, 28, 248),
        )
    if t >= T_PUNCHLINE - 0.10:
        a_fin = E.envelope(t, T_PUNCHLINE - 0.10, DURATION + 1.0, 0.28, 0.05)
        infographics.cream_card(
            ctx, 540.0, 1105.0, "한국이 작은 게 아니다", "그냥 이웃 나라들이 너무 컸을 뿐",
            kicker="중국 95배 · 러시아 170배", width=670, height=150, show_checkbox=False, accent="#DC2626",
            headline_size=44, alpha=a_fin, scale=E.out_back(E.clamp((t - (T_PUNCHLINE - 0.10)) / 0.30)),
        )

    # ── INTERCONTINENTAL CLOUD FLY-THROUGH TRANSITIONS (Asia -> Europe & Europe -> Asia!) ──
    if 2.15 <= t <= 3.18:
        transitions.cloud_wipe(fr, progress=(t - 2.15) / 1.03, seed=81, direction="right_to_left")
    if 23.50 <= t <= 24.55:
        transitions.cloud_wipe(fr, progress=(t - 23.50) / 1.05, seed=89, direction="left_to_right")

    # ── BOXLESS KINETIC SUBTITLES (Gmarket Sans Bold 70px, SSOT!) ──
    sub_txt, sub_a, sub_age = timing.active_subtitle_ex(SUBTITLES, t)
    if sub_txt and sub_a > 0.01:
        typography.voiceover_subtitle(
            ctx, sub_txt, alpha=sub_a, W=W, y=1365.0, size=70, age=sub_age,
            highlights=HIGHLIGHTS, max_chars_per_line=12, style="kinetic",
        )
