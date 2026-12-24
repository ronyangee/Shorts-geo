"""Gemini 3.8 Flash TTS + Native Voice Design + Whisper-aligned Korean word timestamps.

Security:
- Reads `GEMINI_API_KEY` from environment variable or gitignored `.env` only.
- Never logs, prints, or writes API keys to project files.

Features:
- Voice Design (`POST /v1beta/voices`): create reusable persistent `voice_...` personas from text prompts.
- Expressive Synthesis (`POST /v1beta/interactions`): per-turn `speech_metadata.style` + inline tags
  (`<laugh>`, `<sigh>`, `<short pause>`) using `gemini-3.8-flash-tts` / `gemini-3.8-flash-lite-tts`.
- Script parsing: supports optional `[style: ...]` lines in `script.txt` for per-beat emotional shifts.
- Millisecond word timing alignment: `faster-whisper` (`word_timestamps=True`) monotonically aligned back
  onto exact Korean script tokens so subtitles & `w("키워드")` animation cues never drift.
"""
from __future__ import annotations

import base64
import difflib
import json
import os
import re
import subprocess
import urllib.error
import urllib.request

from .geo import ROOT
from .timing import norm_ko, probe_duration

API_BASE = "https://generativelanguage.googleapis.com/v1beta"
VOICES_CONFIG_PATH = os.path.join(ROOT, "assets", "voices.json")
DEFAULT_TTS_MODEL = "gemini-3.8-flash-tts"


def load_api_key() -> str:
    """Loads GEMINI_API_KEY from env or gitignored .env file without ever printing it."""
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if key:
        return key
    for env_path in (os.path.join(ROOT, ".env"), os.path.abspath(".env")):
        if os.path.exists(env_path):
            with open(env_path, encoding="utf-8") as f:
                for line in f:
                    s = line.strip()
                    if s.startswith("GEMINI_API_KEY=") and not s.startswith("#"):
                        val = s.split("=", 1)[1].strip().strip('"').strip("'")
                        if val:
                            return val
    return ""


def load_voice_registry() -> dict:
    if os.path.exists(VOICES_CONFIG_PATH):
        with open(VOICES_CONFIG_PATH, encoding="utf-8") as f:
            return json.load(f)
    return {"default": "", "voices": {}}


def save_voice_registry(reg: dict) -> None:
    os.makedirs(os.path.dirname(VOICES_CONFIG_PATH), exist_ok=True)
    with open(VOICES_CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(reg, f, ensure_ascii=False, indent=2)


def resolve_voice(voice_spec: str | None = None) -> tuple[str, str, str]:
    """Resolves a voice alias, stored `voice_...` ID, or prebuilt name -> (voice_id, model, default_style)."""
    reg = load_voice_registry()
    voices = reg.get("voices", {})
    key = (voice_spec or reg.get("default") or "").strip()
    if key in voices:
        v = voices[key]
        return (
            v["id"],
            v.get("model", DEFAULT_TTS_MODEL),
            v.get("default_style", "casual, lively, conversational Korean Shorts pace"),
        )
    if key:
        return (key, DEFAULT_TTS_MODEL, "casual, lively, conversational Korean Shorts pace")
    raise ValueError("No Gemini voice configured. Run `python3 make.py voice design <alias> --prompt ...` first.")


def _api_json(method: str, path: str, payload: dict | None = None, timeout: int = 120) -> dict:
    api_key = load_api_key()
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY not found. Set GEMINI_API_KEY in your environment or gitignored .env file."
        )
    url = f"{API_BASE}{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"x-goog-api-key": api_key}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read().decode("utf-8")
            return json.loads(body) if body.strip() else {}
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        # Never leak API key in error output
        raise RuntimeError(f"Gemini API {method} {path} failed (HTTP {e.code}): {err_body[:600]}") from None


def design_voice(
    alias: str,
    design_prompt: str,
    display_name: str | None = None,
    gender: str = "male",
    language_code: str = "ko-KR",
    model: str = DEFAULT_TTS_MODEL,
    default_style: str = "energetic, casual, conversational Korean Shorts storyteller talking to friends at a snappy pace",
    preview_out: str | None = None,
    set_default: bool = True,
) -> dict:
    """Creates a persistent custom voice persona via Gemini Voice Design API (`POST /v1beta/voices`)."""
    payload = {
        "store": True,
        "voice": {
            "model": model,
            "type": "prompted",
            "display_name": display_name or alias,
            "gender": gender,
            "language_code": language_code,
            "prompted": {"input": design_prompt.strip()},
        },
    }
    res = _api_json("POST", "/voices", payload, timeout=90)
    voice_id = res.get("id")
    if not voice_id:
        raise RuntimeError(f"Voice Design API returned no voice id: {list(res.keys())}")

    sample = res.get("sample_audio") or res.get("sampleAudio")
    if preview_out and sample and sample.get("data"):
        os.makedirs(os.path.dirname(os.path.abspath(preview_out)), exist_ok=True)
        with open(preview_out, "wb") as f:
            f.write(base64.b64decode(sample["data"]))

    reg = load_voice_registry()
    reg.setdefault("voices", {})[alias] = {
        "id": voice_id,
        "model": model,
        "display_name": display_name or alias,
        "language_code": language_code,
        "gender": gender,
        "default_style": default_style,
        "design_prompt": design_prompt.strip(),
    }
    if set_default or not reg.get("default"):
        reg["default"] = alias
    save_voice_registry(reg)
    return {"alias": alias, "id": voice_id, "preview_out": preview_out, "expire_time": res.get("expire_time")}


def list_remote_voices(voice_type: str = "prompted", language_code: str | None = None) -> list[dict]:
    qs = f"?type={voice_type}"
    if language_code:
        qs += f"&language_code={language_code}"
    res = _api_json("GET", f"/voices{qs}", None, timeout=30)
    return res.get("voices", [])


def parse_styled_script(script_text: str, default_style: str) -> list[tuple[str, str]]:
    """Parses script.txt into [(text, style), ...] turns.

    Supports optional `[style: ...]` directive lines above any paragraph/line.
    Lines without a directive inherit the active style (starting with `default_style`).
    """
    turns: list[tuple[str, str]] = []
    cur_style = default_style
    buf: list[str] = []

    def flush():
        if buf:
            joined = " ".join(buf).strip()
            if joined:
                turns.append((joined, cur_style))
            buf.clear()

    for raw_line in script_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        m = re.match(r"^\[style\s*:\s*(.+?)\]$", line, flags=re.IGNORECASE)
        if m:
            flush()
            cur_style = m.group(1).strip()
        else:
            buf.append(line)
    flush()
    return turns


def strip_script_directives(script_text: str) -> str:
    """Strips `[style: ...]` lines and `<laugh>` / `<short pause>` vocal tags for clean display text."""
    lines = []
    for raw_line in script_text.splitlines():
        s = raw_line.strip()
        if not s or re.match(r"^\[style\s*:.+?\]$", s, flags=re.IGNORECASE):
            continue
        # Remove inline Gemini vocal event tags like <laugh>, <sigh>, <short pause>, <breath>
        s = re.sub(r"<[^>]+>", " ", s)
        s = re.sub(r"\s+", " ", s).strip()
        if s:
            lines.append(s)
    return " ".join(lines)


def _extract_audio_bytes(interaction_resp: dict) -> bytes:
    """Extracts base64 WAV audio bytes from a Gemini Interactions API response."""
    # Direct output_audio shortcut if present
    oa = interaction_resp.get("output_audio") or interaction_resp.get("outputAudio")
    if isinstance(oa, dict) and oa.get("data"):
        return base64.b64decode(oa["data"])

    # Standard `outputs` / `steps` traversal
    for container_key in ("outputs", "steps"):
        items = interaction_resp.get(container_key) or []
        for item in reversed(items):
            if isinstance(item, dict):
                if item.get("type") == "audio" and item.get("data"):
                    return base64.b64decode(item["data"])
                for block in reversed(item.get("content") or []):
                    if isinstance(block, dict) and block.get("type") == "audio" and block.get("data"):
                        return base64.b64decode(block["data"])
    raise RuntimeError(f"No audio block found in Gemini Interactions response. Keys: {list(interaction_resp.keys())}")


def synthesize_gemini_audio(
    script_text: str,
    out_wav: str,
    voice_spec: str | None = None,
    style_override: str | None = None,
    model_override: str | None = None,
) -> tuple[str, dict]:
    """Synthesizes expressive Korean WAV audio via Gemini 3.8 Flash TTS Interactions API."""
    voice_id, model, default_style = resolve_voice(voice_spec)
    if model_override:
        model = model_override
    base_style = style_override or default_style

    turns = parse_styled_script(script_text, base_style)
    if not turns:
        raise ValueError("Script text is empty after stripping directives.")

    content_blocks = []
    for text, style in turns:
        block: dict = {"type": "text", "text": text}
        if style:
            block["annotations"] = [{"type": "speech_metadata", "style": style}]
        content_blocks.append(block)

    payload = {
        "model": model,
        "input": [{"type": "user_input", "content": content_blocks}],
        "response_format": {"type": "audio"},
        "generation_config": {
            "speech_config": [{"voice": voice_id}],
        },
    }
    resp = _api_json("POST", "/interactions", payload, timeout=180)
    wav_bytes = _extract_audio_bytes(resp)

    os.makedirs(os.path.dirname(os.path.abspath(out_wav)), exist_ok=True)
    with open(out_wav, "wb") as f:
        f.write(wav_bytes)

    meta = {
        "engine": "gemini-tts",
        "model": model,
        "voice_id": voice_id,
        "voice_alias": voice_spec or load_voice_registry().get("default", ""),
        "turns": len(turns),
    }
    return out_wav, meta


def _trim_and_fit_audio(wav_path: str, max_duration: float = 54.0) -> float:
    """Trims leading/trailing dead air and gently fits tempo only if exceeding max_duration."""
    dur = probe_duration(wav_path)
    tmp_trim = wav_path + ".trim.wav"
    # Gently trim leading silence (< -42dB) while keeping a tiny 40ms breath
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y",
            "-i", wav_path,
            "-af", "silenceremove=start_periods=1:start_duration=0.05:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_duration=0.08:start_threshold=-42dB,areverse",
            "-ar", "24000", "-ac", "1", "-c:a", "pcm_s16le",
            tmp_trim,
        ],
        check=True,
    )
    if os.path.exists(tmp_trim) and os.path.getsize(tmp_trim) > 2000:
        d_trim = probe_duration(tmp_trim)
        if d_trim > 2.0:
            os.replace(tmp_trim, wav_path)
            dur = d_trim
        else:
            os.remove(tmp_trim)

    # If still over max_duration, apply subtle pitch-preserving atempo
    if dur > max_duration:
        factor = min(1.22, (dur / (max_duration - 0.5)))
        tmp_fast = wav_path + ".fast.wav"
        print(f"[gemini-tts] duration {dur:.2f}s > {max_duration:.1f}s, applying subtle atempo={factor:.3f}x...", flush=True)
        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-y",
                "-i", wav_path,
                "-af", f"atempo={factor:.4f}",
                "-ar", "24000", "-ac", "1", "-c:a", "pcm_s16le",
                tmp_fast,
            ],
            check=True,
        )
        os.replace(tmp_fast, wav_path)
        dur = probe_duration(wav_path)
    return dur


def _align_whisper_to_script_tokens(whisper_words: list[dict], clean_script: str, total_dur: float) -> list[dict]:
    """Maps Whisper acoustic word timestamps onto exact Korean script tokens via character-level sequence matching.

    Preserves exact script spelling, numbers (66.2%, 3.6배, 1933년), and punctuation while keeping
    millisecond-accurate start/end times from the real speech waveform.
    """
    script_tokens = clean_script.split()
    if not script_tokens:
        return whisper_words
    if not whisper_words:
        # Proportional fallback
        tot_c = sum(max(2, len(t)) for t in script_tokens)
        cur = 0.05
        out = []
        for tok in script_tokens:
            span = (max(2, len(tok)) / max(1, tot_c)) * max(0.5, total_dur - 0.1)
            out.append({"word": tok, "start": round(cur, 3), "end": round(cur + span, 3)})
            cur += span
        return out

    # Build character timeline from Whisper words
    w_chars: list[str] = []
    w_times: list[tuple[float, float]] = []
    for ww in whisper_words:
        st, en = float(ww["start"]), float(ww["end"])
        cleaned = norm_ko(str(ww["word"]))
        if not cleaned:
            continue
        n = len(cleaned)
        for ci, ch in enumerate(cleaned):
            c_st = st + (en - st) * (ci / n)
            c_en = st + (en - st) * ((ci + 1) / n)
            w_chars.append(ch)
            w_times.append((c_st, c_en))

    if not w_chars:
        return whisper_words

    # Build character positions for script tokens
    s_chars: list[str] = []
    tok_spans: list[tuple[int, int]] = []
    for tok in script_tokens:
        c = norm_ko(tok)
        a = len(s_chars)
        s_chars.extend(list(c))
        b = len(s_chars)
        tok_spans.append((a, b))

    sm = difflib.SequenceMatcher(None, s_chars, w_chars, autojunk=False)
    # Map every script char index -> interpolated (start, end)
    char_start: list[float | None] = [None] * len(s_chars)
    char_end: list[float | None] = [None] * len(s_chars)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                char_start[i1 + k] = w_times[j1 + k][0]
                char_end[i1 + k] = w_times[j1 + k][1]
        elif tag == "replace" and i2 > i1 and j2 > j1:
            t_a = w_times[j1][0]
            t_b = w_times[j2 - 1][1]
            span_n = i2 - i1
            for k in range(span_n):
                char_start[i1 + k] = t_a + (t_b - t_a) * (k / span_n)
                char_end[i1 + k] = t_a + (t_b - t_a) * ((k + 1) / span_n)

    # Interpolate any unmatched script characters (e.g. digits "66.2" vs spoken "육십육점이")
    n_sc = len(s_chars)
    known = [(i, char_start[i], char_end[i]) for i in range(n_sc) if char_start[i] is not None]
    if not known:
        return whisper_words

    # Fill leading/trailing & internal gaps smoothly
    for i in range(n_sc):
        if char_start[i] is not None:
            continue
        prev_k = next((k for k in reversed(known) if k[0] < i), None)
        next_k = next((k for k in known if k[0] > i), None)
        if prev_k and next_k:
            t0 = prev_k[2]
            t1 = max(t0 + 0.02, next_k[1])
            gap = next_k[0] - prev_k[0]
            frac0 = (i - prev_k[0]) / gap
            frac1 = (i + 1 - prev_k[0]) / gap
            char_start[i] = t0 + (t1 - t0) * frac0
            char_end[i] = t0 + (t1 - t0) * frac1
        elif next_k:
            t1 = next_k[1]
            t0 = max(0.0, t1 - 0.07 * (next_k[0] - i))
            char_start[i] = t0
            char_end[i] = min(t1, t0 + 0.07)
        elif prev_k:
            t0 = prev_k[2]
            char_start[i] = min(total_dur, t0 + 0.05 * (i - prev_k[0]))
            char_end[i] = min(total_dur, char_start[i] + 0.07)

    # Assemble clean monotonic script-token word list
    aligned: list[dict] = []
    last_t = 0.0
    for tok, (a, b) in zip(script_tokens, tok_spans):
        if b > a:
            st = float(char_start[a] or last_t)
            en = float(char_end[b - 1] or (st + 0.15))
        else:
            st = last_t
            en = min(total_dur, st + 0.12)
        st = max(last_t, round(st, 3))
        en = max(st + 0.04, min(total_dur, round(en, 3)))
        aligned.append({"word": tok, "start": st, "end": en})
        last_t = en
    return aligned


def _decode_audio_16k_f32(audio_path: str):
    """Decodes any audio file to 16kHz mono float32 numpy array via ffmpeg (avoids PyAV version quirks)."""
    import numpy as np

    raw = subprocess.check_output(
        [
            "ffmpeg", "-v", "error", "-i", audio_path,
            "-f", "f32le", "-acodec", "pcm_f32le", "-ac", "1", "-ar", "16000", "pipe:1",
        ]
    )
    return np.frombuffer(raw, dtype=np.float32).copy()


def align_audio_to_script(
    audio_path: str,
    clean_script: str,
    lang: str = "ko",
    whisper_model: str = "small",
) -> list[dict]:
    """Extracts acoustic word timestamps with faster-whisper and aligns them cleanly to script.txt."""
    from faster_whisper import WhisperModel

    dur = probe_duration(audio_path)
    audio_f32 = _decode_audio_16k_f32(audio_path)
    model = WhisperModel(whisper_model, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(
        audio_f32,
        language=lang,
        word_timestamps=True,
        condition_on_previous_text=False,
        beam_size=5,
        vad_filter=False,
    )
    raw_words: list[dict] = []
    for seg in segments:
        for w in seg.words or []:
            tok = w.word.strip()
            if tok:
                raw_words.append({"word": tok, "start": round(float(w.start), 3), "end": round(float(w.end), 3)})

    return _align_whisper_to_script_tokens(raw_words, clean_script, dur)


def generate_gemini_korean_tts(
    script_text: str,
    vo_dir: str,
    voice: str | None = None,
    style: str | None = None,
    model: str | None = None,
    max_duration: float = 54.0,
    min_duration: float = 28.5,
    whisper_model: str = "small",
) -> tuple[str, list[dict], float, dict]:
    """End-to-end Gemini 3.8 Flash TTS generation + trimming + Whisper script-aligned word timings."""
    os.makedirs(vo_dir, exist_ok=True)
    out_wav = os.path.join(vo_dir, "voice.wav")
    out_json = os.path.join(vo_dir, "words.json")
    out_meta = os.path.join(vo_dir, "voice_meta.json")

    print(f"[gemini-tts] synthesizing expressive Korean voice ({voice or 'default'})...", flush=True)
    _, meta = synthesize_gemini_audio(
        script_text, out_wav, voice_spec=voice, style_override=style, model_override=model
    )
    dur = _trim_and_fit_audio(out_wav, max_duration=max_duration)
    meta["duration_sec"] = round(dur, 3)

    if dur < min_duration:
        print(
            f"[gemini-tts] NOTICE: voice is {dur:.2f}s (< {min_duration:.1f}s target). "
            "Add 1–2 punchy sentences if you want 38–52s story runtime.",
            flush=True,
        )

    clean_script = strip_script_directives(script_text)
    print(f"[gemini-tts] aligning {len(clean_script.split())} Korean words via faster-whisper ({whisper_model})...", flush=True)
    words = align_audio_to_script(out_wav, clean_script, lang="ko", whisper_model=whisper_model)

    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(words, f, ensure_ascii=False, indent=2)
    with open(out_meta, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    return out_wav, words, dur, meta
