"""Geography loader, Web-Mercator projection, spherical true-size moves, and Korean lookup.

Combines:
- LazyMapLayers offline Natural Earth country / admin1 polygons & Korean labels.json
- ozguryrr-design/map-shorts spherical true-size re-projection (Shape.moved_to)
"""
from __future__ import annotations

import json
import math
import os
import pickle
from typing import Iterable

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEO_DIR = os.path.join(ROOT, "data", "geo")
CACHE_DIR = os.path.join(ROOT, "data", "cache")
MAX_LAT = 85.05112878


# ------------------------------------------------------------------ projection
def merc(lon, lat):
    """(lon, lat) in degrees -> normalized Web Mercator (x, y) in [0, 1]."""
    lon_a = np.asarray(lon, dtype=np.float64)
    lat_a = np.clip(np.asarray(lat, dtype=np.float64), -MAX_LAT, MAX_LAT)
    x = (lon_a + 180.0) / 360.0
    r = np.radians(lat_a)
    y = (1.0 - np.log(np.tan(r) + 1.0 / np.cos(r)) / math.pi) / 2.0
    return x, y


def inv_merc(x, y):
    """Normalized Web Mercator (x, y) -> (lon, lat) in degrees."""
    lon = np.asarray(x, dtype=np.float64) * 360.0 - 180.0
    lat = np.degrees(np.arctan(np.sinh(math.pi * (1.0 - 2.0 * np.asarray(y, dtype=np.float64)))))
    return lon, lat


def true_size_move(lon, lat, lon0: float, lat0: float, lon1: float, lat1: float):
    """Spherical rotation moving centroid (lon0, lat0) -> (lon1, lat1) preserving true Earth size."""
    lam = np.radians(np.asarray(lon, dtype=np.float64) - lon0)
    phi = np.radians(np.asarray(lat, dtype=np.float64))
    x = np.cos(phi) * np.cos(lam)
    y = np.cos(phi) * np.sin(lam)
    z = np.sin(phi)
    d = math.radians(lat1 - lat0)
    cd, sd = math.cos(d), math.sin(d)
    x2 = x * cd - z * sd
    z2 = x * sd + z * cd
    lat2 = np.degrees(np.arcsin(np.clip(z2, -1.0, 1.0)))
    lon2 = np.degrees(np.arctan2(y, x2)) + lon1
    return lon2, lat2


def _ring_area_deg2(ring: np.ndarray) -> float:
    x = ring[:, 0]
    y = ring[:, 1]
    return float(abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) * 0.5)


# ------------------------------------------------------------------ Shape
class Shape:
    """Multi-ring geographic polygon in (lon, lat) with Mercator & spherical true-size helpers."""

    def __init__(self, rings: Iterable, name: str = "", min_area: float = 0.0):
        self.name = name
        cleaned = []
        for r in rings:
            arr = np.asarray(r, dtype=np.float64)
            if arr.ndim == 2 and len(arr) >= 3:
                if min_area <= 0 or _ring_area_deg2(arr) >= min_area:
                    cleaned.append(arr)
        if not cleaned:
            # Keep largest ring even if below threshold so small islands never vanish
            cand = [np.asarray(r, dtype=np.float64) for r in rings if len(r) >= 3]
            if cand:
                cleaned = [max(cand, key=_ring_area_deg2)]
        self.rings = cleaned
        self._merc = None
        self.centroid = self._compute_centroid()

    def _compute_centroid(self) -> tuple[float, float]:
        if not self.rings:
            return (0.0, 0.0)
        lat0 = float(np.mean(np.concatenate([r[:, 1] for r in self.rings])))
        k = max(0.05, math.cos(math.radians(lat0)))
        A = Cx = Cy = 0.0
        for r in self.rings:
            x = r[:, 0] * k
            y = r[:, 1]
            x1, y1 = np.roll(x, -1), np.roll(y, -1)
            c = x * y1 - x1 * y
            a = float(c.sum()) / 2.0
            A += a
            Cx += float(((x + x1) * c).sum()) / 6.0
            Cy += float(((y + y1) * c).sum()) / 6.0
        if abs(A) < 1e-12:
            allp = np.concatenate(self.rings)
            return float(allp[:, 0].mean()), float(allp[:, 1].mean())
        return float(Cx / A / k), float(Cy / A)

    @property
    def merc_rings(self) -> list[np.ndarray]:
        if self._merc is None:
            self._merc = [np.stack(merc(r[:, 0], r[:, 1]), axis=1) for r in self.rings]
        return self._merc

    def bbox_merc(self) -> tuple[float, float, float, float]:
        allp = np.concatenate(self.merc_rings)
        return (
            float(allp[:, 0].min()),
            float(allp[:, 1].min()),
            float(allp[:, 0].max()),
            float(allp[:, 1].max()),
        )

    def moved_to(self, lon1: float, lat1: float) -> list[np.ndarray]:
        """Return Mercator rings of this shape moved spherically so its centroid sits at (lon1, lat1)."""
        lon0, lat0 = self.centroid
        out = []
        for r in self.rings:
            lo, la = true_size_move(r[:, 0], r[:, 1], lon0, lat0, lon1, lat1)
            out.append(np.stack(merc(lo, la), axis=1))
        return out


def union(shapes: list[Shape], name: str = "") -> Shape:
    rings = [r for s in shapes for r in s.rings]
    return Shape(rings, name=name)


# ------------------------------------------------------------------ Offline data loaders
_CC_CACHE = None
_LABELS_CACHE = None
_BORDERS_CACHE = None


def _country_codes():
    global _CC_CACHE
    if _CC_CACHE is None:
        with open(os.path.join(GEO_DIR, "country-codes.json"), encoding="utf-8") as f:
            _CC_CACHE = json.load(f)["countries"]
    return _CC_CACHE


def _labels_db():
    global _LABELS_CACHE
    if _LABELS_CACHE is None:
        with open(os.path.join(GEO_DIR, "labels.json"), encoding="utf-8") as f:
            _LABELS_CACHE = json.load(f)
    return _LABELS_CACHE


def _extract_lml_rings(polygons) -> list:
    """LazyMapLayers stores polygons as [poly][ring][[lon, lat], ...]. Flatten to list of rings."""
    rings = []
    for poly in polygons:
        for ring in poly:
            if len(ring) >= 3:
                rings.append(ring)
    return rings


KO_COUNTRY_ALIASES = {
    "호주": "AUS",
    "오스트레일리아": "AUS",
    "한국": "KOR",
    "대한민국": "KOR",
    "미국": "USA",
    "영국": "GBR",
    "일본": "JPN",
    "중국": "CHN",
    "독일": "DEU",
    "프랑스": "FRA",
    "러시아": "RUS",
    "인도": "IND",
    "캐나다": "CAN",
    "브라질": "BRA",
    "튀르키예": "TUR",
    "터키": "TUR",
}


def resolve_country_iso3(query: str) -> str:
    """Resolves ISO3, ISO2, English name, or Korean name (via LazyMapLayers labels.json) -> ISO3."""
    q = query.strip()
    if q in KO_COUNTRY_ALIASES:
        return KO_COUNTRY_ALIASES[q]
    q_up = q.upper()
    q_lo = q.lower()

    # 1. Exact ISO3 file match
    if os.path.exists(os.path.join(GEO_DIR, "countries", f"{q_up}.json")):
        return q_up

    # 2. country-codes.json lookup
    for entry in _country_codes():
        if entry.get("iso3") == q_up or entry.get("iso2") == q_up or entry.get("code") == q_up:
            return entry["code"]
        for nm in entry.get("names", []):
            if nm.lower() == q_lo:
                return entry["code"]

    # 3. Korean / multilingual labels.json lookup
    db = _labels_db()
    for c in db.get("countries", []):
        names = c.get("names", {})
        for v in names.values():
            if v.lower() == q_lo:
                return c["country"]
    # Partial match fallback
    for c in db.get("countries", []):
        names = c.get("names", {})
        if q_lo in names.get("ko", "").lower() or q_lo in names.get("en", "").lower():
            return c["country"]

    raise KeyError(f"Country not found: {query!r}")


def country(query: str, min_area: float = 0.002) -> Shape:
    """Load an offline Natural Earth country polygon by ISO3, English, or Korean name."""
    iso3 = resolve_country_iso3(query)
    path = os.path.join(GEO_DIR, "countries", f"{iso3}.json")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return Shape(_extract_lml_rings(data["polygons"]), name=data.get("name", iso3), min_area=min_area)


def admin1(name_query: str, country_query: str, min_area: float = 0.001) -> Shape:
    """Load an offline Admin-1 state/province polygon (e.g. admin1('Western Australia', 'AUS'))."""
    iso3 = resolve_country_iso3(country_query)
    path = os.path.join(GEO_DIR, "admin1", f"{iso3}.json")
    if not os.path.exists(path):
        raise FileNotFoundError(f"No admin1 file for {iso3}")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    q_lo = name_query.strip().lower()
    # Exact match first
    for feat in data.get("features", []):
        if feat.get("name", "").lower() == q_lo or feat.get("id", "").lower() == q_lo:
            return Shape(_extract_lml_rings(feat["polygons"]), name=feat["name"], min_area=min_area)
    # Substring fallback
    for feat in data.get("features", []):
        if q_lo in feat.get("name", "").lower():
            return Shape(_extract_lml_rings(feat["polygons"]), name=feat["name"], min_area=min_area)
    raise KeyError(f"Admin1 {name_query!r} not found in {iso3}")


def country_admin1_shapes(country_query: str, min_area: float = 0.002) -> list[Shape]:
    """Load all Admin-1 state/province shapes for a country (ideal for vintage/historical border lines)."""
    iso3 = resolve_country_iso3(country_query)
    path = os.path.join(GEO_DIR, "admin1", f"{iso3}.json")
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return [
        Shape(_extract_lml_rings(feat["polygons"]), name=feat.get("name", ""), min_area=min_area)
        for feat in data.get("features", [])
        if feat.get("polygons")
    ]


def buffer_polygon_km(shape: Shape, km: float = 22.224, simplify_deg: float = 0.03) -> Shape:
    """P1 maritime / territorial water buffer (default 12 NM = 22.224 km) using Shapely + PyProj AEQD projection."""
    from pyproj import CRS, Transformer
    from shapely.geometry import MultiPolygon, Polygon
    from shapely.ops import transform as shp_transform, unary_union

    clon, clat = shape.centroid
    aeqd = CRS.from_proj4(f"+proj=aeqd +lat_0={clat:.6f} +lon_0={clon:.6f} +units=m +datum=WGS84")
    wgs84 = CRS.from_epsg(4326)
    to_m = Transformer.from_crs(wgs84, aeqd, always_xy=True).transform
    to_ll = Transformer.from_crs(aeqd, wgs84, always_xy=True).transform

    polys = []
    for ring in shape.rings:
        if len(ring) >= 4:
            p = Polygon([(float(x), float(y)) for x, y in ring]).buffer(0)
            if not p.is_empty:
                polys.append(p)
    if not polys:
        return shape

    merged_m = shp_transform(to_m, unary_union(polys))
    buffered_m = merged_m.buffer(km * 1000.0)
    buffered_ll = shp_transform(to_ll, buffered_m)
    if simplify_deg > 0:
        buffered_ll = buffered_ll.simplify(simplify_deg, preserve_topology=True)

    geoms = list(buffered_ll.geoms) if isinstance(buffered_ll, MultiPolygon) else [buffered_ll]
    out_rings: list[np.ndarray] = []
    for g in geoms:
        if isinstance(g, Polygon) and len(g.exterior.coords) >= 4:
            out_rings.append(np.asarray(g.exterior.coords, dtype=np.float64))
    return Shape(out_rings, name=f"{shape.name}_buf_{km:.1f}km", min_area=0.0001)



def all_borders() -> list[np.ndarray]:
    """Load global Natural Earth country border polylines in normalized Mercator coordinates."""
    global _BORDERS_CACHE
    if _BORDERS_CACHE is not None:
        return _BORDERS_CACHE
    os.makedirs(CACHE_DIR, exist_ok=True)
    pk = os.path.join(CACHE_DIR, "borders_merc.pkl")
    if os.path.exists(pk):
        with open(pk, "rb") as f:
            _BORDERS_CACHE = pickle.load(f)
            return _BORDERS_CACHE

    with open(os.path.join(GEO_DIR, "borders.geojson"), encoding="utf-8") as f:
        gj = json.load(f)

    lines = []
    for feat in gj.get("features", []):
        geom = feat.get("geometry", {})
        gtype = geom.get("type")
        coords = geom.get("coordinates", [])
        raw_lines = [coords] if gtype == "LineString" else coords if gtype == "MultiLineString" else []
        for ln in raw_lines:
            arr = np.asarray(ln, dtype=np.float64)
            if len(arr) >= 2:
                mx, my = merc(arr[:, 0], arr[:, 1])
                lines.append(np.stack([mx, my], axis=1))
    with open(pk, "wb") as f:
        pickle.dump(lines, f)
    _BORDERS_CACHE = lines
    return lines


def find_place(query: str, limit: int = 12) -> list[dict]:
    """Search countries, admin1 states, and cities in Korean or English."""
    q_raw = query.strip()
    q = q_raw.lower()
    alias_iso3 = KO_COUNTRY_ALIASES.get(q_raw)
    results = []
    db = _labels_db()

    for c in db.get("countries", []):
        names = c.get("names", {})
        iso3 = c.get("country", "")
        if (alias_iso3 and iso3 == alias_iso3) or q in names.get("ko", "").lower() or q in names.get("en", "").lower() or q == iso3.lower():
            results.append(
                dict(kind="country", iso3=iso3, ko=names.get("ko", ""), en=names.get("en", ""),
                     lat=c["lat"], lng=c["lng"])
            )

    # Search admin1 states/provinces with both English (n) and Korean (a.ko)
    idx_path = os.path.join(GEO_DIR, "admin1-index.json")
    if os.path.exists(idx_path):
        with open(idx_path, encoding="utf-8") as f:
            a1 = json.load(f)
        for e in a1.get("provinces", []):
            en_name = str(e.get("n", ""))
            ko_name = str(e.get("a", {}).get("ko", ""))
            if q in en_name.lower() or (ko_name and q in ko_name.lower()):
                results.append(dict(kind="admin1", country=e.get("c", ""), en=en_name, ko=ko_name))

    for p in db.get("places", []):
        names = p.get("names", {})
        if q in names.get("ko", "").lower() or q in names.get("en", "").lower():
            results.append(
                dict(kind="city", country=p.get("country"), ko=names.get("ko", ""), en=names.get("en", ""),
                     lat=p["lat"], lng=p["lng"], pop=p.get("population", 0))
            )

    return results[:limit]
