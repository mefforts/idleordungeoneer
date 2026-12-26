"""Create the editable six-creature master and its game-ready skinned catalog."""
import sys,os,math
from pathlib import Path
sys.path.insert(0,os.path.dirname(__file__))
from crypt_creature_kit import *
from build_spirits import build_shade,build_shroudling
from build_thrall import build_thrall
from build_insects import build_moth,build_scarab
from build_crawler import build_crawler
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
sk.clear();rigs=[]
for fn in [build_shade,build_thrall,build_moth,build_scarab,build_shroudling,build_crawler]:
 r=fn();rigs.append((r,list(sk.PARTS)))
 for clip in [a for a in bpy.data.actions if a.name.startswith(r['creature']+' • ')]:
  tr=r.animation_data.nla_tracks.new();tr.name=clip.name;strip=tr.strips.new(clip.name,0,clip);strip.name=clip.name;tr.mute=True
 r.animation_data.action=None
 print('BUILT',r['creature'],len(sk.PARTS),flush=True)
sk.SC.render.fps=30
cam=sk.setup_studio();sk.SC.cycles.samples=32;sk.SC.cycles.use_denoising=False
# Arrange the native sculpt master as a genuine, hand-editable gallery.
for i,(rig,_) in enumerate(rigs):
 rig.location=((i%3-1)*3.10,(i//3)*2.70,0)
sk.camera(cam,(3,-9,7),(0,1.2,.7),9.5);sk.SC.render.resolution_x=1500;sk.SC.render.resolution_y=1050
for image in bpy.data.images:
 if image.packed_file and image.name.endswith('.png'):image.filepath='//../materials/'+image.name
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Sepulchral-Bestiary.blend'),compress=True)
for r,_ in rigs:r.location=(0,0,0)
bpy.context.view_layer.update()
# A native close/angle/attack review; not part of the runtime catalog.
for r,parts in rigs:
 for rr,pp in rigs:
  for ob in pp:ob.hide_render=rr!=r
 k=r['creature'];s={'shade':2.2,'bone_thrall':2.2,'grave_moth':2.82,'bone_scarab':1.70,'shroudling':1.50,'grave_crawler':2.28}[k]
 h={'shade':.83,'bone_thrall':.89,'grave_moth':.60,'bone_scarab':.35,'shroudling':.56,'grave_crawler':.43}[k]
 for label,xyz,phase in [('front',(1.1,-4,1.72),None),('game',(.8,-4,4.2),None),('attack',(.9,-4,3.1),('attack',13))]:
  if phase:r.animation_data.action=next(a for a in bpy.data.actions if a.name==k+' • '+phase[0]);sk.SC.frame_set(phase[1])
  else:r.animation_data.action=None
  sk.render(cam,str(out/(k+'-'+label+'.png')),xyz,(0,0,h),s,780)
  if phase:
   r.animation_data.action=None
   for b in r.pose.bones:b.rotation_euler=(0,0,0);b.location=(0,0,0);b.scale=(1,1,1)
 for pp in [parts]:
  for ob in pp:ob.hide_render=False
# The game catalog keeps both skin-weight tiers and exact mesh attachment to
# the one armature. High native geometry remains in the .blend above.
def tris(o):return sum(max(0,len(p.vertices)-2) for p in o.data.polygons)
def reduce(o,budget):
 if tris(o)>budget:
  activate(o);md=o.modifiers.new('Silhouette preserving distance surface','DECIMATE');md.ratio=budget/tris(o);md.use_collapse_triangulate=True
  bpy.ops.object.modifier_move_up(modifier=md.name);bpy.ops.object.modifier_apply(modifier=md.name)
 # Remove degenerate faces before glTF triangulation without altering weights.
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.dissolve_degenerate(bm,dist=0.0000003,edges=list(bm.edges));bm.to_mesh(o.data);bm.free()
 o.data.validate(verbose=False);o.data.update()
budget={'shade':(11500,4500),'bone_thrall':(16500,4300),'grave_moth':(14200,1800),'bone_scarab':(12400,1600),'shroudling':(11200,4300),'grave_crawler':(16100,1700)}
export=[]
for rig,parts in rigs:
 k=rig['creature'];export.append(rig)
 for group,meshparts,cap in [('core',[p for p in parts if not p.get('detail_face')],budget[k][0]),('face',[p for p in parts if p.get('detail_face')],budget[k][1])]:
  if not meshparts:continue
  bpy.ops.object.select_all(action='DESELECT')
  for ob in meshparts:ob.hide_render=False;ob.select_set(True)
  ob=meshparts[0];bpy.context.view_layer.objects.active=ob
  bpy.ops.object.join();ob.name=k+' '+group+' skinned sculpture';original=tris(ob);reduce(ob,cap);export.append(ob)
  print('OPTIMIZED',k,group,original,'->',tris(ob),flush=True)
  if group=='core':
   ob['sculpture_lod']='near';low=ob.copy();low.data=ob.data.copy();ob.users_collection[0].objects.link(low);low.name=k+' distance sculpture';low['sculpture_lod']='far';reduce(low,round(cap*.43));export.append(low)
   print('DISTANCE',k,tris(low),flush=True)
 for track in rig.animation_data.nla_tracks:track.mute=False
for m in sk.MATS.values():
 nd=m.node_tree.nodes;bs=nd.get('Principled BSDF');images=[n for n in nd if n.type=='TEX_IMAGE' and n.image and n.image.name.endswith('-color.png')]
 if images:m.node_tree.links.new(images[0].outputs['Color'],bs.inputs['Base Color']);bs.inputs['Base Color'].default_value=(1,1,1,1)
 m.use_backface_culling=False
bpy.ops.object.select_all(action='DESELECT')
for ob in export:ob.select_set(True)
props=bpy.ops.export_scene.gltf.get_rna_type().properties
args=dict(filepath=str(out/'cryptCreatures.glb'),export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='NLA_TRACKS',export_extras=True,export_skins=True,export_apply=False,export_normals=True,export_tangents=False,export_image_format='JPEG',export_jpeg_quality=88,export_yup=True)
if 'export_vertex_color' in props:args['export_vertex_color']='ACTIVE'
bpy.ops.export_scene.gltf(**args)
