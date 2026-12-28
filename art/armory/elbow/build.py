"""Fit the Wayfarer forearm guards. Run with Python 3.13 + bpy 5.1.2."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ARMORY = HERE.parent
ROOT = HERE.parents[2]
SCRIPTS = ROOT / "scripts"
MASTER = ARMORY / "native/Oathbound-Armory.blend"
EDITS = (("wayfarer", "hands.L"), ("wayfarer", "hands.R"))


def session(kind, source, dest):
    import bpy
    assert bpy.app.version[:3] == (5, 1, 2)
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    assert len(bpy.data.actions) == 21
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    assert len(rig.data.bones) == 213 and rig.get("crosswind_cowl")
    maps = [im for im in bpy.data.images if im.source == "FILE"]
    assert len(maps) == 33 and all(im.packed_file and im.packed_file.size for im in maps)
    if kind == "sculpt":
        runpy.run_path(str(HERE / "sculpt.py"))["sculpt"](dest, rig)
        return
    assert kind in ("hero", "heroCombat") and rig.get("rolled_couters")
    remove = [o for o in bpy.data.objects if o.type == "MESH" and
              (o.get("asset_set"), o.get("equip_slot")) not in EDITS]
    bpy.data.batch_remove(ids=remove)
    bpy.context.view_layer.update()
    try:
        bpy.ops.export_scene.gltf.get_rna_type()
    except (KeyError, RuntimeError, AttributeError):
        import addon_utils
        addon_utils.enable("io_scene_gltf2", default_set=False)
    sys.argv = ["export_armory.py", "--", str(dest)]
    if kind == "heroCombat":
        runpy.run_path(str(HERE / "sculpt.py"))["compact"](rig)
        sys.argv.append("--combat")
    runpy.run_path(str(ARMORY / "export_armory.py"), run_name="__main__")


def combine(base, fragments, dest, audit):
    # The same selective assembler used by the three independent clothing slots.
    slots = runpy.run_path(str(ARMORY / "crosswind/fit_slots.py"))
    assemble = slots["assemble"]
    assemble.__globals__["SLOTS"] = EDITS
    assemble.__globals__["PAINT"] = {}
    dest.mkdir(parents=True, exist_ok=True)
    dictionary = (base / "shared-images.bin").read_bytes()
    manifest = json.loads((base / "manifest.json").read_text())
    checks = {}
    for key in ("heroCombat", "hero"):
        prior = manifest[key].copy()
        checks[key] = assemble(key, base, fragments, dest, manifest, dictionary)
        assert checks[key]["unchanged"] == 46
        old = slots["load_catalog"](base / (key + ".glb.gz"), prior, dictionary)[0]
        current = slots["load_catalog"](dest / (key + ".glb.gz"), manifest[key], dictionary)[0]
        assert old.doc["textures"] == current.doc["textures"]
        assert old.doc["materials"]==current.doc["materials"]
        assert checks[key]["triangles"] <= prior["triangles"] + (20 if key=="heroCombat" else 1800)
        for slot in EDITS:
            report=checks[key]["edited"][":".join(slot)]
            side=slot[1][-1]
            assert {"upper_arm."+side,"forearm."+side,"hand."+side} <= set(report["joints"])
            assert "Wayfarer • laminated welt leather" in [v["name"] for v in report["materials"]]
            print("GUARD",key,slot,report,flush=True)
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    audit.write_text(json.dumps(checks, indent=2, ensure_ascii=False) + "\n")


def main():
    if not __debug__ or os.environ.get("PYTHONOPTIMIZE"):
        raise SystemExit("Use enabled assertions for this bake.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--export-only", action="store_true")
    parser.add_argument("--assemble-only", action="store_true")
    args = parser.parse_args()
    out = args.out.resolve()
    if any(p == out or p in out.parents for p in (ROOT / "assets", ROOT / "art")):
        parser.error("Use a separate output folder")
    raw, native = out / "raw", out / "native"
    for path in (raw, native):
        path.mkdir(parents=True, exist_ok=True)
    clean = native / MASTER.name
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="2")
    def run(*cmd):
        subprocess.run([sys.executable, *map(str, cmd)], env=env, check=True)
    def launch(kind, source, dest):
        run(HERE / "build.py", "_session", kind, source, dest)
    if not args.assemble_only:
        if not args.export_only:
            print("Source", hashlib.sha256(MASTER.read_bytes()).hexdigest(), flush=True)
            launch("sculpt", MASTER, raw / MASTER.name)
            run(SCRIPTS / "portable-gallery.py", raw / MASTER.name, clean)
        for key in ("heroCombat", "hero"):
            launch(key, clean, raw / (key + ".glb"))
    combine(ROOT / "assets/sculpture", raw, out / "assets/sculpture", out / "audit.json")


if __name__ == "__main__":
    if sys.argv[1:2] == ["_session"]:
        session(sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]))
    else:
        main()
