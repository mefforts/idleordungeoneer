"""The actual paired waist cloth, folded in rest and in animated motion."""
import bpy,sys,os
from mathutils import Vector
scene=bpy.context.scene;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
out=sys.argv[sys.argv.index('--')+1];os.makedirs(out,exist_ok=True)
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=720;scene.render.resolution_y=720;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=88
cam=scene.camera
for t in rig.animation_data.nla_tracks:t.mute=True
for kit,w in [('oathbound','longsword'),('riftwarden','staff')]:
 for label,loc,target,scale,act,fr in [('rest',(1.7,-4.6,1.3),(0,0,.70),1.13,None,0),('advance',(2.1,-4.6,2.0),(0,-.05,.95),2.2,'shield advance' if kit=='oathbound' else 'staff advance',11),('attack',(-1.9,-4.7,1.7),(0,-.11,.92),2.32,'shield riposte' if kit=='oathbound' else 'staff cast',14)]:
  for o in bpy.data.objects:
   if o.type!='MESH' or not o.get('asset_set'):continue
   group=o.get('asset_set');slot=o.get('equip_slot');show=group=='base' or group==kit or bool(act) and group=='weapons' and (slot==w or kit=='oathbound' and slot=='shield')
   o.hide_render=not show;o.hide_viewport=not show
  rig.animation_data.action=None
  for p in rig.pose.bones:p.matrix_basis.identity()
  if act:
   a=bpy.data.actions['Armory • '+act];rig.animation_data.action=a
   if getattr(a,'slots',None):rig.animation_data.action_slot=a.slots[0]
  scene.frame_set(fr);bpy.context.view_layer.update()
  cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=scale
  scene.render.filepath=os.path.join(out,kit+'-'+label+'.jpg');bpy.ops.render.render(write_still=True)
  print('WAIST NATIVE REVIEW',kit,label,flush=True)
