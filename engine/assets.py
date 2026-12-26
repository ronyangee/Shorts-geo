"""Atlas Shorts P0 Asset Pipeline — Real Photo Cutouts, SVG Brand Logos, Sticker Styling & World-Space Anchors.

Implements Mapledge-grade visual collage directly on top of geographic coordinates:
- `remove_background(...)`: automatic RGBA cutout via optional `rembg` (ONNX) or OpenCV corner-flood + GrabCut fallback.
- `stickerize(...)`: crisp white die-cut sticker outline via `cv2.dilate()` + soft Gaussian drop shadow.
- `load_asset_surface(...)`: loads PNG, JPG, and crisp SVG brand logos (`cairosvg`) into cached PyCairo surfaces.
- `WorldPin` / `WorldLayer`: persistent world-space anchored stickers locked to `(lon, lat)` that stay on the map
  across camera pans & zooms for strong spatial continuity.
- `pack_points_in_polygon(...)`: Shapely-powered collision-free packing of multiple logos inside a state/country polygon.
- `search_wikimedia_assets(...)` & `fetch_wikimedia_asset(...)`: fetch CC/PD photos & SVG logos with `.asset.json` credits.
"""
from __future__ import annotations

import io
import json
import math
import os
import re
import shutil
import urllib.parse
import urllib.request
from dataclasses import dataclass

import cairo
import cv2
import numpy as np
from PIL import Image, ImageFilter

from . import ease as E
from .canvas import _pil_to_cairo
from .geo import ROOT
from .typography import paint_text

try:
    import cairosvg  # type: ignore
except Exception:
    cairosvg = None

try:
    from shapely.geometry import Point as ShpPoint
    from shapely.geometry import Polygon as ShpPolygon
except Exception:
    ShpPoint = None
    ShpPolygon = None

_ASSET_SURF_CACHE: dict[tuple, cairo.ImageSurface] = {}
DEFAULT_ASSETS_DIR = os.path.join(ROOT, "assets", "cutouts")
WIKIMEDIA_API = "https://commons.wikimedia.org/w/api.php"


def _sanitize_slug(text: str, fallback: str = "asset") -> str:
    s = re.sub(r"[^a-zA-Z0-9_-]+", "_", (text or "").strip().lower()).strip("_")
    return s[:48] or fallback


def _open_image_rgba(src_path: str, svg_width: int = 512) -> Image.Image:
    """Opens PNG/JPG/WebP or rasterizes SVG crisply at `svg_width` pixels into PIL RGBA."""
    ext = os.path.splitext(src_path)[1].lower()
    if ext == ".svg":
        if cairosvg is None:
            raise RuntimeError("`cairosvg` is required to rasterize SVG logos. Install with `pip install cairosvg`.")
        png_bytes = cairosvg.svg2png(url=src_path, output_width=svg_width)
        return Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    return Image.open(src_path).convert("RGBA")


def remove_background(
    src_path: str,
    out_png: str | None = None,
    backend: str = "auto",
    corner_tol: int = 28,
) -> Image.Image:
    """Removes background from a photo/logo into a clean RGBA cutout.

    Backends:
    - `rembg` (if installed and backend in ('auto', 'rembg')): deep ONNX salient-object cutout.
    - `opencv` (always available fallback): detects uniform studio/white backgrounds via flood-fill
      matting, or uses OpenCV GrabCut initialized on the central foreground box for complex photos.
    """
    im = _open_image_rgba(src_path)
    arr = np.asarray(im, dtype=np.uint8)

    # If image already has meaningful transparency (>5% transparent pixels), keep existing alpha!
    if float((arr[:, :, 3] < 20).mean()) > 0.05:
        out_im = im
    else:
        used_rembg = False
        out_im = im
        if backend in ("auto", "rembg"):
            try:
                from rembg import remove as rembg_remove  # type: ignore

                buf = io.BytesIO()
                im.save(buf, format="PNG")
                cut = rembg_remove(buf.getvalue())
                out_im = Image.open(io.BytesIO(cut)).convert("RGBA")
                used_rembg = True
            except Exception:
                used_rembg = False

        if not used_rembg:
            bgr = cv2.cvtColor(arr[:, :, :3], cv2.COLOR_RGB2BGR)
            h, w = bgr.shape[:2]
            corners = np.array([bgr[0, 0], bgr[0, w - 1], bgr[h - 1, 0], bgr[h - 1, w - 1]], dtype=np.float32)
            corner_std = float(corners.std(axis=0).mean())

            if corner_std < 18.0:
                # Studio / white / solid backdrop: clean flood-fill alpha matting from all 4 corners
                mask = np.zeros((h + 2, w + 2), np.uint8)
                flags = 4 | (255 << 8) | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE
                work = bgr.copy()
                lo_up = (corner_tol, corner_tol, corner_tol)
                for seed in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
                    cv2.floodFill(work, mask, seed, 0, lo_up, lo_up, flags)
                bg_mask = mask[1:-1, 1:-1]
                fg_alpha = np.where(bg_mask > 0, 0, 255).astype(np.uint8)
                fg_alpha = cv2.GaussianBlur(fg_alpha, (3, 3), 0.7)
            else:
                # Natural photo: GrabCut foreground extraction centered on subject
                gc_mask = np.zeros((h, w), np.uint8)
                bgd = np.zeros((1, 65), np.float64)
                fgd = np.zeros((1, 65), np.float64)
                rect = (max(1, int(w * 0.06)), max(1, int(h * 0.06)), max(2, int(w * 0.88)), max(2, int(h * 0.88)))
                cv2.grabCut(bgr, gc_mask, rect, bgd, fgd, 4, cv2.GC_INIT_WITH_RECT)
                fg_alpha = np.where((gc_mask == cv2.GC_FGD) | (gc_mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
                kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
                fg_alpha = cv2.morphologyEx(fg_alpha, cv2.MORPH_CLOSE, kernel)
                fg_alpha = cv2.GaussianBlur(fg_alpha, (5, 5), 1.0)

            rgba = arr.copy()
            rgba[:, :, 3] = fg_alpha
            # Trim excess transparent border cleanly
            ys, xs = np.where(fg_alpha > 16)
            if len(xs) > 10 and len(ys) > 10:
                rgba = rgba[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]
            out_im = Image.fromarray(rgba, mode="RGBA")

    if out_png:
        os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
        out_im.save(out_png, format="PNG")
    return out_im


def stickerize(
    img_or_path: str | Image.Image,
    border_px: int = 12,
    border_color: tuple[int, int, int, int] = (255, 255, 255, 255),
    shadow_offset: tuple[int, int] = (0, 10),
    shadow_blur: int = 12,
    shadow_alpha: float = 0.48,
    max_size: int = 512,
) -> Image.Image:
    """Applies Mapledge die-cut sticker outline (`cv2.dilate`) + soft Gaussian drop shadow to any RGBA cutout/logo."""
    im = _open_image_rgba(img_or_path, svg_width=max_size) if isinstance(img_or_path, str) else img_or_path.convert("RGBA")
    if max(im.size) > max_size:
        im.thumbnail((max_size, max_size), Image.LANCZOS)

    pad = border_px + shadow_blur * 2 + max(abs(shadow_offset[0]), abs(shadow_offset[1])) + 4
    w, h = im.size
    canvas_w, canvas_h = w + pad * 2, h + pad * 2

    padded = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    padded.paste(im, (pad, pad))
    rgba = np.asarray(padded, dtype=np.uint8)
    alpha = rgba[:, :, 3]

    # Dilate alpha mask cleanly with circular kernel for smooth die-cut white sticker border
    if border_px > 0:
        k = border_px * 2 + 1
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
        dilated = cv2.dilate((alpha > 24).astype(np.uint8) * 255, kernel, iterations=1)
        dilated = cv2.GaussianBlur(dilated, (3, 3), 0.7)
    else:
        dilated = alpha.copy()

    # Soft drop shadow under dilated sticker silhouette
    out = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    if shadow_alpha > 0.01:
        sh_mask = Image.fromarray((dilated.astype(np.float32) * shadow_alpha).astype(np.uint8), mode="L")
        if shadow_blur > 0:
            sh_mask = sh_mask.filter(ImageFilter.GaussianBlur(radius=shadow_blur))
        sh_img = Image.new("RGBA", (canvas_w, canvas_h), (10, 14, 22, 0))
        sh_img.putalpha(sh_mask)
        out.alpha_composite(sh_img, dest=shadow_offset)

    # Sticker border layer
    if border_px > 0:
        b_arr = np.zeros((canvas_h, canvas_w, 4), dtype=np.uint8)
        b_arr[:, :, 0] = border_color[0]
        b_arr[:, :, 1] = border_color[1]
        b_arr[:, :, 2] = border_color[2]
        b_arr[:, :, 3] = (dilated.astype(np.float32) * (border_color[3] / 255.0)).astype(np.uint8)
        out.alpha_composite(Image.fromarray(b_arr, mode="RGBA"))

    # Crisp original cutout/logo on top
    out.alpha_composite(padded)
    return out


def resolve_asset_path(project_dir: str, src: str) -> str | None:
    if not src:
        return None
    if os.path.isabs(src) and os.path.exists(src):
        return src
    for cand in (
        os.path.join(project_dir, src),
        os.path.join(project_dir, "assets", src),
        os.path.join(project_dir, "assets", "cutouts", src),
        os.path.join(ROOT, src),
        os.path.join(DEFAULT_ASSETS_DIR, src),
    ):
        if os.path.exists(cand):
            return os.path.abspath(cand)
    return None


def load_asset_surface(
    path: str,
    max_size: int = 480,
    sticker: bool = True,
    border_px: int = 10,
    border_color: tuple[int, int, int, int] = (255, 255, 255, 255),
    shadow_alpha: float = 0.45,
) -> cairo.ImageSurface:
    key = (os.path.abspath(path), max_size, sticker, border_px, border_color, round(shadow_alpha, 2))
    if key in _ASSET_SURF_CACHE:
        return _ASSET_SURF_CACHE[key]
    if sticker:
        im = stickerize(
            path,
            border_px=border_px,
            border_color=border_color,
            shadow_alpha=shadow_alpha,
            max_size=max_size,
        )
    else:
        im = _open_image_rgba(path, svg_width=max_size)
        if max(im.size) > max_size:
            im.thumbnail((max_size, max_size), Image.LANCZOS)
    surf = _pil_to_cairo(im)
    _ASSET_SURF_CACHE[key] = surf
    return surf


@dataclass
class WorldPin:
    """A sticker/logo/photo cutout anchored persistently in geographic world-space `(lon, lat)`."""

    lon: float
    lat: float
    src: str
    appear_t: float = 0.0
    disappear_t: float | None = None
    base_px: float = 135.0
    scale_with_zoom: bool = True
    ref_width_deg: float = 18.0
    min_scale: float = 0.45
    max_scale: float = 2.20
    sticker: bool = True
    border_px: int = 10
    pop_dur: float = 0.34
    rotation_deg: float = 0.0
    label: str = ""
    label_size: int = 26
    label_dy: float = 18.0
    bob_amp: float = 0.0


class WorldLayer:
    """Renders persistent world-space anchored stickers/cutouts/logos across camera flights."""

    def __init__(self, project_dir: str, pins: list[WorldPin] | None = None):
        self.project_dir = project_dir
        self.pins: list[WorldPin] = list(pins or [])

    def add(self, pin: WorldPin) -> "WorldLayer":
        self.pins.append(pin)
        return self

    def draw(self, fr, alpha: float = 1.0, H_mat=None) -> None:
        if alpha <= 0.01 or not self.pins:
            return
        from .canvas import project_25d

        t = fr.t
        c = fr.ctx
        cur_width_deg = fr.view.w * 360.0

        for idx, pin in enumerate(self.pins):
            if t < pin.appear_t:
                continue
            if pin.disappear_t is not None and t > pin.disappear_t:
                continue
            p_in = E.clamp((t - pin.appear_t) / max(0.05, pin.pop_dur))
            pop_s = E.out_back(p_in, s=1.8)
            a_out = 1.0
            if pin.disappear_t is not None:
                a_out = E.clamp((pin.disappear_t - t) / 0.25)
            eff_a = alpha * min(1.0, p_in * 2.5) * a_out
            if eff_a <= 0.01 or pop_s <= 0.01:
                continue

            sx, sy = fr.ll_to_screen(pin.lon, pin.lat)
            if H_mat is not None:
                sx, sy = project_25d(sx, sy, H_mat)
            # Cull off-screen pins quickly
            if sx < -260 or sx > fr.W + 260 or sy < -260 or sy > fr.H + 260:
                continue

            z_sc = 1.0
            if pin.scale_with_zoom and cur_width_deg > 1e-4:
                z_sc = max(pin.min_scale, min(pin.max_scale, pin.ref_width_deg / cur_width_deg))

            bob_y = math.sin(t * 3.8 + idx * 1.1) * pin.bob_amp if pin.bob_amp > 0 else 0.0
            src_str = (pin.src or "").strip()
            rendered_h = pin.base_px * z_sc * pop_s

            if src_str.startswith(("mascot:", "illus:", "emoji:")):
                kind, item_name = src_str.split(":", 1)
                if kind == "mascot":
                    from . import asset_pack
                    asset_pack.mascot(
                        c, item_name, sx, sy + bob_y, height_px=rendered_h,
                        t=t, pop_p=p_in, alpha=eff_a, sticker=pin.sticker,
                        border_px=pin.border_px, anchor="center",
                    )
                elif kind == "illus":
                    from . import illustrations
                    illustrations.draw(
                        c, item_name, sx, sy + bob_y, size=rendered_h,
                        t=t, pop_p=p_in, alpha=eff_a, sticker=pin.sticker,
                        rotation_deg=pin.rotation_deg,
                    )
                else:
                    from . import emojis
                    emojis.draw(
                        c, item_name, sx, sy + bob_y, size=rendered_h,
                        t=t, pop_p=p_in, alpha=eff_a, sticker=pin.sticker,
                        rotation_deg=pin.rotation_deg,
                    )
                label_y = sy + bob_y + rendered_h * 0.5 + pin.label_dy
            else:
                path = resolve_asset_path(self.project_dir, src_str)
                if not path:
                    continue
                surf = load_asset_surface(path, max_size=480, sticker=pin.sticker, border_px=pin.border_px)
                target_max = rendered_h
                sw, sh = surf.get_width(), surf.get_height()
                draw_sc = target_max / max(1.0, float(max(sw, sh)))

                c.save()
                c.translate(sx, sy + bob_y)
                if abs(pin.rotation_deg) > 0.01:
                    c.rotate(math.radians(pin.rotation_deg))
                c.scale(draw_sc, draw_sc)
                c.set_source_surface(surf, -sw * 0.5, -sh * 0.5)
                c.paint_with_alpha(eff_a)
                c.restore()
                label_y = sy + bob_y + (sh * draw_sc) * 0.5 + pin.label_dy

            if pin.label:
                paint_text(
                    c,
                    pin.label,
                    sx,
                    label_y,
                    anchor="center",
                    alpha=eff_a,
                    family="gmarket_bold",
                    size=int(round(pin.label_size * max(0.75, min(1.3, z_sc)))),
                    fill=(255, 255, 255, 255),
                    stroke_width=5,
                    stroke_fill=(14, 18, 26, 245),
                )


def pack_points_in_polygon(
    place,
    count: int,
    seed: int = 42,
    min_dist_frac: float = 0.22,
) -> list[tuple[float, float]]:
    """Returns `count` collision-free `(lon, lat)` points packed neatly inside the largest ring of `place`."""
    if count <= 0:
        return []
    rings = getattr(place, "rings", None) or []
    if not rings:
        return [place.centroid] * count

    # Pick largest mainland ring by bbox area
    def _bbox_area(r: np.ndarray) -> float:
        return float((r[:, 0].max() - r[:, 0].min()) * (r[:, 1].max() - r[:, 1].min()))

    main = max(rings, key=_bbox_area)
    x0, y0 = float(main[:, 0].min()), float(main[:, 1].min())
    x1, y1 = float(main[:, 0].max()), float(main[:, 1].max())
    span = max(1e-4, math.hypot(x1 - x0, y1 - y0))
    min_d = span * min_dist_frac

    if ShpPolygon is None or ShpPoint is None:
        # Lightweight grid fallback if shapely isn't installed
        cols = max(1, int(math.ceil(math.sqrt(count))))
        rows = max(1, int(math.ceil(count / cols)))
        pts = []
        for i in range(count):
            r, c = divmod(i, cols)
            pts.append((x0 + (c + 0.5) / cols * (x1 - x0), y0 + (r + 0.5) / rows * (y1 - y0)))
        return pts

    poly = ShpPolygon([(float(x), float(y)) for x, y in main]).buffer(0)
    # Inset slightly so stickers don't hang over the border
    inner = poly.buffer(-span * 0.04)
    target = inner if (not inner.is_empty and inner.area > poly.area * 0.15) else poly

    rng = np.random.default_rng(seed)
    chosen: list[tuple[float, float]] = []
    # Seed first point near representative interior point
    rep = target.representative_point()
    chosen.append((float(rep.x), float(rep.y)))

    cur_d = min_d
    for _pass in range(4):
        for _ in range(900):
            if len(chosen) >= count:
                break
            px = float(rng.uniform(x0, x1))
            py = float(rng.uniform(y0, y1))
            pt = ShpPoint(px, py)
            if not target.contains(pt):
                continue
            if all(math.hypot(px - cx, py - cy) >= cur_d for cx, cy in chosen):
                chosen.append((px, py))
        if len(chosen) >= count:
            break
        cur_d *= 0.72
    return chosen[:count]


def search_wikimedia_assets(query: str, limit: int = 6) -> dict:
    """Searches Wikimedia Commons for free-license photos and SVG brand logos."""
    qs = urllib.parse.urlencode({
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrnamespace": "6",
        "gsrsearch": query,
        "gsrlimit": max(1, min(20, int(limit))),
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
    })
    req = urllib.request.Request(f"{WIKIMEDIA_API}?{qs}", headers={"User-Agent": "AtlasShorts/2.1 (educational map shorts)"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    pages = (data.get("query") or {}).get("pages") or {}
    items = []
    for p in pages.values():
        ii = (p.get("imageinfo") or [{}])[0]
        url = ii.get("url") or ""
        mime = ii.get("mime") or ""
        if not url or not any(k in mime for k in ("image/png", "image/jpeg", "image/svg", "image/webp")):
            continue
        meta = ii.get("extmetadata") or {}
        lic = (meta.get("LicenseShortName") or {}).get("value") or "Wikimedia Commons"
        artist = re.sub(r"<[^>]+>", "", (meta.get("Artist") or {}).get("value") or "").strip()[:80]
        items.append({
            "title": p.get("title", ""),
            "url": url,
            "mime": mime,
            "width": ii.get("width", 0),
            "height": ii.get("height", 0),
            "license": lic,
            "artist": artist,
            "descriptionurl": ii.get("descriptionurl", ""),
        })
    return {"ok": True, "query": query, "count": len(items), "items": items}


def fetch_wikimedia_asset(
    query_or_source: str,
    out_dir: str,
    name: str | None = None,
    cutout: bool = False,
    sticker: bool = False,
) -> dict:
    """Fetches a local image/URL or top Wikimedia Commons hit into `out_dir`, optionally applying cutout + `.asset.json`."""
    os.makedirs(out_dir, exist_ok=True)
    meta = {"source": "local", "title": name or os.path.basename(query_or_source), "license": "Local / User-supplied", "url": ""}

    if os.path.exists(query_or_source):
        src_ext = os.path.splitext(query_or_source)[1].lower() or ".png"
        stem = _sanitize_slug(name or os.path.splitext(os.path.basename(query_or_source))[0])
        raw_path = os.path.join(out_dir, f"{stem}{src_ext}")
        if os.path.abspath(query_or_source) != os.path.abspath(raw_path):
            shutil.copy2(query_or_source, raw_path)
    elif query_or_source.startswith(("http://", "https://")):
        url = query_or_source
        src_ext = os.path.splitext(urllib.parse.urlparse(url).path)[1].lower() or ".png"
        if src_ext not in (".png", ".jpg", ".jpeg", ".webp", ".svg"):
            src_ext = ".png"
        stem = _sanitize_slug(name or os.path.splitext(os.path.basename(urllib.parse.urlparse(url).path))[0])
        raw_path = os.path.join(out_dir, f"{stem}{src_ext}")
        req = urllib.request.Request(url, headers={"User-Agent": "AtlasShorts/2.1"})
        with urllib.request.urlopen(req, timeout=25) as r, open(raw_path, "wb") as f:
            shutil.copyfileobj(r, f)
        meta.update({"source": "url", "url": url})
    else:
        hit = None
        if query_or_source.startswith("File:"):
            qs = urllib.parse.urlencode({
                "action": "query",
                "format": "json",
                "titles": query_or_source,
                "prop": "imageinfo",
                "iiprop": "url|size|mime|extmetadata",
            })
            req = urllib.request.Request(f"{WIKIMEDIA_API}?{qs}", headers={"User-Agent": "AtlasShorts/2.1 (educational map shorts)"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            for p in ((data.get("query") or {}).get("pages") or {}).values():
                ii = (p.get("imageinfo") or [{}])[0]
                if ii.get("url"):
                    meta_w = ii.get("extmetadata") or {}
                    hit = {
                        "title": p.get("title", query_or_source),
                        "url": ii["url"],
                        "license": (meta_w.get("LicenseShortName") or {}).get("value") or "Wikimedia Commons",
                        "artist": re.sub(r"<[^>]+>", "", (meta_w.get("Artist") or {}).get("value") or "").strip()[:80],
                        "descriptionurl": ii.get("descriptionurl", ""),
                    }
                    break
        if hit is None:
            hits = search_wikimedia_assets(query_or_source, limit=5)
            if not hits["items"]:
                raise RuntimeError(f"No Wikimedia Commons image found for query: {query_or_source!r}")
            hit = hits["items"][0]
        url = hit["url"]
        src_ext = os.path.splitext(urllib.parse.urlparse(url).path)[1].lower() or ".png"
        if src_ext not in (".png", ".jpg", ".jpeg", ".webp", ".svg"):
            src_ext = ".png"
        stem = _sanitize_slug(name or query_or_source)
        raw_path = os.path.join(out_dir, f"{stem}{src_ext}")
        req = urllib.request.Request(url, headers={"User-Agent": "AtlasShorts/2.1"})
        with urllib.request.urlopen(req, timeout=25) as r, open(raw_path, "wb") as f:
            shutil.copyfileobj(r, f)
        meta.update({
            "source": "Wikimedia Commons",
            "title": hit["title"],
            "license": hit["license"],
            "artist": hit["artist"],
            "url": hit["descriptionurl"] or url,
        })

    final_path = raw_path
    if cutout:
        final_path = os.path.join(out_dir, f"{stem}.png")
        im = remove_background(raw_path)
        if sticker:
            im = stickerize(im)
        im.save(final_path, format="PNG")
        if raw_path != final_path and os.path.exists(raw_path):
            os.remove(raw_path)
    elif sticker and not final_path.endswith(".svg"):
        im = stickerize(final_path)
        final_path = os.path.join(out_dir, f"{stem}.png")
        im.save(final_path, format="PNG")

    credit_line = f'"{meta["title"]}" ({meta["source"]}, {meta["license"]})' + (f' — {meta["url"]}' if meta["url"] else "")
    sidecar = dict(meta, file=os.path.basename(final_path), cutout=cutout, sticker=sticker, credit=credit_line)
    sidecar_path = os.path.join(out_dir, f"{stem}.asset.json")
    with open(sidecar_path, "w", encoding="utf-8") as f:
        json.dump(sidecar, f, ensure_ascii=False, indent=2)
    return {"ok": True, "file": final_path, "filename": os.path.basename(final_path), "sidecar": sidecar_path, "credit": credit_line}


def collect_asset_credits(project_dir: str) -> list[str]:
    credits: list[str] = []
    seen: set[str] = set()
    for d in (
        os.path.join(project_dir, "assets", "cutouts"),
        os.path.join(project_dir, "assets"),
        DEFAULT_ASSETS_DIR,
    ):
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if not fn.endswith(".asset.json"):
                continue
            try:
                with open(os.path.join(d, fn), encoding="utf-8") as f:
                    meta = json.load(f)
                line = str(meta.get("credit") or "")
                if line and line not in seen:
                    seen.add(line)
                    credits.append(line)
            except Exception:
                continue
    return credits
