"""Ep.8: 미국과 러시아, 고작 3.8km 거리인데 시차가 21시간인 이유 (디오메드 제도 단일 주제 36초 에디토리얼).

Style (docs/STYLE_GUIDE.md — Clean Vox / RealLifeLore Map Documentary Standard):
- Single razor-sharp topic in 36.4s (zero listicle bloat).
- ZERO mascot stickers, ZERO floating circular emoji/clipart badges.
- Full-bleed 0px-margin 2.5D tilted Sentinel-2 satellite map of Bering Strait (antimeridian-safe Chukotka + Alaska rings).
- Map-first motion: animated Russia/USA flag painting, International Date Line reveal, split Tomorrow/Yesterday clock cards,
  real verified Wikimedia photograph of the Diomede Islands, 1 text-free GIPHY meme (6.0%), and narrative-driven
  articulated vector characters (explorer walking the winter ice bridge stopped by border barrier & soldier).
- Boxless 70px Gmarket Sans Bold kinetic subtitles (`style="kinetic"`), clean top safe zone.
"""
from __future__ import annotations

import math
import os

import cairo
from engine import assets, brand, ease as E, geo, infographics, sprites, timing, typography
from engine.camera import CameraPath, View
from engine.canvas import Frame, hex2rgb, project_25d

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
DURATION = 36.40

# Exact word-locked beat timestamps
T_NO = WDS.at("아닙니다")
T_38KM_HOOK = WDS.at("3.8킬로미터")
T_BERING = WDS.at("베링해협")
T_DIOMEDE = WDS.at("디오메드")
T_DATELINE = WDS.at("날짜변경선이")
T_LEFT_RU = WDS.at("왼쪽 러시아")
T_RIGHT_US = WDS.at("오른쪽 미국")
T_21H = WDS.at("21시간이나")
T_WINTER = WDS.at("겨울에")
T_WALK_ICE = WDS.at("걸어서")
T_ILLEGAL = WDS.at("물론 국경")
T_CTA = WDS.at("고작 3.8킬로미터 차이로")

# 3-in-1 Hook metadata (QA gate item #2)
HOOK_KICKER = "베링해협 지리 미스터리"
HOOK_LINES = ("미국·러시아 거리", "고작 3.8km?!")

# Boxless Gmarket Sans Bold kinetic subtitles
SUBTITLES = WDS.build_subtitles(max_words=4, max_chars=13)
HIGHLIGHTS = {
    "미국과": brand.GOLD_RGBA,
    "러시아는": brand.GOLD_RGBA,
    "3.8킬로미터": brand.CRIMSON_RGBA,
    "베링해협": brand.GOLD_RGBA,
    "디오메드": brand.GOLD_RGBA,
    "날짜변경선이": brand.CRIMSON_RGBA,
    "내일": brand.GOLD_RGBA,
    "어제": brand.CRIMSON_RGBA,
    "21시간이나": brand.CRIMSON_RGBA,
    "겨울에": brand.GOLD_RGBA,
    "타임머신": brand.GOLD_RGBA,
    "불법이지만요": brand.CRIMSON_RGBA,
    "하루가": brand.GOLD_RGBA,
}

# 1 single verified text-free GIPHY reaction meme (6.0% <= 20%, 2.2s <= 3.5s)
MEMES = [
    dict(
        at=19.95,
        duration=2.20,
        src="giphy_Z5HVfEvnxr67u_mind_blown_reaction_gif.mp4",
        mode="pip",
        position="top_right",
        top_text="걸어갈 3.8km 거리인데",
        bottom_text="시차가 무려 21시간?!",
        sfx=[("what", 0.0), ("vine_boom", 0.14)],
    ),
]

# Crisp tactile documentary SFX synced to word timings
SFX = [
    (0.05, "boom", {"gain": 0.56}),
    (T_NO, "thump", {"gain": 0.54}),
    (T_38KM_HOOK, "whoosh", {"dur": 0.85, "gain": 0.50}),
    (T_DIOMEDE, "pop", {"f0": 540.0, "gain": 0.48}),
    (T_DATELINE - 0.15, "riser", {"dur": 0.65, "gain": 0.40}),
    (T_DATELINE, "boom", {"gain": 0.62}),
    (T_LEFT_RU, "tick", {"gain": 0.46}),
    (T_RIGHT_US, "tick", {"gain": 0.46}),
    (T_WINTER, "whoosh", {"dur": 0.70, "gain": 0.44}),
    (T_ILLEGAL, "thump", {"gain": 0.64}),
    (T_CTA, "ding", {"gain": 0.48}),
]

# Exact Bering Strait & Diomede Islands coordinates
BIG_DIOMEDE_LL = (-169.06, 65.78)      # Russia (Ratmanov Island, Tomorrow UTC+12)
LITTLE_DIOMEDE_LL = (-168.92, 65.75)   # USA (Krusenstern Island, Yesterday UTC-9)
DIOMEDE_MID_LL = (-168.99, 65.77)

# Clean Auto-Framed Full-Bleed 2.5D Views (ZERO black borders or antimeridian seam!)
V_WIDE = View.at(-168.99, 65.5, 21.5, pitch=13.5, bearing=0.0)
V_STRAIT = View.fit_points(
    [(-172.6, 64.1), (-165.2, 67.3), DIOMEDE_MID_LL],
    W=W, H=H, pad_left=0.12, pad_right=0.18, pad_top=0.22, pad_bottom=0.35, min_width_deg=11.5,
).tilted(17.5, 0.0)
V_ISLANDS = View.at(-168.99, 65.72, 7.6, pitch=19.0, bearing=0.0)
V_ICE = View.at(-168.99, 65.72, 8.8, pitch=18.0, bearing=0.0)
V_OUTRO = View.at(-168.99, 65.60, 14.0, pitch=14.0, bearing=0.0)

CAM = (
    CameraPath(V_WIDE, breathe_amp=0.0020)
    .fly(1.80, 4.40, V_STRAIT, rho=1.22)
    .drift(4.40, 6.20, zoom=1.02)
    .fly(6.20, 7.60, V_ISLANDS, rho=1.12)
    .drift(7.60, 12.60, zoom=1.03)
    .fly(12.60, 13.80, V_STRAIT, rho=1.10)
    .drift(13.80, 22.80, zoom=1.03)
    .fly(22.80, 24.00, V_ICE, rho=1.10)
    .drift(24.00, 30.80, zoom=1.025)
    .fly(30.80, 32.10, V_OUTRO, rho=1.14)
    .punch(T_NO, 0.28, 0.95)
    .punch(T_DATELINE, 0.30, 0.94)
    .punch(T_ILLEGAL, 0.28, 0.95)
)


def camera(t: float) -> View:
    return CAM(t)


FRAME_CHECKS = [
    (5.5, [("빅 디오메드(러)", *BIG_DIOMEDE_LL), ("리틀 디오메드(미)", *LITTLE_DIOMEDE_LL)]),
    (16.0, [("날짜변경선", *DIOMEDE_MID_LL)]),
    (26.0, [("빙판길", *DIOMEDE_MID_LL)]),
]

# Subtle arctic snowdrift particles ONLY during the winter frozen-sea beat (23.0-31.0s)
_FROST_FLAKES = [
    ((i * 211.7 + 31.0) % W, (i * 331.3 + 47.0) % H, 2.2 + (i % 5) * 1.1, 78.0 + (i % 4) * 28.0, 14.0 + (i % 4) * 7.0, (i * 1.17) % math.tau)
    for i in range(54)
]


def setup() -> dict:
    ru_full = geo.country("Russia")
    ru_bering = geo.Shape([r for r in ru_full.rings if r[:, 0].min() < -160.0], name="Russia Bering")

    us_full = geo.country("United States of America")
    us_bering = geo.Shape([r for r in us_full.rings if r[:, 0].min() < -140.0 and r[:, 1].max() > 54.0], name="Alaska")

    p_photo = os.path.join(CUTOUTS_DIR, "diomede_real.jpg")
    photo = assets.load_asset_surface(p_photo, max_size=720, sticker=False) if os.path.exists(p_photo) else None
    return {
        "ru_bering": ru_bering,
        "us_bering": us_bering,
        "diomede_photo": photo,
    }


def _rrect(ctx, x: float, y: float, w: float, h: float, r: float) -> None:
    r = min(r, w * 0.5, h * 0.5)
    ctx.new_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def _editorial_header(ctx, title: str, sub: str, alpha: float) -> None:
    """Clean minimalist Vox-style editorial header inside top safe zone (no noisy pills/bars)."""
    if alpha <= 0.01:
        return
    typography.paint_text(
        ctx, title, 540.0, 198.0, anchor="center", alpha=alpha,
        family="gmarket_bold", size=50, fill=(255, 255, 255, 255),
        stroke_width=7, stroke_fill=(12, 16, 24, 245), shadow_offset=(0, 5), shadow_blur=10,
    )
    if sub:
        typography.paint_text(
            ctx, sub, 540.0, 254.0, anchor="center", alpha=alpha * 0.96,
            family="gmarket_bold", size=29, fill=brand.GOLD_RGBA,
            stroke_width=4, stroke_fill=(12, 16, 24, 235), shadow_offset=(0, 3), shadow_blur=6,
        )


def _draw_editorial_photo(ctx, surf, cx: float, cy: float, box_w: float, box_h: float, caption: str, scale: float, alpha: float) -> None:
    """Sleek minimalist documentary photo inset (thin warm cream frame, crisp dark shadow, subtle caption)."""
    if surf is None or alpha <= 0.01 or scale <= 0.01:
        return
    import cairo as _cairo
    rad = 18.0
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)

    _rrect(ctx, -box_w / 2 - 4, -box_h / 2 + 12, box_w + 8, box_h + 8, rad + 3)
    ctx.set_source_rgba(0.02, 0.04, 0.08, 0.56 * alpha)
    ctx.fill()

    _rrect(ctx, -box_w / 2 - 5, -box_h / 2 - 5, box_w + 10, box_h + 10, rad + 3)
    ctx.set_source_rgba(0.96, 0.95, 0.91, 0.96 * alpha)
    ctx.fill()

    ctx.save()
    _rrect(ctx, -box_w / 2, -box_h / 2, box_w, box_h, rad - 2)
    ctx.clip()
    sw, sh = surf.get_width(), surf.get_height()
    sc = max(box_w / max(1, sw), box_h / max(1, sh))
    draw_w, draw_h = sw * sc, sh * sc
    ctx.translate(-draw_w / 2.0, -draw_h / 2.0)
    ctx.scale(sc, sc)
    pat = _cairo.SurfacePattern(surf)
    pat.set_filter(_cairo.FILTER_BILINEAR)
    ctx.set_source(pat)
    ctx.paint_with_alpha(alpha)
    ctx.restore()

    if caption:
        pw = min(box_w - 24.0, max(250.0, len(caption) * 18.0 + 36.0))
        ph = 38.0
        _rrect(ctx, -box_w / 2 + 12, -box_h / 2 + 12, pw, ph, 10.0)
        ctx.set_source_rgba(0.06, 0.08, 0.13, 0.86 * alpha)
        ctx.fill()
        typography.paint_text(
            ctx, caption, -box_w / 2 + 12 + pw / 2, -box_h / 2 + 12 + ph / 2 + 1,
            anchor="center", alpha=alpha, family="gmarket_bold", size=19,
            fill=brand.GOLD_RGBA, stroke_width=0, shadow_alpha=0,
        )
    ctx.restore()


def _draw_clock_card(ctx, cx: float, cy: float, country_lbl: str, time_lbl: str, tz_lbl: str, accent_hex: str, scale: float, alpha: float) -> None:
    """Crisp Vox/editorial split time-zone comparison card."""
    if alpha <= 0.01 or scale <= 0.01:
        return
    r, g, b = hex2rgb(accent_hex)
    bw, bh = 310.0, 146.0
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)

    _rrect(ctx, -bw / 2, -bh / 2 + 8, bw, bh, 18.0)
    ctx.set_source_rgba(0.02, 0.04, 0.08, 0.52 * alpha)
    ctx.fill()

    _rrect(ctx, -bw / 2, -bh / 2, bw, bh, 18.0)
    ctx.set_source_rgba(0.07, 0.10, 0.16, 0.93 * alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(r, g, b, 0.95 * alpha)
    ctx.set_line_width(4.2)
    ctx.stroke()

    # Colored top accent strip
    _rrect(ctx, -bw / 2 + 16, -bh / 2 - 14, 150, 28, 10.0)
    ctx.set_source_rgba(r, g, b, 0.98 * alpha)
    ctx.fill()
    typography.paint_text(
        ctx, tz_lbl, -bw / 2 + 91, -bh / 2, anchor="center", alpha=alpha,
        family="gmarket_bold", size=18, fill=(255, 255, 255, 255), stroke_width=0, shadow_alpha=0,
    )
    typography.paint_text(
        ctx, country_lbl, 0, -24, anchor="center", alpha=alpha,
        family="gmarket_bold", size=23, fill=(215, 224, 238, 255), stroke_width=0, shadow_alpha=0,
    )
    typography.paint_text(
        ctx, time_lbl, 0, 28, anchor="center", alpha=alpha,
        family="gmarket_bold", size=44, fill=(255, 255, 255, 255), stroke_width=0, shadow_alpha=0,
    )
    ctx.restore()


def _draw_frost_snow(ctx, t: float, alpha: float) -> None:
    if alpha <= 0.01:
        return
    ctx.save()
    for x0, y0, rad, vy, amp, ph in _FROST_FLAKES:
        y = (y0 + t * vy) % (H + 40.0) - 20.0
        x = (x0 + math.sin(t * 1.4 + ph) * amp + t * 14.0) % (W + 40.0) - 20.0
        ctx.arc(x, y, rad, 0, math.tau)
        ctx.set_source_rgba(0.90, 0.96, 1.0, 0.62 * alpha)
        ctx.fill()
    ctx.restore()


def draw(fr: Frame, s: dict) -> None:
    t = fr.t
    ctx = fr.ctx

    fr.grade_era(vintage=0.0, darken=0.14, desat=0.04)

    # ── 1. FLAT MERCATOR PASS: VIVID FLAG POLYGONS, DATE LINE & WINTER ICE BRIDGE ──
    p_ru = E.out_cubic(E.clamp((t - 1.60) / 0.90))
    p_us = E.out_cubic(E.clamp((t - 2.00) / 0.90))

    # Vivid Russia (LEFT) + Alaska USA (RIGHT) flag painting
    sr_ru = fr.spotlight(s["ru_bering"], dim_alpha=0.22 * p_ru, glow_color="#EF4444", border_w=3.2, border_progress=p_ru, alpha=1.0)
    fr.fill_flag(sr_ru, "ru", alpha=0.82 * p_ru, wipe=p_ru, preserve_relief=0.16, fit_main_ring=True)
    fr.glow_stroke(sr_ru, width=3.4, color="#FFFFFF", glow_color="#EF4444", alpha=p_ru, progress=p_ru, glow=12.0, glow_alpha=0.45)

    sr_us = fr.spotlight(s["us_bering"], dim_alpha=0.0, glow_color="#60A5FA", border_w=3.2, border_progress=p_us, alpha=1.0)
    fr.fill_flag(sr_us, "us", alpha=0.82 * p_us, wipe=p_us, preserve_relief=0.16, fit_main_ring=True)
    fr.glow_stroke(sr_us, width=3.4, color="#FFFFFF", glow_color="#60A5FA", alpha=p_us, progress=p_us, glow=12.0, glow_alpha=0.45)

    # Subtle glowing highlight rings around Big & Little Diomede
    if t >= 3.0:
        fr.ripple_waves(*DIOMEDE_MID_LL, t, color="#38BDF8" if t >= T_WINTER else "#FFD44C", max_r=130.0, alpha=0.85 * E.clamp((t - 3.0) / 0.6))

    # Glowing Animated International Date Line (168.99°W) — slices down cleanly from T_DATELINE!
    if t >= T_DATELINE - 0.35:
        dl_p = E.out_cubic(E.clamp((t - (T_DATELINE - 0.35)) / 0.65))
        x0, y0 = fr.ll_to_screen(-168.99, 71.0)
        x1, y1 = fr.ll_to_screen(-168.99, 60.5)
        ye = y0 + (y1 - y0) * dl_p
        ctx.save()
        ctx.set_line_width(16.0)
        ctx.set_source_rgba(0.22, 0.85, 1.0, 0.32)
        ctx.move_to(x0, y0); ctx.line_to(x1, ye); ctx.stroke()
        ctx.set_line_width(5.5)
        ctx.set_dash([18, 12], -(t * 58.0) % 30.0)
        ctx.set_source_rgba(1.0, 0.88, 0.32, 0.96)
        ctx.move_to(x0, y0); ctx.line_to(x1, ye); ctx.stroke()
        ctx.set_dash([])
        ctx.restore()

    # Winter Frozen Sea Ice Bridge (23.0 - 31.2s) right across the strait!
    a_ice = E.envelope(t, T_WINTER - 0.20, 31.20, fade_in=0.45, fade_out=0.40)
    if a_ice > 0.01:
        ice_p = E.out_cubic(E.clamp((t - (T_WINTER - 0.15)) / 0.90))
        x_l, y_l = fr.ll_to_screen(-170.45, 65.77)
        x_r, y_r = fr.ll_to_screen(-167.55, 65.77)
        xm = x_l + (x_r - x_l) * ice_p
        ctx.save()
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_width(56.0)
        ctx.set_source_rgba(0.76, 0.93, 1.0, 0.36 * a_ice)
        ctx.move_to(x_l, y_l); ctx.line_to(xm, y_r); ctx.stroke()
        ctx.set_line_width(28.0)
        ctx.set_source_rgba(0.92, 0.98, 1.0, 0.86 * a_ice)
        ctx.move_to(x_l, y_l); ctx.line_to(xm, y_r); ctx.stroke()
        ctx.restore()

    # ── 2. FULL-BLEED 2.5D PERSPECTIVE WARP (0px BLACK MARGINS!) ──
    H_mat = fr.apply_perspective_25d()

    # Subtle icy winter snowfall ONLY during the frozen-sea beat
    if a_ice > 0.01:
        _draw_frost_snow(ctx, t, a_ice)

    # Projected screen centers of the two coastlines & strait midpoint
    mx, my = project_25d(*fr.ll_to_screen(*DIOMEDE_MID_LL), H_mat)
    ru_x, ru_y = project_25d(*fr.ll_to_screen(-171.6, 65.75), H_mat)
    us_x, us_y = project_25d(*fr.ll_to_screen(-166.3, 65.75), H_mat)

    # ── 3. CLEAN EDITORIAL GRAPHICS, REAL PHOTO & PURPOSEFUL ARTICULATED CHARACTERS ──
    # HOOK BANNER (0.00 - 4.45s)
    a_hb = E.envelope(t, 0.0, 4.45, fade_in=0.16, fade_out=0.30)
    if a_hb > 0.01:
        brand.hook_banner(
            ctx, HOOK_LINES[0], HOOK_LINES[1], kicker=HOOK_KICKER,
            W=W, y=385.0, scale=E.out_back(E.clamp(t / 0.30)), alpha=a_hb, t=t,
        )

    # Clean Editorial Top Header (4.70 - 30.80s)
    if 4.70 <= t <= 31.10:
        if t < T_DATELINE - 0.15:
            h_title, h_sub = "베링해협 · 디오메드 제도", "러시아(좌) ↔ 미국(우) · 거리 고작 3.8km"
        elif t < T_WINTER - 0.15:
            h_title, h_sub = "국제 날짜변경선 (IDL)", "걸어갈 3.8km 거리인데 시차가 21시간"
        else:
            h_title, h_sub = "겨울 빙판길 = 타임머신?!", "걸어서 내일 ↔ 어제 이동 가능 (단, 불법!)"
        _editorial_header(ctx, h_title, h_sub, E.envelope(t, 4.70, 31.05, 0.28, 0.28))

    # Subtle Country Name Markers on Russia (LEFT) & USA (RIGHT) — hide cleanly during GIPHY meme window!
    meme_dip = 1.0 - E.envelope(t, 19.75, 22.35, 0.18, 0.18)
    a_lr = E.envelope(t, 3.60, 35.80, 0.30, 0.30) * meme_dip
    if a_lr > 0.01:
        lx = max(145.0, min(285.0, ru_x))
        rx = max(760.0, min(880.0, us_x))
        lbl_y = max(690.0, min(830.0, ru_y))
        typography.paint_text(
            ctx, "러시아", lx, lbl_y, anchor="center", alpha=a_lr,
            family="gmarket_bold", size=38, fill=(255, 255, 255, 255), stroke_width=6, stroke_fill=(12, 16, 24, 245),
        )
        typography.paint_text(
            ctx, "미국 (알래스카)", rx, lbl_y, anchor="center", alpha=a_lr,
            family="gmarket_bold", size=34, fill=(255, 255, 255, 255), stroke_width=6, stroke_fill=(12, 16, 24, 245),
        )

    # Golden 3.8km Distance Measurement Bar across the Strait (3.00 - 15.00s)
    a_38 = E.envelope(t, 3.00, 15.10, 0.25, 0.25)
    if a_38 > 0.01:
        bar_w = 186.0 * E.out_cubic(E.clamp((t - 3.00) / 0.45))
        ctx.save()
        ctx.set_source_rgba(1.0, 0.84, 0.30, 0.96 * a_38)
        ctx.set_line_width(4.5)
        ctx.move_to(mx - bar_w * 0.5, my - 18); ctx.line_to(mx + bar_w * 0.5, my - 18); ctx.stroke()
        for sx_e in (mx - bar_w * 0.5, mx + bar_w * 0.5):
            ctx.move_to(sx_e, my - 30); ctx.line_to(sx_e, my - 6); ctx.stroke()
        ctx.restore()
        typography.paint_text(
            ctx, "3.8 km", mx, my - 58, anchor="center", alpha=a_38,
            family="gmarket_bold", size=44, fill=brand.GOLD_RGBA, stroke_width=7, stroke_fill=(12, 16, 24, 245),
        )

    # Real Verified Wikimedia Photo of Big & Little Diomede (5.80 - 12.10s)
    a_pic = E.envelope(t, 5.80, 12.15, 0.28, 0.28)
    if a_pic > 0.01:
        _draw_editorial_photo(
            ctx, s.get("diomede_photo"), cx=540.0, cy=1055.0, box_w=560.0, box_h=274.0,
            caption="실제 디오메드 두 섬 (거리 3.8km)", scale=E.out_back(E.clamp((t - 5.80) / 0.34)), alpha=a_pic,
        )

    # Date Line Label (12.80 - 19.85s, clears cleanly before GIPHY Meme!)
    a_dl_lbl = E.envelope(t, T_DATELINE - 0.15, 19.85, 0.22, 0.22)
    if a_dl_lbl > 0.01:
        typography.paint_text(
            ctx, "날짜변경선", mx, 336.0, anchor="center", alpha=a_dl_lbl,
            family="gmarket_bold", size=32, fill=(125, 211, 252, 255), stroke_width=6, stroke_fill=(12, 16, 24, 245),
        )

    # Split Tomorrow (Russia LEFT) vs Yesterday (USA RIGHT) Editorial Clock Cards (clears at 19.85s BEFORE GIPHY meme at 19.95s!)
    a_ru_clk = E.envelope(t, T_LEFT_RU - 0.15, 19.85, 0.20, 0.20)
    if a_ru_clk > 0.01:
        _draw_clock_card(
            ctx, 285.0, 470.0, "러시아 · 빅 디오메드", "내일 09:00", "UTC +12", "#DC2626",
            scale=E.out_back(E.clamp((t - (T_LEFT_RU - 0.15)) / 0.30)), alpha=a_ru_clk,
        )
    a_us_clk = E.envelope(t, T_RIGHT_US - 0.15, 19.85, 0.20, 0.20)
    if a_us_clk > 0.01:
        _draw_clock_card(
            ctx, 735.0, 470.0, "미국 · 리틀 디오메드", "어제 12:00", "UTC -9", "#2563EB",
            scale=E.out_back(E.clamp((t - (T_RIGHT_US - 0.15)) / 0.30)), alpha=a_us_clk,
        )
        # Clean Minimal Delta Card at lower center
        infographics.cream_card(
            ctx, 515.0, 1065.0, "시차 무려 21시간!", "겨우 3.8km 떨어졌는데 날짜가 하루 다름",
            kicker="지구에서 가장 극단적인 시차", width=650, height=144, headline_size=42, accent="#DC2626",
            alpha=a_us_clk, scale=E.out_back(E.clamp((t - (T_RIGHT_US + 0.10)) / 0.30)),
        )

    # ── ACT 4: WINTER FROZEN ICE BRIDGE — ARTICULATED CHARACTERS ACTING ON THE MAP! (23.20 - 31.05s) ──
    if a_ice > 0.01 and t >= 23.20:
        # Explorer walks from Left (Russia) across frozen strait toward Center Date Line!
        walk_p = E.out_cubic(E.clamp((t - 23.80) / 4.00))
        ex_x = (mx - 235.0) + 170.0 * walk_p
        ex_y = my + 12.0
        stopped = t >= T_ILLEGAL - 0.10
        sprites.person(
            ctx, ex_x, ex_y, scale=1.62, role="explorer", facing=1,
            action="sweat" if stopped else "walk",
            mood="sweating" if stopped else "happy",
            t=t, pop_p=E.clamp((t - 23.40) / 0.32), alpha=a_ice,
        )
        if not stopped:
            typography.paint_text(
                ctx, "겨울 빙판길 · 도보 약 1시간", mx, my + 74, anchor="center",
                alpha=E.envelope(t, 24.10, T_ILLEGAL - 0.05, 0.25, 0.18),
                family="gmarket_bold", size=30, fill=(224, 242, 254, 255), stroke_width=6, stroke_fill=(12, 16, 24, 245),
            )
        else:
            # Red-and-white border barrier slams shut + angry soldier stops explorer!
            pop_stop = E.clamp((t - (T_ILLEGAL - 0.10)) / 0.26)
            sprites.border_barrier(ctx, mx + 24.0, my + 12.0, scale=1.28 * E.out_back(pop_stop), open_p=0.0, alpha=a_ice, t=t, alarm=True)
            sprites.person(
                ctx, mx + 158.0, my + 14.0, scale=1.62, role="soldier", facing=-1,
                action="angry", mood="angry", prop="sign", sign_text="출입금지!",
                t=t, pop_p=pop_stop, alpha=a_ice,
            )
            infographics.cream_card(
                ctx, 515.0, 1105.0, "실제 횡단은 엄격히 불법!", "양국 국경 수비대 상시 감시 구역",
                kicker="주의 · 베링해협 국경", width=630, height=140, headline_size=38, accent="#DC2626",
                alpha=E.envelope(t, T_ILLEGAL, 31.05, 0.18, 0.25),
                scale=E.out_back(E.clamp((t - T_ILLEGAL) / 0.28)),
            )

    # ── ACT 5: CLEAN EDITORIAL FINALE & QUESTION (30.90 - 36.40s) ──
    a_cta = E.envelope(t, T_CTA - 0.10, DURATION + 1.0, 0.35, 0.05)
    if a_cta > 0.01:
        _editorial_header(ctx, "내일의 섬 ↔ 어제의 섬", "3.8km · 시차 21시간의 경계", a_cta)
        brand.cta_question_card(
            ctx, "겨울에 빙판길 건너보고 싶나요?", option_a="당장 타임머신 도전", option_b="무서워서 패스",
            kicker="댓글로 선택!", W=W, y=1045.0,
            scale=E.out_back(E.clamp((t - (T_CTA - 0.05)) / 0.32)), alpha=a_cta, t=t,
        )

    # ── BOXLESS KINETIC SUBTITLES (Gmarket Sans Bold 70px, SSOT!) ──
    sub_txt, sub_a, sub_age = timing.active_subtitle_ex(SUBTITLES, t)
    if sub_txt and sub_a > 0.01:
        typography.voiceover_subtitle(
            ctx, sub_txt, alpha=sub_a, W=W, y=1365.0, size=70, age=sub_age,
            highlights=HIGHLIGHTS, max_chars_per_line=12, style="kinetic",
        )
