"""Ep.4: 국가별 최강 명문 대학교 6개국 투어 (한국 서연고한성·KAIST → 일본 → 중국 → 영국 → 독일 → 미국).

Style Overrides (docs/STYLE_GUIDE.md §5):
- Mapledge collage mode: `style="bottom_bar"` translucent bottom subtitle bar + `speech_callout` comic bubbles.
- 2.5D tilted perspective (`pitch=20°~25°`) via `apply_perspective_25d` + `project_25d` + `WorldLayer` SVG stickers.
- `fill_canvas_mask` whiteboard country masks + `cloud_wipe` transition for Oxford's 1096 vintage era reveal.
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
BGM = ("assets/music/documentary_bed_yt_library.wav", -19.5)
DURATION = 45.20

# Exact word-locked beat timestamps
T_HOOK_END = 4.30
T_KR = WDS.at("먼저 한국")
T_SNU = WDS.at("서울대")
T_YU = WDS.at("연세대")
T_KU = WDS.at("고려대")
T_HYU = WDS.at("한양대")
T_SKKU = WDS.at("성균관대")
T_KAIST = WDS.at("카이스트가", 2)

T_JP = WDS.at("일본은")
T_UTOKYO = WDS.at("도쿄대")
T_KYOTO = WDS.at("교토대와")
T_WASEDA = WDS.at("와세다")
T_KEIO = WDS.at("게이오")
T_COSPLAY = WDS.at("졸업식")

T_CN = WDS.at("중국은")
T_GAOKAO = WDS.at("0.03퍼센트만")
T_THU = WDS.at("칭화대와")
T_PKU = WDS.at("베이징대")
T_CN_RIVAL = WDS.at("숙명의")

T_UK = WDS.at("영국은")
T_OXF = WDS.at("옥스퍼드와")
T_CAM = WDS.at("케임브리지")
T_AZTEC = WDS.at("아즈텍보다")
T_FLEE = WDS.at("싸우고")

T_DE = WDS.at("독일은")
T_TUM = WDS.at("뮌헨공대와")
T_HD = WDS.at("하이델베르크대")
T_FREE = WDS.at("등록금이")

T_US = WDS.at("미국은")
T_HARVARD = WDS.at("하버드")
T_MIT = WDS.at("MIT")
T_STANFORD = WDS.at("스탠퍼드")
T_70T = WDS.at("70조")

T_CTA = WDS.at("전액")

# 3-in-1 Hook metadata (QA gate item #2)
HOOK_KICKER = "세계 명문대 지도"
HOOK_LINES = ("서연고한성·카이스트", "세계 6개국 최강 대학은?")

# Auto-built 2-4 word subtitles synchronized to Gemini TTS
SUBTITLES = WDS.build_subtitles(max_words=4, max_chars=14)
HIGHLIGHTS = {
    "서연고한성": brand.GOLD_RGBA,
    "카이스트": brand.GOLD_RGBA,
    "서울대": brand.GOLD_RGBA,
    "연세대": brand.GOLD_RGBA,
    "고려대": brand.GOLD_RGBA,
    "한양대": brand.GOLD_RGBA,
    "성균관대": brand.GOLD_RGBA,
    "도쿄대": brand.GOLD_RGBA,
    "교토대": brand.GOLD_RGBA,
    "코스프레": brand.CRIMSON_RGBA,
    "0.03퍼센트": brand.CRIMSON_RGBA,
    "칭화대": brand.GOLD_RGBA,
    "베이징대": brand.GOLD_RGBA,
    "옥스퍼드": brand.GOLD_RGBA,
    "케임브리지": brand.GOLD_RGBA,
    "아즈텍": brand.CRIMSON_RGBA,
    "뮌헨공대": brand.GOLD_RGBA,
    "하이델베르크대": brand.GOLD_RGBA,
    "무료": brand.CRIMSON_RGBA,
    "하버드": brand.GOLD_RGBA,
    "MIT": brand.GOLD_RGBA,
    "스탠퍼드": brand.GOLD_RGBA,
    "70조": brand.CRIMSON_RGBA,
    "전액": brand.GOLD_RGBA,
}

# Real visually verified GIPHY reaction memes (10.1% total <= 20%, <= 3.5s/clip)
MEMES = [
    dict(
        at=26.85,
        duration=2.00,
        src="nick_young_what.mp4",
        mode="pip",
        position="top_right",
        top_text="싸우고 도망쳐서",
        bottom_text="케임브리지 설립?!",
        sfx=[("bwek", 0.0), ("vine_boom", 0.14)],
    ),
    dict(
        at=37.55,
        duration=2.35,
        src="speed_shocked.mp4",
        mode="pip",
        position="top_right",
        top_text="대학 기금만 70조",
        bottom_text="나라 예산급ㄷㄷ",
        sfx=[("what", 0.0), ("vine_boom", 0.16)],
    ),
]

# Tactile SFX timeline (meme SFX auto-wired from MEMES above)
SFX = [
    (0.05, "boom", {"gain": 0.68}),
    (T_SNU, "pop", {"f0": 480.0, "gain": 0.48}),
    (T_YU, "pop", {"f0": 520.0, "gain": 0.48}),
    (T_KU, "pop", {"f0": 560.0, "gain": 0.48}),
    (T_HYU, "pop", {"f0": 600.0, "gain": 0.48}),
    (T_SKKU, "pop", {"f0": 640.0, "gain": 0.48}),
    (T_KAIST, "ding", {"gain": 0.46}),
    (9.38, "whoosh", {"dur": 0.85, "gain": 0.48}),
    (T_UTOKYO, "pop", {"f0": 500.0, "gain": 0.46}),
    (T_KYOTO, "pop", {"f0": 550.0, "gain": 0.46}),
    (T_WASEDA, "pop", {"f0": 600.0, "gain": 0.46}),
    (T_KEIO, "pop", {"f0": 650.0, "gain": 0.46}),
    (T_COSPLAY, "boing", {"gain": 0.56}),
    (15.55, "whoosh", {"dur": 0.85, "gain": 0.50}),
    (T_GAOKAO, "click", {"gain": 0.46}),
    (T_THU, "pop", {"f0": 530.0, "gain": 0.50}),
    (T_PKU, "pop", {"f0": 590.0, "gain": 0.50}),
    (T_CN_RIVAL, "thump", {"gain": 0.58}),
    (22.05, "whoosh", {"dur": 0.90, "gain": 0.52}),
    (T_OXF, "pop", {"f0": 510.0, "gain": 0.50}),
    (T_CAM, "pop", {"f0": 570.0, "gain": 0.50}),
    (24.18, "riser", {"dur": 0.85, "gain": 0.42}),
    (28.72, "whoosh", {"dur": 0.80, "gain": 0.48}),
    (T_TUM, "pop", {"f0": 520.0, "gain": 0.48}),
    (T_HD, "pop", {"f0": 580.0, "gain": 0.48}),
    (T_FREE, "gavel", {"gain": 0.64}),
    (33.90, "whoosh", {"dur": 0.95, "gain": 0.52}),
    (T_HARVARD, "pop", {"f0": 510.0, "gain": 0.52}),
    (T_MIT, "pop", {"f0": 570.0, "gain": 0.52}),
    (T_STANFORD, "pop", {"f0": 630.0, "gain": 0.52}),
    (T_70T, "boom", {"gain": 0.66}),
    (T_CTA, "ding", {"gain": 0.48}),
]

# Geographic coordinates & fanned display anchors (preventing city overlap while preserving geographic fidelity)
SEOUL_LL = (126.98, 37.56)
DAEJEON_LL = (127.36, 36.37)

# Fanned Korean constellation around Seoul + KAIST at Daejeon
KR_PINS = [
    ("snu", "서울대", (125.65, 38.25), T_SNU, SEOUL_LL),
    ("yonsei", "연세대", (127.15, 38.45), T_YU, SEOUL_LL),
    ("korea_u", "고려대", (128.65, 38.15), T_KU, SEOUL_LL),
    ("hanyang", "한양대", (125.55, 36.75), T_HYU, SEOUL_LL),
    ("skku", "성균관대", (128.75, 36.85), T_SKKU, SEOUL_LL),
    ("kaist", "KAIST", (127.25, 35.65), T_KAIST, DAEJEON_LL),
]

TOKYO_LL = (139.69, 35.68)
KYOTO_LL = (135.76, 35.01)
JP_PINS = [
    ("utokyo", "도쿄대", (141.10, 37.35), T_UTOKYO, TOKYO_LL),
    ("kyoto", "교토대", (134.10, 35.40), T_KYOTO, KYOTO_LL),
    ("waseda", "와세다", (138.80, 36.90), T_WASEDA, TOKYO_LL),
    ("keio", "게이오", (140.80, 34.45), T_KEIO, TOKYO_LL),
]

BEIJING_LL = (116.40, 39.90)
CN_PINS = [
    ("tsinghua", "칭화대", (110.20, 40.30), T_THU, BEIJING_LL),
    ("pku", "베이징대", (121.60, 38.80), T_PKU, BEIJING_LL),
]

OXFORD_LL = (-1.26, 51.75)
CAMBRIDGE_LL = (0.12, 52.20)
UK_PINS = [
    ("oxford", "옥스퍼드", (-4.10, 52.10), T_OXF, OXFORD_LL),
    ("cambridge", "케임브리지", (1.65, 53.00), T_CAM, CAMBRIDGE_LL),
]

MUNICH_LL = (11.58, 48.14)
HEIDELBERG_LL = (8.69, 49.40)
DE_PINS = [
    ("tum", "뮌헨공대", (12.80, 48.15), T_TUM, MUNICH_LL),
    ("heidelberg", "하이델베르크", (7.10, 50.25), T_HD, HEIDELBERG_LL),
]

HARVARD_LL = (-71.12, 42.37)
MIT_LL = (-71.09, 42.36)
STANFORD_LL = (-122.17, 37.43)
US_PINS = [
    ("harvard", "하버드", (-74.50, 45.20), T_HARVARD, HARVARD_LL),
    ("mit", "MIT", (-78.00, 35.60), T_MIT, MIT_LL),
    ("stanford", "스탠퍼드", (-117.50, 38.40), T_STANFORD, STANFORD_LL),
]

# Auto-framed Views via View.fit_points (guaranteed inside 9:16 Safe Zone!) + 2.5D Pitch
V_HOOK = View.at(127.6, 36.6, 22.0, pitch=18.0)
V_KR = View.fit_points(
    [(124.8, 34.4), (129.8, 39.2)] + [p[2] for p in KR_PINS],
    W=W, H=H, pad_left=0.14, pad_right=0.19, pad_top=0.22, pad_bottom=0.33, min_width_deg=6.8,
).tilted(22.0, 0.0)

V_JP = View.fit_points(
    [(131.5, 32.5), (143.0, 39.5)] + [p[2] for p in JP_PINS],
    W=W, H=H, pad_left=0.14, pad_right=0.19, pad_top=0.22, pad_bottom=0.33, min_width_deg=11.8,
).tilted(23.0, -2.0)

V_KYOTO_ZOOM = View.fit_points(
    [(132.8, 33.4), (142.2, 38.4)] + [p[2] for p in JP_PINS],
    W=W, H=H, pad_left=0.15, pad_right=0.20, pad_top=0.22, pad_bottom=0.33, min_width_deg=11.2,
).tilted(24.0, -2.0)

V_CN = View.fit_points(
    [(105.0, 31.0), (124.5, 42.8)] + [p[2] for p in CN_PINS],
    W=W, H=H, pad_left=0.14, pad_right=0.19, pad_top=0.23, pad_bottom=0.33, min_width_deg=22.0,
).tilted(22.0, 2.0)

V_CN_ZOOM = View.fit_points(
    [(108.5, 36.2), (123.5, 42.2)] + [p[2] for p in CN_PINS],
    W=W, H=H, pad_left=0.14, pad_right=0.19, pad_top=0.23, pad_bottom=0.33, min_width_deg=17.0,
).tilted(25.0, 2.0)

V_UK = View.fit_points(
    [(-6.2, 50.0), (2.8, 56.8)] + [p[2] for p in UK_PINS],
    W=W, H=H, pad_left=0.15, pad_right=0.20, pad_top=0.23, pad_bottom=0.34, min_width_deg=11.5,
).tilted(24.0, -2.0)

V_DE = View.fit_points(
    [(5.6, 47.0), (15.0, 54.4)] + [p[2] for p in DE_PINS],
    W=W, H=H, pad_left=0.15, pad_right=0.20, pad_top=0.23, pad_bottom=0.34, min_width_deg=11.5,
).tilted(23.0, 2.0)

V_US = View.fit_points(
    [(-124.5, 30.0), (-68.5, 47.0)] + [p[2] for p in US_PINS],
    W=W, H=H, pad_left=0.14, pad_right=0.20, pad_top=0.24, pad_bottom=0.35, min_width_deg=60.0,
).tilted(20.0, 0.0)

V_CTA = View.at(68.0, 44.0, 126.0, pitch=12.0, bearing=0.0)

# Smooth CameraPath across all 6 countries
CAM = (
    CameraPath(V_HOOK, breathe_amp=0.0022)
    .fly(0.0, 3.8, V_KR, rho=1.08)
    .drift(3.8, 9.25, zoom=1.025)
    .fly(9.25, 10.15, V_JP, rho=1.18)
    .drift(10.15, 12.60, zoom=1.02)
    .fly(12.60, 13.70, V_KYOTO_ZOOM, rho=1.08)
    .fly(15.45, 16.45, V_CN, rho=1.25)
    .fly(19.60, 20.65, V_CN_ZOOM, rho=1.08)
    .fly(21.95, 22.95, V_UK, rho=1.32)
    .drift(22.95, 28.60, zoom=1.02)
    .fly(28.60, 29.50, V_DE, rho=1.18)
    .drift(29.50, 33.75, zoom=1.02)
    .fly(33.75, 34.80, V_US, rho=1.35)
    .drift(34.80, 40.15, zoom=1.02)
    .fly(40.15, 41.30, V_CTA, rho=1.22)
    .punch(T_KAIST, 0.30, 0.96)
    .punch(T_CN_RIVAL, 0.30, 0.95)
    .shake(T_FREE, 0.32, 0.008)
    .punch(T_70T, 0.34, 0.94)
)


def camera(t: float) -> View:
    return CAM(t)


# Item #8 Safe-Zone Framing Verification (all 6 countries & university anchors checked!)
FRAME_CHECKS = [
    (8.6, [(lbl, ll[0], ll[1]) for _, lbl, ll, _, _ in KR_PINS]),
    (12.2, [(lbl, ll[0], ll[1]) for _, lbl, ll, _, _ in JP_PINS]),
    (14.0, [(lbl, ll[0], ll[1]) for _, lbl, ll, _, _ in JP_PINS]),
    (19.5, [(lbl, ll[0], ll[1]) for _, lbl, ll, _, _ in CN_PINS]),
    (25.5, [(lbl, ll[0], ll[1]) for _, lbl, ll, _, _ in UK_PINS]),
    (31.8, [(lbl, ll[0], ll[1]) for _, lbl, ll, _, _ in DE_PINS]),
    (36.8, [(lbl, ll[0], ll[1]) for _, lbl, ll, _, _ in US_PINS]),
]


def _make_world_pins() -> list[assets.WorldPin]:
    pins: list[assets.WorldPin] = []
    # South Korea (visible during Korea & initial flight to Japan, then cleanly fades before clipping left edge)
    for slug, lbl, ll, t_app, _ in KR_PINS:
        pins.append(assets.WorldPin(
            ll[0], ll[1], src=f"{slug}.svg", appear_t=t_app, disappear_t=10.35,
            base_px=126.0, ref_width_deg=V_KR.w * 360.0, min_scale=0.35, max_scale=1.25,
            border_px=10, label=lbl, label_size=28, label_dy=14.0, bob_amp=3.5,
        ))
    # Japan
    for slug, lbl, ll, t_app, _ in JP_PINS:
        pins.append(assets.WorldPin(
            ll[0], ll[1], src=f"{slug}.svg", appear_t=t_app, disappear_t=16.15,
            base_px=126.0, ref_width_deg=V_JP.w * 360.0, min_scale=0.38, max_scale=1.28,
            border_px=10, label=lbl, label_size=28, label_dy=14.0, bob_amp=3.5,
        ))
    # China
    for slug, lbl, ll, t_app, _ in CN_PINS:
        pins.append(assets.WorldPin(
            ll[0], ll[1], src=f"{slug}.svg", appear_t=t_app, disappear_t=22.40,
            base_px=146.0, ref_width_deg=V_CN.w * 360.0, min_scale=0.45, max_scale=1.35,
            border_px=11, label=lbl, label_size=31, label_dy=15.0, bob_amp=4.0,
        ))
    # UK (fades cleanly as we settle on Germany so CAM never clips left edge)
    for slug, lbl, ll, t_app, _ in UK_PINS:
        pins.append(assets.WorldPin(
            ll[0], ll[1], src=f"{slug}.svg", appear_t=t_app, disappear_t=29.35,
            base_px=146.0, ref_width_deg=V_UK.w * 360.0, min_scale=0.40, max_scale=1.30,
            border_px=11, label=lbl, label_size=30, label_dy=15.0, bob_amp=3.5,
        ))
    # Germany
    for slug, lbl, ll, t_app, _ in DE_PINS:
        pins.append(assets.WorldPin(
            ll[0], ll[1], src=f"{slug}.svg", appear_t=t_app, disappear_t=34.30,
            base_px=146.0, ref_width_deg=V_DE.w * 360.0, min_scale=0.45, max_scale=1.30,
            border_px=11, label=lbl, label_size=30, label_dy=15.0, bob_amp=3.5,
        ))
    # USA
    for slug, lbl, ll, t_app, _ in US_PINS:
        pins.append(assets.WorldPin(
            ll[0], ll[1], src=f"{slug}.svg", appear_t=t_app, disappear_t=40.50,
            base_px=142.0, ref_width_deg=V_US.w * 360.0, min_scale=0.45, max_scale=1.30,
            border_px=11, label=lbl, label_size=30, label_dy=15.0, bob_amp=3.5,
        ))
    return pins


WORLD_PINS = _make_world_pins()


def setup() -> dict:
    return {
        "kr": geo.country("South Korea"),
        "jp": geo.country("Japan"),
        "cn": geo.country("China"),
        "uk": geo.country("United Kingdom"),
        "de": geo.country("Germany"),
        "us": geo.country("United States of America"),
        "world_layer": assets.WorldLayer(PDIR, pins=WORLD_PINS),
    }


def _country_header_pill(ctx, text: str, sub: str, alpha: float, accent: str = "#F5BE38") -> None:
    """Clean editorial country identifier inside top safe zone (y=195..270, no progress bar)."""
    if alpha <= 0.01:
        return
    typography.paint_text(
        ctx, text, 540, 212, anchor="center", alpha=alpha,
        family="gmarket_bold", size=54, fill=(255, 255, 255, 255),
        stroke_width=7, stroke_fill=(14, 18, 28, 245), shadow_offset=(0, 5), shadow_blur=10,
    )
    if sub:
        typography.paint_text(
            ctx, sub, 540, 266, anchor="center", alpha=alpha * 0.95,
            family="gmarket_bold", size=30, fill=brand.GOLD_RGBA,
            stroke_width=4, stroke_fill=(14, 18, 28, 235), shadow_offset=(0, 3), shadow_blur=6,
        )


def _draw_leader_lines(fr: Frame, pin_defs: list, t: float, color: str = "#141821") -> None:
    """Crisp dotted leader connectors from real city location to fanned badge position (drawn before 2.5D warp)."""
    ctx = fr.ctx
    for _, _, pin_ll, t_app, city_ll in pin_defs:
        p = E.clamp((t - t_app) / 0.28)
        if p <= 0.01:
            continue
        x0, y0 = fr.pt(*city_ll)
        x1, y1 = fr.pt(*pin_ll)
        ctx.save()
        ctx.set_line_width(3.2)
        ctx.set_dash([7, 6])
        ctx.set_source_rgba(255, 244, 210, 0.85 * p)
        ctx.move_to(x0, y0)
        ctx.line_to(x0 + (x1 - x0) * p, y0 + (y1 - y0) * p)
        ctx.stroke()
        ctx.set_dash([])
        ctx.arc(x0, y0, 6.5, 0, math.tau)
        ctx.set_source_rgba(245, 190, 56, 0.95 * p)
        ctx.fill()
        ctx.restore()


def draw(fr: Frame, s: dict) -> None:
    t = fr.t
    ctx = fr.ctx

    # Era vintage grade ONLY during Oxford 1096 historical flashback (24.75s - 28.65s)
    vintage = E.envelope(t, 24.75, 28.65, fade_in=0.45, fade_out=0.35) * 0.72
    fr.grade_era(vintage=vintage, darken=0.14, desat=0.06)

    # ── 1. ACTIVE COUNTRY WHITEBOARD MASK + FLAG ACCENT + GEO VFX (Flat Mercator Pass) ──
    # South Korea (0.0 - 9.6s)
    a_kr = E.envelope(t, 0.0, 9.7, fade_in=0.3, fade_out=0.4)
    if a_kr > 0.01:
        sr_kr = fr.spotlight(s["kr"], dim_alpha=0.46 * a_kr, glow_color="#FFD44C", border_w=3.2, alpha=a_kr)
        if t < T_KR:
            fr.fill_flag(sr_kr, "kr", alpha=0.86 * a_kr, wipe=E.out_cubic(E.clamp(t / 1.1)), fit_main_ring=True)
            fr.ripple_waves(*SEOUL_LL, t, color="#FFD44C", max_r=140.0, alpha=0.85 * a_kr)
        else:
            wb_p = E.out_cubic(E.clamp((t - T_KR) / 0.45))
            fr.fill_canvas_mask(sr_kr, color="#ECECE6", alpha=0.88 * wb_p * a_kr, border_color="#141821", border_w=3.2, glow_color="#FFD44C")
            fr.fill_flag(sr_kr, "kr", alpha=0.18 * wb_p * a_kr, fit_main_ring=True)
            _draw_leader_lines(fr, KR_PINS, t)
            if t >= T_KAIST:
                fr.ripple_waves(*DAEJEON_LL, t, color="#22D3EE", max_r=115.0, alpha=0.9 * a_kr)

    # Japan (9.4 - 16.0s)
    a_jp = E.envelope(t, 9.4, 16.0, fade_in=0.45, fade_out=0.4)
    if a_jp > 0.01:
        sr_jp = fr.spotlight(s["jp"], dim_alpha=0.46 * a_jp, glow_color="#FF6B6B", border_w=3.0, alpha=a_jp)
        fr.fill_canvas_mask(sr_jp, color="#ECECE6", alpha=0.86 * a_jp, border_color="#141821", border_w=3.0, glow_color="#FF6B6B")
        fr.fill_flag(sr_jp, "jp", alpha=0.20 * a_jp, fit_main_ring=True)
        _draw_leader_lines(fr, JP_PINS, t)
        if t >= T_COSPLAY - 0.2:
            fr.ripple_waves(*KYOTO_LL, t, color="#58A6FF", max_r=110.0, alpha=0.85 * a_jp)

    # China (15.6 - 22.4s)
    a_cn = E.envelope(t, 15.6, 22.4, fade_in=0.45, fade_out=0.4)
    if a_cn > 0.01:
        sr_cn = fr.spotlight(s["cn"], dim_alpha=0.48 * a_cn, glow_color="#FFD44C", border_w=3.0, alpha=a_cn)
        fr.fill_canvas_mask(sr_cn, color="#ECECE6", alpha=0.78 * a_cn, border_color="#141821", border_w=3.0, glow_color="#FFD44C")
        fr.fill_flag(sr_cn, "cn", alpha=0.22 * a_cn, fit_main_ring=True)
        _draw_leader_lines(fr, CN_PINS, t)
        if t >= T_CN_RIVAL - 0.6:
            fr.boundary_sparks(CN_PINS[0][2], CN_PINS[1][2], t, color="#FFE066", count=14, alpha=a_cn)

    # UK (22.1 - 29.0s)
    a_uk = E.envelope(t, 22.1, 29.0, fade_in=0.45, fade_out=0.35)
    if a_uk > 0.01:
        sr_uk = fr.spotlight(s["uk"], dim_alpha=0.48 * a_uk, glow_color="#F5BE38", border_w=3.0, alpha=a_uk)
        fr.fill_canvas_mask(sr_uk, color="#F0ECE1", alpha=0.84 * a_uk, border_color="#141821", border_w=3.0, glow_color="#F5BE38")
        fr.fill_flag(sr_uk, "gb", alpha=0.26 * a_uk, fit_main_ring=True)
        _draw_leader_lines(fr, UK_PINS, t)
        if t >= T_FLEE - 0.5:
            fr.arc(OXFORD_LL, CAMBRIDGE_LL, progress=E.clamp((t - (T_FLEE - 0.5)) / 0.7), color="#D63830", width=6.0, bend=0.38, alpha=a_uk)
            fr.boundary_sparks(OXFORD_LL, CAMBRIDGE_LL, t, color="#FF7B54", count=10, alpha=a_uk)

    # Germany (28.7 - 34.2s)
    a_de = E.envelope(t, 28.7, 34.2, fade_in=0.4, fade_out=0.35)
    if a_de > 0.01:
        sr_de = fr.spotlight(s["de"], dim_alpha=0.46 * a_de, glow_color="#FFD44C", border_w=3.0, alpha=a_de)
        fr.fill_canvas_mask(sr_de, color="#ECECE6", alpha=0.86 * a_de, border_color="#141821", border_w=3.0, glow_color="#FFD44C")
        fr.fill_flag(sr_de, "de", alpha=0.24 * a_de, fit_main_ring=True)
        _draw_leader_lines(fr, DE_PINS, t)
        if t >= T_FREE - 0.2:
            fr.ripple_waves(*MUNICH_LL, t, color="#34D399", max_r=120.0, alpha=0.85 * a_de)

    # USA (33.9 - 40.5s)
    a_us = E.envelope(t, 33.9, 40.5, fade_in=0.45, fade_out=0.4)
    if a_us > 0.01:
        sr_us = fr.spotlight(s["us"], dim_alpha=0.48 * a_us, glow_color="#66B2FF", border_w=3.0, alpha=a_us)
        fr.fill_canvas_mask(sr_us, color="#ECECE6", alpha=0.82 * a_us, border_color="#141821", border_w=3.0, glow_color="#66B2FF")
        fr.fill_flag(sr_us, "us", alpha=0.22 * a_us, fit_main_ring=True)
        _draw_leader_lines(fr, US_PINS, t)
        if t >= T_STANFORD:
            arc_p = E.clamp((t - T_STANFORD) / 0.6)
            fr.arc(HARVARD_LL, STANFORD_LL, progress=arc_p, color="#FFD44C", width=5.5, bend=-0.22, alpha=a_us)
            fr.ripple_waves(*HARVARD_LL, t, color="#FFD44C", max_r=125.0, alpha=0.9 * a_us)

    # Ending CTA subtle spotlight on all 6 countries
    a_cta = E.envelope(t, T_CTA - 0.3, DURATION + 1.0, fade_in=0.5, fade_out=0.1)
    if a_cta > 0.01:
        for key, code in (("kr", "kr"), ("jp", "jp"), ("cn", "cn"), ("uk", "gb"), ("de", "de"), ("us", "us")):
            sr_c = fr.screen_rings(fr.wrap_rings(s[key].merc_rings))
            fr.fill_flag(sr_c, code, alpha=0.85 * a_cta, fit_main_ring=True)
            fr.glow_stroke(sr_c, width=2.8, color="#FFD44C", glow_color="#FFD44C", alpha=a_cta)

    # ── 2. P1 2.5D PERSPECTIVE WARP (Mapledge Tilted Map!) ──
    H_mat = fr.apply_perspective_25d()

    # ── 3. P0 WORLD-SPACE STICKER LAYER (Upright Die-Cut SVG Shields Projected onto 2.5D Map) ──
    s["world_layer"].draw(fr, alpha=1.0 - a_cta, H_mat=H_mat)

    # ── 4. UPRIGHT 2D SPRITES, SPEECH CALLOUTS & INFOGRAPHICS (Projected via project_25d) ──
    # Hook Banner (0.0 - 3.0s) & Big Question (2.7 - 4.25s)
    a_hb = E.envelope(t, 0.0, 3.05, fade_in=0.18, fade_out=0.35)
    if a_hb > 0.01:
        brand.hook_banner(
            ctx, HOOK_LINES[0], HOOK_LINES[1], kicker=HOOK_KICKER,
            W=W, y=420.0, scale=E.out_back(E.clamp(t / 0.32)), alpha=a_hb, t=t,
        )
    a_hq = E.envelope(t, 2.75, 4.30, fade_in=0.2, fade_out=0.25)
    if a_hq > 0.01:
        sprites.hook_question(ctx, 540, 820, scale=1.15, symbol="?!", alpha=a_hq, t=t)

    # Country Clean Editorial Headers (no top bar/pill!)
    if a_kr > 0.01 and t >= T_KR - 0.15:
        _country_header_pill(ctx, "대한민국 TOP 6", "서연고한성 · KAIST", E.envelope(t, T_KR - 0.15, 9.5, 0.25, 0.3))
    if a_jp > 0.01:
        _country_header_pill(ctx, "일본 TOP 4", "도쿄대 · 교토대 · 와세다 · 게이오", E.envelope(t, 9.65, 15.7, 0.25, 0.3))
    if a_cn > 0.01:
        _country_header_pill(ctx, "중국 최강 '청북'", "칭화대 · 베이징대", E.envelope(t, 15.9, 22.1, 0.25, 0.3))
    if a_uk > 0.01:
        _country_header_pill(ctx, "영국 '옥스브리지'", "옥스퍼드 · 케임브리지", E.envelope(t, 22.4, 24.4, 0.25, 0.25))
    if a_de > 0.01:
        _country_header_pill(ctx, "독일 명문 공립대", "뮌헨공대 · 하이델베르크대", E.envelope(t, 28.9, 34.0, 0.25, 0.3))
    if a_us > 0.01:
        _country_header_pill(ctx, "미국 끝판왕", "하버드 · MIT · 스탠퍼드", E.envelope(t, 34.3, 40.2, 0.25, 0.3))

    # Japan: Kyoto cosplay cheering character + speech callout (cleanly positioned below/above Kyoto!)
    a_cos = E.envelope(t, T_COSPLAY - 0.15, 15.65, fade_in=0.22, fade_out=0.3)
    if a_cos > 0.01:
        sprites.person(ctx, 250, 1110, scale=1.22, role="voter", action="cheer", mood="happy", t=t, pop_p=E.clamp((t - T_COSPLAY + 0.15) / 0.35), alpha=a_cos)
        typography.speech_callout(ctx, "졸업식=코스프레?!", 365, 590, pointer="down", size=34, scale=E.out_back(E.clamp((t - T_COSPLAY) / 0.32)), alpha=a_cos, t=t)

    # China: Gaokao 0.03% stat card + rival speech callout
    a_gao = E.envelope(t, T_GAOKAO - 0.1, T_THU + 1.2, fade_in=0.22, fade_out=0.3)
    if a_gao > 0.01:
        infographics.cream_card(
            ctx, 515, 455, "상위 0.03%", "1,300만 명 가오카오 최정점", kicker="중국 입시 난이도",
            width=580, height=152, headline_size=56, accent="#D63830", alpha=a_gao,
            scale=E.out_back(E.clamp((t - T_GAOKAO + 0.1) / 0.32)),
        )
    a_riv = E.envelope(t, T_CN_RIVAL - 0.7, 22.15, fade_in=0.22, fade_out=0.3)
    if a_riv > 0.01:
        bx, by = project_25d(*fr.pt(*BEIJING_LL), H_mat)
        typography.speech_callout(
            ctx, "길 건너 숙명의 라이벌!", max(290.0, min(740.0, bx)), max(480.0, min(980.0, by - 145.0)),
            pointer="down", bg="#FFF8E1", size=33, scale=E.out_back(E.clamp((t - (T_CN_RIVAL - 0.7)) / 0.32)), alpha=a_riv, t=t,
        )

    # UK: P1 Cloud Wipe Era Transition (24.15 - 25.30s) + Transient Year Header "1096년" + Fleeing Professors Callout (fades before meme!)
    if 24.15 <= t <= 25.30:
        transitions.cloud_wipe(fr, progress=(t - 24.15) / 1.15, seed=11)

    a_yr = E.envelope(t, 24.55, 26.70, fade_in=0.22, fade_out=0.25)
    if a_yr > 0.01:
        typography.year_header(ctx, "1096년", y=218.0, alpha=a_yr, scale=E.out_back(E.clamp((t - 24.55) / 0.32)))
        infographics.cream_card(
            ctx, 515, 420, "아즈텍보다 300년↑", "옥스퍼드(1096) vs 아즈텍(1428)", kicker="역사 충격 팩트",
            width=600, height=148, headline_size=48, accent="#002147", alpha=a_yr,
            scale=E.out_back(E.clamp((t - 24.65) / 0.32)),
        )
    a_fl = E.envelope(t, 25.95, 26.82, fade_in=0.18, fade_out=0.18)
    if a_fl > 0.01:
        ox, oy = project_25d(*fr.pt(*OXFORD_LL), H_mat)
        sprites.person(ctx, max(190.0, ox - 85), min(1160.0, oy + 125), scale=1.10, role="voter", action="walk", mood="angry", t=t, alpha=a_fl)
        typography.speech_callout(
            ctx, "싸우고 탈출해서 설립!", max(280.0, min(640.0, ox + 10)), max(560.0, min(1020.0, oy - 115)),
            pointer="down", bg="#FFEBEB", size=32, scale=E.out_back(E.clamp((t - 25.95) / 0.25)), alpha=a_fl, t=t,
        )

    # Germany: Tuition-free editorial stamp + cheering student + callout
    a_fr = E.envelope(t, T_FREE - 0.15, 34.05, fade_in=0.18, fade_out=0.3)
    if a_fr > 0.01:
        infographics.editorial_stamp(
            ctx, 505, 515, "등록금 0원!", progress=E.clamp((t - T_FREE + 0.15) / 0.34),
            color="#15803D", angle_deg=-9.0, alpha=a_fr,
        )
        typography.speech_callout(
            ctx, "세계 톱급인데 무료?!", 510, 1140, pointer="up", bg="#ECFDF5", size=34,
            scale=E.out_back(E.clamp((t - T_FREE) / 0.32)), alpha=a_fr, t=t,
        )
        sprites.person(ctx, 225, 1120, scale=1.18, role="citizen", action="cheer", mood="happy", t=t, alpha=a_fr)

    # USA: Harvard 70조 Endowment Money Stack + Cream Card (clears cleanly before Speed meme at 37.55s!)
    a_70 = E.envelope(t, 36.20, 37.52, fade_in=0.18, fade_out=0.18)
    if a_70 > 0.01:
        sprites.money_stack(ctx, 210, 1125, scale=1.18, count=6, progress=E.clamp((t - 36.20) / 0.45), alpha=a_70, t=t)
        infographics.cream_card(
            ctx, 535, 1120, "기금 70조 원+", "하버드 단독 · 웬만한 나라 예산급", kicker="미국 끝판왕 스케일",
            width=590, height=148, headline_size=50, accent="#A51C30", alpha=a_70,
            scale=E.out_back(E.clamp((t - 36.20) / 0.28)),
        )

    # Ending Debate CTA Card (40.55 - 45.2s)
    if a_cta > 0.01:
        brand.cta_question_card(
            ctx, "전액 장학금이라면 어디로?", option_a="한국·아시아", option_b="영국·독일·미국",
            kicker="6개국 중 댓글로 픽!", W=W, y=1040.0,
            scale=E.out_back(E.clamp((t - (T_CTA - 0.2)) / 0.35)), alpha=a_cta, t=t,
        )

    # ── 5. P0 MAPLEDGE BOTTOM-BAR SUBTITLES (Cleanly separated from center map!) ──
    sub_txt, sub_a, sub_age = timing.active_subtitle_ex(SUBTITLES, t)
    if sub_txt and sub_a > 0.01:
        typography.voiceover_subtitle(
            ctx, sub_txt, alpha=sub_a, W=W, y=1360.0, size=62, age=sub_age,
            highlights=HIGHLIGHTS, max_chars_per_line=13,
            style="bottom_bar", bar_mode="hook" if t < T_HOOK_END else "body",
        )
