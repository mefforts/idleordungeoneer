"""Hand-directed Blackglass face/helm refinement on the current native master.
Coherent orbital mapping includes the connected skin, seated corneas, iris,
lashes, brows and alar/mouth surfaces. Original weights and UVs are untouched.
The metal cheek relief is fitted to the actual articulated cheek plate.
"""
import sys,os,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.path.dirname(__file__))
from core import *
rest()
assert not rig.get('visage_finish_v2')
def ss(a,b,x):return smooth((x-a)/(b-a))
def oval(x,z,cx,cz,rx,rz):return exp(-((x-cx)/rx)**2-((z-cz)/rz)**2)
def segment_distance(x,z,a,b):
    dx=b[0]-a[0];dz=b[1]-a[1];t=max(0.,min(1.,((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz)))
    return math.hypot(x-a[0]-t*dx,z-a[1]-t*dz)

def face_form(p):
    x,y,z=p;s=-1 if x<0 else 1;ax=abs(x);front=ss(.014,.047,-y)
    cx=s*.0375;cz=1.6826+(s>0)*.0006;u=(x-cx)/.022
    mid=cz+s*u*.0038;v=z-mid
    orbital=(1-ss(.020,.035,abs(x-cx)))*(1-ss(.009,.024,abs(v)))*front
    # Retract the entire orbital plane, taper the actual aperture, and reduce
    # the excessive convex center of the old lens without separating the lid.
    dy=(.0033+.0022*oval(x,z,cx,cz,.016,.010))*orbital
    dz=(-.105*v+.00125*s*u)*orbital
    dx=(x-cx)*.018*orbital
    # A deliberately angular but less pointed nasal profile.
    dy+=(.0038*oval(x,z,0,1.643,.013,.009)-.0015*oval(x,z,0,1.665,.011,.017))*front
    dx+=x*.035*oval(x,z,0,1.638,.019,.008)*front
    # Soft mandibular transition and confident asymmetry at the corners.
    dx-=s*.0017*oval(ax,z,.046,1.606,.024,.018)*front
    dy-=.0010*oval(ax,z,.041,1.604,.020,.018)*front
    dz+=.0011*oval(x,z,.018,1.612,.008,.006)*front-.00035*oval(x,z,-.021,1.611,.010,.007)*front
    return Vector((x+dx,y+dy,z+dz))

head=[]
for o in bpy.data.objects:
    if o.type!='MESH' or o.get('asset_set')!='base' or o.get('equip_slot')!='head' or 'Pinna' in o.name:continue
    for v in o.data.vertices:v.co=face_form(v.co)
    pig=o.data.color_attributes.get('Pigment')
    if 'craniofacial sculpture' in o.name:
        # A tiny old oblique cut and non-uniform warm/cool skin planes. The
        # shallow scar is sculpted into the continuous skin, not a floating decal.
        for v in o.data.vertices:
            x,y,z=v.co;front=ss(.018,.055,-y)
            scar=segment_distance(x,z,(.042,1.650),(.061,1.635))
            nick=exp(-(scar/.00085)**2)*front
            v.co.y+=.00048*nick
            if pig:
                c=np.array(pig.data[v.index].color);a=abs(x)
                blush=oval(a,z,.044,1.648,.026,.014)*front
                shade=oval(a,z,.041,1.668,.023,.007)*front
                lip=oval(x,z,0,1.609,.018,.0042)*front
                nose=oval(x,z,0,1.640,.016,.007)*front
                jaw=oval(a,z,.045,1.600,.020,.019)*front
                c[:3]+=np.array([.026,.007,.006])*blush
                c[:3]+=np.array([-.013,-.017,-.006])*shade
                c[:3]+=np.array([.025,-.008,-.004])*lip
                c[:3]+=np.array([.012,-.002,-.004])*nose
                c[:3]+=np.array([-.008,-.009,-.003])*jaw
                c[:3]+=np.array([-.040,-.065,-.045])*nick
                # Five individually placed, restrained sun-freckles.
                for fx,fz,w in [(-.025,1.649,.0011),(-.031,1.646,.0008),(-.038,1.647,.001),(.025,1.651,.0008),(.033,1.649,.001)]:
                    c[:3]-=np.array([.032,.048,.049])*oval(x,z,fx,fz,w,w)*front
                c[:3]=np.clip(c[:3],.007,.98);pig.data[v.index].color=c
    elif 'Jade iris' in o.name:
        # Darker outer limbus and vivid jade interior. Preserve the cropped
        # fitted disc and its existing pigment rather than replacing the eye.
        center=sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices)
        for v in o.data.vertices:
            v.co.x=center.x+(v.co.x-center.x)*1.045
            v.co.z=center.z+(v.co.z-center.z)*1.035
            if pig:
                c=np.array(pig.data[v.index].color);r=math.hypot((v.co.x-center.x)/.014,(v.co.z-center.z)/.008)
                c[:3]*=1-.12*ss(.62,.97,r);c[1]=min(1,c[1]*1.08);c[2]=min(1,c[2]*1.025);pig.data[v.index].color=c
    elif 'Intent brow' in o.name or 'upper lash margin' in o.name:
        # Hold an intent gaze; the tail thins, preserving weighted facial loops.
        for v in o.data.vertices:
            x,y,z=v.co
            if 'Intent brow' in o.name:v.co.z-=.0008*oval(abs(x),z,.017,1.705,.012,.010)
    o.data.update();head.append(o)
assert len(head)>=11

# Align the local blink axis with the newly fitted canthus line. Only the
# existing two facial control pivots move; all limb/cloth/weapon bones remain.
bpy.ops.object.select_all(action='DESELECT');rig.hide_set(False);rig.hide_viewport=False
rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
for s,side in [(-1,'L'),(1,'R')]:
    b=rig.data.edit_bones['face.eye.'+side];cx=s*.0375;cz=1.6826+(s>0)*.0006
    a=face_form(Vector((cx-.021,-.064,cz-s*.0038)));q=face_form(Vector((cx+.021,-.064,cz+s*.0038)))
    slope=(q.z-a.z)/(q.x-a.x);b.head=face_form(b.head.copy());b.tail=b.head+Vector((-slope,0,1)).normalized()*.018;b.align_roll(Vector((0,-1,0)))
bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False);bpy.context.view_layer.update()

# Retain the actual existing 32-section sculpted locks; improve the value
# rhythm and the close-cropped nape instead of duplicating ribbon meshes.
hair=0
for o in bpy.data.objects:
    if o.type!='MESH' or not o.get('asset_set'):continue
    name=o.name.lower()
    is_hair=(o.get('asset_set')=='base' and o.get('equip_slot')=='hair' and 'hair •' in name) or (o.get('equip_slot')=='headgear' and ('fitted ' in name and any(k in name for k in ['fringe','forelock','swept dominant','temple'])))
    if not is_hair:continue
    pig=o.data.color_attributes.get('Pigment')
    silver='silver' in name
    close='close crown' in name
    o.data.update()
    for v in o.data.vertices:
        x,y,z=v.co;ang=math.atan2(y-.008,x)
        fade=ss(1.654,1.719,z)
        # Short, directionally combed undercut. The geometry is shallow enough
        # to stay inside every original headwear mount.
        if close:
            grain=.5+.5*sin(ang*66+z*92+.32*sin(ang*17))
            amp=.00029*(1-fade)*sin(pi*ss(1.658,1.723,z))
            v.co+=v.normal*amp*grain
        else:
            grain=.5+.5*sin(v.index%32*math.tau/32*9+.22*sin(v.index//32*.47))
        if pig:
            c=np.array(pig.data[v.index].color)
            if silver:
                c[:3]*=.85+.12*fade+.045*grain
                c[:3]+=np.array([-.012,-.005,.008])*(1-fade)
            else:
                c[:3]*=.77+.17*grain+.12*fade
                if close:c[:3]+=np.array([.010,.009,.008])*(1-fade)
            c[:3]=np.clip(c[:3],.003,.94);pig.data[v.index].color=c
    o.data.update();hair+=1
skin=bpy.data.materials.get('Oathbound • hand-placed complexion')
if skin:
    bs=skin.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.69;bs.inputs['Specular IOR Level'].default_value=.23
hairmat=bpy.data.materials.get('Oathbound • charcoal ink hair, directional lacquer')
if hairmat:
    bs=hairmat.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.72;bs.inputs['Specular IOR Level'].default_value=.25

def cheek_form(p,s):
    x,y,z=p;low=1-ss(1.610,1.675,z)
    near=gauss(y,-.028,.047)
    return Vector((x-s*.0090*low,y-.012*near*low+.005*gauss(y,.047,.03)*low,z-.0075*near*low))
def fit_cheek(plate,s):
    # Object geometry is in the authored armature's bind coordinates.
    v=[q.co.copy() for q in plate.data.vertices];plate.data.calc_loop_triangles()
    tree=BVHTree.FromPolygons(v,[tuple(t.vertices) for t in plate.data.loop_triangles],all_triangles=True)
    ymin=min(p.y for p in v);ymax=max(p.y for p in v);zmin=min(p.z for p in v);zmax=max(p.z for p in v)
    def cast(u,t,offset):
        y=mix(ymin,ymax,u);z=mix(zmin,zmax,t);p,n,i,_=tree.ray_cast(Vector((s*.40,y,z)),Vector((-s,0,0)))
        if p is None:return None
        if n.x*s<0:n=-n
        return p+n*offset
    return cast

def cheek_relief(plate,s,kit,base,edge):
    cast=fit_cheek(plate,s)
    # Find the largest actual supported relief, choosing a center inside the
    # curved native panel. Some asymmetric forged plates project differently.
    outline=[(.23,.74),(.45,.86),(.70,.76),(.78,.55),(.60,.25),(.35,.18),(.22,.43)]
    if kit=='riftwarden':outline=[(.21,.72),(.49,.86),(.73,.79),(.80,.55),(.64,.29),(.33,.14),(.23,.42)]
    best=None
    for center in [(u,v) for u in (.48,.40,.56,.32,.64,.24,.72) for v in (.53,.45,.61,.37,.69)]:
        if cast(*center,.002) is None:continue
        for shrink in [1.,.87,.74,.61,.48,.35,.26]:
            out=[(center[0]+(u-.50)*shrink,center[1]+(v-.53)*shrink) for u,v in outline]
            valid=True
            for r in (.08,.26,.51,.76,1.):
                if any(cast(mix(center[0],u,r),mix(center[1],v,r),.002) is None for u,v in out):valid=False;break
            if valid:
                score=shrink-.15*math.hypot(center[0]-.5,center[1]-.53)
                if best is None or score>best[0]:best=(score,center,shrink,out)
                break
    if best is None:raise RuntimeError('Failed to fit cheek plate '+plate.name)
    _,center,shrink,out=best
    print('CHEEK FIT',kit,s,center,shrink,flush=True)
    n=len(out);rings=4;verts=[];uv=[];faces=[];mats=[]
    # Closed bevelled metal applique: shallow central rise with darker base.
    for layer in (0,1):
        for k in range(rings+1):
            r=.025+(1-.025)*k/rings
            for u,v in out:
                a=mix(center[0],u,r);b=mix(center[1],v,r)
                p=cast(a,b,.00065 if layer else .0020+.0022*(1-r)**.70)
                if p is None:raise RuntimeError('Cheek relief has an unsupported sample')
                verts.append(tuple(p));uv.append((a,b))
    stride=(rings+1)*n
    for layer in (0,1):
        for k in range(rings):
            for i in range(n):
                a=layer*stride+k*n+i;b=layer*stride+k*n+(i+1)%n
                f=(a,b,b+n,a+n);faces.append(f if layer==0 else f[::-1]);mats.append(0 if k<rings-1 else 1)
        faces.append(tuple(layer*stride+i for i in range(n)));mats.append(0)
    for i in range(n):
        a=rings*n+i;b=rings*n+(i+1)%n;faces.append((a,b,b+stride,a+stride));mats.append(1)
    ob=mesh(kit+' helm • facet-forged cheek relief '+str(s),verts,faces,base,kit,'headgear','head',uv,closed=True)
    ob.data.materials.append(bpy.data.materials[edge])
    for poly,m in zip(ob.data.polygons,mats):poly.material_index=m
    # Two small physically modeled directional flutes, cut in the style of the
    # chest signet, with the edge metal matching the original kit.
    for j,points in enumerate([[(.39,.69),(.46,.58),(.52,.44),(.48,.34)],[(.56,.71),(.61,.60),(.62,.49)]]):
        ps=[cast(center[0]+(u-.50)*shrink,center[1]+(v-.53)*shrink,.0047) for u,v in points]
        if any(p is None for p in ps):continue
        pathmesh(kit+' helm • cheek fillet '+str(s)+'.'+str(j),ps,[.0010]*len(ps),[.00075]*len(ps),edge,kit,'headgear','head',steps=20,n=8,normal=(s,0,0))

count=0
for kit,base,edge in [('oathbound','Iron','Brass'),('riftwarden','Blackiron','Silver')]:
    for side in (-1,1):
        plate=None
        for o in bpy.data.objects:
            if o.type!='MESH' or o.get('asset_set')!=kit or o.get('equip_slot')!='headgear':continue
            if ('shaped articulated cheek plate '+str(side)) in o.name:plate=o
            if ('cheek rolled edge '+str(side)) in o.name or ('shaped articulated cheek plate '+str(side)) in o.name:
                for v in o.data.vertices:v.co=cheek_form(v.co,side)
                o.data.update()
        assert plate
        cheek_relief(plate,side,kit,base,edge);count+=1
assert count==4
rig['visage_finish_v2']=True
print('VISAGE FINISH',len(head),'fitted facial surfaces',hair,'hair surfaces',count,'native cheek reliefs',flush=True)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
