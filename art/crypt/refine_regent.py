"""Pale Sovereign: refine the project's exact recovered skinned sculpture.
Surface-fitted original metalwork and weighted mantle embroidery follow the
actual native bind meshes. The existing skeleton and all three clips survive.
"""
import bpy,bmesh,sys,math,json
from pathlib import Path
from collections import defaultdict
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from math import sin,cos,pi,exp,sqrt
scene=bpy.context.scene;rig=next(o for o in scene.objects if o.type=='ARMATURE')
assert not rig.get('sovereign_finish_v1')
for tr in rig.animation_data.nla_tracks:tr.mute=True
rig.animation_data.action=None
for b in rig.pose.bones:b.matrix_basis.identity()
scene.frame_set(0);bpy.context.view_layer.update()
original={o.get('equip_slot'):o for o in rig.children_recursive if o.type=='MESH' and o.get('equip_slot')}
assert set(original)=={'body','mask','chest','arms.L','arms.R','weapon'},tuple(original)
col=rig.users_collection[0]
inverse=rig.matrix_world.inverted()
def clamp(x,a=0,b=1):return max(a,min(b,x))
def ss(a,b,x):
    t=clamp((x-a)/(b-a));return t*t*(3-2*t)
def g(x,c,w):return exp(-((x-c)/w)**2)
def rgb(hex):
    a=[int(hex.strip('#')[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in a)
def mul(c,k,t=(1,1,1)):return tuple(clamp(c[i]*k*t[i]) for i in range(3))
def material(name,c,rough,metal):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes=True;m.diffuse_color=(*c,1);bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
    return m
gold=material('Sovereign • age-gilt incised brass',rgb('#b39b70'),.51,.65)
black=material('Sovereign • veiled blue-black alloy',rgb('#35434c'),.48,.70)
thread=material('Sovereign • old silver-gold embroidery',rgb('#b2a58e'),.78,.12)
jewel=material('Sovereign • translucent glacial porcelain',rgb('#80bbc7'),.37,.19)
# Existing native weight palette, normalized on each actual sampled triangle.
def vertex_weights(o,i):
    return {o.vertex_groups[q.group].name:q.weight for q in o.data.vertices[i].groups if q.weight>.00005}
def group_weights(o,tri,q,pts):
    a,b,c=[pts[i] for i in tri];ab=b-a;ac=c-a;ap=q-a
    u=ab.dot(ab);v=ab.dot(ac);w=ac.dot(ac);d=u*w-v*v
    if abs(d)<1e-14:return None
    y=clamp((w*ab.dot(ap)-v*ac.dot(ap))/d);z=clamp((u*ac.dot(ap)-v*ab.dot(ap))/d)
    mix=defaultdict(float)
    for i,k in zip(tri,(max(0,1-y-z),y,z)):
        for name,value in vertex_weights(o,i).items():mix[name]+=k*value
    mix=dict(sorted(mix.items(),key=lambda q:q[1],reverse=True)[:4]);s=sum(mix.values())
    return {k:w/s for k,w in mix.items()} if s>.0001 else None
def surface(o,materials,front=True):
    pts=[o.matrix_world@v.co for v in o.data.vertices];o.data.calc_loop_triangles()
    tris=[tuple(t.vertices) for t in o.data.loop_triangles if materials(o.data.materials[t.material_index].name)]
    assert tris,(o.name,materials)
    tree=BVHTree.FromPolygons(pts,tris,all_triangles=True)
    used={i for t in tris for i in t};lo=Vector([min(pts[j][i] for j in used) for i in range(3)]);hi=Vector([max(pts[j][i] for j in used) for i in range(3)])
    def cast(x,z,depth):
        direction=Vector((0,1 if front else -1,0));p=Vector((x,lo.y-1 if front else hi.y+1,z));q,n,ix,_=tree.ray_cast(p,direction)
        if q is None:return None
        if n.dot(direction)>0:n=-n
        weights=group_weights(o,tris[ix],q,pts)
        return None if weights is None else (q+n*depth,weights,n,q)
    return cast,lo,hi
def mesh(name,slot,verts,faces,weights,mats,indices=None):
    m=bpy.data.meshes.new(name);m.from_pydata([tuple(inverse@v) for v in verts],[],faces);m.update()
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
    ob=bpy.data.objects.new(name,m);col.objects.link(ob);ob.parent=rig;ob.matrix_parent_inverse=Matrix.Identity(4)
    for mat in mats:m.materials.append(mat)
    if indices:
        assert len(m.polygons)==len(indices)
        for p,i in zip(m.polygons,indices):p.material_index=i
    for p in m.polygons:p.use_smooth=True
    groups=defaultdict(list)
    for i,w in enumerate(weights):
        s=sum(w.values())
        assert abs(s-1)<.0005,(name,i,s)
        for q,val in w.items():groups[q].append((i,val))
    for key,items in groups.items():
        assert key in rig.data.bones,key
        vg=ob.vertex_groups.new(name=key)
        for i,v in items:vg.add([i],v,'REPLACE')
    md=ob.modifiers.new('Original Sovereign skeleton','ARMATURE');md.object=rig
    ob['asset_set']='regent';ob['equip_slot']=slot;ob['set']='regent';ob['slot']=slot;ob['surface_fitted_relic']=True
    return ob
def tube(name,slot,samples,mat,width,cap=True):
    if len(samples)<2:return None
    vs=[];ws=[];fs=[];n=7
    for i,(p,w,normal,base) in enumerate(samples):
        d=samples[min(i+1,len(samples)-1)][0]-samples[max(i-1,0)][0]
        if d.length<.00001:return None
        d.normalize();v=normal-d*normal.dot(d)
        if v.length<.02:v=Vector((0,-1,0))-d*d.y
        v.normalize();side=d.cross(v).normalized()
        r=width*(.62 if i in (0,len(samples)-1) else 1)
        for j in range(n):
            a=2*pi*j/n;vs.append(p+r*(side*cos(a)+v*sin(a)));ws.append(w)
    for i in range(len(samples)-1):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n;fs.append((a,b,b+n,a+n))
    if cap:fs.extend([tuple(reversed(range(n))),tuple((len(samples)-1)*n+j for j in range(n))])
    return mesh(name,slot,vs,fs,ws,[mat])
def trace(name,slot,cast,coords,mat,width,depth):
    parts=[];samples=[]
    for i in range(len(coords)-1):
        a=Vector(coords[i]);b=Vector(coords[i+1]);n=max(4,int((b-a).length/.006))
        for j in range(n):
            p=a.lerp(b,j/n);q=cast(p.x,p.y,depth)
            if q and (not samples or (q[0]-samples[-1][0]).length<.028):samples.append(q)
            else:
                if len(samples)>=4:parts.append(samples)
                samples=[] if not q else [q]
    q=cast(*coords[-1],depth)
    if q and (not samples or (q[0]-samples[-1][0]).length<.028):samples.append(q)
    if len(samples)>=4:parts.append(samples)
    return [x for j,p in enumerate(parts) if (x:=tube(name+' '+str(j),slot,p,mat,width))]
def plaque(name,slot,cast,center,outline,scale,mat,edge,depth):
    # Find the largest fully supported relief on the actual old plate/mask.
    found=None
    for dx in (0,-.008,.008,-.016,.016):
        for dz in (0,.010,-.010,.020,-.020):
            c=(center[0]+dx,center[1]+dz)
            for s in (scale,scale*.85,scale*.7,scale*.54,scale*.4):
                if all(cast(c[0]+a*r*s,c[1]+b*r*s,.002) for a,b in outline for r in (.02,.25,.5,.75,1)):
                    score=s-abs(dx)*.3-abs(dz)*.3
                    if found is None or score>found[0]:found=(score,c,s)
                    break
    if not found:return None
    _,c,s=found;verts=[];weights=[];faces=[];mats=[];N=len(outline);rings=5
    for layer in (0,1):
        for k in range(rings+1):
            r=.025+.975*k/rings
            for a,b in outline:
                q,w,normal,raw=cast(c[0]+a*r*s,c[1]+b*r*s,depth*.21 if layer else depth*(1+.65*(1-r)))
                verts.append(q);weights.append(w)
    stride=(rings+1)*N
    for layer in (0,1):
        for k in range(rings):
            for j in range(N):
                a=layer*stride+k*N+j;b=layer*stride+k*N+(j+1)%N;face=(a,b,b+N,a+N)
                faces.append(face if layer==0 else face[::-1]);mats.append(1 if k==rings-1 else 0)
        faces.append(tuple(layer*stride+j for j in range(N)));mats.append(0)
    for j in range(N):
        a=rings*N+j;b=rings*N+(j+1)%N;faces.append((a,b,b+stride,a+stride));mats.append(1)
    print('RELIC PLAQUE FIT',name,c,s,flush=True)
    return mesh(name,slot,verts,faces,weights,[mat,edge],mats)

# Refine the shape of the existing crown's tall glass antlers. Existing shared
# surfaces and weights are not split or reconstructed; asymmetry remains small.
mask=original['mask'];tf=mask.matrix_world;inv=tf.inverted()
for v in mask.data.vertices:
    p=tf@v.co;x,y,z=p
    rise=ss(1.785,2.045,z)*ss(.075,.175,abs(x));side=1 if x>0 else -1
    p.x+=side*rise*(.027+.009*sin(z*11+side));p.z-=rise*(.045 if x>0 else .028);p.y+=rise*(.012+.007*side)
    v.co=inv@p
mask.data.update()
# Fitted porcelain surface. Ornamental cheek branches are open and follow
# the actual existing eye slits rather than adding false eyes or decals.
mcast,ml,mh=surface(mask,lambda n:'porcelain' in n)
print('REGENT MASK BOUNDS',tuple(ml),tuple(mh),flush=True)
def mx(u,z):return (ml.x+(mh.x-ml.x)*u,ml.z+(mh.z-ml.z)*z)
goldpaths=[
 [mx(.21,.79),mx(.34,.86),mx(.50,.79),mx(.66,.86),mx(.79,.79)],
 [mx(.50,.95),mx(.455,.88),mx(.50,.83),mx(.545,.88),mx(.50,.95)],
 [mx(.14,.47),mx(.19,.37),mx(.28,.29),mx(.34,.16)],
 [mx(.86,.47),mx(.81,.37),mx(.72,.29),mx(.66,.16)],
 [mx(.41,.27),mx(.50,.21),mx(.59,.27)]]
created=[]
for i,p in enumerate(goldpaths):created+=trace('Gilt porcelain tear seal '+str(i),'mask',mcast,p,gold,.0027,.0027)
assert len(created)>=4,('mask traces',len(created))
# A refined inset diadem over the center of the existing helm peak.
hcast,hl,hh=surface(mask,lambda n:'blackiron' in n.lower() or 'icecloth' in n.lower())
diadem=plaque('Broken star diadem','mask',hcast,(0,1.797),[(-.31,.06),(-.15,.09),(0,.30),(.15,.09),(.31,.06),(.24,-.13),(0,-.27),(-.24,-.13)],.145,black,gold,.005)
assert diadem,'diadem could not be fitted'
created.append(diadem)
# Chest signet, centered above the original soul-crystal. A different forged
# relief language from the adventurer; it is intentionally irregular.
chest=original['chest'];ccast,cl,ch=surface(chest,lambda n:'blackiron' in n.lower())
for name,center,outline,scale in [
 ('Oath of the winter court',(0,1.421),[(-.26,.04),(-.14,.22),(0,.30),(.14,.22),(.26,.04),(.13,-.19),(0,-.29),(-.13,-.19)],.138),
 ('Fractured rib seal L',(-.105,1.358),[(-.28,.04),(-.05,.23),(.24,.14),(.22,-.11),(-.02,-.24)],.107),
 ('Fractured rib seal R',(.105,1.358),[(-.24,.14),(.05,.23),(.28,.04),(.02,-.24),(-.22,-.11)],.107)]:
    o=plaque(name,'chest',ccast,center,outline,scale,black,gold,.005)
    if o:created.append(o)
assert sum(o.get('equip_slot')=='chest' for o in created)>=2
for s in (-1,1):
    created+=trace('Winter court engraved sweep '+str(s),'chest',ccast,[(s*.044,1.47),(s*.078,1.455),(s*.111,1.425),(s*.151,1.407)],gold,.0029,.0048)
# The mantle border follows its actual weighted surface instead of static
# embellishment. Search the existing front cloth for two separate panels.
body=original['body']
cloth=lambda n:'textile' in n.lower() or 'gravecloth' in n.lower() or 'icecloth' in n.lower()
bcast,bl,bh=surface(body,cloth)
for side in (-1,1):
    rows=[]
    for i in range(27):
        z=.15+.76*i/26
        xs=[]
        for j in range(75):
            x=side*(.038+.39*j/74);q=bcast(x,z,.004)
            if q:xs.append((x,q))
        # Find contiguous run of real front cloth on this side.
        runs=[]
        for x,q in xs:
            if not runs or abs(x-runs[-1][-1][0])>.014:runs.append([])
            runs[-1].append((x,q))
        if not runs:continue
        run=max(runs,key=len)
        if len(run)<8:continue
        rows.append((z,run))
    for fraction in (.14,.78):
        samples=[];count=0
        for z,run in rows:
            x,q=run[min(len(run)-1,round((len(run)-1)*fraction))]
            if samples and (q[0]-samples[-1][0]).length>.075:
                if len(samples)>=4:
                    if o:=tube('Weighted mantle border '+str(side)+' '+str(fraction)+' '+str(count),'body',samples,thread,.0042):created.append(o)
                    count+=1
                samples=[]
            samples.append(q)
        if len(samples)>=4:
            if o:=tube('Weighted mantle border '+str(side)+' '+str(fraction)+' tail','body',samples,thread,.0042):created.append(o)
    # Original diamond motifs at handpicked robe heights, each surface-fitted.
    for j,z0 in enumerate((.32,.57,.77)):
        if not rows:continue
        z,run=min(rows,key=lambda q:abs(q[0]-z0))
        x=run[len(run)//2][0];width=min(.027,abs(run[-1][0]-run[0][0])*.22)
        created+=trace('Weighted woven oath motif '+str(side)+' '+str(j),'body',bcast,[(x,z+.034),(x+width,z),(x,z-.034),(x-width,z),(x,z+.034)],thread,.0027,.004)
assert sum(o.get('equip_slot')=='body' for o in created)>=4
# Sculpted crown relief, chest and mantle share the actual source weights.
# Existing imported material colors remain; tone textured panels through
# vertex paint preserving the old maps. All altered art is still editable.
def paint(o):
    ca=o.data.color_attributes.get('Color')
    new_pigment=ca is None
    if new_pigment:ca=o.data.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER')
    assert ca.domain=='CORNER'
    for p in o.data.polygons:
        mat=o.data.materials[p.material_index].name.lower()
        for li in p.loop_indices:
            i=o.data.loops[li].vertex_index;x,y,z=o.matrix_world@o.data.vertices[i].co
            u=abs(x);c=tuple(ca.data[li].color)
            if new_pigment:c=(1,1,1,1)
            f=1.;t=(1,1,1)
            if 'porcelain' in mat:
                f=.86+.14*ss(1.58,1.79,z)-.16*g(u,.060,.025)*g(z,1.666,.031);t=(1,.97,.91)
            elif 'blackiron' in mat:
                f=.92+.08*g(z,1.42,.22);t=(.86,.95,1.17)
            elif cloth(mat):
                f=.75+.25*ss(.12,.95,z);t=(.91,.96,1.12)
                # Two soft irregular pinstripes in the original light front
                # panels, tapered towards the frayed ends.
                if 'icecloth' in mat:
                    f*=.83+.17*sin((x+.01)*33+z*.7)**2;t=(.88,.94,1.10)
                if 'embroidered' in mat:t=(1.12,.78,.89)
            if 'soul' in mat:f=1.;t=(.75,1.10,1.14)
            ca.data[li].color=(*mul(c,f,t),c[3])
    o.data.color_attributes.active_color=ca
for o in original.values():paint(o)
# Attach vertex pigment to native studio material input. The export pass
# restores direct texture connections for glTF plus active vertex colors.
painted=set(m for o in original.values() for m in o.data.materials)
for m in painted:
    if not m.use_nodes:continue
    nd=m.node_tree.nodes;link=m.node_tree.links;bs=nd.get('Principled BSDF')
    if not bs:continue
    if any(n.type=='VERTEX_COLOR' for n in nd):continue
    color=bs.inputs['Base Color'];old=color.links[0].from_socket if color.is_linked else None
    default=tuple(color.default_value);p=nd.new('ShaderNodeVertexColor');p.layer_name='Color'
    mix=nd.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
    if old:link.new(old,mix.inputs[1])
    else:mix.inputs[1].default_value=default
    link.new(p.outputs['Color'],mix.inputs[2]);link.new(mix.outputs[0],color)
    m['sovereign_painted']=True
# Verify all new samples deform with the original actions before saving.
rig['sovereign_finish_v1']=True
clips=[a for a in bpy.data.actions if a.name.startswith('Regent • ')]
assert len(clips)==3
signatures=set()
for a in clips:
    rig.animation_data.action=a
    if hasattr(a,'slots') and len(a.slots):rig.animation_data.action_slot=a.slots[0]
    scene.frame_set(round(a.frame_range[0]+.57*(a.frame_range[1]-a.frame_range[0])))
    deps=bpy.context.evaluated_depsgraph_get();deps.update();sig=[]
    for o in created:
        ev=o.evaluated_get(deps);assert len(ev.data.vertices)==len(o.data.vertices)
        p=ev.data.vertices[len(ev.data.vertices)//2].co
        assert all(math.isfinite(v) for v in p);sig.append(tuple(round(v,5) for v in p))
    signatures.add(tuple(sig));print('SOVEREIGN FINISH ACTUAL POSE',a.name,len(created),flush=True)
assert len(signatures)==3
rig.animation_data.action=None
for b in rig.pose.bones:b.matrix_basis.identity()
scene.frame_set(0)
for image in bpy.data.images:
    if image.source=='FILE' and not image.packed_file:image.pack()
    if image.packed_file:
        filename=Path(image.filepath).name
        if not filename or not Path(filename).suffix:
            filename=Path(image.name).name+('.jpg' if image.file_format=='JPEG' else '.png')
        image.filepath='//textures/'+filename
for txt in list(bpy.data.texts):bpy.data.texts.remove(txt)
out=Path(sys.argv[sys.argv.index('--')+1]);out.parent.mkdir(parents=True,exist_ok=True)
print('SOVEREIGN FINISH',len(created),'new fitted surfaces',flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
