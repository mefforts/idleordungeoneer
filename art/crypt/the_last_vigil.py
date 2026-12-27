"""The last vigil, carved furniture for the existing Hollow Crypt.

Run in the editable Blackglass gallery with Blender 5.1. Replace only the
brazier and the mausoleum. The other seventeen landmarks and all scene
placements stay intact. Two marked materials identify deformable flame.
"""
import bpy,bmesh,sys,math
from math import pi,sin,cos
from pathlib import Path
from mathutils import Vector as V
sys.path.insert(0,str(Path(__file__).resolve().parent))

def linear(h):return V(tuple((int(h[i:i+2],16)/255.)**2.15 for i in (0,2,4)))
palette={k:linear(h) for k,h in {
    'void':'111524','deep':'202239','slate':'47536e','mid':'69788b','cold':'95acaf',
    'steel':'b3c4c0','char':'201c28','old':'6e4733','patina':'367071','jade':'63a89e',
    'bronze':'b98247','gold':'edbe74','tip':'ffe3a6','bone':'d2c6a8','wax':'e4d0a3',
    'wave':'157cbb','blue':'16498d','ice':'83edff','sky':'d1f7ff','candle':'ffe68b'
}.items()}
def clr(c):return palette[c].copy() if isinstance(c,str) else V(c)
def mix(a,b,t):return clr(a)*(1.-t)+clr(b)*t
def sat(a):return min(1,max(0,a))
def material(name,roughness,metallic,emission=None):
    key='Requiem • '+name;m=bpy.data.materials.get(key) or bpy.data.materials.new(key)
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
def weathered_stone():
    # Reuse the gallery's own slate, joint dust and relief. Keep painted
    # corner pigment in the glTF and a matching multiply in the master.
    name='Requiem • weathered moonstone'
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials['stone_hi'].copy();m.name=name
    nodes=m.node_tree.nodes;links=m.node_tree.links
    surface=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    albedo=surface.inputs['Base Color']
    source=albedo.links[0].from_socket
    pigment=nodes.new('ShaderNodeVertexColor');pigment.layer_name='Pigment'
    pigment.location=(-610,-330)
    tint=nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY'
    tint.inputs[0].default_value=1.;tint.location=(-253,16)
    links.new(source,tint.inputs[1]);links.new(pigment.outputs['Color'],tint.inputs[2])
    links.new(tint.outputs['Color'],albedo)
    return m

def stone_uv(geo,name):
    # Broad horizontal beds continue around the back wall. The cut roof
    # and jambs turn with their chisel faces. Moss in the lower courses
    # gives the rear wall a different history from the sunlit threshold.
    layer=geo.uv_layers.new(name='Crypt material grain')
    pigment=geo.color_attributes['Pigment']
    masonry=name.startswith(('Rear • masonry','Hall • ashlar','Buttress • chipped'))
    roof=name.startswith('Roof • ')
    for f in geo.polygons:
        axis=max(range(3),key=lambda i:abs(f.normal[i]))
        u,v=((1,2),(0,2),(0,1))[axis]
        for i in f.loop_indices:
            p=geo.vertices[geo.loops[i].vertex_index].co
            scale=.73 if roof else .91
            x,y=p[u]*scale,p[v]*scale
            layer.data[i].uv=(x+.017*sin(5.*y+1.9*p.x),y+.028*sin(4.1*x))
            shade=V(pigment.data[i].color[:3])
            if masonry:
                footing=sat(1.-p.z*.88+.121*sin(p.x*13.-p.y*7.))
                stain=.81+.138*sin(3.9*p.y+2.1*p.x+7.3*p.z)+.067*sin(11.*p.y-8.*p.z)
                shade=mix(shade,'patina',footing*.127)*stain
            else:shade*=.96 if roof else 1.
            pigment.data[i].color=(*[min(1.,x*2.076) for x in shade],1.)

surfaces={
    'weathered':weathered_stone(),
    'stone':material('Moonstone',.83,.028),
    'iron':material('Blued steel',.42,.49),
    'gold':material('Funerary bronze',.41,.64),
    'mist':material('Spirit veil',.27,.06,'0aa6cb'),
    'ice':material('White heart',.26,.06,'88eeff'),
    'candle':material('Prayer taper',.34,.03,'ff9427')
}
for name in ('mist','ice'):surfaces[name]['vigilFire']=True
def brush(shade,light,k=.72):
    def apply(p,f):
        n=f.normal
        value=.38+.415*n.z-.105*n.y+.095*n.x
        wear=.079*sin(15*p.x+11*p.z+7*p.y)+.061*sin(24*p.z-8*p.x)
        return mix(shade,light,sat((value+wear)*k))
    return apply
ash=brush('void','slate',.76)
stone=brush('deep','mid',.91)
carved=brush('slate','cold',.82)
marble=brush('mid','bone',.87)
iron=brush('void','mid',.59)
steel=brush('deep','steel',.77)
gold=brush('old','tip',.97)
aged=brush('char','bronze',.79)
verdigris=brush('deep','jade',.79)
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
    root['requiem']=True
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
    print('REQUIEM',root['landmark'],len(pieces),sum(len(o.data.loop_triangles) for o in pieces),
        'bounds',list(lo),list(hi),flush=True)
    return root
def mesh(name,vs,fs,role,c,detail=False):
    geo=bpy.data.meshes.new(name);geo.from_pydata(vs,[],fs);geo.update()
    bm=bmesh.new();bm.from_mesh(geo)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges),name
    assert all(f.calc_area()>1e-10 for f in bm.faces),name
    bm.to_mesh(geo);bm.free()
    carved_block=role=='stone' and root['landmark']=='mausoleum'
    geo.materials.append(surfaces['weathered' if carved_block else role])
    ca=geo.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='CORNER')
    for f in geo.polygons:
        for i in f.loop_indices:
            v=geo.vertices[geo.loops[i].vertex_index].co
            pigment=clr(c(v,f) if callable(c) else c)
            if role in ('stone','iron','gold'):
                # Silver chisel marks and cool shadow at bevels.
                pigment*=.907+.043*sin(v.x*23-v.y*11+v.z*16)+.036*sin(v.z*37+v.y*24)
            ca.data[i].color=(*pigment,1.)
    geo.color_attributes.active_color=ca
    if carved_block:stone_uv(geo,name)
    o=bpy.data.objects.new(name,geo);collection.objects.link(o);o.parent=root
    o['requiem_detail']=bool(detail)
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
def jewel(name,p,w,d,h,role,c,detail=False,n=6):
    x,y,z=p
    return vase(name,[(x,y,z-h,w*.08,d*.08),(x,y,z-.17*h,w,d),
        (x,y,z+.21*h,w*.94,d*.93),(x,y,z+h,w*.11,d*.11)],role,c,n,.89,detail)
def moth(x,y,z,w,h,d,detail=True):
    def emboss(name,side,coords,offset,c,tiny=False):
        return plate(name,[(x+side*a*w,z+b*h) for a,b in coords],y+offset*d,
            d,'gold',c,.19,detail or tiny)
    for s in (-1,1):
        emboss('Moth • velvet wing',s,[(.02,.1),(.306,.61),(.692,.869),(1.,.92),
            (.938,.437),(.779,.073),(.459,-.058),(.17,-.298)],0,aged)
        emboss('Moth • outer scallop',s,[(.051,-.147),(.355,.032),(.732,-.123),
            (.694,-.371),(.519,-.495),(.439,-.814),(.253,-.514),(.131,-.473)],.031,gold)
        emboss('Moth • pale eye',s,[(.203,.087),(.622,.653),(.872,.811),
            (.746,.446),(.473,.253)],-.21,gold,True)
        jewel('Moth • eyespot',(x+s*.58*w,y-d*.161,z+.41*h),
            w*.087,d*.31,h*.132,'iron','patina',True,5)
    jewel('Moth • abdomen',(x,y-d*.018,z),.127*w,d*.62,h*.96,'gold',gold,detail,6)

def face(x,y,z,r,detail=False):
    # A narrow temple, cheek hollows and a tapered chin. The dark eye
    # creases follow the brow, independent of the bowed mask below.
    def at(dx,dy,dz):return (x+r*dx,y+r*dy,z+r*dz)
    sections=[(-.83,.079,.072,-.17),(-.53,.34,.19,-.09),(-.108,.531,.302,-.024),
        (.202,.557,.308,.017),(.486,.379,.28,.017),(.567,.156,.191,.024)]
    vase('Mask • ceramic face',[(x,y+dy*r,z+h*r,a*r,b*r) for h,a,b,dy in sections],
         'stone',marble,8,.763,detail)
    for s in (-1,1):
        plate('Mask • closed eye',[(x+r*s*u,z+r*v) for u,v in
            ((.065,.047),(.28,.104),(.488,.145),(.375,.005),(.179,-.124))],y-r*.338,r*.117,
            'iron','void',.11,detail)
        tube('Mask • inlaid tear',[at(.257*s,-.307,-.04),at(.32*s,-.223,-.286),
             at(.218*s,-.215,-.578)], [.036*r,.046*r,.011*r],'gold',aged,5,detail=True)
        tube('Mask • crown tine',[at(.024*s,-.334,.147),at(.453*s,-.223,.247),
             at(.619*s,-.104,.606),at(.72*s,.029,.889)],
             [(.062*r,.086*r),(.096*r,.138*r),(.083*r,.099*r),(.011*r,.012*r)],
             'gold',gold,6,detail=detail)
    jewel('Mask • brow stone',at(0,-.343,.378),.17*r,.097*r,.337*r,'iron',verdigris,detail)

def hearth():
    # Low, broad heel. Three chipped planes interrupt the upper rim.
    def damaged(p,k,j,u,v):
        return p+V({(2,8):(.032,.023,-.013),(3,1):(-.026,.006,.008),
                    (1,5):(.018,-.014,.007)}.get((k,j),(0,0,0)))
    vase('Heel • slate',[(0,0,.003,.312,.298),(0,0,.036,.367,.359),
        (0,0,.088,.357,.361),(0,0,.122,.301,.298)],'stone',stone,10,.79,warp=damaged)
    vase('Heel • return',[(0,0,.098,.329,.327),(0,0,.144,.31,.294),
        (0,0,.155,.273,.269)],'gold',aged,10,.84)
    vase('Column • inner ironwork',[(0,0,.121,.252,.252),(0,0,.224,.227,.216),
          (0,0,.382,.137,.133),(0,0,.661,.105,.103),(0,0,.941,.152,.153),
          (0,0,1.117,.258,.243)],'iron',iron,9,.86)
    for j in range(6):
        a=-pi/2+j*pi/3
        def at(t,r,h):return (r*cos(t),r*sin(t),h)
        ref=(cos(a),sin(a),0)
        # Twisting load-bearing leaves, with oxidized recesses between them.
        line=[at(a,.244,.167),at(a+.132,.209,.291),at(a+.22,.143,.492),
            at(a+.157,.132,.684),at(a+.037,.176,.94),at(a,.228,1.041)]
        tube('Column • fluted brace',line,[(.051,.067),(.041,.067),(.032,.033),
             (.029,.021),(.032,.054),(.051,.046)],'gold',gold if j%3 else aged,5,ref)
        tube('Column • enamel lancet',[at(a+.11,.255,.239),at(a+.145,.243,.306),
            at(a+.21,.181,.442)],[(.011,.041),(.012,.031),(.007,.008)],'iron',verdigris,5,ref,detail=True)
        # Chasing through the folded edge where it catches the key light.
        tube('Column • chased rim',[at(a+.171,.172,.513),at(a+.115,.163,.68),
            at(a-.133,.208,.937)], [.005,.009,.003],'gold',gold,5,ref,detail=True)
    for z,r in ((.309,.243),(.851,.19)):
        vase('Band • chased chape',[(0,0,z+k,r+a,r+a) for k,a in ((-.031,-.023),(-.013,.018),
             (.017,.016),(.031,-.017))],'gold',aged,10,.82)
    jewel('Column • clasp',(0,-.139,.639),.075,.038,.229,'gold',gold)
    jewel('Column • enamel',(0,-.181,.639),.042,.024,.136,'iron','patina',True)
    # Hollow chalice and an open brass lip.
    vase('Bowl • iron chalice',[(0,0,.972,.144,.154),(0,0,1.12,.289,.273),
        (0,0,1.285,.363,.351),(0,0,1.34,.356,.35),(0,0,1.354,.307,.296),
        (0,0,1.216,.247,.232),(0,0,1.086,.122,.114)],'iron',iron,12,.98)
    vase('Bowl • gold rolled lip',[(0,0,1.289,.371,.365),(0,0,1.332,.377,.378),
        (0,0,1.36,.36,.358),(0,0,1.348,.312,.312),(0,0,1.306,.332,.331)],
        'gold',gold,12,.91,closed=True)
    for s in (-1,1):
        # Real cut-out stays visible between the bowed petal and the flame.
        arc=[(s*.153,-.218,1.081),(s*.313,-.147,1.247),(s*.392,-.088,1.446),
             (s*.389,.012,1.594),(s*.351,.093,1.667)]
        tube('Bowl • crescent talon',arc,[(.047,.048),(.058,.067),(.052,.048),
             (.03,.026),(.008,.007)],'gold',gold,6)
        plate('Bowl • swept wing',[(s*x,z) for x,z in ((.068,1.218),(.174,1.372),
           (.326,1.446),(.365,1.531),(.34,1.344),(.285,1.256),(.251,1.127),(.177,1.158))],
           -.302,.145,'gold',aged,.18)
        tube('Bowl • wing ridge',[(s*.106,-.291,1.211),(s*.194,-.306,1.322),
             (s*.293,-.311,1.391),(s*.333,-.306,1.442)],
             [.023,.015,.016,.005],'gold',gold,5,detail=True)
        jewel('Bowl • eyespot',(s*.217,-.314,1.267),.037,.017,.067,'iron','patina',True)
        tube('Bowl • tapering pendant',[(s*.284,-.158,1.172),(s*.254,-.132,1.016),
             (s*.296,-.083,.909)], [.022,.019,.007],'gold',gold,5,detail=True)
    face(0,-.346,1.233,.18)
    for i in range(9):
        a=-pi/2.+i*2.*pi/9.
        x,y=cos(a),sin(a)
        if i in (0,1,8):continue
        tube('Bowl • beaten knuckle',[(x*r,y*r,z) for r,z in
            ((.318,1.245),(.367,1.319),(.345,1.365),(.307,1.357))],
            [(.011,.013),(.021,.031),(.016,.027),(.009,.007)],'gold',aged,6,(y,-x,0),detail=True)
    # Silk-like arcs of fire. The same glTF flag survives both tiers.
    # The basal cup and everything below it remain rigid in motion.
    def veil(p,f):
        return mix('blue','ice',sat(.15+.89*(p.z-1.34)+.13*f.normal.y+.10*sin(29*p.z+7*p.x)))
    def ripple(p,j,i,u,v):
        # Bias the narrow folds around a spiralling centre line.
        r=(.002,.011,.019,.017,.014,.009,.005,.0006)[j]
        p+=V((v*r*1.92,-u*r*1.45,r*(u+v*.6)))
        return p
    vase('Vigil • blue mantle',[(0,0,1.306,.197,.216),(-.021,.019,1.397,.269,.219),
        (.024,.047,1.505,.225,.181),(.093,.063,1.647,.143,.107),
        (.072,.06,1.746,.113,.107),(-.02,.036,1.854,.073,.073),
        (-.066,.047,1.936,.036,.031),(-.029,.067,2.02,.005,.004)],
        'mist',veil,12,.91,warp=ripple)
    vase('Vigil • white heart',[(0,-.128,1.344,.078,.077),(-.044,-.186,1.401,.135,.115),
        (.031,-.155,1.514,.121,.12),(.053,-.083,1.611,.084,.102),
        (.026,-.065,1.704,.055,.071),(-.079,-.072,1.81,.006,.008)],
        'ice',brush('ice','sky',.92),8,.93)
    for s in (-1,1):
        h=.104 if s<0 else 0
        vase('Vigil • folded lick',[(s*x,y,z+h*k,a,b) for x,y,z,k,a,b in
            ((.132,-.02,1.34,0,.093,.101),(.203,-.048,1.416,.05,.103,.077),
            (.251,-.067,1.518,.327,.061,.056),(.244,-.071,1.598,.578,.034,.033),
            (.161,-.089,1.679,1.,.006,.005))],'mist',veil,6,.92)
        jewel('Vigil • spark',(s*.192,-.042,1.773+h*.87),.023,.026,.046,'ice','sky',True,5)
        vase('Vigil • sliver',[(s*.168,-.132,1.405,.028,.044),
            (s*.217,-.124,1.485,.024,.026),(s*.236,-.099,1.583,.004,.006)],
            'ice','sky',5,.86,True)
    moth(.0,.271,1.22,.187,.128,.082)
def gate():
    # The two blades are real bars in the lock. The third shard of the
    # fallen crown remains suspended in the chain above the empty seat.
    for s in (-1,1):
        def half(name,poly,y,d,role,c,b=.11,detail=False):
            return plate(name,[(s*x,z) for x,z in poly],y,d,role,c,b,detail)
        half('Seal • sword',[(.283,.502),(.218,.796),(.193,1.831),(.274,1.912),
            (.355,1.831),(.34,.806)],-.65,.084,'iron',steel)
        half('Seal • ridge',[(.283,.559),(.242,.848),(.244,1.819),(.272,1.89)],
             -.671,.047,'gold',gold,.19,True)
        half('Seal • guard',[(.047,1.898),(.174,1.754),(.25,1.732),(.475,1.839),
             (.536,1.937),(.449,1.885),(.261,1.831),(.177,1.846)],
             -.694,.134,'gold',gold)
        tube('Seal • grip',[(s*.272,-.632,z) for z in (1.811,1.917,2.031,2.088)],
            [.048,.042,.041,.055],'iron',iron,7)
        jewel('Seal • pommel',(s*.272,-.63,2.097),.067,.069,.08,'gold',gold)
        # Wrought branches fold back to the jambs leaving an open gap
        # between the silver blade and the mortise.
        line=[(s*x,-.564,z) for x,z in ((.093,.29),(.122,.632),(.151,.79),
              (.422,1.067),(.48,1.373),(.462,1.542),(.364,1.697),(.339,1.89),
              (.405,2.081),(.47,2.164))]
        tube('Gate • thorn',line,[.026,.024,.031,.034,.037,.035,.029,.027,.023,.014],
            'gold',aged,6,shape=.61)
        for j in range(2):
            p=[(s*x,-.584,z) for x,z in ((.418,.932),(.479,.809),(.466,.646),(.378,.571),(.301,.653))]
            tube('Gate • curl',[(x,y,z if j==0 else 2.599-z) for x,y,z in p],
                [.022,.023,.023,.018,.007],'gold',gold,6,detail=True)
        for x in (.066,.518):
            tube('Gate • iron upright',[(s*x,-.524,.287),(s*x,-.524,2.007)],
                 .027,'iron',iron,6,shape=.62)
        # Broad crescent of the lock. Prongs carry the two halves of the
        # crown. Their mismatch survives the distant mesh.
        tube('Gate • broken lunette',[(s*x,-.678,z) for x,z in
            ((0,.751),(.158,.835),(.351,1.148),(.364,1.39),(.293,1.536),(.189,1.559))],
            [.023,.037,.029,.027,.033,.013],'gold',gold,7,shape=.66)
        half('Crown • torn band',[(.026,1.254),(.322,1.272),(.433,1.625),
             (.262,1.45),(.191,1.65 if s<0 else 1.565),(.107,1.438),(.033,1.471)],
             -.786,.134,'gold',gold,.193)
        half('Crown • enamel',[(.059,1.312),(.309,1.332),(.328,1.396),(.074,1.371)],
             -.811,.063,'iron','patina',.16,True)
        jewel('Crown • rivet',(s*.224,-.82,1.357),.043,.019,.068,'gold',gold,True)
        for j,(k,y) in enumerate(((.501,-.633),(1.665,-.638))):
            slab('Gate • hinge',(s*.504,y,k),(.235,.089,.068),'gold',aged,.013,detail=True)
            pin('Gate • hinge pin',(s*.547,y-.061,k),.024)
    for z in (.304,.519,1.161,1.925):
        slab('Gate • crossbar',(0,-.53,z),(1.162,.089,.064),'iron',iron,.01)
    moth(0,-.714,1.095,.25,.171,.089,False)
    jewel('Crown • floating shard',(0,-.823,1.571),.082,.063,.212,'gold',gold)
    jewel('Crown • soul glass',(0,-.883,1.551),.039,.027,.119,'iron',verdigris)
    tube('Gate • pendant staple',[(0,-.819,2.531),(0,-.846,2.621),(0,-.849,2.715)],
         [(.018,.018),(.038,.036),(.023,.049)],'gold',aged,6,shape=.73)
    pin('Gate • staple pin',(0,-.867,2.688),.039,6,gold)
    for i in range(10):
        # Anchor the pendant in the keystone. Links interlock on alternating axes.
        z=1.742+.087*i;x=.016*sin(4.5*z)
        pts=[(x+(.037-.032*(i%2))*cos(k*pi/4),-.82+.036*cos(k*pi/4)*(i%2),z+.055*sin(k*pi/4)) for k in range(8)]
        tube('Gate • hanging chain',pts,.012,'gold',aged if i%2 else gold,4,closed=True)

def vault():
    slab('Hall • bottom step',(0,0,.082),(2.024,1.963,.161),'stone',stone,.052,.014)
    slab('Hall • chipped threshold',(0,-.038,.201),(1.898,1.821,.155),'stone',carved,.03,.012,
         damage={(3,1):(-.09,.063,-.026),(3,0):(.028,.064,-.025)})
    slab('Hall • dark recess',(0,.309,1.325),(1.328,.846,2.17),'stone',ash,.028)
    # A cantilevered triangular recess, framed in surviving bronze.
    plate('Hall • inner arch',[(-.638,.28),(-.636,1.946),(-.402,2.297),(0,2.547),
          (.396,2.299),(.634,1.976),(.634,.28)],-.172,.244,'iron','void',.078)
    for i in range(5):
        slab('Rear • masonry course',(0,.782,.523+.451*i),(1.75,.34,.447),
             'stone',stone if i%2 else ash,.032,.013)
    # A votive sword turned point-down on the reverse of the shrine.
    # The bronze laurels have lost several leaflets to the weather.
    plate('Rear • memorial',[(-.39,.756),(-.417,1.763),(.0,2.206),
          (.408,1.785),(.392,.778),(.0,.523)],.921,.079,'stone',stone,.082)
    plate('Rear • votive sword',[(0,.682),(-.07,.984),(-.066,1.642),
          (.074,1.642),(.066,.994)],.986,.047,'iron',steel,.17)
    tube('Rear • hilt',[(0,.996,1.591),(0,1.011,1.897),(0,1.012,1.968)],
         [.049,.039,.056],'gold',aged,6)
    jewel('Rear • sword bead',(0,1.043,1.591),.061,.034,.096,'gold',gold)
    for s in (-1,1):
        tube('Rear • guard',[(0,1.011,1.578),(s*.128,1.017,1.652),(s*.234,1.011,1.642)],
             [.031,.042,.012],'gold',gold,5)
        arc=[(.031,.739),(.184,.922),(.291,1.205),(.304,1.553),(.261,1.787),(.12,1.982)]
        tube('Rear • winter laurel',[(s*x,1.004,z) for x,z in arc],
             [.009,.014,.017,.016,.012,.005],'gold',aged,5,detail=True)
        for j,(x,z) in enumerate(arc[1:5]):
            if s==1 and j==2:continue
            for k in (-1,1):
                if k<0 and j==2:continue
                tube('Rear • winter leaflet',[(s*x,1.004,z),
                    (s*(x+.042*k),1.016,z+.056),(s*(x+.079*k),1.008,z+.118)],
                    [.009,.032,.004],'gold',gold if k>0 else aged,5,detail=True)
        for j in (0,2,4):
            x=.623*s;z=.522+.45*j
            slab('Rear • bond',(x,.955,z),(.139,.059,.287),'iron',iron,.025,detail=True)
            jewel('Rear • rose pin',(x,.979,z),.048,.031,.062,'gold',aged,True)
        # Corner blockwork. Change the weathering and header lengths as
        # the bond turns, instead of treating this as a flat facade.
        for i in range(5):
            slab('Hall • ashlar',(s*.749,.084,.527+.435*i),(.371,1.212,.444),
                 'stone',stone if i%2 else brush('deep','mid',.76),.038,.009,
                 damage={(3,0):(.047,.04,-.022),(2,1):(-.068,.058,-.024)})
        for y in (-.617,.607):
            x=s*.757
            slab('Buttress • chipped heel',(x,y,.417),(.477,.473,.298),'stone',carved,.044,.016)
            slab('Buttress • isolate',(x,y,.583),(.414,.413,.109),'iron',iron,.016)
            vase('Buttress • carved shaft',[(x,y,z,w,d) for z,w,d in
                 ((.618,.191,.186),(.697,.174,.169),(.858,.142,.136),
                  (1.73,.136,.127),(1.948,.173,.169),(2.062,.192,.191))],
                  'stone',stone,8,.461)
            slab('Buttress • springer',(x,y,2.101),(.417,.444,.139),'stone',carved,.029,.009)
            if y<0:
                face(x,y-.173,1.847,.201)
                for u in (-1,1):
                    pts=[(x+u*a,y-b,z) for a,b,z in ((.05,.136,.709),(.091,.156,.909),
                         (.074,.149,1.269),(.041,.14,1.468),(.068,.17,1.643),(.124,.158,1.764))]
                    tube('Buttress • chased flute',pts,[.013,.022,.015,.012,.019,.022],
                          'gold',gold,6,detail=True)
                jewel('Buttress • garnet socket',(x,-.772,1.161),.068,.04,.224,'gold',aged)
                jewel('Buttress • glass',(x,-.811,1.161),.031,.016,.136,'iron',verdigris,True)
                slab('Buttress • base strap',(x,-.847,.459),(.185,.049,.194),'gold',aged,.014,detail=True)
                for k in (-1,1):pin('Buttress • stud',(x+.055*k,-.876,.458),.024)
        # Two tapered lancets on each side of the tomb.
        for y in (-.213,.313):
            x=s*.948
            tube('Side • outline',[(x,y+a,z) for a,z in ((-.163,.767),(-.136,1.71),
                (0.,1.945),(.136,1.71),(.154,.767))],.023,'gold',aged,6,(1,0,0),detail=True)
            tube('Side • weathered lancet',[(x,y,z) for z in (.752,1.473,1.801)],
                 [(.026,.083),(.029,.107),(.023,.013)],'iron',iron,6,(1,0,0),shape=.46)
        # Needle and rain chain frame the open door.
        x=s*.883
        vase('Crocket • shoulder',[(x,-.696,z,r,r) for z,r in ((2.147,.184),(2.213,.197),
            (2.339,.147),(2.551,.163),(2.726,.123),(2.975,.072),(3.217,.014))],
            'stone',stone,7,.74)
        vase('Crocket • ring',[(x,-.696,2.498,.176,.176),(x,-.696,2.564,.184,.184),
            (x,-.696,2.613,.156,.156)],'gold',gold,8,.69)
        jewel('Crocket • tip',(x,-.696,3.117),.062,.058,.18,'gold',gold,False,6)
        vase('Crocket • ferrule',[(x,-.696,2.942,.086,.086),(x,-.696,2.996,.081,.081),
            (x,-.696,3.016,.066,.066)],'gold',aged,7,.76,True)
        # Candles soften the cold jamb. Existing amber light stays native.
        for j,(a,b,h) in enumerate(((.883,-.907,.298),(.732,-.925,.172),(.623,-.849,.196))):
            x=s*a;z=.264+h*(1.+.09*s)
            vase('Prayer • beeswax',[(x,b,.235,.041,.043),(x,b,z-.019,.048,.047),
                (x,b,z,.039,.038,.007)],'stone',marble,7)
            jewel('Prayer • flame',(x,b,z+.044),.023,.022,.063,'candle','candle',False,5)
    # Staggered wedges form a real arch. Fine changes in radius, angle and
    # chamfer make a hand-cut grain, with patinated clamps across old cracks.
    cuts=[0,.245,.552,.845,1.125,1.418,1.746,2.027,2.34,2.58,2.91,pi]
    for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
        arch=[]
        for t in (a+.007,(a+b)/2,b-.007):
            k=j==5
            r=.777+.023*sin(17*j)+(.049 if k else 0.)
            arch.append([(.001+(u*(r-.546)+.546)*cos(t),-.855+v*.891-(.082 if k else 0.),
               1.931+(.597+u*(r-.47))*sin(t)+.141*sin(t)**7) for u,v in
                  ((.011,.046),(.099,.0),(.903,.0),(.99,.042),(.99,.943),(.892,.977),(.039,.979),(.006,.919))])
        loft('Arch • memorial wedge '+str(j),arch,'stone',carved if j in (1,5,9) else stone)
    tube('Arch • braided intrados',[(.54*cos(t*pi/21),-.865,1.93+.59*sin(t*pi/21)+.141*sin(t*pi/21)**7) for t in range(22)],
         (.037,.043),'gold',aged,7,shape=.52)
    for j in range(4):
        a=cuts[(2,4,7,9)[j]]
        p=V((.637*cos(a),-.865,1.932+.741*sin(a)+.14*sin(a)**7))
        step=V((-.101*sin(a),0,.127*cos(a)))
        tube('Arch • mortise dog',[p-step,p,p+step],[(.027,.039),(.025,.024),(.027,.039)],
             'gold',gold,5,shape=.62,detail=True)
        for u in (-1,1):pin('Arch • keeper',p+u*step+V((0,-.021,0)),.022)
    # Slate roof with a broken eastern shoulder and cast, fluted ridge.
    slab('Roof • stepped bed',(0,.106,2.421),(1.896,1.502,.24),'stone',ash,.041,.015)
    plate('Roof • gabled face',[(-1.011,2.39),(-.979,2.572),(-.48,2.933),(.003,3.311),
            (.507,2.967),(.981,2.531),(.989,2.402)],-.619,1.45,'stone',stone,.064)
    for s in (-1,1):
        for i in range(4):
            x=s*(.112+i*.215)
            z=3.231-i*.169
            slab('Roof • slate lap',(x,.061,z),(.241,1.725,.128),
                  'stone',ash if i%2 else stone,.021,.008,slope=(-.751*s,.019),
                  damage={(2,0):(.044,.114,-.022),(3,0):(.044,.112,-.027)} if i==2 and s>0 else None)
        tube('Roof • gold chape',[(s*x,-.881,z) for x,z in
            ((.01,3.295),(.208,3.183),(.518,2.944),(.799,2.741),(.841,2.696))],
             [(.061,.069),(.052,.061),(.048,.059),(.042,.061),(.032,.038)],'gold',aged,7,shape=.42)
        tube('Roof • silver edge',[(s*x,-.897,z) for x,z in
            ((.014,3.34),(.317,3.129),(.756,2.806),(.837,2.747))],
             [.024,.017,.022,.018],'iron',steel,6,detail=True)
    plate('Roof • inset fan',[(-.456,2.719),(-.414,2.934),(0,3.274),
        (.413,2.928),(.459,2.711)],-.847,.243,'iron',iron,.127)
    for i in (-1,1):
        y=.597*i
        for s in (-1,1):
            tube('Roof • rain rail',[(s*x,y,z) for x,z in
              ((0.,3.364),(.406,3.058),(.696,2.814),(.867,2.706))],
              [(.033,.027),(.043,.033),(.043,.029),(.048,.037)],'iron',iron,6,detail=True)
    moth(0,-.955,2.945,.361,.198,.111,False)
    jewel('Roof • lantern bead',(0,-.985,2.944),.046,.033,.143,'iron',verdigris)
    gate()

def main():
    keys=('brazier','mausoleum')
    def unaffected():
        return {o.get('landmark'):len(o.children) for o in bpy.data.objects if o.get('landmark') and o.get('landmark') not in keys}
    prior=unaffected();roots={}
    for key,assemble in zip(keys,(hearth,vault)):
        begin(key);assemble();roots[key]=finish()
    assert prior==unaffected()
    master,out=sys.argv[sys.argv.index('--')+1:]
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(master).absolute()),compress=True,relative_remap=False)
    from export_gallery import export_gallery
    export_gallery(roots,str(Path(out).absolute()))

if __name__=='__main__':main()
