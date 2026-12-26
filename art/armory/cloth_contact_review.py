"""Review actual native garments at the worst moving poses, not only idle."""
import sys,bpy,math,json
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');rig.hide_set(False);rig.hide_viewport=False
for track in rig.animation_data.nla_tracks:track.mute=True
scene.render.engine='CYCLES';scene.cycles.samples=28;scene.cycles.use_denoising=False
scene.render.resolution_x=700;scene.render.resolution_y=810;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=91
cam=scene.camera;cam.data.type='ORTHO';cam.data.ortho_scale=1.94
cases=[('oathbound','longsword','Armory • shield riposte',14),('oathbound','bow','Armory • bow advance',13),('wayfarer','glaive','Armory • glaive advance',1),('riftwarden','staff','Defeat • collapse',23),('oathbound','greatsword','Armory • greatsword cleave',8)]
for kit,weapon,act,frame in cases:
 for o in bpy.data.objects:
  if o.type!='MESH' or not o.get('asset_set'):continue
  a,slot=o.get('asset_set'),o.get('equip_slot')
  show=(a=='base' and slot!='hair') or a==kit or (a=='weapons' and (slot==weapon or kit=='oathbound' and weapon=='longsword' and slot=='shield'))
  o.hide_render=not show;o.hide_viewport=not show;o.hide_set(not show)
 action=bpy.data.actions[act];rig.animation_data.action=action
 if hasattr(action,'slots') and len(action.slots):rig.animation_data.action_slot=action.slots[0]
 scene.frame_set(frame);bpy.context.view_layer.update()
 target=Vector((0,.1,.78));cam.location=(-2.55,5.20,1.8);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 scene.render.filepath=str(out/(kit+'-'+weapon+'.jpg'));bpy.ops.render.render(write_still=True)
 print('ACTUAL CLOTH REVIEW',kit,act,frame,flush=True)
