"""Ep.10 v2: 한국 초고층 1위 도시가 서울이 아니라고? 대한민국 도시별 마천루 분포 순위 (Real Photorealistic Cutout 2.8D Edition).

Data Source (Verified Dec 2026 CVU/CTBUH The Skyscraper Center):
- >=150m International Skyscrapers: Seoul 87 (#23 world), Busan 77 (#27 world), Incheon 50 (#40 world — beats Osaka 47 & London 43!),
  Goyang 14, Gwangmyeong 6, Ulsan 5, Hwaseong 4. Seoul Metro Area total: 168 (#12 world — beats Chicago 137!).
- PLOT TWIST (>=200m Korean Legal Skyscraper / >=300m Supertall):
  >=200m: Busan 25 (#1 in Korea!) vs Seoul 22 (#2) vs Incheon 8 (#3).
  >=300m: Busan 4 (LCT 412m/339m/333m + Zenith 301m) vs Seoul 2 (Lotte World Tower 555m + Parc1 333m) — 2x gap!

Visual Signature (v2 Real Building Cutout Upgrade):
- Replaces geometric bars with REAL photorealistic transparent cutouts (누끼) of each Korean city's iconic skyscrapers:
  - Seoul: Lotte World Tower (555m) + Yeouido Parc1 & IFC Skyline
  - Busan: Haeundae LCT Trio (412m/339m/333m) + Marine City Doosan We've the Zenith (301m)
  - Incheon: Songdo Central Park & POSCO Tower-Songdo (305m)
  - Ulsan: Taehwa River Iaan Exordium Trio (201m)
  - Gwangmyeong / Goyang: Real Korean 50-story residential/mixed-use skyscraper clusters
- Each real cutout building rises vertically OUT OF THE GROUND plane (clipped at its geographic coordinate pad) with
  dynamic cast ground shadow, expanding launch shockwave ring, subtle luminous edge glow, and aviation spire beacon!
"""
from __future__ import annotations

import math
import os

import cairo
import numpy as np
from PIL import Image, ImageFilter

from engine import brand, ease as E, geo, infographics, timing, typography
from engine.camera import CameraPath, View
from engine.canvas import Frame, _pil_to_cairo, hex2rgb, project_25d

W, H, FPS = 1080, 1920, 30
TILE_PROVIDER = "s2"
ATTRIBUTION = True
MAX_LEVEL = 11

PDIR = os.path.dirname(os.path.abspath(__file__))
BLDG_DIR = os.path.join(PDIR, "assets", "buildings")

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

# Tactile architectural impact SFX synced to every real building ground-rise & 200m reversal
SFX = [
    (0.08, "boom", {"gain": 0.56}),
    (0.42, "earth_slam", {"dur": 0.78, "gain": 0.72}),
    (T_150M, "ding", {"gain": 0.44}),
    (T_RANK5, "whoosh", {"dur": 0.52, "gain": 0.44}),
    (T_RANK5 + 0.45, "pop", {"gain": 0.56}),
    (T_RANK5 + 1.05, "pop", {"gain": 0.56}),
    (T_GOYANG, "whoosh", {"dur": 0.55, "gain": 0.46}),
    (T_GOYANG + 0.85, "earth_slam", {"dur": 0.74, "gain": 0.72}),
    (T_INCHEON - 0.10, "whoosh", {"dur": 0.58, "gain": 0.50}),
    (T_INCHEON + 0.40, "earth_slam", {"dur": 0.82, "gain": 0.80}),
    (T_LONDON + 0.60, "ding", {"gain": 0.50}),
    (T_BUSAN2 - 0.15, "whoosh", {"dur": 0.65, "gain": 0.52}),
    (T_BUSAN2 + 0.30, "earth_slam", {"dur": 0.85, "gain": 0.84}),
    (T_SEOUL1 - 0.15, "whoosh", {"dur": 0.60, "gain": 0.50}),
    (T_SEOUL1 + 0.30, "earth_slam", {"dur": 0.85, "gain": 0.86}),
    (T_TWIST, "dramatic_chord", {"gain": 0.66}),
    (T_200M - 0.10, "riser", {"dur": 0.85, "gain": 0.48}),
    (T_BUSAN_WIN + 0.10, "earth_slam", {"dur": 0.94, "gain": 0.92}),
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

# Dynamic 2.8D Tilted Camera Views (continuous motion, ZERO black borders!)
V_KOR_OPEN = View.fit_points(
    [(125.6, 34.4), (129.8, 38.2), SEOUL_LL, BUSAN_LL, INCHEON_LL],
    W=W, H=H, pad_left=0.10, pad_right=0.14, pad_top=0.35, pad_bottom=0.20, min_width_deg=6.4,
).tilted(23.5, -2.5)

V_RANK5 = View.fit_points(
    [GWANGMYEONG_LL, ULSAN_LL, (126.2, 34.9), (129.7, 37.9)],
    W=W, H=H, pad_left=0.12, pad_right=0.15, pad_top=0.26, pad_bottom=0.30, min_width_deg=5.8,
).tilted(22.0, 1.5)

V_GOYANG = View.at(126.82, 37.64, 2.35, pitch=26.5, bearing=-2.0)
V_INCHEON = View.at(126.66, 37.41, 2.15, pitch=27.5, bearing=2.5)
V_BUSAN = View.at(129.12, 35.17, 2.20, pitch=27.5, bearing=-3.0)
V_SEOUL = View.at(127.00, 37.53, 2.15, pitch=27.5, bearing=2.0)

V_KOR_DUEL = View.fit_points(
    [(125.9, 34.6), (129.6, 38.0), SEOUL_LL, BUSAN_LL],
    W=W, H=H, pad_left=0.11, pad_right=0.15, pad_top=0.27, pad_bottom=0.32, min_width_deg=6.0,
).tilted(21.5, 0.0)

V_METRO_FINALE = View.fit_points(
    [(125.6, 34.4), (129.9, 38.3), SEOUL_LL, BUSAN_LL, INCHEON_LL],
    W=W, H=H, pad_left=0.10, pad_right=0.14, pad_top=0.26, pad_bottom=0.34, min_width_deg=6.5,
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
    .punch(0.42, 0.28, 0.94)
    .shake(0.42, dur=0.32, px=11.0, freq=36.0)
    .punch(T_GOYANG + 0.85, 0.26, 0.95)
    .punch(T_INCHEON + 0.40, 0.28, 0.94)
    .shake(T_INCHEON + 0.40, dur=0.28, px=10.0, freq=36.0)
    .punch(T_BUSAN2 + 0.30, 0.28, 0.94)
    .shake(T_BUSAN2 + 0.30, dur=0.30, px=11.0, freq=36.0)
    .punch(T_SEOUL1 + 0.30, 0.28, 0.94)
    .shake(T_SEOUL1 + 0.30, dur=0.30, px=11.0, freq=36.0)
    .punch(T_BUSAN_WIN + 0.10, 0.34, 0.93)
    .shake(T_BUSAN_WIN + 0.10, dur=0.40, px=14.0, freq=38.0)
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


_BLDG_CACHE: dict[str, tuple[cairo.ImageSurface, cairo.ImageSurface, cairo.ImageSurface]] = {}


def _load_building_assets(filename: str, glow_rgb: tuple[int, int, int] = (255, 224, 110)) -> tuple[cairo.ImageSurface, cairo.ImageSurface, cairo.ImageSurface]:
    """Loads a real skyscraper PNG cutout plus precomputed soft cast-shadow & luminous rim-glow surfaces."""
    key = f"{filename}|{glow_rgb}"
    if key in _BLDG_CACHE:
        return _BLDG_CACHE[key]
    path = os.path.join(BLDG_DIR, filename)
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    pad = 24
    cw, ch = w + pad * 2, h + pad * 2

    # 1) Main crisp cutout surface (padded so glow aligns 1:1)
    main_im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    main_im.paste(im, (pad, pad), im)

    # 2) Luminous architectural silhouette rim glow behind the real building
    alpha_ch = main_im.split()[3]
    glow_alpha = alpha_ch.filter(ImageFilter.GaussianBlur(radius=9))
    glow_im = Image.new("RGBA", (cw, ch), (*glow_rgb, 0))
    glow_im.putalpha(glow_alpha)

    # 3) Dark silhouette shadow for realistic 2.8D ground-plane oblique cast shadow
    sh_alpha = alpha_ch.filter(ImageFilter.GaussianBlur(radius=5))
    sh_im = Image.new("RGBA", (cw, ch), (4, 8, 16, 0))
    sh_im.putalpha(sh_alpha)

    pair = (_pil_to_cairo(main_im), _pil_to_cairo(glow_im), _pil_to_cairo(sh_im))
    _BLDG_CACHE[key] = pair
    return pair


def setup() -> dict:
    # Pre-warm all real skyscraper cutout surfaces once at setup
    for fn, grgb in (
        ("seoul_lotte.png", (120, 210, 255)),
        ("seoul_yeouido.png", (120, 210, 255)),
        ("busan_lct.png", (255, 212, 76)),
        ("busan_zenith.png", (255, 212, 76)),
        ("incheon_songdo.png", (72, 236, 206)),
        ("incheon_posco_solo.png", (72, 236, 206)),
        ("ulsan_exodium.png", (255, 208, 92)),
        ("gwangmyeong.png", (120, 210, 255)),
    ):
        _load_building_assets(fn, grgb)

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


def _draw_launch_pad_and_shockwave(
    ctx: cairo.Context,
    sx: float,
    sy: float,
    t: float,
    t_start: float,
    glow_rgb: tuple[float, float, float],
    pad_r: float = 95.0,
    alpha: float = 1.0,
) -> None:
    """Draws the 2.8D foreshortened glowing ground pad + rising dust shockwave ring beneath an erupting real building."""
    dt = t - t_start
    if dt < 0.0 or alpha <= 0.01:
        return
    p = E.out_cubic(E.clamp(dt / 0.45))

    # 1) Soft luminous 2.8D ground disc anchoring the building solidly onto the map
    ctx.save()
    ctx.translate(sx, sy)
    ctx.scale(1.0, 0.46)
    r_pad = pad_r * (0.45 + 0.55 * p)
    rg = cairo.RadialGradient(0.0, 0.0, 4.0, 0.0, 0.0, r_pad)
    rg.add_color_stop_rgba(0.0, *glow_rgb, 0.72 * alpha * p)
    rg.add_color_stop_rgba(0.55, *glow_rgb, 0.28 * alpha * p)
    rg.add_color_stop_rgba(1.0, *glow_rgb, 0.0)
    ctx.set_source(rg)
    ctx.arc(0.0, 0.0, r_pad, 0.0, math.tau)
    ctx.fill()

    # Crisp thin glowing base ring around the building footprint
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.62 * alpha * p)
    ctx.set_line_width(2.6)
    ctx.arc(0.0, 0.0, r_pad * 0.64, 0.0, math.tau)
    ctx.stroke()

    # 2) Expanding seismic eruption shockwave ring right as the skyscraper shoots out of the ground (0.0 - 1.15s)
    if dt < 1.15:
        u = dt / 1.15
        eu = E.out_cubic(u)
        sh_a = ((1.0 - u) ** 1.45) * alpha
        ctx.set_source_rgba(*glow_rgb, 0.75 * sh_a)
        ctx.set_line_width(max(1.5, 11.0 * (1.0 - eu)))
        ctx.arc(0.0, 0.0, pad_r * 0.45 + pad_r * 1.45 * eu, 0.0, math.tau)
        ctx.stroke()
    ctx.restore()


def _draw_real_building_shadow(
    ctx: cairo.Context,
    bx: float,
    by: float,
    filename: str,
    target_h: float,
    *,
    glow_rgb: tuple[int, int, int] = (120, 210, 255),
    progress: float = 1.0,
    alpha: float = 1.0,
) -> None:
    """Draws ONLY the oblique ground-plane cast shadow so shadows always lie beneath neighboring buildings."""
    p = E.clamp(progress)
    if p <= 0.01 or alpha <= 0.01 or target_h < 10.0:
        return
    rise = E.out_cubic(p)
    overshoot = 1.0 + 0.035 * math.sin(min(1.0, p) * math.pi) * (1.0 - p)
    main_s, _, sh_s = _load_building_assets(filename, glow_rgb)
    sw, sh = float(main_s.get_width()), float(main_s.get_height())
    sc = (target_h / max(1.0, sh - 48.0)) * overshoot
    dw, dh = sw * sc, sh * sc
    pad_sc = 24.0 * sc
    y_emerge = (1.0 - rise) * (target_h * 1.04)

    ctx.save()
    ctx.translate(bx, by + 2.0)
    ctx.transform(cairo.Matrix(1.0, 0.0, 0.72, 0.34, 0.0, 0.0))
    ctx.translate(-dw * 0.5, -dh + pad_sc + y_emerge)
    ctx.scale(sc, sc)
    pat_sh = cairo.SurfacePattern(sh_s)
    pat_sh.set_filter(cairo.FILTER_BILINEAR)
    ctx.set_source(pat_sh)
    ctx.paint_with_alpha(0.44 * alpha * rise)
    ctx.restore()


def _draw_real_building(
    ctx: cairo.Context,
    bx: float,
    by: float,
    filename: str,
    target_h: float,
    *,
    glow_rgb: tuple[int, int, int] = (120, 210, 255),
    progress: float = 1.0,
    t: float = 0.0,
    alpha: float = 1.0,
    glow_strength: float = 0.52,
    beacon: bool = False,
) -> tuple[float, float]:
    """Renders a REAL photorealistic skyscraper cutout rising vertically OUT OF THE GROUND at `(bx, by)`!
    - Clipped strictly at the ground plane (`y <= by + 10`) so the building literally emerges upward out of the map!
    - Returns `(drawn_w, drawn_h)` for label placement.
    """
    p = E.clamp(progress)
    if p <= 0.01 or alpha <= 0.01 or target_h < 10.0:
        return (0.0, 0.0)

    rise = E.out_cubic(p)
    overshoot = 1.0 + 0.035 * math.sin(min(1.0, p) * math.pi) * (1.0 - p)

    main_s, glow_s, _ = _load_building_assets(filename, glow_rgb)
    sw, sh = float(main_s.get_width()), float(main_s.get_height())
    vis_h_src = max(1.0, sh - 48.0)
    sc = (target_h / vis_h_src) * overshoot
    dw, dh = sw * sc, sh * sc
    pad_sc = 24.0 * sc

    y_emerge = (1.0 - rise) * (target_h * 1.04)
    draw_x = bx - dw * 0.5
    draw_y = by - dh + pad_sc + y_emerge

    # Ground-Plane Clipping Box (strictly ABOVE `by + 10` so the rising building emerges cleanly out of the ground!)
    ctx.save()
    ctx.rectangle(0.0, 0.0, W, by + 10.0)
    ctx.clip()

    if glow_strength > 0.01:
        ctx.save()
        ctx.translate(draw_x, draw_y)
        ctx.scale(sc, sc)
        pat_g = cairo.SurfacePattern(glow_s)
        pat_g.set_filter(cairo.FILTER_BILINEAR)
        ctx.set_source(pat_g)
        ctx.paint_with_alpha(glow_strength * alpha)
        ctx.restore()

    ctx.save()
    ctx.translate(draw_x, draw_y)
    ctx.scale(sc, sc)
    pat_m = cairo.SurfacePattern(main_s)
    pat_m.set_filter(cairo.FILTER_BILINEAR)
    ctx.set_source(pat_m)
    ctx.paint_with_alpha(alpha)
    ctx.restore()
    ctx.restore()

    # Align subtle pulsing aviation beacon precisely onto each landmark's actual highest spire!
    vis_w = dw - 2.0 * pad_sc
    if beacon and p > 0.72:
        ba = E.clamp((p - 0.72) / 0.28) * alpha
        tip_dx = 0.0
        if "busan_lct" in filename:
            tip_dx = vis_w * 0.22
        elif "incheon_songdo" in filename:
            tip_dx = vis_w * 0.34
        elif "seoul_lotte" in filename:
            tip_dx = -vis_w * 0.04
        tip_y = by - target_h * overshoot + y_emerge + 6.0
        pulse = 0.68 + 0.32 * math.sin(t * 6.0 + bx * 0.04)
        gr = (glow_rgb[0] / 255.0, glow_rgb[1] / 255.0, glow_rgb[2] / 255.0)
        ctx.save()
        rg = cairo.RadialGradient(bx + tip_dx, tip_y, 1.0, bx + tip_dx, tip_y, 18.0 * pulse)
        rg.add_color_stop_rgba(0.0, 1.0, 1.0, 1.0, 0.96 * ba)
        rg.add_color_stop_rgba(0.42, *gr, 0.58 * ba)
        rg.add_color_stop_rgba(1.0, *gr, 0.0)
        ctx.set_source(rg)
        ctx.arc(bx + tip_dx, tip_y, 18.0 * pulse, 0.0, math.tau)
        ctx.fill()
        ctx.restore()

    return (vis_w, target_h * rise)


def _draw_city_real_skyline(
    fr: Frame,
    H_mat: np.ndarray | None,
    lon: float,
    lat: float,
    buildings: list[tuple[str, float, float, float, float, bool]],
    *,
    glow_rgb: tuple[int, int, int] = (120, 210, 255),
    t: float = 0.0,
    t_start: float = 0.0,
    alpha: float = 1.0,
    pad_r: float = 95.0,
    glow_strength: float = 0.55,
    label: str = "",
    badge: str = "",
    label_side: str = "top",
    badge_color: tuple[int, int, int, int] = brand.GOLD_RGBA,
) -> tuple[float, float]:
    """Draws 1 or more staggered REAL skyscraper cutouts erupting out of geographic `(lon, lat)`.
    `buildings` entries: `(filename, dx, dy, height_px, delay_sec, beacon)` drawn back-to-front!
    """
    if alpha <= 0.01:
        return (540.0, 960.0)
    ctx = fr.ctx
    sx, sy = project_25d(*fr.ll_to_screen(lon, lat), H_mat)
    gr = (glow_rgb[0] / 255.0, glow_rgb[1] / 255.0, glow_rgb[2] / 255.0)

    # 1) Glowing ground launch pad + expanding seismic shockwave
    _draw_launch_pad_and_shockwave(ctx, sx, sy, t, t_start, gr, pad_r=pad_r, alpha=alpha)

    # 2) Pass 1: ALL oblique ground-plane shadows (strictly below every building!)
    for fn, dx, dy, h_px, delay, _ in buildings:
        p_b = E.clamp((t - (t_start + delay)) / 0.62)
        _draw_real_building_shadow(
            ctx, sx + dx, sy + dy, fn, h_px, glow_rgb=glow_rgb, progress=p_b, alpha=alpha
        )

    # 3) Pass 2: Staggered real building cutouts emerging out of the ground!
    max_h = 0.0
    max_w = 0.0
    for fn, dx, dy, h_px, delay, beacon in buildings:
        p_b = E.clamp((t - (t_start + delay)) / 0.62)
        dw, _ = _draw_real_building(
            ctx, sx + dx, sy + dy, fn, h_px,
            glow_rgb=glow_rgb, progress=p_b, t=t, alpha=alpha,
            glow_strength=glow_strength, beacon=beacon,
        )
        max_h = max(max_h, h_px)
        max_w = max(max_w, dw + abs(dx) * 1.4)

    # 4) Crisp auto-positioned city label & count callout
    p_lbl = E.clamp((t - (t_start + 0.18)) / 0.30) * alpha
    if p_lbl > 0.01 and label:
        if label_side == "top":
            lx, ly = sx, sy - max_h - 56.0
        elif label_side == "left":
            lx, ly = sx - max(135.0, max_w * 0.52 + 48.0), sy - max_h * 0.55
        elif label_side == "right":
            lx, ly = sx + max(125.0, max_w * 0.45 + 42.0), sy - max_h * 0.55
        else:
            lx, ly = sx, sy + 46.0
        lx = max(145.0, min(880.0, lx))
        ly = max(415.0, min(1195.0, ly))
        typography.paint_text(
            ctx, label, lx, ly, anchor="center", alpha=p_lbl,
            family="gmarket_bold", size=34, fill=(255, 255, 255, 255),
            stroke_width=6, stroke_fill=(10, 14, 22, 248), shadow_offset=(0, 3), shadow_blur=6,
        )
        if badge:
            typography.paint_text(
                ctx, badge, lx, ly + 38.0, anchor="center", alpha=p_lbl,
                family="gmarket_bold", size=29, fill=badge_color,
                stroke_width=6, stroke_fill=(10, 14, 22, 248), shadow_offset=(0, 3), shadow_blur=6,
            )
    return (sx, sy)


def draw(fr: Frame, s: dict) -> None:
    t = fr.t
    ctx = fr.ctx

    # Dramatic twilight satellite grading so real illuminated skyscrapers pop vibrantly!
    twist_grade = E.envelope(t, T_TWIST - 0.15, T_METRO - 0.10, 0.35, 0.45)
    fr.grade_era(vintage=0.0, darken=0.20 + 0.16 * twist_grade, desat=0.08 + 0.12 * twist_grade)

    # ── 1. FLAT MERCATOR PASS: SUBTLE PROVINCE SPOTLIGHTS ──
    sr_kr = fr.screen_rings(fr.wrap_rings(s["kr"].merc_rings))
    fr.glow_stroke(sr_kr, width=2.0, color="#93C5FD", glow_color="#1D4ED8", alpha=0.45, glow=6.0)

    a_open = E.envelope(t, 0.25, 6.40, 0.25, 0.30)
    if a_open > 0.01:
        _highlight_region(fr, s["seoul"], "#38BDF8", a_open, fill_alpha=0.40)
        _highlight_region(fr, s["busan"], "#FFD44C", a_open, fill_alpha=0.44)
        _highlight_region(fr, s["incheon"], "#2DD4BF", a_open, fill_alpha=0.40)

    a_r5 = E.envelope(t, 6.30, 9.30, 0.25, 0.25)
    if a_r5 > 0.01:
        _highlight_region(fr, s["ulsan"], "#FFD44C", a_r5, fill_alpha=0.48)
        fr.ripple_waves(*GWANGMYEONG_LL, t, color="#38BDF8", max_r=95.0, alpha=0.85 * a_r5)
        fr.ripple_waves(*ULSAN_LL, t, color="#FFD44C", max_r=95.0, alpha=0.85 * a_r5)

    a_gy = E.envelope(t, 9.20, 12.90, 0.25, 0.25)
    if a_gy > 0.01:
        _highlight_region(fr, s["gyeonggi"], "#38BDF8", a_gy, fill_alpha=0.22, border_w=2.4)
        fr.ripple_waves(*GOYANG_LL, t, color="#38BDF8", max_r=120.0, alpha=0.90 * a_gy)

    a_ic = E.envelope(t, 12.85, 19.30, 0.25, 0.25)
    if a_ic > 0.01:
        _highlight_region(fr, s["incheon"], "#2DD4BF", a_ic, fill_alpha=0.44)
        fr.ripple_waves(*INCHEON_LL, t, color="#2DD4BF", max_r=145.0, alpha=0.90 * a_ic)

    a_bs2 = E.envelope(t, 19.25, 21.35, 0.20, 0.20)
    if a_bs2 > 0.01:
        _highlight_region(fr, s["busan"], "#FFD44C", a_bs2, fill_alpha=0.48)
        fr.ripple_waves(*BUSAN_LL, t, color="#FFD44C", max_r=150.0, alpha=0.92 * a_bs2)

    a_sl1 = E.envelope(t, 21.25, 23.60, 0.20, 0.20)
    if a_sl1 > 0.01:
        _highlight_region(fr, s["seoul"], "#38BDF8", a_sl1, fill_alpha=0.50)
        fr.ripple_waves(*SEOUL_LL, t, color="#38BDF8", max_r=155.0, alpha=0.92 * a_sl1)

    a_duel = E.envelope(t, 23.60, 34.45, 0.25, 0.30)
    if a_duel > 0.01:
        _highlight_region(fr, s["seoul"], "#38BDF8", a_duel, fill_alpha=0.38)
        _highlight_region(fr, s["busan"], "#FFD44C", a_duel, fill_alpha=0.60, border_w=4.0)
        if t >= T_BUSAN_WIN:
            fr.ripple_waves(*BUSAN_LL, t, color="#FFD44C", max_r=175.0, alpha=0.95 * a_duel)

    a_fin = E.envelope(t, 34.40, DURATION + 1.0, 0.35, 0.05)
    if a_fin > 0.01:
        _highlight_region(fr, s["gyeonggi"], "#38BDF8", a_fin, fill_alpha=0.26, border_w=2.5)
        _highlight_region(fr, s["seoul"], "#60A5FA", a_fin, fill_alpha=0.50, border_w=3.2)
        _highlight_region(fr, s["incheon"], "#2DD4BF", a_fin, fill_alpha=0.46, border_w=3.0)
        _highlight_region(fr, s["busan"], "#FFD44C", a_fin, fill_alpha=0.54, border_w=3.4)

    # ── 2. FULL-BLEED 2.5D PERSPECTIVE WARP (0px BLACK MARGINS!) ──
    H_mat = fr.apply_perspective_25d()

    # ── 3. POST-WARP REAL PHOTOREALISTIC CUTOUT SKYSCRAPERS RISING OUT OF THE MAP! ──
    # A) Opening Hook: Lotte World Tower (Seoul) + POSCO Tower (Incheon) + Haeundae LCT Trio (Busan) erupt! (0.35 - 6.45s)
    if 0.35 <= t <= 6.45:
        a_o = E.envelope(t, 0.35, 6.45, 0.15, 0.25)
        _draw_city_real_skyline(
            fr, H_mat, *INCHEON_LL,
            [("incheon_posco_solo.png", -12, 2, 165.0, 0.16, True)],
            glow_rgb=(72, 236, 206), t=t, t_start=0.50, alpha=a_o, pad_r=72.0,
            label="인천", badge="50개" if t >= 4.25 else "", label_side="left", badge_color=(94, 234, 212, 255),
        )
        _draw_city_real_skyline(
            fr, H_mat, *SEOUL_LL,
            [("seoul_yeouido.png", 38, 6, 118.0, 0.14, False), ("seoul_lotte.png", 0, 0, 275.0, 0.0, True)],
            glow_rgb=(120, 210, 255), t=t, t_start=0.42, alpha=a_o, pad_r=92.0,
            label="서울", badge="87개" if t >= 4.25 else "", label_side="right", badge_color=(125, 211, 252, 255),
        )
        _draw_city_real_skyline(
            fr, H_mat, *BUSAN_LL,
            [("busan_lct.png", 0, 0, 225.0, 0.08, True)],
            glow_rgb=(255, 212, 76), t=t, t_start=0.48, alpha=a_o, pad_r=102.0,
            label="부산", badge="77개" if t >= 4.25 else "", label_side="left",
        )

    # B) Beat 2: Rank 5 — Gwangmyeong (6) & Ulsan Taehwa River Exodium (5)! (6.35 - 9.25s)
    if 6.35 <= t <= 9.25:
        a_5 = E.envelope(t, 6.35, 9.25, 0.20, 0.25)
        _draw_city_real_skyline(
            fr, H_mat, *GWANGMYEONG_LL,
            [("gwangmyeong.png", 0, 0, 170.0, 0.0, False)],
            glow_rgb=(120, 210, 255), t=t, t_start=6.80, alpha=a_5, pad_r=96.0,
            label="광명", badge="6개", label_side="top", badge_color=(125, 211, 252, 255),
        )
        _draw_city_real_skyline(
            fr, H_mat, *ULSAN_LL,
            [("ulsan_exodium.png", 0, 0, 198.0, 0.0, False)],
            glow_rgb=(255, 208, 92), t=t, t_start=7.35, alpha=a_5, pad_r=92.0,
            label="울산", badge="5개 · 엑소디움", label_side="left",
        )

    # C) Beat 3: Rank 4 — Gyeonggi Goyang (14 skyscrapers!) (9.20 - 12.85s)
    if 9.20 <= t <= 12.85:
        a_4 = E.envelope(t, 9.20, 12.85, 0.20, 0.25)
        _draw_city_real_skyline(
            fr, H_mat, *GOYANG_LL,
            [
                ("gwangmyeong.png", -45, 8, 185.0, 0.0, False),
                ("ulsan_exodium.png", 68, 2, 225.0, 0.14, False),
            ],
            glow_rgb=(120, 210, 255), t=t, t_start=9.55, alpha=a_4, pad_r=135.0,
            label="고양시", badge="14개 (전국 4위)", label_side="top", badge_color=(125, 211, 252, 255),
        )

    # D) Beat 4: Rank 3 — Incheon Songdo (50 skyscrapers > Osaka & London!) (12.85 - 19.25s)
    if 12.85 <= t <= 19.25:
        a_3 = E.envelope(t, 12.85, 19.25, 0.22, 0.25)
        _draw_city_real_skyline(
            fr, H_mat, *INCHEON_LL,
            [("incheon_songdo.png", 0, 8, 255.0, 0.0, True)],
            glow_rgb=(72, 236, 206), t=t, t_start=13.15, alpha=a_3, pad_r=175.0,
            label="인천 송도", badge="50개 · 포스코타워 305m", label_side="top", badge_color=(94, 234, 212, 255),
        )

    # E) Beat 5a: Rank 2 — Busan Haeundae (77 skyscrapers: Marine City Zenith + LCT Trio 412m!) (19.25 - 21.30s)
    if 19.25 <= t <= 21.30:
        a_2 = E.envelope(t, 19.25, 21.30, 0.18, 0.18)
        _draw_city_real_skyline(
            fr, H_mat, *BUSAN_LL,
            [
                ("busan_zenith.png", -110, 12, 245.0, 0.0, False),
                ("busan_lct.png", 80, 4, 340.0, 0.14, True),
            ],
            glow_rgb=(255, 212, 76), t=t, t_start=19.50, alpha=a_2, pad_r=175.0,
            label="부산 해운대", badge="77개 · 엘시티 412m", label_side="top",
        )

    # F) Beat 5b: Rank 1 (150m+) — Seoul (87 skyscrapers: Yeouido Parc1/IFC + Lotte World Tower 555m!) (21.25 - 23.55s)
    if 21.25 <= t <= 23.55:
        a_1 = E.envelope(t, 21.25, 23.55, 0.18, 0.18)
        _draw_city_real_skyline(
            fr, H_mat, *SEOUL_LL,
            [
                ("seoul_yeouido.png", -85, 14, 225.0, 0.0, False),
                ("seoul_lotte.png", 55, 2, 415.0, 0.12, True),
            ],
            glow_rgb=(120, 210, 255), t=t, t_start=21.50, alpha=a_1, pad_r=165.0,
            label="서울특별시", badge="87개 · 롯데타워 555m", label_side="top", badge_color=(125, 211, 252, 255),
        )

    # G) Beat 6: 🔥 200m+ / 300m+ PLOT TWIST CLASH — Real Seoul Lotte vs Real Busan LCT + Zenith Surge! (23.60 - 34.35s)
    if 23.60 <= t <= 34.35:
        a_d = E.envelope(t, 23.60, 34.35, 0.20, 0.25)
        is_flipped = t >= T_BUSAN_WIN - 0.10
        is_300 = t >= T_300M - 0.10
        meme_dip = 1.0 - E.envelope(t, 31.65, 33.70, 0.14, 0.14)

        # Sweeping Golden 200m Legal-Skyscraper Laser Line! (25.55 - 27.75s)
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

        sl_badge = "300m+ 2개" if is_300 else ("200m+ 22개 (2위)" if is_flipped else "150m+ 87개")
        bs_badge = "300m+ 4개 (2배!)" if is_300 else ("200m+ 25개 (1위!)" if is_flipped else "150m+ 77개")

        # Seoul real skyline (Lotte + Yeouido) dims slightly once Busan overtakes at 200m+!
        _draw_city_real_skyline(
            fr, H_mat, *SEOUL_LL,
            [
                ("seoul_yeouido.png", -42, 8, 125.0, 0.0, False),
                ("seoul_lotte.png", 18, 0, 260.0 if is_flipped else 290.0, 0.08, True),
            ],
            glow_rgb=(120, 210, 255), t=t, t_start=23.85,
            alpha=a_d * (0.82 if is_flipped else 1.0), pad_r=105.0, glow_strength=0.45,
            label="서울" if meme_dip > 0.5 else "", badge=sl_badge if meme_dip > 0.5 else "",
            label_side="right", badge_color=(147, 197, 253, 255),
        )

        # Busan real skyline (Marine City Zenith + LCT Trio) SURGES HUGE in blazing golden aura when flipped!
        bs_h_lct = 335.0 if is_flipped else 230.0
        bs_h_zen = 215.0 if is_flipped else 145.0
        _draw_city_real_skyline(
            fr, H_mat, *BUSAN_LL,
            [
                ("busan_zenith.png", -78, 10, bs_h_zen, 0.0, False),
                ("busan_lct.png", 26, 0, bs_h_lct, 0.10, True),
            ],
            glow_rgb=(255, 212, 76), t=t,
            t_start=T_BUSAN_WIN - 0.12 if is_flipped else 23.95,
            alpha=a_d, pad_r=155.0 if is_flipped else 110.0, glow_strength=0.82 if is_flipped else 0.52,
            label=("부산 1위" if is_flipped else "부산") if meme_dip > 0.5 else "",
            badge=bs_badge if meme_dip > 0.5 else "",
            label_side="left", badge_color=brand.GOLD_RGBA,
        )

    # H) Beat 7: Grand Panorama Finale — Real Seoul/Incheon Metro 168 + Real Busan LCT/Zenith! (34.40 - DURATION)
    if t >= 34.40:
        a_f = E.envelope(t, 34.40, DURATION + 1.0, 0.30, 0.05)
        _draw_city_real_skyline(
            fr, H_mat, *INCHEON_LL,
            [("incheon_posco_solo.png", -18, 4, 155.0, 0.15, True)],
            glow_rgb=(72, 236, 206), t=t, t_start=34.65, alpha=a_f, pad_r=70.0,
        )
        _draw_city_real_skyline(
            fr, H_mat, *SEOUL_LL,
            [
                ("seoul_yeouido.png", 44, 10, 128.0, 0.10, False),
                ("seoul_lotte.png", 4, 0, 295.0, 0.0, True),
            ],
            glow_rgb=(120, 210, 255), t=t, t_start=34.55, alpha=a_f, pad_r=105.0,
            label="수도권 합산", badge="168개 (세계 12위)", label_side="right", badge_color=(125, 211, 252, 255),
        )
        _draw_city_real_skyline(
            fr, H_mat, *BUSAN_LL,
            [
                ("busan_zenith.png", -58, 10, 168.0, 0.12, False),
                ("busan_lct.png", 16, 0, 248.0, 0.05, True),
            ],
            glow_rgb=(255, 212, 76), t=t, t_start=34.65, alpha=a_f, pad_r=120.0, glow_strength=0.68,
            label="부산 해운대", badge="200m+ 전국 1위", label_side="left", badge_color=brand.GOLD_RGBA,
        )

    # ── 4. CLEAN MINIMAL EDITORIAL HEADERS & AUTO-FITTED CARDS (y >= 290px, MAX 1-2 PER SCREEN!) ──
    a_hb = E.envelope(t, 0.0, 3.85, 0.14, 0.25)
    if a_hb > 0.01:
        brand.hook_banner(
            ctx, HOOK_LINES[0], HOOK_LINES[1], kicker=HOOK_KICKER,
            W=W, y=340.0, scale=E.out_back(E.clamp(t / 0.28)), alpha=a_hb, t=t,
        )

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
