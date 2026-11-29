"""Build frame-accurate acoustic-driven 60fps lip-sync viseme, blink, and gesture timeline."""

import json
import os
import subprocess
import numpy as np

ROOT = r"d:\praktik Grafika Komputer\grafika"
FPS = 60
TOTAL_FRAMES = 7476
SR = 16000
WIN_LEN = 512  # 32ms @ 16kHz
LEAD_SEC = 0.020  # 20ms visual anticipation lead ahead of audio

# Exact frame offsets matching SCENE_FRAMES in video-2d/src/data/timeline.ts & MainVideo.tsx
SCENE_START_FRAMES = {
    1: 0,
    2: 1340,
    3: 2094,
    4: 3516,
    5: 4966,
    6: 6227,
}


def decode_pcm_16k(audio_path: str) -> np.ndarray:
    raw = subprocess.check_output(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", audio_path, "-f", "s16le", "-acodec", "pcm_s16le",
            "-ac", "1", "-ar", str(SR), "pipe:1",
        ]
    )
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def gesture_for_line(row: dict) -> str:
    emo = row.get("emotion", "").lower()
    if "batuk" in emo or "kepanasan" in emo:
        return "cough_fan"
    if "berpikir" in emo or "tersadar" in emo:
        return "think_chin"
    if "syok" in emo or "panik" in emo or "kaget" in emo:
        return "shocked_hands_up"
    if "memperingatkan" in emo or "tegas" in emo or "informatif" in emo or "fokus" in emo:
        return "point_explain"
    if "hangat" in emo:
        return "warm_nod"
    return "wave_hi"


def generate_blinks(total_dur: float, seed: int, offset: float) -> list[dict]:
    rng = np.random.default_rng(seed)
    t = offset
    blinks = []
    while t < total_dur - 0.3:
        blinks.append({"start_sec": round(t, 3), "end_sec": round(t + 0.14, 3)})
        t += float(rng.uniform(3.2, 4.4))
    return blinks


def compute_line_visemes(row: dict, pcm: np.ndarray, f_start: int, f_end: int) -> tuple[list[str], list[float], int]:
    """Compute acoustic-driven per-frame visemes with hysteresis gating and spectral band classification."""
    n_frames = max(0, f_end - f_start)
    if n_frames == 0:
        return [], [], 0

    ls = row["local_start_sec"]
    hann = np.hanning(WIN_LEN).astype(np.float32)
    freqs = np.fft.rfftfreq(WIN_LEN, 1.0 / SR)
    m_low = (freqs >= 200.0) & (freqs < 750.0)
    m_mid = (freqs >= 750.0) & (freqs < 2100.0)
    m_high = (freqs >= 2100.0) & (freqs < 3800.0)
    m_sib = (freqs >= 3800.0) & (freqs < 7600.0)

    rms_raw = np.zeros(n_frames, dtype=np.float32)
    e_low = np.zeros(n_frames, dtype=np.float32)
    e_mid = np.zeros(n_frames, dtype=np.float32)
    e_high = np.zeros(n_frames, dtype=np.float32)
    e_sib = np.zeros(n_frames, dtype=np.float32)

    half = WIN_LEN // 2
    n_pcm = len(pcm)

    for i in range(n_frames):
        t_local = ls + i / FPS + LEAD_SEC
        center = int(round(t_local * SR))
        s0 = center - half
        s1 = s0 + WIN_LEN
        if s0 >= 0 and s1 <= n_pcm:
            seg = pcm[s0:s1]
        else:
            seg = np.zeros(WIN_LEN, dtype=np.float32)
            src0, src1 = max(0, s0), min(n_pcm, s1)
            if src1 > src0:
                dst0 = src0 - s0
                seg[dst0:dst0 + (src1 - src0)] = pcm[src0:src1]

        wseg = seg * hann
        rms_raw[i] = float(np.sqrt(np.mean(wseg ** 2) + 1e-12))
        mag2 = np.abs(np.fft.rfft(wseg)) ** 2
        e_low[i] = float(np.sum(mag2[m_low]))
        e_mid[i] = float(np.sum(mag2[m_mid]))
        e_high[i] = float(np.sum(mag2[m_high]))
        e_sib[i] = float(np.sum(mag2[m_sib]))

    # Smooth RMS slightly with 3-frame kernel [0.2, 0.6, 0.2]
    if n_frames >= 3:
        rms = np.convolve(np.pad(rms_raw, (1, 1), mode="edge"), np.array([0.2, 0.6, 0.2], dtype=np.float32), mode="valid")
    else:
        rms = rms_raw.copy()

    voiced_samples = rms[rms > 0.015]
    p95 = float(np.percentile(voiced_samples, 95)) if len(voiced_samples) > 0 else float(np.max(rms))
    close_thresh = max(0.018, 0.085 * p95)
    open_thresh = max(0.024, 0.110 * p95)

    # Hysteresis silence gate (voiced frames never become "X")
    is_open_arr = np.zeros(n_frames, dtype=bool)
    is_open = False
    for i in range(n_frames):
        if not is_open and rms[i] >= open_thresh:
            is_open = True
        elif is_open and rms[i] < close_thresh:
            is_open = False
        is_open_arr[i] = is_open

    is_shocked_line = "shocked" in row.get("character_sprite", "") or "syok" in row.get("emotion", "").lower() or "kaget" in row.get("emotion", "").lower()
    visemes: list[str] = ["X"] * n_frames
    voiced_x_violations = 0

    for i in range(n_frames):
        if not is_open_arr[i]:
            visemes[i] = "X"
            continue

        loc_max = float(np.max(rms[max(0, i - 7):min(n_frames, i + 8)]))
        amp = float(rms[i] / (p95 + 1e-6))
        total_e = e_low[i] + e_mid[i] + e_high[i] + e_sib[i] + 1e-9
        low_ratio = e_low[i] / (e_low[i] + e_mid[i] + 1e-9)

        if rms[i] < 0.45 * loc_max and amp < 0.30:
            v = "A"
        elif (e_sib[i] / total_e > 0.28) or amp < 0.24:
            v = "B"
        elif amp >= 0.66:
            if is_shocked_line and amp >= 0.88:
                v = "shocked"
            elif low_ratio > 0.72:
                v = "E"
            else:
                v = "D"
        elif amp >= 0.38:
            v = "E" if low_ratio > 0.70 else "C"
        else:
            v = "F" if low_ratio > 0.74 else "B"

        if v == "X":
            voiced_x_violations += 1
        visemes[i] = v

    return visemes, [round(float(r), 4) for r in rms], voiced_x_violations


def smooth_visemes(arr: list[str], min_run: int = 3) -> list[str]:
    """Temporal anti-chatter filter (min_run=3 frames = 50ms): absorb 1-2f spikes without inserting X inside speech."""
    if len(arr) <= min_run:
        return list(arr)
    out = list(arr)

    # Pass 1: fill 1-2 frame isolated "X" blips strictly bounded by active speech
    i = 0
    while i < len(out):
        j = i + 1
        while j < len(out) and out[j] == out[i]:
            j += 1
        if out[i] == "X" and (j - i) < min_run:
            left = out[i - 1] if i > 0 else "X"
            right = out[j] if j < len(out) else "X"
            if left != "X" and right != "X":
                for k in range(i, j):
                    out[k] = left
        i = j

    # Pass 2: absorb 1-2 frame non-X micro-spikes into adjacent state
    i = 0
    while i < len(out):
        j = i + 1
        while j < len(out) and out[j] == out[i]:
            j += 1
        if out[i] != "X" and (j - i) < min_run:
            left = out[i - 1] if i > 0 else "X"
            right = out[j] if j < len(out) else "X"
            if left != "X":
                rep = left
            elif right != "X":
                rep = right
            else:
                rep = "X"
            for k in range(i, j):
                out[k] = rep
        i = j

    return out


def compress_spans(arr: list[str]) -> list[dict]:
    arr = smooth_visemes(arr, min_run=3)
    if not arr:
        return []
    spans = []
    cur = arr[0]
    s = 0
    for i in range(1, len(arr)):
        if arr[i] != cur:
            spans.append({"viseme": cur, "start_frame": s, "end_frame": i})
            cur = arr[i]
            s = i
    spans.append({"viseme": cur, "start_frame": s, "end_frame": len(arr)})
    return spans


def main():
    timeline_path = os.path.join(ROOT, "assets_2d", "dialogue_timeline_2d.json")
    with open(timeline_path, "r", encoding="utf-8") as f:
        dialogue = json.load(f)

    pcm_cache: dict[str, np.ndarray] = {}
    for row in dialogue:
        rel = row["audio_file"]
        if rel not in pcm_cache:
            pcm_cache[rel] = decode_pcm_16k(os.path.join(ROOT, rel.replace("/", os.sep)))

    total_dur = max(r["global_end_sec"] for r in dialogue)

    leo_visemes = ["X"] * TOTAL_FRAMES
    mia_visemes = ["X"] * TOTAL_FRAMES
    line_windows = []
    total_voiced_x = 0
    total_voiced = 0

    for row in dialogue:
        pcm = pcm_cache[row["audio_file"]]
        scene_from = SCENE_START_FRAMES[row["scene"]]
        f_start = scene_from + int(round(row["local_start_sec"] * FPS))
        f_end = min(TOTAL_FRAMES, scene_from + int(round(row["local_end_sec"] * FPS)))

        vis_list, rms_list, vx = compute_line_visemes(row, pcm, f_start, f_end)
        total_voiced_x += vx
        total_voiced += sum(1 for v in vis_list if v != "X")

        spk = row["speaker"]
        target = leo_visemes if spk == "Leo" else mia_visemes
        for off, f_idx in enumerate(range(f_start, f_end)):
            if 0 <= f_idx < TOTAL_FRAMES:
                target[f_idx] = vis_list[off]

        line_windows.append({
            "id": row["id"],
            "scene": row["scene"],
            "speaker": spk,
            "emotion": row["emotion"],
            "gesture_preset": gesture_for_line(row),
            "global_start_sec": row["global_start_sec"],
            "global_end_sec": row["global_end_sec"],
            "start_frame": f_start,
            "end_frame": f_end,
            "rms": rms_list,
        })

    leo_spans = compress_spans(leo_visemes)
    mia_spans = compress_spans(mia_visemes)

    def lookup_smoothed(spans: list[dict], f_idx: int) -> str:
        for sp in spans:
            if sp["start_frame"] <= f_idx < sp["end_frame"]:
                return sp["viseme"]
        return "X"

    out = {
        "fps": FPS,
        "total_duration_sec": round(total_dur, 3),
        "total_frames": TOTAL_FRAMES,
        "mouth_svgs": {
            v: f"assets_2d/rig/mouths/mouth_{v}.svg"
            for v in ("X", "A", "B", "C", "D", "E", "F", "shocked")
        },
        "blinks": {
            "Leo": generate_blinks(total_dur, seed=101, offset=1.4),
            "Mia": generate_blinks(total_dur, seed=202, offset=2.3),
        },
        "lines": [
            {
                "id": lw["id"],
                "scene": lw["scene"],
                "speaker": lw["speaker"],
                "emotion": lw["emotion"],
                "gesture_preset": lw["gesture_preset"],
                "global_start_sec": lw["global_start_sec"],
                "global_end_sec": lw["global_end_sec"],
                "start_frame": lw["start_frame"],
                "end_frame": lw["end_frame"],
            }
            for lw in line_windows
        ],
        "viseme_spans": {
            "Leo": leo_spans,
            "Mia": mia_spans,
        },
    }

    out_path = os.path.join(ROOT, "assets_2d", "rig", "viseme_timeline_2d.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    voiced_x_pct = (100.0 * total_voiced_x / max(1, total_voiced))
    changes_per_sec = (len(leo_spans) + len(mia_spans)) / total_dur
    print(f"Saved {out_path} | Leo spans={len(leo_spans)}, Mia spans={len(mia_spans)}, changes/sec={changes_per_sec:.2f}, voiced_X_pct={voiced_x_pct:.2f}%")

    # Diagnostic 1: Scene 1 first 5s RMS vs smoothed viseme
    pcm1 = pcm_cache["audio/scenes_2d/scene_01_kota_polusi.mp3"]
    print("\n=== SCENE 1 FIRST 5.0s: RMS vs ACOUSTIC VISEME ===")
    for f_idx in range(0, 300, 3):
        t = f_idx / FPS
        s0, s1 = max(0, int((t - 0.015) * SR)), min(len(pcm1), int((t + 0.015) * SR))
        rms = float(np.sqrt(np.mean(pcm1[s0:s1] ** 2) + 1e-12)) if s1 > s0 else 0.0
        bar = "#" * int(min(28, rms * 100))
        print(f"t={t:5.2f}s f={f_idx:3d} | Leo={lookup_smoothed(leo_spans, f_idx):7s} | rms={rms:.3f} {bar}")

    # Diagnostic 2: Scene 6 Line 15 -> 16 handoff (f=6780..6890)
    print("\n=== SCENE 6 HANDOFF (f=6780..6890) ===")
    for f_idx in range(6780, 6891, 6):
        t_local = (f_idx - SCENE_START_FRAMES[6]) / FPS
        print(f"f={f_idx} (S6 t={t_local:5.2f}s) | Mia={lookup_smoothed(mia_spans, f_idx):7s} | Leo={lookup_smoothed(leo_spans, f_idx):7s}")


if __name__ == "__main__":
    main()
