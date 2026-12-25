import bpy,os,sys
from mathutils import Vector
scene=bpy.context.scene;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
out=sys.argv[sys.argv.index('--')+1];os.makedirs(out,exist_ok=True)
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=False
scene.render.resolution_x=650;scene.render.resolution_y=700;scene.render.resolution_percentage=100
cam=scene.camera
for kit in ['wayfarer','oathbound','riftwarden']:
 for name,loc in [('three-quarter',(1.65,-4.5,2.03)),('side',(-4.2,-1.5,1.94))]:
  for o in bpy.data.objects:
   if o.type!='MESH' or not o.get('asset_set'):continue
   set_=o.get('asset_set');sl=o.get('equip_slot')
   visible=set_=='base' and sl!='hair' or set_==kit
   o.hide_render=not visible;o.hide_viewport=not visible
  rig.animation_data.action=bpy.data.actions['Idle • drawn weapon'];scene.frame_set(1)
  cam.location=loc;cam.rotation_euler=(Vector((0,0,1.665))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=.58
  scene.render.filepath=out+'/'+kit+'-'+name+'.png';bpy.ops.render.render(write_still=True)
  print('REVIEW',kit,name,flush=True)
