import bpy,os,sys
from mathutils import Vector,Quaternion
from math import radians
scene=bpy.context.scene;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
out=sys.argv[sys.argv.index('--')+1];os.makedirs(out,exist_ok=True)
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=False
scene.render.resolution_x=700;scene.render.resolution_y=760;scene.render.resolution_percentage=100
cam=scene.camera
for o in bpy.data.objects:
 if o.type!='MESH' or not o.get('asset_set'):continue
 s=o.get('asset_set');sl=o.get('equip_slot')
 visible=s=='base' or (s=='wayfarer' and sl!='headgear')
 o.hide_render=not visible;o.hide_viewport=not visible
rig.animation_data.action=bpy.data.actions['Idle • drawn weapon'];scene.frame_set(1)
cam.location=(.65,-5,1.88);cam.rotation_euler=(Vector((0,0,1.682))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=.365
for mode in ['neutral','blink','intent','wince']:
 for p in rig.pose.bones:
  if p.name.startswith('face.'):p.location=(0,0,0);p.rotation_quaternion=Quaternion();p.scale=(1,1,1)
 for s in ('L','R'):
  eye=rig.pose.bones['face.eye.'+s];inner=rig.pose.bones['face.brow.inner.'+s];outer=rig.pose.bones['face.brow.outer.'+s];mouth=rig.pose.bones['face.mouth.'+s]
  if mode=='blink':eye.scale.y=.025;eye.location.y=-.0005
  if mode=='intent':
   eye.scale.y=.70;inner.location.y=-.004;outer.location.y=.0009;mouth.location.y=-.0015
  if mode=='wince':
   eye.scale.y=.13 if s=='L' else .34;inner.location.y=.003;outer.location.y=-.0025;mouth.location.y=-.001 if s=='L' else .003;mouth.location.z=.001
 bpy.context.view_layer.update()
 scene.render.filepath=out+'/'+mode+'.png';bpy.ops.render.render(write_still=True)
 print('EXPRESSION REVIEW',mode,flush=True)
