"""The silent procession. Recast the two small memorials in the Crypt.

Run with the Blender 5.1 Python module, in a clean Python process per step.
Only the two named modules are emitted. Do not export into the source file.
"""
import sys
from math import pi, cos, sin, sqrt, exp
from pathlib import Path

import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

BASE = Path(__file__).resolve().parent
GALLERY = BASE / "native" / "Blackglass-Architecture.blend"
SENTRIES = BASE.parent / "guardians" / "native" / "Blackglass-Sentries.blend"
KEYS = ("fallen_effigy", "votive_candles")
sys.path.insert(0, str(BASE))


def brushes():
    # Import the tools without rebuilding the original chapel's node trees.
    originals = {}
    for m in list(bpy.data.materials):
        if m.name.startswith("Requiem • "):
            originals[m.name] = m
            m.name = "Reserved " + m.name
    import the_last_vigil as tools

    for k, material in list(tools.surfaces.items()):
        if material.name in originals:
            tools.surfaces[k] = originals[material.name]
            assert not material.users
            bpy.data.materials.remove(material)
    for name, m in originals.items():
        m.name = name
        assert m.name == name
    tools.surfaces["velvet"] = tools.material("Faded pall", .92, .01)
    return tools


def rest(x, y, z, head=True):
    # The knight turns toward the aisle. The back is cut shallow to make a
    # relief anchored to the ledger, with a deeper space under the chin.
    if head:
        a, k, xc, yc, zc, pivot = .32, .60, -.472, .010, .330, 2.79
    else:
        a, k, xc, yc, zc, pivot = .105, .665, .049, .042, .305, 1.90
    if y > .11:
        y = .11 + .24 * (y - .11)
    return V((xc - k*(z - pivot), yc + k*(x*cos(a) + y*sin(a)), zc + k*(x*sin(a) - y*cos(a))))


def effigy_cast():
    dark = v.brush("char", "deep", .54)
    salt = v.brush("slate", "bone", .76)
    enamel = v.brush("patina", "cold", .85)
    # In particular the eyelight is now opaque ceramic. No emissive parts
    # of a living creature should pose as a threat on a recumbent carving.
    helm = {
        "Indigo sallet of the night watch": ("stone", v.carved),
        "Lifted ridge over eyes": ("stone", salt),
        "Silver lower arris": ("gold", v.gold),
        "Void under the visor": ("iron", dark),
        "Azure eyelight": ("iron", enamel),
        "Articulated cheek wing": ("stone", v.carved),
        "Jaw hinge rail": ("gold", v.gold),
        "Star keeper pin": ("gold", v.gold),
        "Beaked nasal bar": ("stone", salt),
        "Star on the visor": ("gold", v.gold),
        "Leading point of the star": ("stone", v.carved),
        "Ivory maxilla": ("stone", v.marble),
        "Mouth of the night watch": ("iron", dark),
        "Mandible below visor": ("stone", v.marble),
    }
    body = {
        "Breastplate of the fallen star": ("stone", v.carved),
        "Pectoral wing": ("stone", salt),
        "Broken star inlay": ("gold", v.gold),
        "Armored clavicle": ("stone", v.marble),
        "Cradle in the cuirass": ("iron", dark),
        "Gilded star clasp": ("gold", v.gold),
        "Glazed inset": ("iron", dark),
        "Frozen crystal in the breast": ("iron", enamel),
    }
    # Preserve the two actual swept lames of each shoulder along with the
    # damaged tines on the unarmed side of the Spectral Knight.
    shoulders = {
        "Quilted sleeve": ("velvet", v.ash),
        "Steel vambrace over the arm": ("iron", v.steel),
        "Sweeping lame of the star": ("stone", v.brush(v.linear("1b2741"),v.linear("9daebb"),.75)),
        "Chased pauldron border": ("gold", v.gold),
        "Decorative fluting": ("gold", v.gold),
        "Dorsal point of the pauldron": ("stone", v.steel),
        "Temple of the pauldron": ("gold", v.gold),
        "Descending shoulder tine": ("stone", v.brush(v.linear("3b2e4a"),v.linear("bb8391"),.8)),
        "Recessed elbow pin": ("iron", v.iron),
        "Coin at elbow": ("gold", v.gold),
    }

    def recline(p, name):
        if name not in shoulders:
            return rest(*p, head=name in helm)
        # The elbows pull back, the bell of each plate tilts up and its
        # hidden side is shallowly let into the top slab of the memorial.
        u,w,h = p
        side = 1 if u>0 else -1
        tuck = v.sat((2.08-h)/.42)
        shoulder = .317 + (abs(u)-.56)*.454 - .065*tuck
        if w>.14:
            w = .14 + .23*(w-.14)
        return V((.040-.663*(h-1.90)-.027*tuck,
                  side*shoulder+.024*w,
                  .344-.695*w+.120*(abs(u)-.56)+.12*(h-2.12)))

    patterns = helm | body | shoulders
    prefix = "spectral_knight "
    selected = {}
    mats = set(bpy.data.materials)
    with bpy.data.libraries.load(str(SENTRIES), link=False) as (library, batch):
        for name in sorted(library.meshes):
            label = name.removeprefix(prefix).split(".")[0]
            if name.startswith(prefix) and label in patterns:
                selected[name] = label
        assert set(selected.values()) == patterns.keys(), sorted(patterns.keys() - set(selected.values()))
        batch.meshes = list(selected)
    for src, label in zip(batch.meshes, selected.values(), strict=True):
        role, tint = patterns[label]
        geo = bpy.data.meshes.new("Monument • " + label)
        geo.from_pydata([recline(p.co, label) for p in src.vertices], [],
                        [tuple(f.vertices) for f in src.polygons])
        geo.update()
        geo.materials.append(v.surfaces[role])
        paint = geo.color_attributes.new(name="Pigment", type="BYTE_COLOR", domain="CORNER")
        under = src.color_attributes["Pigment"]
        assert under.domain == "POINT"
        for f in geo.polygons:
            f.use_smooth = src.polygons[f.index].use_smooth
            for i in f.loop_indices:
                j = geo.loops[i].vertex_index
                p = geo.vertices[j].co
                old = V(under.data[j].color[:3])
                shade = tint(p, f)
                wash = .24 if role == "stone" else .085
                shade = v.mix(shade, old, wash)
                shade *= .92 + .055*sin(36*p.x + 17*p.y) + .064*cos(54*p.z - 13*p.x)
                if role == "gold":
                    shade = v.mix(shade, "patina", .25 * v.sat(sin(23*p.x + 8*p.y)))
                paint.data[i].color = (*shade, 1.)
        geo.color_attributes.active_color = paint
        obj = bpy.data.objects.new(geo.name, geo)
        v.collection.objects.link(obj)
        obj.parent = v.root
        obj["requiem_detail"] = label in {"Silver lower arris", "Star keeper pin", "Decorative fluting",
                                          "Coin at elbow", "Temple of the pauldron"}
        v.pieces.append(obj)
    for src in batch.meshes:
        assert not src.users
        bpy.data.meshes.remove(src)
    for m in set(bpy.data.materials) - mats:
        assert not m.users
        bpy.data.materials.remove(m)
    for j in range(-3, 4):
        for side in (1, -1):
            if (j, side) in {(-2, -1), (1, 1)}:
                continue
            x = .073 * j
            y = -.529 + 1.34*x*x
            z = (2.579 if side > 0 else 2.384) + .049*(j/3)**2
            v.tube("Memento • worn tooth", [rest(x, y+.019, z), rest(x, y, z-.032*side),
                   rest(.99*x, y-.004, z-(.078+.009*cos(j*4.2))*side)],
                   [.020, .021, .014], "stone", v.marble, 5, shape=.78)


def pall():
    # Long, wandering pleats under the hips gather over the front edge.
    # The two contours are kept apart even where the cloth falls vertically.
    def weave(t, s, back=0):
        a = s*(4.1-.58*t)*pi + 1.34*t + .58*sin(5*t + 2*s)
        height = .129*(1-t) + .111*exp(-((s-.64)/.295)**2)
        crease = (.038+.012*t)*sin(a) + .017*sin(2*a+.63) + .013*cos(23*t+9*s)
        # Fold compression under the hands and an offset fan below them.
        crease -= .059*exp(-((t-.24)/.20)**2-((s-.67)/.21)**2)
        crease += .029*cos(23*t+2*s)*exp(-((s-.19)/.18)**2)
        drop = max(0, 1 - s/.22)
        corner = .036*sin(10*t+.22) + .014*sin(23*t-.6) + .055*(t-.53)**2
        x = .238 + .61*t + .056*sin(7*s+.8) + .017*cos(9*s - t)
        y = -.494 + 1.051*max(s-.20, 0) + .025*t - .028*drop
        z = .244 + height + crease - .027*s - .067*t
        if s < .22:
            y -= (.041 + .043*cos(t*18) + .017*sin(t*31)) * (.43+.57*drop)
            z = z*(1-drop) + drop*(.099+corner)
        # Roll the hem over the front arris of the ledger. A soft
        # support floor retains the wandering pleats over its flat bed.
        # The visible fold and its lining both clear the stone.
        if s < .22:
            y = min(y, -.540-.008*drop)
        if s >= 4/21:
            bed = .252 + .004*t + .003*cos(6*t+9*s)
            z = .5*(z+bed+sqrt((z-bed)**2+.015**2))
        y += back * .011 * v.sat(drop*6)
        z -= back * .012 * (1-v.sat(drop*6))
        return V((x, y, z))

    def plum(p, f):
        h = v.sat(.25 + .96*p.z + .20*sin(15*p.y-2.3*p.x) + .06*cos(21*p.x+9*p.y))
        tone = v.mix(v.linear("211c34"), v.linear("8b405b"), h)
        return v.mix(tone, v.linear("c58171"), .14*v.sat(12*(.17-p.z)))
    rings = []
    for i in range(18):
        t = i/17
        folds = [j/21 for j in range(22)]
        rings.append([weave(t,s) for s in folds] + [weave(t,s,1) for s in reversed(folds)])
    # Cap a curved cloth section with short transverse strips.
    vs = [point for row in rings for point in row]
    fs = []
    for i in range(len(rings)-1):
        for j in range(44):
            p, q = 44*i+j, 44*i+(j+1)%44
            fs.append((p,q,q+44,p+44))
    for i in (0,44*(len(rings)-1)):
        fs.extend((i+j,i+j+1,i+42-j,i+43-j) for j in range(21))
    soften(v.mesh("Mourning • velvet over the broken end", vs, fs, "velvet", plum))
    for t in (.12, .81, .894):
        # Follow the actual woven panel, not the analytic curve between
        # stations. Seat half of each narrow cord inside the velvet.
        i = int(t*17)
        path = [rings[i][j].lerp(rings[i+1][j], t*17-i) for j in range(22)]
        for j, p in enumerate(path):
            h = v.sat((j-3)/2)
            p += V((0, -.0023*(1-h), .0023*h))
        v.tube("Mourning • dull scarlet selvedge", path, .009 if t == .81 else .0065,
               "gold", v.gold if t == .81 else v.aged, 5, (1,0,0), detail=t == .894)
    for i in range(12):
        t = (.058+.079*i)*17
        j = int(t)
        p = rings[j][0].lerp(rings[j+1][0], t-j)
        end = p + V((.018*sin(i), -.015, -.035-.016*cos(1.75*i)))
        v.tube("Mourning • loose gilt thread", [p, (p+end)*.5, end], [.008,.010,.003],
               "gold", v.aged, 4, detail=True)


def soften(obj):
    for face in obj.data.polygons:
        face.use_smooth = True
    return obj


def arms():
    # The cast arm stops at the elbow pivot. Fold two elongated bracers
    # across the sternum and overlap the gauntlets on the mourning cloth.
    armour = v.brush(v.linear("283449"), v.linear("90a9b5"), .78)
    bone = v.brush(v.linear("61504d"), v.linear("e4cc9a"), .86)
    for s in (-1,1):
        dz = .021 if s < 0 else -.005
        wrist = V((.348-.019*s,.127*s,.437+dz))
        points = [V(q) for q in [(.156,.374*s,.333),(.183,.335*s,.369),
                  (.225,.287*s,.405),(.301,.204*s,.433+dz),wrist]]
        soften(v.tube("Sleeve • tapering vambrace", points, [(.070,.082),(.088,.091),
               (.069,.084),(.060,.071),(.048,.049)], "iron", v.steel, 8, (0,0,1),.86))
        for i in (1,3):
            p = points[i]
            tangent = (points[i+1]-points[i-1]).normalized()
            size = .094 if i==1 else .074
            v.tube("Sleeve • bronze welt", [p-.017*tangent,p-.012*tangent,p+.012*tangent,p+.017*tangent],
                   [size*.91,size,size,size*.94], "gold", v.gold, 8, (0,0,1), .86)
        v.tube("Sleeve • ridge down the bracer", [points[k]+V((0,0,lift))
               for k,lift in enumerate((.069,.088,.071,.064,.048))],
               [.003,.023,.015,.009,.003], "gold", v.gold, 5, (0,0,1), detail=True)
        center = V((.359-.024*s,.062*s,.451+dz))
        v.tube("Gauntlet • clasped palm", [wrist,center,center+V((0,-.061*s,.014))],
               [(.043,.057),(.061,.073),(.046,.065)], "iron", armour, 7, (0,0,1), .73)
        for i in range(4):
            x = center.x-.046+.031*i
            z = center.z+.052-.009*abs(i-1.5)
            y = s*(.087+.004*i)
            tip = .040+.020*cos((i-1)*1.4)
            v.tube("Gauntlet • overlapping knuckle", [(x,y,z-.026),(x-.004,s*.032,z+.008),
                   (x-.009,-s*.012,z+.010),(x-.017,-s*tip,z-.018)],
                   [.010,.017,.015,.009], "stone", bone, 5, (1,0,0), .72, detail=True)
        v.tube("Gauntlet • opposed thumb", [center+V((-.024,.025*s,.011)),
               center+V((-.065,-.005*s,.049)),center+V((-.076,-.05*s,.046))],
               [.024,.026,.013], "stone", bone, 5, (0,0,1))


def ledger(i, x, span, dz, slope):
    # Deliberately chipped sections in three irregular, mismatched courses.
    # The silver front bevel catches a different sliver of light on each.
    bed = [(-1,-.88),(-.91,-1),(-.63,-1),(-.31,-1),(-.16,-1),(.13,-1),
           (.35,-1),(.69,-1),(.92,-1),(1,-.90),(1,-.26),(1,.18),(1,.88),
           (.91,1),(.43,1),(.06,1),(-.33,1),(-.89,1),(-1,.89),(-1,.46),(-1,-.13)]
    blows = [{1:.031,3:.009,6:.027,7:.007,9:.018,15:.022,18:.015},
             {2:.027,4:.012,5:.035,8:.013,13:.038,19:.026},
             {1:.021,5:.028,9:.013,12:.028,14:.012,18:.017}][i]
    rings = []
    for j,(h,cut) in enumerate([(.092,.018),(.109,0),(.193,.001),(.214,.017)]):
        ring = []
        for k,(a,b) in enumerate(bed):
            nick = blows.get(k,0)*[0,.06,.51,1.][j]
            offset = cut+nick+.004*cos(13*k+.87*i)
            dx = a*(span*.5-offset)
            dy = b*(.513-offset)
            z = h+dz+dx*slope+.009*dy-.58*nick+.003*sin(k*5+i)
            ring.append((x+dx,.002+dy,z))
        rings.append(ring)

    def stain(p,f):
        bloom = .48+.24*sin(p.y*21+p.x*7)+.23*cos(p.x*31-p.z*25)
        rise = v.sat(10*(p.z-.11))
        shade = (v.stone if i==1 else v.carved)(p,f)
        tone = v.mix(shade, "patina", (.19-.12*rise)*v.sat(bloom))
        return tone*(.63+.22*rise+.25*bloom)

    v.loft("Ledger • riven alabaster", rings, "stone", stain)


def effigy():
    v.slab("Ledger • recessed foot", (0,.002,.051), (1.770,.968,.095), "stone", v.ash, .018, .004)
    v.slab("Ledger • verdigris return", (0,.002,.096), (1.815,.994,.051), "gold", v.aged, .011)
    for i, (x, span, dz, slope) in enumerate([(-.536,.773,.004,.012),(.084,.452,-.002,-.018),(.626,.611,.006,.014)]):
        ledger(i, x, span, dz, slope)
    v.slab("Headrest • tier", (-.500,.002,.227), (.693,.734,.119), "stone", v.stone, .035, .008, yaw=.025)
    v.slab("Headrest • crushed pillow", (-.487,.002,.277), (.695,.683,.161), "velvet",
           v.brush(v.linear("331e36"),v.linear("80435c")), .050, .012, yaw=-.066)
    effigy_cast()
    arms()
    pall()
    # The lower row of hanging cords, velvet itself and all three strips
    # must miss each of the three slabs, even along the sloping front.
    def tree(o):
        data = o.data
        return BVHTree.FromPolygons([p.co for p in data.vertices],
                                    [tuple(f.vertices) for f in data.polygons])
    slabs = [tree(o) for o in v.pieces if "riven alabaster" in o.name]
    folds = [tree(o) for o in v.pieces if "Mourning •" in o.name]
    assert len(slabs) == 3 and len(folds) == 16
    assert not any(a.overlap(b) for a in slabs for b in folds)
    print("PALL", len(slabs)*len(folds), "cloth and slab pairs clear", flush=True)
    v.moth(-.531,-.519,.136,.127,.091,.026,False)
    for i,(x,y,r) in enumerate([(-.746,-.427,.057),(-.660,-.421,.024),(-.707,-.453,.027),
                               (-.823,.392,.063),(-.361,.442,.036),(.631,.406,.044),(.741,.382,.051)]):
        v.slab("Ledger • stone flake", (x,y,.225), (r*1.89,r*1.28,r*.715), "stone",
               v.marble if i%3 else v.stone, r*.175, r*.09, True, yaw=i*.92)


def pouring_wax(wax):
    # Keep the long axis of the ribbon tangent to the bell as it falls.
    # The stream thins over the rim, then gathers in a hanging bead.
    def radius(z):
        curve = [(.145,.243,.215),(.266,.275,.243),(.346,.327,.297),(.390,.389,.346)]
        for (h,x,y),(h1,x1,y1) in zip(curve,curve[1:]):
            if z <= h1:
                t = v.sat((z-h)/(h1-h))
                return x+(x1-x)*t, y+(y1-y)*t
        return .389,.346

    for j,(a,length) in enumerate([(-1.12,.174),(-1.012,.109),(-.94,.075),
                                   (2.32,.124),(2.43,.207),(.59,.095)]):
        def at(x,y,z,da=0):
            return (x*cos(a+da), y*sin(a+da), z)
        path = [at(.283,.244,.408),at(.332,.296,.418),at(.365,.326,.419),
                at(.391,.345,.404),at(.407,.361,.390)]
        widths = [(.024,.005),(.027,.009),(.023,.014),(.020,.010),(.018,.012)]
        for k,w,d in [(.17,.017,.009),(.44,.010,.007),(.75,.009,.005),
                      (.90,.014,.009),(.96,.013,.010),(1.,.004,.003)]:
            z = .39-length*k
            x,y = radius(z)
            lip = .019*exp(-((z-.387)/.029)**2)+.009*exp(-((z-.332)/.018)**2)
            path.append(at(x+lip+.006,y+lip+.005,z,.039*sin(4.7*k+j)))
            widths.append((w,d))
        soften(v.tube("Tallow • a run over the lip", path,widths,"stone",wax,5,
               (-sin(a),cos(a),0),detail=j in (1,2,5)))


def taper(i,x,y,h,r,wax,smoke):
    dx = .02*cos(3.2*i)
    dy = .019*sin(2.3*i)
    p,q,z = x+dx,y+dy,.4+h

    def pool(pos,row,k,u,w):
        # The outer tallow cools in ridges above the molten center.
        wave = .013*sin(i*2.3 + 2*k) + .011*cos(3*k+i)
        crush = .014*v.sat(sin(.68*k+.89*i))**4
        swell = .0035*sin(1.37*k+i) + .003*cos(5*k-.2*row)
        return pos+V((u*swell,w*swell,(wave-crush)*[0,.1,.35,1,.61,.12][row]))

    def light(pos,f):
        base = wax(pos,f)
        molten = v.sat(1-(z-pos.z)/.085)
        return v.mix(base, "tip", .63*molten)

    pillar = v.vase("Tallow • prayer taper", [(x,y,.388,r*1.16,r*1.085),(x,y,.41+h*.12,r,r*.94),
                    (p,q,z-.036,r*.94,r*.91),(p,q,z,r,r*.99,.009*dx/.02,.007),
                    (p,q,z-.006,r*.65,r*.62,.004),(p,q,z-.022,r*.32,r*.35)],
                    "stone", light if i != 5 else smoke, 11, warp=pool)
    for face in pillar.data.polygons:
        face.use_smooth = abs(face.normal.z)<.56
    for j in range(3 if i<5 else 1):
        a = .62*i - 1.76*j - 1.55
        side = V((cos(a),sin(a),0))
        start = V((p,q,z-.023)) + side*(r*.925)
        end = start - V((dx*.23,dy*.23,h*(.21+.14*cos(i+j))))
        arc = start.lerp(end,.28)+side*.006
        soften(v.tube("Tallow • thick run", [start,arc,start.lerp(end,.78),end,end+V((0,0,-.011))],
               [.015,.012,.007,.011,.003], "stone", wax, 5, (-sin(a),cos(a),0), detail=True))
    v.tube("Tallow • charred wick", [(p,q,z-.022),(p-.003,q,z+.009),(p+.003,q,z+.023)],
           [.009,.007,.005], "iron", "char", 4, detail=True)
    if i<5:
        k = .106+.009*cos(i*2.1)
        sway = .022*cos(i-.5)
        soften(v.vase("Candlelight • small amber tongue", [(p,q,z+.009,.012,.012),
               (p+.004,q,z+k*.29,.030,.035),(p+.014,q,z+k*.59,.019,.022),
               (p+.02+sway,q+.009,z+k,.002,.003)], "candle", "candle", 7))


def votives():
    # The cracked handbell of the Keeper was retired from the choir.
    # Its three raised bands, inverted, shelter seven unequal candles.
    wax = v.brush(v.linear("84533e"), v.linear("ffecc3"), 1.04)
    smoke = v.brush("char", "old", .84)

    def casing(p, f):
        stain = .4 + .34*cos(9*p.y - 7*p.z + 5*p.x) + .26*cos(31*p.x + 3*p.y)
        return v.mix(v.aged(p, f), v.verdigris(p, f), v.sat(stain)*.74)

    v.slab("Ringing stone • square heel", (0,0,.049), (.737,.585,.095), "stone", v.stone, .018, .011, yaw=.056,
           damage={(3,1):(-.027,.008,-.014), (3,2):(-.012,.028,-.029), (3,4):(-.025,-.035,-.018)})
    v.vase("Ringing stone • octagonal seat", [(0,0,.066,.321,.271),(0,0,.107,.338,.293),
           (0,0,.138,.307,.251),(0,0,.14,.253,.234)], "stone", v.carved, 8, .85)
    v.vase("Choir • split bell", [(0,0,.106,.132,.121), (0,0,.147,.243,.215),
           (0,0,.266,.275,.243), (0,0,.346,.327,.297), (0,0,.39,.389,.346),
           (0,0,.424,.364,.326),(0,0,.416,.326,.30),(0,0,.345,.292,.272),
           (0,0,.21,.198,.186),(0,0,.175,.121,.101)], "gold", casing, 18, closed=True)
    for j,(z,a,b,t) in enumerate([(.149,.244,.212,.016),(.333,.322,.292,.013),(.388,.388,.344,.024)]):
        v.tube("Choir • turned gilt fillet", [(a*cos(k*pi/9), b*sin(k*pi/9), z+.005*cos(k*pi/3)) for k in range(18)],
               t, "gold", v.gold, 6, (0,0,1), closed=True, detail=j == 1)
    v.tube("Choir • split extending to the mouth", [(-.133,-.193,.163),(-.163,-.201,.249),
           (-.157,-.242,.303),(-.223,-.247,.35),(-.193,-.304,.39),(-.187,-.278,.423)],
           [.004,.011,.013,.014,.019,.013], "iron", "void", 4)
    v.face(.039,-.281,.246,.153)
    for s in (-1,1):
        v.tube("Choir • broken handle", [(.271*s,.007,.254),(.386*s,.006,.312),
               (.479*s,.035,.267),(.487*s,.059,.178),(.375*s,.046,.157),(.277*s,.017,.197)],
               [.027,.034,.029,.024,.029,.031], "gold", v.gold, 7)
        v.pin("Choir • handle stud", (.372*s,-.02,.307), .036)
    # Hang the loose links inside the span of the two handles, keeping the
    # width unchanged when the finer links disappear in the distance.
    for j,(x,y,z,yaw) in enumerate([(.436,.105,.171,.427),(.45,.137,.088,-.365),
                                     (.438,.188,.028,.882),(.389,.236,.026,.323),
                                     (.31,.258,.023,-.125)]):
        def link(t):
            u = .065*cos(t)
            w = .039*sin(t)
            if j < 2:
                return x+w*sin(yaw), y+w*cos(yaw), z+u
            return x+u*cos(yaw)-w*sin(yaw), y+u*sin(yaw)+w*cos(yaw), z+.014*cos(2*t)
        v.tube("Choir • broken chain", [link(k*pi/5) for k in range(10)], .012, "gold",
               v.aged if j % 2 else v.gold, 5, (1,0,0) if j<2 else (0,0,1), detail=True, closed=True)
    v.vase("Tallow • pool", [(0,0,.343,.275,.25),(.002,0,.389,.324,.29),(.005,.003,.408,.306,.261),
           (0,0,.414,.226,.199)], "stone", wax, 16, warp=lambda p,j,i,u,w:p+V((.012*sin(5*i), .01*cos(i), .008*sin(i*3))))
    for i, (x,y,h,r) in enumerate([(-.096,.076,.428,.083),(.107,.133,.312,.071),(.199,-.037,.229,.079),
                                   (-.186,-.082,.204,.071),(.002,-.117,.277,.075),
                                   (.025,.034,.062,.057),(.134,-.153,.097,.043)]):
        taper(i,x,y,h,r,wax,smoke)
    pouring_wax(wax)


def shade_contacts(objects):
    # Bake only the undersides and seams. Retain the game's live directional
    # lighting. Flame receives and casts no pigment shadow.
    vertices, polygons = [], []
    solids = [o.data for o in objects if o.data.materials[0] != v.surfaces["candle"]]
    for me in solids:
        offset = len(vertices)
        vertices.extend(p.co.copy() for p in me.vertices)
        me.calc_loop_triangles()
        polygons.extend(tuple(offset+i for i in t.vertices) for t in me.loop_triangles)
    tree = BVHTree.FromPolygons(vertices, polygons, all_triangles=True)
    rays = []
    for i in range(41):
        z = sqrt((i+.5)/41)
        r = sqrt(1-z*z)
        rays.append((r*cos(2.39996323*i), r*sin(2.39996323*i), z))
    radius = .10 if v.root["landmark"] == KEYS[0] else .073
    for me in solids:
        shade = []
        for p in me.vertices:
            n = p.normal.normalized()
            side = n.orthogonal().normalized()
            up = n.cross(side)
            origin = p.co + .001*n
            hit = 0.
            if n.length > .9:
                for x,y,z in rays:
                    d = tree.ray_cast(origin, side*x+up*y+n*z, radius)[3]
                    if d is not None:
                        hit += 1-d/radius
            shade.append(max(.51, 1-.70*hit/len(rays)))
        paint = me.color_attributes["Pigment"]
        for i,loop in enumerate(me.loops):
            rgb = V(paint.data[i].color[:3])*shade[loop.vertex_index]
            paint.data[i].color = (*rgb, 1.)
        me.update()


def gallery():
    roots = {o["landmark"]: o for o in bpy.data.objects if o.get("landmark")}
    assert len(roots) == 19 and all(k in roots for k in KEYS)
    return roots


def untouched():
    return {k: sorted((o.name, o.data.name, len(o.data.vertices), len(o.data.polygons))
                      for o in root.children if o.type == "MESH")
            for k, root in gallery().items() if k not in KEYS}


def packed():
    return {im.name: im.packed_file.size for im in bpy.data.images if im.packed_file}


def sculpt(out):
    global v
    bpy.ops.wm.open_mainfile(filepath=str(GALLERY), load_ui=False, use_scripts=False)
    before, images = untouched(), packed()
    v = brushes()
    for key, sculptor in zip(KEYS, (effigy, votives)):
        v.begin(key)
        sculptor()
        obj = v.finish()
        shade_contacts(v.pieces)
        obj["procession"] = len(v.pieces)
    # Preserve each original packed texture and use its relative Blender
    # filename for both records so the gallery can be unpacked anywhere.
    for image in bpy.data.images:
        if image.packed_file:
            assert len(image.packed_files) == 1 and image.filepath.startswith("//")
            image.packed_files[0].filepath = image.filepath
    assert untouched() == before and packed() == images
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True, relative_remap=False, check_existing=False)


def export(source, out):
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    from export_gallery import export_gallery

    roots = gallery()
    assets = packed()
    assert len(assets) == 15 and min(assets.values()) > 0, len(assets)
    assert all(im.filepath.startswith("//") for im in bpy.data.images if im.packed_file)
    assert not any(o.library for o in bpy.data.objects)
    for key in KEYS:
        root = roots[key]
        assert root.get("procession") == len(root.children) and len(root.children) >= 50, key
        assert all(o.type == "MESH" and not o.modifiers for o in root.children)
        assert all(o.data.color_attributes["Pigment"].domain == "CORNER" for o in root.children)
        print("REOPEN", key, len(root.children), len(assets), "packed images", flush=True)
    export_gallery({key:roots[key] for key in KEYS}, str(out))
    import json, struct

    raw = out.read_bytes()
    assert raw.startswith(b"glTF")
    doc = json.loads(raw[20:20+struct.unpack_from("<I", raw, 12)[0]])
    assert len(doc["meshes"]) == 4 and not doc.get("images") and not doc.get("animations")
    assert all("uri" not in buf for buf in doc["buffers"])
    print("SELECTIVE EXPORT", out.name, len(raw), "bytes", flush=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:]
    out = Path(args[-1]).resolve()
    assert out not in (GALLERY, SENTRIES)
    out.parent.mkdir(parents=True, exist_ok=True)
    if args[0] == "sculpt" and len(args) == 2 and out.suffix == ".blend":
        sculpt(out)
    elif args[0] == "export" and len(args) == 3 and out.suffix == ".glb":
        export(Path(args[1]).resolve(), out)
    else:
        raise SystemExit("Expected sculpt OUTPUT.blend or export SOURCE.blend PAIR.glb")
