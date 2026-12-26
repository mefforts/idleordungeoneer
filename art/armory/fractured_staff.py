"""Original armory refinement: a fractured-observatory soulglass staff.
Retain the existing dark ash shaft, rigged grip, actual weapon socket and
original staff animations. The open crescent is widened, the original lens
gets a deeper prismatic material, and sculpted fitted silver/iron wings
echo the existing Riftwarden astronomical metalwork without replacing it.
"""
import bpy,bmesh,sys,hashlib,struct,math,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import pi,sin,cos
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import rig,scene,mesh,pathmesh,mat
assert not rig.get('fractured_staff_v1')
oldact=rig.animation_data.action;oldframe=scene.frame_current;tracks=[(t,t.mute) for t in rig.animation_data.nla_tracks]
for t,_ in tracks:t.mute=True
rig.animation_data.action=None
for b in rig.pose.bones:b.matrix_basis.identity()
scene.frame_set(0);bpy.context.view_layer.update()
def S(a,b,x):
 x=max(0.,min(1.,(x-a)/(b-a)));return x*x*(3-2*x)
def signature(o,geo=True):
 h=hashlib.sha256()
 for v in o.data.vertices:
  if geo:h.update(struct.pack('<3f',*v.co))
  for q in v.groups:h.update(struct.pack('<If',q.group,q.weight))
  h.update(b'\xff')
 for p in o.data.polygons:h.update(struct.pack('<II',len(p.vertices),p.material_index));h.update(struct.pack('<'+'I'*len(p.vertices),*p.vertices))
 if o.data.uv_layers.active:
  for q in o.data.uv_layers.active.data:h.update(struct.pack('<2f',*q.uv))
 return h.hexdigest()
def bounds(oo):
 lo=Vector((1e9,1e9,1e9));hi=-lo
 for o in oo:
  for v in o.data.vertices:
   for k in range(3):lo[k]=min(lo[k],v.co[k]);hi[k]=max(hi[k],v.co[k])
 return lo,hi
def bvh(o):return BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
staff=[o for o in bpy.data.objects if o.type=='MESH' and o.get('asset_set')=='weapons' and o.get('equip_slot')=='staff']
prongs=[o for o in staff if 'Crescent staff prong' in o.name]
brass=[o for o in staff if 'Staff brass edge' in o.name]
filigree=[o for o in staff if 'split filigree silver prong' in o.name]
lens=[o for o in staff if 'Soulglass staff lens' in o.name]
assert len(prongs)==2 and len(brass)==2 and len(filigree)==2 and len(lens)==1,(len(prongs),len(brass),len(filigree),len(lens))
target=prongs+brass+filigree+lens;old={o.name:signature(o,False) for o in target}
other={o.name:signature(o) for o in bpy.data.objects if o.type=='MESH' and o not in target}
grips=[o for o in staff if o not in target];assert len(grips)>12
rest={b.name:b.matrix_local.copy() for b in rig.data.bones};assert len(rest)==213
clips={a.name:tuple(a.frame_range) for a in bpy.data.actions if a.name.startswith(('Armory •','Attack •','Defeat •','Evade •','Guard •','Idle •','Run •'))};assert len(clips)==21
lo,hi=bounds(target);cx=(lo.x+hi.x)*.5;cy=(lo.y+hi.y)*.5;z0=lo.z;z1=hi.z;span=z1-z0
assert .32<span<.60,(lo,hi)
# All original parts move coherently. The actual prong junction stays seated,
# and the original uppermost tip/length and lower handle remain exact.
moved=0;maxMotion=0.
for o in target:
 for v in o.data.vertices:
  p=v.co.copy();u=(p.z-z0)/span;ease=S(.00,.37,u)
  if o in lens:
   gain=1.+.26*ease
  else:
   gain=1.+.38*ease*(1-.27*S(.74,1.,u))
  v.co.x=cx+(p.x-cx)*gain;v.co.y=cy+(p.y-cy)*(1+.13*ease)
  d=(v.co-p).length;moved+=d>1e-6;maxMotion=max(maxMotion,d)
 o.data.update()
assert moved>1400 and maxMotion<.075
# The original lens is a true eight-sided tapered glass blade. Use the
# original geometry and two authored faceted materials, only for this slot.
gem=lens[0]
for i,m in enumerate(list(gem.data.materials)):
 clone=m.copy();clone.name='Soulglass • fractured observatory '+('luminous facet' if i else 'deep glacial crystal')
 bs=clone.node_tree.nodes.get('Principled BSDF');base=(.075,.43,.57,1) if i==0 else (.30,.85,.86,1)
 bs.inputs['Base Color'].default_value=base
 bs.inputs['Roughness'].default_value=.23 if i else .29
 bs.inputs['Metallic'].default_value=.06 if i else .12
 bs.inputs['Emission Color'].default_value=(.06,.65,.88,1) if i==0 else (.29,.92,.91,1)
 bs.inputs['Emission Strength'].default_value=.69 if i==0 else 1.12
 clone.diffuse_color=base;gem.data.materials[i]=clone
dark=prongs[0].data.materials[0];silver=filigree[0].data.materials[0];gold=brass[0].data.materials[0]
accent=mat('Soulglass • seated fractured star rivet',(.14,.66,.75),.27,.18,.35)
new=[];seats=[];W='weapons';slot='staff';bone='weapon.R'
def closed(o):
 bm=bmesh.new();bm.from_mesh(o.data);ok=all(e.is_manifold for e in bm.edges);bm.free();assert ok,o.name;new.append(o);return o
# Closed beveled wing with a raised, off-centre ridge and actual thickness.
# The three root points are sampled from the host native prong centerline.
def wing(name,outline,normal,thickness,material,crest):
 O=[Vector(p) for p in outline];c=sum(O,Vector())/len(O);n=Vector(normal).normalized();N=len(O)
 V=[c+n*thickness*crest]+[p.lerp(c,.16)+n*thickness*.36 for p in O]+O+[p-n*thickness*.52 for p in O]+[c-n*thickness*.55]
 F=[]
 for j in range(N):
  k=(j+1)%N;F.append((0,1+j,1+k))
  for r in range(2):
   a=1+r*N;b=a+N;F.append((a+j,b+j,b+k,a+k))
  F.append((3*N+1,1+2*N+k,1+2*N+j))
 ob=mesh(name,[tuple(p) for p in V],F,material,W,slot,bone,[(p.x*4,p.z*3) for p in V],closed=True)
 for f in ob.data.polygons:f.use_smooth=False
 return closed(ob)
for o in prongs:
 a,b=bounds([o]);side=1 if (a.x+b.x)*.5>cx else -1;tree=bvh(o);length=b.z-a.z
 def center(t):
  z=a.z+t*length;v=sorted(o.data.vertices,key=lambda v:abs(v.co.z-z))[:24]
  return sum((q.co for q in v),Vector())/len(v)
 rootA=center(.15);rootB=center(.36);rootC=center(.59);rootD=center(.77)
 for root in (rootA,rootB,rootC):
  co,n,ix,dist=tree.find_nearest(root);assert dist is not None and dist<.034,(o.name,dist);seats.append(dist)
 # Side flanges flare into a sweeping sharp silhouette; front and rear
 # bevels retain a connected volume instead of floating ornaments.
 for sign,label in [(-1,'front'),(1,'rear')]:
  outward=Vector((side,0,0));normal=Vector((side*.32,sign*.94,.06)).normalized()
  R=[rootA+normal*.003,rootB+normal*.012,rootC+normal*.008,rootD+normal*.002]
  tip1=rootC+outward*.054+Vector((0,sign*.012,.012));tip2=rootD+outward*.028+Vector((0,sign*.008,.011))
  outline=[R[0],R[1],tip1,tip2,R[3],R[2]]
  wing('Observatory • chiseled crest '+str(side)+' '+label,outline,normal,.016,dark,1.02)
  # Narrow bright face fitted within the preceding solid crest; it does
  # not cover the center of the original lens.
  inset=[p.lerp(sum(outline,Vector())/len(outline),.22)+normal*.006 for p in outline]
  wing('Observatory • honed silver inlay '+str(side)+' '+label,inset,normal,.0068,silver,.92)
 # Shaped chased gold line begins and ends inside the original dark prong.
 points=[rootA+Vector((side*.004,-.010,.0)),rootB+Vector((side*.030,-.016,.012)),rootC+Vector((side*.036,-.013,.006)),rootD+Vector((side*.009,-.009,0))]
 closed(pathmesh('Observatory • curved chased seam '+str(side),points,[.0025,.0055,.004,.0018],[.002,.0035,.003,.0012],gold,W,slot,bone,steps=30,n=12,normal=(0,-1,0)))
 # One small seated triangular soulglass cabochon on the original prong.
 c=rootB+Vector((side*.009,-.013,.017));out=[c+Vector((0,0,.020)),c+Vector((side*.014,0,-.005)),c+Vector((0,0,-.014)),c+Vector((-side*.008,0,-.002))]
 wing('Observatory • inset fractured-star rivet '+str(side),out,(0,-1,0),.006,accent,.95)
assert len(new)==12 and len(seats)==6
after=bounds(target);originalLength=hi.z-lo.z;assert abs(after[0].z-lo.z)<1e-7 and abs(after[1].z-hi.z)<1e-7
assert after[1].x-after[0].x>(hi.x-lo.x)*1.22
assert all(signature(o,False)==old[o.name] for o in target)
assert all(signature(bpy.data.objects[n])==h for n,h in other.items())
assert all(b.matrix_local==rest[b.name] for b in rig.data.bones)
assert all(tuple(bpy.data.actions[k].frame_range)==v for k,v in clips.items())
rig['fractured_staff_v1']=True
rig.animation_data.action=oldact
if oldact and getattr(oldact,'slots',None):rig.animation_data.action_slot=oldact.slots[0]
scene.frame_set(oldframe)
for t,m in tracks:t.mute=m
bpy.context.view_layer.update()
audit=dict(originalLength=originalLength,oldWidth=hi.x-lo.x,newWidth=after[1].x-after[0].x,maxOriginalMotion=maxMotion,movedOriginalVertices=moved,newClosedParts=len(new),nativeProngSeatSamples=len(seats),maximumNativeSeatDistance=max(seats),allGripAndShaftMeshesExact=len(grips),otherMeshesExact=len(other),originalTopologyUVWeightsExact=True,originalTipLengthExact=True,clips=len(clips),bones=len(rest))
print('FRACTURED STAFF NATIVE AUDIT '+json.dumps(audit),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
