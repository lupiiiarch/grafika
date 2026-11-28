"""Analyze leo_full.wav and mia_full.wav with faster-whisper (Indonesian) and parse script."""

import json
import os
import re
import wave
import numpy as np
from scipy.signal import resample_poly
from faster_whisper import WhisperModel


def parse_script(path: str) -> list[dict]:
    """Parse 9 scenes and dialogue lines from storyboard/naskah_video.txt."""
    with open(path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    items = []
    current_scene = None
    dlg_idx = 0

    for line in lines:
        if not line.startswith("|"):
            continue
        if "Scene &" in line or ":---" in line:
            continue
        parts = [p.strip() for p in line.split("|")[1:-1]]
        if len(parts) < 5:
            continue

        sc_col, spk_col, dlg_col, act_col, txt_col = parts[:5]
        m_sc = re.search(r"Scene\s+(\d+)", sc_col)
        if m_sc:
            current_scene = int(m_sc.group(1))

        m_time = re.search(r"`(\d{2}:\d{2})[–-](\d{2}:\d{2})`", sc_col)
        time_start = m_time.group(1) if m_time else ""
        time_end = m_time.group(2) if m_time else ""

        m_spk = re.search(r"\*\*(Leo|Mia)\*\*", spk_col)
        if not m_spk:
            continue

        dlg_idx += 1
        speaker = m_spk.group(1)
        tag = "ASLI" if "[ASLI]" in spk_col else ("BARU" if "[BARU]" in spk_col else "")
        dialogue = dlg_col.strip().strip('*').strip('"').strip()

        items.append({
            "index": dlg_idx,
            "scene": current_scene,
            "script_time_start": time_start,
            "script_time_end": time_end,
            "speaker": speaker,
            "tag": tag,
            "text": dialogue,
        })

    return items


def load_wav_16k(wav_path: str) -> tuple[np.ndarray, float]:
    """Load mono 16-bit WAV and resample to 16000 Hz float32 for Whisper."""
    with wave.open(wav_path, "rb") as w:
        sr = w.getframerate()
        nf = w.getnframes()
        raw = w.readframes(nf)
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    duration = nf / sr
    if sr != 16000:
        from math import gcd
        g = gcd(16000, sr)
        audio = resample_poly(audio, 16000 // g, sr // g).astype(np.float32)
    return audio, duration


def transcribe_audio(model: WhisperModel, wav_path: str) -> dict:
    """Transcribe WAV file with word-level timestamps in Indonesian."""
    audio_16k, orig_duration = load_wav_16k(wav_path)
    segments_gen, info = model.transcribe(
        audio_16k,
        language="id",
        word_timestamps=True,
        vad_filter=False,
        beam_size=5,
    )
    segments = []
    for seg in segments_gen:
        words = []
        if seg.words:
            for w in seg.words:
                words.append({
                    "word": w.word.strip(),
                    "start": round(w.start, 3),
                    "end": round(w.end, 3),
                    "probability": round(w.probability, 3),
                })
        segments.append({
            "id": seg.id,
            "start": round(seg.start, 3),
            "end": round(seg.end, 3),
            "text": seg.text.strip(),
            "words": words,
        })
    return {
        "file": wav_path,
        "duration": round(info.duration, 3),
        "language": info.language,
        "segments": segments,
    }


def main():
    script_items = parse_script("storyboard/naskah_video.txt")
    leo_lines = [x for x in script_items if x["speaker"] == "Leo"]
    mia_lines = [x for x in script_items if x["speaker"] == "Mia"]
    print(f"Parsed script: {len(script_items)} dialogues (Leo={len(leo_lines)}, Mia={len(mia_lines)})")

    os.makedirs("reports", exist_ok=True)
    with open("reports/parsed_script.json", "w", encoding="utf-8") as f:
        json.dump(script_items, f, ensure_ascii=False, indent=2)

    print("Loading faster-whisper 'small' model...")
    model = WhisperModel("small", device="cpu", compute_type="int8")

    print("Transcribing leo_full.wav...")
    leo_tr = transcribe_audio(model, "audio/original/leo_full.wav")
    print(f"  Leo segments: {len(leo_tr['segments'])}, duration: {leo_tr['duration']}s")

    print("Transcribing mia_full.wav...")
    mia_tr = transcribe_audio(model, "audio/original/mia_full.wav")
    print(f"  Mia segments: {len(mia_tr['segments'])}, duration: {mia_tr['duration']}s")

    out = {"leo": leo_tr, "mia": mia_tr}
    with open("reports/whisper_raw_transcript.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("Saved reports/whisper_raw_transcript.json")


if __name__ == "__main__":
    main()

