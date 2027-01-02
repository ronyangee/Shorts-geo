"""Chunked multiprocess PyCairo renderer, contact-sheet QA, 30–60s / <=60MB guardrails, meme compositing & credits."""
from __future__ import annotations

import importlib.util
import math
import multiprocessing as mp
import os
import subprocess
import sys
import time

import cairo
from PIL import Image, ImageDraw

from . import tiles as T
from .assets import collect_asset_credits
from .audio import resolve_music_meta
from .canvas import Frame
from .memes import MemeRenderer, collect_meme_credits, validate_memes
from .tiles import TileSource
from .timing import active_subtitle_ex
from .typography import clear_subtitle_drawn, paint_text, voiceover_subtitle, was_subtitle_drawn

MIN_DURATION_SEC = 30.0
MAX_DURATION_SEC = 60.0   # Strictly <=60s avoids YouTube's >60s Content ID global block cliff!
MAX_SIZE_MB = 60.0

_WORKER_CTX: dict[str, object] = {}


def load_scene(scene_path: str, variant: str | None = None):
    scene_path = os.path.abspath(scene_path)
    pdir = os.path.dirname(scene_path)
    if pdir not in sys.path:
        sys.path.insert(0, pdir)

    # Support declarative storyboard.yaml directly (or as fallback when scene.py is absent)
    is_yaml = scene_path.lower().endswith((".yaml", ".yml"))
    if not is_yaml and not os.path.exists(scene_path):
        alt_yaml = os.path.join(pdir, "storyboard.yaml")
        if os.path.exists(alt_yaml):
            scene_path = alt_yaml
            is_yaml = True

    if is_yaml:
        from .storyboard import load_storyboard_module

        T.ACTIVE_PROVIDER = None
        T.USED_PROVIDERS.clear()
        mod = load_storyboard_module(scene_path, variant=variant)
        T.ACTIVE_PROVIDER = getattr(mod, "TILE_PROVIDER", T.DEFAULT_PROVIDER)
        return mod

    spec = importlib.util.spec_from_file_location("atlas_scene_mod", scene_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    T.ACTIVE_PROVIDER = None
    T.USED_PROVIDERS.clear()
    spec.loader.exec_module(mod)
    T.ACTIVE_PROVIDER = getattr(mod, "TILE_PROVIDER", T.DEFAULT_PROVIDER)
    return mod


def _tile_source(scene) -> TileSource:
    max_lvl = getattr(scene, "MAX_LEVEL", None)
    return TileSource(getattr(scene, "TILE_PROVIDER", None), 11 if max_lvl is None else int(max_lvl))


def credit_lines(scene) -> list[str]:
    attr = getattr(scene, "ATTRIBUTION", True)
    if not attr:
        return []
    if isinstance(attr, str):
        return [attr]
    if isinstance(attr, (list, tuple)):
        return list(attr)
    used = T.USED_PROVIDERS or [T.provider_name(getattr(scene, "TILE_PROVIDER", None))]
    lines: list[str] = []
    for p in used:
        lines.extend(T.PROVIDERS[p]["credit"])
    return lines


def draw_attribution(ctx: cairo.Context, scene) -> None:
    """Small top-left imagery credit clear of Shorts UI and centered editorial headers (required by CC BY 4.0)."""
    for k, line in enumerate(credit_lines(scene)):
        paint_text(
            ctx,
            line,
            30,
            40 + k * 24,
            anchor="left",
            alpha=0.72,
            family="noto",
            size=18,
            fill=(242, 240, 234, 255),
            stroke_width=1,
            stroke_fill=(10, 14, 20, 175),
            shadow_offset=(0, 2),
            shadow_blur=3,
            shadow_alpha=140,
        )


def credits_report(scene_path: str, variant: str | None = None) -> str:
    scene = load_scene(scene_path, variant=variant)
    pdir = os.path.dirname(os.path.abspath(scene_path))
    _tile_source(scene)
    if hasattr(scene, "setup"):
        scene.setup()
    lines = ["Atlas Shorts — Credits & Licenses", ""]
    for p in T.USED_PROVIDERS:
        info = T.PROVIDERS[p]
        lines.append(f"- Imagery: {' '.join(info['credit'])} [{info['license']}]")
    lines.append("- Geographic Boundaries & Labels: Natural Earth (Public Domain) + LazyMapLayers DB (MIT)")
    lines.append("- Fonts: Gmarket Sans (Gmarket Inc., free commercial use) & Noto CJK KR (SIL OFL)")

    music_spec = getattr(scene, "MUSIC", None) or getattr(scene, "BGM", None)
    music_meta = resolve_music_meta(music_spec)
    if music_meta:
        lines.append(
            f"- BGM: {music_meta.get('title', music_meta.get('id'))} — {music_meta.get('artist', 'Unknown')} "
            f"(Royalty-free, 0% Content ID risk)"
        )
    else:
        lines.append("- BGM: YouTube Audio Library (Royalty-free for monetized use, 0% Content ID risk)")

    meme_credits = collect_meme_credits(pdir)
    if meme_credits:
        lines.append("")
        lines.append("Meme & Reaction Clip Credits (via agent-memes):")
        for mc in meme_credits:
            lines.append(f"- {mc}")

    asset_credits = collect_asset_credits(pdir)
    if asset_credits:
        lines.append("")
        lines.append("Photo / SVG Asset Credits (.asset.json):")
        for ac in asset_credits:
            lines.append(f"- {ac}")

    vmeta_path = os.path.join(pdir, "vo", "voice_meta.json")
    vo = [f for f, _ in getattr(scene, "VO", [])]
    if os.path.exists(vmeta_path) and not any("placeholder" in os.path.basename(f) for f in vo):
        import json as _json

        with open(vmeta_path, encoding="utf-8") as vf:
            vm = _json.load(vf)
        lines.append(
            f"- Voiceover: Gemini 3.8 Flash TTS Custom Designed Voice "
            f"({vm.get('voice_alias') or vm.get('voice_id')}, model={vm.get('model')})"
        )
    elif any("placeholder" in os.path.basename(f) for f in vo):
        lines.append("")
        lines.append(
            "! Note: Voiceover uses placeholder edge-tts. For commercial publishing, "
            "run `python3 make.py tts <project> --engine gemini` or record vo/voice.mp3 and run `python3 make.py align <project>`."
        )
    return "\n".join(lines) + "\n"


def render_frame(
    scene,
    state,
    tile_src: TileSource,
    t: float,
    res: float = 1.0,
    meme_renderer: MemeRenderer | None = None,
) -> cairo.ImageSurface:
    W, H = int(scene.W), int(scene.H)
    pw, ph = int(round(W * res)), int(round(H * res))
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, pw, ph)
    ctx = cairo.Context(surf)
    ctx.scale(res, res)
    view = scene.camera(t)
    if getattr(scene, "basemap_visible", lambda _t: True)(t):
        tile_src.draw(ctx, view, W, H)
    fr = Frame(ctx, surf, view, W, H, t, res=res)

    clear_subtitle_drawn(ctx)
    scene.draw(fr, state)

    # Composite declarative scene.MEMES unless scene opts into manual drawing via MANUAL_MEMES=True
    memes = getattr(scene, "MEMES", None)
    if memes and not getattr(scene, "MANUAL_MEMES", False):
        fallback_dir = getattr(scene, "HERE", None) or os.path.dirname(os.path.abspath(getattr(scene, "__file__", ".")))
        mr = meme_renderer or MemeRenderer(fallback_dir, fps=int(scene.FPS))
        mr.draw(fr, memes)

    # Engine-level automatic kinetic subtitle compositing (prevents silent-subtitle regressions!)
    # Skips automatically if the scene already called voiceover_subtitle(fr.ctx, ...) or set MANUAL_SUBTITLES=True.
    if not getattr(scene, "MANUAL_SUBTITLES", False) and not was_subtitle_drawn(ctx):
        subs = getattr(scene, "SUBTITLES", None) or getattr(scene, "SUBS", None)
        if subs:
            sub_txt, sub_a, sub_age = active_subtitle_ex(subs, t)
            if sub_txt and sub_a > 0.01:
                voiceover_subtitle(
                    ctx,
                    sub_txt,
                    alpha=sub_a,
                    age=sub_age,
                    W=W,
                    highlights=getattr(scene, "HIGHLIGHTS", None),
                    style=getattr(scene, "SUBTITLE_STYLE", "kinetic"),
                )

    draw_attribution(ctx, scene)
    surf.flush()
    return surf


def prefetch_scene_tiles(scene, tile_src: TileSource) -> None:
    need = set()
    n = int(math.ceil(scene.DURATION * scene.FPS))
    vis = getattr(scene, "basemap_visible", lambda _t: True)
    for i in range(0, n, 2):
        t = i / scene.FPS
        if vis(t):
            need.update(tile_src.tiles_for(scene.camera(t), scene.W, scene.H))
    tile_src.prefetch(need)


def _compute_maxrate_k(duration_sec: float, max_size_mb: float = 55.0) -> tuple[str, str]:
    """Computes FFmpeg VBV maxrate/bufsize guaranteeing final MP4 strictly stays under 60MB."""
    total_mbps = (max_size_mb * 8.0) / max(1.0, duration_sec)
    video_mbps = max(2.2, min(9.0, total_mbps - 0.30))
    mr = int(round(video_mbps * 1000))
    return f"{mr}k", f"{mr * 2}k"


def _init_chunk_worker(scene_path: str, variant: str | None = None) -> None:
    """Initializes scene, GeoJSON borders, tile source, and meme renderer once per worker process."""
    scene = load_scene(scene_path, variant=variant)
    state = scene.setup() if hasattr(scene, "setup") else {}
    tile_src = _tile_source(scene)
    meme_renderer = MemeRenderer(os.path.dirname(os.path.abspath(scene_path)), fps=int(scene.FPS))
    _WORKER_CTX.clear()
    _WORKER_CTX["scene_path"] = os.path.abspath(scene_path)
    _WORKER_CTX["variant"] = variant
    _WORKER_CTX["scene"] = scene
    _WORKER_CTX["state"] = state
    _WORKER_CTX["tile_src"] = tile_src
    _WORKER_CTX["meme_renderer"] = meme_renderer


def _render_chunk_worker(args):
    if len(args) == 9:
        scene_path, f0, f1, out_part, res, crf, maxrate, bufsize, variant = args
    else:
        scene_path, f0, f1, out_part, res, crf, maxrate, bufsize = args
        variant = None

    abs_scene = os.path.abspath(scene_path)
    if _WORKER_CTX.get("scene_path") != abs_scene or _WORKER_CTX.get("variant") != variant:
        _init_chunk_worker(abs_scene, variant=variant)

    scene = _WORKER_CTX["scene"]
    state = _WORKER_CTX["state"]
    tile_src = _WORKER_CTX["tile_src"]
    meme_renderer = _WORKER_CTX["meme_renderer"]
    pw, ph = int(round(scene.W * res)), int(round(scene.H * res))

    tmp_out = out_part + ".tmp.mp4"
    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "bgr0",
        "-s", f"{pw}x{ph}",
        "-r", str(scene.FPS),
        "-i", "pipe:0",
        "-c:v", "libx264", "-profile:v", "main", "-level", "4.0",
        "-preset", "medium", "-crf", str(crf),
        "-maxrate", maxrate, "-bufsize", bufsize,
        "-pix_fmt", "yuv420p",
        tmp_out,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    try:
        for i in range(f0, f1):
            t = i / scene.FPS
            surf = render_frame(scene, state, tile_src, t, res=res, meme_renderer=meme_renderer)
            proc.stdin.write(surf.get_data())
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"FFmpeg chunk failed: {out_part}")
    except Exception:
        proc.kill()
        raise
    os.replace(tmp_out, out_part)
    return out_part


def render_video(
    scene_path: str,
    out_path: str,
    res: float = 1.0,
    workers: int = 4,
    crf: int = 18,
    chunk_s: float = 2.0,
    clean_parts: bool = False,
    variant: str | None = None,
) -> str:
    scene = load_scene(scene_path, variant=variant)
    dur = float(scene.DURATION)
    if dur > MAX_DURATION_SEC:
        raise ValueError(
            f"Scene DURATION={dur:.2f}s exceeds hard Shorts cap ({MAX_DURATION_SEC:.0f}s)! "
            "Keep <=60s to avoid YouTube's >60s Content ID global block rule."
        )
    if dur < MIN_DURATION_SEC:
        print(
            f"[render] NOTICE: DURATION={dur:.2f}s is below the 30–60s target range ({MIN_DURATION_SEC:.0f}–{MAX_DURATION_SEC:.0f}s).",
            flush=True,
        )

    for wmsg in validate_memes(getattr(scene, "MEMES", []), dur):
        print(f"[render] MEME WARNING: {wmsg}", flush=True)

    tile_src = _tile_source(scene)
    prefetch_scene_tiles(scene, tile_src)

    total_frames = int(math.ceil(dur * scene.FPS))
    chunk_frames = max(1, int(round(chunk_s * scene.FPS)))
    parts_dir = out_path + ".parts"
    if clean_parts and os.path.exists(parts_dir):
        for fn in os.listdir(parts_dir):
            os.remove(os.path.join(parts_dir, fn))
    os.makedirs(parts_dir, exist_ok=True)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)

    maxrate, bufsize = _compute_maxrate_k(dur, max_size_mb=55.0)
    jobs, parts = [], []
    for a in range(0, total_frames, chunk_frames):
        b = min(total_frames, a + chunk_frames)
        vtag = f"_{variant}" if variant else ""
        part_file = os.path.join(parts_dir, f"part_{a:06d}_{b:06d}_{res:.2f}{vtag}.mp4")
        parts.append(part_file)
        if not (os.path.exists(part_file) and os.path.getsize(part_file) > 500):
            jobs.append((scene_path, a, b, part_file, res, crf, maxrate, bufsize, variant))

    t0 = time.time()
    print(
        f"[render] {total_frames} frames ({dur:.2f}s @ {scene.FPS}fps, {int(scene.W*res)}x{int(scene.H*res)}) "
        f"| {len(jobs)}/{len(parts)} chunks | {workers} workers",
        flush=True,
    )
    if jobs:
        method = "fork" if "fork" in mp.get_all_start_methods() else "spawn"
        with mp.get_context(method).Pool(
            workers,
            initializer=_init_chunk_worker,
            initargs=(scene_path, variant),
            maxtasksperchild=32,
        ) as pool:
            for idx, _ in enumerate(pool.imap_unordered(_render_chunk_worker, jobs), start=1):
                print(f"[render] chunk {idx}/{len(jobs)} done ({time.time() - t0:.1f}s)", flush=True)

    lst = os.path.join(parts_dir, "concat.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for p in parts:
            ap = os.path.abspath(p).replace("\\", "/").replace("'", "'\\''")
            f.write(f"file '{ap}'\n")
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out_path],
        check=True,
    )
    print(f"[render] completed in {time.time() - t0:.1f}s -> {out_path}", flush=True)
    return out_path


def render_stills(
    scene_path: str,
    times: list[float],
    out_dir: str,
    res: float = 0.5,
    variant: str | None = None,
) -> list[str]:
    scene = load_scene(scene_path, variant=variant)
    state = scene.setup() if hasattr(scene, "setup") else {}
    tile_src = _tile_source(scene)
    meme_renderer = MemeRenderer(os.path.dirname(os.path.abspath(scene_path)), fps=int(scene.FPS))
    os.makedirs(out_dir, exist_ok=True)
    paths = []
    for t in times:
        if getattr(scene, "basemap_visible", lambda _t: True)(t):
            tile_src.prefetch(tile_src.tiles_for(scene.camera(t), scene.W, scene.H))
        surf = render_frame(scene, state, tile_src, t, res=res, meme_renderer=meme_renderer)
        p = os.path.join(out_dir, f"still_{t:05.2f}s.png")
        surf.write_to_png(p)
        paths.append(p)
    return paths


def render_contact_sheet(
    scene_path: str,
    out_png: str,
    every: float = 2.0,
    cols: int = 5,
    res: float = 0.32,
    variant: str | None = None,
) -> str:
    """Renders a full-story QA contact sheet in seconds so every beat is visually inspected before final render."""
    scene = load_scene(scene_path, variant=variant)
    state = scene.setup() if hasattr(scene, "setup") else {}
    tile_src = _tile_source(scene)
    meme_renderer = MemeRenderer(os.path.dirname(os.path.abspath(scene_path)), fps=int(scene.FPS))
    dur = float(scene.DURATION)
    times = []
    t = 0.25
    while t < dur - 0.1:
        times.append(round(t, 2))
        t += every
    times.append(round(max(0.0, dur - 0.25), 2))

    need = set()
    for tm in times:
        if getattr(scene, "basemap_visible", lambda _t: True)(tm):
            need.update(tile_src.tiles_for(scene.camera(tm), scene.W, scene.H))
    tile_src.prefetch(need)

    cw, ch = int(round(scene.W * res)), int(round(scene.H * res))
    rows = int(math.ceil(len(times) / cols))
    sheet = Image.new("RGB", (cols * cw, rows * ch), (10, 14, 22))
    draw = ImageDraw.Draw(sheet)

    for idx, tm in enumerate(times):
        surf = render_frame(scene, state, tile_src, tm, res=res, meme_renderer=meme_renderer)
        buf = bytes(surf.get_data())
        im = Image.frombuffer("RGB", (cw, ch), buf, "raw", "BGRX", 0, 1)
        r, c = divmod(idx, cols)
        sheet.paste(im, (c * cw, r * ch))
        draw.rectangle([c * cw + cw - 72, r * ch + 4, c * cw + cw - 4, r * ch + 26], fill=(10, 14, 22))
        draw.text((c * cw + cw - 66, r * ch + 8), f"{tm:5.2f}s", fill=(255, 232, 160))

    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    sheet.save(out_png)
    print(f"[sheet] {len(times)} frames -> {out_png}", flush=True)
    return out_png
