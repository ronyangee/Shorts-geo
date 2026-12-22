import React, { useMemo } from "react";
import { interpolate, Easing, staticFile } from "remotion";
import { THEME_V2 } from "../theme/tokens";
import { GlassPanel } from "./GlassPanel";
import { createMapProjection } from "../map/Projection";
import { getRasterAsset, loadRegionDataset } from "../map/MapDataLoader";

export type CrossSectionKind =
  | "crossSectionTunnel"
  | "crossSectionShuttle"
  | "crossSectionHeating"
  | "crossSectionCapeHorn"
  | "crossSectionPanamaTerrain"
  | "crossSectionPanamaLocks"
  | "crossSectionDiomedeIslands"
  | "crossSectionDiomedeTime"
  | "crossSectionDiomedeIce"
  | "crossSectionPheasantPhoto"
  | "crossSectionPheasantCalendar"
  | "crossSectionPheasantTreaty"
  | "crossSectionPheasantCloseup" | "crossSectionNemoIsland" | "crossSectionNemoISS" | "crossSectionNemoCemetery" | "crossSectionNemoHistory"
  | "crossSectionSvalbardTown"
  | "crossSectionSvalbardPermafrost"
  | "crossSectionSvalbardRules"
  | "crossSectionSvalbardSeedVault"
  | "crossSectionBirTawilSat"
  | "crossSectionBirTawilBorderAnim"
  | "crossSectionBirTawilDualPhoto"
  | "crossSectionBirTawilTugAnim"
  | "crossSectionBirTawilFlagAnim"
  | "crossSectionBaarleDoorPhoto"
  | "crossSectionBaarlePuzzleAnim"
  | "crossSectionBaarleFrontDoorAnim"
  | "crossSectionBaarleCovidPhoto"
  | "crossSectionBaarleTwoNumbers"
  | "crossSectionRichatISS"
  | "crossSectionRichatSeoulCompare"
  | "crossSectionRichatMeteorDebunk"
  | "crossSectionRichatDomeAnim"
  | "crossSectionRichatGround"
  | "crossSectionRichatLandmark"
  | "crossSectionSocotraAlien"
  | "crossSectionSocotraBlood"
  | "crossSectionSocotraDriftAnim"
  | "crossSectionSocotraEndemic"
  | "crossSectionSocotraUnesco"
  | "crossSectionCatatumboStorm"
  | "crossSectionCatatumboThermalAnim"
  | "crossSectionCatatumboSat"
  | "crossSectionCatatumboBeaconAnim"
  | "crossSectionCatatumboVillage"
  | "crossSectionDarvazaAerial"
  | "crossSectionDarvazaCollapseAnim"
  | "crossSectionDarvazaFlames"
  | "crossSectionDarvazaThermalAnim"
  | "crossSectionDarvazaNight"
  | "crossSectionGibraltarRoad"
  | "crossSectionGibraltarBarrierAnim"
  | "crossSectionGibraltarBay"
  | "crossSectionGibraltarTunnelAnim"
  | "crossSectionGibraltarWalk"
  | "crossSectionOrkneyIslander"
  | "crossSectionOrkneyCompareAnim"
  | "crossSectionOrkneyRunway"
  | "crossSectionOrkneyCommuteAnim"
  | "crossSectionOrkneyRecord"
  | "crossSectionUyuniSize"
  | "crossSectionUyuniFormationAnim"
  | "crossSectionUyuniMirror"
  | "crossSectionUyuniDryHex"
  | "crossSectionUyuniLithiumAnim"
  | "crossSectionSilfraPlatesAnim"
  | "crossSectionSilfraDriftAnim"
  | "crossSectionSilfraClearWater"
  | "crossSectionSilfraTempAnim"
  | "crossSectionSilfraLagoon"
  | "crossSectionDeadSeaDepthAnim"
  | "crossSectionDeadSeaSalinityAnim"
  | "crossSectionDeadSeaFloat"
  | "crossSectionDeadSeaSaltPillar"
  | "crossSectionDeadSeaShrinkAnim"
  | "crossSectionWhittierStorm"
  | "crossSectionWhittierTowerAnim"
  | "crossSectionWhittierTunnel"
  | "crossSectionWhittierScheduleAnim"
  | "crossSectionSetenilErosionAnim"
  | "crossSectionSetenilCaveHouseAnim"
  | "crossSectionSetenilCafe"
  | "crossSectionSetenilVillage"
  | "crossSectionGuoliangStairs"
  | "crossSectionGuoliangChiselAnim"
  | "crossSectionGuoliangWindows"
  | "crossSectionGuoliangTourism"
  | "crossSectionIjenCrater"
  | "crossSectionIjenBlueFireAnim"
  | "crossSectionIjenMiner"
  | "crossSectionIjenCarryAnim"
  | "crossSectionNamibBenguelaAnim"
  | "crossSectionNamibTide"
  | "crossSectionNamibFogAnim"
  | "crossSectionUrosReedPhoto"
  | "crossSectionUrosLayerAnim"
  | "crossSectionUrosBoatPhoto"
  | "crossSectionRetbaPinkPhoto" | "crossSectionRetbaAlgaeAnim" | "crossSectionRetbaSaltPhoto" | "crossSectionRetbaButterAnim"
  | "crossSectionLencoisAerialPhoto" | "crossSectionLencoisRockAnim" | "crossSectionLencoisLagoonPhoto" | "crossSectionLencoisFishAnim"
  | "crossSectionDallolPoolPhoto" | "crossSectionDallolAcidAnim" | "crossSectionDallolSaltPhoto" | "crossSectionDallolHeatAnim"
  | "crossSectionRacetrackTrailPhoto" | "crossSectionRacetrackMysteryAnim" | "crossSectionRacetrackClosePhoto" | "crossSectionRacetrackIceAnim"
  | "crossSectionNatronBloodPhoto" | "crossSectionNatronAlkaliAnim" | "crossSectionNatronCrustPhoto" | "crossSectionNatronCalcifyAnim"
  | "crossSectionCrookedRowPhoto" | "crossSectionCrookedBendAnim" | "crossSectionCrookedTrunkPhoto" | "crossSectionCrookedMysteryAnim";

export const CrossSectionScene: React.FC<{
  kind: CrossSectionKind;
  elapsed: number;
  title?: string;
  subtitle?: string;
}> = ({ kind, elapsed, title, subtitle }) => {
  const fade = 1;

  // Wide Americas / Cape Horn vs Panama shortcut cut using real d3-geo + satellite raster
  const americasMap = useMemo(() => {
    if (kind !== "crossSectionCapeHorn") return null;
    const proj = createMapProjection({
      fitBounds: [[-110.0, -58.0], [-34.0, 38.0]],
    });
    const dataset = loadRegionDataset("ne-110m-admin0");
    const raster = getRasterAsset("earth-relief-v1");
    const rect = proj.projectRasterBounds(raster.bounds);
    const capeHornPts: [number, number][] = [
      [-74.0, 40.7],   // New York
      [-60.0, 20.0],
      [-32.0, -6.0],
      [-50.0, -38.0],
      [-67.3, -56.5],  // Cape Horn
      [-80.0, -35.0],
      [-95.0, 0.0],
      [-122.4, 37.8],  // San Francisco
    ];
    const panamaPts: [number, number][] = [
      [-74.0, 40.7],
      [-76.0, 22.0],
      [-79.9, 9.2],    // Panama Canal
      [-98.0, 18.0],
      [-122.4, 37.8],
    ];
    return { proj, dataset, raster, rect, capeHornPts, panamaPts };
  }, [kind]);

  if (kind === "crossSectionCapeHorn" && americasMap) {
    const { proj, dataset, raster, rect, capeHornPts, panamaPts } = americasMap;
    const detourProg = interpolate(elapsed, [6, 55], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const shortProg = interpolate(elapsed, [40, 85], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

    const buildPath = (coords: [number, number][], prog: number) => {
      const pts = coords.map((c) => proj.project(c));
      const maxIdx = Math.max(1, Math.floor(prog * (pts.length - 1)));
      const sub = pts.slice(0, maxIdx + 1);
      return sub.map((p, i) => `${i === 0 ? "M" : "L"} ${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(" ");
    };

    const panamaPt = proj.project([-79.9, 9.2]);

    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: THEME_V2.oceanDeep, opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <image
            href={staticFile(raster.path.replace(/^\//, ""))}
            x={rect.x}
            y={rect.y}
            width={rect.width}
            height={rect.height}
            preserveAspectRatio="none"
          />
          {dataset.features.map((f, idx) => (
            <path
              key={idx}
              d={proj.pathGenerator(f) ?? ""}
              fill="none"
              stroke={THEME_V2.border}
              strokeOpacity={0.35}
              strokeWidth={1.2}
            />
          ))}
          {/* Cape Horn Detour (Obstacle Red Dashed) */}
          <path
            d={buildPath(capeHornPts, detourProg)}
            fill="none"
            stroke={THEME_V2.obstacle}
            strokeWidth={7}
            strokeDasharray="16 10"
            strokeLinecap="round"
          />
          {/* Panama Shortcut (Route Blue Solid) */}
          <path
            d={buildPath(panamaPts, shortProg)}
            fill="none"
            stroke="#FFFFFF"
            strokeWidth={11}
            strokeLinecap="round"
          />
          <path
            d={buildPath(panamaPts, shortProg)}
            fill="none"
            stroke={THEME_V2.route}
            strokeWidth={7}
            strokeLinecap="round"
          />
          {/* Panama highlight ring */}
          <circle cx={panamaPt[0]} cy={panamaPt[1]} r={24} fill={THEME_V2.focus} fillOpacity={0.3} stroke={THEME_V2.titleAccent} strokeWidth={4} />
        </svg>
        <div style={{ position: "absolute", left: 84, right: 84, top: 385, textAlign: "center" }}>
          <GlassPanel padding="14px 22px">
            <div style={{ fontSize: 36, fontWeight: 800, color: THEME_V2.titleAccent }}>
              {title ?? "남아메리카 우회 항로 vs 파나마 지름길"}
            </div>
            <div style={{ fontSize: 27, fontWeight: 600, color: THEME_V2.ink, marginTop: 4 }}>
              {subtitle ?? "혼곶 우회 대비 약 12,875km 단축 · 82km 운하"}
            </div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionPanamaTerrain") {
    const xPos = interpolate(elapsed, [15, 70], [180, 540], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #091F33 0%, #10324E 55%, #3B2D22 55%, #231912 100%)",
          opacity: fade,
        }}
      >
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          {/* Pacific & Atlantic sea levels */}
          <rect x={40} y={960} width={220} height={140} fill="#256CA8" fillOpacity={0.85} />
          <rect x={820} y={960} width={220} height={140} fill="#256CA8" fillOpacity={0.85} />
          {/* Mountain spine (Continental Divide) */}
          <path
            d="M 220 1100 L 340 830 L 490 720 L 630 780 L 760 870 L 860 1100 Z"
            fill="#564334"
            stroke="#9C8470"
            strokeWidth={4}
          />
          {/* Sea-level dashed tunnel attempt + red X */}
          <line x1={250} y1={1020} x2={xPos} y2={1020} stroke={THEME_V2.obstacle} strokeWidth={8} strokeDasharray="16 10" />
          {elapsed > 45 && (
            <g transform="translate(540, 1020)">
              <circle r={34} fill="#14222E" stroke={THEME_V2.obstacle} strokeWidth={5} />
              <path d="M-15,-15 L15,15 M15,-15 L-15,15" stroke={THEME_V2.obstacle} strokeWidth={7} strokeLinecap="round" />
            </g>
          )}
          {/* +26m Gatun Lake level indicator */}
          <rect x={360} y={810} width={360} height={54} rx={8} fill="#398AD8" fillOpacity={0.88} stroke="#A4DEFF" strokeWidth={3} />
          <text x={540} y={847} textAnchor="middle" fill="#FFFFFF" fontSize={28} fontWeight={800} fontFamily="Pretendard">
            가툰 호수 (해발 +26m)
          </text>
          <text x={150} y={940} textAnchor="middle" fill="#A4DEFF" fontSize={26} fontWeight={700} fontFamily="Pretendard">
            태평양 0m
          </text>
          <text x={930} y={940} textAnchor="middle" fill="#A4DEFF" fontSize={26} fontWeight={700} fontFamily="Pretendard">
            대서양 0m
          </text>
        </svg>
        <div style={{ position: "absolute", left: 84, right: 84, top: 385, textAlign: "center" }}>
          <GlassPanel padding="14px 22px">
            <div style={{ fontSize: 36, fontWeight: 800, color: THEME_V2.titleAccent }}>
              {title ?? "산맥을 그대로 파낼 수 없었던 이유"}
            </div>
            <div style={{ fontSize: 27, fontWeight: 600, color: THEME_V2.ink, marginTop: 4 }}>
              {subtitle ?? "19세기 해수면 굴착 실패 → +26m 인공 호수 건설 · 개념도"}
            </div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionPanamaLocks") {
    // 366 frames total (480..846):
    // 0..100: ship enters left lock & water rises to +26m
    // 100..230: ship crosses Gatun Lake at +26m
    // 230..360: ship enters right lock & water lowers to 0m
    const shipX = interpolate(elapsed, [10, 90, 140, 230, 320], [130, 290, 290, 770, 910], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    const riseY = interpolate(elapsed, [95, 145], [0, -145], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.inOut(Easing.cubic),
    });
    const lowerY = interpolate(elapsed, [235, 295], [0, 145], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.inOut(Easing.cubic),
    });
    const shipY = 930 + riseY + lowerY;
    const leftWaterH = interpolate(elapsed, [95, 145], [70, 215], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const rightWaterH = interpolate(elapsed, [235, 295], [215, 70], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #081E32 0%, #0F3454 58%, #2E3D46 58%, #1C272E 100%)",
          opacity: fade,
        }}
      >
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          {/* Left Ocean (0m) */}
          <rect x={40} y={960} width={160} height={130} fill="#1E5F96" />
          {/* Left Lock Chamber */}
          <rect x={210} y={760} width={160} height={330} fill="#0B2236" stroke="#8FB4CF" strokeWidth={4} />
          <rect x={214} y={1086 - leftWaterH} width={152} height={leftWaterH} fill="#398AD8" fillOpacity={0.88} />

          {/* Gatun Lake (+26m elevated channel) */}
          <rect x={370} y={815} width={340} height={140} fill="#398AD8" fillOpacity={0.88} stroke="#A4DEFF" strokeWidth={3} />
          <text x={540} y={795} textAnchor="middle" fill={THEME_V2.titleAccent} fontSize={30} fontWeight={800} fontFamily="Pretendard">
            해발 +26m 가툰 호수
          </text>

          {/* Right Lock Chamber */}
          <rect x={710} y={760} width={160} height={330} fill="#0B2236" stroke="#8FB4CF" strokeWidth={4} />
          <rect x={714} y={1086 - rightWaterH} width={152} height={rightWaterH} fill="#398AD8" fillOpacity={0.88} />
          {/* Right Ocean (0m) */}
          <rect x={880} y={960} width={160} height={130} fill="#1E5F96" />

          {/* Ship moving & riding water elevator */}
          <g transform={`translate(${shipX - 55}, ${shipY - 35})`}>
            <path d="M10 38 L22 58 L92 58 L104 38 Z" fill={THEME_V2.focus} stroke="#FFF5D6" strokeWidth={2.5} />
            <rect x={35} y={16} width={36} height={22} rx={3} fill="#F7FAFF" stroke="#102536" strokeWidth={2} />
          </g>

          <text x={290} y={1135} textAnchor="middle" fill="#A4DEFF" fontSize={26} fontWeight={700} fontFamily="Pretendard">
            상승 갑문
          </text>
          <text x={790} y={1135} textAnchor="middle" fill="#A4DEFF" fontSize={26} fontWeight={700} fontFamily="Pretendard">
            하강 갑문
          </text>
        </svg>
        <div style={{ position: "absolute", left: 84, right: 84, top: 385, textAlign: "center" }}>
          <GlassPanel padding="14px 22px">
            <div style={{ fontSize: 36, fontWeight: 800, color: THEME_V2.titleAccent }}>
              {title ?? "물 엘리베이터: 갑문 작동 원리"}
            </div>
            <div style={{ fontSize: 27, fontWeight: 600, color: THEME_V2.ink, marginTop: 4 }}>
              {subtitle ?? "호수 민물 유입·배수로 선박 승강 · 개념도(비례 아님)"}
            </div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionHeating") {
    const flowOffset = (elapsed * 3) % 40;
    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #0D2034 0%, #132C44 52%, #5B3E2E 52%, #3D281D 100%)",
          opacity: fade,
        }}
      >
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <rect x={140} y={560} width={220} height={440} rx={8} fill="#18324B" stroke="#7FA8C9" strokeWidth={3} />
          <rect x={440} y={480} width={260} height={520} rx={8} fill="#1C3955" stroke="#7FA8C9" strokeWidth={3} />
          {[610, 710, 810].map((wy) =>
            [480, 560, 640].map((wx) => (
              <rect
                key={`${wx}-${wy}`}
                x={wx}
                y={wy}
                width={38}
                height={48}
                rx={4}
                fill="#FFBF5A"
                fillOpacity={interpolate(elapsed, [18, 40], [0.2, 0.95], {
                  extrapolateLeft: "clamp",
                  extrapolateRight: "clamp",
                })}
              />
            ))
          )}
          <path d="M250 960 L250 1120 L570 1120 L570 960" fill="none" stroke="#E85F50" strokeWidth={18} strokeLinecap="round" strokeLinejoin="round" />
          <path d="M290 960 L290 1200 L610 1200 L610 960" fill="none" stroke="#479CE5" strokeWidth={18} strokeLinecap="round" strokeLinejoin="round" />
          <path d="M250 1120 L570 1120" fill="none" stroke="#FFE082" strokeWidth={6} strokeDasharray="16 24" strokeDashoffset={-flowOffset} />
          <path d="M610 1200 L290 1200" fill="none" stroke="#A4DEFF" strokeWidth={6} strokeDasharray="16 24" strokeDashoffset={-flowOffset} />
        </svg>
        <div style={{ position: "absolute", left: 84, right: 84, top: 395, textAlign: "center" }}>
          <GlassPanel padding="14px 22px">
            <div style={{ fontSize: 38, fontWeight: 800, color: THEME_V2.titleAccent }}>
              {title ?? "단면 모식도 (DEMO)"}
            </div>
            <div style={{ fontSize: 28, fontWeight: 500, color: THEME_V2.ink, marginTop: 4 }}>
              {subtitle ?? "지하 열배관 공급·회수 개념도 (비례 아님)"}
            </div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionShuttle") {
    const carX = interpolate(elapsed, [12, 70], [90, 395], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.inOut(Easing.cubic),
    });
    const trainMove = interpolate(elapsed, [85, 165], [0, 340], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.in(Easing.cubic),
    });

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #072238 0%, #0D3554 55%, #1A2F3D 55%, #12212C 100%)",
          opacity: fade,
        }}
      >
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <path d="M 60 560 Q 260 530 460 560 T 860 560 T 1020 560" fill="none" stroke="#4B9DEB" strokeWidth={4} strokeOpacity={0.55} />
          <rect x={60} y={760} width={920} height={290} rx={28} fill="#0F2233" stroke="#7DA5C4" strokeWidth={4} />
          <line x1={80} y1={1010} x2={960} y2={1010} stroke="#CBD7E0" strokeWidth={6} />
          <g transform={`translate(${trainMove}, 0)`}>
            <rect x={330} y={810} width={450} height={185} rx={18} fill="#254C6E" stroke="#F5F7F4" strokeWidth={3.5} />
            <rect x={355} y={835} width={400} height={115} rx={10} fill="#102536" stroke="#64C7FA" strokeWidth={2} />
            {[380, 450, 660, 730].map((wx) => (
              <circle key={wx} cx={wx} cy={1000} r={14} fill="#9DB2C2" stroke="#FFFFFF" strokeWidth={2} />
            ))}
            <g transform={`translate(${carX}, 885)`}>
              <path d="M10 38 L22 14 C25 8 31 6 39 6 L88 6 C96 6 102 8 106 14 L118 38 L126 42 L126 58 L4 58 L4 42 Z" fill="#F7A13A" stroke="#FFF5D6" strokeWidth={2.5} />
              <circle cx={30} cy={58} r={11} fill="#162634" stroke="#FFF" strokeWidth={2} />
              <circle cx={98} cy={58} r={11} fill="#162634" stroke="#FFF" strokeWidth={2} />
            </g>
          </g>
        </svg>
        <div style={{ position: "absolute", left: 84, right: 84, top: 395, textAlign: "center" }}>
          <GlassPanel padding="16px 24px">
            <div style={{ fontSize: 38, fontWeight: 800, color: THEME_V2.titleAccent }}>
              {title ?? "차량 전용 셔틀 열차 (LeShuttle)"}
            </div>
            <div style={{ fontSize: 28, fontWeight: 500, color: THEME_V2.ink, marginTop: 6 }}>
              {subtitle ?? "자동차는 객차에 실려 철도로 이동 · 개념도(비례 아님)"}
            </div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  const bore1Scale = interpolate(elapsed, [4, 22], [0.2, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(1.2)) });
  const bore2Scale = interpolate(elapsed, [16, 34], [0.2, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(1.2)) });
  const bore3Scale = interpolate(elapsed, [28, 46], [0.2, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(1.2)) });

  if (kind === "crossSectionDiomedeIslands") {
    const lineProg = interpolate(elapsed, [4, 28], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    });
    const distProg = interpolate(elapsed, [18, 46], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    });

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #071527 0%, #0C233F 58%, #071320 100%)",
          opacity: fade,
        }}
      >
        <div style={{ position: "absolute", left: 80, right: 80, top: 365, display: "flex", justifyContent: "center" }}>
          <GlassPanel style={{ padding: "18px 30px", width: "100%", textAlign: "center" }}>
            <div style={{ fontSize: 30, fontWeight: 800, color: THEME_V2.ink }}>
              {title ?? "두 섬 사이, 단 3.8 km"}
            </div>
            <div style={{ fontSize: 21, fontWeight: 500, color: "#C8D8E8", marginTop: 6 }}>
              {subtitle ?? "베링해 한가운데 · 미국·러시아 해상 국경"}
            </div>
          </GlassPanel>
        </div>

        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          {/* Ocean surface */}
          <rect x={0} y={880} width={1080} height={560} fill="rgba(22, 68, 114, 0.45)" />
          <line x1={0} y1={880} x2={1080} y2={880} stroke="#63C7FF" strokeWidth={2.5} opacity={0.55} />

          {/* Big Diomede (Russia, West/Left) */}
          <path
            d="M 70,960 L 120,760 L 210,730 L 340,745 L 415,880 L 430,960 Z"
            fill="#3B2E26"
            stroke="#F5B841"
            strokeWidth={3.5}
          />
          <text x={245} y={675} textAnchor="middle" fill="#F5B841" fontSize={30} fontWeight={800}>
            빅 다이오미드
          </text>
          <text x={245} y={710} textAnchor="middle" fill="#DCE8F5" fontSize={22} fontWeight={600}>
            러시아 (무인도)
          </text>

          {/* Little Diomede (USA, East/Right) */}
          <path
            d="M 650,960 L 675,880 L 735,775 L 855,765 L 950,830 L 995,960 Z"
            fill="#27394D"
            stroke="#42D7FF"
            strokeWidth={3.5}
          />
          <text x={820} y={705} textAnchor="middle" fill="#42D7FF" fontSize={30} fontWeight={800}>
            리틀 다이오미드
          </text>
          <text x={820} y={740} textAnchor="middle" fill="#DCE8F5" fontSize={22} fontWeight={600}>
            미국 알래스카
          </text>

          {/* International Date Line */}
          <line
            x1={540}
            y1={560}
            x2={540}
            y2={560 + 540 * lineProg}
            stroke="#FF6B57"
            strokeWidth={5}
            strokeDasharray="14 10"
          />
          {lineProg > 0.3 && (
            <g opacity={Math.min(1, (lineProg - 0.3) * 2)}>
              <rect x={410} y={530} width={260} height={44} rx={12} fill="#2A1215" stroke="#FF6B57" strokeWidth={2} />
              <text x={540} y={560} textAnchor="middle" fill="#FF8C7A" fontSize={22} fontWeight={800}>
                국제 날짜변경선
              </text>
            </g>
          )}

          {/* 3.8 km distance measurement */}
          <g opacity={distProg}>
            <line x1={425} y1={1035} x2={425 + 230 * distProg} y2={1035} stroke="#42D7FF" strokeWidth={4} />
            <circle cx={425} cy={1035} r={7} fill="#42D7FF" />
            <circle cx={655} cy={1035} r={7} fill="#42D7FF" />
            <rect x={450} y={1058} width={180} height={54} rx={14} fill="rgba(11, 25, 44, 0.9)" stroke="#42D7FF" strokeWidth={2} />
            <text x={540} y={1095} textAnchor="middle" fill="#FFFFFF" fontSize={30} fontWeight={800}>
              3.8 km
            </text>
          </g>
        </svg>
      </div>
    );
  }

  if (kind === "crossSectionDiomedeTime") {
    const cardPop = interpolate(elapsed, [0, 20], [0.92, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    });
    const diffPop = interpolate(elapsed, [12, 30], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.back(1.3)),
    });

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #071527 0%, #0D223D 55%, #071320 100%)",
          opacity: fade,
        }}
      >
        <div style={{ position: "absolute", left: 80, right: 80, top: 365, display: "flex", justifyContent: "center" }}>
          <GlassPanel style={{ padding: "18px 30px", width: "100%", textAlign: "center" }}>
            <div style={{ fontSize: 30, fontWeight: 800, color: THEME_V2.ink }}>
              {title ?? "같은 순간, 완전히 다른 날짜"}
            </div>
            <div style={{ fontSize: 21, fontWeight: 500, color: "#C8D8E8", marginTop: 6 }}>
              {subtitle ?? "표준시 기준 무려 21시간 차이"}
            </div>
          </GlassPanel>
        </div>

        {/* Dual Time Cards */}
        <div
          style={{
            position: "absolute",
            left: 64,
            right: 64,
            top: 560,
            display: "flex",
            gap: 28,
            justifyContent: "center",
            transform: `scale(${cardPop})`,
          }}
        >
          {/* Russia Tomorrow Island */}
          <GlassPanel
            style={{
              flex: 1,
              padding: "36px 24px",
              textAlign: "center",
              borderColor: "rgba(245, 184, 65, 0.55)",
              background: "rgba(32, 24, 14, 0.72)",
            }}
          >
            <div style={{ fontSize: 22, fontWeight: 700, color: "#F5B841", letterSpacing: "0.02em" }}>
              러시아 · 빅 다이오미드
            </div>
            <div style={{ fontSize: 42, fontWeight: 800, color: "#FFFFFF", marginTop: 14 }}>
              내일의 섬
            </div>
            <div
              style={{
                marginTop: 28,
                padding: "20px 12px",
                borderRadius: 16,
                background: "rgba(245, 184, 65, 0.14)",
                border: "1.5px solid rgba(245, 184, 65, 0.4)",
              }}
            >
              <div style={{ fontSize: 24, fontWeight: 700, color: "#F5B841" }}>금요일</div>
              <div style={{ fontSize: 54, fontWeight: 800, color: "#FFFFFF", marginTop: 4 }}>09:00</div>
              <div style={{ fontSize: 18, fontWeight: 600, color: "#B8C7D9", marginTop: 6 }}>UTC +12</div>
            </div>
          </GlassPanel>

          {/* USA Yesterday Island */}
          <GlassPanel
            style={{
              flex: 1,
              padding: "36px 24px",
              textAlign: "center",
              borderColor: "rgba(66, 215, 255, 0.55)",
              background: "rgba(12, 28, 48, 0.78)",
            }}
          >
            <div style={{ fontSize: 22, fontWeight: 700, color: "#42D7FF", letterSpacing: "0.02em" }}>
              미국 · 리틀 다이오미드
            </div>
            <div style={{ fontSize: 42, fontWeight: 800, color: "#FFFFFF", marginTop: 14 }}>
              어제의 섬
            </div>
            <div
              style={{
                marginTop: 28,
                padding: "20px 12px",
                borderRadius: 16,
                background: "rgba(66, 215, 255, 0.14)",
                border: "1.5px solid rgba(66, 215, 255, 0.4)",
              }}
            >
              <div style={{ fontSize: 24, fontWeight: 700, color: "#42D7FF" }}>목요일</div>
              <div style={{ fontSize: 54, fontWeight: 800, color: "#FFFFFF", marginTop: 4 }}>12:00</div>
              <div style={{ fontSize: 18, fontWeight: 600, color: "#B8C7D9", marginTop: 6 }}>UTC -9</div>
            </div>
          </GlassPanel>
        </div>

        {/* Center 21h Difference Pill */}
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            top: 965,
            display: "flex",
            justifyContent: "center",
            opacity: diffPop,
            transform: `scale(${0.85 + 0.15 * diffPop})`,
          }}
        >
          <div
            style={{
              padding: "16px 38px",
              borderRadius: 999,
              background: "rgba(255, 107, 87, 0.2)",
              border: "2px solid #FF6B57",
              boxShadow: "0 10px 30px rgba(255, 107, 87, 0.25)",
              fontSize: 34,
              fontWeight: 800,
              color: "#FFFFFF",
            }}
          >
            거리 3.8km · 시차 <span style={{ color: "#FF8C7A" }}>21시간</span>
          </div>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionDiomedeIce") {
    const freezeProg = interpolate(elapsed, [0, 22], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    });
    const walkProg = interpolate(elapsed, [18, 56], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.inOut(Easing.cubic),
    });
    const walkerX = interpolate(walkProg, [0, 1], [670, 405]);

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #091B30 0%, #102B4A 58%, #071320 100%)",
          opacity: fade,
        }}
      >
        <div style={{ position: "absolute", left: 80, right: 80, top: 365, display: "flex", justifyContent: "center" }}>
          <GlassPanel style={{ padding: "18px 30px", width: "100%", textAlign: "center" }}>
            <div style={{ fontSize: 30, fontWeight: 800, color: THEME_V2.ink }}>
              {title ?? "겨울이면 열리는 얼음 다리"}
            </div>
            <div style={{ fontSize: 21, fontWeight: 500, color: "#C8D8E8", marginTop: 6 }}>
              {subtitle ?? "어제에서 내일로 걸어가는 길 (실제 통행은 금지)"}
            </div>
          </GlassPanel>
        </div>

        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          {/* Frozen sea base */}
          <rect x={0} y={880} width={1080} height={540} fill="rgba(22, 68, 114, 0.45)" />

          {/* Ice bridge forming across the 3.8km strait */}
          <rect
            x={360}
            y={862}
            width={360 * freezeProg}
            height={36}
            rx={10}
            fill="#C7F0FF"
            stroke="#63D8FF"
            strokeWidth={2.5}
          />
          {freezeProg > 0.6 && (
            <text
              x={540}
              y={945}
              textAnchor="middle"
              fill="#9FE8FF"
              fontSize={24}
              fontWeight={700}
              opacity={Math.min(1, (freezeProg - 0.6) * 2.5)}
            >
              겨울 해빙(얼음 다리) 연결
            </text>
          )}

          {/* Left Island: Tomorrow */}
          <path
            d="M 70,960 L 120,760 L 210,730 L 340,745 L 415,880 L 430,960 Z"
            fill="#3B2E26"
            stroke="#F5B841"
            strokeWidth={3.5}
          />
          <text x={245} y={695} textAnchor="middle" fill="#F5B841" fontSize={30} fontWeight={800}>
            내일 (러시아)
          </text>

          {/* Right Island: Yesterday */}
          <path
            d="M 650,960 L 675,880 L 735,775 L 855,765 L 950,830 L 995,960 Z"
            fill="#27394D"
            stroke="#42D7FF"
            strokeWidth={3.5}
          />
          <text x={820} y={725} textAnchor="middle" fill="#42D7FF" fontSize={30} fontWeight={800}>
            어제 (미국)
          </text>

          {/* Date line */}
          <line x1={540} y1={590} x2={540} y2={1060} stroke="#FF6B57" strokeWidth={4} strokeDasharray="12 10" opacity={0.8} />

          {/* Walking path & moving marker */}
          {freezeProg > 0.8 && (
            <g>
              <line
                x1={670}
                y1={842}
                x2={walkerX}
                y2={842}
                stroke="#FFFFFF"
                strokeWidth={4}
                strokeDasharray="8 8"
              />
              <circle cx={walkerX} cy={835} r={16} fill="#F5B841" stroke="#FFFFFF" strokeWidth={3} />
              <text x={walkerX} y={795} textAnchor="middle" fill="#FFFFFF" fontSize={22} fontWeight={800}>
                도보 횡단
              </text>
            </g>
          )}
        </svg>
      </div>
    );
  }

  if (kind === "crossSectionPheasantPhoto") {
    const zoomScale = interpolate(elapsed, [0, 150], [1.0, 1.07], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    const framePop = interpolate(elapsed, [0, 16], [0.94, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    });

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #071527 0%, #0C233F 58%, #071320 100%)",
          opacity: fade,
        }}
      >
        <div style={{ position: "absolute", left: 80, right: 80, top: 365, display: "flex", justifyContent: "center" }}>
          <GlassPanel style={{ padding: "16px 28px", width: "100%", textAlign: "center" }}>
            <div style={{ fontSize: 30, fontWeight: 800, color: THEME_V2.ink }}>
              {title ?? "비다소아 강 한가운데, 실제 모습"}
            </div>
            <div style={{ fontSize: 21, fontWeight: 500, color: "#C8D8E8", marginTop: 6 }}>
              {subtitle ?? "길이 200m · 폭 40m의 작은 무인도 (항공 실사)"}
            </div>
          </GlassPanel>
        </div>

        {/* Collage Photo Frame */}
        <div
          style={{
            position: "absolute",
            left: 72,
            right: 72,
            top: 520,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            transform: `scale(${framePop})`,
          }}
        >
          <GlassPanel
            radius={28}
            padding="14px"
            style={{
              width: "100%",
              background: "rgba(255, 255, 255, 0.08)",
              borderColor: "rgba(255, 255, 255, 0.5)",
              boxShadow: "0 20px 50px rgba(0, 0, 0, 0.55)",
            }}
          >
            <div style={{ width: "100%", height: 520, borderRadius: 18, overflow: "hidden", position: "relative" }}>
              <img
                src={staticFile("photos/ep-004/pheasant_aerial.jpg")}
                style={{
                  width: "100%",
                  height: "100%",
                  objectFit: "cover",
                  transform: `scale(${zoomScale})`,
                }}
              />
              {/* Left Spain / Right France badges */}
              <div
                style={{
                  position: "absolute",
                  left: 18,
                  top: 18,
                  padding: "8px 16px",
                  borderRadius: 12,
                  background: "rgba(10, 22, 36, 0.84)",
                  border: "1.5px solid #F5B841",
                  display: "flex",
                  alignItems: "center",
                  gap: 10,
                }}
              >
                <img src={staticFile("flags/es.svg")} style={{ width: 28, height: 21, borderRadius: 3 }} />
                <span style={{ fontSize: 20, fontWeight: 800, color: "#F5B841" }}>스페인 (이룬)</span>
              </div>
              <div
                style={{
                  position: "absolute",
                  right: 18,
                  top: 18,
                  padding: "8px 16px",
                  borderRadius: 12,
                  background: "rgba(10, 22, 36, 0.84)",
                  border: "1.5px solid #42D7FF",
                  display: "flex",
                  alignItems: "center",
                  gap: 10,
                }}
              >
                <span style={{ fontSize: 20, fontWeight: 800, color: "#42D7FF" }}>프랑스 (앙다이)</span>
                <img src={staticFile("flags/fr.svg")} style={{ width: 28, height: 21, borderRadius: 3 }} />
              </div>
            </div>
            <div style={{ marginTop: 14, textAlign: "center", fontSize: 24, fontWeight: 700, color: "#FFFFFF" }}>
              강 한가운데 꿩의 섬 · 길이 200m × 폭 40m
            </div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionPheasantCalendar") {
    const phase = Math.floor(elapsed / 65) % 2; // 0 = Spain, 1 = France
    const cardPop = interpolate(elapsed, [0, 16], [0.94, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    });

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #071527 0%, #0D223D 55%, #071320 100%)",
          opacity: fade,
        }}
      >
        <div style={{ position: "absolute", left: 80, right: 80, top: 365, display: "flex", justifyContent: "center" }}>
          <GlassPanel style={{ padding: "16px 28px", width: "100%", textAlign: "center" }}>
            <div style={{ fontSize: 30, fontWeight: 800, color: THEME_V2.ink }}>
              {title ?? "6개월마다 주인이 바뀌는 달력"}
            </div>
            <div style={{ fontSize: 21, fontWeight: 500, color: "#C8D8E8", marginTop: 6 }}>
              {subtitle ?? "세계 유일의 교대 공동 통치 구역"}
            </div>
          </GlassPanel>
        </div>

        <div
          style={{
            position: "absolute",
            left: 64,
            right: 64,
            top: 560,
            display: "flex",
            gap: 28,
            justifyContent: "center",
            transform: `scale(${cardPop})`,
          }}
        >
          {/* Spain 6 months */}
          <GlassPanel
            style={{
              flex: 1,
              padding: "32px 22px",
              textAlign: "center",
              borderColor: phase === 0 ? "#F5B841" : "rgba(245, 184, 65, 0.35)",
              background: phase === 0 ? "rgba(46, 32, 12, 0.85)" : "rgba(18, 24, 34, 0.65)",
              transform: phase === 0 ? "scale(1.03)" : "scale(0.98)",
            }}
          >
            <img src={staticFile("flags/es.svg")} style={{ width: 96, height: 72, borderRadius: 10, margin: "0 auto" }} />
            <div style={{ fontSize: 38, fontWeight: 800, color: "#F5B841", marginTop: 18 }}>스페인 통치</div>
            <div
              style={{
                marginTop: 22,
                padding: "18px 10px",
                borderRadius: 16,
                background: "rgba(245, 184, 65, 0.14)",
                border: "1.5px solid rgba(245, 184, 65, 0.45)",
              }}
            >
              <div style={{ fontSize: 30, fontWeight: 800, color: "#FFFFFF" }}>2월 1일 ~ 7월 31일</div>
              <div style={{ fontSize: 22, fontWeight: 600, color: "#DCE8F5", marginTop: 6 }}>상반기 6개월</div>
            </div>
          </GlassPanel>

          {/* France 6 months */}
          <GlassPanel
            style={{
              flex: 1,
              padding: "32px 22px",
              textAlign: "center",
              borderColor: phase === 1 ? "#42D7FF" : "rgba(66, 215, 255, 0.35)",
              background: phase === 1 ? "rgba(12, 34, 58, 0.88)" : "rgba(18, 24, 34, 0.65)",
              transform: phase === 1 ? "scale(1.03)" : "scale(0.98)",
            }}
          >
            <img src={staticFile("flags/fr.svg")} style={{ width: 96, height: 72, borderRadius: 10, margin: "0 auto" }} />
            <div style={{ fontSize: 38, fontWeight: 800, color: "#42D7FF", marginTop: 18 }}>프랑스 통치</div>
            <div
              style={{
                marginTop: 22,
                padding: "18px 10px",
                borderRadius: 16,
                background: "rgba(66, 215, 255, 0.14)",
                border: "1.5px solid rgba(66, 215, 255, 0.45)",
              }}
            >
              <div style={{ fontSize: 30, fontWeight: 800, color: "#FFFFFF" }}>8월 1일 ~ 1월 31일</div>
              <div style={{ fontSize: 22, fontWeight: 600, color: "#DCE8F5", marginTop: 6 }}>하반기 6개월</div>
            </div>
          </GlassPanel>
        </div>

        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            top: 980,
            display: "flex",
            justifyContent: "center",
          }}
        >
          <div
            style={{
              padding: "16px 38px",
              borderRadius: 999,
              background: "rgba(255, 255, 255, 0.1)",
              border: "2px solid rgba(255, 255, 255, 0.45)",
              fontSize: 30,
              fontWeight: 800,
              color: "#FFFFFF",
            }}
          >
            1년 365일 · <span style={{ color: "#FFD05A" }}>6개월씩 번갈아 주인 교체</span>
          </div>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionPheasantTreaty") {
    const meetProg = interpolate(elapsed, [8, 55], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    });

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #09182B 0%, #112945 58%, #071320 100%)",
          opacity: fade,
        }}
      >
        <div style={{ position: "absolute", left: 80, right: 80, top: 365, display: "flex", justifyContent: "center" }}>
          <GlassPanel style={{ padding: "16px 28px", width: "100%", textAlign: "center" }}>
            <div style={{ fontSize: 30, fontWeight: 800, color: THEME_V2.ink }}>
              {title ?? "1659년 피레네 조약의 탄생"}
            </div>
            <div style={{ fontSize: 21, fontWeight: 500, color: "#C8D8E8", marginTop: 6 }}>
              {subtitle ?? "전쟁을 끝낸 두 왕국이 선택한 평화의 중립 지대"}
            </div>
          </GlassPanel>
        </div>

        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          {/* River */}
          <rect x={0} y={840} width={1080} height={240} fill="rgba(22, 74, 122, 0.55)" />
          {/* Neutral Island in Center */}
          <ellipse cx={540} cy={960} rx={210} ry={76} fill="#36533B" stroke="#FFD05A" strokeWidth={4} />
          <text x={540} y={954} textAnchor="middle" fill="#FFFFFF" fontSize={32} fontWeight={800}>
            1659 피레네 조약
          </text>
          <text x={540} y={992} textAnchor="middle" fill="#FFD05A" fontSize={23} fontWeight={700}>
            영원한 공동 통치 합의
          </text>

          {/* Left: Spain advancing to meet */}
          <g transform={`translate(${interpolate(meetProg, [0, 1], [-120, 0])}, 0)`} opacity={meetProg}>
            <rect x={95} y={660} width={280} height={110} rx={20} fill="rgba(46, 32, 12, 0.88)" stroke="#F5B841" strokeWidth={3} />
            <text x={235} y={708} textAnchor="middle" fill="#F5B841" fontSize={30} fontWeight={800}>
              스페인 왕국
            </text>
            <text x={235} y={746} textAnchor="middle" fill="#DCE8F5" fontSize={22} fontWeight={600}>
              펠리페 4세
            </text>
            <line x1={375} y1={725} x2={465} y2={880} stroke="#F5B841" strokeWidth={4} strokeDasharray="8 6" />
          </g>

          {/* Right: France advancing to meet */}
          <g transform={`translate(${interpolate(meetProg, [0, 1], [120, 0])}, 0)`} opacity={meetProg}>
            <rect x={705} y={660} width={280} height={110} rx={20} fill="rgba(12, 34, 58, 0.88)" stroke="#42D7FF" strokeWidth={3} />
            <text x={845} y={708} textAnchor="middle" fill="#42D7FF" fontSize={30} fontWeight={800}>
              프랑스 왕국
            </text>
            <text x={845} y={746} textAnchor="middle" fill="#DCE8F5" fontSize={22} fontWeight={600}>
              루이 14세
            </text>
            <line x1={705} y1={725} x2={615} y2={880} stroke="#42D7FF" strokeWidth={4} strokeDasharray="8 6" />
          </g>
        </svg>
      </div>
    );
  }

  if (kind === "crossSectionPheasantCloseup") {
    const panX = interpolate(elapsed, [0, 220], [0, -24], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #071527 0%, #0C233F 58%, #071320 100%)",
          opacity: fade,
        }}
      >
        <div style={{ position: "absolute", left: 80, right: 80, top: 365, display: "flex", justifyContent: "center" }}>
          <GlassPanel style={{ padding: "16px 28px", width: "100%", textAlign: "center" }}>
            <div style={{ fontSize: 30, fontWeight: 800, color: THEME_V2.ink }}>
              {title ?? "360년 넘게 이어진 해군 교대식"}
            </div>
            <div style={{ fontSize: 21, fontWeight: 500, color: "#C8D8E8", marginTop: 6 }}>
              {subtitle ?? "강 건너에서 바라본 실제 꿩의 섬 (일반인 출입 금지)"}
            </div>
          </GlassPanel>
        </div>

        <div
          style={{
            position: "absolute",
            left: 72,
            right: 72,
            top: 520,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
          }}
        >
          <GlassPanel
            radius={28}
            padding="14px"
            style={{
              width: "100%",
              background: "rgba(255, 255, 255, 0.08)",
              borderColor: "rgba(255, 255, 255, 0.5)",
              boxShadow: "0 20px 50px rgba(0, 0, 0, 0.55)",
            }}
          >
            <div style={{ width: "100%", height: 500, borderRadius: 18, overflow: "hidden", position: "relative" }}>
              <img
                src={staticFile("photos/ep-004/pheasant_river.jpg")}
                style={{
                  width: "106%",
                  height: "100%",
                  objectFit: "cover",
                  transform: `translateX(${panX}px)`,
                }}
              />
              <div
                style={{
                  position: "absolute",
                  left: 18,
                  bottom: 18,
                  padding: "10px 18px",
                  borderRadius: 12,
                  background: "rgba(8, 20, 34, 0.86)",
                  border: "1.5px solid #FFD05A",
                  fontSize: 22,
                  fontWeight: 800,
                  color: "#FFD05A",
                }}
              >
                매년 2월·8월 양국 해군 깃발 교대식
              </div>
            </div>
            <div style={{ marginTop: 14, textAlign: "center", fontSize: 24, fontWeight: 700, color: "#FFFFFF" }}>
              평화가 남긴 세상에서 가장 작은 공동 통치 섬
            </div>
          </GlassPanel>
        </div>
      </div>
    );
  }


  if (kind === "crossSectionNemoIsland") {
    const zoom = interpolate(elapsed, [0, 180], [1.0, 1.09], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    const cardPop = interpolate(elapsed, [0, 18], [0.94, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    });

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #06182C 0%, #0B2742 55%, #071320 100%)",
          opacity: fade,
        }}
      >
        <div style={{ position: "absolute", left: 80, right: 80, top: 365, display: "flex", justifyContent: "center" }}>
          <GlassPanel style={{ padding: "18px 30px", width: "100%", textAlign: "center" }}>
            <div style={{ fontSize: 32, fontWeight: 800, color: THEME_V2.ink }}>
              {title ?? "가장 가까운 육지도 2,688km"}
            </div>
            <div style={{ fontSize: 22, fontWeight: 500, color: "#42D7FF", marginTop: 6 }}>
              {subtitle ?? "남태평양 무인도 · 듀시 섬 (핏케언 제도)"}
            </div>
          </GlassPanel>
        </div>

        <div
          style={{
            position: "absolute",
            left: 80,
            right: 80,
            top: 530,
            transform: `scale(${cardPop})`,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
          }}
        >
          <GlassPanel
            radius={28}
            padding="14px"
            style={{
              width: "100%",
              background: "rgba(255, 255, 255, 0.08)",
              borderColor: "rgba(66, 215, 255, 0.55)",
              boxShadow: "0 20px 50px rgba(0, 0, 0, 0.55)",
            }}
          >
            <div style={{ width: "100%", height: 500, borderRadius: 18, overflow: "hidden", position: "relative" }}>
              <img
                src={staticFile("photos/ep-005/ducie_island.jpg")}
                style={{
                  width: "100%",
                  height: "100%",
                  objectFit: "cover",
                  transform: `scale(${zoom})`,
                }}
              />
              <div
                style={{
                  position: "absolute",
                  left: 18,
                  top: 18,
                  padding: "8px 16px",
                  borderRadius: 12,
                  background: "rgba(8, 20, 34, 0.85)",
                  border: "1.5px solid #42D7FF",
                  fontSize: 20,
                  fontWeight: 700,
                  color: "#42D7FF",
                }}
              >
                NASA 우주정거장 촬영 · 듀시 섬
              </div>
              <div
                style={{
                  position: "absolute",
                  right: 18,
                  bottom: 18,
                  padding: "10px 18px",
                  borderRadius: 12,
                  background: "rgba(8, 20, 34, 0.88)",
                  border: "1.5px solid #FFD05A",
                  fontSize: 22,
                  fontWeight: 800,
                  color: "#FFD05A",
                }}
              >
                인구 0명 · 배로 약 6일 거리
              </div>
            </div>
            <div style={{ marginTop: 14, textAlign: "center", fontSize: 23, fontWeight: 700, color: "#DCE8F5" }}>
              서울 ↔ 방콕보다 먼 거리에도 사람은 한 명도 살지 않는 무인도
            </div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionNemoISS") {
    const panX = interpolate(elapsed, [0, 180], [-14, 14], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    const badgePop = interpolate(elapsed, [10, 28], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.back(1.3)),
    });

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #040D1A 0%, #091D34 55%, #071320 100%)",
          opacity: fade,
        }}
      >
        <div style={{ position: "absolute", left: 80, right: 80, top: 365, display: "flex", justifyContent: "center" }}>
          <GlassPanel style={{ padding: "18px 30px", width: "100%", textAlign: "center" }}>
            <div style={{ fontSize: 32, fontWeight: 800, color: THEME_V2.ink }}>
              {title ?? "우주정거장 400km vs 육지 2,688km"}
            </div>
            <div style={{ fontSize: 22, fontWeight: 500, color: "#FFD05A", marginTop: 6 }}>
              {subtitle ?? "지나갈 땐 지구인보다 우주인이 약 6.7배 더 가깝다"}
            </div>
          </GlassPanel>
        </div>

        <div
          style={{
            position: "absolute",
            left: 80,
            right: 80,
            top: 530,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
          }}
        >
          <GlassPanel
            radius={28}
            padding="14px"
            style={{
              width: "100%",
              background: "rgba(255, 255, 255, 0.08)",
              borderColor: "rgba(255, 208, 90, 0.55)",
              boxShadow: "0 20px 50px rgba(0, 0, 0, 0.55)",
            }}
          >
            <div style={{ width: "100%", height: 470, borderRadius: 18, overflow: "hidden", position: "relative" }}>
              <img
                src={staticFile("photos/ep-005/iss_orbit.jpg")}
                style={{
                  width: "108%",
                  height: "100%",
                  objectFit: "cover",
                  transform: `translateX(${panX}px)`,
                }}
              />
              <div
                style={{
                  position: "absolute",
                  left: 18,
                  top: 18,
                  padding: "8px 16px",
                  borderRadius: 12,
                  background: "rgba(8, 20, 34, 0.85)",
                  border: "1.5px solid #FFD05A",
                  fontSize: 20,
                  fontWeight: 700,
                  color: "#FFD05A",
                }}
              >
                NASA 국제우주정거장 (ISS) 실제 사진
              </div>
            </div>
            <div
              style={{
                marginTop: 16,
                display: "flex",
                justifyContent: "center",
                gap: 18,
                opacity: badgePop,
                transform: `scale(${0.92 + 0.08 * badgePop})`,
              }}
            >
              <div
                style={{
                  flex: 1,
                  padding: "12px 16px",
                  borderRadius: 14,
                  background: "rgba(255, 208, 90, 0.16)",
                  border: "1.5px solid #FFD05A",
                  textAlign: "center",
                }}
              >
                <div style={{ fontSize: 19, fontWeight: 700, color: "#FFD05A" }}>우주정거장 고도</div>
                <div style={{ fontSize: 32, fontWeight: 800, color: "#FFFFFF" }}>400 km</div>
              </div>
              <div
                style={{
                  flex: 1,
                  padding: "12px 16px",
                  borderRadius: 14,
                  background: "rgba(66, 215, 255, 0.14)",
                  border: "1.5px solid #42D7FF",
                  textAlign: "center",
                }}
              >
                <div style={{ fontSize: 19, fontWeight: 700, color: "#42D7FF" }}>가장 가까운 육지</div>
                <div style={{ fontSize: 32, fontWeight: 800, color: "#FFFFFF" }}>2,688 km</div>
              </div>
            </div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionNemoCemetery") {
    const descent = interpolate(elapsed, [10, 120], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.inOut(Easing.cubic),
    });
    const craftX = interpolate(descent, [0, 1], [230, 620]);
    const craftY = interpolate(descent, [0, 0.65, 1], [590, 810, 1020]);
    const splashProg = interpolate(elapsed, [100, 145], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #050C18 0%, #0B213D 58%, #073353 68%, #041729 100%)",
          opacity: fade,
        }}
      >
        <div style={{ position: "absolute", left: 80, right: 80, top: 365, display: "flex", justifyContent: "center" }}>
          <GlassPanel style={{ padding: "18px 30px", width: "100%", textAlign: "center" }}>
            <div style={{ fontSize: 32, fontWeight: 800, color: THEME_V2.ink }}>
              {title ?? "인류가 만든 바다 위 '우주선 묘지'"}
            </div>
            <div style={{ fontSize: 22, fontWeight: 500, color: "#FF9F43", marginTop: 6 }}>
              {subtitle ?? "민간인 피해 없는 남태평양 무인 해역으로 유도 추락"}
            </div>
          </GlassPanel>
        </div>

        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          {/* Upper atmosphere curve */}
          <path d="M 0,680 Q 540,610 1080,680" fill="none" stroke="#42D7FF" strokeOpacity={0.35} strokeWidth={3} strokeDasharray="10 8" />
          <text x={540} y={625} textAnchor="middle" fill="#89B4D4" fontSize={22} fontWeight={700}>
            지구 대기권 재진입 구역
          </text>

          {/* Reentry trajectory */}
          <path
            d="M 230,590 Q 450,700 620,1020"
            fill="none"
            stroke="#FF7B54"
            strokeWidth={5}
            strokeDasharray="14 10"
            strokeOpacity={0.85}
          />

          {/* Ocean surface */}
          <rect x={0} y={1020} width={1080} height={240} fill="#083B5E" fillOpacity={0.75} />
          <line x1={0} y1={1020} x2={1080} y2={1020} stroke="#42D7FF" strokeWidth={4} />
          <text x={240} y={1068} textAnchor="middle" fill="#A4DEFF" fontSize={23} fontWeight={700}>
            남태평양 해수면
          </text>
          <text x={540} y={1185} textAnchor="middle" fill="#7FB8DA" fontSize={24} fontWeight={700}>
            해저 수심 약 4,000 m · 포인트 니모 해역
          </text>

          {/* Spacecraft glow + icon */}
          <g transform={`translate(${craftX}, ${craftY})`}>
            <circle r={34} fill="#FF7B54" fillOpacity={0.28} />
            <circle r={16} fill="#FFD05A" stroke="#FF5E3A" strokeWidth={4} />
            <rect x={-34} y={-8} width={16} height={16} rx={3} fill="#42D7FF" />
            <rect x={18} y={-8} width={16} height={16} rx={3} fill="#42D7FF" />
          </g>

          {/* Splashdown rings */}
          {splashProg > 0 && (
            <g transform="translate(620, 1020)" opacity={1 - splashProg * 0.65}>
              <ellipse cx={0} cy={0} rx={30 + splashProg * 110} ry={10 + splashProg * 22} fill="none" stroke="#FFD05A" strokeWidth={4} />
              <ellipse cx={0} cy={0} rx={15 + splashProg * 65} ry={5 + splashProg * 12} fill="none" stroke="#42D7FF" strokeWidth={3} />
            </g>
          )}
        </svg>
      </div>
    );
  }

  if (kind === "crossSectionNemoHistory") {
    const rows = [
      { year: "1971~현재", title: "약 300개 우주선·위성 잔해 수장", sub: "러시아·미국·유럽·일본 등 퇴역 위성 폐기 구역", color: "#42D7FF" },
      { year: "2001년 3월", title: "러시아 '미르(Mir)' 우주정거장 추락", sub: "무게 약 127톤 · 대기권 재진입 후 포인트 니모 낙하", color: "#F5B841" },
      { year: "미래 예정", title: "국제우주정거장(ISS) 퇴역 후 수장", sub: "임무 종료 시 안전하게 포인트 니모로 유도 폐기 예정", color: "#FF8C7A" },
    ];

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #071527 0%, #0D223D 55%, #071320 100%)",
          opacity: fade,
        }}
      >
        <div style={{ position: "absolute", left: 80, right: 80, top: 365, display: "flex", justifyContent: "center" }}>
          <GlassPanel style={{ padding: "18px 30px", width: "100%", textAlign: "center" }}>
            <div style={{ fontSize: 32, fontWeight: 800, color: THEME_V2.ink }}>
              {title ?? "바다 아래 잠든 인류의 우주사"}
            </div>
            <div style={{ fontSize: 22, fontWeight: 500, color: "#C8D8E8", marginTop: 6 }}>
              {subtitle ?? "Wikipedia · Space.com · NASA 기록"}
            </div>
          </GlassPanel>
        </div>

        <div
          style={{
            position: "absolute",
            left: 80,
            right: 80,
            top: 545,
            display: "flex",
            flexDirection: "column",
            gap: 24,
          }}
        >
          {rows.map((r, idx) => {
            const p = interpolate(elapsed, [idx * 18, idx * 18 + 20], [0, 1], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
              easing: Easing.out(Easing.cubic),
            });
            return (
              <GlassPanel
                key={r.year}
                style={{
                  padding: "24px 28px",
                  opacity: p,
                  transform: `translateY(${(1 - p) * 18}px)`,
                  borderColor: r.color,
                  background: "rgba(10, 26, 46, 0.82)",
                }}
              >
                <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
                  <div
                    style={{
                      padding: "8px 16px",
                      borderRadius: 12,
                      background: "rgba(255, 255, 255, 0.08)",
                      border: `1.5px solid ${r.color}`,
                      fontSize: 22,
                      fontWeight: 800,
                      color: r.color,
                      whiteSpace: "nowrap",
                    }}
                  >
                    {r.year}
                  </div>
                  <div style={{ fontSize: 28, fontWeight: 800, color: "#FFFFFF" }}>
                    {r.title}
                  </div>
                </div>
                <div style={{ fontSize: 21, fontWeight: 500, color: "#C8D8E8", marginTop: 10 }}>
                  {r.sub}
                </div>
              </GlassPanel>
            );
          })}
        </div>
      </div>
    );
  }


  if (kind === "crossSectionBirTawilSat") {
    const zoom = interpolate(elapsed, [0, 158], [1.0, 1.12], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    const scanY = interpolate(elapsed % 90, [0, 90], [0, 740], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    const stampScale = interpolate(elapsed, [18, 34], [1.6, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.back(1.4)),
    });
    const stampOp = interpolate(elapsed, [18, 28], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #061420 0%, #0A2238 50%, #05111C 100%)",
          opacity: fade,
        }}
      >
        <div
          style={{
            position: "absolute",
            left: 56,
            right: 56,
            top: 250,
            textAlign: "center",
            fontSize: 44,
            fontWeight: 800,
            color: "#FFFFFF",
            letterSpacing: "-0.02em",
          }}
        >
          실제 위성 사진 · <span style={{ color: THEME_V2.titleAccent }}>비르 타윌</span>
        </div>

        <div
          style={{
            position: "absolute",
            left: 60,
            right: 60,
            top: 340,
            height: 760,
            borderRadius: 32,
            overflow: "hidden",
            border: "2.5px solid rgba(255, 176, 32, 0.6)",
            boxShadow: "0 28px 70px rgba(0, 0, 0, 0.65)",
            background: "#0B1926",
          }}
        >
          <img
            src={staticFile("photos/ep-007/birtawil_sat.jpg")}
            style={{
              width: "100%",
              height: "100%",
              objectFit: "cover",
              transform: `scale(${zoom})`,
            }}
          />
          <div
            style={{
              position: "absolute",
              left: 0,
              right: 0,
              top: scanY,
              height: 4,
              background: "linear-gradient(90deg, transparent, #FFB020, transparent)",
              boxShadow: "0 0 18px #FFB020",
              opacity: 0.85,
            }}
          />
          <div
            style={{
              position: "absolute",
              left: "50%",
              bottom: 36,
              transform: `translateX(-50%) scale(${stampScale})`,
              opacity: stampOp,
              padding: "14px 34px",
              borderRadius: 999,
              background: "rgba(6, 20, 34, 0.86)",
              border: `2.5px solid ${THEME_V2.titleAccent}`,
              fontSize: 34,
              fontWeight: 800,
              color: "#FFFFFF",
              whiteSpace: "nowrap",
              boxShadow: "0 10px 28px rgba(0,0,0,0.5)",
            }}
          >
            주인 없는 땅 · <span style={{ color: THEME_V2.titleAccent }}>0개국</span> 소속
          </div>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionBirTawilBorderAnim") {
    const phase = interpolate(elapsed, [40, 120], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.inOut(Easing.cubic),
    });
    const pulse = 0.5 + 0.5 * Math.sin(elapsed * 0.14);

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #061420 0%, #0B253B 50%, #05111C 100%)",
          opacity: fade,
        }}
      >
        <div
          style={{
            position: "absolute",
            left: 56,
            right: 56,
            top: 245,
            textAlign: "center",
            fontSize: 44,
            fontWeight: 800,
            color: "#FFFFFF",
          }}
        >
          엇갈린 <span style={{ color: THEME_V2.titleAccent }}>두 개의 국경선</span>
        </div>

        <div
          style={{
            position: "absolute",
            left: 80,
            right: 80,
            top: 340,
            display: "flex",
            justifyContent: "space-between",
            gap: 24,
          }}
        >
          <div
            style={{
              flex: 1,
              padding: "18px 20px",
              borderRadius: 22,
              background: phase < 0.5 ? "rgba(56, 211, 255, 0.2)" : "rgba(12, 32, 52, 0.7)",
              border: `2.5px solid ${phase < 0.5 ? "#38D3FF" : "rgba(120,170,210,0.3)"}`,
              textAlign: "center",
            }}
          >
            <div style={{ fontSize: 40, fontWeight: 800, color: "#38D3FF" }}>1899</div>
            <div style={{ fontSize: 24, fontWeight: 700, color: "#FFFFFF", marginTop: 4 }}>북위 22° 일직선</div>
          </div>
          <div
            style={{
              flex: 1,
              padding: "18px 20px",
              borderRadius: 22,
              background: phase >= 0.5 ? "rgba(255, 176, 32, 0.22)" : "rgba(12, 32, 52, 0.7)",
              border: `2.5px solid ${phase >= 0.5 ? "#FFB020" : "rgba(120,170,210,0.3)"}`,
              textAlign: "center",
            }}
          >
            <div style={{ fontSize: 40, fontWeight: 800, color: "#FFB020" }}>1902</div>
            <div style={{ fontSize: 24, fontWeight: 700, color: "#FFFFFF", marginTop: 4 }}>구불구불 행정선</div>
          </div>
        </div>

        <div
          style={{
            position: "absolute",
            left: 60,
            right: 60,
            top: 500,
            height: 620,
            borderRadius: 32,
            background: "rgba(7, 22, 36, 0.92)",
            border: "2px solid rgba(110, 200, 255, 0.32)",
            overflow: "hidden",
            boxShadow: "0 24px 60px rgba(0,0,0,0.5)",
          }}
        >
          <svg width="960" height="620" viewBox="0 0 960 620">
            <text x="480" y="95" textAnchor="middle" fill="#89B4D4" fontSize="34" fontWeight="800" fontFamily="Pretendard">이집트</text>
            <text x="480" y="560" textAnchor="middle" fill="#89B4D4" fontSize="34" fontWeight="800" fontFamily="Pretendard">수단</text>
            <text x="875" y="320" textAnchor="middle" fill="#38D3FF" fontSize="26" fontWeight="700" fontFamily="Pretendard">홍해</text>

            <polygon
              points="490,310 660,150 820,310"
              fill={`rgba(56, 211, 255, ${0.22 + 0.16 * pulse})`}
              stroke="#38D3FF"
              strokeWidth="4"
            />
            <text x="655" y="265" textAnchor="middle" fill="#FFFFFF" fontSize="30" fontWeight="800" fontFamily="Pretendard">할라입</text>

            <polygon
              points="190,310 490,310 455,445 255,435"
              fill={`rgba(255, 176, 32, ${0.24 + 0.18 * pulse})`}
              stroke="#FFB020"
              strokeWidth="4"
            />
            <text x="345" y="385" textAnchor="middle" fill="#FFB020" fontSize="30" fontWeight="800" fontFamily="Pretendard">비르 타윌</text>

            <line
              x1="60"
              y1="310"
              x2="820"
              y2="310"
              stroke="#38D3FF"
              strokeWidth={phase < 0.5 ? 9 : 4}
              strokeDasharray="16 10"
              opacity={phase < 0.5 ? 1 : 0.45}
            />

            <polyline
              points="60,310 190,310 255,435 455,445 490,310 660,150 820,310"
              fill="none"
              stroke="#FFB020"
              strokeWidth={phase >= 0.5 ? 9 : 4}
              strokeLinejoin="round"
              opacity={phase >= 0.5 ? 1 : 0.35}
            />
          </svg>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionBirTawilDualPhoto") {
    const topZoom = interpolate(elapsed, [0, 223], [1.0, 1.09], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const botZoom = interpolate(elapsed, [0, 223], [1.05, 1.14], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #061420 0%, #0A2238 50%, #05111C 100%)",
          opacity: fade,
        }}
      >
        <div
          style={{
            position: "absolute",
            left: 56,
            right: 56,
            top: 230,
            textAlign: "center",
            fontSize: 44,
            fontWeight: 800,
            color: "#FFFFFF",
          }}
        >
          두 땅의 <span style={{ color: THEME_V2.titleAccent }}>극명한 차이</span>
        </div>

        <div
          style={{
            position: "absolute",
            left: 64,
            right: 64,
            top: 315,
            height: 380,
            borderRadius: 28,
            overflow: "hidden",
            border: "2.5px solid rgba(255, 176, 32, 0.55)",
            boxShadow: "0 20px 50px rgba(0,0,0,0.5)",
          }}
        >
          <img
            src={staticFile("photos/ep-007/nubian_desert.jpg")}
            style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${topZoom})` }}
          />
          <div
            style={{
              position: "absolute",
              inset: 0,
              background: "linear-gradient(180deg, rgba(6,20,34,0) 40%, rgba(6,20,34,0.88) 100%)",
              display: "flex",
              alignItems: "flex-end",
              justifyContent: "space-between",
              padding: "24px 30px",
            }}
          >
            <div style={{ fontSize: 34, fontWeight: 800, color: "#FFFFFF" }}>비르 타윌</div>
            <div style={{ fontSize: 30, fontWeight: 800, color: "#FFB020" }}>모래 사막 · 2,060 km²</div>
          </div>
        </div>

        <div
          style={{
            position: "absolute",
            left: 64,
            right: 64,
            top: 725,
            height: 380,
            borderRadius: 28,
            overflow: "hidden",
            border: "2.5px solid rgba(56, 211, 255, 0.65)",
            boxShadow: "0 20px 50px rgba(0,0,0,0.5)",
          }}
        >
          <img
            src={staticFile("photos/ep-007/halaib_coast.jpg")}
            style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${botZoom})` }}
          />
          <div
            style={{
              position: "absolute",
              inset: 0,
              background: "linear-gradient(180deg, rgba(6,20,34,0) 40%, rgba(6,20,34,0.88) 100%)",
              display: "flex",
              alignItems: "flex-end",
              justifyContent: "space-between",
              padding: "24px 30px",
            }}
          >
            <div style={{ fontSize: 34, fontWeight: 800, color: "#FFFFFF" }}>할라입 삼각지</div>
            <div style={{ fontSize: 30, fontWeight: 800, color: "#38D3FF" }}>10배 크기 · 홍해</div>
          </div>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionBirTawilTugAnim") {
    const pushOffset = Math.sin(elapsed * 0.16) * 18;
    const nopeScale = interpolate(elapsed, [16, 34], [1.7, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.back(1.5)),
    });

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #061420 0%, #0C2942 50%, #05111C 100%)",
          opacity: fade,
        }}
      >
        <div
          style={{
            position: "absolute",
            left: 56,
            right: 56,
            top: 250,
            textAlign: "center",
            fontSize: 44,
            fontWeight: 800,
            color: "#FFFFFF",
          }}
        >
          이집트·수단의 <span style={{ color: THEME_V2.titleAccent }}>눈치 싸움</span>
        </div>

        <div
          style={{
            position: "absolute",
            left: 80,
            right: 80,
            top: 370,
            padding: "32px 28px",
            borderRadius: 28,
            background: "rgba(56, 211, 255, 0.14)",
            border: "2.5px solid #38D3FF",
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
          }}
        >
          <div style={{ fontSize: 36, fontWeight: 800, color: "#FFFFFF" }}>이집트 <img src={staticFile("flags/eg.svg")} style={{ width: 44, height: 30, borderRadius: 4, verticalAlign: "middle", marginLeft: 8 }} /></div>
          <div style={{ fontSize: 36, fontWeight: 800, color: "#38D3FF" }}>→ 할라입 ←</div>
          <div style={{ fontSize: 36, fontWeight: 800, color: "#FFFFFF" }}><img src={staticFile("flags/sd.svg")} style={{ width: 44, height: 30, borderRadius: 4, verticalAlign: "middle", marginRight: 8 }} /> 수단</div>
        </div>

        <div
          style={{
            position: "absolute",
            left: 80,
            right: 80,
            top: 610,
            padding: "46px 28px",
            borderRadius: 28,
            background: "rgba(255, 176, 32, 0.12)",
            border: "2.5px solid #FFB020",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 26,
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 36 }}>
            <div style={{ fontSize: 38, fontWeight: 800, color: "#FFFFFF", transform: `translateX(${-pushOffset}px)` }}><img src={staticFile("flags/eg.svg")} style={{ width: 44, height: 30, borderRadius: 4, verticalAlign: "middle", marginRight: 8 }} /> ←</div>
            <div style={{ fontSize: 46, fontWeight: 800, color: "#FFB020" }}>비르 타윌</div>
            <div style={{ fontSize: 38, fontWeight: 800, color: "#FFFFFF", transform: `translateX(${pushOffset}px)` }}>→ <img src={staticFile("flags/sd.svg")} style={{ width: 44, height: 30, borderRadius: 4, verticalAlign: "middle", marginLeft: 8 }} /></div>
          </div>
          <div
            style={{
              transform: `scale(${nopeScale})`,
              padding: "12px 36px",
              borderRadius: 16,
              background: "rgba(255, 86, 86, 0.25)",
              border: "3px solid #FF6B6B",
              fontSize: 38,
              fontWeight: 800,
              color: "#FFD2D2",
            }}
          >
            서로 "내 땅 아님!"
          </div>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionBirTawilFlagAnim") {
    const flagDrop = interpolate(elapsed, [10, 32], [-180, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.bounce),
    });
    const stampScale = interpolate(elapsed, [65, 82], [2.0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.back(1.5)),
    });
    const stampOp = interpolate(elapsed, [65, 75], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #061420 0%, #0A2238 50%, #05111C 100%)",
          opacity: fade,
        }}
      >
        <div
          style={{
            position: "absolute",
            left: 56,
            right: 56,
            top: 245,
            textAlign: "center",
            fontSize: 44,
            fontWeight: 800,
            color: "#FFFFFF",
          }}
        >
          2014년 · <span style={{ color: THEME_V2.titleAccent }}>직접 깃발 꽂기?!</span>
        </div>

        <div
          style={{
            position: "absolute",
            left: 60,
            right: 60,
            top: 340,
            height: 750,
            borderRadius: 32,
            overflow: "hidden",
            border: "2.5px solid rgba(255, 176, 32, 0.55)",
            boxShadow: "0 28px 70px rgba(0, 0, 0, 0.65)",
          }}
        >
          <img
            src={staticFile("photos/ep-007/nubian_desert.jpg")}
            style={{ width: "100%", height: "100%", objectFit: "cover", filter: "brightness(0.82)" }}
          />
          <svg
            width="960"
            height="750"
            viewBox="0 0 960 750"
            style={{ position: "absolute", inset: 0 }}
          >
            <g transform={`translate(480, ${440 + flagDrop})`}>
              <rect x="-6" y="-210" width="12" height="240" rx="6" fill="#E5E9F0" />
              <path d="M 6 -205 L 185 -165 L 6 -115 Z" fill="#FFB020" stroke="#FFFFFF" strokeWidth="4" />
              <ellipse cx="0" cy="34" rx="42" ry="11" fill="rgba(0,0,0,0.45)" />
            </g>
          </svg>

          <div
            style={{
              position: "absolute",
              left: 40,
              right: 40,
              bottom: 40,
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              padding: "20px 28px",
              borderRadius: 22,
              background: "rgba(6, 20, 34, 0.85)",
              border: "2px solid rgba(255, 176, 32, 0.5)",
            }}
          >
            <div style={{ fontSize: 32, fontWeight: 800, color: "#FFFFFF" }}>'북수단 왕국' 선포</div>
            <div
              style={{
                transform: `scale(${stampScale}) rotate(-6deg)`,
                opacity: stampOp,
                padding: "8px 22px",
                borderRadius: 12,
                background: "rgba(255, 86, 86, 0.25)",
                border: "3px solid #FF6B6B",
                fontSize: 30,
                fontWeight: 800,
                color: "#FFD2D2",
              }}
            >
              인정 X
            </div>
          </div>
        </div>
      </div>
    );
  }


  if (kind === "crossSectionBaarleDoorPhoto") {
    const zoom = interpolate(elapsed, [0, 110], [1.02, 1.09], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const lineH = interpolate(elapsed, [8, 36], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img
          src={staticFile("photos/ep-008/baarle_cafe.jpg")}
          style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }}
        />
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: "linear-gradient(180deg, rgba(4,13,22,0.72) 0%, rgba(4,13,22,0.12) 28%, rgba(4,13,22,0.12) 66%, rgba(4,13,22,0.88) 100%)",
          }}
        />
        <div
          style={{
            position: "absolute",
            left: "50%",
            top: 0,
            width: 5,
            height: `${lineH}%`,
            background: "linear-gradient(180deg, rgba(255,176,32,0.2) 0%, #FFB020 50%, rgba(255,176,32,0.2) 100%)",
            boxShadow: "0 0 24px rgba(255,176,32,0.85)",
            transform: "translateX(-50%)",
          }}
        />
        <div style={{ position: "absolute", left: 48, right: 48, top: 320, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div style={{ display: "flex", alignItems: "center", gap: 12, padding: "12px 22px", borderRadius: 999, background: "rgba(6, 16, 28, 0.72)", backdropFilter: "blur(12px)", border: "1px solid rgba(255,255,255,0.2)" }}>
            <img src={staticFile("flags/be.svg")} style={{ width: 38, height: 26, borderRadius: 4 }} />
            <span style={{ fontSize: 30, fontWeight: 800, color: "#FFFFFF" }}>벨기에</span>
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 12, padding: "12px 22px", borderRadius: 999, background: "rgba(6, 16, 28, 0.72)", backdropFilter: "blur(12px)", border: "1px solid rgba(56,211,255,0.35)" }}>
            <span style={{ fontSize: 30, fontWeight: 800, color: "#FFFFFF" }}>네덜란드</span>
            <img src={staticFile("flags/nl.svg")} style={{ width: 38, height: 26, borderRadius: 4 }} />
          </div>
        </div>
        <div style={{ position: "absolute", left: "50%", bottom: 615, transform: "translateX(-50%)", padding: "12px 28px", borderRadius: 999, background: "rgba(6, 16, 28, 0.78)", backdropFilter: "blur(12px)", border: "1px solid rgba(255,176,32,0.45)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          건물 한가운데를 지나는 <span style={{ color: THEME_V2.titleAccent }}>국경선</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionBaarlePuzzleAnim") {
    const enclaves = [
      { d: "M 170 520 C 230 470, 340 490, 360 560 C 375 620, 290 675, 210 645 C 145 620, 125 560, 170 520 Z", c: "be", delay: 4, cx: 255, cy: 575 },
      { d: "M 420 460 C 495 430, 580 465, 575 535 C 570 595, 470 615, 425 570 C 390 535, 380 480, 420 460 Z", c: "nl", delay: 9, cx: 485, cy: 525 },
      { d: "M 640 500 C 745 465, 865 510, 870 615 C 875 705, 760 760, 665 710 C 590 670, 575 530, 640 500 Z", c: "be", delay: 14, cx: 735, cy: 615 },
      { d: "M 185 740 C 265 700, 365 735, 375 815 C 380 885, 295 925, 215 890 C 145 860, 130 775, 185 740 Z", c: "be", delay: 19, cx: 265, cy: 815 },
      { d: "M 435 675 C 510 645, 575 685, 565 755 C 555 810, 475 830, 430 785 C 400 755, 400 695, 435 675 Z", c: "be", delay: 24, cx: 490, cy: 740 },
      { d: "M 685 785 C 760 760, 845 795, 850 865 C 855 935, 765 965, 695 925 C 640 895, 635 805, 685 785 Z", c: "nl", delay: 29, cx: 750, cy: 865 },
      { d: "M 285 955 C 395 915, 535 950, 555 1035 C 570 1110, 465 1175, 345 1145 C 250 1120, 215 985, 285 955 Z", c: "be", delay: 34, cx: 405, cy: 1045 },
      { d: "M 605 1000 C 690 975, 775 1015, 770 1090 C 765 1150, 675 1175, 610 1130 C 565 1095, 560 1020, 605 1000 Z", c: "be", delay: 39, cx: 675, cy: 1075 },
    ];
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 42%, #0E2A47 0%, #061321 68%, #030912 100%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          <defs>
            <linearGradient id="beGrad" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#FFB020" stopOpacity="0.45" />
              <stop offset="100%" stopColor="#FF7A00" stopOpacity="0.18" />
            </linearGradient>
            <linearGradient id="nlGrad" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#38D3FF" stopOpacity="0.42" />
              <stop offset="100%" stopColor="#0284C7" stopOpacity="0.16" />
            </linearGradient>
            <filter id="softGlow" x="-20%" y="-20%" width="140%" height="140%">
              <feGaussianBlur stdDeviation="8" result="blur" />
              <feComposite in="SourceGraphic" in2="blur" operator="over" />
            </filter>
          </defs>
          {/* Subtle cartographic grid lines */}
          {[420, 640, 860, 1080, 1300].map((y) => (
            <line key={`hy-${y}`} x1={0} y1={y} x2={1080} y2={y} stroke="rgba(160, 210, 255, 0.06)" strokeWidth={1.5} />
          ))}
          {[220, 440, 660, 880].map((x) => (
            <line key={`vx-${x}`} x1={x} y1={280} x2={x} y2={1380} stroke="rgba(160, 210, 255, 0.06)" strokeWidth={1.5} />
          ))}
          {/* Organic enclave contours */}
          {enclaves.map((p, idx) => {
            const prog = interpolate(elapsed, [p.delay, p.delay + 18], [0, 1], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
              easing: Easing.out(Easing.cubic),
            });
            const isBe = p.c === "be";
            const sc = 0.86 + 0.14 * prog;
            return (
              <g key={idx} opacity={prog} transform={`translate(${p.cx}, ${p.cy}) scale(${sc}) translate(${-p.cx}, ${-p.cy})`}>
                <path
                  d={p.d}
                  fill={isBe ? "url(#beGrad)" : "url(#nlGrad)"}
                  stroke={isBe ? "#FFB020" : "#38D3FF"}
                  strokeWidth={3.5}
                  filter="url(#softGlow)"
                />
                <circle cx={p.cx} cy={p.cy} r={5} fill={isBe ? "#FFE4A0" : "#BCEFFF"} />
              </g>
            );
          })}
        </svg>
        <div style={{ position: "absolute", left: 64, right: 64, top: 320, textAlign: "center" }}>
          <div style={{ fontSize: 48, fontWeight: 800, color: "#FFFFFF", letterSpacing: "-0.02em" }}>
            <span style={{ color: THEME_V2.titleAccent }}>30개 조각</span>으로 얽힌 국경
          </div>
        </div>
        <div style={{ position: "absolute", left: 88, right: 88, bottom: 615, display: "flex", justifyContent: "center", gap: 28, padding: "18px 28px", borderRadius: 999, background: "rgba(6, 18, 32, 0.78)", backdropFilter: "blur(14px)", border: "1px solid rgba(255,255,255,0.16)" }}>
          <div style={{ display: "flex", alignItems: "center", gap: 12, fontSize: 30, fontWeight: 800, color: "#FFB020" }}>
            <img src={staticFile("flags/be.svg")} style={{ width: 40, height: 28, borderRadius: 4 }} /> 벨기에 22곳
          </div>
          <div style={{ width: 2, height: 32, background: "rgba(255,255,255,0.18)" }} />
          <div style={{ display: "flex", alignItems: "center", gap: 12, fontSize: 30, fontWeight: 800, color: "#38D3FF" }}>
            <img src={staticFile("flags/nl.svg")} style={{ width: 40, height: 28, borderRadius: 4 }} /> 네덜란드 8곳
          </div>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionBaarleFrontDoorAnim") {
    const doorX = interpolate(elapsed, [24, 72], [355, 650], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
    const isBe = doorX > 502;
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 48%, #0C253F 0%, #05111E 75%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          <defs>
            <linearGradient id="nlZone" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#38D3FF" stopOpacity="0.16" />
              <stop offset="100%" stopColor="#38D3FF" stopOpacity="0.02" />
            </linearGradient>
            <linearGradient id="beZone" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#FFB020" stopOpacity="0.02" />
              <stop offset="100%" stopColor="#FFB020" stopOpacity="0.16" />
            </linearGradient>
            <linearGradient id="houseRoof" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stopColor="#2A4D70" />
              <stop offset="100%" stopColor="#162D44" />
            </linearGradient>
          </defs>
          {/* Left NL / Right BE ambient floor */}
          <rect x={0} y={0} width={540} height={1920} fill="url(#nlZone)" />
          <rect x={540} y={0} width={540} height={1920} fill="url(#beZone)" />
          {/* Glowing vertical border line */}
          <line x1={540} y1={280} x2={540} y2={1360} stroke="#FFB020" strokeWidth={4} strokeDasharray="14 12" strokeOpacity={0.75} />
          {/* Sleek modern house silhouette */}
          <path d="M 220 710 L 540 530 L 860 710 Z" fill="url(#houseRoof)" stroke="rgba(255,255,255,0.65)" strokeWidth={3.5} strokeLinejoin="round" />
          <rect x={255} y={710} width={570} height={360} rx={16} fill="rgba(12, 32, 54, 0.88)" stroke="rgba(255,255,255,0.5)" strokeWidth={3} />
          {/* Soft interior window glow */}
          <rect x={310} y={770} width={110} height={90} rx={12} fill="rgba(255, 224, 150, 0.16)" stroke="rgba(255,255,255,0.28)" strokeWidth={2} />
          <rect x={660} y={770} width={110} height={90} rx={12} fill="rgba(255, 224, 150, 0.16)" stroke="rgba(255,255,255,0.28)" strokeWidth={2} />
          {/* Sliding Front Door */}
          <rect x={doorX} y={910} width={86} height={160} rx={12} fill={isBe ? "#FFB020" : "#38D3FF"} stroke="#FFFFFF" strokeWidth={3.5} />
          <circle cx={doorX + 66} cy={990} r={7} fill="#061420" />
          {/* Ground line */}
          <line x1={120} y1={1070} x2={960} y2={1070} stroke="rgba(255,255,255,0.35)" strokeWidth={3} strokeLinecap="round" />
          <text x={320} y={1140} textAnchor="middle" fill="#38D3FF" fontSize={30} fontWeight={800} fontFamily="Pretendard">네덜란드</text>
          <text x={760} y={1140} textAnchor="middle" fill="#FFB020" fontSize={30} fontWeight={800} fontFamily="Pretendard">벨기에</text>
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 315, textAlign: "center", fontSize: 46, fontWeight: 800, color: "#FFFFFF" }}>
          현관문 위치로 정해지는 <span style={{ color: THEME_V2.titleAccent }}>국적</span>
        </div>
        <div style={{ position: "absolute", left: "50%", top: 415, transform: "translateX(-50%)", display: "flex", alignItems: "center", gap: 14, padding: "12px 28px", borderRadius: 999, background: "rgba(6, 18, 32, 0.86)", backdropFilter: "blur(12px)", border: `2px solid ${isBe ? "#FFB020" : "#38D3FF"}` }}>
          <img src={staticFile(isBe ? "flags/be.svg" : "flags/nl.svg")} style={{ width: 44, height: 30, borderRadius: 4 }} />
          <span style={{ fontSize: 30, fontWeight: 800, color: isBe ? "#FFB020" : "#38D3FF" }}>
            {isBe ? "벨기에 소속" : "네덜란드 소속"}
          </span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionBaarleCovidPhoto") {
    const zoom = interpolate(elapsed, [0, 145], [1.02, 1.09], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const lineH = interpolate(elapsed, [14, 44], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-008/baarle_covid_store.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: "linear-gradient(180deg, rgba(4,13,22,0.72) 0%, rgba(4,13,22,0.12) 28%, rgba(4,13,22,0.15) 66%, rgba(4,13,22,0.88) 100%)",
          }}
        />
        <div
          style={{
            position: "absolute",
            left: "50%",
            top: 0,
            width: 5,
            height: `${lineH}%`,
            background: "linear-gradient(180deg, rgba(255,176,32,0.2) 0%, #FFB020 50%, rgba(255,176,32,0.2) 100%)",
            boxShadow: "0 0 24px rgba(255,176,32,0.9)",
            transform: "translateX(-50%)",
          }}
        />
        <div style={{ position: "absolute", left: 48, right: 48, top: 325, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div style={{ display: "flex", alignItems: "center", gap: 10, padding: "12px 22px", borderRadius: 999, background: "rgba(16, 120, 62, 0.85)", backdropFilter: "blur(10px)", fontSize: 28, fontWeight: 800, color: "#FFFFFF" }}>
            <img src={staticFile("flags/nl.svg")} style={{ width: 34, height: 24, borderRadius: 4 }} /> 영업 가능
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 10, padding: "12px 22px", borderRadius: 999, background: "rgba(185, 28, 28, 0.85)", backdropFilter: "blur(10px)", fontSize: 28, fontWeight: 800, color: "#FFFFFF" }}>
            <img src={staticFile("flags/be.svg")} style={{ width: 34, height: 24, borderRadius: 4 }} /> 영업 중단
          </div>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionBaarleTwoNumbers") {
    const zoom = interpolate(elapsed, [0, 145], [1.02, 1.09], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const op = interpolate(elapsed, [18, 36], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    const lineH = interpolate(elapsed, [10, 38], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-008/baarle_frontdoor.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "55% 50%", transform: `scale(${zoom})` }} />
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.08) 32%, rgba(4,13,22,0.12) 64%, rgba(4,13,22,0.9) 100%)",
          }}
        />
        <div
          style={{
            position: "absolute",
            left: "56%",
            top: 0,
            width: 4,
            height: `${lineH}%`,
            background: "linear-gradient(180deg, rgba(255,176,32,0.15) 0%, rgba(255,176,32,0.85) 55%, rgba(255,176,32,0.2) 100%)",
            boxShadow: "0 0 18px rgba(255,176,32,0.75)",
            transform: "translateX(-50%)",
          }}
        />
        <div style={{ position: "absolute", left: 48, right: 48, bottom: 615, display: "flex", justifyContent: "center", gap: 18, opacity: op }}>
          <div style={{ display: "flex", alignItems: "center", gap: 10, padding: "14px 24px", borderRadius: 999, background: "rgba(6, 18, 32, 0.84)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255,176,32,0.65)", fontSize: 30, fontWeight: 800, color: "#FFB020" }}>
            <img src={staticFile("flags/be.svg")} style={{ width: 34, height: 24, borderRadius: 4 }} /> 벨기에 2번지
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 10, padding: "14px 24px", borderRadius: 999, background: "rgba(6, 18, 32, 0.84)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56,211,255,0.65)", fontSize: 30, fontWeight: 800, color: "#38D3FF" }}>
            <img src={staticFile("flags/nl.svg")} style={{ width: 34, height: 24, borderRadius: 4 }} /> 네덜란드 19번지
          </div>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionRichatISS") {
    const zoom = interpolate(elapsed, [0, 125], [1.02, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const ringOp = interpolate(elapsed, [12, 34], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-009/richat_iss1.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.05) 30%, rgba(4,13,22,0.08) 65%, rgba(4,13,22,0.88) 100%)",
          }}
        />
        <svg style={{ position: "absolute", inset: 0, opacity: ringOp }} width={1080} height={1920} viewBox="0 0 1080 1920">
          <circle cx={540} cy={920} r={240} fill="none" stroke="rgba(56,211,255,0.75)" strokeWidth={3} strokeDasharray="14 12" />
          <line x1={300} y1={920} x2={780} y2={920} stroke="#FFB020" strokeWidth={3.5} />
          <circle cx={300} cy={920} r={7} fill="#FFB020" />
          <circle cx={780} cy={920} r={7} fill="#FFB020" />
        </svg>
        <div style={{ position: "absolute", left: "50%", top: 325, transform: "translateX(-50%)", padding: "10px 24px", borderRadius: 999, background: "rgba(6, 18, 32, 0.72)", backdropFilter: "blur(10px)", border: "1px solid rgba(56,211,255,0.45)", fontSize: 26, fontWeight: 700, color: "#BCEFFF" }}>
          NASA 국제우주정거장(ISS) 촬영
        </div>
        <div style={{ position: "absolute", left: "50%", bottom: 615, transform: "translateX(-50%)", padding: "12px 32px", borderRadius: 999, background: "rgba(6, 18, 32, 0.82)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255,176,32,0.6)", fontSize: 36, fontWeight: 800, color: "#FFB020", opacity: ringOp }}>
          지름 약 40 km
        </div>
      </div>
    );
  }

  if (kind === "crossSectionRichatSeoulCompare") {
    const zoom = interpolate(elapsed, [0, 120], [1.03, 1.11], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const barOp = interpolate(elapsed, [12, 30], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-009/richat_sat3.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 30%, rgba(4,13,22,0.12) 64%, rgba(4,13,22,0.9) 100%)",
          }}
        />
        <div style={{ position: "absolute", left: "50%", top: 325, transform: "translateX(-50%)", padding: "10px 24px", borderRadius: 999, background: "rgba(6, 18, 32, 0.72)", backdropFilter: "blur(10px)", border: "1px solid rgba(255,176,32,0.45)", fontSize: 26, fontWeight: 700, color: "#FFE4A0", whiteSpace: "nowrap" }}>
          사하라 사막 한가운데의 거대한 동심원
        </div>
        <div style={{ position: "absolute", left: 72, right: 72, bottom: 615, display: "flex", justifyContent: "center", alignItems: "center", gap: 18, padding: "14px 28px", borderRadius: 999, background: "rgba(6, 18, 32, 0.84)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56,211,255,0.55)", opacity: barOp }}>
          <span style={{ fontSize: 30, fontWeight: 800, color: "#FFB020" }}>리샤트 구조 40 km</span>
          <span style={{ fontSize: 28, fontWeight: 700, color: "rgba(255,255,255,0.65)" }}>≈</span>
          <span style={{ fontSize: 30, fontWeight: 800, color: "#38D3FF" }}>서울 가로 폭</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionRichatMeteorDebunk") {
    const meteorProg = interpolate(elapsed, [0, 30], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    const stampOp = interpolate(elapsed, [28, 46], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    const mx = 220 + meteorProg * 300;
    const my = 440 + meteorProg * 450;
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 35%, #122942 0%, #06121F 72%, #030912 100%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          <defs>
            <linearGradient id="desertStrata" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stopColor="#C48B4B" stopOpacity="0.45" />
              <stop offset="100%" stopColor="#4A2E16" stopOpacity="0.8" />
            </linearGradient>
            <linearGradient id="meteorTrail" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#FFB020" stopOpacity="0" />
              <stop offset="100%" stopColor="#FF7B54" stopOpacity="0.9" />
            </linearGradient>
          </defs>
          {/* Smooth desert horizon */}
          <path d="M 0 1060 C 280 990, 780 990, 1080 1060 L 1080 1480 L 0 1480 Z" fill="url(#desertStrata)" />
          <path d="M 0 1060 C 280 990, 780 990, 1080 1060" fill="none" stroke="rgba(255,200,130,0.45)" strokeWidth={3} />
          {/* Meteor arc */}
          <line x1={220} y1={440} x2={mx} y2={my} stroke="url(#meteorTrail)" strokeWidth={8} strokeLinecap="round" opacity={1 - stampOp * 0.65} />
          <circle cx={mx} cy={my} r={24} fill="#FF9254" opacity={1 - stampOp * 0.7} />
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 320, textAlign: "center", fontSize: 48, fontWeight: 800, color: "#FFFFFF" }}>
          거대한 <span style={{ color: THEME_V2.titleAccent }}>운석 충돌</span> 흔적?
        </div>
        <div style={{ position: "absolute", left: "50%", top: "49%", transform: "translate(-50%, -50%)", opacity: stampOp, padding: "20px 44px", borderRadius: 24, background: "rgba(18, 12, 16, 0.86)", backdropFilter: "blur(14px)", border: "2px solid rgba(255, 107, 107, 0.75)", textAlign: "center" }}>
          <div style={{ fontSize: 22, fontWeight: 700, color: "#FCA5A5", letterSpacing: "0.14em" }}>NO IMPACT EVIDENCE</div>
          <div style={{ fontSize: 44, fontWeight: 800, color: "#FFFFFF", marginTop: 6 }}>운석 흔적 없음</div>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionRichatDomeAnim") {
    const uplift = interpolate(elapsed, [8, 52], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    const erode = interpolate(elapsed, [56, 112], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    const domePeak = 900 - uplift * 240 + erode * 135;
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 45%, #112B45 0%, #05111E 75%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          <defs>
            <linearGradient id="magmaGrad" x1="0%" y1="100%" x2="0%" y2="0%">
              <stop offset="0%" stopColor="#D9480F" stopOpacity="0.9" />
              <stop offset="100%" stopColor="#FF922B" stopOpacity="0.7" />
            </linearGradient>
            <linearGradient id="strataUpper" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stopColor="#D49B63" stopOpacity="0.82" />
              <stop offset="100%" stopColor="#7C4D25" stopOpacity="0.88" />
            </linearGradient>
          </defs>
          {/* Multi-layer organic sedimentary dome */}
          <path d={`M 0 920 C 270 920, 340 ${domePeak - 70}, 540 ${domePeak - 70} C 740 ${domePeak - 70}, 810 920, 1080 920 L 1080 1320 L 0 1320 Z`} fill="url(#strataUpper)" />
          <path d={`M 0 1010 C 270 1010, 350 ${domePeak + 20}, 540 ${domePeak + 20} C 730 ${domePeak + 20}, 810 1010, 1080 1010 L 1080 1320 L 0 1320 Z`} fill="rgba(96, 58, 28, 0.85)" />
          {/* Magma uplift core */}
          <path d={`M 260 1320 C 360 ${1220 - uplift * 190}, 720 ${1220 - uplift * 190}, 820 1320 Z`} fill="url(#magmaGrad)" />
          {/* Erosion shear plane */}
          {erode > 0.1 && (
            <g opacity={erode}>
              <line x1={120} y1={845} x2={960} y2={845} stroke="#38D3FF" strokeWidth={3.5} strokeDasharray="12 10" />
              <text x={540} y={818} textAnchor="middle" fill="#8CE4FF" fontSize={26} fontWeight={700} fontFamily="Pretendard">바람·비 침식 → 동심원 지층 노출</text>
            </g>
          )}
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 320, textAlign: "center", fontSize: 46, fontWeight: 800, color: "#FFFFFF" }}>
          <span style={{ color: THEME_V2.titleAccent }}>마그마 융기</span> + 1억 년 풍화
        </div>
        <div style={{ position: "absolute", left: 72, right: 72, bottom: 615, display: "flex", gap: 16 }}>
          <div style={{ flex: 1, padding: "16px", borderRadius: 20, background: "rgba(18, 24, 34, 0.82)", backdropFilter: "blur(10px)", border: "1px solid rgba(255,146,43,0.45)", textAlign: "center", fontSize: 28, fontWeight: 800, color: "#FFC078" }}>1. 지층 돔 융기</div>
          <div style={{ flex: 1, padding: "16px", borderRadius: 20, background: "rgba(18, 24, 34, 0.82)", backdropFilter: "blur(10px)", border: "1px solid rgba(56,211,255,0.45)", textAlign: "center", fontSize: 28, fontWeight: 800, color: "#99E9FF" }}>2. 침식으로 깎여 동심원</div>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionRichatGround") {
    const zoom = interpolate(elapsed, [0, 140], [1.02, 1.09], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-009/richat_desert.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.08) 30%, rgba(4,13,22,0.12) 64%, rgba(4,13,22,0.88) 100%)",
          }}
        />
        <div style={{ position: "absolute", left: "50%", bottom: 615, transform: "translateX(-50%)", padding: "12px 28px", borderRadius: 999, background: "rgba(6, 18, 32, 0.8)", backdropFilter: "blur(12px)", border: "1px solid rgba(255,176,32,0.5)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          모리타니 <span style={{ color: THEME_V2.titleAccent }}>아드라르 고원</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionRichatLandmark") {
    const zoom = interpolate(elapsed, [0, 130], [1.02, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const t = interpolate(elapsed, [0, 125], [0.06, 0.94], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    // Quadratic Bezier: P0=(80,520), P1=(540,400), P2=(1000,520)
    const satX = (1 - t) * (1 - t) * 80 + 2 * (1 - t) * t * 540 + t * t * 1000;
    const satY = (1 - t) * (1 - t) * 520 + 2 * (1 - t) * t * 400 + t * t * 520;
    const dxdt = 2 * (1 - t) * (540 - 80) + 2 * t * (1000 - 540);
    const dydt = 2 * (1 - t) * (400 - 520) + 2 * t * (520 - 400);
    const angle = (Math.atan2(dydt, dxdt) * 180) / Math.PI;
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-009/richat_iss2.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.08) 30%, rgba(4,13,22,0.12) 64%, rgba(4,13,22,0.88) 100%)",
          }}
        />
        <svg style={{ position: "absolute", inset: 0 }} width={1080} height={1920} viewBox="0 0 1080 1920">
          <defs>
            <linearGradient id="satSolarGrad" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#1D4ED8" />
              <stop offset="50%" stopColor="#38BDF8" />
              <stop offset="100%" stopColor="#0F172A" />
            </linearGradient>
            <linearGradient id="satBodyGrad" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stopColor="#F8FAFC" />
              <stop offset="50%" stopColor="#CBD5E1" />
              <stop offset="100%" stopColor="#64748B" />
            </linearGradient>
            <filter id="satGlow" x="-40%" y="-40%" width="180%" height="180%">
              <feGaussianBlur stdDeviation="6" result="blur" />
              <feComposite in="SourceGraphic" in2="blur" operator="over" />
            </filter>
          </defs>
          <path d="M 80 520 Q 540 400 1000 520" fill="none" stroke="rgba(188,239,255,0.45)" strokeWidth={2.5} strokeDasharray="10 10" />
          {/* Realistic Satellite / ISS Vector Icon */}
          <g transform={`translate(${satX}, ${satY}) rotate(${angle}) scale(1.25)`} filter="url(#satGlow)">
            {/* Left & Right Solar Array Wings */}
            <rect x={-52} y={-24} width={32} height={18} rx={2} fill="url(#satSolarGrad)" stroke="#BAE6FD" strokeWidth={1.5} />
            <rect x={-52} y={6} width={32} height={18} rx={2} fill="url(#satSolarGrad)" stroke="#BAE6FD" strokeWidth={1.5} />
            <line x1={-36} y1={-24} x2={-36} y2={-6} stroke="rgba(255,255,255,0.45)" strokeWidth={1} />
            <line x1={-36} y1={6} x2={-36} y2={24} stroke="rgba(255,255,255,0.45)" strokeWidth={1} />
            <rect x={20} y={-24} width={32} height={18} rx={2} fill="url(#satSolarGrad)" stroke="#BAE6FD" strokeWidth={1.5} />
            <rect x={20} y={6} width={32} height={18} rx={2} fill="url(#satSolarGrad)" stroke="#BAE6FD" strokeWidth={1.5} />
            <line x1={36} y1={-24} x2={36} y2={-6} stroke="rgba(255,255,255,0.45)" strokeWidth={1} />
            <line x1={36} y1={6} x2={36} y2={24} stroke="rgba(255,255,255,0.45)" strokeWidth={1} />
            {/* Main Truss */}
            <rect x={-22} y={-3} width={44} height={6} rx={2} fill="#E2E8F0" />
            {/* Central Pressurized Module & Gold Foil */}
            <rect x={-12} y={-11} width={24} height={22} rx={5} fill="url(#satBodyGrad)" stroke="#FFFFFF" strokeWidth={1.5} />
            <rect x={-6} y={-7} width={12} height={14} rx={2} fill="#F59E0B" opacity={0.85} />
            {/* Earth-facing Dish Antenna */}
            <path d="M -7 12 Q 0 21 7 12 Z" fill="#E2E8F0" stroke="#94A3B8" strokeWidth={1} />
            <line x1={0} y1={16} x2={0} y2={22} stroke="#38D3FF" strokeWidth={2} />
            <circle cx={0} cy={22} r={2.5} fill="#38D3FF" />
          </g>
        </svg>
        <div style={{ position: "absolute", left: "50%", bottom: 615, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.82)", backdropFilter: "blur(12px)", border: "1px solid rgba(56,211,255,0.5)", fontSize: 32, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          우주비행사 <span style={{ color: THEME_V2.titleAccent }}>궤도 나침반</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionSocotraAlien") {
    const zoom = interpolate(elapsed, [0, 128], [1.02, 1.09], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-010/socotra_dragon.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 30%, rgba(4,13,22,0.12) 64%, rgba(4,13,22,0.88) 100%)",
          }}
        />
        <div style={{ position: "absolute", left: "50%", bottom: 615, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.8)", backdropFilter: "blur(12px)", border: "1px solid rgba(56,211,255,0.45)", fontSize: 32, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          소코트라 <span style={{ color: THEME_V2.titleAccent }}>용혈수</span> · 실제 풍경
        </div>
      </div>
    );
  }

  if (kind === "crossSectionSocotraBlood") {
    const zoom = interpolate(elapsed, [0, 129], [1.02, 1.11], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#140406", opacity: fade }}>
        <img src={staticFile("photos/ep-010/socotra_bleeding.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: "linear-gradient(180deg, rgba(16,4,6,0.72) 0%, rgba(16,4,6,0.08) 28%, rgba(16,4,6,0.14) 64%, rgba(16,4,6,0.9) 100%)",
          }}
        />
        <div style={{ position: "absolute", left: "50%", bottom: 615, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(24, 6, 8, 0.82)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 107, 107, 0.65)", fontSize: 32, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          붉은 수액 · <span style={{ color: "#FF6B6B" }}>용의 피</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionSocotraDriftAnim") {
    const splitX = interpolate(elapsed, [14, 82], [0, 210], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 46%, #0D2D4A 0%, #05121F 75%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          <defs>
            <linearGradient id="mainlandGrad" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#2E6B9E" stopOpacity="0.65" />
              <stop offset="100%" stopColor="#143757" stopOpacity="0.85" />
            </linearGradient>
            <linearGradient id="islandGrad" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#FFB020" stopOpacity="0.65" />
              <stop offset="100%" stopColor="#D97706" stopOpacity="0.35" />
            </linearGradient>
          </defs>
          {/* Organic Arabian Peninsula silhouette */}
          <path d="M 0 540 C 180 560, 320 620, 380 720 C 420 790, 370 920, 310 1020 C 240 1120, 120 1180, 0 1200 Z" fill="url(#mainlandGrad)" stroke="#38D3FF" strokeWidth={3.5} />
          <text x={180} y={860} textAnchor="middle" fill="#E0F2FE" fontSize={34} fontWeight={800} fontFamily="Pretendard">대륙 본토</text>
          {/* Drifting Socotra Island contour */}
          <g transform={`translate(${splitX}, 24)`}>
            <path d="M 410 830 C 455 795, 555 800, 605 835 C 640 860, 625 910, 565 925 C 495 940, 415 915, 395 875 C 385 855, 395 840, 410 830 Z" fill="url(#islandGrad)" stroke="#FFB020" strokeWidth={4} />
            <text x={510} y={878} textAnchor="middle" fill="#FFFFFF" fontSize={26} fontWeight={800} fontFamily="Pretendard">소코트라</text>
          </g>
          {/* Separation arc */}
          {splitX > 30 && (
            <line x1={380} y1={880} x2={400 + splitX} y2={880} stroke="#38D3FF" strokeWidth={3.5} strokeDasharray="10 10" />
          )}
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 320, textAlign: "center", fontSize: 46, fontWeight: 800, color: "#FFFFFF" }}>
          수천만 년 <span style={{ color: THEME_V2.titleAccent }}>대륙 고립</span>
        </div>
        <div style={{ position: "absolute", left: "50%", bottom: 615, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.82)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255,176,32,0.55)", fontSize: 32, fontWeight: 800, color: "#FFB020", whiteSpace: "nowrap" }}>
          예멘 본토서 약 350 km
        </div>
      </div>
    );
  }

  if (kind === "crossSectionSocotraEndemic") {
    const zoom = interpolate(elapsed, [0, 180], [1.02, 1.09], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const pct = Math.round(interpolate(elapsed, [16, 65], [0, 37], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }));
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-010/socotra_bottle.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.08) 30%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)",
          }}
        />
        <div style={{ position: "absolute", left: 64, right: 64, bottom: 615, display: "flex", justifyContent: "space-between", alignItems: "center", padding: "16px 28px", borderRadius: 24, background: "rgba(6, 18, 32, 0.8)", backdropFilter: "blur(12px)", border: "1px solid rgba(255,176,32,0.45)" }}>
          <div>
            <div style={{ fontSize: 24, fontWeight: 600, color: "#CBE4F8" }}>소코트라 고유 식물</div>
            <div style={{ fontSize: 34, fontWeight: 800, color: "#FFFFFF", marginTop: 2 }}>825종 중 307종</div>
          </div>
          <div style={{ fontSize: 46, fontWeight: 800, color: "#FFB020" }}>{pct}%</div>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionSocotraUnesco") {
    const zoom = interpolate(elapsed, [0, 125], [1.02, 1.09], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const op = interpolate(elapsed, [16, 36], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-010/socotra_dragon.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.08) 30%, rgba(4,13,22,0.12) 64%, rgba(4,13,22,0.88) 100%)",
          }}
        />
        <div style={{ position: "absolute", left: "50%", bottom: 615, transform: "translateX(-50%)", opacity: op, padding: "14px 32px", borderRadius: 999, background: "rgba(6, 18, 32, 0.84)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56,211,255,0.65)", fontSize: 32, fontWeight: 800, color: "#38D3FF", whiteSpace: "nowrap" }}>
          UNESCO 세계자연유산 (2008)
        </div>
      </div>
    );
  }


  if (kind === "crossSectionCatatumboStorm") {
    const zoom = interpolate(elapsed, [0, 182], [1.02, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const count = Math.round(interpolate(elapsed, [15, 70], [0, 28], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }));
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#060814", opacity: fade }}>
        <img src={staticFile("photos/ep-011/catatumbo_storm.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(6,8,20,0.72) 0%, rgba(6,8,20,0.06) 28%, rgba(6,8,20,0.14) 64%, rgba(6,8,20,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: 64, right: 64, bottom: 615, display: "flex", justifyContent: "space-between", alignItems: "center", padding: "16px 28px", borderRadius: 24, background: "rgba(8, 12, 26, 0.82)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.55)" }}>
          <div>
            <div style={{ fontSize: 24, fontWeight: 600, color: "#D6E6FF" }}>카타툼보 번개 빈도</div>
            <div style={{ fontSize: 34, fontWeight: 800, color: "#FFFFFF", marginTop: 2 }}>연간 최대 <span style={{ color: THEME_V2.titleAccent }}>300일</span> 밤</div>
          </div>
          <div style={{ fontSize: 42, fontWeight: 800, color: THEME_V2.titleAccent }}>분당 {count}회</div>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionCatatumboThermalAnim") {
    const flowP = interpolate(elapsed, [10, 95], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    const boltOp = interpolate(elapsed, [65, 85, 110, 130, 155], [0.2, 1, 0.35, 1, 0.8], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 55% 42%, #132A4A 0%, #050D1A 78%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          <defs>
            <linearGradient id="andesGrad" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#3B6E8C" stopOpacity="0.88" />
              <stop offset="100%" stopColor="#12273D" stopOpacity="0.95" />
            </linearGradient>
            <linearGradient id="lakeGrad" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#0A3D62" />
              <stop offset="100%" stopColor="#12618A" />
            </linearGradient>
            <radialGradient id="stormGlow" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stopColor="#FFD05A" stopOpacity="0.55" />
              <stop offset="100%" stopColor="#FFD05A" stopOpacity="0" />
            </radialGradient>
          </defs>
          {/* Lake Maracaibo water basin */}
          <path d="M 320 1120 C 520 1105, 760 1110, 1080 1125 L 1080 1240 L 320 1240 Z" fill="url(#lakeGrad)" />
          {/* Organic Andes mountain silhouette */}
          <path d="M 0 640 C 110 645, 200 720, 290 860 C 370 990, 440 1085, 540 1120 L 0 1120 Z" fill="url(#andesGrad)" stroke="#5AC8FA" strokeWidth={3} />
          <text x={155} y={960} textAnchor="middle" fill="#D8F0FF" fontSize={32} fontWeight={800} fontFamily="Pretendard">안데스 산맥</text>
          <text x={780} y={1185} textAnchor="middle" fill="#9EE5FF" fontSize={30} fontWeight={700} fontFamily="Pretendard">마라카이보 호수</text>

          {/* Cold air curved stream descending from Andes */}
          <path d="M 140 600 C 280 620, 400 700, 520 790" fill="none" stroke="#38D3FF" strokeWidth={8} strokeLinecap="round" strokeDasharray="360" strokeDashoffset={360 * (1 - flowP)} />
          <text x={240} y={570} textAnchor="middle" fill="#38D3FF" fontSize={28} fontWeight={800} fontFamily="Pretendard">차가운 하강 기류</text>

          {/* Warm humid & methane updraft curved arrows */}
          <path d="M 760 1090 C 760 980, 680 900, 610 825" fill="none" stroke="#FF8A3D" strokeWidth={8} strokeLinecap="round" strokeDasharray="340" strokeDashoffset={340 * (1 - flowP)} />
          <text x={820} y={995} textAnchor="middle" fill="#FFB020" fontSize={28} fontWeight={800} fontFamily="Pretendard">고온 습기·메탄 상승</text>

          {/* Cumulonimbus cloud & lightning collision */}
          <circle cx={580} cy={760} r={190} fill="url(#stormGlow)" opacity={boltOp} />
          <path d="M 410 780 C 370 780, 355 735, 395 710 C 400 650, 470 625, 525 650 C 565 605, 655 615, 680 675 C 745 680, 765 755, 715 785 Z" fill="#1E3554" stroke="#7AD7FF" strokeWidth={3.5} />
          <path d="M 555 785 L 520 875 L 568 875 L 535 985 L 620 855 L 570 855 Z" fill="#FFD05A" opacity={boltOp} />
          <path d="M 645 785 L 625 845 L 655 845 L 635 925" fill="none" stroke="#FFE680" strokeWidth={5} strokeLinecap="round" opacity={boltOp} />
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 320, textAlign: "center", fontSize: 44, fontWeight: 800, color: "#FFFFFF" }}>
          산맥과 호수가 만든 <span style={{ color: THEME_V2.titleAccent }}>초대형 뇌우</span>
        </div>
        <div style={{ position: "absolute", left: "50%", bottom: 615, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.84)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56,211,255,0.55)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          한·난 기류 충돌 → <span style={{ color: THEME_V2.titleAccent }}>연 120만 발</span> 번개
        </div>
      </div>
    );
  }

  if (kind === "crossSectionCatatumboSat") {
    const zoom = interpolate(elapsed, [0, 165], [1.02, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-011/maracaibo_sat.png")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.7) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 615, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.84)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.6)", fontSize: 32, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          반경 <span style={{ color: THEME_V2.titleAccent }}>400 km</span> 밖에서도 관측
        </div>
      </div>
    );
  }

  if (kind === "crossSectionCatatumboBeaconAnim") {
    const shipX = interpolate(elapsed, [0, 180], [160, 310], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    const flash = interpolate(elapsed, [30, 48, 70, 95, 125, 160], [0.25, 1, 0.4, 0.95, 0.35, 0.9], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, #050918 0%, #0D1C36 62%, #071426 100%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          <defs>
            <radialGradient id="beaconLight" cx="82%" cy="46%" r="55%">
              <stop offset="0%" stopColor="#FFD05A" stopOpacity="0.6" />
              <stop offset="60%" stopColor="#FF9F1C" stopOpacity="0.16" />
              <stop offset="100%" stopColor="#050918" stopOpacity="0" />
            </radialGradient>
          </defs>
          {/* Horizon lightning glow */}
          <rect x={0} y={400} width={1080} height={700} fill="url(#beaconLight)" opacity={flash} />
          {/* Distant horizon storm bolts */}
          <path d="M 850 610 L 820 710 L 860 710 L 830 830 L 910 685 L 870 685 Z" fill="#FFD05A" opacity={flash} />
          <path d="M 760 650 L 742 725 L 772 725 L 750 810" fill="none" stroke="#FFE680" strokeWidth={4} opacity={flash} />

          {/* Curved 400km visibility arc */}
          <path d="M 830 850 Q 560 720 340 880" fill="none" stroke="#FFD05A" strokeWidth={3.5} strokeDasharray="12 10" opacity={0.85} />
          <text x={585} y={760} textAnchor="middle" fill="#FFD05A" fontSize={30} fontWeight={800} fontFamily="Pretendard">번개 불빛 · 400km 가시거리</text>

          {/* Sea surface */}
          <path d="M 0 980 Q 270 955 540 980 T 1080 980 L 1080 1300 L 0 1300 Z" fill="#081C33" stroke="#2D6A9F" strokeWidth={3} />

          {/* Detailed SVG Galleon Ship Silhouette (Drake's Fleet 1595) */}
          <g transform={`translate(${shipX}, 835)`}>
            {/* Hull */}
            <path d="M -95 115 L 95 115 L 72 155 L -68 155 Z" fill="#1C2E45" stroke="#89C2E8" strokeWidth={3} />
            <path d="M -95 115 L -115 92 L -60 115 Z" fill="#233954" />
            {/* Masts & Sails */}
            <line x1="-25" y1="115" x2="-25" y2="10" stroke="#A6D5F5" strokeWidth={4} />
            <line x1="32" y1="115" x2="32" y2="25" stroke="#A6D5F5" strokeWidth={4} />
            <path d="M -25 20 Q 12 45 -25 90 L -65 82 Q -45 50 -62 24 Z" fill="#E6F2FF" opacity={0.92} />
            <path d="M 32 34 Q 65 55 32 95 L -2 88 Q 14 60 0 38 Z" fill="#CBE3FA" opacity={0.88} />
            {/* Warm stern lantern */}
            <circle cx="-82" cy="108" r={7} fill="#FFB020" />
          </g>
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 320, textAlign: "center", fontSize: 44, fontWeight: 800, color: "#FFFFFF" }}>
          1595년 <span style={{ color: THEME_V2.titleAccent }}>드레이크 함대</span> 야간 기습 발각
        </div>
        <div style={{ position: "absolute", left: "50%", bottom: 615, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          별칭 · <span style={{ color: THEME_V2.titleAccent }}>마라카이보의 등대</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionCatatumboVillage") {
    const zoom = interpolate(elapsed, [0, 158], [1.02, 1.09], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-011/ologa_village.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.88) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 615, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.82)", backdropFilter: "blur(12px)", border: "1px solid rgba(56,211,255,0.5)", fontSize: 32, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          호수 위 <span style={{ color: THEME_V2.titleAccent }}>올로가 수상 마을</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionDarvazaAerial") {
    const zoom = interpolate(elapsed, [0, 221], [1.02, 1.11], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const diam = Math.round(interpolate(elapsed, [16, 70], [0, 69], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }));
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#140602", opacity: fade }}>
        <img src={staticFile("photos/ep-012/darvaza_aerial.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(20,6,2,0.7) 0%, rgba(20,6,2,0.06) 28%, rgba(20,6,2,0.14) 64%, rgba(20,6,2,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: 64, right: 64, bottom: 615, display: "flex", justifyContent: "space-between", alignItems: "center", padding: "16px 28px", borderRadius: 24, background: "rgba(24, 8, 4, 0.84)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 138, 61, 0.6)" }}>
          <div>
            <div style={{ fontSize: 24, fontWeight: 600, color: "#FFD9BA" }}>다르바자 분화구 규모</div>
            <div style={{ fontSize: 34, fontWeight: 800, color: "#FFFFFF", marginTop: 2 }}>깊이 약 <span style={{ color: THEME_V2.titleAccent }}>30 m</span></div>
          </div>
          <div style={{ fontSize: 44, fontWeight: 800, color: THEME_V2.titleAccent }}>지름 {diam} m</div>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionDarvazaCollapseAnim") {
    const collapseP = interpolate(elapsed, [22, 95], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    const rigDrop = collapseP * 115;
    const flameOp = interpolate(elapsed, [80, 135], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 45%, #2B1208 0%, #0E0604 80%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          <defs>
            <linearGradient id="sandLayer" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stopColor="#9E6B43" />
              <stop offset="100%" stopColor="#5C361E" />
            </linearGradient>
            <radialGradient id="gasCavern" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stopColor="#FF7A29" stopOpacity="0.85" />
              <stop offset="100%" stopColor="#8A1E08" stopOpacity="0.2" />
            </radialGradient>
          </defs>
          {/* Desert crust left & right */}
          <path d="M 0 740 L 360 740 C 375 820, 395 930, 420 1030 L 660 1030 C 685 930, 705 820, 720 740 L 1080 740 L 1080 1240 L 0 1240 Z" fill="url(#sandLayer)" stroke="#D49B6A" strokeWidth={3} />
          {/* Underground gas cavern */}
          <ellipse cx={540} cy={1020} rx={220} ry={95} fill="url(#gasCavern)" stroke="#FF8A3D" strokeWidth={3} strokeDasharray="8 6" />
          <text x={540} y={1095} textAnchor="middle" fill="#FFD2B3" fontSize={28} fontWeight={800} fontFamily="Pretendard">지하 천연가스(메탄) 동굴</text>

          {/* Collapsing roof bridge */}
          <path d={`M 360 ${740 + rigDrop * 0.6} Q 540 ${740 + rigDrop} 720 ${740 + rigDrop * 0.6}`} fill="none" stroke="#D49B6A" strokeWidth={10} opacity={1 - collapseP * 0.85} />

          {/* Soviet Drilling Rig silhouette */}
          <g transform={`translate(540, ${740 + rigDrop}) rotate(${collapseP * 14})`} opacity={1 - collapseP * 0.2}>
            <polygon points="-36,0 0,-135 36,0" fill="none" stroke="#E2E8F0" strokeWidth={5} />
            <line x1="-22" y1="-50" x2="22" y2="-50" stroke="#E2E8F0" strokeWidth={3.5} />
            <line x1="-12" y1="-90" x2="12" y2="-90" stroke="#E2E8F0" strokeWidth={3.5} />
            <rect x="-52" y="-12" width="104" height="14" rx="4" fill="#94A3B8" />
          </g>

          {/* Ignition flames */}
          <g opacity={flameOp}>
            <path d="M 465 980 Q 485 870 510 950 Q 535 830 560 945 Q 585 865 615 980 Z" fill="#FF6B1A" />
            <path d="M 490 980 Q 515 895 540 960 Q 565 890 590 980 Z" fill="#FFD05A" />
          </g>
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 320, textAlign: "center", fontSize: 44, fontWeight: 800, color: "#FFFFFF" }}>
          1971년 <span style={{ color: THEME_V2.titleAccent }}>시추 지반 붕괴</span>
        </div>
        <div style={{ position: "absolute", left: "50%", bottom: 615, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(24, 8, 4, 0.86)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 138, 61, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          가스 제거 목적 점화 → <span style={{ color: THEME_V2.titleAccent }}>50년+ 연소</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionDarvazaFlames") {
    const zoom = interpolate(elapsed, [0, 183], [1.02, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#140602", opacity: fade }}>
        <img src={staticFile("photos/ep-012/darvaza_flames.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(20,6,2,0.68) 0%, rgba(20,6,2,0.06) 28%, rgba(20,6,2,0.14) 64%, rgba(20,6,2,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 615, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(24, 8, 4, 0.84)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.6)", fontSize: 32, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          분화구 내부 · <span style={{ color: THEME_V2.titleAccent }}>수백 개 불기둥</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionDarvazaThermalAnim") {
    const temp = Math.round(interpolate(elapsed, [12, 85], [0, 1000], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }));
    const arcLen = 628;
    const arcP = interpolate(elapsed, [12, 85], [0, 0.88], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 45%, #331105 0%, #0D0503 78%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          <defs>
            <linearGradient id="tempGaugeGrad" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#FF9F1C" />
              <stop offset="100%" stopColor="#FF3B30" />
            </linearGradient>
          </defs>
          {/* Gauge background arc */}
          <path d="M 260 920 A 280 280 0 1 1 820 920" fill="none" stroke="rgba(255,255,255,0.12)" strokeWidth={34} strokeLinecap="round" />
          {/* Gauge active arc */}
          <path d="M 260 920 A 280 280 0 1 1 820 920" fill="none" stroke="url(#tempGaugeGrad)" strokeWidth={34} strokeLinecap="round" strokeDasharray={arcLen} strokeDashoffset={arcLen * (1 - arcP)} />
          <text x={540} y={845} textAnchor="middle" fill="#FFD2B3" fontSize={30} fontWeight={700} fontFamily="Pretendard">분화구 중심 최고 온도</text>
          <text x={540} y={945} textAnchor="middle" fill="#FFD05A" fontSize={92} fontWeight={800} fontFamily="Pretendard">{temp}°C</text>

          {/* Timeline bar 1971 -> Present */}
          <line x1={220} y1={1100} x2={860} y2={1100} stroke="rgba(255,159,28,0.35)" strokeWidth={6} strokeLinecap="round" />
          <line x1={220} y1={1100} x2={220 + 640 * arcP} y2={1100} stroke="#FFD05A" strokeWidth={6} strokeLinecap="round" />
          <circle cx={220} cy={1100} r={12} fill="#FF8A3D" />
          <circle cx={860} cy={1100} r={12} fill="#FFD05A" />
          <text x={220} y={1155} textAnchor="middle" fill="#FFE6CC" fontSize={28} fontWeight={700} fontFamily="Pretendard">1971년</text>
          <text x={540} y={1155} textAnchor="middle" fill="#FFD05A" fontSize={30} fontWeight={800} fontFamily="Pretendard">50년 이상 연속 연소</text>
          <text x={860} y={1155} textAnchor="middle" fill="#FFE6CC" fontSize={28} fontWeight={700} fontFamily="Pretendard">현재</text>
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 320, textAlign: "center", fontSize: 44, fontWeight: 800, color: "#FFFFFF" }}>
          꺼지지 않는 <span style={{ color: THEME_V2.titleAccent }}>지하 메탄</span> 화염
        </div>
        <div style={{ position: "absolute", left: "50%", bottom: 615, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(24, 8, 4, 0.86)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          최고 <span style={{ color: THEME_V2.titleAccent }}>1,000 °C</span> · 카라쿰 사막 한복판
        </div>
      </div>
    );
  }

  if (kind === "crossSectionDarvazaNight") {
    const zoom = interpolate(elapsed, [0, 180], [1.02, 1.09], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#0A0710", opacity: fade }}>
        <img src={staticFile("photos/ep-012/darvaza_night_rim.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(10,7,16,0.68) 0%, rgba(10,7,16,0.06) 28%, rgba(10,7,16,0.14) 64%, rgba(10,7,16,0.88) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 615, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(18, 10, 14, 0.84)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 138, 61, 0.6)", fontSize: 32, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          투르크메니스탄 <span style={{ color: THEME_V2.titleAccent }}>지옥의 문</span> 야경
        </div>
      </div>
    );
  }

  if (kind === "crossSectionGibraltarRoad") {
    const zoom = interpolate(elapsed, [0, 174], [1.02, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-013/road_crossing.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.7) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 665, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.84)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56, 211, 255, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          <span style={{ color: THEME_V2.titleAccent }}>윈스턴 처칠 애비뉴</span> · 활주로 정면 교차
        </div>
      </div>
    );
  }

  if (kind === "crossSectionGibraltarBarrierAnim") {
    const gateRot = interpolate(elapsed, [18, 52], [0, 90], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    const planeX = interpolate(elapsed, [65, 168], [-180, 1260], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
    const blink = 0.5 + 0.5 * Math.sin(elapsed * 0.35);
    const carStop = interpolate(elapsed, [0, 38], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 45%, #112A42 0%, #050F1A 78%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          <defs>
            <linearGradient id="runwayAsphalt" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#1E293B" />
              <stop offset="50%" stopColor="#273449" />
              <stop offset="100%" stopColor="#1E293B" />
            </linearGradient>
          </defs>
          {/* Vertical 4-lane road (Winston Churchill Ave) */}
          <rect x={410} y={450} width={260} height={820} rx={16} fill="#182232" stroke="#475569" strokeWidth={3} />
          <line x1={540} y1={450} x2={540} y2={1270} stroke="#FFD05A" strokeWidth={4} strokeDasharray="18 14" />
          <line x1={475} y1={450} x2={475} y2={1270} stroke="rgba(255,255,255,0.35)" strokeWidth={2} strokeDasharray="14 14" />
          <line x1={605} y1={450} x2={605} y2={1270} stroke="rgba(255,255,255,0.35)" strokeWidth={2} strokeDasharray="14 14" />

          {/* Horizontal Runway 09/27 */}
          <rect x={0} y={760} width={1080} height={200} fill="url(#runwayAsphalt)" stroke="#64748B" strokeWidth={4} />
          <line x1={30} y1={860} x2={1050} y2={860} stroke="#F8FAFC" strokeWidth={6} strokeDasharray="36 24" />
          <text x={150} y={815} fill="#94A3B8" fontSize={26} fontWeight={800} fontFamily="Pretendard">활주로 09/27 (1,798m)</text>

          {/* Top & Bottom Barrier Gates lowering */}
          <g transform={`translate(405, 735)`}>
            <circle r={14} fill="#EF4444" stroke="#FFF" strokeWidth={3} />
            <g transform={`rotate(${-90 + gateRot})`}>
              <rect x={0} y={-6} width={270} height={12} rx={6} fill="#EF4444" stroke="#FFF" strokeWidth={2} />
            </g>
          </g>
          <g transform={`translate(675, 985)`}>
            <circle r={14} fill="#EF4444" stroke="#FFF" strokeWidth={3} />
            <g transform={`rotate(${90 + gateRot})`}>
              <rect x={0} y={-6} width={270} height={12} rx={6} fill="#EF4444" stroke="#FFF" strokeWidth={2} />
            </g>
          </g>

          {/* Red warning beacons */}
          <circle cx={380} cy={735} r={14} fill="#FF3B30" opacity={blink} />
          <circle cx={700} cy={985} r={14} fill="#FF3B30" opacity={blink} />

          {/* Stopped vehicles */}
          <g transform={`translate(450, ${595 + carStop * 35})`}>
            <rect x={-22} y={-36} width={44} height={72} rx={10} fill="#38BDF8" stroke="#E0F2FE" strokeWidth={2.5} />
            <rect x={-16} y={24} width={10} height={6} rx={2} fill="#FF3B30" />
            <rect x={6} y={24} width={10} height={6} rx={2} fill="#FF3B30" />
          </g>
          <g transform={`translate(580, ${1125 - carStop * 35})`}>
            <rect x={-22} y={-36} width={44} height={72} rx={10} fill="#FBBF24" stroke="#FEF3C7" strokeWidth={2.5} />
            <rect x={-16} y={-30} width={10} height={6} rx={2} fill="#FF3B30" />
            <rect x={6} y={-30} width={10} height={6} rx={2} fill="#FF3B30" />
          </g>

          {/* Airliner gliding across runway */}
          <g transform={`translate(${planeX}, 860)`}>
            <path d="M -85 0 L 75 0 L 95 0 L 70 14 L -60 14 Z" fill="#F8FAFC" />
            <path d="M -15 -6 L -45 -72 L -15 -72 L 22 -6 Z" fill="#E2E8F0" stroke="#38D3FF" strokeWidth={2} />
            <path d="M -15 8 L -45 74 L -15 74 L 22 8 Z" fill="#E2E8F0" stroke="#38D3FF" strokeWidth={2} />
            <path d="M -68 0 L -92 -34 L -72 -34 L -50 0 Z" fill="#38D3FF" />
          </g>
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 320, textAlign: "center", fontSize: 44, fontWeight: 800, color: "#FFFFFF" }}>
          항공기 이착륙 시 <span style={{ color: "#FF6B6B" }}>도로 전면 차단</span>
        </div>
        <div style={{ position: "absolute", left: "50%", bottom: 665, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.86)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 107, 107, 0.65)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          하루 <span style={{ color: THEME_V2.titleAccent }}>15회 이상</span> · 차량·보행자 대기
        </div>
      </div>
    );
  }

  if (kind === "crossSectionGibraltarBay") {
    const zoom = interpolate(elapsed, [0, 266], [1.02, 1.11], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-013/airport_takeoff.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.7) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 665, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.84)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56, 211, 255, 0.55)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          1941년 경마장 부지 · <span style={{ color: THEME_V2.titleAccent }}>지브롤터 만 매립</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionGibraltarTunnelAnim") {
    const carProg = (elapsed % 90) / 90;
    const carX = interpolate(carProg, [0, 1], [160, 920]);
    const planeX = interpolate(elapsed, [20, 190], [920, 160], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 44%, #102B45 0%, #050E18 80%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          <defs>
            <linearGradient id="groundGrad" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stopColor="#2A3B4C" />
              <stop offset="100%" stopColor="#121B24" />
            </linearGradient>
          </defs>
          {/* Surface Runway */}
          <rect x={60} y={760} width={960} height={24} rx={8} fill="#64748B" />
          <line x1={90} y1={772} x2={990} y2={772} stroke="#F8FAFC" strokeWidth={4} strokeDasharray="24 18" />
          <text x={540} y={655} textAnchor="middle" fill="#BAE6FD" fontSize={28} fontWeight={800} fontFamily="Pretendard">지상 · 공항 활주로 (고도 3.7m)</text>

          {/* Subsurface earth cross-section */}
          <path d="M 60 784 L 1020 784 L 1020 1120 L 60 1120 Z" fill="url(#groundGrad)" stroke="#334155" strokeWidth={3} />

          {/* Kingsway Tunnel curved bore */}
          <path d="M 110 925 Q 540 895 970 925 L 970 1025 Q 540 995 110 1025 Z" fill="#091522" stroke="#38D3FF" strokeWidth={4} />
          <line x1={130} y1={975} x2={950} y2={975} stroke="#FFD05A" strokeWidth={3} strokeDasharray="16 14" />
          <text x={540} y={1080} textAnchor="middle" fill="#38D3FF" fontSize={30} fontWeight={800} fontFamily="Pretendard">킹스웨이 지하차도 (2023년 3월 개통 · 350m 복개)</text>

          {/* Car moving smoothly inside tunnel */}
          <g transform={`translate(${carX}, 965)`}>
            <rect x={-34} y={-16} width={68} height={32} rx={9} fill="#FFD05A" stroke="#FFF" strokeWidth={2} />
            <circle cx={36} cy={0} r={5} fill="#FEF08A" />
          </g>

          {/* Plane silhouette on surface runway */}
          <g transform={`translate(${planeX}, 735)`}>
            <path d="M 70 0 L -50 0 L -75 -18 L -60 0 L -85 0 L -65 -38 L -52 -38 L -38 -12 L 50 -12 Z" fill="#F8FAFC" />
          </g>
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 320, textAlign: "center", fontSize: 44, fontWeight: 800, color: "#FFFFFF" }}>
          활주로 아래로 뚫린 <span style={{ color: "#38D3FF" }}>킹스웨이 지하차도</span>
        </div>
        <div style={{ position: "absolute", left: "50%", bottom: 665, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.86)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56, 211, 255, 0.65)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          2023년 개통 · <span style={{ color: THEME_V2.titleAccent }}>일반 차량 지하 우회</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionGibraltarWalk") {
    const zoom = interpolate(elapsed, [0, 200], [1.02, 1.09], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-013/pedestrians.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.88) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 665, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.84)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          보행자·자전거 · <span style={{ color: THEME_V2.titleAccent }}>지상 활주로 횡단 유지</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionOrkneyIslander") {
    const zoom = interpolate(elapsed, [0, 206], [1.02, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-014/islander_taxi.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56, 211, 255, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          거리 <span style={{ color: THEME_V2.titleAccent }}>2.7 km</span> · 최단 비행 <span style={{ color: "#38D3FF" }}>57초</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionOrkneyCompareAnim") {
    const p = interpolate(elapsed, [16, 125], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    const planeX = interpolate(p, [0, 1], [190, 460]);
    const planeY = 740 - 48 * Math.sin(p * Math.PI);
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 44%, #102B45 0%, #050E18 80%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          {/* Top card: Westray -> Papa Westray (2.7 km / 57s) */}
          <rect x={90} y={590} width={900} height={240} rx={26} fill="rgba(12, 26, 42, 0.9)" stroke="#38D3FF" strokeWidth={3} />
          <text x={540} y={645} textAnchor="middle" fill="#38D3FF" fontSize={30} fontWeight={800} fontFamily="Pretendard">웨스트레이 ↔ 파파 웨스트레이</text>
          <path d="M 190 740 Q 325 680 460 740" fill="none" stroke="#FFD05A" strokeWidth={5} strokeDasharray="12 8" />
          <circle cx={190} cy={740} r={10} fill="#FFD05A" />
          <circle cx={460} cy={740} r={10} fill="#38D3FF" />
          <text x={planeX} y={planeY - 12} textAnchor="middle" fontSize={38}>✈️</text>
          <text x={740} y={735} textAnchor="middle" fill="#FFFFFF" fontSize={44} fontWeight={800} fontFamily="Pretendard">2.7 km</text>
          <text x={740} y={785} textAnchor="middle" fill="#FFD05A" fontSize={32} fontWeight={800} fontFamily="Pretendard">비행 57초 · 8인승</text>

          {/* Bottom comparison card: Seoul -> Busan (325 km / 55m) */}
          <rect x={90} y={880} width={900} height={200} rx={26} fill="rgba(12, 26, 42, 0.72)" stroke="rgba(148,163,184,0.4)" strokeWidth={2} />
          <text x={540} y={935} textAnchor="middle" fill="#94A3B8" fontSize={28} fontWeight={700} fontFamily="Pretendard">비교 · 서울 ↔ 부산 국내선</text>
          <rect x={160} y={975} width={760} height={18} rx={9} fill="#1E293B" />
          <rect x={160} y={975} width={760 * p} height={18} rx={9} fill="#64748B" />
          <text x={540} y={1045} textAnchor="middle" fill="#E2E8F0" fontSize={32} fontWeight={800} fontFamily="Pretendard">325 km · 약 55분 (약 120배 거리)</text>
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 320, textAlign: "center", fontSize: 44, fontWeight: 800, color: "#FFFFFF" }}>
          이륙하자마자 <span style={{ color: THEME_V2.titleAccent }}>곧바로 착륙</span>
        </div>
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.86)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56, 211, 255, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          8인승 <span style={{ color: "#38D3FF" }}>브리튼-노먼 아일랜더</span> 운항
        </div>
      </div>
    );
  }

  if (kind === "crossSectionOrkneyRunway") {
    const zoom = interpolate(elapsed, [0, 201], [1.02, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-014/papa_westray_airport.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          거친 북해 파도 대신 · <span style={{ color: THEME_V2.titleAccent }}>1분 하늘길</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionOrkneyCommuteAnim") {
    const prog = interpolate(elapsed, [12, 115], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    const secs = Math.round(prog * 57);
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 44%, #102B45 0%, #050E18 80%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          {/* Timer Ring */}
          <circle cx={540} cy={740} r={145} fill="rgba(12,26,42,0.85)" stroke="rgba(56,211,255,0.22)" strokeWidth={18} />
          <circle cx={540} cy={740} r={145} fill="none" stroke="#38D3FF" strokeWidth={18} strokeLinecap="round" strokeDasharray={911} strokeDashoffset={911 * (1 - prog)} transform="rotate(-90 540 740)" />
          <text x={540} y={710} textAnchor="middle" fill="#BAE6FD" fontSize={26} fontWeight={700} fontFamily="Pretendard">최단 비행 기록</text>
          <text x={540} y={785} textAnchor="middle" fill="#FFD05A" fontSize={78} fontWeight={800} fontFamily="Pretendard">{secs}초</text>

          {/* 3 Commuter Pills */}
          <rect x={110} y={960} width={260} height={120} rx={22} fill="rgba(12,26,42,0.9)" stroke="#38D3FF" strokeWidth={2.5} />
          <text x={240} y={1012} textAnchor="middle" fontSize={36}>👨‍🎓</text>
          <text x={240} y={1056} textAnchor="middle" fill="#FFFFFF" fontSize={26} fontWeight={800} fontFamily="Pretendard">통학 학생</text>

          <rect x={410} y={960} width={260} height={120} rx={22} fill="rgba(12,26,42,0.9)" stroke="#FFD05A" strokeWidth={2.5} />
          <text x={540} y={1012} textAnchor="middle" fontSize={36}>🩺</text>
          <text x={540} y={1056} textAnchor="middle" fill="#FFFFFF" fontSize={26} fontWeight={800} fontFamily="Pretendard">방문 의료진</text>

          <rect x={710} y={960} width={260} height={120} rx={22} fill="rgba(12,26,42,0.9)" stroke="#4ADE80" strokeWidth={2.5} />
          <text x={840} y={1012} textAnchor="middle" fontSize={36}>🏘️</text>
          <text x={840} y={1056} textAnchor="middle" fill="#FFFFFF" fontSize={26} fontWeight={800} fontFamily="Pretendard">섬 주민 출퇴근</text>
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 320, textAlign: "center", fontSize: 44, fontWeight: 800, color: "#FFFFFF" }}>
          주민들의 <span style={{ color: "#38D3FF" }}>하늘 위 시내버스</span>
        </div>
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.86)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56, 211, 255, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          로건에어(Loganair) · <span style={{ color: THEME_V2.titleAccent }}>공공 생활 노선</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionOrkneyRecord") {
    const zoom = interpolate(elapsed, [0, 181], [1.02, 1.09], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-014/orkney_aerial.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          1967년 개설 · <span style={{ color: THEME_V2.titleAccent }}>기네스 세계 최단 노선</span>
        </div>
      </div>
    );
  }

  // === EP-015: Uyuni Salt Flat ===
  if (kind === "crossSectionUyuniSize") {
    const zoom = interpolate(elapsed, [0, 221], [1.02, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-015/uyuni_incahuasi.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          면적 <span style={{ color: THEME_V2.titleAccent }}>10,582 km²</span> · 서울의 17배
        </div>
      </div>
    );
  }

  if (kind === "crossSectionUyuniFormationAnim") {
    const rise = interpolate(elapsed, [10, 75], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    const evap = interpolate(elapsed, [70, 135], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    const sunPulse = 1 + 0.08 * Math.sin(elapsed * 0.16);
    const steamY = -((elapsed * 1.4) % 36);
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 44%, #102B45 0%, #050E18 80%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          {/* Sun & Evaporation rays */}
          <g transform={`translate(540, 520) scale(${sunPulse})`}>
            <circle r={54} fill="rgba(255, 208, 90, 0.2)" />
            <text x={0} y={24} textAnchor="middle" fontSize={72}>☀️</text>
          </g>
          {/* Rising steam arrows & emojis during evaporation */}
          <g opacity={evap * 0.95} transform={`translate(0, ${steamY})`}>
            <text x={350} y={760} textAnchor="middle" fontSize={40}>💨</text>
            <text x={540} y={735} textAnchor="middle" fontSize={44}>💧</text>
            <text x={730} y={760} textAnchor="middle" fontSize={40}>💨</text>
          </g>
          {/* Background Andes Mountain Peaks */}
          <polygon points={`120,1120 260,${940 - rise * 140} 390,1120`} fill="#1A334D" opacity={0.85} />
          <polygon points={`690,1120 830,${930 - rise * 150} 960,1120`} fill="#1A334D" opacity={0.85} />
          {/* Rising Andes plateau */}
          <path d={`M 0 1120 L 220 ${1120 - rise * 230} Q 540 ${1085 - rise * 190} 860 ${1120 - rise * 230} L 1080 1120 Z`} fill="#274059" stroke="#5AC8FA" strokeWidth={3} />
          {/* Trapped prehistoric saltwater lake */}
          <rect x={250} y={1088 - rise * 198 + evap * 24} width={580} height={Math.max(12, 42 - evap * 30)} rx={8} fill="#38BDF8" opacity={0.92 - evap * 0.65} />
          {/* White salt crust forming */}
          <rect x={250} y={1112 - rise * 198} width={580} height={18} rx={6} fill="#F8FAFC" opacity={0.3 + evap * 0.7} />
          {/* Sparkles & traveler standing on salt flat once formed */}
          <g opacity={evap}>
            <text x={330} y={888} textAnchor="middle" fontSize={42}>🧂</text>
            <text x={540} y={880} textAnchor="middle" fontSize={54}>🧍‍♂️📸</text>
            <text x={750} y={888} textAnchor="middle" fontSize={42}>✨</text>
          </g>
          <text x={540} y={645} textAnchor="middle" fill="#FFD05A" fontSize={32} fontWeight={800} fontFamily="Pretendard">해발 3,656m 안데스 고원</text>
          <text x={540} y={1025} textAnchor="middle" fill="#BAE6FD" fontSize={28} fontWeight={700} fontFamily="Pretendard">🌊 고대 바다 융기 → ☀️ 수분 증발 → 🧂 소금 평원</text>
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 320, textAlign: "center", fontSize: 44, fontWeight: 800, color: "#FFFFFF" }}>
          바다가 솟아올라 만든 <span style={{ color: THEME_V2.titleAccent }}>소금 사막</span>
        </div>
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.86)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56, 211, 255, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          안데스 융기 · <span style={{ color: "#38D3FF" }}>약 100억 톤 소금</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionUyuniMirror") {
    const zoom = interpolate(elapsed, [0, 195], [1.02, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-015/uyuni_reflection.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          우기(12~3월) · <span style={{ color: THEME_V2.titleAccent }}>세계 최대 하늘 거울</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionUyuniDryHex") {
    const zoom = interpolate(elapsed, [0, 240], [1.02, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-015/uyuni_hexagons.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56, 211, 255, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          건기(4~11월) · <span style={{ color: "#38D3FF" }}>육각형 소금 결정</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionUyuniLithiumAnim") {
    const pct = Math.round(interpolate(elapsed, [12, 85], [0, 60], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }));
    const bob = Math.sin(elapsed * 0.14) * 6;
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 44%, #102B45 0%, #050E18 80%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          {/* Decorative tech/human icons flanking the donut */}
          <g transform={`translate(195, ${730 + bob})`}>
            <circle r={56} fill="rgba(56,211,255,0.14)" stroke="rgba(56,211,255,0.45)" strokeWidth={2} />
            <text x={0} y={18} textAnchor="middle" fontSize={54}>👷‍♂️</text>
            <text x={0} y={82} textAnchor="middle" fill="#9CD4F2" fontSize={20} fontWeight={700} fontFamily="Pretendard">자원 탐사</text>
          </g>
          <g transform={`translate(885, ${730 - bob})`}>
            <circle r={56} fill="rgba(255,208,90,0.14)" stroke="rgba(255,208,90,0.45)" strokeWidth={2} />
            <text x={0} y={18} textAnchor="middle" fontSize={52}>🚗⚡</text>
            <text x={0} y={82} textAnchor="middle" fill="#FDE68A" fontSize={20} fontWeight={700} fontFamily="Pretendard">전기차 배터리</text>
          </g>
          <circle cx={540} cy={740} r={182} fill="rgba(8,20,34,0.92)" stroke="rgba(56,211,255,0.22)" strokeWidth={22} />
          <circle cx={540} cy={740} r={182} fill="none" stroke="#38D3FF" strokeWidth={22} strokeLinecap="round" strokeDasharray={1144} strokeDashoffset={1144 * (1 - pct / 100)} transform="rotate(-90 540 740)" />
          <text x={540} y={695} textAnchor="middle" fill="#BAE6FD" fontSize={25} fontWeight={700} fontFamily="Pretendard">전 세계 리튬 매장량 비중</text>
          <text x={540} y={775} textAnchor="middle" fill="#FFD05A" fontSize={60} fontWeight={800} fontFamily="Pretendard">50~{pct}%+</text>
          {/* Underground brine layer illustration */}
          <rect x={160} y={965} width={760} height={150} rx={24} fill="rgba(12,26,42,0.92)" stroke="#38D3FF" strokeWidth={2.5} />
          <rect x={184} y={985} width={712} height={24} rx={8} fill="#E2E8F0" opacity={0.85} />
          <text x={540} y={1004} textAnchor="middle" fill="#0F172A" fontSize={18} fontWeight={800} fontFamily="Pretendard">하얀 소금 결정층</text>
          <text x={540} y={1055} textAnchor="middle" fill="#38D3FF" fontSize={28} fontWeight={800} fontFamily="Pretendard">🔋 전기차 배터리 핵심 광물 · 💧 고농도 리튬 염수</text>
          <text x={540} y={1095} textAnchor="middle" fill="#CBD5E1" fontSize={23} fontWeight={600} fontFamily="Pretendard">소금층 아래 잠들어 있는 미래 전략 자원</text>
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 320, textAlign: "center", fontSize: 44, fontWeight: 800, color: "#FFFFFF" }}>
          하얀 소금 밑의 <span style={{ color: THEME_V2.titleAccent }}>하얀 석유, 리튬</span>
        </div>
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.86)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          지구 리튬의 절반 이상 · <span style={{ color: THEME_V2.titleAccent }}>안데스 리튬 트라이앵글</span>
        </div>
      </div>
    );
  }

  // === EP-016: Silfra Fissure ===
  if (kind === "crossSectionSilfraPlatesAnim") {
    const gap = interpolate(elapsed, [15, 110], [18, 95], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 44%, #0D2F4A 0%, #04101B 80%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          {/* North American Plate (Left) */}
          <path d={`M 80 650 L ${510 - gap} 650 L ${490 - gap} 1020 L 80 1020 Z`} fill="#1E3A5F" stroke="#FFD05A" strokeWidth={4} />
          <text x={280 - gap * 0.5} y={820} textAnchor="middle" fill="#FFD05A" fontSize={34} fontWeight={800} fontFamily="Pretendard">북아메리카 판</text>
          <text x={280 - gap * 0.5} y={865} textAnchor="middle" fill="#E2E8F0" fontSize={26} fontWeight={600} fontFamily="Pretendard">⬅️ 서쪽 이동</text>

          {/* Eurasian Plate (Right) */}
          <path d={`M ${570 + gap} 650 L 1000 650 L 1000 1020 L ${590 + gap} 1020 Z`} fill="#1B4353" stroke="#38D3FF" strokeWidth={4} />
          <text x={790 + gap * 0.5} y={820} textAnchor="middle" fill="#38D3FF" fontSize={34} fontWeight={800} fontFamily="Pretendard">유라시아 판</text>
          <text x={790 + gap * 0.5} y={865} textAnchor="middle" fill="#E2E8F0" fontSize={26} fontWeight={600} fontFamily="Pretendard">동쪽 이동 ➡️</text>

          {/* Blue glacier water inside fissure */}
          <rect x={505 - gap} y={710} width={70 + gap * 2} height={310} fill="rgba(56, 211, 255, 0.35)" />
          <text x={540} y={845} textAnchor="middle" fill="#FFFFFF" fontSize={30} fontWeight={800} fontFamily="Pretendard">실프라 균열</text>
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 320, textAlign: "center", fontSize: 44, fontWeight: 800, color: "#FFFFFF" }}>
          두 대륙이 <span style={{ color: "#38D3FF" }}>서로 갈라지는 틈</span>
        </div>
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.86)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56, 211, 255, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          대서양 중앙 해령 · <span style={{ color: THEME_V2.titleAccent }}>싱벨리르 국립공원</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionSilfraDriftAnim") {
    const zoom = interpolate(elapsed, [0, 188], [1.02, 1.09], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-016/silfra_plates.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          매년 약 <span style={{ color: THEME_V2.titleAccent }}>2 cm</span>씩 대륙판 확장
        </div>
      </div>
    );
  }

  if (kind === "crossSectionSilfraClearWater") {
    const zoom = interpolate(elapsed, [0, 203], [1.02, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-016/silfra_scuba.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56, 211, 255, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          용암 암반 천연 여과 · <span style={{ color: "#38D3FF" }}>수중 시야 100m+</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionSilfraTempAnim") {
    const vis = Math.round(interpolate(elapsed, [12, 95], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }));
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 44%, #0B2A45 0%, #040E1A 80%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          <rect x={120} y={620} width={400} height={320} rx={28} fill="rgba(12,26,42,0.9)" stroke="#38D3FF" strokeWidth={3} />
          <text x={320} y={710} textAnchor="middle" fill="#BAE6FD" fontSize={28} fontWeight={700} fontFamily="Pretendard">수온 (연중 일정)</text>
          <text x={320} y={815} textAnchor="middle" fill="#38D3FF" fontSize={74} fontWeight={800} fontFamily="Pretendard">2~4°C</text>
          <text x={320} y={885} textAnchor="middle" fill="#94A3B8" fontSize={24} fontWeight={600} fontFamily="Pretendard">빙하가 녹은 초저온</text>

          <rect x={560} y={620} width={400} height={320} rx={28} fill="rgba(12,26,42,0.9)" stroke="#FFD05A" strokeWidth={3} />
          <text x={760} y={710} textAnchor="middle" fill="#BAE6FD" fontSize={28} fontWeight={700} fontFamily="Pretendard">수중 가시거리</text>
          <text x={760} y={815} textAnchor="middle" fill="#FFD05A" fontSize={74} fontWeight={800} fontFamily="Pretendard">{vis}m+</text>
          <text x={760} y={885} textAnchor="middle" fill="#94A3B8" fontSize={24} fontWeight={600} fontFamily="Pretendard">세계 최고 수준 투명도</text>
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 320, textAlign: "center", fontSize: 44, fontWeight: 800, color: "#FFFFFF" }}>
          차갑지만 <span style={{ color: "#38D3FF" }}>유리처럼 투명한 물</span>
        </div>
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.86)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56, 211, 255, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          드라이슈트 착용 · <span style={{ color: THEME_V2.titleAccent }}>다이버들의 성지</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionSilfraLagoon") {
    const zoom = interpolate(elapsed, [0, 199], [1.02, 1.09], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-016/silfra_lagoon.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          유네스코 세계유산 · <span style={{ color: THEME_V2.titleAccent }}>실프라 수중 협곡</span>
        </div>
      </div>
    );
  }

  // === EP-017: Dead Sea ===
  if (kind === "crossSectionDeadSeaDepthAnim") {
    const depth = Math.round(interpolate(elapsed, [14, 100], [0, 430], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }));
    const dropY = (depth / 430) * 260;
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 44%, #102B45 0%, #050E18 80%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          {/* Sea level line 0m */}
          <line x1={110} y1={660} x2={970} y2={660} stroke="#38D3FF" strokeWidth={4} strokeDasharray="14 10" />
          <text x={220} y={635} fill="#38D3FF" fontSize={28} fontWeight={800} fontFamily="Pretendard">지중해 해수면 (0m)</text>
          {/* Rift valley basin */}
          <path d="M 110 660 L 290 660 L 380 1030 L 700 1030 L 790 660 L 970 660 L 970 1120 L 110 1120 Z" fill="#1E293B" stroke="#475569" strokeWidth={3} />
          {/* Dead sea water surface dropping */}
          <rect x={375} y={660 + dropY} width={330} height={1030 - (660 + dropY)} fill="rgba(56, 211, 255, 0.45)" />
          <line x1={350} y1={660 + dropY} x2={730} y2={660 + dropY} stroke="#FFD05A" strokeWidth={5} />
          <text x={540} y={640 + dropY} textAnchor="middle" fill="#FFD05A" fontSize={44} fontWeight={800} fontFamily="Pretendard">-{depth}m</text>
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 320, textAlign: "center", fontSize: 44, fontWeight: 800, color: "#FFFFFF" }}>
          지구 육지 중 <span style={{ color: THEME_V2.titleAccent }}>가장 낮은 곳</span>
        </div>
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.86)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          해수면 아래 <span style={{ color: THEME_V2.titleAccent }}>-430 m</span> · 요르단 지구대
        </div>
      </div>
    );
  }

  if (kind === "crossSectionDeadSeaSalinityAnim") {
    const sal = (interpolate(elapsed, [14, 95], [3.5, 34.2], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) })).toFixed(1);
    const barW = interpolate(elapsed, [14, 95], [65, 680], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 44%, #102B45 0%, #050E18 80%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          {/* Normal ocean */}
          <text x={140} y={690} fill="#BAE6FD" fontSize={30} fontWeight={700} fontFamily="Pretendard">일반 바다 염분 (3.5%)</text>
          <rect x={140} y={715} width={760} height={42} rx={21} fill="#1E293B" />
          <rect x={140} y={715} width={78} height={42} rx={21} fill="#38D3FF" />
          {/* Dead Sea */}
          <text x={140} y={870} fill="#FFD05A" fontSize={34} fontWeight={800} fontFamily="Pretendard">사해 염분 ({sal}%)</text>
          <rect x={140} y={900} width={760} height={54} rx={27} fill="#1E293B" />
          <rect x={140} y={900} width={barW} height={54} rx={27} fill="#FFD05A" />
          <text x={540} y={1045} textAnchor="middle" fill="#E2E8F0" fontSize={30} fontWeight={700} fontFamily="Pretendard">배출구 없는 호수 + 강한 사막 증발 → 약 10배 염도</text>
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 320, textAlign: "center", fontSize: 44, fontWeight: 800, color: "#FFFFFF" }}>
          일반 바다의 <span style={{ color: THEME_V2.titleAccent }}>10배 소금물</span>
        </div>
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.86)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56, 211, 255, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          염분 농도 <span style={{ color: THEME_V2.titleAccent }}>34.2%</span> · 고밀도 부력
        </div>
      </div>
    );
  }

  if (kind === "crossSectionDeadSeaFloat") {
    const zoom = interpolate(elapsed, [0, 210], [1.02, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-017/dead_sea_float.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56, 211, 255, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          수영 없이도 · <span style={{ color: THEME_V2.titleAccent }}>물 위에 저절로 둥둥</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionDeadSeaSaltPillar") {
    const zoom = interpolate(elapsed, [0, 182], [1.02, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-017/dead_sea_aerial3.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 107, 107, 0.65)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          생물 서식 불가 · <span style={{ color: "#FF6B6B" }}>죽음의 바다(Dead Sea)</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionDeadSeaShrinkAnim") {
    const zoom = interpolate(elapsed, [0, 225], [1.02, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-017/dead_sea_aerial2.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          매년 수위 <span style={{ color: "#FF6B6B" }}>약 1 m 하락</span> · 소금 섬 노출
        </div>
      </div>
    );
  }

  if (kind === "crossSectionSvalbardTown") {
    const zoom = interpolate(elapsed, [0, 150], [1.0, 1.08], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    const cardPop = interpolate(elapsed, [0, 16], [0.94, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    });

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #061A2E 0%, #0A2742 52%, #051624 100%)",
          opacity: fade,
        }}
      >
        <div style={{ position: "absolute", left: 72, right: 72, top: 340, display: "flex", justifyContent: "center" }}>
          <GlassPanel style={{ padding: "18px 28px", width: "100%", textAlign: "center" }}>
            <div style={{ fontSize: 31, fontWeight: 800, color: THEME_V2.ink }}>
              {title ?? "북위 78° 최북단 마을, 롱위에아르뷔엔"}
            </div>
            <div style={{ fontSize: 22, fontWeight: 500, color: "#B8D4E8", marginTop: 6 }}>
              {subtitle ?? "1950년대 이후 시신 매장 금지 · 위독 시 본토 이송"}
            </div>
          </GlassPanel>
        </div>

        <div
          style={{
            position: "absolute",
            left: 72,
            right: 72,
            top: 505,
            height: 620,
            borderRadius: 28,
            overflow: "hidden",
            border: "2px solid rgba(110, 210, 255, 0.45)",
            boxShadow: "0 24px 60px rgba(0, 0, 0, 0.55)",
            transform: `scale(${cardPop})`,
            background: "#0A1E30",
          }}
        >
          <img
            src={staticFile("photos/ep-006/longyearbyen.jpg")}
            style={{
              width: "100%",
              height: "100%",
              objectFit: "cover",
              transform: `scale(${zoom})`,
            }}
          />
          <div
            style={{
              position: "absolute",
              left: 0,
              right: 0,
              bottom: 0,
              padding: "36px 28px 24px",
              background: "linear-gradient(180deg, rgba(6,20,34,0) 0%, rgba(6,20,34,0.88) 70%)",
              display: "flex",
              justifyContent: "space-between",
              alignItems: "flex-end",
            }}
          >
            <div>
              <div style={{ fontSize: 24, fontWeight: 800, color: "#FFFFFF" }}>롱위에아르뷔엔 실제 전경</div>
              <div style={{ fontSize: 19, fontWeight: 500, color: "#A4D7F5", marginTop: 4 }}>Wikimedia Commons · 북위 78° 13′N</div>
            </div>
            <div
              style={{
                padding: "8px 16px",
                borderRadius: 999,
                background: "rgba(255, 110, 90, 0.25)",
                border: "1.5px solid #FF8C7A",
                fontSize: 20,
                fontWeight: 700,
                color: "#FFD2C9",
              }}
            >
              매장 전면 금지
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionSvalbardPermafrost") {
    const freezeGlow = interpolate(elapsed, [10, 60], [0.35, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    const badgeUp = interpolate(elapsed, [18, 40], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    });

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #071A2E 0%, #0C2B47 45%, #061523 100%)",
          opacity: fade,
        }}
      >
        <div style={{ position: "absolute", left: 72, right: 72, top: 340, display: "flex", justifyContent: "center" }}>
          <GlassPanel style={{ padding: "18px 28px", width: "100%", textAlign: "center" }}>
            <div style={{ fontSize: 31, fontWeight: 800, color: THEME_V2.ink }}>
              {title ?? "땅이 1년 내내 얼어있는 '영구동토층'"}
            </div>
            <div style={{ fontSize: 22, fontWeight: 500, color: "#B8D4E8", marginTop: 6 }}>
              {subtitle ?? "시신이 썩지 않아 1918년 스페인 독감 바이러스까지 보존"}
            </div>
          </GlassPanel>
        </div>

        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          {/* Snow surface */}
          <rect x={80} y={540} width={920} height={70} rx={18} fill="#D8EEFF" fillOpacity={0.92} />
          <text x={540} y={585} textAnchor="middle" fill="#0B253A" fontSize={26} fontWeight={800} fontFamily="Pretendard">
            지표면 · 만년설과 툰드라 (-15°C ~ -30°C)
          </text>

          {/* Permafrost layer */}
          <rect
            x={80}
            y={626}
            width={920}
            height={440}
            rx={24}
            fill="#0F3B5E"
            stroke="#5CD6FF"
            strokeWidth={3}
            strokeOpacity={freezeGlow}
          />
          <text x={540} y={688} textAnchor="middle" fill="#7CE4FF" fontSize={30} fontWeight={800} fontFamily="Pretendard">
            영구동토층 (Permafrost)
          </text>
          <text x={540} y={732} textAnchor="middle" fill="#CBEAFF" fontSize={23} fontWeight={600} fontFamily="Pretendard">
            연중 영하 상태 유지 → 미생물 분해 활동 정지
          </text>

          {/* Warning box inside permafrost */}
          <g opacity={badgeUp} transform={`translate(0, ${(1 - badgeUp) * 18})`}>
            <rect x={140} y={785} width={800} height={225} rx={22} fill="#182C42" stroke="#FF8C7A" strokeWidth={2.5} />
            <text x={540} y={845} textAnchor="middle" fill="#FF9E8E" fontSize={29} fontWeight={800} fontFamily="Pretendard">
              ⚠ 부패 중단 &amp; 바이러스 휴면 보존
            </text>
            <text x={540} y={900} textAnchor="middle" fill="#FFFFFF" fontSize={24} fontWeight={600} fontFamily="Pretendard">
              1998년 연구진이 1918년 매장된 광부 시신에서
            </text>
            <text x={540} y={942} textAnchor="middle" fill="#F5B841" fontSize={26} fontWeight={800} fontFamily="Pretendard">
              스페인 독감 바이러스 RNA 유전자 검출
            </text>
          </g>
        </svg>
      </div>
    );
  }

  if (kind === "crossSectionSvalbardRules") {
    const card1 = interpolate(elapsed, [0, 20], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    });
    const card2 = interpolate(elapsed, [18, 38], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    });

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #07192D 0%, #0D2742 52%, #061422 100%)",
          opacity: fade,
        }}
      >
        <div style={{ position: "absolute", left: 72, right: 72, top: 340, display: "flex", justifyContent: "center" }}>
          <GlassPanel style={{ padding: "18px 28px", width: "100%", textAlign: "center" }}>
            <div style={{ fontSize: 31, fontWeight: 800, color: THEME_V2.ink }}>
              {title ?? "북극 최북단만의 독특한 생존 규칙"}
            </div>
            <div style={{ fontSize: 22, fontWeight: 500, color: "#B8D4E8", marginTop: 6 }}>
              {subtitle ?? "스발바르 주지사령 · 생태계 보호 및 안전 수칙"}
            </div>
          </GlassPanel>
        </div>

        <div
          style={{
            position: "absolute",
            left: 72,
            right: 72,
            top: 520,
            display: "flex",
            flexDirection: "column",
            gap: 28,
          }}
        >
          <GlassPanel
            style={{
              padding: "30px 32px",
              opacity: card1,
              transform: `translateY(${(1 - card1) * 20}px)`,
              borderColor: "#FF8C7A",
              background: "rgba(18, 34, 54, 0.88)",
            }}
          >
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
              <div style={{ fontSize: 32, fontWeight: 800, color: "#FF9E8E" }}>🐱 고양이 반입 전면 금지</div>
              <div
                style={{
                  padding: "6px 14px",
                  borderRadius: 10,
                  background: "rgba(255, 140, 122, 0.2)",
                  fontSize: 20,
                  fontWeight: 700,
                  color: "#FFD2C9",
                }}
              >
                생태계 보호
              </div>
            </div>
            <div style={{ fontSize: 23, fontWeight: 500, color: "#E4EFF8", marginTop: 14, lineHeight: 1.45 }}>
              천적이 없는 북극 야생 조류와 둥지를 보호하기 위해 섬 전체에서 고양이 사육·반입이 금지돼 있어요.
            </div>
          </GlassPanel>

          <GlassPanel
            style={{
              padding: "30px 32px",
              opacity: card2,
              transform: `translateY(${(1 - card2) * 20}px)`,
              borderColor: "#42D7FF",
              background: "rgba(18, 34, 54, 0.88)",
            }}
          >
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
              <div style={{ fontSize: 32, fontWeight: 800, color: "#7CE4FF" }}>🐻‍❄️ 마을 밖 총기 소지 필수</div>
              <div
                style={{
                  padding: "6px 14px",
                  borderRadius: 10,
                  background: "rgba(66, 215, 255, 0.2)",
                  fontSize: 20,
                  fontWeight: 700,
                  color: "#CBEFFF",
                }}
              >
                안전 수칙
              </div>
            </div>
            <div style={{ fontSize: 23, fontWeight: 500, color: "#E4EFF8", marginTop: 14, lineHeight: 1.45 }}>
              야생 북극곰 출몰 위험이 높아 정착지 경계를 벗어날 때는 법적으로 방어용 총기 소지가 의무예요.
            </div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionSvalbardSeedVault") {
    const panX = interpolate(elapsed, [0, 180], [-14, 14], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    const badgePop = interpolate(elapsed, [10, 26], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    });

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, #061729 0%, #0A253F 50%, #051320 100%)",
          opacity: fade,
        }}
      >
        <div style={{ position: "absolute", left: 72, right: 72, top: 340, display: "flex", justifyContent: "center" }}>
          <GlassPanel style={{ padding: "18px 28px", width: "100%", textAlign: "center" }}>
            <div style={{ fontSize: 31, fontWeight: 800, color: THEME_V2.ink }}>
              {title ?? "스발바르 국제 종자 저장고 (2008~)"}
            </div>
            <div style={{ fontSize: 22, fontWeight: 500, color: "#B8D4E8", marginTop: 6 }}>
              {subtitle ?? "영구동토층 암반 120m 깊이에 지은 인류의 최후 금고"}
            </div>
          </GlassPanel>
        </div>

        <div
          style={{
            position: "absolute",
            left: 72,
            right: 72,
            top: 505,
            height: 520,
            borderRadius: 28,
            overflow: "hidden",
            border: "2px solid rgba(110, 210, 255, 0.45)",
            boxShadow: "0 24px 60px rgba(0, 0, 0, 0.6)",
            background: "#07131E",
          }}
        >
          <img
            src={staticFile("photos/ep-006/seed_vault.jpg")}
            style={{
              width: "108%",
              height: "100%",
              objectFit: "cover",
              transform: `translateX(${panX}px) scale(1.06)`,
            }}
          />
          <div
            style={{
              position: "absolute",
              left: 0,
              right: 0,
              bottom: 0,
              padding: "28px 26px 20px",
              background: "linear-gradient(180deg, rgba(6,16,28,0) 0%, rgba(6,16,28,0.86) 75%)",
            }}
          >
            <div style={{ fontSize: 23, fontWeight: 800, color: "#FFFFFF" }}>스발바르 국제 종자 저장고 실제 입구</div>
            <div style={{ fontSize: 18, fontWeight: 500, color: "#9CD4F2", marginTop: 4 }}>Frode Ramone · CC BY 2.0</div>
          </div>
        </div>

        <div
          style={{
            position: "absolute",
            left: 72,
            right: 72,
            top: 1055,
            display: "flex",
            gap: 20,
            opacity: badgePop,
            transform: `translateY(${(1 - badgePop) * 16}px)`,
          }}
        >
          <GlassPanel style={{ flex: 1, padding: "20px 22px", textAlign: "center", borderColor: "#42D7FF" }}>
            <div style={{ fontSize: 21, fontWeight: 600, color: "#9CD4F2" }}>보관 농작물 종자</div>
            <div style={{ fontSize: 36, fontWeight: 800, color: "#42D7FF", marginTop: 6 }}>120만+ 점</div>
          </GlassPanel>
          <GlassPanel style={{ flex: 1, padding: "20px 22px", textAlign: "center", borderColor: "#F5B841" }}>
            <div style={{ fontSize: 21, fontWeight: 600, color: "#F7DDA3" }}>내부 보관 온도</div>
            <div style={{ fontSize: 36, fontWeight: 800, color: "#F5B841", marginTop: 6 }}>-18 °C</div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionWhittierStorm") {
    const zoom = interpolate(elapsed, [0, 220], [1.02, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-018/whittier_aerial.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56, 211, 255, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          ❄️ 시속 100km+ 강풍 · <span style={{ color: "#38D3FF" }}>연 강설량 6.4m</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionWhittierTowerAnim") {
    const reveal = interpolate(elapsed, [10, 75], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    const snowY = (elapsed * 3.2) % 120;
    const items = [
      { icon: "🏠", label: "3~14층 주거 (주민 85%+)", color: "#FFD05A" },
      { icon: "🏥", label: "병원 · 보건소", color: "#38D3FF" },
      { icon: "🏫", label: "학교 (지하 터널 연결)", color: "#5AF5B4" },
      { icon: "🚔", label: "경찰서 · 시청", color: "#93C5FD" },
      { icon: "🏪", label: "마트 · 우체국 · 교회", color: "#FDBA74" },
    ];
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 44%, #102B45 0%, #050E18 80%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          {/* Falling snow outside */}
          <g opacity={0.45} transform={`translate(0, ${snowY})`}>
            {[120, 210, 860, 950, 160, 910].map((sx, idx) => (
              <text key={idx} x={sx} y={480 + idx * 95} fontSize={28}>❄️</text>
            ))}
          </g>
          {/* Building frame */}
          <rect x={250} y={470} width={580} height={630} rx={24} fill="#0F2338" stroke="#38D3FF" strokeWidth={4} />
          <rect x={420} y={430} width={240} height={44} rx={12} fill="#1E3A5F" stroke="#FFD05A" strokeWidth={3} />
          <text x={540} y={460} textAnchor="middle" fill="#FFD05A" fontSize={24} fontWeight={800} fontFamily="Pretendard">🏢 베기치 타워 (14층)</text>
          {items.map((it, idx) => {
            const p = Math.max(0, Math.min(1, reveal * 5 - idx * 0.65));
            const y = 505 + idx * 114;
            return (
              <g key={idx} opacity={p} transform={`translate(0, ${(1 - p) * 18})`}>
                <rect x={282} y={y} width={516} height={92} rx={16} fill="rgba(255,255,255,0.06)" stroke={it.color} strokeWidth={2} />
                <text x={335} y={y + 60} textAnchor="middle" fontSize={44}>{it.icon}</text>
                <text x={392} y={y + 56} fill="#FFFFFF" fontSize={28} fontWeight={800} fontFamily="Pretendard">{it.label}</text>
              </g>
            );
          })}
          <text x={155} y={810} textAnchor="middle" fontSize={54}>👨‍👩‍👧‍👦</text>
          <text x={925} y={810} textAnchor="middle" fontSize={54}>👩‍⚕️👮‍♂️</text>
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 320, textAlign: "center", fontSize: 44, fontWeight: 800, color: "#FFFFFF" }}>
          건물 하나가 <span style={{ color: THEME_V2.titleAccent }}>도시 전체</span>
        </div>
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.86)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          병원·학교·마트 <span style={{ color: THEME_V2.titleAccent }}>원스톱 실내 도시</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionWhittierTunnel") {
    const zoom = interpolate(elapsed, [0, 220], [1.02, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-018/anton_tunnel.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          안톤 앤더슨 터널 · <span style={{ color: THEME_V2.titleAccent }}>4km 단일 차선</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionWhittierScheduleAnim") {
    const cycle = (elapsed % 160) / 160;
    const carX = interpolate(cycle, [0, 0.45], [220, 860], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const trainX = interpolate(cycle, [0.5, 0.95], [860, 220], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const showCar = cycle < 0.48;
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 44%, #102B45 0%, #050E18 80%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          {/* Mountain & Tunnel Bore */}
          <path d="M 140 940 L 380 540 L 540 490 L 720 560 L 940 940 Z" fill="#1E3A5F" stroke="#5AC8FA" strokeWidth={3} />
          <rect x={160} y={770} width={760} height={120} rx={22} fill="#081422" stroke="#FFD05A" strokeWidth={3} />
          <line x1={180} y1={855} x2={900} y2={855} stroke="#94A3B8" strokeWidth={6} strokeDasharray="18 14" />
          {/* Car or Train alternating */}
          {showCar ? (
            <text x={carX} y={840} textAnchor="middle" fontSize={64} transform={`scale(-1,1) translate(${-2 * carX},0)`}>🚗</text>
          ) : (
            <text x={trainX} y={840} textAnchor="middle" fontSize={68}>🚆</text>
          )}
          {/* Schedule cards */}
          <rect x={170} y={950} width={350} height={115} rx={18} fill="rgba(56,211,255,0.14)" stroke="#38D3FF" strokeWidth={2.5} />
          <text x={345} y={998} textAnchor="middle" fill="#BAE6FD" fontSize={26} fontWeight={800} fontFamily="Pretendard">⏱️ 30분 교대 통행</text>
          <text x={345} y={1040} textAnchor="middle" fill="#FFFFFF" fontSize={24} fontWeight={700} fontFamily="Pretendard">자동차 ⇄ 기차 선로 공유</text>
          <rect x={560} y={950} width={350} height={115} rx={18} fill="rgba(255,107,107,0.16)" stroke="#FF6B6B" strokeWidth={2.5} />
          <text x={735} y={998} textAnchor="middle" fill="#FCA5A5" fontSize={26} fontWeight={800} fontFamily="Pretendard">🔒 밤 10시 30분 폐쇄</text>
          <text x={735} y={1040} textAnchor="middle" fill="#FFFFFF" fontSize={24} fontWeight={700} fontFamily="Pretendard">야간 진입·진출 불가</text>
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 320, textAlign: "center", fontSize: 44, fontWeight: 800, color: "#FFFFFF" }}>
          시간표에 맞춰 열리는 <span style={{ color: THEME_V2.titleAccent }}>유일한 길</span>
        </div>
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.86)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56, 211, 255, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          🚗 차량 · 🚆 기차 <span style={{ color: "#38D3FF" }}>단선 교대 통행</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionSetenilErosionAnim") {
    const carve = interpolate(elapsed, [12, 110], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    const waveX = Math.sin(elapsed * 0.2) * 14;
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 44%, #1C2B3A 0%, #070E17 80%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          {/* Hard Limestone Overhang Roof */}
          <path d="M 160 560 L 900 560 L 900 720 Q 620 710 470 740 L 160 740 Z" fill="#8B6F4E" stroke="#F59E0B" strokeWidth={3} />
          <text x={540} y={650} textAnchor="middle" fill="#FEF3C7" fontSize={30} fontWeight={800} fontFamily="Pretendard">🪨 단단한 석회암 (천연 지붕)</text>
          {/* Soft layer eroding away */}
          <rect x={440 + carve * 280} y={735} width={Math.max(40, 440 - carve * 280)} height={235} fill="#5C4033" opacity={0.9 - carve * 0.5} />
          {/* Trejo River at bottom */}
          <g transform={`translate(${waveX}, 0)`}>
            <path d="M 120 970 Q 340 945 540 970 T 960 970 L 960 1060 L 120 1060 Z" fill="#0EA5E9" opacity={0.85} />
            <text x={540} y={1028} textAnchor="middle" fill="#FFFFFF" fontSize={28} fontWeight={800} fontFamily="Pretendard">🌊 트레호 강 침식 작용</text>
          </g>
          {/* House appearing under overhang */}
          <g opacity={carve}>
            <rect x={480} y={790} width={220} height={170} rx={8} fill="#F8FAFC" stroke="#94A3B8" strokeWidth={3} />
            <rect x={560} y={870} width={50} height={90} rx={4} fill="#92400E" />
            <text x={390} y={940} textAnchor="middle" fontSize={54}>🚶‍♂️📸</text>
          </g>
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 320, textAlign: "center", fontSize: 44, fontWeight: 800, color: "#FFFFFF" }}>
          강물이 깎아낸 <span style={{ color: THEME_V2.titleAccent }}>천연 바위 지붕</span>
        </div>
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.86)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          수백만 년 침식 → <span style={{ color: THEME_V2.titleAccent }}>거대 암반 천장</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionSetenilCaveHouseAnim") {
    const pulse = 1 + 0.08 * Math.sin(elapsed * 0.16);
    const bounce = Math.sin(elapsed * 0.14) * 6;
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 44%, #102B45 0%, #050E18 80%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          {/* Scorching Summer Sun */}
          <g transform={`translate(240, 520) scale(${pulse})`}>
            <circle r={52} fill="rgba(255, 107, 107, 0.22)" />
            <text x={0} y={22} textAnchor="middle" fontSize={68}>☀️</text>
            <text x={0} y={88} textAnchor="middle" fill="#FCA5A5" fontSize={26} fontWeight={800} fontFamily="Pretendard">여름 40°C 폭염</text>
          </g>
          {/* Giant Rock Roof blocking sun */}
          <path d="M 160 660 L 920 620 L 920 790 Q 640 770 360 800 L 160 800 Z" fill="#785A40" stroke="#F59E0B" strokeWidth={4} />
          <text x={560} y={725} textAnchor="middle" fill="#FEF3C7" fontSize={30} fontWeight={800} fontFamily="Pretendard">🪨 수백만 톤 거대 암반 (천연 단열)</text>
          {/* Cool Interior House */}
          <rect x={360} y={795} width={440} height={240} rx={14} fill="#0F2942" stroke="#38D3FF" strokeWidth={3} />
          <rect x={360} y={795} width={34} height={240} fill="#F8FAFC" />
          <g transform={`translate(0, ${bounce})`}>
            <text x={580} y={890} textAnchor="middle" fontSize={54}>🧑‍🍳☕ 🛋️</text>
            <text x={580} y={965} textAnchor="middle" fill="#38D3FF" fontSize={32} fontWeight={800} fontFamily="Pretendard">❄️ 실내 22°C 시원한 그늘</text>
          </g>
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 320, textAlign: "center", fontSize: 44, fontWeight: 800, color: "#FFFFFF" }}>
          지붕 없이 앞벽만 세운 <span style={{ color: THEME_V2.titleAccent }}>동굴 집</span>
        </div>
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.86)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56, 211, 255, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          여름엔 시원하고 <span style={{ color: "#38D3FF" }}>겨울엔 따뜻한 구조</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionSetenilCafe") {
    const zoom = interpolate(elapsed, [0, 220], [1.02, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-019/setenil_2024.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          암반 그늘 아래 · <span style={{ color: THEME_V2.titleAccent }}>스페인 대표 명소</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionSetenilVillage") {
    const zoom = interpolate(elapsed, [0, 220], [1.02, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-019/setenil_vista.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56, 211, 255, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          하얀 벽과 바위 · <span style={{ color: "#38D3FF" }}>안달루시아 협곡</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionGuoliangStairs") {
    const zoom = interpolate(elapsed, [0, 220], [1.02, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-020/guoliang_carved.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          고립된 산골 · <span style={{ color: THEME_V2.titleAccent }}>720개 절벽 계단</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionGuoliangChiselAnim") {
    const dig = interpolate(elapsed, [10, 120], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    const swing = Math.sin(elapsed * 0.45) * 20;
    const dist = Math.round(dig * 1200);
    return (
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 44%, #102B45 0%, #050E18 80%)", opacity: fade }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          {/* Cliff wall */}
          <path d="M 160 520 L 920 520 L 920 880 L 160 880 Z" fill="#6D4534" stroke="#F59E0B" strokeWidth={3} />
          {/* Carved tunnel progress */}
          <rect x={160} y={640} width={Math.max(40, dig * 720)} height={120} rx={12} fill="#0A1929" stroke="#38D3FF" strokeWidth={3} />
          {/* Villager with swinging hammer */}
          <g transform={`translate(${180 + dig * 620}, 715)`}>
            <text x={-35} y={10} textAnchor="middle" fontSize={54}>👷‍♂️</text>
            <g transform={`translate(18, -10) rotate(${swing})`}>
              <text x={0} y={0} textAnchor="middle" fontSize={46}>🔨</text>
            </g>
            <text x={45} y={-20} fontSize={30}>💥</text>
          </g>
          {/* Stats Cards */}
          <rect x={160} y={940} width={235} height={120} rx={18} fill="rgba(255,208,90,0.14)" stroke="#FFD05A" strokeWidth={2.5} />
          <text x={277} y={992} textAnchor="middle" fill="#FFD05A" fontSize={32} fontWeight={900} fontFamily="Pretendard">13명</text>
          <text x={277} y={1035} textAnchor="middle" fill="#E2E8F0" fontSize={22} fontWeight={700} fontFamily="Pretendard">마을 주민 결사대</text>

          <rect x={422} y={940} width={235} height={120} rx={18} fill="rgba(56,211,255,0.14)" stroke="#38D3FF" strokeWidth={2.5} />
          <text x={540} y={992} textAnchor="middle" fill="#38D3FF" fontSize={32} fontWeight={900} fontFamily="Pretendard">4,000개</text>
          <text x={540} y={1035} textAnchor="middle" fill="#E2E8F0" fontSize={22} fontWeight={700} fontFamily="Pretendard">소모된 망치·정</text>

          <rect x={685} y={940} width={235} height={120} rx={18} fill="rgba(90,245,180,0.14)" stroke="#5AF5B4" strokeWidth={2.5} />
          <text x={802} y={992} textAnchor="middle" fill="#5AF5B4" fontSize={32} fontWeight={900} fontFamily="Pretendard">{dist} m</text>
          <text x={802} y={1035} textAnchor="middle" fill="#E2E8F0" fontSize={22} fontWeight={700} fontFamily="Pretendard">5년간 수작업 굴착</text>
        </svg>
        <div style={{ position: "absolute", left: 56, right: 56, top: 320, textAlign: "center", fontSize: 44, fontWeight: 800, color: "#FFFFFF" }}>
          맨손과 망치로 뚫은 <span style={{ color: THEME_V2.titleAccent }}>5년의 기적</span>
        </div>
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.86)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          13명 · 망치 4,000개 · <span style={{ color: THEME_V2.titleAccent }}>1,200m 관통</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionGuoliangWindows") {
    const zoom = interpolate(elapsed, [0, 220], [1.02, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-020/guoliang_interior.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56, 211, 255, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          돌 부스러기 배출구 · <span style={{ color: "#38D3FF" }}>30여 개 창문</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionGuoliangTourism") {
    const zoom = interpolate(elapsed, [0, 220], [1.02, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", inset: 0, backgroundColor: "#040D16", opacity: fade }}>
        <img src={staticFile("photos/ep-020/guoliang_road.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.06) 28%, rgba(4,13,22,0.14) 64%, rgba(4,13,22,0.9) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.6)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          타이항산맥 절벽 · <span style={{ color: THEME_V2.titleAccent }}>세계적 도로 명소</span>
        </div>
      </div>
    );
  }

  // --- ep-024: Lake Retba (Senegal) ---
  if (kind === "crossSectionRetbaPinkPhoto") {
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "#140814" }}>
        <img src={staticFile("photos/ep-024/retba_2.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.04 + Math.min(1, elapsed / 140) * 0.08})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(20,8,20,0.65) 0%, rgba(20,8,20,0.08) 28%, rgba(20,8,20,0.18) 64%, rgba(20,8,20,0.92) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(28, 10, 26, 0.88)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(244, 114, 182, 0.7)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          딸기우유빛 물결 · <span style={{ color: "#F472B6" }}>두날리엘라 미세조류</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionRetbaAlgaeAnim") {
    const pulse = 1 + Math.sin(elapsed * 0.16) * 0.12;
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "linear-gradient(180deg, #1E0B1C 0%, #3B0F30 60%, #831843 100%)" }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <text x={540} y={640} textAnchor="middle" fontSize={92}>☀️</text>
          <line x1={540} y1={670} x2={540} y2={820} stroke="#FDE047" strokeWidth={6} strokeDasharray="12 10" />
          <ellipse cx={540} cy={980} rx={360} ry={130} fill="#EC4899" opacity={0.35} stroke="#F9A8D4" strokeWidth={4} />
          <g transform={`translate(420, 960) scale(${pulse})`}>
            <circle r={42} fill="#F43F5E" stroke="#FFE4E6" strokeWidth={3} />
            <text x={0} y={14} textAnchor="middle" fontSize={36}>🦠</text>
          </g>
          <g transform={`translate(660, 990) scale(${pulse})`}>
            <circle r={42} fill="#FB7185" stroke="#FFE4E6" strokeWidth={3} />
            <text x={0} y={14} textAnchor="middle" fontSize={36}>🦠</text>
          </g>
          <text x={240} y={1180} fontSize={74}>🏊‍♀️</text>
          <text x={780} y={1180} fontSize={74}>🧂</text>
          <rect x={170} y={1200} width={740} height={86} rx={20} fill="rgba(28, 10, 26, 0.90)" stroke="#F472B6" strokeWidth={2.5} />
          <text x={540} y={1254} textAnchor="middle" fill="#FCE7F3" fontSize={30} fontWeight={800} fontFamily="Pretendard">
            자외선을 막으려 붉은 색소 생성 + 염분 40% 부력
          </text>
        </svg>
        <div style={{ position: "absolute", left: 84, right: 84, top: 375, textAlign: "center" }}>
          <GlassPanel padding="16px 24px">
            <div style={{ fontSize: 38, fontWeight: 800, color: "#F9A8D4" }}>핑크빛 호수의 비밀</div>
            <div style={{ fontSize: 27, fontWeight: 500, color: THEME_V2.ink, marginTop: 6 }}>강한 햇빛과 고염분이 만든 천연 색소</div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionRetbaSaltPhoto") {
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "#140814" }}>
        <img src={staticFile("photos/ep-024/retba_3.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.04 + Math.min(1, elapsed / 140) * 0.08})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(20,8,20,0.65) 0%, rgba(20,8,20,0.08) 28%, rgba(20,8,20,0.18) 64%, rgba(20,8,20,0.92) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(28, 10, 26, 0.88)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.7)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          수심 3m 바닥 · <span style={{ color: THEME_V2.titleAccent }}>전통 소금 채취</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionRetbaButterAnim") {
    const bob = Math.sin(elapsed * 0.14) * 10;
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "linear-gradient(180deg, #171026 0%, #31102F 100%)" }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <rect x={100} y={880} width={880} height={240} rx={24} fill="#BE185D" opacity={0.35} stroke="#F472B6" strokeWidth={3} />
          <g transform={`translate(340, ${940 + bob})`}>
            <text x={-40} y={0} fontSize={88}>🧑🏿‍🌾</text>
            <text x={55} y={-20} fontSize={48}>🧴</text>
          </g>
          <g transform={`translate(700, ${950 - bob})`}>
            <text x={-40} y={0} fontSize={88}>🧺</text>
            <text x={45} y={-10} fontSize={48}>🧂</text>
          </g>
          <rect x={160} y={1200} width={760} height={86} rx={20} fill="rgba(28, 10, 26, 0.90)" stroke="#FFD05A" strokeWidth={2.5} />
          <text x={540} y={1254} textAnchor="middle" fill="#FFFFFF" fontSize={30} fontWeight={800} fontFamily="Pretendard">
            시어버터로 피부를 보호하며 소금 수확
          </text>
        </svg>
        <div style={{ position: "absolute", left: 84, right: 84, top: 375, textAlign: "center" }}>
          <GlassPanel padding="16px 24px">
            <div style={{ fontSize: 38, fontWeight: 800, color: THEME_V2.titleAccent }}>연간 2만 4천 톤 소금 생산</div>
            <div style={{ fontSize: 27, fontWeight: 500, color: THEME_V2.ink, marginTop: 6 }}>고염분으로부터 피부를 지키는 현지 지혜</div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  // --- ep-025: Lencois Maranhenses (Brazil) ---
  if (kind === "crossSectionLencoisAerialPhoto") {
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "#041418" }}>
        <img src={staticFile("photos/ep-025/lencois_2.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.04 + Math.min(1, elapsed / 140) * 0.08})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,20,24,0.65) 0%, rgba(4,20,24,0.08) 28%, rgba(4,20,24,0.18) 64%, rgba(4,20,24,0.92) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 24, 30, 0.88)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(52, 211, 153, 0.7)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          면적 1,550 km² · <span style={{ color: "#34D399" }}>끝없는 백사막</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionLencoisRockAnim") {
    const waterRise = Math.min(1, elapsed / 95);
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "linear-gradient(180deg, #082032 0%, #0F3443 100%)" }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <text x={320} y={640} fontSize={70}>🌧️</text>
          <text x={520} y={620} fontSize={70}>🌧️</text>
          <text x={710} y={640} fontSize={70}>🌧️</text>
          <path d="M 100 940 Q 280 760 440 940 T 760 940 T 980 860 L 980 1080 L 100 1080 Z" fill="#FDE68A" />
          <rect x={100} y={1080} width={880} height={90} fill="#475569" stroke="#94A3B8" strokeWidth={3} />
          <ellipse cx={440} cy={955} rx={120 * waterRise} ry={34 * waterRise} fill="#10B981" stroke="#6EE7B7" strokeWidth={3} />
          <ellipse cx={760} cy={955} rx={110 * waterRise} ry={32 * waterRise} fill="#10B981" stroke="#6EE7B7" strokeWidth={3} />
          <rect x={170} y={1200} width={740} height={86} rx={20} fill="rgba(6, 24, 30, 0.90)" stroke="#34D399" strokeWidth={2.5} />
          <text x={540} y={1254} textAnchor="middle" fill="#D1FAE5" fontSize={30} fontWeight={800} fontFamily="Pretendard">
            모래 아래 단단한 암반층이 빗물을 가둠
          </text>
        </svg>
        <div style={{ position: "absolute", left: 84, right: 84, top: 375, textAlign: "center" }}>
          <GlassPanel padding="16px 24px">
            <div style={{ fontSize: 38, fontWeight: 800, color: "#6EE7B7" }}>사막에 호수가 생기는 원리</div>
            <div style={{ fontSize: 27, fontWeight: 500, color: THEME_V2.ink, marginTop: 6 }}>연 1,500mm 빗물을 가두는 불투수 암반층</div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionLencoisLagoonPhoto") {
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "#041418" }}>
        <img src={staticFile("photos/ep-025/lencois_3.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.04 + Math.min(1, elapsed / 140) * 0.08})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,20,24,0.65) 0%, rgba(4,20,24,0.08) 28%, rgba(4,20,24,0.18) 64%, rgba(4,20,24,0.92) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 24, 30, 0.88)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56, 211, 255, 0.7)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          사막 40% 침수 · <span style={{ color: "#38D3FF" }}>에메랄드빛 라군</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionLencoisFishAnim") {
    const swim = Math.sin(elapsed * 0.14) * 35;
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "linear-gradient(180deg, #06283D 0%, #0D4F5C 100%)" }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <ellipse cx={540} cy={960} rx={380} ry={160} fill="#10B981" opacity={0.35} stroke="#6EE7B7" strokeWidth={4} />
          <text x={360 + swim} y={950} fontSize={74}>🐟</text>
          <text x={620 - swim} y={1010} fontSize={68}>🐠</text>
          <text x={240} y={840} fontSize={76}>🏊‍♂️</text>
          <text x={780} y={840} fontSize={76}>🚶‍♀️</text>
          <rect x={160} y={1200} width={760} height={86} rx={20} fill="rgba(6, 24, 30, 0.90)" stroke="#34D399" strokeWidth={2.5} />
          <text x={540} y={1254} textAnchor="middle" fill="#FFFFFF" fontSize={30} fontWeight={800} fontFamily="Pretendard">
            우기 동안 사막 호수 속에 물고기까지 서식
          </text>
        </svg>
        <div style={{ position: "absolute", left: 84, right: 84, top: 375, textAlign: "center" }}>
          <GlassPanel padding="16px 24px">
            <div style={{ fontSize: 38, fontWeight: 800, color: "#34D399" }}>사막에서 헤엄치는 물고기</div>
            <div style={{ fontSize: 27, fontWeight: 500, color: THEME_V2.ink, marginTop: 6 }}>1~6월 우기에만 열리는 신비한 생태계</div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  // --- ep-026: Dallol (Ethiopia) ---
  if (kind === "crossSectionDallolPoolPhoto") {
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "#0A140A" }}>
        <img src={staticFile("photos/ep-026/dallol_2.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.04 + Math.min(1, elapsed / 140) * 0.08})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(10,20,10,0.65) 0%, rgba(10,20,10,0.08) 28%, rgba(10,20,10,0.18) 64%, rgba(10,20,10,0.92) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(14, 24, 14, 0.88)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(163, 230, 53, 0.7)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          해발 -48m 열곡대 · <span style={{ color: "#A3E635" }}>형광 열수 지대</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionDallolAcidAnim") {
    const bubble = (elapsed * 2.5) % 90;
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "linear-gradient(180deg, #101E10 0%, #1F3518 65%, #3F2312 100%)" }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <rect x={120} y={1020} width={840} height={120} rx={16} fill="#7F1D1D" opacity={0.7} />
          <text x={540} y={1095} textAnchor="middle" fill="#FCA5A5" fontSize={34} fontWeight={800} fontFamily="Pretendard">🌋 지하 마그마 열기</text>
          <ellipse cx={540} cy={870} rx={340} ry={95} fill="#84CC16" opacity={0.5} stroke="#BEF264" strokeWidth={4} />
          <circle cx={420} cy={870 - bubble} r={14} fill="#FACC15" opacity={0.85} />
          <circle cx={620} cy={890 - bubble * 0.8} r={18} fill="#BEF264" opacity={0.85} />
          <text x={280} y={760} fontSize={68}>🧂</text>
          <text x={510} y={740} fontSize={68}>🟡</text>
          <text x={740} y={760} fontSize={68}>🧪</text>
          <rect x={160} y={1200} width={760} height={86} rx={20} fill="rgba(14, 24, 14, 0.90)" stroke="#A3E635" strokeWidth={2.5} />
          <text x={540} y={1254} textAnchor="middle" fill="#ECFCCB" fontSize={30} fontWeight={800} fontFamily="Pretendard">
            소금 · 유황 · 철분이 마그마 열기와 화학 반응
          </text>
        </svg>
        <div style={{ position: "absolute", left: 84, right: 84, top: 375, textAlign: "center" }}>
          <GlassPanel padding="16px 24px">
            <div style={{ fontSize: 38, fontWeight: 800, color: "#BEF264" }}>외계 행성 색감의 정체</div>
            <div style={{ fontSize: 27, fontWeight: 500, color: THEME_V2.ink, marginTop: 6 }}>pH 1 미만 강산성 열수 온천</div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionDallolSaltPhoto") {
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "#0A140A" }}>
        <img src={staticFile("photos/ep-026/dallol_3.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.04 + Math.min(1, elapsed / 140) * 0.08})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(10,20,10,0.65) 0%, rgba(10,20,10,0.08) 28%, rgba(10,20,10,0.18) 64%, rgba(10,20,10,0.92) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(14, 24, 14, 0.88)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(250, 204, 21, 0.7)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          생명 불모지 · <span style={{ color: "#FACC15" }}>유독 가스와 강산성 연못</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionDallolHeatAnim") {
    const pulse = 1 + Math.sin(elapsed * 0.2) * 0.1;
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "linear-gradient(180deg, #27120B 0%, #451A03 100%)" }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <g transform={`translate(540, 880) scale(${pulse})`}>
            <circle r={140} fill="#EA580C" opacity={0.28} stroke="#FB923C" strokeWidth={4} />
            <text x={0} y={24} textAnchor="middle" fontSize={110}>🌡️</text>
          </g>
          <text x={270} y={1080} fontSize={76}>🐪</text>
          <text x={740} y={1080} fontSize={76}>🧑🏾‍🦯</text>
          <rect x={160} y={1200} width={760} height={86} rx={20} fill="rgba(28, 14, 8, 0.90)" stroke="#FB923C" strokeWidth={2.5} />
          <text x={540} y={1254} textAnchor="middle" fill="#FFEDD5" fontSize={30} fontWeight={800} fontFamily="Pretendard">
            지구 거주지 중 최고 수준의 연평균 기온
          </text>
        </svg>
        <div style={{ position: "absolute", left: 84, right: 84, top: 375, textAlign: "center" }}>
          <GlassPanel padding="16px 24px">
            <div style={{ fontSize: 38, fontWeight: 800, color: "#FB923C" }}>지상에서 가장 뜨거운 지대</div>
            <div style={{ fontSize: 27, fontWeight: 500, color: THEME_V2.ink, marginTop: 6 }}>연평균 34°C 이상 · 한낮 45°C 육박</div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  // --- ep-027: Racetrack Playa Sailing Stones (EERIE) ---
  if (kind === "crossSectionRacetrackTrailPhoto") {
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "#05070D" }}>
        <img src={staticFile("photos/ep-027/racetrack_2.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.14) saturate(0.82)", transform: `scale(${1.04 + Math.min(1, elapsed / 140) * 0.08})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(5,7,13,0.72) 0%, rgba(5,7,13,0.12) 28%, rgba(5,7,13,0.22) 64%, rgba(5,7,13,0.95) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(10, 12, 22, 0.90)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(248, 113, 113, 0.7)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          발자국 0개 · <span style={{ color: "#FCA5A5" }}>460m까지 이어진 끌린 자국</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionRacetrackMysteryAnim") {
    const creep = Math.min(1, elapsed / 110);
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "linear-gradient(180deg, #04060D 0%, #111827 100%)" }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <line x1={180} y1={1020} x2={180 + creep * 560} y2={880} stroke="#64748B" strokeWidth={12} strokeLinecap="round" strokeDasharray="16 12" />
          <g transform={`translate(${180 + creep * 560}, 880)`}>
            <polygon points="-45,-35 42,-48 56,28 -30,40" fill="#334155" stroke="#CBD5E1" strokeWidth={4} />
            <text x={0} y={-68} textAnchor="middle" fill="#FCA5A5" fontSize={34} fontWeight={900} fontFamily="Pretendard">320kg</text>
          </g>
          <text x={250} y={760} fontSize={64}>❓</text>
          <text x={780} y={1080} fontSize={64}>👣❌</text>
          <rect x={160} y={1200} width={760} height={86} rx={20} fill="rgba(10, 12, 22, 0.92)" stroke="#F87171" strokeWidth={2.5} />
          <text x={540} y={1254} textAnchor="middle" fill="#FECACA" fontSize={30} fontWeight={800} fontFamily="Pretendard">
            아무 흔적 없이 거대 바위가 사막을 이동
          </text>
        </svg>
        <div style={{ position: "absolute", left: 84, right: 84, top: 375, textAlign: "center" }}>
          <GlassPanel padding="16px 24px">
            <div style={{ fontSize: 38, fontWeight: 800, color: "#FCA5A5" }}>수십 년간 풀리지 않은 미스터리</div>
            <div style={{ fontSize: 27, fontWeight: 500, color: THEME_V2.ink, marginTop: 6 }}>2013년까지 아무도 움직임을 보지 못함</div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionRacetrackClosePhoto") {
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "#05070D" }}>
        <img src={staticFile("photos/ep-027/racetrack_3.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.14) saturate(0.82)", transform: `scale(${1.04 + Math.min(1, elapsed / 140) * 0.08})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(5,7,13,0.72) 0%, rgba(5,7,13,0.12) 28%, rgba(5,7,13,0.22) 64%, rgba(5,7,13,0.95) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(10, 12, 22, 0.90)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(125, 211, 252, 0.7)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          GPS 추적 결과 · <span style={{ color: "#7DD3FC" }}>얼음과 바람의 합작</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionRacetrackIceAnim") {
    const push = Math.min(1, elapsed / 110);
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "linear-gradient(180deg, #060B16 0%, #0F172A 100%)" }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <text x={200} y={840} fontSize={74}>💨</text>
          <g transform={`translate(${push * 260}, 0)`}>
            <rect x={260} y={960} width={440} height={30} rx={10} fill="#BAE6FD" opacity={0.55} stroke="#7DD3FC" strokeWidth={3} />
            <polygon points="480,870 570,860 584,960 470,960" fill="#475569" stroke="#CBD5E1" strokeWidth={4} />
          </g>
          <text x={540} y={760} textAnchor="middle" fontSize={64}>❄️</text>
          <rect x={160} y={1200} width={760} height={86} rx={20} fill="rgba(10, 16, 30, 0.92)" stroke="#7DD3FC" strokeWidth={2.5} />
          <text x={540} y={1254} textAnchor="middle" fill="#E0F2FE" fontSize={30} fontWeight={800} fontFamily="Pretendard">
            얇은 얼음판 + 약한 바람이 바위를 밀어냄
          </text>
        </svg>
        <div style={{ position: "absolute", left: 84, right: 84, top: 375, textAlign: "center" }}>
          <GlassPanel padding="16px 24px">
            <div style={{ fontSize: 38, fontWeight: 800, color: "#7DD3FC" }}>겨울밤 얼음판의 비밀</div>
            <div style={{ fontSize: 27, fontWeight: 500, color: THEME_V2.ink, marginTop: 6 }}>녹으며 부서진 얼음이 거대 바위를 운반</div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  // --- ep-028: Lake Natron (EERIE) ---
  if (kind === "crossSectionNatronBloodPhoto") {
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "#120408" }}>
        <img src={staticFile("photos/ep-028/natron_2.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.16) saturate(0.95)", transform: `scale(${1.04 + Math.min(1, elapsed / 140) * 0.08})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(18,4,8,0.72) 0%, rgba(18,4,8,0.12) 28%, rgba(18,4,8,0.22) 64%, rgba(18,4,8,0.95) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(26, 6, 12, 0.90)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(239, 68, 68, 0.75)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          최고 수온 60°C · <span style={{ color: "#FCA5A5" }}>강알칼리 붉은 호수</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionNatronAlkaliAnim") {
    const pulse = 1 + Math.sin(elapsed * 0.18) * 0.12;
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "linear-gradient(180deg, #16040A 0%, #3F0A14 100%)" }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <ellipse cx={540} cy={980} rx={380} ry={120} fill="#991B1B" opacity={0.55} stroke="#F87171" strokeWidth={4} />
          <g transform={`translate(540, 860) scale(${pulse})`}>
            <text x={0} y={0} textAnchor="middle" fontSize={92}>🧪</text>
            <text x={0} y={64} textAnchor="middle" fill="#FCA5A5" fontSize={36} fontWeight={900} fontFamily="Pretendard">pH 10.5 · 탄산나트륨</text>
          </g>
          <text x={240} y={1000} fontSize={68}>☠️</text>
          <text x={780} y={1000} fontSize={68}>🌡️</text>
          <rect x={160} y={1200} width={760} height={86} rx={20} fill="rgba(26, 6, 12, 0.92)" stroke="#EF4444" strokeWidth={2.5} />
          <text x={540} y={1254} textAnchor="middle" fill="#FECACA" fontSize={30} fontWeight={800} fontFamily="Pretendard">
            강한 알칼리성과 염분이 맹독성 환경 형성
          </text>
        </svg>
        <div style={{ position: "absolute", left: 84, right: 84, top: 375, textAlign: "center" }}>
          <GlassPanel padding="16px 24px">
            <div style={{ fontSize: 38, fontWeight: 800, color: "#FCA5A5" }}>생명이 접근하기 힘든 붉은 물</div>
            <div style={{ fontSize: 27, fontWeight: 500, color: THEME_V2.ink, marginTop: 6 }}>화산재에서 녹아 나온 고농도 탄산나트륨</div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionNatronCrustPhoto") {
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "#120408" }}>
        <img src={staticFile("photos/ep-028/natron_3.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.16) saturate(0.95)", transform: `scale(${1.04 + Math.min(1, elapsed / 140) * 0.08})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(18,4,8,0.72) 0%, rgba(18,4,8,0.12) 28%, rgba(18,4,8,0.22) 64%, rgba(18,4,8,0.95) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(26, 6, 12, 0.90)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(248, 113, 113, 0.75)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          유리 같은 수면 · <span style={{ color: "#FCA5A5" }}>석회화되는 미라 현상</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionNatronCalcifyAnim") {
    const turn = Math.min(1, elapsed / 95);
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "linear-gradient(180deg, #16040A 0%, #2D0B14 100%)" }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <ellipse cx={540} cy={1030} rx={360} ry={90} fill="#7F1D1D" stroke="#FCA5A5" strokeWidth={3} />
          <text x={320} y={880} fontSize={92}>🐦</text>
          <text x={540} y={880} textAnchor="middle" fill="#FCA5A5" fontSize={54} fontWeight={900}>→</text>
          <text x={710} y={880} fontSize={92} opacity={0.4 + turn * 0.6}>🗿</text>
          <rect x={160} y={1200} width={760} height={86} rx={20} fill="rgba(26, 6, 12, 0.92)" stroke="#FCA5A5" strokeWidth={2.5} />
          <text x={540} y={1254} textAnchor="middle" fill="#FECACA" fontSize={30} fontWeight={800} fontFamily="Pretendard">
            탄산나트륨이 부패를 막고 하얗게 석회화
          </text>
        </svg>
        <div style={{ position: "absolute", left: 84, right: 84, top: 375, textAlign: "center" }}>
          <GlassPanel padding="16px 24px">
            <div style={{ fontSize: 38, fontWeight: 800, color: "#FCA5A5" }}>메두사의 호수라 불리는 이유</div>
            <div style={{ fontSize: 27, fontWeight: 500, color: THEME_V2.ink, marginTop: 6 }}>수면 착시로 빠진 새들이 돌처럼 보존됨</div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  // --- ep-029: Crooked Forest Poland (EERIE) ---
  if (kind === "crossSectionCrookedRowPhoto") {
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "#050A08" }}>
        <img src={staticFile("photos/ep-029/crooked_2.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.14) saturate(0.75)", transform: `scale(${1.04 + Math.min(1, elapsed / 140) * 0.08})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(5,10,8,0.72) 0%, rgba(5,10,8,0.12) 28%, rgba(5,10,8,0.22) 64%, rgba(5,10,8,0.95) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(8, 16, 12, 0.90)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(110, 231, 183, 0.7)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          1930년 식재 · <span style={{ color: "#6EE7B7" }}>북쪽 90° 굴곡 소나무 400그루</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionCrookedBendAnim") {
    const grow = Math.min(1, elapsed / 95);
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "linear-gradient(180deg, #050B09 0%, #0F221A 100%)" }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <line x1={120} y1={1080} x2={960} y2={1080} stroke="#334155" strokeWidth={6} />
          {[260, 440, 620, 800].map((x, i) => (
            <g key={i} transform={`translate(${x}, 1080)`}>
              <path
                d={`M 0 0 Q 0 -70 70 -70 Q 95 -70 95 ${-70 - grow * 220}`}
                fill="none"
                stroke="#6EE7B7"
                strokeWidth={18}
                strokeLinecap="round"
              />
              <polygon points={`95,${-100 - grow * 220} 62,${-50 - grow * 220} 128,${-50 - grow * 220}`} fill="#10B981" opacity={grow} />
            </g>
          ))}
          <text x={540} y={700} textAnchor="middle" fill="#A7F3D0" fontSize={34} fontWeight={800} fontFamily="Pretendard">🧭 일제히 북쪽으로 90° 꺾임</text>
          <rect x={160} y={1200} width={760} height={86} rx={20} fill="rgba(8, 16, 12, 0.92)" stroke="#6EE7B7" strokeWidth={2.5} />
          <text x={540} y={1254} textAnchor="middle" fill="#D1FAE5" fontSize={30} fontWeight={800} fontFamily="Pretendard">
            땅 바로 위에서 꺾인 뒤 15m 높이로 직립
          </text>
        </svg>
        <div style={{ position: "absolute", left: 84, right: 84, top: 375, textAlign: "center" }}>
          <GlassPanel padding="16px 24px">
            <div style={{ fontSize: 38, fontWeight: 800, color: "#6EE7B7" }}>기이한 90도 굴곡 성장</div>
            <div style={{ fontSize: 27, fontWeight: 500, color: THEME_V2.ink, marginTop: 6 }}>모두 같은 시기에 똑같은 방향으로 휘어짐</div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionCrookedTrunkPhoto") {
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "#050A08" }}>
        <img src={staticFile("photos/ep-029/crooked_3.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.14) saturate(0.75)", transform: `scale(${1.04 + Math.min(1, elapsed / 140) * 0.08})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(5,10,8,0.72) 0%, rgba(5,10,8,0.12) 28%, rgba(5,10,8,0.22) 64%, rgba(5,10,8,0.95) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(8, 16, 12, 0.90)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(148, 163, 184, 0.7)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          경계선 밖 나무 · <span style={{ color: "#A7F3D0" }}>모두 곧게 자라 더욱 기이</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionCrookedMysteryAnim") {
    const pulse = 1 + Math.sin(elapsed * 0.18) * 0.08;
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "linear-gradient(180deg, #040807 0%, #111827 100%)" }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <g transform={`translate(340, 940) scale(${pulse})`}>
            <text x={0} y={0} textAnchor="middle" fontSize={88}>🪑</text>
            <text x={0} y={70} textAnchor="middle" fill="#A7F3D0" fontSize={30} fontWeight={800} fontFamily="Pretendard">가구·선박 목재설</text>
          </g>
          <g transform={`translate(740, 940) scale(${pulse})`}>
            <text x={0} y={0} textAnchor="middle" fontSize={88}>📜❌</text>
            <text x={0} y={70} textAnchor="middle" fill="#FCA5A5" fontSize={30} fontWeight={800} fontFamily="Pretendard">전쟁으로 기록 소실</text>
          </g>
          <rect x={160} y={1200} width={760} height={86} rx={20} fill="rgba(8, 16, 12, 0.92)" stroke="#6EE7B7" strokeWidth={2.5} />
          <text x={540} y={1254} textAnchor="middle" fill="#D1FAE5" fontSize={30} fontWeight={800} fontFamily="Pretendard">
            누가 왜 휘었는지 아직도 밝혀지지 않음
          </text>
        </svg>
        <div style={{ position: "absolute", left: 84, right: 84, top: 375, textAlign: "center" }}>
          <GlassPanel padding="16px 24px">
            <div style={{ fontSize: 38, fontWeight: 800, color: "#A7F3D0" }}>풀리지 않은 숲의 비밀</div>
            <div style={{ fontSize: 27, fontWeight: 500, color: THEME_V2.ink, marginTop: 6 }}>2차 세계대전 이후 증언이 끊긴 미스터리</div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionIjenCrater") {
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "#040D16" }}>
        <img src={staticFile("photos/ep-021/ijen_crater.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.04 + Math.min(1, elapsed / 140) * 0.08})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.08) 28%, rgba(4,13,22,0.16) 64%, rgba(4,13,22,0.92) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56, 211, 255, 0.65)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          지름 1km · <span style={{ color: THEME_V2.focus }}>에메랄드빛 산성 호수</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionIjenBlueFireAnim") {
    const flameH = 1 + Math.sin(elapsed * 0.25) * 0.12;
    const gasRise = (elapsed * 3) % 140;
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "linear-gradient(180deg, #030712 0%, #0B1120 62%, #1E293B 100%)" }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <path d="M 80 1280 L 340 860 L 740 860 L 1000 1280 Z" fill="#1E293B" stroke="#475569" strokeWidth={5} />
          <ellipse cx={540} cy={860} rx={200} ry={34} fill="#0F172A" stroke="#38D3FF" strokeWidth={3} />
          <g transform={`translate(540, 860) scale(1, ${flameH})`}>
            <path d="M -95 0 C -115 -140 -20 -200 -10 -330 C 45 -230 60 -150 95 0 Z" fill="#2563EB" opacity={0.85} />
            <path d="M -55 0 C -60 -100 0 -150 6 -250 C 42 -160 52 -90 55 0 Z" fill="#60A5FA" />
            <path d="M -25 0 C -20 -60 8 -90 12 -140 C 28 -90 30 -50 25 0 Z" fill="#E0F2FE" />
          </g>
          <text x={540} y={760 - gasRise * 0.6} textAnchor="middle" fill="#FACC15" fontSize={32} fontWeight={800} fontFamily="Pretendard">
            600°C 유황 가스 💨 + 산소 O₂
          </text>
          <text x={240} y={1140} fontSize={72}>🧍‍♂️</text>
          <text x={315} y={1140} fontSize={54}>📸</text>
          <text x={760} y={1140} fontSize={72}>🧍‍♀️</text>
          <rect x={160} y={1200} width={760} height={90} rx={20} fill="rgba(15, 23, 42, 0.88)" stroke="#38D3FF" strokeWidth={2.5} />
          <text x={540} y={1256} textAnchor="middle" fill="#BAE6FD" fontSize={30} fontWeight={800} fontFamily="Pretendard">
            용암이 아니라 유황 가스가 타는 푸른 불꽃!
          </text>
        </svg>
        <div style={{ position: "absolute", left: 84, right: 84, top: 375, textAlign: "center" }}>
          <GlassPanel padding="16px 24px">
            <div style={{ fontSize: 38, fontWeight: 800, color: "#38D3FF" }}>밤에만 보이는 푸른 불꽃의 비밀</div>
            <div style={{ fontSize: 27, fontWeight: 500, color: THEME_V2.ink, marginTop: 6 }}>고온 유황 가스가 공기와 만나 연소</div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionIjenMiner") {
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "#040D16" }}>
        <img src={staticFile("photos/ep-021/ijen_miner.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 25%", transform: `scale(${1.04 + Math.min(1, elapsed / 140) * 0.08})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.08) 28%, rgba(4,13,22,0.16) 64%, rgba(4,13,22,0.92) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.65)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          분화구 채굴 현장 · <span style={{ color: THEME_V2.titleAccent }}>맨손 유황 채취</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionIjenCarryAnim") {
    const climb = Math.min(1, Math.min(1, elapsed / 130) * 1.15);
    const mx = 220 + climb * 520;
    const my = 1140 - climb * 300;
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "linear-gradient(180deg, #071A2B 0%, #112A3E 100%)" }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <path d="M 80 1240 L 840 780 L 1000 780 L 1000 1280 L 80 1280 Z" fill="#334155" stroke="#64748B" strokeWidth={4} />
          <line x1={120} y1={1200} x2={820} y2={780} stroke="#FFD05A" strokeWidth={6} strokeDasharray="14 10" />
          <g transform={`translate(${mx}, ${my})`}>
            <text x={-40} y={-20} fontSize={86}>👷‍♂️</text>
            <rect x={-90} y={-85} width={52} height={42} rx={8} fill="#EAB308" stroke="#FEF08A" strokeWidth={3} />
            <rect x={42} y={-85} width={52} height={42} rx={8} fill="#EAB308" stroke="#FEF08A" strokeWidth={3} />
            <text x={0} y={-110} textAnchor="middle" fill="#FFD05A" fontSize={32} fontWeight={900} fontFamily="Pretendard">80kg+</text>
          </g>
          <rect x={160} y={1200} width={760} height={90} rx={20} fill="rgba(10, 22, 38, 0.90)" stroke="#FFD05A" strokeWidth={2.5} />
          <text x={540} y={1256} textAnchor="middle" fill="#FFFFFF" fontSize={30} fontWeight={800} fontFamily="Pretendard">
            성인 남성 몸무게 넘는 유황을 메고 분화구 등반
          </text>
        </svg>
        <div style={{ position: "absolute", left: 84, right: 84, top: 375, textAlign: "center" }}>
          <GlassPanel padding="16px 24px">
            <div style={{ fontSize: 38, fontWeight: 800, color: THEME_V2.titleAccent }}>80kg 유황 바구니 운반</div>
            <div style={{ fontSize: 27, fontWeight: 500, color: THEME_V2.ink, marginTop: 6 }}>가파른 화산 경사를 오르내리는 광부들</div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionNamibBenguelaAnim") {
    const flow = (elapsed * 6) % 160;
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "linear-gradient(180deg, #062840 0%, #0C4A6E 45%, #78350F 100%)" }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <rect x={60} y={620} width={420} height={520} rx={28} fill="#0369A1" fillOpacity={0.75} stroke="#38D3FF" strokeWidth={3} />
          <text x={270} y={690} textAnchor="middle" fill="#BAE6FD" fontSize={32} fontWeight={800} fontFamily="Pretendard">❄️ 차가운 벵겔라 해류</text>
          <path d={`M 270 ${1100 - flow * 0.5} L 270 ${760 - flow * 0.5}`} stroke="#7DD3FC" strokeWidth={12} strokeLinecap="round" strokeDasharray="24 18" />
          <text x={270} y={920} textAnchor="middle" fontSize={78}>🌊</text>
          <path d="M 520 1140 Q 720 680 1000 1140 Z" fill="#D97706" stroke="#FFD05A" strokeWidth={4} />
          <text x={760} y={820} textAnchor="middle" fontSize={78}>🏜️</text>
          <text x={760} y={910} textAnchor="middle" fill="#FEF3C7" fontSize={32} fontWeight={800} fontFamily="Pretendard">수분 증발 차단 → 사막화</text>
          <rect x={140} y={1195} width={800} height={90} rx={20} fill="rgba(10, 22, 38, 0.90)" stroke="#38D3FF" strokeWidth={2.5} />
          <text x={540} y={1251} textAnchor="middle" fill="#FFFFFF" fontSize={29} fontWeight={800} fontFamily="Pretendard">
            차가운 바다 + 뜨거운 육지가 만든 극적인 사막 해안
          </text>
        </svg>
        <div style={{ position: "absolute", left: 84, right: 84, top: 375, textAlign: "center" }}>
          <GlassPanel padding="16px 24px">
            <div style={{ fontSize: 38, fontWeight: 800, color: "#38D3FF" }}>한류가 만든 바다 옆 거대 사막</div>
            <div style={{ fontSize: 27, fontWeight: 500, color: THEME_V2.ink, marginTop: 6 }}>남극의 찬 바닷물이 비구름 형성을 억제</div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionNamibTide") {
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "#040D16" }}>
        <img src={staticFile("photos/ep-022/sandwich_harbour2.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.04 + Math.min(1, elapsed / 140) * 0.08})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.08) 28%, rgba(4,13,22,0.16) 64%, rgba(4,13,22,0.92) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56, 211, 255, 0.65)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          밀물 · <span style={{ color: THEME_V2.focus }}>모래 절벽 아래까지 파도</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionNamibFogAnim") {
    const dropY = (elapsed * 4) % 90;
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "linear-gradient(180deg, #0F172A 0%, #334155 48%, #92400E 100%)" }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <ellipse cx={360} cy={700} rx={220} ry={65} fill="#CBD5E1" fillOpacity={0.35} />
          <ellipse cx={680} cy={720} rx={240} ry={70} fill="#E2E8F0" fillOpacity={0.35} />
          <text x={540} y={715} textAnchor="middle" fill="#F8FAFC" fontSize={34} fontWeight={800} fontFamily="Pretendard">🌫️ 새벽 바다 안개 유입</text>
          <text x={420} y={780 + dropY} fontSize={44}>💧</text>
          <text x={620} y={810 + dropY} fontSize={44}>💧</text>
          <path d="M 100 1160 Q 540 960 980 1160 L 980 1280 L 100 1280 Z" fill="#B45309" stroke="#FBBF24" strokeWidth={4} />
          <text x={360} y={1085} fontSize={78}>🪲</text>
          <text x={680} y={1085} fontSize={78}>🌵</text>
          <rect x={160} y={1195} width={760} height={90} rx={20} fill="rgba(10, 22, 38, 0.90)" stroke="#FFD05A" strokeWidth={2.5} />
          <text x={540} y={1251} textAnchor="middle" fill="#FFD05A" fontSize={30} fontWeight={800} fontFamily="Pretendard">
            비 대신 안개 물방울을 모아 마시는 사막 생명체
          </text>
        </svg>
        <div style={{ position: "absolute", left: 84, right: 84, top: 375, textAlign: "center" }}>
          <GlassPanel padding="16px 24px">
            <div style={{ fontSize: 38, fontWeight: 800, color: THEME_V2.titleAccent }}>안개로 살아가는 사막 생태계</div>
            <div style={{ fontSize: 27, fontWeight: 500, color: THEME_V2.ink, marginTop: 6 }}>연간 강수량 극히 적은 해안 사막의 생존법</div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionUrosReedPhoto") {
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "#040D16" }}>
        <img src={staticFile("photos/ep-023/uros_village.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.04 + Math.min(1, elapsed / 140) * 0.08})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.08) 28%, rgba(4,13,22,0.16) 64%, rgba(4,13,22,0.92) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(255, 208, 90, 0.65)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          토토라 갈대 · <span style={{ color: THEME_V2.titleAccent }}>물 위에 띄운 인공 섬</span>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionUrosLayerAnim") {
    const addY = Math.sin(elapsed * 0.14) * 14;
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "linear-gradient(180deg, #062840 0%, #0369A1 55%, #0C4A6E 100%)" }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <rect x={180} y={980} width={720} height={95} rx={16} fill="#78350F" opacity={0.85} />
          <text x={540} y={1040} textAnchor="middle" fill="#FDE68A" fontSize={28} fontWeight={700} fontFamily="Pretendard">⬇️ 아래쪽: 물에 젖어 서서히 부식</text>
          <rect x={160} y={880} width={760} height={95} rx={16} fill="#B45309" stroke="#FBBF24" strokeWidth={3} />
          <rect x={190} y={785 + addY} width={700} height={85} rx={16} fill="#EAB308" stroke="#FEF08A" strokeWidth={3.5} />
          <text x={540} y={838 + addY} textAnchor="middle" fill="#0F172A" fontSize={30} fontWeight={900} fontFamily="Pretendard">⬆️ 위쪽: 몇 달마다 새 갈대 덧대기 🌿</text>
          <text x={320} y={755} fontSize={78}>🧍‍♂️</text>
          <text x={680} y={755} fontSize={78}>🧍‍♀️</text>
          <rect x={160} y={1155} width={760} height={90} rx={20} fill="rgba(10, 22, 38, 0.90)" stroke="#38D3FF" strokeWidth={2.5} />
          <text x={540} y={1211} textAnchor="middle" fill="#FFFFFF" fontSize={30} fontWeight={800} fontFamily="Pretendard">
            계속 위로 쌓아 올려 가라앉지 않는 부유 섬
          </text>
        </svg>
        <div style={{ position: "absolute", left: 84, right: 84, top: 375, textAlign: "center" }}>
          <GlassPanel padding="16px 24px">
            <div style={{ fontSize: 38, fontWeight: 800, color: THEME_V2.titleAccent }}>갈대 섬이 가라앉지 않는 원리</div>
            <div style={{ fontSize: 27, fontWeight: 500, color: THEME_V2.ink, marginTop: 6 }}>바닥이 썩는 만큼 위에 새 갈대를 반복 적층</div>
          </GlassPanel>
        </div>
      </div>
    );
  }

  if (kind === "crossSectionUrosBoatPhoto") {
    return (
      <div style={{ position: "absolute", inset: 0, opacity: fade, background: "#040D16" }}>
        <img src={staticFile("photos/ep-023/uros_boat.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.04 + Math.min(1, elapsed / 140) * 0.08})` }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,13,22,0.68) 0%, rgba(4,13,22,0.08) 28%, rgba(4,13,22,0.16) 64%, rgba(4,13,22,0.92) 100%)" }} />
        <div style={{ position: "absolute", left: "50%", bottom: 630, transform: "translateX(-50%)", padding: "12px 30px", borderRadius: 999, background: "rgba(6, 18, 32, 0.85)", backdropFilter: "blur(12px)", border: "1.5px solid rgba(56, 211, 255, 0.65)", fontSize: 30, fontWeight: 800, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          배부터 학교까지 · <span style={{ color: THEME_V2.focus }}>100% 갈대 마을</span>
        </div>
      </div>
    );
  }

  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        background: "linear-gradient(180deg, #062840 0%, #093D5E 36%, #3A4D58 36%, #24313A 100%)",
        opacity: fade,
      }}
    >
      <svg width={1080} height={1920} viewBox="0 0 1080 1920">
        <rect x={0} y={530} width={1080} height={160} fill="#0A486E" fillOpacity={0.7} />
        <line x1={0} y1={690} x2={1080} y2={690} stroke="#88B4C9" strokeWidth={4} />
        <text x={540} y={665} textAnchor="middle" fill="#A4DEFF" fontSize={30} fontWeight={600} fontFamily="Pretendard">
          도버 해협 해저면 (평균 약 40m 아래)
        </text>
        <g transform={`translate(240, 960) scale(${bore1Scale})`}>
          <circle r={92} fill="#0E2233" stroke={THEME_V2.route} strokeWidth={8} />
          <rect x={-36} y={-24} width={72} height={58} rx={12} fill="#4B9DEB" stroke="#FFF" strokeWidth={2.5} />
          <text x={0} y={138} textAnchor="middle" fill="#F7FAFF" fontSize={32} fontWeight={700} fontFamily="Pretendard">
            철도 터널 (7.6m)
          </text>
        </g>
        <g transform={`translate(540, 960) scale(${bore3Scale})`}>
          <circle r={62} fill="#0E2233" stroke={THEME_V2.neutral} strokeWidth={7} />
          <text x={0} y={10} textAnchor="middle" fill={THEME_V2.titleAccent} fontSize={28} fontWeight={800} fontFamily="Pretendard">
            대피·환기
          </text>
          <text x={0} y={115} textAnchor="middle" fill={THEME_V2.titleAccent} fontSize={30} fontWeight={700} fontFamily="Pretendard">
            서비스 터널 (4.8m)
          </text>
        </g>
        <g transform={`translate(840, 960) scale(${bore2Scale})`}>
          <circle r={92} fill="#0E2233" stroke={THEME_V2.route} strokeWidth={8} />
          <rect x={-36} y={-24} width={72} height={58} rx={12} fill="#4B9DEB" stroke="#FFF" strokeWidth={2.5} />
          <text x={0} y={138} textAnchor="middle" fill="#F7FAFF" fontSize={32} fontWeight={700} fontFamily="Pretendard">
            철도 터널 (7.6m)
          </text>
        </g>
      </svg>
      <div style={{ position: "absolute", left: 84, right: 84, top: 395, textAlign: "center" }}>
        <GlassPanel padding="16px 24px">
          <div style={{ fontSize: 38, fontWeight: 800, color: THEME_V2.titleAccent }}>
            {title ?? "해저 3중 터널 단면 구조"}
          </div>
          <div style={{ fontSize: 28, fontWeight: 500, color: THEME_V2.ink, marginTop: 6 }}>
            {subtitle ?? "Getlink · 영국 ORR 기준 · 개념도(비례 아님)"}
          </div>
        </GlassPanel>
      </div>
    </div>
  );
};
