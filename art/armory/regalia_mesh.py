"""Fitted wardrobe surfaces. Reuse native skin palettes without new armatures.
Dimensions in this file are mm, Z up. Binary positions are Y up, in metres.
"""

import base64, gzip, struct
import bpy
from math import pi, sin, cos, sqrt, exp
from mathutils import Vector as V

X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))


def clamp(t):
    return min(1, max(0, t))


def ease(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def g(x, c, w):
    return exp(-(((x - c) / w) ** 2))


def mix(a, b, t):
    return a * (1 - t) + b * t


def cat(pts, t):
    t = clamp(t) * (len(pts) - 1)
    i = min(len(pts) - 2, int(t))
    a, b, c, d = [pts[min(len(pts) - 1, max(0, k))] for k in [i - 1, i, i + 1, i + 2]]
    u = t - i
    return 0.5 * (
        2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u**3
    )


def unit(x):
    return V(x).normalized()


def blend(a, b, t):
    t = clamp(t)
    a = {a: 1} if isinstance(a, str) else a
    b = {b: 1} if isinstance(b, str) else b
    return {k: (1 - t) * a.get(k, 0) + t * b.get(k, 0) for k in sorted(a.keys() | b.keys())}


def torso(z):
    if z < 1170:
        return blend("pelvis", "spine", ease((z - 995) / 169))
    return blend("spine", "chest", ease((z - 1170) / 194))


def lattice(name, v, u):
    # The hand-tuned hem includes a center pleat control between its edge bones.
    j = clamp(v) * 4
    r = min(3, int(j))
    s = j - r
    k = clamp(u) * 2
    c = min(1, int(k))
    f = k - c

    def bone(row, col):
        if col == 1:
            return f"cloth.waist.{name}.{row:02}.01"
        return f"cloth.{name}.{row:02}.{col//2:02}"

    return {
        bone(r + i, c + h): (s if i else 1 - s) * (f if h else 1 - f) for i in [0, 1] for h in [0, 1]
    }


def cape(v, u):
    j = clamp(v) * 5
    r = min(4, int(j))
    s = j - r
    k = clamp(u) * 3
    c = min(2, int(k))
    f = k - c
    return {
        f"cloth.cape.{r+i:02}.{c+h:02}": (s if i else 1 - s) * (f if h else 1 - f)
        for i in [0, 1]
        for h in [0, 1]
    }


class Loom:
    def __init__(self, low, kind, palette, replace):
        self.low = low
        self.kind = kind
        self.palette = palette
        self.replace = replace
        self.panels = []
        self.bones = []
        self.section = "coat"
        self.hat = False

    def count(self, size):
        return size[int(self.low)] if isinstance(size, tuple) else size

    def grid(self, mat, cols, rows, fn, weight, shade=1, wrap=False, flip=False, stage=1, uv=(1, 1)):
        nx = self.count(cols)
        ny = self.count(rows)
        if not nx or not ny:
            return
        assert nx >= 2 and ny >= 2
        points = []
        weights = []
        colors = []
        faces = []
        tex = []
        for i in range(ny):
            v = i / (ny - 1)
            for j in range(nx):
                u = j / (nx if wrap else nx - 1)
                p = V(fn(u, v))
                w = weight(u, v, p) if callable(weight) else weight
                if isinstance(w, str):
                    w = {w: 1}
                w = {k: x for k, x in w.items() if x > 0.00001}
                if len(w) > 4:
                    w = dict(sorted(w.items(), key=lambda item: item[1], reverse=True)[:4])
                    total = sum(w.values())
                    w = {b: q / total for b, q in w.items()}
                assert 0 < len(w) <= 4 and abs(sum(w.values()) - 1) < 0.001
                c = shade(u, v, p) if callable(shade) else shade
                if isinstance(c, (float, int)):
                    c = [c] * 3
                colors.append(tuple(clamp(q) for q in c))
                points.append(p * 0.001)
                weights.append(w)
                tex.append((uv[0] * u, uv[1] * v))
                if i < ny - 1 and (j < nx - 1 or wrap):
                    a = i * nx + j
                    b = i * nx + (j + 1) % nx
                    for tri in ((a, b, b + nx), (a, b + nx, a + nx)):
                        faces.append(tuple(reversed(tri)) if flip else tri)
        self.panels.append(
            (
                self.section,
                mat,
                nx,
                ny,
                int(wrap) + 2 * int(flip) + 4 * int(self.hat),
                stage,
                points,
                weights,
                colors,
                faces,
                tex,
                uv,
            )
        )

    def cord(self, mat, n, path, r, weight, shade=1, k=(6, 4), stage=1):
        count = self.count(n)
        if not count:
            return
        pts = [path(i / (count - 1)) for i in range(count)]
        frames = []
        last = None
        for i, p in enumerate(pts):
            tangent = (pts[min(count - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
            if last is None:
                normal = tangent.orthogonal().normalized()
            else:
                normal = prev.rotation_difference(tangent) @ last
            last = normal
            prev = tangent
            frames.append((normal.cross(tangent), normal))

        def f(u, v):
            j = round(v * (count - 1))
            a, b = frames[j]
            radius = max(0.35, r(v) if callable(r) else r)
            return pts[j] + radius * (a * cos(2 * pi * u) + b * sin(2 * pi * u))

        self.grid(mat, k, n, f, weight, shade, True, stage=stage, uv=(0.12, 0.66))

    def bead(self, mat, p, r, weight, shade=1, segments=(9, 5), rings=(7, 4), stage=1):
        p = V(p)
        r = V(r if isinstance(r, (tuple, list)) else (r, r, r))

        def f(u, v):
            a = 2 * pi * u
            b = 3.10 * (v - 0.5)
            return p + V((r.x * cos(b) * sin(a), -r.y * cos(b) * cos(a), r.z * sin(b)))

        self.grid(mat, segments, rings, f, weight, shade, True, stage=stage)

    def pack(self, rig):
        b = bytearray(struct.pack("<H", len(self.panels)))
        stats = {}
        sections = {}
        records = bytearray()
        for section, mat, nx, ny, flags, stage, p, w, c, tris, uv, rep in self.panels:
            stats[stage] = stats.get(stage, 0) + len(tris)
            sections[section] = sections.get(section, 0) + len(tris)
            b.extend(
                struct.pack(
                    "<6B", list(self.palette).index(mat), nx, ny, flags, stage, int(round(rep[0] * 16))
                )
            )
            b.extend(struct.pack("<B", int(round(rep[1] * 16))))
            for co, weights, color in zip(p, w, c):
                ids = []
                weights8 = []
                # Cumulative rounding keeps four byte weights exactly normalized.
                total = 0
                prev = 0
                for name, q in sorted(weights.items(), key=lambda kv: -kv[1]):
                    assert name in rig.data.bones, name
                    if name not in self.bones:
                        self.bones.append(name)
                    total += q
                    n = round(255 * total)
                    ids.append(self.bones.index(name))
                    weights8.append(n - prev)
                    prev = n
                assert sum(weights8) == 255
                ids += [0] * (4 - len(ids))
                weights8 += [0] * (4 - len(weights8))
                records.extend(
                    struct.pack(
                        "<3h10B",
                        *[round(x * 24576) for x in (co.x, co.z - 1, -co.y)],
                        *[round(sqrt(x) * 255) for x in color],
                        *ids,
                        *weights8[:3],
                    )
                )
        # Group like bytes of each sixteen-byte record before compression.
        # This preserves every authored position, joint and pigment value.
        for j in range(16):
            b.extend(records[j::16])
        encoded = base64.b64encode(gzip.compress(b, compresslevel=9, mtime=0)).decode("ascii")
        return dict(bones=self.bones, data=encoded), dict(
            triangles=sum(stats.values()),
            vertices=sum(len(s[6]) for s in self.panels),
            panels=len(self.panels),
            bones=len(self.bones),
            tierTriangles=[sum(n for k, n in stats.items() if k <= tier) for tier in (1, 2, 3)],
            sections=sections,
        )

    def dress(self, rig, tier, helmet):
        # Author the full native skin for posed audits and original Blender review.
        scene = bpy.context.scene
        mats = {}
        for key, row in self.palette.items():
            q = bpy.data.materials[row[0]].copy()
            q.name = self.kind + " • " + key
            tree = q.node_tree
            bsdf = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
            # Pick up existing UV weave and embossing. The tint follows the
            # corresponding material normalization in the real-time renderer.
            color = bsdf.inputs["Base Color"]
            raw = color.links[0].from_socket if color.is_linked else None
            linear = [((int(row[tier][i : i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in (0, 2, 4)]
            avg = dict(
                Cloth=(61, 69, 82), Brass=(148, 112, 71), Leather=(71, 48, 41), Silver=(166, 171, 171)
            )[row[0]]
            col = tuple(x / ((a / 255 + 0.055) / 1.055) ** 2.4 for x, a in zip(linear, avg))
            node = tree.nodes.new("ShaderNodeVertexColor")
            node.layer_name = "Pigment"
            m = tree.nodes.new("ShaderNodeVectorMath")
            m.operation = "MULTIPLY"
            m.inputs[1].default_value = col
            tree.links.new(node.outputs["Color"], m.inputs[0])
            tint = m.outputs[0]
            if raw is not None:
                k = tree.nodes.new("ShaderNodeVectorMath")
                k.operation = "MULTIPLY"
                tree.links.new(raw, k.inputs[0])
                tree.links.new(tint, k.inputs[1])
                tint = k.outputs[0]
            tree.links.new(tint, color)
            mats[key] = q
        objects = []
        for name in sorted({a[0] for a in self.panels}):
            points = []
            faces = []
            weights = []
            colors = []
            ids = []
            tex = []
            for section, mat, nx, ny, flags, stage, p, w, c, tris, uv, rep in self.panels:
                if section != name or stage > tier or (flags & 4 and not helmet):
                    continue
                n = len(points)
                points += p
                weights += w
                colors += c
                tex += uv
                faces.extend(tuple(i + n for i in t) for t in tris)
                ids.extend([list(mats).index(mat)] * len(tris))
            if not points:
                continue
            m = bpy.data.meshes.new(self.kind + " • " + name)
            m.from_pydata(points, [], faces)
            m.update()
            for mat in mats.values():
                m.materials.append(mat)
            for f, j in zip(m.polygons, ids):
                f.material_index = j
                f.use_smooth = True
            attr = m.color_attributes.new(name="Pigment", type="FLOAT_COLOR", domain="POINT")
            for dest, c in zip(attr.data, colors):
                dest.color = (*c, 1)
            m.color_attributes.active_color = attr
            layer = m.uv_layers.new(name="UVMap")
            for loop in m.loops:
                layer.data[loop.index].uv = tex[loop.vertex_index]
            o = bpy.data.objects.new(m.name, m)
            scene.collection.objects.link(o)
            o.parent = rig
            groups = {b: o.vertex_groups.new(name=b) for b in sorted({b for w in weights for b in w})}
            for i, w in enumerate(weights):
                for b, q in w.items():
                    groups[b].add([i], q, "REPLACE")
            o.modifiers.new(name="Original skin", type="ARMATURE").object = rig
            objects.append(o)
        return objects
