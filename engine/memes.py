"""Atlas Shorts × Real Reaction Memes: GIPHY API + Vlipsy (`agent-memes`) + local clip bridge,
vertical PiP/cut compositing, credit sidecar harvesting, and YouTube Reused-Content safety guardrails.

References:
- GIPHY API: https://developers.giphy.com/docs/api/
- agent-memes (Vlipsy / local): https://github.com/exdzy/agent-memes

Rules enforced:
- Never hardcode, print, or commit API keys (read GIPHY_API_KEY / VLIPSY_API_KEY from env or gitignored .env only).
- NEVER substitute AI-generated images for real reaction memes.
- Always preview real clips visually (contact sheet) before placing them in a scene.
- Harvest `.meme.json` sidecars into `credits.txt` automatically (including "Powered By GIPHY").
- Warn if meme ratio exceeds 20% of runtime or any single cutaway exceeds 3.5s (Reused Content safety).
"""
from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass

import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import ease as E
from . import sprites as SP
from .canvas import hex2rgb
from .geo import ROOT
from .typography import paint_text

MAX_SINGLE_MEME_SEC = 3.5
MAX_MEME_RATIO = 0.20
DEFAULT_LOCAL_MEMES_DIR = os.path.join(ROOT, "assets", "memes")
GIPHY_API_BASE = "https://api.giphy.com/v1/gifs"


def load_env_secret(var_name: str) -> str:
    """Reads an API key from os.environ or gitignored `.env` without ever printing it."""
    val = os.environ.get(var_name, "").strip()
    if val:
        return val
    for env_path in (os.path.join(ROOT, ".env"), os.path.abspath(".env")):
        if os.path.exists(env_path):
            with open(env_path, encoding="utf-8") as f:
                for line in f:
                    s = line.strip()
                    if s.startswith(f"{var_name}=") and not s.startswith("#"):
                        v = s.split("=", 1)[1].strip().strip('"').strip("'")
                        if v:
                            return v
    return ""


def _sanitize_slug(text: str, fallback: str = "meme") -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", (text or "").strip().lower()).strip("_")
    return (slug[:42] or fallback)


def _giphy_request(path: str, params: dict[str, str | int] | None = None) -> dict:
    key = load_env_secret("GIPHY_API_KEY")
    if not key:
        raise RuntimeError(
            "GIPHY_API_KEY is not set. Add `GIPHY_API_KEY=...` to gitignored `.env` or export it in your shell."
        )
    q = dict(params or {})
    q["api_key"] = key
    url = f"{GIPHY_API_BASE}{path}?{urllib.parse.urlencode(q)}"
    req = urllib.request.Request(url, headers={"User-Agent": "AtlasShorts/2.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"GIPHY API HTTP {e.code}: {e.reason}") from None
    except urllib.error.URLError as e:
        raise RuntimeError(f"GIPHY API network error: {e.reason}") from None


def _extract_giphy_item(raw: dict) -> dict:
    gid = str(raw.get("id", "")).strip()
    imgs = raw.get("images") or {}
    orig = imgs.get("original") or {}
    down_med = imgs.get("downsized_medium") or {}
    fixed_h = imgs.get("fixed_height") or {}
    still_480 = imgs.get("480w_still") or imgs.get("original_still") or {}

    mp4_url = (
        orig.get("mp4")
        or down_med.get("mp4")
        or fixed_h.get("mp4")
        or ""
    )
    gif_url = orig.get("url") or fixed_h.get("url") or ""
    w = int(orig.get("width") or fixed_h.get("width") or 0)
    h = int(orig.get("height") or fixed_h.get("height") or 0)
    return {
        "provider": "giphy",
        "id": gid,
        "ref": f"giphy:{gid}",
        "title": str(raw.get("title") or "").strip() or f"GIPHY {gid}",
        "url": str(raw.get("url") or f"https://giphy.com/gifs/{gid}"),
        "username": str(raw.get("username") or ""),
        "rating": str(raw.get("rating") or ""),
        "width": w,
        "height": h,
        "mp4_url": mp4_url,
        "gif_url": gif_url,
        "preview_still": str(still_480.get("url") or ""),
        "source_tld": str(raw.get("source_tld") or ""),
    }


def giphy_search(
    query: str,
    limit: int = 8,
    rating: str = "pg-13",
    lang: str = "en",
    offset: int = 0,
) -> dict:
    """Searches real reaction GIF/MP4 clips on GIPHY."""
    data = _giphy_request(
        "/search",
        {
            "q": query,
            "limit": max(1, min(25, int(limit))),
            "offset": max(0, int(offset)),
            "rating": rating,
            "lang": lang,
        },
    )
    items = [_extract_giphy_item(it) for it in (data.get("data") or [])]
    # Keep only items that actually provide an MP4 or GIF download URL
    items = [it for it in items if it["mp4_url"] or it["gif_url"]]
    return {
        "ok": True,
        "provider": "giphy",
        "query": query,
        "count": len(items),
        "items": items,
    }


def giphy_get(ref_or_id: str) -> dict:
    gid = ref_or_id.split(":", 1)[1] if ref_or_id.startswith("giphy:") else ref_or_id
    gid = gid.strip().rstrip("/").split("-")[-1]
    data = _giphy_request(f"/{urllib.parse.quote(gid)}")
    raw = data.get("data")
    if not raw or not isinstance(raw, dict):
        raise RuntimeError(f"GIPHY clip not found: {ref_or_id}")
    return _extract_giphy_item(raw)


def _download_file(url: str, dest: str) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": "AtlasShorts/2.0"})
    with urllib.request.urlopen(req, timeout=30) as resp, open(dest, "wb") as f:
        shutil.copyfileobj(resp, f)


def giphy_preview(ref_or_id: str, out_path: str | None = None) -> dict:
    """Downloads a GIPHY clip temporarily and renders a 3-frame (start/mid/end) visual contact sheet PNG."""
    item = giphy_get(ref_or_id)
    dl_url = item["mp4_url"] or item["gif_url"]
    if not dl_url:
        raise RuntimeError(f"No downloadable media URL for {item['ref']}")

    preview_dir = os.path.join(tempfile.gettempdir(), "atlas_meme_previews")
    os.makedirs(preview_dir, exist_ok=True)
    sheet_path = out_path or os.path.join(preview_dir, f"giphy_{item['id']}_preview.png")

    with tempfile.TemporaryDirectory() as td:
        ext = ".mp4" if item["mp4_url"] else ".gif"
        media_p = os.path.join(td, f"clip{ext}")
        _download_file(dl_url, media_p)

        # Probe duration
        try:
            dur_s = subprocess.check_output(
                [
                    "ffprobe", "-v", "error", "-show_entries", "format=duration",
                    "-of", "default=noprint_wrappers=1:nokey=1", media_p,
                ],
                text=True,
            ).strip()
            dur = max(0.3, float(dur_s))
        except Exception:
            dur = 2.0

        thumbs: list[Image.Image] = []
        for idx, frac in enumerate((0.12, 0.50, 0.85)):
            t_pos = max(0.0, dur * frac)
            fp = os.path.join(td, f"f{idx}.png")
            subprocess.run(
                [
                    "ffmpeg", "-v", "error", "-y", "-ss", f"{t_pos:.3f}",
                    "-i", media_p, "-frames:v", "1", "-vf", "scale=360:-2", fp,
                ],
                check=False,
            )
            if os.path.exists(fp):
                thumbs.append(Image.open(fp).convert("RGB"))

        if not thumbs:
            raise RuntimeError(f"Failed to extract preview frames from {item['ref']}")

        tw = max(im.width for im in thumbs)
        th = max(im.height for im in thumbs)
        pad = 12
        header_h = 34
        canvas = Image.new("RGB", (tw * len(thumbs) + pad * (len(thumbs) + 1), th + header_h + pad * 2), (18, 22, 30))
        draw = ImageDraw.Draw(canvas)
        draw.text((pad, 8), f"{item['ref']} | {item['title'][:54]} ({dur:.2f}s, {item['width']}x{item['height']})", fill=(245, 220, 120))
        for i, im in enumerate(thumbs):
            x = pad + i * (tw + pad)
            y = header_h + pad + (th - im.height) // 2
            canvas.paste(im, (x, y))
        canvas.save(sheet_path)

    return {
        "ok": True,
        "provider": "giphy",
        "ref": item["ref"],
        "title": item["title"],
        "url": item["url"],
        "width": item["width"],
        "height": item["height"],
        "duration": round(dur, 2),
        "preview_sheet": sheet_path,
    }


def giphy_fetch(ref_or_id: str, out_dir: str, name: str | None = None) -> dict:
    """Downloads a real GIPHY MP4 clip into `out_dir` + writes a `.meme.json` credit sidecar."""
    item = giphy_get(ref_or_id)
    os.makedirs(out_dir, exist_ok=True)
    stem = _sanitize_slug(name, fallback="") if name else f"giphy_{item['id']}_{_sanitize_slug(item['title'], 'clip')}"
    mp4_path = os.path.join(out_dir, f"{stem}.mp4")

    if item["mp4_url"]:
        _download_file(item["mp4_url"], mp4_path)
    elif item["gif_url"]:
        with tempfile.TemporaryDirectory() as td:
            gif_p = os.path.join(td, "in.gif")
            _download_file(item["gif_url"], gif_p)
            subprocess.run(
                [
                    "ffmpeg", "-v", "error", "-y", "-i", gif_p,
                    "-movflags", "+faststart", "-pix_fmt", "yuv420p",
                    "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", mp4_path,
                ],
                check=True,
            )
    else:
        raise RuntimeError(f"No media URL found for {item['ref']}")

    credit_line = f'"{item["title"]}" (Powered By GIPHY) — {item["url"]}'
    sidecar = {
        "provider": "giphy",
        "id": item["id"],
        "ref": item["ref"],
        "title": item["title"],
        "from": "Powered By GIPHY",
        "url": item["url"],
        "username": item["username"],
        "rating": item["rating"],
        "width": item["width"],
        "height": item["height"],
        "credit": credit_line,
        "attribution": credit_line,
    }
    sidecar_path = os.path.join(out_dir, f"{stem}.meme.json")
    with open(sidecar_path, "w", encoding="utf-8") as f:
        json.dump(sidecar, f, ensure_ascii=False, indent=2)

    return {
        "ok": True,
        "provider": "giphy",
        "ref": item["ref"],
        "file": mp4_path,
        "filename": os.path.basename(mp4_path),
        "sidecar": sidecar_path,
        "credit": credit_line,
    }


def meme_doctor(online: bool = False) -> dict:
    """Checks GIPHY API, Vlipsy (`agent-memes`), and local `assets/memes/` readiness without leaking keys."""
    giphy_key = load_env_secret("GIPHY_API_KEY")
    vlipsy_key = load_env_secret("VLIPSY_API_KEY")
    local_files = (
        sorted(fn for fn in os.listdir(DEFAULT_LOCAL_MEMES_DIR) if fn.endswith((".mp4", ".gif", ".webm", ".mov")))
        if os.path.isdir(DEFAULT_LOCAL_MEMES_DIR)
        else []
    )
    res: dict = {
        "ok": bool(giphy_key or vlipsy_key or local_files),
        "giphy": {"configured": bool(giphy_key), "online_ok": None},
        "vlipsy": {"configured": bool(vlipsy_key)},
        "local_memes_dir": DEFAULT_LOCAL_MEMES_DIR,
        "local_clips": local_files,
    }
    if online and giphy_key:
        try:
            hit = giphy_search("shocked", limit=1)
            res["giphy"]["online_ok"] = bool(hit.get("ok") and hit.get("count", 0) >= 1)
        except Exception as e:
            res["giphy"]["online_ok"] = False
            res["giphy"]["error"] = str(e)
    return res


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
    """Invokes the agent-memes CLI with repo assets/memes/ and `.env` VLIPSY_API_KEY auto-wired."""
    cmd = _agent_memes_cmd() + args
    env = os.environ.copy()
    local_dirs = _merged_local_dirs_env(env)
    if local_dirs:
        env["AGENT_MEMES_LOCAL_DIRS"] = local_dirs
    vlipsy_key = load_env_secret("VLIPSY_API_KEY")
    if vlipsy_key and "VLIPSY_API_KEY" not in env:
        env["VLIPSY_API_KEY"] = vlipsy_key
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
