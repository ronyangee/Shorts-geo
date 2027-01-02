#!/usr/bin/env python3
"""Atlas Shorts CLI — High-Retention Editorial Map Documentary Shorts (30–60s, <=60MB).

Commands:
  new        <name> [--text file.txt | --text-str "..."]  Scaffold a new v2 Shorts project (+ metadata.json)
  tts        <project> [--voice korean_20s_casual]        Synthesize Korean TTS + word timings (30–60s auto-fit)
  align      <project> [--audio vo/voice.mp3]             Align custom human voiceover with faster-whisper
  words      <project>                                    Inspect word & subtitle timings
  find       <query>                                      Search countries/admin1/cities in Korean or English
  meme       <doctor|suggest|search|preview|fetch|credits> Integrate reaction memes via GIPHY / agent-memes
  check      <project>                                    Run 9-item YouTube Shorts policy, hook, framing & audio QA gate
  sheet      <project> [--every 2.0]                      Render fast QA contact sheet before full render
  stills     <project> t1 t2 ...                          Render exact-second preview PNGs
  render     <project> [--res 1.0] [--workers 4]          Render video track only (chunked & resumable)
  final      <project> [--mix-only] [--workers 4]         Full render + SFX + sidechain-ducked BGM + 9-item QA
  storyboard <project> [--variant A|B] [--action ...]     Render/check declarative storyboard.yaml (+ A/B hook variants)
  metrics    <status|recommend|update>                    Inspect/update YouTube channel VPH & hook-weight metrics
  credits    <project>                                    Print & save imagery/data/font/audio/meme credits
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

GREETING_PATTERNS = (
    "안녕하세요",
    "여러분 안녕",
    "반갑습니다",
    "오늘은 ",
    "이번 영상에서는",
    "알아보겠습니다",
)
BEGGING_CTA_PATTERNS = (
    "구독과 좋아요",
    "구독 좋아요",
    "알림설정",
    "알림 설정",
    "끝까지 봐주셔서 감사",
    "시청해주셔서 감사",
)


def project_dir(p: str) -> str:
    for cand in (p, os.path.join(ROOT, "projects", p)):
        if os.path.isdir(cand) and (
            os.path.isfile(os.path.join(cand, "scene.py"))
            or os.path.isfile(os.path.join(cand, "storyboard.yaml"))
            or os.path.isfile(os.path.join(cand, "script.txt"))
        ):
            return os.path.abspath(cand)
    sys.exit(f"Project not found: {p}")


def resolve_scene_path(d: str, prefer_storyboard: bool = False) -> str:
    sb = os.path.join(d, "storyboard.yaml")
    sp = os.path.join(d, "scene.py")
    if prefer_storyboard and os.path.isfile(sb):
        return sb
    if os.path.isfile(sp):
        return sp
    if os.path.isfile(sb):
        return sb
    return sp


def cmd_new(a) -> None:
    d = os.path.join(ROOT, "projects", a.project)
    os.makedirs(os.path.join(d, "vo"), exist_ok=True)
    os.makedirs(os.path.join(d, "assets", "memes"), exist_ok=True)
    txt = a.text_str or (open(a.text, encoding="utf-8").read() if a.text else "")
    if txt:
        with open(os.path.join(d, "script.txt"), "w", encoding="utf-8") as f:
            f.write(txt.strip() + "\n")

    meta_p = os.path.join(d, "metadata.json")
    if not os.path.exists(meta_p):
        meta = {
            "title": f"{a.project} — 21~40자 모바일 최적 한국어 제목",
            "hook_type": "반전 / 호기심 갭",
            "hook_lines": ["첫 줄 8~12자", "핵심 반전 훅?!"],
            "hashtags": ["#지도역사", "#지정학", "#세계사", "#미스터리"],
            "pinned_comment": "여러분이라면 어떻게 선택하셨을까요? 댓글로 의견을 남겨주세요!",
            "containsSyntheticMedia": False,
            "ai_disclosure_note": "2D illustrated map documentary with non-realistic cartoon sprites (NO mandatory YouTube AI label unless realistic AI footage/music is added).",
        }
        with open(meta_p, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)

    scene_p = os.path.join(d, "scene.py")
    if not os.path.exists(scene_p):
        with open(scene_p, "w", encoding="utf-8") as f:
            f.write(
                '"""Starter Atlas Shorts v2 scene (30–58s, Gmarket Sans Bold, auto kinetic subtitles, signature BGM)."""\n'
                "import os\n"
                "from engine import brand as BR\n"
                "from engine import ease as E\n"
                "from engine.camera import CameraPath, View\n"
                "from engine.geo import all_borders, country\n"
                "from engine.timing import Words, find_vo\n"
                "from engine.typography import year_header\n\n"
                "HERE = os.path.dirname(os.path.abspath(__file__))\n"
                "W, H, FPS = 1080, 1920, 30\n"
                'TILE_PROVIDER = "s2"\n'
                "ATTRIBUTION = True\n"
                'MUSIC = ("signature", -12.5)\n'
                'HOOK_LINES = ("첫 줄 8~12자", "핵심 반전 훅?!")\n'
                "VW = Words(os.path.join(HERE, 'vo', 'words.json'), offset=0.20)\n"
                "VO = [(find_vo(HERE), 0.20)]\n"
                "DURATION = min(58.0, round(VW.last_end + 1.5, 2))\n"
                "SUBTITLES = VW.build_subtitles(max_words=4, max_chars=14)\n"
                "HIGHLIGHTS = {}\n"
                "SFX = [(0.05, 'boom', dict(gain=0.60))]\n"
                "MEMES = []  # e.g. [dict(at=18.0, duration=2.0, src='assets/memes/clip.mp4', mode='pip', top_text='잠깐...', bottom_text='진짜라고?!')]\n"
                "FRAME_CHECKS = [(0.5, [('Korea', 127.8, 36.2)])]\n"
                "KOR = country('KOR')\n"
                "cam = CameraPath(View.at(127.8, 36.2, 22)).drift(0, DURATION, zoom=1.10).punch(0.15, 0.45, 1.09).breathe(0.010)\n"
                "def setup(): return dict(borders=all_borders())\n"
                "def camera(t): return cam(t)\n"
                "def draw(fr, st):\n"
                "    t = fr.t\n"
                "    fr.grade_era(vintage=0.0, darken=0.14)\n"
                "    fr.vignette(0.38)\n"
                "    fr.draw_global_borders(st['borders'], alpha=0.20)\n"
                "    fr.spotlight(KOR, border_progress=E.prog(t, 0.2, 1.4))\n"
                "    ya = E.envelope(t, 0.0, 1.9, fade_in=0.15, fade_out=0.35)\n"
                "    if ya > 0.01:\n"
                "        year_header(fr.ctx, '2026', alpha=ya, W=W, y=295.0)\n"
                "    hook_a = E.envelope(t, 0.0, 2.4, fade_in=0.12, fade_out=0.25)\n"
                "    if hook_a > 0.01:\n"
                "        BR.hook_banner(fr.ctx, HOOK_LINES[0], HOOK_LINES[1], kicker='지도 실화', W=W, y=450.0, scale=E.prog(t, 0.0, 0.28, E.out_back), alpha=hook_a, t=t)\n"
            )
    print(f"Created v2 project at {d} (+ metadata.json, assets/memes/)")


def cmd_tts(a) -> None:
    from engine.gemini_tts import generate_gemini_korean_tts, load_api_key
    from engine.timing import generate_korean_tts

    d = project_dir(a.project)
    script_path = os.path.join(d, "script.txt")
    if not os.path.exists(script_path):
        sys.exit(f"Missing {script_path}")
    with open(script_path, encoding="utf-8") as f:
        text = f.read().strip()

    engine_choice = a.engine
    if engine_choice == "auto":
        engine_choice = "gemini" if load_api_key() else "edge"

    vo_dir = os.path.join(d, "vo")
    if engine_choice == "gemini":
        wav, words, dur, meta = generate_gemini_korean_tts(
            text,
            vo_dir,
            voice=a.voice or None,
            style=a.style or None,
            model=a.model or None,
            max_duration=a.max_sec,
            min_duration=a.min_sec,
            whisper_model=a.whisper_model,
        )
        print(
            f"[tts:gemini] {len(words)} words, {dur:.2f}s, voice={meta['voice_id']} ({meta['model']}) "
            f"-> {wav} (+ vo/words.json)"
        )
    else:
        edge_voice = a.voice or "ko-KR-InJoonNeural"
        mp3, words, dur = generate_korean_tts(
            text,
            vo_dir,
            voice=edge_voice,
            rate=a.rate,
            max_duration=a.max_sec,
            min_duration=a.min_sec,
        )
        print(f"[tts:edge] {len(words)} words, {dur:.2f}s -> {mp3} (+ vo/words.json)")


def cmd_voice(a) -> None:
    from engine.gemini_tts import design_voice, list_remote_voices, load_voice_registry

    if a.voice_cmd == "design":
        prompt_text = a.prompt
        if a.prompt_file:
            with open(a.prompt_file, encoding="utf-8") as f:
                prompt_text = f.read().strip()
        if not prompt_text:
            sys.exit("Pass --prompt '...' or --prompt-file path.txt")
        res = design_voice(
            alias=a.alias,
            design_prompt=prompt_text,
            display_name=a.display_name or a.alias,
            gender=a.gender,
            language_code=a.lang,
            model=a.model,
            default_style=a.default_style,
            preview_out=a.preview,
            set_default=not a.no_default,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif a.voice_cmd == "list":
        reg = load_voice_registry()
        print("Local voice presets (assets/voices.json):")
        print(json.dumps(reg, ensure_ascii=False, indent=2))
        if a.remote:
            print("\nRemote stored Gemini voices:")
            print(json.dumps(list_remote_voices(language_code=a.lang), ensure_ascii=False, indent=2))


def cmd_align(a) -> None:
    d = project_dir(a.project)
    audio = a.audio or next(
        (os.path.join(d, "vo", f) for f in ("voice.mp3", "voice.wav", "voice.m4a", "voice.flac")
         if os.path.exists(os.path.join(d, "vo", f))),
        None,
    )
    if not audio:
        sys.exit("Put your recorded voiceover at projects/<name>/vo/voice.mp3 (or pass --audio)")
    if not os.path.isabs(audio):
        audio = os.path.join(d, audio) if os.path.exists(os.path.join(d, audio)) else os.path.abspath(audio)
    subprocess.run(
        [sys.executable, os.path.join(ROOT, "tools", "align_vo.py"), audio,
         "--out", os.path.join(d, "vo", "words.json"), "--lang", a.lang, "--model", a.model],
        check=True,
    )


def cmd_words(a) -> None:
    from engine.timing import Words

    d = project_dir(a.project)
    vw = Words(os.path.join(d, "vo", "words.json"), offset=a.offset)
    print(f"Total speech end: {vw.last_end:.2f}s ({len(vw.sentences)} sentences)")
    for i, (s, e) in enumerate(vw.sentences):
        print(f"  S({i}): {s:5.2f}s - {e:5.2f}s")
    print("\nWords:")
    print(" ".join(f"{st:.2f}:{raw}" for _, st, _, raw in vw.tokens))
    print("\nAuto 2-4 word subtitles (Gmarket Sans Bold centered):")
    for st, en, txt in vw.build_subtitles():
        print(f"  [{st:5.2f} - {en:5.2f}] {txt}")


def cmd_find(a) -> None:
    from engine.geo import find_place

    q = " ".join(a.query)
    hits = find_place(q)
    if not hits:
        print(f"No matches for {q!r}")
        return
    for h in hits:
        print(json.dumps(h, ensure_ascii=False))


def cmd_meme(a) -> None:
    from engine.memes import (
        collect_meme_credits,
        giphy_fetch,
        giphy_preview,
        giphy_search,
        load_env_secret,
        meme_doctor,
        run_agent_memes,
    )

    act = a.meme_cmd
    provider = getattr(a, "provider", "auto")

    def _use_giphy() -> bool:
        if provider == "giphy":
            return True
        if provider == "vlipsy":
            return False
        return bool(load_env_secret("GIPHY_API_KEY"))

    if act == "doctor":
        res = meme_doctor(online=a.online)
        if load_env_secret("VLIPSY_API_KEY"):
            res["agent_memes"] = run_agent_memes(["doctor"] + (["--online"] if a.online else []))
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif act in ("suggest", "search"):
        if _use_giphy():
            res = giphy_search(a.query, limit=a.limit, rating=a.rating, lang=a.lang, offset=a.offset)
        else:
            res = run_agent_memes([act, a.query, "--limit", str(a.limit), "--safesearch", a.safesearch])
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif act == "preview":
        if a.ref.startswith("giphy:") or provider == "giphy":
            res = giphy_preview(a.ref, out_path=a.out)
        else:
            res = run_agent_memes(["preview", a.ref])
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif act == "fetch":
        d = project_dir(a.project)
        out_dir = os.path.join(d, "assets", "memes")
        os.makedirs(out_dir, exist_ok=True)
        if a.ref.startswith("giphy:") or provider == "giphy":
            res = giphy_fetch(a.ref, out_dir=out_dir, name=a.name)
        else:
            res = run_agent_memes(["fetch", a.ref, "--out", out_dir])
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif act == "credits":
        d = project_dir(a.project)
        items = collect_meme_credits(d)
        if not items:
            print("No .meme.json credit sidecars found in assets/memes/.")
        else:
            for line in items:
                print(f"- {line}")
    elif act == "sfx-list":
        from engine.audio import MEME_SFX_CATALOG, MEME_SFX_DIR

        print("Built-in Meme SFX (use `sfx='<name>'` or `sfx=['what', 'vine_boom']` in scene.MEMES):")
        for k, desc in MEME_SFX_CATALOG.items():
            wav_p = os.path.join(MEME_SFX_DIR, f"{k}.wav")
            tag = "[WAV]" if os.path.exists(wav_p) else "[SYNTH]"
            print(f"  {k:<16} {tag:<7} {desc}")



def run_prepublish_check(
    d: str,
    mp4_path: str | None = None,
    scene_path: str | None = None,
    variant: str | None = None,
) -> tuple[bool, list[str], list[str]]:
    """Pre-publish 9-item QA gate based on YouTube Shorts Master Guide Part 3.7, Part 4, and Safe Zone SSOT."""
    from engine.audio import resolve_music_track
    from engine.brand import SAFE_BOTTOM, SAFE_LEFT, SAFE_RIGHT, SAFE_TOP
    from engine.canvas import compute_perspective_25d_matrix, project_25d
    from engine.memes import collect_meme_credits, resolve_meme_path, validate_memes
    from engine.render import MAX_DURATION_SEC, MAX_SIZE_MB, MIN_DURATION_SEC, load_scene
    from engine.timing import probe_duration

    fails: list[str] = []
    warns: list[str] = []
    passes: list[str] = []

    scene_path = scene_path or resolve_scene_path(d)
    scene = load_scene(scene_path, variant=variant)
    dur = float(scene.DURATION)
    W, H = int(scene.W), int(scene.H)

    # 1. Length & Aspect Ratio (<=60s hard rule to avoid Content ID global block)
    if (W, H) != (1080, 1920):
        fails.append(f"[1. Ratio] Expected 1080x1920 (9:16), got {W}x{H}")
    elif dur > MAX_DURATION_SEC:
        fails.append(f"[1. Length] DURATION {dur:.2f}s > {MAX_DURATION_SEC:.0f}s (risk of >60s Content ID global block!)")
    elif dur < MIN_DURATION_SEC:
        warns.append(f"[1. Length] DURATION {dur:.2f}s < {MIN_DURATION_SEC:.0f}s (target 30–58s; sweet spot 30–52s)")
    else:
        passes.append(f"[1. Length & Ratio] PASS — 9:16 (1080x1920), {dur:.2f}s (inside 30–60s safe window)")

    if mp4_path and os.path.exists(mp4_path):
        actual_dur = probe_duration(mp4_path)
        size_mb = os.path.getsize(mp4_path) / (1024 * 1024)
        if actual_dur > MAX_DURATION_SEC:
            fails.append(f"[1. MP4 Duration] Rendered MP4 is {actual_dur:.2f}s (> {MAX_DURATION_SEC:.0f}s)")
        if size_mb > MAX_SIZE_MB:
            fails.append(f"[1. MP4 Size] Rendered MP4 is {size_mb:.2f} MB (> {MAX_SIZE_MB:.0f} MB)")
        else:
            passes.append(f"[1. MP4 File] PASS — {actual_dur:.2f}s, {size_mb:.2f} MB (<= {MAX_SIZE_MB:.0f} MB)")

    # 2. Triple-Aligned Hook, Zero-Greeting Lint & Subtitle Presence Gate
    from engine.gemini_tts import strip_script_directives

    script_path = os.path.join(d, "script.txt")
    if os.path.exists(script_path):
        with open(script_path, encoding="utf-8") as sf:
            script_txt = strip_script_directives(sf.read())
    else:
        script_txt = ""
    first_chunk = script_txt[:45]
    if any(g in first_chunk for g in GREETING_PATTERNS):
        fails.append("[2. Hook] Opening contains a greeting/filler ('안녕하세요'/'오늘은...'). Start directly with the hook!")
    else:
        passes.append("[2. Hook] PASS — Zero-greeting opening detected")

    hook_lines = getattr(scene, "HOOK_LINES", None)
    if hook_lines:
        if len(hook_lines) > 2:
            warns.append(f"[2. Hook Text] HOOK_LINES has {len(hook_lines)} lines (keep <=2 lines for 0–1.5s scan).")
        elif any(len(str(ln).strip()) > 15 for ln in hook_lines):
            warns.append(f"[2. Hook Text] A hook line exceeds 15 chars: {hook_lines} (8–12 chars/line converts best).")
        else:
            passes.append(f"[2. Hook Text] PASS — 2-line punchy hook: {' / '.join(hook_lines)}")
    else:
        warns.append("[2. Hook Text] HOOK_LINES not declared on scene (recommend 3-way aligned 0–2s centered hook).")

    subs = getattr(scene, "SUBTITLES", None) or getattr(scene, "SUBS", None)
    if not subs and not getattr(scene, "MANUAL_SUBTITLES", False):
        fails.append("[2. Subtitles] Missing SUBTITLES/SUBS on scene (required for kinetic auto-subtitle compositing).")
    else:
        passes.append(f"[2. Subtitles] PASS — {len(subs) if subs else 'manual'} subtitle cues configured")

    # 3. Begging / Exit-Signal CTA Lint
    bad_cta = [p for p in BEGGING_CTA_PATTERNS if p in script_txt]
    if bad_cta:
        fails.append(f"[3. CTA] Begging/exit-signal CTA found ({bad_cta}). Use an opinion-question or seamless loop instead!")
    else:
        passes.append("[3. CTA] PASS — No begging/exit-signal CTA phrases")

    # 4. Meme Reused-Content & Sidecar Credit Check (strict FAIL on >20% ratio or >3.5s/clip)
    memes = getattr(scene, "MEMES", [])
    meme_warns = validate_memes(memes, dur)
    meme_hard_fails = 0
    for mw in meme_warns:
        if "exceeds 3.5s" in mw or "exceeds 20%" in mw or "20%" in mw or "3.5s" in mw:
            fails.append(f"[4. Memes] {mw}")
            meme_hard_fails += 1
        else:
            warns.append(f"[4. Memes] {mw}")
    ext_clips = [m for m in memes if not str(m.get("src", "")).startswith("comic:")]
    if ext_clips:
        sidecars = collect_meme_credits(d)
        missing_files = [m.get("src") for m in ext_clips if not resolve_meme_path(d, str(m.get("src", "")))]
        if missing_files:
            warns.append(f"[4. Memes] Referenced clip(s) not found locally (will fall back to comic): {missing_files}")
        if not sidecars:
            warns.append("[4. Memes] External meme video used without `.meme.json` credit sidecar in assets/memes/.")
    if not meme_warns and meme_hard_fails == 0:
        passes.append(f"[4. Memes / Reused Content] PASS — {len(memes)} meme beat(s), <=20% ratio & <=3.5s/clip")

    # 5. Copyright-Safe Royalty-Free Audio & CC BY Attribution
    bgm_path, _ = resolve_music_track(getattr(scene, "MUSIC", None))
    in_catalog = bool(bgm_path and os.path.abspath(bgm_path).startswith(os.path.join(ROOT, "assets", "music")))
    if getattr(scene, "MUSIC", None) and not in_catalog:
        warns.append(f"[5. Music] BGM '{bgm_path}' is outside bundled royalty-free catalog. Verify 0% Content ID risk!")
    else:
        passes.append("[5. Music] PASS — Bundled royalty-free track (with sidechain VO ducking)")
    if not getattr(scene, "ATTRIBUTION", True):
        fails.append("[5. Attribution] ATTRIBUTION=False violates EOxCloudless Sentinel-2 CC BY 4.0 license!")
    else:
        passes.append("[5. Attribution] PASS — CC BY 4.0 satellite credit enabled")

    # 6. Metadata (21–40 char mobile title, 3–5 hashtags, AI-use disclosure flag)
    meta_path = os.path.join(d, "metadata.json")
    if os.path.exists(meta_path):
        with open(meta_path, encoding="utf-8") as mf:
            meta = json.load(mf)
        title = str(meta.get("title", "")).strip()
        tags = meta.get("hashtags", [])
        if not title:
            fails.append("[6. Metadata] Empty title in metadata.json")
        elif len(title) > 100:
            fails.append(f"[6. Metadata] Title exceeds YouTube 100-char limit ({len(title)} chars)")
        elif not (18 <= len(title) <= 44):
            warns.append(f"[6. Metadata] Title is {len(title)} chars (sweet spot: 21–40 chars for mobile Shorts feed)")
        else:
            passes.append(f"[6. Metadata Title] PASS — '{title}' ({len(title)} chars)")
        if len(tags) > 60:
            fails.append("[6. Hashtags] >60 hashtags causes YouTube to ignore ALL hashtags!")
        elif len(set(tags)) != len(tags):
            fails.append("[6. Hashtags] Duplicate hashtags detected (spam filter risk)")
        elif not (3 <= len(tags) <= 5):
            warns.append(f"[6. Hashtags] {len(tags)} hashtags (3–5 niche hashtags recommended)")
        else:
            passes.append(f"[6. Hashtags] PASS — {' '.join(tags)}")
        if "containsSyntheticMedia" not in meta:
            warns.append("[6. AI Disclosure] Set boolean `containsSyntheticMedia` in metadata.json.")
        else:
            passes.append(f"[6. AI Disclosure] PASS — containsSyntheticMedia={meta['containsSyntheticMedia']}")
    else:
        warns.append("[6. Metadata] Missing metadata.json (title 21–40 chars, 3–5 hashtags, AI disclosure flag)")

    # 7. Voiceover Commercial Readiness
    vo_files = [os.path.basename(f) for f, _ in getattr(scene, "VO", [])]
    vmeta_path = os.path.join(d, "vo", "voice_meta.json")
    if any("placeholder" in f for f in vo_files):
        warns.append("[7. Voiceover] Using placeholder edge-tts (`vo/placeholder.mp3`). Run `make.py tts <proj> --engine gemini` or record `vo/voice.mp3`.")
    elif os.path.exists(vmeta_path):
        with open(vmeta_path, encoding="utf-8") as vf:
            vm = json.load(vf)
        passes.append(f"[7. Voiceover] PASS — Gemini TTS custom voice ({vm.get('voice_alias') or vm.get('voice_id')}, {vm.get('model')})")
    else:
        passes.append("[7. Voiceover] PASS — Custom voiceover track active")

    # 8. Safe-Zone Multi-Country Camera Framing Gate (`FRAME_CHECKS`, unified with engine/brand.py SSOT + 2.5D warp)
    # Format: FRAME_CHECKS = [(t_sec, [(label, lon, lat), ...]), ...]
    frame_checks = getattr(scene, "FRAME_CHECKS", None)
    if frame_checks:
        cam_fn = getattr(scene, "camera", None)
        framing_errors: list[str] = []
        total_pts = 0
        if callable(cam_fn):
            x_min, x_max = float(SAFE_LEFT), float(SAFE_RIGHT)
            y_min, y_max = float(SAFE_TOP), float(SAFE_BOTTOM)
            for check_t, pts in frame_checks:
                v = cam_fn(float(check_t))
                H_mat = compute_perspective_25d_matrix(
                    W, H, getattr(v, "pitch", 0.0), getattr(v, "bearing", 0.0)
                )
                for lbl, lon, lat in pts:
                    total_pts += 1
                    sx, sy = v.screen_pt(float(lon), float(lat), W=W, H=H)
                    if H_mat is not None:
                        sx, sy = project_25d(sx, sy, H_mat)
                    if not (x_min <= sx <= x_max and y_min <= sy <= y_max):
                        framing_errors.append(
                            f"t={float(check_t):.2f}s '{lbl}' ({lon:.1f},{lat:.1f}) -> px=({sx:.0f},{sy:.0f}) "
                            f"outside safe box x:[{x_min:.0f}..{x_max:.0f}], y:[{y_min:.0f}..{y_max:.0f}]"
                        )
        if framing_errors:
            for fe in framing_errors:
                fails.append(f"[8. Framing] OFF-SCREEN / CLIPPED: {fe}")
        else:
            passes.append(
                f"[8. Framing] PASS — All {total_pts} key country/map cue(s) inside 9:16 Safe Zone (x:62..920, y:275..1460)"
            )
    else:
        warns.append("[8. Framing] FRAME_CHECKS not declared on scene (declare key geographic cues to verify Safe Zone).")

    # 9. Audio Stream & Audible Volume Gate (ensures MP4 is never silent & iOS-compatible AAC-LC)
    if mp4_path and os.path.exists(mp4_path):
        try:
            a_probe = subprocess.check_output(
                ["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=codec_name,channels,sample_rate", "-of", "csv=p=0", mp4_path],
                text=True,
            ).strip()
            if not a_probe:
                fails.append("[9. Audio] Missing audio stream in rendered MP4!")
            else:
                v_out = subprocess.run(
                    ["ffmpeg", "-hide_banner", "-i", mp4_path, "-af", "volumedetect", "-f", "null", "-"],
                    capture_output=True, text=True,
                ).stderr
                m_mean = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", v_out)
                mean_db = float(m_mean.group(1)) if m_mean else -99.0
                if mean_db < -34.0:
                    fails.append(f"[9. Audio] Audio track is near-silent (mean_volume={mean_db:.1f} dB)!")
                else:
                    passes.append(f"[9. Audio] PASS — {a_probe}, mean={mean_db:.1f} dB (audible & mobile-safe)")
        except Exception as exc:
            warns.append(f"[9. Audio] Could not probe MP4 audio: {exc}")

    print("\n============== PRE-PUBLISH QA GATE ==============")
    for p_msg in passes:
        print(f"  OK   {p_msg}")
    for w_msg in warns:
        print(f"  WARN {w_msg}")
    for f_msg in fails:
        print(f"  FAIL {f_msg}")
    print("=================================================")
    return len(fails) == 0, warns, fails


def cmd_check(a) -> None:
    d = project_dir(a.project)
    name = os.path.basename(d)
    mp4 = os.path.join(ROOT, "out", f"{name}.mp4")
    ok, _, _ = run_prepublish_check(d, mp4 if os.path.exists(mp4) else None)
    if not ok:
        sys.exit(2)


def cmd_sheet(a) -> None:
    from engine.render import render_contact_sheet

    d = project_dir(a.project)
    out = a.out or os.path.join(d, "contact_sheet.png")
    render_contact_sheet(resolve_scene_path(d), out, every=a.every, cols=a.cols, res=a.res)


def cmd_stills(a) -> None:
    from engine.render import render_stills

    d = project_dir(a.project)
    paths = render_stills(resolve_scene_path(d), a.times, os.path.join(d, "stills"), res=a.res)
    for p in paths:
        print(p)


def cmd_render(a) -> None:
    from engine.render import render_video

    d = project_dir(a.project)
    name = os.path.basename(d)
    out = a.out or os.path.join(ROOT, "out", f"{name}_video.mp4")
    render_video(
        resolve_scene_path(d),
        out,
        res=a.res,
        workers=a.workers,
        crf=a.crf,
        clean_parts=a.clean,
    )


def cmd_final(a) -> None:
    from engine.audio import mix_project
    from engine.render import MAX_DURATION_SEC, MAX_SIZE_MB, credits_report, load_scene, render_video
    from engine.timing import probe_duration

    d = project_dir(a.project)
    name = os.path.basename(d)
    scene_path = resolve_scene_path(d)
    video_only = os.path.join(ROOT, "out", f"{name}_video.mp4")
    final_mp4 = a.out or os.path.join(ROOT, "out", f"{name}.mp4")
    credits_txt = os.path.join(ROOT, "out", f"{name}_credits.txt")

    if not a.mix_only:
        render_video(scene_path, video_only, res=a.res, workers=a.workers, crf=a.crf, clean_parts=a.clean)
    scene = load_scene(scene_path)
    mix_project(d, scene, video_only, final_mp4)

    with open(credits_txt, "w", encoding="utf-8") as f:
        f.write(credits_report(scene_path))

    dur = probe_duration(final_mp4)
    size_mb = os.path.getsize(final_mp4) / (1024 * 1024)
    print("\n================ FINAL QA SUMMARY ================")
    print(f"Output:   {final_mp4}")
    print(f"Credits:  {credits_txt}")
    print(f"Duration: {dur:.2f}s (target 30–60s, hard cap <= {MAX_DURATION_SEC:.0f}s : {'PASS' if dur <= MAX_DURATION_SEC else 'FAIL'})")
    print(f"Size:     {size_mb:.2f} MB (limit <= {MAX_SIZE_MB:.0f} MB : {'PASS' if size_mb <= MAX_SIZE_MB else 'FAIL'})")
    print("==================================================")
    ok, _, _ = run_prepublish_check(d, final_mp4, scene_path=scene_path)
    if dur > MAX_DURATION_SEC or size_mb > MAX_SIZE_MB or not ok:
        sys.exit(2)


def cmd_storyboard(a) -> None:
    """Runs declarative `storyboard.yaml` with optional A/B hook `--variant`."""
    from engine.audio import mix_project
    from engine.render import credits_report, load_scene, render_contact_sheet, render_stills, render_video

    d = project_dir(a.project)
    name = os.path.basename(d)
    sb_path = os.path.join(d, "storyboard.yaml")
    if not os.path.isfile(sb_path):
        sys.exit(f"Missing declarative storyboard: {sb_path}")

    variant = a.variant or None
    vtag = f"_{variant}" if variant else ""
    if a.action == "check":
        ok, _, _ = run_prepublish_check(d, scene_path=sb_path, variant=variant)
        if not ok:
            sys.exit(2)
    elif a.action == "stills":
        times = a.times or [0.5, 4.0, 12.0, 24.0]
        paths = render_stills(sb_path, times, os.path.join(d, "stills"), res=a.res, variant=variant)
        for p in paths:
            print(p)
    elif a.action == "sheet":
        out = a.out or os.path.join(d, f"contact_sheet{vtag}.png")
        render_contact_sheet(sb_path, out, every=a.every, cols=a.cols, res=a.res, variant=variant)
    elif a.action == "render":
        out = a.out or os.path.join(ROOT, "out", f"{name}{vtag}_video.mp4")
        render_video(sb_path, out, res=a.res, workers=a.workers, crf=a.crf, clean_parts=a.clean, variant=variant)
    elif a.action == "final":
        video_only = os.path.join(ROOT, "out", f"{name}{vtag}_video.mp4")
        final_mp4 = a.out or os.path.join(ROOT, "out", f"{name}{vtag}.mp4")
        credits_txt = os.path.join(ROOT, "out", f"{name}{vtag}_credits.txt")
        render_video(sb_path, video_only, res=a.res, workers=a.workers, crf=a.crf, clean_parts=a.clean, variant=variant)
        scene = load_scene(sb_path, variant=variant)
        mix_project(d, scene, video_only, final_mp4)
        with open(credits_txt, "w", encoding="utf-8") as f:
            f.write(credits_report(sb_path, variant=variant))
        ok, _, _ = run_prepublish_check(d, final_mp4, scene_path=sb_path, variant=variant)
        if not ok:
            sys.exit(2)


def cmd_metrics(a) -> None:
    """Inspects or updates data/channel_metrics.json VPH & hook-weight analytics."""
    from tools.channel_metrics import format_status_report, load_metrics, recommend_hooks, update_video_metric

    if a.metrics_cmd == "status":
        data = load_metrics(a.path)
        print(format_status_report(data, top_n=a.top))
    elif a.metrics_cmd == "recommend":
        data = load_metrics(a.path)
        print(json.dumps(recommend_hooks(data), ensure_ascii=False, indent=2))
    elif a.metrics_cmd == "update":
        data = update_video_metric(
            video_id=a.video_id,
            title=a.title,
            views=a.views,
            hours_since_upload=a.hours,
            hook_type=a.hook_type,
            format_tag=a.format_tag,
            path=a.path,
        )
        print(f"[metrics] updated {a.video_id} ({a.views} views, {a.hours}h) -> {a.path or 'data/channel_metrics.json'}")
        print(format_status_report(data, top_n=5))


def cmd_benchmark(a) -> None:
    """Runs Gemini multimodal video+audio analysis on competitor map/geography Shorts."""
    from tools.competitor_benchmark import run_benchmark

    res = run_benchmark(
        channels=a.channel,
        urls=a.url,
        per_channel=a.per_channel,
        max_total=a.max_total,
        load_all_enabled=a.load_all,
    )
    print(f"[benchmark] done: {len(res.get('videos', []))} video(s) analyzed")


def cmd_thumbnail(a) -> None:
    """Renders a clean subtitle-free 9:16 (1080x1920) YouTube Shorts custom thumbnail JPEG."""
    from engine.thumbnail import render_thumbnail

    d = project_dir(a.project)
    out = render_thumbnail(
        resolve_scene_path(d),
        out_path=a.out,
        t=a.t,
        overlay_hook=a.overlay_hook,
    )
    print(f"[thumbnail] -> {out}")


def cmd_upload(a) -> None:
    """Uploads out/<project>.mp4 (+ metadata.json + optional 9:16 thumbnail.jpg) to YouTube via Data API v3."""
    from tools.youtube_upload import upload_project

    d = project_dir(a.project)
    res = upload_project(
        d,
        mp4_path=a.file,
        privacy=a.privacy,
        publish_at=a.publish_at,
        thumbnail_path=a.thumbnail,
        dry_run=a.dry_run,
        check_auth=a.check_auth,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))


def cmd_credits(a) -> None:
    from engine.render import credits_report

    d = project_dir(a.project)
    print(credits_report(resolve_scene_path(d)))


def cmd_asset(a) -> None:
    from engine.assets import collect_asset_credits, fetch_wikimedia_asset, search_wikimedia_assets

    act = a.asset_cmd
    if act == "search":
        res = search_wikimedia_assets(a.query, limit=a.limit)
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif act == "fetch":
        d = project_dir(a.project)
        out_dir = os.path.join(d, "assets", "cutouts")
        res = fetch_wikimedia_asset(a.source, out_dir=out_dir, name=a.name, cutout=a.cutout, sticker=a.sticker)
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif act == "credits":
        d = project_dir(a.project)
        items = collect_asset_credits(d)
        if not items:
            print("No .asset.json credit sidecars found.")
        else:
            for line in items:
                print(f"- {line}")


def cmd_export_timeline(a) -> None:
    from engine.timeline_export import export_project_timeline

    d = project_dir(a.project)
    name = os.path.basename(d)
    out = a.out or os.path.join(ROOT, "out", f"{name}_timeline.json")
    tl = export_project_timeline(d, out_json=out, sample_hz=a.hz)
    print(f"[timeline] exported {tl['total_frames']} frames ({tl['duration']}s, {len(tl['camera_samples'])} cam samples) -> {out}")


def cmd_render_hybrid(a) -> None:
    from engine.audio import mix_project
    from engine.render import load_scene
    from engine.timeline_export import export_project_timeline

    d = project_dir(a.project)
    name = os.path.basename(d)
    tl_json = os.path.join(ROOT, "out", f"{name}_timeline.json")
    video_only = os.path.join(ROOT, "out", f"{name}_hybrid_video.mp4")
    final_mp4 = a.out or os.path.join(ROOT, "out", f"{name}_hybrid.mp4")
    export_project_timeline(d, out_json=tl_json, sample_hz=a.hz)

    web_dir = os.path.join(ROOT, "web-renderer")
    if not os.path.isdir(os.path.join(web_dir, "node_modules")):
        sys.exit("Install P2 hybrid renderer first: `cd web-renderer && npm install`")
    props_json = json.dumps({"timeline": json.load(open(tl_json, encoding="utf-8"))}, ensure_ascii=False)
    props_file = os.path.join(ROOT, "out", f"{name}_remotion_props.json")
    with open(props_file, "w", encoding="utf-8") as pf:
        pf.write(props_json)

    cmd = ["npx", "remotion", "render", "src/index.ts", "AtlasShort", video_only, "--props", props_file]
    if a.browser_executable:
        cmd += ["--browser-executable", a.browser_executable]
    subprocess.run(cmd, cwd=web_dir, check=True)
    scene = load_scene(os.path.join(d, "scene.py"))
    mix_project(d, scene, video_only, final_mp4)
    print(f"[hybrid] -> {final_mp4}")


def cmd_catalog(a) -> None:
    """Lists and optionally renders a showcase sheet for the articulated 2D vector characters."""
    from engine import sprites

    print("=== Atlas Shorts — Articulated Vector Characters (engine/sprites.py) ===")
    print(f"Roles ({len(sprites.CHARACTER_ROLES)}):   " + ", ".join(sprites.CHARACTER_ROLES))
    print(f"Actions ({len(sprites.CHARACTER_ACTIONS)}): " + ", ".join(sprites.CHARACTER_ACTIONS))
    print(f"Moods ({len(sprites.CHARACTER_MOODS)}):   " + ", ".join(sprites.CHARACTER_MOODS))
    print(f"Props ({len(sprites.CHARACTER_PROPS)}):   " + ", ".join(sprites.CHARACTER_PROPS))

    if not a.render:
        return

    import cairo
    from PIL import Image
    from engine.typography import paint_text

    out_dir = os.path.abspath(a.out or os.path.join(ROOT, "out", "catalog"))
    os.makedirs(out_dir, exist_ok=True)

    char_showcase = [
        ("explorer · point", "explorer", "point", "happy", None),
        ("explorer · think", "explorer", "think", "confused", None),
        ("explorer · shrug", "explorer", "shrug", "confused", None),
        ("explorer · mindblown", "explorer", "mindblown", "starry", None),
        ("explorer · sweat", "explorer", "sweat", "sweating", None),
        ("explorer · facepalm", "explorer", "facepalm", "sad", None),
        ("detective · spy", "detective", "spy", "determined", "magnifying_glass"),
        ("tycoon · rich", "tycoon", "rich", "smug", "cash"),
        ("citizen · cry", "citizen", "cry", "sad", None),
        ("voter · angry", "voter", "angry", "angry", "sign"),
        ("graduate · cheer", "graduate", "cheer", "happy", "scroll"),
        ("scientist · talk", "scientist", "talk", "happy", "flask"),
        ("artist · idle", "artist", "idle", "happy", "palette"),
        ("santa · wave", "santa", "wave", "smug", "surfboard"),
        ("soldier · salute", "soldier", "salute", "determined", None),
        ("chef · walk", "chef", "walk", "happy", "trophy"),
    ]
    cols, cw, ch, hdr = 4, 300, 290, 112
    rows = (len(char_showcase) + cols - 1) // cols
    W_s, H_s = cols * cw, hdr + rows * ch
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W_s, H_s)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(0.075, 0.115, 0.185)
    ctx.paint()
    paint_text(ctx, "Atlas Shorts — 관절 캐릭터 (15역할 · 18액션 · 10표정)", W_s * 0.5, 44, anchor="center", family="gmarket_bold", size=34, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(10, 14, 22, 240))
    paint_text(ctx, "sprites.person(ctx, x, y, role=..., action=..., mood=..., prop=...)", W_s * 0.5, 86, anchor="center", family="gmarket_bold", size=21, fill=(255, 212, 76, 255), stroke_width=0, shadow_alpha=0)
    for idx, it in enumerate(char_showcase):
        r, c = divmod(idx, cols)
        x0, y0 = c * cw, hdr + r * ch
        ctx.set_source_rgba(1, 1, 1, 0.05)
        ctx.rectangle(x0 + 8, y0 + 8, cw - 16, ch - 16)
        ctx.fill()
        sprites.person(ctx, x0 + cw * 0.5, y0 + ch - 52, scale=1.55, role=it[1], action=it[2], mood=it[3], prop=it[4], t=0.16, sign_text="반대!")
        paint_text(ctx, it[0], x0 + cw * 0.5, y0 + ch - 22, anchor="center", family="gmarket_bold", size=19, fill=(255, 216, 92, 255), shadow_alpha=0)
    surf.flush()
    jpg_path = os.path.join(out_dir, "characters_articulated_16.jpg")
    im = Image.frombuffer("RGBA", (W_s, H_s), memoryview(surf.get_data()), "raw", "BGRA", 0, 1).convert("RGB")
    im.save(jpg_path, quality=93)
    print(f"[catalog] rendered -> {jpg_path} ({W_s}x{H_s})")


def main() -> None:
    p = argparse.ArgumentParser(prog="make.py", description="Atlas Shorts v2 — Korean Editorial Map Shorts CLI (30–60s)")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_new = sub.add_parser("new")
    p_new.add_argument("project")
    p_new.add_argument("--text")
    p_new.add_argument("--text-str")
    p_new.set_defaults(fn=cmd_new)

    p_tts = sub.add_parser("tts")
    p_tts.add_argument("project")
    p_tts.add_argument("--engine", choices=["auto", "gemini", "edge"], default="auto")
    p_tts.add_argument("--voice", default="")
    p_tts.add_argument("--style", default="")
    p_tts.add_argument("--model", default="")
    p_tts.add_argument("--rate", default="+14%")
    p_tts.add_argument("--max-sec", type=float, default=54.0)
    p_tts.add_argument("--min-sec", type=float, default=28.5)
    p_tts.add_argument("--whisper-model", default="small")
    p_tts.set_defaults(fn=cmd_tts)

    p_vc = sub.add_parser("voice", help="Design & manage persistent Gemini 3.8 Flash TTS custom voices")
    vc_sub = p_vc.add_subparsers(dest="voice_cmd", required=True)
    p_vd = vc_sub.add_parser("design")
    p_vd.add_argument("alias")
    p_vd.add_argument("--prompt", default="")
    p_vd.add_argument("--prompt-file", default="")
    p_vd.add_argument("--display-name", default="")
    p_vd.add_argument("--gender", default="male", choices=["male", "female"])
    p_vd.add_argument("--lang", default="ko-KR")
    p_vd.add_argument("--model", default="gemini-3.8-flash-tts")
    p_vd.add_argument("--default-style", default="energetic, casual, conversational Korean Shorts pace")
    p_vd.add_argument("--preview", default="")
    p_vd.add_argument("--no-default", action="store_true")
    p_vd.set_defaults(fn=cmd_voice)

    p_vl = vc_sub.add_parser("list")
    p_vl.add_argument("--remote", action="store_true")
    p_vl.add_argument("--lang", default=None)
    p_vl.set_defaults(fn=cmd_voice)

    p_al = sub.add_parser("align")
    p_al.add_argument("project")
    p_al.add_argument("--audio")
    p_al.add_argument("--lang", default="ko")
    p_al.add_argument("--model", default="small")
    p_al.set_defaults(fn=cmd_align)

    p_w = sub.add_parser("words")
    p_w.add_argument("project")
    p_w.add_argument("--offset", type=float, default=0.20)
    p_w.set_defaults(fn=cmd_words)

    p_f = sub.add_parser("find")
    p_f.add_argument("query", nargs="+")
    p_f.set_defaults(fn=cmd_find)

    # Real reaction meme integration subcommands (GIPHY API + Vlipsy/agent-memes + local)
    p_mm = sub.add_parser("meme", help="Search, preview, fetch & credit real reaction clips (GIPHY / Vlipsy)")
    mm_sub = p_mm.add_subparsers(dest="meme_cmd", required=True)

    p_md = mm_sub.add_parser("doctor")
    p_md.add_argument("--online", action="store_true")
    p_md.set_defaults(fn=cmd_meme)

    for sub_name in ("suggest", "search"):
        p_ms = mm_sub.add_parser(sub_name)
        p_ms.add_argument("query")
        p_ms.add_argument("--provider", choices=["auto", "giphy", "vlipsy"], default="auto")
        p_ms.add_argument("--limit", type=int, default=8)
        p_ms.add_argument("--offset", type=int, default=0)
        p_ms.add_argument("--rating", default="pg-13")
        p_ms.add_argument("--lang", default="en")
        p_ms.add_argument("--safesearch", default="medium")
        p_ms.set_defaults(fn=cmd_meme)

    p_mp = mm_sub.add_parser("preview")
    p_mp.add_argument("ref")
    p_mp.add_argument("--provider", choices=["auto", "giphy", "vlipsy"], default="auto")
    p_mp.add_argument("--out", default=None)
    p_mp.set_defaults(fn=cmd_meme)

    p_mf = mm_sub.add_parser("fetch")
    p_mf.add_argument("project")
    p_mf.add_argument("ref")
    p_mf.add_argument("--provider", choices=["auto", "giphy", "vlipsy"], default="auto")
    p_mf.add_argument("--name", default=None)
    p_mf.set_defaults(fn=cmd_meme)

    p_mc = mm_sub.add_parser("credits")
    p_mc.add_argument("project")
    p_mc.set_defaults(fn=cmd_meme)

    p_msfx = mm_sub.add_parser("sfx-list", help="List built-in vocal & procedural meme SFX")
    p_msfx.set_defaults(fn=cmd_meme)

    p_chk = sub.add_parser("check", help="Run 9-item YouTube Shorts policy, hook, framing & audio QA gate")
    p_chk.add_argument("project")
    p_chk.set_defaults(fn=cmd_check)

    p_sh = sub.add_parser("sheet")
    p_sh.add_argument("project")
    p_sh.add_argument("--every", type=float, default=2.0)
    p_sh.add_argument("--cols", type=int, default=5)
    p_sh.add_argument("--res", type=float, default=0.34)
    p_sh.add_argument("--out")
    p_sh.set_defaults(fn=cmd_sheet)

    p_st = sub.add_parser("stills")
    p_st.add_argument("project")
    p_st.add_argument("times", nargs="+", type=float)
    p_st.add_argument("--res", type=float, default=0.5)
    p_st.set_defaults(fn=cmd_stills)

    p_r = sub.add_parser("render")
    p_r.add_argument("project")
    p_r.add_argument("--res", type=float, default=1.0)
    p_r.add_argument("--workers", type=int, default=4)
    p_r.add_argument("--crf", type=int, default=18)
    p_r.add_argument("--clean", action="store_true")
    p_r.add_argument("--out")
    p_r.set_defaults(fn=cmd_render)

    p_fin = sub.add_parser("final")
    p_fin.add_argument("project")
    p_fin.add_argument("--res", type=float, default=1.0)
    p_fin.add_argument("--workers", type=int, default=4)
    p_fin.add_argument("--crf", type=int, default=18)
    p_fin.add_argument("--mix-only", action="store_true")
    p_fin.add_argument("--clean", action="store_true")
    p_fin.add_argument("--out")
    p_fin.set_defaults(fn=cmd_final)

    p_th = sub.add_parser("thumbnail", help="Render clean subtitle-free 9:16 (1080x1920) YouTube Shorts custom thumbnail")
    p_th.add_argument("project")
    p_th.add_argument("--t", type=float, default=None, help="Timestamp in seconds (defaults to THUMBNAIL_T or 0.05s)")
    p_th.add_argument("--out", default=None, help="Output JPEG path (defaults to projects/<project>/thumbnail.jpg)")
    p_th.add_argument("--overlay-hook", action="store_true", help="Overlay high-contrast top hook headline from metadata.json")
    p_th.set_defaults(fn=cmd_thumbnail)

    p_up = sub.add_parser("upload", help="Upload out/<project>.mp4 + metadata.json via YouTube Data API v3")
    p_up.add_argument("project")
    p_up.add_argument("--privacy", choices=["unlisted", "private", "public"], default=None)
    p_up.add_argument("--publish-at", dest="publish_at", default=None, help="ISO 8601 schedule time (forces privacyStatus=private)")
    p_up.add_argument("--file", default=None, help="Optional MP4 path override")
    p_up.add_argument("--thumbnail", default=None, help="Optional 9:16 thumbnail JPG/PNG path (auto-uses projects/<project>/thumbnail.jpg if present)")
    p_up.add_argument("--dry-run", action="store_true", help="Validate file & payload without calling network")
    p_up.add_argument("--check-auth", action="store_true", help="Verify OAuth refresh token works (no upload)")
    p_up.set_defaults(fn=cmd_upload)

    p_sb = sub.add_parser("storyboard", help="Render or check declarative storyboard.yaml (+ A/B hook variants)")
    p_sb.add_argument("project")
    p_sb.add_argument("--variant", default=None, help="Hook variant key in storyboard.yaml (e.g. A or B)")
    p_sb.add_argument("--action", choices=["check", "stills", "sheet", "render", "final"], default="check")
    p_sb.add_argument("--times", nargs="+", type=float, default=None)
    p_sb.add_argument("--every", type=float, default=2.0)
    p_sb.add_argument("--cols", type=int, default=5)
    p_sb.add_argument("--res", type=float, default=1.0)
    p_sb.add_argument("--workers", type=int, default=4)
    p_sb.add_argument("--crf", type=int, default=18)
    p_sb.add_argument("--clean", action="store_true")
    p_sb.add_argument("--out", default=None)
    p_sb.set_defaults(fn=cmd_storyboard)

    p_met = sub.add_parser("metrics", help="Track YouTube Shorts VPH & empirically weighted hook performance")
    met_sub = p_met.add_subparsers(dest="metrics_cmd", required=True)
    p_ms_st = met_sub.add_parser("status")
    p_ms_st.add_argument("--top", type=int, default=8)
    p_ms_st.add_argument("--path", default=None)
    p_ms_st.set_defaults(fn=cmd_metrics)
    p_ms_rec = met_sub.add_parser("recommend")
    p_ms_rec.add_argument("--path", default=None)
    p_ms_rec.set_defaults(fn=cmd_metrics)
    p_ms_up = met_sub.add_parser("update")
    p_ms_up.add_argument("video_id")
    p_ms_up.add_argument("--title", required=True)
    p_ms_up.add_argument("--views", type=int, required=True)
    p_ms_up.add_argument("--hours", type=float, required=True)
    p_ms_up.add_argument("--hook-type", default="comparison_scale")
    p_ms_up.add_argument("--format-tag", default="single_story")
    p_ms_up.add_argument("--path", default=None)
    p_ms_up.set_defaults(fn=cmd_metrics)

    p_bm = sub.add_parser("benchmark", help="Analyze competitor map Shorts (video+audio) via Gemini multimodal API")
    p_bm.add_argument("--channel", action="append", default=None, help="YouTube channel ID, @handle, or name (repeatable)")
    p_bm.add_argument("--url", action="append", default=None, help="Explicit YouTube Shorts URL or video ID (repeatable)")
    p_bm.add_argument("--all", dest="load_all", action="store_true", help="Analyze all enabled channels in data/competitor_channels.json")
    p_bm.add_argument("--per-channel", type=int, default=2, help="Top recent Shorts to analyze per channel")
    p_bm.add_argument("--max-total", type=int, default=4, help="Hard cap on total videos analyzed per run")
    p_bm.set_defaults(fn=cmd_benchmark)

    p_cr = sub.add_parser("credits")
    p_cr.add_argument("project")
    p_cr.set_defaults(fn=cmd_credits)

    # P0 Real cutout / SVG brand logo asset CLI
    p_as = sub.add_parser("asset", help="Search, fetch, cutout & stickerize photos/SVG logos (Wikimedia / local)")
    as_sub = p_as.add_subparsers(dest="asset_cmd", required=True)
    p_as_s = as_sub.add_parser("search")
    p_as_s.add_argument("query")
    p_as_s.add_argument("--limit", type=int, default=6)
    p_as_s.set_defaults(fn=cmd_asset)
    p_as_f = as_sub.add_parser("fetch")
    p_as_f.add_argument("project")
    p_as_f.add_argument("source", help="Local file path, image/SVG URL, or Wikimedia Commons query")
    p_as_f.add_argument("--name", default=None)
    p_as_f.add_argument("--cutout", action="store_true", help="Remove background into transparent PNG cutout")
    p_as_f.add_argument("--sticker", action="store_true", help="Add Mapledge white sticker border + drop shadow")
    p_as_f.set_defaults(fn=cmd_asset)
    p_as_c = as_sub.add_parser("credits")
    p_as_c.add_argument("project")
    p_as_c.set_defaults(fn=cmd_asset)

    # P2 Hybrid WebGL (MapLibre GL JS + Remotion) CLI
    p_et = sub.add_parser("export-timeline", help="Export project scene to atlas-shorts/timeline/v1 JSON for P2 WebGL/Remotion")
    p_et.add_argument("project")
    p_et.add_argument("--out", default=None)
    p_et.add_argument("--hz", type=float, default=10.0)
    p_et.set_defaults(fn=cmd_export_timeline)

    p_rh = sub.add_parser("render-hybrid", help="Render project via P2 MapLibre GL JS + Remotion WebGL renderer")
    p_rh.add_argument("project")
    p_rh.add_argument("--out", default=None)
    p_rh.add_argument("--hz", type=float, default=10.0)
    p_rh.add_argument("--browser-executable", default="/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None)
    p_rh.set_defaults(fn=cmd_render_hybrid)

    # Articulated Character Catalog CLI
    p_cat = sub.add_parser("catalog", help="List & render visual showcase sheet for articulated 2D characters")
    p_cat.add_argument("--render", action="store_true", help="Render high-res articulated character showcase JPG sheet")
    p_cat.add_argument("--out", default=None, help="Output directory for catalog sheet (default out/catalog)")
    p_cat.set_defaults(fn=cmd_catalog)

    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
