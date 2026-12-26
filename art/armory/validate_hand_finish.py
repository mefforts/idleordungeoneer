"""Evaluate new hand armor on the actual animated original rig."""
import bpy,math,statistics
from mathutils.bvhtree import BVHTree
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
scene=bpy.context.scene;rig.hide_set(False);rig.hide_viewport=False
for t in rig.animation_data.nla_tracks:t.mute=True
hands={s:next(o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Sculpted carpus, thenar and metacarpal fan '+s)) for s in ('L','R')}
parts=[o for o in bpy.data.objects if o.type=='MESH' and o.get('hand_finish')]
assert len(parts)>=30
for ob in list(hands.values())+parts:ob.hide_set(False);ob.hide_viewport=False
for o in parts:
 for v in o.data.vertices:
  assert 1<=len(v.groups)<=4 and abs(sum(g.weight for g in v.groups)-1)<.001,(o.name,v.index)
 o.data.calc_loop_triangles();small=sum(t.area<1.e-10 for t in o.data.loop_triangles)
 assert small<len(o.data.loop_triangles)*.16,(o.name,small,len(o.data.loop_triangles))
for kit,labels in [('wayfarer',['bow advance','bow draw']),('oathbound',['shield advance','shield riposte']),('riftwarden',['staff advance','staff cast'])]:
 motions=set()
 for label in labels:
  action=bpy.data.actions['Armory • '+label];rig.animation_data.action=action
  if hasattr(action,'slots') and len(action.slots):rig.animation_data.action_slot=action.slots[0]
  start,end=action.frame_range
  for phase in (.0,.35,.68,1.):
   frame=round(start+phase*(end-start));scene.frame_set(frame);bpy.context.view_layer.update()
   deps=bpy.context.evaluated_depsgraph_get();deps.update()
   trees={side:BVHTree.FromObject(ob,deps) for side,ob in hands.items()}
   poses={side:ob.evaluated_get(deps) for side,ob in hands.items()}
   motions.add(tuple(round(v,5) for side in ('L','R') for v in rig.pose.bones['hand.'+side].matrix.translation))
   distances=[]
   for ob in parts:
    if ob.get('asset_set') not in (kit,'base'):continue
    side=ob['hand_side'];assert side in hands
    evaluated=ob.evaluated_get(deps);m=evaluated.to_mesh();inv=poses[side].matrix_world.inverted()
    for i in range(0,len(m.vertices),max(1,len(m.vertices)//28)):
     v=m.vertices[i]
     result=trees[side].find_nearest(inv@evaluated.matrix_world@v.co)
     assert result[3] is not None and math.isfinite(result[3]),ob.name
     distances.append(result[3])
    evaluated.to_mesh_clear()
   distances.sort();p95=distances[int(.95*len(distances))];worst=distances[-1]
   print('HAND POSE',kit,label,frame,'p95',round(p95,5),'max',round(worst,5),'samples',len(distances),flush=True)
   assert p95<.007 and worst<.015,(kit,label,frame,p95,worst)
 assert len(motions)>=4,(kit,len(motions))
print('VALIDATED',len(parts),'actual fitted hand surfaces across 24 native poses',flush=True)
