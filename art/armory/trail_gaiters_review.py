"""Garment seams, plate overlap and gait, including parry and low sword cut."""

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
scene.cycles.samples = int(os.environ.get("HERO_SAMPLES", "5"))
scene.cycles.use_denoising = True
scene.render.threads_mode = "FIXED"
scene.render.threads = 3
scene.render.resolution_x = scene.render.resolution_y = int(os.environ.get("HERO_RES", "434"))
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 94
cam = scene.camera
cam.data.type = "ORTHO"
with bpy.data.libraries.load(
    str(Path(__file__).resolve().parent / "watch" / "Ash-Branch.blend")
) as (a, b):
    b.actions = ["Ash Branch • drawn weapon"]
from math import sin, cos, tan, pi

with bpy.data.libraries.load(str(Path(__file__).resolve().parent / "cut" / "Ash-Fall.blend")) as (
    a,
    b,
):
    b.actions = list(a.actions)
print("CUTS", [a.name for a in bpy.data.actions if "Ash" in a.name], flush=True)
attack = next(a.name for a in bpy.data.actions if "Ash" in a.name and "Branch" not in a.name)
idle = "Ash Branch • drawn weapon"
with bpy.data.libraries.load(
    str(Path(__file__).resolve().parent / "parry" / "Lantern-Parry.blend")
) as (a, b):
    b.actions = list(a.actions)
ward = "Lantern • sword ward"
poses = [
    ("hip", (-0.8, -4.84, 1.46), (0, -0.04, 0.90), 0.775, "wayfarer", idle, 1),
    ("boots", (-1.18, -4.91, 1.04), (0, -0.054, 0.54), 1.26, "wayfarer", idle, 1),
    ("back-step", (1.44, 4.79, 1.48), (0, 0.03, 0.52), 1.37, "wayfarer", "Run • forward", 9),
    ("step", (-4.37, -2.23, 1.12), (0, -0.06, 0.55), 1.32, "wayfarer", "Run • forward", 6),
    ("ward", (0.88, -4.55, 1.51), (0, -0.04, 0.52), 1.38, "wayfarer", ward, 29),
    ("cut", (-1.23, -4.76, 1.45), (0, -0.06, 0.49), 1.52, "wayfarer", attack, 16),
    ("apex", (-2.47, -4.96, 1.44), (0, -0.002, 0.685), 1.5, "wayfarer", attack, 31),
    ("kit", (-1.18, -4.91, 1.87), (0, -0.05, 1.0), 2.29, "wayfarer", idle, 1),
    ("ward-phone", (-1.21, -4.86, 4.3), (0, -0.06, 1.15), 2.56, "wayfarer", ward, 29),
    ("eyes", (-0.37, -4.8, 1.97), (0, -0.03, 1.719), 0.48, "wayfarer", idle, 1),
    ("quarter", (-3.03, -3.92, 2.48), (0, -0.03, 1.65), 0.595, "wayfarer", idle, 1),
    ("temple", (3.21, -3.53, 2.04), (0, -0.03, 1.685), 0.515, "wayfarer", idle, 1),
    ("nape", (2.55, 4.21, 3.04), (0.018, 0.022, 1.69), 0.48, "wayfarer", idle, 1),
    ("crown", (-1.21, -4.86, 4.3), (0, -0.03, 1.695), 0.57, "wayfarer", idle, 1),
    ("front", (-1.18, -4.91, 1.87), (0, -0.03, 1.41), 1.16, "wayfarer", idle, 1),
    ("front-phone", (-1.21, -4.86, 4.30), (-0.12, -0.12, 1.15), 2.56, "wayfarer", idle, 1),
    ("back", (1.74, 4.75, 2.38), (0, 0.08, 1.34), 1.43, "wayfarer", idle, 10),
    ("back-phone", (1.21, 4.86, 4.30), (0, 0, 1.15), 2.56, "wayfarer", idle, 1),
    ("stride-phone", (-2.3, 4.36, 4.30), (0, 0, 1.15), 2.56, "wayfarer", "Run • forward", 9),
    ("side-phone", (4.86, 0.32, 4.30), (0, -0.09, 1.16), 2.56, "wayfarer", idle, 21),
    ("strike-phone", (-1.21, -4.86, 4.30), (0, -0.12, 1.15), 2.56, "wayfarer", attack, 16),
]
for name, eye, target, scale, kit, act, fr in poses:
    if os.environ.get("HERO_VIEWS") and name not in os.environ.get("HERO_VIEWS", "").split(","):
        continue
    rig.scale.z = 1.54 / 1.29 if name.endswith("-phone") else 1.0
    helmet = kit != "wayfarer"
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.get("asset_set"):
            continue
        s = o["asset_set"]
        slot = o["equip_slot"]
        show = (
            (s == "base" and (not helmet or slot != "hair"))
            or (s == kit and (helmet or slot != "headgear"))
            or (s == "weapons" and slot == "longsword" and name not in ("profile", "sightline"))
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
