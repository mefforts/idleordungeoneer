"""Extract the authored Blackglass Cathedral set into gameplay-sized landmark modules.
Run in Blender: blender -b Cathedral.blend -P scripts/export-sculpture-landmarks.py -- output.glb
The source exists as a separate editable art master; no private scene or camera is published."""
import bpy,sys,math
from mathutils import Vector,Matrix
from collections import defaultdict
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1])
sc=bpy.context.scene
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
 'tomb':[o for o in objs if col(o,'05 •') and near(o,3.85,.30,1.15) and named(o,['Sarcohpagus','Carved blackstone tomb','Tomb lid','Memorial','Sepulchral'])],
 'brazier':[o for o in objs if col(o,'05 •') and near(o,3.25,2.88,.66) and named(o,['brazier','flame'])],
 'rime':[o for o in objs if col(o,'05 •') and near(o,3.55,2.2,.55) and named(o,['Rime-grown crystal'])],
}
scene_objs=[]
for key,src in sets.items():
 if not src:raise RuntimeError('Missing authored object: '+key)
 mi=[min(bounds[o][0][i] for o in src) for i in range(3)];ma=[max(bounds[o][1][i] for o in src) for i in range(3)]
 origin=Vector(((mi[0]+ma[0])*.5,(mi[1]+ma[1])*.5,mi[2]))
 root=bpy.data.objects.new('landmark_'+key,None);sc.collection.objects.link(root);root['landmark']=key;scene_objs.append(root)
 # Copies preserve all original UVs and materials; batched by landmark for runtime.
 copy=[]
 for o in src:
  c=o.copy();c.data=o.data.copy();sc.collection.objects.link(c);c.parent=None;c.matrix_world=Matrix.Translation(-origin)@o.matrix_world;copy.append(c)
 bpy.ops.object.select_all(action='DESELECT')
 for c in copy:c.select_set(True)
 bpy.context.view_layer.objects.active=copy[0];bpy.ops.object.join();o=bpy.context.object
 bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 # Keep polygon count reasonable for small repeated objects.
 limit={'arch':11000,'column':9500,'ruin':5500,'tomb':4500,'brazier':5000,'rime':1000}[key]
 if len(o.data.polygons)>limit:
  md=o.modifiers.new('Combat distance mesh','DECIMATE');md.ratio=limit/len(o.data.polygons);bpy.ops.object.modifier_apply(modifier=md.name)
 o.name='detail_'+key;o.parent=root;scene_objs.append(o)
 print(key,len(src),len(o.data.polygons),mi,ma,flush=True)
bpy.ops.object.select_all(action='DESELECT')
for o in scene_objs:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_animations=False,export_extras=True,export_yup=True)
