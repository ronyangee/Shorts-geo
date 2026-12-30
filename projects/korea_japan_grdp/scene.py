"""Korea vs Japan City GRDP Ping-Pong Comparison (2025 KR Provisional vs FY2023 JP Official).

Style: Atlas Shorts Editorial Documentary v2.3 — Full-bleed 2.5D EOX 2024 satellite map,
Korea <-> Japan ping-pong camera flights across the Korea Strait with flag polygon masking,
real architectural landmark photo cutouts with depth-map parallax & 5 rise styles (zero neon glow),
animated 3D editorial GRDP columns, fair conservative FX (100 JPY = 930 KRW), real GIPHY reaction
meme PiP at the mid-video plot twist, boxless Gmarket Sans Bold kinetic subtitles, and 108 BPM
signature BGM with sidechain ducking.
"""
from __future__ import annotations

import math
import os
import cairo
import numpy as np

from engine import brand as BR
from engine import buildings as BLD
from engine import camera as CAM
from engine import canvas as CV
from engine import ease as E
from engine import geo as GEO
from engine import infographics as INFO
from engine import timing as TM
from engine import typography as TY
from engine.camera import CameraPath, View
from engine.timing import Words, snap_to_beat

# ------------------------------------------------------------------ Config
W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
PDIR = HERE
CUTOUTS_DIR = os.path.join(HERE, "assets", "cutouts")

TILE_PROVIDER = "s2"
ATTRIBUTION = True
ATTRIBUTION_EXTRA = "※ 한국 국가데이터처 2025(잠정) · 일본 내각부 2023(최신) · 100엔=930원"
MUSIC = ("signature", -15.5)
SUBTITLE_STYLE = "kinetic"
HOOK_LINES = ("서울 딱 한 곳이", "오사카+교토보다 크다?")
VO = [(TM.find_vo(HERE), 0.0)]

# ------------------------------------------------------------------ Word Timestamps
WDS = Words(os.path.join(HERE, "vo", "words.json"))
SPEECH_END = WDS.last_end
DURATION = round(min(57.5, SPEECH_END + 2.10), 2)


def _at(phrase: str, fallback: float, n: int = 1) -> float:
    try:
        return WDS.at(phrase, n=n)
    except Exception:
        return fallback


# Anchor timings strictly bound to Korean words (never brittle numeric tokens)
T_HOOK_SUM = _at("합친", 2.26)
T_GRDP_INTRO = _at("한일", 3.88)
T_KYOTO = _at("일본", 8.16, n=1)
T_BUSAN = _at("부산", 9.74)
T_INCHEON = _at("인천", 11.12)
T_EACH = _at("각각", 12.34)
T_FUKUOKA = _at("후쿠오카는", 13.96)
T_OSAKA = _at("오사카는", 15.30)
T_SEOUL = _at("하지만", 17.26)
T_SEOUL_SUM = _at("합쳐도", 20.38)
T_SEOUL_GAP = _at("74조", 20.72)
T_TWIST = _at("근데", 22.72)
T_NOT_SEOUL = _at("아닙니다.", 23.72)
T_MEME_AT = T_NOT_SEOUL - 0.35   # ~23.37s punchy reaction PiP on "서울이 아닙니다"
T_MEME_DUR = 1.55                # 1.55s (3.0% of total <= 3.5s & <= 20%)
T_GYEONGGI = _at("반도체가", 24.50)
T_GYEONGGI_NUM = _at("경기도는", 25.08)
T_AICHI = _at("일본", 26.58, n=2)
T_AICHI_RATIO = _at("1.6배나", 28.44)
T_TOKYO = _at("도쿄도", 29.26)
T_METRO = _at("한국", 32.10, n=2)
T_METRO_SUM = _at("합치면", 33.44)
T_METRO_GAP = _at("260조", 35.06)
T_FINAL_TWIST = _at("마지막", 37.64)
T_PERCAPITA = _at("1인당", 39.16)
T_ULSAN = _at("울산이", 40.76)
T_TOKYO_PC = _at("도쿄까지", 44.12)
T_CTA = _at("한국", 45.84, n=3)

# ------------------------------------------------------------------ Subtitles
SUBTITLES = WDS.build_subtitles(max_words=4, max_chars=14)
HIGHLIGHTS = {
    "서울": BR.GOLD_RGBA,
    "오사카와": BR.CRIMSON_RGBA,
    "교토를": BR.CRIMSON_RGBA,
    "합친": BR.GOLD_RGBA,
    "큽니다!": BR.GOLD_RGBA,
    "GRDP,": BR.GOLD_RGBA,
    "GRDP": BR.GOLD_RGBA,
    "지역총생산을": BR.GOLD_RGBA,
    "비교해": BR.GOLD_RGBA,
    "107조": BR.CRIMSON_RGBA,
    "부산": BR.GOLD_RGBA,
    "126조,": BR.GOLD_RGBA,
    "인천": BR.GOLD_RGBA,
    "128조": BR.GOLD_RGBA,
    "각각": BR.GOLD_RGBA,
    "198조,": BR.CRIMSON_RGBA,
    "418조": BR.CRIMSON_RGBA,
    "599조": BR.GOLD_RGBA,
    "74조": BR.GOLD_RGBA,
    "1위는": BR.CRIMSON_RGBA,
    "아닙니다.": BR.CRIMSON_RGBA,
    "경기도는": BR.GOLD_RGBA,
    "701조": BR.GOLD_RGBA,
    "나고야": BR.CRIMSON_RGBA,
    "1.6배나": BR.GOLD_RGBA,
    "도쿄도": BR.CRIMSON_RGBA,
    "1,163조": BR.CRIMSON_RGBA,
    "수도권": BR.GOLD_RGBA,
    "1,429조": BR.GOLD_RGBA,
    "260조": BR.GOLD_RGBA,
    "반전도": BR.GOLD_RGBA,
    "1인당": BR.GOLD_RGBA,
    "울산이": BR.GOLD_RGBA,
    "9,116만": BR.GOLD_RGBA,
    "8,250만": BR.CRIMSON_RGBA,
    "도쿄까지": BR.CRIMSON_RGBA,
    "앞섭니다.": BR.GOLD_RGBA,
    "저출산을": BR.CRIMSON_RGBA,
    "이길": BR.GOLD_RGBA,
}

# ------------------------------------------------------------------ Reaction Meme (Real GIPHY PiP)
MEMES = [
    {
        "src": os.path.join(HERE, "assets", "memes", "shocked_what.mp4"),
        "at": T_MEME_AT,
        "duration": T_MEME_DUR,
        "mode": "pip",
        "y": 555.0,
        "width": 600,
        "height": 380,
        "top_text": "서울이 1위가 아니라고?!",
    },
]

# ------------------------------------------------------------------ Beat-Synced SFX
SFX = [
    (0.00, "boom", {"gain": 0.50}),
    (snap_to_beat(T_HOOK_SUM, 108), "vine_boom", {"gain": 0.44}),
    (snap_to_beat(T_GRDP_INTRO, 108), "paper_flip", {"gain": 0.34}),
    (snap_to_beat(T_KYOTO, 108), "whoosh", {"gain": 0.34}),
    (snap_to_beat(T_KYOTO + 0.6, 108), "pop", {"gain": 0.28}),
    (snap_to_beat(T_BUSAN, 108), "swish", {"gain": 0.34}),
    (snap_to_beat(T_BUSAN + 0.35, 108), "pop", {"gain": 0.34}),
    (snap_to_beat(T_INCHEON, 108), "pop", {"gain": 0.36}),
    (snap_to_beat(T_EACH, 108), "ding", {"gain": 0.34}),
    (snap_to_beat(T_FUKUOKA, 108), "whoosh", {"gain": 0.32}),
    (snap_to_beat(T_OSAKA, 108), "thump", {"gain": 0.38}),
    (snap_to_beat(T_SEOUL, 108), "whoosh", {"gain": 0.36}),
    (snap_to_beat(T_SEOUL + 0.9, 108), "boom", {"gain": 0.46}),
    (snap_to_beat(T_SEOUL_GAP, 108), "vine_boom", {"gain": 0.44}),
    (snap_to_beat(T_TWIST, 108), "riser", {"gain": 0.32}),
    (snap_to_beat(T_MEME_AT, 108), "record_scratch", {"gain": 0.36}),
    (snap_to_beat(T_GYEONGGI_NUM, 108), "boom", {"gain": 0.48}),
    (snap_to_beat(T_AICHI, 108), "swish", {"gain": 0.32}),
    (snap_to_beat(T_AICHI_RATIO, 108), "vine_boom", {"gain": 0.44}),
    (snap_to_beat(T_TOKYO, 108), "whoosh", {"gain": 0.36}),
    (snap_to_beat(T_TOKYO + 0.8, 108), "dramatic_chord", {"gain": 0.34}),
    (snap_to_beat(T_METRO_SUM, 108), "boom", {"gain": 0.50}),
    (snap_to_beat(T_METRO_GAP, 108), "vine_boom", {"gain": 0.46}),
    (snap_to_beat(T_FINAL_TWIST, 108), "paper_flip", {"gain": 0.34}),
    (snap_to_beat(T_ULSAN, 108), "boom", {"gain": 0.48}),
    (snap_to_beat(T_TOKYO_PC, 108), "vine_boom", {"gain": 0.44}),
    (snap_to_beat(T_CTA, 108), "paper_flip", {"gain": 0.30}),
    (snap_to_beat(T_CTA + 1.0, 108), "shimmer", {"gain": 0.24}),
]

# ------------------------------------------------------------------ Frame Checks (Gate 8 Safe Zone)
FRAME_CHECKS = [
    (0.85, [("Seoul", 126.98, 37.56), ("Osaka", 135.50, 34.69)]),
    (round(T_GRDP_INTRO + 0.8, 2), [("Seoul", 126.98, 37.56), ("Osaka", 135.50, 34.69)]),
    (round(T_KYOTO + 0.9, 2), [("Kyoto", 135.76, 35.01)]),
    (round(T_BUSAN + 2.2, 2), [("Busan", 129.08, 35.18), ("Incheon", 126.64, 37.45)]),
    (round(T_OSAKA + 0.9, 2), [("Osaka", 135.50, 34.69)]),
    (round(T_SEOUL + 3.5, 2), [("Seoul", 126.98, 37.56)]),
    (round(T_AICHI + 1.8, 2), [("Gyeonggi", 127.18, 37.34), ("Nagoya", 136.91, 35.18)]),
    (round(T_METRO + 2.8, 2), [("Seoul", 126.98, 37.56), ("Tokyo", 139.77, 35.69)]),
    (round(T_ULSAN + 2.4, 2), [("Ulsan", 129.31, 35.54), ("Tokyo", 139.77, 35.69)]),
    (round(T_CTA + 1.8, 2), [("Seoul", 126.98, 37.56), ("Tokyo", 139.77, 35.69)]),
]

# ------------------------------------------------------------------ Geography & Polygons
SHAPES = {
    "kr": GEO.country("South Korea"),
    "jp": GEO.country("Japan"),
}

CITIES = {
    "seoul": (126.98, 37.56),
    "gyeonggi": (127.18, 37.34),
    "incheon": (126.64, 37.45),
    "busan": (129.08, 35.18),
    "ulsan": (129.31, 35.54),
    "kyoto": (135.76, 35.01),
    "fukuoka": (130.40, 33.59),
    "osaka": (135.50, 34.69),
    "nagoya": (136.91, 35.18),
    "tokyo": (139.77, 35.69),
}

CUTOUT_PATHS = {
    "seoul": os.path.join(CUTOUTS_DIR, "seoul_lotte.png"),
    "gyeonggi": os.path.join(CUTOUTS_DIR, "gyeonggi_gwangmyeong.png"),
    "incheon": os.path.join(CUTOUTS_DIR, "incheon_posco.png"),
    "busan": os.path.join(CUTOUTS_DIR, "busan_lct.png"),
    "ulsan": os.path.join(CUTOUTS_DIR, "ulsan_cityhall.png"),
    "kyoto": os.path.join(CUTOUTS_DIR, "kyoto_tower.png"),
    "fukuoka": os.path.join(CUTOUTS_DIR, "fukuoka_tower.png"),
    "osaka": os.path.join(CUTOUTS_DIR, "osaka_castle.png"),
    "nagoya": os.path.join(CUTOUTS_DIR, "nagoya_spiral.png"),
    "tokyo": os.path.join(CUTOUTS_DIR, "tokyo_skytree.png"),
}

# Palette (Korea Cobalt/Gold vs Japan Crimson/Terracotta — crisp editorial contrast)
KR_BLUE = "#1F64CC"
KR_BLUE_LIGHT = "#3B86F2"
KR_DEEP = "#15448F"
KR_TEAL = "#1C8C9E"
JP_RED = "#C8342E"
JP_RED_LIGHT = "#E6554E"
JP_WARM = "#B85334"
GOLD = "#FFD44C"
INK = BR.INK
CREAM = BR.CREAM
WHITE_255 = (255, 255, 255, 255)
GOLD_255 = (255, 212, 76, 255)
SUB_255 = (230, 236, 248, 255)
OUTLINE_255 = (14, 18, 26, 242)
CX = float(BR.SAFE_CENTER_X)  # Exact portrait horizontal center (540.0)

# ------------------------------------------------------------------ 2.5D Ping-Pong Camera Path
V_WIDE_HOOK = View.fit_points([CITIES["seoul"], CITIES["osaka"], CITIES["kyoto"]], pitch=34.0, bearing=-5.0, min_width_deg=15.0)
V_KYOTO = View.at(135.76, 35.01, 6.2, pitch=38.0, bearing=8.0)
V_KR_BUSAN_INC = View.fit_points([CITIES["busan"], CITIES["incheon"], CITIES["seoul"]], pitch=36.0, bearing=-7.0, min_width_deg=7.8)
V_FUKUOKA = View.at(130.40, 33.59, 6.5, pitch=38.0, bearing=6.0)
V_OSAKA = View.at(135.50, 34.69, 6.4, pitch=38.0, bearing=9.0)
V_SEOUL = View.at(126.98, 37.56, 5.8, pitch=40.0, bearing=-9.0)
V_TWIST = View.at(127.18, 37.38, 6.8, pitch=36.0, bearing=-4.0)
V_GYEONGGI = View.at(127.18, 37.34, 6.4, pitch=38.0, bearing=-7.0)
V_GG_NAGOYA = View.fit_points([CITIES["gyeonggi"], CITIES["nagoya"]], pitch=34.0, bearing=3.0, min_width_deg=16.5)
V_TOKYO = View.at(139.77, 35.69, 6.0, pitch=40.0, bearing=11.0)
V_METRO_TOKYO = View.fit_points([CITIES["seoul"], CITIES["tokyo"]], pitch=33.0, bearing=-4.0, min_width_deg=20.0)
V_ULSAN = View.at(129.31, 35.54, 6.4, pitch=38.0, bearing=-9.0)
V_ULSAN_TOKYO = View.fit_points([CITIES["ulsan"], CITIES["tokyo"]], pitch=34.0, bearing=-2.0, min_width_deg=17.5)
V_FINALE = View.fit_points([CITIES["seoul"], CITIES["busan"], CITIES["tokyo"]], pitch=32.0, bearing=-3.0, min_width_deg=20.5)

CAMERA = (
    CameraPath(V_WIDE_HOOK, breathe_amp=0.010)
    .drift(0.00, T_GRDP_INTRO - 0.10, zoom=1.05, dpitch=2.5, dbearing=1.5)
    .drift(T_GRDP_INTRO - 0.10, T_KYOTO - 0.45, zoom=1.06, dpitch=1.5, dbearing=1.0)
    .whip(T_KYOTO - 0.45, T_KYOTO + 0.15, V_KYOTO)
    .drift(T_KYOTO + 0.15, T_BUSAN - 0.35, zoom=1.05, dbearing=1.8)
    .whip(T_BUSAN - 0.35, T_BUSAN + 0.25, V_KR_BUSAN_INC)
    .drift(T_BUSAN + 0.25, T_FUKUOKA - 0.35, zoom=1.05, dbearing=1.8)
    .whip(T_FUKUOKA - 0.35, T_FUKUOKA + 0.20, V_FUKUOKA)
    .move(T_FUKUOKA + 0.20, T_OSAKA + 0.15, V_OSAKA)
    .drift(T_OSAKA + 0.15, T_SEOUL - 0.35, zoom=1.05, dbearing=1.8)
    .whip(T_SEOUL - 0.35, T_SEOUL + 0.25, V_SEOUL)
    .drift(T_SEOUL + 0.25, T_TWIST - 0.30, zoom=1.05, dbearing=2.0)
    .move(T_TWIST - 0.30, T_TWIST + 0.25, V_TWIST)
    .drift(T_TWIST + 0.25, T_GYEONGGI - 0.20, zoom=1.04)
    .move(T_GYEONGGI - 0.20, T_GYEONGGI + 0.35, V_GYEONGGI)
    .fly(T_AICHI - 0.55, T_AICHI + 0.25, V_GG_NAGOYA)
    .drift(T_AICHI + 0.25, T_TOKYO - 0.35, zoom=1.05, dbearing=1.5)
    .whip(T_TOKYO - 0.35, T_TOKYO + 0.25, V_TOKYO)
    .fly(T_METRO - 0.35, T_METRO + 0.45, V_METRO_TOKYO)
    .drift(T_METRO + 0.45, T_FINAL_TWIST - 0.35, zoom=1.05, dbearing=1.5)
    .whip(T_FINAL_TWIST - 0.35, T_FINAL_TWIST + 0.30, V_ULSAN)
    .fly(T_ULSAN + 0.70, T_ULSAN + 1.65, V_ULSAN_TOKYO)
    .drift(T_ULSAN + 1.65, T_CTA - 0.35, zoom=1.04)
    .fly(T_CTA - 0.35, T_CTA + 0.40, V_FINALE)
    .drift(T_CTA + 0.40, DURATION, zoom=1.04, dbearing=1.5)
    .punch(0.05, dur=0.45, zoom=1.07)
    .punch(T_HOOK_SUM, dur=0.42, zoom=1.08)
    .shake(T_HOOK_SUM, dur=0.32, px=11.0)
    .punch(T_SEOUL + 0.90, dur=0.42, zoom=1.07)
    .shake(T_SEOUL_GAP, dur=0.30, px=11.0)
    .punch(T_GYEONGGI_NUM, dur=0.44, zoom=1.08)
    .shake(T_AICHI_RATIO, dur=0.30, px=11.0)
    .punch(T_METRO_SUM, dur=0.46, zoom=1.08)
    .shake(T_METRO_GAP, dur=0.36, px=13.0)
    .punch(T_ULSAN, dur=0.44, zoom=1.08)
    .shake(T_TOKYO_PC, dur=0.32, px=12.0)
)


def camera(t: float) -> View:
    return CAMERA(t)

# ------------------------------------------------------------------ Helper Drawing Primitives


def _rrect(ctx: cairo.Context, x: float, y: float, w: float, h: float, r: float) -> None:
    r = max(0.0, min(r, w * 0.5, h * 0.5))
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi * 0.5, 0.0)
    ctx.arc(x + w - r, y + h - r, r, 0.0, math.pi * 0.5)
    ctx.arc(x + r, y + h - r, r, math.pi * 0.5, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, math.pi * 1.5)
    ctx.close_path()


def _draw_cutout(
    ctx: cairo.Context,
    key: str,
    bx: float,
    by: float,
    target_h: float,
    progress: float = 1.0,
    style: str = "ground_rise",
    alpha: float = 1.0,
    bearing_deg: float = 0.0,
    max_w: float = 290.0,
) -> tuple[float, float]:
    """Draws a glow-free real architectural cutout using engine/buildings.py depth parallax & 5 styles."""
    p = E.clamp(progress)
    if p <= 0.01 or alpha <= 0.01:
        return (0.0, 0.0)
    path = CUTOUT_PATHS[key]
    rgba = BLD.load_building_rgba(path, max_height=560)
    depth = BLD.compute_depth_map(path, max_height=560)
    ih, iw = rgba.shape[:2]
    scale = min(target_h / max(1.0, float(ih)), max_w / max(1.0, float(iw)))
    draw_w, draw_h = iw * scale, ih * scale

    # Subtle camera-bearing depth parallax (max 10px shift)
    sx = max(-10.0, min(10.0, bearing_deg * 0.45))
    sy = max(-5.0, min(5.0, -abs(bearing_deg) * 0.14))
    warped = BLD.warp_depth_parallax(rgba, depth, sx / max(scale, 0.2), sy / max(scale, 0.2))
    warped = BLD.apply_ground_haze(warped)

    # Matte contact ground shadow (NO neon glow!)
    ctx.save()
    ctx.translate(bx, by + 3.0)
    ctx.scale(max(18.0, draw_w * 0.52), max(5.0, draw_w * 0.08))
    pat = cairo.RadialGradient(0, 0, 0.05, 0, 0, 1.0)
    pat.add_color_stop_rgba(0.0, 0.02, 0.04, 0.08, 0.50 * alpha * min(1.0, p * 1.6))
    pat.add_color_stop_rgba(0.65, 0.02, 0.04, 0.08, 0.20 * alpha * min(1.0, p * 1.6))
    pat.add_color_stop_rgba(1.0, 0.02, 0.04, 0.08, 0.0)
    ctx.set_source(pat)
    ctx.arc(0, 0, 1.0, 0, math.tau)
    ctx.fill()
    ctx.restore()

    ctx.save()
    if style == "ground_rise":
        u = E.out_cubic(p)
        ctx.rectangle(bx - draw_w * 0.75, by - draw_h * 1.25, draw_w * 1.5, draw_h * 1.25 + 2.0)
        ctx.clip()
        surf = BLD._rgba_to_cairo(warped)
        ctx.translate(bx - draw_w * 0.5, by - draw_h * u)
        ctx.scale(scale, scale)
        ctx.set_source_surface(surf, 0, 0)
        ctx.paint_with_alpha(alpha * min(1.0, p * 2.4))

    elif style == "popup_unfold":
        u = E.out_back(p, s=1.12)
        sy_sc = max(0.03, min(1.06, u))
        sx_sc = 1.0 + (1.0 - min(1.0, p)) * 0.07
        surf = BLD._rgba_to_cairo(warped)
        ctx.translate(bx, by)
        ctx.scale(sx_sc, sy_sc)
        ctx.translate(-draw_w * 0.5, -draw_h)
        ctx.scale(scale, scale)
        ctx.set_source_surface(surf, 0, 0)
        ctx.paint_with_alpha(alpha * min(1.0, p * 2.8))

    elif style == "spring_drop":
        u = E.out_cubic(p)
        drop_y = (1.0 - u) * -110.0
        bounce = math.sin(max(0.0, (p - 0.72) / 0.28) * math.pi) * 0.05 if p > 0.72 else 0.0
        surf = BLD._rgba_to_cairo(warped)
        ctx.translate(bx, by + drop_y)
        ctx.scale(1.0 + bounce, 1.0 - bounce)
        ctx.translate(-draw_w * 0.5, -draw_h)
        ctx.scale(scale, scale)
        ctx.set_source_surface(surf, 0, 0)
        ctx.paint_with_alpha(alpha * min(1.0, p * 2.6))

    elif style == "blueprint_reveal":
        bp = BLD.warp_depth_parallax(
            BLD.build_blueprint_rgba(path), depth, sx / max(scale, 0.2), sy / max(scale, 0.2)
        )
        bp_u = E.out_cubic(E.clamp(p / 0.55))
        ph_u = E.out_cubic(E.clamp((p - 0.30) / 0.70))
        if alpha * (1.0 - ph_u * 0.90) > 0.02:
            ctx.save()
            ctx.rectangle(bx - draw_w * 0.75, by - draw_h * bp_u, draw_w * 1.5, draw_h * bp_u + 2.0)
            ctx.clip()
            ctx.translate(bx - draw_w * 0.5, by - draw_h)
            ctx.scale(scale, scale)
            ctx.set_source_surface(BLD._rgba_to_cairo(bp), 0, 0)
            ctx.paint_with_alpha(alpha * (1.0 - ph_u * 0.90))
            ctx.restore()
        if ph_u > 0.02:
            ctx.save()
            ctx.rectangle(bx - draw_w * 0.75, by - draw_h * ph_u, draw_w * 1.5, draw_h * ph_u + 2.0)
            ctx.clip()
            ctx.translate(bx - draw_w * 0.5, by - draw_h)
            ctx.scale(scale, scale)
            ctx.set_source_surface(BLD._rgba_to_cairo(warped), 0, 0)
            ctx.paint_with_alpha(alpha)
            ctx.restore()

    else:  # construction_morph
        bp = BLD.warp_depth_parallax(
            BLD.build_blueprint_rgba(path), depth, sx / max(scale, 0.2), sy / max(scale, 0.2)
        )
        erect_u = E.out_cubic(E.clamp(p / 0.50))
        morph_u = E.in_out_cubic(E.clamp((p - 0.36) / 0.64))
        if morph_u < 0.99:
            ctx.save()
            ctx.rectangle(bx - draw_w * 0.75, by - draw_h * erect_u, draw_w * 1.5, draw_h * erect_u + 2.0)
            ctx.clip()
            ctx.translate(bx - draw_w * 0.5, by - draw_h)
            ctx.scale(scale, scale)
            ctx.set_source_surface(BLD._rgba_to_cairo(bp), 0, 0)
            ctx.paint_with_alpha(alpha * (1.0 - morph_u))
            ctx.restore()
        if morph_u > 0.01:
            ctx.save()
            ctx.rectangle(bx - draw_w * 0.75, by - draw_h * max(erect_u, morph_u), draw_w * 1.5, draw_h + 4.0)
            ctx.clip()
            ctx.translate(bx - draw_w * 0.5, by - draw_h)
            ctx.scale(scale, scale)
            ctx.set_source_surface(BLD._rgba_to_cairo(warped), 0, 0)
            ctx.paint_with_alpha(alpha * morph_u)
            ctx.restore()
    ctx.restore()
    return (draw_w, draw_h)


def _draw_grdp_bar(
    ctx: cairo.Context,
    cx: float,
    base_y: float,
    width: float,
    height: float,
    color_hex: str,
    city_label: str,
    val_label: str,
    progress: float = 1.0,
    alpha: float = 1.0,
    highlight_gold: bool = False,
    dim: float = 1.0,
) -> float:
    """Draws a crisp 3D-beveled editorial GRDP column optically centered on exact cx.

    Returns the animated top Y coordinate of the bar.
    """
    p = E.out_cubic(E.clamp(progress))
    if p <= 0.01 or alpha <= 0.01:
        return base_y
    h = max(8.0, height * p)
    bevel = min(16.0, width * 0.11)
    # Compensate 3D right extrusion so the full [front + bevel] silhouette centers on cx
    x0 = cx - (width + bevel) * 0.5
    y0 = base_y - h
    eff_a = alpha * dim

    # 1) Ground shadow + right 3D bevel face
    ctx.save()
    _rrect(ctx, x0 + 6, y0 + 10, width, h, 10)
    ctx.set_source_rgba(0.02, 0.04, 0.08, 0.42 * eff_a)
    ctx.fill()

    r, g, b = CV.hex2rgb(color_hex)
    ctx.move_to(x0 + width - 3, y0 + 6)
    ctx.line_to(x0 + width + bevel, y0 - bevel * 0.55 + 6)
    ctx.line_to(x0 + width + bevel, base_y - bevel * 0.55)
    ctx.line_to(x0 + width - 3, base_y)
    ctx.close_path()
    ctx.set_source_rgba(r * 0.55, g * 0.55, b * 0.55, 0.96 * eff_a)
    ctx.fill()

    # Top 3D cap face
    ctx.move_to(x0 + 4, y0)
    ctx.line_to(x0 + 4 + bevel, y0 - bevel * 0.55)
    ctx.line_to(x0 + width + bevel, y0 - bevel * 0.55)
    ctx.line_to(x0 + width - 2, y0)
    ctx.close_path()
    if highlight_gold:
        gr, gg, gb = CV.hex2rgb(GOLD)
        ctx.set_source_rgba(gr, gg, gb, 0.98 * eff_a)
    else:
        ctx.set_source_rgba(min(1.0, r * 1.25), min(1.0, g * 1.25), min(1.0, b * 1.25), 0.96 * eff_a)
    ctx.fill()

    # Main front column face
    _rrect(ctx, x0, y0, width, h, 8)
    grad = cairo.LinearGradient(x0, y0, x0, base_y)
    grad.add_color_stop_rgba(0.0, min(1.0, r * 1.18), min(1.0, g * 1.18), min(1.0, b * 1.18), 0.97 * eff_a)
    grad.add_color_stop_rgba(1.0, r * 0.72, g * 0.72, b * 0.72, 0.97 * eff_a)
    ctx.set_source(grad)
    ctx.fill_preserve()

    if highlight_gold:
        ctx.set_source_rgba(*CV.hex2rgb(GOLD), 0.95 * eff_a)
        ctx.set_line_width(3.6)
    else:
        ctx.set_source_rgba(*CV.hex2rgb(INK), 0.90 * eff_a)
        ctx.set_line_width(2.6)
    ctx.stroke()

    # Value label strictly centered on cx above top cap
    val_sz = TY.fit_font_size(val_label, "gmarket_bold", max_width=max(width + 44.0, 175.0), start_size=40, min_size=22)
    val_y = y0 - bevel * 0.55 - 24.0
    val_fill = GOLD_255 if highlight_gold else WHITE_255
    TY.paint_text(
        ctx, val_label, cx, val_y,
        anchor="center", family="gmarket_bold", size=val_sz,
        fill=val_fill, stroke_fill=OUTLINE_255, stroke_width=6, alpha=eff_a,
    )

    # Region label strictly centered on cx below baseline (no sub-label clutter)
    city_sz = TY.fit_font_size(city_label, "gmarket_bold", max_width=max(width + 52.0, 185.0), start_size=31, min_size=20)
    TY.paint_text(
        ctx, city_label, cx, base_y + 34.0,
        anchor="center", family="gmarket_bold", size=city_sz,
        fill=WHITE_255, stroke_fill=OUTLINE_255, stroke_width=5, alpha=eff_a,
    )
    ctx.restore()
    return y0


def _draw_stacked_bar(
    ctx: cairo.Context,
    cx: float,
    base_y: float,
    width: float,
    segments: list[tuple[float, str, str]],  # [(height_px, color_hex, label), ...]
    total_label: str,
    city_label: str,
    alpha: float = 1.0,
    highlight_gold: bool = False,
) -> float:
    """Draws a multi-segment stacked 3D GRDP bar optically centered on exact cx."""
    if alpha <= 0.01:
        return base_y
    bevel = min(16.0, width * 0.11)
    x0 = cx - (width + bevel) * 0.5
    front_cx = x0 + width * 0.5
    cur_y = base_y

    ctx.save()
    total_h = sum(max(0.0, s[0]) for s in segments)
    if total_h <= 2.0:
        ctx.restore()
        return base_y

    # Drop shadow behind entire stack
    _rrect(ctx, x0 + 6, base_y - total_h + 10, width, total_h, 10)
    ctx.set_source_rgba(0.02, 0.04, 0.08, 0.44 * alpha)
    ctx.fill()

    for sh, col_hex, seg_lbl in segments:
        if sh <= 1.5:
            continue
        sy0 = cur_y - sh
        r, g, b = CV.hex2rgb(col_hex)

        # Right 3D face
        ctx.move_to(x0 + width - 2, sy0)
        ctx.line_to(x0 + width + bevel, sy0 - bevel * 0.55)
        ctx.line_to(x0 + width + bevel, cur_y - bevel * 0.55)
        ctx.line_to(x0 + width - 2, cur_y)
        ctx.close_path()
        ctx.set_source_rgba(r * 0.56, g * 0.56, b * 0.56, 0.96 * alpha)
        ctx.fill()

        # Front face
        ctx.rectangle(x0, sy0, width, sh)
        grad = cairo.LinearGradient(x0, sy0, x0, cur_y)
        grad.add_color_stop_rgba(0.0, min(1.0, r * 1.15), min(1.0, g * 1.15), min(1.0, b * 1.15), 0.97 * alpha)
        grad.add_color_stop_rgba(1.0, r * 0.78, g * 0.78, b * 0.78, 0.97 * alpha)
        ctx.set_source(grad)
        ctx.fill_preserve()
        ctx.set_source_rgba(*CV.hex2rgb(INK), 0.85 * alpha)
        ctx.set_line_width(2.2)
        ctx.stroke()

        # Segment text centered on the front face
        if sh >= 38.0 and seg_lbl:
            s_sz = TY.fit_font_size(seg_lbl, "gmarket_bold", max_width=width - 14.0, start_size=22, min_size=14)
            TY.paint_text(
                ctx, seg_lbl, front_cx, sy0 + sh * 0.5,
                anchor="center", family="gmarket_bold", size=s_sz,
                fill=WHITE_255, stroke_fill=OUTLINE_255, stroke_width=3, alpha=alpha,
            )
        cur_y = sy0

    # Top 3D cap on final top segment
    top_col = GOLD if highlight_gold else segments[-1][1]
    tr, tg, tb = CV.hex2rgb(top_col)
    ctx.move_to(x0, cur_y)
    ctx.line_to(x0 + bevel, cur_y - bevel * 0.55)
    ctx.line_to(x0 + width + bevel, cur_y - bevel * 0.55)
    ctx.line_to(x0 + width, cur_y)
    ctx.close_path()
    ctx.set_source_rgba(min(1.0, tr * 1.15), min(1.0, tg * 1.15), min(1.0, tb * 1.15), 0.98 * alpha)
    ctx.fill()

    if highlight_gold:
        ctx.rectangle(x0, cur_y, width, total_h)
        ctx.set_source_rgba(*CV.hex2rgb(GOLD), 0.92 * alpha)
        ctx.set_line_width(3.4)
        ctx.stroke()

    # Total label strictly centered on cx above stack
    val_sz = TY.fit_font_size(total_label, "gmarket_bold", max_width=max(width + 44.0, 185.0), start_size=40, min_size=22)
    val_fill = GOLD_255 if highlight_gold else WHITE_255
    TY.paint_text(
        ctx, total_label, cx, cur_y - bevel * 0.55 - 24.0,
        anchor="center", family="gmarket_bold", size=val_sz,
        fill=val_fill, stroke_fill=OUTLINE_255, stroke_width=6, alpha=alpha,
    )

    # Bottom city label strictly centered on cx (no sub-label clutter)
    city_sz = TY.fit_font_size(city_label, "gmarket_bold", max_width=max(width + 52.0, 185.0), start_size=31, min_size=20)
    TY.paint_text(
        ctx, city_label, cx, base_y + 34.0,
        anchor="center", family="gmarket_bold", size=city_sz,
        fill=WHITE_255, stroke_fill=OUTLINE_255, stroke_width=5, alpha=alpha,
    )
    ctx.restore()
    return cur_y


def _draw_baseline(ctx: cairo.Context, y: float, half_w: float = 370.0, alpha: float = 1.0) -> None:
    """Draws a crisp horizontal chart baseline strictly symmetric around CX = 540.0."""
    if alpha <= 0.01:
        return
    ctx.save()
    ctx.move_to(CX - half_w, y)
    ctx.line_to(CX + half_w, y)
    ctx.set_source_rgba(0.95, 0.96, 0.98, 0.55 * alpha)
    ctx.set_line_width(3.0)
    ctx.stroke()
    ctx.restore()


def _draw_ref_line(
    ctx: cairo.Context,
    x_left: float,
    x_right: float,
    y_ref: float,
    alpha: float = 1.0,
) -> None:
    """Draws a minimal horizontal dashed gold comparison line (zero text/pill clutter)."""
    if alpha <= 0.01:
        return
    ctx.save()
    ctx.set_dash([10.0, 8.0])
    ctx.move_to(x_left, y_ref)
    ctx.line_to(x_right, y_ref)
    ctx.set_source_rgba(*CV.hex2rgb(GOLD), 0.90 * alpha)
    ctx.set_line_width(2.8)
    ctx.stroke()
    ctx.set_dash([])
    ctx.restore()


def _draw_stage_scrim(ctx: cairo.Context, y_top: float = 690.0, y_bot: float = 1300.0, alpha: float = 1.0) -> None:
    """Soft editorial slate scrim behind comparison charts for crisp figure-ground contrast."""
    if alpha <= 0.01:
        return
    ctx.save()
    grad = cairo.LinearGradient(0, y_top, 0, y_bot)
    grad.add_color_stop_rgba(0.0, 0.05, 0.07, 0.12, 0.0)
    grad.add_color_stop_rgba(0.22, 0.05, 0.07, 0.12, 0.44 * alpha)
    grad.add_color_stop_rgba(0.82, 0.05, 0.07, 0.12, 0.56 * alpha)
    grad.add_color_stop_rgba(1.0, 0.05, 0.07, 0.12, 0.0)
    ctx.set_source(grad)
    ctx.rectangle(0, y_top, W, y_bot - y_top)
    ctx.fill()
    ctx.restore()


def _draw_city_beacon(fr: CV.Frame, lon: float, lat: float, label: str, color_hex: str, alpha: float = 1.0) -> None:
    if alpha <= 0.01:
        return
    px, py = fr.ll_to_screen(lon, lat)
    if not (50 <= px <= W - 60 and 275 <= py <= 710):
        return
    c = fr.ctx
    r, g, b = CV.hex2rgb(color_hex)
    pulse = 0.5 + 0.5 * math.sin(fr.t * 5.2)
    c.save()
    c.arc(px, py, 12.0 + 12.0 * pulse, 0, math.tau)
    c.set_source_rgba(r, g, b, (0.45 - 0.30 * pulse) * alpha)
    c.set_line_width(3.0)
    c.stroke()
    c.arc(px, py, 8.5, 0, math.tau)
    c.set_source_rgba(r, g, b, 0.96 * alpha)
    c.fill_preserve()
    c.set_source_rgba(1, 1, 1, 0.95 * alpha)
    c.set_line_width(2.5)
    c.stroke()
    TY.paint_text(
        c, label, px, py - 24.0, anchor="center", family="gmarket_bold", size=24,
        fill=WHITE_255, stroke_fill=OUTLINE_255, stroke_width=5, alpha=alpha,
    )
    c.restore()


def _win(t: float, t0: float, t1: float, fade_in: float = 0.28, fade_out: float = 0.28) -> float:
    a_in = E.prog(t, t0, t0 + fade_in)
    a_out = 1.0 - E.prog(t, t1 - fade_out, t1)
    return E.clamp(min(a_in, a_out))


# ------------------------------------------------------------------ Main Frame Drawer


def draw(fr: CV.Frame, state=None) -> None:
    t = fr.t
    c = fr.ctx
    view = fr.view

    shake_x, shake_y = 0.0, 0.0
    for st, sdur, samp in (
        (T_HOOK_SUM, 0.34, 7.0),
        (T_SEOUL_GAP, 0.32, 7.0),
        (T_AICHI_RATIO, 0.32, 7.0),
        (T_METRO_GAP, 0.38, 9.0),
        (T_TOKYO_PC, 0.34, 8.0),
    ):
        if st <= t <= st + sdur:
            sx, sy = E.shake_offset(t, st, sdur, amp=samp)
            shake_x += sx
            shake_y += sy

    # 2) Subtle editorial slate grade on top of satellite basemap
    fr.grade_era(vintage=0.0, darken=0.20, desat=0.08)

    # 3) Country flag polygon highlights (active country pops brighter!)
    kr_focus = 0.68
    jp_focus = 0.68
    if T_KYOTO <= t < T_BUSAN:
        kr_focus, jp_focus = 0.22, 0.88
    elif T_BUSAN <= t < T_FUKUOKA:
        kr_focus, jp_focus = 0.90, 0.28
    elif T_FUKUOKA <= t < T_SEOUL:
        kr_focus, jp_focus = 0.22, 0.88
    elif T_SEOUL <= t < T_AICHI:
        kr_focus, jp_focus = 0.92, 0.28
    elif T_TOKYO <= t < T_METRO:
        kr_focus, jp_focus = 0.24, 0.90
    elif T_METRO <= t < T_FINAL_TWIST:
        kr_focus, jp_focus = 0.92, 0.58

    for iso, alpha_f, stroke_col in (
        ("kr", kr_focus, KR_BLUE_LIGHT),
        ("jp", jp_focus, JP_RED_LIGHT),
    ):
        rings = fr.screen_rings(SHAPES[iso].merc_rings)
        if rings:
            fr.fill_flag(rings, iso, alpha=0.45 * alpha_f)
            fr.stroke(rings, width=3.2, color=stroke_col, alpha=0.84 * alpha_f)

    # Ping-pong flight arcs across Korea Strait on round transitions
    for (at0, at1, c_from, c_to, col) in (
        (0.25, 3.60, "osaka", "seoul", GOLD),
        (5.95, 7.60, "kyoto", "busan", KR_BLUE_LIGHT),
        (10.70, 12.20, "busan", "fukuoka", JP_RED_LIGHT),
        (15.05, 16.90, "osaka", "seoul", GOLD),
        (27.30, 30.80, "gyeonggi", "nagoya", GOLD),
        (34.10, 39.20, "tokyo", "seoul", GOLD),
        (44.20, 48.90, "ulsan", "tokyo", GOLD),
    ):
        a_arc = _win(t, at0, at1, fade_in=0.25, fade_out=0.35)
        if a_arc > 0.02:
            p_arc = E.out_cubic(E.prog(t, at0, min(at1 - 0.2, at0 + 0.85)))
            fr.arc(CITIES[c_from], CITIES[c_to], progress=p_arc, color=col, width=5.0, alpha=0.90 * a_arc)

    # Active city pins on map (skip during Shot 1 hook banner to keep frame uncluttered)
    if T_KYOTO - 0.2 <= t < T_BUSAN:
        _draw_city_beacon(fr, *CITIES["kyoto"], "교토", JP_RED_LIGHT, _win(t, T_KYOTO - 0.2, T_BUSAN))
    elif T_BUSAN <= t < T_FUKUOKA:
        _draw_city_beacon(fr, *CITIES["busan"], "부산", KR_BLUE_LIGHT, _win(t, T_BUSAN, T_FUKUOKA))
        _draw_city_beacon(fr, *CITIES["incheon"], "인천", KR_BLUE_LIGHT, _win(t, T_INCHEON - 0.2, T_FUKUOKA))
    elif T_FUKUOKA <= t < T_SEOUL:
        _draw_city_beacon(fr, *CITIES["fukuoka"], "후쿠오카", JP_RED_LIGHT, _win(t, T_FUKUOKA, T_SEOUL))
        _draw_city_beacon(fr, *CITIES["osaka"], "오사카", JP_RED_LIGHT, _win(t, T_OSAKA - 0.2, T_SEOUL))
    elif T_SEOUL <= t < T_TWIST:
        _draw_city_beacon(fr, *CITIES["seoul"], "서울", GOLD, _win(t, T_SEOUL, T_TWIST))
    elif T_GYEONGGI <= t < T_TOKYO:
        _draw_city_beacon(fr, *CITIES["gyeonggi"], "경기도", GOLD, _win(t, T_GYEONGGI, T_TOKYO))
        _draw_city_beacon(fr, *CITIES["nagoya"], "나고야(아이치)", JP_RED_LIGHT, _win(t, T_AICHI - 0.2, T_TOKYO))
    elif T_TOKYO <= t < T_FINAL_TWIST:
        _draw_city_beacon(fr, *CITIES["tokyo"], "도쿄도", JP_RED_LIGHT, _win(t, T_TOKYO, T_FINAL_TWIST))
        _draw_city_beacon(fr, *CITIES["seoul"], "수도권", GOLD, _win(t, T_METRO - 0.2, T_FINAL_TWIST))
    elif T_FINAL_TWIST <= t < T_CTA:
        _draw_city_beacon(fr, *CITIES["ulsan"], "울산", GOLD, _win(t, T_ULSAN - 0.3, T_CTA))
        _draw_city_beacon(fr, *CITIES["tokyo"], "도쿄", JP_RED_LIGHT, _win(t, T_PERCAPITA, T_CTA))

    # 4) Apply 2.5D perspective warp to map terrain + vignette
    fr.apply_perspective_25d()
    fr.vignette(strength=0.46)

    # Apply subtle micro-shake to foreground UI layer
    c.save()
    c.translate(shake_x, shake_y)

    BASE_Y = 1205.0
    bearing = view.bearing

    # ==================================================================
    # SHOT 1 (0.00s - T_GRDP_INTRO): OPENING 3-WAY HOOK (Seoul 599 vs Osaka+Kyoto 525)
    # ==================================================================
    a1 = _win(t, 0.00, T_GRDP_INTRO - 0.05, fade_in=0.05, fade_out=0.22)
    if a1 > 0.01:
        _draw_stage_scrim(c, 710.0, 1300.0, a1)
        _draw_baseline(c, BASE_Y, half_w=380.0, alpha=a1)

        # Hook Banner (center x=540, y=425 -> top 287px >= SAFE_TOP 275px)
        hb_a = _win(t, 0.00, T_GRDP_INTRO - 0.15, fade_in=0.08, fade_out=0.22)
        if hb_a > 0.01:
            hb_sc = 0.88 + 0.12 * E.out_back(E.prog(t, 0.00, 0.28), s=1.15)
            BR.hook_banner(
                c, HOOK_LINES[0], HOOK_LINES[1],
                kicker="서울 599조 vs 오사카+교토 525조",
                W=W, y=425.0, scale=hb_sc, alpha=hb_a,
            )

        # Left stack: Osaka (418) + Kyoto (107) = 525조
        p_osa = E.out_cubic(E.prog(t, 0.12, 0.72))
        p_kyo = E.out_cubic(E.prog(t, 0.55, 1.15))
        scale_h = 370.0 / 600.0
        y_jp_top = _draw_stacked_bar(
            c, 395.0, BASE_Y, 172.0,
            segments=[
                (418.0 * scale_h * p_osa, JP_RED, "오사카 418"),
                (107.0 * scale_h * p_kyo, JP_WARM, "교토 107"),
            ],
            total_label="합계 525조",
            city_label="오사카 + 교토",
            alpha=a1,
        )
        _draw_cutout(c, "osaka", 232.0, BASE_Y, 195.0, E.prog(t, 0.15, 0.80), "ground_rise", a1, bearing, max_w=140.0)

        # Right hero: Seoul alone (599조) + Lotte World Tower
        p_seo = E.prog(t, 0.22, 0.92)
        _draw_grdp_bar(
            c, 685.0, BASE_Y, 172.0, 599.0 * scale_h, KR_BLUE,
            city_label="서울", val_label="599조 원",
            progress=p_seo, alpha=a1, highlight_gold=True,
        )
        _draw_cutout(c, "seoul", 848.0, BASE_Y, 370.0, E.prog(t, 0.18, 0.85), "ground_rise", a1, bearing, max_w=140.0)

        # Minimal dashed comparison line on "합친"
        a_gap1 = E.prog(t, T_HOOK_SUM - 0.10, T_HOOK_SUM + 0.22) * a1
        if a_gap1 > 0.02:
            _draw_ref_line(c, 309.0, 771.0, y_jp_top, a_gap1)

    # ==================================================================
    # SHOT 1.5 (T_GRDP_INTRO - T_KYOTO): CLEAN "GRDP 비교" INTRO TITLE
    # ==================================================================
    a_grdp = _win(t, T_GRDP_INTRO - 0.08, T_KYOTO - 0.05, fade_in=0.20, fade_out=0.22)
    if a_grdp > 0.01:
        _draw_stage_scrim(c, 580.0, 990.0, a_grdp * 0.78)
        sc_g = 0.88 + 0.12 * E.out_back(E.prog(t, T_GRDP_INTRO - 0.05, T_GRDP_INTRO + 0.30), s=1.15)
        c.save()
        c.translate(CX, 760.0)
        c.scale(sc_g, sc_g)
        c.translate(-CX, -760.0)
        TY.paint_text(
            c, "한·일 도시 GRDP", CX, 725.0,
            anchor="center", family="gmarket_bold", size=86,
            fill=GOLD_255, stroke_fill=OUTLINE_255, stroke_width=9, alpha=a_grdp,
        )
        TY.paint_text(
            c, "지역총생산 비교", CX, 818.0,
            anchor="center", family="gmarket_bold", size=52,
            fill=WHITE_255, stroke_fill=OUTLINE_255, stroke_width=7, alpha=a_grdp,
        )
        ul_w = 340.0 * E.out_cubic(E.prog(t, T_GRDP_INTRO + 0.05, T_GRDP_INTRO + 0.45))
        if ul_w > 2.0:
            _rrect(c, CX - ul_w * 0.5, 868.0, ul_w, 7.0, 3.5)
            c.set_source_rgba(*CV.hex2rgb(GOLD), 0.96 * a_grdp)
            c.fill()
        c.restore()

    # ==================================================================
    # SHOT 2 (T_KYOTO - T_BUSAN): ROUND 1 JP — KYOTO (107조)
    # ==================================================================
    a2 = _win(t, T_KYOTO - 0.15, T_BUSAN + 0.15, fade_in=0.22, fade_out=0.20)
    if a2 > 0.01:
        _draw_stage_scrim(c, 680.0, 1300.0, a2)
        _draw_baseline(c, BASE_Y, half_w=300.0, alpha=a2)

        _draw_grdp_bar(
            c, 430.0, BASE_Y, 180.0, 260.0, JP_RED,
            city_label="교토", val_label="약 107조 원",
            progress=E.prog(t, T_KYOTO, T_KYOTO + 0.72), alpha=a2,
        )
        _draw_cutout(
            c, "kyoto", 650.0, BASE_Y, 430.0,
            E.prog(t, T_KYOTO + 0.05, T_KYOTO + 0.75), "popup_unfold", a2, bearing, max_w=190.0,
        )

    # ==================================================================
    # SHOT 3 (6.08s - 10.95s): ROUND 1 KR — BUSAN 126조 & INCHEON 128조 > KYOTO
    # ==================================================================
    a3 = _win(t, T_BUSAN - 0.12, T_FUKUOKA - 0.05, fade_in=0.20, fade_out=0.22)
    if a3 > 0.01:
        _draw_stage_scrim(c, 660.0, 1300.0, a3)
        _draw_baseline(c, BASE_Y, half_w=370.0, alpha=a3)

        sc3 = 380.0 / 135.0
        # Kyoto reference bar left (290)
        y_kref = _draw_grdp_bar(
            c, 290.0, BASE_Y, 152.0, 107.0 * sc3, JP_RED,
            city_label="교토", val_label="107조",
            progress=1.0, alpha=a3, dim=0.72,
        )
        _draw_cutout(
            c, "kyoto", 290.0, BASE_Y - 107.0 * sc3 - 76.0, 190.0,
            1.0, "ground_rise", a3 * 0.85, bearing, max_w=115.0,
        )

        # Symmetric dashed Kyoto threshold line across all 3 bars
        _draw_ref_line(c, 210.0, 870.0, y_kref, a3)

        # Busan (126조) dead-center (540)
        _draw_grdp_bar(
            c, 540.0, BASE_Y, 152.0, 126.0 * sc3, KR_BLUE,
            city_label="부산", val_label="126조 원",
            progress=E.prog(t, T_BUSAN, T_BUSAN + 0.65), alpha=a3, highlight_gold=True,
        )
        _draw_cutout(
            c, "busan", 540.0, BASE_Y - 126.0 * sc3 - 76.0, 185.0,
            E.prog(t, T_BUSAN + 0.10, T_BUSAN + 0.72), "ground_rise", a3, bearing, max_w=160.0,
        )

        # Incheon (128조) right (790)
        _draw_grdp_bar(
            c, 790.0, BASE_Y, 152.0, 128.0 * sc3, KR_BLUE_LIGHT,
            city_label="인천", val_label="128조 원",
            progress=E.prog(t, T_INCHEON - 0.10, T_INCHEON + 0.58), alpha=a3, highlight_gold=True,
        )
        _draw_cutout(
            c, "incheon", 790.0, BASE_Y - 128.0 * sc3 - 76.0, 200.0,
            E.prog(t, T_INCHEON, T_INCHEON + 0.65), "popup_unfold", a3, bearing, max_w=125.0,
        )

    # ==================================================================
    # SHOT 4 (10.95s - 15.15s): ROUND 2 JP — FUKUOKA 198조 & OSAKA 418조
    # ==================================================================
    a4 = _win(t, T_FUKUOKA - 0.12, T_SEOUL - 0.05, fade_in=0.20, fade_out=0.22)
    if a4 > 0.01:
        _draw_stage_scrim(c, 660.0, 1300.0, a4)
        _draw_baseline(c, BASE_Y, half_w=380.0, alpha=a4)

        sc4 = 420.0 / 450.0
        _draw_grdp_bar(
            c, 395.0, BASE_Y, 172.0, 198.0 * sc4, JP_WARM,
            city_label="후쿠오카", val_label="198조 원",
            progress=E.prog(t, T_FUKUOKA, T_FUKUOKA + 0.65), alpha=a4,
        )
        _draw_cutout(
            c, "fukuoka", 232.0, BASE_Y, 305.0,
            E.prog(t, T_FUKUOKA + 0.08, T_FUKUOKA + 0.72), "ground_rise", a4, bearing, max_w=120.0,
        )

        _draw_grdp_bar(
            c, 685.0, BASE_Y, 172.0, 418.0 * sc4, JP_RED,
            city_label="오사카", val_label="418조 원",
            progress=E.prog(t, T_OSAKA - 0.10, T_OSAKA + 0.65), alpha=a4,
        )
        _draw_cutout(
            c, "osaka", 848.0, BASE_Y, 225.0,
            E.prog(t, T_OSAKA, T_OSAKA + 0.72), "blueprint_reveal", a4, bearing, max_w=140.0,
        )

    # ==================================================================
    # SHOT 5 (15.15s - 22.05s): ROUND 2 KR — SEOUL 599조 > OSAKA+KYOTO
    # ==================================================================
    a5 = _win(t, T_SEOUL - 0.12, T_TWIST + 0.05, fade_in=0.20, fade_out=0.22)
    if a5 > 0.01:
        _draw_stage_scrim(c, 610.0, 1300.0, a5)
        _draw_baseline(c, BASE_Y, half_w=380.0, alpha=a5)

        sc5 = 460.0 / 610.0
        p_kyoto_add = E.out_cubic(E.prog(t, T_SEOUL_SUM - 0.55, T_SEOUL_SUM + 0.15))
        tot_lbl = "합계 525조" if p_kyoto_add > 0.5 else "418조 원"
        city_lbl = "오사카 + 교토" if p_kyoto_add > 0.5 else "오사카"
        y_ok_top = _draw_stacked_bar(
            c, 395.0, BASE_Y, 172.0,
            segments=[
                (418.0 * sc5, JP_RED, "오사카 418"),
                (107.0 * sc5 * p_kyoto_add, JP_WARM, "교토 107" if p_kyoto_add > 0.35 else ""),
            ],
            total_label=tot_lbl, city_label=city_lbl,
            alpha=a5,
        )
        _draw_cutout(c, "osaka", 232.0, BASE_Y, 205.0, 1.0, "ground_rise", a5 * 0.92, bearing, max_w=140.0)

        _draw_grdp_bar(
            c, 685.0, BASE_Y, 172.0, 599.0 * sc5, KR_BLUE,
            city_label="서울", val_label="599조 원",
            progress=E.prog(t, T_SEOUL + 0.15, T_SEOUL + 0.90), alpha=a5, highlight_gold=True,
        )
        _draw_cutout(
            c, "seoul", 848.0, BASE_Y, 450.0,
            E.prog(t, T_SEOUL + 0.10, T_SEOUL + 0.85), "ground_rise", a5, bearing, max_w=140.0,
        )

        a_gap5 = E.prog(t, T_SEOUL_GAP - 0.15, T_SEOUL_GAP + 0.22) * a5
        if a_gap5 > 0.02:
            _draw_ref_line(c, 309.0, 771.0, y_ok_top, a_gap5)

    # ==================================================================
    # SHOT 6 (22.05s - 24.75s): MID-VIDEO PLOT TWIST + CHRIS PRATT MEME
    # ==================================================================
    a6 = _win(t, T_TWIST - 0.10, T_GYEONGGI + 0.12, fade_in=0.18, fade_out=0.22)
    if a6 > 0.01:
        c.save()
        c.set_source_rgba(0.03, 0.05, 0.10, 0.42 * a6)
        c.rectangle(0, 0, W, H)
        c.fill()
        c.restore()

        _draw_baseline(c, BASE_Y, half_w=350.0, alpha=a6)

        _draw_grdp_bar(
            c, 365.0, BASE_Y, 175.0, 295.0, KR_BLUE,
            city_label="서울 (2위)", val_label="599조 원",
            progress=1.0, alpha=a6, dim=0.58,
        )
        stamp_p = E.prog(t, T_NOT_SEOUL - 0.50, T_NOT_SEOUL - 0.18)
        if stamp_p > 0.01:
            INFO.editorial_stamp(c, 365.0, 1050.0, text="1위 아님", progress=stamp_p, color=BR.CRIMSON, angle_deg=-12.0)

        _draw_grdp_bar(
            c, 715.0, BASE_Y, 175.0, 355.0, "#243146",
            city_label="한국 1위 ???", val_label="700조 돌파?!",
            progress=E.prog(t, T_TWIST + 0.15, T_TWIST + 0.90), alpha=a6, highlight_gold=True,
        )

    # ==================================================================
    # SHOT 7 (24.75s - 31.45s): ROUND 3 — GYEONGGI 701조 vs NAGOYA/AICHI 429조
    # ==================================================================
    a7 = _win(t, T_GYEONGGI - 0.10, T_TOKYO - 0.08, fade_in=0.22, fade_out=0.25)
    if a7 > 0.01:
        _draw_stage_scrim(c, 580.0, 1300.0, a7)
        _draw_baseline(c, BASE_Y, half_w=380.0, alpha=a7)

        sc7 = 485.0 / 715.0
        y_ai_top = _draw_grdp_bar(
            c, 395.0, BASE_Y, 172.0, 429.0 * sc7, JP_RED,
            city_label="아이치현 (나고야)", val_label="429조 원",
            progress=E.prog(t, T_AICHI - 0.15, T_AICHI + 0.60), alpha=a7,
        )
        _draw_cutout(
            c, "nagoya", 232.0, BASE_Y, 330.0,
            E.prog(t, T_AICHI - 0.05, T_AICHI + 0.72), "blueprint_reveal", a7, bearing, max_w=135.0,
        )

        _draw_grdp_bar(
            c, 685.0, BASE_Y, 172.0, 701.0 * sc7, KR_BLUE,
            city_label="경기도", val_label="701조 원",
            progress=E.prog(t, T_GYEONGGI + 0.10, T_GYEONGGI + 0.90), alpha=a7, highlight_gold=True,
        )
        _draw_cutout(
            c, "gyeonggi", 848.0, BASE_Y, 225.0,
            E.prog(t, T_GYEONGGI + 0.12, T_GYEONGGI + 1.00), "construction_morph", a7, bearing, max_w=140.0,
        )

        a_rat = E.prog(t, T_AICHI_RATIO - 0.15, T_AICHI_RATIO + 0.22) * a7
        if a_rat > 0.02:
            _draw_ref_line(c, 309.0, 771.0, y_ai_top, a_rat)

    # ==================================================================
    # SHOT 8 (31.45s - 40.25s): ROUND 4 — TOKYO 1,163조 vs KOREA CAPITAL AREA 1,429조
    # ==================================================================
    a8 = _win(t, T_TOKYO - 0.12, T_FINAL_TWIST - 0.05, fade_in=0.22, fade_out=0.22)
    if a8 > 0.01:
        _draw_stage_scrim(c, 560.0, 1300.0, a8)
        _draw_baseline(c, BASE_Y, half_w=380.0, alpha=a8)

        sc8 = 490.0 / 1460.0
        y_tok_top = _draw_grdp_bar(
            c, 395.0, BASE_Y, 172.0, 1163.0 * sc8, JP_RED,
            city_label="도쿄도", val_label="약 1,163조",
            progress=E.prog(t, T_TOKYO, T_TOKYO + 0.85), alpha=a8,
        )
        _draw_cutout(
            c, "tokyo", 232.0, BASE_Y, 460.0,
            E.prog(t, T_TOKYO + 0.05, T_TOKYO + 0.90), "ground_rise", a8, bearing, max_w=130.0,
        )

        p_m1 = E.out_cubic(E.prog(t, T_METRO, T_METRO + 0.65))
        p_m2 = E.out_cubic(E.prog(t, T_METRO + 0.45, T_METRO + 1.15))
        p_m3 = E.out_cubic(E.prog(t, T_METRO + 0.95, T_METRO + 1.55))
        if p_m1 > 0.01:
            _draw_stacked_bar(
                c, 685.0, BASE_Y, 172.0,
                segments=[
                    (701.0 * sc8 * p_m1, KR_BLUE, "경기 701"),
                    (599.0 * sc8 * p_m2, KR_BLUE_LIGHT, "서울 599" if p_m2 > 0.4 else ""),
                    (129.0 * sc8 * p_m3, KR_TEAL, "인천 128" if p_m3 > 0.5 else ""),
                ],
                total_label="1,429조 원" if p_m3 > 0.5 else "수도권 합산",
                city_label="한국 수도권",
                alpha=a8, highlight_gold=True,
            )
            _draw_cutout(
                c, "seoul", 848.0, BASE_Y, 450.0,
                E.prog(t, T_METRO + 0.20, T_METRO + 1.00), "ground_rise", a8, bearing, max_w=140.0,
            )

            a_gap8 = E.prog(t, T_METRO_GAP - 0.15, T_METRO_GAP + 0.25) * a8
            if a_gap8 > 0.02:
                _draw_ref_line(c, 309.0, 771.0, y_tok_top, a_gap8)

    # ==================================================================
    # SHOT 9 (40.25s - 49.55s): FINAL TWIST — PER-CAPITA GRDP ULSAN 9,116만 > TOKYO 8,250만
    # ==================================================================
    a9 = _win(t, T_FINAL_TWIST - 0.10, T_CTA - 0.08, fade_in=0.22, fade_out=0.25)
    if a9 > 0.01:
        _draw_stage_scrim(c, 580.0, 1300.0, a9)
        _draw_baseline(c, BASE_Y, half_w=380.0, alpha=a9)

        sc9 = 465.0 / 9400.0
        y_tpc = _draw_grdp_bar(
            c, 395.0, BASE_Y, 172.0, 8250.0 * sc9, JP_RED,
            city_label="도쿄도 (1인당)", val_label="약 8,250만",
            progress=E.prog(t, T_PERCAPITA, T_PERCAPITA + 0.80), alpha=a9,
        )
        _draw_cutout(
            c, "tokyo", 232.0, BASE_Y, 440.0,
            E.prog(t, T_PERCAPITA + 0.05, T_PERCAPITA + 0.85), "ground_rise", a9, bearing, max_w=130.0,
        )

        _draw_grdp_bar(
            c, 685.0, BASE_Y, 172.0, 9116.0 * sc9, KR_BLUE,
            city_label="울산 (1인당)", val_label="9,116만 원",
            progress=E.prog(t, T_ULSAN - 0.15, T_ULSAN + 0.72), alpha=a9, highlight_gold=True,
        )
        _draw_cutout(
            c, "ulsan", 848.0, BASE_Y, 240.0,
            E.prog(t, T_ULSAN - 0.05, T_ULSAN + 0.72), "spring_drop", a9, bearing, max_w=140.0,
        )

        a_gap9 = E.prog(t, T_TOKYO_PC - 0.35, T_TOKYO_PC + 0.15) * a9
        if a_gap9 > 0.02:
            _draw_ref_line(c, 309.0, 771.0, y_tpc, a_gap9)

    # ==================================================================
    # SHOT 10 (49.55s - DURATION): DEBATE CTA CARD + 7-CITY MINI RECAP
    # ==================================================================
    a10 = E.prog(t, T_CTA - 0.15, T_CTA + 0.28)
    if a10 > 0.01:
        _draw_stage_scrim(c, 390.0, 930.0, a10 * 0.90)

        recap_base = 835.0
        _draw_baseline(c, recap_base, half_w=370.0, alpha=a10)
        recap_items = [
            ("교토", 107, JP_WARM, "JP"),
            ("부산", 126, KR_BLUE, "KR"),
            ("인천", 128, KR_BLUE_LIGHT, "KR"),
            ("오사카", 418, JP_RED, "JP"),
            ("아이치", 429, JP_RED, "JP"),
            ("서울", 599, KR_BLUE, "KR"),
            ("경기도", 701, KR_BLUE_LIGHT, "KR"),
        ]
        n_bars = len(recap_items)
        x_start, x_end = 216.0, 864.0
        step = (x_end - x_start) / (n_bars - 1)
        sc10 = 335.0 / 710.0
        for idx, (lbl, val, col, ctry) in enumerate(recap_items):
            bx = x_start + idx * step
            bp = E.out_cubic(E.prog(t, T_CTA + idx * 0.06, T_CTA + 0.45 + idx * 0.06))
            bh = max(14.0, val * sc10 * bp)
            bw = 68.0
            by0 = recap_base - bh
            r, g, b = CV.hex2rgb(col)
            _rrect(c, bx - bw * 0.5, by0, bw, bh, 6)
            c.set_source_rgba(r, g, b, 0.94 * a10)
            c.fill_preserve()
            c.set_source_rgba(*CV.hex2rgb(GOLD if ctry == "KR" else INK), 0.85 * a10)
            c.set_line_width(2.4 if ctry == "KR" else 1.8)
            c.stroke()
            TY.paint_text(
                c, f"{val}", bx, by0 - 18.0, anchor="center", family="gmarket_bold", size=21,
                fill=(GOLD_255 if ctry == "KR" else WHITE_255),
                stroke_fill=OUTLINE_255, stroke_width=4, alpha=a10,
            )
            TY.paint_text(
                c, lbl, bx, recap_base + 24.0, anchor="center", family="gmarket_bold", size=21,
                fill=WHITE_255, stroke_fill=OUTLINE_255, stroke_width=4, alpha=a10,
            )

        # Standard centered CTA debate card at x=540, y=1085 (card_w=740 -> x:170..910)
        cta_sc = 0.88 + 0.12 * E.out_back(a10, s=1.12)
        BR.cta_question_card(
            c,
            question="한국 도시 경제력, 일본 계속 앞설까?",
            option_a="반도체·수도권 압도",
            option_b="저출산이 최대 변수",
            kicker="여러분의 선택은?",
            W=W, y=1085.0, scale=cta_sc, alpha=a10, t=t,
        )

    c.restore()
