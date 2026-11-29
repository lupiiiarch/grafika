"""Build frame-accurate acoustic-driven 60fps lip-sync viseme, blink, and gesture timeline."""

import json
import os
import subprocess
from collections import Counter
import numpy as np

ROOT = r"d:\praktik Grafika Komputer\grafika"
FPS = 60
TOTAL_FRAMES = 7476
SR = 16000
WIN_RMS = 400    # 25ms unwindowed RMS @ 16kHz
WIN_FFT = 512    # 32ms FFT window @ 16kHz
LEAD_SEC = 0.033 # 2-frame (33ms) visual anticipation lead ahead of audio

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


def slice_centered(pcm: np.ndarray, center: int, length: int) -> np.ndarray:
    half = length // 2
    s0 = center - half
    s1 = s0 + length
    n_pcm = len(pcm)
    if s0 >= 0 and s1 <= n_pcm:
        return pcm[s0:s1]
    seg = np.zeros(length, dtype=np.float32)
    src0, src1 = max(0, s0), min(n_pcm, s1)
    if src1 > src0:
        dst0 = src0 - s0
        seg[dst0:dst0 + (src1 - src0)] = pcm[src0:src1]
    return seg


def compute_line_visemes(row: dict, pcm: np.ndarray, f_start: int, f_end: int) -> tuple[list[str], list[bool]]:
    """Compute acoustic-driven per-frame visemes using unwindowed RMS + pre-emphasized FFT formants."""
    n_frames = max(0, f_end - f_start)
    if n_frames == 0:
        return [], []

    ls = row["local_start_sec"]
    hann_pre = np.hanning(WIN_FFT - 1).astype(np.float32)
    freqs = np.fft.rfftfreq(WIN_FFT - 1, 1.0 / SR)
    m_f1 = (freqs >= 350.0) & (freqs < 950.0)
    m_f2 = (freqs >= 950.0) & (freqs < 2600.0)
    m_sib = (freqs >= 3400.0) & (freqs < 7500.0)

    rms = np.zeros(n_frames, dtype=np.float32)
    e_f1 = np.zeros(n_frames, dtype=np.float32)
    e_f2 = np.zeros(n_frames, dtype=np.float32)
    e_sib = np.zeros(n_frames, dtype=np.float32)

    for i in range(n_frames):
        t_local = ls + i / FPS + LEAD_SEC
        center = int(round(t_local * SR))

        # 1) Unwindowed RMS covering [-8ms..+28ms] around current frame so neither onset nor audible tail drops to X
        seg_rms = slice_centered(pcm, int(round((ls + i / FPS + 0.010) * SR)), int(0.036 * SR))
        rms[i] = float(np.sqrt(np.mean(seg_rms ** 2) + 1e-12))

        # 2) Pre-emphasized 32ms FFT so vocal-tract formants generalize across female/male F0
        seg_fft = slice_centered(pcm, center, WIN_FFT)
        pre = seg_fft[1:] - 0.95 * seg_fft[:-1]
        mag2 = np.abs(np.fft.rfft(pre * hann_pre)) ** 2
        e_f1[i] = float(np.sum(mag2[m_f1]))
        e_f2[i] = float(np.sum(mag2[m_f2]))
        e_sib[i] = float(np.sum(mag2[m_sib]))

    voiced_samples = rms[rms > 0.010]
    p95 = float(np.percentile(voiced_samples, 95)) if len(voiced_samples) > 0 else float(np.max(rms))
    open_thresh = max(0.011, 0.055 * p95)
    close_thresh = max(0.008, 0.040 * p95)

    is_open_arr = np.zeros(n_frames, dtype=bool)
    is_open = False
    for i in range(n_frames):
        if not is_open and rms[i] >= open_thresh:
            is_open = True
        elif is_open and rms[i] < close_thresh:
            is_open = False
        is_open_arr[i] = is_open

    is_shocked_line = (
        "shocked" in row.get("character_sprite", "")
        or "syok" in row.get("emotion", "").lower()
        or "kaget" in row.get("emotion", "").lower()
    )

    visemes: list[str] = ["X"] * n_frames
    for i in range(n_frames):
        if not is_open_arr[i]:
            visemes[i] = "X"
            continue

        loc_max = float(np.max(rms[max(0, i - 7):min(n_frames, i + 8)]))
        amp = float(rms[i] / (p95 + 1e-6))
        total_e = e_f1[i] + e_f2[i] + e_sib[i] + 1e-9
        f1_ratio = e_f1[i] / (e_f1[i] + e_f2[i] + 1e-9)

        prev_active_3 = bool(i >= 3 and np.all(is_open_arr[i - 3:i]))
        next_active_3 = bool(i + 3 < n_frames and np.all(is_open_arr[i + 1:i + 4]))

        if (
            rms[i] < 0.35 * loc_max
            and amp < 0.22
            and rms[i] < 0.045
            and prev_active_3
            and next_active_3
        ):
            v = "A"
        elif (e_sib[i] / total_e > 0.34) or amp < 0.24:
            v = "B"
        elif amp >= 0.58:
            if is_shocked_line and amp >= 0.85:
                v = "shocked"
            elif f1_ratio > 0.64:
                v = "E"
            else:
                v = "D"
        elif amp >= 0.30:
            v = "E" if f1_ratio > 0.64 else "C"
        else:
            v = "F" if f1_ratio > 0.66 else "B"

        visemes[i] = v

    return visemes, is_open_arr.tolist()


def smooth_visemes(arr: list[str], voiced_flags: list[bool], min_run: int = 3) -> list[str]:
    """Smooth 1-2 frame chatter without ever collapsing voiced frames/onsets to X."""
    if len(arr) <= min_run:
        return list(arr)
    out = list(arr)

    # Pass 1: fill brief 1-2 frame "X" dips between active speech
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

    # Pass 2: smooth 1-2 frame non-X spikes into neighboring active viseme (prefer open vowels, never overwrite vowels with A or X)
    i = 0
    while i < len(out):
        j = i + 1
        while j < len(out) and out[j] == out[i]:
            j += 1
        if out[i] != "X" and (j - i) < min_run:
            left = out[i - 1] if i > 0 else "X"
            right = out[j] if j < len(out) else "X"
            open_neighbors = [nb for nb in (left, right) if nb not in ("X", "A")]
            if out[i] != "A":
                # Keep an open vowel if only neighboring choices are X or A
                if open_neighbors:
                    rep = open_neighbors[0]
                elif left in ("A",) or right in ("A",):
                    rep = out[i]
                elif any(voiced_flags[i:j]):
                    rep = out[i]
                else:
                    rep = "X"
            else:
                if open_neighbors:
                    rep = open_neighbors[0]
                elif left != "X":
                    rep = left
                elif right != "X":
                    rep = right
                else:
                    rep = out[i] if any(voiced_flags[i:j]) else "X"
            for k in range(i, j):
                out[k] = rep
        i = j

    return out


def compress_spans(arr: list[str], voiced_flags: list[bool]) -> list[dict]:
    arr = smooth_visemes(arr, voiced_flags, min_run=3)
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
    leo_voiced = [False] * TOTAL_FRAMES
    mia_voiced = [False] * TOTAL_FRAMES
    line_windows = []

    for row in dialogue:
        pcm = pcm_cache[row["audio_file"]]
        scene_from = SCENE_START_FRAMES[row["scene"]]
        f_start = scene_from + int(round(row["local_start_sec"] * FPS))
        f_end = min(TOTAL_FRAMES, scene_from + int(round(row["local_end_sec"] * FPS)))

        vis_list, v_flags = compute_line_visemes(row, pcm, f_start, f_end)
        spk = row["speaker"]
        target_v = leo_visemes if spk == "Leo" else mia_visemes
        target_f = leo_voiced if spk == "Leo" else mia_voiced
        for off, f_idx in enumerate(range(f_start, f_end)):
            if 0 <= f_idx < TOTAL_FRAMES:
                target_v[f_idx] = vis_list[off]
                target_f[f_idx] = v_flags[off]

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
            "local_start_sec": row["local_start_sec"],
            "local_end_sec": row["local_end_sec"],
            "audio_file": row["audio_file"],
        })

    leo_spans = compress_spans(leo_visemes, leo_voiced)
    mia_spans = compress_spans(mia_visemes, mia_voiced)

    def lookup(spans: list[dict], f_idx: int) -> str:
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

    # Diagnostic 1: Viseme distribution per speaker
    for name, spans in (("Leo", leo_spans), ("Mia", mia_spans)):
        counts: Counter[str] = Counter()
        for sp in spans:
            counts[sp["viseme"]] += sp["end_frame"] - sp["start_frame"]
        active_tot = sum(v for k, v in counts.items() if k != "X")
        pct_str = ", ".join(f"{k}:{100*counts[k]/max(1,active_tot):.1f}%" for k in ("A", "B", "C", "D", "E", "F", "shocked") if counts[k] > 0)
        print(f"{name}: spans={len(spans)}, active_frames={active_tot}, dist=[{pct_str}]")

    # Diagnostic 2: Audio onset vs first open viseme across ALL 18 lines
    print("\n=== ALL 18 LINES: AUDIO ONSET vs FIRST OPEN VISEME ===")
    for lw in line_windows:
        pcm = pcm_cache[lw["audio_file"]]
        sf = SCENE_START_FRAMES[lw["scene"]]
        ls, le = lw["local_start_sec"], lw["local_end_sec"]
        f0, f1 = lw["start_frame"], lw["end_frame"]
        spans = leo_spans if lw["speaker"] == "Leo" else mia_spans

        first_aud = None
        for t in np.arange(max(0.0, ls - 0.05), le, 0.005):
            a, b = int(t * SR), min(len(pcm), int((t + 0.020) * SR))
            if b > a and float(np.sqrt(np.mean(pcm[a:b] ** 2) + 1e-12)) >= 0.012:
                first_aud = float(t)
                break

        first_vis_f = next((f for f in range(f0, f1) if lookup(spans, f) not in ("X", "A")), None)
        first_vis_code = lookup(spans, first_vis_f) if first_vis_f is not None else "NONE"
        first_vis_t = (first_vis_f - sf) / FPS if first_vis_f is not None else -1.0
        lag_ms = (first_vis_t - first_aud) * 1000.0 if (first_aud is not None and first_vis_f is not None) else 0.0
        print(f"Line #{lw['id']:2d} S{lw['scene']} {lw['speaker']:3s} | aud={first_aud or -1:5.2f}s vis={first_vis_t:5.2f}s ({first_vis_code}) lag={lag_ms:+5.0f}ms")


if __name__ == "__main__":
    main()
