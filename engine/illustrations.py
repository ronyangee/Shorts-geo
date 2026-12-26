"""Atlas Shorts v3 — 24 Studio-Grade Animated 2D Editorial Illustrations (`engine/illustrations.py`).

Kurzgesagt / Vox flat cel-shaded vector illustrations with dark editorial ink outlines (#141821),
optional crisp white/cream sticker medallion backing (for 100% contrast over dark satellite maps),
elastic squash-and-stretch entrance, and smooth 30fps procedural micro-animations.

Usage:
    from engine import illustrations as ILL
    ILL.draw(ctx, "rocket", 540, 820, size=140, t=t, pop_p=p, sticker=True)
    # Or inside WorldLayer on a 2.5D map:
    assets.WorldPin(lon, lat, src="illus:rocket", appear_t=2.0, base_px=130)
"""
from __future__ import annotations

import math
import cairo

from . import ease as E
from .canvas import hex2rgb

INK = hex2rgb("#141821")

# Complete 24-illustration catalog grouped by Shorts topic
ILLUSTRATIONS: dict[str, tuple[str, str]] = {
    # Economy & Rankings (7)
    "trophy": ("ranking", "1위·우승·최고 기록 황금 트로피"),
    "crown": ("ranking", "왕좌·최강국·군주제 보석 왕관"),
    "rocket": ("economy", "급성장·우주·테크·폭등 로켓"),
    "chart_up": ("economy", "상승·증가·경제 호황 그래프"),
    "chart_down": ("economy", "폭락·감소·인구 절벽 하락 그래프"),
    "coin_stack": ("economy", "예산·기금·부·학비 금화 더미"),
    "diamond": ("economy", "희귀 자원·명품·최상위 다이아몬드"),
    # Mystery & Geopolitics (6)
    "magnifying_glass": ("mystery", "미스터리 수사·팩트체크 돋보기"),
    "warning": ("geopolitics", "경고·위험·규제·주의 삼각 표지"),
    "radiation": ("geopolitics", "핵무기·원자력·방사능 마크"),
    "missile": ("geopolitics", "군사력·미사일·안보 탄두"),
    "compass": ("mystery", "탐험·항해·지리 방위 나침반"),
    "padlock": ("mystery", "비밀·금지·봉쇄·통제 자물쇠"),
    # Science, Arts & Education (5)
    "graduation_cap": ("education", "명문대·입시·교육 학사모"),
    "atom": ("science", "과학·과기원·KAIST·물리학 원자"),
    "palette_brush": ("arts", "예술대·미술·디자인 팔레트와 붓"),
    "books_stack": ("education", "역사·법률·문헌·학문 책 더미"),
    "lightbulb": ("science", "아이디어·발명·천재성 전구"),
    # Culture, Travel & Weather (6)
    "airplane": ("travel", "항공·해외 이동·관광 여객기"),
    "palm_tree": ("culture", "여름·휴양지·열대·남반구 야자수"),
    "christmas_tree": ("culture", "크리스마스·겨울 축제 트리"),
    "snowflake": ("weather", "겨울·한파·화이트 크리스마스 눈결정"),
    "bbq_grill": ("culture", "음식 문화·바비큐·브라이 그릴"),
    "fire_flame": ("culture", "폭염·화제·열정·인기 불꽃"),
}


def list_illustrations() -> list[str]:
    return list(ILLUSTRATIONS.keys())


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


def _sticker_backing(ctx: cairo.Context, r: float = 56.0, bg_hex: str = "#F9F6EE") -> None:
    """Crisp circular die-cut white/cream sticker badge with soft drop shadow."""
    ctx.save()
    ctx.arc(0, 6, r + 2, 0, math.tau)
    ctx.set_source_rgba(0.03, 0.05, 0.10, 0.44)
    ctx.fill()
    ctx.new_path()
    ctx.arc(0, 0, r, 0, math.tau)
    ctx.set_source_rgb(*hex2rgb(bg_hex))
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(4.2)
    ctx.stroke()
    ctx.restore()


# ── Individual 100x100 normalized (-50..+50) vector illustration renderers ──

def _draw_trophy(ctx: cairo.Context, t: float) -> None:
    bob = math.sin(t * 4.5) * 2.0
    ctx.translate(0, bob)
    # Handles
    ctx.set_source_rgb(*INK); ctx.set_line_width(9.0)
    ctx.arc(-22, -12, 11, math.pi * 0.45, math.pi * 1.55); ctx.stroke()
    ctx.arc(22, -12, 11, -math.pi * 0.55, math.pi * 0.55); ctx.stroke()
    ctx.set_source_rgb(*hex2rgb("#F5BE38")); ctx.set_line_width(4.5)
    ctx.arc(-22, -12, 11, math.pi * 0.45, math.pi * 1.55); ctx.stroke()
    ctx.arc(22, -12, 11, -math.pi * 0.55, math.pi * 0.55); ctx.stroke()
    # Stem & pedestal
    _rrect(ctx, -6, 6, 12, 16, 3); _fi(ctx, "#D99B1E", 3.0)
    _rrect(ctx, -20, 20, 40, 11, 3.5); _fi(ctx, "#334155", 3.0)
    _rrect(ctx, -13, 23, 26, 5, 1.5); _fi(ctx, "#F5BE38", 1.8)
    # Golden cup body
    ctx.new_path()
    ctx.move_to(-24, -28); ctx.line_to(24, -28)
    ctx.curve_to(24, -2, 14, 10, 0, 10)
    ctx.curve_to(-14, 10, -24, -2, -24, -28); ctx.close_path()
    _fi(ctx, "#FFD44C", 3.2)
    # Shine stripe
    ctx.set_source_rgba(1, 1, 1, 0.55); ctx.set_line_width(4.5)
    ctx.move_to(-14, -22); ctx.curve_to(-13, -10, -9, -4, -6, 0); ctx.stroke()
    # Center star
    _star(ctx, 0, -11, 8.5, 4.0); _fi(ctx, "#FFFBEB", 2.0)
    # Twinkling glints
    sc_s = 0.7 + 0.4 * math.sin(t * 7.0)
    _star(ctx, 25, -31, 6.5 * sc_s, 2.5 * sc_s, 4); _fi(ctx, "#FFD44C", 1.5)


def _draw_crown(ctx: cairo.Context, t: float) -> None:
    ctx.rotate(math.sin(t * 3.8) * 0.06)
    ctx.new_path()
    ctx.move_to(-32, 18); ctx.line_to(-36, -16); ctx.line_to(-14, 0)
    ctx.line_to(0, -26); ctx.line_to(14, 0); ctx.line_to(36, -16); ctx.line_to(32, 18); ctx.close_path()
    _fi(ctx, "#F5BE38", 3.2)
    _rrect(ctx, -33, 14, 66, 12, 4); _fi(ctx, "#D97706", 3.0)
    # Tip pearls
    for px, py in ((-36, -18), (0, -28), (36, -18)):
        ctx.new_path(); ctx.arc(px, py, 5.2, 0, math.tau); _fi(ctx, "#FFF3B0", 2.2)
    # Jewels
    for jx, col in ((-16, "#2563EB"), (0, "#DC2626"), (16, "#16A34A")):
        ctx.new_path(); ctx.arc(jx, 20, 4.2, 0, math.tau); _fi(ctx, col, 1.8)


def _draw_rocket(ctx: cairo.Context, t: float) -> None:
    vib = math.sin(t * 28.0) * 1.4
    ctx.translate(vib, math.sin(t * 6.0) * 2.5)
    ctx.rotate(math.radians(38.0))
    # Flickering flame
    fl = 1.0 + 0.25 * math.sin(t * 24.0)
    ctx.new_path(); ctx.move_to(-9, 24); ctx.line_to(0, 24 + 22 * fl); ctx.line_to(9, 24); ctx.close_path()
    _fi(ctx, "#F97316", 2.6)
    ctx.new_path(); ctx.move_to(-5, 24); ctx.line_to(0, 24 + 13 * fl); ctx.line_to(5, 24); ctx.close_path()
    _fi(ctx, "#FDE047", 1.8)
    # Side fins
    ctx.new_path(); ctx.move_to(-15, 6); ctx.line_to(-28, 22); ctx.line_to(-14, 22); ctx.close_path(); _fi(ctx, "#DC2626", 2.8)
    ctx.new_path(); ctx.move_to(15, 6); ctx.line_to(28, 22); ctx.line_to(14, 22); ctx.close_path(); _fi(ctx, "#DC2626", 2.8)
    # Fuselage
    ctx.new_path()
    ctx.move_to(0, -38); ctx.curve_to(18, -20, 18, 8, 14, 24)
    ctx.line_to(-14, 24); ctx.curve_to(-18, 8, -18, -20, 0, -38); ctx.close_path()
    _fi(ctx, "#F8FAFC", 3.2)
    # Nose cone
    ctx.new_path(); ctx.move_to(0, -38); ctx.curve_to(10, -28, 13, -18, 13, -14); ctx.line_to(-13, -14); ctx.curve_to(-13, -18, -10, -28, 0, -38); ctx.close_path()
    _fi(ctx, "#DC2626", 2.8)
    # Porthole window
    ctx.new_path(); ctx.arc(0, -2, 8.5, 0, math.tau); _fi(ctx, "#38BDF8", 2.8)
    ctx.set_source_rgba(1, 1, 1, 0.7); ctx.arc(-2.5, -4.5, 2.6, 0, math.tau); ctx.fill()


def _draw_chart_up(ctx: cairo.Context, t: float) -> None:
    pulse = 0.5 + 0.5 * math.sin(t * 5.0)
    # 3 growing bars
    for bx, bh, col in ((-26, 20, "#94A3B8"), (-7, 34, "#38BDF8"), (12, 48, "#22C55E")):
        _rrect(ctx, bx, 30 - bh, 14, bh, 3); _fi(ctx, col, 2.8)
    # Axis
    ctx.set_source_rgb(*INK); ctx.set_line_width(3.6)
    ctx.move_to(-32, 30); ctx.line_to(34, 30); ctx.stroke()
    # Rising red/gold trend arrow
    dy = -pulse * 3.0
    ctx.set_source_rgb(*INK); ctx.set_line_width(8.5)
    ctx.move_to(-28, 8); ctx.line_to(-4, -8); ctx.line_to(6, -1); ctx.line_to(26, -24 + dy); ctx.stroke()
    ctx.set_source_rgb(*hex2rgb("#EF4444")); ctx.set_line_width(4.5)
    ctx.move_to(-28, 8); ctx.line_to(-4, -8); ctx.line_to(6, -1); ctx.line_to(26, -24 + dy); ctx.stroke()
    ctx.new_path(); ctx.move_to(29, -29 + dy); ctx.line_to(14, -25 + dy); ctx.line_to(26, -12 + dy); ctx.close_path()
    _fi(ctx, "#EF4444", 2.4)


def _draw_chart_down(ctx: cairo.Context, t: float) -> None:
    pulse = 0.5 + 0.5 * math.sin(t * 5.0)
    for bx, bh, col in ((-26, 46, "#94A3B8"), (-7, 30, "#FB923C"), (12, 16, "#EF4444")):
        _rrect(ctx, bx, 30 - bh, 14, bh, 3); _fi(ctx, col, 2.8)
    ctx.set_source_rgb(*INK); ctx.set_line_width(3.6)
    ctx.move_to(-32, 30); ctx.line_to(34, 30); ctx.stroke()
    dy = pulse * 3.0
    ctx.set_source_rgb(*INK); ctx.set_line_width(8.5)
    ctx.move_to(-26, -26); ctx.line_to(-4, -8); ctx.line_to(6, -15); ctx.line_to(26, 12 + dy); ctx.stroke()
    ctx.set_source_rgb(*hex2rgb("#DC2626")); ctx.set_line_width(4.5)
    ctx.move_to(-26, -26); ctx.line_to(-4, -8); ctx.line_to(6, -15); ctx.line_to(26, 12 + dy); ctx.stroke()
    ctx.new_path(); ctx.move_to(29, 17 + dy); ctx.line_to(14, 13 + dy); ctx.line_to(26, 0 + dy); ctx.close_path()
    _fi(ctx, "#DC2626", 2.4)


def _draw_coin_stack(ctx: cairo.Context, t: float) -> None:
    for i in range(5):
        yy = 22 - i * 10.5
        ox = math.sin(i * 1.3) * 3.5
        ctx.save(); ctx.translate(ox, yy)
        ctx.scale(1.0, 0.42)
        ctx.new_path(); ctx.arc(0, 8, 25, 0, math.tau); _fi(ctx, "#D97706", 3.4)
        ctx.new_path(); ctx.arc(0, 0, 25, 0, math.tau); _fi(ctx, "#FACC15", 3.4)
        ctx.restore()
    sc_s = 0.7 + 0.35 * math.sin(t * 6.5)
    _star(ctx, 22, -26, 8.0 * sc_s, 3.0 * sc_s, 4); _fi(ctx, "#FFFBEB", 1.8)


def _draw_diamond(ctx: cairo.Context, t: float) -> None:
    ctx.translate(0, math.sin(t * 4.0) * 2.5)
    ctx.new_path()
    ctx.move_to(-22, -22); ctx.line_to(22, -22); ctx.line_to(35, -4)
    ctx.line_to(0, 32); ctx.line_to(-35, -4); ctx.close_path()
    _fi(ctx, "#38BDF8", 3.2)
    ctx.new_path(); ctx.move_to(-14, -22); ctx.line_to(14, -22); ctx.line_to(12, -4); ctx.line_to(-12, -4); ctx.close_path()
    _fi(ctx, "#BAE6FD", 2.2)
    ctx.new_path(); ctx.move_to(-12, -4); ctx.line_to(12, -4); ctx.line_to(0, 32); ctx.close_path()
    _fi(ctx, "#7DD3FC", 2.2)
    ctx.set_source_rgb(*INK); ctx.set_line_width(2.4)
    ctx.move_to(-35, -4); ctx.line_to(35, -4); ctx.stroke()
    sc_s = 0.7 + 0.4 * math.sin(t * 7.5)
    _star(ctx, -25, -24, 7.5 * sc_s, 2.8 * sc_s, 4); _fi(ctx, "#FFFFFF", 1.5)


def _draw_magnifying_glass(ctx: cairo.Context, t: float) -> None:
    ctx.rotate(math.sin(t * 3.2) * 0.10)
    # Handle
    ctx.save(); ctx.rotate(math.radians(45))
    _rrect(ctx, -6, 16, 12, 28, 5); _fi(ctx, "#92400E", 3.0)
    ctx.restore()
    # Rim & glass
    ctx.new_path(); ctx.arc(-6, -6, 24, 0, math.tau); _fi(ctx, "#D97706", 3.2)
    ctx.new_path(); ctx.arc(-6, -6, 18, 0, math.tau); _fi(ctx, "#BAE6FD", 2.6)
    ctx.set_source_rgba(1, 1, 1, 0.78); ctx.set_line_width(4.5)
    ctx.arc(-6, -6, 12, math.pi * 1.08, math.pi * 1.48); ctx.stroke()


def _draw_warning(ctx: cairo.Context, t: float) -> None:
    sc = 1.0 + 0.05 * math.sin(t * 9.0)
    ctx.scale(sc, sc)
    ctx.new_path()
    ctx.move_to(0, -34); ctx.line_to(35, 28); ctx.line_to(-35, 28); ctx.close_path()
    _fi(ctx, "#FACC15", 3.8)
    _rrect(ctx, -4.5, -14, 9, 22, 4); _fi(ctx, "#141821", 1.5)
    ctx.new_path(); ctx.arc(0, 17, 5.2, 0, math.tau); _fi(ctx, "#141821", 1.5)


def _draw_radiation(ctx: cairo.Context, t: float) -> None:
    ctx.new_path(); ctx.arc(0, 0, 35, 0, math.tau); _fi(ctx, "#FACC15", 3.6)
    ctx.save(); ctx.rotate(t * 0.8)
    for k in range(3):
        a0 = k * (math.tau / 3.0) - math.pi / 6
        ctx.new_path()
        ctx.arc(0, 0, 27, a0, a0 + math.pi / 3)
        ctx.arc_negative(0, 0, 9, a0 + math.pi / 3, a0)
        ctx.close_path()
        ctx.set_source_rgb(*INK); ctx.fill()
    ctx.new_path(); ctx.arc(0, 0, 6.2, 0, math.tau); _fi(ctx, "#141821", 1.5)
    ctx.restore()


def _draw_missile(ctx: cairo.Context, t: float) -> None:
    ctx.rotate(math.radians(-42.0))
    ctx.translate(math.sin(t * 20.0) * 1.2, 0)
    fl = 1.0 + 0.3 * math.sin(t * 22.0)
    ctx.new_path(); ctx.move_to(-34, -7); ctx.line_to(-34 - 16 * fl, 0); ctx.line_to(-34, 7); ctx.close_path()
    _fi(ctx, "#F97316", 2.4)
    # Tail fins
    ctx.new_path(); ctx.move_to(-22, -9); ctx.line_to(-35, -20); ctx.line_to(-34, -8); ctx.close_path(); _fi(ctx, "#DC2626", 2.6)
    ctx.new_path(); ctx.move_to(-22, 9); ctx.line_to(-35, 20); ctx.line_to(-34, 8); ctx.close_path(); _fi(ctx, "#DC2626", 2.6)
    # Body
    ctx.new_path()
    ctx.move_to(-32, -10); ctx.line_to(14, -10); ctx.curve_to(28, -10, 36, 0, 36, 0)
    ctx.curve_to(36, 0, 28, 10, 14, 10); ctx.line_to(-32, 10); ctx.close_path()
    _fi(ctx, "#64748B", 3.0)
    # Warhead nose
    ctx.new_path(); ctx.move_to(12, -10); ctx.curve_to(26, -10, 36, 0, 36, 0); ctx.curve_to(36, 0, 26, 10, 12, 10); ctx.close_path()
    _fi(ctx, "#DC2626", 2.8)


def _draw_compass(ctx: cairo.Context, t: float) -> None:
    ctx.new_path(); ctx.arc(0, 0, 35, 0, math.tau); _fi(ctx, "#D97706", 3.2)
    ctx.new_path(); ctx.arc(0, 0, 28, 0, math.tau); _fi(ctx, "#FEF3C7", 2.6)
    for k in range(8):
        ang = k * math.pi / 4
        ctx.set_source_rgb(*INK); ctx.set_line_width(2.2)
        ctx.move_to(math.cos(ang) * 20, math.sin(ang) * 20); ctx.line_to(math.cos(ang) * 26, math.sin(ang) * 26); ctx.stroke()
    ctx.save(); ctx.rotate(math.sin(t * 3.5) * 0.45 - 0.35)
    ctx.new_path(); ctx.move_to(0, -21); ctx.line_to(6.5, 0); ctx.line_to(-6.5, 0); ctx.close_path(); _fi(ctx, "#DC2626", 2.2)
    ctx.new_path(); ctx.move_to(0, 21); ctx.line_to(6.5, 0); ctx.line_to(-6.5, 0); ctx.close_path(); _fi(ctx, "#1E293B", 2.2)
    ctx.new_path(); ctx.arc(0, 0, 4.2, 0, math.tau); _fi(ctx, "#F5BE38", 1.8)
    ctx.restore()


def _draw_padlock(ctx: cairo.Context, t: float) -> None:
    sh = math.sin(t * 8.0) * 0.04
    ctx.rotate(sh)
    ctx.set_source_rgb(*INK); ctx.set_line_width(13.0)
    ctx.arc(0, -14, 15, math.pi, 0); ctx.stroke()
    ctx.set_source_rgb(*hex2rgb("#CBD5E1")); ctx.set_line_width(7.0)
    ctx.arc(0, -14, 15, math.pi, 0); ctx.stroke()
    _rrect(ctx, -26, -12, 52, 42, 9); _fi(ctx, "#F5BE38", 3.2)
    ctx.new_path(); ctx.arc(0, 4, 6.2, 0, math.tau); _fi(ctx, "#141821", 1.5)
    _rrect(ctx, -3, 7, 6, 12, 2); _fi(ctx, "#141821", 1.5)


def _draw_graduation_cap(ctx: cairo.Context, t: float) -> None:
    ctx.rotate(math.sin(t * 3.5) * 0.05)
    # Cap skull base
    ctx.new_path(); ctx.move_to(-20, -2); ctx.line_to(20, -2); ctx.line_to(18, 18); ctx.curve_to(6, 25, -6, 25, -18, 18); ctx.close_path()
    _fi(ctx, "#1E293B", 3.0)
    # Diamond mortarboard
    ctx.new_path(); ctx.move_to(-38, -8); ctx.line_to(0, -26); ctx.line_to(38, -8); ctx.line_to(0, 10); ctx.close_path()
    _fi(ctx, "#0F172A", 3.2)
    # Swaying gold tassel
    sw = math.sin(t * 6.0) * 5.0
    ctx.set_source_rgb(*hex2rgb("#F5BE38")); ctx.set_line_width(3.6)
    ctx.move_to(0, -8); ctx.line_to(28 + sw * 0.3, -4); ctx.line_to(30 + sw, 18); ctx.stroke()
    ctx.new_path(); ctx.arc(30 + sw, 20, 4.8, 0, math.tau); _fi(ctx, "#F5BE38", 2.0)


def _draw_atom(ctx: cairo.Context, t: float) -> None:
    # 3 tilted orbital rings with animated glowing electrons
    for idx, ang_d in enumerate((0, 60, 120)):
        ctx.save(); ctx.rotate(math.radians(ang_d))
        ctx.save(); ctx.scale(1.0, 0.38)
        ctx.set_source_rgb(*hex2rgb("#38BDF8")); ctx.set_line_width(4.2)
        ctx.arc(0, 0, 34, 0, math.tau); ctx.stroke()
        ctx.restore()
        ph = t * 3.4 + idx * 2.1
        ex, ey = math.cos(ph) * 34.0, math.sin(ph) * 13.0
        ctx.new_path(); ctx.arc(ex, ey, 5.2, 0, math.tau); _fi(ctx, "#FFD44C", 2.0)
        ctx.restore()
    ctx.new_path(); ctx.arc(0, 0, 9.5, 0, math.tau); _fi(ctx, "#EF4444", 2.8)
    ctx.set_source_rgba(1, 1, 1, 0.65); ctx.arc(-2.5, -2.5, 2.8, 0, math.tau); ctx.fill()


def _draw_palette_brush(ctx: cairo.Context, t: float) -> None:
    ctx.new_path()
    ctx.arc(0, 2, 31, 0.25, math.tau - 0.55)
    ctx.curve_to(22, -6, 12, 6, 30, 8); ctx.close_path()
    _fi(ctx, "#E3B882", 3.2)
    # Paint dabs
    for px, py, col in ((-16, -10, "#EF4444"), (-2, -18, "#FACC15"), (13, -12, "#22C55E"), (-17, 7, "#3B82F6"), (-2, 17, "#A855F7")):
        ctx.new_path(); ctx.arc(px, py, 5.6, 0, math.tau); _fi(ctx, col, 2.0)
    # Tilted paintbrush sweeping gently
    ctx.save(); ctx.translate(16, -4); ctx.rotate(-0.6 + math.sin(t * 4.0) * 0.12)
    _rrect(ctx, -3, -24, 6, 42, 3); _fi(ctx, "#92400E", 2.4)
    ctx.new_path(); ctx.move_to(-4.5, -24); ctx.line_to(4.5, -24); ctx.line_to(0, -37); ctx.close_path(); _fi(ctx, "#38BDF8", 2.2)
    ctx.restore()


def _draw_books_stack(ctx: cairo.Context, t: float) -> None:
    for yy, col, shift in ((18, "#1D4ED8", -2), (3, "#DC2626", 3), (-12, "#15803D", -1)):
        _rrect(ctx, -30 + shift, yy, 60, 14, 4); _fi(ctx, col, 2.8)
        ctx.set_source_rgb(*hex2rgb("#FEF3C7"))
        ctx.rectangle(-24 + shift, yy + 3, 46, 8); ctx.fill()
        ctx.set_source_rgb(*hex2rgb(col)); ctx.rectangle(-26 + shift, yy + 2, 10, 10); ctx.fill()


def _draw_lightbulb(ctx: cairo.Context, t: float) -> None:
    glow = 0.72 + 0.28 * math.sin(t * 6.0)
    ctx.set_source_rgba(1.0, 0.85, 0.25, 0.35 * glow)
    ctx.arc(0, -8, 36, 0, math.tau); ctx.fill()
    # Rays
    ctx.set_source_rgb(*hex2rgb("#F5BE38")); ctx.set_line_width(3.8)
    for k in range(7):
        ang = -math.pi * 1.15 + k * (math.pi * 1.3 / 6)
        ctx.move_to(math.cos(ang) * 28, -8 + math.sin(ang) * 28)
        ctx.line_to(math.cos(ang) * (34 + glow * 4), -8 + math.sin(ang) * (34 + glow * 4)); ctx.stroke()
    # Screw base
    _rrect(ctx, -10, 14, 20, 15, 4); _fi(ctx, "#64748B", 2.8)
    # Glass bulb
    ctx.new_path(); ctx.arc(0, -8, 22, math.pi * 0.78, math.pi * 2.22)
    ctx.line_to(10, 15); ctx.line_to(-10, 15); ctx.close_path()
    _fi(ctx, "#FEF08A", 3.2)
    ctx.set_source_rgb(*hex2rgb("#D97706")); ctx.set_line_width(2.6)
    ctx.move_to(-5, 12); ctx.line_to(-4, -3); ctx.line_to(0, 1); ctx.line_to(4, -3); ctx.line_to(5, 12); ctx.stroke()


def _draw_airplane(ctx: cairo.Context, t: float) -> None:
    ctx.translate(0, math.sin(t * 4.5) * 3.0)
    ctx.rotate(math.radians(-28.0))
    # Main wings
    ctx.new_path(); ctx.move_to(-6, -4); ctx.line_to(-16, -34); ctx.line_to(-4, -34); ctx.line_to(12, -4); ctx.close_path(); _fi(ctx, "#94A3B8", 2.8)
    ctx.new_path(); ctx.move_to(-6, 4); ctx.line_to(-16, 34); ctx.line_to(-4, 34); ctx.line_to(12, 4); ctx.close_path(); _fi(ctx, "#94A3B8", 2.8)
    # Tail wings
    ctx.new_path(); ctx.move_to(-26, -3); ctx.line_to(-34, -14); ctx.line_to(-25, -14); ctx.line_to(-19, -3); ctx.close_path(); _fi(ctx, "#DC2626", 2.4)
    ctx.new_path(); ctx.move_to(-26, 3); ctx.line_to(-34, 14); ctx.line_to(-25, 14); ctx.line_to(-19, 3); ctx.close_path(); _fi(ctx, "#DC2626", 2.4)
    # Fuselage
    ctx.new_path()
    ctx.move_to(-32, -5); ctx.line_to(22, -6); ctx.curve_to(34, -5, 38, 0, 38, 0)
    ctx.curve_to(38, 0, 34, 5, 22, 6); ctx.line_to(-32, 5); ctx.close_path()
    _fi(ctx, "#F8FAFC", 3.0)
    ctx.new_path(); ctx.arc(24, 0, 3.8, -1.2, 1.2); _fi(ctx, "#38BDF8", 1.8)


def _draw_palm_tree(ctx: cairo.Context, t: float) -> None:
    sw = math.sin(t * 2.8) * 0.08
    # Golden sun behind
    ctx.new_path(); ctx.arc(16, -18, 14, 0, math.tau); _fi(ctx, "#FACC15", 2.4)
    # Curved trunk
    ctx.set_source_rgb(*INK); ctx.set_line_width(13.0)
    ctx.move_to(-8, 32); ctx.curve_to(-10, 10, -2, -4, 2, -16); ctx.stroke()
    ctx.set_source_rgb(*hex2rgb("#B45309")); ctx.set_line_width(8.0)
    ctx.move_to(-8, 32); ctx.curve_to(-10, 10, -2, -4, 2, -16); ctx.stroke()
    # Swaying palm fronds
    ctx.save(); ctx.translate(2, -16); ctx.rotate(sw)
    for ang_d in (-150, -110, -40, 10, 165):
        ctx.save(); ctx.rotate(math.radians(ang_d))
        ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(14, -10, 26, -6, 32, 4); ctx.curve_to(20, 4, 10, 4, 0, 0); ctx.close_path()
        _fi(ctx, "#16A34A", 2.4)
        ctx.restore()
    ctx.restore()
    # Sand island mound
    ctx.new_path(); ctx.arc(-4, 34, 26, math.pi, 2 * math.pi); ctx.close_path(); _fi(ctx, "#FDE68A", 2.6)


def _draw_christmas_tree(ctx: cairo.Context, t: float) -> None:
    _rrect(ctx, -7, 20, 14, 14, 2.5); _fi(ctx, "#92400E", 2.6)
    for y_top, half_w, h_t in ((-2, 31, 24), (-16, 25, 22), (-29, 18, 19)):
        ctx.new_path(); ctx.move_to(0, y_top); ctx.line_to(half_w, y_top + h_t); ctx.line_to(-half_w, y_top + h_t); ctx.close_path()
        _fi(ctx, "#15803D", 3.0)
    # Twinkling ornaments
    cols = ("#EF4444", "#FACC15", "#38BDF8", "#F472B6")
    for idx, (ox, oy) in enumerate(((-12, 14), (10, 16), (-6, 2), (9, -1), (0, -12))):
        tw = 1.0 + 0.18 * math.sin(t * 7.0 + idx)
        ctx.new_path(); ctx.arc(ox, oy, 4.2 * tw, 0, math.tau); _fi(ctx, cols[idx % len(cols)], 1.8)
    _star(ctx, 0, -31, 10.5, 4.6); _fi(ctx, "#FFD44C", 2.2)


def _draw_snowflake(ctx: cairo.Context, t: float) -> None:
    ctx.rotate(t * 0.55)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for col, lw in ((INK, 10.0), (hex2rgb("#38BDF8"), 6.2), (hex2rgb("#E0F2FE"), 2.8)):
        ctx.set_source_rgb(*col); ctx.set_line_width(lw)
        for k in range(6):
            ang = k * math.pi / 3.0
            dx, dy = math.cos(ang), math.sin(ang)
            ctx.move_to(0, 0); ctx.line_to(dx * 33, dy * 33)
            # Side crystal branches
            for d in (15, 24):
                bx, by = dx * d, dy * d
                for s in (-1, 1):
                    a2 = ang + s * 0.72
                    ctx.move_to(bx, by); ctx.line_to(bx + math.cos(a2) * 9.0, by + math.sin(a2) * 9.0)
        ctx.stroke()


def _draw_bbq_grill(ctx: cairo.Context, t: float) -> None:
    # Rising wavy smoke ribbons + puffs (visible against cream sticker backing!)
    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for si, sx0 in enumerate((-15, 0, 15)):
        ph = (t * 0.85 + si * 0.33) % 1.0
        wave = math.sin(t * 5.0 + si * 2.1) * 3.5
        ctx.set_source_rgba(0.42, 0.49, 0.58, 0.75)
        ctx.set_line_width(3.0)
        ctx.move_to(sx0, -17)
        ctx.curve_to(sx0 - 5 + wave, -24, sx0 + 5 - wave, -30, sx0 + wave * 0.6, -37)
        ctx.stroke()
        py = -19 - ph * 19
        ctx.set_source_rgba(0.75, 0.81, 0.88, (1.0 - ph) * 0.82)
        ctx.arc(sx0 + wave * 0.5, py, 3.6 + ph * 3.2, 0, math.tau); ctx.fill()
    ctx.restore()
    # Legs
    ctx.set_source_rgb(*INK); ctx.set_line_width(4.8)
    ctx.move_to(-16, 12); ctx.line_to(-22, 32); ctx.move_to(16, 12); ctx.line_to(22, 32); ctx.stroke()
    # Kettle bowl
    ctx.new_path(); ctx.arc(0, -4, 28, 0, math.pi); ctx.close_path(); _fi(ctx, "#DC2626", 3.2)
    # Grill grate + sizzling meat/sausages
    _rrect(ctx, -29, -8, 58, 6, 3); _fi(ctx, "#334155", 2.4)
    _rrect(ctx, -20, -14, 18, 7, 3.5); _fi(ctx, "#9A3412", 2.2)
    _rrect(ctx, 3, -14, 17, 7, 3.5); _fi(ctx, "#B45309", 2.2)


def _draw_fire_flame(ctx: cairo.Context, t: float) -> None:
    fl = 1.0 + 0.08 * math.sin(t * 14.0)
    ctx.scale(1.0 / fl, fl)
    ctx.new_path()
    ctx.move_to(0, -36)
    ctx.curve_to(22, -16, 30, 8, 22, 24)
    ctx.curve_to(14, 34, -14, 34, -22, 24)
    ctx.curve_to(-32, 8, -20, -10, -8, -18)
    ctx.curve_to(-10, -6, -4, -4, 0, -36); ctx.close_path()
    _fi(ctx, "#F97316", 3.2)
    ctx.new_path()
    ctx.move_to(0, -12)
    ctx.curve_to(14, 2, 16, 18, 8, 26)
    ctx.curve_to(2, 30, -6, 30, -10, 24)
    ctx.curve_to(-16, 14, -8, 2, 0, -12); ctx.close_path()
    _fi(ctx, "#FDE047", 2.4)


_DRAWERS = {
    "trophy": _draw_trophy,
    "crown": _draw_crown,
    "rocket": _draw_rocket,
    "chart_up": _draw_chart_up,
    "chart_down": _draw_chart_down,
    "coin_stack": _draw_coin_stack,
    "diamond": _draw_diamond,
    "magnifying_glass": _draw_magnifying_glass,
    "warning": _draw_warning,
    "radiation": _draw_radiation,
    "missile": _draw_missile,
    "compass": _draw_compass,
    "padlock": _draw_padlock,
    "graduation_cap": _draw_graduation_cap,
    "atom": _draw_atom,
    "palette_brush": _draw_palette_brush,
    "books_stack": _draw_books_stack,
    "lightbulb": _draw_lightbulb,
    "airplane": _draw_airplane,
    "palm_tree": _draw_palm_tree,
    "christmas_tree": _draw_christmas_tree,
    "snowflake": _draw_snowflake,
    "bbq_grill": _draw_bbq_grill,
    "fire_flame": _draw_fire_flame,
}


def draw(
    ctx: cairo.Context,
    name: str,
    x: float,
    y: float,
    size: float = 128.0,
    t: float = 0.0,
    pop_p: float = 1.0,
    alpha: float = 1.0,
    sticker: bool = True,
    bg_hex: str = "#F9F6EE",
    rotation_deg: float = 0.0,
) -> None:
    """Renders any of the 24 studio editorial illustrations centered at `(x, y)`."""
    if alpha <= 0.01 or pop_p <= 0.01 or size <= 2.0:
        return
    fn = _DRAWERS.get((name or "").strip().lower(), _draw_lightbulb)
    pop_sx, pop_sy = E.squash_stretch(pop_p, strength=0.28) if pop_p < 0.999 else (1.0, 1.0)
    sc = size / 120.0

    ctx.save()
    ctx.translate(x, y)
    if abs(rotation_deg) > 0.01:
        ctx.rotate(math.radians(rotation_deg))
    ctx.scale(sc * pop_sx, sc * pop_sy)
    ctx.push_group()
    if sticker:
        _sticker_backing(ctx, r=54.0, bg_hex=bg_hex)
    fn(ctx, t)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()
