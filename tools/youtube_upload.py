"""Zero-dependency YouTube Data API v3 resumable uploader for Atlas Shorts.

Reads `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, and `YOUTUBE_REFRESH_TOKEN` from
process environment variables first, falling back to the gitignored repo `.env` file.
Never logs or prints secret credential values.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_ENV_PATH = os.path.join(ROOT, ".env")
TOKEN_URL = "https://oauth2.googleapis.com/token"
UPLOAD_INIT_URL = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"
DEFAULT_CHUNK_SIZE = 4 * 1024 * 1024  # 4 MiB (multiple of 256 KiB required by YouTube)
REQUIRED_VARS = ("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET", "YOUTUBE_REFRESH_TOKEN")


def load_env_vars(env_path: str = DEFAULT_ENV_PATH) -> dict[str, str]:
    """Loads YouTube OAuth env vars with `os.environ` taking precedence over `.env`."""
    file_vals: dict[str, str] = {}
    if env_path and os.path.exists(env_path):
        with open(env_path, encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                if k:
                    file_vals[k] = v

    out: dict[str, str] = {}
    for key in REQUIRED_VARS:
        val = os.environ.get(key)
        if not val:
            val = file_vals.get(key, "")
        if val:
            out[key] = val
    return out


def refresh_access_token(
    client_id: str,
    client_secret: str,
    refresh_token: str,
    timeout: float = 20.0,
) -> dict[str, Any]:
    """Exchanges an OAuth 2.0 refresh token for a short-lived Google access token."""
    payload = urllib.parse.urlencode(
        {
            "client_id": client_id,
            "client_secret": client_secret,
            "refresh_token": refresh_token,
            "grant_type": "refresh_token",
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        TOKEN_URL,
        data=payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raw_err = e.read().decode("utf-8", errors="replace")
        try:
            err_obj = json.loads(raw_err)
            code = str(err_obj.get("error", e.code))
            desc = str(err_obj.get("error_description", raw_err))
        except Exception:
            code, desc = str(e.code), raw_err
        hint = ""
        if code == "unauthorized_client":
            hint = (
                " (Hint: in OAuth 2.0 Playground, open the top-right gear icon, enable "
                "'Use your own OAuth credentials', enter your Client ID & Client Secret, "
                "and re-authorize Step 1 -> Step 2.)"
            )
        elif code == "invalid_grant":
            hint = (
                " (Hint: refresh token expired/revoked — switch OAuth consent screen "
                "from Testing to Production to avoid 7-day expiration, then re-issue.)"
            )
        raise RuntimeError(f"Google OAuth token refresh failed [{code}]: {desc}{hint}") from e

    if not data.get("access_token"):
        raise RuntimeError("Google OAuth token response missing access_token.")
    return data


def build_video_body(
    meta: dict[str, Any],
    privacy: str | None = None,
    publish_at: str | None = None,
) -> dict[str, Any]:
    """Maps a project `metadata.json` dict to YouTube `videos.insert` JSON payload."""
    title = str(meta.get("title", "")).strip()
    if not title:
        raise ValueError("metadata.json is missing a non-empty 'title'.")
    if len(title) > 100:
        raise ValueError(f"Video title exceeds YouTube 100-char limit ({len(title)} chars).")

    description = str(meta.get("description", "")).strip()
    hashtags = [str(h).strip() for h in meta.get("hashtags", []) if str(h).strip()]
    missing_ht = [h for h in hashtags if h not in description]
    if missing_ht:
        sep = "\n\n" if description else ""
        description = f"{description}{sep}{' '.join(missing_ht)}"

    raw_tags = meta.get("tags", [])
    tags: list[str] = []
    seen: set[str] = set()
    for t in raw_tags:
        clean = str(t).strip().lstrip("#")
        if clean and clean.lower() not in seen:
            seen.add(clean.lower())
            tags.append(clean)

    snippet: dict[str, Any] = {
        "title": title,
        "description": description,
        "categoryId": str(meta.get("categoryId", "27")),
        "defaultLanguage": str(meta.get("defaultLanguage", "ko")),
    }
    if tags:
        snippet["tags"] = tags

    if publish_at:
        effective_privacy = "private"
    else:
        effective_privacy = str(privacy or meta.get("privacyStatus", "unlisted")).lower()
    if effective_privacy not in ("public", "unlisted", "private"):
        raise ValueError(f"Invalid privacyStatus: {effective_privacy!r} (expected public|unlisted|private).")

    status: dict[str, Any] = {
        "privacyStatus": effective_privacy,
        "selfDeclaredMadeForKids": bool(meta.get("madeForKids", False)),
    }
    if isinstance(meta.get("containsSyntheticMedia"), bool):
        status["containsSyntheticMedia"] = meta["containsSyntheticMedia"]
    if publish_at:
        status["publishAt"] = str(publish_at).strip()

    return {"snippet": snippet, "status": status}


def upload_video(
    mp4_path: str,
    body: dict[str, Any],
    access_token: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    timeout: float = 120.0,
) -> dict[str, Any]:
    """Uploads an MP4 file to YouTube via the two-phase resumable upload protocol."""
    if not os.path.exists(mp4_path):
        raise FileNotFoundError(f"Video file not found: {mp4_path}")
    if chunk_size <= 0 or chunk_size % (256 * 1024) != 0:
        raise ValueError("chunk_size must be a positive multiple of 256 KiB.")

    total_size = os.path.getsize(mp4_path)
    if total_size <= 0:
        raise ValueError(f"Video file is empty: {mp4_path}")

    meta_bytes = json.dumps(body, ensure_ascii=False).encode("utf-8")
    init_req = urllib.request.Request(
        UPLOAD_INIT_URL,
        data=meta_bytes,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Length": str(total_size),
            "X-Upload-Content-Type": "video/mp4",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(init_req, timeout=timeout) as resp:
            upload_uri = resp.headers.get("Location") or resp.headers.get("location")
    except urllib.error.HTTPError as e:
        raw_err = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"YouTube resumable upload init failed (HTTP {e.code}): {raw_err}") from e

    if not upload_uri:
        raise RuntimeError("YouTube resumable upload init response missing Location header.")

    with open(mp4_path, "rb") as f:
        start = 0
        while start < total_size:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            end = start + len(chunk) - 1
            put_req = urllib.request.Request(
                upload_uri,
                data=chunk,
                headers={
                    "Content-Length": str(len(chunk)),
                    "Content-Type": "video/mp4",
                    "Content-Range": f"bytes {start}-{end}/{total_size}",
                },
                method="PUT",
            )
            try:
                with urllib.request.urlopen(put_req, timeout=timeout) as resp:
                    if resp.status in (200, 201):
                        return json.loads(resp.read().decode("utf-8"))
                    # Treat unexpected 308 from custom openers as resume-continue
                    if resp.status == 308:
                        start = end + 1
                        continue
                    raise RuntimeError(f"Unexpected YouTube upload HTTP status: {resp.status}")
            except urllib.error.HTTPError as e:
                if e.code == 308:
                    rng = e.headers.get("Range") or e.headers.get("range")
                    if rng and "-" in rng:
                        try:
                            start = int(rng.rsplit("-", 1)[1]) + 1
                            f.seek(start)
                            continue
                        except ValueError:
                            pass
                    start = end + 1
                    continue
                raw_err = e.read().decode("utf-8", errors="replace")
                raise RuntimeError(f"YouTube chunk upload failed (HTTP {e.code}): {raw_err}") from e

    raise RuntimeError("YouTube upload loop ended before receiving HTTP 200/201 completion.")


THUMBNAIL_UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/thumbnails/set?uploadType=media&videoId={video_id}"
VIDEO_STATUS_URL = "https://www.googleapis.com/youtube/v3/videos?part=status&id={video_id}"


def wait_until_processed(
    video_id: str,
    access_token: str,
    timeout_s: float = 180.0,
    poll_interval_s: float = 5.0,
) -> str:
    """Polls videos.list until YouTube finishes processing the Short (required before Shorts thumbnails.set)."""
    import time

    deadline = time.monotonic() + timeout_s
    last_status = "uploaded"
    url = VIDEO_STATUS_URL.format(video_id=urllib.parse.quote(video_id))
    while True:
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {access_token}"})
        try:
            with urllib.request.urlopen(req, timeout=20.0) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            items = data.get("items") or []
            if items:
                last_status = str(items[0].get("status", {}).get("uploadStatus", ""))
                if last_status == "processed":
                    return last_status
                if last_status in ("failed", "rejected", "deleted"):
                    raise RuntimeError(f"YouTube video processing ended with status={last_status!r}")
        except urllib.error.HTTPError:
            pass
        if time.monotonic() >= deadline:
            return last_status
        time.sleep(poll_interval_s)


def upload_thumbnail(
    video_id: str,
    image_path: str,
    access_token: str,
    timeout: float = 60.0,
) -> dict[str, Any]:
    """Uploads a custom 9:16 JPG/PNG thumbnail to a processed YouTube Short via thumbnails.set."""
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Thumbnail file not found: {image_path}")
    ext = os.path.splitext(image_path)[1].lower()
    mime = "image/png" if ext == ".png" else "image/jpeg"
    with open(image_path, "rb") as f:
        img_bytes = f.read()
    if not img_bytes:
        raise ValueError(f"Thumbnail file is empty: {image_path}")

    url = THUMBNAIL_UPLOAD_URL.format(video_id=urllib.parse.quote(video_id))
    req = urllib.request.Request(
        url,
        data=img_bytes,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": mime,
            "Content-Length": str(len(img_bytes)),
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raw_err = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"YouTube thumbnails.set failed (HTTP {e.code}): {raw_err}") from e


def upload_project(
    project_dir: str,
    mp4_path: str | None = None,
    privacy: str | None = None,
    publish_at: str | None = None,
    thumbnail_path: str | None = None,
    dry_run: bool = False,
    check_auth: bool = False,
    env_path: str = DEFAULT_ENV_PATH,
) -> dict[str, Any]:
    """Resolves project metadata & MP4, validates credentials, uploads to YouTube, and sets custom thumbnail."""
    project_dir = os.path.abspath(project_dir)
    project_name = os.path.basename(project_dir)
    meta_path = os.path.join(project_dir, "metadata.json")
    if not os.path.exists(meta_path):
        raise FileNotFoundError(f"metadata.json not found: {meta_path}")
    with open(meta_path, encoding="utf-8") as mf:
        meta = json.load(mf)

    resolved_mp4 = os.path.abspath(mp4_path) if mp4_path else os.path.join(ROOT, "out", f"{project_name}.mp4")
    default_thumb = os.path.join(project_dir, "thumbnail.jpg")
    resolved_thumb = os.path.abspath(thumbnail_path) if thumbnail_path else (default_thumb if os.path.exists(default_thumb) else None)
    body = build_video_body(meta, privacy=privacy, publish_at=publish_at)

    if check_auth:
        creds = load_env_vars(env_path)
        missing = [k for k in REQUIRED_VARS if k not in creds]
        if missing:
            raise RuntimeError(f"Missing YouTube OAuth env var(s): {', '.join(missing)}")
        tok = refresh_access_token(
            creds["YOUTUBE_CLIENT_ID"],
            creds["YOUTUBE_CLIENT_SECRET"],
            creds["YOUTUBE_REFRESH_TOKEN"],
        )
        return {
            "ok": True,
            "mode": "check_auth",
            "scope": tok.get("scope", ""),
            "expires_in": tok.get("expires_in"),
        }

    file_exists = os.path.exists(resolved_mp4)
    size_mb = round(os.path.getsize(resolved_mp4) / (1024 * 1024), 2) if file_exists else 0.0

    if dry_run:
        if not file_exists:
            raise FileNotFoundError(f"Video file not found for dry-run: {resolved_mp4}")
        return {
            "ok": True,
            "mode": "dry_run",
            "project": project_name,
            "file": resolved_mp4,
            "thumbnail": resolved_thumb,
            "size_mb": size_mb,
            "payload": body,
        }

    if not file_exists:
        raise FileNotFoundError(f"Video file not found: {resolved_mp4}")

    creds = load_env_vars(env_path)
    missing = [k for k in REQUIRED_VARS if k not in creds]
    if missing:
        raise RuntimeError(f"Missing YouTube OAuth env var(s): {', '.join(missing)}")

    tok = refresh_access_token(
        creds["YOUTUBE_CLIENT_ID"],
        creds["YOUTUBE_CLIENT_SECRET"],
        creds["YOUTUBE_REFRESH_TOKEN"],
    )
    resp = upload_video(resolved_mp4, body, tok["access_token"])
    vid = resp.get("id", "")
    url = f"https://youtube.com/shorts/{vid}" if vid else ""
    if url:
        print(f"[upload] -> {url} (privacy={resp.get('status', {}).get('privacyStatus', body['status']['privacyStatus'])})")

    thumb_status: dict[str, Any] | None = None
    if vid and resolved_thumb and os.path.exists(resolved_thumb):
        try:
            proc_state = wait_until_processed(vid, tok["access_token"], timeout_s=180.0, poll_interval_s=5.0)
            upload_thumbnail(vid, resolved_thumb, tok["access_token"])
            thumb_status = {"ok": True, "file": resolved_thumb, "video_status": proc_state}
            print(f"[thumbnail] uploaded custom 9:16 thumbnail -> {vid} ({os.path.basename(resolved_thumb)})")
        except Exception as e:
            thumb_status = {"ok": False, "file": resolved_thumb, "error": str(e)}
            print(f"[thumbnail] WARN: custom thumbnail upload skipped/failed: {e}")

    return {
        "ok": True,
        "mode": "upload",
        "project": project_name,
        "video_id": vid,
        "url": url,
        "privacyStatus": resp.get("status", {}).get("privacyStatus", body["status"]["privacyStatus"]),
        "title": resp.get("snippet", {}).get("title", body["snippet"]["title"]),
        "size_mb": size_mb,
        "thumbnail": thumb_status,
    }
