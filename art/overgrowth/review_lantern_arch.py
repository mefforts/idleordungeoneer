"""Render the real native gate and two authored oak canopies from fixed cameras."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
scene=bpy.context.scene;out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True);cam=scene.camera
scene.render.engine='CYCLES';scene.cycles.samples=24 if '--draft' in sys.argv else 32;scene.cycles.use_denoising='--draft' not in sys.argv
scene.render.resolution_x=800;scene.render.resolution_y=800;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
roots={o['landmark']:o for o in bpy.data.objects if o.get('landmark')}
for k in ('weathered_shrine','ancient_oak','twisted_oak'):
 root=roots[k]
 for o in bpy.data.objects:
  if o.type=='MESH':o.hide_render=o.parent!=root and not o.name.startswith(('Gallery floor','Studio floor'))
 bpy.context.view_layer.update()
 V=[o.matrix_world@Vector(v) for o in root.children if o.type=='MESH' for v in o.bound_box]
 a=Vector([min(v[i] for v in V) for i in range(3)]);b=Vector([max(v[i] for v in V) for i in range(3)]);c=(a+b)*.5;scale=max(b.x-a.x,b.y-a.y,b.z-a.z)
 for name,xyz in [('Warm key',(-3,-5,7)),('Cool edge',(5,4,5)),('Face fill',(2,-5,3))]:
  ob=bpy.data.objects.get(name)
  if ob:ob.location=c+Vector(xyz)*max(.65,scale*.38);ob.rotation_euler=(c-ob.location).to_track_quat('-Z','Y').to_euler()
 views=[('front',(0,-5.5,1.5)),('game',(1.35,-3.55,3.7))] if k=='weathered_shrine' else [('game',(1.35,-3.55,3.7))]
 for label,view in views:
  cam.location=c+Vector(view)*max(.6,scale*.58);cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale*1.21
  scene.render.filepath=str(out/(k+'-'+label+'.jpg'));bpy.ops.render.render(write_still=True)
  print('LANTERN ARCH REVIEW',k,label,flush=True)
