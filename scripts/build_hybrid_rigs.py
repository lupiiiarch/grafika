"""Build v3 3/4 multi-pose hybrid rigs for Leo & Mia from v3 character pose sheets."""

import json
import math
import os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ARTIFACT_DIR = r"C:\Users\USER\.gemini\antigravity\brain\b00768e3-4a07-4d24-87ac-8b670a80842e"
LEO_SHEET = os.path.join(ARTIFACT_DIR, "leo_v3_sheet_1795934249661.jpg")
MIA_SHEET = os.path.join(ARTIFACT_DIR, "mia_v3_sheet_1795934234884.jpg")
OUT_V3_DIR = r"d:\praktik Grafika Komputer\grafika\assets_2d\rig_v3"

CANVAS_W = 680
CANVAS_H = 1000
GROUND_PAD = 24
INNER_H = CANVAS_H - 2 * GROUND_PAD  # 952
ANCHOR_CX = CANVAS_W // 2  # 340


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
            if sz > 300:
                keep[idx] = True
        arr[~keep[labeled], 3] = 0.0

    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def find_grid_cuts(sheet: Image.Image, cols: int, rows: int) -> tuple[list[int], list[int]]:
    """Find clean green-background gutter coordinates separating rows and columns."""
    arr = np.array(sheet.convert("RGB"), dtype=np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    fg = ~((g > 110.0) & ((g - np.maximum(r, b)) > 42.0))
    sh, sw = fg.shape

    row_counts = fg.sum(axis=1)
    y_cuts = [0]
    for r_idx in range(1, rows):
        nom = int(round(r_idx * sh / rows))
        lo, hi = max(1, nom - int(0.12 * sh)), min(sh - 1, nom + int(0.12 * sh))
        best_y = lo + int(np.argmin(row_counts[lo:hi]))
        y_cuts.append(best_y)
    y_cuts.append(sh)

    # Return per-row x_cuts because 4x2 sheets can stagger poses slightly between rows
    per_row_x_cuts = []
    for r_idx in range(rows):
        band = fg[y_cuts[r_idx]:y_cuts[r_idx + 1], :]
        col_counts = band.sum(axis=0)
        xs = [0]
        for c_idx in range(1, cols):
            nom = int(round(c_idx * sw / cols))
            lo, hi = max(1, nom - int(0.08 * sw)), min(sw - 1, nom + int(0.08 * sw))
            best_x = lo + int(np.argmin(col_counts[lo:hi]))
            xs.append(best_x)
        xs.append(sw)
        per_row_x_cuts.append(xs)

    return per_row_x_cuts, y_cuts


def extract_normalized_cell(
    sheet: Image.Image,
    per_row_x_cuts: list[list[int]],
    y_cuts: list[int],
    col: int,
    row: int,
    flip_h: bool = False,
) -> Image.Image:
    box = (per_row_x_cuts[row][col], y_cuts[row], per_row_x_cuts[row][col + 1], y_cuts[row + 1])
    cell = sheet.crop(box)
    if flip_h:
        cell = cell.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    cleaned = chroma_key_green(cell)
    bbox = cleaned.getbbox()
    if not bbox:
        raise ValueError(f"Empty foreground in cell ({col}, {row})")
    cropped = cleaned.crop(bbox)
    w, h = cropped.size
    scale = INNER_H / h
    nw, nh = max(1, int(round(w * scale))), INNER_H
    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)

    # Anchor horizontally by feet/lower-legs center so planted stance stays fixed across poses
    rarr = np.array(resized)
    rfg = rarr[:, :, 3] > 40
    lower_xs = np.where(rfg[int(nh * 0.65):, :])[1]
    stance_cx = float(np.median(lower_xs)) if len(lower_xs) > 0 else nw / 2.0

    paste_x = int(round(ANCHOR_CX - stance_cx))
    paste_x = max(8, min(CANVAS_W - nw - 8, paste_x))
    paste_y = CANVAS_H - GROUND_PAD - nh

    canvas = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    canvas.paste(resized, (paste_x, paste_y), resized)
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


def inpaint_mouth(
    head_arr: np.ndarray,
    mouth_cx: int,
    mouth_cy: int,
    avg_eye_y_local: int,
    skin_rgb: np.ndarray,
) -> tuple[np.ndarray, int, int, int, int]:
    """Detect all mouth stroke/teeth/corner pixels below nose and replace with pure horizontal skin interpolation."""
    out = head_arr.copy().astype(np.float32)
    h, w, _ = out.shape
    rgb = out[:, :, :3]
    alpha = out[:, :, 3]

    # Protect outer jawline/face silhouette (>= 5px inside opaque foreground) and nose above mouth
    fg_eroded = ndimage.binary_erosion(alpha > 200, iterations=5)
    nose_limit_y = max(avg_eye_y_local + 38, mouth_cy - 11)

    x0 = max(0, mouth_cx - 34)
    x1 = min(w, mouth_cx + 35)
    y0 = max(nose_limit_y, mouth_cy - 14)
    y1 = min(h, mouth_cy + 19)

    skin_f = skin_rgb.astype(np.float32)[None, None, :]
    skin_dist = np.linalg.norm(rgb - skin_f, axis=2)

    roi_mask = np.zeros((h, w), dtype=bool)
    roi_mask[y0:y1, x0:x1] = True
    non_skin = roi_mask & fg_eroded & (skin_dist > 17.5)

    # Keep connected components belonging to the mouth (exclude chin/thumb outlines separated by skin)
    labeled, n_comp = ndimage.label(non_skin)
    mouth_px = np.zeros((h, w), dtype=bool)
    for lbl in range(1, n_comp + 1):
        cy_pts, cx_pts = np.where(labeled == lbl)
        c_y = float(np.mean(cy_pts))
        c_x = float(np.mean(cx_pts))
        if abs(c_y - mouth_cy) <= 13.0 and abs(c_x - mouth_cx) <= 30.0:
            mouth_px |= (labeled == lbl)

    if mouth_px.any():
        mys, mxs = np.where(mouth_px)
        det_cx = int(round(0.5 * (mxs.min() + mxs.max())))
        det_cy = int(round(0.5 * (mys.min() + mys.max())))
        new_cx = int(np.clip(det_cx, mouth_cx - 12, mouth_cx + 12))
        new_cy = int(np.clip(det_cy, mouth_cy - 10, mouth_cy + 10))
        span_w = int(mxs.max() - mxs.min() + 1)
        span_h = int(mys.max() - mys.min() + 1)
    else:
        new_cx, new_cy = mouth_cx, mouth_cy
        span_w, span_h = 34, 14

    # Tight core ellipse + 3px dilation around detected mouth pixels, strictly below nose & inside face
    yy, xx = np.mgrid[0:h, 0:w]
    rx = max(18.0, span_w * 0.5 + 4.0)
    ry = max(8.0, span_h * 0.5 + 3.0)
    core_ell = (((xx - new_cx) / rx) ** 2 + ((yy - new_cy) / ry) ** 2) <= 1.0
    inpaint_mask = ndimage.binary_dilation(mouth_px, iterations=3) | core_ell
    inpaint_mask &= fg_eroded & (yy >= nose_limit_y) & (yy < min(h, new_cy + 20))

    # Pure horizontal skin interpolation per row using clean skin samples outside inpaint_mask
    clean_skin = fg_eroded & (~inpaint_mask) & (skin_dist <= 22.0)
    interp_rgb = rgb.copy()

    rows_active = np.where(inpaint_mask.any(axis=1))[0]
    for y in rows_active:
        for rx0, rx1 in row_runs(inpaint_mask[y], min_len=1):
            l_cand = [rgb[y, x] for x in range(max(0, rx0 - 6), rx0) if clean_skin[y, x]]
            r_cand = [rgb[y, x] for x in range(rx1 + 1, min(w, rx1 + 7)) if clean_skin[y, x]]
            if l_cand and r_cand:
                l_col = np.median(l_cand, axis=0)
                r_col = np.median(r_cand, axis=0)
            elif l_cand:
                l_col = r_col = np.median(l_cand, axis=0)
            elif r_cand:
                l_col = r_col = np.median(r_cand, axis=0)
            else:
                l_col = r_col = skin_rgb.astype(np.float32)

            run_w = max(1, rx1 - rx0)
            for x in range(rx0, rx1 + 1):
                u = (x - rx0) / run_w
                interp_rgb[y, x] = (1.0 - u) * l_col + u * r_col

    # Soft 1.5px boundary feather; interior of mouth (> 1.5px inside mask) gets 100% replaced
    dist_in = ndimage.distance_transform_edt(inpaint_mask)
    blend = np.clip(dist_in / 1.8, 0.0, 1.0)[:, :, None]
    out[:, :, :3] = rgb * (1.0 - blend) + interp_rgb * blend
    return np.clip(out, 0, 255).astype(np.uint8), new_cx, new_cy, max(36, span_w + 8), max(22, span_h + 6)


def find_face_landmarks(arr: np.ndarray, top_y: int, char_h: int, neck_cx: int, neck_y: int, facing: str) -> dict:
    h, w, _ = arr.shape
    rgb = arr[:, :, :3].astype(np.float32)
    lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    fg = arr[:, :, 3] > 30

    skin_mask = (
        fg
        & (rgb[:, :, 0] > 140)
        & (rgb[:, :, 0] > rgb[:, :, 1] + 10)
        & (rgb[:, :, 1] > rgb[:, :, 2] + 4)
    )
    upper_skin_xs = np.where(skin_mask[top_y:neck_y, :])[1]
    skin_cx = int(np.median(upper_skin_xs)) if len(upper_skin_xs) > 0 else neck_cx

    eye_y0 = max(0, neck_y - 115)
    eye_y1 = max(eye_y0 + 10, neck_y - 48)
    sclera_mask = (
        fg
        & (rgb[:, :, 0] > 205)
        & (rgb[:, :, 1] > 205)
        & (rgb[:, :, 2] > 205)
        & ((np.max(rgb, axis=2) - np.min(rgb, axis=2)) < 38)
    )
    sclera_near = ndimage.binary_dilation(sclera_mask, iterations=5)

    def find_eye(x0: int, x1: int) -> dict | None:
        x0, x1 = max(0, x0), min(w, x1)
        dark = fg[eye_y0:eye_y1, x0:x1] & (lum[eye_y0:eye_y1, x0:x1] < 105)
        scl = sclera_near[eye_y0:eye_y1, x0:x1]
        labeled, n = ndimage.label(dark)
        best = None
        best_score = -1.0
        for lbl in range(1, n + 1):
            ey, ex = np.where(labeled == lbl)
            area = len(ey)
            if area < 18 or area > 650:
                continue
            scl_frac = float(np.mean(scl[ey, ex]))
            if scl_frac < 0.08:
                continue
            h_span = ey.max() - ey.min() + 1
            w_span = ex.max() - ex.min() + 1
            if h_span > 34 or w_span > 42:
                continue
            aspect_penalty = 1.0 if w_span <= h_span * 1.9 else 0.18
            score = area * (0.04 + scl_frac * 6.5) * aspect_penalty
            if score > best_score:
                best_score = score
                best = (ex.mean() + x0, ey.mean() + eye_y0, w_span, h_span)
        if best is None:
            return None
        cx, cy, ws, hs = best
        return {
            "cx": int(round(cx)),
            "cy": int(round(cy)),
            "rx": int(np.clip(ws * 0.86, 13, 22)),
            "ry": int(np.clip(hs * 0.85, 13, 20)),
        }

    # Viewer-left eye is at skin_cx - 48..skin_cx + 2 (or vice versa in 3/4)
    if facing == "right":
        eye_v_left = find_eye(skin_cx - 50, skin_cx + 4)
        eye_v_right = find_eye(skin_cx + 8, skin_cx + 56)
    else:
        eye_v_left = find_eye(skin_cx - 56, skin_cx - 8)
        eye_v_right = find_eye(skin_cx - 4, skin_cx + 50)

    if eye_v_left is None and eye_v_right is not None:
        eye_v_left = {
            "cx": int(2 * skin_cx - eye_v_right["cx"] - 4),
            "cy": eye_v_right["cy"],
            "rx": eye_v_right["rx"] + 1,
            "ry": eye_v_right["ry"],
        }
    elif eye_v_right is None and eye_v_left is not None:
        eye_v_right = {
            "cx": int(2 * skin_cx - eye_v_left["cx"] + 4),
            "cy": eye_v_left["cy"],
            "rx": max(13, eye_v_left["rx"] - 1),
            "ry": eye_v_left["ry"],
        }
    elif eye_v_left is None and eye_v_right is None:
        eye_v_left = {"cx": skin_cx - 22, "cy": neck_y - 84, "rx": 14, "ry": 15}
        eye_v_right = {"cx": skin_cx + 22, "cy": neck_y - 84, "rx": 14, "ry": 15}

    avg_eye_y = (eye_v_left["cy"] + eye_v_right["cy"]) // 2
    eye_v_left["cy"] = avg_eye_y
    eye_v_right["cy"] = avg_eye_y

    # 3/4 mouth X sits slightly toward the turned side from midpoint of eyes
    eye_mid_x = 0.5 * (eye_v_left["cx"] + eye_v_right["cx"])
    mouth_search_cx = int(round(eye_mid_x + (3 if facing == "right" else -3)))

    eye_to_neck = max(42, neck_y - avg_eye_y)
    m_y0 = avg_eye_y + max(42, int(0.50 * eye_to_neck))
    m_y1 = max(m_y0 + 10, min(avg_eye_y + 62, neck_y - 10))
    m_x0 = max(0, mouth_search_cx - 22)
    m_x1 = min(w, mouth_search_cx + 22)

    # Detect mouth crease OR teeth+outline in case of open teeth
    lip_redness = rgb[m_y0:m_y1, m_x0:m_x1, 0] - 0.5 * rgb[m_y0:m_y1, m_x0:m_x1, 1] - 0.5 * rgb[m_y0:m_y1, m_x0:m_x1, 2]
    crease = np.maximum(0.0, 180.0 - lum[m_y0:m_y1, m_x0:m_x1])
    teeth_white = np.where(
        (rgb[m_y0:m_y1, m_x0:m_x1, 0] > 215)
        & (rgb[m_y0:m_y1, m_x0:m_x1, 1] > 215)
        & (rgb[m_y0:m_y1, m_x0:m_x1, 2] > 215),
        120.0,
        0.0,
    )
    strength = crease + 0.8 * np.maximum(0.0, lip_redness) + teeth_white
    row_strength = np.mean(strength, axis=1)
    mouth_cy = m_y0 + int(np.argmax(row_strength))

    # Refine mouth_cx around mouth_search_cx using the central crease band
    band = strength[max(0, mouth_cy - m_y0 - 2):min(strength.shape[0], mouth_cy - m_y0 + 3), :]
    col_strength = np.sum(band, axis=0)
    if col_strength.sum() > 0:
        xs_band = np.arange(m_x0, m_x1)
        near = (xs_band >= mouth_search_cx - 10) & (xs_band <= mouth_search_cx + 10)
        mouth_cx = int(round(np.average(xs_band[near], weights=np.maximum(0.01, col_strength[near]))))
    else:
        mouth_cx = mouth_search_cx

    has_teeth = bool(teeth_white[max(0, mouth_cy - m_y0 - 6):min(teeth_white.shape[0], mouth_cy - m_y0 + 7), :].sum() > 600.0)
    if has_teeth:
        # Center mouth_cx across the entire bright teeth + outline span
        t_rows = np.any(teeth_white > 0, axis=0)
        if t_rows.any():
            txs = np.where(t_rows)[0] + m_x0
            mouth_cx = int(round(0.5 * (txs.min() + txs.max())))
            mouth_w = int(max(46, (txs.max() - txs.min()) + 20))
        else:
            mouth_w = 48
        mouth_h = 26
    else:
        mouth_w = 40
        mouth_h = 22

    cheek_y = min(neck_y - 10, avg_eye_y + max(eye_v_left["ry"], eye_v_right["ry"]) + 12)
    cheek_x = (eye_v_left["cx"] if facing == "right" else eye_v_right["cx"])
    cheek_patch = rgb[cheek_y - 3:cheek_y + 3, max(0, cheek_x - 3):min(w, cheek_x + 3)]
    skin_rgb = np.median(cheek_patch.reshape(-1, 3), axis=0).astype(int)
    skin_hex = "#{:02X}{:02X}{:02X}".format(*skin_rgb)

    return {
        "skin_cx": skin_cx,
        "left_eye": eye_v_right if facing == "right" else eye_v_left,
        "right_eye": eye_v_left if facing == "right" else eye_v_right,
        "viewer_left_eye": eye_v_left,
        "viewer_right_eye": eye_v_right,
        "mouth": {"cx": mouth_cx, "cy": mouth_cy, "width": mouth_w, "height": mouth_h},
        "skin_rgb": skin_rgb.tolist(),
        "skin_color_hex": skin_hex,
        "has_teeth": has_teeth,
    }


def build_pose_part(char_name: str, pose_id: str, canvas: Image.Image, facing: str, hand_touches_head: bool) -> dict:
    out_dir = os.path.join(OUT_V3_DIR, char_name, pose_id)
    os.makedirs(out_dir, exist_ok=True)
    canvas.save(os.path.join(out_dir, "full.png"), "PNG")

    arr = np.array(canvas)
    h, w, _ = arr.shape
    fg = arr[:, :, 3] > 30
    yy, xx = np.mgrid[0:h, 0:w]
    ys, xs = np.where(fg)
    top_y, bot_y = int(ys.min()), int(ys.max())
    char_h = bot_y - top_y

    rgb = arr[:, :, :3].astype(np.float32)
    skin_mask = (
        fg
        & (rgb[:, :, 0] > 140)
        & (rgb[:, :, 0] > rgb[:, :, 1] + 10)
        & (rgb[:, :, 1] > rgb[:, :, 2] + 4)
    )
    upper_skin_xs = np.where(skin_mask[top_y:top_y + int(0.30 * char_h), :])[1]
    approx_face_cx = int(np.median(upper_skin_xs)) if len(upper_skin_xs) > 0 else ANCHOR_CX

    # Detect neck_y: narrowest run containing approx_face_cx in [0.16..0.32]*char_h
    best_neck_y = top_y + int(0.24 * char_h)
    best_neck_w = 10**9
    best_neck_span = (approx_face_cx - 22, approx_face_cx + 22)
    for y in range(top_y + int(0.16 * char_h), top_y + int(0.32 * char_h)):
        # In Mia warn/warm or Leo hot_tired, a raised arm might make a second run; find run containing approx_face_cx
        for rx0, rx1 in row_runs(fg[y], min_len=12):
            if rx0 <= approx_face_cx <= rx1:
                rw = rx1 - rx0
                if rw < best_neck_w:
                    best_neck_w = rw
                    best_neck_y = y
                    best_neck_span = (rx0, rx1)
                break

    neck_y = best_neck_y
    if char_name == "leo" and pose_id == "hot_tired":
        neck_y = max(neck_y, top_y + int(0.215 * char_h))
    neck_cx = (best_neck_span[0] + best_neck_span[1]) // 2

    face = find_face_landmarks(arr, top_y, char_h, neck_cx, neck_y, facing)

    # Cut head vs body
    if hand_touches_head:
        # Keep clean seam just around head/hair without cutting raised forearm in half
        # For poses where hand touches chin/forehead, allow only subtle micro-nod on head,
        # and clip left-far forearm out of head_mask so forearm doesn't detach
        head_cand = fg & (yy <= neck_y + 4)
        # Remove any separated component not touching head center
        labeled, _ = ndimage.label(head_cand)
        hlbl = int(labeled[max(0, neck_y - 60), face["skin_cx"]])
        if hlbl == 0:
            hlbl = int(labeled[max(0, neck_y - 30), neck_cx])
        head_mask = (labeled == hlbl)
        # Trim lower neck below neck_y + 2 outside narrow neck column
        head_mask &= ((yy <= neck_y - 10) | (np.abs(xx - neck_cx) <= 44))
    else:
        head_cand = fg & (yy <= neck_y + 4)
        labeled, _ = ndimage.label(head_cand)
        hlbl = int(labeled[max(0, neck_y - 60), face["skin_cx"]])
        if hlbl == 0:
            hlbl = int(labeled[max(0, neck_y - 30), neck_cx])
        head_mask = (labeled == hlbl)
        # Keep ponytail / hair behind head cleanly included, trim torso shoulders
        head_mask &= ((yy <= neck_y) | (np.abs(xx - neck_cx) <= 34))

    # Body keeps everything below neck_y - 10 so collar/neck overlap cleanly behind head
    # AND removes the upper skull so head tilt never reveals a double head underneath!
    body_mask = fg & (~head_mask | (yy >= neck_y - 10))
    if not hand_touches_head:
        # In normal poses, strip the head pixels cleanly down to neck_y - 8 inside neck column
        body_mask &= ((yy >= neck_y - 8) | (~head_mask))

    def save_cropped(filename: str, mask: np.ndarray) -> tuple[str, dict]:
        part = arr.copy()
        part[~mask, 3] = 0
        im = Image.fromarray(part, "RGBA")
        bbox = im.getbbox()
        if not bbox:
            raise ValueError(f"Empty {filename} in {char_name}/{pose_id}")
        x0, y0, x1, y1 = bbox
        im.crop(bbox).save(os.path.join(out_dir, filename), "PNG")
        return filename, {
            "file": f"assets_2d/rig_v3/{char_name}/{pose_id}/{filename}",
            "x": int(x0),
            "y": int(y0),
            "width": int(x1 - x0),
            "height": int(y1 - y0),
        }

    _, body_meta = save_cropped("body.png", body_mask)
    _, head_meta = save_cropped("head.png", head_mask)

    hx0, hy0 = head_meta["x"], head_meta["y"]
    head_im = Image.open(os.path.join(out_dir, "head.png")).convert("RGBA")
    m_local_cx = face["mouth"]["cx"] - hx0
    m_local_cy = face["mouth"]["cy"] - hy0
    eye_local_y = face["viewer_left_eye"]["cy"] - hy0
    skin_rgb_arr = np.array(face["skin_rgb"], dtype=np.float32)

    mouthless_arr, m_local_cx, m_local_cy, det_mw, det_mh = inpaint_mouth(
        np.array(head_im),
        m_local_cx,
        m_local_cy,
        eye_local_y,
        skin_rgb_arr,
    )
    Image.fromarray(mouthless_arr, "RGBA").save(os.path.join(out_dir, "head_mouthless.png"), "PNG")

    # If head had open teeth (Leo shocked), replace head.png with clean mouthless base so Remotion renders closed/shocked SVG instead
    if face["has_teeth"]:
        Image.fromarray(mouthless_arr, "RGBA").save(os.path.join(out_dir, "head.png"), "PNG")

    pivot_global = {"x": int(neck_cx), "y": int(neck_y)}
    pivot_local = {"x": int(neck_cx - hx0), "y": int(neck_y - hy0)}

    return {
        "pose": pose_id,
        "facing": facing,
        "hand_touches_head": hand_touches_head,
        "head_tilt_scale": 0.25 if hand_touches_head else 1.0,
        "has_teeth_cleaned": face["has_teeth"],
        "full": f"assets_2d/rig_v3/{char_name}/{pose_id}/full.png",
        "body": body_meta,
        "head": {
            **head_meta,
            "mouthless_file": f"assets_2d/rig_v3/{char_name}/{pose_id}/head_mouthless.png",
            "pivot_global": pivot_global,
            "pivot_local": pivot_local,
        },
        "face": {
            "viewer_left_eye_head_local": {
                "cx": face["viewer_left_eye"]["cx"] - hx0,
                "cy": face["viewer_left_eye"]["cy"] - hy0,
                "rx": face["viewer_left_eye"]["rx"],
                "ry": face["viewer_left_eye"]["ry"],
            },
            "viewer_right_eye_head_local": {
                "cx": face["viewer_right_eye"]["cx"] - hx0,
                "cy": face["viewer_right_eye"]["cy"] - hy0,
                "rx": face["viewer_right_eye"]["rx"],
                "ry": face["viewer_right_eye"]["ry"],
            },
            "mouth_head_local": {
                "cx": m_local_cx,
                "cy": m_local_cy,
                "width": max(face["mouth"]["width"], det_mw),
                "height": max(face["mouth"]["height"], det_mh),
            },
            "skin_color_hex": face["skin_color_hex"],
        },
    }


def render_preview(all_poses: list[tuple[str, str, dict]]):
    cols = 4
    rows = 2
    cw, ch = 360, 520
    board = Image.new("RGBA", (cols * cw, rows * ch), (20, 26, 36, 255))
    draw = ImageDraw.Draw(board)

    for idx, (char_name, pose_id, meta) in enumerate(all_poses):
        r = idx // cols
        c = idx % cols
        ox, oy = c * cw, r * ch
        pose_dir = os.path.join(OUT_V3_DIR, char_name, pose_id)

        comp = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
        body_im = Image.open(os.path.join(pose_dir, "body.png")).convert("RGBA")
        head_im = Image.open(os.path.join(pose_dir, "head_mouthless.png")).convert("RGBA")

        bx, by = meta["body"]["x"], meta["body"]["y"]
        hx, hy = meta["head"]["x"], meta["head"]["y"]
        comp.alpha_composite(body_im, (bx, by))
        comp.alpha_composite(head_im, (hx, hy))

        # Overlay landmark debug boxes on full-res canvas before downscaling
        cdraw = ImageDraw.Draw(comp)
        px, py = meta["head"]["pivot_global"]["x"], meta["head"]["pivot_global"]["y"]
        cdraw.ellipse((px - 7, py - 7, px + 7, py + 7), fill=(255, 220, 40, 255), outline=(0, 0, 0, 255))

        for ek in ("viewer_left_eye_head_local", "viewer_right_eye_head_local"):
            e = meta["face"][ek]
            ex, ey = hx + e["cx"], hy + e["cy"]
            cdraw.rectangle((ex - e["rx"], ey - e["ry"], ex + e["rx"], ey + e["ry"]), outline=(0, 245, 255, 255), width=3)

        m = meta["face"]["mouth_head_local"]
        mx, my = hx + m["cx"], hy + m["cy"]
        cdraw.rectangle((mx - m["width"] // 2, my - m["height"] // 2, mx + m["width"] // 2, my + m["height"] // 2), outline=(255, 70, 120, 255), width=3)

        thumb = comp.resize((int(CANVAS_W * 0.48), int(CANVAS_H * 0.48)), Image.Resampling.LANCZOS)
        board.alpha_composite(thumb, (ox + (cw - thumb.width) // 2, oy + 26))
        draw.text((ox + 16, oy + 8), f"{char_name} / {pose_id} ({meta['facing']})", fill=(240, 246, 255, 255))

    out_path = os.path.join(OUT_V3_DIR, "_hybrid_rig_preview.png")
    board.save(out_path, "PNG")
    print(f"Saved preview -> {out_path}")


def main():
    os.makedirs(OUT_V3_DIR, exist_ok=True)
    leo_src = Image.open(LEO_SHEET)
    mia_src = Image.open(MIA_SHEET)

    specs = {
        "leo": {
            "facing": "right",
            "sheet": leo_src,
            "cols": 4,
            "rows": 2,
            "poses": [
                ("idle_talk", 0, 0, False, False),
                ("hot_tired", 2, 0, False, True),
                ("think", 0, 1, False, True),
                ("shocked", 3, 1, False, False),
            ],
        },
        "mia": {
            "facing": "left",
            "sheet": mia_src,
            "cols": 2,
            "rows": 2,
            "poses": [
                ("idle_talk", 0, 0, False, False),
                ("explain", 1, 0, False, False),
                ("warn", 0, 1, True, False),
                ("warm", 1, 1, False, False),
            ],
        },
    }

    preview_items = []
    for char_name, cfg in specs.items():
        per_row_x_cuts, y_cuts = find_grid_cuts(cfg["sheet"], cfg["cols"], cfg["rows"])
        poses_dict = {}
        for pose_id, col, row, flip_h, hand_head in cfg["poses"]:
            canvas = extract_normalized_cell(cfg["sheet"], per_row_x_cuts, y_cuts, col, row, flip_h)
            meta = build_pose_part(char_name, pose_id, canvas, cfg["facing"], hand_head)
            poses_dict[pose_id] = meta
            preview_items.append((char_name, pose_id, meta))
            print(f"[{char_name}/{pose_id}] body=({meta['body']['width']}x{meta['body']['height']}), head=({meta['head']['width']}x{meta['head']['height']}), mouth_local=({meta['face']['mouth_head_local']['cx']},{meta['face']['mouth_head_local']['cy']}), teeth_cleaned={meta['has_teeth_cleaned']}")

        out_json = {
            "character": char_name,
            "facing": cfg["facing"],
            "canvas": {"width": CANVAS_W, "height": CANVAS_H, "anchor_cx": ANCHOR_CX, "ground_y": CANVAS_H - GROUND_PAD},
            "poses": poses_dict,
        }
        with open(os.path.join(OUT_V3_DIR, char_name, "poses.json"), "w", encoding="utf-8") as f:
            json.dump(out_json, f, indent=2)

    render_preview(preview_items)


if __name__ == "__main__":
    main()
