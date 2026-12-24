"""Reference Short #1 (v2): 1933 Western Australia Secession Referendum (~48.8s Korean Map Short).

Showcases every v2 Atlas Shorts upgrade:
- 30–60s optimal story pacing (~48.8s, strictly <=60s, <=60MB)
- High-CTR 3-way aligned opening hook (Visual + Spoken + Huge Centered Gmarket Sans Bold 2-line Banner)
- Follows docs/STYLE_GUIDE.md Core Defaults (clean top canvas, transient year pop-ups, centered Gmarket Sans Bold, debate CTA card)
- Project style_overrides: vintage parchment era grading (1900/1933) + flag masking & spherical Texas true-size comparison
- Big centered Gmarket Sans Bold subtitles (70px) with Gold/Crimson keyword highlights & kinetic pop-in
- Articulated moving 2D characters (walking, marching crowd, cheering, protesting, angry, shocked) & animated props
- Dynamic camera work (whip-pan, punch-zoom, impact shake, living handheld breathe)
- Mid-video reaction meme cutaway (`MEMES` via engine/memes.py — hot-swappable with agent-memes Vlipsy clips)
- Automated 7-item YouTube Shorts policy & retention gate (`make.py check wa_secession_1933`).
"""
from __future__ import annotations

import math
import os

from engine import brand as BR
from engine import ease as E
from engine import infographics as IG
from engine import sprites as SP
from engine import transitions as TR
from engine import typography as TY
from engine.camera import CameraPath, View
from engine.canvas import rings_bbox, scale_about
from engine.geo import admin1, all_borders, country_admin1_shapes
from engine.timing import Words, active_subtitle_ex, find_vo

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
TILE_PROVIDER = "s2"  # EOxCloudless Sentinel-2 2016 (CC BY 4.0 commercial allowed)
MAX_LEVEL = 9
ATTRIBUTION = True

# Royalty-free YouTube Audio Library BGM (0% Content ID risk)
MUSIC = ("documentary", -18.5)

# 3-way aligned opening hook text (<=2 lines, 8-12 chars/line, checked by `make.py check`)
HOOK_LINES = ("호주 1/3이 독립했다?!", "종이 한 장에 무산")

# Word-anchored timings from vo/words.json
VO_OFFSET = 0.20
VW = Words(os.path.join(HERE, "vo", "words.json"), offset=VO_OFFSET)
VO = [(find_vo(HERE), VO_OFFSET)]
DURATION = min(58.5, round(VW.last_end + 1.35, 2))
SUBS = VW.build_subtitles(max_words=4, max_chars=13)

# Keyword accent highlights for big centered Gmarket Sans Bold subtitles
HIGHLIGHTS = {
    "3분의": BR.GOLD_RGBA,
    "1이": BR.GOLD_RGBA,
    "독립": BR.GOLD_RGBA,
    "종이": BR.CRIMSON_RGBA,
    "무산": BR.CRIMSON_RGBA,
    "3.6배": BR.GOLD_RGBA,
    "서호주": BR.GOLD_RGBA,
    "1900년": BR.GOLD_RGBA,
    "금광": BR.GOLD_RGBA,
    "관세": BR.CRIMSON_RGBA,
    "분노": BR.CRIMSON_RGBA,
    "폭발": BR.CRIMSON_RGBA,
    "진짜": BR.CRIMSON_RGBA,
    "문제": BR.CRIMSON_RGBA,
    "불공정": BR.CRIMSON_RGBA,
    "1933년": BR.GOLD_RGBA,
    "66.2%": BR.GOLD_RGBA,
    "3명": BR.GOLD_RGBA,
    "2명": BR.GOLD_RGBA,
    "찬성": BR.GOLD_RGBA,
    "단칼에": BR.CRIMSON_RGBA,
    "기각": BR.CRIMSON_RGBA,
    "반대": BR.CRIMSON_RGBA,
}


def w(phrase: str, n: int = 1) -> float:
    return VW.at(phrase, n)


# ---- Story Beat Cues (strictly anchored to spoken Korean words) ----
T_HOOK = w("호주")
T_PAPER = w("종이")
T_WA_FLY = w("주인공은") - 0.30
T_WA_FLAG = w("주인공은")
T_TEXAS = w("텍사스의")
T_MULT = w("3.6배")
T_WHY = w("왜")
T_VHS_BACK = w("1900년으로") - 0.35
T_VHS_BACK_END = T_VHS_BACK + 0.72
T_GOLD = w("금광으로")
T_EAST_FLY = w("동부") - 0.25
T_SYDNEY = w("시드니")
T_TARIFF = w("관세에")
T_MICRO = w("근데")
T_MONEY_FLOW = w("돈은")
T_MEME_AT = w("혜택은") - 0.10
T_MEME_DUR = 2.65
T_VHS_FWD = w("결국") - 0.35
T_VHS_FWD_END = T_VHS_FWD + 0.68
T_MARCH = w("분노한")
T_POLL = w("투표소로")
T_VOTE_CARD = w("66.2%") - 0.35
T_BALLOTS = w("3명")
T_LONDON = w("청원서는")
T_UK_ARC = w("영국")
T_GAVEL = w("단칼에") - 0.12
T_REJECT = w("기각됐죠")
T_CTA = w("여러분이라면") - 0.25

# ---- Mid-video Meme / Reaction Cutaway (agent-memes bridge) ----
# Swap `src` to any local/Vlipsy clip fetched via `python3 make.py meme fetch wa_secession_1933 vlipsy:<ID>`
# e.g. `src="assets/memes/vlipsy_xxx.mp4"` — audio & .meme.json credits are merged automatically!
MEMES = [
    dict(
        at=round(T_MEME_AT, 2),
        duration=T_MEME_DUR,
        src="comic:shocked",
        mode="pip",
        role="citizen",
        top_text="돈은 서쪽이 다 벌고",
        bottom_text="혜택은 동쪽만?!",
        bg="#182234",
        accent="#F5BE38",
        y=820,
    )
]
# Draw MEMES right before subtitles so bold Korean captions stay legible above everything
MANUAL_MEMES = True

# ---- Geography (offline Natural Earth polygons) ----
WA = admin1("Western Australia", "AUS", min_area=0.005)
TX = admin1("Texas", "USA", min_area=0.005)
AUS_STATES = country_admin1_shapes("AUS", min_area=0.005)

PERTH = (115.86, -31.95)
GOLDFIELDS = (121.47, -30.74)
POLL_PT = (118.40, -28.80)
BORDER_PT = (129.00, -29.20)
SYDNEY = (151.21, -33.87)
LONDON_EDGE = (94.0, -4.0)

TX_ON_WA_MERC = TX.moved_to(WA.centroid[0] - 0.6, WA.centroid[1] - 0.2)

# ---- Dynamic 2.5D Camera Path (whip-pans, zoom punches, impact shakes, living breathe!) ----
V_AUS_WIDE = View.at(134.2, -25.6, 56.0)
V_WA_HERO = View.at(122.2, -25.0, 33.5)
V_GOLD = View.at(119.5, -29.2, 23.0)
V_EAST_CONFLICT = View.at(134.5, -29.8, 46.5)
V_SYDNEY_TIGHT = View.at(142.0, -31.2, 34.0)
V_VOTE_MARCH = View.at(120.5, -26.8, 29.5)
V_VOTE_DATA = View.at(122.0, -24.5, 36.0)
V_PETITION = View.at(121.5, -23.5, 45.0)
V_CTA = View.at(133.5, -25.8, 54.0)

cam = CameraPath(V_AUS_WIDE)
cam.drift(0.0, T_WA_FLY, zoom=1.10, dx=-0.025)
cam.whip(T_WA_FLY, T_WA_FLY + 0.72, V_WA_HERO, arc_zoom=1.18)
cam.drift(T_WA_FLY + 0.72, T_VHS_BACK, zoom=1.08)
cam.move(T_VHS_BACK, T_VHS_BACK_END, V_GOLD, ease=E.in_out_cubic)
cam.drift(T_VHS_BACK_END, T_EAST_FLY, zoom=1.07, dx=0.025)
cam.whip(T_EAST_FLY, T_EAST_FLY + 0.85, V_EAST_CONFLICT, arc_zoom=1.16)
cam.drift(T_EAST_FLY + 0.85, T_MICRO - 0.15, zoom=1.06, dx=0.02)
cam.move(T_MICRO - 0.15, T_MICRO + 0.65, V_SYDNEY_TIGHT, ease=E.in_out_cubic)
cam.drift(T_MICRO + 0.65, T_VHS_FWD, zoom=1.04, dx=-0.03)
cam.move(T_VHS_FWD, T_VHS_FWD_END, V_VOTE_MARCH, ease=E.in_out_cubic)
cam.drift(T_VHS_FWD_END, T_VOTE_CARD - 0.15, zoom=1.08)
cam.move(T_VOTE_CARD - 0.15, T_VOTE_CARD + 0.55, V_VOTE_DATA, ease=E.in_out_cubic)
cam.drift(T_VOTE_CARD + 0.55, T_LONDON - 0.20, zoom=1.05)
cam.whip(T_LONDON - 0.20, T_LONDON + 0.75, V_PETITION, arc_zoom=1.15)
cam.drift(T_LONDON + 0.75, T_CTA, zoom=1.05)
cam.fly(T_CTA, T_CTA + 1.10, V_CTA, ease=E.in_out_cubic, rho=1.22)
cam.drift(T_CTA + 1.10, DURATION, zoom=1.06)

# Non-destructive kinetic camera punches, impact shakes & subtle handheld breathe
cam.punch(0.08, dur=0.52, zoom=1.12)
cam.shake(0.10, dur=0.28, px=12.0)
cam.shake(T_TEXAS + 0.42, dur=0.32, px=16.0)        # Texas landing impact
cam.punch(T_WHY, dur=0.45, zoom=1.09)               # "왜 호주를 떠나려 했을까요?"
cam.punch(T_MICRO, dur=0.48, zoom=1.11)             # Micro-hook punch!
cam.shake(T_MEME_AT, dur=0.24, px=10.0)             # Meme cutaway pop!
cam.punch(T_VOTE_CARD, dur=0.42, zoom=1.08)         # 66.2% reveal
cam.shake(T_REJECT - 0.05, dur=0.40, px=22.0)       # Gavel + 전면 기각 slam!
cam.punch(T_CTA + 0.40, dur=0.45, zoom=1.06)        # CTA card pop
cam.breathe(0.010)

# ---- Tactile Editorial SFX Cue List ----
SFX = [
    (0.05, "boom", dict(gain=0.62)),
    (T_PAPER, "paper_flip", dict(gain=0.44)),
    (T_WA_FLY, "whoosh", dict(dur=0.72, gain=0.42)),
    (T_WA_FLAG, "paper_flip", dict(gain=0.38)),
    (T_TEXAS, "swish", dict(dur=0.32, gain=0.32)),
    (T_TEXAS + 0.42, "thump", dict(gain=0.58)),
    (T_MULT, "ding", dict(gain=0.40)),
    (T_WHY, "pop", dict(gain=0.54)),
    (T_VHS_BACK, "vhs_ff", dict(dur=0.72, gain=0.46)),
    (T_GOLD, "pop", dict(gain=0.48)),
    (T_GOLD + 0.35, "click", dict(gain=0.44)),
    (T_EAST_FLY, "whoosh", dict(dur=0.85, gain=0.42)),
    (T_SYDNEY, "pop", dict(gain=0.48)),
    (T_TARIFF, "thump", dict(gain=0.54)),
    (T_MICRO - 0.35, "riser", dict(dur=0.60, gain=0.34)),
    (T_MICRO, "boom", dict(gain=0.50)),
    (T_MONEY_FLOW, "swish", dict(dur=0.40, gain=0.34)),
    (T_MEME_AT - 0.14, "record_scratch", dict(gain=0.48)),
    (T_MEME_AT, "pop", dict(gain=0.52)),
    (T_VHS_FWD, "vhs_ff", dict(dur=0.68, gain=0.46)),
    (T_MARCH, "pop", dict(gain=0.46)),
    (T_POLL, "paper_flip", dict(gain=0.44)),
    (T_VOTE_CARD, "ding", dict(gain=0.44)),
    (T_BALLOTS, "click", dict(gain=0.48)),
    (T_BALLOTS + 0.24, "click", dict(gain=0.48)),
    (T_LONDON, "whoosh", dict(dur=0.75, gain=0.38)),
    (T_UK_ARC, "swish", dict(dur=0.48, gain=0.34)),
    (T_GAVEL + 0.20, "gavel", dict(gain=0.64)),
    (T_REJECT - 0.04, "boom", dict(gain=0.60)),
    (T_CTA, "whoosh", dict(dur=0.95, gain=0.36)),
    (T_CTA + 0.45, "ding", dict(gain=0.42)),
]

BEAT_MARKS = [
    T_WA_FLY / DURATION,
    T_VHS_BACK / DURATION,
    T_MICRO / DURATION,
    T_VHS_FWD / DURATION,
    T_LONDON / DURATION,
    T_CTA / DURATION,
]


def _chapter_for(t: float) -> tuple[str, str]:
    """Returns (chapter_label, accent_hex) for the top brand pill."""
    if t < T_WA_FLY:
        return ("01 · 호주 분리독립 미스터리", BR.CRIMSON)
    if t < T_VHS_BACK:
        return ("02 · 텍사스 3.6배 거대 영토", BR.GOLD)
    if t < T_MICRO:
        return ("03 · 1900 황금 러시 vs 관세", BR.GOLD)
    if t < T_VHS_FWD:
        return ("04 · 불공정 게임의 실체", BR.CRIMSON)
    if t < T_LONDON:
        return ("05 · 1933 충격의 주민투표", BR.GOLD)
    if t < T_CTA:
        return ("06 · 영국 의회 전면 기각", BR.CRIMSON)
    return ("07 · 여러분의 선택은?", BR.EMERALD)


def setup() -> dict:
    from engine.memes import MemeRenderer

    return dict(
        global_borders=all_borders(),
        meme_renderer=MemeRenderer(HERE, fps=FPS),
    )


def camera(t: float) -> View:
    return cam(t)


def draw(fr, st: dict) -> None:
    t = fr.t
    c = fr.ctx

    # 1. Era color grading (Modern Satellite <-> 1900 Antique Parchment Atlas)
    vintage_in = E.prog(t, T_VHS_BACK + 0.15, T_VHS_BACK_END, E.smooth)
    vintage_out = E.prog(t, T_VHS_FWD + 0.15, T_VHS_FWD_END, E.smooth)
    vintage = vintage_in * (1.0 - vintage_out)

    fr.grade_era(vintage=vintage, darken=0.16 * (1.0 - vintage * 0.45), desat=0.06)
    fr.vignette(0.40 + 0.08 * vintage)

    # 2. Borders
    fr.draw_global_borders(st["global_borders"], alpha=0.18 * (1.0 - vintage * 0.5), color="#FFFFFF", width=1.2)
    if vintage > 0.05:
        fr.draw_shapes_borders(AUS_STATES, alpha=0.65 * vintage, color="#4A4235", width=2.2, dash=[8, 6])
    else:
        fr.draw_shapes_borders(AUS_STATES, alpha=0.24, color="#E8EEF5", width=1.4)

    # 3. Spotlight & Dimming on Western Australia
    spot_a = E.prog(t, 0.0, 0.35) * (1.0 - vintage * 0.80)
    spot_border = E.prog(t, 0.05, 0.85, E.in_out_cubic)
    wa_sr = fr.spotlight(
        WA,
        dim_alpha=0.46 * spot_a,
        dim_color=BR.OCEAN_DIM,
        glow_color="#FFE8A3",
        border_color="#FFFFFF",
        border_w=3.6,
        border_progress=spot_border,
        alpha=spot_a,
    )
    if not wa_sr:
        wa_sr = fr.screen_rings(fr.wrap_rings(WA.merc_rings))
    if vintage > 0.08 and wa_sr:
        fr.stroke(wa_sr, width=3.6, color="#9C382A", alpha=0.84 * vintage)

    # 4. HOOK (0~T_WA_FLY): Shocked jumping citizens + flying ballot/document on WA
    hook_env = E.envelope(t, 0.05, T_WA_FLY + 0.25, fade_in=0.12, fade_out=0.22)
    if hook_env > 0.01:
        wx, wy = fr.ll_to_screen(WA.centroid[0], WA.centroid[1] - 3.5)
        SP.radar_pulse(c, wx, wy, t=t, color=BR.CRIMSON, max_r=110.0, alpha=hook_env)
        p1 = E.prog(t, 0.12, 0.48)
        p2 = E.prog(t, 0.24, 0.60)
        SP.person(c, wx - 110, wy + 55, scale=1.35, role="voter", facing=1, alpha=hook_env,
                  t=t, phase=0.0, action="cheer", mood="happy", pop_p=p1, prop="sign", sign_text="독립!")
        SP.person(c, wx + 108, wy + 60, scale=1.35, role="citizen", facing=-1, alpha=hook_env,
                  t=t, phase=0.4, action="shock", mood="shocked", pop_p=p2)
        if t >= T_PAPER - 0.15:
            bp = E.prog(t, T_PAPER - 0.15, T_PAPER + 0.45, E.out_back)
            SP.ballot_paper(c, wx + 6, wy - 70 + math.sin(t * 9.0) * 6, scale=1.55 * bp,
                            angle_deg=-14 + math.sin(t * 7.0) * 8, checked=True, alpha=hook_env)

    # 5. OPEN LOOP: WA Flag Masking + Spherical True-Size Texas Slam (× 3.6배) + Giant '?!'
    flag_a = E.envelope(t, T_WA_FLAG - 0.05, T_VHS_BACK + 0.15, fade_in=0.18, fade_out=0.25)
    if flag_a > 0.01 and wa_sr:
        wipe = E.prog(t, T_WA_FLAG - 0.05, T_WA_FLAG + 0.65, E.in_out_cubic)
        fr.fill_flag(wa_sr, "au-wa", alpha=0.90 * flag_a, wipe=wipe, preserve_relief=0.12)
        fr.glow_stroke(wa_sr, width=3.8, color="#FFFFFF", glow_color=BR.GOLD, alpha=flag_a, glow=12.0)

    tx_a = E.envelope(t, T_TEXAS - 0.05, T_WHY + 0.35, fade_in=0.14, fade_out=0.28)
    if tx_a > 0.01:
        drop_p = E.prog(t, T_TEXAS - 0.05, T_TEXAS + 0.44, E.out_bounce)
        tx_raw = fr.screen_rings(fr.wrap_rings(TX_ON_WA_MERC))
        if tx_raw:
            x0, y0, x1, y1 = rings_bbox(tx_raw)
            tcx, tcy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
            lift_k = 1.0 + (1.0 - drop_p) * 0.24
            tx_sr = [scale_about(tcx, tcy, lift_k)(r) for r in tx_raw]
            fr.shadow(tx_sr, dx=12 + (1 - drop_p) * 18, dy=16 + (1 - drop_p) * 26, blur=22, alpha=0.52 * tx_a)
            fr.fill_flag(tx_sr, "us-tx", alpha=0.95 * tx_a, wipe=1.0, preserve_relief=0.05)
            fr.stroke(tx_sr, width=3.8, color="#F7F3E9", alpha=tx_a)
            TY.paint_text(
                c, "텍사스", tcx, y1 + 38, alpha=tx_a,
                family="gmarket_bold", size=44, fill=(255, 255, 255, 255),
                stroke_width=6, stroke_fill=(14, 18, 26, 240), shadow_blur=6,
            )
            mult_p = E.prog(t, T_MULT - 0.05, T_MULT + 0.32, E.out_back)
            IG.multiplier_badge(c, min(W - 195, x1 + 60), tcy - 28, text="× 3.6배", scale=mult_p, alpha=tx_a)

    why_a = E.envelope(t, T_WHY - 0.05, T_VHS_BACK + 0.12, fade_in=0.10, fade_out=0.18)
    if why_a > 0.01:
        q_sc = E.prog(t, T_WHY - 0.05, T_WHY + 0.28, E.out_back)
        wx, wy = fr.ll_to_screen(WA.centroid[0], WA.centroid[1] - 0.5)
        SP.hook_question(c, wx, wy, scale=q_sc, symbol="?!", alpha=why_a, t=t)

    # 6. BEAT 1 (1900 Antique Era): Gold Mine + Cheering Miners + Steamship + Sydney Factory + Protesters
    era1900_a = E.envelope(t, T_VHS_BACK_END - 0.12, T_VHS_FWD + 0.12, fade_in=0.20, fade_out=0.22)
    gold_env = era1900_a * (1.0 - E.prog(t, T_EAST_FLY, T_EAST_FLY + 0.50, E.smooth))
    if era1900_a > 0.01:
        # Goldfields Mine + Miners + Money Stack (fades cleanly when east conflict enters)
        gold_p = E.prog(t, T_GOLD - 0.10, T_GOLD + 0.36)
        if gold_p > 0.01 and gold_env > 0.01:
            gx, gy = fr.ll_to_screen(*GOLDFIELDS)
            SP.mine_tower(c, gx, gy, scale=1.35, t=t, alpha=gold_env, pop_p=gold_p)
            m1_p = E.prog(t, T_GOLD + 0.08, T_GOLD + 0.42)
            m2_p = E.prog(t, T_GOLD + 0.18, T_GOLD + 0.52)
            SP.person(c, gx - 98, gy + 32, scale=1.18, role="miner", facing=1, alpha=gold_env,
                      t=t, phase=0.0, action="cheer", mood="happy", pop_p=m1_p, prop="pickaxe")
            SP.person(c, gx + 96, gy + 34, scale=1.12, role="miner", facing=-1, alpha=gold_env,
                      t=t, phase=0.5, action="walk", mood="happy", pop_p=m2_p, prop="gold")

        wealth_p = E.prog(t, T_GOLD + 0.45, T_GOLD + 1.15, E.linear)
        if wealth_p > 0.01 and gold_env > 0.01:
            px, py = fr.ll_to_screen(*PERTH)
            SP.money_stack(c, px + 76, py - 95, scale=1.30, count=5, progress=wealth_p, alpha=gold_env, t=t)

        # Coastal Steamship pitching & sailing up the WA coast
        ship_a = E.envelope(t, T_VHS_BACK_END, T_MICRO + 0.30, fade_in=0.25, fade_out=0.30)
        if ship_a > 0.01:
            sp_frac = E.prog(t, T_VHS_BACK_END, T_MICRO + 0.30, E.linear)
            slon = 112.8 + 0.9 * math.sin(sp_frac * 2.8)
            slat = -34.6 + sp_frac * 7.2
            sx, sy = fr.ll_to_screen(slon, slat)
            SP.steamship(c, sx, sy, scale=1.15, t=t, facing=1, alpha=ship_a)

        # Sydney Chugging Factory + Warning Border Barrier + Angry Protesters
        if t >= T_EAST_FLY + 0.25:
            fac_p = E.prog(t, T_SYDNEY - 0.15, T_SYDNEY + 0.30)
            fx_s, fy_s = fr.ll_to_screen(SYDNEY[0] - 2.6, SYDNEY[1] - 0.5)
            SP.factory(c, fx_s, fy_s, scale=1.28, t=t, alpha=era1900_a, pop_p=fac_p)

            bar_p = E.prog(t, T_TARIFF - 0.15, T_TARIFF + 0.28, E.out_back)
            bx, by = fr.ll_to_screen(*BORDER_PT)
            SP.border_barrier(c, bx, by, scale=1.24 * bar_p, open_p=0.0, alpha=era1900_a, t=t, alarm=True)

            # Angry protesting WA citizens shaking signs at the border!
            ang_p = E.prog(t, T_TARIFF + 0.05, T_TARIFF + 0.40)
            if ang_p > 0.01:
                SP.person(c, bx - 115, by + 58, scale=1.18, role="citizen", facing=1, alpha=era1900_a,
                          t=t, phase=0.1, action="angry", mood="angry", pop_p=ang_p, prop="sign", sign_text="관세!")
                SP.person(c, bx - 200, by + 44, scale=1.14, role="voter", facing=1, alpha=era1900_a,
                          t=t, phase=0.7, action="protest", mood="angry", pop_p=ang_p, prop="sign", sign_text="반대!")

        # Micro-hook: Animated money-drain arc siphoning wealth from Perth -> Sydney!
        if t >= T_MONEY_FLOW - 0.15:
            flow_p = E.prog(t, T_MONEY_FLOW - 0.15, T_MONEY_FLOW + 1.05, E.in_out_cubic)
            fr.arc(PERTH, (SYDNEY[0] - 2.6, SYDNEY[1] - 0.5), progress=flow_p,
                   color=BR.GOLD, width=7.5, alpha=era1900_a, bend=-0.22, dash=[16, 10], arrow=True, head=26.0)
            if flow_p > 0.45:
                fx_s, fy_s = fr.ll_to_screen(SYDNEY[0] - 5.5, SYDNEY[1] - 6.0)
                SP.money_stack(c, fx_s, fy_s, scale=1.35, count=6, progress=E.prog(flow_p, 0.45, 1.0), alpha=era1900_a, t=t)

    # 7. BEAT 2 (1933 Referendum): Marching Voter Crowd -> Polling Place + Count-up Infographic Card
    vote_scene_a = E.envelope(t, T_VHS_FWD_END - 0.10, T_LONDON - 0.05, fade_in=0.18, fade_out=0.22)
    if vote_scene_a > 0.01:
        # Cleanly fade marching crowd & polling place out completely as data card takes stage
        march_fade = vote_scene_a * (1.0 - E.prog(t, T_VOTE_CARD - 0.15, T_VOTE_CARD + 0.22, E.smooth))
        if march_fade > 0.01:
            px, py = fr.ll_to_screen(*POLL_PT)
            poll_pop = E.prog(t, T_MARCH - 0.10, T_MARCH + 0.35)
            SP.polling_place(c, px + 36, py - 10, scale=1.32, label="1933 투표소", alpha=march_fade, t=t, pop_p=poll_pop)

            march_p = E.prog(t, T_MARCH - 0.15, T_VOTE_CARD + 0.10, E.linear)
            SP.marching_crowd(
                fr, (115.0, -32.2), (118.0, -29.2), progress=march_p,
                count=4, role="voter", scale=1.10, alpha=march_fade, prop="ballot",
            )
            for b_i, dt in enumerate((0.0, 0.18, 0.36, 0.54)):
                bp = E.prog(t, T_POLL + dt, T_POLL + dt + 0.65, E.out_cubic)
                if 0.01 < bp < 0.98:
                    bx0, by0 = px - 135 + b_i * 22, py + 35
                    bx1, by1 = px + 36, py - 68
                    cur_x = bx0 + (bx1 - bx0) * bp
                    cur_y = by0 + (by1 - by0) * bp - math.sin(math.pi * bp) * 95.0
                    SP.ballot_paper(c, cur_x, cur_y, scale=1.08, angle_deg=-26 + bp * 52,
                                    checked=True, alpha=march_fade * (1.0 - bp * 0.35))

        # Odometer Count-Up Cream Card + 3-Ballot Diagram + Gold People Pictogram Grid
        card_a = E.envelope(t, T_VOTE_CARD - 0.05, T_LONDON - 0.05, fade_in=0.14, fade_out=0.20)
        if card_a > 0.01:
            card_sc = E.prog(t, T_VOTE_CARD - 0.05, T_VOTE_CARD + 0.30, E.out_back)
            cnt_p = E.prog(t, T_VOTE_CARD, T_VOTE_CARD + 0.95)
            chk_p = E.prog(t, T_VOTE_CARD + 0.10, T_VOTE_CARD + 0.55, E.out_cubic)
            pct_str = IG.animated_counter(66.2, cnt_p, prefix="찬성 ", suffix="%", decimals=1)
            ppl_str = IG.animated_counter(438000, cnt_p, prefix="유권자 ", suffix="명 · 3명 중 2명")
            IG.cream_card(
                c, W * 0.5, 555,
                headline=pct_str,
                subline=ppl_str,
                kicker="1933 주민투표",
                width=710, height=180,
                show_checkbox=True, check_progress=chk_p,
                scale=card_sc, alpha=card_a, headline_size=64,
            )
            ballot_p = E.prog(t, T_BALLOTS - 0.20, T_BALLOTS + 0.72, E.linear)
            IG.ballot_ratio_diagram(c, W * 0.5, 765, total=3, checked=2, progress=ballot_p, alpha=card_a)

            ppl_p = E.prog(t, T_BALLOTS + 0.15, T_BALLOTS + 1.05, E.out_cubic)
            IG.people_pictogram_grid(c, W * 0.5, 960, cols=10, rows=2, ratio=0.66, progress=ppl_p, alpha=card_a)

    # 8. Clean Bold Gmarket Sans Map Place Labels (drawn BEFORE Payoff/CTA cards so cards sit cleanly on top)
    if t < T_VHS_BACK:
        la = E.envelope(t, 0.35, T_WHY + 0.3, fade_in=0.3, fade_out=0.25)
        TY.map_label(fr, "서호주", WA.centroid[0] - 0.5, WA.centroid[1] + 11.4, alpha=la, size=48)
        if t < T_WA_FLY:
            TY.map_label(fr, "호주", 141.5, -25.2, alpha=la * 0.85, size=40, italic=True)

    if era1900_a > 0.05:
        TY.map_label(fr, "퍼스", PERTH[0], PERTH[1], alpha=era1900_a, size=38, dy=46, dot=True, pulse=True)
        if gold_env > 0.05:
            TY.map_label(fr, "금광 지대", GOLDFIELDS[0], GOLDFIELDS[1], alpha=gold_env, size=34, dy=56, italic=True)
        if t > T_EAST_FLY + 0.45:
            TY.map_label(fr, "시드니", SYDNEY[0] - 2.6, SYDNEY[1], alpha=era1900_a, size=38, dy=48, dot=True, pulse=True)

    # 9. PAYOFF: Petition Arc to London + Gavel Slam + '전면 기각' Stamp + Shocked Citizens
    pet_a = E.envelope(t, T_LONDON - 0.05, T_CTA + 0.15, fade_in=0.16, fade_out=0.22)
    if pet_a > 0.01:
        arc_p = E.prog(t, T_LONDON, T_LONDON + 1.05, E.in_out_cubic)
        fr.arc(WA.centroid, LONDON_EDGE, progress=arc_p, color="#F7F3E9", width=6.5,
               alpha=pet_a, bend=0.16, dash=[16, 10], arrow=True, head=24.0)
        if arc_p > 0.30:
            lx, ly = fr.ll_to_screen(100.0, -7.0)
            TY.paint_text(
                c, "↖ 영국 의회 (런던)", max(255, lx), max(385, ly - 24),
                alpha=pet_a * E.prog(arc_p, 0.30, 0.70),
                family="gmarket_bold", size=38, fill=(255, 248, 232, 255),
                stroke_width=5, stroke_fill=(14, 18, 26, 235),
            )
        card_sc = E.prog(t, T_LONDON + 0.15, T_LONDON + 0.48, E.out_back)
        IG.cream_card(
            c, W * 0.5, 650,
            headline="서호주 독립 청원서",
            subline="영국 의회 심사 · 1935",
            kicker="런던 직송",
            width=640, height=168,
            show_checkbox=False, scale=card_sc, alpha=pet_a, headline_size=52,
        )
        if t >= T_GAVEL:
            gp = E.prog(t, T_GAVEL, T_GAVEL + 0.48, E.linear)
            SP.gavel_slam(c, W * 0.5 + 170, 520, progress=gp, scale=1.22, alpha=pet_a)
        stamp_p = E.prog(t, T_REJECT - 0.12, T_REJECT + 0.24, E.linear)
        if stamp_p > 0.01:
            IG.editorial_stamp(c, W * 0.5 + 120, 775, text="전면 기각", progress=stamp_p,
                               color=BR.CRIMSON, angle_deg=-10.0, alpha=pet_a)
            sh_p = E.prog(t, T_REJECT, T_REJECT + 0.32)
            SP.person(c, W * 0.5 - 190, 1020, scale=1.35, role="voter", facing=1, alpha=pet_a,
                      t=t, phase=0.0, action="shock", mood="shocked", pop_p=sh_p, prop="none")
            SP.person(c, W * 0.5 + 190, 1020, scale=1.35, role="citizen", facing=-1, alpha=pet_a,
                      t=t, phase=0.35, action="angry", mood="angry", pop_p=sh_p, prop="none")

    # 10. OPINION CTA (Ending 5s): Debate Question Card + Pro/Con Animated Characters (zero label clutter)
    cta_a = E.envelope(t, T_CTA + 0.15, DURATION - 0.10, fade_in=0.22, fade_out=0.25)
    if cta_a > 0.01:
        cta_sc = E.prog(t, T_CTA + 0.15, T_CTA + 0.52, E.out_back)
        BR.cta_question_card(
            c,
            question="지금 서호주 독립,\n찬성 vs 반대?",
            option_a="찬성한다",
            option_b="반대한다",
            kicker="댓글로 투표하세요!",
            W=W, y=1040.0, scale=cta_sc, alpha=cta_a, t=t,
        )
        SP.person(c, 225, 865, scale=1.28, role="voter", facing=1, alpha=cta_a,
                  t=t, phase=0.0, action="cheer", mood="happy", pop_p=cta_sc, prop="sign", sign_text="찬성!")
        SP.person(c, 855, 865, scale=1.28, role="official", facing=-1, alpha=cta_a,
                  t=t, phase=0.4, action="protest", mood="determined", pop_p=cta_sc, prop="sign", sign_text="반대!")

    # 11. Transient Era Year Header (briefly pops in for ~1.8s only when an era changes — zero persistent clutter!)
    y1933_a = E.envelope(t, 0.0, 2.0, fade_in=0.14, fade_out=0.30)
    if y1933_a > 0.01:
        TY.year_header(c, "1933", alpha=y1933_a, W=W, y=220.0, scale=E.prog(t, 0.0, 0.28, E.out_back))
    y1900_a = E.envelope(t, T_VHS_BACK + 0.30, T_VHS_BACK_END + 1.85, fade_in=0.18, fade_out=0.35)
    if y1900_a > 0.01:
        TY.year_header(c, "1900", alpha=y1900_a, W=W, y=220.0, scale=E.prog(t, T_VHS_BACK + 0.30, T_VHS_BACK + 0.65, E.out_back))
    y1933_b = E.envelope(t, T_VHS_FWD + 0.25, T_VHS_FWD_END + 1.85, fade_in=0.18, fade_out=0.35)
    if y1933_b > 0.01:
        TY.year_header(c, "1933", alpha=y1933_b, W=W, y=220.0, scale=E.prog(t, T_VHS_FWD + 0.25, T_VHS_FWD + 0.60, E.out_back))

    # 12. 0~2.6s 3-Way Aligned Huge Centered Opening Hook Banner (clean spacious top stage)
    hook_banner_a = E.envelope(t, 0.0, T_PAPER - 0.05, fade_in=0.10, fade_out=0.22)
    if hook_banner_a > 0.01:
        hb_sc = E.prog(t, 0.0, 0.28, E.out_back)
        BR.hook_banner(
            c, HOOK_LINES[0], HOOK_LINES[1],
            kicker="역사 충격 실화",
            W=W, y=455.0, scale=hb_sc, alpha=hook_banner_a,
            accent=BR.GOLD, kicker_bg=BR.CRIMSON, t=t,
        )

    # 13. VHS Analog Scanline Transitions (<< 1900 rewind & >> 1933 fast-forward)
    if T_VHS_BACK <= t <= T_VHS_BACK_END:
        vp = (t - T_VHS_BACK) / max(0.01, T_VHS_BACK_END - T_VHS_BACK)
        TR.vhs_fast_forward(fr, progress=vp, direction="rewind", intensity=1.0)
    if T_VHS_FWD <= t <= T_VHS_FWD_END:
        vp = (t - T_VHS_FWD) / max(0.01, T_VHS_FWD_END - T_VHS_FWD)
        TR.vhs_fast_forward(fr, progress=vp, direction="forward", intensity=1.0)

    # 14. Mid-video Meme / Reaction Cutaway (rendered via engine/memes.py above map, below subtitles!)
    st["meme_renderer"].draw(fr, MEMES)

    # 15. Big Centered Gmarket Sans Bold Korean Subtitles (70px, keyword highlights, kinetic pop-in!)
    sub_txt, sub_a, sub_age = active_subtitle_ex(SUBS, t)
    if sub_txt:
        TY.voiceover_subtitle(
            c, sub_txt, alpha=sub_a, age=sub_age,
            W=W, y=1365.0, size=70, highlights=HIGHLIGHTS, max_chars_per_line=11,
        )

    # 16. Brief clean fade at tail
    tail_fade = E.prog(t, DURATION - 0.45, DURATION, E.in_cubic)
    if tail_fade > 0.005:
        c.set_source_rgba(0.02, 0.04, 0.07, tail_fade)
        c.rectangle(0, 0, W, H)
        c.fill()
