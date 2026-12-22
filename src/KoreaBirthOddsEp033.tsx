import React, { useMemo } from "react";
import * as topojson from "topojson-client";
import { geoGraticule10, geoOrthographic, geoPath } from "d3-geo";
import type { Feature, FeatureCollection, Geometry } from "geojson";
import {
  Easing,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { LAYOUT, THEME_V2 } from "./theme/tokens";
import { getRasterAsset } from "./map/MapDataLoader";
import { createMapProjection } from "./map/Projection";
import countries50m from "../public/maps/countries-50m.json";

export const KOREA_BIRTH_ODDS_TOTAL_FRAMES = 1078;

interface CountryMeta {
  id: string;
  flag: string;
  border: string;
  revealStart: number;
  revealDur: number;
  opacity?: number;
  overscan?: number;
}

const FLAG_COUNTRIES: CountryMeta[] = [
  { id: "410", flag: "flags/kr.svg", border: "#FFD05A", revealStart: 92, revealDur: 36, opacity: 0.98, overscan: 0.01 },
  { id: "408", flag: "flags/kp.svg", border: "#CBD5E1", revealStart: 128, revealDur: 34, opacity: 0.82, overscan: 0.01 },
  { id: "156", flag: "flags/cn.svg", border: "#F87171", revealStart: 356, revealDur: 40, opacity: 0.90, overscan: 0.01 },
  { id: "392", flag: "flags/jp.svg", border: "#E2E8F0", revealStart: 374, revealDur: 32, opacity: 0.92, overscan: 0.01 },
  { id: "496", flag: "flags/mn.svg", border: "#93C5FD", revealStart: 386, revealDur: 30, opacity: 0.82, overscan: 0.01 },
  { id: "158", flag: "flags/tw.svg", border: "#60A5FA", revealStart: 392, revealDur: 26, opacity: 0.92, overscan: 0.01 },
  { id: "356", flag: "flags/in.svg", border: "#FB923C", revealStart: 590, revealDur: 42, opacity: 0.94, overscan: 0.01 },
];

const FLAG_MAP = new Map<string, CountryMeta>(FLAG_COUNTRIES.map((c) => [c.id, c]));

// Other Asian countries highlighted with translucent gold wash in Asia view
const ASIA_IDS = new Set([
  "410", "408", "156", "392", "496", "158", "356",
  "586", "050", "144", "524", "064", "104", "764", "704", "418", "116",
  "458", "360", "608", "096", "626", "398", "860", "795", "762", "417",
  "004", "364", "368", "682", "887", "512", "784", "634", "414", "048",
  "400", "760", "422", "376", "275", "792", "051", "031", "268", "702",
]);

// Deterministic background stars for the 3D globe finale
const STARS = Array.from({ length: 85 }, (_, i) => {
  const s1 = Math.sin(i * 12.9898) * 43758.5453;
  const s2 = Math.sin(i * 78.233) * 43758.5453;
  const s3 = Math.sin(i * 39.425) * 43758.5453;
  return {
    x: (s1 - Math.floor(s1)) * 1080,
    y: (s2 - Math.floor(s2)) * 1920,
    r: 1.0 + (s3 - Math.floor(s3)) * 2.4,
    phase: i * 0.7,
  };
});

function formatPop(n: number): string {
  return Math.round(n).toLocaleString("ko-KR");
}

function easeOutCubic(t: number): number {
  const c = Math.max(0, Math.min(1, t));
  return 1 - Math.pow(1 - c, 3);
}

const SubtitlePill: React.FC<{
  text: string;
  frame: number;
  startFrame: number;
  fps: number;
  top?: number;
}> = ({ text, frame, startFrame, fps, top = 1395 }) => {
  const s = spring({
    frame: Math.max(0, frame - startFrame),
    fps,
    config: { damping: 13, stiffness: 280, mass: 0.6 },
  });
  return (
    <div
      style={{
        position: "absolute",
        left: 44,
        right: 44,
        top,
        display: "flex",
        justifyContent: "center",
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          padding: "16px 40px",
          borderRadius: 20,
          background: "rgba(8, 14, 24, 0.92)",
          border: "3px solid rgba(255, 208, 90, 0.88)",
          boxShadow: "0 16px 40px rgba(0,0,0,0.68)",
          fontSize: 40,
          fontWeight: 800,
          color: "#FFFFFF",
          letterSpacing: "-0.02em",
          textAlign: "center",
          transform: `scale(${0.84 + s * 0.16})`,
          opacity: Math.min(1, s * 1.4),
        }}
      >
        {text}
      </div>
    </div>
  );
};

export const KoreaBirthOddsEp033: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const worldRaster = useMemo(() => getRasterAsset("earth-sat-world-v1"), []);
  const koreaRaster = useMemo(() => getRasterAsset("earth-sat-korea-v1"), []);

  const proj = useMemo(
    () =>
      createMapProjection({
        fitBounds: [
          [-180, -60],
          [180, 72],
        ],
      }),
    []
  );

  const pathGen = proj.pathGenerator;

  const countriesFC = useMemo(() => {
    const topo = countries50m as unknown as Parameters<typeof topojson.feature>[0];
    const obj = (countries50m as unknown as { objects: { countries: Parameters<typeof topojson.feature>[1] } }).objects.countries;
    return topojson.feature(topo, obj) as unknown as FeatureCollection<Geometry>;
  }, []);

  const graticule = useMemo(() => geoGraticule10(), []);

  const featuresById = useMemo(() => {
    const map = new Map<string, Feature<Geometry>>();
    for (const f of countriesFC.features) {
      if (f.id !== undefined) {
        map.set(String(f.id).padStart(3, "0"), f);
      }
    }
    return map;
  }, [countriesFC]);

  const worldRect = useMemo(() => {
    if (!worldRaster) return null;
    const [w, s, e, n] = worldRaster.bounds;
    const tl = proj.project([w, n]);
    const br = proj.project([e, s]);
    return { x: tl[0], y: tl[1], width: br[0] - tl[0], height: br[1] - tl[1] };
  }, [proj, worldRaster]);

  const koreaRect = useMemo(() => {
    if (!koreaRaster) return null;
    const [w, s, e, n] = koreaRaster.bounds;
    const tl = proj.project([w, n]);
    const br = proj.project([e, s]);
    return { x: tl[0], y: tl[1], width: br[0] - tl[0], height: br[1] - tl[1] };
  }, [proj, koreaRaster]);

  const minSafeZoom = useMemo(() => {
    if (!worldRect || worldRect.height <= 0) return 1.85;
    return 1960 / worldRect.height;
  }, [worldRect]);

  // Mercator country paths & exact bounding boxes for 100% full-coverage flag fills
  const flagGeoms = useMemo(() => {
    return FLAG_COUNTRIES.map((meta) => {
      const feat = featuresById.get(meta.id);
      if (!feat) return null;
      const d = pathGen(feat);
      if (!d) return null;
      const b = pathGen.bounds(feat);
      const pad = Math.max(b[1][0] - b[0][0], b[1][1] - b[0][1]) * (meta.overscan ?? 0.05);
      const bx = b[0][0] - pad;
      const by = b[0][1] - pad;
      const bw = b[1][0] - b[0][0] + pad * 2;
      const bh = b[1][1] - b[0][1] + pad * 2;
      const cx = (b[0][0] + b[1][0]) / 2;
      const cy = (b[0][1] + b[1][1]) / 2;
      // Guaranteed full coverage radius well beyond all corners
      const maxR = Math.hypot(bw, bh) * 1.1;
      return { ...meta, d, bx, by, bw, bh, cx, cy, maxR };
    }).filter((x): x is NonNullable<typeof x> => x !== null);
  }, [featuresById, pathGen]);

  const koreaCenter = useMemo(() => proj.project([127.8, 36.2]), [proj]);

  // Dynamic logarithmic zoom-out camera journey with energetic swoops
  const camKeys = useMemo(
    () => [
      { f: 0, coords: [116.0, 32.0] as [number, number], z: Math.max(minSafeZoom, 4.4), focusY: 1080 },
      { f: 84, coords: [127.6, 37.8] as [number, number], z: 16.5, focusY: 1080 },
      { f: 180, coords: [127.5, 37.8] as [number, number], z: 18.2, focusY: 1090 },
      { f: 325, coords: [127.6, 37.6] as [number, number], z: 16.2, focusY: 1085 },
      { f: 398, coords: [114.0, 35.8] as [number, number], z: 5.0, focusY: 1060 },
      { f: 545, coords: [111.5, 34.0] as [number, number], z: 4.3, focusY: 1060 },
      { f: 618, coords: [95.0, 29.0] as [number, number], z: 3.1, focusY: 1040 },
      { f: 830, coords: [93.0, 26.5] as [number, number], z: 2.75, focusY: 1030 },
      { f: 890, coords: [104.0, 24.0] as [number, number], z: Math.max(minSafeZoom, 1.85), focusY: 990 },
      { f: 1078, coords: [104.0, 24.0] as [number, number], z: Math.max(minSafeZoom, 1.85), focusY: 990 },
    ],
    [minSafeZoom]
  );

  const cam = useMemo(() => {
    if (frame <= camKeys[0].f) return camKeys[0];
    if (frame >= camKeys[camKeys.length - 1].f) return camKeys[camKeys.length - 1];
    for (let i = 0; i < camKeys.length - 1; i++) {
      const a = camKeys[i];
      const b = camKeys[i + 1];
      if (frame >= a.f && frame <= b.f) {
        const t = interpolate(frame, [a.f, b.f], [0, 1], {
          easing: Easing.inOut(Easing.cubic),
        });
        const logZ = Math.log(a.z) + (Math.log(b.z) - Math.log(a.z)) * t;
        return {
          coords: [
            a.coords[0] + (b.coords[0] - a.coords[0]) * t,
            a.coords[1] + (b.coords[1] - a.coords[1]) * t,
          ] as [number, number],
          z: Math.exp(logZ),
          focusY: a.focusY + (b.focusY - a.focusY) * t,
        };
      }
    }
    return camKeys[0];
  }, [frame, camKeys]);

  // Subtle dynamic kinetic roll/tilt on camera swoops
  const camRoll = useMemo(() => {
    const s1 = Math.sin(interpolate(frame, [0, 88], [0, Math.PI], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })) * -3.2;
    const s2 = Math.sin(interpolate(frame, [325, 405], [0, Math.PI], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })) * 2.8;
    const s3 = Math.sin(interpolate(frame, [545, 625], [0, Math.PI], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })) * -2.6;
    return s1 + s2 + s3;
  }, [frame]);

  const rawCenter = proj.project(cam.coords);
  const clampedCenterY = useMemo(() => {
    if (!worldRect) return rawCenter[1];
    const desiredScreenTop = rawCenter[1] - cam.focusY / cam.z;
    const desiredScreenBot = rawCenter[1] + (1920 - cam.focusY) / cam.z;
    let cy = rawCenter[1];
    if (desiredScreenTop < worldRect.y) cy = worldRect.y + cam.focusY / cam.z;
    if (desiredScreenBot > worldRect.y + worldRect.height) {
      cy = worldRect.y + worldRect.height - (1920 - cam.focusY) / cam.z;
    }
    return cy;
  }, [worldRect, rawCenter, cam.z, cam.focusY]);

  const worldTransform = `translate(540 ${cam.focusY}) rotate(${camRoll}) scale(${cam.z}) translate(${-rawCenter[0]} ${-clampedCenterY})`;

  // Crossfade from flat Mercator map to 3D Spinning Globe at World stage!
  const globeMix = interpolate(frame, [828, 874], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });
  const mercatorOpacity = 1 - globeMix;

  const koreaOverlayOpacity = interpolate(cam.z, [4.0, 9.0], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // ===== 3D Spinning Orthographic Globe Math (f828..1078) =====
  const globeCenterX = 540;
  const globeCenterY = 985;
  const globeEntrance = spring({
    frame: Math.max(0, frame - 828),
    fps,
    config: { damping: 12, stiffness: 130, mass: 0.9 },
  });
  const globeR = 390 * (0.72 + 0.28 * globeEntrance) + Math.sin((frame - 840) * 0.08) * 5;
  // Dynamic 360+ degree spin that decelerates smoothly and lands right on Korea (lon 127.8, lat 36.2)!
  const spinT = interpolate(frame, [835, 1020], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const gentleDrift = interpolate(frame, [1020, 1078], [0, 18], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  // Starts at Korea, whips dramatically all the way around Earth (360°), then locks right back on Korea!
  const rotLon = -127.8 + 360 * spinT + gentleDrift;
  const rotLat = -30 + Math.sin(spinT * Math.PI) * 14;
  const rotTilt = -8 + Math.sin(spinT * Math.PI * 2) * 6;

  const orthoProj = useMemo(() => {
    return geoOrthographic()
      .scale(globeR)
      .translate([globeCenterX, globeCenterY])
      .clipAngle(90)
      .rotate([rotLon, rotLat, rotTilt]);
  }, [globeR, rotLon, rotLat, rotTilt]);

  const orthoPath = useMemo(() => geoPath(orthoProj), [orthoProj]);

  // Projected Korea position on the 3D sphere (only draw beacon if on visible front hemisphere)
  const krOrtho = useMemo(() => {
    const lon = 127.8;
    const lat = 36.2;
    // Check dot product visibility via projection distance / angle
    const dLon = ((lon + rotLon) * Math.PI) / 180;
    const rLat = (lat * Math.PI) / 180;
    const cLat = (-rotLat * Math.PI) / 180;
    const cosC = Math.sin(cLat) * Math.sin(rLat) + Math.cos(cLat) * Math.cos(rLat) * Math.cos(dLon);
    if (cosC < 0.05) return null;
    const pt = orthoProj([lon, lat]);
    return pt ? { x: pt[0], y: pt[1], vis: Math.min(1, cosC * 2.2) } : null;
  }, [orthoProj, rotLon, rotLat]);

  const stage: "hook" | "peninsula" | "eastasia" | "asia" | "world" =
    frame < 88
      ? "hook"
      : frame < 340
      ? "peninsula"
      : frame < 558
      ? "eastasia"
      : frame < 838
      ? "asia"
      : "world";

  const stageMeta = useMemo(() => {
    if (stage === "hook") {
      return {
        tag: "확률 지도 탐험",
        accent: "#FFD05A",
        title: "대한민국에 태어날 확률은?",
        denomText: "한반도 → 동부아시아 → 아시아 → 세계",
        pctLabel: "?%",
        ringPct: 0.25 + 0.14 * Math.sin(frame * 0.16),
        ringColor: "#FFD05A",
      };
    }
    if (stage === "peninsula") {
      const pop = interpolate(frame, [130, 196], [0, 7800], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
        easing: Easing.out(Easing.cubic),
      });
      const krPop = interpolate(frame, [202, 265], [0, 5100], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
        easing: Easing.out(Easing.cubic),
      });
      const pct = interpolate(frame, [220, 275], [0, 65.0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
        easing: Easing.out(Easing.cubic),
      });
      return {
        tag: "1단계 · 한반도",
        accent: "#38BDF8",
        title: "대한민국 인구 비중",
        denomText:
          frame < 202
            ? `한반도 전체 약 ${formatPop(pop)}만 명`
            : `총 7,800만 명 중 한국 ${formatPop(krPop)}만 명`,
        pctLabel: frame < 220 ? "계산 중" : `${Math.round(pct)}%`,
        ringPct: pct / 100,
        ringColor: "#38BDF8",
      };
    }
    if (stage === "eastasia") {
      const pct = interpolate(frame, [415, 500], [65.0, 3.5], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
        easing: Easing.inOut(Easing.cubic),
      });
      const pop = interpolate(frame, [428, 480], [0.8, 16.0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
        easing: Easing.out(Easing.cubic),
      });
      return {
        tag: "2단계 · 동부아시아",
        accent: "#F87171",
        title: "급감하는 확률!",
        denomText: `동부아시아 약 ${pop.toFixed(pop < 10 ? 1 : 0)}억 명 기준`,
        pctLabel: `${pct.toFixed(1)}%`,
        ringPct: Math.max(0.035, pct / 100),
        ringColor: "#F87171",
      };
    }
    if (stage === "asia") {
      const pct = interpolate(frame, [620, 685], [3.5, 1.0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
        easing: Easing.inOut(Easing.cubic),
      });
      const pop = interpolate(frame, [622, 668], [16, 49], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
        easing: Easing.out(Easing.cubic),
      });
      return {
        tag: "3단계 · 아시아 전체",
        accent: "#FB923C",
        title: "인구 대국 속의 한국",
        denomText: `아시아 전체 약 ${Math.round(pop)}억 명 기준`,
        pctLabel: `${pct.toFixed(1)}%`,
        ringPct: Math.max(0.015, pct / 100),
        ringColor: "#FB923C",
      };
    }
    const pct = interpolate(frame, [870, 965], [1.0, 0.6], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    });
    const pop = interpolate(frame, [852, 910], [49, 82], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    });
    return {
      tag: "최종 · 전 세계",
      accent: "#FFD05A",
      title: "160명 중 단 1명!",
      denomText: `전 세계 인구 약 ${Math.round(pop)}억 명 기준`,
      pctLabel: `${pct.toFixed(1)}%`,
      ringPct: Math.max(0.012, pct / 100),
      ringColor: "#FFD05A",
    };
  }, [stage, frame]);

  const showCnInCompare = stage === "asia" && frame >= 705;
  const cnInSpring = spring({
    frame: Math.max(0, frame - 705),
    fps,
    config: { damping: 11, stiffness: 240 },
  });
  const cnInPct = interpolate(frame, [715, 790], [0, 60], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });

  // Hero card bounce pulse on stage changes
  const stageStart =
    stage === "hook" ? 0 : stage === "peninsula" ? 88 : stage === "eastasia" ? 340 : stage === "asia" ? 558 : 838;
  const cardPop = spring({
    frame: Math.max(0, frame - stageStart),
    fps,
    config: { damping: 11, stiffness: 260, mass: 0.6 },
  });

  const R = 78;
  const CIRC = 2 * Math.PI * R;
  const dashOffset = CIRC * (1 - Math.max(0, Math.min(1, stageMeta.ringPct)));

  const subtitle = useMemo(() => {
    if (frame < 88) return "여러분이 대한민국에 태어날 확률은?";
    if (frame < 130) return "먼저 한반도입니다";
    if (frame < 202) return "한반도 총 인구 약 7,800만 명";
    if (frame < 340) return "한국 5,100만 명 → 약 65%!";
    if (frame < 428) return "동부아시아 기준으로는 급감합니다";
    if (frame < 558) return "16억 명 중 한국은 3.5%";
    if (frame < 622) return "더 넓혀 아시아 기준으로 볼까요?";
    if (frame < 706) return "49억 명 아시아에서 약 1%";
    if (frame < 838) return "인도·중국에서 태어날 확률만 60%!";
    if (frame < 930) return "전 세계 82억 명 가운데";
    return "160명 중 1명 수준, 0.6%입니다";
  }, [frame]);

  const subtitleStart = useMemo(() => {
    if (frame < 88) return 0;
    if (frame < 130) return 88;
    if (frame < 202) return 130;
    if (frame < 340) return 202;
    if (frame < 428) return 340;
    if (frame < 558) return 428;
    if (frame < 622) return 558;
    if (frame < 706) return 622;
    if (frame < 838) return 706;
    if (frame < 930) return 838;
    return 930;
  }, [frame]);

  const asiaWashOpacity = interpolate(frame, [575, 625], [0, 0.22], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const beaconOpacity = interpolate(cam.z, [2.2, 5.5], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const pulse = (frame % 36) / 36;

  // Transition shockwave ring
  const waveT = (frame - stageStart) / 28;
  const showShockwave = stageStart > 0 && waveT >= 0 && waveT <= 1;

  return (
    <div
      style={{
        width: LAYOUT.width,
        height: LAYOUT.height,
        position: "relative",
        overflow: "hidden",
        background: "#020814",
        fontFamily: "Pretendard, -apple-system, BlinkMacSystemFont, sans-serif",
      }}
    >
      <style>{`
        @font-face {
          font-family: "Pretendard";
          src: url("${staticFile("fonts/Pretendard-Bold.woff2")}") format("woff2");
          font-weight: 700;
          font-style: normal;
        }
        @font-face {
          font-family: "Pretendard";
          src: url("${staticFile("fonts/Pretendard-ExtraBold.woff2")}") format("woff2");
          font-weight: 800;
          font-style: normal;
        }
      `}</style>

      {/* ================= LAYER 1: Mercator Satellite Map + 100% Full Flag Fills ================= */}
      {mercatorOpacity > 0.01 && (
        <svg
          width={LAYOUT.width}
          height={LAYOUT.height}
          viewBox={`0 0 ${LAYOUT.width} ${LAYOUT.height}`}
          style={{ position: "absolute", inset: 0, opacity: mercatorOpacity }}
        >
          <defs>
            <radialGradient id="kr-feather-grad" cx="50%" cy="50%" r="48%">
              <stop offset="55%" stopColor="white" stopOpacity="1" />
              <stop offset="100%" stopColor="white" stopOpacity="0" />
            </radialGradient>
            <mask id="kr-feather-mask">
              {koreaRect && (
                <rect
                  x={koreaRect.x}
                  y={koreaRect.y}
                  width={koreaRect.width}
                  height={koreaRect.height}
                  fill="url(#kr-feather-grad)"
                />
              )}
            </mask>
            {flagGeoms.map((fg) => (
              <clipPath key={`clip-${fg.id}`} id={`clip-${fg.id}`}>
                <path d={fg.d} />
              </clipPath>
            ))}
            {flagGeoms.map((fg) => {
              const progress = easeOutCubic((frame - fg.revealStart) / fg.revealDur);
              return (
                <mask
                  key={`m-${fg.id}`}
                  id={`mask-${fg.id}`}
                  maskUnits="userSpaceOnUse"
                  maskContentUnits="userSpaceOnUse"
                  x={fg.bx - fg.bw}
                  y={fg.by - fg.bh}
                  width={fg.bw * 3}
                  height={fg.bh * 3}
                >
                  <circle cx={fg.cx} cy={fg.cy} r={fg.maxR * progress} fill="white" />
                </mask>
              );
            })}
          </defs>

          <rect width={LAYOUT.width} height={LAYOUT.height} fill="#04111f" />

          <g transform={worldTransform}>
            {/* Wrap-around world satellite imagery */}
            {worldRaster && worldRect && (
              <>
                <image
                  href={staticFile(worldRaster.path.replace(/^\//, ""))}
                  x={worldRect.x - worldRect.width}
                  y={worldRect.y}
                  width={worldRect.width}
                  height={worldRect.height}
                  preserveAspectRatio="none"
                />
                <image
                  href={staticFile(worldRaster.path.replace(/^\//, ""))}
                  x={worldRect.x}
                  y={worldRect.y}
                  width={worldRect.width}
                  height={worldRect.height}
                  preserveAspectRatio="none"
                />
                <image
                  href={staticFile(worldRaster.path.replace(/^\//, ""))}
                  x={worldRect.x + worldRect.width}
                  y={worldRect.y}
                  width={worldRect.width}
                  height={worldRect.height}
                  preserveAspectRatio="none"
                />
              </>
            )}

            {/* High-res Korea satellite overlay softly feathered */}
            {koreaRaster && koreaRect && koreaOverlayOpacity > 0.01 && (
              <image
                href={staticFile(koreaRaster.path.replace(/^\//, ""))}
                x={koreaRect.x}
                y={koreaRect.y}
                width={koreaRect.width}
                height={koreaRect.height}
                opacity={koreaOverlayOpacity}
                mask="url(#kr-feather-mask)"
                preserveAspectRatio="none"
              />
            )}

            {/* Asia translucent wash */}
            {asiaWashOpacity > 0.005 &&
              countriesFC.features.map((feat, idx) => {
                const id = String(feat.id ?? "").padStart(3, "0");
                if (!ASIA_IDS.has(id)) return null;
                const d = pathGen(feat);
                if (!d) return null;
                return (
                  <path
                    key={`asia-${idx}`}
                    d={d}
                    fill="rgba(255, 208, 90, 1)"
                    fillOpacity={asiaWashOpacity}
                    stroke="rgba(255, 255, 255, 0.35)"
                    strokeWidth={0.8 / Math.max(0.8, cam.z * 0.45)}
                  />
                );
              })}

            {/* Country borders */}
            {countriesFC.features.map((feat, idx) => {
              const d = pathGen(feat);
              if (!d) return null;
              return (
                <path
                  key={`b-${idx}`}
                  d={d}
                  fill="none"
                  stroke="rgba(255, 255, 255, 0.24)"
                  strokeWidth={0.9 / Math.max(1, cam.z * 0.6)}
                />
              );
            })}

            {/* 100% Full-Coverage Flag Fill Animation inside exact country polygons */}
            {flagGeoms.map((fg) => {
              const progress = easeOutCubic((frame - fg.revealStart) / fg.revealDur);
              if (progress <= 0) return null;
              const baseOpacity = (fg.opacity ?? 0.94) * Math.min(1, progress * 1.2);
              const isCnInFocus = stage === "asia" && frame >= 705 && (fg.id === "156" || fg.id === "356");
              const strokeW =
                (fg.id === "410" ? 4.2 : isCnInFocus ? 4.6 : 2.4) / Math.max(1, cam.z * 0.55);

              return (
                <g key={`flag-${fg.id}`}>
                  <g clipPath={`url(#clip-${fg.id})`} opacity={baseOpacity}>
                    <g mask={progress < 0.99 ? `url(#mask-${fg.id})` : undefined}>
                      <rect
                        x={fg.bx}
                        y={fg.by}
                        width={fg.bw}
                        height={fg.bh}
                        fill={
                          fg.id === "410" ? "#FFFFFF" :
                          fg.id === "408" ? "#034DA2" :
                          fg.id === "156" ? "#EE1C25" :
                          fg.id === "392" ? "#FFFFFF" :
                          fg.id === "356" ? "#FF9933" :
                          fg.id === "496" ? "#015197" : "#000095"
                        }
                      />
                      <image
                        href={staticFile(fg.flag)}
                        x={fg.bx}
                        y={fg.by}
                        width={fg.bw}
                        height={fg.bh}
                        preserveAspectRatio="none"
                      />
                    </g>
                  </g>
                  {progress > 0.02 && progress < 0.98 && (
                    <g clipPath={`url(#clip-${fg.id})`}>
                      <circle
                        cx={fg.cx}
                        cy={fg.cy}
                        r={fg.maxR * progress}
                        fill="none"
                        stroke="#FFD05A"
                        strokeWidth={6 / Math.max(1, cam.z * 0.5)}
                        opacity={1 - progress}
                      />
                    </g>
                  )}
                  <path
                    d={fg.d}
                    fill="none"
                    stroke={isCnInFocus ? "#FFD05A" : fg.border}
                    strokeWidth={strokeW}
                    opacity={Math.min(1, progress * 1.5)}
                  />
                </g>
              );
            })}

            {/* Beacon on Korea during wide Mercator views */}
            {beaconOpacity > 0.02 && (
              <g opacity={beaconOpacity}>
                <circle
                  cx={koreaCenter[0]}
                  cy={koreaCenter[1]}
                  r={(14 + pulse * 88) / Math.max(1, cam.z * 0.6)}
                  fill="none"
                  stroke="#FFD05A"
                  strokeWidth={3.5 / Math.max(1, cam.z * 0.55)}
                  opacity={1 - pulse}
                />
                <circle
                  cx={koreaCenter[0]}
                  cy={koreaCenter[1]}
                  r={9 / Math.max(1, cam.z * 0.55)}
                  fill="#FFD05A"
                  stroke="#FFFFFF"
                  strokeWidth={2.5 / Math.max(1, cam.z * 0.55)}
                />
              </g>
            )}
          </g>
        </svg>
      )}

      {/* ================= LAYER 2: 3D SPINNING ORTHOGRAPHIC GLOBE (f828..1078) ================= */}
      {globeMix > 0.01 && (
        <svg
          width={LAYOUT.width}
          height={LAYOUT.height}
          viewBox={`0 0 ${LAYOUT.width} ${LAYOUT.height}`}
          style={{ position: "absolute", inset: 0, opacity: globeMix }}
        >
          <defs>
            <radialGradient id="space-bg" cx="50%" cy="50%" r="72%">
              <stop offset="0%" stopColor="#0D2240" />
              <stop offset="55%" stopColor="#050D1E" />
              <stop offset="100%" stopColor="#01030A" />
            </radialGradient>
            <radialGradient id="globe-ocean" cx="38%" cy="32%" r="75%">
              <stop offset="0%" stopColor="#1D6FA5" />
              <stop offset="48%" stopColor="#0C3559" />
              <stop offset="100%" stopColor="#041528" />
            </radialGradient>
            <radialGradient id="globe-shade" cx="32%" cy="28%" r="72%">
              <stop offset="0%" stopColor="rgba(255,255,255,0.20)" />
              <stop offset="55%" stopColor="rgba(0,0,0,0)" />
              <stop offset="100%" stopColor="rgba(0,5,18,0.68)" />
            </radialGradient>
            <radialGradient id="globe-halo" cx="50%" cy="50%" r="50%">
              <stop offset="76%" stopColor="rgba(56,189,248,0.42)" />
              <stop offset="92%" stopColor="rgba(56,189,248,0.12)" />
              <stop offset="100%" stopColor="rgba(56,189,248,0)" />
            </radialGradient>
            <clipPath id="globe-sphere-clip">
              <circle cx={globeCenterX} cy={globeCenterY} r={globeR} />
            </clipPath>
          </defs>

          {/* Deep starry space */}
          <rect width={LAYOUT.width} height={LAYOUT.height} fill="url(#space-bg)" />
          {STARS.map((st, idx) => (
            <circle
              key={idx}
              cx={st.x}
              cy={st.y}
              r={st.r}
              fill="#FFFFFF"
              opacity={0.35 + 0.55 * (0.5 + 0.5 * Math.sin(frame * 0.1 + st.phase))}
            />
          ))}

          {/* Orbital tilted gold ring behind/around the globe */}
          <ellipse
            cx={globeCenterX}
            cy={globeCenterY}
            rx={globeR * 1.24}
            ry={globeR * 0.26}
            fill="none"
            stroke="rgba(255,208,90,0.42)"
            strokeWidth={3}
            strokeDasharray="16 12"
            transform={`rotate(-14 ${globeCenterX} ${globeCenterY})`}
          />

          {/* Outer atmospheric glow */}
          <circle cx={globeCenterX} cy={globeCenterY} r={globeR * 1.22} fill="url(#globe-halo)" />

          {/* Sphere base ocean */}
          <circle cx={globeCenterX} cy={globeCenterY} r={globeR} fill="url(#globe-ocean)" />

          <g clipPath="url(#globe-sphere-clip)">
            {/* Rotating latitude/longitude graticule */}
            <path
              d={orthoPath(graticule) ?? ""}
              fill="none"
              stroke="rgba(125,211,252,0.18)"
              strokeWidth={1.3}
            />

            {/* All countries projected onto spinning 3D globe */}
            {countriesFC.features.map((feat, idx) => {
              const id = String(feat.id ?? "").padStart(3, "0");
              const d = orthoPath(feat);
              if (!d) return null;
              const isAsia = ASIA_IDS.has(id);
              const fMeta = FLAG_MAP.get(id);
              if (fMeta) {
                const b = orthoPath.bounds(feat);
                const pad = 4;
                const bw = Math.max(1, b[1][0] - b[0][0] + pad * 2);
                const bh = Math.max(1, b[1][1] - b[0][1] + pad * 2);
                return (
                  <g key={`g-${idx}`}>
                    <defs>
                      <clipPath id={`gclip-${id}-${idx}`}>
                        <path d={d} />
                      </clipPath>
                    </defs>
                    <path
                      d={d}
                      fill={
                        id === "410" ? "#FFFFFF" :
                        id === "408" ? "#034DA2" :
                        id === "156" ? "#EE1C25" :
                        id === "392" ? "#FFFFFF" :
                        id === "356" ? "#FF9933" :
                        id === "496" ? "#015197" : "#000095"
                      }
                      opacity={0.98}
                    />
                    <g clipPath={`url(#gclip-${id}-${idx})`}>
                      <image
                        href={staticFile(fMeta.flag)}
                        x={b[0][0] - pad}
                        y={b[0][1] - pad}
                        width={bw}
                        height={bh}
                        preserveAspectRatio="none"
                      />
                    </g>
                    <path
                      d={d}
                      fill="none"
                      stroke={id === "410" ? "#FFD05A" : fMeta.border}
                      strokeWidth={id === "410" ? 3.2 : 1.8}
                    />
                  </g>
                );
              }
              return (
                <path
                  key={`g-${idx}`}
                  d={d}
                  fill={isAsia ? "#4C7A57" : "#2E5B45"}
                  stroke="rgba(255,255,255,0.28)"
                  strokeWidth={0.9}
                />
              );
            })}

            {/* Spherical daylight & night-side shadow shading */}
            <circle cx={globeCenterX} cy={globeCenterY} r={globeR} fill="url(#globe-shade)" />

            {/* Blazing radar beacon on Korea on the 3D sphere */}
            {krOrtho && (
              <g opacity={krOrtho.vis}>
                <circle
                  cx={krOrtho.x}
                  cy={krOrtho.y}
                  r={12 + pulse * 68}
                  fill="none"
                  stroke="#FFD05A"
                  strokeWidth={4}
                  opacity={1 - pulse}
                />
                <circle
                  cx={krOrtho.x}
                  cy={krOrtho.y}
                  r={10}
                  fill="#FFD05A"
                  stroke="#FFFFFF"
                  strokeWidth={3}
                />
              </g>
            )}
          </g>

          {/* Crisp glowing rim edge */}
          <circle
            cx={globeCenterX}
            cy={globeCenterY}
            r={globeR}
            fill="none"
            stroke="rgba(125,211,252,0.72)"
            strokeWidth={3.5}
          />
        </svg>
      )}

      {/* Transition Shockwave Pulse */}
      {showShockwave && (
        <svg
          width={LAYOUT.width}
          height={LAYOUT.height}
          viewBox={`0 0 ${LAYOUT.width} ${LAYOUT.height}`}
          style={{ position: "absolute", inset: 0, pointerEvents: "none" }}
        >
          <circle
            cx={540}
            cy={1020}
            r={80 + waveT * 620}
            fill="none"
            stroke={stageMeta.accent}
            strokeWidth={10 * (1 - waveT)}
            opacity={0.75 * (1 - waveT)}
          />
        </svg>
      )}

      {/* Atmospheric vignette */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background:
            "radial-gradient(circle at 50% 54%, transparent 38%, rgba(2, 8, 18, 0.56) 100%)",
          pointerEvents: "none",
        }}
      />

      {/* Top Stage Header + Title */}
      <div
        style={{
          position: "absolute",
          left: 44,
          right: 44,
          top: 120,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 14,
        }}
      >
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 16,
            padding: "12px 34px",
            borderRadius: 999,
            background: "rgba(8, 14, 24, 0.94)",
            border: `3.5px solid ${stageMeta.accent}`,
            fontSize: 38,
            fontWeight: 900,
            color: "#FFD05A",
            boxShadow: "0 10px 28px rgba(0,0,0,0.58)",
          }}
        >
          <img
            src={staticFile("flags/kr.svg")}
            style={{ width: 52, height: 34, borderRadius: 5, objectFit: "cover" }}
          />
          <span>{stageMeta.tag}</span>
        </div>

        <div
          style={{
            fontSize: 64,
            fontWeight: 900,
            color: "#FFFFFF",
            letterSpacing: "-0.03em",
            textShadow: "0 6px 26px rgba(0,0,0,0.85)",
            textAlign: "center",
          }}
        >
          {stageMeta.title}
        </div>
      </div>

      {/* Kinetic Hero Probability Card with Bounce Pop */}
      <div
        style={{
          position: "absolute",
          left: 60,
          right: 60,
          top: 326,
          display: "flex",
          justifyContent: "center",
          transform: `scale(${0.92 + cardPop * 0.08})`,
        }}
      >
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 32,
            padding: "24px 42px",
            borderRadius: 34,
            background: "rgba(8, 16, 28, 0.90)",
            border: `4px solid ${stageMeta.accent}`,
            boxShadow: `0 0 46px ${stageMeta.accent}55, 0 22px 48px rgba(0,0,0,0.68)`,
            backdropFilter: "blur(10px)",
          }}
        >
          <div style={{ position: "relative", width: 184, height: 184, flexShrink: 0 }}>
            <svg width={184} height={184} viewBox="0 0 184 184">
              <circle
                cx={92}
                cy={92}
                r={R}
                fill="none"
                stroke="rgba(255,255,255,0.14)"
                strokeWidth={18}
              />
              <circle
                cx={92}
                cy={92}
                r={R}
                fill="none"
                stroke={stageMeta.ringColor}
                strokeWidth={18}
                strokeLinecap="round"
                strokeDasharray={CIRC}
                strokeDashoffset={dashOffset}
                transform="rotate(-90 92 92)"
              />
            </svg>
            <div
              style={{
                position: "absolute",
                inset: 0,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                fontSize: stageMeta.pctLabel.length >= 4 ? 48 : 56,
                fontWeight: 900,
                color: "#FFFFFF",
                letterSpacing: "-0.03em",
              }}
            >
              {stageMeta.pctLabel}
            </div>
          </div>

          <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            <div style={{ fontSize: 32, fontWeight: 700, color: "#CBD5E1" }}>
              대한민국 출생 확률
            </div>
            <div
              style={{
                fontSize: 40,
                fontWeight: 900,
                color: "#FFD05A",
                letterSpacing: "-0.02em",
                whiteSpace: "nowrap",
              }}
            >
              {stageMeta.denomText}
            </div>
            {stage === "world" && (
              <div style={{ fontSize: 32, fontWeight: 800, color: "#38BDF8" }}>
                전 세계 160명 중 단 1명
              </div>
            )}
          </div>
        </div>
      </div>

      {/* China + India 60% Pop-up Comparison Card during Asia Stage */}
      {showCnInCompare && (
        <div
          style={{
            position: "absolute",
            left: 80,
            right: 80,
            top: 1185,
            display: "flex",
            justifyContent: "center",
            transform: `scale(${0.75 + cnInSpring * 0.25})`,
            opacity: Math.min(1, cnInSpring * 1.4),
          }}
        >
          <div
            style={{
              width: "100%",
              maxWidth: 820,
              padding: "20px 34px",
              borderRadius: 24,
              background: "rgba(12, 18, 30, 0.94)",
              border: "3.5px solid #FB923C",
              boxShadow: "0 16px 38px rgba(0,0,0,0.65)",
              display: "flex",
              flexDirection: "column",
              gap: 14,
            }}
          >
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
              <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
                <img src={staticFile("flags/in.svg")} style={{ width: 52, height: 34, borderRadius: 4 }} />
                <img src={staticFile("flags/cn.svg")} style={{ width: 52, height: 34, borderRadius: 4 }} />
                <span style={{ fontSize: 34, fontWeight: 900, color: "#FFFFFF" }}>인도 + 중국 합산</span>
              </div>
              <span style={{ fontSize: 44, fontWeight: 900, color: "#FB923C" }}>
                약 {Math.round(cnInPct)}%
              </span>
            </div>
            <div
              style={{
                width: "100%",
                height: 22,
                borderRadius: 999,
                background: "rgba(255,255,255,0.14)",
                overflow: "hidden",
              }}
            >
              <div
                style={{
                  width: `${cnInPct}%`,
                  height: "100%",
                  borderRadius: 999,
                  background: "linear-gradient(90deg, #FB923C 0%, #EF4444 100%)",
                }}
              />
            </div>
          </div>
        </div>
      )}

      {/* Bottom Subtitle Pill */}
      <SubtitlePill
        text={subtitle}
        frame={frame}
        startFrame={subtitleStart}
        fps={fps}
        top={1395}
      />

      {/* Subtle bottom source tag */}
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 1585,
          display: "flex",
          justifyContent: "center",
          pointerEvents: "none",
        }}
      >
        <div
          style={{
            fontSize: 22,
            fontWeight: 600,
            color: THEME_V2.mutedInk,
            background: "rgba(4, 14, 24, 0.65)",
            padding: "5px 18px",
            borderRadius: 999,
          }}
        >
          출처: 대본 기준 인구 추정 · Natural Earth · Esri World Imagery
        </div>
      </div>
    </div>
  );
};
