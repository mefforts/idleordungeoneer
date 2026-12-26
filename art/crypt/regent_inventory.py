"""Document the actual Sovereign master before further sculpture."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector
scene=bpy.context.scene
rig=next(o for o in scene.objects if o.type=='ARMATURE')
for t in rig.animation_data.nla_tracks:t.mute=True
rig.animation_data.action=None
for b in rig.pose.bones:b.matrix_basis.identity()
scene.frame_set(0);bpy.context.view_layer.update()
def vec(v):return [round(float(i),7) for i in v]
def bounds(V):
 return [vec([min(v[i] for v in V) for i in range(3)]),vec([max(v[i] for v in V) for i in range(3)])]
parts=[]
for o in rig.children_recursive:
 if o.type!='MESH':continue
 V=[o.matrix_world@v.co for v in o.data.vertices]
 mats=[]
 for m in o.data.materials:
  ids={i for p in o.data.polygons if o.data.materials[p.material_index]==m for i in p.vertices}
  if not ids:continue
  mat={'name':m.name,'vertices':len(ids),'bounds':bounds([V[i] for i in ids]),'nodes':[]}
  if m.use_nodes:
   mat['nodes']=[{'name':n.name,'type':n.bl_idname,'image':n.image.name if n.bl_idname=='ShaderNodeTexImage' and n.image else None} for n in m.node_tree.nodes]
  mats.append(mat)
 parts.append({'name':o.name,'slot':o.get('equip_slot'),'verts':len(V),'polygons':len(o.data.polygons),'bounds':bounds(V),'materials':mats,'vertexGroups':[g.name for g in o.vertex_groups]})
bones=[{'name':b.name,'head':vec(rig.matrix_world@b.head_local),'tail':vec(rig.matrix_world@b.tail_local),'parent':b.parent.name if b.parent else None} for b in rig.data.bones]
out=Path(sys.argv[sys.argv.index('--')+1]);out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps({'parts':parts,'bones':bones,'clips':[{'name':a.name,'range':vec(a.frame_range)} for a in bpy.data.actions]},indent=2)+'\n')
print('SOVEREIGN INVENTORY',len(parts),len(bones),flush=True)
