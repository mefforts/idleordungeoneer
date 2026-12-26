"""Export the edited recovered Sovereign. Batch fitted geometry by original
slot and material, keeping exactly the same armature and three actions."""
import bpy,sys,math
from pathlib import Path
scene=bpy.context.scene;rig=next(o for o in scene.objects if o.type=='ARMATURE')
assert rig.get('sovereign_finish_v1')
for tr in rig.animation_data.nla_tracks:tr.mute=True
rig.animation_data.action=None
for p in rig.pose.bones:p.matrix_basis.identity()
scene.frame_set(0);bpy.context.view_layer.update()
parts=[o for o in rig.children_recursive if o.type=='MESH']
def tris(o):
    o.data.calc_loop_triangles();return len(o.data.loop_triangles)
for o in parts:
    if o.get('surface_fitted_relic'):
        ca=o.data.color_attributes.get('Color') or o.data.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER')
        for v in ca.data:v.color=(1,1,1,1)
        o.data.color_attributes.active_color=ca
    o.hide_render=False;o.hide_viewport=False;o.hide_set(False)
export=[]
groups={slot:[o for o in parts if o['equip_slot']==slot] for slot in sorted({o['equip_slot'] for o in parts})}
assert len(groups)==6
for slot,items in groups.items():
    main=next(o for o in items if not o.get('surface_fitted_relic'))
    bpy.ops.object.select_all(action='DESELECT')
    for o in items:o.select_set(True)
    bpy.context.view_layer.objects.active=main
    if len(items)>1:bpy.ops.object.join()
    main.name='REGENT__'+slot
    if 'Color' in main.data.color_attributes:main.data.color_attributes.active_color=main.data.color_attributes['Color']
    main.data.validate(verbose=False);main.data.update()
    export.append(main);print('SOVEREIGN RUNTIME SLOT',slot,tris(main),flush=True)
# Undo the native-only multiply network, retaining the original texture or
# material factor and letting glTF multiply the separately exported color.
for mat in bpy.data.materials:
    if not mat.get('sovereign_painted') or not mat.use_nodes:continue
    bs=mat.node_tree.nodes.get('Principled BSDF');inp=bs.inputs['Base Color']
    if not inp.is_linked:continue
    node=inp.links[0].from_node
    if node.type!='MIX_RGB':continue
    old=node.inputs[1]
    if old.is_linked:mat.node_tree.links.new(old.links[0].from_socket,inp)
    else:
        value=tuple(old.default_value)
        for link in list(inp.links):mat.node_tree.links.remove(link)
        inp.default_value=value
for tr in rig.animation_data.nla_tracks:tr.mute=False
assert len(rig.animation_data.nla_tracks)==3
bpy.ops.object.select_all(action='DESELECT');rig.hide_set(False);rig.hide_viewport=False;rig.select_set(True)
for o in export:o.select_set(True)
bpy.context.view_layer.objects.active=rig
props=bpy.ops.export_scene.gltf.get_rna_type().properties
args=dict(filepath=sys.argv[sys.argv.index('--')+1],export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='NLA_TRACKS',export_skins=True,export_extras=True,export_apply=False,export_yup=True)
if 'export_vertex_color' in props:args['export_vertex_color']='ACTIVE'
bpy.ops.export_scene.gltf(**args)
