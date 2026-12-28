"""Check an assembled armory and gallery against their installed game catalogs.

Use a fresh Python 3.13 process with bpy 5.1.2. This reads the two native
masters without running embedded scripts, and never resaves the files.
"""
import argparse
import gzip
import json
from pathlib import Path
import re
import runpy
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PORTABLE = runpy.run_path(str(HERE / "portable-gallery.py"))
STREAM = runpy.run_path(str(HERE / "share-sculpture-images.py"))
# Check decoded blend blocks too. Brush defaults and stale paths are not
# necessarily visible through bpy.data.images or the loaded scene.
DRIVE = re.compile(rb"(?i)(?:^|[\0\s])(?:[a-z]:[\\/]|file:/)[ -~]{4,}\x00")
PATH = re.compile(r'(?i)(?:^|[\s"=])(?:[a-z]:[\\/]|file:/|\\\\|/(?:[\w.-]+/){2,})')


def fields(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield k
            yield from fields(v)
    elif isinstance(obj, list):
        for item in obj:
            yield from fields(item)
    elif isinstance(obj, str):
        yield obj


def check_labels(values):
    for s in values:
        # Never print a suspect string in a public runner log.
        assert not PATH.search(s), "Metadata contains a machine-specific path"


def open_master(path, image_count):
    import bpy
    raw = PORTABLE["unpack"](path)
    assert raw.startswith(b"BLENDER")
    assert not PORTABLE["HOST"].search(raw) and not DRIVE.search(raw), "Non-portable blend field"
    del raw
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    assert not bpy.data.libraries and not any(o.library for o in bpy.data.objects)
    for ids in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.images,
                bpy.data.actions, bpy.data.armatures):
        assert all(o.name.strip() for o in ids)
        check_labels(o.name for o in ids)
    assert not bpy.data.texts, "unexpected embedded script"
    for block in bpy.data.user_map():
        anim = getattr(block, "animation_data", None)
        assert not anim or not any(f.driver.type == "SCRIPTED" for f in anim.drivers), "scripted driver"
    images = [i for i in bpy.data.images if i.source == "FILE"]
    assert len(images) == image_count
    for i in images:
        assert i.packed_file and i.packed_file.size
        # A packed-only generated map can have no source name. If it
        # carries a name, both Blender and packed paths must be portable.
        for name in [i.filepath, *(part.filepath for part in i.packed_files)]:
            if not name:
                continue
            if name==i.filepath:
                assert name.startswith("//") and not name.startswith("///"), "Non-relative image"
            filename = name.removeprefix("//")
            assert not filename.startswith(("/", "\\")) and ".." not in Path(filename).parts
            check_labels([filename])
    print(path.name, len(bpy.data.meshes), "named meshes,", len(images), "packed maps")
    return bpy


def armory(path):
    bpy = open_master(path, 33)
    rig, = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    assert rig.get("crosswind_cowl") and rig.get("lantern_vow_v1")
    slots = {(o["asset_set"], o["equip_slot"]) for o in bpy.data.objects
             if o.type == "MESH" and o.get("asset_set") and o.get("equip_slot")}
    bones = set(rig.data.bones.keys())
    clips = set(bpy.data.actions.keys())
    assert len(bones) == 213 and len(clips) == 21 and len(slots) == 48
    return slots, bones, clips


def crypt(path):
    bpy = open_master(path, 15)
    roots = {o["landmark"]: o for o in bpy.data.objects if o.get("landmark")}
    assert len(roots) == 19
    edits = {}
    for key in ("fallen_effigy", "votive_candles"):
        obj = roots[key]
        assert obj.get("procession") == len(obj.children) >= 50
        edits[key] = obj["procession"]
    return set(roots), edits


def catalog(directory, dictionary, manifest, key):
    item = manifest[key]
    payload = (directory / (key + ".glb.gz")).read_bytes()
    assert STREAM["digest"](payload) == item["sha256"] and len(payload) == item["bytes"]
    carrier = gzip.decompress(payload)
    assert carrier[:4] == b"BGL3"
    assert struct.unpack_from("<I", carrier, 8)[0] == item["sharedImageCount"]
    inner = STREAM["restore_inner"](carrier, dictionary)
    raw, _ = STREAM["image_spans"](inner)
    assert STREAM["digest"](raw) == item["restoredSha256"] and len(raw) == item["glbBytes"]
    offset = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20:20+offset])
    assert doc["asset"]["version"] == "2.0"
    assert all("uri" not in row for k in ("images", "buffers") for row in doc[k])
    assert all("bufferView" in im for im in doc["images"])
    assert len(doc["images"]) == item["images"]
    check_labels(fields(doc))
    print(key, len(doc["nodes"]), "nodes,", len(doc["images"]), "embedded images")
    return doc


def check_hero(doc, expected):
    slots, bones, clips = expected
    nodes = doc["nodes"]
    controls, = doc["skins"]
    tags = [(n["extras"]["asset_set"], n["extras"]["equip_slot"]) for n in nodes if "mesh" in n]
    joints = [nodes[j]["name"] for j in controls["joints"]]
    actions = [a["name"] for a in doc["animations"]]
    for values, source, label in ((tags, slots, "slots"), (joints, bones, "joints"),
                                   (actions, clips, "motions")):
        assert len(values) == len(source) and set(values) == source, label
    return sorted(tags), joints, sorted(actions)


def check_gallery(doc, expected):
    keys, edits = expected
    nodes = doc["nodes"]
    groups = [n for n in nodes if n.get("extras", {}).get("landmark")]
    assert len(groups) == len(keys) and {n["extras"]["landmark"] for n in groups} == keys
    for node in groups:
        extras = node["extras"]
        name = extras["landmark"]
        if name in edits:
            assert extras.get("procession") == edits[name]
        tiers = [nodes[c]["extras"]["sculpture_lod"] for c in node["children"]]
        assert sorted(tiers) == (["near"] if name.startswith("crypt_cover_") else ["far", "near"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets", type=Path, default=ROOT / "assets/sculpture")
    parser.add_argument("--armory", type=Path, default=ROOT / "art/armory/native/Oathbound-Armory.blend")
    parser.add_argument("--crypt", type=Path, default=ROOT / "art/crypt/native/Blackglass-Architecture.blend")
    args = parser.parse_args()
    if not __debug__ or sys.flags.optimize:
        parser.error("Run with assertions enabled")
    manifest = json.loads((args.assets / "manifest.json").read_text())
    dictionary = (args.assets / "shared-images.bin").read_bytes()
    def read(key):
        return catalog(args.assets, dictionary, manifest, key)
    expected = armory(args.armory.resolve())
    assert check_hero(read("hero"), expected) == check_hero(read("heroCombat"), expected)
    check_gallery(read("landmarks"), crypt(args.crypt.resolve()))
    print("Portable native sources and matching release metadata verified")


if __name__ == "__main__":
    main()
