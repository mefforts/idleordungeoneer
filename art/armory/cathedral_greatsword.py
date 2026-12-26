"""Original Blackglass cathedral greatsword blade couture.
Wider hand-authored shoulders and a subtle asymmetric forged edge, deep
side-fuller scallops, ray-seated metal decoration. The original blade tip,
weapon reach, rune axis, guard, hilt, both grips and skeletal motion stay exact.
"""
import bpy,sys,json,math,hashlib,struct,bmesh
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,pi,exp
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import rig,scene,pathmesh,ellipsoid
assert not rig.get('cathedral_greatsword_v1')
oldact=rig.animation_data.action;oldframe=scene.frame_current;tracks=[(t,t.mute) for t in rig.animation_data.nla_tracks]
for t,_ in tracks:t.mute=True
rig.animation_data.action=None
for p in rig.pose.bones:p.matrix_basis.identity()
scene.frame_set(0);bpy.context.view_layer.update()
def g(x,m,w):return exp(-((x-m)/w)**2)
def sat(x):return max(0,min(1,x))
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
 return h.hexdigest()
slot=[o for o in bpy.data.objects if o.type=='MESH' and o.get('asset_set')=='weapons' and o.get('equip_slot')=='greatsword']
blade=[o for o in slot if 'cathedral forged fullered blade' in o.name.lower()]
assert len(blade)==1,[(o.name,len(o.data.vertices)) for o in slot]
blade=blade[0]
oldTopo=sig(blade,False);other={o.name:sig(o) for o in bpy.data.objects if o.type=='MESH' and o!=blade}
rest={b.name:b.matrix_local.copy() for b in rig.data.bones}
T=rig.matrix_world.inverted()@blade.matrix_world;I=T.inverted()
V=[T@v.co for v in blade.data.vertices]
lo=min(v.z for v in V);hi=max(v.z for v in V);length=hi-lo;assert .90<length<1.15
rows={}
for i,v in enumerate(V):rows.setdefault(round(v.z,6),[]).append(i)
assert len(rows)>95 and all(len(q)>=10 for q in rows.values()),(len(rows),[len(q) for q in rows.values()][:30])
rowstats={};changes=0;maxmove=0.;oldw=0.;neww=0.
for _,ids in rows.items():
 pts=[V[i] for i in ids];z=sum(v.z for v in pts)/len(pts);t=sat((z-lo)/length)
 mn=min(v.x for v in pts);mx=max(v.x for v in pts);cx=(mn+mx)*.5;hw=(mx-mn)*.5
 cy=(min(v.y for v in pts)+max(v.y for v in pts))*.5
 oldw=max(oldw,2*hw)
 # One continuous original profile: broad heavy lower swordsman shoulder,
 # a hand-forged taper, a small different negative-space curve on each
 # cutting edge, then exactly the old needle-point and rune center.
 k=sin(pi*t)**.53
 for i,p in zip(ids,pts):
  u=(p.x-cx)/max(hw,.00001);s=1 if u>=0 else -1
  profile=1+k*(.60*g(t,.24,.18)+.36*g(t,.55,.27)-(.16 if s<0 else .10)*g(t,.10,.038)-.13*g(t,.78,.075))
  x=cx+(p.x-cx)*profile
  # Physical twin carved flutes outside the unmodified longitudinal
  # rune inlay. Reinforced shoulders become a wedge rather than a slab.
  d=1+k*(.17*g(t,.18,.19)*g(abs(u),.65,.26)-.30*g(abs(u),.46,.12)*g(t,.41,.31))
  y=cy+(p.y-cy)*d
  np=Vector((x,y,p.z));blade.data.vertices[i].co=I@np
  distance=(np-p).length;changes+=distance>1e-5;maxmove=max(maxmove,distance)
 out=[T@blade.data.vertices[i].co for i in ids]
 neww=max(neww,max(v.x for v in out)-min(v.x for v in out));rowstats[z]=(cx,max(v.x for v in out)-cx,cx-min(v.x for v in out))
blade.data.update()
assert sig(blade,False)==oldTopo and changes>1500 and neww>oldw*1.19 and maxmove<.060
N=[T@v.co for v in blade.data.vertices];assert abs(min(v.z for v in N)-lo)<1e-6 and abs(max(v.z for v in N)-hi)<1e-6
tip=[i for i,v in enumerate(V) if abs(v.z-hi)<1e-6];assert all((N[i]-V[i]).length<1e-7 for i in tip)
tree=BVHTree.FromPolygons(N,[tuple(p.vertices) for p in blade.data.polygons])
def at(t,u,face):
 z=lo+t*length;near=min(rowstats,key=lambda q:abs(q-z));cx,w1,w2=rowstats[near];x=cx+u*(w1 if u>=0 else w2)
 origin=Vector((x,face*3,z));normal=Vector((0,-face,0))
 hit,_,_,_=tree.ray_cast(origin,normal,7);assert hit is not None,(t,u,face)
 return hit+Vector((0,face*.0024,0))
new=[]
# Four original paired rising feather-fold restraints at the blade root
# (front and back) sit on the actual curved forging. The two central
# engraved channels and old rune line remain free and readable.
for face in (-1,1):
 for side in (-1,1):
  for rib,(a,b,wide) in enumerate(((.045,.285,.61),(.10,.355,.50))):
   pts=[]
   for j in range(9):
    u=j/8;t=a+(b-a)*u
    f=side*(.25+(wide-.25)*sin(pi*u*.82)**.72)
    pts.append(at(t,f,face))
   widths=[.0013+.0038*sin(pi*j/8)**.72 for j in range(9)]
   depth=[w*.48 for w in widths]
   o=pathmesh('Cathedral • ray-seated chased feather restraint '+str(face)+'.'+str(side)+'.'+str(rib),pts,widths,depth,'Brass' if rib==0 else 'Silver','weapons','greatsword','weapon.R',steps=37,n=10,normal=(0,face,0))
   new.append(o)
  p=at(.065,.66*side,face)
  o=ellipsoid('Cathedral • peened root pin '+str(face)+'.'+str(side),p,(.0042,.0022,.0042),'Silver','weapons','greatsword','weapon.R',seg=12,rows=8);new.append(o)
assert len(new)==12 and all(len(o.vertex_groups)==1 and o.vertex_groups[0].name=='weapon.R' for o in new)
for o in new:
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name;bm.free()
assert all(sig(bpy.data.objects[name])==v for name,v in other.items())
assert all(b.matrix_local==rest[b.name] for b in rig.data.bones)
rig['cathedral_greatsword_v1']=True
for t,m in tracks:t.mute=m
rig.animation_data.action=oldact
if oldact and getattr(oldact,'slots',None):rig.animation_data.action_slot=oldact.slots[0]
scene.frame_set(oldframe);bpy.context.view_layer.update()
print('CATHEDRAL NATIVE AUDIT '+json.dumps(dict(changedBladeVertices=changes,newClosedMetalwork=len(new),oldWidth=oldw,newWidth=neww,maxBladeDisplacement=maxmove,bladeLength=length,tipAndGripExact=True,bladeTopologyWeightsUVExact=True,untouchedMeshes=len(other),boneCount=len(rest))),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
