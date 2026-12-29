#!/usr/bin/env python3
"""Generates the Atlas Shorts permanent Channel Signature BGM (`assets/music/signature_mystery.mp3`).

Style brief (User channel signature):
- Slightly mysterious yet playfully cheeky (약간 미스테리하고 장난스러운 재질)
- Unobtrusive under Korean narration (거슬리지 않게 — warm low/mid body, scooped 1.6-3.4kHz vocal pocket)
- 100% original physical-modeling acoustic synthesis (pure NumPy + SciPy + FFmpeg — zero Content ID risk,
  reproducible anywhere including CI!).

Arrangement (108 BPM, D Minor / Dorian-Harmonic sneaky detective groove, 32 bars = 71.11s seamless loop):
- Plucked Pizzicato Strings (Karplus-Strong + wooden body resonance): Iconic cheeky-mystery channel motif
- Upright Acoustic Bass (warm damped string + fingerboard thump): Bouncy detective walking groove
- Rosewood Marimba (tuned wooden bar partials 1.0 : 3.98 : 9.2 + felt mallet): Playful syncopated reply
- Muted Vibraphone (warm metallic shimmer + gentle 5.5 Hz motor tremolo): Curious mysterious sparkles
- Felt Electric Piano / Rhodes Pad (warm bell tines + soft low-passed chord bed): Cozy harmonic glue
- Cozy Detective Percussion (brushed rim-click, high/low woodblock tick-tock, whisper shaker, soft muted kick)
"""
from __future__ import annotations

import os
import random
import subprocess
import tempfile
import wave

import numpy as np
from scipy.signal import butter, filtfilt, lfilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_MP3 = os.path.join(ROOT, "assets", "music", "signature_mystery.mp3")

SR = 48000
BPM = 108.0
BEAT_S = 60.0 / BPM
SWING_16 = 0.08


def midi_to_hz(m: float) -> float:
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def _biquad_peaking(x: np.ndarray, sr: int, f0: float, gain_db: float, q: float = 1.0) -> np.ndarray:
    a = 10.0 ** (gain_db / 40.0)
    w0 = 2.0 * np.pi * f0 / sr
    alpha = np.sin(w0) / (2.0 * q)
    cw = np.cos(w0)
    b = np.array([1.0 + alpha * a, -2.0 * cw, 1.0 - alpha * a])
    a_c = np.array([1.0 + alpha / a, -2.0 * cw, 1.0 - alpha / a])
    return lfilter(b / a_c[0], a_c / a_c[0], x, axis=0)


def _pan_stereo(mono: np.ndarray, pan: float) -> np.ndarray:
    """Equal-power stereo pan: pan in [-1.0 (L) .. +1.0 (R)]."""
    ang = (np.clip(pan, -1.0, 1.0) + 1.0) * 0.25 * np.pi
    return np.stack([mono * np.cos(ang), mono * np.sin(ang)], axis=1)


def _mix_in(buf: np.ndarray, sig: np.ndarray, start_s: float) -> None:
    i0 = int(round(start_s * SR))
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    if i0 >= len(buf) or len(sig) == 0:
        return
    i1 = min(len(buf), i0 + len(sig))
    buf[i0:i1] += sig[: i1 - i0]


def synth_pizzicato(midi_note: int, vel: float = 0.8, rng: np.random.Generator | None = None) -> np.ndarray:
    """Warm orchestral wooden pizzicato string (filtered Karplus-Strong + wooden body resonance)."""
    rng = rng or np.random.default_rng(1)
    f0 = midi_to_hz(midi_note)
    dur = 0.44
    n = int(dur * SR)
    period = max(4, int(round(SR / f0)))

    # Plucked finger excitation: low-passed soft burst (avoids harsh metallic twang)
    exc = rng.standard_normal(period)
    b_ex, a_ex = butter(2, min(0.45, (f0 * 4.5) / (SR * 0.5)), btype="lowpass")
    exc = lfilter(b_ex, a_ex, exc)
    exc -= exc.mean()

    # Fast vectorized Karplus-Strong string decay via harmonic-weighted damped partials + pluck noise
    # (Combines authentic finger-pluck woody transient with clean warm orchestral body!)
    t = np.arange(n) / SR
    body = np.zeros(n, dtype=np.float64)
    # Violin/cello pizzicato harmonic profile (strong fundamental + warm 2nd/3rd, fast-damped upper harmonics)
    harmonics = [
        (1.000, 1.00, 9.5),
        (2.002, 0.54, 15.0),
        (3.005, 0.28, 22.0),
        (4.009, 0.14, 31.0),
        (5.015, 0.06, 42.0),
    ]
    ph0 = rng.uniform(0, 2 * np.pi, size=len(harmonics))
    # Subtle natural pitch drop right after finger release (gives authentic plucked string "boing" warmth!)
    pitch_bend = 1.0 + 0.0085 * np.exp(-t * 48.0)
    phase_base = 2.0 * np.pi * f0 * np.cumsum(pitch_bend) / SR
    for idx, (mult, amp, damp) in enumerate(harmonics):
        if f0 * mult >= SR * 0.42:
            continue
        body += amp * np.sin(mult * phase_base + ph0[idx]) * np.exp(-t * damp)

    # Finger-on-wood pluck transient (first 16ms)
    n_pl = min(n, int(0.022 * SR))
    pluck_noise = rng.standard_normal(n_pl)
    b_pl, a_pl = butter(2, [280.0 / (SR * 0.5), 2400.0 / (SR * 0.5)], btype="bandpass")
    pluck_noise = lfilter(b_pl, a_pl, pluck_noise) * np.exp(-np.arange(n_pl) / (0.0045 * SR))
    body[:n_pl] += pluck_noise * 0.48

    # Soft attack 2.5ms so zero digital clicks
    att = int(0.0025 * SR)
    body[:att] *= np.linspace(0.0, 1.0, att)
    # Wooden cello/viola body formant warmth (~280 Hz & ~540 Hz)
    body = _biquad_peaking(body, SR, 300.0, +3.0, q=1.2)
    return body * (0.34 * vel)


def synth_upright_bass(midi_note: int, dur_s: float = 0.46, vel: float = 0.85, rng: np.random.Generator | None = None) -> np.ndarray:
    """Warm plucked acoustic upright double-bass with soft wooden fingerboard thump."""
    rng = rng or np.random.default_rng(2)
    f0 = midi_to_hz(midi_note)
    n = int((dur_s + 0.12) * SR)
    t = np.arange(n) / SR
    bend = 1.0 + 0.012 * np.exp(-t * 36.0)
    ph = 2.0 * np.pi * f0 * np.cumsum(bend) / SR

    sig = (
        1.00 * np.sin(ph) * np.exp(-t * 3.8)
        + 0.46 * np.sin(2.0 * ph + 0.3) * np.exp(-t * 6.8)
        + 0.18 * np.sin(3.0 * ph + 0.7) * np.exp(-t * 11.5)
        + 0.06 * np.sin(4.0 * ph) * np.exp(-t * 18.0)
    )
    # Fingerboard woody thump
    n_th = min(n, int(0.03 * SR))
    thump = rng.standard_normal(n_th)
    b_th, a_th = butter(2, [90.0 / (SR * 0.5), 420.0 / (SR * 0.5)], btype="bandpass")
    thump = lfilter(b_th, a_th, thump) * np.exp(-np.arange(n_th) / (0.008 * SR))
    sig[:n_th] += thump * 0.40

    att = int(0.005 * SR)
    sig[:att] *= np.linspace(0.0, 1.0, att)
    # Gentle release gate at dur_s
    rel_i = min(n, int(dur_s * SR))
    if n > rel_i:
        sig[rel_i:] *= np.linspace(1.0, 0.0, n - rel_i) ** 1.4
    return sig * (0.42 * vel)


def synth_marimba(midi_note: int, vel: float = 0.75, rng: np.random.Generator | None = None) -> np.ndarray:
    """Warm rosewood marimba with tuned bar partials (1.0, 3.98, 9.2) and soft yarn mallet knock."""
    rng = rng or np.random.default_rng(3)
    f0 = midi_to_hz(midi_note)
    n = int(0.38 * SR)
    t = np.arange(n) / SR
    sig = (
        1.00 * np.sin(2 * np.pi * f0 * t) * np.exp(-t * 11.0)
        + 0.24 * np.sin(2 * np.pi * (f0 * 3.98) * t + 0.4) * np.exp(-t * 28.0)
        + 0.05 * np.sin(2 * np.pi * (f0 * 9.20) * t + 1.1) * np.exp(-t * 58.0)
    )
    # Yarn mallet soft wood knock
    n_m = min(n, int(0.012 * SR))
    knock = rng.standard_normal(n_m)
    b_k, a_k = butter(2, [450.0 / (SR * 0.5), 1900.0 / (SR * 0.5)], btype="bandpass")
    knock = lfilter(b_k, a_k, knock) * np.exp(-np.arange(n_m) / (0.0028 * SR))
    sig[:n_m] += knock * 0.30
    att = int(0.0018 * SR)
    sig[:att] *= np.linspace(0.0, 1.0, att)
    return sig * (0.24 * vel)


def synth_vibraphone(midi_note: int, dur_s: float = 1.35, vel: float = 0.65) -> np.ndarray:
    """Dreamy mysterious muted vibraphone bar with gentle 5.4 Hz motor tremolo."""
    f0 = midi_to_hz(midi_note)
    n = int(dur_s * SR)
    t = np.arange(n) / SR
    trem = 1.0 - 0.14 * (0.5 - 0.5 * np.cos(2 * np.pi * 5.4 * t))
    sig = (
        1.00 * np.sin(2 * np.pi * f0 * t) * np.exp(-t * 2.1)
        + 0.18 * np.sin(2 * np.pi * (f0 * 3.99) * t) * np.exp(-t * 9.5)
        + 0.04 * np.sin(2 * np.pi * (f0 * 9.80) * t) * np.exp(-t * 26.0)
    ) * trem
    att = int(0.004 * SR)
    sig[:att] *= np.linspace(0.0, 1.0, att)
    fade = int(0.15 * SR)
    sig[-fade:] *= np.linspace(1.0, 0.0, fade)
    return sig * (0.17 * vel)


def synth_felt_rhodes(chord_notes: list[int], dur_s: float = 1.9, vel: float = 0.55) -> np.ndarray:
    """Warm mellow felt Rhodes chord bed (low-passed soft bell tines, zero harshness)."""
    n = int(dur_s * SR)
    t = np.arange(n) / SR
    sig = np.zeros(n, dtype=np.float64)
    for k, mn in enumerate(chord_notes):
        f0 = midi_to_hz(mn)
        # Gentle strum stagger (14ms per voice)
        st = int(k * 0.014 * SR)
        if st >= n:
            continue
        ts = t[: n - st]
        # Warm FM tine + soft fundamental
        mod = 0.35 * np.exp(-ts * 12.0) * np.sin(2 * np.pi * (f0 * 7.0) * ts)
        voice = (
            0.85 * np.sin(2 * np.pi * f0 * ts + mod) * np.exp(-ts * 1.15)
            + 0.25 * np.sin(2 * np.pi * (2.0 * f0) * ts) * np.exp(-ts * 2.6)
        )
        att = min(len(voice), int(0.020 * SR))
        voice[:att] *= np.linspace(0.0, 1.0, att)
        sig[st:] += voice
    b_lp, a_lp = butter(2, 1650.0 / (SR * 0.5), btype="lowpass")
    sig = lfilter(b_lp, a_lp, sig)
    fade = int(0.22 * SR)
    sig[-fade:] *= np.linspace(1.0, 0.0, fade)
    return sig * (0.11 * vel)


def synth_kick(vel: float = 0.7) -> np.ndarray:
    n = int(0.18 * SR)
    t = np.arange(n) / SR
    f = 48.0 + 72.0 * np.exp(-t * 36.0)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 15.0)
    att = int(0.002 * SR)
    s[:att] *= np.linspace(0.0, 1.0, att)
    return s * (0.32 * vel)


def synth_rim_click(vel: float = 0.65, rng: np.random.Generator | None = None) -> np.ndarray:
    rng = rng or np.random.default_rng(4)
    n = int(0.065 * SR)
    t = np.arange(n) / SR
    wood = (
        np.sin(2 * np.pi * 780.0 * t) * 0.65
        + np.sin(2 * np.pi * 1540.0 * t) * 0.35
    ) * np.exp(-t * 72.0)
    click = rng.standard_normal(n)
    b, a = butter(2, [1100.0 / (SR * 0.5), 3400.0 / (SR * 0.5)], btype="bandpass")
    click = lfilter(b, a, click) * np.exp(-t * 95.0) * 0.55
    return (wood + click) * (0.19 * vel)


def synth_woodblock(high: bool = True, vel: float = 0.6) -> np.ndarray:
    n = int(0.075 * SR)
    t = np.arange(n) / SR
    f0 = 960.0 if high else 680.0
    s = (np.sin(2 * np.pi * f0 * t) + 0.32 * np.sin(2 * np.pi * (f0 * 2.45) * t)) * np.exp(-t * 58.0)
    att = int(0.0012 * SR)
    s[:att] *= np.linspace(0.0, 1.0, att)
    return s * (0.16 * vel)


def synth_shaker(vel: float = 0.45, rng: np.random.Generator | None = None) -> np.ndarray:
    rng = rng or np.random.default_rng(5)
    n = int(0.055 * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    b, a = butter(2, [4200.0 / (SR * 0.5), 8800.0 / (SR * 0.5)], btype="bandpass")
    s = lfilter(b, a, noise) * np.sin(np.pi * (t / 0.055)) ** 1.6 * np.exp(-t * 32.0)
    return s * (0.10 * vel)


def _add_cozy_room_reverb(st: np.ndarray, wet: float = 0.22) -> np.ndarray:
    """Lush, metallic-free cozy studio room reverb via multi-tap stereo early reflections + damped comb network."""
    out_l = np.zeros(len(st), dtype=np.float64)
    out_r = np.zeros(len(st), dtype=np.float64)
    # Warm early reflections (woody studio chamber)
    taps_l = [(0.013, 0.34), (0.029, 0.26), (0.047, 0.20), (0.071, 0.14), (0.103, 0.10), (0.149, 0.06), (0.211, 0.035)]
    taps_r = [(0.017, 0.33), (0.031, 0.25), (0.053, 0.19), (0.079, 0.13), (0.113, 0.09), (0.163, 0.055), (0.227, 0.032)]
    mono_l, mono_r = st[:, 0], st[:, 1]
    for d_s, g in taps_l:
        d = int(d_s * SR)
        out_l[d:] += (mono_l[:-d] * 0.72 + mono_r[:-d] * 0.28) * g
    for d_s, g in taps_r:
        d = int(d_s * SR)
        out_r[d:] += (mono_r[:-d] * 0.72 + mono_l[:-d] * 0.28) * g
    # Warm dark damping on reverb tail (< 3.8 kHz)
    b_lp, a_lp = butter(2, 3800.0 / (SR * 0.5), btype="lowpass")
    rv = np.stack([lfilter(b_lp, a_lp, out_l), lfilter(b_lp, a_lp, out_r)], axis=1)
    return st * (1.0 - wet * 0.35) + rv * wet


def render_signature_bgm(bars: int = 32) -> None:
    rng = random.Random(20261229)
    nrng = np.random.default_rng(20261229)

    loop_s = bars * 4.0 * BEAT_S
    total_n = int(round((loop_s + 2.0) * SR))
    target_n = int(round(loop_s * SR))
    dry = np.zeros((total_n, 2), dtype=np.float64)
    rev_send = np.zeros((total_n, 2), dtype=np.float64)

    def beat_time(beat: float) -> float:
        frac = beat % 0.5
        sw = SWING_16 * 0.25 if abs(frac - 0.25) < 0.03 else 0.0
        jitter = rng.uniform(-0.0045, 0.0045)
        return max(0.0, (beat + sw) * BEAT_S + jitter)

    # Chord progression: D minor cheeky mystery (8-bar A + 8-bar B, x2 = 32 bars = 71.11s)
    prog_A = [
        ([50, 53, 57, 60, 64], 38, 45),
        ([50, 53, 57, 60, 64], 38, 41),
        ([55, 58, 62, 65, 69], 43, 38),
        ([55, 58, 62, 65, 69], 43, 46),
        ([58, 62, 65, 69], 46, 41),
        ([57, 61, 64, 67], 45, 40),
        ([50, 53, 57, 60, 64], 38, 45),
        ([57, 61, 64, 67, 70], 45, 49),
    ]
    prog_B = [
        ([55, 58, 62, 65, 69], 43, 50),
        ([48, 52, 55, 58, 62], 48, 43),
        ([53, 57, 60, 64], 41, 48),
        ([58, 62, 65, 69], 46, 41),
        ([52, 55, 58, 62], 40, 46),
        ([57, 61, 64, 67], 45, 40),
        ([50, 53, 57, 60, 64], 38, 45),
        ([57, 61, 64, 67, 70], 45, 49),
    ]

    # Iconic cheeky-mysterious pizzicato motif (tiptoe curiosity!)
    pizz_A = [
        [(0.0, 62, 0.85), (0.75, 65, 0.72), (1.5, 69, 0.88), (2.0, 70, 0.80), (2.5, 69, 0.76), (3.5, 65, 0.68)],
        [(0.0, 64, 0.78), (0.5, 65, 0.80), (1.25, 62, 0.85), (2.5, 69, 0.72), (3.0, 67, 0.68), (3.5, 65, 0.72)],
        [(0.0, 67, 0.85), (0.75, 70, 0.74), (1.5, 74, 0.90), (2.0, 75, 0.82), (2.5, 74, 0.78), (3.5, 70, 0.70)],
        [(0.0, 72, 0.80), (0.75, 70, 0.74), (1.5, 69, 0.82), (2.25, 67, 0.78), (3.25, 65, 0.68), (3.75, 67, 0.72)],
        [(0.0, 65, 0.80), (0.75, 69, 0.76), (1.5, 70, 0.86), (2.5, 69, 0.74), (3.25, 67, 0.72)],
        [(0.0, 64, 0.82), (0.75, 67, 0.76), (1.5, 70, 0.88), (2.0, 69, 0.80), (2.75, 67, 0.72), (3.5, 61, 0.82)],
        [(0.0, 62, 0.88), (0.75, 65, 0.74), (1.5, 69, 0.84), (2.5, 74, 0.78), (3.5, 72, 0.68)],
        [(0.0, 70, 0.80), (0.5, 69, 0.76), (1.25, 67, 0.74), (2.0, 64, 0.78), (3.0, 61, 0.82), (3.5, 64, 0.74)],
    ]
    pizz_B = [
        [(0.0, 67, 0.80), (0.5, 69, 0.74), (1.0, 70, 0.84), (2.0, 74, 0.86), (2.75, 72, 0.72), (3.5, 70, 0.74)],
        [(0.0, 69, 0.80), (0.75, 67, 0.74), (1.5, 64, 0.82), (2.5, 70, 0.84), (3.25, 67, 0.72)],
        [(0.0, 65, 0.82), (0.75, 69, 0.76), (1.5, 72, 0.86), (2.5, 69, 0.76), (3.5, 67, 0.70)],
        [(0.0, 70, 0.82), (0.75, 69, 0.74), (1.5, 65, 0.80), (2.5, 69, 0.78), (3.25, 70, 0.74)],
        [(0.0, 70, 0.82), (0.75, 67, 0.76), (1.5, 64, 0.80), (2.25, 67, 0.78), (3.0, 70, 0.84)],
        [(0.0, 69, 0.84), (0.75, 67, 0.74), (1.5, 64, 0.80), (2.5, 61, 0.84), (3.25, 64, 0.76)],
        [(0.0, 62, 0.86), (0.75, 65, 0.74), (1.5, 69, 0.82), (2.5, 72, 0.78), (3.5, 69, 0.70)],
        [(0.0, 67, 0.78), (0.75, 64, 0.74), (1.5, 61, 0.82), (2.5, 64, 0.74), (3.25, 67, 0.78), (3.75, 61, 0.82)],
    ]

    for bar in range(bars):
        b0 = bar * 4.0
        cyc = bar % 16
        is_B = cyc >= 8
        idx = cyc % 8
        chord, root, fifth = (prog_B if is_B else prog_A)[idx]
        pizz_pat = (pizz_B if is_B else pizz_A)[idx]

        # 1) Upright Acoustic Bass (center, solid warm anchor)
        next_cyc = (cyc + 1) % 16
        next_root = (prog_B if next_cyc >= 8 else prog_A)[next_cyc % 8][1]
        approach = next_root - 1 if (bar % 2 == 0) else next_root + 1
        for off, note_m, dur_b, v in [
            (0.0, root, 0.85, 0.88),
            (1.5, root + 12, 0.45, 0.56),
            (2.0, fifth, 0.85, 0.80),
            (3.5, approach, 0.42, 0.66),
        ]:
            s = _pan_stereo(synth_upright_bass(note_m, dur_b * BEAT_S, v, nrng), 0.0)
            _mix_in(dry, s, beat_time(b0 + off))

        # 2) Iconic Pizzicato Strings (slightly left of center, sent to warm studio room)
        for off, note_m, v in pizz_pat:
            vv = v * (0.86 if bar < 2 else 1.0) * rng.uniform(0.93, 1.05)
            s = _pan_stereo(synth_pizzicato(note_m, vv, nrng), -0.18 + 0.06 * np.sin(bar + off))
            _mix_in(dry, s, beat_time(b0 + off))
            _mix_in(rev_send, s * 0.72, beat_time(b0 + off))

        # 3) Soft Felt Rhodes Harmonic Glue (enters bar 2, warm wide stereo)
        if bar >= 2:
            rh = synth_felt_rhodes(chord[:4], dur_s=3.6 * BEAT_S, vel=0.68 if is_B else 0.56)
            s = _pan_stereo(rh, 0.06)
            _mix_in(dry, s, beat_time(b0))
            _mix_in(rev_send, s * 0.65, beat_time(b0))

        # 4) Playful Wooden Marimba (enters bar 4, gently panned right)
        if bar >= 4:
            m_tones = [p + 12 for p in chord[:4]]
            m_beats = [0.5, 1.25, 2.25, 3.0] if not is_B else [0.25, 1.0, 1.75, 2.5, 3.25]
            for k, mo in enumerate(m_beats):
                mp = m_tones[(k + bar) % len(m_tones)]
                if mp > 76:
                    mp -= 12
                mv = (0.64 if is_B else 0.54) * rng.uniform(0.92, 1.06)
                s = _pan_stereo(synth_marimba(mp, mv, nrng), +0.34)
                _mix_in(dry, s, beat_time(b0 + mo))
                _mix_in(rev_send, s * 0.55, beat_time(b0 + mo))

        # 5) Curious Muted Vibraphone Sparkle (every 2 bars, gently panned left)
        if bar % 2 == 0:
            v_root = chord[2] + 12
            if v_root > 81:
                v_root -= 12
            s1 = _pan_stereo(synth_vibraphone(v_root, 1.55, 0.65), -0.36)
            _mix_in(dry, s1, beat_time(b0))
            _mix_in(rev_send, s1 * 0.90, beat_time(b0))
            v2 = v_root + (1 if idx in (0, 2, 7) else -2)
            s2 = _pan_stereo(synth_vibraphone(v2, 1.20, 0.55), -0.28)
            _mix_in(dry, s2, beat_time(b0 + 2.5))
            _mix_in(rev_send, s2 * 0.90, beat_time(b0 + 2.5))

        # 6) Subtle Cozy Detective Percussion (muted kick + rim click + cheeky woodblock + whisper shaker)
        _mix_in(dry, _pan_stereo(synth_kick(0.68 if bar >= 2 else 0.50), 0.0), beat_time(b0 + 0.0))
        _mix_in(dry, _pan_stereo(synth_rim_click(0.60, nrng), -0.14), beat_time(b0 + 1.0))
        _mix_in(dry, _pan_stereo(synth_kick(0.46 if bar >= 2 else 0.36), 0.0), beat_time(b0 + 2.0))
        _mix_in(dry, _pan_stereo(synth_woodblock(high=False, vel=0.56), +0.26), beat_time(b0 + 2.5))
        _mix_in(dry, _pan_stereo(synth_rim_click(0.66, nrng), -0.10), beat_time(b0 + 3.0))
        if bar % 2 == 1:
            _mix_in(dry, _pan_stereo(synth_woodblock(high=True, vel=0.54), +0.32), beat_time(b0 + 3.5))
        for s_off in (0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5):
            sv = 0.52 if int(s_off * 2) % 2 == 0 else 0.34
            _mix_in(dry, _pan_stereo(synth_shaker(sv, nrng), +0.18), beat_time(b0 + s_off))

    # Mix dry + cozy warm stereo studio reverb
    wet_room = _add_cozy_room_reverb(rev_send, wet=0.68)
    audio = dry + wet_room * 0.42

    # Seamless 32-bar wrap (fold tail reverb cleanly onto start)
    tail = audio[target_n:min(len(audio), target_n + int(1.6 * SR))]
    audio = audio[:target_n].copy()
    if len(tail) > 0:
        audio[: len(tail)] += tail * np.linspace(1.0, 0.0, len(tail))[:, None] * 0.55

    # Studio Voice-Safe Mastering EQ ("거슬리지 않게")
    b_hp, a_hp = butter(2, 36.0 / (SR * 0.5), btype="highpass")
    audio = filtfilt(b_hp, a_hp, audio, axis=0)
    b_lp, a_lp = butter(2, 7800.0 / (SR * 0.5), btype="lowpass")
    audio = filtfilt(b_lp, a_lp, audio, axis=0)
    # Warm low-mid body + generous vocal pocket scoop (1.8-3.4 kHz)
    audio = _biquad_peaking(audio, SR, 115.0, +2.2, q=0.9)
    audio = _biquad_peaking(audio, SR, 2300.0, -5.0, q=0.72)
    audio = _biquad_peaking(audio, SR, 4400.0, -2.5, q=1.1)

    # Warm analog tape saturation & peak normalization
    audio = np.tanh(audio * 1.15) / np.tanh(1.15)
    peak = float(np.abs(audio).max())
    if peak > 1e-6:
        audio = audio / peak * 0.88

    # Click-free loop fade edges (20ms)
    ef = int(0.020 * SR)
    audio[:ef] *= np.linspace(0.0, 1.0, ef)[:, None]
    audio[-ef:] *= np.linspace(1.0, 0.0, ef)[:, None]

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        master_wav = tf.name
    try:
        with wave.open(master_wav, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((np.clip(audio, -1.0, 1.0) * 32767.0).astype("<i2").tobytes())

        os.makedirs(os.path.dirname(OUT_MP3), exist_ok=True)
        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-y",
                "-i", master_wav,
                "-af", "loudnorm=I=-16:TP=-1.5:LRA=8",
                "-c:a", "libmp3lame", "-b:a", "192k", "-ar", str(SR), "-ac", "2",
                OUT_MP3,
            ],
            check=True,
        )
    finally:
        if os.path.exists(master_wav):
            os.remove(master_wav)
    print(f"[bgm] Generated permanent channel signature BGM ({loop_s:.2f}s) -> {OUT_MP3}")


if __name__ == "__main__":
    render_signature_bgm(bars=32)
