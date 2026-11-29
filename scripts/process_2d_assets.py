"""Process raw generated 2D sheets & backgrounds into clean transparent PNGs and 1920x1080 backgrounds."""

import glob
import os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage


ARTIFACT_DIR = r"C:\Users\USER\.gemini\antigravity\brain\b00768e3-4a07-4d24-87ac-8b670a80842e"
OUT_BASE = r"d:\praktik Grafika Komputer\grafika\assets_2d"


def find_latest(prefix: str) -> str:
    matches = sorted(glob.glob(os.path.join(ARTIFACT_DIR, f"{prefix}*.jpg")) +
                     glob.glob(os.path.join(ARTIFACT_DIR, f"{prefix}*.png")))
    if not matches:
        raise FileNotFoundError(f"No generated file found for prefix '{prefix}' in {ARTIFACT_DIR}")
    return matches[-1]


def resize_bg(src_path: str, dst_path: str, size=(1920, 1080)):
    img = Image.open(src_path).convert("RGB")
    resized = img.resize(size, Image.Resampling.LANCZOS)
    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    resized.save(dst_path, "PNG")
    print(f"Saved background: {dst_path} ({resized.size})")


def chroma_key_green(quad: Image.Image) -> Image.Image:
    """Remove #00FF00 background cleanly without punching holes in yellow shorts or blue clothes."""
    arr = np.array(quad.convert("RGBA"), dtype=np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    # Green excess over max(R, B)
    g_excess = g - np.maximum(r, b)
    # Candidate chroma-green pixels
    is_bg = (g > 110.0) & (g_excess > 42.0)

    # Flood-fill from outer border through loose green region so interior tiny green gaps stay intact too
    loose_bg = (g > 90.0) & (g_excess > 26.0)
    h, w = loose_bg.shape
    seed = np.zeros_like(loose_bg, dtype=bool)
    seed[0, :] = True
    seed[-1, :] = True
    seed[:, 0] = True
    seed[:, -1] = True
    edge_bg = ndimage.binary_propagation(seed & loose_bg, mask=loose_bg)

    bg_mask = is_bg | edge_bg

    # Soft alpha transition on 1-2px fringe
    dist_to_fg = ndimage.distance_transform_edt(bg_mask)
    alpha = np.where(bg_mask, 0.0, 255.0)

    # Feather immediate boundary pixels with partial green excess
    border_fg = (~bg_mask) & ndimage.binary_dilation(bg_mask, iterations=2)
    fringe_factor = np.clip((g_excess - 8.0) / 38.0, 0.0, 1.0)
    alpha = np.where(border_fg & (g_excess > 12.0), 255.0 * (1.0 - 0.85 * fringe_factor), alpha)

    # Green spill suppression on edge pixels
    spill_mask = (~bg_mask) & ndimage.binary_dilation(bg_mask, iterations=2) & (g > np.maximum(r, b))
    arr[:, :, 1] = np.where(spill_mask, np.minimum(g, np.maximum(r, b) + 6.0), g)
    arr[:, :, 3] = np.clip(alpha, 0, 255)

    # Remove tiny isolated specks
    fg = arr[:, :, 3] > 20
    labeled, num = ndimage.label(fg)
    if num > 1:
        sizes = ndimage.sum(fg, labeled, range(1, num + 1))
        keep = np.zeros(num + 1, dtype=bool)
        for idx, sz in enumerate(sizes, start=1):
            if sz > 120:
                keep[idx] = True
        arr[~keep[labeled], 3] = 0.0

    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def chroma_key_magenta(quad: Image.Image) -> Image.Image:
    """Remove #FF00FF background cleanly (including inside Saturn's rings) without hurting red Mars."""
    arr = np.array(quad.convert("RGBA"), dtype=np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    # Magenta has BOTH R and B significantly higher than G
    m_excess = np.minimum(r, b) - g
    bg_mask = (r > 130.0) & (b > 130.0) & (m_excess > 42.0)

    border_fg = (~bg_mask) & ndimage.binary_dilation(bg_mask, iterations=2)
    fringe_factor = np.clip((m_excess - 10.0) / 36.0, 0.0, 1.0)
    alpha = np.where(bg_mask, 0.0, 255.0)
    alpha = np.where(border_fg & (m_excess > 12.0), 255.0 * (1.0 - 0.85 * fringe_factor), alpha)

    # Magenta spill suppression on edge pixels
    spill_mask = border_fg & (m_excess > 4.0)
    cap = g + 8.0
    arr[:, :, 0] = np.where(spill_mask & (r > b * 0.85), np.minimum(r, np.maximum(cap, r * 0.72)), r)
    arr[:, :, 2] = np.where(spill_mask & (b > r * 0.85), np.minimum(b, np.maximum(cap, b * 0.72)), b)
    arr[:, :, 3] = np.clip(alpha, 0, 255)

    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def crop_and_fit(img: Image.Image, target_height: int | None = None, canvas_square: int | None = None, pad: int = 24) -> Image.Image:
    bbox = img.getbbox()
    if bbox is None:
        raise ValueError("Empty image after chroma keying!")
    cropped = img.crop(bbox)
    w, h = cropped.size
    if target_height is not None:
        inner_h = target_height - 2 * pad
        scale = inner_h / h
        nw, nh = max(1, int(round(w * scale))), inner_h
        resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
        out = Image.new("RGBA", (nw + 2 * pad, target_height), (0, 0, 0, 0))
        out.paste(resized, (pad, pad), resized)
        return out
    if canvas_square is not None:
        inner = canvas_square - 2 * pad
        scale = min(inner / w, inner / h)
        nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
        resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
        out = Image.new("RGBA", (canvas_square, canvas_square), (0, 0, 0, 0))
        out.paste(resized, ((canvas_square - nw) // 2, (canvas_square - nh) // 2), resized)
        return out
    return cropped


def split_2x2(path: str) -> list[Image.Image]:
    img = Image.open(path).convert("RGBA")
    w, h = img.size
    mx, my = w // 2, h // 2
    return [
        img.crop((0, 0, mx, my)),       # top-left
        img.crop((mx, 0, w, my)),       # top-right
        img.crop((0, my, mx, h)),       # bottom-left
        img.crop((mx, my, w, h)),       # bottom-right
    ]


def make_checkerboard(w: int, h: int, cell: int = 24) -> Image.Image:
    bg = Image.new("RGBA", (w, h), (225, 225, 225, 255))
    draw = ImageDraw.Draw(bg)
    for y in range(0, h, cell):
        for x in range(0, w, cell):
            if ((x // cell) + (y // cell)) % 2 == 1:
                draw.rectangle([x, y, x + cell - 1, y + cell - 1], fill=(195, 195, 195, 255))
    return bg


def main():
    bg_polluted_src = find_latest("bg_city_polluted_")
    bg_clean_src = find_latest("bg_city_clean_")
    leo_src = find_latest("leo_sheet_")
    mia_src = find_latest("mia_sheet_")
    planets_src = find_latest("planets_sheet_")

    resize_bg(bg_polluted_src, os.path.join(OUT_BASE, "backgrounds", "bg_city_polluted.png"))
    resize_bg(bg_clean_src, os.path.join(OUT_BASE, "backgrounds", "bg_city_clean.png"))

    char_dir = os.path.join(OUT_BASE, "characters")
    planet_dir = os.path.join(OUT_BASE, "planets")
    os.makedirs(char_dir, exist_ok=True)
    os.makedirs(planet_dir, exist_ok=True)

    leo_names = ["leo_normal.png", "leo_hot_cough.png", "leo_shocked.png", "leo_thinking.png"]
    mia_names = ["mia_normal.png", "mia_explaining.png", "mia_surprised.png", "mia_warm.png"]
    planet_names = ["planet_earth.png", "planet_venus.png", "planet_mars.png", "planet_saturn.png"]

    previews = []

    for q, name in zip(split_2x2(leo_src), leo_names):
        cleaned = crop_and_fit(chroma_key_green(q), target_height=900, pad=24)
        out = os.path.join(char_dir, name)
        cleaned.save(out, "PNG")
        print(f"Saved character: {out} ({cleaned.size})")
        previews.append((name, cleaned))

    for q, name in zip(split_2x2(mia_src), mia_names):
        cleaned = crop_and_fit(chroma_key_green(q), target_height=900, pad=24)
        out = os.path.join(char_dir, name)
        cleaned.save(out, "PNG")
        print(f"Saved character: {out} ({cleaned.size})")
        previews.append((name, cleaned))

    for q, name in zip(split_2x2(planets_src), planet_names):
        cleaned = crop_and_fit(chroma_key_magenta(q), canvas_square=800, pad=30)
        out = os.path.join(planet_dir, name)
        cleaned.save(out, "PNG")
        print(f"Saved planet: {out} ({cleaned.size})")
        previews.append((name, cleaned))

    # Build verification contact sheet (4 cols x 3 rows)
    cols, rows = 4, 3
    tile_w, tile_h = 420, 420
    sheet = make_checkerboard(cols * tile_w, rows * tile_h)
    draw = ImageDraw.Draw(sheet)
    for i, (label, im) in enumerate(previews):
        r_idx, c_idx = divmod(i, cols)
        x0, y0 = c_idx * tile_w, r_idx * tile_h
        thumb = im.copy()
        thumb.thumbnail((tile_w - 40, tile_h - 60), Image.Resampling.LANCZOS)
        px = x0 + (tile_w - thumb.width) // 2
        py = y0 + (tile_h - 30 - thumb.height) // 2
        sheet.paste(thumb, (px, py), thumb)
        draw.rectangle([x0 + 6, y0 + tile_h - 32, x0 + tile_w - 6, y0 + tile_h - 6], fill=(20, 24, 36, 220))
        draw.text((x0 + 14, y0 + tile_h - 26), label, fill=(255, 255, 255, 255))

    preview_path = os.path.join(OUT_BASE, "_preview_check.png")
    sheet.convert("RGB").save(preview_path, "PNG")
    print(f"Saved verification contact sheet: {preview_path}")


if __name__ == "__main__":
    main()
