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
with bpy.data.libraries.load(str(out / "Ash-Branch.blend")) as (a, b):
    b.actions = ["Ash Branch • drawn weapon"]
poses = [
    (
        "opening",
        (0.9, -4.6, 3.46),
        (-0.07, -0.16, 0.93),
        2.26,
        "wayfarer",
        "Ash Branch • drawn weapon",
        1,
    ),
    (
        "field",
        (1.45, -4.6, 5.65),
        (-0.10, -0.12, 0.93),
        2.48,
        "wayfarer",
        "Ash Branch • drawn weapon",
        18,
    ),
    (
        "inspect",
        (1.41, -4.62, 1.71),
        (-0.10, -0.12, 0.93),
        2.33,
        "wayfarer",
        "Ash Branch • drawn weapon",
        32,
    ),
    (
        "high",
        (-1.52, -4.62, 6.2),
        (-0.15, -0.14, 0.96),
        2.51,
        "wayfarer",
        "Ash Branch • drawn weapon",
        47,
    ),
    (
        "sword",
        (-2.0, -3.5, 2.14),
        (-0.404, -0.245, 1.083),
        0.503,
        "wayfarer",
        "Ash Branch • drawn weapon",
        1,
    ),
    (
        "openhand",
        (2.30, -3.54, 2.31),
        (0.275, -0.554, 1.29),
        0.462,
        "wayfarer",
        "Ash Branch • drawn weapon",
        1,
    ),
    ("gaze", (-1.45, -4.7, 2.7), (0, -0.11, 1.505), 0.70, "wayfarer", "Ash Branch • drawn weapon", 1),
    ("back", (-2.8, 4.1, 3.7), (0.04, 0.07, 1.14), 1.73, "wayfarer", "Ash Branch • drawn weapon", 22),
    (
        "steel",
        (-2.1, -4.1, 3.07),
        (-0.12, -0.12, 0.92),
        2.38,
        "oathbound",
        "Ash Branch • drawn weapon",
        44,
    ),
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
            or (s == "weapons" and slot == "longsword" and name not in ("profile", "sightline", "back"))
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
