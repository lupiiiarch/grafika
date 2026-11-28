"""
build_environments.py — Phase 5: 3D Environment Assets
FUN FACT TATA SURYA! Project
Blender 5.3.0 headless script

Builds and saves the following .blend files to assets/models/environments/:
  sun.blend          — Matahari (Scene 3)
  mercury.blend      — Merkurius (Scene 4)
  venus.blend        — Venus (Scene 4)
  earth.blend        — Bumi + Bulan (Scene 5)
  mars.blend         — Mars + Olympus Mons (Scene 5)
  jupiter.blend      — Jupiter + Great Red Spot (Scene 6)
  saturn.blend       — Saturnus + cincin (Scene 7)
  uranus.blend       — Uranus miring 98° (Scene 8)
  neptune.blend      — Neptunus (Scene 8)
  rocket.blend       — Roket + kokpit (Scene 1,2,9)
  space_bg.blend     — Latar angkasa / bintang (all scenes)
  solar_system.blend — Mini tata surya hologram (Scene 1)
  milky_way.blend    — Galaksi Bima Sakti spiral (Scene 1)

After each asset is saved a 1-frame preview render is written to:
  renders/preview/env_{name}.png
"""

import bpy
import bmesh
import math
import os
import sys

# ── Path setup ──────────────────────────────────────────────────────────────
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
ENV_DIR = os.path.join(PROJECT_DIR, "assets", "models", "environments")
PREV_DIR = os.path.join(PROJECT_DIR, "renders", "preview")
os.makedirs(ENV_DIR, exist_ok=True)
os.makedirs(PREV_DIR, exist_ok=True)

RENDER_W, RENDER_H = 960, 540
FPS = 24
TOTAL_FRAMES = int(365.18 * FPS) + 1   # ~8764 frames

# ── Utility helpers ──────────────────────────────────────────────────────────

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # clean up all collections and objects
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat)


def new_mat(name, color, alpha=1.0, metallic=0.0, roughness=0.5,
            emission=None, emission_strength=0.0, transparent=False):
    """Create a Principled BSDF material."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (400, 0)

    if transparent:
        bsdf = nodes.new("ShaderNodeBsdfTransparent")
        bsdf.location = (0, 0)
        bsdf.inputs["Color"].default_value = (*color[:3], 1.0)
        links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"
        if hasattr(mat, "shadow_method"):
            mat.shadow_method = "NONE"
        return mat

    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (0, 0)
    bsdf.inputs["Base Color"].default_value = (*color[:3], alpha)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if hasattr(bsdf.inputs, "Alpha"):
        bsdf.inputs["Alpha"].default_value = alpha

    if emission is not None:
        bsdf.inputs["Emission Color"].default_value = (*emission[:3], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength

    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if alpha < 1.0:
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"
        if hasattr(mat, "shadow_method"):
            mat.shadow_method = "NONE"
    return mat


def add_sphere(name, radius, location=(0, 0, 0), segments=48, rings=32):
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=radius, location=location,
        segments=segments, ring_count=rings
    )
    obj = bpy.context.active_object
    obj.name = name
    return obj


def add_camera(location, look_at=(0, 0, 0), name="Camera"):
    bpy.ops.object.camera_add(location=location)
    cam = bpy.context.active_object
    cam.name = name
    dx = look_at[0] - location[0]
    dy = look_at[1] - location[1]
    dz = look_at[2] - location[2]
    dist = math.sqrt(dx*dx + dy*dy + dz*dz)
    pitch = math.asin(-dz / dist) if dist > 0 else 0
    yaw = math.atan2(dx, -dy)
    cam.rotation_euler = (pitch + math.pi/2, 0, yaw)
    bpy.context.scene.camera = cam
    return cam


def add_sun_light(energy=3.0, location=(5, -5, 8)):
    bpy.ops.object.light_add(type="SUN", location=location)
    light = bpy.context.active_object
    light.data.energy = energy
    return light


def add_point_light(energy=500, location=(0, 0, 0), color=(1, 1, 1), name="Light"):
    bpy.ops.object.light_add(type="POINT", location=location)
    light = bpy.context.active_object
    light.name = name
    light.data.energy = energy
    light.data.color = color
    return light


def setup_render():
    scene = bpy.context.scene
    # Try engines in preference order
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "BLENDER_WORKBENCH"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            continue
    scene.render.resolution_x = RENDER_W
    scene.render.resolution_y = RENDER_H
    scene.render.resolution_percentage = 100
    scene.frame_start = 1
    scene.frame_end = TOTAL_FRAMES
    scene.render.fps = FPS
    # EEVEE settings (guarded for compatibility)
    eevee = getattr(scene, "eevee", None)
    if eevee is not None:
        for attr, val in [("use_bloom", True), ("bloom_intensity", 0.05),
                          ("use_gtao", True), ("gtao_distance", 0.2)]:
            if hasattr(eevee, attr):
                setattr(eevee, attr, val)


def render_preview(filepath):
    bpy.context.scene.frame_set(1)
    bpy.context.scene.render.filepath = filepath
    bpy.context.scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"  [RENDER] {filepath}")


def save_blend(filepath):
    bpy.ops.wm.save_as_mainfile(filepath=filepath)
    size_kb = os.path.getsize(filepath) / 1024
    print(f"  [SAVED] {filepath}  ({size_kb:.1f} KB)")


# ════════════════════════════════════════════════════════════════════════════
# ASSET BUILDERS
# ════════════════════════════════════════════════════════════════════════════

# ── 1. MATAHARI (SUN) ───────────────────────────────────────────────────────
def build_sun():
    print("\n[BUILD] sun.blend — Matahari")
    clear_scene()
    setup_render()

    # Main solar sphere
    sun = add_sphere("Sun_Core", radius=2.0, segments=64, rings=48)
    mat_sun = new_mat("Sun_Surface",
                      color=(1.0, 0.65, 0.05),
                      roughness=0.8,
                      emission=(1.0, 0.70, 0.10),
                      emission_strength=5.0)
    sun.data.materials.append(mat_sun)

    # Corona glow — slightly larger transparent sphere
    corona = add_sphere("Sun_Corona", radius=2.35, segments=32, rings=24)
    mat_corona = new_mat("Sun_Corona_Mat",
                         color=(1.0, 0.85, 0.3),
                         alpha=0.18,
                         roughness=1.0,
                         emission=(1.0, 0.8, 0.2),
                         emission_strength=2.5)
    corona.data.materials.append(mat_corona)

    # Outer glow
    glow = add_sphere("Sun_Outer_Glow", radius=2.8, segments=24, rings=16)
    mat_glow = new_mat("Sun_Glow_Mat",
                       color=(1.0, 0.6, 0.0),
                       alpha=0.07,
                       roughness=1.0,
                       emission=(1.0, 0.5, 0.0),
                       emission_strength=1.0)
    glow.data.materials.append(mat_glow)

    # Earth-scale comparison sphere (tiny, offset)
    earth_cmp = add_sphere("Earth_Scale_Ref", radius=0.0183, location=(2.6, 0, 0))
    mat_earth = new_mat("Earth_Blue", color=(0.1, 0.4, 0.9), roughness=0.3)
    earth_cmp.data.materials.append(mat_earth)

    # Point light at center to illuminate scene
    add_point_light(energy=5000, location=(0, 0, 0),
                    color=(1.0, 0.85, 0.5), name="Sun_Light")

    add_sun_light(energy=0.5)
    add_camera(location=(0, -7, 1.5), look_at=(0, 0, 0))

    # World background — deep space black
    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.01, 0.01, 0.03, 1.0)
        bg.inputs["Strength"].default_value = 0.0

    blend_path = os.path.join(ENV_DIR, "sun.blend")
    prev_path = os.path.join(PREV_DIR, "env_sun.png")
    save_blend(blend_path)
    render_preview(prev_path)


# ── 2. MERKURIUS ────────────────────────────────────────────────────────────
def build_mercury():
    print("\n[BUILD] mercury.blend — Merkurius")
    clear_scene()
    setup_render()

    mercury = add_sphere("Mercury", radius=1.0, segments=48, rings=32)
    mat_merc = new_mat("Mercury_Surface",
                       color=(0.55, 0.50, 0.46),
                       roughness=0.95,
                       metallic=0.1)
    mercury.data.materials.append(mat_merc)

    # Craters using small indented spheres (visual only)
    crater_positions = [
        (0.6, 0.6, 0.6), (-0.5, 0.7, 0.5), (0.0, -0.8, 0.6),
        (0.7, -0.5, 0.5), (-0.3, -0.6, 0.72), (0.5, 0.2, 0.84)
    ]
    for i, pos in enumerate(crater_positions):
        # normalize to surface
        length = math.sqrt(sum(v*v for v in pos))
        pos_n = tuple(v/length * 1.01 for v in pos)
        bpy.ops.mesh.primitive_cylinder_add(
            radius=0.05 + 0.03*i*0.4,
            depth=0.02,
            location=pos_n
        )
        crater = bpy.context.active_object
        crater.name = f"Mercury_Crater_{i}"
        mat_crater = new_mat(f"Crater_Mat_{i}",
                             color=(0.42, 0.38, 0.34), roughness=0.98)
        crater.data.materials.append(mat_crater)

    # Polar ice caps (blue-ish discs at north pole craters)
    bpy.ops.mesh.primitive_circle_add(radius=0.18, fill_type="TRIFAN",
                                      location=(0, 0, 1.03))
    ice_cap = bpy.context.active_object
    ice_cap.name = "Mercury_Polar_Ice"
    mat_ice = new_mat("Mercury_Ice", color=(0.7, 0.85, 1.0),
                      roughness=0.1, metallic=0.0,
                      emission=(0.6, 0.8, 1.0), emission_strength=0.8)
    ice_cap.data.materials.append(mat_ice)

    add_sun_light(energy=4.0, location=(8, -3, 2))
    add_camera(location=(0, -3.5, 0.8), look_at=(0, 0, 0))

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.005, 0.005, 0.015, 1.0)
        bg.inputs["Strength"].default_value = 0.0

    blend_path = os.path.join(ENV_DIR, "mercury.blend")
    prev_path = os.path.join(PREV_DIR, "env_mercury.png")
    save_blend(blend_path)
    render_preview(prev_path)


# ── 3. VENUS ────────────────────────────────────────────────────────────────
def build_venus():
    print("\n[BUILD] venus.blend — Venus")
    clear_scene()
    setup_render()

    venus = add_sphere("Venus", radius=1.0, segments=48, rings=32)
    mat_venus = new_mat("Venus_Surface",
                        color=(0.85, 0.55, 0.15), roughness=0.7, metallic=0.05)
    venus.data.materials.append(mat_venus)

    # Thick atmosphere haze
    atmo = add_sphere("Venus_Atmosphere", radius=1.12, segments=32, rings=24)
    mat_atmo = new_mat("Venus_Atmo",
                       color=(0.95, 0.70, 0.3), alpha=0.35,
                       roughness=1.0,
                       emission=(0.95, 0.65, 0.2), emission_strength=0.4)
    atmo.data.materials.append(mat_atmo)

    # Cloud layer
    cloud = add_sphere("Venus_Clouds", radius=1.08, segments=32, rings=24)
    mat_cloud = new_mat("Venus_Clouds_Mat",
                        color=(1.0, 0.85, 0.5), alpha=0.5, roughness=1.0)
    cloud.data.materials.append(mat_cloud)

    # Mountain peak with metallic frost highlight
    bpy.ops.mesh.primitive_cone_add(radius1=0.2, radius2=0.0, depth=0.35,
                                    location=(0.6, 0.5, 0.78))
    mtn = bpy.context.active_object
    mtn.name = "Venus_Maxwell_Montes"
    mat_mtn = new_mat("Venus_Mountain",
                      color=(0.7, 0.6, 0.4), roughness=0.6)
    mtn.data.materials.append(mat_mtn)

    # Metallic frost at peak
    bpy.ops.mesh.primitive_cone_add(radius1=0.07, radius2=0.0, depth=0.08,
                                    location=(0.6, 0.5, 0.95))
    frost = bpy.context.active_object
    frost.name = "Venus_Metallic_Frost"
    mat_frost = new_mat("Venus_Frost",
                        color=(0.85, 0.85, 0.75), metallic=0.8, roughness=0.15)
    frost.data.materials.append(mat_frost)

    add_sun_light(energy=3.0, location=(6, -4, 3))
    add_point_light(energy=200, location=(0, 0, 0),
                    color=(1.0, 0.7, 0.2), name="Venus_Glow")
    add_camera(location=(0, -3.5, 0.5), look_at=(0, 0, 0))

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.03, 0.01, 0.0, 1.0)
        bg.inputs["Strength"].default_value = 0.0

    blend_path = os.path.join(ENV_DIR, "venus.blend")
    prev_path = os.path.join(PREV_DIR, "env_venus.png")
    save_blend(blend_path)
    render_preview(prev_path)


# ── 4. BUMI (EARTH) ─────────────────────────────────────────────────────────
def build_earth():
    print("\n[BUILD] earth.blend — Bumi + Bulan")
    clear_scene()
    setup_render()

    # Earth
    earth = add_sphere("Earth", radius=1.0, segments=64, rings=48)
    mat_earth = new_mat("Earth_Ocean",
                        color=(0.08, 0.35, 0.80), roughness=0.4)
    earth.data.materials.append(mat_earth)

    # Land masses (second material mixed — simplified green patches)
    # Atmosphere glow
    atmo = add_sphere("Earth_Atmosphere", radius=1.07, segments=32, rings=24)
    mat_atmo = new_mat("Earth_Atmo",
                       color=(0.3, 0.6, 1.0), alpha=0.22, roughness=1.0,
                       emission=(0.4, 0.65, 1.0), emission_strength=0.3)
    atmo.data.materials.append(mat_atmo)

    # Cloud layer
    cloud = add_sphere("Earth_Clouds", radius=1.03, segments=48, rings=32)
    mat_cloud = new_mat("Earth_Clouds_Mat",
                        color=(0.95, 0.95, 1.0), alpha=0.4, roughness=1.0)
    cloud.data.materials.append(mat_cloud)

    # Equatorial bulge indicator ring
    bpy.ops.mesh.primitive_torus_add(
        major_radius=1.045, minor_radius=0.012,
        major_segments=48, minor_segments=12,
        location=(0, 0, 0)
    )
    ring = bpy.context.active_object
    ring.name = "Earth_Equator_Ring"
    mat_ring = new_mat("Equator_Ring",
                       color=(1.0, 0.9, 0.0), roughness=0.3,
                       emission=(1.0, 0.85, 0.0), emission_strength=1.5)
    ring.data.materials.append(mat_ring)

    # Moon
    moon = add_sphere("Moon", radius=0.273, location=(2.5, 0, 0), segments=32, rings=24)
    mat_moon = new_mat("Moon_Surface",
                       color=(0.60, 0.58, 0.55), roughness=0.95)
    moon.data.materials.append(mat_moon)

    # Theia debris ring (ancient — tilted)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=1.8, minor_radius=0.08,
        major_segments=48, minor_segments=8,
        location=(0, 0, 0)
    )
    theia_ring = bpy.context.active_object
    theia_ring.name = "Theia_Debris_Ring"
    theia_ring.rotation_euler = (math.radians(30), 0, 0)
    mat_debris = new_mat("Theia_Debris",
                         color=(0.65, 0.5, 0.35), alpha=0.5, roughness=0.9)
    theia_ring.data.materials.append(mat_debris)
    theia_ring.hide_viewport = True  # hidden by default, shown in Scene 5

    add_sun_light(energy=3.5, location=(6, -4, 3))
    add_camera(location=(0, -4.0, 0.8), look_at=(0, 0, 0))

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.005, 0.005, 0.02, 1.0)
        bg.inputs["Strength"].default_value = 0.0

    blend_path = os.path.join(ENV_DIR, "earth.blend")
    prev_path = os.path.join(PREV_DIR, "env_earth.png")
    save_blend(blend_path)
    render_preview(prev_path)


# ── 5. MARS ─────────────────────────────────────────────────────────────────
def build_mars():
    print("\n[BUILD] mars.blend — Mars + Olympus Mons")
    clear_scene()
    setup_render()

    mars = add_sphere("Mars", radius=1.0, segments=48, rings=32)
    mat_mars = new_mat("Mars_Surface",
                       color=(0.72, 0.28, 0.10), roughness=0.92)
    mars.data.materials.append(mat_mars)

    # Thin atmosphere
    atmo = add_sphere("Mars_Atmosphere", radius=1.04, segments=24, rings=16)
    mat_atmo = new_mat("Mars_Atmo",
                       color=(0.85, 0.5, 0.25), alpha=0.12, roughness=1.0,
                       emission=(0.8, 0.45, 0.2), emission_strength=0.1)
    atmo.data.materials.append(mat_atmo)

    # Olympus Mons — shield volcano (wide flat cone)
    bpy.ops.mesh.primitive_cone_add(
        radius1=0.52, radius2=0.04, depth=0.21,
        location=(0.0, 0.5, 0.86)
    )
    olympus = bpy.context.active_object
    olympus.name = "Olympus_Mons"
    mat_oly = new_mat("Olympus_Mons_Mat",
                      color=(0.60, 0.22, 0.08), roughness=0.95)
    olympus.data.materials.append(mat_oly)

    # Everest silhouette (much smaller reference spike)
    bpy.ops.mesh.primitive_cone_add(
        radius1=0.055, radius2=0.004, depth=0.07,
        location=(0.5, 0.5, 0.88)
    )
    everest = bpy.context.active_object
    everest.name = "Everest_Scale_Ref"
    mat_ev = new_mat("Everest_Mat",
                     color=(0.75, 0.75, 0.80), roughness=0.7)
    everest.data.materials.append(mat_ev)

    # Blue sunset horizon strip
    bpy.ops.mesh.primitive_torus_add(
        major_radius=1.045, minor_radius=0.025,
        major_segments=48, minor_segments=12,
        location=(0, 0, -0.3)
    )
    sunset = bpy.context.active_object
    sunset.name = "Mars_Blue_Sunset"
    mat_sunset = new_mat("Mars_Sunset",
                         color=(0.1, 0.35, 0.95),
                         roughness=1.0,
                         emission=(0.15, 0.4, 1.0), emission_strength=1.2)
    sunset.data.materials.append(mat_sunset)
    sunset.hide_viewport = True  # activated in scene 5 outro

    add_sun_light(energy=2.5, location=(6, -3, 4))
    add_camera(location=(0, -3.8, 0.6), look_at=(0, 0, 0))

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.03, 0.01, 0.005, 1.0)
        bg.inputs["Strength"].default_value = 0.0

    blend_path = os.path.join(ENV_DIR, "mars.blend")
    prev_path = os.path.join(PREV_DIR, "env_mars.png")
    save_blend(blend_path)
    render_preview(prev_path)


# ── 6. JUPITER ──────────────────────────────────────────────────────────────
def build_jupiter():
    print("\n[BUILD] jupiter.blend — Jupiter + GRS + Hexagonal storm")
    clear_scene()
    setup_render()

    # Main planet (11x Earth radius → scale 2.5 in scene)
    jup = add_sphere("Jupiter", radius=2.5, segments=64, rings=48)
    mat_jup = new_mat("Jupiter_Bands",
                      color=(0.78, 0.60, 0.42), roughness=0.7)
    jup.data.materials.append(mat_jup)

    # Great Red Spot — elliptical vortex
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=0.28, location=(0.0, -1.6, -0.65),
        segments=24, ring_count=16
    )
    grs = bpy.context.active_object
    grs.name = "Great_Red_Spot"
    grs.scale = (1.5, 1.0, 0.25)
    bpy.ops.object.transform_apply(scale=True)
    mat_grs = new_mat("GRS_Mat",
                      color=(0.72, 0.18, 0.06), roughness=0.4,
                      emission=(0.8, 0.2, 0.05), emission_strength=0.5)
    grs.data.materials.append(mat_grs)

    # Metallic hydrogen cross-section layer
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=1.6, location=(0, 0, 0), segments=32, ring_count=24
    )
    mh = bpy.context.active_object
    mh.name = "Metallic_Hydrogen_Layer"
    mat_mh = new_mat("Metallic_Hydrogen",
                     color=(0.6, 0.65, 0.75), metallic=0.9, roughness=0.1,
                     alpha=0.0)  # hidden inside; shown in cutaway
    mh.data.materials.append(mat_mh)
    mh.hide_viewport = True

    # Diamond rain particles (small spheres arranged inside atmosphere)
    diamond_locs = [
        (0.8, -1.2, 0.5), (-0.6, -1.5, 0.3), (1.0, -1.0, -0.2),
        (-0.4, -1.8, -0.1), (0.5, -2.0, 0.6), (-1.0, -1.2, -0.4)
    ]
    for i, loc in enumerate(diamond_locs):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.04, location=loc, subdivisions=2)
        dia = bpy.context.active_object
        dia.name = f"Diamond_{i}"
        mat_dia = new_mat(f"Diamond_Mat_{i}",
                          color=(0.85, 0.95, 1.0), metallic=0.0, roughness=0.0,
                          emission=(0.7, 0.9, 1.0), emission_strength=1.5)
        dia.data.materials.append(mat_dia)

    # Earth-scale comparison sphere
    earth_ref = add_sphere("Earth_Scale_Ref_J", radius=0.228,
                           location=(3.3, 0, 0))
    mat_e = new_mat("Earth_Ref_J", color=(0.1, 0.4, 0.9), roughness=0.4)
    earth_ref.data.materials.append(mat_e)

    add_sun_light(energy=2.0, location=(8, -5, 5))
    add_point_light(energy=200, location=(4, -4, 2), color=(1.0, 0.95, 0.8))
    add_camera(location=(0, -8.0, 1.0), look_at=(0, 0, 0))

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.005, 0.005, 0.02, 1.0)
        bg.inputs["Strength"].default_value = 0.0

    blend_path = os.path.join(ENV_DIR, "jupiter.blend")
    prev_path = os.path.join(PREV_DIR, "env_jupiter.png")
    save_blend(blend_path)
    render_preview(prev_path)


# ── 7. SATURNUS ─────────────────────────────────────────────────────────────
def build_saturn():
    print("\n[BUILD] saturn.blend — Saturnus + Cincin + Hexagon")
    clear_scene()
    setup_render()

    # Planet body
    sat = add_sphere("Saturn", radius=2.1, segments=64, rings=48)
    # Slight equatorial bulge
    sat.scale = (1.0, 1.0, 0.91)
    bpy.ops.object.transform_apply(scale=True)
    mat_sat = new_mat("Saturn_Body",
                      color=(0.82, 0.73, 0.52), roughness=0.65)
    sat.data.materials.append(mat_sat)

    # Rings — multiple tori (from inside out)
    ring_data = [
        # (major_r, minor_r, color, alpha, name)
        (2.6, 0.08, (0.72, 0.65, 0.50), 0.75, "Saturn_Ring_C"),
        (3.1, 0.12, (0.80, 0.72, 0.55), 0.90, "Saturn_Ring_B"),
        (3.7, 0.08, (0.70, 0.63, 0.47), 0.65, "Saturn_Ring_A"),
        (4.1, 0.03, (0.60, 0.55, 0.42), 0.35, "Saturn_Ring_F"),
    ]
    for major_r, minor_r, color, alpha, rname in ring_data:
        bpy.ops.mesh.primitive_torus_add(
            major_radius=major_r, minor_radius=minor_r,
            major_segments=96, minor_segments=8,
            location=(0, 0, 0)
        )
        ring_obj = bpy.context.active_object
        ring_obj.name = rname
        mat_r = new_mat(f"{rname}_Mat", color=color, alpha=alpha, roughness=0.9)
        ring_obj.data.materials.append(mat_r)

    # North pole Hexagon storm
    bpy.ops.mesh.primitive_circle_add(vertices=6, radius=0.65, fill_type="NOTHING",
                                      location=(0, 0, 2.15))
    hexa = bpy.context.active_object
    hexa.name = "Saturn_Hexagon"
    mat_hexa = new_mat("Saturn_Hexagon_Mat",
                       color=(0.3, 0.6, 1.0), roughness=0.3,
                       emission=(0.4, 0.7, 1.0), emission_strength=1.5)
    hexa.data.materials.append(mat_hexa)

    # Polar storm disc
    bpy.ops.mesh.primitive_circle_add(vertices=6, radius=0.65, fill_type="TRIFAN",
                                      location=(0, 0, 2.14))
    hexa_fill = bpy.context.active_object
    hexa_fill.name = "Saturn_Hexagon_Fill"
    mat_hf = new_mat("Saturn_Hex_Fill",
                     color=(0.2, 0.45, 0.85), alpha=0.3, roughness=1.0,
                     emission=(0.3, 0.6, 1.0), emission_strength=0.5)
    hexa_fill.data.materials.append(mat_hf)

    # Water surface hologram (for "Saturn floats on water" fact)
    bpy.ops.mesh.primitive_plane_add(size=6.0, location=(0, 0, -2.5))
    water = bpy.context.active_object
    water.name = "Water_Surface_Holo"
    mat_water = new_mat("Water_Holo",
                        color=(0.1, 0.5, 1.0), alpha=0.4, roughness=0.05, metallic=0.1,
                        emission=(0.1, 0.4, 0.9), emission_strength=0.3)
    water.data.materials.append(mat_water)
    water.hide_viewport = True

    add_sun_light(energy=2.0, location=(7, -4, 4))
    add_point_light(energy=150, location=(5, -5, 2), color=(1.0, 0.95, 0.85))
    add_camera(location=(0, -9.0, 2.0), look_at=(0, 0, 0))

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.005, 0.005, 0.02, 1.0)
        bg.inputs["Strength"].default_value = 0.0

    blend_path = os.path.join(ENV_DIR, "saturn.blend")
    prev_path = os.path.join(PREV_DIR, "env_saturn.png")
    save_blend(blend_path)
    render_preview(prev_path)


# ── 8. URANUS ───────────────────────────────────────────────────────────────
def build_uranus():
    print("\n[BUILD] uranus.blend — Uranus miring 98°")
    clear_scene()
    setup_render()

    uranus = add_sphere("Uranus", radius=1.5, segments=48, rings=32)
    mat_ur = new_mat("Uranus_Body",
                     color=(0.4, 0.78, 0.82), roughness=0.6)
    uranus.data.materials.append(mat_ur)
    # Apply 98° axial tilt
    uranus.rotation_euler = (math.radians(98), 0, 0)
    bpy.ops.object.transform_apply(rotation=True)

    # Thin rings
    for i, (maj, minor, alpha) in enumerate([
        (1.9, 0.015, 0.5), (2.05, 0.01, 0.4), (2.2, 0.02, 0.6)
    ]):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=maj, minor_radius=minor,
            major_segments=64, minor_segments=6,
            location=(0, 0, 0)
        )
        r = bpy.context.active_object
        r.name = f"Uranus_Ring_{i}"
        r.rotation_euler = (math.radians(98), 0, 0)
        bpy.ops.object.transform_apply(rotation=True)
        mat_r = new_mat(f"Uranus_Ring_{i}_Mat",
                        color=(0.5, 0.5, 0.55), alpha=alpha, roughness=0.9)
        r.data.materials.append(mat_r)

    # Day hemisphere label glow (north pole)
    bpy.ops.mesh.primitive_circle_add(radius=0.5, fill_type="TRIFAN",
                                      location=(0, 0, 1.52))
    day = bpy.context.active_object
    day.name = "Uranus_Day_Pole"
    mat_day = new_mat("Day_Glow",
                      color=(1.0, 0.95, 0.4), alpha=0.5, roughness=1.0,
                      emission=(1.0, 0.9, 0.3), emission_strength=1.0)
    day.data.materials.append(mat_day)

    # Night hemisphere — dark overlay
    bpy.ops.mesh.primitive_circle_add(radius=0.5, fill_type="TRIFAN",
                                      location=(0, 0, -1.52))
    night = bpy.context.active_object
    night.name = "Uranus_Night_Pole"
    mat_night = new_mat("Night_Dark",
                        color=(0.02, 0.02, 0.05), alpha=0.7, roughness=1.0)
    night.data.materials.append(mat_night)

    add_sun_light(energy=1.5, location=(6, -3, 3))
    add_camera(location=(0, -5.5, 1.0), look_at=(0, 0, 0))

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.005, 0.005, 0.02, 1.0)
        bg.inputs["Strength"].default_value = 0.0

    blend_path = os.path.join(ENV_DIR, "uranus.blend")
    prev_path = os.path.join(PREV_DIR, "env_uranus.png")
    save_blend(blend_path)
    render_preview(prev_path)


# ── 9. NEPTUNUS ─────────────────────────────────────────────────────────────
def build_neptune():
    print("\n[BUILD] neptune.blend — Neptunus angin supersonik")
    clear_scene()
    setup_render()

    neptune = add_sphere("Neptune", radius=1.4, segments=48, rings=32)
    mat_nep = new_mat("Neptune_Body",
                      color=(0.1, 0.25, 0.75), roughness=0.5)
    neptune.data.materials.append(mat_nep)

    # Wind band highlights — tori around the equatorial zone
    for z_off, r, alpha in [(-0.1, 1.42, 0.3), (0.0, 1.43, 0.4), (0.1, 1.42, 0.3)]:
        bpy.ops.mesh.primitive_torus_add(
            major_radius=r, minor_radius=0.025,
            major_segments=64, minor_segments=8,
            location=(0, 0, z_off)
        )
        band = bpy.context.active_object
        band.name = f"Neptune_Wind_Band_{z_off}"
        mat_band = new_mat(f"Wind_Band_{z_off}",
                           color=(0.4, 0.6, 1.0), alpha=alpha, roughness=0.4,
                           emission=(0.5, 0.7, 1.0), emission_strength=0.7)
        band.data.materials.append(mat_band)

    # Great Dark Spot
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=0.18, location=(0.0, -1.0, -0.4),
        segments=16, ring_count=12
    )
    gds = bpy.context.active_object
    gds.name = "Neptune_Dark_Spot"
    gds.scale = (1.6, 1.0, 0.2)
    bpy.ops.object.transform_apply(scale=True)
    mat_gds = new_mat("GDS_Mat", color=(0.03, 0.08, 0.35), roughness=0.3)
    gds.data.materials.append(mat_gds)

    # Orbit year marker ring
    bpy.ops.mesh.primitive_torus_add(
        major_radius=4.0, minor_radius=0.015,
        major_segments=96, minor_segments=6,
        location=(0, 0, 0)
    )
    orbit = bpy.context.active_object
    orbit.name = "Neptune_Orbit_Ring"
    mat_orbit = new_mat("Orbit_Ring_Mat",
                        color=(0.5, 0.75, 1.0), alpha=0.4, roughness=0.5,
                        emission=(0.4, 0.65, 1.0), emission_strength=0.6)
    orbit.data.materials.append(mat_orbit)

    add_sun_light(energy=0.5, location=(8, -4, 4))
    add_point_light(energy=50, location=(5, -5, 2), color=(0.6, 0.75, 1.0))
    add_camera(location=(0, -5.0, 1.0), look_at=(0, 0, 0))

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.005, 0.005, 0.02, 1.0)
        bg.inputs["Strength"].default_value = 0.0

    blend_path = os.path.join(ENV_DIR, "neptune.blend")
    prev_path = os.path.join(PREV_DIR, "env_neptune.png")
    save_blend(blend_path)
    render_preview(prev_path)


# ── 10. ROKET ───────────────────────────────────────────────────────────────
def build_rocket():
    print("\n[BUILD] rocket.blend — Roket + Kokpit")
    clear_scene()
    setup_render()

    # Rocket body (tapered cylinder)
    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.3, depth=1.6, location=(0, 0, 0.3),
        vertices=16
    )
    body = bpy.context.active_object
    body.name = "Rocket_Body"
    mat_body = new_mat("Rocket_White",
                       color=(0.95, 0.95, 0.95), roughness=0.3, metallic=0.3)
    body.data.materials.append(mat_body)

    # Nose cone
    bpy.ops.mesh.primitive_cone_add(
        radius1=0.3, radius2=0.0, depth=0.5,
        location=(0, 0, 1.35)
    )
    nose = bpy.context.active_object
    nose.name = "Rocket_Nose"
    mat_nose = new_mat("Rocket_Red",
                       color=(0.85, 0.15, 0.1), roughness=0.3)
    nose.data.materials.append(mat_nose)

    # Cockpit window (sphere cutout visual)
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=0.22, location=(0, -0.28, 0.55),
        segments=16, ring_count=12
    )
    cockpit = bpy.context.active_object
    cockpit.name = "Cockpit_Window"
    mat_win = new_mat("Cockpit_Glass",
                      color=(0.3, 0.6, 1.0), alpha=0.3, roughness=0.05, metallic=0.1,
                      emission=(0.4, 0.65, 1.0), emission_strength=0.5)
    cockpit.data.materials.append(mat_win)

    # Window frame
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.22, minor_radius=0.025,
        major_segments=24, minor_segments=8,
        location=(0, -0.28, 0.55)
    )
    frame = bpy.context.active_object
    frame.name = "Cockpit_Frame"
    frame.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.object.transform_apply(rotation=True)
    mat_frame = new_mat("Frame_Blue",
                        color=(0.1, 0.3, 0.75), roughness=0.3, metallic=0.5)
    frame.data.materials.append(mat_frame)

    # Side fins (3 fins at 120° apart)
    for i in range(3):
        angle = math.radians(i * 120)
        x = math.cos(angle) * 0.3
        y = math.sin(angle) * 0.3
        bpy.ops.mesh.primitive_plane_add(size=0.4, location=(x, y, -0.4))
        fin = bpy.context.active_object
        fin.name = f"Rocket_Fin_{i}"
        fin.rotation_euler = (math.radians(90), 0, angle)
        bpy.ops.object.transform_apply(rotation=True)
        mat_fin = new_mat(f"Fin_Mat_{i}",
                          color=(0.1, 0.35, 0.80), roughness=0.4)
        fin.data.materials.append(mat_fin)

    # Engine nozzle
    bpy.ops.mesh.primitive_cone_add(
        radius1=0.25, radius2=0.15, depth=0.25,
        location=(0, 0, -0.72)
    )
    nozzle = bpy.context.active_object
    nozzle.name = "Rocket_Nozzle"
    mat_nozzle = new_mat("Nozzle_Mat",
                         color=(0.4, 0.4, 0.42), metallic=0.9, roughness=0.1)
    nozzle.data.materials.append(mat_nozzle)

    # Exhaust flame glow
    bpy.ops.mesh.primitive_cone_add(
        radius1=0.2, radius2=0.0, depth=0.5,
        location=(0, 0, -1.1)
    )
    flame = bpy.context.active_object
    flame.name = "Exhaust_Flame"
    mat_flame = new_mat("Flame_Mat",
                        color=(1.0, 0.5, 0.05), alpha=0.6, roughness=1.0,
                        emission=(1.0, 0.4, 0.0), emission_strength=5.0)
    flame.data.materials.append(mat_flame)

    add_sun_light(energy=3.0, location=(5, -4, 5))
    add_camera(location=(0, -3.0, 0.3), look_at=(0, 0, 0.3))

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.005, 0.005, 0.02, 1.0)
        bg.inputs["Strength"].default_value = 0.0

    blend_path = os.path.join(ENV_DIR, "rocket.blend")
    prev_path = os.path.join(PREV_DIR, "env_rocket.png")
    save_blend(blend_path)
    render_preview(prev_path)


# ── 11. SPACE BACKGROUND ────────────────────────────────────────────────────
def build_space_bg():
    print("\n[BUILD] space_bg.blend — Latar angkasa dengan bintang")
    clear_scene()
    setup_render()

    import random
    random.seed(42)

    # Star field — small ico spheres scattered on large sphere interior
    star_sphere_r = 50.0
    for i in range(300):
        # Random point on sphere
        theta = random.uniform(0, 2 * math.pi)
        phi = math.acos(random.uniform(-1, 1))
        x = star_sphere_r * math.sin(phi) * math.cos(theta)
        y = star_sphere_r * math.sin(phi) * math.sin(theta)
        z = star_sphere_r * math.cos(phi)
        size = random.uniform(0.03, 0.12)
        brightness = random.uniform(1.5, 5.0)
        hue = random.choice([
            (1.0, 1.0, 1.0), (0.9, 0.95, 1.0), (1.0, 0.95, 0.85),
            (0.8, 0.85, 1.0), (1.0, 1.0, 0.85)
        ])
        bpy.ops.mesh.primitive_ico_sphere_add(
            radius=size, location=(x, y, z), subdivisions=1
        )
        star = bpy.context.active_object
        star.name = f"Star_{i:03d}"
        mat_star = new_mat(f"Star_Mat_{i}",
                           color=hue,
                           emission=hue,
                           emission_strength=brightness)
        star.data.materials.append(mat_star)

    # Central nebula — large transparent sphere gradient
    nebula = add_sphere("Nebula_BG", radius=40.0, segments=32, rings=24)
    mat_neb = new_mat("Nebula_Mat",
                      color=(0.08, 0.04, 0.18), alpha=0.6, roughness=1.0,
                      emission=(0.05, 0.02, 0.15), emission_strength=0.3)
    nebula.data.materials.append(mat_neb)

    # Milky Way band — large flat torus
    bpy.ops.mesh.primitive_torus_add(
        major_radius=35.0, minor_radius=5.0,
        major_segments=48, minor_segments=16,
        location=(0, 0, 0)
    )
    mw_band = bpy.context.active_object
    mw_band.name = "MilkyWay_Band"
    mw_band.rotation_euler = (math.radians(60), 0, math.radians(30))
    bpy.ops.object.transform_apply(rotation=True)
    mat_mw = new_mat("MilkyWay_Mat",
                     color=(0.6, 0.55, 0.9), alpha=0.15, roughness=1.0,
                     emission=(0.5, 0.45, 0.85), emission_strength=0.4)
    mw_band.data.materials.append(mat_mw)

    # Ambient world
    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.004, 0.003, 0.012, 1.0)
        bg.inputs["Strength"].default_value = 0.05

    add_camera(location=(0, -15.0, 3.0), look_at=(0, 0, 0))

    blend_path = os.path.join(ENV_DIR, "space_bg.blend")
    prev_path = os.path.join(PREV_DIR, "env_space_bg.png")
    save_blend(blend_path)
    render_preview(prev_path)


# ── 12. MINI SOLAR SYSTEM HOLOGRAM ──────────────────────────────────────────
def build_solar_system():
    print("\n[BUILD] solar_system.blend — Mini tata surya hologram")
    clear_scene()
    setup_render()

    # Central sun
    sun_mini = add_sphere("SolarSys_Sun", radius=0.4, segments=32, rings=24)
    mat_sm = new_mat("SS_Sun",
                     color=(1.0, 0.75, 0.1), emission=(1.0, 0.7, 0.0),
                     emission_strength=4.0, roughness=0.5)
    sun_mini.data.materials.append(mat_sm)

    # Planets on orbit rings
    planets = [
        # (name, orbit_r, planet_r, color, orbit_tilt)
        ("Mercury_Mini", 0.65, 0.04, (0.6, 0.55, 0.5), 0),
        ("Venus_Mini",   0.90, 0.06, (0.85, 0.65, 0.2), 0),
        ("Earth_Mini",   1.15, 0.065,(0.1, 0.4, 0.9), 0),
        ("Mars_Mini",    1.45, 0.045,(0.75, 0.25, 0.1), 0),
        ("Jupiter_Mini", 2.00, 0.18, (0.75, 0.6, 0.4), 0),
        ("Saturn_Mini",  2.60, 0.15, (0.8, 0.72, 0.5), 0),
        ("Uranus_Mini",  3.10, 0.11, (0.4, 0.78, 0.82), 0),
        ("Neptune_Mini", 3.55, 0.10, (0.1, 0.25, 0.75), 0),
    ]

    for pname, orbit_r, prad, pcolor, tilt in planets:
        # Orbit ring
        bpy.ops.mesh.primitive_torus_add(
            major_radius=orbit_r, minor_radius=0.008,
            major_segments=64, minor_segments=6,
            location=(0, 0, 0)
        )
        orb = bpy.context.active_object
        orb.name = f"{pname}_Orbit"
        mat_orb = new_mat(f"{pname}_Orbit_Mat",
                          color=pcolor, alpha=0.3, roughness=0.5,
                          emission=pcolor, emission_strength=0.3)
        orb.data.materials.append(mat_orb)

        # Planet sphere (placed at angle for visual variety)
        angle = hash(pname) % 360
        px = orbit_r * math.cos(math.radians(angle))
        py = orbit_r * math.sin(math.radians(angle))
        p = add_sphere(pname, radius=prad, location=(px, py, 0), segments=16, rings=12)
        mat_p = new_mat(f"{pname}_Mat", color=pcolor, roughness=0.5)
        p.data.materials.append(mat_p)

        # Saturn mini ring
        if "Saturn" in pname:
            bpy.ops.mesh.primitive_torus_add(
                major_radius=prad * 2.2, minor_radius=prad * 0.15,
                major_segments=32, minor_segments=4,
                location=(px, py, 0)
            )
            sr = bpy.context.active_object
            sr.name = "Saturn_Mini_Ring"
            mat_sr = new_mat("Saturn_Mini_Ring_Mat",
                             color=(0.78, 0.68, 0.48), alpha=0.65, roughness=0.8)
            sr.data.materials.append(mat_sr)

    # Hologram effect — global teal tint on all orbits
    add_point_light(energy=30, location=(0, 0, 2), color=(0.4, 0.9, 1.0))
    add_sun_light(energy=0.5, location=(4, -3, 5))
    add_camera(location=(0, -6.0, 3.5), look_at=(0, 0, 0))

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.004, 0.003, 0.012, 1.0)
        bg.inputs["Strength"].default_value = 0.0

    blend_path = os.path.join(ENV_DIR, "solar_system.blend")
    prev_path = os.path.join(PREV_DIR, "env_solar_system.png")
    save_blend(blend_path)
    render_preview(prev_path)


# ── 13. MILKY WAY GALAXY ────────────────────────────────────────────────────
def build_milky_way():
    print("\n[BUILD] milky_way.blend — Galaksi Bima Sakti spiral")
    clear_scene()
    setup_render()

    import random
    random.seed(99)

    # Galactic core
    core = add_sphere("Galaxy_Core", radius=0.8, segments=32, rings=24)
    mat_core = new_mat("Galaxy_Core_Mat",
                       color=(1.0, 0.85, 0.5),
                       emission=(1.0, 0.8, 0.4), emission_strength=3.5,
                       roughness=1.0)
    core.data.materials.append(mat_core)

    # Core glow
    core_glow = add_sphere("Galaxy_Core_Glow", radius=1.4, segments=24, rings=16)
    mat_cg = new_mat("Core_Glow",
                     color=(0.95, 0.8, 0.5), alpha=0.2, roughness=1.0,
                     emission=(1.0, 0.75, 0.35), emission_strength=1.0)
    core_glow.data.materials.append(mat_cg)

    # Spiral arms — approximate with 2 tori at different orientations
    # Arm 1
    bpy.ops.mesh.primitive_torus_add(
        major_radius=4.5, minor_radius=1.2,
        major_segments=64, minor_segments=16,
        location=(0, 0, 0)
    )
    arm1 = bpy.context.active_object
    arm1.name = "Spiral_Arm_1"
    arm1.scale = (1.0, 0.35, 0.08)
    bpy.ops.object.transform_apply(scale=True)
    mat_arm = new_mat("Spiral_Arm_Mat",
                      color=(0.8, 0.75, 1.0), alpha=0.5, roughness=1.0,
                      emission=(0.65, 0.6, 1.0), emission_strength=0.8)
    arm1.data.materials.append(mat_arm)

    # Arm 2 (90° rotated)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=4.0, minor_radius=1.0,
        major_segments=64, minor_segments=16,
        location=(0, 0, 0)
    )
    arm2 = bpy.context.active_object
    arm2.name = "Spiral_Arm_2"
    arm2.scale = (0.35, 1.0, 0.07)
    arm2.rotation_euler = (0, 0, math.radians(45))
    bpy.ops.object.transform_apply(scale=True, rotation=True)
    arm2.data.materials.append(mat_arm)

    # Speed indicator — arrow/trail for 828,000 km/h
    bpy.ops.mesh.primitive_cone_add(
        radius1=0.0, radius2=0.3, depth=2.5,
        location=(3.5, 1.5, 0.3)
    )
    speed_arrow = bpy.context.active_object
    speed_arrow.name = "Speed_Arrow_828k"
    speed_arrow.rotation_euler = (math.radians(90), 0, math.radians(30))
    bpy.ops.object.transform_apply(rotation=True)
    mat_arr = new_mat("Speed_Arrow_Mat",
                      color=(0.3, 0.9, 1.0), alpha=0.7, roughness=0.3,
                      emission=(0.2, 0.85, 1.0), emission_strength=2.0)
    speed_arrow.data.materials.append(mat_arr)

    # Solar system position marker
    bpy.ops.mesh.primitive_ico_sphere_add(
        radius=0.12, location=(2.5, 0.8, 0.0), subdivisions=2
    )
    ss_pos = bpy.context.active_object
    ss_pos.name = "SolarSystem_Position_Marker"
    mat_ssm = new_mat("SS_Marker",
                      color=(0.1, 1.0, 0.5), emission=(0.1, 1.0, 0.5),
                      emission_strength=4.0, roughness=0.5)
    ss_pos.data.materials.append(mat_ssm)

    add_point_light(energy=200, location=(0, 0, 0), color=(1.0, 0.85, 0.5))
    add_sun_light(energy=0.3, location=(5, -4, 5))
    add_camera(location=(0, 0, 12.0), look_at=(0, 0, 0))

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.004, 0.003, 0.012, 1.0)
        bg.inputs["Strength"].default_value = 0.0

    blend_path = os.path.join(ENV_DIR, "milky_way.blend")
    prev_path = os.path.join(PREV_DIR, "env_milky_way.png")
    save_blend(blend_path)
    render_preview(prev_path)


# ════════════════════════════════════════════════════════════════════════════
# MAIN
# ════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("=" * 60)
    print("FUN FACT TATA SURYA! — Phase 5: Environment Assets")
    print("=" * 60)

    builders = [
        ("sun",          build_sun),
        ("mercury",      build_mercury),
        ("venus",        build_venus),
        ("earth",        build_earth),
        ("mars",         build_mars),
        ("jupiter",      build_jupiter),
        ("saturn",       build_saturn),
        ("uranus",       build_uranus),
        ("neptune",      build_neptune),
        ("rocket",       build_rocket),
        ("space_bg",     build_space_bg),
        ("solar_system", build_solar_system),
        ("milky_way",    build_milky_way),
    ]

    results = []
    for name, fn in builders:
        try:
            fn()
            blend_path = os.path.join(ENV_DIR, f"{name}.blend")
            prev_path = os.path.join(PREV_DIR, f"env_{name}.png")
            blend_ok = os.path.exists(blend_path)
            prev_ok = os.path.exists(prev_path)
            blend_kb = os.path.getsize(blend_path) / 1024 if blend_ok else 0
            results.append({
                "name": name, "status": "OK",
                "blend": blend_ok, "preview": prev_ok,
                "size_kb": blend_kb
            })
            print(f"  OK: {name}  blend={blend_ok} preview={prev_ok} ({blend_kb:.1f}KB)")
        except Exception as e:
            import traceback
            results.append({"name": name, "status": "ERROR", "error": str(e)})
            print(f"  ERROR: {name}: {e}")
            traceback.print_exc()

    print("\n" + "=" * 60)
    print("ENVIRONMENT BUILD SUMMARY")
    print("=" * 60)
    ok_count = sum(1 for r in results if r["status"] == "OK")
    err_count = len(results) - ok_count
    print(f"  Built: {ok_count}/{len(results)}")
    print(f"  Errors: {err_count}")
    for r in results:
        status_str = f"OK  ({r['size_kb']:.1f}KB)" if r["status"] == "OK" else f"ERROR: {r.get('error','')}"
        print(f"  [{r['status']:5s}] {r['name']:20s} {status_str}")

    # Write JSON results for the report
    import json
    results_path = os.path.join(PROJECT_DIR, "reports", "env_build_raw.json")
    with open(results_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {results_path}")
    sys.exit(0 if err_count == 0 else 1)
