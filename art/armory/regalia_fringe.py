"""Fit visible hair inside the Meridian hood, Kestrel cap and Citadel sallet.

Run with the same native armature as crest_cuts.py. The utility is reused
without replacing the five full haircut exports or altering the master.
"""

from pathlib import Path
import bpy, json, os, sys, tempfile, runpy

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
source = Path(__file__).resolve().with_name("crest_cuts.py")
# Reuse the original crown cage, transported lock profile and two detail
# encoders. Keep unrelated haircut outputs in a temporary build directory.
argv = sys.argv
try:
    with tempfile.TemporaryDirectory(prefix="fitted-crown-") as scratch:
        sys.argv = [*argv[: argv.index("--") + 1], scratch]
        native = runpy.run_path(str(source))
finally:
    sys.argv = argv
rig, cap = native["rig"], native["cap"]
native["names"][0] = "Fringe beneath an open headpiece"
native["styles"][0] = []


def strand(path, tone="ink", roll=0):
    # Reserve vertical travel for the expression joints just above the eye sockets.
    def knot(x, y, z, w, d):
        c = max(0, 1 - ((z - 1719) / 49) ** 2)
        lift = (4 if abs(x) > 61 else 10) * c
        return x, y, z + lift, w * (1 - 0.071 * c), d

    native["strand"](0, [knot(*p) for p in path], tone, roll)


# fmt: off
# Roots are seated behind the binding. The two low temple locks turn
# slightly forward to follow the cheek, and stop above the ear lobes.
strand([(-32,-44,1776,8,6),(-65,-51,1746,21,14),(-73,-44,1706,20,13),(-69,-46,1663,12,9),(-75,-31,1634,.5,.4)],'shade')
strand([(44,-39,1780,7,5),(73,-44,1737,18,14),(78,-48,1703,18,13),(72,-46,1678,12,10),(78,-36,1648,.6,.4)],'shade')
strand([(-25,-64,1767,6,4),(-56,-75,1743,17,14),(-68,-66,1715,16,11),(-72,-58,1674,10,8),(-65,-51,1651,.6,.4)],'ink',-.08)
strand([(34,-67,1772,6,5),(62,-67,1743,16,14),(69,-63,1712,17,12),(68,-62,1684,9,7),(75,-56,1662,.6,.4)],'ink',.12)
# A low underlayer bridges the crown and brow. Sweep away from the notch
# to preserve the shape of the eyebrow during animated facial expressions.
strand([(-9,-69,1762,7,5),(-19,-91,1740,24,14),(-36,-88,1727,18,10),(-54,-79,1714,12,8),(-58,-64,1699,.6,.4)],'shade',-.19)
strand([(10,-70,1768,7,5),(23,-94,1744,24,15),(42,-86,1731,21,12),(53,-77,1714,12,9),(54,-66,1705,.6,.4)],'shade',.14)
strand([(-40,-69,1772,7,5),(-44,-90,1750,17,12),(-28,-99,1736,19,11),(-11,-99,1725,12,8),(-7,-87,1701,.45,.35)],'ink',-.12)
strand([(24,-75,1773,7,4),(15,-97,1752,21,12),(20,-100,1736,21,14),(36,-94,1723,14,10),(48,-73,1723,.5,.4)],'ink',.17)
strand([(15,-77,1773,7,4),(5,-106,1752,15,10),(-16,-108,1736,12,8),(-24,-104,1721,8,5),(-19,-89,1711,.4,.35)],'mist',-.05)
strand([(-35,-69,1780,6,5),(-53,-90,1744,14,9),(-62,-81,1727,11,7),(-55,-74,1707,4,4),(-58,-67,1698,.5,.4)],'filament')
strand([(49,-72,1773,6,5),(54,-85,1746,13,8),(65,-78,1722,12,7),(60,-70,1700,6,6),(64,-60,1689,.4,.35)],'ink')
# fmt: on

catalog = []
report = []
for low in [False, True]:
    mesh, rings, colors = native["shape"](0, low)
    # Ease the upper part of each lock behind the brow bindings, including
    # the low-poly brim. Preserve some radial thickness inside the seam.
    for point in mesh.vertices:
        p = point.co
        rho = (p.x * p.x + (p.y - 0.010) ** 2) ** 0.5
        if p.y < 0.010 and rho > 0.084:
            q = native["ease"]((p.z - 1.713) / 0.021)
            ratio = 1 - q * (1 - (0.084 + 0.234 * (rho - 0.084)) / rho)
            p.x *= ratio
            p.y = 0.010 + (p.y - 0.010) * ratio
    mesh.update()
    assert not mesh.validate(verbose=False, clean_customdata=False)
    assert len(mesh.polygons) < (1500 if low else 10000)
    # Nothing at eye height is allowed across the central line of sight.
    for p in mesh.vertices:
        x, y, z = p.co
        assert not (abs(x) < 0.051 and y < -0.049 and 1.664 < z < 1.696), tuple(p.co)
    catalog.append(native["pack"](mesh, rings, colors))
    report.append(
        dict(
            combat=low, vertices=len(mesh.vertices), triangles=len(mesh.polygons), locks=len(rings) - 1
        )
    )
    if str(int(low)) == os.getenv("REGALIA_PREVIEW"):
        part = bpy.data.objects.new(mesh.name, mesh)
        bpy.context.scene.collection.objects.link(part)
        part.matrix_world = cap.matrix_world
        part.parent = rig
        part.vertex_groups.new(name="head").add(list(range(len(mesh.vertices))), 1, "REPLACE")
        part.modifiers.new(name="Crown binding", type="ARMATURE").object = rig
        part.hide_viewport = part.hide_render = False
        part["regalia_fringe"] = True
code = (
    "// Rebuild on the Vigil Gaze master using art/armory/regalia_fringe.py.\nconst D3_REGALIA_FRINGE="
    + json.dumps(catalog, separators=(",", ":"))
    + ";\n"
)
(out / "regalia-fringe.js").write_text(code)
(out / "fringe-audit.json").write_text(json.dumps(report, indent=2) + "\n")
print("FRINGE", report, len(code), flush=True)
