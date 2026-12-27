"""Vigil skin finish for the standard Armory export.

This module is applied only to the tagged native adventurer. Re-export
normally with export_armory.py, with or without --combat. The first pass
closes the ear behind the sculpt instead of across it. The second pass
paints resting normals after the exporter's final triangle reductions.
No runtime modifier, texture, additional rig, pose or attachment is needed.
"""

from math import sqrt, exp
from mathutils import Vector as V
import bmesh


def gate(t):
    return 0 if t <= 0 else 1 if t >= 1 else t * t * (3 - 2 * t)


def g(t):
    return exp(-t * t)


def shade(a, b, t):
    return V(a).lerp(V(b), max(0, min(1, t)))


def prepare(parts):
    ears = [o for o in parts if o.name.startswith("Pinna")]
    skull = next(o for o in parts if "craniofacial" in o.name)
    assert len(ears) == 2
    # A broad polygon across the back of either ear occluded the bowl
    # when the GLB was viewed from three quarters with both sides lit.
    # Leave the front helix silhouette and the earring seat in place.
    for o in ears:
        m = o.data
        assert len(m.vertices) == 8 * 64
        sign = 1 if m.vertices[0].co.x > 0 else -1
        paint = m.color_attributes["Pigment"].data
        for v in m.vertices:
            ring = v.index // 64
            x, y, z = v.co * 1000
            v.co.x += sign * (0.0022, 0.0021, 0.0013, 0.0007, 0.0002, 0, 0, 0)[ring]
            base = V(paint[v.index].color[:3])
            # A small warm return from the lobe, a soft shadow above the
            # tragus and a pale edge catching the upper light.
            recess = (1, 0.86, 0.24, 0.03, 0.44, 0.18, 0.03, 0.31)[ring]
            base = shade(base, (0.237, 0.078, 0.061), recess * (0.63 + 0.22 * g((z - 1663) / 10)))
            base = shade(
                base, (0.621, 0.283, 0.193), (0.08 + 0.19 * g((z - 1638) / 14)) * (1 - recess)
            )
            if ring == 6:
                base = shade(base, (0.727, 0.426, 0.291), 0.25 * g((z - 1664) / 21))
            paint[v.index].color = (*base, 1)
        bm = bmesh.new()
        bm.from_mesh(m)
        bm.verts.ensure_lookup_table()
        # The innermost ring ended in a slit of near-duplicate points.
        # Close it before LOD reduction so no pale scalp shows through.
        bmesh.ops.pointmerge(
            bm, verts=list(bm.verts)[:64], merge_co=V((sign * 0.0818, 0.002, 1.655))
        )
        closure = next(f for f in bm.faces if len(f.verts) == 64)
        result = bmesh.ops.poke(bm, faces=[closure], offset=0)
        assert len(result["verts"]) == 1
        pole = result["verts"][0]
        pole.co = V((0.068 * sign, 0.0078, 1.654))
        deform = bm.verts.layers.deform.active
        assert deform is not None
        pole[deform].clear()
        pole[deform][o.vertex_groups["head"].index] = 1
        for f in result["faces"]:
            f.smooth = True
        bm.normal_update()
        bm.to_mesh(m)
        bm.free()
        m.update()
        assert len(m.vertices) == 450
        assert all(
            1 <= len(v.groups) <= 4 and abs(sum(q.weight for q in v.groups) - 1) < 0.001
            for v in m.vertices
        )
    # Seat the concha a few millimetres into the side of the head.
    for v in skull.data.vertices:
        x, y, z = v.co * 1000
        root = gate((abs(x) - 69) / 8) * g((y - 1.5) / 10) * g((z - 1655) / 17)
        if root > 0:
            v.co.x -= (1 if x > 0 else -1) * 0.00335 * root
    skull.data.update()


def tune_material(m):
    physical = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not physical:
        return
    label = m.name.lower()
    if "hand-placed complexion" in label:
        rough = 0.84
    elif "corneal surface" in label:
        rough = 0.48
    elif "mouth seam" in label:
        rough = 0.92
    elif "iris" in label:
        rough = 0.56
    else:
        return
    physical.inputs["Roughness"].default_value = rough
    if "mouth seam" in label or "complexion" in label:
        channel = physical.inputs.get("Specular IOR Level") or physical.inputs.get("Specular")
        if channel:
            channel.default_value *= 0.72 if "complexion" in label else 0.46


def finish(o, combat):
    m = o.data
    for mat in {mat for mat in m.materials if mat}:
        tune_material(mat)
    complexion = {i for i, q in enumerate(m.materials) if q and "hand-placed complexion" in q.name}
    sclera = {i for i, q in enumerate(m.materials) if q and "corneal surface" in q.name}
    assert len(complexion) == len(sclera) == 1
    paint = m.color_attributes["Pigment"]
    assert paint.domain == "POINT"
    skin = set()
    corners = set()
    for f in m.polygons:
        if f.material_index in complexion:
            skin.update(f.vertices)
        elif f.material_index in sclera:
            corners.update(f.vertices)
    assert skin and corners and not (skin & corners)
    # A warm outer canthus anchors the white of each eye into its socket.
    for i in corners:
        x, y, z = m.vertices[i].co * 1000
        taper = gate((abs(x) - 46) / 15)
        c = shade(paint.data[i].color[:3], (0.454, 0.223, 0.175), taper * 0.41)
        paint.data[i].color = (*c, 1)
    # Work in millimetres in the GLB's upright Y coordinate frame.
    # Blender keeps zero vectors as its original auto-smoothed normals.
    m.update()
    result = [(0.0, 0.0, 0.0)] * len(m.vertices)
    edited = 0
    for i in skin:
        v = m.vertices[i]
        x, back, y = v.co * 1000
        z = -back
        u = abs(x)
        if y < 1567 or y > 1730 or z < 6 or u > 84:
            continue
        front = gate((z - 6) / 37)
        sign = -1 if x < 0 else 1
        nx, back_normal, ny = v.normal
        nz = -back_normal
        r, a, b = paint.data[i].color[:3]
        if nz < -0.03:
            continue
        field = (
            gate((u - 9) / 16)
            * gate((84 - u) / 12)
            * gate((z - 8) / 25)
            * gate((1730 - y) / 28)
            * gate((y - 1619) / 27)
        )
        if field > 0:
            # The sharp crease beneath the cornea should turn
            # gently throughout the cheek even when the eye is squinting.
            turn = gate((u - 34) / 38)
            eye = g((u - 34) / 19)
            fold = g((y - 1673) / 7)
            ax = min(0.952, 0.0113 * u + 0.122 * turn - 0.129 * eye * g((y - 1678) / 15))
            ay = (
                0.053 * g((y - 1654) / 11)
                - 0.119 * eye * fold
                + 0.082 * g((y - 1707) / 11)
                - 0.10 * g((y - 1624) / 23)
            )
            k = min(1, field * (0.62 + 0.21 * g((y - 1677) / 18) + 0.17 * turn))
            az = sqrt(max(0.01, 1 - ax * ax - ay * ay))
            nx += k * (sign * ax - nx)
            ny += k * (ay - ny)
            nz += k * (az - nz)
            warm = field * g((y - 1671) / 8.8) * g((u - 42) / 22) * 0.54
            r, a, b = shade((r, a, b), (0.568, 0.32, 0.246), warm)
            veil = field * g((u - 65) / 13) * g((y - 1677) / 26) * 0.22
            r, a, b = shade((r, a, b), (0.43, 0.237, 0.201), veil)
        mouth = front * gate((27 - u) / 6) * gate((y - 1598) / 8) * gate((1627 - y) / 9)
        if mouth > 0:
            # Matte the lower roll, leaving the sculpted bow and seam intact.
            h = y - 1612 - 0.058 * x - 0.0047 * x * x
            k = 0.79 * mouth
            bx = x * 0.015
            by = (
                -0.08
                + 0.19 * g((h + 2.45) / 1.14)
                - 0.15 * g((h - 2.6) / 1.84)
                - 0.19 * g((h + 5) / 2.5)
            )
            nx += k * (bx - nx)
            ny += k * (by - ny)
            nz += k * (sqrt(1 - bx * bx - by * by) - nz)
            matte = 0.54 * mouth * g(h / 4.2)
            r, a, b = shade((r, a, b), (0.478, 0.189, 0.147), matte)
        cheek = (
            gate((y - 1567) / 9)
            * gate((1648 - y) / 26)
            * gate((80 - u) / 18)
            * gate((z - 8) / 29)
            * max(gate((u - 15) / 22), gate((1602 - y) / 14))
        )
        if cheek > 0:
            ax = 0.85 * x / 68
            ay = -0.575 * gate((1614 - y) / 38) + 0.015
            k = 0.43 * cheek
            nx += k * (ax - nx)
            ny += k * (ay - ny)
            nz += k * (sqrt(max(0.04, 1 - ax * ax - ay * ay)) - nz)
        if field + mouth + cheek <= 0:
            continue
        normal = V((nx, -nz, ny))
        assert 0.4 < normal.length < 1.05
        result[i] = normal.normalized()
        paint.data[i].color = (r, a, b, 1)
        edited += 1
    assert edited > (80 if combat else 2300)
    m.normals_split_custom_set_from_vertices(result)
    m.update()
    print("VIGIL FINISH", edited, "painted points", len(corners), "corneal vertices", flush=True)
