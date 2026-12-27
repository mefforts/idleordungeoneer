"""Two stages of the Embervault ironworks.

Run in the editable gallery with Blender 5.1. The hearth shows an iron
bloom and an ingot bed. A suspended, tipping steel crucible pours a
second bar. No overlay or additional material code is needed in the game.
"""
import bpy,bmesh,sys,math
from math import pi,sin,cos,atan2
from pathlib import Path
from mathutils import Vector as V
sys.path.insert(0,str(Path(__file__).resolve().parent))

def linear(h):return V(tuple((int(h[i:i+2],16)/255.)**2.15 for i in (0,2,4)))
palette={k:linear(h) for k,h in {
    'shadow':'1a1928','ash':'45415a','lead':'676777','basalt':'423744','clay':'883c31',
    'edge':'ad8572','silver':'c7c7bb','shell':'414058','red':'ac4534','char':'291c27',
    'green':'376268','iron':'586579','warm':'894435','patina':'77433a','brass':'d78f45',
    'gold':'ffca64','shine':'ffde88','ember':'ff4811','orange':'ff8d19','cream':'ffe69d',
    'fire':'fffbd6','ore':'9f6e58','flake':'dabb93','scar':'c68857','coal':'222135'
}.items()}
def clr(c):return palette[c].copy() if isinstance(c,str) else V(c)
def mix(a,b,t):return clr(a)*(1.-t)+clr(b)*t
def sat(a):return min(1,max(0,a))
def material(name,roughness,metallic,emission=None):
    key='Coalwing • '+name;m=bpy.data.materials.get(key) or bpy.data.materials.new(key)
    m.use_backface_culling=True
    nodes=m.node_tree.nodes;nodes.clear()
    out=nodes.new('ShaderNodeOutputMaterial')
    bs=nodes.new('ShaderNodeBsdfPrincipled')
    ink=nodes.new('ShaderNodeVertexColor');ink.layer_name='Pigment'
    out.location=(340,0);ink.location=(-300,0)
    m.node_tree.links.new(ink.outputs['Color'],bs.inputs['Base Color'])
    m.node_tree.links.new(bs.outputs[0],out.inputs['Surface'])
    bs.inputs['Metallic'].default_value=metallic
    bs.inputs['Roughness'].default_value=roughness
    if emission:
        bs.inputs['Emission Color'].default_value=(*linear(emission),1.)
        bs.inputs['Emission Strength'].default_value=1.
    return m
surfaces={
    'stone':material('Hearthstone',.87,.018),
    'iron':material('Hammered iron',.53,.51),
    'gold':material('Oxidised brass',.36,.69),
    'red':material('Burning scale',.65,.05,'ed3804'),
    'heat':material('Molten iron',.45,.03,'ffad29')
}
def brush(shade,light,k=.72):
    def apply(p,f):
        n=f.normal
        fall=.41+.37*n.z-.13*n.y+.14*n.x
        wear=.12*sin(16*p.x+9*p.z+3*p.y)+.085*sin(28*p.z-5*p.x)
        return mix(shade,light,sat((fall+wear)*k))
    return apply
soot=brush('shadow','ash',.7)
iron=brush('shadow','iron',.87)
coal=brush('shadow','lead',.48)
steel=brush('ash','silver',.78)
gold=brush('patina','shine',.91)
scar=brush('char','scar',.86)
brick=brush('char','clay',.88)
basalt=brush('basalt','lead',.72)

def fit(objs):
    dg=bpy.context.evaluated_depsgraph_get();verts=[]
    for o in objs:
        q=o.evaluated_get(dg);mesh=q.to_mesh()
        verts.extend(q.matrix_local@v.co for v in mesh.vertices)
        q.to_mesh_clear()
    return [V([f(v[i] for v in verts) for i in range(3)]) for f in (min,max)]
def begin(key):
    global root,collection,bounds,pieces
    root=next(o for o in bpy.data.objects if o.get('landmark')==key)
    collection=root.users_collection[0];bpy.context.view_layer.update()
    old=[o for o in root.children if o.type=='MESH']
    bounds=fit(old);pieces=[]
    for o in old:
        mesh=o.data;bpy.data.objects.remove(o,do_unlink=True)
        if not mesh.users:bpy.data.meshes.remove(mesh)
    root['coalwing']=True
def finish():
    bpy.context.view_layer.update()
    mn,mx=fit(pieces);lo,hi=bounds
    for o in pieces:
        for v in o.data.vertices:
            v.co=V(tuple(lo[i]+(v.co[i]-mn[i])*(hi[i]-lo[i])/(mx[i]-mn[i]) for i in range(3)))
        o.data.update()
    bpy.context.view_layer.update()
    box=fit(pieces)
    assert max((p-q).length for p,q in zip(box,bounds))<1.e-5
    print('COALWING',root['landmark'],len(pieces),sum(len(o.data.loop_triangles) for o in pieces),
        'bounds',list(lo),list(hi),flush=True)
    return root
def mesh(name,vs,fs,role,c,detail=False):
    geo=bpy.data.meshes.new(name);geo.from_pydata(vs,[],fs);geo.update()
    bm=bmesh.new();bm.from_mesh(geo)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges),name
    assert all(f.calc_area()>1e-10 for f in bm.faces),name
    bm.to_mesh(geo);bm.free()
    geo.materials.append(surfaces[role])
    ca=geo.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='CORNER')
    for f in geo.polygons:
        for i in f.loop_indices:
            v=geo.vertices[geo.loops[i].vertex_index].co
            pigment=clr(c(v,f) if callable(c) else c)
            if role in ('stone','iron','gold'):
                # Pigments run to umber on the hotter edges, and cool to
                # blue-black along the underside of the iron tooling.
                k=.89+.041*sin(v.x*29-v.y*31+v.z*7)+.053*sin(v.z*23+v.y*24)
                pigment*=k
                warmth=max(0.,1.-abs(v.x)*1.09)*max(0.,1.-abs(v.z-.916)*1.43)
                pigment=mix(pigment,'warm',.31*warmth*max(0.,-f.normal.z+.3))
            ca.data[i].color=(*pigment,1.)
    geo.color_attributes.active_color=ca
    o=bpy.data.objects.new(name,geo);collection.objects.link(o);o.parent=root
    o['coalwing_detail']=bool(detail)
    pieces.append(o)
    return o
def loft(name,rings,role,c,detail=False,closed=False):
    n=len(rings[0]);count=len(rings)
    assert n>=3 and count>1 and all(len(row)==n for row in rings)
    vs=[p for row in rings for p in row];fs=[]
    for j in range(count if closed else count-1):
        for i in range(n):
            k=(i+1)%n;u=j*n;v=((j+1)%count)*n
            fs.append((u+i,u+k,v+k,v+i))
    if not closed:fs.extend((tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))))
    return mesh(name,vs,fs,role,c,detail)
def circle(n,shape=1.,phase=.5):
    def curve(t):return math.copysign(abs(t)**shape,t)
    return [(curve(cos(2*pi*(i+phase)/n)),curve(sin(2*pi*(i+phase)/n))) for i in range(n)]
def vase(name,rows,role,c,n=12,shape=1.,detail=False,closed=False,warp=None):
    rings=[]
    for j,(x,y,z,a,b,*slope) in enumerate(rows):
        row=[]
        for i,(u,v) in enumerate(circle(n,shape)):
            p=V((x+u*a,y+v*b,z+(slope[0]*u if slope else 0)+(slope[1]*v if len(slope)>1 else 0)))
            if warp:p=warp(p,j,i,u,v)
            row.append(p)
        rings.append(row)
    return loft(name,rings,role,c,detail,closed)
def tube(name,pts,r,role,c,n=7,ref=(0,-1,0),shape=1.,detail=False,closed=False):
    pts=list(map(V,pts));normal=V(ref).normalized();rings=[]
    for j,p in enumerate(pts):
        t=(pts[(j+1)%len(pts) if closed else min(j+1,len(pts)-1)]-pts[j-1 if closed else max(j-1,0)]).normalized()
        u=normal-t*normal.dot(t)
        if u.length<.02:u=t.orthogonal()
        u.normalize();v=t.cross(u)
        size=r[j] if isinstance(r,list) else r
        a,b=size if isinstance(size,tuple) else (size,size)
        rings.append([p+u*x*a+v*y*b for x,y in circle(n,shape)])
    return loft(name,rings,role,c,detail,closed)
def slab(name,p,size,role,c,bevel=.025,chip=0.,detail=False,yaw=0.,slope=(0,0),damage=None):
    x,y,z=p;w,d,h=[k*.5 for k in size];b=min(bevel,h*.64,w*.46,d*.46)
    rings=[]
    for j,(k,t) in enumerate([(-h,b),(-h+b,0),(h-b,0),(h,b)]):
        a=w-t;f=d-t;m=min(a*.37,f*.39,b*1.1)
        row=[]
        for i,(u,v) in enumerate([(-a+m,-f),(a-m,-f),(a,-f+m),(a,f-m),(a-m,f),(-a+m,f),(-a,f-m),(-a,-f+m)]):
            if chip:
                u+=chip*sin(i*3.24+z*53+x*5.)
                v+=chip*cos(i*6.18+z*4+y*36.)
            lift=k+u*slope[0]+v*slope[1]+chip*.8*sin(i*6.1+j*1.4)
            p=V((x+u*cos(yaw)-v*sin(yaw),y+u*sin(yaw)+v*cos(yaw),z+lift))
            if damage:p+=V(damage.get((j,i),(0,0,0)))
            row.append(p)
        rings.append(row)
    return loft(name,rings,role,c,detail)
def plate(name,poly,y,d,role,c,bevel=.08,detail=False):
    # Points lie in the XZ plane. The visible edge is a fitted bevel.
    a=sum(x for x,z in poly)/len(poly);b=sum(z for x,z in poly)/len(poly)
    rings=[]
    for k,t in ((0,bevel),(.22,0),(.83,0),(1.,bevel)):
        rings.append([(x+(a-x)*t,y+d*k,z+(b-z)*t) for x,z in poly])
    return loft(name,rings,role,c,detail)
def pin(name,p,r=.036,n=6,c=gold,detail=True):
    x,y,z=p
    tube(name,[(x,y+r*.89,z),(x,y-r*.27,z),(x,y-r*.57,z)],
        [r*.94,r,r*.73],'gold',c,n,(0,0,1),detail=detail)
def wheel(center,r,angle=0.):
    p=V(center);F=V((sin(angle),-cos(angle),0));R=V((cos(angle),sin(angle),0));Z=V((0,0,1))
    def at(t,size=1.,d=0.):return p+(R*cos(t)+Z*sin(t))*size*r+F*d
    tube('Regulator • back spindle',[p+F*k for k in (-.29,-.083,-.071,.03,.057)],
         [.05,.059,.093,.095,.071],'iron',iron,10,Z)
    tube('Regulator • brass wheel',[at(t*2*pi/22) for t in range(22)],.033,'gold',gold,7,F,closed=True)
    for j in range(5):
        t=2*pi*j/5+.4
        tube('Regulator • swept spoke',[at(t+.31,.21),at(t+.14,.65),at(t,1.)],
            [(.025,.041),(.014,.023),(.019,.031)],'gold',scar,6,F)
    tube('Regulator • locknut',[p+F*k for k in (.051,.091)],.051,'gold','gold',6,Z)
    tube('Regulator • crank',[at(.4,.96,d) for d in (0,.068,.088,.139,.158)],
            [.022,.026,.041,.039,.023],'iron',steel,7,Z)
def ashbird(x,y,z,r):
    # A cast bird with a hooked bill and stepped primaries echoes the foundry gate.
    def piece(name,poly,layer,role,c,detail=False):
        plate(name,[(x+a*r,z+b*r) for a,b in poly],y+layer*r,.133*r,role,c,.112,detail)
    for s in (-1,1):
        piece('Ashbird • swept wing',[(s*a,b) for a,b in
            ((.01,.064),(.318,.199),(.973,.557),(.784,.16),(.498,.042),(.59,-.066),(.286,-.16),(.115,-.021))],0,'gold',gold)
        piece('Ashbird • primaries',[(s*a,b) for a,b in
            ((.224,.035),(.347,.128),(.79,.402),(.659,.248),(.356,.055))],-.039,'iron','patina',True)
    piece('Ashbird • heart',[(-.199,.125),(-.017,.369),(.16,.17),(.247,.136),(.119,.069),(.03,-.33)],-.065,'gold',gold)
    piece('Ashbird • iron breast',[(-.087,.09),(-.015,.245),(.062,.088),(.017,-.146)],-.103,'iron','green')
def bed(x,y,z,w):
    # Signed, tapered ingot bed. The hot metal sits inside four actual lips.
    slab('Ingot bed • sandstone',(x,y,z),(w,.388,.104),'stone',basalt,.024,.009)
    for s in (-1,1):
        slab('Ingot bed • long edge',(x,y+s*.145,z+.069),(w,.058,.104),'iron',iron,.012)
        slab('Ingot bed • end cheek',(x+s*(w*.5-.054),y,z+.081),(.106,.291,.13),'iron',steel,.018)
    slab('Bloom • orange scale',(x,y,z+.072),(w-.139,.244,.083),'red','orange',.021)
    slab('Bloom • molten center',(x+.02,y,z+.112),(w-.327,.166,.024),'heat','cream',.007)
    for s in (-1,1):
        tube('Bloom • crust on cooling iron',[(x+w*.34*s,y+.071,z+.113),
            (x+w*.294*s,y+.023,z+.121),(x+w*.269*s,y+.017,z+.119)],
             [.018,.015,.004],'red','ember',5,(0,0,1),detail=True)
def ore(x,y,z,r,i=0):
    vase('Clinker • ore fragment',[(x,y,z-r*.36,r*.76,r*.58),(x-.013,y,z+r*.14,r,r*.74),
        (x+.012,y+.013,z+r*.66,r*.63,r*.51),(x-.01,y,z+r*.95,r*.34,r*.21)],
        'stone',coal if i%3 else scar,5,.76,detail=True,
        warp=lambda p,k,j,a,b:p+V((r*.113*sin(i+k),r*.117*cos(j+2*k),r*.135*sin(k+i*7+j))))

def dial(p,r):
    # The pointer stops a shade short of the red sector.
    x,y,z=p
    tube('Gauge • thick hood',[(x,y+k,z) for k in (.151,.083,.037,.016)],
         [r*.68,r*.97,r*1.015,r*.957],'gold',scar,16,(0,0,1))
    tube('Gauge • glass face',[(x,y+.054,z),(x,y-.008,z)],r*.918,'iron','green',16,(0,0,1))
    tube('Gauge • gilt rim',[(x+r*.94*cos(t*pi/9),y,z+r*.94*sin(t*pi/9)) for t in range(18)],
         .014,'gold',gold,5,detail=True,closed=True)
    def tick(t,k,d):return (x+r*k*cos(t),y-d,z+r*k*sin(t))
    for j in range(11):
        t=3.85-.459*j
        tube('Gauge • index',[tick(t,.604 if j%2==0 else .721,.011),tick(t,.831,.011)],
             .008,'gold','gold' if j<8 else 'red',4,detail=True)
    tube('Gauge • needle',[tick(.73,-.27,.021),tick(.73,.07,.021),tick(.73,.715,.021)],
          [.013,.022,.006],'gold','shine',5)
    pin('Gauge • pivot',(x,y-.037,z),.028)
def plumage():
    # A folded ashbird clasps the keystone. Hinge details follow the
    # downturned tips, and a second layer throws shadow between the feathers.
    for s in (-1,1):
        def wing(name,points,depth,c):
            return plate(name,[(s*x,z) for x,z in points],depth,.072,'gold',c,.14,True)
        wing('Ashbird • outer pinion',[(.092,1.855),(.243,1.919),(.547,2.113),
             (.754,2.218),(.651,2.029),(.523,1.942),(.356,1.866),(.173,1.822)],-.677,scar)
        wing('Ashbird • middle pinion',[(.156,1.812),(.343,1.898),(.539,1.925),(.678,1.923),
             (.546,1.804),(.257,1.761)],-.682,gold)
        wing('Ashbird • inner pinion',[(.126,1.802),(.185,1.814),(.425,1.754),
             (.291,1.676),(.176,1.725)],-.693,scar)
        tube('Ashbird • primary shaft',[(s*.211,-.725,1.904),(s*.454,-.721,2.032),(s*.71,-.687,2.174)],
             [.023,.017,.007],'gold','gold',5,detail=True)
        pin('Ashbird • breast feather',(s*.148,-.738,1.854),.035)
    plate('Ashbird • beak',[(-.092,1.92),(-.004,2.032),(.06,1.941),(.149,1.87),
           (.081,1.882),(.023,1.824)],-.792,.089,'gold',gold,.117,True)
    pin('Ashbird • eye',(-.009,-.796,1.94),.021,c='gold')
    plate('Ashbird • breast',[(-.089,1.817),(.002,1.879),(.088,1.802),
           (.004,1.64)],-.764,.09,'gold',scar,.18,True)
    plate('Ashbird • inlaid breast',[(-.046,1.79),(0,1.83),(.042,1.80),
           (.006,1.712)],-.782,.039,'iron','green',.21,True)
def fittings(hood,level):
    # Ribs and folded seams follow the actual creased surface. Laps
    # project forward from each course and tuck into the one above.
    rows=[p.co.copy() for p in hood.data.vertices];n=16
    def raised(j,k,extra):
        p=rows[k*n+j%n]
        x,y=circle(16,.87)[j%n]
        return p+V((extra*x,extra*y,extra*.49))
    for j in [1,4,6,8,9,11,12,14,15]:
        line=[raised(j,k,.009 if k not in (0,3) else .001) for k in range(4)]
        tube('Hood • fitted seam',line,[(.016,.022),(.021,.034),(.016,.021),(.009,.017)],
             'gold' if j in (8,11,14) else 'iron',scar if j in (8,11,14) else iron,
             5,(line[0].x,line[0].y-.18,0),detail=True)
    for j in [8,10,12,14]:
        ring=[]
        for k in range(4):
            p,q=raised(j,k,.019),raised(j+1,k,.019)
            a,b=p.lerp(q,.076),p.lerp(q,.93)
            u,v=circle(n,.87)[j]
            inset=V((u,v,.52))*.031
            ring.append([a,b,b-inset,a-inset])
        loft('Hood • raised sheet',ring,'iron',brush('shadow','iron',.8 if (level+j//2)%2 else .48),True)
        p,q=raised(j,1,.014),raised(j+1,1,.014)
        pin('Hood • rivet',p.lerp(q,.42),.026)
    if level==2:
        # A fitted copper butterfly holding the fractured sheet edge.
        p,q=raised(13,1,.018),raised(14,1,.018)
        tube('Cowl • brass dog',[p.lerp(q,.07),p.lerp(q,.34),p.lerp(q,.67)],
             [(.016,.037),(.017,.022),(.018,.034)],'gold',gold,6,shape=.47,detail=True)

def ribs():
    for s in (-1,1):
        # Staggered fish plates protect the shell by each elbow.
        plate('Hood • cheek plate',[(s*.623,1.632),(s*.748,1.977),(s*.906,1.752),
            (s*.998,1.554),(s*.832,1.465)],-.535,.151,'iron',iron,.16,True)
        pin('Hood • iron dog',(s*.806,-.55,1.685),.042)
        pin('Hood • iron dog',(s*.864,-.55,1.567),.03)
    # A row of curved shoulder guards follows the chimney rake.
    for i in range(9):
        t=2*pi*(i+.15)/9
        x,y=cos(t),sin(t)
        pts=[(-.359+x*.326,.23+y*.319,2.496),(-.399+x*.282,.244+y*.277,2.671),
             (-.426+x*.267,.269+y*.251,2.834),(-.464+x*.282,.272+y*.258,3.105-.022*x)]
        tube('Flue • plate seam',pts,[(.022,.026),(.014,.019),(.013,.02),(.016,.025)],
             'iron',iron if i%3 else soot,5,(x,y,0),detail=True)
    vase('Flue • scalloped lip',[(-.461,.26,3.162,.289,.268,-.061),
        (-.468,.272,3.189,.31,.291,-.061),(-.468,.277,3.234,.29,.26,-.061),
        (-.468,.277,3.228,.241,.216,-.061)],'gold',scar,16,.91,closed=True,
        warp=lambda p,k,j,u,v:p+V((0,0,-.064 if j in (9,10) else 0)))
    dial((-.981,-.596,1.364),.197)
    tube('Gauge • steam line',[(-.864,-.131,1.408),(-1.098,-.207,1.409),(-1.162,-.229,1.288),
         (-1.14,-.127,1.048)],.041,'gold',scar,7,detail=True)
    # Exhaust collar with small offsets marking a replacement elbow.
    for a,b in [((.708,-.024,2.436),(.775,-.015,2.481)),((1.025,-.015,2.43),(1.068,-.017,2.359))]:
        tube('Blast line • splice',[a,b],.121,'gold',gold,8,detail=True)
    for z in (1.562,1.731,1.933):
        vase('Blast line • stack seam',[(1.093,-.015,z,.11,.11),(1.093,-.015,z+.031,.112,.112)],
             'iron',steel,8,detail=True)
def hot_bath():
    # The inner wall and solidifying crust remain visible from above.
    # Floating charcoal and brighter seams cross the free molten surface.
    for j in range(11):
        a=(j+.1)*pi/11;b=(j+.91)*pi/11
        rings=[]
        for t in (a,(a+b)/2,b):
            rings.append([(.589*cos(t)*r,.009+.437*sin(t)*r,1.628+z*(.242+.31*sin(t))) for r,z in
                ((.91,0),(.993,0),(1.026,.86),(.969,.96),(.921,.73))])
        loft('Lining • kiln brick '+str(j),rings,'stone',brick if j%3 else scar,True)
    vase('Bath • inner glow',[(0,.039,1.59,.559,.416),(0,.043,1.658,.55,.404),
        (0,.043,1.684,.512,.369),(0,.04,1.622,.495,.349)],'red','ember',20,.95,closed=True)
    for j,(x,y,r) in enumerate([(-.342,.183,.094),(-.194,.247,.064),(.249,.248,.092),(.376,.128,.051),
                (-.394,.119,.061),(.441,-.013,.083),(.339,-.112,.031),(-.266,-.187,.054)]):
        ore(x,y,1.649,r,j)
    for j,(x,y,a,b,u,v,c) in enumerate([
        (-.106,-.003,.332,.181,.24,2.56,'red'),(.113,.002,.272,.166,3.36,5.791,'red'),
        (.057,-.137,.248,.129,.029,2.61,'heat'),(-.073,.134,.221,.119,3.176,6.173,'heat')]):
        path=[(x+a*cos(u+(v-u)*i/10),y+b*sin(u+(v-u)*i/10),1.653+.005*sin(i)) for i in range(11)]
        tube('Bath • drifting scale',path,[.006,.012,.018,.026,.023,.031,.025,.021,.017,.011,.006],c,
             'ember' if c=='red' else 'fire',5,(0,0,1),detail=True)
    for s in (-1,1):
        tube('Pour • splash',[(.011,-.614,.414),(s*.101,-.639,.477),
             (s*.138,-.661,.469),(s*.188,-.652,.418)],[(.029,.05),(.022,.026),(.017,.017),(.017,.029)],
             'heat','orange',6,detail=True)
        tube('Pour • crust on lip',[(s*.244,-.46,1.727),(s*.196,-.571,1.652),
             (s*.158,-.656,1.569),(s*.125,-.71,1.513)],
             [(.027,.031),(.026,.027),(.019,.027),(.016,.021)],'gold',gold,6,detail=True)
    # Narrow crack descending from a repaired refractory slot.
    for j in range(6):
        t=(j+.5)*pi/6+pi
        if abs(cos(t))<.22:continue
        pts=[(.683*cos(t),.045+.482*sin(t),1.59+.18*sin(t)),
             (.677*cos(t),.071+.48*sin(t),1.414+.135*sin(t)),
             (.643*cos(t),.125+.459*sin(t),1.207+.09*sin(t))]
        tube('Ladle • strap',pts,[(.021,.047),(.02,.044),(.014,.027)],
            'gold',scar if j%2 else gold,6,(cos(t),sin(t),0),.58,detail=True)
        pin('Ladle • repair fastener',V(pts[1])+V((0,-.026,0)),.027)
def casting_trim():
    for s in (-1,1):
        x=.841*s
        slab('Pedestal • shoe',(x,.101,.38),(.456,.895,.083),'iron',iron,.017,.003,detail=True)
        slab('Pedestal • clasp',(x,-.314,.478),(.197,.057,.239),'gold',scar,.014,.003,detail=True)
        for j in (-1,1):pin('Pedestal • anchor bolt',(x+j*.043,-.363,.501),.029)
        for z,y in ((.881,-.093),(1.176,-.003)):
            slab('Pedestal • crossband',(x,y,z),(.241,.228,.079),'gold',gold,.016,.002,detail=True)
        slab('Pedestal • mitre brace',(x,-.134,.164),(.454,.589,.073),'iron',soot,.019,.005,detail=True)
        slab('Sill • corner cap',(x,-.781,.141),(.333,.124,.171),'iron',iron,.02,.004,detail=False)
        pin('Sill • fore lock',(x,-.842,.136),.039,detail=False)
    dial((-.834,-.228,1.448),.172)
    tube('Gauge • elbow',[(-.954,-.103,1.465),(-1.022,-.026,1.44),(-.995,-.103,1.271),(-.842,-.063,1.226)],
         .04,'gold',scar,6,detail=True)
    for x,y,z in ((-.879,.285,2.411),(-.812,.331,2.513)):
        tube('Hammer • overwrap',[(x-.016,y,z-.028),(x+.022,y,z+.027)],.127,'gold',scar,8,detail=True)
    for i in range(4):
        a=(i+.5)*pi/2
        pin('Counterweight • fastening',(-.517+.131*cos(a),.181,2.574+.132*sin(a)),.019)
    for x in (.731,.966):
        slab('Handle • cap',(x,.252,2.43),(.044,.212,.163),'gold',gold,.014,.0,detail=True)
    for i in range(3):
        z=1.836+i*.096
        vase('Handle • binding',[(.917,.215,z,.087,.087),(.917,.216,z+.043,.087,.087)],
             'gold',scar,8,.77,detail=True)

def scarring():
    # The forward face of each cut is flat, with a bright edge on the
    # upper side of the break and blue-black stone exposed beneath.
    def breakline(name,line):
        tube(name+' • crack',line,[(.012,.013) if i and i<len(line)-1 else (.011,.006)
             for i in range(len(line))],'stone','shadow',5,detail=True)
        tube(name+' • lip',[(x+.009,y+.002,z+.008) for x,y,z in line],
             .008,'stone','edge',5,detail=True)
    breakline('Sill',[(-.957,-.922,.229),(-.91,-.932,.185),(-.938,-.93,.137),(-.896,-.897,.103)])
    breakline('Skewback',[(.768,-.623,1.224),(.71,-.624,1.273),(.718,-.628,1.317),(.647,-.627,1.363)])
    breakline('Arch',[(-.631,-.626,1.529),(-.59,-.625,1.536),(-.563,-.622,1.497),(-.503,-.624,1.501)])
    for i in (-1,1):
        # Short drop bolts fasten the trough to a notched heel.
        slab('Sill • iron heel',(i*.683,-.815,.183),(.113,.28,.207),'iron',iron,.023,detail=True)
        pin('Sill • heel bolt',(i*.683,-.961,.203),.033)
        tube('Screen • retaining lever',[(i*.438,-.542,.71),(i*.509,-.529,.747),(i*.61,-.529,.795)],
             [.023,.036,.017],'gold',gold,6,detail=True)
    for j,(x,y,z) in enumerate([(-.292,-.409,.804),(.246,-.401,.748),(.126,-.118,.827)]):
        # Twisted tongues rising from the bed of charcoal.
        vase('Bloom • lick',[(x,y,z-.134,.074,.052),(x+.014,y,z-.052,.088,.073),
            (x-.035,y,z+.026,.054,.045),(x-.058,y+.013,z+.099,.029,.026),
            (x-.014,y+.027,z+.161,.008,.007)],'red' if j!=2 else 'heat',
            'orange' if j==1 else 'ember',7,.89,True)
    # The last two tiles were replaced with shorter, darker bricks.
    for i in range(3):
        for j in range(3):
            slab('Hearth • rear fire tile',(.301*(i-1)+.048*(j%2),.246,.847+.206*j),
                 (.294,.079,.199),'red','ember' if (i+j)%2 else 'orange',.021,.004,True)

def bloomery():
    ribs();plumage();scarring()
    # Split pier and the three sloping foundation flags. A cool iron bar
    # lies beside the open mould on the right.
    slab('Sill • dark seam',(.0,.005,.092),(2.393,1.8,.164),'stone',soot,.032,.012)
    for i,(x,w,z) in enumerate([(-.841,.705,.148),(-.098,.768,.17),(.747,.886,.164)]):
        slab('Sill • cracked flag',(x,.013,z),(w,1.88,.159),'stone',basalt,.034,.014,
            slope=(.02 if i==1 else -.019,.013),damage={(3,0):(.047,.032,-.019),(2,1):(-.053,.049,-.019)})
    for s in (-1,1):
        slab('Pier • basalt boot',(s*.788,-.146,.319),(.588,.919,.226),'stone',basalt,.038,.016)
        slab('Pier • iron dampcourse',(s*.788,-.159,.457),(.547,.858,.117),'iron',iron,.018,.008)
        for i in range(3):
            slab('Pier • scarred red ashlar',(s*(.748-.007*i),-.173,.57+i*.165),
                (.397+.018*sin(i*41),.698,.161),'stone',brick if i!=1 else scar,.021,.009,
                damage={(3,1):(-.052,.049,-.029),(2,0):(.049,.021,-.032)})
        slab('Pier • black cap',(s*.734,-.19,1.013),(.446,.722,.105),'iron',iron,.016,.004)
        for i in range(3):
            slab('Firebox • side header',(s*.772,.547,.493+i*.42),(.371,.733,.418),
                 'stone',brush('char','clay' if i%2 else 'edge',.42),.031,.012)
        for i in (0,1):
            slab('Pier • strap',(s*.759,-.534,.508+.26*i),(.413,.067,.051),'gold',scar,.012,.004,detail=True)
            for u in (-.138,.138):pin('Pier • dog',(s*.759+u,-.568,.508+.26*i),.024)
    # The old upper stones vary in width and the repair clamps line up
    # with their actual joints. The arch has a clear open intrados.
    slab('Firebox • rear mass',(0,.627,.974),(1.37,.465,1.415),'stone',soot,.038,.009)
    slab('Firebox • hot cavity',(0,.333,.966),(1.142,.133,1.22),'red','ember',.054)
    slab('Firebox • coals',(0,-.072,.428),(1.167,.802,.337),'red','orange',.055)
    slab('Firebox • deepest scale',(0,-.141,.59),(1.003,.812,.057),'heat','cream',.019)
    for j in range(6):
        x=-.45+j*.18;y=-.222+.093*cos(7*j);h=[.31,.49,.672,.392,.503,.28][j]
        vase('Bloom • arcing tongues',[(x,y,.595,.136,.117),(x+.024,y,.71,.132,.102),
            (x-.037,y,.63+h*.626,.082,.057),(x+.049*cos(j),y+.013,.644+h*.84,.048,.039),(x+.086*sin(j+1),y+.017,.64+h,.009,.012)],
            'red' if j in (0,5) else 'heat','orange' if j in (0,2,5) else 'cream',7,.83)
    for i in range(9):ore(-.423+.104*i,-.394-.031*(i%3),.593+.027*(i%2),.083+.024*abs(sin(i*8)),i)
    cuts=[0,.24,.517,.825,1.063,1.38,1.76,2.057,2.329,2.61,2.891,pi]
    for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
        angles=[a+.007,(a+b)/2,b-.007];r=.879+.031*sin(j*17);k=j==5
        arch=[]
        for t in angles:
            line=[]
            for u,v in [(0,.03),(.043,0),(.918,0),(1.,.062),(1.,.953),(.977,1.),(.095,1.),(0,.926)]:
                rr=.556-(.086 if k else 0.)+u*(r-.556+(.177 if k else 0.))
                line.append((rr*cos(t),-.614-(.058 if k else 0.)+.876*v+.014*sin(7*j+v*4),1.035+rr*sin(t)*.925))
            arch.append(line)
        loft('Arch • dropped key' if k else 'Arch • wedge '+str(j+1),arch,'stone',
            brush('basalt','edge' if k else ('clay' if j%3 else 'ore'),.9))
        if j in (1,3,7,9):
            t=a+.004
            p=V((.735*cos(t),-.629,1.035+.68*sin(t)))
            step=V((-.094*sin(t),.0,.087*cos(t)))
            tube('Arch • repair clamp',[p-step,p+step],(.024,.028),'gold',gold,6,shape=.41,detail=True)
            for s in (-1,1):pin('Arch • clamp stud',p+step*s+V((0,-.027,0)),.021)
    tube('Arch • angled lining',[(.556*cos(t*pi/19),-.608,1.039+.507*sin(t*pi/19)) for t in range(20)],
        (.033,.042),'gold',scar,6,shape=.49)
    # An upright iron screen is open in the middle for the bloom channel.
    for s in (-1,1):
        for i in range(3):
            x=s*(.228+.113*i)
            tube('Screen • tapered tine',[(x,-.484,.405),(x,-.51,.577),(x,-.535,.796+.042*i),(x,-.554,.868+.036*i)],
                [.036,.039,.031,.013],'iron',iron,6,shape=.58)
        tube('Screen • forged sill',[(s*.139,-.577,.675),(s*.516,-.577,.675)],(.032,.046),'iron',iron,7,shape=.55)
        pin('Screen • hinge pin',(s*.431,-.611,.675),.035)
    bed(-.087,-.822,.296,1.159)
    channel=[(0,-.361,.612),(-.006,-.489,.617),(-.021,-.615,.581),(-.042,-.674,.533),(-.056,-.728,.436),(-.06,-.79,.406)]
    tube('Bloom • feeding the mould',channel,[(.137,.062),(.122,.062),(.098,.044),
        (.078,.06),(.069,.039),(.078,.051)],'red','orange',9,(1,0,0),.74)
    tube('Bloom • liquid ribbon',[(x,y-.025,z+.019) for x,y,z in channel],
        [(.074,.046),(.063,.05),(.046,.047),(.039,.048),(.035,.035),(.063,.031)],'heat','cream',8,(1,0,0),.69)
    for i in range(2):
        slab('Finished iron bar',(.805,-.747,.306+i*.12),(.49,.218,.124),
            'iron',steel,.03,yaw=-.23+i*.128)
    for i in range(5):ore(-.992+.124*(i%3),-.826+.105*(i//3),.296+.082*(i//3),.104,i)
    # Overlapping sheet courses leave an off-center throat for the tall
    # flue. The ashbird is a fitted cast crest over the dropped keystone.
    for i,(x0,y0,z0,a0,b0,x1,y1,z1,a1,b1) in enumerate([
        (0,.107,1.43,1.017,.677,-.074,.136,1.982,.757,.557),
        (-.054,.126,1.839,.875,.614,-.149,.216,2.249,.568,.434),
        (-.139,.203,2.103,.676,.551,-.288,.257,2.431,.414,.352)]):
        def roof(p,k,j,u,v):
            front=max(0,-v);p.z+=front*(1-abs(u))*(.482,.43,.15,.072)[k]/(i+1)
            p.y-=front*(1-abs(u))*.123/(i+1)
            return p
        hood=vase('Hood • folded mantle '+str(i),[(x0,y0,z0,a0,b0),(x0,y0,z0+.06,a0*1.023,b0*1.023),
            (x1+.028,y1-.017,z1-.046,a1+.054,b1+.039),(x1,y1,z1,a1,b1)],
            'iron',iron if i!=1 else soot,16,.57,warp=roof)
        fittings(hood,i)
        vase('Hood • bound edge',[(x0,y0,z0+.012,a0*1.013,b0*1.013),
            (x0,y0,z0+.053,a0*1.031,b0*1.031)],'gold',gold if i==0 else scar,16,.57,warp=roof)
    ashbird(0,-.721,1.854,.573)
    for s in (-1,1):
        tube('Hood • hammered fold',[(s*.879,-.42,1.58),(s*.613,-.369,1.934),
           (s*.469-.116,-.246,2.131),(s*.266-.241,-.071,2.342)],
           [(.024,.045),(.027,.051),(.018,.031),(.025,.042)],'gold',scar,6,shape=.58)
    # The leaning flue has a hollow top and a broken rolled rim.
    vase('Flue • hollow bent stack',[
        (-.317,.202,2.225,.357,.327),(-.356,.215,2.55,.296,.286),
        (-.44,.269,2.906,.246,.235),(-.468,.277,3.202,.294,.257,-.058),
        (-.468,.277,3.21,.218,.194,-.058),(-.441,.273,2.883,.184,.164),(-.373,.203,2.255,.271,.239)],
        'iron',soot,16,.91,closed=True,
        warp=lambda p,k,j,u,v:p+V((0,0,-.073 if k in (3,4) and j in (9,10) else 0)))
    vase('Flue • soot well',[(-.421,.247,2.847,.224,.214),(-.421,.247,2.878,.218,.213)],'stone','shadow',12)
    for i,(x,y,z,r) in enumerate([(-.349,.227,2.479,.338),(-.396,.25,2.749,.295),(-.465,.277,3.082,.306)]):
        vase('Flue • clinched band',[(x,y,z-.042,r-.021,r-.025,-.018),(x,y,z-.027,r,r-.006,-.018),
             (x,y,z+.029,r,r-.006,-.018),(x,y,z+.042,r-.026,r-.03,-.018)],'gold',scar if i==1 else gold,12,.89,closed=True)
        for u in (-.51,.16,.68):
            pin('Flue • fastening',(x+u*r,y-r*math.sqrt(1-u*u),z),.026)
    # The right branch of the duct clears the shell in silhouette.
    pipe=[(.904,-.041,.415),(1.046,-.035,.491),(1.093,-.02,.633),(1.093,-.011,2.241),
        (1.048,-.016,2.421),(.952,-.013,2.48),(.771,-.015,2.474),(.677,-.026,2.385),(.606,-.042,2.126)]
    tube('Blast line • return',pipe,.094,'iron',iron,10)
    tube('Blast line • sunward lip',[(x-.014,y-.082,z) for x,y,z in pipe],.016,'gold',scar,5,detail=True)
    for z in (.731,1.162,2.113):
        vase('Blast line • coupling',[(1.093,-.012,z+k,r,r) for k,r in [(-.066,.109),(-.048,.132),(.051,.132),(.064,.109)]],
            'gold',gold,10)
        pin('Blast line • grub screw',(1.093,-.148,z),.026)
    wheel((.982,-.508,1.274),.285,.219)
    tube('Blast line • pressure tap',[(1.093,-.035,1.241),(1.067,-.216,1.259),(.989,-.393,1.269)],.082,'iron',soot,8,(0,0,1))
    # The smaller vent is strapped to the left shoulder of the hearth.
    tube('Jet • lower elbow',[(-.694,-.011,.567),(-1.067,-.012,.567),(-1.146,-.044,.714),
        (-1.141,-.051,1.459),(-1.031,-.081,1.602),(-.799,-.076,1.693)],.102,'iron',iron,9)
    for z in (.868,1.283):
        vase('Jet • lower cuff',[(-1.139,-.052,z-.039,.14,.14),(-1.139,-.052,z+.049,.14,.14)],'gold',gold,9)
    # Cold back with an alternating bond and a vented inspection plate.
    for i in range(4):
        slab('Rear • clinker course',(.018*(i%2),.822,.412+i*.319),(1.631,.193,.32),'stone',
             brick if i%2 else basalt,.027,.012)
    slab('Rear • inspection lid',(-.177,.926,.974),(.87,.057,.829),'iron',iron,.025)
    for i in range(4):slab('Rear • louvre',(-.182,.971,.732+i*.151),(.69,.111,.069),'iron',soot,.015,detail=i!=2)

def crucible():
    casting_trim();hot_bath()
    # A single cast steel blank remains in the open die. The pot hangs
    # well clear of the bed, held only at its two trunnions.
    slab('Casting floor • cut basalt',(0,0,.103),(2.162,1.62,.2),'stone',basalt,.036,.008,
         damage={(3,0):(.073,.049,-.024),(2,1):(-.033,.054,-.044)})
    slab('Casting floor • iron table',(0,.209,.277),(1.961,1.072,.221),'iron',iron,.036,.008)
    slab('Casting floor • soot trough',(0,.164,.386),(1.385,.966,.122),'stone',soot,.018)
    for i in range(5):
        x=.221*(i-2)
        slab('Casting floor • rack',(x,.164,.449),(.11,.86,.111),'iron',iron,.016,.003,detail=True)
    bed(.014,-.594,.268,1.256)
    for i in range(3):
        slab('Finished steel bar',(-.769,-.488,.257+.089*i),(.229,.54,.108),'iron',steel,.018,.002,yaw=-.141+i*.138)
    for i in range(5):ore(.712+.131*(i%3),-.676+.144*(i//3),.282+.071*(i//3),.108,i+4)
    for s in (-1,1):
        x=.844*s
        slab('Bearings • fractured plinth',(x,.117,.458),(.463,.876,.375),'stone',basalt,.048,.014,
            damage={(3,1):(-.067,.043,-.062)})
        slab('Bearings • footplate',(x,.124,.656),(.427,.823,.158),'iron',iron,.033)
        for j in (-1,1):
            tube('Bearings • splayed leg',[(x,.106+j*.265,.597),(x,.107+j*.197,.896),
               (x,.101+j*.087,1.227),(x,.094+j*.046,1.531)],
                [(.121,.127),(.108,.084),(.089,.071),(.088,.084)],'iron',iron,8,shape=.4)
            tube('Bearings • wear plate',[(x,.114+j*.241,.721),(x,.114+j*.197,.839)],
                (.133,.108),'gold',scar,7,shape=.51)
        tube('Bearings • central axle',[(s*.487,.087,1.427),(s*.783,.087,1.427),(s*1.03,.087,1.427)],
            [.122,.131,.107],'iron',soot,10)
        tube('Bearings • cast trunnion',[(s*.731,.087,1.427),(s*.768,.087,1.427),
             (s*.928,.087,1.427),(s*.983,.087,1.427)],[.182,.226,.226,.146],'gold',gold,11)
        slab('Bearings • brace',(x,.029,1.428),(.276,.415,.257),'iron',soot,.047)
        for j in (-1,1):pin('Bearings • keeper',(x+.069*j,-.186,1.441),.036)
    # Tilt the lip around the trunnions. The near lip forms the spout.
    # Both sides of the vessel have actual thickness and a dark lining.
    def lip(p,k,j,u,v):
        weight=max(0,-v)**21
        p.y-=weight*.134
        p.z-=weight*.094
        return p
    vase('Ladle • belly',[(0,.249,.824,.296,.208),(0,.228,.898,.423,.293),
        (0,.173,1.053,.576,.408,0,.047),(0,.119,1.307,.661,.461,0,.128),
        (0,.037,1.715,.704,.509,0,.26),(0,.012,1.983,.706,.533,0,.312),
        (0,.012,1.988,.608,.451,0,.308),(0,.071,1.594,.553,.393,0,.236),
        (0,.174,1.237,.428,.306,0,.088),(0,.237,.985,.291,.189)],
        'iron',brush('char','iron',.96),24,.95,warp=lambda p,k,j,u,v:lip(p,k,j,u,v) if k in (5,6) else p)
    vase('Ladle • inner surface',[(0,.059,1.476,.522,.383),(0,.026,1.62,.614,.441),
        (0,.026,1.649,.516,.386)],'heat','cream',18,.947)
    for i,(z,y,a,b,rise) in enumerate([(1.,.183,.567,.381,.065),(1.766,.027,.717,.535,.28),(1.974,.016,.739,.572,.312)]):
        vase('Ladle • shrink band',[(0,y,z+k,a+t,b+t,.0,rise) for k,t in
            ((-.061,-.028),(-.039,.013),(.027,.013),(.046,-.031))],
            'gold',gold if i!=1 else scar,18,.95,closed=True,warp=lip if i==2 else None)
        for j in range(8):
            t=(j+.5)*2*pi/8
            if sin(t)>.0 or abs(cos(t))<.19:continue
            pin('Ladle • closure',(a*cos(t),y+b*sin(t)-.018,z+rise*sin(t)),.033,detail=True)
    for side in (-1,1):
        # Fitted patches are held by the same hammered dogs as the hearth.
        tube('Ladle • side repair',[(side*.326,-.159,.944),(side*.381,-.239,1.052),
            (side*.403,-.283,1.161),(side*.422,-.342,1.249)],
            [(.012,.047),(.019,.082),(.019,.074),(.013,.044)],'gold',scar,6,shape=.53,detail=True)
        for j in range(2):pin('Ladle • dog',(side*(.386+.032*j),-.286-.052*j,1.093+.126*j),.021)
    # A clay lip channels the steel over the rim. The free stream narrows
    # and twists, then spreads along the length of a single ingot.
    for side in (-1,1):
        tube('Lip • refractory cheek',[(side*.19,-.412,1.688),(side*.153,-.586,1.61),
            (side*.119,-.681,1.517)],[(.061,.059),(.066,.069),(.048,.054)],
             'stone',brick,8,(1,0,0),.48)
    line=[(0,-.261,1.63),(.008,-.438,1.639),(.003,-.573,1.582),
        (-.018,-.643,1.504),(-.011,-.671,1.416),(.012,-.681,1.309),
        (.039,-.676,1.097),(.021,-.651,.895),(.032,-.653,.669),
        (.025,-.642,.489),(.009,-.63,.401),(.02,-.61,.381)]
    shape=[(.188,.048),(.175,.074),(.147,.052),(.118,.084),(.099,.076),(.096,.064),
           (.069,.061),(.063,.053),(.069,.046),(.072,.051),(.094,.082),(.226,.052)]
    tube('Pour • red skin of steel',line,shape,'red','orange',11,(1,0,0),.85)
    tube('Pour • bright face',[(x+.012*sin(i),y-.047,z+.026*max(0,1-i/4)) for i,(x,y,z) in enumerate(line)],
        [(a*(.67+.126*sin(i)),b*.62) for i,(a,b) in enumerate(shape)],'heat','cream',9,(1,0,0),.93)
    for i,(x,z,r) in enumerate([(.137,.567,.036),(-.094,.531,.024),(-.162,.491,.018),(.165,1.239,.021)]):
        vase('Pour • bead',[(x,-.666,z-r,.013,.011),(x,-.662,z,r,r),(x+.011,-.659,z+r*1.45,.007,.007)],
               'red' if i==2 else 'heat','orange',5,.94,detail=True)
    # Side-mounted handwheel and a pivoting counterweight. The open
    # return line leaves the rim exposed against the jaw of the press.
    wheel((.778,-.278,1.387),.306,.188)
    tube('Pour gear • link',[(.818,.03,1.432),(.777,-.127,1.382),(.735,-.251,1.354)],
         .085,'gold',scar,8,(0,0,1))
    tube('Pour gear • long handle',[(.89,.166,1.507),(.917,.21,1.713),
          (.917,.216,2.092),(.936,.252,2.401)],[(.105,.116),(.084,.076),(.064,.063),(.077,.069)],
          'iron',iron,8,shape=.49)
    tube('Pour gear • sleeve',[(.932,.229,2.232),(.936,.251,2.418),(.937,.261,2.452)],
        [.086,.091,.066],'gold',gold,8)
    slab('Pour gear • handgrip',(.883,.249,2.431),(.369,.185,.144),'iron',soot,.044)
    tube('Counterweight • swept arm',[(-.864,.096,1.399),(-.944,.136,1.781),(-.938,.287,2.279),
         (-.854,.317,2.479),(-.674,.337,2.571),(-.564,.345,2.601)],
          [(.083,.104),(.109,.114),(.088,.087),(.094,.096),(.072,.076),(.079,.088)],
          'iron',iron,8,shape=.61)
    for z,y in ((1.921,.187),(2.241,.258)):
        vase('Counterweight • arm binding',[(-.938,y,z-.035,.121,.118),(-.938,y,z+.045,.116,.119)],
             'gold',gold,8,.64)
    slab('Counterweight • split weight',(-.522,.354,2.571),(.44,.363,.341),
        'stone',basalt,.052,.012,yaw=.121,slope=(.081,.05))
    slab('Counterweight • hammered band',(-.541,.351,2.571),(.127,.416,.373),'gold',scar,.024,yaw=.121)
    ashbird(-.545,.123,2.571,.201)
    # The rear mechanical stop keeps the ladle from over-rotating.
    tube('Rear • mechanical stop',[(-.811,.546,.358),(-.719,.723,1.008),(-.573,.764,1.353),
          (.564,.764,1.353),(.754,.721,.902),(.819,.536,.357)],.066,'iron',iron,8,(0,1,0),.64)
    for s in (-1,1):slab('Rear • stop pad',(s*.378,.755,1.352),(.203,.158,.188),'gold',scar,.034)

def main():
    keys=('iron_furnace','smelting_furnace')
    def unrelated():
        return {o.get('landmark'):len(o.children) for o in bpy.data.objects if o.get('landmark') and o.get('landmark') not in keys}
    prior=unrelated();roots={}
    for key,assemble in zip(keys,(bloomery,crucible)):
        begin(key);assemble();roots[key]=finish()
    assert prior==unrelated()
    master,out=sys.argv[sys.argv.index('--')+1:]
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(master).absolute()),compress=True)
    from export_foundry import export_gallery
    export_gallery(roots,str(Path(out).absolute()))

if __name__=='__main__':main()
