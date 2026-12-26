"""Create the original six-species Embervault native master and compact,
rigged, mobile-oriented near/far catalog. Preserve per-species editable
sculpt geometry, original material maps, and actual weighted animations."""
import sys,os,math,json,struct
from pathlib import Path
sys.path.insert(0,os.path.dirname(__file__))
from rift_kit import *
from gait_fit import fit_grounded_gait,SPECS
from floating import riftling,jelly,wisp
from grounded import crawler,hound
from star_moth import moth
SPECS['shard_crawler']=(.17,.072,[('leg'+k+str(j),'shin'+k+str(j),'tip'+k+str(j),.5*((j+(k=='R'))%2)) for k in ('L','R') for j in range(3)])
SPECS['void_hound']=(.20,.081,[('legFL','shinFL','pawFL',0),('legFR','shinFR','pawFR',.5),('legBL','shinBL','pawBL',.5),('legBR','shinBR','pawBR',0)])
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
review='--review' in sys.argv
sk.clear();rigs=[]
for fn in [riftling,crawler,jelly,moth,hound,wisp]:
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
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Rift-Bestiary.blend'),compress=True)
for r,_ in rigs:r.location=(0,0,0)
bpy.context.view_layer.update()
if review:
 for r,parts in rigs:
  for rr,pp in rigs:
   for ob in pp:ob.hide_render=rr!=r
  k=r['creature'];s={'riftling':1.62,'shard_crawler':1.75,'astral_jelly':1.55,'star_moth':2.35,'void_hound':2.72,'rift_wisp':1.68}[k]
  h={'riftling':.74,'shard_crawler':.49,'astral_jelly':.64,'star_moth':.72,'void_hound':.60,'rift_wisp':.72}[k]
  for label,xyz,phase in [('front',(2,-4,1.8),None),('game',(1.6,-4,4.2),None),('attack',(2.1,-4,3.1),('attack',13)),('travel',(2.7,-4,2.4),('travel',8))]:
   if phase:
    a=bpy.data.actions[k+' • '+phase[0]];r.animation_data.action=a
    if getattr(a,'slots',None):r.animation_data.action_slot=a.slots[0]
    sk.SC.frame_set(phase[1])
   else:r.animation_data.action=None
   sk.render(cam,str(out/(k+'-'+label+'.png')),xyz,(0,0,h),s,720)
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
budget={'riftling':(10800,2100),'shard_crawler':(14500,1700),'astral_jelly':(12000,1800),'star_moth':(14500,1800),'void_hound':(16000,2300),'rift_wisp':(11000,1900)}
export=[];stats={}
for rig,parts in rigs:
 k=rig['creature'];export.append(rig);stats[k]={'bones':len(rig.data.bones),'gaitStride':rig.get('gait_stride')}
 # Optics and tiny expressive facial contours are shared by both runtime
 # distance tiers. Their pupil, eyelid and materials never disappear at LOD.
 for ob in parts:
  n=ob.name.lower()
  if any(q in n for q in ('optic','eye catch','orbital hollow','small curved dark mouth','moth parted mouth','canine tooth','jelly mouth','spirit mouth')):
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
args=dict(filepath=str(out/'riftCreatures.glb'),export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='NLA_TRACKS',export_extras=True,export_skins=True,export_apply=False,export_normals=True,export_tangents=False,export_image_format='JPEG',export_jpeg_quality=90,export_yup=True)
if 'export_vertex_color' in props:args['export_vertex_color']='ACTIVE'
bpy.ops.export_scene.gltf(**args)
# Vertex pigment drives the fire in the game shader. Standard GLTF's
# emissiveFactor cannot carry a vertex attribute; use a warm fallback
# instead of Blender's neutral gray emission in independent viewers.
g=out/'riftCreatures.glb';raw=g.read_bytes();n,kind=struct.unpack_from('<II',raw,12)
assert raw[:4]==b'glTF' and kind==0x4e4f534a
doc=json.loads(raw[20:20+n]);binchunk=raw[20+n:]
for mat in doc['materials']:
 name=mat.get('name','')
 if 'cyan inner lumen' in name:mat['emissiveFactor']=[.045,.34,.34]
 elif 'violet inner lumen' in name:mat['emissiveFactor']=[.20,.057,.30]
 elif 'eye catchlight' in name:mat['emissiveFactor']=[.06,.08,.08]
 elif 'emissiveFactor' in mat:mat['emissiveFactor']=[0,0,0]
j=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*((-len(j))%4)
g.write_bytes(struct.pack('<4sII',b'glTF',2,20+len(j)+len(binchunk))+struct.pack('<II',len(j),0x4e4f534a)+j+binchunk)
(out/'native-inventory.json').write_text(json.dumps(stats,indent=2))
print('FIRMAMENT NATIVE INVENTORY',json.dumps(stats),flush=True)
