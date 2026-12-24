"""Continuous Rubber-Sheet Area Cartogram Engine (Dougenik-Chrisman-Niemeyer algorithm in NumPy).

Morphs geographic admin1 polygons AND a matching background coordinate grid simultaneously so
viewers see space visibly inflate/shrink in proportion to population (or any numeric metric)
while preserving topological contiguity.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import cairo
import numpy as np

from .canvas import hex2rgb
from .geo import merc


def _ring_area_and_centroid(ring: np.ndarray) -> tuple[float, float, float]:
    """Signed shoelace area (magnitude) and centroid for a 2D polygon ring."""
    if len(ring) < 3:
        return 0.0, float(ring[:, 0].mean()), float(ring[:, 1].mean())
    x = ring[:, 0]
    y = ring[:, 1]
    x2 = np.roll(x, -1)
    y2 = np.roll(y, -1)
    cross = x * y2 - x2 * y
    signed = 0.5 * float(cross.sum())
    area = abs(signed)
    if area < 1e-14:
        return 0.0, float(x.mean()), float(y.mean())
    cx = float(((x + x2) * cross).sum()) / (6.0 * signed)
    cy = float(((y + y2) * cross).sum()) / (6.0 * signed)
    return area, cx, cy


def _shape_area_and_centroid(rings: list[np.ndarray]) -> tuple[float, float, float]:
    tot_a = 0.0
    wcx = 0.0
    wcy = 0.0
    for r in rings:
        a, cx, cy = _ring_area_and_centroid(r)
        tot_a += a
        wcx += a * cx
        wcy += a * cy
    if tot_a < 1e-14:
        allp = np.concatenate(rings)
        return 1e-12, float(allp[:, 0].mean()), float(allp[:, 1].mean())
    return tot_a, wcx / tot_a, wcy / tot_a


def _densify_ring(ring: np.ndarray, max_seg: float) -> np.ndarray:
    """Subdivides long polygon edges so rubber-sheet curves stay silky smooth under heavy inflation."""
    if len(ring) < 2 or max_seg <= 0:
        return ring.copy()
    out = []
    for i in range(len(ring) - 1):
        p0 = ring[i]
        p1 = ring[i + 1]
        d = float(math.hypot(p1[0] - p0[0], p1[1] - p0[1]))
        steps = max(1, min(24, int(math.ceil(d / max_seg))))
        for s in range(steps):
            u = s / steps
            out.append(p0 * (1.0 - u) + p1 * u)
    out.append(ring[-1])
    return np.asarray(out, dtype=np.float64)


@dataclass
class CartogramRegion:
    name: str
    value: float
    orig_rings: list[np.ndarray]
    morphed_rings: list[np.ndarray]
    orig_centroid: tuple[float, float]
    morphed_centroid: tuple[float, float]
    orig_share: float
    morphed_share: float

    def rings_at(self, morph: float) -> list[np.ndarray]:
        m = float(morph)
        if abs(m) < 1e-4:
            return self.orig_rings
        if abs(m - 1.0) < 1e-4:
            return self.morphed_rings
        return [o * (1.0 - m) + d * m for o, d in zip(self.orig_rings, self.morphed_rings)]

    def centroid_at(self, morph: float) -> tuple[float, float]:
        m = float(morph)
        return (
            self.orig_centroid[0] * (1.0 - m) + self.morphed_centroid[0] * m,
            self.orig_centroid[1] * (1.0 - m) + self.morphed_centroid[1] * m,
        )


@dataclass
class CartogramModel:
    regions: dict[str, CartogramRegion]
    orig_grid: list[np.ndarray]
    morphed_grid: list[np.ndarray]

    def grid_at(self, morph: float) -> list[np.ndarray]:
        m = float(morph)
        if abs(m) < 1e-4:
            return self.orig_grid
        if abs(m - 1.0) < 1e-4:
            return self.morphed_grid
        return [o * (1.0 - m) + d * m for o, d in zip(self.orig_grid, self.morphed_grid)]

    def draw_grid(
        self,
        fr,
        morph: float = 0.0,
        color: str = "#8FD3F4",
        width: float = 1.4,
        alpha: float = 0.28,
    ) -> None:
        if alpha <= 0.005:
            return
        c = fr.ctx
        r, g, b = hex2rgb(color)
        c.save()
        c.set_source_rgba(r, g, b, alpha)
        c.set_line_width(width)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for line in self.grid_at(morph):
            s = fr.to_screen(line)
            c.new_path()
            c.move_to(float(s[0, 0]), float(s[0, 1]))
            for x, y in s[1:]:
                c.line_to(float(x), float(y))
            c.stroke()
        c.restore()


def build_cartogram(
    shapes: list,
    values: dict[str, float],
    iters: int = 18,
    grid_lon: tuple[float, float, int] = (124.5, 131.0, 14),
    grid_lat: tuple[float, float, int] = (32.8, 39.2, 16),
    max_seg: float = 0.00055,
) -> CartogramModel:
    """Computes a smooth Dougenik-Chrisman-Niemeyer continuous area cartogram in Mercator space."""
    # 1. Densify province rings so rubber-sheet inflation is silky smooth
    names: list[str] = []
    vals: list[float] = []
    orig_rings_list: list[list[np.ndarray]] = []
    cur_rings_list: list[list[np.ndarray]] = []

    for sh in shapes:
        v = float(values.get(sh.name, 1.0))
        d_rings = [_densify_ring(r, max_seg=max_seg) for r in sh.merc_rings]
        names.append(sh.name)
        vals.append(max(1e-6, v))
        orig_rings_list.append([r.copy() for r in d_rings])
        cur_rings_list.append([r.copy() for r in d_rings])

    # 2. Build matching Mercator distortion grid lines (vertical + horizontal)
    lons = np.linspace(grid_lon[0], grid_lon[1], grid_lon[2])
    lats = np.linspace(grid_lat[0], grid_lat[1], grid_lat[2])
    orig_grid: list[np.ndarray] = []
    for lo in lons:
        pts = np.asarray([merc(float(lo), float(la)) for la in np.linspace(grid_lat[0], grid_lat[1], 48)], dtype=np.float64)
        orig_grid.append(pts)
    for la in lats:
        pts = np.asarray([merc(float(lo), float(la)) for lo in np.linspace(grid_lon[0], grid_lon[1], 42)], dtype=np.float64)
        orig_grid.append(pts)
    cur_grid = [g.copy() for g in orig_grid]

    # Pack all vertices into one contiguous Nx2 array for blazing fast vectorized iterations
    slices_shapes: list[list[tuple[int, int]]] = []
    slices_grid: list[tuple[int, int]] = []
    chunks: list[np.ndarray] = []
    cursor = 0
    for rlist in cur_rings_list:
        s_list = []
        for r in rlist:
            n = len(r)
            chunks.append(r)
            s_list.append((cursor, cursor + n))
            cursor += n
        slices_shapes.append(s_list)
    for g in cur_grid:
        n = len(g)
        chunks.append(g)
        slices_grid.append((cursor, cursor + n))
        cursor += n

    pts_all = np.vstack(chunks)
    n_shapes = len(names)
    val_arr = np.asarray(vals, dtype=np.float64)
    val_total = float(val_arr.sum())

    # Record initial areas & centroids
    orig_areas = np.zeros(n_shapes, dtype=np.float64)
    orig_centroids: list[tuple[float, float]] = []
    for i in range(n_shapes):
        rings_i = [pts_all[a:b] for a, b in slices_shapes[i]]
        a, cx, cy = _shape_area_and_centroid(rings_i)
        orig_areas[i] = a
        orig_centroids.append((cx, cy))
    orig_total_area = float(orig_areas.sum())

    # 3. Iterative Dougenik-Chrisman-Niemeyer rubber-sheet morphing
    for _ in range(iters):
        areas = np.zeros(n_shapes, dtype=np.float64)
        cxs = np.zeros(n_shapes, dtype=np.float64)
        cys = np.zeros(n_shapes, dtype=np.float64)
        for i in range(n_shapes):
            rings_i = [pts_all[a:b] for a, b in slices_shapes[i]]
            a, cx, cy = _shape_area_and_centroid(rings_i)
            areas[i] = max(1e-12, a)
            cxs[i] = cx
            cys[i] = cy

        tot_area = float(areas.sum())
        desired = tot_area * (val_arr / val_total)
        radii = np.sqrt(areas / math.pi)
        masses = np.sqrt(desired / math.pi) - radii
        size_errors = np.maximum(areas, desired) / np.minimum(areas, desired)
        force_reduction = 1.0 / (1.0 + float(np.mean(size_errors)))

        # Accumulate radial displacement across all polygons simultaneously
        dx_acc = np.zeros(len(pts_all), dtype=np.float64)
        dy_acc = np.zeros(len(pts_all), dtype=np.float64)

        px = pts_all[:, 0]
        py = pts_all[:, 1]

        for j in range(n_shapes):
            mass_j = masses[j]
            if abs(mass_j) < 1e-10:
                continue
            r_j = max(1e-6, radii[j])
            vx = px - cxs[j]
            vy = py - cys[j]
            dist = np.hypot(vx, vy)
            safe_d = np.where(dist > 1e-10, dist, 1.0)

            inside = dist < r_j
            ratio = np.where(inside, dist / r_j, 1.0)
            f_in = mass_j * (ratio * ratio) * (4.0 - 3.0 * ratio)
            f_out = mass_j * (r_j / safe_d)
            mag = np.where(inside, f_in, f_out) * force_reduction
            mag = np.where(dist > 1e-10, mag, 0.0)

            dx_acc += mag * (vx / safe_d)
            dy_acc += mag * (vy / safe_d)

        pts_all[:, 0] += dx_acc * 0.85
        pts_all[:, 1] += dy_acc * 0.85

    # Re-center & lightly re-scale morphed Korea so overall visual center matches original Korea!
    orig_all_shape_pts = np.vstack([r for rl in orig_rings_list for r in rl])
    morph_all_shape_pts = pts_all[: slices_shapes[-1][-1][1]]
    o_cx, o_cy = float(orig_all_shape_pts[:, 0].mean()), float(orig_all_shape_pts[:, 1].mean())
    m_cx, m_cy = float(morph_all_shape_pts[:, 0].mean()), float(morph_all_shape_pts[:, 1].mean())
    o_span = float(max(np.ptp(orig_all_shape_pts[:, 0]), np.ptp(orig_all_shape_pts[:, 1])))
    m_span = float(max(np.ptp(morph_all_shape_pts[:, 0]), np.ptp(morph_all_shape_pts[:, 1])))
    fit_k = (o_span / max(1e-6, m_span)) * 1.06
    pts_all[:, 0] = o_cx + (pts_all[:, 0] - m_cx) * fit_k
    pts_all[:, 1] = o_cy + (pts_all[:, 1] - m_cy) * fit_k

    # 4. Unpack morphed regions and verify shares
    final_areas = np.zeros(n_shapes, dtype=np.float64)
    final_centroids: list[tuple[float, float]] = []
    morphed_rings_all: list[list[np.ndarray]] = []
    for i in range(n_shapes):
        m_rings = [pts_all[a:b].copy() for a, b in slices_shapes[i]]
        a, cx, cy = _shape_area_and_centroid(m_rings)
        final_areas[i] = a
        final_centroids.append((cx, cy))
        morphed_rings_all.append(m_rings)
    final_total = max(1e-12, float(final_areas.sum()))

    regions: dict[str, CartogramRegion] = {}
    for i, nm in enumerate(names):
        regions[nm] = CartogramRegion(
            name=nm,
            value=vals[i],
            orig_rings=orig_rings_list[i],
            morphed_rings=morphed_rings_all[i],
            orig_centroid=orig_centroids[i],
            morphed_centroid=final_centroids[i],
            orig_share=float(orig_areas[i] / max(1e-12, orig_total_area)),
            morphed_share=float(final_areas[i] / final_total),
        )

    morphed_grid = [pts_all[a:b].copy() for a, b in slices_grid]
    return CartogramModel(regions=regions, orig_grid=orig_grid, morphed_grid=morphed_grid)
