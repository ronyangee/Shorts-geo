import React, { useMemo } from "react";
import * as topojson from "topojson-client";
import type { FeatureCollection, Geometry } from "geojson";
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
import usStatesTopo from "../public/maps/us-states.json";

interface BrandItem {
  id: string;
  ko: string;
  file: string;
  frame: number;
  maxWidth?: string;
  maxHeight?: string;
  scale?: number;
}

interface StateScene {
  id: string;
  fips: string;
  regionTag: string;
  stateKo: string;
  title: string;
  coords: [number, number];
  zoom: number;
  from: number;
  to: number;
  accent: string;
  rows: BrandItem[][];
  cardWidth: number;
  cardHeight: number;
  topY: number;
  gap: number;
}

const BRANDS: Record<string, BrandItem> = {
  apple: { id: "apple", ko: "애플", file: "apple.svg", frame: 228, maxWidth: "46%", maxHeight: "74%" },
  google: { id: "google", ko: "구글", file: "google.svg", frame: 249, maxWidth: "84%", maxHeight: "66%" },
  nvidia: { id: "nvidia", ko: "엔비디아", file: "nvidia.svg", frame: 269, maxWidth: "60%", maxHeight: "72%" },
  netflix: { id: "netflix", ko: "넷플릭스", file: "netflix.svg", frame: 291, maxWidth: "84%", maxHeight: "64%" },
  amazon: { id: "amazon", ko: "아마존", file: "amazon.svg", frame: 425, maxWidth: "82%", maxHeight: "66%" },
  microsoft: { id: "microsoft", ko: "마이크로소프트", file: "microsoft.svg", frame: 447, maxWidth: "84%", maxHeight: "60%" },
  starbucks: { id: "starbucks", ko: "스타벅스", file: "starbucks.svg", frame: 476, maxWidth: "62%", maxHeight: "82%" },
  nike: { id: "nike", ko: "나이키", file: "nike.svg", frame: 564, maxWidth: "74%", maxHeight: "72%" },
  tesla: { id: "tesla", ko: "테슬라", file: "tesla.svg", frame: 692, maxWidth: "56%", maxHeight: "76%" },
  dell: { id: "dell", ko: "델", file: "dell.svg", frame: 719, maxWidth: "76%", maxHeight: "66%" },
  ford: { id: "ford", ko: "포드", file: "ford.svg", frame: 855, maxWidth: "82%", maxHeight: "76%" },
  gm: { id: "gm", ko: "GM", file: "gm.svg", frame: 874, maxWidth: "64%", maxHeight: "78%" },
  cocacola: { id: "cocacola", ko: "코카콜라", file: "cocacola.svg", frame: 958, maxWidth: "88%", maxHeight: "76%" },
  delta: { id: "delta", ko: "델타항공", file: "delta.svg", frame: 983, maxWidth: "90%", maxHeight: "70%" },
  pepsi: { id: "pepsi", ko: "펩시", file: "pepsi.svg", frame: 1064, maxWidth: "56%", maxHeight: "82%" },
  ibm: { id: "ibm", ko: "IBM", file: "ibm.svg", frame: 1082, maxWidth: "74%", maxHeight: "66%" },
};

const STATES: StateScene[] = [
  {
    id: "ca",
    fips: "06",
    regionTag: "서부 · 캘리포니아주",
    stateKo: "캘리포니아",
    title: "실리콘밸리의 심장",
    coords: [-119.5, 36.8],
    zoom: 2.05,
    from: 185,
    to: 373,
    accent: "#38BDF8",
    cardWidth: 420,
    cardHeight: 200,
    topY: 460,
    gap: 24,
    rows: [
      [BRANDS.apple, BRANDS.google],
      [BRANDS.nvidia, BRANDS.netflix],
    ],
  },
  {
    id: "wa",
    fips: "53",
    regionTag: "북서부 · 워싱턴주",
    stateKo: "워싱턴",
    title: "시애틀 테크 · 카페 제국",
    coords: [-120.5, 47.4],
    zoom: 2.35,
    from: 373,
    to: 522,
    accent: "#34D399",
    cardWidth: 420,
    cardHeight: 205,
    topY: 460,
    gap: 24,
    rows: [[BRANDS.amazon], [BRANDS.microsoft, BRANDS.starbucks]],
  },
  {
    id: "or",
    fips: "41",
    regionTag: "서부 · 오리건주",
    stateKo: "오리건",
    title: "스포츠 제국의 본거지",
    coords: [-120.5, 44.0],
    zoom: 2.35,
    from: 522,
    to: 625,
    accent: "#FACC15",
    cardWidth: 680,
    cardHeight: 310,
    topY: 500,
    gap: 24,
    rows: [[BRANDS.nike]],
  },
  {
    id: "tx",
    fips: "48",
    regionTag: "중남부 · 텍사스주",
    stateKo: "텍사스",
    title: "모빌리티 · IT의 거점",
    coords: [-99.2, 31.3],
    zoom: 1.95,
    from: 625,
    to: 781,
    accent: "#F87171",
    cardWidth: 620,
    cardHeight: 240,
    topY: 465,
    gap: 28,
    rows: [[BRANDS.tesla], [BRANDS.dell]],
  },
  {
    id: "mi",
    fips: "26",
    regionTag: "중서부 · 미시간주",
    stateKo: "미시간",
    title: "미국 자동차의 본고장",
    coords: [-84.8, 43.3],
    zoom: 2.25,
    from: 781,
    to: 927,
    accent: "#60A5FA",
    cardWidth: 620,
    cardHeight: 240,
    topY: 465,
    gap: 28,
    rows: [[BRANDS.ford], [BRANDS.gm]],
  },
  {
    id: "ga",
    fips: "13",
    regionTag: "동남부 · 조지아주",
    stateKo: "조지아",
    title: "글로벌 음료 · 항공 허브",
    coords: [-83.4, 32.8],
    zoom: 2.30,
    from: 927,
    to: 1021,
    accent: "#F43F5E",
    cardWidth: 620,
    cardHeight: 240,
    topY: 465,
    gap: 28,
    rows: [[BRANDS.cocacola], [BRANDS.delta]],
  },
  {
    id: "ny",
    fips: "36",
    regionTag: "동부 · 뉴욕주",
    stateKo: "뉴욕",
    title: "월가 · 전통의 강자",
    coords: [-75.5, 42.9],
    zoom: 2.25,
    from: 1021,
    to: 1119,
    accent: "#38BDF8",
    cardWidth: 620,
    cardHeight: 240,
    topY: 465,
    gap: 28,
    rows: [[BRANDS.pepsi], [BRANDS.ibm]],
  },
];

const ALL_ORDERED = Object.values(BRANDS);
export const USA_BRANDS_TOTAL_FRAMES = 1250;

const LabelPill: React.FC<{ text: string; frame: number; startFrame: number; fps: number; top: number }> = ({
  text,
  frame,
  startFrame,
  fps,
  top,
}) => {
  const s = spring({
    frame: Math.max(0, frame - startFrame),
    fps,
    config: { damping: 12, stiffness: 280, mass: 0.6 },
  });
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        top,
        display: "flex",
        justifyContent: "center",
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          padding: "16px 46px",
          borderRadius: 18,
          background: "rgba(10, 14, 22, 0.92)",
          border: "3px solid rgba(255, 208, 90, 0.88)",
          boxShadow: "0 14px 36px rgba(0,0,0,0.65)",
          fontSize: 44,
          fontWeight: 900,
          color: "#FFFFFF",
          letterSpacing: "-0.02em",
          transform: `scale(${0.72 + s * 0.28})`,
        }}
      >
        {text}
      </div>
    </div>
  );
};

export const UsaBrandsEp032: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const rasterMeta = useMemo(() => getRasterAsset("earth-sat-usa-v1"), []);
  const proj = useMemo(
    () =>
      createMapProjection({
        fitBounds: [
          [-126.0, 23.0],
          [-66.0, 50.5],
        ],
      }),
    []
  );

  const statesFC = useMemo(() => {
    const topo = usStatesTopo as unknown as Parameters<typeof topojson.feature>[0];
    const obj = (usStatesTopo as unknown as { objects: { states: Parameters<typeof topojson.feature>[1] } }).objects.states;
    return topojson.feature(topo, obj) as unknown as FeatureCollection<Geometry>;
  }, []);

  const pathGen = proj.pathGenerator;

  const rasterRect = useMemo(() => {
    if (!rasterMeta) return null;
    const [west, south, east, north] = rasterMeta.bounds;
    const tl = proj.project([west, north]);
    const br = proj.project([east, south]);
    return {
      x: tl[0],
      y: tl[1],
      width: br[0] - tl[0],
      height: br[1] - tl[1],
    };
  }, [proj, rasterMeta]);

  // Smooth camera keyframes panning across the USA from state to state
  const camKeys = useMemo(
    () => [
      { f: 0, coords: [-96.5, 38.5] as [number, number], z: 0.96 },
      { f: 160, coords: [-96.5, 38.5] as [number, number], z: 1.08 },
      { f: 205, coords: STATES[0].coords, z: STATES[0].zoom },
      { f: 368, coords: STATES[0].coords, z: STATES[0].zoom + 0.1 },
      { f: 398, coords: STATES[1].coords, z: STATES[1].zoom },
      { f: 516, coords: STATES[1].coords, z: STATES[1].zoom + 0.08 },
      { f: 542, coords: STATES[2].coords, z: STATES[2].zoom },
      { f: 620, coords: STATES[2].coords, z: STATES[2].zoom + 0.08 },
      { f: 655, coords: STATES[3].coords, z: STATES[3].zoom },
      { f: 775, coords: STATES[3].coords, z: STATES[3].zoom + 0.08 },
      { f: 810, coords: STATES[4].coords, z: STATES[4].zoom },
      { f: 921, coords: STATES[4].coords, z: STATES[4].zoom + 0.08 },
      { f: 948, coords: STATES[5].coords, z: STATES[5].zoom },
      { f: 1015, coords: STATES[5].coords, z: STATES[5].zoom + 0.08 },
      { f: 1045, coords: STATES[6].coords, z: STATES[6].zoom },
      { f: 1112, coords: STATES[6].coords, z: STATES[6].zoom + 0.08 },
      { f: 1152, coords: [-96.5, 38.5] as [number, number], z: 1.04 },
      { f: 1250, coords: [-96.5, 38.5] as [number, number], z: 0.98 },
    ],
    []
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
        return {
          coords: [
            a.coords[0] + (b.coords[0] - a.coords[0]) * t,
            a.coords[1] + (b.coords[1] - a.coords[1]) * t,
          ] as [number, number],
          z: a.z + (b.z - a.z) * t,
        };
      }
    }
    return camKeys[0];
  }, [frame, camKeys]);

  const camCenter = proj.project(cam.coords);
  const worldTransform = `translate(540 1010) scale(${cam.z}) translate(${-camCenter[0]} ${-camCenter[1]})`;

  const isIntro = frame < 185;
  const isFinale = frame >= 1119;
  const activeState = useMemo(
    () => STATES.find((s) => frame >= s.from && frame < s.to) ?? null,
    [frame]
  );
  const activeBrand = useMemo(() => {
    let cur: BrandItem | null = null;
    for (const b of ALL_ORDERED) {
      if (frame >= b.frame) cur = b;
    }
    return cur;
  }, [frame]);

  const visitedFips = useMemo(() => {
    const s = new Set<string>();
    for (const st of STATES) {
      if (frame >= st.from) s.add(st.fips);
    }
    return s;
  }, [frame]);

  // Flight path lines between visited state centers
  const statePoints = useMemo(() => STATES.map((st) => proj.project(st.coords)), [proj]);

  const introPreview = [BRANDS.apple, BRANDS.amazon, BRANDS.tesla];
  const mapDim = isIntro ? 0.24 : isFinale ? 0.44 : 0.32;
  const finaleSpring = spring({
    frame: Math.max(0, frame - 1119),
    fps,
    config: { damping: 12, stiffness: 170 },
  });

  const finaleRows = [
    ALL_ORDERED.slice(0, 4),
    ALL_ORDERED.slice(4, 8),
    ALL_ORDERED.slice(8, 12),
    ALL_ORDERED.slice(12, 16),
  ];

  return (
    <div
      style={{
        width: LAYOUT.width,
        height: LAYOUT.height,
        position: "relative",
        overflow: "hidden",
        background: THEME_V2.oceanDeep,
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

      {/* Layer 1: Seamless Continental US Satellite Map + All State Borders */}
      <svg
        width={LAYOUT.width}
        height={LAYOUT.height}
        viewBox={`0 0 ${LAYOUT.width} ${LAYOUT.height}`}
        style={{ position: "absolute", inset: 0 }}
      >
        <rect width={LAYOUT.width} height={LAYOUT.height} fill={THEME_V2.oceanDeep} />
        <g transform={worldTransform}>
          {rasterMeta && rasterRect && (
            <image
              href={staticFile(rasterMeta.path.replace(/^\//, ""))}
              x={rasterRect.x}
              y={rasterRect.y}
              width={rasterRect.width}
              height={rasterRect.height}
              preserveAspectRatio="none"
            />
          )}

          {/* Subtle state outlines & glowing active state fill */}
          {statesFC.features.map((feat, idx) => {
            const fips = String(feat.id ?? "").padStart(2, "0");
            // Exclude Alaska (02) and Hawaii (15) from continental overlay clutter
            if (fips === "02" || fips === "15" || fips === "60" || fips === "66" || fips === "69" || fips === "72" || fips === "78") return null;
            const d = pathGen(feat);
            if (!d) return null;
            const isActive = activeState?.fips === fips;
            const isVisited = visitedFips.has(fips);
            return (
              <path
                key={idx}
                d={d}
                fill={
                  isActive
                    ? "rgba(255, 208, 90, 0.36)"
                    : isVisited
                    ? "rgba(56, 189, 248, 0.18)"
                    : "rgba(255, 255, 255, 0.02)"
                }
                stroke={
                  isActive
                    ? "#FFD05A"
                    : isVisited
                    ? "rgba(125, 211, 252, 0.72)"
                    : "rgba(255, 255, 255, 0.28)"
                }
                strokeWidth={(isActive ? 4.5 : isVisited ? 2.2 : 1.0) / Math.max(1, cam.z * 0.75)}
              />
            );
          })}

          {/* Route trail connecting visited states */}
          {STATES.map((st, idx) => {
            if (idx === 0 || frame < st.from) return null;
            const p1 = statePoints[idx - 1];
            const p2 = statePoints[idx];
            const progress = interpolate(frame, [st.from, st.from + 22], [0, 1], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            });
            const mx = p1[0] + (p2[0] - p1[0]) * progress;
            const my = p1[1] + (p2[1] - p1[1]) * progress;
            return (
              <g key={st.id}>
                <line
                  x1={p1[0]}
                  y1={p1[1]}
                  x2={mx}
                  y2={my}
                  stroke="#FFD05A"
                  strokeWidth={4.5 / Math.max(1, cam.z * 0.75)}
                  strokeDasharray="10 8"
                  strokeLinecap="round"
                  opacity={0.9}
                />
                <circle
                  cx={p2[0]}
                  cy={p2[1]}
                  r={7 / Math.max(1, cam.z * 0.75)}
                  fill="#FFD05A"
                  stroke="#0F172A"
                  strokeWidth={2 / Math.max(1, cam.z * 0.75)}
                />
              </g>
            );
          })}
        </g>
      </svg>

      {/* Dark scrim + vignette */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: `rgba(4, 10, 20, ${mapDim})`,
          pointerEvents: "none",
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: 0,
          background:
            "radial-gradient(circle at 50% 48%, transparent 38%, rgba(2, 8, 18, 0.64) 100%)",
          pointerEvents: "none",
        }}
      />

      {/* ================= INTRO (f0..184) ================= */}
      {isIntro && (
        <>
          <div
            style={{
              position: "absolute",
              left: 48,
              right: 48,
              top: 230,
              display: "flex",
              justifyContent: "center",
              gap: 20,
            }}
          >
            {introPreview.map((b, i) => {
              const s = spring({
                frame: Math.max(0, frame - (12 + i * 10)),
                fps,
                config: { damping: 11, stiffness: 250, mass: 0.7 },
              });
              return (
                <div
                  key={b.id}
                  style={{
                    width: 300,
                    height: 185,
                    borderRadius: 24,
                    background: "linear-gradient(145deg, #FFFFFF 0%, #F1F5F9 100%)",
                    border: "4px solid #FFD05A",
                    boxShadow: "0 18px 42px rgba(0,0,0,0.55)",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    padding: 20,
                    opacity: frame >= 12 + i * 10 ? 1 : 0,
                    transform: `scale(${0.2 + s * 0.8})`,
                  }}
                >
                  <img
                    src={staticFile(`logos/ep-032/${b.file}`)}
                    style={{
                      maxWidth: b.maxWidth ?? "78%",
                      maxHeight: b.maxHeight ?? "78%",
                      width: "auto",
                      height: "auto",
                      objectFit: "contain",
                    }}
                  />
                </div>
              );
            })}
          </div>

          <LabelPill
            text={frame < 89 ? "전 세계 경제를 쥐락펴락하는 미국" : "주별로 괴물 기업을 따라가 보자!"}
            frame={frame}
            startFrame={frame < 89 ? 0 : 89}
            fps={fps}
            top={710}
          />

          <div
            style={{
              position: "absolute",
              left: 0,
              right: 0,
              top: 1210,
              display: "flex",
              justifyContent: "center",
            }}
          >
            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: 16,
                padding: "12px 30px",
                borderRadius: 999,
                background: "rgba(8, 16, 28, 0.9)",
                border: "2.5px solid rgba(255, 208, 90, 0.85)",
                boxShadow: "0 12px 32px rgba(0,0,0,0.55)",
              }}
            >
              <img
                src={staticFile("flags/us.svg")}
                style={{ width: 64, height: 42, borderRadius: 6, objectFit: "cover" }}
              />
              <span style={{ fontSize: 38, fontWeight: 900, color: "#FFFFFF" }}>미국 · 7개 주</span>
            </div>
          </div>
        </>
      )}

      {/* ================= STATE CATEGORY SCENES (f185..1118) ================= */}
      {activeState && (
        <>
          <div
            style={{
              position: "absolute",
              left: 36,
              right: 36,
              top: 120,
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: 18,
            }}
          >
            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: 20,
                padding: "18px 46px",
                borderRadius: 999,
                background: "rgba(10, 14, 22, 0.94)",
                border: `4px solid ${activeState.accent}`,
                fontSize: 64,
                fontWeight: 900,
                color: "#FFD05A",
                letterSpacing: "-0.02em",
                boxShadow: "0 12px 32px rgba(0,0,0,0.6)",
                whiteSpace: "nowrap",
              }}
            >
              <img
                src={staticFile("flags/us.svg")}
                style={{ width: 78, height: 50, borderRadius: 6, objectFit: "cover", flexShrink: 0 }}
              />
              <span>{activeState.regionTag}</span>
            </div>
            <div
              style={{
                fontSize: 62,
                fontWeight: 900,
                color: "#FFFFFF",
                letterSpacing: "-0.03em",
                textShadow: "0 6px 26px rgba(0,0,0,0.78)",
              }}
            >
              {activeState.title}
            </div>
          </div>

          {/* Big gleaming gold-rimmed logo cards */}
          <div
            style={{
              position: "absolute",
              left: 48,
              right: 48,
              top: activeState.topY,
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: activeState.gap,
            }}
          >
            {activeState.rows.map((row, rIdx) => (
              <div
                key={rIdx}
                style={{ display: "flex", justifyContent: "center", gap: activeState.gap }}
              >
                {row.map((b) => {
                  const revealed = frame >= b.frame;
                  const isActive = activeBrand?.id === b.id;
                  const s = revealed
                    ? spring({
                        frame: frame - b.frame,
                        fps,
                        config: { damping: 11, stiffness: 260, mass: 0.65 },
                      })
                    : 0;
                  const w =
                    row.length === 1 && activeState.rows.length > 1 && activeState.id === "wa"
                      ? activeState.cardWidth + 120
                      : activeState.cardWidth;

                  return (
                    <div
                      key={b.id}
                      style={{
                        width: w,
                        height: activeState.cardHeight,
                        borderRadius: 28,
                        background: "linear-gradient(145deg, #FFFFFF 0%, #F1F5F9 100%)",
                        border: isActive
                          ? "6px solid #FFD05A"
                          : "4px solid rgba(255, 208, 90, 0.72)",
                        boxShadow: isActive
                          ? "0 0 42px rgba(255, 208, 90, 0.85), 0 20px 44px rgba(0,0,0,0.58)"
                          : "0 16px 36px rgba(0,0,0,0.52)",
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                        padding: 20,
                        overflow: "hidden",
                        opacity: revealed ? 1 : 0,
                        transform: revealed
                          ? `scale(${0.28 + s * 0.72 + (isActive ? 0.03 : 0)})`
                          : "scale(0.5)",
                      }}
                    >
                      <img
                        src={staticFile(`logos/ep-032/${b.file}`)}
                        style={{
                          maxWidth: b.maxWidth ?? "80%",
                          maxHeight: b.maxHeight ?? "80%",
                          width: "auto",
                          height: "auto",
                          objectFit: "contain",
                          transform: b.scale ? `scale(${b.scale})` : undefined,
                        }}
                      />
                    </div>
                  );
                })}
              </div>
            ))}
          </div>

          {/* Active spoken brand label pill */}
          {activeBrand && frame >= activeState.from && activeBrand.frame >= activeState.from && (
            <LabelPill
              text={activeBrand.ko}
              frame={frame}
              startFrame={activeBrand.frame}
              fps={fps}
              top={1265}
            />
          )}
        </>
      )}

      {/* ================= FINALE (f1119..1250) ================= */}
      {isFinale && (
        <>
          <div
            style={{
              position: "absolute",
              left: 48,
              right: 48,
              top: 165,
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: 14,
              transform: `scale(${0.78 + finaleSpring * 0.22})`,
              opacity: Math.min(1, finaleSpring),
            }}
          >
            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: 14,
                padding: "10px 28px",
                borderRadius: 999,
                background: "rgba(8, 16, 28, 0.92)",
                border: "2.5px solid rgba(255, 208, 90, 0.85)",
              }}
            >
              <img
                src={staticFile("flags/us.svg")}
                style={{ width: 42, height: 28, borderRadius: 4, objectFit: "cover" }}
              />
              <span style={{ fontSize: 30, fontWeight: 900, color: "#FFD05A" }}>
                압도적인 초강대국 · 미국
              </span>
            </div>
            <div
              style={{
                fontSize: 74,
                fontWeight: 900,
                color: "#FFFFFF",
                textShadow: "0 6px 26px rgba(0,0,0,0.75)",
              }}
            >
              <span style={{ color: "#FFD05A" }}>7개 주 · 16개</span> 괴물 기업
            </div>
          </div>

          <div
            style={{
              position: "absolute",
              left: 44,
              right: 44,
              top: 455,
              display: "flex",
              flexDirection: "column",
              gap: 16,
              alignItems: "center",
              transform: `scale(${0.92 + finaleSpring * 0.08})`,
            }}
          >
            {finaleRows.map((row, rIdx) => (
              <div key={rIdx} style={{ display: "flex", justifyContent: "center", gap: 14 }}>
                {row.map((b, cIdx) => {
                  const idx = rIdx * 4 + cIdx;
                  const shimmer = 0.5 + 0.5 * Math.sin((frame - 1119) * 0.25 - idx * 0.4);
                  return (
                    <div
                      key={b.id}
                      style={{
                        width: 224,
                        height: 148,
                        borderRadius: 20,
                        background: "linear-gradient(145deg, #FFFFFF 0%, #F1F5F9 100%)",
                        border: `3px solid rgba(255, 208, 90, ${0.48 + shimmer * 0.52})`,
                        boxShadow: "0 12px 26px rgba(0,0,0,0.48)",
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                        padding: 14,
                        overflow: "hidden",
                      }}
                    >
                      <img
                        src={staticFile(`logos/ep-032/${b.file}`)}
                        style={{
                          maxWidth: b.maxWidth ?? "80%",
                          maxHeight: b.maxHeight ?? "80%",
                          width: "auto",
                          height: "auto",
                          objectFit: "contain",
                        }}
                      />
                    </div>
                  );
                })}
              </div>
            ))}
          </div>

          <LabelPill
            text="정말 압도적인 초강대국이네요!"
            frame={frame}
            startFrame={1119}
            fps={fps}
            top={1265}
          />
        </>
      )}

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
          출처: 각 브랜드 공식 로고 · US Census · Esri World Imagery
        </div>
      </div>
    </div>
  );
};
