import json

with open("dialogue_timeline.json") as f:
    data = json.load(f)

print("Top-level keys:", list(data.keys()))
tl = data.get("dialogues", data.get("timeline", []))
if tl:
    print("First entry keys:", list(tl[0].keys()))
    for e in tl:
        did = e.get("dialogue_id", e.get("id", "?"))
        scene = e.get("scene", "?")
        spk = e.get("speaker", "?")
        vs = e.get("video_start", 0)
        ve = e.get("video_end", 0)
        fs = e.get("frame_start_24fps", 0)
        fe = e.get("frame_end_24fps", 0)
        print(f"  dlg {did}: scene={scene} spk={spk} vs={vs:.2f} ve={ve:.2f} f24={fs}-{fe}")
print("Duration:", data.get("scheduled_video_duration_sec", "?"))
