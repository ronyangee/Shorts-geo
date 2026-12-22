import { interpolate, Easing } from "remotion";

export function smoothstep(t: number): number {
  const c = Math.max(0, Math.min(1, t));
  return c * c * (3 - 2 * c);
}

export function pointPop(elapsed: number): { scale: number; opacity: number } {
  if (elapsed < 0) return { scale: 0, opacity: 0 };
  if (elapsed >= 12) return { scale: 1, opacity: 1 };
  const scale = interpolate(elapsed, [0, 4, 8, 12], [0.65, 1.1, 0.97, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const opacity = interpolate(elapsed, [0, 4], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return { scale, opacity };
}

export function holoPop(elapsed: number): {
  ringOpacity: number;
  glyphOpacity: number;
  offsetY: number;
  scale: number;
  glowOpacity: number;
} {
  if (elapsed < 0) {
    return { ringOpacity: 0, glyphOpacity: 0, offsetY: 16, scale: 0.84, glowOpacity: 0 };
  }
  const ringOpacity = interpolate(elapsed, [0, 6], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const glyphOpacity = interpolate(elapsed, [4, 10], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const offsetY = interpolate(elapsed, [4, 11, 15], [16, -6, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const scale = interpolate(elapsed, [4, 11, 15], [0.84, 1.05, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const glowOpacity = interpolate(elapsed, [10, 18, 24], [0.3, 0.5, 0.36], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return { ringOpacity, glyphOpacity, offsetY, scale, glowOpacity };
}

export function ringPulse(elapsed: number): { radius: number; opacity: number } | null {
  if (elapsed < 0 || elapsed > 24) return null;
  const p = elapsed / 24;
  return {
    radius: 12 + (52 - 12) * Easing.out(Easing.cubic)(p),
    opacity: 0.55 * (1 - p),
  };
}

export function labelIn(elapsed: number, duration = 8): { opacity: number; translateY: number } {
  const p = Math.max(0, Math.min(1, elapsed / duration));
  const e = Easing.out(Easing.cubic)(p);
  return {
    opacity: e,
    translateY: (1 - e) * 6,
  };
}

export function routeProgress(elapsed: number, duration = 36): number {
  const p = Math.max(0, Math.min(1, elapsed / duration));
  return Easing.inOut(Easing.cubic)(p);
}
