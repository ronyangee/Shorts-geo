import React from "react";
import { THEME_V2, ToneKey, toneToColor } from "../theme/tokens";
import { GlassPanel } from "./GlassPanel";
import { labelIn } from "../motion/presets";

export const MetricCard: React.FC<{
  title: string;
  value: string;
  unit?: string;
  subLabel?: string;
  tone?: ToneKey;
  elapsed: number;
  x: number;
  y: number;
}> = ({ title, value, unit, subLabel, tone = "focus", elapsed, x, y }) => {
  const { opacity, translateY } = labelIn(elapsed, 10);
  const accent = toneToColor(tone);

  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        transform: `translate(-50%, -50%) translateY(${translateY}px)`,
        opacity,
        pointerEvents: "none",
      }}
    >
      <GlassPanel
        radius={26}
        padding="16px 24px"
        style={{
          minWidth: 260,
          textAlign: "center",
          background: "linear-gradient(155deg, rgba(12, 26, 42, 0.88), rgba(6, 15, 26, 0.94))",
          border: "2px solid rgba(255, 255, 255, 0.34)",
          boxShadow: "0 10px 26px rgba(0, 10, 22, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.25)",
        }}
      >
        <div
          style={{
            fontSize: 30,
            fontWeight: 700,
            color: "#F1F5F9",
            textShadow: "0 2px 6px rgba(0,0,0,0.65)",
            marginBottom: 4,
            letterSpacing: "-0.01em",
          }}
        >
          {title}
        </div>
        <div
          style={{
            fontSize: 72,
            fontWeight: 800,
            color: accent,
            lineHeight: 1.05,
            whiteSpace: "nowrap",
            textShadow: "0 3px 12px rgba(0,0,0,0.45)",
          }}
        >
          {value}
          {unit && (
            <span style={{ fontSize: 42, fontWeight: 700, marginLeft: 4, color: "#FFFFFF", textShadow: "0 2px 8px rgba(0,0,0,0.6)" }}>
              {unit}
            </span>
          )}
        </div>
        {subLabel && (
          <div
            style={{
              fontSize: 25,
              fontWeight: 500,
              color: "#E2E8F0",
              textShadow: "0 2px 6px rgba(0,0,0,0.6)",
              marginTop: 6,
            }}
          >
            {subLabel}
          </div>
        )}
      </GlassPanel>
    </div>
  );
};
