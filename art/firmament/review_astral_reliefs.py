"""Consistent actual native views of the three refined existing landmarks."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
scene=bpy.context.scene;out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True);cam=scene.camera
scene.render.engine='CYCLES';scene.cycles.samples=28;scene.cycles.use_denoising=True
scene.render.resolution_x=720;scene.render.resolution_y=720;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=91
for key in ['astral_obelisk','star_dais','broken_bridge']:
 root=bpy.data.objects['landmark_'+key]
 for o in bpy.data.objects:
  if o.type=='MESH':o.hide_render=o.parent!=root
 bpy.context.view_layer.update()
 bounds=[o.matrix_world@Vector(v) for o in root.children if o.type=='MESH' for v in o.bound_box]
 a=Vector([min(v[i] for v in bounds) for i in range(3)]);b=Vector([max(v[i] for v in bounds) for i in range(3)]);c=(a+b)*.5
 s=max(b.x-a.x,b.y-a.y,b.z-a.z)
 for name,pos in [('Cool celestial studio key',(-3,-5,7)),('Cold silver rim',(5,-1,5)),('Quiet front bounce',(0,-4,2.5)),('Violet rear rim',(1,5,6))]:
  l=bpy.data.objects[name];l.location=c+Vector(pos)*max(1,s*.36);l.rotation_euler=(c-l.location).to_track_quat('-Z','Y').to_euler()
 for label,view in [('front',(0,-4.5,1.3 if key=='astral_obelisk' else 4.0)),('game',(1.80,-3.65,3.1))]:
  cam.location=c+Vector(view)*max(1,s*.57);cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=s*1.27
  scene.render.filepath=str(out/(key+'-'+label+'.jpg'));bpy.ops.render.render(write_still=True)
  print('ASTRAL NATIVE REVIEW',key,label,flush=True)
