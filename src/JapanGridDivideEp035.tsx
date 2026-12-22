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
import { LAYOUT } from "./theme/tokens";
import { getRasterAsset } from "./map/MapDataLoader";
import { createMapProjection } from "./map/Projection";
import countries50m from "../public/maps/countries-50m.json";

export const JAPAN_GRID_TOTAL_FRAMES = 1605;

// Crisp prohibition overlay (⊘) for realistic cutouts
const ProhibitionOverlay: React.FC<{
  size: number;
  withLightning?: boolean;
  opacity?: number;
}> = ({ size, withLightning = false, opacity = 0.88 }) => (
  <svg
    width={size}
    height={size}
    viewBox="0 0 120 120"
    style={{
      position: "absolute",
      left: "50%",
      top: "50%",
      transform: "translate(-50%, -50%)",
      opacity,
      filter: "drop-shadow(0 10px 22px rgba(0,0,0,0.62))",
      pointerEvents: "none",
    }}
  >
    {withLightning && (
      <polygon
        points="66,18 36,64 56,64 50,102 84,54 62,54"
        fill="#FACC15"
        stroke="#0A0F18"
        strokeWidth={4}
        strokeLinejoin="round"
      />
    )}
    <circle
      cx={60}
      cy={60}
      r={48}
      fill="none"
      stroke="#E51A1A"
      strokeWidth={12}
    />
    <line
      x1={26}
      y1={26}
      x2={94}
      y2={94}
      stroke="#E51A1A"
      strokeWidth={12}
      strokeLinecap="round"
    />
  </svg>
);

// Clean floating map city pin label
const CityLabel: React.FC<{
  text: string;
  x: number;
  y: number;
  color?: string;
  scale?: number;
}> = ({ text, x, y, color = "#FFFFFF", scale = 1 }) => (
  <div
    style={{
      position: "absolute",
      left: x,
      top: y,
      transform: `translate(-50%, -100%) scale(${scale})`,
      display: "flex",
      flexDirection: "column",
      alignItems: "center",
      gap: 4,
      pointerEvents: "none",
    }}
  >
    <div
      style={{
        fontSize: 34,
        fontWeight: 800,
        color,
        WebkitTextStroke: "6px #070B12",
        paintOrder: "stroke fill",
        textShadow: "0 4px 14px rgba(0,0,0,0.78)",
        whiteSpace: "nowrap",
        letterSpacing: "-0.02em",
      }}
    >
      {text}
    </div>
    <div
      style={{
        width: 14,
        height: 14,
        borderRadius: 999,
        background: color,
        border: "3px solid #070B12",
        boxShadow: `0 0 14px ${color}`,
      }}
    />
  </div>
);

export const JapanGridDivideEp035: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const rasterMeta = useMemo(() => getRasterAsset("earth-sat-japan-v1"), []);
  const proj = useMemo(
    () =>
      createMapProjection({
        fitBounds: [
          [126.5, 30.2],
          [147.0, 45.2],
        ],
      }),
    []
  );
  const pathGen = proj.pathGenerator;

  const japanFeature = useMemo(() => {
    const topo = countries50m as unknown as Parameters<typeof topojson.feature>[0];
    const obj = (
      countries50m as unknown as {
        objects: { countries: Parameters<typeof topojson.feature>[1] };
      }
    ).objects.countries;
    const fc = topojson.feature(topo, obj) as unknown as FeatureCollection<Geometry>;
    return fc.features.find(
      (f) => String(f.id ?? "").padStart(3, "0") === "392"
    ) as Feature<Geometry> | undefined;
  }, []);

  const rasterRect = useMemo(() => {
    if (!rasterMeta) return null;
    const [w, s, e, n] = rasterMeta.bounds;
    const tl = proj.project([w, n]);
    const br = proj.project([e, s]);
    return {
      x: tl[0],
      y: tl[1],
      width: br[0] - tl[0],
      height: br[1] - tl[1],
    };
  }, [proj, rasterMeta]);

  // Exact geographic coordinates
  const ptTokyo = useMemo(() => proj.project([139.69, 35.69]), [proj]);
  const ptOsaka = useMemo(() => proj.project([135.5, 34.69]), [proj]);
  const ptFuji = useMemo(() => proj.project([138.73, 35.36]), [proj]);
  const ptSendai = useMemo(() => proj.project([141.9, 38.25]), [proj]);
  const ptEastLabel = useMemo(() => proj.project([141.1, 39.2]), [proj]);
  const ptWestLabel = useMemo(() => proj.project([133.2, 34.5]), [proj]);
  const ptLineN = useMemo(() => proj.project([137.85, 37.25]), [proj]);
  const ptLineS = useMemo(() => proj.project([138.62, 34.72]), [proj]);
  const ptLineNExt = useMemo(() => proj.project([136.2, 41.0]), [proj]);
  const ptLineSExt = useMemo(() => proj.project([139.8, 30.5]), [proj]);

  // Dynamic, tight 53.5s (1605 frames) camera keyframes
  const camKeys = useMemo(
    () => [
      { f: 0, coords: [138.4, 35.9] as [number, number], z: 1.82 },
      { f: 129, coords: [137.8, 35.8] as [number, number], z: 1.50 },
      { f: 253, coords: [136.8, 36.6] as [number, number], z: 1.06 },
      { f: 382, coords: [137.4, 36.3] as [number, number], z: 1.15 },
      { f: 465, coords: [137.6, 35.8] as [number, number], z: 1.28 },
      { f: 659, coords: [137.8, 35.6] as [number, number], z: 1.42 },
      { f: 847, coords: [138.3, 35.5] as [number, number], z: 1.78 },
      { f: 952, coords: [138.55, 35.42] as [number, number], z: 2.05 },
      { f: 1139, coords: [139.6, 37.2] as [number, number], z: 1.24 },
      { f: 1291, coords: [137.9, 35.9] as [number, number], z: 1.42 },
      { f: 1382, coords: [139.5, 35.7] as [number, number], z: 1.72 },
      { f: 1482, coords: [137.2, 36.5] as [number, number], z: 1.14 },
      { f: 1605, coords: [136.9, 36.6] as [number, number], z: 1.04 },
    ],
    []
  );

  const cam = useMemo(() => {
    if (frame <= camKeys[0].f) return camKeys[0];
    if (frame >= camKeys[camKeys.length - 1].f)
      return camKeys[camKeys.length - 1];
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

  // Subtle seismic camera shake during 2011 Tohoku earthquake
  const quakeShake =
    frame >= 1139 && frame < 1185
      ? Math.sin(frame * 2.7) *
        interpolate(frame, [1139, 1185], [14, 0], { extrapolateRight: "clamp" })
      : 0;

  const camCenter = proj.project(cam.coords);
  const worldTransform = `translate(${540 + quakeShake} ${940 + quakeShake * 0.55}) scale(${cam.z}) translate(${-camCenter[0]} ${-camCenter[1]})`;

  const screenPt = (p: [number, number]): [number, number] => [
    540 + (p[0] - camCenter[0]) * cam.z,
    940 + (p[1] - camCenter[1]) * cam.z,
  ];

  // Tight 53.5s scene timeline (exact proportional scale from narration_v3_fast.wav)
  const isIntro = frame < 129;
  const isEquip = frame >= 129 && frame < 253;
  const isFreqSplit = frame >= 253 && frame < 382;
  const isWhy = frame >= 382 && frame < 465;
  const isHistory1890s = frame >= 465 && frame < 659;
  const isBulb = frame >= 659 && frame < 847;
  const isFuji = frame >= 847 && frame < 952;
  const isConverter = frame >= 952 && frame < 1139;
  const isQuake = frame >= 1139 && frame < 1291;
  const isBottleneck = frame >= 1291 && frame < 1382;
  const isBlackout = frame >= 1382 && frame < 1482;
  const isFinale = frame >= 1482;

  const isFlashbackFog = isHistory1890s || isBulb;
  const showDivideLine =
    isIntro ||
    isFreqSplit ||
    isWhy ||
    isFuji ||
    isQuake ||
    isBottleneck ||
    isFinale;
  const showSplitColors = isFreqSplit || isQuake || isBottleneck || isFinale;

  // Map CSS filter transitions
  const mapFilter = isBulb
    ? "blur(8px) saturate(0.20) sepia(0.18) brightness(0.60)"
    : isHistory1890s
    ? "saturate(0.16) sepia(0.22) contrast(0.98) brightness(0.75)"
    : isConverter
    ? "blur(9px) saturate(0.55) brightness(0.52)"
    : isBlackout
    ? "saturate(0.32) brightness(0.34)"
    : isEquip
    ? "saturate(0.68) brightness(0.68)"
    : "saturate(0.86) contrast(1.08) brightness(0.88)";

  // Smooth spring pop
  const pop = (start: number, damping = 13) =>
    spring({
      frame: Math.max(0, frame - start),
      fps,
      config: { damping, stiffness: 240, mass: 0.68 },
    });

  // Short-phrase Mapledge captions scaled tightly to 53.5s
  const captionCue = useMemo(() => {
    const cues: Array<[number, string, boolean]> = [
      [0, "일본에는 나라를 반으로 가르는\n보이지 않는 선이 있습니다", true],
      [85, "바로 전기가\n넘지 못하는 선인데요", false],
      [129, "이 선을 넘으려면 가전제품과", false],
      [171, "공장 기계는 물론", false],
      [201, "심지어 신칸센조차", false],
      [228, "전기 장비를 개조해야 합니다", false],
      [253, "동일본은 50Hz", false],
      [298, "서일본은 60Hz", false],
      [332, "서로 다른 주파수를\n쓰기 때문이죠", false],
      [382, "보통의 나라들은 모두\n통일된 주파수를 쓰는데", false],
      [425, "왜 일본만 이럴까요?", false],
      [465, "1890년대 전기가\n처음 보급되던 시절", false],
      [541, "도쿄는 독일에서\n발전기를 사 왔고", false],
      [604, "2년 뒤 오사카는\n미국에서 사 왔습니다", false],
      [659, "독일산은 50Hz,\n미국산은 60Hz였죠", false],
      [729, "당시엔 전구만 밝히면 돼서", false],
      [808, "별 문제가 없었습니다", false],
      [847, "도쿄 전력망은 동쪽으로", false],
      [890, "오사카 전력망은 서쪽으로 퍼졌고", false],
      [916, "결국 후지산 근처에서\n만나버렸습니다", false],
      [952, "통일하려면 나라 절반의 설비를\n모두 바꿔야 했죠", false],
      [1056, "결국 통일을 포기하고\n주파수 변환소를 세웠습니다", false],
      [1139, "하지만 2011년\n동일본 대지진으로", false],
      [1196, "동일본 전력의 약\n3분의 1이 사라졌습니다", false],
      [1291, "서일본엔 전기가 남았지만", false],
      [1340, "넘어갈 수 있는 양이 부족했죠", false],
      [1382, "결국 도쿄 시민들은\n순환 정전을 겪어야 했습니다", false],
      [1482, "변환소를 늘려도\n이 선은 사라지지 않습니다", false],
      [1539, "130년 전 두 도시의\n선택 때문이죠", false],
    ];
    let cur = cues[0];
    for (const c of cues) {
      if (frame >= c[0]) cur = c;
    }
    return cur;
  }, [frame]);

  // Sine wave helper
  const makeSine = (
    x0: number,
    y0: number,
    w: number,
    cycles: number,
    phase: number,
    amp = 22
  ) => {
    const pts: string[] = [];
    for (let i = 0; i <= 72; i++) {
      const t = i / 72;
      const x = x0 + t * w;
      const y = y0 + Math.sin(t * Math.PI * 2 * cycles - phase) * amp;
      pts.push(`${i === 0 ? "M" : "L"}${x.toFixed(1)},${y.toFixed(1)}`);
    }
    return pts.join(" ");
  };

  // Smooth divide line draw progress during intro
  const lineDraw = isIntro
    ? interpolate(frame, [4, 34], [0, 1], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
        easing: Easing.out(Easing.cubic),
      })
    : 1;

  const introRedOpacity = isIntro
    ? interpolate(frame, [10, 40], [0, 0.45], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      })
    : 0;

  const splitOpacity = showSplitColors
    ? isFreqSplit
      ? interpolate(frame, [253, 276], [0, 0.50], { extrapolateRight: "clamp" })
      : isQuake
      ? 0.44
      : 0.48
    : 0;

  const fogDrift = (frame * 0.72) % 420;

  return (
    <div
      style={{
        width: LAYOUT.width,
        height: LAYOUT.height,
        position: "relative",
        overflow: "hidden",
        background: "#081C26",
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

      {/* ================= LAYER 1: Moody Dark Teal Satellite Relief Map ================= */}
      <div
        style={{
          position: "absolute",
          inset: -32,
          filter: mapFilter,
        }}
      >
        <svg
          width={LAYOUT.width + 64}
          height={LAYOUT.height + 64}
          viewBox={`-32 -32 ${LAYOUT.width + 64} ${LAYOUT.height + 64}`}
        >
          <defs>
            {japanFeature && (
              <clipPath id="jp-land-clip-v3">
                <path d={pathGen(japanFeature) ?? ""} />
              </clipPath>
            )}
            <filter id="glow-line-v3" x="-50%" y="-50%" width="200%" height="200%">
              <feGaussianBlur stdDeviation="9" result="blur" />
              <feMerge>
                <feMergeNode in="blur" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
            </filter>
          </defs>
          <rect
            x={-32}
            y={-32}
            width={LAYOUT.width + 64}
            height={LAYOUT.height + 64}
            fill="#0A2835"
          />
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

            {/* Intro: smooth red overlay fade-in on eastern Japan */}
            {isIntro && japanFeature && (
              <g clipPath="url(#jp-land-clip-v3)" opacity={introRedOpacity}>
                <polygon
                  points={`${ptLineNExt[0]},${ptLineNExt[1]} ${ptLineSExt[0]},${ptLineSExt[1]} 3600,3600 3600,-2400`}
                  fill="#EF4444"
                />
              </g>
            )}

            {/* 50Hz ORANGE (East) / 60Hz BLUE (West) split */}
            {showSplitColors && japanFeature && (
              <g clipPath="url(#jp-land-clip-v3)" opacity={splitOpacity}>
                <polygon
                  points={`${ptLineNExt[0]},${ptLineNExt[1]} ${ptLineSExt[0]},${ptLineSExt[1]} -2400,3600 -2400,-2400`}
                  fill="#2563EB"
                />
                <polygon
                  points={`${ptLineNExt[0]},${ptLineNExt[1]} ${ptLineSExt[0]},${ptLineSExt[1]} 3600,3600 3600,-2400`}
                  fill={isQuake ? "#991B1B" : "#F97316"}
                />
              </g>
            )}

            {/* Crisp subtle Japan coastline */}
            {japanFeature && (
              <path
                d={pathGen(japanFeature) ?? ""}
                fill="none"
                stroke="#FFFFFF"
                strokeWidth={2.0 / Math.max(1, cam.z * 0.72)}
                opacity={0.58}
              />
            )}

            {/* Expanding grids colliding near Mt. Fuji */}
            {isFuji && (
              <>
                <circle
                  cx={ptTokyo[0]}
                  cy={ptTokyo[1]}
                  r={interpolate(frame, [847, 922], [12, 118], {
                    extrapolateRight: "clamp",
                  })}
                  fill="rgba(249,115,22,0.32)"
                  stroke="#FB923C"
                  strokeWidth={3.5 / cam.z}
                />
                <circle
                  cx={ptOsaka[0]}
                  cy={ptOsaka[1]}
                  r={interpolate(frame, [862, 922], [12, 198], {
                    extrapolateRight: "clamp",
                  })}
                  fill="rgba(37,99,235,0.32)"
                  stroke="#60A5FA"
                  strokeWidth={3.5 / cam.z}
                />
              </>
            )}

            {/* Glowing yellow/white divide line with electric draw & pulse */}
            {showDivideLine && (
              <g filter="url(#glow-line-v3)">
                <line
                  x1={ptLineN[0]}
                  y1={ptLineN[1]}
                  x2={ptLineN[0] + (ptLineS[0] - ptLineN[0]) * lineDraw}
                  y2={ptLineN[1] + (ptLineS[1] - ptLineN[1]) * lineDraw}
                  stroke="#FDE047"
                  strokeWidth={12 / Math.max(1, cam.z * 0.72)}
                  strokeLinecap="round"
                  opacity={0.58 + Math.sin(frame * 0.24) * 0.18}
                />
                <line
                  x1={ptLineN[0]}
                  y1={ptLineN[1]}
                  x2={ptLineN[0] + (ptLineS[0] - ptLineN[0]) * lineDraw}
                  y2={ptLineN[1] + (ptLineS[1] - ptLineN[1]) * lineDraw}
                  stroke="#FFFFFF"
                  strokeWidth={4.4 / Math.max(1, cam.z * 0.72)}
                  strokeLinecap="round"
                />
              </g>
            )}

            {/* Bottleneck pulses trying to cross from West (60Hz) to East (50Hz) */}
            {isBottleneck && (
              <g>
                {[0, 1, 2, 3].map((idx) => {
                  const p = ((frame - 1291 + idx * 10) % 40) / 40;
                  const bx = interpolate(p, [0, 1], [ptOsaka[0], ptFuji[0] - 8]);
                  const by = interpolate(p, [0, 1], [ptOsaka[1], ptFuji[1] + 5]);
                  return (
                    <circle
                      key={idx}
                      cx={bx}
                      cy={by}
                      r={10.5 / cam.z}
                      fill="#60A5FA"
                      opacity={1 - Math.pow(p, 2)}
                    />
                  );
                })}
                <circle
                  cx={ptFuji[0]}
                  cy={ptFuji[1]}
                  r={(26 + Math.sin(frame * 0.5) * 6) / cam.z}
                  fill="rgba(239,68,68,0.48)"
                  stroke="#EF4444"
                  strokeWidth={4 / cam.z}
                />
              </g>
            )}

            {/* 2011 Tohoku Earthquake seismic rings */}
            {isQuake && (
              <g>
                {[0, 1, 2].map((ri) => {
                  const rp = ((frame - 1139 + ri * 14) % 42) / 42;
                  return (
                    <circle
                      key={ri}
                      cx={ptSendai[0]}
                      cy={ptSendai[1]}
                      r={(16 + rp * 255) / cam.z}
                      fill="none"
                      stroke="#EF4444"
                      strokeWidth={6 / cam.z}
                      opacity={1 - rp}
                    />
                  );
                })}
                <circle
                  cx={ptSendai[0]}
                  cy={ptSendai[1]}
                  r={12 / cam.z}
                  fill="#EF4444"
                  stroke="#FFFFFF"
                  strokeWidth={3 / cam.z}
                />
              </g>
            )}

            {/* Blackout flicker over Tokyo */}
            {isBlackout && (
              <circle
                cx={ptTokyo[0]}
                cy={ptTokyo[1]}
                r={58 / cam.z}
                fill={
                  frame % 8 < 3
                    ? "rgba(250,204,21,0.34)"
                    : "rgba(0,0,0,0.76)"
                }
                stroke="#FACC15"
                strokeWidth={3.5 / cam.z}
              />
            )}

            {/* 1890s animated dashed supply arcs into Tokyo & Osaka */}
            {isHistory1890s && (
              <>
                {frame >= 541 && (
                  <path
                    d={`M ${ptTokyo[0] + 185} ${ptTokyo[1] - 135} Q ${ptTokyo[0] + 95} ${ptTokyo[1] - 160} ${ptTokyo[0]} ${ptTokyo[1]}`}
                    fill="none"
                    stroke="#FB923C"
                    strokeWidth={5.2 / cam.z}
                    strokeDasharray="10 8"
                    strokeDashoffset={-frame * 1.6}
                  />
                )}
                {frame >= 604 && (
                  <path
                    d={`M ${ptOsaka[0] - 195} ${ptOsaka[1] - 115} Q ${ptOsaka[0] - 100} ${ptOsaka[1] - 155} ${ptOsaka[0]} ${ptOsaka[1]}`}
                    fill="none"
                    stroke="#60A5FA"
                    strokeWidth={5.2 / cam.z}
                    strokeDasharray="10 8"
                    strokeDashoffset={-frame * 1.6}
                  />
                )}
              </>
            )}
          </g>
        </svg>
      </div>

      {/* ================= LAYER 2: 1890s Fog / Cloud Overlay + Tilted Watermark ================= */}
      {isFlashbackFog && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            pointerEvents: "none",
            overflow: "hidden",
          }}
        >
          <div
            style={{
              position: "absolute",
              inset: -200,
              background:
                "radial-gradient(ellipse 65% 40% at 30% 25%, rgba(226,232,240,0.34), transparent 70%), radial-gradient(ellipse 70% 45% at 75% 65%, rgba(203,213,225,0.28), transparent 72%)",
              transform: `translateX(${fogDrift - 210}px)`,
            }}
          />
          <div
            style={{
              position: "absolute",
              inset: 0,
              background:
                "linear-gradient(180deg, rgba(148,163,184,0.20) 0%, rgba(15,23,42,0.10) 55%, rgba(15,23,42,0.44) 100%)",
            }}
          />
          {isHistory1890s && (
            <div
              style={{
                position: "absolute",
                left: "50%",
                top: 390,
                transform: `translate(-50%, -50%) rotate(-11deg) scale(${0.92 + pop(465, 18) * 0.08})`,
                fontSize: 228,
                fontWeight: 900,
                color: "rgba(255,255,255,0.24)",
                letterSpacing: "-0.03em",
                whiteSpace: "nowrap",
              }}
            >
              1890s
            </div>
          )}
        </div>
      )}

      {/* Atmospheric vignette */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background:
            "radial-gradient(circle at 50% 46%, transparent 32%, rgba(4, 12, 20, 0.62) 100%)",
          pointerEvents: "none",
        }}
      />

      {/* ================= SCENE 2: CLEAN CUTOUTS (NO WATERMARK, NO STICKER BORDER) ================= */}
      {isEquip && (
        <div style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
          {frame < 201 && (
            <div
              style={{
                position: "absolute",
                left: "50%",
                top: 830,
                width: 680,
                height: 460,
                transform: `translate(-50%, -50%) scale(${0.70 + pop(132, 12) * 0.30})`,
              }}
            >
              <img
                src={staticFile("assets/ep-035-clean/appliances.png")}
                style={{
                  width: "100%",
                  height: "100%",
                  objectFit: "contain",
                  filter: "drop-shadow(0 28px 40px rgba(0,0,0,0.75))",
                }}
              />
              {frame >= 150 && (
                <ProhibitionOverlay
                  size={430}
                  withLightning
                  opacity={Math.min(0.9, pop(150, 14) * 0.9)}
                />
              )}
            </div>
          )}

          {frame >= 198 && (
            <div
              style={{
                position: "absolute",
                left: "50%",
                top: 840,
                width: 780,
                height: 420,
                transform: `translate(-50%, -50%) scale(${0.72 + pop(198, 12) * 0.28})`,
              }}
            >
              <img
                src={staticFile("assets/ep-035-clean/shinkansen.png")}
                style={{
                  width: "100%",
                  height: "100%",
                  objectFit: "contain",
                  filter: "drop-shadow(0 28px 40px rgba(0,0,0,0.75))",
                }}
              />
              {frame >= 212 && (
                <ProhibitionOverlay
                  size={450}
                  opacity={Math.min(0.9, pop(212, 14) * 0.9)}
                />
              )}
            </div>
          )}
        </div>
      )}

      {/* ================= SCENE 3: 50Hz ORANGE / 60Hz BLUE ================= */}
      {isFreqSplit && (
        <>
          <div
            style={{
              position: "absolute",
              left: screenPt(ptEastLabel)[0] + 65,
              top: screenPt(ptEastLabel)[1] - 40,
              transform: `translate(-50%, -50%) scale(${pop(256, 13)})`,
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              pointerEvents: "none",
            }}
          >
            <div
              style={{
                fontSize: 108,
                fontWeight: 900,
                color: "#FFFFFF",
                WebkitTextStroke: "10px #EA580C",
                paintOrder: "stroke fill",
                textShadow:
                  "0 0 32px rgba(249,115,22,0.95), 0 10px 24px rgba(0,0,0,0.65)",
                lineHeight: 1,
              }}
            >
              50Hz
            </div>
            <div
              style={{
                fontSize: 38,
                fontWeight: 800,
                color: "#FED7AA",
                WebkitTextStroke: "5px #070B12",
                paintOrder: "stroke fill",
                marginTop: 6,
              }}
            >
              동일본
            </div>
          </div>

          {frame >= 296 && (
            <div
              style={{
                position: "absolute",
                left: screenPt(ptWestLabel)[0] - 40,
                top: screenPt(ptWestLabel)[1] + 45,
                transform: `translate(-50%, -50%) scale(${pop(296, 13)})`,
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                pointerEvents: "none",
              }}
            >
              <div
                style={{
                  fontSize: 108,
                  fontWeight: 900,
                  color: "#FFFFFF",
                  WebkitTextStroke: "10px #1D4ED8",
                  paintOrder: "stroke fill",
                  textShadow:
                    "0 0 32px rgba(59,130,246,0.95), 0 10px 24px rgba(0,0,0,0.65)",
                  lineHeight: 1,
                }}
              >
                60Hz
              </div>
              <div
                style={{
                  fontSize: 38,
                  fontWeight: 800,
                  color: "#BFDBFE",
                  WebkitTextStroke: "5px #070B12",
                  paintOrder: "stroke fill",
                  marginTop: 6,
                }}
              >
                서일본
              </div>
            </div>
          )}

          {frame >= 332 && (
            <div
              style={{
                position: "absolute",
                left: "50%",
                top: 1370,
                transform: "translateX(-50%)",
                display: "flex",
                gap: 48,
                opacity: pop(332, 16),
              }}
            >
              <svg width={260} height={68}>
                <path
                  d={makeSine(10, 34, 240, 4.2, frame * 0.28, 22)}
                  fill="none"
                  stroke="#60A5FA"
                  strokeWidth={6}
                  strokeLinecap="round"
                  style={{ filter: "drop-shadow(0 0 8px #2563EB)" }}
                />
              </svg>
              <svg width={260} height={68}>
                <path
                  d={makeSine(10, 34, 240, 3.0, frame * 0.20, 22)}
                  fill="none"
                  stroke="#FB923C"
                  strokeWidth={6}
                  strokeLinecap="round"
                  style={{ filter: "drop-shadow(0 0 8px #F97316)" }}
                />
              </svg>
            </div>
          )}
        </>
      )}

      {/* ================= SCENE 4: WHY ONLY JAPAN? ================= */}
      {isWhy && (
        <div
          style={{
            position: "absolute",
            left: "50%",
            top: 840,
            transform: `translate(-50%, -50%) scale(${0.7 + pop(388, 12) * 0.3})`,
            fontSize: 220,
            fontWeight: 900,
            color: "#FFFFFF",
            WebkitTextStroke: "14px #0A0F18",
            paintOrder: "stroke fill",
            textShadow: "0 18px 42px rgba(0,0,0,0.75)",
            pointerEvents: "none",
          }}
        >
          ?
        </div>
      )}

      {/* ================= SCENE 5: 1890s GENERATOR CUTOUT + DE / US ================= */}
      {isHistory1890s && (
        <>
          <div
            style={{
              position: "absolute",
              left: "50%",
              top: 650,
              width: 440,
              height: 440,
              transform: `translate(-50%, -50%) scale(${0.76 + pop(478, 14) * 0.24})`,
              pointerEvents: "none",
            }}
          >
            <img
              src={staticFile("assets/ep-035-clean/generator.png")}
              style={{
                width: "100%",
                height: "100%",
                objectFit: "contain",
                filter: "drop-shadow(0 24px 36px rgba(0,0,0,0.78))",
              }}
            />
          </div>

          {frame >= 541 && (
            <>
              <div
                style={{
                  position: "absolute",
                  right: 68,
                  top: 760,
                  display: "flex",
                  alignItems: "center",
                  gap: 16,
                  background: "rgba(10,16,26,0.82)",
                  border: "3px solid #FB923C",
                  borderRadius: 18,
                  padding: "12px 22px",
                  transform: `scale(${pop(541, 13)})`,
                  boxShadow: "0 12px 28px rgba(0,0,0,0.58)",
                }}
              >
                <img
                  src={staticFile("flags/de.svg")}
                  style={{ width: 66, height: 44, borderRadius: 5 }}
                />
                <div style={{ display: "flex", flexDirection: "column" }}>
                  <span style={{ fontSize: 28, fontWeight: 800, color: "#E2E8F0" }}>
                    1895 독일
                  </span>
                  <span style={{ fontSize: 34, fontWeight: 900, color: "#FB923C" }}>
                    50Hz
                  </span>
                </div>
              </div>
              <CityLabel
                text="도쿄"
                x={screenPt(ptTokyo)[0]}
                y={screenPt(ptTokyo)[1]}
                color="#FB923C"
                scale={pop(546, 13)}
              />
            </>
          )}

          {frame >= 604 && (
            <>
              <div
                style={{
                  position: "absolute",
                  left: 68,
                  top: 760,
                  display: "flex",
                  alignItems: "center",
                  gap: 16,
                  background: "rgba(10,16,26,0.82)",
                  border: "3px solid #60A5FA",
                  borderRadius: 18,
                  padding: "12px 22px",
                  transform: `scale(${pop(604, 13)})`,
                  boxShadow: "0 12px 28px rgba(0,0,0,0.58)",
                }}
              >
                <img
                  src={staticFile("flags/us.svg")}
                  style={{ width: 66, height: 44, borderRadius: 5 }}
                />
                <div style={{ display: "flex", flexDirection: "column" }}>
                  <span style={{ fontSize: 28, fontWeight: 800, color: "#E2E8F0" }}>
                    1897 미국
                  </span>
                  <span style={{ fontSize: 34, fontWeight: 900, color: "#60A5FA" }}>
                    60Hz
                  </span>
                </div>
              </div>
              <CityLabel
                text="오사카"
                x={screenPt(ptOsaka)[0]}
                y={screenPt(ptOsaka)[1]}
                color="#60A5FA"
                scale={pop(609, 13)}
              />
            </>
          )}
        </>
      )}

      {/* ================= SCENE 6: GLOWING LIGHTBULB CUTOUT ================= */}
      {isBulb && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            paddingBottom: 200,
            pointerEvents: "none",
          }}
        >
          <div style={{ position: "relative", width: 420, height: 480 }}>
            <div
              style={{
                position: "absolute",
                left: "50%",
                top: "38%",
                width: 440,
                height: 440,
                borderRadius: 999,
                transform: "translate(-50%, -50%)",
                background:
                  "radial-gradient(circle, rgba(253,224,71,0.55) 0%, rgba(250,204,21,0.14) 55%, transparent 75%)",
                opacity: 0.8 + Math.sin(frame * 0.22) * 0.18,
              }}
            />
            <img
              src={staticFile("assets/ep-035-clean/lightbulb.png")}
              style={{
                width: "100%",
                height: "100%",
                objectFit: "contain",
                position: "relative",
                transform: `scale(${0.74 + pop(659, 14) * 0.26})`,
                filter: "drop-shadow(0 22px 36px rgba(0,0,0,0.70))",
              }}
            />
          </div>
          <div
            style={{
              display: "flex",
              gap: 32,
              marginTop: 18,
              opacity: pop(729, 16),
            }}
          >
            <div
              style={{
                fontSize: 44,
                fontWeight: 900,
                color: "#FFFFFF",
                WebkitTextStroke: "6px #EA580C",
                paintOrder: "stroke fill",
                textShadow: "0 0 18px rgba(249,115,22,0.85)",
              }}
            >
              50Hz ✓
            </div>
            <div
              style={{
                fontSize: 44,
                fontWeight: 900,
                color: "#FFFFFF",
                WebkitTextStroke: "6px #1D4ED8",
                paintOrder: "stroke fill",
                textShadow: "0 0 18px rgba(37,99,235,0.85)",
              }}
            >
              60Hz ✓
            </div>
          </div>
        </div>
      )}

      {/* ================= SCENE 7: MOUNT FUJI COLLISION ================= */}
      {isFuji && (
        <>
          <CityLabel
            text="도쿄"
            x={screenPt(ptTokyo)[0]}
            y={screenPt(ptTokyo)[1]}
            color="#FB923C"
          />
          <CityLabel
            text="오사카"
            x={screenPt(ptOsaka)[0]}
            y={screenPt(ptOsaka)[1]}
            color="#60A5FA"
          />
          {frame >= 916 && (
            <CityLabel
              text="후지산"
              x={screenPt(ptFuji)[0]}
              y={screenPt(ptFuji)[1] - 12}
              color="#FDE047"
              scale={pop(916, 12)}
            />
          )}
        </>
      )}

      {/* ================= SCENE 8: CONVERTER BRIDGE ================= */}
      {isConverter && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            paddingBottom: 220,
            gap: 36,
            pointerEvents: "none",
          }}
        >
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 28,
              transform: `scale(${0.78 + pop(1056, 14) * 0.22})`,
            }}
          >
            <div
              style={{
                fontSize: 78,
                fontWeight: 900,
                color: "#FFFFFF",
                WebkitTextStroke: "8px #1D4ED8",
                paintOrder: "stroke fill",
                textShadow: "0 0 24px rgba(59,130,246,0.9)",
              }}
            >
              60Hz
            </div>
            <div
              style={{
                width: 190,
                height: 120,
                borderRadius: 22,
                background: "rgba(10,18,30,0.88)",
                border: "4px solid #FDE047",
                boxShadow: "0 0 32px rgba(253,224,71,0.45)",
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <span style={{ fontSize: 44, fontWeight: 900, color: "#FDE047" }}>
                ⇄
              </span>
              <span style={{ fontSize: 22, fontWeight: 800, color: "#E2E8F0" }}>
                주파수 변환소
              </span>
            </div>
            <div
              style={{
                fontSize: 78,
                fontWeight: 900,
                color: "#FFFFFF",
                WebkitTextStroke: "8px #EA580C",
                paintOrder: "stroke fill",
                textShadow: "0 0 24px rgba(249,115,22,0.9)",
              }}
            >
              50Hz
            </div>
          </div>
          {frame < 1056 && (
            <div
              style={{
                fontSize: 40,
                fontWeight: 800,
                color: "#FCA5A5",
                WebkitTextStroke: "5px #070B12",
                paintOrder: "stroke fill",
              }}
            >
              전력 설비 전면 교체 불가
            </div>
          )}
        </div>
      )}

      {/* ================= SCENE 9: 2011 EARTHQUAKE STAT ================= */}
      {isQuake && frame >= 1196 && (
        <div
          style={{
            position: "absolute",
            left: "50%",
            top: 430,
            transform: `translate(-50%, -50%) scale(${pop(1196, 13)})`,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            pointerEvents: "none",
          }}
        >
          <div
            style={{
              fontSize: 124,
              fontWeight: 900,
              color: "#EF4444",
              WebkitTextStroke: "10px #070B12",
              paintOrder: "stroke fill",
              textShadow: "0 0 32px rgba(239,68,68,0.8)",
              lineHeight: 1,
            }}
          >
            -1/3
          </div>
          <div
            style={{
              fontSize: 38,
              fontWeight: 800,
              color: "#FFFFFF",
              WebkitTextStroke: "6px #070B12",
              paintOrder: "stroke fill",
              marginTop: 6,
            }}
          >
            동일본 전력 상실
          </div>
        </div>
      )}

      {/* ================= SCENE 10: BLACKOUT LABEL ================= */}
      {isBlackout && (
        <CityLabel
          text="도쿄 · 순환 정전"
          x={screenPt(ptTokyo)[0]}
          y={screenPt(ptTokyo)[1] - 42}
          color="#FACC15"
          scale={pop(1382, 13)}
        />
      )}

      {/* ================= SCENE 11: FINALE LABELS ================= */}
      {isFinale && (
        <>
          <div
            style={{
              position: "absolute",
              left: screenPt(ptEastLabel)[0] + 65,
              top: screenPt(ptEastLabel)[1] - 40,
              fontSize: 96,
              fontWeight: 900,
              color: "#FFFFFF",
              WebkitTextStroke: "9px #EA580C",
              paintOrder: "stroke fill",
              textShadow: "0 0 28px rgba(249,115,22,0.92)",
              transform: "translate(-50%, -50%)",
              pointerEvents: "none",
            }}
          >
            50Hz
          </div>
          <div
            style={{
              position: "absolute",
              left: screenPt(ptWestLabel)[0] - 40,
              top: screenPt(ptWestLabel)[1] + 45,
              fontSize: 96,
              fontWeight: 900,
              color: "#FFFFFF",
              WebkitTextStroke: "9px #1D4ED8",
              paintOrder: "stroke fill",
              textShadow: "0 0 28px rgba(59,130,246,0.92)",
              transform: "translate(-50%, -50%)",
              pointerEvents: "none",
            }}
          >
            60Hz
          </div>
        </>
      )}

      {/* ================= LAYER 4: MAPLEDGE HOOK (RED BOX) & BODY SUBTITLES ================= */}
      <div
        style={{
          position: "absolute",
          left: 48,
          right: 48,
          bottom: 245,
          display: "flex",
          justifyContent: "center",
          pointerEvents: "none",
        }}
      >
        {captionCue[2] ? (
          <div
            style={{
              background: "#D92020",
              borderRadius: 12,
              padding: "16px 32px",
              boxShadow: "0 12px 28px rgba(0,0,0,0.62)",
              maxWidth: 960,
            }}
          >
            <div
              style={{
                fontSize: 54,
                fontWeight: 800,
                color: "#FFFFFF",
                textAlign: "center",
                lineHeight: 1.32,
                whiteSpace: "pre-line",
                letterSpacing: "-0.02em",
              }}
            >
              {captionCue[1]}
            </div>
          </div>
        ) : (
          <div
            style={{
              fontSize: 56,
              fontWeight: 800,
              color: "#FFFFFF",
              textAlign: "center",
              lineHeight: 1.3,
              whiteSpace: "pre-line",
              letterSpacing: "-0.02em",
              WebkitTextStroke: "9px #070B12",
              paintOrder: "stroke fill",
              textShadow: "0 6px 18px rgba(0,0,0,0.75)",
              maxWidth: 960,
            }}
          >
            {captionCue[1]}
          </div>
        )}
      </div>

      {/* Tiny subtle source credit */}
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          bottom: 185,
          textAlign: "center",
          fontSize: 18,
          fontWeight: 600,
          color: "rgba(255,255,255,0.42)",
          pointerEvents: "none",
        }}
      >
        Natural Earth · Esri World Imagery
      </div>
    </div>
  );
};
