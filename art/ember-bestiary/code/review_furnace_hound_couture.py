"""Render the same original native Hound from fixed gameplay and anatomical views."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ember_kit import sk
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene;cam=scene.camera
scene.render.engine='CYCLES';scene.cycles.samples=40;scene.cycles.use_denoising=True
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
rig=next(r for r in bpy.data.objects if r.type=='ARMATURE' and r.get('creature')=='furnace_hound')
for r in bpy.data.objects:
 if r.type=='ARMATURE' and r.get('creature'):
  r.location=(0,0,0)
  for o in r.children:
   if o.type=='MESH':o.hide_render=r!=rig
  r.animation_data.action=None
  for t in r.animation_data.nla_tracks:t.mute=True
  for p in r.pose.bones:p.matrix_basis.identity()
for label,xyz,target,scale,phase in [
 ('front',(2,-4,1.8),(0,0,.64),2.55,None),
 ('profile',(4,-1.5,1.4),(0,0,.64),2.55,None),
 ('face',(2.25,-4,1.55),(0,-.72,.91),.91,None),
 ('game',(1.6,-4,4.2),(0,0,.64),2.55,None),
 ('attack',(2.1,-4,3.1),(0,0,.64),2.55,('attack',13))]:
 if phase:
  a=bpy.data.actions['furnace_hound • '+phase[0]];rig.animation_data.action=a
  if getattr(a,'slots',None):rig.animation_data.action_slot=a.slots[0]
  scene.frame_set(phase[1])
 else:
  rig.animation_data.action=None
  for p in rig.pose.bones:p.matrix_basis.identity()
 bpy.context.view_layer.update()
 sk.render(cam,str(out/(label+'.jpg')),xyz,target,scale,850)
 print('FURNACE HOUND NATIVE REVIEW',label,flush=True)
