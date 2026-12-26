"""Fixed native original fractured-observatory staff review."""
import bpy,sys,os
from mathutils import Vector
scene=bpy.context.scene;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
out=sys.argv[sys.argv.index('--')+1];os.makedirs(out,exist_ok=True)
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=True
scene.render.resolution_x=850;scene.render.resolution_y=850;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
cam=scene.camera
for tr in rig.animation_data.nla_tracks:tr.mute=True
for label,loc,target,scale,act,fr in [('staff-front',(-.436,-4,1.74),(-.436,-.05,1.73),.68,None,0),('staff-threequarter',(1.3,-4,2.1),(-.436,-.05,1.73),.73,None,0),('staff-stance',(2.0,-4.7,2.0),(0,-.02,1.05),2.45,'staff stance',9),('staff-cast',(-2.1,-4.7,2.0),(0,-.10,1.05),2.72,'staff cast',14)]:
 for o in bpy.data.objects:
  if o.type!='MESH' or not o.get('asset_set'):continue
  group=o.get('asset_set');slot=o.get('equip_slot')
  show=group=='weapons' and slot=='staff' or bool(act) and (group in ('base','riftwarden'))
  o.hide_render=not show;o.hide_viewport=not show
 rig.animation_data.action=None
 for p in rig.pose.bones:p.matrix_basis.identity()
 if act:
  a=bpy.data.actions['Armory • '+act];rig.animation_data.action=a
  if getattr(a,'slots',None):rig.animation_data.action_slot=a.slots[0]
 scene.frame_set(fr);bpy.context.view_layer.update()
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=scale
 scene.render.filepath=os.path.join(out,label+'.jpg');bpy.ops.render.render(write_still=True)
 print('FRACTURED STAFF REVIEW',label,flush=True)
