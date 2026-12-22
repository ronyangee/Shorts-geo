import React from "react";
import type { Feature, FeatureCollection, Geometry } from "geojson";
import { MapProjectionContext } from "../map/Projection";
import { BoundaryItem, RegionItem } from "../schemas/episode";
import { THEME_V2, toneToColor } from "../theme/tokens";
import { findFeatureById } from "../map/MapDataLoader";

export interface ActiveRegionState {
  id: string;
  opacity: number;
  glow: boolean;
}

export interface ActiveBoundaryState {
  id: string;
  progress: number;
}

export const RegionLayer: React.FC<{
  dataset: FeatureCollection<Geometry>;
  regions: RegionItem[];
  activeRegions: ActiveRegionState[];
  boundaries: BoundaryItem[];
  activeBoundaries: ActiveBoundaryState[];
  proj: MapProjectionContext;
  zoom: number;
}> = ({
  dataset,
  regions,
  activeRegions,
  boundaries,
  activeBoundaries,
  proj,
  zoom,
}) => {
  // Base coastlines / country borders
  const baseFeatures = dataset.features;

  return (
    <g>
      <defs>
        <filter id="region-glow-filter" x="-25%" y="-25%" width="150%" height="150%">
          <feGaussianBlur stdDeviation={10 / zoom} result="blur" />
          <feMerge>
            <feMergeNode in="blur" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
        <filter id="boundary-glow-filter" x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation={8 / zoom} result="blur" />
          <feMerge>
            <feMergeNode in="blur" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
      </defs>

      {/* Subtle base admin0 borders */}
      <g>
        {baseFeatures.map((feat: Feature<Geometry>, idx: number) => {
          const d = proj.pathGenerator(feat) ?? "";
          if (!d) return null;
          return (
            <path
              key={String(feat.id ?? idx)}
              d={d}
              fill="none"
              stroke={THEME_V2.border}
              strokeOpacity={0.42}
              strokeWidth={1.3 / zoom}
              strokeLinejoin="round"
            />
          );
        })}
      </g>

      {/* Active highlighted regions (translucent so satellite relief shows through) */}
      <g>
        {activeRegions.map((ar) => {
          const reg = regions.find((r) => r.id === ar.id);
          if (!reg || ar.opacity <= 0.01) return null;
          const feat = findFeatureById(dataset, reg.featureId);
          if (!feat) return null;
          const d = proj.pathGenerator(feat) ?? "";
          const color = toneToColor(reg.tone);
          return (
            <g key={reg.id}>
              <path
                d={d}
                fill={color}
                fillOpacity={ar.opacity}
                stroke={ar.glow ? color : THEME_V2.outlineWhite}
                strokeWidth={(ar.glow ? 3.2 : 2.2) / zoom}
                strokeOpacity={Math.min(1, ar.opacity * 1.4)}
                strokeLinejoin="round"
                filter={ar.glow ? "url(#region-glow-filter)" : undefined}
              />
              {ar.glow && (
                <path
                  d={d}
                  fill="none"
                  stroke={THEME_V2.outlineWhite}
                  strokeWidth={2.0 / zoom}
                  strokeOpacity={0.9}
                  strokeLinejoin="round"
                />
              )}
            </g>
          );
        })}
      </g>

      {/* Active boundary traces */}
      <g>
        {activeBoundaries.map((ab) => {
          const b = boundaries.find((item) => item.id === ab.id);
          if (!b || ab.progress <= 0) return null;
          const pts = b.coords.map((c) => proj.project(c as [number, number]));
          if (pts.length < 2) return null;

          // Compute total length and prefix up to ab.progress
          const segLens: number[] = [];
          let totalLen = 0;
          for (let i = 0; i < pts.length - 1; i++) {
            const dx = pts[i + 1][0] - pts[i][0];
            const dy = pts[i + 1][1] - pts[i][1];
            const l = Math.hypot(dx, dy);
            segLens.push(l);
            totalLen += l;
          }
          const targetLen = totalLen * Math.min(1, ab.progress);
          const outPts: [number, number][] = [pts[0]];
          let acc = 0;
          for (let i = 0; i < segLens.length; i++) {
            const l = segLens[i];
            if (acc + l <= targetLen) {
              outPts.push(pts[i + 1]);
              acc += l;
            } else {
              const rem = l > 0 ? (targetLen - acc) / l : 0;
              outPts.push([
                pts[i][0] + (pts[i + 1][0] - pts[i][0]) * rem,
                pts[i][1] + (pts[i + 1][1] - pts[i][1]) * rem,
              ]);
              break;
            }
          }

          const d = outPts
            .map((p, idx) => `${idx === 0 ? "M" : "L"} ${p[0].toFixed(2)} ${p[1].toFixed(2)}`)
            .join(" ");
          const color = toneToColor(b.tone);

          return (
            <g key={b.id} filter="url(#boundary-glow-filter)">
              <path
                d={d}
                fill="none"
                stroke={color}
                strokeWidth={6 / zoom}
                strokeLinecap="round"
                strokeDasharray={b.style === "dashed" ? `${12 / zoom} ${6 / zoom}` : undefined}
              />
              <path
                d={d}
                fill="none"
                stroke={THEME_V2.outlineWhite}
                strokeWidth={2.6 / zoom}
                strokeLinecap="round"
                strokeDasharray={b.style === "dashed" ? `${12 / zoom} ${6 / zoom}` : undefined}
              />
            </g>
          );
        })}
      </g>
    </g>
  );
};
