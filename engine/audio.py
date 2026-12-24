"""Tactile procedural SFX synthesizer + royalty-free YouTube Audio Library documentary BGM mixer.

Implements Section 6 of docs/STYLE_GUIDE.md:
- Tactile SFX: pop, click, paper_flip, whoosh, swish, thump, vhs_ff, shimmer
- Restrained documentary BGM from assets/music/CATALOG.json
- Broadcast loudness mastering to -14 LUFS
"""
from __future__ import annotations

import json
import os
import subprocess
import wave

import numpy as np

from .geo import ROOT

SR = 48000
_RNG = np.random.default_rng(42)


def _norm(x: np.ndarray) -> np.ndarray:
    m = float(np.abs(x).max())
    return x / m if m > 1e-9 else x


def _svf_bandpass(x: np.ndarray, fc: np.ndarray, q: float = 0.9) -> np.ndarray:
    low = 0.0
    band = 0.0
    out = np.empty_like(x)
    f = 2.0 * np.sin(np.pi * np.clip(fc, 20.0, SR / 6.0) / SR)
    damp = 1.0 / q
    for i in range(len(x)):
        high = x[i] - low - damp * band
        band += f[i] * high
        low += f[i] * band
        out[i] = band
    return out


def whoosh(dur: float = 1.4, gain: float = 0.45, f0: float = 240.0, f1: float = 2100.0, peak: float = 0.52):
    n = max(1, int(dur * SR))
    t = np.linspace(0, 1, n)
    env = np.where(t < peak, (t / peak) ** 2.1, ((1 - t) / max(1e-4, 1 - peak)) ** 1.6)
    fc = f0 + (f1 - f0) * np.sin(np.pi * np.clip(t / (peak * 2.0), 0, 1)) ** 2
    L = _svf_bandpass(_RNG.standard_normal(n) * 0.5, fc)
    R = _svf_bandpass(_RNG.standard_normal(n) * 0.5, fc * 1.06)
    st = np.stack([L, R], axis=1) * env[:, None]
    return _norm(st) * gain


def swish(dur: float = 0.32, gain: float = 0.28):
    return whoosh(dur=dur, gain=gain, f0=1400.0, f1=5200.0, peak=0.36)


def pop(gain: float = 0.48, f0: float = 480.0, f1: float = 155.0, dur: float = 0.18):
    """Crisp tactile pop when a 2D cartoon sprite or infographic card appears."""
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 32.0)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-t * 18.0)
    tick = _RNG.standard_normal(n) * np.exp(-t * 480.0) * 0.22
    m = s + tick
    return _norm(np.stack([m, m], axis=1)) * gain


def click(gain: float = 0.42, dur: float = 0.08):
    """Crisp mechanical/pen checkbox click for [X] marks and pictogram steps."""
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    noise = _svf_bandpass(_RNG.standard_normal(n), np.full(n, 2600.0), q=1.8) * np.exp(-t * 95.0)
    body = np.sin(2 * np.pi * 920.0 * t) * np.exp(-t * 70.0) * 0.45
    m = noise + body
    return _norm(np.stack([m, m], axis=1)) * gain


def paper_flip(gain: float = 0.40, dur: float = 0.26):
    """Tactile paper rustle / ballot slide sound."""
    n = max(1, int(dur * SR))
    t = np.linspace(0, 1, n)
    env = np.sin(np.pi * t) ** 1.4 * (0.7 + 0.3 * np.sin(18.0 * t))
    fc = 1800.0 + 2600.0 * t
    L = _svf_bandpass(_RNG.standard_normal(n), fc, q=1.1) * env
    R = _svf_bandpass(_RNG.standard_normal(n), fc * 1.08, q=1.1) * env
    return _norm(np.stack([L, R], axis=1)) * gain


def thump(gain: float = 0.56, dur: float = 0.45):
    """Soft documentary bass thump for stamps, polygon landings, and verdicts."""
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    f = 48.0 + 78.0 * np.exp(-t * 22.0)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5)
    snap = _svf_bandpass(_RNG.standard_normal(n), np.full(n, 750.0)) * np.exp(-t * 42.0) * 0.28
    m = s + snap
    return _norm(np.stack([m, m], axis=1)) * gain


def vhs_ff(dur: float = 0.65, gain: float = 0.42):
    """Analog VHS tape fast-forward / rewind whir + soft static flutter."""
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    env = np.sin(np.pi * np.linspace(0, 1, n)) ** 0.65
    whir = np.sin(2 * np.pi * (420.0 + 680.0 * (t / max(0.01, dur))) * t) * 0.28
    hiss = _svf_bandpass(_RNG.standard_normal(n), np.full(n, 3400.0), q=0.8) * 0.72
    flutter = 0.75 + 0.25 * np.sin(2 * np.pi * 24.0 * t)
    m = (whir + hiss) * env * flutter
    return _norm(np.stack([m, m * 0.96], axis=1)) * gain


def shimmer(gain: float = 0.20, dur: float = 0.8):
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    s = sum(
        np.sin(2 * np.pi * f * t + k) * a
        for k, (f, a) in enumerate([(1046.5, 1.0), (1568.0, 0.55), (2093.0, 0.30)])
    )
    s *= np.exp(-t * 5.2) * (1 - np.exp(-t * 260.0))
    return _norm(np.stack([s, s * 0.92], axis=1)) * gain


SFX_GEN = dict(
    whoosh=whoosh,
    swish=swish,
    pop=pop,
    click=click,
    paper_flip=paper_flip,
    thump=thump,
    vhs_ff=vhs_ff,
    shimmer=shimmer,
)


def build_sfx_track(events: list[tuple], duration: float) -> np.ndarray:
    out = np.zeros((int((duration + 2.0) * SR), 2), dtype=np.float64)
    for ev in events:
        t = float(ev[0])
        kind = str(ev[1])
        kw = ev[2] if len(ev) > 2 else {}
        if kind not in SFX_GEN:
            continue
        clip = SFX_GEN[kind](**kw)
        i = int(t * SR)
        if i < 0:
            clip = clip[-i:]
            i = 0
        j = min(len(out), i + len(clip))
        if j > i:
            out[i:j] += clip[: j - i]
    return out[: int(duration * SR)]


def write_wav(path: str, samples: np.ndarray) -> None:
    arr = np.clip(samples, -1.0, 1.0)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((arr * 32767).astype("<i2").tobytes())


def resolve_music_track(music_spec) -> tuple[str | None, float]:
    """Resolves a mood ID ('contemplative' | 'documentary' | 'mystery' | 'tension') or file path."""
    if not music_spec:
        return None, -18.0
    if isinstance(music_spec, (tuple, list)):
        key, gain_db = str(music_spec[0]), float(music_spec[1])
    else:
        key, gain_db = str(music_spec), -18.0

    if os.path.exists(key):
        return key, gain_db

    cat_path = os.path.join(ROOT, "assets", "music", "CATALOG.json")
    if os.path.exists(cat_path):
        with open(cat_path, encoding="utf-8") as f:
            cat = json.load(f)
        for tr in cat.get("tracks", []):
            if tr["id"] == key or key in tr.get("mood", []):
                fp = os.path.join(ROOT, "assets", "music", tr["file"])
                if os.path.exists(fp):
                    return fp, gain_db if isinstance(music_spec, (tuple, list)) else float(tr.get("default_gain_db", -18.0))
    return None, gain_db


def mix_project(pdir: str, scene, video_path: str, out_path: str, sfx_db: float = -7.0, with_vo: bool = True) -> str:
    """Muxes video + voiceover + tactile SFX + documentary BGM mastered to -14 LUFS."""
    dur = float(scene.DURATION)
    sfx_wav = os.path.join(pdir, "sfx.wav")
    write_wav(sfx_wav, build_sfx_track(getattr(scene, "SFX", []), dur) * 0.9)

    inputs = ["-i", video_path, "-i", sfx_wav]
    filt = [f"[1:a]volume={sfx_db}dB[s]"]
    labels = ["[s]"]
    idx = 2

    vo_list = getattr(scene, "VO", []) if with_vo else []
    for k, (rel_f, t0) in enumerate(vo_list):
        abs_f = rel_f if os.path.isabs(rel_f) else os.path.join(pdir, rel_f)
        if not os.path.exists(abs_f):
            continue
        inputs += ["-i", abs_f]
        ms = max(0, int(round(float(t0) * 1000)))
        filt.append(f"[{idx}:a]aresample={SR},aformat=channel_layouts=stereo,adelay={ms}|{ms},volume=1.08[v{k}]")
        labels.append(f"[v{k}]")
        idx += 1

    bgm_path, bgm_db = resolve_music_track(getattr(scene, "MUSIC", None))
    if bgm_path:
        inputs += ["-stream_loop", "-1", "-i", bgm_path]
        fade_out_st = max(0.0, dur - 1.6)
        filt.append(
            f"[{idx}:a]aresample={SR},aformat=channel_layouts=stereo,atrim=0:{dur:.3f},"
            f"afade=t=in:st=0:d=0.6,afade=t=out:st={fade_out_st:.3f}:d=1.6,volume={bgm_db}dB[m]"
        )
        labels.append("[m]")
        idx += 1

    filt.append(
        "".join(labels)
        + f"amix=inputs={len(labels)}:normalize=0:duration=longest,"
        + f"atrim=0:{dur:.3f},loudnorm=I=-14:TP=-1.0:LRA=11[a]"
    )

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    cmd = [
        "ffmpeg", "-v", "error", "-y",
        *inputs,
        "-filter_complex", ";".join(filt),
        "-map", "0:v", "-map", "[a]",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
        "-movflags", "+faststart",
        "-shortest",
        out_path,
    ]
    subprocess.run(cmd, check=True)
    print(f"[mix] -> {out_path}", flush=True)
    return out_path
