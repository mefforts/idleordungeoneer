"""Render actual native geometry at close and gameplay elevation. No geometry changes."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene
roots={o['landmark']:o for o in bpy.data.objects if o.get('landmark')}
cam=scene.camera;cam.data.type='ORTHO';scene.render.engine='CYCLES';scene.cycles.samples=28;scene.cycles.use_denoising=False;scene.cycles.device='CPU'
scene.render.resolution_x=scene.render.resolution_y=740;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
mat=bpy.data.materials.new('Review ground');mat.diffuse_color=(.040,.045,.052,1)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.025));bpy.context.object.data.materials.append(mat)
for key in ('foundry_arch','foundry_wall','ember_monolith','coal_cart'):
 r=roots[key];r.location=(0,0,0)
 for name,other in roots.items():
  for p in other.children:p.hide_render=name!=key
 bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();pts=[]
 for p in r.children:
  if p.type!='MESH':continue
  eo=p.evaluated_get(deps);m=eo.to_mesh();pts.extend(p.matrix_local@v.co for v in m.vertices);eo.to_mesh_clear()
 high=max(v.z for v in pts);width=max(v.x for v in pts)-min(v.x for v in pts);scale=max(high*1.17,width*1.27);target=Vector((0,0,high*.48))
 for tag,offset in [('front',(1.5,-8,2.4)),('game',(2.7,-7,7.0))]:
  cam.location=target+Vector(offset);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale*(1.07 if tag=='game' else 1);scene.render.filepath=str(out/(key+'-'+tag+'.png'));bpy.ops.render.render(write_still=True)
