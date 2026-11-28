"""Build stylized 3D rigged character models for Leo and Mia (Bumi & Astronaut)
in Blender 5.3+ based on assets/characters/*.png model sheets.

Run via:
    D:\blender.exe --background --python scripts/build_characters.py
"""

import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix


# ---------------------------------------------------------------------------
# Material helpers
# ---------------------------------------------------------------------------
def make_mat(name: str, color: tuple, roughness: float = 0.55,
             metallic: float = 0.0, alpha: float = 1.0,
             transmission: float = 0.0, ior: float = 1.45,
             subsurface: float = 0.0) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color[:3], 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = ior
    if "Subsurface Weight" in bsdf.inputs and subsurface > 0:
        bsdf.inputs["Subsurface Weight"].default_value = subsurface
    if alpha < 1.0 or transmission > 0.0:
        mat.blend_method = "BLEND" if hasattr(mat, "blend_method") else "OPAQUE"
    return mat


def get_palette() -> dict[str, bpy.types.Material]:
    return {
        "skin": make_mat("Skin", (0.90, 0.64, 0.48), roughness=0.52, subsurface=0.10),
        "cheek": make_mat("Cheek", (0.94, 0.56, 0.48), roughness=0.6),
        "hair": make_mat("Hair_Brown", (0.20, 0.11, 0.06), roughness=0.48),
        "sclera": make_mat("Eye_Sclera", (0.98, 0.98, 0.99), roughness=0.18),
        "iris": make_mat("Eye_Iris", (0.28, 0.15, 0.06), roughness=0.15),
        "pupil": make_mat("Eye_Pupil", (0.02, 0.02, 0.02), roughness=0.08),
        "highlight": make_mat("Eye_Highlight", (1.0, 1.0, 1.0), roughness=0.05),
        "mouth_in": make_mat("Mouth_Inside", (0.35, 0.07, 0.09), roughness=0.6),
        "lip": make_mat("Lip", (0.85, 0.48, 0.42), roughness=0.45),
        "teeth": make_mat("Teeth", (0.97, 0.97, 0.95), roughness=0.25),
        "blue_leo": make_mat("Leo_Blue", (0.16, 0.45, 0.78), roughness=0.62),
        "blue_mia": make_mat("Mia_SkyBlue", (0.36, 0.68, 0.88), roughness=0.62),
        "yellow": make_mat("Yellow_Shorts", (0.95, 0.73, 0.16), roughness=0.60),
        "coral": make_mat("Coral_Red", (0.90, 0.30, 0.22), roughness=0.52),
        "white": make_mat("White_Fabric", (0.95, 0.95, 0.94), roughness=0.55),
        "suit_white": make_mat("Suit_White", (0.94, 0.93, 0.90), roughness=0.42),
        "suit_blue": make_mat("Suit_Blue", (0.22, 0.52, 0.80), roughness=0.38),
        "suit_orange": make_mat("Suit_Orange", (0.92, 0.42, 0.22), roughness=0.40),
        "suit_yellow": make_mat("Suit_Yellow", (0.95, 0.72, 0.18), roughness=0.40),
        "glove_brown": make_mat("Glove_Brown", (0.36, 0.28, 0.24), roughness=0.68),
        "dark": make_mat("Dark_Trim", (0.12, 0.14, 0.18), roughness=0.45),
        "visor": make_mat("Helmet_Visor", (0.78, 0.92, 1.0), roughness=0.05,
                          alpha=0.14, transmission=0.0, ior=1.45),
    }


# ---------------------------------------------------------------------------
# Mesh primitive builders (with auto vertex-group tagging)
# ---------------------------------------------------------------------------
def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def create_mesh_obj(name: str, bm: bmesh.types.BMesh, mat: bpy.types.Material,
                    vgroup: str | None = None, smooth: bool = True) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    if mat:
        obj.data.materials.append(mat)
    if vgroup:
        vg = obj.vertex_groups.new(name=vgroup)
        vg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
    if smooth:
        for p in obj.data.polygons:
            p.use_smooth = True
    return obj


def add_uv_sphere(name: str, loc: tuple, scale: tuple, mat: bpy.types.Material,
                  vgroup: str, segs: int = 24, rings: int = 16,
                  rot: tuple = (0, 0, 0)) -> bpy.types.Object:
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    mat_xform = (
        Matrix.Translation(loc)
        @ Matrix.Rotation(rot[2], 4, "Z")
        @ Matrix.Rotation(rot[1], 4, "Y")
        @ Matrix.Rotation(rot[0], 4, "X")
        @ Matrix.Diagonal((*scale, 1.0))
    )
    bmesh.ops.transform(bm, matrix=mat_xform, verts=bm.verts)
    return create_mesh_obj(name, bm, mat, vgroup=vgroup)


def add_cylinder(name: str, p0: tuple, p1: tuple, r0: float, r1: float,
                 mat: bpy.types.Material, vgroup: str, segs: int = 18) -> bpy.types.Object:
    v0, v1 = Vector(p0), Vector(p1)
    diff = v1 - v0
    length = diff.length
    mid = (v0 + v1) * 0.5
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=r0, radius2=r1, depth=length,
    )
    rot_q = diff.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(mid) @ rot_q, verts=bm.verts)
    return create_mesh_obj(name, bm, mat, vgroup=vgroup)


def add_box(name: str, loc: tuple, size: tuple, mat: bpy.types.Material,
            vgroup: str, rot: tuple = (0, 0, 0), bevel: float = 0.01) -> bpy.types.Object:
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    safe_bevel = min(bevel, min(size) * 0.20)
    if safe_bevel > 0.0005:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=safe_bevel, segments=2,
                        affect="EDGES", clamp_overlap=True)
    mat_xform = (
        Matrix.Translation(loc)
        @ Matrix.Rotation(rot[2], 4, "Z")
        @ Matrix.Rotation(rot[1], 4, "Y")
        @ Matrix.Rotation(rot[0], 4, "X")
    )
    bmesh.ops.transform(bm, matrix=mat_xform, verts=bm.verts)
    return create_mesh_obj(name, bm, mat, vgroup=vgroup)


def add_torus(name: str, loc: tuple, major_r: float, minor_r: float,
              mat: bpy.types.Material, vgroup: str, rot: tuple = (0, 0, 0),
              major_segs: int = 28, minor_segs: int = 12) -> bpy.types.Object:
    bm = bmesh.new()
    for i in range(major_segs):
        theta = 2.0 * math.pi * i / major_segs
        ct, st = math.cos(theta), math.sin(theta)
        for j in range(minor_segs):
            phi = 2.0 * math.pi * j / minor_segs
            cp, sp = math.cos(phi), math.sin(phi)
            x = (major_r + minor_r * cp) * ct
            y = (major_r + minor_r * cp) * st
            z = minor_r * sp
            bm.verts.new((x, y, z))
    bm.verts.ensure_lookup_table()
    for i in range(major_segs):
        ni = (i + 1) % major_segs
        for j in range(minor_segs):
            nj = (j + 1) % minor_segs
            v1 = bm.verts[i * minor_segs + j]
            v2 = bm.verts[ni * minor_segs + j]
            v3 = bm.verts[ni * minor_segs + nj]
            v4 = bm.verts[i * minor_segs + nj]
            bm.faces.new((v1, v2, v3, v4))
    mat_xform = (
        Matrix.Translation(loc)
        @ Matrix.Rotation(rot[2], 4, "Z")
        @ Matrix.Rotation(rot[1], 4, "Y")
        @ Matrix.Rotation(rot[0], 4, "X")
    )
    bmesh.ops.transform(bm, matrix=mat_xform, verts=bm.verts)
    return create_mesh_obj(name, bm, mat, vgroup=vgroup)


# ---------------------------------------------------------------------------
# Face, Mouth (Shape Keys), Eyelids, & Head builder
# ---------------------------------------------------------------------------
def build_head_and_face(parts: list, pal: dict, is_girl: bool) -> bpy.types.Object:
    """Build stylized head, eyes, eyebrows, nose, ears, eyelids, and lip-sync mouth."""
    hz = 0.96  # Head center Z

    # Cranium
    parts.append(add_uv_sphere("Head_Skull", (0, 0, hz), (0.165, 0.160, 0.168), pal["skin"], "Head", 32, 24))
    # Cute cheeks
    for sx in (-1, 1):
        parts.append(add_uv_sphere(f"Cheek_{sx}", (sx * 0.082, -0.118, hz - 0.032),
                                   (0.038, 0.022, 0.024), pal["cheek"], "Head", 16, 12))
    # Ears
    for sx in (-1, 1):
        parts.append(add_uv_sphere(f"Ear_{sx}", (sx * 0.162, 0.005, hz - 0.01),
                                   (0.024, 0.028, 0.040), pal["skin"], "Head", 16, 12))
    # Nose
    parts.append(add_uv_sphere("Nose", (0, -0.162, hz - 0.016), (0.020, 0.024, 0.016), pal["skin"], "Head", 16, 12))

    # Eyes (Sclera, Iris, Pupil, Highlight)
    for side, sx in (("L", 1), ("R", -1)):
        ex = sx * 0.056
        ey = -0.132
        ez = hz + 0.012
        parts.append(add_uv_sphere(f"Eye_Sclera_{side}", (ex, ey, ez), (0.033, 0.024, 0.036), pal["sclera"], "Head", 20, 14))
        parts.append(add_uv_sphere(f"Eye_Iris_{side}", (ex, ey - 0.014, ez), (0.022, 0.014, 0.025), pal["iris"], "Head", 20, 14))
        parts.append(add_uv_sphere(f"Eye_Pupil_{side}", (ex, ey - 0.021, ez), (0.012, 0.009, 0.014), pal["pupil"], "Head", 16, 12))
        parts.append(add_uv_sphere(f"Eye_Highlight_{side}", (ex + 0.009, ey - 0.026, ez + 0.009),
                                   (0.005, 0.004, 0.005), pal["highlight"], "Head", 10, 8))
        # Eyebrow
        parts.append(add_uv_sphere(f"Eyebrow_{side}", (ex, -0.145, hz + 0.062),
                                   (0.030, 0.010, 0.008), pal["hair"], "Head", 14, 10,
                                   rot=(0, sx * 0.12, 0)))

    # Dedicated Face_Mouth_Eyelids object for clean Shape Keys
    bm = bmesh.new()
    # Helper to add tagged sub-meshes into this single face-rigged mesh
    vg_verts = {
        "UpperLip": [], "LowerLip": [], "MouthCorner_L": [], "MouthCorner_R": [],
        "MouthCavity": [], "Eyelid_L": [], "Eyelid_R": [], "Head": []
    }

    def add_sub_sphere(loc, scale, mat_idx, tag_groups):
        ret = bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=1.0)
        verts = ret["verts"]
        xf = Matrix.Translation(loc) @ Matrix.Diagonal((*scale, 1.0))
        bmesh.ops.transform(bm, matrix=xf, verts=verts)
        for v in verts:
            for f in v.link_faces:
                f.material_index = mat_idx
        vg_verts["Head"].extend(verts)
        for tg in tag_groups:
            vg_verts[tg].extend(verts)
        return verts

    # Upper lip, lower lip, mouth cavity (mat 0 = lip, 1 = mouth_in, 2 = skin)
    mz = hz - 0.068
    my = -0.142
    add_sub_sphere((0, my - 0.003, mz + 0.005), (0.034, 0.012, 0.007), 0, ["UpperLip"])
    add_sub_sphere((0, my - 0.002, mz - 0.005), (0.030, 0.012, 0.007), 0, ["LowerLip"])
    add_sub_sphere((0.032, my + 0.006, mz), (0.009, 0.009, 0.007), 0, ["MouthCorner_L"])
    add_sub_sphere((-0.032, my + 0.006, mz), (0.009, 0.009, 0.007), 0, ["MouthCorner_R"])
    add_sub_sphere((0, my + 0.006, mz), (0.026, 0.010, 0.004), 1, ["MouthCavity"])

    # Eyelids (hidden above eyes at rest, slide down on blink)
    for side, sx in (("L", 1), ("R", -1)):
        add_sub_sphere((sx * 0.056, -0.133, hz + 0.044), (0.036, 0.028, 0.014), 2, [f"Eyelid_{side}"])

    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    vg_verts = {k: list({v.index for v in vs}) for k, vs in vg_verts.items()}

    mesh = bpy.data.meshes.new("Face_Animated")
    bm.to_mesh(mesh)
    bm.free()

    face_obj = bpy.data.objects.new("Face_Animated", mesh)
    bpy.context.collection.objects.link(face_obj)
    face_obj.data.materials.append(pal["lip"])       # 0
    face_obj.data.materials.append(pal["mouth_in"])  # 1
    face_obj.data.materials.append(pal["skin"])      # 2
    for p in face_obj.data.polygons:
        p.use_smooth = True

    for gname, idxs in vg_verts.items():
        if idxs:
            vg = face_obj.vertex_groups.new(name=gname)
            vg.add(list(set(idxs)), 1.0, "REPLACE")

    # Add Shape Keys for Lip-Sync & Blink
    face_obj.shape_key_add(name="Basis")

    def add_sk(sk_name: str, offsets: dict[str, tuple[float, float, float]],
               scales: dict[str, tuple[float, float, float]] | None = None):
        sk = face_obj.shape_key_add(name=sk_name)
        sk.value = 0.0
        basis = face_obj.data.shape_keys.key_blocks["Basis"]
        for gname, delta in offsets.items():
            d = Vector(delta)
            for vi in set(vg_verts.get(gname, [])):
                sk.data[vi].co = basis.data[vi].co + d
        if scales:
            for gname, sc in scales.items():
                idxs = list(set(vg_verts.get(gname, [])))
                if not idxs:
                    continue
                center = sum((sk.data[vi].co for vi in idxs), Vector()) / len(idxs)
                for vi in idxs:
                    rel = sk.data[vi].co - center
                    sk.data[vi].co = center + Vector((rel.x * sc[0], rel.y * sc[1], rel.z * sc[2]))

    # Viseme X (rest), A (M/B/P closed), B (consonants), C (E/I wide), D (A open),
    # E (O round), F (U/W pucker), G (F/V), H (L)
    add_sk("viseme_X", {})
    add_sk("viseme_A", {"UpperLip": (0, 0, -0.004), "LowerLip": (0, 0, 0.004)})
    add_sk("viseme_B", {"UpperLip": (0, 0, 0.004), "LowerLip": (0, 0, -0.008)}, {"MouthCavity": (1.0, 1.0, 2.0)})
    add_sk("viseme_C", {"UpperLip": (0, 0, 0.005), "LowerLip": (0, 0, -0.011),
                        "MouthCorner_L": (0.008, 0, 0.002), "MouthCorner_R": (-0.008, 0, 0.002)},
           {"MouthCavity": (1.2, 1.0, 2.4)})
    add_sk("viseme_D", {"UpperLip": (0, 0, 0.007), "LowerLip": (0, 0, -0.022)},
           {"MouthCavity": (1.1, 1.0, 4.2)})
    add_sk("viseme_E", {"UpperLip": (0, -0.004, 0.005), "LowerLip": (0, -0.004, -0.016),
                        "MouthCorner_L": (-0.010, -0.003, 0), "MouthCorner_R": (0.010, -0.003, 0)},
           {"MouthCavity": (0.75, 1.0, 3.2)})
    add_sk("viseme_F", {"UpperLip": (0, -0.008, 0.002), "LowerLip": (0, -0.008, -0.008),
                        "MouthCorner_L": (-0.015, -0.006, 0), "MouthCorner_R": (0.015, -0.006, 0)},
           {"MouthCavity": (0.55, 1.0, 2.0)})
    add_sk("viseme_G", {"UpperLip": (0, 0, 0.004), "LowerLip": (0, 0.005, 0.002)})
    add_sk("viseme_H", {"UpperLip": (0, 0, 0.006), "LowerLip": (0, 0, -0.014)},
           {"MouthCavity": (0.95, 1.0, 2.8)})

    # Expressions & Blink
    add_sk("smile", {"MouthCorner_L": (0.009, 0.004, 0.008), "MouthCorner_R": (-0.009, 0.004, 0.008),
                     "UpperLip": (0, 0, 0.002)})
    add_sk("surprised", {"UpperLip": (0, 0, 0.008), "LowerLip": (0, 0, -0.020)},
           {"MouthCavity": (0.85, 1.0, 3.8)})
    add_sk("blink_L", {"Eyelid_L": (0, -0.004, -0.034)}, {"Eyelid_L": (1.0, 1.0, 2.2)})
    add_sk("blink_R", {"Eyelid_R": (0, -0.004, -0.034)}, {"Eyelid_R": (1.0, 1.0, 2.2)})

    return face_obj


# ---------------------------------------------------------------------------
# Hair & Helmet builders
# ---------------------------------------------------------------------------
def build_leo_hair_and_cap(parts: list, pal: dict, astronaut: bool):
    hz = 0.96
    # Tousled brown hair
    parts.append(add_uv_sphere("Hair_Base", (0, 0.01, hz + 0.03), (0.168, 0.164, 0.145), pal["hair"], "Head", 24, 16))
    for i, (hx, hy, hzz, sc) in enumerate([
        (0.0, -0.10, hz + 0.13, (0.08, 0.06, 0.045)),
        (-0.06, -0.09, hz + 0.12, (0.06, 0.05, 0.04)),
        (0.06, -0.09, hz + 0.12, (0.06, 0.05, 0.04)),
        (0.02, -0.12, hz + 0.10, (0.05, 0.05, 0.035)),
    ]):
        parts.append(add_uv_sphere(f"Hair_Tuft_{i}", (hx, hy, hzz), sc, pal["hair"], "Head", 14, 10))

    if not astronaut:
        # Backward blue baseball cap
        parts.append(add_uv_sphere("Cap_Dome", (0, 0.015, hz + 0.065), (0.166, 0.168, 0.135), pal["blue_leo"], "Head", 24, 16))
        # Brim pointing backward (+Y)
        parts.append(add_uv_sphere("Cap_Brim", (0, 0.165, hz + 0.010), (0.115, 0.095, 0.014),
                                   pal["blue_leo"], "Head", 20, 10, rot=(-0.28, 0, 0)))
        parts.append(add_uv_sphere("Cap_Button", (0, 0.015, hz + 0.200), (0.014, 0.014, 0.008), pal["blue_leo"], "Head", 12, 8))
    else:
        build_helmet(parts, pal, is_mia=False)


def build_mia_hair_and_helmet(parts: list, pal: dict, astronaut: bool):
    hz = 0.96
    # Hair cap + bangs
    parts.append(add_uv_sphere("Hair_Base", (0, 0.015, hz + 0.032), (0.170, 0.166, 0.150), pal["hair"], "Head", 24, 16))
    for i, (hx, hy, hzz, rz) in enumerate([
        (-0.06, -0.125, hz + 0.095, 0.2),
        (0.0, -0.135, hz + 0.102, 0.0),
        (0.06, -0.125, hz + 0.095, -0.2),
    ]):
        parts.append(add_uv_sphere(f"Hair_Bang_{i}", (hx, hy, hzz), (0.055, 0.040, 0.045), pal["hair"], "Head", 14, 10, rot=(0.25, 0, rz)))

    if not astronaut:
        # High wavy ponytail + coral scrunchie
        parts.append(add_torus("Scrunchie", (0.065, 0.115, hz + 0.155), 0.032, 0.014,
                               pal["coral"], "Head", rot=(0.8, 0.4, 0)))
        for idx, (px, py, pz, r) in enumerate([
            (0.085, 0.155, hz + 0.165, 0.055),
            (0.115, 0.195, hz + 0.105, 0.062),
            (0.125, 0.205, hz + 0.020, 0.058),
            (0.110, 0.185, hz - 0.065, 0.045),
        ]):
            parts.append(add_uv_sphere(f"Ponytail_{idx}", (px, py, pz), (r * 0.85, r, r * 1.15), pal["hair"], "Head", 16, 12))
    else:
        build_helmet(parts, pal, is_mia=True)
        # Twin side pigtails sticking out below ear-comms (matching mia_astronaut.png)
        for side, sx in (("L", 1), ("R", -1)):
            parts.append(add_torus(f"Pigtail_Tie_{side}", (sx * 0.185, 0.02, hz - 0.065),
                                   0.022, 0.009, pal["coral"], "Head", rot=(0, sx * 0.6, 0)))
            parts.append(add_uv_sphere(f"Pigtail_{side}", (sx * 0.225, 0.035, hz - 0.105),
                                       (0.042, 0.042, 0.062), pal["hair"], "Head", 16, 12,
                                       rot=(0, sx * -0.45, 0)))


def build_helmet(parts: list, pal: dict, is_mia: bool):
    hz = 0.96
    # Outer white helmet shell with open front face window
    bm_shell = bmesh.new()
    bmesh.ops.create_uvsphere(bm_shell, u_segments=32, v_segments=24, radius=1.0)
    xf = Matrix.Translation((0, 0.025, hz + 0.015)) @ Matrix.Diagonal((0.212, 0.205, 0.212, 1.0))
    bmesh.ops.transform(bm_shell, matrix=xf, verts=bm_shell.verts)
    # Remove front window faces so face & lip-sync are completely visible
    del_verts = [
        v for v in bm_shell.verts
        if v.co.y < -0.05 and ((v.co.x / 0.165) ** 2 + ((v.co.z - (hz + 0.005)) / 0.155) ** 2) < 1.0
    ]
    if del_verts:
        bmesh.ops.delete(bm_shell, geom=del_verts, context="VERTS")
    parts.append(create_mesh_obj("Helmet_Shell", bm_shell, pal["suit_white"], vgroup="Head"))

    # Crystal-clear front glass visor
    parts.append(add_uv_sphere("Helmet_Visor", (0, -0.020, hz + 0.010), (0.198, 0.195, 0.198), pal["visor"], "Head", 28, 20))
    # Neck ring
    parts.append(add_torus("Helmet_NeckRing", (0, 0, hz - 0.165), 0.145, 0.022, pal["suit_blue"], "Head"))
    # Ear-comms
    comm_mat = pal["coral"] if is_mia else pal["suit_yellow"]
    for side, sx in (("L", 1), ("R", -1)):
        parts.append(add_cylinder(f"EarComm_Outer_{side}", (sx * 0.205, 0.01, hz),
                                  (sx * 0.228, 0.01, hz), 0.052, 0.044, pal["suit_blue"], "Head"))
        parts.append(add_cylinder(f"EarComm_Pad_{side}", (sx * 0.226, 0.01, hz),
                                  (sx * 0.236, 0.01, hz), 0.032, 0.028, comm_mat, "Head"))


# ---------------------------------------------------------------------------
# Body & Outfit builders
# ---------------------------------------------------------------------------
def build_bumi_body(parts: list, pal: dict, is_girl: bool):
    shirt_mat = pal["blue_mia"] if is_girl else pal["blue_leo"]

    # Neck
    parts.append(add_cylinder("Neck", (0, 0, 0.74), (0, 0, 0.82), 0.046, 0.042, pal["skin"], "Neck"))
    # Torso (T-shirt)
    parts.append(add_cylinder("Torso_Shirt", (0, 0, 0.48), (0, 0, 0.75), 0.118, 0.125, shirt_mat, "Chest"))
    parts.append(add_uv_sphere("Shoulders", (0, 0, 0.72), (0.140, 0.095, 0.055), shirt_mat, "Chest"))
    # Chest pocket on left
    pocket_mat = pal["yellow"] if is_girl else shirt_mat
    parts.append(add_box("Shirt_Pocket", (0.052, -0.112, 0.65), (0.044, 0.014, 0.048), pocket_mat, "Chest", bevel=0.005))
    if is_girl:
        parts.append(add_torus("Collar_Yellow", (0, 0, 0.752), 0.062, 0.011, pal["yellow"], "Chest"))

    # Shorts (Pelvis)
    parts.append(add_cylinder("Shorts_Pelvis", (0, 0, 0.37), (0, 0, 0.50), 0.125, 0.120, pal["yellow"], "Pelvis"))
    if is_girl:
        # Coral drawstring
        parts.append(add_uv_sphere("Drawstring_Knot", (0, -0.122, 0.475), (0.016, 0.012, 0.014), pal["coral"], "Pelvis"))

    # Arms & Hands
    for side, sx in (("L", 1), ("R", -1)):
        # Short sleeve
        parts.append(add_cylinder(f"Sleeve_{side}", (sx * 0.125, 0, 0.715), (sx * 0.215, 0, 0.655),
                                  0.048, 0.044, shirt_mat, f"UpperArm.{side}"))
        # Upper arm
        parts.append(add_cylinder(f"UpperArm_{side}", (sx * 0.195, 0, 0.665), (sx * 0.265, 0, 0.575),
                                  0.032, 0.029, pal["skin"], f"UpperArm.{side}"))
        # Forearm
        parts.append(add_cylinder(f"Forearm_{side}", (sx * 0.265, 0, 0.575), (sx * 0.315, -0.01, 0.465),
                                  0.028, 0.024, pal["skin"], f"Forearm.{side}"))
        # Hand / Glove
        hand_mat = pal["skin"] if is_girl else pal["glove_brown"]
        parts.append(add_uv_sphere(f"Hand_{side}", (sx * 0.325, -0.015, 0.435),
                                   (0.030, 0.026, 0.038), hand_mat, f"Hand.{side}", 16, 12))

    # Legs & Sneakers
    shoe_mat = pal["coral"] if is_girl else pal["blue_leo"]
    for side, sx in (("L", 1), ("R", -1)):
        hx = sx * 0.072
        # Shorts leg
        parts.append(add_cylinder(f"ShortsLeg_{side}", (hx, 0, 0.31), (hx, 0, 0.42), 0.068, 0.072, pal["yellow"], f"Thigh.{side}"))
        # Thigh
        parts.append(add_cylinder(f"Thigh_{side}", (hx, 0, 0.22), (hx, 0, 0.33), 0.042, 0.046, pal["skin"], f"Thigh.{side}"))
        # Shin
        parts.append(add_cylinder(f"Shin_{side}", (hx, 0, 0.10), (hx, 0, 0.22), 0.036, 0.040, pal["skin"], f"Shin.{side}"))
        # White Sock
        parts.append(add_cylinder(f"Sock_{side}", (hx, 0, 0.055), (hx, 0, 0.115), 0.039, 0.041, pal["white"], f"Shin.{side}"))
        # Sneaker
        parts.append(add_box(f"Shoe_{side}", (hx, -0.028, 0.038), (0.085, 0.145, 0.065), shoe_mat, f"Foot.{side}", bevel=0.018))
        parts.append(add_box(f"Shoe_Sole_{side}", (hx, -0.028, 0.010), (0.088, 0.150, 0.020), pal["white"], f"Foot.{side}", bevel=0.005))


def build_astro_body(parts: list, pal: dict, is_girl: bool):
    # Neck
    parts.append(add_cylinder("Neck", (0, 0, 0.74), (0, 0, 0.82), 0.052, 0.048, pal["suit_white"], "Neck"))
    # Padded Spacesuit Torso
    parts.append(add_cylinder("Suit_Torso", (0, 0, 0.46), (0, 0, 0.76), 0.142, 0.150, pal["suit_white"], "Chest"))
    parts.append(add_uv_sphere("Suit_Shoulders", (0, 0, 0.72), (0.165, 0.115, 0.068), pal["suit_white"], "Chest"))
    # Belt
    belt_mat = pal["suit_yellow"] if is_girl else pal["suit_blue"]
    parts.append(add_cylinder("Suit_Belt", (0, 0, 0.48), (0, 0, 0.525), 0.146, 0.146, belt_mat, "Pelvis"))
    parts.append(add_box("Belt_Buckle", (0, -0.148, 0.502), (0.048, 0.020, 0.042),
                         pal["suit_orange"] if is_girl else pal["white"], "Pelvis", bevel=0.006))

    # Chest Control Panel
    parts.append(add_box("Chest_Panel", (0, -0.148, 0.635), (0.115, 0.035, 0.095), pal["suit_blue"], "Chest", bevel=0.008))
    parts.append(add_uv_sphere("Panel_BtnRed", (0.026, -0.168, 0.650), (0.014, 0.008, 0.014), pal["coral"], "Chest"))
    parts.append(add_box("Panel_BtnYellow", (-0.024, -0.168, 0.650), (0.024, 0.010, 0.024), pal["suit_yellow"], "Chest", bevel=0.003))
    # Backpack life-support unit
    parts.append(add_box("Backpack_Main", (0, 0.175, 0.61), (0.20, 0.12, 0.24), pal["suit_white"], "Chest", bevel=0.020))
    parts.append(add_box("Backpack_Trim", (0, 0.236, 0.66), (0.12, 0.02, 0.06), pal["suit_blue"], "Chest", bevel=0.005))

    # Pelvis suit
    parts.append(add_uv_sphere("Suit_Pelvis", (0, 0, 0.43), (0.145, 0.115, 0.085), pal["suit_white"], "Pelvis"))

    # Arms & Blue Gloves
    for side, sx in (("L", 1), ("R", -1)):
        parts.append(add_cylinder(f"Suit_UpperArm_{side}", (sx * 0.155, 0, 0.70), (sx * 0.255, 0, 0.58),
                                  0.056, 0.050, pal["suit_white"], f"UpperArm.{side}"))
        parts.append(add_torus(f"Arm_Stripe_{side}", (sx * 0.215, 0, 0.63), 0.052, 0.010,
                               pal["suit_orange"], f"UpperArm.{side}", rot=(0, sx * 0.6, 0)))
        parts.append(add_cylinder(f"Suit_Forearm_{side}", (sx * 0.255, 0, 0.58), (sx * 0.315, -0.01, 0.46),
                                  0.048, 0.042, pal["suit_white"], f"Forearm.{side}"))
        parts.append(add_uv_sphere(f"Glove_{side}", (sx * 0.328, -0.015, 0.425),
                                   (0.038, 0.034, 0.046), pal["suit_blue"], f"Hand.{side}", 16, 12))

    # Legs, Knee Pads & Space Boots
    for side, sx in (("L", 1), ("R", -1)):
        hx = sx * 0.082
        parts.append(add_cylinder(f"Suit_Thigh_{side}", (hx, 0, 0.23), (hx, 0, 0.41), 0.068, 0.074, pal["suit_white"], f"Thigh.{side}"))
        parts.append(add_cylinder(f"Suit_Shin_{side}", (hx, 0, 0.08), (hx, 0, 0.23), 0.060, 0.066, pal["suit_white"], f"Shin.{side}"))
        parts.append(add_box(f"KneePad_{side}", (hx, -0.064, 0.235), (0.072, 0.025, 0.072), pal["suit_blue"], f"Shin.{side}", bevel=0.010))
        # Space Boot
        parts.append(add_cylinder(f"Boot_Shaft_{side}", (hx, 0, 0.05), (hx, 0, 0.13), 0.064, 0.066, pal["suit_blue"], f"Foot.{side}"))
        parts.append(add_box(f"Boot_Foot_{side}", (hx, -0.028, 0.040), (0.105, 0.165, 0.070), pal["suit_blue"], f"Foot.{side}", bevel=0.022))
        parts.append(add_box(f"Boot_Sole_{side}", (hx, -0.028, 0.010), (0.108, 0.170, 0.022),
                             pal["suit_orange"] if is_girl else pal["suit_yellow"], f"Foot.{side}", bevel=0.006))

    if is_girl:
        # Right thigh blue pouch (visible on Mia Astronaut)
        parts.append(add_box("Thigh_Pouch_R", (-0.155, 0, 0.34), (0.032, 0.065, 0.080), pal["suit_blue"], "Thigh.R", bevel=0.008))


# ---------------------------------------------------------------------------
# Armature builder & Joiner
# ---------------------------------------------------------------------------
def build_armature(rig_name: str, astronaut: bool) -> bpy.types.Object:
    arm_data = bpy.data.armatures.new(rig_name)
    arm_obj = bpy.data.objects.new(rig_name, arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    eb = arm_data.edit_bones

    def add_bone(bname, head, tail, parent=None, connect=False):
        b = eb.new(bname)
        b.head = Vector(head)
        b.tail = Vector(tail)
        if parent:
            b.parent = eb[parent]
            b.use_connect = connect
        return b

    add_bone("Root", (0, 0, 0), (0, 0.15, 0))
    add_bone("Pelvis", (0, 0, 0.39), (0, 0, 0.50), "Root")
    add_bone("Spine", (0, 0, 0.50), (0, 0, 0.62), "Pelvis", True)
    add_bone("Chest", (0, 0, 0.62), (0, 0, 0.75), "Spine", True)
    add_bone("Neck", (0, 0, 0.75), (0, 0, 0.83), "Chest", True)
    add_bone("Head", (0, 0, 0.83), (0, 0, 1.12), "Neck", True)

    arm_x_sh = 0.15 if astronaut else 0.125
    leg_x = 0.082 if astronaut else 0.072

    for side, sx in (("L", 1), ("R", -1)):
        add_bone(f"UpperArm.{side}", (sx * arm_x_sh, 0, 0.70), (sx * 0.26, 0, 0.575), "Chest")
        add_bone(f"Forearm.{side}", (sx * 0.26, 0, 0.575), (sx * 0.315, -0.01, 0.46), f"UpperArm.{side}", True)
        add_bone(f"Hand.{side}", (sx * 0.315, -0.01, 0.46), (sx * 0.335, -0.02, 0.39), f"Forearm.{side}", True)

        add_bone(f"Thigh.{side}", (sx * leg_x, 0, 0.40), (sx * leg_x, 0, 0.23), "Pelvis")
        add_bone(f"Shin.{side}", (sx * leg_x, 0, 0.23), (sx * leg_x, 0, 0.07), f"Thigh.{side}", True)
        add_bone(f"Foot.{side}", (sx * leg_x, 0, 0.07), (sx * leg_x, -0.10, 0.02), f"Shin.{side}", True)

    bpy.ops.object.mode_set(mode="OBJECT")
    arm_obj.show_in_front = True
    return arm_obj


def parent_to_armature(obj: bpy.types.Object, arm_obj: bpy.types.Object):
    obj.parent = arm_obj
    mod = obj.modifiers.new(name="Armature", type="ARMATURE")
    mod.object = arm_obj
    mod.use_vertex_groups = True


def render_preview(char_name: str, arm_obj: bpy.types.Object, out_path: str):
    """Render a quick studio 3/4 preview to renders/preview/ for visual verification."""
    scene = bpy.context.scene
    # Choose EEVEE Next or EEVEE depending on Blender build
    for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"):
        try:
            scene.render.engine = eng
            break
        except Exception:
            continue

    scene.render.resolution_x = 800
    scene.render.resolution_y = 800
    scene.render.film_transparent = False
    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.14, 0.17, 0.24, 1.0)
    bg.inputs["Strength"].default_value = 0.8

    # Studio 3-point lighting
    def add_light(lname, ltype, loc, energy, size=1.5):
        ld = bpy.data.lights.new(lname, type=ltype)
        ld.energy = energy
        if hasattr(ld, "size"):
            ld.size = size
        lo = bpy.data.objects.new(lname, ld)
        lo.location = loc
        direction = Vector((0, 0, 0.62)) - Vector(loc)
        lo.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        bpy.context.collection.objects.link(lo)
        return lo

    tmp_objs = [
        add_light("KeyLight", "AREA", (1.6, -2.0, 1.8), 95.0, 1.4),
        add_light("FillLight", "AREA", (-1.8, -1.6, 1.1), 45.0, 1.8),
        add_light("RimLight", "AREA", (0.2, 2.0, 1.9), 75.0, 1.2),
    ]

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 50
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    cam_obj.location = (0.55, -2.35, 0.72)
    direction = Vector((0, 0, 0.58)) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    tmp_objs.append(cam_obj)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    scene.render.filepath = os.path.abspath(out_path)
    bpy.ops.render.render(write_still=True)

    # Remove temporary preview camera/lights before saving clean .blend
    for o in tmp_objs:
        bpy.data.objects.remove(o, do_unlink=True)


def build_character(char_key: str, is_girl: bool, astronaut: bool):
    clear_scene()
    pal = get_palette()
    parts: list[bpy.types.Object] = []

    face_obj = build_head_and_face(parts, pal, is_girl=is_girl)

    if is_girl:
        build_mia_hair_and_helmet(parts, pal, astronaut=astronaut)
    else:
        build_leo_hair_and_cap(parts, pal, astronaut=astronaut)

    if astronaut:
        build_astro_body(parts, pal, is_girl=is_girl)
    else:
        build_bumi_body(parts, pal, is_girl=is_girl)

    # Join static body/head parts into one clean Body mesh
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    body_obj = bpy.context.view_layer.objects.active
    body_obj.name = f"{char_key}_Body"

    rig = build_armature(f"{char_key}_Rig", astronaut=astronaut)
    parent_to_armature(body_obj, rig)
    parent_to_armature(face_obj, rig)

    # Render preview
    render_preview(char_key, rig, f"renders/preview/char_{char_key}.png")

    # Save .blend
    os.makedirs("assets/models", exist_ok=True)
    blend_path = os.path.abspath(f"assets/models/{char_key}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"Saved {blend_path} | Face shape keys: {[k.name for k in face_obj.data.shape_keys.key_blocks]}")


def main():
    specs = [
        ("leo_bumi", False, False),
        ("leo_astronaut", False, True),
        ("mia_bumi", True, False),
        ("mia_astronaut", True, True),
    ]
    for char_key, is_girl, astronaut in specs:
        build_character(char_key, is_girl=is_girl, astronaut=astronaut)
    print("ALL 4 CHARACTERS BUILT SUCCESSFULLY.")


if __name__ == "__main__":
    main()

