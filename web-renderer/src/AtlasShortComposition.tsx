import React, { useEffect, useMemo, useRef, useState } from "react";
import maplibregl from "maplibre-gl";
import {
  AbsoluteFill,
  continueRender,
  delayRender,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import type { AtlasTimeline, CameraSample } from "./types";

const TILE_URLS: Record<string, string> = {
  s2: "https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2024_3857/default/GoogleMapsCompatible/{z}/{y}/{x}.jpg",
  nasa: "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_ShadedRelief_Bathymetry/default/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpg",
  viirs:
    "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_Black_Marble/default/2016-01-01/GoogleMapsCompatible_Level8/{z}/{y}/{x}.png",
};

const TERRARIUM_DEM_URL = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png";
const OPENFREEMAP_VECTOR_URL = "https://tiles.openfreemap.org/planet";

function isImageSrc(src: string): boolean {
  return /^(https?:\/\/|data:|\/|\.\.?\/|assets\/)/i.test(src) || /\.(png|jpe?g|svg|webp)$/i.test(src);
}

function sampleCamera(samples: CameraSample[], t: number): CameraSample {
  if (!samples.length) {
    return { t, lon: 127.8, lat: 36.2, width_deg: 20, zoom: 5, pitch: 24, bearing: 0 };
  }
  if (t <= samples[0].t) return samples[0];
  const last = samples[samples.length - 1];
  if (t >= last.t) return last;

  let lo = 0;
  let hi = samples.length - 1;
  while (lo + 1 < hi) {
    const mid = (lo + hi) >> 1;
    if (samples[mid].t <= t) lo = mid;
    else hi = mid;
  }
  const a = samples[lo];
  const b = samples[hi];
  const span = Math.max(1e-5, b.t - a.t);
  const u = (t - a.t) / span;
  return {
    t,
    lon: a.lon + (b.lon - a.lon) * u,
    lat: a.lat + (b.lat - a.lat) * u,
    width_deg: a.width_deg + (b.width_deg - a.width_deg) * u,
    zoom: a.zoom + (b.zoom - a.zoom) * u,
    pitch: a.pitch + (b.pitch - a.pitch) * u,
    bearing: a.bearing + (b.bearing - a.bearing) * u,
  };
}

function renderHighlightedWords(text: string, highlights: Record<string, string>): React.ReactNode {
  const entries = Object.entries(highlights || {});
  if (!entries.length) return text;
  const tokens = text.split(/(\s+)/);
  return tokens.map((tok, i) => {
    if (!tok.trim()) return <React.Fragment key={i}>{tok}</React.Fragment>;
    let color: string | undefined;
    for (const [kw, hex] of entries) {
      if (kw && tok.includes(kw)) {
        color = hex;
        break;
      }
    }
    return color ? (
      <span key={i} style={{ color }}>
        {tok}
      </span>
    ) : (
      <React.Fragment key={i}>{tok}</React.Fragment>
    );
  });
}

export const AtlasShortComposition: React.FC<{ timeline: AtlasTimeline }> = ({ timeline }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const t = frame / fps;

  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const [mapReady, setMapReady] = useState(false);
  const [projectedPins, setProjectedPins] = useState<Array<{ x: number; y: number; visible: boolean }>>([]);
  const [projectedBuildings, setProjectedBuildings] = useState<Array<{ x: number; y: number; visible: boolean }>>([]);
  const [projectedCallouts, setProjectedCallouts] = useState<Array<{ x: number; y: number }>>([]);

  const cam = useMemo(() => sampleCamera(timeline.camera_samples, t), [timeline.camera_samples, t]);
  const buildingsList = timeline.buildings ?? [];
  const enableTerrain = timeline.terrain_3d !== false;
  const enableBuildings3d = timeline.buildings_3d !== false;
  const enableGlobe = Boolean(timeline.globe_3d);

  // Initialize MapLibre GL JS once with 2024 EOX tiles, 3D Terrarium DEM terrain & OpenFreeMap 3D buildings
  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;
    const handle = delayRender("init-maplibre");
    let settled = false;
    const finishInit = () => {
      if (settled) return;
      settled = true;
      window.clearTimeout(initTimer);
      continueRender(handle);
    };
    const initTimer = window.setTimeout(() => {
      setMapReady(true);
      finishInit();
    }, 6000);

    const tileUrl = TILE_URLS[timeline.tile_provider] ?? TILE_URLS.s2;
    const sources: Record<string, maplibregl.SourceSpecification> = {
      satellite: {
        type: "raster",
        tiles: [tileUrl],
        tileSize: 256,
        maxzoom: timeline.tile_provider === "s2" ? 13 : 8,
      },
    };
    if (enableTerrain) {
      sources["terrain-dem"] = {
        type: "raster-dem",
        tiles: [TERRARIUM_DEM_URL],
        tileSize: 256,
        encoding: "terrarium",
        maxzoom: 12,
      };
    }
    if (enableBuildings3d) {
      sources["openfreemap"] = {
        type: "vector",
        url: OPENFREEMAP_VECTOR_URL,
      };
    }

    const layers: maplibregl.LayerSpecification[] = [
      {
        id: "satellite-layer",
        type: "raster",
        source: "satellite",
        paint: { "raster-brightness-max": 0.92, "raster-contrast": 0.08 },
      },
    ];
    if (enableBuildings3d) {
      layers.push({
        id: "3d-buildings",
        source: "openfreemap",
        "source-layer": "building",
        type: "fill-extrusion",
        minzoom: 12.5,
        paint: {
          "fill-extrusion-color": "#d9e1ec",
          "fill-extrusion-height": ["coalesce", ["get", "render_height"], 18],
          "fill-extrusion-base": ["coalesce", ["get", "render_min_height"], 0],
          "fill-extrusion-opacity": 0.78,
        },
      });
    }

    const map = new maplibregl.Map({
      container: containerRef.current,
      interactive: false,
      attributionControl: false,
      preserveDrawingBuffer: true,
      fadeDuration: 0,
      center: [cam.lon, cam.lat],
      zoom: cam.zoom,
      pitch: cam.pitch,
      bearing: cam.bearing,
      style: {
        version: 8,
        sources,
        layers,
        ...(enableTerrain ? { terrain: { source: "terrain-dem", exaggeration: 1.35 } } : {}),
      },
    });

    const onLoad = () => {
      if (enableGlobe) {
        // Optional MapLibre v5+ globe projection guard (no-op on v4.x so typecheck & runtime stay safe)
        const maybeGlobe = map as unknown as { setProjection?: (p: { type: string }) => void };
        maybeGlobe.setProjection?.({ type: "globe" });
      }
      mapRef.current = map;
      setMapReady(true);
      finishInit();
    };
    map.once("load", onLoad);

    return () => {
      window.clearTimeout(initTimer);
      map.off("load", onLoad);
      finishInit();
      map.remove();
      mapRef.current = null;
    };
  }, [timeline.tile_provider, enableTerrain, enableBuildings3d, enableGlobe]);

  // Deterministically move camera + project world pins, buildings & callouts with 4s timeout & cleanup
  useEffect(() => {
    const map = mapRef.current;
    if (!mapReady || !map) return;
    const handle = delayRender(`frame-${frame}`);
    let settled = false;

    const finish = () => {
      if (settled) return;
      settled = true;
      window.clearTimeout(timer);
      map.off("idle", finish);
      setProjectedPins(
        timeline.world_pins.map((pin) => {
          const pt = map.project([pin.lon, pin.lat]);
          const visible = pt.x >= -240 && pt.x <= width + 240 && pt.y >= -240 && pt.y <= height + 240;
          return { x: pt.x, y: pt.y, visible };
        })
      );
      setProjectedBuildings(
        buildingsList.map((b) => {
          const pt = map.project([b.lon, b.lat]);
          const visible = pt.x >= -320 && pt.x <= width + 320 && pt.y >= -320 && pt.y <= height + 320;
          return { x: pt.x + (b.dx ?? 0), y: pt.y + (b.dy ?? 0), visible };
        })
      );
      setProjectedCallouts(
        timeline.callouts.map((co) => {
          const pt = map.project([co.lon, co.lat]);
          return { x: pt.x, y: pt.y };
        })
      );
      continueRender(handle);
    };

    const timer = window.setTimeout(finish, 4000);

    map.jumpTo({
      center: [cam.lon, cam.lat],
      zoom: cam.zoom,
      pitch: cam.pitch,
      bearing: cam.bearing,
    });

    if (map.isStyleLoaded() && map.areTilesLoaded()) {
      finish();
    } else {
      map.once("idle", finish);
    }

    return () => {
      window.clearTimeout(timer);
      map.off("idle", finish);
      if (!settled) {
        settled = true;
        continueRender(handle);
      }
    };
  }, [frame, mapReady, cam.lon, cam.lat, cam.zoom, cam.pitch, cam.bearing]);

  const activeSub = timeline.subtitles.find((s) => t >= s.start && t <= s.end);
  const isHook = t >= timeline.hook.start && t <= timeline.hook.end;
  const hookScale = spring({ frame, fps, config: { damping: 14, stiffness: 180 } });

  const activeCloud = timeline.transitions.find((tr) => tr.kind === "cloud_wipe" && t >= tr.start && t <= tr.end);
  const cloudP = activeCloud ? (t - activeCloud.start) / Math.max(0.05, activeCloud.end - activeCloud.start) : 0;

  const activeVhs = timeline.transitions.find((tr) => tr.kind === "vhs_ff" && t >= tr.start && t <= tr.end);
  const vhsP = activeVhs ? (t - activeVhs.start) / Math.max(0.05, activeVhs.end - activeVhs.start) : 0;

  const activeMemes = (timeline.memes ?? []).filter((m) => t >= m.at && t <= m.at + m.duration);

  return (
    <AbsoluteFill style={{ backgroundColor: "#07101C", fontFamily: "'Gmarket Sans', 'Noto Sans KR', sans-serif" }}>
      {/* Layer 1: Native WebGL 3D Terrain / 3D Buildings MapLibre Canvas */}
      <div ref={containerRef} style={{ position: "absolute", inset: 0 }} />

      {/* Subtle editorial vignette */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          pointerEvents: "none",
          background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 48%, rgba(4,8,16,0.58) 100%)",
        }}
      />

      {/* Layer 2A: Geographically Anchored 2.8D Real Building Cutouts (glow-free matte shadow) */}
      {buildingsList.map((b, idx) => {
        if (t < b.t_start || (b.t_end != null && t > b.t_end)) return null;
        const proj = projectedBuildings[idx];
        if (!proj || !proj.visible) return null;
        const localFrame = Math.max(0, Math.round((t - b.t_start) * fps));
        const rise = spring({ frame: localFrame, fps, config: { damping: 14, stiffness: 190 } });
        return (
          <div
            key={`${b.src}-${idx}`}
            style={{
              position: "absolute",
              left: proj.x,
              top: proj.y,
              transform: `translate(-50%, -100%) scaleY(${rise})`,
              transformOrigin: "bottom center",
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              pointerEvents: "none",
            }}
          >
            {isImageSrc(b.src) ? (
              <img
                src={b.src}
                alt={b.title || "building"}
                style={{
                  height: b.height_px,
                  width: "auto",
                  objectFit: "contain",
                  filter: "drop-shadow(0 12px 18px rgba(4,8,16,0.62))",
                }}
              />
            ) : null}
            {b.title && (
              <div
                style={{
                  marginTop: 8,
                  background: "rgba(15, 22, 34, 0.90)",
                  borderLeft: `5px solid ${b.accent || "#E2C275"}`,
                  borderRadius: 10,
                  padding: "8px 16px",
                  color: "#F8F6F0",
                  fontSize: 22,
                  fontWeight: 800,
                  whiteSpace: "nowrap",
                  boxShadow: "0 6px 14px rgba(0,0,0,0.45)",
                }}
              >
                {b.title}
                {b.subtitle ? (
                  <div style={{ fontSize: 16, fontWeight: 500, color: "#D6E0EC", marginTop: 2 }}>{b.subtitle}</div>
                ) : null}
              </div>
            )}
          </div>
        );
      })}

      {/* Layer 2B: World-Space Anchored Stickers & Brand Logos (`pin.src` image + fallback) */}
      {timeline.world_pins.map((pin, idx) => {
        if (t < pin.appear_t || (pin.disappear_t != null && t > pin.disappear_t)) return null;
        const proj = projectedPins[idx];
        if (!proj || !proj.visible) return null;
        const localFrame = Math.max(0, Math.round((t - pin.appear_t) * fps));
        const sc = spring({ frame: localFrame, fps, config: { damping: 12, stiffness: 210 } });
        return (
          <div
            key={`${pin.src}-${idx}`}
            style={{
              position: "absolute",
              left: proj.x,
              top: proj.y,
              transform: `translate(-50%, -50%) scale(${sc})`,
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              pointerEvents: "none",
            }}
          >
            <div
              style={{
                width: pin.base_px,
                height: pin.base_px,
                borderRadius: 24,
                background: "#FFFFFF",
                border: "5px solid #141821",
                boxShadow: "0 12px 28px rgba(4,8,16,0.52)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                overflow: "hidden",
                padding: 8,
              }}
            >
              {isImageSrc(pin.src) ? (
                <img
                  src={pin.src}
                  alt={pin.label || "pin"}
                  style={{ width: "100%", height: "100%", objectFit: "contain" }}
                />
              ) : (
                <span style={{ fontWeight: 800, fontSize: 22, color: "#141821", textAlign: "center" }}>
                  {pin.label || pin.src}
                </span>
              )}
            </div>
            {pin.label && isImageSrc(pin.src) && (
              <div
                style={{
                  marginTop: 6,
                  color: "#FFFFFF",
                  fontSize: 20,
                  fontWeight: 800,
                  textShadow: "0 2px 8px rgba(0,0,0,0.85)",
                  whiteSpace: "nowrap",
                }}
              >
                {pin.label}
              </div>
            )}
          </div>
        );
      })}

      {/* Layer 3: Map-Anchored Witty Speech Callouts */}
      {timeline.callouts.map((co, idx) => {
        if (t < co.start || t > co.end) return null;
        const proj = projectedCallouts[idx];
        if (!proj) return null;
        const localFrame = Math.max(0, Math.round((t - co.start) * fps));
        const sc = spring({ frame: localFrame, fps, config: { damping: 13, stiffness: 220 } });
        return (
          <div
            key={`${co.text}-${idx}`}
            style={{
              position: "absolute",
              left: proj.x,
              top: proj.y - 64,
              transform: `translate(-50%, -50%) scale(${sc})`,
              background: co.bg ?? "#FFFFFF",
              color: "#141821",
              border: "4px solid #141821",
              borderRadius: 22,
              padding: "10px 22px",
              fontWeight: 800,
              fontSize: 30,
              boxShadow: "0 10px 24px rgba(0,0,0,0.45)",
              whiteSpace: "nowrap",
            }}
          >
            {co.text}
          </div>
        );
      })}

      {/* Layer 4: Opening 3-Way Aligned Hook Banner (Clean Top Canvas — no progress bar or chapter pill!) */}
      {isHook && timeline.hook.lines.length > 0 && (
        <div
          style={{
            position: "absolute",
            top: 330,
            left: 62,
            right: 160,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            transform: `scale(${hookScale})`,
            opacity: interpolate(t, [timeline.hook.end - 0.25, timeline.hook.end], [1, 0], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            }),
          }}
        >
          {timeline.hook.kicker && (
            <div
              style={{
                background: "#D63830",
                color: "#FFFFFF",
                padding: "8px 26px",
                borderRadius: 999,
                fontSize: 30,
                fontWeight: 800,
                border: "3px solid #F7F3E9",
                marginBottom: 14,
              }}
            >
              {timeline.hook.kicker}
            </div>
          )}
          <div
            style={{
              fontSize: 78,
              fontWeight: 900,
              color: "#FFFFFF",
              textAlign: "center",
              lineHeight: 1.15,
              WebkitTextStroke: "4px #141821",
              textShadow: "0 8px 20px rgba(0,0,0,0.65)",
            }}
          >
            {timeline.hook.lines[0]}
          </div>
          {timeline.hook.lines[1] && (
            <div
              style={{
                fontSize: 78,
                fontWeight: 900,
                color: "#FFD44C",
                textAlign: "center",
                lineHeight: 1.15,
                WebkitTextStroke: "4px #141821",
                textShadow: "0 8px 20px rgba(0,0,0,0.65)",
              }}
            >
              {timeline.hook.lines[1]}
            </div>
          )}
        </div>
      )}

      {/* Layer 5A: Reaction Memes (`timeline.memes` PiP / Cut cards inside Safe Zone) */}
      {activeMemes.map((m, idx) => {
        const localFrame = Math.max(0, Math.round((t - m.at) * fps));
        const sc = spring({ frame: localFrame, fps, config: { damping: 14, stiffness: 220 } });
        const mw = m.width ?? 520;
        const mh = m.height ?? 320;
        const topY = m.y ?? 420;
        return (
          <div
            key={`${m.src}-${idx}`}
            style={{
              position: "absolute",
              top: topY,
              left: "50%",
              width: mw,
              height: mh,
              transform: `translate(-50%, 0) scale(${sc})`,
              borderRadius: 20,
              overflow: "hidden",
              border: "4px solid #F7F3E9",
              background: "#101622",
              boxShadow: "0 18px 40px rgba(0,0,0,0.68)",
              display: "flex",
              flexDirection: "column",
              justifyContent: "space-between",
              alignItems: "center",
              padding: 14,
            }}
          >
            {m.top_text && (
              <div
                style={{
                  color: "#FFFFFF",
                  fontSize: 34,
                  fontWeight: 900,
                  textAlign: "center",
                  WebkitTextStroke: "2px #141821",
                  textShadow: "0 4px 10px rgba(0,0,0,0.8)",
                }}
              >
                {m.top_text}
              </div>
            )}
            {isImageSrc(m.src) && (
              <img
                src={m.src}
                alt="meme"
                style={{
                  position: "absolute",
                  inset: 0,
                  width: "100%",
                  height: "100%",
                  objectFit: "cover",
                  zIndex: -1,
                }}
              />
            )}
            {m.bottom_text && (
              <div
                style={{
                  color: "#FFD44C",
                  fontSize: 34,
                  fontWeight: 900,
                  textAlign: "center",
                  WebkitTextStroke: "2px #141821",
                  textShadow: "0 4px 10px rgba(0,0,0,0.8)",
                }}
              >
                {m.bottom_text}
              </div>
            )}
          </div>
        );
      })}

      {/* Layer 5B: Cloud Wipe & VHS Fast-Forward Era Transitions */}
      {activeCloud && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            pointerEvents: "none",
            opacity: Math.sin(Math.PI * cloudP),
            background:
              "radial-gradient(circle at 35% 40%, rgba(255,255,255,0.96) 0%, rgba(235,242,250,0.88) 45%, rgba(255,255,255,0.55) 100%)",
            transform: `translateX(${(cloudP - 0.5) * 140}%)`,
          }}
        />
      )}
      {activeVhs && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            pointerEvents: "none",
            opacity: Math.sin(Math.PI * vhsP) * 0.78,
            background:
              "repeating-linear-gradient(0deg, rgba(255,255,255,0.14) 0px, rgba(255,255,255,0.14) 2px, rgba(0,0,0,0.22) 2px, rgba(0,0,0,0.22) 6px)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          <div style={{ fontSize: 120, fontWeight: 900, color: "#FFFFFF", textShadow: "0 6px 24px rgba(0,0,0,0.85)" }}>
            »
          </div>
        </div>
      )}

      {/* Layer 6: Boxless Centered Kinetic Subtitles with Keyword Highlights (Safe Zone y <= 1460) */}
      {activeSub && (
        <div
          style={{
            position: "absolute",
            bottom: 470,
            left: 62,
            right: 160,
            display: "flex",
            justifyContent: "center",
          }}
        >
          <div
            style={{
              color: "#FFFFFF",
              fontSize: 66,
              fontWeight: 900,
              textAlign: "center",
              lineHeight: 1.2,
              WebkitTextStroke: "4px #141821",
              textShadow: "0 6px 16px rgba(0,0,0,0.78)",
            }}
          >
            {renderHighlightedWords(activeSub.text, timeline.highlights)}
          </div>
        </div>
      )}

      {/* CC BY 4.0 Attribution in top-left safe margin */}
      <div
        style={{
          position: "absolute",
          top: 26,
          left: 28,
          fontSize: 18,
          color: "rgba(235,240,248,0.72)",
          textShadow: "0 1px 4px rgba(0,0,0,0.8)",
        }}
      >
        Sentinel-2 cloudless 2024 by EOX (CC BY 4.0)
      </div>
    </AbsoluteFill>
  );
};
