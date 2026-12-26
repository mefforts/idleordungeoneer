"""Analyze actual welded geometric islands of the retained armor and blade."""
import bpy,sys,json
from pathlib import Path
from collections import defaultdict,Counter
scene=bpy.context.scene
rig=next(o for o in scene.objects if o.type=='ARMATURE')
for t in rig.animation_data.nla_tracks:t.mute=True
rig.animation_data.action=None
for b in rig.pose.bones:b.matrix_basis.identity()
scene.frame_set(0);bpy.context.view_layer.update()
def islands(o):
 V=[o.matrix_world@v.co for v in o.data.vertices];par=list(range(len(V)))
 def find(i):
  while par[i]!=i:
   par[i]=par[par[i]];i=par[i]
  return i
 def union(a,b):
  a,b=find(a),find(b)
  if a!=b:par[max(a,b)]=min(a,b)
 weld={}
 for i,p in enumerate(V):
  k=tuple(round(x/.00004) for x in p)
  if k in weld:union(weld[k],i)
  else:weld[k]=i
 for p in o.data.polygons:
  a=p.vertices[0]
  for b in p.vertices[1:]:union(a,b)
 groups=defaultdict(list);polys=defaultdict(list)
 for i in range(len(V)):groups[find(i)].append(i)
 for p in o.data.polygons:polys[find(p.vertices[0])].append(p)
 out=[]
 for k,ii in groups.items():
  if len(ii)<5:continue
  points=[V[i] for i in ii];bounds=[[round(float(fn(p[d] for p in points)),6) for d in range(3)] for fn in (min,max)]
  w=Counter()
  for i in ii:
   for g in o.data.vertices[i].groups:w[o.vertex_groups[g.group].name]+=g.weight
  m=Counter(o.data.materials[p.material_index].name for p in polys[k])
  out.append({'id':min(ii),'vertices':len(ii),'faces':len(polys[k]),'bounds':bounds,'materials':m,'weights':{n:round(v/len(ii),3) for n,v in w.most_common(5)}})
 return sorted(out,key=lambda q:q['id'])
j={o.name:islands(o) for o in rig.children_recursive if o.type=='MESH' and o.name.startswith('REGENT__') and o['equip_slot'] in ('arms.L','arms.R','mask','weapon','chest')}
p=Path(sys.argv[sys.argv.index('--')+1]);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(j,indent=2)+'\n')
print('SOVEREIGN EXACT ISLAND COUNTS',[(k,len(v)) for k,v in j.items()],flush=True)
