export const THEME_V2 = {
  theme: "satellite-atlas-v2",
  ocean: "#07354F",
  oceanDeep: "#04253D",
  landFallback: "#596849",
  coast: "#DDE9EA",
  border: "#BDC7C6",
  river: "#64C7FA",
  ink: "#F7FAFF",
  mutedInk: "#CDD5DA",
  paper: "#172B36",
  focus: "#F7A13A",
  positive: "#36C58A",
  obstacle: "#E85F50",
  route: "#4B9DEB",
  historical: "#BB87E7",
  outlineWhite: "#F5F7F4",
  neutral: "#A3ADB1",
  warm: "#F39A35",
  cold: "#398AD8",
  heatGlow: "#FFD76B",
  iceGlow: "#A4DEFF",
  titleAccent: "#FFD05A",
  glassFill: "rgba(228, 242, 255, 0.14)",
  glassInnerDark: "rgba(12, 28, 42, 0.42)",
  glassBorder: "rgba(250, 253, 255, 0.64)",
} as const;

export const LAYOUT = {
  width: 1080,
  height: 1920,
  fps: 30,
  safeXMin: 64,
  safeXMax: 1016,
  hookYMin: 180,
  hookYMax: 320,
  mapWindow: {
    xMin: 64,
    xMax: 1016,
    yMin: 320,
    yMax: 1260,
    centerX: 540,
    centerY: 790,
  },
  captionArea: {
    xMin: 64,
    xMax: 1016,
    yMin: 1315,
    yMax: 1515,
  },
} as const;

export type ToneKey = "focus" | "positive" | "obstacle" | "route" | "historical" | "neutral" | "warm" | "cold";

export function toneToColor(tone?: ToneKey): string {
  switch (tone) {
    case "focus":
      return THEME_V2.focus;
    case "positive":
      return THEME_V2.positive;
    case "obstacle":
      return THEME_V2.obstacle;
    case "route":
      return THEME_V2.route;
    case "historical":
      return THEME_V2.historical;
    case "neutral":
      return THEME_V2.neutral;
    case "warm":
      return THEME_V2.warm;
    case "cold":
      return THEME_V2.cold;
    default:
      return THEME_V2.focus;
  }
}
