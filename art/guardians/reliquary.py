"""Blackglass ossuary sentries. Native forms, skinned to separate rigs.
The ribcage and greathelm share a visual grammar of scalloped bone, facets
and rolled metal. All surface color is painted in linear vertex Pigment.
"""

from pathlib import Path
import bpy, sys, os, math, json
from math import sin, cos, pi, sqrt, exp, radians
from mathutils import Vector as V, Matrix, Euler

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "overgrowth"))
import sculpt_kit as sk
from sculpt_kit import cat, sample, grade, clamp, mix, gauss, smooth

TAU = 2 * pi
LEFT, RIGHT = -1, 1
SIDES = (-1, 1)
WARM = "#ead6ab"
MARROW = "#937053"
INK = "#161325"
CREAM = "#fff5d9"
BRASS = "#bc8349"
PEARL = "#f5c87d"
GUNMETAL = "#38324d"
LACQUER = "#64517b"
MOURNING = "#33233f"
MIDNIGHT = "#1b1730"
AUBERGINE = "#72375d"
FLAME = "#8ff9ff"
RUNE = "#498fbc"
WHITE = "#f0feff"
FROST = "#7ea9cf"
DENIM = "#49648a"


def materials():
    global bone, steel, cloth, wisp

    def reuse(name, *args):
        return bpy.data.materials.get(name) or sk.material(name, *args)

    bone = reuse("Blackglass • smoke-glazed relic ivory", 0.64, 0.025)
    steel = reuse("Blackglass • plum blackened steel and gilt", 0.43, 0.36)
    cloth = reuse("Blackglass • mourning velvet", 0.91)
    wisp = reuse("Blackglass • frozen lantern flame", 0.28, 0.02, 0.72)


def tag(o, shared):
    if shared:
        o["guardian_detail"] = True
    # Match the linear blend used by the game when checking the master.
    o.modifiers[0].use_deform_preserve_volume = False
    return o


def flank(side):
    return "L" if side > 0 else "R"


def ref(b, side):
    return b + flank(side)


def axis(x, y, z):
    return ((x, y, z), (x, y, z + 0.1))


def hinge(rig, label, angles=(0, 0, 0), offset=(0, 0, 0), stretch=(1, 1, 1)):
    # All controls are authored in anatomical world axes, with their local
    # pivots fixed in the rest rig. Their children resolve the gesture.
    b = rig.pose.bones[rig["creature"] + "_" + label]
    R = b.bone.matrix_local.to_3x3()
    rotation = R.inverted() @ Euler(tuple(radians(i) for i in angles), "XYZ").to_matrix() @ R
    b.rotation_euler = rotation.to_euler("XYZ")
    b.location = R.inverted() @ V(offset)
    b.scale = (stretch[0], stretch[2], stretch[1])


def paint_shaft(color, low=None, high=None, shift=0):
    low = low or grade(color, 0.42)
    high = high or grade(color, 1.18)

    def pigment(p, a, t, g):
        width = 0.5 + 0.5 * sin(a + 0.23 * sin(3 * t + shift))
        light = clamp(0.05 + 0.66 * width + 0.13 * t + 0.11 * sin(6 * t + shift) - 0.11 * g)
        worn = clamp(
            0.23 * (1 - sin(pi * t))
            + 0.7 * (0.5 + 0.5 * cos(a - 1.11 - 0.08 * sin(4 * t + shift))) ** 17
        )
        stain = mix(low, color, light)
        return mix(stain, high, worn * 0.78)

    return pigment


def line(
    name,
    points,
    w,
    color,
    bind,
    *,
    m=None,
    d=None,
    n=7,
    k=None,
    normal=(0, -1, 0.085),
    paint=None,
    rough=0.035,
    keep=False
):
    if isinstance(w, (float, int)):
        w = [w for _ in points]
    if d is None:
        d = w
    elif isinstance(d, (int, float)):
        d = [u * d for u in w]
    k = k or max(3, 2 * len(points) - 2)
    return tag(
        sk.path(
            name,
            points,
            w,
            d,
            m or steel,
            color,
            bind,
            steps=k,
            n=n,
            normal=normal,
            relief=rough,
            paint=paint or paint_shaft(color),
        ),
        keep,
    )


def bead(name, at, r, color, bind, *, m=None, n=10, k=6, rot=(0, 0, 0), keep=False, paint=None):
    if isinstance(r, (int, float)):
        r = (r, r, r)
    R = Euler(tuple(radians(a) for a in rot), "XYZ").to_matrix()

    def shade(p, a, t, g):
        return grade(color, 0.63 + 0.5 * (1 - t) + 0.08 * cos(a + 0.55))

    return tag(
        sk.ellipsoid(name, at, r, m or bone, color, bind, n=n, m=k, rot=R, paint=paint or shade),
        keep,
    )


def shell(
    name, rows, color, bind, *, m=None, n=22, k=16, sculpt=None, paint=None, rough=0.015, keep=False
):
    return tag(
        sk.loft(
            name,
            rows,
            m or steel,
            color,
            bind,
            n=n,
            m=k,
            relief=rough,
            sculpt=sculpt,
            paint=paint or paint_shaft(color),
        ),
        keep,
    )


def net(
    name, N, M, shape, pigment, bind, *, m=None, cycle=True, ends=True, smooth=True, keep=False
):
    # A closed tube around a hand-drawn path, or an open web between contours.
    verts = []
    colors = []
    bonds = []
    faces = []
    uv = []
    for j in range(M + 1):
        t = j / M
        for i in range(N):
            u = i / (N if cycle else N - 1)
            p = shape(u, t)
            verts.append(p)
            colors.append(sk.col(pigment(u, t, p)))
            bonds.append({bind: 1} if isinstance(bind, str) else bind(u, t, p))
            uv.append((u, t))
            if j < M and (cycle or i + 1 < N):
                a = j * N + i
                b = j * N + (i + 1) % N
                faces.append((a, b, b + N, a + N))
    if cycle and ends:
        faces += [tuple(reversed(range(N))), tuple(M * N + i for i in range(N))]
    return tag(
        sk.mesh(
            name,
            verts,
            faces,
            m or steel,
            bonds,
            colors,
            uv,
            closed=cycle and ends,
            smooth_face=smooth,
        ),
        keep,
    )


def seal(
    name,
    outline,
    center,
    color,
    bind,
    *,
    m=None,
    depth=0.028,
    band=0.83,
    edge=None,
    keep=False,
    smooth=False
):
    # outline and boss are in xyz. Fold the visible face into cut facets,
    # with a deep returned lip behind. Avoid flat cutout decals.
    ring = [V(v) for v in outline]
    c = V(center)
    n = len(ring)
    v = [c]
    h = [sk.col(color)]
    f = []
    for scale, dy in ((band, 0), (1, 0), (1, depth)):
        for i, o in enumerate(ring):
            p = c.lerp(o, scale) + V((0, dy, 0))
            v.append(p)
            tone = grade(edge or color, 0.75 + 0.22 * sin(i * 2.3) + 0.12 * (o.z > c.z))
            if scale == band:
                tone = mix(color, tone, 0.36)
            if dy > 0:
                tone = grade(tone, 0.38)
            h.append(tone)
    for i in range(n):
        a = i + 1
        b = (i + 1) % n + 1
        f.extend([(0, a, b), (a, a + n, b + n, b), (a + n, a + n + n, b + n + n, b + n)])
    f.append(tuple(reversed(range(1 + n + n, 1 + 3 * n))))
    return tag(sk.mesh(name, v, f, m or steel, bind, h, closed=True, smooth_face=smooth), keep)


def diamond(name, at, w, h, d, color, bind, *, m=None, keep=False, lean=0):
    x, y, z = at
    return seal(
        name,
        [
            (x + lean, y, z + h),
            (x - w, y, z + h * 0.13),
            (x - lean, y, z - h),
            (x + w, y, z + h * 0.13),
        ],
        (x, y - d, z + 0.1 * h),
        color,
        bind,
        m=m,
        depth=d * 0.56,
        edge=grade(color, 0.6),
        keep=keep,
    )


def circuit(name, path, r, color, bind, *, m=None, n=18, k=5):
    # Rounded closed collar and joint rings, with a stable transported frame.
    def section(u, t):
        center = V(path(t))
        tangent = (V(path((t + 0.0001) % 1)) - V(path((t - 0.0001) % 1))).normalized()
        ref = V((0, 0, 1)) if abs(tangent.z) < 0.9 else V((0, 1, 0))
        side = tangent.cross(ref).normalized()
        return center + r * (side * cos(TAU * u) + tangent.cross(side) * sin(TAU * u))

    return net(
        name,
        k,
        n,
        section,
        lambda u, t, p: grade(color, 0.79 + 0.22 * cos(TAU * u + 0.4)),
        bind,
        m=m,
        ends=False,
    )


def counts(listed):
    result = {}
    for obj in listed:
        obj.data.calc_loop_triangles()
        mat = obj.data.materials[0].name
        result[mat] = result.get(mat, 0) + len(obj.data.loop_triangles)
    result["shared"] = sum(len(o.data.loop_triangles) for o in listed if o.get("guardian_detail"))
    result["total"] = sum(len(o.data.loop_triangles) for o in listed)
    return result


materials()
