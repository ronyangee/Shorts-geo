import React from "react";
import type { FeatureCollection, Geometry } from "geojson";
import { geoContains } from "d3-geo";
import { MapProjectionContext, LonLat } from "../map/Projection";
import { RegionItem } from "../schemas/episode";
import { findFeatureById } from "../map/MapDataLoader";
import { THEME_V2 } from "../theme/tokens";

// Deterministic PRNG (Mulberry32)
function mulberry32(seedStr: string) {
  let h = 1779033703 ^ seedStr.length;
  for (let i = 0; i < seedStr.length; i++) {
    h = Math.imul(h ^ seedStr.charCodeAt(i), 3432918353);
    h = (h << 13) | (h >>> 19);
  }
  return function () {
    h = Math.imul(h ^ (h >>> 16), 2246822507);
    h = Math.imul(h ^ (h >>> 13), 3266489909);
    return ((h ^= h >>> 16) >>> 0) / 4294967296;
  };
}

export const ClimateParticlesLayer: React.FC<{
  dataset: FeatureCollection<Geometry>;
  region: RegionItem;
  mode: "heat" | "snow";
  count: number;
  seed: string;
  proj: MapProjectionContext;
  zoom: number;
  frame: number;
  opacity: number;
}> = ({ dataset, region, mode, count, seed, proj, zoom, frame, opacity }) => {
  if (opacity <= 0.01) return null;
  const feat = findFeatureById(dataset, region.featureId);
  if (!feat) return null;

  const bounds = proj.pathGenerator.bounds(feat);
  const [[x0, y0], [x1, y1]] = bounds;
  const rand = mulberry32(seed);
  const clipId = `clip-particles-${region.id}-${seed}`;
  const regionPath = proj.pathGenerator(feat) ?? "";

  // Generate deterministic points in lon/lat bounding box inside polygon
  const particles: { x: number; y: number; phase: number; size: number }[] = [];
  let attempts = 0;
  // Use rough lon/lat bounds from world bounds fallback or sample in [-10..15, 40..55]
  while (particles.length < count && attempts < count * 20) {
    attempts++;
    const px = x0 + rand() * (x1 - x0);
    const py = y0 + rand() * (y1 - y0);
    const phase = rand() * Math.PI * 2;
    const size = mode === "heat" ? 4 + rand() * 3.5 : 8 + rand() * 5;
    particles.push({ x: px, y: py, phase, size });
  }

  return (
    <g opacity={opacity}>
      <defs>
        <clipPath id={clipId}>
          <path d={regionPath} />
        </clipPath>
      </defs>
      <g clipPath={`url(#${clipId})`}>
        {particles.map((p, idx) => {
          const t = frame / 30;
          if (mode === "heat") {
            const dy = Math.sin(t * 2.2 + p.phase) * (5 / zoom);
            const a = 0.4 + 0.45 * (0.5 + 0.5 * Math.sin(t * 3.1 + p.phase));
            return (
              <circle
                key={idx}
                cx={p.x}
                cy={p.y + dy}
                r={p.size / zoom}
                fill={THEME_V2.heatGlow}
                fillOpacity={a}
              />
            );
          }
          // Snow mode
          const dx = Math.sin(t * 1.4 + p.phase) * (6 / zoom);
          const dy = ((t * 10 + idx * 13) % 40 - 20) / zoom;
          const r = p.size / zoom;
          return (
            <g
              key={idx}
              transform={`translate(${p.x + dx}, ${p.y + dy})`}
              stroke={THEME_V2.iceGlow}
              strokeWidth={1.6 / zoom}
              strokeOpacity={0.85}
            >
              <line x1={-r * 0.5} y1={0} x2={r * 0.5} y2={0} />
              <line x1={0} y1={-r * 0.5} x2={0} y2={r * 0.5} />
            </g>
          );
        })}
      </g>
    </g>
  );
};
