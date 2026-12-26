"""Atlas Shorts v3 Signature Editorial Mascot Sticker Pack (`assets/packs/mascot/`).

16 consistent Vox/Kurzgesagt-style 2D editorial character poses (12 universal emotions/actions + 4 topic costumes)
with crisp white die-cut sticker outlines, posture-matched procedural animations (breathing, squash-stretch pop-in,
shiver/jitter for shock/angry, subtle bounce for celebration, gentle tilt for thinking/shrug), and optional WorldPin support.
"""
from __future__ import annotations

import math
import os
import cairo

from . import assets, ease as E
from .geo import ROOT

MASCOT_DIR = os.path.join(ROOT, "assets", "packs", "mascot")

# Pose registry: pose -> (default_anim, Korean usage description)
MASCOT_POSES: dict[str, tuple[str, str]] = {
    "pointing": ("point", "지도·데이터·핵심 팩트를 가리키며 설명"),
    "thinking": ("sway", "미스터리·의문 제기·원인 추론"),
    "shocked": ("jitter", "충격적인 반전·압도적 수치 등장"),
    "sweating": ("droop", "폭염·극한 입시·긴장·위기 상황"),
    "mindblown": ("pulse", "초대형 스케일·경악할 사실 공개"),
    "rich_cool": ("swagger", "경제력·1위·기금·자신감 강조"),
    "detective": ("peek", "미스터리 수사·숨겨진 비밀 팩트체크"),
    "celebrating": ("hop", "승리·축하·축제·성취 장면"),
    "shrug": ("sway", "황당함·이유 불명·어이없는 현실"),
    "angry": ("jitter", "갈등·분쟁·불공정·반대 여론"),
    "crying": ("droop", "비싼 학비·패배·역사적 비극·아쉬움"),
    "facepalm": ("shake_head", "역사적 실수·어처구니없는 헛발질"),
    "graduate": ("hop", "명문대·입시·교육·졸업 주제"),
    "scientist": ("point", "과학기술원·KAIST·우주·연구 주제"),
    "artist": ("sway", "예술대학·미술·문화·건축 주제"),
    "summer_santa": ("hop", "여름 크리스마스·휴양지·계절 문화 주제"),
}

# Friendly aliases so scenes can use intuitive short names
MASCOT_ALIASES: dict[str, str] = {
    "point": "pointing",
    "think": "thinking",
    "shock": "shocked",
    "sweat": "sweating",
    "mind_blown": "mindblown",
    "rich": "rich_cool",
    "cool": "rich_cool",
    "spy": "detective",
    "celebrate": "celebrating",
    "cheer": "celebrating",
    "cry": "crying",
    "sad": "crying",
    "santa": "summer_santa",
    "surf": "summer_santa",
}


def resolve_mascot_pose(name: str) -> str:
    key = (name or "pointing").strip().lower()
    key = MASCOT_ALIASES.get(key, key)
    return key if key in MASCOT_POSES else "pointing"


def resolve_mascot_path(name: str) -> str | None:
    pose = resolve_mascot_pose(name)
    p = os.path.join(MASCOT_DIR, f"{pose}.png")
    return p if os.path.exists(p) else None


def list_mascot_poses() -> list[str]:
    return list(MASCOT_POSES.keys())


def mascot(
    ctx: cairo.Context,
    pose: str,
    x: float,
    y: float,
    height_px: float = 240.0,
    facing: int = 1,
    t: float = 0.0,
    pop_p: float = 1.0,
    alpha: float = 1.0,
    sticker: bool = True,
    border_px: int = 10,
    anim: str = "auto",
    anchor: str = "bottom",
) -> None:
    """Draws the signature Atlas Shorts 2D editorial mascot sticker with lively posture-matched motion.

    Parameters
    ----------
    pose : str
        One of `MASCOT_POSES` (e.g. 'pointing', 'thinking', 'shocked', 'sweating', 'mindblown',
        'rich_cool', 'detective', 'celebrating', 'shrug', 'angry', 'crying', 'facepalm',
        'graduate', 'scientist', 'artist', 'summer_santa').
    x, y : float
        Screen position (bottom-center by default when `anchor='bottom'`, or center if `anchor='center'`).
    height_px : float
        Rendered visual height in pixels (default 240px — crisp and bold on 1080x1920).
    facing : int
        1 (original facing) or -1 (horizontally mirrored to face left/right toward map subject).
    """
    if alpha <= 0.01 or pop_p <= 0.01 or height_px <= 2.0:
        return
    resolved = resolve_mascot_pose(pose)
    path = resolve_mascot_path(resolved)
    if not path:
        return

    surf = assets.load_asset_surface(
        path, max_size=460, sticker=sticker, border_px=border_px, shadow_alpha=0.46,
    )
    sw, sh = surf.get_width(), surf.get_height()
    if sw <= 0 or sh <= 0:
        return

    mode = MASCOT_POSES[resolved][0] if anim == "auto" else anim
    pop_sx, pop_sy = E.squash_stretch(pop_p, strength=0.28) if pop_p < 0.999 else (1.0, 1.0)

    dx, dy, rot, sx_m, sy_m = 0.0, 0.0, 0.0, 1.0, 1.0
    if mode == "point":
        br = math.sin(t * 4.2)
        dy = -abs(br) * 4.0
        rot = math.sin(t * 3.2) * 0.035
        sy_m = 1.0 + br * 0.022
        sx_m = 1.0 - br * 0.018
    elif mode == "sway":
        rot = math.sin(t * 2.6) * 0.055
        dy = math.sin(t * 2.6) * 2.5
        sy_m = 1.0 + math.sin(t * 3.0) * 0.018
    elif mode == "jitter":
        dx = math.sin(t * 44.0) * 3.8
        dy = -abs(math.sin(t * 16.0)) * 5.0
        rot = math.sin(t * 28.0) * 0.045
        sx_m = 1.0 + math.sin(t * 22.0) * 0.025
        sy_m = 1.0 - math.sin(t * 22.0) * 0.025
    elif mode == "droop":
        sigh = math.sin(t * 2.4)
        dy = sigh * 3.5
        sy_m = 0.985 + sigh * 0.028
        sx_m = 1.015 - sigh * 0.022
        rot = math.sin(t * 1.8) * 0.03
    elif mode == "pulse":
        p = math.sin(t * 9.5)
        sx_m = 1.0 + p * 0.045
        sy_m = 1.0 + p * 0.045
        rot = math.sin(t * 6.5) * 0.05
    elif mode == "swagger":
        rot = math.sin(t * 3.6) * 0.048
        dy = -abs(math.sin(t * 3.6)) * 5.5
    elif mode == "peek":
        dx = math.sin(t * 2.2) * 6.0
        rot = math.sin(t * 2.2) * 0.06
    elif mode == "hop":
        hop = abs(math.sin(t * 7.2))
        dy = -(hop ** 0.75) * 14.0
        sy_m = 1.0 + (hop - 0.35) * 0.08
        sx_m = 1.0 - (hop - 0.35) * 0.06
        rot = math.sin(t * 7.2) * 0.045
    elif mode == "shake_head":
        rot = math.sin(t * 8.5) * 0.075
        dx = math.sin(t * 8.5) * 3.0

    base_sc = height_px / float(sh)
    ctx.save()
    ctx.translate(x + dx, y + dy)
    ctx.rotate(rot * facing)
    ctx.scale(base_sc * pop_sx * sx_m * (1 if facing >= 0 else -1), base_sc * pop_sy * sy_m)
    if anchor == "center":
        ctx.set_source_surface(surf, -sw * 0.5, -sh * 0.5)
    else:
        # Bottom-center anchor so squash-and-stretch grounds cleanly on the character's shoes
        ctx.set_source_surface(surf, -sw * 0.5, -sh)
    ctx.paint_with_alpha(alpha)
    ctx.restore()
