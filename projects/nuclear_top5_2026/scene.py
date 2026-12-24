"""Episode #3: 2026 Nuclear Warheads TOP 5 — '핵탄두 1·2위가 나머지 7개국 합계의 6배인 이유 (2026 TOP 5)'

Style Architecture (per docs/STYLE_GUIDE.md SSOT):
- Core Defaults preserved: clean top canvas (NO top progress bar, NO top chapter pill), transient `2026` year pop-up,
  centered Gmarket Sans Bold 70px keyword-highlighted subtitles, real GIPHY reaction clips + Meme SFX, debate CTA card.
- Project `style_overrides`: dark geopolitical radar satellite palette, crimson/amber radiation shockwaves,
  extruded 3D vertical warhead pillars (UK/France/China -> USA/Russia ceiling-breakers), 1:6 bar showdown card,
  Korean Peninsula DMZ comparison, and subtle `※ 2026.1 SIPRI/FAS 추정치` micro-footnote.
"""
from __future__ import annotations

import math
import os

import cairo

from engine import brand as BR
from engine import ease as E
from engine import infographics as IG
from engine import sprites as SP
from engine import typography as TY
from engine.camera import CameraPath, View
from engine.canvas import hex2rgb
from engine.geo import all_borders, country
from engine.memes import MemeRenderer
from engine.timing import Words, active_subtitle_ex, find_vo

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
TILE_PROVIDER = "s2"
MAX_LEVEL = 7
ATTRIBUTION = True

# Royalty-free YouTube Audio Library BGM (0% Content ID risk)
MUSIC = ("tension", -19.5)

# 3-way aligned opening hook text (<=2 lines, checked by `make.py check`)
HOOK_LINES = ("전 세계 핵무기 86%", "단 두 나라가 쥐고 있다")

VO_OFFSET = 0.20
VW = Words(os.path.join(HERE, "vo", "words.json"), offset=VO_OFFSET)
VO = [(find_vo(HERE), VO_OFFSET)]
DURATION = min(58.5, round(VW.last_end + 1.40, 2))
SUBS = VW.build_subtitles(max_words=4, max_chars=14)

HIGHLIGHTS = {
    "86%.": BR.CRIMSON_RGBA,
    "두": BR.GOLD_RGBA,
    "2026년": BR.GOLD_RGBA,
    "TOP": BR.GOLD_RGBA,
    "5!": BR.GOLD_RGBA,
    "5위": BR.GOLD_RGBA,
    "225발.": BR.GOLD_RGBA,
    "4위": BR.GOLD_RGBA,
    "370발.": BR.GOLD_RGBA,
    "3위": BR.GOLD_RGBA,
    "620발.": BR.GOLD_RGBA,
    "1,215발뿐입니다.": BR.GOLD_RGBA,
    "2위": BR.CRIMSON_RGBA,
    "미국,": BR.CRIMSON_RGBA,
    "5,042발.": BR.CRIMSON_RGBA,
    "1위": BR.CRIMSON_RGBA,
    "러시아,": BR.CRIMSON_RGBA,
    "5,420발!": BR.CRIMSON_RGBA,
    "1만": BR.CRIMSON_RGBA,
    "462발.": BR.CRIMSON_RGBA,
    "7개국을": BR.GOLD_RGBA,
    "1,725발.": BR.GOLD_RGBA,
    "6분의": BR.CRIMSON_RGBA,
    "1": BR.CRIMSON_RGBA,
    "북한은": BR.CRIMSON_RGBA,
    "60발.": BR.CRIMSON_RGBA,
    "한국도": (78, 224, 196, 255),
    "핵무장해야": BR.GOLD_RGBA,
}


def w(phrase: str, n: int = 1) -> float:
    return VW.at(phrase, n)


# ---- Story Beat Cues (strictly word-anchored to Gemini 3.8 TTS timing) ----
T_86 = w("86%")
T_YEAR_2026 = w("2026년")
T_UK = w("5위")
T_UK_VAL = w("225발")
T_FRA = w("4위")
T_FRA_VAL = w("370발")
T_CHN = w("3위")
T_CHN_VAL = w("620발")
T_SUM_3 = w("1,215발")
T_SHIFT = w("체급이")
T_USA = w("2위")
T_USA_VAL = w("5,042발")
T_RUS = w("1위")
T_RUS_VAL = w("5,420발")
T_SUM_2 = w("무려")
T_SEVEN_START = w("중국", 2)
T_SEVEN_UK = w("영국", 2)
T_SEVEN_FRA = w("프랑스", 2)
T_SEVEN_IND = w("인도")
T_SEVEN_PAK = w("파키스탄")
T_SEVEN_ISR = w("이스라엘")
T_SEVEN_PRK = w("북한까지")
T_CLASH = w("나머지")
T_CLASH_1725 = w("1,725발")
T_ONE_SIXTH = w("미·러")
T_KOREA_DIVE = w("그리고")
T_NK_60 = w("북한은")
T_SK_CTA = w("여러분")

# ---- Real GIPHY Reaction Memes + Dedicated Meme SFX (what / vine_boom / bwek / applause) ----
# Total meme time = 2.15s + 2.15s = 4.30s (9.5% <= 20% Reused Content guard, each <= 3.5s)
MEMES = [
    dict(
        at=round(T_SUM_2 - 0.50, 2),
        duration=2.15,
        src="shocked_cat.mp4",
        mode="pip",
        top_text="미·러 단 두 나라가",
        bottom_text="무려 10,462발?!",
        width=620,
        height=490,
        y=855,
        sfx=[("what", 0.0), ("vine_boom", 0.14)],
        sfx_gain=0.92,
    ),
    dict(
        at=round(T_ONE_SIXTH - 0.10, 2),
        duration=2.15,
        src="citizen_kane_applause.mp4",
        mode="pip",
        top_text="7개국 싹 다 합쳐도",
        bottom_text="고작 6분의 1... 짝짝짝",
        width=660,
        height=480,
        y=855,
        sfx=[("bwek", 0.0), ("applause", 0.24)],
        sfx_gain=0.92,
    ),
]
MANUAL_MEMES = True

# ---- Key Geographic Coordinates (verified Metropolitan centroids for clean pillar placement) ----
LL_UK = (-1.8, 53.2)
LL_FRA = (2.4, 46.6)
LL_CHN = (104.2, 35.8)
LL_USA = (-98.5, 39.8)
LL_RUS = (68.0, 61.5)
LL_IND = (79.0, 21.8)
LL_PAK = (69.3, 30.2)
LL_ISR = (34.9, 31.4)
LL_PRK = (126.8, 39.8)
LL_KOR = (127.8, 36.2)

# ---- Dynamic 2.5D Tactical Camera Choreography ----
# Atlantic-centered Northern Hemisphere shows USA (left) & Russia (right) together with zero antimeridian split!
V_WORLD_SUPER = View.at(-10.0, 50.0, 222.0)
V_EUROPE = View.at(1.2, 50.2, 24.0)
V_CHINA = View.at(104.5, 35.5, 42.0)
V_USA_ZOOM = View.at(-97.5, 41.0, 58.0)
V_RUS_ZOOM = View.at(68.0, 61.0, 74.0)
V_DUO_WIDE = View.at(-12.0, 51.0, 218.0)
V_EURASIA_7 = View.at(64.0, 35.0, 128.0)
V_KOREA = View.at(127.4, 38.0, 9.8)

cam = CameraPath(V_WORLD_SUPER)
cam.drift(0.0, T_UK - 0.30, zoom=1.08)
cam.whip(T_UK - 0.30, T_UK + 0.45, V_EUROPE, arc_zoom=1.18)
cam.drift(T_UK + 0.45, T_CHN - 0.30, zoom=1.06)
cam.whip(T_CHN - 0.30, T_CHN + 0.45, V_CHINA, arc_zoom=1.22)
cam.drift(T_CHN + 0.45, T_USA - 0.35, zoom=1.06)
cam.whip(T_USA - 0.35, T_USA + 0.40, V_USA_ZOOM, arc_zoom=1.25)
cam.drift(T_USA + 0.40, T_RUS - 0.35, zoom=1.05)
cam.whip(T_RUS - 0.35, T_RUS + 0.40, V_RUS_ZOOM, arc_zoom=1.24)
cam.drift(T_RUS + 0.40, T_SUM_2 - 0.70, zoom=1.05)
cam.move(T_SUM_2 - 0.70, T_SUM_2 + 0.10, V_DUO_WIDE, ease=E.in_out_cubic)
cam.drift(T_SUM_2 + 0.10, T_SEVEN_START - 0.30, zoom=1.04)
cam.whip(T_SEVEN_START - 0.30, T_SEVEN_START + 0.45, V_EURASIA_7, arc_zoom=1.16)
cam.drift(T_SEVEN_START + 0.45, T_KOREA_DIVE - 0.25, zoom=1.06)
cam.whip(T_KOREA_DIVE - 0.25, T_KOREA_DIVE + 0.55, V_KOREA, arc_zoom=1.35)
cam.drift(T_KOREA_DIVE + 0.55, DURATION, zoom=1.07)

# Kinetic punches, heavy warhead impact shakes & tactical breathe
cam.punch(0.08, dur=0.45, zoom=1.11)
cam.punch(T_UK_VAL, dur=0.30, zoom=1.07)
cam.punch(T_FRA_VAL, dur=0.30, zoom=1.07)
cam.punch(T_CHN_VAL, dur=0.34, zoom=1.08)
cam.shake(T_USA_VAL - 0.08, dur=0.42, px=22.0)
cam.punch(T_USA_VAL - 0.08, dur=0.42, zoom=1.10)
cam.shake(T_RUS_VAL - 0.08, dur=0.46, px=26.0)
cam.punch(T_RUS_VAL - 0.08, dur=0.45, zoom=1.11)
cam.shake(T_CLASH_1725 - 0.05, dur=0.30, px=14.0)
cam.punch(T_NK_60, dur=0.40, zoom=1.09)
cam.breathe(0.008)

# ---- Tactile & Military SFX Cue List (Meme SFX are auto-mixed from MEMES above!) ----
SFX = [
    (0.04, "nuclear_alarm", dict(dur=1.25, gain=0.52)),
    (0.10, "boom", dict(gain=0.68)),
    (T_YEAR_2026, "click", dict(gain=0.42)),
    (T_UK_VAL - 0.05, "pop", dict(gain=0.48)),
    (T_UK_VAL + 0.05, "click", dict(gain=0.42)),
    (T_FRA_VAL - 0.05, "pop", dict(gain=0.48)),
    (T_FRA_VAL + 0.05, "click", dict(gain=0.42)),
    (T_CHN_VAL - 0.05, "pop", dict(gain=0.52)),
    (T_CHN_VAL + 0.05, "thump", dict(gain=0.46)),
    (T_SUM_3 - 0.05, "ding", dict(gain=0.44)),
    (T_SHIFT - 0.10, "riser", dict(dur=0.95, gain=0.44)),
    (T_USA_VAL - 0.10, "boom", dict(gain=0.72)),
    (T_USA_VAL, "thump", dict(gain=0.62)),
    (T_RUS_VAL - 0.10, "boom", dict(gain=0.78)),
    (T_RUS_VAL, "thump", dict(gain=0.66)),
    # Rapid tactical sonar pings for the 7 countries
    (T_SEVEN_START, "click", dict(gain=0.44)),
    (T_SEVEN_UK, "click", dict(gain=0.44)),
    (T_SEVEN_FRA, "click", dict(gain=0.44)),
    (T_SEVEN_IND, "click", dict(gain=0.46)),
    (T_SEVEN_PAK, "click", dict(gain=0.46)),
    (T_SEVEN_ISR, "click", dict(gain=0.46)),
    (T_SEVEN_PRK, "ding", dict(gain=0.48)),
    (T_CLASH, "dramatic_chord", dict(dur=1.05, gain=0.62)),
    (T_KOREA_DIVE - 0.15, "whoosh", dict(dur=0.62, gain=0.46)),
    (T_NK_60 - 0.05, "nuclear_alarm", dict(dur=1.05, gain=0.42)),
    (T_NK_60, "thump", dict(gain=0.55)),
    (T_SK_CTA + 0.20, "ding", dict(gain=0.44)),
]


def _draw_tactical_grid(fr, alpha: float = 0.18) -> None:
    """Subtle dark geopolitical radar coordinate grid."""
    if alpha <= 0.01:
        return
    c = fr.ctx
    c.save()
    c.set_source_rgba(0.95, 0.34, 0.28, alpha)
    c.set_line_width(1.2)
    step = 120
    for x in range(0, fr.W + 1, step):
        c.move_to(x, 0)
        c.line_to(x, fr.H)
    for y in range(0, fr.H + 1, step):
        c.move_to(0, y)
        c.line_to(fr.W, y)
    c.stroke()
    c.restore()


def _glow_country(fr, place, fill_hex: str, border_hex: str = "#FFFFFF", glow_hex: str = "#FF453A", fill_a: float = 0.72, alpha: float = 1.0) -> None:
    if alpha <= 0.01:
        return
    sr = fr.screen_rings(fr.wrap_rings(place.merc_rings))
    if not sr:
        return
    c = fr.ctx
    r, g, b = hex2rgb(fill_hex)
    c.save()
    fr.path(sr)
    c.set_source_rgba(r, g, b, fill_a * alpha)
    c.fill()
    c.restore()
    fr.glow_stroke(sr, width=3.2, color=border_hex, glow_color=glow_hex, alpha=0.92 * alpha, glow=14.0)


def _draw_radiation_burst(c: cairo.Context, x: float, y: float, t: float, max_r: float = 120.0, color: str = "#FF3B30", alpha: float = 1.0) -> None:
    if alpha <= 0.01:
        return
    r, g, b = hex2rgb(color)
    rad = cairo.RadialGradient(x, y, 4.0, x, y, max_r)
    rad.add_color_stop_rgba(0.0, 1.0, 0.85, 0.55, 0.90 * alpha)
    rad.add_color_stop_rgba(0.35, r, g, b, 0.55 * alpha)
    rad.add_color_stop_rgba(1.0, r, g, b, 0.0)
    c.save()
    c.set_source(rad)
    c.arc(x, y, max_r, 0, 2 * math.pi)
    c.fill()
    c.restore()
    SP.radar_pulse(c, x, y, t=t, color=color, max_r=max_r * 1.15, rings=2, alpha=0.88 * alpha)


def setup() -> dict:
    return dict(
        borders=all_borders(),
        rus=country("RUS"),
        usa=country("USA"),
        chn=country("CHN"),
        fra=country("FRA"),
        gbr=country("GBR"),
        ind=country("IND"),
        pak=country("PAK"),
        isr=country("ISR"),
        prk=country("PRK"),
        kor=country("KOR"),
        meme_renderer=MemeRenderer(HERE, fps=FPS),
    )


def camera(t: float) -> View:
    return cam(t)


def draw(fr, st: dict) -> None:
    t = fr.t
    c = fr.ctx

    # 1. Dark Geopolitical Radar Satellite Grade (deep charcoal-navy + sharp tactical vignette)
    fr.grade_era(vintage=0.0, darken=0.52, desat=0.45)
    fr.vignette(0.58)
    _draw_tactical_grid(fr, alpha=0.10)
    fr.draw_global_borders(st["borders"], color="#8CA2BC", alpha=0.28, width=1.2)

    # Subtle SIPRI/FAS data source micro-footnote in top safe margin (fades before USA/RUS ceiling pillars)
    fn_a = E.envelope(t, 0.0, T_USA - 0.30, fade_in=0.20, fade_out=0.35)
    if fn_a > 0.01:
        TY.paint_text(
            c, "※ 2026.1 SIPRI / FAS 추정치", W * 0.5, 118.0, anchor="center", alpha=0.70 * fn_a,
            family="gmarket_medium", size=22, fill=(220, 228, 238, 255),
            stroke_width=3, stroke_fill=(10, 14, 22, 220),
        )

    # 2. ACT 1 (0 ~ T_UK): Dark globe with ONLY USA & Russia exploding in crimson radiation glow!
    act1_a = E.envelope(t, 0.0, T_UK + 0.15, fade_in=0.10, fade_out=0.35)
    if act1_a > 0.01:
        pulse = 0.85 + 0.15 * math.sin(t * 7.0)
        _glow_country(fr, st["usa"], "#C82824", "#FFE082", "#FF3B30", fill_a=0.72 * pulse, alpha=act1_a)
        _glow_country(fr, st["rus"], "#D62822", "#FFE082", "#FF3B30", fill_a=0.76 * pulse, alpha=act1_a)
        ux, uy = fr.ll_to_screen(*LL_USA)
        rx, ry = fr.ll_to_screen(*LL_RUS)
        _draw_radiation_burst(c, ux, uy, t, max_r=115.0, color="#FF453A", alpha=act1_a)
        _draw_radiation_burst(c, rx, ry, t + 0.35, max_r=135.0, color="#FF453A", alpha=act1_a)
        TY.map_label(fr, "미국", *LL_USA, alpha=act1_a, size=42, dy=48, color=(255, 224, 120, 255))
        TY.map_label(fr, "러시아", *LL_RUS, alpha=act1_a, size=42, dy=48, color=(255, 224, 120, 255))

        # Connecting tension arc across Atlantic/Arctic with "86%!" badge
        a86 = E.prog(t, T_86 - 0.15, T_86 + 0.55, E.in_out_cubic)
        if a86 > 0.01:
            fr.arc(LL_USA, LL_RUS, progress=a86, color=BR.GOLD, width=5.5, alpha=act1_a, bend=0.22, dash=[14, 10])
            IG.multiplier_badge(c, W * 0.5, 690, text="전 세계 86%!", scale=E.out_back(a86) * 0.95, alpha=act1_a, angle_deg=-3.5)

    # 3. ACT 2 (T_UK ~ T_SHIFT): 5위 영국 225 · 4위 프랑스 370 · 3위 중국 620 + 3D Rising Pillars + Subtotal 1,215!
    act2_a = E.envelope(t, T_UK - 0.20, T_USA - 0.20, fade_in=0.25, fade_out=0.35)
    if act2_a > 0.01:
        # Europe: UK (#5, 225) & France (#4, 370)
        eu_a = act2_a * (1.0 - E.prog(t, T_CHN - 0.25, T_CHN + 0.20))
        if eu_a > 0.01:
            p_uk = E.prog(t, T_UK, T_UK_VAL + 0.45, E.out_back)
            if p_uk > 0.01:
                _glow_country(fr, st["gbr"], "#E09F3E", "#FFF5D6", BR.GOLD, fill_a=0.72, alpha=eu_a)
                ux, uy = fr.ll_to_screen(*LL_UK)
                v_uk = IG.animated_counter(225, E.prog(t, T_UK, T_UK_VAL + 0.50), suffix="발")
                IG.pillar_3d(
                    c, ux, uy, height_px=150.0, width_px=54.0, color="#E09F3E",
                    progress=E.clamp(p_uk), label="영국", value_text=v_uk, rank_text="5위", alpha=eu_a,
                )
            p_fr = E.prog(t, T_FRA, T_FRA_VAL + 0.45, E.out_back)
            if p_fr > 0.01:
                _glow_country(fr, st["fra"], "#F07A3A", "#FFF5D6", "#F07A3A", fill_a=0.72, alpha=eu_a)
                fx, fy = fr.ll_to_screen(*LL_FRA)
                v_fr = IG.animated_counter(370, E.prog(t, T_FRA, T_FRA_VAL + 0.50), suffix="발")
                IG.pillar_3d(
                    c, fx + 24, fy + 16, height_px=245.0, width_px=58.0, color="#F07A3A",
                    progress=E.clamp(p_fr), label="프랑스", value_text=v_fr, rank_text="4위", alpha=eu_a,
                )

        # East Asia: China (#3, 620)
        ch_a = act2_a * E.prog(t, T_CHN - 0.20, T_CHN + 0.25)
        if ch_a > 0.01:
            p_cn = E.prog(t, T_CHN, T_CHN_VAL + 0.50, E.out_back)
            _glow_country(fr, st["chn"], "#E85D38", "#FFF5D6", "#FF6B4A", fill_a=0.74, alpha=ch_a)
            cx, cy = fr.ll_to_screen(*LL_CHN)
            v_cn = IG.animated_counter(620, E.prog(t, T_CHN, T_CHN_VAL + 0.50), suffix="발")
            IG.pillar_3d(
                c, cx, cy, height_px=370.0, width_px=72.0, depth_px=24.0, color="#E85D38",
                progress=E.clamp(p_cn), label="중국", value_text=v_cn, rank_text="3위", alpha=ch_a,
            )

        # Live Running Subtotal Cream Card (ticks 225 -> 595 -> 1,215!)
        sub_a = E.envelope(t, T_UK_VAL - 0.10, T_USA - 0.30, fade_in=0.18, fade_out=0.25)
        if sub_a > 0.01:
            if t < T_FRA_VAL:
                cur_tot = int(225 * E.prog(t, T_UK_VAL - 0.1, T_UK_VAL + 0.45))
                sub_line = "5위 영국 225발"
            elif t < T_CHN_VAL:
                cur_tot = int(225 + 370 * E.prog(t, T_FRA_VAL - 0.1, T_FRA_VAL + 0.45))
                sub_line = "영국 225 + 프랑스 370"
            else:
                cur_tot = int(595 + 620 * E.prog(t, T_CHN_VAL - 0.1, T_SUM_3 + 0.35))
                sub_line = "3·4·5위 세 나라 전부 합쳐도"
            IG.cream_card(
                c, W * 0.5, 365,
                headline=f"합계 {cur_tot:,}발",
                subline=sub_line,
                kicker="3~5위 누적 핵탄두",
                width=650, height=160, show_checkbox=False,
                accent=BR.GOLD, scale=E.prog(t, T_UK_VAL - 0.10, T_UK_VAL + 0.25, E.out_back),
                alpha=sub_a, headline_size=56,
            )

    # 4. ACT 3 (T_USA ~ T_SEVEN_START): #2 USA 5,042 & #1 Russia 5,420 CEILING-BREAKING 3D PILLARS -> 10,462발!
    act3_a = E.envelope(t, T_USA - 0.20, T_SEVEN_START + 0.10, fade_in=0.22, fade_out=0.30)
    if act3_a > 0.01:
        # Fade map pillars cleanly while Meme #1 PiP takes center stage
        m1_st, m1_en = MEMES[0]["at"], MEMES[0]["at"] + MEMES[0]["duration"]
        non_meme1 = act3_a * (1.0 - E.envelope(t, m1_st - 0.05, m1_en + 0.05, fade_in=0.12, fade_out=0.12))

        # #2 USA (5,042)
        p_us = E.prog(t, T_USA, T_USA_VAL + 0.55, E.out_cubic)
        if p_us > 0.01:
            _glow_country(fr, st["usa"], "#D63830", "#FFF4D0", "#FF3B30", fill_a=0.78, alpha=act3_a)
            ux, uy = fr.ll_to_screen(*LL_USA)
            if non_meme1 > 0.01:
                v_us = IG.animated_counter(5042, E.prog(t, T_USA, T_USA_VAL + 0.55), suffix="발")
                # Massive 920px height literally pierces above the upper map horizon!
                IG.pillar_3d(
                    c, ux, uy, height_px=880.0, width_px=96.0, depth_px=28.0, color="#D63830",
                    progress=p_us, label="미국", value_text=v_us, rank_text="2위",
                    alpha=non_meme1, value_y_min=525.0,
                )

        # #1 Russia (5,420)
        p_ru = E.prog(t, T_RUS, T_RUS_VAL + 0.55, E.out_cubic)
        if p_ru > 0.01:
            _glow_country(fr, st["rus"], "#B81D24", "#FFF4D0", "#FF2D20", fill_a=0.82, alpha=act3_a)
            rx, ry = fr.ll_to_screen(*LL_RUS)
            if non_meme1 > 0.01:
                v_ru = IG.animated_counter(5420, E.prog(t, T_RUS, T_RUS_VAL + 0.55), suffix="발!")
                IG.pillar_3d(
                    c, rx, ry, height_px=960.0, width_px=104.0, depth_px=30.0, color="#B81D24",
                    progress=p_ru, label="러시아", value_text=v_ru, rank_text="1위",
                    alpha=non_meme1, value_y_min=525.0,
                )

        # Superpower Combined 10,462 Header Card
        c2_a = E.envelope(t, T_USA - 0.10, T_SEVEN_START, fade_in=0.15, fade_out=0.22)
        if c2_a > 0.01:
            if t < T_RUS:
                hd = f"2위 미국 {IG.animated_counter(5042, E.prog(t, T_USA, T_USA_VAL + 0.55), suffix='발')}"
                sub_t = "3·4·5위 합계(1,215발)의 4배 이상"
            elif t < T_SUM_2 - 0.65:
                hd = f"1위 러시아 {IG.animated_counter(5420, E.prog(t, T_RUS, T_RUS_VAL + 0.55), suffix='발')}"
                sub_t = "전 세계 단독 1위 보유국"
            else:
                hd = f"미·러 합계 {IG.animated_counter(10462, E.prog(t, T_SUM_2 - 0.65, T_SUM_2 + 0.55), suffix='발')}"
                sub_t = "전 세계 핵탄두의 무려 86% 점유"
            IG.cream_card(
                c, W * 0.5, 355,
                headline=hd,
                subline=sub_t,
                kicker="압도적 체급 차이",
                width=730, height=166, show_checkbox=False,
                accent=BR.CRIMSON, scale=E.prog(t, T_USA - 0.10, T_USA + 0.22, E.out_back),
                alpha=c2_a, headline_size=52,
            )

    # 5. ACT 4 (T_SEVEN_START ~ T_KOREA_DIVE): Light up all 7 other countries -> 10,462 vs 1,725 (6:1 Clash!)
    act4_a = E.envelope(t, T_SEVEN_START - 0.25, T_KOREA_DIVE + 0.10, fade_in=0.22, fade_out=0.28)
    if act4_a > 0.01:
        m2_st, m2_en = MEMES[1]["at"], MEMES[1]["at"] + MEMES[1]["duration"]
        non_meme2 = act4_a * (1.0 - E.envelope(t, m2_st - 0.05, m2_en + 0.05, fade_in=0.12, fade_out=0.12))

        seven_list = [
            ("chn", "중국", LL_CHN, T_SEVEN_START),
            ("gbr", "영국", LL_UK, T_SEVEN_UK),
            ("fra", "프랑스", LL_FRA, T_SEVEN_FRA),
            ("ind", "인도", LL_IND, T_SEVEN_IND),
            ("pak", "파키스탄", LL_PAK, T_SEVEN_PAK),
            ("isr", "이스라엘", LL_ISR, T_SEVEN_ISR),
            ("prk", "북한", LL_PRK, T_SEVEN_PRK),
        ]
        for key, lbl, ll, cue_t in seven_list:
            lit = E.prog(t, cue_t - 0.10, cue_t + 0.22)
            if lit > 0.01:
                _glow_country(fr, st[key], "#E5A93C", "#FFFFFF", BR.GOLD, fill_a=0.74, alpha=act4_a * lit)
                px, py = fr.ll_to_screen(*ll)
                SP.radar_pulse(c, px, py, t=t + cue_t, color=BR.GOLD, max_r=48.0, rings=1, alpha=non_meme2 * lit * 0.9)
                # Hide map labels once the centered 6:1 clash card takes focus
                lbl_a = non_meme2 * lit * (1.0 - E.prog(t, T_CLASH - 0.15, T_CLASH + 0.25))
                if lbl_a > 0.01:
                    TY.map_label(fr, lbl, *ll, alpha=lbl_a, size=34, dy=-22, color=(255, 240, 185, 255))

        # 1:6 Ratio Bar Clash Card (10,462 vs 1,725 = 6배 차이!)
        clash_a = E.envelope(t, T_CLASH - 0.15, m2_st + 0.10, fade_in=0.18, fade_out=0.18)
        if clash_a > 0.01:
            clash_p = E.prog(t, T_CLASH, T_CLASH_1725 + 0.85)
            IG.ratio_clash_bars(
                c, W * 0.5, 735,
                left_label="미·러 2개국",
                left_value="10,462발",
                left_ratio=1.0,
                right_label="나머지 7개국",
                right_value="1,725발",
                right_ratio=1725.0 / 10462.0,
                title="미·러 vs 나머지 7개국 총합",
                badge_text="6배 차이!",
                progress=clash_p,
                width=770, height=520,
                scale=E.prog(t, T_CLASH - 0.15, T_CLASH + 0.22, E.out_back),
                alpha=clash_a,
            )

        # Keep clean top context header during Meme #2
        m2_hdr = E.envelope(t, m2_st - 0.15, T_KOREA_DIVE, fade_in=0.15, fade_out=0.22)
        if m2_hdr > 0.01:
            IG.cream_card(
                c, W * 0.5, 365,
                headline="10,462발 vs 1,725발",
                subline="나머지 7개국 전부 합쳐도 6분의 1",
                kicker="압도적 1 : 6 격차",
                width=720, height=160, show_checkbox=False,
                accent=BR.CRIMSON, scale=1.0, alpha=m2_hdr, headline_size=50,
            )

    # 6. ACT 5 (T_KOREA_DIVE ~ DURATION): Dramatic Dive into Korean Peninsula (North ~60 vs South 0 + Debate CTA!)
    act5_a = E.envelope(t, T_KOREA_DIVE - 0.15, DURATION, fade_in=0.28, fade_out=0.35)
    if act5_a > 0.01:
        _glow_country(fr, st["prk"], "#CC2924", "#FFE082", "#FF3B30", fill_a=0.80, alpha=act5_a)
        _glow_country(fr, st["kor"], "#1E7B9C", "#D4F4FF", "#4AD8FF", fill_a=0.76, alpha=act5_a)

        # Pulsing DMZ dividing glow line across 38th parallel
        dmz_p = E.prog(t, T_KOREA_DIVE + 0.15, T_KOREA_DIVE + 0.85, E.in_out_cubic)
        if dmz_p > 0.01:
            fr.arc((126.1, 37.85), (128.45, 38.62), progress=dmz_p, color=BR.GOLD, width=6.5, alpha=act5_a, bend=0.06, dash=[14, 10])

        # North Korea ~60 warheads pulsing pin
        nk_p = E.prog(t, T_NK_60 - 0.20, T_NK_60 + 0.30, E.out_back)
        if nk_p > 0.01:
            nx, ny = fr.ll_to_screen(*LL_PRK)
            _draw_radiation_burst(c, nx, ny, t, max_r=92.0, color="#FF3B30", alpha=act5_a)
            v_nk = IG.animated_counter(60, E.prog(t, T_NK_60, T_NK_60 + 0.60), prefix="추정 ", suffix="발")
            IG.pillar_3d(
                c, nx, ny + 18, height_px=155.0, width_px=56.0, color="#D63830",
                progress=E.clamp(nk_p), label="북한", value_text=v_nk, alpha=act5_a, value_y_min=360.0,
            )

        # South Korea 0 warheads pin (fades cleanly to 0 before CTA card rises)
        sk_p = E.prog(t, T_NK_60 + 0.20, T_SK_CTA + 0.05, E.out_back)
        cta_fade = 1.0 - E.prog(t, T_SK_CTA - 0.05, T_SK_CTA + 0.22)
        if sk_p > 0.01 and cta_fade > 0.01:
            sx, sy = fr.ll_to_screen(*LL_KOR)
            SP.radar_pulse(c, sx, sy, t=t + 0.4, color="#4AD8FF", max_r=54.0, rings=1, alpha=act5_a * cta_fade)
            TY.paint_text(
                c, "한국 0발", sx, sy + 20, anchor="center", alpha=act5_a * cta_fade, scale=sk_p,
                family="gmarket_bold", size=44, fill=(130, 238, 255, 255),
                stroke_width=7, stroke_fill=(14, 18, 26, 250),
            )

        # Top Korean Peninsula Summary Cream Card
        IG.cream_card(
            c, W * 0.5, 345,
            headline="북한 추정 60발 vs 한국 0발",
            subline="휴전선 너머 코앞의 핵 비대칭",
            kicker="한반도 핵 현황",
            width=760, height=160, show_checkbox=False,
            accent=BR.CRIMSON, scale=E.prog(t, T_KOREA_DIVE, T_KOREA_DIVE + 0.35, E.out_back),
            alpha=act5_a, headline_size=44,
        )

        # High-Engagement Opinion Debate CTA Card!
        cta_a = E.envelope(t, T_SK_CTA + 0.05, DURATION - 0.06, fade_in=0.20, fade_out=0.20)
        if cta_a > 0.01:
            cta_sc = E.prog(t, T_SK_CTA + 0.05, T_SK_CTA + 0.42, E.out_back)
            BR.cta_question_card(
                c,
                question="한국도 자체 핵무장해야 할까?",
                option_a="찬성",
                option_b="반대",
                kicker="댓글로 의견을 알려주세요!",
                W=W, y=1085.0, scale=cta_sc, alpha=cta_a, t=t,
            )

    # 7. Transient `2026` Year Header ONLY when "2026년" is spoken (~2.1s, Core Default SSOT!)
    y26_a = E.envelope(t, T_YEAR_2026 - 0.05, T_UK + 0.10, fade_in=0.14, fade_out=0.28)
    if y26_a > 0.01:
        TY.year_header(
            c, "2026", alpha=y26_a, W=W, y=225.0,
            scale=E.prog(t, T_YEAR_2026 - 0.05, T_YEAR_2026 + 0.25, E.out_back),
        )

    # 8. 0~3.2s Huge Centered 3-Way Aligned Opening Hook Banner
    hook_a = E.envelope(t, 0.0, T_YEAR_2026 - 0.20, fade_in=0.08, fade_out=0.26)
    if hook_a > 0.01:
        BR.hook_banner(
            c, HOOK_LINES[0], HOOK_LINES[1],
            kicker="2026 핵탄두 서열 TOP 5",
            W=W, y=420.0, scale=E.prog(t, 0.0, 0.26, E.out_back),
            alpha=hook_a, accent=BR.GOLD, kicker_bg=BR.CRIMSON, t=t,
        )

    # 9. Real GIPHY Reaction Memes (rendered above map & cards, below subtitles!)
    st["meme_renderer"].draw(fr, MEMES)

    # 10. Big Centered Gmarket Sans Bold Korean Subtitles (70px, keyword highlights, kinetic pop-in)
    sub_txt, sub_a, sub_age = active_subtitle_ex(SUBS, t)
    if sub_txt:
        TY.voiceover_subtitle(
            c, sub_txt, alpha=sub_a, age=sub_age,
            W=W, y=1365.0, size=70, highlights=HIGHLIGHTS, max_chars_per_line=11,
        )

    # 11. Clean tail fade-out
    tail_fade = E.prog(t, DURATION - 0.35, DURATION, E.in_cubic)
    if tail_fade > 0.005:
        c.set_source_rgba(0.02, 0.04, 0.07, tail_fade)
        c.rectangle(0, 0, W, H)
        c.fill()
