"""Studio review of the real native Wraithwood tree and its bark channels."""
import bpy,sys
from mathutils import Vector
from pathlib import Path
scene=bpy.context.scene;out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
root=next(o for o in bpy.data.objects if o.get('landmark')=='dead_tree')
for o in list(bpy.data.objects):
 if o.type in ('CAMERA','LIGHT'):bpy.data.objects.remove(o,do_unlink=True)
 elif o.type=='MESH':
  o.hide_render=o.parent!=root;o.hide_viewport=o.parent!=root;o.hide_set(o.parent!=root)
root.location=(0,0,0);bpy.context.view_layer.update()
pts=[o.matrix_local@v.co for o in root.children if o.type=='MESH' for v in o.data.vertices]
lo=Vector([min(p[k] for p in pts) for k in range(3)]);hi=Vector([max(p[k] for p in pts) for k in range(3)]);size=max(hi-lo);center=(lo+hi)*.5
camd=bpy.data.cameras.new('Wraithwood camera');cam=bpy.data.objects.new('Wraithwood camera',camd);scene.collection.objects.link(cam);scene.camera=cam;camd.type='ORTHO'
world=bpy.data.worlds.new('Clouded crypt review');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.12,.15,.18,1);world.node_tree.nodes['Background'].inputs[1].default_value=.48;scene.world=world
for name,col,power,fac,delta in [('cold key',(.76,.85,1),130,.65,(-1.0,-1.4,1.5)),('amber edge',(1,.72,.48),65,.5,(1.2,-1,.7)),('moon rim',(.62,.77,1),170,.65,(.7,1.4,1.4))]:
 d=bpy.data.lights.new(name,'AREA');d.color=col;d.energy=power*size*size;d.shape='DISK';d.size=size*fac;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=center+Vector(delta)*size;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=True;scene.render.resolution_x=800;scene.render.resolution_y=800;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
for label,d,zoom,target in [('front',(.2,-2.8,.4),1.13,center),('side',(2.8,-1,.7),1.13,center),('game',(1,-2.6,2.5),1.13,center),('bark',(.15,-2.5,.30),.47,center+Vector((0,0,-size*.15)))]:
 cam.location=target+Vector(d)*size;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();camd.ortho_scale=size*zoom
 scene.render.filepath=str(out/(label+'.jpg'));bpy.ops.render.render(write_still=True)
 print('WRAITHWOOD NATIVE REVIEW',label,flush=True)
