"""Native cathedral greatsword couture evidence in bind and active combat poses."""
import bpy,sys,os
from mathutils import Vector
scene=bpy.context.scene;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
out=sys.argv[sys.argv.index('--')+1];os.makedirs(out,exist_ok=True)
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=True
scene.render.resolution_x=850;scene.render.resolution_y=850;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=90
cam=scene.camera
for tr in rig.animation_data.nla_tracks:tr.mute=True
for label,loc,target,scale,act,fr in [('greatsword-front',(-.50,-3.8,1.49),(-.436,-.05,1.44),1.57,None,0),('greatsword-root',(-1.0,-3.7,1.41),(-.436,-.05,1.27),.68,None,0),('greatsword-stance',(2.0,-4.7,2.0),(0,-.02,1.05),2.45,'greatsword stance',9),('greatsword-cleave',(-2.1,-4.7,2.0),(0,-.10,1.05),2.72,'greatsword cleave',14)]:
 for o in bpy.data.objects:
  if o.type!='MESH' or not o.get('asset_set'):continue
  group=o.get('asset_set');slot=o.get('equip_slot')
  show=group=='weapons' and slot=='greatsword' or bool(act) and (group in ('base','riftwarden'))
  o.hide_render=not show;o.hide_viewport=not show
 rig.animation_data.action=None
 for p in rig.pose.bones:p.matrix_basis.identity()
 if act:
  a=bpy.data.actions['Armory • '+act];rig.animation_data.action=a
  if getattr(a,'slots',None):rig.animation_data.action_slot=a.slots[0]
 scene.frame_set(fr);bpy.context.view_layer.update()
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=scale
 scene.render.filepath=os.path.join(out,label+'.jpg');bpy.ops.render.render(write_still=True)
 print('CATHEDRAL REVIEW',label,flush=True)
