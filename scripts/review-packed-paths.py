"""Summarize packed-only source types without disclosing any file name."""
from pathlib import PurePosixPath
from collections import Counter
import bpy, sys
for path in sys.argv[1:]:
    bpy.ops.wm.open_mainfile(filepath=path, load_ui=False, use_scripts=False)
    images = [im for im in bpy.data.images if im.source == "FILE"]
    result = Counter()
    for im in images:
        assert im.packed_file and im.packed_file.size
        for kind, file, value in [("source", im, im.filepath), *(("entry", f, f.filepath) for f in im.packed_files)]:
            name=value.removeprefix("//").replace(chr(92),"/")
            parts=PurePosixPath(name).parts
            writable = not file.is_property_readonly("filepath")
            result[(kind, bool(value), value.startswith("//"), name.startswith("/"), parts.count(".."), writable)] += 1
    print("TYPES source,present,relative,slash,parents,writable", len(images), result,flush=True)
    print("NATIVE", len(bpy.data.objects), len(bpy.data.actions), len({(o.get("asset_set"),o.get("equip_slot")) for o in bpy.data.objects if o.type=="MESH" and o.get("asset_set") and o.get("equip_slot")}), flush=True)
