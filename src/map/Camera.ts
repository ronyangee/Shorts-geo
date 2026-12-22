import { CameraKeyframe, EntityItem } from "../schemas/episode";
import { LAYOUT } from "../theme/tokens";
import { LonLat, MapProjectionContext, WorldPoint } from "./Projection";

export interface CameraState {
  centerWorld: WorldPoint;
  zoom: number;
  viewportCenter: [number, number];
}

function resolveKeyframeCenter(
  kf: CameraKeyframe,
  entities: EntityItem[],
  proj: MapProjectionContext
): WorldPoint {
  if (kf.centerEntityId) {
    const ent = entities.find((e) => e.id === kf.centerEntityId);
    if (!ent) {
      throw new Error(`Camera keyframe references missing entity: ${kf.centerEntityId}`);
    }
    return proj.project(ent.coords as LonLat);
  }
  if (kf.centerCoords) {
    return proj.project(kf.centerCoords as LonLat);
  }
  return [LAYOUT.mapWindow.centerX, LAYOUT.mapWindow.centerY];
}

/**
 * Compute PCHIP (Piecewise Cubic Hermite Interpolating Polynomial) tangents
 * matching GeoMotion_Busan.md Section 4 so continuous multi-keyframe pans
 * never stop unnecessarily at intermediate keyframes.
 */
function computePchipSlopes(t: number[], v: number[]): number[] {
  const n = t.length;
  if (n < 2) return [0];
  const h: number[] = [];
  const d: number[] = [];
  for (let i = 0; i < n - 1; i++) {
    const dt = Math.max(1e-6, t[i + 1] - t[i]);
    h.push(dt);
    d.push((v[i + 1] - v[i]) / dt);
  }

  if (n === 2) {
    return [d[0], d[0]];
  }

  const m = new Array<number>(n).fill(0);

  // Interior slopes
  for (let i = 1; i < n - 1; i++) {
    if (d[i - 1] * d[i] <= 0) {
      m[i] = 0;
    } else {
      const w1 = 2 * h[i] + h[i - 1];
      const w2 = h[i] + 2 * h[i - 1];
      m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i]);
    }
  }

  // Endpoint 0
  let m0 = ((2 * h[0] + h[1]) * d[0] - h[0] * d[1]) / (h[0] + h[1]);
  if (Math.sign(m0) !== Math.sign(d[0])) {
    m0 = 0;
  } else if (Math.sign(d[0]) !== Math.sign(d[1]) && Math.abs(m0) > 3 * Math.abs(d[0])) {
    m0 = 3 * d[0];
  }
  m[0] = m0;

  // Endpoint n - 1
  const k = n - 2;
  let mn = ((2 * h[k] + h[k - 1]) * d[k] - h[k] * d[k - 1]) / (h[k] + h[k - 1]);
  if (Math.sign(mn) !== Math.sign(d[k])) {
    mn = 0;
  } else if (Math.sign(d[k]) !== Math.sign(d[k - 1]) && Math.abs(mn) > 3 * Math.abs(d[k])) {
    mn = 3 * d[k];
  }
  m[n - 1] = mn;

  return m;
}

function evalPchip(tArr: number[], vArr: number[], mArr: number[], t: number): number {
  const n = tArr.length;
  if (t <= tArr[0]) return vArr[0];
  if (t >= tArr[n - 1]) return vArr[n - 1];

  let i = 0;
  for (let idx = 0; idx < n - 1; idx++) {
    if (t >= tArr[idx] && t <= tArr[idx + 1]) {
      i = idx;
      break;
    }
  }

  const h = Math.max(1e-6, tArr[i + 1] - tArr[i]);
  const u = (t - tArr[i]) / h;
  const u2 = u * u;
  const u3 = u2 * u;

  const h00 = 2 * u3 - 3 * u2 + 1;
  const h10 = u3 - 2 * u2 + u;
  const h01 = -2 * u3 + 3 * u2;
  const h11 = u3 - u2;

  return h00 * vArr[i] + h10 * h * mArr[i] + h01 * vArr[i + 1] + h11 * h * mArr[i + 1];
}

export function evaluateCamera(
  keyframes: CameraKeyframe[],
  entities: EntityItem[],
  proj: MapProjectionContext,
  frame: number
): CameraState {
  const sorted = [...keyframes].sort((a, b) => a.frame - b.frame);
  const viewportCenter: [number, number] = [
    LAYOUT.mapWindow.centerX,
    LAYOUT.mapWindow.centerY,
  ];

  if (sorted.length === 0) {
    return { centerWorld: viewportCenter, zoom: 1, viewportCenter };
  }
  if (sorted.length === 1 || frame <= sorted[0].frame) {
    return {
      centerWorld: resolveKeyframeCenter(sorted[0], entities, proj),
      zoom: sorted[0].zoom,
      viewportCenter,
    };
  }
  if (frame >= sorted[sorted.length - 1].frame) {
    const last = sorted[sorted.length - 1];
    return {
      centerWorld: resolveKeyframeCenter(last, entities, proj),
      zoom: last.zoom,
      viewportCenter,
    };
  }

  const tArr = sorted.map((k) => k.frame);
  const centers = sorted.map((k) => resolveKeyframeCenter(k, entities, proj));
  const xArr = centers.map((c) => c[0]);
  const yArr = centers.map((c) => c[1]);
  const logZArr = sorted.map((k) => Math.log(Math.max(1e-4, k.zoom)));

  const mx = computePchipSlopes(tArr, xArr);
  const my = computePchipSlopes(tArr, yArr);
  const mz = computePchipSlopes(tArr, logZArr);

  const cx = evalPchip(tArr, xArr, mx, frame);
  const cy = evalPchip(tArr, yArr, my, frame);
  const zoom = Math.exp(evalPchip(tArr, logZArr, mz, frame));

  return { centerWorld: [cx, cy], zoom, viewportCenter };
}

export function worldToScreen(
  worldPt: WorldPoint,
  camera: CameraState
): [number, number] {
  return [
    (worldPt[0] - camera.centerWorld[0]) * camera.zoom + camera.viewportCenter[0],
    (worldPt[1] - camera.centerWorld[1]) * camera.zoom + camera.viewportCenter[1],
  ];
}
