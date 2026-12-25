"""Native art review: actual authored model and motion at combat key poses."""
import bpy,os,sys
from mathutils import Vector
scene=bpy.context.scene;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
out=sys.argv[sys.argv.index('--')+1];os.makedirs(out,exist_ok=True)
scene.render.engine='CYCLES';scene.cycles.samples=28;scene.cycles.use_denoising=False
scene.render.resolution_x=550;scene.render.resolution_y=650;scene.render.resolution_percentage=100
cam=scene.camera
for label,slot,kit,loc,target,scale,act,frame in [
 ('bow-draw','bow','wayfarer',(2.4,-4.5,2.0),(0,-.10,1.05),2.65,'bow draw',6),
 ('bow-side','bow','wayfarer',(-4.8,-1.0,1.9),(0,-.10,1.05),2.65,'bow draw',6),
 ('glaive','glaive','oathbound',(2.0,-4.5,2.1),(0,-.15,.95),2.8,'glaive thrust',14),
 ('greatsword','greatsword','oathbound',(2.2,-4.7,2.05),(0,0,1.15),2.75,'greatsword cleave',8),
 ('staff','staff','riftwarden',(2.1,-4.5,2.0),(0,-.12,1.08),2.65,'staff cast',14),
 ('shield','longsword','oathbound',(-2.1,-4.7,2.0),(0,-.1,1.05),2.55,'shield riposte',14),
 ('bow-idle','bow','wayfarer',(2.0,-4.7,2.1),(0,-.05,1.0),2.5,'bow stance',18),
 ]:
 for o in bpy.data.objects:
  if o.type!='MESH' or not o.get('asset_set'):continue
  set_=o.get('asset_set');sl=o.get('equip_slot')
  visible=set_=='base' and sl!='hair' or set_==kit or set_=='weapons' and (sl==slot or label=='shield' and sl=='shield')
  o.hide_render=not visible;o.hide_viewport=not visible
 rig.animation_data.action=bpy.data.actions['Armory • '+act];scene.frame_set(frame)
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=scale
 scene.render.filepath=out+'/'+label+'.png';bpy.ops.render.render(write_still=True)
 print('REVIEW',label,flush=True)
