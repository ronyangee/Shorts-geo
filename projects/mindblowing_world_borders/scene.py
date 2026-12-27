"""Ep.8 (GOATED Showcase): 지도 보다가 뇌 정지 오는 세계 미친 국경선 TOP 4
(Atlas Shorts v3.0 풀스택 시그니처 에피소드 — 6종 채널 마스코트 · 2D 일러스트 · 움직이는 이모지 ·
 실제 현지 사진 2종 · 텍스트 프리 GIPHY 밈 2종 · 대륙 횡단 구름 전환 · 2.5D 풀블리드 국기 폴리곤).

Style Overrides (docs/STYLE_GUIDE.md v3.0):
- Full-bleed 0px-margin 2.5D tilted perspective (`apply_perspective_25d`) + vibrant border-trace & wavefront flag painting.
- Antimeridian-safe Bering Strait Chukotka/Alaska ring splitting & Metropolitan France / French Guiana polygon splitting.
- Context-matched v3.0 Mascot Sticker Pack (`mindblown`, `shrug`, `detective`, `thinking`, `shocked`, `pointing`) — zero repetitive jumping!
- Animated v3.0 editorial illustrations (`compass`, `snowflake`, `airplane`, `warning`, `crown`) & 2D reaction emojis (`question`, `mindblown`, `laugh_cry`, `shock`, `skull`).
- Real verified Wikimedia photos (Baarle `B|NL` border pavement + Diomede Islands 3.8km view) + 2 text-free GIPHY memes (Tim & Eric Mind Blown + Confused Math Lady).
- Boxless 70px Gmarket Sans Bold kinetic subtitles (`style="kinetic"`), clean top safe zone (no progress bar / chapter pills).
"""
from __future__ import annotations

import math
import os

from engine import assets, brand, ease as E, emojis, geo, illustrations, infographics, sprites, timing, transitions, typography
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
MUSIC = ("mystery", -16.5)
DURATION = 52.80

# Exact word-locked beat timestamps from Whisper alignment
T_HOOK_99 = WDS.at("마지막 1위는")
T_BAARLE = WDS.at("4위")
T_BAARLE_22 = WDS.at("22조각")
T_BAARLE_7 = WDS.at("7조각이나")
T_BAARLE_CAFE = WDS.at("가게 한가운데")
T_BAARLE_TOILET = WDS.at("화장실은")

T_DIOMEDE = WDS.at("3위")
T_38KM = WDS.at("3.8킬로미터인데")
T_DATELINE = WDS.at("날짜변경선이")
T_TOMORROW = WDS.at("왼쪽 러시아")
T_YESTERDAY = WDS.at("오른쪽 미국")
T_21H = WDS.at("21시간")

T_FRANCE = WDS.at("2위")
T_SPAIN = WDS.at("스페인?")
T_GERMANY = WDS.at("독일?")
T_BUZZER = WDS.at("땡!")
T_BRAZIL = WDS.at("브라질입니다")
T_GUIANA = WDS.at("프랑스령")
T_730KM = WDS.at("730킬로미터나")

T_TOP1 = WDS.at("대망의 1위")
T_NORWAY = WDS.at("노르웨이에서")
T_ONLY1 = WDS.at("딱 1개")
T_RUSSIA_ONLY = WDS.at("러시아뿐입니다")
T_NK_BORDER = WDS.at("북한과")

T_CTA = WDS.at("이 4개")

# 3-in-1 Hook metadata (QA gate item #2)
HOOK_KICKER = "지리 뇌정지 팩트 TOP 4"
HOOK_LINES = ("뇌 정지 오는", "미친 국경선 TOP 4")

# Boxless Gmarket Sans Bold kinetic subtitles
SUBTITLES = WDS.build_subtitles(max_words=4, max_chars=13)
HIGHLIGHTS = {
    "뇌": brand.GOLD_RGBA,
    "정지": brand.GOLD_RGBA,
    "미친": brand.CRIMSON_RGBA,
    "국경선": brand.GOLD_RGBA,
    "TOP": brand.GOLD_RGBA,
    "99%": brand.CRIMSON_RGBA,
    "바를러": brand.GOLD_RGBA,
    "22조각": brand.CRIMSON_RGBA,
    "7조각이나": brand.GOLD_RGBA,
    "벨기에": brand.GOLD_RGBA,
    "네덜란드": brand.GOLD_RGBA,
    "디오메드": brand.GOLD_RGBA,
    "3.8킬로미터인데": brand.GOLD_RGBA,
    "날짜변경선": brand.CRIMSON_RGBA,
    "내일": brand.GOLD_RGBA,
    "어제": brand.CRIMSON_RGBA,
    "21시간": brand.CRIMSON_RGBA,
    "프랑스": brand.GOLD_RGBA,
    "땡": brand.CRIMSON_RGBA,
    "브라질": brand.GOLD_RGBA,
    "기아나": brand.GOLD_RGBA,
    "730킬로미터나": brand.CRIMSON_RGBA,
    "노르웨이": brand.GOLD_RGBA,
    "북한": brand.CRIMSON_RGBA,
    "1개": brand.CRIMSON_RGBA,
    "러시아": brand.GOLD_RGBA,
    "번호만": brand.GOLD_RGBA,
}

# Real visually verified text-free GIPHY reaction memes (8.7% total <= 20%, <= 3.5s/clip)
MEMES = [
    dict(
        at=24.45,
        duration=2.15,
        src="giphy_Z5HVfEvnxr67u_mind_blown_reaction_gif.mp4",
        mode="pip",
        position="top_right",
        top_text="3.8km 걸어갈 거리인데",
        bottom_text="시차가 무려 21시간?!",
        sfx=[("what", 0.0), ("vine_boom", 0.14)],
    ),
    dict(
        at=35.05,
        duration=2.45,
        src="giphy_WRQBXSCnEFJIuxktnw_confused_thinking_gif.mp4",
        mode="pip",
        position="top_right",
        top_text="유럽 프랑스 최장 국경이",
        bottom_text="남미 브라질이라고?!",
        sfx=[("bwek", 0.0), ("vine_boom", 0.14)],
    ),
]

# Tactile SFX timeline synced to every beat, cloud transition, stamp & twist
SFX = [
    (0.05, "boom", {"gain": 0.62}),
    (T_HOOK_99, "thump", {"gain": 0.56}),
    (4.95, "whoosh", {"dur": 0.75, "gain": 0.48}),
    (T_BAARLE, "pop", {"f0": 520.0, "gain": 0.50}),
    (T_BAARLE_22, "tick", {"gain": 0.48}),
    (T_BAARLE_7, "tick", {"gain": 0.48}),
    (T_BAARLE_CAFE, "pop", {"f0": 600.0, "gain": 0.52}),
    (T_BAARLE_TOILET, "ding", {"gain": 0.50}),
    (15.55, "riser", {"dur": 0.72, "gain": 0.42}),
    (15.72, "whoosh", {"dur": 0.95, "gain": 0.54}),
    (T_38KM, "pop", {"f0": 540.0, "gain": 0.50}),
    (T_DATELINE, "thump", {"gain": 0.58}),
    (T_TOMORROW, "tick", {"gain": 0.48}),
    (T_YESTERDAY, "tick", {"gain": 0.48}),
    (26.25, "whoosh", {"dur": 0.85, "gain": 0.50}),
    (T_SPAIN, "tick", {"gain": 0.45}),
    (T_GERMANY, "tick", {"gain": 0.45}),
    (T_BUZZER, "boom", {"gain": 0.60}),
    (31.20, "riser", {"dur": 0.72, "gain": 0.44}),
    (31.40, "whoosh", {"dur": 0.98, "gain": 0.56}),
    (T_BRAZIL, "ding", {"gain": 0.54}),
    (37.75, "riser", {"dur": 0.72, "gain": 0.44}),
    (37.95, "whoosh", {"dur": 0.95, "gain": 0.55}),
    (T_TOP1, "boom", {"gain": 0.62}),
    (T_ONLY1, "boom", {"gain": 0.66}),
    (T_NK_BORDER, "thump", {"gain": 0.58}),
    (T_CTA, "ding", {"gain": 0.54}),
]

# Key geographic coordinates
BAARLE_LL = (4.93, 51.44)
BIG_DIOMEDE_LL = (-169.06, 65.78)
LITTLE_DIOMEDE_LL = (-168.92, 65.75)
DIOMEDE_MID_LL = (-168.99, 65.77)
PARIS_LL = (2.35, 48.86)
CAYENNE_LL = (-52.33, 4.94)
FG_BR_BORDER_LL = (-52.20, 3.40)
OSLO_LL = (10.75, 59.91)
NO_RU_BORDER_LL = (30.15, 69.65)
MOSCOW_LL = (37.62, 55.75)
RU_NK_BORDER_LL = (130.64, 42.42)
SEOUL_LL = (126.98, 37.56)

# Auto-framed Views via View.fit_points + Full-Bleed 2.5D Pitch (ZERO black margins!)
V_HOOK = View.at(12.0, 50.0, 46.0, pitch=15.0)

V_BAARLE = View.fit_points(
    [(2.5, 49.5), (7.2, 53.5), BAARLE_LL],
    W=W, H=H, pad_left=0.14, pad_right=0.19, pad_top=0.22, pad_bottom=0.35, min_width_deg=9.5,
).tilted(18.5, 1.0)

V_BERING = View.fit_points(
    [(-172.5, 64.2), (-165.4, 67.2), DIOMEDE_MID_LL],
    W=W, H=H, pad_left=0.12, pad_right=0.18, pad_top=0.22, pad_bottom=0.35, min_width_deg=11.5,
).tilted(16.5, 0.0)

V_FRANCE_EU = View.fit_points(
    [(-5.0, 42.3), (11.5, 51.4), (-3.7, 40.4), PARIS_LL],
    W=W, H=H, pad_left=0.14, pad_right=0.19, pad_top=0.22, pad_bottom=0.34, min_width_deg=24.0,
).tilted(18.0, -1.0)

V_GUIANA_BR = View.fit_points(
    [(-65.0, -17.0), (-37.0, 7.0), CAYENNE_LL, FG_BR_BORDER_LL],
    W=W, H=H, pad_left=0.14, pad_right=0.19, pad_top=0.20, pad_bottom=0.35, min_width_deg=33.0,
).tilted(18.5, 1.2)

V_NORWAY = View.fit_points(
    [(5.0, 58.0), (31.0, 70.8), OSLO_LL, NO_RU_BORDER_LL],
    W=W, H=H, pad_left=0.14, pad_right=0.19, pad_top=0.22, pad_bottom=0.35, min_width_deg=28.0,
).tilted(18.5, -1.0)

V_EURASIA = View.fit_points(
    [(8.0, 61.0), (30.2, 69.6), (95.0, 63.0), RU_NK_BORDER_LL, SEOUL_LL],
    W=W, H=H, pad_left=0.10, pad_right=0.16, pad_top=0.20, pad_bottom=0.34, min_width_deg=138.0,
).tilted(14.0, 0.0)

V_CTA = View.at(68.0, 48.0, 128.0, pitch=12.0, bearing=0.0)

CAM = (
    CameraPath(V_HOOK, breathe_amp=0.0022)
    .fly(0.0, 5.15, V_BAARLE, rho=1.18)
    .drift(5.15, 15.65, zoom=1.04)
    .fly(15.65, 16.65, V_BERING, rho=1.32)
    .drift(16.65, 26.35, zoom=1.045)
    .fly(26.35, 27.25, V_FRANCE_EU, rho=1.30)
    .drift(27.25, 31.30, zoom=1.03)
    .fly(31.30, 32.35, V_GUIANA_BR, rho=1.36)
    .drift(32.35, 37.85, zoom=1.035)
    .fly(37.85, 38.85, V_NORWAY, rho=1.32)
    .drift(38.85, 41.80, zoom=1.03)
    .fly(41.80, 43.10, V_EURASIA, rho=1.22)
    .drift(43.10, 47.75, zoom=1.02)
    .fly(47.75, 48.90, V_CTA, rho=1.16)
    .punch(T_HOOK_99, 0.28, 0.96)
    .punch(T_BAARLE_22, 0.26, 0.96)
    .punch(T_DATELINE, 0.28, 0.95)
    .punch(T_BUZZER, 0.30, 0.94)
    .punch(T_ONLY1, 0.34, 0.94)
)


def camera(t: float) -> View:
    return CAM(t)


# Item #8 Safe-Zone Framing Verification (all 5 key scenes verified inside 9:16 Safe Zone!)
FRAME_CHECKS = [
    (10.0, [("바를러", *BAARLE_LL)]),
    (21.0, [("디오메드", *DIOMEDE_MID_LL)]),
    (29.0, [("파리", *PARIS_LL)]),
    (34.0, [("프랑스령 기아나", *CAYENNE_LL)]),
    (45.0, [("노르웨이", *OSLO_LL), ("북한 접경", *RU_NK_BORDER_LL), ("서울", *SEOUL_LL)]),
]


def setup() -> dict:
    def _load(name: str):
        p = os.path.join(CUTOUTS_DIR, name)
        return assets.load_asset_surface(p, max_size=640, sticker=False) if os.path.exists(p) else None

    fr_full = geo.country("France")
    fr_eu = geo.Shape([r for r in fr_full.rings if r[:, 0].mean() > -10.0 and r[:, 1].mean() > 35.0], name="France EU")
    fr_guiana = geo.Shape([r for r in fr_full.rings if r[:, 0].mean() < -45.0 and r[:, 1].mean() < 10.0], name="French Guiana")

    ru_full = geo.country("Russia")
    ru_bering = geo.Shape([r for r in ru_full.rings if r[:, 0].min() < -160.0], name="Russia Bering")
    ru_eurasia = geo.Shape([r for r in ru_full.rings if r[:, 0].min() > 0.0], name="Russia Eurasia")

    us_full = geo.country("United States of America")
    us_bering = geo.Shape([r for r in us_full.rings if r[:, 0].min() < -140.0 and r[:, 1].max() > 54.0], name="Alaska")

    # Persistent 2.5D WorldLayer using v3.0 virtual prefixes (`illus:`, `emoji:`)!
    world = assets.WorldLayer(
        PDIR,
        pins=[
            assets.WorldPin(5.95, 52.35, src="illus:compass", appear_t=6.40, disappear_t=15.55, base_px=112, ref_width_deg=11.0, bob_amp=6.0),
            assets.WorldPin(-171.2, 66.85, src="illus:snowflake", appear_t=18.20, disappear_t=24.30, base_px=108, ref_width_deg=12.0, bob_amp=6.0),
            assets.WorldPin(-47.5, -2.5, src="illus:crown", appear_t=32.80, disappear_t=37.75, base_px=104, ref_width_deg=42.0, bob_amp=5.0),
            assets.WorldPin(30.15, 69.65, src="emoji:exclamation", appear_t=43.20, disappear_t=47.75, base_px=86, ref_width_deg=138.0, bob_amp=5.0),
            assets.WorldPin(130.64, 42.42, src="emoji:exclamation", appear_t=45.60, disappear_t=47.75, base_px=86, ref_width_deg=138.0, bob_amp=5.0),
        ],
    )

    return {
        "nl": geo.country("Netherlands"),
        "be": geo.country("Belgium"),
        "fr_eu": fr_eu,
        "fr_guiana": fr_guiana,
        "es": geo.country("Spain"),
        "de": geo.country("Germany"),
        "br": geo.country("Brazil"),
        "no": geo.country("Norway"),
        "ru_bering": ru_bering,
        "ru_eurasia": ru_eurasia,
        "us_bering": us_bering,
        "kp": geo.country("North Korea"),
        "kr": geo.country("South Korea"),
        "baarle_photo": _load("baarle_border_real.jpg"),
        "diomede_photo": _load("diomede_real.jpg"),
        "world": world,
    }


def _rrect(ctx, x: float, y: float, w: float, h: float, r: float) -> None:
    r = min(r, w * 0.5, h * 0.5)
    ctx.new_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def _paint_country_vivid(
    fr: Frame,
    shape,
    flag_code: str,
    t: float,
    t_start: float,
    a: float,
    glow_color: str = "#FFD44C",
    flag_alpha: float = 0.86,
    dim_alpha: float = 0.36,
) -> list:
    """Vibrant animated country painting: border trace + glowing wavefront flag wipe."""
    paint_p = E.out_cubic(E.clamp((t - t_start) / 0.85))
    sr = fr.spotlight(
        shape, dim_alpha=dim_alpha * a, glow_color=glow_color,
        border_w=3.2, border_progress=paint_p, alpha=a,
    )
    fr.fill_flag(sr, flag_code, alpha=flag_alpha * a, wipe=paint_p, preserve_relief=0.14, fit_main_ring=True)
    fr.glow_stroke(sr, width=3.4, color="#FFFFFF", glow_color=glow_color, alpha=a, progress=paint_p, glow=12.0, glow_alpha=0.46)
    return sr


def _rank_header(ctx, rank_tag: str, title: str, sub: str, alpha: float, accent=(220, 38, 38)) -> None:
    """Clean editorial rank + country header inside top safe zone (zero progress bar clutter)."""
    if alpha <= 0.01:
        return
    # Crisp pill tag for rank (#4, #3, #2, #1)
    pw, ph = 114.0, 44.0
    ctx.save()
    _rrect(ctx, 540.0 - pw / 2, 134.0, pw, ph, 22.0)
    ctx.set_source_rgba(accent[0] / 255.0, accent[1] / 255.0, accent[2] / 255.0, 0.96 * alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.92 * alpha)
    ctx.set_line_width(3.0)
    ctx.stroke()
    ctx.restore()
    typography.paint_text(
        ctx, rank_tag, 540.0, 157.0, anchor="center", alpha=alpha,
        family="gmarket_bold", size=24, fill=(255, 255, 255, 255), stroke_width=0, shadow_alpha=0,
    )
    typography.paint_text(
        ctx, title, 540.0, 218.0, anchor="center", alpha=alpha,
        family="gmarket_bold", size=50, fill=(255, 255, 255, 255),
        stroke_width=7, stroke_fill=(14, 18, 28, 245), shadow_offset=(0, 5), shadow_blur=10,
    )
    if sub:
        typography.paint_text(
            ctx, sub, 540.0, 272.0, anchor="center", alpha=alpha * 0.96,
            family="gmarket_bold", size=29, fill=brand.GOLD_RGBA,
            stroke_width=4, stroke_fill=(14, 18, 28, 235), shadow_offset=(0, 3), shadow_blur=6,
        )


def _draw_photo_card(
    ctx,
    surf,
    cx: float,
    cy: float,
    box_w: float = 472.0,
    box_h: float = 264.0,
    caption: str = "",
    scale: float = 1.0,
    alpha: float = 1.0,
    crop_y_bias: float = 0.5,
) -> None:
    """Clean Vox/Kurzgesagt editorial photo inset card with cream sticker border & gold caption."""
    if surf is None or alpha <= 0.01 or scale <= 0.01:
        return
    import cairo as _cairo
    rad = 22.0
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)

    _rrect(ctx, -box_w / 2 - 4, -box_h / 2 + 12, box_w + 8, box_h + 8, rad + 4)
    ctx.set_source_rgba(0.03, 0.05, 0.09, 0.54 * alpha)
    ctx.fill()

    _rrect(ctx, -box_w / 2 - 8, -box_h / 2 - 8, box_w + 16, box_h + 16, rad + 5)
    ctx.set_source_rgba(0.98, 0.96, 0.92, 0.98 * alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.08, 0.10, 0.14, 0.95 * alpha)
    ctx.set_line_width(4.0)
    ctx.stroke()

    ctx.save()
    _rrect(ctx, -box_w / 2, -box_h / 2, box_w, box_h, rad - 3)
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
        pw = min(box_w - 20.0, max(240.0, len(caption) * 18.0 + 38.0))
        ph = 40.0
        _rrect(ctx, -box_w / 2 + 12, -box_h / 2 + 12, pw, ph, 13.0)
        ctx.set_source_rgba(0.07, 0.09, 0.14, 0.88 * alpha)
        ctx.fill()
        typography.paint_text(
            ctx, caption, -box_w / 2 + 12 + pw / 2, -box_h / 2 + 12 + ph / 2 + 1,
            anchor="center", alpha=alpha, family="gmarket_bold", size=20,
            fill=brand.GOLD_RGBA, stroke_width=0, shadow_alpha=0,
        )
    ctx.restore()


def _city_pin(ctx, x: float, y: float, label: str, alpha: float, color=(255, 212, 76), dy: float = -28.0) -> None:
    if alpha <= 0.01:
        return
    ctx.save()
    ctx.arc(x, y, 13.0, 0, math.tau)
    ctx.set_source_rgba(color[0] / 255.0, color[1] / 255.0, color[2] / 255.0, 0.35 * alpha)
    ctx.fill()
    ctx.arc(x, y, 7.8, 0, math.tau)
    ctx.set_source_rgba(color[0] / 255.0, color[1] / 255.0, color[2] / 255.0, 0.98 * alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.06, 0.08, 0.12, 0.95 * alpha)
    ctx.set_line_width(3.0)
    ctx.stroke()
    ctx.restore()
    typography.paint_text(
        ctx, label, x, y + dy, anchor="center", alpha=alpha,
        family="gmarket_bold", size=28, fill=(255, 255, 255, 255),
        stroke_width=6, stroke_fill=(12, 16, 24, 245), shadow_offset=(0, 3), shadow_blur=6,
    )


def _draw_baarle_puzzle_burst(ctx, cx: float, cy: float, p: float, t: float, alpha: float) -> None:
    """Visualizes Baarle's 22 Belgian + 7 Dutch micro-enclave puzzle fragments popping around the border!"""
    if p <= 0.01 or alpha <= 0.01:
        return
    ctx.save()
    # Deterministic organic ring of 22 gold-crimson (BE) + 7 blue-white (NL) micro-enclave tiles
    for i in range(29):
        ang = i * 2.399963 + 0.35  # golden-angle phyllotaxis
        rad = (26.0 + math.sqrt(i + 1) * 18.5) * E.out_back(E.clamp((p * 1.4 - i * 0.015)))
        px = cx + math.cos(ang) * rad
        py = cy + math.sin(ang) * rad * 0.82
        is_nl = i >= 22
        sz = 11.0 if is_nl else 13.5
        pulse = 1.0 + 0.08 * math.sin(t * 5.0 + i)
        ctx.save()
        ctx.translate(px, py)
        ctx.rotate(ang * 0.35)
        ctx.scale(pulse, pulse)
        _rrect(ctx, -sz * 0.5, -sz * 0.5, sz, sz, 3.0)
        if is_nl:
            ctx.set_source_rgba(0.22, 0.58, 0.98, 0.95 * alpha)
        else:
            ctx.set_source_rgba(0.98, 0.78, 0.22, 0.95 * alpha)
        ctx.fill_preserve()
        ctx.set_source_rgba(0.08, 0.10, 0.14, 0.95 * alpha)
        ctx.set_line_width(2.0)
        ctx.stroke()
        ctx.restore()
    ctx.restore()


def _draw_time_badge(ctx, cx: float, cy: float, top_lbl: str, main_lbl: str, bg_hex: str, scale: float, alpha: float) -> None:
    if alpha <= 0.01 or scale <= 0.01:
        return
    from engine.canvas import hex2rgb
    r, g, b = hex2rgb(bg_hex)
    bw, bh = 258.0, 96.0
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)
    _rrect(ctx, -bw / 2, -bh / 2 + 6, bw, bh, 18.0)
    ctx.set_source_rgba(0.03, 0.05, 0.09, 0.48 * alpha)
    ctx.fill()
    _rrect(ctx, -bw / 2, -bh / 2, bw, bh, 18.0)
    ctx.set_source_rgba(r, g, b, 0.95 * alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.92 * alpha)
    ctx.set_line_width(3.6)
    ctx.stroke()
    typography.paint_text(
        ctx, top_lbl, 0, -21, anchor="center", alpha=alpha,
        family="gmarket_bold", size=22, fill=(255, 240, 200, 255), stroke_width=0, shadow_alpha=0,
    )
    typography.paint_text(
        ctx, main_lbl, 0, 19, anchor="center", alpha=alpha,
        family="gmarket_bold", size=34, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(14, 18, 28, 220), shadow_alpha=0,
    )
    ctx.restore()


def _draw_vote_recap_card(ctx, cx: float, cy: float, scale: float, alpha: float, t: float) -> None:
    """Crisp 4-choice editorial vote card for maximum 1-digit Korean comment conversion."""
    if alpha <= 0.01 or scale <= 0.01:
        return
    bw, bh = 612.0, 340.0
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)
    _rrect(ctx, -bw / 2, -bh / 2 + 12, bw, bh, 26.0)
    ctx.set_source_rgba(0.02, 0.04, 0.08, 0.56 * alpha)
    ctx.fill()
    _rrect(ctx, -bw / 2, -bh / 2, bw, bh, 26.0)
    ctx.set_source_rgba(0.98, 0.96, 0.92, 0.97 * alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.08, 0.10, 0.16, 0.96 * alpha)
    ctx.set_line_width(5.0)
    ctx.stroke()

    typography.paint_text(
        ctx, "가장 뇌 정지 왔던 국경선은?", 0, -124, anchor="center", alpha=alpha,
        family="gmarket_bold", size=32, fill=(20, 24, 33, 255), stroke_width=0, shadow_alpha=0,
    )
    items = [
        ("4번", "바를러 · 22+7조각 마을", (37, 99, 235)),
        ("3번", "디오메드 · 3.8km 시차 21시간", (14, 116, 144)),
        ("2번", "프랑스 최장 국경 = 브라질", (22, 163, 74)),
        ("1번", "노르웨이 ↔ 북한 (딱 1개국!)", (220, 38, 38)),
    ]
    for idx, (num, txt, col) in enumerate(items):
        ry = -66 + idx * 58
        pulse = 1.0 + (0.024 * math.sin(t * 6.0 - idx * 0.9))
        ctx.save()
        ctx.translate(0, ry)
        ctx.scale(pulse, pulse)
        _rrect(ctx, -274, -23, 548, 46, 14.0)
        ctx.set_source_rgba(0.09, 0.12, 0.19, 0.94 * alpha)
        ctx.fill()
        _rrect(ctx, -268, -17, 74, 34, 10.0)
        ctx.set_source_rgba(col[0] / 255.0, col[1] / 255.0, col[2] / 255.0, 0.98 * alpha)
        ctx.fill()
        typography.paint_text(
            ctx, num, -231, 1, anchor="center", alpha=alpha,
            family="gmarket_bold", size=21, fill=(255, 255, 255, 255), stroke_width=0, shadow_alpha=0,
        )
        typography.paint_text(
            ctx, txt, -180, 1, anchor="left", alpha=alpha,
            family="gmarket_bold", size=23, fill=(255, 255, 255, 255), stroke_width=0, shadow_alpha=0,
        )
        ctx.restore()
    ctx.restore()


def draw(fr: Frame, s: dict) -> None:
    t = fr.t
    ctx = fr.ctx

    fr.grade_era(vintage=0.0, darken=0.12, desat=0.04)

    # ── 1. FLAT MERCATOR PASS: VIVID FLAG POLYGONS, ARCS & BORDER TRACES ──
    # Hook pulse outlines across Europe (0.0 - 5.1s)
    a_hook = E.envelope(t, 0.0, 5.15, fade_in=0.15, fade_out=0.35)
    if a_hook > 0.01:
        for key, col in (("nl", "#60A5FA"), ("be", "#FFD44C"), ("fr_eu", "#F87171"), ("no", "#34D399")):
            sr_h = fr.screen_rings(fr.wrap_rings(s[key].merc_rings))
            fr.glow_stroke(sr_h, width=2.8, color="#FFFFFF", glow_color=col, alpha=0.75 * a_hook, glow=10.0)

    # Beat 1: #4 Netherlands & Belgium (5.05 - 15.90s)
    a_b1 = E.envelope(t, 5.05, 15.90, fade_in=0.35, fade_out=0.35)
    if a_b1 > 0.01:
        _paint_country_vivid(fr, s["nl"], "nl", t, 5.30, a_b1, glow_color="#60A5FA", flag_alpha=0.84, dim_alpha=0.38)
        _paint_country_vivid(fr, s["be"], "be", t, 5.95, a_b1, glow_color="#FFD44C", flag_alpha=0.86, dim_alpha=0.0)
        if t >= T_BAARLE_22 - 0.3:
            fr.ripple_waves(*BAARLE_LL, t, color="#FFD44C", max_r=150.0, alpha=0.95 * a_b1)

    # Beat 2: #3 Bering Strait (Russia Chukotka LEFT + Alaska USA RIGHT, 15.95 - 26.65s)
    a_b2 = E.envelope(t, 15.95, 26.65, fade_in=0.35, fade_out=0.30)
    if a_b2 > 0.01:
        _paint_country_vivid(fr, s["ru_bering"], "ru", t, 16.35, a_b2, glow_color="#EF4444", flag_alpha=0.84, dim_alpha=0.30)
        _paint_country_vivid(fr, s["us_bering"], "us", t, 16.85, a_b2, glow_color="#60A5FA", flag_alpha=0.84, dim_alpha=0.0)
        # Glowing animated International Date Line down the Bering Strait (168.99°W)!
        if t >= T_DATELINE - 0.35:
            dl_p = E.out_cubic(E.clamp((t - (T_DATELINE - 0.35)) / 0.65))
            x0, y0 = fr.pt(-168.99, 69.2)
            x1, y1 = fr.pt(-168.99, 62.0)
            ye = y0 + (y1 - y0) * dl_p
            ctx.save()
            ctx.set_line_width(14.0)
            ctx.set_source_rgba(0.22, 0.85, 1.0, 0.32 * a_b2)
            ctx.move_to(x0, y0); ctx.line_to(x1, ye); ctx.stroke()
            ctx.set_line_width(5.5)
            ctx.set_dash([18, 12], -(t * 60.0) % 30.0)
            ctx.set_source_rgba(1.0, 0.88, 0.30, 0.96 * a_b2)
            ctx.move_to(x0, y0); ctx.line_to(x1, ye); ctx.stroke()
            ctx.set_dash([])
            ctx.restore()
        fr.ripple_waves(*DIOMEDE_MID_LL, t, color="#38BDF8", max_r=135.0, alpha=0.92 * a_b2)

    # Beat 3A: #2 France Europe fake-out (26.65 - 31.65s)
    a_b3a = E.envelope(t, 26.65, 31.65, fade_in=0.30, fade_out=0.30)
    if a_b3a > 0.01:
        _paint_country_vivid(fr, s["fr_eu"], "fr", t, 26.95, a_b3a, glow_color="#60A5FA", flag_alpha=0.86, dim_alpha=0.40)
        if t >= T_SPAIN - 0.15:
            _paint_country_vivid(fr, s["es"], "es", t, T_SPAIN - 0.15, a_b3a * 0.72, glow_color="#EF4444", flag_alpha=0.58, dim_alpha=0.0)
        if t >= T_GERMANY - 0.15:
            _paint_country_vivid(fr, s["de"], "de", t, T_GERMANY - 0.15, a_b3a * 0.72, glow_color="#F59E0B", flag_alpha=0.58, dim_alpha=0.0)

    # Beat 3B: #2 South America Reveal — French Guiana (France!) + Brazil 730km (31.60 - 38.10s)
    a_b3b = E.envelope(t, 31.60, 38.10, fade_in=0.35, fade_out=0.30)
    if a_b3b > 0.01:
        _paint_country_vivid(fr, s["br"], "br", t, 31.85, a_b3b, glow_color="#34D399", flag_alpha=0.82, dim_alpha=0.38)
        _paint_country_vivid(fr, s["fr_guiana"], "fr", t, 32.30, a_b3b, glow_color="#FFD44C", flag_alpha=0.95, dim_alpha=0.0)
        # Golden flight arc coming in from Europe across the Atlantic right to Cayenne!
        arc_p = E.out_cubic(E.clamp((t - 32.10) / 1.10))
        fr.arc((-28.0, 14.0), CAYENNE_LL, progress=arc_p, color="#FFD44C", width=6.0, bend=-0.22, dash=[14, 9], alpha=0.95 * a_b3b)
        fr.ripple_waves(*CAYENNE_LL, t, color="#FFD44C", max_r=145.0, alpha=0.96 * a_b3b)

    # Beat 4: #1 Norway -> ONLY ONE COUNTRY (Russia) -> North Korea! (38.05 - 48.05s)
    a_b4 = E.envelope(t, 38.05, 48.05, fade_in=0.35, fade_out=0.35)
    if a_b4 > 0.01:
        _paint_country_vivid(fr, s["no"], "no", t, 38.45, a_b4, glow_color="#60A5FA", flag_alpha=0.90, dim_alpha=0.34 if t < T_ONLY1 else 0.42)
        if t >= T_ONLY1 - 0.25:
            _paint_country_vivid(fr, s["ru_eurasia"], "ru", t, T_ONLY1 - 0.25, a_b4, glow_color="#FFD44C", flag_alpha=0.78, dim_alpha=0.0)
            _paint_country_vivid(fr, s["kp"], "kp", t, T_ONLY1 + 0.35, a_b4, glow_color="#EF4444", flag_alpha=0.92, dim_alpha=0.0)
            _paint_country_vivid(fr, s["kr"], "kr", t, T_ONLY1 + 0.55, a_b4, glow_color="#38BDF8", flag_alpha=0.90, dim_alpha=0.0)
            # Epic sweeping gold connector arc: Norway -> Russia -> North Korea!
            arc_ru = E.out_cubic(E.clamp((t - T_ONLY1) / 1.35))
            fr.arc(NO_RU_BORDER_LL, RU_NK_BORDER_LL, progress=arc_ru, color="#FFD44C", width=7.5, bend=-0.16, dash=[16, 10], alpha=0.96 * a_b4)
            fr.ripple_waves(*NO_RU_BORDER_LL, t, color="#60A5FA", max_r=110.0, alpha=0.92 * a_b4)
            if t >= T_NK_BORDER - 0.5:
                fr.ripple_waves(*RU_NK_BORDER_LL, t, color="#EF4444", max_r=145.0, alpha=0.96 * a_b4)

    # CTA backdrop highlights (47.90 - 52.80s)
    a_cta = E.envelope(t, T_CTA - 0.15, DURATION + 1.0, fade_in=0.45, fade_out=0.05)
    if a_cta > 0.01:
        for key, code in (("no", "no"), ("ru_eurasia", "ru"), ("kp", "kp"), ("kr", "kr"), ("nl", "nl"), ("be", "be"), ("fr_eu", "fr")):
            sr_c = fr.screen_rings(fr.wrap_rings(s[key].merc_rings))
            fr.fill_flag(sr_c, code, alpha=0.76 * a_cta, fit_main_ring=True)
            fr.glow_stroke(sr_c, width=2.4, color="#FFD44C", glow_color="#FFD44C", alpha=0.85 * a_cta)

    # ── 2. FULL-BLEED 2.5D PERSPECTIVE WARP (0px BLACK MARGINS!) ──
    H_mat = fr.apply_perspective_25d()

    # Persistent World-Space v3.0 Pins (`illus:` & `emoji:` projected in 2.5D!)
    s["world"].draw(fr, alpha=1.0, H_mat=H_mat)

    # ── 3. UPRIGHT VISUAL STORYTELLING, V3 MASCOTS, ILLUSTRATIONS & EMOJIS ──
    # HOOK (0.00 - 5.10s)
    a_hb = E.envelope(t, 0.0, 3.25, fade_in=0.16, fade_out=0.30)
    if a_hb > 0.01:
        brand.hook_banner(
            ctx, HOOK_LINES[0], HOOK_LINES[1], kicker=HOOK_KICKER,
            W=W, y=385.0, scale=E.out_back(E.clamp(t / 0.30)), alpha=a_hb, t=t,
        )
        emojis.draw(ctx, "question", 845, 585, size=116, t=t, pop_p=E.clamp((t - 0.25) / 0.35), alpha=a_hb)

    a_h99 = E.envelope(t, T_HOOK_99 - 0.10, 5.05, fade_in=0.22, fade_out=0.25)
    if a_h99 > 0.01:
        infographics.cream_card(
            ctx, 540, 460, "마지막 1위는 한국인 99% 모름!", "끝까지 보면 진짜 소름 돋습니다",
            kicker="스포 주의 · TOP 4", width=680, height=150, headline_size=38, accent="#DC2626",
            alpha=a_h99, scale=E.out_back(E.clamp((t - (T_HOOK_99 - 0.10)) / 0.30)),
        )
        emojis.draw(ctx, "mindblown", 845, 625, size=122, t=t, pop_p=E.clamp((t - T_HOOK_99) / 0.32), alpha=a_h99)

    if a_hook > 0.01:
        sprites.mascot(ctx, "mindblown", 195, 1215, height_px=245, t=t, pop_p=E.clamp((t - 0.15) / 0.35), alpha=a_hook)

    # BEAT 1: #4 바를러 마을 (5.20 - 15.70s)
    if a_b1 > 0.01:
        _rank_header(ctx, "TOP 4", "네덜란드 · 벨기에 '바를러'", "마을 안에 국경 조각이 29개?!", E.envelope(t, 5.30, 15.55, 0.25, 0.25), accent=(37, 99, 235))
        bx, by = project_25d(*fr.pt(*BAARLE_LL), H_mat)
        _city_pin(ctx, bx, by, "바를러 마을", E.envelope(t, 5.80, 15.55, 0.25, 0.25))
        # Animated 22+7 micro-enclave puzzle fragments!
        if t >= T_BAARLE_22 - 0.25:
            _draw_baarle_puzzle_burst(ctx, bx, by, E.clamp((t - (T_BAARLE_22 - 0.25)) / 0.90), t, E.envelope(t, T_BAARLE_22 - 0.25, 15.55, 0.15, 0.25))
        # 22+7 Stat Card before photo arrives
        a_b1_stat = E.envelope(t, T_BAARLE_22 - 0.15, T_BAARLE_CAFE - 0.15, 0.22, 0.22)
        if a_b1_stat > 0.01:
            infographics.cream_card(
                ctx, 540, 430, "벨기에 22조각 + 네덜란드 7조각", "국경선이 마을 전체에 퍼즐처럼 뒤섞임",
                kicker="세계 최강 월경지", width=670, height=144, headline_size=36, accent="#D97706",
                alpha=a_b1_stat, scale=E.out_back(E.clamp((t - (T_BAARLE_22 - 0.15)) / 0.30)),
            )
        # Real Baarle street/store border photo card (B | NL)
        a_b1_pic = E.envelope(t, T_BAARLE_CAFE - 0.15, 15.60, 0.22, 0.25)
        if a_b1_pic > 0.01:
            _draw_photo_card(
                ctx, s.get("baarle_photo"), cx=595, cy=1050, box_w=456, box_h=258,
                caption="실제 바를러 국경선 (B | NL)", scale=E.out_back(E.clamp((t - (T_BAARLE_CAFE - 0.15)) / 0.32)),
                alpha=a_b1_pic, crop_y_bias=0.68,
            )
        # v3 Mascot: shrug!
        sprites.mascot(ctx, "shrug", 162, 1210, height_px=232, t=t, pop_p=E.clamp((t - 6.0) / 0.36), alpha=E.envelope(t, 6.0, 15.60, 0.22, 0.22))
        if t >= T_BAARLE_TOILET - 0.20:
            emojis.draw(ctx, "laugh_cry", 845, 560, size=114, t=t, pop_p=E.clamp((t - (T_BAARLE_TOILET - 0.20)) / 0.32), alpha=E.envelope(t, T_BAARLE_TOILET - 0.20, 15.60, 0.18, 0.22))

    # BEAT 2: #3 디오메드 제도 (16.10 - 26.55s)
    if a_b2 > 0.01:
        _rank_header(ctx, "TOP 3", "미국 · 러시아 '디오메드 제도'", "3.8km 거리인데 시차가 21시간?!", E.envelope(t, 16.30, 26.35, 0.25, 0.25), accent=(14, 116, 144))
        dx_m, dy_m = project_25d(*fr.pt(*DIOMEDE_MID_LL), H_mat)
        # Date Line label + 3.8km badge (clears cleanly before GIPHY Meme #1 at 24.45s!)
        if t >= T_38KM - 0.20:
            a_38 = E.envelope(t, T_38KM - 0.20, 24.35, 0.22, 0.20)
            typography.paint_text(
                ctx, "◀ 3.8 km ▶", dx_m, dy_m - 62, anchor="center", alpha=a_38,
                family="gmarket_bold", size=34, fill=brand.GOLD_RGBA,
                stroke_width=6, stroke_fill=(12, 16, 24, 245),
            )
        if t >= T_DATELINE - 0.20:
            a_dl = E.envelope(t, T_DATELINE - 0.20, 24.35, 0.22, 0.20)
            typography.paint_text(
                ctx, "날짜변경선", dx_m, dy_m - 112, anchor="center", alpha=a_dl,
                family="gmarket_bold", size=28, fill=(125, 211, 252, 255),
                stroke_width=5, stroke_fill=(12, 16, 24, 245),
            )
        # Split Tomorrow (Russia LEFT) vs Yesterday (USA RIGHT) badges — BOTH clear before GIPHY Meme #1 at 24.45s!
        if t >= T_TOMORROW - 0.15:
            _draw_time_badge(ctx, 295, 455, "러시아 (왼쪽 섬)", "내일 (+21h)", "#B91C1C", E.out_back(E.clamp((t - (T_TOMORROW - 0.15)) / 0.30)), E.envelope(t, T_TOMORROW - 0.15, 24.40, 0.18, 0.18))
        if t >= T_YESTERDAY - 0.15:
            _draw_time_badge(ctx, 765, 455, "미국 (오른쪽 섬)", "어제 (기준)", "#1D4ED8", E.out_back(E.clamp((t - (T_YESTERDAY - 0.15)) / 0.30)), E.envelope(t, T_YESTERDAY - 0.15, 24.40, 0.18, 0.18))

        # Real Diomede Islands photo card (18.40 - 24.40s, clears cleanly for meme beat!)
        a_b2_pic = E.envelope(t, 18.40, 24.40, 0.25, 0.22)
        if a_b2_pic > 0.01:
            _draw_photo_card(
                ctx, s.get("diomede_photo"), cx=595, cy=1055, box_w=464, box_h=236,
                caption="실제 디오메드 두 섬 (거리 3.8km)", scale=E.out_back(E.clamp((t - 18.40) / 0.34)),
                alpha=a_b2_pic, crop_y_bias=0.52,
            )
        # v3 Mascot: detective -> switches to shocked when 21-hour twist lands!
        if t < T_TOMORROW - 0.10:
            sprites.mascot(ctx, "detective", 162, 1210, height_px=234, t=t, pop_p=E.clamp((t - 16.70) / 0.35), alpha=E.envelope(t, 16.70, T_TOMORROW - 0.05, 0.22, 0.18))
        else:
            sprites.mascot(ctx, "shocked", 162, 1210, height_px=238, t=t, pop_p=E.clamp((t - (T_TOMORROW - 0.10)) / 0.30), alpha=E.envelope(t, T_TOMORROW - 0.10, 26.35, 0.16, 0.22))
        if 22.30 <= t <= 24.40:
            emojis.draw(ctx, "shock", 845, 620, size=112, t=t, pop_p=E.clamp((t - 22.30) / 0.30), alpha=E.envelope(t, 22.30, 24.40, 0.18, 0.18))

    # BEAT 3A: #2 France Europe fake-out (26.80 - 31.60s)
    if a_b3a > 0.01:
        _rank_header(ctx, "TOP 2", "프랑스 가장 긴 국경은?", "스페인? 독일? ... 설마?!", E.envelope(t, 26.95, 31.45, 0.22, 0.22), accent=(22, 163, 74))
        px_f, py_f = project_25d(*fr.pt(*PARIS_LL), H_mat)
        _city_pin(ctx, px_f, py_f, "프랑스", E.envelope(t, 27.20, 31.45, 0.20, 0.20))
        sprites.mascot(ctx, "thinking", 165, 1210, height_px=236, t=t, pop_p=E.clamp((t - 27.10) / 0.35), alpha=E.envelope(t, 27.10, 31.50, 0.20, 0.20))
        if t >= T_SPAIN - 0.10:
            a_sp = E.envelope(t, T_SPAIN - 0.10, 31.45, 0.15, 0.20)
            typography.paint_text(ctx, "스페인 (623km) NO!", 455, 1025, anchor="center", alpha=a_sp, family="gmarket_bold", size=33, fill=(252, 165, 165, 255), stroke_width=6, stroke_fill=(14, 18, 28, 245))
        if t >= T_GERMANY - 0.10:
            a_de = E.envelope(t, T_GERMANY - 0.10, 31.45, 0.15, 0.20)
            typography.paint_text(ctx, "독일 (451km) NO!", 740, 935, anchor="center", alpha=a_de, family="gmarket_bold", size=33, fill=(252, 165, 165, 255), stroke_width=6, stroke_fill=(14, 18, 28, 245))
        if t >= T_BUZZER - 0.08:
            a_bz = E.envelope(t, T_BUZZER - 0.08, 31.55, 0.08, 0.18)
            typography.paint_text(ctx, "땡!! 오답!", 540, 565, anchor="center", alpha=a_bz, family="gmarket_bold", size=82, fill=(239, 68, 68, 255), stroke_width=9, stroke_fill=(255, 255, 255, 255))

    # BEAT 3B: #2 French Guiana (France!) + Brazil 730km reveal (31.75 - 38.00s)
    if a_b3b > 0.01:
        _rank_header(ctx, "TOP 2", "정답 = 남미 브라질 (730km)!", "프랑스령 기아나가 남미에 있다?!", E.envelope(t, 31.95, 37.85, 0.25, 0.25), accent=(22, 163, 74))
        gx, gy = project_25d(*fr.pt(*CAYENNE_LL), H_mat)
        _city_pin(ctx, gx, gy, "프랑스령 기아나 (프랑스 땅!)", E.envelope(t, 32.30, 34.98, 0.22, 0.20), color=(255, 212, 76), dy=-34.0)
        # Animated airplane flying along Atlantic arc into French Guiana!
        ap_p = E.out_cubic(E.clamp((t - 32.15) / 1.15))
        lon_ap = -28.0 + (CAYENNE_LL[0] - (-28.0)) * ap_p
        lat_ap = 14.0 + (CAYENNE_LL[1] - 14.0) * ap_p
        ax_p, ay_p = project_25d(*fr.pt(lon_ap, lat_ap), H_mat)
        illustrations.draw(ctx, "airplane", ax_p, ay_p, size=104, t=t, pop_p=E.clamp((t - 32.10) / 0.25), alpha=E.envelope(t, 32.10, 34.95, 0.18, 0.20), rotation_deg=210.0)
        # 730km vs 623km stat card — clears cleanly at 34.95s BEFORE Confused Math Lady meme arrives at 35.05s!
        a_730 = E.envelope(t, 32.45, 34.98, 0.22, 0.20)
        if a_730 > 0.01:
            infographics.cream_card(
                ctx, 590, 1065, "브라질 국경 730km (1위!)", "유럽 본토 스페인(623km)보다 +107km 더 김!",
                kicker="프랑스 최장 국경선", width=575, height=144, headline_size=36, accent="#16A34A",
                alpha=a_730, scale=E.out_back(E.clamp((t - 32.45) / 0.30)),
            )
        # v3 Mascot: mindblown!
        sprites.mascot(ctx, "mindblown", 162, 1210, height_px=240, t=t, pop_p=E.clamp((t - 32.25) / 0.32), alpha=E.envelope(t, 32.25, 37.85, 0.20, 0.22))
        # Emoji before GIPHY Meme #2 pops top-right at 35.05s
        if 32.45 <= t <= 34.98:
            emojis.draw(ctx, "mindblown", 845, 545, size=116, t=t, pop_p=E.clamp((t - 32.45) / 0.30), alpha=E.envelope(t, 32.45, 34.98, 0.18, 0.18))

    # BEAT 4: #1 노르웨이 ↔ 북한 사이에 나라 딱 1개! (38.25 - 47.90s)
    if a_b4 > 0.01:
        title4 = "노르웨이 ↔ 북한, 몇 개국?" if t < T_ONLY1 else "노르웨이 ↔ 북한 · 딱 1개국!"
        sub4 = "유럽 끝에서 한반도까지 몇 나라?" if t < T_ONLY1 else "노르웨이 — 러시아(1개) — 북한!!"
        _rank_header(ctx, "TOP 1", title4, sub4, E.envelope(t, 38.45, 47.80, 0.25, 0.25), accent=(220, 38, 38))
        nx, ny = project_25d(*fr.pt(*OSLO_LL), H_mat)
        _city_pin(ctx, nx, ny, "노르웨이", E.envelope(t, 38.75, 47.80, 0.22, 0.22), color=(96, 165, 250))

        if t < T_ONLY1:
            sprites.mascot(ctx, "detective", 165, 1210, height_px=236, t=t, pop_p=E.clamp((t - 38.65) / 0.32), alpha=E.envelope(t, 38.65, T_ONLY1, 0.20, 0.15))
            emojis.draw(ctx, "question", 845, 560, size=118, t=t, pop_p=E.clamp((t - 39.20) / 0.30), alpha=E.envelope(t, 39.20, T_ONLY1, 0.20, 0.15))
        else:
            kx, ky = project_25d(*fr.pt(*RU_NK_BORDER_LL), H_mat)
            _city_pin(ctx, kx, ky, "북한 (17km 접경)", E.envelope(t, T_ONLY1 + 0.45, 47.80, 0.22, 0.22), color=(239, 68, 68), dy=32.0)
            # Huge center Russia label
            rx_m, ry_m = project_25d(*fr.pt(84.0, 62.0), H_mat)
            typography.paint_text(
                ctx, "러시아 (딱 1개국!)", rx_m, ry_m, anchor="center", alpha=E.envelope(t, T_ONLY1 + 0.15, 47.80, 0.22, 0.22),
                family="gmarket_bold", size=40, fill=brand.GOLD_RGBA,
                stroke_width=7, stroke_fill=(14, 18, 28, 245),
            )
            # Shocking fact card!
            infographics.cream_card(
                ctx, 590, 1065, "사이에 나라 딱 1개 = 러시아", "노르웨이(198km) ↔ 러시아 ↔ 북한(17km)",
                kicker="한국인 99% 모르는 소름 팩트", width=590, height=144, headline_size=36, accent="#DC2626",
                alpha=E.envelope(t, T_ONLY1 + 0.10, 47.80, 0.22, 0.25),
                scale=E.out_back(E.clamp((t - (T_ONLY1 + 0.10)) / 0.30)),
            )
            sprites.mascot(ctx, "shocked", 162, 1210, height_px=240, t=t, pop_p=E.clamp((t - T_ONLY1) / 0.30), alpha=E.envelope(t, T_ONLY1, 47.80, 0.16, 0.22))
            emojis.draw(ctx, "skull", 865, 505, size=112, t=t, pop_p=E.clamp((t - T_ONLY1 - 0.15) / 0.30), alpha=E.envelope(t, T_ONLY1 + 0.15, 47.80, 0.20, 0.22))

    # ── INTERCONTINENTAL BILLOWING CLOUD FLY-THROUGH TRANSITIONS ──
    if 15.55 <= t <= 16.70:
        transitions.cloud_wipe(fr, progress=(t - 15.55) / 1.15, seed=51, direction="left_to_right")
    if 26.25 <= t <= 27.25:
        transitions.cloud_wipe(fr, progress=(t - 26.25) / 1.00, seed=57, direction="right_to_left")
    if 31.20 <= t <= 32.35:
        transitions.cloud_wipe(fr, progress=(t - 31.20) / 1.15, seed=63, direction="right_to_left")
    if 37.75 <= t <= 38.90:
        transitions.cloud_wipe(fr, progress=(t - 37.75) / 1.15, seed=71, direction="left_to_right")

    # ── ENDING 1-DIGIT VOTE CTA (47.80 - 52.80s) ──
    if a_cta > 0.01:
        _draw_vote_recap_card(ctx, 595, 920, scale=E.out_back(E.clamp((t - (T_CTA - 0.10)) / 0.34)), alpha=a_cta, t=t)
        sprites.mascot(ctx, "pointing", 160, 1215, height_px=238, t=t, pop_p=E.clamp((t - T_CTA) / 0.32), alpha=a_cta)
        emojis.draw(ctx, "question", 855, 515, size=114, t=t, pop_p=E.clamp((t - T_CTA - 0.15) / 0.30), alpha=a_cta)

    # ── BOXLESS KINETIC SUBTITLES (Gmarket Sans Bold 70px, SSOT v3.0!) ──
    sub_txt, sub_a, sub_age = timing.active_subtitle_ex(SUBTITLES, t)
    if sub_txt and sub_a > 0.01:
        typography.voiceover_subtitle(
            ctx, sub_txt, alpha=sub_a, W=W, y=1365.0, size=70, age=sub_age,
            highlights=HIGHLIGHTS, max_chars_per_line=12, style="kinetic",
        )
