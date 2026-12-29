"""Ep.11: 일본에 프리츠커상 건축물이 제일 많은 도시 TOP 4 (Real Cutout 2.8D Edition — Glow-Free Varied Rises).

Visual & Audio Upgrade Highlights:
- Channel Signature BGM: `MUSIC = ("signature", -15.0)` — original playful-mystery pizzicato/marimba groove
  crafted specifically to sit cleanly beneath Korean narration with zero Content ID risk.
- ZERO colored neon rim-glow, ZERO glowing gradient pads, ZERO sparkle/beacon dots around building cutouts:
  pure razor-sharp photorealistic building cutouts anchored naturally with realistic oblique ground cast shadows
  and matte contact shadows in 2.8D map space.
- ONE-BY-ONE Individual Building Rise Choreography with 4 Distinct Architectural Motion Styles:
  1. `"ground_rise"`: Crisp vertical ground-plane emergence with elastic settle + subtle matte datum ring.
  2. `"popup_unfold"`: Architectural pop-up book hinge-standup off the tilted map plane.
  3. `"blueprint_reveal"`: Razor-thin matte ivory drafting rule sweeps upward revealing the real building behind it.
  4. `"spring_drop"`: Precision architectural scale-model drop from above with tightening shadow and crisp settle.
- Rich Architect & Building Storytelling across Japan's Top 4 Pritzker Cities (11 real architectural cutouts):
  - 4위 나오시마 (10채+): 베네세 하우스 (안도 다다오 · 1995), 우미노에키 (SANAA · 2010)
  - 3위 교토 (15채+): 교토 콘서트홀 (이소자키 아라타 · 2019), 국립근대미술관 (마키 후미히코 · 1993)
  - 2위 오사카 (25채+): 빛의 교회 (안도 다다오 · 1995), 텐포잔 문화관 (안도 다다오 · 1995)
  - 1위 도쿄 (80채+): 요요기 경기장 & 후지TV 본사 (단게 겐조 · 1987), 프라다 아오야마 (헤르조그&드뫼롱 · 2001),
    스미다 호쿠사이 미술관 (SANAA · 2010) + 도쿄도청사 (단게 겐조 · 1987)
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
MUSIC = ("signature", -15.0)
DURATION = 59.20

# Exact word-locked timestamps from Whisper alignment (total speech end: 58.20s)
T_PRITZKER = WDS.at("프리츠커상!")      # 1.40
T_JAPAN9 = WDS.at("9명을")             # 2.94
T_RANK4 = WDS.at("4위는")              # 7.32
T_NAOSHIMA = WDS.at("나오시마!")        # 9.70
T_ANDO_BEN = WDS.at("안도")            # 12.30
T_SANAA_MAR = WDS.at("사나의")         # 14.18
T_RANK3 = WDS.at("3위는")              # 18.20
T_KYOTO_CON = WDS.at("원통")           # 20.58
T_KYOTO_MOM = WDS.at("격자")           # 23.58
T_RANK2 = WDS.at("2위는")              # 28.04
T_OSAKA_LGT = WDS.at("콘크리트")       # 31.72
T_OSAKA_TMP = WDS.at("바다")           # 34.04
T_RANK1 = WDS.at("압도적")             # 39.36
T_TANGE_YOY = WDS.at("최초") - 0.35    # 42.55 ("일본 최초 수상자 단게 겐조")
T_TANGE_FUJ = WDS.at("공중")           # 45.42
T_PRADA = WDS.at("다이아몬드")         # 47.50
T_HOKUSAI = WDS.at("종이접기")         # 49.58
T_WALK = WDS.at("걸어서")              # 51.98
T_CTA = WDS.at("9명") - 0.85           # 53.33 ("일본 9명 대 한국 0명!")

# 3-in-1 Opening Hook metadata (QA item #2)
HOOK_KICKER = "프리츠커상 세계 최다 9명 일본"
HOOK_LINES = ("일본 프리츠커 건축", "1위 도시는 어디?!")

# Boxless 70px Gmarket Sans Bold kinetic subtitles
SUBTITLES = WDS.build_subtitles(max_words=4, max_chars=13)
HIGHLIGHTS = {
    "프리츠커상!": brand.GOLD_RGBA,
    "9명을": brand.CRIMSON_RGBA,
    "나오시마!": brand.GOLD_RGBA,
    "안도": brand.GOLD_RGBA,
    "다다오의": brand.GOLD_RGBA,
    "베네세": brand.GOLD_RGBA,
    "사나의": brand.GOLD_RGBA,
    "10채가": brand.CRIMSON_RGBA,
    "교토!": brand.GOLD_RGBA,
    "이소자키": brand.GOLD_RGBA,
    "아라타": brand.GOLD_RGBA,
    "마키": brand.GOLD_RGBA,
    "후미히코": brand.GOLD_RGBA,
    "15채": brand.CRIMSON_RGBA,
    "오사카!": brand.GOLD_RGBA,
    "빛의": brand.GOLD_RGBA,
    "교회와,": brand.GOLD_RGBA,
    "텐포잔": brand.GOLD_RGBA,
    "25채": brand.CRIMSON_RGBA,
    "도쿄,": brand.GOLD_RGBA,
    "80채": brand.CRIMSON_RGBA,
    "단게": brand.GOLD_RGBA,
    "겐조의": brand.GOLD_RGBA,
    "요요기": brand.GOLD_RGBA,
    "후지TV": brand.GOLD_RGBA,
    "프라다": brand.GOLD_RGBA,
    "아오야마,": brand.GOLD_RGBA,
    "스미다": brand.GOLD_RGBA,
    "호쿠사이": brand.GOLD_RGBA,
    "9명": brand.GOLD_RGBA,
    "0명!": brand.CRIMSON_RGBA,
}

# 1 verified text-free GIPHY reaction meme (1.80s = 3.0% <= 20%)
MEMES = [
    dict(
        at=51.45,
        duration=1.80,
        src="wow_amazed.mp4",
        mode="pip",
        position="top_right",
        top_text="도보 10분 거리에",
        bottom_text="프리츠커 거장작이?!",
        sfx=[("what", 0.0), ("vine_boom", 0.14)],
    ),
]

# Tactile SFX matched to each building's distinct rise style (ZERO visual gimmicks, crisp tactile audio)
SFX = [
    (0.08, "boom", {"gain": 0.48}),
    (0.55, "earth_slam", {"dur": 0.65, "gain": 0.56}),
    (2.10, "paper_flip", {"gain": 0.48}),
    (3.60, "pop", {"gain": 0.50}),
    # 4위 나오시마
    (T_RANK4 - 0.10, "whoosh", {"dur": 0.55, "gain": 0.44}),
    (T_ANDO_BEN - 0.10, "paper_flip", {"gain": 0.52}),
    (T_ANDO_BEN + 0.18, "pop", {"gain": 0.54}),
    (T_SANAA_MAR, "swish", {"dur": 0.34, "gain": 0.44}),
    (T_SANAA_MAR + 0.58, "ding", {"gain": 0.46}),
    # 3위 교토
    (T_RANK3 - 0.10, "whoosh", {"dur": 0.58, "gain": 0.46}),
    (T_KYOTO_CON, "earth_slam", {"dur": 0.72, "gain": 0.68}),
    (T_KYOTO_MOM, "swish", {"dur": 0.28, "gain": 0.40}),
    (T_KYOTO_MOM + 0.32, "thump", {"gain": 0.58}),
    # 2위 오사카
    (T_RANK2 - 0.10, "whoosh", {"dur": 0.52, "gain": 0.44}),
    (T_OSAKA_LGT, "swish", {"dur": 0.36, "gain": 0.44}),
    (T_OSAKA_LGT + 0.62, "ding", {"gain": 0.48}),
    (T_OSAKA_TMP, "earth_slam", {"dur": 0.76, "gain": 0.72}),
    # 1위 도쿄 (4 individual varied rises!)
    (T_RANK1 - 0.12, "whoosh", {"dur": 0.66, "gain": 0.50}),
    (T_RANK1 + 0.35, "boom", {"gain": 0.58}),
    (T_TANGE_YOY, "paper_flip", {"gain": 0.52}),
    (T_TANGE_YOY + 0.22, "pop", {"gain": 0.56}),
    (T_TANGE_FUJ, "earth_slam", {"dur": 0.74, "gain": 0.72}),
    (T_PRADA, "swish", {"dur": 0.26, "gain": 0.42}),
    (T_PRADA + 0.30, "thump", {"gain": 0.60}),
    (T_HOKUSAI, "swish", {"dur": 0.34, "gain": 0.44}),
    (T_HOKUSAI + 0.58, "ding", {"gain": 0.48}),
    # Finale CTA
    (T_CTA - 0.12, "whoosh", {"dur": 0.68, "gain": 0.48}),
    (T_CTA + 1.10, "ding", {"gain": 0.48}),
]

# Exact Japanese & Korean city coordinates (lon, lat)
NAOSHIMA_LL = (133.99, 34.46)
KYOTO_LL = (135.77, 35.01)
OSAKA_LL = (135.50, 34.69)
TOKYO_LL = (139.70, 35.68)
SEOUL_LL = (126.98, 37.56)

# Dynamic 2.8D Tilted Camera Views (continuous motion, ZERO black margins!)
V_JAPAN_OPEN = View.fit_points(
    [NAOSHIMA_LL, OSAKA_LL, KYOTO_LL, TOKYO_LL, (132.5, 33.4), (141.0, 37.2)],
    W=W, H=H, pad_left=0.09, pad_right=0.14, pad_top=0.34, pad_bottom=0.22, min_width_deg=9.8,
).tilted(22.5, -2.0)

V_NAOSHIMA = View.at(133.99, 34.48, 2.35, pitch=25.5, bearing=-2.5)
V_KYOTO = View.at(135.76, 35.01, 2.25, pitch=26.0, bearing=2.2)
V_OSAKA = View.at(135.48, 34.69, 2.25, pitch=26.0, bearing=-2.2)
V_TOKYO = View.at(139.72, 35.67, 2.35, pitch=26.5, bearing=2.0)

V_FINALE_KR_JP = View.fit_points(
    [SEOUL_LL, NAOSHIMA_LL, OSAKA_LL, KYOTO_LL, TOKYO_LL, (126.2, 33.8), (141.2, 38.2)],
    W=W, H=H, pad_left=0.09, pad_right=0.14, pad_top=0.27, pad_bottom=0.32, min_width_deg=14.8,
).tilted(20.5, 1.0)

CAM = (
    CameraPath(V_JAPAN_OPEN, breathe_amp=0.0020)
    .drift(0.0, 6.95, zoom=1.07, dpitch=2.0, dbearing=1.8)
    .fly(6.95, 7.90, V_NAOSHIMA, rho=1.22)
    .drift(7.90, 17.85, zoom=1.05, dbearing=1.6)
    .fly(17.85, 18.80, V_KYOTO, rho=1.22)
    .drift(18.80, 27.80, zoom=1.05, dbearing=-1.5)
    .fly(27.80, 28.65, V_OSAKA, rho=1.20)
    .drift(28.65, 39.00, zoom=1.05, dbearing=1.5)
    .fly(39.00, 40.05, V_TOKYO, rho=1.26)
    .drift(40.05, 53.00, zoom=1.06, dbearing=-1.8)
    .fly(53.00, 54.15, V_FINALE_KR_JP, rho=1.20)
    .drift(54.15, DURATION, zoom=1.02)
    # Subtle kinetic camera punches synced only to seismic ground_rise & landing moments
    .punch(0.55, 0.24, 0.96)
    .punch(T_KYOTO_CON, 0.26, 0.95)
    .shake(T_KYOTO_CON, dur=0.26, px=8.0, freq=34.0)
    .punch(T_OSAKA_TMP, 0.28, 0.95)
    .shake(T_OSAKA_TMP, dur=0.28, px=9.0, freq=34.0)
    .punch(T_RANK1 + 0.35, 0.28, 0.95)
    .punch(T_TANGE_FUJ, 0.28, 0.95)
    .shake(T_TANGE_FUJ, dur=0.28, px=9.0, freq=34.0)
    .punch(T_PRADA + 0.30, 0.22, 0.96)
)


def camera(t: float) -> View:
    return CAM(t)


FRAME_CHECKS = [
    (3.5, [("도쿄", *TOKYO_LL), ("오사카", *OSAKA_LL), ("교토", *KYOTO_LL), ("나오시마", *NAOSHIMA_LL)]),
    (13.5, [("나오시마", *NAOSHIMA_LL)]),
    (22.5, [("교토", *KYOTO_LL)]),
    (33.5, [("오사카", *OSAKA_LL)]),
    (46.0, [("도쿄", *TOKYO_LL)]),
    (56.0, [("서울", *SEOUL_LL), ("나오시마", *NAOSHIMA_LL), ("오사카", *OSAKA_LL), ("도쿄", *TOKYO_LL)]),
]


# Clean glow-free asset cache: (main_cutout_surface, oblique_shadow_surface) ONLY — ZERO rim glow!
_BLDG_CACHE: dict[str, tuple[cairo.ImageSurface, cairo.ImageSurface]] = {}


def _load_building_clean(filename: str) -> tuple[cairo.ImageSurface, cairo.ImageSurface]:
    """Loads a real building PNG cutout + clean natural shadow silhouette (ZERO neon rim glow!)."""
    if filename in _BLDG_CACHE:
        return _BLDG_CACHE[filename]
    path = os.path.join(BLDG_DIR, filename)
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    pad = 12
    cw, ch = w + pad * 2, h + pad * 2

    main_im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    main_im.paste(im, (pad, pad), im)

    # Pure dark natural ground-cast shadow ONLY (no colorful glow halo!)
    alpha_ch = main_im.split()[3]
    sh_alpha = alpha_ch.filter(ImageFilter.GaussianBlur(radius=4))
    sh_im = Image.new("RGBA", (cw, ch), (4, 8, 14, 0))
    sh_im.putalpha(sh_alpha)

    pair = (_pil_to_cairo(main_im), _pil_to_cairo(sh_im))
    _BLDG_CACHE[filename] = pair
    return pair


def setup() -> dict:
    for fn in (
        "naoshima_benesse.png",
        "naoshima_marine.png",
        "kyoto_concert.png",
        "kyoto_momak.png",
        "osaka_light_cross.png",
        "osaka_tempozan.png",
        "tokyo_yoyogi.png",
        "tokyo_fujitv.png",
        "tokyo_prada.png",
        "tokyo_hokusai.png",
        "tokyo_metro.png",
    ):
        _load_building_clean(fn)

    return {
        "jp": geo.country("Japan"),
        "kr": geo.country("South Korea"),
    }


def _header(ctx: cairo.Context, title: str, sub: str, alpha: float) -> None:
    """Clean editorial header STRICTLY below mobile Shorts top bar (y=292 >= 275px!)."""
    if alpha <= 0.01:
        return
    typography.paint_text(
        ctx, title, 540.0, 292.0, anchor="center", alpha=alpha,
        family="gmarket_bold", size=46, fill=(255, 255, 255, 255),
        stroke_width=7, stroke_fill=(12, 16, 24, 245), shadow_offset=(0, 5), shadow_blur=10,
    )
    if sub:
        typography.paint_text(
            ctx, sub, 540.0, 344.0, anchor="center", alpha=alpha * 0.96,
            family="gmarket_bold", size=27, fill=brand.GOLD_RGBA,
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


def _tint_country(fr: Frame, shape: geo.Shape, color_hex: str, alpha: float, fill_alpha: float = 0.22) -> None:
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
    ctx.save()
    _trace_rings(ctx, sr)
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.55 * alpha)
    ctx.set_line_width(2.0)
    ctx.stroke()
    ctx.restore()


def _draw_contact_pad(
    ctx: cairo.Context,
    bx: float,
    by: float,
    rx: float,
    progress: float,
    *,
    dt: float = 10.0,
    show_ripple: bool = False,
    alpha: float = 1.0,
) -> None:
    """Clean matte ground contact shadow + optional thin matte architectural datum ring (ZERO glowing gradient!)."""
    p = E.clamp(progress)
    if p <= 0.01 or alpha <= 0.01:
        return
    ctx.save()
    ctx.translate(bx, by + 2.0)
    ctx.scale(1.0, 0.34)
    # Soft matte dark contact shadow right under building base (grounds photo realistically onto satellite map)
    rg = cairo.RadialGradient(0.0, 0.0, 2.0, 0.0, 0.0, rx)
    rg.add_color_stop_rgba(0.0, 0.02, 0.04, 0.08, 0.52 * alpha * p)
    rg.add_color_stop_rgba(0.65, 0.02, 0.04, 0.08, 0.22 * alpha * p)
    rg.add_color_stop_rgba(1.0, 0.02, 0.04, 0.08, 0.0)
    ctx.set_source(rg)
    ctx.arc(0.0, 0.0, rx, 0.0, math.tau)
    ctx.fill()

    # Optional crisp matte white architectural ripple ring on seismic ground_rise (NO neon glow!)
    if show_ripple and 0.0 <= dt < 0.95:
        u = dt / 0.95
        eu = E.out_cubic(u)
        ra = ((1.0 - u) ** 1.6) * 0.55 * alpha
        ctx.set_source_rgba(0.96, 0.94, 0.88, ra)
        ctx.set_line_width(max(1.2, 4.0 * (1.0 - eu)))
        ctx.arc(0.0, 0.0, rx * (0.45 + 1.15 * eu), 0.0, math.tau)
        ctx.stroke()
    ctx.restore()


def _draw_building_shadow_varied(
    ctx: cairo.Context,
    bx: float,
    by: float,
    filename: str,
    target_h: float,
    *,
    style: str = "ground_rise",
    progress: float = 1.0,
    alpha: float = 1.0,
    max_w: float | None = None,
) -> None:
    """Pass 1: Draws ONLY the natural oblique cast ground shadow so shadows never overlap adjacent buildings."""
    p = E.clamp(progress)
    if p <= 0.01 or alpha <= 0.01 or target_h < 10.0:
        return
    main_s, sh_s = _load_building_clean(filename)
    sw, sh = float(main_s.get_width()), float(main_s.get_height())
    vis_w_src, vis_h_src = max(1.0, sw - 24.0), max(1.0, sh - 24.0)
    sc = target_h / vis_h_src
    if max_w is not None and vis_w_src * sc > max_w:
        sc = max_w / vis_w_src
    dw, dh = sw * sc, sh * sc
    pad_sc = 12.0 * sc

    rise = E.out_cubic(p)
    sh_alpha = 0.42 * alpha * rise
    y_shift = 0.0
    sy_scale = 1.0
    if style == "ground_rise":
        y_shift = (1.0 - rise) * (vis_h_src * sc * 1.02)
    elif style == "popup_unfold":
        sy_scale = 0.12 + 0.88 * E.out_back(p, s=1.15)
    elif style == "blueprint_reveal":
        sy_scale = rise
    elif style == "spring_drop":
        # Shadow starts wider/softer while model is in midair, then snaps crisp on touchdown!
        air = max(0.0, 1.0 - E.out_cubic(min(1.0, p / 0.72)))
        sh_alpha = (0.16 + 0.28 * (1.0 - air)) * alpha
        sy_scale = 0.65 + 0.35 * (1.0 - air)

    ctx.save()
    ctx.translate(bx, by + 2.0)
    ctx.transform(cairo.Matrix(1.0, 0.0, 0.62, 0.30 * max(0.05, sy_scale), 0.0, 0.0))
    ctx.translate(-dw * 0.5, -dh + pad_sc + y_shift)
    ctx.scale(sc, sc)
    pat = cairo.SurfacePattern(sh_s)
    pat.set_filter(cairo.FILTER_BILINEAR)
    ctx.set_source(pat)
    ctx.paint_with_alpha(sh_alpha)
    ctx.restore()


def _draw_building_varied(
    ctx: cairo.Context,
    bx: float,
    by: float,
    filename: str,
    target_h: float,
    *,
    style: str = "ground_rise",
    progress: float = 1.0,
    alpha: float = 1.0,
    max_w: float | None = None,
) -> tuple[float, float]:
    """Pass 2: Draws a CRISP GLOW-FREE photorealistic building cutout with 4 distinct architectural rise styles.

    Styles (zero neon glow, zero gradients, zero sparkles):
    - `"ground_rise"`: Emerges vertically out of clipped map ground plane with subtle elastic overshoot.
    - `"popup_unfold"`: Hinges upright from the flat map like a precision architectural pop-up book!
    - `"blueprint_reveal"`: Matte ivory drafting rule sweeps upward from base to roof, printing the real photo behind it.
    - `"spring_drop"`: Precision scale-model drop from above with subtle elastic landing squash-settle.

    Returns `(drawn_w, drawn_h)` of the visible building for exact non-overlapping plaque placement.
    """
    p = E.clamp(progress)
    if p <= 0.01 or alpha <= 0.01 or target_h < 10.0:
        return (0.0, 0.0)

    main_s, _ = _load_building_clean(filename)
    sw, sh = float(main_s.get_width()), float(main_s.get_height())
    vis_w_src, vis_h_src = max(1.0, sw - 24.0), max(1.0, sh - 24.0)
    sc = target_h / vis_h_src
    if max_w is not None and vis_w_src * sc > max_w:
        sc = max_w / vis_w_src
    vis_w, vis_h = vis_w_src * sc, vis_h_src * sc
    dw, dh = sw * sc, sh * sc
    pad_sc = 12.0 * sc

    if style == "ground_rise":
        rise = E.out_cubic(p)
        overshoot = 1.0 + 0.032 * math.sin(p * math.pi) * (1.0 - p)
        sc_eff = sc * overshoot
        dw_e, dh_e, pad_e = sw * sc_eff, sh * sc_eff, 12.0 * sc_eff
        y_emerge = (1.0 - rise) * (vis_h * 1.04)

        ctx.save()
        ctx.rectangle(0.0, 0.0, W, by + 6.0)
        ctx.clip()
        ctx.translate(bx - dw_e * 0.5, by - dh_e + pad_e + y_emerge)
        ctx.scale(sc_eff, sc_eff)
        pat = cairo.SurfacePattern(main_s)
        pat.set_filter(cairo.FILTER_BILINEAR)
        ctx.set_source(pat)
        ctx.paint_with_alpha(alpha)
        ctx.restore()

    elif style == "popup_unfold":
        # Hinges cleanly from ground baseline (bx, by) like an architectural pop-up model standing upright!
        unfold = E.out_back(p, s=1.25)
        sy = max(0.04, unfold)
        skew_x = (1.0 - E.out_cubic(p)) * 0.24  # subtle perspective hinge tilt easing to 0
        ctx.save()
        ctx.translate(bx, by)
        ctx.transform(cairo.Matrix(1.0, 0.0, skew_x, sy, 0.0, 0.0))
        ctx.translate(-dw * 0.5, -dh + pad_sc)
        ctx.scale(sc, sc)
        pat = cairo.SurfacePattern(main_s)
        pat.set_filter(cairo.FILTER_BILINEAR)
        ctx.set_source(pat)
        ctx.paint_with_alpha(alpha * E.clamp(p / 0.20))
        ctx.restore()

    elif style == "blueprint_reveal":
        # Razor-thin matte ivory drafting rule sweeps upward from base -> roof, revealing photo cleanly behind it!
        sweep = E.in_out_cubic(p)
        reveal_h = vis_h * sweep
        scan_y = by - reveal_h

        ctx.save()
        ctx.rectangle(bx - vis_w * 0.62, scan_y, vis_w * 1.24, reveal_h + 10.0)
        ctx.clip()
        ctx.translate(bx - dw * 0.5, by - dh + pad_sc)
        ctx.scale(sc, sc)
        pat = cairo.SurfacePattern(main_s)
        pat.set_filter(cairo.FILTER_BILINEAR)
        ctx.set_source(pat)
        ctx.paint_with_alpha(alpha)
        ctx.restore()

        # Crisp matte white drafting hairline + tiny end-ticks ONLY while sweeping (NO glow/gradient!)
        if 0.02 < p < 0.96:
            line_a = math.sin(p * math.pi) * 0.88 * alpha
            lx0, lx1 = bx - vis_w * 0.54, bx + vis_w * 0.54
            ctx.save()
            ctx.set_source_rgba(0.98, 0.96, 0.90, line_a)
            ctx.set_line_width(2.0)
            ctx.move_to(lx0, scan_y)
            ctx.line_to(lx1, scan_y)
            ctx.stroke()
            # Precision architectural drafting tick marks at left & right edges
            for tx in (lx0, lx1):
                ctx.move_to(tx, scan_y - 7.0)
                ctx.line_to(tx, scan_y + 7.0)
                ctx.stroke()
            ctx.restore()

    elif style == "spring_drop":
        # Precision scale-model drop from above with crisp tactile touchdown squash-settle!
        if p < 0.68:
            u = E.in_cubic(p / 0.68)
            dy = -145.0 * (1.0 - u)
            sx_s, sy_s = 1.0, 1.0 + 0.03 * (1.0 - u)
        else:
            u = (p - 0.68) / 0.32
            bounce = math.sin(u * math.pi) * math.exp(-u * 2.2)
            dy = 0.0
            sx_s = 1.0 + 0.045 * bounce
            sy_s = 1.0 - 0.055 * bounce
        a_drop = E.clamp(p / 0.22) * alpha
        ctx.save()
        ctx.translate(bx, by + dy)
        ctx.scale(sx_s, sy_s)
        ctx.translate(-dw * 0.5, -dh + pad_sc)
        ctx.scale(sc, sc)
        pat = cairo.SurfacePattern(main_s)
        pat.set_filter(cairo.FILTER_BILINEAR)
        ctx.set_source(pat)
        ctx.paint_with_alpha(a_drop)
        ctx.restore()

    return (vis_w, vis_h)


def _draw_arch_plaque(
    ctx: cairo.Context,
    cx: float,
    cy: float,
    building_name: str,
    architect_line: str,
    alpha: float,
    *,
    accent_hex: str = "#F5C451",
    max_w: float = 365.0,
) -> None:
    """Sleek matte editorial architectural museum plaque (auto-fitted, zero overlap, zero glow)."""
    if alpha <= 0.01:
        return
    a = E.clamp(alpha)
    pad_x = 18.0
    t_sz = typography.fit_font_size(building_name, "gmarket_bold", max_w - pad_x * 2, 26, 17)
    s_sz = typography.fit_font_size(architect_line, "gmarket_med", max_w - pad_x * 2, 19, 13)
    tw1 = typography.measure_text_width(building_name, "gmarket_bold", t_sz)
    tw2 = typography.measure_text_width(architect_line, "gmarket_med", s_sz)
    pw = min(max_w, max(tw1, tw2) + pad_x * 2 + 12.0)
    ph = 76.0
    # Clamp strictly inside mobile safe horizontal band [36, 900]
    px = max(36.0, min(900.0 - pw, cx - pw * 0.5))
    py = max(385.0, min(1240.0 - ph, cy - ph * 0.5))

    ar, ag, ab = hex2rgb(accent_hex)
    ctx.save()
    # Matte charcoal museum plate
    rad = 10.0
    ctx.new_sub_path()
    ctx.arc(px + pw - rad, py + rad, rad, -math.pi / 2, 0)
    ctx.arc(px + pw - rad, py + ph - rad, rad, 0, math.pi / 2)
    ctx.arc(px + rad, py + ph - rad, rad, math.pi / 2, math.pi)
    ctx.arc(px + rad, py + rad, rad, math.pi, 3 * math.pi / 2)
    ctx.close_path()
    ctx.set_source_rgba(0.06, 0.09, 0.14, 0.90 * a)
    ctx.fill_preserve()
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.24 * a)
    ctx.set_line_width(1.6)
    ctx.stroke()

    # Left architectural accent bar (clean vertical matte stripe)
    ctx.set_source_rgba(ar, ag, ab, 0.95 * a)
    ctx.rectangle(px + 2.0, py + 11.0, 5.0, ph - 22.0)
    ctx.fill()
    ctx.restore()

    tx = px + pw * 0.5 + 3.0
    typography.paint_text(
        ctx, building_name, tx, py + 26.0, anchor="center", alpha=a,
        family="gmarket_bold", size=t_sz, fill=(255, 255, 255, 255),
        stroke_width=0, shadow_offset=(0, 2), shadow_blur=4,
    )
    typography.paint_text(
        ctx, architect_line, tx, py + 55.0, anchor="center", alpha=a * 0.94,
        family="gmarket_med", size=s_sz, fill=(246, 206, 102, 255),
        stroke_width=0, shadow_offset=(0, 1), shadow_blur=3,
    )


def _draw_city_rank_pill(ctx: cairo.Context, sx: float, sy: float, rank_txt: str, city_txt: str, count_txt: str, alpha: float) -> None:
    if alpha <= 0.01:
        return
    a = E.clamp(alpha)
    label = f"{rank_txt} {city_txt} · {count_txt}"
    fs = typography.fit_font_size(label, "gmarket_bold", 250.0, 23, 15)
    tw = typography.measure_text_width(label, "gmarket_bold", fs)
    pw, ph = tw + 26.0, 40.0
    px = max(36.0, min(900.0 - pw, sx - pw * 0.5))
    py = max(385.0, min(1240.0 - ph, sy - ph * 0.5))
    ctx.save()
    rad = ph * 0.5
    ctx.new_sub_path()
    ctx.arc(px + pw - rad, py + rad, rad, -math.pi / 2, math.pi / 2)
    ctx.arc(px + rad, py + rad, rad, math.pi / 2, 3 * math.pi / 2)
    ctx.close_path()
    ctx.set_source_rgba(0.07, 0.10, 0.16, 0.90 * a)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.96, 0.78, 0.34, 0.85 * a)
    ctx.set_line_width(2.0)
    ctx.stroke()
    ctx.restore()
    typography.paint_text(
        ctx, label, px + pw * 0.5, py + ph * 0.52, anchor="center", alpha=a,
        family="gmarket_bold", size=fs, fill=(255, 255, 255, 255),
        stroke_width=0, shadow_offset=(0, 1), shadow_blur=2,
    )


def _draw_city_showcase(
    ctx: cairo.Context,
    items: list[dict],
    t: float,
    alpha: float,
) -> None:
    """Two-pass clean 2.8D rendering:
    Pass 1: Contact pads + oblique cast ground shadows for ALL active buildings.
    Pass 2: Crisp glow-free photorealistic buildings rising ONE BY ONE with varied animations.
    Pass 3: Crisp architectural plaques positioned cleanly without colliding!
    """
    if alpha <= 0.01:
        return
    # Pass 1: Contact shadows + oblique cast ground shadows
    for it in items:
        dt = t - it["t0"]
        if dt < 0.0:
            continue
        p = E.clamp(dt / it.get("dur", 0.78))
        it_a = alpha * it.get("alpha", 1.0)
        _draw_contact_pad(
            ctx, it["bx"], it["by"], it.get("pad_r", 150.0), p,
            dt=dt, show_ripple=(it["style"] == "ground_rise"), alpha=it_a,
        )
        _draw_building_shadow_varied(
            ctx, it["bx"], it["by"], it["fn"], it["h"],
            style=it["style"], progress=p, alpha=it_a, max_w=it.get("max_w"),
        )

    # Pass 2: Real building cutouts (NO neon glow, NO gradient halo, NO sparkles!)
    drawn_dims: list[tuple[dict, float, float, float]] = []
    for it in items:
        dt = t - it["t0"]
        if dt < 0.0:
            continue
        p = E.clamp(dt / it.get("dur", 0.78))
        it_a = alpha * it.get("alpha", 1.0)
        vw, vh = _draw_building_varied(
            ctx, it["bx"], it["by"], it["fn"], it["h"],
            style=it["style"], progress=p, alpha=it_a, max_w=it.get("max_w"),
        )
        drawn_dims.append((it, vw, vh, p))

    # Pass 3: Architectural plaques (cleanly fade in as each building finishes rising)
    for it, vw, vh, p in drawn_dims:
        if not it.get("title"):
            continue
        pa = E.clamp((p - 0.35) / 0.45) * alpha * it.get("plaque_alpha", 1.0)
        if pa <= 0.01:
            continue
        px = it.get("plaque_x", it["bx"])
        py = it.get("plaque_y", it["by"] - vh - 52.0)
        _draw_arch_plaque(
            ctx, px, py, it["title"], it["arch"], pa,
            accent_hex=it.get("accent", "#F5C451"), max_w=it.get("plaque_w", 375.0),
        )


def draw(fr: Frame, s: dict) -> None:
    ctx = fr.ctx
    t = fr.t

    # Rich editorial twilight satellite grading so real daylight architectural cutouts pop crisply (NO neon glow needed!)
    fr.grade_era(vintage=0.0, darken=0.18, desat=0.08)

    # ── 1. FLAT MERCATOR PASS: SUBTLE ARCHIPELAGO TINT & CLEAN BORDERS ──
    jp_a = 0.85 if t < 7.4 or t > 52.8 else 0.34
    _tint_country(fr, s["jp"], "#D8B36A", jp_a, fill_alpha=0.16 if t < 7.4 or t > 52.8 else 0.08)
    if t > 52.95:
        _tint_country(fr, s["kr"], "#E63946", E.clamp((t - 53.05) / 0.45), fill_alpha=0.22)

    # ── 2. FULL-BLEED 2.5D PERSPECTIVE WARP (0px BLACK MARGINS!) ──
    H_mat = fr.apply_perspective_25d()

    def _pt(ll: tuple[float, float]) -> tuple[float, float]:
        return project_25d(*fr.ll_to_screen(ll[0], ll[1]), H_mat)

    # ── 3. POST-WARP GLOW-FREE REAL ARCHITECTURAL CUTOUTS (ONE BY ONE, 4 VARIED RISE STYLES!) ──
    # SCENE 1 (0.00s - 7.30s): HOOK — Japan #1 (9 Laureates) + 3 Real Icons Rising Individually
    if t < 7.35:
        sa = E.clamp(1.0 - max(0.0, (t - 6.80) / 0.50))
        tx, ty = _pt(TOKYO_LL)
        ox, oy = _pt(OSAKA_LL)
        kx, ky = _pt(KYOTO_LL)
        nx, ny = _pt(NAOSHIMA_LL)

        hook_items = [
            dict(
                fn="tokyo_metro.png", bx=tx + 12.0, by=ty + 20.0, h=335.0, max_w=270.0,
                t0=0.45, dur=0.72, style="ground_rise", pad_r=115.0,
                title="", arch="",
            ),
            dict(
                fn="osaka_tempozan.png", bx=ox - 68.0, by=oy + 45.0, h=195.0, max_w=290.0,
                t0=2.05, dur=0.70, style="popup_unfold", pad_r=120.0,
                title="", arch="",
            ),
            dict(
                fn="kyoto_concert.png", bx=kx - 15.0, by=ky - 30.0, h=175.0, max_w=270.0,
                t0=3.55, dur=0.70, style="spring_drop", pad_r=115.0,
                title="", arch="",
            ),
        ]
        _draw_city_showcase(ctx, hook_items, t, sa)

        # Clean 3-in-1 Hook Banner (0.0 - 3.3s) -> transitions into Japan 9-laureate editorial header (3.4 - 6.8s)
        ha = E.envelope(t, 0.0, 3.35, 0.14, 0.28)
        if ha > 0.01:
            brand.hook_banner(
                ctx, HOOK_LINES[0], HOOK_LINES[1], kicker=HOOK_KICKER,
                W=W, y=340.0, scale=E.out_back(E.clamp(t / 0.28)), alpha=ha, t=t,
            )

        h2a = E.clamp((t - 3.30) / 0.28) * sa
        if h2a > 0.01:
            _header(ctx, "프리츠커상 세계 최다 · 일본 9명", "수상 건축물이 제일 많은 도시 TOP 4", h2a)

        if t > 3.7:
            pa = E.clamp((t - 3.7) / 0.35) * sa
            for lbl, px, py in [("도쿄", tx + 12, ty + 42), ("오사카", ox - 68, oy + 66), ("나오시마", nx, ny + 26)]:
                typography.paint_text(
                    ctx, lbl, px, py, anchor="center", alpha=pa,
                    family="gmarket_bold", size=24, fill=(255, 255, 255, 255),
                    stroke_width=4, stroke_fill=(10, 14, 22, 240),
                )

    # SCENE 2 (7.10s - 18.20s): 4위 나오시마 (Naoshima, 10채+)
    if 7.05 < t < 18.30:
        sa = E.clamp((t - 7.15) / 0.40) * E.clamp((18.15 - t) / 0.38)
        _header(ctx, "4위 · 나오시마 (10채+)", "인구 3천 명의 예술 섬 · 안도 다다오 & SANAA", sa)

        naoshima_items = [
            dict(
                fn="naoshima_benesse.png",
                bx=340.0, by=790.0, h=195.0, max_w=475.0,
                t0=T_ANDO_BEN - 0.15, dur=0.78, style="popup_unfold", pad_r=180.0,
                title="베네세 하우스", arch="안도 다다오 · 1995 (복서 출신 독학 거장)",
                plaque_x=355.0, plaque_y=590.0, plaque_w=415.0, accent="#F5C451",
            ),
            dict(
                fn="naoshima_marine.png",
                bx=655.0, by=1130.0, h=200.0, max_w=460.0,
                t0=T_SANAA_MAR - 0.08, dur=0.84, style="blueprint_reveal", pad_r=175.0,
                title="우미노에키 나오시마", arch="SANAA · 2010 (초박형 지붕 터미널)",
                plaque_x=635.0, plaque_y=925.0, plaque_w=405.0, accent="#7CC6FE",
            ),
        ]
        _draw_city_showcase(ctx, naoshima_items, t, sa)

        if t < T_ANDO_BEN + 0.2:
            nx, ny = _pt(NAOSHIMA_LL)
            pa = E.clamp((t - 7.7) / 0.35) * E.clamp((T_ANDO_BEN + 0.1 - t) / 0.35)
            _draw_city_rank_pill(ctx, nx, ny - 55.0, "4위", "나오시마", "인구 3천 · 10채+", pa)

    # SCENE 3 (18.00s - 28.15s): 3위 교토 (Kyoto, 15채+)
    if 17.95 < t < 28.20:
        sa = E.clamp((t - 18.05) / 0.38) * E.clamp((28.05 - t) / 0.35)
        _header(ctx, "3위 · 교토 (15채+)", "천년 고도에 녹아든 프리츠커 거장들", sa)

        kyoto_items = [
            dict(
                fn="kyoto_concert.png",
                bx=345.0, by=800.0, h=235.0, max_w=475.0,
                t0=T_KYOTO_CON - 0.08, dur=0.76, style="ground_rise", pad_r=185.0,
                title="교토 콘서트홀", arch="이소자키 아라타 · 2019 (원통 음향 파사드)",
                plaque_x=355.0, plaque_y=510.0, plaque_w=415.0, accent="#F5C451",
            ),
            dict(
                fn="kyoto_momak.png",
                bx=655.0, by=1140.0, h=230.0, max_w=445.0,
                t0=T_KYOTO_MOM - 0.05, dur=0.76, style="spring_drop", pad_r=180.0,
                title="교토 국립근대미술관", arch="마키 후미히코 · 1993 (격자 모더니즘)",
                plaque_x=635.0, plaque_y=845.0, plaque_w=415.0, accent="#7CC6FE",
            ),
        ]
        _draw_city_showcase(ctx, kyoto_items, t, sa)

        if t < T_KYOTO_CON + 0.15:
            kx, ky = _pt(KYOTO_LL)
            pa = E.clamp((t - 18.4) / 0.30) * E.clamp((T_KYOTO_CON + 0.1 - t) / 0.30)
            _draw_city_rank_pill(ctx, kx, ky - 55.0, "3위", "교토", "15채 이상", pa)

    # SCENE 4 (27.95s - 39.25s): 2위 오사카 (Osaka, 25채+)
    if 27.90 < t < 39.35:
        sa = E.clamp((t - 28.00) / 0.38) * E.clamp((39.20 - t) / 0.38)
        _header(ctx, "2위 · 오사카 (25채+)", "안도 다다오의 고향 · 노출 콘크리트 성지", sa)

        osaka_items = [
            dict(
                fn="osaka_light_cross.png",
                bx=320.0, by=805.0, h=255.0, max_w=385.0,
                t0=T_OSAKA_LGT - 0.08, dur=0.84, style="blueprint_reveal", pad_r=160.0,
                title="빛의 교회 (이바라키)", arch="안도 다다오 · 1995 (콘크리트 빛의 십자가)",
                plaque_x=345.0, plaque_y=495.0, plaque_w=420.0, accent="#F5C451",
            ),
            dict(
                fn="osaka_tempozan.png",
                bx=655.0, by=1150.0, h=255.0, max_w=460.0,
                t0=T_OSAKA_TMP - 0.08, dur=0.78, style="ground_rise", pad_r=185.0,
                title="텐포잔 문화관 (구 산토리)", arch="안도 다다오 · 1995 (바다 위 거대 역원뿔)",
                plaque_x=635.0, plaque_y=845.0, plaque_w=425.0, accent="#7CC6FE",
            ),
        ]
        _draw_city_showcase(ctx, osaka_items, t, sa)

        if t < T_OSAKA_LGT + 0.15:
            ox, oy = _pt(OSAKA_LL)
            pa = E.clamp((t - 28.4) / 0.30) * E.clamp((T_OSAKA_LGT + 0.1 - t) / 0.30)
            _draw_city_rank_pill(ctx, ox, oy - 55.0, "2위", "오사카", "25채 이상", pa)

    # SCENE 5 (39.15s - 53.30s): 1위 도쿄 (Tokyo, 80채+ — 5 Real Landmarks Rising ONE BY ONE!)
    if 39.10 < t < 53.40:
        sa = E.clamp((t - 39.20) / 0.40) * E.clamp((53.25 - t) / 0.40)
        _header(ctx, "1위 · 도쿄 (80채+)", "일본 수상자 9명 전원 + 세계 거장 집결", sa)

        # Opener (39.55s - 42.55s): Tokyo Metropolitan Government twin towers rise dramatically first!
        if t < T_TANGE_YOY + 0.18:
            open_t_a = E.clamp((t - 39.50) / 0.28) * E.clamp((T_TANGE_YOY + 0.12 - t) / 0.35)
            tokyo_opener = [
                dict(
                    fn="tokyo_metro.png",
                    bx=525.0, by=1100.0, h=430.0, max_w=380.0,
                    t0=39.65, dur=0.78, style="ground_rise", pad_r=165.0,
                    title="도쿄도청사 · 도쿄 80채+", arch="단게 겐조 · 1987 (압도적 1위)",
                    plaque_x=525.0, plaque_y=575.0, plaque_w=410.0, accent="#F5C451",
                    alpha=open_t_a, plaque_alpha=open_t_a,
                ),
            ]
            _draw_city_showcase(ctx, tokyo_opener, t, sa)

        # Wave 1 (42.4s - 47.6s): Yoyogi Gymnasium (popup_unfold) -> Fuji TV Odaiba (ground_rise)
        w1_fade = E.clamp((T_PRADA + 0.15 - t) / 0.42)
        if t >= T_TANGE_YOY - 0.15 and w1_fade > 0.01:
            tokyo_wave1 = [
                dict(
                    fn="tokyo_yoyogi.png",
                    bx=355.0, by=800.0, h=225.0, max_w=490.0,
                    t0=T_TANGE_YOY - 0.10, dur=0.78, style="popup_unfold", pad_r=190.0,
                    title="요요기 국립경기장", arch="단게 겐조 · 1987 (일본 최초 수상자)",
                    plaque_x=360.0, plaque_y=515.0, plaque_w=415.0, accent="#F5C451",
                    alpha=w1_fade, plaque_alpha=w1_fade,
                ),
                dict(
                    fn="tokyo_fujitv.png",
                    bx=645.0, by=1145.0, h=225.0, max_w=495.0,
                    t0=T_TANGE_FUJ - 0.10, dur=0.76, style="ground_rise", pad_r=195.0,
                    title="후지TV 본사 (오다이바)", arch="단게 겐조 · 1987 (공중 구체 랜드마크)",
                    plaque_x=630.0, plaque_y=860.0, plaque_w=415.0, accent="#7CC6FE",
                    alpha=w1_fade, plaque_alpha=w1_fade,
                ),
            ]
            _draw_city_showcase(ctx, tokyo_wave1, t, sa)

        # Wave 2 (47.4s - 51.45s): Prada Aoyama (spring_drop) -> Sumida Hokusai Museum (blueprint_reveal)
        # Cleanly fade out right as the GIPHY meme arrives at 51.45s so zero plaques peek behind the meme!
        if t >= T_PRADA - 0.15:
            w2_meme_fade = E.clamp((51.48 - t) / 0.22)
            if w2_meme_fade > 0.01:
                tokyo_wave2 = [
                    dict(
                        fn="tokyo_prada.png",
                        bx=300.0, by=900.0, h=335.0, max_w=345.0,
                        t0=T_PRADA - 0.08, dur=0.76, style="spring_drop", pad_r=150.0,
                        title="프라다 아오야마", arch="헤르조그 & 드 뫼롱 · 2001 (다이아몬드 유리)",
                        plaque_x=325.0, plaque_y=495.0, plaque_w=430.0, accent="#F5C451",
                        alpha=w2_meme_fade, plaque_alpha=w2_meme_fade,
                    ),
                    dict(
                        fn="tokyo_hokusai.png",
                        bx=660.0, by=1155.0, h=245.0, max_w=440.0,
                        t0=T_HOKUSAI - 0.08, dur=0.84, style="blueprint_reveal", pad_r=180.0,
                        title="스미다 호쿠사이 미술관", arch="SANAA · 2010 (종이접기 알루미늄)",
                        plaque_x=635.0, plaque_y=845.0, plaque_w=415.0, accent="#7CC6FE",
                        alpha=w2_meme_fade, plaque_alpha=w2_meme_fade,
                    ),
                ]
                _draw_city_showcase(ctx, tokyo_wave2, t, sa)

    # SCENE 6 (53.20s - 59.20s): CTA FINALE — 일본 9명 vs 한국 0명
    if t > 53.05:
        sa = E.clamp((t - 53.15) / 0.45)
        _header(ctx, "프리츠커상 일본 9명 vs 한국 0명", "직접 가보고 싶은 일본 건축 도시는?", sa)

        sx_kr, sy_kr = _pt(SEOUL_LL)
        tx, ty = _pt(TOKYO_LL)
        ox, oy = _pt(OSAKA_LL)

        finale_b = [
            dict(
                fn="tokyo_metro.png", bx=tx + 12.0, by=ty - 8.0, h=215.0, max_w=175.0,
                t0=53.50, dur=0.65, style="ground_rise", pad_r=80.0, title="", arch="",
            ),
            dict(
                fn="osaka_tempozan.png", bx=ox - 26.0, by=oy - 10.0, h=110.0, max_w=175.0,
                t0=53.85, dur=0.65, style="popup_unfold", pad_r=75.0, title="", arch="",
            ),
        ]
        _draw_city_showcase(ctx, finale_b, t, sa)

        # Clean country tally badges strictly ABOVE buildings & CTA card (zero overlap!)
        _draw_arch_plaque(
            ctx, max(195.0, sx_kr + 10.0), min(675.0, sy_kr - 95.0),
            "대한민국 · 0명", "프리츠커상 수상자",
            sa, accent_hex="#E63946", max_w=275.0,
        )
        _draw_arch_plaque(
            ctx, min(725.0, tx - 80.0), min(585.0, ty - 265.0),
            "일본 · 9명 (세계 1위)", "도쿄 · 오사카 · 교토 · 나오시마",
            sa, accent_hex="#F5C451", max_w=335.0,
        )

        # Clean auto-fitted Debate CTA card (55.4s - 59.2s, dwell 3.8s)
        a_cta = E.envelope(t, 55.35, DURATION + 1.0, 0.28, 0.05)
        if a_cta > 0.01:
            brand.cta_question_card(
                ctx,
                "가장 직접 보고 싶은 일본 건축물은?",
                option_a="도쿄 프라다 · 요요기",
                option_b="오사카 · 나오시마 안도",
                kicker="댓글로 PICK!",
                W=W,
                y=1110.0,
                alpha=a_cta,
                t=t,
            )

