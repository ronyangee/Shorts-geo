"""Slot 1 (2026-12-31): 세계지도에 속았다! 한국과 겹쳐본 진짜 크기 반전 3곳.

Style (docs/STYLE_GUIDE.md — Clean 2.8D Editorial Map Documentary Standard):
- Native 3D orthographic rotating globe (`engine/globe3d.py`) explaining high-latitude stretching.
- Exact spherical true-size re-projection (`Shape.moved_to`) with 2.8D extruded bevel walls,
  cast shadows, tectonic chasm footprints, and world-locked national flags (`fr.fill_flag`).
- Zero neon glow / zero mascot stickers / zero graph top-pills or sub-labels.
- Strict horizontal centering on `BR.SAFE_CENTER_X = 540px` and Safe Zone (`x: 62-920, y: 275-1460`).
- Auto-rendered boxless `Gmarket Sans Bold` kinetic subtitles via `engine/render.py`.
"""
from __future__ import annotations

import math
import os

import cairo
import numpy as np

from engine import brand as BR
from engine import canvas as CV
from engine import ease as E
from engine import geo, globe3d, timing, typography
from engine.camera import CameraPath, View

W, H, FPS = 1080, 1920, 30
TILE_PROVIDER = "s2"
ATTRIBUTION = True
MAX_LEVEL = 8

HERE = os.path.dirname(os.path.abspath(__file__))
PDIR = HERE

VO_OFFSET = 0.0
WDS = timing.Words(os.path.join(HERE, "vo", "words.json"), offset=VO_OFFSET)
VO = [("vo/voice.wav", VO_OFFSET)]
MUSIC = ("signature", -15.0)
DURATION = 38.26  # VO ends 36.46s + 1.80s tail (33-40s Slot 1 target)


def _at(word: str, fallback: float, n: int = 1) -> float:
    try:
        return float(WDS.at(word, n=n))
    except Exception:
        return fallback


# Exact word-locked timing anchors from faster-whisper alignment
T_DECEIVE = _at("속고", 3.10)
T_GLOBE = _at("둥근", 4.36)
T_BALLOON = _at("풍선처럼", 7.16)
T_GRL_START = _at("실제", 8.88)
T_GRL_14 = _at("14분의", 10.70)
T_GRL_22 = _at("약", 12.80)
T_SWE_START = _at("스웨덴도", 14.80)
T_SWE_14 = _at("14배", 16.72)
T_SWE_OVER = _at("겹쳐보면", 18.88)
T_SWE_45 = _at("4.5배밖에", 19.78)
T_RUS_TWIST = _at("근데", 21.52)
T_RUS_DRAG = _at("적도로", 24.38)
T_RUS_QUARTER = _at("4분의", 26.18)
T_RUS_SHRINK = _at("쪼그라드는데요", 26.70)
T_RUS_170 = _at("170배나", 28.44)
T_RUS_AF = _at("아프리카", 30.52, n=3)
T_RUS_60 = _at("60%도", 31.42)
T_CTA = _at("다음엔", 33.10)

# 3-in-1 Hook metadata (QA Gate #2)
HOOK_KICKER = "세계지도 착시 폭로"
HOOK_LINES = ("세계지도에 속았다!", "진짜 크기로 줄여보면?")

# Boxless Gmarket Sans Bold kinetic subtitles (auto-rendered by engine/render.py)
SUBTITLES = WDS.build_subtitles(max_words=4, max_chars=13)
HIGHLIGHTS = {
    "그린란드가": BR.GOLD_RGBA,
    "아프리카만": BR.CRIMSON_RGBA,
    "속고": BR.CRIMSON_RGBA,
    "북극": BR.GOLD_RGBA,
    "풍선처럼": BR.GOLD_RGBA,
    "14분의": BR.CRIMSON_RGBA,
    "22배": BR.GOLD_RGBA,
    "스웨덴도": BR.GOLD_RGBA,
    "14배": BR.CRIMSON_RGBA,
    "4.5배밖에": BR.GOLD_RGBA,
    "러시아입니다.": BR.CRIMSON_RGBA,
    "적도로": BR.GOLD_RGBA,
    "4분의": BR.CRIMSON_RGBA,
    "쪼그라드는데요.": BR.CRIMSON_RGBA,
    "170배나": BR.GOLD_RGBA,
    "60%도": BR.CRIMSON_RGBA,
    "댓글로": BR.GOLD_RGBA,
}

# 1 single verified text-free GIPHY meme (Cosmo Kramer Mind Blown, 1.65s = 4.3% <= 20%)
MEMES = [
    {
        "src": os.path.join(HERE, "assets", "memes", "kramer_mindblown.mp4"),
        "at": round(T_RUS_SHRINK - 0.10, 2),
        "duration": 1.65,
        "mode": "pip",
        "y": 405.0,
        "width": 520,
        "height": 330,
        "top_text": "러시아가 이만큼 줄어든다고?!",
        "sfx": [("what", 0.0), ("vine_boom", 0.14)],
    }
]

# Beat-synced SFX anchored to 108 BPM BeatGrid + narrative impacts
SFX = [
    (0.02, "boom", {"gain": 0.48}),
    (1.50, "earth_rip", {"dur": 1.05, "gain": 0.65}),
    (T_DECEIVE, "vine_boom", {"gain": 0.44}),
    (timing.snap_to_beat(T_GLOBE, 108.0), "whoosh", {"dur": 0.85, "gain": 0.48}),
    (timing.snap_to_beat(T_BALLOON, 108.0), "riser", {"dur": 0.70, "gain": 0.36}),
    (timing.snap_to_beat(T_GRL_START + 0.1, 108.0), "earth_rip", {"dur": 0.90, "gain": 0.70}),
    (timing.snap_to_beat(T_GRL_14 + 0.35, 108.0), "earth_slam", {"dur": 0.80, "gain": 0.85}),
    (timing.snap_to_beat(T_GRL_22, 108.0), "ding", {"gain": 0.50}),
    (timing.snap_to_beat(T_SWE_START, 108.0), "whoosh", {"dur": 0.75, "gain": 0.46}),
    (timing.snap_to_beat(T_SWE_14, 108.0), "pop", {"gain": 0.40}),
    (timing.snap_to_beat(T_SWE_OVER, 108.0), "whoosh", {"dur": 0.75, "gain": 0.48}),
    (timing.snap_to_beat(T_SWE_45 + 0.15, 108.0), "earth_slam", {"dur": 0.72, "gain": 0.80}),
    (timing.snap_to_beat(T_RUS_TWIST, 108.0), "riser", {"dur": 0.70, "gain": 0.42}),
    (timing.snap_to_beat(T_RUS_DRAG, 108.0), "earth_rip", {"dur": 1.15, "gain": 0.78}),
    (timing.snap_to_beat(T_RUS_QUARTER, 108.0), "earth_slam", {"dur": 0.88, "gain": 0.90}),
    (timing.snap_to_beat(T_RUS_170, 108.0), "ding", {"gain": 0.50}),
    (timing.snap_to_beat(T_RUS_60, 108.0), "boom", {"gain": 0.52}),
    (timing.snap_to_beat(T_CTA, 108.0), "paper_flip", {"gain": 0.38}),
    (timing.snap_to_beat(T_CTA + 0.15, 108.0), "ding", {"gain": 0.42}),
]

# Key geographic coordinates
KR_LL = (127.8, 36.4)
GRL_LL = (-41.3, 73.5)
SWE_LL = (16.8, 62.8)
RUS_LL = (92.0, 62.0)
AF_CENTER_LL = (18.5, 4.0)
GRL_IN_AF_LL = (16.0, 12.0)
KR_IN_AF_LL = (33.5, 11.5)
RUS_IN_AF_LL = (17.5, 7.0)
KR_BESIDE_RUS_LL = (38.0, -14.0)

AFRICA_ISO3 = [
    "DZA", "AGO", "BEN", "BWA", "BFA", "BDI", "CMR", "CPV", "CAF", "TCD",
    "COM", "COG", "COD", "CIV", "DJI", "EGY", "GNQ", "ERI", "SWZ", "ETH",
    "GAB", "GMB", "GHA", "GIN", "GNB", "KEN", "LSO", "LBR", "LBY", "MDG",
    "MWI", "MLI", "MRT", "MUS", "MAR", "MOZ", "NAM", "NER", "NGA", "RWA",
    "STP", "SEN", "SYC", "SLE", "SOM", "ZAF", "SSD", "SDN", "TZA", "TGO",
    "TUN", "UGA", "ESH", "ZMB", "ZWE",
]

# Camera Views (strictly framed with generous Safe Zone padding)
V_HOOK = View.fit_points(
    [(-68.0, -28.0), (52.0, 79.0), (-12.0, 26.0)],
    W=W, H=H, pad_left=0.06, pad_right=0.14, pad_top=0.28, pad_bottom=0.24, min_width_deg=118.0,
).tilted(14.0, 0.0)

V_GLOBE_BG = View.at(-10.0, 32.0, 115.0, pitch=0.0, bearing=0.0)

V_AF_GRL = View.fit_points(
    [(-64.0, -32.0), (50.0, 78.0)],
    W=W, H=H, pad_left=0.08, pad_right=0.15, pad_top=0.22, pad_bottom=0.31, min_width_deg=112.0,
).tilted(15.0, 0.0)

V_AF_CLOSE = View.fit_points(
    [(-17.0, -34.0), (50.0, 35.0)],
    W=W, H=H, pad_left=0.09, pad_right=0.15, pad_top=0.23, pad_bottom=0.32, min_width_deg=68.0,
).tilted(13.5, 0.0)

V_SWE_WIDE = View.fit_points(
    [(2.0, 52.0), (34.0, 70.0), SWE_LL],
    W=W, H=H, pad_left=0.10, pad_right=0.16, pad_top=0.24, pad_bottom=0.32, min_width_deg=34.0,
).tilted(16.0, 0.0)

V_KR_DROP = View.fit_points(
    [(122.0, 30.0), (133.5, 42.5), KR_LL],
    W=W, H=H, pad_left=0.10, pad_right=0.16, pad_top=0.23, pad_bottom=0.31, min_width_deg=16.0,
).tilted(17.5, 0.0)

V_RUS_WIDE = View.fit_points(
    [(20.0, 42.0), (166.0, 74.0)],
    W=W, H=H, pad_left=0.06, pad_right=0.14, pad_top=0.22, pad_bottom=0.32, min_width_deg=142.0,
).tilted(12.0, 0.0)

V_RUS_TO_AF = View.fit_points(
    [(-14.0, -14.0), (128.0, 72.0)],
    W=W, H=H, pad_left=0.06, pad_right=0.14, pad_top=0.22, pad_bottom=0.24, min_width_deg=118.0,
).tilted(11.5, 0.0)

V_AF_FINAL = View.fit_points(
    [(-18.0, -35.0), (52.0, 36.0)],
    W=W, H=H, pad_left=0.08, pad_right=0.15, pad_top=0.25, pad_bottom=0.34, min_width_deg=72.0,
).tilted(12.0, 0.0)

CAM = (
    CameraPath(V_HOOK, breathe_amp=0.0020)
    .drift(0.0, T_GLOBE - 0.15, zoom=1.05, dpitch=2.5)
    .fly(T_GLOBE - 0.15, T_GLOBE + 0.55, V_GLOBE_BG, rho=1.08)
    .drift(T_GLOBE + 0.55, T_GRL_START - 0.35, zoom=1.01)
    .fly(T_GRL_START - 0.35, T_GRL_START + 0.55, V_AF_GRL, rho=1.18)
    .drift(T_GRL_START + 0.55, T_GRL_14 + 0.45, zoom=1.02)
    .fly(T_GRL_14 + 0.45, T_GRL_22 - 0.30, V_AF_CLOSE, rho=1.16)
    .drift(T_GRL_22 - 0.30, T_SWE_START - 0.35, zoom=1.02)
    .fly(T_SWE_START - 0.35, T_SWE_START + 0.65, V_SWE_WIDE, rho=1.20)
    .drift(T_SWE_START + 0.65, T_SWE_OVER - 0.55, zoom=1.04)
    .fly(T_SWE_OVER - 0.55, T_SWE_OVER + 0.45, V_KR_DROP, rho=1.24)
    .drift(T_SWE_OVER + 0.45, T_RUS_TWIST - 0.25, zoom=1.03)
    .fly(T_RUS_TWIST - 0.25, T_RUS_TWIST + 0.75, V_RUS_WIDE, rho=1.20)
    .drift(T_RUS_TWIST + 0.75, T_RUS_DRAG - 0.10, zoom=1.03)
    .fly(T_RUS_DRAG - 0.10, T_RUS_DRAG + 0.90, V_RUS_TO_AF, rho=1.14)
    .drift(T_RUS_DRAG + 0.90, T_RUS_170 - 0.35, zoom=1.02)
    .fly(T_RUS_170 - 0.35, T_RUS_170 + 0.75, V_AF_FINAL, rho=1.18)
    .drift(T_RUS_170 + 0.75, DURATION, zoom=1.015)
    .punch(1.55, 0.26, 0.94)
    .shake(1.58, dur=0.35, px=12.0, freq=34.0)
    .punch(T_GRL_14 + 0.35, 0.28, 0.94)
    .shake(T_GRL_14 + 0.35, dur=0.34, px=12.0, freq=35.0)
    .punch(T_SWE_45 + 0.15, 0.28, 0.94)
    .shake(T_SWE_45 + 0.15, dur=0.30, px=11.0, freq=35.0)
    .punch(T_RUS_QUARTER, 0.30, 0.93)
    .shake(T_RUS_QUARTER, dur=0.45, px=15.0, freq=36.0)
    .punch(T_RUS_60, 0.25, 0.96)
)


def camera(t: float) -> View:
    return CAM(t)


FRAME_CHECKS = [
    (2.0, [("아프리카", *AF_CENTER_LL)]),
    (12.2, [("아프리카", *AF_CENTER_LL), ("그린란드", *GRL_IN_AF_LL)]),
    (16.6, [("스웨덴", *SWE_LL)]),
    (19.8, [("한국", *KR_LL)]),
    (29.8, [("아프리카", *AF_CENTER_LL), ("러시아", *RUS_IN_AF_LL)]),
    (34.5, [("아프리카", *AF_CENTER_LL)]),
]


def setup() -> dict:
    kor = geo.country("KOR")
    grl = geo.country("GRL")
    swe = geo.country("SWE")
    rus_full = geo.country("RUS")
    # Exclude tiny far-eastern Chukotka wrap across anti-meridian so polygons never stretch worldwide
    rus_rings = [r for r in rus_full.rings if np.asarray(r)[:, 0].min() > 0.0 and len(r) >= 4]
    rus = geo.Shape(rus_rings, name="Russia")

    # Load all 55 African nations for a crisp silhouette union
    af_shapes = []
    for iso in AFRICA_ISO3:
        try:
            af_shapes.append(geo.country(iso))
        except Exception:
            pass
    af_merc_rings = []
    for s in af_shapes:
        for mr in s.merc_rings:
            af_merc_rings.append(mr)

    # Precompute exact spherical true-size moved Mercator rings
    grl_in_af = grl.moved_to(*GRL_IN_AF_LL)
    kr_in_af = kor.moved_to(*KR_IN_AF_LL)
    swe_on_kr = swe.moved_to(*KR_LL)
    rus_in_af = rus.moved_to(*RUS_IN_AF_LL)
    kr_beside_rus = kor.moved_to(*KR_BESIDE_RUS_LL)

    return {
        "kor": kor,
        "grl": grl,
        "swe": swe,
        "rus": rus,
        "af_shapes": af_shapes,
        "af_merc_rings": af_merc_rings,
        "grl_in_af": grl_in_af,
        "kr_in_af": kr_in_af,
        "swe_on_kr": swe_on_kr,
        "rus_in_af": rus_in_af,
        "kr_beside_rus": kr_beside_rus,
    }


def _env(t: float, t0: float, t1: float, fi: float = 0.25, fo: float = 0.28) -> float:
    a_in = E.prog(t, t0, t0 + fi)
    a_out = 1.0 - E.prog(t, t1 - fo, t1)
    return E.clamp(min(a_in, a_out))


def _project_rings_25d(rings: list[np.ndarray], H_mat: np.ndarray | None) -> list[np.ndarray]:
    if H_mat is None:
        return rings
    out = []
    for r in rings:
        pts = np.asarray(r, dtype=np.float64)
        if len(pts) < 3:
            continue
        ones = np.ones((len(pts), 1), dtype=np.float64)
        proj = np.hstack([pts, ones]) @ H_mat.T
        w = np.where(np.abs(proj[:, 2:3]) > 1e-9, proj[:, 2:3], 1.0)
        out.append(proj[:, :2] / w)
    return out


def _trace_rings(ctx: cairo.Context, rings: list[np.ndarray]) -> None:
    ctx.new_path()
    for r in rings:
        if len(r) < 3:
            continue
        ctx.move_to(float(r[0, 0]), float(r[0, 1]))
        for x, y in r[1:]:
            ctx.line_to(float(x), float(y))
        ctx.close_path()


def _merc_to_screen_25d(fr: CV.Frame, merc_rings: list[np.ndarray], H_mat: np.ndarray | None) -> list[np.ndarray]:
    sr = fr.screen_rings(fr.wrap_rings(merc_rings))
    return _project_rings_25d(sr, H_mat)


def _rings_center(rings: list[np.ndarray]) -> tuple[float, float]:
    if not rings:
        return (540.0, 960.0)
    biggest = max(rings, key=lambda a: len(a))
    x0, y0, x1, y1 = CV.rings_bbox([biggest])
    return (0.5 * (x0 + x1), 0.5 * (y0 + y1))


def _lerp(a: float, b: float, p: float) -> float:
    return a + (b - a) * p


def _interp_rings_scaled(
    src_rings: list[np.ndarray],
    dst_rings: list[np.ndarray],
    p: float,
    lift_px: float = 0.0,
) -> list[np.ndarray]:
    """Smoothly translates & scales each ring from src_rings (Mercator high-lat) to dst_rings (true-size)."""
    if not src_rings:
        return dst_rings
    if not dst_rings:
        return src_rings
    p = E.clamp(p)
    sx0, sy0, sx1, sy1 = CV.rings_bbox([max(src_rings, key=len)])
    dx0, dy0, dx1, dy1 = CV.rings_bbox([max(dst_rings, key=len)])
    scx, scy = 0.5 * (sx0 + sx1), 0.5 * (sy0 + sy1)
    dcx, dcy = 0.5 * (dx0 + dx1), 0.5 * (dy0 + dy1)
    sw, sh = max(1e-3, sx1 - sx0), max(1e-3, sy1 - sy0)
    dw, dh = max(1e-3, dx1 - dx0), max(1e-3, dy1 - dy0)
    kx = _lerp(1.0, dw / sw, p)
    ky = _lerp(1.0, dh / sh, p)
    tx = _lerp(scx, dcx, p)
    ty = _lerp(scy, dcy, p) - lift_px

    out = []
    for r in src_rings:
        if len(r) < 3:
            continue
        nr = np.empty_like(r)
        nr[:, 0] = (r[:, 0] - scx) * kx + tx
        nr[:, 1] = (r[:, 1] - scy) * ky + ty
        out.append(nr)
    return out


def _draw_extruded_flag(
    fr: CV.Frame,
    rings: list[np.ndarray],
    flag_code: str,
    border_rgba: tuple[float, float, float, float],
    depth_px: float = 12.0,
    shadow_offset: tuple[float, float] = (10.0, 18.0),
    alpha: float = 1.0,
    border_w: float = 4.0,
) -> None:
    """Clean 2.8D extruded country slab with realistic cast ground shadow & crisp border (zero neon glow)."""
    if alpha <= 0.01 or not rings:
        return
    ctx = fr.ctx

    # Ground cast shadow
    if shadow_offset[0] != 0 or shadow_offset[1] != 0:
        sh_rings = [r + np.array([[shadow_offset[0], shadow_offset[1]]]) for r in rings]
        ctx.save()
        _trace_rings(ctx, sh_rings)
        ctx.set_source_rgba(0.02, 0.04, 0.08, 0.44 * alpha)
        ctx.fill()
        ctx.restore()

    # Extruded side bevel wall
    steps = max(1, int(round(depth_px / 3.0)))
    for i in range(steps, 0, -1):
        dy = (i / steps) * depth_px
        dx = dy * 0.25
        bevel = [r + np.array([[dx, dy]]) for r in rings]
        shade = 0.10 + 0.08 * (1.0 - i / steps)
        ctx.save()
        _trace_rings(ctx, bevel)
        ctx.set_source_rgba(shade, shade + 0.02, shade + 0.06, 0.96 * alpha)
        ctx.fill()
        ctx.restore()

    # Top face with national flag texture
    x0, y0, x1, y1 = CV.rings_bbox(rings)
    fr.fill_flag(
        rings,
        flag_code,
        alpha=0.96 * alpha,
        wipe=1.0,
        preserve_relief=0.10,
        fit_main_ring=True,
        anchor_bbox=(x0, y0, x1, y1),
    )

    # Clean ink + accent rim
    ctx.save()
    _trace_rings(ctx, rings)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(0.06, 0.08, 0.12, 0.90 * alpha)
    ctx.set_line_width(border_w + 3.0)
    ctx.stroke_preserve()
    ctx.set_source_rgba(border_rgba[0] / 255.0, border_rgba[1] / 255.0, border_rgba[2] / 255.0, (border_rgba[3] / 255.0) * alpha)
    ctx.set_line_width(border_w)
    ctx.stroke()
    ctx.restore()


def _draw_chasm(ctx: cairo.Context, rings: list[np.ndarray], alpha: float) -> None:
    """Muted dark recessed footprint showing where a land piece was lifted from."""
    if alpha <= 0.01 or not rings:
        return
    ctx.save()
    _trace_rings(ctx, rings)
    ctx.set_source_rgba(0.03, 0.05, 0.10, 0.72 * alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.95, 0.75, 0.25, 0.45 * alpha)
    ctx.set_line_width(3.0)
    ctx.set_dash([10.0, 8.0])
    ctx.stroke()
    ctx.restore()


def _draw_impact_ring(ctx: cairo.Context, cx: float, cy: float, u: float, max_r: float = 190.0, rgba=BR.GOLD_RGBA) -> None:
    if u <= 0.0 or u >= 1.0:
        return
    r = 18.0 + max_r * E.out_cubic(u)
    a = (1.0 - u) ** 1.6
    ctx.save()
    ctx.arc(cx, cy, r, 0, math.tau)
    ctx.set_source_rgba(rgba[0] / 255.0, rgba[1] / 255.0, rgba[2] / 255.0, 0.85 * a)
    ctx.set_line_width(max(2.0, 8.0 * (1.0 - u)))
    ctx.stroke()
    ctx.restore()


def _header(ctx: cairo.Context, title: str, alpha: float, y: float = 308.0, size: int = 56, color=BR.WHITE_RGBA) -> None:
    """Clean single-line centered editorial header strictly below SAFE_TOP=275px."""
    if alpha <= 0.01 or not title:
        return
    fitted = typography.fit_font_size(title, "gmarket_bold", max_width=760.0, start_size=size, min_size=34)
    typography.paint_text(
        ctx,
        title,
        BR.SAFE_CENTER_X,
        y,
        anchor="center",
        alpha=alpha,
        family="gmarket_bold",
        size=fitted,
        fill=color,
        stroke_width=8,
        stroke_fill=(10, 14, 22, 245),
        shadow_offset=(0, 5),
        shadow_blur=10,
    )


def _metric_pill(
    ctx: cairo.Context,
    headline: str,
    y: float,
    alpha: float,
    accent_rgba=BR.GOLD_RGBA,
) -> None:
    """Clean single-line bold metric display centered on cx=540 (zero sub-label clutter)."""
    if alpha <= 0.01:
        return
    size = typography.fit_font_size(headline, "gmarket_bold", max_width=740.0, start_size=64, min_size=40)
    typography.paint_text(
        ctx,
        headline,
        BR.SAFE_CENTER_X,
        y,
        anchor="center",
        alpha=alpha,
        family="gmarket_bold",
        size=size,
        fill=accent_rgba,
        stroke_width=9,
        stroke_fill=(10, 14, 22, 245),
        shadow_offset=(0, 6),
        shadow_blur=12,
    )


def _map_label(ctx: cairo.Context, text: str, x: float, y: float, alpha: float, color=BR.WHITE_RGBA, size: int = 40) -> None:
    if alpha <= 0.01:
        return
    # Clamp inside horizontal safe margins to guarantee zero clipping
    x = max(145.0, min(840.0, x))
    y = max(350.0, min(1240.0, y))
    typography.paint_text(
        ctx,
        text,
        x,
        y,
        anchor="center",
        alpha=alpha,
        family="gmarket_bold",
        size=size,
        fill=color,
        stroke_width=7,
        stroke_fill=(10, 14, 22, 240),
        shadow_offset=(0, 4),
        shadow_blur=8,
    )


def _draw_africa_base(fr: CV.Frame, af_merc_rings: list[np.ndarray], H_mat: np.ndarray | None, alpha: float, fill_alpha: float = 0.24) -> list[np.ndarray]:
    sr = _merc_to_screen_25d(fr, af_merc_rings, H_mat)
    if alpha <= 0.01 or not sr:
        return sr
    ctx = fr.ctx
    ctx.save()
    _trace_rings(ctx, sr)
    ctx.set_source_rgba(0.96, 0.75, 0.22, fill_alpha * alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.98, 0.84, 0.34, 0.90 * alpha)
    ctx.set_line_width(3.0)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()
    ctx.restore()
    return sr


def _draw_ratio_bar(ctx: cairo.Context, ratio: float, alpha: float, y: float = 1140.0) -> None:
    """Minimal centered horizontal comparison bar (cx=540, zero top-pills/sub-labels)."""
    if alpha <= 0.01:
        return
    bar_w = 600.0
    bar_h = 34.0
    x0 = BR.SAFE_CENTER_X - bar_w / 2.0

    ctx.save()
    # Africa 100% backdrop track
    ctx.rectangle(x0, y, bar_w, bar_h)
    ctx.set_source_rgba(0.10, 0.14, 0.22, 0.82 * alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.98, 0.84, 0.34, 0.92 * alpha)
    ctx.set_line_width(3.0)
    ctx.stroke()

    # Russia fill (56.3%)
    rw = bar_w * E.clamp(ratio)
    ctx.rectangle(x0 + 2, y + 2, max(0.0, rw - 4), bar_h - 4)
    ctx.set_source_rgba(0.84, 0.22, 0.19, 0.95 * alpha)
    ctx.fill()
    ctx.restore()

    # Concise left/right single-line labels strictly aligned on the bar edges
    typography.paint_text(
        ctx, "러시아 56%", x0 + rw * 0.5, y + bar_h * 0.5, anchor="center", alpha=alpha,
        family="gmarket_bold", size=24, fill=BR.WHITE_RGBA,
        stroke_width=4, stroke_fill=(10, 14, 22, 240),
    )
    typography.paint_text(
        ctx, "아프리카 100%", BR.SAFE_CENTER_X, y - 28.0, anchor="center", alpha=alpha,
        family="gmarket_bold", size=28, fill=BR.GOLD_RGBA,
        stroke_width=5, stroke_fill=(10, 14, 22, 240),
    )


def draw(fr: CV.Frame, state: dict | None = None) -> None:
    if state is None:
        state = setup()
    t = fr.t
    ctx = fr.ctx

    # Subtle cinematic map grading + full-bleed 2.5D perspective
    fr.grade_era(vintage=0.0, darken=0.14)
    H_mat = fr.apply_perspective_25d(sky_hex="#07101C")

    # ============================================================
    # BEAT 1 (0.00 - 4.36s): 3-in-1 Hook — Inflated Greenland vs Africa
    # ============================================================
    if t < T_GLOBE + 0.45:
        a = _env(t, 0.0, T_GLOBE + 0.45, fi=0.01, fo=0.45)
        af_sr = _draw_africa_base(fr, state["af_merc_rings"], H_mat, a, fill_alpha=0.22)
        grl_src = _merc_to_screen_25d(fr, state["grl"].merc_rings, H_mat)
        grl_dst = _merc_to_screen_25d(fr, state["grl_in_af"], H_mat)

        # Hold inflated illusion 0.0-1.45s, then violently snap-shrink inside Africa!
        shrink_p = E.in_out_cubic(E.prog(t, 1.45, 2.75))
        lift = math.sin(shrink_p * math.pi) * 46.0
        if shrink_p > 0.02:
            _draw_chasm(ctx, grl_src, a * min(1.0, shrink_p * 2.0))
        cur_grl = _interp_rings_scaled(grl_src, grl_dst, shrink_p, lift_px=lift)
        _draw_extruded_flag(
            fr, cur_grl, "GL", BR.CRIMSON_RGBA,
            depth_px=8.0 + lift * 0.25,
            shadow_offset=(8.0 + lift * 0.3, 14.0 + lift * 0.45),
            alpha=a, border_w=4.5,
        )
        if 2.70 <= t <= 3.60:
            gcx, gcy = _rings_center(grl_dst)
            _draw_impact_ring(ctx, gcx, gcy, (t - 2.70) / 0.90, max_r=170.0, rgba=BR.CRIMSON_RGBA)

        if shrink_p < 0.35 and af_sr:
            af_cx, af_cy = _rings_center(af_sr)
            _map_label(ctx, "아프리카 대륙", af_cx, af_cy + 130.0, a * (1.0 - shrink_p / 0.35), color=BR.GOLD_RGBA, size=34)

        # Centered 3-in-1 Hook Banner (0.00 - 3.60s)
        hook_a = _env(t, 0.0, 3.60, fi=0.01, fo=0.40)
        BR.hook_banner(
            ctx, HOOK_LINES[0], HOOK_LINES[1], kicker=HOOK_KICKER,
            W=W, y=405.0, scale=1.0 + 0.025 * math.sin(t * 7.0), alpha=hook_a, t=t,
        )

    # ============================================================
    # BEAT 2 (4.20 - 8.95s): Native 3D Rotating Orthographic Globe
    # ============================================================
    if T_GLOBE - 0.15 <= t <= T_GRL_START + 0.15:
        ga = _env(t, T_GLOBE - 0.15, T_GRL_START + 0.15, fi=0.45, fo=0.42)
        u = E.prog(t, T_GLOBE, T_GRL_START)
        c_lon = _lerp(14.0, -40.0, E.in_out_cubic(u))
        c_lat = _lerp(18.0, 62.0, E.in_out_cubic(u))
        globe3d.draw_globe_3d(
            fr, center_lon=c_lon, center_lat=c_lat,
            radius_px=370.0, cx=BR.SAFE_CENTER_X, cy=835.0,
            alpha=ga, bg_hex="#07101C", provider="s2",
            target_ll=(-41.3, 72.0), target_hex="#FF4D4D",
        )
        # Subtle balloon distortion pulse ring on high-latitude zone
        if t >= T_BALLOON - 0.5:
            bu = (t - (T_BALLOON - 0.5)) % 1.35 / 1.35
            _draw_impact_ring(ctx, BR.SAFE_CENTER_X, 650.0, bu, max_r=220.0, rgba=BR.GOLD_RGBA)

        _header(ctx, "북극 쪽 땅이 풍선처럼 팽창", ga, y=318.0, size=50, color=BR.GOLD_RGBA)

    # ============================================================
    # Subtle full-edge latitude lines during flat Mercator comparison beats
    # ============================================================
    if T_GRL_START - 0.1 <= t <= T_RUS_60 + 2.0:
        grid_a = 0.24
        for lat_g, col in [(0.0, "#FFE052"), (36.4, "#86EFAC"), (62.0, "#FF6B59")]:
            fr.parallel_line(lat_g, color=col, glow_color=col, width=2.0, dash=[10.0, 12.0], alpha=grid_a)

    # ============================================================
    # BEAT 3 (8.80 - 14.90s): #1 Greenland -> Africa (1/14) & Korea (22x)
    # ============================================================
    if T_GRL_START - 0.15 <= t <= T_SWE_START + 0.15:
        a = _env(t, T_GRL_START - 0.15, T_SWE_START + 0.15, fi=0.30, fo=0.35)
        af_sr = _draw_africa_base(fr, state["af_merc_rings"], H_mat, a, fill_alpha=0.25)
        grl_src = _merc_to_screen_25d(fr, state["grl"].merc_rings, H_mat)
        grl_dst = _merc_to_screen_25d(fr, state["grl_in_af"], H_mat)
        kr_dst = _merc_to_screen_25d(fr, state["kr_in_af"], H_mat)

        dp = E.in_out_cubic(E.prog(t, T_GRL_START + 0.10, T_GRL_14 + 0.35))
        lift = math.sin(dp * math.pi) * 58.0
        _draw_chasm(ctx, grl_src, a * min(1.0, dp * 2.5))
        cur_grl = _interp_rings_scaled(grl_src, grl_dst, dp, lift_px=lift)
        _draw_extruded_flag(
            fr, cur_grl, "GL", BR.GOLD_RGBA,
            depth_px=8.0 + lift * 0.25,
            shadow_offset=(8.0 + lift * 0.35, 14.0 + lift * 0.50),
            alpha=a, border_w=4.5,
        )

        # Impact ring on landing
        if T_GRL_14 + 0.30 <= t <= T_GRL_14 + 1.25:
            gcx, gcy = _rings_center(grl_dst)
            _draw_impact_ring(ctx, gcx, gcy, (t - (T_GRL_14 + 0.30)) / 0.95, max_r=175.0, rgba=BR.GOLD_RGBA)

        # South Korea pops in right beside shrunken Greenland inside Africa!
        kr_a = E.out_back(E.prog(t, T_GRL_22 - 0.30, T_GRL_22 + 0.15)) * a
        if kr_a > 0.02 and kr_dst:
            _draw_extruded_flag(
                fr, kr_dst, "KR", BR.WHITE_RGBA, depth_px=7.0, shadow_offset=(5.0, 9.0),
                alpha=kr_a, border_w=3.5,
            )
            kcx, kcy = _rings_center(kr_dst)
            _map_label(ctx, "한국", kcx, kcy + 46.0, kr_a, color=BR.WHITE_RGBA, size=34)

        if t < T_GRL_22 - 0.15:
            _metric_pill(ctx, "그린란드 = 아프리카의 1/14", 318.0, a * E.prog(t, T_GRL_START + 0.35, T_GRL_START + 0.70), BR.GOLD_RGBA)
        else:
            _metric_pill(ctx, "한국의 약 22배", 318.0, a * E.prog(t, T_GRL_22 - 0.15, T_GRL_22 + 0.20), BR.CRIMSON_RGBA)

    # ============================================================
    # BEAT 4 (14.65 - 21.60s): #2 Sweden (Map 14x Illusion -> Korea 4.5x)
    # ============================================================
    if T_SWE_START - 0.15 <= t <= T_RUS_TWIST + 0.15:
        a = _env(t, T_SWE_START - 0.15, T_RUS_TWIST + 0.15, fi=0.30, fo=0.30)

        if t < T_SWE_OVER - 0.15:
            # Part 4A: Show inflated Sweden in high-latitude Northern Europe
            swe_sr = _merc_to_screen_25d(fr, state["swe"].merc_rings, H_mat)
            _draw_extruded_flag(
                fr, swe_sr, "SE", BR.GOLD_RGBA, depth_px=12.0, shadow_offset=(10.0, 16.0),
                alpha=a, border_w=4.5,
            )
            _metric_pill(ctx, "지도상 한국보다 약 14배 착시", 318.0, a * E.prog(t, T_SWE_START + 0.2, T_SWE_START + 0.6), BR.CRIMSON_RGBA)
        else:
            # Part 4B: Fly onto Korea and drop Sweden shrinking from exact Mercator scale (1.76x linear = 3.1x area) to true size!
            kr_sr = _merc_to_screen_25d(fr, state["kor"].merc_rings, H_mat)
            swe_dst = _merc_to_screen_25d(fr, state["swe_on_kr"], H_mat)

            dp = E.in_out_cubic(E.prog(t, T_SWE_OVER, T_SWE_45 + 0.15))
            lift = (1.0 - dp) * 140.0
            sc = _lerp(1.76, 1.0, dp)
            scx, scy = _rings_center(swe_dst)
            cur_swe = [
                np.column_stack([(r[:, 0] - scx) * sc + scx, (r[:, 1] - scy) * sc + scy - lift])
                for r in swe_dst
            ]
            _draw_extruded_flag(
                fr, cur_swe, "SE", BR.GOLD_RGBA,
                depth_px=8.0 + lift * 0.10,
                shadow_offset=(8.0 + lift * 0.15, 14.0 + lift * 0.25),
                alpha=a * 0.90, border_w=4.5,
            )
            # Highlight South Korea right on top so viewer immediately sees 4.5x ratio
            _draw_extruded_flag(
                fr, kr_sr, "KR", BR.WHITE_RGBA, depth_px=11.0, shadow_offset=(6.0, 10.0),
                alpha=a, border_w=5.0,
            )
            if T_SWE_45 + 0.10 <= t <= T_SWE_45 + 1.10:
                kcx, kcy = _rings_center(kr_sr)
                _draw_impact_ring(ctx, kcx, kcy, (t - (T_SWE_45 + 0.10)) / 1.00, max_r=220.0, rgba=BR.GOLD_RGBA)

            _metric_pill(ctx, "실제는 고작 4.5배!", 318.0, a * E.prog(t, T_SWE_OVER + 0.20, T_SWE_OVER + 0.55), BR.GOLD_RGBA)

    # ============================================================
    # BEAT 5 (21.40 - 27.55s): #3 Russia Twist -> Drag to Equator (1/4!)
    # ============================================================
    if T_RUS_TWIST - 0.15 <= t <= T_RUS_170 + 0.10:
        a = _env(t, T_RUS_TWIST - 0.15, T_RUS_170 + 0.10, fi=0.25, fo=0.25)
        af_sr = _draw_africa_base(fr, state["af_merc_rings"], H_mat, a * E.prog(t, T_RUS_DRAG - 0.5, T_RUS_DRAG + 0.5), fill_alpha=0.24)
        rus_src = _merc_to_screen_25d(fr, state["rus"].merc_rings, H_mat)
        rus_dst = _merc_to_screen_25d(fr, state["rus_in_af"], H_mat)

        dp = E.in_out_cubic(E.prog(t, T_RUS_DRAG, T_RUS_QUARTER))
        lift = math.sin(dp * math.pi) * 64.0
        if dp > 0.02:
            _draw_chasm(ctx, rus_src, a * min(1.0, dp * 2.5))
        cur_rus = _interp_rings_scaled(rus_src, rus_dst, dp, lift_px=lift)
        _draw_extruded_flag(
            fr, cur_rus, "RU", BR.CRIMSON_RGBA,
            depth_px=10.0 + lift * 0.28,
            shadow_offset=(10.0 + lift * 0.35, 16.0 + lift * 0.50),
            alpha=a, border_w=4.5,
        )
        if T_RUS_QUARTER - 0.05 <= t <= T_RUS_QUARTER + 1.05:
            rcx, rcy = _rings_center(rus_dst)
            _draw_impact_ring(ctx, rcx, rcy, (t - (T_RUS_QUARTER - 0.05)) / 1.10, max_r=260.0, rgba=BR.CRIMSON_RGBA)

        if t < T_RUS_DRAG - 0.10:
            _header(ctx, "진짜 반전, 러시아", a, y=318.0, size=58, color=BR.CRIMSON_RGBA)
        elif t < T_RUS_SHRINK - 0.15:
            _metric_pill(ctx, "적도로 내리면 1/4 축소!", 318.0, a, BR.CRIMSON_RGBA)

    # ============================================================
    # BEAT 6 & 7 (27.35 - 38.26s): Russia inside Africa + Bar + Debate CTA
    # ============================================================
    if T_RUS_170 - 0.15 <= t <= DURATION:
        a = E.prog(t, T_RUS_170 - 0.15, T_RUS_170 + 0.25)
        af_sr = _draw_africa_base(fr, state["af_merc_rings"], H_mat, a, fill_alpha=0.28)
        rus_dst = _merc_to_screen_25d(fr, state["rus_in_af"], H_mat)
        kr_dst = _merc_to_screen_25d(fr, state["kr_beside_rus"], H_mat)
        grl_dst = _merc_to_screen_25d(fr, state["grl_in_af"], H_mat)

        # In the final CTA view, keep all 3 pieces clearly visible in Africa for scale!
        _draw_extruded_flag(
            fr, rus_dst, "RU", BR.CRIMSON_RGBA, depth_px=10.0, shadow_offset=(8.0, 12.0),
            alpha=a * (0.95 if t < T_CTA else 0.72), border_w=4.0,
        )
        if t >= T_CTA - 0.2:
            grl_a = E.prog(t, T_CTA - 0.2, T_CTA + 0.35)
            _draw_extruded_flag(
                fr, grl_dst, "GL", BR.GOLD_RGBA, depth_px=7.0, shadow_offset=(5.0, 8.0),
                alpha=grl_a * 0.90, border_w=3.5,
            )
        _draw_extruded_flag(
            fr, kr_dst, "KR", BR.WHITE_RGBA, depth_px=7.0, shadow_offset=(5.0, 8.0),
            alpha=a, border_w=4.0,
        )
        kcx, kcy = _rings_center(kr_dst)
        _map_label(ctx, "한국", kcx, kcy + 44.0, a * (1.0 - E.prog(t, T_CTA, T_CTA + 0.35)), color=BR.WHITE_RGBA, size=34)

        # Beat 6 header & clean minimal comparison bar
        if t < T_CTA:
            _metric_pill(ctx, "한국의 170배 · 아프리카의 56%", 318.0, a, BR.GOLD_RGBA)
            bar_a = _env(t, T_RUS_AF - 0.55, T_CTA, fi=0.30, fo=0.30)
            _draw_ratio_bar(ctx, 0.563 * E.out_cubic(E.prog(t, T_RUS_AF - 0.45, T_RUS_60 + 0.15)), bar_a, y=1185.0)
        else:
            # Debate CTA Card (last 5.16s, centered on cx=540, zero begging CTA)
            cta_a = E.prog(t, T_CTA, T_CTA + 0.38)
            BR.cta_question_card(
                ctx,
                "다음엔 어느 나라를 겹쳐볼까요?",
                option_a="캐나다 진짜 크기",
                option_b="알래스카 진짜 크기",
                kicker="댓글로 알려주세요",
                W=W,
                y=1085.0,
                scale=1.0,
                alpha=cta_a,
                t=t,
            )
