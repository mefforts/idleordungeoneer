"""Stage the actual rig in the native master. Optional proof and pose audit."""

from pathlib import Path
import bpy, sys, os, runpy
from mathutils import Vector as V

out = Path(sys.argv[sys.argv.index("--") + 1])
os.environ.setdefault("REGALIA_PREVIEW", "0")
src = runpy.run_path(str(Path(__file__).resolve().with_name("knight.py")))
scene = bpy.context.scene
rig = src["rig"]
tier = int(os.getenv("REGALIA_TIER", "3"))
hat = os.getenv("REGALIA_HELMET", "1") == "1"
for tr in rig.animation_data.nla_tracks:
    tr.mute = True
scene.render.engine = "CYCLES"
scene.cycles.samples = int(os.getenv("REGALIA_SAMPLES", "7"))
scene.cycles.use_denoising = True
scene.render.threads_mode = "FIXED"
scene.render.threads = 3
scene.render.resolution_x = int(os.getenv("REGALIA_RES", "580"))
scene.render.resolution_y = round(scene.render.resolution_x * 1.25)
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 95
cam = scene.camera
cam.data.type = "ORTHO"
display = [
    ("front", (0.36, -4.9, 1.93), (0, 0, 1), 2.29, None, 0, ""),
    ("back", (-1.71, 4.7, 2.38), (0, 0, 1), 2.29, None, 0, ""),
    ("right", (3.7, -3.1, 2.6), (0, 0, 1), 2.29, None, 0, ""),
    ("chest", (-1.51, -4.6, 2.0), (0, 0, 1.46), 1.18, None, 0, ""),
    ("field", (1.5, -4.5, 5.71), (0, 0, 1), 2.1, "Idle • drawn weapon", 8, "longsword"),
    ("run", (-1.7, -4.7, 2.9), (0, 0, 1), 2.34, "Run • forward", 5, ""),
    ("cast", (-1.7, -4.7, 2.38), (0, 0, 1), 2.60, "Armory • staff cast", 9, "staff"),
    ("strike", (1.1, -4.8, 2.7), (0, 0, 1), 2.43, "Attack • crescent slash", 8, "longsword"),
    ("collapse", (2.8, -3.1, 3.1), (0, 0, 0.61), 2.35, "Defeat • collapse", 31, "longsword"),
    ("evade", (-1.2, -4.9, 1.9), (0, 0, 0.95), 2.31, "Evade • sidestep", 8, "longsword"),
    ("riposte", (1.67, -4.5, 2.63), (0, 0, 0.98), 2.63, "Armory • shield riposte", 9, "shield"),
    ("guard", (-1.2, -5, 2.58), (0, 0, 1), 2.63, "Armory • shield stance", 4, "shield"),
    ("heavy", (1.31, -4.8, 2.52), (0, 0, 1), 2.68, "Armory • greatsword stance", 6, "greatsword"),
    ("bow", (-1.7, -4.7, 2.41), (0, 0, 1), 2.51, "Armory • bow draw", 13, "bow"),
]
for name, eye, target, scale, action, frame, weapon in display:
    if os.getenv("REGALIA_VIEWS") and name not in os.getenv("REGALIA_VIEWS").split(","):
        continue
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        group = o.get("asset_set")
        slot = o.get("equip_slot", "")
        if not group and not o.get("citadel"):
            continue
        show = bool(
            o.get("citadel")
            or (group == "base" and (not hat or slot != "hair"))
            or (group == ["wayfarer", "oathbound", "riftwarden"][tier - 1] and slot.startswith("boots"))
            or (group == "weapons" and (slot == weapon or (weapon == "shield" and slot == "longsword")))
        )
        o.hide_viewport = not show
        o.hide_render = not show
    rig.animation_data.action = None
    for pose in rig.pose.bones:
        pose.matrix_basis.identity()
    if action:
        a = bpy.data.actions[action]
        rig.animation_data.action = a
        rig.animation_data.action_slot = a.slots[0]
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    cam.location = eye
    cam.rotation_euler = (V(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = scale
    scene.render.filepath = str(out / (name + ".jpg"))
    bpy.ops.render.render(write_still=True)
    print("POSE", name, flush=True)
