import React, { useMemo } from "react";
import * as topojson from "topojson-client";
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

export const JAPAN_BRANDS_TOTAL_FRAMES = 1084;

interface BrandItem {
  id: string;
  ko: string;
  file: string;
  frame: number;
  maxWidth?: string;
  maxHeight?: string;
}

interface RegionScene {
  id: string;
  regionTag: string;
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
  sony: { id: "sony", ko: "소니", file: "sony.svg", frame: 158, maxWidth: "84%", maxHeight: "64%" },
  honda: { id: "honda", ko: "혼다", file: "honda.svg", frame: 180, maxWidth: "86%", maxHeight: "56%" },
  canon: { id: "canon", ko: "캐논", file: "canon.svg", frame: 197, maxWidth: "84%", maxHeight: "64%" },
  softbank: { id: "softbank", ko: "소프트뱅크", file: "softbank.svg", frame: 214, maxWidth: "88%", maxHeight: "68%" },
  yamaha: { id: "yamaha", ko: "야마하", file: "yamaha.svg", frame: 362, maxWidth: "86%", maxHeight: "66%" },
  suzuki: { id: "suzuki", ko: "스즈키", file: "suzuki.svg", frame: 385, maxWidth: "80%", maxHeight: "76%" },
  toyota: { id: "toyota", ko: "도요타", file: "toyota.svg", frame: 518, maxWidth: "74%", maxHeight: "82%" },
  denso: { id: "denso", ko: "덴소", file: "denso.svg", frame: 542, maxWidth: "84%", maxHeight: "62%" },
  nintendo: { id: "nintendo", ko: "닌텐도", file: "nintendo.svg", frame: 638, maxWidth: "86%", maxHeight: "66%" },
  kyocera: { id: "kyocera", ko: "교세라", file: "kyocera.svg", frame: 659, maxWidth: "84%", maxHeight: "66%" },
  panasonic: { id: "panasonic", ko: "파나소닉", file: "panasonic.svg", frame: 749, maxWidth: "86%", maxHeight: "62%" },
  sharp: { id: "sharp", ko: "샤프", file: "sharp.svg", frame: 768, maxWidth: "84%", maxHeight: "60%" },
  mazda: { id: "mazda", ko: "마쓰다", file: "mazda.svg", frame: 834, maxWidth: "88%", maxHeight: "66%" },
  uniqlo: { id: "uniqlo", ko: "유니클로", file: "uniqlo.svg", frame: 898, maxWidth: "66%", maxHeight: "84%" },
};

const REGIONS: RegionScene[] = [
  {
    id: "tokyo",
    regionTag: "간토 · 도쿄도",
    title: "수도 · 테크 제국",
    coords: [139.69, 35.69],
    zoom: 2.35,
    from: 109,
    to: 293,
    accent: "#38BDF8",
    cardWidth: 420,
    cardHeight: 205,
    topY: 465,
    gap: 24,
    rows: [
      [BRANDS.sony, BRANDS.honda],
      [BRANDS.canon, BRANDS.softbank],
    ],
  },
  {
    id: "shizuoka",
    regionTag: "주부 · 시즈오카현",
    title: "악기 · 바이크의 성지",
    coords: [137.73, 34.71],
    zoom: 2.45,
    from: 293,
    to: 441,
    accent: "#A78BFA",
    cardWidth: 640,
    cardHeight: 245,
    topY: 470,
    gap: 28,
    rows: [[BRANDS.yamaha], [BRANDS.suzuki]],
  },
  {
    id: "aichi",
    regionTag: "주부 · 아이치현",
    title: "세계 자동차의 본고장",
    coords: [137.16, 35.08],
    zoom: 2.55,
    from: 441,
    to: 585,
    accent: "#F87171",
    cardWidth: 640,
    cardHeight: 250,
    topY: 470,
    gap: 28,
    rows: [[BRANDS.toyota], [BRANDS.denso]],
  },
  {
    id: "kyoto",
    regionTag: "간사이 · 교토부",
    title: "게임 · 전자 제국",
    coords: [135.76, 35.01],
    zoom: 2.55,
    from: 585,
    to: 704,
    accent: "#EF4444",
    cardWidth: 640,
    cardHeight: 245,
    topY: 470,
    gap: 28,
    rows: [[BRANDS.nintendo], [BRANDS.kyocera]],
  },
  {
    id: "osaka",
    regionTag: "간사이 · 오사카부",
    title: "전통 가전의 강자",
    coords: [135.50, 34.69],
    zoom: 2.55,
    from: 704,
    to: 805,
    accent: "#60A5FA",
    cardWidth: 640,
    cardHeight: 245,
    topY: 470,
    gap: 28,
    rows: [[BRANDS.panasonic], [BRANDS.sharp]],
  },
  {
    id: "hiroshima",
    regionTag: "주고쿠 · 히로시마현",
    title: "서일본 자동차 거점",
    coords: [132.46, 34.39],
    zoom: 2.45,
    from: 805,
    to: 872,
    accent: "#38BDF8",
    cardWidth: 700,
    cardHeight: 300,
    topY: 515,
    gap: 24,
    rows: [[BRANDS.mazda]],
  },
  {
    id: "yamaguchi",
    regionTag: "주고쿠 · 야마구치현",
    title: "글로벌 패션 제국",
    coords: [131.47, 34.18],
    zoom: 2.45,
    from: 872,
    to: 954,
    accent: "#F43F5E",
    cardWidth: 520,
    cardHeight: 380,
    topY: 495,
    gap: 24,
    rows: [[BRANDS.uniqlo]],
  },
];

const ALL_ORDERED = Object.values(BRANDS);

const LabelPill: React.FC<{
  text: string;
  frame: number;
  startFrame: number;
  fps: number;
  top: number;
}> = ({ text, frame, startFrame, fps, top }) => {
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

export const JapanBrandsEp034: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const rasterMeta = useMemo(() => getRasterAsset("earth-sat-japan-v1"), []);
  const proj = useMemo(
    () =>
      createMapProjection({
        fitBounds: [
          [128.5, 30.5],
          [146.5, 45.8],
        ],
      }),
    []
  );

  const pathGen = proj.pathGenerator;

  const japanFeature = useMemo(() => {
    const topo = countries50m as unknown as Parameters<typeof topojson.feature>[0];
    const obj = (countries50m as unknown as { objects: { countries: Parameters<typeof topojson.feature>[1] } }).objects.countries;
    const fc = topojson.feature(topo, obj) as unknown as FeatureCollection<Geometry>;
    return fc.features.find((f) => String(f.id ?? "").padStart(3, "0") === "392") as Feature<Geometry> | undefined;
  }, []);

  const rasterRect = useMemo(() => {
    if (!rasterMeta) return null;
    const [west, south, east, north] = rasterMeta.bounds;
    const tl = proj.project([west, north]);
    const br = proj.project([east, south]);
    return { x: tl[0], y: tl[1], width: br[0] - tl[0], height: br[1] - tl[1] };
  }, [proj, rasterMeta]);

  const camKeys = useMemo(
    () => [
      { f: 0, coords: [137.0, 36.2] as [number, number], z: 1.05 },
      { f: 95, coords: [137.5, 36.0] as [number, number], z: 1.25 },
      { f: 128, coords: REGIONS[0].coords, z: REGIONS[0].zoom },
      { f: 288, coords: REGIONS[0].coords, z: REGIONS[0].zoom + 0.1 },
      { f: 318, coords: REGIONS[1].coords, z: REGIONS[1].zoom },
      { f: 436, coords: REGIONS[1].coords, z: REGIONS[1].zoom + 0.1 },
      { f: 465, coords: REGIONS[2].coords, z: REGIONS[2].zoom },
      { f: 580, coords: REGIONS[2].coords, z: REGIONS[2].zoom + 0.1 },
      { f: 608, coords: REGIONS[3].coords, z: REGIONS[3].zoom },
      { f: 699, coords: REGIONS[3].coords, z: REGIONS[3].zoom + 0.08 },
      { f: 726, coords: REGIONS[4].coords, z: REGIONS[4].zoom },
      { f: 800, coords: REGIONS[4].coords, z: REGIONS[4].zoom + 0.08 },
      { f: 822, coords: REGIONS[5].coords, z: REGIONS[5].zoom },
      { f: 868, coords: REGIONS[5].coords, z: REGIONS[5].zoom + 0.08 },
      { f: 888, coords: REGIONS[6].coords, z: REGIONS[6].zoom },
      { f: 948, coords: REGIONS[6].coords, z: REGIONS[6].zoom + 0.08 },
      { f: 985, coords: [136.8, 35.8] as [number, number], z: 1.15 },
      { f: 1084, coords: [136.8, 35.8] as [number, number], z: 1.08 },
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

  const isIntro = frame < 109;
  const isFinale = frame >= 954;
  const activeRegion = useMemo(
    () => REGIONS.find((r) => frame >= r.from && frame < r.to) ?? null,
    [frame]
  );
  const activeBrand = useMemo(() => {
    let cur: BrandItem | null = null;
    for (const b of ALL_ORDERED) {
      if (frame >= b.frame) cur = b;
    }
    return cur;
  }, [frame]);

  const regionPts = useMemo(() => REGIONS.map((r) => proj.project(r.coords)), [proj]);
  const introPreview = [BRANDS.toyota, BRANDS.sony, BRANDS.nintendo];
  const mapDim = isIntro ? 0.24 : isFinale ? 0.44 : 0.30;
  const finaleSpring = spring({
    frame: Math.max(0, frame - 954),
    fps,
    config: { damping: 12, stiffness: 170 },
  });

  const finaleRows = [
    ALL_ORDERED.slice(0, 4),
    ALL_ORDERED.slice(4, 8),
    ALL_ORDERED.slice(8, 12),
    ALL_ORDERED.slice(12, 14),
  ];

  const pulse = (frame % 36) / 36;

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

      {/* Layer 1: Seamless High-Res Japan Satellite Map */}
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

          {/* Crisp glowing Japan archipelago outline */}
          {japanFeature && (
            <path
              d={pathGen(japanFeature) ?? ""}
              fill="rgba(255, 208, 90, 0.12)"
              stroke="#FFD05A"
              strokeWidth={3.2 / Math.max(1, cam.z * 0.72)}
              opacity={0.9}
            />
          )}

          {/* Route trail connecting visited regions east-to-west */}
          {REGIONS.map((reg, idx) => {
            if (idx === 0 || frame < reg.from) return null;
            const p1 = regionPts[idx - 1];
            const p2 = regionPts[idx];
            const prog = interpolate(frame, [reg.from, reg.from + 20], [0, 1], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            });
            const mx = p1[0] + (p2[0] - p1[0]) * prog;
            const my = p1[1] + (p2[1] - p1[1]) * prog;
            return (
              <line
                key={`line-${reg.id}`}
                x1={p1[0]}
                y1={p1[1]}
                x2={mx}
                y2={my}
                stroke="#FFD05A"
                strokeWidth={5 / Math.max(1, cam.z * 0.72)}
                strokeDasharray="10 8"
                strokeLinecap="round"
                opacity={0.92}
              />
            );
          })}

          {/* Region pin markers + active radar pulse */}
          {REGIONS.map((reg, idx) => {
            if (frame < reg.from && !isFinale) return null;
            const p = regionPts[idx];
            const isActive = activeRegion?.id === reg.id;
            const scaleInv = Math.max(1, cam.z * 0.75);
            return (
              <g key={`pin-${reg.id}`}>
                {isActive && (
                  <circle
                    cx={p[0]}
                    cy={p[1]}
                    r={(18 + pulse * 68) / scaleInv}
                    fill="none"
                    stroke={reg.accent}
                    strokeWidth={4 / scaleInv}
                    opacity={1 - pulse}
                  />
                )}
                <circle
                  cx={p[0]}
                  cy={p[1]}
                  r={(isActive ? 11 : 7) / scaleInv}
                  fill={isActive ? "#FFD05A" : reg.accent}
                  stroke="#0F172A"
                  strokeWidth={2.5 / scaleInv}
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
            "radial-gradient(circle at 50% 48%, transparent 38%, rgba(2, 8, 18, 0.62) 100%)",
          pointerEvents: "none",
        }}
      />

      {/* ================= INTRO (f0..108) ================= */}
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
                frame: Math.max(0, frame - (10 + i * 9)),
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
                    opacity: frame >= 10 + i * 9 ? 1 : 0,
                    transform: `scale(${0.2 + s * 0.8})`,
                  }}
                >
                  <img
                    src={staticFile(`logos/ep-034/${b.file}`)}
                    style={{
                      maxWidth: b.maxWidth ?? "82%",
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
            text="전 세계를 휩쓰는 일본의 괴물 기업!"
            frame={frame}
            startFrame={0}
            fps={fps}
            top={715}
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
                gap: 18,
                padding: "16px 38px",
                borderRadius: 999,
                background: "rgba(8, 16, 28, 0.92)",
                border: "3px solid rgba(255, 208, 90, 0.88)",
                boxShadow: "0 12px 32px rgba(0,0,0,0.58)",
              }}
            >
              <img
                src={staticFile("flags/jp.svg")}
                style={{ width: 72, height: 48, borderRadius: 6, objectFit: "cover", border: "1px solid rgba(255,255,255,0.25)" }}
              />
              <span style={{ fontSize: 44, fontWeight: 900, color: "#FFFFFF" }}>일본 · 7개 지역</span>
            </div>
          </div>
        </>
      )}

      {/* ================= REGION SCENES (f109..953) ================= */}
      {activeRegion && (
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
                border: `4px solid ${activeRegion.accent}`,
                fontSize: 64,
                fontWeight: 900,
                color: "#FFD05A",
                letterSpacing: "-0.02em",
                boxShadow: "0 12px 32px rgba(0,0,0,0.62)",
                whiteSpace: "nowrap",
              }}
            >
              <img
                src={staticFile("flags/jp.svg")}
                style={{ width: 78, height: 50, borderRadius: 6, objectFit: "cover", flexShrink: 0 }}
              />
              <span>{activeRegion.regionTag}</span>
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
              {activeRegion.title}
            </div>
          </div>

          <div
            style={{
              position: "absolute",
              left: 48,
              right: 48,
              top: activeRegion.topY,
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: activeRegion.gap,
            }}
          >
            {activeRegion.rows.map((row, rIdx) => (
              <div
                key={rIdx}
                style={{ display: "flex", justifyContent: "center", gap: activeRegion.gap }}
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
                  return (
                    <div
                      key={b.id}
                      style={{
                        width: activeRegion.cardWidth,
                        height: activeRegion.cardHeight,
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
                        src={staticFile(`logos/ep-034/${b.file}`)}
                        style={{
                          maxWidth: b.maxWidth ?? "84%",
                          maxHeight: b.maxHeight ?? "74%",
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

          {activeBrand && frame >= activeRegion.from && activeBrand.frame >= activeRegion.from && (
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

      {/* ================= FINALE (f954..1084) ================= */}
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
                src={staticFile("flags/jp.svg")}
                style={{ width: 42, height: 28, borderRadius: 4, objectFit: "cover" }}
              />
              <span style={{ fontSize: 30, fontWeight: 900, color: "#FFD05A" }}>
                제조 · 기술 강국 · 일본
              </span>
            </div>
            <div
              style={{
                fontSize: 72,
                fontWeight: 900,
                color: "#FFFFFF",
                textShadow: "0 6px 26px rgba(0,0,0,0.75)",
              }}
            >
              <span style={{ color: "#FFD05A" }}>7개 지역 · 14개</span> 괴물 기업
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
                  const shimmer = 0.5 + 0.5 * Math.sin((frame - 954) * 0.25 - idx * 0.4);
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
                        src={staticFile(`logos/ep-034/${b.file}`)}
                        style={{
                          maxWidth: b.maxWidth ?? "84%",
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
            ))}
          </div>

          <LabelPill
            text="일본을 먹여 살리는 거대 제국!"
            frame={frame}
            startFrame={954}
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
          출처: 각 브랜드 공식 로고 · Natural Earth · Esri World Imagery
        </div>
      </div>
    </div>
  );
};
