"""Tactile procedural SFX synthesizer + royalty-free YouTube Audio Library documentary BGM & meme audio mixer.

Policy note (YouTube Shorts Master Guide Part 3):
- Only royalty-free YouTube Audio Library BGM is used so tracks are 100% safe from Content ID claims.
- Supports mixing audio from external meme video clips declared in `scene.MEMES`.
- Masters final mix to broadcast -14 LUFS.
"""
from __future__ import annotations

import json
import os
import subprocess
import wave

import numpy as np

from .geo import ROOT
from .memes import probe_has_audio, resolve_meme_path

SR = 48000
_RNG = np.random.default_rng(42)


def _norm(x: np.ndarray) -> np.ndarray:
    m = float(np.abs(x).max())
    return x / m if m > 1e-9 else x


def _biquad_bp_coeffs(fc_hz: float, q: float) -> tuple[np.ndarray, np.ndarray]:
    """Constant-peak-gain 2nd-order digital bandpass biquad coefficients at SR."""
    fc_c = float(np.clip(fc_hz, 20.0, SR * 0.42))
    q_c = max(0.25, float(q))
    w0 = 2.0 * np.pi * fc_c / SR
    alpha = np.sin(w0) / (2.0 * q_c)
    cos_w0 = np.cos(w0)
    a0 = 1.0 + alpha
    b = np.array([alpha / a0, 0.0, -alpha / a0], dtype=np.float64)
    a = np.array([1.0, (-2.0 * cos_w0) / a0, (1.0 - alpha) / a0], dtype=np.float64)
    return b, a


def _svf_bandpass(x: np.ndarray, fc: np.ndarray, q: float = 0.9) -> np.ndarray:
    """Fast vectorized bandpass filter (scipy.signal.lfilter constant or 128-sample stateful sweep)."""
    x = np.asarray(x, dtype=np.float64)
    n = len(x)
    if n == 0:
        return x.copy()
    fc_arr = np.asarray(fc, dtype=np.float64)
    try:
        from scipy.signal import lfilter

        if fc_arr.ndim == 0 or float(np.ptp(fc_arr)) < 1e-3:
            fc_val = float(fc_arr) if fc_arr.ndim == 0 else float(fc_arr[0])
            b, a = _biquad_bp_coeffs(fc_val, q)
            return lfilter(b, a, x)

        # Smooth stateful block-wise biquad sweep (128 samples ≈ 2.6ms @ 48kHz, ~35x faster than Python loop)
        out = np.empty_like(x)
        zi = np.zeros(2, dtype=np.float64)
        blk = 128
        for i in range(0, n, blk):
            j = min(n, i + blk)
            mid_fc = float(fc_arr[(i + j - 1) // 2])
            b, a = _biquad_bp_coeffs(mid_fc, q)
            out[i:j], zi = lfilter(b, a, x[i:j], zi=zi)
        return out
    except ImportError:
        low = 0.0
        band = 0.0
        out = np.empty_like(x)
        f = 2.0 * np.sin(np.pi * np.clip(fc_arr, 20.0, SR / 6.0) / SR)
        damp = 1.0 / max(0.25, float(q))
        for i in range(n):
            high = x[i] - low - damp * band
            band += f[i] * high
            low += f[i] * band
            out[i] = band
        return out



def whoosh(dur: float = 1.1, gain: float = 0.45, f0: float = 240.0, f1: float = 2200.0, peak: float = 0.50):
    n = max(1, int(dur * SR))
    t = np.linspace(0, 1, n)
    env = np.where(t < peak, (t / peak) ** 2.1, ((1 - t) / max(1e-4, 1 - peak)) ** 1.6)
    fc = f0 + (f1 - f0) * np.sin(np.pi * np.clip(t / (peak * 2.0), 0, 1)) ** 2
    L = _svf_bandpass(_RNG.standard_normal(n) * 0.5, fc)
    R = _svf_bandpass(_RNG.standard_normal(n) * 0.5, fc * 1.06)
    st = np.stack([L, R], axis=1) * env[:, None]
    return _norm(st) * gain


def swish(dur: float = 0.28, gain: float = 0.30):
    return whoosh(dur=dur, gain=gain, f0=1400.0, f1=5400.0, peak=0.35)


def pop(gain: float = 0.50, f0: float = 520.0, f1: float = 165.0, dur: float = 0.16):
    """Crisp tactile pop when a 2D cartoon sprite, badge, or card appears."""
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 34.0)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-t * 18.0)
    tick = _RNG.standard_normal(n) * np.exp(-t * 480.0) * 0.24
    m = s + tick
    return _norm(np.stack([m, m], axis=1)) * gain


def click(gain: float = 0.44, dur: float = 0.08):
    """Crisp mechanical/pen checkbox click for [X] marks and counter steps."""
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    noise = _svf_bandpass(_RNG.standard_normal(n), np.full(n, 2600.0), q=1.8) * np.exp(-t * 95.0)
    body = np.sin(2 * np.pi * 920.0 * t) * np.exp(-t * 70.0) * 0.45
    m = noise + body
    return _norm(np.stack([m, m], axis=1)) * gain


def paper_flip(gain: float = 0.42, dur: float = 0.26):
    """Tactile paper rustle / ballot slide sound."""
    n = max(1, int(dur * SR))
    t = np.linspace(0, 1, n)
    env = np.sin(np.pi * t) ** 1.4 * (0.7 + 0.3 * np.sin(18.0 * t))
    fc = 1800.0 + 2600.0 * t
    L = _svf_bandpass(_RNG.standard_normal(n), fc, q=1.1) * env
    R = _svf_bandpass(_RNG.standard_normal(n), fc * 1.08, q=1.1) * env
    return _norm(np.stack([L, R], axis=1)) * gain


def thump(gain: float = 0.60, dur: float = 0.45):
    """Punchy documentary bass thump for stamps, polygon slams, and verdicts."""
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    f = 46.0 + 82.0 * np.exp(-t * 22.0)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.2)
    snap = _svf_bandpass(_RNG.standard_normal(n), np.full(n, 780.0)) * np.exp(-t * 42.0) * 0.30
    m = s + snap
    return _norm(np.stack([m, m], axis=1)) * gain


def boom(gain: float = 0.66, dur: float = 0.72):
    """Deep cinematic sub-impact hit for opening 0s hooks and major plot twists."""
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    f = 36.0 + 95.0 * np.exp(-t * 16.0)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.2)
    crack = _svf_bandpass(_RNG.standard_normal(n), np.full(n, 1100.0), q=0.7) * np.exp(-t * 36.0) * 0.40
    m = sub + crack
    return _norm(np.stack([m, m], axis=1)) * gain


def gavel(gain: float = 0.62, dur: float = 0.36):
    """Sharp woody courtroom/parliament gavel crack + low body resonance."""
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    wood = (
        np.sin(2 * np.pi * 640.0 * t) * 0.6
        + np.sin(2 * np.pi * 1290.0 * t) * 0.35
    ) * np.exp(-t * 38.0)
    low = np.sin(2 * np.pi * 115.0 * t) * np.exp(-t * 16.0) * 0.55
    hit = _svf_bandpass(_RNG.standard_normal(n), np.full(n, 1850.0), q=1.4) * np.exp(-t * 65.0) * 0.50
    m = wood + low + hit
    return _norm(np.stack([m, m], axis=1)) * gain


def record_scratch(gain: float = 0.46, dur: float = 0.34):
    """Comedic vinyl record scratch / tape-stop cue right before a meme cutaway or twist."""
    n = max(1, int(dur * SR))
    t = np.linspace(0, 1, n)
    # Rapid downward-then-upward pitch zip
    freq = 1650.0 * (1.0 - 0.78 * t) + 520.0 * np.sin(2 * np.pi * 4.5 * t)
    ph = 2 * np.pi * np.cumsum(np.clip(freq, 140.0, 2600.0)) / SR
    tone = np.tanh(np.sin(ph) * 2.4) * 0.55
    grit = _svf_bandpass(_RNG.standard_normal(n), np.clip(freq * 1.4, 300.0, 4800.0), q=1.6) * 0.65
    env = np.sin(np.pi * t) ** 0.45
    m = (tone + grit) * env
    return _norm(np.stack([m, m * 0.94], axis=1)) * gain


def riser(dur: float = 0.75, gain: float = 0.36):
    """Short upward tension swell leading into micro-hooks or reveals."""
    n = max(1, int(dur * SR))
    t = np.linspace(0, 1, n)
    fc = 260.0 + 3600.0 * (t ** 2.1)
    L = _svf_bandpass(_RNG.standard_normal(n), fc, q=1.3)
    R = _svf_bandpass(_RNG.standard_normal(n), fc * 1.04, q=1.3)
    env = (t ** 1.8) * np.where(t > 0.92, (1.0 - t) / 0.08, 1.0)
    return _norm(np.stack([L, R], axis=1) * env[:, None]) * gain


def ding(gain: float = 0.38, dur: float = 0.42):
    """Bright editorial bell ping for counters, badges, and CTA prompts."""
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    s = (
        np.sin(2 * np.pi * 1318.5 * t) * 0.85
        + np.sin(2 * np.pi * 2637.0 * t) * 0.35
    ) * np.exp(-t * 9.0) * (1.0 - np.exp(-t * 400.0))
    return _norm(np.stack([s, s], axis=1)) * gain


def vhs_ff(dur: float = 0.65, gain: float = 0.44):
    """Analog VHS tape fast-forward / rewind whir + static flutter."""
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    env = np.sin(np.pi * np.linspace(0, 1, n)) ** 0.65
    whir = np.sin(2 * np.pi * (420.0 + 680.0 * (t / max(0.01, dur))) * t) * 0.28
    hiss = _svf_bandpass(_RNG.standard_normal(n), np.full(n, 3400.0), q=0.8) * 0.72
    flutter = 0.75 + 0.25 * np.sin(2 * np.pi * 24.0 * t)
    m = (whir + hiss) * env * flutter
    return _norm(np.stack([m, m * 0.96], axis=1)) * gain


def shimmer(gain: float = 0.22, dur: float = 0.8):
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    s = sum(
        np.sin(2 * np.pi * f * t + k) * a
        for k, (f, a) in enumerate([(1046.5, 1.0), (1568.0, 0.55), (2093.0, 0.30)])
    )
    s *= np.exp(-t * 5.2) * (1 - np.exp(-t * 260.0))
    return _norm(np.stack([s, s * 0.92], axis=1)) * gain


MEME_SFX_DIR = os.path.join(ROOT, "assets", "sfx", "memes")


def _load_wav_sfx(name: str, gain: float = 0.85) -> np.ndarray | None:
    """Loads a pre-generated meme vocal/foley WAV from `assets/sfx/memes/<name>.wav` (or direct path)."""
    path = name if os.path.isabs(name) and os.path.exists(name) else os.path.join(MEME_SFX_DIR, f"{name}.wav")
    if not os.path.exists(path):
        return None
    try:
        with wave.open(path, "rb") as w:
            ch = w.getnchannels()
            sw = w.getsampwidth()
            fr = w.getframerate()
            raw = w.readframes(w.getnframes())
        if sw == 2 and fr == SR:
            data = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
            if ch == 1:
                st = np.stack([data, data], axis=1)
            else:
                st = data.reshape(-1, ch)[:, :2]
            return _norm(st) * gain
    except Exception:
        pass
    # Fallback resample via ffmpeg to 48kHz stereo f32le
    try:
        raw = subprocess.check_output(
            ["ffmpeg", "-v", "error", "-i", path, "-ar", str(SR), "-ac", "2", "-f", "f32le", "pipe:1"]
        )
        st = np.frombuffer(raw, dtype="<f4").astype(np.float64).reshape(-1, 2)
        return _norm(st) * gain
    except Exception:
        return None


def vine_boom(gain: float = 0.84, dur: float = 0.95):
    """Iconic heavy distorted sub-bass Vine Boom meme impact."""
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    f = 26.0 + 58.0 * np.exp(-t * 14.0)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR)
    body = np.tanh(sub * 2.6) * np.exp(-t * 3.1)
    punch = _svf_bandpass(_RNG.standard_normal(n), np.full(n, 420.0), q=0.8) * np.exp(-t * 55.0) * 0.55
    m = body + punch
    return _norm(np.stack([m, m], axis=1)) * gain


def clap(gain: float = 0.65, dur: float = 0.22):
    """Crisp single hand-clap transient."""
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    env = (
        np.exp(-t * 85.0)
        + 0.75 * np.exp(-np.maximum(0.0, t - 0.011) * 90.0) * (t >= 0.011)
        + 0.60 * np.exp(-np.maximum(0.0, t - 0.022) * 38.0) * (t >= 0.022)
    )
    L = _svf_bandpass(_RNG.standard_normal(n), np.full(n, 1450.0), q=1.1) * env
    R = _svf_bandpass(_RNG.standard_normal(n), np.full(n, 1580.0), q=1.1) * env
    return _norm(np.stack([L, R], axis=1)) * gain


def applause(gain: float = 0.74, dur: float = 1.45):
    """Layered multi-person studio applause burst for sarcastic or triumphant meme moments."""
    n = max(1, int(dur * SR))
    out = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(77)
    n_claps = max(24, int(dur * 34))
    for _ in range(n_claps):
        pos = int(rng.uniform(0.0, max(0.05, dur - 0.18)) * SR)
        cd = rng.uniform(0.07, 0.14)
        cn = min(n - pos, int(cd * SR))
        if cn <= 8:
            continue
        t = np.arange(cn) / SR
        fc = rng.uniform(950.0, 2400.0)
        env = np.exp(-t * rng.uniform(42.0, 85.0))
        sig = _svf_bandpass(rng.standard_normal(cn), np.full(cn, fc), q=rng.uniform(0.9, 1.8)) * env
        pan = rng.uniform(0.2, 0.8)
        amp = rng.uniform(0.35, 1.0)
        out[pos : pos + cn, 0] += sig * (1.0 - pan) * amp
        out[pos : pos + cn, 1] += sig * pan * amp
    t_all = np.linspace(0, 1, n)
    master_env = np.clip(t_all / 0.08, 0.0, 1.0) * np.clip((1.0 - t_all) / 0.25, 0.0, 1.0)
    return _norm(out * master_env[:, None]) * gain


def airhorn(gain: float = 0.68, dur: float = 0.92):
    """Classic MLG triple-detuned sawtooth airhorn meme sting (BA-BA-BAAAA!)."""
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    # Three staccato blasts
    env = (
        ((t < 0.13) * np.exp(-t * 4.0))
        + ((t >= 0.16) & (t < 0.29)) * np.exp(-np.maximum(0.0, t - 0.16) * 4.0)
        + (t >= 0.32) * np.exp(-np.maximum(0.0, t - 0.32) * 2.2)
    )
    raw = np.zeros(n, dtype=np.float64)
    for f0 in (415.0, 419.5, 832.0, 1248.0):
        ph = (f0 * t) % 1.0
        raw += (2.0 * ph - 1.0) * (0.45 if f0 < 500 else 0.22)
    brass = _svf_bandpass(np.tanh(raw * 1.8), np.full(n, 1180.0), q=1.1) + raw * 0.25
    m = brass * env
    return _norm(np.stack([m, m * 0.95], axis=1)) * gain


def boing(gain: float = 0.64, dur: float = 0.52):
    """Comedic cartoon spring boing wobble."""
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    f = 220.0 + 260.0 * (1.0 - np.exp(-t * 9.0)) + 75.0 * np.sin(2 * np.pi * 16.0 * t) * np.exp(-t * 3.5)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = (np.sin(ph) + 0.35 * np.sin(2 * ph)) * np.exp(-t * 4.5)
    return _norm(np.stack([s, s], axis=1)) * gain


def sad_trombone(gain: float = 0.60, dur: float = 1.50):
    """Comedic descending wah-wah-wah-waaaah brass slide."""
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    notes = [(0.00, 0.28, 311.1, 304.0), (0.31, 0.59, 293.7, 286.0), (0.62, 0.90, 277.2, 270.0), (0.93, 1.48, 261.6, 232.0)]
    out = np.zeros(n, dtype=np.float64)
    for t0, t1, f0, f1 in notes:
        mask = (t >= t0) & (t < t1)
        if not np.any(mask):
            continue
        lt = (t[mask] - t0) / max(0.01, t1 - t0)
        freq = f0 + (f1 - f0) * (lt ** 1.4) + (4.5 * np.sin(2 * np.pi * 6.5 * lt) if t1 > 1.2 else 0.0)
        ph = 2 * np.pi * np.cumsum(freq) / SR
        brass = np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.30 * np.sin(3 * ph)
        env = np.sin(np.pi * np.clip(lt, 0.0, 1.0)) ** 0.55
        out[mask] += np.tanh(brass * 1.3) * env
    return _norm(np.stack([out, out * 0.95], axis=1)) * gain


def dramatic_chord(gain: float = 0.72, dur: float = 1.15):
    """Dramatic 'DUN-DUN-DUUUN' shock stab for wild statistical twists."""
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    freqs = (110.0, 164.8, 220.0, 233.1, 329.6)  # Tense A + Bb minor-second crunch
    sig = sum(np.tanh(np.sin(2 * np.pi * f * t) * 1.9) * (0.45 if f < 200 else 0.25) for f in freqs)
    env = (1.0 - np.exp(-t * 95.0)) * np.exp(-t * 2.3)
    m = sig * env
    return _norm(np.stack([m, m * 0.96], axis=1)) * gain


def nuclear_alarm(gain: float = 0.58, dur: float = 1.35):
    """Urgent military / nuclear bunker Klaxon siren pulse."""
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    cycle = (t * 2.1) % 1.0
    freq = 360.0 + 290.0 * np.sin(np.pi * cycle) ** 1.4
    ph = 2 * np.pi * np.cumsum(freq) / SR
    saw = np.tanh((np.sin(ph) + 0.50 * np.sin(2 * ph) + 0.35 * np.sin(3 * ph)) * 1.8)
    env = np.clip(t / 0.08, 0.0, 1.0) * np.clip((dur - t) / 0.18, 0.0, 1.0)
    m = _svf_bandpass(saw, np.full(n, 920.0), q=1.0) * env + saw * 0.22 * env
    return _norm(np.stack([m, m * 0.94], axis=1)) * gain


def _vocal_meme_sting(name: str, fallback_fn, gain: float = 0.88):
    loaded = _load_wav_sfx(name, gain=gain)
    if loaded is not None:
        return loaded
    return fallback_fn(gain=gain * 0.8)


def what_meme(gain: float = 0.90):
    """Korean shocked meme vocal exclamation ('왓?!') backed by assets/sfx/memes/what.wav."""
    return _vocal_meme_sting("what", record_scratch, gain=gain)


def bwek_meme(gain: float = 0.90):
    """Comedic absurd double-take Korean vocal exclamation ('붹?!') backed by assets/sfx/memes/bwek.wav."""
    return _vocal_meme_sting("bwek", boing, gain=gain)


def heol_meme(gain: float = 0.90):
    """Korean disbelief meme exclamation ('헐?!') backed by assets/sfx/memes/heol.wav."""
    return _vocal_meme_sting("heol", boing, gain=gain)


def mworago_meme(gain: float = 0.90):
    """Korean incredulous shout ('뭐라고?!') backed by assets/sfx/memes/mworago.wav."""
    return _vocal_meme_sting("mworago", record_scratch, gain=gain)


MEME_SFX_CATALOG: dict[str, str] = {
    "what": "보컬 밈 효과음 — '왓?!' (충격·반전 등장)",
    "bwek": "보컬 밈 효과음 — '붹?!' (황당·어이없음 리액션)",
    "heol": "보컬 밈 효과음 — '헐?!' (깜짝 놀람·불신)",
    "mworago": "보컬 밈 효과음 — '뭐라고?!' (숫자 격차 충격)",
    "applause": "박수 소리 — 다중 박수 갈채/비꼬는 박수",
    "clap": "단발 짝! 박수 소리",
    "vine_boom": "Vine Boom — 묵직한 저음 밈 충격음",
    "airhorn": "MLG 에어혼 — 과장된 환호/충격",
    "boing": "만화 스프링 뵤잉~ 소리",
    "sad_trombone": "와-와-와-와아~ 망함/실망 브라스",
    "dramatic_chord": "두둥! 긴장/충격 화음",
    "record_scratch": "레코드 스크래치 — 컷어웨이 브레이크",
    "nuclear_alarm": "핵/군사 비상 경보 사이렌",
}


def sleigh_bells(dur: float = 0.72, gain: float = 0.56):
    """Festive stereo Christmas sleigh-bell jingle shake for holiday hooks and transitions."""
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    L = np.zeros(n)
    R = np.zeros(n)
    # 3 rapid jingle shakes across dur
    for shake_t, w in ((0.0, 1.0), (0.14, 0.85), (0.28, 0.92)):
        dt = np.maximum(0.0, t - shake_t)
        mask = (t >= shake_t).astype(np.float64)
        for f0 in (4420.0, 5280.0, 6390.0, 7540.0, 8790.0, 9940.0):
            ph = float(_RNG.uniform(0, 2 * np.pi))
            env = mask * np.exp(-dt * 12.5) * np.clip(dt / 0.005, 0.0, 1.0)
            L += np.sin(2 * np.pi * f0 * dt + ph) * env * w
            R += np.sin(2 * np.pi * (f0 * 1.012) * dt + ph + 0.6) * env * w
    sparkle = _svf_bandpass(_RNG.standard_normal(n), np.full(n, 7200.0), q=1.5) * np.exp(-t * 6.5) * 0.25
    st = np.stack([L * 0.16 + sparkle, R * 0.16 + sparkle], axis=1)
    return _norm(st) * gain


def earth_rip(dur: float = 1.45, gain: float = 0.82):
    """Realistic cinematic tectonic earth-crumble / landmass tear-off Foley SFX.
    Combines: (1) sharp bedrock fracture snaps, (2) deep 30-75Hz earthquake rumble,
    (3) cascading stereo gravel/rockfall debris, and (4) massive rising air-displacement swell.
    """
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    rng = np.random.default_rng(911)

    # 1) Deep tectonic earthquake sub-rumble (stereo low-passed noise + sweeping seismic fundamental)
    wn_l = rng.standard_normal(n)
    wn_r = rng.standard_normal(n)
    rumble_fc = 42.0 + 48.0 * np.sin(np.pi * np.clip(t / max(0.05, dur), 0.0, 1.0))
    rumble_l = _svf_bandpass(wn_l, rumble_fc, q=0.75) * 1.35
    rumble_r = _svf_bandpass(wn_r, rumble_fc * 1.06, q=0.75) * 1.35
    sub_f = 34.0 + 30.0 * np.exp(-t * 2.4) + 8.0 * np.sin(2 * np.pi * 6.5 * t)
    sub_tone = np.tanh(np.sin(2 * np.pi * np.cumsum(sub_f) / SR) * 2.1) * 0.55
    r_env = np.clip(t / 0.14, 0.0, 1.0) * np.exp(-np.maximum(0.0, t - 0.55) * 2.3)

    L = (rumble_l + sub_tone) * r_env
    R = (rumble_r + sub_tone) * r_env

    # 2) Sharp seismic bedrock fracture cracks (t = 0.02..0.52s)
    for k in range(11):
        ct = 0.02 + (k / 11.0) * 0.48 + rng.uniform(-0.015, 0.015)
        pos = max(0, int(ct * SR))
        cn = min(n - pos, int(rng.uniform(0.035, 0.095) * SR))
        if cn <= 16:
            continue
        tc = np.arange(cn) / SR
        fc_crack = rng.uniform(720.0, 3200.0)
        crack = _svf_bandpass(rng.standard_normal(cn), np.full(cn, fc_crack), q=0.85) * np.exp(-tc * rng.uniform(45.0, 95.0))
        # Add dry low-mid stone snap body
        snap = _svf_bandpass(rng.standard_normal(cn), np.full(cn, rng.uniform(180.0, 420.0)), q=1.1) * np.exp(-tc * 34.0) * 0.85
        pan = rng.uniform(0.22, 0.78)
        amp = rng.uniform(0.45, 0.95) * (0.7 + 0.5 * (k / 11.0))
        L[pos : pos + cn] += (crack + snap) * (1.0 - pan) * amp
        R[pos : pos + cn] += (crack + snap) * pan * amp

    # 3) Cascading gravel & tumbling rockfall debris (t = 0.18..1.35s)
    n_rocks = max(28, int(dur * 32))
    for _ in range(n_rocks):
        rt = rng.uniform(0.16, max(0.22, dur - 0.14))
        pos = int(rt * SR)
        rn = min(n - pos, int(rng.uniform(0.025, 0.085) * SR))
        if rn <= 12:
            continue
        tr = np.arange(rn) / SR
        fc_r = rng.uniform(420.0, 2400.0)
        rock = _svf_bandpass(rng.standard_normal(rn), np.full(rn, fc_r), q=1.4) * np.exp(-tr * rng.uniform(35.0, 80.0))
        pan = rng.uniform(0.12, 0.88)
        amp = rng.uniform(0.18, 0.55) * np.exp(-max(0.0, rt - 0.45) * 1.4)
        L[pos : pos + rn] += rock * (1.0 - pan) * amp
        R[pos : pos + rn] += rock * pan * amp

    # 4) Heavy rising air-displacement swell as the landmass lifts free
    lift_fc = 140.0 + 480.0 * (np.clip(t / max(0.1, dur), 0.0, 1.0) ** 1.4)
    lift_env = np.clip((t - 0.12) / 0.45, 0.0, 1.0) * np.exp(-np.maximum(0.0, t - 0.70) * 3.0)
    L += _svf_bandpass(rng.standard_normal(n), lift_fc, q=0.9) * lift_env * 0.42
    R += _svf_bandpass(rng.standard_normal(n), lift_fc * 1.05, q=0.9) * lift_env * 0.42

    return _norm(np.stack([L, R], axis=1)) * gain


def earth_slam(dur: float = 0.85, gain: float = 0.82):
    """Heavy continental rock-slab slam + sub-bass seismic shockwave + brief gravel settle."""
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    rng = np.random.default_rng(922)

    # Massive seismic sub-drop (115Hz -> 24Hz)
    f = 24.0 + 92.0 * np.exp(-t * 19.0)
    sub = np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * 2.5) * np.exp(-t * 3.8)
    # Stone-on-stone initial impact crunch
    crunch_l = _svf_bandpass(rng.standard_normal(n), np.full(n, 380.0), q=0.75) * np.exp(-t * 28.0) * 0.78
    crunch_r = _svf_bandpass(rng.standard_normal(n), np.full(n, 430.0), q=0.75) * np.exp(-t * 28.0) * 0.78
    dust = _svf_bandpass(rng.standard_normal(n), np.full(n, 1650.0), q=0.9) * np.exp(-t * 14.0) * 0.28
    L = sub + crunch_l + dust
    R = sub + crunch_r + dust * 0.94

    # 12 tiny settling gravel clicks (t = 0.06..0.55s)
    for _ in range(12):
        rt = rng.uniform(0.05, min(0.55, dur - 0.08))
        pos = int(rt * SR)
        rn = min(n - pos, int(0.04 * SR))
        if rn <= 10:
            continue
        tr = np.arange(rn) / SR
        gr = _svf_bandpass(rng.standard_normal(rn), np.full(rn, rng.uniform(600.0, 2200.0)), q=1.5) * np.exp(-tr * 65.0)
        pan = rng.uniform(0.2, 0.8)
        amp = rng.uniform(0.12, 0.34) * np.exp(-rt * 3.0)
        L[pos : pos + rn] += gr * (1.0 - pan) * amp
        R[pos : pos + rn] += gr * pan * amp

    return _norm(np.stack([L, R], axis=1)) * gain


SFX_GEN = dict(
    whoosh=whoosh,
    swish=swish,
    pop=pop,
    click=click,
    paper_flip=paper_flip,
    thump=thump,
    boom=boom,
    gavel=gavel,
    record_scratch=record_scratch,
    riser=riser,
    ding=ding,
    vhs_ff=vhs_ff,
    shimmer=shimmer,
    sleigh_bells=sleigh_bells,
    earth_rip=earth_rip,
    earth_slam=earth_slam,
    # Viral Meme & Geopolitical SFX
    vine_boom=vine_boom,
    applause=applause,
    clap=clap,
    airhorn=airhorn,
    boing=boing,
    sad_trombone=sad_trombone,
    dramatic_chord=dramatic_chord,
    nuclear_alarm=nuclear_alarm,
    what=what_meme,
    bwek=bwek_meme,
    heol=heol_meme,
    mworago=mworago_meme,
)


def collect_meme_sfx_events(memes: list[dict]) -> list[tuple]:
    """Converts per-meme `sfx` declarations in `scene.MEMES` into `(time, kind, kwargs)` SFX events.

    Supports:
      - `sfx="what"` (single SFX name)
      - `sfx=["what", "vine_boom"]` (layered combo staggered by +0.08s)
      - `sfx=[("bwek", 0.0), ("applause", 0.35)]` (explicit offsets relative to `m["at"]`)
    """
    events: list[tuple] = []
    for m in memes or []:
        spec = m.get("sfx")
        if not spec:
            continue
        base_t = float(m.get("at", 0.0)) + float(m.get("sfx_offset", 0.02))
        gain = float(m.get("sfx_gain", 0.88))
        if isinstance(spec, str):
            events.append((base_t, spec, {"gain": gain}))
        elif isinstance(spec, (list, tuple)):
            for idx, item in enumerate(spec):
                if isinstance(item, (list, tuple)) and len(item) >= 2:
                    kind = str(item[0])
                    dt = float(item[1])
                    kw = dict(item[2]) if len(item) > 2 and isinstance(item[2], dict) else {"gain": gain}
                    events.append((base_t + dt, kind, kw))
                else:
                    events.append((base_t + idx * 0.08, str(item), {"gain": gain}))
    return events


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


def resolve_music_meta(music_spec) -> dict | None:
    """Returns matching track metadata dict from assets/music/CATALOG.json if available."""
    if not music_spec:
        return None
    key = str(music_spec[0]) if isinstance(music_spec, (tuple, list)) else str(music_spec)
    cat_path = os.path.join(ROOT, "assets", "music", "CATALOG.json")
    if os.path.exists(cat_path):
        with open(cat_path, encoding="utf-8") as f:
            cat = json.load(f)
        for tr in cat.get("tracks", []):
            if tr["id"] == key or key in tr.get("mood", []) or os.path.basename(key) == tr.get("file"):
                return tr
    return None


def resolve_music_track(music_spec) -> tuple[str | None, float]:
    """Resolves a mood ID ('signature' | 'contemplative' | 'documentary' | 'mystery' | 'tension' | 'christmas') or file path."""
    if not music_spec:
        return None, -15.5
    if isinstance(music_spec, (tuple, list)):
        key, gain_db = str(music_spec[0]), float(music_spec[1])
    else:
        key, gain_db = str(music_spec), -15.5

    if os.path.exists(key):
        return key, gain_db

    tr = resolve_music_meta(music_spec)
    if tr:
        fp = os.path.join(ROOT, "assets", "music", tr["file"])
        if os.path.exists(fp):
            return fp, gain_db if isinstance(music_spec, (tuple, list)) else float(tr.get("default_gain_db", -15.5))
    return None, gain_db


def parse_loudnorm_json(stderr_text: str) -> dict[str, float] | None:
    """Extracts finite EBU R128 pass-1 statistics from FFmpeg `loudnorm=print_format=json` stderr."""
    if not stderr_text:
        return None
    end = stderr_text.rfind("}")
    if end < 0:
        return None
    start = stderr_text.rfind("{", 0, end)
    if start < 0:
        return None
    try:
        raw = json.loads(stderr_text[start : end + 1])
        req_keys = ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset")
        stats = {k: float(raw[k]) for k in req_keys}
    except (ValueError, KeyError, TypeError):
        return None
    if not all(bool(np.isfinite(v)) for v in stats.values()) or stats["input_i"] <= -70.0:
        return None
    return stats


def _format_loudnorm_filter(
    loudnorm_stats: dict[str, float] | None = None,
    measure_only: bool = False,
) -> str:
    base = "loudnorm=I=-14:TP=-1.0:LRA=11"
    if measure_only:
        return f"{base}:print_format=json"
    if loudnorm_stats:
        return (
            f"{base}"
            f":measured_I={loudnorm_stats['input_i']:.2f}"
            f":measured_TP={loudnorm_stats['input_tp']:.2f}"
            f":measured_LRA={loudnorm_stats['input_lra']:.2f}"
            f":measured_thresh={loudnorm_stats['input_thresh']:.2f}"
            f":offset={loudnorm_stats['target_offset']:.2f}"
            f":linear=true"
        )
    return base


def build_mix_filtergraph(
    dur: float,
    sfx_db: float,
    vo_entries: list[tuple[int, int]],
    meme_entries: list[tuple[int, int, float, float]],
    bgm_idx: int | None,
    bgm_db: float,
    duck_bgm: bool = True,
    loudnorm_stats: dict[str, float] | None = None,
    measure_only: bool = False,
) -> list[str]:
    """Builds the FFmpeg filter_complex graph with optional voiceover/meme sidechain BGM ducking & 2-pass linear loudnorm."""
    filt = [f"[1:a]volume={sfx_db}dB[s]"]
    vo_labels: list[str] = []
    for k, (in_idx, delay_ms) in enumerate(vo_entries):
        filt.append(
            f"[{in_idx}:a]aresample={SR},aformat=channel_layouts=stereo,"
            f"adelay={delay_ms}|{delay_ms},volume=1.10[v{k}]"
        )
        vo_labels.append(f"[v{k}]")

    for m_idx, (in_idx, delay_ms, m_dur, m_db) in enumerate(meme_entries):
        filt.append(
            f"[{in_idx}:a]aresample={SR},aformat=channel_layouts=stereo,"
            f"atrim=0:{m_dur:.3f},asetpts=PTS-STARTPTS,adelay={delay_ms}|{delay_ms},volume={m_db}dB[mm{m_idx}]"
        )
        vo_labels.append(f"[mm{m_idx}]")

    final_labels: list[str] = ["[s]"]
    if bgm_idx is not None:
        fade_out_st = max(0.0, dur - 1.5)
        bgm_in_label = "[m_raw]" if (duck_bgm and vo_labels) else "[m]"
        filt.append(
            f"[{bgm_idx}:a]aresample={SR},aformat=channel_layouts=stereo,atrim=0:{dur:.3f},"
            f"afade=t=in:st=0:d=0.5,afade=t=out:st={fade_out_st:.3f}:d=1.5,volume={bgm_db}dB{bgm_in_label}"
        )
        if duck_bgm and vo_labels:
            if len(vo_labels) == 1:
                filt.append(f"{vo_labels[0]}asplit=2[vo_mix][vo_sc]")
            else:
                filt.append(
                    "".join(vo_labels)
                    + f"amix=inputs={len(vo_labels)}:normalize=0:duration=longest,asplit=2[vo_mix][vo_sc]"
                )
            filt.append(
                "[m_raw][vo_sc]sidechaincompress=threshold=0.05:ratio=2.4:attack=18:release=240:makeup=1:level_sc=1[m]"
            )
            final_labels.extend(["[vo_mix]", "[m]"])
        else:
            final_labels.extend(vo_labels)
            final_labels.append("[m]")
    else:
        final_labels.extend(vo_labels)

    ln_expr = _format_loudnorm_filter(loudnorm_stats=loudnorm_stats, measure_only=measure_only)
    if len(final_labels) == 1:
        filt.append(f"{final_labels[0]}atrim=0:{dur:.3f},{ln_expr}[a]")
    else:
        filt.append(
            "".join(final_labels)
            + f"amix=inputs={len(final_labels)}:normalize=0:duration=longest,"
            + f"atrim=0:{dur:.3f},{ln_expr}[a]"
        )
    return filt


def mix_project(
    pdir: str,
    scene,
    video_path: str,
    out_path: str,
    sfx_db: float = -6.0,
    with_vo: bool = True,
    duck_bgm: bool | None = None,
    two_pass_loudnorm: bool = True,
) -> str:
    """Muxes video + voiceover + tactile SFX + meme SFX + meme clip audio + sidechain-ducked BGM mastered via 2-pass linear -14 LUFS."""
    dur = float(scene.DURATION)
    sfx_wav = os.path.join(pdir, "sfx.wav")
    all_sfx = list(getattr(scene, "SFX", [])) + collect_meme_sfx_events(getattr(scene, "MEMES", []))
    write_wav(sfx_wav, build_sfx_track(all_sfx, dur) * 0.92)

    audio_inputs = ["-i", sfx_wav]
    idx = 2
    vo_entries: list[tuple[int, int]] = []
    meme_entries: list[tuple[int, int, float, float]] = []

    vo_list = getattr(scene, "VO", []) if with_vo else []
    for rel_f, t0 in vo_list:
        abs_f = rel_f if os.path.isabs(rel_f) else os.path.join(pdir, rel_f)
        if not os.path.exists(abs_f):
            continue
        audio_inputs += ["-i", abs_f]
        ms = max(0, int(round(float(t0) * 1000)))
        vo_entries.append((idx, ms))
        idx += 1

    # Optional audio from real video meme inserts declared in scene.MEMES
    for m in getattr(scene, "MEMES", []):
        if m.get("mute", False):
            continue
        clip_path = resolve_meme_path(pdir, str(m.get("src", "")))
        if not clip_path or not probe_has_audio(clip_path):
            continue
        m_at = max(0.0, float(m.get("at", 0.0)))
        m_dur = max(0.1, float(m.get("duration", 2.0)))
        m_db = float(m.get("audio_gain_db", -5.0))
        audio_inputs += ["-i", clip_path]
        ms = int(round(m_at * 1000))
        meme_entries.append((idx, ms, m_dur, m_db))
        idx += 1

    music_spec = getattr(scene, "MUSIC", None)
    if music_spec is None:
        music_spec = getattr(scene, "BGM", None)
    bgm_path, bgm_db = resolve_music_track(music_spec)
    bgm_idx: int | None = None
    if bgm_path:
        audio_inputs += ["-stream_loop", "-1", "-i", bgm_path]
        bgm_idx = idx
        idx += 1

    enable_duck = bool(getattr(scene, "DUCK_BGM", True)) if duck_bgm is None else bool(duck_bgm)

    # Pass 1: measure true integrated loudness so Pass 2 applies linear gain (zero 0-2s dynamic hook pumping!)
    loudnorm_stats: dict[str, float] | None = None
    if two_pass_loudnorm:
        measure_filt = build_mix_filtergraph(
            dur=dur,
            sfx_db=sfx_db,
            vo_entries=vo_entries,
            meme_entries=meme_entries,
            bgm_idx=bgm_idx,
            bgm_db=bgm_db,
            duck_bgm=enable_duck,
            measure_only=True,
        )
        measure_cmd = [
            "ffmpeg", "-hide_banner", "-nostats", "-v", "info",
            "-f", "lavfi", "-t", "0.1", "-i", "anullsrc=r=48000:cl=stereo",
            *audio_inputs,
            "-filter_complex", ";".join(measure_filt),
            "-map", "[a]",
            "-f", "null", "-",
        ]
        p1 = subprocess.run(measure_cmd, capture_output=True, text=True, check=False)
        if p1.returncode == 0:
            loudnorm_stats = parse_loudnorm_json(p1.stderr)

    filt = build_mix_filtergraph(
        dur=dur,
        sfx_db=sfx_db,
        vo_entries=vo_entries,
        meme_entries=meme_entries,
        bgm_idx=bgm_idx,
        bgm_db=bgm_db,
        duck_bgm=enable_duck,
        loudnorm_stats=loudnorm_stats,
    )

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-i", video_path,
        *audio_inputs,
        "-filter_complex", ";".join(filt),
        "-map", "0:v", "-map", "[a]",
        "-c:v", "copy",
        "-c:a", "aac", "-profile:a", "aac_low", "-b:a", "192k", "-ar", str(SR), "-ac", "2",
        "-movflags", "+faststart",
        "-shortest",
        out_path,
    ]
    subprocess.run(cmd, check=True)
    mode_tag = "2pass-linear" if loudnorm_stats else "1pass"
    print(
        f"[mix] -> {out_path} (duck_bgm={enable_duck and bgm_idx is not None and bool(vo_entries or meme_entries)}, loudnorm={mode_tag})",
        flush=True,
    )
    return out_path

