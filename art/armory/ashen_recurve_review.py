"""Actual original modular recurve before-and-after in bind and draw poses."""
import bpy,sys,os
from mathutils import Vector
scene=bpy.context.scene;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
out=sys.argv[sys.argv.index('--')+1];os.makedirs(out,exist_ok=True)
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=True
scene.render.resolution_x=850;scene.render.resolution_y=850;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=91;cam=scene.camera
for tr in rig.animation_data.nla_tracks:tr.mute=True
for label,loc,target,scale,act,fr in [('bow-front',(.436,-3.8,.913),(.436,.03,.913),1.47,None,0),('bow-limb',(.6,-3.8,1.21),(.436,.0,1.21),.63,None,0),('bow-stance',(2.0,-4.7,2.0),(0,-.02,1.05),2.45,'bow stance',9),('bow-draw',(-2.1,-4.7,2.1),(0,-.10,1.05),2.60,'bow draw',14)]:
 for o in bpy.data.objects:
  if o.type!='MESH' or not o.get('asset_set'):continue
  group=o.get('asset_set');slot=o.get('equip_slot')
  show=group=='weapons' and slot=='bow' or bool(act) and group in ('base','riftwarden')
  o.hide_render=not show;o.hide_viewport=not show
 rig.animation_data.action=None
 for p in rig.pose.bones:p.matrix_basis.identity()
 if act:
  a=bpy.data.actions['Armory • '+act];rig.animation_data.action=a
  if getattr(a,'slots',None):rig.animation_data.action_slot=a.slots[0]
 scene.frame_set(fr);bpy.context.view_layer.update();cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=scale
 scene.render.filepath=os.path.join(out,label+'.jpg');bpy.ops.render.render(write_still=True)
 print('ASHEN RECURVE REVIEW',label,flush=True)
