import React from "react";
import { THEME_V2 } from "../theme/tokens";

export const HookTitle: React.FC<{
  lines: string[];
  highlight?: string;
  tag?: string;
}> = ({ lines, highlight, tag }) => {
  const renderLine = (line: string) => {
    if (!highlight || !line.includes(highlight)) {
      return <span>{line}</span>;
    }
    const parts = line.split(highlight);
    return (
      <>
        {parts.map((part, i) => (
          <React.Fragment key={i}>
            <span>{part}</span>
            {i < parts.length - 1 && (
              <span style={{ color: THEME_V2.titleAccent }}>{highlight}</span>
            )}
          </React.Fragment>
        ))}
      </>
    );
  };

  return (
    <div
      style={{
        position: "absolute",
        left: 64,
        right: 64,
        top: 205,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        textAlign: "center",
        pointerEvents: "none",
      }}
    >
      {tag && (
        <div
          style={{
            fontSize: 26,
            fontWeight: 700,
            color: THEME_V2.titleAccent,
            backgroundColor: "rgba(10, 25, 38, 0.78)",
            border: `1.5px solid ${THEME_V2.titleAccent}`,
            borderRadius: 999,
            padding: "4px 16px",
            marginBottom: 10,
            fontFamily: "'Pretendard', sans-serif",
          }}
        >
          {tag}
        </div>
      )}
      <div
        style={{
          fontFamily: "'Pretendard', sans-serif",
          fontSize: 66,
          fontWeight: 800,
          lineHeight: 1.16,
          color: THEME_V2.ink,
          WebkitTextStroke: "10px #061420",
          paintOrder: "stroke fill",
          textShadow: "0 6px 18px rgba(0,0,0,0.65)",
          letterSpacing: "-0.02em",
          wordBreak: "keep-all",
          width: "100%",
        }}
      >
        {lines.map((l, idx) => (
          <div key={idx}>{renderLine(l)}</div>
        ))}
      </div>
    </div>
  );
};
