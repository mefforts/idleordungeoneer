"""Turntable and native camera review for both Blackglass sentries."""

import sys, os, bpy
from pathlib import Path
from mathutils import Vector as V

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
import reliquary as rel
from reliquary import sk
import guardian_export as ge


def review(rig, out):
    scene = bpy.context.scene
    rig.location = (0, 0, 0)
    cam = sk.setup_studio()
    for ob in scene.objects:
        if ob.type == "LIGHT":
            ob.data.energy *= 2.4
            ob.location *= 1.34
            ob.rotation_euler = (
                (V((0, -0.09, 1.63)) - ob.location).to_track_quat("-Z", "Y").to_euler()
            )
    for light in ("Amber canopy key", "Soft face fill"):
        scene.objects[light].data.energy *= 0.64
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.064, 0.112, 0.18, 1)
    floor = scene.objects["Studio floor"]
    floor.data.materials[0].diffuse_color = (0.023, 0.042, 0.071, 1)
    scene.render.threads_mode = "FIXED"
    scene.render.threads = int(os.getenv("DUSK_THREADS", "1"))
    scene.cycles.samples = int(os.getenv("DUSK_SAMPLES", "4"))
    scene.cycles.use_denoising = True
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 96
    scene.render.use_persistent_data = True
    # Optional, inspect exactly the joined meshes used by the game.
    lod = os.getenv("DUSK_LOD")
    if lod:
        from crypt_guardians import BUDGET

        dump = out / "geometry.glb"
        ge.export("cryptGuardians", dump, BUDGET, partial=True)
        for piece in rig.children_recursive:
            if piece.type == "MESH":
                piece.hide_render = piece.get("sculpture_lod", "both") not in ("both", lod)
        dump.unlink()
    for other in [o for o in scene.objects if o.type == "ARMATURE" and o != rig]:
        for part in other.children_recursive:
            part.hide_render = True
    data = rig.animation_data_create()
    for tr in data.nla_tracks:
        tr.mute = True
    views = [
        ("front", (0, -6.6, 2.78), (0.16, 0, 2.0), 4.8, "idle", 0),
        ("turn", (-3.27, -5.92, 3.33), (0.12, -0.1, 2.0), 4.82, "idle", 0),
        ("face", (-0.87, -5.32, 3.38), (0, -0.16, 2.68), 1.53, "idle", 0),
        ("side", (5.35, -3.41, 3.12), (0, -0.16, 1.77), 4.52, "idle", 0),
        ("back", (2.74, 5.74, 3.48), (0, 0.04, 1.72), 4.6, "idle", 0),
        ("phone", (-1.47, -5.26, 5.7), (0.11, -0.2, 1.79), 4.64, "idle", 0.12),
        ("march", (2.53, -5.3, 3.79), (0.13, -0.1, 1.81), 4.6, "travel", 0.24),
        ("tell", (-1.33, -5.36, 4.65), (0.04, -0.24, 2.27), 5.69, "attack", 0.54),
        ("strike", (-3.15, -4.77, 5.42), (-0.08, -0.61, 1.58), 5.38, "attack", 0.8),
        ("rite", (-2.16, -4.88, 3.82), (-0.03, -0.28, 2.25), 5.78, "invocation", 0.8),
        ("stagger", (2.17, -5.1, 3.57), (0.2, -0.04, 1.77), 4.93, "stagger", 0.28),
    ]
    for name, eye, target, scale, action, t in views:
        wanted = os.getenv("DUSK_VIEWS", "").split(",")
        if wanted[0] and name not in wanted:
            continue
        a = bpy.data.actions.get(rig["creature"] + " • " + action)
        ge.reset(rig)
        if a:
            data.action = a
            data.action_slot = a.slots[0]
            scene.frame_set(round(t * a.frame_range[1]))
        bpy.context.view_layer.update()
        if name != "face":
            sk.camera(cam, eye, target, scale)
            bpy.context.view_layer.update()
            deps = bpy.context.evaluated_depsgraph_get()
            A = cam.matrix_world.inverted()
            vertices = [
                A @ (o.matrix_world @ v.co)
                for o in rig.children_recursive
                if o.type == "MESH" and not o.hide_render
                for v in o.evaluated_get(deps).data.vertices
            ]
            scale = max(scale, 2.16 * max(max(abs(v.x), abs(v.y)) for v in vertices))
            print("SCALE", name, scale, flush=True)
        sk.render(
            cam,
            str(out / (name + ".jpg")),
            eye,
            target,
            scale,
            size=int(os.getenv("DUSK_RES", "400")),
        )
        print("VIEW", name, flush=True)


if __name__ == "__main__":
    out = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    out.mkdir(exist_ok=True, parents=True)
    region = os.getenv("DUSK_RIG", "crypt_keeper")
    rig = next(
        (o for o in bpy.data.objects if o.type == "ARMATURE" and o.get("creature") == region), None
    )
    if rig is None:
        sk.clear()
        from crypt_guardians import sculpt

        rig = sculpt(region)
    print("BODY", rel.counts([o for o in rig.children_recursive if o.type == "MESH"]), flush=True)
    review(rig, out)
