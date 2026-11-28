"""Align Whisper word-level transcription to the 44 script lines and verify accuracy."""

import difflib
import json
import re
import wave
import numpy as np


def normalize_words(text: str) -> list[str]:
    """Normalize Indonesian text into lowercase alphanumeric tokens."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return [w for w in text.split() if w]


def align_speaker_lines(script_lines: list[dict], whisper_data: dict) -> list[dict]:
    """Align a speaker's ordered script lines to their Whisper word stream."""
    all_words = []
    for seg in whisper_data["segments"]:
        for w in seg["words"]:
            norm = normalize_words(w["word"])
            for tok in norm:
                all_words.append({
                    "tok": tok,
                    "raw": w["word"],
                    "start": w["start"],
                    "end": w["end"],
                    "prob": w["probability"],
                })

    results = []
    cursor = 0
    n_words = len(all_words)

    for idx, item in enumerate(script_lines):
        target_toks = normalize_words(item["text"])
        n_t = len(target_toks)
        if cursor >= n_words:
            results.append({**item, "error": "EOF"})
            continue

        # Estimate remaining lines to bound search window
        rem_lines = len(script_lines) - idx
        # Expected tokens per line ~ 12-20; allow generous lookahead
        max_look = min(n_words, cursor + max(n_t * 3 + 25, 60))

        # Find best start within [cursor, cursor + 15]
        best_score = -1.0
        best_span = (cursor, min(n_words, cursor + n_t))

        target_str = " ".join(target_toks)

        for s in range(cursor, min(n_words, cursor + 18)):
            # Try lengths around n_t
            min_len = max(1, int(n_t * 0.5))
            max_len = min(max_look - s, int(n_t * 1.6) + 6)
            for length in range(min_len, max_len + 1):
                e = s + length
                cand_str = " ".join(w["tok"] for w in all_words[s:e])
                ratio = difflib.SequenceMatcher(None, target_str, cand_str).ratio()
                # Small penalty for skipping words at start
                skip_pen = (s - cursor) * 0.012
                score = ratio - skip_pen
                if score > best_score:
                    best_score = score
                    best_span = (s, e)

        s_idx, e_idx = best_span
        matched_words = all_words[s_idx:e_idx]
        start_t = matched_words[0]["start"]
        end_t = matched_words[-1]["end"]
        asr_text = " ".join(w["raw"] for w in matched_words)

        results.append({
            **item,
            "raw_start": start_t,
            "raw_end": end_t,
            "duration": round(end_t - start_t, 3),
            "match_score": round(best_score, 3),
            "asr_text": asr_text,
            "words": matched_words,
        })
        cursor = e_idx

    return results


def main():
    with open("reports/parsed_script.json", encoding="utf-8") as f:
        script = json.load(f)
    with open("reports/whisper_raw_transcript.json", encoding="utf-8") as f:
        tr = json.load(f)

    leo_script = [x for x in script if x["speaker"] == "Leo"]
    mia_script = [x for x in script if x["speaker"] == "Mia"]

    leo_aligned = align_speaker_lines(leo_script, tr["leo"])
    mia_aligned = align_speaker_lines(mia_script, tr["mia"])

    print("=== LEO ALIGNMENT (22 lines) ===")
    for r in leo_aligned:
        print(
            f"S{r['scene']:02d} #{r['index']:02d} [{r.get('raw_start',0):6.2f}-{r.get('raw_end',0):6.2f}] "
            f"score={r.get('match_score',0):.2f} | {r['text'][:42]} || ASR: {r.get('asr_text','')[:42]}"
        )

    print("\n=== MIA ALIGNMENT (22 lines) ===")
    for r in mia_aligned:
        print(
            f"S{r['scene']:02d} #{r['index']:02d} [{r.get('raw_start',0):6.2f}-{r.get('raw_end',0):6.2f}] "
            f"score={r.get('match_score',0):.2f} | {r['text'][:42]} || ASR: {r.get('asr_text','')[:42]}"
        )

    with open("reports/aligned_preview.json", "w", encoding="utf-8") as f:
        json.dump({"leo": leo_aligned, "mia": mia_aligned}, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()

