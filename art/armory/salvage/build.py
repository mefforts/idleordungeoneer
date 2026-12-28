"""Bake and reopen the Salvage Stations gallery with bpy 5.1.2.

Run from the repository root with the original armory and Node dependencies.
Select --review to also generate native companion stills. The optional
SALVAGE_VIEWS environment variable limits the set of rendered guides.
"""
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
BASE = ARMORY / "labor/Iron-Vigil.blend"
HERO = ARMORY / "native/Oathbound-Armory.blend"
NAME = "Salvage-Stations.blend"
SCRIPTS = ROOT / "scripts"
GESTURES = {
    "scavenge": "loosen and lift",
    "clean": "dust and examine",
    "polish": "turn and burnish",
}


def native(step, output):
    import bpy

    assert bpy.app.version[:3] == (5, 1, 2), bpy.app.version
    source = {"bake": BASE, "check": output / NAME, "review": HERO}[step]
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    rigs = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    assert len(rigs) == 1 and len(rigs[0].data.bones) == 213
    if step != "check":
        sys.argv = [str(HERE / "build.py"), "--", str(output)]
        # Keep the native checks and source motion solver in one process.
        sys.path.insert(0, str(HERE))
        runpy.run_path(str(HERE / ("salvage_" + step + ".py")), run_name="__main__")
        return
    rig = rigs[0]
    actions = {a.name for a in bpy.data.actions}
    assert actions == {"Iron Vigil • " + title for title in GESTURES.values()}, actions
    assert all(tuple(a.frame_range) == (1.0, 65.0) for a in bpy.data.actions)
    tools = {o["labor_kind"]: o for o in bpy.data.objects if o.type == "MESH"}
    assert tools.keys() == GESTURES.keys()
    for kind, tool in tools.items():
        assert tool.parent == rig and tool.parent_bone == "weapon.R"
        assert len(tool.data.materials) == 2 and len(tool["contact"]) == 3
        assert len(tool.data.vertices) == len(tool.data.color_attributes["Pigment"].data)
        assert len(tool.data.polygons) > 0
        print("CHECK", kind, len(tool.data.vertices), len(tool.data.polygons), flush=True)
    assert not any(i.source == "FILE" and not i.packed_file for i in bpy.data.images)
    assert not bpy.data.libraries


def build():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--review", action="store_true", help="render additional native views")
    args = parser.parse_args()
    out = args.output.resolve()
    if out == ROOT or any(p == out or p in out.parents for p in
                          (ARMORY, ROOT / "assets", ROOT / "src", ROOT / "tests")):
        parser.error("Choose a separate build directory")
    if not __debug__ or os.environ.get("PYTHONOPTIMIZE"):
        parser.error("Native checks need assertions")
    raw = out / "raw"
    src = out / "src"
    raw.mkdir(exist_ok=True, parents=True)
    src.mkdir(exist_ok=True)
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="2",
               PYTHONDONTWRITEBYTECODE="1")

    def python(*args):
        subprocess.run([sys.executable, *map(str, args)], env=env, check=True)

    def session(key, dest):
        python(__file__, "_native", key, dest)

    session("bake", raw)
    report = json.loads((raw / "audit.json").read_text())
    assert report["bones"] == 213 and report["sourceActions"] == 2
    assert report["sourceSha256"] == hashlib.sha256(BASE.read_bytes()).hexdigest()
    for kind in GESTURES:
        info = report[kind]
        assert info["maximumWrist"] < 35 and info["minimumElbow"] > 37
        assert info["guideError"] < .00001 and info["contactError"] < .00001
    python(SCRIPTS / "portable-gallery.py", raw / NAME, out / NAME)
    session("check", out)
    js = raw / "salvage-catalog.js"
    assert report["catalogBytes"] == js.stat().st_size < 195 * 1024
    env.update(SALVAGE_CATALOG=str(js), SALVAGE_ROOT=str(ROOT), LABOR_ROOT=str(ROOT),
               LABOR_PATCH=str(out))
    shutil.copyfile(js, src / js.name)
    for rig in ("heroCombat", "hero"):
        subprocess.run(["node", str(HERE / "salvage_check.cjs"), rig], env=env, check=True)
        if (ROOT / "tests/labor-expression.cjs").is_file():
            subprocess.run(["node", str(ROOT / "tests/labor-expression.cjs"), rig], env=env, check=True)
    if args.review:
        session("review", out)
    print("SALVAGE verified", js.stat().st_size, hashlib.sha256(js.read_bytes()).hexdigest())


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "_native":
        native(sys.argv[2], Path(sys.argv[3]))
    else:
        build()
