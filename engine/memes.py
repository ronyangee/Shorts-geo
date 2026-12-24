"""Atlas Shorts × agent-memes bridge: Vlipsy / local meme clip search, vertical PiP/cut compositing,
credit sidecar harvesting, and YouTube Reused-Content safety guardrails.

Reference: https://github.com/exdzy/agent-memes
Rules enforced:
- Never hardcode or commit API keys (read VLIPSY_API_KEY from env or gitignored .env only).
- Keep Vlipsy watermarks intact by default.
- Harvest `.meme.json` sidecars into `credits.txt` automatically.
- Warn if meme ratio exceeds 20% of runtime or any single cutaway exceeds 3.5s (Reused Content safety).
- Built-in `comic:<mood>` zero-copyright editorial reaction cutaways work out of the box even offline.
"""
from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
from dataclasses import dataclass

import cairo
import numpy as np
from PIL import Image, ImageFilter

from . import ease as E
from . import sprites as SP
from .canvas import hex2rgb
from .geo import ROOT
from .typography import paint_text

MAX_SINGLE_MEME_SEC = 3.5
MAX_MEME_RATIO = 0.20
DEFAULT_LOCAL_MEMES_DIR = os.path.join(ROOT, "assets", "memes")


def _agent_memes_cmd() -> list[str]:
    if shutil.which("agent-memes"):
        return ["agent-memes"]
    if shutil.which("uvx"):
        return ["uvx", "--from", "git+https://github.com/exdzy/agent-memes", "agent-memes"]
    raise RuntimeError(
        "Neither `agent-memes` nor `uvx` is installed. "
        "Install with: `uv tool install git+https://github.com/exdzy/agent-memes`."
    )


def _merged_local_dirs_env(env: dict[str, str]) -> str:
    dirs: list[str] = []
    existing = env.get("AGENT_MEMES_LOCAL_DIRS", "").strip()
    if existing:
        dirs.extend([d.strip() for d in existing.split(os.pathsep) if d.strip()])
    if os.path.isdir(DEFAULT_LOCAL_MEMES_DIR) and DEFAULT_LOCAL_MEMES_DIR not in dirs:
        dirs.append(DEFAULT_LOCAL_MEMES_DIR)
    return os.pathsep.join(dirs)


def run_agent_memes(args: list[str], extra_env: dict[str, str] | None = None) -> dict:
    """Invokes the agent-memes CLI with repo assets/memes/ auto-wired into AGENT_MEMES_LOCAL_DIRS."""
    cmd = _agent_memes_cmd() + args
    env = os.environ.copy()
    local_dirs = _merged_local_dirs_env(env)
    if local_dirs:
        env["AGENT_MEMES_LOCAL_DIRS"] = local_dirs
    if extra_env:
        env.update(extra_env)
    proc = subprocess.run(cmd, capture_output=True, text=True, env=env)
    raw = (proc.stdout or "").strip()
    if raw:
        for line in reversed(raw.splitlines()):
            line = line.strip()
            if line.startswith("{") and line.endswith("}"):
                return json.loads(line)
    return {
        "ok": False,
        "error": {
            "code": "cli_error",
            "message": f"agent-memes exited with code {proc.returncode}",
            "stderr": (proc.stderr or "").strip()[-800:],
        },
    }


def collect_meme_credits(project_dir: str) -> list[str]:
    """Reads all `*.meme.json` credit sidecars from `<project>/assets/memes` and shared `assets/memes`."""
    credits: list[str] = []
    seen: set[str] = set()
    for memes_dir in (os.path.join(project_dir, "assets", "memes"), DEFAULT_LOCAL_MEMES_DIR):
        if not os.path.isdir(memes_dir):
            continue
        for fn in sorted(os.listdir(memes_dir)):
            if not fn.endswith(".meme.json"):
                continue
            fp = os.path.join(memes_dir, fn)
            try:
                with open(fp, encoding="utf-8") as f:
                    meta = json.load(f)
            except Exception:
                continue
            credit = meta.get("credit") or meta.get("attribution")
            if not credit:
                title = meta.get("title") or os.path.splitext(fn)[0]
                src = meta.get("from") or meta.get("source") or "Vlipsy / local clip"
                url = meta.get("url") or meta.get("ref") or ""
                credit = f'"{title}" ({src})' + (f" — {url}" if url else "")
            line = str(credit)
            if line not in seen:
                seen.add(line)
                credits.append(line)
    return credits


def validate_memes(memes: list[dict], total_duration: float) -> list[str]:
    """Validates meme placements against YouTube Reused Content & timing safety rules."""
    warnings: list[str] = []
    if not memes or total_duration <= 0:
        return warnings
    total_meme_sec = 0.0
    for idx, m in enumerate(memes):
        dur = float(m.get("duration", 2.0))
        at = float(m.get("at", 0.0))
        total_meme_sec += max(0.0, dur)
        if dur > MAX_SINGLE_MEME_SEC:
            warnings.append(
                f"Meme #{idx + 1} at {at:.1f}s is {dur:.1f}s (> {MAX_SINGLE_MEME_SEC}s recommended max for Reused Content safety)."
            )
        if at + dur > total_duration + 0.05:
            warnings.append(
                f"Meme #{idx + 1} ({at:.1f}s..{at + dur:.1f}s) extends past video DURATION ({total_duration:.1f}s)."
            )
    ratio = total_meme_sec / total_duration
    if ratio > MAX_MEME_RATIO:
        warnings.append(
            f"Total meme time is {total_meme_sec:.1f}s ({ratio * 100:.0f}% > {MAX_MEME_RATIO * 100:.0f}% limit). "
            "Keep original map narrative >= 80% for YouTube monetization compliance."
        )
    return warnings


def probe_has_audio(path: str) -> bool:
    if not path or not os.path.exists(path):
        return False
    try:
        out = subprocess.check_output(
            [
                "ffprobe", "-v", "error", "-select_streams", "a",
                "-show_entries", "stream=codec_type", "-of", "csv=p=0", path,
            ],
            text=True,
        ).strip()
        return bool(out)
    except Exception:
        return False


def resolve_meme_path(project_dir: str, src: str) -> str | None:
    """Resolves a meme video/GIF path relative to project_dir, shared assets/memes, or AGENT_MEMES_LOCAL_DIRS."""
    if not src or src.startswith("comic:"):
        return None
    if os.path.isabs(src) and os.path.exists(src):
        return src
    for cand in (
        os.path.join(project_dir, src),
        os.path.join(project_dir, "assets", "memes", src),
        os.path.join(ROOT, src),
        os.path.join(DEFAULT_LOCAL_MEMES_DIR, src),
    ):
        if os.path.exists(cand):
            return os.path.abspath(cand)
    local_dirs = os.environ.get("AGENT_MEMES_LOCAL_DIRS", "")
    for d in local_dirs.split(os.pathsep):
        d = d.strip()
        if d:
            cand = os.path.join(d, src)
            if os.path.exists(cand):
                return os.path.abspath(cand)
    return None


@dataclass
class _DecodedClip:
    frames: list[cairo.ImageSurface]
    w: int
    h: int
    fps: int


class MemeRenderer:
    """Decodes and caches video/GIF meme frames once per worker process and composites PiP/cut/comic memes."""

    def __init__(self, project_dir: str, fps: int = 30):
        self.project_dir = project_dir
        self.fps = fps
        self._cache: dict[tuple[str, int, int, float], _DecodedClip] = {}

    def _load_clip(self, path: str, target_w: int, target_h: int, duration: float, blur_bg: bool) -> _DecodedClip:
        key = (path, target_w, target_h, round(duration, 2))
        if key in self._cache:
            return self._cache[key]

        n_frames = max(1, int(math.ceil(duration * self.fps)))
        if blur_bg:
            # 9:16 vertical blurred pillarbox (matches `agent-memes convert --preset vertical`)
            vf = (
                f"fps={self.fps},"
                f"split[bg][fg];"
                f"[bg]scale={target_w}:{target_h}:force_original_aspect_ratio=increase,"
                f"crop={target_w}:{target_h},boxblur=24:6[b];"
                f"[fg]scale={target_w}:{target_h}:force_original_aspect_ratio=decrease[f];"
                f"[b][f]overlay=(W-w)/2:(H-h)/2"
            )
        else:
            vf = (
                f"fps={self.fps},"
                f"scale={target_w}:{target_h}:force_original_aspect_ratio=increase,"
                f"crop={target_w}:{target_h}"
            )

        cmd = [
            "ffmpeg", "-v", "error", "-stream_loop", "-1",
            "-i", path,
            "-t", f"{duration + 0.1:.3f}",
            "-vf", vf,
            "-f", "rawvideo", "-pix_fmt", "bgra",
            "pipe:1",
        ]
        raw = subprocess.check_output(cmd)
        frame_bytes = target_w * target_h * 4
        frames: list[cairo.ImageSurface] = []
        for idx in range(min(n_frames, len(raw) // frame_bytes)):
            chunk = np.frombuffer(raw, dtype=np.uint8, count=frame_bytes, offset=idx * frame_bytes).copy()
            tmp = cairo.ImageSurface.create_for_data(memoryview(chunk), cairo.FORMAT_ARGB32, target_w, target_h)
            owned = cairo.ImageSurface(cairo.FORMAT_ARGB32, target_w, target_h)
            c = cairo.Context(owned)
            c.set_source_surface(tmp, 0, 0)
            c.paint()
            frames.append(owned)

        clip = _DecodedClip(frames=frames, w=target_w, h=target_h, fps=self.fps)
        self._cache[key] = clip
        return clip

    def draw(self, fr, memes: list[dict]) -> None:
        """Draws any meme entry active at `fr.t` onto the PyCairo frame."""
        if not memes:
            return
        t = fr.t
        for m in memes:
            at = float(m.get("at", 0.0))
            dur = float(m.get("duration", 2.0))
            if t < at or t > at + dur or dur <= 0:
                continue
            p = (t - at) / dur
            src = str(m.get("src", "comic:shocked"))
            mode = str(m.get("mode", "pip")).lower()
            top_text = str(m.get("top_text", ""))
            bottom_text = str(m.get("bottom_text", ""))
            y_center = float(m.get("y", 860.0))

            # Built-in zero-copyright editorial comic reaction cutaway
            if src.startswith("comic:"):
                mood = src.split(":", 1)[1].strip() or "shocked"
                SP.comic_reaction_cutaway(
                    fr,
                    top_text=top_text,
                    bottom_text=bottom_text,
                    mood=mood,
                    role=str(m.get("role", "citizen")),
                    progress=p,
                    mode="cut" if mode == "cut" else "pip",
                    bg_hex=str(m.get("bg", "#1C2434")),
                    accent_hex=str(m.get("accent", "#F5BE38")),
                    y_center=y_center,
                )
                continue

            # Real video / GIF meme fetched via agent-memes or local clip folder
            clip_path = resolve_meme_path(self.project_dir, src)
            if not clip_path:
                # Graceful fallback to comic reaction if clip file isn't downloaded yet
                SP.comic_reaction_cutaway(
                    fr,
                    top_text=top_text or "MEME",
                    bottom_text=bottom_text,
                    mood="shocked",
                    progress=p,
                    mode="cut" if mode == "cut" else "pip",
                    y_center=y_center,
                )
                continue

            if mode == "cut":
                tw, th = int(fr.W), int(fr.H)
                clip = self._load_clip(clip_path, tw, th, dur, blur_bg=True)
                if not clip.frames:
                    continue
                fi = min(len(clip.frames) - 1, int(p * len(clip.frames)))
                c = fr.ctx
                c.save()
                c.set_source_surface(clip.frames[fi], 0, 0)
                c.paint()
                if top_text:
                    paint_text(
                        c, top_text, fr.W * 0.5, 390, anchor="center",
                        family="gmarket_bold", size=68, fill=(255, 255, 255, 255),
                        stroke_width=9, stroke_fill=(14, 18, 26, 250),
                    )
                if bottom_text:
                    paint_text(
                        c, bottom_text, fr.W * 0.5, 1340, anchor="center",
                        family="gmarket_bold", size=72, fill=(255, 212, 76, 255),
                        stroke_width=9, stroke_fill=(14, 18, 26, 250),
                    )
                c.restore()
            else:
                # Framed editorial PiP or Overlay over the live map!
                tw, th = int(m.get("width", 680)), int(m.get("height", 440))
                clip = self._load_clip(clip_path, tw, th, dur, blur_bg=False)
                if not clip.frames:
                    continue
                fi = min(len(clip.frames) - 1, int(p * len(clip.frames)))
                env_in = E.clamp(p / 0.14)
                env_out = E.clamp((1.0 - p) / 0.14)
                alpha = min(env_in, env_out)
                sx, sy = E.squash_stretch(env_in, strength=0.20) if env_in < 0.99 else (1.0, 1.0)

                c = fr.ctx
                c.save()
                if mode == "overlay":
                    c.set_source_rgba(0.04, 0.06, 0.11, 0.45 * alpha)
                    c.rectangle(0, 0, fr.W, fr.H)
                    c.fill()
                c.translate(fr.W * 0.5, y_center)
                c.scale(sx, sy)
                c.push_group()

                # Drop shadow
                SP._rounded_rect(c, -tw * 0.5, -th * 0.5 + 16, tw, th, 22)
                c.set_source_rgba(0.02, 0.04, 0.08, 0.58)
                c.fill()

                # Clipped video frame
                c.save()
                SP._rounded_rect(c, -tw * 0.5, -th * 0.5, tw, th, 22)
                c.clip()
                c.set_source_surface(clip.frames[fi], -tw * 0.5, -th * 0.5)
                c.paint()
                c.restore()

                # Editorial double border
                SP._rounded_rect(c, -tw * 0.5, -th * 0.5, tw, th, 22)
                c.set_source_rgb(*hex2rgb("#F7F3E9"))
                c.set_line_width(8.0)
                c.stroke_preserve()
                c.set_source_rgb(*hex2rgb("#141821"))
                c.set_line_width(3.0)
                c.stroke()

                if top_text:
                    paint_text(
                        c, top_text, 0, -th * 0.5 - 36, anchor="center",
                        family="gmarket_bold", size=46, fill=(255, 255, 255, 255),
                        stroke_width=7, stroke_fill=(14, 18, 26, 248),
                    )
                if bottom_text:
                    paint_text(
                        c, bottom_text, 0, th * 0.5 + 42, anchor="center",
                        family="gmarket_bold", size=50, fill=(255, 212, 76, 255),
                        stroke_width=8, stroke_fill=(14, 18, 26, 248),
                    )

                c.pop_group_to_source()
                c.paint_with_alpha(alpha)
                c.restore()
