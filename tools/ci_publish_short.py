#!/usr/bin/env python3
"""Unattended GitHub Actions publisher for Atlas Geo Shorts (`projects/<slug>/publish_request.json`).

Architecture:
- Antigravity unattended cron triggers only have `github.com` plugin egress, so they draft & critique
  `script.txt`, `metadata.json`, dynamic-timing `scene.py`, and `publish_request.json`, then push to `main`.
- GitHub Actions (`publish_short.yml`) has unrestricted egress and runs this script to:
  1. Fetch declared verified assets (GIPHY memes / Wikimedia photos / local repo copies).
  2. Synthesize Gemini TTS (`vo/voice.wav`) + Whisper word timestamps (`vo/words.json`).
  3. Render contact sheet + final 1080x1920 30fps MP4 (`make.py final --clean`).
  4. Enforce ALL 9 pre-publish QA gates (`make.py check`) — abort without uploading on any failure.
  5. Upload to `@jigoojelly-shorts` (scheduled if >=15 min before `publish_at_kst`, else immediate public).
  6. Update `data/upload_schedule.json` `history[]`, remove `publish_request.json`, and clean temp files.

Security:
- Never prints `.env` or any secret value.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KST = timezone(timedelta(hours=9))
SCHEDULE_PATH = os.path.join(ROOT, "data", "upload_schedule.json")


def _run(cmd: list[str], capture: bool = False) -> subprocess.CompletedProcess:
    print(f"[ci-publish] $ {' '.join(cmd)}", flush=True)
    return subprocess.run(
        cmd,
        cwd=ROOT,
        text=True,
        capture_output=capture,
        check=True,
    )


def find_pending_requests(explicit_slug: str | None = None) -> list[str]:
    if explicit_slug:
        req = os.path.join(ROOT, "projects", explicit_slug, "publish_request.json")
        if not os.path.exists(req):
            raise FileNotFoundError(f"publish_request.json not found for slug={explicit_slug!r}: {req}")
        return [req]
    return sorted(glob.glob(os.path.join(ROOT, "projects", "*", "publish_request.json")))


def load_schedule() -> dict:
    if not os.path.exists(SCHEDULE_PATH):
        return {"history": [], "topic_backlog": []}
    with open(SCHEDULE_PATH, encoding="utf-8") as f:
        return json.load(f)


def is_already_published(schedule: dict, slug: str) -> bool:
    return any(item.get("slug") == slug for item in schedule.get("history", []))


def resolve_publish_args(publish_at_kst: str | None, now_utc: datetime | None = None) -> tuple[list[str], str, str, str]:
    """Determines whether to schedule (`--publish-at`) or publish immediately (`--privacy public`).

    Returns `(cli_args, privacy_status, effective_publish_kst, effective_publish_utc)`.
    """
    now = now_utc or datetime.now(timezone.utc)
    now_kst = now.astimezone(KST)
    if publish_at_kst:
        target = datetime.fromisoformat(publish_at_kst)
        target_utc = target.astimezone(timezone.utc)
        if target_utc - now >= timedelta(minutes=15):
            return (
                ["--publish-at", target.astimezone(KST).isoformat(timespec="seconds")],
                "scheduled_public",
                target.astimezone(KST).isoformat(timespec="seconds"),
                target_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
    return (
        ["--privacy", "public"],
        "public",
        now_kst.isoformat(timespec="seconds"),
        now.strftime("%Y-%m-%dT%H:%M:%SZ"),
    )


def fetch_declared_assets(slug: str, assets_spec: list[dict]) -> None:
    proj_dir = os.path.join(ROOT, "projects", slug)
    for spec in assets_spec or []:
        kind = str(spec.get("type", "")).strip().lower()
        if kind == "meme":
            name = spec["name"]
            ref = spec["ref"]
            dst = os.path.join(proj_dir, "assets", "memes", f"{name}.mp4")
            if not os.path.exists(dst):
                _run([sys.executable, "make.py", "meme", "fetch", slug, ref, "--name", name])
        elif kind == "wikimedia":
            name = spec["name"]
            title = spec["title"]
            existing = glob.glob(os.path.join(proj_dir, "assets", "cutouts", f"{name}.*"))
            if not [p for p in existing if not p.endswith(".asset.json")]:
                cmd = [sys.executable, "make.py", "asset", "fetch", slug, title, "--name", name]
                if spec.get("cutout"):
                    cmd.append("--cutout")
                _run(cmd)
        elif kind == "copy":
            src = os.path.join(ROOT, spec["from"])
            dst = os.path.join(proj_dir, spec["to"])
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if not os.path.exists(dst) and os.path.exists(src):
                shutil.copy2(src, dst)
                src_sidecar = os.path.splitext(src)[0] + ".asset.json"
                dst_sidecar = os.path.splitext(dst)[0] + ".asset.json"
                if os.path.exists(src_sidecar) and not os.path.exists(dst_sidecar):
                    shutil.copy2(src_sidecar, dst_sidecar)


def apply_word_fixes(proj_dir: str, fixes: dict[str, str] | None) -> None:
    if not fixes:
        return
    words_path = os.path.join(proj_dir, "vo", "words.json")
    if not os.path.exists(words_path):
        return
    with open(words_path, encoding="utf-8") as f:
        words = json.load(f)
    changed = False
    for w in words:
        cur = str(w.get("word", ""))
        if cur in fixes:
            w["word"] = fixes[cur]
            changed = True
    if changed:
        with open(words_path, "w", encoding="utf-8") as f:
            json.dump(words, f, ensure_ascii=False, indent=2)


def parse_upload_json(stdout: str) -> dict:
    start = stdout.find("{")
    end = stdout.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise RuntimeError(f"Could not parse JSON from make.py upload output:\n{stdout}")
    return json.loads(stdout[start : end + 1])


def process_request(req_path: str, dry_run: bool = False) -> dict:
    with open(req_path, encoding="utf-8") as f:
        req = json.load(f)

    slug = str(req.get("slug") or os.path.basename(os.path.dirname(req_path))).strip()
    proj_dir = os.path.join(ROOT, "projects", slug)
    schedule = load_schedule()

    if is_already_published(schedule, slug) and not dry_run:
        print(f"[ci-publish] skip: {slug} is already recorded in data/upload_schedule.json", flush=True)
        os.remove(req_path)
        return {"slug": slug, "status": "already_published"}

    # 1. Fetch verified media assets declared in publish_request.json
    fetch_declared_assets(slug, req.get("assets", []))

    # 2. Generate Gemini TTS + Whisper word timestamps if voice.wav is not yet present
    voice_wav = os.path.join(proj_dir, "vo", "voice.wav")
    voice_name = str(req.get("voice") or "korean_20s_casual")
    if not os.path.exists(voice_wav):
        _run([sys.executable, "make.py", "tts", slug, "--voice", voice_name])
    words_json = os.path.join(proj_dir, "vo", "words.json")
    if not os.path.exists(words_json):
        _run([sys.executable, "make.py", "align", slug])
    apply_word_fixes(proj_dir, req.get("word_fixes"))

    # 3. Render QA contact sheet + 9:16 custom thumbnail + final 1080x1920 MP4
    _run([sys.executable, "make.py", "sheet", slug, "--every", "2.5"])
    _run([sys.executable, "make.py", "thumbnail", slug])
    _run([sys.executable, "make.py", "final", slug, "--clean"])

    # 4. Enforce ALL 9 pre-publish QA gates (abort on any failure)
    _run([sys.executable, "make.py", "check", slug])

    if dry_run:
        print(f"[ci-publish] dry_run=True -> skipping YouTube upload for {slug}", flush=True)
        return {"slug": slug, "status": "dry_run_passed"}

    # 5. Upload to YouTube Shorts
    pub_args, privacy_status, pub_kst, pub_utc = resolve_publish_args(req.get("publish_at_kst"))
    res = _run([sys.executable, "make.py", "upload", slug, *pub_args], capture=True)
    print(res.stdout, flush=True)
    up = parse_upload_json(res.stdout)

    # 6. Record upload in data/upload_schedule.json + remove publish_request.json + clean temps
    schedule = load_schedule()
    schedule["updated_at"] = datetime.now(KST).isoformat(timespec="seconds")
    schedule.setdefault("history", []).append(
        {
            "slug": slug,
            "slot": int(req.get("slot", 1)),
            "video_id": up["video_id"],
            "url": up["url"],
            "title": up["title"],
            "privacy_status": privacy_status,
            "publish_at_kst": pub_kst,
            "publish_at_utc": pub_utc,
            "theme": str(req.get("theme", "")),
        }
    )
    with open(SCHEDULE_PATH, "w", encoding="utf-8") as f:
        json.dump(schedule, f, ensure_ascii=False, indent=2)
        f.write("\n")

    if os.path.exists(req_path):
        os.remove(req_path)

    for tmp in (
        os.path.join(proj_dir, "stills"),
        os.path.join(proj_dir, "sfx.wav"),
        os.path.join(ROOT, "out", f"{slug}_video.mp4.parts"),
    ):
        if os.path.isdir(tmp):
            shutil.rmtree(tmp, ignore_errors=True)
        elif os.path.exists(tmp):
            os.remove(tmp)

    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as sf:
            sf.write(
                f"### Published `{slug}` (Slot {req.get('slot', 1)})\n"
                f"- **Title**: {up['title']}\n"
                f"- **URL**: {up['url']}\n"
                f"- **Status**: `{privacy_status}` (`{pub_kst}`)\n"
                f"- **Size**: {up.get('size_mb')} MB\n"
            )

    return {
        "slug": slug,
        "status": "published",
        "video_id": up["video_id"],
        "url": up["url"],
        "privacy_status": privacy_status,
        "publish_at_kst": pub_kst,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="CI unattended renderer & YouTube Shorts publisher")
    ap.add_argument("--slug", default="", help="Optional single project slug (defaults to all pending publish_request.json)")
    ap.add_argument("--dry-run", action="store_true", help="Render & run 9-gate QA without uploading to YouTube")
    args = ap.parse_args()

    reqs = find_pending_requests(args.slug.strip() or None)
    if not reqs:
        print("[ci-publish] No pending projects/*/publish_request.json found; nothing to do.")
        return

    results = []
    for req_path in reqs:
        results.append(process_request(req_path, dry_run=args.dry_run))
    print(json.dumps({"ok": True, "results": results}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
