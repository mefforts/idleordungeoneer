"""Study the authored creature in the original idle, travel and attack actions."""
from pathlib import Path
import bpy,sys
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]).resolve();out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene
rig=next(r for r in scene.objects if r.type=='ARMATURE' and r.get('creature')=='bramble_hound')
parts=[o for o in rig.children_recursive if o.type=='MESH']
for o in scene.objects:
 if o.type=='MESH':o.hide_render=o not in parts
 if o.type in {'LIGHT','CAMERA'}:o.hide_render=True
rig.location=(0,0,0);rig.hide_set(False);rig.hide_viewport=False
for t in rig.animation_data.nla_tracks:t.mute=True
def aim(o,p,goal):
 o.location=p;o.rotation_euler=(Vector(goal)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def light(name,color,energy,position,size):
 a=bpy.data.lights.new(name,'AREA');a.color=color;a.energy=energy;a.shape='DISK';a.size=size
 o=bpy.data.objects.new(name,a);scene.collection.objects.link(o);aim(o,position,(0,0,.58))
light('Glade light',(1,.81,.59),205,(-2.6,-3.3,4.8),3.3)
light('Winter shade',(.65,.85,1),86,(2.8,-2.9,2.8),3.)
light('Copper rim',(1,.62,.3),242,(-1.3,2.1,3.1),1.6)
cam=bpy.data.objects.new('Bramble Hound study',bpy.data.cameras.new('Bramble Hound portrait'))
scene.collection.objects.link(cam);cam.data.type='ORTHO';scene.camera=cam
w=bpy.data.worlds.new('Cool canopy');w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.074,.14,.18,1);w.node_tree.nodes['Background'].inputs[1].default_value=.50;scene.world=w
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.003))
mat=bpy.data.materials.new('Neutral blue stone');mat.use_nodes=True
bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.041,.069,.087,1);bs.inputs['Roughness'].default_value=.9
bpy.context.object.data.materials.append(mat)
draft='--draft' in args
scene.render.engine='CYCLES';scene.cycles.samples=14 if draft else 36;scene.cycles.use_denoising=not draft
scene.render.resolution_x=scene.render.resolution_y=580 if draft else 840
scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
views=[('portrait','idle',0,(-2.1,-4.6,2.09),1.86),('game','idle',12,(-1.2,-3.7,3.64),2.34),
       ('front','idle',24,(0,-4,.88),1.68),('rear','travel',6,(2,3.3,2.38),2.31),('attack','attack',18,(-3.9,-3,1.94),2.64)]
for label,name,f,p,size in views:
 if '--quick' in args and label not in ('portrait','game'):continue
 action=bpy.data.actions['bramble_hound • '+name];rig.animation_data.action=action
 if hasattr(action,'slots') and len(action.slots):rig.animation_data.action_slot=action.slots[0]
 scene.frame_set(f);bpy.context.view_layer.update()
 aim(cam,p,(0,-.012,.524));cam.data.ortho_scale=size
 scene.render.filepath=str(out/(label+'.jpg'));bpy.ops.render.render(write_still=True)
 print('HOUND STUDY',label,flush=True)
