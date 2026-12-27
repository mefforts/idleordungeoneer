"""Verify and export a saved Blackglass gallery, without rebuilding any mesh."""

from pathlib import Path
import bpy, json, re, struct, sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from crypt_guardians import BUDGET
import guardian_export as ge
import crypt_fit


def reload_gallery(out):
    rigs = {o["creature"]: o for o in bpy.context.scene.objects if o.type == "ARMATURE"}
    assert set(rigs) == set(BUDGET) and len(bpy.data.actions) == 10
    # The inks are entirely vertex painted and must have no texture file dependencies.
    assert not any(img.type == "IMAGE" for img in bpy.data.images)
    assert not bpy.data.libraries
    stats = {}
    for name, rig in rigs.items():
        pieces = [p for p in rig.children_recursive if p.type == "MESH"]
        expected = (194, 19) if name == "crypt_keeper" else (204, 28)
        assert (len(pieces), len(rig.data.bones)) == expected
        assert all(o.data.color_attributes.get("Pigment") for o in pieces)
        mats = {m for p in pieces for m in p.data.materials}
        assert len(mats) == 4
        assert all(
            any(n.type == "VERTEX_COLOR" and n.layer_name == "Pigment" for n in m.node_tree.nodes)
            for m in mats
        )
        stats[name] = {
            "pieces": len(pieces),
            "joints": len(rig.data.bones),
            "inkMaterials": sorted(m.name for m in mats),
        }
        fits = crypt_fit.audit(rig)
        assert [r["clip"] for r in fits] == list(ge.CLIPS) and sum(
            r["samples"] for r in fits
        ) == 257
        for row in fits:
            assert not row["hits"] and row["low"] > 0 and row["edgeLow"] > 1
            assert row["deltaMax"] < 1 and row.get("closure", 0) < 0.00002
            if name == "crypt_keeper":
                assert row["handleGap"] < 0.0005
            else:
                assert row["planted"] < 0.012
                if row["clip"] in ("idle", "stagger", "invocation"):
                    assert row["slip"] < 0.003
            if row["clip"] == "attack":
                lo, hi = row["contactBounds"]
                assert lo[0] < 0 < hi[0] and hi[1] < -2.6 and lo[2] > 1 and hi[2] < 1.84
        (out / (name + ".json")).write_text(json.dumps(fits, indent=2) + "\n")
    (out / "source.json").write_text(json.dumps(stats, indent=2) + "\n")
    file = out / "cryptGuardians.glb"
    ge.export("cryptGuardians", file, BUDGET)
    raw = file.read_bytes()
    assert not re.search(
        rb"/(?:workspace|home|tmp|var|usr|opt|mnt|private|Users|build|root|run|snap|Applications)/|[A-Za-z]:[\\/](?:Users|Windows)[\\/]",
        raw,
    )
    doc = json.loads(raw[20 : 20 + struct.unpack_from("<I", raw, 12)[0]])
    assert not doc.get("images") and len(doc["skins"]) == 2
    assert len(doc["animations"]) == 10
    assert len(doc["materials"]) == 4
    print("Blackglass portable gallery checked:", stats, flush=True)


if __name__ == "__main__":
    target = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    target.mkdir(exist_ok=True, parents=True)
    reload_gallery(target)
