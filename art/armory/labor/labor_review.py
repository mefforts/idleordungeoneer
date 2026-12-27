"""Render the two-action Iron Vigil add-on with the original modular armor."""

import bpy, sys, os
from pathlib import Path
from mathutils import Vector as V

out = Path(sys.argv[sys.argv.index("--") + 1])
scene = bpy.context.scene
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
with bpy.data.libraries.load(str(out / "Iron-Vigil.blend")) as (a, b):
    b.objects = [o for o in a.objects if "stonecutter" in o or "cross-peen" in o]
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
render = out / "native"
render.mkdir(parents=True, exist_ok=True)
scene.render.engine = "CYCLES"
scene.cycles.samples = int(os.environ.get("LABOR_SAMPLES", "18"))
scene.cycles.use_denoising = True
scene.render.threads_mode = "FIXED"
scene.render.threads = 4
scene.render.resolution_x = scene.render.resolution_y = int(os.environ.get("LABOR_RES", "800"))
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 93
cam = scene.camera
frames = [
    ("mine-stone", "mine", "oathbound", 21, (-4.6, -2, 1.72), (0, -0.16, 0.89), 2.02),
    ("mine-wind", "mine", "wayfarer", 13, (-4.6, -2, 1.72), (0, -0.10, 1.1), 2.44),
    ("forge-blow", "forge", "riftwarden", 21, (-4.6, -2.4, 1.86), (0, -0.16, 0.92), 2.05),
    ("forge-rise", "forge", "oathbound", 12, (-4.6, -2.4, 1.86), (0, -0.10, 1.02), 2.2),
    ("mine-grip", "mine", "oathbound", 17, (-3.6, -1.6, 1.5), (-0.08, -0.38, 1.41), 0.73),
    ("mine-edge", "mine", None, 1, (-4.2, -1, 1.86), (0.0, -0.9, 1.23), 0.89),
    ("forge-edge", "forge", None, 1, (-4.2, -1, 1.86), (-0.10, -0.62, 1.06), 0.54),
]
for label, kind, kit, fr, eye, target, scale in frames:
    if os.environ.get("LABOR_VIEWS") and label not in os.environ.get("LABOR_VIEWS", "").split(","):
        continue
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        if o.get("asset_set"):
            group = o["asset_set"]
            slot = o.get("equip_slot")
            visible = bool(kit) and ((group == "base" and slot != "hair") or group == kit)
        elif o.get("labor_kind"):
            visible = o["labor_kind"] == kind
        else:
            continue
        o.hide_render = not visible
        o.hide_viewport = not visible
    rig.animation_data.action = None
    for p in rig.pose.bones:
        p.matrix_basis.identity()
    a = bpy.data.actions["Iron Vigil • " + ("quarry strike" if kind == "mine" else "forge stroke")]
    rig.animation_data.action = a
    rig.animation_data.action_slot = a.slots[0]
    scene.frame_set(1 + (fr - 1) * 2)
    bpy.context.view_layer.update()
    tool = next(o for o in b.objects if o.get("labor_kind") == kind)
    contact = tool.matrix_world @ V(tool["contact"])
    print("NATIVE LABOR", kind, fr, contact, flush=True)
    if fr == 21:
        edge = (-0.01737, -0.79787, 0.48764) if kind == "mine" else (-0.12674, -0.7432, 0.79594)
        assert (contact - V(edge)).length < 0.003
    cam.location = eye
    cam.rotation_euler = (V(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = scale
    scene.render.filepath = str(render / (label + ".jpg"))
    bpy.ops.render.render(write_still=True)
