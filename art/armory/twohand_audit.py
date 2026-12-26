"""Pose-space audit for actual two-handed weapon support and anatomical contact."""
import bpy,math,json,collections,re
from mathutils import Vector
from mathutils.bvhtree import BVHTree
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');scene=bpy.context.scene;P=rig.pose.bones
rig.hide_set(False);rig.hide_viewport=False
for t in rig.animation_data.nla_tracks:t.mute=True
mesh=[o for o in bpy.data.objects if o.type=='MESH']
hands={s:next(o for o in mesh if o.name.startswith('Sculpted carpus, thenar and metacarpal fan '+s)) for s in ('L','R')}
def xyz(v):return [round(x,5) for x in v]
def pose(label,frame):
 a=bpy.data.actions[label];rig.animation_data.action=a
 if getattr(a,'slots',None):rig.animation_data.action_slot=a.slots[0]
 scene.frame_set(frame);bpy.context.view_layer.update()
for slot,pattern,style in [('greatsword',r'Wrapped grip|Hilt binding|Pommel','greatsword'),('glaive',r'tightly wound grip|Ironwood glaive shaft|chased grip ferrule','glaive')]:
 objects=[o for o in mesh if o.get('asset_set')=='weapons' and o.get('equip_slot')==slot];selected=[o for o in objects if re.search(pattern,o.name,re.I)]
 for o in objects:
  print('TWOHAND INVENTORY',slot,o.name,[[round(min((o.matrix_world@v.co)[i] for v in o.data.vertices),5) for i in range(3)],[round(max((o.matrix_world@v.co)[i] for v in o.data.vertices),5) for i in range(3)]],flush=True)
 for label in ([f'Armory • {style} stance',f'Armory • {style} advance',f'Armory • {style} '+('cleave' if style=='greatsword' else 'thrust')]):
  a=bpy.data.actions[label];start,end=a.frame_range
  for q in (0,.25,.5,.75,1):
   frame=round(start+(end-start)*q)
   for o in mesh:o.hide_set(o not in objects and o not in hands.values());o.hide_viewport=o not in objects and o not in hands.values()
   pose(label,frame);dg=bpy.context.evaluated_depsgraph_get();dg.update();I=(rig.matrix_world@P['weapon.R'].matrix).inverted();V=[];F=[]
   for o in selected:
    e=o.evaluated_get(dg);m=e.to_mesh();M=I@e.matrix_world;off=len(V)
    V.extend(M@v.co for v in m.vertices);F.extend(tuple(off+i for i in f.vertices) for f in m.polygons);e.to_mesh_clear()
   tree=BVHTree.FromPolygons(V,F);side='L';hand=hands[side];e=hand.evaluated_get(dg);m=e.to_mesh();M=I@e.matrix_world
   stats=collections.defaultdict(list)
   for v in hand.data.vertices:
    if v.index%5:continue
    g=max(((q.weight,hand.vertex_groups[q.group].name) for q in v.groups),default=(0,''))
    if g[0]<.60 or not re.match(r'(index|middle|ring|little|thumb)\.0[23]\.L',g[1]):continue
    p=M@m.vertices[v.index].co;co,n,_,d=tree.find_nearest(p)
    stats[g[1].split('.')[0]].append(d if (p-co).dot(n)>=0 else -d)
   e.to_mesh_clear()
   left=I@rig.matrix_world@P['weapon.L'].matrix
   print('TWOHAND CONTACT',json.dumps({'slot':slot,'action':label,'frame':frame,'leftSocket':xyz(left.translation),'leftAxis':xyz(left.to_3x3().col[1]),'leftWrist':xyz(I@rig.matrix_world@P['hand.L'].head),'metrics':{k:{'near':round(min(abs(x) for x in v),5),'fraction':round(sum(-.0015<=x<=.004 for x in v)/len(v),3),'penetration':round(min(v),5)} for k,v in stats.items()}}),flush=True)
