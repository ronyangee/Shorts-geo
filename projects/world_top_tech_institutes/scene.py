"""Ep.6 v2: 세계 각국의 카이스트는 어딜까 6개국 투어 (한국 4대 과기원 → 일본 도쿄과학대·도호쿠대 → 인도 IIT → [구름 전환] 스위스 ETH → 프랑스 에콜 폴리테크니크 → 미국 MIT·칼텍).

Style Overrides (docs/STYLE_GUIDE.md v2.2):
- Full-bleed 0px-margin 2.5D tilted perspective (`apply_perspective_25d`) + vibrant animated border-trace & wavefront flag painting.
- 11 REAL official science/tech university logos mounted on crisp glossy white medallions (`WorldLayer`), boxless `Gmarket Sans Bold` kinetic subtitles,
  2 REAL scene photo inset cards (Albert Einstein at blackboard + École Polytechnique Bastille Day Napoleon bicorne parade),
  billowing `cloud_wipe` on the Asia→West intercontinental jump (India→Switzerland), 1794 vintage flashback, and 2 verified text-free GIPHY reaction memes + Meme SFX.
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
MUSIC = ("tension", -19.5)
DURATION = 54.80

# Exact word-locked beat timestamps from Whisper alignment
T_KR = WDS.at("먼저 한국")
T_KAIST = WDS.at("카이스트를")
T_GIST = WDS.at("지스트")
T_DGIST = WDS.at("디지스트")
T_UNIST = WDS.at("유니스트까지")

T_JP = WDS.at("일본은")
T_JP_2024 = WDS.at("2024년")
T_SCITOKYO = WDS.at("도쿄과학대학과")
T_TOHOKU = WDS.at("도호쿠대학이")

T_IN = WDS.at("인도는")
T_IIT = WDS.at("인도공과대학교")
T_IIT_140M = WDS.at("140만")
T_IIT_1PCT = WDS.at("1퍼센트")
T_GOOGLE = WDS.at("구글")

T_CH = WDS.at("스위스는")
T_EINSTEIN = WDS.at("아인슈타인의")
T_ETH = WDS.at("ETH")
T_NOBEL22 = WDS.at("22명을")

T_FR = WDS.at("프랑스는")
T_POLY = WDS.at("에콜")
T_DEFENSE = WDS.at("국방부")
T_SALARY = WDS.at("월급을")
T_NAPOLEON = WDS.at("나폴레옹")

T_US = WDS.at("미국은")
T_MIT = WDS.at("MIT와")
T_CALTECH = WDS.at("칼텍!")
T_CALTECH_1K = WDS.at("천")
T_NOBEL40 = WDS.at("40명")

T_CTA = WDS.at("이공계", 2)

# 3-in-1 Hook metadata (QA gate item #2)
HOOK_KICKER = "세계 이공계 최강 지도"
HOOK_LINES = ("카이스트 · 4대 과기원", "세계 각국의 카이스트는?")

# Auto-built 2-4 word boxless kinetic subtitles synchronized to Gemini TTS
SUBTITLES = WDS.build_subtitles(max_words=4, max_chars=13)
HIGHLIGHTS = {
    "카이스트": brand.GOLD_RGBA,
    "과학기술원": brand.GOLD_RGBA,
    "지스트": brand.GOLD_RGBA,
    "디지스트": brand.GOLD_RGBA,
    "유니스트": brand.GOLD_RGBA,
    "2024년": brand.GOLD_RGBA,
    "도쿄과학대학": brand.GOLD_RGBA,
    "도호쿠대학": brand.GOLD_RGBA,
    "인도공과대학교": brand.GOLD_RGBA,
    "IIT": brand.GOLD_RGBA,
    "140만": brand.CRIMSON_RGBA,
    "1퍼센트": brand.CRIMSON_RGBA,
    "아인슈타인": brand.GOLD_RGBA,
    "ETH": brand.GOLD_RGBA,
    "22명": brand.CRIMSON_RGBA,
    "폴리테크니크": brand.GOLD_RGBA,
    "월급": brand.CRIMSON_RGBA,
    "나폴레옹": brand.GOLD_RGBA,
    "MIT": brand.GOLD_RGBA,
    "칼텍": brand.GOLD_RGBA,
    "40명": brand.CRIMSON_RGBA,
}

# Real visually verified text-free GIPHY reaction memes (8.7% total <= 20%, <= 3.5s/clip)
MEMES = [
    dict(
        at=25.80,
        duration=2.40,
        src="giphy_RUciiUqoEqWaM3dBGP_speed_i_cant_believe_it_gif.mp4",
        mode="pip",
        position="top_right",
        top_text="140만명 지원에",
        bottom_text="합격률 1% 미만ㄷㄷ",
        sfx=[("what", 0.0), ("vine_boom", 0.16)],
    ),
    dict(
        at=47.75,
        duration=2.35,
        src="giphy_Tp0DoOS8C7eBG_blown_gif.mp4",
        mode="pip",
        position="top_right",
        top_text="학부생 1,000명에",
        bottom_text="노벨상 40명 돌파ㄷㄷ",
        sfx=[("bwek", 0.0), ("vine_boom", 0.15)],
    ),
]

# Tactile SFX timeline (meme SFX auto-wired from MEMES above)
SFX = [
    (0.05, "boom", {"gain": 0.68}),
    (T_KAIST, "pop", {"f0": 490.0, "gain": 0.50}),
    (T_GIST, "pop", {"f0": 540.0, "gain": 0.50}),
    (T_DGIST, "pop", {"f0": 590.0, "gain": 0.50}),
    (T_UNIST, "pop", {"f0": 640.0, "gain": 0.50}),
    (12.00, "whoosh", {"dur": 0.85, "gain": 0.48}),
    (T_SCITOKYO, "pop", {"f0": 520.0, "gain": 0.50}),
    (T_TOHOKU, "pop", {"f0": 590.0, "gain": 0.50}),
    (18.25, "whoosh", {"dur": 0.90, "gain": 0.50}),
    (T_IIT, "pop", {"f0": 520.0, "gain": 0.52}),
    (T_IIT_140M, "thump", {"gain": 0.58}),
    (28.42, "riser", {"dur": 0.70, "gain": 0.42}),
    (28.55, "whoosh", {"dur": 0.95, "gain": 0.56}),
    (T_ETH, "pop", {"f0": 550.0, "gain": 0.52}),
    (T_NOBEL22, "ding", {"gain": 0.52}),
    (35.80, "whoosh", {"dur": 0.80, "gain": 0.48}),
    (36.05, "riser", {"dur": 0.85, "gain": 0.44}),
    (T_POLY, "pop", {"f0": 540.0, "gain": 0.50}),
    (T_SALARY, "gavel", {"gain": 0.60}),
    (T_NAPOLEON, "boing", {"gain": 0.54}),
    (43.45, "whoosh", {"dur": 0.95, "gain": 0.52}),
    (T_MIT, "pop", {"f0": 520.0, "gain": 0.52}),
    (T_CALTECH, "pop", {"f0": 600.0, "gain": 0.52}),
    (T_CALTECH_1K, "click", {"gain": 0.46}),
    (T_CTA, "ding", {"gain": 0.48}),
]

# Geographic coordinates & fanned official-logo anchors (zero collision, 100% inside Safe Zone)
DAEJEON_LL = (127.36, 36.37)
GWANGJU_LL = (126.84, 35.23)
DAEGU_LL = (128.46, 35.70)
ULSAN_LL = (129.19, 35.57)
KR_PINS = [
    ("kaist", "KAIST (대전)", (126.10, 38.05), T_KAIST, DAEJEON_LL),
    ("gist", "GIST (광주)", (125.95, 35.65), T_GIST, GWANGJU_LL),
    ("dgist", "DGIST (대구)", (128.35, 37.85), T_DGIST, DAEGU_LL),
    ("unist", "UNIST (울산)", (129.10, 35.45), T_UNIST, ULSAN_LL),
]

TOKYO_LL = (139.69, 35.68)
SENDAI_LL = (140.87, 38.26)
JP_PINS = [
    ("sciencetokyo", "도쿄과학대학", (136.55, 34.80), T_SCITOKYO, TOKYO_LL),
    ("tohoku", "도호쿠대학", (141.25, 38.70), T_TOHOKU, SENDAI_LL),
]

MUMBAI_LL = (72.91, 19.13)
IN_PINS = [
    ("iit", "인도공과대 (IIT)", (78.50, 22.80), T_IIT, MUMBAI_LL),
]

ZURICH_LL = (8.55, 47.38)
CH_PINS = [
    ("eth", "ETH 취리히", (8.35, 47.45), T_ETH, ZURICH_LL),
]

PALAISEAU_LL = (2.21, 48.71)
FR_PINS = [
    ("polytechnique", "에콜 폴리테크니크", (2.21, 48.75), T_POLY, PALAISEAU_LL),
]

MIT_LL = (-71.09, 42.36)
CALTECH_LL = (-118.12, 34.14)
US_PINS = [
    ("mit", "MIT", (-81.50, 42.80), T_MIT, MIT_LL),
    ("caltech", "칼텍 (Caltech)", (-114.80, 36.60), T_CALTECH, CALTECH_LL),
]

# Auto-framed Views via View.fit_points + Full-Bleed 2.5D Pitch (ZERO black borders!)
V_HOOK = View.at(127.6, 36.6, 22.0, pitch=16.0)
V_KR = View.fit_points(
    [(124.8, 34.3), (129.9, 39.2)] + [p[2] for p in KR_PINS],
    W=W, H=H, pad_left=0.14, pad_right=0.19, pad_top=0.22, pad_bottom=0.33, min_width_deg=7.2,
).tilted(20.0, 0.0)

V_JP = View.fit_points(
    [(132.0, 32.5), (143.5, 40.5)] + [p[2] for p in JP_PINS],
    W=W, H=H, pad_left=0.14, pad_right=0.19, pad_top=0.22, pad_bottom=0.33, min_width_deg=12.2,
).tilted(21.0, -1.5)

V_IN = View.fit_points(
    [(68.5, 8.5), (94.0, 34.0)] + [p[2] for p in IN_PINS],
    W=W, H=H, pad_left=0.14, pad_right=0.20, pad_top=0.23, pad_bottom=0.35, min_width_deg=29.0,
).tilted(19.0, 1.2)

V_CH = View.fit_points(
    [(5.8, 45.7), (10.6, 47.9)] + [p[2] for p in CH_PINS],
    W=W, H=H, pad_left=0.16, pad_right=0.20, pad_top=0.24, pad_bottom=0.35, min_width_deg=7.2,
).tilted(21.0, -1.0)

V_FR = View.fit_points(
    [(-4.8, 42.5), (8.2, 51.2)] + [p[2] for p in FR_PINS],
    W=W, H=H, pad_left=0.15, pad_right=0.20, pad_top=0.23, pad_bottom=0.34, min_width_deg=15.0,
).tilted(21.0, 1.5)

V_US = View.fit_points(
    [(-124.0, 30.0), (-68.5, 47.0)] + [p[2] for p in US_PINS],
    W=W, H=H, pad_left=0.14, pad_right=0.20, pad_top=0.24, pad_bottom=0.35, min_width_deg=59.0,
).tilted(18.0, 0.0)

V_CTA = View.at(68.0, 40.0, 128.0, pitch=12.0, bearing=0.0)

CAM = (
    CameraPath(V_HOOK, breathe_amp=0.0022)
    .fly(0.0, 4.35, V_KR, rho=1.08)
    .drift(4.35, 12.00, zoom=1.025)
    .fly(12.00, 13.00, V_JP, rho=1.18)
    .drift(13.00, 18.25, zoom=1.025)
    .fly(18.25, 19.35, V_IN, rho=1.28)
    .drift(19.35, 28.55, zoom=1.025)
    .fly(28.55, 29.60, V_CH, rho=1.30)
    .drift(29.60, 35.80, zoom=1.02)
    .fly(35.80, 36.65, V_FR, rho=1.18)
    .drift(36.65, 43.45, zoom=1.025)
    .fly(43.45, 44.50, V_US, rho=1.35)
    .drift(44.50, 50.05, zoom=1.02)
    .fly(50.05, 51.20, V_CTA, rho=1.22)
    .punch(T_UNIST, 0.28, 0.96)
    .punch(T_IIT_140M, 0.30, 0.95)
    .punch(T_NOBEL22, 0.30, 0.95)
    .shake(T_SALARY, 0.30, 0.008)
)


def camera(t: float) -> View:
    return CAM(t)


# Item #8 Safe-Zone Framing Verification (all 6 countries & 11 tech institutes verified!)
FRAME_CHECKS = [
    (10.5, [(lbl, ll[0], ll[1]) for _, lbl, ll, _, _ in KR_PINS]),
    (17.2, [(lbl, ll[0], ll[1]) for _, lbl, ll, _, _ in JP_PINS]),
    (23.5, [(lbl, ll[0], ll[1]) for _, lbl, ll, _, _ in IN_PINS]),
    (32.5, [(lbl, ll[0], ll[1]) for _, lbl, ll, _, _ in CH_PINS]),
    (39.0, [(lbl, ll[0], ll[1]) for _, lbl, ll, _, _ in FR_PINS]),
    (46.2, [(lbl, ll[0], ll[1]) for _, lbl, ll, _, _ in US_PINS]),
]


def _make_world_pins() -> list[assets.WorldPin]:
    """All 11 REAL official science/tech university emblems mounted on crisp glossy white medallions."""
    pins: list[assets.WorldPin] = []
    for slug, lbl, ll, t_app, _ in KR_PINS:
        pins.append(assets.WorldPin(
            ll[0], ll[1], src=f"{slug}_sticker.png", appear_t=t_app, disappear_t=12.60,
            base_px=156.0, ref_width_deg=V_KR.w * 360.0, min_scale=0.40, max_scale=1.28,
            sticker=False, label=lbl, label_size=26, label_dy=10.0, bob_amp=3.5,
        ))
    for slug, lbl, ll, t_app, _ in JP_PINS:
        pins.append(assets.WorldPin(
            ll[0], ll[1], src=f"{slug}_sticker.png", appear_t=t_app, disappear_t=18.85,
            base_px=174.0, ref_width_deg=V_JP.w * 360.0, min_scale=0.42, max_scale=1.30,
            sticker=False, label=lbl, label_size=29, label_dy=12.0, bob_amp=3.6,
        ))
    for slug, lbl, ll, t_app, _ in IN_PINS:
        pins.append(assets.WorldPin(
            ll[0], ll[1], src=f"{slug}_sticker.png", appear_t=t_app, disappear_t=29.10,
            base_px=196.0, ref_width_deg=V_IN.w * 360.0, min_scale=0.45, max_scale=1.35,
            sticker=False, label=lbl, label_size=31, label_dy=12.0, bob_amp=3.8,
        ))
    for slug, lbl, ll, t_app, _ in CH_PINS:
        pins.append(assets.WorldPin(
            ll[0], ll[1], src=f"{slug}_sticker.png", appear_t=t_app, disappear_t=36.30,
            base_px=196.0, ref_width_deg=V_CH.w * 360.0, min_scale=0.45, max_scale=1.35,
            sticker=False, label=lbl, label_size=31, label_dy=12.0, bob_amp=3.8,
        ))
    for slug, lbl, ll, t_app, _ in FR_PINS:
        pins.append(assets.WorldPin(
            ll[0], ll[1], src=f"{slug}_sticker.png", appear_t=t_app, disappear_t=43.95,
            base_px=190.0, ref_width_deg=V_FR.w * 360.0, min_scale=0.45, max_scale=1.32,
            sticker=False, label=lbl, label_size=30, label_dy=12.0, bob_amp=3.8,
        ))
    for slug, lbl, ll, t_app, _ in US_PINS:
        pins.append(assets.WorldPin(
            ll[0], ll[1], src=f"{slug}_sticker.png", appear_t=t_app, disappear_t=50.55,
            base_px=182.0, ref_width_deg=V_US.w * 360.0, min_scale=0.45, max_scale=1.32,
            sticker=False, label=lbl, label_size=30, label_dy=12.0, bob_amp=3.8,
        ))
    return pins


WORLD_PINS = _make_world_pins()


def setup() -> dict:
    einstein_path = os.path.join(CUTOUTS_DIR, "einstein_eth_real.png")
    parade_path = os.path.join(CUTOUTS_DIR, "polytechnique_parade_real.png")
    return {
        "kr": geo.country("South Korea"),
        "jp": geo.country("Japan"),
        "in": geo.country("India"),
        "ch": geo.country("Switzerland"),
        "fr": geo.country("France"),
        "us": geo.country("United States of America"),
        "world_layer": assets.WorldLayer(PDIR, pins=WORLD_PINS),
        "einstein_photo": assets.load_asset_surface(einstein_path, max_size=640, sticker=False)
        if os.path.exists(einstein_path) else None,
        "parade_photo": assets.load_asset_surface(parade_path, max_size=640, sticker=False)
        if os.path.exists(parade_path) else None,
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

    # Subtle vintage grade during France 1794 Napoleon-era military founding (36.25s - 39.20s)
    vintage = E.envelope(t, 36.25, 39.20, fade_in=0.40, fade_out=0.35) * 0.58
    fr.grade_era(vintage=vintage, darken=0.12, desat=0.04)

    # ── 1. VIVID ANIMATED COUNTRY PAINTING + FLIGHT ARCS + GEO VFX (Flat Mercator Pass) ──
    if 11.90 <= t <= 13.40:
        fr.arc(DAEJEON_LL, TOKYO_LL, progress=E.out_cubic(E.clamp((t - 11.90) / 0.85)), color="#FFD44C", width=5.5, bend=-0.25, dash=[12, 8], alpha=E.envelope(t, 11.90, 13.40, 0.15, 0.35))
    if 18.15 <= t <= 19.75:
        fr.arc(SENDAI_LL, MUMBAI_LL, progress=E.out_cubic(E.clamp((t - 18.15) / 0.95)), color="#FFD44C", width=5.5, bend=0.22, dash=[12, 8], alpha=E.envelope(t, 18.15, 19.75, 0.15, 0.35))
    if 28.45 <= t <= 30.00:
        fr.arc(MUMBAI_LL, ZURICH_LL, progress=E.out_cubic(E.clamp((t - 28.45) / 0.95)), color="#FFD44C", width=5.5, bend=0.18, dash=[12, 8], alpha=E.envelope(t, 28.45, 30.00, 0.15, 0.35))
    if 35.70 <= t <= 37.00:
        fr.arc(ZURICH_LL, PALAISEAU_LL, progress=E.out_cubic(E.clamp((t - 35.70) / 0.78)), color="#FFD44C", width=5.5, bend=-0.22, dash=[12, 8], alpha=E.envelope(t, 35.70, 37.00, 0.15, 0.35))
    if 43.35 <= t <= 44.90:
        fr.arc(PALAISEAU_LL, MIT_LL, progress=E.out_cubic(E.clamp((t - 43.35) / 0.95)), color="#FFD44C", width=5.5, bend=0.20, dash=[12, 8], alpha=E.envelope(t, 43.35, 44.90, 0.15, 0.35))

    # 1. South Korea (0.0 - 12.45s): 4대 과학기술원!
    a_kr = E.envelope(t, 0.0, 12.45, fade_in=0.25, fade_out=0.4)
    if a_kr > 0.01:
        _paint_country_vivid(fr, s["kr"], "kr", t, 0.05, a_kr, glow_color="#22D3EE", flag_alpha=0.88)
        if t < T_KR:
            fr.ripple_waves(*DAEJEON_LL, t, color="#22D3EE", max_r=150.0, alpha=0.85 * a_kr)
        else:
            _draw_leader_lines(fr, KR_PINS, t)
            if t >= T_UNIST:
                fr.ripple_waves(*DAEJEON_LL, t, color="#22D3EE", max_r=130.0, alpha=0.92 * a_kr)

    # 2. Japan (12.15 - 18.70s): Science Tokyo + Tohoku
    a_jp = E.envelope(t, 12.15, 18.70, fade_in=0.4, fade_out=0.4)
    if a_jp > 0.01:
        _paint_country_vivid(fr, s["jp"], "jp", t, 12.35, a_jp, glow_color="#FF5A5F", flag_alpha=0.86)
        _draw_leader_lines(fr, JP_PINS, t)
        if t >= T_TOHOKU:
            fr.ripple_waves(*SENDAI_LL, t, color="#A855F7", max_r=125.0, alpha=0.90 * a_jp)

    # 3. India (18.40 - 29.00s): IIT
    a_in = E.envelope(t, 18.40, 29.00, fade_in=0.4, fade_out=0.4)
    if a_in > 0.01:
        _paint_country_vivid(fr, s["in"], "in", t, 18.60, a_in, glow_color="#FF9933", flag_alpha=0.85)
        _draw_leader_lines(fr, IN_PINS, t)
        if t >= T_IIT_140M:
            fr.ripple_waves(*MUMBAI_LL, t, color="#FFD44C", max_r=135.0, alpha=0.92 * a_in)

    # 4. Switzerland (28.70 - 36.20s): ETH Zürich
    a_ch = E.envelope(t, 28.70, 36.20, fade_in=0.4, fade_out=0.35)
    if a_ch > 0.01:
        _paint_country_vivid(fr, s["ch"], "ch", t, 28.90, a_ch, glow_color="#FF5A5F", flag_alpha=0.88)
        _draw_leader_lines(fr, CH_PINS, t)
        if t >= T_NOBEL22 - 0.3:
            fr.ripple_waves(*ZURICH_LL, t, color="#FFD44C", max_r=135.0, alpha=0.92 * a_ch)

    # 5. France (35.95 - 43.90s): École Polytechnique
    a_fr = E.envelope(t, 35.95, 43.90, fade_in=0.35, fade_out=0.35)
    if a_fr > 0.01:
        _paint_country_vivid(fr, s["fr"], "fr", t, 36.15, a_fr, glow_color="#60A5FA", flag_alpha=0.86)
        _draw_leader_lines(fr, FR_PINS, t)
        if t >= T_SALARY:
            fr.ripple_waves(*PALAISEAU_LL, t, color="#34D399", max_r=130.0, alpha=0.90 * a_fr)

    # 6. USA (43.65 - 50.50s): MIT + Caltech
    a_us = E.envelope(t, 43.65, 50.50, fade_in=0.4, fade_out=0.4)
    if a_us > 0.01:
        _paint_country_vivid(fr, s["us"], "us", t, 43.85, a_us, glow_color="#66B2FF", flag_alpha=0.86)
        _draw_leader_lines(fr, US_PINS, t)
        if t >= T_CALTECH:
            arc_p = E.out_cubic(E.clamp((t - T_CALTECH) / 0.6))
            fr.arc(MIT_LL, CALTECH_LL, progress=arc_p, color="#FFD44C", width=6.0, bend=-0.22, alpha=a_us)
            fr.ripple_waves(*CALTECH_LL, t, color="#F97316", max_r=135.0, alpha=0.92 * a_us)

    # Ending CTA: All 6 countries illuminated in vivid flags
    a_cta = E.envelope(t, T_CTA - 0.25, DURATION + 1.0, fade_in=0.5, fade_out=0.1)
    if a_cta > 0.01:
        for key, code in (("kr", "kr"), ("jp", "jp"), ("in", "in"), ("ch", "ch"), ("fr", "fr"), ("us", "us")):
            sr_c = fr.screen_rings(fr.wrap_rings(s[key].merc_rings))
            fr.fill_flag(sr_c, code, alpha=0.90 * a_cta, fit_main_ring=True)
            fr.glow_stroke(sr_c, width=3.0, color="#FFD44C", glow_color="#FFD44C", alpha=a_cta)

    # ── 2. FULL-BLEED 2.5D PERSPECTIVE WARP (0px BLACK MARGINS!) ──
    H_mat = fr.apply_perspective_25d()

    # ── 3. WORLD-SPACE OFFICIAL UNIVERSITY LOGO MEDALLIONS ──
    s["world_layer"].draw(fr, alpha=1.0 - a_cta, H_mat=H_mat)

    # ── 4. UPRIGHT THEMED CHARACTERS, REAL SCENE PHOTOS & INFOGRAPHICS ──
    # Hook Banner (0.0 - 3.20s) & Big Question (2.85 - 4.35s)
    a_hb = E.envelope(t, 0.0, 3.20, fade_in=0.18, fade_out=0.35)
    if a_hb > 0.01:
        brand.hook_banner(
            ctx, HOOK_LINES[0], HOOK_LINES[1], kicker=HOOK_KICKER,
            W=W, y=410.0, scale=E.out_back(E.clamp(t / 0.32)), alpha=a_hb, t=t,
        )
    a_hq = E.envelope(t, 2.85, 4.35, fade_in=0.2, fade_out=0.25)
    if a_hq > 0.01:
        sprites.hook_question(ctx, 540, 820, scale=1.20, symbol="?!", alpha=a_hq, t=t)

    # Clean Editorial Country Headers (boxless bold typography inside top safe zone)
    if a_kr > 0.01 and t >= T_KR - 0.15:
        _country_header(ctx, "대한민국 4대 과기원", "KAIST · GIST · DGIST · UNIST", E.envelope(t, T_KR - 0.15, 12.15, 0.25, 0.3))
    if a_jp > 0.01:
        _country_header(ctx, "일본 이공계 TOP 2", "도쿄과학대학 · 도호쿠대학", E.envelope(t, 14.25, 18.40, 0.25, 0.3))
    if a_in > 0.01:
        _country_header(ctx, "인도 입시 최강", "인도공과대학교 (IIT)", E.envelope(t, 18.70, 28.65, 0.25, 0.3))
    if a_ch > 0.01:
        _country_header(ctx, "스위스 유럽 1위 공대", "ETH 취리히", E.envelope(t, 29.00, 35.85, 0.25, 0.3))
    if a_fr > 0.01:
        _country_header(ctx, "프랑스 엘리트 공대", "에콜 폴리테크니크", E.envelope(t, 38.25, 43.55, 0.25, 0.3))
    if a_us > 0.01:
        _country_header(ctx, "미국 공대 끝판왕", "MIT · 칼텍 (Caltech)", E.envelope(t, 43.95, 50.15, 0.25, 0.3))

    # Korea: Cheering STEM graduate celebrating 4대 과학기술원 (clear of GIST medallion)
    a_kgrad = E.envelope(t, T_UNIST - 0.1, 12.05, fade_in=0.2, fade_out=0.25)
    if a_kgrad > 0.01:
        sprites.person(ctx, 160, 1185, scale=1.34, role="graduate", action="cheer", mood="happy", t=t, pop_p=E.clamp((t - (T_UNIST - 0.1)) / 0.35), alpha=a_kgrad)

    # Japan: Transient "2024년" year header + Science Tokyo merger card + Tohoku callout
    a_jp24 = E.envelope(t, T_JP_2024 - 0.1, 14.35, fade_in=0.20, fade_out=0.25)
    if a_jp24 > 0.01:
        typography.year_header(ctx, "2024년", y=218.0, alpha=a_jp24, scale=E.out_back(E.clamp((t - T_JP_2024 + 0.1) / 0.30)))
    a_jpc = E.envelope(t, T_SCITOKYO - 0.1, T_TOHOKU - 0.1, fade_in=0.20, fade_out=0.22)
    if a_jpc > 0.01:
        infographics.cream_card(
            ctx, 520, 1110, "도쿄공대·의치대 통합", "2024년 도쿄과학대학 탄생", kicker="일본 공대 지각변동",
            width=640, height=148, headline_size=39, accent="#1D4ED8", alpha=a_jpc,
            scale=E.out_back(E.clamp((t - T_SCITOKYO + 0.1) / 0.30)),
        )
    a_toh = E.envelope(t, T_TOHOKU - 0.1, 18.35, fade_in=0.18, fade_out=0.22)
    if a_toh > 0.01:
        typography.speech_callout(
            ctx, "공학·재료 연구 최강!", 505, 1125, pointer="up", bg="#F3E8FF", size=34,
            scale=E.out_back(E.clamp((t - T_TOHOKU + 0.1) / 0.28)), alpha=a_toh, t=t,
        )

    # India: IIT 1.4M applicants / <1% acceptance card (clears cleanly before Speed meme at 25.80s!)
    a_inc = E.envelope(t, T_IIT_140M - 0.2, 25.75, fade_in=0.20, fade_out=0.20)
    if a_inc > 0.01:
        infographics.cream_card(
            ctx, 520, 455, "140만 지원 · 합격 <1%", "구글 CEO 순다르 피차이 배출", kicker="세계 최강 입시 관문",
            width=640, height=150, headline_size=40, accent="#D63830", alpha=a_inc,
            scale=E.out_back(E.clamp((t - T_IIT_140M + 0.2) / 0.30)),
        )

    # Asia -> West (India -> Switzerland) Intercontinental Cloud Fly-Through (28.48 - 29.66s, peak at 29.07s)
    if 28.48 <= t <= 29.66:
        transitions.cloud_wipe(fr, progress=(t - 28.48) / 1.18, seed=29, direction="left_to_right")

    # Switzerland: REAL Albert Einstein photo inset card + 22 Nobel laureates stat card!
    a_ein = E.envelope(t, T_ETH - 0.1, 35.85, fade_in=0.22, fade_out=0.30)
    if a_ein > 0.01:
        pop_e = E.out_back(E.clamp((t - (T_ETH - 0.1)) / 0.34))
        _draw_photo_card(
            ctx, s.get("einstein_photo"), cx=540.0, cy=1085.0, box_w=420.0, box_h=286.0,
            caption="아인슈타인 모교 · ETH", scale=pop_e, alpha=a_ein, crop_y_bias=0.18,
        )
        sprites.person(ctx, 195, 1175, scale=1.46, role="professor", action="cheer", mood="happy", t=t, pop_p=E.clamp((t - T_ETH + 0.1) / 0.35), alpha=a_ein)
    a_nob22 = E.envelope(t, T_NOBEL22 - 0.55, 35.85, fade_in=0.20, fade_out=0.25)
    if a_nob22 > 0.01:
        infographics.cream_card(
            ctx, 515, 455, "노벨상 22명 배출", "유럽 부동의 1위 공과대학", kicker="ETH 취리히",
            width=610, height=148, headline_size=46, accent="#B91C1C", alpha=a_nob22,
            scale=E.out_back(E.clamp((t - (T_NOBEL22 - 0.55)) / 0.30)),
        )

    # France: Vintage VHS Rewind Transition (36.05 - 36.85s) + Transient "1794년" + Salary stamp + REAL Napoleon bicorne parade photo!
    if 36.05 <= t <= 36.85:
        transitions.vhs_fast_forward(fr, progress=(t - 36.05) / 0.80, direction="rewind", intensity=0.82)

    a_yrfr = E.envelope(t, 36.35, 38.30, fade_in=0.20, fade_out=0.25)
    if a_yrfr > 0.01:
        typography.year_header(ctx, "1794년", y=218.0, alpha=a_yrfr, scale=E.out_back(E.clamp((t - 36.35) / 0.30)))

    a_sal = E.envelope(t, T_DEFENSE - 0.05, 40.65, fade_in=0.18, fade_out=0.22)
    if a_sal > 0.01:
        infographics.editorial_stamp(
            ctx, 505, 495, "국방부 월급 지급!", progress=E.clamp((t - T_DEFENSE + 0.05) / 0.35),
            color="#15803D", angle_deg=-8.0, alpha=a_sal,
        )
        sprites.money_stack(ctx, 210, 1130, scale=1.18, count=5, progress=E.clamp((t - T_SALARY + 0.4) / 0.45), alpha=a_sal, t=t)

    a_par = E.envelope(t, T_NAPOLEON - 0.65, 43.55, fade_in=0.22, fade_out=0.28)
    if a_par > 0.01:
        pop_p = E.out_back(E.clamp((t - (T_NAPOLEON - 0.65)) / 0.32))
        _draw_photo_card(
            ctx, s.get("parade_photo"), cx=535.0, cy=1085.0, box_w=460.0, box_h=274.0,
            caption="실제 나폴레옹 모자 행진", scale=pop_p, alpha=a_par, crop_y_bias=0.35,
        )
        sprites.person(ctx, 185, 1175, scale=1.46, role="graduate", action="cheer", mood="happy", t=t, pop_p=E.clamp((t - (T_NAPOLEON - 0.65)) / 0.35), alpha=a_par)
        typography.speech_callout(
            ctx, "이각모+칼 차고 행진?!", 460, 480, pointer="down", bg="#FFF8E1", size=34,
            scale=E.out_back(E.clamp((t - T_NAPOLEON + 0.3) / 0.28)), alpha=a_par, t=t,
        )

    # USA: Caltech 1,000 undergrads -> 40+ Nobel laureates stat card (clears cleanly before Galaxy Brain meme at 47.75s!)
    a_uscard = E.envelope(t, T_CALTECH_1K - 0.70, 47.70, fade_in=0.18, fade_out=0.18)
    if a_uscard > 0.01:
        infographics.cream_card(
            ctx, 520, 1110, "학부 1천명 · 노벨 40+", "칼텍 · MIT 세계 최강 이공계", kicker="미국 끝판왕 밀도",
            width=640, height=148, headline_size=40, accent="#A51C30", alpha=a_uscard,
            scale=E.out_back(E.clamp((t - (T_CALTECH_1K - 0.70)) / 0.28)),
        )

    # Ending Debate CTA Card (50.15 - 54.80s)
    if a_cta > 0.01:
        brand.cta_question_card(
            ctx, "이공계 천재라면 어디로?", option_a="KAIST·일본·인도", option_b="ETH·프랑스·미국",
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
