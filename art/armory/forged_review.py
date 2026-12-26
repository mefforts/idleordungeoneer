"""Review three existing playable sets: shoulder silhouette, actual skinned
combat pose, and individual layered armor. The same camera and lights are
used before/after; the native file itself is never saved by this script."""
import bpy,sys,os
from mathutils import Vector
scene=bpy.context.scene;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
out=sys.argv[sys.argv.index('--')+1];os.makedirs(out,exist_ok=True)
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=720;scene.render.resolution_y=720;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=89
cam=scene.camera
for t in rig.animation_data.nla_tracks:t.mute=True
for kit,weapon,action,frame in [('wayfarer','bow','bow draw',6),('oathbound','longsword','shield riposte',14),('riftwarden','staff','staff cast',14)]:
 for label,loc,target,scale,act,fr in [('front',(2.2,-4.5,2.1),(0,-.02,1.34),1.03,None,0),('pose',(2.5,-4.5,3.0),(0,-.10,1.05),2.40,action,frame),('rear',(-2.1,4.9,2.2),(0,0,1.40),1.05,None,0)]:
  for o in bpy.data.objects:
   if o.type!='MESH' or not o.get('asset_set'):continue
   group=o.get('asset_set');slot=o.get('equip_slot');show=group=='base' or group==kit or (label=='pose' and group=='weapons' and (slot==weapon or (kit=='oathbound' and slot=='shield')))
   o.hide_render=not show;o.hide_viewport=not show
  rig.animation_data.action=None
  for p in rig.pose.bones:p.matrix_basis.identity()
  if act:
   a=bpy.data.actions['Armory • '+act];rig.animation_data.action=a
   if getattr(a,'slots',None):rig.animation_data.action_slot=a.slots[0]
  scene.frame_set(fr);bpy.context.view_layer.update()
  cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=scale
  scene.render.filepath=os.path.join(out,kit+'-'+label+'.jpg');bpy.ops.render.render(write_still=True)
  print('FORGED REVIEW',kit,label,flush=True)
