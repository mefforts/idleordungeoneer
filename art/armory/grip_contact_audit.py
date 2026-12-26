"""Measure real glove/handle contact and inspect pose-space geometry.
No rest mesh, skeleton, or animation edits are made by this audit."""
import bpy,math,collections,json,re,statistics
from mathutils import Vector
from mathutils.bvhtree import BVHTree
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
scene=bpy.context.scene;rig.hide_set(False);rig.hide_viewport=False
for t in rig.animation_data.nla_tracks:t.mute=True
hands={s:next(o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Sculpted carpus, thenar and metacarpal fan '+s)) for s in ('L','R')}
mesh=[o for o in bpy.data.objects if o.type=='MESH' and o.get('asset_set')=='weapons']
for ob in list(hands.values())+mesh:ob.hide_set(False);ob.hide_viewport=False
def xyz(v):return [round(float(x),5) for x in v]
def dominant(o,v):
 return max(((g.weight,o.vertex_groups[g.group].name) for g in v.groups),default=(0,''))
def bounds(points):
 return [xyz(Vector([min(p[i] for p in points) for i in range(3)])),xyz(Vector([max(p[i] for p in points) for i in range(3)]))]
slots=collections.defaultdict(list)
for o in mesh:slots[o.get('equip_slot')].append(o)
for k,objs in slots.items():
 print('WEAPON INVENTORY',k,len(objs),flush=True)
 for o in objs:
  if re.search('grip|wrap|shaft|handle|hilt|strap|winding|pommel',o.name,re.I):
   b=o.matrix_world;print('WEAPON HANDLE',json.dumps([k,o.name,len(o.data.vertices),bounds([b@v.co for v in o.data.vertices]),[g.name for g in o.vertex_groups]]),flush=True)
print('SOCKETS',[(b.name,xyz(b.head_local),xyz(b.tail_local)) for b in rig.data.bones if b.name.startswith('weapon.')],flush=True)
picks={
 'longsword':('R',r'grip|wrap|handle|hilt|winding'),
 'greatsword':('R',r'grip|wrap|handle|hilt|winding'),
 'staff':('R',r'grip|shaft|handle'),
 'glaive':('R',r'grip|shaft|handle'),
 'bow':('L',r'palm-fitted leather grip|bound leather winding|grip end'),
 'shield':('L',r'grip|strap|handle'),
}
for k,(side,pattern) in picks.items():
 if k not in slots:continue
 selected=[o for o in slots[k] if re.search(pattern,o.name,re.I)]
 if not selected:
  print('NO GRIP SURFACES',k,[o.name for o in slots[k]],flush=True);continue
 print('GRIP SELECTION',k,[o.name for o in selected],flush=True)
 action_names={'longsword':['Idle • drawn weapon','Attack • crescent slash'],'greatsword':['Armory • greatsword stance','Armory • greatsword cleave'],'staff':['Armory • staff stance','Armory • staff cast'],'glaive':['Armory • glaive stance','Armory • glaive thrust'],'bow':['Armory • bow stance','Armory • bow draw'],'shield':['Armory • shield stance','Armory • shield riposte']}[k]
 for name in action_names:
  act=bpy.data.actions[name];rig.animation_data.action=act
  if hasattr(act,'slots') and len(act.slots):rig.animation_data.action_slot=act.slots[0]
  for phase in (0.0,.50,1.0):
   frame=round(act.frame_range[0]+phase*(act.frame_range[1]-act.frame_range[0]));scene.frame_set(frame);bpy.context.view_layer.update()
   dg=bpy.context.evaluated_depsgraph_get();dg.update()
   WM=rig.matrix_world@rig.pose.bones['weapon.'+side].matrix;I=WM.inverted()
   points=[];faces=[]
   for o in selected:
    e=o.evaluated_get(dg);m=e.to_mesh();n=len(points);M=I@e.matrix_world
    points.extend(M@v.co for v in m.vertices);faces.extend(tuple(n+i for i in p.vertices) for p in m.polygons);e.to_mesh_clear()
   if not faces:continue
   tree=BVHTree.FromPolygons(points,faces)
   hand=hands[side];e=hand.evaluated_get(dg);m=e.to_mesh();M=I@e.matrix_world
   stats=collections.defaultdict(list);poses=collections.defaultdict(list);sample_coords=collections.defaultdict(list)
   for v in hand.data.vertices:
    w,d=dominant(hand,v)
    if w<.60 or not re.match(r'(index|middle|ring|little|thumb)\.0[23]\.'+side,d):continue
    p=M@m.vertices[v.index].co
    if v.index%3:continue
    co,n,idx,distance=tree.find_nearest(p)
    if distance is None:continue
    signed=distance if (p-co).dot(n)>=0 else -distance
    digit=d.split('.')[0];stats[digit].append(signed);sample_coords[digit].append((p,abs(signed)))
   for digit in ('index','middle','ring','little','thumb'):
    for j in (1,2,3):
     b=rig.pose.bones[digit+'.0'+str(j)+'.'+side]
     poses[digit].append([xyz(I@rig.matrix_world@b.head),xyz(I@rig.matrix_world@b.tail)])
   q={}
   for d,v in stats.items():
    order=sorted(abs(x) for x in v);n=len(v);close=[p for p,r in sample_coords[d] if r<.004]
    q[d]={'count':n,'nearest':round(order[0],5),'medianAbs':round(order[n//2],5),'contactFraction':round(sum(-.0015<=x<=.004 for x in v)/n,3),'penetratingFraction':round(sum(x<-.003 for x in v)/n,3),'maxPenetration':round(min(v),5),'contactCenter':xyz(sum(close,Vector())/len(close)) if close else None}
   print('GRIP CLEARANCE',json.dumps({'slot':k,'action':name,'frame':frame,'gripBounds':bounds(points),'clearance':q,'digitBones':dict(poses)}),flush=True)
   e.to_mesh_clear()
print('GRIP CONTACT AUDIT COMPLETE',flush=True)
