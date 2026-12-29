import React from "react";
import { Composition } from "remotion";
import { AtlasShortComposition } from "./AtlasShortComposition";
import type { AtlasTimeline } from "./types";

const DEFAULT_TIMELINE: AtlasTimeline = {
  schema: "atlas-shorts/timeline/v1",
  project: "demo",
  title: "Atlas Shorts 3D Hybrid Preview",
  width: 1080,
  height: 1920,
  fps: 30,
  duration: 10,
  total_frames: 300,
  tile_provider: "s2",
  terrain_3d: true,
  buildings_3d: true,
  globe_3d: false,
  subtitle_style: "kinetic",
  hook: { lines: ["동일본 vs 서일본", "전기가 반으로 갈렸다?!"], kicker: "지도 미스터리", start: 0, end: 2.5 },
  camera_samples: [
    { t: 0, lon: 138.2, lat: 36.2, width_deg: 14, zoom: 5.8, pitch: 28, bearing: -8 },
    { t: 10, lon: 137.8, lat: 35.6, width_deg: 10, zoom: 6.3, pitch: 34, bearing: 6 },
  ],
  subtitles: [{ start: 0.2, end: 3.0, text: "일본은 나라 절반씩 전기 주파수가 다릅니다." }],
  highlights: { 절반씩: "#FFD44C", 주파수가: "#FF6B59" },
  world_pins: [{ lon: 139.69, lat: 35.69, src: "50Hz", appear_t: 0.8, base_px: 130, label: "도쿄 50Hz" }],
  buildings: [],
  callouts: [{ lon: 138.73, lat: 35.36, text: "주파수가 달라..!", start: 2.0, end: 6.0 }],
  transitions: [{ kind: "cloud_wipe", start: 4.5, end: 5.5 }],
  memes: [],
  audio: { vo: [], bgm: { file: null, gain_db: -15.5 }, sfx: [] },
};

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="AtlasShort"
      component={AtlasShortComposition as unknown as React.FC<Record<string, unknown>>}
      defaultProps={{ timeline: DEFAULT_TIMELINE }}
      width={1080}
      height={1920}
      fps={30}
      durationInFrames={300}
      calculateMetadata={({ props }) => {
        const tl = (props as { timeline?: AtlasTimeline }).timeline ?? DEFAULT_TIMELINE;
        return {
          width: tl.width || 1080,
          height: tl.height || 1920,
          fps: tl.fps || 30,
          durationInFrames: Math.max(30, tl.total_frames || Math.round((tl.duration || 10) * (tl.fps || 30))),
        };
      }}
    />
  );
};
