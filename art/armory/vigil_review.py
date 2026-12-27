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
    ("focus", (-1.48, -4.7, 1.97), (0, -0.04, 1.68), 0.445, "wayfarer", None, 0),
    ("wince", (1.27, -4.7, 2.06), (0, -0.04, 1.68), 0.445, "wayfarer", None, 0),
    ("blink", (0, -4.7, 1.81), (0, -0.04, 1.68), 0.445, "wayfarer", None, 0),
    ("grin", (-2.48, -4.7, 2.69), (0, -0.04, 1.68), 0.445, "wayfarer", None, 0),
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
    for side in "LR":
        eyelid = rig.pose.bones["face.eye." + side]
        brow = rig.pose.bones["face.brow.inner." + side]
        outer = rig.pose.bones["face.brow.outer." + side]
        lip = rig.pose.bones["face.mouth." + side]
        # Runtime expression amplitudes, evaluated directly on the deform bones.
        if name == "focus":
            eyelid.scale.y = 0.7
            brow.location.y = -0.004
            outer.location.y = 0.0009
            lip.location.y = -0.0015
        elif name == "wince":
            eyelid.scale.y = 0.13 if side == "L" else 0.34
            brow.location.y = 0.003
            outer.location.y = -0.0025
            lip.location.y = -0.001 if side == "L" else 0.003
            lip.location.z = 0.001
        elif name == "blink":
            eyelid.scale.y = 0.025
            eyelid.location.y = -0.0005
        elif name == "grin":
            eyelid.scale.y = 0.8
            brow.location.y = 0.002
            outer.location.y = 0.0005
            lip.location.y = 0.0025
    bpy.context.view_layer.update()
    cam.location = eye
    cam.rotation_euler = (V(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = scale
    scene.render.filepath = str(out / (name + ".jpg"))
    bpy.ops.render.render(write_still=True)
    print("VIGIL VIEW", name, flush=True)
