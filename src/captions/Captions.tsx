import React from "react";
import { LAYOUT, THEME_V2 } from "../theme/tokens";

export const Captions: React.FC<{
  text: string;
  highlight?: string;
}> = ({ text, highlight }) => {
  const renderText = () => {
    if (!highlight || !text.includes(highlight)) {
      return <span>{text}</span>;
    }
    const parts = text.split(highlight);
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
        top: LAYOUT.captionArea.yMin,
        height: LAYOUT.captionArea.yMax - LAYOUT.captionArea.yMin,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        textAlign: "center",
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          fontFamily: "'Pretendard', sans-serif",
          fontSize: 54,
          fontWeight: 800,
          lineHeight: 1.22,
          color: "#FFFFFF",
          WebkitTextStroke: "12px #05111C",
          paintOrder: "stroke fill",
          textShadow: "0 4px 14px rgba(0, 0, 0, 0.75)",
          wordBreak: "keep-all",
          letterSpacing: "-0.015em",
          whiteSpace: "pre-line",
          width: "100%",
        }}
      >
        {renderText()}
      </div>
    </div>
  );
};
