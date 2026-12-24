"""Reference Short #1: 1933 Western Australia Secession Referendum (Korean Editorial Documentary).

Demonstrates every element of docs/STYLE_GUIDE.md:
- Real Sentinel-2 satellite imagery + antique parchment 1900 era transition
- Spotlight & outside dimming on Western Australia
- Flag polygon masking (WA) + spherical true-size Texas comparison (x 3.6)
- Minimal cream-white infographic card ([X] 3명 중 2명) + 3-ballot diagram + people pictogram grid
- VHS horizontal scanline rewind (<<) transition
- 2D cartoon sprites on map coordinates (miners, gold mine tower, money stack, steamship,
  smoking factory, striped border barrier, polling place, voters, flying ballots)
- Classic serif year headers (1933 / 1900), clean boxless Korean voiceover subtitles,
  tactile procedural SFX, and YouTube Audio Library documentary BGM.
"""
from __future__ import annotations

import math
import os

from engine import ease as E
from engine import infographics as IG
from engine import sprites as SP
from engine import transitions as TR
from engine import typography as TY
from engine.camera import CameraPath, View
from engine.canvas import rings_bbox, scale_about
from engine.geo import admin1, all_borders, country, country_admin1_shapes
from engine.timing import Words, active_subtitle, find_vo

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
TILE_PROVIDER = "s2"  # EOxCloudless Sentinel-2 2016 (CC BY 4.0 commercial allowed)
MAX_LEVEL = 9
ATTRIBUTION = True

# Restrained editorial documentary BGM from YouTube Audio Library (assets/music/CATALOG.json)
MUSIC = ("contemplative", -18.0)

# Word-anchored timings from vo/words.json
VO_OFFSET = 0.25
VW = Words(os.path.join(HERE, "vo", "words.json"), offset=VO_OFFSET)
VO = [(find_vo(HERE), VO_OFFSET)]
DURATION = min(29.2, round(VW.last_end + 1.25, 2))
SUBS = VW.build_subtitles(max_words=4, max_chars=17)


def w(phrase: str, n: int = 1) -> float:
    return VW.at(phrase, n)


# ---- Key Story Beat Cues (strictly anchored to spoken Korean words) ----
T_HOOK_1933 = w("1933년")
T_SPOTLIGHT = w("호주의")
T_QMARK = w("독립을")
T_FLY_WA = w("주인공은") - 0.28
T_WA_FLAG = w("주인공은")
T_TEXAS = w("텍사스의")
T_MULT = w("3.6배")
T_VOTE_MOVE = w("주민투표에서") - 0.28
T_VOTE_CARD = w("주민투표에서")
T_BALLOTS = w("3명")
T_PEOPLE = w("2명이")
T_VHS_START = w("1900년으로") - 0.30
T_VHS_END = T_VHS_START + 0.72
T_GOLD = w("금광으로")
T_WEALTH = w("부유했던")
T_FLY_EAST = w("동부") - 0.22
T_SYDNEY = w("시드니와")
T_DESERT = w("사막으로")
T_TARIFF = w("관세")
T_VOTERS = w("주민들은")
T_POLL = w("투표소로")
T_LONDON = w("영국")
T_REJECT = w("기각됐죠")
T_FINALE = w("그래서") - 0.20

# ---- Geography (offline Natural Earth polygons) ----
WA = admin1("Western Australia", "AUS", min_area=0.005)
TX = admin1("Texas", "USA", min_area=0.005)
AUS_STATES = country_admin1_shapes("AUS", min_area=0.005)

PERTH = (115.86, -31.95)
GOLDFIELDS = (121.47, -30.74)
BORDER_PT = (129.00, -29.20)
SYDNEY = (151.21, -33.87)
LONDON_DIR = (78.0, 12.0)  # NW direction off-frame toward London / UK

# Precompute Texas spherically moved onto WA centroid (true Earth size!)
TX_ON_WA_MERC = TX.moved_to(WA.centroid[0] - 0.8, WA.centroid[1] - 0.4)

# ---- 2.5D Continuous Camera Path (NEVER static; subtle drift on every hold) ----
V_AUS_WIDE = View.at(134.2, -25.8, 56.0)
V_WA_HERO = View.at(122.4, -25.2, 33.5)
V_WA_VOTE = View.at(121.5, -24.0, 35.0)
V_GOLD = View.at(120.5, -29.5, 22.0)
V_CONTINENT_1900 = View.at(134.0, -29.5, 45.5)
V_POLL_CONFLICT = View.at(133.5, -29.0, 46.5)
V_PETITION = View.at(122.5, -24.5, 44.0)
V_OUTRO = View.at(133.5, -25.8, 54.0)

cam = CameraPath(V_AUS_WIDE)
cam.drift(0.0, T_FLY_WA, zoom=1.08, dx=-0.02)
cam.fly(T_FLY_WA, T_FLY_WA + 1.05, V_WA_HERO, ease=E.in_out_cubic)
cam.drift(T_FLY_WA + 1.05, T_VOTE_MOVE, zoom=1.05)
cam.move(T_VOTE_MOVE, T_VOTE_MOVE + 0.85, V_WA_VOTE, ease=E.in_out_cubic)
cam.drift(T_VOTE_MOVE + 0.85, T_VHS_START, zoom=1.04)
cam.move(T_VHS_START, T_VHS_END, V_GOLD, ease=E.in_out_cubic)
cam.drift(T_VHS_END, T_FLY_EAST, zoom=1.05, dx=0.03)
cam.fly(T_FLY_EAST, T_FLY_EAST + 1.15, V_CONTINENT_1900, ease=E.in_out_cubic, rho=1.22)
cam.drift(T_FLY_EAST + 1.15, T_TARIFF - 0.15, zoom=1.03)
cam.move(T_TARIFF - 0.15, T_TARIFF + 0.70, V_POLL_CONFLICT, ease=E.in_out_sine)
cam.drift(T_TARIFF + 0.70, T_LONDON - 0.25, zoom=1.04, dx=-0.03)
cam.move(T_LONDON - 0.25, T_LONDON + 0.80, V_PETITION, ease=E.in_out_cubic)
cam.drift(T_LONDON + 0.80, T_FINALE, zoom=1.03)
cam.fly(T_FINALE, T_FINALE + 1.30, V_OUTRO, ease=E.in_out_cubic, rho=1.2)
cam.drift(T_FINALE + 1.30, DURATION, zoom=1.05)

# ---- Tactile Editorial SFX Cue List (ms-accurate to visual events) ----
SFX = [
    (T_SPOTLIGHT, "shimmer", dict(gain=0.22, dur=0.75)),
    (T_QMARK, "pop", dict(gain=0.52)),
    (T_FLY_WA, "whoosh", dict(dur=1.05, gain=0.40)),
    (T_WA_FLAG, "paper_flip", dict(gain=0.38)),
    (T_TEXAS, "swish", dict(dur=0.32, gain=0.30)),
    (T_MULT, "thump", dict(gain=0.50)),
    (T_MULT + 0.08, "pop", dict(gain=0.45)),
    (T_VOTE_CARD, "paper_flip", dict(gain=0.42)),
    (T_BALLOTS, "click", dict(gain=0.46)),
    (T_BALLOTS + 0.24, "click", dict(gain=0.46)),
    (T_PEOPLE, "pop", dict(gain=0.42)),
    (T_VHS_START, "vhs_ff", dict(dur=0.72, gain=0.46)),
    (T_GOLD, "pop", dict(gain=0.48)),
    (T_WEALTH, "click", dict(gain=0.44)),
    (T_FLY_EAST, "whoosh", dict(dur=1.15, gain=0.40)),
    (T_DESERT, "thump", dict(gain=0.48)),
    (T_TARIFF, "pop", dict(gain=0.46)),
    (T_VOTERS, "pop", dict(gain=0.42)),
    (T_POLL, "paper_flip", dict(gain=0.42)),
    (T_LONDON, "swish", dict(dur=0.45, gain=0.35)),
    (T_REJECT, "thump", dict(gain=0.62)),
    (T_FINALE, "whoosh", dict(dur=1.20, gain=0.34)),
]


def setup() -> dict:
    return dict(global_borders=all_borders())


def camera(t: float) -> View:
    return cam(t)


def draw(fr, st: dict) -> None:
    t = fr.t
    c = fr.ctx

    # 1. Era color grading (Satellite 1933 <-> Antique Parchment 1900)
    vintage_in = E.prog(t, T_VHS_START + 0.15, T_VHS_END, E.smooth)
    vintage_out = E.prog(t, T_LONDON - 0.35, T_LONDON + 0.25, E.smooth)
    vintage = vintage_in * (1.0 - vintage_out)

    fr.grade_era(vintage=vintage, darken=0.14 * (1.0 - vintage * 0.5), desat=0.06)
    fr.vignette(0.36 + 0.08 * vintage)

    # 2. Context borders (subtle white on satellite; crisp thin dashed/solid sepia on 1900 antique map)
    fr.draw_global_borders(st["global_borders"], alpha=0.18 * (1.0 - vintage * 0.5), color="#FFFFFF", width=1.2)
    if vintage > 0.05:
        fr.draw_shapes_borders(AUS_STATES, alpha=0.62 * vintage, color="#4A4235", width=2.0, dash=[8, 6])
    else:
        fr.draw_shapes_borders(AUS_STATES, alpha=0.22, color="#E8EEF5", width=1.3)

    # 3. Spotlight & Dimming on Western Australia (vivid terrain inside, soft slate dim outside)
    spot_a = E.prog(t, T_SPOTLIGHT - 0.1, T_SPOTLIGHT + 0.45) * (1.0 - vintage * 0.82)
    spot_border = E.prog(t, T_SPOTLIGHT - 0.05, T_SPOTLIGHT + 0.85, E.in_out_cubic)
    wa_sr = fr.spotlight(
        WA,
        dim_alpha=0.44 * spot_a,
        dim_color="#0A1424",
        glow_color="#FAF3DE",
        border_color="#FFFFFF",
        border_w=3.2,
        border_progress=spot_border,
        alpha=spot_a,
    )
    if not wa_sr:
        wa_sr = fr.screen_rings(fr.wrap_rings(WA.merc_rings))

    # Subtle WA highlight outline in 1900 antique mode too
    if vintage > 0.08 and wa_sr:
        fr.stroke(wa_sr, width=3.2, color="#8C3B2B", alpha=0.80 * vintage)

    # 4. Beat 2: WA Flag Polygon Masking + Spherical True-Size Texas Overlay (x 3.6)
    flag_a = E.envelope(t, T_WA_FLAG, T_VOTE_MOVE + 0.45, fade_in=0.22, fade_out=0.40)
    if flag_a > 0.01 and wa_sr:
        wipe = E.prog(t, T_WA_FLAG, T_WA_FLAG + 0.72, E.in_out_cubic)
        fr.fill_flag(wa_sr, "au-wa", alpha=0.90 * flag_a, wipe=wipe, preserve_relief=0.14)
        fr.glow_stroke(wa_sr, width=3.2, color="#FFFFFF", alpha=flag_a, glow=10.0)

    tx_a = E.envelope(t, T_TEXAS, T_VOTE_MOVE + 0.40, fade_in=0.18, fade_out=0.35)
    if tx_a > 0.01:
        drop_p = E.prog(t, T_TEXAS, T_TEXAS + 0.55, E.out_cubic)
        tx_raw = fr.screen_rings(fr.wrap_rings(TX_ON_WA_MERC))
        if tx_raw:
            x0, y0, x1, y1 = rings_bbox(tx_raw)
            tcx, tcy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
            lift_k = 1.0 + (1.0 - drop_p) * 0.16
            tx_sr = [scale_about(tcx, tcy, lift_k)(r) for r in tx_raw]
            fr.shadow(tx_sr, dx=10 + (1 - drop_p) * 14, dy=14 + (1 - drop_p) * 20, blur=20, alpha=0.48 * tx_a)
            fr.fill_flag(tx_sr, "us-tx", alpha=0.94 * tx_a, wipe=1.0, preserve_relief=0.06)
            fr.stroke(tx_sr, width=3.0, color="#F6F3EB", alpha=tx_a)
            # Clean Texas label & x 3.6 scale badge
            TY.paint_text(
                c, "텍사스", tcx, y1 + 32, alpha=tx_a,
                family="sans_bold", size=34, fill=(255, 255, 255, 255),
                stroke_width=3, stroke_fill=(14, 18, 26, 225), shadow_blur=5,
            )
            mult_p = E.prog(t, T_MULT, T_MULT + 0.32, E.out_back)
            IG.multiplier_badge(c, min(W - 185, x1 + 82), tcy - 18, text="× 3.6", scale=mult_p, alpha=tx_a)

    # 5. Beat 1: Opening Hook big white '?'
    q_a = E.envelope(t, T_QMARK, T_FLY_WA + 0.15, fade_in=0.12, fade_out=0.22)
    if q_a > 0.01:
        q_sc = E.prog(t, T_QMARK, T_QMARK + 0.34, E.out_back)
        wx, wy = fr.ll_to_screen(WA.centroid[0], WA.centroid[1])
        SP.hook_question(c, wx, wy - 10, scale=q_sc, symbol="?", alpha=q_a)

    # 6. Beat 3: Minimal Cream-White Infographic Card + 3-Ballot Diagram + People Silhouette Grid
    vote_a = E.envelope(t, T_VOTE_CARD, T_VHS_START + 0.12, fade_in=0.16, fade_out=0.20)
    if vote_a > 0.01:
        card_sc = E.prog(t, T_VOTE_CARD, T_VOTE_CARD + 0.34, E.out_back)
        chk_p = E.prog(t, T_BALLOTS - 0.15, T_BALLOTS + 0.35, E.out_cubic)
        IG.cream_card(
            c, W * 0.5, 575,
            headline="3명 중 2명",
            subline="유권자 438,000명 · 탈퇴 찬성 68%",
            width=630, height=162,
            show_checkbox=True, check_progress=chk_p,
            scale=card_sc, alpha=vote_a,
        )
        ballot_p = E.prog(t, T_BALLOTS - 0.1, T_BALLOTS + 0.75, E.linear)
        IG.ballot_ratio_diagram(c, W * 0.5, 755, total=3, checked=2, progress=ballot_p, alpha=vote_a)

        ppl_p = E.prog(t, T_PEOPLE - 0.1, T_PEOPLE + 0.70, E.out_cubic)
        IG.people_pictogram_grid(c, W * 0.5, 925, cols=10, rows=2, ratio=0.66, progress=ppl_p, alpha=vote_a)

    # 7. Beat 5 (1900 Vintage Era): Goldfields, Miners, Banknotes, Steamship, Desert Barrier
    era1900_a = E.envelope(t, T_VHS_END - 0.10, T_LONDON - 0.10, fade_in=0.22, fade_out=0.30)
    if era1900_a > 0.01:
        # Goldfields Mine Tower + Miners + Money Stack (cleanly fades out when Polling Place enters)
        gold_env = era1900_a * (1.0 - E.prog(t, T_VOTERS - 0.45, T_VOTERS - 0.05, E.smooth))
        gold_p = E.prog(t, T_GOLD, T_GOLD + 0.36, E.out_back)
        if gold_p > 0.01 and gold_env > 0.01:
            gx, gy = fr.ll_to_screen(*GOLDFIELDS)
            SP.mine_tower(c, gx, gy, scale=1.22 * gold_p, t=t, alpha=gold_env)
            m1_p = E.prog(t, T_GOLD + 0.14, T_GOLD + 0.44, E.out_back)
            m2_p = E.prog(t, T_GOLD + 0.24, T_GOLD + 0.54, E.out_back)
            SP.person(c, gx - 88, gy + 24, scale=1.05 * m1_p, role="miner", facing=1, alpha=gold_env)
            SP.person(c, gx + 86, gy + 28, scale=0.98 * m2_p, role="miner", facing=-1, alpha=gold_env)

        # Rising money stack near Perth/Goldfields
        wealth_p = E.prog(t, T_WEALTH, T_WEALTH + 0.65, E.out_cubic)
        if wealth_p > 0.01 and gold_env > 0.01:
            px, py = fr.ll_to_screen(*PERTH)
            SP.money_stack(c, px + 74, py - 92, scale=1.18, count=5, progress=wealth_p, alpha=gold_env)

        # Coastal steamship sailing south-to-north along WA coast
        ship_a = E.envelope(t, T_VHS_END, T_TARIFF + 0.25, fade_in=0.3, fade_out=0.35)
        if ship_a > 0.01:
            sp_frac = E.prog(t, T_VHS_END, T_TARIFF + 0.25, E.linear)
            slon = 113.2 + 0.8 * math.sin(sp_frac * 2.5)
            slat = -34.2 + sp_frac * 6.5
            sx, sy = fr.ll_to_screen(slon, slat)
            SP.steamship(c, sx, sy, scale=1.05, t=t, facing=1, alpha=ship_a)

        # Striped Border Barrier on WA-SA frontier when desert/isolation mentioned
        bar_a = E.envelope(t, T_DESERT - 0.1, T_LONDON - 0.15, fade_in=0.18, fade_out=0.25)
        if bar_a > 0.01:
            bar_sc = E.prog(t, T_DESERT - 0.1, T_DESERT + 0.28, E.out_back)
            bx, by = fr.ll_to_screen(*BORDER_PT)
            SP.border_barrier(c, bx, by, scale=1.15 * bar_sc, open_p=0.0, alpha=bar_a)

        # Beat 6: Smoking Factory in Sydney + Polling Place & Voters + Flying Ballots in WA
        fac_a = E.envelope(t, T_TARIFF - 0.05, T_LONDON - 0.10, fade_in=0.16, fade_out=0.25)
        if fac_a > 0.01:
            fac_sc = E.prog(t, T_TARIFF - 0.05, T_TARIFF + 0.30, E.out_back)
            fx_s, fy_s = fr.ll_to_screen(SYDNEY[0] - 3.0, SYDNEY[1] - 0.5)
            SP.factory(c, fx_s, fy_s, scale=1.12 * fac_sc, t=t, alpha=fac_a)

        poll_a = E.envelope(t, T_VOTERS - 0.15, T_LONDON - 0.10, fade_in=0.16, fade_out=0.25)
        if poll_a > 0.01:
            px, py = fr.ll_to_screen(PERTH[0] + 2.8, PERTH[1] + 2.5)
            p_sc = E.prog(t, T_POLL - 0.32, T_POLL + 0.08, E.out_back)
            SP.polling_place(c, px + 18, py - 24, scale=1.12 * p_sc, label="POLLING PLACE", alpha=poll_a)
            for idx, (ox, oy, dt) in enumerate(((-96, 38, 0.0), (-42, 48, 0.09), (102, 40, 0.16))):
                vp = E.prog(t, T_VOTERS + dt, T_VOTERS + dt + 0.28, E.out_back)
                SP.person(c, px + ox, py + oy, scale=0.95 * vp, role="voter", facing=1 if ox < 0 else -1, alpha=poll_a)
            # Flying ballots arcing into polling place
            for b_i, dt in enumerate((0.0, 0.16, 0.32)):
                bp = E.prog(t, T_POLL + dt, T_POLL + dt + 0.60, E.out_cubic)
                if 0.01 < bp < 0.98:
                    bx0, by0 = px - 98 + b_i * 25, py + 15
                    bx1, by1 = px + 18, py - 58
                    cur_x = bx0 + (bx1 - bx0) * bp
                    cur_y = by0 + (by1 - by0) * bp - math.sin(math.pi * bp) * 65.0
                    SP.ballot_paper(c, cur_x, cur_y, scale=0.88, angle_deg=-22 + bp * 32, checked=True, alpha=poll_a * (1.0 - bp * 0.4))

    # 8. Beat 7: Petition Arc toward UK Parliament + Cream Card & Red '기각' Stamp
    pet_a = E.envelope(t, T_LONDON - 0.05, T_FINALE + 0.20, fade_in=0.18, fade_out=0.28)
    if pet_a > 0.01:
        arc_p = E.prog(t, T_LONDON, T_LONDON + 0.90, E.in_out_cubic)
        fr.arc(WA.centroid, (96.0, -5.0), progress=arc_p, color="#F6F3EB", width=5.5, alpha=pet_a, bend=0.14, dash=[14, 10], arrow=True)
        # Destination label near top-left edge along arc
        if arc_p > 0.35:
            lx, ly = fr.ll_to_screen(102.0, -7.5)
            TY.paint_text(
                c, "↖ 영국 의회 (런던)", max(230, lx), max(380, ly - 24), alpha=pet_a * E.prog(arc_p, 0.35, 0.75),
                family="sans_bold", size=34, fill=(252, 248, 238, 255),
                stroke_width=3, stroke_fill=(14, 18, 26, 220),
            )
        card_sc = E.prog(t, T_LONDON + 0.22, T_LONDON + 0.52, E.out_back)
        IG.cream_card(
            c, W * 0.5, 650,
            headline="독립 청원서",
            subline="영국 의회 심사 · 1935",
            width=520, height=148,
            show_checkbox=False, scale=card_sc, alpha=pet_a,
        )
        stamp_p = E.prog(t, T_REJECT - 0.05, T_REJECT + 0.24, E.out_cubic)
        if stamp_p > 0.01:
            IG.editorial_stamp(c, W * 0.5 + 150, 765, text="기각", progress=stamp_p, color="#B8292F", angle_deg=-11.0, alpha=pet_a)

    # 9. Clean Editorial Map Place Labels (direct on map, zero boxes! Note: Southern Hemisphere +lat = North)
    if t < T_VOTE_CARD - 0.1 or t > T_FINALE + 0.2:
        la = 1.0 if t > T_FINALE + 0.4 else E.envelope(t, 0.6, T_VOTE_CARD, fade_in=0.4, fade_out=0.3)
        TY.map_label(fr, "서호주", WA.centroid[0] - 0.5, WA.centroid[1] + 11.2, alpha=la, size=42, uppercase=False)
        if t < T_FLY_WA or t > T_FINALE + 0.5:
            TY.map_label(fr, "호주", 141.0, -25.2, alpha=la * 0.78, size=36, italic=True)

    if era1900_a > 0.05:
        TY.map_label(fr, "퍼스", PERTH[0], PERTH[1], alpha=era1900_a, size=32, dy=40, dot=True)
        if gold_env > 0.05:
            TY.map_label(fr, "금광 지대", GOLDFIELDS[0], GOLDFIELDS[1], alpha=gold_env, size=30, dy=48, italic=True)
        if t > T_FLY_EAST + 0.5:
            TY.map_label(fr, "시드니", SYDNEY[0] - 3.0, SYDNEY[1], alpha=era1900_a, size=32, dy=42, dot=True)

    # 10. Top Safe-Zone Classic Serif Year Header (1933 <-> 1900)
    if t < T_VHS_START + 0.25:
        ya = E.prog(t, T_HOOK_1933 - 0.1, T_HOOK_1933 + 0.35)
        TY.year_header(c, "1933", alpha=ya, W=W, y=205)
    elif t < T_LONDON - 0.15:
        ya = E.prog(t, T_VHS_START + 0.30, T_VHS_END + 0.15)
        TY.year_header(c, "1900", alpha=ya, W=W, y=205)
    else:
        ya = E.prog(t, T_LONDON - 0.10, T_LONDON + 0.30)
        TY.year_header(c, "1933", alpha=ya, W=W, y=205)

    # 11. VHS Analog Scanline + Bold White '<<' Rewind Transition (Section 4)
    if T_VHS_START <= t <= T_VHS_END:
        vp = (t - T_VHS_START) / max(0.01, T_VHS_END - T_VHS_START)
        TR.vhs_fast_forward(fr, progress=vp, direction="rewind", intensity=1.0)

    # 12. Voiceover-Synced Korean Subtitles (2-5 words, boxless, above bottom 22% Shorts UI!)
    sub_txt, sub_a = active_subtitle(SUBS, t)
    if sub_txt:
        TY.voiceover_subtitle(c, sub_txt, alpha=sub_a, W=W, y=1430, size=54)

    # 13. Subtle documentary fade-out at very end
    tail_fade = E.prog(t, DURATION - 0.55, DURATION, E.in_cubic)
    if tail_fade > 0.005:
        c.set_source_rgba(0.02, 0.04, 0.07, tail_fade)
        c.rectangle(0, 0, W, H)
        c.fill()
