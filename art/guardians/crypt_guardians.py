"""Author, inspect or re-export the two souls sworn to Blackglass."""

from pathlib import Path
import sys, bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reliquary import *
import guardian_export as ge

BUDGET = {"crypt_keeper": (30000, 14000), "spectral_knight": (32000, 15000)}


def skeleton(knight):
    bones = {}

    def add(label, p, parent):
        bones[label] = (*axis(*p), parent)

    add("root", (0, 0, 0), None)
    add("hip", (0, 0.04, 1.21), "root")
    add("chest", (0, 0.02, 1.58), "hip")
    add("head", (0, -0.09, 2.34), "chest")
    if knight:
        add("heart", (0, -0.531, 1.905), "chest")
    if not knight:
        add("train", (0, 0.15, 1.285), "hip")
    add("jaw", (0, -0.22, 2.55), "head")
    for s in SIDES:
        add(ref("upper", s), (s * 0.57, 0, 2.09), "chest")
        add(ref("elbow", s), (s * 0.845, -0.066, 1.655), ref("upper", s))
        hand = (0.925, -0.422, 1.41) if s > 0 else (-0.925, -0.428, 1.28)
        add(ref("hand", s), hand, ref("elbow", s))
        add(ref("veil", s), (s * 0.31, 0.16, 1.31), "hip")
        add(ref("edge", s), (s * 0.33, 0.3, 0.69), ref("veil", s))
        if knight:
            add(ref("thigh", s), (0.24 * s, 0.035, 1.23), "hip")
            add(ref("knee", s), (0.353 * s, -0.104, 0.68), ref("thigh", s))
            add(ref("ankle", s), (0.416 * s, 0.01, 0.22), ref("knee", s))
    add("relic", (0.925, -0.422, 1.41), "handL")
    if knight:
        for i in range(4):
            add("digit" + str(i), (-0.925 + 0.048 * (i - 1.5), -0.44, 1.408), "handR")
    else:
        add("bell", (-0.925, -0.48, 1.196), "handR")
    add("pennant", (0.925, -0.405, 2.835) if knight else (1.467, -0.252, 2.865), "relic")
    return sk.make_rig("spectral_knight" if knight else "crypt_keeper", bones)


def sculpt(name):
    knight = name == "spectral_knight"
    rig = skeleton(knight)
    if knight:
        import vesper

        vesper.build()
    else:
        import ossuary

        ossuary.build()
    import crypt_motion

    crypt_motion.animate(rig)
    bpy.context.view_layer.update()
    return rig


if __name__ == "__main__":
    out = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    out.mkdir(exist_ok=True, parents=True)
    names = os.getenv("DUSK_ACTORS", "crypt_keeper,spectral_knight").split(",")
    sk.clear()
    for name in names:
        rig = sculpt(name)
        print(name, counts(sk.PARTS), flush=True)
    ge.write(
        "cryptGuardians",
        out / "Blackglass-Sentries.blend",
        out / "cryptGuardians.glb",
        BUDGET,
        partial=len(names) < 2,
    )
