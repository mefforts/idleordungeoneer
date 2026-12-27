"""An acorn lantern at the head of a weathered stone road.

Rebuild just the existing weathered_shrine root in the native Overgrowth
gallery. Work in the shrine's local frame. Preserve the original bounds,
light source, sculpted detail levels and all eleven neighboring landmarks.
"""
import bpy,bmesh,sys,math
from math import pi,sin,cos
from pathlib import Path
from mathutils import Vector as V
sys.path.insert(0,str(Path(__file__).resolve().parent))

def linear(h):return V(tuple((int(h[i:i+2],16)/255.)**2.15 for i in (0,2,4)))
palette={k:linear(h) for k,h in {
    'void':'101929','deep':'233047','shale':'4b5f78','lichen':'536659',
    'marble':'899cb0','cream':'decfba','ivory':'fff1ce','tip':'ffe0a4',
    'gold':'eaaa56','old':'75462e','copper':'be7444','verdigris':'427270',
    'bark':'442d2e','curl':'83513c','splinter':'c98050','ember':'ff6241',
    'scarlet':'db2b30','blood':'841228','wine':'410f2a','rust':'c12923',
    'orange':'ec6c24','candle':'ffe486','bud':'aebd57','leaf':'4e734c'
}.items()}
def clr(c):return palette[c].copy() if isinstance(c,str) else V(c)
def mix(a,b,t):return clr(a)*(1.-t)+clr(b)*t
def sat(a):return min(1,max(0,a))
def material(name,roughness,metallic,emission=None):
    key='Gloaming • '+name;m=bpy.data.materials.get(key) or bpy.data.materials.new(key)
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
    'stone':bpy.data.materials['Overgrowth • moss-weathered stone'],
    'wood':bpy.data.materials['Overgrowth • carved weathered wood'],
    'gold':material('Pilgrim bronze',.38,.62),
    'cloth':material('Torn pennant',.81,.01),
    'light':material('Acorn glass',.24,.064,'ffb024'),
    'leaves':material('Wild understory',.72,.012)
}
def brush(shade,light,k=.72):
    def apply(p,f):
        n=f.normal
        value=.38+.415*n.z-.105*n.y+.095*n.x
        wear=.079*sin(15*p.x+11*p.z+7*p.y)+.061*sin(24*p.z-8*p.x)
        return mix(shade,light,sat((value+wear)*k))
    return apply
ash=brush('deep','shale',.87)
stone=brush('shale','cream',.91)
carved=brush('shale','ivory',1.03)
lightstone=brush('marble','ivory',1.04)
bark=brush('void','curl',.81)
grain=brush('bark','splinter',.76)
gold=brush('old','tip',1.04)
aged=brush('bark','gold',.88)
moss=brush('deep','bud',.67)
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
    root['scarlet_vow']=True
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
    print('SCARLET VOW',root['landmark'],len(pieces),sum(len(o.data.loop_triangles) for o in pieces),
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
            if role in ('stone','wood','gold'):
                # Silver chisel marks and cool shadow at bevels.
                pigment*=.907+.043*sin(v.x*23-v.y*11+v.z*16)+.036*sin(v.z*37+v.y*24)
            ca.data[i].color=(*pigment,1.)
    geo.color_attributes.active_color=ca
    if role in ('stone','wood'):
        # Align the original surface textures of the Grove over the carved parts.
        # Stone courses share their bedding direction across the bevel.
        uv=geo.uv_layers.new(name='UVMap')
        for face in geo.polygons:
            normal=face.normal
            axis=max(range(3),key=lambda i:abs(normal[i]))
            u,v=((1,2),(0,2),(0,1))[axis]
            sx,sy=(1.52,2.34) if role=='stone' else (3.41,1.49)
            for index in face.loop_indices:
                p=geo.vertices[geo.loops[index].vertex_index].co
                uv.data[index].uv=(p[u]*sx+.055*sin(9*p[v]),p[v]*sy+.022*cos(5*p[u]))
                a=ca.data[index].color
                ca.data[index].color=(*[min(1.,a[i]*1.182) for i in range(3)],1.)

    o=bpy.data.objects.new(name,geo);collection.objects.link(o);o.parent=root
    o['scarlet_vow_detail']=bool(detail)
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

def threshold():
    def worn(p,f):
        c=.453+f.normal.z*.27-.17*f.normal.y
        wear=.096*sin(21.*p.x-12.*p.y)+.157*cos(27.*p.y+11.*p.x)
        wear-=.29*sat(abs(p.x)*2.)
        return mix('shale','cream',sat(c+wear))
    # Off-centre treads with rounded noses. The paving falls by three
    # steps as it approaches the viewer and widens into the clearing.
    slab('Landing • foundation',(0,.012,.083),(1.788,1.115,.155),
         'stone',ash,.037,.016,damage={(3,5):(-.047,-.05,-.017),
         (3,1):(-.068,.12,-.031),(2,1):(-.079,.083,-.016)})
    for i,(z,y,d,w,c) in enumerate(((.064,-.577,.304,1.105,worn),
            (.122,-.357,.279,1.069,worn),(.184,-.112,.273,.995,worn))):
        seam=(-.109,.172,-.242)[i]
        for s in (-1,1):
            inner=seam+s*.007;outer=s*w*.5
            slab('Landing • split tread',((outer+inner)*.5,y,z),
                (abs(outer-inner),d,z*.76+.048),'stone',c,.019,.006,
                damage={(3,1):(-.069,.067,-.023),(2,1):(-.073,.021,-.012)}
                     if (i==0 and s>0) or (i==2 and s<0) else {(3,0):(.059,.032,-.014)})
    for i,(x,y,z,r) in enumerate(((-.384,-.486,.203,.057),(.307,-.474,.192,.032),
            (.142,-.581,.119,.043),(-.098,-.543,.113,.027),
            (.402,-.425,.223,.057),(-.329,-.291,.260,.039))):
        vase('Landing • joint moss',[(x,y,z-r*.71,r*.42,r*.27),(x,y,z-.022,r,r*.66),
            (x,y,z,r*.72,r*.41)],'leaves',moss,6,.87,True)
    slab('Landing • crossed sill',(0,.346,.194),(1.224,.486,.171),
         'stone',stone,.026,.008)
    for j in (-1,0,1):
        slab('Landing • keystone',(j*.331,.102,.219),(.337,.535,.136),
             'stone',worn,.031,.008,detail=True)

def jamb(s):
    x=s*.49
    # Four interlocking limestone courses and a hairline of patinated
    # bronze. The front edge is lighter where travellers brush the stone.
    slab('Jamb • foot',(x,.013,.264),(.364,.678,.253),'stone',stone,.04,.014)
    slab('Jamb • plinth',(x,-.029,.401),(.316,.547,.117),'stone',carved,.026,.007)
    for j in range(3):
        z=.579+j*.265
        slab('Jamb • shaft',(x,.0,z),(.245,.435,.284),
            'stone',stone if j%2 else carved,.019,.009,
            damage={(2,1):(-.048,.041,-.031)} if s<0 and j==1 else None)
    for a,r in ((-.073,.047),(.017,.061)):
        t=x+s*a
        vase('Jamb • bundled shaft',[(t,-.222,z,r*k,r*k) for z,k in
             ((.426,1.34),(.51,1.12),(.638,.921),(1.044,1.029),(1.181,1.27))],
             'stone',lightstone if a<0 else stone,7,.81)
    slab('Jamb • abacus',(x,.01,1.203),(.311,.535,.145),'stone',carved,.031,.008)
    slab('Jamb • brass fillet',(x,-.011,1.177),(.319,.543,.04),'gold',aged,.011)
    slab('Jamb • cap',(x,-.013,1.296),(.328,.532,.086),'stone',lightstone,.024,.004)
    for u in (-1,1):pin('Jamb • hammered nail',(x+.081*u,-.269,1.214),.023)
    # Outward flying buttress in the silhouette behind the cloth.
    slab('Buttress • broad shoe',(s*.723,.209,.256),(.295,.481,.343),
         'stone',stone,.042,.012,damage={(2,4):(-.044,-.038,-.013)})
    slab('Buttress • folded corbel',(s*.701,.237,.452),(.292,.431,.119),'stone',carved,.024,.008)
    plate('Buttress • battered wall',[(s*x,h) for x,h in
        ((.572,.435),(.828,.419),(.79,.89),(.691,1.314),(.59,1.597))],
        .067,.289,'stone',stone,.084)
    slab('Buttress • pinnacled shoulder',(s*.657,.197,1.392),(.138,.264,.251),
         'stone',lightstone,.019,.007)
    vase('Buttress • spire',[(s*.641,.167,z,r,r*1.31) for z,r in
        ((1.452,.107),(1.515,.091),(1.529,.078),(1.611,.051),(1.823,.012))],
         'stone',carved,6,.762)
    vase('Buttress • spire tie',[(s*.641,.167,z,r,r*1.32) for z,r in
        ((1.531,.088),(1.558,.089),(1.586,.065))],'gold',aged,6,.729,True)
    jewel('Buttress • spark',(s*.641,.167,1.808),.019,.017,.064,'gold',gold,True)
    # Thin traceries leave a dark line between the limestone and bough.
    tube('Buttress • trefoil return',[(s*x,-.119,y) for x,y in
        ((.615,1.139),(.591,1.331),(.61,1.415),(.671,1.48))],
        [.045,.053,.032,.013],'gold',aged,6,detail=True)

def arch():
    # A lancet built from radial wedges. Each angle follows the same
    # arch curve, so the joints turn towards its two springing points.
    def cliff(p,f):
        shade=.511+.231*f.normal.z-.146*f.normal.y
        wave=.11*sin(15*p.z+5*p.y)+.071*sin(9*p.z-11*p.x+8*p.y)
        weather=sat(.41+.42*sin(p.y*7+p.x*5+11*p.z)-.071*f.normal.z)
        c=mix('shale','cream',sat(shade+wave))
        return mix(c,'lichen',weather**3*.67)
    def rail(s,t,u,y):
        # t climbs from the jamb to the top, u is the radial section.
        x=(.374+.223*u)*(1.-t**2.03)
        z=1.302+(.706+.296*u)*(1.32*t-.32*t*t)
        return (s*x,y,z)
    for s in (-1,1):
        joints=[0,.212,.398,.586,.747,.892,1.]
        for j,(a,b) in enumerate(zip(joints,joints[1:])):
            rows=[]
            for t in (a+.002,(a+b)/2,b-.003):
                chip=.044 if j==2 and s==1 and t<.412 else 0
                rows.append([rail(s,t,u,-.243+k*.446+(.016 if j==1 else 0)+chip*(.5-k))
                  for u,k in ((.011,.051),(.126,.005),(.883,.005),(.998,.049),(.989,.927),
                  (.908,.961),(.131,.953),(.018,.927))])
            loft('Vault • wedge '+str(j),rows,'stone',carved if j in (1,3) else cliff)
        for j in (1,4):
            t=(.333,.768)[0 if j==1 else 1]
            path=[rail(s,t+dt,u,-.246) for dt,u in
                ((.004,.883),(-.019,.641),(-.014,.577),(-.035,.508),(-.011,.341))]
            tube('Vault • cleft',path,[.004,.006,.006,.004,.002],'stone',ash,4,detail=True)
        tube('Vault • bright hood mould',[rail(s,j/16,.931,-.225) for j in range(17)],
             (.031,.041),'stone',lightstone,7,shape=.57)
        tube('Vault • inner line',[rail(s,j/13,.066,-.251) for j in range(14)],
             (.034,.028),'gold',gold,6,shape=.72)
        tube('Vault • engraved gorge',[rail(s,j/13,.287,-.244) for j in range(14)],
             (.014,.018),'stone',ash,5,shape=.62,detail=True)
        # Cut-out foil with small cusps, and room below for the lantern.
        tube('Vault • openwork petal',[(s*x,-.061,z) for x,z in
             ((.318,1.672),(.29,1.75),(.223,1.828),(.139,1.841),
              (.084,1.879),(.038,1.978),(.0,2.027))],
             [.018,.021,.022,.017,.02,.021,.029],'stone',carved,6)
        tube('Vault • bronze spur',[(s*x,-.085,z) for x,z in
             ((.233,1.826),(.188,1.848),(.169,1.903),(.187,1.942))],
             [.018,.017,.013,.006],'gold',aged,5,detail=True)
        tube('Vault • finial',[(s*.556,.002,z) for z in (1.341,1.496,1.592,1.786)],
             [(.082,.072),(.088,.049),(.053,.058),(.012,.009)],'stone',lightstone,6)
        # Patinated cramps across one repaired break, left unrepeated.
        if s<0:
            for j in (.4,.61):
                tube('Vault • oak clamp',[rail(s,t,.61,-.247) for t in (j-.095,j,j+.095)],
                     [.025,.013,.026],'gold',aged,5,detail=True)
                for t in (j-.094,j+.094):
                    pin('Vault • oak nail',rail(s,t,.61,-.262),.014)
    plate('Vault • key',[(-.088,2.229),(.0,2.31),(.091,2.23),(.079,2.119),
         (0.,1.953),(-.082,2.114)],-.277,.529,'stone',lightstone,.16)
    jewel('Vault • gilt eye',(0,-.287,2.154),.056,.031,.121,'gold',gold,False,7)
    jewel('Vault • enamel',(0,-.314,2.159),.029,.014,.075,'wood','verdigris',True)

def acorn():
    # Nested scales catch the light around the equator. The only light
    # source is a single unbroken shell of stained, luminous glass.
    def light(p,f):
        e=.05+.92*sat((.174-abs(p.x))/.104)*sat((1.555-p.z)/.21)
        return mix('orange','ivory',e)
    first=len(pieces)
    for j in range(5):
        z=1.628+.078*j
        links=[((.031-.025*(j%2))*cos(k*pi/4),-.235+.033*cos(k*pi/4)*(j%2),
                z+.056*sin(k*pi/4)) for k in range(8)]
        tube('Acorn • twisted link',links,.014,'gold',gold,4,closed=True)
    vase('Acorn • seed',[(0,-.237,z,r,r*.928) for z,r in
         ((1.132,.028),(1.198,.089),(1.276,.132),(1.374,.152),
          (1.462,.151),(1.511,.128))],'light',light,14)
    vase('Acorn • cupule',[(0,-.237,z,r,r*.94) for z,r in
         ((1.471,.172),(1.488,.183),(1.539,.161),(1.588,.106),
          (1.606,.058),(1.657,.024))],'gold',aged,12)
    vase('Acorn • rim',[(0,-.237,z,r,r*.949) for z,r in
         ((1.464,.162),(1.481,.188),(1.503,.179),(1.508,.159))],
         'gold',gold,12,detail=True)
    for j in range(12):
        a=pi*j/6.
        def at(k,r,z):return (r*cos(k),-.237+r*.946*sin(k),z)
        tube('Acorn • scale',[at(a,.173,1.488),at(a-.168,.164,1.536),
             at(a,.106,1.59)],[(.018,.013),(.022,.038),(.011,.009)],
             'gold',gold,5,(cos(a),sin(a),0),detail=True)
        if j%3==0:
            tube('Acorn • meridian',[at(a,r,z) for r,z in
                ((.164,1.482),(.159,1.377),(.137,1.273),(.095,1.198),(.025,1.136))],
                [.013,.008,.008,.009,.014],'gold',aged,5,(cos(a),sin(a),0),detail=True)
    jewel('Acorn • pendant',(0,-.237,1.12),.042,.041,.073,'gold',gold,False,7)
    for o in pieces[first:]:o['acorn']=True

def pennant(s):
    # A banner is attached at both ends of its brass rail. Wind catches
    # the free lower half, rolling the far corner around a deep crease.
    rail=[(s*x,-.306,z) for x,z in ((.447,1.365),(.612,1.313),(.749,1.332),(.882,1.393))]
    tube('Banner • bowed rail',rail,[.023,.019,.016,.018],'gold',aged,6)
    tube('Banner • socket',[(s*.467,-.161,1.35),(s*.485,-.314,1.352)],
        (.053,.046),'gold',aged,6,(1,0,0))
    pin('Banner • boss',(s*.485,-.324,1.35),.035,6,gold)
    jewel('Banner • finial',rail[-1],.031,.031,.061,'gold',gold,True)
    first=len(pieces)
    m,n=10,12
    tear=((.01,.098,.248,.186,.129,.097,.035,.009,.216,.077,.002)
          if s<0 else (.068,.121,.231,.117,.062,.135,.27,.146,.212,.111,.018))
    def panel(i,j,back):
        u=j/m;t=i/n
        span=(.738 if s<0 else .634)-tear[j]*(t**3)
        wave=(.172 if s<0 else .203)*t**1.38+.071*sin(4.38*t+s*.26)*t
        x=.526+.272*u+wave+.063*t*sin(4.27*u+3.2*t+s*.68)
        y=-.309-.124*sin(1.7*t)-.109*sin(7.15*u-5.8*t+s*.289)*(.12+t)
        y+=.021*sin(14.*u+4.86*t)*(.62+.47*t)+.007*back
        z=1.311+.055*u-.023*sin(3.14*u)-t*span+.047*sin(3.42*u+4.15*t)*t+t*t*(.15 if s>0 else -.06)*(u-.5)
        return s*x,y,z
    vs=[panel(i,j,k) for k in range(2) for i in range(n+1) for j in range(m+1)]
    block=(n+1)*(m+1);fs=[]
    for base in (0,block):
        for i in range(n):
            for j in range(m):
                a=base+i*(m+1)+j
                fs.append((a,a+1,a+m+2,a+m+1))
    frame=list(range(m))+[j*(m+1)+m for j in range(n)]
    frame+=[n*(m+1)+j for j in range(m,0,-1)]+[j*(m+1) for j in range(n,0,-1)]
    for a,b in zip(frame,frame[1:]+frame[:1]):fs.append((a,b,b+block,a+block))
    def silk(p,f):
        rib=.5+.5*sin(abs(p.x)*33+7.1*p.z-.6*s)
        val=.42-.265*f.normal.y+.098*f.normal.z+.218*rib
        if f.index>=m*n*2:return mix('rust','ember',sat(val*.86))
        if f.index%(m*n)<m:return mix('wine','copper',sat(val*.61))
        return mix('wine','scarlet',sat(val*.93))
    fabric=mesh('Banner • wind-torn scarlet',vs,fs,'cloth',silk)
    fabric['cloth_edge_count']=len(frame)
    for j in (0,10):
        points=[panel(i,j,0) for i in range(8)]
        tube('Banner • edge stitch',[(x,y-.002,z) for x,y,z in points],
             [.003,.004,.004,.004,.003,.003,.002,.001],'gold',gold,4,detail=True)
    for o in pieces[first:]:o['pennant']=True

def tree():
    # Main bole on the left grew through the cracked buttress.
    def timber(name,rows,k=7,detail=False,shade=bark):
        pts=[(x,y,z) for x,y,z,r in rows]
        size=[(r*.812,r) for *p,r in rows]
        tube('Maple • '+name,pts,size,'wood',shade,k,shape=.817,detail=detail)
    timber('old trunk',[(-.74,.204,.149,.161),(-.72,.087,.396,.127),(-.64,-.034,.563,.117),
          (-.582,-.216,.791,.089),(-.532,-.23,.863,.074),(-.419,-.276,.994,.071),
          (-.381,-.259,1.146,.053),(-.397,-.29,1.291,.041),(-.303,-.297,1.451,.024),(-.275,-.268,1.62,.009)],9)
    timber('curl of sapwood',[(-.755,.083,.183,.069),(-.751,-.024,.393,.058),
          (-.69,-.089,.547,.039),(-.603,-.261,.757,.034),(-.531,-.304,.842,.028),
          (-.407,-.329,.989,.017),(-.372,-.314,1.103,.006)],6,True,grain)
    timber('scar',[(-.678,-.093,.598,.035),(-.694,-.164,.683,.042),(-.598,-.21,.787,.031),
          (-.523,-.271,.893,.014),(-.443,-.312,.982,.008)],6,True)
    timber('crossed knee',[(-.759,.099,.381,.092),(-.721,-.052,.352,.106),
          (-.605,-.189,.396,.091),(-.503,-.243,.517,.071),(-.442,-.267,.557,.051),
          (-.381,-.244,.712,.029),(-.395,-.22,.839,.007)])
    timber('split foot',[(-.64,-.173,.397,.082),(-.661,-.31,.261,.067),
          (-.606,-.372,.137,.048),(-.479,-.466,.107,.041),(-.391,-.525,.067,.012)],6)
    timber('raised vein',[(-.581,-.259,.431,.028),(-.494,-.302,.521,.031),
          (-.456,-.319,.538,.021),(-.407,-.299,.619,.009)],5,True,grain)
    timber('bared roots',[(-.733,.124,.254,.121),(-.841,-.058,.179,.087),
          (-.893,-.143,.076,.056),(-.949,-.164,.029,.009)],6)
    timber('first twig',[(-.423,-.257,.949,.046),(-.372,-.261,1.021,.036),
          (-.301,-.233,1.132,.026),(-.282,-.281,1.264,.018),(-.218,-.272,1.327,.007)],6,True)
    timber('second twig',[(-.302,-.244,1.134,.019),(-.249,-.226,1.173,.015),
          (-.223,-.235,1.226,.004)],5,True)
    timber('graft',[(-.386,-.28,1.201,.035),(-.454,-.334,1.312,.034),
          (-.416,-.267,1.468,.027),(-.361,-.312,1.548,.013),(-.331,-.297,1.701,.005)],6,True,grain)
    timber('riven heart',[(-.764,-.018,.429,.032),(-.771,-.08,.543,.046),
          (-.717,-.184,.661,.038),(-.654,-.238,.753,.021),(-.565,-.263,.849,.009)],7,True,grain)
    timber('distant arch',[(-.789,.23,.142,.098),(-.666,.347,.674,.096),
          (-.685,.403,.891,.071),(-.588,.31,1.103,.061),(-.466,.305,1.299,.031),
          (-.43,.217,1.45,.012)],6)
    timber('creep',[(-.703,.282,.306,.072),(-.594,.369,.728,.065),
          (-.574,.407,.845,.058),(-.611,.356,.946,.037),(-.592,.345,1.131,.019),
          (-.489,.297,1.263,.006)],7,True,grain)
    timber('cross-staff',[(-.644,.353,.908,.052),(-.551,.344,.825,.057),
          (-.483,.236,.801,.024),(-.382,.236,.704,.009)],6,True)
    timber('right knee',[(.769,.212,.306,.113),(.649,-.045,.242,.083),(.582,-.256,.265,.067),
          (.542,-.391,.151,.061),(.495,-.468,.067,.032),(.418,-.568,.029,.008)],7)
    timber('right branch',[(.598,-.221,.242,.068),(.503,-.344,.392,.062),
          (.42,-.266,.433,.043),(.389,-.27,.529,.031),(.328,-.236,.623,.02),(.311,-.203,.66,.006)],6)
    timber('right vein',[(.603,-.233,.281,.032),(.538,-.364,.395,.032),
          (.454,-.316,.43,.022),(.393,-.301,.521,.013),(.345,-.279,.603,.003)],6,True,grain)
    timber('right fork',[(.414,-.253,.457,.032),(.426,-.276,.543,.037),(.51,-.293,.676,.027),
          (.538,-.266,.769,.015),(.555,-.27,.953,.006)],5,True,grain)

def undergrowth():
    # Clusters of small, individually folded leaves sit at structural
    # changes in the wood, leaving the centre clear for a moving figure.
    for j,(x,y,z,r) in enumerate(((-.741,-.187,.127,.132),(-.542,-.387,.141,.116),
             (.611,-.302,.139,.135),(.735,.327,.347,.136),(-.743,.338,.192,.119),
             (.367,-.259,.512,.060),(-.414,-.282,.979,.059),(-.621,.281,.766,.069))):
        vase('Moss • broken pad',[(x,y,z-r*.38,r*.74,r*.86),
             (x,y,z,r*1.18,r*.972),(x,y,z+r*.417,r*.52,r*.458)],'leaves',moss,7,.78)
        for i in range(3):
            a=2*pi*i/3+2.28*j
            pts=[(x+u*r*cos(a),y+u*r*sin(a),z+v*r) for u,v in
                ((.019,.103),(.343,.632),(.631,.77),(.934,.625+.49*sin(1.14*j+i)))]
            tube('Ground • woodrush',pts,[.012,.034,.027,.003],'leaves',moss,4,(0,0,1),detail=True)
    for j,(x,y,z,n) in enumerate(((-.319,-.27,1.143,7),(-.237,-.275,1.298,5),
           (.412,-.295,.559,6),(-.69,-.323,.273,7),(.719,-.336,.214,6),
           (-.426,-.287,1.481,5),(.638,.347,.842,5))):
        for i in range(n):
            a=2.*pi*i/n+1.68*j;r=.048*(1.+.273*sin(2.74*i+j))
            v=V((cos(a),-.46+.37*cos(j+i),sin(a)))
            t=V((x,y,z))
            tube('Maple • leaf lobe',[t,t+v*r*.74,t+v*r*1.16,t+v*r*1.68],
                [.009,(.012,.031),(.01,.024),.003],'leaves',
                brush('blood','ember',.89+.21*sin(i*2.14)),4,detail=True)

def main():
    begin('weathered_shrine')
    threshold()
    for s in (-1,1):jamb(s);pennant(s)
    arch();acorn();tree();undergrowth()
    gate=finish()
    master,out=sys.argv[sys.argv.index('--')+1:]
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(master).absolute()),compress=True,relative_remap=False)
    for m in (surfaces['stone'],surfaces['wood']):
        nodes=m.node_tree.nodes
        paint=next(n for n in nodes if n.type=='TEX_IMAGE' and n.image and n.image.name.endswith('-color.png'))
        bs=nodes.get('Principled BSDF')
        m.node_tree.links.new(paint.outputs['Color'],bs.inputs['Base Color'])
        bs.inputs['Base Color'].default_value=(1,1,1,1)
    from gate_lod import prepare_gate
    gate.location=(0,0,0)
    prepare_gate(gate,list(gate.children))
    bpy.ops.object.select_all(action='DESELECT')
    for ob in [gate,*gate.children]:ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(Path(out).absolute()),export_format='GLB',use_selection=True,
        export_animations=False,export_extras=True,export_yup=True,export_vertex_color='ACTIVE',
        export_image_format='JPEG',export_jpeg_quality=85)

if __name__=='__main__':main()
