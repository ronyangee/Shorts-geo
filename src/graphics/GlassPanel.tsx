import React from "react";
import { THEME_V2 } from "../theme/tokens";

export const GlassPanel: React.FC<{
  children: React.ReactNode;
  width?: number | string;
  height?: number | string;
  radius?: number;
  padding?: string;
  style?: React.CSSProperties;
}> = ({
  children,
  width,
  height,
  radius = 22,
  padding = "14px 18px",
  style,
}) => {
  return (
    <div
      style={{
        width,
        height,
        padding,
        borderRadius: radius,
        background: `linear-gradient(155deg, ${THEME_V2.glassFill}, ${THEME_V2.glassInnerDark})`,
        border: `2px solid ${THEME_V2.glassBorder}`,
        boxShadow:
          "0 6px 16px rgba(0, 16, 31, 0.42), inset 0 1.5px 0 rgba(255, 255, 255, 0.55)",
        backdropFilter: "blur(10px)",
        WebkitBackdropFilter: "blur(10px)",
        color: THEME_V2.ink,
        fontFamily: "'Pretendard', sans-serif",
        boxSizing: "border-box",
        ...style,
      }}
    >
      {children}
    </div>
  );
};
