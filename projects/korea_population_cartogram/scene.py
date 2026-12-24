"""Episode #2: Korea Population Cartogram — '국토 11.8%에 국민 절반이 산다? 한국 지도를 인구로 다시 그리면'

Features:
- Clean, uncluttered top canvas: NO top progress bar, NO top chapter pill, TRANSIENT year headers only (2019 / 2025)
- Real continuous rubber-sheet population cartogram across all 17 South Korean provinces (Capital area 12.6% -> 52.1%)
  with synchronized background coordinate grid warping
- 2 real reaction video memes fetched via GIPHY API (`assets/memes/*.mp4` + `Powered By GIPHY` `.meme.json`)
- Animated 2019 (50.0%) -> 2025 (50.9%) trend line chart + national urban cluster (17% land / 92% people) glow
- Real 17-province Median Age Heatmap (Sejong 40.7 vs Jeonnam 51.9, 11.2-year gap arc + animated characters)
- 1-second alternating Real Map <-> Population Cartogram comparison finale + regional comment CTA
- Gemini 3.8 Flash TTS custom 20s Korean storyteller voice (`voice_l753vja9ikap`) + Gmarket Sans Bold 70px centered subtitles.
"""
from __future__ import annotations

import math
import os

import cairo

from engine import brand as BR
from engine import cartogram as CG
from engine import ease as E
from engine import infographics as IG
from engine import sprites as SP
from engine import typography as TY
from engine.camera import CameraPath, View
from engine.canvas import hex2rgb
from engine.geo import all_borders, country, country_admin1_shapes
from engine.memes import MemeRenderer
from engine.timing import Words, active_subtitle_ex, find_vo

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
TILE_PROVIDER = "s2"
MAX_LEVEL = 9
ATTRIBUTION = True

# Royalty-free YouTube Audio Library BGM (0% Content ID risk)
MUSIC = ("documentary", -19.0)

# 3-way aligned opening hook text (<=2 lines, checked by `make.py check`)
HOOK_LINES = ("인구로 다시 그린", "충격의 한국 지도")

VO_OFFSET = 0.20
VW = Words(os.path.join(HERE, "vo", "words.json"), offset=VO_OFFSET)
VO = [(find_vo(HERE), VO_OFFSET)]
DURATION = min(58.5, round(VW.last_end + 1.40, 2))
SUBS = VW.build_subtitles(max_words=4, max_chars=14)

HIGHLIGHTS = {
    "사람": BR.GOLD_RGBA,
    "수로": BR.GOLD_RGBA,
    "수도권": BR.GOLD_RGBA,
    "11.8%": BR.GOLD_RGBA,
    "50.9%": BR.CRIMSON_RGBA,
    "50.9%까지": BR.CRIMSON_RGBA,
    "절반이": BR.CRIMSON_RGBA,
    "2019년": BR.GOLD_RGBA,
    "50%": BR.CRIMSON_RGBA,
    "2025년": BR.GOLD_RGBA,
    "17%": BR.GOLD_RGBA,
    "92%가": BR.CRIMSON_RGBA,
    "세종시로": (62, 224, 186, 255),
    "40.7세": (62, 224, 186, 255),
    "전남으로": BR.CRIMSON_RGBA,
    "51.9세": BR.CRIMSON_RGBA,
    "11살": BR.GOLD_RGBA,
    "커졌나요": BR.GOLD_RGBA,
    "작아졌나요": BR.CRIMSON_RGBA,
}


def w(phrase: str, n: int = 1) -> float:
    return VW.at(phrase, n)


# ---- Story Beat Cues (strictly word-anchored to Gemini 3.8 TTS timing) ----
T_HOOK_INFLATE = w("사람")
T_SEOUL = w("서울")
T_INCHEON = w("인천")
T_GYEONGGI = w("경기도를")
T_AREA_118 = w("11.8%")
T_MORPH_START = w("그런데")
T_POP_509 = w("50.9%", 1)
T_HALF = w("절반이")
T_Y2019 = w("2019년")
T_Y2025 = w("2025년")
T_URBAN_INTRO = w("놀라운")
T_URBAN_17 = w("17%")
T_URBAN_92 = w("92%가")
T_AGE_START = w("나이")
T_SEJONG = w("세종시로")
T_JEONNAM = w("전남으로")
T_GAP_11 = w("11살")
T_ENDING = w("여러분이") - 0.15

# ---- Activated Real GIPHY Video Memes (`projects/korea_population_cartogram/assets/memes/*.mp4`) ----
# Total meme time = 2.30s + 2.45s = 4.75s (~10.2% of 46.6s — well within <=20% & <=3.5s Reused Content guard!)
MEMES = [
    dict(
        at=round(T_HALF - 0.55, 2),
        duration=2.30,
        src="the_wire_shocked.mp4",
        mode="pip",
        top_text="국토 11.8% 땅에",
        bottom_text="국민 절반이 다 산다고?!",
        width=680,
        height=490,
        y=855,
    ),
    dict(
        at=round(T_URBAN_92 - 0.30, 2),
        duration=2.45,
        src="mind_blown_explosion.mp4",
        mode="pip",
        top_text="도시 17% 면적에",
        bottom_text="국민 92% 몰빵 실화?!",
        width=720,
        height=405,
        y=845,
    ),
]
MANUAL_MEMES = True

# ---- 2025 South Korea Population (millions) & Median Age (years) for all 17 Admin-1 Provinces ----
CAPITAL_AREA = ("Seoul", "Incheon", "Gyeonggi")

POP_2025 = {
    "Seoul": 9.33,
    "Incheon": 3.02,
    "Gyeonggi": 13.70,
    "Busan": 3.27,
    "Daegu": 2.36,
    "Daejeon": 1.44,
    "Gwangju": 1.41,
    "Ulsan": 1.10,
    "Sejong": 0.39,
    "Gangwon": 1.52,
    "North Chungcheong": 1.59,
    "South Chungcheong": 2.13,
    "North Jeolla": 1.74,
    "South Jeolla": 1.79,
    "North Gyeongsang": 2.53,
    "South Gyeongsang": 3.23,
    "Jeju": 0.67,
}

# Real 2025 median age per province (Sejong lowest 40.7, Jeonnam highest 51.9)
MEDIAN_AGE = {
    "Sejong": 40.7,
    "Gyeonggi": 44.3,
    "Seoul": 44.7,
    "Daejeon": 45.2,
    "Incheon": 45.4,
    "Gwangju": 45.5,
    "Ulsan": 45.8,
    "Jeju": 46.1,
    "South Chungcheong": 47.4,
    "North Chungcheong": 47.7,
    "Daegu": 48.0,
    "South Gyeongsang": 48.2,
    "Busan": 49.4,
    "North Jeolla": 50.0,
    "Gangwon": 50.2,
    "North Gyeongsang": 51.0,
    "South Jeolla": 51.9,
}

# Major South Korean urban hotspots representing the ~17% urbanized land holding 92% of residents
URBAN_HOTSPOTS = [
    ("수도권", 127.02, 37.52, 46.0),
    ("부산·울산", 129.08, 35.22, 28.0),
    ("대구", 128.60, 35.87, 23.0),
    ("대전·세종", 127.36, 36.38, 21.0),
    ("광주", 126.85, 35.16, 20.0),
    ("창원", 128.68, 35.23, 16.0),
    ("청주", 127.49, 36.64, 15.0),
    ("전주", 127.15, 35.82, 14.0),
    ("제주", 126.53, 33.50, 14.0),
]

SEOUL_LL = (126.98, 37.57)
SEJONG_LL = (127.29, 36.48)
JEONNAM_LL = (126.92, 34.86)

# ---- Dynamic 2.5D Camera Path ----
V_KOR_FULL = View.at(127.82, 35.82, 7.2)
V_CAPITAL_ZOOM = View.at(127.32, 36.82, 5.4)
V_CARTO_WIDE = View.at(127.75, 35.95, 7.6)
V_URBAN_WIDE = View.at(127.85, 35.75, 7.4)
V_AGE_PAIR = View.at(127.62, 35.72, 6.7)
V_ENDING = View.at(127.80, 35.88, 7.5)

cam = CameraPath(V_KOR_FULL)
cam.drift(0.0, T_SEOUL - 0.15, zoom=1.06)
cam.move(T_SEOUL - 0.15, T_SEOUL + 0.70, V_CAPITAL_ZOOM, ease=E.in_out_cubic)
cam.drift(T_SEOUL + 0.70, T_MORPH_START - 0.10, zoom=1.04)
cam.whip(T_MORPH_START - 0.10, T_MORPH_START + 0.65, V_CARTO_WIDE, arc_zoom=1.14)
cam.drift(T_MORPH_START + 0.65, T_Y2019 - 0.15, zoom=1.06)
cam.move(T_Y2019 - 0.15, T_Y2019 + 0.65, V_URBAN_WIDE, ease=E.in_out_cubic)
cam.drift(T_Y2019 + 0.65, T_AGE_START - 0.20, zoom=1.05)
cam.whip(T_AGE_START - 0.20, T_AGE_START + 0.55, V_AGE_PAIR, arc_zoom=1.12)
cam.drift(T_AGE_START + 0.55, T_ENDING - 0.10, zoom=1.05)
cam.move(T_ENDING - 0.10, T_ENDING + 0.50, V_ENDING, ease=E.in_out_cubic)
cam.drift(T_ENDING + 0.50, DURATION, zoom=1.04)

# Kinetic punches, impact shakes & subtle living breathe
cam.punch(0.10, dur=0.45, zoom=1.10)
cam.shake(T_POP_509 - 0.12, dur=0.42, px=20.0)     # Heavy cartogram pop impact!
cam.punch(T_POP_509 - 0.10, dur=0.50, zoom=1.10)
cam.punch(T_URBAN_17, dur=0.40, zoom=1.08)
cam.punch(T_AGE_START, dur=0.42, zoom=1.08)
cam.shake(T_GAP_11, dur=0.28, px=12.0)
cam.breathe(0.008)

# ---- Tactile Editorial SFX Cue List ----
SFX = [
    (0.05, "boom", dict(gain=0.58)),
    (T_HOOK_INFLATE - 0.15, "riser", dict(dur=0.95, gain=0.38)),
    (T_SEOUL, "pop", dict(gain=0.44)),
    (T_INCHEON, "pop", dict(gain=0.44)),
    (T_GYEONGGI, "pop", dict(gain=0.46)),
    (T_AREA_118, "click", dict(gain=0.48)),
    (T_MORPH_START, "riser", dict(dur=0.95, gain=0.42)),
    (T_POP_509 - 0.12, "boom", dict(gain=0.68)),
    (T_POP_509, "thump", dict(gain=0.60)),
    (MEMES[0]["at"], "record_scratch", dict(gain=0.45)),
    (T_Y2019, "click", dict(gain=0.44)),
    (T_Y2025, "ding", dict(gain=0.44)),
    (T_URBAN_17, "click", dict(gain=0.48)),
    (T_URBAN_17 + 0.25, "click", dict(gain=0.46)),
    (T_URBAN_17 + 0.50, "ding", dict(gain=0.44)),
    (MEMES[1]["at"], "pop", dict(gain=0.52)),
    (MEMES[1]["at"] + 1.55, "boom", dict(gain=0.55)),
    (T_AGE_START, "whoosh", dict(dur=0.55, gain=0.38)),
    (T_SEJONG, "pop", dict(gain=0.48)),
    (T_JEONNAM, "pop", dict(gain=0.48)),
    (T_GAP_11, "ding", dict(gain=0.52)),
    (T_GAP_11 + 0.06, "thump", dict(gain=0.44)),
    # 1-second alternating map <-> cartogram finale whooshes
    (T_ENDING + 0.10, "whoosh", dict(dur=0.36, gain=0.34)),
    (T_ENDING + 1.10, "whoosh", dict(dur=0.36, gain=0.34)),
    (T_ENDING + 2.10, "whoosh", dict(dur=0.36, gain=0.34)),
    (T_ENDING + 3.10, "whoosh", dict(dur=0.36, gain=0.34)),
    (T_ENDING + 4.10, "ding", dict(dur=0.40)),
]

KOR_OUTLINE = country("KOR")


def _lerp_hex(c1: str, c2: str, u: float) -> tuple[float, float, float]:
    u = E.clamp(u)
    r1, g1, b1 = hex2rgb(c1)
    r2, g2, b2 = hex2rgb(c2)
    return (r1 + (r2 - r1) * u, g1 + (g2 - g1) * u, b1 + (b2 - b1) * u)


def _age_color(age: float) -> tuple[float, float, float]:
    """Maps median age 40.7 (young emerald-teal) -> 46.3 (warm amber) -> 51.9 (deep crimson)."""
    u = E.clamp((age - 40.7) / (51.9 - 40.7))
    if u < 0.5:
        return _lerp_hex("#1FA98F", "#F2BE42", u * 2.0)
    return _lerp_hex("#F2BE42", "#CC3630", (u - 0.5) * 2.0)


def _cartogram_morph_at(t: float) -> float:
    """Computes continuous cartogram morph factor m in [0.0 (Real Map), 1.0 (Population Cartogram)]."""
    # 1. Hook teaser: subtle rubber-sheet inflation preview on "사람 수로 다시 그리면"
    if t < T_SEOUL:
        if t < T_HOOK_INFLATE:
            return 0.0
        p_up = E.prog(t, T_HOOK_INFLATE, T_HOOK_INFLATE + 1.25, E.in_out_cubic)
        p_dn = E.prog(t, T_SEOUL - 0.55, T_SEOUL, E.in_out_cubic)
        return 0.34 * p_up * (1.0 - p_dn)

    # 2. Area 11.8% hold at real geographic scale
    if t < T_MORPH_START:
        return 0.0

    # 3. Main dramatic inflation -> full population cartogram (50.9%!)
    if t < T_Y2019 - 0.20:
        return E.prog(t, T_MORPH_START, T_POP_509 + 0.15, lambda u: E.out_back(u, s=1.15))

    # 4. Smoothly return to true geography for 2019-2025 urban cluster & age heatmap
    if t < T_ENDING:
        return 1.0 - E.prog(t, T_Y2019 - 0.20, T_Y2019 + 0.55, E.in_out_cubic)

    # 5. Ending: crisp 1-second alternating Real Map <-> Population Cartogram comparison!
    elapsed = t - T_ENDING
    cycle = int(elapsed // 1.0)
    frac = elapsed % 1.0
    # Smooth 0.32s snap at start of each 1-second interval, hold cleanly for 0.68s
    snap = E.prog(frac, 0.0, 0.32, E.in_out_cubic)
    return snap if (cycle % 2 == 0) else (1.0 - snap)


def setup() -> dict:
    shapes = country_admin1_shapes("KOR", min_area=0.0001)
    cg = CG.build_cartogram(shapes, POP_2025, iters=26)
    return dict(
        global_borders=all_borders(),
        cartogram=cg,
        meme_renderer=MemeRenderer(HERE, fps=FPS),
    )


def camera(t: float) -> View:
    return cam(t)


def draw(fr, st: dict) -> None:
    t = fr.t
    c = fr.ctx
    cg: CG.CartogramModel = st["cartogram"]

    # 1. Clean rich editorial satellite backdrop (darker during urban glow for electric gold contrast)
    urban_glow = E.envelope(t, T_URBAN_17 - 0.35, T_AGE_START - 0.10, fade_in=0.35, fade_out=0.35)
    fr.grade_era(vintage=0.0, darken=0.28 + 0.34 * urban_glow, desat=0.14 + 0.28 * urban_glow)
    fr.vignette(0.42 + 0.14 * urban_glow)

    morph = _cartogram_morph_at(t)

    # 2. Warping Coordinate Distortion Grid (visibly bends as population cartogram inflates!)
    grid_a = 0.24 + 0.24 * min(1.0, abs(morph))
    cg.draw_grid(fr, morph=morph, color="#8ED8F8" if urban_glow < 0.3 else "#F5BE38", width=1.6, alpha=grid_a * (1.0 - 0.4 * urban_glow))

    # 3. Draw all 17 South Korean Provinces (Real <-> Population Cartogram + Choropleth Modes)
    age_mode = E.envelope(t, T_AGE_START - 0.10, T_ENDING + 0.10, fade_in=0.35, fade_out=0.35)
    cap_lit = E.prog(t, T_SEOUL - 0.05, T_GYEONGGI + 0.35) * (1.0 - max(urban_glow, age_mode))
    ending_mode = E.prog(t, T_ENDING - 0.10, T_ENDING + 0.20)

    # Soft shadow under Korea polygon cluster when morphed
    for name, reg in cg.regions.items():
        if name in CAPITAL_AREA:
            continue
        rings_m = reg.rings_at(morph)
        sr = fr.screen_rings(fr.wrap_rings(rings_m))
        if not sr:
            continue

        if age_mode > 0.02:
            r, g, b = _age_color(MEDIAN_AGE.get(name, 47.0))
            fill_rgba = (r, g, b, 0.88 * age_mode + 0.25 * (1.0 - age_mode))
            stroke_col = "#141821"
            stroke_w = 2.4
        elif urban_glow > 0.05:
            fill_rgba = (0.09, 0.13, 0.20, 0.72 * urban_glow + 0.35 * (1.0 - urban_glow))
            stroke_col = "#4E6178"
            stroke_w = 1.6
        else:
            # Soft muted slate-teal for non-capital provinces so Capital Area pops dramatically
            fill_rgba = (0.17, 0.28, 0.38, 0.76)
            stroke_col = "#DCE6F2"
            stroke_w = 2.0

        c.save()
        fr.path(sr)
        c.set_source_rgba(*fill_rgba)
        c.fill_preserve()
        sr_r, sr_g, sr_b = hex2rgb(stroke_col)
        c.set_source_rgba(sr_r, sr_g, sr_b, 0.88)
        c.set_line_width(stroke_w)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke()
        c.restore()

    # Draw Capital Area (Seoul, Incheon, Gyeonggi) on top so its dramatic inflation pops with gold/crimson glow!
    cap_order = ("Gyeonggi", "Incheon", "Seoul")
    cap_cues = {"Seoul": T_SEOUL, "Incheon": T_INCHEON, "Gyeonggi": T_GYEONGGI}
    cap_colors = {"Seoul": "#E8483E", "Incheon": "#F07A3A", "Gyeonggi": "#F5BE38"}

    for name in cap_order:
        reg = cg.regions.get(name)
        if not reg:
            continue
        sr = fr.screen_rings(fr.wrap_rings(reg.rings_at(morph)))
        if not sr:
            continue

        if age_mode > 0.02:
            r, g, b = _age_color(MEDIAN_AGE.get(name, 44.5))
            fill_rgba = (r, g, b, 0.92 * age_mode + 0.40 * (1.0 - age_mode))
            stroke_col = "#141821"
            stroke_w = 2.6
        elif urban_glow > 0.05:
            fill_rgba = (0.12, 0.17, 0.26, 0.78)
            stroke_col = "#68809B"
            stroke_w = 1.8
        else:
            lit_i = max(ending_mode, E.prog(t, cap_cues[name] - 0.10, cap_cues[name] + 0.35), min(1.0, abs(morph) * 2.5))
            r, g, b = _lerp_hex("#2D4A62", cap_colors[name], lit_i)
            fill_rgba = (r, g, b, 0.90)
            stroke_col = "#FFFFFF" if lit_i > 0.25 else "#DCE6F2"
            stroke_w = 3.2 if lit_i > 0.25 else 2.2

        c.save()
        fr.path(sr)
        c.set_source_rgba(*fill_rgba)
        c.fill_preserve()
        sr_r, sr_g, sr_b = hex2rgb(stroke_col)
        c.set_source_rgba(sr_r, sr_g, sr_b, 0.96)
        c.set_line_width(stroke_w)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke()
        c.restore()

        # Subtle warm glow border around Seoul/Gyeonggi when inflated
        if (cap_lit > 0.2 or ending_mode > 0.2) and age_mode < 0.2 and urban_glow < 0.2 and name == "Gyeonggi":
            fr.glow_stroke(sr, width=3.4, color="#FFF7DF", glow_color=BR.GOLD, alpha=0.85, glow=12.0)

    # 4. ACT 2: Area 11.8% -> Population 50.9% Cartogram Infographic + Animated Citizens
    if T_SEOUL <= t <= T_Y2019 + 0.15:
        cap_cx, cap_cy = fr.pt(*cg.regions["Gyeonggi"].centroid_at(morph))
        # Area 11.8% badge before inflation
        a118 = E.envelope(t, T_AREA_118 - 0.15, T_MORPH_START + 0.25, fade_in=0.14, fade_out=0.20)
        if a118 > 0.01:
            sc118 = E.prog(t, T_AREA_118 - 0.15, T_AREA_118 + 0.22, E.out_back)
            IG.cream_card(
                c, W * 0.5, 455,
                headline="수도권 면적 11.8%",
                subline="서울 · 인천 · 경기 합계",
                kicker="실제 땅 크기",
                width=650, height=166, show_checkbox=False,
                accent=BR.GOLD, scale=sc118, alpha=a118, headline_size=54,
            )
            TY.paint_text(
                c, "수도권 11.8%", cap_cx, cap_cy - 10, alpha=a118,
                family="gmarket_bold", size=40, fill=(255, 255, 255, 255),
                stroke_width=6, stroke_fill=(14, 18, 26, 245),
            )

        # Population 50.9% card + animated cheering/squeezed crowd on ballooned 수도권
        a509 = E.envelope(t, T_POP_509 - 0.25, T_Y2019 + 0.10, fade_in=0.14, fade_out=0.22)
        if a509 > 0.01:
            sc509 = E.prog(t, T_POP_509 - 0.25, T_POP_509 + 0.15, E.out_back)
            cnt_p = E.prog(t, T_POP_509 - 0.20, T_POP_509 + 0.75)
            pct_s = IG.animated_counter(50.9, cnt_p, prefix="인구 ", suffix="%", decimals=1)
            IG.cream_card(
                c, W * 0.5, 395,
                headline=f"11.8% → {pct_s}",
                subline="대한민국 국민 절반 이상 거주",
                kicker="인구 카토그램",
                width=720, height=168, show_checkbox=False,
                accent=BR.CRIMSON, scale=sc509, alpha=a509, headline_size=56,
            )
            # Fade map crowd & 50.9%! badge smoothly when Meme #1 PiP takes center stage
            m1_st = MEMES[0]["at"]
            m1_en = m1_st + MEMES[0]["duration"]
            non_meme1 = a509 * (1.0 - E.envelope(t, m1_st - 0.05, m1_en + 0.05, fade_in=0.12, fade_out=0.12))
            if non_meme1 > 0.01:
                for idx, (ox, oy, act, role) in enumerate((
                    (-94, 42, "cheer", "citizen"),
                    (-18, 18, "shock", "voter"),
                    (66, 38, "wave", "citizen"),
                    (22, 96, "walk", "voter"),
                )):
                    cp = E.prog(t, T_POP_509 + idx * 0.07, T_POP_509 + 0.34 + idx * 0.07)
                    SP.person(
                        c, cap_cx + ox, cap_cy + oy, scale=1.04, role=role,
                        facing=1 if idx % 2 == 0 else -1, alpha=non_meme1,
                        t=t, phase=idx * 0.45, action=act,
                        mood="shocked" if act == "shock" else "happy", pop_p=cp, prop="none",
                    )
                TY.kinetic_callout(
                    c, "50.9%!", cap_cx, cap_cy - 102, scale=sc509, alpha=non_meme1,
                    size=74, fill=BR.GOLD_RGBA, angle_deg=-5.0,
                )

    # 5. ACT 3: 2019 (50.0%) -> 2025 (50.9%) Trend Chart + Urban 17% / 92% Golden Cluster Glow
    chart_a = E.envelope(t, T_Y2019 - 0.10, T_URBAN_INTRO + 0.25, fade_in=0.18, fade_out=0.25)
    if chart_a > 0.01:
        ch_sc = E.prog(t, T_Y2019 - 0.10, T_Y2019 + 0.28, E.out_back)
        ch_p = E.prog(t, T_Y2019, T_Y2025 + 1.15, E.in_out_cubic)
        IG.trend_chart_card(
            c, W * 0.5, 485,
            points=[("2019", 50.0), ("2021", 50.4), ("2023", 50.7), ("2025", 50.9)],
            title="수도권 인구 비중 돌파 추이",
            threshold=50.0, threshold_label="50% 선",
            progress=ch_p, width=620, height=270,
            accent=BR.CRIMSON, scale=ch_sc, alpha=chart_a,
        )

    # National Urban 17% Hotspots Glowing (92% of Koreans live inside!)
    if urban_glow > 0.02:
        for idx, (ulbl, lon, lat, rad_px) in enumerate(URBAN_HOTSPOTS):
            up = E.prog(t, T_URBAN_17 - 0.25 + idx * 0.07, T_URBAN_17 + 0.12 + idx * 0.07, E.out_back)
            if up <= 0.01:
                continue
            ux, uy = fr.ll_to_screen(lon, lat)
            g = cairo.RadialGradient(ux, uy, 2.0, ux, uy, rad_px * 1.9 * up)
            g.add_color_stop_rgba(0.0, 1.0, 0.92, 0.55, 0.96 * urban_glow)
            g.add_color_stop_rgba(0.45, 0.96, 0.72, 0.18, 0.62 * urban_glow)
            g.add_color_stop_rgba(1.0, 0.96, 0.55, 0.10, 0.0)
            c.save()
            c.set_source(g)
            c.arc(ux, uy, rad_px * 1.9 * up, 0, 2 * math.pi)
            c.fill()
            c.restore()
            if idx < 5:
                m2_st = MEMES[1]["at"]
                m2_en = m2_st + MEMES[1]["duration"]
                non_meme2 = 1.0 - E.envelope(t, m2_st - 0.05, m2_en + 0.05, fade_in=0.12, fade_out=0.12)
                SP.radar_pulse(c, ux, uy, t=t + idx * 0.25, color=BR.GOLD, max_r=rad_px * 1.3, rings=1, alpha=urban_glow * 0.85 * non_meme2)
                if non_meme2 > 0.01:
                    TY.map_label(fr, ulbl, lon, lat, alpha=urban_glow * up * non_meme2, size=30, dy=-rad_px * 0.85 - 12, color=(255, 245, 200, 255))

        # Urban 17% -> 92% Card (clean headline before 92% count-up so "0%" never flashes!)
        u_card_a = E.envelope(t, T_URBAN_17 - 0.10, T_AGE_START - 0.20, fade_in=0.14, fade_out=0.22)
        if u_card_a > 0.01:
            uc_sc = E.prog(t, T_URBAN_17 - 0.10, T_URBAN_17 + 0.24, E.out_back)
            if t < T_URBAN_92 - 0.40:
                u_head = "전국 도시지역 단 17%"
            else:
                p92 = E.prog(t, T_URBAN_92 - 0.40, T_URBAN_92 + 0.55)
                u_head = f"도시 17% → {IG.animated_counter(92, p92, prefix='국민 ', suffix='% 거주')}"
            IG.cream_card(
                c, W * 0.5, 405,
                headline=u_head,
                subline="전국 도심 클러스터 초집중",
                kicker="도시 집중도",
                width=730, height=168, show_checkbox=False,
                accent=BR.GOLD, scale=uc_sc, alpha=u_card_a, headline_size=48,
            )

    # 6. ACT 4: Median Age Heatmap (Sejong 40.7 vs Jeonnam 51.9 -> 11.2-Year Gap!)
    if age_mode > 0.02:
        # Highlight Sejong & Jeonnam polygons with bold crisp outlines
        for sp_name, sp_col, sp_t in (("Sejong", "#3EE0BA", T_SEJONG), ("South Jeolla", "#FF5C58", T_JEONNAM)):
            lit = E.prog(t, sp_t - 0.20, sp_t + 0.25)
            if lit > 0.01 and sp_name in cg.regions:
                sr = fr.screen_rings(fr.wrap_rings(cg.regions[sp_name].orig_rings))
                if sr:
                    fr.glow_stroke(sr, width=4.8, color="#FFFFFF", glow_color=sp_col, alpha=age_mode * lit, glow=14.0)

        # Sejong callout + energetic young character
        sj_p = E.prog(t, T_SEJONG - 0.20, T_SEJONG + 0.20, E.out_back)
        if sj_p > 0.01:
            sx, sy = fr.ll_to_screen(*SEJONG_LL)
            SP.radar_pulse(c, sx, sy, t=t, color="#3EE0BA", max_r=62.0, alpha=age_mode)
            SP.person(c, sx - 78, sy + 16, scale=1.18, role="citizen", facing=1, alpha=age_mode,
                      t=t, action="cheer", mood="happy", pop_p=E.clamp(sj_p), prop="sign", sign_text="40.7!")
            TY.paint_text(
                c, "세종 40.7세", sx + 108, sy - 42, alpha=age_mode, scale=sj_p,
                family="gmarket_bold", size=44, fill=(92, 245, 206, 255),
                stroke_width=6, stroke_fill=(14, 18, 26, 245),
            )

        # Jeonnam callout + official/elder character
        jn_p = E.prog(t, T_JEONNAM - 0.20, T_JEONNAM + 0.20, E.out_back)
        if jn_p > 0.01:
            jx, jy = fr.ll_to_screen(*JEONNAM_LL)
            SP.radar_pulse(c, jx, jy, t=t, color=BR.CRIMSON, max_r=66.0, alpha=age_mode)
            SP.person(c, jx - 108, jy + 32, scale=1.18, role="official", facing=1, alpha=age_mode,
                      t=t, action="talk", mood="neutral", pop_p=E.clamp(jn_p), prop="none")
            TY.paint_text(
                c, "전남 51.9세", jx + 115, jy + 34, alpha=age_mode, scale=jn_p,
                family="gmarket_bold", size=44, fill=(255, 114, 108, 255),
                stroke_width=6, stroke_fill=(14, 18, 26, 245),
            )

        # Connecting arc Sejong <-> Jeonnam + 11.2세 차이 badge!
        arc_p = E.prog(t, T_JEONNAM, T_GAP_11 + 0.30, E.in_out_cubic)
        if arc_p > 0.01:
            fr.arc(SEJONG_LL, JEONNAM_LL, progress=arc_p, color="#F7F3E9", width=6.0,
                   alpha=age_mode, bend=-0.36, dash=[14, 9], arrow=True, head=22.0)

        gap_p = E.prog(t, T_GAP_11 - 0.15, T_GAP_11 + 0.24, E.out_back)
        if gap_p > 0.01:
            IG.multiplier_badge(c, W * 0.5 + 155, 810, text="11.2세 차!", scale=gap_p, alpha=age_mode, angle_deg=-5.0)

        # Top summary cream card for Age Heatmap
        age_sc = E.prog(t, T_AGE_START, T_AGE_START + 0.32, E.out_back)
        IG.cream_card(
            c, W * 0.5, 405,
            headline="세종 40.7세 vs 전남 51.9세",
            subline="전국 시·도 중위연령 히트맵",
            kicker="나이 지도 격차",
            width=760, height=166, show_checkbox=False,
            accent=BR.CRIMSON, scale=age_sc, alpha=age_mode, headline_size=44,
        )

    # 7. ACT 5: Ending 1-second Alternating Real Map <-> Population Cartogram + Debate CTA Card!
    if ending_mode > 0.01:
        # Crisp live mode tag above the map so 1-second morph swap is instantly readable
        mode_lbl = "인구 카토그램" if morph > 0.5 else "실제 면적 지도"
        mode_col = BR.CRIMSON if morph > 0.5 else "#2A6F8E"
        c.save()
        c.translate(W * 0.5, 360)
        bw, bh = 370.0, 68.0
        SP._rounded_rect(c, -bw * 0.5, -bh * 0.5, bw, bh, 34)
        c.set_source_rgba(*hex2rgb(mode_col), 0.94 * ending_mode)
        c.fill_preserve()
        c.set_source_rgba(*hex2rgb(BR.CREAM), 0.95 * ending_mode)
        c.set_line_width(3.4)
        c.stroke()
        TY.paint_text(
            c, mode_lbl, 0, 2, anchor="center", alpha=ending_mode,
            family="gmarket_bold", size=38, fill=(255, 255, 255, 255), shadow_alpha=0,
        )
        c.restore()

        cta_sc = E.prog(t, T_ENDING + 0.35, T_ENDING + 0.72, E.out_back)
        cta_a = E.envelope(t, T_ENDING + 0.35, DURATION - 0.08, fade_in=0.20, fade_out=0.22)
        if cta_a > 0.01:
            BR.cta_question_card(
                c,
                question="우리 동네는 이 지도에서,",
                option_a="커졌다",
                option_b="작아졌다",
                kicker="댓글로 알려주세요!",
                W=W, y=1095.0, scale=cta_sc, alpha=cta_a, t=t,
            )

    # 8. Transient Year Pop-ups ONLY when specific years are spoken (2019 -> 2025, NO persistent top bars!)
    y2019_a = E.envelope(t, T_Y2019 - 0.05, T_Y2025 - 0.10, fade_in=0.14, fade_out=0.25)
    if y2019_a > 0.01:
        TY.year_header(c, "2019", alpha=y2019_a, W=W, y=220.0, scale=E.prog(t, T_Y2019 - 0.05, T_Y2019 + 0.26, E.out_back))
    y2025_a = E.envelope(t, T_Y2025 - 0.05, T_Y2025 + 2.25, fade_in=0.14, fade_out=0.35)
    if y2025_a > 0.01:
        TY.year_header(c, "2025", alpha=y2025_a, W=W, y=220.0, scale=E.prog(t, T_Y2025 - 0.05, T_Y2025 + 0.26, E.out_back))

    # 9. 0~2.7s 3-Way Aligned Huge Centered Opening Hook Banner (Clean empty top sky above!)
    hook_a = E.envelope(t, 0.0, T_HOOK_INFLATE + 0.85, fade_in=0.10, fade_out=0.24)
    if hook_a > 0.01:
        hb_sc = E.prog(t, 0.0, 0.28, E.out_back)
        BR.hook_banner(
            c, HOOK_LINES[0], HOOK_LINES[1],
            kicker="한국 인구 카토그램",
            W=W, y=410.0, scale=hb_sc, alpha=hook_a,
            accent=BR.GOLD, kicker_bg=BR.CRIMSON, t=t,
        )

    # 10. Real Video Memes via Activated `agent-memes` Local Library (rendered above map, below subtitles!)
    st["meme_renderer"].draw(fr, MEMES)

    # 11. Big Centered Gmarket Sans Bold Korean Subtitles (70px, keyword highlights, kinetic pop-in)
    sub_txt, sub_a, sub_age = active_subtitle_ex(SUBS, t)
    if sub_txt:
        TY.voiceover_subtitle(
            c, sub_txt, alpha=sub_a, age=sub_age,
            W=W, y=1365.0, size=70, highlights=HIGHLIGHTS, max_chars_per_line=11,
        )

    # 12. Subtle tail fade-out
    tail_fade = E.prog(t, DURATION - 0.40, DURATION, E.in_cubic)
    if tail_fade > 0.005:
        c.set_source_rgba(0.02, 0.04, 0.07, tail_fade)
        c.rectangle(0, 0, W, H)
        c.fill()
