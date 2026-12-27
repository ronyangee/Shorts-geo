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

# Crisp tactile SFX synced to every 2.8D lift, drag, drop-slam, and titan reveal
SFX = [
    (0.05, "boom", {"gain": 0.56}),
    (T_PLUCK, "pop", {"f0": 460.0, "gain": 0.56}),
    (2.15, "whoosh", {"dur": 0.90, "gain": 0.52}),
    (T_BELUX + 0.55, "thump", {"gain": 0.62}),     # Slam #1: Belgium + Luxembourg
    (T_SWISS - 0.30, "whoosh", {"dur": 0.55, "gain": 0.42}),
    (T_SWISS + 0.40, "thump", {"gain": 0.62}),     # Slam #2: Switzerland
    (T_NL_BE - 0.15, "whoosh", {"dur": 0.55, "gain": 0.44}),
    (T_NL_BE + 0.60, "thump", {"gain": 0.60}),     # Slam #3: Netherlands + Belgium
    (T_HALF_EU - 0.25, "riser", {"dur": 0.60, "gain": 0.38}),
    (T_HALF_EU, "ding", {"gain": 0.54}),
    (T_POP, "whoosh", {"dur": 0.65, "gain": 0.44}),
    (19.30, "tick", {"gain": 0.42}),
    (19.85, "tick", {"gain": 0.42}),
    (20.40, "tick", {"gain": 0.44}),
    (23.50, "whoosh", {"dur": 0.95, "gain": 0.52}),
    (T_SNAP_BACK, "thump", {"gain": 0.66}),        # Magnetic snap back into Korean Peninsula!
    (T_CHINA, "boom", {"gain": 0.64}),             # China 95x erupt!
    (T_RUSSIA, "boom", {"gain": 0.68}),            # Russia 170x erupt!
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

# 26 European sovereign nations smaller than South Korea (~100,432 km²)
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
V_KR_START = View.at(127.8, 36.4, 12.0, pitch=23.0, bearing=-2.5)
V_EU_WIDE_IN = View.fit_points(
    [(2.5, 45.8), (11.2, 53.6), BELUX_LL, SWISS_LL],
    W=W, H=H, pad_left=0.14, pad_right=0.18, pad_top=0.22, pad_bottom=0.34, min_width_deg=17.5,
).tilted(24.0, 2.0)

V_BELUX = View.fit_points(
    [(2.4, 49.2), (7.6, 52.2), BELUX_LL],
    W=W, H=H, pad_left=0.15, pad_right=0.18, pad_top=0.22, pad_bottom=0.35, min_width_deg=10.8,
).tilted(25.5, -2.0)

V_SWISS = View.fit_points(
    [(5.6, 45.4), (10.8, 48.2), SWISS_LL],
    W=W, H=H, pad_left=0.15, pad_right=0.18, pad_top=0.22, pad_bottom=0.35, min_width_deg=10.8,
).tilted(25.5, 2.5)

V_NL_BE = View.fit_points(
    [(2.4, 49.4), (7.8, 53.6), NL_BE_LL],
    W=W, H=H, pad_left=0.14, pad_right=0.18, pad_top=0.22, pad_bottom=0.35, min_width_deg=11.8,
).tilted(24.5, -1.5)

V_EU_ALL = View.fit_points(
    [(-8.5, 37.5), (34.0, 60.0), (12.0, 49.0)],
    W=W, H=H, pad_left=0.08, pad_right=0.15, pad_top=0.22, pad_bottom=0.33, min_width_deg=48.0,
).tilted(18.5, 0.0)

V_EU_POP = View.fit_points(
    [(-8.0, 40.0), (41.0, 59.5), (12.0, 49.0)],
    W=W, H=H, pad_left=0.10, pad_right=0.15, pad_top=0.22, pad_bottom=0.33, min_width_deg=56.0,
).tilted(17.5, 0.5)

V_KR_RETURN = View.at(127.8, 36.4, 15.0, pitch=23.5, bearing=2.0)

V_GIANTS = View.fit_points(
    [(74.0, 22.0), (144.0, 68.5), KR_HOME_LL, CHINA_LL],
    W=W, H=H, pad_left=0.08, pad_right=0.14, pad_top=0.22, pad_bottom=0.33, min_width_deg=106.0,
).tilted(14.5, 0.0)

CAM = (
    CameraPath(V_KR_START, breathe_amp=0.0022)
    .drift(0.0, 2.20, zoom=1.05)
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
    .punch(T_PLUCK, 0.24, 0.96)
    .punch(T_BELUX + 0.55, 0.25, 0.95)
    .punch(T_SWISS + 0.40, 0.25, 0.95)
    .punch(T_NL_BE + 0.60, 0.25, 0.95)
    .punch(T_SNAP_BACK, 0.28, 0.94)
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
) -> tuple[float, float]:
    """Renders South Korea as a tactile 2.8D extruded floating 3D puzzle slab at true spherical Earth size!
    - `lift = 0.0`: flush on the map (pixel-aligned with 2.5D warped terrain)
    - `lift = 1.0`: lifted high in 2.8D air with soft offset ground shadow, 16px extruded 3D bevel wall,
      vibrant Taegeukgi flag top face, and crisp glossy rim highlight!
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
    x0, y0, x1, y1 = rings_bbox(ground_rings)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)

    # Keep only rings reasonably close to mainland Korea so distant islets don't stretch the flag
    main_ring = max(ground_rings, key=lambda a: len(a))
    mx0, my0, mx1, my1 = rings_bbox([main_ring])
    m_cx, m_cy = 0.5 * (mx0 + mx1), 0.5 * (my0 + my1)
    m_span = max(mx1 - mx0, my1 - my0, 30.0)

    # Lift kinematics: floating height + perspective zoom-closer + subtle gentle hover bob
    bob = math.sin(t * 4.5) * 4.5 * lift
    elev_y = -lift * 64.0 + bob
    elev_scale = 1.0 + lift * 0.085

    def _transform_rings(rings, dx: float, dy: float, sc: float) -> list[np.ndarray]:
        res = []
        for r in rings:
            nr = np.empty_like(r)
            nr[:, 0] = (r[:, 0] - m_cx) * sc + m_cx + dx
            nr[:, 1] = (r[:, 1] - m_cy) * sc + m_cy + dy
            res.append(nr)
        return res

    # 1) Soft multi-layer cast shadow ON the tilted map ground plane!
    sh_dx = 10.0 + lift * 28.0
    sh_dy = 12.0 + lift * 46.0
    ctx.save()
    for step, (ox, oy, a_sh) in enumerate((
        (sh_dx * 1.15, sh_dy * 1.15, 0.14),
        (sh_dx * 1.00, sh_dy * 1.00, 0.24),
        (sh_dx * 0.85, sh_dy * 0.85, 0.22),
    )):
        sh_rings = _transform_rings(ground_rings, ox, oy, 1.0 + lift * 0.02)
        _trace_rings(ctx, sh_rings)
        ctx.set_source_rgba(0.02, 0.04, 0.09, a_sh * alpha)
        ctx.fill()
    ctx.restore()

    # 2) Solid 3D Extruded Side-Wall Bevel (gives unmistakable physical 2.8D slab thickness!)
    wall_depth = int(round(5 + lift * 13))
    ctx.save()
    for d in range(wall_depth, 0, -1):
        u = d / max(1, wall_depth)
        # Deep slate blue at bottom edge -> bright royal sapphire near top rim
        cr = 0.07 + (1.0 - u) * 0.12
        cg = 0.14 + (1.0 - u) * 0.24
        cb = 0.28 + (1.0 - u) * 0.42
        w_rings = _transform_rings(ground_rings, 0.0, elev_y + d * 1.15, elev_scale)
        _trace_rings(ctx, w_rings)
        ctx.set_source_rgba(cr, cg, cb, 0.96 * alpha)
        ctx.fill()
    ctx.restore()

    # 3) Top Face: Crisp Masked Taegeukgi (`kr`) Flag + Glossy Rim Highlight!
    top_rings = _transform_rings(ground_rings, 0.0, elev_y, elev_scale)
    flag_surf = load_flag("kr")
    fw, fh = flag_surf.get_width(), flag_surf.get_height()
    # Fit flag cleanly onto mainland Korea bounding box
    tx0 = (mx0 - m_cx) * elev_scale + m_cx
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
    ctx.set_source(pat)
    ctx.paint_with_alpha(0.96 * alpha)
    ctx.restore()

    # Subtle diagonal specular sheen across lifted top face
    if lift > 0.1:
        ctx.save()
        _trace_rings(ctx, top_rings)
        ctx.clip()
        lg = cairo.LinearGradient(tx0, ty0, tx0 + tbw, ty0 + tbh)
        lg.add_color_stop_rgba(0.0, 1.0, 1.0, 1.0, 0.22 * lift * alpha)
        lg.add_color_stop_rgba(0.45, 1.0, 1.0, 1.0, 0.0)
        lg.add_color_stop_rgba(1.0, 0.04, 0.08, 0.16, 0.16 * lift * alpha)
        ctx.set_source(lg)
        ctx.paint()
        ctx.restore()

    # Outer luminous gold-white rim outline
    ctx.save()
    _trace_rings(ctx, top_rings)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(1.0, 0.84, 0.30, 0.42 * alpha)
    ctx.set_line_width(9.0)
    ctx.stroke_preserve()
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.98 * alpha)
    ctx.set_line_width(3.2)
    ctx.stroke()
    ctx.restore()

    top_cx, top_cy = m_cx, m_cy + elev_y
    if show_label and m_span >= 45.0:
        typography.paint_text(
            ctx, "대한민국", top_cx, top_cy - m_span * 0.58 - 18.0, anchor="center", alpha=alpha,
            family="gmarket_bold", size=32, fill=brand.GOLD_RGBA,
            stroke_width=6, stroke_fill=(12, 16, 24, 248), shadow_offset=(0, 3), shadow_blur=6,
        )
    return (top_cx, top_cy)


def _korea_piece_state(t: float) -> tuple[bool, float, float, float]:
    """Returns `(visible, lon, lat, lift)` animating South Korea being plucked, flown, dragged, dropped & snapped back!"""
    # 1) Plucked off Korean Peninsula (0.00 - 2.65s)
    if t < 2.65:
        lift = E.out_cubic(E.clamp((t - 0.35) / 0.85))
        return (True, KR_HOME_LL[0], KR_HOME_LL[1], lift)

    # 2) Arrives hovering high over Western Europe -> drops onto Belgium + Luxembourg! (2.65 - 7.35s)
    if t < 7.35:
        if t < 5.05:
            # Hovering dramatically above Benelux/Central Europe
            u = E.in_out_cubic(E.clamp((t - 2.65) / 2.20))
            lo = 7.8 + (BELUX_LL[0] - 7.8) * u
            la = 51.8 + (BELUX_LL[1] - 51.8) * u
            return (True, lo, la, 0.92 - 0.12 * u)
        else:
            # Slams down right onto Belgium + Luxembourg!
            drop = E.out_cubic(E.clamp((t - 5.05) / 0.55))
            return (True, BELUX_LL[0], BELUX_LL[1], 0.80 * (1.0 - drop) + 0.12)

    # 3) Lifts & slides SE onto Switzerland -> slams down! (7.35 - 10.65s)
    if t < 10.65:
        u = E.in_out_cubic(E.clamp((t - 7.35) / 1.15))
        lo = BELUX_LL[0] + (SWISS_LL[0] - BELUX_LL[0]) * u
        la = BELUX_LL[1] + (SWISS_LL[1] - BELUX_LL[1]) * u
        # Parabolic hop: lifts up mid-drag, slams down onto Switzerland!
        hop = math.sin(u * math.pi)
        lift = 0.12 + hop * 0.78
        return (True, lo, la, lift)

    # 4) Lifts & glides NW onto Netherlands + Belgium combined -> slams down! (10.65 - 14.00s)
    if t < 14.00:
        u = E.in_out_cubic(E.clamp((t - 10.65) / 1.05))
        lo = SWISS_LL[0] + (NL_BE_LL[0] - SWISS_LL[0]) * u
        la = SWISS_LL[1] + (NL_BE_LL[1] - SWISS_LL[1]) * u
        hop = math.sin(u * math.pi)
        lift = 0.12 + hop * 0.82
        return (True, lo, la, lift)

    # 5) Parks cleanly over Central Europe while 27 smaller countries light up (14.00 - 17.85s)
    if t < 17.85:
        u = E.in_out_cubic(E.clamp((t - 14.00) / 0.80))
        lo = NL_BE_LL[0] + (EU_PARK_LL[0] - NL_BE_LL[0]) * u
        la = NL_BE_LL[1] + (EU_PARK_LL[1] - NL_BE_LL[1]) * u
        return (True, lo, la, 0.25 + 0.15 * u)

    # Hidden during 5-country Population reveal & Joey meme (17.85 - 24.00s) so Europe's Top 5 shine unobstructed!
    if t < 24.00:
        return (False, EU_PARK_LL[0], EU_PARK_LL[1], 0.0)

    # 6) Swoops back over Korean Peninsula & SNAPS MAGNETICALLY into its socket! (24.00 - 28.60s)
    if t < 28.60:
        if t < T_SNAP_BACK - 0.55:
            return (True, KR_HOME_LL[0], KR_HOME_LL[1], 0.95)
        snap = E.out_cubic(E.clamp((t - (T_SNAP_BACK - 0.55)) / 0.60))
        return (True, KR_HOME_LL[0], KR_HOME_LL[1], 0.95 * (1.0 - snap))

    # Flush on map during Titan Zoom-Out (drawn as crisp map flag so China/Russia scale pops!)
    return (False, KR_HOME_LL[0], KR_HOME_LL[1], 0.0)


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

    # ── 1. FLAT MERCATOR PASS: GROUND POLYGONS, CUTOUT SOCKET & RIPPLES ──
    # A) Dark recessed socket left behind when Korea is plucked (0.40 - 2.65s) & waiting when returning (24.00 - 27.60s)!
    a_sock = max(
        E.envelope(t, 0.35, 2.70, 0.25, 0.20),
        E.envelope(t, 24.00, 27.60, 0.25, 0.35),
    )
    if a_sock > 0.01:
        sr_sock = fr.screen_rings(fr.wrap_rings(s["kr"].merc_rings))
        _trace_rings(ctx, sr_sock)
        ctx.set_source_rgba(0.03, 0.05, 0.09, 0.78 * a_sock)
        ctx.fill()
        fr.glow_stroke(sr_sock, width=3.6, color="#FFD44C", glow_color="#38BDF8", alpha=0.95 * a_sock, glow=14.0)

    # B) Europe target countries glowing UNDERNEATH Korea's drop zones (2.65 - 14.10s)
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

        # Impact shockwave ripples on each of the 3 tactile slams!
        if 5.50 <= t <= 7.20:
            fr.ripple_waves(*BELUX_LL, t, color="#FFD44C", max_r=165.0, alpha=0.95 * E.envelope(t, 5.50, 7.20, 0.08, 0.30))
        if 8.40 <= t <= 10.50:
            fr.ripple_waves(*SWISS_LL, t, color="#EF4444", max_r=165.0, alpha=0.95 * E.envelope(t, 8.40, 10.50, 0.08, 0.30))
        if 11.60 <= t <= 13.85:
            fr.ripple_waves(*NL_BE_LL, t, color="#38BDF8", max_r=180.0, alpha=0.95 * E.envelope(t, 11.60, 13.85, 0.08, 0.30))

    # C) Act 5: 24+ European countries smaller than Korea cascade-light up! (14.00 - 17.85s)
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

    # D) Act 6: ONLY 5 European countries more populous than Korea ignite in vivid flags! (17.85 - 23.75s)
    a_pop = E.envelope(t, 17.85, 23.75, 0.30, 0.30)
    if a_pop > 0.01:
        for idx, (k_shp, f_code, _, _) in enumerate(POP_TOP5):
            ts_i = 18.05 + idx * 0.34
            if t >= ts_i:
                _paint_country_vivid(fr, s[k_shp], f_code, t, ts_i, a_pop, glow_color="#FFD44C", flag_alpha=0.86, dim_alpha=0.38 if idx == 0 else 0.0)

    # E) Act 7 & 8: Magnetic snap ripple + China (95x) + Russia (170x) Titan Eruption! (27.00 - 38.60s)
    if 26.80 <= t <= 28.40:
        fr.ripple_waves(*KR_HOME_LL, t, color="#FFD44C", max_r=170.0, alpha=0.95 * E.envelope(t, 26.80, 28.40, 0.08, 0.30))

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

    # ── 3. TRUE 2.8D FLOATING EXTRUDED SOUTH KOREA SLAB (POST-WARP RAZOR-SHARP 3D!) ──
    kr_vis, kr_lon, kr_lat, kr_lift = _korea_piece_state(t)
    if kr_vis:
        show_lbl = 3.20 <= t < 17.60
        _draw_korea_28d(fr, s["kr"], kr_lon, kr_lat, H_mat, lift=kr_lift, alpha=1.0, t=t, show_label=show_lbl)

    # ── 4. CLEAN MINIMAL EDITORIAL HEADERS & AUTO-FITTED CARDS (y >= 290px, MAX 1-2 PER SCREEN!) ──
    # Hook Banner (0.00 - 2.45s)
    a_hb = E.envelope(t, 0.0, 2.45, 0.14, 0.25)
    if a_hb > 0.01:
        brand.hook_banner(
            ctx, HOOK_LINES[0], HOOK_LINES[1], kicker=HOOK_KICKER,
            W=W, y=420.0, scale=E.out_back(E.clamp(t / 0.28)), alpha=a_hb, t=t,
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
