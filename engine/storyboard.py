"""Declarative `storyboard.yaml` scene compiler with A/B hook variant switching & 108 BPM beat-sync.

Allows defining a complete 30–58s Atlas Shorts episode in ~60 lines of YAML (camera stops,
3D globe intro, geographically anchored 2.8D buildings, reaction memes, hook A/B variants,
beat-snapped SFX, and Safe Zone FRAME_CHECKS) without writing 400 lines of scene.py boilerplate.
"""
from __future__ import annotations

import os
from types import ModuleType
from typing import Any

import yaml

from . import brand as BR
from . import ease as E
from .buildings import BuildingSpec, draw_building_group
from .camera import CameraPath, View
from .geo import all_borders, country
from .globe3d import draw_globe_3d
from .timing import BeatGrid, Words, find_vo
from .typography import year_header


def _resolve_asset_path(pdir: str, rel: str) -> str:
    if os.path.isabs(rel) and os.path.exists(rel):
        return rel
    for cand in (
        os.path.join(pdir, rel),
        os.path.join(pdir, "assets", "buildings", rel),
        os.path.join(pdir, "assets", "cutouts", rel),
        os.path.join(pdir, "assets", rel),
    ):
        if os.path.exists(cand):
            return cand
    return os.path.join(pdir, rel)


def load_storyboard_data(yaml_path: str) -> dict[str, Any]:
    with open(yaml_path, encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Invalid storyboard YAML root in {yaml_path}: expected mapping")
    return data


def load_storyboard_module(yaml_path: str, variant: str | None = None) -> ModuleType:
    """Compiles a declarative `storyboard.yaml` into a standard Atlas Shorts scene module."""
    yaml_path = os.path.abspath(yaml_path)
    pdir = os.path.dirname(yaml_path)
    cfg = load_storyboard_data(yaml_path)

    mod = ModuleType(f"atlas_storyboard_{os.path.basename(pdir)}")
    mod.__file__ = yaml_path
    mod.HERE = pdir
    mod.W = int(cfg.get("width", 1080))
    mod.H = int(cfg.get("height", 1920))
    mod.FPS = int(cfg.get("fps", 30))
    mod.TILE_PROVIDER = str(cfg.get("tile_provider", "s2"))
    mod.ATTRIBUTION = cfg.get("attribution", True)
    mod.DUCK_BGM = bool(cfg.get("duck_bgm", True))

    # Resolve BGM spec
    music_cfg = cfg.get("music", ["signature", -12.5])
    if isinstance(music_cfg, list) and len(music_cfg) >= 2:
        mod.MUSIC = (str(music_cfg[0]), float(music_cfg[1]))
    elif isinstance(music_cfg, str):
        mod.MUSIC = (music_cfg, -12.5)
    else:
        mod.MUSIC = None

    # Resolve A/B hook variant overrides
    variants = cfg.get("hook_variants") or {}
    active_variant = variant or cfg.get("default_variant")
    v_cfg = variants.get(active_variant, {}) if (active_variant and isinstance(variants, dict)) else {}
    mod.ACTIVE_VARIANT = active_variant

    hook_cfg = dict(cfg.get("hook") or {})
    if isinstance(v_cfg, dict):
        hook_cfg.update(v_cfg)
    raw_lines = hook_cfg.get("lines") or cfg.get("hook_lines") or ["지도 속 비밀", "지금 확인!"]
    mod.HOOK_LINES = tuple(str(x) for x in raw_lines[:2])
    hook_kicker = str(hook_cfg.get("kicker", "ATLAS SHORTS"))
    hook_end = float(hook_cfg.get("end", 2.3))

    # Beat grid (108 BPM channel signature sync by default when beat_sync=True)
    beat_sync = bool(cfg.get("beat_sync", True))
    bpm = float(cfg.get("bpm", 108.0))
    grid = BeatGrid(bpm=bpm, phase=float(cfg.get("beat_offset", 0.0)))
    mod.BEAT_GRID = grid

    def _maybe_snap(t_sec: float) -> float:
        return grid.snap(t_sec, max_shift=0.14) if beat_sync else float(t_sec)

    # Voiceover + automatic Words/SUBTITLES
    vo_offset = float(cfg.get("vo_offset", 0.20))
    words_path = os.path.join(pdir, "vo", "words.json")
    if os.path.exists(words_path):
        vw = Words(words_path, offset=vo_offset)
        vo_file = find_vo(pdir)
        mod.VO = [(vo_file, vo_offset)] if vo_file else []
        mod.SUBTITLES = vw.build_subtitles(
            max_words=int(cfg.get("sub_max_words", 4)),
            max_chars=int(cfg.get("sub_max_chars", 14)),
        )
        default_dur = min(58.0, round(vw.last_end + 1.4, 2))
    else:
        mod.VO = []
        raw_subs = cfg.get("subtitles") or []
        mod.SUBTITLES = [(float(s[0]), float(s[1]), str(s[2])) for s in raw_subs]
        default_dur = float(cfg.get("duration", 36.0))

    mod.DURATION = float(cfg.get("duration", default_dur))
    mod.HIGHLIGHTS = dict(cfg.get("highlights") or {})
    mod.MEMES = list(cfg.get("memes") or [])

    # Camera path construction
    cam_cfg = cfg.get("camera") or {}
    start_cfg = cam_cfg.get("start") or {"lon": 127.8, "lat": 36.2, "span": 18.0, "pitch": 12.0, "bearing": 0.0}
    start_view = View.at(
        float(start_cfg.get("lon", 127.8)),
        float(start_cfg.get("lat", 36.2)),
        float(start_cfg.get("span", 18.0)),
        pitch=float(start_cfg.get("pitch", 0.0)),
        bearing=float(start_cfg.get("bearing", 0.0)),
    )
    cam = CameraPath(start_view)
    for step in cam_cfg.get("moves") or []:
        kind = str(step.get("type", "fly")).lower()
        t0 = _maybe_snap(float(step.get("t0", 0.0)))
        t1 = _maybe_snap(float(step.get("t1", t0 + 1.0)))
        if kind == "fly":
            dst = View.at(
                float(step["lon"]),
                float(step["lat"]),
                float(step.get("span", 10.0)),
                pitch=float(step.get("pitch", 14.0)),
                bearing=float(step.get("bearing", 0.0)),
            )
            cam.fly(t0, t1, dst)
        elif kind == "drift":
            cam.drift(t0, t1, zoom=float(step.get("zoom", 1.06)))
        elif kind == "punch":
            dur = float(step["dur"]) if "dur" in step else (max(0.05, t1 - t0) if "t1" in step else 0.42)
            cam.punch(t0, dur, float(step.get("zoom", 1.08)))
    if float(cam_cfg.get("breathe", 0.008)) > 0:
        cam.breathe(float(cam_cfg.get("breathe", 0.008)))

    # Spotlight countries & buildings
    spot_specs = list(cfg.get("spotlights") or [])
    building_specs: list[BuildingSpec] = []
    for b in cfg.get("buildings") or []:
        building_specs.append(
            BuildingSpec(
                src=_resolve_asset_path(pdir, str(b["src"])),
                lon=float(b["lon"]),
                lat=float(b["lat"]),
                t_start=_maybe_snap(float(b.get("t_start", 1.0))),
                rise_dur=float(b.get("rise_dur", 0.68)),
                height_px=float(b.get("height_px", 260.0)),
                dx=float(b.get("dx", 0.0)),
                dy=float(b.get("dy", 0.0)),
                style=str(b.get("style", "construction_morph")),
                title=str(b.get("title", "")),
                subtitle=str(b.get("subtitle", "")),
                accent=str(b.get("accent", "#E2C275")),
                plaque_side=str(b.get("plaque_side", "auto")),
                t_end=float(b["t_end"]) if b.get("t_end") is not None else None,
            )
        )
    mod.BUILDINGS = building_specs

    # SFX list (automatically add beat-snapped hook boom + building rise pops)
    sfx_list: list[tuple] = []
    for s in cfg.get("sfx") or []:
        sfx_list.append((_maybe_snap(float(s[0])), str(s[1]), dict(s[2]) if len(s) > 2 else {}))
    if not sfx_list:
        sfx_list.append((0.05, "boom", {"gain": 0.58}))
        for bs in building_specs:
            sfx_list.append((bs.t_start, "pop", {"gain": 0.46}))
    mod.SFX = sfx_list

    # Frame checks (explicit or auto-derived from buildings)
    raw_fc = cfg.get("frame_checks") or []
    if raw_fc:
        mod.FRAME_CHECKS = [
            (float(item["t"]), [(str(p["label"]), float(p["lon"]), float(p["lat"])) for p in item.get("points", [])])
            for item in raw_fc
        ]
    elif building_specs:
        mod.FRAME_CHECKS = [
            (bs.t_start + 0.5, [(bs.title or os.path.basename(bs.src), bs.lon, bs.lat)])
            for bs in building_specs
        ]
    else:
        mod.FRAME_CHECKS = [(0.5, [("Center", float(start_cfg.get("lon", 127.8)), float(start_cfg.get("lat", 36.2)))])]

    # Optional 3D globe intro
    globe_cfg = cfg.get("globe_intro") or None
    year_cfg = cfg.get("year_header") or None

    def setup():
        geoms = {}
        for sp in spot_specs:
            iso = str(sp.get("iso", "")).upper()
            if iso and iso not in geoms:
                geoms[iso] = country(iso)
        return {"borders": all_borders(), "geoms": geoms}

    def camera(t: float):
        return cam(t)

    def draw(fr, st):
        t = fr.t
        fr.grade_era(vintage=float(cfg.get("vintage", 0.0)), darken=float(cfg.get("darken", 0.14)))
        fr.vignette(float(cfg.get("vignette", 0.34)))
        fr.draw_global_borders(st["borders"], alpha=0.20)

        for sp in spot_specs:
            iso = str(sp.get("iso", "")).upper()
            t0 = float(sp.get("t0", 0.0))
            t1 = float(sp.get("t1", mod.DURATION))
            if t0 <= t <= t1 and iso in st["geoms"]:
                fr.spotlight(
                    st["geoms"][iso],
                    border_progress=E.prog(t, t0, t0 + 0.9),
                    glow_color=str(sp.get("glow", "#FFE052")),
                    dim_alpha=float(sp.get("dim", 0.38)),
                )

        # Apply single-pass 2.5D tilt if camera has pitch/bearing
        H_mat = fr.apply_perspective_25d()

        # Optional true 3D orthographic globe intro crossfading cleanly into map
        if globe_cfg:
            g_end = float(globe_cfg.get("end", 2.2))
            if t <= g_end:
                g_a = E.envelope(t, 0.0, g_end, fade_in=0.05, fade_out=0.55)
                u = E.in_out_cubic(E.clamp(t / max(0.1, g_end)))
                g_lon = float(globe_cfg.get("start_lon", 90.0)) + (float(globe_cfg.get("lon", 137.0)) - float(globe_cfg.get("start_lon", 90.0))) * u
                g_lat = float(globe_cfg.get("start_lat", 22.0)) + (float(globe_cfg.get("lat", 36.0)) - float(globe_cfg.get("start_lat", 22.0))) * u
                g_rad = float(globe_cfg.get("radius", 390.0)) * (1.0 + 0.42 * u)
                draw_globe_3d(
                    fr,
                    center_lon=g_lon,
                    center_lat=g_lat,
                    radius_px=g_rad,
                    alpha=g_a,
                    provider=mod.TILE_PROVIDER,
                    allow_network=bool(globe_cfg.get("allow_network", True)),
                    target_ll=(float(globe_cfg.get("lon", 137.0)), float(globe_cfg.get("lat", 36.0))),
                )

        # Geographically anchored 2.8D depth-parallax buildings
        if building_specs:
            draw_building_group(fr, building_specs, H_mat=H_mat, alpha=1.0, auto_dim_prev_plaque=True)

        # Transient year header
        if year_cfg:
            ya = E.envelope(t, float(year_cfg.get("t0", 0.0)), float(year_cfg.get("t1", 1.9)), fade_in=0.12, fade_out=0.35)
            if ya > 0.01:
                year_header(fr.ctx, str(year_cfg.get("text", "2026")), alpha=ya, W=mod.W, y=295.0)

        # 0–2s centered 3-way aligned hook banner (supports --variant A/B)
        hook_a = E.envelope(t, 0.0, hook_end, fade_in=0.10, fade_out=0.26)
        if hook_a > 0.01:
            BR.hook_banner(
                fr.ctx,
                mod.HOOK_LINES[0],
                mod.HOOK_LINES[1] if len(mod.HOOK_LINES) > 1 else "",
                kicker=hook_kicker,
                W=mod.W,
                y=450.0,
                scale=E.prog(t, 0.0, 0.26, E.out_back),
                alpha=hook_a,
                t=t,
            )

    mod.setup = setup
    mod.camera = camera
    mod.draw = draw
    return mod
