"""Free-tier Gemini Multimodal YouTube Shorts competitor video+audio analyzer.

Fetches top recent Shorts from tracked Korean map/geography channels via YouTube Data API v3,
then passes each public YouTube URL directly to Gemini's multimodal `generateContent` API
(`file_data.file_uri`) so video frames, camera pacing, subtitles, voiceover tone, BGM, and SFX
are analyzed together.

Security:
- Reads `GEMINI_API_KEY` and YouTube OAuth credentials from environment or gitignored `.env`.
- Never prints, logs, or includes secrets inside exception messages or generated reports.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from engine.gemini_tts import load_api_key
from tools.youtube_upload import load_env_vars, refresh_access_token

CHANNELS_PATH = os.path.join(ROOT, "data", "competitor_channels.json")
DEFAULT_OUT_JSON = os.path.join(ROOT, "data", "reports", "competitor_video_analysis.json")
DEFAULT_OUT_MD = os.path.join(ROOT, "data", "reports", "competitor_video_analysis.md")
DEFAULT_MODELS = (
    "gemini-3.5-flash-lite",
    "gemini-3.6-flash",
    "gemini-3.7-flash",
    "gemini-3.8-flash",
    "gemini-4-hydrogen",
)
GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
YT_BASE = "https://www.googleapis.com/youtube/v3"
KST = timezone(timedelta(hours=9))

_YT_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
_ISO_DUR_RE = re.compile(r"^P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?$")
_FALLBACK_HTTP_CODES = {404, 429, 500, 502, 503, 504}


def normalize_youtube_url(url_or_id: str) -> tuple[str, str]:
    """Normalizes a YouTube Shorts/watch/youtu.be URL or bare 11-char ID -> `(video_id, canonical_url)`."""
    raw = (url_or_id or "").strip()
    if not raw:
        raise ValueError("Empty YouTube URL or video ID.")
    if _YT_ID_RE.match(raw):
        return raw, f"https://www.youtube.com/watch?v={raw}"

    parsed = urllib.parse.urlparse(raw)
    host = parsed.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    if host == "youtu.be":
        vid = parsed.path.strip("/").split("/")[0]
        if _YT_ID_RE.match(vid):
            return vid, f"https://www.youtube.com/watch?v={vid}"
    elif host in ("youtube.com", "m.youtube.com", "music.youtube.com"):
        if parsed.path.startswith("/shorts/") or parsed.path.startswith("/embed/") or parsed.path.startswith("/live/"):
            parts = [p for p in parsed.path.split("/") if p]
            if len(parts) >= 2 and _YT_ID_RE.match(parts[1]):
                return parts[1], f"https://www.youtube.com/watch?v={parts[1]}"
        qs = urllib.parse.parse_qs(parsed.query)
        v_list = qs.get("v") or []
        if v_list and _YT_ID_RE.match(v_list[0]):
            return v_list[0], f"https://www.youtube.com/watch?v={v_list[0]}"

    raise ValueError(f"Unsupported YouTube URL or video ID: {raw!r}")


def parse_iso8601_duration(dur: str) -> int:
    """Parses ISO-8601 YouTube duration (`PT1M43S`, `PT58S`, `PT1H2M3S`) into integer seconds."""
    if not dur:
        return 0
    m = _ISO_DUR_RE.match(dur.strip().upper())
    if not m:
        return 0
    days = int(m.group(1) or 0)
    hours = int(m.group(2) or 0)
    mins = int(m.group(3) or 0)
    secs = int(m.group(4) or 0)
    return days * 86400 + hours * 3600 + mins * 60 + secs


def sanitize_md(text: str) -> str:
    """Ensures Markdown output contains zero ASCII tilde characters (replaces `~` with en-dash `–`)."""
    return (text or "").replace("~", "–")


def load_competitor_config(path: str = CHANNELS_PATH) -> dict[str, Any]:
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {"default_models": list(DEFAULT_MODELS), "channels": []}


def _yt_get(path: str, access_token: str, timeout: float = 25.0) -> dict[str, Any]:
    url = path if path.startswith("http") else f"{YT_BASE}/{path.lstrip('/')}"
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {access_token}"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")[:300]
        raise RuntimeError(f"YouTube API HTTP {e.code}: {err_body}") from None


def _get_youtube_token() -> str:
    env = load_env_vars()
    cid = env.get("YOUTUBE_CLIENT_ID", "")
    csec = env.get("YOUTUBE_CLIENT_SECRET", "")
    rtok = env.get("YOUTUBE_REFRESH_TOKEN", "")
    if not (cid and csec and rtok):
        raise RuntimeError("Missing YouTube OAuth credentials in env/.env.")
    tok = refresh_access_token(cid, csec, rtok)
    return str(tok["access_token"])


def resolve_channel_id(query: str, access_token: str) -> str:
    """Resolves a UC... channel ID, @handle, or name from competitor_channels.json -> channel ID."""
    q = (query or "").strip()
    if not q:
        raise ValueError("Empty channel query.")
    if q.startswith("UC") and len(q) >= 20:
        return q

    cfg = load_competitor_config()
    q_lo = q.lower()
    for ch in cfg.get("channels", []):
        if q_lo in (
            str(ch.get("id", "")).lower(),
            str(ch.get("name", "")).lower(),
            str(ch.get("handle", "")).lower(),
            str(ch.get("handle", "")).lstrip("@").lower(),
        ):
            return str(ch["id"])

    handle = q.lstrip("@")
    data = _yt_get(
        f"channels?part=id&forHandle={urllib.parse.quote(handle)}",
        access_token,
    )
    items = data.get("items") or []
    if items:
        return str(items[0]["id"])
    raise ValueError(f"Could not resolve YouTube channel ID for {query!r}")


def fetch_channel_top_shorts(
    channel_id: str,
    access_token: str,
    sample_latest: int = 25,
    top_k: int = 2,
    max_duration_s: int = 180,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Fetches channel stats and top-viewed recent Shorts (`duration <= max_duration_s`)."""
    ch_data = _yt_get(
        f"channels?part=snippet,statistics,contentDetails&id={urllib.parse.quote(channel_id)}",
        access_token,
    )
    ch_items = ch_data.get("items") or []
    if not ch_items:
        raise RuntimeError(f"YouTube channel not found: {channel_id}")
    ch = ch_items[0]
    sn = ch.get("snippet") or {}
    st = ch.get("statistics") or {}
    ch_info = {
        "id": ch.get("id", channel_id),
        "name": sn.get("title", channel_id),
        "handle": sn.get("customUrl", ""),
        "subscribers": int(st.get("subscriberCount") or 0),
        "total_views": int(st.get("viewCount") or 0),
        "video_count": int(st.get("videoCount") or 0),
    }

    uploads_pl = (ch.get("contentDetails") or {}).get("relatedPlaylists", {}).get("uploads")
    if not uploads_pl:
        return ch_info, []

    pl_data = _yt_get(
        f"playlistItems?part=contentDetails&playlistId={urllib.parse.quote(uploads_pl)}&maxResults={max(1, min(50, int(sample_latest)))}",
        access_token,
    )
    vid_ids = [
        str(it.get("contentDetails", {}).get("videoId", ""))
        for it in (pl_data.get("items") or [])
        if it.get("contentDetails", {}).get("videoId")
    ]
    if not vid_ids:
        return ch_info, []

    v_data = _yt_get(
        f"videos?part=snippet,statistics,contentDetails&id={urllib.parse.quote(','.join(vid_ids))}",
        access_token,
    )
    parsed: list[dict[str, Any]] = []
    for it in (v_data.get("items") or []):
        vsn = it.get("snippet") or {}
        vst = it.get("statistics") or {}
        vcd = it.get("contentDetails") or {}
        dur_s = parse_iso8601_duration(str(vcd.get("duration") or ""))
        parsed.append(
            {
                "video_id": str(it["id"]),
                "url": f"https://www.youtube.com/watch?v={it['id']}",
                "title": str(vsn.get("title") or ""),
                "channel": ch_info["name"],
                "published_at": str(vsn.get("publishedAt") or ""),
                "duration_s": dur_s,
                "views": int(vst.get("viewCount") or 0),
                "likes": int(vst.get("likeCount") or 0),
                "comments": int(vst.get("commentCount") or 0),
            }
        )

    shorts = [v for v in parsed if 0 < v["duration_s"] <= max_duration_s]
    pool = shorts if shorts else parsed
    pool.sort(key=lambda x: x["views"], reverse=True)
    return ch_info, pool[: max(1, int(top_k))]


def _build_analysis_prompt(title: str, channel_name: str, views: int, duration_s: int) -> str:
    meta_bits = []
    if channel_name:
        meta_bits.append(f"채널: {channel_name}")
    if title:
        meta_bits.append(f"제목: {title}")
    if views > 0:
        meta_bits.append(f"조회수: {views:,}회")
    if duration_s > 0:
        meta_bits.append(f"길이: {duration_s}초")
    meta_line = " | ".join(meta_bits) if meta_bits else "공개 YouTube Shorts"

    return (
        f"너는 한국 지도·지리·경제 YouTube Shorts 채널 `@jigoojelly-shorts`의 수석 크리틱이다.\n"
        f"첨부된 경쟁 YouTube Shorts 영상({meta_line})의 실제 화면·자막·성우 음성·BGM·효과음(SFX)·컷 전환 리듬을 분석하고, "
        f"마크다운 형식으로 간결하고 날카롭게 한국어 보고서를 작성해줘.\n"
        f"주의: 범위 표기 시 ASCII 물결표(~) 대신 엔대시(–)만 사용하고, 칭찬/미사여구 없이 실제 관찰된 요소만 구체적으로 적을 것.\n\n"
        f"반드시 아래 6개 번호 항목을 모두 포함해라:\n"
        f"1. **0–3초 오프닝 훅 (첫 화면 시각 + 첫 마디 멘트)**\n"
        f"2. **지도·그래픽·애니메이션·색감·배치 연출**\n"
        f"3. **자막 스타일·위치·강조 방식**\n"
        f"4. **성우 톤·말투·BGM·효과음(SFX) 리듬**\n"
        f"5. **시청 유지율(리텐션)·무한루프·댓글 논쟁 트리거 비결**\n"
        f"6. **`@jigoojelly-shorts` 엔진·대본·시각 스타일에 당장 이식할 개선안 3가지** (각 항목에 기대 효과와 구현 포인트 1줄 포함)"
    )


def analyze_youtube_short(
    url_or_id: str,
    title: str = "",
    channel_name: str = "",
    views: int = 0,
    duration_s: int = 0,
    models: tuple[str, ...] = DEFAULT_MODELS,
    api_key: str | None = None,
    timeout: float = 120.0,
) -> dict[str, Any]:
    """Calls Gemini multimodal `generateContent` with `file_data.file_uri` on a public YouTube Short."""
    key = (api_key or load_api_key()).strip()
    if not key:
        raise RuntimeError("GEMINI_API_KEY is not set in env/.env.")

    video_id, canonical_url = normalize_youtube_url(url_or_id)
    prompt = _build_analysis_prompt(title=title, channel_name=channel_name, views=views, duration_s=duration_s)
    payload = {
        "contents": [
            {
                "parts": [
                    {"file_data": {"file_uri": canonical_url}},
                    {"text": prompt},
                ]
            }
        ]
    }
    body_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    errors: list[str] = []
    for model in models:
        endpoint = f"{GEMINI_BASE}/{model}:generateContent?key={urllib.parse.quote(key)}"
        req = urllib.request.Request(
            endpoint,
            data=body_bytes,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            cands = data.get("candidates") or []
            parts = ((cands[0].get("content") or {}).get("parts") or []) if cands else []
            text = "\n".join(str(p.get("text", "")) for p in parts if isinstance(p, dict)).strip()
            if not text:
                errors.append(f"{model}: empty response")
                continue
            return {
                "video_id": video_id,
                "url": canonical_url,
                "title": title,
                "channel": channel_name,
                "views": int(views),
                "duration_s": int(duration_s),
                "model_used": model,
                "usage": data.get("usageMetadata") or {},
                "analysis_md": sanitize_md(text),
            }
        except urllib.error.HTTPError as e:
            raw_err = e.read().decode("utf-8", errors="replace").replace(key, "[REDACTED]")[:240]
            errors.append(f"{model}: HTTP {e.code} {raw_err}")
            if e.code in _FALLBACK_HTTP_CODES:
                continue
            raise RuntimeError(f"Gemini video analysis failed ({model} HTTP {e.code}): {raw_err}") from None
        except urllib.error.URLError as e:
            reason = str(e.reason).replace(key, "[REDACTED]")
            errors.append(f"{model}: URL error {reason}")
            continue

    raise RuntimeError("All Gemini models failed for video analysis: " + " | ".join(errors))


def _render_markdown_report(result: dict[str, Any]) -> str:
    lines = [
        "# 경쟁 지도 쇼츠 멀티모달 영상·오디오 분석 리포트",
        "",
        f"- **분석 시각 (KST)**: `{result['generated_at_kst']}`",
        f"- **분석 방식**: Gemini Multimodal YouTube URL 직접 분석 (영상 프레임 + 자막 + 성우 음성 + BGM/SFX)",
        f"- **분석 영상 수**: `{len(result['videos'])}편`",
        "",
    ]
    channels = result.get("channels") or []
    if channels:
        lines.extend(
            [
                "## 추적 경쟁 채널 현황",
                "",
                "| 채널명 | 핸들 | 구독자 | 누적 조회수 | 총 영상 수 |",
                "| :--- | :--- | ---: | ---: | ---: |",
            ]
        )
        for ch in channels:
            lines.append(
                f"| {sanitize_md(ch['name'])} | `{ch.get('handle', '')}` | "
                f"{int(ch.get('subscribers', 0)):,} | {int(ch.get('total_views', 0)):,} | "
                f"{int(ch.get('video_count', 0)):,} |"
            )
        lines.append("")

    for idx, v in enumerate(result["videos"], start=1):
        title_s = sanitize_md(v.get("title") or v["video_id"])
        ch_s = sanitize_md(v.get("channel") or "알 수 없음")
        lines.extend(
            [
                "---",
                "",
                f"## {idx}. {title_s}",
                "",
                f"- **채널**: {ch_s}",
                f"- **URL**: {v['url']}",
                f"- **성과 / 길이**: `{int(v.get('views', 0)):,}회` / `{int(v.get('duration_s', 0))}초`",
                f"- **사용 모델**: `{v.get('model_used', '')}`",
                "",
                sanitize_md(v.get("analysis_md", "")).strip(),
                "",
            ]
        )

    return sanitize_md("\n".join(lines).rstrip() + "\n")


def run_benchmark(
    channels: list[str] | None = None,
    urls: list[str] | None = None,
    per_channel: int = 2,
    max_total: int = 4,
    out_json: str = DEFAULT_OUT_JSON,
    out_md: str = DEFAULT_OUT_MD,
    load_all_enabled: bool = False,
) -> dict[str, Any]:
    """Runs multimodal benchmark analysis across target channels and/or explicit URLs, writing JSON & Markdown."""
    cfg = load_competitor_config()
    models = tuple(cfg.get("default_models") or DEFAULT_MODELS)

    channel_infos: list[dict[str, Any]] = []
    targets: list[dict[str, Any]] = []

    access_token: str | None = None
    if urls:
        try:
            access_token = _get_youtube_token()
        except Exception:
            access_token = None
        for u in urls:
            vid, can_url = normalize_youtube_url(u)
            meta = {"video_id": vid, "url": can_url, "title": "", "channel": "", "views": 0, "duration_s": 0}
            if access_token:
                try:
                    vd = _yt_get(
                        f"videos?part=snippet,statistics,contentDetails&id={urllib.parse.quote(vid)}",
                        access_token,
                    )
                    items = vd.get("items") or []
                    if items:
                        it = items[0]
                        meta["title"] = str((it.get("snippet") or {}).get("title") or "")
                        meta["channel"] = str((it.get("snippet") or {}).get("channelTitle") or "")
                        meta["views"] = int((it.get("statistics") or {}).get("viewCount") or 0)
                        meta["duration_s"] = parse_iso8601_duration(
                            str((it.get("contentDetails") or {}).get("duration") or "")
                        )
                except Exception:
                    pass
            targets.append(meta)

    ch_queries = list(channels or [])
    if load_all_enabled or (not ch_queries and not urls):
        ch_queries.extend(str(c["id"]) for c in cfg.get("channels", []) if c.get("enabled", True))

    if ch_queries:
        if access_token is None:
            access_token = _get_youtube_token()
        seen_ch: set[str] = set()
        for q in ch_queries:
            cid = resolve_channel_id(q, access_token)
            if cid in seen_ch:
                continue
            seen_ch.add(cid)
            ch_info, top_vids = fetch_channel_top_shorts(cid, access_token, top_k=per_channel)
            channel_infos.append(ch_info)
            targets.extend(top_vids)

    # Deduplicate and cap total API calls
    deduped: list[dict[str, Any]] = []
    seen_vid: set[str] = set()
    for t in targets:
        vid = t["video_id"]
        if vid in seen_vid:
            continue
        seen_vid.add(vid)
        deduped.append(t)
        if len(deduped) >= max(1, int(max_total)):
            break

    analyzed: list[dict[str, Any]] = []
    for item in deduped:
        print(f"[benchmark] analyzing {item['video_id']} ({item.get('channel', '')}: {item.get('title', '')})...", flush=True)
        res = analyze_youtube_short(
            item["url"],
            title=item.get("title", ""),
            channel_name=item.get("channel", ""),
            views=int(item.get("views", 0)),
            duration_s=int(item.get("duration_s", 0)),
            models=models,
        )
        analyzed.append(res)

    now_kst = datetime.now(KST).isoformat(timespec="seconds")
    result = {
        "generated_at_kst": now_kst,
        "channels": channel_infos,
        "videos": analyzed,
    }

    os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    os.makedirs(os.path.dirname(os.path.abspath(out_md)), exist_ok=True)
    md_text = _render_markdown_report(result)
    with open(out_md, "w", encoding="utf-8") as f:
        f.write(md_text)

    print(f"[benchmark] wrote {len(analyzed)} video report(s) -> {out_md}", flush=True)
    return result


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description="Analyze competitor map Shorts (video+audio) via Gemini multimodal API")
    p.add_argument("--channel", action="append", default=None, help="YouTube channel ID, @handle, or name (repeatable)")
    p.add_argument("--url", action="append", default=None, help="Explicit YouTube Shorts URL or video ID (repeatable)")
    p.add_argument("--all", dest="load_all", action="store_true", help="Analyze all enabled channels in data/competitor_channels.json")
    p.add_argument("--per-channel", type=int, default=2, help="Top recent Shorts to analyze per channel")
    p.add_argument("--max-total", type=int, default=4, help="Hard cap on total videos analyzed per run")
    p.add_argument("--out-json", default=DEFAULT_OUT_JSON)
    p.add_argument("--out-md", default=DEFAULT_OUT_MD)
    args = p.parse_args(argv)
    run_benchmark(
        channels=args.channel,
        urls=args.url,
        per_channel=args.per_channel,
        max_total=args.max_total,
        out_json=args.out_json,
        out_md=args.out_md,
        load_all_enabled=args.load_all,
    )


if __name__ == "__main__":
    main()
