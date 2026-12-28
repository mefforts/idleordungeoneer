"""Brushwork over the connected Wayfarer head and the default swept crest.

Local dimensions are millimetres. The same space field carries the orbit,
eyelid, sclera, iris and both corneal points to preserve their depth stack.
"""
from math import exp, cos, sin, sqrt, pi

import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree


def gate(a):
    a = max(0., min(1., a))
    return a*a*(3-2*a)


def g(x, c, w):
    return exp(-((x-c)/w)**2)


def tint(a, b, strength):
    return V(a).lerp(V(b), min(1.,max(0.,strength)))


def field(p):
    x, y, z = p
    u, sign, d = abs(x), (1 if x > 0 else -1), -y
    near = gate((d-18)/27)
    cheek = gate((d+12)/35)
    # A single strong superciliary turn over a longer outer eye.
    h = z - 1682.63 - sign*.3 - .231*(u-37.5)
    guard = near*gate((u-5)/10)*gate((74-u)/12)*gate((34-abs(h))/18)
    side = (u-37.5)/23.
    x += sign*guard*(1.20*side-.90*g(u,37,23))
    z += guard*(.108*h+.43*side+.39*g(u,46,14)+.49*sign*g(u,25,22))
    # Keep a projecting bridge in profile. Tuck the space under the tip,
    # then lift each wing without flattening the sides of the nose.
    ridge = g(u,0,8.7)*g(z,1653,26)
    crest = g(u,0,7.5)*g(z,1644,9.2)
    wing = g(u,10.,4.2)*g(z,1639,4.7)
    base = g(u,0,9.3)*g(z,1632,3.9)
    tip = .3*sign*g(u,3,3.4)*g(z,1644,7)
    d += near*(2.35*ridge+2.08*crest+1.36*wing-.87*base+.49*tip)
    z += near*(.56*wing+.63*crest-.28*base)
    x += near*(.71*sign*wing - .54*sign*g(u,9.,4.8)*g(z,1656,11))
    # The lower orbit turns into one cheek plane, breaking just above a
    # narrow hollow. The back of the jaw carries the turn into the neck.
    high = g(u,50,21)*g(z,1653+.21*(u-49),12)
    hollow = g(u,48,18)*g(z,1628+.39*(u-47),16)
    mandible = g(u,54,17)*g(z,1611+.45*(u-50),12)
    point = g(u,0,21)*g(z,1584,15)
    x += sign*cheek*(1.55*high-1.59*hollow+2.10*mandible
                     -2.72*g(u,31,17)*g(z,1593,14))
    d += cheek*(1.93*high-1.89*hollow+.77*mandible+4.20*point)
    z -= near*(1.45*g(u,0,20)*g(z,1572,14)-1.73*g(u,41,18)*g(z,1593,17))
    # Let a single side lead the half smile. Lift the lower vermilion,
    # preserving the existing corner weights and central groove.
    lip = g(z,1613,10.4)*near
    x += sign*lip*2.64*g(u,19,11)
    z += lip*(1.16*g(x,20,9)-.09*g(x,-16,10)-.26*g(x,4,4))
    d += near*(.35*g(z,1609,4)*g(u,1,14)-.45*g(z,1600,4.7)*g(u,1,16))
    return V((x, -d, z))


def pigment(p, color):
    x,y,z = p
    u,d = abs(x), -y
    sun = gate((d-6)/32)*gate((88-u)/20)
    if sun < .0001:
        return color
    # Build warm skin at the center, aubergine in the cool planes.
    # Preserve the original flecking and custom skin-tone multiplier.
    c = V(color)
    orbit = g(u,39,24)*g(z,1694+.112*(u-33),14)
    under = g(u,38,23)*g(z,1669+.08*(u-40),7)
    cheek = g(u,47,21)*g(z,1654+.19*(u-44),12)
    jaw = gate((1628+.53*(u-48)-z)/12)*gate((u-23)/28)
    temple = gate((u-51)/17)*g(z,1672,60)
    warm = g(u,33,22)*g(z,1651+.13*(u-30),10)
    edge = g(u,12,4)*g(z,1648,12)
    crest = g(u,1,6)*g(z,1652,18)
    base = g(u,2,12)*g(z,1636+.13*u,4.55)
    lip = g(u,0,18)*g(z,1602,3.4)
    c = tint(c,(.432,.202,.173), .30*warm+.23*under)
    c = tint(c,(.161,.061,.063), .14*base+.15*edge+.24*lip)
    c = tint(c,(.214,.108,.129), .49*orbit+.44*temple+.32*jaw)
    c = tint(c,(.862,.454,.243), .11*cheek+.20*crest)
    # The underside of the brow and a broken temple slash anchor the
    # shadow when the lighting is almost frontal.
    stroke = g(u,48,14)*g(z,1672+.16*(u-45),2.7)
    shadow = .145*stroke+.13*g(u,15,8)*g(z,1677,13)
    c *= .922-.13*orbit+.04*cheek-.12*jaw-shadow
    return tint(color,c,sun)


def paint_iris(o, material):
    # Keep the existing radial map and the runtime's eye hue controls.
    # Paint a cool limbal ring, a shaded overhang and a pale lower crescent.
    m = o.data
    colors = m.color_attributes.new(name="Pigment", type="FLOAT_COLOR", domain="POINT")
    side = 1 if m.vertices[0].co.x>0 else -1
    for i,v in enumerate(m.vertices):
        x, y, z = v.co*1000
        a = (abs(x)-35.2)/14.2
        h = z-1684.8-.73*side-.16*(abs(x)-36)
        disk = sqrt(a*a+(h/13.6)**2)
        occlude = gate((h+2.4)/10)
        rim = gate((disk-.76)/.21)
        crescent = g(h,-6.1,3.5)*g(a,.04,.7)
        pupil = .18+.82*gate((disk-.24)/.29)
        q = pupil*(1-.73*occlude)*(1-.77*rim)
        colors.data[i].color = (q*(.87+.11*crescent),q*(.96+.69*crescent),q*(.92+.32*crescent),1)
    m.color_attributes.active_color=colors
    graph = material.node_tree
    # Preserve the pigment and radial grain. A glossy, bumpy corneal
    # highlight would compete with the two sculpted catchlights.
    node, = [n for n in graph.nodes if n.type=="NORMAL_MAP"]
    node.inputs["Strength"].default_value = .078
    if any(n.type=="VERTEX_COLOR" for n in graph.nodes):
        return
    shader = next(n for n in graph.nodes if n.type=="BSDF_PRINCIPLED")
    input_color = shader.inputs["Base Color"]
    source = input_color.links[0].from_socket
    vertex = graph.nodes.new("ShaderNodeVertexColor")
    vertex.layer_name="Pigment"
    vertex.location=(shader.location.x-530, shader.location.y+380)
    mix = graph.nodes.new("ShaderNodeMix")
    mix.data_type="RGBA"
    mix.location=(shader.location.x-243, shader.location.y+280)
    mix.blend_type="MULTIPLY"
    mix.inputs[0].default_value=1
    graph.links.new(source, next(s for s in mix.inputs if s.identifier=="A_Color"))
    graph.links.new(vertex.outputs["Color"], next(s for s in mix.inputs if s.identifier=="B_Color"))
    graph.links.new(next(s for s in mix.outputs if s.type=="RGBA"),input_color)


def face(head):
    skull = next(o.data for o in head if "craniofacial" in o.name)
    for o in head:
        m = o.data
        if "Pinna" in o.name:
            continue
        paint = m.color_attributes.get("Pigment")
        for i,v in enumerate(m.vertices):
            q=field(v.co*1000)
            if m==skull:
                paint.data[i].color=(*pigment(q,paint.data[i].color[:3]),1.)
            v.co=q*.001
        m.update()
    atlas = BVHTree.FromPolygons([v.co for v in skull.vertices],
                                 [tuple(f.vertices) for f in skull.polygons])
    def seat(p, minimum):
        hit=atlas.ray_cast(V((p.x,-.146,p.z)),V((0,1,0)),.146)[0]
        if hit is not None:
            p.y=min(p.y,hit.y-minimum*.001)
    for o in head:
        m = o.data
        n = o.name
        if m==skull or "Pinna" in n:
            continue
        side = 1 if m.vertices[0].co.x > 0 else -1
        paint = m.color_attributes.get("Pigment")
        if "Intent brow" in n:
            for i in range(0,len(m.vertices),2):
                a,b=m.vertices[i:i+2]
                t=gate((abs(a.co.x)*1000-13.8)/52)
                axis=.5*(a.co+b.co)
                bend=sin(pi*t)**.67
                weight=(.55+.45*bend)*(1.52-.59*t)
                for v in (a,b):
                    p=v.co
                    p.x+=side*.001*(-.56+3.6*t)
                    p.z=axis.z+(p.z-axis.z)*(1.08+.27*weight)
                    p.z+=.001*(-.57+.85*side*(1-t)+1.64*bend-.86*t**3)
                    seat(p,1.2)
        elif "Carved upper lash" in n or "Outer eyelash fold" in n:
            for i,v in enumerate(m.vertices):
                t=(i//2)/42 if "Carved" in n else (i%43)/42
                layer=i%2 if "Carved" in n else .16+.73*(i//43)*.5
                p=v.co
                flick=gate((t-.81)/.19)
                p.x+=side*.0026*flick
                thickness=(.52+1.09*t)*sin(pi*t)**.85
                p.z+=.001*((1.14*layer-.36)*thickness+1.76*flick)
                p.y-=.00050
                seat(p,1.04)
        elif "Upper lid crease" in n:
            for i,v in enumerate(m.vertices):
                t=(i%19)/18
                p=v.co
                p.z+=.001*(.49+1.27*sin(pi*t))
                seat(p,.57)
                paint.data[i].color=(*tint(paint.data[i].color[:3],(.091,.037,.045),.27*sin(pi*t)),1.)
        elif "Lower wetline" in n:
            for i,v in enumerate(m.vertices):
                t=(i//2)/42
                p=v.co
                p.z+=(1-2*(i%2))*.00041*gate((t-.4)/.49)
                p.y-=.00031
                seat(p,.45)
        elif "Seated corneal" in n:
            for i,v in enumerate(m.vertices):
                x,y,z=v.co*1000
                shade=gate((z-1681.4-.16*(abs(x)-36))/13)
                corner = gate((abs(abs(x)-37)-9.5)/13.5)
                c=tint(paint.data[i].color[:3],(.161,.194,.288),.56*shade+.19*corner)
                paint.data[i].color=(*c,1)
        elif "Jade iris" in n:
            paint_iris(o,m.materials[0])
        elif "Soft eye reflection" in n:
            center=sum((v.co for v in m.vertices),V())/len(m.vertices)
            for v in m.vertices:
                p=v.co
                delta=p-center
                p.x+=.07*delta.x-.13*delta.z
                p.z+=.15*delta.x-.18*delta.z
                p.y-=.00027
        elif "Alar recess" in n:
            for v in m.vertices:
                seat(v.co,.61)
        elif "mouth opening" in n:
            for v in m.vertices:
                seat(v.co,.92)
        m.update()
    seat_eyes(head)


def seat_eyes(parts):
    # Each pupil and the two sculpted catchlights are carried by one
    # eyelid control. Separate the layered surfaces across the corneal
    # bulge without changing the aperture, center of gaze or blink arc.
    for side in (-1, 1):
        eye = [o for o in parts if o.data.vertices[0].co.x*side>0]
        def find(label):
            return next(o.data for o in eye if label in o.name)
        lens, iris = find("Seated corneal"),find("Jade iris")
        def floor(mesh):
            return BVHTree.FromPolygons([v.co for v in mesh.vertices],
                                         [tuple(f.vertices) for f in mesh.polygons])
        def lift(tree,p,gap):
            hit=tree.ray_cast(V((p.x,-.11,p.z)),V((0,1,0)),.09)[0]
            if hit is None:
                return 0.
            return max(0.,min(.00084,p.y-hit.y+gap))
        front=floor(lens)
        lifts=[]
        for v in iris.vertices:
            lifts.append(lift(front,v.co,.00041))
            v.co.y-=lifts[-1]
        iris.update()
        layer=floor(iris)
        offsets=[]
        for glint in (find("Soft eye reflection"),find("Eye reflection split")):
            step=max(lift(layer,v.co,.00029) for v in glint.vertices)
            for v in glint.vertices:
                v.co.y-=step
            glint.update()
            offsets.append(round(1000*step,4))
        print("EYE",side,sum(d>0 for d in lifts),"iris corrections",
              round(1000*max(lifts),4),"mm glints",offsets,flush=True)


# Six stations per lock from its sewn-in root to its final point.
# Width and thickness are the largest half-extents of the parent lock.
# Each child has an independent separation, last bend and destination.
SWEEP = {
    "silver part": (19,12,
        [(17,-9,1810),(-1,-49,1811),(-31,-83,1788),(-54,-94,1756),
         (-65,-88,1727),(-74,-72,1698)],
        (.46,(-11,1,4),(-13,-2,6),(-89,-78,1726)),
        (.32,(5,-13,-3),(10,-12,3),(-65,-91,1716))),
    "silver underside": (27,15,
        [(17,-8,1801),(-7,-47,1809),(-38,-80,1786),(-51,-88,1751),
         (-58,-80,1721),(-69,-63,1691)],
        (.58,(-13,-2,2),(-19,-1,3),(-93,-52,1694)),
        (.36,(12,-4,-2),(16,-3,4),(-52,-78,1713))),
    "widow peak": (27,15,
        [(19,-4,1810),(24,-53,1813),(21,-89,1787),(8,-99,1749),
         (-4,-94,1723),(-18,-83,1699)],
        (.50,(-9,-7,6),(-18,-4,6),(-37,-80,1719)),
        (.41,(13,-2,-4),(17,-6,-2),(13,-93,1711))),
    "right fringe": (22,14,
        [(22,-6,1814),(42,-47,1805),(58,-72,1771),(65,-80,1733),
         (69,-76,1701),(78,-67,1683)],
        (.42,(-12,-3,2),(-20,-5,20),(31,-84,1717)),
        (.49,(16,4,1),(24,5,1),(114,-63,1679))),
    "right temple": (25,14,
        [(23,3,1811),(61,-15,1800),(88,-22,1769),(93,-31,1720),
         (84,-36,1688),(64,-42,1651)],
        (.47,(-5,-20,3),(-3,-18,6),(75,-56,1675)),
        (.56,(3,18,4),(10,17,7),(90,-18,1667))),
    "left cheek strand": (21,13,
        [(-51,8,1764),(-78,-7,1754),(-89,-27,1726),(-90,-40,1693),
         (-82,-48,1664),(-63,-54,1643)],
        (.43,(-7,11,-4),(-18,7,-4),(-109,-33,1655)),
        (.39,(2,-15,4),(7,-10,8),(-67,-62,1663))),
    "left temple": (20,15,
        [(-22,19,1798),(-62,-2,1806),(-93,-18,1781),(-109,-28,1739),
         (-107,-26,1701),(-94,-37,1672)],
        (.53,(-9,13,7),(-10,17,2),(-111,1,1684)),
        (.47,(1,-18,7),(4,-18,6),(-91,-59,1686))),
    "swept crest": (24,18,
        [(20,6,1812),(-8,-22,1841),(-48,-44,1852),(-94,-58,1838),
         (-124,-62,1809),(-146,-67,1774)],
        (.97,(1,-5,-34),(17,-12,-43),(-122,-73,1726)),
        (.44,(-4,-14,-6),(-7,-17,-4),(-145,-78,1790))),
    "right crown": (31,16,
        [(20,8,1814),(51,15,1823),(85,20,1795),(103,19,1752),
         (112,14,1719),(126,3,1697)],
        (.54,(2,-25,13),(11,-31,41),(149,-27,1743)),
        (.51,(3,17,-6),(-8,19,-10),(95,44,1653))),
    "crown sweep A": (31,19,
        [(21,14,1811),(-17,18,1841),(-63,18,1827),(-100,19,1784),
         (-114,28,1749),(-116,39,1724)],
        (.61,(-2,19,4),(9,24,-13),(-91,60,1683)),
        (.60,(1,-24,-6),(-10,-15,8),(-136,3,1750))),
    "crown sweep B": (31,17,
        [(19,19,1813),(47,55,1811),(73,79,1780),(86,91,1742),
         (86,88,1703),(76,80,1672)],
        (.54,(12,-14,10),(22,-20,11),(112,68,1706)),
        (.56,(-11,11,-1),(-13,15,-8),(47,105,1652))),
    "right nape": (28,15,
        [(26,40,1799),(52,69,1779),(77,73,1744),(88,57,1705),
         (86,45,1673),(76,31,1632)],
        (.46,(13,-14,2),(11,-9,-7),(93,32,1650)),
        (.52,(-12,12,2),(-9,20,-4),(51,72,1612))),
    "center nape": (40,22,
        [(16,54,1798),(6,95,1784),(-8,118,1751),(-13,121,1701),
         (-1,110,1653),(11,98,1612)],
        (.60,(28,-7,0),(28,6,1),(41,93,1624)),
        (.63,(-23,-8,-6),(-31,0,-5),(-33,95,1620))),
    "left nape": (31,18,
        [(-18,31,1798),(-49,67,1784),(-74,81,1754),(-92,68,1712),
         (-91,46,1669),(-79,27,1633)],
        (.48,(-14,-11,3),(-11,-8,-4),(-102,32,1653)),
        (.61,(13,9,6),(17,24,-9),(-61,78,1622))),
}

LOOSE = [
    [(14,4,1822),(-11,-20,1847),(-48,-54,1860),(-89,-69,1847),(-119,-72,1823),(-141,-75,1792)],
    [(29,7,1816),(65,5,1819),(95,7,1794),(113,-9,1766),(134,-27,1754),(153,-35,1761)],
    [(26,-14,1810),(39,-62,1794),(44,-95,1763),(47,-97,1731),(57,-94,1713),(66,-87,1708)],
    [(-39,-13,1815),(-69,-43,1800),(-101,-52,1774),(-121,-55,1740),(-125,-59,1713),(-121,-58,1692)],
    [(5,19,1812),(-19,36,1835),(-46,44,1838),(-73,47,1819),(-90,48,1797),(-97,48,1775)],
    [(-21,66,1790),(-36,99,1780),(-51,114,1746),(-63,117,1717),(-68,112,1683),(-63,102,1656)],
]

def sample(curve, t):
    v = gate(t) if t < 0 or t > 1 else t
    x = v*(len(curve)-1)
    i = min(len(curve)-2, int(x))
    u = x-i
    a,b,c,d = (curve[max(0,min(len(curve)-1,j))] for j in (i-1,i,i+1,i+2))
    return b + .5*u*((c-a) + u*(2*a-5*b+4*c-d + u*(3*(b-c)+d-a)))


def fibers(label):
    if "loose strand" in label:
        n = int(label.split()[-1])-1
        return 3.6, 2.6, [V(p) for p in LOOSE[n]], n%2+1, True
    family = label.split(" split ")[0]
    section = 0 if label==family else (1 if int(label.split()[-1])<0 else 2)
    width, depth, points, *splits = SWEEP[family]
    path = [V(key) for key in points]
    if section:
        scale, a, b, last = splits[section-1]
        path = [path[0]+V(a)*.13, path[1]+V(a)*.61, path[2]+V(a),
                path[3]+V(a).lerp(V(b),.65), path[4]+V(b), V(last)]
        width *= scale
        depth *= scale**.71
    return width, depth, path, section, False


def frames(points):
    # Parallel transport through the bend, then bias subtly outward
    # toward the scalp normal. Starting on the broad leaf avoids a
    # pole flip at the tucked root or at the tip of a loose strand.
    n = len(points)
    tangent = [(points[min(n-1,i+1)]-points[max(i-1,0)]).normalized() for i in range(n)]
    envelope = []
    for p, t in zip(points, tangent, strict=True):
        radius = V((p.x, p.y-13, .69*(p.z-1693)))
        envelope.append((radius-t*radius.dot(t)).normalized())
    middle = n//2
    result = [None]*n
    result[middle] = envelope[middle]
    for order, step in [(range(middle+1,n),1),(range(middle-1,-1,-1),-1)]:
        for i in order:
            j = i-step
            rotate = tangent[j].rotation_difference(tangent[i])
            normal = rotate @ result[j]
            front = envelope[i]
            if front.dot(normal) > .15:
                normal = normal.lerp(front,.31)
            result[i] = normal.normalized()
    return zip(tangent,result,strict=True)


def winding(mesh, columns):
    # Existing objects use opposite orders on mirrored pieces.
    # Determine which tangent basis keeps their faces outward.
    for face in mesh.polygons:
        pairs = [divmod(i,columns) for i in face.vertices]
        if {i for i,j in pairs}!={0,1} or {j for i,j in pairs}!={0,1}:
            continue
        area = sum(a*d-b*c for (a,b),(c,d) in zip(pairs,pairs[1:]+pairs[:1],strict=True))
        assert abs(area) >= 1
        return 1 if area > 0 else -1
    raise AssertionError("Missing first lock section")


def hair(parts):
    locks = [o for o in parts if o.name.startswith("Hair • ") and "close crown" not in o.name]
    assert len(locks)==48
    for o in locks:
        label=o.name.split(" • ")[-1]
        width, depth, path, section, loose = fibers(label)
        m=o.data
        cols = 12 if loose else 32
        rows = len(m.vertices)//cols
        assert rows*cols==len(m.vertices)
        paint = m.color_attributes["Pigment"]
        direction = winding(m,cols)
        silver = label.startswith("silver part")
        accent = label.startswith("silver underside")
        side = -1 if section==1 else 1
        samples = [sample(path,i/(rows-1)) for i in range(rows)]
        for i,(forward,out) in enumerate(frames(samples)):
            t = i/(rows-1)
            cross = forward.cross(out).normalized()*direction
            center = samples[i]
            taper = (.45+.55*gate(t/.43)) * (1-gate((t-.50)/.51)**1.08)
            thick = (.56+.44*gate(t/.48)) * (1-gate((t-.47)/.54))
            half = width*taper+.17
            rise = depth*thick+.12
            turn = sin(pi*t)**1.3
            for j in range(cols):
                k = i*cols+j
                a = j*2*pi/cols
                w, f = cos(a), sin(a)
                front = gate((f+.08)/.52)
                ridge = g(w,side*(.25-.43*t),.24)
                flute = g(w,side*(.54-.14*t),.11)+.5*g(w,side*(-.48+.053*t),.099)
                raised = (.16*ridge-.113*flute)*front*turn
                x = w*half
                h = f*rise*(1+raised)
                if not loose:
                    h -= rise*.13*turn*w*w
                p = center+cross*x+out*h
                m.vertices[k].co = p*.001
                # Restrained broken highlights across the whole silhouette,
                # and a darker edge under each parting.
                fine = g(w,.71*side-.12*t,.09)
                sheen = g((p.z-1780)/39 + .24*w-.25*ridge,.1,.52)
                breaks = g(t,.54-.12*w+.06*side,.047)
                root = .35+.65*gate(t/.25)
                end = 1-.57*gate((t-.73)/.24)
                under = (.35+.65*front)*root*end
                stroke = (sheen*(.41+.59*ridge) + .16*fine*breaks)*turn
                if silver:
                    c = tint((.097,.133,.20),(.58,.64,.71),under*(.7+.31*ridge))
                    c = tint(c,(.82,.87,.93),(.54*stroke+.14*fine)*under)
                    c *= (.91 if section else 1.)*(1-.34*flute*front)
                else:
                    c = tint((.0037,.0053,.011),(.024,.037,.065),under)
                    c *= (1-.51*flute*front)*(.78 if section else 1.)
                    c = tint(c,(.115,.17,.255),under*(.09*ridge+.33*stroke+.118*fine))
                    if accent:
                        c = tint(c,(.068,.09,.15),.21*under*ridge)
                    if loose:
                        c *= .86
                paint.data[k].color=(*c,1.)
        m.update()
        # A flipped section needs correcting before reduction. Never
        # depend on a double-sided material to hide inverted lighting.
        mid = rows//2
        top = m.vertices[mid*cols+cols//4]
        assert top.normal.dot(top.co*1000-samples[mid])>0, label


def sculpt(path,rig):
    assert not rig.get("portrait_vow")
    assert rig.get("vigil_portrait_v2")
    objects=[o for o in bpy.data.objects if o.type=="MESH"]
    selected={(o.name,o["equip_slot"]):o for o in objects if o.get("asset_set")=="base"
              and o.get("equip_slot") in ("head","hair")}
    def signature(o):
        m=o.data
        return (len(m.vertices),len(m.polygons),len(m.edges),
                tuple(g.name for g in o.vertex_groups),tuple(mat.name for mat in m.materials))
    unchanged={o.name:signature(o) for o in objects}
    poses=sorted(bpy.data.actions.keys())
    rest={b.name:b.matrix_local.copy() for b in rig.data.bones}
    def parts(slot):
        return [o for (n,s),o in selected.items() if s==slot]
    face(parts("head"))
    hair(parts("hair"))
    assert unchanged=={o.name:signature(o) for o in objects}
    assert poses==sorted(bpy.data.actions.keys())
    assert rest=={b.name:b.matrix_local.copy() for b in rig.data.bones}
    for o in selected.values():
        assert all(abs(sum(g.weight for g in v.groups)-1)<.0001 for v in o.data.vertices),o.name
    print("PORTRAIT",len(parts("head")),"facial elements,",len(parts("hair")),"hair elements",flush=True)
    rig["portrait_vow"]=True
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False,check_existing=False)
