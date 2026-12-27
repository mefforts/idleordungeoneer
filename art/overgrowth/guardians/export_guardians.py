"""Export the three existing Overgrowth bosses as independently bound rigs.
The native gallery retains high-resolution sculpt meshes and original materials.
Runtime keeps facial anatomy, a full canopy and a distance mesh for elite echoes."""
import os,sys
root=os.path.dirname(__file__);helpers=os.path.join(root,'../overgrowth')
if not os.path.exists(helpers+'/sculpt_kit.py'):helpers=os.path.join(root,'..')
sys.path[:0]=[root,helpers]
import sculpt_kit as sk
from sculpt_kit import *
from sentinel import build_sentinel
from warden import build_warden
from elder import build_elder
out=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '/tmp/overgrowth-guardians'
from guardian_finish import finish_guardian
rigs=[]
if '--native' in sys.argv:
    # Existing packed and already refined native master, preserving actions.
    for m in bpy.data.materials:
        if m.use_nodes:sk.MATS.setdefault(m.name,m)
    for rig in [o for o in bpy.data.objects if o.type=='ARMATURE' and 'creature' in o]:
        parts=[o for o in rig.children_recursive if o.type=='MESH']
        finish_guardian(rig,parts)
        for tr in rig.animation_data.nla_tracks:tr.mute=True
        rig.animation_data.action=None
        for b in rig.pose.bones:b.matrix_basis.identity()
        rigs.append((rig,parts))
else:
    clear()
    for fn in [build_sentinel,build_warden,build_elder]:
        rig=fn();parts=list(sk.PARTS);finish_guardian(rig,parts)
        rigs.append((rig,parts));print('BUILT',rig['creature'],len(parts),flush=True)
        for clip in [a for a in bpy.data.actions if a.name.startswith(rig['creature']+' • ')]:
            track=rig.animation_data.nla_tracks.new();track.name=clip.name
            strip=track.strips.new(clip.name,0,clip);strip.name=clip.name;track.mute=True
        rig.animation_data.action=None
assert {r['creature'] for r,p in rigs}=={'root_sentinel','bramble_warden','elder_grove'}
SC.render.fps=30;SC.frame_set(0)
if '--native' not in sys.argv:bpy.ops.wm.save_as_mainfile(filepath=out+'-master.blend',compress=True)
def tris(o):return sum(max(0,len(p.vertices)-2) for p in o.data.polygons)
def focus(ob):
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
def reduce(ob,target):
    if tris(ob)<=target:return
    focus(ob);dec=ob.modifiers.new('Game surface reduction','DECIMATE');dec.ratio=target/tris(ob);dec.use_collapse_triangulate=True
    bpy.ops.object.modifier_move_up(modifier=dec.name);bpy.ops.object.modifier_apply(modifier=dec.name)
    ob.data.validate(verbose=False);ob.data.update()
def settle_warden(near,far):
    # Skin reduction can clip a paw pad, nose or extreme leaf by a fraction
    # of a millimetre. Feather the outermost contour back onto the old merged
    # rest bounds which set the body and contact shadow scale in the renderer.
    verts=list(near.data.vertices)+list(far.data.vertices)
    rest=[(-.724853515625,.71551513671875),(-1.61407470703125,1.7830810546875),
          (-.0069580078125,2.16064453125)]
    for axis,(bottom,top) in enumerate(rest):
        lo=min(v.co[axis] for v in verts);hi=max(v.co[axis] for v in verts)
        assert max(abs(lo-bottom),abs(hi-top))<.007,(axis,lo,hi)
        for v in verts:
            x=v.co[axis]
            v.co[axis]=x+(bottom-lo)*smooth((lo+.026-x)/.026)+(top-hi)*smooth((x-hi+.026)/.026)
    near.data.update();far.data.update()

def canopy(ob,step=1):
    old=ob.data;verts=[];faces=[];colors=[];uv=[]
    pigment=old.color_attributes['Pigment'];uvs=old.uv_layers.active
    uvby=[(0,0)]*len(old.vertices)
    for loop in old.loops:uvby[loop.vertex_index]=tuple(uvs.data[loop.index].uv)
    size=ob.get('folded_blade_size',9)
    assert size in (9,13) and len(old.vertices)%size==0
    order=range(13) if size==13 else [0,1,4,7,6,3,5]
    for blade in range(0,len(old.vertices)//size,step):
        i=blade*size;b=len(verts)
        for j in order:
            verts.append(tuple(old.vertices[i+j].co));colors.append(tuple(pigment.data[i+j].color));uv.append(uvby[i+j])
        if size==13:
            for j in range(12):faces.append((b+12,b+(j+1)%12,b+j))
        else:
            for j in range(6):faces.append((b+j,b+(j+1)%6,b+6))
    me=bpy.data.meshes.new('Elder Grove detailed folded leaf blades');me.from_pydata(verts,[],faces);me.update();me.materials.append(MOSS())
    pv=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');me.color_attributes.active_color=pv
    for i,c in enumerate(colors):pv.data[i].color=c
    lay=me.uv_layers.new(name='UVMap')
    for loop in me.loops:lay.data[loop.index].uv=uv[loop.vertex_index]
    for poly in me.polygons:poly.use_smooth=True
    ob.data=me;ob.vertex_groups.clear();vg=ob.vertex_groups.new(name='elder_grove_crown');vg.add(list(range(len(verts))),1.0,'REPLACE')
    me.validate(verbose=False)
for rig,parts in rigs:
    name=rig['creature'];foliage=[p for p in parts if 'dense living canopy' in p.name]
    face=[p for p in parts if len(p.data.materials)==1 and p.data.materials[0] in [GLOSS(),MATTE(),GLINT()] and p not in foliage]
    growth=[p for p in parts if p.get('fitted_growth')]
    core=[p for p in parts if p not in foliage and p not in face and p not in growth]
    for group,meshparts in [('core',core),('face',face),('canopy',foliage)]:
        if not meshparts:continue
        bpy.ops.object.select_all(action='DESELECT')
        for ob in meshparts:ob.select_set(True)
        ob=meshparts[0];bpy.context.view_layer.objects.active=ob;bpy.ops.object.join();ob.name=name+' '+group+' skinned sculpture'
        original=tris(ob)
        if group=='core':
            target={'root_sentinel':21000,'bramble_warden':26000,'elder_grove':28000}[name]
            growth_tris=sum(tris(p) for p in growth)
            assert growth_tris<target*.30,(name,growth_tris)
            reduce(ob,target-growth_tris)
            # Preserve the deliberately fitted lichen edges in the near core,
            # while keeping the original triangle budget and material batches.
            if growth:
                focus(ob)
                for p in growth:p.select_set(True)
                bpy.ops.object.join()
            assert tris(ob)<=target+100,(name,tris(ob),target)
            ob['sculpture_lod']='near'
            low=ob.copy();low.data=ob.data.copy();ob.users_collection[0].objects.link(low);low.name=name+' distance core';low['sculpture_lod']='far';reduce(low,int(target*.43))
            if rig.get('briar_mane'):settle_warden(ob,low)
            if rig.get('spring_watch'):
                # The runtime uses the merged bounds of both tiers to measure
                # each guardian's height. Re-seat the toe after simplification.
                sole=.025634765625
                toe=min(low.data.vertices,key=lambda v:v.co.z)
                assert abs(toe.co.z-sole)<.003
                toe.co.z=sole
                for v in low.data.vertices:
                    if v.co.z<sole:v.co.z=sole
                low.data.update()
            print('DISTANCE',name,group,tris(low),flush=True)
        elif group=='canopy':
            low=ob.copy();low.data=ob.data.copy();ob.users_collection[0].objects.link(low);low.name=name+' distance leaf blades';low['sculpture_lod']='far';ob['sculpture_lod']='near'
            canopy(low,2);canopy(ob,1);print('DISTANCE',name,group,tris(low),flush=True)
        ob.data.validate(verbose=False);ob.data.update();print('OPTIMIZED',name,group,original,'=>',tris(ob),flush=True)
    for tr in rig.animation_data.nla_tracks:tr.mute=False
for m in sk.MATS.values():
    nd=m.node_tree.nodes;bs=nd.get('Principled BSDF')
    if bs is None:continue
    imgs=[n for n in nd if n.type=='TEX_IMAGE' and n.image and n.image.name.endswith('-color.png')]
    if imgs:m.node_tree.links.new(imgs[0].outputs['Color'],bs.inputs['Base Color']);bs.inputs['Base Color'].default_value=(1,1,1,1)
    m.use_backface_culling=False
bpy.ops.export_scene.gltf(filepath=out+'.glb',export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_extras=True,export_skins=True,export_apply=False,export_normals=True,export_tangents=False,export_image_format='JPEG',export_jpeg_quality=87,export_yup=True,export_vertex_color='ACTIVE')
