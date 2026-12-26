"""Render actual shield grasp with the original shield leaf and native pose."""
import bpy,sys,math,json,re
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
scene=bpy.context.scene;out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');rig.hide_viewport=False;rig.hide_set(False)
for t in rig.animation_data.nla_tracks:t.mute=True
for o in list(bpy.data.objects):
 if o.type in ('CAMERA','LIGHT'):bpy.data.objects.remove(o,do_unlink=True)
hand=next(o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Sculpted carpus, thenar and metacarpal fan L'))
handle=next(o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Shield • fitted hand grip — leather'))
mesh=[o for o in bpy.data.objects if o.type=='MESH']
def show(kit,diagnostic=False):
 for o in mesh:
  s=o.get('asset_set');slot=str(o.get('equip_slot',''));n=o.name
  yes=s=='weapons' and slot=='shield' or o==hand or (s==kit and slot.split('.')[0]=='hands') or (s in ('base',kit) and any(g.name=='forearm.L' for g in o.vertex_groups))
  if not diagnostic:yes=yes or s=='base' or (s==kit and slot not in ('helmet','head'))
  o.hide_render=not yes;o.hide_viewport=not yes;o.hide_set(not yes)
 bpy.context.view_layer.update()
cd=bpy.data.cameras.new('Interior shield grip');cam=bpy.data.objects.new('Grip studio camera',cd);scene.collection.objects.link(cam);scene.camera=cam;cd.type='ORTHO';cd.ortho_scale=.46
lights=[]
for n,col,en,size,offset in [('Pale key',(1,.86,.72),12,.29,(-.20,-.22,-.27)),('Blue fill',(.66,.82,1),7,.32,(.17,.23,-.23)),('Warm rake',(1,.64,.40),6,.18,(-.28,.21,.06))]:
 l=bpy.data.lights.new(n,'AREA');l.color=col;l.energy=en;l.shape='DISK';l.size=size;o=bpy.data.objects.new(n,l);scene.collection.objects.link(o);lights.append((o,Vector(offset)))
world=bpy.data.worlds.new('Shield grip studio');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.07,.1,.15,1);world.node_tree.nodes['Background'].inputs[1].default_value=.5;scene.world=world
scene.render.engine='CYCLES';scene.cycles.samples=36;scene.cycles.use_denoising=True;scene.render.resolution_x=680;scene.render.resolution_y=750;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=91
for phase,style in [(0,'stance'),(.48,'riposte')]:
 a=bpy.data.actions['Armory • shield '+style];rig.animation_data.action=a
 if getattr(a,'slots',None):rig.animation_data.action_slot=a.slots[0]
 start,end=a.frame_range;scene.frame_set(round(start+phase*(end-start)));show('oathbound',True)
 dg=bpy.context.evaluated_depsgraph_get();dg.update();I=(rig.matrix_world@rig.pose.bones['weapon.L'].matrix).inverted();M=I.inverted();e=handle.evaluated_get(dg);m=e.to_mesh();points=[I@e.matrix_world@v.co for v in m.vertices];tree=BVHTree.FromPolygons(points,[tuple(p.vertices) for p in m.polygons]);e.to_mesh_clear()
 h=hand.evaluated_get(dg);hm=h.to_mesh();stats={}
 for v in hand.data.vertices:
  g=max(((q.weight,hand.vertex_groups[q.group].name) for q in v.groups),default=(0,''))
  if v.index%4 or g[0]<.6 or not re.match(r'(index|middle|ring|little|thumb)\.0[23]\.L',g[1]):continue
  p=I@h.matrix_world@hm.vertices[v.index].co;co,n,_,d=tree.find_nearest(p);stats.setdefault(g[1].split('.')[0],[]).append(d if (p-co).dot(n)>=0 else -d)
 h.to_mesh_clear()
 report={k:{'near':min(abs(x) for x in v),'fraction':sum(-.0015<=x<=.004 for x in v)/len(v),'penetration':min(v)} for k,v in stats.items()}
 print('ACTUAL SHIELD CONTACT',style,json.dumps(report),flush=True)
 assert sum(q['fraction']>.035 for q in report.values())>=4,report
 assert sum(q['penetration']<-.007 for q in report.values())<=1,report
 center=sum(points,Vector())/len(points);target=M@center
 for index,offset in enumerate((Vector((.25,-.19,-.48)),Vector((-.24,.18,-.47)))):
  cam.location=target+M.to_quaternion()@offset;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
  for l,o in lights:l.location=target+M.to_quaternion()@o;l.rotation_euler=(target-l.location).to_track_quat('-Z','Y').to_euler()
  scene.render.filepath=str(out/(style+'-'+str(index)+'.jpg'));bpy.ops.render.render(write_still=True)
