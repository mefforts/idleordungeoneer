"""Review native refined grave markers from playable and close perspectives."""
import bpy,sys,math
from mathutils import Vector
from pathlib import Path
scene=bpy.context.scene;out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
for o in list(bpy.data.objects):
 if o.type in ('CAMERA','LIGHT'):bpy.data.objects.remove(o,do_unlink=True)
camd=bpy.data.cameras.new('Mourning marker review');cam=bpy.data.objects.new('Mourning marker review',camd);scene.collection.objects.link(cam);scene.camera=cam;camd.type='ORTHO'
world=bpy.data.worlds.new('Overcast crypt review');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.10,.15,.19,1);world.node_tree.nodes['Background'].inputs[1].default_value=.45;scene.world=world
lights=[]
for name,col,power,size,delta in [('cold moon',(.62,.79,1),220,2,(-1.8,-2.0,3.2)),('warm taper',(1,.64,.33),85,.9,(1.6,-1.1,1.1)),('rim',(.42,.64,1),180,1.4,(.35,2.4,2.5))]:
 d=bpy.data.lights.new(name,'AREA');d.color=col;d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);lights.append((o,Vector(delta)))
scene.render.engine='CYCLES';scene.cycles.samples=48;scene.cycles.use_denoising=True;scene.render.resolution_x=900;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=91
for key,angle,zoom,label in [('grave_marker',(1.0,-4.7,1.0),1.65,'marker-front'),('grave_marker',(1.7,-4.3,2.2),1.1,'marker-close'),('grave_cluster',(2.0,-4.5,3.6),2.75,'cluster')]:
 root=next(o for o in bpy.data.objects if o.get('landmark')==key);children=set(root.children)
 for o in bpy.data.objects:
  if o.type!='MESH':continue
  o.hide_render=o not in children;o.hide_viewport=o not in children;o.hide_set(o not in children)
 bpy.context.view_layer.update()
 target=root.matrix_world@Vector((0,0,.73 if label!='marker-close' else .91))
 cam.location=target+Vector(angle);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();camd.ortho_scale=zoom
 for o,delta in lights:o.location=target+delta;o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
 scene.render.filepath=str(out/(label+'.jpg'));bpy.ops.render.render(write_still=True)
