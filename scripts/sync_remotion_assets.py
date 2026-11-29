"""Sync verified 2D assets and JSON timelines into video-2d/public and video-2d/src/data."""

import os
import shutil

ROOT = r"d:\praktik Grafika Komputer\grafika"
SRC_ASSETS = os.path.join(ROOT, "assets_2d")
SRC_AUDIO = os.path.join(ROOT, "audio", "scenes_2d")
VIDEO_DIR = os.path.join(ROOT, "video-2d")
PUB_ASSETS = os.path.join(VIDEO_DIR, "public", "assets_2d")
PUB_AUDIO = os.path.join(VIDEO_DIR, "public", "audio", "scenes_2d")
DATA_DIR = os.path.join(VIDEO_DIR, "src", "data")

SKIP_DIRS = {"_raw"}
SKIP_FILES = {"_preview_check.png", "_rig_test_preview.png", "_hybrid_rig_preview.png"}


def copy_filtered_tree(src: str, dst: str):
    if os.path.exists(dst):
        shutil.rmtree(dst)
    os.makedirs(dst, exist_ok=True)
    count = 0
    for cur_root, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        rel = os.path.relpath(cur_root, src)
        target_dir = dst if rel == "." else os.path.join(dst, rel)
        os.makedirs(target_dir, exist_ok=True)
        for fn in files:
            if fn in SKIP_FILES:
                continue
            shutil.copy2(os.path.join(cur_root, fn), os.path.join(target_dir, fn))
            count += 1
    return count


def main():
    c1 = copy_filtered_tree(SRC_ASSETS, PUB_ASSETS)
    c2 = copy_filtered_tree(SRC_AUDIO, PUB_AUDIO)

    os.makedirs(DATA_DIR, exist_ok=True)
    data_map = {
        os.path.join(SRC_ASSETS, "dialogue_timeline_2d.json"): os.path.join(DATA_DIR, "dialogue.json"),
        os.path.join(SRC_ASSETS, "rig", "viseme_timeline_2d.json"): os.path.join(DATA_DIR, "visemes.json"),
        os.path.join(SRC_ASSETS, "rig", "leo", "rig.json"): os.path.join(DATA_DIR, "leoRig.json"),
        os.path.join(SRC_ASSETS, "rig", "mia", "rig.json"): os.path.join(DATA_DIR, "miaRig.json"),
        os.path.join(SRC_ASSETS, "rig_v3", "leo", "poses.json"): os.path.join(DATA_DIR, "leoPoses.json"),
        os.path.join(SRC_ASSETS, "rig_v3", "mia", "poses.json"): os.path.join(DATA_DIR, "miaPoses.json"),
        os.path.join(SRC_AUDIO, "scene_timestamps.json"): os.path.join(DATA_DIR, "scenes.json"),
    }
    for s, d in data_map.items():
        shutil.copy2(s, d)

    print(f"Synced {c1} assets_2d files, {c2} audio files, and {len(data_map)} JSON data files.")


if __name__ == "__main__":
    main()
