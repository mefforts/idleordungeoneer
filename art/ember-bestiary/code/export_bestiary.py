"""Create the original six-species Embervault native master and compact,
rigged, mobile-oriented near/far catalog. Preserve per-species editable
sculpt geometry, original material maps, and actual weighted animations."""
import sys,os,math,json,struct
from pathlib import Path
sys.path.insert(0,os.path.dirname(__file__))
from ember_kit import *
from gait_fit import fit_grounded_gait
from emberling import build_emberling
from ash_imp import build_imp
from slag_beetle import build_beetle
from soot_wisp import build_wisp
from furnace_hound import build_hound
from obsidian_crawler import build_crawler
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
review='--review' in sys.argv
if '--native-edit' in sys.argv:
 rigs=[]
 for r in bpy.data.objects:
  if r.type=='ARMATURE' and r.get('creature'):
   rigs.append((r,[o for o in r.children if o.type=='MESH']))
 order=['emberling','ash_imp','slag_beetle','soot_wisp','furnace_hound','obsidian_crawler']
 rigs.sort(key=lambda q:order.index(q[0]['creature']))
 assert [r['creature'] for r,_ in rigs]==order
 for r,_ in rigs:
  r.animation_data.action=None
  for p in r.pose.bones:p.matrix_basis.identity()
  for tr in r.animation_data.nla_tracks:tr.mute=True
 sk.MATS={m.name:m for m in bpy.data.materials if m.name.startswith('Embervault bestiary • ')}
 assert len(sk.MATS)>=6
 cam=sk.SC.camera
else:
 sk.clear();rigs=[]
 for fn in [build_emberling,build_imp,build_beetle,build_wisp,build_hound,build_crawler]:
  r=fn();parts=list(sk.PARTS);rigs.append((r,parts));fit_grounded_gait(r,parts)
  for clip in [a for a in bpy.data.actions if a.name.startswith(r['creature']+' • ')]:
   tr=r.animation_data.nla_tracks.new();tr.name=clip.name;strip=tr.strips.new(clip.name,0,clip);strip.name=clip.name;tr.mute=True
  r.animation_data.action=None
  print('BUILT',r['creature'],len(parts),'meshes',len(r.data.bones),'bones',flush=True)
 sk.SC.render.fps=30
 cam=sk.setup_studio();sk.SC.cycles.samples=32;sk.SC.cycles.use_denoising=False
 for i,(r,_) in enumerate(rigs):r.location=((i%3-1)*2.70,(i//3)*2.85,0)
 sk.camera(cam,(3,-9,7),(0,1.2,.7),8.8);sk.SC.render.resolution_x=1500;sk.SC.render.resolution_y=1050
 for im in bpy.data.images:
  if im.packed_file and im.name.endswith('.png'):im.filepath='//../materials/'+im.name
 bpy.ops.wm.save_as_mainfile(filepath=str(out/'Embervault-Bestiary.blend'),compress=True)
for r,_ in rigs:r.location=(0,0,0)
bpy.context.view_layer.update()
if review:
 for r,parts in rigs:
  for rr,pp in rigs:
   for ob in pp:ob.hide_render=rr!=r
  k=r['creature'];s={'emberling':1.64,'ash_imp':1.89,'slag_beetle':1.58,'soot_wisp':1.78,'furnace_hound':2.55,'obsidian_crawler':2.06}[k]
  h={'emberling':.65,'ash_imp':.73,'slag_beetle':.33,'soot_wisp':.73,'furnace_hound':.64,'obsidian_crawler':.51}[k]
  for label,xyz,phase in [('front',(2,-4,1.8),None),('game',(1.6,-4,4.2),None),('attack',(2.1,-4,3.1),('attack',13)),('travel',(2.7,-4,2.4),('travel',8))]:
   if phase:
    a=bpy.data.actions[k+' • '+phase[0]];r.animation_data.action=a
    if getattr(a,'slots',None):r.animation_data.action_slot=a.slots[0]
    sk.SC.frame_set(phase[1])
   else:r.animation_data.action=None
   sk.render(cam,str(out/(k+'-'+label+'.png')),xyz,(0,0,h),s,800)
   if phase:
    r.animation_data.action=None
    for b in r.pose.bones:b.rotation_euler=(0,0,0);b.location=(0,0,0);b.scale=(1,1,1)
  for ob in parts:ob.hide_render=False
def tris(o):return sum(max(0,len(p.vertices)-2) for p in o.data.polygons)
def activate(o):
 bpy.ops.object.select_all(action='DESELECT');o.hide_set(False);o.hide_viewport=False;o.select_set(True);bpy.context.view_layer.objects.active=o
def reduce(o,budget):
 if tris(o)>budget:
  activate(o);md=o.modifiers.new('Silhouette preserving distance surface','DECIMATE');md.ratio=budget/tris(o);md.use_collapse_triangulate=True
  bpy.ops.object.modifier_move_up(modifier=md.name);bpy.ops.object.modifier_apply(modifier=md.name)
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.dissolve_degenerate(bm,dist=.0000003,edges=list(bm.edges));bm.to_mesh(o.data);bm.free()
 o.data.validate(verbose=False);o.data.update()
budget={'emberling':(11800,2200),'ash_imp':(16500,3200),'slag_beetle':(13900,1900),'soot_wisp':(13000,2400),'furnace_hound':(16500,2300),'obsidian_crawler':(16400,1800)}
export=[];stats={}
for rig,parts in rigs:
 k=rig['creature'];export.append(rig);stats[k]={'bones':len(rig.data.bones),'gaitStride':rig.get('gait_stride')}
 # Optics and tiny expressive facial contours are shared by both runtime
 # distance tiers. Their pupil, eyelid and materials never disappear at LOD.
 for ob in parts:
  n=ob.name.lower()
  if any(q in n for q in ('optic','furnace eye','ember eye','orbital hollow','eye gleam','eye catch','little molten mouth','fang','canine tooth','imp hooked finger claw')):
   ob['detail_face']=True
 for group,meshparts,cap in [('core',[p for p in parts if not p.get('detail_face')],budget[k][0]),('face',[p for p in parts if p.get('detail_face')],budget[k][1])]:
  if not meshparts:continue
  bpy.ops.object.select_all(action='DESELECT')
  for ob in meshparts:ob.hide_render=False;ob.select_set(True)
  ob=meshparts[0];bpy.context.view_layer.objects.active=ob
  bpy.ops.object.join();ob.name=k+' '+group+' skinned sculpture';original=tris(ob);reduce(ob,cap);export.append(ob);stats[k][group]=tris(ob)
  print('OPTIMIZED',k,group,original,'->',tris(ob),flush=True)
  if group=='core':
   ob['sculpture_lod']='near';low=ob.copy();low.data=ob.data.copy();ob.users_collection[0].objects.link(low);low.name=k+' distance sculpture';low['sculpture_lod']='far';reduce(low,round(cap*.40));export.append(low);stats[k]['far']=tris(low)
   print('DISTANCE',k,tris(low),flush=True)
 for tr in rig.animation_data.nla_tracks:tr.mute=False
# glTF uses the authored vertex pigment multiplied by the actual custom
# albedo map. Direct PBR inputs retain the native tangent relief maps.
for m in sk.MATS.values():
 nd=m.node_tree.nodes;bs=nd.get('Principled BSDF');images=[n for n in nd if n.type=='TEX_IMAGE' and n.image and n.image.name.endswith('-color.png')]
 if images:m.node_tree.links.new(images[0].outputs['Color'],bs.inputs['Base Color']);bs.inputs['Base Color'].default_value=(1,1,1,1)
 m.use_backface_culling=False
bpy.ops.object.select_all(action='DESELECT')
for ob in export:ob.select_set(True)
props=bpy.ops.export_scene.gltf.get_rna_type().properties
args=dict(filepath=str(out/'emberCreatures.glb'),export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='NLA_TRACKS',export_extras=True,export_skins=True,export_apply=False,export_normals=True,export_tangents=False,export_image_format='JPEG',export_jpeg_quality=90,export_yup=True)
if 'export_vertex_color' in props:args['export_vertex_color']='ACTIVE'
bpy.ops.export_scene.gltf(**args)
# Vertex pigment drives the fire in the game shader. Standard GLTF's
# emissiveFactor cannot carry a vertex attribute; use a warm fallback
# instead of Blender's neutral gray emission in independent viewers.
g=out/'emberCreatures.glb';raw=g.read_bytes();n,kind=struct.unpack_from('<II',raw,12)
assert raw[:4]==b'glTF' and kind==0x4e4f534a
doc=json.loads(raw[20:20+n]);binchunk=raw[20+n:]
for mat in doc['materials']:
 if 'emissiveFactor' not in mat:continue
 amount=max(mat['emissiveFactor'])
 mat['emissiveFactor']=[round(amount*.92,6),round(amount*.19,6),round(amount*.024,6)]
j=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*((-len(j))%4)
g.write_bytes(struct.pack('<4sII',b'glTF',2,20+len(j)+len(binchunk))+struct.pack('<II',len(j),0x4e4f534a)+j+binchunk)
(out/'native-inventory.json').write_text(json.dumps(stats,indent=2))
print('EMBER NATIVE INVENTORY',json.dumps(stats),flush=True)
