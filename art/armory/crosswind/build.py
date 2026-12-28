"""Rebuild Crosswind in a separate directory. Run with Python 3.13 and bpy 5.1.2."""

from pathlib import Path
import argparse
import hashlib
import json
import os
import runpy
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ARMORY = HERE.parent
ROOT = ARMORY.parents[1]
SCRIPTS = ROOT / "scripts"
MASTER = ARMORY / "native/Oathbound-Armory.blend"
SLOTS = ("neck", "shoulders.R", "cloak")


def session(task, src, dst):
    """Every destructive Blender operation runs in a fresh, unsaved scene."""
    import bpy
    assert bpy.app.version[:3] == (5, 1, 2), bpy.app.version
    bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    assert len(rig.data.bones) == 213 and len(bpy.data.actions) == 21
    images = [i for i in bpy.data.images if i.source == "FILE"]
    assert images and all(i.packed_file and i.packed_file.size for i in images)
    print(task, "packed maps", len(images), flush=True)
    sys.argv = [str(HERE / "build.py"), "--", str(dst)]
    if task in ("cowl", "contacts"):
        runpy.run_path(str(HERE / (task + ".py")), run_name="__main__")
        return

    assert task in ("hero", "heroCombat") and rig.get("crosswind_cowl")
    # Only these slots will be accepted downstream. The normal exporter still
    # receives the complete skeleton, its animation data and the original maps.
    discard = [
        o for o in bpy.data.objects if o.type == "MESH" and
        (o.get("asset_set") != "wayfarer" or o.get("equip_slot") not in SLOTS)
    ]
    bpy.data.batch_remove(ids=discard)
    assert {o["equip_slot"] for o in bpy.data.objects if o.type == "MESH"} == set(SLOTS)
    bpy.context.view_layer.update()
    if task == "heroCombat":
        sys.argv.append("--combat")
    try:
        bpy.ops.export_scene.gltf.get_rna_type()
    except (KeyError, RuntimeError, AttributeError):
        import addon_utils
        addon_utils.enable("io_scene_gltf2", default_set=False)
    runpy.run_path(str(ARMORY / "export_armory.py"), run_name="__main__")


def build():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("--step", type=int, default=1, choices=range(1, 13),
                     help="frame interval for motion review, use 1 for final results")
    cli.add_argument("--reference", action="store_true",
                     help="also record the original drape at the same motion samples")
    cli.add_argument("--resume", action="store_true",
                     help="continue from an already cleaned native file in the output folder")
    args = cli.parse_args()
    out = args.output.resolve()
    if out == ROOT or any(p == out or p in out.parents for p in (ARMORY, ROOT / "assets")):
        cli.error("Choose a distinct build directory")
    if not __debug__ or os.environ.get("PYTHONOPTIMIZE"):
        cli.error("Native validation requires assertions")
    raw, log, native = out / "raw", out / "review", out / "native"
    for p in (raw, log, native):
        p.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="2",
               FIT_STEP=str(args.step), PYTHONDONTWRITEBYTECODE="1")

    def run(*args):
        subprocess.run([sys.executable, *map(str, args)], env=env, check=True)

    def launch(step, source, destination):
        run(HERE / "build.py", "_session", step, source, destination)

    clean = native / MASTER.name
    if not args.resume:
        print("Source SHA256", hashlib.sha256(MASTER.read_bytes()).hexdigest(), flush=True)
        launch("cowl", MASTER, raw)
        shutil.copyfile(raw / "fit.json", log / "fit.json")
        run(SCRIPTS / "portable-gallery.py", raw / MASTER.name, clean)
    fit = json.loads((log / "fit.json").read_text())
    assert set(fit["edited"]) == set(SLOTS) and clean.is_file()
    for key in ("heroCombat", "hero"):
        launch(key, clean, raw / (key + ".glb"))
    run(HERE / "fit_slots.py", ROOT / "assets/sculpture", raw,
        out / "assets/sculpture", log / "slots.json")
    launch("contacts", clean, log)
    if args.reference:
        launch("contacts", MASTER, log / "reference")


if __name__ == "__main__":
    if sys.argv[1:2] == ["_session"]:
        session(sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]))
    else:
        build()
