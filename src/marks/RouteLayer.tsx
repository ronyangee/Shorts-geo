import React from "react";
import { MapProjectionContext, LonLat } from "../map/Projection";
import { EntityItem, RouteItem } from "../schemas/episode";
import { THEME_V2, toneToColor } from "../theme/tokens";

export interface ActiveRouteState {
  id: string;
  progress: number;
  opacity: number;
}

export const RouteLayer: React.FC<{
  routes: RouteItem[];
  activeRoutes: ActiveRouteState[];
  entities: EntityItem[];
  proj: MapProjectionContext;
  zoom: number;
}> = ({ routes, activeRoutes, entities, proj, zoom }) => {
  return (
    <g>
      {activeRoutes.map((ar) => {
        const route = routes.find((r) => r.id === ar.id);
        if (!route || ar.progress <= 0 || ar.opacity <= 0.01) return null;

        let rawCoords: LonLat[] = [];
        if (route.coords && route.coords.length >= 2) {
          rawCoords = route.coords as LonLat[];
        } else {
          rawCoords = route.anchors.map((aid) => {
            const ent = entities.find((e) => e.id === aid);
            if (!ent) throw new Error(`Route ${route.id} missing anchor ${aid}`);
            return ent.coords as LonLat;
          });
        }

        const pts = rawCoords.map((c) => proj.project(c));
        const segLens: number[] = [];
        let totalLen = 0;
        for (let i = 0; i < pts.length - 1; i++) {
          const l = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]);
          segLens.push(l);
          totalLen += l;
        }
        const targetLen = totalLen * Math.min(1, ar.progress);
        const outPts: [number, number][] = [pts[0]];
        let acc = 0;
        let tipAngle = 0;
        for (let i = 0; i < segLens.length; i++) {
          const l = segLens[i];
          const dx = pts[i + 1][0] - pts[i][0];
          const dy = pts[i + 1][1] - pts[i][1];
          tipAngle = Math.atan2(dy, dx);
          if (acc + l <= targetLen) {
            outPts.push(pts[i + 1]);
            acc += l;
          } else {
            const rem = l > 0 ? (targetLen - acc) / l : 0;
            outPts.push([pts[i][0] + dx * rem, pts[i][1] + dy * rem]);
            break;
          }
        }

        const d = outPts
          .map((p, idx) => `${idx === 0 ? "M" : "L"} ${p[0].toFixed(2)} ${p[1].toFixed(2)}`)
          .join(" ");
        const color = toneToColor(route.tone);
        const tip = outPts[outPts.length - 1];
        const deg = (tipAngle * 180) / Math.PI;
        const dash =
          route.style === "dashed"
            ? `${14 / zoom} ${10 / zoom}`
            : route.style === "blocked"
              ? `${12 / zoom} ${10 / zoom}`
              : undefined;

        return (
          <g key={route.id} opacity={ar.opacity}>
            {/* Paper under-stroke for contrast */}
            <path
              d={d}
              fill="none"
              stroke={THEME_V2.paper}
              strokeWidth={11 / zoom}
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeDasharray={dash}
            />
            <path
              d={d}
              fill="none"
              stroke={color}
              strokeWidth={7 / zoom}
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeDasharray={dash}
            />
            {route.arrow && ar.progress > 0.15 && (
              <g
                transform={`translate(${tip[0]}, ${tip[1]}) rotate(${deg}) scale(${1 / zoom})`}
              >
                <polygon points="0,0 -22,-10 -18,0 -22,10" fill={color} stroke={THEME_V2.outlineWhite} strokeWidth={1.5} />
              </g>
            )}
            {route.style === "blocked" && ar.progress > 0.6 && (
              <g
                transform={`translate(${(pts[0][0] + pts[pts.length - 1][0]) / 2}, ${(pts[0][1] + pts[pts.length - 1][1]) / 2}) scale(${1 / zoom})`}
              >
                <circle r={20} fill={THEME_V2.paper} stroke={THEME_V2.obstacle} strokeWidth={3} />
                <path d="M-9,-9 L9,9 M9,-9 L-9,9" stroke={THEME_V2.obstacle} strokeWidth={4} strokeLinecap="round" />
              </g>
            )}
          </g>
        );
      })}
    </g>
  );
};
