import bpy,os,sys
from mathutils import Vector
scene=bpy.context.scene;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
out=sys.argv[sys.argv.index('--')+1];os.makedirs(out,exist_ok=True)
scene.render.engine='CYCLES';scene.cycles.samples=30;scene.cycles.use_denoising=False
scene.render.resolution_x=650;scene.render.resolution_y=650;scene.render.resolution_percentage=100
cam=scene.camera
for kit in ['wayfarer','oathbound','riftwarden']:
 for mode,act,frame,loc in [('stance','Idle • drawn weapon',1,(1.45,-3.0,.70)),('stride','Armory • glaive advance',11,(-2.4,-2.8,.76))]:
  for o in bpy.data.objects:
   if o.type!='MESH' or not o.get('asset_set'):continue
   set_=o.get('asset_set');sl=o.get('equip_slot');visible=set_=='base' and sl!='hair' or set_==kit or set_=='weapons' and sl=='glaive'
   o.hide_render=not visible;o.hide_viewport=not visible
  rig.animation_data.action=bpy.data.actions[act];scene.frame_set(frame)
  cam.location=loc;cam.rotation_euler=(Vector((0,0,.28))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=.80
  scene.render.filepath=out+'/'+kit+'-'+mode+'.png';bpy.ops.render.render(write_still=True)
  print('REVIEW',kit,mode,flush=True)
