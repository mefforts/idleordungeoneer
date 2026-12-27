"""Run in Blender 5 on art/armory/native/Oathbound-Armory.blend.

Writes an independent two-action .blend and a compact labor-catalog.js.
The imported hero, its rig, animations and existing equipment are never
saved back into the source file. A local add-on rig gets all new actions.
"""

import bpy, json, math, struct, base64, sys, hashlib
from mathutils import Matrix, Vector as V, Quaternion as Q
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from labor_tools import sculpt
from labor_motion import Swing, rotation

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
source = next(o for o in bpy.data.objects if o.type == "ARMATURE")
assert len(source.data.bones) == 213
sourceTracks = tuple((a.name, tuple(a.frame_range)) for a in bpy.data.actions)
assert len(sourceTracks) == 21
sourceFile = Path(bpy.data.filepath)
sourceHash = hashlib.sha256(sourceFile.read_bytes()).hexdigest()
for obj in bpy.data.objects:
    if obj.type == "MESH":
        obj.hide_viewport = True

rig = source.copy()
rig.data = source.data.copy()
rig.name = "Iron Vigil • workshop control rig"
rig.animation_data_clear()
rig.animation_data_create()
scene.collection.objects.link(rig)
rig.hide_set(False)
rig.hide_viewport = False
rig.hide_render = False
scene.frame_set(1)
bpy.context.view_layer.update()
s = Swing(rig)
rig.animation_data.action = None
for p in rig.pose.bones:
    p.matrix_basis.identity()
    p.rotation_mode = "QUATERNION"
bpy.context.view_layer.update()


def metal(name, m, r):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = r
    bs.inputs["Metallic"].default_value = m
    n = nt.nodes.new("ShaderNodeVertexColor")
    n.layer_name = "Pigment"
    nt.links.new(n.outputs["Color"], bs.inputs["Base Color"])
    return mat


materials = [
    metal("Iron Vigil • ash and oxblood", 0.05, 0.72),
    metal("Iron Vigil • water-tempered steel", 0.55, 0.36),
]


def model(tool):
    m = bpy.data.meshes.new(tool.kind + " • fitted steel")
    m.from_pydata([tuple(q) for q in tool.pos], [], sum(tool.faces, []))
    m.update()
    for mt in materials:
        m.materials.append(mt)
    for idx, p in enumerate(m.polygons):
        p.material_index = int(idx >= len(tool.faces[0]))
        p.use_smooth = True
    pigment = m.color_attributes.new(name="Pigment", type="FLOAT_COLOR", domain="POINT")
    for k, v in enumerate(tool.colors):
        pigment.data[k].color = v
    o = bpy.data.objects.new(
        "Iron Vigil • " + ("stonecutter" if tool.kind == "mine" else "cross-peen hammer"), m
    )
    scene.collection.objects.link(o)
    o.parent = rig
    o.parent_type = "BONE"
    o.parent_bone = "weapon.R"
    o.location = (0, -s.length["weapon.R"], 0)
    o["labor_kind"] = tool.kind
    o["socket"] = "weapon.R"
    o["contact"] = list(tool.tip)
    return o


def compact(values, scale=32767):
    result = [round(c * scale) for c in values]
    assert max(result) <= 32767 and min(result) >= -32768
    return struct.pack("<" + "h" * len(result), *result)


def b64(b):
    return base64.b64encode(b).decode("ascii")


def pack(tool, tracks):
    # Active metal and ash share one indexed mesh and two material groups.
    xyz = compact([q for v in tool.pos for q in v])
    rgb = bytes(round(min(1, max(0, q)) ** (1 / 2.2) * 255) for v in tool.colors for q in v[:3])
    ids = compact([i for part in tool.faces for face in part for i in face], 1)
    offsets = []
    data = bytearray()
    for name, channels in tracks.items():
        for prop, values in channels.items():
            n = len(values)
            offsets.append([name, prop, n])
            data.extend(compact([q for v in values for q in v], 32767 if prop == "q" else 20000))
    return dict(
        vertices=len(tool.pos),
        wood=len(tool.faces[0]) * 3,
        tip=tool.tip,
        points=b64(xyz),
        pigment=b64(rgb),
        triangles=b64(ids),
        bones=offsets,
        curves=b64(data),
    )


def build_action(kind, poses):
    action = bpy.data.actions.new(
        "Iron Vigil • " + ("quarry strike" if kind == "mine" else "forge stroke")
    )
    action.use_fake_user = True
    rig.animation_data.action = action
    tracks = {}
    # Record translation and quaternion tracks only where they differ from
    # the armature rest. Parent-space bone matrices match the exported GLB.
    for key in s.names:
        pose = rig.pose.bones[key]
        base = s.local[key]
        inv = base.inverted()
        if key == "root":
            continue
        p = [v[key].translation for v in poses]
        q = [v[key].to_quaternion() for v in poses]
        for i in range(1, len(q)):
            if q[i].dot(q[i - 1]) < 0:
                q[i].negate()
        mt = {}

        def schedule(values, attribute, rest):
            def distance(a, b):
                return (a - b).length if attribute == "location" else 1 - abs(a.dot(b))

            if max(distance(v, rest) for v in values) < 0.000001:
                return
            static = max(distance(v, values[0]) for v in values) < 0.000001
            stride = 8 if key.startswith("cloth.") else 1
            indices = [0] if static else list(range(0, 65, stride))
            isrot = attribute == "rotation_quaternion"
            mt["q" if isrot else "p"] = [
                (values[i].x, values[i].y, values[i].z, values[i].w) if isrot else tuple(values[i])
                for i in indices
            ]
            for i in indices:
                delta = base.to_quaternion().inverted() @ values[i] if isrot else inv @ values[i]
                setattr(pose, attribute, delta)
                pose.keyframe_insert(data_path=attribute, frame=1 + i, group=key)

        schedule(p, "location", base.translation)
        schedule(q, "rotation_quaternion", base.to_quaternion())
        if mt:
            tracks[key] = mt
    assert tuple(action.frame_range) == (1.0, 65.0)
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for k in curve.keyframe_points:
                        k.interpolation = "LINEAR"
    rig.animation_data.action = None
    for p in rig.pose.bones:
        p.matrix_basis.identity()
    return action, tracks


catalog = {}
actions = {}
tools = {}
report = {}
for kind in ("mine", "forge"):
    tool = sculpt(kind)
    tools[kind] = model(tool)
    poses = []
    gripErr = []
    feet = []
    low = []
    extrema = []
    impacts = []
    for i in range(65):
        local, world = s.pose(kind, i / 64)
        poses.append(local)
        socket = world["weapon.R"]
        point = socket @ V(tool.tip)
        impacts.append(point)
        pts = [socket @ v for v in tool.pos]
        low.append(min(p.z for p in pts))
        extrema.append([[min(v[k] for v in pts), max(v[k] for v in pts)] for k in range(3)])
        if kind == "mine":
            leading = socket.inverted() @ world["weapon.L"].translation
            gripErr.append(math.hypot(leading.x, leading.z))
            assert 0.084 <= leading.y <= 0.241
        feet.append([world["foot." + side].translation for side in "RL"])
    sole = max((v[q] - feet[0][q]).length for v in feet for q in range(2))
    assert sole < 1e-5 and max(gripErr, default=0) < 0.006
    assert min(range(65), key=lambda i: impacts[i].z) == 40
    assert (impacts[0] - impacts[-1]).length < 1e-5
    peak = max(u[2][1] for u in extrema)
    action, tracks = build_action(kind, poses)
    actions[kind] = action
    catalog[kind] = pack(tool, tracks)
    report[kind] = dict(
        vertices=len(tool.pos),
        triangles=sum(len(q) for q in tool.faces),
        draws=2,
        authoredFrames=65,
        poseChecks=65,
        impact=0.625,
        contactYUp=list(rotation("x", -90) @ impacts[40]),
        top=peak,
        lowestSteel=min(low),
        bootDrift=sole,
        secondHandAxis=max(gripErr, default=0),
        tracks=len(catalog[kind]["bones"]),
    )
    print("BAKED", kind, report[kind], flush=True)
assert max(max(values)[0] for values in s.error.values()) < 0.0001
assert all(
    (a.name, tuple(a.frame_range)) in sourceTracks
    for a in bpy.data.actions
    if a not in actions.values()
)
assert hashlib.sha256(sourceFile.read_bytes()).hexdigest() == sourceHash
target = out / "labor-catalog.js"
target.write_text(
    "// Iron Vigil. Native authoring source in art/armory/labor.\nconst D3_LABOR_CATALOG="
    + json.dumps(catalog, separators=(",", ":"))
    + ";\n"
)
assert target.stat().st_size < 225 * 1024
report.update(
    sourceSha256=sourceHash,
    sourceActions=len(sourceTracks),
    sourceFilesWritten=0,
    bones=len(s.names),
    catalogBytes=target.stat().st_size,
)
print("CATALOG", target.stat().st_size)
# Save only the additive control rig, geometry and two original actions.
addon = bpy.data.scenes.new("Iron Vigil • labor study")
for o in [rig, *tools.values()]:
    addon.collection.objects.link(o)
for kind, a in actions.items():
    t = rig.animation_data.nla_tracks.new()
    t.name = a.name
    t.strips.new(a.name, 1, a)
    t.mute = kind != "mine"
tools["forge"].hide_viewport = True
tools["forge"].hide_render = True
bpy.data.libraries.write(
    str(out / "Iron-Vigil.blend"), {addon, *actions.values()}, fake_user=True, compress=True
)
(out / "audit.json").write_text(json.dumps(report, indent=2) + "\n")
