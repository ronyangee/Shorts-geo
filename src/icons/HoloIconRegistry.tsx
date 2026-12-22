import React from "react";
import { THEME_V2, ToneKey, toneToColor } from "../theme/tokens";

export interface HoloIconProps {
  assetId: string;
  tone?: ToneKey;
  size?: number;
  glowOpacity?: number;
}

function getToneGradient(tone?: ToneKey): { top: string; bottom: string; rim: string } {
  switch (tone) {
    case "warm":
    case "focus":
      return { top: "#FFE596", bottom: "#E68324", rim: "#FFF5D6" };
    case "cold":
    case "route":
      return { top: "#B8E6FF", bottom: "#2C79C7", rim: "#EBF8FF" };
    case "positive":
      return { top: "#98F2CA", bottom: "#249F6D", rim: "#E5FFF3" };
    case "obstacle":
      return { top: "#FFB2A8", bottom: "#CC4437", rim: "#FFEAE7" };
    default:
      return { top: "#EBF2F7", bottom: "#7B8C99", rim: "#FFFFFF" };
  }
}

export const GroundRing: React.FC<{
  tone?: ToneKey;
  width?: number;
  height?: number;
  opacity?: number;
}> = ({ tone = "warm", width = 104, height = 28, opacity = 1 }) => {
  const color = tone === "cold" || tone === "route" ? THEME_V2.iceGlow : toneToColor(tone);
  return (
    <svg
      width={width}
      height={height}
      viewBox="0 0 104 28"
      style={{ overflow: "visible", opacity }}
    >
      <defs>
        <filter id={`ring-glow-${tone}`} x="-40%" y="-40%" width="180%" height="180%">
          <feGaussianBlur stdDeviation="4" result="blur" />
          <feMerge>
            <feMergeNode in="blur" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
      </defs>
      <ellipse
        cx={52}
        cy={14}
        rx={42}
        ry={9}
        fill="none"
        stroke={color}
        strokeWidth={3}
        filter={`url(#ring-glow-${tone})`}
      />
      <ellipse cx={52} cy={14} rx={28} ry={5.5} fill={color} fillOpacity={0.22} />
    </svg>
  );
};

export const HoloIconSvg: React.FC<HoloIconProps> = ({
  assetId,
  tone = "warm",
  size = 92,
  glowOpacity = 0.4,
}) => {
  const gradId = `holo-grad-${assetId.replace(/[^a-zA-Z0-9]/g, "-")}-${tone}`;
  const glowId = `holo-glow-${assetId.replace(/[^a-zA-Z0-9]/g, "-")}-${tone}`;
  const pal = getToneGradient(tone);

  const renderGlyph = () => {
    switch (assetId) {
      case "transport.car.v1":
        return (
          <g>
            {/* 2.5D Car silhouette */}
            <path
              d="M18 52 L24 34 C26 29 30 27 36 27 L60 27 C66 27 70 29 72 34 L78 52 L82 55 L82 68 C82 70 80 72 78 72 L72 72 L72 78 L62 78 L62 72 L34 72 L34 78 L24 78 L24 72 L18 72 C16 72 14 70 14 68 L14 55 Z"
              fill={`url(#${gradId})`}
              stroke={pal.rim}
              strokeWidth={2.5}
              strokeLinejoin="round"
            />
            {/* Windshield */}
            <path
              d="M28 48 L32 34 L64 34 L68 48 Z"
              fill="#112A3E"
              fillOpacity={0.78}
              stroke={pal.rim}
              strokeWidth={1.5}
            />
            {/* Headlights */}
            <circle cx={24} cy={59} r={4.5} fill="#FFF7C2" />
            <circle cx={72} cy={59} r={4.5} fill="#FFF7C2" />
            {/* Grille */}
            <rect x={36} y={56} width={24} height={7} rx={3} fill="#102536" fillOpacity={0.6} />
          </g>
        );
      case "transport.rail.v1":
        return (
          <g>
            {/* High-speed train front */}
            <path
              d="M26 22 C26 16 32 13 48 13 C64 13 70 16 70 22 L74 62 C74 68 69 72 62 72 L34 72 C27 72 22 68 22 62 Z"
              fill={`url(#${gradId})`}
              stroke={pal.rim}
              strokeWidth={2.5}
              strokeLinejoin="round"
            />
            {/* Cab window */}
            <path
              d="M30 28 C30 24 34 22 48 22 C62 22 66 24 66 28 L68 44 L28 44 Z"
              fill="#0E2538"
              fillOpacity={0.82}
              stroke={pal.rim}
              strokeWidth={1.5}
            />
            {/* Headlights */}
            <circle cx={33} cy={57} r={4} fill="#FFF8CC" />
            <circle cx={63} cy={57} r={4} fill="#FFF8CC" />
            {/* Rails */}
            <path d="M28 84 L38 72 M68 84 L58 72 M24 80 L72 80" stroke={pal.rim} strokeWidth={3} strokeLinecap="round" />
          </g>
        );
      case "transport.tunnel.v1":
        return (
          <g>
            <path
              d="M16 76 L16 46 C16 27 30 16 48 16 C66 16 80 27 80 46 L80 76 Z"
              fill={`url(#${gradId})`}
              stroke={pal.rim}
              strokeWidth={2.5}
            />
            <path
              d="M28 76 L28 48 C28 36 37 28 48 28 C59 28 68 36 68 48 L68 76 Z"
              fill="#0C2032"
              stroke={pal.rim}
              strokeWidth={2}
            />
            <path d="M36 76 L44 52 M60 76 L52 52" stroke="#FFD05A" strokeWidth={2.5} strokeLinecap="round" />
          </g>
        );
      case "transport.ship.v1":
        return (
          <g>
            <path
              d="M14 58 L24 76 L72 76 L82 58 L70 58 L64 42 L32 42 L26 58 Z"
              fill={`url(#${gradId})`}
              stroke={pal.rim}
              strokeWidth={2.5}
              strokeLinejoin="round"
            />
            <rect x={36} y={24} width={24} height={18} rx={4} fill={`url(#${gradId})`} stroke={pal.rim} strokeWidth={2.2} />
            <rect x={42} y={29} width={12} height={7} rx={2} fill="#0E2538" />
            <path d="M12 82 Q30 77 48 82 T84 82" fill="none" stroke="#A4DEFF" strokeWidth={3} strokeLinecap="round" />
          </g>
        );
      case "energy.radiator.v1":
        return (
          <g>
            {[22, 34, 46, 58, 70].map((x) => (
              <rect
                key={x}
                x={x}
                y={22}
                width={8}
                height={52}
                rx={4}
                fill={`url(#${gradId})`}
                stroke={pal.rim}
                strokeWidth={2}
              />
            ))}
            <rect x={16} y={32} width={64} height={6} rx={3} fill={pal.rim} fillOpacity={0.85} />
            <rect x={16} y={58} width={64} height={6} rx={3} fill={pal.rim} fillOpacity={0.85} />
          </g>
        );
      case "weather.snow.v1":
        return (
          <g stroke={pal.rim} strokeWidth={3.5} strokeLinecap="round">
            <line x1={48} y1={16} x2={48} y2={80} />
            <line x1={20} y1={32} x2={76} y2={64} />
            <line x1={76} y1={32} x2={20} y2={64} />
            <circle cx={48} cy={48} r={8} fill={`url(#${gradId})`} stroke={pal.rim} strokeWidth={2.5} />
          </g>
        );
      case "place.home.v1":
        return (
          <g>
            <path
              d="M16 46 L48 18 L80 46 L74 46 L74 78 L22 78 L22 46 Z"
              fill={`url(#${gradId})`}
              stroke={pal.rim}
              strokeWidth={2.5}
              strokeLinejoin="round"
            />
            <rect x={40} y={52} width={16} height={26} rx={2} fill="#102536" stroke={pal.rim} strokeWidth={1.8} />
          </g>
        );
      default:
        return (
          <circle
            cx={48}
            cy={48}
            r={28}
            fill={`url(#${gradId})`}
            stroke={pal.rim}
            strokeWidth={2.5}
          />
        );
    }
  };

  return (
    <svg width={size} height={size} viewBox="0 0 96 96" style={{ overflow: "visible" }}>
      <defs>
        <linearGradient id={gradId} x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor={pal.top} />
          <stop offset="100%" stopColor={pal.bottom} />
        </linearGradient>
        <filter id={glowId} x="-35%" y="-35%" width="170%" height="170%">
          <feDropShadow dx="0" dy="5" stdDeviation="5" floodColor="#001621" floodOpacity="0.5" />
          <feGaussianBlur stdDeviation="5" result="blur" />
          <feFlood floodColor={pal.top} floodOpacity={glowOpacity} result="glowColor" />
          <feComposite in="glowColor" in2="blur" operator="in" result="softGlow" />
          <feMerge>
            <feMergeNode in="softGlow" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
      </defs>
      <g filter={`url(#${glowId})`}>{renderGlyph()}</g>
    </svg>
  );
};
