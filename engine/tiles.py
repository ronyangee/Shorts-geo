"""Commercial-safe satellite & terrain tile mosaic renderer (PyCairo + disk cache).

Default provider: EOxCloudless Sentinel-2 2016 (CC BY 4.0 — commercial use permitted with attribution).
Fallback/Globe provider: NASA Blue Marble ShadedRelief Bathymetry (Public Domain).
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import io
import math
import os
import urllib.request

import cairo
import numpy as np
from PIL import Image

from .geo import ROOT

TS = 256

PROVIDERS = {
    "s2": dict(
        url="https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2024_3857/default/GoogleMapsCompatible/{z}/{y}/{x}.jpg",
        cache_key="s2_2024",
        max_level=13,
        commercial=True,
        license="CC BY 4.0 (EOX IT Services GmbH)",
        credit=["Sentinel-2 cloudless 2024 by EOX (CC BY 4.0)"],
    ),
    "nasa": dict(
        url="https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_ShadedRelief_Bathymetry/default/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpg",
        max_level=8,
        commercial=True,
        license="Public Domain (NASA GIBS)",
        credit=["Imagery: NASA Blue Marble / GIBS"],
    ),
    "viirs": dict(
        url="https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_Black_Marble/default/2016-01-01/GoogleMapsCompatible_Level8/{z}/{y}/{x}.png",
        max_level=8,
        commercial=True,
        license="Public Domain (NASA Earth Observatory / VIIRS Black Marble)",
        credit=["Imagery: NASA VIIRS Black Marble (Public Domain)"],
    ),
}

DEFAULT_PROVIDER = "s2"
ACTIVE_PROVIDER = None
USED_PROVIDERS: list[str] = []


def provider_name(provider: str | None = None) -> str:
    p = provider or ACTIVE_PROVIDER or DEFAULT_PROVIDER
    if p not in PROVIDERS:
        raise ValueError(f"Unknown TILE_PROVIDER {p!r}; choose from {sorted(PROVIDERS)}")
    return p


class TileSource:
    def __init__(self, provider: str | None = None, max_level: int = 11, cache_size: int = 600):
        provider = provider_name(provider)
        self.provider = provider
        self.info = PROVIDERS[provider]
        self.url = self.info["url"]
        self.max_level = min(max_level, self.info["max_level"])
        if provider not in USED_PROVIDERS:
            USED_PROVIDERS.append(provider)
        self.dir = os.path.join(ROOT, "data", "tiles", self.info.get("cache_key", provider))
        self.mem: dict[tuple[int, int, int], cairo.ImageSurface] = {}
        self.order: list[tuple[int, int, int]] = []
        self.cache_size = cache_size
        self._mosaics: dict[int, tuple[tuple[int, int, int, int], cairo.ImageSurface]] = {}

    def path(self, z: int, x: int, y: int) -> str:
        return os.path.join(self.dir, str(z), str(x), f"{y}.jpg")

    def download(self, z: int, x: int, y: int) -> bool:
        p = self.path(z, x, y)
        if os.path.exists(p) and os.path.getsize(p) > 200:
            return True
        os.makedirs(os.path.dirname(p), exist_ok=True)
        req = urllib.request.Request(
            self.url.format(z=z, x=x, y=y),
            headers={"User-Agent": "atlas-shorts/1.0 (https://github.com/atlas-shorts)"},
        )
        for _ in range(3):
            try:
                with urllib.request.urlopen(req, timeout=20) as r:
                    data = r.read()
                if len(data) < 200:
                    continue
                tmp = p + f".{os.getpid()}.tmp"
                with open(tmp, "wb") as f:
                    f.write(data)
                os.replace(tmp, p)
                return True
            except Exception:
                continue
        return False

    def prefetch(self, tiles, workers: int = 16) -> None:
        todo = [t for t in set(tiles) if not (os.path.exists(self.path(*t)) and os.path.getsize(self.path(*t)) > 200)]
        if not todo:
            return
        print(f"[tiles] downloading {len(todo)} satellite tiles ({self.provider})...", flush=True)
        with ThreadPoolExecutor(workers) as ex:
            ok = sum(ex.map(lambda t: self.download(*t), todo))
        print(f"[tiles] cached {ok}/{len(todo)} tiles", flush=True)

    def level_for(self, scale: float) -> float:
        return max(0.0, min(float(self.max_level), math.log2(max(scale, 1e-9) / TS)))

    def levels(self, view, W: int) -> list[tuple[int, float]]:
        zf = self.level_for(W / view.w)
        lo = int(math.floor(zf))
        hi = min(self.max_level, lo + 1)
        frac = zf - lo
        if lo == hi or frac < 0.05:
            return [(lo, 1.0)]
        if frac > 0.95:
            return [(hi, 1.0)]
        return [(lo, 1.0), (hi, frac)]

    def tile_range(self, view, W: int, H: int, L: int) -> tuple[int, int, int, int]:
        n = 2**L
        scale = W / view.w
        hw = W / 2.0 / scale
        hh = H / 2.0 / scale
        tx0 = int(math.floor((view.cx - hw) * n))
        tx1 = int(math.floor((view.cx + hw) * n))
        ty0 = max(0, int(math.floor((view.cy - hh) * n)))
        ty1 = min(n - 1, int(math.floor((view.cy + hh) * n)))
        return tx0, tx1, ty0, ty1

    def tiles_for(self, view, W: int, H: int) -> set[tuple[int, int, int]]:
        need = set()
        for L, _ in self.levels(view, W):
            n = 2**L
            tx0, tx1, ty0, ty1 = self.tile_range(view, W, H, L)
            for tx in range(tx0, tx1 + 1):
                for ty in range(ty0, ty1 + 1):
                    need.add((L, tx % n, ty))
        return need

    def _tile_surface(self, z: int, x: int, y: int) -> cairo.ImageSurface:
        key = (z, x, y)
        if key in self.mem:
            return self.mem[key]
        p = self.path(z, x, y)
        if not os.path.exists(p):
            self.download(z, x, y)
        if os.path.exists(p):
            im = Image.open(p).convert("RGB")
            if im.size != (TS, TS):
                im = im.resize((TS, TS), Image.Resampling.BILINEAR)
            arr = np.asarray(im, dtype=np.uint8)
        else:
            # Deep ocean fallback tile
            arr = np.full((TS, TS, 3), (12, 28, 46), dtype=np.uint8)

        bgra = np.empty((TS, TS, 4), dtype=np.uint8)
        bgra[:, :, 0] = arr[:, :, 2]
        bgra[:, :, 1] = arr[:, :, 1]
        bgra[:, :, 2] = arr[:, :, 0]
        bgra[:, :, 3] = 255
        surf = cairo.ImageSurface.create_for_data(memoryview(bgra), cairo.FORMAT_RGB24, TS, TS)
        # Keep buffer alive on surface wrapper via mem dict storing tuple? Actually store numpy copy by painting into owned surface
        owned = cairo.ImageSurface(cairo.FORMAT_RGB24, TS, TS)
        c = cairo.Context(owned)
        c.set_source_surface(surf, 0, 0)
        c.paint()
        if len(self.mem) >= self.cache_size:
            old = self.order.pop(0)
            self.mem.pop(old, None)
        self.mem[key] = owned
        self.order.append(key)
        return owned

    def _mosaic_for(self, L: int, rng: tuple[int, int, int, int]) -> cairo.ImageSurface:
        prev = self._mosaics.get(L)
        if prev is not None and prev[0] == rng:
            return prev[1]
        tx0, tx1, ty0, ty1 = rng
        n = 2**L
        mw = (tx1 - tx0 + 1) * TS
        mh = (ty1 - ty0 + 1) * TS
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, mw, mh)
        c = cairo.Context(surf)
        for tx in range(tx0, tx1 + 1):
            for ty in range(ty0, ty1 + 1):
                c.set_source_surface(self._tile_surface(L, tx % n, ty), (tx - tx0) * TS, (ty - ty0) * TS)
                c.paint()
        if len(self._mosaics) >= 3:
            self._mosaics.pop(next(iter(self._mosaics)))
        self._mosaics[L] = (rng, surf)
        return surf

    def draw(self, ctx: cairo.Context, view, W: int, H: int) -> None:
        # Deep ocean base
        ctx.set_source_rgb(0.04, 0.09, 0.16)
        ctx.paint()
        scale = W / view.w
        for L, alpha in self.levels(view, W):
            rng = self.tile_range(view, W, H, L)
            if rng[2] > rng[3]:
                continue
            surf = self._mosaic_for(L, rng)
            tx0, _, ty0, _ = rng
            wpx = TS * (2**L)
            k = scale / wpx
            ctx.save()
            ctx.translate(W / 2.0, H / 2.0)
            ctx.scale(k, k)
            ctx.translate(tx0 * TS - view.cx * wpx, ty0 * TS - view.cy * wpx)
            pat = cairo.SurfacePattern(surf)
            pat.set_filter(cairo.FILTER_GOOD)
            pat.set_extend(cairo.EXTEND_PAD)
            ctx.set_source(pat)
            if alpha >= 1.0:
                ctx.paint()
            else:
                ctx.paint_with_alpha(alpha)
            ctx.restore()
