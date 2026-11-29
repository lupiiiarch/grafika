"""Cut symmetric A-pose 2D cel-shaded Leo & Mia v2 masters into articulated 2D puppet rigs."""

import glob
import json
import math
import os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ARTIFACT_DIR = r"C:\Users\USER\.gemini\antigravity\brain\b00768e3-4a07-4d24-87ac-8b670a80842e"
OUT_RIG_DIR = r"d:\praktik Grafika Komputer\grafika\assets_2d\rig"


def find_latest(prefix: str) -> str:
    matches = sorted(
        glob.glob(os.path.join(ARTIFACT_DIR, f"{prefix}*.jpg"))
        + glob.glob(os.path.join(ARTIFACT_DIR, f"{prefix}*.png"))
    )
    if not matches:
        raise FileNotFoundError(f"No file matching '{prefix}*' in {ARTIFACT_DIR}")
    return matches[-1]


def chroma_key_green(img: Image.Image) -> Image.Image:
    arr = np.array(img.convert("RGBA"), dtype=np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    g_excess = g - np.maximum(r, b)
    is_bg = (g > 110.0) & (g_excess > 42.0)

    loose_bg = (g > 90.0) & (g_excess > 26.0)
    seed = np.zeros_like(loose_bg, dtype=bool)
    seed[0, :] = True
    seed[-1, :] = True
    seed[:, 0] = True
    seed[:, -1] = True
    edge_bg = ndimage.binary_propagation(seed & loose_bg, mask=loose_bg)
    bg_mask = is_bg | edge_bg

    alpha = np.where(bg_mask, 0.0, 255.0)
    border_fg = (~bg_mask) & ndimage.binary_dilation(bg_mask, iterations=2)
    fringe_factor = np.clip((g_excess - 8.0) / 38.0, 0.0, 1.0)
    alpha = np.where(border_fg & (g_excess > 12.0), 255.0 * (1.0 - 0.85 * fringe_factor), alpha)

    spill_mask = (~bg_mask) & ndimage.binary_dilation(bg_mask, iterations=2) & (g > np.maximum(r, b))
    arr[:, :, 1] = np.where(spill_mask, np.minimum(g, np.maximum(r, b) + 6.0), g)
    arr[:, :, 3] = np.clip(alpha, 0, 255)

    fg = arr[:, :, 3] > 20
    labeled, num = ndimage.label(fg)
    if num > 1:
        sizes = ndimage.sum(fg, labeled, range(1, num + 1))
        keep = np.zeros(num + 1, dtype=bool)
        for idx, sz in enumerate(sizes, start=1):
            if sz > 200:
                keep[idx] = True
        arr[~keep[labeled], 3] = 0.0

    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def normalize_apose(src_path: str, target_height: int = 1000, pad: int = 24) -> Image.Image:
    cleaned = chroma_key_green(Image.open(src_path))
    bbox = cleaned.getbbox()
    if not bbox:
        raise ValueError(f"Empty foreground for {src_path}")
    cropped = cleaned.crop(bbox)
    w, h = cropped.size
    inner_h = target_height - 2 * pad
    scale = inner_h / h
    nw, nh = max(1, int(round(w * scale))), inner_h
    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (nw + 2 * pad, target_height), (0, 0, 0, 0))
    canvas.paste(resized, (pad, pad), resized)
    return canvas


def row_runs(row_bool: np.ndarray, min_len: int = 6) -> list[tuple[int, int]]:
    runs = []
    in_run = False
    s = 0
    for x, val in enumerate(row_bool):
        if val and not in_run:
            in_run = True
            s = x
        elif not val and in_run:
            in_run = False
            if x - s >= min_len:
                runs.append((s, x - 1))
    if in_run and len(row_bool) - s >= min_len:
        runs.append((s, len(row_bool) - 1))
    return runs


def inpaint_mouth(head_arr: np.ndarray, mouth_local_cx: int, mouth_local_cy: int, mw: int, mh: int) -> np.ndarray:
    """Smoothly replace closed mouth crease inside head crop with surrounding skin color."""
    out = head_arr.copy().astype(np.float32)
    h, w, _ = out.shape
    x0 = max(2, mouth_local_cx - mw // 2 - 4)
    x1 = min(w - 2, mouth_local_cx + mw // 2 + 4)
    y0 = max(2, mouth_local_cy - mh // 2 + 1)
    y1 = min(h - 2, mouth_local_cy + mh // 2 - 1)

    top_row = np.median(out[max(0, y0 - 4):y0, x0:x1, :3], axis=0)
    bot_row = np.median(out[y1:min(h, y1 + 4), x0:x1, :3], axis=0)
    left_col = np.median(out[y0:y1, max(0, x0 - 4):x0, :3], axis=1)
    right_col = np.median(out[y0:y1, x1:min(w, x1 + 4), :3], axis=1)

    patch_h = y1 - y0
    patch_w = x1 - x0
    vy = np.linspace(0.0, 1.0, patch_h)[:, None, None]
    vx = np.linspace(0.0, 1.0, patch_w)[None, :, None]

    vert_interp = (1.0 - vy) * top_row[None, :, :] + vy * bot_row[None, :, :]
    horiz_interp = (1.0 - vx) * left_col[:, None, :] + vx * right_col[:, None, :]
    blended = 0.65 * vert_interp + 0.35 * horiz_interp

    yy, xx = np.mgrid[0:patch_h, 0:patch_w]
    ny = (yy - patch_h / 2.0) / max(1.0, patch_h / 2.0)
    nx = (xx - patch_w / 2.0) / max(1.0, patch_w / 2.0)
    ell = np.clip(1.0 - np.sqrt(nx**2 + ny**2), 0.0, 1.0)
    mask = np.clip(ell * 2.2, 0.0, 1.0)[:, :, None]

    out[y0:y1, x0:x1, :3] = out[y0:y1, x0:x1, :3] * (1.0 - mask) + blended * mask
    return np.clip(out, 0, 255).astype(np.uint8)


def build_rig_for_character(char_name: str, src_path: str) -> dict:
    apose = normalize_apose(src_path, target_height=1000, pad=24)
    out_dir = os.path.join(OUT_RIG_DIR, char_name)
    os.makedirs(out_dir, exist_ok=True)
    apose.save(os.path.join(out_dir, "full_apose.png"), "PNG")

    arr = np.array(apose)
    h, w, _ = arr.shape
    fg = arr[:, :, 3] > 30
    yy, xx = np.mgrid[0:h, 0:w]
    ys, xs = np.where(fg)
    top_y, bot_y = int(ys.min()), int(ys.max())
    char_h = bot_y - top_y

    rgb = arr[:, :, :3].astype(np.float32)
    lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]

    # Estimate face_cx from skin pixels in upper 30% of character (teen head ~1:5)
    skin_mask = (
        fg
        & (rgb[:, :, 0] > 140)
        & (rgb[:, :, 0] > rgb[:, :, 1] + 12)
        & (rgb[:, :, 1] > rgb[:, :, 2] + 4)
    )
    upper_skin_xs = np.where(skin_mask[top_y:top_y + int(0.30 * char_h), :])[1]
    face_cx = int(np.median(upper_skin_xs))

    # Neck: narrowest central run containing face_cx in [0.16..0.34]*char_h
    best_neck_y = top_y + int(0.24 * char_h)
    best_neck_w = 10**9
    best_neck_span = (face_cx - 24, face_cx + 24)
    for y in range(top_y + int(0.16 * char_h), top_y + int(0.34 * char_h)):
        for rx0, rx1 in row_runs(fg[y], min_len=8):
            if rx0 <= face_cx <= rx1:
                rw = rx1 - rx0
                if rw < best_neck_w:
                    best_neck_w = rw
                    best_neck_y = y
                    best_neck_span = (rx0, rx1)
                break
    neck_y = best_neck_y
    neck_cx = (best_neck_span[0] + best_neck_span[1]) // 2

    # Crotch: where middle strip turns transparent in [0.46..0.72]*char_h
    crotch_y = top_y + int(0.56 * char_h)
    for y in range(top_y + int(0.46 * char_h), top_y + int(0.72 * char_h)):
        if not fg[y:y + 12, max(0, neck_cx - 8):min(w, neck_cx + 9)].any():
            crotch_y = y
            break

    # Armpits: first row below neck+20 where central torso run has clean gaps on both left & right
    armpit_y = neck_y + int(0.12 * char_h)
    arm_r_inner = neck_cx - 65
    arm_l_inner = neck_cx + 65
    arm_r_gap_x = arm_r_inner
    arm_l_gap_x = arm_l_inner
    for y in range(neck_y + 20, crotch_y):
        runs = row_runs(fg[y], min_len=8)
        c_idx = next((i for i, (r0, r1) in enumerate(runs) if r0 <= neck_cx <= r1), None)
        if c_idx is not None and 0 < c_idx < len(runs) - 1:
            gap_r = runs[c_idx][0] - runs[c_idx - 1][1]
            gap_l = runs[c_idx + 1][0] - runs[c_idx][1]
            if gap_r >= 4 and gap_l >= 4:
                armpit_y = y
                arm_r_gap_x = runs[c_idx][0] - 1
                arm_l_gap_x = runs[c_idx][1] + 1
                arm_r_inner = runs[c_idx][0] - gap_r // 2
                arm_l_inner = runs[c_idx][1] + gap_l // 2
                break

    torso_half_w = min(neck_cx - arm_r_inner, arm_l_inner - neck_cx)
    shoulder_top_y = neck_y + 14
    for dx in (-int(torso_half_w * 0.72), int(torso_half_w * 0.72)):
        col_x = int(np.clip(neck_cx + dx, 0, w - 1))
        col_ys = np.where(fg[neck_y:armpit_y, col_x])[0]
        if len(col_ys) > 0:
            shoulder_top_y = max(shoulder_top_y, neck_y + int(col_ys[0]))

    # 1. HEAD MASK
    head_cand = fg.copy()
    head_cand[(yy > neck_y + 16) & (np.abs(xx - neck_cx) <= torso_half_w + 30)] = False
    head_cand[yy > armpit_y + 20] = False
    labeled_h, _ = ndimage.label(head_cand)
    head_lbl = int(labeled_h[max(0, neck_y - 35), face_cx])
    if head_lbl == 0:
        head_lbl = int(labeled_h[max(0, neck_y - 70), face_cx])
    head_mask = (labeled_h == head_lbl)
    below_neck = head_mask & (yy > neck_y)
    head_mask = head_mask & (~below_neck | (np.abs(xx - neck_cx) <= 28))

    # 2. ARMS
    def build_arm(side: str):
        ax = arm_r_gap_x if side == "R" else arm_l_gap_x
        ay = armpit_y
        sx = neck_cx - int(torso_half_w * 0.86) if side == "R" else neck_cx + int(torso_half_w * 0.86)
        sy = int(shoulder_top_y + 0.50 * (ay - shoulder_top_y))
        cap_r = int(min(36, max(24, (ay - shoulder_top_y) * 0.44)))
        dist_sh = np.sqrt((xx - sx) ** 2 + (yy - sy) ** 2)

        tx = neck_cx - int(torso_half_w * 0.72) if side == "R" else neck_cx + int(torso_half_w * 0.72)
        ty = shoulder_top_y - 4
        cross = (tx - ax) * (yy - ay) - (ty - ay) * (xx - ax)
        outer_above = (cross <= 0) if side == "R" else (cross >= 0)

        # Below ay, stay strictly outside the torso gap (no jacket hem or pants slivers!)
        # Above ay, round ONLY the inner shoulder joint so outer jacket contour stays smooth without nicks
        inner_round = (yy >= sy) | (dist_sh <= cap_r) | ((xx < sx) if side == "R" else (xx > sx))
        in_arm_side = np.where(
            yy <= ay,
            outer_above & inner_round,
            (xx <= ax) if side == "R" else (xx >= ax),
        )
        arm_cand = fg & in_arm_side & (yy >= sy - cap_r) & (yy <= crotch_y + 120) & (~head_mask)

        # Pick the LARGEST connected component that overlaps the upper-sleeve zone (yy <= ay + 25)
        labeled, num = ndimage.label(arm_cand)
        best_lbl, best_area = 1, -1
        for lbl in range(1, num + 1):
            comp = (labeled == lbl)
            if not comp[:ay + 25, :].any():
                continue
            area = int(comp.sum())
            if area > best_area:
                best_area = area
                best_lbl = lbl
        arm_full = (labeled == best_lbl)

        # Sample jacket sleeve color right outside the shoulder joint
        sample_x = int(np.clip(ax + (-16 if side == "R" else 16), 0, w - 1))
        sample_y = int(np.clip(sy + 12, 0, h - 1))
        sl_patch = arr[sample_y - 4:sample_y + 4, sample_x - 4:sample_x + 4]
        sl_fg = sl_patch[sl_patch[:, :, 3] > 200][:, :3]
        sleeve_rgb = np.median(sl_fg, axis=0).astype(np.uint8) if len(sl_fg) > 0 else np.array([70, 130, 160], dtype=np.uint8)

        # Compute true elbow ON arm_full along the arm centerline
        ays, axs = np.where(arm_full)
        hand_bot_y = int(ays.max())
        elbow_y = int(sy + 0.45 * (hand_bot_y - sy))
        row_xs = np.where(arm_full[elbow_y])[0]
        if len(row_xs) == 0:
            row_xs = axs[(ays >= elbow_y - 12) & (ays <= elbow_y + 12)]
        elbow_x = int(np.mean(row_xs)) if len(row_xs) > 0 else int(np.mean(axs))

        vx = float(elbow_x - sx)
        vy = float(elbow_y - sy)
        vlen = max(1.0, math.hypot(vx, vy))
        ux, uy = vx / vlen, vy / vlen
        proj = (xx - elbow_x) * ux + (yy - elbow_y) * uy
        dist_elbow = np.sqrt((xx - elbow_x) ** 2 + (yy - elbow_y) ** 2)

        # Clean shoulder cap clipped strictly inside fg silhouette & below shoulder_top_y
        cap_circle = (dist_sh <= cap_r) & fg & (~head_mask) & (yy >= shoulder_top_y + 6)
        cap_fill_mask = cap_circle & (~arm_full)

        upper_mask = (arm_full | cap_circle) & ((proj <= 3.0) | (dist_elbow <= 14.0))
        lower_mask = arm_full & ((proj >= -3.0) | (dist_elbow <= 14.0))

        return arm_full, upper_mask, lower_mask, cap_fill_mask, sleeve_rgb, {
            "shoulder_x": int(sx),
            "shoulder_y": int(sy),
            "elbow_x": int(elbow_x),
            "elbow_y": int(elbow_y),
        }

    arm_r_full, arm_r_up_m, arm_r_lo_m, arm_r_cap_m, arm_r_col, arm_r_info = build_arm("R")
    arm_l_full, arm_l_up_m, arm_l_lo_m, arm_l_cap_m, arm_l_col, arm_l_info = build_arm("L")

    # 3. LEGS
    hip_y = crotch_y - 22
    leg_r_mask = fg & (yy >= hip_y) & (xx <= neck_cx + 3) & (~arm_r_full)
    leg_l_mask = fg & (yy >= hip_y) & (xx >= neck_cx - 3) & (~arm_l_full)

    # 4. TORSO
    torso_cand = fg & (yy >= neck_y - 4) & (yy <= crotch_y + 14) & (~head_mask) & (~arm_r_full) & (~arm_l_full)
    labeled_t, _ = ndimage.label(torso_cand)
    t_lbl = int(labeled_t[(neck_y + crotch_y) // 2, neck_cx])
    torso_mask = (labeled_t == t_lbl) if t_lbl > 0 else torso_cand

    # 5. FACE LANDMARKS (teen head proportions anchored above neck_y)
    eye_y0 = max(0, neck_y - 135)
    eye_y1 = max(eye_y0 + 10, neck_y - 46)
    sclera_mask = (
        fg
        & (rgb[:, :, 0] > 205)
        & (rgb[:, :, 1] > 205)
        & (rgb[:, :, 2] > 205)
        & ((np.max(rgb, axis=2) - np.min(rgb, axis=2)) < 35)
    )
    sclera_near = ndimage.binary_dilation(sclera_mask, iterations=5)

    def find_eye(x0: int, x1: int) -> dict:
        x0, x1 = max(0, x0), min(w, x1)
        dark = fg[eye_y0:eye_y1, x0:x1] & (lum[eye_y0:eye_y1, x0:x1] < 105)
        scl = sclera_near[eye_y0:eye_y1, x0:x1]
        labeled, n = ndimage.label(dark)
        best = None
        best_score = -1.0
        for lbl in range(1, n + 1):
            ey, ex = np.where(labeled == lbl)
            area = len(ey)
            if area < 20:
                continue
            scl_frac = float(np.mean(scl[ey, ex]))
            h_span = ey.max() - ey.min() + 1
            w_span = ex.max() - ex.min() + 1
            aspect_penalty = 1.0 if w_span <= h_span * 1.8 else 0.2
            score = area * (0.04 + scl_frac * 6.0) * aspect_penalty
            if score > best_score:
                best_score = score
                best = (ex.mean() + x0, ey.mean() + eye_y0, w_span, h_span)
        if best is None:
            return {"cx": (x0 + x1) // 2, "cy": neck_y - 88, "rx": 15, "ry": 16}
        cx, cy, ws, hs = best
        return {
            "cx": int(round(cx)),
            "cy": int(round(cy)),
            "rx": int(max(14, ws * 0.85)),
            "ry": int(max(14, hs * 0.82)),
        }

    eye_r = find_eye(face_cx - 64, face_cx - 8)
    eye_l = find_eye(face_cx + 8, face_cx + 64)
    avg_eye_y = (eye_r["cy"] + eye_l["cy"]) // 2
    eye_r["cy"] = avg_eye_y
    eye_l["cy"] = avg_eye_y
    face_cx = (eye_r["cx"] + eye_l["cx"]) // 2

    # Mouth strictly below nose
    eye_to_neck = max(44, neck_y - avg_eye_y)
    m_y0 = avg_eye_y + int(0.42 * eye_to_neck)
    m_y1 = neck_y - 12
    m_x0, m_x1 = max(0, face_cx - 22), min(w, face_cx + 22)
    lip_redness = rgb[m_y0:m_y1, m_x0:m_x1, 0] - 0.5 * rgb[m_y0:m_y1, m_x0:m_x1, 1] - 0.5 * rgb[m_y0:m_y1, m_x0:m_x1, 2]
    crease = 255.0 - lum[m_y0:m_y1, m_x0:m_x1]
    row_strength = np.mean(crease + 0.8 * np.maximum(0.0, lip_redness), axis=1)
    mouth_cy = m_y0 + int(np.argmax(row_strength))
    mouth_w = 40
    mouth_h = 24

    cheek_y = min(neck_y - 10, avg_eye_y + eye_r["ry"] + 12)
    cheek_patch = rgb[cheek_y - 3:cheek_y + 3, eye_r["cx"] - 3:eye_r["cx"] + 3]
    skin_rgb = np.median(cheek_patch.reshape(-1, 3), axis=0).astype(int)
    skin_hex = "#{:02X}{:02X}{:02X}".format(*skin_rgb)

    def save_part(name: str, mask: np.ndarray, pivot_global: tuple[int, int], parent: str | None, z_index: int,
                  fill_mask: np.ndarray | None = None, fill_rgb: np.ndarray | None = None) -> dict:
        part_arr = arr.copy()
        if fill_mask is not None and fill_rgb is not None:
            part_arr[fill_mask, :3] = fill_rgb
            part_arr[fill_mask, 3] = 255
        part_arr[~mask, 3] = 0
        im = Image.fromarray(part_arr, "RGBA")
        bbox = im.getbbox()
        if not bbox:
            raise ValueError(f"Empty part {name} for {char_name}")
        x0, y0, x1, y1 = bbox
        cropped = im.crop(bbox)
        fn = f"{name}.png"
        cropped.save(os.path.join(out_dir, fn), "PNG")
        return {
            "file": f"assets_2d/rig/{char_name}/{fn}",
            "x": int(x0),
            "y": int(y0),
            "width": int(x1 - x0),
            "height": int(y1 - y0),
            "pivot_global": {"x": int(pivot_global[0]), "y": int(pivot_global[1])},
            "pivot_local": {"x": int(pivot_global[0] - x0), "y": int(pivot_global[1] - y0)},
            "parent": parent,
            "z_index": z_index,
        }

    parts = {}
    parts["leg_r"] = save_part("leg_r", leg_r_mask, (neck_cx - 32, crotch_y - 8), "torso", 1)
    parts["leg_l"] = save_part("leg_l", leg_l_mask, (neck_cx + 32, crotch_y - 8), "torso", 1)
    parts["arm_r_upper"] = save_part("arm_r_upper", arm_r_up_m, (arm_r_info["shoulder_x"], arm_r_info["shoulder_y"]), "torso", 2, arm_r_cap_m, arm_r_col)
    parts["arm_l_upper"] = save_part("arm_l_upper", arm_l_up_m, (arm_l_info["shoulder_x"], arm_l_info["shoulder_y"]), "torso", 2, arm_l_cap_m, arm_l_col)
    parts["torso"] = save_part("torso", torso_mask, (neck_cx, crotch_y - 12), None, 4)
    parts["arm_r_lower"] = save_part("arm_r_lower", arm_r_lo_m, (arm_r_info["elbow_x"], arm_r_info["elbow_y"]), "arm_r_upper", 6)
    parts["arm_l_lower"] = save_part("arm_l_lower", arm_l_lo_m, (arm_l_info["elbow_x"], arm_l_info["elbow_y"]), "arm_l_upper", 6)
    parts["head"] = save_part("head", head_mask, (neck_cx, neck_y + 4), "torso", 5)

    hx0, hy0 = parts["head"]["x"], parts["head"]["y"]
    head_im = Image.open(os.path.join(out_dir, "head.png")).convert("RGBA")
    m_local_cx = face_cx - hx0
    m_local_cy = mouth_cy - hy0
    mouthless_arr = inpaint_mouth(np.array(head_im), m_local_cx, m_local_cy, mouth_w, mouth_h)
    Image.fromarray(mouthless_arr, "RGBA").save(os.path.join(out_dir, "head_mouthless.png"), "PNG")

    rig = {
        "character": char_name,
        "canvas": {"width": w, "height": h},
        "full_apose": f"assets_2d/rig/{char_name}/full_apose.png",
        "head_mouthless": f"assets_2d/rig/{char_name}/head_mouthless.png",
        "parts": parts,
        "face": {
            "left_eye_global": eye_l,
            "right_eye_global": eye_r,
            "left_eye_head_local": {
                "cx": eye_l["cx"] - hx0,
                "cy": eye_l["cy"] - hy0,
                "rx": eye_l["rx"],
                "ry": eye_l["ry"],
            },
            "right_eye_head_local": {
                "cx": eye_r["cx"] - hx0,
                "cy": eye_r["cy"] - hy0,
                "rx": eye_r["rx"],
                "ry": eye_r["ry"],
            },
            "mouth_global": {"cx": face_cx, "cy": mouth_cy, "width": mouth_w, "height": mouth_h},
            "mouth_head_local": {
                "cx": m_local_cx,
                "cy": m_local_cy,
                "width": mouth_w,
                "height": mouth_h,
            },
            "skin_color_hex": skin_hex,
        },
    }

    with open(os.path.join(out_dir, "rig.json"), "w", encoding="utf-8") as f:
        json.dump(rig, f, indent=2)
    print(f"Built rig v2 for {char_name}: canvas=({w},{h}), neck_y={neck_y}, eye_y={avg_eye_y}, mouth_y={mouth_cy}, elbow_r=({arm_r_info['elbow_x']},{arm_r_info['elbow_y']})")
    return rig


def rotate_around_pivot(part_img: Image.Image, pivot_local: tuple[int, int], angle_deg: float) -> tuple[Image.Image, tuple[int, int]]:
    w, h = part_img.size
    r = int(math.ceil(math.hypot(w, h))) + 10
    big = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0))
    big.paste(part_img, (r - pivot_local[0], r - pivot_local[1]), part_img)
    rot = big.rotate(-angle_deg, resample=Image.Resampling.BICUBIC)
    return rot, (r, r)


def render_assembled(rig: dict, pose: dict, mouth_open: bool = False, blink: bool = False) -> Image.Image:
    cw, ch = rig["canvas"]["width"], rig["canvas"]["height"]
    canvas = Image.new("RGBA", (cw + 220, ch + 120), (0, 0, 0, 0))
    ox, oy = 110, 60

    parts = rig["parts"]
    order = sorted(parts.keys(), key=lambda k: parts[k]["z_index"])

    transforms: dict[str, tuple[float, float, float]] = {}
    for name in order:
        p = parts[name]
        ang = pose.get(name, 0.0)
        pg = p["pivot_global"]
        if p["parent"] in ("arm_r_upper", "arm_l_upper"):
            par = parts[p["parent"]]
            pang = pose.get(p["parent"], 0.0)
            dx = pg["x"] - par["pivot_global"]["x"]
            dy = pg["y"] - par["pivot_global"]["y"]
            rad = math.radians(pang)
            rx = dx * math.cos(rad) - dy * math.sin(rad)
            ry = dx * math.sin(rad) + dy * math.cos(rad)
            gx = par["pivot_global"]["x"] + rx
            gy = par["pivot_global"]["y"] + ry
            transforms[name] = (gx, gy, pang + ang)
        else:
            transforms[name] = (pg["x"], pg["y"], ang)

    for name in order:
        p = parts[name]
        fpath = rig["head_mouthless"] if (name == "head" and mouth_open) else p["file"]
        im = Image.open(os.path.join(r"d:\praktik Grafika Komputer\grafika", fpath.replace("/", os.sep))).convert("RGBA")

        if name == "head" and mouth_open:
            draw = ImageDraw.Draw(im)
            m = rig["face"]["mouth_head_local"]
            mx, my = m["cx"], m["cy"]
            draw.ellipse([mx - 15, my - 9, mx + 15, my + 12], fill=(92, 24, 32, 255), outline=(42, 24, 22, 255), width=3)
            draw.chord([mx - 11, my - 8, mx + 11, my - 1], 180, 360, fill=(255, 253, 249, 255))
            draw.chord([mx - 9, my + 2, mx + 9, my + 11], 0, 180, fill=(232, 112, 122, 255))

        if name == "head" and blink:
            draw = ImageDraw.Draw(im)
            hex_c = rig["face"]["skin_color_hex"].lstrip("#")
            skin_c = tuple(int(hex_c[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
            for eye_key in ("right_eye_head_local", "left_eye_head_local"):
                e = rig["face"][eye_key]
                draw.ellipse([e["cx"] - e["rx"], e["cy"] - e["ry"], e["cx"] + e["rx"], e["cy"] + e["ry"]], fill=skin_c)
                draw.arc([e["cx"] - e["rx"] + 2, e["cy"] - 3, e["cx"] + e["rx"] - 2, e["cy"] + 10], 15, 165, fill=(42, 24, 22, 255), width=4)

        rot, (rp_x, rp_y) = rotate_around_pivot(im, (p["pivot_local"]["x"], p["pivot_local"]["y"]), transforms[name][2])
        gx, gy, _ = transforms[name]
        canvas.paste(rot, (int(round(ox + gx - rp_x)), int(round(oy + gy - rp_y))), rot)

    return canvas


def build_preview(leo_rig: dict, mia_rig: dict):
    cell = 24
    pw, ph = 1800, 1650
    bg = Image.new("RGBA", (pw, ph), (225, 225, 225, 255))
    d = ImageDraw.Draw(bg)
    for y in range(0, ph, cell):
        for x in range(0, pw, cell):
            if ((x // cell) + (y // cell)) % 2 == 1:
                d.rectangle([x, y, x + cell - 1, y + cell - 1], fill=(200, 200, 200, 255))

    def paste_fit(im: Image.Image, box: tuple[int, int, int, int], label: str):
        x0, y0, bw, bh = box
        cp = im.copy()
        cp.thumbnail((bw - 20, bh - 44), Image.Resampling.LANCZOS)
        bg.paste(cp, (x0 + (bw - cp.width) // 2, y0 + 10 + (bh - 44 - cp.height) // 2), cp)
        d.rectangle([x0 + 8, y0 + bh - 30, x0 + bw - 8, y0 + bh - 6], fill=(20, 26, 40, 225))
        d.text((x0 + 16, y0 + bh - 24), label, fill=(255, 255, 255, 255))

    def draw_landmarks_overlay(rig: dict) -> Image.Image:
        im = Image.open(os.path.join(r"d:\praktik Grafika Komputer\grafika", rig["full_apose"].replace("/", os.sep))).convert("RGBA")
        dr = ImageDraw.Draw(im)
        for name, p in rig["parts"].items():
            px, py = p["pivot_global"]["x"], p["pivot_global"]["y"]
            dr.ellipse([px - 7, py - 7, px + 7, py + 7], fill=(239, 68, 68, 255), outline=(255, 255, 255, 255), width=2)
        for ek in ("left_eye_global", "right_eye_global"):
            e = rig["face"][ek]
            dr.rectangle([e["cx"] - e["rx"], e["cy"] - e["ry"], e["cx"] + e["rx"], e["cy"] + e["ry"]], outline=(59, 130, 246, 255), width=3)
        m = rig["face"]["mouth_global"]
        dr.rectangle([m["cx"] - m["width"] // 2, m["cy"] - m["height"] // 2, m["cx"] + m["width"] // 2, m["cy"] + m["height"] // 2], outline=(34, 197, 94, 255), width=3)
        return im

    paste_fit(draw_landmarks_overlay(leo_rig), (0, 0, 900, 550), "Leo v2 Joints (red) + Eyes (blue) + Mouth (green)")
    paste_fit(draw_landmarks_overlay(mia_rig), (900, 0, 900, 550), "Mia v2 Joints (red) + Eyes (blue) + Mouth (green)")
    paste_fit(
        render_assembled(leo_rig, {"arm_r_upper": -28, "arm_r_lower": 16, "arm_l_upper": 28, "arm_l_lower": -16}),
        (0, 550, 900, 550),
        "Leo v2 Relaxed Idle Pose (arms folded down)",
    )
    paste_fit(
        render_assembled(mia_rig, {"arm_r_upper": -8, "arm_r_lower": 8, "arm_l_upper": 8, "arm_l_lower": -8}),
        (900, 550, 900, 550),
        "Mia v2 Relaxed Idle Pose (arms folded down)",
    )

    leo_anim = {"head": -6, "arm_r_upper": 45, "arm_r_lower": 55, "arm_l_upper": 28, "arm_l_lower": -16}
    mia_anim = {"head": 6, "arm_l_upper": -45, "arm_l_lower": -55, "arm_r_upper": -8, "arm_r_lower": 8}
    paste_fit(render_assembled(leo_rig, leo_anim, mouth_open=True, blink=False), (0, 1100, 900, 550), "Leo v2 Animated (wave + relaxed arm + mouth)")
    paste_fit(render_assembled(mia_rig, mia_anim, mouth_open=True, blink=True), (900, 1100, 900, 550), "Mia v2 Animated (wave + relaxed arm + mouth + blink)")

    out_path = os.path.join(OUT_RIG_DIR, "_rig_test_preview.png")
    bg.convert("RGB").save(out_path, "PNG")
    print(f"Saved {out_path}")


def main():
    leo_src = find_latest("leo_v2_apose_")
    mia_src = find_latest("mia_v2_apose_")
    leo_rig = build_rig_for_character("leo", leo_src)
    mia_rig = build_rig_for_character("mia", mia_src)
    build_preview(leo_rig, mia_rig)


if __name__ == "__main__":
    main()
