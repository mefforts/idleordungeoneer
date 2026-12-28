"""Render the Warding Stations add-on with the original modular armor."""

import bpy, sys, os
from pathlib import Path
from mathutils import Vector as V

out = Path(sys.argv[sys.argv.index("--") + 1])
scene = bpy.context.scene
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
with bpy.data.libraries.load(str(out / "Warding-Stations.blend")) as (a, b):
    b.objects = [o for o in a.objects if "swallow shuttle" in o or "star graver" in o]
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
scene.cycles.samples = int(os.environ.get("WARDING_SAMPLES", "7"))
scene.cycles.use_denoising = True
scene.render.threads_mode = "FIXED"
scene.render.threads = int(os.environ.get("WARDING_THREADS", "1"))
scene.render.resolution_x = scene.render.resolution_y = int(os.environ.get("WARDING_RES", "520"))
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


sys.path.insert(0, str(Path(__file__).resolve().parent))
from warding_motion import DISK, TOP, TAB, TAB_AXIS, stroke, shuttle

disk = guide("Rune blank", DISK - 0.020 * TOP, DISK, 0.143, (0.08, 0.14, 0.26))
tab = guide(
    "Grip on the blank", TAB - TAB_AXIS*.081, TAB + TAB_AXIS*.081, .0117, (0.52, 0.22, 0.062)
)
handle = guide(
    "The moving batten", V((-0.305, 0, 0)), V((0.305, 0, 0)), 0.014, (0.48, 0.255, 0.119)
)
rim = guide("Batten lip", V((-0.271, 0, 0)), V((0.264, 0, 0)), 0.009, (0.274, 0.121, 0.051))
frames = [
    ("ward-pick", "ward", "wayfarer", 8, (-2.15, -4.42, 2.77), (0, -0.15, 1), 2.04),
    ("ward-throw", "ward", "wayfarer", 20, (-2.15, -4.42, 2.77), (0, -0.15, 1), 2.04),
    ("ward-beat", "ward", "wayfarer", 48, (-2.15, -4.42, 2.77), (0, -0.15, 1), 2.04),
    ("ward-hold", "ward", "wayfarer", 20, (-1.22, -3.97, 2.79), (0, -0.40, 0.99), 0.80),
    ("ward-shuttle", "ward", None, 8, (-1.3, -2.81, 2.72), (-0.248, -0.41, 0.973), 0.39),
    ("rune-touch", "rune", "wayfarer", 12, (-4.46, -2.1, 2.53), (0, -0.16, 0.95), 2.06),
    ("rune-tip", "rune", "wayfarer", 32, (-4.46, -2.1, 2.53), (0, -0.16, 0.95), 2.06),
    ("rune-rise", "rune", "wayfarer", 0, (-4.46, -2.1, 2.53), (0, -0.16, 0.95), 2.06),
    ("rune-hold", "rune", "wayfarer", 32, (-3.35, -2.2, 3.572), (-0.04, -0.414, 1.07), 0.77),
    ("rune-edge", "rune", None, 32, (-3.22, -2.62, 1.77), (-0.08, -0.476, 1.093), 0.396),
]
for label, kind, kit, fr, eye, target, scale in frames:
    if os.environ.get("WARDING_VIEWS") and label not in os.environ.get("WARDING_VIEWS", "").split(
        ","
    ):
        continue
    disk.hide_render = tab.hide_render = not (kind == "rune" and kit)
    handle.hide_render = rim.hide_render = not (kind == "ward" and kit)
    bar = shuttle(fr / 64)[1].translation
    handle.location = V((0, bar.y, bar.z))
    rim.location = handle.location - V((0, 0, 0.079))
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
        "Iron Vigil • " + ("pass and beat" if kind == "ward" else "inscribe the kite")
    ]
    rig.animation_data.action = a
    rig.animation_data.action_slot = a.slots[0]
    scene.frame_set(1 + fr)
    bpy.context.view_layer.update()
    tool = next(o for o in b.objects if o.get("labor_kind") == kind)
    contact = tool.matrix_world @ V(tool["contact"])
    print("NATIVE WARDING", kind, fr, contact, flush=True)
    if kind == "ward":
        assert (contact - shuttle(fr / 64)[0] @ V(tool["contact"])).length < 0.0001
    if kind == "rune" and 12 <= fr <= 52:
        assert (contact - stroke(fr / 64)).length < 0.0001
    cam.location = eye
    cam.rotation_euler = (V(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = scale
    scene.render.filepath = str(render / (label + ".jpg"))
    bpy.ops.render.render(write_still=True)
