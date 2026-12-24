#!/usr/bin/env python3
"""Atlas Shorts CLI — Editorial documentary Korean Map Shorts production tool.

Commands:
  new     <name> [--text file.txt | --text-str "..."]  Scaffold a new Shorts project
  tts     <project> [--voice ko-KR-InJoonNeural]       Synthesize Korean TTS + word timings (<=30s auto-fit)
  align   <project> [--audio vo/voice.mp3]             Align custom human voiceover with faster-whisper
  words   <project>                                    Inspect word & subtitle timings
  find    <query>                                      Search countries/admin1/cities in Korean or English
  sheet   <project> [--every 1.5]                      Render fast QA contact sheet before full render
  stills  <project> t1 t2 ...                          Render exact-second preview PNGs
  render  <project> [--res 1.0] [--workers 4]          Render video track only (chunked & resumable)
  final   <project> [--mix-only] [--workers 4]         Full render + SFX + documentary BGM + <=30s/<=60MB QA
  credits <project>                                    Print & save imagery/data/audio license credits
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)


def project_dir(p: str) -> str:
    for cand in (p, os.path.join(ROOT, "projects", p)):
        if os.path.isdir(cand) and (
            os.path.isfile(os.path.join(cand, "scene.py")) or os.path.isfile(os.path.join(cand, "script.txt"))
        ):
            return os.path.abspath(cand)
    sys.exit(f"Project not found: {p}")


def cmd_new(a) -> None:
    d = os.path.join(ROOT, "projects", a.project)
    os.makedirs(os.path.join(d, "vo"), exist_ok=True)
    txt = a.text_str or (open(a.text, encoding="utf-8").read() if a.text else "")
    if txt:
        with open(os.path.join(d, "script.txt"), "w", encoding="utf-8") as f:
            f.write(txt.strip() + "\n")
    scene_p = os.path.join(d, "scene.py")
    if not os.path.exists(scene_p):
        with open(scene_p, "w", encoding="utf-8") as f:
            f.write(
                '"""Starter Atlas Shorts scene — edit beats using docs/STYLE_GUIDE.md and docs/RECIPES.md."""\n'
                "import os\n"
                "from engine import ease as E\n"
                "from engine.camera import CameraPath, View\n"
                "from engine.geo import all_borders, country\n"
                "from engine.timing import Words, active_subtitle, find_vo\n"
                "from engine.typography import voiceover_subtitle, year_header\n\n"
                "HERE = os.path.dirname(os.path.abspath(__file__))\n"
                "W, H, FPS = 1080, 1920, 30\n"
                'TILE_PROVIDER = "s2"\n'
                "ATTRIBUTION = True\n"
                'MUSIC = ("contemplative", -18.0)\n'
                "VW = Words(os.path.join(HERE, 'vo', 'words.json'), offset=0.25)\n"
                "VO = [(find_vo(HERE), 0.25)]\n"
                "DURATION = min(29.5, round(VW.last_end + 1.2, 2))\n"
                "SUBS = VW.build_subtitles()\n"
                "SFX = []\n"
                "KOR = country('KOR')\n"
                "cam = CameraPath(View.at(127.8, 36.2, 22)).drift(0, DURATION, zoom=1.08)\n"
                "def setup(): return dict(borders=all_borders())\n"
                "def camera(t): return cam(t)\n"
                "def draw(fr, st):\n"
                "    fr.grade_era(vintage=0.0, darken=0.14)\n"
                "    fr.vignette(0.38)\n"
                "    fr.draw_global_borders(st['borders'], alpha=0.20)\n"
                "    fr.spotlight(KOR, border_progress=E.prog(fr.t, 0.3, 1.5))\n"
                "    year_header(fr.ctx, '2026', alpha=1.0, W=W)\n"
                "    txt, a = active_subtitle(SUBS, fr.t)\n"
                "    voiceover_subtitle(fr.ctx, txt, alpha=a, W=W)\n"
            )
    print(f"Created project at {d}")


def cmd_tts(a) -> None:
    from engine.timing import generate_korean_tts

    d = project_dir(a.project)
    script_path = os.path.join(d, "script.txt")
    if not os.path.exists(script_path):
        sys.exit(f"Missing {script_path}")
    text = open(script_path, encoding="utf-8").read().strip()
    mp3, words, dur = generate_korean_tts(
        text, os.path.join(d, "vo"), voice=a.voice, rate=a.rate, max_duration=a.max_sec
    )
    print(f"[tts] {len(words)} words, {dur:.2f}s -> {mp3} (+ vo/words.json)")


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
    print("\nAuto 2-5 word subtitles:")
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


def cmd_sheet(a) -> None:
    from engine.render import render_contact_sheet

    d = project_dir(a.project)
    out = a.out or os.path.join(d, "contact_sheet.png")
    render_contact_sheet(os.path.join(d, "scene.py"), out, every=a.every, cols=a.cols, res=a.res)


def cmd_stills(a) -> None:
    from engine.render import render_stills

    d = project_dir(a.project)
    paths = render_stills(os.path.join(d, "scene.py"), a.times, os.path.join(d, "stills"), res=a.res)
    for p in paths:
        print(p)


def cmd_render(a) -> None:
    from engine.render import render_video

    d = project_dir(a.project)
    name = os.path.basename(d)
    out = a.out or os.path.join(ROOT, "out", f"{name}_video.mp4")
    render_video(
        os.path.join(d, "scene.py"),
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
    scene_path = os.path.join(d, "scene.py")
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
    print(f"Duration: {dur:.2f}s (limit <= {MAX_DURATION_SEC:.1f}s : {'PASS' if dur <= MAX_DURATION_SEC else 'FAIL'})")
    print(f"Size:     {size_mb:.2f} MB (limit <= {MAX_SIZE_MB:.1f} MB : {'PASS' if size_mb <= MAX_SIZE_MB else 'FAIL'})")
    print("==================================================")
    if dur > MAX_DURATION_SEC or size_mb > MAX_SIZE_MB:
        sys.exit(2)


def cmd_credits(a) -> None:
    from engine.render import credits_report

    d = project_dir(a.project)
    print(credits_report(os.path.join(d, "scene.py")))


def main() -> None:
    p = argparse.ArgumentParser(prog="make.py", description="Atlas Shorts — Korean Editorial Map Documentary CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_new = sub.add_parser("new")
    p_new.add_argument("project")
    p_new.add_argument("--text")
    p_new.add_argument("--text-str")
    p_new.set_defaults(fn=cmd_new)

    p_tts = sub.add_parser("tts")
    p_tts.add_argument("project")
    p_tts.add_argument("--voice", default="ko-KR-InJoonNeural")
    p_tts.add_argument("--rate", default="+10%")
    p_tts.add_argument("--max-sec", type=float, default=28.2)
    p_tts.set_defaults(fn=cmd_tts)

    p_al = sub.add_parser("align")
    p_al.add_argument("project")
    p_al.add_argument("--audio")
    p_al.add_argument("--lang", default="ko")
    p_al.add_argument("--model", default="small")
    p_al.set_defaults(fn=cmd_align)

    p_w = sub.add_parser("words")
    p_w.add_argument("project")
    p_w.add_argument("--offset", type=float, default=0.25)
    p_w.set_defaults(fn=cmd_words)

    p_f = sub.add_parser("find")
    p_f.add_argument("query", nargs="+")
    p_f.set_defaults(fn=cmd_find)

    p_sh = sub.add_parser("sheet")
    p_sh.add_argument("project")
    p_sh.add_argument("--every", type=float, default=1.5)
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

    p_cr = sub.add_parser("credits")
    p_cr.add_argument("project")
    p_cr.set_defaults(fn=cmd_credits)

    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
