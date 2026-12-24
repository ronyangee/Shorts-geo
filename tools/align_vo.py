#!/usr/bin/env python3
"""Aligns a custom human or Gemini TTS voiceover MP3/WAV into vo/words.json using faster-whisper."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

import numpy as np


def _decode_16k_f32(audio_path: str) -> np.ndarray:
    raw = subprocess.check_output(
        [
            "ffmpeg", "-v", "error", "-i", audio_path,
            "-f", "f32le", "-acodec", "pcm_f32le", "-ac", "1", "-ar", "16000", "pipe:1",
        ]
    )
    return np.frombuffer(raw, dtype=np.float32).copy()


def main() -> None:
    p = argparse.ArgumentParser(description="Extract word timestamps from a real voiceover audio file")
    p.add_argument("audio", help="Path to voiceover audio (mp3/wav/m4a)")
    p.add_argument("--out", required=True, help="Output words.json path")
    p.add_argument("--lang", default="ko", help="Language code (default: ko)")
    p.add_argument("--model", default="small", help="faster-whisper model size (tiny/base/small/medium)")
    args = p.parse_args()

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("faster-whisper is not installed. Run: pip install -r requirements-optional.txt")

    audio_f32 = _decode_16k_f32(args.audio)
    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(audio_f32, language=args.lang, word_timestamps=True)
    words = []
    for seg in segments:
        for w in seg.words or []:
            tok = w.word.strip()
            if tok:
                words.append(dict(word=tok, start=round(float(w.start), 3), end=round(float(w.end), 3)))

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(words, f, ensure_ascii=False, indent=2)
    print(f"[align] {len(words)} words -> {args.out}")


if __name__ == "__main__":
    main()
