"""Refine dialogue boundaries using waveform RMS energy, export WAV segments per scene,
and generate dialogue_timeline.json, viseme_timeline.json, and dialogue_alignment_report.txt.
"""

import json
import os
import re
import wave
import numpy as np


# Indonesian grapheme/phoneme -> standard Rhubarb/Preston Blair viseme set:
# X = rest/silence, A = closed (M,B,P), B = slightly open consonants (K,S,T,D,N,R,Z,C,J,G,H,Y),
# C = open-mid (E,I), D = wide open (A), E = rounded mid (O), F = puckered (U,W),
# G = labiodental (F,V), H = L
def word_to_visemes(word: str, start: float, end: float) -> list[dict]:
    """Convert an Indonesian word and its [start, end] span into timed viseme events."""
    clean = re.sub(r"[^a-zA-Z]", "", word.lower())
    if not clean:
        return []

    seq = []
    i = 0
    while i < len(clean):
        ch = clean[i]
        dig = clean[i:i+2]
        if dig in ("ng", "ny", "sy", "kh"):
            seq.append("B")
            i += 2
            continue
        if ch in ("m", "b", "p"):
            v = "A"
        elif ch in ("e",):
            v = "C"
        elif ch in ("i",):
            v = "C"
        elif ch in ("a",):
            v = "D"
        elif ch in ("o",):
            v = "E"
        elif ch in ("u", "w"):
            v = "F"
        elif ch in ("f", "v"):
            v = "G"
        elif ch in ("l",):
            v = "H"
        else:
            v = "B"
        # Collapse consecutive identical visemes
        if not seq or seq[-1] != v:
            seq.append(v)
        i += 1

    if not seq:
        return []

    dur = max(0.02, end - start)
    step = dur / len(seq)
    events = []
    for idx, v in enumerate(seq):
        events.append({
            "viseme": v,
            "start": round(start + idx * step, 3),
            "end": round(start + (idx + 1) * step, 3),
        })
    return events


def load_wav_mono(path: str) -> tuple[np.ndarray, int, int, int]:
    with wave.open(path, "rb") as w:
        ch = w.getnchannels()
        sw = w.getsampwidth()
        sr = w.getframerate()
        nf = w.getnframes()
        raw = w.readframes(nf)
    samples = np.frombuffer(raw, dtype=np.int16)
    return samples, sr, ch, sw


def rms_db_at(samples: np.ndarray, sr: int, t: float, win_ms: float = 20.0) -> float:
    idx = int(t * sr)
    half = int((win_ms / 1000.0) * sr / 2)
    s = max(0, idx - half)
    e = min(len(samples), idx + half)
    if e <= s:
        return -96.0
    seg = samples[s:e].astype(np.float32) / 32768.0
    rms = np.sqrt(np.mean(seg ** 2) + 1e-12)
    return float(20.0 * np.log10(rms + 1e-12))


def find_quietest_time(samples: np.ndarray, sr: int, t_start: float, t_end: float, step_s: float = 0.005) -> tuple[float, float]:
    """Return (best_time, min_db) in [t_start, t_end]."""
    if t_end <= t_start:
        return t_start, rms_db_at(samples, sr, t_start)
    ts = np.arange(t_start, t_end + 1e-6, step_s)
    dbs = [rms_db_at(samples, sr, float(t)) for t in ts]
    best_i = int(np.argmin(dbs))
    return float(ts[best_i]), float(dbs[best_i])


def refine_speaker_boundaries(items: list[dict], samples: np.ndarray, sr: int) -> list[dict]:
    """Refine start/end timestamps using waveform energy valleys so no word is clipped."""
    total_dur = len(samples) / sr
    n = len(items)
    refined = []

    for i, item in enumerate(items):
        raw_s = item["raw_start"]
        raw_e = item["raw_end"]

        # Search for quietest point slightly before raw_start
        prev_end = refined[-1]["source_end"] if i > 0 else 0.0
        s_lo = max(prev_end, raw_s - 0.35)
        s_hi = min(raw_s + 0.03, raw_e - 0.05)
        if i == 0:
            s_lo = max(0.0, raw_s - 0.05)
        best_s, s_db = find_quietest_time(samples, sr, s_lo, max(s_lo, s_hi))

        # Search for quietest point slightly after raw_end, bounded by next item's raw_start
        if i < n - 1:
            next_raw_s = items[i + 1]["raw_start"]
            if next_raw_s - raw_e < 0.25:
                # Tight gap: pick the quietest valley between raw_end - 0.05 and next_raw_s + 0.05
                e_lo = max(best_s + 0.1, raw_e - 0.06)
                e_hi = min(total_dur, next_raw_s + 0.04)
                best_e, e_db = find_quietest_time(samples, sr, e_lo, max(e_lo, e_hi))
            else:
                e_lo = max(best_s + 0.1, raw_e - 0.02)
                e_hi = min(total_dur, raw_e + 0.65, next_raw_s - 0.04)
                best_e, e_db = find_quietest_time(samples, sr, e_lo, max(e_lo, e_hi))
        else:
            e_lo = max(best_s + 0.1, raw_e - 0.02)
            e_hi = min(total_dur, raw_e + 0.65)
            best_e, e_db = find_quietest_time(samples, sr, e_lo, max(e_lo, e_hi))

        refined.append({
            **item,
            "source_start": round(best_s, 3),
            "source_end": round(best_e, 3),
            "duration": round(best_e - best_s, 3),
            "start_cut_db": round(s_db, 1),
            "end_cut_db": round(e_db, 1),
        })

    return refined


def export_wav_segment(samples: np.ndarray, sr: int, ch: int, sw: int, start_s: float, end_s: float, out_path: str):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    i0 = max(0, int(round(start_s * sr)))
    i1 = min(len(samples), int(round(end_s * sr)))
    with wave.open(out_path, "wb") as w:
        w.setnchannels(ch)
        w.setsampwidth(sw)
        w.setframerate(sr)
        w.writeframes(samples[i0:i1].tobytes())


def main():
    with open("reports/aligned_preview.json", encoding="utf-8") as f:
        aligned = json.load(f)

    leo_samples, leo_sr, leo_ch, leo_sw = load_wav_mono("audio/original/leo_full.wav")
    mia_samples, mia_sr, mia_ch, mia_sw = load_wav_mono("audio/original/mia_full.wav")

    leo_ref = refine_speaker_boundaries(aligned["leo"], leo_samples, leo_sr)
    mia_ref = refine_speaker_boundaries(aligned["mia"], mia_samples, mia_sr)

    # Combine and sort by script index (1..44)
    all_items = sorted(leo_ref + mia_ref, key=lambda x: x["index"])

    # Export WAV segments into audio/segments/scene_01/ .. scene_09/
    for sc in range(1, 10):
        os.makedirs(f"audio/segments/scene_{sc:02d}", exist_ok=True)

    for item in all_items:
        sc = item["scene"]
        spk = item["speaker"].lower()
        fname = f"s{sc:02d}_{item['index']:02d}_{spk}.wav"
        rel_path = f"audio/segments/scene_{sc:02d}/{fname}"
        if item["speaker"] == "Leo":
            export_wav_segment(leo_samples, leo_sr, leo_ch, leo_sw, item["source_start"], item["source_end"], rel_path)
        else:
            export_wav_segment(mia_samples, mia_sr, mia_ch, mia_sw, item["source_start"], item["source_end"], rel_path)
        item["segment_file"] = rel_path

    # Compute sequential video timeline (fitting comfortably within 300.0s / 5 minutes)
    total_speech_dur = sum(x["duration"] for x in all_items)
    intro_pad = 1.5  # Scene 1 intro zoom-in (00:00 - 00:01.5)
    outro_pad = 2.0  # Final wave/hold at end
    available_gap_budget = max(0.0, 300.0 - total_speech_dur - intro_pad - outro_pad)
    # Distribute gaps: slightly larger between scenes, smaller within scenes
    n_gaps = len(all_items) - 1
    scene_changes = sum(1 for i in range(n_gaps) if all_items[i]["scene"] != all_items[i+1]["scene"])
    within_gaps = n_gaps - scene_changes
    # Weight scene transition gaps 2.2x within-scene gaps
    unit_gap = available_gap_budget / (within_gaps + 2.2 * scene_changes) if n_gaps > 0 else 0.0
    within_gap = min(0.45, round(unit_gap, 3))
    scene_gap = min(1.0, round(unit_gap * 2.2, 3))

    cursor_t = intro_pad
    dialogue_timeline = []
    viseme_timeline = []

    for i, item in enumerate(all_items):
        v_start = round(cursor_t, 3)
        v_end = round(v_start + item["duration"], 3)

        # Build word timestamps relative to segment & video timeline
        words_out = []
        visemes_seg = []
        for w in item.get("words", []):
            rel_s = round(max(0.0, w["start"] - item["source_start"]), 3)
            rel_e = round(min(item["duration"], max(rel_s + 0.02, w["end"] - item["source_start"])), 3)
            words_out.append({
                "word": w["raw"],
                "source_start": w["start"],
                "source_end": w["end"],
                "segment_start": rel_s,
                "segment_end": rel_e,
                "video_start": round(v_start + rel_s, 3),
                "video_end": round(v_start + rel_e, 3),
                "probability": w["prob"],
            })
            visemes_seg.extend(word_to_visemes(w["raw"], rel_s, rel_e))

        dialogue_timeline.append({
            "index": item["index"],
            "scene": item["scene"],
            "speaker": item["speaker"],
            "tag": item["tag"],
            "text": item["text"],
            "asr_text": item["asr_text"],
            "match_score": item["match_score"],
            "segment_file": item["segment_file"],
            "source_file": f"audio/original/{item['speaker'].lower()}_full.wav",
            "source_start": item["source_start"],
            "source_end": item["source_end"],
            "duration": item["duration"],
            "video_start": v_start,
            "video_end": v_end,
            "start_frame_24fps": int(round(v_start * 24)),
            "end_frame_24fps": int(round(v_end * 24)),
            "start_frame_30fps": int(round(v_start * 30)),
            "end_frame_30fps": int(round(v_end * 30)),
            "start_cut_db": item["start_cut_db"],
            "end_cut_db": item["end_cut_db"],
            "words": words_out,
        })

        viseme_timeline.append({
            "index": item["index"],
            "scene": item["scene"],
            "speaker": item["speaker"],
            "segment_file": item["segment_file"],
            "video_start": v_start,
            "video_end": v_end,
            "visemes": [
                {
                    "viseme": v["viseme"],
                    "segment_start": v["start"],
                    "segment_end": v["end"],
                    "video_start": round(v_start + v["start"], 3),
                    "video_end": round(v_start + v["end"], 3),
                }
                for v in visemes_seg
            ],
        })

        if i < n_gaps:
            gap = scene_gap if all_items[i]["scene"] != all_items[i+1]["scene"] else within_gap
            cursor_t = v_end + gap
        else:
            cursor_t = v_end

    total_video_dur = round(cursor_t + outro_pad, 3)

    timeline_doc = {
        "project": "FUN FACT TATA SURYA!",
        "target_duration_sec": 300.0,
        "actual_speech_sum_sec": round(total_speech_dur, 3),
        "scheduled_video_duration_sec": total_video_dur,
        "total_dialogues": len(dialogue_timeline),
        "audio_format": {
            "sample_rate": 24000,
            "channels": 1,
            "bit_depth": 16,
            "encoding": "PCM_S16LE",
        },
        "dialogues": dialogue_timeline,
    }

    with open("dialogue_timeline.json", "w", encoding="utf-8") as f:
        json.dump(timeline_doc, f, ensure_ascii=False, indent=2)

    with open("viseme_timeline.json", "w", encoding="utf-8") as f:
        json.dump({
            "project": "FUN FACT TATA SURYA!",
            "viseme_legend": {
                "X": "Rest / Silence",
                "A": "Closed lips (M, B, P)",
                "B": "Slightly open consonants (K, S, T, D, N, R, G, H, J, C, Y, Z, NG, NY)",
                "C": "Open-mid vowels (E, I)",
                "D": "Wide open vowel (A)",
                "E": "Rounded mid vowel (O)",
                "F": "Puckered / rounded (U, W)",
                "G": "Labiodental (F, V)",
                "H": "Alveolar lateral (L)",
            },
            "dialogues": viseme_timeline,
        }, f, ensure_ascii=False, indent=2)

    # Write human-readable dialogue_alignment_report.txt
    lines = [
        "================================================================================",
        "LAPORAN SEGMENTASI & PENYELARASAN AUDIO - FUN FACT TATA SURYA!",
        "================================================================================",
        f"Sumber Audio 1       : audio/original/leo_full.wav (24000 Hz, 16-bit Mono, 179.92s)",
        f"Sumber Audio 2       : audio/original/mia_full.wav (24000 Hz, 16-bit Mono, 189.08s)",
        f"Metode Alignment     : faster-whisper (small, language='id', word_timestamps=True)",
        f"                       + Refinasi batas berbasis energi RMS waveform",
        f"Total Dialog         : {len(dialogue_timeline)} / 44 (Leo: 22, Mia: 22)",
        f"Total Durasi Ucapan  : {total_speech_dur:.2f} detik ({total_speech_dur/60:.2f} menit)",
        f"Durasi Timeline Video: {total_video_dur:.2f} detik (target 300.00 detik / 5 menit)",
        f"Skor Kecocokan Min   : {min(x['match_score'] for x in dialogue_timeline):.3f}",
        f"Skor Kecocokan Rata2 : {sum(x['match_score'] for x in dialogue_timeline)/len(dialogue_timeline):.3f}",
        "",
        "--------------------------------------------------------------------------------",
        "DETAIL PEMETAAN PER DIALOG (SCENE 1 - SCENE 9)",
        "--------------------------------------------------------------------------------",
    ]
    for d in dialogue_timeline:
        lines.append(
            f"[#{d['index']:02d}] Scene {d['scene']:02d} | {d['speaker']:3s} ({d['tag']}) | "
            f"Src: {d['source_start']:6.2f}s-{d['source_end']:6.2f}s ({d['duration']:5.2f}s) | "
            f"Vid: {d['video_start']:6.2f}s-{d['video_end']:6.2f}s | "
            f"Score: {d['match_score']:.2f} | Cut dB: ({d['start_cut_db']}, {d['end_cut_db']})"
        )
        lines.append(f"      File : {d['segment_file']}")
        lines.append(f"      Teks : {d['text']}")
        lines.append(f"      ASR  : {d['asr_text']}")
        lines.append("")

    with open("dialogue_alignment_report.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"Exported {len(dialogue_timeline)} segments across 9 scene folders.")
    print(f"Total speech duration: {total_speech_dur:.2f}s | Scheduled video duration: {total_video_dur:.2f}s")
    print(f"Min match score: {min(x['match_score'] for x in dialogue_timeline):.3f}")
    print(f"Max cut dB: start={max(x['start_cut_db'] for x in dialogue_timeline)}, end={max(x['end_cut_db'] for x in dialogue_timeline)}")


if __name__ == "__main__":
    main()
