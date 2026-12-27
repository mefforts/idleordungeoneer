"""Render the Timber Stations add-on with the original modular armor."""

import bpy, sys, os
from pathlib import Path
from mathutils import Vector as V

out = Path(sys.argv[sys.argv.index("--") + 1])
scene = bpy.context.scene
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
with bpy.data.libraries.load(str(out / "Timber-Stations.blend")) as (a, b):
    b.objects = [o for o in a.objects if "bearded axe" in o or "fletcher's knife" in o]
    b.actions = [o for o in a.actions if o.startswith("Iron Vigil")]
assert len(b.objects) == 2 and len(b.actions) == 2
for o in b.objects:
    scene.collection.objects.link(o)
    o.parent = rig
    o.parent_type = "BONE"
    o.parent_bone = "weapon.R"
rig.hide_set(False)
rig.hide_viewport = False
for tr in rig.animation_data.nla_tracks:
    tr.mute = True
render = out / "review"
render.mkdir(parents=True, exist_ok=True)
scene.render.engine = "CYCLES"
scene.cycles.samples = int(os.environ.get("TIMBER_SAMPLES", "7"))
scene.cycles.use_denoising = True
scene.render.threads_mode = "FIXED"
scene.render.threads = int(os.environ.get("TIMBER_THREADS", "1"))
scene.render.resolution_x = scene.render.resolution_y = int(os.environ.get("TIMBER_RES", "520"))
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 93
cam = scene.camera


# Temporary workpiece guides are for checking registration from the chosen
# camera, never saved in the catalog or in the native source.
def guide(name, a, b, r, tone):
    a, b = V(a), V(b)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24, radius=r, depth=(b - a).length, location=(a + b) * 0.5
    )
    o = bpy.context.object
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*tone, 1.0)
    o.data.materials.append(mat)
    return o


start = V((0.064, -0.346, 0.932))
feed = V((-0.60, -0.8, 0))
shaft = guide("Shaft check", start - 0.255 * feed, start + 0.496 * feed, 0.013, (0.68, 0.35, 0.10))
stump = guide(
    "Log check", (-0.017, -0.999, 0), (-0.017, -0.999, 0.59912), 0.166, (0.27, 0.119, 0.057)
)
frames = [
    ("wood-rest", "wood", "wayfarer", 0, (-4.7, -2.5, 2.16), (0, -0.36, 0.94), 2.19),
    ("wood-raise", "wood", "wayfarer", 26, (-4.6, -2.2, 2.18), (0, -0.14, 1.11), 2.43),
    ("wood-arc", "wood", "wayfarer", 35, (-4.6, -2.1, 2.16), (0, -0.27, 1.01), 2.12),
    ("wood-split", "wood", "wayfarer", 40, (-4.6, -2.2, 1.96), (0, -0.36, 0.89), 2.08),
    ("wood-side", "wood", "oathbound", 40, (-4.3, -1.9, 2.11), (-0.04, -0.37, 0.87), 2.12),
    ("wood-edge", "wood", None, 0, (-3.6, -1.57, 1.21), (-0.034, -0.939, 1.096), 0.56),
    ("fletch-start", "fletch", "wayfarer", 20, (-2.7, -4.6, 2.56), (0, -0.20, 0.98), 1.98),
    ("fletch-end", "fletch", "wayfarer", 44, (-2.7, -4.6, 2.56), (0, -0.20, 0.98), 1.98),
    ("fletch-profile", "fletch", "oathbound", 32, (-4.6, -2.2, 1.89), (0, -0.15, 0.94), 2.07),
    ("fletch-hold", "fletch", "wayfarer", 20, (-1.8, -3.9, 2.95), (0, -0.32, 0.985), 0.78),
    ("fletch-peel", "fletch", "wayfarer", 44, (-1.8, -3.9, 2.95), (0, -0.32, 0.985), 0.78),
    ("fletch-edge", "fletch", None, 20, (-2.66, -4.3, 1.72), (-0.009, -0.298, 0.971), 0.39),
]
for label, kind, kit, fr, eye, target, scale in frames:
    if os.environ.get("TIMBER_VIEWS") and label not in os.environ.get("TIMBER_VIEWS", "").split(
        ","
    ):
        continue
    shaft.hide_render = not (kind == "fletch" and kit)
    stump.hide_render = not (kind == "wood" and kit)
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        if o.get("asset_set"):
            group = o["asset_set"]
            slot = o.get("equip_slot")
            visible = bool(kit) and (
                (group == "base" and (slot != "hair" or kit == "wayfarer"))
                or (group == kit and (slot != "headgear" or kit != "wayfarer"))
            )
        elif o.get("labor_kind"):
            visible = o["labor_kind"] == kind
        else:
            continue
        o.hide_render = not visible
        o.hide_viewport = not visible
    rig.animation_data.action = None
    for p in rig.pose.bones:
        p.matrix_basis.identity()
    a = bpy.data.actions[
        "Iron Vigil • " + ("coppice split" if kind == "wood" else "shave the shaft")
    ]
    rig.animation_data.action = a
    rig.animation_data.action_slot = a.slots[0]
    scene.frame_set(1 + fr)
    bpy.context.view_layer.update()
    tool = next(o for o in b.objects if o.get("labor_kind") == kind)
    contact = tool.matrix_world @ V(tool["contact"])
    print("NATIVE TIMBER", kind, fr, contact, flush=True)
    if kind == "wood" and fr == 40:
        assert (contact - V((-0.0172114, -0.9992383, 0.59912))).length < 0.0001
    if kind == "fletch" and 20 <= fr <= 44:
        t = (fr - 20) / 24
        assert (
            contact - (start + V((0, 0, 0.013)) + 0.285 * t * t * (3 - 2 * t) * feed)
        ).length < 0.0001
    cam.location = eye
    cam.rotation_euler = (V(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = scale
    scene.render.filepath = str(render / (label + ".jpg"))
    bpy.ops.render.render(write_still=True)
