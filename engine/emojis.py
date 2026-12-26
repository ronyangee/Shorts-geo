"""Atlas Shorts v3 — 24 Studio-Grade Animated 2D Reaction Emojis (`engine/emojis.py`).

Crisp editorial ink-outlined, radial-gradient-shaded 2D reaction emojis with lively 30fps micro-animations
(NO Linux font tofu boxes, zero copyright risk, 100% consistent with Kurzgesagt/Vox map aesthetic).

Usage:
    from engine import emojis as EMO
    EMO.draw(ctx, "mindblown", 540, 760, size=112, t=t, pop_p=p)
    # Or pinned directly onto 2.5D map coordinates:
    assets.WorldPin(lon, lat, src="emoji:fire", appear_t=3.0, base_px=105)
"""
from __future__ import annotations

import math
import cairo

from . import ease as E
from .canvas import hex2rgb
from .typography import paint_text

INK = hex2rgb("#141821")

EMOJIS: dict[str, str] = {
    "mindblown": "머리 폭발·초충격 팩트 (🤯)",
    "fire": "폭염·화제·인기·열정 (🔥)",
    "sweat": "식은땀·난감·극한 난이도 (😅)",
    "shock": "경악·비명·충격 반전 (😱)",
    "skull": "황당·현타·위험·미스터리 (💀)",
    "laugh_cry": "빵터짐·유머·코믹 팩트 (😂)",
    "eyes": "주목·의심·지켜보기 (👀)",
    "thinking": "의문·추론·궁금증 (🤔)",
    "angry": "분노·갈등·불공정 (😡)",
    "cry": "눈물·아쉬움·비싼 학비·패배 (😭)",
    "money_face": "돈·예산·부자·수익화 (🤑)",
    "sunglasses": "자신감·1위·쿨함 (😎)",
    "party": "축하·축제·우승 (🥳)",
    "star_eyes": "경탄·로망·명문·감동 (🤩)",
    "question": "미스터리·핵심 질문 (❓)",
    "exclamation": "경고·충격 강조 (❗)",
    "siren": "비상·경보·충격 속보 (🚨)",
    "hundred": "100점·완벽·팩트 인정 (💯)",
    "heart": "호감·인기·사랑 (❤️)",
    "thumbs_up": "찬성·추천·최고 (👍)",
    "thumbs_down": "반대·비추·기각 (👎)",
    "ghost": "미스터리·괴담·사라짐 (👻)",
    "clown": "어이없음·헛발질·블랙코미디 (🤡)",
    "sparkle": "반짝임·핵심 포인트 (✨)",
}


def list_emojis() -> list[str]:
    return list(EMOJIS.keys())


def _rrect(ctx: cairo.Context, x: float, y: float, w: float, h: float, r: float) -> None:
    r = min(r, w * 0.5, h * 0.5)
    ctx.new_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def _fi(ctx: cairo.Context, hex_col: str, lw: float = 3.2) -> None:
    ctx.set_source_rgb(*hex2rgb(hex_col))
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(lw)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()


def _face_orb(ctx: cairo.Context, top_hex: str = "#FFE066", bot_hex: str = "#F59E0B", r: float = 38.0) -> None:
    """Glossy 2.5D radial-shaded emoji orb with dark editorial ink outline & specular highlight."""
    pat = cairo.RadialGradient(-r * 0.28, -r * 0.30, r * 0.12, 0, 0, r * 1.15)
    pat.add_color_stop_rgb(0.0, *hex2rgb(top_hex))
    pat.add_color_stop_rgb(1.0, *hex2rgb(bot_hex))
    ctx.new_path(); ctx.arc(0, 0, r, 0, math.tau)
    ctx.set_source(pat); ctx.fill_preserve()
    ctx.set_source_rgb(*INK); ctx.set_line_width(3.6); ctx.stroke()
    # Soft glossy specular pill on upper-left
    ctx.save(); ctx.translate(-r * 0.32, -r * 0.42); ctx.rotate(-0.55)
    ctx.scale(1.0, 0.48)
    ctx.set_source_rgba(1, 1, 1, 0.48); ctx.arc(0, 0, r * 0.24, 0, math.tau); ctx.fill()
    ctx.restore()


def _star(ctx: cairo.Context, cx: float, cy: float, r_out: float, r_in: float, pts: int = 5) -> None:
    ctx.new_path()
    for i in range(pts * 2):
        r = r_out if i % 2 == 0 else r_in
        ang = -math.pi / 2 + i * math.pi / pts
        px, py = cx + math.cos(ang) * r, cy + math.sin(ang) * r
        if i == 0:
            ctx.move_to(px, py)
        else:
            ctx.line_to(px, py)
    ctx.close_path()


def _sticker_ring(ctx: cairo.Context, r: float = 50.0) -> None:
    ctx.save()
    ctx.arc(0, 5, r + 1.5, 0, math.tau)
    ctx.set_source_rgba(0.03, 0.05, 0.10, 0.44); ctx.fill()
    ctx.new_path(); ctx.arc(0, 0, r, 0, math.tau)
    ctx.set_source_rgb(0.99, 0.98, 0.95); ctx.fill()
    ctx.restore()


# ── 24 Animated Editorial Reaction Emojis (-48..+48 normalized coordinates) ──

def _e_mindblown(ctx: cairo.Context, t: float) -> None:
    sc = 0.86 + 0.05 * math.sin(t * 11.0)
    # Lower face orb
    ctx.save(); ctx.translate(0, 14)
    _face_orb(ctx, "#FFE066", "#F59E0B", r=27.0)
    for ex in (-10, 10):
        ctx.new_path(); ctx.arc(ex, -2, 5.0, 0, math.tau); _fi(ctx, "#FFFFFF", 2.0)
        ctx.set_source_rgb(*INK); ctx.arc(ex, -2, 2.0, 0, math.tau); ctx.fill()
    ctx.new_path(); ctx.arc(0, 12, 6.2, 0, math.tau); _fi(ctx, "#991B1B", 2.2)
    ctx.restore()
    # Billowing mushroom explosion cloud on top!
    ctx.save(); ctx.translate(0, -12); ctx.scale(sc, sc)
    for cx, cy, cr, col in ((-17, -6, 12, "#FB923C"), (17, -6, 12, "#FB923C"), (0, -14, 15.5, "#F97316"), (-8, -10, 11, "#FDE047"), (8, -9, 10, "#FDE047")):
        ctx.new_path(); ctx.arc(cx, cy, cr, 0, math.tau); _fi(ctx, col, 2.4)
    _star(ctx, -27, -17, 6.0, 2.2, 4); _fi(ctx, "#FFFFFF", 1.5)
    _star(ctx, 27, -15, 5.5, 2.0, 4); _fi(ctx, "#FFD44C", 1.5)
    ctx.restore()


def _e_fire(ctx: cairo.Context, t: float) -> None:
    fl = 1.0 + 0.09 * math.sin(t * 15.0)
    ctx.scale(1.0 / fl, fl)
    ctx.new_path()
    ctx.move_to(0, -40); ctx.curve_to(26, -18, 34, 8, 24, 28)
    ctx.curve_to(14, 40, -14, 40, -24, 28); ctx.curve_to(-34, 8, -22, -12, -8, -20)
    ctx.curve_to(-10, -8, -4, -5, 0, -40); ctx.close_path()
    _fi(ctx, "#EF4444", 3.4)
    ctx.new_path()
    ctx.move_to(0, -18); ctx.curve_to(18, -2, 20, 18, 12, 30)
    ctx.curve_to(4, 36, -6, 36, -12, 30); ctx.curve_to(-20, 16, -12, 0, 0, -18); ctx.close_path()
    _fi(ctx, "#F97316", 2.6)
    ctx.new_path()
    ctx.move_to(0, 2); ctx.curve_to(10, 12, 10, 24, 0, 32); ctx.curve_to(-10, 24, -10, 12, 0, 2); ctx.close_path()
    _fi(ctx, "#FDE047", 2.0)


def _e_sweat(ctx: cairo.Context, t: float) -> None:
    _face_orb(ctx)
    ctx.set_source_rgb(*INK); ctx.set_line_width(3.4)
    ctx.arc(-13, -6, 5.5, math.pi * 1.1, math.pi * 1.9); ctx.stroke()
    ctx.arc(13, -6, 5.5, math.pi * 1.1, math.pi * 1.9); ctx.stroke()
    # Nervous open grin
    _rrect(ctx, -16, 8, 32, 13, 6); _fi(ctx, "#FFFFFF", 2.6)
    # Sliding cyan sweatdrop!
    sy = -24.0 + ((t * 1.3) % 1.0) * 14.0
    ctx.new_path(); ctx.move_to(28, sy - 10); ctx.curve_to(35, sy, 35, sy + 8, 28, sy + 8); ctx.curve_to(21, sy + 8, 21, sy, 28, sy - 10); ctx.close_path()
    _fi(ctx, "#38BDF8", 2.4)


def _e_shock(ctx: cairo.Context, t: float) -> None:
    ctx.translate(math.sin(t * 36.0) * 2.2, 0)
    # Blue upper forehead tint (Munch scream vibe!)
    _face_orb(ctx, "#7DD3FC", "#F59E0B", r=38.0)
    for ex in (-12, 12):
        ctx.new_path(); ctx.arc(ex, -7, 7.2, 0, math.tau); _fi(ctx, "#FFFFFF", 2.4)
        ctx.set_source_rgb(*INK); ctx.arc(ex, -7, 2.6, 0, math.tau); ctx.fill()
    ctx.save(); ctx.translate(0, 15); ctx.scale(0.72, 1.15)
    ctx.new_path(); ctx.arc(0, 0, 11.0, 0, math.tau); _fi(ctx, "#7F1D1D", 2.6); ctx.restore()
    # Two hands clutching cheeks
    for hx in (-30, 30):
        _rrect(ctx, hx - 6, 4, 12, 22, 6); _fi(ctx, "#FBBF24", 2.6)


def _e_skull(ctx: cairo.Context, t: float) -> None:
    ctx.rotate(math.sin(t * 7.0) * 0.07)
    ctx.new_path()
    ctx.arc(0, -6, 30, math.pi * 0.85, math.pi * 2.15)
    ctx.line_to(18, 28); ctx.line_to(-18, 28); ctx.close_path()
    _fi(ctx, "#F8FAFC", 3.4)
    for ex in (-11, 11):
        ctx.new_path(); ctx.arc(ex, -4, 8.2, 0, math.tau); _fi(ctx, "#141821", 1.8)
    ctx.new_path(); ctx.move_to(0, 5); ctx.line_to(5, 13); ctx.line_to(-5, 13); ctx.close_path(); _fi(ctx, "#141821", 1.5)
    ctx.set_source_rgb(*INK); ctx.set_line_width(3.0)
    for tx in (-8, 0, 8):
        ctx.move_to(tx, 19); ctx.line_to(tx, 28); ctx.stroke()


def _e_laugh_cry(ctx: cairo.Context, t: float) -> None:
    ctx.rotate(-0.14 + math.sin(t * 14.0) * 0.08)
    _face_orb(ctx)
    ctx.set_source_rgb(*INK); ctx.set_line_width(3.6)
    ctx.move_to(-20, -10); ctx.line_to(-9, -4); ctx.line_to(-20, 1); ctx.stroke()
    ctx.move_to(20, -10); ctx.line_to(9, -4); ctx.line_to(20, 1); ctx.stroke()
    # Big laughing open mouth
    ctx.new_path(); ctx.arc(0, 6, 17, 0.05 * math.pi, 0.95 * math.pi); ctx.close_path(); _fi(ctx, "#991B1B", 2.6)
    ctx.new_path(); ctx.arc(0, 6, 15, 0.1 * math.pi, 0.9 * math.pi); ctx.line_to(-13, 12); ctx.line_to(13, 12); ctx.close_path()
    ctx.set_source_rgb(1, 1, 1); ctx.fill()
    # Flying cyan teardrops
    for sx in (-1, 1):
        sp = (t * 2.2) % 1.0
        tx, ty = sx * (25 + sp * 10), 2 + sp * 12
        ctx.new_path(); ctx.arc(tx, ty, 6.2 * (1.0 - sp * 0.35), 0, math.tau); _fi(ctx, "#38BDF8", 2.0)


def _e_eyes(ctx: cairo.Context, t: float) -> None:
    look_x = math.sin(t * 3.0) * 5.0
    for ex in (-17, 17):
        ctx.save(); ctx.translate(ex, 0); ctx.scale(0.80, 1.18)
        ctx.new_path(); ctx.arc(0, 0, 21, 0, math.tau); _fi(ctx, "#FFFFFF", 3.4)
        ctx.restore()
        ctx.new_path(); ctx.arc(ex + look_x, 2, 7.8, 0, math.tau); _fi(ctx, "#141821", 1.8)
        ctx.set_source_rgb(1, 1, 1); ctx.arc(ex + look_x - 2.5, -1, 2.5, 0, math.tau); ctx.fill()


def _e_thinking(ctx: cairo.Context, t: float) -> None:
    ctx.rotate(math.sin(t * 2.5) * 0.07)
    _face_orb(ctx)
    ctx.set_source_rgb(*INK)
    ctx.arc(-12, -5, 4.2, 0, math.tau); ctx.fill()
    ctx.arc(12, -7, 4.2, 0, math.tau); ctx.fill()
    ctx.set_line_width(3.4)
    ctx.move_to(-20, -15); ctx.line_to(-6, -12); ctx.stroke()
    ctx.move_to(5, -18); ctx.line_to(20, -14); ctx.stroke()
    ctx.move_to(-10, 11); ctx.curve_to(-2, 7, 6, 13, 12, 9); ctx.stroke()
    # Chin-stroking hand (thumb tucked under chin + index resting on cheek)
    _rrect(ctx, -20, 21, 26, 12, 6); _fi(ctx, "#FBBF24", 2.5)
    ctx.new_path()
    ctx.move_to(-19, 25); ctx.curve_to(-25, 16, -21, 9, -14, 13); ctx.line_to(-8, 22); ctx.close_path()
    _fi(ctx, "#FBBF24", 2.4)
    _rrect(ctx, -6, 15, 16, 7.5, 3.5); _fi(ctx, "#FBBF24", 2.2)


def _e_angry(ctx: cairo.Context, t: float) -> None:
    ctx.translate(math.sin(t * 34.0) * 2.0, 0)
    _face_orb(ctx, "#FCA5A5", "#DC2626", r=38.0)
    ctx.set_source_rgb(*INK)
    ctx.arc(-12, 0, 4.5, 0, math.tau); ctx.fill()
    ctx.arc(12, 0, 4.5, 0, math.tau); ctx.fill()
    ctx.set_line_width(4.2)
    ctx.move_to(-23, -12); ctx.line_to(-4, -5); ctx.stroke()
    ctx.move_to(23, -12); ctx.line_to(4, -5); ctx.stroke()
    ctx.set_line_width(3.6); ctx.arc(0, 22, 11, math.pi * 1.15, math.pi * 1.85); ctx.stroke()
    # Steam puffs from nostrils/sides!
    sp = (t * 2.2) % 1.0
    for sx in (-1, 1):
        ctx.set_source_rgba(1, 1, 1, (1.0 - sp) * 0.9)
        ctx.arc(sx * (24 + sp * 14), -14 - sp * 14, 5.5 + sp * 4.5, 0, math.tau); ctx.fill()


def _e_cry(ctx: cairo.Context, t: float) -> None:
    _face_orb(ctx)
    # Streaming waterfalls first
    sh = math.sin(t * 14.0) * 2.5
    for tx in (-13, 13):
        _rrect(ctx, tx - 5, -2, 10, 36 + sh, 4); _fi(ctx, "#38BDF8", 2.2)
    ctx.set_source_rgb(*INK); ctx.set_line_width(3.6)
    ctx.move_to(-21, -6); ctx.line_to(-6, -6); ctx.move_to(6, -6); ctx.line_to(21, -6); ctx.stroke()
    ctx.new_path(); ctx.arc(0, 17, 10.5, math.pi * 1.08, math.pi * 1.92); ctx.close_path(); _fi(ctx, "#991B1B", 2.4)


def _e_money_face(ctx: cairo.Context, t: float) -> None:
    _face_orb(ctx)
    for ex in (-13, 13):
        paint_text(ctx, "$", ex, -6, anchor="center", family="gmarket_bold", size=24, fill=(22, 163, 74, 255), stroke_width=3, stroke_fill=(20, 24, 33, 255), shadow_alpha=0)
    ctx.new_path(); ctx.arc(0, 6, 15, 0.1 * math.pi, 0.9 * math.pi); ctx.close_path(); _fi(ctx, "#7F1D1D", 2.4)
    # Green banknote tongue sticking out
    _rrect(ctx, -7, 11, 14, 18 + math.sin(t * 7.0) * 2.0, 4); _fi(ctx, "#22C55E", 2.4)


def _e_sunglasses(ctx: cairo.Context, t: float) -> None:
    ctx.rotate(math.sin(t * 3.5) * 0.05)
    _face_orb(ctx)
    _rrect(ctx, -28, -14, 25, 16, 5); _fi(ctx, "#0F172A", 2.6)
    _rrect(ctx, 3, -14, 25, 16, 5); _fi(ctx, "#0F172A", 2.6)
    ctx.set_source_rgb(*INK); ctx.set_line_width(3.5); ctx.move_to(-4, -8); ctx.line_to(4, -8); ctx.stroke()
    # Glossy reflection on shades
    ctx.set_source_rgba(1, 1, 1, 0.55); ctx.set_line_width(3.0)
    ctx.move_to(-22, -10); ctx.line_to(-14, -2); ctx.move_to(9, -10); ctx.line_to(17, -2); ctx.stroke()
    ctx.set_source_rgb(*INK); ctx.set_line_width(3.4)
    ctx.move_to(-13, 14); ctx.curve_to(-2, 22, 12, 18, 17, 10); ctx.stroke()


def _e_party(ctx: cairo.Context, t: float) -> None:
    ctx.rotate(math.sin(t * 6.5) * 0.07)
    _face_orb(ctx)
    # Party cone hat
    ctx.new_path(); ctx.move_to(-16, -28); ctx.line_to(14, -22); ctx.line_to(6, -48); ctx.close_path(); _fi(ctx, "#3B82F6", 2.6)
    ctx.new_path(); ctx.arc(6, -48, 4.5, 0, math.tau); _fi(ctx, "#FACC15", 1.8)
    ctx.set_source_rgb(*INK); ctx.set_line_width(3.2)
    ctx.arc(-12, -5, 5.0, math.pi * 1.1, math.pi * 1.9); ctx.stroke()
    ctx.arc(12, -5, 5.0, math.pi * 1.1, math.pi * 1.9); ctx.stroke()
    # Party blower horn
    ctx.new_path(); ctx.move_to(2, 14); ctx.line_to(34, 8); ctx.line_to(34, 20); ctx.close_path(); _fi(ctx, "#EF4444", 2.4)
    for cx, cy, col in ((-30, -24, "#EF4444"), (32, -26, "#22C55E"), (34, 2, "#FACC15")):
        ctx.new_path(); ctx.arc(cx, cy, 4.0, 0, math.tau); _fi(ctx, col, 1.5)


def _e_star_eyes(ctx: cairo.Context, t: float) -> None:
    _face_orb(ctx)
    for idx, ex in enumerate((-13, 13)):
        ctx.save(); ctx.translate(ex, -6); ctx.rotate(math.sin(t * 5.0 + idx) * 0.25)
        _star(ctx, 0, 0, 11.5, 5.2); _fi(ctx, "#F59E0B", 2.2)
        ctx.restore()
    ctx.new_path(); ctx.arc(0, 8, 16, 0.08 * math.pi, 0.92 * math.pi); ctx.close_path(); _fi(ctx, "#991B1B", 2.6)


def _e_question(ctx: cairo.Context, t: float) -> None:
    ctx.rotate(math.sin(t * 7.0) * 0.09)
    paint_text(ctx, "?", 0, 2, anchor="center", family="gmarket_bold", size=86, fill=(220, 38, 38, 255), stroke_width=7, stroke_fill=(20, 24, 33, 255), shadow_alpha=0)


def _e_exclamation(ctx: cairo.Context, t: float) -> None:
    sc = 1.0 + 0.08 * math.sin(t * 10.0)
    ctx.scale(sc, sc)
    paint_text(ctx, "!!", 0, 2, anchor="center", family="gmarket_bold", size=78, fill=(220, 38, 38, 255), stroke_width=7, stroke_fill=(20, 24, 33, 255), shadow_alpha=0)


def _e_siren(ctx: cairo.Context, t: float) -> None:
    flash = 0.5 + 0.5 * math.sin(t * 14.0)
    ctx.set_source_rgba(0.95, 0.20, 0.20, 0.40 * flash)
    ctx.arc(0, -6, 40, 0, math.tau); ctx.fill()
    ctx.set_source_rgb(*hex2rgb("#FACC15")); ctx.set_line_width(4.0)
    for ang_d in (-150, -120, -90, -60, -30):
        a = math.radians(ang_d)
        ctx.move_to(math.cos(a) * 26, -6 + math.sin(a) * 26)
        ctx.line_to(math.cos(a) * (34 + flash * 6), -6 + math.sin(a) * (34 + flash * 6)); ctx.stroke()
    ctx.new_path(); ctx.arc(0, 12, 22, math.pi, 2 * math.pi); ctx.line_to(22, 16); ctx.line_to(-22, 16); ctx.close_path()
    _fi(ctx, "#EF4444" if flash > 0.4 else "#B91C1C", 3.2)
    _rrect(ctx, -28, 16, 56, 13, 4); _fi(ctx, "#334155", 3.0)


def _e_hundred(ctx: cairo.Context, t: float) -> None:
    ctx.rotate(-0.10 + math.sin(t * 6.0) * 0.05)
    paint_text(ctx, "100", 0, -5, anchor="center", family="gmarket_bold", size=35, fill=(220, 38, 38, 255), stroke_width=5, stroke_fill=(20, 24, 33, 255), shadow_alpha=0)
    ctx.set_source_rgb(*hex2rgb("#DC2626")); ctx.set_line_width(5.0)
    ctx.move_to(-26, 17); ctx.line_to(26, 12); ctx.move_to(-22, 26); ctx.line_to(22, 21); ctx.stroke()


def _e_heart(ctx: cairo.Context, t: float) -> None:
    beat = 1.0 + 0.09 * (abs(math.sin(t * 5.0)) ** 3)
    ctx.scale(beat, beat)
    ctx.new_path()
    ctx.move_to(0, 32)
    ctx.curve_to(-38, 8, -42, -26, -18, -32)
    ctx.curve_to(-5, -35, 0, -22, 0, -16)
    ctx.curve_to(0, -22, 5, -35, 18, -32)
    ctx.curve_to(42, -26, 38, 8, 0, 32); ctx.close_path()
    _fi(ctx, "#EF4444", 3.4)
    ctx.set_source_rgba(1, 1, 1, 0.55); ctx.arc(-14, -18, 6.0, 0, math.tau); ctx.fill()


def _e_thumbs_up(ctx: cairo.Context, t: float) -> None:
    ctx.translate(0, -abs(math.sin(t * 6.0)) * 4.0)
    _rrect(ctx, -34, -4, 16, 32, 4); _fi(ctx, "#2563EB", 3.0)
    ctx.new_path()
    ctx.move_to(-16, -2); ctx.line_to(-4, -30); ctx.curve_to(4, -34, 10, -26, 6, -12)
    ctx.line_to(26, -12); ctx.curve_to(34, -12, 34, 26, 22, 26); ctx.line_to(-16, 26); ctx.close_path()
    _fi(ctx, "#FACC15", 3.2)


def _e_thumbs_down(ctx: cairo.Context, t: float) -> None:
    ctx.scale(1.0, -1.0)
    _e_thumbs_up(ctx, t)


def _e_ghost(ctx: cairo.Context, t: float) -> None:
    ctx.translate(0, math.sin(t * 4.2) * 4.0)
    ctx.new_path()
    ctx.arc(0, -8, 26, math.pi, 2 * math.pi)
    ctx.line_to(26, 28); ctx.line_to(14, 20); ctx.line_to(0, 29); ctx.line_to(-14, 20); ctx.line_to(-26, 28); ctx.close_path()
    _fi(ctx, "#F8FAFC", 3.2)
    ctx.set_source_rgb(*INK)
    ctx.arc(-9, -8, 4.4, 0, math.tau); ctx.fill()
    ctx.arc(9, -8, 4.4, 0, math.tau); ctx.fill()
    ctx.new_path(); ctx.arc(0, 6, 5.5, 0, math.tau); _fi(ctx, "#EC4899", 2.0)


def _e_clown(ctx: cairo.Context, t: float) -> None:
    # Fluffy colorful hair puffs
    for hx in (-34, 34):
        for dy, col in ((-10, "#EF4444"), (2, "#3B82F6")):
            ctx.new_path(); ctx.arc(hx, dy, 12, 0, math.tau); _fi(ctx, col, 2.4)
    _face_orb(ctx, "#FFFFFF", "#E2E8F0", r=34.0)
    ctx.set_source_rgb(*INK)
    ctx.arc(-12, -8, 4.2, 0, math.tau); ctx.fill()
    ctx.arc(12, -8, 4.2, 0, math.tau); ctx.fill()
    ctx.new_path(); ctx.arc(0, 2, 7.8, 0, math.tau); _fi(ctx, "#EF4444", 2.4)
    ctx.set_source_rgb(*hex2rgb("#DC2626")); ctx.set_line_width(4.0)
    ctx.arc(0, 8, 16, 0.15 * math.pi, 0.85 * math.pi); ctx.stroke()


def _e_sparkle(ctx: cairo.Context, t: float) -> None:
    s1 = 0.85 + 0.2 * math.sin(t * 7.0)
    s2 = 0.85 + 0.2 * math.cos(t * 7.0)
    _star(ctx, -6, 2, 28 * s1, 10 * s1, 4); _fi(ctx, "#FACC15", 3.0)
    _star(ctx, 22, -20, 15 * s2, 5.5 * s2, 4); _fi(ctx, "#FEF08A", 2.4)
    _star(ctx, 20, 22, 11 * s1, 4.0 * s1, 4); _fi(ctx, "#38BDF8", 2.0)


_EMOJI_DRAWERS = {
    "mindblown": _e_mindblown,
    "fire": _e_fire,
    "sweat": _e_sweat,
    "shock": _e_shock,
    "skull": _e_skull,
    "laugh_cry": _e_laugh_cry,
    "eyes": _e_eyes,
    "thinking": _e_thinking,
    "angry": _e_angry,
    "cry": _e_cry,
    "money_face": _e_money_face,
    "sunglasses": _e_sunglasses,
    "party": _e_party,
    "star_eyes": _e_star_eyes,
    "question": _e_question,
    "exclamation": _e_exclamation,
    "siren": _e_siren,
    "hundred": _e_hundred,
    "heart": _e_heart,
    "thumbs_up": _e_thumbs_up,
    "thumbs_down": _e_thumbs_down,
    "ghost": _e_ghost,
    "clown": _e_clown,
    "sparkle": _e_sparkle,
}


def draw(
    ctx: cairo.Context,
    name: str,
    x: float,
    y: float,
    size: float = 108.0,
    t: float = 0.0,
    pop_p: float = 1.0,
    alpha: float = 1.0,
    sticker: bool = True,
    rotation_deg: float = 0.0,
) -> None:
    """Renders any of the 24 animated studio reaction emojis centered at `(x, y)`."""
    if alpha <= 0.01 or pop_p <= 0.01 or size <= 2.0:
        return
    fn = _EMOJI_DRAWERS.get((name or "").strip().lower(), _e_sparkle)
    pop_sx, pop_sy = E.squash_stretch(pop_p, strength=0.30) if pop_p < 0.999 else (1.0, 1.0)
    sc = size / 104.0

    ctx.save()
    ctx.translate(x, y)
    if abs(rotation_deg) > 0.01:
        ctx.rotate(math.radians(rotation_deg))
    ctx.scale(sc * pop_sx, sc * pop_sy)
    ctx.push_group()
    if sticker:
        _sticker_ring(ctx, r=48.0)
    fn(ctx, t)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()
