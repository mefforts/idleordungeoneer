"""Derive scale-appropriate 3D understory meshes from the existing editable
landmark sculpt. Leaves, cap profiles, seams and pigment are retained; geometry
is reduced by constituent surface so disconnected foliage is not erased by a
global decimation. No native high-resolution objects are edited or overwritten.

blender -b art/overgrowth/native/Overgrowth-Landmarks.blend -P art/overgrowth/export_understory.py -- /tmp/understory.glb
"""
import bpy,sys,re
from mathutils import Matrix
out=sys.argv[sys.argv.index('--')+1]
roots={o['landmark']:o for o in bpy.data.objects if o.get('landmark')}
for root in roots.values():
    root.matrix_world=Matrix.Identity(4);root.hide_set(False)
bpy.context.view_layer.update()
# name -> source root, predicate for original constituent sculpt, triangle cap
def fern(n):
    if 'woodland fern stand 1 ' not in n:return 0
    # Keep five full fronds. Avoid repeating copper tips across the path.
    if 'open frond' in n:return 208 if int(n.rsplit(' ',1)[1]) in (0,1,2,4,6) else 0
    frond=re.search(r'(?:stem|leaflet) (\d)',n)
    if not frond or int(frond[1]) in (3,6):return 0
    return 10 if 'leaflet' in n else 34
def fungi(n):
    m=re.search(r'toadstool colony (\d)',n)
    if m and int(m[1]) in (0,2,5):
        if 'asymmetric cap' in n:return 110
        if 'curved stem' in n:return 54
        if 'under' in n and ('.00' not in n or n.endswith(('003','007','011'))):return 6
    if 'cap cream tuft' in n and any('tuft '+str(i)+'.' in n for i in (0,2,5)):return 10
    return 0
def stone(n):
    if 'main sculpted granite' in n:return 140
    if 'chipped granite at left' in n:return 90
    if 'boulder hanging bryophyte 00.' in n or 'boulder hanging bryophyte 20.' in n:return 10
    if 'large fractured rock fissure' in n:return 28
    return 0
def roots_small(n):
    if 'gnarled arched root ' in n and n.endswith(('0','2','4')):return 120
    if 'threading rootlet' in n and n.endswith(('0.0','2.1','4.0')):return 42
    if 'root tangle moss0.' in n:return 12
    return 0
def log(n):
    if 'fallen trunk continuous sculpt' in n:return 225
    if 'old exposed growth rings front' in n:return 135
    if 'cracked growth rings rear' in n:return 95
    if 'ragged split bark outer lip' in n and n.endswith(('0','2','4','6')):return 36
    if 'fallen trunk moss 00.' in n:return 12
    return 0
def ruin(n):
    if 'carved raised threshold' in n:return 160
    if 'fallen keystone' in n:return 120
    if 'threshold moss0.' in n:return 14
    return 0
specs=[('fern_patch','woodland_ferns',fern),('fungal_patch','toadstool_colony',fungi),
       ('mossy_shards','moss_boulder',stone),('exposed_roots','root_tangle',roots_small),
       ('fallen_bark','fallen_log',log),('ruined_fragment','weathered_shrine',ruin)]
# Save only the original surfaces selected for this tiny export in memory.
# Eliminating the unused thousands of master objects avoids repeatedly updating
# the authoring gallery during individual constituent reductions.
selected={}
for name,source,predicate in specs:
    selected[name]=[(ob,predicate(ob.name),ob.matrix_world.copy()) for ob in roots[source].children if ob.type=='MESH' and predicate(ob.name)]
keep={ob for parts in selected.values() for ob,target,mat in parts}
for parts in selected.values():
    for ob,target,mat in parts:ob.parent=None;ob.matrix_world=mat
bpy.data.batch_remove(ids=[o for o in bpy.data.objects if o not in keep])
bpy.context.view_layer.update()
modules=[]
for name,source,predicate in specs:
    parts=[]
    root=bpy.data.objects.new('Understory '+name,None)
    bpy.context.scene.collection.objects.link(root);root['landmark']=name
    for ob,target,mat in selected[name]:
        ob.parent=root;ob.matrix_world=mat;ob.hide_set(False);ob.hide_viewport=False;ob.hide_render=False
        bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
        ob.modifiers.clear();ob.vertex_groups.clear();ob.data.calc_loop_triangles()
        if len(ob.data.loop_triangles)>target:
            m=ob.modifiers.new('Retained sculpt contour','DECIMATE');m.ratio=target/len(ob.data.loop_triangles);m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=m.name)
        parts.append(ob)
    if not parts:raise ValueError(name+' is empty')
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
    ob=bpy.context.view_layer.objects.active;ob.name=name+' painted surface';ob.parent=root
    # Normalize the origin in the retained native shape, leaving relative parts
    # untouched. Game scaling sets projected width and low physical height.
    ob.data.validate(verbose=False);ob.data.update();ob.data.calc_loop_triangles()
    print('UNDERSTORY',name,len(parts),'parts',len(ob.data.loop_triangles),'triangles',flush=True)
    assert len(ob.data.loop_triangles)<=1400
    if name=='fern_patch':assert len(ob.data.loop_triangles)<=1070
    modules.append((root,ob))
# Same packed painted texture and pigment as the full landmark geometry.
for m in bpy.data.materials:
    if not m.name.startswith('Overgrowth • ') or not m.node_tree:continue
    nodes=m.node_tree.nodes;bs=nodes.get('Principled BSDF')
    imgs=[n for n in nodes if n.type=='TEX_IMAGE' and n.image and n.image.name.endswith('-color.png')]
    if bs and imgs:
        m.node_tree.links.new(imgs[0].outputs['Color'],bs.inputs['Base Color'])
        bs.inputs['Base Color'].default_value=(1,1,1,1)
    m.use_backface_culling=False
bpy.ops.object.select_all(action='DESELECT')
for root,ob in modules:root.select_set(True);ob.select_set(True)
bpy.ops.export_scene.gltf(use_selection=True,filepath=out,export_format='GLB',export_animations=False,export_extras=True,export_skins=False,export_apply=False,export_normals=True,export_tangents=False,export_image_format='JPEG',export_jpeg_quality=85,export_yup=True,export_vertex_color='ACTIVE')
