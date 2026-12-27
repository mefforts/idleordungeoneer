"""Export the editable Embervault landmark gallery without re-sculpting.
blender -b Embervault-Native.blend -P export_foundry.py -- FOUNDRY.glb
"""
import bpy,sys
def export_gallery(roots,out):
 scene=bpy.context.scene
 # Export actual near and distance tiers from master gallery. Ground details
 # use compact single-tier geometry, as all are tiny instanced scenery.
 limits={'iron_furnace':18500,'foundry_arch':12000,'obsidian_pillar':3500,'coal_boulder':2300,'smelting_furnace':16500,'coal_cart':9500,'pipework':7800,'basalt_columns':3900,'slag_heap':3200,'chimney':11300,'foundry_wall':6900,'ember_monolith':6500}
 render_roots=[]
 for key,root in roots.items():
  root.location=(0,0,0);original=list(root.children)
  for lod in (('near',) if key.startswith('foundry_cover_') else ('near','far')):
   doubles=[]
   bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
   for src in original:
    if src.type!='MESH':continue
    if lod=='far' and src.get('coalwing_detail'):continue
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
   bpy.ops.object.select_all(action='DESELECT')
   for ob in doubles:ob.select_set(True)
   bpy.context.view_layer.objects.active=doubles[0]
   if len(doubles)>1:bpy.ops.object.join()
   ob=bpy.context.object;ob.name='foundry_'+key+'_'+lod;ob['sculpture_lod']=lod;ob.data.calc_loop_triangles();n=len(ob.data.loop_triangles)
   limit=limits.get(key,{'foundry_cover_0':350,'foundry_cover_1':280,'foundry_cover_2':220,'foundry_cover_3':250,'foundry_cover_4':330,'foundry_cover_5':350}.get(key,500))
   target=limit if lod=='near' else max(90,int(limit*.34))
   ratio=min(1 if lod=='near' else .43,target/max(1,n))
   if root.get('coalwing'):
    # These reduced tiers already omit the smallest trimmings.
    target=min(target,6258 if key=='iron_furnace' else 5450) if lod=='far' else target
    ratio=min(1,(target-24)/max(1,n))
   if ratio<.99 or (root.get('coalwing') and n>target):
    m=ob.modifiers.new('Preserve carved silhouette','DECIMATE');m.ratio=ratio
    bpy.ops.object.modifier_apply(modifier=m.name)
   ob.data.validate(verbose=False,clean_customdata=False);ob.data.update();ob.data.calc_loop_triangles();print(key,lod,len(ob.data.loop_triangles),flush=True);render_roots.append(ob)
  for ob in original:bpy.data.objects.remove(ob,do_unlink=True)
 bpy.ops.object.select_all(action='DESELECT')
 for ob in [*roots.values(),*render_roots]:ob.select_set(True)
 bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',use_selection=True,export_animations=False,export_extras=True,export_yup=True,export_vertex_color='MATERIAL')

if __name__=="__main__":
 export_gallery({o["landmark"]:o for o in bpy.data.objects if o.get("landmark")},sys.argv[sys.argv.index("--")+1])
