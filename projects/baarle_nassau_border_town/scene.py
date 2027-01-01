"""Slot 1 (2027-01-01): 거실은 네덜란드, 화장실은 벨기에? 집을 가로지른 국경 마을 (Baarle-Nassau / Baarle-Hertog).

Style (docs/STYLE_GUIDE.md — Clean 2.8D Editorial Map Documentary Standard):
- World-locked European mainland NL & BE national flags (`fr.fill_flag`) + live satellite map.
- Verified real Wikimedia Commons documentary photos (`baarle_house.jpg`, `baarle_street.jpg`)
  and official Public Domain enclave cartography (`baarle_enclave_map.svg`) — zero AI/wrong stand-ins.
- Interactive architectural floorplan animation showing the real "Front Door Rule" (voordeurregel)
  and animated COVID-19 lockdown caution-tape split over the real Zeeman border storefront.
- Strict horizontal centering on `BR.SAFE_CENTER_X = 540px` and Safe Zone (`x: 62-920, y: 275-1460`).
- Zero neon glow / zero graph top-pills or sub-labels / auto-rendered boxless Gmarket Sans Bold subtitles.
"""
from __future__ import annotations

import math
import os

import cairo

from engine import assets as A
from engine import brand as BR
from engine import canvas as CV
from engine import ease as E
from engine import geo, timing, typography
from engine.camera import CameraPath, View

W, H, FPS = 1080, 1920, 30
TILE_PROVIDER = "s2"
ATTRIBUTION = True
MAX_LEVEL = 9

HERE = os.path.dirname(os.path.abspath(__file__))
PDIR = HERE
CX = float(BR.SAFE_CENTER_X)  # 540.0 strict optical center

VO_OFFSET = 0.0
WDS = timing.Words(os.path.join(HERE, "vo", "words.json"), offset=VO_OFFSET)
VO = [("vo/voice.wav", VO_OFFSET)]
MUSIC = ("signature", -12.5)
DURATION = 40.20  # Last word ends 38.32s + 1.88s clean visual tail


def _at(word: str, fallback: float, n: int = 1) -> float:
    try:
        return float(WDS.at(word, n=n))
    except Exception:
        return fallback


def _lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def _clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def _fade_window(t: float, t0: float, t1: float, fin: float = 0.28, fout: float = 0.28) -> float:
    if t < t0 or t > t1:
        return 0.0
    a_in = E.out_cubic((t - t0) / max(0.01, fin)) if (t - t0) < fin else 1.0
    a_out = E.out_cubic((t1 - t) / max(0.01, fout)) if (t1 - t) < fout else 1.0
    return _clamp01(min(a_in, a_out))


# Exact faster-whisper word anchors
T_HOOK_END = 4.55
T_BAARLE = _at("바를러는", 5.54)
T_BE_22 = _at("22조각이나", 7.88)
T_COUNTER = _at("심지어", 10.30)
T_NL_7 = _at("7조각", 12.20)
T_HOUSE = _at("그래서", 13.92)
T_CROSS_LINE = _at("국경선이", 15.30)
T_TAX = _at("세금은", 17.98)
T_DOOR_RULE = _at("현관문이", 18.36)
T_MOVE_DOOR = _at("문을", 20.42)
T_CHANGE = _at("바꾼", 22.18)
T_COVID = _at("근데", 23.56)
T_COVID_WORD = _at("코로나", 25.02)
T_BE_CLOSE = _at("벨기에만", 26.22)
T_HALF = _at("절반을", 29.48)
T_TAPE = _at("테이프로", 30.28)
T_NL_OPEN = _at("쪽에서만", 31.78) - 0.72  # 31.06s ("네덜란드 쪽에서만")
T_CTA = _at("여러분", 33.42)

# 3-in-1 Hook metadata (QA Gate #2)
HOOK_KICKER = "집 바닥 가로지른 국경선"
HOOK_LINES = ("거실은 네덜란드,", "화장실은 벨기에?!")

# Boxless Gmarket Sans Bold kinetic subtitles (auto-rendered by engine/render.py)
SUBTITLES = WDS.build_subtitles(max_words=4, max_chars=13)
HIGHLIGHTS = {
    "네덜란드인데,": BR.GOLD_RGBA,
    "벨기에인": BR.CRIMSON_RGBA,
    "바를러는": BR.GOLD_RGBA,
    "22조각이나": BR.CRIMSON_RGBA,
    "7조각": BR.GOLD_RGBA,
    "국경선이": BR.CRIMSON_RGBA,
    "현관문이": BR.GOLD_RGBA,
    "문을": BR.GOLD_RGBA,
    "옮겨": BR.CRIMSON_RGBA,
    "바꾼": BR.CRIMSON_RGBA,
    "코로나": BR.CRIMSON_RGBA,
    "벨기에만": BR.CRIMSON_RGBA,
    "절반을": BR.CRIMSON_RGBA,
    "테이프로": BR.GOLD_RGBA,
    "네덜란드": BR.GOLD_RGBA,
    "현관문": BR.GOLD_RGBA,
    "옮기시겠어요?": BR.CRIMSON_RGBA,
}

# 1 verified text-free GIPHY reaction meme (Tom Holland squinting in disbelief: 1.55s = 3.9% <= 20%)
MEME_AT = round(T_CHANGE - 0.35, 2)  # 21.83s
MEME_DUR = 1.55
MEMES = [
    {
        "src": os.path.join(HERE, "assets", "memes", "tom_confused.mp4"),
        "at": MEME_AT,
        "duration": MEME_DUR,
        "mode": "pip",
        "y": 420.0,
        "width": 460,
        "height": 320,
        "top_text": "세금 아끼려고 문 공사?!",
        "sfx": [("what", 0.0), ("vine_boom", 0.14)],
    }
]

# Beat-synced 108 BPM SFX cues
SFX = [
    (0.02, "boom", {"gain": 0.46}),
    (timing.snap_to_beat(1.12, 108.0), "vine_boom", {"gain": 0.38}),
    (timing.snap_to_beat(T_HOOK_END, 108.0), "whoosh", {"dur": 0.72, "gain": 0.44}),
    (timing.snap_to_beat(T_BE_22, 108.0), "pop", {"gain": 0.42}),
    (timing.snap_to_beat(T_COUNTER, 108.0), "whoosh", {"dur": 0.65, "gain": 0.44}),
    (timing.snap_to_beat(T_NL_7, 108.0), "ding", {"gain": 0.48}),
    (timing.snap_to_beat(T_HOUSE, 108.0), "paper_flip", {"gain": 0.44}),
    (timing.snap_to_beat(T_CROSS_LINE, 108.0), "pop", {"gain": 0.38}),
    (timing.snap_to_beat(T_TAX, 108.0), "whoosh", {"dur": 0.62, "gain": 0.42}),
    (timing.snap_to_beat(T_MOVE_DOOR, 108.0), "ding", {"gain": 0.50}),
    (timing.snap_to_beat(T_COVID, 108.0), "riser", {"dur": 0.70, "gain": 0.40}),
    (timing.snap_to_beat(T_COVID_WORD + 0.35, 108.0), "boom", {"gain": 0.46}),
    (timing.snap_to_beat(T_HALF, 108.0), "vine_boom", {"gain": 0.44}),
    (timing.snap_to_beat(T_NL_OPEN, 108.0), "ding", {"gain": 0.44}),
    (timing.snap_to_beat(T_CTA, 108.0), "paper_flip", {"gain": 0.40}),
    (timing.snap_to_beat(T_CTA + 0.20, 108.0), "ding", {"gain": 0.42}),
]

# Geographic coordinates: Baarle-Nassau / Baarle-Hertog sits on the NL–BE border
BAARLE_LL = (4.929, 51.442)
NL_LABEL_LL = (5.42, 52.42)
BE_LABEL_LL = (4.85, 50.32)

# Camera Views — smooth editorial map progression centered on Benelux & Baarle
V_BENELUX = View.at(4.95, 51.55, 7.2, pitch=14.0, bearing=0.0)
V_ZOOM_MID = View.at(4.929, 51.442, 2.8, pitch=18.0, bearing=-4.0)
V_ZOOM_CLOSE = View.at(4.929, 51.442, 1.05, pitch=20.0, bearing=3.0)
V_ZOOM_TOWN = View.at(4.929, 51.442, 0.62, pitch=16.0, bearing=-2.0)
V_CTA = View.at(4.95, 51.48, 6.6, pitch=12.0, bearing=0.0)

CAM = (
    CameraPath(V_BENELUX)
    .drift(0.00, T_HOOK_END, zoom=0.92)
    .fly(T_HOOK_END, T_HOOK_END + 1.10, V_ZOOM_MID, rho=1.18)
    .drift(T_HOOK_END + 1.10, T_COUNTER, zoom=0.95)
    .fly(T_COUNTER, T_COUNTER + 1.10, V_ZOOM_CLOSE, rho=1.16)
    .drift(T_COUNTER + 1.10, T_HOUSE, zoom=0.95)
    .fly(T_HOUSE, T_HOUSE + 0.90, V_ZOOM_TOWN, rho=1.15)
    .drift(T_HOUSE + 0.90, T_COVID, zoom=0.97)
    .fly(T_COVID, T_COVID + 0.90, V_ZOOM_CLOSE.tilted(18.0, 2.0), rho=1.15)
    .drift(T_COVID + 0.90, T_CTA - 0.50, zoom=1.04)
    .fly(T_CTA - 0.50, T_CTA + 0.70, V_CTA, rho=1.18)
    .drift(T_CTA + 0.70, DURATION, zoom=1.05)
    .punch(0.05, 0.24, 0.95)
    .punch(T_BE_22, 0.22, 0.96)
    .punch(T_NL_7, 0.22, 0.96)
    .punch(T_HALF, 0.26, 0.94)
)


def camera(t: float) -> View:
    return CAM(t)


# Gate #8 framing checks (strictly inside Shorts Safe Zone across every beat)
FRAME_CHECKS = [
    (1.2, [("바를러", *BAARLE_LL)]),
    (7.5, [("바를러", *BAARLE_LL)]),
    (11.8, [("바를러", *BAARLE_LL)]),
    (15.5, [("바를러", *BAARLE_LL)]),
    (20.5, [("바를러", *BAARLE_LL)]),
    (28.5, [("바를러", *BAARLE_LL)]),
    (36.0, [("바를러", *BAARLE_LL)]),
]

# Lazy-loaded European mainland polygons + documentary assets
_GEO_CACHE: dict[str, geo.Shape] = {}
_SURF_CACHE: dict[str, cairo.ImageSurface] = {}


def _europe_mainland(iso3: str) -> geo.Shape:
    if iso3 in _GEO_CACHE:
        return _GEO_CACHE[iso3]
    shp = geo.country(iso3)
    # Exclude overseas Caribbean territories (e.g., BES islands for NLD)
    kept = []
    for ring in shp.rings:
        if len(ring) < 3:
            continue
        mean_lon = sum(float(p[0]) for p in ring) / len(ring)
        mean_lat = sum(float(p[1]) for p in ring) / len(ring)
        if mean_lon > 0.0 and mean_lat > 45.0:
            kept.append(ring)
    out = geo.Shape(kept if kept else shp.rings, name=shp.name)
    _GEO_CACHE[iso3] = out
    return out


def setup() -> dict:
    return {
        "nl": _europe_mainland("NLD"),
        "be": _europe_mainland("BEL"),
    }


def _asset(name: str, max_size: int = 1000) -> cairo.ImageSurface:
    key = f"{name}:{max_size}"
    if key not in _SURF_CACHE:
        p = os.path.join(HERE, "assets", "cutouts", name)
        _SURF_CACHE[key] = A.load_asset_surface(p, max_size=max_size, sticker=False)
    return _SURF_CACHE[key]


def _rgba(rgba_255: tuple[int, int, int, int], alpha_mul: float = 1.0) -> tuple[float, float, float, float]:
    return (
        rgba_255[0] / 255.0,
        rgba_255[1] / 255.0,
        rgba_255[2] / 255.0,
        (rgba_255[3] / 255.0) * alpha_mul,
    )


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
    y: float = 328.0,
    accent: str = BR.GOLD,
    alpha: float = 1.0,
    scale: float = 1.0,
) -> None:
    """Clean centered editorial beat headline (no cluttered pill badges)."""
    if alpha <= 0.01 or scale <= 0.01 or not title:
        return
    ctx.save()
    ctx.translate(CX, y)
    ctx.scale(scale, scale)
    ctx.push_group()

    fsize = typography.fit_font_size(title, "gmarket_bold", max_width=760.0, start_size=58, min_size=34)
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
    # Crisp editorial accent rule centered underneath
    rule_w = min(680.0, max(180.0, tw * 0.82))
    _rounded_rect(ctx, -rule_w * 0.5, fsize * 0.58 + 8.0, rule_w, 6.0, 3.0)
    ctx.set_source_rgb(*CV.hex2rgb(accent))
    ctx.fill()

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def _draw_photo_card(
    ctx: cairo.Context,
    surf: cairo.ImageSurface,
    cx: float,
    cy: float,
    card_w: float,
    card_h: float,
    zoom: float = 1.0,
    focus_fx: float = 0.5,
    focus_fy: float = 0.5,
    alpha: float = 1.0,
    scale: float = 1.0,
    bg_hex: str | None = None,
    contain: bool = False,
    footer_bar: tuple[str, str] | None = None,
) -> tuple[float, float, float, float]:
    """Draws a crisp archival-cream framed photo/map card centered on `cx, cy`.

    Returns `(inner_x, inner_y, inner_w, inner_h)` in canvas coordinates for synchronized overlays.
    """
    if alpha <= 0.01 or scale <= 0.01:
        return (cx - card_w * 0.5, cy - card_h * 0.5, card_w, card_h)

    pad = 14.0
    foot_h = 54.0 if footer_bar else 0.0
    inner_w = card_w - pad * 2
    inner_h = card_h - pad * 2 - foot_h

    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)
    ctx.push_group()

    x0, y0 = -card_w * 0.5, -card_h * 0.5

    # Soft multi-pass archival drop shadow (zero neon glow)
    for off, sh_a in ((18.0, 0.16), (9.0, 0.28)):
        _rounded_rect(ctx, x0, y0 + off, card_w, card_h, 18.0)
        ctx.set_source_rgba(0.03, 0.05, 0.09, sh_a)
        ctx.fill()

    # Archival cream mat frame
    _rounded_rect(ctx, x0, y0, card_w, card_h, 18.0)
    ctx.set_source_rgb(*CV.hex2rgb(BR.CREAM))
    ctx.fill_preserve()
    ctx.set_source_rgb(*CV.hex2rgb(BR.INK))
    ctx.set_line_width(3.6)
    ctx.stroke()

    # Clipped media window
    ix = x0 + pad
    iy = y0 + pad
    ctx.save()
    _rounded_rect(ctx, ix, iy, inner_w, inner_h, 10.0)
    ctx.clip()

    if bg_hex:
        ctx.set_source_rgb(*CV.hex2rgb(bg_hex))
        ctx.rectangle(ix, iy, inner_w, inner_h)
        ctx.fill()

    sw, sh = float(surf.get_width()), float(surf.get_height())
    base_scale = min(inner_w / sw, inner_h / sh) if contain else max(inner_w / sw, inner_h / sh)
    eff_scale = base_scale * zoom
    draw_w = sw * eff_scale
    draw_h = sh * eff_scale

    # Anchor focus_fx/focus_fy to center of window, clamped cleanly to avoid blank margins when covering
    dx = ix + inner_w * 0.5 - focus_fx * draw_w
    dy = iy + inner_h * 0.5 - focus_fy * draw_h
    if not contain:
        dx = min(ix, max(ix + inner_w - draw_w, dx))
        dy = min(iy, max(iy + inner_h - draw_h, dy))

    ctx.save()
    ctx.translate(dx, dy)
    ctx.scale(eff_scale, eff_scale)
    ctx.set_source_surface(surf, 0, 0)
    ctx.get_source().set_filter(cairo.FILTER_BILINEAR)
    ctx.paint()
    ctx.restore()

    # Subtle inner border line
    _rounded_rect(ctx, ix, iy, inner_w, inner_h, 10.0)
    ctx.set_source_rgba(0.08, 0.10, 0.14, 0.28)
    ctx.set_line_width(2.0)
    ctx.stroke()
    ctx.restore()

    # Optional clean editorial legend strip in mat footer (e.g. Yellow=BE / White=NL)
    if footer_bar:
        left_txt, right_txt = footer_bar
        fy = iy + inner_h + foot_h * 0.5 + 3.0
        box_sz = 22.0
        gap_box_txt = 12.0
        gap_items = 44.0
        w1 = typography.measure_text_width(left_txt, "gmarket_bold", 24)
        w2 = typography.measure_text_width(right_txt, "gmarket_bold", 24)
        item1_w = box_sz + gap_box_txt + w1
        item2_w = box_sz + gap_box_txt + w2
        total_w = item1_w + gap_items + item2_w
        start_x = -total_w * 0.5

        # Left swatch (Belgium yellow)
        _rounded_rect(ctx, start_x, fy - box_sz * 0.5, box_sz, box_sz, 4.0)
        ctx.set_source_rgb(0.95, 0.85, 0.22)
        ctx.fill_preserve()
        ctx.set_source_rgb(*CV.hex2rgb(BR.INK))
        ctx.set_line_width(2.0)
        ctx.stroke()
        typography.paint_text(
            ctx,
            left_txt,
            start_x + box_sz + gap_box_txt + w1 * 0.5,
            fy,
            anchor="center",
            family="gmarket_bold",
            size=24,
            fill=BR.INK_RGBA,
            shadow_alpha=0,
        )

        # Right swatch (Netherlands white/blue border)
        sw_x2 = start_x + item1_w + gap_items
        _rounded_rect(ctx, sw_x2, fy - box_sz * 0.5, box_sz, box_sz, 4.0)
        ctx.set_source_rgb(1.0, 1.0, 1.0)
        ctx.fill_preserve()
        ctx.set_source_rgb(0.14, 0.34, 0.68)
        ctx.set_line_width(2.5)
        ctx.stroke()
        typography.paint_text(
            ctx,
            right_txt,
            sw_x2 + box_sz + gap_box_txt + w2 * 0.5,
            fy,
            anchor="center",
            family="gmarket_bold",
            size=24,
            fill=BR.INK_RGBA,
            shadow_alpha=0,
        )

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()

    return (cx + ix, cy + iy, inner_w, inner_h)


def _draw_side_country_chips(
    ctx: cairo.Context,
    inner_rect: tuple[float, float, float, float],
    left_label: str,
    right_label: str,
    alpha: float,
) -> None:
    """Draws clean bottom-left / bottom-right country tags strictly inside the photo window."""
    if alpha <= 0.01:
        return
    ix, iy, iw, ih = inner_rect
    chip_w, chip_h = 200.0, 48.0
    cy = iy + ih - 40.0

    for cx_pos, text, bg_hex in (
        (ix + 116.0, left_label, BR.INK),
        (ix + iw - 116.0, right_label, "#1B4A8A"),
    ):
        ctx.save()
        ctx.translate(cx_pos, cy)
        _rounded_rect(ctx, -chip_w * 0.5, -chip_h * 0.5, chip_w, chip_h, 10.0)
        ctx.set_source_rgba(*CV.hex2rgb(bg_hex), 0.90 * alpha)
        ctx.fill_preserve()
        ctx.set_source_rgba(*CV.hex2rgb(BR.CREAM), 0.92 * alpha)
        ctx.set_line_width(2.2)
        ctx.stroke()
        typography.paint_text(
            ctx,
            text,
            0.0,
            1.0,
            anchor="center",
            family="gmarket_bold",
            size=24,
            fill=(255, 255, 255, int(255 * alpha)),
            shadow_alpha=0,
        )
        ctx.restore()


def _draw_floorplan_card(ctx: cairo.Context, t: float, alpha: float, scale: float) -> None:
    """Beat 5 architectural floorplan card illustrating the real Baarle Front-Door Tax Rule.

    Positioned centered at `(CX=540, y=910)` (`w=680, h=420`, top `700`, bottom `1120`) so that
    when the Tom Holland meme PiP appears above at `y=420` (`260..580`), there is >110px clean gap!
    """
    if alpha <= 0.01 or scale <= 0.01:
        return

    card_w, card_h = 680.0, 420.0
    cy = 910.0

    # Door slide animation from Belgium (left) to Netherlands (right) at T_MOVE_DOOR (20.42s)
    move_u = E.in_out_cubic(_clamp01((t - T_MOVE_DOOR) / 1.05))

    ctx.save()
    ctx.translate(CX, cy)
    ctx.scale(scale, scale)
    ctx.push_group()

    x0, y0 = -card_w * 0.5, -card_h * 0.5

    # Soft shadow
    for off, sh_a in ((16.0, 0.16), (8.0, 0.26)):
        _rounded_rect(ctx, x0, y0 + off, card_w, card_h, 18.0)
        ctx.set_source_rgba(0.03, 0.05, 0.09, sh_a)
        ctx.fill()

    # Archival cream base
    _rounded_rect(ctx, x0, y0, card_w, card_h, 18.0)
    ctx.set_source_rgb(*CV.hex2rgb(BR.CREAM))
    ctx.fill_preserve()
    ctx.set_source_rgb(*CV.hex2rgb(BR.INK))
    ctx.set_line_width(3.6)
    ctx.stroke()

    # House blueprint rectangle inside upper portion of card
    hx, hy, hw, hh = -290.0, -172.0, 580.0, 248.0

    # Left half: Belgium (warm golden-amber paper tint)
    ctx.save()
    _rounded_rect(ctx, hx, hy, hw, hh, 10.0)
    ctx.clip()
    ctx.set_source_rgba(0.95, 0.84, 0.34, 0.26)
    ctx.rectangle(hx, hy, hw * 0.5, hh)
    ctx.fill()
    # Right half: Netherlands (cool editorial blue tint)
    ctx.set_source_rgba(0.16, 0.42, 0.78, 0.20)
    ctx.rectangle(0.0, hy, hw * 0.5, hh)
    ctx.fill()

    # Subtle architectural floor grid
    ctx.set_source_rgba(0.08, 0.11, 0.16, 0.07)
    ctx.set_line_width(1.0)
    for gx in range(int(hx), int(hx + hw), 29):
        ctx.move_to(gx, hy)
        ctx.line_to(gx, hy + hh)
    for gy in range(int(hy), int(hy + hh), 28):
        ctx.move_to(hx, gy)
        ctx.line_to(hx + hw, gy)
    ctx.stroke()
    ctx.restore()

    # Thick blueprint outer walls
    _rounded_rect(ctx, hx, hy, hw, hh, 10.0)
    ctx.set_source_rgb(*CV.hex2rgb(BR.INK))
    ctx.set_line_width(6.0)
    ctx.stroke()

    # Room labels on each side of the border
    typography.paint_text(
        ctx,
        "벨기에 (B)",
        -150.0,
        hy + 44.0,
        anchor="center",
        family="gmarket_bold",
        size=30,
        fill=(146, 86, 12, 255),
        shadow_alpha=0,
    )
    typography.paint_text(
        ctx,
        "화장실 · 부엌",
        -150.0,
        hy + 90.0,
        anchor="center",
        family="gmarket_med",
        size=22,
        fill=BR.SLATE_MUTED,
        shadow_alpha=0,
    )

    typography.paint_text(
        ctx,
        "네덜란드 (NL)",
        150.0,
        hy + 44.0,
        anchor="center",
        family="gmarket_bold",
        size=30,
        fill=(24, 70, 140, 255),
        shadow_alpha=0,
    )
    typography.paint_text(
        ctx,
        "거실 · 안방",
        150.0,
        hy + 90.0,
        anchor="center",
        family="gmarket_med",
        size=22,
        fill=BR.SLATE_MUTED,
        shadow_alpha=0,
    )

    # Real Baarle white-and-ink `+ + + +` border slicing vertically down x=0!
    ctx.save()
    ctx.set_source_rgb(*CV.hex2rgb(BR.CRIMSON))
    ctx.set_line_width(3.0)
    ctx.set_dash([8.0, 8.0])
    ctx.move_to(0.0, hy - 14.0)
    ctx.line_to(0.0, hy + hh + 14.0)
    ctx.stroke()
    ctx.restore()

    for cy_plus in (hy + 28.0, hy + 88.0, hy + 148.0, hy + 208.0):
        ctx.save()
        ctx.translate(0.0, cy_plus)
        ctx.set_source_rgb(*CV.hex2rgb(BR.INK))
        ctx.set_line_width(5.0)
        ctx.move_to(-10.0, 0.0)
        ctx.line_to(10.0, 0.0)
        ctx.move_to(0.0, -10.0)
        ctx.line_to(0.0, 10.0)
        ctx.stroke()
        ctx.set_source_rgb(1.0, 1.0, 1.0)
        ctx.set_line_width(2.4)
        ctx.move_to(-8.0, 0.0)
        ctx.line_to(8.0, 0.0)
        ctx.move_to(0.0, -8.0)
        ctx.line_to(0.0, 8.0)
        ctx.stroke()
        ctx.restore()

    # Animated front door sliding along bottom wall from Belgium (-140) to Netherlands (+140)
    door_x = _lerp(-140.0, 140.0, move_u)
    door_y = hy + hh
    door_w = 72.0

    # Ghost outline of old door position once moved
    if move_u > 0.08:
        ctx.save()
        ctx.set_source_rgba(*CV.hex2rgb(BR.CRIMSON), 0.72 * min(1.0, move_u * 1.4))
        ctx.set_line_width(3.2)
        ctx.set_dash([5.0, 5.0])
        ctx.move_to(-140.0, door_y - 34.0)
        ctx.line_to(door_x - 42.0, door_y - 34.0)
        ctx.stroke()
        # Arrowhead pointing right
        ax = door_x - 42.0
        ctx.set_dash([])
        ctx.move_to(ax - 12.0, door_y - 43.0)
        ctx.line_to(ax + 2.0, door_y - 34.0)
        ctx.line_to(ax - 12.0, door_y - 25.0)
        ctx.stroke()
        ctx.restore()

    # Wall gap + bold architectural swinging door
    ctx.set_source_rgb(*CV.hex2rgb(BR.CREAM))
    ctx.rectangle(door_x - door_w * 0.5, door_y - 6.0, door_w, 12.0)
    ctx.fill()

    # Swinging door arc (architectural symbol)
    ctx.save()
    ctx.set_source_rgba(*CV.hex2rgb(BR.CRIMSON), 0.85)
    ctx.set_line_width(3.5)
    ctx.arc(door_x - door_w * 0.5, door_y, door_w, -math.pi * 0.5, 0.0)
    ctx.stroke()
    # Solid door leaf
    ctx.set_source_rgb(*CV.hex2rgb(BR.CRIMSON))
    ctx.set_line_width(7.5)
    ctx.move_to(door_x - door_w * 0.5, door_y)
    ctx.line_to(door_x - door_w * 0.5, door_y - door_w)
    ctx.stroke()
    ctx.restore()

    # Door label pill floating slightly above the door
    _rounded_rect(ctx, door_x - 54.0, door_y - 110.0, 108.0, 34.0, 8.0)
    ctx.set_source_rgb(*CV.hex2rgb(BR.CRIMSON))
    ctx.fill()
    typography.paint_text(
        ctx,
        "현관문",
        door_x,
        door_y - 92.0,
        anchor="center",
        family="gmarket_bold",
        size=22,
        fill=BR.WHITE_RGBA,
        shadow_alpha=0,
    )

    # Bottom status banner inside card flipping cleanly when door crosses x=0
    flipped = move_u >= 0.52
    status_bg = "#1B4A8A" if flipped else "#A8640C"
    status_txt = "문 이동 완료!  →  네덜란드 세금 납부" if flipped else "현관문 위치 = 벨기에  →  벨기에 세금"
    sw, sh = 590.0, 62.0
    sy = 142.0
    _rounded_rect(ctx, -sw * 0.5, sy - sh * 0.5, sw, sh, 12.0)
    ctx.set_source_rgb(*CV.hex2rgb(status_bg))
    ctx.fill_preserve()
    ctx.set_source_rgb(*CV.hex2rgb(BR.INK))
    ctx.set_line_width(2.6)
    ctx.stroke()

    s_size = typography.fit_font_size(status_txt, "gmarket_bold", max_width=sw - 44.0, start_size=28, min_size=20)
    typography.paint_text(
        ctx,
        status_txt,
        0.0,
        sy + 1.0,
        anchor="center",
        family="gmarket_bold",
        size=s_size,
        fill=BR.WHITE_RGBA,
        shadow_alpha=0,
    )

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def _draw_covid_split_overlay(
    ctx: cairo.Context,
    inner_rect: tuple[float, float, float, float],
    t: float,
    card_alpha: float,
) -> None:
    """Animates the COVID-19 half-store lockdown tape over the real Zeeman storefront (`baarle_street.jpg`)."""
    if card_alpha <= 0.01:
        return
    ix, iy, iw, ih = inner_rect
    # In `baarle_street.jpg`, the real BE/NL tricolor border stripe runs vertically near x = 48.5%
    split_x = ix + iw * 0.485
    tape_u = E.out_cubic(_clamp01((t - (T_HALF - 0.15)) / 0.72))
    open_u = E.out_cubic(_clamp01((t - (T_NL_OPEN - 0.18)) / 0.55))

    ctx.save()
    _rounded_rect(ctx, ix, iy, iw, ih, 10.0)
    ctx.clip()

    # Highlight the real border stripe subtly before lockdown hits
    stripe_a = _clamp01((t - (T_BE_CLOSE - 0.2)) / 0.5) * card_alpha
    if stripe_a > 0.01:
        ctx.set_source_rgba(1.0, 0.84, 0.22, 0.75 * stripe_a)
        ctx.set_line_width(4.0)
        ctx.set_dash([10.0, 8.0])
        ctx.move_to(split_x, iy)
        ctx.line_to(split_x, iy + ih)
        ctx.stroke()
        ctx.set_dash([])

    # Left half (Belgium): dark crimson lockdown veil + animated yellow/black caution tape bands!
    if tape_u > 0.01:
        left_w = split_x - ix
        ctx.set_source_rgba(0.12, 0.03, 0.04, 0.58 * tape_u * card_alpha)
        ctx.rectangle(ix, iy, left_w, ih)
        ctx.fill()

        # Two crisp diagonal yellow/black caution tapes sweeping across the Belgian half
        for band_y, angle in ((iy + ih * 0.34, -0.14), (iy + ih * 0.64, 0.12)):
            ctx.save()
            ctx.rectangle(ix, iy, left_w * tape_u, ih)
            ctx.clip()
            ctx.translate(ix + left_w * 0.5, band_y)
            ctx.rotate(angle)
            bw, bh = left_w * 1.45, 44.0
            ctx.set_source_rgba(0.97, 0.78, 0.12, 0.96 * card_alpha)
            ctx.rectangle(-bw * 0.5, -bh * 0.5, bw, bh)
            ctx.fill()
            # Diagonal black hazard stripes
            ctx.set_source_rgba(0.08, 0.09, 0.11, 0.92 * card_alpha)
            stripe_step = 34.0
            sx = -bw * 0.5 - 30.0
            while sx < bw * 0.5 + 30.0:
                ctx.move_to(sx, -bh * 0.5)
                ctx.line_to(sx + 16.0, -bh * 0.5)
                ctx.line_to(sx + 2.0, bh * 0.5)
                ctx.line_to(sx - 14.0, bh * 0.5)
                ctx.close_path()
                ctx.fill()
                sx += stripe_step
            ctx.set_source_rgba(0.08, 0.09, 0.11, 0.95 * card_alpha)
            ctx.set_line_width(2.4)
            ctx.rectangle(-bw * 0.5, -bh * 0.5, bw, bh)
            ctx.stroke()
            ctx.restore()

        # Bold Belgium CLOSED badge centered on left half
        bx = ix + left_w * 0.5
        by = iy + ih * 0.49
        _rounded_rect(ctx, bx - 108.0, by - 36.0, 216.0, 72.0, 12.0)
        ctx.set_source_rgba(*CV.hex2rgb(BR.CRIMSON), 0.95 * tape_u * card_alpha)
        ctx.fill_preserve()
        ctx.set_source_rgba(*CV.hex2rgb(BR.CREAM), 0.95 * tape_u * card_alpha)
        ctx.set_line_width(3.0)
        ctx.stroke()
        typography.paint_text(
            ctx,
            "벨기에 폐쇄",
            bx,
            by + 1.0,
            anchor="center",
            family="gmarket_bold",
            size=31,
            fill=(255, 255, 255, int(255 * tape_u * card_alpha)),
            shadow_alpha=0,
        )

    # Right half (Netherlands): crisp green OPEN badge
    if open_u > 0.01:
        right_w = (ix + iw) - split_x
        rx = split_x + right_w * 0.5
        ry = iy + ih * 0.49
        _rounded_rect(ctx, rx - 116.0, ry - 36.0, 232.0, 72.0, 12.0)
        ctx.set_source_rgba(*CV.hex2rgb(BR.EMERALD), 0.95 * open_u * card_alpha)
        ctx.fill_preserve()
        ctx.set_source_rgba(*CV.hex2rgb(BR.CREAM), 0.95 * open_u * card_alpha)
        ctx.set_line_width(3.0)
        ctx.stroke()
        typography.paint_text(
            ctx,
            "네덜란드 영업!",
            rx,
            ry + 1.0,
            anchor="center",
            family="gmarket_bold",
            size=29,
            fill=(255, 255, 255, int(255 * open_u * card_alpha)),
            shadow_alpha=0,
        )

    ctx.restore()


def draw(fr: CV.Frame, state: dict | None = None) -> None:
    if state is None:
        state = setup()
    t = fr.t
    ctx = fr.ctx

    # 1. Subtle editorial map grading so foreground documentary cards pop cleanly
    fr.grade_era(vintage=0.06, darken=0.22, desat=0.14)

    # 2. World-locked European mainland national flags (Netherlands & Belgium) baked into 2.5D map plane
    nl_sr = fr.screen_rings(fr.wrap_rings(state["nl"].merc_rings))
    be_sr = fr.screen_rings(fr.wrap_rings(state["be"].merc_rings))
    flag_alpha = 0.72 if t < T_HOOK_END or t >= T_CTA - 0.4 else 0.40
    if nl_sr:
        fr.fill_flag(nl_sr, "nl", alpha=flag_alpha)
        fr.stroke(nl_sr, width=3.2, color=BR.CREAM, alpha=min(0.95, flag_alpha + 0.20))
    if be_sr:
        fr.fill_flag(be_sr, "be", alpha=flag_alpha)
        fr.stroke(be_sr, width=3.2, color=BR.GOLD, alpha=min(0.95, flag_alpha + 0.20))

    # Apply 2.5D tilted perspective over the map + flags
    H_mat = fr.apply_perspective_25d(sky_hex="#07101C")

    def _proj(lon: float, lat: float) -> tuple[float, float]:
        sx, sy = fr.ll_to_screen(lon, lat)
        return CV.project_25d(sx, sy, H_mat)

    # Subtle live location pin pulse on Baarle-Nassau / Baarle-Hertog
    bx, by = _proj(*BAARLE_LL)
    if 0 <= bx <= W and 0 <= by <= H:
        pulse = (t * 1.15) % 1.0
        ctx.save()
        ctx.set_source_rgba(*CV.hex2rgb(BR.GOLD), (1.0 - pulse) * 0.72)
        ctx.set_line_width(3.5)
        ctx.arc(bx, by, 10.0 + pulse * 36.0, 0, 2 * math.pi)
        ctx.stroke()
        ctx.set_source_rgb(*CV.hex2rgb(BR.CRIMSON))
        ctx.arc(bx, by, 9.5, 0, 2 * math.pi)
        ctx.fill_preserve()
        ctx.set_source_rgb(*CV.hex2rgb(BR.CREAM))
        ctx.set_line_width(2.6)
        ctx.stroke()
        ctx.restore()

    # Country labels during wide Benelux shots (CTA only so Hook photo stays spotless)
    wide_a = _fade_window(t, T_CTA - 0.25, DURATION, fin=0.45, fout=0.01)
    if wide_a > 0.02:
        for ll, label in ((NL_LABEL_LL, "네덜란드"), (BE_LABEL_LL, "벨기에")):
            lx, ly = _proj(*ll)
            if BR.SAFE_LEFT + 60 <= lx <= BR.SAFE_RIGHT - 60 and BR.SAFE_TOP + 30 <= ly <= BR.SAFE_BOTTOM - 40:
                typography.paint_text(
                    ctx,
                    label,
                    lx,
                    ly,
                    anchor="center",
                    family="gmarket_bold",
                    size=36,
                    fill=(255, 255, 255, int(245 * wide_a)),
                    stroke_width=7,
                    stroke_fill=(14, 18, 26, int(235 * wide_a)),
                    shadow_alpha=0,
                )

    # 3. BEAT 1 (0.00–4.55s): 3-in-1 Hook + Real Baarle Border House Photo
    a_hook = _fade_window(t, 0.0, T_HOOK_END, fin=0.01, fout=0.30)
    if a_hook > 0.01:
        sc_hook = _lerp(0.94, 1.0, E.out_back(_clamp01(t / 0.35)))
        BR.hook_banner(
            ctx,
            HOOK_LINES[0],
            HOOK_LINES[1],
            kicker=HOOK_KICKER,
            W=W,
            y=420.0,
            scale=sc_hook,
            alpha=a_hook,
            accent=BR.GOLD,
            kicker_bg=BR.CRIMSON,
            t=t,
        )
        # Real Baarle house showing white `+ + +` crosses entering front door (B | NL)
        house_surf = _asset("baarle_house.jpg", max_size=1100)
        zoom_b1 = _lerp(1.02, 1.16, _clamp01(t / T_HOOK_END))
        rect_b1 = _draw_photo_card(
            ctx,
            house_surf,
            CX,
            905.0,
            510.0,
            585.0,
            zoom=zoom_b1,
            focus_fx=0.50,
            focus_fy=0.56,
            alpha=a_hook,
            scale=_lerp(0.92, 1.0, E.out_cubic(_clamp01(t / 0.38))),
        )
        _draw_side_country_chips(ctx, rect_b1, "벨기에 (B)", "네덜란드 (NL)", a_hook)

    # 4. BEATS 2 & 3 (4.55–13.85s): Official Baarle Enclave Map (22 Belgian pieces -> Zoom into 7 Dutch counter-pieces)
    a_map = _fade_window(t, T_HOOK_END - 0.15, T_HOUSE + 0.05, fin=0.32, fout=0.28)
    if a_map > 0.01:
        enclave_surf = _asset("baarle_enclave_map.svg", max_size=1400)
        # Smooth zoom into the nested white Dutch counter-enclaves (`N1..N6`) inside yellow Belgian `H1`
        zoom_u = E.in_out_cubic(_clamp01((t - (T_COUNTER - 0.15)) / 1.15))
        map_zoom = _lerp(1.00, 2.02, zoom_u)
        map_fx = _lerp(0.50, 0.47, zoom_u)
        map_fy = _lerp(0.50, 0.65, zoom_u)

        rect_map = _draw_photo_card(
            ctx,
            enclave_surf,
            CX,
            825.0,
            640.0,
            660.0,
            zoom=map_zoom,
            focus_fx=map_fx,
            focus_fy=map_fy,
            alpha=a_map,
            scale=_lerp(0.94, 1.0, E.out_cubic(_clamp01((t - T_HOOK_END) / 0.38))),
            bg_hex="#FFFFFF",
            contain=True,
            footer_bar=("벨기에 (22조각)", "네덜란드 (+7조각)"),
        )

        # Animated crimson focus ring in Beat 3 highlighting the nested N2/N3/N4/N5 Dutch pockets inside yellow H1
        if zoom_u > 0.35:
            ring_a = _clamp01((zoom_u - 0.35) / 0.45) * a_map
            rx = rect_map[0] + rect_map[2] * 0.50
            ry = rect_map[1] + rect_map[3] * 0.50
            rad = 116.0 + 7.0 * math.sin(t * 6.0)
            ctx.save()
            ctx.set_source_rgba(*CV.hex2rgb(BR.CRIMSON), 0.92 * ring_a)
            ctx.set_line_width(5.5)
            ctx.set_dash([14.0, 9.0])
            ctx.arc(rx, ry, rad, 0, 2 * math.pi)
            ctx.stroke()
            ctx.restore()

        # Beat 2 header -> Beat 3 header swap
        a_h2 = _fade_window(t, T_HOOK_END - 0.05, T_COUNTER - 0.05, fin=0.25, fout=0.20)
        if a_h2 > 0.01:
            _draw_top_header(ctx, "네덜란드 속 벨기에 22조각", y=340.0, accent=BR.GOLD, alpha=a_h2)
        a_h3 = _fade_window(t, T_COUNTER - 0.05, T_HOUSE, fin=0.22, fout=0.22)
        if a_h3 > 0.01:
            _draw_top_header(ctx, "그 안에 네덜란드 7조각!", y=340.0, accent=BR.CRIMSON, alpha=a_h3)

    # 5. BEAT 4 (13.85–17.95s): Close-up Documentary Photo of Border Slicing Through Real House
    a_house = _fade_window(t, T_HOUSE - 0.10, T_TAX + 0.08, fin=0.28, fout=0.26)
    if a_house > 0.01:
        _draw_top_header(ctx, "집 한가운데를 지나는 국경선", y=340.0, accent=BR.GOLD, alpha=a_house)
        house_surf = _asset("baarle_house.jpg", max_size=1200)
        hb_u = _clamp01((t - T_HOUSE) / max(0.1, T_TAX - T_HOUSE))
        rect_b4 = _draw_photo_card(
            ctx,
            house_surf,
            CX,
            825.0,
            560.0,
            640.0,
            zoom=_lerp(1.06, 1.34, hb_u),
            focus_fx=0.50,
            focus_fy=_lerp(0.62, 0.50, hb_u),
            alpha=a_house,
            scale=_lerp(0.94, 1.0, E.out_cubic(_clamp01((t - T_HOUSE) / 0.35))),
        )
        _draw_side_country_chips(ctx, rect_b4, "벨기에 2번지", "네덜란드 19번지", a_house)

    # 6. BEAT 5 (17.95–23.56s): Architectural Front-Door Tax Rule Blueprint + Meme PiP (no overlap!)
    a_tax = _fade_window(t, T_TAX - 0.08, T_COVID + 0.05, fin=0.26, fout=0.25)
    if a_tax > 0.01:
        # Fade out top header cleanly BEFORE meme PiP arrives at MEME_AT (21.83s)
        a_tax_hdr = _fade_window(t, T_TAX - 0.08, MEME_AT - 0.12, fin=0.24, fout=0.22)
        if a_tax_hdr > 0.01:
            _draw_top_header(ctx, "현관문 위치 = 세금 낼 나라", y=340.0, accent=BR.GOLD, alpha=a_tax_hdr)
        _draw_floorplan_card(
            ctx,
            t,
            alpha=a_tax,
            scale=_lerp(0.94, 1.0, E.out_cubic(_clamp01((t - T_TAX) / 0.34))),
        )

    # 7. BEAT 6 (23.56–33.42s): Real Zeeman Storefront + COVID-19 Half-Store Caution-Tape Lockdown
    a_covid = _fade_window(t, T_COVID - 0.08, T_CTA + 0.05, fin=0.28, fout=0.30)
    if a_covid > 0.01:
        hdr6 = "코로나 봉쇄 — 매장 절반 차단!" if t >= T_HALF - 0.2 else "코로나 봉쇄 때 벌어진 일"
        acc6 = BR.CRIMSON if t >= T_HALF - 0.2 else BR.GOLD
        _draw_top_header(ctx, hdr6, y=340.0, accent=acc6, alpha=a_covid)
        street_surf = _asset("baarle_street.jpg", max_size=1200)
        cb_u = _clamp01((t - T_COVID) / max(0.1, T_CTA - T_COVID))
        rect_b6 = _draw_photo_card(
            ctx,
            street_surf,
            CX,
            825.0,
            580.0,
            640.0,
            zoom=_lerp(1.02, 1.14, cb_u),
            focus_fx=0.49,
            focus_fy=0.52,
            alpha=a_covid,
            scale=_lerp(0.94, 1.0, E.out_cubic(_clamp01((t - T_COVID) / 0.34))),
        )
        _draw_covid_split_overlay(ctx, rect_b6, t, a_covid)
        _draw_side_country_chips(ctx, rect_b6, "벨기에 (B)", "네덜란드 (NL)", a_covid)

    # 8. BEAT 7 (33.42–40.20s): Clean Debate CTA Card centered on Benelux Map
    a_cta = _fade_window(t, T_CTA - 0.10, DURATION + 1.0, fin=0.38, fout=0.01)
    if a_cta > 0.01:
        sc_cta = _lerp(0.90, 1.0, E.out_back(_clamp01((t - T_CTA) / 0.42)))
        BR.cta_question_card(
            ctx,
            "세금 아끼려 현관문 옮길까?",
            option_a="당연히 옮긴다!",
            option_b="그냥 양국 다 누린다",
            kicker="댓글로 알려주세요",
            W=W,
            y=955.0,
            scale=sc_cta,
            alpha=a_cta,
            t=t,
        )

    # Subtle top story progress bar (non-intrusive editorial rhythm)
    BR.progress_bar(
        ctx,
        progress=t / DURATION,
        W=W,
        y=114.0,
        beat_marks=[
            T_HOOK_END / DURATION,
            T_COUNTER / DURATION,
            T_HOUSE / DURATION,
            T_TAX / DURATION,
            T_COVID / DURATION,
            T_CTA / DURATION,
        ],
        accent=BR.GOLD,
        alpha=0.88,
    )
