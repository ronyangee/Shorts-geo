"""Quantitative YouTube Shorts VPH & Hook-Weight feedback loop for @jigoojelly-shorts.

Reads and updates `data/channel_metrics.json` so `channel-analyst`, `script-writer`, and `make.py metrics`
share objective VPH (Views Per Hour) scores and empirically computed `hook_weights` across episodes.
"""
from __future__ import annotations

import json
import os
import statistics
from datetime import datetime, timezone
from typing import Any

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_METRICS_PATH = os.path.join(ROOT, "data", "channel_metrics.json")

HOOK_LABELS: dict[str, str] = {
    "comparison_scale": "한·미·일 지도 비교 / 스케일·GDP 서열 대조",
    "brand_university_authority": "친숙한 브랜드·명문대 고유명사 대비",
    "single_irony_border": "단일 국경 아이러니·극단 수치 충돌·카토그램",
    "architecture_skyline": "도시 초고층·건축 원리·랜드마크 순위",
    "overcrowded_top10_list": "10개 이상 과밀 나열 (TOP 10 / 14개 총정리 — 비권장)",
    "disconnected_foreign_oddity": "한국 접점 없는 해외 기이 장소 나열 (비권장)",
}


def compute_vph(views: int, hours_since_upload: float) -> float:
    return round(max(0.0, float(views)) / max(1.0, float(hours_since_upload)), 2)


def recompute_aggregates(data: dict[str, Any]) -> dict[str, Any]:
    """Recomputes per-video VPH, channel median, and empirical hook_weights from video records."""
    videos = data.get("videos") or []
    for v in videos:
        v["vph"] = compute_vph(int(v.get("views", 0)), float(v.get("hours_since_upload", 24.0)))

    view_vals = [int(v.get("views", 0)) for v in videos if v.get("views") is not None]
    median_views = float(statistics.median(view_vals)) if view_vals else 1.0
    mean_views = float(sum(view_vals) / len(view_vals)) if view_vals else 1.0

    buckets: dict[str, list[dict[str, Any]]] = {}
    for v in videos:
        ht = str(v.get("hook_type") or "single_irony_border")
        buckets.setdefault(ht, []).append(v)

    hook_stats: dict[str, dict[str, Any]] = {}
    hook_weights: dict[str, float] = {}
    for ht, items in sorted(buckets.items()):
        avg_v = sum(int(x.get("views", 0)) for x in items) / len(items)
        avg_vph = sum(float(x.get("vph", 0.0)) for x in items) / len(items)
        pct_1k = sum(1 for x in items if int(x.get("views", 0)) >= 1000) / len(items)
        # Empirical weight relative to channel mean views, clamped cleanly to [0.20, 1.80]
        raw_w = avg_v / max(100.0, mean_views)
        weight = round(max(0.20, min(1.80, raw_w)), 2)
        hook_weights[ht] = weight
        hook_stats[ht] = {
            "label": HOOK_LABELS.get(ht, ht),
            "count": len(items),
            "avg_views": round(avg_v, 1),
            "avg_vph": round(avg_vph, 2),
            "hit_1k_rate": round(pct_1k, 3),
            "weight": weight,
        }

    data["summary"] = {
        "tracked_videos": len(videos),
        "median_views": round(median_views, 1),
        "mean_views": round(mean_views, 1),
        "hit_1k_count": sum(1 for v in view_vals if v >= 1000),
        "hit_2k_count": sum(1 for v in view_vals if v >= 2000),
    }
    data["hook_weights"] = dict(sorted(hook_weights.items(), key=lambda kv: kv[1], reverse=True))
    data["hook_stats"] = hook_stats
    return data


def load_metrics(path: str | None = None) -> dict[str, Any]:
    p = path or DEFAULT_METRICS_PATH
    if not os.path.exists(p):
        return recompute_aggregates({
            "channel": "@jigoojelly-shorts",
            "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "videos": [],
        })
    with open(p, encoding="utf-8") as f:
        data = json.load(f)
    return recompute_aggregates(data)


def save_metrics(data: dict[str, Any], path: str | None = None) -> str:
    p = path or DEFAULT_METRICS_PATH
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    recompute_aggregates(data)
    data["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return p


def update_video_metric(
    video_id: str,
    title: str,
    views: int,
    hours_since_upload: float,
    hook_type: str = "comparison_scale",
    format_tag: str = "single_story",
    path: str | None = None,
) -> dict[str, Any]:
    data = load_metrics(path)
    videos = data.setdefault("videos", [])
    existing = next((v for v in videos if v.get("video_id") == video_id), None)
    entry = {
        "video_id": video_id,
        "title": title,
        "views": int(views),
        "hours_since_upload": float(hours_since_upload),
        "vph": compute_vph(views, hours_since_upload),
        "hook_type": hook_type,
        "format_tag": format_tag,
    }
    if existing is not None:
        existing.update(entry)
    else:
        videos.insert(0, entry)
    save_metrics(data, path)
    return data


def recommend_hooks(data: dict[str, Any]) -> dict[str, Any]:
    """Returns prioritized hook categories (boost vs avoid) for `script-writer`."""
    stats = data.get("hook_stats") or {}
    ranked = sorted(stats.items(), key=lambda kv: kv[1].get("weight", 0.0), reverse=True)
    return {
        "channel": data.get("channel", "@jigoojelly-shorts"),
        "updated_at": data.get("updated_at"),
        "prioritize": [
            {"hook_type": k, **v} for k, v in ranked if float(v.get("weight", 0.0)) >= 1.0
        ],
        "avoid": [
            {"hook_type": k, **v} for k, v in ranked if float(v.get("weight", 0.0)) < 0.65
        ],
    }


def format_status_report(data: dict[str, Any], top_n: int = 8) -> str:
    s = data.get("summary") or {}
    lines = [
        f"=== Channel Quantitative Metrics ({data.get('channel', '@jigoojelly-shorts')}) ===",
        f"Updated: {data.get('updated_at', '-')} | Tracked: {s.get('tracked_videos', 0)} videos "
        f"| Mean: {s.get('mean_views', 0)} | Median: {s.get('median_views', 0)} "
        f"| 1K+: {s.get('hit_1k_count', 0)} | 2K+: {s.get('hit_2k_count', 0)}",
        "",
        "Hook Weights (empirical multiplier vs channel mean):",
    ]
    for ht, w in (data.get("hook_weights") or {}).items():
        st = (data.get("hook_stats") or {}).get(ht, {})
        lines.append(
            f"  {ht:<30} weight={w:4.2f}x  avg={st.get('avg_views', 0):6.1f}  "
            f"1K+={st.get('hit_1k_rate', 0)*100:5.1f}%  (n={st.get('count', 0)})"
        )
    lines.append("")
    lines.append(f"Top {top_n} Videos by Views:")
    top_vids = sorted(data.get("videos") or [], key=lambda x: int(x.get("views", 0)), reverse=True)[:top_n]
    for idx, v in enumerate(top_vids, start=1):
        lines.append(
            f"  {idx:2d}. [{v.get('views', 0):4d} views | {v.get('vph', 0):5.1f} VPH | {v.get('hook_type')}] {v.get('title')}"
        )
    return "\n".join(lines)
