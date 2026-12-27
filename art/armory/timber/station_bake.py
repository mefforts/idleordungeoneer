"""Shared Iron Vigil motion and tool baker for sidecar native galleries.

Supply the tool geometry, motion author and measured contact contract for a
station pair. Curves and mesh fields match the existing d3LaborClip and
d3LaborMesh decoders. Original rigs and actions are only read.
"""

import bpy, json, struct, base64, sys, hashlib
from pathlib import Path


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


def model(tool, scene, rig, s, materials, title):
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
    o = bpy.data.objects.new("Iron Vigil • " + title, m)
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
    # In runtime this becomes a single mesh with two material groups.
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


def build_action(title, poses, s, rig):
    action = bpy.data.actions.new("Iron Vigil • " + title)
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
            stride = (len(poses) - 1) // 8 if key.startswith("cloth.") else 1
            indices = [0] if static else list(range(0, len(poses), stride))
            isrot = attribute == "rotation_quaternion"
            mt["q" if isrot else "p"] = [
                (values[i].x, values[i].y, values[i].z, values[i].w) if isrot else tuple(values[i])
                for i in indices
            ]
            for i in indices:
                delta = base.to_quaternion().inverted() @ values[i] if isrot else inv @ values[i]
                setattr(pose, attribute, delta)
                pose.keyframe_insert(
                    data_path=attribute, frame=1 + i * 64 / (len(poses) - 1), group=key
                )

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


def bake(slug, solve, sculpt, kinds, names, validate):
    out = Path(sys.argv[sys.argv.index("--") + 1])
    out.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    source = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    assert len(source.data.bones) == 213
    sourceTracks = tuple((a.name, tuple(a.frame_range)) for a in bpy.data.actions)
    assert len(sourceTracks) in (2, 21)
    sourceFile = Path(bpy.data.filepath)
    sourceHash = hashlib.sha256(sourceFile.read_bytes()).hexdigest()
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            obj.hide_viewport = True

    rig = source.copy()
    rig.data = source.data.copy()
    rig.name = "Iron Vigil • " + slug + " control rig"
    rig.animation_data_clear()
    rig.animation_data_create()
    scene.collection.objects.link(rig)
    rig.hide_set(False)
    rig.hide_viewport = False
    rig.hide_render = False
    scene.frame_set(1)
    bpy.context.view_layer.update()
    s = solve(rig)
    rig.animation_data.action = None
    for p in rig.pose.bones:
        p.matrix_basis.identity()
        p.rotation_mode = "QUATERNION"
    bpy.context.view_layer.update()

    materials = [
        metal("Iron Vigil • ash and oxblood", 0.05, 0.72),
        metal("Iron Vigil • water-tempered steel", 0.55, 0.36),
    ]

    catalog = {}
    report = {}
    tools = {}
    actions = {}
    for kind, title in kinds.items():
        tool = sculpt(kind)
        tools[kind] = model(tool, scene, rig, s, materials, names[kind])
        poses, summary = validate(kind, s, tool)
        action, tracks = build_action(title, poses, s, rig)
        actions[kind] = action
        catalog[kind] = pack(tool, tracks)
        catalog[kind]["contact"] = summary["contact"]
        report[kind] = dict(
            vertices=len(tool.pos),
            triangles=sum(map(len, tool.faces)),
            draws=2,
            authoredFrames=len(poses),
            tracks=len(catalog[kind]["bones"]),
            **summary
        )
        print(slug.upper(), kind, report[kind], flush=True)
    assert max(max(values)[0] for values in s.error.values()) < 0.0001
    assert all(
        (a.name, tuple(a.frame_range)) in sourceTracks
        for a in bpy.data.actions
        if a not in actions.values()
    )
    assert hashlib.sha256(sourceFile.read_bytes()).hexdigest() == sourceHash
    target = out / (slug + "-catalog.js")
    target.write_text(
        "// Iron Vigil. Native authoring source in art/armory/"
        + slug
        + ".\nconst D3_"
        + slug.upper()
        + "_CATALOG="
        + json.dumps(catalog, separators=(",", ":"))
        + ";\n"
    )
    assert target.stat().st_size < 195 * 1024
    report.update(
        sourceSha256=sourceHash,
        sourceActions=len(sourceTracks),
        sourceFilesWritten=0,
        bones=len(s.names),
        catalogBytes=target.stat().st_size,
    )
    print("CATALOG", target.stat().st_size)
    # Save only the additive control rig, geometry and two original actions.
    addon = bpy.data.scenes.new("Iron Vigil • " + slug + " stations")
    addon.frame_start = 1
    addon.frame_end = 65
    addon.render.fps = 30
    for o in [rig, *tools.values()]:
        addon.collection.objects.link(o)
    for kind, a in actions.items():
        t = rig.animation_data.nla_tracks.new()
        t.name = a.name
        t.strips.new(a.name, 1, a)
        t.mute = kind != next(iter(kinds))
        tools[kind].hide_viewport = t.mute
        tools[kind].hide_render = t.mute
    bpy.data.libraries.write(
        str(out / (slug.title() + "-Stations.blend")),
        {addon, *actions.values()},
        fake_user=True,
        compress=True,
    )
    (out / "audit.json").write_text(json.dumps(report, indent=2) + "\n")
