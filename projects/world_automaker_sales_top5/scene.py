"""Slot 2 (2026-12-31): 세계 자동차 판매 TOP 5, 현대·기아가 미국 제쳤다?!

Style (docs/STYLE_GUIDE.md — Clean 2.8D Editorial Map Documentary Standard):
- 2025 full-year official global automaker group sales TOP 5 (Stellantis 548만, GM 618만,
  Hyundai-Kia 727만, Volkswagen 898만, Toyota 1,132만) + 2025 operating profit twist
  (Hyundai-Kia 20.5조 원 > Volkswagen 15.2조 원).
- Official Public Domain Wikimedia SVG logos on crisp cream editorial plates (zero neon glow).
- World-locked national flag masking (`fr.fill_flag`), 2.5D tilted perspective, `cx = 540`
  strict optical centering, zero graph top-pills or bar sub-labels.
- Boosted signature BGM `MUSIC = ("signature", -12.5)` with gentle sidechain VO ducking.
- Auto-rendered boxless `Gmarket Sans Bold` kinetic subtitles via `engine/render.py`.
"""
from __future__ import annotations

import math
import os

import cairo
import numpy as np

from engine import assets
from engine import brand as BR
from engine import canvas as CV
from engine import ease as E
from engine import geo, timing, typography
from engine.camera import CameraPath, View

W, H, FPS = 1080, 1920, 30
TILE_PROVIDER = "s2"
ATTRIBUTION = True
MAX_LEVEL = 8

HERE = os.path.dirname(os.path.abspath(__file__))
PDIR = HERE
CX = float(BR.SAFE_CENTER_X)  # 540.0

VO_OFFSET = 0.0
WDS = timing.Words(os.path.join(HERE, "vo", "words.json"), offset=VO_OFFSET)
VO = [("vo/voice.wav", VO_OFFSET)]
MUSIC = ("signature", -12.5)
DURATION = 51.60  # VO ends 49.74s + 1.86s clean tail (<= 58.0s safe margin)


def _at(word: str, fallback: float, n: int = 1) -> float:
    try:
        return float(WDS.at(word, n=n))
    except Exception:
        return fallback


# Exact Whisper-aligned narrative anchors
T_HOOK_BEAT = _at("꺾었습니다", 3.46)
T_RANK5 = _at("5위는", 4.82)
T_RANK5_NUM = _at("548만", 7.88)
T_RANK4 = _at("4위는", 10.64)
T_RANK4_NUM = _at("618만", 14.74)
T_RANK3 = _at("그리고", 17.04)
T_RANK3_HK = _at("현대차와", 19.00)
T_RANK3_NUM = _at("727만", 21.00)
T_TWIST = _at("근데", 24.98)
T_OP_PROFIT = _at("영업이익은", 28.10)
T_OP_VW = _at("폭스바겐까지", 29.30)
T_RANK2 = _at("2위는", 31.22)
T_RANK2_NUM = _at("898만", 34.64)
T_RANK1 = _at("1위는", 36.94)
T_RANK1_NUM = _at("1,132만", 39.56)
T_CTA = _at("폭스바겐과", 44.94)

# 3-in-1 Hook metadata (QA Gate #2 — hides exact rank '3위' for retention)
HOOK_KICKER = "2025 세계 자동차 서열"
HOOK_LINES = ("미국 GM·포드 꺾었다!", "현대·기아 세계 몇 위?")

# Boxless Gmarket Sans Bold kinetic subtitles (auto-rendered by engine/render.py)
SUBTITLES = WDS.build_subtitles(max_words=4, max_chars=13)
HIGHLIGHTS = {
    "한국": BR.GOLD_RGBA,
    "현대": BR.GOLD_RGBA,
    "기아가": BR.GOLD_RGBA,
    "GM과": BR.CRIMSON_RGBA,
    "포드를": BR.CRIMSON_RGBA,
    "꺾었습니다!": BR.CRIMSON_RGBA,
    "5위는": BR.GOLD_RGBA,
    "스텔란티스로,": BR.GOLD_RGBA,
    "548만": BR.GOLD_RGBA,
    "4위는": BR.GOLD_RGBA,
    "GM인데요.": BR.GOLD_RGBA,
    "618만": BR.GOLD_RGBA,
    "3위는": BR.GOLD_RGBA,
    "현대차와": BR.GOLD_RGBA,
    "기아인데요.": BR.GOLD_RGBA,
    "727만": BR.GOLD_RGBA,
    "3위에": BR.CRIMSON_RGBA,
    "반전은": BR.CRIMSON_RGBA,
    "영업이익은": BR.GOLD_RGBA,
    "폭스바겐까지": BR.CRIMSON_RGBA,
    "제쳤죠!": BR.CRIMSON_RGBA,
    "2위는": BR.GOLD_RGBA,
    "폭스바겐": BR.GOLD_RGBA,
    "898만": BR.GOLD_RGBA,
    "1위는": BR.CRIMSON_RGBA,
    "토요타": BR.CRIMSON_RGBA,
    "1,132만": BR.CRIMSON_RGBA,
    "왕좌를": BR.GOLD_RGBA,
    "170만": BR.GOLD_RGBA,
    "2위까지": BR.CRIMSON_RGBA,
}

# 1 single verified text-free GIPHY meme (Surprised Simon Cowell, 1.65s = 3.2% <= 20%)
MEMES = [
    {
        "src": os.path.join(HERE, "assets", "memes", "simon_surprised.mp4"),
        "at": round(T_OP_VW - 0.05, 2),
        "duration": 1.65,
        "mode": "pip",
        "y": 405.0,
        "width": 440,
        "height": 340,
        "top_text": "영업이익은 폭스바겐도 제쳤다?!",
        "sfx": [("what", 0.0), ("vine_boom", 0.14)],
    }
]

# Beat-synced SFX locked to 108 BPM signature groove
SFX = [
    (0.02, "boom", {"gain": 0.48}),
    (timing.snap_to_beat(T_HOOK_BEAT, 108.0), "vine_boom", {"gain": 0.46}),
    (timing.snap_to_beat(T_RANK5, 108.0), "whoosh", {"dur": 0.72, "gain": 0.44}),
    (timing.snap_to_beat(T_RANK5_NUM, 108.0), "ding", {"gain": 0.48}),
    (timing.snap_to_beat(T_RANK4, 108.0), "whoosh", {"dur": 0.72, "gain": 0.44}),
    (timing.snap_to_beat(T_RANK4_NUM, 108.0), "ding", {"gain": 0.48}),
    (timing.snap_to_beat(T_RANK3, 108.0), "riser", {"dur": 0.65, "gain": 0.40}),
    (timing.snap_to_beat(T_RANK3_HK, 108.0), "whoosh", {"dur": 0.70, "gain": 0.46}),
    (timing.snap_to_beat(T_RANK3_NUM, 108.0), "boom", {"gain": 0.56}),
    (timing.snap_to_beat(T_TWIST, 108.0), "riser", {"dur": 0.75, "gain": 0.44}),
    (timing.snap_to_beat(T_OP_PROFIT, 108.0), "ding", {"gain": 0.50}),
    (timing.snap_to_beat(T_RANK2, 108.0), "whoosh", {"dur": 0.72, "gain": 0.44}),
    (timing.snap_to_beat(T_RANK2_NUM, 108.0), "ding", {"gain": 0.48}),
    (timing.snap_to_beat(T_RANK1, 108.0), "whoosh", {"dur": 0.75, "gain": 0.46}),
    (timing.snap_to_beat(T_RANK1_NUM, 108.0), "boom", {"gain": 0.58}),
    (timing.snap_to_beat(T_CTA, 108.0), "paper_flip", {"gain": 0.38}),
    (timing.snap_to_beat(T_CTA + 0.20, 108.0), "ding", {"gain": 0.42}),
]

# Headquarters / flagship coordinates
EU_STEL_LL = (6.5, 48.0)       # Stellantis Europe core (NL / FR / IT)
US_DETROIT_LL = (-88.0, 39.5)  # GM USA center
KR_SEOUL_LL = (127.8, 36.4)    # Hyundai-Kia Korea
DE_VW_LL = (10.5, 51.2)        # Volkswagen Germany
JP_TOYOTA_LL = (137.2, 36.0)   # Toyota Japan

# TOP 5 data table (ordered 5 -> 1 for progressive reveal)
TOP5 = [
    {"rank": 5, "key": "stellantis", "short": "스텔란티스", "country": "유럽·미국", "sales": 548, "label": "548만", "color": (0.28, 0.48, 0.78), "t_in": T_RANK5, "t_num": T_RANK5_NUM},
    {"rank": 4, "key": "gm", "short": "GM", "country": "미국", "sales": 618, "label": "618만", "color": (0.16, 0.54, 0.88), "t_in": T_RANK4, "t_num": T_RANK4_NUM},
    {"rank": 3, "key": "hyundai", "short": "현대·기아", "country": "한국", "sales": 727, "label": "727만", "color": (0.96, 0.75, 0.22), "t_in": T_RANK3, "t_num": T_RANK3_NUM},
    {"rank": 2, "key": "vw", "short": "폭스바겐", "country": "독일", "sales": 898, "label": "898만", "color": (0.32, 0.64, 0.48), "t_in": T_RANK2, "t_num": T_RANK2_NUM},
    {"rank": 1, "key": "toyota", "short": "토요타", "country": "일본", "sales": 1132, "label": "1,132만", "color": (0.86, 0.24, 0.21), "t_in": T_RANK1, "t_num": T_RANK1_NUM},
]

# Camera views with generous Safe Zone framing
V_HOOK = View.fit_points(
    [(118.0, 28.0), (144.0, 44.0), KR_SEOUL_LL],
    W=W, H=H, pad_left=0.08, pad_right=0.14, pad_top=0.22, pad_bottom=0.30, min_width_deg=26.0,
).tilted(16.0, 0.0)

V_STEL = View.fit_points(
    [(-5.0, 38.0), (18.5, 55.0), EU_STEL_LL],
    W=W, H=H, pad_left=0.09, pad_right=0.15, pad_top=0.22, pad_bottom=0.35, min_width_deg=26.0,
).tilted(16.0, 0.0)

V_GM = View.fit_points(
    [(-122.0, 25.0), (-70.0, 49.0), US_DETROIT_LL],
    W=W, H=H, pad_left=0.08, pad_right=0.15, pad_top=0.22, pad_bottom=0.36, min_width_deg=56.0,
).tilted(15.0, 0.0)

V_KR = View.fit_points(
    [(123.5, 32.5), (132.0, 40.0), KR_SEOUL_LL],
    W=W, H=H, pad_left=0.10, pad_right=0.15, pad_top=0.22, pad_bottom=0.36, min_width_deg=11.0,
).tilted(18.0, 0.0)

V_EURASIA = View.fit_points(
    [(8.0, 28.0), (132.0, 56.0), DE_VW_LL, KR_SEOUL_LL],
    W=W, H=H, pad_left=0.06, pad_right=0.14, pad_top=0.24, pad_bottom=0.34, min_width_deg=118.0,
).tilted(12.0, 0.0)

V_VW = View.fit_points(
    [(4.5, 46.5), (16.5, 55.5), DE_VW_LL],
    W=W, H=H, pad_left=0.10, pad_right=0.15, pad_top=0.22, pad_bottom=0.36, min_width_deg=15.0,
).tilted(17.0, 0.0)

V_JP = View.fit_points(
    [(128.5, 30.0), (146.0, 45.5), JP_TOYOTA_LL],
    W=W, H=H, pad_left=0.09, pad_right=0.15, pad_top=0.22, pad_bottom=0.36, min_width_deg=20.0,
).tilted(17.0, 0.0)

V_FINAL = View.fit_points(
    [(122.0, 30.0), (144.0, 43.0), KR_SEOUL_LL, JP_TOYOTA_LL],
    W=W, H=H, pad_left=0.08, pad_right=0.15, pad_top=0.23, pad_bottom=0.35, min_width_deg=26.0,
).tilted(15.0, 0.0)

CAM = (
    CameraPath(V_HOOK, breathe_amp=0.0020)
    .drift(0.0, T_RANK5 - 0.35, zoom=1.06, dpitch=2.5)
    .fly(T_RANK5 - 0.35, T_RANK5 + 0.55, V_STEL, rho=1.22)
    .drift(T_RANK5 + 0.55, T_RANK4 - 0.35, zoom=1.04)
    .fly(T_RANK4 - 0.35, T_RANK4 + 0.65, V_GM, rho=1.24)
    .drift(T_RANK4 + 0.65, T_RANK3 - 0.30, zoom=1.04)
    .fly(T_RANK3 - 0.30, T_RANK3 + 0.65, V_KR, rho=1.25)
    .drift(T_RANK3 + 0.65, T_TWIST - 0.25, zoom=1.05)
    .fly(T_TWIST - 0.25, T_TWIST + 0.70, V_EURASIA, rho=1.18)
    .drift(T_TWIST + 0.70, T_RANK2 - 0.30, zoom=1.02)
    .fly(T_RANK2 - 0.30, T_RANK2 + 0.65, V_VW, rho=1.22)
    .drift(T_RANK2 + 0.65, T_RANK1 - 0.30, zoom=1.04)
    .fly(T_RANK1 - 0.30, T_RANK1 + 0.70, V_JP, rho=1.24)
    .drift(T_RANK1 + 0.70, T_CTA - 0.30, zoom=1.04)
    .fly(T_CTA - 0.30, T_CTA + 0.65, V_FINAL, rho=1.15)
    .drift(T_CTA + 0.65, DURATION, zoom=1.015)
    .punch(T_HOOK_BEAT, 0.28, 0.94)
    .punch(T_RANK5_NUM, 0.25, 0.95)
    .punch(T_RANK4_NUM, 0.25, 0.95)
    .punch(T_RANK3_NUM, 0.30, 0.93)
    .shake(T_RANK3_NUM, dur=0.35, px=11.0, freq=34.0)
    .punch(T_OP_VW, 0.28, 0.94)
    .punch(T_RANK2_NUM, 0.25, 0.95)
    .punch(T_RANK1_NUM, 0.30, 0.93)
    .shake(T_RANK1_NUM, dur=0.35, px=12.0, freq=35.0)
)


def camera(t: float) -> View:
    return CAM(t)


FRAME_CHECKS = [
    (2.0, [("한국", *KR_SEOUL_LL)]),
    (7.5, [("유럽", *EU_STEL_LL)]),
    (13.5, [("미국", *US_DETROIT_LL)]),
    (20.5, [("한국", *KR_SEOUL_LL)]),
    (27.5, [("독일", *DE_VW_LL), ("한국", *KR_SEOUL_LL)]),
    (34.0, [("독일", *DE_VW_LL)]),
    (40.5, [("일본", *JP_TOYOTA_LL)]),
    (48.0, [("한국", *KR_SEOUL_LL), ("일본", *JP_TOYOTA_LL)]),
]


def setup() -> dict:
    # Filter France to European mainland & US to contiguous 48 states for clean flag mapping
    fr_full = geo.country("FRA")
    fr_eu = geo.Shape(
        [r for r in fr_full.rings if np.asarray(r)[:, 0].mean() > -10.0 and np.asarray(r)[:, 1].mean() > 35.0],
        name="France EU",
    )
    us_full = geo.country("USA")
    us_main = geo.Shape(
        [r for r in us_full.rings if -130.0 < np.asarray(r)[:, 0].mean() < -65.0 and 22.0 < np.asarray(r)[:, 1].mean() < 52.0],
        name="USA Mainland",
    )
    nl_full = geo.country("NLD")
    nl_eu = geo.Shape(
        [r for r in nl_full.rings if np.asarray(r)[:, 0].mean() > 0.0 and np.asarray(r)[:, 1].mean() > 45.0],
        name="Netherlands EU",
    )

    cut_dir = os.path.join(HERE, "assets", "cutouts")
    logos = {}
    for name in ("stellantis", "gm", "hyundai", "kia", "vw", "toyota"):
        path = os.path.join(cut_dir, f"{name}.svg")
        logos[name] = assets.load_asset_surface(path, max_size=380, sticker=False)

    return {
        "nl": nl_eu,
        "fr": fr_eu,
        "it": geo.country("ITA"),
        "us": us_main,
        "kr": geo.country("KOR"),
        "de": geo.country("DEU"),
        "jp": geo.country("JPN"),
        "logos": logos,
    }


def _env(t: float, t0: float, t1: float, fi: float = 0.25, fo: float = 0.25) -> float:
    a_in = E.prog(t, t0, t0 + fi)
    a_out = 1.0 - E.prog(t, t1 - fo, t1)
    return E.clamp(min(a_in, a_out))


def _rounded_rect(ctx: cairo.Context, x: float, y: float, w: float, h: float, r: float) -> None:
    r = min(r, w * 0.5, h * 0.5)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def _draw_country_flag(
    fr: CV.Frame,
    shape: geo.Shape,
    flag_code: str,
    alpha: float,
    wipe: float = 1.0,
    border_rgba=BR.GOLD_RGBA,
) -> None:
    if alpha <= 0.01:
        return
    sr = fr.screen_rings(shape.merc_rings)
    if not sr:
        return
    fr.fill_flag(sr, flag_code, alpha=0.92 * alpha, wipe=E.clamp(wipe), preserve_relief=0.14, fit_main_ring=True)
    ctx = fr.ctx
    ctx.save()
    ctx.new_path()
    for ring in sr:
        if len(ring) < 3:
            continue
        ctx.move_to(float(ring[0, 0]), float(ring[0, 1]))
        for x, y in ring[1:]:
            ctx.line_to(float(x), float(y))
        ctx.close_path()
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(0.06, 0.08, 0.12, 0.90 * alpha)
    ctx.set_line_width(7.0)
    ctx.stroke_preserve()
    ctx.set_source_rgba(border_rgba[0] / 255.0, border_rgba[1] / 255.0, border_rgba[2] / 255.0, alpha)
    ctx.set_line_width(3.8)
    ctx.stroke()
    ctx.restore()


def _draw_logo_plate(
    ctx: cairo.Context,
    surf: cairo.ImageSurface,
    cx: float,
    cy: float,
    w: float,
    h: float,
    alpha: float,
    border_rgba=BR.GOLD_RGBA,
    scale: float = 1.0,
    pad_x: float = 20.0,
    pad_y: float = 14.0,
) -> None:
    """Clean archival-cream editorial logo plate centered on (cx, cy) — zero neon glow."""
    if alpha <= 0.01 or scale <= 0.01:
        return
    pw, ph = w * scale, h * scale
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5

    # Soft ground contact shadow
    ctx.save()
    _rounded_rect(ctx, x0 + 4, y0 + 8, pw, ph, 18.0 * scale)
    ctx.set_source_rgba(0.02, 0.04, 0.08, 0.45 * alpha)
    ctx.fill()

    # Crisp Archival Cream plate
    _rounded_rect(ctx, x0, y0, pw, ph, 18.0 * scale)
    ctx.set_source_rgba(0.968, 0.953, 0.914, 0.98 * alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(border_rgba[0] / 255.0, border_rgba[1] / 255.0, border_rgba[2] / 255.0, 0.95 * alpha)
    ctx.set_line_width(4.5 * scale)
    ctx.stroke()

    # Draw vector logo centered with padding
    iw, ih = max(1, surf.get_width()), max(1, surf.get_height())
    avail_w = max(8.0, pw - pad_x * 2.0 * scale)
    avail_h = max(8.0, ph - pad_y * 2.0 * scale)
    sc = min(avail_w / iw, avail_h / ih)
    ctx.translate(cx - iw * sc * 0.5, cy - ih * sc * 0.5)
    ctx.scale(sc, sc)
    ctx.set_source_surface(surf, 0, 0)
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def _draw_dual_hyundai_kia_plate(
    ctx: cairo.Context,
    hyundai_surf: cairo.ImageSurface,
    kia_surf: cairo.ImageSurface,
    cx: float,
    cy: float,
    alpha: float,
    scale: float = 1.0,
) -> None:
    """Paired side-by-side Hyundai + Kia official logos centered cleanly on cx=540."""
    gap = 18.0 * scale
    w_each = 248.0
    h_each = 104.0
    _draw_logo_plate(ctx, hyundai_surf, cx - (w_each * 0.5 * scale + gap * 0.5), cy, w_each, h_each, alpha, BR.GOLD_RGBA, scale=scale, pad_x=18, pad_y=18)
    _draw_logo_plate(ctx, kia_surf, cx + (w_each * 0.5 * scale + gap * 0.5), cy, w_each, h_each, alpha, BR.GOLD_RGBA, scale=scale, pad_x=24, pad_y=18)


def _rank_header(ctx: cairo.Context, text: str, alpha: float, color=BR.WHITE_RGBA, y: float = 312.0) -> None:
    """Single-line centered rank header strictly below SAFE_TOP=275px."""
    if alpha <= 0.01:
        return
    sz = typography.fit_font_size(text, "gmarket_bold", max_width=740.0, start_size=62, min_size=38)
    typography.paint_text(
        ctx,
        text,
        CX,
        y,
        anchor="center",
        alpha=alpha,
        family="gmarket_bold",
        size=sz,
        fill=color,
        stroke_width=9,
        stroke_fill=(10, 14, 22, 245),
        shadow_offset=(0, 6),
        shadow_blur=12,
    )


def _draw_top5_bars(
    ctx: cairo.Context,
    t: float,
    logos: dict[str, cairo.ImageSurface],
    active_rank: int | None,
    alpha: float,
    base_y: float = 1215.0,
    max_h: float = 310.0,
) -> None:
    """Clean cx=540 centered vertical TOP 5 bar chart (수치 + 막대 + 지역/브랜드명 ONLY — zero top-pills/sub-labels)."""
    if alpha <= 0.01:
        return
    n = len(TOP5)
    bar_w = 114.0
    gap = 26.0
    total_w = n * bar_w + (n - 1) * gap  # 674px -> x: 203..877 (strictly inside 160..920, centered on 540!)
    x_start = CX - total_w * 0.5
    max_sales = 1132.0

    # Subtle baseline
    ctx.save()
    ctx.move_to(x_start - 16.0, base_y)
    ctx.line_to(x_start + total_w + 16.0, base_y)
    ctx.set_source_rgba(0.97, 0.95, 0.91, 0.65 * alpha)
    ctx.set_line_width(3.0)
    ctx.stroke()
    ctx.restore()

    for idx, item in enumerate(TOP5):
        if t < item["t_in"] - 0.05:
            continue
        bx = x_start + idx * (bar_w + gap)
        bcx = bx + bar_w * 0.5
        grow = E.out_cubic(E.prog(t, item["t_in"] + 0.15, item["t_num"] + 0.45))
        bh = max(14.0, (item["sales"] / max_sales) * max_h * grow)
        by = base_y - bh
        is_active = (active_rank == item["rank"])
        is_kr = (item["rank"] == 3)
        bar_alpha = alpha * (1.0 if (is_active or active_rank is None or is_kr) else 0.72)

        r, g, b = item["color"]
        # Shadow
        ctx.save()
        _rounded_rect(ctx, bx + 4, by + 5, bar_w, bh, 10.0)
        ctx.set_source_rgba(0.02, 0.04, 0.08, 0.40 * bar_alpha)
        ctx.fill()

        # Bar fill
        _rounded_rect(ctx, bx, by, bar_w, bh, 10.0)
        ctx.set_source_rgba(r, g, b, 0.96 * bar_alpha)
        ctx.fill_preserve()

        # Clean border (bright gold highlight for active or Korea)
        if is_active or is_kr:
            ctx.set_source_rgba(1.0, 0.85, 0.30, 0.98 * bar_alpha)
            ctx.set_line_width(4.0)
        else:
            ctx.set_source_rgba(0.08, 0.10, 0.15, 0.90 * bar_alpha)
            ctx.set_line_width(2.5)
        ctx.stroke()
        ctx.restore()

        # Numeric value directly above bar (live count-up)
        shown_val = int(round(item["sales"] * grow))
        val_txt = f"{shown_val:,}만"
        typography.paint_text(
            ctx,
            val_txt,
            bcx,
            by - 22.0,
            anchor="center",
            alpha=bar_alpha,
            family="gmarket_bold",
            size=26 if (is_active or is_kr) else 23,
            fill=BR.GOLD_RGBA if (is_active or is_kr) else BR.WHITE_RGBA,
            stroke_width=5,
            stroke_fill=(10, 14, 22, 245),
        )

        # Clean brand name directly below baseline (zero sub-labels!)
        typography.paint_text(
            ctx,
            item["short"],
            bcx,
            base_y + 28.0,
            anchor="center",
            alpha=bar_alpha,
            family="gmarket_bold",
            size=22,
            fill=BR.GOLD_RGBA if is_kr else BR.WHITE_RGBA,
            stroke_width=5,
            stroke_fill=(10, 14, 22, 240),
        )


def _draw_profit_duel(
    ctx: cairo.Context,
    t: float,
    logos: dict[str, cairo.ImageSurface],
    alpha: float,
) -> None:
    """Clean cx=540 centered 2-column 2025 operating profit comparison (현대·기아 20.5조 vs 폭스바겐 15.2조)."""
    if alpha <= 0.01:
        return
    base_y = 1210.0
    max_h = 310.0
    bar_w = 210.0
    gap = 96.0
    left_cx = CX - (bar_w * 0.5 + gap * 0.5)   # 387.0
    right_cx = CX + (bar_w * 0.5 + gap * 0.5)  # 693.0

    # Baseline
    ctx.save()
    ctx.move_to(left_cx - bar_w * 0.6, base_y)
    ctx.line_to(right_cx + bar_w * 0.6, base_y)
    ctx.set_source_rgba(0.97, 0.95, 0.91, 0.70 * alpha)
    ctx.set_line_width(3.5)
    ctx.stroke()
    ctx.restore()

    p_kr = E.out_cubic(E.prog(t, T_OP_PROFIT - 0.15, T_OP_PROFIT + 0.85))
    p_vw = E.out_cubic(E.prog(t, T_OP_PROFIT + 0.15, T_OP_VW + 0.55))

    cols = [
        (left_cx, 20.5, p_kr, (0.96, 0.75, 0.22), BR.GOLD_RGBA, "현대·기아", "hyundai"),
        (right_cx, 15.2, p_vw, (0.32, 0.64, 0.48), BR.WHITE_RGBA, "폭스바겐", "vw"),
    ]
    for bcx, val, prog, (r, g, b), txt_col, name, lkey in cols:
        bh = max(18.0, (val / 22.0) * max_h * prog)
        bx = bcx - bar_w * 0.5
        by = base_y - bh
        ctx.save()
        _rounded_rect(ctx, bx + 5, by + 6, bar_w, bh, 14.0)
        ctx.set_source_rgba(0.02, 0.04, 0.08, 0.42 * alpha)
        ctx.fill()
        _rounded_rect(ctx, bx, by, bar_w, bh, 14.0)
        ctx.set_source_rgba(r, g, b, 0.96 * alpha)
        ctx.fill_preserve()
        ctx.set_source_rgba(1.0, 0.92, 0.55, 0.95 * alpha) if val > 18 else ctx.set_source_rgba(0.10, 0.13, 0.18, 0.90 * alpha)
        ctx.set_line_width(4.0)
        ctx.stroke()
        ctx.restore()

        shown = val * prog
        typography.paint_text(
            ctx, f"{shown:.1f}조 원", bcx, by - 28.0, anchor="center", alpha=alpha,
            family="gmarket_bold", size=38, fill=txt_col,
            stroke_width=7, stroke_fill=(10, 14, 22, 245),
        )
        # Small clean logo badge inside/centered on upper bar
        if bh > 90.0:
            _draw_logo_plate(ctx, logos[lkey], bcx, by + 56.0, 136.0, 62.0, alpha * prog, border_rgba=txt_col, scale=1.0, pad_x=12, pad_y=10)

        typography.paint_text(
            ctx, name, bcx, base_y + 34.0, anchor="center", alpha=alpha,
            family="gmarket_bold", size=30, fill=txt_col,
            stroke_width=6, stroke_fill=(10, 14, 22, 245),
        )


def draw(fr: CV.Frame, state: dict | None = None) -> None:
    if state is None:
        state = setup()
    t = fr.t
    ctx = fr.ctx
    logos = state["logos"]

    # Map grading + 2.5D perspective
    fr.grade_era(vintage=0.0, darken=0.18)

    # Pre-tilt map flag layers (world-locked via Frame.fill_flag!)
    if t < T_RANK5 + 0.25:
        ha = _env(t, 0.0, T_RANK5 + 0.25, fi=0.01, fo=0.35)
        _draw_country_flag(fr, state["kr"], "KR", ha, wipe=E.out_cubic(E.prog(t, 0.05, 0.90)), border_rgba=BR.GOLD_RGBA)
    if T_RANK5 - 0.30 <= t <= T_RANK4 + 0.25:
        a = _env(t, T_RANK5 - 0.30, T_RANK4 + 0.25, fi=0.35, fo=0.35)
        wp = E.out_cubic(E.prog(t, T_RANK5, T_RANK5 + 1.10))
        _draw_country_flag(fr, state["nl"], "NL", a, wipe=wp, border_rgba=BR.GOLD_RGBA)
        _draw_country_flag(fr, state["fr"], "FR", a * 0.92, wipe=wp, border_rgba=BR.WHITE_RGBA)
        _draw_country_flag(fr, state["it"], "IT", a * 0.92, wipe=wp, border_rgba=BR.WHITE_RGBA)
    if T_RANK4 - 0.30 <= t <= T_RANK3 + 0.25:
        a = _env(t, T_RANK4 - 0.30, T_RANK3 + 0.25, fi=0.35, fo=0.35)
        _draw_country_flag(fr, state["us"], "US", a, wipe=E.out_cubic(E.prog(t, T_RANK4, T_RANK4 + 1.15)), border_rgba=BR.GOLD_RGBA)
    if T_RANK3 - 0.30 <= t <= T_RANK2 + 0.25:
        a = _env(t, T_RANK3 - 0.30, T_RANK2 + 0.25, fi=0.35, fo=0.35)
        _draw_country_flag(fr, state["kr"], "KR", a, wipe=E.out_cubic(E.prog(t, T_RANK3, T_RANK3 + 0.95)), border_rgba=BR.GOLD_RGBA)
    if T_TWIST - 0.15 <= t <= T_RANK1 + 0.25:
        a = _env(t, T_TWIST - 0.15, T_RANK1 + 0.25, fi=0.35, fo=0.35)
        _draw_country_flag(fr, state["de"], "DE", a, wipe=E.out_cubic(E.prog(t, T_TWIST + 0.3, T_TWIST + 1.2)), border_rgba=BR.CRIMSON_RGBA)
    if T_RANK1 - 0.30 <= t <= DURATION:
        jp_a = _env(t, T_RANK1 - 0.30, T_CTA + 0.35, fi=0.30, fo=0.35)
        _draw_country_flag(fr, state["jp"], "JP", jp_a, wipe=E.out_cubic(E.prog(t, T_RANK1, T_RANK1 + 1.05)), border_rgba=BR.CRIMSON_RGBA)
        if t >= T_CTA - 0.30:
            _draw_country_flag(fr, state["kr"], "KR", E.prog(t, T_CTA - 0.30, T_CTA + 0.35), wipe=1.0, border_rgba=BR.GOLD_RGBA)

    # Arc connecting Korea -> Germany during the profit twist
    if T_TWIST <= t <= T_RANK2:
        arc_p = E.out_cubic(E.prog(t, T_TWIST + 0.3, T_OP_PROFIT + 0.2))
        arc_a = _env(t, T_TWIST, T_RANK2, fi=0.25, fo=0.30)
        fr.arc(KR_SEOUL_LL, DE_VW_LL, progress=arc_p, color="#FFD44C", width=5.0, bend=0.22, alpha=arc_a)

    # Full-bleed 2.5D tilt
    fr.apply_perspective_25d(sky_hex="#07101C")

    # ============================================================
    # BEAT 1 (0.00 - 4.75s): 3-in-1 Hook — Hyundai/Kia vs US GM
    # ============================================================
    if t < T_RANK5:
        ha = _env(t, 0.0, T_RANK5, fi=0.01, fo=0.35)
        BR.hook_banner(
            ctx, HOOK_LINES[0], HOOK_LINES[1], kicker=HOOK_KICKER,
            W=W, y=412.0, scale=1.0 + 0.022 * math.sin(t * 7.0), alpha=ha, t=t,
        )
        # Visual 0-2s beat: Hyundai+Kia official logos rising above GM!
        logo_in = E.out_back(E.prog(t, 0.25, 0.90))
        _draw_dual_hyundai_kia_plate(ctx, logos["hyundai"], logos["kia"], CX, 705.0, alpha=ha, scale=0.92 * logo_in)
        vs_a = E.prog(t, 1.35, 1.75) * ha
        if vs_a > 0.01:
            typography.paint_text(
                ctx, "VS", CX, 835.0, anchor="center", alpha=vs_a,
                family="gmarket_bold", size=44, fill=BR.CRIMSON_RGBA,
                stroke_width=8, stroke_fill=(10, 14, 22, 245),
            )
            _draw_logo_plate(ctx, logos["gm"], CX, 950.0, 146.0, 128.0, alpha=vs_a * 0.95, border_rgba=BR.CRIMSON_RGBA, scale=E.out_back(E.prog(t, 1.35, 1.85)), pad_x=16, pad_y=14)

    # ============================================================
    # BEAT 2 (4.75 - 10.60s): #5 Stellantis (548만 대)
    # ============================================================
    if T_RANK5 - 0.15 <= t <= T_RANK4 + 0.05:
        a = _env(t, T_RANK5 - 0.15, T_RANK4 + 0.05, fi=0.28, fo=0.25)
        _rank_header(ctx, "5위 · 스텔란티스", a, color=BR.WHITE_RGBA)
        sc = E.out_back(E.prog(t, T_RANK5 + 0.15, T_RANK5 + 0.65))
        _draw_logo_plate(ctx, logos["stellantis"], CX, 465.0, 440.0, 118.0, alpha=a, border_rgba=BR.GOLD_RGBA, scale=sc, pad_x=24, pad_y=18)

    # ============================================================
    # BEAT 3 (10.55 - 17.00s): #4 GM (618만 대)
    # ============================================================
    if T_RANK4 - 0.15 <= t <= T_RANK3 + 0.05:
        a = _env(t, T_RANK4 - 0.15, T_RANK3 + 0.05, fi=0.28, fo=0.25)
        _rank_header(ctx, "4위 · 미국 GM", a, color=BR.WHITE_RGBA)
        sc = E.out_back(E.prog(t, T_RANK4 + 0.15, T_RANK4 + 0.65))
        _draw_logo_plate(ctx, logos["gm"], CX, 470.0, 175.0, 155.0, alpha=a, border_rgba=BR.GOLD_RGBA, scale=sc, pad_x=20, pad_y=16)

    # ============================================================
    # BEAT 4 (16.95 - 24.95s): #3 Hyundai-Kia (727만 대)
    # ============================================================
    if T_RANK3 - 0.15 <= t <= T_TWIST + 0.05:
        a = _env(t, T_RANK3 - 0.15, T_TWIST + 0.05, fi=0.28, fo=0.25)
        _rank_header(ctx, "3위 · 한국 현대·기아", a, color=BR.GOLD_RGBA)
        sc = E.out_back(E.prog(t, T_RANK3_HK - 0.35, T_RANK3_HK + 0.25))
        _draw_dual_hyundai_kia_plate(ctx, logos["hyundai"], logos["kia"], CX, 468.0, alpha=a, scale=sc)

    # ============================================================
    # BEAT 5 (24.90 - 31.18s): 2025 Operating Profit Twist!
    # ============================================================
    if T_TWIST - 0.15 <= t <= T_RANK2 + 0.05:
        a = _env(t, T_TWIST - 0.15, T_RANK2 + 0.05, fi=0.25, fo=0.25)
        # Hide top header while Simon Cowell PiP meme is on screen (29.25..30.90s)
        hdr_a = a * (1.0 - E.prog(t, T_OP_VW - 0.25, T_OP_VW - 0.05))
        _rank_header(ctx, "2025 영업이익은 세계 2위!", hdr_a, color=BR.CRIMSON_RGBA)
        duel_a = a * E.prog(t, T_OP_PROFIT - 0.45, T_OP_PROFIT - 0.10)
        _draw_profit_duel(ctx, t, logos, duel_a)

    # ============================================================
    # BEAT 6 (31.15 - 36.90s): #2 Volkswagen Group (898만 대)
    # ============================================================
    if T_RANK2 - 0.15 <= t <= T_RANK1 + 0.05:
        a = _env(t, T_RANK2 - 0.15, T_RANK1 + 0.05, fi=0.28, fo=0.25)
        _rank_header(ctx, "2위 · 독일 폭스바겐", a, color=BR.WHITE_RGBA)
        sc = E.out_back(E.prog(t, T_RANK2 + 0.15, T_RANK2 + 0.65))
        _draw_logo_plate(ctx, logos["vw"], CX, 470.0, 175.0, 155.0, alpha=a, border_rgba=BR.GOLD_RGBA, scale=sc, pad_x=20, pad_y=16)

    # ============================================================
    # BEAT 7 (36.85 - 44.90s): #1 Toyota Group (1,132만 대)
    # ============================================================
    if T_RANK1 - 0.15 <= t <= T_CTA + 0.05:
        a = _env(t, T_RANK1 - 0.15, T_CTA + 0.05, fi=0.28, fo=0.25)
        _rank_header(ctx, "1위 · 일본 토요타", a, color=BR.CRIMSON_RGBA)
        sc = E.out_back(E.prog(t, T_RANK1 + 0.15, T_RANK1 + 0.65))
        _draw_logo_plate(ctx, logos["toyota"], CX, 470.0, 225.0, 158.0, alpha=a, border_rgba=BR.CRIMSON_RGBA, scale=sc, pad_x=22, pad_y=16)

    # ============================================================
    # Progressive TOP 5 Bar Ladder (active during Ranks 5..1, hidden during Profit Twist & CTA)
    # ============================================================
    if T_RANK5 - 0.10 <= t < T_TWIST:
        bar_a = _env(t, T_RANK5 - 0.10, T_TWIST, fi=0.25, fo=0.22)
        active = 5 if t < T_RANK4 else (4 if t < T_RANK3 else 3)
        _draw_top5_bars(ctx, t, logos, active_rank=active, alpha=bar_a)
    elif T_RANK2 - 0.10 <= t < T_CTA:
        bar_a = _env(t, T_RANK2 - 0.10, T_CTA, fi=0.25, fo=0.25)
        active = 2 if t < T_RANK1 else 1
        _draw_top5_bars(ctx, t, logos, active_rank=active, alpha=bar_a)

    # ============================================================
    # BEAT 8 (44.85 - 51.60s): Debate CTA Card (cx = 540, zero begging)
    # ============================================================
    if t >= T_CTA - 0.15:
        cta_a = E.prog(t, T_CTA - 0.15, T_CTA + 0.35)
        _draw_logo_plate(ctx, logos["hyundai"], CX - 195.0, 445.0, 210.0, 96.0, alpha=cta_a * 0.96, border_rgba=BR.GOLD_RGBA, pad_x=16, pad_y=16)
        typography.paint_text(
            ctx, "VS", CX, 445.0, anchor="center", alpha=cta_a,
            family="gmarket_bold", size=40, fill=BR.CRIMSON_RGBA,
            stroke_width=8, stroke_fill=(10, 14, 22, 245),
        )
        _draw_logo_plate(ctx, logos["vw"], CX + 195.0, 445.0, 210.0, 96.0, alpha=cta_a * 0.96, border_rgba=BR.WHITE_RGBA, pad_x=16, pad_y=12)
        typography.paint_text(
            ctx, "727만 대 vs 898만 대", CX, 548.0, anchor="center", alpha=cta_a,
            family="gmarket_bold", size=44, fill=BR.GOLD_RGBA,
            stroke_width=8, stroke_fill=(10, 14, 22, 245),
        )
        BR.cta_question_card(
            ctx,
            "현대·기아, 세계 2위 오를까?",
            option_a="2위 역전 가능!",
            option_b="폭스바겐 벽 높다",
            kicker="댓글로 알려주세요",
            W=W,
            y=1085.0,
            scale=1.0,
            alpha=cta_a,
            t=t,
        )
