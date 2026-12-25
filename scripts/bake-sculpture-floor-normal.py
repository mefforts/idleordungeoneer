"""Bake the exact Cathedral native floor's world-space normals as tangent
normal RGB, with the original overhead camera and paver/court crop. Real
bevels, engraved inlays, cracks and material bump are retained."""
import bpy,sys
from pathlib import Path
scene=bpy.context.scene;out=Path(sys.argv[sys.argv.index('--')+1])
materials=set()
for ob in bpy.data.objects:
 visible=ob.type=='MESH' and any('01 • Nave floor' in c.name or 'Outer nave depth and distant paving' in c.name for c in ob.users_collection)
 ob.hide_render=not visible
 if visible:
  for m in ob.data.materials:
   if m:materials.add(m)
assert len(materials)>0,'Cathedral floor material set not found'
for m in materials:
 m.use_nodes=True;nodes=m.node_tree.nodes;links=m.node_tree.links
 bs=next((n for n in nodes if n.type=='BSDF_PRINCIPLED'),None)
 linked=bs.inputs['Normal'].links[0].from_socket if bs and bs.inputs['Normal'].is_linked else nodes.new('ShaderNodeNewGeometry').outputs['Normal']
 mul=nodes.new('ShaderNodeVectorMath');mul.operation='SCALE';mul.inputs[3].default_value=.5;links.new(linked,mul.inputs[0])
 add=nodes.new('ShaderNodeVectorMath');add.operation='ADD';add.inputs[1].default_value=(.5,.5,.5);links.new(mul.outputs['Vector'],add.inputs[0])
 em=nodes.new('ShaderNodeEmission');em.inputs['Strength'].default_value=1;links.new(add.outputs['Vector'],em.inputs['Color'])
 output=next((n for n in nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None) or nodes.new('ShaderNodeOutputMaterial')
 links.new(em.outputs[0],output.inputs['Surface'])
camera=bpy.data.objects.new('Floor normal bake camera',bpy.data.cameras.new('Floor normal bake camera'));scene.collection.objects.link(camera);camera.location=(0,0,14);camera.rotation_euler=(0,0,0);camera.data.type='ORTHO';camera.data.ortho_scale=9.4;scene.camera=camera
world=bpy.data.worlds.new('Flat normal backdrop');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.5,.5,1,1);world.node_tree.nodes['Background'].inputs[1].default_value=1;scene.world=world
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=False
scene.render.resolution_x=scene.render.resolution_y=1024;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.filepath=str(out)
scene.view_settings.view_transform='Raw';scene.view_settings.look='None';scene.view_settings.exposure=0;scene.view_settings.gamma=1
bpy.ops.render.render(write_still=True)
