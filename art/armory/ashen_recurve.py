"""Sculpt the original native recurve limbs into layered ash-and-silver
forging, retaining real string, nock, arrows, grip and every authored pose.
The existing horn, edge bindings and collars widen coherently with the limb,
then restrained closed metal chasing is fitted to the actual native surface."""
import bpy,sys,json,math,hashlib,struct,bmesh
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from math import exp,sin,pi
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import rig,scene,pathmesh
assert len(rig.data.bones)==213 and not rig.get('ashen_recurve_v1')
oldact=rig.animation_data.action;oldframe=scene.frame_current;tracks=[(t,t.mute) for t in rig.animation_data.nla_tracks]
for t,_ in tracks:t.mute=True
rig.animation_data.action=None
for p in rig.pose.bones:p.matrix_basis.identity()
scene.frame_set(0);bpy.context.view_layer.update()
def S(a,b,t):
 q=max(0,min(1,(t-a)/(b-a)));return q*q*(3-2*q)
def G(x,c,w):return exp(-((x-c)/w)**2)
def sig(o,geo=True):
 h=hashlib.sha256()
 for v in o.data.vertices:
  if geo:h.update(struct.pack('<3f',*v.co))
  for w in v.groups:h.update(struct.pack('<If',w.group,w.weight))
  h.update(b'\xff')
 for p in o.data.polygons:h.update(struct.pack('<II',len(p.vertices),p.material_index));h.update(struct.pack('<'+'I'*len(p.vertices),*p.vertices))
 uv=o.data.uv_layers.active
 if uv:
  for l in uv.data:h.update(struct.pack('<2f',*l.uv))
 if geo:
  p=o.data.color_attributes.get('Pigment')
  if p:
   for q in p.data:h.update(struct.pack('<4f',*q.color))
 return h.hexdigest()
slot=[o for o in bpy.data.objects if o.type=='MESH' and o.get('asset_set')=='weapons' and o.get('equip_slot')=='bow']
target=[o for o in slot if o.name.startswith(('Recurve upper','Recurve lower'))]
limbs=[o for o in target if 'sculpted laminated limb' in o.name]
assert len(limbs)==2 and len(target)>=20,(len(limbs),len(target))
rest={b.name:b.matrix_local.copy() for b in rig.data.bones};clips={a.name:tuple(a.frame_range) for a in bpy.data.actions}
assert len(clips)==21
other={o.name:sig(o) for o in bpy.data.objects if o.type=='MESH' and o not in target}
top={o.name:sig(o,False) for o in target};root=Vector((.436,-.05,.913));changed=0;maxMotion=0.;tipCount=0;shaped=[]
def position(o):
 T=rig.matrix_world.inverted()@o.matrix_world
 return T,[T@v.co for v in o.data.vertices]
def width(ob):
 _,p=position(ob);return max(v.x for v in p)-min(v.x for v in p)
beforeWidths=[width(o) for o in limbs]
for o in target:
 T,pts=position(o);I=T.inverted();pig=o.data.color_attributes.get('Pigment')
 for i,p in enumerate(pts):
  t=abs(p.z-root.z)/.605
  k=S(.15,.26,t)*(1-S(.80,.95,t));profile=1+k*(.48*G(t,.36,.18)+.22*G(t,.61,.17))
  q=Vector((root.x+(p.x-root.x)*profile,p.y,p.z))
  if k<1e-9:
   tipCount+=t>=.95;continue
  o.data.vertices[i].co=I@q;motion=(p-q).length;changed+=motion>1e-5;maxMotion=max(maxMotion,motion)
  if pig and pig.domain=='POINT':
   prev=pig.data[i].color;side=(p.x-root.x)/.04
   wave=.5+.5*sin(side*18+.8*sin(t*22));stripe=G(abs(side),.39+.12*sin(t*8),.10)
   tone=.68+.28*wave+.22*stripe
   pig.data[i].color=(max(.007,prev[0]*tone*.77),max(.007,prev[1]*tone*.86),max(.007,prev[2]*tone*1.10),prev[3])
 o.data.update()
afterWidths=[width(o) for o in limbs]
assert changed>1800 and maxMotion<.035 and all(b>a*1.18 for a,b in zip(beforeWidths,afterWidths)) and tipCount>100,(changed,maxMotion,beforeWidths,afterWidths,tipCount)
# Carved flowing ash-feather embellishments follow the true front limb.
# The nearest original deform weights are interpolated from the sculpture;
# no additional controls or rigid pieces on a flexing limb.
new=[];samples=0;maxSeat=0.
for o in limbs:
 sense=1 if 'upper' in o.name else -1
 T,pts=position(o);tree=BVHTree.FromPolygons(pts,[tuple(p.vertices) for p in o.data.polygons])
 kd=KDTree(len(pts))
 for i,p in enumerate(pts):kd.insert(p,i)
 kd.balance()
 def at(t,u):
  z=root.z+sense*.605*t
  radial=max(abs(p.x-root.x) for p in sorted(pts,key=lambda p:abs(p.z-z))[:42])
  x=root.x+u*radial
  hit,_,_,_=tree.ray_cast(Vector((x,-2.,z)),Vector((0,1,0)),4.)
  assert hit is not None,(o.name,t,u,x,z,radial)
  return hit+Vector((0,-.0013,0))
 def weights(p):
  found=kd.find_n(p,4);acc={};total=0.
  for _,idx,dist in found:
   factor=1/max(.0004,dist)**2;total+=factor
   for q in o.data.vertices[idx].groups:
    n=o.vertex_groups[q.group].name;acc[n]=acc.get(n,0.)+factor*q.weight
  return {n:v/total for n,v in acc.items()}
 for side in (-1,1):
  for j,shape in enumerate([[(.29,.16),(.34,.39),(.41,.61),(.50,.55),(.59,.22)],[(.37,.19),(.44,.22),(.50,.36),(.56,.29)]]):
   pp=[at(t,u*side) for t,u in shape];r=[.0026,.004,.0036,.0028,.0011] if j==0 else [.0016,.0024,.002,.0009]
   n=pathmesh('Ashen recurve • chased silver feather '+('upper' if sense>0 else 'lower')+' '+str(side)+'.'+str(j),pp,r,[q*.38 for q in r],'Silver' if j==0 else 'Brass','weapons','bow',weights,steps=26,n=10,normal=(0,-1,0))
   bm=bmesh.new();bm.from_mesh(n.data);assert all(e.is_manifold for e in bm.edges);bm.free()
   _,P=position(n)
   for p in P[::11]:
    _,_,_,d=tree.find_nearest(p);assert d is not None and d<.014,(n.name,d)
    maxSeat=max(maxSeat,d);samples+=1
   new.append(n)
assert len(new)==8 and samples>=80
assert all(sig(bpy.data.objects[n],False)==h for n,h in top.items())
assert all(sig(bpy.data.objects[n])==h for n,h in other.items())
assert all(b.matrix_local==rest[b.name] for b in rig.data.bones)
assert clips=={a.name:tuple(a.frame_range) for a in bpy.data.actions}
rig['ashen_recurve_v1']=True
rig.animation_data.action=oldact
if oldact and getattr(oldact,'slots',None):rig.animation_data.action_slot=oldact.slots[0]
scene.frame_set(oldframe)
for t,m in tracks:t.mute=m
bpy.context.view_layer.update()
audit=dict(nativeLimbComponents=len(target),sculptedOriginalVertices=changed,originalWidth=beforeWidths,newWidth=afterWidths,maxMotion=maxMotion,originalTipVerticesExact=tipCount,newClosedFittedParts=len(new),seatedSurfaceSamples=samples,maxSeatDistance=maxSeat,otherMeshesExact=len(other),originalWeightsUVTopologyExact=True,bones=len(rest),clips=len(clips))
print('ASHEN RECURVE NATIVE AUDIT '+json.dumps(audit),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
