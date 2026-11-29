"""Generate clean 2D SFX and soft upbeat BGM for the 2D animation in assets_2d/sfx and assets_2d/bgm."""

import os
import subprocess
import tempfile
import wave
import numpy as np
from scipy.signal import butter, filtfilt

SR = 44100


def save_mp3(samples: np.ndarray, out_path: str, peak: float = 0.85):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    mx = float(np.max(np.abs(samples)))
    if mx > 1e-6:
        samples = samples / mx * peak
    pcm = np.clip(samples * 32767.0, -32768, 32767).astype(np.int16)

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        wav_path = tf.name
    try:
        with wave.open(wav_path, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(pcm.tobytes())
        subprocess.run(
            ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
             "-i", wav_path, "-c:a", "libmp3lame", "-q:a", "2", out_path],
            check=True,
        )
    finally:
        if os.path.exists(wav_path):
            os.remove(wav_path)


def make_typing(dur: float = 2.6) -> np.ndarray:
    rng = np.random.default_rng(42)
    n = int(SR * dur)
    y = np.zeros(n, dtype=np.float32)
    t_cursor = 0.08
    while t_cursor < dur - 0.12:
        idx = int(t_cursor * SR)
        click_len = int(0.025 * SR)
        if idx + click_len < n:
            ct = np.linspace(0, 0.025, click_len, endpoint=False)
            freq = rng.uniform(1400, 2600)
            click = (
                0.55 * np.sin(2 * np.pi * freq * ct)
                + 0.45 * rng.normal(0, 0.4, click_len)
            ) * np.exp(-ct * 220.0)
            y[idx:idx + click_len] += click.astype(np.float32)
        t_cursor += rng.uniform(0.065, 0.13)
    return y


def make_click(dur: float = 0.14) -> np.ndarray:
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    pop = np.sin(2 * np.pi * (1200 * np.exp(-t * 18)) * t) * np.exp(-t * 45)
    hi = np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 80) * 0.4
    return (pop + hi).astype(np.float32)


def make_whoosh(dur: float = 0.55) -> np.ndarray:
    rng = np.random.default_rng(7)
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    noise = rng.normal(0, 1, n).astype(np.float32)
    b, a = butter(3, [250 / (SR / 2), 1800 / (SR / 2)], btype="band")
    band = filtfilt(b, a, noise)
    env = np.sin(np.pi * t / dur) ** 1.6
    sweep = np.sin(2 * np.pi * (160 + 260 * np.sin(np.pi * t / dur)) * t) * 0.25 * env
    return (band * env * 0.9 + sweep).astype(np.float32)


def make_alarm_sizzle(dur: float = 1.6) -> np.ndarray:
    rng = np.random.default_rng(11)
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    # Two-tone soft warning beep (3 pulses)
    beep = np.zeros(n, dtype=np.float32)
    for start in (0.05, 0.42, 0.79):
        s = int(start * SR)
        e = min(n, s + int(0.22 * SR))
        bt = np.linspace(0, (e - s) / SR, e - s, endpoint=False)
        env = np.minimum(bt / 0.01, 1.0) * np.minimum(((e - s) / SR - bt) / 0.02, 1.0)
        beep[s:e] += (0.5 * np.sin(2 * np.pi * 880 * bt) + 0.25 * np.sin(2 * np.pi * 1320 * bt)) * env
    # Sizzle / steam hiss
    noise = rng.normal(0, 1, n).astype(np.float32)
    b, a = butter(3, 2800 / (SR / 2), btype="high")
    hiss = filtfilt(b, a, noise) * np.exp(-np.maximum(0, t - 0.5) * 1.4) * (1 - np.exp(-t * 8))
    return (beep * 0.65 + hiss * 0.45).astype(np.float32)


def make_stamp(dur: float = 0.35) -> np.ndarray:
    rng = np.random.default_rng(19)
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    thud = np.sin(2 * np.pi * (170 * np.exp(-t * 14) + 55) * t) * np.exp(-t * 18)
    slap = rng.normal(0, 1, n) * np.exp(-t * 55) * 0.45
    return (thud + slap).astype(np.float32)


def make_wind(dur: float = 2.4) -> np.ndarray:
    rng = np.random.default_rng(23)
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    noise = rng.normal(0, 1, n).astype(np.float32)
    b1, a1 = butter(3, [180 / (SR / 2), 950 / (SR / 2)], btype="band")
    low_wind = filtfilt(b1, a1, noise)
    mod = 0.55 + 0.45 * np.sin(2 * np.pi * 0.85 * t)
    env = np.sin(np.pi * t / dur) ** 0.7
    howl = np.sin(2 * np.pi * (310 + 70 * np.sin(2 * np.pi * 0.7 * t)) * t) * 0.08
    return ((low_wind * mod + howl) * env).astype(np.float32)


def make_cartoon_fall(dur: float = 1.1) -> np.ndarray:
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    freq = 920 * np.exp(-t * 1.75) + 140
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.minimum(t / 0.03, 1.0) * np.exp(-np.maximum(0, t - 0.65) * 6.0)
    tone = (np.sin(phase) + 0.25 * np.sin(2 * phase)) * env
    return tone.astype(np.float32)


def make_chime_warm(dur: float = 1.8) -> np.ndarray:
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    freqs = [523.25, 659.25, 783.99, 1046.50]  # C5 E5 G5 C6
    y = np.zeros(n, dtype=np.float32)
    for i, f in enumerate(freqs):
        delay = i * 0.09
        dt = np.maximum(0, t - delay)
        mask = (t >= delay).astype(np.float32)
        env = mask * np.minimum(dt / 0.015, 1.0) * np.exp(-dt * 2.4)
        y += (np.sin(2 * np.pi * f * dt) + 0.2 * np.sin(4 * np.pi * f * dt)) * env
    return y.astype(np.float32)


def make_bgm(dur: float = 130.0) -> np.ndarray:
    """Gentle, warm instrumental progression (Cmaj7 - Am7 - Fmaj7 - G7) at subtle background level."""
    n = int(SR * dur)
    y = np.zeros(n, dtype=np.float32)
    bpm = 104.0
    beat = 60.0 / bpm
    chords = [
        [261.63, 329.63, 392.00, 493.88],  # Cmaj7
        [220.00, 261.63, 329.63, 392.00],  # Am7
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [196.00, 246.94, 293.66, 349.23],  # G7
    ]
    melody = [
        523.25, 659.25, 783.99, 659.25,
        440.00, 523.25, 659.25, 523.25,
        349.23, 440.00, 523.25, 440.00,
        392.00, 493.88, 587.33, 493.88,
    ]
    bar_dur = 4 * beat
    num_bars = int(np.ceil(dur / bar_dur))

    for bar in range(num_bars):
        chord = chords[bar % len(chords)]
        bar_start = bar * bar_dur
        s0 = int(bar_start * SR)
        s1 = min(n, int((bar_start + bar_dur) * SR))
        if s1 <= s0:
            break
        bt = np.linspace(0, (s1 - s0) / SR, s1 - s0, endpoint=False)
        pad_env = np.minimum(bt / 0.15, 1.0) * np.minimum(((s1 - s0) / SR - bt) / 0.2, 1.0)
        pad = np.zeros(s1 - s0, dtype=np.float32)
        for f in chord:
            pad += np.sin(2 * np.pi * f * bt) * 0.14
        y[s0:s1] += pad * pad_env

        # Gentle pluck arpeggio per beat
        for b_idx in range(4):
            note_t0 = bar_start + b_idx * beat
            ns0 = int(note_t0 * SR)
            ns1 = min(n, int((note_t0 + beat * 0.9) * SR))
            if ns1 <= ns0:
                continue
            nt = np.linspace(0, (ns1 - ns0) / SR, ns1 - ns0, endpoint=False)
            mf = melody[(bar * 4 + b_idx) % len(melody)]
            n_env = np.minimum(nt / 0.015, 1.0) * np.exp(-nt * 4.5)
            y[ns0:ns1] += (np.sin(2 * np.pi * mf * nt) + 0.15 * np.sin(4 * np.pi * mf * nt)) * n_env * 0.22

    # Smooth fade in/out over 2s
    fade = int(2.0 * SR)
    y[:fade] *= np.linspace(0.0, 1.0, fade, dtype=np.float32)
    y[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
    return y


def main():
    base = r"d:\praktik Grafika Komputer\grafika\assets_2d"
    sfx_dir = os.path.join(base, "sfx")
    bgm_dir = os.path.join(base, "bgm")

    sfx_specs = {
        "sfx_typing.mp3": (make_typing(), 0.70),
        "sfx_click.mp3": (make_click(), 0.75),
        "sfx_whoosh.mp3": (make_whoosh(), 0.75),
        "sfx_alarm_sizzle.mp3": (make_alarm_sizzle(), 0.80),
        "sfx_stamp.mp3": (make_stamp(), 0.85),
        "sfx_wind.mp3": (make_wind(), 0.70),
        "sfx_cartoon_fall.mp3": (make_cartoon_fall(), 0.80),
        "sfx_chime_warm.mp3": (make_chime_warm(), 0.80),
    }

    for fname, (audio, peak) in sfx_specs.items():
        out = os.path.join(sfx_dir, fname)
        save_mp3(audio, out, peak=peak)
        print("Generated", out)

    bgm_out = os.path.join(bgm_dir, "bgm_upbeat_soft.mp3")
    save_mp3(make_bgm(130.0), bgm_out, peak=0.35)
    print("Generated", bgm_out)


if __name__ == "__main__":
    main()
