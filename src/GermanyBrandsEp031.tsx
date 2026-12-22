import React, { useMemo } from "react";
import {
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { LAYOUT, THEME_V2 } from "./theme/tokens";
import { getRasterAsset, loadRegionDataset } from "./map/MapDataLoader";
import { createMapProjection } from "./map/Projection";
import { RegionLayer } from "./marks/RegionLayer";

interface BrandItem {
  id: string;
  ko: string;
  file: string;
  frame: number;
  maxWidth?: string;
  maxHeight?: string;
  scale?: number;
}

interface CategoryScene {
  id: string;
  tag: string;
  title: string;
  from: number;
  to: number;
  rows: BrandItem[][];
  cardWidth: number;
  cardHeight: number;
  topY: number;
  gap: number;
}

const ALL_BRANDS: Record<string, BrandItem> = {
  mercedes: { id: "mercedes", ko: "벤츠", file: "mercedes.svg", frame: 134, maxWidth: "82%", maxHeight: "86%", scale: 1.85 },
  bmw: { id: "bmw", ko: "BMW", file: "bmw.svg", frame: 155, maxWidth: "70%", maxHeight: "84%" },
  porsche: { id: "porsche", ko: "포르쉐", file: "porsche.svg", frame: 184, maxWidth: "86%", maxHeight: "60%" },
  audi: { id: "audi", ko: "아우디", file: "audi.svg", frame: 204, maxWidth: "82%", maxHeight: "68%" },
  volkswagen: { id: "volkswagen", ko: "폭스바겐", file: "volkswagen.svg", frame: 226, maxWidth: "66%", maxHeight: "82%" },
  adidas: { id: "adidas", ko: "아디다스", file: "adidas.svg", frame: 251, maxWidth: "72%", maxHeight: "84%" },
  puma: { id: "puma", ko: "푸마", file: "puma.svg", frame: 278, maxWidth: "76%", maxHeight: "80%" },
  siemens: { id: "siemens", ko: "지멘스", file: "siemens.svg", frame: 299, maxWidth: "84%", maxHeight: "60%" },
  bosch: { id: "bosch", ko: "보쉬", file: "bosch.svg", frame: 326, maxWidth: "86%", maxHeight: "72%" },
  sap: { id: "sap", ko: "SAP", file: "sap.svg", frame: 350, maxWidth: "78%", maxHeight: "82%" },
  rimowa: { id: "rimowa", ko: "리모와", file: "rimowa.svg", frame: 375, maxWidth: "84%", maxHeight: "66%" },
  leica: { id: "leica", ko: "라이카", file: "leica.svg", frame: 399, maxWidth: "64%", maxHeight: "82%" },
  haribo: { id: "haribo", ko: "하리보", file: "haribo.svg", frame: 424, maxWidth: "86%", maxHeight: "76%" },
  lufthansa: { id: "lufthansa", ko: "루프트한자", file: "lufthansa.svg", frame: 446, maxWidth: "88%", maxHeight: "70%" },
};

const CATEGORIES: CategoryScene[] = [
  {
    id: "cars",
    tag: "전 세계 도로를 지배하는 5대장",
    title: "고급차 끝판왕 독일",
    from: 134,
    to: 251,
    cardWidth: 420,
    cardHeight: 200,
    topY: 420,
    gap: 22,
    rows: [
      [ALL_BRANDS.mercedes],
      [ALL_BRANDS.bmw, ALL_BRANDS.porsche],
      [ALL_BRANDS.audi, ALL_BRANDS.volkswagen],
    ],
  },
  {
    id: "sports",
    tag: "형제가 세운 세계 2대 브랜드",
    title: "스포츠 양대산맥",
    from: 251,
    to: 299,
    cardWidth: 660,
    cardHeight: 270,
    topY: 470,
    gap: 30,
    rows: [[ALL_BRANDS.adidas], [ALL_BRANDS.puma]],
  },
  {
    id: "tech",
    tag: "전 세계 공장과 기업의 심장",
    title: "초일류 기술 제국",
    from: 299,
    to: 375,
    cardWidth: 430,
    cardHeight: 220,
    topY: 500,
    gap: 26,
    rows: [[ALL_BRANDS.siemens], [ALL_BRANDS.bosch, ALL_BRANDS.sap]],
  },
  {
    id: "lifestyle",
    tag: "여행 · 카메라 · 간식 · 항공까지",
    title: "일상을 지배하는 제국",
    from: 375,
    to: 482,
    cardWidth: 430,
    cardHeight: 220,
    topY: 500,
    gap: 26,
    rows: [
      [ALL_BRANDS.rimowa, ALL_BRANDS.leica],
      [ALL_BRANDS.haribo, ALL_BRANDS.lufthansa],
    ],
  },
];

const ALL_ORDERED = Object.values(ALL_BRANDS);
export const GERMANY_BRANDS_TOTAL_FRAMES = 544;

const LabelPill: React.FC<{ text: string; keyId: string; frame: number; startFrame: number; fps: number; top: number }> = ({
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
          fontSize: 46,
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

export const GermanyBrandsEp031: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const dataset = useMemo(() => loadRegionDataset("ne-50m-admin0"), []);
  const rasterMeta = useMemo(() => getRasterAsset("earth-sat-germany-v1"), []);
  const proj = useMemo(
    () =>
      createMapProjection({
        fitBounds: [
          [4.2, 46.2],
          [16.6, 56.0],
        ],
      }),
    []
  );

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

  const camZoom = interpolate(
    frame,
    [0, 35, 134, 251, 299, 375, 482, 544],
    [1.04, 1.30, 1.36, 1.44, 1.38, 1.44, 1.24, 1.20],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  const camShiftY = interpolate(
    frame,
    [0, 134, 482, 544],
    [80, 110, 110, 40],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const activeCategory = useMemo(
    () => CATEGORIES.find((c) => frame >= c.from && frame < c.to) ?? null,
    [frame]
  );

  const isIntro = frame < 134;
  const isFinale = frame >= 482;

  const activeBrand = useMemo(() => {
    let cur: BrandItem | null = null;
    for (const b of ALL_ORDERED) {
      if (frame >= b.frame) cur = b;
    }
    return cur;
  }, [frame]);

  const center = proj.project([10.4, 51.1]);
  const worldTransform = `translate(${center[0]} ${center[1] + camShiftY}) scale(${camZoom}) translate(${-center[0]} ${-center[1]})`;

  const introPreviewBrands = [ALL_BRANDS.mercedes, ALL_BRANDS.bmw, ALL_BRANDS.porsche];
  const mapDim = isIntro ? 0.24 : isFinale ? 0.42 : 0.34;
  const regionOpacity = isIntro ? 0.26 : 0.22;

  const pulseScale = 0.85 + Math.sin(frame * 0.22) * 0.08;
  const finaleSpring = spring({
    frame: Math.max(0, frame - 482),
    fps,
    config: { damping: 12, stiffness: 170 },
  });

  const finaleRows = [
    ALL_ORDERED.slice(0, 3),
    ALL_ORDERED.slice(3, 6),
    ALL_ORDERED.slice(6, 9),
    ALL_ORDERED.slice(9, 12),
    ALL_ORDERED.slice(12, 14),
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

      {/* Seamless Esri Satellite Map of Germany */}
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
          <RegionLayer
            dataset={dataset}
            regions={[
              {
                id: "deRegion",
                featureId: "276",
                tone: "focus",
                label: "독일",
                glow: true,
                subduedOpacity: 0.22,
              },
            ]}
            activeRegions={[
              {
                id: "deRegion",
                opacity: regionOpacity,
                glow: true,
              },
            ]}
            boundaries={[]}
            activeBoundaries={[]}
            proj={proj}
            zoom={camZoom}
          />
        </g>
      </svg>

      {/* Subtle dark scrim + vignette */}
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
            "radial-gradient(circle at 50% 48%, transparent 36%, rgba(2, 8, 18, 0.62) 100%)",
          pointerEvents: "none",
        }}
      />

      {/* German tricolor top bar */}
      <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 12, display: "flex" }}>
        <div style={{ flex: 1, background: "#111827" }} />
        <div style={{ flex: 1, background: "#DC2626" }} />
        <div style={{ flex: 1, background: "#FACC15" }} />
      </div>

      {/* ================= INTRO (f0..133) ================= */}
      {isIntro && (
        <>
          {/* 3 big teaser logos popping across the top */}
          <div
            style={{
              position: "absolute",
              left: 48,
              right: 48,
              top: 250,
              display: "flex",
              justifyContent: "center",
              gap: 20,
            }}
          >
            {introPreviewBrands.map((b, i) => {
              const s = spring({
                frame: Math.max(0, frame - (8 + i * 9)),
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
                    padding: 18,
                    overflow: "hidden",
                    transform: `scale(${0.2 + s * 0.8})`,
                    opacity: frame >= 8 + i * 9 ? 1 : 0,
                  }}
                >
                  <img
                    src={staticFile(`logos/ep-031/${b.file}`)}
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

          {/* Pulsing target ring on Germany */}
          <div
            style={{
              position: "absolute",
              left: "50%",
              top: 990,
              width: 380,
              height: 380,
              marginLeft: -190,
              marginTop: -190,
              borderRadius: "50%",
              border: "10px solid rgba(255, 208, 90, 0.9)",
              boxShadow: "0 0 40px rgba(255, 208, 90, 0.55)",
              transform: `scale(${pulseScale})`,
              pointerEvents: "none",
            }}
          />
          <div
            style={{
              position: "absolute",
              left: "50%",
              top: 990,
              width: 140,
              height: 140,
              marginLeft: -70,
              marginTop: -70,
              borderRadius: "50%",
              border: "12px solid rgba(56, 189, 248, 0.95)",
              transform: `scale(${1.0 + Math.sin(frame * 0.3) * 0.08})`,
              pointerEvents: "none",
            }}
          />

          {/* Center Hook Pill */}
          <LabelPill
            text={frame < 70 ? "전 세계 고급차의 절반!" : "독일을 먹여살리는 괴물 기업들"}
            keyId={frame < 70 ? "hook1" : "hook2"}
            frame={frame}
            startFrame={frame < 70 ? 0 : 70}
            fps={fps}
            top={frame < 70 ? 740 : 730}
          />

          {/* Germany flag badge below ring */}
          {frame >= 65 && (
            <div
              style={{
                position: "absolute",
                left: 0,
                right: 0,
                top: 1220,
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
                  src={staticFile("flags/de.svg")}
                  style={{ width: 64, height: 42, borderRadius: 6, objectFit: "cover" }}
                />
                <span style={{ fontSize: 38, fontWeight: 900, color: "#FFFFFF" }}>독일</span>
              </div>
            </div>
          )}
        </>
      )}

      {/* ================= CATEGORY SCENES (f134..481) ================= */}
      {activeCategory && (
        <>
          {/* Header tag + bold category title */}
          <div
            style={{
              position: "absolute",
              left: 48,
              right: 48,
              top: 145,
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: 14,
            }}
          >
            <div
              style={{
                padding: "10px 30px",
                borderRadius: 999,
                background: "rgba(10, 14, 22, 0.9)",
                border: "2px solid rgba(255, 208, 90, 0.82)",
                fontSize: 28,
                fontWeight: 800,
                color: "#FFD05A",
                boxShadow: "0 8px 24px rgba(0,0,0,0.5)",
              }}
            >
              {activeCategory.tag}
            </div>
            <div
              style={{
                fontSize: 78,
                fontWeight: 900,
                color: "#FFFFFF",
                letterSpacing: "-0.03em",
                textShadow: "0 6px 26px rgba(0,0,0,0.75)",
              }}
            >
              {activeCategory.title}
            </div>
          </div>

          {/* Big category logo cards */}
          <div
            style={{
              position: "absolute",
              left: 48,
              right: 48,
              top: activeCategory.topY,
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: activeCategory.gap,
            }}
          >
            {activeCategory.rows.map((row, rIdx) => (
              <div
                key={rIdx}
                style={{
                  display: "flex",
                  justifyContent: "center",
                  gap: activeCategory.gap,
                }}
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
                    row.length === 1 && activeCategory.rows.length > 1 && activeCategory.id !== "sports"
                      ? activeCategory.cardWidth + 100
                      : activeCategory.cardWidth;

                  return (
                    <div
                      key={b.id}
                      style={{
                        width: w,
                        height: activeCategory.cardHeight,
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
                        src={staticFile(`logos/ep-031/${b.file}`)}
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

          {/* Active spoken brand label pill over Germany map */}
          {activeBrand && (
            <LabelPill
              text={activeBrand.ko}
              keyId={activeBrand.id}
              frame={frame}
              startFrame={activeBrand.frame}
              fps={fps}
              top={1265}
            />
          )}
        </>
      )}

      {/* ================= FINALE (f482..544) ================= */}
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
                src={staticFile("flags/de.svg")}
                style={{ width: 42, height: 28, borderRadius: 4, objectFit: "cover" }}
              />
              <span style={{ fontSize: 30, fontWeight: 900, color: "#FFD05A" }}>
                압도적인 공학 제국 · 독일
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
              <span style={{ color: "#FFD05A" }}>14개</span> 괴물 기업
            </div>
          </div>

          <div
            style={{
              position: "absolute",
              left: 56,
              right: 56,
              top: 430,
              display: "flex",
              flexDirection: "column",
              gap: 16,
              alignItems: "center",
              transform: `scale(${0.92 + finaleSpring * 0.08})`,
            }}
          >
            {finaleRows.map((row, rIdx) => (
              <div key={rIdx} style={{ display: "flex", justifyContent: "center", gap: 16 }}>
                {row.map((b, cIdx) => {
                  const idx = rIdx * 3 + cIdx;
                  const shimmer = 0.5 + 0.5 * Math.sin((frame - 482) * 0.25 - idx * 0.45);
                  return (
                    <div
                      key={b.id}
                      style={{
                        width: 284,
                        height: 132,
                        borderRadius: 22,
                        background: "linear-gradient(145deg, #FFFFFF 0%, #F1F5F9 100%)",
                        border: `3.5px solid rgba(255, 208, 90, ${0.48 + shimmer * 0.52})`,
                        boxShadow: "0 12px 26px rgba(0,0,0,0.48)",
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                        padding: 14,
                        overflow: "hidden",
                      }}
                    >
                      <img
                        src={staticFile(`logos/ep-031/${b.file}`)}
                        style={{
                          maxWidth: b.id === "audi" ? "78%" : b.maxWidth ?? "82%",
                          maxHeight: b.maxHeight ?? "80%",
                          width: "auto",
                          height: "auto",
                          objectFit: "contain",
                          transform: b.scale ? `scale(${b.scale * 0.92})` : undefined,
                        }}
                      />
                    </div>
                  );
                })}
              </div>
            ))}
          </div>

          <LabelPill
            text="정말 압도적인 공학 제국이네요!"
            keyId="finale"
            frame={frame}
            startFrame={482}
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
          출처: 각 브랜드 공식 로고 · Wikimedia Commons · Esri World Imagery
        </div>
      </div>
    </div>
  );
};
