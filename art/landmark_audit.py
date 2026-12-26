"""Native landmark review from the actual editable gallery, not concepts."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);out.mkdir(parents=True,exist_ok=True);keys=args[1:]
scene=bpy.context.scene
roots={o['landmark']:o for o in bpy.data.objects if o.get('landmark')}
for o in list(bpy.data.objects):
 if o.type in ('LIGHT','CAMERA'):bpy.data.objects.remove(o,do_unlink=True)
cd=bpy.data.cameras.new('Landmark studio');cam=bpy.data.objects.new('Landmark studio',cd);scene.collection.objects.link(cam);scene.camera=cam;cd.type='ORTHO'
world=bpy.data.worlds.new('Review world');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.12,.15,.19,1);world.node_tree.nodes['Background'].inputs[1].default_value=.48;scene.world=world
lamps=[]
for name,color,power,offset,size in [('Warm key',(1,.86,.72),850,(-3.5,-5,6),4),('Natural fill',(.69,.84,1),350,(4,-3,3),5),('Cool edge',(.55,.76,1),1150,(3,5,6),3.5)]:
 l=bpy.data.lights.new(name,'AREA');l.color=color;l.energy=power;l.size=size;o=bpy.data.objects.new(name,l);scene.collection.objects.link(o);lamps.append((o,offset,power,size))
scene.render.engine='CYCLES';scene.cycles.samples=28;scene.cycles.use_denoising=True;scene.render.resolution_x=620;scene.render.resolution_y=690;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=88
for key in keys:
 root=roots[key];parts=[o for o in root.children if o.type=='MESH'];assert parts,key
 for o in bpy.data.objects:
  if o.type=='MESH':o.hide_render=o.parent!=root;o.hide_set(o.parent!=root);o.hide_viewport=o.parent!=root
 bpy.context.view_layer.update()
 pts=[o.matrix_world@Vector(v) for o in parts for v in o.bound_box]
 a=Vector([min(v[i] for v in pts) for i in range(3)]);b=Vector([max(v[i] for v in pts) for i in range(3)]);center=(a+b)/2;span=max(b-a)
 print('LANDMARK',key,'root',tuple(root.location),'local bounds',tuple(a-root.location),tuple(b-root.location),'parts',len(parts),flush=True)
 for o in parts:
  if any(word in o.name.lower() for word in ['hood','furnace','mantle','firebrick','arch','crest','gate','panel','door','chimney','face','pressure','band','relief','ring','stone','pillar','pedestal','monolith','crown','shield','bowl']):
   q=[o.matrix_local@Vector(v) for v in o.bound_box];lo=[round(min(v[i] for v in q),4) for i in range(3)];hi=[round(max(v[i] for v in q),4) for i in range(3)]
   print('PART',key,json.dumps([o.name,len(o.data.vertices),lo,hi,[m.name for m in o.data.materials if m]]),flush=True)
 cam.location=center+Vector((1.75,-3.5,1.95))*max(1,span*.6);cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cd.ortho_scale=span*1.37
 for o,offset,power,size in lamps:
  scale=max(.60,span*.36);o.location=center+Vector(offset)*scale;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler();o.data.energy=power*scale*scale;o.data.size=size*scale
 scene.render.filepath=str(out/(key+'.jpg'));bpy.ops.render.render(write_still=True)
