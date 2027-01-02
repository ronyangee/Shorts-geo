"""Slot 2 (2027-01-02): 한국 1년 GDP와 맞먹는 미국 딱 1개 주? 세계 돈 서열.

Style (docs/STYLE_GUIDE.md — Clean 2.8D Editorial Map & Ranking Standard):
- Same-year 2025 BEA & IMF nominal GDP comparison ($1.87T Korea vs FL $1.84T, NY $2.47T, TX $2.90T, CA $4.25T).
- Real geographic US state polygons (`geo.admin1`) + world-locked South Korea & Texas flags (`fr.fill_flag`).
- Strict horizontal centering on `BR.SAFE_CENTER_X = 540px` and Safe Zone (`x: 62-920, y: 275-1460`).
- Zero graph top-pills / zero bar sub-labels / zero neon glow / auto-rendered boxless Gmarket Sans Bold subtitles.
"""
from __future__ import annotations

import math
import os

import cairo

from engine import brand as BR
from engine import canvas as CV
from engine import ease as E
from engine import geo, timing, typography
from engine.camera import CameraPath, View

W, H, FPS = 1080, 1920, 30
TILE_PROVIDER = "s2"
ATTRIBUTION = True
MAX_LEVEL = 7

HERE = os.path.dirname(os.path.abspath(__file__))
PDIR = HERE
CX = float(BR.SAFE_CENTER_X)  # 540.0 strict optical center

VO_OFFSET = 0.0
WDS = timing.Words(os.path.join(HERE, "vo", "words.json"), offset=VO_OFFSET)
VO = [("vo/voice.wav", VO_OFFSET)]
MUSIC = ("signature", -12.5)
DURATION = 45.10  # Last word ends 43.04s + 2.06s clean tail (Slot 2 45-58s target)


def _at(word: str, fallback: float, n: int = 1) -> float:
    try:
        return float(WDS.at(word, n=n))
    except Exception:
        return fallback


def _lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def _clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def _fade_window(t: float, t0: float, t1: float, fin: float = 0.26, fout: float = 0.26) -> float:
    if t < t0 or t > t1:
        return 0.0
    a_in = E.out_cubic((t - t0) / max(0.01, fin)) if (t - t0) < fin else 1.0
    a_out = E.out_cubic((t1 - t) / max(0.01, fout)) if (t1 - t) < fout else 1.0
    return _clamp01(min(a_in, a_out))


# Exact faster-whisper word anchors
T_KOR = _at("2025년", 4.16)
T_FL = _at("4위", 9.64) - 0.16          # 9.48s
T_TWIST = _at("근데", 15.54)            # 15.54s (micro-hook!)
T_NY = _at("3위", 18.78) - 0.20         # 18.58s
T_TX = _at("2위", 25.04)                # 25.04s
T_CA = _at("압도적", 31.50)             # 31.50s
T_CA_2X = _at("2개를", 36.06)           # 36.06s
T_CTA = _at("월가", 38.52)              # 38.52s

# 3-in-1 Hook metadata (QA Gate #2)
HOOK_KICKER = "세계 돈 서열 지도"
HOOK_LINES = ("한국 전체 1년 GDP,", "미국 딱 1개 주와 같다?!")

# Boxless Gmarket Sans Bold kinetic subtitles (auto-rendered by engine/render.py)
SUBTITLES = WDS.build_subtitles(max_words=4, max_chars=13)
HIGHLIGHTS = {
    "1개": BR.GOLD_RGBA,
    "맞먹습니다!": BR.CRIMSON_RGBA,
    "1조": BR.GOLD_RGBA,
    "8700억": BR.GOLD_RGBA,
    "플로리다주가": BR.GOLD_RGBA,
    "똑같습니다.": BR.GOLD_RGBA,
    "충격은": BR.CRIMSON_RGBA,
    "뉴욕주는": BR.GOLD_RGBA,
    "2조": BR.GOLD_RGBA,
    "4천억": BR.GOLD_RGBA,
    "텍사스주는": BR.GOLD_RGBA,
    "9천억": BR.GOLD_RGBA,
    "1.5배를": BR.CRIMSON_RGBA,
    "캘리포니아주는": BR.CRIMSON_RGBA,
    "4조": BR.CRIMSON_RGBA,
    "2천억": BR.CRIMSON_RGBA,
    "2개를": BR.CRIMSON_RGBA,
    "살아보고": BR.GOLD_RGBA,
}

# 1 verified text-free GIPHY shock reaction meme (SNL jaw-drop: 1.55s = 3.4% <= 20%)
MEME_AT = round(T_CA_2X + 0.10, 2)  # 36.16s ("한국 2개를 합쳐도 따라잡지 못합니다!")
MEME_DUR = 1.55
MEMES = [
    {
        "src": os.path.join(HERE, "assets", "memes", "snl_shock.mp4"),
        "at": MEME_AT,
        "duration": MEME_DUR,
        "mode": "pip",
        "y": 415.0,
        "width": 450,
        "height": 280,
        "top_text": "한국 2개보다 크다고?!",
        "sfx": [("what", 0.0), ("vine_boom", 0.14)],
    }
]

# Beat-synced 108 BPM SFX cues
SFX = [
    (0.02, "boom", {"gain": 0.46}),
    (timing.snap_to_beat(T_KOR, 108.0), "whoosh", {"dur": 0.72, "gain": 0.44}),
    (timing.snap_to_beat(T_FL, 108.0), "whoosh", {"dur": 0.78, "gain": 0.46}),
    (timing.snap_to_beat(11.6, 108.0), "pop", {"gain": 0.42}),
    (timing.snap_to_beat(T_TWIST, 108.0), "riser", {"dur": 0.72, "gain": 0.40}),
    (timing.snap_to_beat(T_NY, 108.0), "whoosh", {"dur": 0.68, "gain": 0.44}),
    (timing.snap_to_beat(21.4, 108.0), "ding", {"gain": 0.46}),
    (timing.snap_to_beat(T_TX, 108.0), "whoosh", {"dur": 0.68, "gain": 0.44}),
    (timing.snap_to_beat(28.0, 108.0), "boom", {"gain": 0.44}),
    (timing.snap_to_beat(T_CA, 108.0), "whoosh", {"dur": 0.75, "gain": 0.48}),
    (timing.snap_to_beat(33.7, 108.0), "boom", {"gain": 0.50}),
    (timing.snap_to_beat(T_CTA, 108.0), "paper_flip", {"gain": 0.40}),
    (timing.snap_to_beat(T_CTA + 0.18, 108.0), "ding", {"gain": 0.42}),
]

# Key geographic coordinates
US_MID_LL = (-96.5, 38.0)
KOR_LL = (127.8, 36.2)
FL_LL = (-81.6, 28.0)
NY_LL = (-75.5, 42.9)
TX_LL = (-99.4, 31.3)
CA_LL = (-119.5, 37.0)

# Camera views — crisp trans-Pacific + US economic tour
V_US_WIDE = View.at(-96.5, 37.5, 58.0, pitch=14.0, bearing=0.0)
V_KOR = View.at(127.8, 36.0, 14.0, pitch=16.0, bearing=-3.0)
V_FL = View.at(-82.5, 27.6, 17.5, pitch=16.0, bearing=3.0)
V_NY = View.at(-76.0, 42.5, 16.5, pitch=16.0, bearing=-4.0)
V_TX = View.at(-99.5, 30.8, 22.0, pitch=16.0, bearing=2.0)
V_CA = View.at(-119.5, 36.5, 20.0, pitch=16.0, bearing=-3.0)
V_CTA = View.at(-96.5, 38.0, 56.0, pitch=12.0, bearing=0.0)

CAM = (
    CameraPath(V_US_WIDE)
    .drift(0.00, T_KOR - 0.15, zoom=0.94)
    .fly(T_KOR - 0.15, T_KOR + 0.85, V_KOR, rho=1.22)
    .drift(T_KOR + 0.85, T_FL - 0.10, zoom=0.95)
    .fly(T_FL - 0.10, T_FL + 0.95, V_FL, rho=1.22)
    .drift(T_FL + 0.95, T_TWIST + 0.60, zoom=0.96)
    .fly(T_TWIST + 0.60, T_NY + 0.65, V_NY, rho=1.18)
    .drift(T_NY + 0.65, T_TX - 0.10, zoom=0.95)
    .fly(T_TX - 0.10, T_TX + 0.85, V_TX, rho=1.18)
    .drift(T_TX + 0.85, T_CA - 0.10, zoom=0.95)
    .fly(T_CA - 0.10, T_CA + 0.85, V_CA, rho=1.18)
    .drift(T_CA + 0.85, T_CTA - 0.35, zoom=0.96)
    .fly(T_CTA - 0.35, T_CTA + 0.75, V_CTA, rho=1.18)
    .drift(T_CTA + 0.75, DURATION, zoom=1.04)
    .punch(0.05, 0.24, 0.95)
    .punch(T_FL + 0.95, 0.22, 0.96)
    .punch(T_NY + 0.65, 0.22, 0.96)
    .punch(T_TX + 0.85, 0.24, 0.95)
    .punch(T_CA + 0.85, 0.26, 0.94)
)


def camera(t: float) -> View:
    return CAM(t)


# Gate #8 framing checks (strictly inside Shorts Safe Zone across every beat)
FRAME_CHECKS = [
    (1.2, [("미국 본토", *US_MID_LL)]),
    (6.8, [("대한민국", *KOR_LL)]),
    (12.2, [("플로리다", *FL_LL)]),
    (21.5, [("뉴욕", *NY_LL)]),
    (28.0, [("텍사스", *TX_LL)]),
    (34.5, [("캘리포니아", *CA_LL)]),
    (41.5, [("미국 본토", *US_MID_LL)]),
]


def setup() -> dict:
    return {
        "kor": geo.country("KOR"),
        "fl": geo.admin1("Florida", "USA"),
        "ny": geo.admin1("New York", "USA"),
        "tx": geo.admin1("Texas", "USA"),
        "ca": geo.admin1("California", "USA"),
    }


def _rounded_rect(ctx: cairo.Context, x: float, y: float, w: float, h: float, r: float) -> None:
    r = min(r, w * 0.5, h * 0.5)
    ctx.new_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def _draw_top_header(
    ctx: cairo.Context,
    title: str,
    y: float = 335.0,
    accent: str = BR.GOLD,
    alpha: float = 1.0,
) -> None:
    if alpha <= 0.01 or not title:
        return
    ctx.save()
    ctx.translate(CX, y)
    ctx.push_group()

    fsize = typography.fit_font_size(title, "gmarket_bold", max_width=760.0, start_size=54, min_size=32)
    tw = typography.measure_text_width(title, "gmarket_bold", fsize)
    typography.paint_text(
        ctx,
        title,
        0.0,
        0.0,
        anchor="center",
        family="gmarket_bold",
        size=fsize,
        fill=BR.WHITE_RGBA,
        stroke_width=8,
        stroke_fill=(14, 18, 26, 245),
        shadow_offset=(0, 6),
        shadow_blur=12,
        shadow_alpha=200,
    )
    rule_w = min(680.0, max(180.0, tw * 0.82))
    _rounded_rect(ctx, -rule_w * 0.5, fsize * 0.58 + 8.0, rule_w, 6.0, 3.0)
    ctx.set_source_rgb(*CV.hex2rgb(accent))
    ctx.fill()

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# Same-year 2025 BEA / IMF verified nominal GDP ($ Trillion)
BAR_ITEMS = [
    # (key, label, value_trillion, color_hex, appear_t)
    ("fl", "플로리다", 1.84, "#3A86C8", T_FL + 0.35),
    ("kr", "대한민국", 1.87, "#E8B931", T_KOR + 0.45),
    ("ny", "뉴욕", 2.47, "#2E6DB4", T_NY + 0.35),
    ("tx", "텍사스", 2.90, "#D96B27", T_TX + 0.35),
    ("ca", "캘리포니아", 4.25, "#D63830", T_CA + 0.35),
]
MAX_GDP = 4.65  # Scale reference so CA ($4.25T) fills ~91% cleanly with room for value text


def _draw_gdp_chart_card(
    ctx: cairo.Context,
    t: float,
    active_key: str,
    alpha: float,
    cy: float = 950.0,
    show_2x_line: bool = False,
) -> None:
    """Clean, ultra-minimal horizontal GDP comparison card strictly centered on `CX = 540.0`.

    Strictly obeys user & style guardrails:
    - Centered optically on `CX = 540.0` (`card_w = 700px`, `190..890` inside `62..920` Safe Zone!)
    - ZERO cluttered top-pills / ZERO region sub-labels underneath bars!
    - Shows only crisp region name + horizontal bar + exact `$X.XX조` value + discrete bottom source note.
    """
    if alpha <= 0.01:
        return

    visible = [it for it in BAR_ITEMS if t >= it[4] - 0.05]
    if not visible:
        return
    # Sort descending by GDP so the ranking ladder climbs cleanly!
    visible.sort(key=lambda x: x[2], reverse=True)

    card_w = 700.0
    row_h = 56.0
    top_pad = 28.0
    bot_pad = 42.0
    card_h = top_pad + len(visible) * row_h + bot_pad

    ctx.save()
    ctx.translate(CX, cy)
    ctx.push_group()

    x0, y0 = -card_w * 0.5, -card_h * 0.5

    # Soft layered editorial shadow (zero neon glow)
    for off, sh_a in ((16.0, 0.16), (8.0, 0.28)):
        _rounded_rect(ctx, x0, y0 + off, card_w, card_h, 18.0)
        ctx.set_source_rgba(0.03, 0.05, 0.09, sh_a)
        ctx.fill()

    # Archival cream base
    _rounded_rect(ctx, x0, y0, card_w, card_h, 18.0)
    ctx.set_source_rgb(*CV.hex2rgb(BR.CREAM))
    ctx.fill_preserve()
    ctx.set_source_rgb(*CV.hex2rgb(BR.INK))
    ctx.set_line_width(3.4)
    ctx.stroke()

    label_col_w = 148.0
    val_col_w = 122.0
    bar_x0 = x0 + 24.0 + label_col_w
    bar_max_w = card_w - 48.0 - label_col_w - val_col_w
    bar_h = 34.0

    # Optional subtle vertical dashed `한국×2 ($3.74조)` line during California beat!
    if show_2x_line:
        ref_x = bar_x0 + bar_max_w * (3.74 / MAX_GDP)
        ctx.save()
        ctx.set_source_rgba(*CV.hex2rgb(BR.CRIMSON), 0.78)
        ctx.set_line_width(2.4)
        ctx.set_dash([6.0, 5.0])
        ctx.move_to(ref_x, y0 + 18.0)
        ctx.line_to(ref_x, y0 + card_h - 36.0)
        ctx.stroke()
        ctx.restore()
        typography.paint_text(
            ctx,
            "한국×2 ($3.74조)",
            ref_x,
            y0 + 13.0,
            anchor="center",
            family="gmarket_bold",
            size=17,
            fill=BR.CRIMSON_RGBA,
            shadow_alpha=0,
        )

    for idx, (key, lbl, val, col_hex, app_t) in enumerate(visible):
        ry = y0 + top_pad + idx * row_h + row_h * 0.5
        grow = E.out_cubic(_clamp01((t - app_t) / 0.65))
        is_active = key == active_key

        # Subtle highlight row tint for currently featured state/country
        if is_active:
            _rounded_rect(ctx, x0 + 14.0, ry - row_h * 0.44, card_w - 28.0, row_h * 0.88, 10.0)
            ctx.set_source_rgba(*CV.hex2rgb(col_hex), 0.12)
            ctx.fill()

        # Region name (strictly clean single line, zero sub-labels!)
        typography.paint_text(
            ctx,
            lbl,
            x0 + 24.0 + label_col_w * 0.46,
            ry + 1.0,
            anchor="center",
            family="gmarket_bold",
            size=26 if is_active else 24,
            fill=BR.INK_RGBA,
            shadow_alpha=0,
        )

        # Bar track
        _rounded_rect(ctx, bar_x0, ry - bar_h * 0.5, bar_max_w, bar_h, 8.0)
        ctx.set_source_rgba(0.08, 0.11, 0.16, 0.08)
        ctx.fill()

        # Animated bar fill
        bw = max(12.0, bar_max_w * (val / MAX_GDP) * grow)
        _rounded_rect(ctx, bar_x0, ry - bar_h * 0.5, bw, bar_h, 8.0)
        ctx.set_source_rgb(*CV.hex2rgb(col_hex))
        ctx.fill_preserve()
        ctx.set_source_rgb(*CV.hex2rgb(BR.INK))
        ctx.set_line_width(2.2 if is_active else 1.5)
        ctx.stroke()

        # Exact nominal GDP figure on right
        disp_val = val * grow
        typography.paint_text(
            ctx,
            f"${disp_val:.2f}조",
            bar_x0 + bar_max_w + val_col_w * 0.54,
            ry + 1.0,
            anchor="center",
            family="gmarket_bold",
            size=26 if is_active else 23,
            fill=BR.CRIMSON_RGBA if (key == "ca" and is_active) else BR.INK_RGBA,
            shadow_alpha=0,
        )

    # Discrete factual source footnote inside bottom margin (critic requirement)
    typography.paint_text(
        ctx,
        "※ 2025 BEA · IMF 명목 GDP 기준 (USD)",
        0.0,
        y0 + card_h - 17.0,
        anchor="center",
        family="gmarket_med",
        size=18,
        fill=BR.SLATE_MUTED,
        shadow_alpha=0,
    )

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def draw(fr: CV.Frame, state: dict | None = None) -> None:
    if state is None:
        state = setup()
    t = fr.t
    ctx = fr.ctx

    # 1. Subtle editorial satellite map grading
    fr.grade_era(vintage=0.05, darken=0.22, desat=0.14)

    # 2. World-locked country & US state polygons baked directly into the 2.5D terrain plane
    kor_sr = fr.screen_rings(fr.wrap_rings(state["kor"].merc_rings))
    if kor_sr:
        fr.fill_flag(kor_sr, "kr", alpha=0.88)
        fr.stroke(kor_sr, width=3.4, color=BR.GOLD, alpha=0.95)

    # Highlight US Big-4 states cleanly (built-in Texas Lone Star flag + rich editorial fills for FL, NY, CA)
    state_styles = [
        ("fl", "#3A86C8", BR.GOLD, T_FL),
        ("ny", "#2E6DB4", BR.GOLD, T_NY),
        ("tx", "#D96B27", BR.GOLD, T_TX),
        ("ca", "#D63830", BR.GOLD, T_CA),
    ]
    for key, fill_hex, edge_hex, start_t in state_styles:
        sr = fr.screen_rings(fr.wrap_rings(state[key].merc_rings))
        if not sr:
            continue
        is_hook_or_cta = t < T_KOR or t >= T_CTA - 0.35
        a_st = 0.84 if (is_hook_or_cta or t >= start_t - 0.25) else 0.28
        if key == "tx":
            fr.fill_flag(sr, "us-tx", alpha=a_st)
        else:
            fr.fill_tint(sr, fill_hex, alpha=a_st, solid=0.58)
        fr.stroke(sr, width=3.6 if t >= start_t - 0.25 else 2.4, color=edge_hex, alpha=min(0.96, a_st + 0.14))

    # Apply 2.5D tilted perspective over satellite tiles + polygons
    H_mat = fr.apply_perspective_25d(sky_hex="#07101C")

    def _proj(lon: float, lat: float) -> tuple[float, float]:
        sx, sy = fr.ll_to_screen(lon, lat)
        return CV.project_25d(sx, sy, H_mat)

    # Crisp map labels on highlighted states/countries during active focus (kept above chart card!)
    map_labels = [
        ("대한민국", KOR_LL, _fade_window(t, T_KOR - 0.1, T_FL + 0.1), BR.GOLD_RGBA),
        ("플로리다", FL_LL, _fade_window(t, T_FL - 0.1, T_TWIST + 0.6), BR.WHITE_RGBA),
        ("뉴욕", NY_LL, _fade_window(t, T_NY - 0.1, T_TX + 0.1), BR.WHITE_RGBA),
        ("텍사스", TX_LL, _fade_window(t, T_TX - 0.1, T_CA + 0.1), BR.WHITE_RGBA),
        ("캘리포니아", CA_LL, _fade_window(t, T_CA - 0.1, T_CTA + 0.1), BR.GOLD_RGBA),
    ]
    for lbl, ll, la, col in map_labels:
        if la <= 0.02:
            continue
        lx, ly = _proj(*ll)
        # Keep map label comfortably in upper-middle map viewport (`y < 690`) so it never collides with chart card
        ly_clamped = min(ly, 655.0)
        if BR.SAFE_LEFT + 70 <= lx <= BR.SAFE_RIGHT - 70 and BR.SAFE_TOP + 90 <= ly_clamped <= 690.0:
            typography.paint_text(
                ctx,
                lbl,
                lx,
                ly_clamped,
                anchor="center",
                family="gmarket_bold",
                size=40,
                fill=(col[0], col[1], col[2], int(255 * la)),
                stroke_width=8,
                stroke_fill=(14, 18, 26, int(242 * la)),
                shadow_alpha=0,
            )

    # ============================================================
    # BEAT 1 (0.00–4.15s): 3-in-1 Opening Hook over Continental US
    # ============================================================
    a_hook = _fade_window(t, 0.0, T_KOR + 0.05, fin=0.01, fout=0.28)
    if a_hook > 0.01:
        sc_hook = _lerp(0.94, 1.0, E.out_back(_clamp01(t / 0.35)))
        BR.hook_banner(
            ctx,
            HOOK_LINES[0],
            HOOK_LINES[1],
            kicker=HOOK_KICKER,
            W=W,
            y=418.0,
            scale=sc_hook,
            alpha=a_hook,
            accent=BR.GOLD,
            kicker_bg=BR.CRIMSON,
            t=t,
        )
        # Subtle Big-4 labels directly on the US map during Hook
        for lbl, ll in (("캘리포니아", CA_LL), ("텍사스", TX_LL), ("뉴욕", NY_LL), ("플로리다", FL_LL)):
            lx, ly = _proj(*ll)
            if BR.SAFE_LEFT + 50 <= lx <= BR.SAFE_RIGHT - 50 and 580.0 <= ly <= 1220.0:
                typography.paint_text(
                    ctx, lbl, lx, ly, anchor="center", family="gmarket_bold", size=28,
                    fill=(255, 255, 255, int(245 * a_hook)), stroke_width=6,
                    stroke_fill=(14, 18, 26, int(235 * a_hook)), shadow_alpha=0,
                )

    # ============================================================
    # BEATS 2–6 (4.15–38.50s): Top Beat Header + Live Centered GDP Ranking Card
    # ============================================================
    headers = [
        (T_KOR - 0.05, T_FL - 0.05, "대한민국 GDP — $1.87조", BR.GOLD),
        (T_FL - 0.05, T_TWIST - 0.05, "미국 4위 플로리다 = 한국 전체!", BR.GOLD),
        (T_TWIST - 0.05, T_NY - 0.05, "진짜 충격은 상위 3개 주!", BR.CRIMSON),
        (T_NY - 0.05, T_TX - 0.05, "3위 뉴욕 — 한국 추월 ($2.47조)", BR.GOLD),
        (T_TX - 0.05, T_CA - 0.05, "2위 텍사스 — 한국의 1.55배!", BR.GOLD),
        # Fade out California header cleanly BEFORE SNL shock meme arrives at MEME_AT (36.16s)!
        (T_CA - 0.05, MEME_AT - 0.14, "1위 캘리포니아 — 한국×2 초월!", BR.CRIMSON),
    ]
    for h0, h1, htxt, hcol in headers:
        ah = _fade_window(t, h0, h1, fin=0.22, fout=0.20)
        if ah > 0.01:
            _draw_top_header(ctx, htxt, y=335.0, accent=hcol, alpha=ah)

    a_chart = _fade_window(t, T_KOR + 0.25, T_CTA + 0.05, fin=0.30, fout=0.28)
    if a_chart > 0.01:
        if t < T_FL:
            active_k = "kr"
        elif t < T_NY:
            active_k = "fl"
        elif t < T_TX:
            active_k = "ny"
        elif t < T_CA:
            active_k = "tx"
        else:
            active_k = "ca"
        _draw_gdp_chart_card(
            ctx,
            t,
            active_key=active_k,
            alpha=a_chart,
            cy=960.0,
            show_2x_line=(t >= T_CA + 0.40),
        )

    # ============================================================
    # BEAT 7 (38.50–45.10s): Debate CTA over Full Continental US Map
    # ============================================================
    a_cta = _fade_window(t, T_CTA - 0.10, DURATION + 1.0, fin=0.35, fout=0.01)
    if a_cta > 0.01:
        sc_cta = _lerp(0.90, 1.0, E.out_back(_clamp01((t - T_CTA) / 0.42)))
        BR.cta_question_card(
            ctx,
            "미국 빅4 주, 어디서 살아보고 싶나요?",
            option_a="뉴욕 · 캘리포니아",
            option_b="텍사스 · 플로리다",
            kicker="댓글로 알려주세요",
            W=W,
            y=975.0,
            scale=sc_cta,
            alpha=a_cta,
            t=t,
        )

    # Subtle top story progress bar
    BR.progress_bar(
        ctx,
        progress=t / DURATION,
        W=W,
        y=114.0,
        beat_marks=[
            T_KOR / DURATION,
            T_FL / DURATION,
            T_TWIST / DURATION,
            T_NY / DURATION,
            T_TX / DURATION,
            T_CA / DURATION,
            T_CTA / DURATION,
        ],
        accent=BR.GOLD,
        alpha=0.88,
    )
