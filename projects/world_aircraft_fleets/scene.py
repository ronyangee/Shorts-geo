"""World Commercial Aircraft Fleet Comparison (2026) — Stacked Real Aircraft Cutouts + Official Brand Logos.

Style: Atlas Shorts Editorial Documentary v2.3 (Full-bleed 2.5D EOX 2024 satellite map, country flag polygon
masking, stacked real aircraft photo cutouts per top-2 airline + plain white aircraft cutouts for Others,
official airline logo plaques on Archival Cream cards, boxless Gmarket Sans Bold kinetic subtitles, zero neon
glow, signature 108 BPM BGM with sidechain ducking).
Data source: Statbase / Planespotters.net (June 2026, global total 42,906 commercial aircraft);
Korean Air + Asiana merger completion (Dec 17, 2026).
"""
from __future__ import annotations

import math
import os
import cairo
import numpy as np
from PIL import Image, ImageFilter

from engine import brand as BR
from engine import camera as CAM
from engine import canvas as CV
from engine import ease as E
from engine import geo as GEO
from engine import infographics as INFO
from engine import timing as TM
from engine import typography as TY
from engine.camera import CameraPath, View
from engine.timing import Words, snap_to_beat

# ------------------------------------------------------------------ Config
W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
PDIR = HERE
CUTOUTS_DIR = os.path.join(HERE, "assets", "cutouts")

TILE_PROVIDER = "s2"
ATTRIBUTION = True
ATTRIBUTION_EXTRA = "※ 2026.06 Statbase/Planespotters 기준 · 2026.12 대한항공·아시아나 합병 완료"
MUSIC = ("signature", -15.5)
SUBTITLE_STYLE = "kinetic"
HOOK_LINES = ("한국 비행기 다 합쳐도", "미국 1개 항공사 절반?")
VO = [(TM.find_vo(HERE), 0.0)]

# ------------------------------------------------------------------ Word Timestamps
WDS = Words(os.path.join(HERE, "vo", "words.json"))
SPEECH_END = WDS.last_end
DURATION = round(min(57.5, SPEECH_END + 2.65), 2)


def _at(phrase: str, fallback: float, n: int = 1) -> float:
    try:
        return WDS.at(phrase, n=n)
    except Exception:
        return fallback


# Anchor timings bound strictly to Korean keywords (never brittle numeric tokens)
T_HOOK_HALF = _at("절반도", 2.54)
T_KR = _at("한국은", 3.86)
T_KR_TOTAL = _at("총", 6.76)
T_JP = _at("이웃", 9.34)
T_JP_BRANDS = _at("ANA와", 12.28)
T_UK = _at("영국은", 14.78) - 0.24
T_UK_BRANDS = _at("영국항공과", 16.56)
T_IN = _at("인도는", 19.38) - 0.30
T_IN_BRANDS = _at("인디고와", 21.40)
T_TWIST = _at("근데", 24.68)
T_CA_REVEAL = _at("독일·일본", 27.00)
T_CA_NAME = _at("캐나다가", 27.90)
T_MEME_AT = T_CA_NAME + 0.65  # ~28.55s right after Canada #3 reveal
T_MEME_DUR = 1.75             # 1.75s (3.2% of video, <= 3.5s & <= 20%)
T_CA_BRANDS = _at("에어캐나다·웨스트젯", 30.44)
T_CA_NORTH = _at("북부", 31.66)
T_CN = _at("중국은", 35.00) - 0.22
T_CN_BRANDS = _at("남방·동방항공", 37.12)
T_US = _at("미국은", 40.50) - 0.16
T_US_SHARE = _at("세계", 42.22, n=1)
T_US_BRANDS = _at("유나이티드·아메리칸이", 44.96)
T_US_OTHERS = _at("델타·화물기", 46.86)
T_CTA = _at("통합", 49.18)

# ------------------------------------------------------------------ Subtitles (Auto-rendered by engine/render.py)
SUBTITLES = WDS.build_subtitles(max_words=4, max_chars=14)
HIGHLIGHTS = {
    "한국": BR.GOLD_RGBA,
    "절반도": BR.CRIMSON_RGBA,
    "235대": BR.GOLD_RGBA,
    "473대로": BR.GOLD_RGBA,
    "19위": BR.GOLD_RGBA,
    "일본은": BR.GOLD_RGBA,
    "725대로": BR.GOLD_RGBA,
    "12위": BR.GOLD_RGBA,
    "영국은": BR.GOLD_RGBA,
    "1,101대": BR.GOLD_RGBA,
    "유럽": BR.GOLD_RGBA,
    "인도는": BR.GOLD_RGBA,
    "1,149대": BR.GOLD_RGBA,
    "20%씩": BR.CRIMSON_RGBA,
    "폭주": BR.CRIMSON_RGBA,
    "반전": BR.CRIMSON_RGBA,
    "캐나다가": BR.CRIMSON_RGBA,
    "1,424대": BR.GOLD_RGBA,
    "1,000대가": BR.GOLD_RGBA,
    "중국은": BR.GOLD_RGBA,
    "4,600대": BR.GOLD_RGBA,
    "3,300대가": BR.GOLD_RGBA,
    "미국은": BR.CRIMSON_RGBA,
    "1만": BR.CRIMSON_RGBA,
    "30%": BR.GOLD_RGBA,
    "27배": BR.CRIMSON_RGBA,
    "유나이티드": BR.GOLD_RGBA,
    "아메리칸": BR.GOLD_RGBA,
    "10위": BR.GOLD_RGBA,
}

# ------------------------------------------------------------------ Real Reaction Meme (GIPHY verified)
MEMES = [
    dict(
        at=T_MEME_AT,
        duration=T_MEME_DUR,
        src="canada_shock.mp4",
        mode="overlay",
        width=680,
        height=434,
        y=780.0,
        top_text="독일·일본 제치고",
        bottom_text="캐나다가 세계 3위?!",
        sfx=[("record_scratch", 0.0), ("what", 0.14)],
    ),
]

# ------------------------------------------------------------------ Beat-synced SFX
SFX = [
    (0.05, "boom", {"gain": 0.60}),
    (snap_to_beat(T_HOOK_HALF), "vine_boom", {"gain": 0.65}),
    (T_KR - 0.08, "whoosh", {"dur": 0.45, "gain": 0.42}),
    (T_KR + 0.55, "pop", {"gain": 0.48}),
    (T_KR + 1.15, "pop", {"gain": 0.48}),
    (T_KR_TOTAL + 0.15, "ding", {"gain": 0.42}),
    (T_JP - 0.08, "whoosh", {"dur": 0.45, "gain": 0.42}),
    (T_JP_BRANDS, "pop", {"gain": 0.48}),
    (T_JP_BRANDS + 0.65, "pop", {"gain": 0.48}),
    (T_UK - 0.08, "whoosh", {"dur": 0.45, "gain": 0.44}),
    (T_UK + 0.45, "thump", {"gain": 0.52}),
    (T_UK_BRANDS, "pop", {"gain": 0.48}),
    (T_UK_BRANDS + 0.60, "pop", {"gain": 0.48}),
    (T_IN - 0.08, "whoosh", {"dur": 0.45, "gain": 0.44}),
    (T_IN_BRANDS, "pop", {"gain": 0.48}),
    (T_IN_BRANDS + 0.60, "pop", {"gain": 0.48}),
    (T_IN_BRANDS + 1.75, "riser", {"dur": 0.75, "gain": 0.42}),
    (T_TWIST + 0.15, "dramatic_chord", {"gain": 0.54}),
    (T_CA_REVEAL + 0.25, "gavel", {"gain": 0.52}),
    (T_CA_NAME, "boom", {"gain": 0.58}),
    (T_CA_BRANDS, "pop", {"gain": 0.48}),
    (T_CA_NORTH, "click", {"gain": 0.40}),
    (T_CA_NORTH + 0.28, "click", {"gain": 0.40}),
    (T_CA_NORTH + 0.56, "click", {"gain": 0.40}),
    (T_CA_NORTH + 0.85, "ding", {"gain": 0.44}),
    (T_CN - 0.08, "whoosh", {"dur": 0.50, "gain": 0.46}),
    (T_CN + 0.35, "boom", {"gain": 0.60}),
    (T_CN_BRANDS, "pop", {"gain": 0.48}),
    (T_CN_BRANDS + 0.65, "pop", {"gain": 0.48}),
    (T_CN_BRANDS + 1.35, "riser", {"dur": 0.70, "gain": 0.42}),
    (T_US - 0.06, "dramatic_chord", {"gain": 0.62}),
    (T_US + 0.45, "boom", {"gain": 0.66}),
    (T_US_SHARE + 0.85, "vine_boom", {"gain": 0.64}),
    (T_US_BRANDS, "pop", {"gain": 0.52}),
    (T_US_BRANDS + 0.65, "pop", {"gain": 0.52}),
    (T_US_OTHERS, "click", {"gain": 0.42}),
    (T_US_OTHERS + 0.22, "click", {"gain": 0.42}),
    (T_US_OTHERS + 0.44, "click", {"gain": 0.42}),
    (T_US_OTHERS + 0.75, "vine_boom", {"gain": 0.58}),
    (T_CTA, "paper_flip", {"gain": 0.48}),
    (T_CTA + 0.40, "shimmer", {"gain": 0.42}),
    (DURATION - 0.90, "ding", {"gain": 0.44}),
]

# ------------------------------------------------------------------ Verified Country Fleet Dataset (Statbase 2026.06)
COUNTRIES = {
    "KR": dict(
        iso="kr", geo_name="South Korea", name_ko="대한민국", short_ko="한국",
        rank_label="기준점 · 세계 19위", total=473, center=(127.8, 36.2),
        b1=dict(name="대한항공", count=168, color="#1CA3E6", plane="plane_korean_air", logo="logo_korean_air"),
        b2=dict(name="아시아나항공", count=67, color="#D93B3B", plane="plane_asiana", logo="logo_asiana"),
        other=dict(name="기타 항공사", sub="티웨이·제주·진에어 등", count=238),
        unit=50,
    ),
    "JP": dict(
        iso="jp", geo_name="Japan", name_ko="일본", short_ko="일본",
        rank_label="세계 12위", total=725, center=(138.2, 36.2),
        b1=dict(name="ANA 전일본공수", count=243, color="#13429A", plane="plane_ana", logo="logo_ana"),
        b2=dict(name="JAL 일본항공", count=150, color="#CC1F26", plane="plane_jal", logo="logo_jal"),
        other=dict(name="기타 항공사", sub="에어재팬·피치·스카이마크 등", count=332),
        unit=50,
    ),
    "GB": dict(
        iso="gb", geo_name="United Kingdom", name_ko="영국", short_ko="영국",
        rank_label="5위 · 유럽 1위", total=1101, center=(-2.4, 54.4),
        b1=dict(name="영국항공 (BA)", count=298, color="#1C3D86", plane="plane_ba", logo="logo_ba"),
        b2=dict(name="이지젯", count=190, color="#FF6600", plane="plane_easyjet", logo="logo_easyjet"),
        other=dict(name="기타 항공사", sub="젯투·TUI·버진애틀랜틱 등", count=613),
        unit=50,
    ),
    "IN": dict(
        iso="in", geo_name="India", name_ko="인도", short_ko="인도",
        rank_label="4위 · 연 +20.1% 폭주", total=1149, center=(78.9, 21.8),
        b1=dict(name="인디고 (IndiGo)", count=424, color="#1D3598", plane="plane_indigo", logo="logo_indigo"),
        b2=dict(name="에어인디아", count=186, color="#C81E2B", plane="plane_air_india", logo="logo_air_india"),
        other=dict(name="기타 항공사", sub="에어인디아 익스프레스 등", count=539),
        unit=50,
    ),
    "CA": dict(
        iso="ca", geo_name="Canada", name_ko="캐나다", short_ko="캐나다",
        rank_label="3위 · 의외의 반전!", total=1424, center=(-96.0, 56.5),
        b1=dict(name="에어캐나다", count=223, color="#D41E2B", plane="plane_air_canada", logo="logo_air_canada"),
        b2=dict(name="웨스트젯", count=161, color="#0D8C96", plane="plane_westjet", logo="logo_westjet"),
        other=dict(name="북부·기타 항공사", sub="루즈·재즈·오지 지역항공 등", count=1040),
        unit=50,
    ),
    "CN": dict(
        iso="cn", geo_name="China", name_ko="중국", short_ko="중국",
        rank_label="2위 · 한국의 9.8배", total=4652, center=(104.2, 35.5),
        b1=dict(name="중국남방항공", count=682, color="#1788D2", plane="plane_china_southern", logo="logo_china_southern"),
        b2=dict(name="중국동방항공", count=668, color="#CF242A", plane="plane_china_eastern", logo="logo_china_eastern"),
        other=dict(name="기타 항공사", sub="에어차이나·하이난·지역항공 등", count=3302),
        unit=200,
    ),
    "US": dict(
        iso="us", geo_name="United States of America", name_ko="미국", short_ko="미국",
        rank_label="1위 · 세계 30.3%", total=12979, center=(-98.5, 39.2),
        b1=dict(name="유나이티드 항공", count=1113, color="#1A58C8", plane="plane_united", logo="logo_united"),
        b2=dict(name="아메리칸 항공", count=1029, color="#C72630", plane="plane_american", logo="logo_american"),
        other=dict(name="기타 항공사", sub="델타·사우스웨스트·화물기 등", count=10837),
        unit=500,
    ),
}

COMPARE_ORDER = ["KR", "JP", "GB", "IN", "CA", "CN", "US"]

# ------------------------------------------------------------------ Camera Views (Safe-Zone Framed)
V_HOOK = View.at(168.0, 34.0, 92.0, pitch=20.0, bearing=-3.0)
V_KR = View.fit_points([(126.1, 33.4), (129.5, 38.2)], W=W, H=H, pad_left=0.20, pad_right=0.24, pad_top=0.26, pad_bottom=0.34, min_width_deg=9.5, pitch=22.0, bearing=-4.0)
V_JP = View.fit_points([(130.0, 31.5), (144.5, 43.5)], W=W, H=H, pad_left=0.18, pad_right=0.22, pad_top=0.24, pad_bottom=0.32, min_width_deg=18.0, pitch=22.0, bearing=3.0)
V_UK = View.fit_points([(-6.5, 50.2), (1.8, 58.6)], W=W, H=H, pad_left=0.20, pad_right=0.24, pad_top=0.24, pad_bottom=0.32, min_width_deg=14.0, pitch=22.0, bearing=-3.0)
V_IN = View.fit_points([(69.0, 8.5), (92.0, 32.5)], W=W, H=H, pad_left=0.18, pad_right=0.22, pad_top=0.24, pad_bottom=0.32, min_width_deg=28.0, pitch=22.0, bearing=3.0)
V_CA = View.fit_points([(-132.0, 44.0), (-62.0, 68.0)], W=W, H=H, pad_left=0.18, pad_right=0.22, pad_top=0.24, pad_bottom=0.32, min_width_deg=68.0, pitch=22.0, bearing=-2.0)
V_CN = View.fit_points([(78.0, 21.0), (126.0, 47.0)], W=W, H=H, pad_left=0.18, pad_right=0.22, pad_top=0.24, pad_bottom=0.32, min_width_deg=52.0, pitch=22.0, bearing=2.0)
V_US = View.fit_points([(-124.0, 26.0), (-71.0, 48.0)], W=W, H=H, pad_left=0.18, pad_right=0.22, pad_top=0.24, pad_bottom=0.32, min_width_deg=58.0, pitch=22.0, bearing=-3.0)
V_END = View.at(127.8, 36.2, 24.0, pitch=20.0, bearing=2.0)

CAM_PATH = (
    CameraPath(V_HOOK, breathe_amp=0.006)
    .drift(0.0, T_KR - 0.15, zoom=1.08, dbearing=2.0)
    .whip(T_KR - 0.15, T_KR + 0.55, V_KR, arc_zoom=1.14)
    .drift(T_KR + 0.55, T_JP - 0.15, zoom=1.06, dbearing=3.0)
    .whip(T_JP - 0.15, T_JP + 0.50, V_JP, arc_zoom=1.14)
    .drift(T_JP + 0.50, T_UK - 0.15, zoom=1.06, dbearing=-2.5)
    .fly(T_UK - 0.15, T_UK + 0.65, V_UK, max_w=0.44)
    .drift(T_UK + 0.65, T_IN - 0.15, zoom=1.06, dbearing=2.5)
    .fly(T_IN - 0.15, T_IN + 0.65, V_IN, max_w=0.44)
    .drift(T_IN + 0.65, T_CA_REVEAL - 0.15, zoom=1.06, dbearing=-2.5)
    .fly(T_CA_REVEAL - 0.15, T_CA_NAME + 0.35, V_CA, max_w=0.48)
    .drift(T_CA_NAME + 0.35, T_CN - 0.15, zoom=1.08, dbearing=2.5)
    .fly(T_CN - 0.15, T_CN + 0.65, V_CN, max_w=0.48)
    .drift(T_CN + 0.65, T_US - 0.15, zoom=1.06, dbearing=-2.0)
    .fly(T_US - 0.15, T_US + 0.65, V_US, max_w=0.48)
    .drift(T_US + 0.65, T_CTA - 0.15, zoom=1.08, dbearing=3.0)
    .fly(T_CTA - 0.15, T_CTA + 0.70, V_END, max_w=0.46)
    .drift(T_CTA + 0.70, DURATION, zoom=1.05, dbearing=-2.0)
    .punch(0.05, dur=0.45, zoom=1.10)
    .shake(T_HOOK_HALF, dur=0.35, px=16.0)
    .punch(T_UK + 0.45, dur=0.38, zoom=1.07)
    .punch(T_CA_NAME, dur=0.45, zoom=1.10)
    .punch(T_CN + 0.35, dur=0.45, zoom=1.09)
    .punch(T_US + 0.40, dur=0.50, zoom=1.12)
    .shake(T_US_OTHERS + 0.55, dur=0.40, px=18.0)
)


def camera(t: float) -> View:
    return CAM_PATH(t)


# Safe-zone gate verification points across every country beat
FRAME_CHECKS = [
    (T_KR + 1.5, [("서울", 126.98, 37.56), ("부산", 129.07, 35.18)]),
    (T_JP + 1.5, [("도쿄", 139.69, 35.69), ("오사카", 135.50, 34.69)]),
    (T_UK + 1.5, [("런던", -0.12, 51.51), ("에든버러", -3.19, 55.95)]),
    (T_IN + 1.5, [("뉴델리", 77.21, 28.61), ("뭄바이", 72.88, 19.08)]),
    (T_CA_BRANDS + 1.0, [("토론토", -79.38, 43.65), ("캘거리", -114.07, 51.05)]),
    (T_CN + 1.5, [("베이징", 116.40, 39.90), ("상하이", 121.47, 31.23)]),
    (T_US + 1.5, [("시카고", -87.63, 41.88), ("댈러스", -96.80, 32.78)]),
]

# ------------------------------------------------------------------ Cached Resources
_SHAPES: dict[str, object] = {}
_BORDERS: list[np.ndarray] = []
_SURFS: dict[str, tuple[cairo.ImageSurface, int, int]] = {}
_SHADOW_SURFS: dict[str, tuple[cairo.ImageSurface, int, int]] = {}


def _pil_to_cairo_premul(im: Image.Image) -> cairo.ImageSurface:
    arr = np.asarray(im.convert("RGBA"), dtype=np.uint8)
    h, w = arr.shape[:2]
    bgra = np.empty((h, w, 4), dtype=np.uint8)
    a = arr[:, :, 3].astype(np.uint16)
    bgra[:, :, 0] = (arr[:, :, 2].astype(np.uint16) * a // 255).astype(np.uint8)
    bgra[:, :, 1] = (arr[:, :, 1].astype(np.uint16) * a // 255).astype(np.uint8)
    bgra[:, :, 2] = (arr[:, :, 0].astype(np.uint16) * a // 255).astype(np.uint8)
    bgra[:, :, 3] = arr[:, :, 3]
    tmp = cairo.ImageSurface.create_for_data(memoryview(bgra), cairo.FORMAT_ARGB32, w, h)
    owned = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(owned)
    c.set_source_surface(tmp, 0, 0)
    c.paint()
    return owned


def _make_shadow_surface(im: Image.Image) -> tuple[cairo.ImageSurface, int, int]:
    """Soft natural dark contact shadow under stacked aircraft cutouts (NO neon glow)."""
    pad = 14
    w, h = im.size
    alpha = im.split()[3]
    canvas = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", (w, h), (8, 12, 20, 0))
    sh.putalpha(alpha.point(lambda p: int(p * 0.56)))
    canvas.paste(sh, (pad, pad))
    canvas = canvas.filter(ImageFilter.GaussianBlur(radius=4.5))
    return _pil_to_cairo_premul(canvas), canvas.width, canvas.height


def setup() -> None:
    global _BORDERS
    if _SHAPES:
        return
    _BORDERS = GEO.all_borders()
    for code, info in COUNTRIES.items():
        _SHAPES[code] = GEO.country(info["geo_name"])
    _SHAPES["DE"] = GEO.country("Germany")

    if os.path.isdir(CUTOUTS_DIR):
        for fn in sorted(os.listdir(CUTOUTS_DIR)):
            if not fn.endswith(".png"):
                continue
            slug = fn[:-4]
            im = Image.open(os.path.join(CUTOUTS_DIR, fn)).convert("RGBA")
            # Level WestJet slightly so stacked profiles look crisp & consistent without mirroring text
            if slug == "plane_westjet":
                im = im.rotate(-14.0, resample=Image.Resampling.BICUBIC, expand=True)
                arr = np.asarray(im)
                ys, xs = np.where(arr[:, :, 3] > 12)
                if len(xs):
                    im = im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
            _SURFS[slug] = (_pil_to_cairo_premul(im), im.width, im.height)
            if slug.startswith("plane_"):
                _SHADOW_SURFS[slug] = _make_shadow_surface(im)


# ------------------------------------------------------------------ Drawing Helpers
def _rrect(c: cairo.Context, x: float, y: float, w: float, h: float, r: float) -> None:
    r = min(r, w * 0.5, h * 0.5)
    c.new_path()
    c.arc(x + w - r, y + r, r, -math.pi * 0.5, 0.0)
    c.arc(x + w - r, y + h - r, r, 0.0, math.pi * 0.5)
    c.arc(x + r, y + h - r, r, math.pi * 0.5, math.pi)
    c.arc(x + r, y + r, r, math.pi, math.pi * 1.5)
    c.close_path()


def _draw_plane_cutout(
    c: cairo.Context,
    slug: str,
    cx: float,
    cy: float,
    target_w: float,
    alpha: float = 1.0,
    scale_y: float = 1.0,
) -> float:
    """Draws a real aircraft photo cutout centered at (cx, cy) with soft matte drop shadow."""
    if alpha <= 0.01 or slug not in _SURFS:
        return 0.0
    surf, iw, ih = _SURFS[slug]
    sc = target_w / max(1.0, float(iw))
    dh = ih * sc * scale_y

    # Soft dark contact shadow directly underneath aircraft
    if slug in _SHADOW_SURFS:
        sh_surf, sw, sh = _SHADOW_SURFS[slug]
        c.save()
        c.translate(cx, cy + 7.0)
        c.scale(sc, sc * scale_y)
        c.set_source_surface(sh_surf, -sw * 0.5, -sh * 0.5)
        c.paint_with_alpha(alpha * 0.78)
        c.restore()

    c.save()
    c.translate(cx, cy)
    c.scale(sc, sc * scale_y)
    c.set_source_surface(surf, -iw * 0.5, -ih * 0.5)
    c.paint_with_alpha(alpha)
    c.restore()
    return dh


def _draw_country_header(
    c: cairo.Context,
    iso: str,
    rank_label: str,
    country_name: str,
    total_disp: int,
    unit: int,
    alpha: float = 1.0,
    pop: float = 1.0,
) -> None:
    """Top safe-zone country rank & fleet header (y >= 285, strictly clear of SAFE_TOP=275)."""
    if alpha <= 0.01:
        return
    c.save()
    c.translate(W * 0.5, 344.0)
    c.scale(pop, pop)
    c.push_group()

    # Main editorial header pill (centered, x in [90, 910] -> shift center slightly left to respect SAFE_RIGHT=920)
    # Wait: centered at 490 keeps x in [75, 905] strictly inside [62, 920]!
    c.translate(-50.0, 0.0)
    bw, bh = 810.0, 114.0
    x0, y0 = -bw * 0.5, -bh * 0.5

    # Matte drop shadow
    _rrect(c, x0, y0 + 8, bw, bh, 18)
    c.set_source_rgba(0.03, 0.05, 0.09, 0.52)
    c.fill()

    # Deep ink translucent card
    _rrect(c, x0, y0, bw, bh, 18)
    c.set_source_rgba(0.07, 0.10, 0.16, 0.90)
    c.fill_preserve()
    c.set_source_rgb(*CV.hex2rgb(BR.CREAM))
    c.set_line_width(3.0)
    c.stroke()

    # Flag thumbnail on left
    fl = CV.load_flag(iso)
    fw, fh = 86.0, 56.0
    fx, fy = x0 + 22.0, -fh * 0.5
    c.save()
    _rrect(c, fx, fy, fw, fh, 7)
    c.clip()
    c.translate(fx, fy)
    c.scale(fw / max(1, fl.get_width()), fh / max(1, fl.get_height()))
    c.set_source_surface(fl, 0, 0)
    c.paint()
    c.restore()
    _rrect(c, fx, fy, fw, fh, 7)
    c.set_source_rgba(1, 1, 1, 0.45)
    c.set_line_width(1.8)
    c.stroke()

    # Rank kicker (top) + Country name (bottom-left)
    TY.paint_text(
        c, rank_label, fx + fw + 22.0, -24.0, anchor="left",
        family="gmarket_bold", size=24, fill=BR.GOLD_RGBA, shadow_alpha=0,
    )
    TY.paint_text(
        c, country_name, fx + fw + 22.0, 20.0, anchor="left",
        family="gmarket_bold", size=42, fill=BR.WHITE_RGBA, shadow_alpha=0,
    )

    # Big animated total count on right
    cnt_str = f"{total_disp:,}대"
    cnt_sz = TY.fit_font_size(cnt_str, "gmarket_bold", max_width=270.0, start_size=50, min_size=30)
    TY.paint_text(
        c, cnt_str, x0 + bw - 26.0, 4.0, anchor="right",
        family="gmarket_bold", size=cnt_sz, fill=BR.GOLD_RGBA,
        stroke_width=3, stroke_fill=(10, 14, 22, 230), shadow_alpha=0,
    )

    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()

    # Crisp unit legend strip right below header (y=424)
    c.save()
    lx, ly, lw, lh = 85.0, 412.0, 468.0, 38.0
    _rrect(c, lx, ly, lw, lh, 10)
    c.set_source_rgba(0.07, 0.10, 0.16, 0.80 * alpha)
    c.fill_preserve()
    c.set_source_rgba(*CV.hex2rgb(BR.CREAM), 0.35 * alpha)
    c.set_line_width(1.6)
    c.stroke()
    legend_txt = f"기체 1대 = 약 {unit:,}대   ·   흰색 기체 = 기타 항공사"
    TY.paint_text(
        c, legend_txt, lx + lw * 0.5, ly + lh * 0.5 + 1, anchor="center", alpha=alpha,
        family="gmarket_med", size=20, fill=(242, 238, 228, 255), shadow_alpha=0,
    )
    c.restore()


def _draw_brand_plaque(
    c: cairo.Context,
    x_center: float,
    y_center: float,
    logo_slug: str | None,
    name_ko: str,
    count_str: str,
    sub_text: str,
    accent_hex: str,
    connect_from: tuple[float, float],
    alpha: float = 1.0,
    slide: float = 1.0,
    is_other: bool = False,
) -> None:
    """Archival Cream brand plaque with official airline logo cutout + fleet count + leader line."""
    if alpha <= 0.01:
        return
    pw, ph = 356.0, 126.0 if logo_slug else 108.0
    dx_slide = (1.0 - slide) * 44.0
    px = x_center + dx_slide
    py = y_center
    x0, y0 = px - pw * 0.5, py - ph * 0.5

    # Leader line connecting aircraft stack stratum directly to plaque left edge
    fx, fy = connect_from
    c.save()
    c.set_source_rgba(*CV.hex2rgb(accent_hex), 0.92 * alpha)
    c.set_line_width(3.4)
    c.move_to(fx, fy)
    mid_x = fx + (x0 - fx) * 0.45
    c.line_to(mid_x, fy)
    c.line_to(mid_x, py)
    c.line_to(x0, py)
    c.stroke()
    c.arc(fx, fy, 6.0, 0, 2 * math.pi)
    c.fill()
    c.restore()

    c.save()
    c.push_group()

    # Matte paper shadow
    _rrect(c, x0, y0 + 8, pw, ph, 14)
    c.set_source_rgba(0.03, 0.05, 0.10, 0.46)
    c.fill()

    # Card base (Archival Cream for branded airlines, clean cool white-cream for Others)
    _rrect(c, x0, y0, pw, ph, 14)
    bg_rgb = (0.93, 0.95, 0.97) if is_other else CV.hex2rgb(BR.CREAM)
    c.set_source_rgb(*bg_rgb)
    c.fill_preserve()
    c.set_source_rgb(*CV.hex2rgb(BR.INK))
    c.set_line_width(3.0)
    c.stroke()

    # Left vertical brand color bar
    c.save()
    _rrect(c, x0, y0, pw, ph, 14)
    c.clip()
    c.set_source_rgb(*CV.hex2rgb(accent_hex))
    c.rectangle(x0, y0, 12.0, ph)
    c.fill()
    c.restore()

    if logo_slug and logo_slug in _SURFS:
        # Top zone: crisp official airline logo PNG cutout on cream background!
        lsurf, lw, lh = _SURFS[logo_slug]
        max_lw, max_lh = pw - 52.0, 44.0
        sc = min(max_lw / max(1, lw), max_lh / max(1, lh))
        dw, dh = lw * sc, lh * sc
        c.save()
        c.translate(x0 + 24.0 + (pw - 36.0 - dw) * 0.5, y0 + 13.0 + (max_lh - dh) * 0.5)
        c.scale(sc, sc)
        c.set_source_surface(lsurf, 0, 0)
        c.paint()
        c.restore()

        # Subtle hairline divider
        c.set_source_rgba(0.10, 0.12, 0.18, 0.16)
        c.set_line_width(1.4)
        c.move_to(x0 + 22.0, y0 + 66.0)
        c.line_to(x0 + pw - 16.0, y0 + 66.0)
        c.stroke()

        # Bottom row: Korean brand name (left) + bold count (right) with guaranteed whitespace gap
        nm_sz = TY.fit_font_size(name_ko, "gmarket_bold", max_width=156.0, start_size=24, min_size=16)
        TY.paint_text(
            c, name_ko, x0 + 24.0, y0 + 96.0, anchor="left",
            family="gmarket_bold", size=nm_sz, fill=BR.INK_RGBA, shadow_alpha=0,
        )
        c_sz = TY.fit_font_size(count_str, "gmarket_bold", max_width=140.0, start_size=28, min_size=18)
        r, g, b = CV.hex2rgb(accent_hex)
        TY.paint_text(
            c, count_str, x0 + pw - 16.0, y0 + 96.0, anchor="right",
            family="gmarket_bold", size=c_sz, fill=(int(r * 220), int(g * 220), int(b * 220), 255), shadow_alpha=0,
        )
    else:
        # Others (plain white aircraft) plaque: Top row = [mini white plane] + label + bold count; Bottom row = full-width subtitle
        if "plane_white" in _SURFS:
            ps, pw0, ph0 = _SURFS["plane_white"]
            sc = min(74.0 / max(1, pw0), 22.0 / max(1, ph0))
            c.save()
            c.translate(x0 + 22.0, y0 + 30.0)
            _rrect(c, -5, -14, pw0 * sc + 10, ph0 * sc + 8, 7)
            c.set_source_rgba(0.11, 0.16, 0.24, 0.92)
            c.fill()
            c.translate(0, -10)
            c.scale(sc, sc)
            c.set_source_surface(ps, 0, 0)
            c.paint()
            c.restore()

        short_oth = "기타"
        oth_nm_sz = TY.fit_font_size(short_oth, "gmarket_bold", max_width=88.0, start_size=21, min_size=15)
        TY.paint_text(
            c, short_oth, x0 + 108.0, y0 + 32.0, anchor="left",
            family="gmarket_bold", size=oth_nm_sz, fill=BR.INK_RGBA, shadow_alpha=0,
        )
        oth_c_sz = TY.fit_font_size(count_str, "gmarket_bold", max_width=134.0, start_size=27, min_size=18)
        TY.paint_text(
            c, count_str, x0 + pw - 16.0, y0 + 32.0, anchor="right",
            family="gmarket_bold", size=oth_c_sz, fill=BR.INK_RGBA, shadow_alpha=0,
        )
        # Hairline divider + full-width bottom subtitle (ZERO overlap!)
        c.set_source_rgba(0.10, 0.12, 0.18, 0.14)
        c.set_line_width(1.2)
        c.move_to(x0 + 22.0, y0 + 58.0)
        c.line_to(x0 + pw - 16.0, y0 + 58.0)
        c.stroke()
        if sub_text:
            sub_sz = TY.fit_font_size(sub_text, "gmarket_med", max_width=pw - 42.0, start_size=19, min_size=14)
            TY.paint_text(
                c, sub_text, x0 + 24.0, y0 + 82.0, anchor="left",
                family="gmarket_med", size=sub_sz, fill=(68, 76, 92, 255), shadow_alpha=0,
            )

    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def _draw_stacked_aircraft_bar(
    c: cairo.Context,
    cx: float,
    y_base: float,
    plane_w: float,
    strata: list[tuple[str, int, str]],  # [(plane_slug, n_planes, accent_hex), ...]
    progress: float = 1.0,
    max_stack_h: float = 700.0,
    alpha: float = 1.0,
    show_brackets: bool = True,
) -> dict[int, tuple[float, float, float]]:
    """Stacks real aircraft photo cutouts vertically like a bar chart!

    Returns dict {stratum_idx: (y_bottom, y_top, y_mid)} for clean leader-line anchoring.
    """
    total_planes = max(1, sum(n for _, n, _ in strata))
    # Dynamic vertical pitch so even 28 planes fit cleanly inside max_stack_h while staying unmistakably readable
    step_y = min(56.0, max(20.0, max_stack_h / float(total_planes)))

    # Base ground platform shadow (matte dark line, no glow)
    c.save()
    c.set_source_rgba(0.05, 0.08, 0.14, 0.72 * alpha)
    _rrect(c, cx - plane_w * 0.54, y_base - 4.0, plane_w * 1.08, 10.0, 5.0)
    c.fill()
    c.set_source_rgba(*CV.hex2rgb(BR.CREAM), 0.75 * alpha)
    c.set_line_width(2.2)
    c.move_to(cx - plane_w * 0.56, y_base + 1.0)
    c.line_to(cx + plane_w * 0.56, y_base + 1.0)
    c.stroke()
    c.restore()

    bounds: dict[int, tuple[float, float, float]] = {}
    drawn_idx = 0
    for s_idx, (slug, n_planes, col_hex) in enumerate(strata):
        if n_planes <= 0:
            continue
        s_y_bot = y_base - 18.0 - drawn_idx * step_y
        s_y_top = y_base - 18.0 - (drawn_idx + n_planes - 1) * step_y
        bounds[s_idx] = (s_y_bot, s_y_top, 0.5 * (s_y_bot + s_y_top))

        # Left stratum color bracket so viewers instantly see Layer 1 / Layer 2 / Others divisions
        if show_brackets and progress > (drawn_idx / float(total_planes)):
            vis_frac = E.clamp((progress * total_planes - drawn_idx) / max(1.0, float(n_planes)))
            bx = cx - plane_w * 0.54 - 14.0
            by0 = s_y_bot + 10.0
            by1 = by0 - (s_y_bot - s_y_top + step_y * 0.75) * vis_frac
            c.save()
            c.set_source_rgba(*CV.hex2rgb(col_hex), 0.94 * alpha)
            c.set_line_width(6.5)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(bx, by0)
            c.line_to(bx, by1)
            c.stroke()
            c.restore()

        for k in range(n_planes):
            g_idx = drawn_idx + k
            p_start = g_idx / max(1.0, float(total_planes)) * 0.82
            local_p = E.clamp((progress - p_start) / 0.20)
            if local_p <= 0.005:
                continue
            ey = E.out_back(local_p, s=1.15)
            cy = (y_base - 24.0 - g_idx * step_y) - (1.0 - ey) * 42.0
            _draw_plane_cutout(
                c,
                slug,
                cx,
                cy,
                target_w=plane_w * (0.94 + 0.06 * min(1.0, local_p)),
                alpha=alpha * min(1.0, local_p * 1.4),
            )
        drawn_idx += n_planes

    return bounds


def _strata_counts(info: dict) -> list[tuple[str, int, str]]:
    unit = info["unit"]
    n1 = max(1, int(round(info["b1"]["count"] / unit)))
    n2 = max(1, int(round(info["b2"]["count"] / unit)))
    n3 = max(1, int(round(info["other"]["count"] / unit)))
    return [
        (info["b1"]["plane"], n1, info["b1"]["color"]),
        (info["b2"]["plane"], n2, info["b2"]["color"]),
        ("plane_white", n3, "#E6ECF2"),
    ]


def _draw_country_showcase(
    fr: CV.Frame,
    code: str,
    t0: float,
    t_brands: float,
    t_end: float,
    extra_badge: str = "",
    extra_badge_bg: str = BR.GOLD,
    extra_badge_fg: tuple[int, int, int, int] = BR.INK_RGBA,
    show_kr_ref_line: bool = True,
    show_north_arcs: bool = False,
) -> None:
    """Full editorial country beat: 2.5D flag map + stacked real aircraft bar + official airline logo plaques."""
    t = fr.t
    if t < t0 - 0.15 or t > t_end + 0.20:
        return
    c = fr.ctx
    info = COUNTRIES[code]
    a_in = E.clamp((t - t0) / 0.30)
    a_out = E.clamp((t_end - t) / 0.25)
    alpha = min(a_in, a_out)
    if alpha <= 0.01:
        return

    # 1) Map highlight: spotlight dimming + country flag polygon masking + glowing outline
    sh = _SHAPES[code]
    sr = fr.screen_rings(sh.merc_rings)
    fr.spotlight(sr, dim_alpha=0.52 * alpha, dim_color=BR.OCEAN_DIM)
    wipe_p = E.out_cubic(E.clamp((t - t0) / 0.75))
    fr.fill_flag(sr, info["iso"], alpha=0.86 * alpha, wipe=wipe_p, preserve_relief=0.18, fit_main_ring=True)
    fr.stroke(sr, width=3.2, color=BR.CREAM, alpha=0.90 * alpha)

    # Canada special visual: northern regional flight arcs across Yukon / Nunavut / QC
    if show_north_arcs and t >= T_CA_NORTH - 0.15:
        arc_p = E.out_cubic(E.clamp((t - T_CA_NORTH) / 1.4))
        for a_ll, b_ll in [
            ((-79.38, 43.65), (-68.52, 63.75)),   # Toronto -> Iqaluit
            ((-114.07, 51.05), (-114.37, 62.45)), # Calgary -> Yellowknife
            ((-123.12, 49.28), (-135.06, 60.72)), # Vancouver -> Whitehorse
            ((-73.57, 45.50), (-77.22, 60.04)),   # Montreal -> Northern Quebec
        ]:
            fr.arc(a_ll, b_ll, progress=arc_p, color=BR.GOLD, width=3.4, alpha=0.85 * alpha)

    # Apply 2.5D perspective tilt to map layer BEFORE crisp 2D stacked aircraft & plaques!
    fr.apply_perspective_25d()
    fr.vignette(strength=0.40)

    # 2) Top Country Header + Scale Unit Pill
    cnt_p = E.out_cubic(E.clamp((t - t0) / 1.0))
    disp_total = int(round(info["total"] * cnt_p))
    _draw_country_header(
        c, info["iso"], info["rank_label"], info["name_ko"],
        disp_total, info["unit"], alpha=alpha, pop=0.94 + 0.06 * E.out_back(a_in),
    )

    # Optional crisp single highlight chip (e.g. "유럽 1위", "연 +20.1% 폭주") right of unit legend
    if extra_badge and t >= t_brands + 0.35:
        eb_p = E.out_back(E.clamp((t - (t_brands + 0.35)) / 0.30))
        bx, by, bw, bh = 568.0, 412.0, 326.0, 38.0
        c.save()
        c.translate(bx + bw * 0.5, by + bh * 0.5)
        c.scale(eb_p, eb_p)
        _rrect(c, -bw * 0.5, -bh * 0.5, bw, bh, 10)
        c.set_source_rgba(*CV.hex2rgb(extra_badge_bg), 0.96 * alpha)
        c.fill_preserve()
        c.set_source_rgba(*CV.hex2rgb(BR.INK), 0.92 * alpha)
        c.set_line_width(2.2)
        c.stroke()
        TY.paint_text(
            c, extra_badge, 0, 1, anchor="center", alpha=alpha,
            family="gmarket_bold", size=21, fill=extra_badge_fg, shadow_alpha=0,
        )
        c.restore()

    # 3) Left Column: Real Stacked Aircraft Photo Cutouts Bar Chart!
    strata = _strata_counts(info)
    total_planes = sum(n for _, n, _ in strata)
    # Stage 1 (unit=50) keeps consistent proportional height across KR->JP->GB->IN->CA!
    if info["unit"] == 50:
        max_ref_planes = 28.5  # Canada (1424/50)
        stack_h = 700.0 * (total_planes / max_ref_planes)
    else:
        stack_h = 685.0
    stack_p = E.out_cubic(E.clamp((t - (t0 + 0.12)) / 1.55))

    y_base = 1235.0
    cx_stack = 290.0
    bounds = _draw_stacked_aircraft_bar(
        c, cx=cx_stack, y_base=y_base, plane_w=310.0,
        strata=strata, progress=stack_p, max_stack_h=stack_h, alpha=alpha,
    )

    # Korea reference dashed line during Stage 1 (JP, GB, IN, CA) so relative height pops visually!
    if show_kr_ref_line and code in ("JP", "GB", "IN", "CA"):
        kr_h = 700.0 * (10.0 / 28.5)
        y_kr = y_base - 18.0 - kr_h
        c.save()
        c.set_source_rgba(*CV.hex2rgb(BR.GOLD), 0.72 * alpha)
        c.set_line_width(2.2)
        c.set_dash([10.0, 8.0])
        c.move_to(84.0, y_kr)
        c.line_to(485.0, y_kr)
        c.stroke()
        c.set_dash([])
        TY.paint_text(
            c, "한국 기준 (473대)", 88.0, y_kr - 16.0, anchor="left", alpha=0.90 * alpha,
            family="gmarket_bold", size=19, fill=BR.GOLD_RGBA,
            stroke_width=4, stroke_fill=(12, 16, 24, 235), shadow_alpha=0,
        )
        c.restore()

    # 4) Right Column: 3 Stacked Editorial Plaques (Top #1 Official Logo + Top #2 Official Logo + Others White Plane)
    # Fixed non-overlapping vertical slots inside safe zone y=[560..1150], x_center=718 (x in [540..896] <= 920)
    b1_p = E.out_cubic(E.clamp((t - max(t0 + 0.35, t_brands - 0.15)) / 0.35))
    b2_p = E.out_cubic(E.clamp((t - max(t0 + 0.75, t_brands + 0.35)) / 0.35))
    oth_p = E.out_cubic(E.clamp((t - max(t0 + 1.15, t_brands + 0.85)) / 0.35))

    x_plaque = 716.0
    x_stack_edge = cx_stack + 158.0

    # Slot Ys: Top = Others (Layer 3), Middle = Brand #2 (Layer 2), Bottom = Brand #1 (Layer 1) — matches bar order!
    y_slot_oth = 615.0
    y_slot_b2 = 845.0
    y_slot_b1 = 1075.0

    # Layer 1 Plaque (Brand #1)
    if 0 in bounds:
        _draw_brand_plaque(
            c, x_plaque, y_slot_b1,
            logo_slug=info["b1"]["logo"],
            name_ko=info["b1"]["name"],
            count_str=f"{info['b1']['count']:,}대",
            sub_text="",
            accent_hex=info["b1"]["color"],
            connect_from=(x_stack_edge, bounds[0][2]),
            alpha=alpha * b1_p, slide=b1_p,
        )
    # Layer 2 Plaque (Brand #2)
    if 1 in bounds:
        _draw_brand_plaque(
            c, x_plaque, y_slot_b2,
            logo_slug=info["b2"]["logo"],
            name_ko=info["b2"]["name"],
            count_str=f"{info['b2']['count']:,}대",
            sub_text="",
            accent_hex=info["b2"]["color"],
            connect_from=(x_stack_edge, bounds[1][2]),
            alpha=alpha * b2_p, slide=b2_p,
        )
    # Layer 3 Plaque (Others — Plain White Aircraft)
    if 2 in bounds:
        _draw_brand_plaque(
            c, x_plaque, y_slot_oth,
            logo_slug=None,
            name_ko=info["other"]["name"],
            count_str=f"{info['other']['count']:,}대",
            sub_text=info["other"]["sub"],
            accent_hex="#CBD5E1",
            connect_from=(x_stack_edge, bounds[2][2]),
            alpha=alpha * oth_p, slide=oth_p, is_other=True,
        )


def _draw_7country_full_chart(
    c: cairo.Context,
    t: float,
    t0: float,
    alpha: float = 1.0,
    y_base: float = 1235.0,
    max_bar_h: float = 690.0,
    dim_alpha: float = 1.0,
) -> None:
    """Mode B: All 7 countries side-by-side (KR -> JP -> GB -> IN -> CA -> CN -> US) with 3-tier bars + top aircraft cutouts."""
    if alpha <= 0.01:
        return
    c.save()
    c.push_group()

    x_left, x_right = 80.0, 902.0
    n = len(COMPARE_ORDER)
    gap = 18.0
    bar_w = (x_right - x_left - gap * (n - 1)) / n  # ~102px each

    # Clean horizontal baseline
    c.set_source_rgba(*CV.hex2rgb(BR.CREAM), 0.78)
    c.set_line_width(2.5)
    c.move_to(x_left - 8, y_base)
    c.line_to(x_right + 8, y_base)
    c.stroke()

    max_val = 12979.0
    for i, code in enumerate(COMPARE_ORDER):
        info = COUNTRIES[code]
        p = E.out_cubic(E.clamp((t - (t0 + i * 0.08)) / 0.75))
        bx = x_left + i * (bar_w + gap)
        cx = bx + bar_w * 0.5
        # Preserve true proportional visual shock (USA towers over everyone!) with min readable height 26px for KR
        total_h = max(26.0, max_bar_h * (info["total"] / max_val)) * p

        f1 = info["b1"]["count"] / info["total"]
        f2 = info["b2"]["count"] / info["total"]
        h1 = max(5.0, total_h * f1)
        h2 = max(4.0, total_h * f2)
        h3 = max(0.0, total_h - h1 - h2)

        # Shadow behind bar
        _rrect(c, bx + 4, y_base - total_h, bar_w, total_h, 8)
        c.set_source_rgba(0.02, 0.04, 0.08, 0.45)
        c.fill()

        # Clip rounded bar and draw 3 strata (Brand 1, Brand 2, Plain White Others)
        c.save()
        _rrect(c, bx, y_base - total_h, bar_w, total_h, 8)
        c.clip()
        # Layer 1 (bottom)
        c.set_source_rgb(*CV.hex2rgb(info["b1"]["color"]))
        c.rectangle(bx, y_base - h1, bar_w, h1)
        c.fill()
        # Layer 2 (middle)
        c.set_source_rgb(*CV.hex2rgb(info["b2"]["color"]))
        c.rectangle(bx, y_base - h1 - h2, bar_w, h2)
        c.fill()
        # Layer 3 (top: crisp matte white for Others!)
        c.set_source_rgb(0.95, 0.96, 0.98)
        c.rectangle(bx, y_base - total_h, bar_w, h3 + 1.0)
        c.fill()
        c.restore()

        # Crisp editorial ink outline
        _rrect(c, bx, y_base - total_h, bar_w, total_h, 8)
        c.set_source_rgb(*CV.hex2rgb(BR.INK))
        c.set_line_width(2.4 if code != "US" else 3.2)
        c.stroke()

        # Representative real aircraft cutout perched right above each bar!
        if p > 0.35:
            plane_slug = info["b1"]["plane"]
            _draw_plane_cutout(
                c, plane_slug, cx, y_base - total_h - 24.0,
                target_w=bar_w * 1.18, alpha=min(1.0, (p - 0.35) / 0.35),
            )

        # Count label above aircraft cutout
        cnt_lbl = f"{info['total']:,}"
        c_col = BR.GOLD_RGBA if code in ("KR", "US") else BR.WHITE_RGBA
        TY.paint_text(
            c, cnt_lbl, cx, y_base - total_h - 56.0, anchor="center", alpha=p,
            family="gmarket_bold", size=22 if code == "US" else 19, fill=c_col,
            stroke_width=5, stroke_fill=(12, 16, 24, 240), shadow_alpha=0,
        )

        # Country short label + mini flag below baseline
        TY.paint_text(
            c, info["short_ko"], cx, y_base + 24.0, anchor="center", alpha=1.0,
            family="gmarket_bold", size=22,
            fill=BR.GOLD_RGBA if code in ("KR", "US") else BR.WHITE_RGBA,
            stroke_width=4, stroke_fill=(12, 16, 24, 235), shadow_alpha=0,
        )

    c.pop_group_to_source()
    c.paint_with_alpha(alpha * dim_alpha)
    c.restore()


# ------------------------------------------------------------------ Main Frame Draw
def draw(fr: CV.Frame, state=None) -> None:
    t = fr.t
    c = fr.ctx

    # Subtle global borders & dark slate grade on every frame
    fr.draw_global_borders(_BORDERS, alpha=0.22, width=1.1)
    fr.grade_era(vintage=0.0, darken=0.28, desat=0.14)

    # ============================================================== BEAT 0: OPENING 3-WAY HOOK (0.00 - T_KR)
    if t < T_KR + 0.15:
        a_out = E.clamp((T_KR + 0.12 - t) / 0.25)
        sr_kr = fr.screen_rings(_SHAPES["KR"].merc_rings)
        sr_us = fr.screen_rings(_SHAPES["US"].merc_rings)
        fr.fill_flag(sr_kr, "kr", alpha=0.82 * a_out, preserve_relief=0.15, fit_main_ring=True)
        fr.fill_flag(sr_us, "us", alpha=0.82 * a_out, preserve_relief=0.15, fit_main_ring=True)
        fr.apply_perspective_25d()
        fr.vignette(strength=0.44)

        # 0.00s immediate dual stacked-aircraft shock: Korea ALL (473) vs United Airlines ALONE (1,113)!
        p_bars = E.out_cubic(E.clamp(t / 0.85))
        y_base = 1235.0
        # Left: South Korea entire fleet (10 planes @ 1=50)
        _draw_stacked_aircraft_bar(
            c, cx=265.0, y_base=y_base, plane_w=285.0,
            strata=_strata_counts(COUNTRIES["KR"]),
            progress=p_bars, max_stack_h=236.0, alpha=a_out,
        )
        # Right: United Airlines SINGLE carrier (22 planes @ 1=50 -> 2.35x taller!)
        _draw_stacked_aircraft_bar(
            c, cx=685.0, y_base=y_base, plane_w=295.0,
            strata=[("plane_united", 22, "#1A58C8")],
            progress=p_bars, max_stack_h=555.0, alpha=a_out,
        )

        # Crisp bottom labels + official United logo chip
        TY.paint_text(
            c, "한국 전체 · 473대", 265.0, y_base + 34.0, anchor="center", alpha=a_out,
            family="gmarket_bold", size=30, fill=BR.WHITE_RGBA,
            stroke_width=6, stroke_fill=(12, 16, 24, 245),
        )
        TY.paint_text(
            c, "유나이티드 1곳 · 1,113대", 685.0, y_base + 34.0, anchor="center", alpha=a_out,
            family="gmarket_bold", size=30, fill=BR.GOLD_RGBA,
            stroke_width=6, stroke_fill=(12, 16, 24, 245),
        )
        # Official United logo badge perched cleanly below hook_banner underline
        if "logo_united" in _SURFS:
            lu, lw, lh = _SURFS["logo_united"]
            pw, ph = 240.0, 52.0
            bx, by = 685.0 - pw * 0.5, y_base - 598.0 - ph * 0.5
            _rrect(c, bx, by, pw, ph, 12)
            c.set_source_rgba(*CV.hex2rgb(BR.CREAM), 0.96 * a_out)
            c.fill_preserve()
            c.set_source_rgba(*CV.hex2rgb(BR.INK), 0.92 * a_out)
            c.set_line_width(2.5)
            c.stroke()
            sc = min((pw - 32) / max(1, lw), (ph - 16) / max(1, lh))
            c.save()
            c.translate(685.0 - lw * sc * 0.5, by + (ph - lh * sc) * 0.5)
            c.scale(sc, sc)
            c.set_source_surface(lu, 0, 0)
            c.paint_with_alpha(a_out)
            c.restore()

        # At "절반도" (T_HOOK_HALF): crimson 50% threshold line across United (556대) visually proving KR < HALF!
        if t >= T_HOOK_HALF - 0.15:
            hl_p = E.out_cubic(E.clamp((t - (T_HOOK_HALF - 0.15)) / 0.30))
            y_half = y_base - 18.0 - 555.0 * 0.50
            c.save()
            c.set_source_rgba(*CV.hex2rgb(BR.CRIMSON), 0.95 * a_out)
            c.set_line_width(4.5)
            c.set_dash([14.0, 10.0])
            c.move_to(110.0, y_half)
            c.line_to(110.0 + 750.0 * hl_p, y_half)
            c.stroke()
            c.set_dash([])
            TY.paint_text(
                c, "◀ 유나이티드 절반 (556대)", 265.0, y_half - 24.0, anchor="center", alpha=hl_p * a_out,
                family="gmarket_bold", size=24, fill=BR.CRIMSON_RGBA,
                stroke_width=5, stroke_fill=(12, 16, 24, 245),
            )
            c.restore()

        # Centered 3-way Opening Hook Banner at y=425 (top edge = 287 >= SAFE_TOP 275!)
        if t < 2.75:
            ha = min(E.clamp(t / 0.16), E.clamp((2.75 - t) / 0.25))
            BR.hook_banner(
                c,
                line1="한국 비행기 다 합쳐도",
                line2="미국 1개 항공사 절반?",
                kicker="한국 473대 vs 미국 1곳 1,113대",
                W=W, y=425.0, scale=0.96, alpha=ha, t=t,
            )
        return

    # ============================================================== BEAT 1: KOREA (기준점 19위, 473대)
    if t < T_JP:
        _draw_country_showcase(
            fr, "KR", t0=T_KR, t_brands=T_KR + 0.45, t_end=T_JP,
            extra_badge="2026.12 대한항공·아시아나 통합", extra_badge_bg=BR.GOLD,
            show_kr_ref_line=False,
        )
        return

    # ============================================================== BEAT 2: JAPAN (12위, 725대)
    if t < T_UK:
        _draw_country_showcase(
            fr, "JP", t0=T_JP, t_brands=T_JP_BRANDS, t_end=T_UK,
            extra_badge="한국의 1.53배 · 세계 12위", extra_badge_bg=BR.GOLD,
        )
        return

    # ============================================================== BEAT 3: #5 UK (1,101대)
    if t < T_IN:
        _draw_country_showcase(
            fr, "GB", t0=T_UK, t_brands=T_UK_BRANDS, t_end=T_IN,
            extra_badge="유럽 1위 · 한국 2.3배", extra_badge_bg=BR.GOLD,
        )
        return

    # ============================================================== BEAT 4: #4 INDIA (1,149대)
    if t < T_TWIST:
        _draw_country_showcase(
            fr, "IN", t0=T_IN, t_brands=T_IN_BRANDS, t_end=T_TWIST,
            extra_badge="연 +20.1% 폭주 성장!", extra_badge_bg=BR.CRIMSON, extra_badge_fg=BR.WHITE_RGBA,
        )
        return

    # ============================================================== BEAT 5: #3 CANADA TWIST + MEME (1,424대)
    if t < T_CN:
        if t < T_CA_NAME - 0.10:
            # Twist prelude: "근데 3위가 반전! 독일·일본 제친..." -> Germany & Japan stamped X!
            sr_de = fr.screen_rings(_SHAPES["DE"].merc_rings)
            sr_jp = fr.screen_rings(_SHAPES["JP"].merc_rings)
            fr.fill_flag(sr_de, "de", alpha=0.75, fit_main_ring=True)
            fr.fill_flag(sr_jp, "jp", alpha=0.75, fit_main_ring=True)
            fr.apply_perspective_25d()
            fr.vignette(strength=0.45)

            p_tw = E.out_back(E.clamp((t - T_TWIST) / 0.30))
            TY.paint_text(
                c, "3위는 독일? 일본?", 490.0, 420.0, anchor="center", scale=p_tw,
                family="gmarket_bold", size=68, fill=BR.WHITE_RGBA,
                stroke_width=9, stroke_fill=(14, 18, 26, 248),
            )
            # Two crisp comparison cards with animated crimson X stamp
            for cx_card, iso_c, title_c, val_c in [
                (290.0, "de", "독일 (7위)", "986대"),
                (690.0, "jp", "일본 (12위)", "725대"),
            ]:
                INFO.cream_card(
                    c, cx_card, 740.0,
                    headline=val_c, subline="TOP 3 탈락", kicker=title_c,
                    width=330.0, height=205.0,
                    scale=p_tw, show_checkbox=False,
                )
                if t >= T_CA_REVEAL + 0.12:
                    sp = E.clamp((t - (T_CA_REVEAL + 0.12)) / 0.28)
                    INFO.editorial_stamp(c, cx_card, 750.0, text="탈락", progress=sp, color=BR.CRIMSON, angle_deg=-14.0)
            return

        _draw_country_showcase(
            fr, "CA", t0=T_CA_NAME - 0.10, t_brands=T_CA_BRANDS, t_end=T_CN,
            extra_badge="북부·기타 비중 73%!", extra_badge_bg=BR.CRIMSON, extra_badge_fg=BR.WHITE_RGBA,
            show_north_arcs=True,
        )
        return

    # ============================================================== BEAT 6: #2 CHINA (4,652대, 1기=200대)
    if t < T_US:
        _draw_country_showcase(
            fr, "CN", t0=T_CN, t_brands=T_CN_BRANDS, t_end=T_US,
            extra_badge="한국 9.8배 · 아시아 1위", extra_badge_bg=BR.GOLD,
            show_kr_ref_line=False,
        )
        return

    # ============================================================== BEAT 7: #1 USA (7-country Mode B -> USA 3-tier Mode A)
    if t < T_CTA:
        if t < T_US_BRANDS - 0.12:
            # Mode B: 7-country side-by-side full chart comparison!
            sr_us = fr.screen_rings(_SHAPES["US"].merc_rings)
            fr.spotlight(sr_us, dim_alpha=0.55, dim_color=BR.OCEAN_DIM)
            fr.fill_flag(sr_us, "us", alpha=0.82, preserve_relief=0.16, fit_main_ring=True)
            fr.apply_perspective_25d()
            fr.vignette(strength=0.44)

            p_in = E.out_cubic(E.clamp((t - T_US) / 0.35))
            # Single clean editorial top cream card (x in [85, 895] <= 920, y in [295, 445])
            INFO.cream_card(
                c, 490.0, 376.0,
                headline="전 세계 30.3% · 한국 27.4배",
                subline="2–5위 4개국 합계(8,326대)의 1.56배 독주",
                kicker="1위 미국 · 12,979대",
                width=800.0, height=154.0,
                scale=0.94 + 0.06 * E.out_back(p_in),
                alpha=p_in,
                accent=BR.CRIMSON,
                show_checkbox=False,
                headline_size=48,
            )
            _draw_7country_full_chart(c, t=t, t0=T_US, alpha=p_in, y_base=1235.0, max_bar_h=640.0)
            return

        # Mode A: USA 3-layer aircraft cutout stack closeup (1기 = 500대) — resolves opening loop!
        _draw_country_showcase(
            fr, "US", t0=T_US_BRANDS - 0.12, t_brands=T_US_BRANDS, t_end=T_CTA,
            extra_badge="세계 1·2위 항공사 + 기타 83.5%", extra_badge_bg=BR.CRIMSON, extra_badge_fg=BR.WHITE_RGBA,
            show_kr_ref_line=False,
        )
        return

    # ============================================================== BEAT 8: ENDING DEBATE CTA (T_CTA - DURATION)
    sr_kr = fr.screen_rings(_SHAPES["KR"].merc_rings)
    fr.spotlight(sr_kr, dim_alpha=0.58, dim_color=BR.OCEAN_DIM)
    fr.fill_flag(sr_kr, "kr", alpha=0.85, preserve_relief=0.16, fit_main_ring=True)
    fr.apply_perspective_25d()
    fr.vignette(strength=0.48)

    p_cta = E.out_back(E.clamp((t - T_CTA) / 0.42))
    # Subtle 7-country chart anchored cleanly in lower zone below the CTA card
    _draw_7country_full_chart(c, t=t, t0=T_CTA - 0.8, alpha=0.85, y_base=1245.0, max_bar_h=340.0, dim_alpha=0.72)

    # Centered high-engagement Korean debate CTA card (y=585 -> strictly inside [275, 1460]!)
    BR.cta_question_card(
        c,
        question="통합 대한항공 한국, TOP 10 가능?",
        option_a="충분히 가능",
        option_b="내수 한계",
        kicker="여러분의 생각은?",
        W=W,
        y=585.0,
        scale=0.95 * p_cta,
        alpha=E.clamp((t - T_CTA) / 0.30),
        t=t,
    )
