"""Fixed native views of original Bone Thrall skull, garment folds and articulated attack."""
import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'overgrowth'))
import sculpt_kit as sk
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene;cam=scene.camera
scene.render.engine='CYCLES';scene.cycles.samples=30;scene.cycles.use_denoising=True
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
rig=next(r for r in bpy.data.objects if r.type=='ARMATURE' and r.get('creature')=='bone_thrall')
for r in bpy.data.objects:
 if r.type=='ARMATURE' and r.get('creature'):
  r.location=(0,0,0)
  for o in r.children_recursive:
   if o.type=='MESH':o.hide_render=r!=rig
  r.animation_data.action=None
  for tr in r.animation_data.nla_tracks:tr.mute=True
  for p in r.pose.bones:p.matrix_basis.identity()
for label,xyz,target,scale,phase in [
 ('shoulder',(-1.4,-4,3.1),(-.10,.0,1.33),.60,None),
 ('shoulderBack',(-2.2,4,2.9),(-.12,.03,1.28),.62,None),
 ('face',(1.2,-4,2.3),(0,-.035,1.62),.57,None),
 ('cloth',(.75,-4,2.3),(0,-.045,.9),1.14,None),
 ('backcloth',(2.1,4,2.3),(0,.07,1.05),1.26,None),
 ('game',(1.45,-4,4.1),(0,0,.89),2.14,None),
 ('attack',(1.55,-4,3.3),(0,0,.89),2.14,('attack',13)),
 ('mantleSwing',(-1.65,-4,2.5),(-.03,.0,1.34),1.12,('attack',20)),
 ('stride',(2.6,-3.2,1.65),(0,0,.8),1.18,('travel',21)),
 ('advance',(-1.4,-4,1.46),(0,0,.8),1.10,('travel',5))]:
 if phase:
  a=bpy.data.actions['bone_thrall • '+phase[0]];rig.animation_data.action=a
  if getattr(a,'slots',None):rig.animation_data.action_slot=a.slots[0]
  scene.frame_set(phase[1])
 else:
  rig.animation_data.action=None
  for p in rig.pose.bones:p.matrix_basis.identity()
 bpy.context.view_layer.update()
 sk.render(cam,str(out/(label+'.jpg')),xyz,target,scale,800)
 print('BONE THRALL NATIVE REVIEW',label,flush=True)
