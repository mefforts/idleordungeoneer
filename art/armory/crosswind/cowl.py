"""Wayfarer • Crosswind. Recut the silk cowl and two articulated sword lames.

Run after the Lantern Vow fitting and the boot and gaiter refinement, on
the native pre-export rig. Coordinates in the tailoring tables are millimetres.
"""

from pathlib import Path
from math import pi, sin, cos, exp
from mathutils import Vector as V, Quaternion as Q
from mathutils.bvhtree import BVHTree
import bpy, sys, json, struct, hashlib
import numpy as np

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
assert rig.get("lantern_vow_v1") and not rig.get("crosswind_cowl")
kit = [o for o in bpy.data.objects if o.type == "MESH" and o.get("asset_set") == "wayfarer"]
rest = {b.name: b.matrix_local.copy() for b in rig.data.bones}


def piece(text):
    return next(o for o in kit if text in o.name)


mantle = piece("stormfold mantle")
acorn = piece("oak clasp and split knot")


def clamp(t):
    return min(1, max(0, t))


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def g(x, c, w):
    return exp(-(((x - c) / w) ** 2))


def cat(pts, t):
    t = clamp(t) * (len(pts) - 1)
    i = min(len(pts) - 2, int(t))
    q = t - i
    a, b, c, d = [pts[max(0, min(len(pts) - 1, u))] for u in (i - 1, i, i + 1, i + 2)]
    return 0.5 * (
        2 * b + (c - a) * q + (2 * a - 5 * b + 4 * c - d) * q * q + (3 * b - a - 3 * c + d) * q**3
    )


def atlas(meshes):
    coords = []
    faces = []
    for o in meshes:
        start = len(coords)
        coords.extend(v.co.copy() for v in o.data.vertices)
        faces.extend([[start + i for i in p.vertices] for p in o.data.polygons])
    return BVHTree.FromPolygons(coords, faces)


def fit(tree, x, z, gap=0.002):
    hit = tree.ray_cast(V((x, -0.4, z)), V((0, 1, 0)), 0.4)[0]
    assert hit is not None, ("unseated", x, z, gap)
    return V((x, hit.y - gap, z))


def dye(o, material):
    idx = o.data.materials.find(material)
    if idx < 0:
        o.data.materials.append(bpy.data.materials[material])
        idx = len(o.data.materials) - 1
    return idx


def bind(o, rows):
    o.vertex_groups.clear()
    groups = {b: o.vertex_groups.new(name=b) for b in sorted({b for row in rows for b in row})}
    assert set(groups) <= rest.keys() and len(rows) == len(o.data.vertices)
    for i, row in enumerate(rows):
        assert len(row) <= 4 and abs(sum(row.values()) - 1) < 1e-5
        for b, w in row.items():
            groups[b].add([i], w, "REPLACE")
    o.data.update()


def update(o, fun, skin=None):
    for v in o.data.vertices:
        v.co = fun(v.co.copy(), v.index)
    if skin:
        bind(o, [skin(v.co) for v in o.data.vertices])
    o.data.update()



orig = [o for o in bpy.data.objects if o.type == "MESH"]
slot_pairs = {(o.get("asset_set"), o.get("equip_slot")) for o in orig}


def signature(o, full=True):
    h = hashlib.sha256()
    m = o.data

    def digest(fmt, *q):
        h.update(struct.pack("<" + fmt, *q))

    for v in m.vertices:
        if full:
            digest("3f", *v.co)
        digest("I", len(v.groups))
        for group in v.groups:
            digest("If", group.group, group.weight)
    for f in m.polygons:
        digest("II", len(f.vertices), f.material_index)
        digest("I" * len(f.vertices), *f.vertices)
    for uv in m.uv_layers:
        for p in uv.data:
            digest("2f", *p.uv)
    for g in o.vertex_groups:
        h.update(g.name.encode())
    for s in m.materials:
        h.update((s.name if s else "").encode())
    if full:
        for a in m.color_attributes:
            for p in a.data:
                digest("4f", *p.color)
    return h.digest()


rigRest = {b.name: tuple(v for x in b.matrix_local for v in x) for b in rig.data.bones}
assert len(rigRest) == 213
poses = sorted(a.name for a in bpy.data.actions)
assert len(poses) == 21


def curves():
    h = hashlib.sha256()
    for name in poses:
        a = bpy.data.actions[name]
        h.update(name.encode())
        for l in a.layers:
            for s in l.strips:
                for bag in s.channelbags:
                    for c in bag.fcurves:
                        h.update(c.data_path.encode())
                        h.update(struct.pack("<II", c.array_index, len(c.keyframe_points)))
                        for p in c.keyframe_points:
                            h.update(struct.pack("<6f", *p.co, *p.handle_left, *p.handle_right))
    return h.hexdigest()


actionHash = curves()
before_all = {o.name: signature(o) for o in orig}
vertex_counts = {o.name: len(o.data.vertices) for o in orig}
topology = {o.name: [tuple(f.vertices) for f in o.data.polygons] for o in kit}


# Use the original maps and channels. Vertex paint only affects named
# player apparel, retaining its normal, roughness and metal maps and dyes.
shades={}
def paint(o, base, label, strokes, flat=False):
    if label not in shades:
        m=bpy.data.materials[base].copy()
        m.name=label
        tree=m.node_tree
        root=next(n for n in tree.nodes if n.type=="BSDF_PRINCIPLED")
        c=root.inputs["Base Color"]
        image=c.links[0].from_socket
        v=tree.nodes.new("ShaderNodeVertexColor")
        v.layer_name="Pigment"
        v.location=(root.location.x-560, root.location.y+410)
        if flat:
            tree.links.new(v.outputs["Color"], c)
        else:
            mix=tree.nodes.new("ShaderNodeMix")
            mix.data_type="RGBA"
            mix.location=(root.location.x-285, root.location.y+270)
            mix.blend_type="MULTIPLY"
            mix.inputs[0].default_value=1
            tree.links.new(image,next(s for s in mix.inputs if s.identifier=="A_Color"))
            tree.links.new(v.outputs["Color"],next(s for s in mix.inputs if s.identifier=="B_Color"))
            tree.links.new(next(s for s in mix.outputs if s.type=="RGBA"),c)
        shades[label]=m
    for i,m in enumerate(o.data.materials):
        if m.name==base:o.data.materials[i]=shades[label]
    a=o.data.color_attributes.get("Pigment")
    if a is None:a=o.data.color_attributes.new(name="Pigment",type="FLOAT_COLOR",domain="POINT")
    for i,row in enumerate(a.data):
        color=strokes(o.data.vertices[i].co,i)
        row.color=(*color,1)
    o.data.color_attributes.active_color=a
    o.data.update()

def wine(o,strokes):
    paint(o,"Wine","Wayfarer • rose madder wine",strokes)

def sample(keys, pos):
    # Tangents through a station account for unequal spacing.
    i=next(j for j,b in enumerate(keys[1:]) if pos <= b[0])
    h,b,c,d=keys[max(0,i-1)],keys[i],keys[i+1],keys[min(len(keys)-1,i+2)]
    step=c[0]-b[0]; t=(pos-b[0])/step
    def axis(k):
        m=(c[k]-h[k])*step/(c[0]-h[0])
        n=(d[k]-b[k])*step/(d[0]-b[0])
        return b[k]+(c[k]-b[k])*t*t*(3-2*t)+t*(t-1)*((t-1)*m+t*n)
    return [axis(k) for k in range(1,len(b))]


def contact(tree, points):
    gap = min(tree.find_nearest(v)[3] for v in points)
    center = sum(points, V()) / len(points)
    return dict(center=[round(x, 7) for x in center], gap_mm=round(gap * 1000, 4))


def rigid(o):
    groups = {o.vertex_groups[w.group].name for v in o.data.vertices for w in v.groups}
    return groups == {"chest"} and all(
        len(v.groups) == 1 and abs(v.groups[0].weight - 1) < 1e-6 for v in o.data.vertices
    )


def seat():
    yoke = bpy.data.objects["wayfarer cloak fitted shoulder yoke"]
    assert rigid(yoke)
    tree = BVHTree.FromPolygons(
        [v.co for v in yoke.data.vertices], [tuple(f.vertices) for f in yoke.data.polygons]
    )
    report = {}
    for sign in [-1, 1]:
        rivet = bpy.data.objects[f"wayfarer cape attachment rivet {sign}"]
        blank = bpy.data.objects[f"oathbound cape attachment rivet {sign}"]
        assert rigid(rivet) and rivet.matrix_world == yoke.matrix_world
        assert len(rivet.data.vertices) == len(blank.data.vertices) == 198
        before = contact(tree, [v.co for v in rivet.data.vertices])
        # Recover the original unwarped stud. The recut yoke has a steeper
        # shoulder. Aim each stud along its own surface normal.
        profile = [v.co.copy() for v in blank.data.vertices]
        center = sum(profile, V()) / len(profile)
        point, n, idx, dist = tree.ray_cast((sign * 0.087, 0.4, 1.457), (0, -1, 0))
        assert point and abs(n.y) > 0.35
        if n.y < 0:
            n.negate()
        q = V((0, 1, 0)).rotation_difference(n)
        for v, p in zip(rivet.data.vertices, profile):
            v.co = point + 0.0012 * n + 1.12 * (q @ (p - center))
        rivet.data.update()
        pts = [v.co.copy() for v in rivet.data.vertices]
        depth = [(p - tree.find_nearest(p)[0]).dot(n) for p in pts]
        after = contact(tree, pts)
        after["below_mm"] = round(min(depth) * 1000, 4)
        after["above_mm"] = round(max(depth) * 1000, 4)
        assert after["gap_mm"] < 0.25 and min(depth) < -0.0018 and max(depth) > 0.0036
        report[rivet.name] = dict(before=before, after=after)
    return report



rivets=seat()


# A single wide scarf pulled from the knot above the left scapula,
# over the sword shoulder and across the breast. Each station has
# two three-dimensional edges, the diagonal tuck and its tension.
silk=[
 (0, 0,91,1472, 0,77,1580, .52,.62),
 (5,-46,86,1479,-37,76,1590,.47,.57),
 (10,-93,70,1484,-72,60,1598,.61,.57),
 (15,-129,47,1488,-106,41,1612,.65,.72),
 (19,-147,26,1495,-121,23,1619,.59,.96),
 (22,-158,-7,1494,-128,-8,1613,.49,.97),
 (25,-163,-43,1481,-125,-33,1603,.46,.82),
 (28,-158,-76,1469,-118,-58,1607,.53,.68),
 (31,-142,-100,1455,-103,-77,1604,.64,.53),
 (34,-113,-124,1433,-86,-97,1597,.72,.55),
 (37,-88,-141,1410,-63,-112,1589,.67,.61),
 (40,-52,-157,1392,-37,-122,1577,.56,.76),
 (43,-12,-169,1379,-9,-128,1564,.45,.93),
 (46,29,-177,1371,20,-128,1551,.36,1),
 (49,73,-173,1367,45,-120,1544,.30,1),
 (52,112,-161,1372,73,-105,1537,.26,.96),
 (55,137,-145,1376,94,-92,1538,.29,.90),
 (57,152,-128,1388,107,-79,1546,.34,.84),
 (60,161,-93,1417,116,-56,1557,.38,.71),
 (63,158,-53,1449,123,-32,1574,.50,.92),
 (66,149,-11,1460,126,-7,1585,.71,.88),
 (69,143,17,1465,117,21,1595,.56,.79),
 (73,124,44,1471,102,52,1597,.31,.86),
 (77,99,63,1476,86,69,1581,.29,.85),
 (82,61,80,1472,48,73,1570,.52,.84),
 (85,28,90,1469,23,78,1572,.57,.72),
 (88,0,91,1472,0,77,1580,.52,.62),
]
# From lower hem around to the concealed fold. A few millimetres
# either side of a crest carry the compressed fibres and stitch line.
selvedge=[
 (.007,-6,.52),(-.003,1,.68),(.004,6,.99),(.021,7,.93),
 (.04,3,.60),(.074,3,.79),(.15,6,.90),(.23,7,.94),
 (.295,4,.84),(.364,-2,.62),(.409,-8,.40),(.422,-11,.25),
 (.428,-2,.43),(.452,8,.74),(.495,12,.99),(.574,10,.87),
 (.69,5,.74),(.785,3,.68),(.88,2,.73),(.955,5,.94),
 (.989,5,1.),(1,-1,.87),(.97,-10,.47),(.6,-22,.34),(.18,-18,.37)]
assert len(mantle.data.vertices)==88*len(selvedge)
old=atlas([mantle])
silkRows=[]
colors=[]
def adjust(j, t, spec):
    # Keep the selvedge above the glaive grip, the turning ridge clear of
    # the raised axe and the front pleat tucked on the inscription stroke.
    toe, ridge, front, screw, dx, dy, dz, rim = spec
    hem = g(j,59.15,4.8)*g(t,.035,.33)
    crest = g(j,64.35,3.85)*g(t,.52,.37)
    lap = g(j,57.4,4.1)*g(t,.58,.39)
    edge = g(j,62.0,9.4)*g(t,.95,.24)
    turn = smooth((j-46)/6)*smooth((80-j)/6)
    a = V((-toe,-.085*toe,.41*toe))*hem
    b = V((-ridge,screw,.075*ridge))*crest
    c = V((-front,-.22*screw,.13*front))*lap
    d = V((dx,dy,dz))*g(j,61.5,9)*g(t,.49,.72)
    return turn*(a+b+c+d+V((-rim,0,0))*edge)

def silkPoint(p,i):
    j,k=divmod(i,25)
    x,y,z,a,b,c,cut,depth=sample(silk,j)
    t,r,v=selvedge[k]
    z+=54*g(j,45,12)+44*g(j,56,6)
    y+=16*g(j,46,11)
    c+=13*g(j,44,9)
    cut+=.148*g(j,52,10)
    u=t*cut/.422 if t<=.422 else cut+(t-.422)*(1-cut)/.578
    sweep=.87*g(j,41,10)-.81*g(j,62,8)
    pull=g(j,33+14*(1-u),3.8)*g(u,.52,.34)
    pleat=g(j,57+5*u,2.3)*g(u,.65,.4)
    draw=g(j,26-5*u,4.4)*g(u,.36,.37)
    p=V((x,y,z)).lerp(V((a,b,c)),u)
    radial=V((sin(-2*pi*j/88),cos(-2*pi*j/88),0))
    flank=V((-radial.y,radial.x,0))
    bend=sin(pi*u)
    across=g(j,47,12)*g(u-.026*(j-43),.789,.069)
    warp=g(j,41,11)*g(u+.031*(j-41),.193,.071)
    radius=r*depth-16*pull-21*pleat-12*draw-11*across-8*warp
    radius+=bend*(9*g(j,48,16)+6*g(j,31,7)+5*g(j,58,6))
    p+=radial*radius+flank*(bend*14*sweep)
    # Turn the lower selvage in over each clavicle, with a deeper
    # underfold on the sword side. The edge of the high collar and
    # the full sweep across the breast retain their original width.
    relief=18*g(j,23.6,7.5)-14*g(j,64,7)
    p.x+=relief*(1-smooth((u-.27)/.63))
    p.z-=bend*(5*pull+9*pleat+3*warp)
    p.z+=10*g(j,57,8)*(1-u)
    # Keep the upper lip of the collar high. Only turn in the lower
    # selvage, the rolled pleat and the flank below the left ear, where
    # the crown rises toward the throat in an overhead swing.
    under=1-smooth((u-.10)/.31)
    flank=smooth((u-.355)/.235)
    fold=1-under-flank
    seam=1-smooth((u-.64)/.31)
    taper=seam*g(j,64.5-1.15*u,8.15)
    p+=taper*(under*V((-18,-1,8))+fold*V((-20,0,1))+flank*V((-25,2,2)))
    shadow=(1-.39*across-.35*warp)*(1-.32*pull-.43*pleat-.22*draw)*(1-.17*g(j,34,4)*g(u,.55,.31))
    crease=1-.11*g(j,59,8)*g(u,.72,.23)
    light=v*shadow*crease
    # Recover warm red on the outward folds. Carry the lighter binding
    # along the upper roll and the lower lip, falling away under the pin.
    face=g(j,48,17)
    piping=(g(k,19.6,1.35)+.79*g(k,2.6,1.4)+.54*g(k,14.5,1.65))
    piping*=depth*(.42+.58*face)*(1-.62*pull-.35*pleat)
    colour=.072+.92*light**.72+.125*face*light+.19*piping
    colors.append((min(1,colour),.13+.53*light+.26*piping,.24+.50*light+.12*piping))
    neck=.16+.7*smooth((u-.035)/.94)
    silkRows.append({"neck":neck,"chest":1-neck})
    return p*.001 + adjust(j, t, (6, 6, 8, 0, -5, 0, 5, 11))*.001
update(mantle,silkPoint)
bind(mantle,silkRows)
wine(mantle,lambda p,i:colors[i])
surface=atlas([mantle])

# Roll the standing leather into a raised point behind the neck. Keep
# the front deep enough for a bowed head to pass over the upper rim.
def collar(p,i):
    f=smooth((i//36-3)/10)
    side=smooth((p.x+.07)/.15)
    back=smooth((p.y+.032)/.092)
    p.x*=1+.32*f*back
    p.y+=.032*f*back
    p.z+=f*back*(.016+.041*side)
    return p
update(piece("Tailored high stand collar"),collar)

def frame(tree,x,z):
    origin=fit(tree,x,z,.006)
    right=(fit(tree,x+.003,z)-fit(tree,x-.003,z)).normalized()
    up=V((0,0,1))
    return origin,right,right.cross(up),up
before=frame(old,-.103,1.506)
after=frame(surface,-.105,1.512)
# Bed the clasp base into its supporting pleat.
after[0].y+=.00125
def clasp(p,i):
    if i<472:
        v=p-before[0]
        return after[0]+.92*sum((b*v.dot(a) for a,b in zip(before[1:],after[1:])),V())
    t=((i-472)//16)/9
    a=(i-472)%16*pi/8
    r=.043+.003*sin(2*a-3*t)-.009*g(t,.48,.13)-.008*g(t,.27,.11)
    return V((.051+r*cos(a)+.031*t,.093+r*sin(a)+.017*t,1.471+.091*t+.022*cos(a)))
update(acorn,clasp)
wine(acorn,lambda p,i: (1.,1.,1.) if i<472 else (.73,.57,.71))

# Dress the pleat beside the pin. An oblique tuck pressed flat under
# the clasp fans into a fine diagonal crease along the raised edge.
def tuck(p,i):
    t,j=divmod(i,12)
    t/=23
    a=j*pi/6
    x=-.128+.166*t
    z=1.567-.064*t-.004*sin(pi*t)
    breadth=.003+.010*sin(pi*t)
    x+=breadth*.53*cos(a)
    z+=breadth*.79*cos(a)
    return fit(surface,x,z,.005*sin(a)+.0015-.011*g(t,0,.24)-.011*g(t,1,.23))
tuckOb=piece("__05__Scarf tail")
update(tuckOb,tuck)
wine(tuckOb,lambda p,i:(.92,.72,.84))
for q in ("Wrapped scarf at collar","Folded scarf front"):
    wine(piece(q),lambda p,i:(.88,.76,.90))

# The long tail sweeps over the cloak. A short end turns the other way
# above it, with a separate weighted path through the cloth animation.
def tie(letter, arc):
    o = piece("Wayfarer scarf " + letter)
    broad = letter == "L"
    R, C = 46, 17
    center = [V(p[:3]) * 0.001 for p in arc]
    widths = [p[3] * 0.001 for p in arc]
    rolls = [p[4] for p in arc]
    rows = []
    tint=[]
    for v in o.data.vertices:
        sheet, j = divmod(v.index, R * C)
        j, i = divmod(j, C)
        along = j / (R - 1)
        across = i / (C - 1)
        u = 2 * across - 1
        if broad:
            cut = .28*g(u,.12,.124) + .093*g(u,-.634,.094)+.037*g(u,.723,.06)+.040*(1-u)
        else:
            cut = .21*g(u,-.39,.14)+.071*g(u,.5,.073)+.071*(1+u)
        t = along * (1 - cut * smooth((along - 0.64) / 0.36))
        c = cat(center, t)
        tangent = (cat(center, t + 0.001) - cat(center, t - 0.001)).normalized()
        side = Q(tangent, cat(rolls, t)) @ tangent.cross(V((0, 0, 1))).normalized()
        n = tangent.cross(side).normalized()
        flare = 0.008 * g(u, -0.24 + 0.49 * t, 0.32) - 0.005 * g(u, 0.49 - 0.12 * t, 0.23)
        fold = flare + 0.005 * sin(4 * u + 6.1 * t) + 0.003 * g(abs(u), 0.982, 0.081)
        fold -= 0.004 * g(u, -0.59, 0.1) * g(t, 0.39, 0.31)
        fan = smooth((t-.07)/.23)
        valley=g(u,-.64+.39*t,.18)
        tuck=g(u,.17+.48*t,.28)
        fold+=fan*(.013*valley-.012*tuck+.0045*g(abs(u),.87,.082))
        edge=.009*fan*(-1 if u<0 else 1)*g(abs(u),1,.08)*(-g(t,.68,.041)-g(t,.81,.019)+.6*g(t,.777,.03))
        tone=.74+.24*tuck-.24*valley+.08*g(abs(u),.92,.10)
        if sheet:tone*=.89
        # A bright return follows the rolled edges until each broken tip.
        # Leave the shadow between the two turns of the tail intact.
        piping=g(abs(u),.89,.14)*fan*(.82+.18*sin(8*t-1))
        bright=tone+.13*fan*(1-.84*valley)+.18*piping
        tint.append((min(1,bright),.12+.59*tone+.23*piping,.26+.56*tone+.12*piping))
        p = c + side * (cat(widths, t) * u+edge) + n * (fold + (0.0017 if sheet else -0.0017))
        v.co = p
        row = t * (2.48 if broad else 2.02)
        a = min(2, int(row))
        blend = smooth(row - a)
        col = across if broad else 1 - across
        knot = (
            {(0, 0): 1 - col - blend, (1, 0): col, (0, 1): blend}
            if col + blend <= 1
            else {(1, 1): col + blend - 1, (1, 0): 1 - blend, (0, 1): 1 - col}
        )
        wind = (0.27 + 0.19 * smooth(t)) if broad else (0.23 + 0.129 * smooth(t))
        influence = {
            f"cloth.stream{letter}.{a+y:02}.{x:02}": w * wind
            for (x, y), w in knot.items()
            if w > 1e-7
        }
        if not broad:
            brace = 0.21 + 0.071 * u
            influence = {
                "cloth.streamR.00.01": wind * brace,
                f"cloth.streamL.{a:02}.00": wind * (1 - brace) * (1 - blend),
                f"cloth.streamL.{a+1:02}.00": wind * (1 - brace) * blend,
            }
        influence["chest"] = 1 - wind
        rows.append(influence)
    bind(o,rows)
    wine(o,lambda p,i:tint[i])


tie(
    "L",
    [
        (49, 59, 1509, 23, -0.37),
        (91, 107, 1505, 39, -0.69),
        (160, 184, 1449, 61, -1.11),
        (225, 264, 1377, 78, -1.24),
        (284, 320, 1335, 76, -1.06),
        (369, 351, 1347, 71, -1.22),
        (444, 376, 1416, 69, -1.09),
        (502, 424, 1394, 47, -0.89),
    ],
)
tie(
    "R",
    [
        (43, 62, 1506, 21, 0.11),
        (85, 112, 1521, 34, -0.33),
        (120, 177, 1551, 42, -0.90),
        (172, 228, 1541, 51, -1.23),
        (222, 278, 1557, 43, -1.18),
        (259, 313, 1623, 38, -1.06),
        (328, 344, 1640, 22, -1.29),
    ],
)




# Each overlapping leather shell uses a separate set of cross sections.
# Read the pattern from the nape over the point down to the sword hinge.
# A shallow return under the reinforced top changes direction sharply.
ridge={
 0: [(-162,32,1503),(-178,37,1528),(-198,33,1549),(-218,4,1567),(-201,-33,1556),(-177,-40,1531),(-162,-30,1499)],
 1: [(-165,53,1484),(-186,67,1517),(-225,58,1553),(-253,4,1572),(-221,-56,1555),(-189,-68,1511),(-166,-56,1484)],
 2: [(-172,75,1466),(-203,85,1509),(-244,76,1546),(-283,0,1563),(-245,-75,1546),(-200,-89,1501),(-171,-79,1467)],
 3: [(-181,87,1455),(-214,98,1499),(-264,88,1532),(-312,1,1548),(-269,-87,1531),(-214,-99,1494),(-178,-88,1452)],
 4: [(-185,91,1452),(-217,102,1494),(-268,92,1528),(-318,1,1544),(-274,-91,1527),(-219,-104,1488),(-183,-92,1448)],
 5: [(-191,88,1453),(-218,96,1489),(-268,84,1517),(-312,2,1533),(-271,-84,1516),(-221,-99,1480),(-187,-87,1447)],
 6: [(-191,89,1450),(-221,97,1486),(-271,86,1512),(-316,2,1529),(-273,-87,1511),(-223,-101,1477),(-186,-89,1443)],
 8: [(-191,95,1444),(-225,105,1473),(-280,99,1498),(-336,0,1514),(-284,-100,1494),(-227,-112,1461),(-185,-98,1433)],
 10:[(-195,99,1431),(-233,110,1452),(-289,105,1475),(-353,-2,1491),(-296,-106,1472),(-237,-117,1437),(-191,-99,1416)],
 12:[(-201,97,1414),(-244,108,1428),(-305,100,1441),(-370,-3,1457),(-317,-102,1441),(-247,-118,1413),(-197,-102,1392)],
 13:[(-206,93,1405),(-247,104,1416),(-313,96,1427),(-376,-4,1440),(-324,-101,1425),(-251,-113,1401),(-204,-101,1384)],
 14:[(-209,95,1398),(-256,110,1408),(-321,99,1416),(-385,-6,1427),(-329,-105,1417),(-258,-116,1391),(-208,-103,1375)],
 15:[(-214,93,1390),(-262,109,1399),(-324,98,1406),(-387,-6,1414),(-335,-105,1408),(-265,-116,1383),(-216,-102,1368)]}
lame={
 0:[(-221,66,1412),(-243,76,1420),(-286,68,1442),(-328,-3,1462),(-293,-74,1446),(-240,-83,1416),(-222,-68,1401)],
 4:[(-225,75,1393),(-250,85,1402),(-291,78,1428),(-347,-5,1442),(-298,-84,1420),(-255,-94,1392),(-227,-78,1385)],
 7:[(-226,80,1372),(-265,91,1390),(-312,81,1407),(-364,-7,1414),(-316,-88,1403),(-269,-98,1376),(-230,-86,1365)],
 10:[(-235,76,1350),(-279,84,1360),(-327,75,1372),(-367,-9,1382),(-330,-90,1370),(-279,-95,1348),(-236,-84,1343)],
 12:[(-249,72,1323),(-289,79,1341),(-333,72,1350),(-367,-10,1353),(-332,-84,1352),(-283,-94,1333),(-242,-83,1329)],
 13:[(-254,70,1314),(-295,76,1331),(-338,70,1340),(-369,-11,1339),(-335,-84,1341),(-287,-94,1325),(-247,-85,1322)],
 14:[(-258,74,1308),(-299,81,1324),(-343,75,1335),(-377,-11,1329),(-342,-88,1335),(-290,-98,1319),(-249,-87,1314)],
 15:[(-262,73,1301),(-303,81,1315),(-348,76,1327),(-380,-12,1316),(-345,-88,1328),(-294,-99,1312),(-253,-86,1307)]}

def shell(pattern,cap):
    rows=[]
    for j in range(16):
        strips=[V(sample([(k,*pattern[k][i]) for k in pattern],j))*.001 for i in range(7)]
        rows.extend([cat(strips,u/24.) for u in range(25)])
    def xyz(u,j):
        i=min(23,max(0,int(u))); l=min(14,max(0,int(j)))
        m=25*l+i
        return rows[m].lerp(rows[m+1],u-i).lerp(rows[m+25].lerp(rows[m+26],u-i),j-l)
    def figure(u,j):
        across=xyz(u+.22,j)-xyz(u-.22,j)
        below=xyz(u,j+.29)-xyz(u,j-.29)
        return xyz(u,j),below.cross(across).normalized()
    name="R "+("forged crown" if cap else "articulated upper lame")
    ob=piece(name)
    def form(p,i):
        inside,n=divmod(i,400)
        j,u=divmod(n,25)
        foot,normal=figure(u,j)
        if inside:
            # Regularise the underside of the crown underneath the
            # turned seam so the lip has an even thickness at the corner.
            j_norm=6 if cap and 3<=j<=5 else 11 if j>=13 else j
            normal=figure(u,j_norm)[1]
            foot-=normal*(.0065 if cap else .0053)
        return foot
    update(ob,form)
    gold=dye(ob,"Brass")
    for k,f in enumerate(ob.data.polygons):
        j,i=divmod(k,24)
        if k<360:f.material_index=gold if cap and j==3 else 0
        elif k<720:f.material_index=1
        else:f.material_index=1
    def midnight(p,i):
        inside,n=divmod(i,400)
        j,u=divmod(n,25)
        if inside:return (.013,.010,.018)
        light=(.83+.33*g(u,16,5)+.32*g(u,8,2)-.34*g(u,1,2)-.39*g(u,23,1.7))
        grain=1+.19*sin(u*2.18+j*.79)+.13*cos(j*1.57-u*.65)
        light*=grain
        if cap:
           light*= (.55,.72,1.12,1.55,1.33,.13,.20,.37,.73,.95,1.13,1.12,.99,.81,.41,.68)[j]
           return (.021*light,.029*light,.046*light)
        light*= (.38,.35,.39,.41,.46,.47,.49,.52,.68,.82,1.,.98,.86,.66,.54,.64)[j]
        return (.027*light,.031*light,.045*light)
    paint(ob,"Darkleather" if cap else "Leather",
          "Wayfarer • blued oak leather" if cap else "Wayfarer • laminated welt leather",midnight,flat=True)
    return figure
capSurface=shell(ridge,True)
lameSurface=shell(lame,False)


# Interpolate the binding against the sewn surface, rather than hanging
# a flat strip over a doubly curved face. Alternate the seam stitch angle.
def ribbon(o,panel,curve,section,width,height,flute=False):
    count,ends=divmod(len(o.data.vertices),section)
    assert not ends
    path=[panel(*curve(j/(count-1))) for j in range(count)]
    frames=[]
    for j,(p,n) in enumerate(path):
        tangent=(path[min(j+1,count-1)][0]-path[max(j-1,0)][0]).normalized()
        side=n.cross(tangent).normalized()
        n=tangent.cross(side).normalized()
        frames.append((p,side,n))
    def band(p,i):
        j,k=divmod(i,section)
        s=j/(count-1)
        a=k*2*pi/section
        mid,lat,norm=frames[j]
        wide=width(s)
        along=cos(a)*wide
        rise=height*(sin(a)+.27)
        if flute:rise+=.0023*g(k,2,.76)*sin(s*pi)
        return mid+lat*along+norm*rise
    # A crown and an underside use opposite winding conventions in the
    # original ornament library. Keep each component wound outwards.
    update(o,band)
    face=o.data.polygons[0]
    t=sum((o.data.vertices[v].co for v in face.vertices),V())/len(face.vertices)
    if face.normal.dot(t-(frames[0][0]+frames[1][0])*.5)<0:o.data.flip_normals()
def gold(name,panel,coords,w,h):
    ribbon(piece("R "+name),panel,coords,8,lambda s:w,h)
gold("forged crown • rolled hem",capSurface,lambda t:(.06+t*23.88,14.75),.0047,.0032)
gold("forged crown • crown welt",capSurface,lambda t:(.33+t*23.34,3.98),.0037,.0028)
for n,u in [("front",23.79),("back",.21)]:
    gold("forged crown • fitted side edge "+n,capSurface,lambda t:(u,3.7+11.22*t),.0033,.0025)
gold("articulated upper lame • rolled hem",lameSurface,lambda t:(.06+t*23.88,14.63),.0033,.0028)

def button(o,u,j):
    c,n=capSurface(u,j)
    t=(capSurface(u+.17,j)[0]-capSurface(u-.17,j)[0]).normalized()
    l=n.cross(t)
    sec=[(.0036,-.0032),(.009,.0003),(.008,.004),(.004,.0047),(.0026,.0063)]
    def stud(p,i):
        k,r=divmod(i,6)
        width,h=sec[k]
        return c+n*h+width*(t*cos(pi*r/3)+l*sin(pi*r/3))
    update(o,stud)
    o.data.materials[0]=bpy.data.materials["Brass"]
for i in range(13):
    o=bpy.data.objects["wayfarer • R forged crown • saddle seam stitch "+str(i)]
    if i in (0,12):
        button(o,1.32 if i==0 else 22.68,13.15)
    else:
        u=3.1+(i-1)*1.74
        ribbon(o,capSurface,lambda t:(u+.45*t,13.6-.26*t),6,lambda t:.00165,.0016)

# Inlaid branch, the same spiral as the back embroidery, in five pieces.
# Each leaf has an offset folded midrib and a fine point.
spring=piece("beaten oak shoulder sprig")
leafPaths=[
 [(13.9,13.65),(15.38,12.58),(17.23,10.49),(19.77,7.24)],
 [(15.45,12.47),(15.11,11.24),(14.47,9.83),(14.56,7.57)],
 [(16.30,11.47),(17.2,11.67),(18.77,11.57),(21.26,10.83)],
 [(17.36,10.21),(17.11,9.02),(17.21,7.65),(17.76,6.51)],
 [(18.04,9.39),(19.71,8.21),(21.01,8.09),(22.10,7.52)]]
def embroider(p,i):
    leaf,k=divmod(i,96)
    j,r=divmod(k,8)
    t=j/11
    path=[V(n) for n in leafPaths[leaf]]
    point,n=capSurface(*cat(path,t))
    a=capSurface(*cat(path,t-.011))[0]
    b=capSurface(*cat(path,t+.011))[0]
    side=n.cross((b-a).normalized()).normalized()
    roll=2*pi*r/8
    if leaf:
        scale=(.009,.0133,.0109,.0095,.0085)[leaf]
        width=.0005+scale*sin(pi*t)**.83*(1.24-.6*t)
        depth=.0028*(sin(roll)+.24)+.0037*g(r,2,.80)*sin(pi*t)
    else:
        width=.00065+.0031*(1-t)
        depth=width*.91*sin(roll)+.0007
    return point+side*(cos(roll)*width)+n*depth
update(spring,embroider)
if tuple(spring.data.polygons[0].vertices)[1]==8:spring.data.flip_normals()


def free_arm(positions, spec):
    # A smooth pair of tucks. The first rolls up the fold opposite the
    # clasp. The second scoops the concealed return over the shirt sleeve.
    x,y,z = (positions*1000).T
    def smooth(u):
        t = np.clip(u,0,1)
        return t*t*(3-2*t)
    def bell(v,c,w):
        return np.exp(-((v-c)/w)**2)
    a,b,c,d,e,f = spec
    mask = smooth((x-26)/48)*smooth((37-y)/43)*smooth((1576-z)/69)
    face = mask*bell(x,99,68)*bell(y,-109,55)
    side = mask*bell(x,121,57)*bell(y,-28,47)
    return (face[:,None]*np.array((a,b,c)) + side[:,None]*np.array((d,e,f)))*.001



def return_fold():
    # Keep hardware seated. Only cloth faces in the Wayfarer's neck slot
    # share this fold. Geometry in the separate cloak slot stays untouched.
    count = 0
    for obj in kit:
        if obj.get("equip_slot") != "neck":
            continue
        mesh = obj.data
        wine_slots = {i for i, m in enumerate(mesh.materials)
                      if m and m.name == "Wayfarer • rose madder wine"}
        ids = sorted({j for face in mesh.polygons if face.material_index in wine_slots
                      for j in face.vertices})
        if not ids:
            continue
        p = np.array([mesh.vertices[j].co for j in ids])
        d = free_arm(p,(-6,9,9,-10,0,9))
        for j, v in zip(ids,p+d,strict=True):
            mesh.vertices[j].co = V(tuple(v))
        mesh.update()
        count += len(ids)
    assert count >= len(mantle.data.vertices)


return_fold()


def save():
    assert [(o.name,len(o.data.vertices)) for o in orig]==list(vertex_counts.items())
    assert poses==sorted(a.name for a in bpy.data.actions)
    assert curves()==actionHash
    assert rigRest=={b.name:tuple(v for x in b.matrix_local for v in x) for b in rig.data.bones}
    assert len(orig)==sum(o.type=="MESH" for o in bpy.data.objects)
    assert slot_pairs=={(o.get("asset_set"),o.get("equip_slot")) for o in orig}
    assert all(o.data.uv_layers.active for o in [mantle,acorn,spring])
    assert all(i.packed_file or i.source!="FILE" for i in bpy.data.images)
    changed=[]
    modified={}
    for o in orig:
        if signature(o)==before_all[o.name]:continue
        assert o in kit
        assert len(topology[o.name])==len(o.data.polygons)
        assert all(set(f.vertices)==set(vertices) for f,vertices in zip(o.data.polygons,topology[o.name]))
        changed.append(o.name)
        slot=o["equip_slot"]
        modified.setdefault(slot,[]).append(o.name)
        for v in o.data.vertices:
            assert 1<=len(v.groups)<=4
            assert abs(sum(q.weight for q in v.groups)-1)<1e-4
            assert all(o.vertex_groups[q.group].name in rest for q in v.groups)
        assert o.parent == rig
    assert set(modified)=={"cloak","neck","shoulders.R"}
    rig["crosswind_cowl"]=True
    audit=dict(joints=len(rigRest),clips=len(poses),actionHash=actionHash,meshes=len(orig),unchanged=len(orig)-len(changed),edited=modified,slots=len(slot_pairs),topologyExact=True,rivets=rivets)
    (out/"fit.json").write_text(json.dumps(audit,indent=2,ensure_ascii=False)+"\n")
    print("CROSSWIND",len(changed),len(orig),len(rigRest),len(poses),actionHash,flush=True)
    source=Path(bpy.data.filepath).resolve()
    target=(out/"Oathbound-Armory.blend").resolve()
    assert source!=target
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,copy=True,relative_remap=False)


save()
