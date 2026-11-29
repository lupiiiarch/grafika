"""Verify all 2D assets (including puppet rigs & visemes) and generate assets_2d/manifest.json."""

import json
import os
import subprocess
from PIL import Image

ROOT = r"d:\praktik Grafika Komputer\grafika"
ASSETS_2D = os.path.join(ROOT, "assets_2d")


def probe_duration(path: str) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", path],
        text=True,
    ).strip()
    return round(float(out), 3)


def inspect_images(rel_dir: str, exts=(".png",)) -> list[dict]:
    full_dir = os.path.join(ROOT, rel_dir)
    items = []
    for fn in sorted(os.listdir(full_dir)):
        if not fn.lower().endswith(exts):
            continue
        p = os.path.join(full_dir, fn)
        with Image.open(p) as im:
            items.append({
                "path": f"{rel_dir}/{fn}".replace("\\", "/"),
                "width": im.width,
                "height": im.height,
                "mode": im.mode,
            })
    return items


def inspect_svgs(rel_dir: str) -> list[dict]:
    full_dir = os.path.join(ROOT, rel_dir)
    return [
        {"path": f"{rel_dir}/{fn}".replace("\\", "/")}
        for fn in sorted(os.listdir(full_dir))
        if fn.lower().endswith(".svg")
    ]


def inspect_audio(rel_dir: str) -> list[dict]:
    full_dir = os.path.join(ROOT, rel_dir)
    items = []
    for fn in sorted(os.listdir(full_dir)):
        if not fn.lower().endswith(".mp3"):
            continue
        p = os.path.join(full_dir, fn)
        items.append({
            "path": f"{rel_dir}/{fn}".replace("\\", "/"),
            "duration_sec": probe_duration(p),
        })
    return items


def verify_rig(char_name: str) -> dict:
    rig_rel = f"assets_2d/rig/{char_name}/rig.json"
    rig_abs = os.path.join(ROOT, rig_rel.replace("/", os.sep))
    with open(rig_abs, "r", encoding="utf-8") as f:
        rig = json.load(f)
    for k in ("full_apose", "head_mouthless"):
        p = os.path.join(ROOT, rig[k].replace("/", os.sep))
        if not os.path.isfile(p):
            raise FileNotFoundError(f"Missing rig file: {p}")
    for part_name, pinfo in rig["parts"].items():
        p = os.path.join(ROOT, pinfo["file"].replace("/", os.sep))
        if not os.path.isfile(p):
            raise FileNotFoundError(f"Missing rig part {part_name}: {p}")
    return {
        "rig_json": rig_rel,
        "canvas": rig["canvas"],
        "parts": inspect_images(f"assets_2d/rig/{char_name}"),
    }


def main():
    timeline_path = os.path.join(ASSETS_2D, "dialogue_timeline_2d.json")
    with open(timeline_path, "r", encoding="utf-8") as f:
        timeline = json.load(f)

    missing = []
    for row in timeline:
        for key in ("audio_file", "character_sprite", "sfx_cue"):
            val = row.get(key)
            if val:
                full = os.path.join(ROOT, val.replace("/", os.sep))
                if not os.path.isfile(full):
                    missing.append((row["id"], key, val))
    if missing:
        raise FileNotFoundError(f"Missing assets referenced in timeline: {missing}")

    viseme_path = os.path.join(ASSETS_2D, "rig", "viseme_timeline_2d.json")
    with open(viseme_path, "r", encoding="utf-8") as f:
        viseme_data = json.load(f)
    for v_key, v_rel in viseme_data["mouth_svgs"].items():
        if not os.path.isfile(os.path.join(ROOT, v_rel.replace("/", os.sep))):
            raise FileNotFoundError(f"Missing mouth SVG for {v_key}: {v_rel}")

    scene_audio = inspect_audio("audio/scenes_2d")
    total_voice_sec = round(sum(x["duration_sec"] for x in scene_audio), 3)

    manifest = {
        "project": "Kenapa Cuma Bumi yang Bisa Dihuni? (2D Pusat Kota & Browser)",
        "resolution": {"width": 1920, "height": 1080, "fps": 60},
        "total_duration_sec": total_voice_sec,
        "total_frames_at_60fps": int(round(total_voice_sec * 60)),
        "characters_expressions": inspect_images("assets_2d/characters"),
        "puppet_rigs": {
            "leo": verify_rig("leo"),
            "mia": verify_rig("mia"),
            "mouth_svgs": inspect_svgs("assets_2d/rig/mouths"),
            "viseme_timeline_file": "assets_2d/rig/viseme_timeline_2d.json",
        },
        "backgrounds": inspect_images("assets_2d/backgrounds"),
        "planets": inspect_images("assets_2d/planets"),
        "svg": inspect_svgs("assets_2d/svg"),
        "sfx": inspect_audio("assets_2d/sfx"),
        "bgm": inspect_audio("assets_2d/bgm"),
        "voice_scenes": scene_audio,
        "scene_timestamps_file": "audio/scenes_2d/scene_timestamps.json",
        "dialogue_timeline_file": "assets_2d/dialogue_timeline_2d.json",
    }

    out_path = os.path.join(ASSETS_2D, "manifest.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print(f"Saved {out_path} | total_voice_sec={total_voice_sec}s | frames@60fps={manifest['total_frames_at_60fps']}")


if __name__ == "__main__":
    main()
