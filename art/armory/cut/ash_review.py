"""Wind-up, contact, follow-through and recovery on the native hero."""

import bpy, sys, os
from pathlib import Path
from mathutils import Vector as V

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
for tr in rig.animation_data.nla_tracks:
    tr.mute = True
scene.render.engine = "CYCLES"
scene.cycles.samples = int(os.environ.get("HERO_SAMPLES", "24"))
scene.cycles.use_denoising = True
scene.render.threads_mode = "FIXED"
scene.render.threads = 4
scene.render.resolution_x = scene.render.resolution_y = int(os.environ.get("HERO_RES", "850"))
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 94
cam = scene.camera
cam.data.type = "ORTHO"
with bpy.data.libraries.load(str(out / "Ash-Fall.blend")) as (a, b):
    b.actions = ["Ash Fall • crescent slash"]
poses = [
    ("windup", (1.0, -4.6, 3.67), (-0.25, -0.13, 0.87), 2.5, "wayfarer", 14),
    ("reach", (-1.4, -4.6, 3.62), (-0.24, -0.21, 0.86), 2.64, "wayfarer", 22),
    ("contact", (-4.4, -1.9, 2.64), (-0.03, -0.65, 0.78), 2.31, "wayfarer", 29),
    ("front", (0.0, -4.68, 3.65), (-0.07, -0.62, 0.71), 2.54, "wayfarer", 29),
    ("back", (0, 4.6, 3.65), (-0.01, -0.64, 0.67), 2.28, "wayfarer", 29),
    ("steel", (4.4, -2.7, 3.27), (0.11, -0.53, 0.72), 2.43, "oathbound", 29),
    ("sweep", (0.83, -4.54, 3.41), (0.14, -0.38, 0.86), 2.41, "wayfarer", 33),
    ("finish", (2.4, -4.7, 3.46), (0.26, -0.17, 0.88), 2.34, "wayfarer", 42),
    ("return", (-2.31, -4.6, 3.41), (0.02, -0.30, 0.82), 2.31, "wayfarer", 56),
]
act = "Ash Fall • crescent slash"
for name, eye, target, scale, kit, fr in poses:
    if os.environ.get("HERO_VIEWS") and name not in os.environ.get("HERO_VIEWS", "").split(","):
        continue
    helmet = kit != "wayfarer"
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.get("asset_set"):
            continue
        s = o["asset_set"]
        slot = o["equip_slot"]
        show = (
            (s == "base" and (not helmet or slot != "hair"))
            or (s == kit and (helmet or slot != "headgear"))
            or (s == "weapons" and slot == "longsword")
        )
        o.hide_render = not show
        o.hide_viewport = not show
    rig.animation_data.action = None
    for p in rig.pose.bones:
        p.matrix_basis.identity()
    if act:
        a = bpy.data.actions[act]
        rig.animation_data.action = a
        rig.animation_data.action_slot = a.slots[0]
    scene.frame_set(fr)
    bpy.context.view_layer.update()
    cam.location = eye
    cam.rotation_euler = (V(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = scale
    scene.render.filepath = str(out / (name + ".jpg"))
    bpy.ops.render.render(write_still=True)
    print("ASH FALL", name, flush=True)
