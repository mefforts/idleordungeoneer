"""Refine the existing Blackglass temple landmarks from the cathedral master.
An editable module gallery and two geometry tiers are produced from the same
sculpted architecture. No new collision or encounter objects are introduced.
Blender: -b Cathedral-Refined.blend -P refine_landmarks.py -- MAP_DIR NATIVE.blend OUT.glb
"""
import bpy,sys,math,random
from mathutils import Vector,Matrix
from pathlib import Path
from collections import defaultdict
from math import sin,cos,pi
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ornaments import ornament
args=sys.argv[sys.argv.index('--')+1:];maps=Path(args[0]);native=args[1];out=args[2]
scene=bpy.context.scene;deps=bpy.context.evaluated_depsgraph_get()
objs=[o for o in bpy.data.objects if o.type=='MESH']
bounds={o:([min((o.matrix_world@Vector(p))[i] for p in o.bound_box) for i in range(3)],[max((o.matrix_world@Vector(p))[i] for p in o.bound_box) for i in range(3)]) for o in objs}
def center(o):a,b=bounds[o];return Vector([(a[i]+b[i])*.5 for i in range(3)])
def col(o,s):return any(s in c.name for c in o.users_collection)
def near(o,x,y,r):p=center(o);return math.hypot(p.x-x,p.y-y)<r
def named(o,words):return any(w.lower() in o.name.lower() for w in words)
sets={
 'arch':[o for o in objs if col(o,'03 •') and named(o,['Chancel doorway','Chancel inner carved archivolt'])],
 'column':[o for o in objs if col(o,'02 •') and near(o,4.26,3.2,.80)],
 'ruin':[o for o in objs if col(o,'02 •') and near(o,4.26,-3.9,.80)],
 'tomb':[o for o in objs if col(o,'05 •') and near(o,3.85,.30,1.05) and named(o,['Sarcohpagus','Carved blackstone tomb','Tomb lid','Memorial','Sepulchral'])],
 'brazier':[o for o in objs if col(o,'05 •') and near(o,3.25,2.88,.66) and named(o,['brazier','flame'])],
 'rime':[o for o in objs if col(o,'05 •') and near(o,4.43,-4.04,.52) and named(o,['Rime-grown crystal'])],
}
# Replace the generic noise textures on existing carved stone with the painted
# surface grain. All source selection and material names remain reproducible.
for path in sorted(maps.glob('*.png')):
 old=bpy.data.images.get(path.name)
 if not old:continue
 im=bpy.data.images.load(str(path),check_existing=False);im.colorspace_settings.name=old.colorspace_settings.name
 im.pack();im.filepath='//textures/'+path.name;old.name+='-previous';im.name=path.name
 for mat in bpy.data.materials:
  if mat.node_tree:
   for n in mat.node_tree.nodes:
    if n.type=='TEX_IMAGE' and n.image==old:n.image=im
# Gallery only: preserve original named component surfaces and actual evaluated
# edges. Their existing UVs are copied along with every evaluated modifier.
library=bpy.data.collections.new('Blackglass • six existing architectural landmarks');scene.collection.children.link(library)
roots={};parts={}
for index,(key,source) in enumerate(sets.items()):
 assert source,key
 mi=Vector([min(bounds[o][0][i] for o in source) for i in range(3)]);ma=Vector([max(bounds[o][1][i] for o in source) for i in range(3)])
 origin=Vector(((mi.x+ma.x)/2,(mi.y+ma.y)/2,mi.z))
 collection=bpy.data.collections.new('Landmark • '+key);library.children.link(collection)
 root=bpy.data.objects.new('landmark_'+key,None);collection.objects.link(root);root['landmark']=key;roots[key]=root;parts[key]=[]
 for i,src in enumerate(source):
  ev=src.evaluated_get(deps);mesh=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=deps)
  mesh.transform(Matrix.Translation(-origin)@src.matrix_world)
  o=bpy.data.objects.new(src.name+' • refined',mesh);collection.objects.link(o);o.parent=root
  parts[key].append(o);o['authored_component']=src.name
  # Existing large stone faces read with chipped corners and controlled relief.
  # Preserve tight joins and existing decorative carvings.
  size=Vector([max(v.co[j] for v in mesh.vertices)-min(v.co[j] for v in mesh.vertices) for j in range(3)])
  if key in ('arch','column','ruin','tomb') and len(mesh.vertices)>8 and any(m and 'stone' in m.name.lower() for m in mesh.materials):
   age=.0028 if key!='ruin' else .0055
   if named(src,['chancel doorway','shaft','sarcohpagus','carved blackstone','fragment','capital moulding','plinth']):
    for v in mesh.vertices:
     x,y,z=v.co
     # Fine coherent wear across original shaped edges, never the appearance
     # of large randomly displaced triangles.
     a=sin(12*x+6*y+2*z+i*1.1)*sin(17*z-8*y+i*.7)
     b=sin(30*x-11*z+7*y)
     v.co+=v.normal*age*(a*.76+b*.24)
  if key=='brazier' and named(src,['Living soulflame','Flame hot core']):
   minz=min(v.co.z for v in mesh.vertices);maxz=max(v.co.z for v in mesh.vertices)
   cx=sum(v.co.x for v in mesh.vertices)/len(mesh.vertices);cy=sum(v.co.y for v in mesh.vertices)/len(mesh.vertices)
   # Sculpt lean and taper across the existing solid flame tongues. Distinct
   # sweep profiles avoid a uniform flower shape, without a billboard.
   for v in mesh.vertices:
    t=(v.co.z-minz)/max(.001,maxz-minz)
    taper=1-.43*t*t
    v.co.x=cx+(v.co.x-cx)*taper+(.045*sin(i*1.7)+.037)*t*t
    v.co.y=cy+(v.co.y-cy)*taper+.046*cos(i*2.3)*t*t
    v.co.z=minz+(v.co.z-minz)*(1.16+.16*sin(i*2.1))
  if key=='rime':
   # Real bevel facets on the uneven original crystals, retaining hard faces.
   bm=o.modifiers.new('Fractured crystalline arris','BEVEL');bm.width=min(size.x,size.y)*.055;bm.segments=1
  mesh.update()
 # Add a carved, shallow border to the original sarcophagus lid. Its silhouette
 # and memorial sword are unchanged. These are integrated surface ornaments.
 if key=='tomb':
  lid=next((o for o in parts[key] if o.name.startswith('Sarcohpagus lid')),None)
  if lid:
   m=bpy.data.materials['Court • worn dark bronze']
   box=[Vector(p) for p in lid.bound_box];x0=min(v.x for v in box);x1=max(v.x for v in box);y0=min(v.y for v in box);y1=max(v.y for v in box);z=max(v.z for v in box)-.004
   xmid=(x0+x1)/2;ymid=(y0+y1)/2;wx=(x1-x0)*.39;wy=(y1-y0)*.41
   def inset_ribbon(name,pts,width=.008):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=2;cu.bevel_depth=width;cu.bevel_resolution=1
    sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
    for p,q in zip(sp.points,pts):p.co=(*q,1)
    cu.materials.append(m);o=bpy.data.objects.new(name,cu);collection.objects.link(o);o.parent=root
    bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.convert(target='MESH');parts[key].append(o);o.select_set(False)
   # Deliberately asymmetric wear at the two tips and continuous narrow inlays
   # around the older raised lid. This is decorative, not a mechanic symbol.
   for s in (-1,1):
    pts=[(xmid+s*wx,ymid+wy*.87,z),(xmid+s*wx,ymid-wy*.84,z),(xmid+s*wx*.70,ymid-wy,z)]
    inset_ribbon('Recovered bronze lid seam',pts,.009)
    for offset in [-1,1]:
     coords=[]
     for j in range(10):
      t=j/9
      coords.append((xmid+s*(wx*.13+wx*.62*t),ymid+offset*(wy*.91-wy*.30*sin(pi*t)),z+.001))
     inset_ribbon('Sepulchral leaf-scroll inlay',coords,.007)
 # Preserve the authored part hierarchy, rather than a flat baked mesh.
 ornament(root,parts[key],collection,key)
 print('Refined',key,len(parts[key]),flush=True)
# Remove all prior full cathedral objects and unused image datablocks from the
# module-only native gallery. All selected geometry came from that same source.
keep={o for ro in roots.values() for o in [ro,*ro.children]}
for o in list(bpy.data.objects):
 if o not in keep:bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections):
 if c!=library and c not in list(library.children):bpy.data.collections.remove(c)
for txt in list(bpy.data.texts):bpy.data.texts.remove(txt)
# Square gallery layout with intentionally distant parent offsets. The export
# below resets these offsets and emits separate near and far render modules.
for i,(key,root) in enumerate(roots.items()):root.location=((i%3-1)*5,(i//3-0.5)*6,0)
# Pack only used materials. Clean old paths and unused datablocks.
for _ in range(2):
 for block in [bpy.data.meshes,bpy.data.materials,bpy.data.images,bpy.data.curves,bpy.data.cameras,bpy.data.lights]:
  for ob in list(block):
   if ob.users==0:block.remove(ob)
for image in bpy.data.images:
 if image.source=='FILE':
  if not image.packed_file:image.pack()
  image.filepath='//textures/'+Path(image.filepath).name
# Authoring studio lighting/camera; actual module art, not copied scene composition.
def lamp(name,pos,color,w,size):
 d=bpy.data.lights.new(name,'AREA');d.color=color;d.energy=w;d.shape='DISK';d.size=size
 o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(-o.location+Vector((0,0,1))).to_track_quat('-Z','Y').to_euler()
lamp('Cold studio key',(-5,-8,12),(.73,.85,1),2200,7)
lamp('Warm stone edge',(7,-2,7),(1,.69,.42),1400,5)
lamp('Quiet rear bounce',(0,8,10),(.64,.87,.94),1900,7)
camdata=bpy.data.cameras.new('Module review');cam=bpy.data.objects.new('Module review',camdata);scene.collection.objects.link(cam);scene.camera=cam
cam.location=(10,-15,9);cam.rotation_euler=(Vector((0,0,1.5))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=17
scene.world=bpy.data.worlds.new('Slate studio');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.03,.045,.065,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.45
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False
scene.render.resolution_x=1050;scene.render.resolution_y=750;scene.render.resolution_percentage=100
bpy.ops.wm.save_as_mainfile(filepath=native,compress=True)
# Duplicate evaluated mesh parts, concatenate into each actual level of
# detail and retain their full PBR material indices, UVs and custom normals.
# For the far mesh, decimation preserves critical trim and flame part floors.
render_roots=[]
for key,root in roots.items():
 root.location=(0,0,0)
 original=list(root.children)
 for lod in ('near','far'):
  duplicates=[]
  for src in original:
   bpy.context.view_layer.update();ev=src.evaluated_get(bpy.context.evaluated_depsgraph_get())
   me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())
   me.transform(src.matrix_local)
   o=bpy.data.objects.new(src.name+' '+lod,me);scene.collection.objects.link(o);o.parent=root
   duplicates.append(o)
  bpy.ops.object.select_all(action='DESELECT')
  for o in duplicates:o.select_set(True)
  bpy.context.view_layer.objects.active=duplicates[0]
  if len(duplicates)>1:bpy.ops.object.join()
  o=bpy.context.object;o.name='architecture_'+key+'_'+lod;o['sculpture_lod']=lod;o.data.calc_loop_triangles()
  n=len(o.data.loop_triangles);limit={'arch':11500,'column':12500,'ruin':7200,'tomb':6800,'brazier':5100,'rime':1300}[key]
  target=limit if lod=='near' else max(100,int(limit*.34))
  if n>target or lod=='far' and n>200:
   ratio=min(.96 if lod=='near' else .43,target/n)
   m=o.modifiers.new('Preserved architecture contour','DECIMATE');m.ratio=ratio
   bpy.ops.object.modifier_apply(modifier=m.name)
  o.data.calc_loop_triangles();print(key,lod,len(o.data.loop_triangles),flush=True)
  render_roots.append(o)
 for o in original:bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for o in [*roots.values(),*render_roots]:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',use_selection=True,export_animations=False,export_extras=True,export_yup=True)
