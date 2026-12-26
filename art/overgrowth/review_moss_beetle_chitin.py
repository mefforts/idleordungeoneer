"""Fixed native views of actual articulated Moss Beetle model before and after."""
import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sculpt_kit as sk
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene;cam=scene.camera
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=True
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
rig=next(r for r in bpy.data.objects if r.type=='ARMATURE' and r.get('creature')=='moss_beetle')
for r in bpy.data.objects:
 if r.type=='ARMATURE' and r.get('creature'):
  r.location=(0,0,0)
  for o in r.children_recursive:
   if o.type=='MESH':o.hide_render=r!=rig
  r.animation_data.action=None
  for tr in r.animation_data.nla_tracks:tr.mute=True
  for p in r.pose.bones:p.matrix_basis.identity()
for label,xyz,target,scale,phase in [
 ('front',(2,-4,2.5),(0,-.10,.36),1.95,None),
 ('profile',(4,-1.5,1.85),(0,-.10,.36),1.95,None),
 ('elytra',(1.1,-.5,5),(0,.10,.36),1.48,None),
 ('game',(1.6,-4,4.2),(0,-.10,.36),1.95,None),
 ('attack',(2,-4,3.0),(0,-.10,.36),1.95,('attack',13))]:
 if phase:
  a=bpy.data.actions['moss_beetle • '+phase[0]];rig.animation_data.action=a
  if getattr(a,'slots',None):rig.animation_data.action_slot=a.slots[0]
  scene.frame_set(phase[1])
 else:
  rig.animation_data.action=None
  for p in rig.pose.bones:p.matrix_basis.identity()
 bpy.context.view_layer.update()
 sk.render(cam,str(out/(label+'.jpg')),xyz,target,scale,800)
 print('MOSS BEETLE NATIVE REVIEW',label,flush=True)
