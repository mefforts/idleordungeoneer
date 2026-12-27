"""Dressed face and high combat angles of the original native hero."""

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
poses = [
    ("jerkin", (0.38, -4.1, 1.93), (0, -0.028, 1.328), 0.942, "wayfarer", None, 0),
    ("oak", (-3.53, -2.88, 3.18), (-0.14, 0.011, 1.39), 0.585, "wayfarer", None, 0),
    ("acorn", (-1.46, -3.78, 2.2), (-0.04, -0.018, 1.446), 0.51, "wayfarer", None, 0),
    ("sword", (-2.45, -4.41, 3.38), (0, 0.017, 1.33), 1.21, "wayfarer", "Attack • crescent slash", 7),
    ("draw", (2.46, -4.10, 3.3), (0, 0, 1.33), 1.19, "wayfarer", "Armory • bow draw", 14),
    ("quarter", (2.9, -4.7, 2.88), (0, -0.01, 1.682), 0.525, "wayfarer", None, 0),
    ("sightline", (1.32, -4.1, 5.4), (0, -0.01, 1.523), 0.947, "wayfarer", "Idle • drawn weapon", 9),
    ("front", (0.12, -4.9, 1.89), (0, -0.01, 1.668), 0.556, "wayfarer", None, 0),
    ("profile", (-4.6, -1.2, 1.85), (0, 0.01, 1.666), 0.545, "wayfarer", None, 0),
    ("back", (-2.8, 4.1, 3.7), (0, 0.072, 1.445), 0.952, "wayfarer", "Idle • drawn weapon", 5),
    ("overworld", (1.7, -4.8, 5.15), (0, 0, 0.95), 2.22, "wayfarer", "Idle • drawn weapon", 20),
    ("stride", (-2.5, -4.6, 3.1), (0, 0, 0.96), 2.27, "wayfarer", "Run • forward", 6),
    ("oath", (2.8, -4.1, 2.1), (0, 0, 1.62), 0.67, "oathbound", None, 0),
    ("rift", (-2.8, -4.1, 2.1), (0, 0, 1.62), 0.67, "riftwarden", None, 0),
]
for name, eye, target, scale, kit, act, fr in poses:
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
            or (
                s == "weapons"
                and slot == "longsword"
                and name not in ("profile", "sightline", "back", "jerkin", "oak", "acorn", "draw")
            )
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
    print("LANTERN VIEW", name, flush=True)
