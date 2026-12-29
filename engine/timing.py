"""Word-level voiceover timing & bold centered Korean subtitle synchronization (30–60s Shorts).

Every animation cue in scene.py binds to spoken words (e.g. w("서호주"), w("텍사스"))
so replacing a placeholder TTS voice with a human recording requires zero timeline rewrites.
"""
from __future__ import annotations

import asyncio
import json
import os
import re
import subprocess


def find_vo(project_dir: str) -> str:
    """Relative path of active voiceover audio: real recording (vo/voice.*) preferred over placeholder."""
    for f in ("voice.mp3", "voice.wav", "voice.m4a", "voice.flac", "placeholder.mp3"):
        if os.path.exists(os.path.join(project_dir, "vo", f)):
            return os.path.join("vo", f)
    return os.path.join("vo", "placeholder.mp3")


def norm_ko(token: str) -> str:
    """Normalizes Korean/English tokens by lowercasing, unifying common units, and stripping punctuation."""
    t = token.strip().lower()
    t = re.sub(r"(\d+)\s*킬로미터", r"\1km", t)
    t = re.sub(r"(\d+)\s*센티미터", r"\1cm", t)
    t = re.sub(r"(\d+)\s*밀리미터", r"\1mm", t)
    t = re.sub(r"(\d+)\s*미터", r"\1m", t)
    t = re.sub(r"(\d+)\s*퍼센트", r"\1pct", t)
    t = t.replace("%", "pct")
    return re.sub(r"[^\w가-힣]", "", t)


class Words:
    def __init__(self, path: str, offset: float = 0.0):
        with open(path, encoding="utf-8") as f:
            self.words: list[dict] = json.load(f)
        self.offset = offset
        self.tokens: list[tuple[str, float, float, str]] = []  # (norm, start, end, raw)
        self.sentences: list[tuple[float, float]] = []

        s_start = None
        for w in self.words:
            raw = str(w["word"]).strip()
            st = float(w["start"]) + offset
            en = float(w["end"]) + offset
            parts = raw.split()
            for p in parts:
                self.tokens.append((norm_ko(p), st, en, p))
            if s_start is None:
                s_start = st
            if re.search(r"[.!?…]$", raw):
                self.sentences.append((s_start, en))
                s_start = None
        if s_start is not None and self.words:
            self.sentences.append((s_start, float(self.words[-1]["end"]) + offset))

    def _find(self, phrase: str, n: int = 1) -> tuple[int, int]:
        q = [norm_ko(p) for p in phrase.split() if norm_ko(p)]
        if not q:
            raise KeyError(f"Empty phrase: {phrase!r}")
        hits = 0
        for i in range(len(self.tokens) - len(q) + 1):
            ok = True
            for k in range(len(q)):
                tok = self.tokens[i + k][0]
                if not (tok.startswith(q[k]) or q[k] in tok):
                    ok = False
                    break
            if ok:
                hits += 1
                if hits == n:
                    return i, i + len(q) - 1
        raise KeyError(f"Phrase not found in voiceover: {phrase!r} (#{n})")

    def at(self, phrase: str, n: int = 1) -> float:
        return self.tokens[self._find(phrase, n)[0]][1]

    def end(self, phrase: str, n: int = 1) -> float:
        return self.tokens[self._find(phrase, n)[1]][2]

    def sentence(self, i: int) -> tuple[float, float]:
        if not self.sentences:
            return (0.0, self.last_end)
        idx = max(-len(self.sentences), min(len(self.sentences) - 1, i))
        return self.sentences[idx]

    @property
    def last_end(self) -> float:
        return float(self.tokens[-1][2]) if self.tokens else 0.0

    def build_subtitles(self, max_words: int = 4, max_chars: int = 14) -> list[tuple[float, float, str]]:
        """Groups word timings into punchy 2-4 word Korean subtitles sized for big centered Gmarket Sans Bold."""
        if not self.tokens:
            return []
        subs: list[tuple[float, float, str]] = []
        buf: list[tuple[str, float, float, str]] = []

        def flush():
            if not buf:
                return
            st = buf[0][1]
            en = buf[-1][2]
            txt = " ".join(item[3] for item in buf).strip()
            if txt:
                subs.append((round(st, 3), round(en, 3), txt))
            buf.clear()

        for tok in self.tokens:
            raw = tok[3]
            cur_text = " ".join(item[3] for item in buf)
            candidate_len = len(cur_text) + (1 if cur_text else 0) + len(raw)

            if buf and (len(buf) >= max_words or candidate_len > max_chars):
                flush()
            buf.append(tok)
            if re.search(r"[.!?…]$", raw) or (re.search(r"[,:]$", raw) and len(buf) >= 2):
                flush()
        flush()

        for i in range(len(subs) - 1):
            st, en, txt = subs[i]
            nxt_st = subs[i + 1][0]
            if 0 < nxt_st - en < 0.18:
                subs[i] = (st, nxt_st, txt)
        return subs


def active_subtitle(subs: list[tuple[float, float, str]], t: float) -> tuple[str, float]:
    """Returns (text, alpha) for the voiceover subtitle active at time t."""
    txt, alpha, _ = active_subtitle_ex(subs, t)
    return txt, alpha


def active_subtitle_ex(subs: list[tuple[float, float, str]], t: float) -> tuple[str, float, float]:
    """Returns (text, alpha, elapsed_age_sec) for kinetic pop-in subtitles at time t."""
    for st, en, txt in subs:
        if st - 0.03 <= t <= en + 0.06:
            fade_in = min(1.0, max(0.0, (t - (st - 0.03)) / 0.07))
            fade_out = min(1.0, max(0.0, ((en + 0.06) - t) / 0.08))
            age = max(0.0, t - (st - 0.03))
            return txt, min(fade_in, fade_out), age
    return "", 0.0, 0.0


def snap_to_beat(
    t: float,
    bpm: float = 108.0,
    subdivision: int = 2,
    max_shift: float = 0.12,
    phase: float = 0.0,
) -> float:
    """Snaps timestamp `t` to the nearest musical grid line (default 108 BPM 8th-note = 0.2778s)
    ONLY if within `±max_shift` seconds, preserving natural Korean speech lip/word sync while locking
    visual rises, punches, and SFX crisply onto the channel signature BGM groove!
    """
    if bpm <= 0 or subdivision <= 0:
        return float(t)
    grid = (60.0 / float(bpm)) / float(subdivision)
    nearest = phase + round((float(t) - phase) / grid) * grid
    if abs(nearest - float(t)) <= max_shift:
        return round(max(0.0, nearest), 3)
    return round(max(0.0, float(t)), 3)


class BeatGrid:
    """Musical beat quantizer & pulse envelope generator locked to the channel signature BGM (108 BPM)."""

    def __init__(self, bpm: float = 108.0, phase: float = 0.0):
        self.bpm = float(bpm)
        self.phase = float(phase)
        self.beat_sec = 60.0 / self.bpm

    def snap(self, t: float, subdivision: int = 2, max_shift: float = 0.12) -> float:
        return snap_to_beat(t, bpm=self.bpm, subdivision=subdivision, max_shift=max_shift, phase=self.phase)

    def pulse(self, t: float, decay: float = 5.5) -> float:
        """Returns a [0..1] subtle rhythmic beat pulse at time `t` for UI/map micro-breathing."""
        import math as _m

        pos = max(0.0, float(t) - self.phase) / self.beat_sec
        frac = pos - _m.floor(pos)
        return float(_m.exp(-frac * decay))


def probe_duration(audio_path: str) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            audio_path,
        ],
        text=True,
    ).strip()
    return float(out)


def _restore_korean_punctuation(words: list[dict], script_text: str) -> list[dict]:
    """Restores original punctuation & spacing from script.txt onto edge-tts WordBoundary tokens."""
    script_tokens = script_text.split()
    if not words or not script_tokens:
        return words

    out = []
    si = 0
    for w in words:
        w_clean = norm_ko(w["word"])
        if si < len(script_tokens):
            s_clean = norm_ko(script_tokens[si])
            if s_clean == w_clean or (w_clean and (s_clean.startswith(w_clean) or w_clean.startswith(s_clean))):
                out.append(dict(word=script_tokens[si], start=w["start"], end=w["end"]))
                si += 1
                continue
        out.append(w)
    return out


async def _synth_edge_tts(text: str, out_mp3: str, voice: str, rate: str) -> list[dict]:
    import edge_tts

    comm = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
    words: list[dict] = []
    with open(out_mp3, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                words.append(
                    dict(
                        word=chunk["text"],
                        start=round(chunk["offset"] / 1e7, 3),
                        end=round((chunk["offset"] + chunk["duration"]) / 1e7, 3),
                    )
                )
    return words


def generate_korean_tts(
    script_text: str,
    vo_dir: str,
    voice: str = "ko-KR-InJoonNeural",
    rate: str = "+14%",
    max_duration: float = 54.0,
    min_duration: float = 28.5,
) -> tuple[str, list[dict], float]:
    """Synthesizes Korean TTS + exact word timings, auto-fitting inside the 30–60s Shorts window."""
    os.makedirs(vo_dir, exist_ok=True)
    out_mp3 = os.path.join(vo_dir, "placeholder.mp3")
    out_json = os.path.join(vo_dir, "words.json")

    base_rate = int(rate.replace("%", "").strip() or "14")
    clean_script = re.sub(r"\s+", " ", script_text).strip()

    def _run_rate(r_val: int) -> tuple[list[dict], float]:
        r_str = f"{'+' if r_val >= 0 else ''}{r_val}%"
        words = asyncio.run(_synth_edge_tts(clean_script, out_mp3, voice, r_str))
        dur_val = probe_duration(out_mp3)
        restored = _restore_korean_punctuation(words, clean_script)
        if not restored:
            toks = clean_script.split()
            tot_c = sum(max(2, len(t)) for t in toks)
            cur = 0.05
            for tok in toks:
                span = (max(2, len(tok)) / max(1, tot_c)) * max(0.5, dur_val - 0.1)
                restored.append(dict(word=tok, start=round(cur, 3), end=round(cur + span, 3)))
                cur += span
        return restored, dur_val

    chosen_words, dur = _run_rate(base_rate)

    # Tighten pace if exceeding max_duration (keep strictly clear of 60s Content ID cliff!)
    if dur > max_duration:
        for step in (6, 12, 18, 26):
            r_val = min(44, base_rate + step)
            print(f"[tts] duration {dur:.2f}s > {max_duration:.1f}s, tightening pace to +{r_val}%...", flush=True)
            chosen_words, dur = _run_rate(r_val)
            if dur <= max_duration:
                break
    elif dur < min_duration and base_rate > 4:
        # Relax pace slightly if under target 30s floor
        r_val = max(2, base_rate - 8)
        print(f"[tts] duration {dur:.2f}s < {min_duration:.1f}s, relaxing pace to +{r_val}%...", flush=True)
        w2, d2 = _run_rate(r_val)
        if d2 <= max_duration:
            chosen_words, dur = w2, d2

    if dur < min_duration:
        print(
            f"[tts] WARNING: speech is {dur:.2f}s (< {min_duration:.1f}s). "
            "For 38–52s story Shorts, expand script.txt to ~65–90 Korean words.",
            flush=True,
        )

    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(chosen_words, f, ensure_ascii=False, indent=2)
    return out_mp3, chosen_words, dur
