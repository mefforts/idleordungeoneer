"""Bake an overhead diffuse-lit floor plate from the authored Blackglass scene.
Usage: blender -b Cathedral.blend -t 4 -P scripts/bake-sculpture-floor.py -- output.png
Keep only floor artwork, no player, objects or combat cues."""
import bpy,sys
from pathlib import Path
scene=bpy.context.scene
out=Path(sys.argv[sys.argv.index('--')+1])
for ob in bpy.data.objects:
    ob.hide_render=not (ob.type=='MESH' and any('01 • Nave floor' in c.name or 'Outer nave depth and distant paving' in c.name for c in ob.users_collection))
# The original center court has beveled ashlar, engraved brass, frost, and chips.
# Bake with even diffuse directional light; avoid harsh cast shadows underneath gameplay.
camera=bpy.data.objects.new('Floor tile camera',bpy.data.cameras.new('Floor tile camera'))
scene.collection.objects.link(camera);camera.location=(0,0,14);camera.rotation_euler=(0,0,0);camera.data.type='ORTHO';camera.data.ortho_scale=9.4;scene.camera=camera
world=bpy.data.worlds.new('Floor illumination');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.44,.48,.59,1);world.node_tree.nodes['Background'].inputs[1].default_value=.75;scene.world=world
light=bpy.data.objects.new('Floor diffuse light',bpy.data.lights.new('Floor diffuse light','AREA'));scene.collection.objects.link(light);light.location=(-3,-4,10);light.rotation_euler=(.25,-.2,0);light.data.energy=1700;light.data.shape='DISK';light.data.size=8
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=32;scene.cycles.use_denoising=False
scene.render.resolution_x=scene.render.resolution_y=1024;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.filepath=str(out)
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=0;scene.view_settings.gamma=1
bpy.ops.render.render(write_still=True)
