import React from "react";
import { THEME_V2, ToneKey, toneToColor } from "../theme/tokens";
import { GlassPanel } from "./GlassPanel";
import { labelIn } from "../motion/presets";

export const CalendarCard: React.FC<{
  title: string;
  activeMonths: number[];
  valueText: string;
  tone?: ToneKey;
  elapsed: number;
  x: number;
  y: number;
}> = ({ title, activeMonths, valueText, tone = "warm", elapsed, x, y }) => {
  const { opacity, translateY } = labelIn(elapsed, 10);
  const accent = toneToColor(tone);
  const months = Array.from({ length: 12 }, (_, i) => i + 1);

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
      <GlassPanel width={510} radius={26} padding="16px 20px">
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "baseline",
            marginBottom: 12,
          }}
        >
          <span style={{ fontSize: 38, fontWeight: 700, color: THEME_V2.ink }}>{title}</span>
          <span style={{ fontSize: 42, fontWeight: 800, color: accent }}>{valueText}</span>
        </div>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(12, 1fr)", gap: 4 }}>
          {months.map((m, idx) => {
            const isRevealed = elapsed >= idx * 2;
            const isActive = activeMonths.includes(m);
            return (
              <div
                key={m}
                style={{
                  height: 44,
                  borderRadius: 8,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  fontSize: 22,
                  fontWeight: 700,
                  backgroundColor:
                    isActive && isRevealed ? accent : "rgba(255, 255, 255, 0.12)",
                  color: isActive && isRevealed ? "#10212E" : THEME_V2.ink,
                  border:
                    isActive && isRevealed
                      ? "1.5px solid rgba(255,255,255,0.8)"
                      : "1px solid rgba(255,255,255,0.18)",
                }}
              >
                {m}
              </div>
            );
          })}
        </div>
      </GlassPanel>
    </div>
  );
};
