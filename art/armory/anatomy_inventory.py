import bpy,sys,json
from pathlib import Path
from mathutils import Vector
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
rows=[]
for o in bpy.data.objects:
 if o.type!='MESH' or o.get('asset_set')!='base' or o.get('equip_slot') not in ('head','hair','body'):continue
 if o.get('equip_slot')=='body' and not any(k in o.name for k in ('anatomical torso','Continuous fitted leg','Continuous sleeve')):continue
 vs=[v.co for v in o.data.vertices];a=[min(v[i] for v in vs) for i in range(3)];b=[max(v[i] for v in vs) for i in range(3)]
 cols=o.data.color_attributes.get('Pigment');pg=[]
 if cols and len(cols.data):pg=[round(sum(c.color[i] for c in cols.data)/len(cols.data),7) for i in range(4)]
 row=dict(name=o.name,slot=o.get('equip_slot'),vertices=len(vs),polygons=len(o.data.polygons),bounds=[a,b],pigment=pg,groups=[g.name for g in o.vertex_groups],materials=[m.name for m in o.data.materials if m],modifiers=[m.type for m in o.modifiers],local=[list(r) for r in o.matrix_local])
 if any(k in o.name.lower() for k in ['pinna','ear','iris','sclera','cornea','lash','brow','mouth','alar','craniofacial']):row['firstVertices']=[list(v) for v in vs[:6]]
 rows.append(row)
Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(rows,indent=2)+'\n')
print('VISIBLE NATIVE ANATOMY INVENTORY',len(rows),flush=True)
