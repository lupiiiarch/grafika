"""Deep audit of all 4 character .blend files: objects, armature, shape keys, materials, bounding boxes."""
import bpy, json, os

chars = ["leo_bumi", "leo_astronaut", "mia_bumi", "mia_astronaut"]
results = {}

for char in chars:
    path = os.path.abspath(f"assets/models/{char}.blend")
    bpy.ops.wm.open_mainfile(filepath=path)

    info = {"file": path, "file_size_kb": round(os.path.getsize(path)/1024,1), "objects": {}, "armature": {}, "shape_keys": {}, "materials": {}, "issues": []}

    for obj in bpy.data.objects:
        bb = obj.bound_box
        bb_min = [min(bb[i][a] for i in range(8)) for a in range(3)]
        bb_max = [max(bb[i][a] for i in range(8)) for a in range(3)]
        entry = {"type": obj.type, "bb_min": [round(x,4) for x in bb_min], "bb_max": [round(x,4) for x in bb_max]}
        if obj.type == "MESH":
            entry["verts"] = len(obj.data.vertices)
            entry["faces"] = len(obj.data.polygons)
            entry["materials"] = [m.name if m else "NONE" for m in obj.data.materials]
        info["objects"][obj.name] = entry

    # Armature check
    for obj in bpy.data.objects:
        if obj.type == "ARMATURE":
            bones = [b.name for b in obj.data.bones]
            info["armature"] = {"name": obj.name, "bone_count": len(bones), "bones": bones}
            # Verify key bones exist
            required = ["Root","Pelvis","Spine","Chest","Neck","Head",
                        "UpperArm.L","UpperArm.R","Forearm.L","Forearm.R",
                        "Hand.L","Hand.R","Thigh.L","Thigh.R","Shin.L","Shin.R","Foot.L","Foot.R"]
            missing = [b for b in required if b not in bones]
            if missing:
                info["issues"].append(f"ARMATURE: Missing bones: {missing}")
            break
    if not info["armature"]:
        info["issues"].append("ARMATURE: No armature found!")

    # Shape keys check
    for obj in bpy.data.objects:
        if obj.type == "MESH" and obj.data.shape_keys:
            sk_names = [k.name for k in obj.data.shape_keys.key_blocks]
            sk_values = {k.name: round(k.value,3) for k in obj.data.shape_keys.key_blocks}
            info["shape_keys"][obj.name] = {"count": len(sk_names), "keys": sk_names, "values": sk_values}
            # Check all non-Basis keys default to 0.0
            bad_vals = {k: v for k, v in sk_values.items() if k != "Basis" and abs(v) > 0.001}
            if bad_vals:
                info["issues"].append(f"SHAPE_KEYS on {obj.name}: Non-zero default values: {bad_vals}")
            # Required lip-sync visemes
            required_sk = ["Basis","viseme_X","viseme_A","viseme_B","viseme_C","viseme_D",
                           "viseme_E","viseme_F","viseme_G","viseme_H","smile","surprised","blink_L","blink_R"]
            missing_sk = [k for k in required_sk if k not in sk_names]
            if missing_sk:
                info["issues"].append(f"SHAPE_KEYS on {obj.name}: Missing keys: {missing_sk}")

    # Materials check
    for mat in bpy.data.materials:
        alpha = "N/A"
        trans = "N/A"
        rough = "N/A"
        if mat.use_nodes:
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                alpha = round(bsdf.inputs["Alpha"].default_value, 3) if "Alpha" in bsdf.inputs else "N/A"
                trans_inp = bsdf.inputs.get("Transmission Weight") or bsdf.inputs.get("Transmission")
                trans = round(trans_inp.default_value, 3) if trans_inp else "N/A"
                rough = round(bsdf.inputs["Roughness"].default_value, 3) if "Roughness" in bsdf.inputs else "N/A"
        info["materials"][mat.name] = {"alpha": alpha, "transmission": trans, "roughness": rough, "blend_method": getattr(mat, "blend_method", "N/A")}

    # Visor check
    visor_mat = bpy.data.materials.get("Helmet_Visor")
    if "Astronaut" in char or "astronaut" in char:
        if visor_mat:
            bsdf = visor_mat.node_tree.nodes.get("Principled BSDF")
            alpha_v = bsdf.inputs["Alpha"].default_value if "Alpha" in bsdf.inputs else 1.0
            if alpha_v > 0.5:
                info["issues"].append(f"VISOR: alpha={round(alpha_v,3)} too opaque (should be < 0.5)")
        else:
            info["issues"].append("VISOR: Helmet_Visor material not found!")

    # Armature modifier check on meshes
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            has_arm_mod = any(m.type == "ARMATURE" for m in obj.modifiers)
            if not has_arm_mod:
                info["issues"].append(f"MODIFIER: {obj.name} has no Armature modifier")

    results[char] = info
    print(f"{char}: {len(info['issues'])} issues")

with open("reports/audit_raw.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print("AUDIT COMPLETE — saved reports/audit_raw.json")

