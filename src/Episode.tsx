import React, { useMemo } from "react";
import { Audio, staticFile, useCurrentFrame } from "remotion";
import { EpisodeData, TimelineEvent } from "./schemas/episode";
import { LAYOUT, THEME_V2 } from "./theme/tokens";
import { getRasterAsset, loadRegionDataset, findFeatureById } from "./map/MapDataLoader";
import { createMapProjection, LonLat } from "./map/Projection";
import { evaluateCamera } from "./map/Camera";
import { ActiveBoundaryState, ActiveRegionState, RegionLayer } from "./marks/RegionLayer";
import { ActiveRouteState, RouteLayer } from "./marks/RouteLayer";
import { ActiveOverlayState, ActivePinState, ScreenOverlays } from "./marks/ScreenOverlays";
import { ClimateParticlesLayer } from "./marks/ClimateParticles";
import { CrossSectionScene } from "./graphics/CrossSection";
import { HookTitle } from "./graphics/HookTitle";
import { MapHookVisual } from "./graphics/MapHookVisual";
import { Captions } from "./captions/Captions";
import { routeProgress } from "./motion/presets";

interface ReducedState {
  activeRegions: ActiveRegionState[];
  activeBoundaries: ActiveBoundaryState[];
  activeRoutes: ActiveRouteState[];
  activePins: ActivePinState[];
  activeOverlays: ActiveOverlayState[];
  activeCut: {
    sceneKind: "crossSectionTunnel" | "crossSectionShuttle" | "crossSectionHeating" | "crossSectionCapeHorn" | "crossSectionPanamaTerrain" | "crossSectionPanamaLocks" | "crossSectionDiomedeIslands" | "crossSectionDiomedeTime" | "crossSectionDiomedeIce" | "crossSectionPheasantPhoto" | "crossSectionPheasantCalendar" | "crossSectionPheasantTreaty" | "crossSectionPheasantCloseup" | "crossSectionNemoIsland" | "crossSectionNemoISS" | "crossSectionNemoCemetery" | "crossSectionNemoHistory" | "crossSectionSvalbardTown" | "crossSectionSvalbardPermafrost" | "crossSectionSvalbardRules" | "crossSectionSvalbardSeedVault" | "crossSectionBirTawilSat" | "crossSectionBirTawilBorderAnim" | "crossSectionBirTawilDualPhoto" | "crossSectionBirTawilTugAnim" | "crossSectionBirTawilFlagAnim" | "crossSectionBaarleDoorPhoto" | "crossSectionBaarlePuzzleAnim" | "crossSectionBaarleFrontDoorAnim" | "crossSectionBaarleCovidPhoto" | "crossSectionBaarleTwoNumbers" | "crossSectionRichatISS" | "crossSectionRichatSeoulCompare" | "crossSectionRichatMeteorDebunk" | "crossSectionRichatDomeAnim" | "crossSectionRichatGround" | "crossSectionRichatLandmark" | "crossSectionSocotraAlien" | "crossSectionSocotraBlood" | "crossSectionSocotraDriftAnim" | "crossSectionSocotraEndemic" | "crossSectionSocotraUnesco" | "crossSectionCatatumboStorm" | "crossSectionCatatumboThermalAnim" | "crossSectionCatatumboSat" | "crossSectionCatatumboBeaconAnim" | "crossSectionCatatumboVillage" | "crossSectionDarvazaAerial" | "crossSectionDarvazaCollapseAnim" | "crossSectionDarvazaFlames" | "crossSectionDarvazaThermalAnim" | "crossSectionDarvazaNight" | "crossSectionGibraltarRoad" | "crossSectionGibraltarBarrierAnim" | "crossSectionGibraltarBay" | "crossSectionGibraltarTunnelAnim" | "crossSectionGibraltarWalk" | "crossSectionOrkneyIslander" | "crossSectionOrkneyCompareAnim" | "crossSectionOrkneyRunway" | "crossSectionOrkneyCommuteAnim" | "crossSectionOrkneyRecord" | "crossSectionUyuniSize" | "crossSectionUyuniFormationAnim" | "crossSectionUyuniMirror" | "crossSectionUyuniDryHex" | "crossSectionUyuniLithiumAnim" | "crossSectionSilfraPlatesAnim" | "crossSectionSilfraDriftAnim" | "crossSectionSilfraClearWater" | "crossSectionSilfraTempAnim" | "crossSectionSilfraLagoon" | "crossSectionDeadSeaDepthAnim" | "crossSectionDeadSeaSalinityAnim" | "crossSectionDeadSeaFloat" | "crossSectionDeadSeaSaltPillar" | "crossSectionDeadSeaShrinkAnim" | "crossSectionWhittierStorm" | "crossSectionWhittierTowerAnim" | "crossSectionWhittierTunnel" | "crossSectionWhittierScheduleAnim" | "crossSectionSetenilErosionAnim" | "crossSectionSetenilCaveHouseAnim" | "crossSectionSetenilCafe" | "crossSectionSetenilVillage" | "crossSectionGuoliangStairs" | "crossSectionGuoliangChiselAnim" | "crossSectionGuoliangWindows" | "crossSectionGuoliangTourism" | "crossSectionIjenCrater" | "crossSectionIjenBlueFireAnim" | "crossSectionIjenMiner" | "crossSectionIjenCarryAnim" | "crossSectionNamibBenguelaAnim" | "crossSectionNamibTide" | "crossSectionNamibFogAnim" | "crossSectionUrosReedPhoto" | "crossSectionUrosLayerAnim" | "crossSectionUrosBoatPhoto"
    | "crossSectionRetbaPinkPhoto" | "crossSectionRetbaAlgaeAnim" | "crossSectionRetbaSaltPhoto" | "crossSectionRetbaButterAnim"
    | "crossSectionLencoisAerialPhoto" | "crossSectionLencoisRockAnim" | "crossSectionLencoisLagoonPhoto" | "crossSectionLencoisFishAnim"
    | "crossSectionDallolPoolPhoto" | "crossSectionDallolAcidAnim" | "crossSectionDallolSaltPhoto" | "crossSectionDallolHeatAnim"
    | "crossSectionRacetrackTrailPhoto" | "crossSectionRacetrackMysteryAnim" | "crossSectionRacetrackClosePhoto" | "crossSectionRacetrackIceAnim"
    | "crossSectionNatronBloodPhoto" | "crossSectionNatronAlkaliAnim" | "crossSectionNatronCrustPhoto" | "crossSectionNatronCalcifyAnim"
    | "crossSectionCrookedRowPhoto" | "crossSectionCrookedBendAnim" | "crossSectionCrookedTrunkPhoto" | "crossSectionCrookedMysteryAnim";
    elapsed: number;
    title?: string;
    subtitle?: string;
  } | null;
}

function reduceTimeline(events: TimelineEvent[], frame: number): ReducedState {
  const regions = new Map<string, ActiveRegionState>();
  const boundaries = new Map<string, ActiveBoundaryState>();
  const routes = new Map<string, ActiveRouteState>();
  const pins = new Map<string, ActivePinState>();
  const overlays = new Map<string, ActiveOverlayState>();
  let activeCut: ReducedState["activeCut"] = null;

  const sorted = [...events].filter((e) => e.at <= frame).sort((a, b) => a.at - b.at);

  for (const ev of sorted) {
    const elapsed = frame - ev.at;
    switch (ev.type) {
      case "region.set": {
        const p = Math.min(1, elapsed / Math.max(1, ev.duration));
        regions.set(ev.target, {
          id: ev.target,
          opacity: ev.opacity * p,
          glow: Boolean(ev.glow),
        });
        break;
      }
      case "region.clear": {
        const prev = regions.get(ev.target);
        if (prev) {
          const p = Math.min(1, elapsed / Math.max(1, ev.duration));
          const nextOp = prev.opacity * (1 - p);
          if (nextOp <= 0.01) regions.delete(ev.target);
          else regions.set(ev.target, { ...prev, opacity: nextOp });
        }
        break;
      }
      case "boundary.draw": {
        boundaries.set(ev.target, {
          id: ev.target,
          progress: routeProgress(elapsed, ev.duration),
        });
        break;
      }
      case "pin.show": {
        pins.set(ev.target, { id: ev.target, elapsed, opacity: 1 });
        break;
      }
      case "pin.hide": {
        const prev = pins.get(ev.target);
        if (prev) {
          const p = Math.min(1, elapsed / Math.max(1, ev.duration));
          if (p >= 1) pins.delete(ev.target);
          else pins.set(ev.target, { ...prev, opacity: 1 - p });
        }
        break;
      }
      case "route.draw": {
        routes.set(ev.target, {
          id: ev.target,
          progress: routeProgress(elapsed, ev.duration),
          opacity: 1,
        });
        break;
      }
      case "route.hide": {
        const prev = routes.get(ev.target);
        if (prev) {
          const p = Math.min(1, elapsed / Math.max(1, ev.duration));
          if (p >= 1) routes.delete(ev.target);
          else routes.set(ev.target, { ...prev, opacity: 1 - p });
        }
        break;
      }
      case "overlay.show": {
        overlays.set(ev.target, { id: ev.target, elapsed, opacity: 1 });
        break;
      }
      case "overlay.hide": {
        const prev = overlays.get(ev.target);
        if (prev) {
          const p = Math.min(1, elapsed / Math.max(1, ev.duration));
          if (p >= 1) overlays.delete(ev.target);
          else overlays.set(ev.target, { ...prev, opacity: 1 - p });
        }
        break;
      }
      case "scene.cut": {
        if (elapsed < ev.duration) {
          activeCut = {
            sceneKind: ev.sceneKind,
            elapsed,
            title: ev.title,
            subtitle: ev.subtitle,
          };
        } else {
          activeCut = null;
        }
        break;
      }
      case "map.restore": {
        activeCut = null;
        break;
      }
    }
  }

  return {
    activeRegions: Array.from(regions.values()),
    activeBoundaries: Array.from(boundaries.values()),
    activeRoutes: Array.from(routes.values()),
    activePins: Array.from(pins.values()),
    activeOverlays: Array.from(overlays.values()),
    activeCut,
  };
}

export const EpisodeComposition: React.FC<{ episode: EpisodeData }> = ({ episode }) => {
  const frame = useCurrentFrame();

  // Collect all timeline events (top-level + beat-level)
  const allEvents = useMemo(() => {
    const merged: TimelineEvent[] = [...episode.events];
    for (const beat of episode.beats) {
      merged.push(...beat.events);
    }
    return merged;
  }, [episode]);

  const mapGroup = episode.mapGroups[0];
  const dataset = useMemo(() => loadRegionDataset(mapGroup.regionDatasetId), [mapGroup.regionDatasetId]);
  const rasterMeta = useMemo(() => getRasterAsset(mapGroup.rasterAssetId), [mapGroup.rasterAssetId]);

  const proj = useMemo(() => {
    if (mapGroup.fitBounds) {
      return createMapProjection({ fitBounds: mapGroup.fitBounds as [LonLat, LonLat], rotateLon: mapGroup.rotateLon });
    }
    if (mapGroup.fitFeatureIds && mapGroup.fitFeatureIds.length > 0) {
      const feats = mapGroup.fitFeatureIds
        .map((id) => findFeatureById(dataset, id))
        .filter((f): f is NonNullable<typeof f> => Boolean(f));
      if (feats.length > 0) {
        return createMapProjection({
          fitObject: { type: "FeatureCollection", features: feats },
        });
      }
    }
    return createMapProjection({ fitObject: dataset });
  }, [dataset, mapGroup]);

  const worldRasterMeta = useMemo(() => getRasterAsset("earth-relief-v1"), []);
  const worldRasterRect = useMemo(
    () => proj.projectRasterBounds(worldRasterMeta.bounds),
    [proj, worldRasterMeta]
  );
  const rasterRect = useMemo(
    () => proj.projectRasterBounds(rasterMeta.bounds),
    [proj, rasterMeta]
  );

  const camera = evaluateCamera(episode.cameraKeyframes, episode.entities, proj, frame);
  const state = reduceTimeline(allEvents, frame);

  const activeHook = episode.hookTitles.find((h) => frame >= h.from && frame < h.to);
  const activeCaption = episode.captions.find((c) => frame >= c.from && frame < c.to);

  // World-to-screen SVG transform: translate(viewportCenter) scale(zoom) translate(-centerWorld)
  const worldTransform = `translate(${camera.viewportCenter[0]}, ${camera.viewportCenter[1]}) scale(${camera.zoom}) translate(${-camera.centerWorld[0]}, ${-camera.centerWorld[1]})`;

  return (
    <div
      style={{
        width: LAYOUT.width,
        height: LAYOUT.height,
        backgroundColor: THEME_V2.oceanDeep,
        position: "relative",
        overflow: "hidden",
        fontFamily: "'Pretendard', sans-serif",
      }}
    >
      {/* Local Pretendard @font-face declarations */}
      <style>{`
        @font-face {
          font-family: 'Pretendard';
          src: url('${staticFile("fonts/Pretendard-Medium.woff2")}') format('woff2');
          font-weight: 500;
          font-style: normal;
        }
        @font-face {
          font-family: 'Pretendard';
          src: url('${staticFile("fonts/Pretendard-SemiBold.woff2")}') format('woff2');
          font-weight: 600;
          font-style: normal;
        }
        @font-face {
          font-family: 'Pretendard';
          src: url('${staticFile("fonts/Pretendard-Bold.woff2")}') format('woff2');
          font-weight: 700;
          font-style: normal;
        }
        @font-face {
          font-family: 'Pretendard';
          src: url('${staticFile("fonts/Pretendard-ExtraBold.woff2")}') format('woff2');
          font-weight: 800;
          font-style: normal;
        }
      `}</style>

      {/* Audio narration */}
      {episode.audio.voice && <Audio src={staticFile(episode.audio.voice)} />}

      {/* LayerStack: Map World SVG (00..48) */}
      <svg
        width={LAYOUT.width}
        height={LAYOUT.height}
        viewBox={`0 0 ${LAYOUT.width} ${LAYOUT.height}`}
        style={{ position: "absolute", inset: 0, filter: episode.mood === "eerie" ? "brightness(0.60) contrast(1.26) saturate(0.42) hue-rotate(-14deg)" : undefined }}
      >
        <rect width={LAYOUT.width} height={LAYOUT.height} fill={THEME_V2.oceanDeep} />
        <g transform={worldTransform}>
                    {/* 10: Georeferenced satellite/relief raster (world base + regional high-res) */}
          {!mapGroup.rotateLon && rasterMeta.id !== "earth-relief-nemo-v1" && rasterMeta.id !== "earth-relief-svalbard-v1" && rasterMeta.id !== "earth-relief-birtawil-v1" && rasterMeta.id !== "earth-relief-baarle-v1" && rasterMeta.id !== "earth-relief-richat-v1" && rasterMeta.id !== "earth-relief-socotra-v1" && rasterMeta.id !== "earth-relief-catatumbo-v1" && rasterMeta.id !== "earth-relief-darvaza-v1" && rasterMeta.id !== "earth-relief-gibraltar-v1" && (
            <image
              href={staticFile(worldRasterMeta.path.replace(/^\//, ""))}
              x={worldRasterRect.x}
              y={worldRasterRect.y}
              width={worldRasterRect.width}
              height={worldRasterRect.height}
              preserveAspectRatio="none"
            />
          )}
          {rasterMeta.id !== "earth-relief-v1" && (
            <image
              href={staticFile(rasterMeta.path.replace(/^\//, ""))}
              x={rasterRect.x}
              y={rasterRect.y}
              width={rasterRect.width}
              height={rasterRect.height}
              preserveAspectRatio="none"
            />
          )}

          {/* 20..35: Region highlights, borders & boundaries */}
          <RegionLayer
            dataset={dataset}
            regions={episode.regions}
            activeRegions={state.activeRegions}
            boundaries={episode.boundaries}
            activeBoundaries={state.activeBoundaries}
            proj={proj}
            zoom={camera.zoom}
          />

          {/* 48: Clipped climate particles */}
          {state.activeOverlays.map((ao) => {
            const ov = episode.overlays.find((o) => o.id === ao.id);
            if (!ov || ov.kind !== "climateParticles") return null;
            const reg = episode.regions.find((r) => r.id === ov.regionId);
            if (!reg) return null;
            return (
              <ClimateParticlesLayer
                key={ov.id}
                dataset={dataset}
                region={reg}
                mode={ov.mode}
                count={ov.count}
                seed={ov.seed}
                proj={proj}
                zoom={camera.zoom}
                frame={frame}
                opacity={ao.opacity}
              />
            );
          })}

          {/* 40: Routes & arrows */}
          <RouteLayer
            routes={episode.routes}
            activeRoutes={state.activeRoutes}
            entities={episode.entities}
            proj={proj}
            zoom={camera.zoom}
          />
        </g>
      </svg>

      {/* Subtle edge vignette or eerie dark mystery fog/vignette */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background:
            episode.mood === "eerie"
              ? "radial-gradient(circle at 50% 44%, rgba(6, 12, 24, 0.12) 32%, rgba(2, 4, 10, 0.74) 100%)"
              : "radial-gradient(circle at 50% 45%, transparent 55%, rgba(2, 14, 24, 0.25) 100%)",
          pointerEvents: "none",
        }}
      />
      {episode.mood === "eerie" && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: `linear-gradient(${105 + Math.sin(frame * 0.015) * 12}deg, rgba(16, 40, 56, 0.24) 0%, transparent 45%, rgba(32, 10, 22, 0.28) 100%)`,
            opacity: 0.75 + Math.sin(frame * 0.04) * 0.15,
            pointerEvents: "none",
          }}
        />
      )}

      {/* 50..60: Screen-space markers, flags, HoloIcons, GlassPanels */}
      {!state.activeCut && (
        <ScreenOverlays
          entities={episode.entities}
          activePins={state.activePins}
          overlays={episode.overlays}
          activeOverlays={state.activeOverlays}
          proj={proj}
          camera={camera}
        />
      )}

      {/* 65: Map opening hook collage & animated emoji effects */}
      {!state.activeCut && episode.hookVisual && frame >= (episode.hookVisual.fromFrame ?? 0) && frame < episode.hookVisual.untilFrame && (
        <MapHookVisual config={episode.hookVisual} />
      )}

      {/* 70: Explanatory cross-section cut */}
      {state.activeCut && (
        <CrossSectionScene
          kind={state.activeCut.sceneKind}
          elapsed={state.activeCut.elapsed}
          title={state.activeCut.title}
          subtitle={state.activeCut.subtitle}
        />
      )}

      {/* 80: HookTitle & Captions */}
      {activeHook && (
        <HookTitle
          lines={activeHook.lines}
          highlight={activeHook.highlight}
          tag={activeHook.tag}
        />
      )}
      {activeCaption && (
        <Captions text={activeCaption.text} highlight={activeCaption.highlight} />
      )}

      {/* 90: Source / DEMO tag */}
      {(episode.isDemo || episode.sourceTag) && (
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            top: 1540,
            display: "flex",
            justifyContent: "center",
            pointerEvents: "none",
          }}
        >
          <div
            style={{
              fontSize: 24,
              fontWeight: 600,
              color: episode.isDemo ? THEME_V2.titleAccent : THEME_V2.mutedInk,
              backgroundColor: "rgba(4, 20, 34, 0.72)",
              padding: "4px 14px",
              borderRadius: 8,
            }}
          >
            {episode.isDemo ? "DEMO · 기능 검증용 (비사실 테스트)" : episode.sourceTag}
          </div>
        </div>
      )}
    </div>
  );
};
