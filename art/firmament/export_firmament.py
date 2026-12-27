"""Export the editable Firmament landmark gallery without re-sculpting.
blender -b Firmament-Native.blend -P export_firmament.py -- FOUNDRY.glb
"""
import bpy,sys,bmesh
def export_gallery(roots,out):
 scene=bpy.context.scene
 # Export actual near and distance tiers from master gallery. Ground details
 # use compact single-tier geometry, as all are tiny instanced scenery.
 limits={'crystal_pinnacle':3000,'astral_gateway':16000,'split_spire':7300,'shard_boulder':3000,'crystal_arch':14000,'armillary':19000,'astral_obelisk':6500,'shard_cluster':2500,'star_dais':11000,'broken_bridge':11500,'split_column':7500,'moon_marker':14500}
 render_roots=[]
 for key,root in roots.items():
  root.location=(0,0,0);original=list(root.children)
  for lod in (('near',) if key.startswith('rift_cover_') else ('near','far')):
   doubles=[]
   bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
   for src in original:
    if src.type!='MESH':continue
    if lod=='far' and src.get('relief_far_skip'):continue
    if lod=='far' and src.get('sidereal_detail'):continue
    if lod=='far' and key=='astral_obelisk' and 'Carved small astronomical crescent' in src.name:
     # The distant spire keeps the central lunette, not all three tiny
     # cratered appliques. Its main silhouette remains exactly the same.
     z=sum(v.co.z for v in src.data.vertices)/max(1,len(src.data.vertices))
     if z<1.35 or z>1.85:continue
    ev=src.evaluated_get(deps)
    me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=deps);me.transform(src.matrix_local)
    # All parts receive neutral pigment when they do not already carry
    # authored vertex colors. This prevents a batched mixed-material mesh
    # from tinting original stone or bronze black.
    if not me.color_attributes.get('Pigment'):
     ca=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
     for d in ca.data:d.color=(1,1,1,1)
    me.color_attributes.active_color=me.color_attributes['Pigment']
    o=bpy.data.objects.new(src.name+' '+lod,me);scene.collection.objects.link(o);o.parent=root;doubles.append(o)
    if src.get('astral_finish') and key=='star_dais' and lod=='near':
     # Reduce the individual carved wedge while it remains an independent
     # closed manifold, before joining its neighboring dial hardware.
     bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000020);bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.000012);bm.to_mesh(me);bm.free();me.update();me.calc_loop_triangles()
     target=290
     count=len(me.loop_triangles)
     if count>target:
      bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
      modifier=o.modifiers.new('Individual stone silhouette','DECIMATE');modifier.ratio=target/count
      bpy.ops.object.modifier_apply(modifier=modifier.name)
   bpy.ops.object.select_all(action='DESELECT')
   for ob in doubles:ob.select_set(True)
   bpy.context.view_layer.objects.active=doubles[0]
   if len(doubles)>1:bpy.ops.object.join()
   ob=bpy.context.object;ob.name='rift_'+key+'_'+lod;ob['sculpture_lod']=lod
   if lod=='far' or key in ('astral_obelisk','star_dais','broken_bridge'):
    # Evaluated bevels contain split boundary vertices. Weld physical
    # seams before decimating the revised near mesh too, or disconnected
    # subdivided faces defeat the fixed mobile triangle budget.
    bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000025);bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.000013);bm.to_mesh(ob.data);bm.free();ob.data.update()
   ob.data.calc_loop_triangles();n=len(ob.data.loop_triangles)
   limit=limits.get(key,{'rift_cover_0':300,'rift_cover_1':310,'rift_cover_2':240,'rift_cover_3':290,'rift_cover_4':300,'rift_cover_5':300}.get(key,500))
   target=limit if lod=='near' else max(90,int(limit*.34))
   ratio=min(1 if lod=='near' else .43,target/max(1,n))
   # The hand already sheds near-only fittings. Retain dial edges and
   # knuckle gaps in the remaining triangle budget.
   if root.get('sidereal'):ratio=min(1,(target-32)/max(1,n))
   if ratio<.99 or (root.get('sidereal') and n>target):
    m=ob.modifiers.new('Preserve carved silhouette','DECIMATE');m.ratio=ratio
    bpy.ops.object.modifier_apply(modifier=m.name)
   ob.data.validate(verbose=False,clean_customdata=False);ob.data.update();ob.data.calc_loop_triangles();print(key,lod,len(ob.data.loop_triangles),flush=True);render_roots.append(ob)
  for ob in original:bpy.data.objects.remove(ob,do_unlink=True)
 bpy.ops.object.select_all(action='DESELECT')
 for ob in [*roots.values(),*render_roots]:ob.select_set(True)
 bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',use_selection=True,export_animations=False,export_extras=True,export_yup=True,export_vertex_color='MATERIAL')

if __name__=="__main__":
 export_gallery({o["landmark"]:o for o in bpy.data.objects if o.get("landmark")},sys.argv[sys.argv.index("--")+1])
