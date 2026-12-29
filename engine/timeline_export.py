"""Atlas Shorts P2 Hybrid Bridge — Deterministic Python -> MapLibre GL JS + Remotion Timeline Exporter.

Exports any `projects/<name>/scene.py` into a clean, versioned `timeline.json` (`atlas-shorts/timeline/v1`)
so Python handles TTS, Whisper alignment, SFX/BGM mastering, GeoJSON prep & cutouts while
`web-renderer/` (MapLibre GL JS + Remotion) renders native 3D/2.5D WebGL terrain, camera flights,
spring-physics stickers, and React overlays into MP4.
"""
from __future__ import annotations

import json
import math
import os
from dataclasses import asdict, is_dataclass

from .audio import collect_meme_sfx_events, resolve_music_track
from .geo import ROOT
from .render import load_scene


def _width_deg_to_maplibre_zoom(width_deg: float, viewport_w: int = 1080) -> float:
    """Converts horizontal Mercator span in degrees (`view.w * 360`) to MapLibre 512px tile zoom."""
    span = max(0.05, float(width_deg))
    # MapLibre GL JS world width at zoom z is 512 * 2^z pixels -> width_deg = 360 * (viewport_w / (512 * 2^z))
    z = math.log2((360.0 * viewport_w) / (512.0 * span))
    return round(max(0.5, min(18.0, z)), 4)


def _rgba_to_hex(rgba) -> str:
    if isinstance(rgba, str):
        return rgba
    try:
        r, g, b = int(rgba[0]), int(rgba[1]), int(rgba[2])
        return f"#{r:02x}{g:02x}{b:02x}"
    except Exception:
        return "#ffd44c"


def export_project_timeline(
    project_dir: str,
    out_json: str | None = None,
    sample_hz: float = 10.0,
) -> dict:
    """Samples camera, subtitles, hook, world pins, callouts, memes, and audio into `atlas-shorts/timeline/v1`."""
    pdir = os.path.abspath(project_dir)
    name = os.path.basename(pdir)
    scene_path = os.path.join(pdir, "scene.py")
    if not os.path.exists(scene_path) and os.path.exists(os.path.join(pdir, "storyboard.yaml")):
        scene_path = os.path.join(pdir, "storyboard.yaml")
    scene = load_scene(scene_path)

    W = int(getattr(scene, "W", 1080))
    H = int(getattr(scene, "H", 1920))
    FPS = int(getattr(scene, "FPS", 30))
    dur = float(getattr(scene, "DURATION", 40.0))
    tile_provider = str(getattr(scene, "TILE_PROVIDER", "s2"))

    meta_path = os.path.join(pdir, "metadata.json")
    if os.path.exists(meta_path):
        with open(meta_path, encoding="utf-8") as mf:
            meta_doc = json.load(mf)
    else:
        meta_doc = {}

    # Sample CameraPath deterministically at `sample_hz` so MapLibre reproduces punches, whips, shakes & pitch/bearing!
    cam_fn = getattr(scene, "camera", None)
    cam_samples = []
    n_samples = max(2, int(math.ceil(dur * sample_hz)) + 1)
    if callable(cam_fn):
        for i in range(n_samples):
            t = min(dur, i / sample_hz)
            v = cam_fn(t)
            lon, lat = v.lonlat()
            cam_samples.append({
                "t": round(t, 3),
                "lon": round(lon, 5),
                "lat": round(lat, 5),
                "width_deg": round(v.w * 360.0, 4),
                "zoom": _width_deg_to_maplibre_zoom(v.w * 360.0, W),
                "pitch": round(float(getattr(v, "pitch", 0.0)), 2),
                "bearing": round(float(getattr(v, "bearing", 0.0)), 2),
            })

    # Subtitles (supports both SUBTITLES and legacy SUBS) + keyword highlights
    raw_subs = getattr(scene, "SUBTITLES", None) or getattr(scene, "SUBS", None) or []
    subtitles = [
        {"start": round(float(s), 3), "end": round(float(e), 3), "text": str(txt)}
        for s, e, txt in raw_subs
    ]
    highlights = {str(k): _rgba_to_hex(v) for k, v in (getattr(scene, "HIGHLIGHTS", {}) or {}).items()}

    # World-space stickers (`WORLD_PINS`), anchored 2.8D buildings (`BUILDINGS`), & map speech callouts (`CALLOUTS`)
    pins_out = []
    for p in getattr(scene, "WORLD_PINS", []) or []:
        d = asdict(p) if is_dataclass(p) else dict(p)
        pins_out.append(d)

    buildings_out = []
    for b in getattr(scene, "BUILDINGS", []) or []:
        d = asdict(b) if is_dataclass(b) else dict(b)
        buildings_out.append(d)

    callouts_out = [dict(c) for c in (getattr(scene, "CALLOUTS", []) or [])]
    transitions_out = [dict(tr) for tr in (getattr(scene, "TRANSITIONS", []) or [])]

    # Memes + SFX
    memes_out = [dict(m) for m in (getattr(scene, "MEMES", []) or [])]
    all_sfx = list(getattr(scene, "SFX", []) or []) + collect_meme_sfx_events(memes_out)
    sfx_out = [
        {"t": round(float(ev[0]), 3), "kind": str(ev[1]), "params": dict(ev[2]) if len(ev) > 2 else {}}
        for ev in all_sfx
    ]

    bgm_path, bgm_db = resolve_music_track(getattr(scene, "MUSIC", None))
    vo_out = [{"file": str(f), "offset": float(t0)} for f, t0 in (getattr(scene, "VO", []) or [])]
    hook_lines = list(getattr(scene, "HOOK_LINES", []) or meta_doc.get("hook_lines", []))

    timeline = {
        "schema": "atlas-shorts/timeline/v1",
        "project": name,
        "title": meta_doc.get("title", name),
        "width": W,
        "height": H,
        "fps": FPS,
        "duration": round(dur, 3),
        "total_frames": int(math.ceil(dur * FPS)),
        "tile_provider": tile_provider,
        "terrain_3d": bool(getattr(scene, "TERRAIN_3D", True)),
        "buildings_3d": bool(getattr(scene, "BUILDINGS_3D", True)),
        "globe_3d": bool(getattr(scene, "GLOBE_3D", False)),
        "subtitle_style": str(getattr(scene, "SUBTITLE_STYLE", "kinetic")),
        "hook": {
            "lines": hook_lines,
            "kicker": str(getattr(scene, "HOOK_KICKER", meta_doc.get("hook_type", ""))),
            "start": 0.0,
            "end": round(float(getattr(scene, "HOOK_END", 2.6)), 3),
        },
        "camera_samples": cam_samples,
        "subtitles": subtitles,
        "highlights": highlights,
        "world_pins": pins_out,
        "buildings": buildings_out,
        "callouts": callouts_out,
        "transitions": transitions_out,
        "memes": memes_out,
        "audio": {
            "vo": vo_out,
            "bgm": {"file": os.path.relpath(bgm_path, ROOT) if bgm_path else None, "gain_db": bgm_db},
            "sfx": sfx_out,
        },
        "metadata": meta_doc,
    }

    if out_json:
        os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)
        with open(out_json, "w", encoding="utf-8") as f:
            json.dump(timeline, f, ensure_ascii=False, indent=2)
    return timeline
