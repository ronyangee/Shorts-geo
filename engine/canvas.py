"""PyCairo editorial map drawing context: era grading, spotlight/dimming, flag masking, borders, arcs."""
from __future__ import annotations

import math
import os
import urllib.request

import cairo
import numpy as np
from PIL import Image, ImageFilter

from .geo import ROOT, merc

FLAGS_DIR = os.path.join(ROOT, "assets", "flags")
_FLAG_CACHE: dict[str, cairo.ImageSurface] = {}


def hex2rgb(h: str) -> tuple[float, float, float]:
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))  # type: ignore[return-value]


def scale_about(cx: float, cy: float, k: float):
    def xform(s: np.ndarray) -> np.ndarray:
        out = s.copy()
        out[:, 0] = cx + (s[:, 0] - cx) * k
        out[:, 1] = cy + (s[:, 1] - cy) * k
        return out
    return xform


def rings_bbox(rings: list[np.ndarray]) -> tuple[float, float, float, float]:
    allp = np.concatenate(rings)
    return float(allp[:, 0].min()), float(allp[:, 1].min()), float(allp[:, 0].max()), float(allp[:, 1].max())


class _AnchoredRings(list):
    """Screen-space polygon rings carrying viewport-independent geographic flag anchor boxes."""

    def __init__(
        self,
        items=(),
        flag_bbox_main: tuple[float, float, float, float] | None = None,
        flag_bbox_full: tuple[float, float, float, float] | None = None,
    ):
        super().__init__(items)
        self.flag_bbox_main = flag_bbox_main
        self.flag_bbox_full = flag_bbox_full


_MERC_BBOX_CACHE: dict[tuple, tuple[tuple[float, float, float, float], tuple[float, float, float, float]]] = {}


def _merc_cluster_bboxes(
    merc_rings: list[np.ndarray],
) -> tuple[tuple[float, float, float, float], tuple[float, float, float, float]] | None:
    """Computes canonical (mainland_cluster_bbox, full_bbox) in pure Mercator space.

    Strictly independent of viewport width/height, zoom, pan, or ring culling so that
    flag textures stay pinned to the geographic landmass without jumping or sliding
    when islands or outer edges move in and out of the camera frame.
    """
    if not merc_rings:
        return None
    r0, r1 = merc_rings[0], merc_rings[-1]
    cache_key = (
        len(merc_rings),
        len(r0),
        len(r1),
        round(float(r0[0, 0]), 7),
        round(float(r0[0, 1]), 7),
        round(float(r1[-1, 0]), 7),
        round(float(r1[-1, 1]), 7),
    )
    cached = _MERC_BBOX_CACHE.get(cache_key)
    if cached is not None:
        return cached

    full_box = rings_bbox(merc_rings)
    if len(merc_rings) == 1:
        res = (full_box, full_box)
    else:
        def _area(arr: np.ndarray) -> float:
            x = arr[:, 0]
            y = arr[:, 1]
            return 0.5 * abs(float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))))

        main = max(merc_rings, key=_area)
        mx0, my0, mx1, my1 = (
            float(main[:, 0].min()),
            float(main[:, 1].min()),
            float(main[:, 0].max()),
            float(main[:, 1].max()),
        )
        mcx, mcy = 0.5 * (mx0 + mx1), 0.5 * (my0 + my1)
        span = max(mx1 - mx0, my1 - my0, 1e-6)
        cluster = [
            r for r in merc_rings
            if math.hypot(
                0.5 * (float(r[:, 0].min()) + float(r[:, 0].max())) - mcx,
                0.5 * (float(r[:, 1].min()) + float(r[:, 1].max())) - mcy,
            ) <= span * 1.15
        ]
        main_box = rings_bbox(cluster or [main])
        res = (main_box, full_box)

    if len(_MERC_BBOX_CACHE) > 256:
        _MERC_BBOX_CACHE.clear()
    _MERC_BBOX_CACHE[cache_key] = res
    return res


def _pil_to_cairo(im: Image.Image) -> cairo.ImageSurface:
    im = im.convert("RGBA")
    arr = np.asarray(im, dtype=np.uint8)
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


def _make_texas_flag_surface() -> cairo.ImageSurface:
    """Crisp vector Lone Star flag of Texas (640x426)."""
    W, H = 640, 426
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    # Top white, bottom red
    c.set_source_rgb(*hex2rgb("#F7F5EE"))
    c.rectangle(0, 0, W, H / 2)
    c.fill()
    c.set_source_rgb(*hex2rgb("#BF2B33"))
    c.rectangle(0, H / 2, W, H / 2)
    c.fill()
    # Left blue hoist
    c.set_source_rgb(*hex2rgb("#163464"))
    c.rectangle(0, 0, W * 0.34, H)
    c.fill()
    # White 5-point star
    cx, cy, R, r = W * 0.17, H * 0.5, 76.0, 29.0
    c.new_path()
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = R if i % 2 == 0 else r
        px, py = cx + rad * math.cos(ang), cy + rad * math.sin(ang)
        c.move_to(px, py) if i == 0 else c.line_to(px, py)
    c.close_path()
    c.set_source_rgb(*hex2rgb("#F7F5EE"))
    c.fill()
    return surf


def _make_wa_flag_surface() -> cairo.ImageSurface:
    """Crisp editorial Western Australia flag (navy ensign, Union Jack canton, gold disc with black swan)."""
    W, H = 640, 380
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    # Deep royal navy field
    c.set_source_rgb(*hex2rgb("#102A5C"))
    c.rectangle(0, 0, W, H)
    c.fill()
    # Union Jack canton (top-left quadrant)
    cw, ch = W * 0.48, H * 0.50
    c.save()
    c.rectangle(0, 0, cw, ch)
    c.clip()
    c.set_source_rgb(*hex2rgb("#14326E"))
    c.rectangle(0, 0, cw, ch)
    c.fill()
    # White diagonals
    c.set_source_rgb(0.97, 0.96, 0.94)
    c.set_line_width(28)
    c.move_to(0, 0); c.line_to(cw, ch); c.stroke()
    c.move_to(cw, 0); c.line_to(0, ch); c.stroke()
    # Red diagonals
    c.set_source_rgb(*hex2rgb("#C8232C"))
    c.set_line_width(11)
    c.move_to(0, 0); c.line_to(cw, ch); c.stroke()
    c.move_to(cw, 0); c.line_to(0, ch); c.stroke()
    # White cross
    c.set_source_rgb(0.97, 0.96, 0.94)
    c.rectangle(0, ch * 0.36, cw, ch * 0.28); c.fill()
    c.rectangle(cw * 0.40, 0, cw * 0.20, ch); c.fill()
    # Red cross
    c.set_source_rgb(*hex2rgb("#C8232C"))
    c.rectangle(0, ch * 0.42, cw, ch * 0.16); c.fill()
    c.rectangle(cw * 0.44, 0, cw * 0.12, ch); c.fill()
    c.restore()

    # Golden badge disc on fly side with stylized Black Swan silhouette
    bx, by, br = W * 0.72, H * 0.52, 86.0
    c.set_source_rgb(*hex2rgb("#F2C94C"))
    c.arc(bx, by, br, 0, 2 * math.pi)
    c.fill()
    c.set_source_rgb(*hex2rgb("#181A1F"))
    c.set_line_width(4)
    c.arc(bx, by, br, 0, 2 * math.pi)
    c.stroke()
    # Black swan silhouette
    c.save()
    c.translate(bx, by + 10)
    c.set_source_rgb(*hex2rgb("#16181D"))
    # Body
    c.move_to(-44, 6)
    c.curve_to(-32, -16, 12, -18, 44, -2)
    c.curve_to(26, 22, -26, 24, -44, 6)
    c.close_path()
    c.fill()
    # Neck & head
    c.set_line_width(11)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(-26, 2)
    c.curve_to(-46, -26, -22, -46, -10, -34)
    c.stroke()
    c.arc(-8, -34, 7.5, 0, 2 * math.pi)
    c.fill()
    # Red beak
    c.set_source_rgb(*hex2rgb("#D13B3B"))
    c.move_to(-2, -36); c.line_to(10, -33); c.line_to(-2, -30); c.close_path()
    c.fill()
    c.restore()
    return surf


def load_flag(code: str) -> cairo.ImageSurface:
    """Loads a crisp flag surface by ISO-2 code (au, kr, us, gb...) or built-in state key (us-tx, au-wa)."""
    key = code.strip().lower()
    if key in _FLAG_CACHE:
        return _FLAG_CACHE[key]
    if key in ("us-tx", "texas", "tx"):
        _FLAG_CACHE[key] = _make_texas_flag_surface()
        return _FLAG_CACHE[key]
    if key in ("au-wa", "western_australia", "wa"):
        _FLAG_CACHE[key] = _make_wa_flag_surface()
        return _FLAG_CACHE[key]

    os.makedirs(FLAGS_DIR, exist_ok=True)
    local_png = os.path.join(FLAGS_DIR, f"{key}.png")
    if not (os.path.exists(local_png) and os.path.getsize(local_png) > 500):
        url = f"https://flagcdn.com/w640/{key}.png"
        req = urllib.request.Request(url, headers={"User-Agent": "atlas-shorts/1.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            data = r.read()
        with open(local_png, "wb") as f:
            f.write(data)
    surf = _pil_to_cairo(Image.open(local_png))
    _FLAG_CACHE[key] = surf
    return surf


class Frame:
    """Per-frame PyCairo map drawing context with editorial documentary primitives."""

    def __init__(self, ctx: cairo.Context, surface: cairo.ImageSurface, view, W: int, H: int, t: float, res: float = 1.0):
        self.ctx = ctx
        self.surface = surface
        self.view = view
        self.W = W
        self.H = H
        self.t = t
        self.res = res
        self.scale = W / view.w

    # -------------------------------------------------------------- projections
    def to_screen(self, m: np.ndarray) -> np.ndarray:
        v = self.view
        out = np.empty_like(m)
        out[:, 0] = (m[:, 0] - v.cx) * self.scale + self.W * 0.5
        out[:, 1] = (m[:, 1] - v.cy) * self.scale + self.H * 0.5
        return out

    def pt(self, mx: float, my: float) -> tuple[float, float]:
        v = self.view
        return (mx - v.cx) * self.scale + self.W * 0.5, (my - v.cy) * self.scale + self.H * 0.5

    def nearest_copy(self, mx: float) -> int:
        return int(round(self.view.cx - mx))

    def world_copies(self) -> list[int]:
        k0 = int(math.floor(self.view.cx - self.view.w * 0.6))
        k1 = int(math.ceil(self.view.cx + self.view.w * 0.6))
        return list(range(k0, k1 + 1))

    def ll_to_screen(self, lon: float, lat: float) -> tuple[float, float]:
        x, y = merc(lon, lat)
        k = self.nearest_copy(float(x))
        return self.pt(float(x) + k, float(y))

    def wrap_rings(self, merc_rings: list[np.ndarray]) -> list[np.ndarray]:
        ref = float(np.mean([r[:, 0].mean() for r in merc_rings]))
        k = self.nearest_copy(ref)
        return [r + (k, 0.0) for r in merc_rings] if k else merc_rings

    def screen_rings(self, merc_rings: list[np.ndarray], xform=None, min_px: float = 0.7) -> list[np.ndarray]:
        out = []
        W, H = self.W, self.H
        for r in merc_rings:
            s = self.to_screen(r)
            if xform is not None:
                s = xform(s)
            x0, y0 = s.min(0)
            x1, y1 = s.max(0)
            if x1 < -60 or y1 < -60 or x0 > W + 60 or y0 > H + 60:
                continue
            if (x1 - x0) < 0.8 and (y1 - y0) < 0.8:
                continue
            if len(s) > 64:
                d = np.abs(np.diff(s, axis=0)).sum(1)
                keep = np.ones(len(s), bool)
                acc = np.cumsum(d)
                q = np.floor(acc / min_px)
                keep[1:] = np.diff(np.concatenate([[-1], q])) > 0
                keep[-1] = True
                s = s[keep]
            out.append(s)

        flag_main = None
        flag_full = None
        m_boxes = _merc_cluster_bboxes(merc_rings)
        if m_boxes is not None:
            def _proj_box(mb: tuple[float, float, float, float]) -> tuple[float, float, float, float]:
                corners = np.array(
                    [[mb[0], mb[1]], [mb[2], mb[1]], [mb[2], mb[3]], [mb[0], mb[3]]],
                    dtype=np.float64,
                )
                sc = self.to_screen(corners)
                if xform is not None:
                    sc = xform(sc)
                return float(sc[:, 0].min()), float(sc[:, 1].min()), float(sc[:, 0].max()), float(sc[:, 1].max())

            flag_main = _proj_box(m_boxes[0])
            flag_full = _proj_box(m_boxes[1])
        return _AnchoredRings(out, flag_bbox_main=flag_main, flag_bbox_full=flag_full)

    def path(self, rings: list[np.ndarray]) -> None:
        c = self.ctx
        c.new_path()
        for s in rings:
            c.move_to(float(s[0, 0]), float(s[0, 1]))
            for x, y in s[1:]:
                c.line_to(float(x), float(y))
            c.close_path()
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)

    # -------------------------------------------------------------- era grading & vignette
    def grade_era(self, vintage: float = 0.0, darken: float = 0.14, desat: float = 0.08) -> None:
        """Grades the satellite basemap in-place:
        - vintage=0.0: rich documentary satellite relief (fast integer/LUT path — zero float32 allocation!)
        - vintage=1.0: antique parchment / historical atlas tone (muted beige land + slate-blue ocean)
        """
        self.surface.flush()
        buf = np.frombuffer(self.surface.get_data(), dtype=np.uint8)
        pw, ph = self.surface.get_width(), self.surface.get_height()
        img = buf.reshape((ph, pw, 4))

        if vintage <= 0.005:
            if desat <= 1e-4 and darken > 0:
                import cv2

                lut = np.clip(np.arange(256, dtype=np.float32) * (1.0 - darken), 0, 255).astype(np.uint8)
                img[:, :, :3] = cv2.LUT(img[:, :, :3], lut)
                self.surface.mark_dirty()
                return
            if desat > 0 or darken > 0:
                # Fast integer fixed-point grading (avoids four 1920x1080 float32 buffers per frame)
                scale = max(0.0, 1.0 - darken)
                keep = int(round((1.0 - desat) * scale * 256))
                ds = desat * scale * 256.0
                wb = int(round(0.114 * ds))
                wg = int(round(0.587 * ds))
                wr = int(round(0.299 * ds))
                b16 = img[:, :, 0].astype(np.uint16)
                g16 = img[:, :, 1].astype(np.uint16)
                r16 = img[:, :, 2].astype(np.uint16)
                lum_part = wb * b16 + wg * g16 + wr * r16
                img[:, :, 0] = np.minimum(255, (b16 * keep + lum_part) >> 8).astype(np.uint8)
                img[:, :, 1] = np.minimum(255, (g16 * keep + lum_part) >> 8).astype(np.uint8)
                img[:, :, 2] = np.minimum(255, (r16 * keep + lum_part) >> 8).astype(np.uint8)
                self.surface.mark_dirty()
            return

        b = img[:, :, 0].astype(np.float32)
        g = img[:, :, 1].astype(np.float32)
        r = img[:, :, 2].astype(np.float32)
        lum = 0.299 * r + 0.587 * g + 0.114 * b

        # Base documentary polish
        if desat > 0:
            r = r * (1 - desat) + lum * desat
            g = g * (1 - desat) + lum * desat
            b = b * (1 - desat) + lum * desat
        if darken > 0:
            scale = 1.0 - darken
            r *= scale
            g *= scale
            b *= scale

        # Vintage parchment historical map transition (Section 2 of Style Guide)
        v = min(1.0, max(0.0, vintage))
        water_score = np.clip((b - r * 0.92 + 12.0) / 48.0, 0.0, 1.0) * np.clip((115.0 - lum) / 70.0, 0.0, 1.0)
        norm_l = np.clip(lum / 215.0, 0.0, 1.0)

        land_r = 148.0 + norm_l * 84.0
        land_g = 136.0 + norm_l * 78.0
        land_b = 112.0 + norm_l * 64.0

        sea_r = 74.0 + norm_l * 46.0
        sea_g = 98.0 + norm_l * 52.0
        sea_b = 116.0 + norm_l * 56.0

        vr = land_r * (1.0 - water_score) + sea_r * water_score
        vg = land_g * (1.0 - water_score) + sea_g * water_score
        vb = land_b * (1.0 - water_score) + sea_b * water_score

        r = r * (1.0 - v) + (vr * 0.88 + lum * 0.14) * v
        g = g * (1.0 - v) + (vg * 0.88 + lum * 0.14) * v
        b = b * (1.0 - v) + (vb * 0.88 + lum * 0.14) * v

        img[:, :, 2] = np.clip(r, 0, 255).astype(np.uint8)
        img[:, :, 1] = np.clip(g, 0, 255).astype(np.uint8)
        img[:, :, 0] = np.clip(b, 0, 255).astype(np.uint8)
        self.surface.mark_dirty()

    def vignette(self, strength: float = 0.42) -> None:
        if strength <= 0:
            return
        W, H = self.W, self.H
        g = cairo.RadialGradient(W * 0.5, H * 0.47, W * 0.34, W * 0.5, H * 0.47, H * 0.68)
        g.add_color_stop_rgba(0, 0.02, 0.04, 0.08, 0.0)
        g.add_color_stop_rgba(0.68, 0.02, 0.04, 0.08, strength * 0.38)
        g.add_color_stop_rgba(1.0, 0.01, 0.03, 0.06, strength)
        self.ctx.set_source(g)
        self.ctx.rectangle(0, 0, W, H)
        self.ctx.fill()

    # -------------------------------------------------------------- borders
    def draw_global_borders(self, lines: list[np.ndarray], alpha: float = 0.18,
                            color: str = "#FFFFFF", width: float = 1.2, dash=None) -> None:
        if alpha <= 0:
            return
        c = self.ctx
        r, g, b = hex2rgb(color)
        c.save()
        c.set_source_rgba(r, g, b, alpha)
        c.set_line_width(width)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        if dash:
            c.set_dash(dash)
        copies = self.world_copies()
        W, H = self.W, self.H
        for ln in lines:
            for k in copies:
                s = self.to_screen(ln + (k, 0.0)) if k else self.to_screen(ln)
                if s[:, 0].max() < -10 or s[:, 0].min() > W + 10 or s[:, 1].max() < -10 or s[:, 1].min() > H + 10:
                    continue
                c.move_to(float(s[0, 0]), float(s[0, 1]))
                for x, y in s[1:]:
                    c.line_to(float(x), float(y))
                c.stroke()
        c.restore()

    def draw_shapes_borders(self, shapes: list, alpha: float = 0.45, color: str = "#3B372E",
                            width: float = 1.8, dash=None) -> None:
        if alpha <= 0:
            return
        for sh in shapes:
            sr = self.screen_rings(self.wrap_rings(sh.merc_rings))
            if sr:
                self.stroke(sr, width=width, color=color, alpha=alpha, dash=dash)

    # -------------------------------------------------------------- spotlight & dimming
    def spotlight(self, shape_or_rings, dim_alpha: float = 0.44, dim_color: str = "#0B1626",
                  glow_color: str = "#FAF3E0", border_color: str = "#FFFFFF",
                  border_w: float = 3.0, border_progress: float = 1.0, alpha: float = 1.0) -> list[np.ndarray]:
        """Editorial spotlight: keeps subject region's natural satellite terrain vivid while dimming
        everything outside with a cool slate-navy wash + soft glowing border around the subject."""
        if alpha <= 0:
            return []
        if hasattr(shape_or_rings, "merc_rings"):
            sr = self.screen_rings(self.wrap_rings(shape_or_rings.merc_rings))
        else:
            sr = shape_or_rings
        if not sr:
            return []

        # 1. Inverse-clip dimming wash over everything OUTSIDE the subject polygon
        if dim_alpha > 0:
            c = self.ctx
            dr, dg, db = hex2rgb(dim_color)
            c.save()
            c.new_path()
            # Outer rectangle
            c.rectangle(-10, -10, self.W + 20, self.H + 20)
            # Inner subject cutouts (even-odd rule leaves subject UNTOUCHED!)
            for s in sr:
                c.move_to(float(s[0, 0]), float(s[0, 1]))
                for x, y in s[1:]:
                    c.line_to(float(x), float(y))
                c.close_path()
            c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
            c.set_source_rgba(dr, dg, db, dim_alpha * alpha)
            c.fill()
            c.restore()

        # 2. Soft warm editorial glow + crisp light outline on subject
        if border_progress > 0:
            self.glow_stroke(sr, width=border_w, color=border_color, glow_color=glow_color,
                             alpha=alpha, progress=border_progress, glow=12.0, glow_alpha=0.35)
        return sr

    # -------------------------------------------------------------- fills & flags
    def fill_tint(self, rings: list[np.ndarray], color: str, alpha: float = 1.0, solid: float = 0.42) -> None:
        if alpha <= 0 or not rings:
            return
        c = self.ctx
        r, g, b = hex2rgb(color)
        c.save()
        self.path(rings)
        c.clip()
        c.push_group()
        m = c.get_matrix()
        c.identity_matrix()
        c.set_source_surface(self.surface)
        c.set_matrix(m)
        c.paint()
        c.set_operator(cairo.OPERATOR_HSL_COLOR)
        c.set_source_rgb(r, g, b)
        c.paint()
        c.set_operator(cairo.OPERATOR_OVER)
        c.set_source_rgba(r, g, b, solid)
        c.paint()
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
        c.restore()

    def fill_flag(self, rings: list[np.ndarray], flag_code: str, alpha: float = 0.92,
                  wipe: float = 1.0, preserve_relief: float = 0.14, fit_main_ring: bool = True,
                  anchor_bbox: tuple[float, float, float, float] | None = None) -> None:
        """Masks a crisp national/state flag texture cleanly inside the geographic polygon.

        Uses the viewport-independent geographic bounding box carried by `screen_rings()`
        (or an explicit `anchor_bbox`) so the flag stays locked to the terrain during camera
        pans, zooms, and whip transitions without jumping when islands leave the screen.
        """
        if alpha <= 0 or wipe <= 0 or not rings:
            return
        flag_surf = load_flag(flag_code)

        anchored = anchor_bbox
        if anchored is None:
            anchored = getattr(rings, "flag_bbox_main" if fit_main_ring else "flag_bbox_full", None)

        if anchored is not None:
            x0, y0, x1, y1 = anchored
        else:
            target_rings = rings
            if fit_main_ring and len(rings) > 1:
                def _ring_area(arr: np.ndarray) -> float:
                    x = arr[:, 0]
                    y = arr[:, 1]
                    return 0.5 * abs(float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))))

                main = max(rings, key=_ring_area)
                mx0, my0, mx1, my1 = (
                    float(main[:, 0].min()),
                    float(main[:, 1].min()),
                    float(main[:, 0].max()),
                    float(main[:, 1].max()),
                )
                mcx, mcy = 0.5 * (mx0 + mx1), 0.5 * (my0 + my1)
                span = max(mx1 - mx0, my1 - my0, 40.0)
                cluster = [
                    r for r in rings
                    if math.hypot(
                        0.5 * (float(r[:, 0].min()) + float(r[:, 0].max())) - mcx,
                        0.5 * (float(r[:, 1].min()) + float(r[:, 1].max())) - mcy,
                    ) <= span * 1.15
                ]
                target_rings = cluster or [main]
            x0, y0, x1, y1 = rings_bbox(target_rings)

        bw, bh = max(1.0, x1 - x0), max(1.0, y1 - y0)
        fw, fh = flag_surf.get_width(), flag_surf.get_height()
        # Cover-fit flag over mainland polygon bbox
        sc = max(bw / fw, bh / fh)
        ox = x0 + (bw - fw * sc) * 0.5
        oy = y0 + (bh - fh * sc) * 0.5

        c = self.ctx
        c.save()
        self.path(rings)
        c.clip()
        if wipe < 0.999:
            cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
            max_r = math.hypot(bw, bh) * 0.65
            c.new_path()
            c.arc(cx, cy, max(0.5, max_r * wipe), 0, 2 * math.pi)
            c.clip()
        c.save()
        c.translate(ox, oy)
        c.scale(sc, sc)
        pat = cairo.SurfacePattern(flag_surf)
        pat.set_filter(cairo.FILTER_BILINEAR)
        c.set_source(pat)
        c.paint_with_alpha(alpha * (1.0 - preserve_relief))
        c.restore()
        # Bright glowing wavefront leading edge while painting across the country!
        if 0.02 < wipe < 0.995:
            cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
            max_r = math.hypot(bw, bh) * 0.65
            rad = max(2.0, max_r * wipe)
            for lw, col, a_mul in ((16.0, (1.0, 0.86, 0.35), 0.35), (6.0, (1.0, 0.98, 0.85), 0.85)):
                c.new_path()
                c.arc(cx, cy, rad, 0, 2 * math.pi)
                c.set_source_rgba(col[0], col[1], col[2], alpha * a_mul * (1.0 - wipe * 0.45))
                c.set_line_width(lw)
                c.stroke()
        c.restore()

    def shadow(self, rings: list[np.ndarray], dx: float = 10.0, dy: float = 16.0,
               blur: float = 18.0, alpha: float = 0.48) -> None:
        """Soft drop shadow underneath lifted true-size comparison polygons."""
        if alpha <= 0 or not rings:
            return
        # Render blurred silhouette on a downscaled offscreen mask for fast crisp shadow
        k = 0.25
        sw, sh = max(1, int(self.W * k)), max(1, int(self.H * k))
        mask = cairo.ImageSurface(cairo.FORMAT_A8, sw, sh)
        mc = cairo.Context(mask)
        mc.scale(k, k)
        mc.translate(dx, dy)
        mc.new_path()
        for s in rings:
            mc.move_to(float(s[0, 0]), float(s[0, 1]))
            for x, y in s[1:]:
                mc.line_to(float(x), float(y))
            mc.close_path()
        mc.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        mc.set_source_rgba(0, 0, 0, 1.0)
        mc.fill()
        mask.flush()

        arr = np.frombuffer(mask.get_data(), dtype=np.uint8).reshape((sh, mask.get_stride()))[:, :sw].copy()
        im = Image.fromarray(arr, mode="L").filter(ImageFilter.GaussianBlur(radius=max(1.0, blur * k)))
        blurred = np.asarray(im, dtype=np.uint8)
        bgra = np.zeros((sh, sw, 4), dtype=np.uint8)
        bgra[:, :, 3] = (blurred.astype(np.float32) * alpha).astype(np.uint8)
        s_surf = cairo.ImageSurface.create_for_data(memoryview(bgra), cairo.FORMAT_ARGB32, sw, sh)
        c = self.ctx
        c.save()
        c.scale(1.0 / k, 1.0 / k)
        pat = cairo.SurfacePattern(s_surf)
        pat.set_filter(cairo.FILTER_BILINEAR)
        c.set_source(pat)
        c.paint()
        c.restore()

    # -------------------------------------------------------------- strokes & arcs
    def stroke(self, rings: list[np.ndarray], width: float = 2.8, color: str = "#FFFFFF",
               alpha: float = 1.0, progress: float = 1.0, dash=None) -> None:
        if alpha <= 0 or progress <= 0 or not rings:
            return
        c = self.ctx
        r, g, b = hex2rgb(color)
        c.save()
        c.set_source_rgba(r, g, b, alpha)
        c.set_line_width(width)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        if progress >= 0.999:
            if dash:
                c.set_dash(dash)
            self.path(rings)
            c.stroke()
            c.restore()
            return
        for s in rings:
            L = float(np.hypot(*np.diff(s, axis=0).T).sum())
            if L < 2:
                continue
            c.new_path()
            c.move_to(float(s[0, 0]), float(s[0, 1]))
            for x, y in s[1:]:
                c.line_to(float(x), float(y))
            c.close_path()
            c.set_dash([L * progress, L + 16.0])
            c.stroke()
        c.restore()

    def glow_stroke(self, rings: list[np.ndarray], width: float = 3.0, color: str = "#FFFFFF",
                    glow_color: str | None = None, alpha: float = 1.0, progress: float = 1.0,
                    glow: float = 11.0, glow_alpha: float = 0.30) -> None:
        if alpha <= 0 or progress <= 0 or not rings:
            return
        gc = glow_color or color
        self.stroke(rings, width + glow, gc, alpha * glow_alpha * 0.35, progress)
        self.stroke(rings, width + glow * 0.5, gc, alpha * glow_alpha * 0.65, progress)
        self.stroke(rings, width, color, alpha, progress)

    def arc(self, a_ll: tuple[float, float], b_ll: tuple[float, float], progress: float = 1.0,
            color: str = "#F5EFE0", width: float = 5.0, alpha: float = 1.0, bend: float = 0.22,
            arrow: bool = True, dash=None, head: float = 20.0) -> None:
        if progress <= 0.01 or alpha <= 0:
            return
        ax, ay = merc(*a_ll)
        bx, by = merc(*b_ll)
        a = np.array([float(ax), float(ay)])
        b = np.array([float(bx), float(by)])
        m = (a + b) * 0.5
        d = b - a
        nrm = np.array([d[1], -d[0]])
        ctrl = m + nrm * bend
        ts = np.linspace(0, 1, 72)[:, None]
        pts = (1 - ts) ** 2 * a + 2 * (1 - ts) * ts * ctrl + ts**2 * b
        k = self.nearest_copy(float(pts[:, 0].mean()))
        s = self.to_screen(pts + (k, 0.0))
        n = max(2, int(len(s) * min(1.0, progress)))
        part = s[:n]

        c = self.ctx
        r, g, b_col = hex2rgb(color)
        c.save()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        # Soft dark shadow under arc for legibility
        if dash:
            c.set_dash(dash)
        c.new_path()
        c.move_to(float(part[0, 0]), float(part[0, 1]))
        for x, y in part[1:]:
            c.line_to(float(x), float(y))
        c.set_source_rgba(0.05, 0.07, 0.11, 0.45 * alpha)
        c.set_line_width(width + 5.0)
        c.stroke_preserve()
        c.set_source_rgba(r, g, b_col, alpha)
        c.set_line_width(width)
        c.stroke()
        c.set_dash([])

        if arrow and n >= 2:
            dx, dy = part[-1] - part[-2]
            ang = math.atan2(dy, dx)
            c.translate(float(part[-1, 0]), float(part[-1, 1]))
            c.rotate(ang)
            c.new_path()
            c.move_to(head * 0.45, 0)
            c.line_to(-head * 0.72, -head * 0.56)
            c.line_to(-head * 0.40, 0)
            c.line_to(-head * 0.72, head * 0.56)
            c.close_path()
            c.set_source_rgba(r, g, b_col, alpha)
            c.fill_preserve()
            c.set_source_rgba(0.08, 0.10, 0.14, 0.7 * alpha)
            c.set_line_width(2.0)
            c.stroke()
        c.restore()

    # -------------------------------------------------------------- P0 / P1 Mapledge Primitives
    def fill_canvas_mask(
        self,
        rings: list[np.ndarray],
        color: str = "#ECECE6",
        alpha: float = 0.90,
        border_color: str = "#202632",
        border_w: float = 3.0,
        glow_color: str | None = None,
    ) -> None:
        """P0 Mapledge whiteboard light-cream polygon mask for crisp logo & photo cutout contrast."""
        if alpha <= 0.01 or not rings:
            return
        c = self.ctx
        r, g, b = hex2rgb(color)
        c.save()
        self.path(rings)
        c.set_source_rgba(r, g, b, alpha)
        c.fill()
        c.restore()
        if glow_color:
            self.glow_stroke(rings, width=border_w, color=border_color, glow_color=glow_color, alpha=alpha, glow=10.0)
        else:
            self.stroke(rings, width=border_w, color=border_color, alpha=alpha)

    def fill_hatch(
        self,
        rings: list[np.ndarray],
        color: str = "#2B8AE2",
        spacing: float = 18.0,
        line_w: float = 4.5,
        angle_deg: float = 45.0,
        alpha: float = 0.72,
        bg_alpha: float = 0.18,
    ) -> None:
        """P1 diagonal maritime/territorial hatching fill clipped cleanly inside a polygon."""
        if alpha <= 0.01 or not rings:
            return
        x0, y0, x1, y1 = rings_bbox(rings)
        diag = math.hypot(x1 - x0, y1 - y0) + 80.0
        cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        r, g, b = hex2rgb(color)
        c = self.ctx
        c.save()
        self.path(rings)
        c.clip()
        if bg_alpha > 0.005:
            c.set_source_rgba(r, g, b, bg_alpha * alpha)
            c.paint()
        c.translate(cx, cy)
        c.rotate(math.radians(angle_deg))
        c.set_source_rgba(r, g, b, alpha)
        c.set_line_width(line_w)
        pos = -diag * 0.6
        while pos <= diag * 0.6:
            c.move_to(pos, -diag * 0.6)
            c.line_to(pos, diag * 0.6)
            pos += max(6.0, spacing)
        c.stroke()
        c.restore()

    def flood_reveal_mask(
        self,
        rings: list[np.ndarray],
        origin_ll: tuple[float, float],
        progress: float,
        color: str = "#2D8AE8",
        glow_color: str = "#9CE0FF",
        alpha: float = 0.78,
    ) -> None:
        """P1 organic distance-field flood-fill reveal expanding from `origin_ll` inside `rings`."""
        if alpha <= 0.01 or progress <= 0.005 or not rings:
            return
        ox, oy = self.ll_to_screen(*origin_ll)
        x0, y0, x1, y1 = rings_bbox(rings)
        max_r = max(
            math.hypot(ox - x0, oy - y0),
            math.hypot(ox - x1, oy - y0),
            math.hypot(ox - x0, oy - y1),
            math.hypot(ox - x1, oy - y1),
        ) + 24.0
        cur_r = max_r * min(1.0, max(0.0, progress))
        r, g, b = hex2rgb(color)
        gr, gg, gb = hex2rgb(glow_color)

        c = self.ctx
        c.save()
        self.path(rings)
        c.clip()
        c.new_path()
        c.arc(ox, oy, max(1.0, cur_r), 0, 2 * math.pi)
        c.set_source_rgba(r, g, b, alpha)
        c.fill()
        # Luminous wave-front crest
        if 0.02 < progress < 0.99:
            c.new_path()
            c.arc(ox, oy, max(1.0, cur_r), 0, 2 * math.pi)
            c.set_source_rgba(gr, gg, gb, min(1.0, alpha * 1.15))
            c.set_line_width(10.0)
            c.stroke()
        c.restore()

    def boundary_sparks(
        self,
        a_ll: tuple[float, float],
        b_ll: tuple[float, float],
        t: float,
        color: str = "#FFE066",
        core_color: str = "#FFFFFF",
        count: int = 12,
        alpha: float = 1.0,
    ) -> None:
        """P1 crackling electric/collision sparks dancing along a contested or frequency boundary line."""
        if alpha <= 0.01:
            return
        ax, ay = self.ll_to_screen(*a_ll)
        bx, by = self.ll_to_screen(*b_ll)
        c = self.ctx
        r, g, b = hex2rgb(color)
        cr, cg, cb = hex2rgb(core_color)
        rng = np.random.default_rng(int(t * 24) + 31)

        c.save()
        # Glowing jagged lightning spine along boundary
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        pts = []
        steps = 14
        dx, dy = bx - ax, by - ay
        L = max(1.0, math.hypot(dx, dy))
        nx, ny = -dy / L, dx / L
        for i in range(steps + 1):
            u = i / steps
            jit = float(rng.uniform(-14.0, 14.0)) if 0 < i < steps else 0.0
            pts.append((ax + dx * u + nx * jit, ay + dy * u + ny * jit))

        for lw, col, a_mul in ((12.0, (r, g, b), 0.35), (5.0, (r, g, b), 0.85), (2.2, (cr, cg, cb), 1.0)):
            c.new_path()
            c.move_to(*pts[0])
            for px, py in pts[1:]:
                c.line_to(px, py)
            c.set_source_rgba(*col, alpha * a_mul)
            c.set_line_width(lw)
            c.stroke()

        # Flying spark streaks
        for _ in range(count):
            u = float(rng.uniform(0.08, 0.92))
            sx = ax + dx * u
            sy = ay + dy * u
            ang = float(rng.uniform(0, 2 * math.pi))
            dist = float(rng.uniform(10.0, 38.0))
            ex, ey = sx + math.cos(ang) * dist, sy + math.sin(ang) * dist
            c.new_path()
            c.move_to(sx, sy)
            c.line_to(ex, ey)
            c.set_source_rgba(r, g, b, alpha * float(rng.uniform(0.55, 1.0)))
            c.set_line_width(float(rng.uniform(2.0, 4.2)))
            c.stroke()
        c.restore()

    def ripple_waves(
        self,
        lon: float,
        lat: float,
        t: float,
        color: str = "#4AD8FF",
        max_r: float = 130.0,
        rings: int = 3,
        speed: float = 0.75,
        alpha: float = 0.9,
    ) -> None:
        """P1 concentric expanding electromagnetic/power/shockwave rings around `(lon, lat)`."""
        if alpha <= 0.01:
            return
        cx, cy = self.ll_to_screen(lon, lat)
        r, g, b = hex2rgb(color)
        c = self.ctx
        c.save()
        for k in range(rings):
            u = (t * speed + k / max(1, rings)) % 1.0
            rad = 10.0 + u * max_r
            a = (1.0 - u) ** 1.3 * alpha
            c.new_path()
            c.arc(cx, cy, rad, 0, 2 * math.pi)
            c.set_source_rgba(r, g, b, a)
            c.set_line_width(5.5 * (1.0 - 0.55 * u))
            c.stroke()
        c.restore()

    def blueprint_backdrop(
        self,
        bg_hex: str = "#0B213B",
        grid_hex: str = "#2F6DA3",
        step: int = 64,
        alpha: float = 1.0,
    ) -> None:
        """P1 Mapledge engineering blueprint grid backdrop for portrait wide-map compositions."""
        if alpha <= 0.01:
            return
        c = self.ctx
        br, bg, bb = hex2rgb(bg_hex)
        gr, gg, gb = hex2rgb(grid_hex)
        c.save()
        c.set_source_rgba(br, bg, bb, alpha)
        c.rectangle(0, 0, self.W, self.H)
        c.fill()
        c.set_source_rgba(gr, gg, gb, 0.28 * alpha)
        c.set_line_width(1.2)
        for x in range(0, self.W + 1, step):
            c.move_to(x, 0)
            c.line_to(x, self.H)
        for y in range(0, self.H + 1, step):
            c.move_to(0, y)
            c.line_to(self.W, y)
        c.stroke()
        # Major grid lines every 4 cells
        c.set_source_rgba(gr, gg, gb, 0.52 * alpha)
        c.set_line_width(2.0)
        for x in range(0, self.W + 1, step * 4):
            c.move_to(x, 0)
            c.line_to(x, self.H)
        for y in range(0, self.H + 1, step * 4):
            c.move_to(0, y)
            c.line_to(self.W, y)
        c.stroke()
        c.restore()

    def apply_perspective_25d(
        self,
        pitch_deg: float | None = None,
        bearing_deg: float | None = None,
        sky_hex: str = "#07101C",
    ) -> np.ndarray | None:
        """P1 Full-Bleed 2.5D tilted perspective warp (`cv2.warpPerspective`) with ZERO black margins.

        Maps a wider top / narrower bottom trapezoid from the live map canvas edge-to-edge onto the
        entire `(0, 0) -> (W, H)` viewport so the foreground widens naturally and the horizon recedes
        into 2.5D depth with **0px black borders on top, left, right, and bottom**.

        Returns the exact 3x3 logical homography matrix `H_mat` (`W x H`) for `project_25d(x, y, H_mat)`.
        """
        pitch = float(getattr(self.view, "pitch", 0.0) if pitch_deg is None else pitch_deg)
        bearing = float(getattr(self.view, "bearing", 0.0) if bearing_deg is None else bearing_deg)
        if abs(pitch) < 0.25 and abs(bearing) < 0.25:
            return None

        import cv2

        self.surface.flush()
        pw, ph = self.surface.get_width(), self.surface.get_height()
        buf = np.frombuffer(self.surface.get_data(), dtype=np.uint8).reshape((ph, pw, 4))
        src_img = buf.copy()

        # 1) Optional bearing rotation matrix with automatic zoom-cover so 0px corners ever clip
        H_rot_px = np.eye(3, dtype=np.float64)
        H_rot_logical = np.eye(3, dtype=np.float64)
        if abs(bearing) > 0.1:
            b_rad = math.radians(abs(bearing))
            cover_scale = max(
                abs(math.cos(b_rad)) + abs(math.sin(b_rad)) * (ph / max(1.0, pw)),
                abs(math.cos(b_rad)) + abs(math.sin(b_rad)) * (pw / max(1.0, ph)),
            ) + 0.02
            H_rot_px[:2, :] = cv2.getRotationMatrix2D((pw * 0.5, ph * 0.5), bearing, cover_scale)
            H_rot_logical[:2, :] = cv2.getRotationMatrix2D((self.W * 0.5, self.H * 0.5), bearing, cover_scale)

        # 2) Full-bleed 2.5D pitch: sample a trapezoid INSIDE src (wide top, narrower bottom)
        #    and compose rotation + perspective into a SINGLE 3x3 warpPerspective pass (2x faster, zero double-blur!)
        p_clamped = max(-35.0, min(35.0, pitch))
        inset = math.sin(abs(math.radians(p_clamped))) * 0.145
        if p_clamped >= 0:
            src_pts = np.array([
                [0.0, 0.0],
                [pw, 0.0],
                [pw * (1.0 - inset), ph],
                [pw * inset, ph],
            ], dtype=np.float32)
            s_in = np.array([
                [0.0, 0.0],
                [self.W, 0.0],
                [self.W * (1.0 - inset), self.H],
                [self.W * inset, self.H],
            ], dtype=np.float32)
        else:
            src_pts = np.array([
                [pw * inset, 0.0],
                [pw * (1.0 - inset), 0.0],
                [pw, ph],
                [0.0, ph],
            ], dtype=np.float32)
            s_in = np.array([
                [self.W * inset, 0.0],
                [self.W * (1.0 - inset), 0.0],
                [self.W, self.H],
                [0.0, self.H],
            ], dtype=np.float32)

        dst_pts = np.array([[0.0, 0.0], [pw, 0.0], [pw, ph], [0.0, ph]], dtype=np.float32)
        M_persp_px = cv2.getPerspectiveTransform(src_pts, dst_pts)
        M_combined_px = M_persp_px @ H_rot_px
        warped = cv2.warpPerspective(
            src_img, M_combined_px, (pw, ph), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE
        )

        # Subtle atmospheric depth gradient only on very top horizon (preserves full satellite detail)
        if abs(p_clamped) > 2.0:
            mist_h = max(12, int(ph * 0.11))
            y_grad = (np.linspace(1.0, 0.0, mist_h, dtype=np.float32)[:, None, None] ** 2.0) * 0.36
            sr, sg, sb = hex2rgb(sky_hex)
            sky_bgr = np.array([sb * 255.0, sg * 255.0, sr * 255.0], dtype=np.float32)[None, None, :]
            top_rgb = warped[:mist_h, :, :3].astype(np.float32)
            warped[:mist_h, :, :3] = np.clip(top_rgb * (1.0 - y_grad) + sky_bgr * y_grad, 0, 255).astype(np.uint8)

        buf[:, :, :] = warped
        self.surface.mark_dirty()

        d_in = np.array([[0.0, 0.0], [self.W, 0.0], [self.W, self.H], [0.0, self.H]], dtype=np.float32)
        H_persp = cv2.getPerspectiveTransform(s_in, d_in)
        return H_persp @ H_rot_logical

    # -------------------------------------------------------------- Full-Edge Reference Lines
    def meridian_line(
        self,
        lon: float,
        color: str = "#FFE052",
        glow_color: str = "#38BDF8",
        width: float = 5.5,
        dash: list[float] | None = None,
        dash_offset: float = 0.0,
        progress: float = 1.0,
        alpha: float = 1.0,
    ) -> float:
        """Draws a full-height edge-to-edge meridian line (e.g. Date Line / Prime Meridian)
        extending past top & bottom borders (`-60 .. H+60`) so it NEVER cuts off mid-frame even after 2.5D warp!
        Returns the screen x-coordinate of the meridian.
        """
        sx, _ = self.ll_to_screen(lon, 0.0)
        if alpha <= 0.01 or progress <= 0.005:
            return sx
        y0 = -60.0
        y1 = float(self.H) + 60.0
        ye = y0 + (y1 - y0) * max(0.0, min(1.0, progress))
        c = self.ctx
        gr, gg, gb = hex2rgb(glow_color)
        r, g, b = hex2rgb(color)
        c.save()
        c.set_line_width(width * 2.8)
        c.set_source_rgba(gr, gg, gb, 0.34 * alpha)
        c.move_to(sx, y0); c.line_to(sx, ye); c.stroke()
        c.set_line_width(width)
        if dash:
            c.set_dash(dash, dash_offset)
        c.set_source_rgba(r, g, b, 0.96 * alpha)
        c.move_to(sx, y0); c.line_to(sx, ye); c.stroke()
        c.set_dash([])
        c.restore()
        return sx

    def parallel_line(
        self,
        lat: float,
        color: str = "#FF6B59",
        glow_color: str = "#FFD44C",
        width: float = 5.5,
        dash: list[float] | None = None,
        dash_offset: float = 0.0,
        progress: float = 1.0,
        alpha: float = 1.0,
    ) -> float:
        """Draws a full-width edge-to-edge latitude line (e.g. Equator / 38th Parallel)
        extending past left & right borders (`-60 .. W+60`) so it NEVER cuts off mid-frame!
        Returns the screen y-coordinate of the parallel.
        """
        _, sy = self.ll_to_screen(0.0, lat)
        if alpha <= 0.01 or progress <= 0.005:
            return sy
        x0 = -60.0
        x1 = float(self.W) + 60.0
        xe = x0 + (x1 - x0) * max(0.0, min(1.0, progress))
        c = self.ctx
        gr, gg, gb = hex2rgb(glow_color)
        r, g, b = hex2rgb(color)
        c.save()
        c.set_line_width(width * 2.8)
        c.set_source_rgba(gr, gg, gb, 0.34 * alpha)
        c.move_to(x0, sy); c.line_to(xe, sy); c.stroke()
        c.set_line_width(width)
        if dash:
            c.set_dash(dash, dash_offset)
        c.set_source_rgba(r, g, b, 0.96 * alpha)
        c.move_to(x0, sy); c.line_to(xe, sy); c.stroke()
        c.set_dash([])
        c.restore()
        return sy


def compute_perspective_25d_matrix(
    W: int,
    H: int,
    pitch_deg: float = 0.0,
    bearing_deg: float = 0.0,
) -> np.ndarray | None:
    """Computes the exact 3x3 logical homography matrix used by `Frame.apply_perspective_25d`."""
    pitch = float(pitch_deg)
    bearing = float(bearing_deg)
    if abs(pitch) < 0.25 and abs(bearing) < 0.25:
        return None

    import cv2

    H_rot_logical = np.eye(3, dtype=np.float64)
    if abs(bearing) > 0.1:
        b_rad = math.radians(abs(bearing))
        cover_scale = max(
            abs(math.cos(b_rad)) + abs(math.sin(b_rad)) * (H / max(1.0, W)),
            abs(math.cos(b_rad)) + abs(math.sin(b_rad)) * (W / max(1.0, H)),
        ) + 0.02
        H_rot_logical[:2, :] = cv2.getRotationMatrix2D((W * 0.5, H * 0.5), bearing, cover_scale)

    p_clamped = max(-35.0, min(35.0, pitch))
    inset = math.sin(abs(math.radians(p_clamped))) * 0.145
    if p_clamped >= 0:
        s_in = np.array([
            [0.0, 0.0],
            [W, 0.0],
            [W * (1.0 - inset), H],
            [W * inset, H],
        ], dtype=np.float32)
    else:
        s_in = np.array([
            [W * inset, 0.0],
            [W * (1.0 - inset), 0.0],
            [W, H],
            [0.0, H],
        ], dtype=np.float32)
    d_in = np.array([[0.0, 0.0], [W, 0.0], [W, H], [0.0, H]], dtype=np.float32)
    H_persp = cv2.getPerspectiveTransform(s_in, d_in)
    return H_persp @ H_rot_logical


def project_25d(x: float, y: float, H_mat: np.ndarray | None) -> tuple[float, float]:
    """Projects a logical screen point `(x, y)` through a 3x3 homography returned by `apply_perspective_25d`."""
    if H_mat is None:
        return x, y
    vec = H_mat @ np.array([x, y, 1.0], dtype=np.float64)
    w = vec[2] if abs(vec[2]) > 1e-9 else 1.0
    return float(vec[0] / w), float(vec[1] / w)


