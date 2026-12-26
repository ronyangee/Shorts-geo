"""Ep.5 v2: 세계 각국의 최고 예술대학 6개국 투어 (한국 한예종·서울예대 → 일본 도쿄예대·무사시노 → [구름 전환] 영국 → 프랑스 → 이탈리아 → 미국).

Style Overrides (docs/STYLE_GUIDE.md v2.2):
- Full-bleed 0px-margin 2.5D tilted perspective (`apply_perspective_25d`) + vibrant animated border-trace & wavefront flag painting.
- 11 REAL official university logos mounted on crisp glossy white medallions (`WorldLayer`), boxless `Gmarket Sans Bold` kinetic subtitles,
  2 REAL scene photo inset cards (Tokyo Geidai Ueno campus + Michelangelo's David in Florence), billowing `cloud_wipe` on the Asia→West
  intercontinental jump (Japan→UK), 1648 vintage flashback, and 2 verified text-free GIPHY reaction memes + Meme SFX.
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
MUSIC = ("documentary", -19.5)
DURATION = 50.00

# Exact word-locked beat timestamps from Whisper alignment
T_KR = WDS.at("먼저 한국")
T_KARTS = WDS.at("한국예술종합학교")
T_SEOULARTS = WDS.at("서울예술대학교가")
T_KR_PAIR = WDS.at("쌍두마차죠")

T_JP = WDS.at("일본은")
T_GEIDAI = WDS.at("도쿄예술대학과")
T_MAU = WDS.at("무사시노")
T_GEIDAI_FACT = WDS.at("도쿄예대는")
T_SAMSU = WDS.at("삼수")

T_UK = WDS.at("영국은")
T_UK_NO1 = WDS.at("1위를")
T_RCA = WDS.at("왕립예술학교와")
T_MCQUEEN = WDS.at("알렉산더")
T_CSM = WDS.at("센트럴")

T_FR = WDS.at("프랑스는")
T_FR_1648 = WDS.at("1648년")
T_BEAUX = WDS.at("에콜")
T_MONET = WDS.at("모네와")
T_FR_TUITION = WDS.at("등록금이")

T_IT = WDS.at("이탈리아")
T_FLORENCE = WDS.at("피렌체")
T_MICHELANGELO = WDS.at("미켈란젤로가")
T_DAVID = WDS.at("다비드상이")

T_US = WDS.at("미국은")
T_JUILLIARD = WDS.at("줄리아드")
T_PARSONS = WDS.at("파슨스")
T_RISD = WDS.at("리즈디")
T_US_6PCT = WDS.at("6퍼센트에")
T_US_80M = WDS.at("8천만")

T_CTA = WDS.at("재능과")

# 3-in-1 Hook metadata (QA gate item #2)
HOOK_KICKER = "세계 최고 예술대 지도"
HOOK_LINES = ("한예종 · 서울예대", "세계 6개국 최강 예술대는?")

# Auto-built 2-4 word boxless kinetic subtitles synchronized to Gemini TTS
SUBTITLES = WDS.build_subtitles(max_words=4, max_chars=13)
HIGHLIGHTS = {
    "한예종": brand.GOLD_RGBA,
    "서울예대": brand.GOLD_RGBA,
    "한국예술종합학교": brand.GOLD_RGBA,
    "서울예술대학교": brand.GOLD_RGBA,
    "도쿄예술대학": brand.GOLD_RGBA,
    "무사시노": brand.GOLD_RGBA,
    "삼수·사수": brand.CRIMSON_RGBA,
    "괴물": brand.CRIMSON_RGBA,
    "1위": brand.CRIMSON_RGBA,
    "왕립예술학교": brand.GOLD_RGBA,
    "센트럴": brand.GOLD_RGBA,
    "1648년": brand.GOLD_RGBA,
    "보자르": brand.GOLD_RGBA,
    "수십만": brand.CRIMSON_RGBA,
    "피렌체": brand.GOLD_RGBA,
    "미켈란젤로": brand.GOLD_RGBA,
    "다비드상": brand.CRIMSON_RGBA,
    "줄리아드": brand.GOLD_RGBA,
    "파슨스": brand.GOLD_RGBA,
    "리즈디": brand.GOLD_RGBA,
    "6퍼센트": brand.CRIMSON_RGBA,
    "8천만": brand.CRIMSON_RGBA,
}

# Real visually verified text-free GIPHY reaction memes (8.7% total <= 20%, <= 3.5s/clip)
MEMES = [
    dict(
        at=29.90,
        duration=2.05,
        src="giphy_WplcwQmokCRGO9vXNH_shocked_barbara_dunkelman_gif_by_rooster_t.mp4",
        mode="pip",
        position="top_right",
        top_text="파리 최고 미대가",
        bottom_text="등록금 연 수십만원?!",
        sfx=[("bwek", 0.0), ("vine_boom", 0.14)],
    ),
    dict(
        at=42.20,
        duration=2.30,
        src="giphy_5aLrlDiJPMPFS_jon_stewart_mind_blown_gif.mp4",
        mode="pip",
        position="top_right",
        top_text="합격률 6%에",
        bottom_text="1년 학비 8천만원ㄷㄷ",
        sfx=[("what", 0.0), ("vine_boom", 0.16)],
    ),
]

# Tactile SFX timeline (meme SFX auto-wired from MEMES above)
SFX = [
    (0.05, "boom", {"gain": 0.68}),
    (T_KARTS, "pop", {"f0": 500.0, "gain": 0.50}),
    (T_SEOULARTS, "pop", {"f0": 580.0, "gain": 0.50}),
    (T_KR_PAIR, "ding", {"gain": 0.48}),
    (10.45, "whoosh", {"dur": 0.85, "gain": 0.48}),
    (T_GEIDAI, "pop", {"f0": 520.0, "gain": 0.50}),
    (T_MAU, "pop", {"f0": 590.0, "gain": 0.50}),
    (T_SAMSU, "thump", {"gain": 0.58}),
    (18.12, "riser", {"dur": 0.70, "gain": 0.42}),
    (18.25, "whoosh", {"dur": 0.95, "gain": 0.56}),
    (T_UK_NO1, "click", {"gain": 0.46}),
    (T_RCA, "pop", {"f0": 520.0, "gain": 0.50}),
    (T_CSM, "pop", {"f0": 600.0, "gain": 0.50}),
    (24.25, "whoosh", {"dur": 0.80, "gain": 0.48}),
    (24.90, "riser", {"dur": 0.85, "gain": 0.44}),
    (T_BEAUX, "pop", {"f0": 540.0, "gain": 0.50}),
    (31.85, "whoosh", {"dur": 0.80, "gain": 0.48}),
    (T_FLORENCE, "pop", {"f0": 540.0, "gain": 0.50}),
    (T_DAVID, "ding", {"gain": 0.52}),
    (37.60, "whoosh", {"dur": 0.95, "gain": 0.52}),
    (T_JUILLIARD, "pop", {"f0": 500.0, "gain": 0.50}),
    (T_PARSONS, "pop", {"f0": 570.0, "gain": 0.50}),
    (T_RISD, "pop", {"f0": 640.0, "gain": 0.50}),
    (T_US_6PCT, "thump", {"gain": 0.56}),
    (T_CTA, "ding", {"gain": 0.48}),
]

# Geographic coordinates & fanned official-logo anchors (zero collision, 100% inside Safe Zone)
SEOUL_LL = (126.98, 37.56)
ANSAN_LL = (126.86, 37.31)
KR_PINS = [
    ("karts", "한예종", (125.75, 38.05), T_KARTS, SEOUL_LL),
    ("seoularts", "서울예대", (128.45, 36.70), T_SEOULARTS, ANSAN_LL),
]

TOKYO_UENO_LL = (139.77, 35.72)
MAU_LL = (139.45, 35.72)
JP_PINS = [
    ("geidai", "도쿄예술대", (141.10, 37.55), T_GEIDAI, TOKYO_UENO_LL),
    ("musashino", "무사시노 미대", (135.40, 35.30), T_MAU, MAU_LL),
]

LONDON_LL = (-0.13, 51.51)
UK_PINS = [
    ("rca", "왕립예술학교", (-3.85, 53.05), T_RCA, LONDON_LL),
    ("csm", "센트럴 세인트 마틴", (1.35, 51.45), T_CSM, LONDON_LL),
]

PARIS_LL = (2.35, 48.86)
FR_PINS = [
    ("beauxarts", "에콜 데 보자르", (2.35, 48.86), T_BEAUX, PARIS_LL),
]

FLORENCE_LL = (11.26, 43.78)
IT_PINS = [
    ("florence_art", "피렌체 국립미술원", (12.80, 44.35), T_FLORENCE, FLORENCE_LL),
]

NYC_LL = (-73.98, 40.76)
PARSONS_LL = (-73.99, 40.73)
RISD_LL = (-71.41, 41.82)
US_PINS = [
    ("juilliard", "줄리아드", (-104.5, 42.80), T_JUILLIARD, NYC_LL),
    ("parsons", "파슨스", (-92.5, 34.40), T_PARSONS, PARSONS_LL),
    ("risd", "리즈디 (RISD)", (-78.2, 44.50), T_RISD, RISD_LL),
]

# Auto-framed Views via View.fit_points + Full-Bleed 2.5D Pitch (ZERO black borders!)
V_HOOK = View.at(127.6, 36.6, 22.0, pitch=16.0)
V_KR = View.fit_points(
    [(124.8, 34.4), (129.8, 39.2)] + [p[2] for p in KR_PINS],
    W=W, H=H, pad_left=0.14, pad_right=0.19, pad_top=0.22, pad_bottom=0.33, min_width_deg=6.9,
).tilted(20.0, 0.0)

V_JP = View.fit_points(
    [(131.5, 32.5), (143.0, 39.5)] + [p[2] for p in JP_PINS],
    W=W, H=H, pad_left=0.14, pad_right=0.19, pad_top=0.22, pad_bottom=0.33, min_width_deg=11.8,
).tilted(21.0, -1.5)

V_UK = View.fit_points(
    [(-6.2, 50.0), (2.8, 56.8)] + [p[2] for p in UK_PINS],
    W=W, H=H, pad_left=0.15, pad_right=0.20, pad_top=0.23, pad_bottom=0.34, min_width_deg=11.5,
).tilted(21.0, -1.5)

V_FR = View.fit_points(
    [(-4.8, 42.5), (8.2, 51.2)] + [p[2] for p in FR_PINS],
    W=W, H=H, pad_left=0.15, pad_right=0.20, pad_top=0.23, pad_bottom=0.34, min_width_deg=15.0,
).tilted(21.0, 1.5)

V_IT = View.fit_points(
    [(6.8, 37.0), (18.4, 46.8)] + [p[2] for p in IT_PINS],
    W=W, H=H, pad_left=0.15, pad_right=0.20, pad_top=0.23, pad_bottom=0.34, min_width_deg=14.2,
).tilted(21.0, -1.2)

V_US = View.fit_points(
    [(-124.0, 30.0), (-68.5, 47.0)] + [p[2] for p in US_PINS],
    W=W, H=H, pad_left=0.14, pad_right=0.20, pad_top=0.24, pad_bottom=0.35, min_width_deg=59.0,
).tilted(18.0, 0.0)

V_CTA = View.at(68.0, 44.0, 126.0, pitch=12.0, bearing=0.0)

CAM = (
    CameraPath(V_HOOK, breathe_amp=0.0022)
    .fly(0.0, 3.85, V_KR, rho=1.08)
    .drift(3.85, 10.45, zoom=1.025)
    .fly(10.45, 11.45, V_JP, rho=1.18)
    .drift(11.45, 18.25, zoom=1.025)
    .fly(18.25, 19.30, V_UK, rho=1.32)
    .drift(19.30, 24.25, zoom=1.02)
    .fly(24.25, 25.15, V_FR, rho=1.16)
    .drift(25.15, 31.85, zoom=1.025)
    .fly(31.85, 32.70, V_IT, rho=1.16)
    .drift(32.70, 37.60, zoom=1.025)
    .fly(37.60, 38.65, V_US, rho=1.35)
    .drift(38.65, 44.50, zoom=1.02)
    .fly(44.50, 45.65, V_CTA, rho=1.22)
    .punch(T_SEOULARTS, 0.28, 0.96)
    .punch(T_SAMSU, 0.30, 0.95)
    .punch(T_DAVID, 0.30, 0.95)
    .shake(T_US_6PCT, 0.30, 0.008)
)


def camera(t: float) -> View:
    return CAM(t)


# Item #8 Safe-Zone Framing Verification (all 6 countries & 11 universities verified!)
FRAME_CHECKS = [
    (9.6, [(lbl, ll[0], ll[1]) for _, lbl, ll, _, _ in KR_PINS]),
    (14.5, [(lbl, ll[0], ll[1]) for _, lbl, ll, _, _ in JP_PINS]),
    (23.8, [(lbl, ll[0], ll[1]) for _, lbl, ll, _, _ in UK_PINS]),
    (28.0, [(lbl, ll[0], ll[1]) for _, lbl, ll, _, _ in FR_PINS]),
    (35.0, [(lbl, ll[0], ll[1]) for _, lbl, ll, _, _ in IT_PINS]),
    (40.5, [(lbl, ll[0], ll[1]) for _, lbl, ll, _, _ in US_PINS]),
]


def _make_world_pins() -> list[assets.WorldPin]:
    """All 11 REAL official arts university emblems mounted on crisp glossy white medallions."""
    pins: list[assets.WorldPin] = []
    for slug, lbl, ll, t_app, _ in KR_PINS:
        pins.append(assets.WorldPin(
            ll[0], ll[1], src=f"{slug}_sticker.png", appear_t=t_app, disappear_t=11.05,
            base_px=182.0, ref_width_deg=V_KR.w * 360.0, min_scale=0.42, max_scale=1.30,
            sticker=False, label=lbl, label_size=30, label_dy=12.0, bob_amp=3.8,
        ))
    for slug, lbl, ll, t_app, _ in JP_PINS:
        pins.append(assets.WorldPin(
            ll[0], ll[1], src=f"{slug}_sticker.png", appear_t=t_app, disappear_t=18.80,
            base_px=172.0, ref_width_deg=V_JP.w * 360.0, min_scale=0.42, max_scale=1.28,
            sticker=False, label=lbl, label_size=29, label_dy=12.0, bob_amp=3.5,
        ))
    for slug, lbl, ll, t_app, _ in UK_PINS:
        pins.append(assets.WorldPin(
            ll[0], ll[1], src=f"{slug}_sticker.png", appear_t=t_app, disappear_t=24.80,
            base_px=180.0, ref_width_deg=V_UK.w * 360.0, min_scale=0.42, max_scale=1.30,
            sticker=False, label=lbl, label_size=28, label_dy=12.0, bob_amp=3.5,
        ))
    for slug, lbl, ll, t_app, _ in FR_PINS:
        pins.append(assets.WorldPin(
            ll[0], ll[1], src=f"{slug}_sticker.png", appear_t=t_app, disappear_t=32.35,
            base_px=196.0, ref_width_deg=V_FR.w * 360.0, min_scale=0.45, max_scale=1.32,
            sticker=False, label=lbl, label_size=30, label_dy=12.0, bob_amp=3.8,
        ))
    for slug, lbl, ll, t_app, _ in IT_PINS:
        pins.append(assets.WorldPin(
            ll[0], ll[1], src=f"{slug}_sticker.png", appear_t=t_app, disappear_t=38.10,
            base_px=192.0, ref_width_deg=V_IT.w * 360.0, min_scale=0.45, max_scale=1.32,
            sticker=False, label=lbl, label_size=30, label_dy=12.0, bob_amp=3.8,
        ))
    for slug, lbl, ll, t_app, _ in US_PINS:
        pins.append(assets.WorldPin(
            ll[0], ll[1], src=f"{slug}_sticker.png", appear_t=t_app, disappear_t=44.95,
            base_px=170.0, ref_width_deg=V_US.w * 360.0, min_scale=0.45, max_scale=1.30,
            sticker=False, label=lbl, label_size=29, label_dy=12.0, bob_amp=3.5,
        ))
    return pins


WORLD_PINS = _make_world_pins()


def setup() -> dict:
    geidai_photo_path = os.path.join(CUTOUTS_DIR, "geidai_scene_real.png")
    david_photo_path = os.path.join(CUTOUTS_DIR, "david_florence_real.png")
    return {
        "kr": geo.country("South Korea"),
        "jp": geo.country("Japan"),
        "uk": geo.country("United Kingdom"),
        "fr": geo.country("France"),
        "it": geo.country("Italy"),
        "us": geo.country("United States of America"),
        "world_layer": assets.WorldLayer(PDIR, pins=WORLD_PINS),
        "geidai_photo": assets.load_asset_surface(geidai_photo_path, max_size=640, sticker=False)
        if os.path.exists(geidai_photo_path) else None,
        "david_photo": assets.load_asset_surface(david_photo_path, max_size=640, sticker=False)
        if os.path.exists(david_photo_path) else None,
    }


def _draw_photo_card(
    ctx,
    surf,
    cx: float,
    cy: float,
    box_w: float = 470.0,
    box_h: float = 296.0,
    caption: str = "",
    scale: float = 1.0,
    alpha: float = 1.0,
    crop_y_bias: float = 0.5,
) -> None:
    """Crisp rounded-rectangle real-photo inset card with cream frame, shadow & caption pill."""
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

    _rrect(-box_w / 2 - 4, -box_h / 2 + 12, box_w + 8, box_h + 8, rad + 4)
    ctx.set_source_rgba(0.03, 0.05, 0.09, 0.52 * alpha)
    ctx.fill()

    _rrect(-box_w / 2 - 8, -box_h / 2 - 8, box_w + 16, box_h + 16, rad + 4)
    ctx.set_source_rgba(0.97, 0.95, 0.91, 0.98 * alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.08, 0.09, 0.13, 0.95 * alpha)
    ctx.set_line_width(4.5)
    ctx.stroke()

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

    if caption:
        pw = max(250.0, len(caption) * 20.0 + 46.0)
        ph = 42.0
        _rrect(-box_w / 2 + 12, -box_h / 2 + 12, pw, ph, 14.0)
        ctx.set_source_rgba(0.08, 0.10, 0.15, 0.86 * alpha)
        ctx.fill()
        typography.paint_text(
            ctx, caption, -box_w / 2 + 12 + pw / 2, -box_h / 2 + 12 + ph / 2 + 1,
            anchor="center", alpha=alpha, family="gmarket_bold", size=22,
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


def _draw_leader_lines(fr: Frame, pin_defs: list, t: float) -> None:
    """Crisp dotted leader connectors from real city coordinate to official university logo badge."""
    ctx = fr.ctx
    for _, _, pin_ll, t_app, city_ll in pin_defs:
        p = E.out_cubic(E.clamp((t - t_app) / 0.28))
        if p <= 0.01:
            continue
        x0, y0 = fr.pt(*city_ll)
        x1, y1 = fr.pt(*pin_ll)
        ctx.save()
        ctx.set_line_width(3.4)
        ctx.set_dash([8, 6])
        ctx.set_source_rgba(255, 246, 215, 0.92 * p)
        ctx.move_to(x0, y0)
        ctx.line_to(x0 + (x1 - x0) * p, y0 + (y1 - y0) * p)
        ctx.stroke()
        ctx.set_dash([])
        ctx.arc(x0, y0, 7.0, 0, math.tau)
        ctx.set_source_rgba(245, 190, 56, 0.98 * p)
        ctx.fill()
        ctx.restore()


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


def draw(fr: Frame, s: dict) -> None:
    t = fr.t
    ctx = fr.ctx

    # Era vintage grade ONLY during France 1648 historical flashback (25.10s - 29.70s)
    vintage = E.envelope(t, 25.10, 29.70, fade_in=0.45, fade_out=0.35) * 0.68
    fr.grade_era(vintage=vintage, darken=0.12, desat=0.04)

    # ── 1. VIVID ANIMATED COUNTRY PAINTING + FLIGHT ARCS + GEO VFX (Flat Mercator Pass) ──
    if 10.35 <= t <= 11.85:
        fr.arc(SEOUL_LL, TOKYO_UENO_LL, progress=E.out_cubic(E.clamp((t - 10.35) / 0.85)), color="#FFD44C", width=5.5, bend=-0.25, dash=[12, 8], alpha=E.envelope(t, 10.35, 11.85, 0.15, 0.35))
    if 18.15 <= t <= 19.65:
        fr.arc(TOKYO_UENO_LL, LONDON_LL, progress=E.out_cubic(E.clamp((t - 18.15) / 0.95)), color="#FFD44C", width=5.5, bend=0.22, dash=[12, 8], alpha=E.envelope(t, 18.15, 19.65, 0.15, 0.35))
    if 24.15 <= t <= 25.55:
        fr.arc(LONDON_LL, PARIS_LL, progress=E.out_cubic(E.clamp((t - 24.15) / 0.80)), color="#FFD44C", width=5.5, bend=-0.25, dash=[12, 8], alpha=E.envelope(t, 24.15, 25.55, 0.15, 0.35))
    if 31.75 <= t <= 33.05:
        fr.arc(PARIS_LL, FLORENCE_LL, progress=E.out_cubic(E.clamp((t - 31.75) / 0.80)), color="#FFD44C", width=5.5, bend=-0.20, dash=[12, 8], alpha=E.envelope(t, 31.75, 33.05, 0.15, 0.35))
    if 37.50 <= t <= 39.05:
        fr.arc(FLORENCE_LL, NYC_LL, progress=E.out_cubic(E.clamp((t - 37.50) / 0.95)), color="#FFD44C", width=5.5, bend=0.20, dash=[12, 8], alpha=E.envelope(t, 37.50, 39.05, 0.15, 0.35))

    # 1. South Korea (0.0 - 10.9s)
    a_kr = E.envelope(t, 0.0, 10.9, fade_in=0.25, fade_out=0.4)
    if a_kr > 0.01:
        _paint_country_vivid(fr, s["kr"], "kr", t, 0.05, a_kr, glow_color="#FFD44C", flag_alpha=0.88)
        if t < T_KR:
            fr.ripple_waves(*SEOUL_LL, t, color="#FFD44C", max_r=150.0, alpha=0.85 * a_kr)
        else:
            _draw_leader_lines(fr, KR_PINS, t)
            if t >= T_SEOULARTS:
                fr.ripple_waves(*SEOUL_LL, t, color="#FF6B6B", max_r=125.0, alpha=0.90 * a_kr)

    # 2. Japan (10.6 - 18.7s)
    a_jp = E.envelope(t, 10.6, 18.7, fade_in=0.4, fade_out=0.4)
    if a_jp > 0.01:
        _paint_country_vivid(fr, s["jp"], "jp", t, 10.80, a_jp, glow_color="#FF5A5F", flag_alpha=0.86)
        _draw_leader_lines(fr, JP_PINS, t)
        if t >= T_GEIDAI_FACT - 0.1:
            fr.ripple_waves(*TOKYO_UENO_LL, t, color="#60A5FA", max_r=130.0, alpha=0.90 * a_jp)

    # 3. UK (18.4 - 24.7s)
    a_uk = E.envelope(t, 18.4, 24.7, fade_in=0.4, fade_out=0.35)
    if a_uk > 0.01:
        _paint_country_vivid(fr, s["uk"], "gb", t, 18.60, a_uk, glow_color="#F5BE38", flag_alpha=0.86)
        _draw_leader_lines(fr, UK_PINS, t)
        if t >= T_RCA:
            fr.ripple_waves(*LONDON_LL, t, color="#FFD44C", max_r=125.0, alpha=0.90 * a_uk)

    # 4. France (24.4 - 32.3s)
    a_fr = E.envelope(t, 24.4, 32.3, fade_in=0.35, fade_out=0.35)
    if a_fr > 0.01:
        _paint_country_vivid(fr, s["fr"], "fr", t, 24.60, a_fr, glow_color="#60A5FA", flag_alpha=0.86)
        _draw_leader_lines(fr, FR_PINS, t)
        if t >= T_MONET:
            fr.ripple_waves(*PARIS_LL, t, color="#34D399", max_r=135.0, alpha=0.90 * a_fr)

    # 5. Italy (32.0 - 38.0s)
    a_it = E.envelope(t, 32.0, 38.0, fade_in=0.35, fade_out=0.35)
    if a_it > 0.01:
        _paint_country_vivid(fr, s["it"], "it", t, 32.20, a_it, glow_color="#34D399", flag_alpha=0.86)
        _draw_leader_lines(fr, IT_PINS, t)
        if t >= T_MICHELANGELO:
            fr.ripple_waves(*FLORENCE_LL, t, color="#FFD44C", max_r=130.0, alpha=0.92 * a_it)

    # 6. USA (37.8 - 44.9s)
    a_us = E.envelope(t, 37.8, 44.9, fade_in=0.4, fade_out=0.4)
    if a_us > 0.01:
        _paint_country_vivid(fr, s["us"], "us", t, 38.00, a_us, glow_color="#66B2FF", flag_alpha=0.86)
        _draw_leader_lines(fr, US_PINS, t)
        if t >= T_RISD:
            fr.ripple_waves(*NYC_LL, t, color="#FF6B6B", max_r=140.0, alpha=0.90 * a_us)

    # Ending CTA: All 6 countries illuminated in vivid flags
    a_cta = E.envelope(t, T_CTA - 0.25, DURATION + 1.0, fade_in=0.5, fade_out=0.1)
    if a_cta > 0.01:
        for key, code in (("kr", "kr"), ("jp", "jp"), ("uk", "gb"), ("fr", "fr"), ("it", "it"), ("us", "us")):
            sr_c = fr.screen_rings(fr.wrap_rings(s[key].merc_rings))
            fr.fill_flag(sr_c, code, alpha=0.90 * a_cta, fit_main_ring=True)
            fr.glow_stroke(sr_c, width=3.0, color="#FFD44C", glow_color="#FFD44C", alpha=a_cta)

    # ── 2. FULL-BLEED 2.5D PERSPECTIVE WARP (0px BLACK MARGINS!) ──
    H_mat = fr.apply_perspective_25d()

    # ── 3. WORLD-SPACE OFFICIAL UNIVERSITY LOGO MEDALLIONS ──
    s["world_layer"].draw(fr, alpha=1.0 - a_cta, H_mat=H_mat)

    # ── 4. UPRIGHT THEMED CHARACTERS, REAL SCENE PHOTOS & INFOGRAPHICS ──
    # Hook Banner (0.0 - 2.95s) & Big Question (2.65 - 3.90s)
    a_hb = E.envelope(t, 0.0, 2.95, fade_in=0.18, fade_out=0.35)
    if a_hb > 0.01:
        brand.hook_banner(
            ctx, HOOK_LINES[0], HOOK_LINES[1], kicker=HOOK_KICKER,
            W=W, y=410.0, scale=E.out_back(E.clamp(t / 0.32)), alpha=a_hb, t=t,
        )
    a_hq = E.envelope(t, 2.65, 3.90, fade_in=0.2, fade_out=0.25)
    if a_hq > 0.01:
        sprites.hook_question(ctx, 540, 820, scale=1.20, symbol="?!", alpha=a_hq, t=t)

    # Clean Editorial Country Headers (boxless bold typography inside top safe zone)
    if a_kr > 0.01 and t >= T_KR - 0.15:
        _country_header(ctx, "대한민국 양대 산맥", "한예종 · 서울예대", E.envelope(t, T_KR - 0.15, 10.6, 0.25, 0.3))
    if a_jp > 0.01:
        _country_header(ctx, "일본 TOP 2 예술대", "도쿄예술대 · 무사시노 미대", E.envelope(t, 10.9, 18.4, 0.25, 0.3))
    if a_uk > 0.01:
        _country_header(ctx, "영국 세계 1위 라인업", "왕립예술학교 · 세인트 마틴", E.envelope(t, 18.7, 24.4, 0.25, 0.3))
    if a_fr > 0.01:
        _country_header(ctx, "프랑스 순수예술 본산", "에콜 데 보자르", E.envelope(t, 27.3, 29.85, 0.25, 0.25))
    if a_it > 0.01:
        _country_header(ctx, "이탈리아 르네상스 성지", "피렌체 국립미술원", E.envelope(t, 32.3, 37.7, 0.25, 0.3))
    if a_us > 0.01:
        _country_header(ctx, "미국 예술대 끝판왕", "줄리아드 · 파슨스 · RISD", E.envelope(t, 38.1, 44.5, 0.25, 0.3))

    # Korea: Cheering arts graduate celebrating K-ARTS & SeoulArts
    a_kgrad = E.envelope(t, T_SEOULARTS - 0.1, 10.55, fade_in=0.2, fade_out=0.25)
    if a_kgrad > 0.01:
        sprites.person(ctx, 210, 1170, scale=1.55, role="graduate", action="cheer", mood="happy", t=t, pop_p=E.clamp((t - (T_SEOULARTS - 0.1)) / 0.35), alpha=a_kgrad)
        typography.speech_callout(
            ctx, "순수·대중예술 쌍두마차!", 480, 1150, pointer="left", bg="#FFF8E1", size=32,
            scale=E.out_back(E.clamp((t - T_SEOULARTS) / 0.30)), alpha=a_kgrad, t=t,
        )

    # Japan: REAL Tokyo Geidai Ueno red-brick campus photo + 3-4수 monster arts uni callout
    a_gei = E.envelope(t, T_GEIDAI_FACT - 0.15, 18.35, fade_in=0.22, fade_out=0.3)
    if a_gei > 0.01:
        pop_g = E.out_back(E.clamp((t - (T_GEIDAI_FACT - 0.15)) / 0.34))
        _draw_photo_card(
            ctx, s.get("geidai_photo"), cx=540.0, cy=1075.0, box_w=460.0, box_h=274.0,
            caption="실제 도쿄예대 우에노 캠퍼스", scale=pop_g, alpha=a_gei, crop_y_bias=0.45,
        )
        sprites.person(ctx, 185, 1170, scale=1.45, role="professor", action="shock", mood="shock", t=t, pop_p=E.clamp((t - T_GEIDAI_FACT + 0.15) / 0.35), alpha=a_gei)
        typography.speech_callout(
            ctx, "평균 삼수·사수 기본?!", 435, 515, pointer="down", bg="#FFEBEB", size=34,
            scale=E.out_back(E.clamp((t - T_SAMSU + 0.25) / 0.30)), alpha=a_gei, t=t,
        )

    # Asia -> West (Japan -> UK) Intercontinental Cloud Fly-Through (18.18 - 19.36s, peak at 18.77s)
    if 18.18 <= t <= 19.36:
        transitions.cloud_wipe(fr, progress=(t - 18.18) / 1.18, seed=17, direction="left_to_right")

    # UK: QS #1 for 10+ years editorial card
    a_ukc = E.envelope(t, T_UK_NO1 - 0.1, T_CSM + 0.7, fade_in=0.22, fade_out=0.28)
    if a_ukc > 0.01:
        infographics.cream_card(
            ctx, 515, 455, "10년+ 세계 1위", "QS 예술·디자인 왕립예술학교(RCA)", kicker="영국 압도적 위상",
            width=630, height=150, headline_size=46, accent="#B91C1C", alpha=a_ukc,
            scale=E.out_back(E.clamp((t - T_UK_NO1 + 0.1) / 0.32)),
        )

    # France: Vintage VHS Rewind Transition (24.85 - 25.65s) + Transient Year "1648년" + Monet/Renoir card
    # Clears cleanly before Barbara shocked GIPHY meme at 29.90s!
    if 24.85 <= t <= 25.65:
        transitions.vhs_fast_forward(fr, progress=(t - 24.85) / 0.80, direction="rewind", intensity=0.82)

    a_yr = E.envelope(t, 25.15, 27.35, fade_in=0.22, fade_out=0.25)
    if a_yr > 0.01:
        typography.year_header(ctx, "1648년", y=218.0, alpha=a_yr, scale=E.out_back(E.clamp((t - 25.15) / 0.32)))

    a_monet = E.envelope(t, T_MONET - 0.1, 29.85, fade_in=0.20, fade_out=0.20)
    if a_monet > 0.01:
        infographics.cream_card(
            ctx, 515, 1110, "국립 연 수십만원", "모네 · 르누아르 배출 파리 본산", kicker="에콜 데 보자르",
            width=635, height=148, headline_size=42, accent="#1D4ED8", alpha=a_monet,
            scale=E.out_back(E.clamp((t - T_MONET + 0.1) / 0.30)),
        )

    # Italy: REAL Michelangelo's David photo inset card + 1563 founder callout
    a_dav = E.envelope(t, T_MICHELANGELO - 0.15, 37.75, fade_in=0.22, fade_out=0.3)
    if a_dav > 0.01:
        pop_d = E.out_back(E.clamp((t - (T_MICHELANGELO - 0.15)) / 0.34))
        _draw_photo_card(
            ctx, s.get("david_photo"), cx=545.0, cy=1085.0, box_w=415.0, box_h=286.0,
            caption="피렌체 진짜 다비드상", scale=pop_d, alpha=a_dav, crop_y_bias=0.18,
        )
        sprites.person(ctx, 195, 1175, scale=1.46, role="graduate", action="cheer", mood="happy", t=t, pop_p=E.clamp((t - T_MICHELANGELO + 0.15) / 0.35), alpha=a_dav)
        typography.speech_callout(
            ctx, "1563년 미켈란젤로 창립!", 475, 485, pointer="down", bg="#FFF8E1", size=33,
            scale=E.out_back(E.clamp((t - T_MICHELANGELO) / 0.30)), alpha=a_dav, t=t,
        )

    # USA: Juilliard 6% acceptance & 80M KRW tuition stat card + money stack (clears before Jon Stewart meme at 42.20s!)
    a_uscard = E.envelope(t, T_US_6PCT - 0.55, 42.15, fade_in=0.18, fade_out=0.18)
    if a_uscard > 0.01:
        sprites.money_stack(ctx, 152, 1110, scale=1.10, count=5, progress=E.clamp((t - (T_US_6PCT - 0.55)) / 0.45), alpha=a_uscard, t=t)
        infographics.cream_card(
            ctx, 560, 1110, "합격 6% · 연 8천만+", "줄리아드 · 파슨스 · RISD 스케일", kicker="미국 끝판왕 장벽",
            width=630, height=148, headline_size=40, accent="#B91C1C", alpha=a_uscard,
            scale=E.out_back(E.clamp((t - (T_US_6PCT - 0.55)) / 0.28)),
        )

    # Ending Debate CTA Card (44.65 - 50.00s)
    if a_cta > 0.01:
        brand.cta_question_card(
            ctx, "재능+학비 풀지원이라면?", option_a="한국·일본·유럽", option_b="미국 끝판왕",
            kicker="6개국 중 댓글로 픽!", W=W, y=1040.0,
            scale=E.out_back(E.clamp((t - (T_CTA - 0.2)) / 0.35)), alpha=a_cta, t=t,
        )

    # ── 5. BOXLESS KINETIC SUBTITLES (Gmarket Sans Bold 70px, NO BOX, SSOT v2.2!) ──
    sub_txt, sub_a, sub_age = timing.active_subtitle_ex(SUBTITLES, t)
    if sub_txt and sub_a > 0.01:
        typography.voiceover_subtitle(
            ctx, sub_txt, alpha=sub_a, W=W, y=1365.0, size=70, age=sub_age,
            highlights=HIGHLIGHTS, max_chars_per_line=12, style="kinetic",
        )
