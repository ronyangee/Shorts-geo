"""Ep.10: 한국 초고층 1위 도시가 서울이 아니라고? 대한민국 도시별 마천루 분포 순위 (2.8D Glass Skyscraper Map).

Data Source (Verified Dec 2026 CVU/CTBUH The Skyscraper Center):
- >=150m International Skyscrapers: Seoul 87 (#23 world), Busan 77 (#27 world), Incheon 50 (#40 world — beats Osaka 47 & London 43!),
  Goyang 14, Gwangmyeong 6, Ulsan 5, Hwaseong 4. Seoul Metro Area total: 168 (#12 world — beats Chicago 137!).
- PLOT TWIST (>=200m Korean Legal Skyscraper / >=300m Supertall):
  >=200m: Busan 25 (#1 in Korea!) vs Seoul 22 (#2) vs Incheon 8 (#3).
  >=300m: Busan 4 (LCT 412m/339m/333m + Zenith 301m) vs Seoul 2 (Lotte World Tower 555m + Parc1 333m) — 2x gap!

Style (docs/STYLE_GUIDE.md — Clean 2.8D Architectural Map Documentary Standard):
- Custom post-warp 2.8D twin-faceted glass curtain-wall skyscraper clusters erupting right out of Korean city coordinates,
  including signature landmarks (Lotte World Tower tapered spire, Busan LCT trio, Songdo POSCO Tower).
- Strict Mobile YouTube Shorts Safe Zone: top headers y>=290px, boxless 70px Gmarket Sans Bold subtitles y=1365px,
  0px black margins, max 1-2 clean text blocks per screen, >=2.5s card dwell, 1 verified text-free GIPHY meme (4.5%).
"""
from __future__ import annotations

import math
import os

import cairo
import numpy as np

from engine import brand, ease as E, geo, infographics, timing, typography
from engine.camera import CameraPath, View
from engine.canvas import Frame, hex2rgb, project_25d

W, H, FPS = 1080, 1920, 30
TILE_PROVIDER = "s2"
ATTRIBUTION = True
MAX_LEVEL = 11

PDIR = os.path.dirname(os.path.abspath(__file__))

VO_OFFSET = 0.0
WDS = timing.Words(os.path.join(PDIR, "vo", "words.json"), offset=VO_OFFSET)
VO = [("vo/voice.wav", VO_OFFSET)]
MUSIC = ("tension", -16.5)
DURATION = 42.50

# Exact word-locked beat timestamps from Whisper alignment
T_150M = WDS.at("150m")
T_RANK5 = WDS.at("5위권에는")
T_GOYANG = WDS.at("4위는")
T_INCHEON = WDS.at("3위는")
T_LONDON = WDS.at("송도")
T_BUSAN2 = WDS.at("2위는")
T_SEOUL1 = WDS.at("1위는")
T_TWIST = WDS.at("근데")
T_200M = WDS.at("200m")
T_BUSAN_WIN = WDS.at("부산이")
T_300M = WDS.at("300m")
T_METRO = WDS.at("수도권")
T_CTA = WDS.at("여러분은")

# 3-in-1 Hook metadata (QA gate item #2)
HOOK_KICKER = "2026 초고층 도시 순위"
HOOK_LINES = ("한국 초고층 1위 도시", "서울이 아니라고?!")

# Boxless 70px Gmarket Sans Bold kinetic subtitles
SUBTITLES = WDS.build_subtitles(max_words=4, max_chars=13)
HIGHLIGHTS = {
    "초고층": brand.GOLD_RGBA,
    "서울일까요?": brand.CRIMSON_RGBA,
    "150m": brand.GOLD_RGBA,
    "광명과": brand.GOLD_RGBA,
    "울산이": brand.GOLD_RGBA,
    "고양시,": brand.GOLD_RGBA,
    "14개입니다.": brand.GOLD_RGBA,
    "인천": brand.GOLD_RGBA,
    "50개,": brand.CRIMSON_RGBA,
    "런던과": brand.GOLD_RGBA,
    "오사카보다": brand.GOLD_RGBA,
    "부산": brand.GOLD_RGBA,
    "77개,": brand.GOLD_RGBA,
    "서울": brand.GOLD_RGBA,
    "87개입니다.": brand.GOLD_RGBA,
    "반전,": brand.CRIMSON_RGBA,
    "200m": brand.CRIMSON_RGBA,
    "부산이": brand.GOLD_RGBA,
    "25개로": brand.CRIMSON_RGBA,
    "1위,": brand.CRIMSON_RGBA,
    "300m": brand.CRIMSON_RGBA,
    "4개로": brand.GOLD_RGBA,
    "2배입니다.": brand.CRIMSON_RGBA,
    "168개로": brand.GOLD_RGBA,
    "시카고까지": brand.GOLD_RGBA,
}

# 1 verified text-free GIPHY reaction meme (Cosmo Kramer Mind Blown, 1.85s = 4.4% <= 20%)
MEMES = [
    dict(
        at=31.75,
        duration=1.85,
        src="kramer_mindblown.mp4",
        mode="pip",
        position="top_right",
        top_text="300m 이상 마천루는",
        bottom_text="부산이 서울의 2배?!",
        sfx=[("what", 0.0), ("vine_boom", 0.14)],
    ),
]

# Tactile architectural impact SFX synced to every city skyline eruption & 200m reversal
SFX = [
    (0.08, "boom", {"gain": 0.56}),
    (0.45, "earth_slam", {"dur": 0.72, "gain": 0.68}),
    (T_150M, "ding", {"gain": 0.44}),
    (T_RANK5, "whoosh", {"dur": 0.52, "gain": 0.44}),
    (T_RANK5 + 0.55, "pop", {"gain": 0.54}),
    (T_RANK5 + 1.15, "pop", {"gain": 0.54}),
    (T_GOYANG, "whoosh", {"dur": 0.55, "gain": 0.46}),
    (T_GOYANG + 0.90, "earth_slam", {"dur": 0.70, "gain": 0.68}),
    (T_INCHEON - 0.10, "whoosh", {"dur": 0.58, "gain": 0.50}),
    (T_INCHEON + 0.45, "earth_slam", {"dur": 0.78, "gain": 0.78}),
    (T_LONDON + 0.60, "ding", {"gain": 0.50}),
    (T_BUSAN2 - 0.15, "whoosh", {"dur": 0.65, "gain": 0.52}),
    (T_BUSAN2 + 0.35, "earth_slam", {"dur": 0.80, "gain": 0.82}),
    (T_SEOUL1 - 0.15, "whoosh", {"dur": 0.60, "gain": 0.50}),
    (T_SEOUL1 + 0.35, "earth_slam", {"dur": 0.82, "gain": 0.84}),
    (T_TWIST, "dramatic_chord", {"gain": 0.64}),
    (T_200M - 0.10, "riser", {"dur": 0.85, "gain": 0.48}),
    (T_BUSAN_WIN + 0.15, "earth_slam", {"dur": 0.92, "gain": 0.92}),
    (T_300M, "boom", {"gain": 0.68}),
    (T_METRO - 0.10, "whoosh", {"dur": 0.72, "gain": 0.50}),
    (T_METRO + 0.95, "ding", {"gain": 0.52}),
    (T_CTA, "pop", {"gain": 0.42}),
]

# Exact Korean city coordinates (lon, lat)
SEOUL_LL = (127.02, 37.53)
BUSAN_LL = (129.15, 35.16)
INCHEON_LL = (126.64, 37.39)
GOYANG_LL = (126.78, 37.66)
GWANGMYEONG_LL = (126.86, 37.44)
ULSAN_LL = (129.31, 35.54)
HWASEONG_LL = (127.07, 37.20)

# Dynamic 2.8D Tilted Camera Views (continuous motion, ZERO black borders!)
V_KOR_OPEN = View.fit_points(
    [(125.6, 34.4), (129.8, 38.2), SEOUL_LL, BUSAN_LL, INCHEON_LL],
    W=W, H=H, pad_left=0.10, pad_right=0.14, pad_top=0.35, pad_bottom=0.20, min_width_deg=6.4,
).tilted(23.5, -2.5)

V_RANK5 = View.fit_points(
    [GWANGMYEONG_LL, ULSAN_LL, (126.2, 34.9), (129.7, 37.9)],
    W=W, H=H, pad_left=0.12, pad_right=0.15, pad_top=0.22, pad_bottom=0.33, min_width_deg=5.8,
).tilted(22.0, 1.5)

V_GOYANG = View.at(126.82, 37.64, 2.35, pitch=26.5, bearing=-2.0)
V_INCHEON = View.at(126.66, 37.41, 2.10, pitch=27.5, bearing=2.5)
V_BUSAN = View.at(129.12, 35.17, 2.15, pitch=27.5, bearing=-3.0)
V_SEOUL = View.at(127.00, 37.53, 2.05, pitch=27.5, bearing=2.0)

V_KOR_DUEL = View.fit_points(
    [(125.9, 34.6), (129.6, 38.0), SEOUL_LL, BUSAN_LL],
    W=W, H=H, pad_left=0.11, pad_right=0.15, pad_top=0.22, pad_bottom=0.34, min_width_deg=5.9,
).tilted(21.5, 0.0)

V_METRO_FINALE = View.fit_points(
    [(125.6, 34.4), (129.9, 38.3), SEOUL_LL, BUSAN_LL, INCHEON_LL],
    W=W, H=H, pad_left=0.10, pad_right=0.14, pad_top=0.22, pad_bottom=0.35, min_width_deg=6.4,
).tilted(22.5, 1.8)

CAM = (
    CameraPath(V_KOR_OPEN, breathe_amp=0.0022)
    .drift(0.0, 6.10, zoom=1.08, dpitch=2.5, dbearing=2.0)
    .fly(6.10, 6.95, V_RANK5, rho=1.18)
    .drift(6.95, 8.95, zoom=1.03)
    .fly(8.95, 9.85, V_GOYANG, rho=1.22)
    .drift(9.85, 12.75, zoom=1.04)
    .fly(12.75, 13.65, V_INCHEON, rho=1.18)
    .drift(13.65, 19.15, zoom=1.04)
    .fly(19.15, 20.05, V_BUSAN, rho=1.25)
    .drift(20.05, 21.15, zoom=1.03)
    .fly(21.15, 22.05, V_SEOUL, rho=1.25)
    .drift(22.05, 23.45, zoom=1.03)
    .fly(23.45, 24.45, V_KOR_DUEL, rho=1.22)
    .drift(24.45, 34.25, zoom=1.03, dpitch=1.5)
    .fly(34.25, 35.30, V_METRO_FINALE, rho=1.18)
    .drift(35.30, DURATION, zoom=1.02)
    .punch(0.45, 0.28, 0.94)
    .shake(0.45, dur=0.32, px=11.0, freq=36.0)
    .punch(T_GOYANG + 0.90, 0.26, 0.95)
    .punch(T_INCHEON + 0.45, 0.28, 0.94)
    .shake(T_INCHEON + 0.45, dur=0.28, px=10.0, freq=36.0)
    .punch(T_BUSAN2 + 0.35, 0.28, 0.94)
    .shake(T_BUSAN2 + 0.35, dur=0.30, px=11.0, freq=36.0)
    .punch(T_SEOUL1 + 0.35, 0.28, 0.94)
    .shake(T_SEOUL1 + 0.35, dur=0.30, px=11.0, freq=36.0)
    .punch(T_BUSAN_WIN + 0.15, 0.34, 0.93)
    .shake(T_BUSAN_WIN + 0.15, dur=0.40, px=14.0, freq=38.0)
    .punch(T_300M, 0.28, 0.95)
)


def camera(t: float) -> View:
    return CAM(t)


FRAME_CHECKS = [
    (7.6, [("광명", *GWANGMYEONG_LL), ("울산", *ULSAN_LL)]),
    (11.0, [("고양", *GOYANG_LL)]),
    (15.0, [("인천 송도", *INCHEON_LL)]),
    (20.6, [("부산 해운대", *BUSAN_LL)]),
    (22.6, [("서울", *SEOUL_LL)]),
    (28.5, [("서울", *SEOUL_LL), ("부산", *BUSAN_LL)]),
    (36.5, [("서울", *SEOUL_LL), ("인천", *INCHEON_LL), ("부산", *BUSAN_LL)]),
]


def setup() -> dict:
    return {
        "kr": geo.country("South Korea"),
        "seoul": geo.admin1("Seoul", "KOR"),
        "busan": geo.admin1("Busan", "KOR"),
        "incheon": geo.admin1("Incheon", "KOR"),
        "gyeonggi": geo.admin1("Gyeonggi", "KOR"),
        "ulsan": geo.admin1("Ulsan", "KOR"),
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


def _highlight_region(
    fr: Frame, shape: geo.Shape, color_hex: str, alpha: float, fill_alpha: float = 0.34, border_w: float = 3.2
) -> None:
    if alpha <= 0.01:
        return
    ctx = fr.ctx
    sr = fr.screen_rings(fr.wrap_rings(shape.merc_rings))
    if not sr:
        return
    r, g, b = hex2rgb(color_hex)
    _trace_rings(ctx, sr)
    ctx.set_source_rgba(r, g, b, fill_alpha * alpha)
    ctx.fill()
    fr.glow_stroke(sr, width=border_w, color="#FFFFFF", glow_color=color_hex, alpha=alpha, glow=12.0, glow_alpha=0.55)


def _draw_glass_tower(
    ctx: cairo.Context,
    bx: float,
    by: float,
    w: float,
    h_px: float,
    *,
    theme: str = "cyan",
    progress: float = 1.0,
    t: float = 0.0,
    alpha: float = 1.0,
    tapered: bool = False,
    angled_roof: bool = False,
    spire: bool = False,
) -> None:
    """Renders a sleek 2.8D architectural twin-faceted glass curtain-wall skyscraper rising vertically from (bx, by)."""
    p = E.out_cubic(E.clamp(progress))
    if p <= 0.01 or alpha <= 0.01 or h_px < 4.0:
        return
    hh = h_px * p
    half_w = w * 0.5
    depth_x = w * 0.44
    depth_y = w * 0.22
    top_scale = 0.36 if tapered else 1.0
    tw = half_w * top_scale
    tdx = depth_x * top_scale

    if theme == "gold":
        lit_top, lit_bot = (1.0, 0.90, 0.45), (0.85, 0.52, 0.08)
        shd_top, shd_bot = (0.72, 0.44, 0.06), (0.28, 0.16, 0.04)
        roof_col = (1.0, 0.96, 0.78)
        win_col = (1.0, 0.98, 0.82)
        beacon_col = (1.0, 0.88, 0.32)
    elif theme == "crimson":
        lit_top, lit_bot = (1.0, 0.54, 0.48), (0.82, 0.18, 0.18)
        shd_top, shd_bot = (0.62, 0.14, 0.16), (0.24, 0.06, 0.09)
        roof_col = (1.0, 0.84, 0.80)
        win_col = (1.0, 0.92, 0.88)
        beacon_col = (1.0, 0.36, 0.32)
    elif theme == "emerald":
        lit_top, lit_bot = (0.45, 0.96, 0.84), (0.06, 0.56, 0.52)
        shd_top, shd_bot = (0.05, 0.42, 0.40), (0.03, 0.18, 0.22)
        roof_col = (0.78, 1.0, 0.96)
        win_col = (0.88, 1.0, 0.98)
        beacon_col = (0.36, 0.96, 0.84)
    else:  # "cyan" — architectural glass blue-silver
        lit_top, lit_bot = (0.58, 0.88, 1.0), (0.14, 0.46, 0.84)
        shd_top, shd_bot = (0.10, 0.32, 0.62), (0.05, 0.14, 0.30)
        roof_col = (0.86, 0.96, 1.0)
        win_col = (0.90, 0.97, 1.0)
        beacon_col = (0.42, 0.88, 1.0)

    # 1) Oblique soft cast shadow stretched across the ground plane
    ctx.save()
    sh_len = hh * 0.42
    ctx.new_path()
    ctx.move_to(bx - half_w, by)
    ctx.line_to(bx + depth_x, by - depth_y * 0.3)
    ctx.line_to(bx + depth_x + sh_len * 0.72, by + sh_len * 0.36)
    ctx.line_to(bx - half_w + sh_len * 0.72, by + sh_len * 0.36 + depth_y * 0.3)
    ctx.close_path()
    ctx.set_source_rgba(0.01, 0.02, 0.05, 0.34 * alpha * p)
    ctx.fill()
    ctx.restore()

    roof_slope = (w * 0.38) if angled_roof else 0.0
    top_y_l = by - hh
    top_y_r = by - hh + roof_slope

    # 2) Left sunlit glass curtain-wall facade
    ctx.save()
    ctx.new_path()
    ctx.move_to(bx - half_w, by - depth_y * 0.4)
    ctx.line_to(bx, by + depth_y * 0.5)
    ctx.line_to(bx, top_y_r + depth_y * 0.4)
    ctx.line_to(bx - tw, top_y_l - depth_y * 0.25)
    ctx.close_path()
    lg_l = cairo.LinearGradient(bx - half_w, top_y_l, bx, by)
    lg_l.add_color_stop_rgba(0.0, *lit_top, 0.96 * alpha)
    lg_l.add_color_stop_rgba(1.0, *lit_bot, 0.96 * alpha)
    ctx.set_source(lg_l)
    ctx.fill_preserve()
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.34 * alpha)
    ctx.set_line_width(1.1)
    ctx.stroke()

    # Horizontal glass floor bands on lit facade
    n_floors = max(3, int(hh / 9.5))
    ctx.set_line_width(1.15)
    for fi in range(1, n_floors):
        fu = fi / n_floors
        fy_l = top_y_l + (by - top_y_l) * fu
        fy_c = top_y_r + (by - top_y_r) * fu
        cur_w = tw + (half_w - tw) * fu
        twinkle = 0.26 + 0.34 * (0.5 + 0.5 * math.sin(fi * 3.7 + bx * 0.1 + t * 2.2))
        ctx.set_source_rgba(*win_col, twinkle * alpha)
        ctx.move_to(bx - cur_w + 1.5, fy_l - depth_y * 0.2)
        ctx.line_to(bx - 1.5, fy_c + depth_y * 0.35)
        ctx.stroke()
    ctx.restore()

    # 3) Right shaded architectural steel-glass facade
    ctx.save()
    ctx.new_path()
    ctx.move_to(bx, by + depth_y * 0.5)
    ctx.line_to(bx + depth_x, by - depth_y * 0.35)
    ctx.line_to(bx + tdx, top_y_l - depth_y * 0.25)
    ctx.line_to(bx, top_y_r + depth_y * 0.4)
    ctx.close_path()
    lg_r = cairo.LinearGradient(bx, top_y_r, bx + depth_x, by)
    lg_r.add_color_stop_rgba(0.0, *shd_top, 0.97 * alpha)
    lg_r.add_color_stop_rgba(1.0, *shd_bot, 0.97 * alpha)
    ctx.set_source(lg_r)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.04, 0.08, 0.14, 0.65 * alpha)
    ctx.set_line_width(1.0)
    ctx.stroke()

    # Subtle shaded window strips on right side
    for fi in range(2, n_floors, 2):
        fu = fi / n_floors
        fy_c = top_y_r + (by - top_y_r) * fu
        fy_r = top_y_l + (by - top_y_l) * fu
        cur_d = tdx + (depth_x - tdx) * fu
        ctx.set_source_rgba(*win_col, 0.22 * alpha)
        ctx.move_to(bx + 1.5, fy_c + depth_y * 0.3)
        ctx.line_to(bx + cur_d - 1.5, fy_r - depth_y * 0.2)
        ctx.stroke()
    ctx.restore()

    # 4) Roof diamond cap (crisp top catch-light)
    ctx.save()
    ctx.new_path()
    ctx.move_to(bx - tw, top_y_l - depth_y * 0.25)
    ctx.line_to(bx, top_y_l - depth_y * 0.85)
    ctx.line_to(bx + tdx, top_y_l - depth_y * 0.25)
    ctx.line_to(bx, top_y_r + depth_y * 0.4)
    ctx.close_path()
    ctx.set_source_rgba(*roof_col, 0.96 * alpha)
    ctx.fill()
    ctx.restore()

    # 5) Signature Spire / Aviation Beacon (Lotte World Tower / LCT / POSCO Tower)
    if spire and p > 0.65:
        sp_a = E.clamp((p - 0.65) / 0.35) * alpha
        sp_h = max(14.0, hh * 0.14)
        top_tip_y = top_y_l - depth_y * 0.85 - sp_h
        ctx.save()
        ctx.set_source_rgba(1.0, 1.0, 1.0, 0.92 * sp_a)
        ctx.set_line_width(2.2)
        ctx.move_to(bx, top_y_l - depth_y * 0.85)
        ctx.line_to(bx, top_tip_y)
        ctx.stroke()
        pulse = 0.65 + 0.35 * math.sin(t * 6.5 + bx * 0.05)
        rg = cairo.RadialGradient(bx, top_tip_y, 1.0, bx, top_tip_y, 16.0 * pulse)
        rg.add_color_stop_rgba(0.0, 1.0, 1.0, 1.0, 0.95 * sp_a)
        rg.add_color_stop_rgba(0.4, *beacon_col, 0.55 * sp_a)
        rg.add_color_stop_rgba(1.0, *beacon_col, 0.0)
        ctx.set_source(rg)
        ctx.arc(bx, top_tip_y, 16.0 * pulse, 0.0, math.tau)
        ctx.fill()
        ctx.restore()


def _draw_city_skyline(
    fr: Frame,
    H_mat: np.ndarray | None,
    lon: float,
    lat: float,
    towers: list[tuple[float, float, float, float, bool, bool, bool]],
    *,
    theme: str = "cyan",
    t: float = 0.0,
    t_start: float = 0.0,
    alpha: float = 1.0,
    scale: float = 1.0,
    label: str = "",
    badge: str = "",
    label_side: str = "top",
    badge_color: tuple[int, int, int, int] = brand.GOLD_RGBA,
) -> tuple[float, float]:
    """Draws a multi-tower 2.8D architectural skyscraper cluster anchored at geographic `(lon, lat)` post-warp."""
    if alpha <= 0.01:
        return (540.0, 960.0)
    ctx = fr.ctx
    sx, sy = project_25d(*fr.ll_to_screen(lon, lat), H_mat)

    # Radiant metropolitan ground glow disc underneath the skyscraper cluster
    p_base = E.out_cubic(E.clamp((t - t_start) / 0.45))
    if p_base > 0.01:
        g_col = (1.0, 0.78, 0.20) if theme == "gold" else ((0.22, 0.92, 0.78) if theme == "emerald" else (0.28, 0.76, 1.0))
        ctx.save()
        ctx.translate(sx, sy)
        ctx.scale(1.0, 0.52)
        rad = 68.0 * scale * p_base
        rg = cairo.RadialGradient(0.0, 0.0, 4.0, 0.0, 0.0, rad)
        rg.add_color_stop_rgba(0.0, *g_col, 0.62 * alpha)
        rg.add_color_stop_rgba(0.55, *g_col, 0.24 * alpha)
        rg.add_color_stop_rgba(1.0, *g_col, 0.0)
        ctx.set_source(rg)
        ctx.arc(0.0, 0.0, rad, 0.0, math.tau)
        ctx.fill()
        ctx.restore()

    # Sort back-to-front by dy so taller/front towers overlap cleanly in 2.8D perspective!
    ordered = sorted(enumerate(towers), key=lambda kv: kv[1][1])
    max_h = 0.0
    for idx, (ox, oy, tw, th, tapered, angled, spire) in ordered:
        delay = idx * 0.06
        p_t = E.clamp((t - (t_start + delay)) / 0.52)
        h_scaled = th * scale
        if h_scaled > max_h:
            max_h = h_scaled
        _draw_glass_tower(
            ctx, sx + ox * scale, sy + oy * scale, tw * scale, h_scaled,
            theme=theme, progress=p_t, t=t, alpha=alpha,
            tapered=tapered, angled_roof=angled, spire=spire,
        )

    # Crisp auto-positioned city label & count callout
    p_lbl = E.clamp((t - (t_start + 0.15)) / 0.30) * alpha
    if p_lbl > 0.01 and label:
        if label_side == "top":
            lx, ly = sx, sy - max_h - 46.0 * scale - 24.0
        elif label_side == "left":
            lx, ly = sx - 135.0, sy - max_h * 0.55
        elif label_side == "right":
            lx, ly = sx + 135.0, sy - max_h * 0.55
        else:
            lx, ly = sx, sy + 52.0
        lx = max(135.0, min(875.0, lx))
        ly = max(415.0, min(1180.0, ly))
        typography.paint_text(
            ctx, label, lx, ly, anchor="center", alpha=p_lbl,
            family="gmarket_bold", size=34, fill=(255, 255, 255, 255),
            stroke_width=6, stroke_fill=(10, 14, 22, 248), shadow_offset=(0, 3), shadow_blur=6,
        )
        if badge:
            typography.paint_text(
                ctx, badge, lx, ly + 38.0, anchor="center", alpha=p_lbl,
                family="gmarket_bold", size=30, fill=badge_color,
                stroke_width=6, stroke_fill=(10, 14, 22, 248), shadow_offset=(0, 3), shadow_blur=6,
            )
    return (sx, sy)


# Architectural Skyscraper Cluster Presets: (dx, dy, width, height_px, tapered, angled_roof, spire)
SEOUL_CLUSTER_150 = [
    (-34, -8, 17, 138, False, False, False),
    (36, -6, 18, 165, False, True, False),    # Yeouido Parc1 (333m)
    (-18, 6, 16, 118, False, False, False),
    (20, 8, 16, 130, False, False, False),
    (0, 2, 24, 248, True, False, True),       # Lotte World Tower (555m)
]

BUSAN_CLUSTER_150 = [
    (-34, -6, 16, 148, False, False, False),  # Doosan We've the Zenith (301m)
    (-14, 4, 18, 174, False, True, False),    # LCT Tower A (339m)
    (26, 6, 17, 168, False, True, False),     # LCT Tower B (333m)
    (38, -8, 15, 128, False, False, False),   # Haeundae I'Park
    (6, 2, 22, 212, False, False, True),      # LCT Landmark Tower (412m)
]

INCHEON_CLUSTER = [
    (-28, -4, 15, 112, False, False, False),
    (26, -2, 16, 124, False, False, False),
    (-12, 8, 15, 96, False, False, False),
    (4, 2, 21, 168, False, True, True),       # POSCO Tower Songdo (305m)
]

GOYANG_CLUSTER = [
    (-20, -2, 14, 92, False, False, False),
    (18, 2, 15, 102, False, False, False),
    (0, 4, 17, 118, False, False, False),
]

MINI_CLUSTER = [
    (-12, 0, 13, 74, False, False, False),
    (10, 4, 14, 88, False, False, False),
]

# Dramatic 200m+ / 300m+ Reversal Clusters: Busan SURGES with 4 colossal 300m+ gold towers vs Seoul's 2!
BUSAN_CLUSTER_200_WIN = [
    (-40, -8, 18, 205, False, False, True),   # Zenith 301m (#4)
    (-16, 4, 20, 232, False, True, True),     # LCT A 339m (#2)
    (28, 6, 19, 226, False, True, True),      # LCT B 333m (#3)
    (44, -6, 16, 155, False, False, False),
    (6, 2, 24, 272, False, False, True),      # LCT Landmark 412m (#1)
]

SEOUL_CLUSTER_200_LOSE = [
    (-22, 4, 18, 188, False, True, True),     # Parc1 333m (#2)
    (24, 6, 15, 132, False, False, False),
    (0, 2, 22, 242, True, False, True),       # Lotte World Tower 555m (#1)
]


def draw(fr: Frame, s: dict) -> None:
    t = fr.t
    ctx = fr.ctx

    # Dramatic deep twilight architectural grading (darkens slightly more during the 200m reversal climax!)
    twist_grade = E.envelope(t, T_TWIST - 0.15, T_METRO - 0.10, 0.35, 0.45)
    fr.grade_era(vintage=0.0, darken=0.18 + 0.16 * twist_grade, desat=0.08 + 0.12 * twist_grade)

    # ── 1. FLAT MERCATOR PASS: SUBTLE PROVINCE SPOTLIGHTS & RADAR RINGS ──
    # South Korea subtle crisp outline throughout
    sr_kr = fr.screen_rings(fr.wrap_rings(s["kr"].merc_rings))
    fr.glow_stroke(sr_kr, width=2.0, color="#93C5FD", glow_color="#1D4ED8", alpha=0.45, glow=6.0)

    # Opening Hook (0.00 - 6.30s): Seoul, Busan, Incheon pulse subtly
    a_open = E.envelope(t, 0.25, 6.40, 0.25, 0.30)
    if a_open > 0.01:
        _highlight_region(fr, s["seoul"], "#38BDF8", a_open, fill_alpha=0.42)
        _highlight_region(fr, s["busan"], "#FFD44C", a_open, fill_alpha=0.45)
        _highlight_region(fr, s["incheon"], "#2DD4BF", a_open, fill_alpha=0.42)

    # Beat 2 (6.30 - 9.30s): Gwangmyeong & Ulsan
    a_r5 = E.envelope(t, 6.30, 9.30, 0.25, 0.25)
    if a_r5 > 0.01:
        _highlight_region(fr, s["ulsan"], "#38BDF8", a_r5, fill_alpha=0.48)
        fr.ripple_waves(*GWANGMYEONG_LL, t, color="#38BDF8", max_r=95.0, alpha=0.85 * a_r5)
        fr.ripple_waves(*ULSAN_LL, t, color="#FFD44C", max_r=95.0, alpha=0.85 * a_r5)

    # Beat 3 (9.20 - 12.90s): Gyeonggi / Goyang (#4)
    a_gy = E.envelope(t, 9.20, 12.90, 0.25, 0.25)
    if a_gy > 0.01:
        _highlight_region(fr, s["gyeonggi"], "#38BDF8", a_gy, fill_alpha=0.22, border_w=2.4)
        fr.ripple_waves(*GOYANG_LL, t, color="#38BDF8", max_r=120.0, alpha=0.90 * a_gy)

    # Beat 4 (12.85 - 19.30s): Incheon Songdo (#3)
    a_ic = E.envelope(t, 12.85, 19.30, 0.25, 0.25)
    if a_ic > 0.01:
        _highlight_region(fr, s["incheon"], "#2DD4BF", a_ic, fill_alpha=0.46)
        fr.ripple_waves(*INCHEON_LL, t, color="#2DD4BF", max_r=145.0, alpha=0.90 * a_ic)

    # Beat 5a (19.25 - 21.35s): Busan (#2 at 150m+)
    a_bs2 = E.envelope(t, 19.25, 21.35, 0.20, 0.20)
    if a_bs2 > 0.01:
        _highlight_region(fr, s["busan"], "#FFD44C", a_bs2, fill_alpha=0.50)
        fr.ripple_waves(*BUSAN_LL, t, color="#FFD44C", max_r=150.0, alpha=0.92 * a_bs2)

    # Beat 5b (21.25 - 23.60s): Seoul (#1 at 150m+)
    a_sl1 = E.envelope(t, 21.25, 23.60, 0.20, 0.20)
    if a_sl1 > 0.01:
        _highlight_region(fr, s["seoul"], "#38BDF8", a_sl1, fill_alpha=0.52)
        fr.ripple_waves(*SEOUL_LL, t, color="#38BDF8", max_r=155.0, alpha=0.92 * a_sl1)

    # Beat 6 (23.60 - 34.45s): 200m+ & 300m+ Reversal — Seoul vs Busan Clash!
    a_duel = E.envelope(t, 23.60, 34.45, 0.25, 0.30)
    if a_duel > 0.01:
        _highlight_region(fr, s["seoul"], "#38BDF8", a_duel, fill_alpha=0.40)
        _highlight_region(fr, s["busan"], "#FFD44C", a_duel, fill_alpha=0.62, border_w=4.0)
        if t >= T_BUSAN_WIN:
            fr.ripple_waves(*BUSAN_LL, t, color="#FFD44C", max_r=175.0, alpha=0.95 * a_duel)

    # Beat 7 (34.40 - DURATION): Seoul Metro 168 Unified Glow + Busan Finale!
    a_fin = E.envelope(t, 34.40, DURATION + 1.0, 0.35, 0.05)
    if a_fin > 0.01:
        _highlight_region(fr, s["gyeonggi"], "#38BDF8", a_fin, fill_alpha=0.28, border_w=2.5)
        _highlight_region(fr, s["seoul"], "#60A5FA", a_fin, fill_alpha=0.52, border_w=3.2)
        _highlight_region(fr, s["incheon"], "#2DD4BF", a_fin, fill_alpha=0.48, border_w=3.0)
        _highlight_region(fr, s["busan"], "#FFD44C", a_fin, fill_alpha=0.55, border_w=3.4)

    # ── 2. FULL-BLEED 2.5D PERSPECTIVE WARP (0px BLACK MARGINS!) ──
    H_mat = fr.apply_perspective_25d()

    # ── 3. POST-WARP 2.8D ARCHITECTURAL GLASS SKYSCRAPER CLUSTERS! ──
    # A) Opening Nationwide Skyline Eruption (0.35 - 6.35s)
    if 0.35 <= t <= 6.45:
        a_o = E.envelope(t, 0.35, 6.45, 0.15, 0.25)
        _draw_city_skyline(fr, H_mat, *SEOUL_LL, SEOUL_CLUSTER_150, theme="cyan", t=t, t_start=0.45, alpha=a_o, scale=0.78, label="서울", badge="87개" if t >= 4.25 else "", label_side="right", badge_color=(125, 211, 252, 255))
        _draw_city_skyline(fr, H_mat, *INCHEON_LL, INCHEON_CLUSTER, theme="emerald", t=t, t_start=0.65, alpha=a_o, scale=0.70, label="인천", badge="50개" if t >= 4.25 else "", label_side="left", badge_color=(94, 234, 212, 255))
        _draw_city_skyline(fr, H_mat, *BUSAN_LL, BUSAN_CLUSTER_150, theme="gold", t=t, t_start=0.55, alpha=a_o, scale=0.80, label="부산", badge="77개" if t >= 4.25 else "", label_side="bottom")

    # B) Beat 2: Rank 5 (Gwangmyeong 6 & Ulsan 5) (6.35 - 9.25s)
    if 6.35 <= t <= 9.25:
        a_5 = E.envelope(t, 6.35, 9.25, 0.20, 0.25)
        _draw_city_skyline(fr, H_mat, *GWANGMYEONG_LL, MINI_CLUSTER, theme="cyan", t=t, t_start=6.85, alpha=a_5, scale=1.05, label="광명", badge="6개", label_side="top")
        _draw_city_skyline(fr, H_mat, *ULSAN_LL, MINI_CLUSTER, theme="gold", t=t, t_start=7.45, alpha=a_5, scale=1.05, label="울산", badge="5개", label_side="top")

    # C) Beat 3: Rank 4 — Gyeonggi Goyang (14 skyscrapers!) (9.20 - 12.85s)
    if 9.20 <= t <= 12.85:
        a_4 = E.envelope(t, 9.20, 12.85, 0.20, 0.25)
        _draw_city_skyline(fr, H_mat, *GOYANG_LL, GOYANG_CLUSTER, theme="cyan", t=t, t_start=9.65, alpha=a_4, scale=1.45, label="고양시", badge="14개 (전국 4위)", label_side="top")

    # D) Beat 4: Rank 3 — Incheon Songdo (50 skyscrapers > London & Osaka!) (12.85 - 19.25s)
    if 12.85 <= t <= 19.25:
        a_3 = E.envelope(t, 12.85, 19.25, 0.22, 0.25)
        _draw_city_skyline(
            fr, H_mat, *INCHEON_LL, INCHEON_CLUSTER, theme="emerald", t=t, t_start=13.20, alpha=a_3, scale=1.45,
            label="인천 송도", badge="50개 · 포스코타워 305m", label_side="top", badge_color=(94, 234, 212, 255),
        )

    # E) Beat 5a: Rank 2 — Busan Haeundae (77 skyscrapers!) (19.25 - 21.30s)
    if 19.25 <= t <= 21.30:
        a_2 = E.envelope(t, 19.25, 21.30, 0.18, 0.18)
        _draw_city_skyline(
            fr, H_mat, *BUSAN_LL, BUSAN_CLUSTER_150, theme="gold", t=t, t_start=19.55, alpha=a_2, scale=1.40,
            label="부산 해운대", badge="77개 · 엘시티 412m", label_side="top",
        )

    # F) Beat 5b: Rank 1 (150m+) — Seoul (87 skyscrapers!) (21.25 - 23.55s)
    if 21.25 <= t <= 23.55:
        a_1 = E.envelope(t, 21.25, 23.55, 0.18, 0.18)
        _draw_city_skyline(
            fr, H_mat, *SEOUL_LL, SEOUL_CLUSTER_150, theme="cyan", t=t, t_start=21.55, alpha=a_1, scale=1.35,
            label="서울특별시", badge="87개 · 롯데타워 555m", label_side="top", badge_color=(125, 211, 252, 255),
        )

    # G) Beat 6: 🔥 200m+ / 300m+ PLOT TWIST CLASH (Seoul vs Busan!) (23.60 - 34.35s)
    if 23.60 <= t <= 34.35:
        a_d = E.envelope(t, 23.60, 34.35, 0.20, 0.25)
        is_flipped = t >= T_BUSAN_WIN - 0.10
        is_300 = t >= T_300M - 0.10
        meme_dip = 1.0 - E.envelope(t, 31.65, 33.70, 0.14, 0.14)

        # Sweeping Golden 200m Legal-Skyscraper Laser Line! (25.60 - 27.60s)
        if 25.55 <= t <= 27.75:
            lu = E.out_cubic(E.clamp((t - 25.55) / 1.15))
            la_line = E.envelope(t, 25.55, 27.75, 0.15, 0.35)
            ly_scan = 1120.0 - lu * 360.0
            ctx.save()
            ctx.set_source_rgba(1.0, 0.82, 0.24, 0.35 * la_line)
            ctx.set_line_width(12.0)
            ctx.move_to(70.0, ly_scan)
            ctx.line_to(1010.0, ly_scan)
            ctx.stroke()
            ctx.set_source_rgba(1.0, 0.96, 0.78, 0.95 * la_line)
            ctx.set_line_width(3.0)
            ctx.move_to(70.0, ly_scan)
            ctx.line_to(1010.0, ly_scan)
            ctx.stroke()
            typography.paint_text(
                ctx, "▲ 법적 초고층 200m 기준선 ▲", 540.0, ly_scan - 24.0, anchor="center", alpha=la_line,
                family="gmarket_bold", size=26, fill=brand.GOLD_RGBA,
                stroke_width=5, stroke_fill=(10, 14, 22, 245),
            )
            ctx.restore()

        # Seoul & Busan clusters — Busan erupts in molten GOLD and overtakes Seoul!
        sl_badge = "300m+ 2개" if is_300 else ("200m+ 22개 (2위)" if is_flipped else "150m+ 87개")
        bs_badge = "300m+ 4개 (2배!)" if is_300 else ("200m+ 25개 (1위!)" if is_flipped else "150m+ 77개")
        _draw_city_skyline(
            fr, H_mat, *SEOUL_LL,
            SEOUL_CLUSTER_200_LOSE if is_flipped else SEOUL_CLUSTER_150,
            theme="cyan", t=t, t_start=23.90, alpha=a_d * (0.85 if is_flipped else 1.0),
            scale=0.82 if is_flipped else 0.90,
            label="서울" if meme_dip > 0.5 else "", badge=sl_badge if meme_dip > 0.5 else "",
            label_side="top", badge_color=(147, 197, 253, 255),
        )
        _draw_city_skyline(
            fr, H_mat, *BUSAN_LL,
            BUSAN_CLUSTER_200_WIN if is_flipped else BUSAN_CLUSTER_150,
            theme="gold", t=t, t_start=T_BUSAN_WIN - 0.15 if is_flipped else 24.00,
            alpha=a_d, scale=1.08 if is_flipped else 0.90,
            label=("부산 1위" if is_flipped else "부산") if meme_dip > 0.5 else "",
            badge=bs_badge if meme_dip > 0.5 else "",
            label_side="left", badge_color=brand.GOLD_RGBA,
        )

    # H) Beat 7: Finale Panorama — Seoul Metro 168 + Busan 77 (34.40 - DURATION)
    if t >= 34.40:
        a_f = E.envelope(t, 34.40, DURATION + 1.0, 0.30, 0.05)
        _draw_city_skyline(
            fr, H_mat, *SEOUL_LL, SEOUL_CLUSTER_150, theme="cyan", t=t, t_start=34.60, alpha=a_f, scale=0.86,
            label="수도권 합산", badge="168개 (세계 12위)", label_side="top", badge_color=(125, 211, 252, 255),
        )
        _draw_city_skyline(fr, H_mat, *INCHEON_LL, INCHEON_CLUSTER, theme="emerald", t=t, t_start=34.75, alpha=a_f, scale=0.68)
        _draw_city_skyline(fr, H_mat, *GOYANG_LL, GOYANG_CLUSTER, theme="cyan", t=t, t_start=34.85, alpha=a_f, scale=0.58)
        _draw_city_skyline(
            fr, H_mat, *BUSAN_LL, BUSAN_CLUSTER_200_WIN, theme="gold", t=t, t_start=34.70, alpha=a_f, scale=0.84,
            label="부산 해운대", badge="200m+ 전국 1위", label_side="left", badge_color=brand.GOLD_RGBA,
        )

    # ── 4. CLEAN MINIMAL EDITORIAL HEADERS & AUTO-FITTED CARDS (y >= 290px, MAX 1-2 PER SCREEN!) ──
    # Hook Banner (0.00 - 3.85s) — y=340 keeps clear gap below mobile Shorts top bar AND above Seoul spire!
    a_hb = E.envelope(t, 0.0, 3.85, 0.14, 0.25)
    if a_hb > 0.01:
        brand.hook_banner(
            ctx, HOOK_LINES[0], HOOK_LINES[1], kicker=HOOK_KICKER,
            W=W, y=340.0, scale=E.out_back(E.clamp(t / 0.28)), alpha=a_hb, t=t,
        )

    # Section Headers (strictly y=292px, >=275px mobile safe zone!)
    if 4.00 <= t <= 6.25:
        _header(ctx, "국제 기준 150m 이상 순위", "2026년 12월 CVU · CTBUH 공식 통계", E.envelope(t, 4.00, 6.25, 0.20, 0.22))
    elif 6.40 <= t <= 9.15:
        _header(ctx, "5위권 · 광명 & 울산", "광명 6개 · 울산 5개", E.envelope(t, 6.40, 9.15, 0.22, 0.22))
    elif 9.25 <= t <= 12.80:
        _header(ctx, "4위 · 경기도 고양시", "의외의 마천루 도시 · 무려 14개", E.envelope(t, 9.25, 12.80, 0.22, 0.22))
    elif 12.90 <= t <= 19.20:
        _header(ctx, "3위 · 인천광역시 (50개)", "송도 신도시 하나로 세계 40위", E.envelope(t, 12.90, 19.20, 0.22, 0.22))
        infographics.cream_card(
            ctx, 540.0, 1115.0, "인천 50 > 오사카 47 · 런던 43", "단일 도시 초고층 수 글로벌 대도시 추월",
            kicker="송도 스케일 충격", width=660, height=144, show_checkbox=False, accent="#0D9488",
            alpha=E.envelope(t, 15.10, 19.10, 0.22, 0.22),
            scale=E.out_back(E.clamp((t - 15.10) / 0.30)),
        )
    elif 19.30 <= t <= 21.25:
        _header(ctx, "2위 · 부산광역시 (77개)", "마이애미 · 베이징보다 많은 초고층", E.envelope(t, 19.30, 21.25, 0.18, 0.18))
    elif 21.30 <= t <= 23.50:
        _header(ctx, "1위 · 서울특별시 (87개)", "150m 이상 기준 · 세계 23위", E.envelope(t, 21.30, 23.50, 0.18, 0.18))
    elif 23.60 <= t <= 34.30:
        if t < T_300M - 0.10:
            _header(ctx, "반전! 200m 이상은 부산 1위", "한국 법적 초고층 기준 (50층+)", E.envelope(t, 23.60, T_300M - 0.05, 0.20, 0.18))
        else:
            _header(ctx, "300m 이상은 부산이 2배!", "엘시티 3개동 + 제니스 4개 vs 서울 2개", E.envelope(t, T_300M - 0.05, 34.30, 0.18, 0.22))

        # Auto-fitted 200m+ reversal card (dwell 3.50s; cleanly cleared BEFORE Kramer meme so ZERO collision!)
        if 27.30 <= t <= 30.80:
            infographics.cream_card(
                ctx, 540.0, 1115.0, "부산 25개 vs 서울 22개", "200m 이상 법적 초고층은 부산이 전국 1위!",
                kicker="200m+ 순위 대역전", width=660, height=144, show_checkbox=False, accent="#D97706",
                alpha=E.envelope(t, 27.30, 30.80, 0.22, 0.20),
                scale=E.out_back(E.clamp((t - 27.30) / 0.28)),
            )
    elif 34.40 <= t <= 38.40:
        _header(ctx, "수도권 합산 168개 · 세계 12위", "미국 시카고(137개)까지 뛰어넘음!", E.envelope(t, 34.40, 38.40, 0.22, 0.22))

    # Closing Debate CTA Card (38.45 - 42.50s, dwell 4.05s, auto-fitted pills!)
    a_cta = E.envelope(t, 38.45, DURATION + 1.0, 0.26, 0.05)
    if a_cta > 0.01:
        brand.cta_question_card(
            ctx,
            "어느 도시 스카이라인이 더 멋지나요?",
            option_a="서울 555m 롯데타워",
            option_b="부산 해운대 마천루",
            kicker="댓글로 투표!",
            W=W,
            y=1085.0,
            alpha=a_cta,
            t=t,
        )
