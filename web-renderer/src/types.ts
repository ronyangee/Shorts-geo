export interface CameraSample {
  t: number;
  lon: number;
  lat: number;
  width_deg: number;
  zoom: number;
  pitch: number;
  bearing: number;
}

export interface SubtitleCue {
  start: number;
  end: number;
  text: string;
}

export interface WorldPinSpec {
  lon: number;
  lat: number;
  src: string;
  appear_t: number;
  disappear_t?: number | null;
  base_px: number;
  sticker?: boolean;
  label?: string;
}

export interface BuildingPinSpec {
  src: string;
  lon: number;
  lat: number;
  t_start: number;
  t_end?: number | null;
  rise_dur?: number;
  height_px: number;
  dx?: number;
  dy?: number;
  style?: string;
  title?: string;
  subtitle?: string;
  accent?: string;
}

export interface CalloutSpec {
  lon: number;
  lat: number;
  text: string;
  start: number;
  end: number;
  bg?: string;
}

export interface TransitionSpec {
  kind: "cloud_wipe" | "vhs_ff";
  start: number;
  end: number;
}

export interface MemeSpec {
  at: number;
  duration: number;
  src: string;
  mode?: "pip" | "cut" | "overlay";
  top_text?: string;
  bottom_text?: string;
  width?: number;
  height?: number;
  y?: number;
}

export interface AtlasTimeline {
  schema: "atlas-shorts/timeline/v1";
  project: string;
  title: string;
  width: number;
  height: number;
  fps: number;
  duration: number;
  total_frames: number;
  tile_provider: "s2" | "nasa" | "viirs" | string;
  terrain_3d?: boolean;
  buildings_3d?: boolean;
  globe_3d?: boolean;
  subtitle_style: "kinetic" | string;
  hook: {
    lines: string[];
    kicker: string;
    start: number;
    end: number;
  };
  camera_samples: CameraSample[];
  subtitles: SubtitleCue[];
  highlights: Record<string, string>;
  world_pins: WorldPinSpec[];
  buildings?: BuildingPinSpec[];
  callouts: CalloutSpec[];
  transitions: TransitionSpec[];
  memes: MemeSpec[];
  audio: {
    vo: Array<{ file: string; offset: number }>;
    bgm: { file: string | null; gain_db: number };
    sfx: Array<{ t: number; kind: string; params: Record<string, unknown> }>;
  };
}
