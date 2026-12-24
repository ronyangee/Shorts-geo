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
  s2: "https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/GoogleMapsCompatible/{z}/{y}/{x}.jpg",
  nasa: "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_ShadedRelief_Bathymetry/default/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpg",
  viirs:
    "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_Black_Marble/default/2016-01-01/GoogleMapsCompatible_Level8/{z}/{y}/{x}.png",
};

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

export const AtlasShortComposition: React.FC<{ timeline: AtlasTimeline }> = ({ timeline }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const t = frame / fps;

  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const [mapReady, setMapReady] = useState(false);
  const [projectedPins, setProjectedPins] = useState<Array<{ x: number; y: number; visible: boolean }>>([]);
  const [projectedCallouts, setProjectedCallouts] = useState<Array<{ x: number; y: number }>>([]);

  const cam = useMemo(() => sampleCamera(timeline.camera_samples, t), [timeline.camera_samples, t]);

  // Initialize MapLibre GL JS once with deterministic preserveDrawingBuffer for frame-accurate Remotion captures
  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;
    const handle = delayRender("init-maplibre");
    const tileUrl = TILE_URLS[timeline.tile_provider] ?? TILE_URLS.s2;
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
        sources: {
          satellite: {
            type: "raster",
            tiles: [tileUrl],
            tileSize: 256,
            maxzoom: timeline.tile_provider === "s2" ? 13 : 8,
          },
        },
        layers: [
          {
            id: "satellite-layer",
            type: "raster",
            source: "satellite",
            paint: { "raster-brightness-max": 0.92, "raster-contrast": 0.08 },
          },
        ],
      },
    });
    map.once("load", () => {
      mapRef.current = map;
      setMapReady(true);
      continueRender(handle);
    });
    return () => {
      map.remove();
      mapRef.current = null;
    };
  }, [timeline.tile_provider]);

  // Deterministically move camera + project world-space stickers & callouts on every frame
  useEffect(() => {
    const map = mapRef.current;
    if (!mapReady || !map) return;
    const handle = delayRender(`frame-${frame}`);
    map.jumpTo({
      center: [cam.lon, cam.lat],
      zoom: cam.zoom,
      pitch: cam.pitch,
      bearing: cam.bearing,
    });
    const finish = () => {
      setProjectedPins(
        timeline.world_pins.map((pin) => {
          const pt = map.project([pin.lon, pin.lat]);
          const visible = pt.x >= -240 && pt.x <= width + 240 && pt.y >= -240 && pt.y <= height + 240;
          return { x: pt.x, y: pt.y, visible };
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
    if (map.isStyleLoaded() && map.areTilesLoaded()) {
      finish();
    } else {
      map.once("idle", finish);
    }
  }, [frame, mapReady, cam.lon, cam.lat, cam.zoom, cam.pitch, cam.bearing]);

  const activeSub = timeline.subtitles.find((s) => t >= s.start && t <= s.end);
  const isHook = t >= timeline.hook.start && t <= timeline.hook.end;
  const hookScale = spring({ frame, fps, config: { damping: 14, stiffness: 180 } });

  const activeCloud = timeline.transitions.find((tr) => tr.kind === "cloud_wipe" && t >= tr.start && t <= tr.end);
  const cloudP = activeCloud ? (t - activeCloud.start) / Math.max(0.05, activeCloud.end - activeCloud.start) : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: "#07101C", fontFamily: "'Gmarket Sans', 'Noto Sans KR', sans-serif" }}>
      {/* Layer 1: Native WebGL 2.5D/3D MapLibre Canvas */}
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

      {/* Layer 2: World-Space Anchored Stickers & Brand Logos (`map.project` + Remotion spring physics) */}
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
              <span style={{ fontWeight: 800, fontSize: 22, color: "#141821", textAlign: "center" }}>
                {pin.label || pin.src}
              </span>
            </div>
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
            left: 60,
            right: 60,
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

      {/* Layer 5: Cloud Wipe Era Transition */}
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

      {/* Layer 6: Subtitles (`bottom_bar` Mapledge preset or `kinetic` centered preset) */}
      {activeSub && (
        <div
          style={{
            position: "absolute",
            bottom: 485,
            left: 72,
            right: 132,
            display: "flex",
            justifyContent: "center",
          }}
        >
          <div
            style={
              timeline.subtitle_style === "bottom_bar"
                ? {
                    background: isHook ? "rgba(218, 62, 54, 0.92)" : "rgba(14, 18, 26, 0.84)",
                    borderRadius: 18,
                    padding: "14px 28px",
                    border: "2px solid rgba(255,255,255,0.18)",
                    color: "#FFFFFF",
                    fontSize: 48,
                    fontWeight: 800,
                    textAlign: "center",
                    lineHeight: 1.25,
                  }
                : {
                    color: "#FFFFFF",
                    fontSize: 66,
                    fontWeight: 900,
                    textAlign: "center",
                    lineHeight: 1.2,
                    WebkitTextStroke: "4px #141821",
                    textShadow: "0 6px 16px rgba(0,0,0,0.75)",
                  }
            }
          >
            {activeSub.text}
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
        Sentinel-2 cloudless by EOX (CC BY 4.0)
      </div>
    </AbsoluteFill>
  );
};
