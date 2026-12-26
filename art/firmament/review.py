import bpy,sys,os
from mathutils import Vector
scene=bpy.context.scene;out=sys.argv[sys.argv.index('--')+1];cam=scene.camera
scene.render.resolution_x=840;scene.render.resolution_y=920;scene.cycles.samples=28;scene.cycles.use_denoising=False
for key in ['crystal_pinnacle','astral_gateway','split_spire','shard_boulder','crystal_arch','armillary','astral_obelisk','shard_cluster','star_dais','broken_bridge','split_column','moon_marker']:
 root=bpy.data.objects['landmark_'+key]
 for o in bpy.data.objects:
  if o.type!='MESH':continue
  o.hide_render=o.parent!=root
 bpy.context.view_layer.update()
 bounds=[o.matrix_world@Vector(v) for o in root.children if o.type=='MESH' for v in o.bound_box]
 a=Vector([min(v[i] for v in bounds) for i in range(3)]);b=Vector([max(v[i] for v in bounds) for i in range(3)]);c=(a+b)/2
 s=max(b.x-a.x,b.y-a.y,b.z-a.z)
 cam.location=c+Vector((1.80,-3.65,1.65))*max(1,s*.57);cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=s*1.35
 # Studio lamps travel with the reviewed module to make all near/far views
 # comparable, not darkening the modules arranged at the gallery corners.
 for name,pos in [('Cool celestial studio key',(-3,-5,7)),('Cold silver rim',(5,-1,5)),('Quiet front bounce',(0,-4,2.5)),('Violet rear rim',(1,5,6))]:
  light=bpy.data.objects[name];light.location=c+Vector(pos)*max(1,s*.36);light.rotation_euler=(c-light.location).to_track_quat('-Z','Y').to_euler()
 scene.render.filepath=out+'/'+key+'.png';bpy.ops.render.render(write_still=True)
 print('REVIEW',key,flush=True)
