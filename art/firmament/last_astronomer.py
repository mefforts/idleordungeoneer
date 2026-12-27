"""Rebuild the armillary relic without touching the other Firmament sculptures.

Blender 5.1. Run on Fractured-Firmament.blend, passing a new master path and
the single-module GLB path after --. All coordinates are in local gallery units.
"""
import bpy,bmesh,math,sys,json
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,pi,atan2
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
root=next(o for o in bpy.data.objects if o.get('landmark')=='armillary')
collection=root.users_collection[0]
bpy.context.view_layer.update()
old=[o for o in root.children if o.type=='MESH']
bounds=lambda vs:[[op(v[i] for v in vs) for i in range(3)] for op in (min,max)]
def measure(objs):
    dep=bpy.context.evaluated_depsgraph_get();pts=[]
    for obj in objs:
        o=obj.evaluated_get(dep);m=o.to_mesh()
        pts.extend(o.matrix_local@v.co for v in m.vertices)
        o.to_mesh_clear()
    return bounds(pts)
limits=measure(old)
rest={o.get('landmark'):len(o.children) for o in bpy.data.objects if o.get('landmark') and o!=root}
for o in old:
    me=o.data;bpy.data.objects.remove(o,do_unlink=True)
    if not me.users:bpy.data.meshes.remove(me)
root['sidereal']=True
def ink(h):
    return V(tuple((int(h[i:i+2],16)/255.)**2.15 for i in (0,2,4)))
def swatch(name,rough,metal,em=None):
    name='Sidereal • '+name
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes=True;m.use_backface_culling=True
    nodes=m.node_tree.nodes;nodes.clear()
    out=nodes.new('ShaderNodeOutputMaterial');bs=nodes.new('ShaderNodeBsdfPrincipled')
    paint=nodes.new('ShaderNodeVertexColor');paint.layer_name='Pigment'
    m.node_tree.links.new(paint.outputs['Color'],bs.inputs['Base Color'])
    m.node_tree.links.new(bs.outputs[0],out.inputs['Surface']);out.location=(370,0);paint.location=(-280,0)
    bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
    if em:
        bs.inputs['Emission Color'].default_value=(*ink(em[0]),1)
        bs.inputs['Emission Strength'].default_value=em[1]
    return m
mats={'marble':swatch('Star-weathered marble',.77,.02),
      'bronze':swatch('Crown bronze',.40,.67),
      'lapis':swatch('Lapis enamel',.48,.23),
      'edge':swatch('Azurite heart',.27,.11,('09cee6',.603)),
      'ice':swatch('Silver fire',.23,.11,('96fbff',1.07))}
pigments={k:ink(v) for k,v in {
 'onyx':'172137','cut':'252a43','lit':'b1aea2','vein':'3a4b68',
 'brass':'d39754','gold':'ffce78','shine':'ffeab7','copper':'985431','dark':'492e37',
 'enamel':'22425a','blue':'467284','verdigris':'347478','jewel':'066890',
 'aqua':'39dcf1','sky':'94faff','star':'d8ffff'}.items()}
pieces=[]
def mix(a,b,t):return a*(1.-t)+b*t
def pigment(c):return pigments[c] if isinstance(c,str) else V(c)
def add(name,verts,faces,role,color,detail=False,smooth=False):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges),name
    assert all(f.calc_area()>1e-10 for f in bm.faces),name
    bm.to_mesh(me);bm.free()
    me.materials.append(mats[role])
    ca=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='CORNER')
    for face in me.polygons:
        face.use_smooth=smooth
        for loop in face.loop_indices:
            idx=me.loops[loop].vertex_index
            point=me.vertices[idx].co
            if callable(color):c=pigment(color(point,face,idx))
            else:c=pigment(color)
            ca.data[loop].color=(*c,1.)
    me.color_attributes.active_color=ca
    o=bpy.data.objects.new(name,me);collection.objects.link(o);o.parent=root
    o['sidereal_detail']=bool(detail)
    pieces.append(o);return o
def loft(name,rings,role,color,detail=False,closed=False,smooth=False):
    count=len(rings);n=len(rings[0]);assert n>=3 and all(len(q)==n for q in rings)
    vs=[p for ring in rings for p in ring];faces=[]
    for k in range(count if closed else count-1):
        for i in range(n):
            a,b=k*n,((k+1)%count)*n;j=(i+1)%n
            faces.append((a+i,a+j,b+j,b+i))
    if not closed:
        faces.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))])
    return add(name,vs,faces,role,color,detail,smooth)
def points(n,power=1.,phase=0.):
    def h(x):return math.copysign(abs(x)**power,x)
    return [(h(cos((j+phase)*2*pi/n)),h(sin((j+phase)*2*pi/n))) for j in range(n)]
def contour(name,sections,role,color,n=8,shape=.73,phase=.5,detail=False,chip=None):
    rings=[]
    for k,(x,y,z,rx,ry,*skew) in enumerate(sections):
        ring=[]
        for j,(a,b) in enumerate(points(n,shape,phase)):
            p=V((x+a*rx,y+b*ry,z+(skew[0]*a if skew else 0.)+(skew[1]*b if len(skew)>1 else 0.)))
            if chip:p+=V(chip(k,j))
            ring.append(p)
        rings.append(ring)
    return loft(name,rings,role,color,detail)
def sweep(name,path,r,role,col,n=6,normal=(0,-1,0),detail=False,shape=1.,closed=False):
    path=[V(p) for p in path];ref=V(normal).normalized();rings=[]
    for i,p in enumerate(path):
        t=(path[(i+1)%len(path) if closed else min(i+1,len(path)-1)]-path[i-1 if closed else max(i-1,0)]).normalized()
        u=ref-t*t.dot(ref)
        if u.length<.005:u=t.orthogonal()
        u.normalize();v=t.cross(u)
        rad=r[i] if isinstance(r,list) else r
        w,d=rad if isinstance(rad,tuple) else (rad,rad)
        rings.append([p+u*(a*w)+v*(b*d) for a,b in points(n,shape,.5 if shape<1 else 0.)])
    return loft(name,rings,role,col,detail,closed)
def gem(name,p,w,d,h,role='ice',color='star',detail=False):
    x,y,z=p
    return contour(name,[(x,y,z-h,w*.12,d*.12),(x,y,z-.17*h,w,d),(x,y,z+.21*h,w*.94,d*.93),
        (x,y,z+h,w*.09,d*.09)],role,color,5,1.,.25,detail)
def marble(p,f,i):
    # Dark layered stone on the heel shifts to cool silver at the knuckles.
    a=.14+.363*p.z+.32*f.normal.z-.163*f.normal.y
    a+=.060*sin(p.z*37.+9.*p.x-7.*p.y)+.052*sin(p.z*14.-8.*p.x+5.*p.y)
    c=mix(pigments['cut'],pigments['lit'],min(1.,max(.0,a*.9)))
    if f.normal.z<-.22:c=mix(c,pigments['vein'],.69)
    return c
def gold(p,f,i):
    a=.21+.524*f.normal.z-.16*f.normal.y+.067*sin(23*p.x+6*p.z)
    return mix(pigments['copper'],pigments['shine'],min(.92,max(.04,a)))*(.90-.09*cos(7*p.z+4*p.y))

# Broken arm, heel of the hand, pads of the palm and four knuckle columns.
def gauntlet():
    contour('01 Plinth • broken basalt sleeve',[
        (-.015,.02,.018,.59,.45),(-.015,.02,.086,.62,.46),
        (-.025,.02,.161,.53,.406),(-.026,.02,.235,.483,.345,-.054,.03)],
        'marble','vein',9,.68,.15)
    contour('02 Plinth • exposed cut',[
        (-.01,.02,.121,.578,.427,-.014),(-.025,.023,.139,.588,.43,-.014),
        (-.025,.023,.191,.527,.401,-.028),(-.026,.02,.206,.49,.354,-.037)],
        'bronze',gold,10,.69,.1)
    contour('03 Wrist • chipped talus',[
        (.008,.02,.15,.46,.36),(.01,.0,.257,.412,.366,-.038),
        (.023,-.03,.435,.352,.295,-.061),(.025,-.054,.578,.323,.285,-.04),
        (.01,-.08,.685,.355,.305,-.048)],
        'marble',marble,10,.79,.18,chip=lambda i,j:{(1,5):(-.04,.02,.075),(1,8):(-.033,.038,.022),(2,7):(.016,-.024,.018),(3,0):(.031,.005,-.063)}.get((i,j),(0,0,0)))
    for i,(z,w,h) in enumerate([(.332,.397,.349),(.468,.373,.31)]):
        contour('04 Wrist • bronze binding '+str(i+1),[(.021,-.025,z+a,w+b,h+b,-.056,.016)
            for a,b in ((-.05,-.013),(-.04,.009),(.021,.01),(.036,-.011))],
            'bronze',gold,12,.73,.27)
    contour('05 Wrist • shadow between flanges',[(.02,-.025,z,w,h,-.055) for z,w,h in
        ((.349,.393,.343),(.408,.37,.32),(.448,.367,.313))],'lapis','enamel',12,.74,.26)
    gem('06 Wrist • buckle',(.018,-.382,.393),.139,.06,.152,'bronze',gold)
    gem('06 Wrist • vitreous rivet',(.018,-.447,.39),.069,.034,.084,'lapis','verdigris')
    # Volar palm. Pinky heel narrows earlier than the heel below the thumb.
    contour('07 Palm • heel, hollow and metacarpals',[
        (.018,-.085,.484,.319,.27,-.047),(.016,-.069,.604,.365,.308,-.048),
        (.01,-.021,.715,.434,.333,-.022),(.025,.005,.844,.504,.327,.022),
        (.051,.041,.965,.554,.306,.02),(.059,.068,1.05,.534,.265,.011),
        (.043,.117,1.107,.425,.181,-.021)],'marble',marble,16,.77,.5,
        chip=lambda k,j:{(5,8):(.04,.026,-.02),(3,11):(.018,.022,-.007),(4,10):(.009,.03,.008),
                          (5,1):(.04,-.007,.008)}.get((k,j),(0,0,0)))
    contour('08 Palm • thenar eminence',[
        (-.113,-.18,.601,.162,.145),(-.204,-.208,.703,.257,.173),
        (-.248,-.218,.818,.278,.209),(-.302,-.222,.932,.243,.19),
        (-.326,-.232,1.024,.14,.134)],'marble',marble,10,.85,.19)
    contour('09 Palm • little finger heel',[
        (.179,-.14,.667,.169,.151),(.259,-.139,.784,.183,.182),
        (.328,-.093,.885,.198,.16),(.41,-.061,1.006,.139,.12)],'marble',marble,9,.86,.12)
# Relaxed but weight-bearing. The thumb catches a lost fragment of the cradle.
# Long middle and ring fingers curl behind the pointer. Small rotations of each
# actual phalanx produce a stagger of carved knuckles in the tilted game camera.
def hand():
    gauntlet()
    digits=[
     ('Thumb',(-.326,-.196,.832),(-.574,-.328,1.011),(-.731,-.397,1.222),(-.683,-.419,1.438),.190),
     ('Pointer',(-.316,.049,.952),(-.494,.166,1.284),(-.672,.112,1.514),(-.74,-.061,1.646),.156),
     ('Middle',(-.077,.15,1.),(-.143,.379,1.282),(-.297,.407,1.495),(-.483,.291,1.596),.157),
     ('Ring',(.188,.107,1.003),(.343,.363,1.244),(.499,.352,1.43),(.571,.191,1.582),.145),
     ('Little',(.427,.021,.948),(.652,.05,1.082),(.835,.014,1.25),(.899,-.109,1.412),.129)]
    for i,(name,p0,p1,p2,p3,r) in enumerate(digits):
        joints=list(map(V,(p0,p1,p2,p3)))
        normal=V((.025*(i-2),-1.,-.21)).normalized()
        for j in range(3):
            a,b=joints[j],joints[j+1];t=(b-a).normalized()
            s=r*(1.,.861,.741)[j]
            closed=j==2
            path=[a-.028*t,a+.026*t,mix(a,b,.59),b-.046*t,b-.016*t,b+.012*t]
            size=[(.75,.75),(1.,1.),(.91,.82),(.933,.912),(.86,.89),(.71,.745)]
            if closed:size=[(.72,.81),(.983,1.),(.956,.91),(.88,.837),(.714,.737),(.363,.327)]
            sweep('12 '+name+' • phalanx '+str(j+1),path,[(s*x,s*y) for x,y in size],
                  'marble',marble,10,normal,shape=.71)
            if j<2:
                # Deep carved separation, then fitted bronze braces on damaged joints.
                sweep('13 '+name+' • incised knuckle '+str(j+1),[b-.024*t,b+.013*t],
                      s*.815,'lapis','onyx',8,normal,shape=.74)
                if (i+j)%2==0:
                    sweep('14 '+name+' • repair ferrule', [b-.084*t,b-.076*t,b-.038*t,b-.029*t],
                          [s*.875,s*1.03,s*1.045,s*.905],'bronze',gold,8,normal,shape=.67)
                    sweep('14 '+name+' • pinched copper edge',[b-.043*t,b-.032*t],s*1.031,
                          'bronze','shine',8,normal,detail=True,shape=.68)
            if j==2:
                n=(normal-t.dot(normal)*t).normalized()
                pts=[mix(a,b,k)+s*f*n for k,f in ((.24,.83),(.44,.91),(.78,.865),(.92,.693))]
                sweep('15 '+name+' • polished nail',pts,[(s*.08,s*.48),(s*.12,s*.61),
                      (s*.12,s*.60),(s*.065,s*.392)],'marble','lit',7,n,detail=True,shape=.7)
        if i in (0,3):
            a,b=joints[0],joints[1]
            sweep('16 '+name+' • gilded scar',[mix(a,b,k)+V((x,-r*.89,z)) for k,x,z in
                [(0,.01,0),(.41,-.018,.03),(.53,.037,.007),(.86,.011,.033)]],
                [.008,.015,.013,.006],'bronze','gold',6,detail=True)
    contour('17 Lower clevis • fluted enamel',[
        (.0,.023,1.026,.28,.276),(.0,.023,1.102,.254,.249),(.0,.019,1.26,.197,.169),
        (.0,.005,1.306,.235,.184)],'lapis','enamel',12)
    for i,z in enumerate([1.084,1.252]):
        contour('18 Bronze retaining collar '+str(i),[(.0,.013,z+k,.268-j,.209-j) for k,j in
            ((-.012,.023),(.0,0.),(.028,0.),(.037,.016))],'bronze',gold,12)

# The old astronomer's broken instrument. The outer equinox scale is deliberately
# missing its eastern quadrant. The second ring traces a planet on its inclined
# orbit. Both have unobstructed lines of sight through to the hanging crystal.
C=V((0,-.017,2.173))
U=V((.991,.049,.123)).normalized()
W=V((-.131,.282,.95)).normalized()
W=(W-U*U.dot(W)).normalized()
N=U.cross(W).normalized()
def pole(angle):
    a=angle*pi/180
    return U*cos(a)+W*sin(a)
def meridian(a,r=.91,recess=0.):
    return C+r*pole(a)+recess*N
def steps(a,b,n):return [a+(b-a)*i/n for i in range(n+1)]
def dial():
    lo,hi=44,370
    for j,(a,b) in enumerate([(44,96),(96.7,159.2),(160.,223.4),(224.,293.7),(294.6,370.)]):
        angles=steps(a,b,round((b-a)/5))
        # Solid segments with bevel-lit brass lips bordering the dark enamel.
        sweep('19 Meridian • lapis plate '+str(j+1),[meridian(k) for k in angles],
            (.091,.088),'lapis',lambda p,f,i:mix(pigments['onyx'],pigments['blue'],
                min(1.,.40+.25*f.normal.z-.10*f.normal.y+.13*sin(8*p.x-3*p.z))),
            8,N,shape=.36)
        for r in (.824,.997):
            sweep('20 Meridian • rolled lip',[meridian(k,r,.039) for k in angles],
                (.071,.026),'bronze',gold,6,N,shape=.66)
        if j:
            sweep('21 Meridian • plate tongue',[meridian(a+k,.909,.019) for k in (-2.,-.73,.09,.78)],
                [(.10,.092),(.12,.113),(.12,.11),(.101,.093)],'bronze',gold,8,N,shape=.42)
        # Each fracture has its own matching bronze stitch on the outer back.
        for t in (-.6,2.2):
            if not j:continue
            gem('22 Meridian • rivet',meridian(a+t,.91,.126),.028,.028,.027,'bronze','shine',True)
    # Alternate fine and coarse readings in trios, leaving the main four
    # cardinal watches unfilled for the jewelled bearings.
    for k in range(10,74):
        a=k*5.
        if min(abs(a-p) for p in (90,180,270,360))<9:continue
        r=.868 if k%3==0 else .916
        w=.022 if k%3==0 else .012
        sweep('23 Meridian • inscription', [meridian(a,r,.094),meridian(a,.974,.094)],
              [(.009,w*.44),(.012,w)],'bronze','shine' if k%3==0 else 'brass',
              4,N,shape=.33,detail=True)
    for a,end in [(lo,-1),(hi,1)]:
        def tip(k,r,d):return meridian(a+end*k,r,d)
        sweep('24 Fracture • bent crescent',[tip(k,r,0) for k,r in [(0,.91),(4,.92),(8,.94),(11,.956)]],
            [(.103,.077),(.071,.062),(.045,.026),(.009,.008)],'bronze',gold,7,N,shape=.67)
        sweep('24 Fracture • snapped scale',[tip(k,r,.021) for k,r in [(0,.84),(2,.827),(5,.812)]],
            [(.05,.034),(.05,.033),(.008,.012)],'lapis','verdigris',6,N,detail=True)
    for i,a in enumerate([90.,180.,270.,360.]):
        # Bosses are turned on the normal to the inclined meridian. The
        # four prongs are shaped differently along and across the dial.
        p=meridian(a,.919)
        sweep('25 Crown • hub '+str(i),[p+N*d for d in (-.141,-.094,.096,.139)],
              [.072,.123,.159,.122],'bronze',gold,9,pole(a))
        for j in range(4):
            v=pole(a+90*j);h=[.244 if not i else .20,.205,.168,.209][j]
            sweep('26 Crown • petal',[p+N*d+v*t*h for t,d in [(0,.112),(.493,.136),(1.,.123)]],
                [(.043,.093),(.048,.052),(.008,.007)],'bronze',gold,6,N,shape=.78)
        sweep('27 Crown • cabochon',[p+N*d for d in (.134,.163,.208)],
            [.085,.091,.038],'lapis','verdigris' if i!=2 else 'blue',8,pole(a))
        gem('28 Crown • catch light',p+N*.208+.018*W-.01*U,.031,.009,.036,'bronze','shine',True)
    # Lost segments remain in the relic's aura.
    for i,(a,r,z,h) in enumerate([(18,.782,-.02,.064),(25,.907,.025,.052),(21,1.006,-.024,.036)]):
        gem('29 Fracture • suspended bronze',meridian(a,r,z),h,.058,h*1.43,'bronze',gold,i>0)

def orbit():
    u=V((1.118,.081,-.533));v=V((.377,.636,.248))
    f=u.cross(v).normalized()
    def pos(a,d=0,r=1.):
        return C+f*d+(u*cos(a*pi/180.)+v*sin(a*pi/180.))*r
    body=steps(0,360,52)[:-1]
    sweep('30 Ecliptic • curved spar',[pos(a) for a in body],(.041,.044),'bronze',gold,7,f,closed=True)
    sweep('31 Ecliptic • azurite capillary',[pos(a,.035,1.025) for a in body],.015,
          'lapis','verdigris',5,f,closed=True,detail=True)
    for j,(a,b) in enumerate([(18,77),(172,221),(288,348)]):
        angles=steps(a,b,10)
        sweep('32 Ecliptic • declination weight',[pos(k) for k in angles],
            [(.045,.033) if i in (0,10) else (.058,.068) for i in range(11)],
            'bronze',gold,7,f,shape=.39)
        sweep('33 Ecliptic • inset strip',[pos(k,.056) for k in angles[1:-1]],
            (.008,.029),'lapis','enamel',5,f,shape=.64,detail=True)
    for i,a in enumerate([138,240,330]):
        # A different orbit for each of three lost moons.
        p=pos(a);size=[.065,.104,.081][i]
        gem('34 Lost moon • collar',p,size*1.04,size*1.04,size*.86,'bronze',gold)
        gem('35 Lost moon • cut stone',p+f*size*.54,size*.8,size*.82,size*1.24,'lapis','verdigris')
        gem('36 Lost moon • gold tip',p+V((0,0,size*1.09)),size*.32,size*.28,size*.42,'bronze',gold,True)
        if i==1:
            # Small suspended plumb on the lower rim.
            q=p+V((-.031,-.01,-.208))
            sweep('37 Lost moon • thread',[p,q],.014,'bronze',gold,5,f)
            gem('38 Lost moon • plumb',q,.052,.043,.114,'bronze',gold)
    # Locking fork where the two instrument planes meet.
    crossing=180*atan2(-f.dot(U),f.dot(W))/pi
    for angle in (crossing,crossing+180):
        end=meridian(angle,.947,.005)
        a=min(range(360),key=lambda k:(pos(k)-end).length)
        start=pos(a)
        sweep('39 Yoke • tie', [start,mix(start,end,.21),mix(start,end,.7),end],
            [.039,.063,.054,.032],'bronze',gold,7,N)

def fire():
    # Large, clear core. Only these concentric cuts emit, so the renderer
    # can recover the actual centre of light on either distance tier.
    x,y,z=C+N*.093-.059*U
    def scale(p,f,i):
        q=i%7
        return mix(pigments['jewel'],pigments['sky'],min(1.,.038+.142*(q%3)+.52*max(.0,f.normal.z)))
    core=contour('40 Star • exposed prismatic core',[
        (x+.014,y+.086,z-.478,.014,.019),(x-.015,y+.048,z-.202,.261,.211),
        (x,y,z+.067,.324,.272),(x+.012,y+.032,z+.186,.288,.22),
        (x+.057,y+.107,z+.472,.017,.01)],'edge',scale,7,.95,.15)
    core.data.materials.append(mats['lapis'])
    for facet in core.data.polygons:
        if facet.normal.z<-.24 and abs(facet.normal.x)>.66:facet.material_index=1
    # A raised four-rayed caustic on the camera-facing facet.
    center=V((x,y,z+.039))+N*.254
    gem('41 Star • lit heart',center,.121,.072,.212,'ice','star')
    for j,a in enumerate([86,176,266,356]):
        v=pole(a);size=[.301,.199,.287,.167][j]
        sweep('42 Star • fire ray',[center+v*d*size+N*t for d,t in [(0,.006),(.48,.016),(1.,-.072)]],
            [(.041,.099),(.037,.039),(.008,.008)],'ice','sky',6,N)
    for i,(a,r,s) in enumerate([(38,.299,.034),(225,.266,.038),(-28,.301,.023)]):
        gem('43 Star • scintillation',center+pole(a)*r-N*.09,s,s*.85,s*1.6,'ice','star',True)

# Carved cracks and the metal inlays follow the actual chisel planes of the
# heel. Interpolate on each short leg, on both sides of a branch. No decals.
def restoration():
    from mathutils.bvhtree import BVHTree
    stone=[o for o in pieces if o.data.materials[0]==mats['marble']]
    surface=[]
    for o in stone:
        bm=bmesh.new();bm.from_mesh(o.data);surface.append(BVHTree.FromBMesh(bm));bm.free()
    def trace(x,z,back):
        sign=1 if back else -1
        start=V((x,sign*2,z));direction=V((0,-sign,0))
        hits=[t.ray_cast(start,direction) for t in surface]
        return min((r[0] for r in hits if r[0] is not None),key=lambda a:sign*(2*sign-a.y))
    def flaw(name,path,fill=False,back=False,thick=1.):
        side=1 if back else -1
        line=[]
        for (x,z),(v,h) in zip(path,path[1:]):
            steps=max(1,math.ceil(math.hypot(x-v,z-h)/.049))
            for i in range(steps):
                line.append(trace(mix(x,v,i/steps),mix(z,h,i/steps),back))
        line.append(trace(*path[-1],back))
        n=len(line)
        def widths(i):return [.33,.58,.78,1.][min(i,n-1-i,3)]*thick
        sweep(name+' • incision',line,[(.009,.019*widths(j)) for j in range(n)],
            'lapis','onyx',5,(0,side,0),detail=True,shape=.74)
        if fill:
            sweep(name+' • brass', [p+V((0,side*.008,0)) for p in line],
                [(.007,.011*widths(j)) for j in range(n)],'bronze',gold,5,(0,side,0),detail=True)
    flaw('44 Palm',[(-.343,.661),(-.204,.778),(-.159,.902),(-.057,.973),(.071,1.041)],True,thick=1.54)
    flaw('45 Palm fork',[(-.204,.778),(-.31,.835),(-.351,.918),(-.433,.964)],True,thick=.8)
    flaw('46 Missing inlay',[(.371,.933),(.275,.89),(.216,.793),(.169,.778),(.151,.728)],thick=.67)
    flaw('47 Pin crack',[(.275,.89),(.257,.959),(.141,1.027)],thick=.53)
    flaw('48 Basal split',[(.245,.687),(.207,.621),(.266,.542),(.291,.492)],True,thick=.87)
    flaw('49 Carpal scar',[(-.336,.869),(-.22,.859),(-.071,.747),(.02,.719),(.101,.625),(.124,.523)],True,True)
    flaw('50 Carpal scar',[(-.195,1.09),(-.107,.894),(-.167,.826)],False,True,.59)
    flaw('51 Thumb seam',[(-.743,1.372),(-.689,1.294),(-.701,1.229)],True,False,.85)
    for i,(x,z) in enumerate([(-.264,.724),(-.188,.847),(-.139,.926)]):
        pts=[trace(x+a,z+b,False) for a,b in ((-.049,.021),(0,0),(.052,-.026))]
        sweep('52 Palm • butterfly key '+str(i),[q+V((0,-.019,0)) for q in pts],
            [(.015,.022),(.015,.012),(.015,.022)],'bronze',gold,6,detail=True,shape=.56)
        for q in (pts[0],pts[-1]):
            gem('53 Palm • key stud',q+V((0,-.027,0)),.013,.014,.014,'bronze','brass',True)
    # Remains of the original cuff links, a pair of seven-point arcs.
    for side in (-1,1):
        def cuff(x,z,y=0):
            return V((.018+side*x,-.379+.31*x+.44*(x-.11)**2+y,.379+z-.131*x*side))
        sweep('54 Cuff • enamel wing',[cuff(x,z) for x,z in ((.079,-.009),(.147,0),(.23,.02),(.291,.044))],
              [(.033,.035),(.044,.068),(.038,.048),(.023,.008)],'lapis','verdigris',6,detail=True)
        sweep('55 Cuff • wing shoulder',[cuff(x,z,-.025) for x,z in ((.079,-.016),(.147,-.048),(.228,-.007),(.291,.045))],
              [.013,.016,.016,.008],'bronze',gold,6,detail=True)
        gem('56 Cuff • wing pivot',cuff(.153,.013,-.043),.037,.018,.049,'bronze','gold',True)
    # Geological chipping on the severed lower edge. The fracture line and
    # the lip alternate, giving a real chipped contour even in backlight.
    for k,(a,b) in enumerate([(-144,-116),(-111,-61),(-57,-35),(-33,8),(21,76),(89,134)]):
        pts=[]
        for t in steps(a,b,5):
            f=t*pi/180;pts.append((-.015+.606*cos(f),.02+.45*sin(f),.081+.008*sin(18*f)))
        sweep('57 Plinth • cleaved edge',pts,[(.023,.019),(.029,.029),(.023,.033),
                (.021,.018),(.036,.026),(.02,.011)],'marble','cut' if k%3==0 else 'vein',5,(0,0,1),detail=True)

def sculpture():
    hand();restoration();dial();orbit();fire()
    bpy.context.view_layer.update()
    lo,hi=map(V,limits);a,b=map(V,measure(pieces))
    for obj in pieces:
        for v in obj.data.vertices:
            v.co=V(tuple(lo[i]+(v.co[i]-a[i])*(hi[i]-lo[i])/(b[i]-a[i]) for i in range(3)))
        obj.data.update()
    bpy.context.view_layer.update()
    box=measure(pieces)
    assert max(abs(x-y) for p,q in zip(limits,box) for x,y in zip(p,q))<1e-5
    assert rest=={o.get('landmark'):len(o.children) for o in bpy.data.objects if o.get('landmark') and o!=root}
    print('Meridian',json.dumps({'bounds':box,'parts':len(pieces),'other':len(rest),'rawTris':sum(len(o.data.loop_triangles) for o in pieces)}),flush=True)
if __name__=='__main__':
    sculpture()
    master,out=sys.argv[sys.argv.index('--')+1:]
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(master).absolute()),compress=True)
    from export_firmament import export_gallery
    export_gallery({'armillary':root},str(Path(out).absolute()))
